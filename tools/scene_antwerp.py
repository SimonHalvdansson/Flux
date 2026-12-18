"""Antwerp • the great iron and stone domes of the Middenstatie.

The northern entrance faces Astridplein. Look obliquely down the west
side so the second entrance on Keyserlei and the glass train shed are
visible in the same frame. The facade is laid out on the original 77 by
66 metre footprint, in the smaller scale of this square.
"""
from math import radians, hypot, tau, sqrt, atan2
from random import Random

from city_districts import District, ridge
from civic import lathe, rings, frieze, arch, archivolt, polygon, strollers, saloon, tricolour
from hillside import aim_camera

distance,pitch,focus = 236.314,10.771,5.094
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,372.98)
sc['orbit_target'] = tuple(xyz(0,0,focus))
antwerp = Random(1905)
uniform,random,pick = antwerp.uniform,antwerp.random,antwerp.choice
heading = -.382
xo,yo = .633,2.572
hw,hd = 6.409,5.493


def turn(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a)


def station(x,y):
    return turn(xo,yo,heading,x,y)


def place(b,label,x=0,y=0,z=0,a=0):
    return b.draw(label,*station(x,y),z,a+heading)


group('11  •  Vinalmontsteen')
for name,top,low,rough,metal,shine in [
        ('Vinalmont','e3c7a5','a27958',.91,0.,.02),
        ('Kalksteen','edd5b7','bfa181',.89,0.,.03),
        ('Arduin','817775','443b3d',.78,.08,.0),
        ('Lijst','fff1d4','ccb494',.68,0.,.042),
        ('Reliëf','b09072','6b5242',.73,0.,.0),
        ('Marmer','a7513a','7a3621',.61,0.,.0),
        ('Goud','ffe67a','ca7e21',.33,.519,.148),
        ('Koper','6c8786','34464e',.46,.33,.072),
        ('Zink','4e647c','232837',.449,.331,.053),
        ('IJzer','3c5149','172325',.474,.423,.016),
        ('IJzerwerk','847962','343637',.416,.317,.058),
        ('Eikenhout','784529','3b2013',.488,.041,.014),
        ('Azuur','345577','17233c',.316,.388,.093),
        ('Loodglas','7f929a','38424b',.371,.321,.103),
        ('Perron','a7b9b1','587a85',.316,.34,.146),
        ('Honing','dcad70','623b28',.247,.182,.411),
        ('Loket','ffca68','9c4d18',.311,.068,1.07),
        ('Vertrek','ffedb9','e29a42',.375,.061,1.948),
        ('Asfalt','87888d','404653',.748,0.,0.),
        ('Kasseien','b3b2b1','777681',.764,0.,.014),
        ('Plein','e1d1c5','aa9c92',.731,0.,.018)]:
    surface(name,top,rough,metal,(low,(7.841,4.241,6.437),.011 if metal else .021),shine)

stone,coping,bluestone,pearl,shadow = 'Vinalmont','Kalksteen','Arduin','Lijst','Reliëf'
brick,gold,verdigris,zinc,iron,metal,oak = 'Marmer','Goud','Koper','Zink','IJzer','IJzerwerk','Eikenhout'
blue,glass,roofglass,honey,amber,light = 'Azuur','Loodglas','Perron','Honing','Loket','Vertrek'
panes = [honey,honey,blue,glass,glass,amber,honey,glass,blue,amber]
grid_mesh('Road bed',79,211,lambda i,j:xyz(-71.3+i*1.834,-158.112+j*.951,-.073),'Kasseien')
plinth=city_parts()
for h,w,d,k,m in [
        (-.061,13.794,11.911,.211,bluestone),(.039,13.617,11.752,.109,coping),
        (.117,13.43,11.478,.089,bluestone),(.173,13.194,11.217,.071,pearl),
        (2.027,12.817,10.987,3.684,stone),(3.369,12.514,10.816,1.141,coping)]:
    plinth.block(0,0,h,w,d,k,m)
for h,w,d,dep,m in [(.316,13.03,11.125,.224,bluestone),(.472,13.118,11.138,.082,pearl),
                     (1.788,13.082,11.183,.164,stone),(1.899,13.234,11.343,.111,pearl),
                     (2.016,12.993,11.119,.093,shadow),(3.557,12.989,11.113,.103,shadow),
                     (3.899,13.182,11.373,.24,coping),(4.075,13.42,11.486,.132,pearl)]:
    plinth.block(0,0,h,w,d,dep,m)
frieze(plinth,0,0,[(4.112,12.995,11.241),(5.236,11.691,9.91),
                    (5.757,8.184,7.731)],zinc)
place(plinth,'Noordgevel • post en telegraaf')


def roundel(b,x,v,z,r,tint,deep=.076,n=18):
    b.tube((x,v,z),(x,v-deep,z),r,tint,n=n)


def fan(b,u,y,z,r,mat,spokes,scale=1.):
    # Broad iron hinge bars and concentric traceries beneath the span.
    for j in range(spokes+1):
        a = j*pi/spokes
        b.tube((u,y,z),(u+r*cos(a),y,z+r*scale*sin(a)),.029 if r>1 else .013,mat,n=4)
    for i in (.413,.681):
        archivolt(b,u,y-.022,z,i*r,i*r*scale,.029,.054,mat,steps=18)


def column(b,x,y,z,h,r):
    for a,k,w,m in [(0,.131,1.416,shadow),(.056,.081,1.693,pearl),(.128,.797,1,coping),
                    (.143,.036,1.287,stone),(.829,.053,1.257,shadow),
                    (.866,.06,1.392,pearl),(.907,.096,1.711,coping)]:
        b.vertical(x,y,z+a*h,z+(a+k)*h,r*w,m,n=8)


def bell(b,x,y,z,r):
    lathe(b,x,y,[(z,r*.741),(z+r*.118,r),(z+r*.241,r),(z+r*.971,r*.772)],coping,8,pi/8)
    for j in range(6):
        a = j*tau/6
        b.vertical(x+r*.604*cos(a),y+r*.604*sin(a),z+r*.223,z+r*1.621,.077*r+ .014,pearl,n=5)
    b.vertical(x,y,z+r*.492,z+r*1.561,r*.388,iron,n=8)
    lathe(b,x,y,[(z+r*1.482,r*.993),(z+r*1.656,r),(z+r*2.081,r*.839),
                 (z+r*2.277,r*.517),(z+r*2.341,r*.194)],verdigris,10)
    b.vertical(x,y,z+2.15*r,z+2.88*r,r*.096,gold,.024,n=6)
    b.vertical(x,y,z+2.751*r,z+3.039*r,.229*r,gold,.121*r,n=7)


group('12  •  De koepel')
# The square drum carries four fanlights and a ring of ribs. The
# lanterns stand on the projecting edges of the pendentives.
drum=city_parts()
drum.block(0,0,5.371,6.271,6.271,3.478,stone)
for z,w,h,m in [(5.416,6.363,.262,shadow),(5.581,6.597,.104,pearl),
                (6.998,6.521,.188,coping),(7.131,6.651,.073,pearl)]:
    drum.block(0,0,z,w,w,h,m)
drum.vertical(0,0,6.993,7.382,3.302,shadow,n=32)
drum.vertical(0,0,7.196,7.414,3.414,verdigris,n=32)
drum.vertical(0,0,7.392,7.481,3.421,pearl,n=32)
place(drum,'Trommel')
for j in range(4):
    b=city_parts()
    n=-3.319
    h=5.692
    arch(b,0,n,4.536,4.437,3.202,2.079,glass,20)
    archivolt(b,0,n-.062,h,2.117,2.048,.177,.341,iron,26)
    archivolt(b,0,n-.096,h,2.292,2.223,.153,.343,coping,26)
    archivolt(b,0,n-.117,h,2.434,2.378,.056,.291,pearl,26)
    fan(b,0,n-.117,h,2.098,metal,16,.967)
    for i in range(12):
        a=pi*(i+.5)/12
        roundel(b,1.771*cos(a),n-.145,h+1.721*sin(a),.17,honey,.072,9)
        archivolt(b,1.771*cos(a),n-.231,h+1.721*sin(a),.147,.147,.039,.062,
                  metal,steps=10,start=0,stop=tau)
    for k in range(-6,7):
        b.block(k*.303,n-.096,5.118,.033,.067,1.136,iron)
    for t in [-1,1]:
        b.block(t*2.613,n+.017,5.951,.343,.421,2.873,coping)
        b.block(t*2.746,n+.319,6.929,.514,.499,.683,stone)
        b.block(t*2.746,n+.298,7.333,.627,.683,.127,pearl)
    place(b,'Glas • waaier',a=pi*.5*j)
    b=city_parts()
    lathe(b,0,0,[(6.581,.461),(7.443,.413),(7.537,.512),(7.624,.481),(7.98,.211)],stone,8,pi/8)
    bell(b,0,0,7.933,.271)
    place(b,'Pendentief',*turn(0,0,j*pi*.5,2.976,2.976))

dome=city_parts()
profile = [(7.371,3.297),(7.901,3.219),(8.467,3.071),(9.086,2.746),
           (9.716,2.118),(10.142,1.396),(10.313,.891),(10.348,.682)]
lathe(dome,0,0,profile,verdigris,40)
for j in range(20):
    a=tau*j/20
    for (z,r),(h,k) in zip(profile,profile[1:]):
        dome.tube((r*cos(a),r*sin(a),z),(k*cos(a),k*sin(a),h),.035,metal,n=5)
    if j%2:
        # Narrow oval copper-framed dormers sit between the main ribs.
        x,y=3.139*cos(a),3.139*sin(a)
        dome.vertical(x,y,7.762,8.376,.182,shadow,n=7)
        dome.vertical(x,y,8.363,8.697,.222,verdigris,.018,n=8)
        dome.vertical(x,y,8.561,8.789,.036,gold,n=6)
for z,r,h,m in [(10.284,.818,.241,metal),(10.511,.861,.074,gold),(10.572,.772,.071,pearl)]:
    dome.vertical(0,0,z,z+h,r,m,n=24)
bell(dome,0,0,10.623,.681)
place(dome,'Koperen dak')


group('13  •  Astridplein')
# Order the main wall around the faces of the corner towers. Their
# outward slope repeats in the smaller roof lanterns of the drum.
def clock(b,x,y,z,r):
    roundel(b,x,y,z,r,bluestone,.084,24)
    roundel(b,x,y-.064,z,r*.881,pearl,.057,24)
    archivolt(b,x,y-.149,z,r*.837,r*.837,r*.119,.047,gold,24,0,tau)
    for j in range(12):
        a = j*tau/12
        b.tube((x+r*.594*cos(a),y-.138,z+r*.594*sin(a)),
               (x+r*.768*cos(a),y-.138,z+r*.768*sin(a)),r*.033,iron,n=4)
    b.tube((x,y-.156,z),(x+.42*r,y-.156,z+.324*r),.026,iron,n=4)
    b.tube((x,y-.172,z),(x-.617*r,y-.172,z+.286*r),.019,iron,n=4)
    roundel(b,x,y-.161,z,.082*r,gold,.041,7)


def bay(b,x,y,z,w,h,m,arch_top=True):
    if arch_top:
        rise=min(h*.41,w*.543)
        arch(b,x,y,z,w,h,rise,m,8)
        archivolt(b,x,y-.042,z+h-rise,.5*w,rise,.076,.082,coping,8)
        b.block(x,y-.067,z+h-rise,w,.052,.047,oak)
    else:
        b.block(x,y,z+h*.5,w,.042,h,m)
        b.block(x,y-.024,z+h+.062,w+.163,.126,.119,coping)
        b.block(x,y-.043,z+h*.626,w,.044,.037,oak)
        rise = 0
    for t in [-1,1]:
        b.block(x+(w*.5+.041)*t,y-.027,z+.5*(h-rise),.084,.121,h-rise+.044,pearl)
        b.block(x+(w*.5+.046)*t,y-.038,z+h-rise-.024,.13,.135,.079,stone)
    b.block(x,y-.036,z+.469*h,.037,.047,.923*h,oak)
    b.block(x,y-.061,z-.041,w+.221,.176,.104,pearl)


def turret(x,y,top,band):
    b=city_parts()
    r=.881
    lathe(b,0,0,[(.069,r+.071),(.416,r+.071),(.587,r),(band,r),
                 (top-.882,r*.98),(top-.721,r*.939)],stone,8,pi/8)
    for a,h,s,tint in [(.091,.231,1.19,bluestone),(.291,.129,1.193,coping),
                        (1.832,.12,1.115,coping),(1.92,.073,1.189,pearl),
                        (band-.176,.103,1.064,shadow),(band,.113,1.157,pearl),
                        (top-1.034,.172,1.088,coping),(top-.914,.102,1.128,pearl)]:
        b.vertical(0,0,a,a+h,r*s,tint,n=8)
    place(b,'Achthoek • nissen',x,y)
    for i in range(8):
        a=i*pi*.25
        b=city_parts()
        n=-r*.93-.009
        bay(b,0,n,2.147,.426,band-2.518,pick(panes))
        bay(b,0,n,band+.157,.389,top-band-1.368,pick(panes))
        for k in range(6):
            b.block(0,n+.009,.568+.196*k,.649,.054,.133,stone)
        b.block(0,n-.046,1.167,.346,.051,.914,pick([honey,glass]))
        b.block(0,n-.075,1.167,.044,.032,.907,metal)
        b.block(0,n-.076,1.378,.326,.036,.043,metal)
        b.vertical(.332,n-.071,2.11,band-.236,.063,coping,n=6)
        b.vertical(.336,n-.089,band+.113,top-1.073,.061,pearl,n=6)
        place(b,'Zuilen',x,y,0,a)
    b=city_parts()
    contour=[(top-.864,1.071),(top-.747,.926),(top-.638,.86),
             (top-.339,.771),(top+.057,.583),(top+.358,.248)]
    lathe(b,0,0,contour,zinc,16)
    for k in range(8):
        a=k*pi*.25+pi/8
        for (v,u),(q,p) in zip(contour,contour[1:]):
            b.tube((u*cos(a),u*sin(a),v),(p*cos(a),p*sin(a),q),.046,coping,n=5)
        if k%2==0:
            b.vertical(.713*cos(a),.713*sin(a),top-.629,top-.108,.189,stone,n=8)
            b.vertical(.713*cos(a),.713*sin(a),top-.174,top+.011,.212,gold,.044,n=7)
    bell(b,0,0,top+.253,.339)
    place(b,'Dakvensters',x,y)


for t in [-1,1]:
    turret(3.107*t,-5.592,6.846,4.081)
    edge=city_parts()
    for v,m in [(.592,stone),(1.361,coping),(2.442,pearl),
                (3.341,coping),(4.114,stone)]:
        edge.block(5.037*t,-5.521,v,2.671,.103,.104,m)
    for j in range(3):
        x=t*(4.174+j*.869)
        bay(edge,x,-5.563,.33,.51,1.317,pick(panes))
        bay(edge,x,-5.577,2.153,.489,1.119,pick(panes),False)
        edge.block(x,-5.688,3.677,.61,.121,.318,shadow)
        edge.block(x,-5.771,3.686,.477,.084,.232,stone)
        edge.block(x,-5.826,3.699,.328,.059,.13,pearl)
        edge.block(x,-5.293,4.487,.542,.891,.735,stone)
        arch(edge,x,-5.757,4.254,.374,.479,.183,glass,7)
        archivolt(edge,x,-5.794,4.558,.192,.181,.13,.201,coping,8)
        edge.block(x,-5.821,4.411,.031,.054,.394,iron)
        edge.block(x,-5.857,4.219,.619,.167,.073,pearl)
        edge.vertical(x,-5.524,4.809,5.119,.269,zinc,.056,n=7)
    for i in range(4):
        x = t*(3.733+i*.874)
        edge.block(x,-5.612,1.096,.214,.301,1.644,coping)
        column(edge,x,-5.783,2.062,1.375,.078)
        edge.block(x,-5.692,3.733,.177,.218,.64,coping)
        edge.vertical(x,-5.693,4.082,4.49,.077,shadow,.041,n=6)
    place(edge,'Post en telegrafie')
    for x in [6.187*t]:
        b=city_parts()
        b.block(0,0,2.211,.852,.859,4.111,stone)
        b.block(0,0,4.231,1.031,1.022,.213,coping)
        lathe(b,0,0,[(4.28,.593),(4.642,.413),(5.023,.217),(5.142,.119)],zinc,8,pi/8)
        bell(b,0,0,5.049,.261)
        place(b,'Dakruiter',x,-5.23)

# A double-height lunette with concentric metalwork over three openings.
def loggia(local_x,local_y,angle,west=False):
    b = city_parts()
    for j in [-1,0,1]:
        u=j*1.371
        arch(b,u,-.05,.19,1.094,1.56,.519,pick([amber,amber,honey]),10)
        archivolt(b,u,-.171,1.231,.545,.531,.146,.181,bluestone,10)
        fan(b,u,-.139,1.217,.543,metal,6)
        b.block(u,-.167,1.211,1.062,.142,.116,oak)
        for k in range(-2,3):
            b.block(u+.236*k,-.168,.709,.039,.067,1.076,oak)
        b.block(u,-.161,.357,1.001,.097,.126,oak)
    for k in range(4):
        x=(k-1.5)*1.371
        b.block(x,-.174,.947,.316,.271,1.489,bluestone)
        b.block(x,-.206,.396,.503,.546,.456,shadow)
        b.block(x,-.186,1.318,.527,.573,.137,pearl)
        b.block(x,-.182,1.919,.472,.385,.365,stone)
    # The glazed panel of the main entrance rises between the towers.
    y=-.198
    arch(b,0,y,2.251,3.998,3.672,1.911,glass,22)
    arch(b,0,y-.038,2.261,3.812,3.484,1.771,honey,22)
    for j in range(11):
        u=(j-5)*.351
        b.block(u,y-.056,3.178,.058,.116,1.811,iron)
    for j in range(5):
        b.block(0,y-.056,2.475+j*.367,3.873,.127,.043,iron)
    fan(b,0,y-.131,3.992,1.931,iron,18,.936)
    for k in range(3):
        r=1.933+k*.121
        archivolt(b,0,y-.148+k*.031,3.981,r,r-.125,.116,.213,
                  [iron,pearl,shadow][k],26)
    for j in range(23):
        a,beta=(j+.059)*pi/23,(j+.952)*pi/23
        archivolt(b,0,y-.231,3.981,2.233,2.097,.181,.256,coping if j%2 else stone,2,a,beta)
    for t in [-1,1]:
        for k in range(2):
            column(b,t*(2.042+.284*k),-.369,2.19,1.952,.11)
        b.block(t*2.229,-.324,4.129,.801,.537,.238,coping)
        b.block(t*2.219,-.301,4.013,.667,.484,.138,pearl)
        if west:
            b.block(t*2.487,-.057,3.033,.574,.351,2.322,stone)
    for k,(h,d,m) in enumerate([(2.039,.217,stone),(2.164,.449,coping),(2.271,.682,pearl)]):
        b.block(0,-.19,h,4.933,d,.116,m)
    shallow = [(w*t,z) for t in [1,-1] for w,z in (
        [(2.606,4.136),(2.446,4.673),(1.499,5.746),(.836,6.075),(.742,6.55),(.342,6.891)]
        if t>0 else [(.342,6.891),(.742,6.55),(.836,6.075),(1.499,5.746),(2.446,4.673),(2.606,4.136)])]
    polygon(b,shallow,-.127,.497,stone)
    for t in [-1,1]:
        for j in range(3):
            r=.237-j*.031
            roundel(b,t*(.927+.341*j),-.219,5.929-.252*j,r,coping,.079,10)
        for j in range(2):
            b.vertical(t*(.839+j*.832),-.147,5.523-j*.673,6.211-j*.673,.079,pearl,n=6)
            b.vertical(t*(.839+j*.832),-.147,6.181-j*.673,6.434-j*.673,.102,gold,.018,n=6)
    clock(b,0,-.367,6.27,.553)
    b.vertical(0,-.314,6.756,7.134,.138,gold,.242,n=7)
    b.vertical(0,-.314,7.134,7.341,.272,gold,.047,n=7)
    # The entrance canopy casts a real shadow across the doors.
    for j in range(13):
        x= (j-6)*.369
        b.block(x,-.633,1.87,.374,.971,.039,roofglass)
        b.block(x-.172,-.616,1.881,.043,1.021,.052,iron)
    b.block(0,-1.13,1.867,4.97,.104,.087,iron)
    for i in range(9):
        b.block((i-4)*.56,-1.137,1.803,.167,.11,.051,light)
    place(b,'De Keyserlei' if west else 'Koningin Astridplein',local_x,local_y,0,angle)


loggia(0,-hd-.16,0)
loggia(hw+.039,0,pi/2,True)


# The lateral entrance on Keyserlei originally carried the lettering
# Middenstatie. Cast the gilded characters as shallow relief.
glyphs = dict(A='69f99',C='78887',D='e999e',E='f8e8f',I='f666f',L='8888f',
              M='9ff99',N='9dbb9',O='69996',R='e9ea9',S='78e1e',T='f6666',
              J='31196',Z='f124f',P='e9e88',G='78b96',F='f8e88')
def letters(b,u,y,z,text,m,size):
    for j,c in enumerate(text):
        if c==' ':
            continue
        for i,v in enumerate(glyphs[c]):
            for n in range(4):
                if int(v,16)&(8>>n):
                    dx = (j-len(text)*.5)*5+.5+n
                    b.add([(u+(x+dx)*size,y,z+(h+1.5-i)*size)
                           for x,h in [(0,0),(1.018,0),(1.018,1.022),(0,1.022)]],
                           [(0,1,2,3)],m)


for t in [-1,1]:
    b=city_parts()
    for j in range(3):
        x=t*(2.983+j*.841)
        bay(b,x,-.019,.413,.478,1.263,pick(panes))
        bay(b,x,-.034,2.137,.49,1.167,pick(panes),False)
        column(b,x+.354,-.163,2.048,1.427,.059)
        b.block(x,-.127,3.681,.676,.261,.296,stone)
        b.block(x,-.234,3.687,.463,.121,.212,coping)
    for i in range(8):
        b.vertical(t*(2.863+.284*i),-.116,4.123,4.371,.056,coping,n=6)
    b.block(t*3.946,-.126,4.411,2.414,.213,.141,pearl)
    place(b,'De Keyserlei • vensters',hw,0,0,pi/2)
    b=city_parts()
    for k in range(5):
        x=(4.211+.399*k)*t
        b.vertical(x,-5.664,1.901,2.115,.051,shadow,n=5)
    b.block(t*5.02,-5.669,2.027,2.193,.247,.271,bluestone)
    letters(b,t*5.02,-5.798,2.046,'TELEGRAAF' if t<0 else 'POSTERIJ',gold,.032)
    place(b,'Noordgevel • opschrift')
for sign,text in [(1,'CENTRAAL STATION'),(-1,'MIDDENSTATIE')]:
    b=city_parts()
    b.block(0,0,0,3.993,.111,.346,bluestone)
    letters(b,0,-.063,0,text,gold,.048)
    if sign==1:
        place(b,'Stationsnaam',0,-hd-.595,2.106)
    else:
        place(b,'Vroegere naam',hw+.469,0,2.106,pi/2)
for t in [-1,1]:
    b = city_parts()
    for u in (range(6,12) if t>0 else range(6)):
        x= (u-5.5)*1.029
        for z in [.519,2.091]:
            b.block(x,0,z+.536,.642,.144,1.131,pick(panes))
            b.block(x,.057,z+.483,.044,.188,.944,oak)
        b.block(x+.499,0,2.019,.132,.357,3.947,coping)
    place(b,'Dienstvleugel',0,hd,0)
    # Ironwork of the gallery at the zoo side.
    if t<0:
        for i in range(9):
            b=city_parts()
            bay(b,0,0,.392,.662,1.238,pick(panes))
            bay(b,0,0,2.312,.661,1.32,pick(panes))
            b.block(.47,0,2.116,.223,.341,3.964,coping)
            place(b,'Galerij • zoo',-hw,-4.337+i*1.057,0,-pi/2)
    b=city_parts()
    b.vertical(0,0,0,4.823,.413,stone,n=8)
    for h,r in [(1.223,.517),(1.963,.494),(4.086,.547),(4.761,.481)]:
        b.vertical(0,0,h,h+.144,r,coping,n=8)
    bell(b,0,0,4.736,.369)
    place(b,'Hoektoren',t*6.272,5.273)
tricolour('België',*station(-2.921,-5.853),7.815,.877,['202129','ffd34a','d82823'],heading+.233,vertical=True)
tricolour('Antwerpen',*station(3.235,-5.85),7.815,.884,['e4e4cd','d93222','e4e4cd'],heading+.04)

group('14  •  Treinhal')
# I-beam parabolic arches of the iron train shed, side panes and ridge
# lantern. Keep the lights behind the glass under the central band.
shed=city_parts()
for sign in [-1,1]:
    x=sign*5.978
    shed.block(x,21.033,.906,.462,31.967,1.91,brick)
    shed.block(x,21.033,2.633,.209,31.967,1.741,glass)
    for z in (1.463,1.82,2.041,3.387):
        shed.block(x,21.033,z,.641,31.979,.153,coping)
    for j in range(27):
        y=5.738+j*1.186
        shed.block(x,y,1.88,.754,.241,3.681,stone)
        shed.block(x,y,3.707,.177,.061,.642,iron)
        shed.block(x,y-.572,2.616,.243,.811,1.318,pick(panes))
        shed.block(x,y-.578,2.631,.592,.082,1.338,iron)
        shed.block(x,y-.581,.942,.521,.603,.771,bluestone)
        shed.block(x,y-.571,3.497,.848,1.166,.126,iron)
        if j%5==1:
            shed.block(x+sign*.471,y,1.428,.349,.351,2.679,stone)
            shed.vertical(x+sign*.461,y,2.765,3.148,.242,iron,.057,n=6)
            shed.vertical(x+sign*.462,y,3.148,3.309,.05,gold,n=5)
for k in range(18):
    a,b=k*pi/18,(k+1)*pi/18
    def section(alpha,y):
        return 6.141*cos(alpha),y,3.467+3.491*sin(alpha)
    for i in range(15):
        y=5.341+2.119*i
        m=verdigris if k in [0,1,7,10,16,17] else blue if i%3==1 else roofglass
        shed.add([section(u,v) for u,v in [(a,y),(a,y+2.121),(b,y+2.121),(b,y)]],[(0,1,2,3)],m)
        shed.tube(section(a,y),section(b,y),.093 if i%2 else .056,iron,n=5)
    shed.tube(section(a,5.313),section(a,37.122),.058,metal,n=5)
shed.block(0,21.337,7.012,1.238,31.367,.371,glass)
shed.block(0,21.337,7.213,1.368,31.542,.123,verdigris)
for sign in [-1,1]:
    for i in range(22):
        shed.block(sign*.634,6.237+i*1.411,7.036,.073,.081,.332,iron)
place(shed,'Clement Van Bogaert • overkapping')

group('15  •  Aankomst')
forecourt=city_parts()
forecourt.block(0,-13.674,-.047,28.389,19.163,.156,'Plein')
forecourt.block(9.31,11.936,-.029,4.977,42.496,.129,'Plein')
forecourt.block(10.611,3.629,.036,2.238,27.87,.013,'Asfalt')
forecourt.block(28.513,-1.321,.004,35.836,2.621,.113,'Asfalt')
forecourt.block(-.521,-22.969,-.051,96.11,4.327,.173,'Asfalt')
for k in (-1,1):
    forecourt.block(9.832*k,-13.231,.037,.482,13.91,.022,bluestone)
    forecourt.block(10.61+k*.964,3.663,.043,.05,27.646,.016,pearl)
    forecourt.block(28.561,-1.321+k*1.209,.062,35.947,.059,.017,pearl)
    forecourt.block(0,-22.972+k*1.971,.043,96.72,.09,.037,coping)
for j in range(36):
    x=-9.462+j*.541
    forecourt.block(x,-12.774,.037,.016,15.887,.013,'Kasseien')
for j in range(28):
    y=-6.01-j*.531
    forecourt.block(0,y,.041,19.673,.026,.013,'Kasseien')
for j in range(12):
    u=8.36+.212*j
    forecourt.block(u,-8.991,.055,.109,1.163,.017,pearl)
for i in range(10):
    forecourt.block(14.361,-2.338+i*.221,.063,1.621,.132,.019,pearl)
place(forecourt,'Ground cover • Astridplein')

for sign in [-1,1]:
    for j in range(7):
        x,y=station(sign*(8.887+.083*sin(.64*j)),-7.143-j*2.151)
        city_tree(x,y,.043,uniform(2.62,3.804),uniform(1.057,1.212),True,twigs=False)
        x,y=station(sign*7.936,-8.216-j*2.151)
        city_lamp(x,y,.051,1.381,'double',power=1.58,rot=heading+pi/2)
    for j in range(3):
        x,y=station(2.853*sign,-8.064-j*.471)
        city_planter(x,y,.046,.42,.353,.182,mat=bluestone,rot=heading)
    for u in (2.841,5.323):
        lamp('Gevel • steen',xyz(*station(u*sign,-6.991),.754),11.83,.812,'ffc792',
             xyz(*station(u*sign,-5.838),3.678))
    lamp('Boog',xyz(*station(1.648*sign,-5.936),2.284),4.819,.378,
         'ffe1a6',xyz(*station(1.553*sign,-5.713),4.393))
    lamp('Toren',xyz(*station(4.016*sign,-6.888),6.273),11.81,.864,
         'ffdb98',xyz(*station(3.091*sign,-5.721),6.159))
    lamp('Koepel',xyz(*station(3.976*sign,-3.293),7.603),36.504,1.415,
         'f6eedf',xyz(*station(1.771*sign,-1.9),9.077))


masts = city_parts()
for x in [-2.921,3.235]:
    masts.vertical(x,-5.85,7.364,7.941,.019,metal,n=5)
    masts.vertical(x,-5.85,7.929,8.013,.036,gold,n=6)
place(masts,'Vlaggenstokken')

# A paler band of roofs and two slender spires are visible behind the
# shed. The railway is kept open all the way to the edge of the set.
group('16  •  Zurenborg')
bricks=['ab6650','c57c5e','914535','865040','b45834','af7151','c27c61']
faience=['e0ceb1','eadbc4','b29c76','f2e5cf','b5c0b3','dbac7c','d0bfab']
roofs=['tile','slate','zinc','slate','792c29','984337','b48d67','505063']
for j,(d,veil) in enumerate([(47.19,.627),(40.419,.426),(33.658,.298),
                             (26.942,.192),(20.113,.098),(13.912,.066)]):
    row = District('Spoorlijn • stad',1920+j,veil)
    x = -51.
    while x<50.:
        w=uniform(1.441,3.634)
        v=d+uniform(-1.687,1.422)
        rx,ry=turn(0,0,-heading,x+w*.5-xo,v-yo)
        if v<36.983 and (abs(rx)<9.51 or (rx>0 and rx<13.641) or ry<8.462):
            x+=w+.141
            continue
        if v<19.183 and rx<0:
            x+=w+.23
            continue
        floors=antwerp.randint(3,6)
        h=floors*uniform(.531,.727)
        ang=uniform(-.374,.484)
        row.house(x+w*.5,v,-.328,w-.041,uniform(1.658,3.112),h,floors,
                  pick(bricks+faience),pick(roofs),ang,style=pick(['gable','front','hip','flat']),
                  rise=w*uniform(.201,.408),bays=antwerp.randint(3,5),chimneys=1)
        x += w+uniform(.013,.476)
skyline = District('De koekenstad • spitsen',1599,.285)
skyline.lantern(-8.341,26.351,0,7.922,1.231,'aa684d','slate')
skyline.lantern(-12.143,36.181,0,6.231,.961,'8b5343','copper',dome=True)
skyline.lantern(26.183,29.779,0,8.352,1.251,'bd8166','zinc')
for x,y,w,h in [(-23.74,31.138,3.137,7.214),(-15.42,37.396,3.141,6.843),
                 (-6.07,38.711,2.656,5.204),(23.782,32.516,3.33,6.299),
                 (16.291,39.341,3.061,7.241),(9.841,44.316,2.918,6.711)]:
    skyline.house(x,y,-.25,w,w*.679,h,12,pick(faience),pick(roofs),-.148,
                  bays=7,style='flat',chimneys=0)
ridge('Kempense zandgronden',1897,53.81,1.016,.383,.706,('496749','344f46'),trees=139)
ridge('Provincie',1951,71.831,1.351,.347,.798,('576863','3d614a'),trees=93)
for side in [-1,1]:
    for i in range(13):
        x,d=station(-7.781 if side<0 else 8.438,3.377+i*2.673)
        city_tree(x,d,.032,uniform(2.171,3.377),1.213,well=side>0,twigs=False)
for i in range(52):
    x,d=station(uniform(-23.431,-9.144),uniform(1.332,22.981))
    city_tree(x,d,-.081,uniform(2.474,5.821),uniform(1.11,1.618),twigs=False)


group('17  •  De Keyserlei en Carnotstraat')
# Shop houses have either a stone crow-stepped gable, or two low roof
# dormers on the commercial mansards. Each projects a different shadow.
def shop(x,d,rot,width,height,storeys,style,detail=True):
    b=city_parts()
    s=height/storeys
    a=width*.5
    front=-1.382
    wall=pick(bricks if random()<.59 else faience)
    mat=pick(roofs)
    trim=pick([coping,pearl,stone])
    b.block(0,0,.5*height-.036,width,2.761,height+.072,wall)
    b.block(0,front,.756,1.827*a,.103,1.326,pick([blue,glass,honey]))
    b.block(0,front-.021,.201,1.878*a,.137,.231,metal)
    for u in [-1,1]:
        b.block(u*a*.873,front-.058,.752,.142,.23,1.497,bluestone)
        b.block(u*a*.28,front-.064,.633,.058,.094,1.274,oak)
    b.block(0,front-.076,1.241,2*a,.207,.204,iron)
    b.block(0,front-.195,1.257,a,.027,.064,light)
    b.block(0,front-.029,1.413,2*a+.041,.282,.113,trim)
    if detail and random()<.83:
        canvas=pick(['b62f2c','1b5443','223744','a64134','cc7c28'])
        for j in range(11):
            u=(j-5)*width*.083
            shade=canvas if j%2 or j==0 else pearl
            b.add([(u+r*width*.0417,front+v,z) for r,v,z in [
                (-1,-.036,1.193),(-1,-.553,.94),(1,-.553,.94),(1,-.036,1.193)]],
                  [(0,1,2,3)],shade)
            b.block(u,front-.541,.864,.087*width,.031,.161,shade)
    slots = max(2,int(width/.729))
    for k in range(1,storeys):
        z=1.396+(k-1)*(height-1.402)/(storeys-1)
        high=(height-1.402)/(storeys-1)
        b.block(0,front-.017,z,width,.147,.074,trim)
        for i in range(slots):
            u=(i+.5-slots*.5)*width/slots
            w=.576*width/slots
            b.block(u,front-.067,z+high*.497,w+.096,.094,.68*high+.087,trim)
            b.block(u,front-.126,z+high*.503,w,.05,.69*high,pick(panes))
            b.block(u,front-.157,z+high*.561,w,.024,.037,oak)
            if detail:
                b.block(u,front-.161,z+high*.476,.029,.021,.596*high,oak)
                b.block(u,front-.19,z+high*.141,w+.157,.211,.067,pearl)
            if k==1 and i==0:
                b.block(u,front-.277,z+.061,w+.247,.46,.113,bluestone)
                for j in range(5):
                    b.block(u+(j-2)*.129,front-.436,z+.235,.026,.027,.296,iron)
                b.block(u,front-.439,z+.404,w+.269,.047,.046,iron)
    for side in (-1,1):
        if not detail or (side<0 and abs(rot)<1.5):
            continue
        for k in range(1,storeys):
            for i in range(3):
                z = 1.391+(height-1.382)*(k-.5)/(storeys-1)
                b.block(side*a,(i-1)*.697,z,.086,.407,.629*s,pick(panes))
    b.block(0,0,height,width+.061,2.981,.144,trim)
    if style=='step':
        for j in range(6):
            w=width*(1-j*.156)
            h=height+(.096+j*.207)*a
            b.block(0,front-.058,h,w,.256,.22*a,wall)
            b.block(0,front-.094,h+.113*a,w+.086,.324,.061*a,trim)
        b.block(0,front-.194,height+.461*a,.324*a,.073,.457*a,blue)
        b.block(0,front-.241,height+.469*a,.049,.048,.451*a,trim)
        b.vertical(0,front-.072,height+1.226*a,height+1.566*a,.06,gold,.012,n=6)
        frieze(b,0,0,[(height+.058,width,2.769),(height+1.14*a,.105,2.71)],mat)
    else:
        frieze(b,0,0,[(height,width,2.923),(height+.983,width*.873,1.729),
                      (height+1.272,width*.471,.867)],mat)
        for t in [-1,1]:
            b.block(t*a*.447,front+.261,height+.374,.419,.662,.582,wall)
            b.block(t*a*.447,front-.098,height+.374,.337,.059,.424,pick(panes))
            b.block(t*a*.447,front+.233,height+.697,.526,.823,.081,mat)
    b.block(-.518*a,.369,height+.909,.337,.394,1.638,wall)
    b.block(-.518*a,.369,height+1.77,.441,.496,.094,coping)
    if rot< -1.5:
        # The north side of this row faces the approach from the tram.
        b.block(0,1.391,.924,width,.059,1.886,wall)
        for j in range(storeys):
            z=.327+(height-.389)*j/storeys
            for i in range(3):
                x0 = (i-1)*width*.29
                b.block(x0,1.42,z+.43,.414,.062,.672,pick(panes))
                b.block(x0,1.47,z+.146,.561,.14,.088,pearl)
                b.block(x0,1.466,z+.54,.416,.048,.046,trim)
        for i in [-1,1]:
            b.block(i*a*.81,1.451,2.071,.089,.099,4.061,bluestone)
        b.block(0,1.479,height-.089,width+.041,.217,.167,coping)
        b.block(0,1.421,.26,width+.021,.081,.364,bluestone)
    place(b,'Winkelpand',x,d,0,rot)


for v in [6.121,-6.613]:
    x=12.803
    for j in range(10):
        w=uniform(2.43,3.356)
        high=uniform(4.343,6.194)
        shop(x+w*.5,v,0,w-.046,high,5,pick(['step','slate']),detail=j<6)
        x+=w
for i in range(4):
    shop(14.349,-19.094+3.039*i,-pi/2,2.929,uniform(4.371,6.554),
         5,'step' if i%2 else 'slate')
for u in range(7):
    x,d=station(12.796+3.292*u,1.439)
    city_tree(x,d,-.036,2.783,1.366,well=True,twigs=False)
    city_lamp(x+.361,d-.613,.008,1.432,'globe',power=.94)
for j in range(8):
    u=12.813+uniform(0,24.186)
    x,d=station(u,pick([-.726,-1.959]))
    saloon('Keyserlei',x,d,.069,.814,heading+(pi if j%2 else 0),
           pick(['26343b','ad4e3f','ddd0c1','425157','dfb149']))


# The clock face sits just above the gabled street. Emerald stones
# mark the diamond shops. Their signs are visible from the tram.
group('18  •  Diamantwijk')
jewel=city_parts()
for j in range(3):
    x = 13.742+j*.612
    ring = [(x-.206,-20.716,1.621),(x+.206,-20.716,1.621),(x+.347,-20.716,1.414),
            (x,-20.716,1.037),(x-.347,-20.716,1.414)]
    jewel.add(ring,[(4,3,2,1,0)],'2b7577')
    for i in range(5):
        jewel.tube(ring[i],ring[(i+1)%5],.021,gold,n=4)
    for k in range(2):
        jewel.tube(ring[k],ring[3],.014,pearl,n=4)
    jewel.tube(ring[2],ring[4],.018,pearl,n=4)
place(jewel,'Diamanten')
for i in range(6):
    shop(-13.894,-19.082+2.613*i,pi/2,2.553,uniform(3.687,6.712),pick([4,5]),
         pick(['step','slate','step']))
for k in range(8):
    shop(-17.138-3.153*k,-4.128,0,3.073,uniform(3.831,6.261),5,
         pick(['step','slate','step']),detail=k<3)
for j in [-1,1]:
    for i in range(7):
        u,v=(17.943+i*3.977)*j,-18.557
        x,d = station(u,v)
        row = District('Roosevelt',1932+i,.017)
        row.house(x,d,-.122,3.834,3.784,uniform(4.156,6.837),5,pick(bricks+faience),
                  pick(roofs),heading,style=pick(['front','gable','hip']),bays=5,rise=1.392)
        x,d=station(u+1.236,-20.849)
        city_tree(x,d,.051,uniform(2.721,3.776),1.333,well=True,twigs=False)

for k in range(2):
    for sign in [-1,1]:
        row=District('Diamant • binnenhof',1931+k,.041+k*.028)
        x=18.179
        while x<57.183:
            w=uniform(2.417,3.613)
            u,v=x+.5*w,-10.13-k*4.121+uniform(-.31,.381)
            row.house(*station(sign*u,v),-.166,w-.071,3.427,uniform(3.241,5.969),
                      5,pick(bricks+faience),pick(roofs),heading,style=pick(['gable','hip','flat']),
                      bays=4,rise=.979,chimneys=1)
            x+=w
            if random()<.36:
                city_tree(*station(sign*u,v-1.942),.011,uniform(1.129,2.497),1.172,twigs=False)

# 1897 entrance, a black wrought iron screen with gilded fins between
# pairs of stone-capped red brick piers. Trees rise over the zoo wall.
gate=city_parts()
for i in range(3):
    u=(i-1)*1.658
    for j in range(15):
        x=u+(j-7)*.094
        crown=2.167-.629*(x/2.271)**2+.081*cos(j*.582)
        gate.vertical(x,0,.019,crown,.023,iron,n=5)
        gate.vertical(x,0,crown,crown+.117,.044,gold,.004,n=5)
        if j:
            v=2.167-.629*((x-.094)/2.271)**2+.081*cos((j-1)*.582)
            gate.tube((x,0,crown-.194),(x-.094,0,v-.194),.044,iron,n=5)
    for z in [.313,1.168,1.337]:
        gate.block(u,0,z,1.492,.114,.061,metal)
for u in [-2.487,-.829,.829,2.487]:
    h = 2.119 if abs(u)>1 else 2.381
    gate.block(u,0,.5*h,.276,.443,h,brick)
    for z in [.148,.336,1.521,h,h+.196]:
        gate.block(u,0,z,.387,.469,.113,coping)
    gate.vertical(u,0,h+.222,h+.396,.227,metal,.038,n=7)
    gate.vertical(u,0,h+.376,h+.561,.094,gold,.06,n=6)
gate.block(0,-.067,1.863,1.473,.134,.539,iron)
letters(gate,0,-.157,1.877,'ZOO',gold,.079)
place(gate,'Dierentuin',-9.937,-2.286,.037,.964)
for item in range(17):
    city_tree(*station(uniform(-24.,-14.11),uniform(-3.154,4.317)),0,
              uniform(2.361,4.547),1.34,twigs=False)

group('19  •  Aansluiting')
# Low-floor Antwerp tram: five modules with clipped ends, flexible
# inter-car bellows, destination boxes, line colour and a pantograph.
def tram_car(u,v,length,t,angle):
    b = city_parts()
    a=.5*length
    b.block(0,0,.177,length,.429,.171,bluestone)
    b.block(0,0,.326,length,.462,.286,pearl)
    b.block(0,0,.44,length+.026,.478,.291,iron)
    b.block(0,0,.585,length+.034,.481,.072,pearl)
    b.block(0,0,.653,length*.671,.319,.094,zinc)
    for side in [-1,1]:
        n=5 if t%2==0 else 3
        for i in range(n):
            x=(i+.5-n*.5)*(length-.041)/n
            b.block(x,side*.246,.446,(length-.028)/n-.038,.031,.207,
                    pick([glass,blue,honey,honey]))
        for m in range(2):
            b.block(side*.241*a,side*.252,.324,.159,.019,.443,iron)
            b.block(side*.241*a+.076*(m-.5),side*.271,.372,.062,.017,.291,glass)
        b.block(0,side*.261,.603,length,.031,.037,'e9ad21')
        b.block(0,side*.264,.235,length,.03,.063,'f6bc19')
        b.block(0,side*.277,.266,.464,.021,.074,iron)
        b.block(0,side*.284,.256,.288,.017,.059,'ecae21')
        if t%2==0:
            for sign in [-1,1]:
                b.tube((sign*.671*a,side*.102,.137),(sign*.671*a,side*.217,.137),.096,
                       black_tire,n=9)
    if t<4:
        for j in range(5):
            b.block(a+j*.022,0,.393,.027,.39+.033*(j%2),.431,metal)
    if t==2:
        for sign in [-1,1]:
            b.tube((-.43,.096*sign,.617),(.369,.039*sign,.837),.016,iron,n=4)
            b.tube((.369,.039*sign,.837),(.071,.034*sign,1.13),.016,iron,n=4)
        b.block(.066,0,1.143,.089,.488,.03,metal)
    if t in [0,4]:
        q=-1 if t==0 else 1
        for style,z,h,w,offset in [(pearl,.216,.182,.449,.048),(iron,.451,.301,.467,.071),
                                   (glass,.433,.184,.403,.103),(pearl,.608,.064,.422,.036)]:
            b.block(q*(a+offset),0,z,.093,w,h,style)
        for side in [-1,1]:
            b.block(q*(a+.116),side*.156,.243,.048,.077,.061,light if t==0 else brick)
        b.block(q*(a+.144),0,.565,.037,.326,.048,gold)
    place(b,'De Lijn',u,v,.076,angle)


black_tire = '242428'
rail = city_parts()
pos = -8.79
for j,size in enumerate([1.587,.989,1.682,.989,1.587]):
    tram_car(pos+size*.5,-11.846,size,j,0)
    pos+=size+.112
# Lines cross the square before turning north along the bank of trees.
for t in [-1,1]:
    rail.block(-30.631,-11.846+t*.138,.053,67.001,.034,.027,metal)
    for j in range(17):
        a,b=.5*pi*j/17,.5*pi*(j+1)/17
        r=5.912+t*.138
        rail.tube((2.87+r*sin(a),-17.758+r*cos(a),.058),
                  (2.87+r*sin(b),-17.758+r*cos(b),.058),.019,metal,n=5)
    rail.block(8.782+t*.138,-19.934,.053,.027,4.36,.028,metal)
for x in [-10.914,-.627,6.554]:
    rail.vertical(x,-12.837,.027,1.338,.029,iron,.02,n=6)
    rail.tube((x,-12.839,1.279),(x,-11.547,1.268),.019,metal,n=4)
for j in range(9):
    x=-11.061+j*2.511
    for k in range(4):
        rail.block(x,-22.974+(k-1.5)*.351,.066,.171,.249,.026,pearl)
rail.block(-4.473,-11.849,1.227,18.28,.018,.017,iron)
place(rail,'Sporen')


# Signed cycle racks, benches, luggage and travellers make the small
# figures a measure of scale even when the tram is behind the card.
group('20  •  Op het plein')
yard=city_parts()
for sign in [-1,1]:
    for j in range(5):
        u,v=sign*(4.32+.872*j),-10.39
        if j%2:
            for k in range(4):
                yard.block(u,v-.091+.059*k,.181,.612,.046,.031,oak)
            for k in range(2):
                yard.block(u,v+.121,.264+.063*k,.611,.041,.053,oak)
            for t in [-1,1]:
                yard.vertical(u+t*.259,v+.069,.034,.272,.034,iron,n=5)
        else:
            city_planter(*station(u,v),.067,.756,.374,.197,mat=bluestone,rot=heading)
    for k in range(5):
        u,v=sign*(4.91+k*.591),-8.631
        yard.vertical(u,v,.047,.366,.037,metal,n=5)
        yard.vertical(u,v,.298,.394,.042,pearl,n=6)
for i in range(12):
    x,y=4.215+(i%6)*.653,-13.271-(i//6)*.614
    paint = pick(['a34245','e4b639','146474',iron,iron,'784137'])
    for sign in [-1,1]:
        archivolt(yard,x+sign*.149,y,.167,.093,.093,.019,.029,black_tire,12,0,tau)
    for u,v in [((-.149,.167),(-.064,.297)),((-.064,.297),(.016,.161)),
                ((-.149,.167),(.018,.161)),((.018,.161),(.108,.324)),
                ((-.064,.297),(.099,.297)),((.151,.167),(.087,.388))]:
        yard.tube((x+u[0],y,u[1]),(x+v[0],y,v[1]),.016,paint,n=4)
    yard.block(x-.067,y,.344,.097,.058,.037,oak)
    yard.block(x+.101,y,.381,.037,.137,.038,metal)
    yard.vertical(x-.067,y+.082,.055,.234,.02,metal,n=4)
for k in range(7):
    for i in (0,1):
        u,v=-6.71+1.647*k,-20.18-.427*i
        yard.block(u,v,.267,1.071,.183,.392,pick([bluestone,iron,coping]))
        yard.block(u,v,.503,1.141,.231,.079,coping)
place(yard,'Fietsenstalling')
waiting=[]
for i in range(29):
    u,v=uniform(-5.91,5.967),uniform(-9.927,-7.057)
    if abs(v+8.593)<.52 and abs(u)>2.332:
        continue
    waiting.append((*station(u,v),.041,antwerp.randint(1,3)))
for i in range(29):
    u,v=uniform(-6.733,3.871),uniform(-18.117,-13.067)
    waiting.append((*station(u,v),.04,antwerp.randint(1,4)))
for k in range(14):
    waiting.append((*station(-7.984+k*.619,-12.461+uniform(-.122,.094)),.043,pick([1,2])))
strollers('Reizigers',1873,waiting,['b75132','244256','366357','909ac1','f9d992',
                                  'ac803f','4291b4','7d3846'],scale=.295)
for j in range(6):
    x,y=station(-7.283+j*2.67,-13.184)
    lamp('Verlichte tram',xyz(x,y,.726),3.433,.516,'ffe1b4',xyz(x+.234,y+.811,.234))

# Neighbouring blocks reduce in scale away from the station. Following
# the back streets towards the camera, double rows enclose garden courts.
group('21  •  De stad')
roads=city_parts()
for j in range(6):
    d=-36.724-j*14.261
    roads.block(11.318,d,-.035,143.431,2.693,.108,'Asfalt')
    for t in [-1,1]:
        roads.block(11.318,d+.971*t,.021,143.431,.031,.018,coping)
    for k in range(34):
        x=-35.761+k*3.274
        roads.block(x,d,.038,1.379,.043,.022,pearl)
    for k in range(11):
        u=uniform(-18.,49.31)
        if min(abs(u-9.927),abs(u+16.71),abs(u-36.56))<2:
            continue
        saloon('Wagen',*station(u,d+pick([.616,-.578])),.016,uniform(.691,.917),
               heading+pick([pi,0]),pick(['4d302e','394952','b43929','6e818c','d1c7af']))
for axis in (9.927,-16.71,36.56):
    roads.block(axis,-60.894,-.011,3.123,79.911,.069,'Asfalt')
    for t in [-1,1]:
        roads.block(axis+t*1.387,-60.817,.025,.044,78.369,.013,pearl)
    for j in range(54):
        roads.block(axis,-22.814-j*1.43,.047,.054,.57,.023,coping)
for j in range(10):
    x=-4.014+j*1.478
    roads.block(x,-22.893,.068,.212,3.413,.024,'Kasseien')
for t in [-1,1]:
    for j in range(12):
        x=-20.732+j*3.861
        u,v=station(x,-23.13+t*.693)
        saloon('Roosevelt',u,v,.042,uniform(.753,.893),heading+(pi if t>0 else 0),
               pick(['254368','355b76','c74034','f2e6cb','326844','ccb593']))
    for j in range(8):
        u,v=station(-11.821+j*3.686,-22.961+t*1.994)
        city_lamp(u,v,.039,1.228,'modern',power=1.961)
place(roads,'Ground cover • Straten')

# The roofscape is interrupted by courtyards, street trees and terraces.
# Keep the closest street below the station steps even at high pitch.
for j in range(6):
    center=-30.39-j*14.261
    street=District('Stadsblok',1874+j,.032)
    ornaments=city_parts()
    for u0,u1 in [(-46.31,-19.311),(-14.2,7.314),(12.513,33.932),(39.128,78.315)]:
        if (j>2 and u1<0) or (j==1 and u0==12.513):
            continue
        for side in [-1,1]:
            x=u0
            while x<u1-1.7:
                w=uniform(2.281,4.067)
                if x+w>u1-1.917:
                    w=u1-x
                d=center+side*(2.381+uniform(-.063,.077))
                ax,ay=station(x+.5*w,d)
                x+=w
                if abs(ax)>37.193*(1.+ay/distance)+6.45 or ay< -108.121:
                    continue
                h=uniform(1.676,2.692) if not j else uniform(2.847,4.482)
                storeys=3 if h<3.551 else 4
                kind=pick(['gable','hip','hip','front','gable','flat'])
                depth=uniform(3.131,3.824)
                wall,slate=pick(bricks+faience),pick(roofs)
                rise=uniform(.898,1.492)
                if j==2 and side<0:
                    shop(x-w*.5,d,0,w-.143,h+.613,storeys,pick(['step','slate']),detail=False)
                else:
                    street.house(ax,ay,-.193,w-.07,depth,h,storeys,
                                 wall,slate,heading,style=kind,rise=rise,bays=4,
                                 chimneys=2 if j<3 else 1,dormers=j<=2)
                    if j<=3:
                        sx=x-w*.5
                        face=d-depth*.5
                        step=h/storeys
                        for row in range(storeys):
                            z=.247*step+step*row-.193
                            for l in range(4):
                                a=sx+(l-1.5)*(w-.07)/4
                                wid=min((w-.07)*.115,.45*step)
                                ornaments.block(a,face-.033,z-.041,wid+.134,.128,.064,coping)
                                ornaments.block(a,face-.028,z+.277*step,.034,.041,.541*step,coping)
                                ornaments.block(a,face-.043,z+.333*step,wid,.052,.033,coping)
                            if row==0:
                                ornaments.block(sx-w*.119,face-.056,step*.44,w*.167,.108,step*.941,oak)
                                ornaments.block(sx-w*.119,face-.113,step*.54,w*.104,.027,step*.451,glass)
                        if j>0 and random()<.683:
                            ornaments.block(sx,face-.209,step-.043,w*.84,.488,.082,bluestone)
                            ornaments.block(sx,face-.451,step+.309,w*.827,.044,.038,iron)
                            for l in range(13):
                                ornaments.block(sx+w*.068*(l-6),face-.445,step+.128,
                                                .028,.027,.342,iron)
                if side>0 and j<4:
                    city_tree(*station(x-.345,d+2.343),-.063,uniform(2.616,4.081),1.314,twigs=False)
                if side<0 and j<=2:
                    city_tree(*station(x-.748,d-2.351),-.062,uniform(2.597,4.019),1.213,twigs=False)
        if j<3:
            for i in range(10):
                u,v=station(u0+i*(u1-u0)/10,center)
                if abs(u)<32:
                    city_tree(u,v,-.063,uniform(2.171,3.372),1.513,twigs=False)
    if ornaments.vs:
        place(ornaments,'Ornamenten')


# Green island among the blocks of the old city. Viewed in relief at
# the lowest pitch, the paths converge around a copper bandstand.
group('22  •  Paviljoen')
park=city_parts()
park.block(0,0,-.063,22.191,10.241,.139,'82943a')
for d in [-1,1]:
    park.block(0,4.79*d,.029,22.035,.484,.047,'c7b081')
    park.block(10.666*d,0,.029,.581,9.72,.046,'c7b081')
for i in range(4):
    a=i*pi/2
    u,d=cos(a),sin(a)
    for t in [3,9]:
        v=t*.373+.382
        x,y=2.006*v*u-.31*d,v*d+.591*u
        city_lamp(*station(23.214+x,-44.68+y),.046,1.143,'globe',power=1.32)
park.block(0,0,.041,20.863,1.062,.028,'c7b081')
park.block(0,0,.049,1.079,9.661,.028,'c7b081')
for j in range(48):
    a,b=tau*j/48,tau*(j+1)/48
    for r,w,s,m in [(2.077,.247,.119,'72912e'),(1.73,.616,.111,'c7b081')]:
        if r>2 and j%12 in [0,1,10,11]:
            continue
        park.add([(u*cos(n),u*sin(n),s) for n,u in [(a,r),(a,r+w),(b,r+w),(b,r)]],[(0,1,2,3)],m)
lathe(park,0,0,[(.059,1.291),(.141,1.291),(.14,1.147),(.23,1.147),(.23,1.013),(.346,1.013)],
      coping,16)
for i in range(8):
    a=tau*i/8
    park.vertical(cos(a)*.91,sin(a)*.91,.332,1.396,.047,iron,n=6)
    park.vertical(cos(a)*.91,sin(a)*.91,1.173,1.348,.081,gold,n=6)
lathe(park,0,0,[(1.292,1.397),(1.434,1.387),(1.958,.423),(2.212,.152)],verdigris,8)
park.vertical(0,0,2.114,2.536,.038,gold,n=6)
park.vertical(0,0,2.499,2.622,.113,gold,.073,n=6)
place(park,'Plantsoen',23.214,-44.68)
for sx in [-1,1]:
    for sy in [-1,1]:
        for j in range(6):
            x,y=23.214+sx*(2.934+j*1.432),-44.68+sy*(3.296+.555*sin(j*1.37))
            city_tree(*station(x,y),.036,uniform(2.013,3.151),1.317,twigs=False)
            if j%2:
                city_planter(*station(x,-44.68+sy*.969),.013,1.374,.687,.223,rot=heading)
        lamp('Paviljoen',xyz(*station(23.214+sx*.628,-44.68+sy*.627),1.212),1.397,.339,
             'ffc673',xyz(*station(23.214,-44.68),.393))


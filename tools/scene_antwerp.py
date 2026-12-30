"""Antwerp • the great iron and stone domes of the Middenstatie, looking south-south-east.

The northern entrance faces Astridplein. Look obliquely down the west
side so the second entrance on Keyserlei and the glass train shed are
visible in the same frame. The facade is laid out on the original 77 by
66 metre footprint, in the smaller scale of this square. Past the zoo
lie the gasholders and turrets of Zurenborg, Berchem and the flat Kempen.
"""
from math import radians, hypot, tau, sqrt, atan2
from random import Random

from city_districts import District
from city_kit import city_paving, leaves
from city_plots import Plots
from civic import lathe, rings, frieze, arch, archivolt, polygon, strollers, saloon, tricolour, tyre_offset
from hillside import aim_camera

distance,pitch,focus = 236.314,13.,5.1
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,480)
import backdrop as bd

sc['orbit_target'] = tuple(xyz(0,0,focus))
antwerp = Random(1905)
uniform,random,pick = antwerp.uniform,antwerp.random,antwerp.choice
heading = -.382
xo,yo = .633,2.572
hw,hd = 6.409,5.493


def skip(n):
    """Pass over n draws of something that no longer shows. What follows stays as it was."""
    antwerp.getrandbits(32*n)


def turn(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a)


def station(x,y):
    return turn(xo,yo,heading,x,y)


def place(b,label,x=0,y=0,z=0,a=0):
    return b.draw(label,*station(x,y),z,a+heading)


# Level as far as the station front, then one falling sheet to the horizon.
lens = bd.Lens()
grond = lens.recede(12.,-.073,170.,.404)


def buiten(x,d,h,r=2.6):
    """Outside the picture, even with the phone tilted as far as it goes."""
    u,top = lens.see(x,d,h)
    k = lens.scale(d,h)
    left,right = (.067,.016) if d>0 else (.016,.067)
    return u+r*k< -22.9-left*abs(d)*k or u-r*k>22.9+right*abs(d)*k or top>1.+4e-4*abs(d)


def huis(row,x,d,z,w,depth,h,*args,**look):
    if not buiten(x,d,z+h+1.4):
        row.house(x,d,z,w,depth,h,*args,**look)


def linde(x,d,z,h,spread=1,well=False,*,blocks=None):
    """A street tree. Away from the lower edge every other spray goes and the rest grows to match."""
    if buiten(x,d,z+h,.45*h):
        return
    face,point = len(leaves.fs),len(leaves.vs)
    city_tree(x,d,z,h,spread,well,twigs=False,blocks=blocks)
    if d<-38.:
        return
    old = [([Vector(leaves.vs[k]) for k in f],i) for f,i in zip(leaves.fs[face:],leaves.ids[face:])]
    del leaves.vs[point:],leaves.fs[face:],leaves.ids[face:]
    count,leaf = 0,9
    for p,i in old:
        leaf = 0 if len(p)==3 else leaf+1
        count += leaf==0
        spray = leaf<(5 if h<2 else 6)
        if spray and count%2:
            continue
        leaves.face([p[0]+1.35*(q-p[0]) for q in p] if spray and leaf else p,i)
    first,_,root = leaves.crown_faces[-1]
    leaves.crown_faces[-1] = first,len(leaves.fs),root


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
city_paving(material('Plein'),.541,.531,heading-yaw)
def straten(i,j):
    x = -60.+i*3.1
    far = min(9.2,(12.2-yo+.3729*x)/.9279)
    return xyz(*station(x,-104.+(far+104.)*j/32),-.073)
grid_mesh('Road bed',40,32,straten,'Kasseien')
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
lathe(dome,0,0,profile,verdigris,60)
shell_faces=len(dome.fs)-2
for j in range(20):
    a=tau*j/20
    for (z,r),(h,k) in zip(profile,profile[1:]):
        dome.tube(((r+.021)*cos(a),(r+.021)*sin(a),z),
                  ((k+.021)*cos(a),(k+.021)*sin(a),h),.037,metal,n=6)
    if j%2:
        # Copper-framed dormers face out between pairs of ribs.
        dormer=city_parts()
        dormer.block(0,.154,8.056,.341,.452,.602,shadow)
        arch(dormer,0,-.076,7.943,.271,.446,.14,blue,10)
        archivolt(dormer,0,-.112,8.249,.137,.14,.061,.439,verdigris,12)
        for side in (-1,1):
            dormer.block(.158*side,-.088,8.09,.049,.051,.341,metal)
        dormer.block(0,-.097,7.92,.441,.149,.061,verdigris)
        dormer.vertical(0,.037,8.418,8.583,.032,gold,.013,n=6)
        bearing=a+pi/20
        place(dormer,'Koepel • dakkapel',3.149*cos(bearing),3.149*sin(bearing),a=bearing+pi/2)
for z,r,h,m in [(10.284,.818,.241,metal),(10.511,.861,.074,gold),(10.572,.772,.071,pearl)]:
    dome.vertical(0,0,z,z+h,r,m,n=24)
bell(dome,0,0,10.623,.681)
shell=place(dome,'Koperen dak')
for i in range(shell_faces):
    shell.data.polygons[i].use_smooth=True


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
# Each main bow springs from a pair of the masonry piers below it.
# Run the glazing bars over the whole elliptical vault, up to the lantern.
shed=city_parts()
first_bow,pitch_bow=5.738,1.186
near,far=first_bow-pitch_bow*.5,first_bow+pitch_bow*26.5
for sign in [-1,1]:
    x=sign*5.978
    shed.block(x,21.033,.906,.462,31.967,1.91,brick)
    shed.block(x,21.033,2.633,.209,31.967,1.741,glass)
    for z in (1.463,1.82,2.041,3.387):
        shed.block(x,21.033,z,.641,31.979,.153,coping)
    for j in range(27):
        y=first_bow+j*pitch_bow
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
def section(k,y):
    a=k*pi/32
    return 6.141*cos(a),y,3.467+3.491*sin(a)

for k in range(32):
    for i in range(14):
        y=near+2*pitch_bow*i
        end=min(y+2*pitch_bow,far)
        m=verdigris if k in (0,1,13,18,30,31) else glass if i%4==1 else roofglass
        shed.add([section(u,v) for u,v in [(k,y),(k,end),(k+1,end),(k+1,y)]],
                 [(0,1,2,3)],m)
        v=first_bow+2*pitch_bow*i
        shed.tube(section(k,v),section(k+1,v),.069,iron,n=6)
    shed.tube(section(k,near),section(k,far),.035,metal,n=5)
for y in (near,far):
    # A glazed end screen fills the crescent above the station roof.
    arch(shed,0,y,1.747,12.282,5.211,3.491,glass,32)
    for k in range(33):
        x,_,z=section(k,y)
        if k%2==0:
            shed.block(x,y,(z+1.747)*.5,.059,.151,z-1.747,iron)
        if k:
            shed.tube(section(k-1,y),section(k,y),.104,verdigris,n=6)
    for k in (0,3,6,9,12):
        w,_,z=section(k,y)
        shed.block(0,y,z,2*w,.146,.057,metal)
    shed.block(0,y,.846,12.236,.195,1.855,brick)
middle=(near+far)/2
shed.block(0,middle,7.012,1.238,far-near,.371,glass)
shed.block(0,middle,7.213,1.368,far-near+.168,.123,verdigris)
for sign in [-1,1]:
    for i in range(27):
        shed.block(sign*.634,first_bow+i*pitch_bow,7.036,.073,.081,.332,iron)
place(shed,'Clement Van Bogaert • overkapping')

group('15  •  Aankomst')
square=.031
boulevard=.0355
promenade=.0605
forecourt=city_parts()
# Carry the paving around the zoo gate and along both sides of the
# shed. The same finished levels set the feet, lamps, wheels and rails.
forecourt.block(0,-8.05,square-.078,28.389,25.6,.156,'Plein')
forecourt.block(10.372,8.5,square-.078,7.645,7.5,.156,'Plein')
forecourt.block(-39.174,-11.846,square-.078,49.96,1.093,.156,'Plein')
forecourt.block(29.162,1.198,square-.078,29.935,3.257,.156,'Plein')
for sign in (-1,1):
    forecourt.block(30.38*sign,-20.71,square-.078,32.371,1.479,.156,'Plein')
forecourt.block(10.611,.98,.036,2.238,22.54,.013,'Asfalt')
forecourt.block(28.513,-1.321,promenade-.079,35.836,2.621,.158,'Asfalt')
forecourt.block(-.521,-22.969,boulevard-.087,96.11,4.327,.174,'Asfalt')
place(forecourt,'Astridplein • voetpaden')
forecourt=city_parts()
for k in (-1,1):
    forecourt.block(9.832*k,-13.231,.037,.482,13.91,.022,bluestone)
    forecourt.block(10.61+k*.964,1.,.043,.05,22.3,.016,pearl)
    forecourt.block(28.561,-1.321+k*1.209,.062,35.947,.059,.017,pearl)
    forecourt.block(0,-22.972+k*1.971,.043,96.72,.171,.037,coping)
for j in range(12):
    u=8.36+.212*j
    forecourt.block(u,-8.991,.055,.109,1.163,.017,pearl)
for i in range(10):
    forecourt.block(14.361,-2.338+i*.221,.063,1.621,.132,.019,pearl)
place(forecourt,'Ground cover • Astridplein')

for sign in [-1,1]:
    for j in range(7):
        bank=10.741 if sign>0 and j>=3 else 8.887
        x,y=station(sign*(bank+.083*sin(.64*j)),-7.143-j*2.151+(.528 if j==2 else 0))
        city_tree(x,y,square,uniform(2.62,3.804),uniform(1.057,1.212),True,twigs=False)
        post=9.418 if sign>0 and j==3 else 7.936
        x,y=station(sign*post,-8.216-j*2.049-(.692 if j==2 else 0))
        city_lamp(x,y,square,1.381,'double',power=1.58,rot=heading+pi/2)
    for j in range(3):
        x,y=station(2.853*sign,-8.064-j*.471)
        city_planter(x,y,square,.42,.353,.182,mat=bluestone,rot=heading)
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

# The tracks leave the shed on a brick viaduct. Shops fill its arches.
group('16  •  Zoo en Zurenborg')
bricks=['ab6650','c57c5e','914535','865040','b45834','af7151','c27c61']
faience=['e0ceb1','eadbc4','b29c76','f2e5cf','b5c0b3','dbac7c','d0bfab']
roofs=['tile','slate','zinc','slate','792c29','984337','b48d67','505063']
berm=city_parts()
berm.block(0,21.325,square-.078,13.1,33.15,.156,bluestone)
for sign in (-1,1):
    for i in range(13):
        y=12.2+2.*i
        low,mid,high=(grond(station(6.5*sign,y+k)[1]) for k in (0.,1.,2.))
        berm.face([(6.5*sign,y,low-.2),(6.5*sign,y+2.,high-.2),(6.5*sign,y+2.,0),(6.5*sign,y,0)][::sign],brick)
        if sign>0 and mid<-.6:
            bow=[(6.53,y+1.+.7*cos(k*pi/6),.45*mid-(.2+.45*mid)*sin(k*pi/6)) for k in range(7)]
            berm.face([(6.53,y+.3,mid),(6.53,y+1.7,mid),*bow],honey if i%3 else blue)
place(berm,'Spoorwegviaduct')

# The rows of houses that stood here moved to the kit below.
skip(4093)
# Old trees of the zoo around the lawn and behind the temple.
for x,d,h,r in ((-12.1,11.3,3.3,1.3),(-6.19,15.62,3.9,1.35),(-6.3,11.7,3.,1.2),
                (-13.6,24.6,2.7,1.4),(-11.2,25.8,2.4,1.45),(-8.6,25.4,2.6,1.4),(-6.6,24.2,2.8,1.35)):
    linde(x,d,grond(d)+.02,h,r)
surface('Gazon','7f963f',.86,texture=('55702d',(1.7,1.7,1.7),.012))
surface('Zandpad','c9b48a',.9,texture=('a8926a',(5.,5.,5.),.006))
def gazon(i,j):
    x,d=station(-24.4+17.2*i/12,-2.4+15.*j/10)
    return xyz(x,d,grond(d)+.045)
grid_mesh('Road bed',12,10,gazon,'Gazon')
def laan(i,j):
    x,d=-9.45-.06*j+.7*(2*i-1),4.6+1.72*j
    return xyz(x,d,grond(d)+.075)
grid_mesh('Road bed',1,9,laan,'Zandpad')


group('17  •  De Keyserlei en Carnotstraat')
# Shop houses have either a stone crow-stepped gable, or two low roof
# dormers on the commercial mansards. Each projects a different shadow.
def shop(x,d,rot,width,height,storeys,style,detail=True,corner=False):
    b=city_parts()
    s=height/storeys
    a=width*.5
    front=-1.382
    wall=pick(bricks if random()<.59 else faience)
    if corner:
        wall=bricks[3]
    mat=pick(roofs)
    trim=pick([coping,pearl,stone])
    b.block(0,0,.5*height-.047,width,2.761,height+.094,wall)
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
                v=(i-1)*.697
                b.block(side*a,v,z,.086,.407,.629*s,pick(panes))
                if corner and side>0:
                    b.block(a+.075,v,z-.331*s,.207,.536,.063,trim)
                    b.block(a+.052,v,z+.334*s,.133,.501,.061,coping)
                    b.block(a+.051,v,z+.069*s,.048,.431,.033,oak)
                    for t in [-1,1]:
                        b.block(a+.023,v+.231*t,z,.104,.057,.629*s,coping)
    if corner:
        b.block(a+.027,0,.689,.113,2.533,1.373,iron)
        b.block(a+.065,0,1.254,.166,2.761,.143,coping)
        for i in (-1,0,1):
            b.block(a+.086,i*.784,.647,.052,.673,.951,honey if i else oak)
            b.block(a+.127,i*.784,.746,.052,.031,.738,metal)
        for t in [-1,1]:
            b.block(a,t*1.282,height*.5,.156,.154,height,trim)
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
    if not buiten(*station(x,d),height+1.3):
        place(b,'Winkelpand',x,d,0,rot)


for v in [6.121,-6.613]:
    x=12.803
    for j in range(10):
        w=uniform(2.43,3.356)
        high=uniform(4.343,6.194)
        shop(x+w*.5,v,0,w-.112,high,5,pick(['step','slate']),detail=j<6)
        x+=w
for i in range(4):
    shop(14.349,-19.094+2.996*i,-pi/2,2.872,uniform(4.371,6.554),
         5,'step' if i%2 else 'slate',corner=i==0)
# The trees and cars of this street are hidden behind the shops.
skip(35)


# The clock face sits just above the gabled street. Emerald stones
# mark the diamond shops. Their signs are visible from the tram.
group('18  •  Diamantwijk')
jewel=city_parts()
for u in (13.587,15.111):
    jewel.block(u,-20.622,1.449,.061,.254,.067,iron)
jewel.block(14.349,-20.699,1.449,1.936,.031,.067,iron)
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
    v=-19.082+2.613*i+(1.317 if i>=3 else 0)
    shop(-13.894,v,pi/2,2.499,uniform(3.687,6.712),pick([4,5]),
         pick(['step','slate','step']))
for k in range(8):
    shop(-17.138-3.153*k,-4.128,0,3.041,uniform(3.831,6.261),5,
         pick(['step','slate','step']),detail=k<3)
# The avenue trees stand between the shop fronts and the kerb. Leave
# enough room on both sides for the stone wells and the crown above.
fronts=Plots()
fronts.reserve(*station(-31.,-11.846),64.,.81,heading,fixed=True)
for j in [-1,1]:
    for i in range(7):
        u,v=(17.943+i*3.977)*j,-18.557
        x,d = station(u,v)
        row = District('Roosevelt',1932+i,.017,roof_course=.169)
        h=uniform(4.156,6.837)
        wall=pick(bricks if i%3==0 else faience)
        width,depth=3.786,2.978
        fronts.reserve(x,d,width,depth,heading)
        huis(row,x,d,-.122,width,depth,h,5,wall,pick(roofs),heading,
             style=pick(['front','gable','hip']),bays=5,rise=1.392,
             roof_detail=i<=2,skylights=i<=2)
        if i<=2:
            # A continuous shopfront facing the avenue. Centre each
            # transom and stone sill on its corresponding window bay.
            trim=city_parts()
            step=h/5
            trim.block(0,0,.476*step,3.749,.104,.939*step,bluestone)
            for col in range(-2,3):
                q=col*width/5
                trim.block(q,-.058,.497*step,.647,.061,.727*step,honey if col else oak)
                trim.block(q,-.083,.637*step,.671,.037,.051,iron)
                for level in range(1,5):
                    z=(level+.495)*step
                    trim.block(q,-.037,z-.297*step,.514,.142,.061,pearl)
                    trim.block(q,-.017,z+.096*step,.369,.049,.036,oak)
                    trim.block(q,-.023,z+.299*step,.479,.106,.067,coping)
            trim.block(0,-.041,step,3.89,.167,.112,coping)
            place(trim,'Roosevelt • gevels',u,v-depth*.5,-.122)
        x,d=station(u+.988,-20.713)
        linde(x,d,square,uniform(2.721,3.554),1.154,well=True,blocks=fronts)

for k in range(2):
    for sign in [-1,1]:
        row=District('Diamant • binnenhof',1931+k,.041+k*.028)
        x=18.179
        while x<57.183:
            w=uniform(2.417,3.613)
            # The narrow north court backs onto the tram reservation.
            u=x+.5*w
            v=-14.251+uniform(-.131,.134) if k else -9.667+uniform(-.04,.04)
            depth=2.709 if k else 1.866
            fronts.reserve(*station(sign*u,v),w-.134,depth,heading)
            huis(row,*station(sign*u,v),-.166,w-.134,depth,uniform(3.241,5.969),
                 5,pick(bricks+faience),pick(roofs),heading,style=pick(['gable','hip','flat']),
                 bays=4,rise=.979,chimneys=1)
            x+=w
            if random()<.36:
                skip(2)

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
place(gate,'Dierentuin',-9.937,-2.286,square,.964)
skip(102)

group('19  •  Aansluiting')
rail_top=.0665
wheel_r=.096
axle=.137
floor_z=rail_top+wheel_r-axle
wire_z=floor_z+1.143+.015+.009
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
                b.tube((sign*.671*a,side*.115,axle),(sign*.671*a,side*.161,axle),
                       wheel_r,black_tire,n=16)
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
    place(b,'De Lijn',u,v,floor_z,angle)


black_tire = '242428'
rail = city_parts()
pos = -8.79
for j,size in enumerate([1.587,.989,1.682,.989,1.587]):
    tram_car(pos+size*.5,-11.846,size,j,0)
    pos+=size+.112
# Track and contact wire take the same bend into the avenue.
radius=6.375
start=2.87
centre=-11.846-radius
def bend(a,r,z):
    return start+r*sin(a),centre+r*cos(a),z

for t in [-1,1]:
    rail.block(-30.631,-11.846+t*.138,rail_top-.023,67.002,.048,.046,metal)
    for j in range(25):
        a,b=.5*pi*j/25,.5*pi*(j+1)/25
        r=radius+t*.138
        rail.tube(bend(a,r,.049),bend(b,r,.049),.019,metal,n=6)
    rail.block(start+radius+t*.138,centre-41.211,.041,.034,82.422,.051,metal)
for i in range(11):
    x=-.627-5.945*i
    rail.vertical(x,-12.322,-.073,1.338,.029,iron,.02,n=6)
    rail.tube((x,-12.322,1.279),(x,-11.547,1.268),.019,metal,n=4)
    rail.vertical(x,-11.846,wire_z,1.279,.014,iron,n=5)
rail.block(-30.631,-11.846,wire_z,67.002,.018,.018,iron)
for i in range(9):
    a=.5*pi*i/8
    if i:
        rail.tube(bend(a-pi/16,radius,wire_z),bend(a,radius,wire_z),.011,iron,n=5)
    if i%4==0:
        u,v,_=bend(a,radius-1.,square)
        rail.vertical(u,v,square,1.338,.029,iron,.02,n=6)
        rail.tube((u,v,1.264),bend(a,radius+.18,wire_z),.016,metal,n=5)
rail.block(start+radius,centre-41.211,wire_z,.019,82.422,.018,iron)
for i in range(11):
    v=-26.237-i*7.282
    rail.vertical(8.163,v,-.073,1.319,.031,iron,.018,n=6)
    rail.tube((8.163,v,1.26),(start+radius+.136,v,wire_z),.018,metal,n=4)
place(rail,'Sporen')


# Signed cycle racks, benches, luggage and travellers make the small
# figures a measure of scale even when the tram is behind the card.
group('20  •  Op het plein')
yard=city_parts()
for sign in [-1,1]:
    for j in range(5):
        u,v=sign*(4.+.798*j),-10.39
        if j%2:
            for k in range(4):
                yard.block(u,v-.091+.059*k,.181,.612,.046,.031,oak)
            for k in range(2):
                yard.block(u,v+.121,.264+.063*k,.611,.041,.053,oak)
            for t in [-1,1]:
                yard.vertical(u+t*.259,v+.069,square,.298,.034,iron,n=5)
        else:
            city_planter(*station(u,v),square,.756,.374,.197,mat=bluestone,rot=heading)
    for k in range(5):
        u,v=sign*(4.91+k*.591),-8.631
        yard.vertical(u,v,square,.366,.037,metal,n=5)
        yard.vertical(u,v,.298,.394,.042,pearl,n=6)
bikes=city_parts()
for i in range(12):
    x,y=4.416+(i%6)*.608,-15.273-(i//6)*.614
    paint = pick(['a34245','e4b639','146474',iron,iron,'784137'])
    for sign in [-1,1]:
        hub=x+sign*.149
        archivolt(bikes,hub,y,.167,.093,.093,.019,.029,black_tire,16,0,tau)
        for spoke in range(4):
            a=spoke*pi/4
            bikes.tube((hub+.097*cos(a),y+.014,.167+.097*sin(a)),
                       (hub-.097*cos(a),y+.014,.167-.097*sin(a)),.004,metal,n=4)
    for u,v in [((-.149,.167),(-.064,.297)),((-.064,.297),(.016,.161)),
                ((-.149,.167),(.018,.161)),((.018,.161),(.108,.324)),
                ((-.064,.297),(.099,.297)),((.151,.167),(.087,.388))]:
        bikes.tube((x+u[0],y,u[1]),(x+v[0],y,v[1]),.016,paint,n=4)
    bikes.block(x-.067,y,.344,.097,.058,.037,oak)
    bikes.block(x+.101,y,.381,.037,.137,.038,metal)
    bikes.vertical(x-.067,y+.082,.055,.234,.02,metal,n=4)
    bikes.tube((x-.067,y+.082,.198),(x+.018,y,.161),.013,metal,n=4)
place(bikes,'Fietsen',0,0,square-.055)
for k in range(7):
    for i in (0,1):
        u,v=-6.71+1.647*k,-20.18-.427*i
        yard.block(u,v,.248,1.071,.183,.434,pick([bluestone,iron,coping]))
        yard.block(u,v,.503,1.141,.231,.079,coping)
place(yard,'Fietsenstalling')
waiting=[]
for i in range(29):
    u,v=uniform(-5.91,5.967),uniform(-9.927,-7.057)
    if abs(v+8.593)<.866 and abs(u)>2.332:
        continue
    waiting.append((*station(u,v),square,antwerp.randint(1,3)))
for i in range(29):
    u,v=uniform(-6.733,3.871),uniform(-18.117,-13.067)
    waiting.append((*station(u,v),square,antwerp.randint(1,4)))
for k in range(14):
    waiting.append((*station(-7.984+k*.619,-12.59+uniform(-.122,.094)),square,pick([1,2])))
strollers('Reizigers',1873,waiting,['b75132','244256','366357','909ac1','f9d992',
                                  'ac803f','4291b4','7d3846'],scale=.295)
for j in range(6):
    x,y=station(-7.283+j*2.67,-13.184)
    lamp('Verlichte tram',xyz(x,y,.726),3.433,.516,'ffe1b4',xyz(x+.234,y+.811,.234))

# Neighbouring blocks reduce in scale away from the station. Following
# the back streets towards the camera, double rows enclose garden courts.
group('21  •  De stad')
roads=city_parts()
asphalt=city_parts()
traffic=Plots()
for j in range(6):
    d=-36.724-j*14.261
    asphalt.block(11.318,d,-.035,143.431,2.693,.108,'Asfalt')
    for t in [-1,1]:
        roads.block(11.318,d+.971*t,.021,143.431,.031,.018,coping)
    for k in range(34):
        x=-35.761+k*3.274
        roads.block(x,d,.038,1.379,.043,.022,pearl)
    for k in range(11):
        u=uniform(-18.,49.31)
        if min(abs(u-9.927),abs(u+16.71),abs(u-36.56))<2:
            continue
        lane,length=pick([.616,-.578]),uniform(.691,.917)
        paint=pick(['4d302e','394952','b43929','6e818c','d1c7af'])
        if traffic.reserve(u,d+lane,length+.172,.471) and (j,k) in ((0,0),(0,1),(0,6),(0,8),(1,3),(2,1)):
            # The houses hide all the others.
            saloon('Wagen',*station(u,d+lane),.019-tyre_offset(length),length,
                   heading+(pi if lane>0 else 0),paint)
for axis in (9.927,-16.71,36.56):
    asphalt.block(axis,-60.894,-.033,3.123,79.911,.113,'Asfalt')
    for t in [-1,1]:
        roads.block(axis+t*1.387,-60.817,.025,.044,78.369,.013,pearl)
    for j in range(54):
        roads.block(axis,-22.814-j*1.43,.047,.054,.57,.023,coping)
for j in range(9):
    x=-4.259+j*.217
    roads.block(x,-22.969,boulevard,.124,3.413,.013,pearl)
for t in [-1,1]:
    for j in range(12):
        x=-20.732+j*3.861
        u,v=station(x,-22.969+t*.789)
        length,paint=uniform(.753,.893),pick(['254368','355b76','c74034','f2e6cb','326844','ccb593'])
        if j in (0,7):
            saloon('Roosevelt',u,v,boulevard-tyre_offset(length),length,heading+(pi if t>0 else 0),paint)
    for j in range(8):
        u,v=station(-11.821+j*3.686,-22.972+t*1.971)
        city_lamp(u,v,.0615,1.228,'modern',power=1.961)
place(asphalt,'Stad • rijbanen')
place(roads,'Ground cover • Straten')

# The roofscape is interrupted by courtyards, street trees and terraces.
# Keep the closest street below the station steps even at high pitch.
for j in range(6):
    center=-30.39-j*14.261
    street=District('Stadsblok',1874+j,.032,spaced_dormers=True,roof_course=.161)
    ornaments=city_parts()
    courts=Plots()
    lindens=[]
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
                depth=uniform(2.737,3.122)
                courts.reserve(ax,ay,w-.143,depth,heading)
                wall,slate=pick(bricks+faience),pick(roofs)
                rise=uniform(.898,1.492)
                if j==2 and side<0:
                    shop(x-w*.5,d,0,w-.143,h+.613,storeys,pick(['step','slate']),detail=False)
                else:
                    width=w-.192
                    huis(street,ax,ay,-.193,width,depth,h,storeys,
                         wall,slate,heading,style=kind,rise=rise,bays=4,
                         chimneys=2 if j<3 else 1,dormers=j<=2,roof_detail=j<=3)
                    balcony = 0<j<=3 and random()<.683
                    if j<=3 and not buiten(ax,ay,h+1.4):
                        sx=x-w*.5
                        face=d-depth*.5
                        step=h/storeys
                        # Of the rear rows only the top floors rise over the roofs in front.
                        for row in range(storeys-1 if j and side>0 else 0,storeys):
                            z=.247*step+step*row-.193
                            for l in range(4):
                                a=sx+(l-1.5)*width/4
                                wid=min(width*.115,.45*step)
                                ornaments.block(a,face-.033,z-.041,wid+.134,.128,.064,coping)
                                ornaments.block(a,face-.028,z+.277*step,.034,.041,.541*step,coping)
                                ornaments.block(a,face-.043,z+.333*step,wid,.052,.033,coping)
                            if row==0:
                                ornaments.block(sx-w*.119,face-.056,step*.44,w*.167,.108,step*.941,oak)
                                ornaments.block(sx-w*.119,face-.113,step*.54,w*.104,.027,step*.451,glass)
                        if balcony and side<0:
                            ornaments.block(sx,face-.209,step-.043,w*.84,.488,.082,bluestone)
                            ornaments.block(sx,face-.451,step+.309,w*.827,.044,.038,iron)
                            for l in range(13):
                                ornaments.block(sx+w*.068*(l-6),face-.445,step+.128,
                                                .028,.027,.342,iron)
                if side>0 and j<4:
                    # Beyond the first street the roofs in front hide this row.
                    h=uniform(2.616,4.081)
                    if j==0:
                        lindens.append((*station(x-.345,d+2.571),h,1.213))
                if side<0 and j<=2:
                    lindens.append((*station(x-.748,d-2.351),uniform(2.597,4.019),1.146))
        if j<3:
            # The trees in the garden courts are out of sight.
            skip(2*sum(abs(station(u0+i*(u1-u0)/10,center)[0])<32 for i in range(10)))
    for x,d,h,spread in lindens:
        linde(x,d,-.073,h,spread,blocks=courts)
    if ornaments.vs:
        place(ornaments,'Ornamenten')


# Green island among the blocks of the old city. Viewed in relief at
# the lowest pitch, the paths converge around a copper bandstand.
group('22  •  Paviljoen')
park=city_parts()
lawn=.0065
park.block(0,0,lawn-.0695,22.191,10.241,.139,'82943a')
for d in [-1,1]:
    park.block(0,4.79*d,.029,22.035,.484,.047,'c7b081')
    park.block(10.666*d,0,.029,.581,9.72,.046,'c7b081')
for i in range(4):
    a=i*pi/2
    u,d=cos(a),sin(a)
    for v in (2.711,4.117):
        x,y=1.69*v*u-.68*d,v*d+.683*u
        city_lamp(*station(23.214+x,-44.68+y),lawn,1.143,'globe',power=1.32)
park.block(0,0,.026,20.863,1.062,.058,'c7b081')
park.block(0,0,.031,1.079,9.661,.064,'c7b081')
lathe(park,0,0,[(0.,2.346),(.072,2.346)],'c7b081',48)
place(park,'Plantsoen • wandelpaden',23.214,-44.68)
park=city_parts()
for j in range(48):
    a,b=tau*j/48,tau*(j+1)/48
    if j%12 not in [0,1,10,11]:
        park.add([(u*cos(n),u*sin(n),z) for z in (.071,.119)
                  for n,u in [(a,2.077),(a,2.324),(b,2.324),(b,2.077)]],
                 [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'72912e')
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
            x,y=23.214+sx*(2.934+j*1.328),-44.68+sy*(3.296+.555*sin(j*1.37))
            linde(*station(x,y),lawn,uniform(2.013,3.151),1.317)
            if j%2:
                city_planter(*station(x,-44.68+sy*1.281),lawn,1.374,.687,.223,rot=heading)
        lamp('Paviljoen',xyz(*station(23.214+sx*.628,-44.68+sy*.627),1.212),1.397,.339,
             'ffc673',xyz(*station(23.214,-44.68),.393))


# Behind the zoo the brick city runs on past the ring road into flat farmland.
# The bearings are pressed together. Their order from left to right holds, give or take a degree or two.
group('23  •  Zurenborg, Berchem en de Kempen')
stad = bd.City('Zurenborg',1905,near=12.,far=88.,top=.43,level=-.073,turn=heading+.14,shrink=.42,start=-10.,
               storey=.56,pitch=.4,street=.58,cell=(8.4,7.),haze=(.03,.19),paint=60.)
kempen = bd.plain('Kempen',1897,near=46.,far=170.,top=.404,turn=.5,shrink=.3,cell=(9.,6.4),
                  haze=(.09,.29),fill=False)
stad.base,kempen.base = lambda d: grond(d)-.03,lambda d: grond(d)-.06


def gashouder(h):
    """The cast-iron guide frame of a gasholder. The bell has sunk to the ground."""
    b,r,n,m = city_parts(),.34*h,14,'52635d'
    lathe(b,0,0,[(0,.92*r),(.2*h,.92*r),(.25*h,.55*r),(.26*h,.02*r)],'8d5341',24)
    ring = [(r*cos(tau*k/n),r*sin(tau*k/n)) for k in range(n)]
    for p,q in zip(ring,ring[1:]+ring[:1]):
        b.vertical(*p,0,h,.024*h,m,.016*h,n=5)
        for z in (.33,.66,.98):
            b.tube((*p,z*h),(*q,z*h),.013*h,m,n=4)
        for z in (0,.33,.66):
            b.tube((*p,z*h),(*q,(z+.32)*h),.006*h,m,n=3)
            b.tube((*q,z*h),(*p,(z+.32)*h),.006*h,m,n=3)
    return b


def herenhuis(h,tone,cap,side=1,trim='f3ead8'):
    """A Zurenborg town palace: a gabled front and a round corner turret."""
    b,w = city_parts(),.62*h
    m = bd.facade(tone,.29,.38,pane=(.5,.64),frame=trim,lit=.36)
    b.block(0,0,.3*h,w,.95*w,.6*h,m)
    b.block(0,0,.6*h,1.04*w,w,.03*h,trim)
    frieze(b,0,.02*h,[(.61*h,1.02*w,.97*w),(.83*h,.5*w,.1*w)],cap)
    # The stepped gable stands before the roof.
    for k in range(4):
        b.block(-side*.16*w,-.49*w,(.68+.07*k)*h,(.6-.14*k)*w,.1*w,.075*h,tone)
        b.block(-side*.16*w,-.49*w,(.72+.07*k)*h,(.64-.14*k)*w,.12*w,.016*h,trim)
    x,y = side*.44*w,-.42*w
    lathe(b,x,y,[(0,.17*w),(.72*h,.17*w)],m,10)
    lathe(b,x,y,[(.72*h,.2*w),(.745*h,.2*w),(.8*h,.15*w),(.92*h,.05*w),(h,.005*w)],cap,10)
    return b


def tempel():
    """The Egyptian temple of 1856: painted columns between two walls, one red-rimmed cornice."""
    b = city_parts()
    muur,rood,blauw = 'f0e4c6','bf4040','2f659c'
    b.block(0,.75,.82,4.3,1.5,1.64,muur)
    b.block(0,-.03,.74,2.5,.06,1.48,'smoke')
    for x in (-1.69,1.69):
        b.block(x,-.46,.82,.92,.92,1.64,muur)
        for k,(z,m) in enumerate(((.42,'a8683c'),(.86,blauw),(1.28,rood))):
            b.block(x,-.93,z-.2,.8,.03,.03,blauw)
            for i in (-1,0,1):
                b.block(x+.24*i,-.93,z+.02*(i+k)%.05,.11,.03,.27-.05*(i==k-1),m if i else 'c99a3e')
    for i,x in enumerate((-.93,-.31,.31,.93)):
        b.vertical(x,-.72,0,1.3,.115,muur,.1,n=8)
        for z in (.3,.95):
            lathe(b,x,-.72,[(z,.125),(z+.08,.125)],blauw,8)
        lathe(b,x,-.72,[(1.26,.11),(1.42,.14),(1.63,.21)],blauw if i in (1,2) else '4a7465',8)
    b.block(0,-.45,1.72,4.34,.98,.2,muur)
    frieze(b,0,.28,[(1.8,4.4,2.54),(1.92,4.42,2.56),(2.12,4.7,2.84)],muur)
    b.block(0,.28,2.16,4.78,2.92,.09,rood)
    b.block(0,.28,2.2,4.54,2.68,.05,'8b867e')
    for s in (-1,1):
        b.face([(0,-1.02,1.86),(.95*s,-1.09,2.02),(.95*s,-1.15,2.1),(0,-1.15,2.1)][::s],blauw)
    b.block(0,-1.11,1.97,.2,.06,.2,rood)
    return b


def districtshuis():
    """Borgerhout town hall: brick banded with white stone, a belfry on the corner, a white lantern."""
    b,wit,brick = city_parts(),'f0e6d2','b05c45'
    m = bd.facade(brick,.32,.5,pane=(.5,.62),frame=wit,lit=.4)
    b.block(-.45,.2,1.1,3.3,1.7,2.2,m)
    for z in (.55,1.1,1.65,2.2):
        b.block(-.45,.2,z,3.36,1.76,.05,wit)
    frieze(b,-.45,.2,[(2.22,3.4,1.86),(3.4,3.1,.06)],slate_tone)
    for k in range(5):
        b.block(-2.08,.2,2.34+.26*k,.18,1.8-.37*k,.27,brick)
        b.block(-2.08,.2,2.47+.26*k,.22,1.86-.37*k,.05,wit)
    for x in (-1.3,-.3):
        polygon(b,[(x-.26,2.2),(x+.26,2.2),(x+.26,2.6),(x,2.98),(x-.26,2.6)],-.7,.5,wit)
        b.block(x,-.71,2.46,.2,.04,.3,'cool')
    x,y = 1.45,-.35
    b.block(x,y,1.95,1.06,1.06,3.9,m)
    for z in (.9,1.75,2.6,3.15):
        b.block(x,y,z,1.12,1.12,.06,wit)
    b.block(x,y,3.92,1.24,1.24,.16,wit)
    b.face([(x+.25*cos(k*pi/6),y-.55,2.88+.25*sin(k*pi/6)) for k in range(12)],'honey')
    for i in (-1,1):
        for j in (-1,1):
            p = x+.52*i,y+.52*j
            lathe(b,*p,[(3.6,.13),(4.24,.13)],wit,6)
            lathe(b,*p,[(4.24,.17),(4.78,.01)],slate_tone,6)
    for z,r,h,cap in ((4.,.37,.62,.45),(4.95,.2,.36,.27)):
        lathe(b,x,y,[(z,r),(z+h,r)],wit,8)
        for k in range(8):
            q = turn(x,y,k*pi/4+pi/8,0,-.86*r)
            b.vertical(*q,z+.1*h,z+.75*h,.24*r,'honey',.24*r,n=4)
        lathe(b,x,y,[(z+h,cap),(z+h+.14,.72*cap),(z+h+.34,.3*cap)],slate_tone,8)
    lathe(b,x,y,[(5.6,.08),(6.2,.01)],slate_tone,6)
    return b


def basiliek(h):
    """The Sacred Heart in Berchem: a steep brick front, a round stair turret and a slate fleche."""
    b,w,l = city_parts(),.31*h,.8*h
    b.block(0,0,.25*h,w,l,.5*h,'redbrick')
    b.add([(-.54*w,-l/2,.5*h),(.54*w,-l/2,.5*h),(0,-l/2,.75*h),(-.54*w,l/2,.5*h),(.54*w,l/2,.5*h),(0,l/2,.75*h)],
          [(0,3,5,2),(4,1,2,5)],'slate')
    polygon(b,[(-.55*w,.49*h),(.55*w,.49*h),(0,.79*h)],-l/2-.02*h,.04*h,'redbrick')
    b.face([(.5*w,l/2,.5*h),(-.5*w,l/2,.5*h),(0,l/2,.74*h)],'redbrick')
    for s in (-1,1):
        b.block(s*.68*w,.04*l,.11*h,.36*w,.92*l,.22*h,'redbrick')
        b.face([(s*.5*w,-.42*l,.33*h),(s*.9*w,-.42*l,.215*h),(s*.9*w,.5*l,.215*h),(s*.5*w,.5*l,.33*h)][::s],'slate')
        for k in range(6):
            b.block(s*.5*w,(.16*k-.36)*l,.4*h,.02*h,.045*h,.11*h,'smoke')
    for z in (.18,.42,.5):
        b.block(0,-l/2-.01*h,z*h,1.05*w,.03*h,.01*h,'stone')
    arch(b,0,-l/2-.03*h,.21*h,.34*w,.25*h,.12*h,'honey')
    arch(b,0,-l/2-.03*h,0,.24*w,.13*h,.06*h,'smoke')
    x,y = -.52*w,-l/2
    lathe(b,x,y,[(0,.05*h),(.66*h,.05*h)],'redbrick',8)
    lathe(b,x,y,[(.6*h,.056*h),(.62*h,.056*h)],'stone',8)
    lathe(b,x,y,[(.66*h,.066*h),(.88*h,.003*h)],'slate',8)
    lathe(b,0,-.46*l,[(.72*h,.026*h),(.84*h,.026*h)],'slate',6)
    lathe(b,0,-.46*l,[(.84*h,.045*h),(h,.002*h)],'slate',6)
    lathe(b,0,l/2,[(0,.42*w),(.42*h,.42*w)],'redbrick',8)
    lathe(b,0,l/2,[(.42*h,.46*w),(.62*h,.03*w)],'slate',8)
    return b


def provinciehuis(h):
    """The white provincial hall, a slab that turns as it climbs, pierced by triangles."""
    b,n,wit = city_parts(),14,'f3f3ef'
    s,licht = h/n,Random(2019)
    for k in range(n):
        a = .42-.045*k
        q = [turn(0,0,a,u*(2.05+.02*k),v*.74) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for i,(p,r) in enumerate(zip(q,q[1:]+q[:1])):
            b.face([(*p,k*s),(*r,k*s),(*r,(k+1)*s),(*p,(k+1)*s)],wit)
            if i == 2:
                continue
            m = 14 if i%2 == 0 else 5
            e = [(r[j]-p[j])/m for j in (0,1)]
            o = [.012*c/hypot(*e) for c in (e[1],-e[0])]
            for j in range(m):
                f = [(p[0]+e[0]*(j+t)+o[0],p[1]+e[1]*(j+t)+o[1],(k+z)*s) for t,z in ((.5,.12),(.88,.84),(.12,.84))]
                b.face(f,'honey' if licht.random()<.3 else '46586a')
        b.face([(*p,(k+1)*s) for p in q],'e4e2dc')
    b.block(2.6,1.,.4,3.6,2.2,.8,wit)
    return b


slate_tone = '4b5064'
r = Random(1905)


def rand(x):
    return 82.+4.*sin(.11*x+.6)+2.4*sin(.31*x)


def buurt(x,d):
    u,v = turn(0,0,-heading,x-xo,d-yo)
    return (v>(9.3 if u>7. else 39. if u>-7. else 9.3 if u>-25. else -1.5) and d<rand(x)
            and not buiten(x,d,grond(d),3.5))


def wijken(x,d):
    u,v = turn(0,0,-heading,x-xo,d-yo)
    if -25.<u<-7. and v<27.:
        return 'park'
    if d>rand(x)-12.:
        # The housing slabs stand on the Borgerhout side.
        return r.choice(('villas','villas','park','quarter','estate' if x<-18. else 'villas'))
    return r.choice(('old','quarter','quarter','quarter','old','park'))


def zet(name,u,top,b,a=0.,**look):
    x,d = stad.spot(u,top)
    look.setdefault('haze',.75*stad.air(d))
    return stad.put(b,x,d,a,name=name,**look)


stad.reserve(*station(0,24.),16.5,32.,heading)
stad.reserve(-9.6,15.6,6.6,7.4)
# A lawn before the palaces of Cogels-Osylei keeps their fronts in view.
stad.reserve(-9.8,37.6,8.4,5.6)
zet('Zoo • Egyptische tempel',-6.35,.5125,tempel(),-.12,haze=0.,flood=.25,scale=1.1)
for k,(u,top,h,tone,cap) in enumerate(((-7.1,.4735,3.3,'efe6d6','4b5064'),(-6.05,.4745,3.7,'b05c45','5d8f80'),(-4.95,.473,3.4,'e0b77a','8f4536'),
                                       (-6.6,.465,3.5,'c2745a','4b5064'),(-5.5,.4655,3.8,'f3ecdf','5d8f80'),(-4.45,.4645,3.3,'a4553f','4b5064'))):
    zet('Cogels-Osylei',u,top,herenhuis(h,tone,cap,1 if k%2 else -1),.16*(-1)**k)
zet('Gashouder • Zurenborg',-7.95,.4525,gashouder(5.1),flood=.4)
zet('Gashouder • Zurenborg',-6.15,.448,gashouder(4.5),flood=.4)
zet('Sint-Norbertus',-3.8,.442,bd.church(5.6,1,wall='redbrick',roof='slate',cap='slate',head='spire'),-.6,flood=.3)
zet('Kievitplein',-2.85,.4715,bd.skyscraper(5.2,1.5,1.1,style='stone',tone='8a8e96',podium=False,pitch=.2,storey=.26),.3)
zet('Kievitplein • hotel',-2.05,.476,bd.skyscraper(4.2,1.6,1.,style='ribbon',tone='efece4',podium=False),-.1)
zet('Berchem • Post X',2.6,.4298,bd.skyscraper(3.5,1.5,1.,style='ribbon',podium=False),.2)
zet('Berchem • Post X',3.4,.4302,bd.skyscraper(2.6,2.1,1.,style='glass',podium=False),.2)
zet('Heilig-Hartbasiliek',15.2,.4545,basiliek(5.8),-.35,flood=.3)
zet('Provinciehuis',19.2,.4655,provinciehuis(5.),haze=.1)
zet('Districtshuis Borgerhout',-17.3,.472,districtshuis(),.2,flood=.25)
zet('Heilige Familie en Sint-Cornelius',-12.6,.47,bd.church(6.6,1,wall='redbrick',roof='slate',cap='slate',head='spire'),.55,flood=.25)
for u,h in ((-20.4,4.4),(-19.2,3.7)):
    zet('Deurne',u,.4505,bd.skyscraper(h,1.8,.9,style='slab',podium=False),.3)
stad.avenue([(-13.2,37.),(-11.,50.),(-8.6,66.),(-6.8,86.)],1.5)
stad.fill(kinds=wijken,where=buurt,apron=.5,walls=('ad5a42','e6dac6','dcc39c','f0e8da','b2664e','e2d3b6','cdaa7e'),
          roofs=('4a4e64','434860','a5452f','5d5560','545a70','964a38','4f5368'),trees=('47653a','64813f','38573a','7b9349'),
          old=('gabled','gable','gable'),roof=('gable','gable','flat','hip'),floors=(3,4,4),rise=.46,
          leafy=1.,lit=.36,lamps=12,paving='9c9494',lawn='7d9548')
stad.stats()

# Sand, meadows and pine woods, not a hill as far as Mechelen and Lier.
def verte(name,u,top,b,haze=.35,**look):
    x,d = kempen.spot(u,top)
    bd.put(b,name,x,d,grond(d)-.1,haze=haze,paint=True,**look)


verte('Mortsel • Agfa',-5.3,.4135,bd.chimney(3.4),.3)
verte('Mortsel • Agfa',-4.95,.4135,bd.skyscraper(1.8,1.5,.8,style='slab',podium=False),.35)
verte('Mechelen • Sint-Romboutstoren',4.3,.4115,bd.tower(2.5,.85,wall='sandstone',trim='stone',head='merlons',share=.95),.3,flood=.3)
for u,h,head in ((-10.2,2.5,'spire'),(-15.6,2.2,'needle'),(4.95,2.3,'spire'),(12.75,2.4,'needle'),(17.7,2.6,'spire'),(21.2,2.1,'needle')):
    verte('Kempen • dorpskerk',u,.4105,bd.tower(h,.17*h,wall='sandstone',cap='slate',head=head,share=.52,storeys=3),.4,flood=.3)
for u in (13.45,13.8):
    verte('Boom • steenbakkerij',u,.4115,bd.chimney(2.7,tone='9a5a44',bands=None,lights=False))
for u,a in ((-14.1,.2),(-13.,.9),(-11.8,1.5),(16.9,.5),(18.6,1.2),(19.9,.1)):
    verte('Windpark',u,.4085,bd.turbine(3.6,angle=a,tone='a9b4bd'),.2)
kempen.fill(kinds=lambda x,d: r.choices(('field','copse','village','villas'),(.74,.18,.02,.06))[0],
            where=lambda x,d: d>rand(x) and not buiten(x,d,grond(d),4.5),paving='a39a72',glow=.1,lamps=0,leafy=.22,
            crops=('86a445','a9b35c','6f933c','c2b368','94a94a'),walls=('b4694c','e8dfd0','c98362'),
            roofs=('a5523c','6a5058','565a70'),trees=('47653a','5f7c40','38573a'))
kempen.stats()
bd.hills('Kempense bossen',[(-27,.28),(-20,.34),(-13,.25),(-6,.3),(1,.24),(8,.28),(15,.33),(21,.27),(27,.3)],
         d=186.,foot=.4042,haze=.4,woods=('46604a','5d7a56'),seed=7,lights=60)

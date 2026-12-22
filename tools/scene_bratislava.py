"""Bratislava • Hrad, the cathedral and the Danube from Petržalka.

A compressed cross-section of the hill. Two independent sets of walls
surround the high court. The road, tram, promenade and boat share a
riverside axis, independent of that of the castle or the cathedral.
"""
from math import atan2, exp, hypot, radians, sqrt, tau
from random import Random

from civic import arch, archivolt, frieze, lathe, polygon, ribbed_roof, rings, saloon, strollers, tricolour, tyre_offset
from city_districts import District, ridge
from city_plots import Plots, fit_plot
from hillside import aim_camera

dist, angle, focus = 240.55,6.929,3.49
aim_camera(xyz(0,-dist*cos(radians(angle)),focus+dist*sin(radians(angle))),
           angle,349.24)
sc['orbit_target']=tuple(xyz(0,0,focus))
rng=Random(1563)
choose, uniform, random=rng.choice,rng.uniform,rng.random


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def line(b,x,y,z,w,d,h,m):
    b.block(x,y,z+h/2,w,d,h,m)


def span(b,p,q,z,w,h,m):
    x,y=p
    u,v=q
    a=atan2(v-y,u-x)
    t=city_parts()
    t.block(0,0,z+h/2,hypot(u-x,v-y),w,h,m)
    b.add([(*move((x+u)/2,(y+v)/2,a,i,j),k) for i,j,k in t.vs],t.fs,m)


group('11  •  Mramor a pálená hlina')
for name,hi,lo,rough,metal,shine in [
        ('Bratislava','fffbef','ecdecd',.856,0,.014),
        ('Jura','e6c8a1','af9472',.743,0,.013),
        ('Morava','d2b196','886c5b',.921,0,.0),
        ('Mramor','fff1ce','dabb94',.723,0,.024),
        ('Koruna','ffd457','cb7e1b',.378,.735,.164),
        ('Ostenie','ffeac0','c4b5a4',.595,0,.012),
        ('Líška','c54b24','853327',.684,.039,.006),
        ('Strecha','df5321','ab291b',.664,.051,.012),
        ('Hrebeň','f07738','bc4128',.681,.081,.035),
        ('Brána','563328','281423',.562,.109,.024),
        ('Meď','5e9690','205957',.444,.389,.012),
        ('Žľab','463636','271c21',.392,.427,.0),
        ('Tieň','2f455b','1d2130',.318,.377,.0),
        ('Modrá','698294','243948',.24,.359,.028),
        ('Oheň','fac471','723617',.214,.437,.897),
        ('Západ','b87440','612f22',.214,.311,.429),
        ('Sviečky','ffe099','f99e40',.319,.251,2.144)]:
    surface(name,hi,rough,metal,(lo,(6.811,4.377,3.107),.018),shine)

white,buff,stone,cream='Bratislava','Jura','Morava','Mramor'
gold,edge,tile,crown,ribs='Koruna','Ostenie','Líška','Strecha','Hrebeň'
wood,patina,iron,dark,blue='Brána','Meď','Žľab','Tieň','Modrá'
warm,wine,fire='Oheň','Západ','Sviečky'
glass=[blue,blue,dark,dark,dark,dark,wine,warm]
for clay in (tile,crown):
    city_bond(city_material(clay),course=.087)
city_bond(city_material(stone),True)


def casement(b,x,y,z,w,h,*,trim=edge,pane=None,detail=False):
    # Reveal, recessed sash, transom, small limestone sill.
    pane=pane or choose(glass)
    b.block(x,y-.006,z,w+.044,.031,h+.057,trim)
    b.add([(x+u*w,y-.024,z+v*h) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],
          [(0,1,2,3)],pane)
    b.block(x,y-.023,z-h*.5-.021,w+.078,.083,.028,trim)
    if detail:
        b.block(x,y-.029,z,.012,.014,h,trim)
        b.block(x,y-.029,z+h*.155,w,.014,.016,trim)
        b.block(x,y-.017,z+h*.5+.037,w+.058,.075,.029,trim)


def finial(b,x,d,z,s=1):
    lathe(b,x,d,[(z+h*s,w*s) for h,w in [
        (0,.018),(.078,.012),(.115,.038),(.141,.032),
        (.153,.009),(.238,.002)]],gold,7)


# Four wings leave a hole right through to the parade ground.
group('12  •  Bratislavský hrad')
centre=(-3.436,5.185)
turn=.401
seat=6.498


def hrad(u,v):
    return move(*centre,turn,u,v)


def palace(b,label,u=0,v=0,a=0):
    return b.draw(label,*hrad(u,v),seat,turn+a)


def portal(b,y):
    arch(b,0,y-.041,0,.539,.806,.251,wood)
    archivolt(b,0,y-.137,.541,.27,.267,.081,.145,buff)
    for s in [-1,1]:
        b.block(.307*s,y-.053,.27,.081,.159,.542,buff)
        b.block(.316*s,y-.078,.54,.121,.168,.043,cream)
        b.block(.352*s,y-.066,.04,.192,.174,.08,stone)
    b.block(0,y-.096,.849,.089,.151,.128,cream)
    b.block(0,y-.063,.261,.016,.05,.522,iron)
    for z in [.197,.407]:
        b.block(0,y-.067,z,.528,.048,.023,iron)


# Paler belt courses and a more articulated central bay distinguish the
# Danube elevation. The terrace entrance is under a carved royal mantle.
for j,(u,v,a,w,d,bays) in enumerate([
        (0,-2.571,0,8.522,2.098,13),(3.198,0,pi/2,4.938,2.122,9),
        (0,2.571,pi,8.522,2.098,13),(-3.198,0,-pi/2,4.938,2.122,9)]):
    b=city_parts()
    y=-d/2
    line(b,0,0,-.083,w,d,3.23,white)
    for z,f,h,m in [(0,.042,.178,buff),(.187,.08,.038,edge),
                    (.886,.061,.044,cream),(2.956,.078,.041,edge),
                    (3.054,.122,.052,cream),(3.126,.179,.053,iron)]:
        b.block(0,0,z,w+f,d+f,h,m)
    for k in range(bays):
        x=(k-(bays-1)*.5)*(w-1.012)/bays
        if not j and not x:
            portal(b,y)
        else:
            casement(b,x,y,.51,.172,.267,trim=cream)
        for floor,z in enumerate([1.29,2.032,2.673]):
            if not j and not x and floor==0:
                polygon(b,[(-.138,1.27),(0,1.124),(.138,1.27),(.138,1.46),(-.138,1.46)],
                        y-.084,.093,buff)
                archivolt(b,0,y-.093,1.334,.093,.11,.021,.046,gold,8,0,tau)
                finial(b,0,y-.082,1.394,.797)
            else:
                casement(b,x,y,z,.187,[.397,.354,.273][floor],detail=not j and floor<2)
    # Hip slopes, dormers, ridge tiles and brick vent pots.
    frieze(b,0,0,[(3.138,w+.164,d+.184),(3.202,w+.122,d+.128),
                  (4.006,w-1.476,.097)],tile if j%2 else crown)
    b.block(0,0,4.011,w-1.466,.137,.072,ribs)
    for s in [-1,1]:
        for v0 in [-1,1]:
            b.tube((s*(w*.5+.044),v0*(d*.5+.064),3.207),
                   (s*(w*.5-.761),v0*.042,4.017),.028,ribs,n=5)
    for k in range(1,bays-1,2):
        x=(k-(bays-1)*.5)*(w-1.303)/bays
        b.block(x,y+.231,3.391,.208,.354,.211,tile)
        arch(b,x,y+.048,3.307,.12,.141,.06,dark,5)
        frieze(b,x,y+.228,[(3.491,.258,.413),(3.573,.05,.191)],iron)
    for x in [-1.936,1.816] if j%2==0 else [0]:
        line(b,x,.031,3.821,.177,.229,.497,white)
        b.block(x,.031,4.293,.228,.283,.055,tile)
    palace(b,'Palác • krídlo',u,v,a)

# One medieval keep on the SW corner. Three smaller turrets, with
# bracketed balconies and small gilded finials, complete the silhouette.
for sx in [-1,1]:
    for sy in [-1,1]:
        keep=sx==sy==-1
        top=4.361 if keep else 4.03
        w=1.452 if keep else 1.013
        u=sx*(4.292-w*.456)
        v=sy*(3.621-w*.456)
        b=city_parts()
        if keep:
            line(b,0,0,.009,w,w,top,white)
            for z in [.122,.882,2.957,3.097]:
                b.block(0,0,z,w+.118,w+.118,.075,cream if z>.15 else buff)
        else:
            frieze(b,0,0,[(2.872,w-.081,w-.081),(3.107,w+.1,w+.1),
                          (3.223,w+.111,w+.111)],cream)
            line(b,0,0,3.193,w,w,top-3.19,white)
        for z,s,h,m in [(top-.676,.074,.067,buff),(top-.107,.061,.044,cream),
                        (top-.033,.123,.07,edge),(top+.031,.18,.052,iron)]:
            b.block(0,0,z,w+s,w+s,h,m)
        ht=.989 if keep else .783
        frieze(b,0,0,[(top+.043,w+.169,w+.169),(top+.117,w+.113,w+.113),
                      (top+ht,.043,.043)],crown)
        for iu in [-1,1]:
            for iv in [-1,1]:
                b.tube((iu*(w*.5+.049),iv*(w*.5+.049),top+.117),
                       (0,0,top+ht),.022,ribs,n=5)
        finial(b,0,0,top+ht-.03,1.13)
        palace(b,'Korunná veža' if keep else 'Nárožná veža',u,v)
        for a in [0,pi/2,pi,-pi/2]:
            b=city_parts()
            for x in [-.211,.211]:
                arch(b,x,-w*.5-.013,top-.554,.168,.341,.084,choose(glass),6)
                archivolt(b,x,-w*.5-.042,top-.297,.084,.084,.028,.06,buff,7)
                b.block(x,-w*.5-.027,top-.572,.229,.091,.032,edge)
            if keep and a in (0,-pi/2):
                for z in [.533,1.361,2.122,2.674,3.355]:
                    casement(b,0,-w*.5,z,.139,.213,trim=buff)
            palace(b,'Veža • okná',u,v,a)

b=city_parts()
line(b,0,0,-.219,12.78,11.713,.224,'dbbb97')
b.block(0,0,-.842,12.64,11.645,1.508,stone)
for side in [-1,1]:
    b.block(0,side*5.883,-.006,12.73,.214,.489,buff)
    b.block(0,side*5.896,.218,12.839,.253,.055,cream)
    b.block(side*6.344,0,.038,.171,11.812,.436,stone)
    b.block(side*6.381,0,.233,.211,11.865,.047,cream)
palace(b,'Čestné nádvorie')

# Water and promenade continue beyond the frame, even at the travel stops.
bank_angle=-.149


def shore(u,v=0):
    return move(0,-16.13,bank_angle,u,v)


def cross(u,v):
    return move(0,0,-bank_angle,u,v+16.13)


group('13  •  Nábrežie')
grid_mesh('Inlet',102,89,lambda i,j:xyz(-138+276*i/102,-158+217*j/89,0),'Fjord')
grid_mesh('Road bed',96,45,lambda i,j:xyz(*shore(-154+308*i/96,63*j/45),.855),'b39d82')


# Replace the almost conical profile of the hill with two shoulders.
# The ledge at the top meets all four corners of the built curtain wall.
group('14  •  Hradný vrch')
surface('Lúka','9ca252',.91,texture=('535c31',(.758,.483,.927),.1))


def hill(x,d):
    u,v=move(0,0,-turn,x-centre[0],d-centre[1])
    q=hypot(.914*max(0,abs(u)-6.181), max(0,abs(v)-5.608))
    t=max(0,(u-6.26))
    noise=.33*cos(.931*x+.336*d)+.241*sin(1.428*d-.483*x)+.118*cos(2.461*d)
    shoulder=1.644*exp(-((x+13)**2+(d+1)**2)/26.)
    return max(.711,5.513-.432*q-.614*t-.051*q*q+min(1,.256*q)*(noise+shoulder))


def bluff(i,j):
    x=-25+.408*i
    d=-13.7+.421*j
    return xyz(x,d,hill(x,d))


grid_mesh('Sunlit hillside',94,83,bluff,'Lúka')
# Stepped defence, south gate and round corner bartizans.
rampart=[(-11.32,-4.97),(-9.284,-7.714),(-5.624,-7.831),
         (-4.849,-7.021),(.787,-7.006),(1.393,-7.545),
         (6.694,-7.413),(7.498,-6.334),(7.316,1.737)]
b=city_parts()
for j,(p,q) in enumerate(zip(rampart,rampart[1:])):
    z=(5.062,5.748,6.04,6.123,6.123,5.779,5.458,5.614)[j]-seat
    span(b,p,q,-4.119,.441,z+4.119,stone)
    span(b,p,q,z-.074,.508,.098,buff)
    span(b,p,q,z+.024,.401,.047,cream)
    if j in (1,3,5):
        for k in range(10):
            v=k*.09+.094
            x,y=(a+v*(c-a) for a,c in zip(p,q))
            b.block(x,y-.214,z-.226,.053,.043,.153,iron)
palace(b,'Opevnenie')
for k,u,v,z,s in [(1,-9.144,-7.727,6.288,.715),(5,1.628,-7.336,6.203,.449),
                  (7,7.305,-6.28,6.015,.623)]:
    b=city_parts()
    lathe(b,0,0,[(2.64,s*1.271),(z-.313,s),(z-.154,s*1.061),
                  (z-.081,s*1.102),(z,s*1.099)],buff,12)
    lathe(b,0,0,[(z-.031,s*1.192),(z+.073,s*1.18),(z+.889*s,.04)],tile,12)
    for j in range(7):
        a=tau*j/14-pi*.988
        b.vertical(cos(a)*s,sin(a)*s,z-.557,z-.378,.047,iron,n=5)
    finial(b,0,0,z+s*.897,.854)
    b.draw('Bašta',*hrad(u,v),0,turn)

for u in [-5.125,4.816]:
    # Square gateway guardhouses by the ceremonial terrace.
    b=city_parts()
    b.block(0,0,.474,1.381,1.098,.957,white)
    b.block(0,0,.924,1.526,1.23,.091,cream)
    frieze(b,0,0,[(.957,1.582,1.285),(1.419,.421,.05)],tile)
    for x in [-.437,.02,.45]:
        casement(b,x,-.549,.469,.174,.329)
    palace(b,'Strážnica',u,-5.171)
for u in [-4.5,-3.74,3.849,4.511]:
    b=city_parts()
    b.block(0,0,.337,.199,.197,.682,cream)
    b.block(0,0,.612,.258,.257,.088,edge)
    lathe(b,0,0,[(.731,.087),(.79,.141),(.925,.084),(.984,.032)],buff,6)
    palace(b,'Váza',u,-5.831)

# St Martin’s wide gabled hall faces upstream. A gilded model of
# St Stephen’s crown sits on a small cushion atop the copper spire.
group('15  •  Dóm svätého Martina')
church=(5.848,-6.712)
axis=.202
plinth=1.101


def dome(b,label,x=0,d=0,a=0):
    return b.draw(label,*move(*church,axis,x,d),plinth,axis+a)


def lancet(b,x,y,z,w,h,light):
    b.block(x,y-.011,z+h*.386,w+.072,.058,h*.772,buff)
    polygon(b,[(x-w*.5-.036,z+.754*h),(x+w*.5+.036,z+.754*h),
               (x,z+h+.087)],y-.041,.086,buff)
    pts=[(-.5,0),(.5,0),(.5,.758),(.371,.85),(0,1),(-.37,.85),(-.5,.758)]
    b.add([(x+u*w,y-.054,z+v*h) for u,v in pts],[tuple(range(len(pts)))],light)
    b.block(x,y-.072,z+h*.43,.025,.043,h*.86,edge)
    for v in [.4,.78]:
        b.block(x,y-.068,z+v*h,w,.032,.026,edge)
    b.block(x,y-.041,z-.036,w+.139,.148,.064,cream)
    for s in [-1,1]:
        b.tube((x,y-.067,z+h*.879),(x+s*w*.291,y-.067,z+.778*h),.021,cream,n=5)


b=city_parts()
line(b,3.184,.108,-.119,4.791,3.215,3.481,cream)
for z,r in [(.169,.189),(1.227,.135),(3.231,.157)]:
    b.block(3.184,.108,z,4.791+r,3.228+r,.119,buff)
for i in range(6):
    x=1.036+i*.893
    for s in [-1,1]:
        y=.108+s*1.636
        frieze(b,x,y,[(.021,.319,.492),(.865,.291,.473),(2.879,.213,.363),
                      (3.331,.141,.301)],buff)
        for z in [1.29,2.476,3.181]:
            b.block(x,y,z,.32,.481,.057,cream)
    if i<5:
        lancet(b,x+.446,-1.513,1.268,.419,1.488,choose([dark,blue,wine,warm]))
# Return the gable into the side of the clock tower, clear of the dial.
ribbed_roof(b,3.232,.112,(3.277,5.021,3.47),(5.494,4.98,.113),
            [1.035+.497*j for j in range(10)],tile,crown)
b.block(3.232,.112,5.489,5.038,.148,.121,ribs)
for j in range(4):
    x=1.284+.994*j
    b.block(x,-.961,3.937,.286,.474,.342,iron)
    frieze(b,x,-.984,[(4.061,.339,.455),(4.287,.057,.249)],patina)
    b.block(x,-1.208,3.988,.141,.029,.193,blue)
# Polygonal chancel a little lower than the nave.
lathe(b,5.628,.108,[(0,1.321),(3.116,1.311)],cream,8,pi/8)
lathe(b,5.628,.108,[(3.119,1.514),(4.784,.087)],tile,8,pi/8)
for k in range(8):
    t=tau*k/8+pi/8
    b.vertical(5.628+cos(t)*1.287,.108+sin(t)*1.287,.08,3.147,.1,buff,n=6)
dome(b,'Loď')

b=city_parts()
line(b,0,0,-.381,1.857,1.857,6.285,white)
for s in [-1,1]:
    for v in [-1,1]:
        line(b,s*.881,v*.881,.031,.206,.206,5.779,cream)
for h,w,k,m in [(.23,2.023,.315,stone),(1.116,1.959,.11,buff),(3.17,1.954,.094,buff),
                (4.052,2.004,.117,cream),(5.401,1.963,.085,buff),(5.731,2.094,.093,buff),
                (5.826,2.163,.103,cream),(5.92,2.181,.093,patina)]:
    b.block(0,0,h,w,w,k,m)
frieze(b,0,0,[(5.954,2.208,2.208),(6.515,1.417,1.417),(6.718,1.221,1.221)],patina)
lathe(b,0,0,[(6.117,.949),(6.578,.841),(6.713,.707),(6.824,.63),
              (7.099,.482),(9.284,.051)],patina,8,pi/8)
for k in range(8):
    a=pi/8+k*pi/4
    u,v=cos(a),sin(a)
    b.tube((u*.5,v*.5,7.05),(u*.054,v*.054,9.288),.019,'99a993',n=5)
    if k%2==0:
        b.vertical(u*.627,v*.627,6.57,7.038,.063,gold,.012,n=6)
for s in [-1,1]:
    for v in [-1,1]:
        x,y=s*.902,v*.902
        line(b,x,y,5.823,.168,.171,.331,cream)
        frieze(b,x,y,[(6.132,.267,.262),(6.811,.029,.029)],patina)
        finial(b,x,y,6.788,.711)
lathe(b,0,0,[(9.222,.029),(9.297,.105),(9.33,.104),
              (9.379,.052),(9.416,.154),(9.497,.131),(9.571,.161)],gold,10)
for k in range(4):
    a=pi*.5*k
    b.tube((.138*cos(a),.138*sin(a),9.562),(0,0,9.696),.027,gold,n=5)
b.tube((0,0,9.681),(-.038,0,9.866),.022,gold,n=6)
b.tube((-.091,0,9.794),(.047,0,9.816),.018,gold,n=6)
dome(b,'Koruna')

for a in [0,-pi/2,pi/2,pi]:
    b=city_parts()
    y=-.937
    if a in [0,-pi/2]:
        lancet(b,0,y,1.684,.391,1.017,choose([blue,wine]))
        if a: portal(b,y)
    for u in [-.205,.205]:
        lancet(b,u,y,4.395,.226,.762,dark)
    # Outward-facing clock, bronze surround, raised hands.
    b.tube((0,y,3.563),(0,y-.04,3.563),.296,gold,n=18)
    b.tube((0,y-.036,3.563),(0,y-.065,3.563),.248,dark,n=18)
    for k in range(12):
        t=tau*k/12
        b.block(.199*cos(t),y-.066,3.563+.199*sin(t),.03,.021,.036,cream)
    for u,z in [(-.1,.086),(.163,.06)]:
        b.tube((0,y-.084,3.563),(u,y-.084,3.563+z),.019,gold,n=6)
    dome(b,'Hodiny',a=a)
b=city_parts()
# The octagonal chancel extends beyond the east gable.
line(b,2.658,.011,-.439,9.338,4.549,.452,'bca793')
dome(b,'Podhradie')


# Layers of red roofs. The old town becomes less saturated and more
# tightly spaced with distance. The long sightline from the quay to the
# cathedral stays open where the road meets the SNP bridge.
group('16  •  Staré Mesto')
walls=['e6b660','e8d09d','f6e3d1','dfbb95','edbb86','faf0d8',
       'd3977c','deb475','e9d5c0','e9c2a8','fcde9c','bbc3a0']
roofs=[tile,crown,'c7532f','924437','ae4526','944021','a94435','a33519',
       'bb512a','843638','424553']
# The quay and Staré Mesto use different bearings. Reserve the landing,
# the two churchyards and the bridge approach before filling the blocks.
plots=Plots()
plots.reserve(*shore(0,6.927),114,4.455,bank_angle,fixed=True)
plots.reserve(*move(*church,axis,2.658,.011),9.416,4.624,axis,fixed=True)
plots.reserve(*centre,13.441,12.363,turn,fixed=True)
plots.reserve(*hrad(-1.963,-6.912),19.368,2.617,turn,fixed=True)
plots.reserve(15.18,-7.84,4.276,17.872,.133,fixed=True)
belfries=[(11.982,3.413,4.07),(32.744,3.679,5.621),(-18.134,11.681,5.563)]
for x,d,h in belfries:
    plots.reserve(x,d,1.716,1.716,.213,fixed=True)


frontages=Plots()


def grove(x,d,z,h,spread):
    # Keep the trunk clear of the street façades and neighbouring trunks.
    if plots.reserve(x,d,.394,.394):
        city_tree(x,d,z,h,spread,twigs=False,blocks=frontages)


for j,(d,haze) in enumerate([(-6.915,.012),(-2.534,.025),(1.471,.059),
                             (5.582,.081),(9.376,.103),(13.431,.144),
                             (18.748,.183),(24.92,.217),(31.812,.321)]):
    row=District('Staré Mesto',1845+j,haze,spaced_dormers=True)
    a=0 if j<3 else uniform(-.005,.005)
    x=-60
    while x<60:
        w=uniform(2.133,4.16) if j<6 else uniform(3.441,6.872)
        u=x+w*.5
        x+=w+uniform(.042,.52)
        v=d+a*u+.31*sin(u*.183)+.069*sin(u*.516+j)
        depth=uniform(2.393,3.422) if j<6 else uniform(3.266,4.723)
        if -14.89-w/2<u<4.951+w/2 and -3.991-depth/2<v<13.086+depth/2:
            continue
        if 4.38-w/2<u<12.39+w/2 and v<-3.244:
            continue
        if -14.8<u<4.49 and v<0 and hill(u,v)>3.763:
            continue
        if v<3.154 and 12.376-w*.5<u<17.362+w*.5:
            continue
        if cross(u,v)[1]<6.573:
            continue
        n=choose([2,3,3,4] if j<6 else [3,3,4,4,5])
        h=n*uniform(.591,.771)
        z=max(.777,hill(u,v)-.443)
        if v<1:
            n=min(n,3)
            h=n*.794
        wall,roof,tilt=choose(walls),choose(roofs),uniform(-.141,.129)
        style,bays=choose(['gable','gable','hip','hip','front']),choose([3,4,5])
        plant=random()<.33 and j<4
        width,length=fit_plot(w,depth,tilt)
        if not plots.reserve(u,v,width+.093,length+.093,tilt):
            continue
        frontages.reserve(u,v,width+.093,length+.093,tilt)
        row.house(u,v,z,width,length,h,n,wall,roof,tilt,style=style,bays=bays,
                  dormers=j<4,chimneys=1,roof_detail=j<4)
        if z>1:
            # The steep side of a block can fall away by more than a floor.
            b=city_parts()
            line(b,0,0,.817,width-.042,length-.042,z-.809,stone)
            b.draw('Staré Mesto • sokel',u,v,0,tilt)
        if plant:
            x,y=u+.239*w,v-.5*depth-.294
            grove(x,y,max(.841,hill(x,y)-.114),uniform(1.978,3.178),1.22)


# Low gables down at the landing, behind the double avenue.
front=District('Podhradie',1552,.004,spaced_dormers=True)
u=-53.
while u<51.:
    w=uniform(2.129,4.267)
    v=7.013+.091*sin(u)+.228*sin(u*.253)
    x,d=shore(u+w/2,v)
    if x<-14.91 or 1.817>x>-12.682 or x>19.114:
        n=choose([2,3,3]) if abs(x)<13 else choose([3,3,4,5])
        depth,h=uniform(2.568,3.391),n*uniform(.682,.781)
        wall,roof,tilt=choose(walls),choose(roofs),uniform(-.072,.067)
        width,length=fit_plot(w,depth,tilt)
        front.house(x,d,.847,width,length,h,n,wall,roof,bank_angle+tilt,
                    style=choose(['hip','hip','gable']),bays=4,chimneys=2,dormers=True,
                    roof_detail=True)
    u+=w+uniform(.058,.243)

# The small copper onion caps of the inner city sit among these roofs.
for i,(x,d,h) in enumerate(belfries):
    row=District('Zvonica',1616+i,.067+.155*max(0,d/29.))
    b=city_parts()
    line(b,0,0,0,1.159,1.159,h,cream)
    for z in [h-1.389,h-.129,h]:
        b.block(0,0,z,1.266,1.266,.127,buff)
    for x0 in [-.208,.208]:
        arch(b,x0,-.59,h-1.141,.163,.64,.081,dark)
    lathe(b,0,0,[(h+y,w) for y,w in [(.023,.971),(.181,.643),
                 (.323,.367),(.619,.596),(.869,.551),(1.091,.273),
                 (1.378,.166),(1.406,.273),(1.812,.252),(1.892,.381),
                 (2.046,.351),(2.271,.099),(2.531,.042)]],patina,8,pi/8)
    finial(b,0,0,h+2.537,1.137)
    if i==1:
        b.vs=[(u*.754,v*.754,w*1.141) for u,v,w in b.vs]
    if i==2:
        b.vs=[(u*1.24,v*1.24,w*.899) for u,v,w in b.vs]
    row.finish(b,x,d,.822,.213)

ridge('Devín',244,43.974,2.851,1.062,.393,
      ['486143','2d5442','515e34','555b32'],trees=73)
ridge('Malé Karpaty',310,57.291,2.851,1.661,.513,
      ['455263','394d66','685571','555574'],trees=40)

group('17  •  Lístie')
for j in range(324):
    x=uniform(-22.716,9.939)
    d=uniform(-10.23,18.747)
    u,v=move(0,0,-turn,x-centre[0],d-centre[1])
    if abs(u)<6.94 and abs(v)<6.134:
        continue
    if abs(u)<7.726 and -8.154<v<-5.013:
        continue
    if 3.15<x<10 and d<-3.72:
        continue
    z=hill(x,d)
    if z<1.023:
        continue
    ht=uniform(1.274,2.637) if not (-4.81<x<.28 and d<0) else uniform(.861,1.257)
    grove(x,d,z-.197,ht,uniform(1.271,1.683))
for u in [-5.718,-5.212,-4.674,-4.26,4.22,4.868,5.537]:
    for v in [-3.812,-2.147,-.62,1.132,3.971]:
        if random()>.52:
            city_tree(*hrad(u,v),seat,uniform(.73,1.349),.848,twigs=False)


# A grove between the lower street and the old stone wall.
for i in range(49):
    x=uniform(-10.372,3.682)
    d=uniform(-7.281,-3.446)
    z=hill(x,d)
    if 1.73<z<4.71 and (x<-6.58 or x>-.465 or random()>.536):
        grove(x,d,z-.123,uniform(1.235,2.189),1.451)
for x,d,h in [(2.161,-5.463,2.412),(2.958,-4.744,2.633),(3.718,-3.756,2.285),
              (3.832,-1.146,3.113),(3.438,.353,2.114),(-13.11,-8.313,2.819),
              (-12.773,-9.126,2.687),(-15.693,-6.424,3.206),(12.983,-7.779,2.416)]:
    grove(x,d,max(.829,hill(x,d)-.103),h,1.278)

# Granite embankment, mooring rings, tracks and the platform.
group('18  •  Električka')
surface('Žula','cec4b5',.921,texture=('8c7b70',(2.,2.321,4.684),.112))
surface('Štrk','756d72',.943,texture=('49484e',(3.123,3.536,2.311),.031))
surface('Električka','ff351d',.417,.129,('ae1911',(3.216,2.088,1.121),.004),.051)
surface('Dvere','931919',.387,.176,('620f19',(2.168,1.418,3.761),.004),.036)
surface('Svetlá','ffe793',.19,.342,('ffa439',(2.439,2.112,.947),.013),3.492)
road,gravel,red,door,head='Žula','Štrk','Električka','Dvere','Svetlá'


def quay(b,name,u=0,v=0,h=0,a=0):
    return b.draw(name,*shore(u,v),h,bank_angle+a)


b=city_parts()
# Short courses keep the fine coping, rails and rings within the chart
# resolution. A single quay face would stretch over 180 metres of stone.
for k in range(-8,9):
    u=10.82*k
    b.block(u,.211,.298,10.82,.695,1.109,'7b6757')
    for f,z,w,h,m in [(-.113,.117,.282,.177,'625545'),(-.169,.774,.283,.119,stone),
                       (-.097,.843,.479,.079,buff),(.738,.869,1.339,.039,road),
                       (1.436,.878,.113,.077,cream),(2.434,.865,1.898,.038,gravel),
                       (3.418,.878,.113,.084,cream),(4.183,.876,1.433,.058,road)]:
        b.block(u,f,z,10.82,w,h,m)
    for s in [1.971,2.879]:
        for side in [-1,1]:
            b.block(u,s+.143*side,.891,10.82,.035,.027,iron)
            b.block(u,s+.143*side,.906,10.82,.027,.009,'a7aba9')
for j in range(-53,54):
    x=j*.881
    for k in range(3):
        b.block(x+k*.145-.181,-.164,.321+k*.171,.855,.072,.157,choose([
            '9e8873','a69b87','817269','988c7c','b1a596','847468','a18b79']))
    if j%4==0:
        b.vertical(x,-.018,.871,1.016,.049,iron,n=6)
        b.block(x,-.017,1.021,.168,.086,.038,iron)
        b.tube((x,-.238,.261),(x,-.23,.618),.071,'3e3932',n=6)
    if j%17==0:
        for s in [-1,1]:
            b.tube((x+s*.126,-.256,.137),(x+s*.126,-.256,.947),.018,iron,n=5)
        for m in range(6):
            y=-.271
            z=.213+m*.131
            b.tube((x-.121,y,z),(x+.121,y,z),.019,iron,n=5)
quay(b,'Nábrežie • hrana')
b=city_parts()
for j in range(-10,11):
    x=4.994*j+.243
    if not 14.78<x<20.03:
        b.vertical(x,3.391,.887,2.438,.033,iron,.017,n=6)
        b.tube((x,3.391,2.263),(x,1.736,2.117),.018,iron,n=5)
    for k in [1.971,2.879]:
        b.vertical(x,k,2.024,2.128+(k-1.971)*.083,.011,iron,n=4)
        b.tube((x,k,2.026),(x+4.994,k,2.026),.008,iron,n=8)
    if -5.<x<9. or random()>.76:
        b.vertical(x,1.178,.889,1.859,.024,iron,.016,n=6)
        b.vertical(x,1.178,1.819,1.912,.04,head,.062,n=6)
        b.vertical(x,1.178,1.915,1.996,.082,iron,.012,n=6)
    for u in [x-1.38,x+1.195]:
        if 1.594<u<7.439 or 14<u<20:
            continue
        city_tree(*shore(u,3.846),.901,uniform(1.638,2.547),1.518,twigs=False)
quay(b,'Električka • vedenie')

# The wheels sit directly on the pair of rails nearest the promenade.
def tram(pos,row,r):
    b=city_parts()
    for i in range(-2,3):
        x=i*.959
        ext=abs(i)==2
        b.block(x,0,.139,.927,.468,.134,red)
        b.block(x,0,.364,.921,.451,.323,dark)
        b.block(x,0,.547,.943,.476,.083,red)
        b.block(x,0,.606,.763,.339,.053,'928988')
        for s in [-1,1]:
            y=.235*s
            for t in [-1,1]:
                b.block(x+.372*t,y,.353,.088,.039,.338,red)
                b.block(x+.219*t,y,.368,.239,.03,.212,choose([blue,dark,wine,warm]))
                b.block(x+.062*t,y,.279,.092,.04,.417,door)
                b.block(x+.065*t,y,.347,.068,.042,.218,blue)
                b.tube((x+.253*t,s*.098,.064),(x+.253*t,s*.177,.064),
                       .064,iron,n=8)
            b.block(x,y,.224,.89,.026,.024,'ffe8cc')
        if i<2:
            b.block(x+.48,0,.301,.041,.381,.403,'38333a')
        if ext:
            s=1 if i>0 else -1
            u=x+.454*s
            frieze(b,u,0,[(.113,.179,.432),(.189,.201,.46),
                          (.502,.03,.403)],blue)
            b.block(u,0,.17,.164,.438,.114,red)
            for v in [-.161,.161]:
                b.block(u+s*.087,v,.224,.039,.076,.039,head if s==1 else red)
            b.block(u+s*.019,0,.49,.072,.212,.033,warm)
    track=.906+.009/2
    contact=2.026-track-.008-.016
    b.tube((-.591,0,.627),(-1.017,0,.878),.014,iron,n=5)
    b.tube((-1.017,0,.878),(-.569,0,contact),.014,iron,n=5)
    b.tube((-.569,-.168,contact),(-.569,.168,contact),.016,iron,n=8)
    quay(b,'Škoda • článková',pos,row,track,r)


tram(3.182,1.971,0)
tram(-25.211,2.879,pi)

coats=['b05526','fff4da','456981','3d4754','9c1323','efbb68']
strollers('Nábrežie • chodci',1769,
          [(*shore(i*1.072-36+uniform(-.277,.277),uniform(.34,.914)),.889,
            choose([1,1,2,2,3])) for i in range(67)],
          coats,.289)


# A moored sightseeing boat, its narrow hull tapering differently at bow
# and stern. An open top deck sits behind the enclosed forward wheelhouse.
group('19  •  Výletná loď')
surface('Lak','fffcf2',.316,.081,('dedac7',(2.884,1.24,.747),.009),.052)
surface('Kabína','425f71',.213,.379,('203449',(.588,1.139,3.34),.009),.061)
paint,window='Lak','Kabína'


def vessel(mx,my,t,scale):
    b=city_parts()
    outline=[(-2.989,-.389),(-2.618,-.549),(1.528,-.551),
             (2.394,-.484),(3.133,-.21),(3.451,0),(3.121,.198),
             (2.388,.476),(1.534,.55),(-2.617,.54),(-2.983,.388)]
    def shell(profile,m):
        rings(b,[[(x*size,y*size,z) for x,y in outline] for z,size in profile],m)
    shell([(-.093,.871),(.06,.919)],'152139')
    shell([(.048,.923),(.134,.961)],'822521')
    shell([(.119,.963),(.271,1.),(.354,1.012)],paint)
    shell([(.263,1.015),(.297,1.014)],dark)
    shell([(.341,1.021),(.366,1.019)],'ad7850')
    line(b,-.029,0,.361,5.076,.906,.403,paint)
    line(b,-.022,0,.357,5.094,.911,.057,red)
    line(b,-.02,0,.716,5.286,1.043,.076,paint)
    line(b,-.022,0,.791,5.231,.986,.026,'ba8a64')
    for s in [-1,1]:
        for j in range(13):
            x=-2.392+j*.393
            b.block(x,s*.452,.565,.344,.031,.246,
                    choose([window,window,window,blue,warm,wine]))
            b.block(x,s*.471,.667,.331,.019,.021,paint)
            if j%2==0:
                b.vertical(x,s*.51,.787,1.039,.017,paint,n=5)
        for z in [.874,.988]:
            b.block(-.054,s*.519,z,4.766,.024,.022,paint)
        b.block(2.538,s*.196,.566,.025,.319,.231,window)
        # Long open awning, life rings and ladder.
        for u in [-2.184,-.967,.116,.934]:
            b.vertical(u,s*.456,.814,1.234,.022,paint,n=5)
        for x in [-2.111,.926]:
            archivolt(b,x,s*.524-.027,.878,.083,.083,.027,.039,'ed6c1a',11,0,tau)
        for j in range(5):
            b.block(-1.884+j*.591,s*.271,.887,.314,.229,.136,'95583b')
    b.block(-.631,0,1.217,3.269,1.031,.067,paint)
    b.block(-.631,0,1.242,2.561,.791,.034,'25517a')
    frieze(b,1.827,0,[(.813,.944,.839),(.982,.959,.848),
                        (1.264,1.041,.896)],paint)
    for s in [-1,1]:
        for x in [1.614,2.044]:
            b.block(x,s*.437,1.097,.36,.051,.227,window)
        b.block(2.331,.186*s,1.104,.039,.303,.226,window)
        for k in range(4):
            b.vertical(2.501+k*.224,s*(.49-k*.107),.339,.546,.013,paint,n=5)
        b.tube((2.469,.528*s,.533),(3.384,.019*s,.533),.017,paint,n=6)
    b.block(1.837,0,1.26,1.159,.973,.072,paint)
    b.vertical(1.731,0,1.271,1.417,.103,window,n=8)
    b.vertical(1.731,0,1.412,1.516,.132,paint,.107,n=8)
    b.vertical(.47,0,1.261,1.866,.016,iron,.011,n=5)
    b.vertical(.47,0,1.858,1.912,.031,head,n=6)
    b.vertical(-2.886,0,.343,.939,.017,iron,n=5)
    hull=b.draw('Dunaj • výletná loď',mx,my,.002,t)
    hull.scale=(scale,)*3
    tricolour('Lodná vlajka',*move(mx,my,t,-2.88*scale,0),.938*scale,.261*scale,
              [paint,blue,red],t+pi)


vessel(*shore(-2.29,-5.321),-.227,1.072)
vessel(*shore(-29.118,-12.818),pi-.252,.833)

# An off-axis glimpse up the stay fan of Most SNP in landscape.
group('20  •  Most SNP')
surface('Oceľ','c0c1bf',.513,.616,('65737c',(3.23,1.373,1.181),.006),.009)
steel='Oceľ'
span_axis=-1.438
anchor=(15.872,-14.512)


def snp(t,w):
    return move(*anchor,span_axis,t,w)


bay=2.493


def grade(t):
    if t<0:
        # Ease out of the landing and meet the slope at the first pier.
        u=max(0,1+t/(6*bay))
        return .856+(2.697-.856)*u*u*(3-2*u)-6*bay*.603*pi/52*u*u*(1-u)
    return 2.697+.603*sin(pi*min(67,t)/52.)


def height(t):
    # The deck is made from straight sections between expansion joints.
    # Use their exact level under the tyres, handrails and cable anchors.
    x=bay*(t//bay)
    return grade(x)+(grade(x+bay)-grade(x))*(t-x)/bay


# The steel deck bends gently from the old-town ramp to the floodplain.
deck=city_parts()
for k in range(-6,52):
    x=k*bay
    for y,w,z,h,m in [(0,2.93,-.481,-.098,steel),(0,3.441,-.106,0,gravel),
                      (-1.722,.107,-.144,.077,paint),(1.722,.107,-.144,.077,paint)]:
        rings(deck,[[(u,y+v,height(u)+j) for u,v in [
            (x,-w/2),(x+bay,-w/2),(x+bay,w/2),(x,w/2)]] for j in [z,h]],m)
    for s in [-1,1]:
        deck.tube((x,s*1.743,height(x)+.177),(x+bay,s*1.743,height(x+bay)+.177),
                  .027,steel,n=5)
        for i in range(3):
            t=x+bay*i/3
            deck.vertical(t,s*1.741,height(t),height(t)+.191,.024,steel,n=5)
        if k%3==0:
            base=height(x)
            deck.vertical(x,s*1.719,base,base+1.295,.019,steel,n=5)
            deck.tube((x,s*1.733,base+1.291),(x,s*1.514,base+1.387),.03,steel,n=5)
            deck.block(x,s*1.461,base+1.384,.08,.219,.056,head)
    deck.add([(u,v,height(u)+.006) for u,v in
              [(x+.696,-.023),(x+1.797,-.023),(x+1.797,.023),(x+.696,.023)]],
             [(0,1,2,3)],cream)
for t in [-4.22,3.871,33.181,44.161,54.416,62.236,71.961,83.771,96.351]:
    for s in [-1,1]:
        frieze(deck,t,s*.874,[(-.314,1.741,.881),(.362,1.581,.69),
                               (height(t)-.43,1.186,.701)],stone)
# A transverse beam picks up the road between the splayed supports.
deck.block(32.971,0,height(32.971)-.661,1.116,5.079,.397,steel)
for s in [-1,1]:
    # Splayed legs and steps at the base of the asymmetric A.
    rings(deck,[[(x+a,u*s+b,z) for a,b in [(-w,-d),(w,-d),(w,d),(-w,d)]]
                for x,u,w,d,z in [(32.64,2.652,.676,.452,-.161),(32.94,2.538,.638,.412,2.381),
                                  (36.762,.532,.439,.281,13.701)]],steel)
    for t in [6.867,15.71,24.08,45.61]:
        foot=(t,1.762*s,height(t)+.029)
        top=(36.681,.533*s,13.521)
        deck.block(t,1.745*s,height(t)-.054,.312,.221,.214,steel)
        deck.tube(top,foot,.032,steel,n=8)
        sleeve=tuple(a+.038*(b-a) for a,b in zip(foot,top))
        deck.tube(foot,sleeve,.069,iron,.043,n=8)
lathe(deck,36.783,0,[(13.122,.861),(13.614,1.311),(13.873,2.429),
                      (14.187,2.791)],steel,20)
lathe(deck,36.783,0,[(14.153,2.789),(14.567,2.937)],'Západ',24)
lathe(deck,36.783,0,[(14.175,2.821),(14.209,2.843)],warm,24)
lathe(deck,36.783,0,[(14.478,2.94),(14.53,2.959)],warm,24)
lathe(deck,36.783,0,[(14.541,2.92),(14.586,3.007),(14.794,2.869),
                      (15.036,1.51),(15.081,.961)],paint,24)
lathe(deck,36.783,0,[(15.062,.992),(15.265,.918)],window,24)
for j in range(24):
    t=j*tau/24
    deck.tube((36.783+2.767*cos(t),2.767*sin(t),14.167),
              (36.783+2.917*cos(t),2.917*sin(t),14.614),.023,steel,n=5)
    deck.vertical(36.783+1.471*cos(t),1.471*sin(t),15.029,15.283,.015,iron,n=4)
    if j%4==0:
        deck.vertical(36.783+2.86*cos(t),2.86*sin(t),14.221,14.493,.112,warm,n=6)
lathe(deck,36.783,0,[(15.261,1.498),(15.319,1.47),(15.354,1.231)],steel,24)
deck.vertical(36.783,0,15.278,15.673,.061,steel,n=8)
deck.vertical(36.783,0,15.661,15.733,.076,head,n=8)
deck.draw('Most SNP • UFO',*anchor,0,span_axis)


for j,(u,v,hue) in enumerate([
        (-4.32,.621,'7f1c22'),(-.281,-.816,paint),(4.639,-.776,'317680'),
        (10.841,.741,'cf9232'),(14.522,.663,'354a5b'),(21.237,-.719,paint),
        (27.442,.801,'692925'),(33.461,-.681,'425260'),(38.341,.722,'d8cfb8'),
        (40.166,.773,'25313a'),(46.831,-.821,red),(53.11,-.895,paint)]):
    # Right-hand traffic, slight pitch following the crest.
    length=.814+.024*(j%3)
    axle=1.411*length/4.54
    rise=height(u+axle)-height(u-axle)
    pitch=atan2(rise,2*axle)
    z=.5*(height(u-axle)+height(u+axle))-tyre_offset(length)
    ob=saloon('Most • autá',*snp(u,v),z,length,span_axis+(pi if v>0 else 0),hue)
    ob.rotation_euler.y=pitch if v>0 else -pitch

# The near bank runs back from the water in two terraces. It is kept
# lower in the middle, giving the river an open sightline towards the town.
group('21  •  Sad Janka Kráľa')
surface('Porast','839444',.916,texture=('435824',(.414,.593,.664),.143))
surface('Breh','8c8976',.918,texture=('3f4743',(8.4,10.1,6.8),.116))
surface('Cesta','bd774c',.89,texture=('91583f',(4.839,2.571,6.442),.063))


def near(x):
    return -64.839+x*.091+4.341*cos(.129*x-2.671)+.468*sin(.328*x+1.039)


def path(x,d):
    return x,near(x)-d


def strip(name,y,w,z,material):
    grid_mesh(name,204,3,lambda i,j:xyz(*path(i*.75-76.5,y+w*j/3),z),material)


def waterside(i,j):
    x=i*.75-76.5
    t=j/5
    return xyz(*path(x,-1.91+t*1.969),-.196+1.229*t+.046*sin(x*.87))


grid_mesh('Fine shingle',204,5,waterside,'Breh')
grid_mesh('Shore turf',132,56,lambda i,j:xyz(*path((i-66)*1.38,1.71*j),.943),'Porast')
for y,w,h,m in [(.317,1.482,.985,road),(1.832,.092,.968,cream),
                (2.04,.663,.98,'Cesta'),(2.722,.084,.973,cream)]:
    strip('Ground cover • promenáda',y,w,h,m)
for y in [4.8,11.99,24.361]:
    for offset in [0]:
        grid_mesh('Ground cover • chodník',104,3,
                  lambda i,j:xyz(*path(1.07*(i-52),y+.518*j+offset+
                                       .715*sin(i*.371)+1.242*cos(i*.134)),.964),road)

b=city_parts()
for j in range(-29,30):
    u=j*1.673
    p,q=path(u,.151),path(u+1.673,.151)
    span(b,p,q,.919,.364,.197,buff)
    for v in [1.204,1.328]:
        b.tube((*p,v),(*q,v),.013,iron,n=5)
    b.vertical(*p,1.113,1.406,.021,iron,n=6)
    if j%3==2 and abs(u)<31:
        b.vertical(*p,1.404,1.43,.039,gold,n=6)
    if j%4==1:
        city_lamp(*path(u,.429),.983,1.174,'globe',power=.831)
    if j%2==0:
        for k in range(4):
            x=u+uniform(.142,1.518)
            t=uniform(.16,.49)
            xx,d=path(x,-1.274)
            lathe(b,xx,d,[(-.112,t*.693),(.143,t),(.33,t*.842),(.431,t*.371)],
                  choose([stone,'575b51','73634e','5a564c']),5,uniform(0,3))
b.draw('Štrk • zábradlie',0,0,0)
walks=[(*path(uniform(-34,34),uniform(.511,1.579)),.99,choose([1,2,2,3])) for i in range(27)]
strollers('Na nábreží',1763,walks,coats,.355)
park=Plots()
for k in range(37):
    x=k*2.733-48.25
    y=3.296+uniform(-.369,.627)
    if abs(x)<6.992 or 18<x<27:
        continue
    park.reserve(*path(x,y),.556,.556,fixed=True)
    city_tree(*path(x,y),.935,uniform(2.436,4.339),1.319,twigs=False)
for j in range(4):
    for i in range(29):
        x=3.407*(i-14)+uniform(-1.416,1.481)
        y=7.356+6.261*j+uniform(.37,2.281)
        if 18.<x<31. or random()<.26 or (j==3 and -13.9<x<7.5):
            continue
        park.reserve(*path(x,y),.669,.669,fixed=True)
        city_tree(*path(x,y),.92,uniform(2.902,5.516),uniform(1.087,1.46),twigs=False)
for j in range(4):
    for i in range(7):
        x=(j-1.56)*5.21+i*.794
        # The troughs run parallel to the winding river walk.
        d=near(x)-3.287-5.439*j
        bearing=atan2(near(x+.1)-near(x-.1),.2)
        if park.reserve(x,d,.691,.413,bearing):
            city_planter(x,d,.943,.654,.389,.219,'stone',bearing)
# A few bright channel markers break the reflection toward the park.
b=city_parts()
for x,d,m in [(-9.376,-31.611,red),(11.561,-34.898,red),
              (-20.891,-48.557,'3e9662'),(4.577,-46.931,'3a9c67')]:
    lathe(b,x,d,[(-.093,.257),(.123,.169),(.179,.231),(.21,.071),(.29,.034)],m,9)
    b.vertical(x,d,.195,.463,.014,paint,n=5)
    b.vertical(x,d,.417,.563,.062,m,.014,n=6)
b.draw('Bóje',0,0,0)

group('22  •  Zlatá hodina')
for s in [-1,1]:
    for x,d,z,u,v,h,power,radius,tint in [
            (2.577,-5.016,.198,2.338,-3.616,1.683,11.923,.73,'ffdaa4'),
            (3.998,-5.119,.218,3.698,-3.566,2.883,14.432,.81,'ffe4cd'),
            (5.641,-1.916,.161,4.217,-1.968,2.631,16.643,.97,'ffe5bb'),
            (2.757,-4.277,3.477,2.273,-2.796,3.347,4.421,.672,'ffcf94'),
            (4.313,-4.258,2.627,3.751,-3.43,4.068,11.864,.611,'fff1d1'),
            (5.572,2.889,3.111,4.149,2.765,4.277,8.571,.781,'ffe0b1')]:
        lamp('Hrad • nádvorie',xyz(*hrad(x*s,d),seat+z),
             power,radius,tint,xyz(*hrad(u*s,v),seat+h))
for u in [-7.641,-3.496,1.136,5.915]:
    lamp('Opevnenie',xyz(*hrad(u,-8.716),4.707),2.51,.572,'ffbd63',
         xyz(*hrad(u,-6.813),5.754))
for x,y,h,u,v,z,power,r,shade in [
        (-2.431,-1.249,.647,-.348,-.688,3.723,18.128,.721,'ffd9a4'),
        (-1.166,-2.331,.167,.431,-.774,2.288,7.515,.513,'ffbc76'),
        (1.481,-2.781,.427,1.473,-1.471,2.817,9.771,.645,'fff2ca'),
        (4.794,-2.781,.386,4.321,-1.423,2.744,10.151,.638,'ffcf83'),
        (-1.221,-1.582,4.327,-.571,-.921,5.189,2.985,.458,'ffeaac'),
        (-.837,-1.596,6.117,.093,-.641,6.916,10.963,.43,'abe8ff')]:
    lamp('Dóm',xyz(*move(*church,axis,x,y),plinth+h),power,r,shade,
         xyz(*move(*church,axis,u,v),plinth+z))
for k in range(9):
    x=-17.32+4.12*k
    lamp('Podhradie',xyz(*shore(x,4.917),1.237),2.192,.624,'ffc373',
         xyz(*shore(x,5.728),2.374))
for s in [-1,1]:
    lamp('Most',xyz(*snp(32.116,s*3.114),2.641),19.761,.72,'79bfff',
         xyz(*snp(35.137,s*1.371),10.684))


# Beyond the riverside walk the park opens into a star of eight paths.
# The old Franciscan pinnacle is open all the way through. It is easiest
# to find by lowering the price chart and looking between the plane trees.
group('23  •  Františkánska veža')
gazebo=(-5.276,-97.237)
trails=city_parts()
lengths=[22.673,10.192,6.998,11.271,18.961,24.437,29.771,25.894]


def trail(k,u,v=0):
    t=u/lengths[k]
    return move(0,0,k*pi/4+.202,u,v+1.185*sin(t*4.61+k)*t*t)


for k in range(8):
    stride=1.317 if k%2==0 else .874
    top=.978+.0021*k
    # Adjacent slabs share their edges, even on the outside of a bend.
    rings(trails,[[(*trail(k,lengths[k]*j/18,v*stride),z) for v,z in
                   [(-.5,.927),(.5,.927),(.5,top),(-.5,top)]] for j in range(19)],road)
lathe(trails,0,0,[(.899,4.678),(1.009,4.613)],buff,48)
lathe(trails,0,0,[(1.01,4.466),(1.024,4.469)],road,48)
trails.draw('Ground cover • hviezda',*gazebo,0)
b=city_parts()
lathe(b,0,0,[(.946,1.47),(1.115,1.472),(1.117,1.261),
             (1.173,1.264),(1.175,1.074),(1.227,1.072)],buff,8,pi/8)
lathe(b,0,0,[(1.227,1.081),(1.272,1.09)],cream,8,pi/8)
for i in range(8):
    a=pi/8+i*pi/4
    x,d=.944*cos(a),.944*sin(a)
    lathe(b,x,d,[(1.26,.141),(1.39,.141),(1.452,.111),
                 (2.276,.092),(2.311,.118),(2.391,.11)],buff,6)
    lathe(b,x,d,[(2.381,.145),(2.434,.141),(2.521,.085),
                 (2.842,.093),(3.431,.026)],cream,6)
    tip=city_parts()
    archivolt(tip,0,-.94,2.274,.294,.426,.068,.137,cream,8)
    for s in [-1,1]:
        tip.tube((s*.352,-.934,2.371),(0,-.934,3.011),.042,buff,n=5)
    tip.draw('Gotika • oblúk',*gazebo,0,a-pi/8)
    b.tube((x,d,2.928),(0,0,5.017),.042,cream,.023,n=5)
lathe(b,0,0,[(2.694,.751),(2.807,1.016),(2.931,.894),
             (3.46,.593),(4.061,.348),(4.65,.14),(5.083,.038)],buff,8,pi/8)
for k in range(5):
    lathe(b,0,0,[(3.132+k*.349,.851-.14*k),(3.186+k*.349,.847-.14*k)],cream,8,pi/8)
finial(b,0,0,4.978,1.512)
b.draw('Veža',*gazebo,0)
lamp('Františkánska veža • interiér',xyz(*gazebo,2.063),1.386,.358,'ffc377')
for a in [-1.897,-.38]:
    lamp('Františkánska veža • záhrada',
         xyz(*move(*gazebo,a,1.783,0),1.161),2.11,.312,'ffdfab',
         xyz(*gazebo,3.549))

# Small radial beds trimmed in box. Short flecks of colour in leaf
# clusters keep the flower heads legible at the lower edge of a phone.
garden=city_parts()
for i in range(8):
    a=pi/8+pi/4*i+.202
    petal=choose(['ffba3c','ea5434','e86377','f2c4aa','d381be','f3c754'])
    for j in range(8):
        t=a+(j-3.5)*.0387
        x,d=3.024*cos(t),3.024*sin(t)
        lathe(garden,x,d,[(1.022,.191),(1.219,.221),(1.267,.175)],'355523',6)
        for _ in range(4):
            u=x+uniform(-.166,.166)
            v=d+uniform(-.156,.156)
            z=uniform(1.263,1.448)
            lathe(garden,u,v,[(1.223,.064),(z,.096),(z+.059,.04)],petal,5)
    for d in [6.439,8.234,10.774,14.617,18.681,22.53]:
        x,y=move(*gazebo,a,d,uniform(-1.053,1.593))
        if y>-90.263:
            continue
        city_tree(x,y,.923,uniform(2.816,4.756),uniform(1.23,1.519),twigs=False)
        if d==6.439:
            city_lamp(*move(*gazebo,a,4.229,0),1.016,1.436,'globe',power=.727)
garden.draw('Ružové záhony',*gazebo,0)

for i in range(72):
    x,d=uniform(-27,25),uniform(-119,-93)
    if hypot(x-gazebo[0],d-gazebo[1])<7.097 or x<9.51:
        continue
    city_tree(x,d,.919,uniform(2.456,5.371),1.416,twigs=False)

# Crown lanterns on the bridge, visible from the park when panning right.
for x in [22.693,28.037,36.69,45.493,52.764]:
    lamp('Most • súmrak',xyz(*snp(x,1.412),height(x)+1.08),
         1.84,.494,'ffe5ad',xyz(*snp(x,.522),height(x)))


# Walkers beneath the planes and a few belvedere benches.
b=city_parts()
visitors=[]
for j in range(15):
    u=(3.161 if j<8 else 5.257)+uniform(-.357,.387)
    x,d=trail(j%8,u,uniform(-.131,.131))
    x,d=x+gazebo[0],d+gazebo[1]
    visitors.append((x,d,1.024 if j<8 else .978+.0021*(j%8),1+j%3))
for j in range(12):
    x=-18.914+3.377*j+uniform(-.819,.823)
    t=(x/1.07+52)
    d=near(x)-12.671-.715*sin(t*.371)-1.242*cos(t*.134)
    visitors.append((x,d,.964,choose([1,2])))
    if j<5:
        b.block(x,d-.966,1.041,.97,.205,.039,'80502f')
        b.block(x,d-1.063,1.159,.96,.041,.131,'754529')
        for s in [-1,1]:
            b.block(x+s*.367,d-.978,.984,.066,.151,.106,iron)
b.draw('Park • lavičky',0,0,0)
strollers('Sad Janka Kráľa • chodci',297,visitors,coats,.348)


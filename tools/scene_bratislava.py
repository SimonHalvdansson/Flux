"""Bratislava • Hrad, the cathedral and the Danube from Petržalka.

A compressed cross-section of the hill. Two independent sets of walls
surround the high court. The road, tram, promenade and boat share a
riverside axis, independent of that of the castle or the cathedral.

The camera stands on the south bank west of Most SNP and looks along
bearing 15, so the evening sun is on the left. On that side are Slavín,
the television tower on Kamzík and the bend of the river towards Devín.
The old town and the towers of Nivy are on the right. The beech ridge of
the Little Carpathians runs behind it all, sinking away to the northeast.

The near bank is the old park of Petržalka as an open lawn round the
pinnacle of the Franciscans: the summer beach, the white café, a rowing club
with its eight, a round walk with the signs of the zodiac, a stage, a kiosk
and a playground. The hotel ship and the fast ferry lie on the river. Trees
stand in groups at the edges and leave the view to the castle open.
"""
from math import atan2, exp, hypot, radians, sqrt, tau
from random import Random

from civic import arch, archivolt, frieze, lathe, polygon, ribbed_roof, rings, saloon, strollers, tricolour, tyre_offset
from city_districts import District
from city_plots import Plots, fit_plot
from hillside import Batch, TreeSpan, aim_camera, foliage

dist, angle, focus = 240.55,6.929,3.49
aim_camera(xyz(0,-dist*cos(radians(angle)),focus+dist*sin(radians(angle))),
           angle,432)
sc['orbit_target']=tuple(xyz(0,0,focus))
import backdrop as bd  # reads the camera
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
grid_mesh('Road bed',96,26,lambda i,j:xyz(*shore(-154+308*i/96,1.4*j),.855),'b39d82')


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
for x,d in [(11.982,3.413),(32.744,3.679),(-18.134,11.681)]:
    plots.reserve(x,d,1.716,1.716,.213,fixed=True)


frontages=Plots()


def grove(x,d,z,h,spread):
    # Keep the trunk clear of the street façades and neighbouring trunks.
    if plots.reserve(x,d,.394,.394):
        city_tree(x,d,z,h,spread,twigs=False,blocks=frontages)


# The last five rows only reserve their plots, which keeps every tree in its
# place. The town of section 24 stands there.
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
        if j>3:
            continue
        row.house(u,v,z,width,length,h,n,wall,roof,tilt,style=style,bays=bays,
                  dormers=True,chimneys=1,roof_detail=True)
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

# Beyond the fourth row. Places are given as metres right of the middle of
# the picture and depth. Heights are in the metres of the scene.
group('24  •  Slavín, Nivy a Karpaty')
town=bd.City('Nové Mesto',1919,near=9.,start=7.6,far=72.,top=.4425,level=.825,turn=.22,
             shrink=.42,cell=(10.4,8.4),storey=.64,pitch=.46,street=.6,haze=(.08,.4),paint=66.)
lens=town.lens
pick=Random(1948)
sand,snow,copper='d9ccb4','fbf6ea','67998a'


def spot(u,d):
    return u/lens.scale(d,town.base(d)),d


def across(x,d):
    return x*lens.scale(d,town.base(d))


def slavin(h):
    # Broad steps, a square hall behind slim pillars, the tapering pylon
    # and the bronze soldier with his flag.
    b=city_parts()
    for k in range(4):
        b.block(0,-.03*h*(3-k),(.012+.014*k)*h,(1.24-.1*k)*h,(1.02-.12*k)*h,(.024+.028*k)*h,
                sand if k%2 else 'e9e0cf')
    b.block(0,0,.13*h,.34*h,.34*h,.16*h,'honey')
    for k in range(4):
        for i in range(7):
            b.vertical(*bd._turned(0,0,k*pi/2,(i/6-.5)*.42*h,.21*h),.05*h,.21*h,.0125*h,snow,n=4)
    for z,w,t in [(.216,.47,.03),(.236,.5,.014),(.256,.36,.034)]:
        b.block(0,0,z*h,w*h,w*h,t*h,snow)
    bd._square(b,0,0,[(.27*h,.13*h),(.3*h,.112*h),(.755*h,.078*h)],'f3ecdf')
    bd._square(b,0,0,[(.755*h,.1*h),(.775*h,.1*h)],snow)
    lathe(b,0,0,[(.775*h,.03*h),(.84*h,.026*h),(.9*h,.04*h),(.918*h,.014*h),(.924*h,.021*h),
                 (.946*h,.018*h),(.952*h,.004*h)],'5b4a34',6)
    b.tube((.02*h,0,.9*h),(.05*h,0,1.*h),.006*h,'5b4a34',n=4)
    b.face([(.048*h,-.004*h,.985*h),(.034*h,-.004*h,.935*h),(-.012*h,-.03*h,.955*h),
            (.004*h,-.03*h,.992*h)],'6b563a')
    return b


def vysielac(h):
    # Kamzík: the shaft widens up to the deck, narrows again above it,
    # and carries a red and white mast.
    b=city_parts()
    bd._square(b,0,0,[(0,.05*h),(.3*h,.092*h)],'c3c1bb')
    bd._square(b,0,0,[(.3*h,.12*h),(.322*h,.18*h),(.388*h,.18*h),(.404*h,.13*h)],'a9a7a2')
    bd._square(b,0,0,[(.338*h,.185*h),(.37*h,.185*h)],'honey')
    bd._square(b,0,0,[(.404*h,.1*h),(.66*h,.05*h)],'c3c1bb')
    bd._square(b,0,0,[(.66*h,.084*h),(.682*h,.084*h)],'a9a7a2')
    for k in range(6):
        bd._square(b,0,0,[((.68+.05*k)*h,(.038-.003*k)*h),((.73+.05*k)*h,(.035-.003*k)*h)],
                   'c8452f' if k%2==0 else snow)
    for z in (.4,.69,.985):
        b.block(0,-.04*h if z<.9 else 0,z*h,.02*h,.02*h,.02*h,bd._spark('ff3a28',9.))
    return b


def banka(h):
    # The National Bank: dark glass between two edges of pale granite.
    b=city_parts()
    dusky=bd.facade('3f4d60',.17,.2,pane=(.86,.7),frame='5b6b80',glass=('1b2838','6c8ba6'),lit=.42)
    b.block(0,0,.475*h,.25*h,.2*h,.95*h,dusky)
    b.block(.15*h,.02*h,.35*h,.09*h,.2*h,.7*h,dusky)
    for x,z in [(-.13,.97),(.13,.97),(.2,.71)]:
        b.block(x*h,.01*h,.5*z*h,.018*h,.215*h,z*h,'b8bcc2')
    b.block(0,0,.965*h,.2*h,.15*h,.03*h,bd._spark('d9ecff',2.4))
    b.block(0,0,.985*h,.23*h,.18*h,.014*h,'8f98a5')
    b.block(0,0,.05*h,.5*h,.4*h,.1*h,sand)
    return b


def michalska(h):
    # Four square storeys, an octagon with a gallery, and the copper hood
    # under the archangel.
    b=city_parts()
    w=.21*h
    bd._shaft(b,0,0,0,.43*h,w,snow,sand,3)
    for u in (-1,1):
        for v in (-1,1):
            bd._square(b,.38*u*w,.38*v*w,[(.43*h,.28*w),(.5*h,.02*w)],copper)
    lathe(b,0,0,[(.43*h,.5*w),(.64*h,.5*w)],snow,8,pi/8)
    for k in range(8):
        bd._pane(b,0,0,k*pi/4,.475*w,0,.5*h,.17*w,.1*h,'cool',steps=2)
    lathe(b,0,0,[(.635*h,.62*w),(.655*h,.62*w)],sand,8,pi/8)
    lathe(b,0,0,[(.655*h,.57*w),(.685*h,.55*w),(.72*h,.42*w),(.76*h,.25*w),(.785*h,.2*w)],copper,8,pi/8)
    lathe(b,0,0,[(.785*h,.17*w),(.845*h,.17*w)],snow,8,pi/8)
    lathe(b,0,0,[(.845*h,.25*w),(.868*h,.27*w),(.895*h,.17*w),(.93*h,.05*w),(.955*h,.03*w)],copper,8,pi/8)
    lathe(b,0,0,[(.955*h,.03*w),(.975*h,.055*w),(.99*h,.03*w),(1.*h,.01*w)],'bronze',5)
    b.tube((-.09*w,0,.985*h),(.1*w,0,.965*h),.012*w,'bronze',n=3)
    return b


def rozhlas(h):
    # The radio building stands on its tip, each floor wider than the last.
    b=city_parts()
    rust=bd.facade('84583f',.17,.09*h,pane=(.74,.46),frame='a77a58',lit=.46)
    b.block(0,0,.05*h,.95*h,.8*h,.1*h,sand)
    for k in range(8):
        b.block(0,0,(.135+.09*k)*h,(.34+.115*k)*h,(.34+.115*k)*h,.09*h,rust)
        b.block(0,0,(.178+.09*k)*h,(.352+.115*k)*h,(.352+.115*k)*h,.012*h,'5f3f2f')
    b.block(0,0,.83*h,.5*h,.5*h,.05*h,'8d7a6c')
    for x,y,z in [(-.12,.08,1.12),(.03,-.06,1.2),(.16,.05,1.08)]:
        b.vertical(x*h,y*h,.84*h,z*h,.011*h,'e8e2d8',.005*h,n=4)
        b.block(x*h,y*h,z*h,.018*h,.018*h,.018*h,bd._spark('ff3a28',9.))
    return b


def modry_kostolik(h):
    # The Blue Church: a round tower in three steps and a low nave.
    b=city_parts()
    sky,glaze='a9cbe2','4f7fae'
    b.block(.34*h,.3*h,.15*h,.36*h,.62*h,.3*h,sky)
    frieze(b,.34*h,.3*h,[(.3*h,.4*h,.66*h),(.43*h,.08*h,.4*h)],glaze)
    for r,z0,z1 in [(.105,0,.4),(.095,.4,.58),(.082,.58,.73)]:
        lathe(b,0,0,[(z0*h,r*h),(z1*h,r*h)],sky,14)
        lathe(b,0,0,[((z1-.012)*h,(r+.012)*h),((z1+.012)*h,(r+.012)*h)],snow,14)
        for k in range(6):
            bd._pane(b,0,0,k*pi/3,(r+.001)*h,0,(z1-.13)*h,.034*h,.095*h,'smoke',steps=3)
    lathe(b,0,0,[(.74*h,.094*h),(.79*h,.08*h),(.88*h,.034*h),(.94*h,.012*h)],glaze,14)
    b.tube((0,0,.93*h),(0,0,1.02*h),.005*h,'bronze',n=4)
    b.block(0,0,.985*h,.034*h,.006*h,.008*h,'bronze')
    return b


def oval(h,w,l,tone,glow='ffdfae'):
    # Rounded apartment towers with a balcony round every floor.
    b=city_parts()
    ribbon=bd.facade(tone,.2,.2,pane=(1.1,.52),frame=snow,glass=('2f4254','9db6c6'),lit=.44)
    def ring(z,s=1.):
        return [(.5*w*s*cos(tau*i/18),.5*l*s*sin(tau*i/18),z) for i in range(18)]
    rings(b,[ring(0),ring(.4*h,1.04),ring(.93*h,.96)],ribbon)
    rings(b,[ring(.93*h,.99),ring(.945*h,.99)],snow)
    rings(b,[ring(.945*h,.84),ring(.975*h,.84)],bd._spark(glow,2.6))
    rings(b,[ring(.975*h,.88),ring(h,.88)],'aeb4ba')
    return b


def tower_block(h,w,l,crown='ffdfae',**look):
    # A plain office tower under a band of light.
    b=bd.skyscraper(.95*h,w,l,**look)
    b.block(0,0,.957*h,.8*w,.8*l,.03*h,bd._spark(crown,2.6))
    b.block(0,0,.982*h,.86*w,.86*l,.024*h,'8f98a5')
    return b


# Slavín stands on the next hill west of the castle, among villas.
summit=spot(-6.4,47.)
town.hill(*summit,10.5,3.95,12.)
bend=[spot(u,d) for u,d in [(-31.,38.),(-24.,41.5),(-19.,48.),(-15.8,58.),(-14.2,74.)]]
town.river(bend,11.)
for name,parts,u,d,a,haze,flood in [
        ('Slavín',slavin(3.9),-6.45,47.,.12,.1,.55),
        ('Národná banka',banka(4.1),2.08,64.,.3,.16,0),
        ('Michalská brána',michalska(5.6),2.82,36.,.2,.07,.34),
        ('Slovenský rozhlas',rozhlas(3.4),5.8,58.,.42,.16,0),
        ('Františkánska veža',bd.tower(5.2,.66,wall='efe4cf',trim=sand,head='spire',cap='a8967a',
                                       share=.52,storeys=3,clock=False),7.02,26.,.2,.08,.3),
        ('Stará radnica',bd.tower(6.7,1.12,wall='e9bd62',trim=snow,head='helm',cap='5c8577',
                                  share=.7,storeys=5),7.72,12.,.2,.05,.34),
        ('Manderlák',bd.skyscraper(3.2,1.02,.84,style='stone',tone='e6d9c0',pitch=.21,storey=.27,
                                   lit=.46),10.15,34.,.2,.1,0),
        ('Blumentál',bd.church(3.7,wall='f0dcb0',trim=snow,roof='a5523a',cap='6f8f86'),
         9.75,60.,.5,.17,.36),
        ('Klingerka',tower_block(4.8,1.,.9,style='slab',tone='ece7dc',pitch=.2,storey=.2,lit=.44),
         10.65,64.,.35,.18,0),
        ('Nivy Tower',tower_block(5.4,1.16,1.,'cfe4ff',style='fins',tone='c2ccd6',pitch=.18,storey=.21,
                                  lit=.46),11.6,65.,.5,.18,0),
        ('Panorama City',oval(4.6,1.1,.86,'ece8df'),12.7,63.,.4,.18,0),
        ('Panorama City',oval(4.6,1.1,.86,'ece8df'),13.55,64.,.4,.18,0),
        ('Modrý kostolík',modry_kostolik(5.1),12.7,13.5,.3,.06,.3),
        ('Sky Park',oval(4.6,1.2,.8,'d9cfbf'),20.25,62.,.2,.18,0),
        ('Sky Park',oval(4.6,1.2,.8,'d9cfbf'),20.95,64.,.7,.18,0),
        ('Eurovea Tower',tower_block(6.,1.1,.9,style='fins',tone='cdbfa8',pitch=.18,storey=.21,lit=.5),
         21.75,63.,.3,.17,0),
        ('Zimný prístav',bd.crane(3.,'slewing',tone='c98a35'),20.1,39.,.3,.1,0),
        ('Zimný prístav',bd.crane(3.,'slewing',tone='4f7f96'),21.,41.,-.5,.1,0),
        ('Zimný prístav',bd.crane(3.,'slewing',tone='c98a35'),22.,38.,.9,.1,0)]:
    town.put(parts,*spot(u,d),a,name=name,haze=haze,flood=flood)
for k in range(30):
    # Maples behind the memorial, which is open towards the river.
    a=.35+pi*k/29+pick.uniform(-.05,.05)
    r=pick.uniform(2.9,4.1)
    town.tree(summit[0]+r*cos(a),summit[1]+.9*r*sin(a),pick.uniform(.32,.5))


def district(x,d):
    u=across(x,d)
    if u<-12.8 and d>25:
        # Open meadows on the near bank, woods beyond the water.
        near=d<34+1.7*max(0,u+24)
        return pick.choice(['field','field','villas'] if near else ['copse','park','park','villas'])
    if u<-1.:
        return pick.choice(['villas','villas','villas','park']) if d>26 else 'quarter'
    if d<34:
        return pick.choice(['old','old','quarter'])
    if d<52 or u<14.6:
        return pick.choice(['quarter','quarter','old','park'])
    return pick.choice(['estate','quarter','villas','park'])


def lower(a,b,deep,floors,m,style,row=town._row,**more):
    # Keep the roofs down in front of the towers.
    x,d=.5*(a[0]+b[0]),.5*(a[1]+b[1])
    u=across(x,d)
    if any(p<u<q and d<e for p,q,e in [(1.2,3.2,64),(4.9,7.1,58),(9.2,14.4,62)]) or d>62:
        floors=1,2,2
    row(a,b,deep,floors,m,style,**more)


town._row=lower
for _ in range(240):
    # Windows under the eaves, all that is left of the farther streets at night.
    town.spark(*spot(pick.uniform(-22,22),16.+50.*pick.random()**.8),pick.uniform(1.4,3.))
town.fill(district,where=lambda x,d: hill(x,d)<1.05,roof=('hip','gable','hip'),old=('gable','hip','gable'),
          rise=.44,walls=('f1dbab','f7ecd6','e9c48c','fbf6ea','e3b196','d9cdb6'),
          roofs=('b8553a','a4452f','c76d48','8e4333','6d5650'),trees=('4d6a36','6f8a45','3d5a34'),
          lawn='86955a',crops=('6f8445','8c9a55','7d8f4c'),paving='b7a893',slabs=(6,8,8,11),
          leafy=.6,lit=.36,glow=.55,lamps=0,apron=.5)
town.stats()

# The Little Carpathians: one long ridge of beech woods in several planes,
# with the vineyards of Rača at its foot. No separate peaks.
koliba=bd.hills('Koliba',[(-31,1.),(-25,1.2),(-20,.95),(-15.5,.8),(-11,1.05),(-7,1.),(-2,.85),(3,.75),(7,.62),
                          (12,.7),(17,.5),(22,.42),(31,.36)],
                d=88.,foot=.4445,haze=.17,woods=('354f2a','587035'),canopy=.15,seed=3,detail=.9)
kamzik=bd.hills('Kamzík',[(-31,1.45),(-26,1.7),(-21,1.5),(-16,1.25),(-12,1.35),(-9.4,1.5),(-7.6,1.62),(-5,1.5),
                          (-1,1.42),(3,1.3),(8,1.12),(13,.95),(19,.74),(25,.55),(31,.45)],
                d=104.,foot=.4395,haze=.3,woods=('345036','526a3f'),canopy=.11,seed=8,detail=.9)
karpaty=bd.hills('Malé Karpaty',[(-31,.4),(-14,.7),(-6,1.15),(0,1.35),(5,1.45),(10,1.3),(15,1.36),(20,1.15),
                                 (26,1.),(31,.85)],
                 d=122.,foot=.4345,haze=.48,woods=('4a6152','6d7f5e'),canopy=.05,seed=12,detail=.6)
bd.hills('Vysoká',[(-31,.7),(-26,.95),(-21,.6),(-14,.3),(2,.5),(9,.95),(14,1.2),(18.5,1.42),(23,1.15),(31,.8)],
         d=140.,foot=.4305,haze=.66,sky=.14,woods=('566b66','6f8070'),canopy=0.,seed=21,detail=.5)
x,d,z=kamzik.crest(-7.6)
bd.put(vysielac(1.95/lens.scale(d,z)),'Kamzík • vysielač',x,d,z-.2,.3,haze=.12,paint=True)
b=city_parts()
for u0,wide,t0,t1 in [(-13.6,1.5,.42,.78),(-9.9,1.1,.5,.8),(1.7,1.2,.4,.75),(4.9,1.4,.45,.8),(7.6,1.7,.36,.74),
                      (10.4,1.5,.42,.8),(12.6,1.2,.4,.72),(18.9,1.6,.36,.7)]:
    # Vines run down the slope in rows on pale soil.
    count=round(wide/.055)
    for i in range(count):
        for w,tone,lift in [(.0275,'9a9d58',.2),(.013,'5c7336',.24)]:
            left,right=([koliba.slope(u0+.055*i+.12*j+s*w,t0+(t1-t0)*j/3) for j in range(4)] for s in (-1,1))
            for p,q,r,s in zip(left,right,right[1:],left[1:]):
                b.face([(x,d-.1,z+lift) for x,d,z in (p,q,r,s)][::-1],tone)
bd.put(b,'Vinohrady',0,0,0,haze=.17,paint=True)
for name,ridge,u,wide,count,tall,haze in [('Karlova Ves',koliba,-17.4,2.2,17,.9,.2),
                                          ('Dúbravka',kamzik,-22.5,2.6,15,.7,.32),
                                          ('Rača',koliba,15.4,1.6,11,.75,.2),
                                          ('Kramáre',koliba,-9.,.9,5,.8,.18)]:
    # White slabs of flats on the lower slopes.
    b=city_parts()
    x,d,z=ridge.slope(u,.4)
    k=lens.scale(d,z)
    for i in range(count):
        w,t=pick.choice([.16,.3,.42])/k,tall*pick.uniform(.2,.36)/k
        p,q,r=ridge.slope(u+wide*(pick.random()+pick.random()-1),pick.uniform(.25,.7))
        b.block(p-x,q-d,r-z+.5*t-.3,w,.16/k,t+.6,
                bd.facade(pick.choice(['f4efe4','e9ddc8','dfe3e2']),.16,.17,pane=(.6,.5),lit=.45))
    bd.put(b,name,x,d,z,haze=haze,paint=True)

# The Lafranconi bridge and the old water works at the bend.
x,d=spot(-16.9,54.)
bd.put(bd.bridge(19.,2.1,'beam',width=1.1,tone='dedbd2',stone='cfc8ba',spans=4,deck=.8),
       'Most Lafranconi',x,d,town.base(d)-.4,-.45,haze=.14)
b=city_parts()
for x,y,w,l,h in [(0,0,2.6,1.1,.9),(1.9,.3,1.1,1.3,1.3)]:
    b.block(x,y,.5*h,w,l,h,'e8c98f')
    frieze(b,x,y,[(h,w+.16,l+.16),(h+.42,w-.7,.08)],'a8503a')
    for i in range(round(w/.36)):
        bd._pane(b,x,y,0,.5*l+.01,(i-.5*(round(w/.36)-1))*.36,.24*h,.17,.5*h,'cool',steps=3)
lathe(b,-1.7,.4,[(0,.15),(2.3,.1)],'b0664a',8)
town.put(b,*spot(-18.9,40.),.2,name='Vodárne',haze=.1,scale=1.5)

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
    spread=uniform(1.271,1.683)
    if -11.1<x<1 and d>(10.6 if x>-9 else 12.4) or x>3 and d>8.8:
        # Straight behind the castle, where no view shows it.
        plots.reserve(x,d,.394,.394)
        continue
    grove(x,d,z-.197,ht,spread)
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
surface('Pena','aebfc4',.31,.04)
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


def convoy(mx,my,t):
    # A pusher with two lighters abreast, one with gravel, one under hatches.
    b=city_parts()
    bow=[(-2.65,-.47),(2.02,-.47),(2.6,-.41),(2.6,.41),(2.02,.47),(-2.65,.47)]
    for side in (-1,1):
        y0=.5*side
        for profile,m in [([(-.12,.9),(.06,.95)],'2a2f38'),([(.05,.955),(.13,.975)],'7c2a22'),
                          ([(.12,.98),(.36,1.)],'39424f'),([(.33,1.012),(.37,1.012)],'6a7480')]:
            rings(b,[[(1.32+x*q,y0+y*q,z) for x,y in bow] for z,q in profile],m)
        for v in (-.33,.33):
            b.block(1.12,y0+v,.44,4.3,.04,.15,'5c6673')
        for u in (-1.03,3.27):
            b.block(u,y0,.44,.04,.7,.15,'5c6673')
        if side<0:
            for k in range(5):
                frieze(b,-.6+.86*k,y0,[(.38,.86,.62),(.62,.3,.12)],'c4ab84' if k%2 else 'b89c74')
        else:
            for k in range(8):
                b.block(-.77+.541*k,y0,.545,.5,.72,.07,'6f8b93' if k%2 else '7f9ba2')
        for u in (-1.2,3.55):
            for v in (-.27,.27):
                b.vertical(u,y0+v,.37,.47,.035,iron,n=6)
        b.vertical(3.7,y0,.37,.78,.013,iron,n=4)
        b.block(3.7,y0,.79,.04,.04,.05,'Svetlá')
    aft=[(-1.05,-.55),(.72,-.62),(1.,-.62),(1.,.62),(.72,.62),(-1.05,.55)]
    for profile,m in [([(-.1,.9),(.06,.95)],'2a2f38'),([(.05,.955),(.14,.975)],'7c2a22'),
                      ([(.13,.98),(.4,1.)],'24466c'),([(.37,1.015),(.415,1.015)],paint)]:
        rings(b,[[(-2.42+x*q,y*q,z) for x,y in aft] for z,q in profile],m)
    line(b,-2.55,0,.41,1.3,.86,.36,paint)
    line(b,-2.55,0,.76,1.42,.98,.04,'c9d0d4')
    line(b,-2.38,0,.8,.74,.66,.36,paint)
    line(b,-2.38,0,1.15,.86,.78,.045,'24466c')
    for z,w,l,n in [(.6,1.3,.86,5),(1.,.74,.66,3)]:
        for k in range(n):
            for v in (-1,1):
                x=-2.55+(k-(n-1)/2)*w/n if n==5 else -2.38+(k-1)*.22
                b.block(x,v*(l/2+.004),z,.6*w/n,.014,.13 if n==5 else .17,'smoke' if (k+v)%3 else 'honey')
    for v in (-.2,0,.2):
        b.block(-2.006,v,1.,.014,.16,.17,'smoke')
    for v in (-.24,.24):
        b.vertical(-3.02,v,.78,1.16,.07,'24466c',n=8)
        b.vertical(-3.02,v,1.08,1.13,.074,red,n=8)
    b.vertical(-2.5,0,1.18,1.72,.016,paint,n=5)
    b.block(-2.5,0,1.5,.05,.42,.02,paint)
    b.block(-2.5,0,1.73,.04,.04,.05,'Svetlá')
    for v in (-.5,.5):
        for z in (.52,.6):
            b.block(-2.5,1.1*v,z,1.75,.012,.012,paint)
    # A low bow wave on both sides and the narrow wash of the two screws.
    for side in (-1,1):
        for x0,y0,x1,y1,w in [(4.,.3,2.9,1.12,.07),(2.9,1.12,-.6,1.5,.05),(-3.5,.26,-7.4,.5,.13)]:
            quad=[(x0,side*(y0-w),.014),(x0,side*(y0+w),.014),(x1,side*(y1+.3*w),.014),(x1,side*(y1-.3*w),.014)]
            b.face(quad if side>0 else quad[::-1],'Pena')
    b.draw('Dunaj • tlačná zostava',mx,my,.002,t)
    tricolour('Vlajka tlačného remorkéra',*move(mx,my,t,-3.4,0),.86,.2,[paint,blue,red],t+pi)


# Down the river with gravel for the winter harbour.
convoy(*shore(8.3,-9.9),-.17)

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
surface('Porast','91a84c',.916,texture=('56742f',(.414,.593,.664),.143))
surface('Kosba','9fb558',.92,texture=('77933e',(.83,1.21,.9),.1))
surface('Lúka • vysoká','8fa94c',.93,texture=('557a35',(2.3,3.1,2.),.12))
surface('Breh','8c8976',.918,texture=('3f4743',(8.4,10.1,6.8),.116))
surface('Cesta','bd774c',.89,texture=('91583f',(4.839,2.571,6.442),.063))
surface('Piesok','ecd3a0',.94,texture=('cfae78',(2.7,3.4,2.2),.07))


def near(x):
    return -64.839+x*.091+4.341*cos(.129*x-2.671)+.468*sin(.328*x+1.039)


def path(x,d):
    return x,near(x)-d


def slope(x):
    return atan2(near(x+.1)-near(x-.1),.2)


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
for y in [11.99,24.361]:
    grid_mesh('Ground cover • chodník',104,3,
              lambda i,j:xyz(*path(1.07*(i-52),y+.518*j+
                                   .715*sin(i*.371)+1.242*cos(i*.134)),.964),road)

# The summer beach fills the bay in the bank and goes on behind the walk.
beach=(-13.6,1.2)


def sand_at(x,y):
    """Height of the beach at y metres behind the edge, negative towards the water."""
    if y>-.2:
        return .957
    s=min(1,max(0,(x-beach[0])/(beach[1]-beach[0])))
    out=.4+6.9*sin(pi*s)**.6*(1+.06*sin(9.*s+1.))
    t=min(1,(-.2-y)/out)
    return .9+.012*sin(3.1*x+2.*y)-(0 if t<.66 else 1.1*((t-.66)/.34)**1.2)


def sand(i,j):
    x=beach[0]+(beach[1]-beach[0])*i/56
    out=.4+6.9*sin(pi*i/56)**.6*(1+.06*sin(9.*i/56+1.))
    return xyz(*path(x,-.2-out*j/14-1e-6),sand_at(x,-.2-out*j/14-1e-6))


def dune(i,j):
    s=i/56
    return xyz(*path(beach[0]-.4+(beach[1]-beach[0]+.8)*s,2.9+(.25+6.6*sin(pi*s)**.42*(1+.05*sin(11*s)))*j/4),.952)


grid_mesh('Shore',56,14,sand,'Piesok')
grid_mesh('Ground cover • piesok',56,4,dune,'Piesok')


def park_lamp(x,d,z,h,power=0.):
    """A globe on an iron post, light enough to stand here in numbers."""
    b=city_parts()
    lathe(b,0,0,[(0,.055*h),(.06*h,.05*h),(.07*h,.03*h),(.2*h,.024*h),(.22*h,.016*h),(.77*h,.013*h),(.785*h,.05*h),(.8*h,.05*h)],iron,6)
    lathe(b,0,0,[(.795*h,.04*h),(.83*h,.082*h),(.892*h,.1*h),(.955*h,.08*h),(.99*h,.03*h)],'opal',9)
    b.draw('Sad • lampa',x,d,z)
    if power:
        lamp('Promenade lamp',xyz(x,d,z+.82*h),power,h*.123,'ffc57f')


b=city_parts()
for j in range(-29,30):
    u=j*1.673
    p,q=path(u,.151),path(u+1.673,.151)
    # Open towards the beach, the landing of the hotel ship and the rowers' pontoon.
    open_side=beach[0]+.4<u+.84<beach[1]-.4 or min(abs(u+.84+19.24),abs(u+.84-15.9))<.3
    if not open_side:
        span(b,p,q,.919,.364,.197,buff)
        for v in [1.204,1.328]:
            b.tube((*p,v),(*q,v),.013,iron,n=5)
        b.vertical(*p,1.113,1.406,.021,iron,n=6)
        if j%3==2 and abs(u)<31:
            b.vertical(*p,1.404,1.43,.039,gold,n=6)
    if j%4==1:
        park_lamp(*path(u,.429),.983,1.174,.831)
    if j%2==0 and not open_side:
        for k in range(4):
            x=u+uniform(.142,1.518)
            t=uniform(.16,.49)
            xx,d=path(x,-1.274)
            lathe(b,xx,d,[(-.112,t*.693),(.143,t),(.33,t*.842),(.431,t*.371)],
                  choose([stone,'575b51','73634e','5a564c']),5,uniform(0,3))
for x in range(12):                                      # timber edging between the walk and the sand
    p,q=path(beach[0]+.2+1.2*x,.06),path(beach[0]+1.4+1.2*x,.06)
    span(b,p,q,.86,.16,.155,'c9a877' if x%2 else 'bd9a68')
b.draw('Štrk • zábradlie',0,0,0)
walks=[(*path(uniform(-34,34),uniform(.511,1.579)),.99,choose([1,2,2,3])) for i in range(27)]
strollers('Na nábreží',1763,walks,coats,.355)
# The fairway: green cones along the far side, red drums along the near one.
b=city_parts()
for x,d,m in [(-14.376,-28.611,'3e9662'),(13.561,-34.298,'3a9c67'),
              (-20.891,-48.557,red),(4.577,-46.931,red)]:
    lathe(b,x,d,[(-.093,.257),(.123,.169),(.179,.231),(.21,.071),(.29,.034)],m,9)
    b.vertical(x,d,.195,.463,.014,paint,n=5)
    b.vertical(x,d,.417,.563,.062,m,.014 if m!=red else .062,n=6)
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
# to find by lowering the price chart: it stands free on the lawn.
group('23  •  Františkánska veža')
gazebo=(-5.276,-97.237)
trails=city_parts()
lengths=[31.,29.1,17.6,11.271,18.961,26.,29.771,38.]


def trail(k,u,v=0):
    t=u/lengths[k]
    # The second path bends towards the beach, on the line from the pinnacle to the castle.
    bend=-1.5*t*t if k==2 else 1.185*sin(t*4.61+k)*t*t
    return move(0,0,k*pi/4+.202,u,v+bend)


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
    if i not in (1,2):
        park_lamp(*move(*gazebo,a,4.229,0),1.016,1.436,.727)
garden.draw('Ružové záhony',*gazebo,0)

# Crown lanterns on the bridge, visible from the park when panning right.
for x in [22.693,28.037,36.69,45.493,52.764]:
    lamp('Most • súmrak',xyz(*snp(x,1.412),height(x)+1.08),
         1.84,.494,'ffe5ad',xyz(*snp(x,.522),height(x)))


# Walkers round the pinnacle and on the winding walk below the river.
visitors=[]
for j in range(15):
    u=(3.161 if j<8 else 5.257)+uniform(-.357,.387)
    x,d=trail(j%8,u,uniform(-.131,.131))
    visitors.append((x+gazebo[0],d+gazebo[1],1.024 if j<8 else .978+.0021*(j%8),1+j%3))
for j in range(12):
    x=-18.914+3.377*j+uniform(-.819,.823)
    t=(x/1.07+52)
    visitors.append((x,near(x)-12.671-.715*sin(t*.371)-1.242*cos(t*.134),.964,choose([1,2])))
strollers('Sad Janka Kráľa • chodci',297,visitors,coats,.348)


# People, boats and furniture of the near bank are drawn in their own axes:
# u to the right or ahead, v to the far side, w up.
group('25  •  Život na brehu')
turf=.943                                                # the lawn of the park
ludia=Random(2127)
SKIN=['a36643','c1845a','ebad87','875644','dca07a']
HAIR=['49342a','322a23','c9a279','6b4a30','8f8a84']
TOPS=['b05526','fff4da','456981','9c1323','efbb68','6fa3a8','e9e4da','d2603f','3e7d68','f0d9a8','7d5a8c','e58a9a']
TROUSERS=['293445','443b3a','4a595f','594236','c9bda4','5b7a94']
CLOTHS=[('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('6a8f4f','f4ecd2'),('b65a7a','f6e2d8')]
# Legs, trunk and arms in units of the body's height, looking along u.
POSES={
    'stand':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'walk':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'carry':([(0,.04,.48),(.11,.045,0)],(0,.46,0,.81),[(0,.12,.79),(.03,.1,1.03)]),
    'sit':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'chair':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'lie':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'row':([(0,.05,.05),(.32,.05,.1)],(-.02,0,-.1,.36),[(-.08,.12,.34),(.2,.1,.24)]),
    'ride':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


class Kút(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,d=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into,self.o,self.k=into,(x,d,z),k
        self.c,self.s=cos(a)*k,sin(a)*k

    def at(self,u,v,w=0.):
        x,d,z=self.o
        p=x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Kút) else p

    def add(self,vs,fs,m):
        x,d,z=self.o
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def person(f,u,v,w=0.,a=0.,pose='stand',h=.375,top=None,legs=None):
    g=Kút(f,u,v,w,a,h*ludia.uniform(.93,1.07))
    leg,(x0,z0,x1,z1),(p,q)=POSES[pose]
    top,legs,skin=top or ludia.choice(TOPS),legs or ludia.choice(TROUSERS),ludia.choice(SKIN)
    for s in (-1,1):
        k=s if pose in ('walk','carry') else 1
        for i,j in zip(leg,leg[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,legs,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if pose=='walk' else 1),q[1]*s,q[2]),.03,skin,n=3)
    t=Vector((x1-x0,0,z1-z0)).normalized()
    e=Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,top,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,skin,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,ludia.choice(HAIR),.05,n=5)


def child(f,u,v,w=0.,a=0.,pose='stand'):
    person(f,u,v,w,a,pose,ludia.uniform(.21,.27))


def blanket(f,u,v,w=0.,a=0.,count=3,kids=0,k=1.):
    """People on a rug in the grass, most of them looking at the river."""
    g=Kút(f,u,v,w,a,k)
    m,s=ludia.choice(CLOTHS)
    g.block(0,0,.007,.62,.5,.014,m)
    for k in (-1,0,1):
        g.block(.19*k,0,.0165,.05,.48,.005,s)
    spots=[(-.19,.02),(.17,.08),(0,-.2),(-.36,-.24),(.4,-.14)]
    for k,(i,j) in enumerate(spots[:count]):
        pose='lie' if k==1 and ludia.random()<.45 else 'sit'
        person(g,i,j,.02,pi/2-a+ludia.uniform(-.9,.9),pose)
    for k in range(kids):
        child(g,.5+.2*k,.12-.3*k,0,ludia.uniform(0,tau),ludia.choice(['sit','stand']))
    g.block(.02,.13,.05,.1,.07,.07,'a9743f')
    g.vertical(-.02,-.03,.02,.1,.012,'3f6b46',.006,n=5)


def dog(f,u,v,w=0.,a=0.,m='8a5a34',k=.17):
    g=Kút(f,u,v,w,a,k)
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
        p,q=ring[k],ring[k+1]
        c=m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.045),(*q,w+h-.3*r-.045),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def table(f,u,v,w,count=3,cloth='fbf3e2',a=0.):
    f.vertical(u,v,w,w+.15,.016,iron,n=5)
    f.vertical(u,v,w+.145,w+.158,.13,cloth,n=9)
    f.vertical(u+.03,v-.03,w+.158,w+.2,.016,'e8c26a',.02,n=5)
    for k in range(4):
        t=a+k*pi/2
        g=Kút(f,u+.235*cos(t),v+.235*sin(t),w,t+pi)
        g.block(-.01,0,.082,.1,.11,.012,'7c5233')
        g.block(-.062,0,.15,.012,.11,.07,'7c5233')
        for i in (-.045,.03):
            for j in (-.045,.045):
                g.tube((i,j,.077),(i,j,0),.007,iron,n=3)
        if k<count:
            person(g,-.02,0,0,0,'chair')


def bench(f,u,v,w,a,count=2,l=.66):
    g=Kút(f,u,v,w,a)
    g.block(0,0,.084,.13,l,.018,'8a5a35')
    g.block(-.075,0,.165,.018,l,.075,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.038,.12,.024,.074,iron)
    for k in range(count):
        person(g,-.01,(k-(count-1)/2)*.21+.03,0,ludia.uniform(-.3,.3),'chair')


def bicycle(f,u,v,w,a,m,rider=True):
    g=Kút(f,u,v,w,a,.355)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rider:
        person(f,u,v,w,a,'ride')


def bulbs(f,p,q,count,sag):
    """A string of bulbs that glow at night."""
    last=p
    for k in range(1,count+1):
        t=k/count
        now=tuple(i+(j-i)*t for i,j in zip(p,q))
        now=(*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.006,iron,n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-.05,.01),(now[2]-.026,.026),(now[2]-.004,.01)],head,5)
        last=now


def outline(l,w,bow=.3,stern=.8,n=5):
    """Half breadths of a hull from the stern to the stem and back."""
    side=[(-.5*l,.5*w*stern),(-.36*l,.5*w)]
    side+=[((.5-bow+bow*k/n)*l,.5*w*(1-(k/n)**2.1)) for k in range(n)]
    return [(x,-y) for x,y in side]+[(.5*l,0)]+[(x,y) for x,y in side[::-1]]


def hull(f,l,w,rows,bow=.3,stern=.8,sheer=0.):
    """Shells stacked along the height: rows of (height and size pairs, colour)."""
    shape=outline(l,w,bow,stern)
    for profile,m in rows:
        rings(f,[[(x*k,y*k,z+sheer*max(0,x/l+.1)**2*(z>.05)) for x,y in shape] for z,k in profile],m)


def wake(f,l,w,reach,power=1.):
    """Broken white water: two arms from the bow, a wash behind the stern. The bow is at +u."""
    count=[0]
    def fleck(x,y,a,long,wide):
        count[0]+=1                                      # neighbours never share a level
        c,s,z=cos(a),sin(a),.012+.03*(count[0]*.618034%1)
        f.face([(x+i*c-j*s,y+i*s+j*c,z) for i,j in
                [(-.5*long,0),(-.05*long,-.5*wide),(.5*long,0),(.05*long,.5*wide)]],'Pena')
    for s in (-1,1):
        n=round(17*power*reach**.5)
        for k in range(n):
            t=((k+ludia.random())/n)**1.35
            x=.47*l-t*reach
            y=s*(.5*w*min(1,.25+5*t)+.34*t*reach+ludia.uniform(-.05,.05)*(1+4*t))
            fleck(x,y,s*-.36+ludia.uniform(-.12,.12),(.62-.34*t)*ludia.uniform(.6,1.2)*w**.4,.1*(1-.62*t)*ludia.uniform(.6,1.3))
    n=round(30*power*reach**.5)
    for k in range(n):
        t=((k+ludia.random())/n)**1.2
        fleck(-.5*l-t*reach,ludia.gauss(0,.2*w*(1+1.1*t)),ludia.uniform(-.16,.16),
              (.66-.3*t)*ludia.uniform(.5,1.2)*w**.4,(.13-.07*t)*ludia.uniform(.6,1.4))

# Trees of the near bank: a spray of small leaves at the end of every branch,
# the light ones on top. The last tints are blossoms.
TINTS=['4d7836','6b9a42','8fb84e','b3cd60','cfdc7c','6a9049','90b25c','b6c86e','d3da8c','466f38','669244','92b454','b4cc68','548038','e2e294',
       'd8432f','f0a03a','f8efd8','8a6fc0','e98aa6','f4cf4e']


def leaf_tone(tone):
    """Leaves of the near trees let more of the low sun through."""
    m=foliage('Sad • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value=.47
    return m


crowns=Batch([leaf_tone(h) for h in TINTS])
twigs,wood=city_parts(),Random(5038)
linden_tint,willow_tint,poplar_tint,plane_tint=(0,1,2,3),(5,6,7,8),(9,10,11,12),(1,2,3,4)
birch_tint,chestnut_tint=(10,2,12,14),(13,1,2,3)


def spray(p,w,h,tint,n,size=.27):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u=2.4*j+wood.uniform(-.4,.4),wood.uniform(-.9,1.)
        out,side=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end=p+out*w*sqrt(1-.8*u*u)*wood.uniform(.72,1.08)+up*h*u
        way=(out*.8+side*wood.uniform(-.7,.7)+up*wood.uniform(-.55,.45)).normalized()*size*wood.uniform(.75,1.2)
        shade=tint[1:] if u>.02 else tint[:2]
        base,t=end-way,way.cross(up).normalized()*size*wood.uniform(.2,.28)
        mid=base.lerp(end,.5)+up*.07*size
        crowns.face([base,mid-t,end,mid+t],wood.choice(shade))
        for s in (-1,1):
            q=p.lerp(end,wood.uniform(.45,1.1))
            e=q+(out*.3+side*.5*s+up*wood.uniform(-.3,.3)).normalized()*size*.72
            t=(e-q).cross(up).normalized()*size*.17
            m=q.lerp(e,.55)+up*.05*size
            crowns.face([q,m-t,e,m+t],wood.choice(shade))


def tree(x,d,h,tint=linden_tint,wide=1.,ends=58,n=11,z=turf,bark='Bark',low=.3):
    """A broad crown of separate clouds on a forked trunk."""
    row=TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,bark,.017*h,7)
    for j in range(ends):
        t,a=(j+.5)/ends,2.4*j+wood.uniform(-.2,.2)
        w=wide*h*.35*sin(pi*(.2+.72*t))*(1. if j%3 else .5)*wood.uniform(.9,1.1)
        c=x+w*cos(a),d+w*sin(a),z+h*(low+.05+(.84-low)*t)
        if j%3==1:
            twigs.tube((x,d,z+(low+.04)*h),c,.012*h,bark,.003*h,4)
        spray(xyz(*c),.125*h*wide**.5,.1*h,tint,n,.045*h+.09)
    inner(x,d,z,h,.27*wide,low+.06,.84,80,tint,.052*h)
    row.finish()


def inner(x,d,z,h,wide,low,high,count,tint,size):
    """Broad leaves in the shade of the crown close the gaps between the sprays."""
    for j in range(count):
        a,t=2.4*j,(j+.5)/count
        w=wide*h*sin(pi*(.16+.74*t))*wood.uniform(.2,1.)
        p=xyz(x+w*cos(a),d+w*sin(a),z+h*(low+(high-low)*t))
        out,side=xyz(cos(a),sin(a),0)*size,xyz(-sin(a),cos(a),wood.uniform(-.5,.5))*.72*size
        crowns.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],wood.choice(tint[:2]))


def poplar(x,d,h,ends=72,n=9,z=turf):
    """A slender Lombardy poplar."""
    row=TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.7*h),.0135*h,'Bark',.004*h,5)
    for j in range(ends):
        t,a=(j+.5)/ends,2.4*j+wood.uniform(-.3,.3)
        w=h*(.022+.085*sin(pi*min(1.,.14+.88*t)))*(1. if j%3 else .3)
        spray(xyz(x+w*cos(a),d+w*sin(a),z+h*(.05+.89*t)),h*.058*(1.15-.55*t),h*.05,poplar_tint,n,.25)
    inner(x,d,z,h,.062,.08,.86,120,poplar_tint,.03*h)
    row.finish()


def birch(x,d,h,z=turf):
    row=TreeSpan(x,d,z,crowns,twigs)
    lean=wood.uniform(-.05,.05)*h
    twigs.tube((x,d,z-.05),(x+lean,d,z+.86*h),.018*h,'efe9da',.005*h,6)
    for k in range(4):
        twigs.vertical(x+lean*(.1+.12*k),d,z+h*(.06+.1*k),z+h*(.072+.1*k),.0187*h,'3c3a36',n=6)
    for j in range(62):
        t,a=(j+.5)/62,2.4*j+wood.uniform(-.3,.3)
        w=h*.2*sin(pi*(.16+.78*t))*(1. if j%3 else .35)
        spray(xyz(x+lean*.8+w*cos(a),d+w*sin(a),z+h*(.27+.68*t)),h*.085,h*.07,birch_tint,10,.2)
    inner(x+.7*lean,d,z,h,.13,.3,.9,60,birch_tint,.034*h)
    row.finish()


def willow(x,d,h,z,lean=0.):
    """A weeping willow whose strands hang almost to the water."""
    row=TreeSpan(x,d,z,crowns,twigs)
    X,D=x+lean*h*.5,d-.04*h
    twigs.tube((x,d,z-.15),(X,D,z+.5*h),.042*h,'Bark',.024*h,7)
    for j in range(30):
        a,w=2.4*j,h*.34*sqrt((j+.5)/30)
        c=X+w*cos(a),D+w*sin(a),z+h*(.92-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.013*h,'Bark',.004*h,4)
        spray(xyz(*c),.12*h,.09*h,willow_tint,11,.24)
    for j in range(126):
        a,w=2.4*j+wood.uniform(-.2,.2),h*wood.uniform(.13,.47)
        q=xyz(X+w*cos(a),D+w*sin(a),z+h*(.95-1.05*(w/h)**1.6))
        out,side=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        tint=wood.choice(willow_tint)
        for i in range(wood.randint(7,12)):
            e=q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t=e+side*s*.02*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.006*h-side*.003*h,t,q.lerp(t,.5)+out*.006*h+side*.003*h],tint if i%3 else wood.choice(willow_tint))
            q=e
    row.finish()


def bush(x,d,r,tint=chestnut_tint,bloom=None,z=turf):
    """A round shrub, in flower if bloom names a tint."""
    row=TreeSpan(x,d,z,crowns,twigs)
    for j in range(9):
        a,w=2.4*j,r*.66*sqrt((j+.3)/9)
        spray(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,12,.17)
    if bloom:
        for j in range(round(60*r)):
            a,e=2.4*j,wood.uniform(.1,1.35)
            p=xyz(x+r*1.02*cos(a)*cos(e),d+r*1.02*sin(a)*cos(e),z+r*(.3+.86*sin(e)))
            s,t=xyz(.05,0,0),xyz(0,.02,.045)
            crowns.face([p-s,p-t,p+s,p+t],bloom)
    row.finish()


def plant(p,h,bloom):
    """A garden flower: three blades and two heads turned to the walk."""
    for k in range(3):
        a=wood.uniform(0,pi)
        s=xyz(cos(a),sin(a),0)
        tip=p+up*h*wood.uniform(.7,1.)+s*h*wood.uniform(-.4,.4)
        crowns.face([p-s*.016,p.lerp(tip,.55)+s*.03,tip,p.lerp(tip,.55)-s*.03],wood.choice((1,2,3,11)))
    for k in range(2):
        q=p+up*h*wood.uniform(.8,1.12)+xyz(wood.uniform(-.06,.06),wood.uniform(-.05,.05),0)
        s,t=xyz(wood.uniform(.032,.05),0,0),xyz(0,.022,wood.uniform(.034,.05))
        crowns.face([q-s,q-t,q+s,q+t],bloom)

group('26  •  Na Dunaji')
surface('Paluba','c39a66',.78,texture=('9c7547',(3.4,.9,1.),.01))
teak='Paluba'
cabin_light=[window,window,blue,warm,'honey','honey']


def hotel_ship(f,l=12.8,w=1.86):
    """A river cruiser at its mooring: two rows of cabins below a sun deck. The bow is at +u."""
    hull(f,l,w,[([(-.14,.975),(.07,.99)],'22365c'),([(.06,.992),(.115,.997)],'b3312b'),
                ([(.105,.99),(.36,1.),(.5,1.004)],paint),([(.455,1.007),(.485,1.007)],'22365c')],.15,.84)
    def house(x0,x1,y,z0,z1,m,rake=0.):
        rings(f,[[(x0,-y,z),(x1-.34-r,-y,z),(x1-r,-.55*y,z),(x1-r,.55*y,z),(x1-.34-r,y,z),(x0,y,z)]
                 for z,r in ((z0,0),(z1,rake))],m)
    house(-.482*l,.392*l,.465*w,.49,.93,paint)
    house(-.488*l,.4*l,.488*w,.925,.965,'e7e2d6')
    house(-.482*l,.372*l,.462*w,.96,1.37,paint,.05)
    house(-.49*l,.378*l,.492*w,1.365,1.41,'22365c')
    house(-.485*l,.372*l,.474*w,1.4,1.418,teak)
    for s in (-1,1):
        for z,h,step,wide,out in ((.72,.27,.455,.3,.466),(1.17,.27,.455,.33,.462),(.3,.1,.62,.17,.502)):
            n=round(.82*l/step)
            for k in range(n):
                f.block(-.462*l+.012+(k+.5)*step,s*(out*w+.004),z,wide,.022,h,ludia.choice(cabin_light))
        for z in (1.5,1.585):
            f.block(-.057*l,s*.47*w,z,.84*l,.014,.014,paint)
        for k in range(23):
            f.block(-.475*l+.0381*k*l,s*.47*w,1.5,.016,.016,.17,paint)
    for z in (.72,1.17):
        for y in (-.3,.03,.32):
            f.block(.392*l-(.02 if z<1 else .285),y*w,z,.03,.24*w,.2,ludia.choice(cabin_light))
    # Awning, wheelhouse, deck chairs and a few guests on the sun deck.
    for x in (-1.9,-.6,.7,2.):
        for y in (-.4,.4):
            f.vertical(x,y*w,1.41,1.8,.016,paint,n=4)
    for k in range(4):
        f.block(-1.9+1.3*k+(-.31 if k else 0),0,1.815+.004*k,1.28,.9*w,.03,'f3ead6' if k%2 else 'dfe7ea')
    f.block(.262*l,0,1.52,.95,.62*w,.22,paint)
    f.block(.262*l,0,1.7,.97,.63*w,.15,window)
    f.block(.262*l,0,1.8,1.12,.72*w,.05,'22365c')
    f.vertical(.25*l,.1,1.82,2.16,.014,iron,n=4)
    f.block(.25*l,.1,2.17,.05,.05,.05,head)
    for k in range(9):
        x=-.465*l+.42*k
        y=(-.24 if k%2 else .2)*w
        g=Kút(f,x,y,1.42,-pi/2+.3)
        g.block(.05,0,.05,.32,.14,.02,'e9dfc8' if k%3 else 'd98b5f')
        g.tube((-.1,0,.06),(-.2,0,.17),.05,'e9dfc8' if k%3 else 'd98b5f',n=4)
        if k%3!=1:
            person(g,-.02,0,.05,0,'lie')
    for x,y,t in ((-1.3,-.2,2.),(-1.1,.1,4.),(.2,-.25,1.),(1.5,.1,3.),(2.5,-.36,4.6)):
        person(f,x,y*w,1.42,t)
    for k in range(6):
        g=Kút(f,-.44*l+k*.115*l,-.476*w,1.27)
        archivolt(g,0,-.012,.2,.05,.05,.022,.02,'ed6c1a',8,0,tau)


def catamaran(f,l=5.8,w=2.):
    """The fast ferry to the next capital up the river. The bow is at +u."""
    for s in (-1,1):
        hull(Kút(f,0,.355*s*w),l,.29*w,[([(-.14,.95),(.06,.985)],'2a2f38'),([(.05,.99),(.17,1.003)],red),
                                        ([(.16,1.),(.46,1.03)],paint)],.36,.9,.16)
    def deck(z0,z1,back,front,y,m,rake=0.):
        rings(f,[[(back,-y,z),(x-.5,-y,z),(x-.12,-.6*y,z),(x,0,z),(x-.12,.6*y,z),(x-.5,y,z),(back,y,z)]
                 for z,x in ((z0,front),(z1,front-rake))],m)
    deck(.33,.505,-.485*l,.335*l,.47*w,paint)
    deck(.5,.655,-.44*l,.3*l,.425*w,paint,.05)
    deck(.65,.9,-.436*l,.292*l,.412*w,window,.26)
    deck(.895,1.02,-.448*l,.262*l,.43*w,paint,.18)
    deck(.93,.965,-.45*l,.259*l,.436*w,red,.02)
    for s in (-1,1):
        f.block(-.08*l,s*.4285*w,.575,.62*l,.012,.05,red)
        for k in range(9):
            f.block(-.405*l+.34*k,s*.409*w,.775,.25,.022,.17,ludia.choice(cabin_light))
    deck(1.01,1.1,-.09*l,.17*l,.25*w,paint)
    deck(1.095,1.27,-.085*l,.165*l,.24*w,window,.17)
    deck(1.265,1.33,-.1*l,.145*l,.26*w,paint,.06)
    f.vertical(-.06*l,0,1.32,1.74,.018,paint,.01,n=5)
    f.block(-.06*l,0,1.56,.05,.42,.025,paint)
    f.block(-.06*l,0,1.755,.05,.05,.05,head)
    for s in (-1,1):
        for z in (1.12,1.21):
            f.block(-.27*l,s*.405*w,z,.33*l,.014,.014,paint)
        for k in range(6):
            f.block(-.435*l+.066*k*l,s*.405*w,1.115,.016,.016,.2,paint)
    for k in range(9):
        person(f,-.41*l+.19*k,ludia.uniform(-.3,.3)*w,1.02,ludia.uniform(-.6,.6),ludia.choice(['stand','chair']))


def tug(f,l=3.,w=1.02):
    hull(f,l,w,[([(-.14,.95),(.05,.98)],'8c2b22'),([(.04,.985),(.3,1.01),(.37,1.03)],'2b2f36'),
                ([(.36,1.045),(.4,1.045)],'e2a93a'),([(.395,.95),(.412,.94)],'9a6b46')],.42,.88,.3)
    f.block(.08,0,.56,1.,.6,.32,paint)
    f.block(.08,0,.735,1.1,.7,.035,'c94a34')
    f.block(.3,0,.8,.5,.52,.12,paint)
    f.block(.3,0,.94,.52,.54,.17,window)
    f.block(.3,0,1.045,.66,.68,.045,'c94a34')
    f.block(.3,-.274,.94,.2,.014,.13,'honey')
    f.vertical(-.24,0,.74,1.16,.12,'2b2f36',.1,n=9)
    f.vertical(-.24,0,.95,1.05,.118,'e2a93a',.114,n=9)
    f.vertical(.22,0,1.06,1.62,.014,paint,n=4)
    f.block(.22,0,1.45,.03,.3,.02,paint)
    f.block(.22,0,1.63,.045,.045,.05,head)
    for s in (-1,1):
        for x in (-.95,-.45,.05,.55):
            f.tube((x,s*.515,.24),(x,s*.565,.24),.095,'1f2024',n=8)
        for x in (-.2,.12,.4):
            f.block(x,s*.304,.6,.13,.014,.1,'smoke')
    for y in (-.13,.13):
        f.vertical(-.95,y,.4,.58,.035,iron,n=6)
    person(f,-.72,.12,.41,2.4,'stand',top='d9612e')


def kayak(f,u,v,a,m,l=1.12,top=None):
    g=Kút(f,u,v,0,a)
    hull(g,l,.17,[([(-.04,.7),(.03,1.),(.065,.8)],m)],.46,.12)
    g.vertical(-.06,0,.06,.075,.055,'2b2d33',n=7)
    person(g,-.08,0,.03,0,'row',.35,top)
    g.tube((.07,-.29,.24),(.07,.29,.12),.009,'2b2d33',n=3)
    for s,z in ((-1,.25),(1,.11)):
        g.block(.07,.31*s,z,.05,.1,.014,m)


def scull(f,l,w,m,crew=0,oars=True,top=None):
    """A racing shell with its riggers; the crew look aft."""
    hull(f,l,w,[([(-.02,.86),(.04,1.),(.062,.88)],m)],.43,.08)
    for k in range(crew):
        x=(k-(crew-1)/2)*.36
        person(f,x,0,.03,pi,'row',.35,top)
        if oars:
            for s in (-1,1):
                f.tube((x-.1,.03*s,.16),(x+.05,.56*s,.04),.008,'e8dcc0',n=3)
                f.block(x+.06,.58*s,.03,.05,.11,.012,'e9b53a')


def sail(f,tack,clew,peak,belly,m,n=6):
    """A triangular sail that swells to the side of belly."""
    a,b,c=Vector(tack),Vector(clew),Vector(peak)
    rows=[]
    for i in range(n+1):
        t=i/n
        p,q=a.lerp(c,t),b.lerp(c,t)
        rows.append([tuple(p.lerp(q,s)+Vector((0,belly*sin(pi*s)*(1-t)**.6*sin(pi*(.25+.6*t)),0))) for s in (0,.25,.5,.75,1)])
    for low,high in zip(rows,rows[1:]):
        for k in range(4):
            f.face([low[k],low[k+1],high[k+1],high[k]],m)


def yacht(f,l=2.5):
    hull(f,l,.31*l,[([(-.12,.84),(.05,.96)],'24466c'),([(.045,.97),(.25,1.02)],paint),([(.24,.9),(.254,.88)],teak)],.5,.72,.2)
    f.block(.12,0,.33,.75,.36,.17,paint)
    f.block(.12,0,.35,.62,.372,.07,window)
    f.vertical(.3,0,.3,3.05,.02,paint,.011,n=5)
    f.tube((.3,0,.62),(-.86,.24,.6),.018,paint,n=4)
    sail(f,(.27,0,.68),(-.84,.24,.66),(.29,0,2.98),.2,'fffaf0')
    sail(f,(1.16,0,.4),(.22,.3,.56),(.32,0,2.72),.16,'f8efdc',5)
    for x,y,t in ((-.72,-.2,1.2),(-.42,-.26,1.5)):
        person(f,x,y,.27,t,'sit',top='c8402f' if x<-.5 else 'f2e6cf')


def paddle_board(f,u,v,a,m,top=None):
    g=Kút(f,u,v,0,a)
    hull(g,.72,.2,[([(-.01,.9),(.018,1.),(.03,.95)],m)],.4,.55)
    person(g,-.02,0,.03,0,'stand',.35,top)
    g.tube((.12,-.09,.02),(.05,-.05,.36),.008,'2b2d33',n=3)


def swan(f,u,v,a,k=1.):
    g=Kút(f,u,v,0,a,k)
    g.tube((-.15,0,.05),(.1,0,.07),.065,'fbf7ec',.075,n=7)
    g.tube((-.14,0,.075),(-.26,0,.14),.055,'fbf7ec',.012,n=5)
    g.tube((.09,0,.09),(.17,0,.25),.026,'fbf7ec',.018,n=5)
    g.tube((.155,0,.262),(.225,0,.24),.026,'fbf7ec',.016,n=5)
    g.tube((.222,0,.241),(.262,0,.228),.012,'e2743a',.005,n=3)


def duck(f,u,v,a):
    g=Kút(f,u,v,0,a,.62)
    g.tube((-.16,0,.04),(.1,0,.05),.055,'8d7a63',.06,n=6)
    g.tube((.1,0,.08),(.15,0,.16),.036,'2f5b45',.04,n=5)
    g.tube((.17,0,.15),(.23,0,.14),.016,'e0a53a',.012,n=3)


def angler(f,u,v,w,a,pose='stand'):
    person(f,u,v,w,a,pose)
    g=Kút(f,u,v,w,a)
    z=.18 if pose=='stand' else .12
    g.tube((.1,.04,z),(1.05,.1,z+.38),.009,'3b2f28',.003,n=3)


water_life=city_parts()
f=Kút(water_life,-19.7,-59.15,0,pi-.11)
hotel_ship(f)
for u,x in ((-5.7,-13.9),(-1.6,-17.4),(3.4,-23.6),(5.6,-26.)):                    # mooring lines to the bank
    water_life.tube(f.at(u,.93,.52),(*path(x,-.03),.98),.013,'d8cbb0',n=4)
# A pontoon and a gangway with guests on their way back on board.
f.block(.55,1.85,.1,2.7,.95,.3,'8f979c')
f.block(.55,1.85,.26,2.74,.99,.025,'b9b2a2')
g=Kút(f,-.35,2.3,.28,pi/2)
g.tube((0,-.2,0),(3.05,-.2,.7),.022,paint,n=4)
g.tube((0,.2,0),(3.05,.2,.7),.022,paint,n=4)
g.add([(0,-.19,0),(0,.19,0),(3.05,.19,.7),(3.05,-.19,.7),(0,-.19,-.03),(0,.19,-.03),(3.05,.19,.67),(3.05,-.19,.67)],
      [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5)],'a98c66')
for s in (-1,1):
    for k in range(6):
        g.tube((.61*k,.2*s,.14*k),(.61*k,.2*s,.14*k+.2),.01,paint,n=3)
    g.tube((0,.2*s,.2),(3.05,.2*s,.9),.012,paint,n=4)
person(g,.7,.02,.16,pi,'walk')
person(g,1.8,-.05,.413,pi,'walk')
for x,y,t in ((1.1,1.8,1.),(1.35,1.95,4.),(.1,1.7,-1.6)):
    person(f,x,y,.275,t)
water_life.draw('Hotelová loď',0,0,0)
tricolour('Vlajka hotelovej lode',*move(-19.7,-59.15,pi-.11,-6.32,0),1.98,.62,[paint,blue,red],pi-.11+pi)
rod(xyz(*move(-19.7,-59.15,pi-.11,-6.3,0),.5),xyz(*move(-19.7,-59.15,pi-.11,-6.3,0),2.02),.018,iron,n=5)

water_life=city_parts()
a=pi-.21
f=Kút(water_life,-8.7,-32.4,0,a)
catamaran(f)
wake(f,5.8,2.1,9.4,1.25)
a=-.33
f=Kút(water_life,13.2,-42.4,0,a)
tug(f)
wake(f,3.,1.1,4.6,.8)
a=.42
f=Kút(water_life,-15.4,-44.8,0,a)
yacht(f)
wake(f,2.5,.7,2.4,.6)
kayak(water_life,-2.1,-51.6,2.5,'e4572e',top='f2e6cf')
kayak(water_life,-.4,-50.2,2.36,'f0b23c',top='2f6d86')
f=Kút(water_life,9.2,-51.6,0,pi-.24)
scull(f,2.5,.13,'f3ead6',2,top='24466c')
wake(f,2.5,.2,1.7,.5)
paddle_board(water_life,-9.9,-58.3,.5,'39a0a6')
paddle_board(water_life,-7.9,-56.9,2.6,'f2efe4')
for x,d,t,k in ((.1,-60.9,.4,1.05),(.9,-60.,.9,1.1),(1.6,-61.3,2.6,1.),(1.9,-59.3,.1,1.05),(-11.2,-59.6,.3,1.),(-10.6,-60.4,1.4,1.05)):
    swan(water_life,x,d,t,k)
for x,d,t in ((-.7,-62.4,2.),(-.1,-62.7,.6),(.5,-62.2,1.1),(7.6,-60.3,2.8),(8.1,-60.1,2.5),(-6.9,-59.9,.4),(-6.4,-60.3,.9)):
    duck(water_life,x,d,t)
# An angler has dropped anchor in his flat wooden boat.
f=Kút(water_life,6.9,-57.4,0,.5)
hull(f,1.5,.46,[([(-.06,.84),(.1,1.),(.15,1.03)],'4c6b4d'),([(.145,.9),(.152,.89)],'b98d5c')],.34,.8,.1)
for x in (-.36,.08):
    f.block(x,0,.19,.12,.4,.02,'8a5a35')
angler(f,-.34,0,.11,.3,'chair')
f.tube((.66,0,.17),(1.15,.1,-.02),.007,'d8cbb0',n=3)
water_life.draw('Dunaj • malé lode',0,0,0)

group('27  •  Mestská pláž')
def deck_chair(f,u,v,w,a,m,who=None):
    g=Kút(f,u,v,w,a)
    for s in (-1,1):
        g.tube((.17,.078*s,.0),(-.13,.078*s,.235),.009,'c79a63',n=3)
        g.tube((-.1,.078*s,.0),(.1,.078*s,.12),.009,'c79a63',n=3)
    prev=None
    for x,z in ((.16,.075),(.05,.052),(-.05,.085),(-.125,.232)):
        if prev:
            g.face([(prev[0],-.07,prev[1]),(x,-.07,z),(x,.07,z),(prev[0],.07,prev[1])][::-1],m)
        prev=x,z
    if who:
        person(g,-.02,0,.055,0,who)


def palm(f,u,v,w,h):
    """A palm in a tub."""
    f.vertical(u,v,w,w+.17,.11,'b5643c',.14,n=9)
    f.tube((u,v,w+.16),(u+.05*h,v,w+h),.03,'9b7a55',.022,n=6)
    span_=TreeSpan(u,v,w,crowns)
    top=xyz(u+.05*h,v,w+h)
    for k in range(11):
        a=2.4*k
        out,side=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        p,rise=top,.16+.1*(k%3)
        for i in range(5):
            q=p+out*.105+up*(rise-.085*i)*.75
            for s in (-1,1):
                crowns.face([p,p.lerp(q,.5)+side*s*.055-up*.02,q],willow_tint[1+(k+i)%3])
            p=q
    span_.finish()


f=city_parts()


def on_sand(x,y,a=0.):
    return *path(x,y),sand_at(x,y),slope(x)+a


# The bar: a counter under a roof of reeds, bulbs, stools and a shelf.
g=Kút(f,*on_sand(-11.35,5.35,.12))
g.block(0,0,.02,2.5,1.5,.05,teak)
for x in (-1.08,1.08):
    for y in (-.56,.56):
        g.vertical(x,y,.04,.92,.028,'8a5a35',n=5)
for s in (-1,1):                                        # both pitches of the reed roof
    p=[(-1.34,s*.84,.84),(1.34,s*.84,.84),(1.2,0,1.32),(-1.2,0,1.32)]
    q=[(x,y,z-.07) for x,y,z in p]
    g.face(p[::-s],'cda968')
    g.face(q[::s],'8a6a3c')
    for i,j in ((0,1),(1,2),(3,0)):
        g.face([q[i],q[j],p[j],p[i]][::-s],'b08c4e')
g.block(0,-.4,.21,1.95,.16,.34,'3f8f93')
g.block(0,-.43,.395,2.06,.26,.03,'e8d3a4')
g.block(0,.46,.44,1.9,.06,.66,'8a5a35')
for k in range(13):
    g.vertical(-.83+.137*k,.4,.46+.22*(k%2),.59+.22*(k%2),.022,ludia.choice(['3f7a4f','c9662f','e6c86a','8fb7c4']),.012,n=5)
g.block(.06,.424,.71,1.6,.012,.05,'honey')
for k in range(5):
    x=-.8+.4*k
    g.vertical(x,-.7,.045,.2,.012,iron,n=4)
    g.vertical(x,-.7,.19,.21,.055,'d9612e',n=7)
    if k!=1:
        person(g,x,-.7,.12,pi/2,'chair')
for x in (-.3,.5):
    person(g,x,.05,.045,-pi/2,'stand',top='f4ead2')
for s in (-1,1):
    bulbs(g,(-1.34,s*.86,.8),(1.34,s*.86,.8),9,.03)
lamp('Pláž • bar',xyz(*g.at(0,-.15,.78)),2.1,.3,'ffc27a')
# Shade sails between white poles, with low tables and cushions below.
poles=[(1.9,-.75,1.),(2.1,1.05,.72),(4.3,.95,.95),(4.1,-.95,.7)]
for x,y,z in poles:
    g.vertical(x,y,-.02,z+.03,.022,paint,n=5)
for tri,m in (((0,1,2),'f4ead6'),((0,2,3),'ee7b57')):
    p=[Vector(poles[k]) for k in tri]
    mid=sum(p,Vector())/3-up*.05
    for i in range(3):
        q=p[(i+1)%3].lerp(p[i],.5)*.8+mid*.2
        g.face([p[i],q,mid],m)
        g.face([q,p[(i+1)%3],mid],m)
bulbs(g,(1.34,-.86,.82),(4.1,-.95,.72),9,.06)
for x,y in ((2.5,.2),(3.5,-.2),(3.2,.6)):
    g.block(x,y,.05,.3,.3,.09,'b98f5f')
    for t in (.4,2.3,4.):
        if ludia.random()<.8:
            person(g,x+.32*cos(t),y+.32*sin(t),0,t+pi,'sit')
shades=[('ef7d5a','fff1d8'),('f2c14e','fff6df'),('4f9ea3','f7efdc'),('f3ead4',None),('d9533f','fdeed6'),('86b8a0','fff6df')]
chairs=['f07f4f','f4e7c8','3f9aa3','f2c14e','e2574a','fff6e4']
for j,(y,x0,x1) in enumerate(((3.75,-7.6,-1.2),(5.35,-6.1,-3.9),(7.05,-9.6,-4.6),(8.5,-8.3,-4.9),(-1.5,-10.6,-3.6),(-3.3,-9.6,-2.6))):
    n=round((x1-x0)/1.32)
    for k in range(n+1):
        x=x0+(x1-x0)*k/n+ludia.uniform(-.12,.12)
        q=y+.22*sin(1.9*k+j)
        c,s=shades[(2*k+j)%6]
        px,py,pz,_=on_sand(x,q)
        if ludia.random()<.12:                           # one or the other is furled
            f.vertical(px,py,pz,pz+.66,.014,'e9e2d2',n=5)
            f.vertical(px,py,pz+.3,pz+.64,.05,c,.015,n=6)
        else:
            parasol(f,px,py,pz,ludia.uniform(.46,.54),.62,c,s)
        for i in (-.33,.3):
            if ludia.random()<.86:
                deck_chair(f,*on_sand(x+i,q+ludia.uniform(-.1,.1),pi/2+ludia.uniform(-.3,.4)),chairs[(3*k+j+(i>0))%6],ludia.choice(['chair','chair',None]))
for x,y,k in ((-1.9,-1.9,3),(-11.7,-2.1,2),(-9.7,8.9,2),(-3.4,8.6,3),(-6.6,-4.3,2),(-12.4,3.6,2)):
    px,py,pz,a=on_sand(x,y)
    blanket(f,px,py,pz+.012,a+ludia.uniform(-.4,.4),k,1)
# Volleyball on the right half of the sand.
g=Kút(f,*on_sand(-1.75,6.35,.05))
for x in (-1.25,1.25):
    g.vertical(x,0,-.05,.56,.022,'d8dde0',n=5)
for z in (.53,.42,.31):
    g.block(0,0,z,2.5,.012,.03 if z>.5 else .01,'fffaf0' if z>.5 else '4b5a66')
for k in range(1,16):
    if k%4:
        g.block(-1.25+.157*k,0,.415,.01,.01,.2,'4b5a66')
for y in (-1.25,1.25):
    g.block(0,y,.004,2.5,.03,.006,'3f7f96')
for x in (-1.25,1.25):
    g.block(x,0,.0035,.03,2.47,.005,'3f7f96')
for x,y,a,p in ((-.62,-.75,1.4,'stand'),(.6,-.95,1.8,'walk'),(-.4,.8,-1.7,'stand'),(.75,.7,-1.3,'walk')):
    person(g,x,y,0,a,p)
g.tube((-.56,-.62,.21),(-.56,-.55,.21),.036,'f5d24a',n=6)
# Boards for hire, palms in tubs, children with a castle of sand.
g=Kút(f,*on_sand(-13.2,2.95))
for k,m in enumerate(['e4572e','39a0a6','f2c14e','f4efe2']):
    lathe(g,.2*k-.25,.05*k,[(.0,.03),(.12,.062),(.5,.066),(.66,.045),(.72,.012)],m,7,stretch=.35)
g.block(.05,-.1,.18,.95,.03,.03,'8a5a35')
for x,y,h in ((-12.9,6.9,.95),(-9.75,3.4,.9),(-9.9,6.7,1.),(-.35,3.3,.85),(-3.35,3.25,.95),(-6.4,9.3,.9),(-11.9,-1.1,.9)):
    palm(f,*on_sand(x,y)[:3],h)
px,py,pz,_=on_sand(-4.4,-4.6)
for k in range(5):
    lathe(f,px+.13*cos(k*1.3),py+.11*sin(k*1.3),[(pz-.02,.07),(pz+.09,.05),(pz+.15,.005)],'d9b981',6)
child(f,px-.26,py,pz,.2,'sit')
child(f,px+.28,py+.05,pz,3.,'sit')
for x,y in ((-6.9,-.9),(-2.6,-3.9),(-8.6,-4.5),(-4.6,4.6),(-5.7,6.3),(-8.4,5.),(-2.9,9.),(-7.4,3.4)):
    px,py,pz,_=on_sand(x,y)
    person(f,px,py,pz,ludia.uniform(0,tau),ludia.choice(['stand','walk']))
f.draw('Mestská pláž',0,0,0)

# A groyne of pale stones shelters the beach. It points at the castle.
group('28  •  Ostroha')
g0,g1=Vector((2.5,-66.3,0)),Vector((-4.6,-55.9,0))
stones,kamen=city_parts(),Random(77)
along=(g1-g0).normalized()
across=Vector((-along.y,along.x,0))
reach=(g1-g0).length
for k in range(170):
    t=kamen.random()
    s=kamen.uniform(-1,1)
    w=.98-.2*t
    p=g0+along*(t*reach)+across*(s*w)
    r=kamen.uniform(.17,.31)
    high=.5-.1*t-.42*abs(s)**1.7+kamen.uniform(-.06,.05)
    lathe(stones,p.x,p.y,[(high-.42,r*.9),(high-.11,r),(high,r*.55)],
          kamen.choice(['ded4c0','cdc1aa','ebe3d2','bfb49f','d6c8ac','aaa08c']),6,kamen.uniform(0,3),stretch=kamen.uniform(.66,1.))
for k in range(26):                                         # flat slabs along the crown
    t=(k+.5)/26
    p=g0+along*(t*reach)+across*kamen.uniform(-.05,.05)
    Kút(stones,p.x,p.y,0,atan2(along.y,along.x)+kamen.uniform(-.08,.08)).block(0,0,.5-.1*t+.004*(k%3),.44,.5,.06,kamen.choice(['e4dac6','d3c7b0','ddd0b8']))
tip=g0+along*(reach-.15)
stones.vertical(tip.x,tip.y,.38,1.36,.026,paint,n=6)
for z in (.62,.98):
    stones.vertical(tip.x,tip.y,z,z+.17,.03,red,n=6)
stones.vertical(tip.x,tip.y,1.28,1.52,.1,red,n=9)
stones.block(tip.x,tip.y,1.545,.05,.05,.045,head)
for t,s,a,pose in ((.36,.2,2.7,'stand'),(.55,-.22,.3,'chair'),(.68,.24,3.3,'chair'),(.86,-.1,1.1,'stand')):
    p=g0+along*(t*reach)+across*s
    z=.535-.1*t
    if pose=='chair':
        q=Kút(stones,p.x,p.y,z,a)
        q.block(-.01,0,.082,.11,.12,.012,'3f6b57')
        q.block(-.066,0,.16,.012,.12,.08,'3f6b57')
        for i in (-.05,.04):
            q.tube((i,.05,.08),(i,-.05,0),.008,iron,n=3)
    angler(stones,p.x,p.y,z,a,pose)
    q=p+along*.24
    stones.vertical(q.x,q.y,z,z+.075,.035,ludia.choice(['e9e2cf','3f7f96','c8402f']),.045,n=7)
dog(stones,*(g0+along*(.46*reach)+across*.12)[:2],.49,1.2,'d8c3a0')
stones.draw('Ostroha • rybári',0,0,0)

group('29  •  Kaviareň a veslársky klub')
surface('Omietka • kaviareň','fff8ea',.86,texture=('e9dcc6',(2.2,2.5,3.1),.01))
surface('Bridlica • kaviareň','74838e',.55,.1,('54626d',(5.,6.5,7.),.02))
plaster,slate='Omietka • kaviareň','Bridlica • kaviareň'
f=city_parts()
xc,yc=9.5,5.6
g=Kút(f,*path(xc,yc),turf,slope(xc)-.06,1.13)
# White hall from the days of the first ferry, five tall windows to the park.
g.block(.6,0,.05,3.66,2.06,.14,stone)
g.block(.6,0,.68,3.5,1.9,1.16,plaster)
for x in (-1.11,2.31):
    for y in (-.93,.93):
        g.block(x,y,.68,.16,.12,1.14,'f6ead2')
g.block(.6,0,1.285,3.7,2.1,.07,'f6ead2')
rings(g,[[(.6+i*x,j*y,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for x,y,z in ((1.89,1.09,1.31),(1.86,1.06,1.35),(1.02,.05,1.93))],slate)
g.block(.6,0,1.935,2.1,.05,.03,'94a2ab')
for k in range(5):
    x=-.84+.72*k
    if k==2:
        g.block(x,-.957,.47,.4,.03,.74,'6b4a34')
        arch(g,x,-.976,.56,.3,.42,.12,'honey',8)
        g.block(x,-1.13,.075,.7,.34,.09,cream)
        g.block(x,-1.22,.03,.86,.52,.06,buff)
        g.block(x,-1.08,.9,.62,.3,.02,'c8573f')
        continue
    archivolt(g,x,-.975,.8,.17,.15,.045,.03,'f6ead2',9)
    for s in (-1,1):
        g.block(x+.1925*s,-.96,.55,.045,.03,.5,'f6ead2')
    arch(g,x,-.962,.3,.34,.65,.15,'honey' if k!=1 else window,9)
    g.block(x,-.985,.285,.46,.07,.035,'f6ead2')
    for s in (-1,1):
        g.block(x+.058*s,-.968,.56,.014,.012,.5,paint)
    g.block(x,-.968,.62,.34,.012,.014,paint)
for x in (-.35,1.55):                                    # dormers
    g.block(x,-.72,1.5,.36,.4,.3,plaster)
    arch(g,x,-.927,1.41,.18,.2,.07,window,7)
    rings(g,[[(x-.23,-.97,1.64),(x+.23,-.97,1.64),(x+.23,-.3,1.64),(x-.23,-.3,1.64)],
             [(x-.02,-.95,1.78),(x+.02,-.95,1.78),(x+.02,-.3,1.78),(x-.02,-.3,1.78)]],slate)
for x in (.1,1.2):
    g.block(x,.3,1.95,.2,.18,.36,'c98a63')
    g.block(x,.3,2.145,.25,.23,.035,stone)
# The glass veranda wraps round the corner that looks at the castle.
g.block(-1.95,.18,.11,1.58,2.3,.26,plaster)
g.block(-1.95,.18,.6,1.44,2.16,.72,'honey')
for k in range(8):
    y=-.94+.32*k
    g.block(-2.705,y,.61,.05,.05,.75,paint)
for k in range(6):
    x=-2.7+.3*k
    g.block(x,-.935,.61,.05,.05,.75,paint)
for z in (.5,.955):
    g.block(-2.705,.18,z,.035,2.24,.03,paint)
    g.block(-1.95,-.938,z,1.52,.035,.03,paint)
g.block(-1.93,.18,1.015,1.74,2.5,.06,'f6ead2')
rings(g,[[(-1.93+i*x,.18+j*y,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for x,y,z in ((.84,1.22,1.045),(.5,.86,1.16))],'9fb0b4')
lamp('Kaviareň • veranda',xyz(*g.at(-3.3,-.3,.9)),2.1,.34,'ffc98a')
# Terrace under cream parasols, box in white troughs, bulbs between the posts.
g.block(-4.2,-.05,.02,2.86,2.7,.1,'d9cbb2')
for x,y,n in ((-5.05,-.75,3),(-4.05,-.85,2),(-3.25,-.72,3),(-5.,.45,2),(-4.02,.5,4),(-3.25,.72,2)):
    table(g,x,y,.07,n,a=ludia.uniform(0,1.5))
    parasol(g,x,y,.07,.46,.62,'fff3da','f3dfbd' if n%2 else None)
for x in (-5.42,-4.58,-3.74):
    g.block(x,-1.33,.1,.7,.17,.18,paint)
    for k in range(13):
        q=Vector((*g.at(x-.31+.052*k,-1.33+ludia.uniform(-.04,.04),.0)[:2],0))
        lathe(f,q.x,q.y,[(turf+.19,.055),(turf+.28+ludia.uniform(-.02,.03),.075),(turf+.35,.02)],ludia.choice(['5f8a3e','6f9b48','4f7a38']),5,ludia.uniform(0,2))
posts=[(-5.58,-1.36),(-5.58,1.24),(-4.2,1.27)]
for x,y in posts:
    g.vertical(x,y,.05,1.0,.018,'3a3f44',n=5)
bulbs(g,(-5.58,-1.36,.98),(-2.72,-1.02,1.02),11,.05)
bulbs(g,(-5.58,1.24,.98),(-5.58,-1.36,.98),9,.05)
bulbs(g,(-4.2,1.27,.98),(-2.72,1.2,1.02),7,.04)
for x,y,t in ((-3.6,-1.75,1.),(-3.35,-1.85,3.6),(-.6,-1.6,2.),(.7,-1.72,1.5)):
    person(g,x,y,0,t)
f.draw('Kaviareň nad Dunajom',0,0,0)

# Rowing club: a red timber boat house, a crew with an eight, the pontoon.
f=city_parts()
xb,yb=18.55,6.3
g=Kút(f,*path(xb,yb),turf,slope(xb)-.16)
g.block(0,0,.04,3.3,2.1,.1,stone)
g.block(0,0,.6,3.16,1.96,1.06,'b04a33')
for x in (-1.6,1.6):
    for y in (-1.,1.):
        g.block(x,y,.6,.08,.08,1.06,paint)
for s in (-1,1):                                         # gables and roof with the ridge along the bank
    g.add([(1.58*s,-.98,1.12),(1.58*s,.98,1.12),(1.58*s,0,1.58)],[(0,1,2) if s>0 else (0,2,1)],'a8442f')
    rings(g,[[(-1.74,s*1.1,1.07),(1.74,s*1.1,1.07),(1.74,s*1.1,1.12),(-1.74,s*1.1,1.12)][::s],
             [(-1.74,0,1.59),(1.74,0,1.59),(1.74,0,1.64),(-1.74,0,1.64)][::s]],'6b7880')
for x in (-.82,.78):                                     # open doors with the bows of the shells on their racks
    g.block(x,-.986,.47,1.06,.02,.74,'1d2126')
    g.block(x+(.8 if x>0 else -.77),-1.0,.47,.46,.03,.74,'f1e8d6')
    for i in range(3):
        for j in range(3):
            m=['f2c14e','f3efe4','d9432f','2f6d9a'][(i+2*j+round(x))%4]
            g.tube((x-.34+.34*i,-.98,.22+.22*j),(x-.34+.34*i,-1.3,.22+.22*j),.06,m,.012,n=7)
g.block(0,-.987,1.0,2.9,.02,.12,'f1e8d6')
club=Kút(f,*path(14.35,1.9),.986,slope(14.35)-.12)
scull(Kút(club,0,0,.352),3.7,.17,'f2c14e')
for k in range(8):
    person(club,-1.33+.38*k,.085*(-1)**k,0,0,'carry',.355,'24466c','f3efe4')
person(club,2.35,.1,0,2.6,'stand',.31,'d9432f','f3efe4')
# Pontoon with its gangway, oars laid out in a fan, a coach's launch.
xp,dp=14.7,-55.7
g=Kút(f,xp,dp,0,slope(15.)-.05)
for x in (-1.9,0,1.9):
    g.block(x,0,.02,.5,1.02,.22,'3f4a50')
g.block(0,0,.16,4.7,1.14,.07,'b08c62')
for k in range(8):
    x=-1.95+.13*k
    g.tube((x,-.42,.205),(x+.2,.42,.205),.009,'e8dcc0',n=3)
    g.block(x+.215,.47,.205,.06,.12,.014,'f2c14e')
for x,y,t,p in ((.35,.1,1.4,'stand'),(1.95,.15,2.6,'stand'),(-.35,-.2,.4,'walk')):
    person(g,x,y,.195,t,p)
scull(Kút(g,-.3,.78,0,.0),2.5,.13,'d9432f')
b0,b1=path(15.9,.12),g.at(1.3,-.5)
q=Kút(f,*b0,0,atan2(b1[1]-b0[1],b1[0]-b0[0]))
L=hypot(b1[0]-b0[0],b1[1]-b0[1])
q.add([(0,-.24,.98),(0,.24,.98),(L,.24,.23),(L,-.24,.23),(0,-.24,.94),(0,.24,.94),(L,.24,.19),(L,-.24,.19)],
      [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2)],'a98c66')
for s in (-1,1):
    q.tube((0,.24*s,1.17),(L,.24*s,.42),.012,paint,n=4)
    for k in range(7):
        q.tube((L*k/6,.24*s,.98-.75*k/6),(L*k/6,.24*s,1.17-.75*k/6),.01,paint,n=3)
g=Kút(f,xp+3.7,dp+.2,0,slope(17.)+.1)
hull(g,1.7,.6,[([(-.08,.86),(.06,.97)],'2a2f38'),([(.05,.98),(.22,1.02)],paint),([(.21,.92),(.216,.9)],'b9a27c')],.42,.86,.12)
g.block(.1,0,.3,.1,.36,.16,'cfe0e4')
g.block(-.78,0,.28,.16,.18,.22,'2b2d33')
person(g,-.2,0,.2,0,'chair',top='d9612e')
f.draw('Veslársky klub',0,0,0)

group('30  •  Pódium, ihrisko a zverokruh')
f=city_parts()
sx,sd=-15.2,-83.6
g=Kút(f,sx,sd,turf,-.86)                                 # the open side looks at the audience, along u
g.block(0,0,.13,1.9,3.1,.26,'8a5f3c')
g.block(.97,0,.13,.03,3.14,.24,'f4ead6')
g.block(0,0,.268,1.84,3.02,.02,'b98f5f')
shell=Kút(g,0,0,.27,pi/2)                                # its axes: u across, v to the back
for k in range(6):
    r=1.46-.14*k
    archivolt(shell,0,-.72+.24*k,0,r-.12,(r-.12)*.94,.16,.25,'f6eedd' if k%2==0 else 'e4d3b2',14)
lathe_back=[(cos(i*pi/14)*.72,sin(i*pi/14)*.68) for i in range(15)]
shell.add([(x,.62,z) for x,z in lathe_back],[tuple(range(15))],'d9b98a')
for i in range(15):
    t=i*pi/14
    lathe(shell,1.41*cos(t),-.745,[(1.33*sin(t)-.03,.012),(1.33*sin(t),.034),(1.33*sin(t)+.03,.012)],head,5)
for k,(x,y,kind) in enumerate([(.1,-.75,0),(.1,-.25,1),(.1,.25,0),(.1,.75,2),(-.35,-.6,1),(-.35,-.1,3),(-.35,.4,3),(-.72,-.3,4),(-.72,.25,2)]):
    p=Kút(g,x+.25,y,.28)
    person(p,0,0,0,ludia.uniform(-.2,.2),'stand',.35,'243a5c','2b2f38')
    if kind==0:                                          # trumpet
        p.tube((.07,0,.3),(.24,0,.31),.012,gold,n=4)
        p.tube((.22,0,.31),(.29,0,.312),.014,gold,.045,n=7)
    elif kind==1:                                        # trombone
        p.tube((.06,.02,.3),(.36,.02,.26),.011,gold,n=4)
        p.tube((.12,-.04,.31),(.26,-.04,.29),.012,gold,.055,n=7)
    elif kind==2:                                        # horn
        archivolt(p,.12,-.02,.22,.05,.05,.022,.03,gold,9,0,tau)
        p.tube((.1,-.06,.2),(.02,-.12,.18),.02,gold,.06,n=7)
    elif kind==3:                                        # tuba
        p.tube((.12,.02,.12),(.1,.05,.36),.05,gold,.06,n=7)
        p.tube((.1,.05,.36),(.13,.06,.5),.05,gold,.12,n=9)
    else:                                                # drum
        p.tube((.16,-.06,.2),(.16,.06,.2),.13,'f2e8d2',n=11)
        p.tube((.16,-.066,.2),(.16,-.075,.2),.11,'c94a34',n=11)
person(g,.78,0,.28,pi,'stand',.36,'20252d','20252d')
for i in range(5):
    x=1.85+.52*i
    g.block(x,0,.1,.13,2.5+.12*i,.02,'9a6b46')
    for y in (-1.05,0,1.05):
        g.block(x,y,.045,.1,.05,.09,'5d4433')
    for y in range(7):
        if ludia.random()<.8:
            person(g,x,-1.02+.34*y+ludia.uniform(-.04,.04),.022,pi+ludia.uniform(-.25,.25),'chair')
for s in (-1,1):
    g.vertical(4.3,s*1.75,0,1.32,.024,'5d4433',n=5)
    bulbs(g,(.72,s*1.2,1.1),(4.3,s*1.75,1.3),15,.09)
    bulbs(g,(.72,s*.5,1.55),(4.3,s*1.75,1.3),15,.11)
lamp('Pódium',xyz(*g.at(1.15,0,1.45)),3.2,.42,'ffcf95',xyz(*g.at(-.3,0,.4)))
for x,y,t in ((3.2,-1.9,2.6),(3.5,-2.,2.9),(4.7,.3,3.),(4.65,.62,3.3),(2.2,1.75,3.7)):
    person(g,x,y,0,t)
f.draw('Pódium pri Dunaji',0,0,0)

f=city_parts()
px,pd=13.7,-80.1
lathe(f,px,pd,[(turf-.05,3.2),(turf+.012,3.18)],'dcae72',30,stretch=.62)
f.draw('Ground cover • ihrisko',0,0,0)
f=city_parts()
g=Kút(f,px,pd,turf+.012,.12)
t=Kút(g,-1.55,.35,0,.35)                                 # tower with a slide
for x in (-.27,.27):
    for y in (-.27,.27):
        t.vertical(x,y,0,.98,.028,'3f7f96',n=5)
t.block(0,0,.5,.64,.64,.04,'e9b44c')
rings(t,[[(-.42,-.42,.95),(.42,-.42,.95),(.42,.42,.95),(-.42,.42,.95)],[(-.03,-.03,1.36),(.03,-.03,1.36),(.03,.03,1.36),(-.03,.03,1.36)]],'d9432f')
for z in (.62,.74):
    t.block(0,.27,z,.56,.02,.025,'d9432f')
    t.block(-.27,0,z,.02,.56,.025,'d9432f')
for y,w,z in ((0,.26,0),(-.14,.03,.05),(.14,.03,.05)):
    t.add([(.3,y-w/2,.52+z),(.3,y+w/2,.52+z),(1.25,y+w/2,.09+z),(1.25,y-w/2,.09+z),(.3,y-w/2,.48),(.3,y+w/2,.48),(1.25,y+w/2,.05),(1.25,y-w/2,.05)],
          [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(2,3,7,6)],'f2c14e')
child(t,0,0,.52,0,'stand')
child(t,.75,0,.34,0,'sit')
s=Kút(g,1.0,1.,0,-.12)                                   # swings
for x in (-.95,.95):
    for y in (-.28,.28):
        s.tube((x,y,0),(x,0,.94),.026,'d9612e',n=5)
s.tube((-1.05,0,.94),(1.05,0,.94),.026,'d9612e',n=5)
for k,(x,y) in enumerate(((-.55,.1),(0,-.14),(.55,0))):
    for i in (-.08,.08):
        s.tube((x+i,0,.94),(x+i,y,.25),.007,iron,n=3)
    s.block(x,y,.245,.2,.09,.018,'2b2d33')
    if k<2:
        child(s,x,y,.18,-pi/2,'chair')
c=Kút(g,.15,-.95)                                        # climbing net
c.vertical(0,0,0,1.18,.026,'3f7f96',n=6)
rim=[(.78*cos(k*tau/6),.78*sin(k*tau/6)) for k in range(6)]
for k,(x,y) in enumerate(rim):
    c.tube((x,y,0),(0,0,1.12),.009,'c8402f',n=3)
    for h in (.28,.52,.76):
        i,j=rim[(k+1)%6]
        e=1-h/1.12
        c.tube((x*e,y*e,h),(i*e,j*e,h),.007,'c8402f',n=3)
child(c,.42,-.2,.32,2.6,'stand')
child(c,-.35,.12,.42,-.3,'stand')
o=Kút(g,2.05,-.55,0,.4)                                  # sandpit
for k in range(6):
    t0,t1=k*tau/6,(k+1)*tau/6
    p,q=(.62*cos(t0),.62*sin(t0)),(.62*cos(t1),.62*sin(t1))
    span(o,p,q,0,.07,.1,'8a5a35')
lathe(o,0,0,[(-.02,.6),(.05,.58)],'f0dcae',6)
child(o,.15,.1,.05,2.,'sit')
child(o,-.2,-.12,.05,.3,'sit')
e=Kút(g,-.35,1.25,0,.5)                                  # seesaw
e.tube((0,-.1,.0),(0,-.1,.16),.03,'3f7f96',n=5)
e.tube((-.7,-.1,.07),(.7,-.1,.27),.026,'e9b44c',n=4)
child(e,-.6,-.1,.05,0,'chair')
child(e,.6,-.1,.21,pi,'chair')
for x,y,a in ((-2.2,-1.35,1.2),(1.35,-1.62,1.7),(2.75,.62,2.8)):
    bench(g,x,y,0,a,2)
for x,y,t in ((-.8,-.4,.3),(1.6,.35,2.),(-1.1,-1.1,1.)):
    person(g,x,y,0,t)
f.draw('Detské ihrisko',0,0,0)

# A round walk with the twelve signs of the zodiac on low plinths, their
# heads turned outwards, round a bed of flowers.
zx,zd=6.,-99.6
f=city_parts()
lathe(f,zx,zd,[(turf-.05,3.86),(turf+.034,3.85)],road,40)
lathe(f,zx,zd,[(turf+.02,3.02),(turf+.043,3.01)],'Kosba',40)
lathe(f,zx,zd,[(turf+.03,1.24),(turf+.056,1.22)],'7d5a3c',28)
f.draw('Ground cover • kruh',0,0,0)
f=city_parts()
lathe(f,zx,zd,[(turf+.04,.3),(turf+.3,.27),(turf+.33,.36),(turf+.4,.36)],'Morava',12)       # sundial in the middle
f.tube((zx,zd-.02,turf+.4),(zx+.05,zd+.2,turf+.62),.016,gold,.006,n=5)
petals=[('e8503f','f3a53b'),('f6e7c2','f2c14e'),('c95a8c','f0b6c4'),('7d5fa8','c7b3e0')]
for k in range(190):
    r,a=1.16*sqrt(ludia.uniform(.12,1)),ludia.uniform(0,tau)
    x,y=zx+r*cos(a),zd+r*sin(a)
    m=petals[int(4*((a/tau*3+r*.4)%1))]
    z=turf+.05+ludia.uniform(.08,.17)
    lathe(f,x,y,[(turf+.05,.045),(z-.03,.055)],'56803a',4,ludia.uniform(0,2),caps=False)
    lathe(f,x,y,[(z-.03,.045),(z+.012,.05),(z+.035,.018)],m[k%2],5,ludia.uniform(0,2))


def tubes(g,rows,m):
    for p,q,r,tip in rows:
        for s in ((-1,1) if p[1] or q[1] else (1,)):
            g.tube((p[0],s*p[1],p[2]),(q[0],s*q[1],q[2]),r,m,tip,n=6)


BEAST=[((-.13,0,.13),(.12,0,.15),.075,.08),((-.11,.045,.12),(-.11,.05,0),.028,.022),((.1,.045,.12),(.11,.05,0),.028,.022)]
BODY=[((0,0,0),(0,0,.24),.075,.055),((0,0,.23),(0,0,.33),.06,.035),((0,0,.34),(0,0,.42),.045,.04)]
SIGNS=[
    BEAST+[((.12,0,.19),(.23,0,.25),.05,.035),((.17,.03,.28),(.13,.1,.2),.026,.016)],                             # ram
    BEAST+[((.1,0,.17),(.25,0,.19),.07,.045),((.2,.04,.25),(.24,.1,.33),.018,.006)],                             # bull
    [((0,.075,0),(0,.075,.2),.05,.045),((0,.075,.2),(0,.07,.27),.045,.03),((0,.07,.28),(0,.07,.35),.04,.034)],   # twins
    [((-.02,0,.06),(.02,0,.15),.13,.07),((.06,.08,.08),(.17,.13,.12),.03,.045),((.17,.13,.12),(.24,.07,.13),.035,.012)],  # crab
    [((-.08,0,.05),(.05,0,.24),.08,.08),((.08,.05,.18),(.1,.05,0),.028,.024),((.05,0,.22),(.09,0,.32),.095,.1),((.09,0,.3),(.17,0,.29),.05,.035)],  # lion
    BODY+[((0,.05,.3),(.09,.05,.2),.02,.016),((.1,0,.17),(.1,0,.34),.01,.022)],                                  # maiden with an ear of corn
    [((0,0,0),(0,0,.4),.03,.02),((0,0,.37),(0,.17,.36),.014,.014),((0,.17,.36),(0,.17,.17),.006,.006),((0,.17,.14),(0,.17,.17),.03,.07)],       # scales
    [((-.12,0,.06),(.1,0,.07),.05,.07),((.1,.04,.07),(.2,.09,.09),.025,.04),((-.12,0,.07),(-.2,0,.2),.035,.03),((-.2,0,.2),(-.14,0,.33),.03,.025),((-.14,0,.33),(-.04,0,.34),.025,.006)],  # scorpion
    BODY+[((0,.05,.3),(.12,.03,.3),.018,.015),((.13,0,.12),(.17,0,.3),.012,.012),((.17,0,.3),(.13,0,.46),.012,.008)],      # archer
    BEAST+[((.12,0,.19),(.2,0,.27),.045,.035),((.18,.02,.3),(.08,.05,.4),.02,.006),((-.13,0,.14),(-.22,0,.26),.05,.02)],  # sea goat
    BODY+[((0,.05,.31),(.11,.02,.29),.018,.015),((.12,0,.24),(.12,0,.36),.05,.028),((.13,0,.24),(.15,0,.02),.022,.035)],   # water bearer
    [((-.1,.05,.05),(.02,.07,.16),.03,.055),((.02,.07,.16),(.06,.05,.3),.055,.02),((.06,.05,.3),(.06,.1,.37),.012,.03)]]   # fishes
for k,rows in enumerate(SIGNS):
    a=k*tau/12+.13
    g=Kút(f,zx+2.5*cos(a),zd+2.5*sin(a),turf+.04,a)
    g.block(0,0,.03,.44,.44,.06,'Morava')
    g.block(0,0,.15,.33,.33,.2,'Mramor')
    g.block(0,0,.265,.4,.4,.04,'Mramor')
    tubes(Kút(g,0,0,.28,0,1.32),rows,'d8c49c')
for a,n in ((.62,2),(2.2,1),(3.75,2),(5.3,2)):
    bench(f,zx+4.25*cos(a),zd+4.25*sin(a),turf,a+pi,n)
for a,r,t in ((.2,3.4,2.),(1.5,3.35,4.),(1.56,3.5,4.4),(4.4,3.4,1.4),(4.47,3.5,1.8),(3.1,3.45,.3)):
    person(f,zx+r*cos(a),zd+r*sin(a),turf+.034,t,'walk')
child(f,zx+3.42*cos(4.6),zd+3.42*sin(4.6),turf+.034,1.2)
child(f,zx+1.9*cos(5.),zd+1.9*sin(5.),turf+.043,1.8)
for a in (.36,2.45,4.55):
    park_lamp(zx+4.2*cos(a),zd+4.2*sin(a),turf,1.3)
lamp('Zverokruh',xyz(zx+.2,zd-.4,turf+1.25),1.7,.4,'ffd29a')
f.draw('Zverokruh',0,0,0)

group('31  •  Lúka')
# Long grass with drifts of flowers and daisies in the short grass.
b=city_parts()
flecks=Random(911)
MEADOWS=[(11.6,-104.4,2.6,1.7,.3),(-12.4,-93.2,2.6,1.6,.3),(5.4,-79.4,3.1,1.5,.2),(-13.2,-115.6,3.,2.2,.5),(.4,-88.2,2.3,1.1,-.2),
         (7.6,-121.2,4.6,1.9,.16),(-6.6,-122.1,3.7,1.7,-.14)]


def blob(k,x,d,a0,b0,turn):
    ring=[]
    for i in range(34):
        t=i*tau/34
        r=1+.13*sin(3*t+k)+.09*sin(5*t+2.1*k)
        ring.append(move(x,d,turn,a0*r*cos(t),b0*r*sin(t)))
    return ring


for k,(x,d,a0,b0,turn) in enumerate(MEADOWS):
    b.face([(*p,turf+.0062+.0009*k) for p in blob(k,x,d,a0,b0,turn)],'Lúka • vysoká')
    row=TreeSpan(x,d,turf,crowns)
    for i in range(round(44*a0*b0)):
        r,t=sqrt(flecks.random())*1.02,flecks.uniform(0,tau)
        u,v=a0*r*cos(t),b0*r*sin(t)
        p=xyz(*move(x,d,turn,u,v),turf)
        drift=sin(1.5*u+k)+sin(2.1*v+.8*u+2*k)
        plant(p,flecks.uniform(.12,.22),[15,17,18,20,16,17][int((drift+2)*1.45+k)%6])
    row.finish()
for i in range(900):                                     # daisies
    x,d=flecks.uniform(-17,17),flecks.uniform(-122,-74)
    if sin(.61*x+.3*d)+sin(.37*d-.8*x)<.55 or hypot(x-gazebo[0],d-gazebo[1])<5 or hypot(x-zx,d-zd)<4:
        continue
    s=flecks.uniform(.018,.034)
    b.face([(x-s,d,turf+.004),(x,d-s,turf+.004),(x+s,d,turf+.004),(x,d+s,turf+.004)],['fff8e4','f6dc7c'][i%5==0])
b.draw('Ground cover • lúka',0,0,0)
# Borders in flower lead from the lower edge of the picture to the pinnacle.
for k,u0,u1 in ((6,6.4,29.),(7,6.6,12.4),(5,6.4,15.5)):
    for side in (-1,1):
        u=u0
        while u<u1:
            row=TreeSpan(*(i+j for i,j in zip(gazebo,trail(k,u,side*.86))),turf,crowns)
            for i in range(20):
                x,d=trail(k,u+wood.uniform(0,1.15),side*wood.uniform(.6,1.05))
                bloom=[15,16,20,17,18,19][int(u*.62+k+(side>0))%6] if wood.random()<.78 else 17
                plant(xyz(x+gazebo[0],d+gazebo[1],turf),wood.uniform(.13,.25),bloom)
            row.finish()
            u+=1.15 if k==6 else 1.5

# A kiosk with tables under parasols beside the main path.
kx,kd=5.9,-111.4
f=city_parts()
lathe(f,kx-.7,kd,[(turf-.05,3.),(turf+.03,2.99)],'e0cfa6',36,stretch=.84)
f.draw('Ground cover • dvor',0,0,0)
f=city_parts()
g=Kút(f,kx+1.05,kd+.5,turf+.03,.2)
lathe(g,0,0,[(0,.72),(.07,.7)],stone,8,pi/8)
lathe(g,0,0,[(.06,.62),(.98,.62)],'2f7d7a',8,pi/8)
lathe(g,0,0,[(.97,.68),(1.02,.68)],'f4ead6',8,pi/8)
for k in range(8):
    a=k*pi/4
    h=Kút(g,0,0,0,a)
    h.block(.578,0,.63,.02,.36,.42,'honey' if k!=2 else '24605e')
    h.block(.63,0,.41,.13,.42,.025,'f4ead6')
    for i in range(4):
        y=-.21+.14*i
        m='d9533f' if i%2 else 'fff4de'
        p,q=[(1.28*(y+e),.93) for e in (-.07,.07)]       # the slats widen towards the edge
        h.face([(.56,y-.07,.9),(p[1],p[0],.74),(q[1],q[0],.74),(.56,y+.07,.9)],m)
        h.face([(p[1],p[0],.74),(p[1],p[0],.68),(q[1],q[0],.68),(q[1],q[0],.74)],m)
lathe(g,0,0,[(1.015,.74),(1.05,.72),(1.42,.16),(1.52,.13)],patina,8,pi/8)
finial(g,0,0,1.5,.9)
for x,y,n,c in ((-1.65,-.9,4,0),(-2.75,-.15,3,1),(-1.55,.75,3,1),(-.35,-1.75,4,1),(-2.75,-1.6,2,0),(.95,-1.45,3,0)):
    table(g,x,y,0,n,a=ludia.uniform(0,1.5))
    parasol(g,x,y,0,.56,.74,*(('e9674a','fff1dc') if c else ('fff1dc','f0c766')))
for x,y,t in ((.35,-.98,1.5),(.1,-1.25,1.4),(-.85,.12,.1),(-1.15,.25,-.2)):
    person(g,x,y,0,t)
stems=[(-3.55,-1.95),(-3.5,.95),(-.6,1.75)]
for x,y in stems:
    g.vertical(x,y,-.03,1.42,.024,'5d4433',n=5)
bulbs(g,(-3.55,-1.95,1.4),(0,-.3,1.5),14,.12)
bulbs(g,(-3.5,.95,1.4),(0,.1,1.5),14,.12)
bulbs(g,(-.6,1.75,1.4),(0,.1,1.5),8,.06)
bulbs(g,(-3.5,.95,1.4),(-3.55,-1.95,1.4),11,.1)
lamp('Stánok',xyz(*g.at(-1.7,-.3,1.25)),2.6,.4,'ffcb8c')
for k in range(3):
    lathe(g,-3.3+.02*k,-.95+.62*k,[(0,.13),(.17,.16)],'b5643c',8)
    p=Vector(g.at(-3.3+.02*k,-.95+.62*k,.16))
    for i in range(9):
        plant(xyz(p.x+wood.uniform(-.1,.1),p.y+wood.uniform(-.1,.1),p.z),.2,(15,20,19)[k])
f.draw('Stánok v sade',0,0,0)

# Families on rugs, readers, a kite waiting for wind, dogs, bicycles.
f=city_parts()
for x,d,a,n,kids in ((-4.35,-111.6,.5,3,1),(-7.55,-107.2,-.3,2,0),(-3.3,-117.3,.2,2,1),(-6.3,-118.6,.1,3,0),(-10.8,-112.4,.1,4,1),(3.4,-116.8,.3,4,1),(10.2,-116.4,-.3,3,1),
                     (12.6,-111.2,-.4,3,0),(-1.6,-84.6,.4,3,1),(2.9,-84.4,-.5,2,0),(-10.4,-85.6,.3,2,1),(4.6,-88.8,.2,3,2),(1.7,-78.6,.4,2,0),(-.6,-77.4,-.2,3,1),
                     (9.2,-86.,.6,2,0),(-13.4,-79.4,-.2,3,0),(-5.6,-91.9,.8,2,0),(1.6,-92.6,-.2,2,1),(-16.6,-90.6,.3,3,1),(9.3,-91.6,.1,2,0),(-19.4,-88.6,.2,2,1),(8.6,-76.6,.2,2,1),(2.3,-103.9,.3,2,0)):
    blanket(f,x,d,turf,a,n,kids,1.16 if d<-103 else 1.)
g=Kút(f,-6.15,-114.4,turf,.6,1.7)
for s in (-1,1):
    for x,m in ((-.48,'e4572e'),(.3,'f2c14e')):
        g.add([(0,0,.03),(x,0,.012),(0,.34*s,.012)],[(0,1,2) if (x<0)!=(s>0) else (0,2,1)],m)
last=(-.48,0,.02)
for k in range(1,9):
    now=(-.48-.13*k,.07*sin(1.4*k),.012)
    g.tube(last,now,.008,'f4ead6',n=3)
    if k%2==0:
        g.block(*now,.03,.1,.012,['3f7f96','e4572e'][k//2%2])
    last=now
g=Kút(f,-6.15,-114.4,turf,.6)
child(g,.95,.2,0,2.8,'sit')
person(g,.8,-.75,0,1.9,'sit')
for x,d,a,m,k in ((-8.75,-109.4,2.2,'8a5a34',.19),(-2.05,-104.7,-1.2,'2f2a28',.19),(9.4,-107.6,.6,'e3d2b4',.18),(-3.4,-87.4,.4,'b98a52',.18),(3.3,-74.,-.3,'6d4a31',.18),(-1.6,-119.3,2.6,'d8c3a0',.2)):
    dog(f,x,d,turf,a,m,k)
person(f,-2.35,-104.4,turf+.04,-1.,'walk')
for x,d,a in ((.15,-110.1,1.5),(.35,-110.35,1.5),(-.35,-115.2,1.75),(-6.9,-102.9,.55),(-1.9,-109.4,1.35),(-.75,-119.6,1.5),(-.45,-119.8,1.5),(-2.75,-106.6,-1.7)):
    person(f,x-.3,d,turf+.04,a+(pi if x<0 else 0),'walk')
for x,d,a,n in ((.55,-106.6,2.9,2),(-3.55,-113.6,.1,1),(-10.55,-97.4,1.5,2),(-10.2,-93.6,-1.4,2),(1.6,-95.9,1.5,1)):
    bench(f,x,d,turf,a,n)
for x,y,a,m in ((-19.5,2.38,0,'3f7f96'),(-15.9,2.3,pi,'c8402f'),(-10.4,2.42,0,'f2c14e'),(-5.2,2.3,pi,'2b2d33'),(-4.35,2.38,pi,'3e7d68'),(2.3,2.4,0,'d9612e'),
                (5.9,2.32,pi,'456981'),(12.4,2.44,0,'9c1323'),(13.1,2.34,0,'e9e4da'),(19.6,2.36,pi,'3f7f96')):
    bicycle(f,*path(x,y),turf+.037,slope(x)+a,m)
for k,(x,y) in enumerate(((2.35,3.6),(2.6,3.62),(2.85,3.6),(3.1,3.61),(3.35,3.6),(3.6,3.62))):
    bicycle(f,*path(x,y),turf,slope(x)+1.25,['3f7f96','c8402f','2b2d33','e9b44c','3e7d68'][k%5],False)
for x,d,a,m in ((2.35,-107.4,.7,'9c1323'),(1.9,-113.2,1.1,'3f7f96'),(2.1,-113.5,1.2,'e9b44c'),(-9.5,-111.9,.3,'2b2d33')):
    bicycle(f,x,d,turf,a,m,False)
for x in (-18.9,-16.2,1.9,5.2,13.,15.4):
    bench(f,*path(x,3.35),turf,slope(x)+pi/2,ludia.choice([1,2,2]))
for x,d,a in ((12.2,-108.6,.5),(13.6,-107.7,.45)):        # table tennis in the shade
    g=Kút(f,x,d,turf,a)
    g.block(0,0,.15,.56,.32,.02,'2f6d86')
    g.block(0,0,.1625,.012,.31,.006,'fff8e8')
    g.block(0,0,.185,.012,.36,.04,'e9e4da')
    for u in (-.2,.2):
        g.block(u,0,.07,.04,.26,.14,'8f979c')
    for s in (-1,1):
        person(g,.5*s,.06*s,0,pi if s>0 else 0,'stand')
# An ice-cream cart where the walk from the pinnacle meets the sand.
g=Kút(f,-5.7,-81.4,turf,.1)
g.block(0,0,.2,.62,.34,.24,'f6ead2')
g.block(0,0,.335,.68,.4,.03,'e58a9a')
for x in (-.2,.2):
    g.tube((x,-.2,.09),(x,-.17,.09),.09,'2b2d33',n=9)
    g.tube((x,.17,.09),(x,.2,.09),.09,'2b2d33',n=9)
parasol(g,0,.02,.34,.56,.62,'e58a9a','fff3da')
person(g,-.1,.4,0,-pi/2,'stand',top='fff8ea')
for k,(x,y) in enumerate(((.1,-.42),(-.18,-.62),(-.5,-.75),(-.8,-.8))):
    (child if k==1 else person)(g,x,y,0,1.3,'stand')
for k,u,n in ((1,8.5,2),(1,15.,3),(1,22.,2),(7,8.4,2),(7,14.6,1),(7,19.8,3),(0,9.,2),(0,16.4,2),(2,8.,3),(2,14.2,2),(3,8.6,2),(5,9.,2),(5,17.,1),(4,9.6,2),(6,8.2,2),(6,16.8,1)):
    side=ludia.choice((-1,1))                            # walkers, who keep to the right
    a=k*pi/4+.202+(pi if side>0 else 0)
    for i in range(n):
        x,d=trail(k,u+.1*i,side*.2+.17*(i-(n-1)/2))
        (child if i==2 else person)(f,x+gazebo[0],d+gazebo[1],turf+.045,a+ludia.uniform(-.2,.2),'walk')
f.draw('Sad • návštevníci',0,0,0)
for u in (9.2,14.6,20.,25.4):                            # lamps on alternate sides of the main path
    k=round(u/5.4)%2*2-1
    x,d=trail(6,u,1.32*k)
    park_lamp(x+gazebo[0],d+gazebo[1],turf,1.4)

# Groups of different trees frame the lawn and leave its middle open.
group('32  •  Stromy')
for x,d,h in ((-18.7,-95.6,6.),(-16.9,-99.6,5.5),(-17.9,-104.6,6.5),(-15.9,-108.9,5.6),(18.2,-95.6,6.3),(16.7,-100.4,5.6),(15.6,-108.2,6.2)):
    poplar(x,d,h)
for x,d,h in ((13.4,-117.4,4.8),(14.9,-92.2,4.2),(21.8,-98.4,4.6),(20.6,-106.4,4.8),(19.8,-87.6,4.5),(-21.6,-83.6,4.5),(-14.4,-111.9,4.4)):
    tree(x,d,h,plane_tint,1.05,bark='c9bfa4',low=.34)
for x,d,h in ((20.1,-71.9,2.9),(-8.5,-115.4,4.),(17.4,-83.2,3.4),(-19.6,-92.4,3.3)):
    tree(x,d,h,chestnut_tint,1.,50,low=.24)
for x,d,h in ((-10.9,-100.4,3.3),(-12.3,-101.2,3.9),(-10.6,-103.,3.),(12.1,-96.2,3.3),(13.1,-98.,3.8)):
    birch(x,d,h)
for x,d,r,bloom in ((-11.4,-104.6,.62,None),(-14.6,-106.8,.7,19),(-16.4,-86.9,.6,None),(-17.6,-86.2,.7,17),(11.1,-98.2,.6,19),(14.6,-101.4,.75,None),(13.2,-90.6,.6,17),
                    (16.4,-90.2,.7,None),(-9.7,-90.4,.55,18),(-.4,-91.,.5,19),(21.8,-70.3,.6,None),(23.6,-93.,.8,17),(19.2,-103.4,.7,18),(3.2,-72.4,.5,17),(11.3,-119.,.7,16),(-11.2,-119.6,.65,20)):
    bush(x,d,r,bloom=bloom)
willow(*path(-14.9,-.75),3.2,.5,.1)
willow(*path(4.3,-.8),3.3,.45,-.05)
willow(*path(20.8,-.6),2.9,.5,-.1)
twigs.draw('Crown clusters • vetvy',0,0,0)
crowns.flush('Crown clusters • sad')

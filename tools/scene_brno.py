"""Brno • Petrov, Denis Gardens and the curve below the rock.

The twin steeples open out on either side of the presbytery, the taller
ridge of the nave rising behind them. The gardens descend towards the
tramway. The long view follows the railway round the foot of the hill.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

from civic import arch, archivolt, frieze, lathe, polygon, ribbed_roof, rings, saloon, strollers, tyre_offset
from city_districts import District, ridge
from city_plots import Plots, fit_plot
from hillside import aim_camera

distance,pitch,focus=248.313,9.187,4.832
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,365.539)
sc['orbit_target']=tuple(xyz(0,0,focus))
city=Random(1905)
real,pick,rand=city.uniform,city.choice,city.random


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def box_at(b,x,d,base,w,L,h,m):
    b.block(x,d,base+h/2,w,L,h,m)


def edge(b,p,q,width,z,h,m):
    x,d=p
    u,v=q
    a=atan2(v-d,u-x)
    x0=(x+u)*.5
    d0=(d+v)*.5
    span=hypot(u-x,v-d)
    rings(b,[[(*move(x0,d0,a,i*span,j*width),y) for i,j in
              [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]] for y in [z,z+h]],m)


group('11  •  Pískovec, měď a břidlice')
for name,hi,lo,rough,metal,glow in [
        ('Petrov','b48a61','6c4b38',.826,0,.0),
        ('Pískovec','d4b18a','a17453',.717,0,.013),
        ('Kamenný lem','efce9f','bc946b',.784,0,.015),
        ('Mramor','ffdfb1','cda171',.793,0,.029),
        ('Kámen','b8987b','885f42',.832,0,.013),
        ('Skála','bba685','6d5844',.927,0,.0),
        ('Záklenek','634c42','34292c',.825,0,.0),
        ('Břidlice','334948','102934',.439,.334,.005),
        ('Krytina','518778','385850',.428,.27,.011),
        ('Měď','85a797','507a68',.489,.372,.0),
        ('Šev','a3b79e','608d76',.463,.527,.003),
        ('Kování','433a3c','19232a',.378,.413,.007),
        ('Zlato','ffce39','b97019',.274,.683,.175),
        ('Odraz','4a6576','15172a',.371,.257,.0),
        ('Stín','253547','161523',.283,.388,.0),
        ('Růže','903922','5a323d',.281,.341,.31),
        ('Kůr','c38e5c','3a2b2a',.249,.373,.56),
        ('Varhany','eb9243','5e3a20',.268,.258,.71),
        ('Okno','ffe1a3','b65f1f',.262,.133,1.687),
        ('Baroko','fff0d5','ecddbd',.721,0,.031),
        ('Štít','ffe077','daad65',.81,0,.015),
        ('Maltová omítka','edd5ad','cea982',.847,0,.018),
        ('Tašky','d25b33','a23428',.784,0,.005),
        ('Hřeben','e5854c','c54821',.674,.039,.0),
        ('Cihla','ae4833','792a22',.811,0,.007)]:
    surface(name,hi,rough,metal,(lo,(4.287,4.821,5.891),.016),glow)

umber,sand,carve,light,tan,rock,recess='Petrov','Pískovec','Kamenný lem','Mramor','Kámen','Skála','Záklenek'
slate,teal,copper,trim,iron,gold='Břidlice','Krytina','Měď','Šev','Kování','Zlato'
blue,shade,rose,ochre,amber,opal='Odraz','Stín','Růže','Kůr','Varhany','Okno'
white,yellow,plaster,tile,ridgecap,brick='Baroko','Štít','Maltová omítka','Tašky','Hřeben','Cihla'
glass=[blue,blue,shade,shade,shade,ochre,rose,amber]
city_bond(city_material(umber),True)
city_bond(city_material(tile),course=.091)
city_bond(city_material(brick))

# Keep the old town, the curved street and the separate garden grid
# clear of one another, including the overhanging hips and cornices.
plots=Plots()
walks=Plots()
planting=[]


def plant(x,d,z,h,spread):
    planting.append((x,d,z,h,spread))


def building(district,x,d,z,w,L,h,floors,wall,roof,angle,**options):
    if walks.fits(x,d,w+.139,L+.139,angle) and plots.reserve(x,d,w+.139,L+.139,angle):
        district.house(x,d,z,w,L,h,floors,wall,roof,angle,**options)


# Components of the stone screens. All normals face down the local y
# axis, with glass behind the reveals and a separate tracery layer.
def spear(b,x,y,z,w,h,m):
    throat=h-.67*w
    path=[(-.5,0),(.5,0),(.5,throat/w)]
    for i in range(1,6):
        t=i/5
        path.append((.5-.5*t*t,throat/w+.67*t))
    path.extend((-u,v) for u,v in reversed(path[2:-1]))
    b.add([(x+u*w,y,z+v*w) for u,v in path],[tuple(range(len(path)))],m)


def archrib(b,x,y,z,w,h,stone=carve):
    throat=h-.67*w
    for s in [-1,1]:
        p=x+w*s*.5,y,z+throat
        b.block(p[0],y,z+throat*.5,.047,.063,throat,stone)
        for i in range(1,6):
            t=i*.2
            q=x+w*s*.5*(1-t*t),y,p[2]+.134*w
            b.tube(p,q,.035,stone,n=4)
            p=q


def lancet(b,x,y,z,w,h,n=2,*,m=None,fine=True):
    spear(b,x,y-.015,z,w,h,recess)
    archrib(b,x,y-.026,z,w,h)
    low=h-.676*w
    step=.843*w/n
    for j in range(n):
        x0=x+step*(j-(n-1)/2)
        spear(b,x0,y-.031,z+.068,step*.871,low-.039+step*.428,m or pick(glass))
        if j:
            b.block(x0-step*.499,y-.047,z+low*.5,.024,.045,low,sand)
    if fine:
        for t in [.348,.689]:
            b.block(x,y-.049,z+low*t,.853*w,.033,.019,umber)
        if n>1:
            puncture(b,x,y-.05,z+h-w*.325,w*.129,ochre if rand()<.47 else shade)
            for s in [-1,1]:
                b.tube((x+s*w*.322,y-.051,z+low),(x,y-.054,z+low+.188*w),
                       .017,carve,n=5)
    b.block(x,y-.049,z-.029,w+.102,.158,.067,carve)


def puncture(b,x,y,z,r,m):
    b.tube((x,y,z),(x,y-.026,z),r,m,n=12)
    archivolt(b,x,y-.054,z,r,r,.027,.083,sand,11,0,tau)


def gold_cross(b,x,y,z,scale):
    s=scale
    lathe(b,x,y,[(z-.031*s,.031*s),(z+.063*s,.087*s),(z+.137*s,.058*s),
                 (z+.181*s,.021*s),(z+.519*s,.017*s)],gold,8)
    b.block(x,y,z+.386*s,.276*s,.037*s,.041*s,gold)


def pinnacle(b,x,d,z,h,r,material=carve):
    lathe(b,x,d,[(z,r),(z+h*.112,r*1.319),(z+h*.229,r*1.09),
                 (z+h*.38,r),(z+h*.871,.022),(z+h,.012)],material,4,pi/4)


# In the local frame +u points along the choir. Two flanking towers
# stand on either side of the nave, not on the distant western front.
group('12  •  Katedrála svatého Petra a Pavla')
centre=(1.136,.568)
heading=-.727
ratio=1.147
court=3.573


def petrov(x,d):
    return move(*centre,heading,x*ratio,d*ratio)


def place(b,name,x=0,d=0,a=0):
    ob=b.draw(name,*petrov(x,d),court,a+heading)
    ob.scale=(ratio,ratio,1)
    return ob


# Steep nave roof, exposed standing seams, small vents and a crenellated
# west gable. The presbytery drops down half a storey to the east.
b=city_parts()
x0=-2.513
box_at(b,x0,0,-.14,5.69,3.841,3.454,umber)
for z,h,f,m in [(.129,.215,.132,tan),(.873,.06,.096,sand),
                (2.734,.041,.113,tan),(3.221,.09,.123,sand),(3.292,.041,.161,carve)]:
    b.block(x0,0,z,5.69+f,3.841+f,h,m)
frieze(b,x0,0,[(3.313,5.948,4.061),(3.427,5.878,4.036)],copper)
ribbed_roof(b,x0,0,(3.427,5.878,4.036),(5.762,5.73,.136),
            [-5.293+i*.261 for i in range(22)],copper,teal,.027)
b.block(x0,0,5.783,5.872,.152,.114,trim)
for s in [-1,1]:
    b.block(x0,2.019*s,3.352,5.934,.09,.093,iron)
    for i in range(4):
        x=-4.721+1.277*i
        b.block(x,s*1.496,3.918,.274,.45,.386,slate)
        b.block(x,s*1.721,3.956,.151,.034,.207,shade)
        frieze(b,x,s*1.492,[(4.086,.345,.527),(4.387,.028,.187)],teal)
for i in range(5):
    pinnacle(b,-5.374,1.72-.431*i,3.813+i*.52,.692,.097)
    if i<4:
        pinnacle(b,-5.374,-1.72+.431*i,3.813+i*.52,.692,.097)
gold_cross(b,-5.373,0,6.519,.642)
place(b,'Petrov • loď')

for s in [-1,1]:
    b=city_parts()
    for j in range(4):
        x=-4.754+1.156*j
        lancet(b,x,0,1.082,.659,1.933,3)
        spear(b,x,-.011,.176,.315,.541,shade)
    for j in range(5):
        x=-5.334+1.156*j
        frieze(b,x,-.169,[(0,.327,.668),(.211,.316,.601),
                          (1.452,.275,.434),(2.728,.223,.391),
                          (3.044,.183,.314),(3.241,.171,.127)],sand)
        for z,w in [(.211,.69),(.889,.588),(1.552,.481),(2.736,.432)]:
            b.block(x,-.164,z,.332 if z<1 else .281,w,.052,carve)
        pinnacle(b,x,-.283,2.972,.571,.129)
    if s>0:
        b.vs=[(-x,d,z) for x,d,z in b.vs]
        b.fs=[tuple(reversed(face)) for face in b.fs]
    place(b,'Přípory • loď',0,s*1.921,pi if s>0 else 0)
b=city_parts()
polygon(b,[(-1.924,3.209),(1.924,3.209),(0,5.918)],-.087,.125,sand)
for u in [-.883,0,.883]:
    lancet(b,u,-.087,1.302,.687,1.852)
puncture(b,0,-.12,4.126,.478,rose)
for j in range(8):
    a=j*pi/4
    b.tube((0,-.168,4.126),(.474*cos(a),-.168,4.126+.474*sin(a)),.033,carve,n=5)
spear(b,0,-.035,.01,1.096,1.245,iron)
archrib(b,0,-.061,0,1.106,1.257)
place(b,'Západní štít',-5.362,0,-pi/2)

# Polygonal chancel with one tall lancet per facet. Return edges of
# adjacent facets meet at the centreline of a freestanding buttress.
b=city_parts()
aps=[(-.048,-1.437),(1.466,-1.437),(2.548,-1.437)]
aps.extend((2.548+1.437*cos(a),1.437*sin(a)) for a in [-.3*pi,-.1*pi,.1*pi,.3*pi,.5*pi])
aps.extend([(1.466,1.437),(-.048,1.437)])
rings(b,[[(x,d,z) for x,d in aps] for z in [-.134,3.036]],umber)
for j,(p,q) in enumerate(zip(aps,aps[1:])):
    x,d=p
    u,v=q
    for z,h,w,m in [(.128,.086,.144,sand),(.791,.063,.128,carve),(2.992,.066,.164,carve)]:
        edge(b,p,q,w,z,h,m)
    if j!=0 and j!=len(aps)-2:
        c=city_parts()
        lancet(c,0,-.01,.955,.527,1.737,2)
        if j in [1,len(aps)-3]:
            spear(c,0,-.01,.141,.281,.552,shade)
        place(c,'Presbytář • kružba',(x+u)*.5,(d+v)*.5,atan2(v-d,u-x))
    frieze(b,x,d,[(.01,.313,.379),(.786,.288,.326),(2.683,.187,.227),(3.08,.144,.17)],sand)
    pinnacle(b,x,d,2.861,.657,.118)
    if 2<=j<len(aps)-3:
        b.add([(x,d,3.027),(u,v,3.027),(2.548,0,4.741)],[(0,1,2)],copper)
        b.tube((x,d,3.027),(2.548,0,4.741),.026,trim,n=4)
ribbed_roof(b,1.199,0,(3.008,2.713,3.002),(4.742,2.712,.061),
            [1.067+j*.265 for j in range(6)],copper,teal)
b.block(1.264,0,4.749,2.767,.098,.077,trim)
gold_cross(b,2.548,0,4.743,.738)
place(b,'Presbytář')


# The two slender tower needles rise out of a four-sided belfry.
# Tall gables partly hide the break between the stone and the spire.
for s in [-1,1]:
    x,y=.016,2.067*s
    b=city_parts()
    frieze(b,0,0,[(-.183,1.498,1.498),(.536,1.49,1.49),(.709,1.39,1.39),
                  (5.358,1.366,1.366),(5.574,1.299,1.299),(6.421,1.224,1.224)],tan)
    for z,w,h,m in [(.365,1.625,.145,sand),(.561,1.579,.071,carve),
                    (1.095,1.579,.038,sand),(2.753,1.55,.068,sand),
                    (3.484,1.499,.096,carve),(4.166,1.553,.081,carve),
                    (5.425,1.564,.101,carve),(5.514,1.487,.043,light),
                    (6.298,1.444,.089,carve)]:
        b.block(0,0,z,w,w,h,m)
    for u in [-1,1]:
        for v in [-1,1]:
            tx,ty=u*.657,v*.657
            frieze(b,tx,ty,[(.028,.388,.388),(2.934,.304,.304),
                             (5.549,.181,.181),(6.418,.131,.131)],sand)
            b.block(tx,ty,5.569,.24,.24,.052,light)
            pinnacle(b,tx,ty,5.791,1.531,.112,carve)
            for z,w in [(2.715,.351),(3.413,.324),(4.149,.296),(5.355,.257)]:
                b.block(tx,ty,z,w,w,.093,carve)
    lathe(b,0,0,[(6.224,.808),(6.396,.812),(6.486,.742),
                 (7.133,.468),(7.49,.431),(9.711,.033)],slate,8,pi/8)
    for i in range(8):
        a=pi/8+i*pi/4
        for z,r,h,w in [(6.384,.811,7.138,.473),(7.133,.473,9.687,.029)]:
            b.tube((r*cos(a),r*sin(a),z),(w*cos(a),w*sin(a),h),
                   .021,copper,.014,n=4)
    for z,r in [(6.761,.649),(7.207,.458),(7.896,.363)]:
        lathe(b,0,0,[(z-.019,r+.047),(z+.036,r+.019)],teal,8,pi/8)
    gold_cross(b,0,0,9.687,.989)
    place(b,'Dvojvěží',x,y)
    for j in range(4):
        a=j*pi/2
        b=city_parts()
        if not (s==-1 and j==2 or s==1 and j==0):
            for z,h,w in [(1.222,1.241,.364),(2.867,.482,.221),(3.691,.376,.138)]:
                lancet(b,0,-.702,z,w,h,1,m=shade,fine=False)
        for u in [-.221,.221]:
            lancet(b,u,-.691,4.346,.298,.911,1,m=shade)
            for k in range(5):
                b.block(u,-.724,4.454+k*.11,.257,.086,.034,iron)
        polygon(b,[(-.532,6.294),(.532,6.294),(0,7.196)],-.786,.214,sand)
        for v in [-1,1]:
            b.tube((v*.553,-.797,6.287),(0,-.797,7.219),.047,light,n=5)
        pinnacle(b,0,-.747,7.043,.551,.061)
        puncture(b,0,-.828,6.543,.146,shade)
        for v in [-1,1]:
            lancet(b,v*.207,-.668,5.678,.239,.473,1,m=ochre,fine=False)
        place(b,'Petrov • zvonice',x,y,a)

group('13  •  Petrovské návrší')
surface('Výšina','9d9f54',.847,texture=('5d6f33',(.872,.544,1.119),.063))
surface('Písek','dcb783',.851,texture=('a87c55',(4.522,3.221,1.465),.007))

def route(u,v=0):
    # Slight bend of the main track, tightening where it disappears
    # behind the tree groups at the end of the street.
    d=-13.212+.104*u+.0021*u*u-.032*max(0.,-u-5.252)**2
    return move(u,d,tangent(u),0,v)


def tangent(u):
    # Normal offsets preserve the track gauge around the western bend.
    return atan2(.104+.0042*u+.064*max(0.,-u-5.252),1)


# Ledge of rock and the narrow court around the cathedral.
def slope(x,d):
    u,v=move(0,0,-heading,x-centre[0],d-centre[1])
    q=hypot(max(0,abs(u+.912)-7.226),max(0,abs(v)-6.121))
    noise=.217*cos(x*.616+d*.812)+.171*sin(x*1.421+d*.425)
    flank=min(1,max(0,(-x-6)*.27))
    # Meet the trackside paving and return to street level at the free ends.
    clear=(d-route(x)[1])*cos(tangent(x))
    verge=min(1.,max(0.,min((clear-3.557)*.59,(15.63-x)*.26,(d*-1+18.838)*.34,(x+24.69)*.32)))
    return -.279+verge*max(0.,court+.157-.651*q+.171*sin(x*.31)*min(1,q)
               +min(1,q)*noise+flank*min(1,max(0,(x+25)*.147))*1.46*exp(-.034*(d-3.691)**2))


def ground(x,d):
    return -.046-.085*max(0,d-22.)-.117*max(0,d-39.)


grid_mesh('Road bed',74,115,lambda i,j:xyz(2.259*(i-37),1.812*j-133,ground(2.259*(i-37),1.812*j-133)),
          'Písek')
grid_mesh('Sunlit hillside',105,76,
          lambda i,j:xyz(i*.397-24.811,j*.42-12.47,slope(i*.397-24.811,j*.42-12.47)),'Výšina')
b=city_parts()
b.block(-.832,0,-.296,12.247,10.237,.643,plaster)
place(b,'Petrov • dlažba')


# Angled stone bastions supporting the cathedral close. The round end of
# the eastern garden projects over a lower path with no slope discontinuity.
group('14  •  Opěrné zdi')
b=city_parts()
profile=[(-15.164,-1.439),(-10.616,-2.411),(-8.591,-4.972),
         (-4.367,-5.134),(-3.437,-6.411),(-1.377,-6.912),
         (.012,-8.938),(2.313,-8.153),(4.417,-6.184),
         (7.247,-3.77),(8.486,-2.679),(9.689,.123),
         (9.142,2.433),(9.887,5.879),(7.141,7.341)]
for i,(p,q) in enumerate(zip(profile,profile[1:])):
    edge(b,p,q,.52,.039,3.572,rock)
    edge(b,p,q,.562,3.444,.242,tan)
    edge(b,p,q,.623,3.682,.078,carve)
    length=hypot(q[0]-p[0],q[1]-p[1])
    n=max(1,round(length/.489))
    for k in range(n):
        x,d=(a+(v-a)*k/n for a,v in zip(p,q))
        b.vertical(x,d,3.708,3.963,.019,iron,n=4)
    for z in [3.853,3.947]:
        b.tube((*p,z),(*q,z),.017,iron,n=5)
    b.block(*p,3.593,.581,.586,.419,sand)
    b.block(*p,3.788,.681,.633,.092,carve)
# The fill under the angled wall continues under the neighbouring houses.
b.add([(x,d,3.536) for x,d in profile]+[(.195,7.227,3.536)],
      [(len(profile),j,j+1) for j in range(len(profile)-1)],plaster)
b.draw('Petrov • hradba',0,0,0)
for u,v in [(-3.87,4.348),(-1.569,4.326),(.472,4.328),(3.817,2.611),(4.126,-2.057),
            (-3.84,-3.848),(-.991,-3.835),(-5.939,-3.711)]:
    plant(*petrov(u,v),court+.012,real(1.086,1.638),1.037)

hues=['daac79','dcb984','f1bf7a','f8e5bf','e9dabc','dea592',
      'e8bf83','fdd787','e2d4bd','e0bc9a','f3d79f','ebd7ac']
tints=[]
for colour in ('b43926','c35426','aa4121','db6138','b14421','8e3322','9c4331',tile,'454a52'):
    if colour==tile:
        tints.append(tile)
        continue
    name='Střecha • '+colour
    shadow='303443' if colour=='454a52' else '76352b'
    city_bond(surface(name,colour,.712,texture=(shadow,(3.4,6.1,2.4),.012)),course=.088)
    tints.append(name)


def manse(centre_x,d,z,w,L,h,m,a):
    # Pale late-Baroque houses lining the close, with rounded doorways
    # and a red tiled roof.
    b=city_parts()
    box_at(b,0,0,-.73,w,L,h+.735,m)
    b.block(0,0,.186,w+.092,L+.066,.164,tan)
    b.block(0,0,h*.501,w+.08,L+.071,.043,white)
    b.block(0,0,h-.053,w+.076,L+.04,.089,white)
    b.block(0,0,h+.023,w+.143,L+.129,.044,sand)
    roof=h*.371
    frieze(b,0,0,[(h+.04,w+.191,L+.147),(h+roof,w-L*.624,.053)],
           pick(tints[:6]))
    b.block(0,0,h+roof,w-L*.607,.091,.048,ridgecap)
    for s in [-1,1]:
        for v in [-1,1]:
            b.tube((s*(w*.5+.099),v*(L*.5+.075),h+.046),
                   (s*(w-L*.624)*.5,.02*v,h+roof),.036,ridgecap,n=5)
        x=s*(w*.5-L*.317)
        if s==1 or rand()<.58:
            box_at(b,x,.096,h+roof*.537,.163,.184,roof*.837,white)
            b.block(x,.096,h+roof*1.359,.203,.242,.047,tile)
    n=5 if w>2.921 else 3
    for j in range(n):
        x=(j-(n-1)*.5)*w*.831/n
        y=-L*.5
        if j==n//2:
            arch(b,0,y-.041,0,.381,.682,.181,'532d21')
            archivolt(b,0,y-.086,.501,.195,.182,.047,.105,white)
            for s in [-1,1]:
                b.block(.219*s,y-.053,.251,.067,.096,.491,white)
        else:
            b.block(x,y-.01,h*.308,.198,.031,h*.172,pick(glass))
        b.block(x,y-.024,h*.742,.257,.083,h*.294,white)
        b.block(x,y-.074,h*.742,.181,.03,h*.217,pick(glass))
        b.block(x,y-.093,h*.641,.246,.071,.028,white)
        b.block(x,y-.093,h*.761,.182,.023,.017,white)
        for side in [-1,1]:
            if j==n//2:
                b.block(side*w*.49,0,h*.621,.081,.273,.383,pick(glass))
    plots.reserve(centre_x,d,w+.231,L+.191,a,fixed=True)
    b.draw('Petrov • kanovnický dům',centre_x,d,z,a)


for u,v,w,L,h,m,a in [(-2.733,-4.018,4.011,1.702,1.57,white,.016),
                       (-6.081,-3.159,2.813,1.748,1.829,yellow,-.467),
                       (-5.417,3.557,3.578,2.09,1.724,plaster,.076),
                       (1.687,4.312,2.95,1.621,1.654,white,.101)]:
    manse(*petrov(u,v),court+.016,w,L,h,m,heading+a)
manse(5.181,-3.475,court-.108,2.693,1.467,1.571,plaster,.826)

group('15  •  Denisovy sady')
terrace=2.487
# The obelisk commemorating the peace of 1815 stands west of the church.
# A long colonnade faces the walk. The prospect opens above the rampart.
b=city_parts()
b.block(0,0,1.107,11.309,6.261,2.663,rock)
b.block(0,0,2.453,11.409,6.327,.068,plaster)
b.block(0,-3.141,2.567,11.458,.226,.198,sand)
b.block(0,-3.141,2.671,11.463,.276,.062,light)
b.draw('Terasa',-10.173,-5.813,0,.079)
b=city_parts()
for j in range(5):
    b.block(0,0,j*.083,1.774-.204*j,1.774-.204*j,.084,tan)
b.block(0,0,.804,.762,.763,.834,rock)
b.block(0,0,1.164,.95,.953,.127,sand)
b.block(0,0,1.276,.862,.867,.103,carve)
for side in [1,-1]:
    b.block(0,side*.387,.782,.562,.057,.496,'5e493a')
    b.block(side*.381,0,.782,.053,.536,.496,'5b4331')
frieze(b,0,0,[(1.341,.507,.513),(4.166,.22,.226),(4.421,.021,.022)],'c7af93')
b.draw('Obelisk',-8.583,-6.523,terrace,.383)

b=city_parts()
for j in range(9):
    for s in [-1,1]:
        x=(j-4)*.621
        d=.469*s
        b.block(x,d,.063,.218,.236,.133,light)
        b.vertical(x,d,.107,1.054,.087,white,.071,n=8)
        b.block(x,d,1.04,.196,.193,.137,light)
b.block(0,0,1.168,5.414,1.341,.219,white)
b.block(0,0,1.307,5.588,1.49,.116,light)
frieze(b,0,0,[(1.347,5.514,1.393),(1.625,4.666,.11)],teal)
b.draw('Kolonáda',-12.57,-5.103,terrace,-.328)

# Broken slabs of dark volcanic rock, in long narrow tilted strata.
for s,high,low in [('Diorit','94796a','514237'),('Čedič','8c817b','554640'),
                   ('Křemen','b09271','695439'),('Sráz','9b8a78','645343')]:
    surface(s,high,.828,texture=(low,(2.235,1.732,2.725),.127))
b=city_parts()
for p,q in zip(profile[2:11],profile[3:12]):
    x,d=p
    u,v=q
    a=atan2(v-d,u-x)
    for j in range(18):
        t=rand()
        rx,rd=move(x+(u-x)*t,d+(v-d)*t,a,0,real(-1.439,-.057))
        h=real(1.167,3.273)
        r=real(.211,.614)
        phase=real(0,.698)
        shift=real(-.748,.116)
        shape=[((1.+real(-.291,.173))*cos(i*tau/6+phase),
                (1.+real(-.239,.198))*sin(i*tau/6+phase)) for i in range(6)]
        rings(b,[[(rx+dx*r*k+shift*(1.-t),rd+dy*r*k-.27*(1.-t),
                   h*t+real(-.163,.134)) for dx,dy in shape]
                 for k,t in [(1.24,-.081),(.921,.667),(.611,1.053)]],
              pick(['Diorit','Křemen','Čedič','Sráz']))
b.draw('Petrov • skála',0,0,0)


group('16  •  Nádražní a Husova')
surface('Kočičí hlavy','af9f96',.872,texture=('776e68',(5.263,5.328,2.318),.017))
surface('Asfalt','716559',.786,texture=('45444b',(6.375,3.134,2.624),.015))
surface('Koleje','c3bdb1',.276,.72)
surface('Dopravní červená','e33529',.29,.27)
surface('Slonová kost','ffeab3',.382,.18)
surface('Reflektor','ffe6a3',.203,.175,glow=2.763)
surface('Koncové světlo','ff4923',.213,.12,glow=1.735)


def strip(b,a,c,v,width,z,h,m):
    steps=max(1,round((c-a)*1.351))
    vs=[(*route(a+(c-a)*i/steps,v+du),t) for i in range(steps+1)
        for du,t in [(-width*.5,z-h),(-width*.5,z),(width*.5,z),(width*.5,z-h)]]
    b.add(vs,[(i,i+4,i+5,i+1) for i in range(len(vs)-4) if i%4!=3],m)


b=city_parts()
strip(b,-46,46,0,8.695,-.028,.08,'Kočičí hlavy')
strip(b,-46,46,0,5.375,-.004,.08,'Asfalt')
strip(b,-46,46,0,2.096,.018,.091,'Kočičí hlavy')
for s in [-1,1]:
    strip(b,-46,46,s*3.544,1.689,.057,.125,plaster)
    strip(b,-46,46,s*2.697,.129,.072,.128,sand)
    for u in [-1,1]:
        strip(b,-45,45,s*.496+u*.183,.084,.027,.073,iron)
        strip(b,-45,45,s*.496+u*.183,.039,.033,.046,'Koleje')
    for j in range(-34,35):
        strip(b,j*1.311,j*1.311+.632,s*1.135,.042,.004,.023,white)
b.draw('Ground cover • ulice',0,0,0)
for u in range(-46,47):
    plots.reserve(*route(u),1.33/max(.25,cos(tangent(u))),8.793,tangent(u),fixed=True)

# Classic red and cream Tatra set. Flat central saloon, slender rounded
# ends, a broad split windscreen and a pantograph folded toward the rear.
def tatra(x,cab):
    b=city_parts()
    scarlet,ivory='Dopravní červená','Slonová kost'
    roof='bfb7a9'
    def body(rows,m):
        rings(b,[[(s*length,q*r,z) for s,q in
                  [(-.851,-1),(.855,-1),(.954,-.91),(.99,-.639),(1,0),
                   (.99,.639),(.954,.91),(.855,1),(-.851,1),(-.949,.91),
                   (-.986,.583),(-1,0),(-.986,-.583),(-.949,-.91)]]
                 for z,r,length in rows],m)
    b.block(0,0,.154,2.855,.434,.216,shade)
    for side in (-1,1):
        for u in [-1,1]:
            w=.951*side+.231*u
            b.tube((w,-.269,.139),(w,.269,.139),.107,iron,n=16)
    body([(.129,.289,1.774),(.235,.329,1.835),(.462,.331,1.838)],scarlet)
    body([(.459,.332,1.839),(.534,.341,1.84)],ivory)
    body([(.532,.334,1.84),(.795,.307,1.819)],shade)
    body([(.788,.325,1.828),(.827,.329,1.833)],ivory)
    body([(.823,.326,1.823),(.903,.276,1.744),(.919,.173,1.633)],roof)
    b.block(0,0,.93,1.263,.319,.066,iron)
    b.block(.589,0,.975,.364,.266,.092,'a7a7a5')
    for d in [-1,1]:
        mset=[amber,ochre,blue,blue,blue,shade,amber]
        for j in range(10):
            u=(j-4.5)*.328
            if j in (0,4,9) and d<0:
                b.block(u,d*.332,.471,.334,.043,.641,scarlet)
                for s in [-1,1]:
                    b.block(u+s*.073,d*.359,.482,.121,.016,.539,ivory)
                    b.block(u+s*.073,d*.381,.578,.105,.015,.291,shade)
            else:
                b.block(u,d*.324,.665,.319,.041,.272,ivory)
                b.block(u,d*.349,.667,.291,.02,.231,pick(mset))
                b.block(u,d*.362,.702,.293,.014,.014,iron)
        b.block(0,d*.336,.391,3.1,.018,.022,ivory)
        for s in [-1,1]:
            b.block(s*1.631,d*.304,.664,.078,.077,.287,ivory)
            b.block(s*1.824,.002,.635,.059,.03,.289,ivory)
            b.block(s*1.799,0,.247,.137,.54,.099,iron)
            b.tube((s*1.785,d*.157,.36),(s*1.866,d*.157,.36),.051,
                   'Reflektor' if s==1 and cab else 'Koncové světlo',n=8)
    b.block(1.842,0,.742,.029,.244,.096,opal)
    for s in [-.14,.14]:
        b.tube((-.457,s,.91),(-1.058,s,1.165),.022,iron,n=4)
        b.tube((-1.058,s,1.165),(-.494,s,1.434),.017,iron,n=4)
    b.block(-.494,0,1.434,.067,.596,.032,iron)
    b.draw('Šalina T3',*route(x,.496),.001,tangent(x))


tatra(1.178,True)
tatra(-2.65,False)
b=city_parts()
for j in range(-6,7):
    u=j*6.083+4.946
    for s in [-1,1]:
        x,d=route(u,s*2.962)
        b.vertical(x,d,.037,.314,.051,iron,.049,n=6)
        b.vertical(x,d,.311,1.937,.029,teal,.019,n=6)
        b.block(x,d,1.913,.073,.073,.113,iron)
        if s<0 and -5.<u<6.:
            continue
        b.tube((x,d,1.797),(*route(u,s*2.073),1.826),.018,iron,n=4)
        b.block(*route(u,s*2.073),1.804,.286,.126,.069,opal)
    for s in [-1,1]:
        b.tube((*route(u,0),1.527),(*route(u,s*2.962),1.864),.01,iron,n=4)
        b.vertical(*route(u,s*.496),1.463,1.584,.014,iron,n=5)
# Continuous wire with the lowest point of each ring exactly on the
# pantograph contact strip, even as the track changes direction.
for s in [-1,1]:
    wire=[(*route(i,s*.496+.012*cos(j*pi/4)),1.463+.012*sin(j*pi/4))
          for i in range(-46,47) for j in range(8)]
    b.add(wire,[(i+j,i+k,i+k+8,i+j+8) for i in range(0,len(wire)-8,8)
                for j in range(8) for k in [(j+1)%8]],iron)
b.draw('Trolej',0,0,0)
coats=['295163','344a70','c63a26','ffb525','edcca8','eeefd5','962b4b','609583']
strollers('Zastávka',1901,[(*route(x,y),.057,n) for x,y,n in
           [(-7.8,3.439,2),(-5.9,3.115,2),(-3.51,3.217,3),(-1.554,3.291,1),
            (3.659,3.343,2),(7.321,-3.021,1),(11.12,-3.276,3),(-13.286,3.463,2)]],coats,.416)
for x,s in [(7.983,1),(-9.442,-1),(-14.693,1),(15.491,-1),(-18.654,-1),(24.014,1),
            (28.385,-1),(-27.41,1)]:
    length=real(1.046,1.304)
    saloon('Nádražní',*route(x,s*1.87),-.004-tyre_offset(length),length,tangent(x)+(pi if s==1 else 0.),
           pick([yellow,'327587','e8e1db','9b4936','ed7032','1f3852']))


group('17  •  Stromy v zahradách')
for x,d in [(-9.824,-8.506),(-14.681,-8.644),(-5.539,-8.17)]:
    city_lamp(x,d,terrace,.995,'classic',power=.973)
for x,d,z in [(-4.501,-4.654,3.536),(1.024,-7.168,court+.0255),(3.487,-5.857,court+.0255),
              (6.894,-2.807,3.536),(8.631,-.376,3.536)]:
    city_lamp(x,d,z,.954,'globe',power=1.127)
for x in [-14.36,-13.188,-10.991,-9.744,-7.439,-5.174]:
    plots.reserve(x,-7.994+(x+10.173)*.079,.921,.363,.079,fixed=True)
    city_planter(x,-7.994+(x+10.173)*.079,terrace,.879,.321,.187,'stone',.079)
for x,d in [(-13.85,-7.317),(-11.16,-7.166),(-10.26,-6.981),(-6.896,-6.726)]:
    b=city_parts()
    for s in [-1,1]:
        b.block(s*.206,0,.063,.061,.187,.121,iron)
    b.block(0,0,.131,.591,.183,.039,'904b27')
    b.block(0,.098,.19,.591,.034,.167,'a96033')
    b.draw('Lavička',x,d,terrace,.079)
strollers('Denisovy sady',1888,[(x,d,terrace,n) for x,d,n in
            [(-14.317,-7.932,2),(-12.577,-6.126,2),(-9.972,-7.675,1),(-7.417,-7.213,3),
             (-6.467,-6.326,1),(-8.971,-5.489,1)]],coats,.328)
# A few openings through the crowns reveal the steep walls beneath.
for i in range(62):
    x=real(-18.912,13.637)
    t=max(0,min(1,(x+3.)/15.742))
    d=real(-9.751,-7.613)+(t**1.76)*7.985
    if x<-5.15:
        d=-9.581+real(-.543,.379)+.075*(x+10.16)
    h=real(1.332,3.253) if i%5 else real(2.313,4.369)
    if -9.351<x<-7.194 and h>2.182:
        continue
    base=max(.019,slope(x,d)-.221)
    if d<route(x,3.681)[1] or abs(x-.476)<.752:
        continue
    plant(x,d,base,h,real(1.166,1.732))
for x,d,z,h in [(-5.754,-4.227,court,2.418),(-6.779,-3.925,court,2.933),
                (-7.872,-3.956,3.39,2.496),(-12.914,-3.437,terrace,3.829),
                (-15.114,-5.411,terrace,3.714),(-15.672,-5.716,terrace,3.561),
                (-4.107,-4.722,court,1.262),(3.467,-5.998,court,1.881),
                (7.687,-2.238,court,2.478),(7.886,-.571,court,3.731),
                (8.396,2.876,court,3.491),(-2.313,-4.722,court,1.837)]:
    plant(x,d,z-.101,h,1.216)
for i in range(72):
    x=pick([-1,1])*real(11.26,26.617)
    d=real(-3.715,9.215)
    plant(x,d,max(-.061,slope(x,d)-.161),real(2.231,5.596),real(1.137,1.549))

group('18  •  Brněnská kotlina')
ridge('Lesná',1803,58.71,-1.057,1.369,.684,('597044','3e473e'),trees=118)
ridge('Moravský kras',1773,78.17,-.655,1.783,.818,('466345','3d5433'),trees=126)
# Leave the towers and the fortified hillside visible between the houses.
keep=(-16.386,19.824)
ka=-.327
plots.reserve(*keep,16.854,10.188,ka,fixed=True)
for x,d in [(10.774,15.328),(17.412,26.773),(29.131,24.343),(31.173,24.343)]:
    plots.reserve(x,d,2.16,2.16,fixed=True)
for j,(d,haze) in enumerate([(-1.973,.021),(4.371,.057),(10.216,.077),(16.367,.128),
                             (22.538,.156),(28.573,.245),(35.381,.319),(42.674,.456)]):
    layer=District('Staré Brno',1817+j,haze,spaced_dormers=True)
    x=-56.643
    while x<53.675:
        k=1.-.36*min(1.,j/6.)
        w=k*real(3.278,5.915)
        s=k*real(3.056,4.327)
        floors=pick([3,3,4,4,5,5,6]) if j>1 else pick([3,4,5])
        h=k*floors*real(.632,.875)
        u=x+w/2
        x+=w+real(.048,.571)
        if ((j==0 and -25.<u<14.79) or (j==1 and -25.<u<12.224) or
                (j==2 and -10.321<u<9.778) or (2<=j<6 and -25.138<u<-8.613)):
            continue
        rot=real(-.158,.183)
        if 2<=j<=4 and -12.<u<12.:
            h*=.804
        if j<2 and u>0.:
            h+=.723
        y=d+.819*sin(u*.173+j*.628)
        width,depth=fit_plot(w,s,rot,.079)
        building(layer,u,y,ground(u,y)-.246,width,depth,h+.205,floors,
                 pick(hues),pick(tints),rot,style=pick(['hip','gable','hip','hip','gable','front']),
                 dormers=(j<3 and rand()<.473),bays=pick([4,5,6]),chimneys=j<6,roof_detail=j<3)
        if j<6 and rand()<.327:
            plant(u-.291*w,y-.5*s-.437,ground(u,y)-.111,real(2.512,4.714),1.231)
# Green lanterns crown Old Town Hall; a single very steep spire stands
# farther up the valley at St James.
radnice=District('Stará radnice',1410,.112)
x,d=10.774,15.328
b=city_parts()
b.block(0,0,3.343,1.268,1.324,7.216,plaster)
for s in [-1,1]:
    for j in range(4):
        b.block(.625*s,-.663,2.571+j*1.027,.096,.086,.89,light)
    for j in [3.436,4.433,5.432]:
        arch(b,.185*s,-.668,j,.176,.386,.078,shade,6)
for z,L,h,m in [(5.916,1.391,.096,sand),(6.114,1.626,.176,light),
                (6.386,1.532,.247,sand),(6.526,1.694,.076,white)]:
    b.block(0,0,z,L,L,h,m)
for u in range(4):
    for v in range(4):
        if min(u,v)==0 or max(u,v)==3:
            b.vertical((u-1.5)*.437,(v-1.5)*.437,6.492,7.011,.042,white,n=5)
b.block(0,0,7.023,1.746,1.736,.106,carve)
frieze(b,0,0,[(7.014,1.811,1.797),(7.489,1.113,1.067)],teal)
lathe(b,0,0,[(7.424,.555),(7.781,.579),(7.937,.644),(8.05,.513),
             (8.132,.261),(8.437,.146),(8.489,.182),(9.14,.014)],copper,10)
for s in [-1,1]:
    for t in [-1,1]:
        lathe(b,s*.577,t*.577,[(7.193,.165),(7.483,.211),(7.617,.074),
                                (7.745,.105),(8.21,.015)],teal,7)
lathe(b,0,0,[(9.084,.053),(9.192,.022)],gold,7)
radnice.finish(b,x,d,0,.256)
far=District('Kostely',1120,.243)
far.lantern(17.412,26.773,-.131,9.224,1.326,plaster,'334b41')
far.lantern(29.131,24.343,-.142,6.841,1.519,white,copper,dome=True)
far.lantern(31.173,24.343,-.142,6.841,1.519,white,copper,dome=True)


group('19  •  Špilberk')
# Planted escarpment below the fortress. The open southward face of
# the fort is seen across the gap above the little colonnade.
hilltop=4.437


def park(x,y):
    u,v=move(0,0,-ka,x-keep[0],y-keep[1])
    r=hypot(max(0.,abs(u)-2.871),max(0.,abs(v)-1.394))
    z=hilltop-.537*r+.214*sin(x*.826)*sin(y*.639)
    return max(-.381,z)


surface('Hradní park','7d8742',.87,texture=('4a5c31',(.96,.77,1.12),.03))
barok=District('Špilberk',1724,.156)
grid_mesh('Castle hill',74,64,
          lambda i,j:xyz(.426*i-32.248,.401*j+7.125,park(i*.426-32.248,j*.401+7.125)),
          barok.tone('Hradní park'))
b=city_parts()
outline=[(-7.526,-2.031),(-6.279,-4.834),(-4.213,-4.124),(-3.984,-3.432),
         (1.628,-3.432),(2.055,-4.019),(4.917,-4.529),(6.533,-2.298),
         (5.977,-1.431),(6.237,3.266),(-5.934,3.195),(-6.327,-1.278)]
rings(b,[[(x*k,y*k,z) for x,y in outline] for z,k in [(1.392,1.187),(4.477,1.015)]],brick)
rings(b,[[(x*k,y*k,z) for x,y in outline] for z,k in [(4.456,1.023),(4.559,1.024)]],tan)
rings(b,[[(x*.967,y*.967,z) for x,y in outline] for z in [4.543,4.68]],'84954a')
barok.finish(b,*keep,0,ka)
for x,d,w,L,z,rot in [(0,-1.214,6.614,1.561,1.841,0),(0,1.329,6.614,1.474,1.764,0),
                       (-4.236,.037,4.059,1.658,2.184,-pi/2),(4.237,.037,4.059,1.613,1.862,pi/2)]:
    barok.house(*move(*keep,ka,x,d),4.579,w,L,z,3,plaster,tile,ka+rot,
                bays=round(w*1.881),rise=.511,style='hip',chimneys=3,roof_detail=True)
b=city_parts()
lathe(b,0,0,[(4.479,.606),(6.747,.561),(6.899,.599)],plaster,14)
for j in range(8):
    a=j*tau/8
    b.block(.54*cos(a),.54*sin(a),6.429,.137,.151,.267,blue)
lathe(b,0,0,[(6.891,.672),(7.373,.064)],brick,14)
b.vertical(0,0,7.312,7.614,.024,gold,n=5)
barok.finish(b,*move(*keep,ka,3.716,-2.043),0)
b=city_parts()
b.block(0,0,5.668,1.29,1.339,2.821,'debd9a')
b.block(0,0,7.028,1.37,1.376,.123,white)
frieze(b,0,0,[(7.079,1.463,1.425),(7.735,.152,.123)],tile)
for j in [-1,0,1]:
    b.block(.331*j,-.669,6.743,.154,.051,.225,shade)
b.vertical(0,0,7.461,7.973,.028,iron,n=6)
barok.finish(b,*move(*keep,ka,-3.872,1.887),0,ka)
for i in range(74):
    x,d=real(-26.091,-6.531),real(8.373,17.696)
    u,v=move(0,0,-ka,x-keep[0],d-keep[1])
    if abs(u)<6.484 and abs(v)<4.627:
        continue
    plant(x,d,max(-.083,park(x,d)-.138),real(1.37,2.747),real(1.157,1.676))

# Vine leaves and low copses break up the eastern escarpment. A pair
# of clipped rows picks out the paths behind the obelisk.
for i in range(54):
    x=real(2.121,11.429)
    d=-10.126+real(-.277,3.716)+max(0,x-5.)*.627
    if d<route(x,3.064)[1]:
        d=route(x,3.485)[1]
    z=slope(x,d)
    if z>2.604 and d>-5.271:
        continue
    plant(x,d,max(.009,z-.119),real(.811,2.347),real(1.193,1.781))
for j in range(6):
    for side in [-1,1]:
        x=-16.18+.714*j
        d=-7.615+.294*side
        plant(x,d,terrace-.143,real(1.115,1.721),1.256)
# Stone flights descend from the western promenades.
for j in range(2):
    b=city_parts()
    lip=.082
    if j:
        b.block(1.037,0,-.601,2.219,.923,1.244,rock)
    for i in range(15):
        z=(i+1)*lip
        x=i*.148
        b.block(x,0,z*.5,.15,.913,z,sand)
        b.block(x,0,z,.159,.946,.024,light)
        for s in [-1,1]:
            b.block(x,s*.458,z*.5+.097,.153,.087,z+.194,tan)
    b.draw('Schodiště',-18.021+j*2.205,-9.677+.154*j,.01+1.227*j,.069)


group('20  •  Promenáda')
# Across the tracks the frame opens out into a garden. Radial flowerbeds
# lead to an iron music pavilion. The paths run on into a boulevard in the
# lower part of the frame when the dashboard is dismissed.
for name,hi,lo in [('Trávník','95a440','486330'),('Zimostráz','60752a','303f18'),
                   ('Pěšina','f3d59a','cb9d70'),('Hortenzie','e6717b','762d3e')]:
    surface(name,hi,.834,texture=(lo,(1.884,1.327,2.216),.04))
moss,lawn,path='Zimostráz','Trávník','Pěšina'
garden=(.528,-34.762)


def garden_world(u,v):
    return move(*garden,.0845,u,v)


def ribbon(b,points,start,stop,z,m):
    vs=[(*move(x,y,t,0,r),z) for x,y,t in points for r in (start,stop)]
    b.add(vs,[(i,i+2,i+3,i+1) for i in range(0,len(vs)-2,2)],m)


def ringpath(b,r,w,z,m):
    ribbon(b,[(r*cos(i*tau/77),r*sin(i*tau/77),i*tau/77+pi/2) for i in range(78)],
           -w/2,w/2,z,m)


b=city_parts()
b.block(0,0,-.064,22.627,28.282,.137,lawn)
b.block(0,0,-.01,20.921,26.735,.061,path)
b.block(0,0,.011,18.597,24.307,.059,lawn)
b.block(0,0,.037,17.653,23.414,.019,moss)
b.block(0,0,.047,17.113,22.887,.037,lawn)
for j in range(8):
    a=j*pi/4
    dist={0:10.571,2:14.291,4:10.571,6:13.164}.get(j,12.881)
    ribbon(b,[(r*cos(a),r*sin(a),a) for r in (0,dist)],-.631,.631,.086,path)
    for s in [-1,1]:
        p=move(0,0,a,4.491,.83*s)
        q=move(0,0,a,7.379,.83*s)
        edge(b,p,q,.256,.047,.182,moss)
ringpath(b,2.976,2.419,.083,path)
ringpath(b,8.16,1.25,.092,path)
ringpath(b,8.18,.218,.095,white)
b.draw('Ground cover • promenáda',*garden,0,.0845)
for j in range(8):
    a=(j+.5)*pi/4
    b=city_parts()
    for s in [-1,1]:
        b.tube((4.561,s*.768,.087),(7.309,s*1.808,.087),.146,carve,n=6)
        b.tube((4.577,0,.087),(4.577,s*.768,.087),.146,carve,n=6)
        b.tube((7.311,0,.087),(7.311,s*1.808,.087),.146,carve,n=6)
    rings(b,[[(4.619,-.653,h),(7.241,-1.747,h),(7.241,1.747,h),(4.619,.653,h)]
             for h in [.057,.193]],moss)
    b.draw('Záhon',*garden,0,a+.0845)
    for k in range(3):
        u=(4.965+.887*k)
        city_planter(*garden_world(u*cos(a),u*sin(a)),.123,1.341+.671*k,.749,.183,'stone',a+pi/2+.0845)
    city_lamp(*garden_world(4.25*cos(j*pi/4+.21),4.25*sin(j*pi/4+.21)),.062,
              1.247,'globe',power=.772)
    plant(*garden_world(9.21*cos(a),9.21*sin(a)),.02,real(1.977,3.61),1.227)
for j in range(-4,5):
    for s in (-1,1):
        u=s*10.922
        v=j*3.067
        plant(*garden_world(u,v),0,real(2.649,4.439),real(1.19,1.67))
        if j%2==1:
            city_lamp(*garden_world(9.69*s,v+1.517),.033,1.603,'classic',power=1.125)
for u in [-8.13,-6.489,6.489,8.13]:
    plant(*garden_world(u,13.316),-.012,real(1.394,2.185),1.314)
for j in range(7):
    b=city_parts()
    b.block(.0,.0,.011,.215,1.355,.031,plaster)
    x=-7.971+.39*j
    for side in (-1,1):
        b.draw('Přechod',*route(x,1.851*side),0,tangent(x))
# Eight-sided lantern roof, gilded crest and curved wrought-iron brackets
# above a low balustrade.
b=city_parts()
lathe(b,0,0,[(.054,2.005),(.124,2.005),(.264,1.843),(.413,1.741),
             (.486,1.692),(.579,1.713)],carve,8,pi/8)
lathe(b,0,0,[(.57,1.723),(.613,1.721)],'b47243',8,pi/8)
for j in range(8):
    a=j*pi/4+pi/8
    x,d=1.524*cos(a),1.524*sin(a)
    lathe(b,x,d,[(.58,.119),(.754,.092),(.799,.063),(2.136,.046),
                 (2.187,.086),(2.287,.106)],teal,7)
    for s in [-1,1]:
        tx,td=1.525*cos(a+pi/4*s),1.525*sin(a+pi/4*s)
        b.tube((x,d,1.797),(.743*x+.257*tx,.743*d+.257*td,2.252),.027,copper,n=4)
        if s>0 and j not in (1,5):
            b.tube((x,d,.979),(tx,td,.979),.039,copper,n=5)
            for i in range(5):
                t=(i+1)/6
                b.vertical(x*(1-t)+tx*t,d*(1-t)+td*t,.597,1.007,.019,iron,n=4)
    b.tube((x,d,2.496),(.354*cos(a),.354*sin(a),3.264),.038,trim,n=5)
lathe(b,0,0,[(2.187,1.947),(2.317,1.977),(2.379,1.741),
             (2.481,1.523),(2.933,.547),(3.279,.342)],teal,8,pi/8)
lathe(b,0,0,[(3.216,.438),(3.264,.431),(3.473,.25),(3.824,.03)],copper,8,pi/8)
lathe(b,0,0,[(3.725,.053),(3.81,.091),(3.886,.035)],gold,8)
lathe(b,0,0,[(1.801,.147),(1.907,.19),(2.03,.123)],opal,8)
b.draw('Hudební altán',*garden,0,.0845)
lamp('Altán',xyz(*garden,1.774),7.141,.539,'ffce7f')
strollers('Pěší',1568,[(*garden_world(u,v),z,n) for u,v,z,n in [
    (-.152,11.237,.086,2),(.472,8.01,.092,1),(.063,5.116,.086,2),(2.196,2.674,.083,3),
    (-3.276,.151,.086,2),(-9.713,6.43,.021,1),(9.623,-1.442,.021,3),
    (-5.763,-5.384,.092,2),(.233,-10.481,.086,1)]],coats,.407)

# Mixed heights and setbacks behind the garden. Lower neighbours stand
# between it and the tram, keeping the roof of the tram in clear view.
blocks=District('Zahrady',1929,.016,spaced_dormers=True)
walks.reserve(*garden,22.418,28.277,.0845,fixed=True)
walks.reserve(.212,-99.646,8.207,104.487,-.041,fixed=True)
walks.reserve(0,-71.713,117.624,6.397,.095,fixed=True)
for side in [-1,1]:
    for i in range(3):
        x=13.839+7.407*i
        for j in range(6):
            u=x*side
            v=11.532-5.531*j
            ox,od=garden_world(u,v)
            n=pick([2,3,3,4]) if i==0 else pick([3,4,4,5])
            if od>route(ox,-6.765)[1] or j==5:
                continue
            w=real(3.74,5.113)
            h=n*real(.859,1.012)
            building(blocks,ox,od,-.234,w,real(3.61,4.997),h+.31,n,pick(hues),pick(tints),
                         .0845+pi/2,style=pick(['hip','gable']),bays=5,dormers=True,chimneys=2,roof_detail=True)
            plant(*garden_world(u+side*2.849,v+.142),-.124,real(2.217,4.619),1.284)
for j in range(3):
    for u in [-21.472,-16.915,-12.15,-8.03,7.616,12.131,16.736,21.811,26.391]:
        d=-51.496-6.833*j+.097*u
        n=pick([3,3,4,5])
        building(blocks,u,d,-.079,3.87,real(3.765,5.651),n*real(.817,1.221),n,
                     pick(hues),pick(tints),.097,style=pick(['gable','hip']),bays=4,
                     dormers=j<2 and (round(u/4)+j)%3!=0,skylights=True,chimneys=2,roof_detail=True)
        for side in [-1,1]:
            plant(u+side*2.163,d+real(2.641,3.13),-.03,real(2.363,5.981),1.196)


# A turning circle below the garden gates. Join the straight kerbs
# to the arc at the mouth, with an opening at the cross street.
b=city_parts()
b.block(0,0,-.026,55.784,48.441,.1,lawn)
b.block(0,0,.01,7.637,104.487,.046,plaster)
turn=48.338
radius=3.325
half=2.70
neck=sqrt(radius**2-half**2)
angle=atan2(neck,half)
junction=(27.933*cos(.095)+.212*sin(.095))/cos(.136)
for s in (-1,1):
    u=s*(half+.068)
    centre_v=junction+u*sin(.136)/cos(.136)
    gap=1.932/cos(.136)
    for low,high in [(-52.244,centre_v-gap),(centre_v+gap,turn-neck)]:
        b.block(u,(low+high)*.5,.064,.151,high-low,.071,sand)
b.block(0,-2.671,.034,2*half,99.146,.034,'Asfalt')
# Continue the carriageway through the two pavements at the junction.
b.block(0,junction,.052,2*half,7.697,.022,'Asfalt')
lathe(b,0,turn,[(.017,radius),(.054,radius)],'Asfalt',72)
arc=[-angle+(pi+2*angle)*i/56 for i in range(57)]
kerb=[(r*cos(t),turn+r*sin(t),z) for t in arc
      for r,z in [(radius-.01,.033),(radius-.01,.103),(radius+.145,.103),(radius+.145,.033)]]
b.add(kerb,[(i,i+1,i+5,i+4) for i in range(len(kerb)-4) if i%4!=3],sand)
lathe(b,0,turn,[(.053,.941),(.117,.941),(.147,.904)],carve,36)
lathe(b,0,turn,[(.143,.781),(.253,.763),(.29,.689)],moss,32)
lathe(b,0,turn,[(.283,.624),(.347,.457),(.373,.173)],'Hortenzie',24)
for j in range(38):
    v=42.792-j*2.47
    if abs(v-junction)>3.211:
        b.block(0,v,.053,.087,1.121,.008,white)
for i in range(8):
    b.block((i-3.5)*.645,44.862,.055,.327,1.24,.006,white)
b.draw('Ground cover • třída',.212,-99.646,0,-.041)
for j in range(17):
    for s in [-1,1]:
        d=-49.632-3.775*j
        x=.212+.041*(d+99.646)+s*3.361
        height=real(3.133,5.461)
        if abs(d+71.713-.095*x)>2.32:
            plant(x,d,-.025,height,1.201)
        if j%3==1:
            city_lamp(x,d+.923,.04,1.976,'globe',power=1.69)
        if j in ((2,4,7,11) if s==1 else (1,2,5,8,12)):
            jitter=real(-.883,1.147)
            length=real(1.336,1.516)
            paint=pick(['26567a','e3d0a1','92582e','ab5439','b9d1cc'])
            if j==1:
                # The leading car follows the circular lane past the flowerbed.
                a=2.368
                pos=move(.212,-99.646,-.041,2.13*cos(a),turn+2.13*sin(a))
                saloon('Třída',*pos,.054-tyre_offset(length),length,a+pi/2-.041,paint)
            else:
                v=min(42.444,d+99.646+jitter)
                pos=move(.212,-99.646,-.041,s*1.334,v)
                saloon('Třída',*pos,.051-tyre_offset(length),length,s*pi/2-.041,paint)
        if j>=10:
            for step in range(4):
                plant(x+s*(step+1)*3.531,d+real(-1.338,1.346),-.038,real(3.051,6.876),
                          real(1.138,1.647))
for u in [-39.626,-34.595,-29.377,-25.014,-20.711]:
    x,d=route(u,6.674)
    w=real(3.644,4.431)
    building(blocks,x,d,-.121,w,3.134,real(2.868,3.743),4,pick(hues),pick(tints),
                 tangent(u),style='hip',dormers=True)
    plant(*route(u,4.871),0,real(3.374,4.486),1.536)
for i in range(32):
    u=real(-38.926,-19.743)
    d=real(route(u,11.632)[1],-5.733)
    plant(u,d,-.071,real(2.797,5.287),1.311)

group('21  •  Osvětlení')
for s in [-1,1]:
    for x,y,h,u,v,z,w,p,colour in [
            (-2.471,3.313,1.142,-2.734,1.964,2.84,.879,11.72,'ffb964'),
            (-3.927,3.113,2.965,-3.124,1.761,5.438,.843,12.61,'ffcd7d'),
            (1.644,3.609,1.438,.047,2.084,4.476,.89,18.373,'ffe6aa'),
            (3.662,2.691,.556,2.367,1.472,2.538,.68,9.76,'ffd477'),
            (-1.994,2.221,4.423,.176,2.121,5.746,.691,15.67,'ffd491'),
            (1.83,1.72,5.341,.013,2.158,6.543,.622,9.811,'ffe4a6')]:
        lamp('Petrov',xyz(*petrov(x,s*y),court+h),p*2.124,w,colour,xyz(*petrov(u,v*s),court+z))
    lamp('Špilberk',xyz(*move(*keep,ka,s*2.387,-3.741),4.712),24.274,.696,'ffb858',
         xyz(*move(*keep,ka,s*2.184,-1.938),5.617))
    lamp('Obelisk',xyz(-8.583+s*1.251,-7.683,2.724),12.193,.483,'ffb760',xyz(-8.583,-6.523,4.737))
    lamp('Radnice',xyz(10.774+s*1.453,14.657,4.816),13.653,.652,'ffc678',xyz(10.774,15.328,6.73))
for x,d in [(-10.013,-6.841),(-1.621,-8.883),(2.723,-7.826),(6.213,-5.428)]:
    lamp('Hradby',xyz(x,d-1.013,1.657),7.217,.641,'ffba66',xyz(x,d+.231,3.469))
for j in range(-4,5):
    x=j*6.083+4.946
    lamp('Nádražní',xyz(*route(x,2.073),1.716),3.151,.366,'ffcb73',
         xyz(*route(x,.34),.017))
for x in [-2.477,1.376]:
    lamp('Vozy',xyz(*route(x,-.161),.633),1.138,.651,'ffbe60',xyz(*route(x,1.077),.096))


group('22  •  Městské bloky')
# Corner plots and a cross street continue beyond the garden in wide
# views. A second avenue under the canopy cuts across the long block.
b=city_parts()
b.block(0,0,.019,117.624,6.391,.071,plaster)
b.block(0,0,.043,117.624,3.814,.059,'Asfalt')
for j in range(-25,26):
    if abs(1.937*j-1.37)>3.1:
        b.block(1.937*j,0,.075,.744,.067,.008,light)
b.draw('Ground cover • křižovatka',0,-71.713,0,.095)
for s in [-1,1]:
    for i in range(4):
        x=s*(7.687+i*5.588)
        d=-78.604+.101*x
        building(blocks,x,d,-.166,4.891,5.993,real(2.814,5.681),4,pick(hues),pick(tints),
                     .097,style='hip',bays=5,dormers=i%2==0,skylights=True,chimneys=2,roof_detail=True)
    for i in range(3):
        for j in range(5):
            x=s*real(30.791,31.182)+s*j*5.892
            d=-62.331+i*8.389+real(-.894,.897)
            building(blocks,x,d,-.164,real(4.113,5.036),real(4.373,5.735),
                         real(2.915,5.764),4,pick(hues),pick(tints),.138,
                         style=pick(['hip','gable']),bays=4)
    for i in range(12):
        x=s*(5.319+i*3.336)
        d=-71.713+.095*x
        if i%3==1:
            length=real(1.052,1.36)
            saloon('Křižovatka',x,d+s*.796,.0725-tyre_offset(length),length,
                   .095+(pi if s>0 else 0),pick(['941726','1c3763','ffaf21','dedcdf']))
        for side in [-1,1]:
            plant(x,d+side*2.67,.026,real(2.773,5.42),real(1.329,1.748))
        if i%2==0:
            city_lamp(x+1.135,d-2.281,.033,1.733,'globe',power=1.286)
    for j in range(13):
        x=s*real(23.337,34.413)
        d=real(-36.371,-11.133)
        if abs(route(x)[1]-d)>4.52:
            plant(x,d,.01,real(2.277,4.711),1.454)
b=city_parts()
b.block(0,0,-.04,20.772,3.384,.089,lawn)
b.block(0,0,-.01,15.563,1.682,.074,path)
for s in [-1,1]:
    b.block(5.728*s,0,.113,4.587,1.213,.193,moss)
    b.block(5.728*s,.02,.217,4.454,.685,.087,'Hortenzie')
    for j in range(4):
        city_planter(*garden_world(s*(4.097+j*1.132),15.766),.243,
                     .983,.543,.137,'stone',.0845)
b.draw('Ground cover • květiny',*garden_world(0,15.766),0,.0845)
for j in range(5):
    u=2.86+j*1.891
    x,d=u,-9.901+.113*u
    z=slope(x,d)
    if z>-.04:
        plant(x,d,z-.104,real(.716,1.173),1.614)


for u in [-8.46,8.46]:
    for v in [-10.127,10.127]:
        city_lamp(*garden_world(u,v),.093,1.476,'globe',power=2.567)
for j in range(10):
    d=-51.414-j*5.886
    x=.212+.041*(d+99.646)
    s=(-1)**j
    lamp('Alej',xyz(x+s*2.791,d,1.886),6.794,.625,'ffb478',xyz(x+s*.473,d-.721,.051))
for u in [-11.561,11.436]:
    lamp('Terasové zahrady',xyz(*garden_world(u,2.414),1.243),12.24,.929,'ffb265',
         xyz(*garden_world(u*1.317,3.428),1.516))



# Test the whole street plan, including the houses placed after the
# park. Tree roots need room at the kerb, even where crowns can touch.
group('23  •  Aleje')
trunks = Plots()
for x,d,z,h,spread in planting:
    size=max(.331,.109*h)
    if plots.fits(x,d,size,size) and trunks.reserve(x,d,size,size):
        city_tree(x,d,z,h,spread,twigs=False,blocks=plots)

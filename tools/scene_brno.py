"""Brno • Petrov, Denis Gardens and the curve below the rock.

The twin steeples open out on either side of the presbytery, the taller
ridge of the nave rising behind them. The gardens descend towards the
tramway. Behind the rock the town spreads north to the forests, from
Špilberk on the left to the quarry of Hády on the right.

In front, a sloping park is celebrating the young wine. A cimbalom band plays
on a small stage, dancers in folk dress hold the ribbons of a maypole, and
guests sit at long tables under strings of bulbs. Striped stalls line the
gravel walks, vines climb the sunny flank of the rock, and a tram winds up a
narrow street from the south to its stop. The rose garden keeps the old iron
pavilion. The feast, the walks, the vineyard, the press houses and the course
of the street are invented.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from civic import arch, archivolt, frieze, lathe, polygon, ribbed_roof, rings, strollers
from city_districts import District
from city_plots import Plots, fit_plot
from hillside import Batch, TreeSpan, aim_camera, camera, foliage, leaves
from model_layers import TREE_ROWS

# Lower the sightline across the festival so both crosses clear the far
# towers while the tram and its whole bend still fit above the chart.
distance,pitch,focus=235.,6.92,5.09
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,480)
sc['orbit_target']=tuple(xyz(0,0,focus))
import backdrop as bd  # reads the camera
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
        ('Růže','b53b2c','773454',.281,.341,.63),
        ('Kůr','e7a45d','643920',.249,.373,1.23),
        ('Varhany','ffad49','974320',.268,.258,1.73),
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
        # Tiny coloured lights between the lead bars of the choir windows.
        # Keep the heavy stone tracery legible after the atlas is reduced.
        if h>1.5 and n>1:
            for t,colour in ((.219,amber),(.514,rose),(.845,ochre)):
                q=z+t*low
                r=.335*step
                b.face([(x0,y-.037,q-r*1.6),(x0+r,y-.037,q),
                        (x0,y-.037,q+r*1.6),(x0-r,y-.037,q)],colour)
        if j:
            b.block(x0-step*.499,y-.047,z+low*.5,.024,.045,low,sand)
    if fine:
        for t in [.348,.689]:
            b.block(x,y-.049,z+low*t,.853*w,.033,.019,umber)
        if n>1:
            puncture(b,x,y-.05,z+h-w*.325,w*.141,amber if rand()<.47 else rose)
            for s in [-1,1]:
                b.tube((x+s*w*.322,y-.051,z+low),(x,y-.054,z+low+.188*w),
                       .017,carve,n=5)
    b.block(x,y-.049,z-.029,w+.102,.158,.067,carve)


def puncture(b,x,y,z,r,m):
    b.tube((x,y,z),(x,y-.026,z),r,m,n=12)
    archivolt(b,x,y-.054,z,r,r,.027,.083,sand,11,0,tau)


def gold_cross(b,x,y,z,scale):
    s=scale
    lathe(b,x,y,[(z-.031*s,.037*s),(z+.063*s,.121*s),(z+.137*s,.077*s),
                 (z+.181*s,.034*s),(z+.519*s,.029*s)],gold,8)
    b.block(x,y,z+.386*s,.354*s,.056*s,.068*s,gold)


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
        puncture(b,0,-.828,6.543,.166,amber)
        for v in (-1,1):
            b.tube((-.105,-.869,6.543+v*.105),(.105,-.869,6.543-v*.105),.022,carve,n=5)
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


brink=np.array([route(k*.25,-4.39) for k in range(-256,257)]).T


def kerb(x):
    """Where the pavement on our side of the tram street ends and the park begins."""
    return float(np.interp(x,*brink))


def street_level(i,j):
    x=2.259*(i-37)
    d=kerb(x)-.02+(22.82-kerb(x))*j/44
    return xyz(x,d,ground(x,d))


grid_mesh('Road bed',74,44,street_level,'Písek')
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
surface('Asfalt','968a7d',.8,texture=('716a69',(6.375,3.134,2.624),.012))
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
def tatra(cab):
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
            if d<0:                                      # the parts on the middle line, only once
                b.block(s*1.824,.002,.635,.059,.03,.289,ivory)
                b.block(s*1.799,0,.247,.137,.54,.099,iron)
            b.tube((s*1.785,d*.157,.36),(s*1.866,d*.157,.36),.051,
                   'Reflektor' if s==1 and cab else 'Koncové světlo',n=8)
    b.block(1.842,0,.742,.029,.244,.096,opal)
    for s in [-.14,.14]:
        b.tube((-.457,s,.91),(-1.058,s,1.165),.022,iron,n=4)
        b.tube((-1.058,s,1.165),(-.494,s,1.434),.017,iron,n=4)
    b.block(-.494,0,1.434,.067,.596,.032,iron)
    return b


for x,cab in ((1.178,True),(-2.65,False)):
    tatra(cab).draw('Šalina T3',*route(x,.496),.001,tangent(x))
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
for _ in range(8):
    # The street is closed to cars for the feast. They still draw their lots, so that the town behind stays as it was.
    real(1.046,1.304), pick(range(6))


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
# The town goes on behind these rows, down to the edge of the Vranov forests.
north=bd.City('Brno',1243,near=21.5,far=97.5,top=.4425,level=-.08,turn=.31,shrink=.4,
              cell=(10.2,8.6),storey=.64,pitch=.44,street=.6,warp=.16,haze=(.05,.47),start=17)
north.plots=plots
# Leave the tower and the fortified hillside visible between the houses.
keep=(-11.25,21.2)
ka=-.327
plots.reserve(*keep,16.854,10.188,ka,fixed=True)
plots.reserve(-3.2,16.6,13.4,6.4,fixed=True)
plots.reserve(10.774,15.328,2.16,2.16,fixed=True)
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
        look=dict(wall=pick(hues),roof=pick(tints),
                  style=pick(['hip','gable','hip','hip','gable','front']),
                  dormers=(j<3 and rand()<.473),bays=pick([4,5,6]))
        tree=(real(2.512,4.714),1.231) if j<6 and rand()<.327 else None
        if j>3:
            # The four rows farther back have made way for the town. They still
            # draw their lots, so that every plant and car in front stays put.
            continue
        building(layer,u,y,ground(u,y)-.246,width,depth,h+.205,floors,
                 angle=rot,chimneys=1,roof_detail=j<3,**look)
        if tree:
            plant(u-.291*w,y-.5*s-.437,ground(u,y)-.111,*tree)
# Green lanterns crown Old Town Hall.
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
# Floodlights need stone without a glow of its own.
for name,hi,lo in [('Radniční omítka','edd5ad','cea982'),('Radniční štuk','fff0d5','ecddbd'),
                   ('Radniční kámen','efce9f','bc946b')]:
    surface(name,hi,.83,0,(lo,(4.287,4.821,5.891),.016))
paints={plaster:'Radniční omítka',white:'Radniční štuk',light:'f7e0b9',carve:'Radniční kámen',
        sand:'d4b18a',shade:'smoke'}
b.slots={paints.get(m,m):i for m,i in b.slots.items()}
bd.put(b,'Stará radnice',x,d,0,.256,haze=.09,flood=.42)


group('19  •  Špilberk')
# Planted escarpment below the fortress. The open southward face of
# the fort is seen across the gap above the little colonnade. The hill
# falls away gently to the west, where Yellow Hill joins it.
drawn=4.437
hilltop=6.05


def mound(x,y):
    u,v=move(0,0,-ka,x-keep[0],y-keep[1])
    r=hypot(max(0.,u-2.871,-.58*(u+2.871)),max(0.,abs(v)-1.394))
    return hilltop-.6*r+.214*sin(x*.826)*sin(y*.639)


def park(x,y):
    return max(min(-.381,north.ground(x,y)-.3),mound(x,y))


surface('Hradní park','7d8742',.87,texture=('4a5c31',(.96,.77,1.12),.03))
barok=District('Špilberk',1724,.156)
grid_mesh('Castle hill',116,72,
          lambda i,j:xyz(.426*i-43.6,.401*j+7.125,park(i*.426-43.6,j*.401+7.125)),
          barok.tone('Hradní park'))
before=set(sc.objects)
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
# Set the finished fortress down on its hill, a little smaller than drawn.
near,far=xyz(*keep,drawn),xyz(*keep,hilltop)
for ob in set(sc.objects)-before:
    ob.location=far+(ob.location-near)*.9
    ob.scale=(.9,.9,.9)
for i in range(74):
    x,d=real(-20.955,-1.395),real(9.749,19.072)
    u,v=move(0,0,-ka,x-keep[0],d-keep[1])
    if abs(u)<6.484 and abs(v)<4.627:
        continue
    plant(x,d,max(-.083,park(x,d)-.138),real(1.37,2.747),real(1.157,1.676))
# More trees all the way round, the leafier ones in front of the walls.
grove=Random(1277)
for i in range(780):
    x,d=grove.uniform(-38,3),grove.uniform(11,34)
    u,v=move(0,0,-ka,x-keep[0],d-keep[1])
    z=mound(x,d)
    if z<max(.35,north.ground(x,d)+.2) or (abs(u)<6.6 and abs(v)<4.7):
        continue
    if v<0 and u>-13:
        if i%2==0:
            plant(x,d,z-.14,grove.uniform(1.5,2.9),grove.uniform(1.15,1.6))
    else:
        north.tree(x,d,grove.uniform(.3,.62),z-.1)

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
            b.block(x,s*.458,z*.5+.097,.147,.087,z+.194,tan)
    b.draw('Schodiště',-18.021+j*2.205,-9.677+.154*j,.01+1.227*j,.069)


group('20  •  Park pod Petrovem')
# Below the tram street the town opens out into a sloping park. A narrow street with the
# tram to the south winds down through it, and gravel walks lead round the lawns.
for name,hi,lo,size,bump in [
        ('Louka','98b551','74913f',(.374,.361,.567),.013),('Posečená tráva','a5bf5d','8aaa4d',(.7,.4,.6),.01),
        ('Vysoká tráva','87a348','66843b',(1.4,1.1,.9),.03),('Pěšina','e0c8a2','bda47d',(8,7,3),.018),
        ('Obruba','eae0cf','cbbfa9',(4,4,4),.01),('Písek na hraní','ecd9ad','d2b885',(5,5,3),.01),
        ('Záhonová zem','8a6146','6d4a36',(5,5,5),.02)]:
    surface(name,hi,.85,texture=(lo,size,bump))
city_paving(surface('Žulové kostky','cbbfae',.84,texture=('a5998c',(3.1,2.7,1.9),.012)),.34,.22)
lawn,path='Louka','Pěšina'


def smooth(u):
    u=min(1.,max(0.,u))
    return u*u*(3-2*u)


def fall_line(x,d):
    """The park falls towards the viewer in long, soft waves."""
    fall=max(0.,kerb(x)-d)
    wave=.3*sin(.23*x+.13*d)+.22*sin(.27*d-.09*x)+.045*sin(.8*d-.6*x)
    return -.046-.05*fall*smooth(fall/9)+wave*smooth((fall-4)/9)


stage,maypole,playground,roses,cellars=(-9.2,-23.6),(-5.4,-30.4),(-11.6,-64.2),(13.2,-61.8),(6.6,-80.4)
# Level ground for the places, the park round them follows the slope.
flat=[(*p,r,fall_line(*p)) for p,r in ((stage,2.6),(maypole,3.),(playground,3.6),(roses,5.8),(cellars,2.6))]


def park(x,d):
    z=fall_line(x,d)
    for a,b,r,h in flat:
        z+=(h-z)*smooth((r+2.4-hypot(x-a,d-b))/2.4)
    return z


def turf(i,j):
    t=j/128
    x=(i/58-1)*(47-17*t)
    d=kerb(x)+.4-(kerb(x)+113.4)*t
    return xyz(x,d,park(x,d)-.03*(j==0))


grid_mesh('Bank',116,128,turf,lawn)


def curve(points,step=.5):
    """A smooth line through the points, as (x, d, direction)."""
    ends=[points[0],*points,points[-1]]
    line=[]
    for a,b,c,e in zip(ends,ends[1:],ends[2:],ends[3:]):
        n=max(2,round(hypot(c[0]-b[0],c[1]-b[1])/step))
        for k in range(n):
            t=k/n
            line.append([.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e)])
    line.append(points[-1])
    return [(x,d,atan2(q[1]-p[1],q[0]-p[0])) for (x,d),p,q in zip(line,line[:1]+line,line[1:]+line[-1:])]


def band(b,line,o0,o1,lift,m,cells=1):
    """Paving between two offsets from a line, to the right of its direction. It follows the ground."""
    n=cells+1
    vs=[]
    for x,d,a in line:
        for k in range(n):
            o=o0+(o1-o0)*k/cells
            X,D=x+o*sin(a),d-o*cos(a)
            vs.append((X,D,park(X,D)+(lift(D) if callable(lift) else lift)))
    b.add(vs,[(i*n+k,i*n+k+1,i*n+k+1+n,i*n+k+n) for i in range(len(line)-1) for k in range(cells)],m)


def disc(b,x,d,r,lift,m,r0=0.,stretch=1.,turn=0.,rough=0.,n=44):
    """A round or oval patch that follows the ground."""
    vs=[]
    for j in range(6):
        q=r0+(r-r0)*j/5
        for i in range(n):
            a=i*tau/n
            k=q*(1+rough*(sin(3*a+x)+.6*sin(5*a+d)))
            u,v=k*stretch*cos(a),k*sin(a)
            X,D=x+u*cos(turn)-v*sin(turn),d+u*sin(turn)+v*cos(turn)
            vs.append((X,D,park(X,D)+lift))
    b.add(vs,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(5) for i in range(n)],m)


south=curve([(-17.,-112.),(-12.5,-100.),(-8.6,-90.),(-4.,-80.),(1.2,-70.),(4.9,-61.),(6.9,-52.),(6.6,-44.),
             (4.4,-36.),(1.9,-29.),(.2,-23.),(-.6,-18.),(-.9,-14.2)])
south_x,south_d,south_a=np.array(south).T


def by(o,d):
    """A place o metres to the right of the middle of the tram street, and the way the street runs up to the town."""
    x,a=(float(np.interp(d,south_d,v)) for v in (south_x,south_a))
    return x+o*sin(a),d-o*cos(a),a


half=1.72
walks_=[curve(p) for p in (
    [(-11.2,-28.2),(-16.6,-31.6),(-20.4,-37.6),(-20.9,-45.),(-17.6,-51.),(-11.5,-54.4),(-4.5,-56.),(1.4,-58.8),(4.4,-62.2)],
    [(1.6,-22.6),(7.,-21.8),(13.,-23.),(17.6,-27.4),(19.2,-34.),(18.2,-42.),(14.4,-48.),(7.6,-51.2)],
    [(-17.6,-51.),(-18.6,-58.),(-17.2,-66.),(-12.4,-73.),(-4.2,-78.8)],
    [(6.6,-53.6),(10.6,-55.),(13.2,-57.),(13.2,-66.6),(10.4,-73.),(4.,-77.),(-3.,-79.4)],
    [(18.8,-61.8),(23.,-63.),(28.,-66.)],
    [(4.,-77.),(7.6,-83.4),(8.6,-92.),(6.,-104.)],
    [(-.2,-28.2),(-3.4,-29.4)])]
b=city_parts()
for k,(x,d,r,s,t,m) in enumerate(((-3.,-42.,4.4,1.3,.5,'Posečená tráva'),(-13.4,-41.,5.6,1.25,-.1,'Posečená tráva'),(12.6,-34.6,5.4,.9,.4,'Posečená tráva'),
                    (-8.6,-84.6,4.4,1.2,.9,'Vysoká tráva'),(5.4,-69.4,4.,1.1,.9,'Posečená tráva'),(-1.6,-66.4,3.4,1.2,.8,'Posečená tráva'),
                    (-22.6,-55.6,3.4,.8,.2,'Vysoká tráva'),(18.6,-74.6,4.,1.2,.3,'Vysoká tráva'),(-9.6,-96.,4.6,1.4,.6,'Posečená tráva'),
                    (10.6,-44.6,2.6,1.5,-.7,'Vysoká tráva'))):
    disc(b,x,d,r,.01+.004*(k%4),m,0.,s,t,.05)
for line,w in zip(walks_,(1.15,1.1,.8,.8,.7,.75,.9)):
    band(b,line,-w,w,.034,path,4)
disc(b,-6.9,-28.6,5.2,.036,path,stretch=1.04)
# Grass in front of the houses across the street.
for k,(x,d,r,s,t) in enumerate(((-31.,-13.,9.,1.7,.62),(-19.5,-8.4,5.4,1.3,.5),(17.4,-3.4,2.6,3.2,.1),(30.,-1.6,2.4,2.6,.12))):
    disc(b,x,d,r,.018+.006*k,lawn,0.,s,t,.04)
# The setts of the tram street run out over the pavement at its upper end.
over=lambda d: .044+.09*smooth((d+19.)/1.3)
band(b,south,-half,half,over,'Žulové kostky',6)
for s in (-1,1):
    band(b,[p for p in south if p[1]<-17.2],s*half,s*(half+.17),over,'Obruba')
    for u in (-1,1):                                     # rails, let into the setts
        o=s*.496+u*.183
        band(b,south,o-.045,o+.045,lambda d: over(d)+.005,iron)
        band(b,south,o-.021,o+.021,lambda d: over(d)+.01,'Koleje')
b.draw('Ground cover • Nové sady',0,0,0)


group('21  •  Slavnost mladého vína')
# People and furniture of the feast. An adult stands half a metre tall, like the tram's passengers.
crowd=Random(1645)
H=.5
SKIN=['a36643','c1845a','ebad87','875644','dca07a']
HAIR=['49342a','322a23','c9a279','6b4a30','8f8a84']
TOPS=['f4efe2','e9e4da','d3dfe6','8fb0c6','456981','b3383a','e58a9a','efbb68','f0d9a8','7d5a8c','3e7d68','d2603f','6fa3a8','9c1323']
TROUSERS=['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
RUGS=[('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('6a8f4f','f4ecd2'),('b65a7a','f6e2d8')]
CLOTHS=[('c23b3a','f8ecd6'),('2f5f9a','f4ead8'),('2f6b52','f6efdc'),('e2a53a','fff3d8'),('8d3a4c','f6e6e0'),('e1713a','fbefd9')]
snow,cream,black,gilt='f7f3ea','fbf3e2','23252c','e2b24a'
# Legs, trunk and arms in units of the body's height, looking along x.
POSES={
    'stand':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'walk':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'point':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.2,.14,.72)]),
    'reach':([(0,.05,.48),(0,.07,0)],(0,.46,.02,.81),[(0,.13,.79),(.12,.12,1.08)]),
    'blow':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.17,.07,.83)]),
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

    def add(self,vs,fs,m):
        x,y,z=self.o
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def near(f,x,d,w=0.,a=0.):
    """A frame for furniture, which is drawn for people .375 m tall."""
    return Corner(f,x,d,w,a,H/.375/getattr(f,'size',1.))


def on(x,d,lift=.03):
    """The height of the ground, with the gravel or the grass on it."""
    return park(x,d)+lift


def person(f,u,v,w=0.,a=0.,pose='stand',h=H,top=None,legs=None,hat=None):
    g=Corner(f,u,v,w,a,h*crowd.uniform(.93,1.07)/getattr(f,'size',1.))
    leg,(x0,z0,x1,z1),(p,q)=POSES[pose]
    top,legs,skin=top or crowd.choice(TOPS), legs or crowd.choice(TROUSERS), crowd.choice(SKIN)
    for s in (-1,1):
        k=s if pose=='walk' else 1
        for i,j in zip(leg,leg[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,legs,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if pose=='walk' else 1),q[1]*s,q[2]),.03,skin,n=3)
    t, e=Vector((x1-x0,0,z1-z0)).normalized(), Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,top,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,skin,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,hat or crowd.choice(HAIR),.05,n=5)
    return g


def child(f,u,v,w=0.,a=0.,pose='stand'):
    person(f,u,v,w,a,pose,crowd.uniform(.57,.72)*H)


def group_of(f,u,v,w,a,count,spread=.45*H):
    """A few people walking side by side, a child among them now and then."""
    for i in range(count):
        t=(i-(count-1)/2)*spread
        (child if i==2 else person)(f,u-t*sin(a)+crowd.uniform(-.05,.05),v+t*cos(a)+crowd.uniform(-.05,.05),w,
                                      a+crowd.uniform(-.2,.2),'walk')


def chat(f,u,v,w,count,r=.45*H):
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
    g.vertical(-.02,-.03,.014,.1,.018,'4c6b3a',.01,5)


def dog(f,u,v,w=0.,a=0.,m='8a5a34',k=.47*H):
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


def table(f,u,v,w,count=3,cloth=cream,a=0.):
    """A small round table with four chairs and a candle."""
    f.vertical(u,v,w,w+.15,.016,'iron',n=5)
    f.vertical(u,v,w+.145,w+.158,.13,cloth,n=9)
    f.vertical(u+.03,v-.03,w+.158,w+.2,.016,'Lampion',.02,n=5)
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
    g=Corner(f,u,v,w,a,.95*H)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rider:
        person(f,u,v,w,a,'ride')


surface('Lampion','ffe2ae',.3,glow=3.6)


def bulbs(f,p,q,count,sag,r=.034):
    """A string of bulbs that glow at night."""
    last=p
    for k in range(1,count+1):
        t=k/count
        now=tuple(i+(j-i)*t for i,j in zip(p,q))
        now=(*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.007,'iron',n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-1.9*r,.4*r),(now[2]-r,r),(now[2]-.2*r,.4*r)],'Lampion',5)
        last=now


# Limes, chestnuts, poplars and vines: a spray of small leaves at the end of every branch,
# the light ones on top. The last tints are flowers and grapes.
TINTS=['5f9240','86b44e','abcc62','cfe482','4f8a3c','6fa84c','98c263','bcd87c','5c9444','7fb253','a4cb66','c6df86',
       'fbf4e6','d8323c','e8779e','f6cf52','f08a3a','4a3560','8a6aa8','8fbb4c','b4cf5c']
LIME,CHESTNUT,POPLAR,VINE=(0,1,2,3),(4,5,6,7),(8,9,10,11),(0,1,19,20)
WHITE,RED,PINK,YELLOW,ORANGE,GRAPE,VIOLET=range(12,19)


def leaf_tone(tone):
    """Leaves of the near trees let more of the low sun through."""
    m=foliage('Sady • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value=.47
    return m


leafage=Batch([leaf_tone(h) for h in TINTS])
twigs,wood=city_parts(),Random(1137)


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


def broad(x,d,h,tint=LIME,wide=1.,ends=58,n=11,low=.34,z=None):
    """A broad crown of separate clouds on a forked trunk."""
    z=park(x,d) if z is None else z
    row=TreeSpan(x,d,z,leafage,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.45*h),.024*h,'Bark',.015*h,7)
    for j in range(ends):
        t,a=(j+.5)/ends, 2.4*j+wood.uniform(-.2,.2)
        w=wide*h*.32*sin(pi*(.24+.7*t))*(1. if j%3 else .5)*wood.uniform(.9,1.1)
        c=x+w*cos(a),d+w*sin(a),z+h*(low+.04+(.88-low)*t)
        if j%3==1:
            twigs.tube((x,d,z+(low+.05)*h),c,.011*h,'Bark',.003*h,4)
        leafy(xyz(*c),.12*h*wide**.5,.095*h,tint,n,.045*h+.09)
    inner(x,d,z,h,.25*wide,low+.06,.86,80,tint,.052*h)
    row.finish()


def poplar(x,d,h,ends=78,n=10,z=None):
    """A slender Lombardy poplar."""
    z=park(x,d) if z is None else z
    row=TreeSpan(x,d,z,leafage,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.7*h),.0135*h,'Bark',.004*h,5)
    for j in range(ends):
        t,a=(j+.5)/ends,2.4*j+wood.uniform(-.3,.3)
        w=h*(.03+.105*sin(pi*min(1.,.14+.88*t)))*(1. if j%3 else .4)
        leafy(xyz(x+w*cos(a),d+w*sin(a),z+h*(.05+.89*t)),h*.078*(1.15-.5*t),h*.06,POPLAR,n,.3)
    inner(x,d,z,h,.085,.08,.88,120,POPLAR,.036*h)
    row.finish()


def shrub(x,d,r,bloom=None,z=None,tint=CHESTNUT):
    """A round shrub, in flower if bloom names a tint."""
    z=park(x,d) if z is None else z
    row=TreeSpan(x,d,z,leafage)
    for j in range(9):
        a,w=2.4*j, r*.66*sqrt((j+.3)/9)
        leafy(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,8,.1+.14*r)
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


def bed(ring,tones,height,step=.2,z=.01):
    """A flower bed along a line of (x, d, half width), with rows of flowers in one colour each."""
    for a,b in zip(ring,ring[1:]):
        L,t=hypot(b[0]-a[0],b[1]-a[1]),atan2(b[1]-a[1],b[0]-a[0])
        x,d=(a[0]+b[0])/2,(a[1]+b[1])/2
        row=TreeSpan(x,d,park(x,d),leafage)
        n=max(1,round(L/step))
        for i in range(n):
            for j,tone in enumerate(tones):
                s=(i+wood.random())/n
                o=((j+.5)/len(tones)-.5)*2*a[2]+wood.uniform(-.05,.05)
                x,d=a[0]+(b[0]-a[0])*s-o*sin(t),a[1]+(b[1]-a[1])*s+o*cos(t)
                blossom(xyz(x,d,park(x,d)+z),height*wood.uniform(.8,1.15),tone)
        row.finish()


def arc(x,d,r,a0,a1,wide,n=8):
    return [(x+r*cos(a0+(a1-a0)*k/n),d+r*sin(a0+(a1-a0)*k/n),wide) for k in range(n+1)]


def sweep(b,line,w,low,high,m):
    """A wall, hedge or kerb along a line, without overlaps at its joints. low and high are heights above the ground."""
    n=len(line)
    vs=[]
    for i,(x,d) in enumerate(line):
        p,q=line[max(0,i-1)],line[min(n-1,i+1)]
        a=atan2(q[1]-p[1],q[0]-p[0])
        for s,z in ((-1,low),(-1,high),(1,high),(1,low)):
            X,D=x+s*w/2*sin(a),d-s*w/2*cos(a)
            vs.append((X,D,z(x,d) if callable(z) else z))
    fs=[(4*i+k,4*i+(k+1)%4,4*i+4+(k+1)%4,4*i+4+k) for i in range(n-1) for k in range(4)]
    b.add(vs,fs+[(3,2,1,0),(4*n-4,4*n-3,4*n-2,4*n-1)],m)


taken=[]


def free(x,d,r):
    if any(hypot(x-a,d-b)<r+c for a,b,c in taken):
        return False
    taken.append((x,d,r))
    return True


# Vines on low walls climb the sunny flank of the rock, below the ramparts.
def outline(level,a):
    q=13.
    while q>1. and slope(4.8+q*cos(a),1.4+q*sin(a))<level:
        q-=.04
    return 4.8+q*cos(a),1.4+q*sin(a)


flight=radians(-52.)
foot,head=outline(-.1,flight),outline(3.2,flight)


def contour(level):
    """One terrace on either side of the flight of steps."""
    runs=[[],[]]
    for k in range(43):
        a=radians(-104+3*k)
        x,d=outline(level,a)
        run=runs[a>flight]
        if x>3.75 and abs((x-foot[0])*sin(flight)-(d-foot[1])*cos(flight))>.4 and (not run or hypot(x-run[-1][0],d-run[-1][1])>.3):
            run.append((x,d))
    return [r for r in runs if len(r)>1]


def vines(line,height,step=.25):
    """One row of vines on posts, with ripe grapes below the leaves."""
    for k in range(0,len(line)-1,4):
        piece=line[k:k+5]
        mid=piece[len(piece)//2]
        row=TreeSpan(*mid,height(*mid),leafage,twigs)
        for (x,d),(u,v) in zip(piece,piece[1:]):
            n=max(1,round(hypot(u-x,v-d)/step))
            for i in range(n):
                X,D=x+(u-x)*(i+.5)/n,d+(v-d)*(i+.5)/n
                z=height(X,D)
                leafy(xyz(X,D,z+.4),.23,.27,VINE,10,.23)
                if i%2==0:
                    twigs.tube((X,D,z-.05),(X,D,z+.36),.017,'Bark',n=4)
                    for s in (-1,1):
                        p=xyz(X+.07*s,D-.2,z+wood.uniform(.14,.24))
                        leafage.face([p+up*.05,p-xyz(.034,0,0),p-up*.06,p+xyz(.034,0,0)],GRAPE)
        row.finish()
        x,d=piece[0]
        twigs.vertical(x,d,height(x,d)-.05,height(x,d)+.66,.021,'9a7a55',n=5)


b=city_parts()
for level in (.1,.68,1.26,1.84,2.42,2.98):
    for line in contour(level):
        sweep(b,line,.2,level-.34,level+.12,tan)
        sweep(b,line,.27,level+.121,level+.165,light)
        row=[]
        for i,(x,d) in enumerate(line):
            p,q=line[max(0,i-1)],line[min(len(line)-1,i+1)]
            a=atan2(q[1]-p[1],q[0]-p[0])
            row.append((x-.27*sin(a),d+.27*cos(a)))
        vines(row,lambda x,d,h=level: max(h+.04,slope(x,d)))
n=17
for k in range(n):                                       # the steps up to the cathedral
    x,d=(p+(q-p)*(k+.5)/n for p,q in zip(foot,head))
    z=-.05+3.35*(k+1)/n
    c=Corner(b,x,d,z,flight)
    c.block(0,0,-.3,hypot(head[0]-foot[0],head[1]-foot[1])/n+.02,.56,.6,light)
b.draw('Petrov • vinice',0,0,0)
# An old vine covers the foot of the rampart.
wall=[move(-10.173,-5.813,.079,-5.5+.37*k,-3.3-.02*(k%2)) for k in range(31)]
for k in range(0,30,3):
    x,d=wall[k+1]
    row=TreeSpan(x,d,0.,leafage)
    for x,d in wall[k:k+3]:
        z=max(-.05,slope(x,d-.2))
        for j in range(2+(5*k+round(7*x))%4):
            leafy(xyz(x+wood.uniform(-.15,.15),d,z+.2+.3*j),.2,.2,VINE,6,.2)
    row.finish()


# The stage of the cimbalom band, a maypole and the dancers.
def kroj(f,u,v,w,a,woman,m,pose='stand'):
    """Folk dress: wide skirts with white aprons, or red trousers, waistcoat and hat."""
    person(f,u,v,w,a,pose,H,snow,'f2ece0' if woman else crowd.choice(('b3383a','b3383a',black)),'c23b3a' if woman else black)
    g=Corner(f,u,v,w,a,H/getattr(f,'size',1.))
    if woman:
        lathe(g,.01,0,[(.12,.24),(.3,.2),(.5,.11)],m,9)
        g.face([(.262,-.1,.15),(.262,.1,.15),(.135,.07,.5),(.135,-.07,.5)],cream)
    else:
        lathe(g,0,0,[(.95,.15),(.965,.15),(.97,.09),(1.05,.08)],black,8)
        g.face([(-.04,.05,1.),(.0,.06,1.),(-.06,.05,1.22)],'e2b24a')
    g.vertical(0,0,.53,.77,.128,crowd.choice(('24364f','24364f','2f2a33','7a2630')),.143,n=8)


def player(f,u,v,w,a,part):
    k=H/.6/getattr(f,'size',1.)
    g=Corner(f,u,v,w,a,k)
    if part=='cimbál':                                   # the dulcimer on its four legs, struck with two sticks
        person(f,u,v,w,a,'point',H,snow,'b3383a',black)
        g.face([(.2,-.42,.44),(.2,.42,.44),(.62,.56,.4),(.62,-.56,.4)],'e8c890')
        g.face([(.62,-.56,.4),(.62,.56,.4),(.62,.56,.29),(.62,-.56,.29)],'6b3a1f')
        for s in (-1,1):
            g.face([(.2,.42*s,.44),(.62,.56*s,.4),(.62,.56*s,.29),(.2,.42*s,.32)],'6b3a1f')
            for x,y in ((.24,.38),(.58,.5)):
                g.tube((x,y*s,.31),(x,y*s,0),.025,'4a2a18',.018,n=5)
            g.tube((.18,.12*s,.5),(.42,.16*s,.45),.008,cream,n=3)
    elif part=='basa':
        person(f,u,v,w,a,'point',H,snow,'b3383a',black)
        g.tube((.2,0,.07),(.2,0,.27),.13,'7a3f1f',.1,n=9)
        g.tube((.2,0,.27),(.2,0,.45),.08,'7a3f1f',.095,n=9)
        g.tube((.2,0,.45),(.19,0,.78),.017,'2b1a12',n=5)
    elif part=='klarinet':
        person(f,u,v,w,a,'blow',H,snow,'b3383a',black)
        g.tube((.1,0,.52),(.3,0,.36),.014,black,.028,n=6)
    elif part=='zpěv':
        kroj(f,u,v,w,a,True,'c8362f','point')
    else:                                                # fiddles and a viola
        person(f,u,v,w,a,'reach',H,snow,'b3383a',black)
        g.tube((.05,.05,.47),(.24,.12,.46),.036,'8a4522',.014,n=5)
        g.tube((.14,-.1,.44),(.17,.16,.51),.007,'e8d3a8',n=3)
    if part!='zpěv':
        c=Corner(f,u,v,w,a,H/getattr(f,'size',1.))
        c.vertical(0,0,.53,.77,.128,'24364f',.143,n=8)


f=city_parts()
sx,sd=stage
sz=park(sx,sd)
g=Corner(f,sx,sd,sz,.1,.86)
g.block(0,0,.05,4.8,2.6,.66,'8a6a4a')
g.block(0,0,.4,4.9,2.7,.04,'cf9f6b')
for k in range(3):
    g.block(2.55+.2*k,-.5,.13-.05*k,.2,.9,.4-.1*k,'a9825c')
for k in range(20):                                      # bunting on the front of the stage
    u=-2.4+.24*k
    g.face([(u,-1.37,.36),(u+.12,-1.37,.12),(u+.24,-1.37,.36)],('c23b3a',cream,'2f5f9a')[k%3])
g.block(0,1.27,1.2,4.6,.06,1.56,'a77a55')
for u in (-1.5,0,1.5):                                   # painted flowers on the boards
    for k in range(10):
        a=k*tau/10
        p,q=(cos(a),sin(a)),(-sin(a),cos(a))
        g.face([(u+.1*p[0],1.235,1.3+.1*p[1]),(u+.27*p[0]+.08*q[0],1.235,1.3+.27*p[1]+.08*q[1]),(u+.42*p[0],1.235,1.3+.42*p[1]),
                (u+.27*p[0]-.08*q[0],1.235,1.3+.27*p[1]-.08*q[1])],('fbf3e2','c8362f')[k%2])
for s in (-1,1):
    g.vertical(2.3*s,-1.2,.42,2.32,.05,snow,n=8)
    g.vertical(2.3*s,1.18,.42,2.2,.05,snow,n=8)
tent=lambda u: 2.22+.6*cos(pi*u/5.5)
for k in range(14):
    u,U=-2.66+.38*k,-2.66+.38*(k+1)
    m=('c8362f',cream)[k%2]
    g.face([(u,-1.75,tent(u)+.1),(U,-1.75,tent(U)+.1),(U,1.5,tent(U)),(u,1.5,tent(u))],m)
    c=(u+U)/2
    g.face([(u,-1.75,tent(u)+.1),(u,-1.75,tent(u)-.06),(c,-1.75,tent(c)-.13),(U,-1.75,tent(U)-.06),(U,-1.75,tent(U)+.1)],m)
    lathe(g,U,-1.78,[(tent(U)-.16,.016),(tent(U)-.11,.05),(tent(U)-.05,.016)],'Lampion',6)
for part,u,v,a in (('housle',-1.1,-.6,-1.3),('housle',-1.75,-.25,-1.1),('housle',-.95,.35,-1.4),('cimbál',0,.45,-pi/2),
                   ('klarinet',1.05,-.55,-1.8),('basa',1.7,.05,-1.9),('zpěv',-.4,-.95,-1.5),('zpěv',.42,-.98,-1.7),
                   ('housle',-1.95,.55,-1.2),('zpěv',-1.45,-1.,-1.3),('klarinet',1.95,-.7,-2.),('basa',1.15,.75,-1.7)):
    player(g,u,v,.42,a,part)
f.draw('Pódium • cimbálová muzika',0,0,0)

f=city_parts()
mx,md=maypole
mz=park(mx,md)+.036
top=mz+6.7
f.tube((mx,md,mz-.3),(mx,md,top),.082,'efe0c4',.05,10)
for k in range(66):                                      # a red ribbon wound round the pole
    a,b_=k*.62,(k+1)*.62
    z,Z=mz+.3+.094*k,mz+.3+.094*(k+1)
    r=.09-.0047*(z-mz)
    f.face([(mx+r*cos(a),md+r*sin(a),z),(mx+r*cos(b_),md+r*sin(b_),Z),(mx+r*cos(b_),md+r*sin(b_),Z+.2),(mx+r*cos(a),md+r*sin(a),z+.2)],'c8362f')
wz=mz+5.7
row=TreeSpan(mx,md,mz,leafage)
for k in range(20):                                      # the wreath, and a young birch at the top
    a,A=k*tau/20,(k+1)*tau/20
    f.tube((mx+.52*cos(a),md+.52*sin(a),wz),(mx+.52*cos(A),md+.52*sin(A),wz),.075,'4f8a3c',n=6)
    p=xyz(mx+.6*cos(a),md+.6*sin(a),wz+.03*(k%3))
    leafage.face([p-xyz(.07,0,0),p-up*.07,p+xyz(.07,0,0),p+up*.07],(RED,WHITE,YELLOW,PINK)[k%4])
for k in range(4):
    a=k*pi/2+.4
    f.tube((mx+.46*cos(a),md+.46*sin(a),wz),(mx,md,wz+.7),.014,'c8362f',n=3)
for k in range(12):
    t=k/11
    leafy(xyz(mx+.17*(1-t)*cos(2.4*k),md+.17*(1-t)*sin(2.4*k),top-.1+.95*t),.24*(1.15-.8*t),.16,LIME,9,.17)
row.finish()
f.tube((mx,md,top-.05),(mx,md,top+.8),.03,'Bark',.01,5)
for k in range(12):                                      # ribbons from the wreath down to the dancers
    a=k*tau/12+.12
    x,d=mx+2.45*cos(a),md+2.45*sin(a)
    kroj(f,x,d,mz,a+pi/2+.5,k%2==0,('2f5f9a','c8362f','2f6b52','e2a53a','8d3a4c','c8362f')[k//2],'reach')
    f.tube((mx+.4*cos(a),md+.4*sin(a),wz-.03),(x-.05*cos(a),d-.05*sin(a),mz+.54),.027,('c8362f',snow,'2f6fa8','f2c14e')[k%4],n=3)
taken+=[(sx,sd,2.9),(mx,md,3.2)]
for k in range(90):                                      # the audience leaves the view of the dance open
    a=crowd.uniform(-.55,pi+.55)
    q=crowd.uniform(3.3,4.9)
    x,d=mx+q*cos(a)*1.05,md+q*sin(a)
    if d>sd-1.9 and abs(x-sx)<3. or not free(x,d,.2):
        continue
    (child if k%5==2 else person)(f,x,d,on(x,d,.036),a+pi+crowd.uniform(-.4,.4),crowd.choice(('stand','stand','stand','point')))
for k in range(9):                                       # children sit in front
    a=-2.7+.27*k
    child(f,mx+3.3*cos(a),md+3.3*sin(a),on(mx+3.3*cos(a),md+3.3*sin(a),.036),a+pi,'sit')


def cask(f,x,d,z,a,l=.62,r=.25,m='a8703c'):
    """A lying barrel with iron hoops and a tap."""
    g=Corner(f,x,d,z+r+.06,a)
    for s in (-1,1):
        g.tube((0,0,0),(s*l/2,0,0),r,m,.8*r,n=12)
        g.tube((s*.16*l,0,0),(s*.22*l,0,0),1.01*r,'3a3a3e',.985*r,n=12)
        g.tube((s*.41*l,0,0),(s*.47*l,0,0),.885*r,'3a3a3e',.855*r,n=12)
        g.block(s*.3*l,0,-r-.0,.07,1.5*r,.12,'6b4a30')
    g.tube((-l/2,0,-.55*r),(-l/2-.09,0,-.55*r),.016,gilt,n=5)


# Friends stand round upturned casks with a glass of the new wine.
for x,d,n in ((-1.2,-36.2,3),(-4.4,-37.4,4),(-2.2,-39.4,4),(-5.2,-40.4,3),(-.4,-41.6,4),(-3.4,-42.8,3),(.6,-38.4,3),(-14.2,-32.6,4),(-8.6,-34.2,0)):
    if not n or not free(x,d,.75):
        continue
    z=on(x,d,0.)
    for z0,z1,r,R in ((0,.2,.15,.185),(.2,.4,.185,.15)):
        f.vertical(x,d,z+z0,z+z1,r,'a8703c',R,10)
    f.vertical(x,d,z+.4,z+.415,.2,'c99a62',n=10)
    for k in range(3):
        f.vertical(x+.1*cos(2.1*k),d+.1*sin(2.1*k),z+.415,z+.48,.017,('ead98f','a33a3f','4c6b3a')[k],.022,5)
    for k in range(n):
        a=k*tau/n+x
        person(f,x+.36*cos(a),d+.36*sin(a),z,a+pi+crowd.uniform(-.2,.2),crowd.choice(('point','stand','point')))

# A farm wagon has brought the casks.
x,d=-11.4,-31.8
g=Corner(f,x,d,on(x,d,.03),.35)
g.block(0,0,.3,1.9,.62,.05,'8a5f3c')
for s in (-1,1):
    g.block(0,.33*s,.4,1.9,.03,.16,'9b6b42')
    for u in (-.62,.62):
        g.tube((u,.4*s-.02,.2),(u,.4*s+.02,.2),.2,'5d3f28',n=12)
        g.tube((u,.4*s-.03,.2),(u,.4*s+.03,.2),.05,'c23b3a',n=8)
g.tube((.95,0,.28),(1.75,0,.12),.03,'5d3f28',n=5)
for u in (-.6,0,.6):
    cask(g,u,0,.32,pi/2,.6,.24)
taken.append((x,d,1.2))
f.draw('Májka • tanečníci',0,0,0)
lamp('Pódium',xyz(sx+.1,sd-.9,sz+2.1),64,.35,'ffd098',xyz(sx,sd+.3,sz+.7))
lamp('Májka',xyz(mx+1.,md-3.4,mz+2.6),70,.4,'ffcf95',xyz(mx,md,mz+.8))


# Long tables under strings of bulbs.
def long_table(f,x,d,a,l,cloth,share=.78):
    g=near(f,x,d,on(x,d,0.),a)
    g.block(0,0,.156,l,.25,.016,cloth)
    g.block(0,0,.1655,.97*l,.07,.004,('c23b3a','2f5f9a','6a8f4f')[round(abs(x)*3)%3])
    for u in (-.38*l,0,.38*l):
        g.block(u,0,.073,.03,.2,.15,'7c5233')
    for s in (-1,1):
        g.block(0,.235*s,.083,l,.08,.014,'8a5a35')
        for u in (-.42*l,.42*l):
            g.block(u,.235*s,.034,.025,.06,.085,'6b4630')
        n=round(l/.155)
        for k in range(n):
            u=-l/2+l*(k+.5)/n+crowd.uniform(-.015,.015)
            g.vertical(u+.03,.085*s,.164,.2,.011,crowd.choice(('ead98f','ead98f','a33a3f','f1e9d0')),.014,5)
            if crowd.random()<share:
                person(g,u,.215*s,0,-s*pi/2+crowd.uniform(-.25,.25),'chair')
    for u in (-.3*l,.02*l,.33*l):
        g.vertical(u,0,.168,.23,.024,('d9b06a','e8e2d0','7a9a55')[round(u*9)%3],.014,6)
    g.vertical(-.13*l,0,.168,.215,.018,'Lampion',.02,n=5)
    g.vertical(.17*l,0,.168,.215,.018,'Lampion',.02,n=5)


f=city_parts()
tables=[(-16.4+3.35*i+.25*j,-36.9-2.05*j+.32*i) for j in range(5) for i in range(3)]
for k,(x,d) in enumerate(tables):
    long_table(f,x,d,.09,1.72,('fbf3e2','f3e3c4','fbf3e2')[k%3])
    taken+=[(x+u,d,.75) for u in (-.7,.7)]
masts=[(-18.6,-35.6),(-13.,-35.),(-7.6,-34.6),(-18.4,-41.4),(-7.,-40.4),(-17.6,-47.2),(-12.2,-46.8),(-6.6,-46.2)]
tops=[]
for x,d in masts:
    z=park(x,d)
    f.vertical(x,d,z-.1,z+2.5,.028,'b08a5e',.02,6)
    tops.append((x,d,z+2.47))
    taken.append((x,d,.2))
for i,j,n in ((0,1,16),(1,2,16),(0,3,17),(3,5,17),(5,6,16),(6,7,16),(2,4,17),(4,7,17),(1,3,20),(1,4,20),(3,6,20),(4,6,20),(3,4,30)):
    bulbs(f,tops[i],tops[j],n,.3)
f.draw('Dlouhé stoly',0,0,0)
lamp('Stoly',xyz(-15.4,-39.4,park(-15.4,-39.4)+2.7),62,.5,'ffc88a')
lamp('Stoly',xyz(-10.4,-42.4,park(-10.4,-42.4)+2.7),62,.5,'ffc88a')


def stall(f,x,d,a,cloth,kind,guests=None):
    """A market stall. Its customers stand on the side of -y."""
    g=Corner(f,x,d,on(x,d),a,H*1.95)
    for u in (-.72,.72):
        for y,h in ((-.36,1.02),(.36,1.18)):
            g.vertical(u,y,-.1,h,.02,snow,n=5)
    n=9
    for i in range(n):
        x0,x1=-.84+1.68*i/n,-.84+1.68*(i+1)/n
        g.face([(x0,-.66,.94),(x1,-.66,.94),(x1,.46,1.24),(x0,.46,1.24)],cloth[i%2])
        g.face([(x0,-.66,.83),(x1,-.66,.83),(x1,-.66,.94),(x0,-.66,.94)],cloth[i%2])
    for u in (-.5,.5):                                   # a paper lantern at either end
        lathe(g,u,-.6,[(.64,.02),(.68,.055),(.75,.055),(.79,.02)],'Lampion',6)
    g.block(0,-.12,.18,1.46,.56,.36,('8a5f3c','5d7a5c','7c3b36')[len(kind)%3])
    g.block(0,-.12,.375,1.54,.64,.03,'f3e6cf')
    g.block(0,.4,.66,1.44,.03,.62,'d9c39c')
    if kind=='burčák':                                   # cloudy young wine in demijohns
        for k in range(6):
            lathe(g,-.6+.24*k,-.05,[(.392,.07),(.42,.1),(.5,.1),(.57,.03),(.64,.025)],('ead98f','ead98f','d98a6a')[k%3],8)
        for k in range(9):
            g.vertical(-.6+.15*k,-.33,.392,.46,.022,('ead98f','f1e9d0')[k%2],.028,5)
        for k in range(7):
            g.vertical(-.54+.18*k,.33,.54,.7,.032,('4c6b3a','2f3d2a')[k%2],.014,6)
    elif kind=='sýry':                                   # cheese and smoked sausages
        for k in range(8):
            g.vertical(-.6+.17*k,-.18+.14*(k%2),.392,.46,.075,('f2cf6a','f7ebc6','e8a94a')[k%3],n=9)
        for k in range(12):
            g.tube((-.62+.11*k,.3,.95),(-.62+.11*k,.3,.72+.04*(k%3)),.02,('8c3a2c','a5502f')[k%2],n=4)
    elif kind=='koláče':                                 # small round cakes with plums and curd
        for k in range(24):
            u,v=-.63+.114*(k%12),-.3+.2*(k//12)
            g.vertical(u,v,.392,.415,.05,'e2b06a',n=8)
            g.vertical(u,v,.415,.421,.032,('5a2f4a','f8f0dc','8c2f33')[k%3],n=7)
    elif kind=='perník':                                 # gingerbread hearts on ribbons
        for k in range(14):
            u,z=-.6+.2*(k%7),.6+.24*(k//7)
            g.face([(u,.375,z-.09),(u+.08,.375,z),(u+.045,.375,z+.055),(u,.375,z+.02),(u-.045,.375,z+.055),(u-.08,.375,z)],('a34a2a','c8362f')[k%2])
        for k in range(8):
            g.block(-.6+.172*k,-.2+.1*(k%2),.415,.12,.1,.05,('a5642c','c8362f','fbf4e6')[k%3])
    else:                                                # painted jugs and plates
        for k in range(12):
            u,v=-.6+.22*(k%6),-.27+.24*(k//6)
            lathe(g,u,v,[(.392,.04),(.44,.07),(.5,.05),(.55,.035),(.57,.045)],('fbf4e6','2f5f9a','c98a4a')[k%3],8)
        for k in range(7):
            g.tube((-.54+.18*k,.37,.7),(-.54+.18*k,.385,.7),.08,('fbf4e6','2f5f9a','e2b24a')[k%3],n=10)
    person(g,crowd.uniform(-.3,.3),.24,0,-pi/2,'stand')
    for u in (-.45,.02,.48)[:guests or crowd.choice((2,3,3))]:
        person(g,u,-.88+crowd.uniform(-.14,.05),0,pi/2+crowd.uniform(-.3,.3),crowd.choice(('stand','point')))
    taken.append((x,d,1.))


f=city_parts()
goods=('burčák','koláče','sýry','keramika','perník')
first,right,low=walks_[0],walks_[1],walks_[3]


def beside(line,k,o):
    """A place o metres to the right of a walk, and the way the walk runs there."""
    x,d,a=line[round(k*(len(line)-1))]
    return x+o*sin(a),d-o*cos(a),a


for k,(t,m,w) in enumerate(((.12,0,0),(.19,3,1),(.26,2,2),(.335,1,4),(.41,5,3),(.48,0,0))):      # round the outside of the left walk
    x,d,a=beside(first,t,1.95)
    stall(f,x,d,a+pi,CLOTHS[m],goods[w])
for k,(t,m,w) in enumerate(((.13,1,0),(.215,0,2),(.3,3,1),(.385,2,4))):                           # below the vineyard, open towards us
    x,d,a=beside(right,t,-1.85)
    stall(f,x,d,a,CLOTHS[m],goods[w])
for k,(t,m,w) in enumerate(((.665,4,3),(.74,0,0),(.815,2,1))):                                    # inside the bend, open towards us
    x,d,a=beside(first,t,-1.85)
    stall(f,x,d,a,CLOTHS[m],goods[w])
for t,s in ((.17,-1),(.6,-1)):
    x,d,a=beside(right,t,1.9*s)
    cask(f,x+.4,d+.5,on(x,d,0.),a,.6,.24)
f.draw('Stánky • mladé víno',0,0,0)
for k,(line,t,o) in enumerate(((first,.2,.4),(first,.4,.4),(right,.17,.2),(right,.34,.2),(first,.74,.2))):
    x,d,_=beside(line,t,o)
    lamp('Stánky',xyz(x,d,on(x,d,1.6)),30,.35,'ffca8c')


# The rose garden with the old iron music pavilion.
x0,d0=roses
z0=park(x0,d0)
b=city_parts()
disc(b,x0,d0,2.9,.04,path)
disc(b,x0,d0,5.6,.041,path,4.55)
for k in range(4):
    a=k*pi/2+pi/4
    band(b,[(x0+q*cos(a),d0+q*sin(a),a) for q in (2.8,3.4,4.,4.6)],-.42,.42,.038,path)
b.draw('Ground cover • růžová zahrada',0,0,0)
b=city_parts()
lathe(b,0,0,[(-.3,2.005),(.124,2.005),(.264,1.843),(.413,1.741),(.486,1.692),(.579,1.713)],carve,8,pi/8)
lathe(b,0,0,[(.57,1.723),(.613,1.721)],'b47243',8,pi/8)
for j in range(8):
    a=j*pi/4+pi/8
    x,d=1.524*cos(a),1.524*sin(a)
    lathe(b,x,d,[(.58,.119),(.754,.092),(.799,.063),(2.136,.046),(2.187,.086),(2.287,.106)],teal,7)
    for s in [-1,1]:
        tx,td=1.525*cos(a+pi/4*s),1.525*sin(a+pi/4*s)
        b.tube((x,d,1.797),(.743*x+.257*tx,.743*d+.257*td,2.252),.027,copper,n=4)
        if s>0 and j not in (1,5):
            b.tube((x,d,.979),(tx,td,.979),.039,copper,n=5)
            for i in range(5):
                t=(i+1)/6
                b.vertical(x*(1-t)+tx*t,d*(1-t)+td*t,.597,1.007,.019,iron,n=4)
    b.tube((x,d,2.496),(.354*cos(a),.354*sin(a),3.264),.038,trim,n=5)
lathe(b,0,0,[(2.187,1.947),(2.317,1.977),(2.379,1.741),(2.481,1.523),(2.933,.547),(3.279,.342)],teal,8,pi/8)
lathe(b,0,0,[(3.216,.438),(3.264,.431),(3.473,.25),(3.824,.03)],copper,8,pi/8)
lathe(b,0,0,[(3.725,.053),(3.81,.091),(3.886,.035)],gold,8)
lathe(b,0,0,[(1.801,.147),(1.907,.19),(2.03,.123)],opal,8)
b.draw('Hudební altán',x0,d0,z0+.04,0)
lamp('Altán',xyz(x0,d0,z0+1.8),24,.5,'ffce7f')
f=city_parts()
for k in range(4):
    a0,a1=k*pi/2-pi/4+.16,k*pi/2+pi/4-.16
    bed(arc(x0,d0,3.35,a0,a1,.34,6),((RED,RED),(PINK,WHITE),(RED,RED),(YELLOW,ORANGE))[k],.34,.19)
    bed(arc(x0,d0,4.12,a0+.03,a1-.03,.3,7),((PINK,WHITE),(RED,RED),(YELLOW,ORANGE),(PINK,WHITE))[k],.32,.19)
for a in (.3,1.3,2.1,2.9,-2.5,-1.9,-1.1,-.4):
    x,d=x0+5.95*cos(a),d0+5.95*sin(a)
    seat(f,x,d,on(x,d,.01),a+pi,crowd.choice((1,2,2)))
for k in range(26):
    a,q=crowd.uniform(-pi,pi),crowd.uniform(4.75,5.4)
    x,d=x0+q*cos(a),d0+q*sin(a)
    if free(x,d,.28):
        group_of(f,x,d,on(x,d,.04),a+crowd.choice((-1,1))*pi/2,crowd.choice((1,2)))
for k in range(5):
    a=k*1.3
    person(f,x0+.8*cos(a),d0+.8*sin(a),z0+.653,a+pi,'stand')
f.draw('Růžová zahrada',0,0,0)
taken.append((x0,d0,6.))


# The playground: a slide, swings, a climbing net and a seesaw.
f=city_parts()
px,pd=playground
pz=park(px,pd)+.04
b=city_parts()
disc(b,px,pd,3.6,.043,'Písek na hraní',stretch=1.1,rough=.03)
b.draw('Ground cover • hřiště',0,0,0)
g=Corner(f,px-1.4,pd+1.,pz,-.5,1.15)
for u in (-.3,.3):
    for v in (-.3,.3):
        g.vertical(u,v,-.1,1.35,.035,'c8362f',n=6)
g.block(0,0,.66,.7,.7,.05,'e2a53a')
for p,q in (((-.43,-.43),(.43,-.43)),((.43,-.43),(.43,.43)),((.43,.43),(-.43,.43)),((-.43,.43),(-.43,-.43))):
    g.face([(*p,1.33),(*q,1.33),(0,0,1.78)],'2f7fb4')
for s in (-1,1):
    g.block(0,.33*s,.84,.6,.03,.26,('f6cf52','3e9a6a')[s>0])
    g.tube((.34,.17*s,.72),(1.5,.17*s,.09),.028,'f6cf52',n=4)
g.face([(.34,-.17,.68),(1.5,-.17,.05),(1.5,.17,.05),(.34,.17,.68)],'d8e2e6')
for k in range(5):
    g.tube((-.34-.07*k,-.16,.58-.13*k),(-.34-.07*k,.16,.58-.13*k),.02,'c8362f',n=4)
child(g,.72,0,.5,0,'sit')
child(g,-.05,.05,.69,0,'stand')
g=Corner(f,px+1.7,pd+.8,pz,.5,1.15)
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
g=Corner(f,px+.4,pd-1.5,pz,.2,1.15)
g.vertical(0,0,-.05,1.55,.04,'39424c',.03,7)
ropes=[(1.05*cos(k*tau/8),1.05*sin(k*tau/8)) for k in range(8)]
for k,(u,v) in enumerate(ropes):
    U,V=ropes[(k+1)%8]
    g.tube((u,v,0),(0,0,1.5),.014,'c8362f',n=3)
    for t in (.25,.5,.75):
        g.tube((u*(1-t),v*(1-t),1.5*t),(U*(1-t),V*(1-t),1.5*t),.01,'c8362f',n=3)
for u,v,w in ((-.5,-.35,.5),(.42,-.42,.42),(.1,-.36,.85)):
    child(g,u,v,w,pi/2,'reach')
g=Corner(f,px-2.2,pd-1.3,pz,-.35,1.15)
g.block(0,0,.13,.14,.2,.26,'2f7fb4')
g.tube((-.75,0,.17),(.75,0,.38),.035,'f6cf52',n=5)
child(g,-.62,0,.2,0,'sit')
child(g,.62,0,.38,pi,'sit')
for k in range(24):
    a,q=crowd.uniform(-pi,pi),crowd.uniform(2.,4.2)
    x,d=px+q*cos(a),pd+q*sin(a)
    (person if q>3.2 else child)(f,x,d,on(x,d,.04),a+pi+crowd.uniform(-.6,.6),crowd.choice(('stand','walk','point','stand')))
for a in (.4,1.6,2.8,-2.6):
    x,d=px+3.95*cos(a),pd+3.8*sin(a)
    seat(f,x,d,on(x,d,.02),a+pi,2)
f.draw('Hřiště',0,0,0)
lamp('Hřiště',xyz(px,pd-.6,pz+2.6),30,.4,'ffd3a0')
taken.append((px,pd,4.3))


# Two press houses, white with a painted foot, as in the wine villages to the south.
def press_house(f,x,d,a,w,l,h,foot):
    g=Corner(f,x,d,park(x,d),a)
    r=.36*w
    g.block(0,0,h/2-.15,w,l,h+.3,snow)
    g.block(0,0,.08,w+.06,l+.06,.46,foot)
    for s in (-1,1):
        g.face([(-w/2,s*l/2,h),(w/2,s*l/2,h),(0,s*l/2,h+r)][::-s],snow)
    e,o=.12,.14
    for s in (-1,1):                                     # tiled roof with a little thickness
        p=[(s*(w/2+e),-l/2-o,h-e*.72),(s*(w/2+e),l/2+o,h-e*.72),(0,l/2+o,h+r+.01),(0,-l/2-o,h+r+.01)]
        q=[(u,v,z+.07) for u,v,z in p]
        g.add(p+q,[(4,5,6,7),(0,3,2,1),(0,4,7,3),(1,2,6,5),(0,1,5,4)],tile)
    g.tube((0,-l/2-o,h+r+.08),(0,l/2+o,h+r+.08),.045,ridgecap,n=6)
    arch(g,0,-l/2-.05,0,.6,.86,.3,'6b3f22')
    archivolt(g,0,-l/2-.075,.56,.3,.3,.07,.05,foot)
    for s in (-1,1):
        g.block(.335*s,-l/2-.05,.28,.07,.08,.56,foot)
        for k in range(3):                               # a painted vine beside the door
            u,z=s*(.52+.09*(k%2)),.52+.2*k
            g.face([(u-.07,-l/2-.008,z),(u,-l/2-.008,z-.07),(u+.07,-l/2-.008,z),(u,-l/2-.008,z+.07)],('c8362f','4f8a3c',foot)[k])
    g.tube((0,-l/2-.02,h+.36*r),(0,-l/2+.02,h+.36*r),.09,'Okno',n=9)
    g.tube((0,-l/2-.05,.98),(0,-l/2-.12,.98),.04,'Lampion',n=6)


f=city_parts()
cx,cd=cellars
b=city_parts()
disc(b,cx+.2,cd-1.6,3.6,.037,path,stretch=1.2)
b.draw('Ground cover • sklepy',0,0,0)
press_house(f,cx-1.6,cd+1.1,.1,2.,2.2,1.15,'2f6fa8')
press_house(f,cx+1.5,cd+1.3,-.06,2.2,2.4,1.25,'d9a03a')
for x,d,a in ((cx-2.9,cd-.4,.3),(cx,cd-.2,1.5),(cx+2.9,cd-.3,-.2)):
    cask(f,x,d,on(x,d,0.),a,.62,.26)
for k,(u,v) in enumerate(((-2.7,-2.),(-1.2,-1.7),(.3,-1.8),(1.8,-1.6),(3.3,-2.),(-2.,-3.4),(-.4,-3.3),(1.2,-3.4),(2.7,-3.5))):
    x,d=cx+u+crowd.uniform(-.1,.1),cd+v+crowd.uniform(-.1,.1)
    g=near(f,x,d,on(x,d,.037),crowd.uniform(0,1.5))
    table(g,0,0,0,crowd.choice((2,3,4,4)))
    if k%2==0:
        parasol(g,.02,.02,0,.52,.8,*CLOTHS[(0,0,3,3,1)[k//2]])
    taken.append((x,d,.8))
f.draw('Vinné sklepy',0,0,0)
lamp('Sklepy',xyz(cx,cd-1.2,park(cx,cd)+1.9),40,.4,'ffc98a',xyz(cx,cd-.9,park(cx,cd)+.2))
taken+=[(cx,cd+1.,2.8)]


group('22  •  Domy u parku')
# Two rows of town houses frame the park. They stand near the edge, so that the view stays open.
blocks=District('Zahrady',1929,.016,spaced_dormers=True)
for u in (-39.6,-34.6,-29.4,-25.,-20.7):
    x,d=route(u,7.6)
    building(blocks,x,d,-.121,real(3.6,4.4),3.6,real(2.9,3.7),4,pick(hues),pick(tints),tangent(u),style=pick(['hip','gable']),dormers=True,chimneys=2,roof_detail=True)
f=city_parts()
for side,d,d1,x0,lean in ((1,-19.8,-80.,26.9,.085),(-1,-46.6,-82.,-26.4,.095)):
    k=0
    while d>d1:
        w,L=real(4.3,5.5),real(4.3,5.)
        d-=w/2+.1
        x=x0-side*lean*(-19.8-d if side>0 else -46.6-d)
        for back in (0,1) if d>-52 else (0,):
            X=x+side*back*6.3
            n=pick([3,3,4,4])+back
            h=n*real(.86,.97)
            z=park(X,d)
            building(blocks,X,d,z-.4,w,L,h+.4,n,pick(hues),pick(tints),-side*(pi/2+lean) if side>0 else pi/2+lean,
                     style=pick(['gable','gable','hip']),bays=5,dormers=k%2==0,chimneys=2,roof_detail=True,skylights=k%3==1)
        if k%2==0 and d>-72:                             # cafés on the pavement in front of them
            for i in range(5):
                u,v=x-side*(L/2+.75+.95*(i%2)),d-w*.42+.21*w*i
                g=near(f,u,v,on(u,v,.03),crowd.uniform(0,1.5))
                table(g,0,0,0,crowd.choice((1,2,3,4)))
                if i%2==0:
                    parasol(g,.02,.02,0,.5,.8,*CLOTHS[(k//2+(side>0))%4])
                taken.append((u,v,.7))
        d-=w/2+.1
        k+=1
f.draw('Zahrádky kaváren',0,0,0)
b=city_parts()
for side,d0,d1,x0,lean in ((1,-19.,-80.,26.9,.085),(-1,-46.,-82.,-26.4,.095)):
    line=[(x0-side*lean*(-19.8-d if side>0 else -46.6-d),d,pi/2) for d in np.linspace(d1,d0,60).tolist()]
    band(b,line,-side*4.5,side*3.,.03,'Žulové kostky',6)
b.draw('Ground cover • chodníky',0,0,0)


group('23  •  Šalina a zastávka')
# The tram to the south climbs back to the town. Its track, poles and wires follow the bends.
for k,d in enumerate((-81.2,-84.7)):
    x,y,a=by(.496,d)
    ob=tatra(k==0).draw('Šalina T3',x,y,park(x,y)+.055,a)
    e=1.4
    lo,hi=(park(x+s*e*cos(a),y+s*e*sin(a)) for s in (-1,1))
    ob.rotation_euler.y=-atan2(hi-lo,2*e)
f=city_parts()
last=None
for k,d in enumerate(np.linspace(-108.,-24.5,11).tolist()):
    x,y,a=by(half+.42,d)
    z=park(x,y)
    f.vertical(x,y,z-.1,z+.3,.05,iron,.048,n=6)
    f.vertical(x,y,z+.29,z+2.,.03,teal,.02,n=6)
    u,v,_=by(-.75,d)
    f.tube((x,y,z+1.86),(u,v,z+1.72),.014,iron,n=4)
    u,v,_=by(half-.2,d)
    f.block(u,v,z+1.81,.3,.13,.07,opal)
wire=[by(s*.496,d) for s in (-1,1) for d in np.linspace(-111.,-15.4,60).tolist()]
for i,(p,q) in enumerate(zip(wire,wire[1:])):
    if i!=59:
        f.tube((p[0],p[1],park(p[0],p[1])+1.52),(q[0],q[1],park(q[0],q[1])+1.52),.011,iron,n=3)
# The stop: a low platform, a shelter with a red roof, a pole with the timetable, people waiting.
stop=-83.4
line=[by(half+.52,d)[:2] for d in np.linspace(stop-2.7,stop+2.7,12).tolist()]
sweep(f,line,1.,lambda x,d: park(x,d)-.1,lambda x,d: park(x,d)+.1,'cfc4b2')
sweep(f,[by(half+.09,d)[:2] for d in np.linspace(stop-2.7,stop+2.7,12).tolist()],.1,lambda x,d: park(x,d)+.1,lambda x,d: park(x,d)+.108,snow)
x,y,a=by(half+1.15,stop+.5)
g=Corner(f,x,y,park(x,y),a,1.2)
for u in (-.95,.95):
    for v in (-.3,.3):
        g.vertical(u,v,-.1,1.,.022,'3a4048',n=6)
g.block(0,0,1.03,2.2,.86,.06,'c8362f')
g.block(0,0,1.075,2.0,.66,.03,'e9dfce')
g.block(0,-.3,.56,1.84,.015,.66,'b9ced2')
g.block(0,-.12,.24,1.5,.2,.03,'8a5a35')
for u in (-.6,.6):
    g.block(u,-.12,.11,.04,.14,.24,'3a4048')
    person(Corner(g,u*.6,-.1,.12,pi/2,1.),0,0,0,0,'chair')
g.block(0,.0,.985,1.6,.06,.03,'Lampion')
x,y,a=by(half+.3,stop-2.3)
z=park(x,y)
f.vertical(x,y,z,z+1.25,.02,'3a4048',n=6)
f.block(x,y,z+1.2,.3,.03,.24,'c8362f')
f.block(x,y-.02,z+1.2,.2,.03,.14,snow)
f.block(x,y,z+.72,.2,.03,.3,snow)
for k in range(12):
    x,y,a=by(half+crowd.uniform(.2,.85),stop+crowd.uniform(-2.5,2.4))
    if free(x,y,.17):
        (child if k%5==3 else person)(f,x,y,park(x,y)+.1,a+pi/2+crowd.uniform(-.6,.6),crowd.choice(('stand','stand','walk','point')))
f.draw('Zastávka • Nové sady',0,0,0)
for k,d in enumerate(np.linspace(-108.,-24.5,11).tolist()[1::2]):
    x,y,_=by(half-.2,d)
    lamp('Nové sady',xyz(x,y-.1,park(x,y)+1.7),6.4,.4,'ffcf8c')


group('24  •  Lidé v parku')
f=city_parts()
for x,y,t,m in ((-11.,-49.4,2,1),(-3.8,-38.8,3,0),(-1.6,-43.4,2,1),(-4.8,-45.,3,1),(-1.2,-49.8,2,0),(-4.6,-51.4,4,1),(1.,-53.2,2,1),(3.4,-49.4,3,0),
                (6.8,-26.4,3,1),(10.4,-27.4,2,1),(8.4,-31.2,3,0),(14.4,-29.6,2,1),(6.6,-35.8,2,0),(9.6,-38.6,4,1),(13.4,-41.,3,1),(16.2,-37.2,2,0),(11.4,-45.6,2,1),
                (-3.,-62.6,3,1),(-.2,-66.8,2,0),(-6.2,-60.6,2,1),(-6.4,-67.4,3,1),(-3.4,-70.8,3,0),(-8.,-71.8,2,1),
                (5.2,-66.8,3,1),(3.6,-71.4,2,1),(7.4,-72.,3,0),(6.2,-59.8,2,1),(17.6,-69.8,3,1),(14.2,-73.4,2,0),(19.4,-73.6,3,1),
                (1.4,-83.6,3,1),(-.4,-87.6,2,1),(3.4,-90.4,3,0),(1.2,-94.,2,1),(13.4,-78.6,2,1),(17.4,-84.2,3,1),(11.8,-90.6,3,0),
                (-10.8,-80.2,3,1),(-10.6,-86.4,3,1),(-12.,-88.8,2,0),(-8.6,-94.4,2,1),(-16.6,-59.6,2,1),(-15.4,-70.2,3,0),(-20.4,-55.2,2,1),(-15.,-75.4,3,1),
                (-6.8,-47.6,3,0),(-2.6,-53.4,2,1),(1.6,-46.2,3,1),(2.,-51.2,2,0),(-.6,-46.6,3,0),(-8.8,-51.4,3,0),(-16.6,-49.4,2,1),(1.8,-56.4,2,0),
                (4.4,-24.6,2,1),(8.6,-28.8,2,0),(11.6,-30.2,3,1),(5.8,-31.8,2,1),(8.,-41.8,3,1),(10.8,-42.4,2,0),(16.4,-31.8,2,1),(15.6,-43.4,3,0),
                (-5.4,-63.8,2,0),(-.8,-63.4,2,1),(1.,-63.2,3,1),(-4.2,-73.6,2,1),(-9.4,-74.,3,1),(8.8,-67.,2,1),(5.6,-74.2,2,1),(10.4,-69.6,3,0),
                (16.6,-75.4,2,0),(19.,-77.2,3,1),(3.6,-86.4,2,1),(5.6,-91.6,3,0),(2.2,-97.2,3,1),(-3.6,-93.6,2,0),(-5.6,-97.4,3,1),(14.8,-82.4,2,1)):
    x,y=x+crowd.uniform(-.25,.25),y+crowd.uniform(-.25,.25)
    if free(x,y,.62):
        blanket(f,x,y,on(x,y,.026),crowd.uniform(-.5,.5),t,m)
for x,y,a,m in ((-2.6,-47.4,.4,'8a5a34'),(12.,-31.2,2.2,'e3d2b4'),(-4.8,-65.4,-.5,'2f2a28'),(5.8,-88.,2.6,'b98a52'),(-13.6,-83.,.2,'8a5a34'),(16.4,-77.2,1.4,'e3d2b4')):
    dog(f,x,y,on(x,y,0.),a,m)
    person(f,x+.55,y-.3,on(x+.55,y-.3,0.),a+2.6,crowd.choice(('point','stand')))
for x,y,n in ((11.4,-34.6,8),(-6.4,-83.6,7)):            # children dance in a ring
    for k in range(n):
        a=k*tau/n
        X,D=x+.62*cos(a),y+.62*sin(a)
        child(f,X,D,on(X,D,0.),a+pi/2,'walk')
paints=('3f7f96','c8362f','2b2d33','e2a53a','3e7d68')
for line,w,count in zip(walks_,(1.,.95,.65,.65,.55,.6,.7),(50,38,18,22,6,14,3)):
    for k in range(count):
        x,y,a=line[crowd.randrange(len(line))]
        o=crowd.uniform(-w,w)*.8
        x,y,a=x+o*sin(a),y-o*cos(a),a+(0 if o>0 else pi)
        if free(x,y,.33):
            kind=crowd.random()
            if kind<.72:
                group_of(f,x,y,on(x,y,.036),a,crowd.choice((1,2,2,2,3)))
            elif kind<.82:
                bicycle(f,x,y,on(x,y,.036),a,crowd.choice(paints))
            elif kind<.9:
                person(f,x,y,on(x,y,.036),a,'walk')
                dog(f,x+.3*cos(a+.7),y+.3*sin(a+.7),on(x,y,.036),a,crowd.choice(('8a5a34','e3d2b4','2f2a28')))
            else:
                chat(f,x,y,on(x,y,.036),3)
for k in range(60):                                      # and beside the rails
    d=-18.8-76.*(k+crowd.random())/60
    s=crowd.choice((-1,1))
    x,y,a=by(s*crowd.uniform(1.15,1.55),d)
    if not free(x,y,.3):
        continue
    a+=0 if s>0 else pi
    if k%4==1:
        bicycle(f,x,y,on(x,y,.046),a,crowd.choice(paints))
    else:
        group_of(f,x,y,on(x,y,.046),a,crowd.choice((1,2,2)))
for k in range(34):                                      # people walk in the street that is closed to cars
    u,v=-31.+58.*(k+crowd.random())/34,crowd.choice((-1,1))*crowd.uniform(1.15,2.4)
    x,y=route(u,v)
    if k%5==2:
        bicycle(f,x,y,.01,tangent(u)+(pi if v>0 else 0),crowd.choice(paints))
    else:
        group_of(f,x,y,.01,tangent(u)+(pi if v>0 else 0),crowd.choice((1,2,2,3)))
for k in range(64):                                      # on the grass
    x,y=crowd.uniform(-20,20),crowd.uniform(-92,-30)
    if abs(x-by(0,y)[0])>2.6 and free(x,y,.7):
        chat(f,x,y,on(x,y,0.),3) if k%3==0 else group_of(f,x,y,on(x,y,0.),crowd.uniform(0,tau),crowd.choice((1,2,2)))
for line,t,o in ((first,.16,-1.5),(first,.45,-1.5),(first,.6,1.5),(right,.45,-1.5),(right,.55,1.5),(right,.7,-1.45),(right,.85,1.45),
                 (walks_[2],.35,1.1),(walks_[2],.7,-1.1),(low,.6,1.1),(low,.75,-1.1),(walks_[5],.5,1.05)):
    x,y,a=beside(line,t,o)
    if free(x,y,.4):
        seat(f,x,y,on(x,y,.026),a+(pi/2 if o>0 else -pi/2),crowd.choice((1,2,2)))
f.draw('Lidé v parku',0,0,0)

# A few visitors on the paved walk under the east end of the cathedral.
# These figures have the scale of the distant tram passengers.
state=crowd.getstate()
visitors=city_parts()
for u,v,a in ((1.2,-3.27,.4),(1.61,-3.19,2.8),(3.25,-2.51,1.1),
              (3.41,-2.46,1.5),(4.6,-1.19,.7),(4.6,-.94,.4),(-.1,-3.81,-.7)):
    person(visitors,*petrov(u,v),court+.026,a+heading,'walk',h=.278)
visitors.draw('Návštěvníci Petrova',0,0,0)
crowd.setstate(state)
for line,t,o in ((first,.3,-1.35),(first,.62,1.35),(first,.9,1.35),(right,.28,1.35),(right,.62,1.4),(right,.9,-1.35),
                 (walks_[2],.5,1.),(walks_[2],.86,1.),(low,.55,1.),(low,.84,-1.)):
    x,y,_=beside(line,t,o)
    city_lamp(x,y,park(x,y),1.5,'classic',power=42)


group('25  •  Lípy, kaštany a topoly')
# Groups at the sides frame the park, the middle stays open.
for x,y,h,tint,wide in (
        # the left side, from the street down to the corner
        (-23.6,-37.2,4.6,LIME,1.),(-25.9,-39.6,5.2,CHESTNUT,1.08),(-22.6,-40.1,3.2,LIME,.95),(-23.,-49.4,4.8,CHESTNUT,1.05),(-21.6,-51.6,3.4,LIME,1.),
        (-20.4,-61.4,4.4,LIME,1.),(-22.,-64.2,5.2,CHESTNUT,1.08),(-19.8,-68.6,3.4,LIME,1.),(-17.2,-79.8,5.4,LIME,1.),(-14.4,-82.6,4.2,CHESTNUT,1.05),
        (-19.4,-84.4,6.,CHESTNUT,1.1),(-13.2,-93.,4.8,LIME,1.),(-16.6,-95.,5.8,CHESTNUT,1.08),
        # the right side
        (12.6,-35.4,3.4,LIME,1.),(14.9,-33.,4.1,CHESTNUT,1.05),(15.3,-36.6,3.1,LIME,.95),(21.2,-28.4,4.1,LIME,1.),(21.9,-31.,3.1,CHESTNUT,1.),
        (21.,-45.4,4.5,CHESTNUT,1.08),(20.1,-48.2,3.3,LIME,1.),(20.8,-55.4,4.4,LIME,1.),(20.7,-58.2,3.4,CHESTNUT,1.),(20.6,-69.6,5.1,CHESTNUT,1.08),
        (18.3,-72.2,3.7,LIME,1.),(12.3,-87.4,4.6,LIME,1.),(15.4,-89.8,5.8,CHESTNUT,1.1),(18.2,-86.4,4.8,LIME,1.),(12.6,-95.8,5.,LIME,1.),(21.2,-88.4,4.6,CHESTNUT,1.05),(-20.8,-90.2,4.4,LIME,1.),
        # the gardens behind the right row, seen only from the far tab
        (29.6,-65.4,4.2,LIME,1.),(32.6,-68.8,5.,CHESTNUT,1.08),(28.4,-74.6,3.4,LIME,1.),(31.2,-80.4,4.8,LIME,1.),(28.6,-87.6,4.2,CHESTNUT,1.05),(33.4,-86.2,3.6,LIME,1.)):
    broad(x,y,h,tint,wide)
for x,y,h in ((-17.6,-26.2,6.),(-19.1,-28.,7.2),(-21.2,-30.2,6.5),(20.6,-18.3,6.4),(22.1,-18.6,7.2),(24.2,-17.9,6.),
              (-21.8,-78.4,6.4),(-22.7,-81.4,7.2),(20.2,-79.2,6.2),(21.2,-81.8,7.)):
    poplar(x,y,h)
for u,h,tint in ((-37.2,4.,LIME),(-32.,3.6,CHESTNUT),(-26.6,4.2,LIME),(-22.9,3.4,CHESTNUT),(-17.6,3.2,LIME),(17.2,2.7,LIME),(24.6,3.,CHESTNUT),(26.4,2.6,LIME)):
    x,y=route(u,5.3)                                     # across the street, between the houses
    if plots.fits(x,y,.5,.5):
        broad(x,y,h,tint,1.,44,9,z=-.05)
for x,y,h,tint in ((-15.4,2.6,3.2,LIME),(-17.8,-.8,3.6,CHESTNUT),(-22.6,-4.4,4.2,LIME),(-25.4,-5.8,3.6,CHESTNUT),(-27.8,-9.6,4.4,LIME),(-20.2,-9.4,3.6,LIME),
                    (-30.4,-13.8,4.4,CHESTNUT),(-24.2,-13.2,3.4,LIME),(-16.9,-11.2,3.,CHESTNUT)):
    if plots.fits(x,y,.5,.5):
        broad(x,y,h,tint,1.05,44,9,z=max(-.05,slope(x,y)-.1))
for x,y,r,bloom in ((-15.6,-24.9,.5,PINK),(-13.2,-23.4,.5,RED),(-5.4,-22.6,.45,WHITE),(-3.6,-22.4,.45,PINK),(3.4,-20.,.4,RED),(18.2,-21.4,.55,PINK),
                    (9.2,-24.6,.4,WHITE),(-7.4,-57.6,.5,PINK),(-14.8,-57.,.5,WHITE),(9.,-57.2,.45,RED),(17.8,-58.,.5,PINK),(3.8,-79.6,.45,RED),
                    (9.8,-78.2,.5,PINK),(-8.6,-76.4,.5,RED),(-9.8,-89.8,.55,PINK),(5.2,-95.4,.5,WHITE),(19.2,-91.6,.6,PINK),(20.4,-84.6,.5,WHITE),(-18.8,-90.6,.6,RED),(-21.2,-87.4,.55,WHITE),(27.4,-69.8,.6,PINK),(30.6,-72.6,.5,WHITE),(27.2,-81.,.6,RED),(30.2,-84.2,.55,PINK)):
    shrub(x,y,r,bloom)


def border(side,d0,d1,tones,off=.62,wide=.3,height=.3):
    n=max(2,round(abs(d1-d0)/1.1))
    bed([(*by(side*(half+off),d0+(d1-d0)*k/n)[:2],wide) for k in range(n+1)],tones,height)


border(-1,-31.,-37.4,(RED,YELLOW))
border(1,-26.6,-31.8,(PINK,WHITE))
border(-1,-42.,-49.6,(PINK,WHITE))
border(1,-37.,-43.2,(YELLOW,RED))
border(1,-61.2,-67.8,(RED,PINK))
border(-1,-65.4,-71.6,(YELLOW,ORANGE))
border(-1,-82.6,-92.,(RED,WHITE))
border(1,-88.,-96.,(PINK,YELLOW))
for a,b_,c,e,t in ((right,.1,.36,1.25,(RED,WHITE)),(first,.52,.66,1.35,(YELLOW,RED))):
    n=len(a)-1
    bed([(x+e*sin(q),y-e*cos(q),.26) for x,y,q in a[round(b_*n):round(c*n):2]],t,.28)
drift=Random(414)                                        # daisies and clover in the grass
for k in range(120):
    x,y=drift.uniform(-22,22),drift.uniform(-96,-26)
    if abs(x-by(0,y)[0])<2.4 or not free(x,y,.5):
        continue
    row=TreeSpan(x,y,park(x,y),leafage)
    tone=drift.choice((WHITE,WHITE,YELLOW,YELLOW,VIOLET))
    for i in range(drift.randint(12,28)):
        X,D=x+drift.gauss(0,.9),y+drift.gauss(0,.65)
        q=xyz(X,D,park(X,D)+.045)
        s,t=xyz(drift.uniform(.03,.05),0,0),xyz(0,.028,.032)
        leafage.face([q-s,q-t,q+s,q+t],tone)
    row.finish()
twigs.draw('Crown clusters • větve v parku',0,0,0)
leafage.flush('Crown clusters • park')


group('26  •  Osvětlení')
for s in [-1,1]:
    for x,y,h,u,v,z,w,p,colour in [
            (-2.471,3.313,1.142,-2.734,1.964,2.84,.879,11.72,'ffb964'),
            (-3.927,3.113,2.965,-3.124,1.761,5.438,.843,12.61,'ffcd7d'),
            (1.644,3.609,1.438,.047,2.084,4.476,.89,18.373,'ffe6aa'),
            (3.662,2.691,.556,2.367,1.472,2.538,.68,9.76,'ffd477'),
            (-1.994,2.221,4.423,.176,2.121,5.746,.691,15.67,'ffd491'),
            (1.83,1.72,5.341,.013,2.158,6.543,.622,9.811,'ffe4a6')]:
        if s==1 and x<0:
            continue  # behind the nave
        lamp('Petrov',xyz(*petrov(x,s*y),court+h),p*2.56,w,colour,xyz(*petrov(u,v*s),court+z))
    lamp('Špilberk',xyz(*move(*keep,ka,s*2.148,-3.367),hilltop+.25),24.274,.696,'ffb858',
         xyz(*move(*keep,ka,s*1.966,-1.744),hilltop+1.06))
    lamp('Obelisk',xyz(-8.583+s*1.251,-7.683,2.724),12.193,.483,'ffb760',xyz(-8.583,-6.523,4.737))
for x,d in [(-10.013,-6.841),(-1.621,-8.883),(2.723,-7.826),(6.213,-5.428)]:
    lamp('Hradby',xyz(x,d-1.013,1.657),7.217,.641,'ffba66',xyz(x,d+.231,3.469))
for j in range(-4,5):
    x=j*6.083+4.946
    lamp('Nádražní',xyz(*route(x,2.073),1.716),3.151,.366,'ffcb73',
         xyz(*route(x,.34),.017))
for x in [-2.477,1.376]:
    lamp('Vozy',xyz(*route(x,-.161),.633),1.138,.651,'ffbe60',xyz(*route(x,1.077),.096))


# Test the whole street plan, including the houses placed after the
# park. Tree roots need room at the kerb, even where crowns can touch.
group('27  •  Aleje')
trunks = Plots()


def cleared(x,d):
    """The vineyard, the foot of the old wall and the gaps between the houses have lost most of their dark trees."""
    return 3.4<x<15.6 and -12.<d<3.2 or -17.<x<4. and d<-7.6 or abs(x)>11. and d<9.3 and (round(7*x)+round(5*d))%5>1


for x,d,z,h,spread in planting:
    if cleared(x,d):
        continue
    size=max(.331,.109*h)
    if plots.fits(x,d,size,size) and trunks.reserve(x,d,size,size):
        city_tree(x,d,z,h,spread,twigs=False,blocks=plots)


def thin(batch,fine=.0022,hidden=.12,grid=.02,core=1.1):
    """Keep the leaves that show, for a fifth of the triangles.

    Leaves that cover less than `fine` square metres of the frame give way to
    fewer, larger ones, and every crown gets a dark heart. Whatever is hidden
    by that heart or by nearer leaves in the same row of trees is left out.
    """
    lens,rng=bd.Lens(),np.random.default_rng(5)
    eye=np.array(camera.location)

    def see(p):
        d,z=S*p[...,0]+C*p[...,1],p[...,2]
        u,top=lens.see(C*p[...,0]-S*p[...,1],d,z)
        return u,top*lens.rise,lens.scale(d,z)

    size=np.fromiter(map(len,batch.fs),np.int64,len(batch.fs))
    co=np.fromiter((w for v in batch.vs for w in v),np.float64,3*len(batch.vs)).reshape(-1,3)
    leaf=co[(np.cumsum(size)-size)[:,None]+np.minimum(np.arange(4),size[:,None]-1)]
    middle=leaf.mean(1)
    u,down,scale=see(middle)
    sight=middle-eye
    sight/=np.linalg.norm(sight,axis=1)[:,None]
    area=np.abs((np.cross(leaf[:,2]-leaf[:,0],leaf[:,3]-leaf[:,1])*sight).sum(1))/2*scale**2
    share=np.clip(area/fine,1/7,1)
    # The tabs and the tilt of the phone show a little more than the picture,
    # most of all of the nearest trees.
    wide=24.7+.093*bd.focus*np.abs(1-lens.pivot*scale/bd.focus)
    keep=(rng.random(len(size))<share)&(np.abs(u)<wide)&(down<52)&((size==4)|(share>.6))
    leaf=middle[:,None]+(leaf-middle[:,None])*np.where(size==4,share**-.5,1.)[:,None,None]

    # A tree stands in the row of its trunk, however wide its crown is.
    root=S*middle[:,0]+C*middle[:,1]
    heart,reach=np.full_like(middle,-99.),np.full_like(middle,.001)
    for a,b,p in batch.crown_faces:
        crown=middle[a:b][size[a:b]==4]
        heart[a:b],reach[a:b]=crown.mean(0),core*crown.std(0)+.001
        root[a:b]=S*p.x+C*p.y
    row=np.searchsorted(TREE_ROWS['brno'],root)
    a,b=(v.ravel() for v in np.meshgrid(*[(.12,.37,.63,.88)]*2))
    weight=np.stack(((1-a)*(1-b),a*(1-b),a*b,(1-a)*b),1)
    for r in np.unique(row):
        i=np.flatnonzero(keep&(row==r))
        p=np.einsum('kc,ncj->nkj',weight,leaf[i])
        q,s=(p-heart[i,None])/reach[i,None],(eye-p)/reach[i,None]
        e,f,g=(s*s).sum(2),(q*s).sum(2),(q*q).sum(2)-1
        clear=(g>0)&((f>0)|(f*f<e*g))
        u,down,_=see(p)
        cell=np.floor(u/grid).astype(np.int64)*100000+np.floor(down/grid).astype(np.int64)
        far=np.linalg.norm(p-eye,axis=2)
        j=np.flatnonzero(clear)
        c,t=cell.ravel()[j],far.ravel()[j]
        order=np.lexsort((t,c))
        head=np.flatnonzero(np.r_[True,np.diff(c[order])!=0])
        front=np.repeat(t[order][head],np.diff(np.r_[head,len(order)]))
        shown=np.zeros(clear.size,bool)
        shown[j[order]]=t[order]<front+.6*grid
        keep[i]=shown.reshape(clear.shape).mean(1)>hidden

    vs,fs,ids,spans=[],[],[],[]
    def take(a,b):
        i=a+np.flatnonzero(keep[a:b])
        ends=(len(vs)+np.r_[0,np.cumsum(size[i])]).tolist()
        vs.extend(leaf[i][np.arange(4)<size[i,None]].tolist())
        fs.extend(tuple(range(p,q)) for p,q in zip(ends,ends[1:]))
        ids.extend(batch.ids[k] for k in i.tolist())
    end=0
    for a,b,p in batch.crown_faces:
        take(end,a)
        start,end=len(fs),b
        take(a,b)
        if len(fs)>start+40:
            k=len(vs)
            for z in (-.93,-.41,.34,.93):
                w=sqrt(1-z*z)
                vs.extend((heart[a]+reach[a]*(w*cos(j*pi/4),w*sin(j*pi/4),z)).tolist() for j in range(8))
            fs.extend((k+8*n+j,k+8*n+(j+1)%8,k+8*n+(j+1)%8+8,k+8*n+j+8) for n in range(3) for j in range(8))
            ids.extend([4]*24)
        if len(fs)>start:
            spans.append((start,len(fs),p))
    take(end,len(size))
    batch.vs,batch.fs,batch.ids,batch.crown_faces=vs,fs,ids,spans


thin(leaves)


group('28  •  Od Babího lomu po Hády')
# The camera looks north over the rock. Beyond the ring of parks round the
# old town the suburbs climb towards the forests, with Lesná on its sunny
# slope on the right and Kraví hora behind the castle on the left.
surface('Režné zdivo','a4523c',.8,texture=('74382c',(5,5,6),.02))
surface('Vápenec','cdbf9f',.88,texture=('a08f70',(1.4,1.4,6),.05))
surface('Lom','8f8d66',.9,texture=('66734a',(2,2,3),.04))
crew=Random(1645)


def at(u,top):
    return north.spot(u,top)


def stand(name,u,top,parts,turn=.31,**options):
    return north.put(parts,*at(u,top),turn,name=name,**options)


def theatre():
    """Janáček Theatre, a white frame round a glazed foyer, the fly tower behind."""
    p=city_parts()
    p.block(0,0,.75,6.2,2.6,1.5,'f4eee2')
    foyer=bd.facade('8d99a3',.47,1.44,pane=(.93,.94),frame='f4eee2',glass=('33434f','7d95a5'),lit=.86)
    p.block(0,-1.34,.72,5.64,.12,1.44,foyer)
    for i in range(13):
        p.block((i-6)*.47,-1.46,.8,.07,.12,1.36,'f4eee2')
    p.block(0,-1.42,1.53,6.4,.5,.13,'f4eee2')
    p.block(0,1.6,1.25,4.4,2.6,2.5,'e9dcc3')
    p.block(0,1.6,2.53,4.5,2.7,.08,'f4eee2')
    return p


def observatory():
    p=city_parts()
    p.block(0,0,.35,2.5,1.1,.7,'f1ece1')
    p.block(0,-.56,.4,2.1,.04,.3,'cool')
    for x,r in ((-.72,.42),(.72,.55)):
        lathe(p,x,0,[(0,r),(.92,r),(.95,1.06*r)],'f1ece1',16)
        lathe(p,x,0,[(.95+r*sin(a),r*max(.01,cos(a))) for a in (0,.3,.6,.9,1.2,1.57)],'zinc',16)
        p.block(x,-.72*r,.95+.62*r,.16*r,.5*r,.5*r,shade)
    return p


def slab(w,h,l,tone,floors):
    """A panel block with its balconies in long bands."""
    skin=bd.facade(tone,w/26,h/floors,pane=(.62,.5),frame='f4efe6',lit=.4)
    p=city_parts()
    p.block(0,0,h/2,w,l,h,skin)
    p.block(0,0,h+.02,w*1.01,l*1.04,.05,'zinc')
    for x in (-.3,.05,.36):
        p.block(x*w,0,h+.09,.045*w,.5*l,.14,'cream')
    return p


def transmitter():
    """The round concrete tower on Hády, with three rings for its aerials."""
    p=city_parts()
    lathe(p,0,0,[(-.4,.21),(2.1,.19),(2.13,.27),(2.17,.27)],'ddd8cd',16)
    for z,r in ((2.3,.27),(2.55,.31),(2.8,.35)):
        lathe(p,0,0,[(z-.12,.13),(z,.13),(z,r),(z+.05,r),(z+.05,.12)],'zinc',16)
    p.vertical(0,0,2.8,3.7,.05,'c8503c',.02,n=6)
    return p


# Hills under the suburbs come first, then everything that stands on them.
north.hill(*at(12.6,.4525),19,2.5,12)
north.hill(*at(-13.6,.4735),14,4.1,9)
stand('Sv. Jakub',6.45,.501,bd.church(8.7,wall='stone',roof='slate',cap='3b4a45',head='needle',slim=.86,nave=.6,clock=False),
      -1.32,flood=.35)
stand('Minorité',12.6,.505,bd.church(5.4,2,wall='cream',roof='redtile',cap='copper',head='onion'),.42,flood=.25)
stand('Červený kostel',9.05,.4795,bd.church(6.4,wall='Režné zdivo',roof='slate',cap='Režné zdivo',head='needle',slim=.9,pointed=True,clock=False),
      -.75,flood=.3,haze=.12)
stage=at(11.4,.4795)
north.reserve(*move(*stage,.17,0,-6.6),7.4,10.2,.17)
north.put(theatre(),*stage,.17,name='Janáčkovo divadlo',flood=.2)
stand('Husovice',15.4,.4745,bd.church(5.8,2,wall='cream',roof='redtile',cap='copper',head='helm'),.5,flood=.2)
x,d=at(-15.,.4465)
north.reserve(x,d-3.4,4.4,5.4)
north.put(observatory(),x,d,.1,name='Hvězdárna',flood=.25,scale=1.25)
stand('Sv. Augustin',-18.1,.468,bd.tower(4.4,.62,wall='cream',head='pyramid',cap='copper',share=.9),flood=.2)
for i in range(3):
    stand(f'Šumavská {i+1}',-12.45+1.02*i,.4545,bd.skyscraper(3.1,1.32,.8,style='ribbon',tone=('dfe5e8','c9d3da','e6dfd2')[i]))
stand('Technická',-20.2,.455,bd.skyscraper(4.2,2.9,1.,style='ribbon',tone='b9cbd8'))
stand('Červený mlýn',10.1,.4665,bd.chimney(5.6,steam=1.8))
# Lesná: long blocks of eight floors in open rows across the slope, a few
# point blocks between them, and the woods of the ravine left standing.
for u,top,w,h,tone,turn in [
        (5.9,.4575,4.2,2.,'f1e9dc',.12),(8.4,.4605,4.4,2.,'e6dac6',.16),(12.9,.4615,4.6,2.,'f3ede2',.12),(15.7,.4605,4.4,2.,'e2e5e3',.09),
        (7.1,.4475,4.3,2.,'f4efe5',.15),(9.8,.4495,4.6,2.,'eadecb',.12),(12.4,.4495,4.6,2.,'f3eee4',.1),(15.,.449,4.4,2.,'e5e6e1',.06),
        (17.6,.4485,4.2,2.,'efe4d2',.05)]:
    stand('Lesná • deska',u,top,slab(w,h,.62,tone,8),turn)
for u,top,tone in [(10.6,.4555,'f6f0e4'),(13.9,.4555,'eadfcb'),(17.4,.4555,'f2ede3'),(5.3,.4495,'f2ede3')]:
    stand('Lesná • věž',u,top,slab(1.15,2.9,1.15,tone,12),.12)

# The old road to Královo Pole runs dead straight out of the old town.
for points,width in [([(5.1,.494),(4.75,.48),(4.3,.466),(3.95,.454),(3.75,.4465)],2.5),
                     ([(-3.3,.482),(-4.4,.468),(-5.9,.456),(-6.8,.4465)],2.2),
                     ([(14.6,.497),(16.6,.48),(19.6,.463),(21.,.4465)],2.2)]:
    north.avenue([at(*p) for p in points],width)


def beyond(x,d):
    return d>19.4+.82*sin(.173*x+1.884) and mound(x,d)<north.ground(x,d)+.15


def quarters(x,d):
    u=x*north.lens.scale(d)
    if abs(x-stage[0])<5.4 and -12<d-stage[1]<2:
        return 'park'  # the lawns of Koliště in front of the theatre
    if hypot((x-9)/20,(d-20)/15)<1:
        return 'old'
    if hypot((x-9)/25,(d-20)/20)<1:
        return crew.choice(('park','park','square','quarter','quarter'))
    if hypot((x-14)/8,(d-54)/7)<1:
        return 'park'
    if hypot((u-11.6)/8.4,(d-83)/19)<1:
        return crew.choice(('park','park','copse'))
    if hypot((u+13.6)/3.4,(d-47)/7)<1:
        return 'park'
    if hypot((u+13.6)/7,(d-50)/13)<1:
        return crew.choice(('villas','villas','park'))
    if d>90:
        return crew.choice(('villas','villas','copse','quarter','estate','park'))
    return crew.choice(('quarter',)*9+('villas','villas','park','industry'))


north.fill(kinds=quarters,where=beyond,apron=.5,lamps=0,leafy=1.05,rise=.42,roof=('gable','hip','gable','mansard'),
           old=('gable','gabled','gable','hip'),slabs=(6,8),
           walls=('f1dcb4','e8c594','f4e6cc','dfa98a','e6cfa6','d8b48e','efe2d0'),
           roofs=('b5502f','a4452c','c05c37','8f4330','9b5139','5d5a5e'))
north.stats()

bd.hills('Vysočina a Drahansko',[(-34,2.3),(-28,2.15),(-22,2.35),(-16,2.05),(-10,2.2),(-5,1.95),(-1,1.8),(5,1.9),(11,2.),(17,1.8),(24,2.05),(34,1.9)],
         d=206,foot=.4447,haze=.52,seed=4,detail=.6)
far=bd.hills('Babí lom',[(-34,1.35),(-26,1.7),(-19,1.4),(-13,1.75),(-8,1.45),(-4.5,1.6),(-1.5,1.35),(1.,1.5),(2.3,1.95),(3.4,2.3),(4.3,2.5),(5.1,2.25),(5.9,2.3),
              (7.2,1.7),(10,1.5),(14,1.75),(20,1.45),(26,1.7),(34,1.5)],d=180,foot=.445,haze=.39,woods=('3b5148','5f7657'),rugged=.4,seed=9,detail=.8)
bd.hills('Soběšické lesy',[(-34,1.2),(-25,.95),(-18,1.25),(-11,.9),(-6,1.1),(-2,.85),(2,1.),(6,.95),(10,1.2),(15,1.05),(20,1.25),(34,1.1)],
         d=152,foot=.4452,haze=.26,seed=2,detail=.8)
edge_hill=bd.hills('Hády',[(-34,1.),(-27,1.2),(-21,1.),(-16,.75),(-11,.55),(-6,.45),(1,.4),(8,.5),(14,.6),(16.6,.95),(17.8,1.6),(18.9,1.95),(21,1.95),(25,1.7),(34,1.2)],
         d=126,foot=.4455,haze=.16,woods=('41563c','6f8250'),seed=6,detail=1.,lights=50)
# The bare limestone benches of Hády show for miles, as does its concrete tower.
quarry=city_parts()
pit=Random(3)
face=[]
for k in range(10):
    # A hollow that widens downhill, with a ragged rim.
    left=17.65-.05*k+pit.uniform(-.16,.16)
    right=18.95+1.25*sin(.35+.21*k)+pit.uniform(-.24,.24)
    face.append([edge_hill.slope(left+(right-left)*i/24,.1+.08*k+pit.uniform(-.016,.016)*(0<i<24)) for i in range(25)])
for p,q in zip(face,face[1:]):
    # The steep faces are bare. Scrub grows on the levels between them.
    ledge=[(x,d,z+pit.uniform(.2,.44)*(w-z)) for (x,d,z),(_,_,w) in zip(q,p)]
    for low,high,tone in ((ledge,p,'Vápenec'),(q,ledge,'Lom')):
        quarry.add([(x,d-.4,z) for x,d,z in low+high],
                   [(i,i+1,26+i,25+i) for i in range(24) if pit.random()<.94],tone)
bd.put(quarry,'Hády • lom',0,0,0,haze=.27,paint=True)
x,d,z=edge_hill.crest(20.)
bd.put(transmitter(),'Vysílač Hády',x,d,z,haze=.2,flood=.3,paint=True,scale=.62)
x,d,z=far.crest(4.35)
bd.put(bd.tower(.78,.27,wall='stone',head='merlons',share=.86,storeys=2,clock=False),'Rozhledna Babí lom',x,d,z-.1,haze=.36,paint=True)

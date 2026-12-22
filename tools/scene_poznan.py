"""Poznań • a high morning on the Stary Rynek.

A view looking west towards the loggia of the Ratusz, past the tiny
arcades of the Domki Budnicze. Distances in the central block are laid
out in square coordinates. The old streets follow the same bearings
beyond it, opening a view up to Góra Przemysła.
"""
from math import radians, tau, sqrt
from random import Random

from civic import arch, archivolt, frieze, polygon, lathe, strollers, tricolour
from city_districts import District, ridge
from city_plots import Plots, fit_plot
from city_kit import city_bond
from hillside import aim_camera

distance,pitch,focus = 272.417,9.414,6.354
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,374.19)
sc['orbit_target'] = tuple(xyz(0,0,focus))
market = Random(1555)
uniform, pick, random = market.uniform, market.choice, market.random
bearing = .299
origin = (3.229,-2.184)


def turn(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a), d+u*sin(a)+v*cos(a)


def rynek(u,v):
    return turn(*origin,bearing,u,v)


def put(b,label,x=0,y=0,z=0,a=0):
    return b.draw(label,*rynek(x,y),z,bearing+a)


group('11  •  Dom Miejski')
for name,hi,lo,metal,emit in [
        ('Krem','fff2ce','e2bd90',0,.041),
        ('Piaskowiec','e1be90','bd7754',0,.021),
        ('Gzyms','fffae9','efd2ad',0,.041),
        ('Piast','c76242','84382b',0,0),
        ('Fresk','99abb3','586777',0,0),
        ('Łupki','53647a','2a3243',.146,.021),
        ('Miedź','528875','1e5148',.574,.019),
        ('Zieleń','85a899','416f63',.43,.029),
        ('Korona','ffdf5a','ca7d24',.563,.138),
        ('Kraty','51413e','251d23',.349,.011),
        ('Bazalt','877779','463f47',.048,0),
        ('Płyty','ac9790','7b6662',0,0),
        ('Kostka','c7ae9c','948180',0,0),
        ('Kamień','e3c8ae','a19891',0,0),
        ('Szare','617785','2d3844',.284,.017),
        ('Bursztyn','eda651','653719',.078,.316),
        ('Okna','ffd688','a95420',.052,1.406),
        ('Sala','ffefa4','ffa530',0,2.37)]:
    surface(name,hi,.38 if metal else .709,metal,(lo,(6.82,5.06,3.95),.013 if metal else .024),emit)
cream,sand,lintel,red,fresco,blue='Krem','Piaskowiec','Gzyms','Piast','Fresk','Łupki'
metal,green,gilt,iron='Miedź','Zieleń','Korona','Kraty'
granite,grey,pink,white='Bazalt','Płyty','Kostka','Kamień'
glass,honey,light,bright='Szare','Bursztyn','Okna','Sala'
lamps = [glass,honey,light,glass,honey,glass,glass,light]
grid_mesh('Road bed',91,192,lambda i,j:xyz(-80.2+i*1.775,-152.6+j*1.024,-.048),grey)


def coin(b,x,y,z,r,m,depth=.03,n=16):
    b.tube((x,y,z),(x,y-depth,z),r,m,n=n)


def face(b,x,y,z,r):
    """Gilded quarter hours, a ring of individual marks and an open hand."""
    for i,(k,m) in enumerate([(1.093,sand),(1.005,gilt),(.911,blue),(.682,gilt),(.629,iron)]):
        coin(b,x,y-i*r*.057,z,r*k,m,r*.068,24)
    for i in range(12):
        a=pi*i/6
        b.tube((x+.716*r*cos(a),y-.242*r,z+.716*r*sin(a)),
               (x+.883*r*cos(a),y-.242*r,z+.883*r*sin(a)),
               r*(.056 if i%3==0 else .03),gilt,n=5)
    for a,t in [(.45,.716),(2.343,.565)]:
        b.tube((x,y-r*.359,z),(x+r*t*cos(a),y-r*.359,z+r*t*sin(a)),r*.043,gilt,n=5)
    coin(b,x,y-r*.358,z,.125*r,gilt,r*.06,10)


def drum(b,x,y,z,r,h,stone):
    lathe(b,x,y,[(z,r),(z+h*.091,r),(z+h*.123,r*.907),
                 (z+h*.911,r*.907),(z+h*.96,r),(z+h,r)],stone,8,pi/8)


def cap(b,x,y,z,r):
    lathe(b,x,y,[(z,r*1.109),(z+r*.12,r*1.114),(z+r*.163,r*.953),
                 (z+r*.56,r*.956),(z+r*.831,r*.791),(z+1.038*r,.516*r),
                 (z+r*1.18,.244*r),(z+r*1.359,r*.11)],metal,12)
    b.vertical(x,y,z+r*1.214,z+r*1.751,.036,gilt,n=6)
    b.vertical(x,y,z+r*1.557,z+r*1.856,.081,gilt,.073,n=8)
    b.vertical(x,y,z+r*1.84,z+r*2.146,.031,iron,n=4)


def chip(b,x,y,z,r,m):
    polygon(b,[(x-r,z),(x,z-1.254*r),(x+r,z),(x,z+1.254*r)],y,.019,m)


hall=city_parts()
hall.block(0,3.609,2.785,5.21,5.612,5.559,cream)
hall.block(0,3.103,.124,5.609,6.664,.274,white)
for i in range(4):
    hall.block(0,-.319-i*.23,.228-.061*i,4.193+i*.214,.257,.08,white)
for h,t,w,m in [
        (.331,.146,5.473,sand),(.419,.052,5.623,lintel),
        (1.836,.071,5.491,sand),(1.987,.183,5.582,cream),
        (2.108,.063,5.688,lintel),(3.614,.131,5.501,sand),
        (3.742,.107,5.668,lintel),(4.916,.174,5.417,sand),
        (5.067,.163,5.685,lintel),(5.181,.086,5.572,red),
        (5.634,.992,5.322,cream),(6.153,.046,5.422,red),
        (6.236,.091,5.567,lintel),(6.293,.052,5.514,sand)]:
    hall.block(0,3.218,h,w,6.539+(w-5.322)*.412,t,m)
frieze(hall,0,3.146,[(6.184,4.896,5.792),(6.933,.528,3.266)],blue)
def loggia(b,label):
    # The loggia projects across the full width of the civic block.
    b.vs=[(x*1.227,y,z) for x,y,z in b.vs]
    put(b,label,.587)


loggia(hall,'Ratusz • Dom Miejski')


group('12  •  Loggia')
col=city_parts()
for s in [-1,1]:
    col.block(s*2.267,.419,2.626,.686,1.023,4.544,cream)
    col.block(s*2.511,-.068,2.624,.176,.221,4.524,sand)
    for k in range(6):
        x,z=s*2.239,.521+.764*k
        col.block(x,-.104,z+.302,.48,.035,.656,lintel)
        if k%2:
            arch(col,x,-.125,z+.012,.382,.611,.166,fresco)
            coin(col,x,-.129,z+.437,.084,cream,.015,9)
            polygon(col,[(x-.132,z+.078),(x+.142,z+.078),
                         (x+.061,z+.361),(x-.08,z+.362)],-.147,.009,sand)
        else:
            chip(col,x,-.135,z+.301,.174,sand)
            chip(col,x,-.147,z+.301,.108,red)
for k,(lo,hi,n,r) in enumerate([(.434,1.823,3,.095),(2.114,3.571,3,.083),(3.788,4.861,6,.049)]):
    span=3.763/n
    rise=span*.422
    z=hi-rise
    for j in range(n+1):
        x=span*(j-n*.5)
        for a,c,w,m in [(lo-.039,lo+.154,1.541,sand),(lo+.124,lo+.214,1.396,lintel),
                        (lo+.184,z-.147,1.,cream),(z-.174,z-.132,1.127,sand),
                        (z-.132,z-.053,1.273,cream),(z-.091,z+.012,1.561,lintel)]:
            col.vertical(x,.004,a,c,w*r,m,n=10)
        if k and j<n:
            for dz in [lo+.085,lo+.276]:
                col.block(x+span/2,.007,dz,span,.108,.043,white)
            for i in range(1,5):
                col.vertical(x+i*span/5,.006,lo+.089,lo+.258,.027,white,.019,n=6)
        if j>=n:
            continue
        u=x+span/2
        # Deep soffits and recessed timber doors cast shadows across the stairs.
        w=span/2-r*.693
        for rad,offset,depth,m in [(w,-.094,.798,sand),(w-.004,-.116,.068,lintel)]:
            archivolt(col,u,offset,z,rad,rise,.097 if depth>.4 else .071,depth,m,
                      steps=14 if n==3 else 9)
        for side in (-1,1):
            x1=u+side*(w+.018)
            x2=u+side*.219*w
            polygon(col,[(min(x1,x2),hi+.004),(max(x1,x2),hi+.004),
                         (x1,z+.119)],-.031,.484,cream)
        arch(col,u,.797,lo,.643*span,hi-lo-.151,.28*span,pick([honey,light,glass]))
        for t in (-1,0,1):
            col.block(u+t*span*.309,.765,(lo+hi)/2-.159,.037,.058,hi-lo-.244,iron)
        for zline in (hi-.414,(hi+lo)/2-.14):
            col.block(u,.764,zline,span*.615,.062,.043,iron)
        if not k:
            col.vertical(u,.347,z+.119,z+.387,.012,iron,n=4)
            col.vertical(u,.347,z-.065,z+.131,.063,bright,.086,n=6)
            lamp('Podcienia',xyz(*rynek(.587+u*1.227,.347),z-.083),1.239,.209,
                 'ffbd71',xyz(*rynek(.587+u*1.227,-.272),.342))
        if j:
            coin(col,x,-.089,hi-.137,.118 if n==3 else .07,red)
            coin(col,x,-.122,hi-.128,.086 if n==3 else .047,lintel)
for i in range(9):
    x=(i-4)*.553
    arch(col,x,-.061,5.254,.498,.861,.214,[fresco,sand,red][i%3])
    arch(col,x,-.066,5.296,.435,.766,.181,[sand,red,cream][i%3])
    coin(col,x,-.071,5.858,.101,sand,.025,9)
    col.block(x,-.089,5.956,.152,.05,.044,gilt)
    polygon(col,[(x-.138,5.331),(x+.152,5.331),(x+.089,5.771),(x-.081,5.741)],
            -.107,.039,[cream,fresco,red][i%3])
    col.block(x,-.079,5.304,.436,.067,.04,lintel)
for i in range(23):
    x=(i-11)*.226
    col.vertical(x,.007,6.263,6.482,.055,cream,.072,n=6)
    col.vertical(x,.007,6.454,6.528,.08,sand,n=6)
    if i%2:
        col.vertical(x,.007,6.505,6.683,.056,lintel,.012,n=6)
loggia(col,'Ratusz • arkady i fryz')


group('13  •  Koziołki')
tops=city_parts()
for x in [-2.344,2.344,0]:
    mid=not x
    top,r,y=(7.734,.553,.294) if mid else (7.186,.344,.211)
    drum(tops,x,y,6.122,r,top-6.122,cream)
    for j in range(8):
        a=j*pi/4
        if mid and j==6:
            continue
        u,v=x+cos(a)*r*.85,y+sin(a)*r*.85
        tops.vertical(u,v,top-.447,top-.171,.061,blue,n=6)
        tops.vertical(u,v,top-.194,top-.128,.061,blue,.019,n=6)
    for z in [top-.61,top-.07]:
        lathe(tops,x,y,[(z,r*1.01),(z+.053,r*1.062)],red,8,pi/8)
    cap(tops,x,y,top,r)
    if mid:
        face(tops,x,-.211,7.146,.391)
        tops.block(0,-.276,6.678,.519,.151,.264,iron)
        tops.block(0,-.419,6.496,1.068,.655,.086,sand)
        for side in [-1,1]:
            tops.block(side*.255,-.561,6.656,.246,.098,.118,lintel)
            tops.tube((side*.156,-.556,6.672),(side*.067,-.552,6.77),.061,lintel,.049,n=6)
            tops.tube((side*.081,-.582,6.801),(side*.126,-.576,6.865),.021,gilt,.005,n=5)
            for u in [.173,.337]:
                tops.vertical(side*u,-.582,6.531,6.638,.018,white,n=4)
for side in [-1,1]:
    for i in range(11):
        y=.581+i*.548
        tops.vertical(side*2.565,y,6.303,6.49,.095,white,n=6)
        tops.vertical(side*2.565,y,6.468,6.659,.113,sand,.033,n=6)
        if i%2:
            tops.vertical(side*2.565,y,6.648,6.73,.064,red,n=6)
loggia(tops,'Ratusz • zegar i koziołki')

spire=city_parts()
spire.block(0,0,7.377,2.402,2.296,2.593,red)
for side in [-1,1]:
    for y in [-1.118,1.118]:
        spire.block(side*1.118,y,7.439,.186,.174,2.522,sand)
    for u in [-.811,-.422,.422,.811]:
        arch(spire,u,-1.151,7.521,.183,.68,.094,iron)
        spire.block(side*1.206,u,7.801,.028,.164,.52,iron)
    spire.block(0,side*1.193,7.512,2.357,.118,.097,lintel)
for z,w,h,m in [(8.602,2.514,.151,sand),(8.764,2.685,.164,lintel),
                (8.911,2.403,.145,red),(9.803,2.246,1.791,cream),
                (10.618,2.381,.144,sand),(10.712,2.471,.088,lintel)]:
    spire.block(0,0,z,w,w,h,m)
for x in [-.984,.984]:
    for y in [-.984,.984]:
        spire.block(x,y,9.754,.314,.314,1.578,sand)
        spire.block(x,y,9.751,.332,.326,1.427,lintel)
for i in range(4):
    dial=city_parts()
    face(dial,0,-1.134,9.827,.614)
    put(dial,'Zegar wieżowy',.587,4.110,-.199,i*pi/2)

for z,r,dep,tint in [(10.773,1.176,.128,green),(10.892,1.252,.101,metal),
                      (10.973,1.061,.347,metal),(11.497,.923,.161,green),
                      (12.717,.926,.138,metal),(12.861,1.03,.127,green),
                      (13.816,.688,.119,metal),(13.93,.757,.073,green)]:
    drum(spire,0,0,z,r,dep,tint)
for i in range(8):
    a=i*pi/4+pi/8
    x,y=cos(a),sin(a)
    spire.vertical(x*.83,y*.83,11.166,12.719,.071,green,n=6)
    spire.vertical(x*.83,y*.83,11.332,11.684,.109,metal,n=5)
    spire.vertical(x*.83,y*.83,12.546,12.714,.106,gilt,n=5)
    spire.vertical(x*.608,y*.608,12.933,13.843,.057,metal,n=6)
    spire.vertical(x*1.073,y*1.073,10.817,11.187,.052,iron,n=5)
    spire.tube((x*1.073,y*1.073,11.161),
               (cos(a+pi/4)*1.073,sin(a+pi/4)*1.073,11.161),.026,iron,n=4)
lathe(spire,0,0,[(11.449,.524),(11.911,.432),(12.658,.392)],blue,8,pi/8)
lathe(spire,0,0,[(13.975,.779),(14.091,.613),(14.252,.355),
                 (14.651,.176),(15.293,.068)],metal,8,pi/8)
spire.vertical(0,0,15.214,15.801,.034,gilt,n=5)
spire.vertical(0,0,15.325,15.529,.108,gilt,.086,n=8)
polygon(spire,[(-.34,15.891),(-.385,16.061),(-.149,15.986),(-.064,15.913),
               (0,16.072),(.103,16.011),(.1,15.947),(.344,16.034),(.294,15.868),
               (.084,15.783),(.111,15.691),(-.076,15.691),(-.023,15.763)],-.011,.051,gilt)
# Keep the face circular, shortening the two lantern stages slightly
# so the eagle clears the time control on a shorter phone.
spire.vs=[(x,y,z-.199-.086*max(0,z-10.774)) for x,y,z in spire.vs]
put(spire,'Wieża • orzeł',.587,4.11)

for side in [-1,1]:
    wall=city_parts()
    for j in range(4):
        x=-1.956+j*1.286
        for i,z in enumerate([.521,2.361,3.978]):
            h=1.056 if i<2 else .711
            wall.block(x,-.009,z+h/2,.662,.071,h+.144,sand)
            wall.block(x,-.063,z+h/2,.562,.052,h+.058,lintel)
            wall.block(x,-.099,z+h/2,.406,.047,h,pick(lamps))
            wall.block(x,-.134,z+h/2,.033,.041,h,iron)
            wall.block(x,-.134,z+h*.689,.44,.041,.041,lintel)
            wall.block(x,-.135,z-.046,.718,.218,.081,white)
        wall.block(x,-.053,5.593,.793,.047,.477,red)
        for k in range(3):
            chip(wall,x+(k-1)*.234,-.092,5.593,.092,cream)
    put(wall,'Ratusz • sale',.587+side*3.193,3.631,0,side*pi/2)


group('14  •  Domki budnicze')
brick,clay,deep='b34829','d86531','8f382b'


def pantiles(tone):
    name='Dachówka • '+tone
    city_bond(surface(name,tone,.713,texture=('693933',(4.87,4.91,3.682),.016)),
              course=.107)
    return name


tiles=[pantiles(tone) for tone in (brick,deep,'b65333','973a24','a94331','ca4f22')]
plaster=['7bab85','ffe4a6','cb6441','6297ad','ecad4b','ca6a6b',
         'c1c757','467f7c','e28448','e5ca81','ae5754','5f91b1']
chalk=['f3deba','efc083','ecd69c','a24131','a36750','f5e8cd','768691','5d8582']


def window(b,x,y,z,w,h,wall,tint,mullions=True):
    b.block(x,y,z,w+.107,.068,h+.081,wall)
    b.block(x,y-.033,z,w+.043,.053,h+.036,iron)
    b.block(x,y-.068,z,w,.025,h,tint)
    if mullions:
        b.block(x,y-.092,z,.021,.024,h,wall)
        b.block(x,y-.094,z+h*.147,w,.028,.028,wall)
    b.block(x,y-.051,z-.5*h-.043,w+.168,.201,.066,wall)


def shell(b,w,d,h,tint,roof,rise,detail=True):
    """Masonry gable and two pans of red pantiles."""
    polygon(b,[(-w/2,h-.106),(w/2,h-.106),(0,h+rise)],0,d,tint)
    for s in [-1,1]:
        x=s*(w/2+.046)
        def beam(y,front,m):
            b.tube((0,y,h+rise+front),(x,y,h-.024+front),.044,m,n=6)
        polygon(b,[(0,h+rise-.061),(x,h-.1),(x,h+.011),
                   (0,h+rise+.057)],-.061,d+.174,roof)
        beam(-.071,.032,lintel)
        if detail:
            for j in range(1,10):
                t=j/10
                b.tube((t*x,-.056,h+rise*(1-t)+.084-.041*t),
                       (t*x,d+.121,h+rise*(1-t)+.084-.041*t),.021,roof,n=5)
    b.tube((0,-.167,h+rise+.071),(0,d+.177,h+rise+.071),.051,brick,n=6)
    if detail:
        b.block(.137,d*.707,h+rise-.022,.287,.213,.831,sand)
        b.block(.137,d*.707,h+rise+.337,.349,.311,.063,red)
        b.block(.137,d*.707,h+rise+.421,.332,.29,.077,white)


def booth(left,w,h,tint,i):
    b=city_parts()
    a,x=w/2,left+w/2
    depth=4.961+uniform(-.44,.44)
    floors=3 if h>4.354 else 2
    s=(h-1.511)/floors
    stripe=pick([cream,lintel,'ffd784'])
    b.block(0,depth/2,(h+1.345)*.5,w,depth,h-1.345,tint)
    b.block(0,(depth+.812)/2,.694,w,depth-.811,1.365,sand)
    for z,m,dep,extra in [(1.478,stripe,.116,.034),(1.579,red,.047,.023),
                          (h-.126,sand,.091,.041),(h-.056,stripe,.113,.122)]:
        b.block(0,depth/2,z,w+extra,depth+extra,.074,m)
    for j in range(floors):
        low=1.538+s*j
        for t in [-1,1]:
            u=t*w*.229
            win=w*.213
            window(b,u,-.031,low+s*.503,win,s*.529,stripe,pick(lamps))
            if not j and (i+t)%3:
                b.block(u,-.162,low+s*.209,win+.115,.154,.107,iron)
                b.block(u,-.148,low+s*.286,win+.135,.22,.111,'386036')
                for k in [-1,0,1]:
                    b.vertical(u+k*.116,-.259,low+s*.283,low+s*uniform(.313,.385),
                               .036,pick(['bf2750','f5bc36','f0e4d1']),n=5)
        if i%4==1:
            for k in range(4):
                chip(b,0,-.022,low+(.191+.193*k)*s,.073,stripe)
            b.block(0,-.036,low+.053,w,.063,.069,stripe)
        if i%4==2:
            for v in range(3):
                for k in [-1,0,1]:
                    u=(a-.093)*k
                    chip(b,u,-.041,low+(.224+.296*v)*s,.077,stripe)
                    chip(b,u,-.066,low+(.224+.296*v)*s,.039,red)
            b.block(0,-.041,low+.037,w,.066,.119,cream)
        if i%4==3:
            for u in [-a+.037,0,a-.037]:
                b.block(u,-.021,low+s*.51,.073,.063,s*.977,stripe)
            for k in range(3):
                coin(b,(k-1)*w*.312,-.011,low+s*.896,.078,cream,.041,8)
        if i%4==0:
            b.block(0,-.023,low+.074,w,.084,.083,stripe)
            for j2 in range(6):
                chip(b,w*(j2-2.5)/6,-.069,low+.082,.063,red)
    # The portico is a continuous arcade with one capital at each boundary.
    z=1.267-a*.695
    for u in [-a,a]:
        if u==-a and i:
            continue
        b.vertical(u,0,.081,z,.097,sand,.077,n=9)
        b.vertical(u,0,.016,.247,.146,white,.137,n=8)
        b.vertical(u,0,z-.097,z+.02,.119,lintel,.14,n=8)
    archivolt(b,0,-.111,z,a-.077,1.21-z,.114,.943,cream)
    for t in [-1,1]:
        polygon(b,[(t*a,z+.011),(t*a,1.356),(0,1.362),(0,1.239),
                   (t*a*.611,1.166)],-.029,.883,tint)
    b.block(0,.767,.536,w*.791,.073,1.046,pick([honey,light,light,bright]))
    for k in (-1,0,1):
        b.block(k*w*.361,.712,.53,.053,.09,1.039,iron)
    b.block(0,.712,.803,w*.792,.091,.046,iron)
    if i%2:
        b.tube((a-.06,-.021,1.454),(a-.06,-.611,1.454),.021,iron,n=5)
        b.tube((a-.06,-.504,1.454),(a-.06,.011,1.723),.018,iron,n=5)
        b.tube((a-.109,-.464,1.281),(a-.003,-.464,1.281),.141,metal,n=8)
        b.tube((a-.117,-.464,1.281),(a+.006,-.464,1.281),.104,gilt,n=8)
    capline=uniform(.774,1.171)
    shell(b,w,depth,h,tint,pick(tiles),capline)
    if i%3==1:
        for r,m in [(.226,cream),(.147,iron),(.115,honey)]:
            coin(b,0,(r-.236)*.42,h+.326,r,m,.043,10)
    else:
        arch(b,0,-.103,h+.091,.213,.368,.105,honey)
        archivolt(b,0,-.163,h+.354,.121,.093,.064,.128,stripe,steps=6)
        for t in [-1,1]:
            b.block(t*.158,-.085,h+.23,.061,.122,.277,stripe)
    put(b,'Podcienia • dom '+str(i+1),x,-.396)
    if not i%3:
        lamp('Rynek • łuki',xyz(*rynek(x,.126),1.157),.896,.193,
             'ffbb6e',xyz(*rynek(x,-.467),.097))


edge=-2.972
for i,(w,h,color) in enumerate([
        (1.284,4.71,6),(1.184,4.611,5),(1.34,4.274,1),(1.257,4.773,7),
        (1.392,4.621,4),(1.253,4.214,3),(1.512,4.821,10),(1.193,4.757,1),
        (1.391,4.643,8),(1.326,4.417,0),(1.171,4.851,9),(1.169,4.217,8)]):
    booth(edge-w,w-.014,h,plaster[color],i)
    edge-=w


group('15  •  Góra Przemysła')
# Heavier brick-built silhouettes against the light upper tier of the old town.
hill=District('Góra Przemysła',1295,.192)
castle=city_parts()
wall_brick,tiles_dark='b4694a','8f4935'
castle.block(0,0,.131,19.479,10.172,.442,wall_brick)
for h,w,d,rise,tint in [(1.103,19.479,10.172,1.603,'667842'),(2.717,16.651,8.146,1.832,'8a9b49'),
                       (3.989,14.613,7.109,1.182,'695f3c')]:
    castle.block(0,0,h,w,d,rise,tint)
castle.block(0,0,5.618,13.693,4.915,2.104,wall_brick)
for i in range(3):
    x=2.013+1.771*i
    castle.block(x,0,7.253,1.84,4.864,2.108,sand)
    polygon(castle,[(x-.916,8.233),(x+.916,8.233),(x,9.736)],-2.467,4.971,sand)
    for s in [-1,1]:
        polygon(castle,[(x,9.697),(x+s*.97,8.195),(x+s*.97,8.336),(x,9.813)],
                -2.556,5.118,tiles_dark)
    for k in range(2):
        y=7.922+k*.937
        for dx in ([-.491,0,.491] if not k else [-.227,.227]):
            castle.block(x+dx,-2.517,y,.223,.141,.462,iron)
    for k in [-1,1]:
        castle.block(x+.816*k,-2.484,7.728,.107,.147,2.236,lintel)
frieze(castle,-2.707,.067,[(6.599,8.39,5.215),(7.743,7.138,.21)],tiles_dark)
castle.block(-3.344,.283,7.224,2.963,3.018,6.694,wall_brick)
for i in [-1,1]:
    for j in [-1,1]:
        castle.block(-3.344+i*1.421,.283+j*1.476,7.847,.261,.251,5.332,'b37553')
for x in [-.826,0,.826]:
    for z in [7.536,8.839,9.73]:
        castle.block(x-3.344,-1.249,z,.197,.134,.406,iron)
for side in [-1,1]:
    for i in range(5):
        q=.646*(i-2)
        castle.block(q-3.344,.283+side*1.437,10.772,.33,.27,.465,wall_brick)
        castle.block(side*1.418-3.344,q+.283,10.798,.27,.33,.46,wall_brick)
castle.block(-3.344,.283,10.393,3.118,3.133,.158,sand)
frieze(castle,-3.344,.283,[(10.773,2.634,2.634),(12.381,.032,.032)],tiles_dark)
for i in range(17):
    x=(i-8)*.797
    castle.block(x,-2.461,5.866,.204,.084,.606,iron)
    castle.block(x,-2.515,5.608,.317,.044,.046,sand)
castle.vs=[(x*.875,y*.872,z*.766) for x,y,z in castle.vs]
hill.finish(castle,-7.526,31.919,0,.137)
for j in range(2):
    for i in range(11):
        # Two planted terraces on the actual steps of the castle hill.
        x=(i-5)*(1.487-.167*j)
        d=-4.004+.74*j+.122*sin(i*1.932)
        city_tree(*turn(-7.526,31.919,.137,x,d),(1.437,2.781)[j],
                  uniform(1.631,2.491)-.727*j,1.343,twigs=False)

porcelain=['dec5ac','dbc28d','d69a7b','b05b42','be7149','d5ab95',
           'd67a58','edcc91','d99281','b8876d','e1bba5','e4b698']
roofs=[*tiles,*(pantiles(t) for t in ('983e29','7d4139','83594a','b85e41')),blue,pantiles('663a30')]
group('16  •  Mury obronne')
blocks=Plots()
for j,(d,haze,factor) in enumerate([(10.411,.061,.891),(15.177,.089,.916),(19.95,.131,.867),
                                     (24.74,.169,.814),(33,.244,.837),
                                     (40,.281,.926),(46,.367,.811)]):
    row=District('Podgrodzie',1465+j,haze,spaced_dormers=True)
    towers={2:[-24.,14.497],4:[-19.97,9.351,23.148,40.]}.get(j,[])
    x=-47.13
    while x<48:
        w=uniform(2.579,4.317)*factor
        x+=uniform(.058,.418)
        u=x+w/2
        x+=w
        v=d+sin(.147*u+j)*.287
        if (j==0 and -22.191<u<12.178) or (23<v<36 and -18.84<u<5):
            continue
        if any(abs(u-X)<w/2+1.423 for X in towers):
            continue
        n=pick([3,4,4,4,4,5])
        h=uniform(.814,1.238)*factor*n
        angle=uniform(-.141,.163)
        width,depth=fit_plot(w,3.064,angle,overhang=.071)
        blocks.reserve(u,v,width,depth,angle)
        row.house(u,v,-.135,width,depth,h,n,pick(porcelain),pick(roofs),
                  angle,style=pick(['front','hip','hip','gable']),
                  dormers=j<3,bays=3,chimneys=1 if j<4 else 0)
        if j<4 and random()>.613 and (j or u<0 or u>19.5):
            city_tree(u-.747,d-2.372,-.054,uniform(1.861,3.916),1.147,twigs=False,blocks=blocks)
    for x in towers:
        row.lantern(x,d+.143,-.052,uniform(6.571,8.392),uniform(1.421,1.938),
                    pick([red,cream,sand]),metal,dome=j==2)
ridge('Wzgórze Świętego Wojciecha',1561,55.3,.786,.473,.613,('657a41','37442b'),trees=167)
ridge('Poznańskie',1578,76.7,1.431,.79,.765,('49563b','5e6b46'),trees=101)


group('17  •  Stary Rynek')
patio=city_parts()
# Small pale stone setts divided by broad granite lines. At this angle
# the carved channels and radial fans form a landing for shadow detail.
patio.block(-3.916,0,-.049,36.714,29.872,.104,grey)
for j in range(33):
    for i in range(38):
        x=i*.953-21.726
        d=j*.89-14.242
        if (-19.383<x<3.168) and (0<d<6.514):
            continue
        tint=pick(['bcaca4','baaaa0','c9b6a8','b8a699','c2a99d','b8a491','bfaba1'])
        patio.block(x,d,.007,.933,.869,.017,tint)
for w,y in [(.129,-11.782),(.187,-7.211),(.143,-2.048),(.176,7.931),(.218,11.711)]:
    patio.block(-3.924,y,.018,36.617,w,.017,white)
for x in [-19.982,-11.142,-3.386,3.686,9.852]:
    patio.block(x,-.029,.019,.121,29.774,.022,white)
for h in [2.906,3.287,3.778,4.281,4.485]:
    for j in range(48):
        a,v=j*tau/48,(j+1)*tau/48
        m=white if j%2 else grey
        patio.add([(7.453+r*cos(t),-6.521+r*sin(t),.033) for r,t in
                   [(h,a),(h+.157,a),(h+.157,v),(h,v)]],[(0,1,2,3)],m)
put(patio,'Ground cover • rynek')

column=city_parts()
lathe(column,0,0,[(.021,.642),(.092,.642),(.093,.477),(.144,.479),(.146,.347),(.217,.345),
                   (.312,.184),(.442,.146),(1.656,.12),(1.72,.185),(1.803,.19),
                   (1.829,.278),(1.889,.28)],white,8)
for k in range(8):
    a=k*pi/4
    column.tube((.14*cos(a),.14*sin(a),.313),(.119*cos(a),.119*sin(a),1.631),
                .022,sand,n=5)
column.vertical(0,0,.814,.846,.165,iron,n=8)
column.vertical(0,0,1.44,1.468,.145,iron,n=8)
for s in [-1,1]:
    column.vertical(s*.062,0,1.883,2.087,.044,granite,n=5)
column.vertical(0,0,2.039,2.329,.148,grey,.122,n=8)
column.vertical(0,0,2.321,2.48,.066,white,n=8)
column.tube((-.099,0,2.276),(-.239,0,2.441),.053,granite,n=5)
column.vertical(-.232,0,2.371,2.773,.024,white,n=4)
put(column,'Pręgierz • pod ratuszem',-2.683,-4.512)

# The Baroque corner fountain, with a fluted base and four jets.
basin=city_parts()
lathe(basin,0,0,[(0,1.999),(.094,2.),(.097,1.796),(.184,1.791),(.199,1.414),
                  (.417,1.409),(.419,1.463),(.471,1.469),(.492,1.297),(.362,1.28)],white,16)
basin.vertical(0,0,.342,.387,1.259,'78a6a2',n=16)
for i in range(12):
    a=i*pi/6
    basin.tube((1.341*cos(a),1.341*sin(a),.196),(1.341*cos(a),1.341*sin(a),.424),
               .136,sand,.102,n=6)
lathe(basin,0,0,[(.311,.688),(.561,.533),(.775,.331),(.81,.394),(.84,.583),(.978,.612),
                  (1.116,.436),(1.26,.287),(1.389,.212)],sand,10)
for i in range(4):
    a=(i+.5)*pi/2
    def jet(t):
        r=.381+t*.804
        return cos(a)*r,sin(a)*r,1.072+.341*t-1.022*t*t
    for q in range(7):
        basin.tube(jet(q/7),jet((q+1)/7),.024,'ccdbd7',n=4)
    basin.vertical(.337*cos(a),.337*sin(a),.582,.921,.12,white,.099,n=6)
for s in [-1,1]:
    basin.tube((s*.084,0,1.317),(s*.123,0,1.774),.107,white,.061,n=6)
    basin.vertical(s*.117,0,1.713,1.789+s*.15,.082,white,n=6)
    basin.tube((s*.12,0,1.706),(-.066,s*.219,1.624),.047,sand,.023,n=6)
    basin.tube((s*.096,0,1.681),(s*.237,0,1.821+s*.238),.051,white,.036,n=5)
put(basin,'Fontanna Prozerpiny',7.453,-6.521)

cafe=city_parts()
for i in range(8):
    x=-4.818-i*1.953
    y=-2.811-(i%2)*.196
    r=.837
    cafe.vertical(x,y,.028,.982,.022,iron,n=5)
    mat=pick(['f9ebca','e8d9ab','fff2cf','ded2ac'])
    for j in range(8):
        a,b=tau*j/8,tau*(j+1)/8
        pts=[(x+r*cos(t),y+r*sin(t),z) for z in [.926,.873] for t in [a,b]]
        cafe.add(pts+[(x,y,1.147)],[(0,1,4),(0,2,3,1)],mat if not j%2 else 'f2debf')
        cafe.tube((x,y,1.161),pts[0],.009,white,n=4)
    cafe.vertical(x,y,1.138,1.199,.028,iron,n=5)
    cafe.vertical(x,y,.294,.326,.288,red,n=8)
    for k in range(3):
        a=k*tau/3
        u,v=x+.451*cos(a),y+.451*sin(a)
        cafe.vertical(u,v,.04,.198,.089,iron,.117,n=5)
        cafe.block(u,v,.204,.221,.217,.042,sand)
        cafe.vertical(u+.106*cos(a),v+.106*sin(a),.172,.394,.045,sand,n=5)
    if i in (1,3,7):
        lamp('Kawiarnia',xyz(*rynek(x,y),.671),.881,.146,'ffc477',xyz(*rynek(x,y-.1),.047))
put(cafe,'Kawiarnie • pod parasolami')

for x in [-19.706,-13.872,-8.015,-2.929,4.057]:
    city_lamp(*rynek(x,-1.418),.037,1.422,'double',power=1.384,rot=bearing)
    if x<-4:
        u=max(x,-17.692)
        city_planter(*rynek(u,-4.38),.019,1.487,.516,.26,mat=sand,rot=bearing)
for side in [-1,1]:
    for j in range(6 if side<0 else 4):
        u,v=(-20.387 if side<0 else 12.893),j*4.121-11.218
        city_lamp(*rynek(u,v),.019,1.663,'classic',power=1.472,rot=bearing+pi/2)
        if j%2 and (side<0 or j<3):
            garden=rynek(u+.147,v+1.874)
            city_planter(*garden,.019,2.337,.651,.287,mat=grey,rot=bearing+pi/2)
            city_tree(*garden,.281,uniform(2.373,2.998),1.34,twigs=False)
walk=[]
for i in range(26):
    lane,slot=divmod(i,9)
    x=-17.988+slot*2.311+uniform(-.731,.726)
    d=-10.371+lane*2.183+uniform(-.627,.617)
    walk.append((*rynek(x,d),.021,pick([1,2,2,3])))
for x,d,n in [(-1.126,-1.746,2),(.027,-2.348,1),(.836,-2.501,2),(1.347,-1.657,2),
              (.339,-4.15,2),(-3.717,-4.46,1),(3.91,-6.37,3),(4.305,-7.391,2),
              (3.727,-3.443,1),(7.112,-3.199,3),(8.584,-3.211,2),(9.234,-2.848,1),
              (9.478,-.749,3),(8.266,1.74,2),(6.472,1.421,3),(4.781,4.248,2),
              (5.155,5.737,1),(6.144,-8.551,2),(7.741,-9.126,1),(9.146,-8.31,2)]:
    walk.append((*rynek(x,d),.021,n))
strollers('Spacer • rynek',1986,walk,['c43b32','323f56','e6b022','355047','355073',
                                      'ebe6c9','f9f2cd','bb484d','2d3846'],.407)


group('18  •  Kamienice')
def tenement(x,y,bearing_local,w,h,floors,i,facade):
    b=city_parts()
    pan=pick(tiles)
    depth=3.639
    m=pick([lintel,cream,white])
    b.block(0,depth/2,h/2,w,depth,h,facade)
    for z,g,t in [(.109,.21,grey),(1.302,.11,m),(1.421,.041,sand),
                  (h-.16,.083,m),(h-.08,.036,sand),(h+.031,.098,m)]:
        b.block(0,depth/2,z,w+.03,depth+.176,g,t)
    # One broad, curved frontispiece in three among the plain step gables.
    a=w/2
    bays=3 if w>2.96 else 2
    gap=(w-.289)/bays
    scale=(h-1.442)/(floors-1)
    for side in [-1,1]:
        b.block(side*(a-.131),-.043,h*.517,.163,.114,h*.876,m)
        for k in range(6):
            b.block(side*(a-.159),-.099,.18+k*.201,.286,.043,.132,white)
    for j in range(bays):
        u=gap*(j-(bays-1)/2)
        wid=min(.682,gap*.659)
        k=pick([glass,glass,honey,light,honey])
        arch(b,u,-.023,.104,wid,1.054,.269,k)
        archivolt(b,u,-.133,.889,wid/2,.267,.089,.155,m,8)
        for s in [-1,1]:
            b.block(u+s*(wid/2+.043),-.069,.536,.087,.129,.917,m)
            if not j:
                b.block(u+s*.122,-.061,.436,.212,.047,.826,iron)
                b.block(u+s*.122,-.091,.529,.118,.032,.428,'835436')
        b.block(u,-.091,.881,wid,.076,.052,iron)
        for level in range(floors-1):
            z=1.423+scale*(level+.471)
            width=wid*.721
            window(b,u,-.031,z,width,scale*.554,m,pick(lamps),i<8)
            if level==0:
                b.block(u,-.075,z+.352*scale,width+.26,.24,.057,m)
                if i%3==1:
                    polygon(b,[(u-.382,z+.397*scale),(u+.382,z+.397*scale),
                               (u,z+.483*scale)],-.139,.089,m)
    if i%3!=2:
        shell(b,w,depth,h,facade,pan,h*.347,False)
        b.block(0,depth*.677,h+h*.324,.244,.337,.813,red)
        b.block(0,depth*.677,h+h*.399,.316,.426,.066,grey)
        for j in range(3):
            for s in [-1,1]:
                u=s*w*(.391-j*.117)
                z=h+(j+1)*.107*h
                b.block(u,-.014,(h+z)/2,w*.238,.169,z-h,facade)
                b.block(u,-.033,z,w*.292,.227,.058,m)
                if not i%3:
                    b.vertical(u,-.042,z+.016,z+.177,.066,sand,.037,n=6)
                    b.vertical(u,-.042,z+.143,z+.239,.083,m,.051,n=6)
        for s in [-1,1]:
            window(b,s*w*.118,-.096,h+.331,.28,.429,m,honey,False)
        coin(b,0,-.111,h+h*.213,.211,m,.062)
        coin(b,0,-.184,h+h*.213,.141,iron,.018)
    else:
        frieze(b,0,depth/2,[(h+.036,w+.076,depth+.101),(h+1.312,w-.383,.19)],pan)
        for s in [-1,1]:
            for j in range(2):
                u=w*(j-.5)*.513
                v=depth*.5+s*1.12
                b.block(u,v,h+.516,.52,.646,.611,sand)
                b.block(u,v+s*.315,h+.529,.291,.083,.356,glass)
                b.block(u,v,h+.865,.67,.864,.111,red)
    # Sash windows turn the corner towards the openings between blocks.
    for s in [-1,1]:
        for v in [.691,1.749,2.935]:
            for k in range(floors):
                z=.737+scale*k
                b.block((a+.009)*s,v,z,.068,.52,scale*.621,cream)
                b.block((a+.052)*s,v,z,.036,.401,scale*.497,pick(lamps))
    put(b,'Kamienica • szczyt',x,y,.014,bearing_local)


def row_of_houses(u,v,rot,lots):
    offset=0
    for i,(w,h,n,tint) in enumerate(lots):
        x,y=turn(u,v,rot,offset+w*.5,0)
        tenement(x,y,rot,w-.043,h,n,i,tint)
        offset+=w


row_of_houses(5.982,3.057,0,[(3.184,5.421,4,'de8561'),(2.911,4.843,4,'769a88'),
                            (2.413,4.191,3,'e8c691')])
row_of_houses(14.227,2.317,-pi/2,[(3.243,4.822,4,'d0b49b'),(3.121,4.213,3,'eeaf75'),
                                 (2.946,4.931,4,'bf6553'),(3.332,4.194,3,'cab4a1'),
                                 (3.177,4.73,4,'94a9a2'),(2.813,4.167,3,'de955d')])
row_of_houses(-21.5,-14.337,pi/2,[(3.242,4.172,3,'b17647'),(3.151,4.341,3,'d0ab84'),
                                  (3.256,4.179,3,'dfc4a3'),(3.191,4.842,4,'849d7f'),
                                  (3.39,4.513,4,'b76a4f'),(2.921,4.273,3,'d98664'),
                                  (3.12,4.61,3,'86a7a8')])
for x,y in [(-19.337,-4.075),(-19.17,.831),(-18.643,5.81),(5.372,3.617),(13.543,1.177)]:
    city_tree(*rynek(x,y),.007,uniform(3.236,4.713),1.618,twigs=False)
    city_lamp(*rynek(x-.45,y-.734),.002,1.34,'classic',power=1.068,rot=bearing)
for j in range(6):
    x,d=rynek(6.398+j*1.219,2.275)
    city_planter(x,d,.023,.759,.381,.227,mat=grey,rot=bearing)

# The builders' houses have a thin end wall around the last arcade.
sidewall=city_parts()
for i in range(4):
    for j in range(3):
        u=(i-1.5)*.878
        window(sidewall,u,-.086,1.979+j*.864,.367,.5,cream,pick(lamps),False)
sidewall.block(0,-.031,1.333,4.379,.156,.103,white)
sidewall.block(0,-.031,4.121,4.326,.132,.126,white)
put(sidewall,'Podcienia • ściana boczna',edge+.002,2.191,0,-pi/2)


group('19  •  Ulice śródmieścia')
streets=city_parts()
for sign in [-1,1]:
    # End the side streets at the first transverse avenue. The lower
    # blocks belong to the grid along the diagonal, including its parks.
    for j in range(3):
        row=District('Ulica Zamkowa',1848+j+5*sign,.048,spaced_dormers=True)
        x=(-26.392 if sign<0 else 19.021)+sign*(2.471+5.531*j)
        for k in range(6):
            v=4.163-3.841*k
            u,d=rynek(x,v)
            if d>5.387 or abs(u)>43.74:
                continue
            blocks.reserve(u,d,3.617,3.376,bearing-sign*pi/2)
            row.house(u,d,-.083,3.617,3.376,uniform(3.226,5.743),4,pick(porcelain),
                      pick(roofs),bearing-sign*pi/2,style=pick(['hip','front','gable']),
                      rise=uniform(1.111,1.964),bays=3,dormers=not k%2,roof_detail=True)
            if k%3==1:
                city_tree(*rynek(x-sign*2.242,v),.0375,uniform(2.538,4.644),1.13,
                          twigs=False,blocks=blocks)
        x-=sign*2.765
        streets.block(x,-5.983,-.021,1.498,23.611,.038,granite)
        for i in [-1,1]:
            streets.block(x+.523*i,-5.983,.014,.374,23.563,.047,grey)

# Open a long diagonal from the tower down between lower ridgelines.
# Its axis bends to the east after the third cross street.
market_axis=-9.686
for j in range(11):
    v=-24.39-j*10.11
    axis=market_axis if j<3 else -18.735
    streets.block(-18.84,v+4.88,-.021,77.773,3.509,.043,granite)
    streets.block(axis,v+.147,-.015,6.872,10.102,.044,granite)
    for side in [-1,1]:
        streets.block(axis+side*2.588,v+.219,.016,1.57,10.274,.061,pink)
        for k in range(3):
            x,y=rynek(axis+side*2.594,v+(k-1)*2.62)
            if not j:
                h=uniform(1.523,2.442)
            else:
                h=uniform(2.416,3.585)
            if j<9:
                city_tree(x,y,.267 if k==1 else .043,h,1.261,twigs=False)
            if k==1 and j<9:
                city_planter(x,y,.043,1.941,.914,.246,mat=grey,rot=bearing+pi/2)
        streets.block(-17.976,v+4.88+side*1.386,.011,71.738,.714,.048,pink)
        for k in range(4):
            if j>=6 and k>1:
                break
            u=axis+side*(3.75+k*10.418)
            if k:
                streets.block(u-side*.781,v,-.014,2.238,8.491,.033,granite)
            area=District('Śródmieście',1868+j+103*side+k,.014+.009*(k>1),spaced_dormers=True)
            park=(j,k,side) in [(1,0,1),(3,0,-1),(4,1,-1),(2,2,-1),(2,0,-1),(3,1,1),(5,0,1),(6,1,-1),(7,0,-1),(8,1,-1)]
            if park:
                x=u+side*4.301
                streets.block(x,v,-.017,8.936,6.633,.064,pick(['729144','7d8c4b','879440']))
                streets.block(x,v,.027,.868,6.581,.027,pink)
                streets.block(x,v,.031,8.911,.883,.026,pink)
                for sx in [-1,1]:
                    for sy in [-1,1]:
                        for m in range(2):
                            px,py=x+sx*uniform(1.132,3.466),v+sy*(1.096+m*1.369)
                            city_tree(*rynek(px,py),.032,uniform(2.336,4.015),1.236,twigs=False)
                        city_lamp(*rynek(x+sx*.538,v+sy*2.322),.043,1.227,'globe',
                                  power=.617,rot=bearing)
                continue
            for i in range(3):
                w=2.881
                center=u+(i+.5)*side*w
                for depth in [-1,1]:
                    x,y=rynek(center,v+1.836*depth)
                    if abs(x)>44.179 or (y<-71.917 and abs(x)>29.313):
                        continue
                    h=uniform(2.03,3.517) if not j else uniform(1.441,2.04)
                    rise=uniform(.919,1.463) if j else uniform(.741,1.061)
                    if not i and j>1 and k<2:
                        h+=.948
                    t=pick(porcelain+['768980','ab6334','c3b787'])
                    mat=pick(roofs)
                    bays=3 if k<2 else 2
                    f=max(2,round(h/1.018))
                    proj=pick(['hip','gable','front','front','gable'])
                    blocks.reserve(x,y,w-.177,3.184,bearing)
                    area.house(x,y,-.081,w-.177,3.184,h,f,t,mat,
                               bearing+(-pi if depth>0 else 0),style=proj,
                               rise=rise,bays=bays,dormers=not k or j<=2,chimneys=1,
                               roof_detail=k<2 and j<6)
                    if depth>0 or k>1 or j>6:
                        continue
                    # Folded sheet flashing, tiny ridge pots and a dormer
                    # on the roof slope seen between the house fronts.
                    b=city_parts()
                    if proj=='front':
                        b.tube((0,-1.688,h+rise-.026),(0,1.674,h+rise-.026),.047,brick,n=6)
                    b.block(.622,.396,h+rise-.357,.383,.362,1.225,red)
                    b.block(.622,.396,h+rise+.296,.448,.465,.124,white)
                    for s in [-1,1]:
                        b.vertical(.62+s*.104,.396,h+rise+.353,h+rise+.515,.083,
                                   pick([cream,red]),.069,n=6)
                    b.block(0,-1.627,h-.213,w-.076,.089,.052,white)
                    b.block(0,-1.648,h-.114,w-.076,.118,.051,iron)
                    for r in range(f):
                        for s in [-1,0,1]:
                            u1=s*w/3
                            z=h*(r+.22)/f-.071
                            b.block(u1,-1.658,z,.658,.184,.075,cream)
                            b.block(u1,-1.645,z+.526*h/f,.618,.121,.052,cream)
                    b.draw('Dach • kominy',x,y,-.081,bearing)
            if k<2:
                for i in range(2):
                    x,y=rynek(u-.527*side,v+2.513*(i*2-1))
                    if abs(x)<29 and y>-97:
                        city_lamp(x,y,.022,1.181,'classic',power=.719,rot=bearing)
                if j not in (0,3) or k:
                    for i in range(3):
                        x,y=rynek(u+side*(i+.481)*2.867,v+4.077)
                        if abs(x)<29 and y>-98:
                            city_tree(x,y,.035,uniform(2.261,3.582),1.297,twigs=False,blocks=blocks)
for j in range(34):
    x=-25.394+j*1.284
    if -12.887<x<-7.171:
        continue
    y=-17.574 if x>13 else -16.982-.679*cos(1.92*x)
    if j%4==0:
        city_lamp(*rynek(x,y),.006,1.309,'double',power=.938,rot=bearing)
    elif x>4 or x<-17.5 or (not j%6):
        city_tree(*rynek(x,y),-.043,uniform(1.857,3.126),1.207,twigs=False)
    else:
        city_planter(*rynek(x,y),-.024,1.171,.741,.265,mat=white,rot=bearing)
put(streets,'Ground cover • Śródmieście')


group('20  •  Iluminacja')
for side in [-1,1]:
    lamp('Loggia • światło',xyz(*rynek(.587+2.562*side,-1.869),1.146),16.372,.916,
         'ffcd92',xyz(*rynek(.587+2.412*side,0),3.143))
    lamp('Loggia • attyka',xyz(*rynek(.587+1.755*side,-1.124),4.831),8.473,.777,
         'ffdfb5',xyz(*rynek(.587+1.479*side,0),5.982))
    lamp('Zegar',xyz(*rynek(.587+1.867*side,1.936),8.232),12.617,.951,
         'ffcc8f',xyz(*rynek(.587+side*.557,3.11),9.834))
    lamp('Hełm',xyz(*rynek(.587+1.994*side,3.011),11.15),13.541,.855,
         'b2e4eb',xyz(*rynek(.587,4.011),12.938))
    lamp('Zamek',xyz(-7.495+side*3.532,26.973,4.089),23.891,2.626,
         'ffa46e',xyz(-7.671+side*3.113,30.11,5.146))
    lamp('Prozerpina',xyz(*rynek(7.49+side*.956,-6.734),.552),3.162,.414,
         '9dcde5',xyz(*rynek(7.416,-6.436),1.262))
lamp('Koziołki',xyz(*rynek(.672,-1.523),6.165),5.92,.525,
     'ffdd96',xyz(*rynek(.587,0),7.153))
for i in range(5):
    x=-5.031-i*3.144
    lamp('Kamieniczki',xyz(*rynek(x,-1.567),1.74),5.67,.911,
         'ffcf94',xyz(*rynek(x,-.326),3.183))


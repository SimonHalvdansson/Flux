"""Poznań • a high morning on the Stary Rynek.

A view looking north-west towards the loggia of the Ratusz, past the tiny
arcades of the Domki Budnicze. Distances in the central block are laid
out in square coordinates. The old streets follow the same bearings
beyond it, past Góra Przemysła to the lakes and woods of the plain.
"""
from math import cos, hypot, pi, radians, sin, tau
from random import Random

from mathutils import Vector

from civic import arch, archivolt, frieze, polygon, lathe, strollers
from city_districts import District
from city_plots import Plots, prune
from hillside import TreeSpan, aim_camera

distance,pitch,focus = 272.417,10.9,6.5
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,480.)
sc['orbit_target'] = tuple(xyz(0,0,focus))

import backdrop as bd  # reads the camera above

market = Random(1555)
uniform, pick = market.uniform, market.choice
bearing = .299
origin = (3.229,-2.184)


def turn(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a), d+u*sin(a)+v*cos(a)


def rynek(u,v):
    return turn(*origin,bearing,u,v)


def put(b,label,x=0,y=0,z=0,a=0):
    return b.draw(label,*rynek(x,y),z,bearing+a)


def linden(x, d, z, h, spread=1.3, *, blocks=None):
    """A street tree with the crown of city_tree, in fewer and broader leaves."""
    span,first = TreeSpan(x,d,z,leaves),len(leaves.vs)
    rng = Random(round(x*371)+round(d*1531)+round(h*79))
    b,root,up = city_parts(),xyz(x,d,z),Vector((0.,0.,1.))
    fork = Vector((rng.uniform(-.028,.028)*h,0.,.406*h))
    b.tube((0,0,0),fork,.025*h,'Bark',.014*h,5)
    small = h<2.
    for i in range(9):
        a = 2.4*i+rng.uniform(-.19,.19)
        out = (.137 if i<5 else .079 if i<8 else .016)*spread*h
        end = fork+Vector((out*cos(a),out*sin(a),(.146+.041*i)*h))
        if i<6:
            b.tube(fork,end,.012*h,'Bark',.004*h,3)
        for j in range(3 if small else 5):
            t = a+2.4*j
            joint = fork.lerp(end,rng.uniform(.62,.97))
            twig = end+Vector((cos(t)*spread,sin(t)*spread,0.))*rng.uniform(.028,.084)*h+up*rng.uniform(.013,.09)*h
            bud,core = root+xyz(*twig),root+xyz(*joint.lerp(twig,.71))
            for k in range(5):
                angle = t+2.399*k
                v = Vector((cos(angle)*spread,sin(angle)*spread,.44*sin(2*angle)))
                leaves.leaf(core,bud+v*h*.066,.037*h,angle+1.57,(0,2,4,1,0)[k],.03*h)
            # Three leaflets on every shoot. The lower ones droop and stay darker.
            for k in range(4):
                angle = t+2.399*k+rng.uniform(-.56,.56)
                slope = rng.uniform(-1.24,1.32)
                v = Vector((cos(angle),sin(angle),slope)).normalized()
                axis = Vector((v.x*spread,v.y*spread,v.z))
                side = Vector((-sin(angle),cos(angle),0.))
                shoot = axis*h*rng.uniform(.055,.092)
                shade = 2 if slope<-.38 else rng.choice((0,1,2,3,4))
                for m in range(3):
                    q = bud+shoot*(.3+.33*m)
                    tip = q+(axis+side*(-1)**m*rng.uniform(.59,1.32)-up*.391)*h*rng.uniform(.034,.05)
                    rib = q.lerp(tip,.57)+up*h*.01
                    wing = (tip-q).cross(up).normalized()*h*rng.uniform(.016,.025)
                    leaves.face([q,rib-wing,tip,rib+wing],shade if m else rng.choice((shade,0,1,2,4)))
    if blocks is not None:
        walls = list(blocks.walls(x,d,h*(.235*spread+.18)))
        if walls:
            prune(b.vs,0,0.,0.,walls)
            prune(leaves.vs,first,root.x,root.y,[(*xyz(u,v,0)[:2],r) for u,v,r in walls])
    span.finish()
    b.draw('Town • street tree',x,d,z)


def street_lamp(x, d, z, h, style='classic', *, power, rot=0., lit=True):
    """A street light. A double one shines as one lamp, an unlit one keeps its bright panes."""
    city_lamp(x,d,z,h,style,power=0,rot=rot)
    if lit:
        lamp('Promenade lamp',xyz(x,d,z+.824*h),power,.123*h,'ffc57f')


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
# The ground ends behind the square, where the far city begins.
grid_mesh('Road bed',52,61,lambda i,j:xyz(*rynek(-60.+i*2.04,-113.+j*2.03),-.048),grey)
# The paving of the square reaches farther back. It needs ground of its own: painted on the streets
# of the city kit it would leave them black.
grid_mesh('Road bed',18,2,lambda i,j:xyz(*rynek(-22.27+i*2.039,10.83+j*2.053),-.048),grey)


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


porcelain=['dec5ac','dbc28d','d69a7b','b05b42','be7149','d5ab95',
           'd67a58','edcc91','d99281','b8876d','e1bba5','e4b698']
roofs=[*tiles,*(pantiles(t) for t in ('983e29','7d4139','83594a','b85e41')),blue,pantiles('663a30')]
group('16  •  Poznań po Kiekrz')
blocks=Plots()
market.getrandbits(32*2937)  # the draws of the rows that stood here, to keep the square as it was


def bay(b, a, out, u, z, w, h, mat='smoke', x=0., y=0.):
    """A round-headed opening on the side a of a building whose walls stand `out` from (x, y)."""
    outline = [(-w/2,0.),(w/2,0.),(w/2,h-w/2),(.35*w,h-.15*w),(0.,h),(-.35*w,h-.15*w),(-w/2,h-w/2)]
    b.face([(x+(u+p)*cos(a)+out*sin(a),y+(u+p)*sin(a)-out*cos(a),z+q) for p,q in outline],mat)


def scroll(b, side, x, z, w, h, y, depth, mat):
    """The concave flank of a baroque gable, w wide at its foot."""
    outline = [(x,z),*((x+side*w*(1-sin(t)),z+h*(1-cos(t))) for t in (i*pi/10 for i in range(6)))]
    polygon(b,outline[::side],y,depth,mat)


def lancet(b, a, out, u, z, w, h, mat='smoke', x=0., y=0.):
    """A pointed panel on the side a of a building, like bay()."""
    outline = [(-w/2,0.),(w/2,0.),(w/2,h-.8*w),(.3*w,h-.3*w),(0.,h),(-.3*w,h-.3*w),(-w/2,h-.8*w)]
    b.face([(x+(u+p)*cos(a)+out*sin(a),y+(u+p)*sin(a)-out*cos(a),z+q) for p,q in outline],mat)


def saddle(b, x, y0, y1, w, z0, z1, mat):
    """A gable roof with its ridge towards the viewer."""
    a = w/2
    b.add([(x-a,y0,z0),(x+a,y0,z0),(x,y0,z1),(x-a,y1,z0),(x+a,y1,z0),(x,y1,z1)],
          [(0,2,5,3),(2,1,4,5),(0,1,2),(4,3,5)],mat)


def royal_castle():
    """The castle on Góra Przemysła as rebuilt in 2013: a corbelled brick tower beside three stepped gables."""
    b = city_parts()
    wall,tiles,pale,dark = 'ad6553','b4573a','ecdcc0','3a3230'
    # The hill in planted terraces behind a brick retaining wall.
    b.block(0.,0.,.1,17.,8.9,.34,wall)
    for z,w,l,h,tint in ((.84,17.,8.9,1.24,'667842'),(2.08,14.6,7.1,1.4,'7f8c4a'),(3.06,12.9,6.3,.9,'74844a')):
        b.block(0.,0.,z,w,l,h,tint)
    b.block(.6,-3.1,3.55,11.4,.24,.5,wall)
    b.block(.6,-3.1,3.82,11.5,.34,.07,pale)
    floor = 3.4
    x,y,w = -3.6,-.5,2.6
    b.block(x,y,5.5,w,w,4.3,wall)
    b.block(x,y,8.08,1.2*w,1.2*w,.62,wall)
    for a in (0.,pi/2,pi,-pi/2):
        for i in range(8):
            u = (i-3.5)*.158*w
            b.block(x+u*cos(a)+.545*w*sin(a),y+u*sin(a)-.545*w*cos(a),7.62,.075*w,.09*w,.34,pale)
        for i in range(6):
            u = (i-2.5)*.215*w
            b.block(x+u*cos(a)+.57*w*sin(a),y+u*sin(a)-.57*w*cos(a),8.5+.004*cos(a),.125*w,.06*w,.26,wall)
    frieze(b,x,y,[(8.3,.98*w,.98*w),(9.95,.22*w,.03*w)],tiles)
    lancet(b,0.,.5*w+.012,-.5,4.6,.56,1.6,'9b5746',x,y)
    for a in (0.,-pi/2):
        for u,z in ((-.5,4.75),(.45,5.3),(.45,6.6),(-.5,6.6)):
            bay(b,a,.5*w+.02,u,z,.3,.56,pale,x,y)
            bay(b,a,.5*w+.03,u,z+.05,.18,.46,dark,x,y)
    # Three houses in a row, each with its gable to the old town.
    for x,w,front,eave,top,rows in ((-.42,3.7,-2.2,6.,8.55,((6.2,6,.62),(6.98,4,.66),(7.8,1,.5))),
                                    (2.45,2.05,-1.9,5.6,7.35,((5.8,4,.56),(6.5,1,.56))),
                                    (4.4,1.85,-1.9,5.4,6.95,((5.6,4,.5),(6.24,1,.46)))):
        b.block(x,(front+2.3)/2,(floor+eave)/2,w,2.3-front,eave-floor,wall)
        saddle(b,x,front+.1,2.4,w+.16,eave,top-.42,tiles)
        steps = 6 if w>3 else 4
        for k in range(steps):
            q,z0,z1 = w*(1-k/steps),eave+(top-eave)*k/steps,eave+(top-eave)*(k+1)/steps
            b.block(x,front+.1,(z0+z1)/2,q,.26,z1-z0,wall)
            for s in (-1,1):
                b.block(x+s*(q/2-.5*w/steps/2),front+.1,z1+.02+.003*s,.5*w/steps+.04,.32,.05,pale)
        for z,n,h in rows:
            span = w*(1-(z+h*.6-eave)/(top-eave))
            for i in range(n):
                lancet(b,0.,-front+.036,(i-(n-1)/2)*span/n,z,min(.24,.62*span/n),h,pale,x)
        n = 3 if w>3 else 2
        for i in range(n):
            for z,h in ((3.75,.62),(4.75,.74)):
                u = (i-(n-1)/2)*w/n
                b.face([(x+u+p,front-.008,z+q) for p,q in ((-.24,-.06),(.24,-.06),(.24,h+.06),(-.24,h+.06))],pale)
                b.face([(x+u+p,front-.016,z+q) for p,q in ((-.17,0.),(.17,0.),(.17,h),(-.17,h))],
                       'honey' if (i+round(z)+round(w))%3==1 else dark)
    # The Raczyński building behind them, plastered, with a tall tiled roof.
    b.block(5.75,.9,4.3,1.2,2.8,1.9,'e0bb8c')
    frieze(b,5.75,.9,[(5.22,1.36,2.96),(6.2,.1,1.7)],tiles)
    for z in (3.7,4.5):
        for u in (-.28,.28):
            b.face([(5.75+u+p,-.51,z+q) for p,q in ((-.13,0.),(.13,0.),(.13,.5),(-.13,.5))],'smoke')
    return b


def parish_church():
    """The baroque parish church of St Stanislaus with its deep red front of two storeys."""
    b = city_parts()
    rose,trim,tiles = 'b8564c','f3e7d3','74a08e'
    b.block(0.,5.2,2.4,5.4,9.6,4.8,rose)
    b.block(0.,5.2,4.82,5.62,9.8,.17,trim)
    frieze(b,0.,5.2,[(4.88,5.7,9.9),(7.3,.12,6.6)],tiles)
    b.block(0.,7.4,2.7,6.8,2.7,5.4,rose)
    b.block(0.,7.4,5.42,7.,2.9,.17,trim)
    frieze(b,0.,7.4,[(5.5,7.1,3.),(7.2,4.6,.1)],tiles)
    for s in (-1,1):
        for i in range(5):
            y = 1.5+1.45*i
            out = 3.41 if 6.1<y<8.7 else 2.71
            b.block(s*(out+.02),y+.72,2.4,.12,.2,4.7,trim)
            for z,h in ((.5,1.),(2.2,1.9)):
                bay(b,s*pi/2,out+.02,y*s,z,.62,h,'cream')
                bay(b,s*pi/2,out+.03,y*s,z+.07,.46,h-.14,'smoke')
    # Lower storey, coupled pilasters around the portal.
    b.block(0.,.05,2.55,6.5,.7,5.1,rose)
    b.block(0.,0.,.2,6.7,.9,.4,'stone')
    for x in (-2.95,-2.35,-1.35,1.35,2.35,2.95):
        b.block(x,-.36,2.55,.34,.2,4.3,trim)
        b.block(x,-.38,4.62,.46,.3,.24,'white')
    for z,t in ((4.86,.2),(5.1,.14),(5.24,.12)):
        b.block(0.,-.04,z,6.7+2*(z-4.86),.9+(z-4.86),t,trim)
    bay(b,0.,.32,0.,.36,1.3,2.5,trim)
    bay(b,0.,.34,0.,.36,.98,2.2,'6b4632')
    for x in (-1.85,1.85):
        bay(b,0.,.32,x,.5,.6,1.5,trim)
        bay(b,0.,.34,x,2.6,.62,1.4,trim)
        bay(b,0.,.35,x,2.68,.46,1.2,'smoke')
    polygon(b,[(-1.,3.05),(1.,3.05),(.7,3.5),(0.,3.75),(-.7,3.5)],-.5,.2,trim)
    # Upper storey between scrolls, with the niche of the patron.
    b.block(0.,.05,6.35,3.5,.56,2.2,rose)
    for x in (-1.55,-1.05,1.05,1.55):
        b.block(x,-.28,6.35,.26,.16,2.,trim)
    for s in (-1,1):
        scroll(b,s,s*1.75,5.3,1.35,1.75,-.2,.4,rose)
        for x,z in ((3.05,5.3),(1.62,7.72)):
            lathe(b,s*x,-.1,[(z,.17),(z+.14,.1),(z+.4,.17),(z+.56,.05),(z+.72,.02)],trim,6)
    bay(b,0.,.25,0.,5.55,.9,1.65,trim)
    bay(b,0.,.27,0.,5.62,.66,1.45,'cool')
    b.block(0.,-.02,7.52,3.9,.84,.18,trim)
    polygon(b,[(-1.85,7.6),(1.85,7.6),(1.2,8.12),(0.,8.42),(-1.2,8.12)],-.36,.66,rose)
    polygon(b,[(-.52,7.78),(.52,7.78),(.3,8.1),(0.,8.2),(-.3,8.1)],-.4,.05,trim)
    b.vertical(0.,-.05,8.4,9.1,.035,'bronze',n=5)
    b.block(0.,-.05,8.86,.3,.04,.05,'bronze')
    return b


def college():
    """The former Jesuit college beside the church: a long pale wing and its gate tower with a copper helm."""
    b = city_parts()
    rose,trim,copper = 'c46a5d','f3e7d3','74a08e'
    b.block(-5.6,0.,1.6,8.2,2.5,3.2,'f0ddd0')
    for z in (.95,1.98,3.2):
        b.block(-5.6,0.,z,8.34,2.64,.1,trim)
    frieze(b,-5.6,0.,[(3.25,8.5,2.8),(4.,7.9,2.),(4.55,6.6,.1)],copper)
    for i in range(8):
        for z,h in ((.28,.5),(1.2,.6),(2.28,.62)):
            for a,out,w,m in ((0.,1.262,.4,rose),(0.,1.27,.26,'honey' if (3*i+round(3*z))%7==2 else '4d5a63')):
                b.face([(-9.1+i+p,-out,z+q) for p,q in ((-w/2,0.),(w/2,0.),(w/2,h),(-w/2,h))],m)
        if i%2:
            b.block(-9.1+i,-1.1,3.72,.4,.5,.46,trim)
    w = 1.6
    for z0,z1,q in ((0.,2.9,1.),(2.9,4.9,.94),(4.9,6.5,.88)):
        b.block(0.,0.,(z0+z1)/2,q*w,q*w,z1-z0,rose)
        b.block(0.,0.,z1,q*w+.26,q*w+.26,.13,trim)
        for i in (-1,1):
            for j in (-1,1):
                b.block(i*(q*w/2-.12),j*(q*w/2-.12),(z0+z1)/2,.3,.3,z1-z0,trim)
        for a in (0.,pi/2):
            h = .62*(z1-z0)
            bay(b,a,q*w/2+.012,0.,z0+.3,.66,h+.16,trim)
            bay(b,a,q*w/2+.022,0.,z0+.36,.46,h,'4d5a63' if z0 else '6b4632')
    lathe(b,0.,0.,[(6.55,1.12),(6.8,.98),(7.05,.72),(7.25,.5)],copper,8,pi/8)
    lathe(b,0.,0.,[(7.2,.42),(7.85,.42)],trim,8,pi/8)
    lathe(b,0.,0.,[(7.85,.56),(8.05,.5),(8.3,.24),(8.5,.2),(8.62,.26),(8.85,.12),(9.6,.012)],copper,8,pi/8)
    return b


def bernardine_church():
    """St Francis Seraphic of the Bernardines. Two equal storeys of pilasters carry the towers and their
    helms, each with two open lanterns, that Jan Adam Stier added about 1730."""
    b = city_parts()
    wall,cream,trim,copper = 'e8b47a','eed9ad','d8c7a6','5f9180'
    y,half,tower = -.7,2.42,1.67      # plane and half width of the front, axis of a tower
    # Nave and lower choir under copper roofs.
    for v,w,l,h,r in ((4.3,4.1,7.2,5.,1.9),(8.9,3.1,2.4,3.9,1.3)):
        b.block(0.,v,h/2,w,l,h,wall)
        b.block(0.,v,h+.03,w+.2,l+.2,.16,trim)
        frieze(b,0.,v,[(h+.1,w+.26,l+.3),(h+r,.1,l-1.6)],copper)
    for s in (-1,1):
        for i in range(4):
            v = 1.9+1.6*i
            b.block(s*2.08,v-.8,2.45,.14,.26,4.9,trim)
            bay(b,s*pi/2,2.06,s*v,1.9,.72,2.3,trim)
            bay(b,s*pi/2,2.07,s*v,2.,.5,2.05,'smoke')
    # The front with its two orders, one above the other.
    b.block(0.,.05,2.65,2*half,1.5,5.3,wall)
    b.block(0.,.05,.28,2*half+.14,1.64,.56,'b7a98f')
    for z in (2.7,4.95):
        b.block(0.,.05,z+.13,2*half+.1,1.6,.26,trim)
        b.block(0.,.05,z+.31,2*half+.34,1.84,.1,trim)
    b.block(0.,.05,3.2,2*half+.08,1.58,.28,trim)
    def pane(x, z, w, h, m, out=.01):
        b.face([(x+p,y-out,z+q) for p,q in ((-w/2,0.),(w/2,0.),(w/2,h),(-w/2,h))],m)
    def niche(x, z, w, h):
        """A saint in a shell between two pilasters, under a small gable."""
        bay(b,0.,-y+.012,x,z,w,h,trim)
        b.vertical(x,y-.05,z+.05,z+.74*h,.24*w,'f3e8d2',.13*w,n=5)
        polygon(b,[(x-.62*w,z+h+.03),(x+.62*w,z+h+.03),(x,z+h+.17)],y-.07,.07,trim)
    for s in (-1,1):
        for z0,z1 in ((.56,2.7),(3.34,4.95)):
            for x,w in ((half-.12,.28),(.95,.3),(.42,.15)):
                b.block(s*x,y-.01,(z0+z1)/2,w,.14,z1-z0,trim)
            b.block(s*(half+.01),.64,(z0+z1)/2,.14,.3,z1-z0,trim)
        x = s*tower
        bay(b,0.,-y+.012,x,3.46,.56,1.36,trim)
        bay(b,0.,-y+.022,x,3.57,.36,1.12,'smoke')
        bay(b,s*pi/2,half+.012,s*.05,3.46,.5,1.36,trim)
        bay(b,s*pi/2,half+.022,s*.05,3.57,.32,1.12,'smoke')
        niche(s*.685,3.74,.22,.62)
        pane(x,.72,.46,.72,trim,.012)
        pane(x,.84,.3,.48,'smoke',.022)
        polygon(b,[(x-.29,1.46),(x+.29,1.46),(x+.2,1.56),(x,1.61),(x-.2,1.56)],y-.08,.08,trim)
        niche(x,1.78,.24,.6)
        niche(s*.685,1.36,.22,.58)
        # A cream storey with louvres and a cornice that rises over each side.
        b.block(x,.05,6.3,1.36,1.36,2.,cream)
        for u in (-1,1):
            for v in (-1,1):
                b.block(x+u*.58,.05+v*.58,6.3,.24,.24,2.,cream)
        b.block(x,.05,5.42,1.5,1.5,.24,trim)
        scroll(b,s,x+s*.68,5.3,.36,.9,-.55,.34,cream)
        for a in (0.,s*pi/2):
            bay(b,a,.692,0.,5.68,.52,1.02,trim,x,.05)
            bay(b,a,.702,0.,5.75,.36,.84,'6b5140',x,.05)
            for r,out,m in ((.42,.815,trim),(.3,.825,cream)):
                b.face([(x+r*cos(t)*cos(a)+out*sin(a),.05+r*cos(t)*sin(a)-out*cos(a),7.18+r*sin(t))
                        for t in (i*pi/8 for i in range(9))],m)
        b.block(x,.05,7.22,1.6,1.6,.1,trim)
        b.block(x,.05,7.31,1.7,1.7,.08,trim)
        # The helm: a bell, a lantern, a cap, a second lantern, an onion and the cross.
        lathe(b,x,.05,[(7.35,.68),(7.5,.77),(7.66,.77),(7.86,.66),(8.1,.56),(8.2,.62),(8.3,.62)],copper,8,pi/8)
        lathe(b,x,.05,[(8.92,.57),(9.,.65),(9.3,.63),(9.36,.67),(9.52,.61),(9.68,.43),(9.8,.36),(9.9,.36)],copper,8,pi/8)
        lathe(b,x,.05,[(10.34,.33),(10.4,.39),(10.56,.37),(10.6,.41),(10.74,.35),(10.9,.18),(11.1,.09),
                       (11.24,.11),(11.32,.2),(11.44,.18),(11.56,.07),(11.95,.02)],copper,8,pi/8)
        for r,z0,z1,q in ((.53,8.3,8.95,.05),(.29,9.9,10.36,.034)):
            for i in range(8):
                t = (i+.5)*pi/4
                b.vertical(x+r*cos(t),.05+r*sin(t),z0,z1,q,copper,n=4)
        lathe(b,x,.05,[(11.9,.02),(11.97,.07),(12.04,.02)],gilt,6)
        b.block(x,.05,12.26,.03,.03,.5,gilt)
        b.block(x,.05,12.34,.24,.03,.035,gilt)
    # Portal, window and saint on the axis, a tall window above them.
    pane(0.,0.,.64,1.16,trim,.09)
    pane(0.,0.,.42,1.,'6b4632',.1)
    b.block(0.,y-.08,1.2,.8,.24,.08,trim)
    pane(0.,1.28,.46,.42,trim,.012)
    pane(0.,1.32,.34,.32,'smoke',.022)
    niche(0.,1.86,.26,.6)
    pane(0.,3.6,.5,1.12,trim,.012)
    pane(0.,3.72,.34,.84,'smoke',.022)
    # The curved gable between the towers.
    curve = [(.99,5.3),(.99,5.92),(.9,6.12),(.68,6.26),(.6,6.34),(.56,6.58),(.43,6.8),(.23,6.94)]
    outline = [*curve,(0.,6.99),*((-u,z) for u,z in reversed(curve))]
    polygon(b,[(1.05*u,z+.07*(z>5.3)) for u,z in outline],y+.12,.2,trim)
    polygon(b,outline,y+.04,.2,cream)
    bay(b,0.,-y-.03,0.,5.62,.4,.86,trim)
    b.vertical(0.,y-.02,5.68,6.2,.08,'f3e8d2',.045,n=5)
    for u in (-.52,.52):
        bay(b,0.,-y-.03,u,5.62,.2,.48,trim)
    b.block(0.,y+.2,7.26,.03,.03,.48,'iron')
    b.block(0.,y+.2,7.34,.22,.03,.03,'iron')
    # The convent, two storeys of cells under a long tiled roof.
    b.block(-6.6,2.6,1.35,9.1,2.9,2.7,'eadfca')
    b.block(-6.6,2.6,2.72,9.24,3.04,.12,trim)
    frieze(b,-6.6,2.6,[(2.76,9.4,3.2),(4.3,7.2,.1)],'9c4f3b')
    for i in range(8):
        x = -10.6+1.05*i
        for z in (.42,1.62):
            b.block(x,1.13,z+.35,.52,.06,.8,trim)
            b.block(x,1.1,z+.35,.38,.06,.66,'honey' if (3*i+round(z))%5==1 else 'smoke')
        if i%2:
            b.block(x,1.7,3.35,.44,.7,.5,trim)
            b.block(x,1.34,3.35,.3,.04,.32,'smoke')
            b.block(x,1.7,3.62,.56,.8,.06,'9c4f3b')
    return b


def bernardine_square():
    """The market on Plac Bernardyński in front of the church, with its rows of covered stalls."""
    u0,v0 = -48.4,-82.6
    pave = city_parts()
    pave.block(0.,0.,.015,17.2,21.6,.07,grey)
    for i in range(12):
        for j in range(15):
            pave.block((i-5.5)*1.42,(j-7.)*1.42,.053,1.38,1.38,.014,stalls.choice(('bcaca4','c9b6a8','b8a699','c2a99d','b8a491')))
    for i in (-1,0,1):
        pave.block(5.7*i,0.,.058,.2,21.5,.018,white)
    for j in (-2,-1,0,1,2):
        pave.block(0.,4.26*j,.062,17.1,.2,.018,white)
    pave.draw('Ground cover • Plac Bernardyński',*rynek(u0,v0),0.,bearing)
    x,d = rynek(-46.,-67.7)
    bd.put(bernardine_church(),'Kościół Bernardynów',x,d,-.05,bearing,flood=.2)
    b = city_parts()
    for j in range(8):
        for i in range(8):
            u,v = -55.3+1.86*i+.5*(j%2),-75.8-2.05*j
            if stalls.random()<.2 or j==3 or i==4:
                continue
            w,l,h = stalls.uniform(1.,1.25),.72,stalls.uniform(.7,.78)
            cloth = stalls.choice(('c43b32','2f7d5b','e6b84a','355e8c','c43b32','d9714a'))
            for s in (-1,1):
                for t in (-1,1):
                    b.vertical(u+s*.46*w,v+t*.46*l,.05,h,.02,'iron',n=3)
            # Six strips of canvas over the ridge.
            for k in range(6):
                a,c = (k/6-.5)*1.16*w,((k+1)/6-.5)*1.16*w
                for t in (-1,1):
                    b.face([(u+a,v+.68*t*l,h),(u+c,v+.68*t*l,h),(u+c,v,h+.24),(u+a,v,h+.24)][::-t],
                           cloth if k%2 else 'f6ecd8')
            b.block(u,v-.2*l,.2,.88*w,.56*l,.32,'a9835a')
            for k in range(3):
                b.block(u+(k-1)*.28*w,v-.24*l,.39,.25*w,.46*l,.08,
                        stalls.choice(('d9562f','e9b63e','7f9f4a','c43b32','8c5a7c','e7d9ae')))
    b.vs = [(*rynek(x,y),z) for x,y,z in b.vs]
    b.draw('Plac Bernardyński • stragany',0.,0.,0.)
    for j in range(5):
        linden(*rynek(-39.9,-74.2-4.2*j),.05,stalls.uniform(3.,3.7),1.34)
        if j:
            linden(*rynek(-56.4,-74.4-4.2*j),.05,stalls.uniform(3.,3.8),1.34)
    walk = [(*rynek(stalls.uniform(-55.,-41.),v+stalls.uniform(-.5,.5)),.065,stalls.choice((1,2,2,3)))
            for v in (-74.8,-79.,-81.,-85.2,-89.4) for _ in range(7)]
    strollers('Spacer • Plac Bernardyński',1630,walk,['c43b32','323f56','e6b022','355073','ebe6c9','bb484d'],.407)
    for u,v in ((-52.,-79.6),(-44.6,-83.8)):
        street_lamp(*rynek(u,v),.05,1.6,'double',power=1.5,rot=bearing)


def parish_garden():
    """The parish church above Plac Kolegiacki and the lawns of Park Chopina."""
    bd.put(parish_church(),'Fara • św. Stanisława',-26.6,-19.4,-.05,.92,haze=.04,flood=.24)
    x,d = rynek(-35.2,-14.2)
    bd.put(college(),'Kolegium jezuitów',x,d,-.05,bearing+.12,haze=.04,flood=.18)
    b = city_parts()
    b.block(0.,0.,0.,13.6,12.,.07,'729144')
    b.block(0.,0.,.03,1.,12.,.05,pink)
    b.block(0.,.6,.031,13.6,.9,.05,pink)
    b.draw('Ground cover • Park Chopina',*rynek(-39.2,-11.4),0.,bearing)
    for u,v,h in ((-41.2,-17.4,3.),(-38.2,-17.6,2.7),(-36.,-17.2,2.4),(-33.,-12.4,2.6)):
        linden(*rynek(u,v),.03,h,1.36)


def imperial_castle():
    """The Imperial Castle of 1910. Its massive tower lost the spire after the war and ends in flat eaves."""
    b = city_parts()
    stone,trim,slate = 'c9ab78','ddc89f','4f565e'
    w = 1.6
    b.block(0.,0.,2.6,w,w,5.2,stone)
    b.block(0.,0.,1.45,1.05*w,1.05*w,.09,trim)
    frieze(b,0.,0.,[(5.2,1.22*w,1.22*w),(5.26,1.24*w,1.24*w),(5.72,.06,.06)],slate)
    for a in range(4):
        a *= pi/2
        for i in range(5):
            bay(b,a,.5*w+.01,(i-2)*.24,3.25,.13,.56,'5a4a38')
        for u in (-.42,.42):
            bay(b,a,.5*w+.01,u,1.7,.17,.5,'5a4a38')
        ring = [(.33*cos(k*pi/8),4.48+.33*sin(k*pi/8)) for k in range(16)]
        b.face([(p*cos(a)+(.5*w+.01)*sin(a),p*sin(a)-(.5*w+.01)*cos(a),z) for p,z in ring],trim)
        b.face([(.8*p*cos(a)+(.5*w+.02)*sin(a),.8*p*sin(a)-(.5*w+.02)*cos(a),4.48+.8*(z-4.48)) for p,z in ring],'e9c465')
    bay(b,0.,.5*w+.02,0.,0.,.5,.9,'6b4632')
    b.vertical(0.,0.,5.6,6.7,.035,'iron',n=4)
    b.block(.36,0.,6.55,.7,.025,.17,'f4efe6')
    b.block(.36,0.,6.38,.7,.025,.17,'c8343c')
    # Two wings under steep slate, each closed by square towers.
    for x,y,p,q,h,r in ((-3.1,.3,4.6,1.7,2.3,1.15),(2.,.35,2.4,1.6,2.1,1.)):
        b.block(x,y,h/2,p,q,h,stone)
        b.block(x,y,h,1.01*p,1.04*q,.08,trim)
        frieze(b,x,y,[(h+.02,1.03*p,1.09*q),(h+r,p-.5*q,.04)],slate)
        n = round(p/.42)
        for i in range(n):
            for z,m in ((.35,.45),(1.2,.72)):
                bay(b,0.,q/2+.01,(i+.5)*p/n-p/2,z,.21,m,'honey' if (i+n)%4==1 else '5a4a38',x,y)
    b.block(-3.1,-.6,1.6,1.3,.3,3.2,stone)
    polygon(b,[(-3.78,3.2),(-2.42,3.2),(-3.1,3.9)],-.75,.3,stone)
    for i in range(3):
        bay(b,0.,.76,-3.1+(i-1)*.36,1.3,.24,.95,'5a4a38')
    for x,y,q,h in ((-5.5,-.1,1.15,3.1),(3.5,-.1,1.1,2.9),(-.95,-.75,.62,2.7)):
        b.block(x,y,h/2,q,q,h,stone)
        b.block(x,y,h,1.12*q,1.12*q,.08,trim)
        frieze(b,x,y,[(h+.03,1.2*q,1.2*q),(h+1.05*q,.03,.03)],slate)
        for a in (0.,pi/2):
            for u in (-.24,0.,.24):
                bay(b,a,q/2+.01,u*q,h-.72,.17*q,.5,'5a4a38',x,y)
    return b


def opera():
    """The Grand Theatre: a white portico under a bronze Pegasus."""
    b = city_parts()
    b.block(0.,2.2,1.,4.,3.2,2.,'cream')
    b.block(0.,2.4,1.7,2.7,2.4,3.4,'cream')
    b.block(0.,2.4,3.42,2.9,2.6,.14,'white')
    b.block(0.,2.2,2.03,4.2,3.4,.12,'white')
    b.block(0.,-.1,.18,3.,1.6,.36,'stone')
    b.block(0.,-.1,2.12,2.7,1.3,.3,'white')
    polygon(b,[(-1.42,2.27),(1.42,2.27),(0.,2.95)],-.8,1.5,'white')
    polygon(b,[(-1.,2.36),(1.,2.36),(0.,2.82)],-.81,.02,'sandstone')
    for i in range(6):
        b.vertical((i-2.5)*.48,-.62,.36,2.,.1,'white',.085,n=8)
        if i<5:
            bay(b,0.,-.59,(i-2)*.48,.4,.26,1.1,'honey')
    for s in (-1,1):
        for i in range(3):
            bay(b,s*pi/2,2.01,s*(1.2+.8*i),.5,.3,1.1,'smoke')
        bay(b,0.,-.59,s*1.7,.5,.3,1.1,'smoke')
    # Pegasus on the ridge, body, neck and raised wings.
    b.tube((-.2,-.5,3.32),(.24,-.5,3.38),.1,'bronze',.09,n=5)
    b.tube((.22,-.5,3.4),(.4,-.5,3.72),.06,'bronze',.05,n=4)
    for x in (-.2,.2):
        b.tube((x,-.5,2.7),(x,-.5,3.32),.035,'bronze',n=3)
    for t in (-1,1):
        b.face([(.12,-.5+.08*t,3.42),(-.05,-.5+.5*t,3.95),(-.3,-.5+.3*t,3.66)][::t],'bronze')
        b.face([(.12,-.5+.08*t,3.42),(-.05,-.5+.5*t,3.95),(-.3,-.5+.3*t,3.66)][::-t],'bronze')
    return b


def hill_church():
    """St Adalbert's on its hill, a small Gothic hall of brick beside a belfry of larch."""
    b = city_parts()
    brick_,tiles,timber = 'b9694c','9c4f3b','5b4436'
    b.block(0.,2.2,1.,2.5,4.,2.,brick_)
    frieze(b,0.,2.2,[(2.,2.7,4.1),(3.75,.05,3.6)],tiles)
    lathe(b,0.,4.2,[(0.,.95),(1.8,.95)],brick_,8)
    lathe(b,0.,4.2,[(1.8,1.05),(2.9,.02)],tiles,8)
    low = 2.
    for w,z in ((2.5,2.4),(1.9,2.85),(1.3,3.3),(.7,3.72),(.26,4.1)):
        b.block(0.,.18,(low+z)/2,w,.26,z-low,brick_)
        low = z
        for s in (-1,1) if w>.5 else (0,):
            b.block(s*(w/2-.1),.18,z+.06,.17,.3,.12,'cream')
    for x in (-.62,0.,.62):
        bay(b,0.,-.04,x,2.25,.22,.7+(.5 if not x else 0.),'cream')
    bay(b,0.,-.04,0.,0.,.7,1.2,'sandstone')
    bay(b,0.,-.03,0.,0.,.5,1.,'iron')
    for s in (-1,1):
        for i in range(4):
            y = .9+.95*i
            b.block(s*1.32,y-.45,.8,.24,.18,1.6,brick_)
            bay(b,s*pi/2,1.26,s*y,.5,.3,1.1,'smoke')
    lathe(b,0.,2.4,[(3.6,.16),(4.2,.16)],timber,6)
    lathe(b,0.,2.4,[(4.2,.24),(5.2,.01)],'copper',6)
    frieze(b,-2.4,.6,[(0.,1.2,1.2),(1.5,.86,.86)],timber)
    b.block(-2.4,.6,1.8,1.06,1.06,.6,timber)
    frieze(b,-2.4,.6,[(2.1,1.3,1.3),(2.5,.7,.7),(3.2,.04,.04)],timber)
    return b


def okraglak():
    """The round department store of 1955, nine floors of windows between slim sandstone piers."""
    b = city_parts()
    r,h,n = 1.55,3.6,24
    lathe(b,0.,0.,[(0.,r),(h,r)],'d8cdb8',n,pi/n)
    lathe(b,0.,0.,[(h,1.05*r),(h+.12,1.05*r)],'efe6d4',n,pi/n)
    lathe(b,0.,0.,[(h+.12,.72*r),(h+.5,.72*r)],'cfc4ae',n,pi/n)
    for i in range(n):
        a = i*2*pi/n
        if cos(a)<-.2:
            continue
        for k in range(9):
            z,out = .16+.38*k,r*cos(pi/n)+.012
            b.face([(u*cos(a)+out*sin(a),u*sin(a)-out*cos(a),z+q) for u,q in
                    ((-.13,0.),(.13,0.),(.13,.25),(-.13,.25))],'honey' if (5*i+3*k)%13==4 else '4d5a63')
    return b


def alfa():
    """The five equal towers of the Alfa department stores along Święty Marcin."""
    b = city_parts()
    for i in range(5):
        x = 1.95*(i-2)
        b.block(x,0.,1.7,1.05,.74,3.4,'d9d4c8')
        b.block(x,0.,3.46,.6,.4,.16,'8d8a86')
        for k in range(9):
            for a,w,out in ((0.,.95,.38),(pi/2,.62,.535)):
                z = .66+.3*k
                b.face([(x+u*cos(a)+out*sin(a),u*sin(a)-out*cos(a),z+q) for u,q in
                        ((-w/2,0.),(w/2,0.),(w/2,.17),(-w/2,.17))],'honey' if (3*i+5*k)%11==2 else '5c6f7e')
        b.block(x,-.1,.24,1.95,1.2,.48,'cbc2b4')
    return b


def lake(town, name, u0, u1, t0, t1, seed, glitter, boats=()):
    """An open lake among the woods, between two heights of the frame, with an uneven shore."""
    rng = Random(seed)
    lens = town.lens
    (_,near),(_,far) = town.spot(0.,t0),town.spot(0.,t1)
    m,n = 12,32
    phase = [rng.uniform(0.,tau) for _ in range(4)]
    def at(s, t):
        """s runs from shore to shore, t from the near to the far side, both from 0 to 1."""
        d = near+(far-near)*t
        half = (u1-u0)/2*(1-abs(2*t-1)**5)**.5*(1.+.07*sin(5.*t+phase[0]))
        u = (u0+u1)/2+.06*(u1-u0)*sin(3.*t+phase[1])+half*(2*s-1)
        d += (far-near)*(.07*sin(2.1*u+phase[2])+.05*sin(4.7*u+phase[3]))*(1-t)
        return u/lens.scale(d)+lens.x,d,town.base(d)+.05
    vs = [xyz(*at(i/n,j/m)) for j in range(m+1) for i in range(n+1)]
    w = n+1
    fs = [(j*w+i,j*w+i+1,j*w+w+i+1,j*w+w+i) for j in range(m) for i in range(n)]
    mat = bd._open_sea(near,far,(.1,.24),town.sky,'86a0a6',glitter,lens,town.base(near))
    ob = mesh('Valley • '+name,vs,fs,mat,True)
    ob.visible_shadow = False
    for s,t,h in boats:
        bd.put(bd.ship(h,'sail'),name+' • żagiel',*at(s,t),rng.uniform(-.9,.9),haze=.12,paint=True)
    # The meadow on the near shore keeps the water in sight.
    k = lens.scale((near+far)/2)
    town.reserve((u0+u1)/2/k,(near+far)/2-1.4,(u1-u0+.6)/k,far-near+4.6)


def horizon():
    """The camera looks north-west from the old town, over the royal and the imperial castle to Jeżyce,
    the lakes in the woods of Golęcin and the estates of Piątkowo. The cathedral, the Warta and
    Lake Malta lie behind the viewer."""
    town = bd.City('Święty Marcin',1253,start=-8.,near=21.,far=107.,level=-.08,top=.4175,turn=bearing,
                   cell=(10.,8.4),storey=.74,pitch=.5,shrink=.36,haze=(.05,.49),paint=60.)
    see = town.lens
    town.reserve(-7.526,31.919,18.6,10.2,.137)
    bd.put(royal_castle(),'Góra Przemysła',-7.526,31.919,0.,.137,haze=.11,flood=.2)
    # Lindens and maples on its terraces, in front and along both flanks.
    grove = Random(1249)
    steps = [((i-7)*1.04,-4.02,1.4,.84) for i in range(15)]+[((i-5.5)*1.14,-3.36,2.72,.55) for i in range(12)]
    steps += [(s*8.,-2.9+1.15*i,1.4,.9) for s in (-1,1) for i in range(6)]
    steps += [(s*6.85,-2.5+1.1*i,2.72,.62) for s in (-1,1) for i in range(5)]
    for u,v,z,r in steps:
        x,d = turn(-7.526,31.919,.137,u+grove.uniform(-.3,.3),v)
        if grove.random()<.88:
            town.tree(x,d,grove.uniform(.8,1.2)*r,z)
    # The hill of St Adalbert and the wooded ramparts of the Citadel.
    town.hill(15.,42.,6.,1.5)
    town.hill(27.,60.,13.,3.,9.)
    town.put(hill_church(),14.6,40.6,.5,name='Święty Wojciech',flood=.3,clear=.8)
    town.put(bd.column(3.2,'obelisk',tone='d8d0c2'),18.3,54.5,bearing,name='Cytadela • obelisk',flood=.4,clear=1.2)
    def skyline(u, top, parts, angle=bearing, **look):
        town.put(parts,*town.spot(u,top),angle,**look)
    skyline(-7.75,.4685,imperial_castle(),.18,name='Zamek Cesarski',haze=.12,flood=.34)
    skyline(-13.4,.4635,opera(),.42,name='Teatr Wielki',haze=.12,flood=.4)
    skyline(-11.4,.4805,okraglak(),name='Okrąglak',haze=.1)
    skyline(-15.6,.4745,alfa(),.5,name='Alfa',haze=.1)
    skyline(-16.6,.4465,bd.skyscraper(5.,2.,1.1,style='fins',crown='steps',tone='d9d6cf',pitch=.15,storey=.17),name='Bałtyk')
    skyline(-19.7,.4435,bd.skyscraper(6.2,1.5,1.5,style='glass',crown='mast',pitch=.15,storey=.17),name='Andersia')
    skyline(-15.,.437,bd.church(3.6,1,wall='bd7450',roof='9c4f3b',head='spire',slim=.8,clock=False),.9,name='Święty Florian na Jeżycach',flood=.3)
    # Święty Marcin runs to the Imperial Castle, Winogrady out to the north.
    town.avenue([(-17.8,13.),(-18.1,24.),(-18.,36.),(-16.4,46.)],1.5)
    town.avenue([(9.4,17.),(9.,30.),(9.6,48.),(10.6,66.),(10.,84.),(8.,100.)],1.4)
    # Winogrady and Piątkowo: a long white row on the horizon.
    estates = Random(1968)
    for i in range(27):
        u = 3.6+.74*i+estates.uniform(-.16,.16)
        far = i%2
        skyline(u,(.4205,.4192)[far]+estates.uniform(-.0006,.0006),
                bd.skyscraper(estates.uniform(1.9,2.9) if i>4 else estates.uniform(1.5,2.),estates.choice((.9,1.5,2.1,3.)),.55,
                              style='slab',pitch=.15,storey=.14,podium=False,
                              tone=estates.choice(('f2ede2','ebe3d3','f5f0e6','e6d3c2','dfe2de','efe0b9'))),
                bearing+estates.choice((0.,0.,.4,-.35)),name=f'Osiedle {i+1}')
    lake(town,'Rusałka',-11.6,-2.3,.4365,.4245,31,4.)
    lake(town,'Kiekrz',-1.3,6.6,.4325,.4207,33,2.,((.32,.4,.8),(.52,.62,.66),(.62,.3,.9),(.8,.55,.7)))
    rng = Random(966)
    def kinds(x, d):
        u = x*see.scale(d)
        if hypot((x-27.)/15.,(d-60.)/11.)<1. or hypot((x-15.)/6.,(d-42.)/5.)<1.:
            return 'park'
        if d<34.:
            return 'old'
        if d<41.:
            return rng.choice(('old','park','quarter'))
        if d<70.:
            return rng.choice(('quarter','quarter','quarter','park') if u<-7.5 or u>2. else ('quarter','villas','park'))
        if u>4.6:
            return rng.choice(('estate','estate','park','villas')) if d<95. else rng.choice(('field','copse','field'))
        if u<-13.:
            return rng.choice(('quarter','villas','villas','park')) if d<90. else rng.choice(('field','copse','villas'))
        return rng.choice(('copse','park','copse','villas') if d<84. else ('copse','copse','field'))
    def where(x, d):
        u,v = (x-3.229)*cos(bearing)+(d+2.184)*sin(bearing),(d+2.184)*cos(bearing)-(x-3.229)*sin(bearing)
        return v>8.6
    town.fill(kinds=kinds,where=where,leafy=1.,lit=.46,lamps=3,apron=.5,slabs=(4,5,6,6),floors=(3,3,4,4),
              walls=('dec5ac','e6cf9f','d69a7b','cf8f6d','d5ab95','edcc91','e1bba5','ddd3c2'),
              roofs=('a05745','8a4a3c','ad6a4d','76504a','6d6863','927063','5f6b68'),
              crops=('8a9a54','c9b46a','a9a85a','6f8a4c','d6c48a'))
    town.stats()
    bd.mountains('Pojezierze Wielkopolskie',[(-34,.7),(-22,.85),(-14,.7),(-6,.8),(0,.66),(6,.85),(13,1.),(22,.8),(34,.9)],
                 d=200.,foot=.417,haze=.6,sky=.17,rugged=.25,soft=True,treeline=1.4,seed=8)
    mid = bd.hills('Góra Moraska',[(-34,.62),(-24,.5),(-17,.72),(-10,.5),(-4,.62),(1,.42),(4.5,.6),(8,1.02),(12,1.32),(16,1.2),
                   (21,.86),(34,.6)],d=160.,foot=.4171,haze=.41,sky=.12,rugged=.2,seed=5,canopy=.1,mist=.3)
    near = bd.hills('Lasy golęcińskie',[(-34,.42),(-26,.5),(-19,.34),(-13,.46),(-8,.36),(-3,.5),(1.5,.3),(5,.34),(9,.46),(14,.4),
                    (20,.52),(34,.44)],d=126.,foot=.4173,haze=.28,sky=.07,rugged=.2,seed=3,canopy=.16)
    x,d,z = mid.crest(6.6)
    bd.put(bd.tv_tower(3.1,lattice=True,mast='8a6f6c'),'Piątkowo • wieża RTV',x,d-.1,z-.2,bearing,haze=.28,paint=True)
    slim = city_parts()
    lathe(slim,0.,0.,[(0.,.075),(1.5,.055),(1.56,.17),(1.86,.19),(1.95,.07),(2.2,.02)],'c9c6c0',10)
    x,d,z = mid.crest(7.05)
    bd.put(slim,'Piątkowo • wieża SLR',x,d-.1,z-.2,0.,haze=.28,paint=True)


horizon()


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
    street_lamp(*rynek(x,-1.418),.037,1.422,'double',power=1.384,rot=bearing)
    if x<-4:
        u=max(x,-17.692)
        city_planter(*rynek(u,-4.38),.019,1.487,.516,.26,mat=sand,rot=bearing)
for side in [-1,1]:
    for j in range(6 if side<0 else 4):
        u,v=(-20.387 if side<0 else 12.893),j*4.121-11.218
        street_lamp(*rynek(u,v),.019,1.663,'classic',power=1.472,rot=bearing+pi/2,lit=j>0)
        if j%2 and (side<0 or j<3):
            garden=rynek(u+.147,v+1.874)
            city_planter(*garden,.019,2.337,.651,.287,mat=grey,rot=bearing+pi/2)
            linden(*garden,.281,uniform(2.373,2.998),1.34)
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
    linden(*rynek(x,y),.007,uniform(3.236,4.713),1.618)
    street_lamp(*rynek(x-.45,y-.734),.002,1.34,'classic',power=1.068,rot=bearing)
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
            h,wall,tile=uniform(3.226,5.743),pick(porcelain),pick(roofs)
            style,rise=pick(['hip','front','gable']),uniform(1.111,1.964)
            grown=uniform(2.538,4.644) if k%3==1 else 0.
            if sign<0 and j and k:
                continue  # the parish church and its garden
            blocks.reserve(u,d,3.617,3.376,bearing-pi/2)
            row.house(u,d,-.083,3.617,3.376,h,4,wall,tile,bearing-pi/2,style=style,
                      rise=rise,bays=3,dormers=not k%2,roof_detail=True)
            if grown:
                linden(*rynek(x-sign*2.242,v),.0375,grown,1.13,blocks=blocks)
        x-=sign*2.765
        streets.block(x,-5.983,-.021,1.498,23.611,.038,granite)
        for i in [-1,1]:
            streets.block(x+.523*i,-5.983,.014,.374,23.563,.047,grey)

# Open a long diagonal from the tower down between lower ridgelines.
# Its axis bends to the east after the third cross street.
market_axis=-9.686
for j in range(9):
    v=-24.39-j*10.11
    axis=market_axis if j<3 else -18.735
    streets.block(-18.84,v+4.88,-.021,77.773,3.509,.043,granite)
    streets.block(axis,v+.147,-.015,6.872,10.102,.044,granite)
    for side in [-1,1]:
        streets.block(axis+side*2.588,v+.219,.016,1.57,10.108,.061,pink)
        for k in range(3):
            x,y=rynek(axis+side*2.594,v+(k-1)*2.62)
            if not j:
                h=uniform(1.523,2.442)
            else:
                h=uniform(2.416,3.585)
            if j<9:
                linden(x,y,.267 if k==1 else .043,h,1.261)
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
                            linden(*rynek(px,py),.032,uniform(2.336,4.015),1.236)
                        street_lamp(*rynek(x+sx*.538,v+sy*2.322),.043,1.227,'globe',
                                    power=1.5,rot=bearing,lit=sx<0<sy)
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
                    if side<0 and k==2 and j in (4,5):
                        continue  # Plac Bernardyński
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
                        street_lamp(x,y,.022,1.181,'classic',power=1.25,rot=bearing,lit=i==(j+k)%2)
                if j not in (0,3) or k:
                    for i in range(3):
                        x,y=rynek(u+side*(i+.481)*2.867,v+4.077)
                        if abs(x)<29 and y>-98:
                            linden(x,y,.035,uniform(2.261,3.582),1.297,blocks=blocks)
for j in range(34):
    x=-25.394+j*1.284
    if -12.887<x<-7.171:
        continue
    y=-17.574 if x>13 else -16.982-.679*cos(1.92*x)
    if j%4==0:
        street_lamp(*rynek(x,y),.006,1.309,'double',power=1.25,rot=bearing,lit=j>0)
    elif x>4 or x<-17.5 or (not j%6):
        linden(*rynek(x,y),-.043,uniform(1.857,3.126),1.207)
    else:
        city_planter(*rynek(x,y),-.024,1.171,.741,.265,mat=white,rot=bearing)
put(streets,'Ground cover • Śródmieście')
# Houses past the right edge of the frame, which show when the phone is tilted.
late=Random(1793)
for j in range(4,9):
    row=District('Śródmieście',1990+j,.032,spaced_dormers=True)
    for k in range(4):
        for i in range(6):
            x,y=rynek(-14.985+10.418*k+(i//2+.5)*2.881,-24.39-10.11*j+1.836*(i%2*2-1))
            if not (29.313<x<39 and -103<y<-71.917 or j>5 and k>1 and x<39 and y>-103):
                continue
            row.house(x,y,-.081,2.704,3.184,late.uniform(1.441,2.04),2,late.choice(porcelain),late.choice(roofs),
                      bearing-pi*(i%2),style=late.choice(['hip','gable','front']),rise=late.uniform(.919,1.463),bays=2)
stalls=Random(1780)
bernardine_square()
parish_garden()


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


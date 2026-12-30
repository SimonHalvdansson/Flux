"""Vienna • the Upper Belvedere above its embroidered parterres.

The palace, gravel paths, basins and cut hedges share one gently rotated
axis. Left and right of it the Viennese streets follow their own bearings.
"""
from random import Random
from math import atan, hypot, log, tau
from hillside import TreeSpan, aim_camera, camera
from city_districts import District
from city_kit import roof_light
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers

# High enough to look over the roof of the palace to Favoriten and the Alps.
setback = 293.
tilt = 12.4
slope = tilt*pi/180.
aim_camera(xyz(.35,-setback*cos(slope),4.+setback*sin(slope)),tilt,600)
camera.data.clip_end = 960
import backdrop as bd

turn = .052
co, si = cos(turn), sin(turn)
dice = Random(1977)
pick, randf = dice.choice, dice.uniform


def garden(x, y):
    return co*x-si*y, si*x+co*y


def build(p, name, x=0, y=0, z=0, bearing=0):
    return p.draw(name, *garden(x,y), z, turn+bearing)


group('11  •  Oberes Belvedere')
# The limestone, patina and gilt highlights have separate roughness.
surface('Vienna limestone','f2dcb9',.73,texture=('c99561',(4,3,3),.014))
surface('Sculpted cornice','ffeed4',.63,texture=('e0ba86',(9,4,5),.008))
surface('Vienna plinth','b9987f',.67,texture=('886d56',(7,14,6),.018))
surface('Hofkupfer','68b8a2',.43,.38,('2f675e',(4.5,2,4),.008))
surface('Folded copper','3e766a',.45,.34)
surface('Filigree','c99b38',.25,.72)
surface('Ivory statuary','e5d5b9',.67,texture=('b7aa94',(7,7,7),.013))
surface('Vienna iron','3b4a43',.49,.38)
wall, trim, stonework = 'Vienna limestone','Sculpted cornice','Vienna plinth'
metal, rib, gold, cast = 'Hofkupfer','Folded copper','Filigree','Ivory statuary'
dark = 'Vienna iron'
glasses = ['cool','smoke','curtain','honey','smoke','amber','cool']
material(metal)['bake_density'] = 1.347


def window(p, x, y, foot, w, h, glass, *, curve=0, crown=False, tall=False):
    # The pane is set into a shadowed return behind the casing.
    mid = foot+(h-curve)/2
    border = .072*w
    if curve:
        arch(p,x,y-.012,foot,w,h,curve,glass)
        archivolt(p,x,y-.062,foot+h-curve,w*.5,curve,border,.069,trim)
        p.block(x,y-.051,foot+h,.16*w,.122,.135*w,trim)
        p.block(x,y-.025,foot+h-curve,w,.044,.036*w,dark)
        if tall:
            for i in range(1,6):
                a = i*pi/6
                p.tube((x,y-.029,foot+h-curve),
                       (x+w*.5*cos(a),y-.029,foot+h-curve+curve*sin(a)),
                       .012,dark,n=4)
    else:
        p.block(x,y-.009,mid,w,.028,h,glass)
        p.block(x,y-.043,foot+h+border/2,w+.16,.112,border,trim)
    for s in (-1,1):
        p.block(x+s*.5*(w+border),y-.032,mid,border,.084,h-curve+.018,trim)
    p.block(x,y-.051,foot-.024,w+.18,.138,.061,trim)
    for k in ([-.316,0,.316] if tall else [0]):
        p.block(x+k*w,y-.024,mid,.021 if tall else .016,.027,h-curve,dark)
    for k in ([.25,.5,.77] if tall else [.57]):
        p.block(x,y-.025,foot+k*(h-curve),w,.028,.022 if tall else .015,dark)
    if crown:
        z = foot+h+.131
        p.block(x,y-.06,z,w+.232,.145,.056,trim)
        for s in (-1,1):
            p.tube((x,y-.069,z+.158),(x+s*(.5*w+.119),y-.069,z+.018),.043,trim,n=4)
        p.block(x,y-.084,z+.051,.083,.106,.12,stonework)


def finial(p, x, y, z, size=1):
    lathe(p,x,y,[(z+e*size,r*size) for e,r in
          [(0,.087),(.044,.087),(.087,.048),(.171,.095),(.247,.078),(.276,.094),(.329,.022)]],
          cast,7)


def roof(p, x, y, z, w, d, rise, *, dormers=0):
    # The short links between the galleries and the octagonal towers
    # terminate at a narrow ridge. Never let their two hips cross.
    profile = [(z,w+.235,d+.25),(z+rise*.61,w-.44,d-.54),
               (z+rise*.68,w-.56,d-.6),(z+rise,max(.177,w-2.05),max(.125,d-3.74))]
    frieze(p,x,y,profile,metal)
    seams = max(6,round(w/.367))
    for j in range(2):
        sign = 2*j-1
        p.block(x,y+sign*(d-.54)/2,z+rise*.62,w-.391,.072,.057,rib)
        p.block(x+sign*(w-.44)/2,y,z+rise*.62,.072,d-.49,.057,rib)
        for i in range(seams+1):
            u = i/seams-.5
            pts = [(x+u*width,y+sign*(depth*.5+.009),v) for v,width,depth in profile]
            for a,b in zip(pts,pts[1:]):
                p.tube(a,b,.012,rib,n=4)
        for i in range(1,8):
            u = i/8-.5
            pts = [(x+sign*(width*.5+.009),y+u*depth,v) for v,width,depth in profile]
            for a,b in zip(pts,pts[1:]):
                p.tube(a,b,.012,rib,n=4)
    p.block(x,y,profile[-1][0],profile[-1][1]+.075,profile[-1][2]+.062,.047,rib)
    if dormers:
        for i in range(dormers):
            u = x+(.5+i-dormers/2)*(w-.35)/dormers
            yy = y-d*.5-.057
            p.block(u,yy+.176,z+.24,.359,.41,.453,metal)
            p.block(u,yy-.045,z+.23,.216,.026,.3,pick(glasses))
            p.block(u,yy-.057,z+.23,.018,.035,.302,trim)
            p.block(u,yy-.062,z+.251,.224,.034,.016,trim)
            polygon(p,[(u-.218,z+.428),(u+.218,z+.428),(u,z+.582)],yy-.082,.44,rib)


def pavilion(x, width, depth, bays, eaves, height, middle=False):
    p = city_parts()
    y = -depth/2
    p.block(0,0,eaves/2,width,depth,eaves,wall)
    for z,lip,h,m in [(0,.18,.3,stonework),(.259,.14,.091,trim),
                      (1.39,.14,.127,trim),(1.488,.192,.054,cast),
                      (eaves-.239,.137,.094,trim),(eaves-.123,.212,.073,cast),
                      (eaves,.293,.119,trim)]:
        p.block(0,0,z,width+lip,depth+lip,h,m)
    spacing = (width-.16)/bays
    for i in range(bays):
        u = (i-(bays-1)/2)*spacing
        window(p,u,y,.414,.432,.753,pick(glasses),curve=.206)
        if middle:
            window(p,u,y,1.811,.504,1.69,pick(glasses),crown=True,curve=.176)
            window(p,u,y,4.027,.461,.477,pick(glasses))
        else:
            window(p,u,y,1.726,.421,1.266,pick(glasses),crown=True)
    for i in range(bays+1):
        u = (i-.5*bays)*spacing
        p.block(u,y-.061,(eaves+1.457)/2,.126,.125,eaves-1.457,trim)
        p.block(u,y-.093,eaves-.326,.222,.165,.192,trim)
        p.block(u,y-.092,1.612,.217,.182,.21,trim)
        for j in range(4):
            p.block(u,y-.049,.385+.272*j,.165,.133,.238,cast)
        if i in [0,bays] or middle:
            p.block(u,y-.066,eaves+.161,.192,.187,.34,trim)
            finial(p,u,y-.057,eaves+.32,1.16)
        if i:
            for j in range(1,5):
                p.block(u-j*spacing/5,y-.064,eaves+.18,.05,.079,.287,cast)
    p.block(0,y-.067,eaves+.326,width+.08,.115,.063,trim)
    roof(p,0,0,eaves+.047,width-.09,depth-.21,height+.048,dormers=bays if not middle else 3)
    for side in [-1,1]:
        p.block(side*(width/2-.65),.82,eaves+height-.11,.228,.312,.95,wall)
        p.block(side*(width/2-.65),.82,eaves+height+.353,.29,.364,.079,trim)
    build(p,'Belvedere • gallery',x)


# Five middle bays between paired six-bay galleries and taller pavilions.
for sign in [-1,1]:
    pavilion(sign*5.69,5.48,3.834,6,3.723,1.81)
    pavilion(sign*10.727,4.66,4.874,5,4.956,1.72,True)
    pavilion(sign*13.935,1.832,3.47,2,3.66,1.212)

# Octagonal pavilions at the four outer corners. Raised seams divide the
# short bell-shaped domes into individual copper panels.
for sign in [-1,1]:
    for front in [-1,1]:
        p = city_parts()
        cx,cy = sign*14.872,front*1.584
        profile = [(0,1.258),(.21,1.258),(.27,1.17),(4.052,1.17),
                   (4.138,1.294),(4.299,1.22),(4.36,1.246)]
        lathe(p,0,0,profile,wall,8,pi/8)
        for z in [1.478,3.89,4.145,4.327]:
            lathe(p,0,0,[(z,1.304),(z+.087,1.304)],trim,8,pi/8)
        dome = [(4.38,1.37),(4.478,1.251),(4.886,1.19),(5.338,.991),
                (5.667,.743),(5.888,.385),(6.028,.164),(6.205,.148)]
        lathe(p,0,0,dome,metal,32,pi/8)
        for i in range(8):
            a = tau*i/8+pi/8
            p.vertical(1.16*cos(a),1.16*sin(a),.248,4.094,.073,trim,n=6)
            for (z,r),(zz,rr) in zip(dome,dome[1:]):
                p.tube((r*cos(a),r*sin(a),z),(rr*cos(a),rr*sin(a),zz),.023,rib,n=4)
        p.vertical(0,0,6.175,6.28,.174,gold,n=8)
        p.vertical(0,0,6.28,6.743,.072,gold,.014,n=8)
        lathe(p,0,0,[(6.294,.058),(6.399,.118),(6.51,.044)],gold,8)
        build(p,'Belvedere • corner cupola',cx,cy)
        for i in range(-2,3):
            p = city_parts()
            window(p,0,-1.083,.405,.412,.764,pick(glasses),curve=.178)
            window(p,0,-1.083,1.818,.492,1.655,pick(glasses),curve=.231,crown=True)
            build(p,'Belvedere • octagon lights',cx,cy,0,.25*pi*i)


# Chamfered three-sided front of the Marble Hall. The rounded windows of
# the Sala Terrena below it carry a fan of thin, dark glazing bars.
p = city_parts()
hall = [(-3.037,-2.368),(-2.037,-3.125),(2.037,-3.125),(3.037,-2.368),
        (3.037,2.884),(-3.037,2.884)]
def chamfer(rows, name):
    rings(p,[[(u*w,v*d,z) for u,v in hall] for z,w,d in rows],name)
chamfer([(-.31,1,1),(5.41,1,1)],wall)
for h,w,d,m in [(.188,.132,.23,stonework),(2.345,.102,.121,trim),(2.516,.183,.159,trim),
                (5.08,.108,.124,trim),(5.2,.175,.075,cast),(5.343,.217,.168,trim)]:
    chamfer([(h-d/2,1+w/3,1+w/3),(h+d/2,1+w/3,1+w/3)],m)
roof(p,0,.14,5.415,6.115,5.56,2.034,dormers=3)
for i in [-1,0,1]:
    x=i*1.373
    window(p,x,-3.128,.316,.936,1.886,['curtain','honey','amber'][i],curve=.463,tall=True)
    window(p,x,-3.128,2.806,.98,1.92,['honey','amber','curtain'][i],curve=.434,tall=True)
    polygon(p,[(x-.1,4.653),(x+.1,4.653),(x+.167,4.936),(x-.167,4.936)],-3.224,.116,trim)
for i in [-2.02,-.687,.687,2.02]:
    for side in [-1,1]:
        u = i+.095*side
        for h,k,r in [(.29,2.37,.098),(2.598,5.071,.098)]:
            y = -3.231
            # The plinths and capitals of a pair overlap. Keep their faces 3 mm apart.
            e = .0015*side
            p.vertical(u,y,h,k-.01,r,trim,.087,n=8)
            for base in [h,k-.198]:
                p.block(u,y+e,base+.08+e,r*2.4,r*2.28,.16,trim)
            p.vertical(u,y,k-.16,k+e,.131,cast,.145,n=8)
    p.block(i,-3.237,2.541,.402,.42,.114,trim)
for side in [-1,1]:
    b = city_parts()
    for j in range(2):
        window(b,0,0,.32+j*2.51,.718,1.82,pick(glasses),curve=.378,tall=True)
    for u in (-.553,.553):
        b.block(u,-.07,2.742,.093,.167,4.919,trim)
    build(b,'Marble Hall • returns',side*2.537,-2.7465,0,side*atan(.757))
for i in range(7):
    p.block(0,-3.613-.098*i,.145-.021*i,5.69+.125*i,1.035+.196*i,.29-.042*i,cast)

# Heraldic sandstone cartouche with a scrolled, broken pediment and flags.
segments = [(-2.67,5.29),(-2.327,5.474),(-2.16,5.61),(-1.847,5.622),
            (-1.595,5.68),(-1.352,5.81),(-1.037,6.103),(-.68,6.476),
            (-.32,6.72),(0,6.765)]
outline = segments+[(-x,z) for x,z in reversed(segments[:-1])]
polygon(p,[(u,5.026) for u in [-2.67,2.67]]+outline[::-1],-3.292,.466,wall)
for (a,b),(u,v) in zip(outline,outline[1:]):
    p.tube((a,-3.332,b),(u,-3.332,v),.094,trim,n=7)
    p.tube((a,-3.35,b+.101),(u,-3.35,v+.101),.024,gold,n=5)
for s in (-1,1):
    for i in range(3):
        p.tube((s*.21,-3.318,5.375),(s*(.725+i*.344),-3.318,6.091-.233*i),.115,cast,.061,6)
    for j in range(3):
        finial(p,s*(1.39+j*.411),-3.283,5.85-j*.134,1.71)
    p.tube((s*2.2,0,7.211),(s*2.2,0,7.97),.022,gold,n=6)
    flag = city_parts()
    for i,m in enumerate(('a33624','white','a33624')):
        z = 7.63+i*.106
        for j in range(7):
            def corner(a,b):
                return (s*2.2+.084*a,.054*sin(a*.91),z+.106*b-.006*a)
            flag.add([corner(j,0),corner(j+1,0),corner(j+1,1),corner(j,1)],[(0,1,2,3)],m)
    build(flag,'Belvedere • colours')['breeze'] = 1.
archivolt(p,0,-3.458,5.812,.337,.438,.1,.189,trim,18,0,tau)
p.tube((0,-3.329,5.815),(0,-3.458,5.815),.331,gold,n=16)
finial(p,0,-3.32,6.821,1.65)
build(p,'Sala Terrena')
for i in [-1,0,1]:
    lamp('Sala • portal',xyz(*garden(i*1.441,-3.67),1.315),5.2,.22,'ffb259')

group('12  •  Broderie')
surface('Schönbrunn gravel','d1bc9b',.92,texture=('997958',(11,10,3),.018))
surface('Raked paths','f4dfba',.83,texture=('b1957d',(7,8,2),.024))
surface('Mown velvet','749148',.76,texture=('354f28',(2.4,2.7,1),.025))
surface('Box','7c9a48',.78,texture=('253f26',(11,12,14),.024))
surface('Tejo','3c6a43',.76,texture=('162f22',(8,9,7),.045))
surface('Broderie','9e7c61',.78,texture=('55372e',(11,8,2),.014))
surface('Water veil','dbedf0',.19,.26,('6c99ab',(2.5,3.3,16),.013),glow=.155)
surface('Marble basin','eadac0',.5,texture=('c4af9a',(9,7,5),.013))
for i,(a,b) in enumerate([('d34050','832935'),('ffead3','ffbb79'),('ff7759','c12c27')]):
    surface('Floribunda '+str(i),a,.61,texture=(b,(25,23,15),.006))
# The garden floor carries the gravel and the bands of roses. The box
# borders retain their profile right down to the inside of each scroll.
# The gravel ends behind the palace, where the streets of the city take over.
grid_mesh('Road bed',26,28,lambda i,j:xyz(-72+5.6*i,-185+6.86*j,-.036),'Schönbrunn gravel')
lawn, border, blooms, clipped = (city_parts() for _ in range(4))
for direction in (-1,1):
    lawn.block(direction*29.6,-58,-.021,28,126,.027,'Mown velvet')
    lawn.block(direction*13.72,-81.5,-.022,2.86,152,.052,'Raked paths')
lawn.block(0,-89,-.017,3.53,166,.038,'Raked paths')
lawn.block(0,-27.9,-.008,33.25,3.56,.032,'Raked paths')


def ribbon(p, path, width, bottom, top, mat):
    # Join the borders at each turn, including the inside of the scrolls.
    # A narrow shoulder breaks up the highlight along the top edge.
    vs,fs = [],[]
    for i,(u,v) in enumerate(path):
        du = path[min(i+1,len(path)-1)][0]-path[max(0,i-1)][0]
        dv = path[min(i+1,len(path)-1)][1]-path[max(0,i-1)][1]
        f = width*.5/hypot(du,dv)
        k = len(vs)
        vs.extend((u-s*f*dv,v+s*f*du,z) for s,z in
                  [(1,bottom),(.93,top),(-.93,top),(-1,bottom)])
        if i:
            fs.extend((k-4+j,k-3+j,k+1+j,k+j) for j in range(3))
    fs.extend([(3,2,1,0),tuple(range(len(vs)-4,len(vs)))])
    p.add(vs,fs,mat)


def fountainside(u,v,h):
    # Alternating tapered yews and rounded cones distinguish the terraces.
    lathe(clipped,u,v,[(.164,.119*h),(.225,.188*h),(.27*h,.17*h),
                       (.71*h,.089*h),(h,.026*h)],'Tejo',9)
    clipped.vertical(u,v,-.085,.357,.065,'timber',n=6)


def scroll(sx, sy, start, end):
    v = .5*(start+end)
    mid = 7.147
    stretch = end-start
    u0 = 2.338
    sd = 1 if sy==1 else -1
    lawn.block(sx*mid,v,-.009,9.562,stretch,.077,'Mown velvet')
    for u in [u0,11.96]:
        border.block(sx*u,v,.121,.217,stretch+.19,.271,'Box')
    for u in [u0+.11,11.82]:
        for d in (start+.19,v,end-.19):
            fountainside(sx*u,d,1.846 if u>7 else 1.537)
    for d in (start,end):
        border.block(sx*mid,d,.122,9.565,.215,.282,'Box')
    # Four inward spirals enclosing a bed of roses.
    for corner in [-1,1]:
        for side in [-1,1]:
            def pos(a):
                r = 2.43-.243*a
                x = 2.219+r*cos(a-.5*pi)
                y = .257*stretch+(stretch/16.6)*r*sin(a-.5*pi)
                return (sx*(mid+corner*x),v+sd*side*y)
            path = [pos(j*2.63*pi/46) for j in range(47)]
            ribbon(border,path,.22,-.067,.32,'Box')
            # The bed runs a little past both ends of the hedge.
            ribbon(lawn,[pos(-.008),*path[1:-1],pos(2.63*pi+.008)],.856,.031,.067,'Broderie')
            for k in range(79):
                # Space the roses by distance along the spiral. A uniform
                # angle crowds the centre and leaves the outer arc bare.
                t = (k+randf(.18,.82))/79
                a = 10-sqrt(100-t*(100-(10-2.62*pi)**2))
                x,y = pos(a)
                x += (.285+randf(-.053,.053))*cos(a-.5*pi)*sx*corner
                y += (.285+randf(-.052,.052))*sin(a-.5*pi)*side*sd
                r = randf(.092,.149)
                tone = str((int(8*t)+corner)%3)
                lathe(blooms,x,y,[(.052,.74*r),(.195,r),(randf(.22,.319),.68*r)],
                      'Floribunda '+tone,6)
    lathe(clipped,sx*mid,v,[(0,.088),(.344,.153),(.627,.671),(.83,.822),
                            (1.08,.678),(1.296,.204)],'Box',11)
    for scale,finish,e in [(1.52,'Broderie',.06),(1.126,'Mown velvet',.074)]:
        lawn.vertical(sx*mid,v,.033,e,scale,finish,n=32)
    path = [(sx*(mid+1.597*cos(i*pi/20)),v+1.597*sin(i*pi/20)) for i in range(41)]
    ribbon(border,path,.23,-.037,.386,'Box')


for s in [-1,1]:
    scroll(s,1,-22.183,-6.927)
    scroll(s,-1,-46.547,-33.73)
    scroll(s,1,-66.44,-49.806)
    for d in (-27.98,-73.72):
        for a in range(2):
            x = s*(7.86+3.03*a)
            lathe(clipped,x,d,[(.04,.852),(.467,1.08),(.864,.823),(1.085,.244)],'Box',19)
            lawn.vertical(x,d,-.043,.057,1.515,'Broderie',n=32)
        for u in range(66):
            theta = tau*u/66
            x = s*(7.86+1.419*cos(theta))
            blooms.vertical(x,d+1.419*sin(theta),.05,.251,.127,'Floribunda 0',.082,5)

# Continue the far end of the axis to the bottom edge of the wide lens.
# Two scrolls enclose a long scalloped bed of flowers. A break in the
# axial planting opens onto the lower pool between the two terrace walls.
for side in (-1,1):
    lawn.block(side*10.71,-82.6,-.012,9.71,21,.076,'Mown velvet')
    lawn.block(side*10.71,-120,-.011,13.76,40,.076,'Mown velvet')
    for j in range(5):
        fountainside(side*6.153,-74.4-4.31*j,2.26)
        fountainside(side*14.749,-74.4-4.31*j,2.93)
    for y in (-79.78,-88.21,-116.5,-131.3):
        for k in range(2):
            def petal(a):
                return (1-.46*k)*(2.778+.582*cos(4*a)+.154*cos(8*a))
            points = []
            for j in range(97):
                a = j*tau/96
                r = petal(a)
                points.append((side*(10.29+r*cos(a)),y+r*sin(a)))
            ribbon(border,points,.312,-.025,.46-.16*k,'Box')
            ribbon(lawn,points,1.34-.462*k,.036,.109-.022*k,'Broderie')
            for j in range(128):
                a = (j+randf(.13,.87))*tau/128
                r = petal(a)+randf(.243,.443-.106*k)
                blooms.vertical(side*(10.29+r*cos(a)),y+r*sin(a),.085,
                                randf(.267,.414),.158-.041*k,'Floribunda '+str(k+int(y)%2),.132-.03*k,6)
        fountainside(side*10.29,y,1.98)

build(lawn,'Ground cover • parterre')
build(blooms,'Ground cover • damask roses')
build(border,'Clipped box')
build(clipped,'Pyramidal yews')

group('13  •  Fontaines')
pool = -27.9
radius = 4.797
p = city_parts()
lathe(p,0,0,[(-.106,radius),(.187,radius),(.273,radius+.142),(.382,radius+.145),
             (.414,radius-.147),(.35,radius-.217),(-.033,radius-.227)],
      'Marble basin',72,caps=False)
build(p,'Sandstone basin',0,pool)
# A very shallow ripple over the basin. Keep the surface inside the stone
# lip even at the last orbital camera position.
def basin(i,j):
    u,v = 2*i/81-1, 2*j/79-1
    x,y = 4.64*u*sqrt(1-v*v*.5),4.64*v*sqrt(1-u*u*.5)
    return xyz(*garden(x,y+pool),.252+.011*sin(21*hypot(x,y)+.27*sin(3*x))+.005*sin(9*x+7*y))
grid_mesh('Upper basin',81,79,basin,'Fjord')
p = city_parts()
lathe(p,0,0,[(.071,.745),(.557,.624),(.612,.722),(.741,.534),(1.01,.264),
             (1.14,.825),(1.211,.914),(1.233,.152),(1.477,.124)],cast,24)
# Water jets trace ballistic arcs from the crown. The fine drops break
# the arc at its foot and leave the reflected windows visible between jets.
spouts = city_parts()
for i in range(21):
    a = i*2.399
    out = (1.8,2.48,.89)[i%3]
    lift = (8.74,7.08,10.12)[i%3]*randf(.92,1.075)
    trail = []
    for j in range(17):
        t = j/16
        r = .104+out*t
        z = 1.373+lift*t-(lift+1.123)*t*t
        trail.append((r*cos(a), r*sin(a),z))
    for j,(a0,a1) in enumerate(zip(trail,trail[1:])):
        if j<=11 or dice.random()>.24:
            spouts.tube(a0,a1,.028 if j<5 else .017,'Water veil',n=5)
    for j in range(7):
        u,v = randf(-.17,.17),randf(-.17,.17)
        spouts.vertical(r*cos(a)+u,r*sin(a)+v,.241,randf(.264,.441),.05,'Water veil',.016,4)
build(p,'Font • carved limestone',0,pool)
build(spouts,'Fountain spray',0,pool)['breeze'] = .163

# Mirror pond on the lower parterre. The high coping curves past the
# edge of the path, where the water gives way to a viewing terrace.
p = city_parts()
lathe(p,0,0,[(-.046,5.27),(.146,5.32),(.294,5.394),(.388,5.43),
             (.441,5.181),(.309,5.094),(-.046,5.046)],'Marble basin',96,
      stretch=1.362,caps=False)
build(p,'Lower terrace • reflecting pool',0,-82.569)
def mirror(i,j):
    u,v = i/53-1,j/63-1
    x,y = 5.167*u*sqrt(1-v*v*.5),7.02*v*sqrt(1-u*u*.5)
    return xyz(*garden(x,y-82.569),.212+.008*sin(x*7.24+y*10.73)+.004*sin(y*21))
grid_mesh('Mirror pool',106,126,mirror,'Fjord')
p = city_parts()
for z,r in [(0,1.423),(.243,1.273),(.627,.91),(1.43,.515)]:
    p.vertical(0,0,z,z+.255,r,'Marble basin',r*.95,n=24)
lathe(p,0,0,[(.727,.837),(.843,.913),(1.45,.366),(1.531,.576),(1.68,1.136),
             (1.79,1.341),(1.917,1.339),(1.942,.618),(2.38,.427),(2.478,.487),
             (2.746,.851),(2.886,.831),(2.948,.095)],cast,23)
finial(p,0,0,2.94,1.31)
build(p,'Font • lower cascade',0,-82.569)
p = city_parts()
for i in range(53):
    angle = tau*i/53
    r = randf(.81,1.12)
    for h,dist,l in [(2.792,.824,1.851),(1.836,1.353,.165)]:
        path = []
        for j in range(6):
            t = j/5
            x = dist+.41*r*t
            path.append((cos(angle)*x,sin(angle)*x,h+(l-h)*t*t))
        for a,b in zip(path,path[1:]):
            p.tube(a,b,.025,'Water veil',.016,n=4)
build(p,'Font • lower streams',0,-82.569)['breeze'] = .078
for s in (-1,1):
    wallparts = city_parts()
    for y in (-69.4,-93.5,-108.3):
        for z,w,h in [(.13,.573,.306),(.779,.35,.085)]:
            wallparts.block(s*9.214,y,z,13.26,w,h,cast)
        for j in range(39):
            x = s*(2.681+.345*j)
            if j%13==0:
                wallparts.block(x,y,.685,.622,.715,.805,cast)
                finial(wallparts,x,y,1.064,3.34)
            else:
                wallparts.vertical(x,y,.31,.757,.081,cast,.066,6)
    build(wallparts,'Balustrade • lower gardens')
    for x,d in [(2.46,-5.31),(13.68,-4.65),(3.82,pool+3.87),(3.82,pool-3.87),
                (13.9,-22),(13.9,-34),(3.4,-48),(4.12,-74)]:
        p = city_parts()
        for z,w,h in [(0,.89,.234),(.224,.746,.123),(.338,.538,.641),(.916,.671,.144),(1.07,.82,.093)]:
            p.block(0,0,z+h/2,w,w,h,cast)
        finial(p,0,0,1.142,3.63)
        build(p,'Alabaster urn',x*s,d)
for s in (-1,1):
    for d in range(-6,-87,-11):
        city_lamp(*garden(s*12.79,d),.012,1.745,power=2.64,rot=turn)
    for d in [-6.788,-22.21,-34.53,-46.49]:
        city_lamp(*garden(1.634*s,d),.028,1.171,power=.86,rot=turn)
walks = []
for j in range(14):
    x=(j-6.5)*1.78+randf(-.37,.37)
    y=randf(-6.37,-4.903)
    if abs(abs(x)-2.46)<.83: y=-6.243
    on_path = abs(x)<1.5
    if on_path: y=-6.386
    walks.append((*garden(x,y),.002 if on_path else -.036,dice.randint(1,3)))
for y in (-9.2,-12.4,-17.7,-18.4,-21.2,-36.5,-44.7,-49.1,-68.4,-73.8):
    walks.append((*garden(randf(-1.1,1.1),y),.002,dice.randint(1,3)))
for s in [-1,1]:
    for q in [-1,1]:
        for i in [5.41,9.15]:
            walks.append((*garden(i*s,pool+q*4.3),-.036,dice.randint(1,3)))
# More of them on the main axis, along the side walks and round the lower pool.
for x,y,n in ((.62,-13.9,2),(-.84,-25.,2),(1.2,-30.6,3),(-.46,-40.2,2),(.94,-52.6,2),(-1.12,-57.3,1),(.31,-61.8,3),(1.08,-71.2,2),
              (-13.2,-13.4,2),(13.5,-19.2,1),(-13.9,-29.8,3),(13.1,-37.4,2),(-13.4,-46.2,2),(13.8,-55.1,2),(-13.3,-63.7,1),(13.2,-66.5,3),
              (-6.4,-80.9,2),(6.3,-85.6,3),(-5.1,-89.7,2),(3.3,-91.4,2),(-1.9,-97.6,3),(1.4,-101.9,2),(9.6,-98.9,2),(-10.7,-99.8,3)):
    walks.append((*garden(x,y),.004,n))
strollers('Sunday visitors',783,walks,['733933','258088','686061','344252','e9c05e','fff1de'],.388)

group('14  •  Kastanienallee')
def alley_tree(x, y, z, h, spread):
    """A street tree seen from farther away: fewer and larger leaves on the same branches."""
    x, d = garden(x,y)
    span = TreeSpan(x,d,z,leaves)
    r = Random(round(x*371)+round(d*1531)+round(h*79)).uniform
    trunk = city_parts()
    root = xyz(x,d,z)
    fork = Vector((r(-.028,.028)*h,0,.406*h))
    trunk.tube((0,0,0),fork,.026*h,'Bark',.014*h,5)
    for i in range(9):
        a = 2.4*i+r(-.19,.19)
        end = fork+Vector((cos(a),sin(a),0))*((.137 if i<5 else .079 if i<8 else .016)*spread*h)
        end.z += h*(.146+.041*i)
        trunk.tube(fork,end,.012*h,'Bark',.004*h,3)
        for j in range(5):
            t = a+2.4*j
            twig = end+Vector((cos(t),sin(t),0))*(r(.028,.084)*h*spread)
            twig.z += r(.013,.09)*h
            bud = root+xyz(*twig)
            core = root+xyz(*fork.lerp(end,r(.62,.97)).lerp(twig,.71))
            for k in range(6):
                q = t+tau*k/6
                leaves.leaf(core,bud+Vector((spread*cos(q),spread*sin(q),.44*sin(2*q)))*(.066*h),
                            .038*h,q+1.57,(0,2,4,1)[k%4],.028*h)
            for k in range(13):
                # Leaves all round the spray. The lower ones hang and stay in the shade.
                q, up_ = t+2.399*k+r(-.5,.5), r(-1.2,1.3)
                v = Vector((spread*cos(q),spread*sin(q),up_)).normalized()
                foot = bud+v*(r(.012,.056)*h)
                tip = foot+(v+Vector((r(-.5,.5),r(-.5,.5),-.35)))*(r(.03,.044)*h)
                leaves.leaf(foot,tip,r(.013,.02)*h,q+1.5,2 if up_<-.38 else (0,1,2,3,4)[int(r(0,4.99))],.01*h)
    span.finish()
    return trunk.draw('Town • street tree',x,d,z)


# One allée of clipped lime trees on each side, taller chestnuts behind.
# The last curves of the path are seen when the chart is folded away.
avenue = city_parts()
for sign in [-1,1]:
    for j in range(44):
        x = sign*16.563
        y = -.744-j*3.594
        k = randf(.87,1.08)
        avenue.vertical(x,y,-.076,1.13,.116,'timber',.086,7)
        lathe(avenue,x,y,[(.743*k,.474),(.899*k,1.075),(1.567*k,1.243),
                           (2.42*k,1.229),(3.184*k,.92),(3.512*k,.276)],'Box',11)
    # Keep the chestnuts along the edge of the path. The lower parterre
    # and the street beyond the hedge both need an unobstructed view.
    for j in range(25):
        x=sign*randf(17.979,18.869)
        y=1.28-j*4.416+randf(-.312,.312)
        if j<13:
            alley_tree(x,y,-.016,randf(4.76,7.06),1.116)
        else:
            city_tree(*garden(x,y),-.016,randf(4.76,7.06),1.116)
    avenue.block(sign*16.775,-82,.215,.47,168,.61,'Tejo')
    avenue.block(sign*20.016,-77,.666,.681,164,1.421,'Box')
    avenue.block(sign*19.907,-73,.032,3.074,160,.048,'Raked paths')
    for i in range(10):
        y = -38.91-3.9*i
        # Arms and iron legs precede the thin timber slats.
        for z in (.23,.31,.396):
            avenue.block(sign*15.203,y,z,.042,1.293,.078,'timber')
        for x in [.053,.136,.219]:
            avenue.block(sign*(15.203-x),y,.194,.077,1.293,.038,'timber')
        for t in [-1,1]:
            avenue.block(sign*15.054,y+t*.467,.098,.379,.043,.199,dark)
build(avenue,'Belvedere • clipped lime avenue')

group('15  •  Wien')
walls = ['ochre','cream','rose','stone','sandstone','white','cream','white']
roofs = ['redtile','tile','slate','tile','zinc','redtile','slate']
# Beyond the garden wall the rows turn towards the tramway. Build blocks
# all the way down the side streets so an oblique view has a proper edge.
streets, corners = city_parts(),city_parts()
surface('Vienna streets','786e6b',.61,texture=('464149',(8,7,13),.009))


def villa_attic(x,y,side,w,depth,h,rise,gable,bay):
    p = city_parts()
    step = h/4
    eave = .062+h+.008*step
    half = .5*depth+.044*step
    if gable:
        # A pair of round-headed lights on the exposed end of the row.
        front = y-w*.5-.04*step
        for s in (-1,1):
            window(p,x+s*depth*.11,front,eave+.09*rise,.537,.486*rise,'smoke',curve=.25)
        p.block(x,front-.033,eave-.034,depth+.193,.093,.083,trim)
        build(p,'Wieden • attic windows')
        p = city_parts()
    # Infill alternates a pair of roof windows and a shallow copper dormer.
    # The cheeks end inside the roof and the glazing faces the street.
    if bay==1:
        front = -.783*half
        z = eave+.217*rise
        p.block(0,front+.24*half,z+.148*rise,.937,.48*half,.346*rise,wall)
        p.block(0,front+.237*half,z+.331*rise,1.083,.551*half,.058,rib)
        for u in (-.211,.211):
            pane_h = .244*rise
            p.block(u,front-.019,z+.169*rise,.325,.048,pane_h,'cool')
            p.block(u,front-.052,z+.169*rise,.027,.029,pane_h,trim)
        p.block(0,front-.034,z+.04*rise,.923,.113,.039,trim)
    else:
        for u in (-.133*w,.133*w):
            roof_light(p,u,(-half,eave),(0,eave+rise),1.241,'zinc','smoke')
    build(p,'Wieden • roof lights',x,y,0,-side*pi/2)


for i in [-1,1]:
    row = District('Wieden • villas',468+i,.072,spaced_dormers=True,roof_course=.104)
    streets.block(i*39.64,-77,-.009,36,164,.081,'Vienna streets')
    # These end with the road bed. On the streets of the city kit they would bake them black.
    streets.block(i*22.293,-76.05,.023,1.302,165.9,.09,stonework)
    for k in [-1,1]:
        streets.block(i*(24.14+.179*k),-76.05,.039,.025,165.9,.014,'zinc')
    for j in range(6):
        d = -125.457+23.14*j
        # Stop one bay short where the street meets the transverse rows.
        count,span = (2,11.86) if j==5 else (3,20.262)
        for centre in [28.656,37.7,46.843,56.13]:
            u = d
            for bay in range(count):
                w = randf(5.052,7.41) if bay<count-1 else span-(u-d)
                h = randf(4.87,7.21)
                depth = .14*randf(-1,1)+5.71
                x = i*(centre+.5*(depth-5.71))
                finish,cover,rise = pick(walls),pick(roofs),randf(1.028,1.66)
                gable = bay==0 and (j+round(centre))%3!=0
                stacks = 1+int(bay==1 and j%2==0)-int(bay==2 and j%2==1)
                row.house(*garden(x,u+w/2),.062,w-.263,depth,h,4,finish,cover,
                          turn-i*pi/2,style='gable' if gable else 'hip',rise=rise,
                          bays=round(w),chimneys=stacks,roof_detail=centre<48)
                if centre<39 and j>=2:
                    villa_attic(x,u+w/2,i,w-.263,depth,h,rise,gable,bay)
                if centre<39:
                    corners.block(x,u+w/2,.686,depth+.179,w-.183,1.253,'stone')
                    for q in [-1,1]:
                        for t in range(3):
                            corners.block(x+q*(depth/2+.107),u+w*(.22+.28*t),.742,.067,w*.192,
                                          .871,pick(['cool','curtain','smoke','honey']))
                        # The canopy falls away from the lintel towards the street.
                        strip = [(x+q*(depth/2+r),u+w*f,z) for f in (.114,.886)
                                 for r,z in [(.084,1.224),(.468,1.119),(.468,1.035)]]
                        faces = [(0,1,4,3),(1,2,5,4)]
                        corners.add(strip,faces if q>0 else [f[::-1] for f in faces],
                                    pick(['bottle','linen','aa5441','blue']))
                u += w
            streets.block(centre*i,d+span*.5,.04,7.273,span+1.43,.119,'stone')
            for j0 in range(4):
                if 2.71+j0*4.945>span: continue
                if centre<48 and j>=2 and j0%2==0:
                    alley_tree(i*(centre+4.477),d+2.12+j0*5.12,.026,randf(3.39,5.28),.874)
                if centre<30 and j>=2:
                    alley_tree(i*21.578,d+2.71+j0*4.945,-.041,randf(3.65,5.13),1.016)
                    city_lamp(*garden(i*22.684,d+1.872+j0*4.98),.068,1.441,power=1.547)
    for j in range(74):
        x,y = (23.411 if j%2 else 24.683)*i,-129+1.754*j+randf(-.88,.91)
        if (y+125.457)%23.14>19.72 or dice.random()<.43:
            continue
        saloon('Wieden • cars',*garden(x,y),.027,1.032,turn+(-1 if j%2 else 1)*i*pi/2,
               pick(['753d36','404e6a','90724d','white','iron']))
build(streets,'Ground cover • tram lines')
build(corners,'Garden • promenade')

# Behind the palace the camera looks almost due south: across the Schweizergarten and
# the main station to Favoriten. On the left stand the Arsenal and, far out on the plain
# of the Vienna Basin, its wind farms. On the right the last limestone Alps end in the
# Schneeberg, right where the sun goes down in winter.
group('16  •  Favoriten')
bd.air(evening='a9a4c4')
lens = bd.Lens()
favoriten = bd.City('Favoriten',1874,start=6.,near=12.,far=118.,top=.3985,level=-.1,turn=.24,shrink=.3,
                    cell=(12.6,10.2),storey=.82,pitch=.6,street=.8,haze=(.03,.42),sky=.08,paint=76.)


def stand(u, top, make, bearing=0., **look):
    """Set a landmark by its place in the frame. make(k) gets the metres per frame metre there."""
    x,d = favoriten.spot(u,top)
    favoriten.put(make(1/lens.scale(d)),x,d,bearing,**look)


def arsenal(w):
    """The brick fortress of the Arsenal, with battlements and the dome of its museum."""
    b = city_parts()
    brick = bd.facade('c47d58',.026*w,.05*w,pane=(.42,.62),frame='ecc49a',lit=.2)
    copper, sand, tile = 'copper','ecc49a','c47d58'
    def crenels(x, y, z, a, c):
        n, m = max(3,round(a/(.034*w))), max(2,round(c/(.034*w)))
        for q in range(n):
            for e in (-1,1):
                b.block(x+((q+.5)/n-.5)*a,y+e*c/2,z+.009*w,.5*a/n,.012*w,.018*w,sand)
        for q in range(m):
            for e in (-1,1):
                b.block(x+e*a/2,y+((q+.5)/m-.5)*c,z+.009*w,.012*w,.5*c/m,.018*w,sand)
    for x,a,c,h in ((-.24,.33,.17,.13),(.24,.33,.17,.13),(-.45,.12,.23,.2),(.45,.12,.23,.2),(0,.17,.22,.235)):
        b.block(x*w,0,h*w/2,a*w,c*w,h*w,brick)
        b.block(x*w,0,h*w-.012*w,(a+.012)*w,(c+.012)*w,.018*w,sand)
        crenels(x*w,0,h*w,(a+.004)*w,(c+.004)*w)
        if c>.2:
            for i in (-1,1):
                for j in (-1,1):
                    lathe(b,(x+i*a/2)*w,j*c*w/2,[(0,.017*w),((h+.045)*w,.017*w),((h+.045)*w,.022*w),((h+.08)*w,.002*w)],tile,6)
    lathe(b,0,0,[(.23*w,.078*w),(.3*w,.078*w)],tile,8,pi/8)
    for a in (0,pi/4,pi/2,3*pi/4):
        for r in (-.073*w,.073*w):
            b.vertical(r*cos(a),r*sin(a),.25*w,.29*w,.011*w,'cool',n=4)
    lathe(b,0,0,[(.3*w,.086*w),(.335*w,.076*w),(.37*w,.052*w),(.392*w,.022*w),(.41*w,.016*w),(.44*w,.002*w)],copper,16)
    return b


def station(w, l, h):
    """The main station. Its white roof is folded into diamonds, each with a skylight."""
    b = city_parts()
    nx, ny = 9, 3
    a, c = w/nx, l/ny
    for i in range(nx):
        for j in range(ny):
            x, y = (i+.5)*a-w/2, (j+.5)*c-l/2
            hi, lo = h*(1.+.16*((i+j)%2)), .86*h
            mids = [(x,y-c/2,hi),(x+a/2,y,hi),(x,y+c/2,hi),(x-a/2,y,hi)]
            for k,(s,t) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
                b.face([mids[k],(x+s*a/2,y+t*c/2,lo),mids[(k+1)%4]],'f2ede2')
            b.face([(x+.62*(q-x),y+.62*(r-y),z+.02*h) for q,r,z in mids],'cool')
            b.face(mids,'dcd7cd')
    for i in range(nx+1):
        for y in (-l/2,l/2):
            b.vertical(i*a-w/2,y,0,.86*h,.02*h,'zinc',n=4)
    glass = bd.facade('b9bfc2',.16*h,.3*h,pane=(.86,.7),frame='dfe2e0',glass=('3c5264','9ab4c2'),lit=.6)
    b.block(0,.1*l,.4*h,.96*w,.7*l,.8*h,glass)
    b.block(-.18*w,-.5*l,.3*h,.5*w,.1*l,.6*h,glass)
    for i,x in enumerate((-.3,.06,.36)):
        # Two Railjets and a local train wait in front of the glass.
        b.block(x*w,-.62*l,.1*h,.26*w,.05*l,.17*h,('a32a2c','b7302e','e8e4dc')[i])
    return b


def twins(h):
    """The Wienerberg towers, two glass slabs at an angle with bridges between them."""
    b = city_parts()
    skin = bd.facade('8ea6b4',.052*h,.036*h,pane=(.9,.72),frame='b9c8d0',glass=('4c6c84','a3c0d0'),lit=.4)
    for x,y,a,q in ((-.115,0,.13,1.),(.125,.05,-.2,.91)):
        c, s = cos(a), sin(a)
        base = [(x*h+(u*c-v*s)*h,y*h+(u*s+v*c)*h) for u,v in ((-.095,-.05),(.095,-.05),(.095,.05),(-.095,.05))]
        for p,r in zip(base,base[1:]+base[:1]):
            b.face([(*p,0),(*r,0),(*r,q*h),(*p,q*h)],skin)
        b.face([(*p,q*h) for p in base],'8f9aa2')
        b.block(x*h,y*h,q*h+.012*h,.1*h,.05*h,.03*h,'8f9aa2')
    for z in (.3,.52,.74):
        b.tube((-.03*h,0,z*h),(.05*h,.04*h,z*h),.014*h,'dfe5e8',n=4)
    b.block(.02*h,-.02*h,.04*h,.6*h,.2*h,.08*h,skin)
    return b


def campus(w, h):
    """Four rounded office buildings of the Erste Campus behind white fins."""
    b = city_parts()
    skin = bd.facade('d9d4c8',.05*w,.17*h,pane=(.62,.74),frame='f4f0e6',glass=('3f5667','93adba'),lit=.45)
    for x,y,a,c,q in ((-.3,0,.2,.13,.86),(.02,.09,.19,.12,1.),(.32,0,.18,.13,.8)):
        ring = [(x*w+a*w*cos(k*tau/14)*(1+.12*cos(2*k*tau/14+x*9)),y*w+c*w*sin(k*tau/14)) for k in range(14)]
        for p,r in zip(ring,ring[1:]+ring[:1]):
            b.face([(*p,0),(*r,0),(*r,q*h),(*p,q*h)],skin)
        b.face([(*p,q*h) for p in ring],'c9c7bf')
        b.block(x*w,y*w,q*h+.05*h,.12*w,.07*w,.1*h,'a9a9a4')
    return b


# The Schweizergarten lies between the palace and the railway. Its lawns and the
# Gürtel keep the view open to the Arsenal, on the left, and to the main station.
gurtel = [(-74.,31.),(-40.,38.),(-16.,41.9),(6.,43.),(30.,41.8),(74.,34.)]
favoriten.reserve(lens.x-3.6,42.2,33.,11.6,.03)
favoriten.avenue(gurtel,2.7,trees=False)
stand(-6.05,.4485,lambda k: arsenal(4.9*k),.12,name='Arsenal',flood=.16,haze=.08)
stand(-7.95,.4335,lambda k: bd.tv_tower(3.2*k,tone='d3cdc2',pods=3,pod=.76,wide=1.5),name='Funkturm Arsenal',haze=.15)
for u in (-7.,-5.1):
    x,d = favoriten.spot(u,.4525)
    lamp('Arsenal • floodlight',xyz(x,d,favoriten.ground(x,d)+.3),46,.8,'ffc488',xyz(x,d+3.4,favoriten.ground(x,d)+2.4))
# Apartments and offices around the main station.
for u,top,h,w in ((-3.3,.4475,1.42,.42),(-2.8,.4455,1.62,.42),(-2.3,.447,1.3,.42)):
    stand(u,top,lambda k: bd.skyscraper(h*k,w*k,.42*k,style='slab',pitch=.24,storey=.3),.24,name='Parkapartments',haze=.08)
stand(-.95,.4495,lambda k: campus(2.*k,.62*k),.1,name='Erste Campus',haze=.07)
stand(2.1,.4485,lambda k: station(4.4*k,2.5*k,.7*k),.05,name='Hauptbahnhof',haze=.07)
stand(4.8,.4475,lambda k: bd.skyscraper(3.2*k,.95*k,.6*k,style='ribbon',tone='e4dfd4',pitch=.2,storey=.25),.2,name='ÖBB-Turm',haze=.08)
for u,top,h,w in ((5.66,.446,2.75,.54),(6.12,.447,2.1,.52),(5.4,.449,1.35,.46)):
    stand(u,top,lambda k: bd.skyscraper(h*k,w*k,.56*k,style='glass',tone='93a3b0',pitch=.2,storey=.25),.32,name='The Icon',haze=.08,clear=0.)
# Belvedere 21, a steel pavilion on stilts in the park, with its slim tower.
x,d = favoriten.spot(-4.25,.4595)
b = city_parts()
b.block(0,0,.95,2.5,1.7,.9,bd.facade('4d5358',.31,.45,pane=(.84,.8),frame='6a7075',glass=('5f7f92','b7cad2'),lit=.7))
b.block(0,0,1.44,2.6,1.8,.1,'3f4448')
b.block(0,0,.25,1.5,1.,.5,'cool')
for i in (-1,1):
    for j in (-1,1):
        b.block(i*1.05,j*.68,.27,.09,.09,.54,'3f4448')
b.block(2.1,.2,1.5,.34,.34,3.,'c9c4b8')
favoriten.put(b,x,d,.2,name='Belvedere 21',haze=.05)

# Favoriten: the domes of St Anthony, the brick water tower and the Wienerberg.
stand(1.,.4265,lambda k: bd.church(2.6*k,2,wall='f1dfc0',roof='slate',head='dome',crossing='dome',slim=.95,nave=.6),.1,name='Antonskirche',flood=.45,haze=.14)
stand(10.6,.4235,lambda k: twins(2.75*k),.1,name='Twin Towers Wienerberg',haze=.2)
stand(13.1,.4265,lambda k: bd.tower(2.2*k,.56*k,wall='b96b48',trim='e9cfa6',head='tent',cap='7d8f86',share=.68,clock=False,top=1.28,sides=16),name='Wasserturm Favoriten',flood=.2,haze=.16)
for i,(u,h) in enumerate(((-4.95,1.15),(-4.5,.92),(-4.1,1.3))):
    stand(u,.4125,lambda k: bd.skyscraper(h*k,.36*k,.36*k,style=('stone','slab','glass')[i],pitch=.13,storey=.16),.3,name='Monte Laa')
# Gasometers, a power station and the dome in the Central Cemetery on the far left.
for i in range(4):
    stand(-20.8+1.24*i,.4285-.0008*i,lambda k: bd.gasometer(1.3*k),.3,name='Gasometer',flood=.18,haze=.18)
stand(-15.6,.4115,lambda k: bd.domed(1.7*k,1.2*k,wall='efe8da',cap='copper',turrets=4,wings=1.05,portico=False),.3,name='Friedhofskirche',flood=.35,haze=.25)
for u,top,h,head in ((-11.6,.4315,2.1,'spire'),(.7,.4155,1.4,'needle'),(15.6,.4345,2.4,'spire'),(19.2,.418,1.6,'helm')):
    stand(u,top,lambda k: bd.church(h*k,1,wall='c98d6a' if h>2 else 'efe3cb',head=head,roof='slate',cap='copper'),.7,name='Pfarrkirche',flood=.2 if h>2 else .35)
for i,(u,h) in enumerate(((-14.4,1.4),(-13.5,1.55),(-12.7,1.35),(-11.8,1.5),(-10.8,1.4),(-10.1,1.5),(-9.2,1.35),
                         (-3.9,1.3),(-3.1,1.45),(-2.4,1.25),(-1.5,1.4),(-.6,1.3))):
    stand(u,.4005,lambda k: bd.turbine(h*k,angle=.4+1.7*i,tone='a3a8b6'),.2,name='Windpark',haze=.08)

# Two old roads lead out of the city, to Laxenburg on the right and to Simmering on the
# left. Terraces line them all the way, and their lamps point to the horizon at night.
chance = Random(1100)
rows = [(city_parts(),limit,air) for limit,air in ((62.,.17),(77.,.25),(103.,.36))]


def terrace(way, width, side):
    """Houses along one side of a road through (x, d) points, smaller with the distance."""
    d = way[0][1]+chance.uniform(3.6,5.)
    while d < 101:
        k = favoriten.size(d)
        (x0,d0),(x1,d1) = next(leg for leg in zip(way,way[1:]) if d <= leg[1][1])
        a = atan2(d1-d0,x1-x0)
        c, v = cos(a), sin(a)
        w, deep, rise = chance.choice((4,5,6))*.6*k, 2.5*k, .95*k
        h = (chance.choice((3,4,4,5))*.82+.15)*k
        off = side*((width/2+.62)*k+deep/2)
        x, y = x0+(x1-x0)*(d-d0)/(d1-d0)-v*off, d+w/2*v+c*off
        # A side street or a garden now and then.
        d += w*v+(.02 if chance.random()<.84 else 1.1*k)
        if not favoriten.plots.reserve(x,y,w,deep,a):
            continue
        z = favoriten.ground(x,y)
        def at(i, j, t):
            return x+i*w/2*c-j*deep/2*v, y+i*w/2*v+j*deep/2*c, z+t
        b = next(batch for batch,limit,_ in rows if y < limit)
        tone = chance.choice(('f1e2c3','e4cfa2','dcc6a4','efe9dc','d2c6b3','e2bb92'))
        tile = chance.choice(('a9583f','8f4c39','7a5e52','74767c','9c5140'))
        # Windows in the same steps of size as in the blocks behind.
        step = .8**round(log(k)/log(.8))
        skin = bd.facade(tone,.6*step,.82*step,lit=.34)
        ring = [(-1,-1),(1,-1),(1,1),(-1,1)]
        for m,n in zip(ring,ring[1:]+ring[:1]):
            b.face([at(*m,-.6*k),at(*n,-.6*k),at(*n,h),at(*m,h)],skin)
        for m in (-1,1):
            b.face([at(-m,-1.08*m,h-.05*k),at(m,-1.08*m,h-.05*k),at(m,0,h+rise),at(-m,0,h+rise)],tile)
            b.face([at(m,-m,h),at(m,m,h),at(m,0,h+rise)],tone)


for places,width in (((7.7,47.),(7.45,60.),(7.4,80.),(7.05,100.),(6.95,116.)),2.6),(((-10.9,44.),(-10.7,60.),(-10.9,80.),(-10.4,100.),(-10.3,116.)),2.4):
    way = [(lens.x+u/lens.scale(d),d) for u,d in places]
    favoriten.avenue(way,width)
    for side in (-1,1):
        terrace(way,width,side)
for i,(b,limit,air) in enumerate(rows):
    bd.put(b,f'Favoriten • terraces {i+1}',0,0,0,haze=air,sky=.08,paint=limit>76)


def district(x, d):
    u = (x-lens.x)*lens.scale(d)
    r = chance.random()
    if -10.4<u<8.8 and d<(54 if u<4.2 else 45):
        return 'park'
    if d>99:
        return ('field','field','copse','village','park')[int(5*r)] if u<3 else ('estate','villas','park','copse')[int(4*r)]
    if d>76:
        if -14<u<-8:
            return 'copse' if r<.6 else 'villas'
        return ('quarter','estate','villas','quarter','park')[int(5*r)]
    return 'park' if r<.08 else 'square' if r<.12 else 'quarter'
favoriten.fill(kinds=district,floors=(4,4,5,5),roof=('gable','hip','gable','mansard'),leafy=.8,lit=.3,lamps=5,
               walls=('f1e2c3','e4cfa2','dcc6a4','efe9dc','d2c6b3','e2bb92','c9cdbd'),
               roofs=('a9583f','8f4c39','7a5e52','b0664a','74767c','87665a','9c5140'),
               trees=('4d6a3a','68823f','3d5a37','7c8b48'),slabs=(3,4,5,6),crops=('9caa60','c7b970','b2b064','7f985a'))
favoriten.stats()
# Trams and cars on the Gürtel.
b = city_parts()
for i in range(74):
    x = -62+1.68*i+chance.uniform(-.3,.3)
    if chance.random()<.42:
        continue
    d = next(q+(e-q)*(x-p)/(r-p) for (p,q),(r,e) in zip(gurtel,gurtel[1:]) if x<=r)
    k = favoriten.size(d)
    d += (.44 if i%2 else -.44)*k
    z = favoriten.ground(x,d)+.06
    if i%11==5:
        # A red and white tram, three cars long.
        for q in (-1,0,1):
            for z0,h,m in ((.05,.36,'c22f2b'),(.41,.3,'honey'),(.71,.12,'f0ebe0')):
                b.block(x+1.62*q*k,d,z+(z0+h/2)*k,1.54*k,.5*k,h*k,m)
    else:
        b.block(x,d,z+.16*k,1.02*k,.44*k,.24*k,('3d4a5c','c9c6be','8f2f2c','e9e5da','2e3338')[i%5])
        b.block(x-.05*k,d,z+.35*k,.56*k,.4*k,.16*k,'cool')
b.draw('Favoriten • traffic on the Gürtel',0,0,0)

bd.hills('Leithagebirge',[(-34,.7),(-23,.8),(-19.5,1.05),(-15,.8),(-11,.55),(-7,.42),(-3,.3),(1,.36),(4,.42),(8,.5),(34,.5)],
         d=176.,foot=.3978,haze=.5,sky=.12,seed=4,detail=.7)
# From left to right: Wechsel, Rax and the long back of the Schneeberg.
bd.mountains('Schneeberg',[(-34,.02),(-1.,.02),(.4,.4),(1.6,.76),(2.6,.84),(3.6,.66),(4.4,.95),(5.1,1.1),(5.75,1.5),(6.25,1.7),(6.75,1.64),(7.4,1.84),
                           (8.05,1.7),(8.6,1.24),(9.5,1.12),(10.6,.96),(11.8,.72),(13.4,.94),(15,.7),(17,.8),(20,.62),(34,.5)],
             d=218.,foot=.3975,haze=.4,sky=.1,rugged=.75,snow=.98,treeline=.36,seed=9,detail=1.)
bd.hills('Anninger',[(-34,.02),(10.6,.02),(12.2,.45),(13.8,.8),(15.2,.7),(16.8,1.15),(18.8,.95),(20.6,1.32),(22.6,1.05),(34,1.)],
         d=160.,foot=.3983,haze=.34,sky=.06,seed=6,detail=.7)


# Warm floodlighting on the masonry and a colder pool of light catching
# the fountain. The city beyond the palace keeps its softer lights.
for side in (-1,1):
    for x,d,h,power in [(5.88,-4.35,2.38,28),(10.57,-5.31,3.16,49),(14.99,-5.5,3.05,33)]:
        lamp('Belvedere • garden flood',xyz(*garden(x*side,d),.563),
             power,1.356,'ffce9a',xyz(*garden(x*side,d+2.745),h))
    for v in (-27.9,-82.569):
        lamp('Font • light',xyz(*garden(1.743*side,v-.891),.412),5.86,.477,'9cdef9',
             xyz(*garden(0,v),1.656))
lamp('Marble Hall',xyz(*garden(.67,-6.751),2.94),92,3.9,'ffe4ac',xyz(*garden(0,-3.13),4.65))


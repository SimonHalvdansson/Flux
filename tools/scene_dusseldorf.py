"""Düsseldorf • moored in the eastern harbour, looking towards the Zollhof.

The camera looks east-north-east, about 60 degrees, from the Julo-Levin-Ufer: the white house of the
Zollhof stands towards the city and so on the left, next to the Rheinturm. Behind them the panorama
is folded into the frame in its true order, from Krefeld (336 degrees) and the Arena (346) over the
bridges (8 to 49), the Altstadt (41), the Dreischeibenhaus (54) and the Johanneskirche (62) to
St. Peter (99) and the Bergisches Land. The Altstadt has moved about ten degrees to the right, into
the gap beside the tower.

Each building has its own plan and section. Tilt and taper happen at the
floor slabs, while the frames projecting from them keep their jambs upright.
The old port and the park beyond the radio tower share the same waterline.
"""
from math import atan2, hypot, radians, sqrt, tau
from random import Random

import numpy as np

from city_districts import District
from civic import archivolt, frieze, lathe, ribbed_roof, rings, strollers, tricolour
from hillside import Batch, TreeSpan, aim_camera, color, foliage, key, moments

distance, pitch, focus = 243.08, 7.654, 6.431
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),pitch,394.151)
import backdrop as bd    # measures the frame with the camera above
lens = bd.Lens()
sc['orbit_target'] = tuple(xyz(0,0,focus))
rhein = Random(1999)
random, uniform, pick = rhein.random, rhein.uniform, rhein.choice


def local(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


group('11  •  Handelshafen')
for name,light,dark,density in [
        ('Putz','fffcf4','d8cdbb',(3.982,5.616,3.213)),
        ('Putzkante','f9eddf','c1b6a8',(5.144,4.63,1.233)),
        ('Guss','d2d4d7','909c9f',(5.313,3.25,9.345)),
        ('Kai','ddcfb4','716858',(6.341,4.152,2.068)),
        ('Muschelkalk','ddbe93','b88d64',(4.645,4.917,2.761)),
        ('Ziegelrot','bb5940','6a3028',(3.48,5.728,3.243)),
        ('Steinrot','e9a673','a45e3c',(6.611,5.31,3.36)),
        ('Granit','bb9081','755855',(3.424,2.925,2.611)),
        ('Pflaster','b49683','7e746c',(7.14,6.38,2.155)),
        ('Hafengras','9aba59','34502f',(3.814,4.385,2.873))]:
    surface(name,light,.704,texture=(dark,density,.017))
for name,light,dark,glow in [
        ('Fluss','4d6b87','283951',.091),('Himmel','abc5d4','6696bb',.083),
        ('Jalousie','6f8c95','335063',.042),('Abendlicht','e6c09f','816453',.111),
        ('Segel','f3e4c3','867366',.218),('Studio','ffd785','b68b55',1.93)]:
    surface(name,light,.29,.45,(dark,(4.913,6.832,6.278),.0038),glow)
surface('Aluminium','bdcdd7',.299,.59,('646e77',(3.213,4.626,7.511),.0092))
surface('Spiegel','dbe0de',.186,.794,('7d8d9e',(3.51,4.15,4.993),.012))
surface('Schimmer','dde5eb',.246,.581,('878fa6',(4.347,5.116,6.49),.007))
surface('Heck','e1ebef',.39,.14,('c9d3da',(4.08,3.672,1.54),.006))
surface('Signal','ff4911',.226,glow=4.213)
surface('Neon','7ddafb',.187,glow=1.66)
surface('Glaslicht','ffe4b4',.194,glow=2.308)
white,lip,concrete,stone = 'Putz','Putzkante','Guss','Kai'
iron,alloy,mirror,clinker = '29333f','Aluminium','Spiegel','Ziegelrot'
cloud,day,warm,lampglass = 'Himmel','Fluss','Studio','Glaslicht'
glass = [day,'Jalousie',day,cloud,day,'Abendlicht','Jalousie','Segel',warm]


def ripples(i,j):
    x,v = (i-301)*.216,-107.286+j*.182
    u = x+.133*sin(x*.7+v*.815)+.226*sin(.511*x-v*.64)
    z = .009*sin(u*1.721+v*4.19)+.011*sin(.785*u+v*2.359)
    z += .006*sin(u*1.22-v*7.367)+.003*cos(2.317*u+v*10.968)
    return xyz(x,v,z)


# The rows under the two quays are left out.
grid_mesh('Hafenbecken',602,510,lambda i,j: ripples(i,j+126),'Fjord')
alignment = -.169
street = 0,1.171
street_level = .728


def quay(u,v):
    return local(*street,alignment,u,v)


def stand(b,label,u=0,v=0,level=street_level,rotation=0):
    return b.draw(label,*quay(u,v),level,alignment+rotation)


bank = city_parts()
bank.block(0,5.022,-.167,137.,19.955,1.761,stone)
stand(bank,'Road bed',level=0)
promenade = city_parts()
promenade.block(0,-2.35,.711,131.,5.073,.076,'Pflaster')
promenade.block(0,-4.779,.768,131.,.511,.148,concrete)
promenade.block(0,-4.993,.234,131.,.239,.273,iron)
for k in range(-64,65):
    u = k*.937
    promenade.block(u,-4.973,.508,.926,.171,.539,pick([stone,'754538','7c4a3d','brick']))
    promenade.block(u,-5.06,.723,.928,.249,.149,stone)
    if k%2:
        promenade.vertical(u,-4.877,.826,.951,.053,iron,n=6)
        promenade.vertical(u,-4.877,.95,.991,.093,iron,n=6)
        promenade.block(u,-5.11,.341,.147,.131,.701,'timber')
stand(promenade,'Alter Zollhafen',level=0)


group('12  •  Der Neue Zollhof')
# A strip of apartments and offices undulates along the waterfront.
# A rounded rectangular plan works for the white plaster blocks. The
# stainless building uses a rippling section, the brick one has sharp
# folds and skewed corners. Sample by arc length for regular bay widths.


def girth(width,depth,count,exponent,kind,phase):
    n = 240
    raw,dist = [],[0.]
    for j in range(n+1):
        a = tau*j/n-.5*pi
        c,s = cos(a),sin(a)
        radius = (abs(c)**exponent+abs(s)**exponent)**(-1/exponent)
        if kind==mirror:
            radius += .112*sin(a*5+phase)+.027*cos(a*8-phase)
        elif kind==clinker:
            radius += .032*cos(a*4+phase)
        uv = .5*radius*c*width,.5*radius*s*depth
        if raw:
            dist.append(dist[-1]+hypot(uv[0]-raw[-1][0],uv[1]-raw[-1][1]))
        raw.append(uv)
    q = 0
    for i in range(count):
        target = dist[-1]*i/count
        while dist[q+1]<target:
            q += 1
        factor = (target-dist[q])/(dist[q+1]-dist[q])
        yield tuple(a+(b-a)*factor for a,b in zip(raw[q],raw[q+1]))


def block(u,v,w,depth,floors,kind,bend,twist,rot,*,crown=.16,slope=0):
    skin = city_parts()
    step = .706 if kind==mirror else .666
    h = step*floors
    bend *= 1.427
    twist *= 1.241
    phase = uniform(-2.3,4.6)
    power = {clinker:10.62,mirror:3.81,white:2.857}[kind]
    bays = round((w+depth)*1.691/.532)
    divisions = 2 if kind==mirror else 1
    plan = list(girth(w,depth,bays*divisions,power,kind,phase))

    def point(i,z,extra=0):
        x,y = plan[i%len(plan)]
        f = z/h
        if kind==clinker:
            sway = f*1.517 if f<.66 else 1.-.677*(f-.66)
        else:
            sway = f+.071*sin(f*tau)
        r = twist*f
        if kind==mirror:
            r += .034*cos(x*2.75+z*.947+phase)
        t = 1+extra+.053*(f-.5)
        return (sway*bend+t*(x*cos(r)-y*sin(r)),
                t*(y*cos(r)+x*sin(r))+.134*sin(f*pi),
                z)

    def course(z,extra=0):
        return [point(i,z,extra) for i in range(len(plan))]

    # The top is not necessarily parallel to the intermediate floors.
    def coping(z,extra):
        return [(x,y,z+x*slope) for x,y,_ in course(z,extra)]

    slabs = [course(step*j) for j in range(floors+1)]
    tone = alloy if kind==mirror else '873b2c' if kind==clinker else lip
    for j in range(floors):
        for i,(p,q) in enumerate(zip(slabs[j],slabs[j][1:]+slabs[j][:1])):
            k = (i+1)%len(plan)
            facing = [p,q,slabs[j+1][k],slabs[j+1][i]]
            mat = kind
            if kind==mirror:
                mat = 'Schimmer' if (j+i*5)%11 in (0,3) else mirror
            elif kind==clinker and random()<.061:
                mat = 'a64f34'
            skin.add(facing,[(0,1,2,3)],mat)
            if i%divisions:
                continue
            z = step*(j+.48)
            k = i+divisions
            a,c = point(i,z),point(k,z)
            delta = c[0]-a[0],c[1]-a[1]
            span = hypot(*delta)
            ex,ey = delta[0]/span,delta[1]/span
            # Return frames start within the section, even where the wall
            # leans outwards. Steel and white glass catch a warm rim.
            x,y = (a[0]+c[0])*.5,(a[1]+c[1])*.5
            front = .149 if kind==mirror else .121

            def here(dx,dz,offset=front):
                return x+dx*ex+offset*ey,y+dx*ey-offset*ex,z+dz

            ww = min(.176,.302*span)
            hh = .249 if j==0 else .209
            corners = [(-1,-1),(1,-1),(1,1),(-1,1)]
            rect = [here(ww*dx,hh*dz) for dx,dz in corners]
            inner = [here((ww-.032)*dx,(hh-.034)*dz) for dx,dz in corners]
            deep = [here(ww*dx,hh*dz,-.111) for dx,dz in corners]
            strips = [(t,(t+1)%4,(t+1)%4+4,t+4) for t in range(4)]
            skin.add(rect+deep,strips,tone)
            skin.add(rect+inner,strips,'Schimmer' if kind!=clinker else 'c49167')
            r = random()
            pane = warm if r<.122 else pick(glass[:-1])
            if kind==mirror and r<.42:
                pane = 'Segel' if j%3 else warm
            skin.add(inner,[(0,1,2,3)],pane)
            if (i+1)%7!=0:
                skin.add([here(dx*.013,dz*(hh-.034),front+.011) for dx,dz in corners],
                         [(0,1,2,3)],alloy if kind!=clinker else iron)
    rings(skin,[slabs[-1],coping(h+crown,.011)],kind)
    rings(skin,[coping(h+crown,.023),coping(h+crown+.043,.023)],alloy)
    rings(skin,[coping(h+crown+.041,-.025),coping(h+crown+.058,-.027)],'zinc')
    if abs(slope)<.14 and w>2.312 and depth>1.85:
        skin.block(bend,.126,h+crown+.187,w*.362,depth*.336,.194,concrete)
        skin.block(bend,.126,h+crown+.336,w*.39,depth*.347,.043,alloy)
        for jj in [-1,1]:
            skin.block(bend+w*.133*jj,.097,h+crown+.396,w*.119,depth*.187,.115,alloy)
    stand(skin,{'Putz':'Haus C • Putz',clinker:'Haus A • Klinker',mirror:'Haus B • Edelstahl'}[kind],
          u,v,rotation=rot)


# The three groups step down towards the promenade in small overlapping
# wings. Keep a slit of shadow between the material changes.
block(-6.148,4.176,3.356,4.17,13,white,-.288,.203,.058,crown=.529,slope=.094)
block(-4.024,3.161,2.894,4.572,10,white,.581,-.184,-.172,crown=.194,slope=-.086)
block(-8.238,2.563,2.931,4.519,8,white,-.731,-.14,.082,crown=.388,slope=.161)
block(-6.374,.797,3.68,3.615,6,white,.412,.167,-.125,crown=.443,slope=-.136)
block(-3.956,1.052,2.182,2.699,5,white,.259,-.068,.088,crown=.163,slope=.052)
block(-8.283,-.305,2.633,2.458,4,white,.317,-.227,.289,crown=.292,slope=.133)
block(.481,3.613,3.305,3.431,7,mirror,.359,.237,.486,crown=.627,slope=-.124)
block(-.912,1.414,2.866,3.862,6,mirror,.219,-.144,.394,crown=.31,slope=.057)
block(1.528,.419,3.317,2.936,5,mirror,-.312,.261,.153,crown=.414,slope=-.093)
block(-.367,-.714,1.828,1.527,4,mirror,-.336,-.186,-.063,crown=.284,slope=-.102)
block(8.916,2.314,3.492,3.918,11,clinker,-.472,.219,.158,crown=.243,slope=-.119)
block(5.84,2.643,3.019,3.771,9,clinker,.386,-.249,-.063,crown=.271,slope=-.07)
block(4.768,-.127,2.523,2.753,6,clinker,.597,-.14,.221,crown=.207,slope=-.097)
block(7.948,-.601,4.482,2.743,5,clinker,.537,-.112,-.112,crown=.371,slope=.092)


group('13  •  Fernsehturm am Rheinpark')
tower = -11.408,15.381
spire = city_parts()
# The basket is a pair of superimposed cones with a stepped antenna gallery.
# All levels, inclined glass and radial knees share one vertical axis.
lathe(spire,0,0,[(.574,.982),(1.331,.74),(1.451,.704),(8.227,.382),
                 (8.994,.393),(9.247,.479),(9.874,.993)],concrete,28)
lathe(spire,0,0,[(9.786,.982),(9.892,1.079),(10.024,1.134)],iron,28)
for j in range(28):
    a,b = j*tau/28,(j+1)*tau/28
    def arc(t,r,h):
        return cos(t)*r,sin(t)*r,h
    for z,r,q in [(9.922,1.06,1.148),(10.214,1.156,1.237)]:
        mat = pick([warm,day,'Segel','Abendlicht',cloud])
        spire.add([arc(a,r,z),arc(b,r,z),arc(b,q,z+.237),arc(a,q,z+.237)],[(0,1,2,3)],mat)
        spire.tube(arc(a,r+.021,z-.011),arc(a,q+.018,z+.27),.017,alloy,n=4)
    spire.tube(arc(a,.441,9.181),arc(a,.962,9.847),.023,concrete,n=4)
    if j%2:
        spire.tube(arc(a,.881,9.787),arc(a,.925,9.782),.042,iron,n=5)
lathe(spire,0,0,[(10.141,1.171),(10.231,1.193)],iron,28)
lathe(spire,0,0,[(10.432,1.262),(10.541,1.276),(10.582,1.132)],alloy,28)
lathe(spire,0,0,[(10.53,.783),(10.892,.582),(11.443,.392)],iron,22)
for j in range(3):
    z = 10.53+.401*j
    r = 1.224-.157*j
    lathe(spire,0,0,[(z,r),(z+.034,r+.016)],'Neon',28)
    lathe(spire,0,0,[(z+.031,r+.017),(z+.107,r+.019)],white,28)
    for k in range(12-j*2):
        a = k*tau/(12-j*2)
        x,y = (r-.117)*cos(a),(r-.117)*sin(a)
        if j==2 or k%2:
            spire.vertical(x,y,z+.091,z+.247,.024,concrete,n=4)
            spire.tube((x,y,z+.186),(x+.048*cos(a),y+.048*sin(a),z+.196),
                       .079,white,.044,n=7)
        if k in (1,6):
            spire.vertical(x,y,z+.244,z+.296,.037,'Signal',n=6)
lathe(spire,0,0,[(11.26,.274),(11.556,.198),(12.146,.159)],concrete,16)
for i in range(8):
    z = 12.112+i*.154
    spire.vertical(0,0,z,z+.159,.126-i*.011,white if i%2 else 'b63326',n=9)
spire.vertical(0,0,13.29,13.448,.043,'Signal',n=7)
# A strand of portholes marks the clock on the shaft.
for i in range(37):
    h = 2.062+.176*i
    r = .752-.0448*h
    spire.tube((-.122,-r+.074,h),(-.127,-r-.013,h),.036,
               lampglass if i%8 in (0,1,3,4) else iron,n=5)
spire.draw('Rheinturm',*tower,0)
for side in [-1,1]:
    lamp('Rheinturm • uplight',xyz(tower[0]+side*1.976,tower[1]-1.613,4.819),
         48.638,1.437,'b7d5fc',xyz(*tower,8.593))


group('14  •  Segelclub')
deck, navy, stripe = 'timber','153050','Heck'
# Slender cruising sloops double-moored along a narrow pontoon. Hull
# sections change curvature and rise towards both ends. Stays are kept
# thin enough that even several layers leave the office facades visible.


def cruiser(u,v,length,rot,colour,*,sloop=True,detail=True):
    boat = city_parts()
    n = 10
    outline = [(-.439,-.111),(-.161,-.149),(.129,-.126),(.343,-.073),(.512,0),
               (.343,.073),(.129,.126),(-.161,.149),(-.439,.111),(-.471,0)]

    def line(k,height,width):
        return [(length*k*x,length*width*y,length*(height+(.021*x+.039)*x*x)) for x,y in outline]

    rings(boat,[line(.86,-.063,.635),line(.97,.014,.957)],navy)
    rings(boat,[line(.97,.014,.957),line(1.,.084,1.)],colour)
    rings(boat,[line(1.,.063,1.014),line(1.,.076,1.017)],navy if colour==stripe else stripe)
    rings(boat,[line(1.,.084,1.013),line(.995,.094,1.014)],stripe)
    rings(boat,[line(.953,.095,.887),line(.931,.102,.878)],deck)
    cabin = .163 if sloop else .201
    boat.block(length*-.273,0,length*.109,.19*length,.188*length,.017*length,navy)
    frieze(boat,-length*.019,0,[(.093*length,.458*length,.189*length),
                              (cabin*length,.357*length,.146*length)],stripe)
    boat.block(-.021*length,0,(cabin+.011)*length,.387*length,.149*length,.029*length,stripe)
    for sign in [-1,1]:
        for i in range(4):
            x = (i-1.5)*.088-.021
            boat.block(x*length,.085*sign*length,(cabin-.026)*length,
                       .07*length,.014*length,(.043 if sloop else .061)*length,navy)
        boat.block(length*-.266,sign*length*.074,length*.114,.192*length,.03*length,.032*length,stripe)
        if not detail:
            continue
        for j in range(3):
            x = (-.324+.184*j)*length
            boat.tube((x,.131*sign*length,.086*length),(x-.011*length,.144*sign*length,.036*length),
                      .012*length,stripe,n=5)
    if detail:
        for i in range(n):
            x,y,_ = line(1.,.08,1.)[i]
            a,c,h = line(1.,.139,1.)[i]
            b,d,j = line(1.,.139,1.)[(i+1)%n]
            boat.tube((x,y,.081*length),(a,c,h),length*.0027,alloy,n=4)
            boat.tube((a,c,h),(b,d,j),length*.0024,alloy,n=4)
    if sloop:
        h = uniform(.798,.991)
        boat.vertical(.039*length,0,.14*length,h*length,.008*length,alloy,.004*length,n=6)
        boat.vertical(.039*length,0,h*length,(h+.018)*length,.012*length,lampglass,n=5)
        boat.tube((.039*length,0,.233*length),(-.35*length,0,.247*length),length*.021,
                  pick([navy,'245b92','a53824']),n=7)
        for k in [-1,1]:
            for end in [(k*.441,0,.116),(.019,.138*k,.091)]:
                boat.tube((.039*length,0,h*length),tuple(length*a for a in end),.0036*length,alloy,n=4)
        boat.block(.039*length,0,h*.734*length,length*.009,length*.223,length*.009,alloy)
        if detail:
            boat.add([(.039*length,0,(h+dz)*length) for dz in [0,-.057]]+
                     [(.146*length,.016*length,(h-.022)*length)],[(0,1,2)],'ba3028')
    else:
        boat.block(-.03*length,0,.261*length,.331*length,.146*length,.041*length,navy)
        boat.vertical(.082*length,0,.271*length,.383*length,.004*length,alloy,n=5)
        boat.block(.081*length,0,.344*length,.036*length,.136*length,.028*length,stripe)
    stand(boat,'Segelboot' if sloop else 'Motoryacht',u,v,0,rot)


def pontoon(u,v,length,rotation=0):
    b = city_parts()
    b.block(0,0,.049,length,.572,.274,iron)
    b.block(0,0,.172,length+.016,.617,.112,deck)
    for sign in [-1,1]:
        b.block(0,sign*.299,.183,length,.057,.089,concrete)
    for j in range(round(length/.311)):
        x = -.5*length+(j+.5)*length/round(length/.311)
        b.block(x,0,.234,.041,.523,.012,'856644')
    for j in range(round(length/3.25)+1):
        x = -.5*length+j*length/round(length/3.25)
        b.vertical(x,0,-.236,.717,.084,iron,n=7)
        b.vertical(x,0,.71,.784,.09,lampglass if j%3==1 else white,n=6)
        b.vertical(x,0,.782,.848,.092,iron,.054,n=6)
    stand(b,'Schwimmsteg',u,v,0,rotation)


pontoon(-13.441,-6.773,18.381)
pontoon(18.552,-7.981,17.956)
pontoon(9.218,-10.074,4.514,-pi/2)
for i,params in enumerate([
        (-19.227,-8.625,5.176,.252,navy),(-12.451,-8.428,4.346,-.041,stripe),
        (-7.231,-8.884,4.318,.376,stripe),(11.438,-10.712,4.524,-1.247,'bcbcb6'),
        (13.921,-10.811,4.919,-1.18,navy),(16.321,-10.936,6.233,-1.192,stripe),
        (18.751,-10.913,4.624,-1.317,'702c29'),(22.186,-10.613,4.942,-1.238,stripe),
        (3.591,-9.741,4.17,.279,stripe),(6.524,-7.26,3.387,.077,'21466e')]):
    cruiser(*params,sloop=i not in (1,4,7,9))
for x in [-17.,-8.43,13.621,21.958]:
    z = city_parts()
    depth = -6.78 if x<0 else -7.982
    for sign in [-1,1]:
        z.tube((sign*.326,-4.832,1.242),(sign*.326,depth,.628),.027,alloy,n=6)
    z.add([(-.341,-4.83,.873),(.341,-4.83,.873),(.341,depth,.228),(-.341,depth,.228)],[(0,3,2,1)],alloy)
    stand(z,'Gangway',x,0,0)


group('15  •  Unterbilk')
# A few older houses close the quay west of the offices.
front = District('Unterbilk • Rheinufer',1725,.103)
for x,d,w,depth,h,floors,bays,wall,roof,turn,rise in [
        (-39.583,9.993,3.645,3.004,2.449,3,6,'ae7759','8b6661',.321,0),
        (-35.397,9.803,4.382,4.187,2.493,4,7,'efe1d2','5d6374',-.288,0),
        (-30.992,9.504,3.818,3.383,3.485,4,6,'ae7759','5d6374',-.203,0),
        (-25.824,9.647,5.34,4.122,3.679,5,8,'efe1d2','674738',.294,.629),
        (31.32,9.641,4.616,3.35,2.115,3,7,'ae7759','bd6845',-.21,.716)]:
    front.house(x,d,.624,w,depth,h,floors,wall,roof,turn,style='hip' if rise else 'flat',
                rise=rise or .7,bays=bays,dormers=rise>0)
for x,d,h in [(-33.978,17.409,3.061),(-31.162,7.771,3.113),(-23.827,7.771,3.333),(3.954,17.409,2.562)]:
    city_tree(x,d,.533,h,1.666)

# Slender strips of dark glass and continuous balconies at the edges
# of the basin.
def atrium(u,v,w,d,H,angle,levels,trim=alloy,windows=day,shade=.08):
    building = city_parts()
    floor = H/levels
    building.block(0,0,H*.5,w,d,H,windows)
    for j in range(levels+1):
        z = j*floor
        building.block(0,0,z,w+.088,d+.138,.094 if j%4 else .133,trim)
        if j==levels:
            continue
        count = round(w/.407)
        for i in range(count):
            t = w*((i+.5)/count-.5)
            if i%3==0:
                building.block(t-.063,-.5*d-.073,z+floor*.5,.043,.072,floor,trim)
            m = pick([day,day,'Jalousie',warm,cloud,'Segel','Abendlicht'])
            if random()<.23:
                building.block(t,-.5*d-.031,z+floor*.491,w*.886/count,.04,.706*floor,m)
    building.block(0,.113,H+.115,w*.482,d*.614,.238,alloy)
    for i in [-1,1]:
        for j in range(6):
            building.block(w*.502*i,(j-2.5)*d/6,H*.5,.073,.063,H,trim)
        building.vertical(w*.402*i,d*.467,H,H+.263,.027,alloy,n=5)
        building.vertical(w*.402*i,d*.467,H+.262,H+.331,.047,'Signal',n=5)
    dist = District('MedienHafen • Kontore',1997,shade)
    dist.finish(building,*quay(u,v),street_level,alignment+angle)


atrium(-23.564,5.771,5.17,4.831,3.836,-.078,6,lip,day)
atrium(-16.238,2.124,7.483,4.973,3.218,-.017,5,'c2b7a1','Jalousie')
atrium(-10.71,3.371,2.844,4.664,3.319,.047,5,alloy,day)
atrium(32.756,6.031,4.344,4.729,6.854,-.083,11,'d7d5c8',day)
atrium(38.421,6.248,6.313,5.121,7.716,-.201,12,clinker,day)

# The old grain warehouses on Franziusstraße have smaller openings. The
# parapet follows the clinker face over the wide roll-up doors.
store = District('Speicher',1873,.026)
for i,(h,brick) in enumerate([(5.262,'af6747'),(4.109,'af6747'),(5.208,'9e4f38'),(5.276,'brick'),(4.63,'934733')]):
    u = 12.879+3.747*i
    store.house(*quay(u,2.643),.679,3.689,5.917,h,7,
                brick,'zinc',alignment,
                style='flat',bays=6,chimneys=1)
    b = city_parts()
    for sign in [-1,1]:
        b.block(1.782*sign,-3.019,h*.491,.149,.179,h,clinker)
        b.block(.898*sign,-3.039,.536,1.507,.273,1.098,stone)
        b.block(.898*sign,-3.218,.449,1.309,.142,.939,day)
        b.block(.898*sign,-3.218,.956,1.416,.189,.103,alloy)
    b.block(0,-3.027,h,3.719,.284,.128,'Muschelkalk')
    b.block(0,-3.169,1.116,3.659,.92,.119,iron)
    stand(b,'Restaurantzeile',u,2.643)


group('16  •  Am Handelshafen')
rhein.seed(1999)
rhein.getrandbits(32*20978)     # the quay keeps its planting and its people
# Windowed cylinder next to the former customs buildings. The vertical
# fins turn with the curtain wall rather than a profile pasted to the quay.
drum = city_parts()
lathe(drum,0,0,[(0,1.734),(3.976,1.739)],'Jalousie',22)
for i in range(23):
    a = i*tau/23
    b = (i+1)*tau/23
    drum.vertical(1.764*cos(a),1.764*sin(a),.083,4.051,.041,concrete,n=5)
    for k in range(6):
        z = k*.636
        drum.add([(1.751*cos(t),1.751*sin(t),z+h) for t,h in
                  [(a,.119),(b,.119),(b,.619),(a,.619)]],[(0,1,2,3)],pick(glass))
for j in range(7):
    z = j*.636
    drum.vertical(0,0,z,z+.112,1.792,concrete,n=24)
drum.vertical(0,0,3.914,4.031,1.826,white,n=24)
drum.vertical(0,0,4.018,4.314,1.353,alloy,n=20)
stand(drum,'Studio • Rotunde',-14.871,-.147)
wardrobe = ['353b53','f9efdd','bc4929','d2ab6c','ac2831','6d6137','174864','7c8bbc']
people = []
for j in range(43):
    u = (j-22)*1.653
    v = -3.699+uniform(-.272,.477)
    people.append((*quay(u+uniform(-.619,.636),v),.754,pick([1,2,2,3])))
    if j%2:
        city_lamp(*quay(u-.683,-4.38),.774,1.231,'modern',power=2.056 if abs(u)<25 else 0)
    if j%5==0 or j in (14,21,24,28):
        city_tree(*quay(u-.21,-2.571),.767,uniform(1.382,2.39),1.387,well=True)
    elif j%3==1 and j<27:
        city_planter(*quay(u+.596,-2.512),.759,.973,.433,.286,'stone',alignment)
for i in range(4):
    b = city_parts()
    for u in range(9):
        b.block((u-4)*.181,-.163,.814,.183,.122,.132,'aa2539' if u%2 else 'f6efdb')
        b.add([((u+du-4)*.181,y,z) for du,y,z in
               [(-.5,-.211,.861),(.5,-.211,.861),(.5,.869,1.156),(-.5,.869,1.156)]],
              [(0,1,2,3)],'aa2539' if u%2 else 'f6efdb')
    stand(b,'Bistro',11.924+3.746*i,-1.566)
for i in range(7):
    u = 11.297+i*1.866
    cafe = city_parts()
    cafe.vertical(0,0,0,.739,.018,'timber',n=5)
    cafe.vertical(0,0,.147,.195,.243,'Muschelkalk',n=9)
    for j in range(10):
        a = j*tau/10
        b = (j+1)*tau/10
        cafe.add([(cos(a)*.674,sin(a)*.674,.559),(cos(b)*.674,sin(b)*.674,.559),
                  (0,0,.777)],[(0,1,2)],'dfae58' if i%3==1 else stripe)
        cafe.add([(cos(t)*.674,sin(t)*.674,z) for t,z in [(a,.486),(b,.486),(b,.559),(a,.559)]],
                 [(0,1,2,3)],'be7f3e' if i%3==1 else 'e2dbc5')
        if j%2==0:
            cafe.block(.353*cos(a),.353*sin(a),.081,.137,.137,.157,'timber')
    stand(cafe,'Café',u,-2.348)
strollers('Promenade',1025,people,wardrobe,.302)

# A preserved quay crane and its surviving rail pair in the old dockside.
# Small riveted triangular trusses taper from the cab to the pulleys.
def dock_crane(u,v,angle):
    body = city_parts()
    grey = '486064'
    ruddy = 'b54227'
    for i in [-1,1]:
        for j in [-1,1]:
            body.tube((.656*i,.544*j,.141),(.339*i,.356*j,1.864),.103,grey,.137,n=5)
            body.block(i*.647,j*.548,.104,.427,.189,.172,'iron')
        body.tube((i*.627,-.509,.413),(.411*i,.32,1.57),.043,grey,n=5)
        body.block(0,.552*i,.244,1.624,.123,.137,grey)
    body.vertical(0,0,1.711,2.239,.612,grey,n=10)
    body.block(0,0,2.241,2.613,1.472,.217,ruddy)
    body.block(-.526,0,2.723,1.432,1.071,.756,grey)
    body.block(-.553,0,3.147,1.546,1.131,.159,'zinc')
    body.block(.554,0,2.652,.772,1.054,.548,ruddy)
    body.block(.599,0,3.173,.863,1.071,.521,'Jalousie')
    body.block(.557,0,3.471,.971,1.143,.112,grey)

    def jib(t,k,j):
        return .689+t*4.834,.34*j*(1-.691*t),2.534+t*4.527+.341*k*(1-.711*t)

    for j in [-1,1]:
        for k in [-1,1]:
            body.tube(jib(0,k,j),jib(1,k,j),.061,grey,.037,n=5)
        for i in range(14):
            k = -1 if i%2 else 1
            body.tube(jib(i/14,k,j),jib((i+1)/14,-k,j),.028,grey,n=4)
        body.tube((-.859,j*.344,2.913),(.162,j*.299,5.337),.079,ruddy,n=5)
        body.tube((.162,j*.299,5.337),(.337,.294*j,2.478),.063,grey,n=5)
        body.tube((.162,j*.299,5.337),jib(.972,1,j),.019,iron,n=4)
        body.tube(jib(1.,-1,j),(5.509,.116*j,3.341),.017,iron,n=4)
    body.tube((5.503,-.162,3.387),(5.503,.162,3.387),.131,ruddy,n=7)
    body.vertical(5.5,0,3.111,3.347,.032,'iron',n=5)
    stand(body,'Portalkran',u,v,rotation=angle)


dock_crane(24.916,-3.227,-.584)
dock_crane(-26.483,-2.726,-2.418)
for u in [-1,1]:
    tracks = city_parts()
    for j in [-1,1]:
        tracks.block(u*28.613,-3.232+j*.551,.753,17.927,.058,.039,alloy)
    stand(tracks,'Ground cover • Kranschienen',level=0)
for u,v,h in [(-6.331,-3.298,2.172),(-.187,-2.436,2.427),(8.147,-3.221,2.911),
              (14.148,-2.895,2.182),(-13.164,-2.886,2.539)]:
    lamp('Wall washer',xyz(*quay(u,v),1.049),27.417,1.373,'ffdbac',
         xyz(*quay(u,v+2.634),h))


group('17  •  The Living Bridge')
# The footbridge widens in the middle, with a lighted restaurant on
# separate piles. A small sun terrace projects down to the water on
# the near side. Neither one has to follow camera motion.
east = quay(33.742,-4.767)
west = -25.316,-83.387
course = atan2(east[1]-west[1],east[0]-west[0])
length = hypot(east[0]-west[0],east[1]-west[1])
orange = 'bc5834'


def bridge(x,y):
    return local(*west,course,x,y)


def elevation(x):
    return .859+1.263*sin(x*pi/length)


def breadth(x):
    return 1.36+.588*sin(x*pi/length)


def girlande(b):
    """Red and white flags along the back rail, leaving the view from the restaurant clear."""
    for j in (14,20,26,32,50,56,62,68,74):
        def line(t):
            u = length*(j+6*t)/96.
            return u,breadth(u)+.04*sin(t*tau),elevation(u)+2.15-1.53*t*(1.-t)
        for t in (0.,1.) if j in (32,74) else (0.,):
            x,y,z = line(t)
            b.vertical(x,y,elevation(x)+1.024,z+.07,.025,iron,n=5)
            b.vertical(x,y,z+.034,z+.126,.054,lampglass,n=5)
        for k in range(11):
            a,c = line(k/11),line((k+1)/11)
            b.tube(a,c,.009,iron,n=3)
            x,y,z = line((k+.5)/11)
            tail = x+.094,y-.181-.067*sin(k),z-.379-.056*cos(k*1.1)
            cloth = ('c92d29','fff2d6','df4e34','fff2d6')[k%4]
            pts = [line((k+.1)/11),tail,line((k+.89)/11)]
            b.face(pts,cloth)
            b.face(pts[::-1],cloth)
            if k:
                b.vertical(a[0],a[1],a[2]-.086,a[2]+.014,.049,lampglass,n=4)


spine, parades = city_parts(),[]
for j in range(2):
    q = length*(.294 if j else .706)
    for sign in [-1,1]:
        frieze(spine,q,sign*.866,[(-.293,1.112,1.114),(.244,1.069,1.049),
                        (.311,.791,.651),(elevation(q)-.246,.829,.634)],concrete)
        spine.block(q,1.493*sign,.196,1.855,.411,.496,iron)
        spine.block(q,1.687*sign,.307,1.617,.19,.126,'Glaslicht')
for i in range(96):
    start,end = length*i/96,length*(i+1)/96
    face = []
    for x in [start,end]:
        y,z = breadth(x),elevation(x)
        face.append([(x,-y,z-.183),(x,-.648*y,z-.367),(x,.648*y,z-.367),
                     (x,y,z-.183),(x,y,z),(x,-y,z)])
    rings(spine,face,concrete,caps=i in (0,95))
    spine.add([(x,y*(breadth(x)-.079),elevation(x)+.012) for x,y in
               [(start,-1),(end,-1),(end,1),(start,1)]],[(0,1,2,3)],deck)
    for sign in [-1,1]:
        if sign<0 and 40<=i<45:
            continue
        p = (start,sign*breadth(start),elevation(start))
        q = (end,sign*breadth(end),elevation(end))

        def raised(point,h):
            return point[0],point[1],point[2]+h

        for dz,r,finish in [(-.106,.064,orange),(.436,.042,alloy),(.124,.019,alloy),
                            (.242,.019,alloy),(.348,.019,alloy)]:
            spine.tube(raised(p,dz),raised(q,dz),r,finish,n=4)
        for t in (0,.5):
            mid = tuple((1.-t)*a+t*b for a,b in zip(p,q))
            spine.tube(raised(mid,-.11),raised(mid,.439),.023,alloy,n=4)
        if i%6==2:
            spine.vertical(*p,p[2]+.728,.038,iron,n=5)
            spine.vertical(*p[:2],p[2]+.697,p[2]+.993,.071,lampglass,n=6)
            spine.vertical(*p[:2],p[2]+.989,p[2]+1.046,.071,iron,n=6)
            if 23<i<76:
                lamp('Lichtband',xyz(*bridge(*p[:2]),p[2]+.72),2.781,.384)
    if i%3==1 and random()<.668:
        parades.append((*bridge(start,uniform(-.938,.964)),elevation(start)+.031,pick([1,2,3])))
girlande(spine)
spine.draw('Hafenbrücke',*west,0,course)
strollers('Spaziergang',931,parades,wardrobe,.431)


def ponton():
    b = city_parts()
    q = length*42.241/96
    h = elevation(q)
    for dx in [-2.622,-.881,.881,2.622]:
        for dy in [-1.967,1.967]:
            b.vertical(dx,dy,-.343,.793,.197,concrete,n=8)
            b.vertical(dx,dy,.837,5.963,.092,alloy,n=6)
    for j in range(3):
        z = [.731,h,4.101][j]
        height = [h-.731,4.101-h,1.877][j]
        b.block(0,0,z-.016,6.234,6.234,.219,concrete)
        b.block(0,0,z+height*.5,5.819,5.819,height-.158,day)
        b.block(0,0,z+.146,6.017,6.017,.214,iron)
        for t in range(4):
            def side(x,y):
                return [(x,y),(-y,x),(-x,-y),(y,-x)][t]
            for i in range(9):
                x = (i-4)*.637
                m = pick([warm,cloud,'Segel',day,'Abendlicht'])
                b.add([(*side(x+u,-2.939),z+k) for u,k in [(-.291,.257),(.291,.257),
                       (.291,height-.134),(-.291,height-.134)]],[(0,1,2,3)],m)
                b.vertical(*side(x-.321,-2.978),z,z+height,.043,iron,n=4)
            for i in [-1,1]:
                b.vertical(*side(i*2.922,-2.944),z,z+height,.112,concrete,n=4)
    b.block(0,0,5.971,6.292,6.292,.21,alloy)
    b.block(0,0,6.129,5.834,5.834,.123,'zinc')
    for t in range(4):
        b.block(.75,(t-1.5)*.878,6.334,2.189,.677,.316,alloy)
        for u in [-1,1]:
            b.vertical(.75+.539*u,(t-1.5)*.878,6.444,6.554,.273,iron,n=10)
    b.block(.432,-4.414,.638,6.814,3.079,.297,'timber')
    for x in [-1.876,.419,2.719]:
        b.vertical(x,-4.421,.763,2.286,.039,alloy,n=5)
        b.vertical(x,-4.421,1.897,2.31,1.06,white,.092,n=9)
        b.vertical(x,-4.421,.774,1.082,.282,'timber',n=8)
        for i in range(4):
            a = i*pi*.5
            b.block(x+.534*cos(a),-4.421+.534*sin(a),.937,.278,.29,.298,orange)
    for sign in [-1,1]:
        b.vertical(.437+sign*3.23,-5.746,-.471,1.491,.131,iron,n=6)
        b.vertical(.437+sign*3.23,-5.746,1.389,1.561,.159,lampglass,n=6)
    # A steel ring beam and the cantilever of the terrace sit on the
    # same piloti. Keep the entrance landing flush with the bridge deck.
    for j in [-1,1]:
        for i in range(3):
            b.block(j*2.936,(i-1)*2.134,h+.881,.12,.098,1.973,concrete)
        b.block(0,j*3.019,6.149,6.133,.051,.148,iron)
        b.block(j*3.018,0,6.149,.051,6.117,.148,iron)
    cafe = b.draw('Restaurant am Steg',*bridge(q,-4.396),.331,course)
    cafe.scale *= .842
    lamp('Terrasse',xyz(*bridge(q,-8.914),2.119),5.632,.471)


ponton()


group('18  •  Am Julo-Levin-Ufer')
# The near dock has been cleared for the summer. Its slabs run on below the picture.
kai = .739
bank_edge = [(-75.45,-72.16),(-36.36,-78.317),(-25.12,-81.479),
             (10.216,-79.131),(25.241,-74.283),(64.295,-71.247)]
land = [(72.413,-161.339)]+list(reversed(bank_edge))+[(-79.988,-162.72)]
city_paving(surface('Hafenpflaster','cdbda5',.86,texture=('a69580',(1.3,1.7,2.2),.02)),1.34,.67,.0665)
base = city_parts()
base.add([(x,y,kai) for x,y in land],[tuple(range(len(land)))],'Hafenpflaster')
base.draw('Road bed',0,0,0)
parts = city_parts()
rings(parts,[[(x,d,z) for x,d in land] for z in (-.447,.738)],'brick',caps=False)
parts.draw('Hafenmauer',0,0,0)
rhein.seed(1999)
rhein.getrandbits(32*22346)     # the ships on the Rhine keep their cargo


for u in (-19.43,-9.336,-3.914,3.639,8.649,17.248):
    lamp('Reflexe',xyz(*quay(u,-4.387),2.83),12.416,.983,'ffdcad',
         xyz(*quay(u,-.812),4.179))
for u in (-14.736,3.623,14.961):
    lamp('Anleger',xyz(*quay(u,-8.811),1.216),2.626,.427,'d8f1ff')


# --- Beyond the harbour ------------------------------------------------------------------
# The Rhine passes behind the radio tower, turns away at its knee and leaves the frame at the
# upper left. Both banks share one curve of ground, level at the quays, up to the horizon.
class Riverside(bd.City):
    """A part of the town whose streets, trees and lamps end at a bank. The river is drawn below."""
    def _river(self,*_):
        pass

    def quay(self,bank):
        """bank runs with the water on its right-hand side."""
        way = bd._walk(bank,.9)
        return self.river([(x+4.*v,d-4.*u) for x,d,u,v in way],8.)


terrain = dict(near=22.,far=104.,top=.43,level=.71,shrink=.37,storey=.45,pitch=.35,haze=(.05,.5),
               paint=62.,start=22.)
centre = Riverside('Innenstadt',1288,turn=.37,cell=(9.4,7.4),street=.68,**terrain)
oberkassel = Riverside('Oberkassel',1909,turn=-.31,cell=(8.2,6.4),street=.62,**terrain)
air = centre.haze
masonry = bd._matter('9a8d80',air,.1,shade=.72,grain=2.3), bd._matter('d8cbbb',air,.1,shade=.86)
bow = 66.   # take the live water around the turn and under the last section of stone quay


def city_bank(d):
    """The right bank: harbour mouth, radio tower, Kniebrücke and the quays of the Altstadt."""
    return float(np.interp(d,(19.5,21.5,25.,30.,36.,42.,48.,53.5,56.,58.5,61.,65.,71.,80.,91.,106.),
                             (-22.,-15.,-11.,-8.3,-6.3,-5.,-4.2,-4.,-6.5,-9.8,-13.,-16.6,-21.8,-28.5,-35.5,-43.)))


def meadow_bank(d):
    """The left bank: the outer shore of Oberkassel, its tip at the Kniebrücke, the reach behind."""
    return float(np.interp(d,(34.,36.,38.5,41.5,45.,48.,50.5,54.,60.,68.,78.,90.,106.),
                             (-62.,-50.,-40.,-30.,-22.,-17.1,-15.3,-16.7,-21.,-26.6,-33.,-39.,-46.5)))


right_shore = [(city_bank(d),d) for d in np.arange(105.,19.,-1.5)]
left_shore = [(meadow_bank(d),d) for d in np.arange(35.,106.,1.)]


def level(d):
    """The river, averaged over a few metres so that its reflections change slowly."""
    run = [d+k for k in range(-9,10)]
    return sum(centre.base(v)-.71*centre.size(v) for v in run)/len(run)


def spot(u,d):
    """The ground at depth d that shows u metres right of the middle of the frame."""
    return u/lens.scale(d,centre.base(d)),d


def low_light(g):
    """Water at a shallow angle: the low sky, streaks of wind and the path of the evening sun."""
    at = g.node('NewGeometry').outputs['Position']
    x,d = (g.node('VectorMath',at,tuple(xyz(*v)),operation='DOT_PRODUCT').outputs['Value']
           for v in ((1.,0.,0.),(0.,1.,0.)))
    def grain(u,v,detail):
        where = g.node('CombineXYZ',g.math('MULTIPLY',x,u),g.math('MULTIPLY',d,v)).outputs[0]
        return g.node('TexNoise',where,None,1.,detail,.6).outputs[0]
    share = g.node('MapRange',d,24.,104.,0.,1.).outputs[0]
    shine = g.math('ADD',g.math('MULTIPLY',share,.29),
                   g.node('MapRange',grain(.17,.61,5.),.32,.68,.14,.46).outputs[0])
    shine = g.math('MULTIPLY',shine,g.daily(dict(day=1.,evening=.66,dawn=.8,dusk=1.1,night=1.1)))
    tones = []
    for k in (0,1):
        tone = g.node('RGB')
        for frame,phase in moments:
            deep = color('31566f',dict(day=1.05,evening=.9,dawn=.76,dusk=.31,night=.12)[phase])
            key(tone.outputs[0],'default_value',bd._low_sky(phase) if k else deep,frame)
        tones.append(tone.outputs[0])
    body = g.node('Emission',g.blend(shine,*tones),1.)
    ray = g.math('DIVIDE',g.math('MULTIPLY',g.math('SUBTRACT',x,lens.x),bd.focus/lens.c),
                 g.math('SUBTRACT',d,lens.d))
    side = g.daily({p: bd.sunrise if p=='dawn' else bd.sunset for p in bd.lighting})
    off = g.math('DIVIDE',g.math('SUBTRACT',ray,side),2.1)
    band = g.math('EXPONENT',g.math('MULTIPLY',g.math('MULTIPLY',off,off),-1.))
    chop = g.node('MapRange',grain(1.3,3.7,2.),.49,.66,0.,1.).outputs[0]
    gold = g.node('Emission',color('ffcf96'))
    g.set(gold.inputs[1],g.math('MULTIPLY',g.math('MULTIPLY',band,chop),
                                g.daily(dict(evening=1.4,dusk=.12,dawn=.9,day=.08,night=.03))))
    veil = g.node('Emission')
    for frame,phase in moments:
        key(veil.inputs[0],'default_value',bd._air(phase,.4),frame)
    haze = g.math('MULTIPLY',g.math('POWER',share,.75),.43)
    lit = g.node('AddShader',body.outputs[0],gold.outputs[0])
    return d,g.node('MixShader',haze,lit.outputs[0],veil.outputs[0]).outputs[0]


def rhine():
    """The knee of the Rhine between Oberkassel and the Altstadt, and its long reach to the north."""
    mat = material('Fjord')
    tree = mat.node_tree
    # Far off the water shows the low sky rather than what the ripples of the harbour mirror.
    g = bd._Graph(mat)
    out = tree.nodes['Material Output'].inputs['Surface']
    d,sheen = low_light(g)
    share = g.node('MapRange',d,20.,54.,0.,1.,interpolation_type='SMOOTHSTEP').outputs[0]
    tree.links.new(g.node('MixShader',share,out.links[0].from_socket,sheen).outputs[0],out)
    mat.cycles.emission_sampling = 'NONE'
    def bend(i,j):
        d = 17.+(bow-17.)*j/92.
        a,b = max(meadow_bank(d),-lens.reach(d)-4.)-.7,city_bank(d)+.7
        x = a+(b-a)*i/84.
        swell = .683*sin(.691*x+.722*d)+.391*cos(1.377*x-.913*d)
        z = .0113*sin(1.129*x+3.617*d+swell)+.0067*cos(.913*x-5.713*d+.647*swell)
        return xyz(x,d,level(d)+z)
    grid_mesh('Rhein',84,92,bend,mat)
    far = surface('Distance • Rhein','31566f',.3)
    g = bd._Graph(far)
    tree = far.node_tree
    tree.links.new(low_light(g)[1],tree.nodes['Material Output'].inputs['Surface'])
    far.cycles.emission_sampling = 'NONE'
    def reach(i,j):
        d = bow-3.+(105.-bow+3.)*(j/36.)**1.2
        a,b = meadow_bank(d)-1.2,city_bank(d)+1.2
        return xyz(a+(b-a)*i/20.,d,level(d)-.09*max(0.,1.-(d-bow+3.)/14.))
    sheet = grid_mesh('Valley • Rhein',20,36,reach,far)
    sheet.visible_shadow = False


def embankment(label,route,lift=.02):
    """A quay wall with a pale coping along the water."""
    b = city_parts()
    for (a,c),(x,d) in zip(route,route[1:]):
        k,q = centre.size(c),centre.size(d)
        p,r = centre.base(c)+lift*k,centre.base(d)+lift*q
        b.face([(a,c,level(c)-.3),(x,d,level(d)-.3),(x,d,r),(a,c,p)],masonry[0])
        n = hypot(x-a,d-c)
        u,v = -(d-c)/n,(x-a)/n
        b.face([(a-.04*u,c-.04*v,p+.03*k),(x-.04*u,d-.04*v,r+.03*q),
                (x+.3*q*u,d+.3*q*v,r+.03*q),(a+.3*k*u,c+.3*k*v,p+.03*k)],masonry[1])
        b.face([(a-.04*u,c-.04*v,p-.07*k),(x-.04*u,d-.04*v,r-.07*q),
                (x-.04*u,d-.04*v,r+.03*q),(a-.04*u,c-.04*v,p+.03*k)],masonry[1])
    b.draw(label,0,0,0)


def harp(h,stems,ends,reach,width,cables,*,deck,piers=(),paired=True,tone='d3d8d9'):
    """A bridge of the Düsseldorf family: level deck, plain steel stems, parallel cables.

    stems are their places along the deck, reach is what the cables hold to the left and right.
    """
    b = city_parts()
    (x0,x1),w,road,t = ends,width,deck*h,.02*h
    b.block((x0+x1)/2,0,road-t,x1-x0,.7*w,1.4*t,'8b949a')
    b.block((x0+x1)/2,0,road,x1-x0,w,.7*t,tone)
    b.block((x0+x1)/2,0,road+.4*t,x1-x0,.84*w,.3*t,'74757a')
    for x in stems:
        for y in (-.5*w,.5*w) if paired else (0.,):
            b.block(x,y,.5*h,.028*h,.022*h,h,tone)
            for k in range(1,cables+1):
                z = road+(h-road)*k/cables*.98
                for s,r in zip((-1,1),reach):
                    b.tube((x,y,z),(x+s*r*k/cables,y,road),.0072*h,'ece8e0',n=3)
            b.block(x,y,h,.02*h,.02*h,.02*h,bd._spark('ff4a30',9.))
    for x in piers:
        b.block(x,0,.5*road-.1,.045*h,.62*w,road+.2-t,'b3a99d')
    n = round((x1-x0)/(.19*h))
    for i in range(n+1):
        for y in (-.47*w,.47*w):
            b.block(x0+(x1-x0)*i/n,y,road+.05*h,*[.011*h]*3,bd._spark('ffc27a',7.))
    return b


def barge(l,cargo):
    """A Rhine barge, deep in the water, with its wheelhouse aft. The bow points along +x."""
    b = city_parts()
    w,h = .1*l,.021*l
    plan = ((-.5,-.32),(-.47,-.5),(.4,-.5),(.47,-.29),(.5,0),(.47,.29),(.4,.5),(-.47,.5),(-.5,.32))
    for low,high,s,paint in ((-.4,.72,1.,'2c3b47'),(.72,1.,1.01,'e6dfd2')):
        rings(b,[[(x*l*s,y*w*s,z*h) for x,y in plan] for z in (low,high)],paint)
    b.block(.05*l,0,1.12*h,.71*l,.78*w,.3*h,'5b4a44')
    if cargo=='coal':
        for i in range(6):
            frieze(b,(-.245+.118*i)*l,0,[(1.2*h,.115*l,.7*w),(2.5*h,.05*l,.2*w)],'34333a')
    elif cargo=='sand':
        for i in range(5):
            frieze(b,(-.235+.142*i)*l,0,[(1.2*h,.139*l,.7*w),(2.4*h,.06*l,.2*w)],'d8b988')
    else:
        for i in range(11):
            for j in range(rhein.choice((1,2,2,3))):
                b.block((-.26+.062*i)*l,0,(1.75+1.15*j)*h,.058*l,.72*w,1.1*h,
                        rhein.choice(('b5502f','3f6d8a','c9a23c','5f7f57','ded6ca','8b3a35')))
    b.block(-.405*l,0,1.9*h,.1*l,.74*w,1.9*h,'f1ece2')
    b.block(-.39*l,0,3.4*h,.05*l,.6*w,1.3*h,'3a5b78')
    b.block(-.39*l,0,4.15*h,.062*l,.72*w,.25*h,'f1ece2')
    b.vertical(.45*l,0,h,3.6*h,.0025*l,'e9e4da',n=4)
    b.block(.45*l,0,3.7*h,*[.008*l]*3,bd._spark('ffe2b0',6.))
    return b


def lambertus(h):
    """The brick hall church of the Altstadt, choir along +x.

    Its spire was rebuilt in 1815 with timber that was too green, and it has twisted ever since.
    """
    b = city_parts()
    t,wall,trim = .15*h,'a65f45','d3b196'
    b.block(0,0,.24*h,t,t,.48*h,wall)
    for z in (.15,.3,.475):
        b.block(0,0,z*h,1.08*t,1.08*t,.012*h,trim)
    for k in range(4):
        for z,q in ((.09,.06),(.225,.075),(.39,.09)):
            for s in ((-1,1) if z>.3 else (0,)):
                bd._pane(b,0,0,k*pi/2,.505*t,.22*s*t,(z-.5*q)*h,(.32 if z>.3 else .26)*t,q*h,'smoke',True)
    turns = []
    for k in range(11):
        s = k/10
        r = .61*t*(1.-s)**.93+.004*h
        lean,twist = .2*t*sin(pi*s)-.16*t*s,.39+1.25*s
        turns.append([(r*cos(j*tau/8+twist)+.5*lean,r*sin(j*tau/8+twist)+lean,(.48+.5*s)*h)
                      for j in range(8)])
    rings(b,turns,'465160')
    b.vertical(-.08*t,-.16*t,.97*h,1.03*h,.006*h,'bronze',n=5)
    # Three aisles under one steep roof, and the choir of five sides.
    l,w,eave,ridge = .56*h,.34*h,.2*h,.43*h
    x0,x1 = .45*t,.45*t+l
    b.block((x0+x1)/2,0,eave/2,l,w,eave,wall)
    b.add([(x0,-.53*w,eave),(x1,-.53*w,eave),(x1,0,ridge),(x0,0,ridge),(x1,.53*w,eave),(x0,.53*w,eave)],
          [(0,1,2,3),(4,5,3,2)],'4d5866')
    b.face([(x0,.5*w,eave),(x0,-.5*w,eave),(x0,0,ridge-.01*h)],wall)
    end = [(x1+.42*w*cos(a),.46*w*sin(a)) for a in [-pi/2,-pi/5,pi/5,pi/2]]
    for p,q in zip(end,end[1:]):
        b.face([(*p,0),(*q,0),(*q,eave),(*p,eave)],wall)
        b.face([(p[0]*1.01,p[1]*1.1,eave),(q[0]*1.01,q[1]*1.1,eave),(x1,0,ridge)],'4d5866')
    for i in range(5):
        for s,a in ((-1,0),(1,pi)):
            x = x0+l*(i+.5)/5
            bd._pane(b,x,0,a,.505*w,0,.045*h,.045*h,.125*h,'smoke',True)
            b.block(x+.1*l,s*.52*w,.09*h,.018*h,.05*w,.18*h,trim)
    return b


def schlossturm(h):
    """What is left of the castle: a round tower, a polygonal storey and an arcade on top."""
    b = city_parts()
    r = .19*h
    lathe(b,0,0,[(0,1.05*r),(.05*h,r),(.55*h,.97*r)],'e5d6bb',18)
    for z in (.2,.375,.55):
        lathe(b,0,0,[(z*h,1.05*r),((z+.016)*h,1.05*r)],'c9ab87',18)
    lathe(b,0,0,[(.566*h,1.0*r),(.735*h,1.0*r)],'eadfc9',12)
    lathe(b,0,0,[(.735*h,1.1*r),(.755*h,1.1*r)],'c9ab87',12)
    lathe(b,0,0,[(.755*h,.92*r),(.9*h,.92*r)],'smoke',12)
    for k in range(12):
        a = k*tau/12
        b.vertical(1.0*r*cos(a),1.0*r*sin(a),.755*h,.9*h,.085*r,'eadfc9',n=5)
        for z,q in ((.12,.05),(.29,.055),(.46,.055),(.645,.075)):
            if k%2:
                bd._pane(b,0,0,a,1.012*r,0,(z-.5*q)*h,.05*h,q*h,'smoke',True)
    lathe(b,0,0,[(.9*h,1.13*r),(.925*h,1.13*r)],'eadfc9',12)
    lathe(b,0,0,[(.925*h,1.12*r),(h,.03*r)],'55606c',12)
    return b


def dreischeibenhaus(h):
    """Three thin slabs, slipped past each other. The one in the middle is the tallest."""
    b = city_parts()
    l,t = .9*h,.086*h
    glass = bd.facade('b9c9c8',.08*h,.05*h,pane=(1.1,.52),glass=('4f7079','7fa3a8'),lit=.22,haze=None)
    for y,shift,top in ((-1.3*t,-.17*l,.9*h),(0,.02*l,h),(1.3*t,.19*l,.9*h)):
        q = .8*l if y else .94*l
        for s in (-1,1):
            ring = [(shift-.5*q,y+s*.5*t),(shift+.5*q,y+s*.5*t)][::-s]
            b.face([(*ring[0],0),(*ring[1],0),(*ring[1],top),(*ring[0],top)],glass)
            b.block(shift+s*.5*q,y,.5*top+.005*h,.012*h,1.05*t,top+.01*h,'e6eaea')
        b.block(shift,y,top+.006*h,q,1.12*t,.012*h,'dfe4e4')
        b.block(shift,y,top+.03*h,.4*q,.5*t,.05*h,'aab4b6')
    return b


def stadttor(h):
    """The glass gate over the river tunnel: two raking office slabs, three storeys across the top."""
    b = city_parts()
    w,l,skew = .6*h,.3*h,.3
    glass = bd.facade('90a8b4',.034*h,.05*h,pane=(.86,.68),frame='aabfc9',glass=('4c6c7f','7a9eb0'),
                      lit=.2,haze=None)
    def at(x,y,z):
        return x+skew*y,y,z
    def box(x0,x1,z0,z1,mat):
        for (p,q),(r,s) in (((x0,-l/2),(x1,-l/2)),((x1,-l/2),(x1,l/2)),((x1,l/2),(x0,l/2)),((x0,l/2),(x0,-l/2))):
            b.face([at(p,q,z0),at(r,s,z0),at(r,s,z1),at(p,q,z1)],mat)
        b.face([at(x0,-l/2,z1),at(x1,-l/2,z1),at(x1,l/2,z1),at(x0,l/2,z1)],'c5d0d4')
        b.face([at(x0,l/2,z0),at(x1,l/2,z0),at(x1,-l/2,z0),at(x0,-l/2,z0)],'6d7d88')
    box(-.5*w,-.2*w,0,h,glass)
    box(.2*w,.5*w,0,h,glass)
    box(-.2*w,.2*w,.79*h,h,glass)
    # Steel frames at the slab edges, and the light trusses that hold the glass of the hall.
    for y in (-.505*l,.505*l):
        for x in (-.5*w,-.2*w,.2*w,.5*w):
            b.tube(at(x,y,0),at(x,y,1.01*h),.008*h,'eef1f1',n=4)
        for z in (.79,1.005):
            b.tube(at(-.5*w,y,z*h),at(.5*w,y,z*h),.009*h,'eef1f1',n=4)
        for z in (.2,.4,.6):
            b.tube(at(-.2*w,y,z*h),at(.2*w,y,z*h),.0045*h,'dfe7ea',n=3)
        b.tube(at(0,y,0),at(0,y,.79*h),.0045*h,'dfe7ea',n=3)
    b.block(0,0,1.03*h,.3*w,.4*l,.05*h,'aab4b6')
    return b


def ellipses(h):
    """GAP 15: two glass ellipses of different height that grow into each other."""
    b = city_parts()
    glass = bd.facade('7f98a8',.045*h,.042*h,pane=(.9,.7),frame='c5d2d8',glass=('3b586b','9dbfce'),
                      lit=.4,haze=None)
    for x,y,p,q,top in ((-.05,.03,.2,.115,1.),(.09,-.05,.17,.12,.86)):
        ring = [((x+p*cos(k*tau/22))*h,(y+q*sin(k*tau/22))*h) for k in range(22)]
        for a,c in zip(ring,ring[1:]+ring[:1]):
            b.face([(*a,0),(*c,0),(*c,top*h),(*a,top*h)],glass)
        rings(b,[[(*v,z*h) for v in ring] for z in (top,top+.012)],'c9d3d6')
    return b


def tonhalle(h):
    """The planetarium of 1926, now the concert hall: a brick drum under a copper dome."""
    b = city_parts()
    lathe(b,0,0,[(0,.64*h),(.45*h,.62*h)],'a86a4c',20)
    lathe(b,0,0,[(.45*h,.66*h),(.49*h,.66*h)],'d9c3a4',20)
    lathe(b,0,0,[((.49+.5*sin(k*pi/12))*h,.61*h*cos(k*pi/12)) for k in range(6)]+[(h,.02*h)],'86a897',20)
    for k in range(14):
        bd._pane(b,0,0,k*tau/14,.635*h,0,.08*h,.1*h,.27*h,'honey')
    b.block(0,-.2*h,.14*h,1.75*h,1.5*h,.28*h,'b47a5a')
    return b


def arena(w):
    """A box of bright tubes with a roof that slides on two tall trusses."""
    b = city_parts()
    l,h = .84*w,.2*w
    frieze(b,0,0,[(0,w,l),(.8*h,1.02*w,1.02*l)],'dfe3e4')
    frieze(b,0,0,[(.8*h,1.03*w,1.03*l),(h,1.0*w,1.0*l)],'f1efe9')
    for z in (.2,.45):
        b.block(0,-.513*l,z*h,.96*w,.01*w,.07*h,'honey')
    for y in (-.22,.22):
        b.tube((-.5*w,y*l,1.32*h),(.5*w,y*l,1.32*h),.012*w,'cdd3d6',n=4)
        for x in (-.5,.5):
            b.vertical(x*w,y*l,0,1.4*h,.014*w,'cdd3d6',n=4)
    return b


def blast_furnace(h):
    """A furnace in its lift frame with the skip bridge and a row of stoves."""
    b = city_parts()
    lathe(b,0,0,[(0,.17*h),(.3*h,.19*h),(.62*h,.11*h),(.8*h,.06*h)],'6b4d45',10)
    for x in (-.17,.17):
        for y in (-.14,.14):
            b.vertical(x*h,y*h,0,.86*h,.014*h,'7b6a66',n=4)
    for z in (.25,.45,.66,.86):
        b.block(0,0,z*h,.42*h,.34*h,.016*h,'7b6a66')
    b.tube((.02*h,0,.9*h),(-.72*h,0,.04*h),.035*h,'8a6d60',n=4)
    for k in range(3):
        lathe(b,(.34+.17*k)*h,.05*h,[(0,.07*h),(.52*h,.07*h),(.57*h,.045*h),(.59*h,.01*h)],'a98f7f',10)
    b.tube((0,0,.84*h),(.34*h,0,.5*h),.03*h,'8a6d60',n=5)
    return b


def flock(n,seed):
    """Sheep on the river meadow, with their shepherd."""
    rng,b = Random(seed),city_parts()
    for _ in range(n):
        a,r = rng.uniform(0,tau),rng.random()**.6
        x,y,t = 3.1*r*cos(a),1.25*r*sin(a),rng.uniform(0,pi)
        k = rng.uniform(.95,1.25)
        for dx,z,q,tone in ((0,.13,.15,'f3ecdd'),(.12,.17,.07,'5a4a42')):
            b.vertical(x+dx*k*cos(t),y+dx*k*sin(t),(z-.5*q)*k,(z+.5*q)*k,.55*q*k,tone,n=6)
    b.vertical(-3.6,-.3,0,.44,.055,'3f4a55',.04,n=6)
    b.vertical(-3.6,-.3,.44,.55,.05,'d7a27c',n=6)
    return b


def meadow():
    """The tongue of land in the bend: a sandy shore, the dike and the grass of the flood plain."""
    points,faces,slots = [],[],[]
    draw = Random(61)
    rows,cols = 44,34
    for j in range(rows+1):
        d = 34.5+(66.-34.5)*j/rows
        a = meadow_bank(d)
        b = -max(lens.reach(d)+5.,.2-a)
        for i in range(cols+1):
            x = a+(b-a)*(i/cols)**1.7
            off = min(1.,bd._apart(left_shore,x,d)[0]/2.3)
            off = off*off*(3.-2.*off)
            points.append(xyz(x,d,level(d)-.12+(oberkassel.ground(x,d)-.035-level(d)+.12)*off))
            if i and j:
                k = (cols+1)*j+i
                faces.append((k-1,k,k-cols-1,k-cols-2))
                slots.append(2 if off<.35 else int(draw.random()<.32))
    mats = [bd._matter('8da558',air,.1,shade=.74,grain=.7),bd._matter('a3b066',air,.1,shade=.74,grain=.9),
            bd._matter('d6c39d',air,.1,shade=.86)]
    mesh('Shore',points,faces,mats,True,slots)
    def far(i,j):
        d = 60.+46.*j/26.
        a = meadow_bank(d)
        x = a+(-lens.reach(d)-4.-a)*i/16.
        return xyz(x,d,oberkassel.ground(x,d)-.12*oberkassel.size(d))
    grid_mesh('Valley • Lörick',16,26,far,bd._matter('94a35f',air,.1,shade=.74,grain=.7)).visible_shadow = False


def right_bank():
    """The Altstadt on its quay, the Hofgarten with the Dreischeibenhaus and the towers of the centre."""
    centre.quay(right_shore)
    embankment('Rheinufer • Kaimauer',[p for p in right_shore if p[1]<=66.])
    embankment('Valley • Rheinufer • Golzheim',[p for p in right_shore if p[1]>=66.])
    paving = bd._matter('a99c90',air,.1,shade=.82,grain=.8,pools=.5)
    def ground(i,j):
        d = 9.+56.*j/38.
        a = city_bank(d) if d>19.5 else -22.
        x = a+(lens.reach(d)+4.-a)*(i/46.)**1.2
        return xyz(x,d,centre.ground(x,d)-.035)
    grid_mesh('Northern shore',46,38,ground,paving)
    def far(i,j):
        d = 60.+46.*j/26.
        a = city_bank(d)
        x = a+(lens.reach(d)+3.-a)*i/22.
        return xyz(x,d,centre.ground(x,d)-.12*centre.size(d))
    grid_mesh('Valley • Innenstadt • Boden',22,26,far,paving).visible_shadow = False
    put = centre.put
    x,d = spot(-6.2,62.)
    put(lambertus(4.3),x,d,1.05,name='St. Lambertus',flood=.32,haze=.09)
    x,d = spot(-5.5,59.9)
    put(schlossturm(2.05),x,d,name='Schlossturm',flood=.4,haze=.08)
    put(stadttor(7.),*spot(2.75,27.),.36,name='Stadttor',haze=.06)
    put(dreischeibenhaus(5.1),*spot(-.95,60.),-.52,name='Dreischeibenhaus',haze=.1)
    put(bd.church(4.3,wall='c08a5c',trim='d9bd94',roof='slate',cap='5b7f74',head='spire',storeys=4,slim=.8),
        *spot(1.2,52.),-.52,name='Johanneskirche',haze=.1,flood=.35)
    # The square in front of the church stays open.
    x,d = spot(1.15,48.4)
    centre.reserve(x,d,5.4,5.2,-.1)
    for u,v,r in ((-2.3,-1.9,.34),(-1.1,-2.3,.38),(.4,-2.2,.33),(1.7,-2.,.37),(2.4,-.7,.3),(-2.5,-.3,.31)):
        centre.tree(x+u,d+v,r)
    put(ellipses(5.3),*spot(8.1,44.),.5,name='GAP 15',haze=.08)
    for k in range(11):
        centre.tree(2.4+.62*k,31.5+1.9*(k%3),.42+.06*(k%2))
    # Four towers of different height around one core.
    for k,(u,d,h,w) in enumerate(((10.75,50.,6.7,1.25),(11.3,49.2,5.6,1.15),(10.2,49.4,5.1,1.1),(10.85,48.4,4.2,1.1))):
        put(bd.skyscraper(h,w,style='ribbon',tone='b8a99a',pitch=.2,storey=.21,podium=False),*spot(u,d),.3,
            name='LVA • Turm %d'%(k+1),clear=0.,haze=.1)
    # The tower stands at the northern end, the choir looks south.
    put(bd.church(5.,wall='a89a88',trim='a9604b',roof='slate',cap='55606c',head='pyramid',crossing='turret',storeys=3),
        *spot(15.6,37.),-2.09,name='St. Peter',haze=.07,flood=.35)
    put(bd.tower(3.4,.72,wall='a5644a',head='tent',cap='55606c',share=.94,storeys=6),*spot(13.1,60.),.3,
        name='Hauptbahnhof • Uhrturm',haze=.12,flood=.25)
    put(tonhalle(1.35),*spot(-8.45,67.5),.5,name='Tonhalle',flood=.35)
    for name,u,d,h,w,style in (('Victoria-Haus',-10.9,83.,3.1,1.05,'round'),('ARAG-Tower',-9.4,92.,3.5,.95,'glass'),
                               ('Sky-Office',-12.4,86.,2.3,.95,'glass'),('LZB',5.,57.,3.9,1.1,'fins'),
                               ('Stadtsparkasse',7.35,55.,3.4,1.15,'ribbon'),('IIIB',18.6,58.,3.,1.2,'glass')):
        put(bd.skyscraper(h,w,style=style,pitch=.17,storey=.17,podium=False),*spot(u,d),.4,name=name)
    # The arena and the halls of the fair stand on the right bank, downstream.
    put(arena(4.1),*spot(-15.7,96.),.35,name='Arena',haze=.3)
    for u,d,w in ((-13.6,95.,2.2),(-12.6,91.,2.6),(-14.1,88.5,2.)):
        b = city_parts()
        frieze(b,0,0,[(0,w,1.1),(.36,w,1.1)],'e3dfd6')
        frieze(b,0,0,[(.36,1.03*w,1.15),(.47,.9*w,.8)],'f0eee8')
        put(b,*spot(u,d),.35,name='Messe',haze=.3)
    # Planes in two rows along the promenade of the Altstadt.
    for k,d in enumerate(np.arange(55.8,69.5,.92)):
        centre.tree(city_bank(d)+(.95 if k%2 else 1.75),d,.3+.03*(k%3))
    garden = spot(-.9,57.)
    draw = Random(1385)
    def district(x,d):
        if ((x-garden[0])/7.4)**2+((d-garden[1])/5.6)**2<1.:
            return 'park'
        if 51.<d<72. and x<city_bank(d)+11.:
            return 'old'
        if d<44.:
            return draw.choice(('quarter','quarter','quarter','square'))
        return draw.choices(('quarter','villas','estate','copse','park'),
                            (max(1.,11.-.1*d),max(.1,.045*d-1.6),1.,max(.1,.07*d-4.2),.8))[0]
    centre.fill(district,walls=('efe5d3','e3cfae','cfa27a','f2ebde','b8644b','d6d0c6','c4b6a2','e9d6b9'),
                roofs=('5a606c','8c4a38','a2563f','6e6a6c','474d58','7d4436'),roof=('hip','flat','mansard','hip'),
                old=('gable','gable','gabled'),floors=(4,5,5),slabs=(6,8,10),leafy=.8,lamps=0,lit=.34,
                trees=('3c5a38','55743f','2f4c33','6d8745'),
                where=lambda x,d: x>city_bank(d)-.6 and not (d<37. and -9.<x<12.))
    centre.stats()


def rheinkirmes():
    """The Ferris wheel above a row of striped tents on the Oberkassel meadows."""
    x0,d0 = -19.17,51.138
    height = oberkassel.ground(x0,d0)-.058
    b = city_parts()
    r,h,n = 2.247,2.818,20
    ivory,red = 'fff1cd','d44737'
    def spoke(i,y,k=1.):
        a = tau*i/n
        return k*r*sin(a),y,h+k*r*cos(a)
    b.block(0.,0.,.066,3.7,1.26,.249,iron)
    b.block(0.,0.,.217,3.8,1.28,.092,ivory)
    for s in (-1,1):
        for end in (-1,1):
            b.tube((end*1.37,.492*s,.202),(0.,.302*s,h),.094,ivory,.061,n=6)
        for i in range(n):
            a,c = spoke(i,.152*s),spoke(i+1,.152*s)
            b.tube((0.,s*.248,h),a,.014,ivory,n=4)
            b.tube(a,c,.027,red,n=5)
            if s<0:
                b.tube(spoke(i,-.179,.89),spoke(i+1,-.179,.89),.021,
                       'Neon' if i%5<3 else lampglass,n=4)
                b.tube(a,spoke(i+1,-.171,.89),.012,ivory,n=3)
    b.tube((0.,-.42,h),(0.,.396,h),.213,red,n=10)
    b.tube((0.,-.473,h),(0.,-.413,h),.146,lampglass,n=10)
    for i in range(n):
        u,_,z = spoke(i,0.)
        b.tube((u,-.192,z),(u,.192,z),.034,alloy,n=4)
        b.block(u,0.,z-.244,.278,.239,.143,(red,'e4ac37','197c8f',red)[i%4])
        b.block(u,0.,z-.122,.244,.214,.134,warm if i%3 else cloud)
        b.block(u,0.,z-.038,.319,.267,.047,ivory)
        b.tube((u,-.183,z),(u,-.207,z),.05,lampglass,n=5)
    b.draw('Rheinkirmes • Riesenrad',x0,d0,height,-.187)
    for j in range(7):
        # Keep the booths on flat meadow, uphill of the sandy slope. Follow
        # the approach to the bridge rather than the curve of the shoreline.
        x = -27.21+j*1.047
        d = 51.98+(x+15.65)*.388
        ground = oberkassel.ground(x,d)
        p = city_parts()
        colour = (red,'e69828','347787')[j%3]
        p.block(0.,0.,.091,.831,.836,.534,colour)
        p.block(0.,0.,.366,.847,.871,.118,lampglass)
        for t in range(8):
            def eave(i):
                return .611*cos(i*tau/8),.611*sin(i*tau/8),.432
            p.face([eave(t),eave(t+1),(0.,0.,.872)],ivory if t%2 else colour)
        p.draw('Rheinkirmes • Festzelte',x,d,ground-.104,.15*j)


def left_bank():
    """Oberkassel behind its flood meadows, with sheep, poplars and St. Antonius."""
    oberkassel.quay(left_shore)
    meadow()
    rheinkirmes()
    x,d = -24.4,55.6
    bd.put(flock(38,3),'Schafherde',x,d,oberkassel.ground(x,d)-.03,.12,haze=.07)
    oberkassel.put(bd.church(3.1,2,wall='c9b79c',trim='e3d5bd',roof='8c4a38',cap='6d7780',head='pyramid',crossing='tower',
                             storeys=3),*spot(-17.6,62.),-1.35,name='St. Antonius',haze=.13,flood=.35)
    # Trees hide where the ramp of the Kniebrücke comes down.
    for x,d,h in ((-35.8,41.7,.5),(-36.7,42.6,.45),(-34.9,42.3,.38),(-33.6,44.4,.38),(-34.4,43.9,.3),
                  (-31.,43.6,.33),(-27.5,44.6,.36),(-19.3,49.6,.34),(-20.1,50.3,.3),(-21.6,53.,.28),
                  (-23.,55.2,.33),(-23.8,56.,.27),(-25.6,59.,.3)):
        oberkassel.tree(x,d,h)
    draw = Random(1898)
    def district(x,d):
        if d<64.:
            return draw.choice(('quarter','quarter','quarter','park'))
        return draw.choices(('quarter','villas','copse','field'),
                            (max(.2,7.5-.09*d),2.4,.05*d-2.6,max(0.,.12*d-8.)))[0]
    oberkassel.fill(district,walls=('f3ead9','ead9bd','d9c3a5','f0e2d0','c9cfc9','e2b99b','f5f0e6'),
                    roofs=('8c4a38','5a606c','a2563f','6b4a42','4c525d'),roof=('mansard','mansard','hip'),floors=(4,4,5),
                    leafy=1.,lamps=0,lit=.36,trees=('3c5a38','55743f','2f4c33','6d8745'),
                    where=lambda x,d: x<min(meadow_bank(d)-1.,-25.5-.55*(d-46.) if d<64. else meadow_bank(d)-8.+.05*d))
    oberkassel.stats()


def bridges():
    """The family of cable-stayed bridges, all with level decks and harps of parallel cables."""
    turn = .37
    x,d = -15.65,50.
    bd.put(harp(5.4,(0.,),(-21.,16.6),(9.6,12.),1.25,4,deck=.17,piers=(-18.8,-15.8,-12.8,-9.8,-6.6,-3.4)),'Rheinkniebrücke',
           x,d,level(d),turn,haze=.06)
    x,d = -24.6,63.6
    bd.put(harp(3.3,(0.,),(-5.5,9.),(4.6,5.2),1.05,4,deck=.17,piers=(-4.6,-2.4,6.3),paired=False),'Oberkasseler Brücke',
           x,d,level(d),.44,haze=.2,paint=True)
    x,d = -30.2,79.
    bd.put(harp(1.75,(-2.5,2.5),(-5.6,5.4),(2.2,2.2),.62,3,deck=.36,piers=(-4.4,4.4)),'Theodor-Heuss-Brücke',
           x,d,level(d),.3,haze=.3,paint=True)
    # Near the airport the pylons had to stay low: triangles that stand on one corner.
    b = city_parts()
    b.block(0,0,.42,7.4,.42,.09,'d3d8d9')
    for x in (-1.5,1.5):
        for s in (-1,1):
            b.tube((x,0,.4),(x+.42*s,0,1.),.05,'e6eaea',n=4)
            for k in (1,2,3):
                b.tube((x+.42*s,0,1.),(x+s*(.5+.38*k),0,.45),.014,'ece8e0',n=3)
        b.tube((x-.42,0,1.),(x+.42,0,1.),.04,'e6eaea',n=4)
        b.block(x,0,.2,.12,.4,.4,'b3a99d')
    x,d = -41.6,99.
    bd.put(b,'Flughafenbrücke',x,d,level(d),.2,haze=.38,paint=True)


def shipping():
    for cargo,u,d,l,turn in (('box',-8.1,44.,5.3,.42),('coal',-14.6,38.2,5.6,.3),('sand',-9.6,57.,3.9,2.45),
                             ('coal',-12.9,71.5,2.7,2.35)):
        x = u/lens.scale(d,level(d))
        bd.put(barge(l,cargo),'Rheinschiff • '+cargo,x,d,level(d),turn,haze=.05+.0022*(d-30.),paint=d>62.)
    x,d = -6.15/lens.scale(56.6,level(56.6)),56.6
    bd.put(bd.ship(2.5,'cruise',hull='f4f1ea'),'Weiße Flotte',x,d,level(d),-.65,haze=.09)


def horizon():
    """The Lower Rhine with its steelworks on the left, the wooded edge of the Bergisches Land on the right."""
    bd.hills('Niederrhein',[(-25,.2),(-21.4,.15),(-19.6,.34),(-18.4,.36),(-17.3,.14),(-14.,.2),(-11.,.16),(-9.7,.27),
                            (-8.4,.17),(-5.,.24),(-2.,.2),(4.,.1),(25,.1)],
             116.,.4315,haze=.52,woods=('46604c','75885c'),canopy=.05,seed=4)
    bd.hills('Bergisches Land',[(-25,-.5),(-7.6,-.5),(-6.,.1),(-3.6,.55),(-1.3,1.),(.9,1.12),(3.2,1.5),(5.4,1.62),(7.9,1.38),
                                (10.6,1.74),(13.6,2.05),(16.4,1.86),(19.2,2.16),(22.,2.02),(25.,2.3)],150.,.431,haze=.68,seed=6)
    bd.hills('Grafenberger Wald',[(-25,-.6),(-6.6,-.6),(-5.3,.1),(-3.6,.42),(-1.9,.66),(-.2,1.02),(1.5,.88),(3.4,.58),(5.6,.8),
                                  (7.6,1.16),(9.4,1.04),(11.6,.62),(14.2,.86),(16.8,1.2),(19.4,.92),(22.,1.12),(25.,.9)],
             122.,.4325,haze=.36,woods=('304f38','66794a'),seed=9)
    def stack(name,u,h,steam):
        x,d = spot(u,105.)
        bd.put(bd.chimney(h,r=.09),name,x,d,level(105.)+.25,haze=.44,paint=True)
        if steam:
            bd.plume(name,x,d,level(105.)+.25+.98*h,steam,mouth=.12,wide=.2,lean=.75,haze=.36,seed=round(-10*u))
    # Hüttenheim: two furnaces, the stoves and the coke ovens under their steam.
    for u,h in ((-15.35,.95),(-14.3,.85)):
        bd.put(blast_furnace(h*2.2),'Hüttenwerk • Hochofen',*spot(u,105.),level(105.)+.25,.2,haze=.42,flood=.3,paint=True)
    for u,h,steam in ((-16.3,3.2,3.2),(-13.4,2.4,0.),(-12.8,2.7,2.4)):
        stack('Hüttenwerk • Esse %d'%round(-10*u),u,h,steam)
    bd.plume('Hüttenwerk • Kokerei',*spot(-14.9,105.),level(105.)+.6,2.5,mouth=.4,wide=.26,lean=.7,haze=.36,seed=5)
    for u,h,steam in ((-22.1,2.6,0.),(-21.4,3.,2.7),(-20.8,2.2,0.)):
        stack('Uerdingen • Schlot %d'%round(-10*u),u,h,steam)
    x,d = spot(-19.,105.5)
    bd.put(bd.cooling_tower(1.9),'Walsum • Kühlturm',x,d,level(105.)+.2,haze=.5,paint=True)
    bd.plume('Walsum • Kühlturm',x,d,level(105.)+1.95,3.3,mouth=.42,wide=.21,lean=.75,haze=.4,seed=3)


group('19  •  Rhein')
rhine()
bridges()
shipping()
group('20  •  Altstadt & Stadtmitte')
right_bank()
group('21  •  Oberkassel')
left_bank()
group('22  •  Niederrhein & Bergisches Land')
horizon()


# --- The near dock -------------------------------------------------------------------------
# Crane rails in the setts, a beach in the middle, skaters on its left and food trucks on its
# right. The things on the water lead from the lower corners to the Zollhof and leave its
# reflection free.
group('23  •  Leben am Hafen')
leute = Random(4211)
HAUT = ['a36643','c1845a','ebad87','875644','dca07a']
HAAR = ['49342a','322a23','c9a279','6b4a30','8f8a84','a8542f']
OBEN = ['b05526','fff4da','456981','9c1323','efbb68','6fa3a8','e9e4da','d2603f','3e7d68','f0d9a8','7d5a8c','e58a9a','2f3f5e']
HOSEN = ['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
BUNT = ['b8402f','d98a2f','2f6d9a','3e7d68','e9c46a','2b2d33','a83e62','efe4cc','6fa3a8']
# Legs, trunk and arms in units of the body's height, looking along u.
HALTUNG = {
    'steht':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'geht':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'zeigt':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.17,.12,.6)]),
    'sitzt':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'stuhl':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'kante':([(0,.06,.06),(.25,.07,.06),(.29,.07,-.19)],(0,.02,-.04,.39),[(-.04,.13,.37),(-.15,.16,.02)]),
    'liegt':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'rudert':([(0,.05,.05),(.32,.05,.1)],(-.02,0,-.1,.36),[(-.08,.12,.34),(.2,.1,.24)]),
    'rollt':([(0,.05,.45),(.07,.06,.22),(-.02,.07,.03)],(0,.43,.07,.76),[(.05,.12,.74),(.02,.32,.62)]),
    'radelt':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}
surface('Schiffsdeck','c79c68',.8,texture=('9c7547',(3.1,.9,1.),.01))
surface('Gischt','b3c4c8',.31,.04)
weiss,honig,teak = 'f4efe2','honey','Schiffsdeck'
bug_licht = [day,cloud,honig,honig,'Studio']


class Teil(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,d=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into,self.o,self.k = into,(x,d,z),k
        self.c,self.s = cos(a)*k,sin(a)*k

    def at(self,u,v,w=0.):
        x,d,z = self.o
        p = x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Teil) else p

    def add(self,vs,fs,m):
        x,d,z = self.o
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def kante(x,s=0.):
    """A place s metres behind the edge of the quay."""
    return x,float(np.interp(x,*zip(*bank_edge)))-s


def lauf(x):
    return atan2(kante(x+.3)[1]-kante(x-.3)[1],.6)


def gleis(x,s=0.):
    """A place s metres in front of the middle of the crane rails, which run straight on."""
    return x,-83.8+.0665*x+s


def mensch(f,u,v,w=0.,a=0.,haltung='steht',h=.43,oben=None,hose=None):
    g = Teil(f,u,v,w,a,h*leute.uniform(.93,1.07))
    bein,(x0,z0,x1,z1),(p,q) = HALTUNG[haltung]
    oben,hose,haut = oben or leute.choice(OBEN),hose or leute.choice(HOSEN),leute.choice(HAUT)
    for s in (-1,1):
        k = s if haltung=='geht' else 1
        for i,j in zip(bein,bein[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,hose,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if haltung=='geht' else 1),q[1]*s,q[2]),.03,haut,n=3)
    t = Vector((x1-x0,0,z1-z0)).normalized()
    e = Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,oben,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,haut,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,leute.choice(HAAR),.05,n=5)


def kind(f,u,v,w=0.,a=0.,haltung='steht'):
    mensch(f,u,v,w,a,haltung,leute.uniform(.24,.31))


def hund(f,u,v,w=0.,a=0.,m='8a5a34',k=.19):
    g = Teil(f,u,v,w,a,k)
    g.tube((-.4,0,.5),(.35,0,.56),.16,m,.18,n=6)
    for x in (-.32,.27):
        for y in (-.09,.09):
            g.tube((x,y,.48),(x+.02,y,0),.055,m,.04,n=3)
    g.tube((.34,0,.68),(.72,0,.76),.14,m,.07,n=5)
    g.tube((-.42,0,.6),(-.72,0,.86),.045,m,.02,n=3)


def schirm(f,u,v,w,r,h,m,s=None):
    f.vertical(u,v,w,w+h,.014,'e9e2d2',n=5)
    ring = [(u+r*cos(k*tau/8),v+r*sin(k*tau/8)) for k in range(9)]
    for k in range(8):
        p,q = ring[k],ring[k+1]
        c = m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.045),(*q,w+h-.3*r-.045),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def tisch(f,u,v,w,gaeste=3,tuch='f4e6cc',a=0.):
    """A round table with four chairs."""
    f.vertical(u,v,w,w+.17,.016,iron,n=5)
    f.vertical(u,v,w+.165,w+.18,.145,tuch,n=9)
    f.vertical(u+.03,v-.03,w+.18,w+.225,.017,'e8c26a',.02,n=5)
    for k in range(4):
        t = a+k*pi/2
        g = Teil(f,u+.26*cos(t),v+.26*sin(t),w,t+pi)
        g.block(-.01,0,.092,.11,.12,.013,'8a5a35')
        g.block(-.068,0,.17,.013,.12,.08,'8a5a35')
        for i in (-.05,.035):
            for j in (-.05,.05):
                g.tube((i,j,.087),(i,j,0),.008,iron,n=3)
        if k<gaeste:
            mensch(g,-.02,0,0,0,'stuhl')


def biertisch(f,u,v,w,a,gaeste=6,l=.98):
    """A folding table with two benches."""
    g = Teil(f,u,v,w,a)
    g.block(0,0,.176,l,.21,.015,'d9953f')
    for s in (-1,1):
        g.block(0,.21*s,.104,l,.08,.013,'d9953f')
        for x in (-.36,.36):
            g.block(x*l,.21*s,.049,.018,.06,.098,'3b5a49')
            g.tube((x*l,.07*s,0),(x*l,-.05*s,.17),.009,'3b5a49',n=3)
    for k in range(gaeste):
        s = 1 if k%2 else -1
        mensch(g,(k//2-(max(1,gaeste//2)-1)/2)*.28+leute.uniform(-.03,.03),.215*s,0,-s*pi/2+leute.uniform(-.25,.25),'stuhl')
    for x in (-.22,.05,.26):
        g.vertical(x,leute.uniform(-.05,.05),.183,.235,.015,leute.choice(['e8c26a','8a4a22','f4ead6']),n=5)


def bank(f,u,v,w,a,gaeste=2,l=.72):
    """A bench looking along +u."""
    g = Teil(f,u,v,w,a)
    g.block(0,0,.095,.14,l,.019,'8a5a35')
    g.block(-.08,0,.18,.018,l,.078,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.043,.13,.026,.086,iron)
    for k in range(gaeste):
        mensch(g,-.01,(k-(gaeste-1)/2)*.23+.03,0,leute.uniform(-.3,.3),'stuhl')


def rad(f,u,v,w,a,m,fahrer=True):
    g = Teil(f,u,v,w,a,.38)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if fahrer:
        mensch(f,u,v,w,a,'radelt')


def lichter(f,p,q,count,sag):
    """A string of bulbs that glow at night."""
    last = p
    for k in range(1,count+1):
        t = k/count
        now = tuple(i+(j-i)*t for i,j in zip(p,q))
        now = (*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.0065,iron,n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-.058,.012),(now[2]-.031,.031),(now[2]-.005,.012)],lampglass,5)
        last = now


def liegestuhl(f,u,v,w,a,m,wer=None):
    g = Teil(f,u,v,w,a,1.15)
    for s in (-1,1):
        g.tube((.17,.078*s,.0),(-.13,.078*s,.235),.009,'c79a63',n=3)
        g.tube((-.1,.078*s,.0),(.1,.078*s,.12),.009,'c79a63',n=3)
    prev = None
    for x,z in ((.16,.075),(.05,.052),(-.05,.085),(-.125,.232)):
        if prev:
            for way in (1,-1):                           # the cloth shows from either side
                g.face([(prev[0],-.07,prev[1]-.002*way),(x,-.07,z-.002*way),(x,.07,z-.002*way),(prev[0],.07,prev[1]-.002*way)][::way],m)
        prev = x,z
    if wer:
        mensch(g,-.02,0,.055,0,wer,.37)


def umriss(l,w,bow=.3,stern=.8,n=5):
    """Half breadths of a hull from the stern to the stem and back."""
    side = [(-.5*l,.5*w*stern),(-.36*l,.5*w)]
    side += [((.5-bow+bow*k/n)*l,.5*w*(1-(k/n)**2.1)) for k in range(n)]
    return [(x,-y) for x,y in side]+[(.5*l,0)]+[(x,y) for x,y in side[::-1]]


def rumpf(f,l,w,rows,bow=.3,stern=.8,sheer=0.):
    """Shells stacked along the height: rows of (height and size pairs, colour)."""
    shape = umriss(l,w,bow,stern)
    for profile,m in rows:
        rings(f,[[(x*k,y*k,z+sheer*max(0,x/l+.1)**2*(z>.05)) for x,y in shape] for z,k in profile],m)


def kielwasser(f,l,w,reach,power=1.):
    """Broken white water: two arms from the bow, a wash behind the stern. The bow is at +u."""
    count = [0]
    def flocke(x,y,a,long,wide):
        count[0] += 1                                    # neighbours never share a level
        c,s,z = cos(a),sin(a),.02+.03*(count[0]*.618034%1)
        f.face([(x+i*c-j*s,y+i*s+j*c,z) for i,j in
                [(-.5*long,0),(-.05*long,-.5*wide),(.5*long,0),(.05*long,.5*wide)]],'Gischt')
    for s in (-1,1):
        n = round(17*power*reach**.5)
        for k in range(n):
            t = ((k+leute.random())/n)**1.35
            x = .47*l-t*reach
            y = s*(.5*w*min(1,.25+5*t)+.34*t*reach+leute.uniform(-.05,.05)*(1+4*t))
            flocke(x,y,s*-.36+leute.uniform(-.12,.12),(.62-.34*t)*leute.uniform(.6,1.2)*w**.4,.1*(1-.62*t)*leute.uniform(.6,1.3))
    n = round(30*power*reach**.5)
    for k in range(n):
        t = ((k+leute.random())/n)**1.2
        flocke(-.5*l-t*reach,leute.gauss(0,.2*w*(1+1.1*t)),leute.uniform(-.16,.16),
               (.66-.3*t)*leute.uniform(.5,1.2)*w**.4,(.13-.07*t)*leute.uniform(.6,1.4))


# Trees and plants of the near bank: sprays of small leaves, the light ones on top.
LAUB = ['5b8138','86aa4a','a9c25d','c8d47a','dadb8a','3f6833','5e8b3f','86aa55','acc264','ccd483','d8432f','f0a03a','f8efd8','8a6fc0','e98aa6','c9b884']


def blatt(tone):
    """Leaves of the near trees let more of the low sun through."""
    m = foliage('Ufer • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value = .47
    return m


kronen,geaest,holz = Batch([blatt(h) for h in LAUB]),city_parts(),Random(2203)
BIRKE,PAPPEL,PALME,GRAS = (1,2,3,4),(5,6,7,8),(6,7,8,9),(2,3,4,15)


def zweig(p,w,h,tint,n,size=.27):
    """Leaves round the end of a branch, each with two small ones beside it."""
    for j in range(n):
        a,u = 2.4*j+holz.uniform(-.4,.4),holz.uniform(-.9,1.)
        out,side = xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end = p+out*w*sqrt(1-.8*u*u)*holz.uniform(.72,1.08)+up*h*u
        way = (out*.8+side*holz.uniform(-.7,.7)+up*holz.uniform(-.55,.45)).normalized()*size*holz.uniform(.75,1.2)
        shade = tint[1:] if u>.02 else tint[:2]
        foot,t = end-way,way.cross(up).normalized()*size*holz.uniform(.2,.28)
        mid = foot.lerp(end,.5)+up*.07*size
        kronen.face([foot,mid-t,end,mid+t],holz.choice(shade))
        for s in (-1,1):
            q = p.lerp(end,holz.uniform(.45,1.1))
            e = q+(out*.3+side*.5*s+up*holz.uniform(-.3,.3)).normalized()*size*.72
            t = (e-q).cross(up).normalized()*size*.17
            m = q.lerp(e,.55)+up*.05*size
            kronen.face([q,m-t,e,m+t],holz.choice(shade))


def schatten(x,d,z,h,wide,low,high,count,tint,size):
    """Broad leaves in the shade of the crown close the gaps between the sprays."""
    for j in range(count):
        a,t = 2.4*j,(j+.5)/count
        w = wide*h*sin(pi*(.16+.74*t))*holz.uniform(.2,1.)
        p = xyz(x+w*cos(a),d+w*sin(a),z+h*(low+(high-low)*t))
        out,side = xyz(cos(a),sin(a),0)*size,xyz(-sin(a),cos(a),holz.uniform(-.5,.5))*.72*size
        kronen.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],holz.choice(tint[:2]))


def birke(x,d,h,z=kai):
    row = TreeSpan(x,d,z,kronen,geaest)
    lean = holz.uniform(-.05,.05)*h
    geaest.tube((x,d,z-.05),(x+lean,d,z+.86*h),.018*h,'efe9da',.005*h,6)
    for k in range(4):
        geaest.vertical(x+lean*(.1+.12*k),d,z+h*(.06+.1*k),z+h*(.072+.1*k),.0187*h,'3c3a36',n=6)
    for j in range(62):
        t,a = (j+.5)/62,2.4*j+holz.uniform(-.3,.3)
        w = h*.2*sin(pi*(.16+.78*t))*(1. if j%3 else .35)
        zweig(xyz(x+lean*.8+w*cos(a),d+w*sin(a),z+h*(.27+.68*t)),h*.085,h*.07,BIRKE,10,.2)
    schatten(x+.7*lean,d,z,h,.13,.3,.9,60,BIRKE,.034*h)
    row.finish()


def pappel(x,d,h,z=kai):
    """A slender Lombardy poplar."""
    row = TreeSpan(x,d,z,kronen,geaest)
    geaest.tube((x,d,z-.05),(x,d,z+.7*h),.0135*h,'Bark',.004*h,5)
    for j in range(76):
        t,a = (j+.5)/76,2.4*j+holz.uniform(-.3,.3)
        w = h*(.022+.085*sin(pi*min(1.,.14+.88*t)))*(1. if j%3 else .3)
        zweig(xyz(x+w*cos(a),d+w*sin(a),z+h*(.05+.89*t)),h*.058*(1.15-.55*t),h*.05,PAPPEL,9,.25)
    schatten(x,d,z,h,.062,.08,.86,120,PAPPEL,.03*h)
    row.finish()


def palme(f,u,v,w,h):
    """A palm in a tub: arching fronds of narrow leaflets, the light ones on top."""
    f.vertical(u,v,w,w+.2,.12,'b5643c',.155,n=9)
    f.tube((u,v,w+.18),(u+.05*h,v,w+h),.036,'9b7a55',.028,n=6)
    x,d,z = f.at(u,v,w)
    row = TreeSpan(x,d,z,kronen)
    top = xyz(*f.at(u+.05*h,v,w+h))
    for k in range(17):
        a,rise = 2.4*k,.34-.021*k
        out,side = xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        p,tone = top,PALME[min(3,(17-k)//4)]
        for i in range(6):
            q = p+out*(.115-.006*i)+up*(rise-.075*i)*.62
            for s in (-1,1):
                tip = p.lerp(q,.7)+side*s*(.15-.013*abs(i-2))-up*.05+out*.05
                kronen.face([p,p.lerp(tip,.5)-out*.022+up*.008,tip,p.lerp(tip,.5)+out*.03],tone)
                kronen.face([p.lerp(q,.5),p.lerp(tip,.55)+out*.045,tip+out*.055,p.lerp(tip,.55)+out*.09],PALME[1+(k+i)%3])
            p = q
    row.finish()


def kasten(f,u,v,w,l,b,h,m,bluete=None,a=0.,hoch=.34):
    """A trough of grasses, or of flowers if bluete names their tints."""
    g = Teil(f,u,v,w,a)
    g.block(0,0,.5*h,l,b,h,m)
    g.block(0,0,h+.004,l-.05,b-.05,.012,'5a4636')
    x,d,z = g.at(0,0,h)
    row = TreeSpan(x,d,z,kronen)
    for i in range(round(62*l*b)+5):
        x,d,z = g.at(holz.uniform(-.46,.46)*l,holz.uniform(-.4,.4)*b,h)
        halm(xyz(x,d,z),hoch*holz.uniform(.6,1.15),holz.choice(bluete) if bluete else None)
    row.finish()


def halm(p,h,bluete=None):
    """Three blades, and two heads turned to the viewer if bluete names a tint."""
    for k in range(3 if bluete is not None else 5):
        a = holz.uniform(0,pi)
        s = xyz(cos(a),sin(a),0)
        tip = p+up*h*holz.uniform(.7,1.)+s*h*holz.uniform(-.5,.5)
        kronen.face([p-s*.016,p.lerp(tip,.55)+s*.03+up*.03*h,tip,p.lerp(tip,.55)-s*.03],holz.choice(GRAS if bluete is None else (1,2,6,7)))
    if bluete is not None:
        for k in range(2):
            q = p+up*h*holz.uniform(.8,1.12)+xyz(holz.uniform(-.06,.06),holz.uniform(-.05,.05),0)
            s,t = xyz(holz.uniform(.032,.05),0,0),xyz(0,.022,holz.uniform(.034,.05))
            kronen.face([q-s,q-t,q+s,q+t],bluete)


group('24  •  Im Hafenbecken')
def frachter(f,l=14.6,w=1.66):
    """A Rhine barge with gravel in its open hold. The bow is at +u."""
    rumpf(f,l,w,[([(-.14,.97),(.05,.99)],'7a2d26'),([(.045,.992),(.27,1.),(.37,1.004)],'25404f'),
                 ([(.36,1.008),(.41,1.01)],weiss),([(.405,.985),(.418,.975)],'8b5a47')],.1,.9,.36)
    f.block(.035*l,0,.5,.73*l,.84*w,.21,'d6cbb4')
    f.block(.035*l,0,.608,.715*l,.77*w,.008,'4a4540')
    for i in range(6):
        lathe(f,(-.262+.119*i)*l,0,[(.6,.0595*l),(.78,.034*l),(.93+.03*(i%2),.006*l)],['cdb48c','c2a67c'][i%2],11,.3*i,stretch=.73)
    f.block(-.425*l,0,.6,1.5,.86*w,.4,weiss)             # deck house and wheelhouse
    f.block(-.425*l,0,.81,1.62,.92*w,.03,'25404f')
    for s in (-1,1):
        for k in range(4):
            f.block(-.425*l-.54+.36*k,.4335*w*s,.62,.17,.02,.14,honig if k!=1 else day)
    f.block(-.405*l,0,.93,.72,.66*w,.22,weiss)
    f.block(-.405*l,0,1.11,.74,.68*w,.15,day)
    f.block(-.405*l,0,1.205,.9,.78*w,.05,weiss)
    f.vertical(-.405*l,0,1.22,1.72,.018,weiss,n=5)
    f.block(-.405*l,0,1.56,.03,.42,.04,'2b2d33')
    f.block(-.46*l,-.24,.885,.44,.21,.1,'c8302a')        # the skipper's car
    f.block(-.462*l,-.24,.965,.25,.19,.07,'2d3a48')
    f.vertical(-.492*l,0,.4,1.05,.014,weiss,n=4)
    f.vertical(.44*l,0,.4,1.12,.016,weiss,n=5)
    for x,z in ((.44*l,1.12),(-.405*l,1.72),(-.492*l,1.05)):
        f.vertical(x,0,z,z+.07,.034,lampglass,n=6)
    f.block(.425*l,0,.52,.24,.44,.14,'25404f')
    mensch(f,.4*l,-.58,.43,.1,oben='d9612e')
    mensch(f,-.355*l,-.62,.43,.2,oben='24466c')


def ausflugsschiff(f,l=9.8,w=1.8):
    """A white excursion ship: two decks of windows below an open one full of people. The bow is at +u."""
    blau = '2a5d8f'
    rumpf(f,l,w,[([(-.15,.96),(.06,.985)],blau),([(.05,.99),(.36,1.01),(.5,1.02)],weiss),
                 ([(.46,1.026),(.51,1.026)],blau),([(.495,.985),(.512,.975)],teak)],.28,.86,.3)
    def haus(x0,x1,y,z0,z1,m,rake=0.):
        rings(f,[[(x0,-y,z),(x1-.4-r,-y,z),(x1-r,-.5*y,z),(x1-r,.5*y,z),(x1-.4-r,y,z),(x0,y,z)]
                 for z,r in ((z0,0),(z1,rake))],m)
    haus(-.45*l,.3*l,.45*w,.5,1.,weiss,.12)
    haus(-.47*l,.31*l,.485*w,.995,1.045,'dfe3e2')
    haus(-.3*l,.2*l,.43*w,1.04,1.5,weiss,.12)
    haus(-.46*l,.215*l,.475*w,1.495,1.54,'dfe3e2')
    haus(-.452*l,.2*l,.455*w,1.535,1.552,teak)
    for s in (-1,1):
        for k in range(14):
            f.block(-.43*l+.24+.48*k,s*(.45*w+.004),.77,.37,.022,.27,leute.choice(bug_licht))
        for k in range(9):
            f.block(-.28*l+.24+.47*k,s*(.43*w+.004),1.29,.36,.022,.26,leute.choice(bug_licht))
        for z in (1.64,1.75):
            f.block(-.13*l,s*.455*w,z,.64*l,.014,.014,weiss)
        for k in range(15):
            f.block(-.448*l+.0455*k*l,s*.455*w,1.65,.016,.016,.2,weiss)
        f.block(-.38*l,s*.44*w,1.17,.15*l,.02,.23,weiss)     # bulwark of the open stern below
        for x in (-.45,-.385,-.32):
            f.vertical(x*l,s*.43*w,1.04,1.5,.018,weiss,n=5)
    for y in (-.28,0,.28):
        f.block(.3*l-.058,y*w,.77,.03,.22*w,.25,leute.choice(bug_licht))
    f.block(.125*l,0,1.68,.92,.6*w,.26,weiss)            # wheelhouse
    f.block(.125*l,0,1.88,.95,.62*w,.17,day)
    f.block(.125*l,0,1.985,1.12,.72*w,.05,blau)
    f.vertical(.1*l,0,2.,2.62,.018,weiss,.01,n=5)
    f.block(.1*l,0,2.3,.05,.46,.03,weiss)
    f.block(.1*l,0,2.64,.055,.055,.055,lampglass)
    for k in range(4):                                   # canopy over the stern half of the open deck
        f.block(-.415*l+.62*k,0,2.1+.004*k,.6,.86*w,.03,'f7efdc' if k%2 else blau)
        for s in (-1,1):
            f.vertical(-.415*l+.62*k,s*.4*w,1.55,2.09,.014,weiss,n=4)
    for k in range(8):                                   # rows of seats, most of them taken
        x = -.43*l+.62*k
        for y in (-.3,-.13,.13,.3):
            f.block(x-.06,y*w,1.66,.13,.24,.02,'8a5a35')
            if leute.random()<.72:
                mensch(f,x-.05,y*w,1.58,leute.uniform(-.4,.4),'stuhl',.4)
    for x,y,z,t in ((.02,-.36,1.555,-1.5),(.055,-.37,1.555,-1.3),(-.02,.38,1.555,1.4),(-.4,-.34,1.05,-1.5),(-.35,.33,1.05,1.6),
                    (.245,-.2,1.05,-.5),(.235,.16,1.05,.4),(.355,-.17,.57,-.7),(.385,.06,.585,.2)):
        mensch(f,x*l,y*w,z,t,h=.4)
    for (x0,z0),(x1,z1) in (((.1*l,2.6),(.485*l,.75)),((.1*l,2.6),(-.47*l,1.9))):   # bunting
        for k in range(15):
            x,z = x0+(x1-x0)*(k+.5)/15,z0+(z1-z0)*(k+.5)/15-.12*sin(pi*(k+.5)/15)
            for way in (1,-1):
                f.face([(x-.06,.002*way,z),(x+.06,.002*way,z),(x,.002*way,z-.12)][::way],['c8302a','e9b44c','3e7d68',weiss][k%4])
    f.vertical(-.485*l,0,.5,1.4,.016,weiss,n=4)


def kahn(f,l=12.6,w=1.96):
    """An old cargo barge with a café on its hatches. The bow is at +u, the quay on the side of +v."""
    rumpf(f,l,w,[([(-.15,.955),(.09,.985)],'8a3426'),([(.08,.99),(.46,1.01),(.56,1.02)],'1f2b33'),
                 ([(.55,1.03),(.62,1.03)],'efe6d2'),([(.6,.985),(.624,.975)],teak)],.2,.84,.42)
    f.block(.045*l,0,.665,.62*l,.76*w,.09,teak)
    for k in range(20):
        f.block((-.255+.0305*k)*l,0,.7125,.018,.74*w,.006,'8f6a45')
    x = -.375*l                                          # skipper's house with the galley, wheelhouse on top
    f.block(x,0,.92,1.75,.7*w,.6,'f1e7d0')
    f.block(x,0,1.235,1.9,.78*w,.04,'2f6f73')
    for s in (-1,1):
        for k in range(4):
            f.block(x-.6+.4*k,s*(.35*w+.004),.98,.22,.02,.22,honig)
    f.block(x+.88,0,.96,.02,.52,.34,honig)
    f.block(x-.2,0,1.36,.98,.58*w,.22,'2f6f73')
    f.block(x-.2,0,1.56,1.,.59*w,.2,day)
    f.block(x-.2,0,1.685,1.18,.7*w,.05,'f1e7d0')
    f.vertical(x-.55,.3,1.7,2.02,.045,'2b2d33',n=7)
    archivolt(f,x+.34,.35*w+.02,1.36,.075,.075,.035,.03,'c8402f',9,0,tau)
    for s in (-1,1):                                     # troughs along both sides
        for k in range(8):
            u = (-.225+.0745*k)*l
            if s<0 or k!=3:                              # the gangway comes in here
                kasten(f,u,s*.435*w,.622,.8,.15,.2,['b5643c','3f6f73'][k%2],[10,11,12,14] if k%2 else [12,13,14,11],hoch=.26)
    tische = [(-.2,.21),(-.1,-.2),(-.02,.2),(.07,-.21),(.16,.2),(.25,-.18),(.31,.16)]
    for k,(x,y) in enumerate(tische):
        tisch(f,x*l,y*w,.712,(4,3,3,4,2,4,3)[k],a=.3*k)
        if k%2==0 or k==5:
            schirm(f,x*l,y*w,.712,.66,.92,*(('f7efdc','e07a4a') if k%4 else ('f7efdc',None)))
    for x,y,h in ((-.255,-.24,1.2),(.345,-.05,1.35),(.02,-.36,1.05)):
        palme(f,x*l,y*w,.7,h)
    for x,y,t in ((-.17,-.12,2.),(.12,-.02,.4),(.2,.0,3.)):
        mensch(f,x*l,y*w,.712,t,'zeigt',oben='fff8ea' if x<0 else None)
    f.vertical(.41*l,0,.65,3.2,.035,'8a5a35',.02,n=6)    # mast with bulbs to the house and the bow
    f.vertical(.41*l,0,3.18,3.26,.05,lampglass,n=6)
    lichter(f,(.41*l,0,3.1),(-.3*l,0,1.95),26,.16)
    lichter(f,(.41*l,0,3.1),(.5*l,0,.9),7,.03)
    f.vertical(-.3*l,0,1.24,1.98,.02,'8a5a35',n=5)
    f.block(.45*l,0,.78,.3,.16,.2,'2b2d33')
    for k in range(7):                                   # tyres for fenders
        f.tube(((-.36+.115*k)*l,.515*w,.3),((-.36+.115*k)*l,.56*w,.3),.12,'1f2024',n=9)


def dalben(f,x,d,h=1.5):
    """Three piles that lean together, with a white cap."""
    for k in range(3):
        a = k*tau/3+.5
        f.tube((x+.2*cos(a),d+.2*sin(a),-.4),(x+.07*cos(a),d+.07*sin(a),h),.09,'6b4a33',.08,n=7)
    f.vertical(x,d,h-.02,h+.05,.17,weiss,.12,n=9)
    f.vertical(x,d,.72*h,.78*h,.19,iron,n=9)


def steg(f,p,q,w=.66,z=.27):
    """A floating walk of planks between two places, held by piles with white caps."""
    l = hypot(q[0]-p[0],q[1]-p[1])
    g = Teil(f,*p,0,atan2(q[1]-p[1],q[0]-p[0]))
    g.block(l/2,0,z-.15,l,.8*w,.24,'58636a')
    g.block(l/2,0,z-.015,l+.02,w,.03,teak)
    n = round(l/.45)
    for k in range(n):
        g.block((k+.5)*l/n,0,z+.003,.028,w-.12,.006,'8f6a45')
    for s in (-1,1):
        g.block(l/2,s*(w/2-.02),z+.012,l+.04,.055,.05,concrete)
    n = max(1,round(l/3.6))
    for k in range(n+1):
        x,s = .25+(l-.5)*k/n,1 if k%2 else -1
        g.vertical(x,s*(w/2+.08),-.4,1.02,.07,'4a4f52',n=7)
        g.vertical(x,s*(w/2+.08),1.01,1.12,.085,weiss,.01,n=7)
        g.vertical(x+.4,-.2*s,z,z+.24,.035,'5b6a72',n=6)
        g.vertical(x+.4,-.2*s,z+.235,z+.3,.038,lampglass,n=6)
    return g


def laufsteg(f,p,q,w=.5,gaeste=2):
    """A gangway between two places given with their heights."""
    l = hypot(q[0]-p[0],q[1]-p[1])
    g = Teil(f,p[0],p[1],0,atan2(q[1]-p[1],q[0]-p[0]))
    y,a,b = w/2,p[2],q[2]
    g.add([(0,-y,a),(0,y,a),(l,y,b),(l,-y,b),(0,-y,a-.05),(0,y,a-.05),(l,y,b-.05),(l,-y,b-.05)],
          [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2),(0,1,5,4)],teak)
    for s in (-1,1):
        g.tube((0,s*y,a+.24),(l,s*y,b+.24),.014,weiss,n=4)
        for k in range(6):
            t = k/5
            g.tube((l*t,s*y,a+(b-a)*t),(l*t,s*y,a+(b-a)*t+.24),.012,weiss,n=3)
    for k in range(gaeste):
        t = (k+.7)/(gaeste+.4)
        mensch(g,l*t,.05*(-1)**k,a+(b-a)*t,0 if k%2 else pi,'geht')


def ruderboot(f,l,w,m,crew,oben,cox=False):
    """A racing shell. The crew look aft, each with two sculls."""
    rumpf(f,l,w,[([(-.02,.86),(.045,1.),(.07,.88)],m)],.43,.08)
    for k in range(crew):
        x = (k-(crew-1)/2)*.4-(.1 if cox else 0)
        mensch(f,x,0,.035,pi,'rudert',.38,oben,'2a3350')
        for s in (-1,1):
            f.tube((x-.1,.03*s,.17),(x+.07,.62*s,.035),.009,'e8dcc0',n=3)
            f.block(x+.085,.67*s,.03,.06,.15,.012,'c8302a')
    if cox:
        mensch(f,-(crew-1)/2*.4-.52,0,.035,0,'sitzt',.32,'f2c14e')


def kajak(f,u,v,a,m,l=1.3,oben=None):
    g = Teil(f,u,v,0,a)
    rumpf(g,l,.19,[([(-.03,.8),(.05,1.),(.085,.7)],m)],.5,.05)
    mensch(g,-.04,0,.025,0,'sitzt',.38,oben)
    g.tube((.12,-.36,.12),(.15,.36,.27),.01,'2b2d33',n=3)
    for y,z in ((-.38,.115),(.38,.275)):
        g.block(.135,y,z,.05,.12,.012,'f4ead6')


def brett(f,u,v,a,m,haltung='steht',oben=None):
    """A paddle board and its rider."""
    g = Teil(f,u,v,0,a)
    rumpf(g,.86,.24,[([(-.02,.9),(.025,1.),(.04,.95)],m)],.4,.55)
    mensch(g,-.02,0,.04,0,haltung,.4,oben)
    g.tube((.13,-.1,.02),(.05,-.05,.4),.01,'2b2d33',n=3)


def schwan(f,u,v,a,k=1.15):
    g = Teil(f,u,v,0,a,k)
    g.tube((-.15,0,.05),(.1,0,.07),.065,'fbf7ec',.075,n=7)
    g.tube((-.14,0,.075),(-.26,0,.14),.055,'fbf7ec',.012,n=5)
    g.tube((.09,0,.09),(.17,0,.25),.026,'fbf7ec',.018,n=5)
    g.tube((.155,0,.262),(.225,0,.24),.026,'fbf7ec',.016,n=5)
    g.tube((.222,0,.241),(.262,0,.228),.012,'e2743a',.005,n=3)


def anlegen(x,d,laenge,a,farbe,**mehr):
    """A yacht at x and d, its bow along a."""
    p,q,c,s = x-street[0],d-street[1],cos(alignment),sin(alignment)
    cruiser(c*p+s*q,c*q-s*p,laenge,a-alignment,farbe,**mehr)


rhein_lauf = rhein.getstate()
rhein.seed(77)
f = city_parts()
g = Teil(f,-15.4,-19.6,0,-.03)
frachter(g)
kielwasser(g,14.6,1.66,5.2,.8)
a = pi-.07
g = Teil(f,-23.1,-38.6,0,a)
ausflugsschiff(g)
kielwasser(g,9.8,1.8,5.4,.9)
tricolour('Flagge • Weiße Flotte',*g.at(-.485*9.8,0,1.36),.5,['22232a','bc1c21','eeb936'],a)
f.draw('Hafenbecken • Schiffe',0,0,0)

f = city_parts()
bucht = kante(0)[1]
kahn_ort = Teil(f,-5.4,-73.9,0,pi+.066)
kahn(kahn_ort)
for x,d in ((-12.6,-75.9),(1.8,-74.9)):
    dalben(f,x,d)
    f.tube((x,d,1.1),kahn_ort.at(5.9 if x<0 else -6.1,.5,.7),.014,'d8cbb0',n=4)
x = kahn_ort.at(-.02,0)[0]
laufsteg(f,kahn_ort.at(-.02,.93,.64),(*kante(x,.45),kai+.135),.56,2)
f.draw('Café Kahn',0,0,0)
lamp('Café Kahn',xyz(*kahn_ort.at(.4,.1,1.9)),9.,.35,'ffc684')

# The marina lies across the right half of the basin, its walk points at the Zollhof.
f = city_parts()
p,q = (11.2,-38.8),(31.,-50.9)
haupt = steg(f,p,q)
schraeg = atan2(q[1]-p[1],q[0]-p[0])
zugang = haupt.at(14.6,-.33)[:2]
ufer_x = zugang[0]+.55
steg(f,(ufer_x,-71.2),zugang,.56,.265)
laufsteg(f,(ufer_x,-70.9,.3),(*kante(ufer_x,.4),kai+.135),.52,1)
for k,(t,seite,laenge,farbe,mast,drehung) in enumerate([
        (1.5,-1,4.3,'7d3a24',False,0),(4.1,-1,5.2,navy,True,pi),(6.6,-1,4.5,stripe,False,0),(9.3,-1,5.6,stripe,True,0),
        (12.2,-1,4.9,'c9c4b8',False,pi),(17.4,-1,5.,'24594f',True,0),(20.2,-1,4.6,stripe,False,0),
        (2.9,1,4.4,stripe,False,pi),(8.,1,4.9,'702c29',True,0),(13.2,1,5.,navy,False,0),(18.6,1,4.6,stripe,True,pi)]):
    x,d = haupt.at(t,seite*(.42+.5*laenge))[:2]
    anlegen(x,d,laenge,schraeg+seite*pi/2+drehung+leute.uniform(-.06,.06),farbe,sloop=mast)
    u = haupt.at(t+.62,seite*(.45+.93*laenge))[:2]      # outer posts
    f.vertical(*u,-.3,.95,.055,'6b4a33',n=6)
    f.vertical(*u,.94,1.02,.066,weiss,.01,n=6)
for t,y,a,h in ((2.2,.1,.2,'geht'),(2.5,-.12,.25,'geht'),(7.3,0,2.9,'steht'),(7.7,.12,-.4,'zeigt'),(11.1,-.1,3.1,'geht'),(16.1,.05,.1,'geht'),(16.4,-.14,.1,'geht')):
    mensch(haupt,t,y,.275,a,h)
f.draw('Marina • Stege',0,0,0)

# Small craft on the calm water between them.
f = city_parts()
g = Teil(f,-3.4,-15.3,0,pi-.05,.95)
ruderboot(g,4.,.2,'f7f1e2',4,'c8302a',True)
kielwasser(g,4.,.2,2.2,.4)
for x,d,a,m,o in ((-5.4,-45.2,2.3,'e4572e','2f3f5e'),(-3.7,-46.9,2.1,'f2c14e','fff4da'),(-8.,-42.8,2.5,'3e9aa3','c8302a'),(17.9,-66.6,2.7,'e4572e','f2e6cf')):
    kajak(f,x,d,a,m,oben=o)
for x,d,a,m,h,o in ((12.6,-62.4,.7,'39a0a6','steht','d8432f'),(14.9,-64.6,1.1,'f4efe2','steht','2f3f5e'),(10.9,-65.7,.4,'f2913d','sitzt','f0d9a8')):
    brett(f,x,d,a,m,h,o)
for x,d,a,k in ((6.7,-71.6,.5,1.15),(7.7,-72.6,.8,1.2),(8.7,-71.3,2.7,1.1),(5.6,-73.3,.2,.95),(-13.8,-56.4,.3,1.05),(-12.7,-57.2,.6,1.)):
    schwan(f,x,d,a,k)
g = Teil(f,-14.6,-49.3,0,.75)                             # two friends in an old wooden boat
rumpf(g,2.1,.68,[([(-.08,.84),(.07,.95),(.2,1.)],'9a5c33'),([(.19,1.02),(.225,1.02)],'efe0bf'),([(.11,.86),(.115,.85)],teak)],.4,.62,.14)
for x in (-.55,0,.5):
    g.block(x,0,.17,.15,.5,.025,teak)
mensch(g,0,0,.13,pi,'rudert',.4,'fff4da')
mensch(g,-.56,0,.13,0,'sitzt',.4,'d2603f')
for s in (-1,1):
    g.tube((-.06,.28*s,.26),(.18,.98*s,.03),.012,'e8dcc0',n=4)
f.draw('Hafenbecken • kleine Boote',0,0,0)
rhein.setstate(rhein_lauf)


group('25  •  Kranbahn und Kai')
city_paving(surface('Gleispflaster','a8968a',.88,texture=('7b6a60',(2.3,2.9,2.1),.02)),.42,.2,.0665)
surface('Strandsand','ecd3a0',.94,texture=('cfae78',(2.7,3.4,2.2),.07))
surface('Glattbeton','c3c1b6',.7,texture=('a5a59d',(.7,.9,1.1),.01))
surface('Radweg','bb6d4e',.88,texture=('96573e',(3.1,2.3,4.1),.02))
surface('Dockwiese','9fb558',.92,texture=('78943f',(.83,1.21,.9),.1))


def flaeche(label,points,h,m):
    """Paint an outline on the slabs of the quay."""
    b = city_parts()
    b.face([(x,d,kai+h) for x,d in points],m)
    b.draw('Ground cover • '+label,0,0,0)


def fleck(ort,a0,b0,k,n=36,wild=.09):
    """A soft outline round a place, given as a set of local axes."""
    ring = []
    for i in range(n):
        t = i*tau/n
        r = 1+wild*sin(3*t+k)+.6*wild*sin(5*t+2.1*k)
        c,s = cos(t),sin(t)
        c,s = abs(c)**.62*(1 if c>0 else -1),abs(s)**.62*(1 if s>0 else -1)
        ring.append(ort.at(a0*r*c,b0*r*s)[:2])
    return ring


def band(label,s0,s1,h,m,x0=-36.,x1=38.):
    """A strip along the crane rails."""
    flaeche(label,[gleis(x0,s0),gleis(x1,s0),gleis(x1,s1),gleis(x0,s1)],h,m)


band('Gleisbett',-1.5,1.5,.003,'Gleispflaster')
for s in (-.98,.98):
    band('Kranschiene',s-.075,s+.075,.006,'5d5148')
    band('Kranschiene',s-.035,s+.035,.009,'aab0b2')

f = city_parts()
for (a,c),(x,d) in zip(bank_edge,bank_edge[1:]):         # coping stones, bollards, ladders
    run,t = hypot(x-a,d-c),atan2(d-c,x-a)
    n = round(run/1.36)
    g = Teil(f,a,c,0,t)
    for k in range(n):
        u = (k+.5)*run/n
        if abs(g.at(u,0)[0])<38:
            g.block(u,-.26,kai-.02,run/n-.025,.6,.28,'Muschelkalk' if k%5 else stone)
for k in range(15):
    x = -27.4+3.9*k
    g = Teil(f,*kante(x,.86),kai,lauf(x))
    g.vertical(0,0,0,.05,.15,iron,n=9)
    g.vertical(0,0,.04,.24,.085,iron,n=8)
    g.vertical(0,0,.23,.29,.13,'c8a03c' if k%2 else iron,n=8)
for x in (-18.4,-9.2,7.9,18.9):
    g = Teil(f,*kante(x),kai+.12,lauf(x))
    for s in (-1,1):
        for p,q in (((.17*s,.06,-.3),(.17*s,.06,.3)),((.17*s,.06,.3),(.17*s,-.34,.3)),((.17*s,-.34,.3),(.17*s,-.34,0))):
            g.tube(p,q,.018,'c8a03c',n=5)
for x in (-14.2,3.3,20.4):                               # life buoys
    g = Teil(f,*kante(x,1.1),kai,lauf(x))
    g.vertical(0,0,0,.62,.024,weiss,n=5)
    archivolt(g,0,-.05,.55,.085,.085,.045,.04,'d8432f',10,0,tau)
f.draw('Kaikante',0,0,0)
for x in (-21.6,-16.2,-10.6,-5.2,.2,5.6,11.,16.2,21.3):
    city_lamp(*kante(x,1.05),kai+.005,1.77,'modern',power=3.633)


def hafenkran(f,azimut):
    """A portal crane of the twenties, kept on its rails. Bulbs run along the jib in summer."""
    grau,rot = '55717a','bf4c2c'
    for i in (-1,1):
        for j in (-1,1):
            f.tube((1.06*i,.98*j,.26),(.52*i,.5*j,2.02),.1,grau,.085,n=6)
            f.block(1.06*i,.98*j,.21,.66,.2,.18,iron)
            for w in (-.19,.19):
                f.tube((1.06*i+w,.98*j-.08,.11),(1.06*i+w,.98*j+.08,.11),.105,'3b3835',n=9)
            f.tube((1.02*i,.94*j,.42),(.72*i,-.69*j,1.3),.034,grau,n=4)
        f.block(.79*i,0,1.17,.09,1.5,.11,grau)
    for j in (-1,1):
        f.block(0,.98*j,.38,2.2,.1,.13,grau)
        f.block(0,.735*j,1.2,1.62,.09,.1,grau)
    f.block(0,0,2.06,1.34,1.3,.15,grau)
    lathe(f,0,0,[(2.13,.52),(2.36,.52)],'3d4f53',14)
    k = Teil(f,0,0,2.36,azimut)
    k.block(-.2,0,.07,2.5,1.3,.14,rot)
    k.block(-.74,0,.62,1.26,1.16,.96,rot)                # machine house under a ribbed roof
    ribbed_roof(k,-.74,0,(1.09,1.42,1.32),(1.36,1.42,.05),[-1.3+.2*i for i in range(6)],'zinc','8b979c')
    for s in (-1,1):
        for x in (-1.08,-.72,-.36):
            k.block(x,.585*s,.7,.22,.02,.3,honig)
    k.block(.4,-.37,.3,.78,.52,.34,rot)                  # cab
    k.block(.4,-.37,.66,.76,.5,.4,honig)
    for x in (.03,.4,.77):
        for y in (-.62,-.12):
            k.block(x,y,.66,.045,.045,.42,rot)
    k.block(.4,-.37,.9,.92,.66,.07,rot)
    L,fuss,spitze = 6.4,Vector((.5,0,.42)),Vector((6.1,0,3.05))
    def gurt(t,y,z):
        p = fuss.lerp(spitze,t)
        e = 1-.72*t
        bauch = 1+.5*sin(pi*min(1.,t*1.4))
        return p.x-.12*z*e,.3*y*e,p.z+.26*z*e*bauch
    n = 13
    for y in (-1,1):
        for z in (-1,1):
            for i in range(n):
                k.tube(gurt(i/n,y,z),gurt((i+1)/n,y,z),.036,grau,.034,n=4)
        for i in range(n):
            z = -1 if i%2 else 1
            k.tube(gurt(i/n,y,z),gurt((i+1)/n,y,-z),.018,grau,n=3)
        k.tube((-.36,.42*y,.14),(-.1,.13*y,3.15),.05,rot,n=5)       # stay frame and its ropes
        k.tube((-1.3,.42*y,.14),(-.1,.13*y,3.15),.038,rot,n=5)
        k.tube((-.1,.13*y,3.15),gurt(.97,y,1),.013,iron,n=3)
        k.tube((-.1,.13*y,3.15),gurt(.5,y,1),.011,iron,n=3)
    for i in range(1,n):
        k.tube(gurt(i/n,-1,1),gurt(i/n,1,1),.016,grau,n=3)
    k.tube((-.1,-.2,3.15),(-.1,.2,3.15),.09,rot,n=8)
    k.tube((6.1,-.1,3.02),(6.1,.1,3.02),.13,rot,n=9)
    for y in (-.03,.03):
        k.tube((6.2,y,3.),(6.2,y,1.75),.009,iron,n=3)
    k.block(6.2,0,1.66,.13,.1,.2,'c8a03c')
    k.tube((6.2,0,1.56),(6.2,0,1.4),.02,iron,n=4)
    for i in range(17):
        x,y,z = gurt(.05+.055*i,-1,-1)
        lathe(k,x,y-.02,[(z-.09,.012),(z-.055,.034),(z-.025,.012)],lampglass,5)
    k.vertical(6.1,0,3.14,3.24,.045,'Signal',n=6)
    mensch(k,.42,-.36,.5,0,'steht',.4)


f = city_parts()
kran = Teil(f,*gleis(18.7),kai,.0665)
hafenkran(kran,2.42)
f.draw('Hafenkran',0,0,0)
lamp('Hafenkran',xyz(17.1,-86.4,.95),17.,.6,'ffd9a4',xyz(*gleis(18.4),4.2))

# People: feet above the water, on foot, on wheels, with rods.
f = city_parts()
hoch = kai+.12
for k in range(52):
    x = -23.4+47.*(k+leute.uniform(.05,.95))/52
    if sin(1.9*x+.8)<-.35 or min(abs(x-u) for u in (kahn_ort.at(0,0)[0],ufer_x))<.75 or min(abs(x-u) for u in (-18.4,-9.2,7.9,18.9))<.3:
        continue
    mensch(f,*kante(x,.1),hoch,lauf(x)+pi/2+leute.uniform(-.3,.3),'kante')
for x in (-19.6,12.4,13.1):
    a = lauf(x)+pi/2+.2
    mensch(f,*kante(x,.36),hoch,a,'zeigt')
    g = Teil(f,*kante(x,.36),hoch,a)
    g.tube((.1,.04,.2),(1.3,.12,.66),.01,'3b2f28',.003,n=3)
    g.block(-.05,.27,.06,.13,.1,.11,'3e7d68')
for k in range(34):
    x = -24.+48*(k+leute.uniform(.1,.9))/34
    if 17.2<x<20.2:
        continue
    s,a = leute.uniform(1.35,2.4),lauf(x)+(0 if leute.random()<.5 else pi)
    for i in range(leute.choice([1,2,2,3])):
        (kind if i==2 else mensch)(f,*kante(x+.05*i,s+.21*i),kai+.004,a+leute.uniform(-.1,.1),'geht')
for x,n in ((-12.9,2),(-7.7,1),(-2.6,2),(2.7,2),(8.4,1),(14.3,2)):
    bank(f,*kante(x,1.62),kai+.004,lauf(x)+pi/2,n)
for x,s,a,m in ((-20.7,.55,0,'3f7f96'),(-3.9,.2,pi,'c8402f'),(6.6,.7,0,'f2c14e'),(14.6,.1,pi,'2b2d33'),(22.6,.5,pi,'3e7d68')):
    rad(f,*gleis(x,s),kai+.004,.0665+a,m)
for x,s,a,m in ((-14.6,.3,pi,'e9b44c'),(-9.7,-.4,0,None),(1.3,.5,0,'4a4f5c'),(10.2,-.2,pi,'c8402f')):
    mensch(f,*gleis(x,s),kai+(.035 if m else .004),.0665+a+(pi/2.4 if m else 0),'rollt')
    if m:
        Teil(f,*gleis(x,s),kai+.004,.0665+a).block(0,0,.026,.36,.1,.014,m)
for x,s,a,m in ((-17.2,2.1,.3,'8a5a34'),(4.4,1.9,2.9,'2f2a28'),(9.3,2.2,.1,'e3d2b4')):
    hund(f,*kante(x,s),kai+.004,lauf(x)+a,m)
f.draw('Kai • Spaziergänger',0,0,0)


group('26  •  Strandbar')
strand = Teil(None,-.9,gleis(-.9,-8.3)[1],kai,.0665)
rand = fleck(strand,10.1,6.1,.7,44,.035)
flaeche('Strand',rand,.006,'Strandsand')
f = city_parts()
for k,((x,d),(X,D)) in enumerate(zip(rand,rand[1:]+rand[:1])):      # baulks from the old jetty round the sand
    g = Teil(f,x,d,kai,atan2(D-d,X-x))
    g.block(hypot(X-x,D-d)/2,0,.055,hypot(X-x,D-d)+.05,.13,.13,['a5794e','8f653f','b48a5e'][k%3])
s0 = Teil(f,*strand.at(0,0)[:2],kai+.008,.0665)
# The bar is a shipping container with one long side cut open and a sun deck on its roof.
g = Teil(s0,-5.9,3.3)
kiste,rippe = '2f8f93','287c80'
g.block(0,.6,.62,3.6,.08,1.16,kiste)
for x in (-1.76,1.76):
    g.block(x,0,.62,.08,1.28,1.16,kiste)
    for k in range(7):
        g.block(x*1.028,-.51+.17*k,.62,.03,.07,1.06,rippe)
g.block(0,0,.07,3.6,1.28,.08,'4b5458')
g.block(0,0,1.22,3.7,1.36,.08,kiste)
for x,w in ((-1.45,.58),(1.45,.58)):
    g.block(x,-.6,.62,w,.07,1.1,kiste)
    for k in range(3):
        g.block(x+.17*(k-1),-.645,.62,.07,.03,1.02,rippe)
g.block(0,.545,.72,2.3,.02,.72,honig)
for k in range(18):
    g.vertical(-1.05+.124*k,.5,.62+.26*(k%2),.77+.26*(k%2),.026,leute.choice(['3f7a4f','c9662f','e6c86a','8fb7c4']),.014,n=5)
g.block(0,-.62,.3,2.32,.12,.4,'c9a271')
g.block(0,-.68,.52,2.5,.34,.04,'e8d3a4')
for k in range(12):                                      # the cut side hangs above the counter as an awning
    x,X = -1.17+.195*k,-1.17+.195*(k+1)
    m = 'fff1d8' if k%2 else 'e8694a'
    g.face([(x,-1.5,1.),(X,-1.5,1.),(X,-.64,1.18),(x,-.64,1.18)],m)
    g.face([(x,-1.5,.93),(X,-1.5,.93),(X,-1.5,1.),(x,-1.5,1.)],m)
for k in range(7):
    x = -1.05+.35*k
    g.vertical(x,-1.05,.0,.25,.014,iron,n=4)
    g.vertical(x,-1.05,.24,.265,.07,'e8694a',n=7)
    if k not in (2,5):
        mensch(g,x,-1.05,.14,pi/2,'stuhl')
for x in (-.55,.4):
    mensch(g,x,-.25,.11,-pi/2,'zeigt',oben='fff4e0')
g.block(0,0,1.275,3.56,1.24,.03,teak)
for z in (1.45,1.58):
    for y in (-.62,.62):
        g.block(0,y,z,3.6,.016,.016,weiss)
    g.block(-1.78,0,z,.016,1.24,.016,weiss)
for k in range(8):
    for y in (-.62,.62):
        g.block(-1.78+.5086*k,y,1.44,.018,.018,.3,weiss)
for x,y in ((-1.1,.02),(.75,.05)):
    tisch(g,x,y,1.29,3,a=.4+x)
    schirm(g,x,y,1.29,.7,.95,'fff1d8','e8694a' if x>0 else '2f8f93')
for x,y,t in ((-.2,-.4,-1.2),(1.5,-.35,-1.7),(.0,.35,1.6)):
    mensch(g,x,y,1.29,t,'zeigt')
for k in range(8):                                       # stairs along the right end
    g.block(2.02,.55-.17*k,1.17-.15*k,.42,.2,.04,'c9a271')
for x in (1.83,2.21):
    g.tube((x,.6,1.18),(x,-.72,.04),.026,'4b5458',n=4)
    g.tube((x,.6,1.48),(x,-.72,.34),.014,weiss,n=4)
mensch(g,2.02,.02,.72,-pi/2,'geht')
lamp('Strandbar',xyz(*g.at(0,-1.1,.86)),7.,.3,'ffc27a')

farben = [('ef7d5a','fff1d8'),('f2c14e','fff6df'),('3f9aa3','f7efdc'),('f7efdc',None)]
tuecher = ['f07f4f','f4e7c8','3f9aa3','f2c14e','e2574a','fff6e4']
schirme = [(-1.7,4.7),(.7,4.9),(3.1,4.6),(-2.6,2.4),(-.2,2.7),(2.2,2.5),(-8.6,.3),(-6.3,-.2),(-3.9,.3),(-1.5,.1),(1.,.4),(3.3,.1),
           (-8.9,-2.4),(-6.7,-2.8),(-4.3,-2.4),(-2.,-2.7),(.4,-2.3),(2.8,-2.6),(5.1,-2.3),
           (-7.6,-4.9),(-5.2,-5.1),(-2.9,-4.7),(-.5,-5.1),(1.9,-4.8),(4.3,-5.),(6.7,-4.7)]
for k,(u,v) in enumerate(schirme):
    u,v = u+leute.uniform(-.2,.2),v+leute.uniform(-.18,.18)
    if k%9==6:                                           # furled
        s0.vertical(u,v,0,.78,.016,'e9e2d2',n=5)
        s0.vertical(u,v,.36,.76,.055,farben[k%4][0],.016,n=6)
    else:
        schirm(s0,u,v,0,leute.uniform(.55,.66),leute.uniform(.7,.8),*farben[(k*3+k//5)%4])
    for i in (-.42,.36):
        if leute.random()<.84:
            liegestuhl(s0,u+i,v+leute.uniform(-.2,.1),0,pi/2+leute.uniform(-.45,.55),tuecher[(2*k+(i>0)+k//4)%6],leute.choice(['stuhl','stuhl','stuhl',None]))
# Volleyball at the right end.
g = Teil(s0,7.2,1.5,0,.12)
for x in (-1.4,1.4):
    g.vertical(x,0,-.02,.72,.026,'d8dde0',n=5)
for z in (.69,.58,.47):
    g.block(0,0,z,2.8,.014,.034 if z>.6 else .012,'fffaf0' if z>.6 else '4b5a66')
for k in range(1,18):
    if k%4:
        g.block(-1.4+.156*k,0,.57,.012,.012,.2,'4b5a66')
for y in (-1.6,1.6):
    g.block(0,y,.004,2.8,.035,.006,'3f7f96')
for x in (-1.4,1.4):
    g.block(x,0,.0035,.035,3.16,.005,'3f7f96')
for x,y,a,p in ((-.7,-.95,1.4,'steht'),(.7,-1.15,1.8,'geht'),(-.5,1.,-1.7,'steht'),(.85,.9,-1.3,'geht')):
    mensch(g,x,y,0,a,p)
g.tube((-.63,-.8,.24),(-.63,-.72,.24),.042,'f5d24a',n=6)
# Low tables on a wooden deck, palms in tubs, children with a castle, lanterns in the sand.
g = Teil(s0,5.6,4.4,0,-.05)
g.block(0,0,.04,3.4,1.5,.08,teak)
for x in (-1.1,0,1.1):
    g.block(x,0,.16,.34,.34,.12,'b98f5f')
    g.vertical(x,0,.22,.32,.035,lampglass,.045,n=6)
    for t in (.3,1.9,3.4,5.):
        if leute.random()<.75:
            g.block(x+.4*cos(t),.4*sin(t),.11,.24,.24,.06,leute.choice(tuecher))
            mensch(g,x+.4*cos(t),.4*sin(t),.12,t+pi,'sitzt')
for u,v,h in ((-9.1,3.9,1.5),(-3.3,4.1,1.35),(-9.4,-1.2,1.25),(-8.2,4.9,1.2),(4.6,2.2,1.5),(9.2,-1.3,1.4),(9.,4.3,1.3),(-9.,-4.3,1.4),(8.4,-4.2,1.25),(.2,1.3,1.4)):
    palme(s0,u,v,0,h)
for k in range(5):
    lathe(s0,6.9+.15*cos(k*1.3),-2.6+.12*sin(k*1.3),[(-.02,.08),(.1,.055),(.17,.005)],'d9b981',6)
for x,y,a in ((6.55,-2.65,.2),(7.25,-2.5,3.),(6.95,-2.95,1.6)):
    kind(s0,x,y,0,a,'sitzt')
for u,v,a,n in ((-3.2,-3.9,.3,2),(3.6,-3.8,-.2,2),(-7.9,-1.4,.1,1)):         # towels
    for i in range(n):
        t = Teil(s0,u+.42*i,v,0,pi/2+a)
        t.block(0,0,.006,.86,.34,.012,leute.choice(tuecher))
        mensch(t,.05,0,.012,0,'liegt')
for u,v in ((-7.4,1.2),(-2.7,-1.2),(1.9,-1.2),(4.4,-3.6),(-5.6,-3.8),(-.9,1.2),(3.9,1.2),(6.1,-3.5),(-1.7,-3.9),(2.9,3.6)):
    s0.vertical(u,v,0,.13,.045,lampglass,.055,n=6)
    s0.vertical(u,v,.125,.15,.06,iron,n=6)
for u,v in ((-7.3,-1.5),(-4.9,1.2),(-2.8,-1.9),(-.6,-1.1),(1.7,1.6),(2.4,-3.7),(-4.6,-3.9),(4.6,.8),(-.8,3.7),(5.4,-1.),(7.8,-3.1),(-1.2,-3.4)):
    mensch(s0,u,v,0,leute.uniform(0,tau),leute.choice(['steht','geht','zeigt']))
masten = [(-9.5,-5.2,1.7),(-9.8,2.,1.8),(-4.,5.6,1.8),(4.,5.7,1.8),(9.5,3.,1.8),(9.4,-4.4,1.7),(1.,-5.8,1.75)]
for u,v,h in masten:
    s0.vertical(u,v,-.05,h,.026,'6b4a33',n=5)
s0.vertical(-.4,-.6,-.05,2.5,.036,'6b4a33',.026,n=6)
for k,(u,v,h) in enumerate(masten):
    lichter(s0,(u,v,h-.03),(-.4,-.6,2.45),17 if k in (3,5,6) else 19,.2)
f.draw('Strandbar',0,0,0)
lamp('Strandbar • Lichterkette',xyz(*s0.at(-.4,-1.3,1.6)),14.,.6,'ffcf98')
for u,v,h,palette in ((-7.5,2.4,2.3,['e8694a','fff1d8']),(9.8,.4,2.1,['3f9aa3','fff1d8'])):
    x,d = s0.at(u,v)[:2]
    rod(xyz(x,d,kai),xyz(x,d,kai+h),.022,weiss,n=5)
    tricolour('Strandflagge',x,d,kai+h-.05,.62,palette,.1)


group('27  •  Skateplatz und Imbisswagen')
platz = Teil(None,-16.3,gleis(-16.3,-7.9)[1],kai,.0665)
flaeche('Skateplatz',[platz.at(u,v)[:2] for u,v in ((-3.5,-4.4),(3.4,-4.4),(3.4,3.9),(-3.5,3.9))],.005,'Glattbeton')
f = city_parts()
g0 = Teil(f,*platz.at(0,0)[:2],kai+.006,.0665)


def rampe(f,w,h=.66,tiefe=.55):
    """A quarter pipe of plywood, rising towards +u, with a deck behind."""
    prof = [(0,.004),(.26,.04),(.48,.13),(.66,.27),(.78,.45),(.82,h)]
    for (x,z),(X,Z) in zip(prof,prof[1:]):
        f.face([(x,-w/2,z),(X,-w/2,Z),(X,w/2,Z),(x,w/2,z)],'c99a5e')
    for s in (-1,1):
        f.face([(x,s*w/2,z) for x,z in prof+[(.82,0)]][::-s],'7d5a3a')
    f.block(.82+tiefe/2,0,h/2,tiefe,w+.04,h,'6f5138')
    f.block(.82+tiefe/2,0,h+.012,tiefe+.02,w+.06,.024,'b98b54')
    f.tube((.82,-w/2,h+.02),(.82,w/2,h+.02),.02,alloy,n=6)
    for s in (-1,1):
        for x in (.9,.82+tiefe-.04):
            f.vertical(x,s*(w/2-.02),h,h+.34,.014,alloy,n=4)
        f.tube((.9,s*(w/2-.02),h+.33),(.78+tiefe,s*(w/2-.02),h+.33),.014,alloy,n=4)
    f.tube((.78+tiefe,-w/2+.02,h+.33),(.78+tiefe,w/2-.02,h+.33),.014,alloy,n=4)


rampe(Teil(g0,1.7,-.3),3.4)
rampe(Teil(g0,-1.8,-.3,0,pi),3.4)
g0.block(0,-1.1,.11,1.5,.5,.22,'d8d2c2')                 # ledge with an iron edge, and a rail
g0.block(0,-1.355,.215,1.5,.025,.025,alloy)
for x in (-.75,.75):
    g0.vertical(x,.75,0,.24,.016,'e8694a',n=5)
g0.tube((-.95,.75,.24),(.95,.75,.24),.02,'e8694a',n=5)
wand = Teil(g0,-.1,3.35)                                 # a painted wall at the back
wand.block(0,0,.42,5.2,.14,.84,'e9e2d2')
wand.block(0,0,.86,5.3,.2,.05,'b9b2a4')
farbe = ['e8694a','3f9aa3','f2c14e','2f3f5e','e58a9a','6a9a4f']
for k in range(11):                                      # shapes without a word
    x,r = -2.35+.47*k,.13+.07*((5*k)%4)/3
    m,n = farbe[(5*k+k//3)%6],farbe[(5*k+k//3+2)%6]
    if k%3==0:
        archivolt(wand,x,-.09,.1,r,r*1.5,.075,.02,m,9)
        archivolt(wand,x,-.095,.1,r*.45,r*.7,.05,.025,n,8)
    elif k%3==1:
        wand.add([(x-.24,-.085,.06),(x+.2,-.085,.06),(x+.28,-.085,.74),(x-.1,-.085,.6)],[(0,1,2,3)],m)
        wand.block(x+.03,-.09,.34,.16,.02,.2,n)
    else:
        wand.tube((x,-.1,.48),(x,-.075,.48),r+.05,m,n=12)
        wand.tube((x,-.11,.48),(x,-.075,.48),.5*r,n,n=10)
for x,y,z,a,m in ((1.9,-.9,.05,.1,'e9b44c'),(-1.95,.4,.05,3.,'c8402f'),(-.2,.15,0,.2,'2f3f5e'),(.9,-1.9,0,2.8,None),(-1.3,-2.3,0,-.3,'3f9aa3'),(1.2,1.6,0,3.4,'e58a9a')):
    mensch(g0,x,y,z+(.035 if m else 0),a+(pi/2.4 if m else 0),'rollt')
    if m:
        Teil(g0,x,y,z,a).block(0,0,.028,.38,.1,.014,m)
for x,y,a in ((2.8,-.6,pi),(2.75,.3,pi),(-2.9,-.9,0),(-2.85,.1,.2),(-2.9,.8,0)):
    mensch(g0,x,y,.685,a,'steht' if y>0 else 'sitzt')
rad(g0,.4,-2.9,0,.4,'d8432f')
for x,y,a,n in ((-2.2,-3.7,pi/2,2),(-.4,-3.8,pi/2,1),(1.6,-3.7,pi/2,2)):
    bank(g0,x,y,0,a,n)
for x in (-2.7,2.9):
    rad(g0,x,-3.55,0,1.2,'2b2d33' if x<0 else '3f7f96',False)
for x,y in ((-1.4,2.8),(-1.1,2.75),(1.7,2.7),(2.,2.85),(2.4,2.75)):
    mensch(g0,x,y,0,leute.uniform(-2.2,-1.),leute.choice(['steht','zeigt','sitzt']))
for x,y in ((-3.3,3.6),(3.2,-4.1)):                      # floodlight masts
    g0.vertical(x,y,0,2.7,.035,'4a5559',.025,n=6)
    g0.block(x,y-.04,2.72,.4,.1,.12,'4a5559')
    g0.block(x,y-.1,2.7,.34,.03,.085,lampglass)
f.draw('Skateplatz',0,0,0)
lamp('Skateplatz',xyz(*g0.at(-.4,1.,2.7)),24.,.4,'ffe6c4')


def imbisswagen(f,haut,dach,streifen,l=2.5,w=1.08):
    """A food truck with its hatch towards -v and its cab at +u."""
    kontur = [(-.5*l,-.5*w),(.34*l,-.5*w),(.47*l,-.34*w),(.47*l,.34*w),(.34*l,.5*w),(-.5*l,.5*w)]
    rings(f,[[(x,y,z) for x,y in kontur] for z in (.17,.62)],haut)
    rings(f,[[(x*(1 if x<0 else 1-q),y*(1-q*.8),z) for x,y in kontur] for z,q in ((.62,0),(1.16,.05),(1.26,.13))],dach)
    for x in (-.31*l,.29*l):
        for s in (-1,1):
            f.tube((x,s*.46*w,.17),(x,s*.52*w,.17),.17,'23262a',n=11)
            f.tube((x,s*.52*w,.17),(x,s*.53*w,.17),.08,'c9ced0',n=8)
    f.face([(.472*l,-.3*w,.66),(.472*l,.3*w,.66),(.45*l,.29*w,1.08),(.45*l,-.29*w,1.08)],day)
    f.block(.4*l,-.475*w,.84,.2,.02,.28,day)
    for s in (-1,1):
        f.tube((.468*l,.28*s*w,.42),(.485*l,.28*s*w,.42),.05,lampglass,n=8)
    f.block(.478*l,0,.24,.05,.86*w,.07,'c9ced0')
    x = -.1*l
    f.block(x,-.5*w+.012,.86,1.36,.06,.46,'4a2f22')
    f.block(x,-.5*w-.006,.86,1.28,.06,.4,honig)
    f.block(x,-.5*w-.15,.63,1.44,.3,.035,weiss)
    n = 9
    for k in range(n):
        u,U = x-.76+1.52*k/n,x-.76+1.52*(k+1)/n
        m = streifen if k%2 else 'fff4de'
        f.face([(u,-.5*w-.62,1.05),(U,-.5*w-.62,1.05),(U,-.5*w-.03,1.17),(u,-.5*w-.03,1.17)],m)
        f.face([(u,-.5*w-.62,.97),(U,-.5*w-.62,.97),(U,-.5*w-.62,1.05),(u,-.5*w-.62,1.05)],m)
    for s in (-.3,.3):
        mensch(f,x+s,-.27*w,.27,-pi/2,'zeigt',.43,'fff8ea')
    for k in range(4):
        f.vertical(x-.55+.09*k,-.5*w-.18,.645,.72,.02,['c8302a','e9b44c','3e7d68','c8302a'][k],.014,n=5)
    f.block(-.2*l,.12,1.3,.42,.3,.09,'b9c0c2')
    f.vertical(-.38*l,-.1,1.22,1.48,.05,'8b979c',n=8)
    lichter(f,(-.5*l,-.52*w,1.3),(.42*l,-.52*w,1.28),11,.02)
    f.add([(x+1.,-.5*w-.85,0),(x+1.3,-.5*w-.85,0),(x+1.3,-.5*w-.75,.44),(x+1.,-.5*w-.75,.44)],[(0,1,2,3)],'2b2d33')   # the board
    f.add([(x+1.,-.5*w-.65,0),(x+1.3,-.5*w-.65,0),(x+1.3,-.5*w-.75,.44),(x+1.,-.5*w-.75,.44)],[(3,2,1,0)],'8a5a35')


f = city_parts()
wagen = [(12.6,-5.2,'c8402f','fff1dc','c8402f',.05),(16.2,-5.6,'5f9e8f','fff6e6','3e7d68',.09),(20.1,-6.4,'e9b44c','fff6e6','d9732e',-.35)]
for x,s,*farbig,a in wagen:
    g = Teil(f,*gleis(x,s),kai+.004,a)
    imbisswagen(g,*farbig)
    for k in range(leute.choice([4,5,6])):
        (kind if k==3 else mensch)(g,-.45+.3*k+.05*(k%2),-1.2-.16*k,0,pi/2 if k<1 else pi-.5+leute.uniform(-.3,.3),'zeigt' if k<1 else 'steht')
tische = [(11.9,-9.2,.1,6),(14.,-9.7,-.05,6),(16.,-9.3,.12,4),(18.2,-9.8,0,6),(12.4,-11.6,-.08,4),(14.7,-12.1,.06,6),(17.,-11.9,-.1,6),(19.3,-12.2,.1,4),(13.4,-14.2,.05,6),(16.1,-14.5,-.06,4),(18.6,-14.6,.08,6)]
for k,(x,s,a,n) in enumerate(tische):
    X,D = gleis(x,s)
    biertisch(f,X,D,kai+.004,a+.0665,n)
    if k%3!=1:
        schirm(f,X,D,kai+.004,.72,.98,*(('e07a4a','fff1dc') if k%2 else ('fff1dc','5f9e8f')))
for x,s in ((10.9,-10.4),(15.1,-8.),(18.3,-7.9)):        # high tables
    X,D = gleis(x,s)
    f.vertical(X,D,kai,kai+.27,.015,iron,n=5)
    f.vertical(X,D,kai+.265,kai+.283,.14,'efe0bf',n=9)
    for t in (.4,2.4,4.5):
        mensch(f,X+.3*cos(t),D+.3*sin(t),kai+.004,t+pi,'zeigt')
stangen = [(10.6,-7.3),(14.4,-7.4),(18.,-7.5),(10.9,-13.),(15.3,-13.5),(20.3,-13.4)]
for x,s in stangen:
    f.vertical(*gleis(x,s),kai-.02,kai+1.7,.026,'6b4a33',n=5)
for i,j in ((0,4),(1,3),(1,5),(2,4),(2,5),(0,3)):
    lichter(f,(*gleis(*stangen[i]),kai+1.67),(*gleis(*stangen[j]),kai+1.67),17,.12)
for k in range(16):
    x,s = leute.uniform(10.6,20.6),leute.uniform(-16.4,-7.4)
    if min(abs(x-u)+abs(s-v) for u,v,*_ in tische)>1.25:
        mensch(f,*gleis(x,s),kai+.004,leute.uniform(0,tau),leute.choice(['geht','steht','zeigt']))
hund(f,*gleis(17.4,-13.2),kai+.004,.4,'d8c3a0')
f.draw('Imbisswagen',0,0,0)
lamp('Imbisswagen',xyz(*gleis(14.6,-7.4),kai+1.5),15.,.5,'ffc684')
lamp('Imbisswagen',xyz(*gleis(18.4,-10.),kai+1.6),13.,.5,'ffcb8c')


group('28  •  Hafenbahn und Wiese')
band('Radweg',-19.3,-17.3,.004,'Radweg')
band('Radweg • Rand',-17.3,-17.2,.006,'efe0c4')
band('Radweg • Rand',-19.4,-19.3,.006,'efe0c4')
band('Gleisbett • Hafenbahn',-22.7,-20.7,.0035,'Gleispflaster')
for s in (-21.93,-21.47):
    band('Hafenbahn',s-.022,s+.022,.0075,'aab0b2')
for k,(x,s,a0,b0) in enumerate(((-15.,-31.8,15.5,8.2),(11.4,-32.6,14.8,8.6))):
    flaeche('Wiese',fleck(Teil(None,*gleis(x,s),kai,.0665),a0,b0,.4+1.5*k,60,.02),.0045+.0025*k,'Dockwiese')
f = city_parts()
for k in range(7):                                       # troughs of rusty steel with grasses between beach and path
    x = -10.4+3.35*k
    kasten(f,*gleis(x,-15.7),kai+.004,2.,.52,.3,'8f4f33',[10,11,12,14] if k%3==1 else None,.0665,.42 if k%3!=1 else .3)
    if k<6:
        bank(f,*gleis(x+1.68,-15.75),kai+.004,.0665-pi/2 if k%2 else .0665+pi/2,leute.choice([1,2,2]))
for x,s,a,m in ((-18.4,-17.9,pi,'3f7f96'),(-9.2,-18.8,0,'c8402f'),(-3.7,-17.8,pi,'2b2d33'),(-2.8,-17.95,pi,'e9b44c'),(4.3,-18.8,0,'3e7d68'),(11.2,-17.9,pi,'d9612e'),(16.7,-18.8,0,'456981')):
    rad(f,*gleis(x,s),kai+.004,.0665+a,m)
for x,s,a in ((-13.6,-18.7,0),(-13.2,-18.95,0),(1.2,-17.7,pi),(8.3,-18.9,0),(18.9,-17.8,pi)):
    mensch(f,*gleis(x,s),kai+.004,.0665+a,'geht')


def gueterwagen(f,haut,offen=False,l=2.7,w=.72):
    """A closed goods wagon of the harbour railway. The open one sells coffee towards -v."""
    for s in (-1,1):
        f.block(0,.3*s,.24,l,.05,.09,'3b3532')
        for x in (-.32*l,.32*l):
            f.tube((x,.2*s,.13),(x,.26*s,.13),.125,'3b3532',n=11)
            f.block(x,.3*s,.16,.26,.05,.09,'3b3532')
        for x in (-.5*l-.09,.5*l+.09):
            f.tube((x-.05,.2*s,.26),(x+.05,.2*s,.26),.05,'3b3532',n=8)
    f.block(0,0,.31,l,w,.05,'3b3532')
    f.block(0,0,.68,l-.02,w-.02,.7,haut)
    for s in (-1,1):
        for k in range(13):
            x = (-.48+.08*k)*l
            if not offen or s>0 or abs(x)>.52:
                f.block(x,s*(w/2+.003),.68,.035,.024,.7,'6b3a2c' if haut=='8a4632' else '35565c')
    rings(f,[[(x*l,y*w,z) for x,y in ((-.52,-q),(.52,-q),(.52,q),(-.52,q))] for z,q in ((1.02,.54),(1.14,.36),(1.19,.08))],'7f8b8f')
    if offen:
        f.block(0,-w/2-.004,.68,.96,.02,.6,honig)
        f.block(0,-w/2-.12,.52,1.1,.24,.03,'e8d3a4')
        f.block(.78,-w/2-.03,.68,.6,.03,.66,haut)
        mensch(f,.12,-.2,.34,-pi/2,'zeigt',oben='fff8ea')
        for k in range(6):
            x,X = -.62+.207*k,-.62+.207*(k+1)
            f.face([(x,-w/2-.62,.98),(X,-w/2-.62,.98),(X,-w/2-.02,1.08),(x,-w/2-.02,1.08)],'fff4de' if k%2 else '3f7f96')


a = .0665
g = Teil(f,*gleis(9.3,-21.7),kai+.008,a)
gueterwagen(g,'8a4632',True)
for x,y,n in ((-1.7,-1.35,3),(.1,-1.75,4),(1.6,-1.4,3)):
    tisch(g,x,y,0,n,a=x)
schirm(g,.1,-1.75,0,.72,.98,'fff1dc','3f7f96')
schirm(g,-1.7,-1.35,0,.68,.94,'3f7f96','fff1dc')
for x,y,t in ((-.2,-.95,1.5),(.25,-1.,1.7)):
    mensch(g,x,y,0,t)
gueterwagen(Teil(f,*gleis(12.4,-21.7),kai+.008,a),'4f7f86')
g = Teil(f,*gleis(-15.4,-21.7),kai+.008,a)               # a flat wagon planted as a garden
for s in (-1,1):
    g.block(0,.3*s,.22,3.2,.05,.1,'3b3532')
    for x in (-1.,1.):
        g.tube((x,.2*s,.13),(x,.26*s,.13),.125,'3b3532',n=11)
kasten(g,0,0,.27,3.2,.76,.2,'7c5233',[10,13,12,14,11],0,.36)
f.draw('Hafenbahn',0,0,0)
for x in (-14.4,3.6):
    city_lamp(*gleis(x,-16.9),kai+.005,1.6,'modern',power=3.4)

# People on the grass at the lower edge of the picture.
f = city_parts()


def decke(f,u,v,w,a,count=3,kinder=0):
    """People on a rug, most of them looking at the harbour."""
    g = Teil(f,u,v,w,a,1.1)
    m,s = leute.choice([('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('b65a7a','f6e2d8')])
    g.block(0,0,.012,.64,.52,.036,m)
    for i in (-1,0,1):
        g.block(.19*i,0,.031,.05,.5,.008,s)
    for i,(x,y) in enumerate([(-.19,.02),(.17,.08),(0,-.2),(-.4,-.24)][:count]):
        mensch(g,x,y,.03,pi/2-a+leute.uniform(-.9,.9),'liegt' if i==1 and leute.random()<.4 else 'sitzt',.4)
    for i in range(kinder):
        kind(g,.52+.2*i,.12-.3*i,0,leute.uniform(0,tau),leute.choice(['sitzt','steht']))
    g.block(.02,.13,.065,.1,.07,.07,'a9743f')


for x,s,a,n,k in ((-19.2,-25.4,.3,3,1),(-15.8,-26.6,-.2,2,0),(-11.6,-25.1,.1,4,0),(-8.2,-26.4,.4,2,1),(-4.4,-25.2,-.3,3,0),(3.6,-25.4,.2,3,1),(6.4,-26.7,-.1,2,0),(11.,-26.2,.3,4,1),(14.8,-25.2,-.3,2,0),(-17.4,-29.4,.2,3,0),(-9.6,-29.8,0,3,1),(8.4,-30.2,.2,3,0)):
    decke(f,*gleis(x,s),kai+.005,a,n,k)
for x,s,a,p in ((-.4,-24.6,1.6,'geht'),(-.1,-24.7,1.6,'geht'),(.3,-27.8,-1.5,'geht'),(-13.6,-24.7,.4,'steht'),(17.2,-26.4,2.4,'geht')):
    mensch(f,*gleis(x,s),kai+.005,a,p)
hund(f,*gleis(17.7,-26.5),kai+.005,2.4,'2f2a28')
f.draw('Dockwiese • Gäste',0,0,0)

group('29  •  Birken und Pappeln')
for x,s,h in ((-20.7,-10.2,5.),(-20.,-14.2,4.4),(-19.2,-24.4,5.2)):
    birke(*gleis(x,s),h)
for x,s,h in ((20.2,-16.9,6.3),(18.9,-24.2,5.8)):
    pappel(*gleis(x,s),h)
for k,(x,s,l) in enumerate(((-13.6,-25.6,2.2),(1.2,-25.8,2.3),(8.9,-25.4,1.9),(-6.1,-28.4,2.6))):     # flowers in drifts
    X,D = gleis(x,s)
    row = TreeSpan(X,D,kai,kronen)
    for i in range(80):
        r,t = sqrt(holz.random()),holz.uniform(0,tau)
        halm(xyz(X+l*r*cos(t),D+.7*r*sin(t),kai),holz.uniform(.14,.26),[10,12,13,11,12,14][int(2.6+2.5*sin(1.4*r*cos(t)*l+k))%6])
    row.finish()
# Right of the food trucks, where only the last tab looks: bicycles, a bench, troughs and walkers.
f = city_parts()
for k in range(10):
    rad(f,*gleis(22.2+.45*k,-3.6),kai+.004,pi/2+.0665,BUNT[k%9],False)
f.block(24.2,gleis(24.2,-3.45)[1],kai+.17,4.4,.03,.03,'8f979c')
for x,s in ((23.4,-8.4),(27.2,-8.4),(24.6,-13.2)):
    kasten(f,*gleis(x,s),kai,2.3,.62,.36,'8f4a2f',None if x>27 else [10,12,13,14],.0665)
for x,s,n in ((25.3,-8.9,2),(22.4,-12.9,3)):
    bank(f,*gleis(x,s),kai+.004,pi/2+.0665,n)
for x,s,a,n in ((22.9,-6.2,.2,2),(25.8,-5.8,3.2,2),(27.6,-10.9,2.9,3),(23.7,-10.8,.1,2),(26.2,-14.6,1.2,1)):
    for i in range(n):
        (kind if i==2 else mensch)(f,*gleis(x+.06*i,s+.24*i),kai+.004,a,'geht')
f.draw('Kai • Fahrräder',0,0,0)

# A stop for lemonade on the broad part of the bridge. Keep the cycles
# to one side, so walkers can pass between the stand and the restaurant.
f = city_parts()
g = Teil(f,*west,0.,course)
for i in (27.1,28.4,29.34,37.6,46.1,47.54,54.7):
    x = length*i/96
    rad(g,x,-.65 if i<40 else .69,elevation(x)+.031,0. if i<40 else pi,
        ('c63732','2e6295','e0a343')[int(i)%3])
u = length*33.6/96.
wagenstand = Teil(g,u,1.26,elevation(u)+.024,-.023,1.12)
wagenstand.block(0.,0.,.17,1.097,.44,.254,'188c89')
wagenstand.block(0.,0.,.306,1.146,.486,.047,'fff5e4')
for s in (-1,1):
    archivolt(wagenstand,s*.351,-.245,.116,.094,.094,.026,.034,iron,9,0,tau)
    wagenstand.vertical(s*.451,.159,.313,.91,.013,'fdf1d8',n=4)
schirm(wagenstand,0.,0.,.292,.794,.87,'edac32','fff6d2')
for k in (-1,0,1):
    wagenstand.vertical(.163*k,-.068,.323,.489,.054,('f2cf45','ef6729','98b858')[k],n=6)
    wagenstand.vertical(.163*k,-.068,.489,.522,.055,'fff6e0',n=6)
mensch(wagenstand,-.676,-.048,0.,0.,oben='fbf1de')
mensch(wagenstand,.289,-.45,0.,1.56,oben='a72a3f')
kind(wagenstand,-.07,-.458,0.,1.58,'zeigt')
for i,t in ((34.6,.87),(35.3,1.2),(39.15,.33),(44.,.039),(52.,-1.31),(53.,-1.19)):
    x = length*i/96
    mensch(g,x,t,elevation(x)+.039,pi if i<41 else 0.,'geht')
f.draw('Kirmes • Limonade',0,0,0)
geaest.draw('Crown clusters • Birken',0,0,0)
kronen.flush('Crown clusters • Hafen')

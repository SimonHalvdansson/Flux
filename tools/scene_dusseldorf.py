"""Düsseldorf • moored in the eastern harbour, looking towards the Zollhof.

Each building has its own plan and section. Tilt and taper happen at the
floor slabs, while the frames projecting from them keep their jambs upright.
The old port and the park beyond the radio tower share the same waterline.
"""
from math import atan2, hypot, radians, tau
from random import Random
from city_districts import District, ridge
from civic import frieze, lathe, rings, strollers, saloon, tricolour
from hillside import aim_camera

distance, pitch, focus = 243.08, 7.654, 6.431
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),pitch,394.151)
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


grid_mesh('Hafenbecken',602,703,ripples,'Fjord')
alignment = -.169
street = 0,1.171
street_level = .728


def quay(u,v):
    return local(*street,alignment,u,v)


def stand(b,label,u=0,v=0,level=street_level,rotation=0):
    return b.draw(label,*quay(u,v),level,alignment+rotation)


bank = city_parts()
bank.block(0,25.749,-.167,137.,61.409,1.761,stone)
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
# Behind the quay the quarter breaks into short blocks and small squares.
# Distant villas borrow light from the forested slopes east of the Rhine.
zinc = ['slate','zinc','888585','8b6661','6d5760','5d6374','674738']
tile = ['redtile','tile','a55b42','bd6845','984331']
facades = ['efe1d2','bb906e','ddc39b','f8e3c3','debf91','d1926a','ae7759',
           'cream','953b27','white','white','brick','sandstone']
for j,(d,haze,storeys) in enumerate([(56.,.507,6),(43.,.365,5),(31.,.294,4),(20.87,.172,5),(11.232,.103,4)]):
    quarter = District('Unterbilk • Rheinufer',1721+j,haze)
    x = -58.313
    while x<58.327:
        w = uniform(2.318,5.514)
        floors = storeys+pick([-2,-1,-1,0,0,1])
        h = floors*uniform(.577,.873)
        roof = pick(['hip','hip','gable','flat','flat'])
        q = d+uniform(-1.761,1.839)
        y = .642+(d-23.)*.038 if j<2 else .624
        if not (abs(x+w*.5-tower[0])<3.24 and 11.6<q<22.57):
            quarter.house(x+w*.5,q,y,w-.149,uniform(2.91,4.194),h,floors,
                          pick(facades),pick(zinc if random()<.603 else tile),uniform(-.32,.493),
                          style=roof,rise=uniform(.543,1.183),bays=max(round(w*1.461),4),
                          chimneys=int(random()*2.),dormers=j>2 and roof=='hip')
        x += w+uniform(.017,.471)
    if j!=2:
        for i in range(16):
            x = i*7.44-54.73+uniform(-1.572,1.482)
            if j>=3:
                city_tree(x,d-3.461,.533,uniform(1.898,3.626),1.666)
            else:
                banked = city_parts()
                banked.vertical(0,0,0,3.281,1.748,'776b53',2.136,7)
                quarter.finish(banked,x,d-2.406,.642)
kirche = District('St. Martin',1994,.296)
kirche.house(7.621,37.238,.699,6.61,3.727,4.842,4,clinker,'slate',
             -.453,rise=1.694,bays=5)
kirche.lantern(5.188,35.715,.699,8.162,1.479,'9c4933','455671')
kirche.lantern(-19.28,32.842,.66,7.56,1.826,'d3ab87','copper',dome=True)
for side in [-1,1]:
    kirche.lantern(29.67+side*1.914,43.927+side*.681,.621,9.43,1.463,'d0aa84','435268')
ridge('Aaper Wald',1981,68.14,1.384,1.583,.528,('64836a','495d49'),trees=246)
ridge('Bergisches Land',1982,83.44,2.418,1.789,.712,('8f846a','4c6764'),trees=219)

# Slender strips of dark glass and continuous balconies at the edges
# of the basin, with only the stepped form of the Stadttor behind.
def atrium(u,v,w,d,H,angle,levels,trim=alloy,windows=day,shade=.08,stilts=False):
    building = city_parts()
    floor = H/levels
    if stilts:
        for i in [-1,1]:
            building.block(i*w*.369,0,H*.5,w*.261,d,H,windows)
        building.block(0,0,H-floor*1.417,w,d,2.834*floor,windows)
    else:
        building.block(0,0,H*.5,w,d,H,windows)
    for j in range(levels+1):
        z = j*floor
        two = stilts and j<levels-3
        for s in ([-1,1] if two else [0]):
            a = w*.369*s
            length = w*.261 if two else w
            building.block(a,0,z,length+.088,d+.138,.094 if j%4 else .133,trim)
            if j==levels:
                continue
            count = round(length/.407)
            for i in range(count):
                t = a+length*((i+.5)/count-.5)
                if i%3==0:
                    building.block(t-.063,-.5*d-.073,z+floor*.5,.043,.072,floor,trim)
                m = pick([day,day,'Jalousie',warm,cloud,'Segel','Abendlicht'])
                if random()<.23:
                    building.block(t,-.5*d-.031,z+floor*.491,length*.886/count,.04,.706*floor,m)
    building.block(0,.113,H+.115,w*.482,d*.614,.238,alloy)
    for i in [-1,1]:
        for j in range(6):
            building.block(w*.502*i,(j-2.5)*d/6,H*.5,.073,.063,H,trim)
        building.vertical(w*.402*i,d*.467,H,H+.263,.027,alloy,n=5)
        building.vertical(w*.402*i,d*.467,H+.262,H+.331,.047,'Signal',n=5)
    dist = District('MedienHafen • Kontore',1997,shade)
    dist.finish(building,*quay(u,v),street_level,alignment+angle)


atrium(-7.74,28.719,7.6,3.988,6.823,.439,14,'8ba294','487d7d',.357,True)
atrium(-30.754,12.411,8.61,5.71,6.136,.241,11,white,cloud,.151)
atrium(-23.564,5.771,5.17,4.831,5.114,-.078,8,lip,day)
atrium(-16.238,2.124,7.483,4.973,3.218,-.017,5,'c2b7a1','Jalousie')
atrium(-10.71,3.371,2.844,4.664,3.319,.047,5,alloy,day)
atrium(32.756,6.031,4.344,4.729,6.854,-.083,11,'d7d5c8',day)
atrium(38.421,6.248,6.313,5.121,7.716,-.201,12,clinker,day)
atrium(16.711,23.016,3.371,3.822,7.393,.663,12,alloy,day,.211)
atrium(26.282,24.114,5.791,3.022,6.951,.186,10,concrete,'Jalousie',.249)
for u in [-1,1]:
    for i in range(7):
        atrium(u*(41.924+4.728*i),3.824,4.436,4.918,uniform(3.872,6.613),
               uniform(-.08,.12),8,pick([white,concrete,alloy,'d8ad83']),'Jalousie',.072)

# The old grain warehouses on Franziusstraße have smaller openings. The
# parapet follows the clinker face over the wide roll-up doors.
store = District('Speicher',1873,.026)
for i in range(5):
    u = 12.879+3.747*i
    h = uniform(3.942,5.291)
    store.house(*quay(u,2.643),.679,3.689,5.917,h,7,
                pick(['brick','brick','934733','af6747','9e4f38']),'zinc',alignment,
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
# The opposite quay curves across the foot of the frame. Two terraces
# between the flood wall and the street overlook the bridge.
bank_edge = [(-75.45,-72.16),(-36.36,-78.317),(-25.12,-81.479),
             (10.216,-79.131),(25.241,-74.283),(64.295,-71.247)]
land = [(72.413,-161.339)]+list(reversed(bank_edge))+[(-79.988,-162.72)]
base = city_parts()
base.add([(x,y,.739) for x,y in land],[tuple(range(len(land)))],stone)
base.draw('Road bed',0,0,0)
parts = city_parts()
rings(parts,[[(x,d,z) for x,d in land] for z in (-.447,.738)],'brick',caps=False)
parts.draw('Hafenmauer',0,0,0)
for a,b in zip(bank_edge,bank_edge[1:]):
    turn = atan2(b[1]-a[1],b[0]-a[0])
    run = hypot(b[1]-a[1],b[0]-a[0])
    retaining = city_parts()
    retaining.block(run*.5,.076,.689,run,.69,.307,concrete)
    retaining.block(run*.5,-2.016,.762,run,3.886,.139,'Pflaster')
    for k in range(7):
        retaining.block(run*.5,-3.982-k*.43,.839+k*.193,run,.487,.258,'Granit')
    retaining.block(run*.5,-11.477,1.321,run+.633,9.647,1.591,'Granit')
    retaining.block(run*.5,-11.477,2.127,run+.633,9.584,.064,'Hafengras')
    retaining.block(run*.5,-10.391,2.167,run+.719,1.976,.051,stone)
    retaining.block(run*.5,-16.311,2.073,run+.319,.394,.216,concrete)
    for i in range(max(1,round(run/8.6))):
        x = run*(i+.5)/max(1,round(run/8.6))
        retaining.block(x,-11.376,2.219,1.811,9.924,.065,stone)
        for k in range(8):
            retaining.block(x,-16.644-k*.496,2.161-k*.181,1.814,.559,.198,stone)
    retaining.draw('Uferstufen',*a,0,turn)
    streetlife = []
    for j in range(round(run/2.419)):
        q = run*(j+.5)/round(run/2.419)
        x,y = local(*a,turn,q,-1.174)
        if abs(x+25.316)<2.6 or abs(x)>36:
            continue
        if j%2:
            city_lamp(x,y,.821,1.77,'modern',power=3.633)
        else:
            city_planter(x,y,.819,1.521,.652,.477,'timber',turn)
        streetlife.append((*local(*a,turn,q,-2.373),.839,pick([1,2,2])))
        for side in [-1,1]:
            city_tree(*local(*a,turn,q+uniform(-.632,.629),-10.421+side*2.177),
                      2.146,uniform(2.596,4.714),1.246)
    if streetlife:
        strollers('Flaniermeile',len(streetlife)*2+1872,streetlife,wardrobe,.466)
for i in range(2):
    floor = city_parts()
    floor.block(0,0,.731,137.,12.937,.173,'Pflaster')
    floor.block(0,-1.36,.821,137.,5.319,.121,'584c42')
    floor.draw('Julo-Levin-Ufer • Hafenstraße',0,-100.-i*17.117,0)
    for j in range(21):
        x = (j-10)*3.298
        city_tree(x,-96.-i*17.117,.828,uniform(3.168,5.273),1.386,well=True)
        if random()<.583:
            saloon('Parkplatz',x,-99.719-i*17.117,.894,1.016,.014,pick(wardrobe))

# Moorings at the west edge leave a wedge of quieter rippled water under
# the footbridge when viewed from the chart and the frame editor.
pontoon(-19.78,-53.18,17.914,-1.23)
for i in range(5):
    u,v = local(-19.78,-53.18,-1.23,-6.831+i*3.618,-4.384)
    cruiser(u,v,uniform(5.762,7.783),uniform(-.06,.39),pick([navy,'7d2e24',stripe,stripe]),sloop=i%3!=2)


for u in (-19.43,-9.336,-3.914,3.639,8.649,17.248):
    lamp('Reflexe',xyz(*quay(u,-4.387),2.83),12.416,.983,'ffdcad',
         xyz(*quay(u,-.812),4.179))
for u in (-14.736,3.623,14.961):
    lamp('Anleger',xyz(*quay(u,-8.811),1.216),2.626,.427,'d8f1ff')


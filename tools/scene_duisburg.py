"""Duisburg. Over the stairway on Heinrich-Hildebrand-Höhe to the Rhine.

A continuous tubular spine carries two flights and an inaccessible loop.
Coordinates are in miniature metres. The walk is about half life size; the
distant mills, bridges and skyline recede on separate terraces of the plain.
"""
from bisect import bisect_right
from math import atan2, floor, hypot, radians
from random import Random
from civic import lathe, rings, strollers
from city_districts import District, ridge
from hillside import aim_camera, foliage, key, moments

pitch = 12.479
sight = radians(pitch)
distance = focus*1.364
aim_camera(xyz(0,-distance*cos(sight),3.947+distance*sin(sight)),pitch,417)
water_level = -12.171

steel = 'Tragrohr'
tube = 'Feuerverzinkt'
silver = 'Edelstahl'
grate = 'Gitterrost'
light = 'Lichtband'
pale = 'Lichtreflex'
metal = 'Walzstahl'
chalk = 'Ruhrkies'
turf = 'Glatthafer'
trail = 'Halde'
bank = 'Niederrhein'
surface(steel,'5f6973',.462,.506,('31343f',(9,11,1.13),.003))
surface(tube,'8a8886',.471,.426,('3c434c',(9,11,1.11),.003))
surface(silver,'f4ebe0',.306,.423,('aaacb7',(11,11,1.17),.002),.548)
surface(grate,'a39b94',.485,.393,('656573',(19,18,7),.004),.164)
surface(light,'fff5cb',.23,.264,glow=5.269)
surface(pale,'fff1cf',.398,.383,glow=1.157)
surface(metal,'434346',.369,.515,('191f2b',(11,12,4),.003))
surface(chalk,'d9d3c6',.71,texture=('8d8275',(9,9,11),.019))
surface(turf,'a29f43',.88,texture=('486425',(.484,.611,.741),.083))
surface(trail,'e1c497',.82,texture=('95705c',(12,9,14),.034))
surface(bank,'88905b',.87,texture=('3c5638',(.74,.61,.94),.061))


def ease(t):
    u = max(0.,min(t,1.))
    return u*u*(3.-2.*u)


def ground_z(x,d):
    # A gently crowned plateau with a broad grass shoulder. The cutaway on
    # the north face lets us see across it to the flatter industrial plain.
    a = atan2(d-1.,x)
    r = hypot(x*.973,(d-1.)*(1.14 if d>1 else .861))
    rim = 9.841+1.063*sin(2*a)+.427*cos(5*a)
    gradient = 31.471+3.671*sin(3*a+.817)
    f = ease((r-rim)/gradient)
    ripple = (.189*cos(.461*x-.22*d)+.126*sin(.356*d+.139*x)+.061*sin(.819*x+.591*d))
    z = (water_level+.418)*f+ripple*4*f*(1.-f)
    station,dist = footpath(x,d)
    if station is not None:
        h = grade(station)
        if dist>1.071:
            # Blend opposite shoulders where a bend doubles back on itself.
            total = weight = 0.
            for i,u,v,*_ in sections.get((floor(x/5.),floor(d/5.)),()):
                w = max(0.,4.483**2-(x-u)**2-(d-v)**2)**3
                if w:
                    total += w*grade(i)
                    weight += w
            if weight:
                h += (total/weight-h)*ease((dist-1.071)/1.076)
        z += (h-z)*ease((4.415-dist)/3.608)
    return z


def landscape():
    group('06  •  Heinrich-Hildebrand-Höhe')
    grid_mesh('Sloping meadow',238,271,
              lambda i,j:xyz(i*.427-50.813,j*.438-64.112,
                             ground_z(i*.427-50.813,j*.438-64.112)),turf)


def rhine():
    group('08  •  Rhein')
    def edge(x):
        return 59.331+3.257*sin(.097*x+.661)+.923*sin(.211*x)
    def far(x):
        return 78.349+2.391*sin(.095*x+.183)+1.317*sin(.261*x)
    def stream(i,j):
        x = i*.347-56.214
        d = edge(x)-.273+(far(x)+.568-edge(x))*j/101
        wave = .021*sin(x*.713+d*3.315)+.014*sin(6.06*d-.321*x)*cos(.347*x+.116*d)
        return xyz(x,d,water_level+wave)
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .015
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .164
    grid_mesh('Inlet',324,101,stream,'Fjord')
    for sign in (-1,1):
        def shore(i,j):
            x = i*.422-56.126
            f = j/19
            a,b = (54.586,edge(x)+.091) if sign<0 else (far(x)-.077,97.816)
            depth = ((1.-f) if sign<0 else f)*(b-a)
            z = water_level-.246+.664*ease(depth/.782)
            return xyz(x,a+(b-a)*f,z)
        grid_mesh('Shore turf',266,19,shore,bank)
    ridge('Rheinaue',641,112.364,-11.691,.634,.779,
          ('55625a','827457'),trees=142)


def draw(b,label):
    return b.draw(label,0,0,0)


def panel(b,pts,m):
    b.add(pts,[tuple(range(len(pts)))],m)


def strip(b,rows,m):
    b.add([p for row in rows for p in row],
          [(i,i+2,i+3,i+1) for i in range(0,2*len(rows)-2,2)],m)


# One entrance and two approaches. Keep the inner and outer crossings
# separate in depth, so that the view through the loop opens up on turns.
short_flight = (
    (3.817,-6.082,0.487),
    (5.421,-6.144,0.68),
    (8.563,-4.572,1.586),
    (10.518,-1.49,2.671),
    (10.534,1.749,3.933),
    (8.673,4.412,4.727),
    (6.497,4.767,4.733),
    (4.192,2.836,4.246),
    (1.375,0.168,4.621),
    (-0.519,-0.608,5.593))
loop = (
    (-0.519,-0.608,5.593),
    (-1.437,-0.458,6.729),
    (-1.677,-0.17,7.754),
    (-1.179,0.294,9.377),
    (-0.074,0.772,10.281),
    (1.335,1.182,10.612),
    (2.682,1.684,10.283),
    (3.771,2.078,9.371),
    (4.217,2.413,7.893),
    (4.072,2.694,6.863),
    (2.922,2.819,5.81))
long_flight = (
    (2.922,2.819,5.81),
    (-0.236,2.839,4.597),
    (-4.133,2.666,3.018),
    (-7.226,4.957,1.93),
    (-8.028,8.463,1.284),
    (-5.314,10.559,1.037),
    (-0.617,10.668,0.338),
    (3.661,10.636,0.559),
    (5.314,9.343,0.992),
    (5.377,7.497,1.519),
    (3.156,6.272,2.287),
    (-1.784,6.967,3.539),
    (-5.686,6.132,4.991),
    (-9.671,2.779,4.731),
    (-10.473,-1.197,3.994),
    (-9.126,-4.511,3.307),
    (-5.998,-6.567,2.118),
    (-2.245,-6.917,1.343),
    (1.487,-6.36,0.648),
    (3.817,-6.082,0.487))


def resample(knots,count,*,closed=False):
    """Hermite spline with distance-weighted tangents, sampled by arc length."""
    points = [Vector(p) for p in knots]
    if closed:
        points = [points[-2]]+points+[points[1]]
    else:
        points = [2*points[0]-points[1]]+points+[2*points[-1]-points[-2]]
    fine = []
    for i in range(1,len(points)-2):
        a,b,c,d = points[i-1:i+3]
        length = (c-b).length
        m = (c-a)*length/(length+(b-a).length)
        n = (d-b)*length/(length+(d-c).length)
        for j in range(44):
            t = j/44
            fine.append(b+(c-b)*ease(t)+(m*(1.-t)-n*t)*t*(1.-t))
    fine.append(points[-2])
    distance = [0.]
    for a,b in zip(fine,fine[1:]):
        distance.append(distance[-1]+(b-a).length)
    curve = []
    for i in range(count):
        s = distance[-1]*i/count
        j = bisect_right(distance,s)-1
        t = (s-distance[j])/(distance[j+1]-distance[j])
        curve.append(fine[j].lerp(fine[j+1],t))
    return curve+[fine[-1]]


def frames():
    curve = resample(short_flight+loop[1:]+long_flight[1:],349,closed=True)
    # The horizontal normal becomes ambiguous at the apex and on the
    # vertical returns. Carry the across-track axis through the inversion.
    result = []
    across = Vector((0,-1,0))
    for i,p in enumerate(curve[:-1]):
        tangent = (curve[i+1]-curve[i-1 if i else -2]).normalized()
        side = up.cross(tangent).normalized()
        weight = ease((p.z-5.471)/1.139)
        s = side.lerp(across,weight)
        side = (s-tangent*s.dot(tangent)).normalized()
        vertical = tangent.cross(side)
        result.append((p,tangent,side,vertical))
    return result+[result[0]]


def rail(b,rows,offset,height,r,m,n):
    sections = []
    for p,t,s,v in rows:
        center = p+s*offset+v*height
        sections.append([center+(s*cos(i*pi*2/n)+v*sin(i*pi*2/n))*r for i in range(n)])
    rings(b,sections,m,False)


def grate_run(b,rows):
    """Real horizontal grating on the steps, curving through the closed loop."""
    for i,((p,t,s,v),(q,u,w,h)) in enumerate(zip(rows,rows[1:])):
        # Offset the horizontal step centre from the sloping support.
        a,z = p.copy(),q.copy()
        mid = p.lerp(q,.5)
        if mid.z<5.761:
            a.z = z.z = mid.z
        b.tube(mid-up*.084 if mid.z<5.761 else mid-v*.086,
               mid+v*.013,.056,tube,.097,n=5)
        edge = (s+w).normalized()*.326
        b.tube(mid-edge,mid+edge,.049,steel,n=5)
        def ends(side):
            start = a+side*s*.316+t*.008
            end = z+side*w*.316-u*.008
            return (start,end)
        x,y = ends(-1)
        j,k = ends(1)
        # Trapezoidal footplates follow the inside and outside radii.
        pts = [x,y,k,j]
        b.add(pts+[c-v*.036 for c in pts],[(0,1,2,3),(7,6,5,4),
              (0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],grate)
        for side in (-1,1):
            if i in (0,348) and side<0:
                continue
            for fraction in (0.,.5):
                o = p.lerp(q,fraction)
                r = s.lerp(w,fraction).normalized()
                f = v.lerp(h,fraction).normalized()
                base = o+r*side*.302
                # Flat plate posts, with a stronger rail at every third bay.
                width = .021 if i%3==0 and fraction==0 else .013
                b.tube(base-f*.073,base+f*.604,width,silver,n=4)


def supports(b,rows):
    # Keep the footings independent of the walking surface. The varying
    # thickness of the grassy shoulder is visible from both return curves.
    for i in (4,24,43,62,79,139,157,174,195,214,231,247,264,281,298,318,340):
        p,t,s,v = rows[i]
        x,d,z = p-v*.104
        h = ground_z(x,d)
        lathe(b,x,d,[(h-.423,.297),(h+.061,.274),(h+.126,.214)],chalk,10)
        b.vertical(x,d,h+.125,h+.157,.211,metal,n=10)
        b.vertical(x,d,h+.143,z,.102,steel,n=10)
        b.vertical(x,d,z-.206,z,.12,tube,n=10)
        for j in range(6):
            a = j*pi/3
            b.vertical(x+.162*cos(a),d+.162*sin(a),h+.144,h+.19,.023,metal,n=5)


def sculpture():
    group('07  •  Tiger & Turtle')
    b = city_parts()
    rows = frames()
    rail(b,rows,0,-.123,.102,steel,10)
    for side in (-1,1):
        rail(b,rows,.309*side,-.01,.036,tube,5)
        walk = rows if side>0 else rows[1:-1]
        rail(b,walk,.304*side,.597,.032,pale,6)
        rail(b,walk,.305*side,.563,.024,light,6)
    grate_run(b,rows)
    draw(b,'Magic Mountain • Geländer')
    b = city_parts()
    supports(b,rows)
    draw(b,'Magic Mountain • Stützen')


def landing():
    """The front handrail splits around a short flight up to the grating."""
    b = city_parts()
    p = Vector(short_flight[0])
    b.block(0,-.379,.437,.622,.186,.103,grate)
    for j in range(5):
        h = .482-.097*j
        b.block(0,-.514-.211*j,.5*h,.658,.218,h,tube)
        b.block(0,-.523-.211*j,h,.686,.237,.039,grate)
    for s in (-1,1):
        x = s*.317
        b.tube((x,-.286,.503),(x,-.286,1.103),.029,silver,n=5)
        b.tube((x,-.27,1.103),(x,-.571,1.103),.036,pale,n=6)
        b.tube((x,-.567,1.103),(x,-1.457,.691),.036,pale,n=6)
        for j in range(9):
            y = -.562-.109*j
            b.vertical(x,y,.376-.098*(j//2),1.089-.049*j,.017,silver,n=5)
    b.draw('Magic Mountain • Aufgang',*p.xy,0.)
    # The two fences at the foot of the loop stand across the path.
    b = city_parts()
    rows = frames()
    for i in (82,131):
        p,t,s,v = rows[i]
        for j in range(7):
            q = p+s*.098*(j-3)
            b.tube(q-v*.026,q+v*.699,.02,metal,n=5)
        for y in (.084,.672):
            b.tube(p-s*.322+v*y,p+s*.322+v*y,.03,silver,n=5)
    draw(b,'Magic Mountain • Sperren')


path_knots = ((3.817,-7.371),(3.796,-8.917),(4.216,-10.174),(4.033,-11.679),
              (2.326,-13.476),(-1.642,-15.917),(-2.941,-17.812),(-2.121,-19.711),
              (.613,-20.921),(7.314,-22.144),(10.167,-23.626),(10.591,-25.678),
              (8.917,-27.296),(4.174,-28.934),(-4.337,-30.317),(-13.237,-31.196),
              (-18.316,-33.22),(-19.191,-36.19),(-16.127,-39.23),(-9.231,-41.347),
              (1.177,-43.244),(12.713,-45.916),(23.612,-49.661),(37.821,-53.18))
centerline = resample(path_knots,442)


def footpath_index():
    # Each cell sees just the portion of the footpath that crosses it
    # and the nearby shoulders. Reuse the index for planting clearance.
    cells = {}
    for i,(p,q) in enumerate(zip(centerline,centerline[1:])):
        x,d = p
        dx,dd = q-p
        k,l = floor(x/5.),floor(d/5.)
        for a in range(k-1,k+2):
            for c in range(l-1,l+2):
                cells.setdefault((a,c),[]).append((i,x,d,dx,dd,1./(dx*dx+dd*dd)))
    return cells


sections = footpath_index()


def footpath(x,d):
    station,best = None,4.415**2
    for i,u,v,dx,dd,inverse in sections.get((floor(x/5.),floor(d/5.)),()):
        a,b = x-u,d-v
        t = max(0.,min(1.,(a*dx+b*dd)*inverse))
        dist = (a-t*dx)**2+(b-t*dd)**2
        if dist<best:
            station,best = i+t,dist
    return station,sqrt(best)


def grade(s):
    # Cut the path into the mound. Limit the climb on each switchback,
    # leaving a level verge on both sides before the hillside steepens.
    profile = ((0.,.0),(10.,-.025),(33.,-.576),(72.,-2.237),
               (100.,-3.717),(133.,-5.313),(174.,-6.458),(213.,-8.191),
               (249.,-9.852),(311.,-10.874),(350.,water_level+.418))
    for (a,h),(b,z) in zip(profile,profile[1:]):
        if s<=b:
            return h+(z-h)*(s-a)/(b-a)
    return water_level+.418


def path_frame(points,i):
    p = points[i]
    t = (points[min(len(points)-1,i+1)]-points[max(0,i-1)]).normalized()
    return p,Vector((-t.y,t.x))


def on_trail(i,offset):
    p,n = path_frame(centerline,i)
    x,d = p+n*offset
    return Vector((x,d,ground_z(x,d)))


def trails():
    group('09  •  Angerpark')
    b = city_parts()
    r = Random(439)
    for k in range(3):
        w = (.856,.784,.711)[k]
        bounds = []
        for i in range(len(centerline)):
            offset = w+r.uniform(-.023,.021)
            bounds.append([on_trail(i,s*offset)+up*(.021+.009*k) for s in (-1,1)])
        strip(b,bounds,(bank,chalk,trail)[k])
    for i in range(1,len(centerline),2):
        for s in (-1,1):
            x,d,z = on_trail(i,s*.765)
            b.block(x,d,z+.026,.077,.077,.049,chalk)
    draw(b,'Ground cover • Wanderweg')
    b = city_parts()
    for side,start,stop in ((-1,3,73),(1,3,59),(1,76,132),(-1,138,246),
                            (1,162,318),(-1,316,420)):
        last = None
        for i in range(start,stop,5):
            p = on_trail(i,side*.821)
            b.tube(p-up*.097,p+up*.548,.037,tube,n=6)
            b.tube(p+up*.519,p+up*.596,.038,'iron',.027,n=5)
            if last is not None:
                for z in (.232,.489):
                    b.tube(last+up*z,p+up*z,.018,metal,n=5)
            last = p
    draw(b,'Angerpark • Geländer')


vermillion = 'Rostrot'
white = 'Kreide'
safety = 'Positionslicht'
road = 'Fahrbahn'
hull = 'Hafenschwarz'
navy = 'Rheinschiff'
surface(vermillion,'dd4c2a',.461,.337,('982729',(9,13,9),.003))
surface(white,'fcf7de',.361,.269,('c3cbd7',(6,11,7),.002))
surface(safety,'ff521e',.358,.191,glow=4.458)
surface(road,'6c6e78',.716,texture=('252937',(2.1,8,13),.004))
surface(hull,'3f434a',.479,.46,('1c2229',(8,.871,4),.006))
surface(navy,'284d74',.39,.433,('0e2358',(8,.877,4),.004))
hochfeld = District('Brücke der Solidarität',31,.186)
a40 = District('Neuenkamp • Schrägseile',706,.327)
river = District('Rheinschifffahrt',130,.224)


def approaches(b,span,width,top,finish,seed):
    """A deck with abutments, gently sloping ramps and safety rails."""
    w = span*.5
    b.block(0,0,top-.163,span,width,.326,finish)
    b.block(0,0,top+.023,span,width-.047,.066,road)
    for i in range(44):
        x = ((i+.5)/44-.5)*span
        for s in (-1,1):
            b.block(x,width*.134*s,top+.059,span*.014,.028,.016,white)
    for sign in (-1,1):
        y = width*.488*sign
        b.block(0,y,top-.027,span,.081,.119,finish)
        b.block(0,y,top+.153,span,.047,.051,white)
        for j in range(13):
            x = span*((j+.5)/13-.5)
            b.vertical(x,y,top,top+.594,.021,tube,n=5)
            b.block(x,y-sign*.076,top+.606,.129,.217,.041,light)
        x = sign*w
        b.block(x,0,(top-1.216)*.5,.711,width+.347,top+1.019,chalk)
        b.block(x,0,top-.389,.804,width+.464,.297,finish)
        width2 = width*.5
        limit = x+sign*10.411
        ramp = [(u,d,z) for d in (-width2,width2)
                for u,z in ((x,-.312),(limit,-.312),(limit,.441),(x,top))]
        faces = [(0,1,2,3),(7,6,5,4),(3,2,6,7),(1,5,6,2)]
        b.add(ramp,faces if sign>0 else [f[::-1] for f in faces],chalk)
        panel(b,[(u,y,z+.014) for u,y,z in (ramp[3],ramp[2],ramp[6],ramp[7])][::sign],road)
        for t in (-1,1):
            y = t*width2
            b.tube((x,y,top+.034),(limit,y,.477),.084,finish,n=5)
    r = Random(seed)
    for side in (-1,1):
        for i in range(7):
            x = span*((i+r.uniform(.241,.739))/7-.5)
            y = width*.319*side
            b.block(x,y,top+.139,.476,.212,.139,r.choice((white,metal,vermillion,navy)))
            b.block(x,y,top+.228,.268,.198,.077,'cool')
            b.block(x+side*.239,y,top+.121,.035,.184,.047,'opal')


def bridges():
    group('10  •  Rheinbrücken')
    # A pair of tied arches with the characteristic upper cross-bracing.
    b = city_parts()
    span,w,h = 30.317,1.477,1.736
    approaches(b,span,w,h,vermillion,340)
    def arch(t,side):
        return (span*(t-.5),side*.477*w,h+.234+17.721*t*(1.-t))
    for s in (-1,1):
        for i in range(36):
            q,p = arch(i/36,s),arch((i+1)/36,s)
            b.tube(q,p,.129,vermillion,n=7)
            if i and i%2==0:
                b.vertical(q[0],q[1],h+.019,q[2],.047,vermillion,n=5)
                if s>0:
                    b.tube(q,arch(i/36,-1),.071,vermillion,n=5)
            if i%2==0:
                b.tube(q,arch((i+2)/36,-s),.046,vermillion,n=4)
        b.block(span*.5*s,0,h+.131,.467,w+.26,.387,vermillion)
    hochfeld.finish(b,-13.097,67.619,water_level,1.086)
    # A second crossing, offset upstream. Tapered pylons carry an array
    # of close-set stays, attached along the centreline of the roadway.
    b = city_parts()
    span,w,h = 31.876,2.431,2.074
    approaches(b,span,w,h,'zinc',217)
    for sign in (-1,1):
        x = sign*span*.364
        for side in (-1,1):
            y = side*.724
            b.vertical(x,y,-1.,h-.076,.294,chalk,.218,n=8)
            rings(b,[[(x+u*a,y+v*k,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                     for z,a,k in ((h-.479,.198,.223),(h+1.697,.197,.176),
                                   (h+6.214,.157,.13),(h+7.127,.143,.13))],white)
            b.vertical(x,y,h+7.111,h+7.253,.09,safety,n=6)
            for i in range(12):
                t = i/11
                z = h+4.291+2.619*t
                b.tube((x,y,z),(x-sign*(1.931+9.377*t),y,h+.144),.031,white,n=4)
                b.tube((x,y,z),(x+sign*(.739+3.596*t),y,h+.137),.026,white,n=4)
        b.block(x,0,h+2.264,.273,1.517,.174,white)
        b.block(x,0,h+6.974,.301,1.517,.226,white)
    a40.finish(b,-19.861,67.067,water_level,.982)


def barge(x,d,a,k,seed):
    """A long low loaded lighter, with its wheelhouse at the stern."""
    r = Random(seed)
    b = city_parts()
    outline = [(-4.917,-.341),(-4.427,-.597),(3.924,-.61),(4.727,-.492),
               (5.183,-.26),(5.183,.26),(4.727,.492),(3.924,.61),
               (-4.427,.597),(-4.917,.341)]
    def boat(a,c,lo,hi,m):
        rings(b,[[(u*k*t,v*k*t,z*k) for u,v in outline] for z,t in ((lo,a),(hi,c))],m)
    boat(.88,1.,-.244,.087,vermillion)
    boat(1.,1.017,.087,.348,navy)
    boat(1.018,1.,.348,.396,white)
    b.block(0,0,.416*k,7.478*k,1.126*k,.083*k,hull)
    shade = (vermillion,'bottle','blue','ochre',white,'terracotta')
    for row in (-1,1):
        for i in range(6):
            y = row*.269
            for j in range(1+(r.random()<.46)):
                u = (i-2.5)*1.216+.369
                b.block(u*k,y*k,(.672+j*.423)*k,1.169*k,.526*k,.412*k,r.choice(shade))
    for lo,hi,u,w,dep,m in ((.397,.714,-3.98,1.087,.939,white),
                            (.714,.861,-4.227,.621,.734,'cool'),
                            (.862,.936,-4.227,.761,.824,white)):
        b.block(u*k,0,k*(lo+hi)*.5,k*w,k*dep,k*(hi-lo),m)
    b.vertical(-4.219*k,0,.912*k,1.379*k,.022*k,steel,n=5)
    b.vertical(-4.219*k,0,1.364*k,1.441*k,.053*k,light,n=6)
    for sign in (-1,1):
        b.block(4.937*k,sign*.247*k,.477*k,.117*k,.081*k,.113*k,'opal')
    river.finish(b,x,d,water_level,a)


def barges():
    barge(11.873,70.171,.099,.779,624)
    barge(-25.649,73.171,-2.937,.736,981)
    barge(30.747,65.785,3.036,.881,349)


plateau = water_level+.418
horizon = District('Niederrhein • Stadt',172,.573)
port = District('Rheinhausen • Kai',261,.263)
mill = District('Hüttenheim • Werk',259,.194)
outer = District('Wanheimerort',302,.243)
rust = 'Konverter'
housing = 'Werksblech'
paint = 'Hafengrau'
boiler = 'Ofen'
surface(rust,'ad6943',.608,.212,('683d2e',(8,11,1.41),.007))
surface(housing,'a7b4c3',.72,.092,('505d6f',(8,9,.726),.009))
surface(paint,'637a8c',.549,.338,('30434d',(11,7,.824),.006))
surface(boiler,'ff963d',.346,.163,glow=3.889)


def chimney(b,x,d,h,r,material):
    """Tall smokestacks with ladder platforms and red aviation bands."""
    lathe(b,x,d,[(-.047,r*1.321),(.194*h,r*1.148),(.671*h,r*.902)],material,10)
    for j in range(5):
        a,bottom = .671+.0658*j,r*(.902-.023*j)
        b.vertical(x,d,a*h,(a+.0659)*h,bottom,vermillion if j%2==0 else white,
                   bottom-r*.023,n=10)
    b.vertical(x,d,h-.044,h+.069,r*.884,metal,n=10)
    for k in (.377,.648,.968):
        b.vertical(x,d,h*k-.063,h*k,r*1.471,metal,n=10)
        b.vertical(x,d,h*k,h*k+.088,r*1.218,paint,n=10)
    b.vertical(x+r*.717,d-.037,h+.036,h+.183,.053,safety,n=6)


def workshed(b,x,d,w,dep,h,m):
    b.block(x,d,h*.5-.028,w,dep,h+.056,m)
    b.block(x,d,h,w+.079,dep+.062,.138,metal)
    for s in (-1,1):
        b.block(x,d+s*dep*.5,h*.651,w,.047,.376,'cool')
        for i in range(9):
            u = x+w*(i/8-.5)
            b.block(u,d+s*dep*.5,h*.467,.071,.106,h*.934,housing)
            if i%4==1:
                b.block(u+w*.061,d+s*(dep*.5+.029),h*.647,w*.067,.044,.277,boiler)
    for j in range(7):
        u = x+w*((j+.5)/7-.5)
        p = [(u+q*w/14,d+v*dep*.5,h+z)
             for v in (-1,1) for q,z in ((-1,0),(1,0),(.427,.334))]
        b.add(p,[(0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2)],paint)
    b.block(x+w*.181,d-dep*.5-.02,.491,w*.266,.148,.974,paint)
    b.block(x+w*.181,d-dep*.5-.116,.976,w*.304,.236,.131,housing)


def storage_tanks(b,x,d,n,m,seed):
    r = Random(seed)
    for i in range(n):
        u = x+(i-(n-1)*.5)*1.275
        h = r.uniform(1.77,2.813)
        lathe(b,u,d,[(-.071,.579),(.091,.596),(h,.591)],m,12)
        lathe(b,u,d,[(h,.624),(h+.266,.151),(h+.333,.116)],metal,12)
        for z in (.293,h*.671,h-.121):
            b.vertical(u,d,z-.022,z+.019,.614,paint,n=12)
        b.vertical(u-.33,d-.517,.023,h+.123,.047,tube,n=5)
        b.vertical(u-.209,d-.561,.023,h+.123,.047,tube,n=5)


def furnace(x,d,a):
    """Open blast furnace frame, inclined conveyor and a battery of stoves."""
    b = city_parts()
    for sx in (-1,1):
        for sy in (-1,1):
            u,v = sx*1.476,sy
            b.vertical(u,v,-.041,5.681,.126,rust,n=6)
            for i in range(4):
                z = 1.217*i
                b.tube((u,v,z+.13),(0,v,z+1.289),.062,metal,n=4)
                b.tube((u,v,z+1.29),(0,v,z+.134),.067,rust,n=4)
                if sx>0:
                    b.block(0,v,z+.125,3.414,.191,.191,vermillion if i==3 else rust)
    lathe(b,0,0,[(.094,.84),(1.447,1.058),(3.338,.938),
                 (4.711,.613),(5.517,.471),(5.683,.421)],rust,12)
    for i in range(5):
        z = .218+1.214*i
        b.block(0,0,z,3.611,2.671,.096,paint)
        b.block(.671,-1.169,z+.144,1.477,.061,.076,boiler)
    b.block(0,.187,5.747,2.338,2.11,.691,housing)
    b.block(0,.187,6.083,2.437,2.259,.096,metal)
    b.block(.197,-.846,5.784,1.515,.071,.341,'cool')
    b.vertical(-.46,.168,5.861,6.634,.083,metal,n=6)
    b.vertical(-.46,.168,6.612,6.711,.071,safety,n=5)
    for i in range(3):
        u = 2.364+i*.991
        lathe(b,u,.576,[(-.091,.327),(.103,.427),(3.674,.422),
                        (3.861,.389),(4.067,.167)],rust if i<2 else paint,9)
        b.vertical(u,.576,3.122,3.199,.462,housing,n=9)
        b.tube((u,.576,3.943),(u,.576,4.519),.131,tube,n=5)
    b.tube((.607,.576,4.519),(4.361,.576,4.519),.163,metal,n=7)
    for s in (-1,1):
        v = s*.343
        b.tube((-5.693,v,1.127),(-.43,v,5.311),.167,rust,n=5)
        b.tube((-5.693,v,1.572),(-.43,v,5.756),.061,housing,n=5)
        for j in range(13):
            b.vertical(-5.693+.39*j,v,1.129+.31*j,1.572+.31*j,.034,metal,n=4)
    b.block(-5.623,0,.517,1.121,1.364,1.111,housing)
    mill.finish(b,x,d,plateau,a)


def factory_rows():
    group('11  •  Hüttenwerke')
    b = city_parts()
    for x,d,h,r in ((10.861,88.317,7.164,.313),(12.334,89.312,5.973,.274),
                   (19.487,92.374,8.156,.419),(29.611,91.021,6.074,.237),
                   (37.182,86.677,8.043,.336),(39.432,85.221,6.368,.277),
                   (-33.532,92.318,7.061,.312),(-27.639,92.341,4.634,.231)):
        chimney(b,x,d,h,r,rust if x<19 else paint)
    mill.finish(b,0,0,plateau)
    furnace(20.36,87.232,-.089)
    furnace(-35.624,86.811,.276)
    b = city_parts()
    workshed(b,10.217,84.316,6.638,3.034,2.311,'brick')
    workshed(b,22.233,82.853,7.261,2.831,1.933,'redbrick')
    workshed(b,-24.491,85.223,7.153,3.214,2.123,'brick')
    workshed(b,37.671,90.217,9.496,3.434,1.739,'brick')
    storage_tanks(b,15.812,82.771,3,chalk,723)
    storage_tanks(b,28.917,86.466,5,housing,617)
    storage_tanks(b,-17.617,81.904,4,paint,817)
    storage_tanks(b,-27.311,89.326,6,chalk,117)
    port.finish(b,0,0,plateau)
    b = city_parts()
    for y in (82.118,83.006):
        b.tube((26.221,y,1.424),(37.727,y,1.424),.152,housing,n=8)
        for i in range(9):
            u = 26.277+1.423*i
            b.vertical(u,y,0.,1.329,.087,paint,n=5)
            b.tube((u-.037,y,1.424),(u+.037,y,1.424),.181,metal,n=8)
    for j in range(4):
        b.block(32.121,85.401-j*.612,.144,8.633,.574,.32,rust)
    port.finish(b,0,0,plateau)


def collector(d,width,*,x0=0.,w=96.):
    """The ramps join ordinary streets behind the bank-side avenue."""
    b = city_parts()
    b.block(0,0,.018,w,width,.034,road)
    for s in (-1,1):
        b.block(0,s*width*.489,.039,w,.044,.009,chalk)
    count = round(w/.82)
    for i in range(count):
        b.block(w*((i+.5)/count-.5),0,.036,.374,.031,.009,chalk)
    b.draw('Ground cover • Zubringer',x0,d,plateau)
    b = city_parts()
    count = round(w/4.)
    for i in range(count):
        x = x0+w*((i+.5)/count-.5)
        if -36<x<-21 or -8<x<1.63:
            continue
        for s in (-1,1):
            y = s*.48*width
            b.vertical(x,y,0.,.811,.027,tube,n=5)
            b.block(x,y-s*.097,.814,.112,.261,.051,light)
            if (i+s)%3!=0:
                continue
            b.block(x+.734,y*.506,.121,.624,.254,.171,('amber',white,paint)[i%3])
            b.block(x+.711,y*.506,.227,.342,.223,.106,'cool')
            b.block(x+.737+s*.299,y*.506,.161,.044,.214,.054,'opal')
    outer.finish(b,0,d,plateau)


walls = ('brick','redbrick','brick','cream','white','stone',
         'terracotta','ochre','stone','redbrick','rose','white')
roofs = ('slate','tile','slate','redtile','tile','zinc')


def street(region,seed,y,x0,x1,size):
    """Detached groups of brick tenements, roll-front works and flat roofs."""
    r = Random(seed)
    x = x0+.081
    while x+1.217*size<x1:
        width = min(x1-x,r.uniform(1.451,3.147)*size)
        depth = r.uniform(1.164,1.649)*size
        stories = r.choice((2,3,3,4))
        h = stories*r.uniform(.468,.671)*size
        m = r.choice(walls)
        roof = r.choice(roofs)
        style = r.choice(('gable','hip','gable','flat','flat','front'))
        region.house(x+width*.5,y+r.uniform(-.137,.143),plateau-.031,width,depth,h,
                     stories,m,roof,r.uniform(-.119,.123),
                     style=style,rise=.517*size,bays=max(2,round(width/(size*.627))),
                     chimneys=r.randrange(2))
        x += width+r.choice((.276,.336,.356,.751,1.414))*size


def offices(region,seed,x,d,h,w,depth,m,angle):
    b = city_parts()
    r = Random(seed)
    b.block(0,0,h*.5-.028,w,depth,h+.052,m)
    b.block(0,0,h,w+.114,depth+.076,.111,chalk)
    b.block(.071,.236,h+.18,.476,.513,.299,metal)
    floors,bays = round(h/.512),round(w/.518)
    for j in range(floors):
        z = h*((j+.537)/floors)
        b.block(0,-depth*.5,z,w,.063,.266,'cool')
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            if r.random()<.347:
                b.block(u,-depth*.5-.026,z,w*.873/bays,.046,.204,r.choice(('amber','honey')))
            b.block(u-w*.5/bays,-depth*.5-.033,z,.079,.077,.34,m)
        b.block(w*.5,0,z,.103,depth,.239,paint)
    region.finish(b,x,d,plateau,angle)


def districts():
    group('12  •  Stadt am Strom')
    collector(44.263,2.473)
    collector(89.671,2.046,x0=-4.322,w=22.9)
    for j,(region,y,k,runs) in enumerate((
        (horizon,96.493,.913,((-55.26,-48.314),(-48.,48.),(48.299,55.063))),
        (horizon,94.131,.938,((-55.26,-48.314),(-48.,48.),(48.299,55.063))),
        (horizon,91.961,.834,((-47.,-34.9),(-32.1,-29.),(-26.,-23.),(-20.,6.),
                             (9.,17.9),(21.,26.),(31.,32.3),(43.,47.))),
        (port,87.181,.911,((-46.,-43.),(-20.1,-17.),(-15.,-9.111),(.484,6.),
                          (26.,27.),(41.,46.))),
        (port,84.027,.864,((-46.,-43.),(-19.9,-14.),(-11.,-10.74),(-1.,5.687),
                          (40.,46.))),
        (port,81.324,.793,((-35.,-27.471),)),
        (outer,54.146,.971,((-46.,-31.),(-26.,-21.),(-16.,-11.81),
                            (-8.837,-1.),(7.11,12.),(18.,37.))),
        (outer,51.687,.976,((-46.,-32.),(-28.,-22.),(-15.,-11.717),
                            (-8.4,4.724),(7.325,15.),(23.412,44.))),
        (outer,48.836,1.,((-46.,-34.),(-29.,-23.41),(-18.,-9.8),
                        (-8.,11.98),(18.658,23.732),(27.,45.))),
        (outer,41.323,1.167,((-46.,-29.),(-23.,-17.),(-13.,15.),
                            (18.,22.),(29.,44.))))):
        for i,(left,right) in enumerate(runs):
            street(region,71+349*j+i*13,y,left,right,k)
    for i,(x,d,h,w,dep,m) in enumerate((
            (-21.487,91.982,4.378,1.546,1.226,'redbrick'),
            (7.483,91.878,4.167,1.667,1.288,'white'),
            (27.227,91.763,3.876,1.353,1.341,housing),
            (-16.119,87.174,3.316,1.276,1.213,'stone'),
            (15.031,49.329,3.716,2.341,1.576,'brick'),
            (-10.317,53.844,2.971,1.714,1.451,'redbrick'))):
        offices(port if d>60. else outer,51+i,x,d,h,w,dep,m,-.173)
    b = city_parts()
    workshed(b,-39.27,56.071,6.151,2.167,1.789,'brick')
    workshed(b,17.219,52.247,3.338,1.926,1.771,'brick')
    workshed(b,24.417,56.637,7.134,2.129,1.511,'stone')
    outer.finish(b,0,0,plateau)


bark = 'Rindenhaut'
surface(bark,'775946',.781,texture=('322b24',(11,7,.684),.021))
palette = {
    'oak': ('1c3320','28411d','495f1c','698927','b8b532'),
    'aspen': ('324220','546b24','739037','a3bb3d','d1c742'),
    'alder': ('263d2b','345039','53682f','799635','a5b045'),
    'river': ('283f31','354938','596736','758143','98934c'),
    'far': ('494f48','4e6151','5f7052','848551','9b955a'),
    'broom': ('455626','5a6b21','7e8526','b7bf46','efe041'),
    'grass': ('496225','768024','929d36','c0ad47','d6bf55'),
    'straw': ('816530','94843c','a7913a','ccbd72','e6cc84'),
    'sun': ('9b4e0e','e77f20','f9a50c','ffcf27','ffec7c'),
    'bell': ('523b73','644a7b','9260bc','bb77d4','d597dd'),
    'poppy': ('a23520','c13a2a','de4526','f66b38','ff8849'),
    'daisy': ('ac987e','e4ccad','ffedce','fffaee','fffee7')}
for values in palette.values():
    for tint in values:
        foliage('Anger '+tint,tint)


def shade(family,i):
    return 'Anger '+palette[family][i]


def crown(b,p,w,h,kind,r,detail):
    """A faceted core with loose tips and a few translucent leaves at its edge."""
    rows = []
    tint = r.choice((0,1,1,2))
    for j,(z,t) in enumerate(((-.891,.463),(-.139,1.),(.529,.848),(.974,.376))):
        row = []
        for i in range(7):
            a = (i+.479*j)*2*pi/7
            ray = w*t*r.uniform(.844,1.197)
            row.append(p+Vector((ray*cos(a),ray*sin(a),h*(z+r.uniform(-.107,.131)))))
        rows.append(row)
    rings(b,rows,shade(kind,tint))
    effort = (9,23,69,107)[detail]
    for j in range(effort):
        a = 2.399*j+r.uniform(-.223,.307)
        z = r.uniform(-.966,1.)
        t = sqrt(1.-z*z)
        q = Vector((w*t*cos(a),w*t*sin(a),h*z))
        mid = p+q*.861+up*h*.116
        side = Vector((-.287*w*sin(a),.287*w*cos(a),.1*h*cos(a*2.)))
        ray = p+q*r.uniform(1.,1.293)
        k = r.choice((0,1,1,2,2,3)) if z<.174 else r.choice((1,2,2,3,3,4))
        panel(b,[p+q*.371,mid-side,ray,mid+side],shade(kind,k))


near_leaves = District('Hafen • Uferallee',73,.112)
far_leaves = District('Stadt • Uferallee',62,.222)


def tree(x,d,h,kind,detail):
    r = Random(round(x*417+d*431+h*159))
    b,c = city_parts(),city_parts()
    z = ground_z(x,d)
    slender = kind=='aspen'
    spread = .186 if slender else .303
    root = Vector((0,0,-.036*h))
    p = Vector((h*r.uniform(-.046,.057),h*r.uniform(-.052,.061),h*.383))
    b.tube(root,p,h*.041,bark,h*.024,n=7)
    count = (7,9,13,19)[detail]
    for j in range(count):
        a = 2.399*j+r.uniform(-.198,.176)
        f = j/(count-1)
        extent = h*spread*(.799+.167*sin(pi*f)-.644*f**3)
        extent *= r.uniform(.586,1.089)
        q = Vector((cos(a)*extent,sin(a)*extent,h*(.496+.414*f)))
        base = p.lerp(root,r.uniform(.013,.112))
        if detail>1:
            fork = base.lerp(q,.617)-up*(.057*h)
            c.tube(base,fork,h*.014,bark,h*.009,n=5)
            c.tube(fork,q,h*.009,bark,h*.004,n=4)
            if j%3==1:
                extra = q+Vector((h*.131*cos(a),h*.131*sin(a),h*.106))
                c.tube(fork,extra,h*.008,bark,h*.003,n=4)
                crown(c,extra,h*.109,h*.117,kind,r,detail-1)
        else:
            c.tube(base,q,h*.012,bark,h*.005,n=4)
        tw = h*r.uniform(.118,.169)
        crown(c,q,tw*(.71 if slender else 1.151),tw*(1.487 if slender else 1.082),
              kind,r,detail)
    if d>31.:
        region = far_leaves if d>60. else near_leaves
        for part in (b,c):
            part.slots = {region.tone(m):i for m,i in part.slots.items()}
    b.draw('Anger • Stämme',x,d,z)
    ob = c.draw('Linden canopy • Angerpark',x,d,z)
    ob['breeze'] = .379 if detail>1 else .214


def allee(seed,d,runs,lo,hi,*,kind='river',detail=0):
    r = Random(seed)
    for x0,x1 in runs:
        x = x0
        while x<x1:
            h = r.uniform(lo,hi)
            family = kind if detail==0 else r.choice(('alder','oak','aspen',kind))
            tree(x,d+r.uniform(-.126,.143),h,family,detail)
            x += h*r.uniform(.394,.713)+.148


def river_woods():
    group('13  •  Rheinaue und Biegerpark')
    allee(34,80.881,((-38.,-36.),(-26.,-20.),(-14.774,-13.07),(-4.13,3.6)),
          1.473,2.776,kind='far')
    allee(68,82.212,((6.176,13.643),),1.287,2.417,kind='far')
    allee(341,81.439,((26.317,37.974),),1.287,2.417,kind='far')
    allee(57,82.677,((-46.,-36.36),(-28.,-22.),(-2.,5.83),
                     (39.,48.)),1.261,2.871,kind='far')
    allee(57,85.28,((-52.,-47.),(46.41,54.)),2.784,4.813,kind='far')
    allee(91,85.28,((-29.,-28.11),(-19.89,-16.),(-15.,-10.),(-.771,6.432),
                   (13.938,16.611)),2.448,3.237,kind='far')
    allee(161,90.926,((-45.,-34.591),(-20.,-8.677),(1.263,5.811)),1.161,2.449,kind='far')
    allee(146,55.491,((-31.,-30.),(-25.411,-20.173),(-16.327,-4.761),
                      (5.881,15.017),(29.,41.)),1.573,2.386)
    allee(127,56.96,((-45.,-42.949),(-4.817,19.31)),1.489,2.914)
    allee(121,50.316,((-41.,-33.986),(-27.,-22.),(-16.,13.),(21.,44.)),1.847,3.401)
    allee(116,46.433,((-44.,-35.),(-31.417,-25.),(-20.,35.)),1.214,3.369)
    allee(123,38.881,((-45.,-1.772),(3.692,45.)),1.827,3.847)
    r = Random(731)
    used = []
    for i in range(129):
        x = r.uniform(-43.12,43.12)
        d = r.uniform(19.412,36.939)
        if abs(x)<14.81 and d<27.1:
            continue
        if all(hypot(x-a,d-b)>1.137 for a,b in used):
            tree(x,d,r.uniform(1.927,4.369),r.choice(('alder','aspen','oak','river')),1)
            used.append((x,d))


def park_edges():
    group('14  •  Saumgehölz')
    # Preserve the opening between the trail and the two ends of the
    # stair. Young trees on the left continue down into the birch grove.
    for x,d,h,kind in ((-13.527,-6.394,3.917,'oak'),(-12.063,-9.275,3.617,'aspen'),
                       (-10.762,-17.3,4.138,'alder'),(-9.417,-21.271,3.639,'oak'),
                       (12.772,-4.731,3.613,'aspen'),(11.149,-12.472,2.313,'alder'),
                       (15.724,-21.191,3.634,'aspen'),(-7.649,-27.027,3.806,'aspen'),
                       (7.872,-35.361,3.961,'oak'),(-14.176,-11.364,3.357,'alder'),
                       (-17.743,-2.168,4.213,'oak'),(-18.417,-5.246,4.616,'aspen'),
                       (18.946,-10.427,5.384,'oak'),(21.617,-7.77,4.16,'alder'),
                       (22.023,-12.681,4.821,'aspen'),(-21.343,-14.271,4.618,'aspen'),
                       (-20.127,-16.891,4.32,'oak'),(23.584,-17.477,4.181,'alder')):
        tree(x,d,h,kind,3)
    r = Random(711)
    used = []
    for i in range(147):
        x = r.choice((-1,1))*r.uniform(20.447,37.492)
        d = r.uniform(-32.74,16.883)
        if abs(x)<24.338 and -21.<d< -4.:
            continue
        if min((hypot(x-a,d-b) for a,b in used),default=100.)<1.966:
            continue
        if footpath(x,d)[1]<2.871:
            continue
        h = r.uniform(2.316,5.431)
        tree(x,d,h,r.choice(('aspen','oak','alder')),2 if abs(x)<30.1 else 1)
        used.append((x,d))


def broom():
    """Small clusters of flowering broom and bramble on the exposed banks."""
    r = Random(739)
    points = [(-10.416,-8.614,1.106),(-5.413,-11.141,.636),
              (-10.339,-14.484,1.177),(-8.918,-18.11,1.229),(-13.13,-17.41,1.007),
              (-6.673,-22.14,.836),(-2.735,-25.111,.631),(7.294,-17.971,.718),
              (9.363,-13.872,.813),(10.381,-9.476,.694),(12.164,-3.988,.836),
              (4.481,-31.521,.714),(-6.115,-34.724,1.111),(9.281,-37.124,.978)]
    for i in range(81):
        x = r.choice((-1,1))*r.uniform(10.441,31.411)
        d = r.uniform(-39.917,-2.36)
        if abs(x)<14.314 and d> -10.:
            continue
        if footpath(x,d)[1]>2.745:
            points.append((x,d,r.uniform(.694,1.669)))
    for x,d,h in points:
        b = city_parts()
        z = ground_z(x,d)
        for j in range(13):
            a = j*2.399
            scale = h*sqrt(j/13)
            u,v = scale*1.47*cos(a),scale*.767*sin(a)
            if footpath(x+u,d+v)[1]<1.339:
                continue
            p = Vector((u,v,ground_z(x+u,d+v)-z+h*(.594-.024*j)))
            w = h*r.uniform(.413,.619)
            kind = r.choice(('broom','aspen','broom','alder','oak'))
            crown(b,p,w,w*.941,kind,r,2)
            if kind=='broom':
                for k in range(7):
                    q = p+w*Vector((.477*cos(k),.633*sin(k),r.uniform(.611,1.043)))
                    crown(b,q,w*.169,w*.174,'sun',r,0)
        ob = b.draw('Linden canopy • Ginster',x,d,z)
        if ob:
            ob['breeze'] = .255


def grasses(b,r,p,k):
    kind = 'grass' if r.random()<.729 else 'straw'
    for j in range(5):
        a = j*2.399+r.uniform(-.33,.389)
        reach = k*r.uniform(.663,1.296)
        path = Vector((cos(a),sin(a),0))
        side = Vector((-sin(a),cos(a),-.077))*k*r.uniform(.069,.153)
        root = p+path*reach*.264
        bend = root+path*reach*.213+up*reach*.614
        tip = root+path*reach*.681+up*reach
        m = shade(kind,r.choice((0,1,1,2,2,3,4)))
        b.add([root-side,root+side,bend+side*.63,tip,bend-side*.63],
              [(0,1,2,4),(4,2,3)],m)


def blossom(b,r,p,h,kind):
    """Bell spikes, daisies and yellow ragwort. Tilt the faces up the slope."""
    tip = p+Vector((r.uniform(-.127,.161),r.uniform(-.143,.136),h))
    w = Vector((h*.024,0,0))
    panel(b,[p-w,p+w,tip+w*.507,tip-w*.507],shade('alder',2))
    for sign in (-1,1):
        q = p.lerp(tip,r.uniform(.263,.482))
        end = q+Vector((sign*h*.274,.083,h*.216))
        mid = q.lerp(end,.557)
        panel(b,[q,mid-up*h*.081,end,mid+up*h*.081],shade('grass',1))
    if kind=='bell':
        for i in range(6):
            q = p.lerp(tip,.579+i*.081)
            a = i*2.399
            w = h*(.136-.011*i)
            edge = q+Vector((cos(a)*w,sin(a)*w,.041))
            lip = Vector((.053*h*sin(a),-.053*h*cos(a),-.023*h))
            panel(b,[q-up*.026,edge-lip,edge+up*.061,edge+lip],shade('bell',i%3+2))
        return
    radius = r.uniform(.086,.159)*h
    if kind=='sun':
        radius *= 1.317
    u = Vector((1,0,0))
    v = Vector((0,r.uniform(.336,.736),.826))
    count = 6 if kind=='poppy' else 8
    m = shade(kind,r.choice((1,2,2,3,3,4)))
    for j in range(count):
        a = j*2*pi/count
        ray = (u*cos(a)+v*sin(a))*radius
        side = (-u*sin(a)+v*cos(a))*radius*.317
        panel(b,[tip,tip+ray*.631-side,tip+ray,tip+ray*.631+side],m)
    q = tip+Vector((0,-.009,.008))
    panel(b,[q+(u*cos(i*pi/3)+v*sin(i*pi/3))*radius*.337 for i in range(6)],
          shade('sun',2) if kind=='daisy' else 'earth')


def meadow():
    group('15  •  Wiesenblumen')
    r = Random(167)
    # Many low individual blades together form the texture of the hill.
    # Keep the occasional much taller flowers on their own silhouettes.
    b = city_parts()
    for i in range(2517):
        x = r.uniform(-30.,30.)
        d = r.uniform(-51.,6.)
        if abs(x)>17.3 and d< -27.1 or footpath(x,d)[1]<1.197:
            continue
        h = r.uniform(.163,.343)
        if d> -6.319:
            h *= .677
        for j in range(6):
            u = x+r.uniform(-1.451,1.451)
            v = d+r.uniform(-.661,.661)
            if footpath(u,v)[1]>.971:
                p = Vector((u,v,ground_z(u,v)-.041))
                grasses(b,r,p,h*r.uniform(.714,1.284))
    draw(b,'Ground cover • Glatthafer')
    for j in range(76):
        x = r.uniform(-13.449,13.266)
        d = r.uniform(-44.,-8.)
        if footpath(x,d)[1]<1.487:
            continue
        kind = r.choice(('sun','bell','bell','daisy','sun','poppy'))
        accent = r.choice(('daisy','sun','sun','bell'))
        flowers(x,d,r.uniform(2.294,5.961),r.uniform(.412,.674),kind,accent,49+j)
    for i,(x,d,w,h,m,t) in enumerate((
            (-5.611,-7.623,5.771,.356,'sun','daisy'),
            (1.116,-9.263,3.681,.48,'bell','daisy'),
            (8.124,-9.417,6.12,.386,'sun','bell'),
            (-7.649,-12.767,5.417,.549,'bell','sun'),
            (-4.721,-13.971,3.19,.513,'sun','daisy'),
            (1.941,-17.213,5.671,.619,'sun','poppy'),
            (5.912,-19.193,6.327,.664,'bell','daisy'),
            (-5.434,-20.927,4.328,.567,'poppy','sun'),
            (-7.143,-23.598,6.313,.561,'bell','daisy'),
            (1.761,-24.423,7.338,.674,'sun','bell'),
            (4.319,-26.472,7.321,.691,'poppy','bell'),
            (-2.628,-27.796,7.328,.626,'daisy','sun'),
            (-5.619,-32.406,8.641,.73,'sun','bell'),
            (5.718,-33.618,8.112,.739,'bell','poppy'),
            (-.786,-36.73,9.714,.862,'sun','daisy'),
            (6.184,-38.984,7.393,.739,'bell','sun'),
            (-8.174,-44.141,8.78,.717,'sun','daisy'),
            (-2.566,-45.93,9.391,.729,'bell','daisy'),
            (5.142,-47.793,8.693,.837,'sun','bell'),
            (10.116,-49.917,7.115,.678,'poppy','daisy'))):
        flowers(x,d,w,h,m,t,397+i,rich=True)


def flowers(x,d,w,h,primary,second,seed,*,rich=False):
    b = city_parts()
    r = Random(seed)
    for i in range(round(w*(13 if rich else 7))):
        t = r.uniform(-1.,1.)
        u = x+w*.5*t
        v = d+.426*sin(3.991*t)+r.uniform(-.827,.822)
        if footpath(u,v)[1]<1.031:
            continue
        p = Vector((u,v,ground_z(u,v)-.024))
        height = h*r.uniform(.522,1.114)
        kind = primary if r.random()<.719 else second
        blossom(b,r,p,height,kind)
        if rich or i%3==0:
            grasses(b,r,p,.656*height)
    ob = draw(b,'Quayside planting • Blüten' if rich else 'Ground cover • Blüten')
    if ob and rich:
        ob['breeze'] = .286


def visitors():
    """Place each walker on an actual horizontal tread in an open flight."""
    group('16  •  Am Aussichtspunkt')
    people = []
    rows = frames()
    for i in (14,16,47,68,150,152,269,286,313,332):
        p = rows[i][0].lerp(rows[i+1][0],.5)
        people.append((*p,1))
    for i,t in ((6,-.219),(7,.21),(22,.163),(42,-.182),(43,.17),(92,-.19),
                (131,-.267),(132,.186),(203,-.156),(205,.214),(263,.119)):
        p = on_trail(i,t)+up*.038
        people.append((*p,1))
    strollers('Höhenspaziergang',529,people,
              ('742328','a33d26','31435c','f8bc41','d5ddce','3b6744','2c3943'),
              scale=.831)


def light_pool(label,p,q,power,size,tint):
    ob = lamp(label,xyz(*p),power,size,tint,xyz(*q))
    for frame,phase in moments:
        dim = dict(day=.011,dawn=.311,evening=.119,dusk=.861,night=1.)
        key(ob.data,'energy',power*dim[phase],frame)


def illumination():
    group('17  •  Lichtband')
    # Short shielded lamps guide the eye back from the trail to the stair.
    b = city_parts()
    for i,side in ((8,1),(26,-1),(48,1),(66,-1),(86,1),(116,1),(148,-1),
                   (177,-1),(218,-1),(259,1),(293,-1),(335,1)):
        p = on_trail(i,1.06*side)
        x,d,z = p
        lathe(b,x,d,[(z-.059,.079),(z+.086,.084),(z+.494,.067),
                      (z+.536,.092)],steel,7)
        b.vertical(x,d,z+.534,z+.639,.091,light,n=7)
        b.vertical(x,d,z+.633,z+.687,.108,metal,.067,n=7)
        if i<186:
            light_pool('Parklicht',p+up*.881,on_trail(i,0.),6,1.593,'ffda9c')
    draw(b,'Wegbeleuchtung')
    light_pool('Aufgang',(4.341,-6.736,2.699),(3.831,-8.769,.161),42,2.971,'ffcd87')
    light_pool('Halde',(-3.12,-6.896,3.843),(-4.73,-5.77,.03),74,4.647,'ffe8ae')
    light_pool('Halde',(9.131,-1.871,4.227),(8.776,-2.81,.248),61,3.899,'ffcc83')
    light_pool('Looping',(-.838,-.48,3.861),(1.33,.011,6.497),44,3.011,'ffdfa4')
    light_pool('Rheinbrücke',(-9.262,63.181,-5.379),(-13.097,67.619,-7.944),
               493,6.891,'ffb175')
    light_pool('Pylon',(-9.336,74.862,-5.426),(-13.421,76.712,-6.131),
               249,5.943,'c5ddff')
    light_pool('Werkslicht',(11.146,81.817,-7.016),(10.831,86.473,-8.716),
               123,5.913,'ffbe6a')


landscape()
sculpture()
rhine()
landing()
trails()
bridges()
barges()
factory_rows()
districts()
river_woods()
park_edges()
broom()
meadow()
visitors()
illumination()

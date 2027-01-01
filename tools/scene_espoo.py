"""Otaniemi. Aalto's fan auditorium on a rise above Laajalahti.

The fan follows a radial plan. A smaller set of Cartesian axes runs along
each teaching wing and the stair to the forecourt. The garden, granite
outcrops and islands condense several parts of the campus and shoreline.
"""
from math import atan2, degrees, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from country_homes import Frame, finish
from city_districts import District, ridge
from city_plots import Plots
from hillside import aim_camera, foliage, key, moments

pitch = 13.817
distance = 1.496*focus
a0 = radians(pitch)
aim_camera(xyz(0,-distance*cos(a0),4.458+distance*sin(a0)),pitch,469)
turn = radians(-24.312)
plan = -7.391,-9.973
sea = -.791
ground = .459
terrace = 2.41


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def world(u,v):
    return rotate(*plan,turn,u,v)


def point(u,v,z):
    return xyz(*world(u,v),z)


def place(b,label,u=0.,v=0.,z=0.,a=0.):
    return b.draw(label,*world(u,v),z,turn+a)


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def pane(b,x,v,z,w,h,m):
    panel(b,[(x-w*.5,v,z),(x+w*.5,v,z),(x+w*.5,v,z+h),(x-w*.5,v,z+h)],m)


def wire(b,vs,r,m,n=5):
    for p,q in zip(vs,vs[1:]):
        b.tube(p,q,r,m,n=n)


def ease(t):
    q = max(.0,min(1.,t))
    return q*q*(3.-2.*q)


def wash(label,p,q,watts,size,tint='ffcd89',local=True):
    convert = point if local else xyz
    ob = lamp(label,convert(*p),watts,size,tint,convert(*q))
    dim = dict(night=1.,dawn=.413,day=.0,evening=.127,dusk=.863)
    for frame,phase in moments:
        key(ob.data,'energy',watts*dim[phase],frame)


brick = 'Tiili'
terracotta = 'Puna'
cinnamon = 'Kaneli'
granite = 'Graniitti'
basalt = 'Musta'
marble = 'Marmori'
copper = 'Kupari'
oxide = 'Patinoitu kupari'
teal = 'Vihreä sauma'
brass = 'Messinki'
zinc = 'Sinkki'
wood = 'Tammi'
frost = 'Lasi'
glass = 'Lasi • jää'
smoke = 'Lasi • savu'
light = 'Lasi • valo'
lampglass = 'Puistovalo'
pine = 'Mänty'
grass = 'Nurmi'
path = 'Hiekka'
city_bond(surface(brick,'af5436',.817,texture=('642919',(7,9,16),.023)))
city_bond(surface(terracotta,'ca6946',.763,texture=('8b3828',(6,7,14),.016)))
city_bond(surface(cinnamon,'8d4024',.731,texture=('481c13',(8,5,13),.013)))
surface(granite,'b8ac9f',.729,texture=('837b72',(15,11,17),.014))
surface(basalt,'4b4948',.667,texture=('1f242a',(11,7,15),.016))
surface(marble,'f1e3c6',.632,texture=('c1b8ae',(17,19,12),.013))
surface(copper,'579787',.487,.43,('315b5c',(1.87,3.13,13),.007))
surface(oxide,'7caf9b',.47,.377,('416b69',(5.17,3.11,12),.006))
surface(teal,'427472',.453,.4,('1c4142',(9,6,1.36),.004))
surface(brass,'ce9749',.373,.571,('815024',(8,7,11),.006))
surface(zinc,'a9b3b4',.47,.429,('657579',(9,7,11),.009))
surface(wood,'9c632f',.627,texture=('4d2914',(9,14,1.21),.017))
surface(frost,'abc1c8',.326,.384,('556270',(7,5,1.66),.004))
surface(glass,'5b8389',.346,.39,('20383f',(9,7,.77),.003))
surface(smoke,'48545b',.313,.38,('1d282b',(11,9,1.4),.003))
surface(light,'cb9361',.269,.344,('654323',(8,7,.618),.004),.29)
surface(lampglass,'ffde9c',.281,.1,glow=5.172)
surface(pine,'704624',.879,texture=('321e14',(11,8,1.417),.029))
surface(grass,'9bab47',.859,texture=('53682d',(6,5,7),.019))
surface(path,'d9b78e',.817,texture=('9c818b',(9,7,6),.023))


def bay(x):
    return (27.316+2.941*cos(.216*x)+1.73*sin(.397*x+.781)
            +.561*cos(.916*x)-.33*sin(1.83*x+.191))


def creek(x):
    return -47.661+4.113*sin(.175*x-.711)+1.473*sin(.421*x+.341)


def halfwidth(x):
    return 2.691+.821*sin(.197*x-.613)+.417*cos(.663*x+.089)+.193*cos(1.931*x)


def grade(x,d):
    # The court itself is flat, easing into glacial grass and granite.
    field = (.291*sin(.317*x+.134*d)+.134*sin(.611*x-.287*d)
             +.039*cos(1.135*x+1.441*d)+.046*sin(1.719*x-.431*d))
    rim = max(-d-24.49,abs(x)-31.,d-14.)
    lateral = (x-bridge_x)*cos(skew)+(d-bridge_d)*sin(skew)
    walk_landing = ease((abs(lateral)-1.916)/3.19)
    z = ground+ease(rim/7.93)*field*walk_landing
    z += .377*ease((-d-59.)/10.)*(1.+.51*cos(.276*x-.417*d))
    inlet = ease((d-bay(x)+5.11)/6.417)
    brook = ease((halfwidth(x)-abs(d-creek(x))+2.897)/3.941)
    return z+(sea-.241-z)*max(inlet,brook)


def landscape():
    group('06  •  Laajalahti')
    def point_on_land(i,j):
        x,d = (i-173)*.326,-103.+j*.314
        return xyz(x,d,grade(x,d))
    grid_mesh('Continuous park',346,442,point_on_land,grass)
    def opposite(x):
        return 69.961+.837*sin(.44*x+.363)+1.136*cos(.176*x)
    def wave(i,j):
        # End the far water underneath the wooded shore in every orbit.
        x,d = (i-191)*.327,-61.+.213*j
        d += (opposite(x)+2.271-77.024)*ease((j-548)/100.)
        swell = .413*sin(.713*x+.671*d)+.533*cos(.471*d-.32*x)
        ripple = .009*sin(3.441*d-.143*x)+.007*sin(5.838*d+2.317*x+swell)
        tide = .016*cos(1.69*d+.441*x+swell)+.009*sin(2.347*d-1.571*x)
        return xyz(x,d,sea+.711*ripple+tide)
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .019
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .146
    grid_mesh('Inlet',382,648,wave,'Fjord')
    coast = District('Lehtisaari',514,.461)
    bank = surface('Rantakallio','6b784e',.86,texture=('494d43',(.86,1.64,4.14),.036))
    def far_shore(i,j):
        x = (i-140)*.43
        d = opposite(x)+.241*j
        shelf = .566+.076*cos(.613*x)+.064*sin(.417*d)+.057*sin(2.61*x+.31*d)
        h = sea-.381+ease(j*.247)*shelf
        return xyz(x,d,h)
    grid_mesh('Shore turf',280,24,far_shore,coast.tone(bank))
    ridge('Munkkiniemi',721,81.076,-1.414,.767,.72,('435c66','586977'),trees=141)
    ridge('Kaskisaari',513,72.516,-.163,.42,.437,('2b4e49','406355'),trees=289)


def ray(r,a,z):
    return r*sin(a),r*cos(a),z


start = 7.793
theta = .512
row_count = 13
step = .431
lift = .171
first = start+row_count*step
lower = terrace+row_count*lift
span = 1.927
rise = 1.294
outer = first+4*span
summit = lower+4*rise+.466


def band(b,p,q,m,a=-theta,c=theta,n=44):
    """Ruled surface between two arcs of the fan's cross section."""
    vs = []
    for i in range(n+1):
        t = a+(c-a)*i/n
        vs.extend((ray(p[0],t,p[1]),ray(q[0],t,q[1])))
    b.add(vs,[(i,i+2,i+3,i+1) for i in range(0,2*n,2)],m)


def strip(b,r,z,w,h,m,a=-theta,c=theta,n=44):
    edges = ((r,z),(r,z+h),(r+w,z+h),(r+w,z))
    for p,q in zip(edges,edges[1:]+edges[:1]):
        band(b,p,q,m,a,c,n)
    for t in (a,c):
        panel(b,[ray(u,t,v) for u,v in edges][::(1 if t==a else -1)],m)


def sidewall(b,s,outline,w,m,offset=.0):
    """Solid sloping parapet aligned with a radius at the edge of the fan."""
    angle = theta*s
    p = sin(angle)
    q = cos(angle)
    shape = outline[::s]
    n = len(shape)
    verts = [(r*p+t*s*q,r*q-t*s*p,z) for t in (offset,offset+w) for r,z in shape]
    faces = [tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
    faces.extend((j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n))
    b.add(verts,faces,m)


def theatre():
    group('07  •  Amfi')
    b = city_parts()
    for s in (-1,1):
        foot = start-.431
        outline = [(foot,ground-.21),(outer+.26,ground-.21),
                   (outer+.26,summit-.181),(first-.031,lower+.471),(foot,terrace+.269)]
        sidewall(b,s,outline,.261,brick,-.036)
        for p,q in zip(outline[2:],outline[3:]):
            u,h = p
            v,k = q
            sidewall(b,s,[(v,k-.137),(u,h-.137),(u,h+.037),(v,k+.037)],.367,copper,-.093)
        for i in range(6):
            t = (i+.17)/6.
            y = first+(outer-first)*t
            z = lower+(summit-lower)*t
            sidewall(b,s,[(y,z-.757),(y+.039,z-.717),(y+.039,z+.019),(y,z-.011)],
                     .066,teal,.221)
    band(b,(start,ground-.137),(start,terrace),brick)
    band(b,(outer+.094,summit-.353),(outer+.094,ground-.157),brick)
    place(b,'Päärakennus • Tiiliseinä')
    # The first thirteen courses are outdoor seating. Half-height treads
    # at the margins and through the middle reach the upper rows.
    b = city_parts()
    r = Random(196)
    for j in range(row_count):
        x = start+j*step
        z = terrace+j*lift
        passages = ((-theta,-theta+.469/x),(-.046,.046),(theta-.469/x,theta))
        for a,c in passages:
            for i in range(2):
                strip(b,x+step*.5*i,z+.5*lift*i,.5*step,.5*lift,granite,a,c,3)
        for s in (-1,1):
            a,c = sorted((s*.046,s*(theta-.469/x)))
            strip(b,x,z,step,lift,brick,a,c,16)
            for i in range(12):
                u = a+(c-a)*i/12
                v = u+(c-a)*.943/12
                m = r.choice((brick,cinnamon,brick,cinnamon))
                band(b,(x-.013,z+.021),(x-.013,z+lift-.024),m,u,v,1)
            strip(b,x-.047,z+lift-.021,.259,.069,granite,a,c,16)
            strip(b,x+.214,z+lift-.016,.191,.031,basalt,a,c,16)
    place(b,'Amfi • Katsomo')


def skylights():
    group('08  •  Auditorio')
    r = Random(516)
    for j in range(4):
        b = city_parts()
        x = first+j*span
        z = lower+j*rise
        tall = j==3
        h = .934 if not tall else 1.211
        count = 33+4*j
        # Real aluminium mullions, with a deep undercut beneath each
        # projecting copper sill. Glass follows a slightly reclining arc.
        band(b,(x-.14,z),(x+.143,z+.197),teal)
        for i in range(count):
            a,c = ((i+q)/count*2*theta-theta for q in (0,1))
            tint = r.choice((smoke,glass,smoke,smoke,glass,glass,frost))
            if (i+3*j)%13 in (1,2,3):
                tint = light
            band(b,(x+.143,z+.147),(x+.337,z+h),tint,a,c,2)
            p,q = ray(x+.091,a,z+.111),ray(x+.297,a,z+h+.027)
            b.tube(p,q,.037,teal,n=5)
            b.tube(ray(x+.067,a,z+.146),ray(x+.266,a,z+h),.019,oxide,n=4)
        strip(b,x+.114,z+.146,.076,.047,teal)
        strip(b,x+.194,z+.557,.081,.041,copper)
        # The two folded copper edges meet inside the sidewall. Stagger
        # their end caps so neither colours the other on the fan ends.
        strip(b,x-.113,z+h-.091,.537,.126,teal,-theta+.003,theta-.003)
        strip(b,x-.164,z+h-.014,.406,.126,oxide)
        cap = (x+span,z+rise+.066+(.341 if tall else .0))
        lip = (x-.164,z+h+.107)
        band(b,lip,cap,copper)
        for side in (-1,1):
            sidewall(b,side,[(x-.166,z-.139),(x+span,z+rise-.137),
                             (cap[0],cap[1]-.124),(lip[0],lip[1]-.124)],.127,teal,-.121)
            sidewall(b,side,[(x-.16,z+h-.049),(cap[0],cap[1]-.156),
                             cap,lip],.134,oxide,-.126)
        for i in range(count):
            a = theta*(2*i/count-1)
            b.tube(ray(lip[0],a,lip[1]+.011),ray(cap[0],a,cap[1]+.017),
                   .023,oxide,n=5)
        place(b,'Auditorio • Nauhaikkunat')
    b = city_parts()
    strip(b,outer-.169,summit-.539,.353,.499,copper)
    strip(b,outer-.244,summit-.04,.527,.081,oxide)
    for j in range(46):
        t = theta*(j/22.5-1)
        b.vertical(*ray(outer-.187,t,summit-.483),summit-.04,.021,teal,n=5)
    place(b,'Auditorio • Velarium')


def stairs():
    group('09  •  Juhla-aukio')
    b = city_parts()
    x,v = 2.134,1.013
    n = 14
    width = 9.137
    run = .333
    h = (terrace-ground)/n
    for j in range(n):
        y = v+j*run
        t = ground+h*(j+1)
        b.block(x,y,.5*(ground+t)-.07,width,run,t-ground+.141,basalt)
        b.block(x,y-.013,t,width+.011,run+.011,.077,granite)
    b.block(-.179,6.741,(terrace+ground)*.5,9.431,2.541,terrace-ground+.031,brick)
    b.block(-.179,6.734,terrace,9.537,2.574,.063,granite)
    for s in (-1,1):
        u = x+s*(width*.5+.203)
        for i in range(7):
            t = .249+ground+h*(2*i+2)
            y = v+(2*i+.5)*run
            b.block(u,y,.5*(t+ground)-.071,.413,2*run,t-ground+.17,basalt)
            b.block(u,y,t,.429,.664,.06,granite)
        for q in (u-s*.541,x):
            if q==x and s>0:
                continue
            line = []
            for j in (0,3,6,9,13):
                y = v+run*j
                t = ground+(j+1)*h+.377
                b.vertical(q,y,t-.37,t,.016,basalt,n=5)
                line.append((q,y,t))
            wire(b,line,.019,zinc,5)
    place(b,'Juhla-aukio • Porras')


def ribbon(b,x,v,z,w,h,n,r,frame,*,lobby=False):
    """Deep reveals cast a continuous horizontal shadow across each wing."""
    span = w/n
    palette = ((light,'honey','amber',light,'curtain','curtain') if lobby else
               (glass,glass,smoke,smoke,frost,'cool','curtain','curtain',light,'honey'))
    b.block(x,v+.009,z+h*.5,w,.084,h+.079,basalt)
    for j in range(n):
        u = x+((j+.5)/n-.5)*w
        m = r.choice(palette)
        pane(b,u,v-.039,z,span-.023,h,m)
        b.block(u-.494*span,v-.059,z+.5*h,.034,.094,h+.067,frame)
        if lobby:
            b.block(u,v-.081,z+.673*h,span,.079,.039,wood)
            if j%3!=0:
                b.block(u,v-.117,z+.139*h,.041,.037,.249*h,brass)
    b.block(x+.5*w,v-.057,z+h*.5,.054,.094,h+.041,frame)
    for t in (.0,h):
        b.block(x,v-.084,z+t,w+.141,.193,.057,frame)
    if not lobby:
        b.block(x,v-.077,z+h*.734,w+.017,.081,.034,frame)


def foyer():
    group('10  •  Aulasali')
    b = city_parts()
    r = Random(711)
    v = 6.171
    x = 7.457
    b.block(x,6.858,2.401,6.371,1.379,4.159,brick)
    b.block(x,5.909,1.386,5.979,1.239,1.973,brick)
    b.block(x,5.879,terrace-.021,6.011,1.317,.091,granite)
    b.block(x,5.337,terrace-.128,6.063,.181,.163,basalt)
    ribbon(b,7.081,v,terrace+.043,4.674,1.611,9,r,wood,lobby=True)
    for u in (5.771,6.761,7.807):
        for s in (-1,1):
            b.block(u+s*.106,v-.171,3.134,.034,.073,.277,brass)
    b.block(x,6.039,4.177,6.431,1.831,.137,basalt)
    b.block(x,6.241,4.309,6.647,2.743,.137,teal)
    b.block(x,4.897,4.387,6.713,.116,.136,oxide)
    for i in range(18):
        u = 4.314+.362*i
        b.block(u,5.497,4.061,.066,1.049,.129,wood)
    for u in (4.831,6.262,7.81,9.316):
        b.vertical(u,5.783,terrace,4.197,.039,basalt,n=7)
        b.block(u,5.291,4.087,.251,.211,.047,lampglass)
        wash('Lämpiö',(u,5.517,4.036),(u,5.317,2.497),2.431,.463)
    b.block(x,6.861,4.457,6.567,1.44,.191,brick)
    b.block(x,6.851,4.569,6.623,1.517,.079,copper)
    place(b,'Aula • Kuisti')
    wash('Aula',(6.913,4.056,3.976),(6.813,6.077,3.217),10.471,1.191)


def parapet(b,w,d,h,paint,seed,*,skylight=False):
    r = Random(seed)
    b.block(.0,.0,h+.071,w+.191,d+.187,.16,copper)
    b.block(.0,.0,h+.166,w-.277,d-.314,.067,basalt)
    for s in (-1,1):
        b.block(s*w*.5,.0,h+.216,.181,d+.247,.121,oxide)
        b.block(.0,s*d*.5,h+.217,w+.247,.167,.123,oxide)
    if skylight:
        for j in range(round(w/1.641)):
            x = -w*.5+.97+j*1.417
            for y in (-.677,.677):
                b.vertical(x,y,h+.181,h+.317,.377,granite,n=12)
                lathe(b,x,y,[(h+.317,.354),(h+.449,.23),(h+.481,.08)],frost,12)
    else:
        for j in range(4):
            x = r.uniform(-w*.273,w*.273)
            y = r.uniform(-d*.361,d*.361)
            b.vertical(x,y,h+.146,h+.491,.083,zinc,n=7)
            b.vertical(x,y,h+.449,h+.529,.134,basalt,n=7)
        b.block(w*.311,d*.146,h+.437,w*.134,d*.241,.549,paint)
        b.block(w*.311,d*.146,h+.749,w*.141,d*.251,.091,teal)


def wing(x,v,w,d,h,floors,a=.0,paint=brick,*,rooflights=False,low=False):
    seed = round(x*521+v*483+h*763)
    r = Random(seed)
    b = city_parts()
    b.block(.0,.0,h*.5-.371,w,d,h+.746,paint)
    b.block(.0,.0,.093,w+.043,d+.071,.421,basalt)
    parapet(b,w,d,h,paint,seed,skylight=rooflights)
    place(b,'Opetussiipi',x,v,ground,a)
    # Horizontal groups are interrupted by broad brick piers at the stair cores.
    for side in (0,1,-1):
        span = w if side==0 else d
        length = d if side==0 else w
        if span<2.217:
            continue
        b = city_parts()
        groups = max(1,round(span/7.317))
        module = (span-.613)/groups
        for j in range(groups):
            u = (j-(groups-1)*.5)*module
            width = module-(.397 if side==0 else .947)
            for i in range(floors):
                height = h/floors
                z = i*height+.321*height
                front = -length*.5-.017
                count = max(1,round(width/r.uniform(.531,.737)))
                frame = wood if (i==0 and not low) else teal
                if j==0 and side==0 and i==0 and not low:
                    ribbon(b,u,front,.133,width,height*.736,count,r,wood,lobby=True)
                    b.block(u,front-.337,height*.867,width+.317,.717,.134,teal)
                else:
                    ribbon(b,u,front,z,width,height*.514,count,r,frame)
                    b.block(u,front-.017,z-.084,width+.174,.261,.094,granite)
            if not side and j==groups-1:
                p = u+width*.5+.291
                b.vertical(p,-length*.5-.124,-.014,h+.166,.043,teal,n=6)
        place(b,'Opetussiipi • Lasitus',x,v,ground,a+side*pi*.5)


def campus():
    group('11  •  Teknillinen korkeakoulu')
    # Rectilinear wings leave two sheltered courtyards against the fan.
    wing(-11.531,5.326,13.317,3.681,2.697,1,paint=terracotta,rooflights=True)
    wing(-17.674,10.673,19.317,5.177,4.873,3)
    wing(-17.181,-1.223,4.363,8.617,2.737,1,paint=cinnamon)
    wing(-25.307,2.473,9.497,8.63,4.197,2,low=True)
    wing(-15.773,16.49,9.917,4.071,5.894,3,paint=terracotta,low=True)
    wing(-18.739,20.017,3.616,2.818,7.279,4,paint=cinnamon,low=True)
    wing(16.879,5.417,12.247,4.281,2.711,1,paint=terracotta,rooflights=True)
    wing(13.261,10.119,5.274,4.771,3.117,2,low=True)
    wing(15.76,18.347,6.141,10.78,3.761,2,paint=cinnamon)
    wing(23.591,15.141,7.417,8.623,5.446,3)
    wing(29.423,3.361,8.434,5.517,4.497,2,paint=brick)
    wing(23.313,29.717,10.493,4.217,5.716,3,paint=terracotta,low=True)


stone = 'Kallio'
turf = 'Kataja'
surface(stone,'ba9482',.783,texture=('524e4b',(11,7,9),.021))
surface(turf,'78814b',.84,texture=('394c22',(8,6,7),.027))
nearshore = District('Kuusisaari',519,.069)
midbay = District('Lehtisaari',719,.169)
offshore = District('Seurasaari',671,.277)


gneiss = 'Silokallio • Juovat'
surface(gneiss,'c1aaa0',.781,texture=('51464b',(3.74,2.679,7.26),.031))


def boulder(b,x,d,z,w,h,paint,r,n=8,*,worn=False):
    """Low, glacially rounded shelves. The rings share a common shear."""
    rows = []
    along = r.uniform(.657,1.146)
    shear = r.uniform(-.371,.378)
    for t,k in ((-.927,.53),(-.138,1.),(.483,.861),(.931,.536)):
        row = []
        for i in range(n):
            a = i*pi*2/n+.214*t
            radius = k*r.uniform(.886,1.173)
            v = radius*sin(a)
            u = radius*cos(a)+shear*v
            row.append((x+w*u,d+along*w*v,z+h*(t+r.uniform(-.091,.113)+.2*shear*u)))
        rows.append(row)
    if worn:
        # Keep the broad sloping crown but soften the jagged shoulders of
        # the outcrops in the foreground. Preserve the shoreline scatter.
        edge = []
        for row in rows:
            rim = [Vector(p) for p in row]
            edge.append([p.lerp(rim[(i+side)%n],.217) for i,p in enumerate(rim) for side in (-1,1)])
        rows = [edge[0]]
        for j in (1,2):
            for side in (-1,1):
                rows.append([p.lerp(q,.197) for p,q in zip(edge[j],edge[j+side])])
        rows.append([p.lerp(q,.259) for p,q in zip(edge[-1],edge[-2])])
        centre = sum(edge[-1],Vector())/(2*n)
        rows.append([p.lerp(centre,.23) for p in edge[-1]])
        if paint==stone:
            paint = gneiss
    rings(b,rows,paint)


def spruce(b,x,d,z,h,r):
    a = r.random()
    shades = r.choice((('123826','284623','546f38'),('112d2a','204436','377042'),
                       ('163023','295731','4c7f3e')))
    w = h*r.uniform(.219,.417)
    for j in range(3):
        t = j*.193
        width = w*(1.-t*1.143)
        lo = z+h*(.113+t)
        ring = [(x+width*cos(k*pi/3+a),d+width*sin(k*pi/3+a),lo+h*.043*sin(k*3+a))
                for k in range(6)]
        vs = [(x,d,z-.117),(x,d,z+h*(.741+t*.767))]+ring
        faces = [(1,2+k,2+(k+1)%6) for k in range(6)]
        faces.extend((0,2+(k+1)%6,2+k) for k in range(6))
        b.add(vs,faces,shades[j])


def skerry(x,d,w,h,rise_z,zone,seed,house=False):
    r = Random(seed)
    a = r.uniform(-.106,.134)
    def p(u,v):
        k = u*u+v*v
        stonework = (.046*sin(11.41*u+7.847*v)+.094*cos(9.*v-3.471*u)
                     +.117*sin(5.*u+1.716*v))
        z = rise_z*(1.-1.481*k)+stonework-.183*max(.0,k-1)
        return w*(u+.03*sin(v*5.14)),h*(v+.076*sin(u*8.31)),z
    def crest(i,j):
        q,t,z = p(i/32.-1.,j/13.-1.)
        return xyz(*rotate(x,d,a,q,t),sea+z)
    grid_mesh('Outer skerry',64,26,crest,zone.tone(turf))
    b = city_parts()
    for i in range(round(w*4.7)):
        t = r.uniform(0.,2*pi)
        k = r.uniform(.757,.929)
        u,v,z = p(k*cos(t),k*sin(t))
        radius = r.uniform(.143,.667)
        boulder(b,u,v,z-.117,radius,radius*.611,stone,r,6)
    zone.finish(b,x,d,sea,a)
    b = city_parts()
    for i in range(round(w*h*4.623)):
        u,v = r.uniform(-.751,.751),r.uniform(-.636,.649)
        if u*u+v*v>.529:
            continue
        q,t,z = p(u,v)
        if house and -.981<q<1.114 and t<.571:
            continue
        y = r.uniform(.537,1.584)*(1.-.66*(u*u+v*v))
        if zone is nearshore:
            y *= 1.69
        spruce(b,q,t,z,y,r)
    b.slots = {zone.tone(m):i for m,i in b.slots.items()}
    ob = b.draw('Linden canopy • Kuuset',x,d,sea,a)
    ob['breeze'] = .169
    if house:
        b = city_parts()
        b.block(.0,.0,.226,1.651,1.171,.851,'redbrick')
        b.block(.0,.0,.087,1.737,1.243,.176,granite)
        polygon(b,[(-.841,.617),(.841,.617),(.0,1.093)],-.583,1.177,'redbrick')
        for s in (-1,1):
            polygon(b,[(0,1.084),(s*.984,.544),(s*.984,.636),(0,1.164)][::s],
                    -.699,1.397,basalt)
            b.block(.789*s,-.601,.329,.097,.044,.646,marble)
            b.block(.497*s,-.601,.416,.229,.017,.287,marble)
            pane(b,.497*s,-.619,.317,.134,.196,'honey')
        b.block(.0,-.602,.343,.33,.041,.577,wood)
        b.block(.49,.34,.994,.126,.137,.473,brick)
        zone.finish(b,x,d-.416,sea+rise_z-.169,a)


def archipelago():
    group('12  •  Saaristo')
    islands = (
        (-45.93,64.77,15.87,3.41,.597),(-22.41,67.43,6.41,2.73,.514),
        (-5.98,68.09,6.73,2.117,.466),(9.661,64.17,5.17,2.36,.443),
        (22.251,67.16,8.43,2.81,.571),(43.81,65.19,13.49,3.64,.617),
        (-34.414,54.62,9.17,3.117,.764),(-17.497,57.191,4.417,2.871,.629),
        (9.013,59.693,5.113,2.177,.514),(28.713,52.71,11.89,3.719,.583),
        (48.616,49.74,7.697,3.481,.561),(-44.771,41.04,11.473,4.213,.937),
        (-26.416,44.37,4.771,3.116,.897),(20.373,38.717,7.29,2.817,.653),
        (36.911,41.374,5.751,2.917,.796),(48.641,34.816,6.477,3.071,.771),
    )
    for i,(x,d,w,h,elevation) in enumerate(islands):
        zone = offshore if d>62. else midbay if d>45. else nearshore
        skerry(x,d,w,h,elevation,zone,836+i,i in (6,9,12,13))


bridge_x = 5.179
bridge_d = creek(bridge_x)
reach = 8.371
footway = 2.374
skew = .601


def deck(t):
    return ground+.027+.967*cos(pi*t/(2*reach))**2


def crossing():
    """A shallow stone span over the brook on the foreground footpath."""
    group('13  •  Puistosilta')
    b = city_parts()
    opening = 4.637
    spring = sea-.393
    archrise = 1.843
    profile = [(-reach,sea-.632),(-opening,spring)]
    profile += [(-opening*cos(i*pi/42),spring+archrise*sin(i*pi/42)) for i in range(1,43)]
    profile += [(reach,sea-.632)]
    profile += [(reach*(1-i/24),deck(reach*(1-i/24))) for i in range(49)]
    polygon(b,profile,-.5*footway,footway,stone)
    r = Random(153)
    for s in (-1,1):
        v = (footway*.5+.066)*s
        for j in range(29):
            a = pi*(j+.041)/29
            c = pi*(j+.959)/29
            archivolt(b,0,v-.097,spring,opening,archrise,.289,.194,
                      r.choice((granite,stone,granite,zinc)),3,a,c)
        rail = []
        for j in range(29):
            t = reach*(j/14-1.)
            h = deck(t)+.063
            b.block(t,v,h,reach/14,.299,.136,granite)
            if j%2==0:
                b.vertical(t,v,h,h+.603,.031,basalt,n=6)
                b.vertical(t,v,h+.013,h+.131,.059,zinc,n=7)
            rail.append((t,v,h+.61))
            if j<28:
                for k in range(3):
                    u = t+(k+.5)*.199
                    b.vertical(u,v,h,h+.517,.011,basalt,n=4)
        wire(b,rail,.041,wood,7)
        wire(b,[(t,y,z-.117) for t,y,z in rail],.019,basalt)
    for i in range(88):
        u = reach*(i/44-1.)
        t = u+reach/44
        p,q = deck(u)+.019,deck(t)+.019
        panel(b,[(u,-1.149,p),(t,-1.149,q),(t,1.149,q),(u,1.149,p)],
              r.choice(('c9b199','ceac84','cea786','bf986e')))
    b.draw('Graniittisilta',bridge_x,bridge_d,0.,pi*.5+skew)


def way(b,controls,w1,w2,paint,level=.026):
    """Fit a paved strip to the grade along a cubic path."""
    a,c,k,t = [Vector(p) for p in controls]
    for i in range(97):
        q = i/96.
        u = 1.-q
        p = a*u**3+3*c*u*u*q+3*k*u*q*q+t*q**3
        v = ((c-a)*u*u+2*(k-c)*q*u+(t-k)*q*q).normalized()
        normal = Vector((-v.y,v.x))*.5*(w1*u+w2*q)
        section = []
        for j in range(9):
            scale = (j-4)*.25
            x,d = p+normal*scale
            section.append((x,d,grade(x,d)+level))
        if i:
            for j in range(8):
                m = 'b8a386' if j in (0,7) else paint
                panel(b,(prev[j],section[j],section[j+1],prev[j+1]),m)
        prev = section


def walks():
    group('14  •  Kävelytiet')
    b = city_parts()
    west = world(2.317,-1.211)
    w2 = world(16.76,-.773)
    a = rotate(bridge_x,bridge_d,skew,0.,reach)
    c = rotate(bridge_x,bridge_d,skew,0.,-reach)
    upper = rotate(*a,skew,.0,7.7)
    lower = rotate(*c,skew,.0,-8.7)
    junction = -12.61,-27.381
    way(b,(west,(-5.131,-18.771),upper,a),3.671,footway,path)
    way(b,(a,upper,(-20.591,-29.16),world(-14.333,-6.389)),
        footway,1.634,'c6ac91',.037)
    way(b,(junction,(1.691,-28.319),(8.417,-22.861),w2),
        1.477,2.336,path,.046)
    way(b,(w2,(14.617,-26.331),(27.213,-24.771),(45.,-29.627)),
        1.913,1.647,'c1a887',.031)
    way(b,((-49.,-30.19),(-24.381,-23.716),(-18.419,-26.441),junction),
        1.826,1.531,path,.034)
    way(b,(c,lower,(-8.113,-69.313),(-8.961,-102.31)),
        footway,2.717,path,.031)
    way(b,((2.64,-67.93),(9.461,-72.473),(23.113,-66.713),(41.616,-68.673)),
        1.713,1.341,'c4a989',.036)
    b.draw('Ground cover • Sorapolut',.0,.0,.0)


def forum():
    group('15  •  Aukio')
    b = city_parts()
    r = Random(313)
    surfaces = ((-13.844,24.167,-1.941,3.611),
                (-19.716,-13.811,-6.814,3.571),
                (23.937,34.173,-1.491,2.047),
                (3.946,10.987,2.217,5.719))
    for i,(a,c,y,t) in enumerate(surfaces):
        z = ground+.009+.003*i
        panel(b,[(a,y,z),(c,y,z),(c,t,z),(a,t,z)],basalt)
        n = round((c-a)/.647)
        k = round((t-y)/.489)
        step_x = (c-a)/n
        step_y = (t-y)/k
        for j in range(n):
            for q in range(k):
                u,v = a+j*step_x,y+q*step_y
                m = r.choice(('beb5ac','aaa19c','c1ad9d','b4a597','c9bbaa'))
                if j%6==0 or q==0:
                    m = '8a847e'
                panel(b,[(u+x,v+d,z+.0037) for x,d in
                         ((0,0),(step_x-.019,0),(step_x-.019,step_y-.019),(0,step_y-.019))],m)
    place(b,'Ground cover • Kiveys')


whitebark = 'Rauduskoivu'
rowan = 'Pihlaja'
surface(whitebark,'f6f0db',.871,texture=('948477',(6,6,57),.017))
surface(rowan,'786144',.847,texture=('301f18',(13,12,2.141),.017))
shades = {
    'birch': ('27441e','4f6c20','7f9730','a6b849','d1d75c'),
    'gold': ('3e4319','7c7222','a99322','e1c041','ffe766'),
    'aspen': ('18361b','355822','638221','899d26','c6c843'),
    'rowan': ('15341a','285120','4d7226','789131','98b44b'),
    'pine': ('0d2320','183a2c','285337','497446','799141'),
    'rose': ('17311f','315222','4c6d21','798d2c','9eae55')
}
leaves = {s:[foliage(s+' • '+h,h,texture=(palette[max(0,j-1)],(6,8,9),.023))
             for j,h in enumerate(palette)] for s,palette in shades.items()}


def tufted(b,p,radius,height,palette,r,detail):
    """Loosely scalloped leaf masses with an open outer fringe."""
    for i,(t,w) in enumerate(((-.961,.137),(-.373,.937),(.316,1.),(.827,.746),(.977,.17))):
        ring = []
        for j in range(7):
            a = j*pi*2/7+.437*i
            k = radius*w*r.uniform(.79,1.16)
            ring.append(p+Vector((k*cos(a),k*sin(a),height*(t+.136*sin(a*3+.14*i)))))
        if i:
            for j in range(7):
                panel(b,[prev[j-1],prev[j],ring[j],ring[j-1]],palette[r.choice((i,i-1,i-1))])
        else:
            panel(b,ring[::-1],palette[0])
        prev = ring
    panel(b,prev,palette[-1])

    fringe = .683 if detail>1 else .847 if detail else .96
    for j in range(11+33*detail):
        a = 2.399*j
        y = r.uniform(-.88,.997)
        k = sqrt(1-y*y)
        out = Vector((cos(a),sin(a),0.))
        q = p+out*k*radius*r.uniform(.877,1.123)+up*y*height
        side = Vector((-sin(a),cos(a),r.uniform(-.576,.554)))*radius*.28*fringe
        axis = (out*k*radius*r.uniform(.19,.546)+up*height*(.361*y+.086))*fringe
        color0 = r.choice((0,1,1,2,3)) if y<0 else r.choice((1,2,2,3,3,4))
        panel(b,[q-axis*.341,q+side,q+axis,q-side],palette[color0])
        if detail>1:
            for s in (-1,1):
                c = q+axis*.814+side*s*.287
                panel(b,[c-axis*.34,c+side*.42,c+axis*.64,c-side*.42],
                      palette[min(4,color0+r.randrange(2))])


def catkins(b,p,h,palette,r):
    # Trailing twigs give birches their fine, downturned silhouette.
    for j in range(9):
        a = 2.399*j
        along = Vector((cos(a),sin(a),0))
        side = Vector((-sin(a),cos(a),0))
        t = p+h*along*r.uniform(.586,1.097)
        tip = t+h*(along*.17-up*r.uniform(.961,2.07))
        panel(b,[t-side*h*.031,t+side*h*.031,tip],rowan)
        dark = r.randrange(3)
        for i in range(9):
            v = t.lerp(tip,(i+r.random())/9.)
            axis = h*(along*.141+side*(1 if i%2 else -1)*r.uniform(.182,.344)-up*.249)
            l = (side+up*.76)*h*.124
            panel(b,[v,v+.38*axis+l,v+axis,v+.38*axis-l],palette[dark+r.randrange(3)])


trunks = Plots()


def grove(x,d,h,kind='birch',detail=1):
    """Tapered birches, flattopped pines and mountain ash at lawn scale."""
    if not trunks.reserve(x,d,.461,.461):
        return
    r = Random(round(x*719+d*211+h*349))
    z = grade(x,d)
    b,c = city_parts(),city_parts()
    silver = kind in ('birch','gold')
    scots = kind=='pine'
    bark = whitebark if silver else pine if scots else rowan
    palm = leaves[kind]
    span = h*r.uniform(.143,.173) if silver else h*r.uniform(.194,.238)
    trunk = Vector((r.uniform(-.031,.031),r.uniform(-.031,.031),1.))
    w = h*(.0155 if silver else .0217)
    knee = .526 if scots else .341
    fork = h*trunk*knee
    b.tube((0.,0.,-.227),fork,w,bark,w*.776,n=7)
    if silver:
        for j in range(5+8*detail):
            t = (j+r.uniform(.137,.891))/(5+8*detail)
            m = w*(1.-.224*t)*1.09
            p = fork*t
            a = 2.399*j
            k = r.uniform(.489,2.167)
            for i in range(4):
                u,v = a+i*k*.25,a+(i+1)*k*.25
                q = p+m*Vector((cos(u),sin(u),r.uniform(-.189,.18)))
                end = p+m*Vector((cos(v),sin(v),.107))
                panel(b,[q,end,end+up*m*.274,q+up*m*.36],r.choice((rowan,basalt,'302523')))
    peak = .917*trunk*h+Vector((r.uniform(-.036,.033),r.uniform(-.03,.03),0))*h
    c.tube(fork,peak,w*.81,bark,w*.143,n=6)
    n = 7+detail*4+int(silver)*3
    for i in range(n):
        q = i/(n-1)
        a = 2.399*i+r.uniform(-.214,.211)
        side = Vector((cos(a),sin(a),0))
        length = span*r.uniform(.79,1.156)*(1.-.914*q**2.7)
        root = fork.lerp(peak,.91*q)
        width = span*r.uniform(.447,.687)*(1.-.284*q)
        rise_z = h*(.13 if silver else .081 if scots else .153)
        p = root+side*length+up*rise_z*r.uniform(.663,1.137)
        elbow = root.lerp(p,.496)+up*h*(.033 if silver else -.04)
        if detail:
            c.tube(root,elbow,.417*w,bark,w*.291,n=5)
            c.tube(elbow,p,.31*w,rowan,.117*w,n=4)
        else:
            c.tube(root,p,.397*w,bark,.133*w,n=4)
        tufted(c,p,width,rise_z,palm,r,detail)
        if silver and detail>1:
            catkins(c,p,width,palm,r)
    b.draw('Puunrunko',x,d,z)
    mesh = c.draw('Linden canopy • Lehdistö',x,d,z)
    mesh['breeze'] = .46 if silver else .289


def gardens():
    group('16  •  Koivut')
    # The long garden sightline runs from the bridge to the granite stair.
    formal = (
        (-30.61,-7.84,5.641,'aspen'),(-27.83,-10.14,6.327,'pine'),
        (-25.167,-12.16,4.611,'birch'),(-24.31,-13.64,5.319,'birch'),
        (-20.147,-13.04,4.03,'rowan'),(-18.663,-14.676,5.217,'gold'),
        (-14.724,-10.89,3.791,'aspen'),(-13.417,-18.736,6.317,'birch'),
        (-12.157,-19.771,6.893,'birch'),(-11.13,-20.96,4.917,'birch'),
        (9.314,-23.471,7.581,'birch'),(10.731,-24.27,6.613,'birch'),
        (12.013,-24.86,4.737,'gold'),(15.746,-17.832,5.613,'rowan'),
        (18.614,-13.183,5.671,'aspen'),(24.818,-11.177,6.119,'birch'),
        (25.34,-13.43,5.471,'birch'),(27.97,-17.13,6.316,'pine'),
        (26.734,-20.42,3.719,'aspen'),(30.318,-21.27,7.391,'pine'),
        (-12.47,-38.61,5.491,'gold'),(-9.81,-37.49,7.717,'birch'),
        (-8.13,-38.83,6.653,'birch'),(-7.46,-41.173,4.657,'aspen'),
        (-22.391,-33.43,6.513,'aspen'),(-19.11,-35.71,5.887,'rowan'),
        (-17.137,-35.13,7.143,'pine'),(15.184,-37.677,6.131,'pine'),
        (12.341,-37.874,5.311,'aspen'),(18.671,-34.817,5.734,'aspen'),
        (21.71,-30.49,5.173,'rowan'),(23.13,-31.003,6.343,'birch'),
        (-4.611,-58.793,4.717,'rowan'),(-1.969,-61.761,5.461,'aspen'),
        (11.89,-61.77,6.361,'birch'),(13.174,-59.91,5.777,'birch'),
        (4.13,-74.441,5.973,'gold'),(6.127,-75.395,6.618,'pine'),
        (-11.73,-70.911,7.671,'pine'),(-7.879,-70.563,5.917,'aspen'),
    )
    for x,d,h,species in formal:
        grove(x,d,h,species,2 if abs(x)<16. else 1)

    # The woods on each side of the bay are lower towards the granite beach.
    r = Random(796)
    species = ('aspen','rowan','pine','aspen','birch','rowan','pine')
    for i in range(43):
        x = (i-21)*2.113+r.uniform(-.831,.833)
        d = bay(x)-r.uniform(2.781,5.637)
        grove(x,d,r.uniform(2.113,4.187),r.choice(species),0)
        x += r.uniform(-1.613,1.91)
        d = r.uniform(14.37,17.47)
        if -19.3<x<-11.:
            d += 2.716
        if abs(x)>10.637:
            grove(x,d,r.uniform(3.941,6.281),r.choice(species),0)
    for x,d,h in ((11.84,11.7,4.711),(14.61,10.41,5.771),(17.39,8.73,4.97),
                  (22.71,2.81,5.19),(25.613,.91,5.17),(29.33,-5.496,5.679),
                  (-9.213,7.117,4.471),(-20.86,12.147,4.619),(-32.16,12.43,4.489),
                  (-28.461,-17.014,5.791),(-33.14,-21.177,7.31)):
        grove(x,d,h,r.choice(species))
    for s in (-1,1):
        for i in range(31):
            x = s*r.uniform(31.,43.)
            d = r.uniform(-23.,14.) if s>0 else r.uniform(-22.,-5.7)
            grove(x,d,r.uniform(3.917,7.137),r.choice(species),0)
        for i in range(19):
            x = s*r.uniform(24.,37.4)
            d = r.uniform(-39.,-32.61)
            # Leave soil between the outer trees and the two granite shelves.
            if abs(x)<27.5:
                d = min(d,-34.947)
            grove(x,d,r.uniform(3.417,6.771),r.choice(species),0)
        for i in range(29):
            x = s*r.uniform(15.679,31.)
            d = r.uniform(-67.31,-58.611)
            grove(x,d,r.uniform(3.713,7.137),r.choice(species),0)
        for i in range(27):
            x = s*r.uniform(12.,26.)
            d = r.uniform(-90.,-73.479)
            grove(x,d,r.uniform(3.791,7.177),r.choice(species),0)


def pole(x,d,tall):
    z = grade(x,d)
    b = city_parts()
    b.vertical(.0,.0,-.217,.117,.129,granite,n=8)
    b.vertical(.0,.0,.066,.421,.067,basalt,.057,n=7)
    b.vertical(.0,.0,.344,tall,.051,basalt,.029,n=7)
    lathe(b,.0,.0,[(tall-.137,.041),(tall-.037,.119),(tall,.121)],basalt,9)
    lathe(b,.0,.0,[(tall,.114),(tall+.179,.144),(tall+.193,.094)],lampglass,11)
    lathe(b,.0,.0,[(tall+.187,.173),(tall+.241,.124),(tall+.257,.033)],teal,11)
    b.draw('Lyhty',x,d,z)
    wash('Puistovalaisin',(x,d,z+tall-.107),(x,d-.217,z),21.7,.487,local=False)


def bench(x,d,a):
    b = city_parts()
    for side in (-1,1):
        u = side*.561
        b.block(u,.0,.079,.137,.351,.471,granite)
        b.tube((u,.131,.229),(u,.199,.567),.029,basalt,n=5)
    for j in range(4):
        b.block(.0,-.136+j*.091,.331,1.493,.079,.037,wood)
    for j in range(3):
        b.block(.0,.167+.016*j,.393+j*.079,1.473,.031,.067,wood)
    b.draw('Penkit',x,d,grade(x,d),a)


def bicycle(u,v,a,color):
    b = city_parts()
    for s in (-1,1):
        x = .317*s
        wheel = [(x+.197*cos(j*pi/11),.0,.201+.197*sin(j*pi/11)) for j in range(23)]
        wire(b,wheel,.016,basalt,5)
        b.vertical(x,.0,.18,.22,.033,brass,n=6)
        for j in range(0,22,3):
            b.tube((x,.0,.201),wheel[j],.0034,zinc,n=3)
    chain = (-.021,-.011,.169)
    saddle = (-.139,.0,.471)
    stem = (.217,.0,.469)
    wire(b,[chain,(-.317,.0,.201),saddle,stem,chain,saddle],.014,color)
    wire(b,[(.317,.0,.201),(.189,.0,.567),(.151,.0,.58)],.013,basalt)
    wire(b,[(.114,-.144,.571),(.151,.0,.58),(.114,.136,.571)],.013,basalt)
    b.tube(saddle,(-.146,.0,.543),.016,zinc)
    b.block(-.154,.0,.557,.139,.077,.031,basalt)
    place(b,'Polkupyörä',u,v,ground+.019,a)


def student_life():
    group('17  •  Kampus')
    for x,d in ((-7.652,-14.957),(-3.379,-14.532),(-6.685,-22.96),
                (-4.677,-32.611),(-2.317,-38.674),(-9.856,-32.83),
                (-16.785,-22.284),(1.439,-27.238),(6.156,-18.629),
                (11.249,-19.147),(18.27,-25.625),(30.593,-28.069),
                (-27.127,-27.607),(-18.36,-27.843),(8.437,-55.341),
                (3.931,-62.594),(-5.825,-78.19),(5.781,-67.728),
                (13.877,-68.116)):
        pole(x,d,1.833 if d>-29.31 else 1.733)
    for item in ((-7.848,-25.978,.052),(.391,-24.476,.381),(5.203,-21.185,.974),
                 (7.436,-64.898,-2.219),(-19.178,-24.017,2.184),
                 (19.062,-22.779,-.271),(15.168,-71.163,-3.056)):
        bench(*item)
    b = city_parts()
    for u in (-5.917,-5.359,-4.801,-4.243,10.417,10.975,11.533,12.091):
        wire(b,[(u,-.147,.0),(u,-.147,.396),(u,-.091,.437),
                (u,.414,.437),(u,.497,.396),(u,.497,.0)],.016,zinc,6)
    place(b,'Pyörätelineet',.0,.0,ground)
    for u,color,a in ((-6.017,'b9431a',1.347),(-5.446,'315474',1.411),
                      (-4.357,'d9a529',1.647),(10.347,'313946',1.477),
                      (10.876,'8d2618',1.531),(12.011,'377974',1.396)):
        bicycle(u,.197,a,color)
    small = [(*world(x,d),z,n) for x,d,z,n in
             ((1.157,.021,ground+.013,2),(-7.716,1.817,ground+.013,1),
              (11.124,1.131,ground+.013,2),(-1.181,6.46,terrace+.032,1),
              (5.763,5.76,terrace+.025,2))]
    # Take each student's height from the appropriate path surface.
    for x,d,level,n in ((-5.131,-18.317,.026,2),(-3.17,-31.741,.026,1),
                        (-17.71,-23.513,.037,2),(5.113,-23.611,.046,1),
                        (14.746,-22.873,.031,2),(5.496,-63.993,.031,2)):
        small.append((x,d,ground+level,n))
    strollers('Opiskelijat',519,small,
              ('345365','c94b2c','346970','ecc038','f3d7b9','a63628','335051'),.873,
              ground=lambda x,d,z: z+grade(x,d)-ground)


def summer_studio():
    """A temporary exhibition on the campus lawn under bent plywood ribs."""
    group('17  •  Kampus')
    ply = 'Koivuvaneri'
    surface(ply,'f7cf8a',.63,texture=('b37c41',(3,4,37),.009))
    x,d = 4.91,-32.23
    z = max(grade(x+i,d+j) for i in range(-3,4) for j in (-2,0,2))+.12
    p = Frame('Kesänäyttely • wood pavilion',x,d,z,22)
    p.box(0,0,-.391,6.17,3.793,.73,pine)
    for k in range(29):
        p.box((k-14)*.215,0,-.041,.204,3.87,.081,wood if k%3 else ply)
    for j in range(2):
        p.box(0,2.039+j*.258,-.346-j*.119,2.311,.276,.47,wood)
        p.box(-1.03,-2.038-j*.265,-.346-j*.119,1.79,.283,.466,wood)
    # Each arch opens onto the lawn. A ripple travels over the ridge,
    # from the tall west entrance round to the eastern display.
    def arch_point(t,u):
        a = pi*u
        wave = sin(pi*(t*1.743-.252))
        return ((t-.5)*5.56+.267*sin(a)*wave,
                -1.63*cos(a),.126+(2.19+.467*wave)*sin(a)**.7)
    for i in range(20):
        t=i/19
        for j in range(12):
            if 3<=i<=9 and j<3:
                continue
            a,b=j/12,(j+1)/12
            pts=[arch_point(q,r) for q,r in ((t-.016,a),(t+.016,a),(t+.016,b),(t-.016,b))]
            p.face(pts,ply if i%4 else 'd7a560')
            p.face([pts[1],(pts[1][0],pts[1][1]*.963,pts[1][2]-.051),
                    (pts[2][0],pts[2][1]*.963,pts[2][2]-.051),pts[2]],wood)
        for u in ((1,) if 3<=i<=9 else (0,1)):
            p.box((t-.5)*5.56,(2*u-1)*1.63,.078,.195,.113,.156,wood)
    for u in (.649,.932):
        p.line([arch_point(i/19,u) for i in range(20)],.029,wood,n=5)
    p.line([arch_point(i/19,.25) for i in range(20)],.058,wood,n=5)
    for t in (.08,.41,.81):
        a,b,c=arch_point(t,.5)
        p.tube((a,b,c),(a,b,1.427),.014,basalt)
        p.lump(a,b,1.405,.143,.143,.096,lampglass)
        p.light('Work light',(a,b,1.331),37,.273,'ffce8c')
    p.light('Exhibition light',(-.85,-1.01,1.56),30,.39,'ffcd8c')
    # A model of a courtyard block on the plinth. Two coloured posters
    # and their respective maquettes stand outside the eastern end.
    p.box(-1.,0,.264,1.83,1.08,.528,marble)
    for k in range(5):
        p.box(-1.74+.371*k,.184,.549+k*.027,.294,.319,.153+.054*k,'faf5ed')
    p.box(-1.687,-.191,.658,.398,.38,.26,'faf5ed')
    for k,m in ((0,'df6b41'),(1,'2b7274')):
        u,v=rotate(x,d,radians(22),3.74+.931*k,-.21+.86*k)
        f=p.child(3.74+.931*k,-.21+.86*k,grade(u,v)-z,7-24*k)
        for s in (-1,1):
            f.box(s*.354,0,.573,.046,.07,1.382,wood)
        f.box(0,0,.848,.886,.078,.947,'fff5db')
        f.box(-.111,-.049,1.172,.455,.033,.057,basalt)
        f.box(0,-.051,.831,.772,.027,.527,m)
        for j in range(4):
            f.box(-.274+.163*j,-.068,.684+.048*j,.114,.032,.21+.096*j,marble)
    finish()
    strollers('Kesänäyttely • guests',1971,
              [(1.319,-32.131,0.,2),(7.91,-31.88,0.,2),(5.87,-28.49,0.,1),
               (2.102,-35.131,0.,1),(3.66,-36.14,0.,2)],
              ('356068','cb4e27','e9bb39','ffffe2','536780'),.908,
              ground=lambda u,v,_: grade(u,v))

    # The treads on the fan are outdoor seats as well as stairs.
    for row,a,coat in [(3,-.321,'eac991'),(3,-.281,'b8442a'),(6,.198,'307577'),
                       (8,-.134,'355263'),(8,-.173,'ffedd1'),(5,.333,'f4bc2d')]:
        u,v,h=ray(start+step*row+.082,a,terrace+lift*(row+1)+.046)
        f=Frame('Amfi • sketchbooks',*world(u,v),h,degrees(turn-a))
        for s in (-1,1):
            f.line([(.061*s,0,.055),(.074*s,-.204,.077),(.073*s,-.267,-.126)],.049,'324455')
            f.line([(.091*s,0,.262),(.139*s,-.119,.191),(.069*s,-.216,.211)],.043,coat)
        f.tube((0,0,.029),(0,-.039,.293),.091,coat,.116)
        f.lump(0,-.08,.39,.074,.077,.094,'d49069')
        f.lump(0,-.064,.446,.087,.087,.068,'422f2b')
        f.box(0,-.217,.179,.294,.193,.028,marble)
    finish()


def meadow():
    # Drifts of flowers below the bench leave the long view to the
    # auditorium clear. Repeat a few along the path down to the creek.
    r=Random(514)
    b=city_parts()
    for x,d,rx,rd in [(-1.14,-20.28,2.21,.87),(1.31,-20.99,1.42,.69),
                      (-1.827,-22.06,.74,.49),(8.24,-33.86,1.32,.58),
                      (9.94,-33.61,1.23,.89),(-4.67,-37.63,1.19,.73)]:
        for j in range(round(32*rx*rd)):
            a=j*2.399
            k=sqrt(r.random())
            rush(b,x+rx*cos(a)*k,d+rd*sin(a)*k,r.uniform(.192,.461),r,j%4!=0)
    b.draw('Ground cover • wildflowers',0,0,0)


def bridge_cyclist():
    # Keep both tyres on the curved deck and the crank between the hubs.
    t=1.184
    f=Frame('Graniittisilta • cyclist',bridge_x,bridge_d,0.,90+degrees(skew)).child(t,-.241)
    z=deck(t)+.019
    for s in (-1,1):
        x=.336*s
        h=deck(t+x)+.222
        wheel=[(x+.196*cos(i*pi/9),0,h+.196*sin(i*pi/9)) for i in range(19)]
        f.line(wheel,.018,basalt,n=5)
        for j in range(0,18,3):
            f.tube((x,0,h),wheel[j],.006,zinc,n=4)
        f.tube((x,0,h),(-.122*s,0,z+.482),.021,terracotta)
        f.tube((x,0,h),(0,0,z+.199),.021,terracotta)
        knee=(-.144,s*.082,z+.417-.064*s)
        f.line([(.121,0,z+.541),knee,(.086*s,s*.093,z+.182-.08*s)],.049,'284562')
        f.line([(-.08,s*.078,z+.76),(-.169,.103*s,z+.629),(-.275,.11*s,z+.563)],.041,'fb9939')
    f.line([(.137,0,z+.536),(.121,0,z+.439),(-.239,0,z+.456),(-.275,0,z+.561)],.022,basalt)
    f.tube((-.275,-.13,z+.561),(-.275,.13,z+.561),.014,zinc)
    f.tube((.113,0,z+.517),(-.061,0,z+.768),.099,'fb9939',.131)
    f.lump(.112,.0,z+.739,.111,.119,.131,teal)
    f.lump(-.123,.0,z+.836,.084,.083,.116,'dca47b')
    f.lump(-.133,.0,z+.931,.118,.114,.082,marble,n=9,bands=4)
    f.lump(-.326,0,z+.489,.039,.034,.04,lampglass)
    f.light('Cycle light',(-.381,0,z+.48),4.,.113,'ffe5bd',(-1.43,0,z-.178))
    finish()


sedge = [foliage('Kaisla • '+h,h) for h in
         ('3b5317','5e7c20','809022','a8942c','aaa74c','e5bb68')]
blooms = ('eca7ba','cf5577','dd7394','d9618c','f2d1a1','f7d895','fff1d2')


def rush(b,x,d,height,r,flower=False):
    p = Vector((x,d,grade(x,d)-.079))
    for j in range(21):
        a = j*2.399
        side = Vector((-sin(a),cos(a),0))
        out = Vector((cos(a),sin(a),0))
        reach0 = r.uniform(.037,.41)
        h = height*r.uniform(.613,1.321)
        base = p+out*height*reach0*.337
        mid = base+up*h*.611+out*height*reach0*.271
        end = base+up*h*(1.-reach0*.891)+out*height*reach0*1.613
        w = side*height*r.uniform(.031,.061)
        m = r.choice(sedge[:5])
        panel(b,[base-w,base+w,mid+w,mid-w],m)
        panel(b,[mid-w,mid+w,end],r.choice(sedge[1:]))
    if not flower:
        return
    a = r.uniform(0.,2*pi)
    slant = Vector((cos(a)*.193,sin(a)*.193,1.))
    tip = p+slant*height*1.437
    m = r.choice(blooms)
    panel(b,[p-Vector((.016,0.,0.)),p+Vector((.016,0.,0.)),tip],sedge[1])
    for j in range(11):
        a += 2.399
        t = j/10.
        q = tip-slant*height*.35*t
        side = Vector((-sin(a),cos(a),.0))*height*.071
        v = Vector((cos(a),sin(a),.53))*height*(.084+.076*t)
        panel(b,[q,q+v*.649-side,q+v+up*.029,q+v*.649+side],
              'ffdeeb' if j%4==0 else m)


def riparian():
    group('18  •  Rantaniitty')
    r = Random(971)
    for s in (-1,1):
        rocks,bank = city_parts(),city_parts()
        def crossing_clear(x,d):
            return abs((x-bridge_x)*cos(skew)+(d-bridge_d)*sin(skew))>1.873
        # Keep groups separate, running through the shallows and up the bank.
        for j in range(53):
            x = -.941+(j-26)*1.267+r.uniform(-.619,.419)
            d = creek(x)+s*(halfwidth(x)+r.uniform(-.19,1.017))
            if not crossing_clear(x,d):
                continue
            width = r.uniform(.191,.833)
            for i in range(r.randint(2,5)):
                a = x+r.uniform(-.697,.713)
                v = d+r.uniform(-.541,.56)
                span = width*r.uniform(.427,1.137)
                boulder(rocks,a,v,grade(a,v)-.091,span,.757*span,r.choice((stone,stone,granite)),r,7)
        for i in range(133):
            x = r.uniform(-32.,33.)
            offset = r.uniform(.197,3.517)
            h = r.uniform(.281,.693)
            blossom = offset>1.371 and r.random()<.69
            for j in range(13):
                a = x+r.uniform(-.951,.931)
                v = creek(a)+s*(halfwidth(a)+offset+r.uniform(-.653,.417))
                if crossing_clear(a,v) and grade(a,v)>sea-.271:
                    rush(bank,a,v,h*r.uniform(.581,1.183),r,blossom and j%2==0)
        rocks.draw('Kivet',.0,.0,.0)
        ob = bank.draw('Linden canopy • Kaislikko',.0,.0,.0)
        ob['breeze'] = .237
    for x,d,w,h in ((-16.437,-37.071,2.789,1.197),(13.991,-35.97,3.11,1.194),
                    (-26.311,-17.39,1.513,.873),(-24.618,-32.417,3.013,1.347),
                    (24.143,-32.553,2.817,1.211),(-3.771,-60.11,1.863,.894),
                    (8.416,-77.441,4.716,1.537),(-9.931,-69.417,2.693,1.737),
                    (-1.771,-81.741,1.831,.917),(21.167,-44.673,1.683,.593)):
        rocks,bank = city_parts(),city_parts()
        for i in range(7):
            t = i/6.-.5
            u,v = x+1.516*w*t,d+r.uniform(-.47,.377)
            k = 1.-abs(t)*1.24
            boulder(rocks,u,v,grade(u,v)-.121,w*.593*k,h*k,r.choice((stone,granite,stone)),r,worn=True)
        for j in range(107):
            a = r.uniform(0.,2*pi)
            u = x+w*cos(a)*r.uniform(.846,1.357)
            v = d+w*sin(a)*r.uniform(.49,.876)
            rush(bank,u,v,r.uniform(.234,.576),r,j%3==0)
        slab = rocks.draw('Silokallio',.0,.0,.0)
        for face in slab.data.polygons:
            face.use_smooth = True
        ob = bank.draw('Linden canopy • Horsmat',.0,.0,.0)
        ob['breeze'] = .31


def sailboats():
    group('19  •  Jollat')
    for x,d,k,a,canvas in ((14.93,51.461,.816,.416,'fff0cc'),(12.416,45.667,.559,-.316,'d06a3b'),
                           (-12.63,58.671,.613,-.594,'f4dcbd'),(-25.29,49.616,.957,.273,'fbead4'),
                           (29.91,43.38,.893,pi+.333,'f6f0cc')):
        b = city_parts()
        hull = []
        for z,w in ((-.216,.41),(.067,.9),(.271,1.)):
            hull.append([(u*k*w,v*k*w,z*k) for u,v in
                         ((-1.,-.193),(-.31,-.36),(.49,-.257),(1.07,0.),(.49,.257),(-.31,.36),(-1.,.193))])
        rings(b,hull,marble)
        b.vertical(.066*k,.0,.261*k,2.177*k,.021,basalt,n=5)
        for s in (-1,1):
            x0 = (.071+.071*s)*k
            width = k*(.873 if s<0 else .779)
            tall = k*(2.141 if s<0 else 1.876)
            p = (x0,.0,.417*k)
            q = (x0+width*s,-.131*k,.469*k)
            t = (x0,.0,tall)
            m = (x0+.36*width*s,-.22*k,.57*tall)
            for u,v in ((p,q),(q,t),(t,p)):
                panel(b,[u,v,m][::s],canvas if s<0 else marble)
        midbay.finish(b,x,d,sea,a)


landscape()
theatre()
skylights()
stairs()
foyer()
campus()
archipelago()
crossing()
walks()
forum()
gardens()
student_life()
summer_studio()
meadow()
bridge_cyclist()
riparian()
sailboats()

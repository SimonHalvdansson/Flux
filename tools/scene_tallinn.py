"""Tallinn. From the old west wall across the red roofs to Tallinn Bay.

The towers have their own foundations, galleries, loopholes and roofs.
The road beneath Väike-Kloostri is continuous through the three openings.
The view compresses the distances from the towers to Lai and the harbour.

The camera looks north-east, at a bearing of about 45 degrees. St Olaf shows
its tower end, and the town hall its south side with the spire at the far
eastern gable. Behind them come Fat Margaret, Linnahall and the ferry quays,
then the bay. The shore on the right runs from the song stage in Kadriorg to
Pirita and out to the tip of Viimsi. One metre in the frame stands for about
2.5 degrees of the real panorama. On that scale only the islands of Aegna and
Naissaar stand closer to the middle than they are.
"""
from math import atan2, ceil, hypot, radians
from random import Random
from civic import frieze, lathe, polygon, rings, strollers, tricolour
from city_districts import District
from hillside import aim_camera, foliage, key, moments

pitch = 9.817
sight = radians(pitch)
distance = focus*1.252
aim_camera(xyz(0,-distance*cos(sight),4.686+distance*sin(sight)),pitch,480)
import backdrop as bd
import bmesh
import bpy
sea = -1.961
oleviste = (1.562,15.321)
church_axis = -.922
towers = ((-24.586,10.421),(-16.751,2.724),(-7.421,-2.579),
          (-1.158,2.065),(6.493,5.376),(13.612,5.911),(22.691,9.376),
          (30.247,17.523))
# Radius, wall plate, roof pitch as rise, embrasures and mortar courses.
silhouettes = ((1.16,2.763,1.29,10,13),(1.211,3.609,1.724,11,17),
               (1.691,5.151,2.326,14,23),(1.086,3.383,1.223,10,16),
               (1.253,3.776,1.413,12,17),(1.116,3.063,1.221,9,12),
               (1.057,3.117,1.277,10,13),(1.363,3.571,1.347,12,15))
limestone = 'Paekivi'
corbel = 'Rävala'
sand = 'Raehoov'
grey = 'Vöönd'
flint = 'Rändkivi'
tile = 'Katusekivi'
red = 'Punane savi'
rust = 'Keraamika'
burnt = 'Klinker'
lime = 'Lubikrohv'
ivory = 'Hiline gootika'
dark = 'Laudis'
oak = 'Tamm'
sash = 'Raam'
iron = 'Sepis'
gold = 'Lehtkuld'
lead = 'Plii'
green = 'Roheline vask'
slate = 'Paattina'
copper = 'Tornikiiver'
shade = 'Laskeava'
light = 'Laternaõli'
amber = 'Latern'
dusk = 'Vitraaž'
earth = 'Toompark'
street = 'Munakivi'
surface(limestone,'dfc69f',.814,texture=('8b847e',(5.613,5.113,16.79),.025))
surface(corbel,'e8d8b1',.816,texture=('9f917c',(8.13,7.61,16.),.026))
surface(sand,'d4a47c',.842,texture=('9d6e55',(8.14,7.12,17.),.021))
surface(grey,'bdb3a1',.813,texture=('847d6e',(7.41,7.73,16.),.023))
surface(flint,'a19c90',.869,texture=('676161',(6.13,6.1,16.),.028))
surface(tile,'da6334',.696,texture=('983524',(11,13,11),.011))
surface(red,'c94d29',.642,texture=('7b2519',(11,13,11),.014))
surface(rust,'b7442c',.688,texture=('73251c',(13,11,11),.014))
surface(burnt,'ed803c',.701,texture=('ae4324',(11,13,11),.013))
surface(lime,'fff7da',.747,texture=('dcc59c',(6,7,9),.009))
surface(ivory,'f0deba',.747,texture=('bba073',(8,11,7),.008))
surface(dark,'623821',.731,texture=('261a18',(8,12,.846),.009))
surface(oak,'94603c',.694,texture=('542c19',(9,11,.673),.011))
surface(sash,'673021',.622,texture=('391a19',(9,11,.91),.006))
surface(iron,'4b4541',.415,.506,('171e23',(6,7,12),.003))
surface(gold,'ffcd61',.316,.481,('b46c22',(11,13,7),.001),.471)
surface(lead,'505360',.387,.442,('202739',(8,11,.792),.004))
surface(green,'659789',.441,.443,('376051',(11,13,1.42),.004))
surface(slate,'344c4e',.413,.381,('192734',(8,11,.752),.004))
surface(copper,'4a6a68',.388,.439,('24313a',(11,9,1.117),.004))
surface(shade,'18161e',.777)
surface(light,'ffda83',.341,.167,glow=3.207)
surface(amber,'efa253',.315,.214,('973e14',(11,13,.849),.003),1.914)
surface(dusk,'436076',.291,.394,('1b2637',(9,8,.617),.002),.114)
surface(earth,'8e983e',.886,texture=('445623',(.818,.737,.664),.062))
surface(street,'c8ad92',.831,texture=('826c5c',(14,16,11),.013))
stone = (limestone,grey,limestone,corbel,grey,limestone,flint,sand,corbel)
clay = (tile,red,tile,tile,burnt,rust,red)
panes = ('cool','smoke',amber,'honey',dusk,'curtain','cool',amber,'smoke')


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def panel(b,p,m):
    b.add(p,[tuple(range(len(p)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w*.5,y,z),(x+w*.5,y,z),(x+w*.5,y,z+h),(x-w*.5,y,z+h)],m)


def line(b,pts,r,m,n=5):
    for p,q in zip(pts,pts[1:]):
        b.tube(p,q,r,m,n=n)


def orb(b,x,y,z,r,m):
    lathe(b,x,y,[(z+r*h,r*w) for h,w in ((-1,.181),(-.691,.733),(0,1.),
                                          (.707,.727),(1.,.181))],m,8)


def wash(name,p,q,power,size,tint='ffca82'):
    ob = lamp(name,xyz(*p),power,size,tint,xyz(*q))
    for frame,phase in moments:
        dim = dict(day=.011,dawn=.317,evening=.117,dusk=.862,night=1.)
        key(ob.data,'energy',power*dim[phase],frame)


def street_z(x,d):
    # Lai descends toward the port. The masonry stands on a level terrace.
    coast = max(0.,min(1.,(d-7.214)/22.641))
    return -1.427*coast


def between(points,x):
    """Straight lines through (x, d) points."""
    for (a,b),(p,q) in zip(points,points[1:]):
        if x<=p:
            return b+(q-b)*max(0.,x-a)/(p-a)
    return points[-1][1]


def coast(x):
    # The quays, from the Seaplane Harbour to the road along the bay.
    return between(((-60.,48.),(-29.,47.4),(-18.,46.1),(-9.,45.2),(2.,44.4),(12.,44.9),
                    (26.,46.4),(36.,49.6),(60.,56.)),x)


def shore(x):
    # Open sea on the left. The beach comes from Kadriorg on the right and ends at Viimsi.
    return between(((-60.,81.5),(-5.4,81.5),(-3.6,80.4),(4.,78.6),(12.,75.6),(20.,71.8),
                    (28.,67.4),(36.,62.9),(44.,59.8),(60.,58.5)),x)


def landscape():
    group('06  •  Tallinna laht')
    # Rows of the ground meet where the slope of Lai begins and ends.
    steps = [-114.+121.214*i/98 for i in range(98)]+[7.214+22.641*i/19 for i in range(20)]
    def ground(i,j):
        x = (i-48)*1.074
        d = steps[j] if j<118 else 29.855+(coast(x)-29.855)*(j-117)/12
        return xyz(x,d,street_z(x,d))
    grid_mesh('Road bed',96,129,ground,earth)
    b = city_parts()
    for i in range(96):
        x = (i-48)*1.074
        d = coast(x)
        q = x+1.074
        v = coast(q)
        panel(b,[(x,d,sea-.371),(q,v,sea-.371),(q,v,-1.415),(x,d,-1.415)],grey)
        b.tube((x,d,-1.397),(q,v,-1.397),.107,corbel,n=6)
    b.draw('Sadama kai',0,0,0)
    def wave(i,j):
        x = (i-88)*.662
        d = coast(x)-.731
        d += (shore(x)+.42-d)*(j/124)**1.13
        a = sin(.713*x+.267*d)+.44*sin(.419*x-2.117*d)
        chop = .014*sin(8.316*d+2.479*a+1.067*x)+.011*sin(3.817*x-4.513*d)
        ripple = chop+.018*cos(3.493*d+x*.421+1.763*cos(.751*x+.114*d))
        return xyz(x,d,sea+ripple)
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .019
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .14
    grid_mesh('Inlet',176,124,wave,'Fjord')
    # The gulf goes on in the painted sky, behind the edge of the modelled water.
    # It keeps the blue of the bay, with little of the pale sky above the horizon in it.
    bd.water('Soome laht',near=74.,far=150.,level=sea-.05,top=.4118,deep='3f7ba3',haze=(0.,.08),sky=.05,glitter=.7)
    for node in bpy.data.objects['Valley • Soome laht'].data.materials[0].node_tree.nodes:
        if node.type=='MAP_RANGE' and abs(node.inputs['To Max'].default_value-.5)<.001:
            node.inputs['To Min'].default_value,node.inputs['To Max'].default_value = .05,.27
        if node.type=='MATH' and node.operation=='MULTIPLY' and abs(node.inputs[1].default_value-.34)<.001:
            node.inputs[1].default_value = .08


def point(x,z,r,h,t):
    """Two rising circular arcs through a pointed crown."""
    # t=0 is the apex and t=±1 gives the two springing points.
    k = max(.01,(h*h-r*r)/(2*r))
    return x+t*r,z+sqrt(max(0.,(k+r)**2-(k+r*abs(t))**2))


def pointed(b,x,y,z,w,h,rise,m,n=14):
    spring = z+h-rise
    crown = [point(x,spring,w*.5,rise,1.-2*i/n) for i in range(n+1)]
    panel(b,[(x-w*.5,y,z),(x+w*.5,y,z)]+[(u,y,t) for u,t in crown],m)


def surround(b,x,y,spring,r,h,band,m,n=14):
    for j in range(n):
        t = 2*j/n-1
        k = t+2/n
        pts = [point(x,spring,r+a*band,h+a*band,v) for a,v in
               ((0,t),(0,k),(1,k),(1,t))]
        polygon(b,pts,y,.143,m)


def lancet(b,x,y,z,w,h,m,*,trim=ivory,bars=1,band=.044):
    rise = min(h*.466,w*.811)
    spring = z+h-rise
    pointed(b,x,y-.017,z,w,h,rise,m,10)
    surround(b,x,y-.076,spring,w*.5,rise,band,trim,10)
    for s in (-1,1):
        b.block(x+s*.5*(w+band),y-.021,(z+spring)*.5,band,.106,spring-z,trim)
    b.block(x,y-.039,z,w+3*band,.144,band*1.447,trim)
    for i in range(1,bars):
        u = 2*i/bars-1.
        a,t = point(x,spring,w*.5,rise,u)
        b.block(a,y-.036,(z+t)*.5,.032,.051,t-z,trim)


def finial(b,x,y,z,h,*,cross=False):
    b.vertical(x,y,z,z+h,h*.039,iron,h*.014,n=6)
    orb(b,x,y,z+h*.433,h*.149,gold)
    if cross:
        b.vertical(x,y,z+h*.58,z+h,h*.029,gold,n=6)
        b.tube((x-h*.244,y,z+h*.826),(x+h*.244,y,z+h*.826),h*.027,gold,n=5)
    else:
        polygon(b,[(x-h*.146,z+h*.841),(x-h*.547,z+h*.763),(x-h*.814,z+h*.817),
                   (x-h*.534,z+h*.943),(x-h*.131,z+h*.94)],y-.018,.037,iron)
        b.block(x-h*.09,y,z+h*.845,h*.21,.047,h*.055,gold)


def arc(a,r,z):
    return r*sin(a),-r*cos(a),z


def sector(b,start,end,r,depth,z,h,m,n):
    """A true opening between adjoining pieces of the parapet."""
    rows = []
    for i in range(n+1):
        a = start+(end-start)*i/n
        rows.append([arc(a,r+t,z+u) for t,u in ((0,0),(-depth,0),(-depth,h),(0,h))])
    rings(b,rows,m)


def broken_courses(b,radius,z,h,rows,r):
    """Long beds of pale limestone with shorter, cooler rubble inserts."""
    for j in range(rows):
        n = r.randint(24,34) if radius>1.36 else r.randint(18,26)
        start = r.random()*pi
        for i in range(n):
            if r.random()<.42:
                continue
            a = start+2*pi*i/n
            t = 2*pi*(i+.933)/n+start
            w = radius+r.uniform(.009,.038)
            lo = z+h*(j+.057)/rows
            hi = z+h*(j+r.uniform(.859,.996))/rows
            for k in (0,.5):
                u = a+(t-a)*k
                v = u+(t-a)*.5
                panel(b,[arc(u,w,lo),arc(v,w,lo),arc(v,w,hi),arc(u,w,hi)],r.choice(stone))


def tiled_cone(b,z,r,h,seed,rich):
    """Overlapping rows of burnt clay. The courses narrow near the ridge."""
    rng = Random(seed)
    lathe(b,0,0,[(z-.107,r*.929),(z-.064,r*1.007),(z,r*1.017)],dark,36)
    lathe(b,0,0,[(z-.019,r),(z+h*.148,r*.816),(z+h,.041)],rust,40)
    rows = round(h*7.47) if rich else 7
    def roof(t):
        return r*(1.-t-.031*sin(t*pi))+.038
    for j in range(rows):
        lo,hi = j/rows,(j+1)/rows
        t = roof(lo)
        n = max(11,round(2*pi*t/(.134 if rich else .27)))
        for i in range(n):
            a,u = 2*pi*i/n,2*pi*(i+1)/n
            drop = rng.uniform(-.02,.011)*h/rows
            p = arc(a,t+.046,z+h*lo+drop-.017)
            q = arc(u,t+.046,z+h*lo+drop-.017)
            x = arc(a,roof(hi)+.016,z+h*hi+.014)
            y = arc(u,roof(hi)+.016,z+h*hi+.014)
            panel(b,[p,q,y,x],rng.choice(clay))
    for j in range(10):
        a = pi*j/5
        line(b,[arc(a,roof(i/6)+.039,z+h*i/6) for i in range(7)],.029,rust,5)
    b.vertical(0,0,z+h-.041,z+h+.046,.092,iron,.064,n=8)
    finial(b,0,0,z+h,.364 if rich else .257)


def tower(index):
    x,d = towers[index]
    radius,top,rise,bays,count = silhouettes[index]
    base = street_z(x,d)
    rich = 1<=index<=4
    b = city_parts()
    r = Random(711+index*107)
    ledge = top-min(1.296,top*.279)
    lathe(b,0,0,[(-.319,radius+.067),(.147,radius+.071),(.681,radius),
                  (ledge-.087,radius)],limestone,40)
    broken_courses(b,radius,.579,ledge-.686,count,r)
    lathe(b,0,0,[(ledge-.116,radius),(ledge+.036,radius+.093),
                  (ledge+.174,radius+.079)],corbel,40)
    # Slots let the warm interior read as a recess at all viewing angles.
    t = radius+.041
    b.vertical(0,0,ledge+.136,top-.111,t-.287,shade,n=bays*2)
    for i in range(bays):
        u = 2*pi*i/bays
        delta = pi*.291/bays
        sector(b,u+delta,u+2*pi/bays-delta,t,.273,ledge+.143,
               top-ledge-.336,limestone,4)
        m = amber if (i*7+index)%5 in (1,2) else 'curtain' if i%3 else 'cool'
        sector(b,u-delta,u+delta,t-.19,.067,ledge+.146,top-ledge-.333,m,3)
        sector(b,u-delta-.029,u+delta+.029,t+.021,.327,ledge+.145,.071,grey,3)
        sector(b,u-delta-.056,u+delta+.056,t+.039,.337,top-.293,.104,corbel,3)
        for sign in (-1,1):
            a = u+delta*sign
            b.tube(arc(a,t-.013,ledge+.133),arc(a,t-.013,top-.226),.031,grey,n=5)
        if i%2==index%2:
            b.tube(arc(u,t-.084,ledge+.134),arc(u,t-.084,top-.276),.021,iron,n=4)
    lathe(b,0,0,[(top-.224,t+.011),(top-.079,t+.043),(top-.044,t+.079)],limestone,40)
    lathe(b,0,0,[(top-.114,t+.107),(top-.072,t+.107)],dark,40)
    for j in range(bays*2):
        a = j*pi/bays
        b.tube(arc(a,t-.046,top-.198),arc(a,t+.157,top-.069),.047,dark,n=4)
    # Narrow loopholes at staggered heights below the fighting gallery.
    for j in range(7):
        a = 2*pi*(j+.447)/7
        z = ledge-(.667 if j%2 else 1.071)
        extent = .066/radius
        sector(b,a-extent,a+extent,radius+.054,.042,z,.391,shade,1)
        sector(b,a-extent*1.81,a+extent*1.81,radius+.067,.102,z+.347,.084,corbel,2)
        if j%3==1:
            sector(b,a-extent*.421,a+extent*.421,radius+.061,.027,z+.028,.269,amber,1)
    tiled_cone(b,top,radius+.177,rise,1781+index*179,rich)
    b.draw(('Müür • Torn','Müür • Madal','Nunnatorn','Saunatorn',
            'Kuldjala torn','Nunnadetagune','Loewenschede','Köismäe')[index],x,d,base)


def passage(b,x,y,depth,w,top,rise,h):
    """Continuous pointed vault. No face across the passage to the street."""
    spring = top-rise
    n = 16
    for i in range(n):
        p,z = point(x,spring,w*.5,rise,2*i/n-1)
        q,t = point(x,spring,w*.5,rise,2*(i+1)/n-1)
        for side in (-1,1):
            v = y+depth*.5*side
            pts = [(p,v,z),(q,v,t),(q,v,h),(p,v,h)]
            panel(b,pts if side<0 else pts[::-1],limestone)
        panel(b,[(p,y-depth*.5,z),(p,y+depth*.5,z),
                 (q,y+depth*.5,t),(q,y-depth*.5,t)],grey)
    f = y-depth*.5
    surround(b,x,f-.087,spring,w*.5,rise,.129,corbel)
    for s in (-1,1):
        u = x+s*(w*.5+.064)
        b.block(u,f-.017,spring*.5,.118,.147,spring,corbel)
        b.block(u,f-.034,spring,.173,.181,.087,grey)
    b.block(x,f-.064,top+.067,.186,.122,.193,sand)


def chamber(b,w,h,k):
    dep = .719
    if k==2:
        spans = [(-1.517,.667,1.284,.481),(0.,1.933,1.976,1.079),
                 (1.517,.667,1.284,.481)]
        left = -w*.5
        for x,width,top,rise in spans:
            right = x-width*.5
            b.block((left+right)*.5,0,(h-.317)*.5,right-left,dep,h+.317,limestone)
            passage(b,x,0.,dep,width,top,rise,h)
            left = x+width*.5
        b.block((left+w*.5)*.5,0,(h-.317)*.5,w*.5-left,dep,h+.317,limestone)
        for x in (-2.221,2.221):
            b.block(x,-.416,.637,.339,.316,1.311,grey)
            b.block(x,-.433,1.298,.397,.361,.117,corbel)
            b.block(x,-.471,1.516,.244,.217,.371,sand)
            b.block(x,-.511,1.511,.199,.147,.256,amber)
            b.block(x,-.479,1.717,.287,.277,.083,iron)
    else:
        b.block(0,0,(h-.481)*.5,w,dep,h+.481,limestone)
    r = Random(723+k)
    for j in range(13):
        count = round(w/.429)
        for i in range(count):
            x = w*((i+.486+.5*(j%2))/count-.5)
            z = (j+.471)*h/13
            if (k==2 and abs(x)<2.171 and z<2.18) or r.random()<.47:
                continue
            b.block(x,-dep*.5,z,w/count*r.uniform(.671,.966),r.uniform(.031,.117),
                    h/13*r.uniform(.717,.99),r.choice(stone))
    b.block(0,0,h+.033,w,dep+.077,.116,corbel)
    bays = round(w/.618)
    for i in range(bays):
        x = w*((i+.5)/bays-.5)
        step = w/bays
        # Splayed firing slit and a recessed wooden parapet.
        b.block(x,-.23,h+.262,step*.711,.264,.386,limestone)
        b.block(x,-.217,h+.437,step*.759,.297,.069,corbel)
        b.block(x,0,h+.283,step,.053,.451,dark)
        b.block(x,dep*.5+.043,h+.259,.046,.046,.629,oak)
        b.tube((x,.316,h-.347),(x,.721,h+.036),.057,dark,n=4)
    b.block(0,.567,h+.037,w,.614,.103,dark)
    b.block(0,.691,h+.468,w,.063,.056,oak)
    b.block(0,-.119,h+.492,w,.613,.076,dark)
    # A shallow clay cap with uneven tiles on each side.
    for j in range(round(w/.201)):
        count = round(w/.201)
        x = w*(j/count-.5)
        t = x+w/count+.002
        for sign in (-1,1):
            v = .053+.539*sign
            pts = [(x,v,h+.501),(t,v,h+.501),(t,.057,h+.736),(x,.057,h+.736)]
            panel(b,pts if sign<0 else pts[::-1],r.choice(clay))
    b.tube((-w*.5,.057,h+.747),(w*.5,.057,h+.747),.044,rust,n=6)


def wall_frame(i):
    a,b = towers[i]
    x,d = towers[i+1]
    return (a+x)*.5,(b+d)*.5,atan2(d-b,x-a),hypot(x-a,d-b)


def walls():
    group('07  •  Tornide väljak')
    for i in range(len(towers)):
        tower(i)
    for i in range(len(towers)-1):
        x,d,a,width = wall_frame(i)
        b = city_parts()
        chamber(b,width,(1.791,2.017,2.179,1.957,1.842,1.913,2.114)[i],i)
        b.draw('Linnamüür • Kaitsekäik',x,d,street_z(x,d),a)
    wash('Nunna',(-10.973,-6.738,.914),(-7.411,-2.61,3.13),127,3.737)
    wash('Sauna',(-.117,-1.163,.673),(-1.13,2.056,2.26),76,3.021)
    wash('Kuldjala',(5.419,1.548,.574),(6.428,5.351,2.474),99,3.116)
    wash('Väike-Kloostri',(-2.696,-2.749,2.974),(-4.238,-.173,1.413),56,2.741)
    for i,power in ((2,84.),(3,39.),(4,61.)):
        x,d = towers[i]
        radius,height,rise = silhouettes[i][:3]
        lamp_z = height+rise*.363
        wash('Katusevalgus',(x-1.993,d-radius-1.714,lamp_z),
             (x,d,lamp_z-.087),power,2.379,'ffcb8a')


def tiled_spire(b,x,d,z,r,h,mats,seed):
    """Eight steep copper planes with standing seams and weathered repairs."""
    lathe(b,x,d,[(z,r*.979),(z+.038*h,r),(z+h,.009)],mats[0],8,pi/8)
    rng = Random(seed)
    def p(a,t):
        rad = r*(1.-t+.048*(1.-t)**2)+.017
        return x+cos(a)*rad,d+sin(a)*rad,z+h*t
    for i in range(8):
        a = (i+.5)*pi/4
        k = a+pi/4
        n = max(4,round(h*2.481))
        for j in range(n):
            t,u = j/n,(j+1)/n
            panel(b,[p(a,t),p(k,t),p(k,u),p(a,u)],rng.choice(mats))
        b.tube(p(a,0),p(a,1),r*.026,lead,r*.013,n=5)


def church_part(b,u=0.,v=0.,a=0.):
    x,d = rotate(*oleviste,church_axis,u,v)
    b.draw('Oleviste kirik',x,d,street_z(*oleviste),church_axis+a)


def rosette(b,x,y,z,r):
    b.tube((x,y+.039,z),(x,y,z),r,dusk,n=14)
    for j in range(7):
        a = j*pi*2/7
        b.tube((x,y-.019,z),(x+r*cos(a),y-.019,z+r*sin(a)),.014,lime,n=4)
    line(b,[(x+r*cos(i*pi/9),y-.019,z+r*sin(i*pi/9)) for i in range(19)],
         .024,ivory,5)


def olafs_tower():
    b = city_parts()
    w = 1.781
    top = 4.773
    b.block(0,0,2.127,w,w,5.194,lime)
    for z,dep,m in ((.38,.144,ivory),(1.193,.078,lime),(3.236,.073,ivory),
                    (4.541,.047,ivory),(4.651,.108,lime),(4.722,.101,ivory),
                    (4.791,.089,lead)):
        b.block(0,0,z,w+dep*1.49,w+dep*1.49,dep,m)
    for sx in (-1,1):
        for sy in (-1,1):
            x,d = sx*.827,sy*.827
            b.block(x,d,4.617,.229,.229,.537,lime)
            b.vertical(x,d,4.811,4.944,.156,lead,n=8)
            tiled_spire(b,x,d,4.929,.166,1.026,(slate,copper,lead),17+sx+sy)
            orb(b,x,d,5.971,.039,gold)
    # Dark octagonal steeple with a narrow observation rail below the eaves.
    tiled_spire(b,0,0,4.789,.914,4.966,(slate,slate,copper,lead,slate),263)
    for i in (1,3,6):
        a = (i+.5)*pi/4
        for j in (2,7,9):
            t = (j+.217)/12
            r = .963*(1.-t)+.036
            pts = [(cos(v)*(r-h*.183),sin(v)*(r-h*.183),4.789+t*4.966+h)
                   for h,v in ((0,a),(0,a+.373),(.311,a+.373),(.311,a))]
            panel(b,pts,green)
    finial(b,0,0,9.723,.373,cross=True)
    church_part(b)
    for i in range(4):
        b = city_parts()
        y = -w*.5
        for j in (-1,0,1):
            x = .411*j
            lancet(b,x,y,3.611,.236,.751,shade,trim=ivory,band=.051)
            for k in range(4):
                b.block(x,y-.036,3.661+k*.116,.219,.051,.044,dark)
            for k in range(2):
                b.block(x+(k-.5)*.166,y-.061,3.887,.017,.038,.447,sash)
        if i==0:
            lancet(b,0,y,.076,.846,1.224,dark,trim=ivory,band=.109)
            lancet(b,0,y,1.424,.987,1.576,dusk,trim=ivory,bars=5,band=.061)
            rosette(b,0,y-.087,2.531,.243)
        else:
            for j in (-1,1):
                lancet(b,.277*j,y,2.553,.321,.531,dusk,trim=ivory,band=.047)
                lancet(b,.277*j,y,1.514,.301,.743,dusk,trim=ivory,band=.047)
        for k in range(9):
            x = (k-4)*.184
            b.block(x,y-.071,4.609,.057,.103,.128,ivory)
            b.vertical(x,y-.099,4.831,4.976,.014,iron,n=4)
        b.block(0,y-.101,4.974,1.617,.033,.031,iron)
        church_part(b,a=i*pi/2)


def roof(b,half,a,c,eave,top,m,trim):
    for sign in (-1,1):
        x = half*sign
        outline = [(x,a,eave),(x,c,eave),(0,c,top),(0,a,top)]
        panel(b,outline if sign>0 else outline[::-1],m)
        b.block(x,.5*(a+c),eave,.079,c-a,.081,trim)
        n = round((c-a)/.211)
        for j in range(n+1):
            t = a+(c-a)*j/n
            b.tube((x,t,eave),(0,t,top),.016,trim,n=4)
    for i,d in enumerate((a,c)):
        pts = [(-half,d,eave),(half,d,eave),(0,d,top)]
        panel(b,pts if i==0 else pts[::-1],lime)
    b.tube((0,a,top),(0,c,top),.041,trim,n=6)


def olafs_nave():
    b = city_parts()
    b.block(0,2.427,.819,3.394,5.667,2.443,lime)
    b.block(0,2.871,1.976,1.841,4.927,1.617,lime)
    roof(b,1.041,.278,5.343,2.712,4.09,slate,copper)
    for s in (-1,1):
        outline = [(1.784*s,-.472,2.),(1.784*s,5.327,2.),
                   (.772*s,5.327,2.774),(.772*s,-.472,2.774)]
        panel(b,outline if s>0 else outline[::-1],copper)
        for y in (-.468,5.316):
            pts = [(.773*s,y,2.),(1.784*s,y,2.),(.773*s,y,2.774)]
            panel(b,pts if s*y<0 else pts[::-1],ivory)
        b.block(1.743*s,2.429,2.017,.101,5.871,.066,ivory)
        for j in range(17):
            y = -.466+j*.362
            b.tube((1.781*s,y,2.),(.772*s,y,2.779),.021,slate,n=4)
        for j in range(6):
            y = -.348+j*1.101
            for z,dep,h in ((.181,.356,.981),(.983,.271,.767),(1.587,.213,.512)):
                b.block(s*1.697,y,z,dep,.183,h,ivory)
            b.block(s*1.697,y,.667,.381,.204,.067,lime)
            b.block(s*1.697,y,1.348,.293,.201,.054,lime)
        tiled_spire(b,1.619*s,-.298,2.096,.164,.926,(slate,lead,copper),336)
        orb(b,1.619*s,-.298,3.076,.053,gold)
        lancet(b,1.291*s,-.411,.519,.391,1.217,dusk,bars=2)
    # Polygonal choir and the tiny chapel with its own roof lantern.
    choir = [(cos(j*pi/6),sin(j*pi/6)) for j in range(7)]
    rings(b,[[(1.477*x,5.193+1.568*y,z) for x,y in choir]
             for z in (-.436,2.331)],lime)
    for a,c in zip(choir,choir[1:]):
        panel(b,[(a[0]*1.569,5.193+1.683*a[1],2.287),
                 (c[0]*1.569,5.193+1.683*c[1],2.287),(0,5.134,3.893)],slate)
        b.vertical(1.461*a[0],5.216+1.581*a[1],-.346,2.171,.137,ivory,n=5)
    b.block(1.671,4.698,.891,1.019,1.783,2.386,lime)
    b.vertical(1.687,4.413,1.972,2.279,.477,ivory,n=8)
    tiled_spire(b,1.687,4.413,2.268,.556,.771,(slate,green,copper),841)
    tiled_spire(b,1.687,4.413,2.941,.117,.711,(slate,copper),148)
    finial(b,1.687,4.413,3.629,.194,cross=True)
    church_part(b)
    for sign in (-1,1):
        b = city_parts()
        for i in range(5):
            y = sign*(.203+1.101*i)
            lancet(b,y,-1.696,.429,.619,1.317,amber if i in (0,3) else dusk,bars=3)
            if sign>0 and i>2:
                lancet(b,y,-2.18,.361,.499,1.341,dusk,bars=2)
        church_part(b,a=sign*pi/2)


def church():
    group('08  •  Oleviste')
    olafs_tower()
    olafs_nave()
    wash('Oleviste',(1.77,11.376,2.636),(1.413,15.186,3.127),143,3.673,'ffda94')
    wash('Kabel',(7.824,13.314,.84),(5.973,16.277,1.138),73,2.547)


sail = 'Purjeriie'
hull = 'Piire'
sea_blue = 'Laev'
surface(sail,'fff9db',.712,texture=('c4c1b8',(3,7,.911),.009))
surface(hull,'1f3448',.462,.367,('0c1d29',(1.31,7,11),.004))
surface(sea_blue,'2676a9',.357,.366,('163659',(1.456,7,11),.004))
bay = District('Tallinna laht • Purjekad',819,.179)


def yacht(x,d,k,a,colour):
    b = city_parts()
    outline = [(-.917,.216),(-1.014,0),(-.917,-.216),(-.273,-.259),
               (.521,-.171),(1.112,0),(.521,.171),(-.273,.259)]
    def plank(z,s):
        return [(u*k*s,v*k*s,z*k) for u,v in outline]
    rings(b,[plank(-.047,.736),plank(.073,.919)],hull)
    rings(b,[plank(.069,.919),plank(.172,1.)],sail)
    b.block(-.191*k,0,.183*k,.734*k,.41*k,.174*k,colour)
    b.block(-.197*k,0,.311*k,.683*k,.334*k,.117*k,sail)
    b.vertical(.141*k,0,.157*k,2.739*k,.023*k,iron,.014*k,n=5)
    for sign in (-1,1):
        foot = .339 if sign>0 else .436
        tack = 2.146 if sign>0 else 2.67
        beam = .861 if sign>0 else 1.107
        # Seams share vertices on a gently filled sail. The narrow slot
        # between jib and mainsail stays open from either camera.
        def cloth(i,j):
            t,u = i/9,j/7
            px = .141+sign*(.03+beam*t*(1.-u)**.917)
            depth = -.243*sin(pi*t)*(1.-u)-.187*t*(1.-u)
            z = foot+(tack-foot)*u+.067*sin(pi*t)*(1.-u)
            return px*k,depth*k,z*k
        for j in range(7):
            for i in range(9):
                pts = [cloth(i,j),cloth(i+1,j),cloth(i+1,j+1),cloth(i,j+1)]
                if j==6:
                    pts.pop()
                panel(b,pts if sign>0 else pts[::-1],colour if j==1 and sign<0 else sail)
        line(b,[cloth(9,i) for i in range(8)],.013*k,'linen',4)
        b.tube(((.141+sign*beam)*k,0,.192*k),(.141*k,0,2.614*k),.009*k,'linen',n=4)
    b.vertical(.141*k,0,2.717*k,2.81*k,.032*k,light,n=5)
    bay.finish(b,x,d,sea,a)


def ferry(x,d,a):
    """White island ferry with side ports, an open stern and a blue funnel."""
    b = city_parts()
    shape = [(-3.248,-.681),(1.616,-.729),(2.927,-.494),(3.341,0),
             (2.927,.494),(1.616,.729),(-3.248,.681)]
    def section(k,z):
        return [(u*k,v*k,z) for u,v in shape]
    rings(b,[section(.916,-.124),section(1.,.081),section(1.,.387)],sea_blue)
    rings(b,[section(1.,.351),section(1.,.829)],sail)
    for y in (-.713,.713):
        for i in range(19):
            b.block(-2.934+i*.236,y,.651,.136,.137,.101,hull)
    for z,w,q in ((.949,5.211,-.313),(1.216,4.721,-.084),(1.474,2.942,.443)):
        b.block(q,0,z,w,1.133,.269,sail)
        for sign in (-1,1):
            b.block(q,sign*.581,z,w-.387,.044,.114,'cool')
            for i in range(17):
                u = q+(i/16-.5)*(w-.424)
                b.block(u,sign*.601,z,.067,.052,.137,
                        'honey' if i%4 in (1,2) else sail)
    b.block(-1.341,0,1.598,.641,.69,.619,sea_blue)
    b.block(-1.341,0,1.889,.672,.696,.144,hull)
    b.vertical(1.417,0,1.528,2.221,.039,ivory,.016,n=6)
    b.block(1.417,0,2.013,.391,.13,.086,sail)
    b.vertical(1.417,0,2.237,2.291,.044,light,n=5)
    bay.finish(b,x,d,sea,a).scale = (.86,)*3


def shipping():
    group('09  •  Meri')
    for x,d,k,a,m in ((-29.4,60.1,.633,.134,sea_blue),(-19.3,66.4,.581,-.227,sail),
                      (-14.1,57.6,.739,-.191,sea_blue),(-10.8,72.8,.431,.237,sail),
                      (3.9,69.2,.507,2.897,sea_blue),(17.7,61.4,.561,.223,red),
                      (26.9,58.7,.637,-.234,sail),(33.9,57.2,.584,2.661,sail)):
        yacht(x,d,k,a,m)
    # Out to the gulf and across to Helsinki.
    ferry(-6.1,66.3,2.61)


# The arcade faces the square to the north. From here the hall turns its plain side to the viewer.
hall = (10.8,13.3)
hall_axis = -2.53
raekoda = District('Tallinna raekoda',443,.086)


def old_thomas(b,x,d,h):
    b.vertical(x,d,h-.207,h+.664,.026,iron,.016,n=6)
    orb(b,x,d,h+.087,.096,gold)
    for s in (-1,1):
        b.tube((x+s*.081,d,h+.149),(x,d,h+.291),.031,iron,n=5)
    b.vertical(x,d,h+.247,h+.426,.087,iron,.063,n=6)
    orb(b,x,d,h+.511,.063,gold)
    b.tube((x-.247,d,h+.393),(x+.213,d,h+.382),.024,gold,n=5)
    b.vertical(x+.197,d,h+.244,h+.773,.017,gold,n=5)
    polygon(b,[(x+.21,h+.564),(x+.427,h+.548),(x+.651,h+.676),
               (x+.383,h+.703),(x+.21,h+.753)],d-.013,.027,gold)


def town_hall():
    group('10  •  Raekoja plats')
    b = city_parts()
    w,dep = 6.671,2.719
    y = -dep*.5
    b.block(0,.231,1.267,w,dep-.462,3.136,limestone)
    b.block(0,0,2.016,w,dep,1.614,limestone)
    for i in range(8):
        x = ((i+.5)/8-.5)*w
        lancet(b,x,y+.024,.061,.673,1.071,shade,trim=corbel,band=.091)
        b.block(x-.41,y-.097,.544,.158,.391,1.363,corbel)
        b.block(x-.41,y-.173,.864,.241,.347,.093,grey)
        b.block(x-.41,y-.187,.096,.25,.311,.294,sand)
        lancet(b,x,y-.013,1.666,.374,.741,panes[(i+2)%9],trim=ivory,bars=2)
    b.block(w*.5-.067,y-.097,.562,.147,.393,1.331,corbel)
    for s in (-1,1):
        b.block(0,y*s,2.801,w,.196,.121,corbel)
        for i in range(23):
            b.block(w*((i+.5)/23-.5),y*s,2.933,.177,.236,.271,limestone)
        pts = [(-w*.5,y*s,2.731),(w*.5,y*s,2.731),(w*.5,0,4.286),(-w*.5,0,4.286)]
        panel(b,pts if s>0 else pts[::-1],tile)
        for i in range(39):
            x = w*((i+.5)/39-.5)
            b.tube((x,y*s,2.731),(x,0,4.287),.023,red,n=4)
        x = w*.5*s
        pts = [(x,y,2.74),(x,-y,2.74),(x,0,4.327)]
        panel(b,pts if s>0 else pts[::-1],limestone)
        for j in (-1,1):
            b.tube((x,y*j,2.719),(x,0,4.327),.083,corbel,n=6)
    # Slender octagonal bell turret, open timber lantern and weather vane.
    x,d = -2.989,-1.166
    lathe(b,x,d,[(.946,.361),(1.416,.414),(1.61,.367),
                 (4.726,.361),(5.014,.491)],corbel,8,pi/8)
    for i in range(8):
        a = i*pi/4
        u,v = x+.337*cos(a),d+.337*sin(a)
        b.vertical(u,v,4.263,4.746,.069,dark,n=6)
        b.vertical(u,v,5.417,5.947,.046,green,n=5)
    lathe(b,x,d,[(4.983,.579),(5.076,.581),(5.361,.359),
                 (5.464,.447)],lead,8,pi/8)
    lathe(b,x,d,[(5.893,.436),(5.97,.46),(6.219,.286),
                 (6.383,.101),(6.447,.206),(6.571,.126),(6.797,.044)],copper,8)
    b.vertical(x,d,5.489,5.741,.146,iron,.081,n=8)
    old_thomas(b,x,d,6.727)
    raekoda.finish(b,*hall,street_z(*hall),hall_axis)
    wash('Raekoda',(12.71,10.57,.683),(11.51,12.34,1.814),47,2.861)
    wash('Raekoja torn',(14.31,14.83,4.713),(12.58,15.97,5.371),53,.987)


gate_x,gate_d,gate_axis,_ = wall_frame(2)


def gate(y):
    return rotate(gate_x,gate_d,gate_axis,0,y)


# The approach is straight where the three paths pass under the wall.
turns = ((-4.63,-119.),(-4.17,-107.),(-4.,-91.),(1.821,-78.),(2.17,-69.),
         (-4.14,-59.),(-3.62,-52.),(1.771,-41.),(2.526,-32.742),(-2.223,-25.08),
         (-2.546,-21.4),(-.79,-17.094),(1.357,-12.674),(1.428,-9.427),
         gate(-6.1),gate(-3.7),gate(0),gate(3.4),gate(8.4),gate(12.))


def avenue(d):
    for i,((x,v),(u,w)) in enumerate(zip(turns,turns[1:])):
        if d<=w:
            a,b = turns[max(0,i-1)]
            p,q = turns[min(len(turns)-1,i+2)]
            l,r = (u-a)/(w-b),(p-x)/(q-v)
            t = (d-v)/(w-v)
            return (x+(u-x)*ease(t)+(w-v)*t*(1.-t)*(l*(1.-t)-r*t))
    return turns[-1][0]


def heading(d):
    return atan2(avenue(d-.025)-avenue(d+.025),.05)


def along(d,offset):
    return rotate(avenue(d),d,heading(d),offset,0)


def intersects(one,two,margin=.142):
    """Separating axes for the plots, ramparts and curving right of way."""
    x,d,w,dep,a = one
    u,v,width,depth,b = two
    dx,dy = x-u,d-v
    if abs(dx)>10 or abs(dy)>10:
        return False
    c,s = abs(cos(a-b)),abs(sin(a-b))
    for h,k,half,side,angle in ((w,width*c+depth*s,dep,depth*c+width*s,a),
                                 (width,w*c+dep*s,depth,dep*c+w*s,b)):
        if 2.*abs(dx*cos(angle)+dy*sin(angle))>h+k+2.*margin:
            return False
        if 2.*abs(dy*cos(angle)-dx*sin(angle))>half+side+2.*margin:
            return False
    return True


def landmarks():
    result = [(*rotate(*oleviste,church_axis,.233,2.871),4.376,7.916,church_axis),
              (*hall,6.803,3.146,hall_axis)]
    for i,(x,d) in enumerate(towers):
        extent = 2.*silhouettes[i][0]+.261
        result.append((x,d,extent,extent,0.))
        if i:
            a,b,angle,w = wall_frame(i-1)
            result.append((a,b,w,1.819,angle))
    for i in range(-112,9,2):
        result.append((avenue(i),i,4.514,3.226,heading(i)))
    return result


facades = ('white','rose','cream','white','sage','ochre','blue','cream',
           'redbrick','terracotta','stone','white','ochre','white')
rooftops = (red,tile,tile,rust,burnt,'redtile','tile',red,red,'slate',tile)
upper = District('Toompea',35,.013,spaced_dormers=True)
inner = District('Vanalinn',151,.067,spaced_dormers=True)
merchants = District('Lai ja Pikk',912,.153,spaced_dormers=True)
harbour = District('Sadama',711,.251)


def high_gable(region,foot,z,h,rise,wall,stepped):
    x,d,w,dep,a = foot
    b = city_parts()
    f = -.5*dep-.041
    trim = ivory if wall=='white' else lime
    if stepped:
        for j in range(5):
            height = rise*(j+.879)/5
            width = (1.001-j*.196)*w
            b.block(0,f,h+height-.104*rise,width,.104,.252*rise,wall)
            for s in (-1,1):
                b.block((.459-j*.098)*w*s,f,h+height+.027*rise,.126*w,.14,.038*rise,trim)
    else:
        for s in (-1,1):
            b.tube((.504*w*s,f,h),(0,f,h+rise),.042,trim,n=4)
    # Door to the loft with a projecting oak lifting beam.
    pane(b,0,f-.066,h+.092*rise,.164*w,.369*rise,sash)
    b.block(0,f-.084,h+.314*rise,.02,.023,.441*rise,oak)
    b.block(0,f-.129,h+.647*rise,.058,.356,.071,dark)
    pane(b,0,f-.068,h+.767*rise,.091*w,.143*rise,shade)
    for s in (-1,1):
        pane(b,.218*w*s,f-.063,h+.094*rise,.062*w,.183*rise,shade)
    region.finish(b,x,d,z,a)


def building(foot,h,rise,style,r):
    x,d,w,dep,a = foot
    region = harbour if d>24 else merchants if d>11 else inner if d>-10 else upper
    floors = max(1,round(h/(.914 if d>15 else 1.153)))
    wall = r.choice(facades)
    roof = r.choice(rooftops)
    z = street_z(x,d)-(.117 if d>5 else .039)
    region.house(x,d,z,w,dep,h,floors,wall,roof,a,style=style,rise=rise,
                 dormers=d<23 and r.random()<.616,chimneys=r.choice((1,1,1,2)),
                 trim=lime if r.random()<.67 else ivory)
    if style=='front' and -101.<d<23.:
        variant = r if d>-68. else Random(round(x*1282+d*968))
        high_gable(region,foot,z,h,rise,wall,variant.random()<.313)
    if d<-2. and abs(x)<27. or (abs(x)<14. and d<15.):
        details(region,foot,z,h,floors,rise,style,roof)


def colonnade(plots,seed,y,x0,x1,angle,scale):
    r = Random(seed)
    x = x0
    while x<x1:
        w = r.uniform(1.91,3.297)*scale
        dep = r.uniform(2.13,2.981)*scale
        u = x+w*.5
        d = y+(u-(x0+x1)*.5)*sin(angle)+r.uniform(-.23,.19)
        a = angle+r.uniform(-.07,.07)
        x += w+r.uniform(.27,.613)
        candidate = (u,d,w,dep,a)
        if -9.4<u<1.3 and d>12.:
            # The green slope between the last houses and the Great Coast Gate.
            continue
        if any(intersects(candidate,other) for other in plots):
            continue
        h = r.uniform(1.917,3.167)*scale
        rise = r.uniform(1.081,1.793)*scale
        style = r.choice(('front','front','gable','gable','gable','hip'))
        if d>21.:
            h *= .913+.187*sin(.274*u+.411*d)
            rise *= .961+.141*cos(d+.749*u)
        if abs(u-2.8)<4.367 and 5.<d<15.:
            h,rise = h*.579,rise*.673
        if abs(u-14.1)<5.36 and 5.<d<13.:
            h,rise = h*.714,rise*.716
        if (-18.4<u<-12. and -17.<d<-.7) or (17.9<u<24.7 and -8.<d<4.):
            h,rise = h*.57,rise*.623
        if -10.<u<-4. and -30.<d<-18.:
            h,rise = h*.671,rise*.786
        plots.append(candidate)
        building(candidate,h,rise,style,r)


def old_town(plots):
    group('11  •  Vanalinn')
    for i,(d,x0,x1,a,k) in enumerate((
            (4.78,-26.,-8.,-.257,1.),(6.3,-8.,6.,.251,.916),(9.43,4.,21.,.157,.934),
            (12.77,19.,27.,.271,.833),(9.704,-24.,-3.,-.216,.913),
            (13.917,-29.,-1.,.061,.973),(17.481,-33.,-7.,.103,.807),
            (17.626,-9.,21.,-.147,.916),(17.433,20.,29.,.069,.941),
            (20.863,-23.,11.,.119,.91),(21.11,11.,41.,-.034,.843),
            (24.771,-15.,21.,.091,.813),(24.318,21.,42.,.017,.762),
            (10.283,-42.,-25.,.147,1.071),(15.56,-38.,-29.,-.322,1.061),
            (18.042,-36.,-21.,-.073,.887),(22.715,-41.,-14.,.161,.816),
            (17.417,31.,41.,-.174,1.))):
        colonnade(plots,459+i,d,x0,x1,a,k)


def street_level(d,offset,h):
    x,y = along(d,offset)
    return (x,y,street_z(x,y)+h)


def paving():
    group('12  •  Väike-Kloostri')
    b = city_parts()
    # Paved town behind the park. It comes up to the inner face of the wall.
    for i in range(-83,83):
        x = i*.53
        # Grass begins at the foot of the slope by the Coast Gate.
        end = 12.4 if -9.6<x<1.2 else 25.6
        def edge(u,j):
            start = .476+3.941*ease((u+4.231)/10.)
            d = start+(7.214-start)*j/4. if j<4 else 7.214+(end-7.214)*(j-4)/8.
            return (u,d,street_z(u,d)+.016)
        for j in range(12):
            panel(b,[edge(x,j),edge(x+.53,j),edge(x+.53,j+1),edge(x,j+1)],street)
    b.draw('Ground cover • Pikk',0,0,0)
    b = city_parts()
    pavement = ((-2.11,-1.159,limestone),(-1.159,-1.099,ivory),
                (-1.099,1.099,'stone'),(1.099,1.159,ivory),(1.159,2.11,limestone))
    for i in range(-570,38):
        v,w = i*.2,(i+1)*.2
        for low,high,m in pavement:
            panel(b,[street_level(v,low,.031),street_level(v,high,.031),
                     street_level(w,high,.031),street_level(w,low,.031)],m)
    b.draw('Ground cover • Nunne',0,0,0)
    r = Random(744)
    b = city_parts()
    palette = ('998678','8b8078','988874','ae997f','8d8178','afa393',
               'b4a190','998b84','b6a38e','a9a29a','8d8885')
    for i in range(-759,48):
        v = i*.15
        shift = (i%2)*.098
        for j in range(-5,6):
            u = j*.197+shift
            width = r.uniform(.159,.196)
            q = u+width*.5
            l = u-width*.5
            h = r.uniform(.036,.044)
            pts = [street_level(v+.006,l,h),street_level(v+.006,q,h),
                   street_level(v+.143,q,h),street_level(v+.143,l,h)]
            panel(b,pts,r.choice(palette))
    b.draw('Ground cover • Munakivid',0,0,0)


def gardens(plots):
    group('13  •  Toompea nõlv')
    for i,(y,x0,x1,angle,k) in enumerate((
            (5.84,-37.,-25.,.146,1.21),(2.11,-39.,-23.,.261,1.13),
            (-2.63,-38.,-17.,-.127,1.18),(-6.614,-34.,-17.,.194,1.16),
            (-11.33,-37.,-15.,-.181,1.14),(-16.77,-32.,-12.1,.268,1.14),
            (4.761,24.,42.,-.211,1.26),(.111,21.,37.,.191,1.09),
            (-5.483,18.,38.,-.186,1.137),(-10.412,11.,39.,.173,1.074),
            (-15.175,9.,31.,-.146,1.11),(-20.14,7.,32.,.216,1.173),
            (-20.87,-34.,-13.,-.182,1.196),(-27.72,-31.,-9.,.224,1.234),
            (-25.97,4.,32.,-.241,1.219),(-31.43,12.,31.,-.126,1.313),
            (-33.82,-31.,-2.,.179,1.314),(-37.673,8.,34.,.199,1.271),
            (-39.45,-33.,-3.,.264,1.191),(-44.841,8.,31.,-.296,1.26),
            (-46.25,-31.,-7.,-.17,1.248),(-51.6,-25.,-11.,-.214,1.218),
            (-50.719,1.,26.,.187,1.204),(-57.1,1.,26.,.177,1.211),
            (-58.7,-28.,-11.,.101,1.206),(-64.83,-24.,23.,.048,1.228),
            (-73.84,6.,24.,.195,1.09),(-71.2,-26.,-3.,-.212,1.263),
            (-79.87,-22.,19.,.073,1.196),(-86.991,2.,21.,0,1.22),
            (-85.33,-22.,-7.,-.191,1.21),(-93.,-17.,19.,.126,1.231),
            (-99.03,-16.,18.,-.079,1.21))):
        colonnade(plots,1182+i,y,x0,x1,angle,k)


palette = {
    'oak': ('1b3322','2d441c','4d6422','798435','a8a637'),
    'lime': ('294020','476126','70852b','96a12c','b6be3c'),
    'birch': ('3c4c21','666d29','8c9236','b1b542','d8c347'),
    'rose': ('922134','c0354c','eb576c','f68c86','ffbc9c'),
    'bush': ('173227','264024','3a5620','607c23','8b9d2c'),
    'spirea': ('b98d69','d8ab7b','f1d297','fff0c6','fffbe4'),
    'lilac': ('542f6a','884f8d','b376ae','e897cb','ffc8e7')}
for values in palette.values():
    for color_code in values:
        foliage('Toompea '+color_code,color_code)


def pigment(kind,i):
    return 'Toompea '+palette[kind][i]


def leaves(b,r,p,kind,w,h,detail):
    """A round mass, then loose sprays extending from the lit edge."""
    rows = []
    for j,(z,t) in enumerate(((-.873,.416),(-.137,.941),(.564,.756),(.912,.331))):
        row = []
        for i in range(6):
            a = (i+.433*j)*pi/3
            radius = w*t*r.uniform(.813,1.252)
            row.append(p+Vector((radius*cos(a),radius*sin(a),h*(z+r.uniform(-.114,.109)))))
        rows.append(row)
    rings(b,rows,pigment(kind,r.choice((0,1,1,2,2))))
    for i in range((11,32,84)[detail]):
        z = r.uniform(-.971,1.)
        a = 2.399*i+r.uniform(-.383,.179)
        t = sqrt(1.-z*z)
        end = Vector((w*t*cos(a),w*t*sin(a),h*z))*r.uniform(.914,1.179)
        mid = p+end*.813+up*h*.142
        side = Vector((-.257*w*sin(a),.257*w*cos(a),.142*h*sin(a*3.79)))
        step = r.choice((0,1,1,2,2,3)) if z<-.057 else r.choice((1,2,2,3,3,4))
        panel(b,[p+end*.353,mid-side,p+end,mid+side],pigment(kind,step))
        if detail>0:
            for j in range(detail):
                q = p+end*.911+side*(j-.721)
                tip = q+end*r.uniform(.116,.472)
                t = (q+tip)*.5+up*h*.061
                scale = side*r.uniform(.197,.364)
                panel(b,[q,t-scale,tip,t+scale],pigment(kind,min(4,step+(i+j)%2)))


def tree(x,d,h,kind,detail):
    r = Random(round(x*1841+d*483+h*221))
    b,c = city_parts(),city_parts()
    slender = kind=='birch'
    bark = grey if slender else dark
    root = Vector((.023*h,-.021*h,.391*h))
    b.tube((0.,0.,-.073),root,.042*h,bark,.027*h,n=7)
    c.tube(root,(.013*h,.022*h,.846*h),.024*h,bark,.006*h,n=6)
    n = (7,11,17)[detail]
    for i in range(n):
        f = i/(n-1)
        a = i*2.399+r.uniform(-.273,.226)
        ray = Vector((cos(a),sin(a),0.))
        rad = h*(.147 if slender else .224)*r.uniform(.863,1.16)
        reach = rad*(1.+.236*sin(pi*f)-.797*f**3)
        p = ray*reach+up*h*(.447+.413*f+r.uniform(-.044,.058))
        start = root*r.uniform(.919,1.021)
        fork = start.lerp(p,.573)-up*h*.046
        if detail:
            c.tube(start,fork,.014*h,bark,.008*h,n=5)
            c.tube(fork,p,.009*h,bark,.004*h,n=4)
        else:
            c.tube(start,p,.012*h,bark,.005*h,n=4)
        w = h*r.uniform(.127,.183)
        leaves(c,r,p,kind,w*(.813 if slender else 1.12),w*1.197,detail)
        if detail==2 and i%3==0:
            q = p+ray*h*.087-up*h*.064
            c.tube(fork,q,.007*h,bark,.003*h,n=4)
            leaves(c,r,q,kind,w*.636,w*.772,detail-1)
    if d>7.:
        region = harbour if d>22 else merchants if d>12 else inner
        for part in (b,c):
            part.slots = {region.tone(m):i for m,i in part.slots.items()}
    z = street_z(x,d)
    b.draw('Toompea • Tüved',x,d,z)
    ob = c.draw('Linden canopy • Toompark',x,d,z)
    ob['breeze'] = .421 if detail==2 else .296


def courtyard_tree(plots,x,d,h,kind):
    # The stepped gables turn their whole broad face to the street.
    # Allow for the mature canopy, including the flank of each roof.
    if d>=-19.:
        return x,d,h
    spread = .66 if kind=='birch' else .854
    for scale in (1.,.821,.659,.498):
        width = h*scale*spread
        for j in range(17):
            r = 0. if j==0 else h*(.239 if j<=8 else .431)
            a = (j-1)*pi*.25
            u,v = x+r*cos(a),d+r*sin(a)
            parcel = (u,v,width,width,0.)
            if not any(intersects(parcel,p,.06) for p in plots):
                return u,v,h*scale
    return None


def trees(plots):
    group('14  •  Toompark')
    for x,d,h,kind,detail in (
            (-10.371,-4.51,2.617,'oak',2),
            (-11.743,-2.66,2.14,'lime',1),
            (-6.713,-5.562,1.67,'birch',2),
            (0.576,-1.407,2.198,'oak',2),
            (3.431,-1.777,2.127,'lime',2),
            (5.974,2.175,1.413,'birch',1),
            (9.07,0.293,3.348,'oak',2),
            (-4.551,8.97,3.751,'oak',1),
            (-7.61,10.621,3.44,'birch',1),
            (17.467,13.237,3.14,'lime',1),
            (12.486,2.219,2.83,'lime',1),
            (16.271,2,3.182,'birch',1),
            (17.763,2.17,2.69,'oak',1),
            (21.77,6.572,3.177,'lime',1),
            (-16.1,-1.253,3.16,'oak',1),
            (-20.13,2.562,3.178,'lime',1),
            (-24.814,7.517,3.367,'birch',1),
            (-8.235,-11.663,3.917,'lime',2),
            (-5.78,-14.427,2.836,'oak',2),
            (-5.953,-8.33,1.817,'oak',2),
            (6.132,-9.081,3.781,'birch',2),
            (9.773,-7.222,2.936,'lime',1),
            (3.313,-16.688,3.643,'oak',2),
            (8.318,-14.173,4.71,'lime',2),
            (1.573,-22.834,4.216,'lime',2),
            (-7.588,-20.19,3.707,'oak',2),
            (-4.516,-29.621,3.911,'lime',2),
            (6.413,-31.357,4.483,'oak',2),
            (2.917,-25.941,3.218,'birch',1),
            (7.11,-36.1,4.253,'birch',2)):
        tree(x,d,h,kind,detail)
        plots.append((x,d,h*.43,h*.43,0.))
    proposals = plots.copy()
    r = Random(143)
    # The first picks of the series stand behind the wall. The rest of it plants the park.
    behind = {1,2,7,11,12,14,15,19,22,26,33,37,45,46,47,49,51,59,61,68,69,74,89,93,94,96,
              98,102,110,113,115,118,119,126,129,130,143,146,147}
    for i in range(151):
        x,d,h = r.uniform(-37.,37.),r.uniform(7.6,32.),r.uniform(2.261,3.497)
        if i not in behind:
            continue
        kind = r.choice(('oak','oak','birch','lime'))
        if .021<x<3.17 and 8.<d<14.:
            h *= .421
        if d<25. and not any(intersects((x,d,h*.241,h*.241,0.),p) for p in proposals):
            tree(x,d,h,kind,0)
            for group_of in (plots,proposals):
                group_of.append((x,d,h*.56,h*.56,0.))
    for low,high,amount,ext,small,tall in (
            (-21.,3.,81,29.,2.31,4.873),
            (-54.,-19.,112,26.,2.519,4.916),(-101.,-51.,104,19.,2.834,4.87)):
        for _ in range(amount):
            x,d,h = r.uniform(-ext,ext),r.uniform(low,high),r.uniform(small,tall)
            if abs(x)<10. and -24.<d<7.:
                continue
            span = h*.241
            plot = (x,d,span,span,0.)
            if any(intersects(plot,p) for p in proposals):
                continue
            detail = int(-98.<d<6. and abs(x)<16.)
            kind = r.choice(('oak','oak','birch','lime'))
            proposals.append((x,d,h*.56,h*.56,0.))
            spot = courtyard_tree(plots,x,d,h,kind)
            if spot is not None:
                u,v,height = spot
                tree(u,v,height,kind,detail)
                plots.append((u,v,height*.56,height*.56,0.))


def lantern(d,side):
    b = city_parts()
    x,y = along(d,side*1.951)
    lathe(b,0,0,[(0,.103),(.116,.103),(.189,.063),(.311,.061),
                 (.363,.042),(1.289,.031),(1.334,.091)],iron,8)
    lathe(b,0,0,[(1.321,.084),(1.357,.113),(1.631,.154)],light,6)
    for i in range(6):
        a = i*pi/3
        b.tube((.113*cos(a),.113*sin(a),1.349),(.158*cos(a),.158*sin(a),1.657),.014,iron,n=4)
    lathe(b,0,0,[(1.621,.171),(1.674,.19),(1.797,.029),(1.874,.022)],iron,6)
    b.draw('Toompark • Latern',x,y,.029)
    wash('Jalgrada',(x,y,1.182),(x,y,0.),8.63,1.181,'ffbc62')


def bench(d,side):
    x,y = along(d,side*2.034)
    b = city_parts()
    for i in range(4):
        b.block(0,(i-1.5)*.052,.167,1.02,.047,.039,oak)
    for i in range(3):
        b.block(0,.096+.013*i,.248+.054*i,1.02,.034,.046,'bottle')
    for s in (-1,1):
        u = s*.397
        b.block(u,0,.144,.041,.244,.027,iron)
        for y0 in (-.083,.083):
            b.tube((u,y0*1.39,0),(u,y0,.168),.021,iron,n=5)
        b.tube((u,.059,.138),(u,.132,.387),.019,iron,n=5)
    b.draw('Toompark • Pink',x,y,.023,heading(d)-side*pi*.5)


def walking():
    group('15  •  Teel')
    for i,d in enumerate((-3.927,-6.411,-11.17,-17.81,-22.942,-29.162,-34.513,
                          -40.869,-48.943,-56.104,-64.377,-71.612,-79.361,-86.971,-93.411)):
        lantern(d,1 if i%2 else -1)
    for d,s in ((-2.783,-1),(-8.74,1),(-12.728,-1),(-15.317,1),(-19.,-1),
                (-24.931,1),(-32.6,1),(-41.2,-1),(-51.267,1),(-67.237,-1),(-78.614,-1)):
        bench(d,s)
    people = [(0.273,.155,2),(-2.227,-.323,2),(-3.75,1.496,1),(-5.689,.024,3),
              (-8.768,-1.501,1),(-10.115,1.387,2),(-14.39,.417,1),(-16.76,-.198,3),
              (-20.293,1.47,2),(-22.617,.141,1),(-25.39,-1.391,1),(-29.59,-.776,2),
              (-34.1,.61,3),(-36.718,-1.336,1),(-44.935,.341,2),(-45.93,1.37,1),
              (-52.319,-1.612,2),(-54.831,.411,2),(-62.161,-.177,3),(-67.,1.43,1),
              (-73.91,-1.387,2),(-81.44,.314,2),(-86.421,1.32,1),(-91.384,-.360,3)]
    strollers('Toompark • Jalutajad',711,
              [(*along(d,u),.044,n) for d,u,n in people],
              ('30416d','eff2cc','984341','9ec2c5','4c6c57','db773e','fec941'),.487)


def roof_courses(b,w,dep,s,h,rise,style,roof,r):
    x = w*.5+.04*s
    y = dep*.5+.044*s
    e = h+.008*s
    end = x-min(.86*y,.82*x) if style=='hip' else x
    count = round(rise/.216)
    if style=='front':
        def slope(side,u,t):
            return (side*(x+.008)*(1.-t),u*y,e+rise*t+.014)
        sides = (-1,1)
    else:
        def slope(side,u,t):
            return ((x+(end-x)*t)*u,side*y*(1.-t),e+rise*t+.014)
        sides = (-1,)
    for side in sides:
        for i in range(count):
            low = (i+.143)/count
            high = (i+.364)/count
            for u,v in ((-1.,-.347),(-.347,.379),(.379,1.)):
                pts = [slope(side,u,low),slope(side,v,low),slope(side,v,high),slope(side,u,high)]
                m = lead if roof=='slate' else r.choice((tile,red,rust,tile,'redtile','tile'))
                flip = (style=='front' and side<0)
                panel(b,pts[::-1] if flip else pts,m)
    x0,y0,x1,y1 = (-end,0,end,0) if style!='front' else (0,-y,0,y)
    b.tube((x0,y0,e+rise),(x1,y1,e+rise),.053,roof,n=6)


def details(region,foot,z,h,floors,rise,style,roof):
    """Pane tracery, the painted street door and overlapping courses of clay."""
    x,d,w,dep,a = foot
    b = city_parts()
    r = Random(round(d*349+x*677))
    s = h/floors
    bays = max(2,round(w/(s*.82)))
    width = min(.46*w/bays,.45*s)
    f = -dep*.5-.023*s
    door = r.randrange(bays)
    trim = r.choice((lime,ivory,lime,sash,oak))
    paint = r.choice(('bottle','terracotta',sash,'redbrick','slate'))
    b.block(0,0,.117,w+.047,dep+.067,.214,ivory)
    for j in range(floors):
        low,top = (j+.22)*s,(j+.77)*s
        for i in range(bays):
            u = (i+.5)*w/bays-w*.5
            if j==0 and i==door:
                h0 = .887*s
                b.block(u,f-.044,h0*.5,.736*w/bays,.089,h0,trim)
                b.block(u,f-.092,h0*.471,.613*w/bays,.031,.917*h0,paint)
                pane(b,u,f-.113,.611*h0,.409*w/bays,.217*h0,r.choice((amber,'cool')))
                b.block(u,f-.151,.086,.856*w/bays,.287,.138,limestone)
            else:
                pane(b,u,f,low,.037*s,top-low,trim)
                pane(b,u,f-.004,low+.657*(top-low),width,.031*s,trim)
                if d<-15.:
                    b.block(u,f-.021,low-.027*s,width+.121*s,.092*s,.067*s,trim)
                if d<-29. and r.random()<.297:
                    for sign in (-1,1):
                        pane(b,u+sign*(width*.731+.048),f,low,.392*width,top-low,paint)
    roof_courses(b,w,dep,s,h,rise,style,roof,r)
    region.finish(b,x,d,z,a)


def banner():
    b = city_parts()
    x,d = towers[2]
    b.tube((.83,-1.33,2.843),(1.214,-2.034,2.946),.037,iron,n=6)
    b.tube((.83,-1.33,2.507),(1.214,-2.034,2.941),.027,iron,n=6)
    b.vertical(1.214,-2.034,2.864,3.932,.024,oak,n=6)
    orb(b,1.214,-2.034,3.947,.054,gold)
    b.draw('Nunnatorn • Lipuvarras',x,d,0)
    tricolour('Nunnatorn • Eesti lipp',x+1.214,d-2.034,3.873,1.154,
              ('1862ac','10121b','fffef0'),-.151)


def flowering(x,d,w,h,kind,r):
    b = city_parts()
    p = Vector((0.,0.,.471*h))
    leaves(b,r,p,'bush',w,h*.548,1)
    for j in range(5):
        a = j*2.399+r.uniform(-.571,.411)
        u = sin(a)*w*.761
        v = cos(a)*w*.761
        q = Vector((u,v,r.uniform(.327,.694)*h))
        leaves(b,r,q,'bush',w*.461,h*.369,0)
    if kind:
        for i in range(14):
            a = i*2.399+r.uniform(-.238,.214)
            t = r.uniform(.24,1.12)
            h0 = h*(1.213-.763*t*t+r.uniform(-.14,.137))
            q = Vector((w*t*cos(a),w*t*sin(a),h0))
            for j in range(5):
                theta = j*pi*.4+a
                ray = Vector((cos(theta),sin(theta),r.uniform(-.3,.8)))
                n = Vector((-sin(theta),cos(theta),r.uniform(-.4,.6)))
                width = w*r.uniform(.124,.224)
                center = q+ray*width
                panel(b,[q-up*width*.414,center-n*width*.691,q+ray*width*1.794,
                         center+n*width*.691],pigment(kind,r.choice((1,2,2,3,3,4))))
    ob = b.draw('Quayside planting • Roosid',x,d,street_z(x,d))
    ob['breeze'] = .239


def flowerbeds(plots):
    group('16  •  Tornide väljaku aed')
    r = Random(1271)
    for i,(start,end,side,kind) in enumerate((
            (-4.276,-7.184,-1,'rose'),(-4.013,-7.73,1,'spirea'),(-8.017,-11.82,-1,'lilac'),
            (-11.187,-14.63,1,'rose'),(-13.247,-19.22,-1,'spirea'),(-18.284,-21.26,1,'lilac'),
            (-22.739,-26.867,-1,'rose'),(-25.189,-28.639,1,'spirea'),
            (-32.514,-36.313,-1,'lilac'),(-36.371,-42.723,1,'rose'),
            (-39.21,-42.248,-1,'spirea'),(-47.094,-53.712,1,'rose'),
            (-54.227,-57.873,-1,'lilac'),(-59.36,-63.694,1,'spirea'),
            (-63.102,-68.779,-1,'rose'),(-72.164,-74.717,1,'lilac'),
            (-78.138,-82.478,-1,'spirea'),(-83.471,-87.079,1,'rose'),
            (-89.651,-96.313,-1,'spirea'))):
        n = round(abs(start-end)/.487)
        for j in range(n):
            t = j/n
            x,d = along(start+t*(end-start),side*r.uniform(2.48,2.771))
            if any(intersects((x,d,.34,.34,0.),plot,.021) for plot in plots):
                continue
            h = r.uniform(.294,.673)
            flowering(x,d,r.uniform(.343,.523),h,kind if j%4 else None,r)
    for center,d0,w,n in ((-9.6,-5.014,3.64,9),(-6.734,-5.433,1.86,5),
                          (1.722,-.793,3.14,7),(5.386,1.897,4.27,11),
                          (9.616,-.147,5.34,13),(-11.7,-6.084,4.74,9),
                          (15.71,1.617,4.58,9),(-18.12,-1.76,5.,9)):
        for j in range(n):
            x = center+w*(j/n-.5)
            d = d0+r.uniform(-.4,.55)
            m = r.choice((None,None,'spirea','rose','lilac'))
            flowering(x,d,r.uniform(.431,.733),r.uniform(.391,.944),m,r)


def squares(plots):
    group('17  •  Hoovid')
    r = Random(481)
    # Doorsteps meet the main lane along the shared lanes between the houses.
    b = city_parts()
    for x,d,w,dep,a in plots[len(landmarks()):]:
        if d>=1.314:
            continue
        z = r.uniform(.004,.011)
        outline = [(*rotate(x,d,a,u*w,v*dep),z)
                   for u,v in ((-.77,-1.04),(.77,-1.04),(.77,.81),(-.77,.81))]
        panel(b,outline,street)
    for i,(x0,x1,y,width) in enumerate(((-38.,-17.,-8.071,1.779),(17.,36.,-8.163,1.973),
            (-32.,-2.,-19.4,1.417),(-2.,31.,-18.98,1.621),(-36.,-2.,-24.3,2.117),
            (-3.4,33.,-24.46,1.942),(-33.,3.,-30.331,1.821),(1.7,31.,-31.568,1.379),
            (-31.,29.,-41.236,2.161),(-26.,28.,-47.2,1.761),(-27.,26.,-55.1,1.76),
            (-21.,32.,-61.831,1.71),(-20.,16.,-67.811,1.862),(-22.,21.,-76.81,1.773),
            (-18.,19.,-82.983,1.846),(-17.,7.,-89.782,1.717),(-13.,14.,-96.271,1.918))):
        for j in range(36):
            def alley(t,side):
                x = x0+(x1-x0)*t/36
                d = y+.926*sin(.217*x+i*1.278)+side*width*.5
                return x,d,.013
            panel(b,[alley(j,-1),alley(j+1,-1),alley(j+1,1),alley(j,1)],street)
    b.draw('Ground cover • Hoovid',0,0,0)
    b = city_parts()
    for x,d,w,dep,a in ((-4.792,-40.628,11.217,6.187,.161),(3.317,-61.913,10.061,4.439,.139),
                        (-3.433,-83.746,8.169,5.126,.117),(4.336,-18.933,7.918,3.873,-.041)):
        nx = round(w/.372)
        ny = round(dep/.277)
        for j in range(ny):
            for i in range(nx):
                u = w*((i+.5+.5*(j%2))/nx-.5)
                v = dep*((j+.5)/ny-.5)
                h = r.uniform(.017,.024)
                pts = [(*rotate(x,d,a,u+.481*w*m/nx,v+.47*dep*n/ny),h)
                       for m,n in ((-1,-1),(1,-1),(1,1),(-1,1))]
                panel(b,pts,r.choice(('b7a390','a89380','b7a390','bca992','c9ba9d','a29788')))
    b.draw('Ground cover • Kohvik',0,0,0)


def parasol(x,d,k,a,paint):
    b = city_parts()
    b.vertical(0,0,0,.133*k,.091*k,iron,.071*k,n=8)
    b.vertical(0,0,.029*k,1.318*k,.021*k,oak,n=8)
    b.vertical(0,0,.291*k,.341*k,.297*k,oak,n=14)
    for j in range(4):
        angle = pi*.5*j
        u,v = .461*k*cos(angle),.461*k*sin(angle)
        b.vertical(u,v,0,.147*k,.042*k,iron,n=5)
        b.vertical(u,v,.143*k,.174*k,.147*k,paint,n=8)
        b.vertical(1.23*u,1.23*v,.152*k,.374*k,.024*k,oak,n=5)
    for j in range(12):
        color = paint if j%2 else lime
        t = [((j+i)*pi/6) for i in range(2)]
        rim = [(.874*k*cos(theta),.874*k*sin(theta),1.074*k) for theta in t]
        panel(b,[*rim,(0,0,1.306*k)],color)
        fringe = [(u,v,z-.103*k) for u,v,z in rim]
        panel(b,[*fringe,*rim[::-1]],color)
        b.tube(rim[0],(0,0,1.306*k),k*.009,ivory,n=4)
    b.draw('Vanalinn • Suvekohvik',x,d,.024,a)


def kiosks():
    for x,d,k,m in ((-7.163,-39.877,.911,'linen'),(-4.911,-39.672,.861,'linen'),
                    (-2.237,-39.41,.91,'linen'),(-1.824,-41.621,.928,'linen'),
                    (1.501,-61.787,.923,'terracotta'),(3.143,-62.573,.867,'terracotta'),
                    (5.128,-61.584,.977,'terracotta'),(5.847,-18.091,.934,'linen'),
                    (7.721,-18.297,.93,'linen'),(-4.963,-84.524,.916,'bottle')):
        parasol(x,d,k,.411*x,m)
    strollers('Toompea • Kohvikud',613,[
        (-6.182,-41.119,.026,2),(-2.47,-40.814,.026,2),(-.261,-41.633,.026,1),
        (.293,-63.714,.027,3),(4.246,-62.667,.026,2),(6.67,-19.118,.026,2),
        (-4.19,-83.77,.024,2)],('3d6a68','ed6d43','29527a','ffce47','fdf3d9'),.479)
    r = Random(167)
    for x,d in ((-8.43,-40.33),(-7.437,-41.328),(-4.146,-41.957),(-.747,-38.446),
                (1.851,-63.463),(3.872,-63.183),(6.611,-62.914),
                (4.437,-18.812),(6.17,-20.361),(-3.971,-83.313),
                (-4.138,-44.262),(-3.421,-44.129),(-2.841,-44.267),
                (-5.397,-45.762),(-5.493,-46.291),(-5.33,-46.943),
                (-2.639,-81.362),(-2.343,-80.991),(-2.017,-80.716)):
        flowering(x,d,.441,.621,r.choice(('rose','lilac','spirea')),r)
    for x,d in ((-3.821,-40.53),(3.129,-62.05),(-4.68,-84.),(6.46,-19.41)):
        wash('Vabaõhukohvik',(x,d-.731,2.377),(x,d,0.),28.62,2.134,'ffb46c')


# Everything between the old town and the horizon. The large buildings are drawn in
# metres of the real ones and scaled down where they stand.
paekivi = 'b3a896'


def storeys(b,outline,lo,hi,wall,top):
    """Walls and flat roof over a counterclockwise outline."""
    for p,q in zip(outline,outline[1:]+outline[:1]):
        b.face([(*p,lo),(*q,lo),(*q,hi),(*p,hi)],wall)
    b.face([(*p,hi) for p in outline],top)


def margareeta():
    """Fat Margaret, 25 m across, and the Great Coast Gate on its left."""
    b = city_parts()
    lathe(b,0,0,[(-6,13.2),(0,13.),(15.4,12.4),(15.6,13.1),(19.6,13.1)],paekivi,28)
    lathe(b,0,0,[(19.6,13.5),(20.3,13.5)],'cdbfa6',28)
    lathe(b,0,0,[(20.3,13.),(26.4,1.4),(27.4,.3)],'a34c33',28)
    for z,w,h,n in ((3.4,1.3,1.9,9),(9.2,1.5,2.2,11),(16.5,1.7,2.1,16)):
        for i in range(n):
            bd._pane(b,0,0,(i+.5)*2*pi/n,(12.95 if z>15 else 12.72)*cos(pi/28)+.08,0,z,w,h,'smoke')
    # The passage has two pointed arches between the gun tower and a slender turret.
    b.block(-18.5,2.5,6.5,13.,7.,16.,paekivi)
    polygon(b,[(-25,14.4),(-12,14.4),(-12,16.2),(-18.5,21.6),(-25,16.2)],-1.3,.8,paekivi)
    bd._pane(b,-18.5,2.5,0,3.64,0,-1.2,5.2,9.,'Laskeava',True)
    bd._pane(b,-18.5,2.5,0,3.62,0,-1.5,6.4,10.2,'cdbfa6',True)
    lathe(b,-26.6,1.,[(-6,4.6),(14.2,4.4),(14.5,5.),(17.4,5.)],paekivi,16)
    lathe(b,-26.6,1.,[(17.4,5.7),(27.8,.25)],'b4492d',16)
    for i in range(8):
        bd._pane(b,-26.6,1.,i*pi/4,5.02,0,15.,1.,1.5,'smoke')
    return b


def linnahall():
    """The city hall of 1980, a low stepped hill of limestone. The stairs lead up and over its roof."""
    b = city_parts()
    stone,edge = '978c7b','b0a592'
    for n,(lo,hi,w,l) in enumerate(((0,8,176,120),(8,15,128,92),(15,22,88,66),(22,28,52,40))):
        frieze(b,0,0,[(lo,w,l),(hi,w-9,l-9)],stone)
        frieze(b,0,0,[(hi,w-7,l-7),(hi+1.1,w-7,l-7)],edge)
        # Long dark openings below the terraces. The hall has been closed for years.
        for s in (-1,1):
            count = (5,4,2,1)[n]
            for j in range(count):
                wide = (w/2-22)/count
                b.block(s*(20+wide*(j+.5)),-l/2+3.1,lo+.52*(hi-lo),.7*wide,2.2,2.6,
                        'honey' if n==0 and j==3 else 'smoke')
        for i in range(5-n):
            for s in (-1,1):
                b.block(s*(20+(w/2-26)*(i+.5)/(5-n)),-l/2+6.5,hi+2.7,1.1,1.1,1.4,bd._lantern())
    for i in range(18):
        b.block(0,-86+i*4.,.5*(i+1)*28.6/18,30,4.02,(i+1)*28.6/18,edge if i%2 else 'a29785')
    for s in (-1,1):
        x = 17*s
        pts = [(x,-88,0),(x,-14,0),(x,-14,31),(x,-88,2.4)]
        b.face(pts if s>0 else pts[::-1],stone)
        b.face([(p+(-2 if s>0 else 2),q,z) for p,q,z in (pts[::-1] if s>0 else pts)],stone)
        top = [(x,-88,2.4),(x,-14,31),(x-2*s,-14,31),(x-2*s,-88,2.4)]
        b.face(top if s>0 else top[::-1],edge)
    return b


def katel():
    """The old power station by the shore. Its brick chimney was the landmark of the port."""
    b = city_parts()
    b.block(0,0,8.5,34,22,17,paekivi)
    b.block(0,0,17.6,35.4,23.4,1.2,'d2c6b1')
    b.block(4,1,20.6,18,14,5,'8d989c')
    b.block(-26,2,5.5,20,18,11,'c98d6c')
    for i in range(5):
        bd._pane(b,0,0,0,11.08,(i-2)*6.4,4,3.6,10,'honey' if i%2 else 'smoke')
    n = 12
    for i in range(n):
        r = [5.4*(1-.46*(j/n)**.8) for j in (i,i+1)]
        lathe(b,-20,14,[(74*i/n,r[0]),(74*(i+1)/n,r[1])],'b5674a' if i%4 else 'a65a41',14,caps=i==n-1)
    lathe(b,-20,14,[(73.,3.5),(75.4,3.5)],'8d4a38',14)
    return b


def patarei():
    """The sea fortress, a bent range of pale limestone three storeys high. Drawn at its final size."""
    b = city_parts()
    wall = bd.facade('d8ccb4',.24,.3,pane=(.42,.5),frame='c9bda6',lit=.16,haze=.05)
    n,r = 8,11.
    at = [(sin(a),-cos(a)) for a in ((i/n-.5)*.62 for i in range(n+1))]
    for (a,c),(p,q) in zip(at,at[1:]):
        front = [(a*r,(c+1)*r),(p*r,(q+1)*r),(p*(r-1),(q+1)*r-q),(a*(r-1),(c+1)*r-c)]
        storeys(b,front,0,1.2,wall,'8f9599')
        mid = [((x+u)/2,(y+v)/2,1.62) for (x,y),(u,v) in zip(front[:2],front[2:][::-1])]
        b.face([(*front[0],1.2),(*front[1],1.2),mid[1],mid[0]],'8f9599')
        b.face([(*front[2],1.2),(*front[3],1.2),mid[0],mid[1]],'8f9599')
    return b


def angaarid():
    """The seaplane hangars of 1917, three square shells of thin concrete, each 36 m wide."""
    b = city_parts()
    n = 8
    for i in (-1,0,1):
        def at(p,q):
            u,v = p/n-.5,q/n-.5
            return 37*(i+u),37*v,5.4+6.2*(1-4*u*u)+5.6*(1-4*v*v)
        for p in range(n):
            for q in range(n):
                b.face([at(p,q),at(p+1,q),at(p+1,q+1),at(p,q+1)],'d2cdc3')
        for s,q in ((-1,0),(1,n)):
            arch = [at(p,q) for p in range(n+1)]
            gable = [(37*(i-.5),s*18.5,0),(37*(i+.5),s*18.5,0)]+arch[::-1]
            b.face(gable if s<0 else gable[::-1],'b9b2a4')
        glass = [(37*i-15,-18.7,0),(37*i+15,-18.7,0)]+[
            (37*i+.81*37*(p/n-.5),-18.7,z-2.4) for p,z in ((p,at(p,0)[2]) for p in range(n,-1,-1))]
        b.face(glass,'honey')
        for k in range(1,6):
            b.block(37*i-15+5*k,-18.9,5.,.5,.3,10.,'8f8b84')
        b.block(37*i-0,-18.9,4.6,30,.3,.5,'8f8b84')
        lathe(b,37*i,0,[(16.4,2.6),(18.6,2.6)],'cool',12)
    for s in (-1,1):
        end = [(55.5*s,37*(q/n-.5),5.4+5.6*(1-4*(q/n-.5)**2)) for q in range(n+1)]
        outline = [(55.5*s,-18.5,0),(55.5*s,18.5,0)]+end[::-1]
        b.face(outline if s>0 else outline[::-1],'b9b2a4')
    return b


def suur_toll():
    """The steam icebreaker of 1914, 75 m long. The bow points to +x."""
    b = city_parts()
    plan = ((-37,-4.5),(-30,-8),(18,-8.6),(31,-5),(38,0),(31,5),(18,8.6),(-30,8),(-37,4.5))
    rings(b,[[(u*r,v*r,z) for u,v in plan] for z,r in ((-3,.9),(5.4,1.))],'22282e')
    for x,z,w,l,h in ((1,6.8,50,12,2.8),(3,9.5,38,10,2.6),(17,12.2,10,13.5,2.8)):
        b.block(x,0,z,w,l,h,'f3ecdc')
    for s in (-1,1):
        b.block(1,s*6.05,6.9,44,.1,.8,'honey')
    b.block(20.5,0,12.6,3.2,13.7,1.1,'honey')
    for x in (-9,5):
        lathe(b,x,0,[(10.8,2.1),(24,1.9)],'d9a95a',10)
        lathe(b,x,0,[(24,2.),(27,1.9)],'22282e',10)
    for x,h in ((26,31),(-26,27)):
        b.vertical(x,0,5,h,.45,'c9a26a',.2,n=5)
    return b


def laev(x,d,turn,k,band,stack):
    """A Helsinki ferry, 190 m long, with five decks of lit windows. The bow points to +x."""
    b = city_parts()
    step = .17
    # The windows sit on a lattice that starts at the height of the scene's origin.
    rise = ceil(sea/step)*step-sea
    def plan(stern,bow,half):
        return [(k*u,k*v) for u,v in ((stern,-half),(bow-27,-half),(bow-10,-.66*half),(bow,0),
                                      (bow-10,.66*half),(bow-27,half),(stern,half))]
    def loft(rows,m):
        rings(b,[[(*p,z) for p in plan(*shape)] for z,*shape in rows],m)
    white = 'f6f4ee'
    loft(((-.2,-90,86,11.),(rise+.7*step,-94,92,14.4)),band)
    loft(((rise+.7*step,-94,92,14.4),(rise+3*step,-95,99,15.)),white)
    wall = bd.facade(white,.105,step,pane=(.62,.48),frame=white,glass=('2b3c4b','6f8ea6'),lit=.64,glow=1.7,haze=.06)
    for n,(stern,bow,half) in enumerate(((-94,76,14.4),(-92,72,14.4),(-88,67,13.6),(-83,60,12.4),(-58,52,11.))):
        storeys(b,plan(stern,bow,half),rise+(3+n)*step,rise+(4+n)*step,wall,'e4e0d6')
    for s in (-1,1):
        for u in range(-66,42,18):
            b.block(k*u,s*k*15.2,rise+5.6*step,k*11,k*2.6,.09,'e0642f')
        b.block(k*2,s*k*14.9,rise+2.1*step,k*160,.012,.028,stack)
    b.block(k*42,0,rise+8.5*step,k*17,k*31,step,white)
    b.block(k*44,0,rise+8.55*step,k*14,k*31.6,.45*step,'smoke')
    lathe(b,-k*44,0,[(rise+7*step,k*9.4),(rise+10.4*step,k*8)],stack,12,stretch=.72)
    lathe(b,-k*44,0,[(rise+10.4*step,k*8.2),(rise+10.9*step,k*7.8)],'2c3238',12,stretch=.72)
    b.vertical(k*30,0,rise+8*step,rise+11.4*step,.02,white,.01,n=4)
    for u in (-90,-20,30,70):
        b.block(k*u,0,rise+(4.3 if abs(u)>60 else 8.4)*step+(.42 if u==30 else 0),.05,.05,.05,bd._spark('ffd9a0',7.))
    bd.put(b,'Vanasadam • Laev',x,d,sea,turn,haze=.05,flood=.1)


def terminal(b,x,d,w,tone):
    """A long glass front below a wide white roof."""
    z = -1.38
    b.block(x,d,z+.35,w,1.3,.7,'cool')
    for i in range(round(w/.52)):
        b.block(x-w/2+.26+.52*i,d-.68,z+.33,.4,.04,.44,'honey' if i%3 else 'cool')
    b.block(x,d-.12,z+.75,w+.5,1.9,.09,'f2efe6')
    b.block(x-.3*w,d+.2,z+.95,.22*w,.8,.3,tone)


def korgmaja(h,w,l,tone,glass,frame,pane=(.9,.56)):
    """An office tower of Tornimäe. Calm bands of glass, few of them lit."""
    b = city_parts()
    p,q = .16,.2
    wall = bd.facade(tone,p,q,pane=pane,frame=frame,glass=glass,lit=.13)
    nx,ny,n = round(w/p),round(l/p),round(h/q)
    w,l = nx*p,ny*p
    storeys(b,[(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)],0,n*q,wall,'7f8a90')
    b.block(0,0,n*q+.09,.6*w,.6*l,.18,'9aa3a6')
    b.lattice = p,q,nx,ny
    return b


def masts(name,x0,x1,d0,d1,count,seed):
    """Yachts on their pontoons. Mostly masts at this distance."""
    r = Random(seed)
    b = city_parts()
    rows = 3
    for j in range(rows):
        d = d0+(d1-d0)*j/(rows-1)
        b.block((x0+x1)/2,d,.13,x1-x0,.16,.08,'b7a68c')
        for i in range(count//rows):
            x = x0+(x1-x0)*(i+r.uniform(.2,.8))/(count//rows)
            y = d+r.choice((-.42,.42))
            h = r.uniform(1.1,2.1)
            b.block(x,y,.08,.17,.62,.18,r.choice(('f4f1e8','f4f1e8','2f5272','d9d2c2')))
            b.vertical(x,y,.1,h,.017,'f1ede2',.011,n=3)
            b.tube((x,y,.33),(x,y+.3,.36),.02,r.choice(('2f5272','f1ede2','8f3b30')),n=3)
    bd.put(b,name,0,0,sea,0,haze=.05)


def klooster():
    """St Bridget at Pirita. The western gable still stands 35 m high before the roofless nave."""
    b = city_parts()
    stone = 'c2b59f'
    polygon(b,[(-13,0),(13,0),(13,18.5),(9.4,23.6),(5.4,29.4),(0,35.5),(-5.4,29.4),(-9.4,23.6),(-13,18.5)],-1,2.,stone)
    for x,z,w,h in ((0,9.4,4.4,13.6),(-7.2,8.4,2.4,8.4),(7.2,8.4,2.4,8.4),(0,24.6,1.8,4.6),(0,0,3.4,5.6)):
        bd._pane(b,0,0,0,1.08,x,z,w,h,'69767d',True)
    for s in (-1,1):
        for j,h in enumerate((15.5,16.,14.,15.8,12.5,15.)):
            b.block(s*12.2,6+9.3*j,h/2,1.8,9.3,h,stone)
    polygon(b,[(-13,0),(13,0),(13,14),(8,12.4),(5,14.8),(-1,13.2),(-6,15.4),(-13,13.6)],56,1.8,stone)
    return b


def purjekeskus():
    """The sailing centre of the Olympic regatta in 1980, white terraces at the mouth of the river."""
    b = city_parts()
    for x,y,z,w,l,h in ((0,0,4,124,30,8),(-14,4,11,88,22,6),(-30,6,17,46,16,6)):
        b.block(x,y,z,w,l,h,'f1eee5')
        b.block(x,y-l/2-.1,z+.4,w-4,.3,.42*h,'honey' if z<5 else 'smoke')
    b.block(40,2,15,9,9,30,'f1eee5')
    b.block(40,2,27,11,11,4,'smoke')
    r = Random(1980)
    for i in range(17):
        x = -78+i*9.6+r.uniform(-3,3)
        b.vertical(x,-24-r.uniform(0,9),-2,r.uniform(13,21),.5,'f4f1e8',.3,n=3)
    return b


def at_sea(name,found,parts,foot=.4142):
    """Keep the parts of a painted range between two u values and set them down on the waterline.

    The last tab looks down on the sea in front of it.
    """
    ob = bpy.data.objects['Valley • '+name]
    rows = len(ob.data.vertices)//len(found.us)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    away = []
    for v in bm.verts:
        x,d,z = found.points[v.index//rows,v.index%rows]
        u,top = found.lens.see(x,d,z)
        if not any(a<u<b for a,b,_ in parts):
            away.append(v)
        elif top>foot and any(a<u<b and wet for a,b,wet in parts):
            x,z = found.lens.at(u,foot,d)
            v.co = xyz(x,d,z)
    bmesh.ops.delete(bm,geom=away,context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()


def lauluvaljak():
    """The song stage of 1960, a shell hung between a high front arch and a low one, and its flame tower."""
    b = city_parts()
    n = 14
    def arch(half,y,h,lean):
        t = [2*i/n-1 for i in range(n+1)]
        return [(half*q,y-lean*(1-q*q),h*(1-q*q)) for q in t]
    rows = arch(37,-9,32,8),arch(35,1,20.5,4),arch(33,11,15.5,0),arch(32,19,14,0)
    for p,q in zip(rows,rows[1:]):
        for i in range(n):
            roof = [p[i],p[i+1],q[i+1],q[i]]
            b.face(roof,'e6e2d8')
            b.face([(x,y,z-.9) for x,y,z in roof[::-1]],'cdb48f')
    for p,q in zip(rows[0],rows[0][1:]):
        b.tube(p,q,1.25,'f4f1ea',n=5)
    # Tiers for the choirs, and the glazed back towards the sea.
    for i in range(6):
        b.block(0,-10+4.4*i,1.+1.1*i,54-2.6*i,4.5,2.+2.2*i,'b9aa92' if i%2 else 'a89a84')
    polygon(b,[(x,z) for x,y,z in rows[3]],18.6,.8,'9fb0b8')
    b.block(-49,6,21,3.4,5.6,42,'ece8de')
    b.block(-49,6,43,6.4,7.4,2.2,'d9d4c8')
    return b


def sadam():
    group('18  •  Sadam ja Pirita')
    # The wooden houses of Kalamaja on the left, warehouses and new flats by the quays on the right.
    linn = bd.City('Kalamaja ja sadam',1918,start=25.8,near=26.,far=50.,level=-1.4,top=.47,turn=.27,shrink=.92,
                   cell=(8.4,7.),storey=.52,pitch=.42,street=.6,haze=(.03,.12))
    linn.base = lambda d: street_z(0.,d)+.03
    linn.put(margareeta(),-1.85,27.9,.1,name='Paks Margareeta',haze=.03,flood=.34,sink=.3,scale=.137)
    linn.put(linnahall(),-5.9,48.4,.06,name='Linnahall',haze=.05,flood=.1,sink=.1,scale=.06)
    linn.put(katel(),-11.3,41.6,.2,name='Kultuurikatel',haze=.06,flood=.12,scale=.062)
    linn.put(angaarid(),-25.4,45.2,.14,name='Lennusadam',haze=.07,flood=.14,scale=.082)
    linn.reserve(-15.9,43.6,7.4,2.4,.1)
    bd.put(patarei(),'Patarei merekindlus',-15.9,43.2,-1.5,.1,haze=.06,flood=.12)
    bd.put(suur_toll(),'Suur Tõll',-20.3,52.2,sea,.17,haze=.06,flood=.1,scale=.07)
    laev(8.35,50.3,.16,.045,'b3262f','b3262f')
    laev(20.6,51.2,pi+.23,.046,'2a5f9e','2a5f9e')
    masts('Kalasadam • Mastid',-17.9,-12.6,47.4,50.6,57,77)
    masts('Vanasadam • Mastid',12.5,16.4,46.9,49.3,24,78)

    # Quays run out along the berths. The breakwaters end in a red and a green light.
    b = city_parts()
    for x,d,w,l in ((8.2,47.2,10.4,4.6),(20.6,48.4,9.6,4.),(-20.9,50.3,7.4,.8),(-24.3,48.6,.8,3.6),(-5.9,48.7,10.7,6.6)):
        b.block(x,d,-1.72,w,l,.66,'a59c8d')
        b.block(x,d-.02,-1.38,w+.1,l+.1,.05,'c9bfae')
    terminal(b,11.3,45.9,3.8,'b3262f')
    terminal(b,24.4,47.1,4.2,'2a5f9e')
    for x,d,w in ((8.1,47.8,2.6),(22.6,48.9,2.4)):
        b.block(x,d,-.75,.2,w,.2,'dfe4e4')
    for x,d,w,a,tone in ((-12.6,55.4,8.4,.12,'e24a3a'),(15.8,57.4,7.4,-.16,'3fae74')):
        c = city_parts()
        c.block(0,0,-.06,w,.36,.42,'7f7a72')
        end = -w/2+.3 if tone!='e24a3a' else w/2-.3
        lathe(c,end,0,[(.1,.13),(.95,.09)],'f1ede2',8)
        lathe(c,end,0,[(.95,.13),(1.14,.05)],tone,8)
        c.block(end,0,1.02,.1,.1,.1,bd._spark('ff5a3c' if tone=='e24a3a' else '66ffb0',9.))
        bd.put(c,'Lainemurdja',x,d,sea,a,haze=.07)
    b.draw('Vanasadam • Kaid',0,0,0)

    blue,pale = ('4b6377','6d889b'),('5d6c78','8596a2')
    for x,d,h,w,l,tone,glass,frame in ((26.6,37.6,4.4,1.3,1.3,'8596a3',blue,'93a3ae'),
                                       (28.4,38.2,4.4,1.3,1.3,'8596a3',blue,'93a3ae'),
                                       (31.4,40.4,3.7,1.7,1.5,'c3c6c4',pale,'d3d5d1'),
                                       (33.6,37.2,3.3,2.2,1.4,'cdbb9f',pale,'d9cab2')):
        linn.reserve(x,d,w+.6,l+.6)
        bd.put(korgmaja(h,w,l,tone,glass,frame),'Tornimäe',x,d,-1.45,.4,haze=.1)

    def quarter(x,d):
        r = linn.rng.random()
        if x<-9:
            # Low houses in front of the hangars.
            return 'villas' if d>32 and x<-19 or r<.3 else 'old'
        if d>39:
            return 'square'
        return 'quarter' if r<.55 else 'industry' if r<.8 else 'park'
    def dry(x,d):
        return d<coast(x)-1.6 and not -9.8<x<1.6
    green = Random(21)
    for i in range(26):
        # Trees on the slope by the Coast Gate leave the tower in view.
        x,d = green.uniform(-9.4,1.),green.uniform(19.,38.)
        if hypot(x+2.4,(d-27.9)*.6)>3.1 and not (d<27. and -5.6<x<.6):
            linn.tree(x,d,green.uniform(.5,.95))
    linn.fill(quarter,where=dry,lit=.3,lamps=3,floors=(2,2,3),roof=('flat','hip','flat'),
              walls=('e9dcc2','d8a07c','c9cfc6','b7674b','efe7d8','d9b98a','8fa3a6'),
              roofs=('9c4a35','7d5146','8a9094','b06146'),rise=.42)
    linn.stats()

    # Beach, pine woods and villas along the bay.
    pirita = bd.City('Pirita',1436,start=57.,near=78.,far=92.,level=sea+.25,top=.4095,turn=.36,shrink=.8,
                     cell=(6.4,4.6),storey=.27,pitch=.23,street=.24,haze=(.2,.42),paint=80.)
    # Stones by the water, sand only at Pirita, and the road along the bay with its lamps.
    def stones(i,j):
        x = -3.9+i*.6
        return xyz(x,min(82.2,shore(x)+(-.5,0.,.25,.5)[j]),sea+(-.3,.02,.13,.2)[j])
    def turf(i,j):
        x = -3.9+i*.6
        d = min(82.2,shore(x)+.4+j*1.65)
        return xyz(x,d,pirita.base(d)-.03)
    def beach(i,j):
        x = 1.3+i*.45
        k = sin(pi*i/30)**.4
        d = shore(x)+(-.42*k,0.,.42,.42+.4*k,.42+.8*k)[j]
        return xyz(x,d,max(sea+(-.2,.06,.17,.23,.25)[j],pirita.base(d)+.02 if j>1 else -9.))
    def road(i,j):
        x = 15.1+i*.7
        d = shore(x)+.62+.42*j
        return xyz(x,d,pirita.base(d)+.012)
    grid_mesh('Shore',100,3,stones,bd._matter('9c968a',pirita.haze,pirita.sky,shade=.7))
    grid_mesh('Wooded shore',100,5,turf,bd._matter('5f7746',pirita.haze,pirita.sky,shade=.7,grain=.9))
    grid_mesh('Shore turf',30,4,beach,bd._matter('d6c39c',pirita.haze,pirita.sky,shade=.88))
    grid_mesh('Service lane',50,1,road,bd._matter('8f8c88',pirita.haze,pirita.sky,shade=.86,pools=.5))
    b = city_parts()
    for i in range(33):
        x = 15.2+i*.93
        d = shore(x)+.56
        b.block(x,d,pirita.base(d)+.13,.016,.016,.26,'6d7478')
        b.block(x,d,pirita.base(d)+.28,.05,.05,.05,bd._lantern())
    bd.put(b,'Pirita tee',0,0,0,haze=.14)
    pirita.put(purjekeskus(),6.5,78.9,.12,name='Pirita purjekeskus',haze=.2,scale=.034)
    pirita.put(klooster(),10.6,78.6,.3,name='Pirita klooster',haze=.18,flood=.3,scale=.046)
    pirita.put(bd.tv_tower(2.45,pod=.54,wide=2.2,tone='ddd9d1'),13.9,79.7,name='Teletorn',haze=.2,flood=.2)
    pirita.reserve(22.3,73.5,4.6,3.2,-.4)
    pirita.put(lauluvaljak(),21.5,74.6,.72,name='Lauluväljak',haze=.13,flood=.22,scale=.042)
    pirita.hill(47.,85.,15.,1.4,8.)
    def bay_side(x,d):
        r = pirita.rng.random()
        if x>27 and d>shore(x)+9:
            return 'estate' if r<.46 else 'villas' if r<.7 else 'field'
        return 'villas' if r<(.3 if x<27 else .55) else 'field'
    # Whole blocks stay behind the shore, not only their middle.
    corners = [(p*cos(.36)-q*sin(.36),p*sin(.36)+q*cos(.36)) for p in (-3.4,3.4) for q in (-2.5,2.5)]
    def inland(x,d):
        return x>-3. and all(d+q>shore(x+p)+.9 for p,q in corners)
    pines = Random(1407)
    for i in range(11500):
        x,d = pines.uniform(-3.6,51.),pines.uniform(60.,90.)
        # The woods thin out towards the city on the right.
        if (d>shore(x)+(1.3 if x>14 else .9) and pines.random()<min(1.,1.25-.022*max(0.,x-12.))
                and pirita.plots.fits(x,d,.2,.2)):
            pirita.tree(x,d,pines.uniform(.17,.221))
    pirita.fill(bay_side,where=inland,lamps=0,leafy=.3,pines=.12,lit=.34,
                slabs=(4,5,6),trees=('3c573a','4d6a42','2f4838','62754a'),paving='6d7a55',lawn='66784a',
                walls=('efe4cf','dcb58d','d9d6ca','c98d6c'),roofs=('9c4f3a','75463a','7f8688'),
                crops=('55703f','5f7746','4c653b'),glow=0.)
    pirita.stats()
    viimsi = bd.hills('Viimsi metsad',[(-31,-.4),(-3.6,-.4),(-2.6,.2),(-1.,.38),(2,.52),(6,.6),(9,.56),(13,.78),(17,.98),
                              (21,.9),(25,1.18),(31,1.08)],d=99.,foot=.4136,haze=.44,seed=7,canopy=.12,detail=.7)
    at_sea('Viimsi metsad',viimsi,((-3.7,-1.4,True),(-1.4,99.,False)))
    # Low islands at the edge of the gulf. The lighthouse stands on the northern point of Naissaar.
    isles = bd.hills('Saared',[(-31,-.4),(-20.8,-.4),(-20.2,.1),(-18.6,.32),(-15.4,.38),(-13.4,.3),(-12.5,.1),(-12.,-.4),
                               (-9.5,-.4),(-9.,.1),(-8.2,.25),(-6.6,.28),(-5.7,.18),(-5.3,.08),(-4.9,-.4),(31,-.4)],
                     d=162.,foot=.4136,haze=.36,seed=4,canopy=.07,detail=.7,mist=.05)
    at_sea('Saared',isles,((-20.7,-12.1,True),(-9.4,-5.,True)))
    b = city_parts()
    lathe(b,0,0,[(0,.17),(1.3,.13)],'f1ece2',10)
    lathe(b,0,0,[(1.3,.13),(2.1,.11)],'b8372c',10)
    lathe(b,0,0,[(2.1,.16),(2.2,.16)],'3a3f44',10)
    lathe(b,0,0,[(2.2,.1),(2.42,.1)],bd._spark('ffe0a4',14.),8)
    lathe(b,0,0,[(2.42,.13),(2.62,.02)],'b8372c',8)
    x,d,z = isles.crest(-13.2)
    bd.put(b,'Naissaare tuletorn',x,d,z-.4,haze=.2,paint=True)


landscape()
walls()
church()
shipping()
town_hall()
plots = landmarks()
old_town(plots)
paving()
sadam()
gardens(plots)
squares(plots)
trees(plots)
walking()
banner()
flowerbeds(plots)
kiosks()

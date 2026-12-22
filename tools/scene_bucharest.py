"""Bucharest • a late-summer concert in the gardens of the Romanian Athenaeum.

A circular drum is set into the square foyer. The front portico sees the
gardens on the courtyard's axis, oblique to the boulevard and to the camera.
"""
from math import atan2, hypot, radians, tau
from random import Random
from hillside import aim_camera
from city_districts import District, ridge
from city_kit import city_bond, city_paving
from city_plots import Plots, fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour, tyre_offset

angle = radians(9.21)
distance = 1.427*focus
aim_camera(xyz(0,-distance*cos(angle),3.21+distance*sin(angle)),9.21,415)
spin = .273
ca, sa = cos(spin),sin(spin)
dice = Random(1888)
pick, between = dice.choice, dice.uniform


def park(u, v):
    return u*ca-v*sa-1.19, v*ca+u*sa+.89


def place(b, label, x=0, y=0, z=0, rot=0):
    return b.draw(label,*park(x,y),z,spin+rot)


plots = Plots()
planting = []


def plant(x, d, z, h, spread, well=False):
    planting.append((x,d,z,h,spread,well))


group('12  •  Ateneul Român')
surface('Ateneu • plaster','ffe1ad',.79,texture=('dda96f',(3,3,4),.012))
surface('Ateneu • carved lime','fff1cf',.62,texture=('e3c9ad',(8,7,7),.006))
surface('Ateneu • base','d7c2a8',.71,texture=('89796b',(2,5,6),.018))
surface('Gilded lyres','e5b642',.294,.78)
surface('Baroque lead','4a5e78',.42,.49,('2d3a4d',(.97,2.41,1.7),.01))
surface('Copper bosses','9eb0b7',.403,.64)
wall, trim, base = 'Ateneu • plaster','Ateneu • carved lime','Ateneu • base'
lead, bead, gold = 'Baroque lead','Copper bosses','Gilded lyres'
glass = ('cool','cool','smoke','honey','amber','curtain')


def disk(b, x, y, z, radius, depth, mat, n=24):
    b.tube((x,y,z),(x,y-depth,z),radius,mat,n=n)


def sash(b, x, y, z, w, h, pane, long=False):
    shoulder = h-w*.41
    arch(b,x,y-.025,z,w,h,.41*w,pane)
    archivolt(b,x,y-.081,z+shoulder,w/2,.41*w,.105*w,.084,trim)
    b.block(x,y-.033,z+shoulder,w,.033,.077*w,'bronze')
    b.block(x,y-.071,z-.039,w*1.46,.152,.08,trim)
    b.block(x,y-.108,z+h,.137*w,.136,.155*w,base)
    for s in (-1,1):
        b.block(x+.55*s*w,y-.037,z+shoulder/2,w*.103,.08,shoulder,trim)
        b.block(x+.553*s*w,y-.05,z+shoulder,w*.186,.146,.063,trim)
    for k in ([0,.31,-.31] if long else [0]):
        b.block(x+k*w,y-.049,z+shoulder*.5,.04*w,.037,shoulder,'iron')
    for t in ([.34,.63,.86] if long else [.62]):
        b.block(x,y-.051,z+shoulder*t,w,.044,.044*w,'iron')


def ionic(b, x, y, detailed):
    # A subtle entasis, a fluted shaft and pairs of opposing volutes.
    b.block(x,y,.429,.608,.608,.126,base)
    lathe(b,x,y,[(.486,.273),(.54,.277),(.571,.237),(.603,.261),
                  (.632,.25),(.658,.21)],trim,20)
    profile = [(.644,.21),(1.95,.212),(4.167,.179)]
    rings(b, [[(x+cos(t*tau/48)*r*q,y+sin(t*tau/48)*r*q,z)
               for t in range(48) for q in ([.901] if t%2 and detailed else [1])]
              for z,r in profile],trim)
    lathe(b,x,y,[(4.15,.185),(4.19,.208),(4.23,.197),(4.305,.261),
                  (4.345,.271)],trim,18)
    b.block(x,y,4.38,.602,.539,.147,trim)
    b.block(x,y,4.486,.684,.617,.09,trim)
    for s in (-1,1):
        for q in (-1,1):
            b.tube((x+s*.247,y+q*.207,4.362),(x+s*.247,y+q*.308,4.362),.131,trim,n=14)
            if detailed:
                b.tube((x+s*.247,y+q*.305,4.362),(x+s*.247,y+q*.322,4.362),.079,base,n=12)
                b.tube((x+s*.247,y+q*.319,4.362),(x+s*.247,y+q*.346,4.362),.039,trim,n=10)
        if detailed:
            for j in range(6):
                a = (j+.5)*pi/6
                b.vertical(x+cos(a)*.232,y+s*sin(a)*.232,4.25,4.322,.031,base,n=6)


b = city_parts()
# Stone socle, ceremonial staircase, rear annex.
for k in range(6):
    top = .0655+.061*k
    b.block(0,-6.341+.127*k,(top-.046)/2,8.747-.151*k,2.6,top+.046,base if k<5 else trim)
b.block(0,0,.154,10.81,10.93,.429,base)
b.block(0,.07,2.47,10.52,10.786,4.22,wall)
b.block(0,6.,1.981,9.63,4.07,3.99,wall)
frieze(b,0,6.,[(3.975,9.88,4.435),(4.611,8.59,2.83)],lead)
for z,extra,h,m in [(.399,.17,.187,trim),(.59,.1,.093,trim),(3.173,.097,.081,base),
                    (4.35,.117,.16,trim),(4.491,.084,.103,base),(4.63,.274,.172,trim)]:
    b.block(0,.07,z,10.52+extra,10.78+extra,h,m)
frieze(b,0,.07,[(4.721,10.84,11.1),(5.218,9.42,9.68)],lead)
for side in (-1,1):
    b.block(side*4.576,-5.321,2.373,1.516,.328,3.85,trim)
    sash(b,side*4.573,-5.485,.764,.682,2.786,'honey',True)
    for x in [4.014,5.153]:
        b.block(side*x,-5.522,2.2,.147,.135,3.343,base)
    wing = city_parts()
    for i in range(7):
        u = (i-3)*1.461
        sash(wing,u,0,.807,.716,2.813,pick(glass),True)
        wing.block(u,-.091,.622,1.014,.22,.258,base)
        wing.block(u-.677,-.084,2.561,.123,.13,3.412,trim)
        wing.block(u-.677,-.104,4.124,.271,.208,.109,trim)
        for t in range(4):
            wing.block(u-.52+t*.35,-.104,4.271,.079,.202,.093,base)
    place(wing,'Ateneu • side arcade',side*5.258,.052,0,side*pi/2)
for i in range(5):
    x = (i-2)*1.412
    sash(b,x,-5.332,.393,.918,2.617,'amber' if i in (1,2,4) else 'honey',True)
    for s in (-1,1):
        b.block(x+s*.216,-5.438,.689,.384,.093,.509,'7c3931')
        b.block(x+s*.242,-5.5,.689,.273,.032,.376,'532724')
        b.block(x+s*.452,-5.394,1.637,.076,.101,2.334,'bronze')
    # The five portrait mosaics have separate gilt and blue enamel rings.
    for level,(r,m) in enumerate([(.446,trim),(.384,gold),(.344,'202d50'),(.286,'955842')]):
        disk(b,x,-5.327-.024*level,3.761,r,.034,m)
    disk(b,x,-5.438,3.813,.106,.03,'ecc18f',9)
    disk(b,x,-5.447,3.724,.072,.035,'392f35',10)
    b.vertical(x,-5.437,3.575,3.686,.172,['a7362b','2c6f7a','802d3a','355387','881d21'][i],.09,10)
    b.block(x,-5.459,3.92,.211,.053,.056,gold)
for y in [-6.812,-5.867]:
    for x in [-3.53,-2.118,-.706,.706,2.118,3.53]:
        if y<-6 or abs(x)>3:
            ionic(b,x,y,y<-6)
for z,w,h,m in [(4.529,7.871,.124,trim),(4.694,7.803,.225,wall),
                (4.839,7.98,.062,trim),(4.94,7.96,.14,base),(5.085,8.184,.16,trim)]:
    b.block(0,-6.226,z,w,2.101+.28*(w-7.87),h,m)
for j in range(42):
    b.block(-3.85+j*.188,-7.311,4.939,.106,.109,.131,trim)
polygon(b,[(-4.151,5.155),(4.151,5.155),(0,6.392)],-7.331,2.9,trim)
polygon(b,[(-3.492,5.217),(3.492,5.217),(0,6.248)],-7.349,.023,wall)
for s in (-1,1):
    for level in [0,1]:
        b.tube((0,-7.421,6.383-.168*level),
               (s*(4.224-.598*level),-7.421,5.159+.024*level),
               .081 if level==0 else .029,trim,n=6)
    b.add([(u,v,z) for v in (-7.388,-4.41) for u,z in [(0,6.436),(4.185*s,5.22)]],
          [(0,1,3,2) if s>0 else (2,3,1,0)],lead)
place(b,'Athenaeum • Ionic portico, galleries and portraits')
plots.reserve(*park(0,0),11.04,11.31,spin)
plots.reserve(*park(0,6),10.02,4.62,spin,fixed=True)
plots.reserve(*park(0,-6.192),8.94,3.187,spin,fixed=True)

# The high drum is a ring of recessed oculi. A slightly projecting bay at
# each rib supports an anthemion on the edge of the lead dome.
drum = city_parts()
facets = 20
alpha = pi/facets
radius = 4.478
outer = radius/cos(alpha)
lathe(drum,0,0,[(4.683,outer),(6.934,outer)],wall,facets,alpha)
for z,r,h,m in [(5.165,.144,.13,base),(5.263,.193,.073,trim),
                (6.727,.053,.128,base),(6.849,.141,.078,trim),
                (6.94,.212,.115,trim),(7.02,.24,.051,bead)]:
    drum.vertical(0,0,z-h*.5,z+h*.5,outer+r,m,n=60)
for j in range(facets):
    bay = city_parts()
    v = -radius
    x = radius*sin(alpha)/cos(alpha)
    for ii,(r,m) in enumerate([(.646,base),(.604,trim),(.541,'f6d09c'),(.475,'bronze'),
                                (.423,pick(['cool','curtain','smoke','cool']))]):
        disk(bay,0,v-.023*ii,5.967,r,.037,m)
    for k in range(6):
        a = k*pi/6.
        dx,dz = .419*cos(a),.419*sin(a)
        bay.tube((-dx,v-.134,5.967-dz),(dx,v-.134,5.967+dz),.016,base,n=4)
    disk(bay,0,v-.14,5.967,.129,.028,gold,12)
    bay.block(x,v-.037,6.02,.153,.174,1.508,trim)
    for z in [5.355,6.631]:
        bay.block(x,v-.054,z,.247,.235,.108,trim)
    for k in range(5):
        bay.block((k-2)*.255,v-.098,6.734,.117,.27,.158,trim)
    lathe(bay,x,v,[(6.972,.171),(7.055,.173),(7.122,.092),(7.19,.113),(7.37,.025)],bead,9)
    place(bay,'Rotunda • oculus',rot=j*tau/facets)

profile = [(7.04,4.612),(7.295,4.332),(7.816,3.612),(8.247,2.788),
           (8.557,2.02),(8.736,1.413),(8.792,.98)]
# Let the highlight roll over the lead, keeping a hard break at
# the belt courses. Each rib is one sweep seated into the dome.
start = len(drum.fs)
lathe(drum,0,0,profile,lead,80)
skin = range(start,len(drum.fs)-2)
for i in range(40):
    a = (i+.5)*tau/40
    width = .046 if i%2 else .025
    rows = []
    for j,(z,r) in enumerate(profile):
        z0,r0 = profile[max(j-1,0)]
        z1,r1 = profile[min(j+1,len(profile)-1)]
        slope = atan2(r0-r1,z1-z0)
        ring = []
        for k in range(6):
            h = width*(.36+cos(k*tau/6))
            t = width*sin(k*tau/6)
            q = r+h*cos(slope)
            ring.append((q*cos(a)-t*sin(a),q*sin(a)+t*cos(a),z+h*sin(slope)))
        rows.append(ring)
    rings(drum,rows,bead if i%2 else '3c485f')
for z,r in profile[2:5]:
    lathe(drum,0,0,[(z-.011,r+.021),(z+.016,r+.034),(z+.032,r-.035)],'69778d',80,caps=False)
lathe(drum,0,0,[(8.773,1.041),(8.845,1.208),(8.934,.931),
                (9.004,.818),(9.305,.631),(9.443,.239)],bead,32)
for i in range(16):
    a = tau*i/16
    u,v = cos(a),sin(a)
    drum.tube((1.244*u,1.244*v,8.778),(.821*u,.821*v,9.241),.114,lead,.054,8)
    drum.vertical(1.139*u,1.139*v,8.897,9.182,.086,gold,.016,8)
    drum.tube((.916*u,.916*v,9.066),(.752*u,.752*v,9.362),.034,gold,n=6)
lathe(drum,0,0,[(9.382,.312),(9.526,.22),(9.595,.117),(9.762,.069),
                (9.85,.145),(9.949,.103),(10.04,.036),(10.685,.017)],gold,16)
cupola = place(drum,'Ateneu • flared cupola with gilt crown')
for i in skin:
    cupola.data.polygons[i].use_smooth = True


group('13  •  Grădina Ateneului')
stonework = surface('Linden • granite','d9cdbd',.658,texture=('a78e82',(2.97,2.66,6),.012))
city_paving(stonework,.744,.476,spin)
surface('Linden • lawn','84aa51',.818,texture=('34622e',(3.21,3.28,2),.041))
surface('Linden • parterres','4f772b',.765,texture=('182a13',(7.45,8.46,4),.041))
paving, turf, hedge = 'Linden • granite','Linden • lawn','Linden • parterres'
grid_mesh('Road bed',41,59,lambda i,j:xyz(-85+4.25*i,-149+3.93*j,-.034),paving)
for s in (-1,1):
    for x,y,h in [(7.613,-6.773,5.126),(8.05,-1.062,7.542),(6.822,4.372,7.159),
                  (10.616,-8.16,6.342),(11.319,1.15,6.247),(9.695,-12.553,5.155),
                  (9.906,-15.289,5.334),(10.541,-20.81,5.347),(10.257,-23.113,4.717)]:
        plant(*park(s*x+between(-.125,.3),y),-.048,h+between(-.35,.396),1.176)
    lamp('Greek revival • amber',xyz(*park(s*2.97,-8.456),.268),61,.83,
         'ffd9a1',xyz(*park(s*2.39,-6.684),3.251))
    lamp('Greek revival • torch',xyz(*park(s*5.61,-6.213),.232),38,.615,
         'ffbb8a',xyz(*park(s*4.446,-5.521),3.616))
    lamp('Cornice • drum',xyz(*park(s*2.774,-5.861),5.016),77,.932,
         'ffcd8a',xyz(*park(s*2.06,-4.085),6.1))
    lamp('Cupola • cool leads',xyz(*park(s*5.15,-3.683),7.162),206,1.536,
         '87bbff',xyz(*park(s*1.45,-1.663),8.161))

# Paths in bronze-grey pavers surround a circular garden. Keep the narrow
# metal edging and the clipped banks above the paths for moving viewpoints.
garden_floor = city_parts()
borders = city_parts()
petals = city_parts()
for j,(a,b) in enumerate([('db3453','982848'),('fa93a7','d64b74'),('ffdfcb','e29597'),
                           ('fcad28','db5d26'),('fb4b46','ae2444'),('c86fab','682788')]):
    surface('Concert roses '+str(j),a,.78,texture=(b,(9,11,6),.012))
surface('Roundel • bronze','437063',.64,.49,('1f312d',(6,8,4),.013))


def band(b, path, thickness, z, h, mat, *, street=False):
    """Bevel the shoulders without leaving gaps on tight bends."""
    vs,fs = [],[]
    for j,(x,v) in enumerate(path):
        lo,hi = path[max(j-1,0)],path[min(j+1,len(path)-1)]
        dx,dy = hi[0]-lo[0],hi[1]-lo[1]
        l = thickness*.5/hypot(dx,dy)
        if street:
            # All lanes of the avenue share identical cross-sections.
            dx, dy, l = 0., -1., thickness*.5
        k = len(vs)
        vs.extend((x+dy*l*s,v-dx*l*s,z+h*f) for f,s in
                  [(0,1),(.77,1),(1,.84),(1,-.84),(.77,-1),(0,-1)])
        if j:
            fs.extend((k-6+t,k+t,k+1+t,k-5+t) for t in range(5))
    fs.extend([tuple(reversed(range(6))),tuple(range(len(vs)-6,len(vs)))])
    b.add(vs,fs,mat)


def bed(b, points, palette, r=.135, height=.27, density=12):
    # A clump of low rounded leaves with only the topmost flowers visible.
    for a,c in zip(points,points[1:]):
        for j in range(max(1,round(hypot(a[0]-c[0],a[1]-c[1])*density))):
            t = dice.random()
            u = a[0]+t*(c[0]-a[0])+between(-r,r)
            v = a[1]+t*(c[1]-a[1])+between(-r,r)
            ht = height*between(.57,1.17)
            rad = r*between(.42,.91)
            lathe(b,u,v,[(.016,rad*.41),(ht*.715,rad),(ht,rad*.32)],
                  pick(['375125','567032','34863b','81a63f']),5)
            tone = 'Concert roses '+str(pick(palette))
            for z in (ht,ht+.02):
                x,y = u+between(-rad,rad)*.47,v+between(-rad,rad)*.47
                lathe(b,x,y,[(z-.046,rad*.37),(z,rad*.69),(z+.042,rad*.23)],tone,5)


mid_y = -15.414


def arc(r, start=0, sweep=tau, steps=96):
    return [(r*cos(a),mid_y+r*sin(a))
            for k in range(steps+1) for a in (start+sweep*k/steps,)]


garden_floor.vertical(0,mid_y,-.053,.026,4.615,base,n=100)
garden_floor.vertical(0,mid_y,.022,.049,4.521,turf,n=100)
garden_floor.vertical(0,mid_y,.047,.086,.944,paving,n=32)
for radius in [4.583,6.265,6.38]:
    band(garden_floor,arc(radius),.043,-.035,.069 if radius<5 else .012,'89715d')
for j in range(4):
    band(garden_floor,arc(5.21,pi/8+j*pi/2,pi/4,22),.093,-.035,.014,'a18166')
for r in [1.359,3.65]:
    band(borders,arc(r),.212,.023,.194,hedge)
for r,m in [(1.759,[1,2,3]),(3.325,[4,4,0]),(4.274,[2,1,0])]:
    bed(petals,arc(r),m,.126,.30,14)
for j in range(8):
    a = j*tau/8
    bed(petals,[(2.514*cos(a)+.477*cos(t),mid_y+2.514*sin(a)+.477*sin(t))
                for k in range(14) for t in (tau*k/13,)], [5,2,0],.15,.362,12)
    for k in [-1,1]:
        q = a+k*.269
        lathe(borders,2.663*cos(q),mid_y+2.663*sin(q),
              [(.023,.101),(.263,.214),(.41,.18),(.453,.092)],hedge,9)
for s in (-1,1):
    garden_floor.block(s*9.503,-15.883,-.009,5.883,15.95,.072,turf)
    garden_floor.block(s*10.353,-1.35,.002,4.204,13.061,.078,turf)
    band(borders,[(s*12.211,-23.264),(s*12.211,4.961)],.43,.014,.393,hedge)
    for idx,centre in enumerate([-21.08,-16.13,-11.149]):
        garden_floor.block(s*7.817,centre,.016,2.85,4.015,.078,turf)
        for line in [6.692,8.826]:
            bed(petals,[(s*line,centre-1.645),(s*line,centre+1.645)],
                [[5,2],[1,0],[2,4]][idx],.18,.349,16)
        for k in [-1,1]:
            band(borders,[(s*6.61,centre+k*1.76),(s*8.896,centre+k*1.76)],.211,.045,.232,hedge)
    for j in range(4):
        centre = -22.274+j*4.568
        city_lamp(*park(6.147*s,centre),-.034,1.692,power=2.08)
        for t in [-1,1]:
            seat = city_parts()
            for level in range(4):
                seat.block(0,-.076+.047*level,.176,.792,.041,.029,'timber')
            for z in [.234,.304,.369]:
                seat.block(0,.094+.16*(z-.234),z,.792,.029,.054,'timber')
            for end in [-.316,.316]:
                seat.tube((end,-.089,-.029),(end,-.073,.172),.022,'iron',n=5)
                seat.tube((end,.083,-.029),(end,.116,.394),.022,'iron',n=5)
                seat.block(end,.001,.135,.061,.239,.037,'iron')
            place(seat,'Promenade • bench',s*6.202,centre+.696*t,-.012,-s*pi/2)
    for i in range(5):
        u,v=s*(11.722+.232*sin(i*2.14)),-22.074+3.33*i
        plant(*park(u,v),.023,between(3.816,5.097),1.24)

place(garden_floor,'Ground cover • borders')
place(borders,'Parterres • clipped box')
place(petals,'Ground cover • concert roses')
plinth = city_parts()
frieze(plinth,0,0,[(.057,1.062,.844),(.164,1.061,.843),(.226,.833,.695),
                   (.341,.76,.59),(1.012,.624,.514),(1.101,.71,.549)],trim)
plinth.block(0,-.31,.723,.374,.056,.291,'bronze')
for t in range(3):
    plinth.block(0,-.343,.799-t*.067,.224-t*.013,.012,.017,gold)
plinth.block(0,0,1.138,.725,.578,.101,'Roundel • bronze')
alloy = 'Roundel • bronze'
for side in (-1,1):
    u = .073*side
    plinth.block(u,-.046*side,1.214,.094,.181,.081,alloy)
    plinth.tube((u,-.042*side,1.21),(u,.019,1.567),.043,alloy,.072,8)
    plinth.tube((side*.12,.014,1.921),(side*.179,-.039,1.738),.063,alloy,.041,7)
    plinth.tube((side*.179,-.039,1.738),(side*.107,-.078,1.506),.045,alloy,.029,7)
lathe(plinth,0,0,[(1.421,.187),(1.759,.138),(1.927,.186),(1.975,.072)],alloy,10,stretch=.713)
lathe(plinth,0,-.012,[(1.961,.053),(1.99,.069),(2.021,.087),(2.104,.096),(2.16,.062)],alloy,10)
place(plinth,'Mihai Eminescu',0,mid_y)
lamp('Roundel • uplight',xyz(*park(.5,mid_y-.963),.135),4.73,.476,'ffd8aa',
     xyz(*park(0,mid_y),1.71))
strollers('Garden • visitors',3152,
          [(*park(u,v),-.034,n) for u,v,n in
           [(-3.417,-8.171,3),(2.89,-9.526,2),(-1.51,-9.414,1),(-4.51,-12.218,2),
            (4.48,-12.458,2),(5.183,-16.628,1),(-5.181,-16.94,2),(-4.45,-18.821,1),
            (2.366,-20.151,2),(-3.151,-21.428,3),(1.616,-23.311,1),
            (-1.556,-7.945,2),(5.522,-6.516,1)]],
          ['998361','e2d6bb','687682','d95541','49516a','cfaec3','f5c55b','9f7361'],.532)


group('14  •  Calea Victoriei')
# The narrow Orthodox bell towers and the taller interwar apartment blocks
# sit at different distances, breaking the flat silhouette of the plain.
walls = ('cream','bba585','rose','eab682','dfc49c','e6cdb5','white','stone')
for name,tone,shade in [('Terracotta','b16148','8e4232'),('Clay','7e6054','4d3d3a')]:
    city_bond(surface(name,tone,.71,texture=(shade,(4.1,3.1,2.8),.013)),course=.111)
roofs = ('tile','zinc','slate','Terracotta','Clay','copper')

# Lay out the shop fronts before the skyline, including the projecting
# awnings and corner pavilions. The two grids meet at a 16 degree angle.
frontage = [19.267+i*10.34 for i in range(3)]
for s in (-1,1):
    for xbase in frontage:
        for j in range(3):
            plots.reserve(*park(s*xbase,8.041-10.194*j),6.572,10.067,spin)
    plots.reserve(*park(s*(frontage[0]-2.431),4.98),3.918,3.918,spin,fixed=True)

skyline = [(14.02,.094),(22.72,.161),(30.31,.29),(37.88,.442),
           (46.53,.557),(55.189,.643),(62.136,.726),(68.154,.79)]
bells = [[-31.44,25.151],[-16.83,17.681],[5.19,30.713],[-34.935,28.135],
         [20.302],[-10.316],[2.164],[]]
spires = []
for i,(d,_) in enumerate(skyline):
    scale = 1-.083*i
    # Keep each group of three towers together along the skyline.
    spires.append([])
    for x in bells[i]:
        for step in range(16):
            y = d-3.275+1.904*step
            if plots.reserve(x,y,5.175*scale,3.842*scale):
                spires[i].append((x,y+.406))
                break

far = Random(1926)
for i,(d,haze) in enumerate(skyline):
    row = District('București • skyline '+str(i+1),2505+i,haze,
                   spaced_dormers=True,roof_course=.107)
    scale = 1-.083*i
    u = -54.317+far.uniform(-1.6,1.27)
    while u<53:
        w = far.uniform(4.109,7.56)*scale
        h = far.uniform(3.256,6.673)*scale
        modern = far.random()<.142*i
        if modern:
            h += far.uniform(1.12,3.231)*scale
        turn = .183*sin(.147*u+i*.773)+far.uniform(-.083,.095)
        y = d+far.uniform(-1.04,1.312)*scale
        x = u+w/2
        width,depth = fit_plot(w,far.uniform(4.21,6.11)*scale,turn,.103*scale)
        tone,tile = far.choice(walls),far.choice(roofs)
        rise = far.uniform(.552,1.273)*scale
        bays = far.randrange(4,9)
        dormers = not modern and i<4 and far.random()<.62
        stacks = 0 if modern else far.randrange(1,4)
        if plots.reserve(x,y,width+.178*scale,depth+.178*scale,turn):
            row.house(x,y,-.113,width,depth,h,max(2,round(h*(.91 if modern else .687)/scale)),
                      tone,tile,turn,style='flat' if modern else 'hip',rise=rise,bays=bays,
                      dormers=dormers,chimneys=stacks,roof_detail=i<3)
        u += w+far.uniform(.315,2.38)*scale
    if i < 4:
        for k in range(17):
            plant(-33.34+4.235*k+far.uniform(-1.4,1.311),d-4.01,-.145,
                  far.uniform(4.71,7.119)*scale,1.291)
    for x,y in spires[i]:
        roof = far.choice(['zinc','copper','copper'])
        row.lantern(x,y,-.034,11.31*scale,2.776*scale,'cream',roof,dome=True)
        for side in (-1,1):
            row.lantern(x+1.842*scale*side,y-1.235*scale,-.034,9.161*scale,
                        1.294*scale,'cream',roof,dome=True)
    if i==4:
        for x in [-25.56,-22.83,-6.461,9.513,12.83,29.112]:
            p = city_parts()
            h = far.uniform(5.148,7.614) if x!=9.513 else 8.471
            p.block(0,0,h/2,2.133,1.749,h,'576b78')
            for j in range(11):
                p.block(0,0,h*(1-j/11),2.184,1.802,.06,'c7d7db')
            for j in range(3):
                p.block(j*.551-.55,-.88,h/2,.068,.072,h,'87a3ad')
            p.block(-.38,0,h+.163,1.068,.88,.566,'9da49d')
            turn = far.uniform(-.7,.7)
            if plots.reserve(x,d-2.18,2.259,1.885,turn):
                row.finish(p,x,d-2.18,-.041,turn)

# Rounded corner pavilion with a mansard, attic lights and a widow's walk.
# A slightly wider, lower version faces the garden from the other side.
def pavilion(u,v,h,r,ang,layer):
    p = city_parts()
    p.vertical(0,0,-.05,h,r,wall,n=24)
    for i in range(4):
        z = i*h/4.
        p.vertical(0,0,z-.06,z+.082,r+.087,trim,n=24)
        for j in range(12):
            a = j*pi/6
            corners = [(q,-r-.006,t) for q,t in [(-.157*r,z+.27),(.157*r,z+.27),
                       (.157*r,z+.752*h/4),(-.157*r,z+.752*h/4)]]
            p.add([(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),l) for x,y,l in corners],
                  [(0,1,2,3)],pick(glass))
            p.vertical(r*cos(a+pi/12),r*sin(a+pi/12),z,z+h/4,.088,trim,n=5)
    lathe(p,0,0,[(h-.144,r*1.12),(h+.121,r*1.143)],trim,24)
    profile = [(h+.12,r*1.162),(h+r*.438,r*.963),(h+r,r*.741),(h+1.194*r,r*.323)]
    start = len(p.fs)
    lathe(p,0,0,profile,lead,24)
    slates = range(start,len(p.fs)-2)
    for j in range(12):
        a = j*pi/6
        for k in range(3):
            p.tube(*[(q*cos(a),q*sin(a),z) for z,q in profile[k:k+2]],.042,bead,n=6)
        a += pi/12
        p.tube((.937*r*cos(a),.937*r*sin(a),h+.531*r),
               (1.015*r*cos(a),1.015*r*sin(a),h+.531*r),.181,base,n=12)
        p.tube((1.012*r*cos(a),1.012*r*sin(a),h+.531*r),
               (1.028*r*cos(a),1.028*r*sin(a),h+.531*r),.124,pick(glass),n=10)
    lathe(p,0,0,[(h+1.19*r,.469),(h+1.244*r,.512),(h+1.29*r,.119),(h+1.68*r,.022)],gold)
    cap = layer.finish(p,*park(u,v),0,spin+ang)
    for i in slates:
        cap.data.polygons[i].use_smooth = True
    plots.reserve(*park(u,v),r*2.345,r*2.345,spin,fixed=True)


for side in [-1,1]:
    quarter = District('Concert halls • French balconies',2212+side,.075,spaced_dormers=True)
    for street,xbase in enumerate(frontage):
        for j in range(3):
            v = 8.041-10.194*j
            tall = between(4.93,7.1)
            quarter.house(*park(side*xbase,v),-.17,9.799,5.48,tall,4,pick(walls),lead,spin-side*pi/2,
                          style='hip',rise=1.37,bays=9,dormers=j!=1,chimneys=4,
                          roof_detail=True,standing_seams=True,skylights=j==1)
            # Complete both long walls along the boulevard, with pilasters
            # at street level and tall French windows above each shop.
            shop = city_parts()
            for face in (-1,1):
                for bay in range(9):
                    xx = (bay-4)*1.084
                    if face>0:
                        for k in range(1,4):
                            zz = (k+.49)*tall/4-.17
                            shop.block(xx,2.756,zz,.464,.068,.532*tall/4,pick(glass))
                            shop.block(xx,2.826,zz-.265*tall/4,.668,.104,.081,trim)
                            shop.block(xx,2.797,zz,.026,.036,.528*tall/4,trim)
                    shop.block(xx,face*2.796,.481,.892,.116,1.08,pick(glass))
                    shop.block(xx-.495,face*2.817,.485,.122,.176,1.224,base)
                    shop.block(xx,face*2.967,1.077,1.055,.557,.099,
                               ['bottle','edd5af','7c3431'][(j+street+bay//3)%3])
                shop.block(0,face*2.801,1.213,9.831,.177,.113,trim)
            for t in range(6):
                x = .862*t-2.147
                shop.block(4.912,x,.471,.135,.69,1.071,pick(glass))
                shop.block(-4.912,x,.471,.135,.69,1.071,pick(glass))
            quarter.finish(shop,*park(side*xbase,v),0,spin-side*pi/2)
            if j==0 and street==0:
                pavilion(side*(xbase-2.431),v-3.061,tall+.134,1.624,0,quarter)
            if j==2 and street==1 and side>0:
                pavilion(side*(xbase-2.233),v-2.881,tall+.176,1.761,0,quarter)
            for k in range(3):
                plant(*park(side*(xbase-3.834),v-2.771+k*2.913),-.051,between(3.39,5.18),1.1)
    for x in [7.061,8.352]:
        plant(*park(x*side,-1.317+between(-1.51,1.38)),-.045,between(4.7,6.237),1.215)
ridge('Câmpia Română',2507,77.384,1.07,.828,.796,('6d8863','405c59'),trees=302)


group('15  •  Evening promenade')
# In front, the busier cross street curves into a quiet plane-tree avenue.
surface('Carriageway','807571',.657,texture=('494449',(3.666,3.246,5),.027))
granite = surface('Warm paving','dfccbb',.732,texture=('aa917a',(6.4,6.1,5),.015))
city_paving(granite,1.11,.444)
asphalt, stone = 'Carriageway','Warm paving'
roads, bollards = city_parts(),city_parts()
roads.block(0,-29.813,-.017,131,4.956,.086,asphalt)
entrance = -8.513
crossings = [entrance,4.55,17.503]
parking = 13.826
for s in (-1,1):
    north = s>0
    kerb = -27.26 if north else -32.353
    openings = [(x,.932) for x in crossings]
    mouths = [(-parking,1.062),(parking,1.062)] if north else [
        (entrance-9.268,2.503),(entrance+9.268,2.503)]
    plots_beside = sorted([(x-w,x+w) for x,w in mouths])
    for low,high in zip([-56]+[r for _,r in plots_beside],[l for l,_ in plots_beside]+[56]):
        depth = 3.712 if north else 3.146
        roads.block((low+high)/2,-25.452 if north else -33.88,.005,high-low,depth,.106,stone)
    def clear(x,margin):
        return all(abs(x-u)>w+margin for u,w in openings+mouths)
    # Trim individual kerb stones against the exact edges of the openings.
    gaps = sorted([(x-w,x+w) for x,w in openings+mouths])
    for low,high in zip([-56]+[r for _,r in gaps],[l for l,_ in gaps]+[56]):
        n = max(1,round((high-low)/1.18))
        step = (high-low)/n
        for i in range(n):
            roads.block(low+(i+.5)*step,kerb,.065,step-.021,.172,.081,base)
    for k in range(-9,10):
        x = k*2.49
        for side in (-1,1):
            u = x+side*.622
            if clear(u,.152):
                bollards.vertical(u,kerb+.238*s,.057,.319,.041,'iron',n=7)
        if k%2==1 and clear(x,.186):
            city_lamp(*park(x,kerb+.392*s),.058,2.095,power=2.137)

for x in crossings:
    for j in range(12):
        roads.block(x,-31.951+j*.388,.028,1.564,.171,.009,'joinery')
    for s in (-1,1):
        rings(roads,[[(x+dx,-29.813+s*v,z+bias) for dx,v,z in
                       [(-.886,2.475,.026),(.886,2.475,.026),(.886,2.914,.059),(-.886,2.914,.059)]][::s]
                     for bias in (-.08,0)],stone)
for j in range(44):
    x = -33.+1.432*j
    if min(abs(x-a) for a in crossings)>1.568:
        roads.block(x,-29.809,.029,.761,.058,.009,'joinery')

for s in [-1,1]:
    # Six recessed bays along each garden wall. Cars and lamps stand
    # either side of the kerb, clear of the awnings and corner turrets.
    x = s*parking
    roads.block(x,-11.682,-.012,2.124,31.306,.076,asphalt)
    plots.reserve(*park(x,-11.695),2.191,31.332,spin)
    for margin in (-1,1):
        roads.block(x+margin*1.092,-11.608,.026,.072,31.22,.077,base)
    for j in range(6):
        y = 2.118-3.984*j
        saloon('Athénée • parked saloon',*park(x+.552*s,y),.026-tyre_offset(1.346),
               1.346,spin+s*pi/2,pick(['404a5c','white','9ea8a9','846f60','8c3c29','407573']))
        city_lamp(*park(s*12.586,y-1.394),-.034,1.487,power=1.664)
        for t in (-1,1):
            roads.block(x+.602*s,y+t*.925,.027,.742,.047,.009,'joinery')
    # An avenue of lamps terminates in two stone gateposts.
    for j in range(3):
        x,y = s*(3.572+3.815*j),-23.813
        frieze(bollards,x,y,[(.037,.36,.36),(.127,.36,.36),(.176,.27,.27),
                             (.686,.269,.269),(.709,.34,.34),(.788,.343,.343)],trim)
        lathe(bollards,x,y,[(.785,.095),(.912,.14),(1.018,.06)],base,10)
        if j==0:
            bollards.vertical(x,y,.848,3.346,.029,'iron',.016,n=8)
            lathe(bollards,x,y,[(3.344,.031),(3.394,.053),(3.463,.017)],gold,9)
            tricolour('Drapelul României',*park(x,y),3.318,.889,
                      ('133b8f','ffcf16','ce1528'),-.17,vertical=True)
        if j<2:
            city_rail(*park(x,y),*park(x+s*3.812,y),.057,.521)
    plant(*park(s*9.398,-25.157),.066,4.26,1.123,well=True)
    plant(*park(s*16.68,-25.211),.066,5.285,1.104,well=True)
    plant(*park(s*22.161,-24.676),.066,6.052,1.376,well=True)
for x,y,direction,mat in [(-21.921,-30.761,0,'slate'),(-16.661,-31.026,0,'white'),
                          (-6.151,-30.735,0,'f5b11f'),(2.612,-28.588,pi,'bb4538'),
                          (6.572,-31.032,0,'f5b11f'),(12.761,-28.723,pi,'5d6d73'),
                          (20.143,-28.897,pi,'cream')]:
    saloon('Calea Victoriei • arrival',*park(x,y),.026-tyre_offset(1.503),1.503,spin+direction,mat,taxi=mat=='f5b11f')
# Soften the last bend into a perpendicular intersection. All lanes
# share these cross-sections, including the pavement and the box edging.
junction = -32.29
joining = -44.


def wave(v):
    return .278*v+1.5+1.923*sin(.17*(v+34.))+1.64*sin(.076*(v+34.))


def walk(v):
    if v<=joining:
        return wave(v)
    length = junction-joining
    t = min(1.,(v-joining)/length)
    slope = .278+1.923*.17*cos(.17*(joining+34.))+1.64*.076*cos(.076*(joining+34.))
    return wave(joining)+(entrance-wave(joining))*t*t*(3-2*t)+length*slope*t*(1-t)**2


def strand(off):
    return [(walk(v)+off,v) for i in range(262) for v in [-34.584-i*.414]]


for j in range(11):
    x = -28.61+j*5.141
    v = -35.474-between(0,.154)
    if abs(x-entrance)>13.75:
        plant(*park(x,v),.018,between(2.336,3.583),1.386)
        roads.block(x,-35.559,.008,4.691,.754,.103,turf)
        band(bollards,[(x-2.286,-35.196),(x+2.286,-35.196)],.211,.056,.209,hedge)
    u = x+1.692
    if min(abs(u-entrance-s*9.268) for s in (-1,1))>2.897 and min(abs(u-t) for t in crossings)>1:
        city_lamp(*park(u,-33.851),.058,1.936,power=2.439)
band(roads,strand(0),30.432,-.035,.051,turf,street=True)
band(roads,strand(0),2.64,.029,.014,stone,street=True)
for s in (-1,1):
    for dx in [1.266,6.262,14.511]:
        band(roads,strand(dx*s),.152,.011,.065,base,street=True)
    band(roads,strand(5.362*s),1.892,.022,.023,stone,street=True)
    band(roads,strand(6.543*s),.481,.039,.147,hedge,street=True)
    road = strand(9.268*s)
    band(roads,road,5.006,-.028,.073,asphalt,street=True)
    mouth = [(walk(v)+9.268*s,v) for i in range(8)
             for v in [junction-(junction+34.584)*i/7]]
    for (a,y),(x,d) in zip(mouth,mouth[1:]):
        # Rise from the cross street to the road on the garden side.
        rings(roads,[[(q+r,t,.026+.019*(t-junction)/(-34.584-junction)+k)
                      for q,t,r in [(x,d,-2.503),(x,d,2.503),(a,y,2.503),(a,y,-2.503)]]
                     for k in (-.096,0)],asphalt)
    band(roads,strand(12.335*s),2.041,.024,.026,stone,street=True)
    for k in range(6):
        # Swathes of petunias flank the walk, following the raised borders.
        q = -40.83-k*12.884
        for dx in [2.116,3.491]:
            path = [(walk(q-j*.479)+s*dx,q-j*.479) for j in range(19)]
            # Keep the clipped plant and its blossom on the same surface.
            # A separate solid hedge occludes the projected petunia texture.
            petunias = city_parts()
            band(petunias,path,.47,.018,.25,hedge)
            bed(petunias,path,[[0,1,2],[4,3],[5,2]][k%3],.228,.352,10)
            place(petunias,'Ground cover • avenue petunias')
    for k in range(17):
        d = -38.87-5.761*k
        ht = between(4.321,6.876) if k>2 else 2.768+k*.298
        plant(*park(walk(d)+s*5.883,d),.017,ht,1.17,well=True)
        plant(*park(walk(d)+s*12.113,d),.019,ht+between(.39,1.465),1.267)
        city_lamp(*park(walk(d+.997)+s*4.691,d+.997),.045,1.709,power=1.963)
        if dice.random()<.61:
            y = d-1.614
            x = walk(y)+s*(7.841 if k%3 else 10.398)
            heading = atan2(.72,walk(y+.36)-walk(y-.36))
            paint = pick(['8b6855','d69e15','4c5771','433c38','f7efe5','547f89'])
            saloon('District • avenue',*park(x,y),.045-tyre_offset(1.546),1.546,spin+heading+(pi if s<0 else 0),
                   paint,taxi=paint=='d69e15')
        for t in range(3):
            px = d+1.921*t
            band(roads,[(walk(v)+s*9.268,v) for v in (px+.33,px-.33)],
                 .067,.044,.007,'joinery')

strollers('Alee • evening walk',2727,
          [(*park(walk(y)+x,y),.043,n) for x,y,n in
           [(-.458,-44.152,2),(.236,-51.791,1),(.121,-58.251,3),(-.718,-72.78,2),
            (-.613,-77.121,1),(.176,-92.22,2),(.36,-102.663,1)]],
          ['9f4a32','599092','434569','f2c685','c8a578'],.547)
# The first row follows the tangent of the avenue. Check the rotated
# eaves and projecting cupolas against its whole curve at each setback.
avenue = Plots()
for j in range(111):
    v = -34.51-j
    avenue.reserve(*park(walk(v),v),30.454,1.063,spin,fixed=True)
for s in (-1,1):
    quarter = District('București • mansardes',2468+s,.064,spaced_dormers=True,roof_course=.12)
    for j in range(7):
        v = -45.149-12.553*j
        u = walk(v)+s*20.921
        bend = atan2(walk(v+.5)-walk(v-.5),1.)
        for k in range(4):
            x = u+s*k*9.182
            ht = between(3.879,6.614) if j else between(2.967,4.17)
            front = spin-s*pi*.5-bend/(1+.53*k)
            tone,tile = pick(walls),pick(roofs)
            rise,stacks = between(.89,1.671),dice.randint(1,3)
            if (avenue.fits(*park(x,v),10.174,6.408,front)
                    and plots.reserve(*park(x,v),10.174,6.408,front)):
                quarter.house(*park(x,v),-.16,9.915,6.221,ht,4,tone,tile,front,
                              style='hip',rise=rise,bays=9,dormers=(j+k)%3!=0,chimneys=stacks,
                              roof_detail=True,skylights=True,standing_seams=tile in ('copper','zinc'))
                if j%3==1 and k==0:
                    pavilion(u-2.213*s,v+3.517,4.87,1.551,0,quarter)
            if k<2:
                plant(*park(x-s*3.918,v-1.261),-.064,between(3.754,7.284),1.164)
    for j in range(3):
        x = entrance+s*(22.641+8.041*j)
        if plots.reserve(*park(x,-37.587),7.921,3.388,spin):
            quarter.house(*park(x,-37.587),-.094,7.713,3.162,3.447,3,
                          pick(walls),pick(roofs),spin,style='hip',rise=.781,bays=6,
                          dormers=False,roof_detail=True,skylights=True)

# Side galleries continue the garden blocks up to the cross street.
for side in [-1,1]:
    q = District('Bulevardul • corners',2154+side,.097,spaced_dormers=True,roof_course=.113)
    for j in range(5):
        x = side*(frontage[0]+j*8.46)
        y = -21.066
        plots.reserve(*park(x,y),7.77,5.99,spin)
        q.house(*park(x,y),-.209,7.588,5.873,between(4.46,6.547),4,pick(walls),
                pick(roofs),spin,style='hip',rise=1.192,bays=7,dormers=True,chimneys=3,
                roof_detail=True)
        if j==1 and side<0:
            pavilion(x-side*2.414,y-2.261,5.338,1.273,0,q)
place(roads,'Ground cover • Calea Victoriei')
place(bollards,'Boulevard • bollards')
strollers('Bucharest • promenade',891,
          [(*park(u,v),.058,n) for u,v,n in
           [(-11.543,-24.663,2),(-9.441,-26.697,1),(-7.612,-25.783,2),
            (-3.85,-25.559,3),(1.436,-26.775,2),(3.751,-24.54,1),
            (6.326,-25.636,2),(11.571,-24.942,2),(15.11,-26.617,1),
            (-13.129,-32.841,3),(-9.762,-34.151,2),(-5.963,-34.27,2),
            (-3.974,-33.414,1),(-2.377,-33.662,1),(4.716,-33.946,2)]],
          ['c95b47','e7d1b4','af84a2','6b7665','283644','357682','ba7a34'],.546)


group('16  •  Teii de pe bulevard')
trunks = Plots()
for x,d,z,h,spread,well in planting:
    size = max(.437,.105*h)
    if plots.fits(x,d,size,size,spin) and trunks.reserve(x,d,size,size,spin):
        city_tree(x,d,z,h,spread,well,blocks=plots)

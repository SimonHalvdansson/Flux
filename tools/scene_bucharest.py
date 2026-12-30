"""Bucharest • a late-summer concert in the gardens of the Romanian Athenaeum.

A circular drum is set into the square foyer. The front portico sees the
gardens on the courtyard's axis, oblique to the boulevard and to the camera.
On this evening the streets are closed to cars. An orchestra plays under a canopy on
the axis of the hall, the audience sits either side of the winding walk, and skaters and
café tables have the avenue to themselves. A fountain and flower beds stand nearest to us.

The view goes east to north-east. Behind the interwar blocks along Magheru lie the villas and
small churches of the old suburbs, a ring of blocks from the 1970s, and the flat Bărăgan plain.
Floreasca with its lake and towers stands on the left, under the far line of the Carpathians.
"""
from math import atan2, hypot, radians, sqrt, tau
from random import Random
from hillside import Batch, TreeSpan, aim_camera, foliage
from city_districts import District
from city_kit import city_bond, city_paving
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour, tyre_offset

angle = radians(13.)
distance = 1.36*focus
aim_camera(xyz(0,-distance*cos(angle),3.6+distance*sin(angle)),13.,480)
import backdrop as bd

lens = bd.Lens()
spin = .273
ca, sa = cos(spin),sin(spin)
dice = Random(1888)
pick, between = dice.choice, dice.uniform


def park(u, v):
    return u*ca-v*sa-1.19, v*ca+u*sa+.89


def place(b, label, x=0, y=0, z=0, rot=0):
    return b.draw(label,*park(x,y),z,spin+rot)


plots = Plots()


def shown(x, d, h, r=0.):
    """Whether something h metres tall can enter the frame, with room for the tabs and the tilt."""
    return abs(x)-r < lens.reach(d) and lens.see(x,d,h)[1] < 1.09


def skip(count):
    """Pass over the numbers of trees that stood here once. The houses keep their colours."""
    for _ in range(count):
        dice.random()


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
surface('Linden • lawn','9bbb60',.818,texture=('648a45',(3.21,3.28,2),.041))
surface('Linden • parterres','4f772b',.765,texture=('182a13',(7.45,8.46,4),.041))
paving, turf, hedge = 'Linden • granite','Linden • lawn','Linden • parterres'
# The old streets end behind the last blocks of the square. From there the city falls away.
grid_mesh('Road bed',29,34,lambda i,j:xyz(*park(-61.6+4.25*i,-120.2+3.93*j),-.034),paving)
for s in (-1,1):
    skip(18)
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


def tuft(b, x, y, rows, mat, n=5):
    """A small lathe without its hidden underside. Each has its own turn, so that no two petals share a plane."""
    vs = [(x+r*cos(k*tau/n+9*x),y+r*sin(k*tau/n+9*x),z) for z,r in rows for k in range(n)]
    b.add(vs,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(rows)-1) for k in range(n)]
          +[tuple(range(len(vs)-n,len(vs)))],mat)


def bed(b, points, palette, r=.135, height=.27, density=12):
    # A clump of low rounded leaves with only the topmost flowers visible.
    # Without a batch it only draws its random numbers, and the rest of the garden stays the same.
    for a,c in zip(points,points[1:]):
        for j in range(max(1,round(hypot(a[0]-c[0],a[1]-c[1])*density))):
            t = dice.random()
            u = a[0]+t*(c[0]-a[0])+between(-r,r)
            v = a[1]+t*(c[1]-a[1])+between(-r,r)
            ht = height*between(.57,1.17)
            rad = r*between(.42,.91)
            leaf = pick(['375125','567032','34863b','81a63f'])
            tone = 'Concert roses '+str(pick(palette))
            if b:
                tuft(b,u,v,[(.016,rad*.41),(ht*.715,rad),(ht,rad*.32)],leaf)
            for z in (ht,ht+.02):
                x,y = u+between(-rad,rad)*.47,v+between(-rad,rad)*.47
                if b:
                    tuft(b,x,y,[(z-.012,rad*.69),(z+.042,rad*.25)],tone)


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
    skip(5)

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
            if street==2:
                # Outside the frame. The other houses keep their colours and trees.
                pick(walls)
                for _ in range(57):
                    pick(glass)
                for _ in range(3):
                    between(3.39,5.18)
                continue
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
            skip(3)
    skip(4)


group('15  •  Evening promenade')
# No cars tonight: the cross street in front and the curving avenue belong to walkers and skaters.
surface('Carriageway','948b86',.657,texture=('6b6364',(3.666,3.246,5),.027))
granite = surface('Warm paving','dfccbb',.732,texture=('aa917a',(6.4,6.1,5),.015))
city_paving(granite,1.11,.444)
asphalt, stone = 'Carriageway','Warm paving'
roads, bollards = city_parts(),city_parts()
roads.block(0,-29.813,-.017,131,4.956,.086,asphalt)
entrance = -8.513
crossings = [entrance,4.55,17.503]
parking = 13.826
stage = entrance-4.7, entrance+4.7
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
        return all(abs(x-u)>w+margin for u,w in openings+mouths) and not (stage[0] < x < stage[1])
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
    if x != entrance:
        for j in range(12):
            roads.block(x,-31.951+j*.388,.028,1.564,.171,.009,'joinery')
    for s in (-1,1):
        rings(roads,[[(x+dx,-29.813+s*v,z+bias) for dx,v,z in
                       [(-.886,2.475,.026),(.886,2.475,.026),(.886,2.914,.059),(-.886,2.914,.059)]][::s]
                     for bias in (-.08,0)],stone)
for j in range(44):
    x = -33.+1.432*j
    if min(abs(x-a) for a in crossings[1:])>1.568 and not (stage[0] < x < stage[1]):
        roads.block(x,-29.809,.029,.761,.058,.009,'joinery')

for s in [-1,1]:
    # The two lanes beside the garden, with a lamp every four metres.
    x = s*parking
    roads.block(x,-11.682,-.012,2.124,31.306,.076,asphalt)
    plots.reserve(*park(x,-11.695),2.191,31.332,spin)
    for margin in (-1,1):
        roads.block(x+margin*1.092,-11.608,.026,.072,31.22,.077,base)
    for j in range(6):
        city_lamp(*park(s*12.586,.724-3.984*j),-.034,1.487,power=1.664)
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


def along(v):
    """Direction of the walk at v, towards the hall."""
    return atan2(1.,walk(v+.5)-walk(v-.5))


def strand(off, near=-112., far=-34.584):
    n = round((far-near)/.6)
    return [(walk(v)+off,v) for i in range(n+1) for v in [far-(far-near)*i/n]]


for j in range(11):
    x = -28.61+j*5.141
    if abs(x-entrance)>13.75:
        roads.block(x,-35.559,.008,4.691,.754,.103,turf)
        band(bollards,[(x-2.286,-35.196),(x+2.286,-35.196)],.211,.056,.209,hedge)
    u = x+1.692
    if min(abs(u-entrance-s*9.268) for s in (-1,1))>2.897 and min(abs(u-t) for t in crossings)>1 and not (stage[0] < u < stage[1]):
        city_lamp(*park(u,-33.851),.058,1.936,power=2.439)
band(roads,strand(0),13.35,-.035,.051,turf,street=True)
band(roads,strand(0),2.64,.029,.014,stone,street=True)
for s in (-1,1):
    for dx in [1.266,6.72]:
        band(roads,strand(dx*s),.152,.011,.065,base,street=True)
    road = strand(9.268*s)
    band(roads,road,5.006,-.028,.073,asphalt,street=True)
    mouth = [(walk(v)+9.268*s,v) for i in range(8)
             for v in [junction-(junction+34.584)*i/7]]
    for (a,y),(x,d) in zip(mouth,mouth[1:]):
        # Rise from the cross street to the road on the garden side.
        rings(roads,[[(q+r,t,.026+.019*(t-junction)/(-34.584-junction)+k)
                      for q,t,r in [(x,d,-2.503),(x,d,2.503),(a,y,2.503),(a,y,-2.503)]]
                     for k in (-.096,0)],asphalt)
    band(roads,strand(14.8*s),6.,.024,.026,stone,street=True)
    for j in range(24):
        v = -36.6-3.1*j
        band(roads,[(walk(y)+s*9.268,y) for y in (v+.33,v-.33)],.067,.044,.007,'joinery')
# The first row follows the tangent of the avenue. Check the rotated
# eaves and projecting cupolas against its whole curve at each setback.
avenue = Plots()
for j in range(111):
    v = -34.51-j
    avenue.reserve(*park(walk(v),v),30.454,1.063,spin,fixed=True)
fountain = walk(-66.4),-66.4
roads.vertical(*fountain,-.02,.046,4.25,stone,n=64)
band(roads,[(fountain[0]+4.3*cos(k*tau/72),fountain[1]+4.3*sin(k*tau/72)) for k in range(73)],.15,.015,.067,base)
dice.seed(1888)
fronts = []
near_rows = {-1:[('e6cdb5','zinc'),('eab682','tile'),('white','copper'),('rose','Clay')],
             1:[('cream','copper'),('rose','slate'),('dfc49c','Terracotta'),('white','zinc')]}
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
            if k == 0 and j < 4:
                tone,tile = near_rows[s][j]
            if (avenue.fits(*park(x,v),10.174,6.408,front)
                    and plots.reserve(*park(x,v),10.174,6.408,front) and shown(*park(x,v),ht+rise,5.5)):
                quarter.house(*park(x,v),-.16,9.915,6.221,ht,4,tone,tile,front,
                              style='hip',rise=rise,bays=9,dormers=(j+k)%3!=0,chimneys=stacks,
                              roof_detail=True,skylights=True,standing_seams=tile in ('copper','zinc'))
                if k==0:
                    fronts.append((x,v,front-spin,ht,s,j))
                if j%3==1 and k==0:
                    pavilion(u-2.213*s,v+3.517,4.87,1.551,0,quarter)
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
        ht,tone,tile = between(4.46,6.547),pick(walls),pick(roofs)
        if j < 2:
            tone,tile = [('rose','tile'),('cream' if side < 0 else 'dfc49c','copper' if side < 0 else 'zinc')][j]
        if shown(*park(x,y),ht+1.2,4.6):
            q.house(*park(x,y),-.209,7.588,5.873,ht,4,tone,tile,spin,style='hip',rise=1.192,bays=7,
                    dormers=True,chimneys=3,roof_detail=True)
        if j==1 and side<0:
            pavilion(x-side*2.414,y-2.261,5.338,1.273,0,q)
for s in (-1,1):
    for k in range(6):
        v = -41.6-8.9*k
        city_lamp(*park(walk(v)+s*11.95,v),.045,2.,power=2.5 if k < 5 else 0)
place(roads,'Ground cover • Calea Victoriei')
place(bollards,'Boulevard • bollards')


group('16  •  Viața pe bulevard')
# People and furniture of the evening. An adult stands .53 m tall, like the visitors at the hall.
crowd = Random(1955)
SKIN = ['a36643','c1845a','ebad87','875644','dca07a']
HAIR = ['49342a','322a23','c9a279','6b4a30','8f8a84']
TOPS = ['f4efe2','e9e4da','d3dfe6','8fb0c6','456981','b3383a','e58a9a','efbb68','f0d9a8','7d5a8c','3e7d68','d2603f','6fa3a8','9c1323']
TROUSERS = ['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
RUGS = [('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('6a8f4f','f4ecd2'),('b65a7a','f6e2d8')]
# Legs, trunk and arms in units of the body's height, looking along x.
POSES = {
    'stand':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'walk':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'point':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.2,.14,.72)]),
    'conduct':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.19,.21,.98)]),
    'sit':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'chair':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'play':([(0,.06,.27),(.25,.09,.27),(.26,.1,0)],(0,.25,.01,.62),[(.01,.13,.6),(.2,.12,.5)]),
    'lie':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'skate':([(0,.05,.46),(.1,.06,.26),(.17,.09,.05)],(0,.44,.1,.76),[(.08,.13,.74),(.19,.2,.56)]),
    'ride':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


class Corner(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self, into, x=0., y=0., z=0., a=0., k=1.):
        super().__init__()
        self.into, self.o, self.k = into, (x,y,z), k
        self.c, self.s = cos(a)*k, sin(a)*k
        self.size = k*getattr(into,'size',1.)

    def at(self, u, v, w=0.):
        x,y,z = self.o
        p = x+self.c*u-self.s*v, y+self.s*u+self.c*v, z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Corner) else p

    def add(self, vs, fs, m):
        x,y,z = self.o
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def near(f, u, v, w=0., a=0.):
    """A frame for furniture, which is drawn for people .375 m tall."""
    return Corner(f,u,v,w,a,1.4)


def spot(f, u, v, w=0.):
    """The place in the scene of a point in a frame of the garden."""
    x,y,z = f.at(u,v,w) if isinstance(f,Corner) else (u,v,w)
    return xyz(*park(x,y),z)


def person(f, u, v, w=0., a=0., pose='stand', h=.53, top=None, legs=None, limbs=True):
    g = Corner(f,u,v,w,a,h*crowd.uniform(.93,1.07)/getattr(f,'size',1.))
    leg,(x0,z0,x1,z1),(p,q) = POSES[pose]
    top,legs,skin = top or crowd.choice(TOPS), legs or crowd.choice(TROUSERS), crowd.choice(SKIN)
    for s in (-1,1) if limbs else ():
        k = s if pose in ('walk','skate') else 1
        for i,j in zip(leg,leg[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,legs,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if pose in ('walk','skate') else 1),q[1]*s,q[2]),.03,skin,n=3)
    t, e = Vector((x1-x0,0,z1-z0)).normalized(), Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,top,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,skin,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,crowd.choice(HAIR),.05,n=5)


def child(f, u, v, w=0., a=0., pose='stand'):
    person(f,u,v,w,a,pose,crowd.uniform(.3,.38))


def group_of(f, u, v, w, a, count, spread=.24):
    """A few people walking side by side, a child among them now and then."""
    for i in range(count):
        t = (i-(count-1)/2)*spread
        (child if i == 2 else person)(f,u-t*sin(a)+crowd.uniform(-.06,.06),v+t*cos(a)+crowd.uniform(-.06,.06),w,
                                      a+crowd.uniform(-.2,.2),'walk')


def chat(f, u, v, w, count, r=.24):
    """People standing in a ring."""
    a = crowd.uniform(0,tau)
    for i in range(count):
        t = a+i*tau/count+crowd.uniform(-.3,.3)
        person(f,u+r*cos(t),v+r*sin(t),w,t+pi,crowd.choice(('stand','stand','point')))


def blanket(f, u, v, w=0., a=0., count=3, kids=0):
    """People on a rug in the grass."""
    g = near(f,u,v,w,a)
    m,s = crowd.choice(RUGS)
    g.block(0,0,.007,.62,.5,.014,m)
    for k in (-1,0,1):
        g.block(.19*k,0,.0165,.05,.48,.005,s)
    for k,(i,j) in enumerate([(-.19,.02),(.17,.08),(0,-.2),(-.36,-.24),(.4,-.14)][:count]):
        person(g,i,j,.02,pi/2-a+crowd.uniform(-1.2,1.2),'lie' if k == 1 and crowd.random() < .45 else 'sit')
    for k in range(kids):
        child(g,.5+.2*k,.12-.3*k,0,crowd.uniform(0,tau),crowd.choice(['sit','stand']))
    g.block(.02,.13,.05,.1,.07,.07,'a9743f')


def dog(f, u, v, w=0., a=0., m='8a5a34', k=.25):
    g = Corner(f,u,v,w,a,k)
    g.tube((-.4,0,.5),(.35,0,.56),.16,m,.18,n=6)
    for x in (-.32,.27):
        for y in (-.09,.09):
            g.tube((x,y,.48),(x+.02,y,0),.055,m,.04,n=3)
    g.tube((.34,0,.68),(.72,0,.76),.14,m,.07,n=5)
    g.tube((-.42,0,.6),(-.72,0,.86),.045,m,.02,n=3)


def parasol(f, u, v, w, r, h, m, s=None):
    f.vertical(u,v,w,w+h,.013,'e9e2d2',n=5)
    ring = [(u+r*cos(k*tau/8),v+r*sin(k*tau/8)) for k in range(9)]
    for k in range(8):
        p,q,c = ring[k],ring[k+1],m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.045),(*q,w+h-.3*r-.045),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def table(f, u, v, w, count=3, cloth='fbf3e2', a=0.):
    """A small round table with four chairs and a candle."""
    f.vertical(u,v,w,w+.15,.016,'iron',n=5)
    f.vertical(u,v,w+.145,w+.158,.13,cloth,n=9)
    f.vertical(u+.03,v-.03,w+.158,w+.2,.016,'Lampion',.02,n=5)
    for k in range(4):
        t = a+k*pi/2
        g = Corner(f,u+.235*cos(t),v+.235*sin(t),w,t+pi)
        g.block(-.01,0,.082,.1,.11,.012,'7c5233')
        g.block(-.062,0,.15,.012,.11,.07,'7c5233')
        for j in (-.05,.05):
            g.block(-.01,j,.038,.09,.008,.076,'iron')
        if k < count:
            person(g,-.02,0,0,0,'chair')


def bench(f, u, v, w, a, count=2, l=.66):
    """A park bench looking along x."""
    g = near(f,u,v,w,a)
    g.block(0,0,.084,.13,l,.018,'8a5a35')
    g.block(-.075,0,.165,.018,l,.075,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.038,.12,.024,.074,'iron')
    for k in range(count):
        person(g,-.01,(k-(count-1)/2)*.21+.03,0,crowd.uniform(-.3,.3),'chair')


def bicycle(f, u, v, w, a, m, rider=True):
    g = Corner(f,u,v,w,a,.5)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rider:
        person(f,u,v,w,a,'ride')


surface('Lampion','ffe2ae',.3,glow=3.6)


def bulbs(f, p, q, count, sag, r=.036):
    """A string of bulbs that glow at night."""
    last = p
    for k in range(1,count+1):
        t = k/count
        now = tuple(i+(j-i)*t for i,j in zip(p,q))
        now = (*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.007,'iron',n=3)
        if k < count:
            lathe(f,now[0],now[1],[(now[2]-1.9*r,.4*r),(now[2]-r,r),(now[2]-.2*r,.4*r)],'Lampion',5)
        last = now


# Limes, silver limes and magnolias: a spray of small leaves at the end of every branch,
# the light ones on top. The last tints are blossoms.
TINTS = ['5f9240','86b44e','abcc62','cfe482','7fa565','a1c278','c0d892','e2edbe','4f8242','6ea553','92c068','b8d67e',
         'fbf4e6','f2c9d2','d8323c','f08a3a','f6cf52','8a63c0','e8779e']
LIME,SILVER,MAGNOLIA = (0,1,2,3),(4,5,6,7),(8,9,10,11)


def leaf_tone(tone):
    """Leaves of the near trees let more of the low sun through."""
    m = foliage('Tei • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type == 'MIX_SHADER':
            node.inputs[0].default_value = .47
    return m


crowns = Batch([leaf_tone(h) for h in TINTS])
twigs,wood = city_parts(),Random(5038)


def spray(p, w, h, tint, n, size=.27):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.9,1.)
        out,side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*w*sqrt(1-.8*u*u)*wood.uniform(.72,1.08)+up*h*u
        way = (out*.8+side*wood.uniform(-.7,.7)+up*wood.uniform(-.55,.45)).normalized()*size*wood.uniform(.75,1.2)
        shade = tint[1:] if u > .02 else tint[:2]
        root,t = end-way, way.cross(up).normalized()*size*wood.uniform(.2,.28)
        mid = root.lerp(end,.5)+up*.07*size
        crowns.face([root,mid-t,end,mid+t],wood.choice(shade))
        for s in (-1,1):
            q = p.lerp(end,wood.uniform(.45,1.1))
            e = q+(out*.3+side*.5*s+up*wood.uniform(-.3,.3)).normalized()*size*.72
            t = (e-q).cross(up).normalized()*size*.17
            m = q.lerp(e,.55)+up*.05*size
            crowns.face([q,m-t,e,m+t],wood.choice(shade))


def inner(x, d, z, h, wide, low, high, count, tint, size):
    """Broad leaves in the shade of the crown close the gaps between the sprays."""
    for j in range(count):
        a,t = 2.4*j, (j+.5)/count
        w = wide*h*sin(pi*(.16+.74*t))*wood.uniform(.2,1.)
        p = xyz(x+w*cos(a),d+w*sin(a),z+h*(low+(high-low)*t))
        out,side = xyz(cos(a),sin(a),0)*size, xyz(-sin(a),cos(a),wood.uniform(-.5,.5))*.72*size
        crowns.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],wood.choice(tint[:2]))


def lime(u, v, h, tint=LIME, wide=1., ends=82, n=14, z=.02, low=.34):
    """A broad crown of separate clouds on a forked trunk."""
    x,d = park(u,v)
    row = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.45*h),.024*h,'Bark',.015*h,7)
    for j in range(ends):
        t,a = (j+.5)/ends, 2.4*j+wood.uniform(-.2,.2)
        w = wide*h*.32*sin(pi*(.24+.7*t))*(1. if j%3 else .5)*wood.uniform(.9,1.1)
        c = x+w*cos(a),d+w*sin(a),z+h*(low+.04+(.88-low)*t)
        if j%3 == 1:
            twigs.tube((x,d,z+(low+.05)*h),c,.011*h,'Bark',.003*h,4)
        spray(xyz(*c),.12*h*wide**.5,.095*h,tint,n,.045*h+.09)
    inner(x,d,z,h,.25*wide,low+.06,.86,110,tint,.052*h)
    row.finish()


def magnolia(u, v, h, z=.02):
    """Several low stems, glossy leaves and large white flowers."""
    x,d = park(u,v)
    row = TreeSpan(x,d,z,crowns,twigs)
    for k in range(4):
        a = k*pi/2+wood.uniform(-.4,.4)
        twigs.tube((x+.02*h*cos(a),d+.02*h*sin(a),z-.05),(x+.15*h*cos(a),d+.15*h*sin(a),z+.52*h),.02*h,'Bark',.011*h,5)
    for j in range(68):
        t,a = (j+.5)/68, 2.4*j+wood.uniform(-.25,.25)
        w = h*.35*sin(pi*(.24+.68*t))*(1. if j%3 else .5)*wood.uniform(.88,1.1)
        c = xyz(x+w*cos(a),d+w*sin(a),z+h*(.22+.72*t))
        spray(c,.12*h,.1*h,MAGNOLIA,11,.05*h+.08)
        if j%3:                                          # a cup of petals sits among the leaves
            p,q = c+xyz(cos(a),sin(a),0)*.085*h+up*wood.uniform(0,.07)*h, wood.uniform(.05,.072)
            for i in range(3):
                e = xyz(cos(i*pi/3+a),sin(i*pi/3+a),0)*q
                crowns.face([p-up*.5*q,p+e+up*.35*q,p+up*.8*q,p-e+up*.35*q],12 if j%8 else 13)
    inner(x,d,z,h,.27,.26,.88,80,MAGNOLIA,.058*h)
    row.finish()


def bush(u, v, r, bloom=None, z=.02, tint=MAGNOLIA):
    """A round shrub, in flower if bloom names a tint."""
    x,d = park(u,v)
    row = TreeSpan(x,d,z,crowns)
    for j in range(9):
        a,w = 2.4*j, r*.66*sqrt((j+.3)/9)
        spray(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,9,.1+.14*r)
    if bloom:
        for j in range(round(70*r)):
            a,e = 2.4*j, wood.uniform(.1,1.35)
            p = xyz(x+r*1.02*cos(a)*cos(e),d+r*1.02*sin(a)*cos(e),z+r*(.3+.86*sin(e)))
            s,t = xyz(.055,0,0),xyz(0,.022,.05)
            crowns.face([p-s,p-t,p+s,p+t],bloom)
    row.finish()


def blossom(p, h, bloom):
    """A garden flower: three blades and two heads turned to the walk."""
    for k in range(3):
        a = wood.uniform(0,pi)
        s = xyz(cos(a),sin(a),0)
        tip = p+up*h*wood.uniform(.7,1.)+s*h*wood.uniform(-.4,.4)
        crowns.face([p-s*.02,p.lerp(tip,.55)+s*.036,tip,p.lerp(tip,.55)-s*.036],wood.choice((1,2,5,10)))
    for k in range(2):
        q = p+up*h*wood.uniform(.8,1.12)+xyz(wood.uniform(-.07,.07),wood.uniform(-.06,.06),0)
        s,t = xyz(wood.uniform(.042,.062),0,0), xyz(0,.026,wood.uniform(.042,.06))
        crowns.face([q-s,q-t,q+s,q+t],bloom)


group('17  •  Concertul din grădină')
foliage('Scena • pânză','fff4de')
foliage('Scena • pânză aurie','f4dcab')
deck, black, white = 'c79c6a','23252c','f7f3ea'
f = city_parts()
g = Corner(f,entrance,-31.05)                            # x to the right, y towards the hall
g.block(0,0,.17,8.8,4.5,.4,'8a5f3c')
g.block(0,0,.376,8.7,4.4,.02,deck)
g.block(0,-2.27,.18,8.84,.05,.35,'f4ead6')
for s in (-1,1):
    for k in range(3):
        g.block(s*(4.52+.17*k),-1.4,.16-.055*k,.18,1.1-.05*k,.32-.11*k,'a9763f')


def level(r):
    return .386 if r < 1.4 else .5 if r < 2. else .614


def ray(r, t):
    """A point of the platform seen from the conductor at angle t."""
    return r*cos(t),-1.+r*sin(t)


for r in (1.4,2.):                                    # tiers in half rings round the conductor
    z,vs = level(r),[]
    for k in range(25):
        t = k*pi/24
        far = min(4.2/max(1e-6,abs(cos(t))),3.1/max(1e-6,sin(t)))
        vs += [(*ray(r,t),z-.12),(*ray(r,t),z),(*ray(far,t),z)]
    g.add(vs,[(3*k,3*k+3,3*k+4,3*k+1) for k in range(24)],'a9763f')
    g.add(vs,[(3*k+1,3*k+4,3*k+5,3*k+2) for k in range(24)],deck)
for i in range(9):                                       # a folding screen throws the sound forward
    h = Corner(g,(i-4)*.94,2.14,.38,.16*(-1)**i)
    h.block(0,0,.66,.93,.05,1.32,'ecd3a4' if i%2 else 'f3e3c2')


def player(r, t, part):
    x,y = ray(r,t)
    p = Corner(g,x,y,level(r),t+pi)                      # everybody looks at the conductor
    standing = part in ('bass','drum')
    if not standing:
        p.block(-.03,0,.125,.15,.16,.018,black)
        p.block(-.1,0,.22,.016,.15,.12,black)
    dress = crowd.choice((black,black,'3d4250','7c1f2c','1f4a55'))
    person(p,0,0,0,crowd.uniform(-.1,.1),'stand' if standing else 'play',.55,dress,black)
    if part != 'drum':
        p.tube((.33,0,0),(.33,0,.3),.007,'iron',n=3)
        p.face([(.3,-.09,.27),(.3,.09,.27),(.37,.09,.38),(.37,-.09,.38)],'fffaf0')
    if part == 'violin':
        p.tube((.04,.05,.35),(.2,.12,.33),.036,'8a4522',.014,n=5)
        p.tube((.13,-.1,.36),(.16,.16,.39),.006,'d9b98a',n=3)
    elif part == 'cello':
        p.tube((.2,.02,.05),(.13,.02,.24),.075,'93502a',.055,n=7)
        p.tube((.13,.02,.24),(.06,.04,.44),.014,'3a2418',n=4)
    elif part == 'bass':
        p.tube((.17,.06,.04),(.12,.06,.36),.115,'7a4222',.075,n=8)
        p.tube((.12,.06,.36),(.08,.06,.66),.017,'3a2418',n=4)
    elif part == 'wind':
        p.tube((.07,0,.36),(.22,0,.22),.012,'2c2522',.018,n=4)
    elif part == 'brass':
        p.tube((.05,0,.36),(.17,0,.35),.012,gold,n=4)
        p.tube((.16,0,.35),(.25,0,.35),.014,gold,.06,n=8)
    elif part == 'drum':
        for s in (-1,1):
            lathe(p,.22,.2*s,[(.02,.05),(.1,.12),(.27,.15)],'b9743c',10)
            p.vertical(.22,.2*s,.27,.285,.145,'f6eedd',n=10)


for r,count,lo,hi in ((1.06,7,.2,2.94),(1.68,11,.06,3.08),(2.26,15,.08,3.06),(2.86,17,.14,2.94)):
    for k in range(count):
        t = lo+(hi-lo)*(k+.5)/count
        side = 'violin' if t > (1.75 if r < 2.1 else 2.3) else 'cello' if t < 1.05 else None
        player(r,t,side if side and r < 2.5 else ('bass' if t < .75 else 'brass' if t > 1.9 or r > 2.5 else 'wind') if r > 2. else 'violin')
for t in (2.62,2.86):
    player(3.5,t,'drum')
harp = Corner(g,-3.1,-1.02,.386,.4)
harp.tube((0,0,.02),(.03,0,.62),.018,gold,n=6)
harp.tube((.03,0,.62),(.24,0,.5),.022,gold,n=6)
harp.tube((.24,0,.5),(.03,0,.04),.03,'a8752c',.045,n=6)
person(harp,.36,0,0,pi,'play',.51,'7c1f2c',black)
g.block(0,-1.,.42,.42,.36,.07,'7c5233')
person(g,0,-1.02,.455,pi/2,'conduct',.55,black,black)
g.tube((.105,-.9,.97),(.16,-.76,1.05),.005,white,n=3)
# The grand piano in front of him, its lid open towards the audience.
q = Corner(g,-.62,-1.72,.386,0.,1.18)
case = [(0,-.23),(.32,-.23),(.52,-.15),(.67,-.03),(.8,.05),(.82,.15),(.76,.23),(0,.23)]
rings(q,[[(x,y,z) for x,y in case] for z in (.17,.275)],'15161b')
q.face([(.05+.92*x,.93*y,.279) for x,y in case],'c99a45')
q.block(-.045,0,.2,.1,.42,.022,'f8f4ea')
rings(q,[[(x,.23-(.23-y)*.76+.02*k,.285+(.23-y)*.65+.012*k) for x,y in case] for k in (0,1)],'1b1d24')
q.tube((.42,-.1,.28),(.42,-.02,.44),.006,gold,n=3)
for x,y in ((.06,-.17),(.06,.17),(.68,.1)):
    q.tube((x,y,0),(x,y,.17),.018,'15161b',n=5)
q.block(-.26,0,.12,.1,.26,.03,'15161b')
person(q,-.24,0,0,0,'play',.52,black,black)
# A light canopy on four masts. It rises and swells towards the audience.
span = 4.78


def roof(i, j):
    s,t = i/8-1,j/5
    return span*s,-2.85+5.35*t,2.22-.34*t+(.66-.36*t)*max(0.,1-s*s)**.8


for i in range(16):
    m = 'Scena • pânză aurie' if i%4 in (1,2) else 'Scena • pânză'
    for j in range(5):
        g.face([roof(i,j),roof(i+1,j),roof(i+1,j+1),roof(i,j+1)],m)
    (x,y,z),(u,v,w) = roof(i,0),roof(i+1,0)
    hem = [(x+(u-x)*t,y-.012,z+(w-z)*t-.1-.1*sin(pi*t)) for t in (0,.25,.5,.75,1.)]
    g.face([*hem,(u,v-.012,w+.01),(x,y-.012,z+.01)],'a8323a')
    lathe(g,x,y-.05,[(z+.02,.012),(z+.055,.036),(z+.085,.012)],'Lampion',5)
for s in (-1,1):
    for y,top in ((-2.72,2.5),(2.4,2.1)):
        g.tube((s*4.7,y,0),(s*4.7,y,top),.032,white,.024,7)
        lathe(g,s*4.7,y,[(top,.02),(top+.05,.05),(top+.1,.012)],gold,8)
        g.tube((s*4.7,y,top-.06),(s*5.45,y+(.5 if y > 0 else -.35),.03),.007,'d8d2c4',n=3)
    lamp('Scena • lumini',spot(g,s*2.6,-2.6,2.3),64,.5,'ffd7a0',spot(g,s*1.8,.9,.6))
lamp('Scena • lumini',spot(g,0,-2.6,2.65),64,.5,'ffd7a0',spot(g,0,.8,.6))
place(f,'Scena • orchestra sub pânză')
for i in range(8):                                       # roses along the foot of the stage
    row = TreeSpan(*park(entrance-3.7+1.06*i,-33.66),.05,crowns)
    for _ in range(34):
        blossom(xyz(*park(entrance-3.7+1.06*i+wood.uniform(-.56,.56),-33.66+wood.uniform(-.17,.17)),.05),
                wood.uniform(.2,.36),wood.choice((14,14,18,12)))
    row.finish()

# White chairs in arcs round the stage, on both lawns beside the winding walk.
f = city_parts()
for i in range(25):
    r = 6.2+.74*i
    for j in range(-45,46):
        t = (j+.5*(i%2))*.37/r
        u,v = entrance+r*sin(t)+crowd.uniform(-.03,.03),-30.3-r*cos(t)+crowd.uniform(-.05,.05)
        if abs(t) > .92 or not 1.6 < abs(u-walk(v)) < 5.9:
            continue
        g = Corner(f,u,v,.016,pi/2+t+crowd.uniform(-.06,.06))
        g.block(0,0,.128,.18,.165,.016,white)
        for z,h in ((.18,.018),(.225,.024)):             # an open back, so that the summer dresses show
            g.block(-.088,0,z,.01,.17,h,white)
        for s in (-1,1):
            g.block(-.01,.084*s,.118,.17,.012,.236,white)
        if crowd.random() < .96:
            person(g,.015,0,.005,crowd.uniform(-.3,.3),'chair',crowd.uniform(.54,.6),limbs=False)
place(f,'Concert • publicul')
f = city_parts()
for s in (-1,1):                                         # strings of bulbs lead along the hedges to the stage
    posts = [(entrance+s*4.7,-33.77,2.42)]
    for v in (-37.4,-42.6,-47.8,-53.,-58.2):
        u = walk(v)+s*6.02
        f.vertical(u,v,-.03,2.16,.022,white,n=6)
        lathe(f,u,v,[(2.15,.02),(2.2,.045),(2.25,.012)],gold,7)
        posts.append((u,v,2.12))
    for a,b in zip(posts,posts[1:]):
        bulbs(f,a,b,13,.3)
for v in (-47.8,-58.2):
    bulbs(f,(walk(v)-6.02,v,2.12),(walk(v)+6.02,v,2.12),27,.42)
place(f,'Concert • ghirlande de lumini')


group('18  •  Fântâna și parterul')
fu,fv = fountain
still = material('Fjord').copy()
still.name = 'Fântâna • apă'
f = city_parts()
lathe(f,fu,fv,[(.0,2.02),(.09,2.02),(.1,1.88),(.3,1.84),(.34,1.95),(.41,1.95),(.41,1.68),(.2,1.66)],trim,44,caps=False)
f.vertical(fu,fv,.2,.325,1.67,still,n=44)
lathe(f,fu,fv,[(.2,.42),(.42,.4),(.46,.26),(.62,.17),(.92,.15),(1.,.24),(1.05,.62),(1.12,.9),(1.17,.92),(1.17,.84),(1.1,.6)],trim,28)
f.vertical(fu,fv,1.08,1.145,.8,still,n=28)
lathe(f,fu,fv,[(1.1,.2),(1.2,.12),(1.5,.09),(1.58,.2),(1.65,.44),(1.69,.45),(1.69,.38),(1.62,.2)],trim,20)
f.vertical(fu,fv,1.6,1.665,.37,still,n=20)
lathe(f,fu,fv,[(1.64,.1),(1.76,.07),(1.84,.12),(1.94,.08),(2.04,.02)],trim,12)
place(f,'Fântâna • bazin')
f = city_parts()
surface('Fântâna • șuvițe','dbe7ea',.2)
for r,z,low,out,n in ((.44,1.68,1.14,.62,12),(.92,1.16,.33,1.18,18)):
    for k in range(n):                                   # thin, even threads of water
        a = k*tau/n
        last = (fu+r*cos(a),fv+r*sin(a),z)
        for t in (.35,.7,1.):
            q = r+(out-r)*t**.6
            now = (fu+q*cos(a),fv+q*sin(a),z+(low-z)*t*t)
            f.tube(last,now,.013,'Fântâna • șuvițe',n=3)
            last = now
place(f,'Fântâna • apă')
for s in (-1,1):
    lamp('Fântâna • lumină',xyz(*park(fu+1.5*s,fv-1.5),.5),13,.3,'ffd9a4',xyz(*park(fu,fv),1.2))
    for v in (-3.3,3.3):
        city_lamp(*park(fu+3.5*s,fv+v),.04,1.5,power=2.6)


def urn(b, u, v, k=1., bloom=14, z=.04):
    """A stone vase on a plinth, planted for the summer."""
    b.block(u,v,z+.03*k,.42*k,.42*k,.06*k,base)
    b.block(u,v,z+.2*k,.33*k,.33*k,.3*k,trim)
    b.block(u,v,z+.37*k,.4*k,.4*k,.05*k,trim)
    lathe(b,u,v,[(z+i*k,r*k) for i,r in ((.39,.11),(.43,.06),(.5,.06),(.56,.15),(.68,.2),(.74,.24),(.77,.24))],trim,12)
    x,d = park(u,v)
    row = TreeSpan(x,d,z,crowns)
    spray(xyz(x,d,z+.86*k),.24*k,.13*k,LIME,11,.12*k)
    for j in range(20):
        a,w = 2.4*j,.27*k*sqrt((j+.5)/20)
        p = xyz(x+w*cos(a),d+w*sin(a),z+(1.02-.5*(w/k)**1.2)*k)
        s,t = xyz(.055,0,0),xyz(0,.022,.05)
        crowns.face([p-s,p-t,p+s,p+t],bloom)
    row.finish()


f = city_parts()
for k in range(8):
    a = (k+.5)*tau/8
    if k%2:
        urn(f,fu+3.55*cos(a),fv+3.55*sin(a),1.1,(14,18)[k%4 == 1])
    else:
        bench(f,fu+3.45*cos(a),fv+3.45*sin(a),.046,a+pi,crowd.choice((1,2,2)),.72)
for v,bloom in ((-55.7,14),(-61.3,18),(-72.,12),(-79.6,16),(-86.4,18)):
    for s in (-1,1):
        urn(f,walk(v)+s*1.72,v,1.05,bloom,.02)
for lo,hi in ((-54.6,-36.4),(-62.,-57.4),(-92.,-71.6)):  # low box hedges, open where people cross
    for s in (-1,1):
        band(f,strand(s*6.36,lo,hi),.3,.0,.26,hedge)
        for v in (lo,hi):
            lathe(f,walk(v)+s*6.36,v,[(0,.12),(.1,.21),(.26,.25),(.4,.19),(.48,.07)],hedge,10)
place(f,'Parter • urne, bănci și buxus')
for k in range(28):                                      # roses in four arcs round the fountain
    a = pi/4*(2*(k//7)+1)+(k%7-3)*.115-pi/2+.2*(-1)**(k//7)
    row = TreeSpan(*park(fu+4.95*cos(a),fv+4.95*sin(a)),.02,crowns)
    for _ in range(30):
        r,t = 4.95+wood.uniform(-.36,.36),a+wood.uniform(-.066,.066)
        blossom(xyz(*park(fu+r*cos(t),fv+r*sin(t)),.02),wood.uniform(.2,.34),(14,18,13,12)[int((r-4.55)/.21)%4])
    row.finish()
# Borders in flower line the walk between the seats, the fountain and the lower edge of the picture.
for lo,hi,blooms in ((-61.2,-56.2,(18,12,14)),(-92.,-71.6,(14,15,16,17,18,12))):
    n = round((hi-lo)/1.2)
    for s in (-1,1):
        for i in range(n):
            v = hi-(i+.5)*(hi-lo)/n
            row = TreeSpan(*park(walk(v)+1.95*s,v),.02,crowns)
            for j in range(34):
                y = v+wood.uniform(-.62,.62)
                bloom = blooms[(i//2+(s > 0)*2)%len(blooms)] if wood.random() < .82 else 12
                blossom(xyz(*park(walk(y)+s*wood.uniform(1.48,2.5),y),.02),wood.uniform(.2,.36),bloom)
            row.finish()


group('19  •  Terasele')
CLOTHS = [('b3383a','f8ecd6'),('fbf3e0','ecd9ae'),('2f6b52','f6efdc'),('e2a53a','fff3d8'),('f8efe0','c9564a'),('41658a','f4ead8')]


def tub(b, u, v, z=.045, r=.44, bloom=18):
    """An oleander in a white wooden tub."""
    b.block(u,v,z+.14,.3,.3,.28,'efe8d8')
    b.block(u,v,z+.285,.33,.33,.03,'d8cdb6')
    bush(u,v,r,bloom,z+.3)


def awning(g, x0, x1, y, z, out, drop, m, s):
    """Striped cloth over a shop front that lies in the plane y."""
    n = max(2,round((x1-x0)/.3))
    for i in range(n):
        a,b,c = x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n,m if i%2 else s
        g.face([(a,y-out,z-drop),(b,y-out,z-drop),(b,y,z),(a,y,z)],c)
        g.face([(a,y-out,z-drop-.09),(b,y-out,z-drop-.09),(b,y-out,z-drop),(a,y-out,z-drop)],c)


def cafe(f, places, cloth, full=.8):
    """Tables under parasols at (u, v), most of the chairs taken."""
    for u,v in places:
        g = near(f,u+crowd.uniform(-.12,.12),v+crowd.uniform(-.12,.12),.05,crowd.uniform(0,1.5))
        table(g,0,0,0,sum(crowd.random() < full for _ in range(4)))
        parasol(g,.02,.02,0,.58,.8,*cloth)


def waiter(f, u, v, a):
    g = Corner(f,u,v,.05,a)
    person(g,0,0,0,0,'point',.54,white,black)
    g.vertical(.11,.07,.395,.405,.055,'b9bfc4',n=8)


f = city_parts()
for x,v,rot,h,s,j in fronts:
    if j > 3:
        continue
    g = Corner(f,x,v,0.,rot)                             # the house stands along x, its front looks to -y
    cloth = CLOTHS[(2*j+(s > 0))%6]
    for a,b in ((-4.5,-1.75),(-1.35,1.35),(1.75,4.5)):
        awning(g,a,b,-3.17,.27*h-.05,.72,.2,*cloth)
    for k in range(9):                                   # geraniums under the windows of the first floor
        x,z,y = (k-4)*9.915/9,.285*h-.16,-3.19
        g.block(x,y,z,.52,.1,.08,'8a5f45')
        row = TreeSpan(*park(*g.at(x,y)[:2]),0.,crowns)
        for i in range(9):
            q = spot(g,x-.23+.0575*i,y-.03,z+.06)
            e,t = xyz(.05,0,0),xyz(0,.02,.045)
            crowns.face([q-e,q-t,q+e,q+t],(14,18,14,2)[i%4])
        row.finish()
    rows = [(x,y) for y in (-4.65,-6.45) for x in (-3.7,-1.85,0.,1.85,3.7)]
    cafe(f,[g.at(x+(.7 if y < -5 else 0),y)[:2] for x,y in rows if abs(x+.7) < 4.5],cloth)
    for x,y in ((-4.7,-5.6),(4.75,-5.6),(4.6,-7.2)):
        tub(f,*g.at(x,y)[:2],bloom=(18,12,13)[j%3])
    u,v = g.at(crowd.uniform(-2.,2.),-5.5)[:2]
    waiter(f,u,v,rot+crowd.uniform(-1.,1.))
    if j < 3:
        lamp('Terasă • lampioane',spot(g,crowd.uniform(-1.,1.),-5.5,1.9),6.5,.4,'ffca8c')
for s,cloth in ((-1,CLOTHS[0]),(1,CLOTHS[4])):           # tables in the lanes beside the garden
    cafe(f,[(s*u,v) for u,v in ((15.05,-15.8),(15.1,-13.7),(15.05,-11.4),(15.1,-9.1),(15.05,-6.9),(15.1,-4.4),(15.05,-2.),
                                (13.5,-19.9),(13.55,-17.6),(13.4,-14.6),(13.5,-12.4),(13.45,-10.1),(13.5,-7.8),(13.4,-5.6),(13.5,-3.2))],cloth)
    for v in (-21.6,-1.1):
        tub(f,s*13.2,v)
        tub(f,s*14.6,v,bloom=12)
    waiter(f,s*14.3,-8.4,pi/2)
    waiter(f,s*14.2,-16.7,-pi/2)
    lamp('Terasă • lampioane',xyz(*park(s*14.3,-11.),1.9),6.5,.4,'ffca8c')
    # The corner cafés look across the square.
    cafe(f,[(s*u,-25.2) for u in (17.6,19.5,21.4,23.3)],cloth)
    tub(f,s*16.2,-25.3)
    tub(f,s*24.7,-25.3)
place(f,'Terase • mese și umbrele')


group('20  •  Strada deschisă')
f = city_parts()


def by(o, v):
    """A point o metres right of the winding walk."""
    return walk(v)+o,v


taken = [(*by(9.4,-50.5),1.7),(*by(-9.2,-47.6),2.),(*by(-9.3,-61.),1.8),(*by(9.2,-64.),1.6),(8.9,-25.4,2.9),(-23.8,-33.6,3.)]
taken += [(*by(9.6+.5*(-1)**k,-54.4-.62*k),.36) for k in range(9)]


def free(u, v, r):
    if any(hypot(u-a,v-b) < r+c for a,b,c in taken):
        return False
    taken.append((u,v,r))
    return True


# Walkers, skaters and cyclists keep to the right on both carriageways.
for s in (-1,1):
    for k in range(60):
        v = -36.4-52.*(k+crowd.random())/60
        o = s*9.27+crowd.uniform(-2.1,2.1)
        u = walk(v)+o
        if not free(u,v,.52):
            continue
        a = along(v)+(0 if o > s*9.27 else pi)
        kind = crowd.random()
        if kind < .4:
            group_of(f,u,v,.045,a,crowd.choice((1,2,2,2,3)))
        elif kind < .68:
            person(f,u,v,.075,a+crowd.uniform(-.25,.25),'skate')
            if crowd.random() < .4:
                person(f,u+.36*cos(a+.8),v+.36*sin(a+.8),.075,a,'skate')
        elif kind < .9:
            bicycle(f,u,v,.045,a+crowd.uniform(-.12,.12),crowd.choice(('3f7f96','c8402f','2b2d33','e9b44c','3e7d68','e9e4da')))
        else:
            chat(f,u,v,.045,3)
    for k in range(17):                                  # on the pavement between the lanes and the tables
        v = -37.-46.*(k+crowd.random())/17
        o = s*crowd.uniform(12.2,13.2)
        group_of(f,*by(o,v),.05,along(v)+crowd.choice((0,pi)),crowd.choice((1,2,2)))
for k in range(64):                                      # and on the cross street, behind and beside the stage
    u,v = crowd.uniform(-36,27),crowd.uniform(-33.2,-24.6)
    if stage[0]-1. < u < stage[1]+1. and v < -27.9 or 16. < abs(u) < 25.4 and v > -26.5 or not free(u,v,.55):
        continue
    a = crowd.choice((0,pi))
    if v < -27.6 and k%4 == 0:
        bicycle(f,u,v,.03,a,crowd.choice(('3f7f96','c8402f','2b2d33','e9b44c')))
    elif v < -27.6 and k%4 == 1:
        person(f,u,v,.06,a,'skate')
    elif k%7 == 2:
        chat(f,u,v,.05,3)
    else:
        group_of(f,u,v,.05,a,crowd.choice((1,2,2,3)))
for v,o in ((-57.8,.4),(-58.6,-.45),(-73.4,.3),(-77.9,-.4),(-82.6,.35),(-55.,-.5),(-60.7,.5)):
    group_of(f,*by(o,v),.043,along(v)+(0 if o > 0 else pi),2)
for a,r in ((.3,2.55),(2.,2.6),(2.25,2.75),(4.1,2.5),(5.2,2.6),(5.45,2.45)):
    (child if r > 2.58 else person)(f,fu+r*cos(a),fv+r*sin(a),.046,a+pi)
place(f,'Bulevard • plimbăreți, role și biciclete')


def horse(f, u, v, w, a, m):
    g = Corner(f,u,v,w,a,.86)
    dark = '2b211c'
    g.tube((-.3,0,.42),(.26,0,.44),.115,m,.1,n=8)
    g.tube((-.34,0,.44),(-.2,0,.45),.1,m,.125,n=8)
    g.tube((.22,0,.47),(.43,0,.74),.09,m,.05,n=7)
    g.tube((.4,0,.75),(.6,0,.62),.056,m,.036,n=6)
    g.tube((.2,0,.57),(.4,0,.81),.026,dark,.02,n=4)
    g.tube((-.33,0,.5),(-.42,0,.2),.04,dark,.016,n=5)
    for s in (-1,1):
        g.tube((.41,.03*s,.79),(.4,.035*s,.86),.016,m,.004,n=3)
        for x,lift in ((-.26,.05*s),(.22,-.05*s)):
            g.tube((x,.06*s,.4),(x+lift,.06*s,.2),.045,m,.026,n=5)
            g.tube((x+lift,.06*s,.21),(x+.4*lift,.06*s,0),.026,dark,.024,n=4)


# A birjă, the open cab that waited here a hundred years ago.
f = city_parts()
u,v = by(-9.2,-47.6)
g = Corner(f,u,v,.045,along(v)+pi+.06)
red,body = 'a62f2c','1d2a2b'
for x,r in ((-.45,.165),(.2,.125)):
    for s in (-1,1):
        archivolt(g,x,s*.21-.01,r,r-.02,r-.02,.02,.022,red,12,0,tau)
        for k in range(4):
            a = k*pi/4
            g.tube((x-.9*r*cos(a),s*.21,r-.9*r*sin(a)),(x+.9*r*cos(a),s*.21,r+.9*r*sin(a)),.007,red,n=3)
    g.tube((x,-.21,r),(x,.21,r),.012,red,n=5)
polygon(g,[(-.62,.2),(-.4,.15),(.1,.15),(.32,.2),(.33,.36),(.2,.37),(.12,.24),(-.2,.23),(-.28,.29),(-.62,.33),(-.72,.47),(-.76,.46)],-.17,.34,body)
for s in (-1,1):
    g.tube((-.78,.17*s,.46),(-.6,.18*s,.5),.045,'101316',.03,n=6)
g.tube((-.78,-.17,.47),(-.78,.17,.47),.05,'101316',n=7)
g.block(-.44,0,.3,.3,.3,.05,'8c2f33')
for s in (-1,1):
    person(g,-.42,.08*s,.2,crowd.uniform(-.3,.3),'chair',.5,('f4efe2','d3dfe6')[s > 0])
    g.tube((.3,.1*s,.2),(1.5,.09*s,.33),.012,'5b3a22',n=4)
    horse(g,1.12,.17*s,0,0,('6b4028','8a5a3a')[s > 0])
person(g,.22,0,.27,0,'chair',.5,'20252d','20252d')
g.vertical(.21,0,.705,.8,.034,'15161b',n=8)
place(f,'Birja')
u,v = by(9.4,-50.5)
saloon('Mașina bunicului',*park(u,v),.045-tyre_offset(1.5),1.5,spin+along(v)+pi-.12,'e8dfc8')
f = city_parts()
for x,y,t in ((-.4,.62,-1.4),(.25,.66,-1.9),(.95,-.2,2.9),(.5,-.66,1.6),(.75,-.72,1.9)):
    g = Corner(f,u,v,.045,along(v)+pi)
    person(g,x,y,0,t,crowd.choice(('stand','point')))

# Children draw on the asphalt with chalk.
chalk = city_parts()


def disc(x, y, r, m, z, n=9):
    chalk.face([(x+r*cos(k*tau/n),y+r*sin(k*tau/n),z) for k in range(n)],m)


for (o,v),kind in zip(((-9.3,-60.9),(-8.3,-62.8),(9.2,-64.6),(8.3,-62.5)),range(4)):
    u,v = by(o,v)
    z = .0475+.0005*kind
    if kind%2 == 0:                                      # a sun or a flower
        for k in range(9):
            a = k*tau/9
            disc(u+.42*cos(a),v+.42*sin(a),.13,('f6cf52','f19ab0')[kind//2],z,6)
        disc(u,v,.27,('f08a3a','fbf4e6')[kind//2],z+.004)
    else:                                                # hopscotch, and a house with a red roof
        for k in range(7):
            chalk.block(u+(.17 if k in (3,5) else 0),v+.3*k-.9,z,.27,.24,.002,('8fd0e0','f6cf52','f19ab0','b9e08a')[k%4])
for o,v,t in ((-9.95,-60.7,0.),(-9.2,-61.75,1.5),(-8.65,-60.6,2.9),(8.5,-65.,.6),(9.7,-63.8,-2.),(-8.9,-63.2,.4)):
    child(f,*by(o,v),.045,t,'sit')
for o,v in ((-10.6,-61.8),(-10.4,-62.1),(10.5,-64.9)):
    person(f,*by(o,v),.045,.3)
place(chalk,'Ground cover • cretă colorată')


# Second-hand books on the right, flowers from the country on the left.
def stall(f, u, v, a, cloth, flowers=False):
    g = Corner(f,u,v,.05,a)                              # customers stand on the side of -y
    for x in (-.72,.72):
        for y,h in ((-.36,.98),(.36,1.12)):
            g.vertical(x,y,0,h,.018,'efe8d8',n=5)
    n = 8
    for i in range(n):
        x0,x1 = -.82+1.64*i/n,-.82+1.64*(i+1)/n
        g.face([(x0,-.62,.92),(x1,-.62,.92),(x1,.44,1.17),(x0,.44,1.17)],cloth[i%2])
        g.face([(x0,-.62,.83),(x1,-.62,.83),(x1,-.62,.92),(x0,-.62,.92)],cloth[i%2])
    if flowers:
        for k in range(3):
            g.block(0,-.3+.24*k,.06+.1*k,1.4,.23,.12+.2*k,'7f6a4a')
            for i in range(6):
                x,y,z = -.58+.232*i,-.3+.24*k,.12+.2*k
                lathe(g,x,y,[(z,.062),(z+.13,.08)],('9fb0b4','4f7d66')[i%2],7)
                q = spot(g,x,y,z+.13)
                row = TreeSpan(*park(*g.at(x,y)[:2]),.05,crowns)
                for _ in range(6):
                    blossom(q+xyz(wood.uniform(-.05,.05),wood.uniform(-.05,.05),0),wood.uniform(.1,.17),
                            (14,16,12,18,17,15,13)[(i+2*k)%7])
                row.finish()
    else:
        g.block(0,-.12,.17,1.4,.56,.34,'5d7a5c')
        for k in range(3):
            x = -.66
            while x < .62:
                w = crowd.uniform(.03,.06)
                g.block(x+w/2,-.3+.19*k,.4+.03*k,w,.13,crowd.uniform(.11,.17),
                        crowd.choice(('8c2f33','2f4a6b','c9a24a','efe6d2','3e6a55','6b4a3a','b5653c')))
                x += w+.006
    person(g,.1,.62,0,-pi/2,'stand')
    for x in (-.4,.05,.45)[:crowd.choice((2,3))]:
        person(g,x,-.95+crowd.uniform(-.1,.05),0,pi/2+crowd.uniform(-.3,.3),crowd.choice(('stand','point')))


for i,(u,v) in enumerate(((5.9,-25.),(7.9,-25.),(9.9,-25.),(11.9,-25.))):
    stall(f,u,v,0,CLOTHS[(2,1)[i%2]])
for i,(u,v) in enumerate(((-21.7,-33.4),(-23.8,-33.4),(-25.9,-33.4))):
    stall(f,u,v,0,CLOTHS[(0,3)[i%2]],True)


def cart(f, u, v, a, m, cloth):
    """A barrow with a parasol: lemonade, pretzels or ice cream."""
    g = near(f,u,v,.05,a)
    g.block(0,0,.2,.62,.34,.22,m)
    g.block(0,0,.32,.7,.42,.025,'f8efdc')
    for x in (-.2,.2):
        for s in (-1,1):
            g.tube((x,.185*s-.012,.09),(x,.185*s+.012,.09),.09,'3a3030',n=10)
    for x in (-.2,-.05,.1):
        g.vertical(x,.04,.333,.42,.026,('f2c14e','e8743b','cfe3c8')[round(x*7)%3],.034,7)
    parasol(g,.05,.05,.32,.55,.66,*cloth)
    person(g,-.05,.42,0,-pi/2,'stand',top=white)
    for k in range(crowd.choice((3,4))):
        (child if k == 1 else person)(g,-.05+.1*k,-.42-.21*k,0,pi/2+crowd.uniform(-.3,.3))


cart(f,*by(4.1,-57.4),.05,'b3383a',CLOTHS[4])
cart(f,1.7,-25.2,.1,'3f7f96',CLOTHS[3])
cart(f,*by(-12.4,-59.6),-1.3,'e58a9a',CLOTHS[1])
for o,v in ((3.2,-59.7),(5.4,-59.9),(4.4,-61.6)):         # drinks at high tables during the interval
    u,v = by(o,v)
    f.vertical(u,v,.02,.3,.02,'iron',n=5)
    f.vertical(u,v,.295,.315,.19,white,n=10)
    f.vertical(u+.05,v,.315,.38,.02,'Lampion',.024,5)
    for k in range(3):
        a = 2.1*k+crowd.uniform(-.3,.3)
        person(f,u+.36*cos(a),v+.36*sin(a),.02,a+pi)


def column(f, u, v):
    """An advertising column under a small dome."""
    lathe(f,u,v,[(0,.3),(.12,.3),(.14,.25),(.2,.25)],'2f5a4a',14)
    lathe(f,u,v,[(.2,.24),(1.16,.24)],'efe4cc',14)
    for k in range(6):
        a = k*pi/3+.2
        for z,h,m in ((.3,.36,('c8402f','2f5f86','e2a53a')[k%3]),(.74,.32,('3e7d68','b65a7a','31343c')[k%3])):
            f.face([(u+.246*cos(a+t),v+.246*sin(a+t),z+y) for t,y in ((0,0),(.42,0),(.42,h),(0,h))],m)
    lathe(f,u,v,[(1.16,.25),(1.18,.32),(1.24,.32),(1.32,.24),(1.42,.1),(1.5,.03),(1.6,.012)],'2f5a4a',14)


column(f,*by(12.5,-55.2))
column(f,*by(-12.5,-52.8))
place(f,'Bulevard • tarabe, cărucioare și copii')


group('21  •  Grădina, seara')
f = city_parts()
for u,v,a,n,k in ((-10.9,-10.2,.3,3,1),(-9.4,-13.4,-.4,2,0),(-11.2,-15.9,.2,3,1),(-9.7,-19.,.5,2,1),(-11.3,-22.,-.2,3,0),(-10.6,-3.1,.4,2,1),
                  (-9.4,.6,-.3,3,0),(-11.,3.6,.2,2,0),(10.,-9.6,-.2,3,1),(11.4,-14.4,.4,2,0),(9.9,-17.,.1,3,1),(11.3,-21.2,-.3,3,0),
                  (10.3,-2.4,.3,2,1),(9.4,1.6,-.4,3,1),(11.1,3.4,.1,2,0)):
    blanket(f,u,v,.026,a,n,k)
for o,v,a,n,k in ((-3.5,-56.4,.3,3,1),(-5.,-57.9,-.3,2,0),(-3.2,-59.6,.1,3,0),(3.,-55.6,-.2,2,1),(5.2,-55.9,.3,3,0),
                  (-3.9,-71.9,.2,3,1),(3.8,-72.9,-.3,4,1),(-3.6,-77.8,.4,2,0),(4.,-80.4,.1,3,1),(-3.7,-81.,-.2,3,1),(3.4,-84.6,.2,2,1)):
    blanket(f,*by(o,v),.016,a,n,k)
for k in range(7):                                       # a ring of children on the lawn
    a = k*tau/7
    child(f,10.6+.62*cos(a),-5.6+.62*sin(a),.04,a+pi/2,'walk')
for u,v,a,m in ((-9.1,-16.4,.8,'8a5a34'),(9.2,-12.1,2.4,'e3d2b4'),(-10.9,-6.4,-.6,'2f2a28')):
    dog(f,u,v,.03,a,m)
for s in (-1,1):                                         # couples on the way to the hall, and bulbs above the lawns
    for u,v,a in ((3.2,-25.3,2.2),(1.9,-21.9,2.),(5.3,-21.6,1.9),(6.,-9.2,2.4),(7.4,-7.4,2.8),(3.9,-9.6,2.),(1.6,-8.4,1.7),(5.9,-13.4,1.7)):
        group_of(f,s*u,v,.05,a if s > 0 else pi-a,crowd.choice((2,2,3)))
    posts = [(s*11.6,v) for v in (-22.9,-17.6,-12.3,-7.,-1.7,3.6)]
    for u,v in posts:
        f.vertical(u,v,.02,1.9,.02,'efe8d8',n=5)
    for (a,b),(c,d) in zip(posts,posts[1:]):
        bulbs(f,(a,b,1.88),(c,d,1.88),12,.26)
place(f,'Grădina • oaspeți')


group('22  •  Tei și magnolii')
f = city_parts()
for v,h,tint in ((-46.6,3.9,LIME),(-59.4,4.3,SILVER),(-72.4,4.5,LIME),(-84.6,4.6,SILVER)):
    lime(*by(-12.5,v),h,tint)
for v,h,tint in ((-36.6,3.2,LIME),(-49.4,3.8,SILVER),(-62.6,4.2,LIME),(-75.8,4.4,SILVER),(-87.4,4.6,LIME)):
    lime(*by(12.5,v),h,tint)
for s,u,v,h,tint in ((-1,11.,-5.2,4.1,LIME),(-1,10.9,4.6,4.3,SILVER),(1,10.6,3.9,4.2,LIME),(1,11.2,-7.7,3.9,SILVER)):
    lime(s*u,v,h,tint)
for o,v,h,tint in ((-5.1,-91.2,3.6,LIME),(4.9,-90.4,3.4,SILVER)):      # the lower end of the garden
    lime(*by(o,v),h,tint)
for u,v,h in ((-9.4,-21.6,2.1),(-10.4,-12.4,2.4),(9.6,-20.2,2.2),(10.6,-12.2,2.4)):
    magnolia(u,v,h)
for o,v,h in ((-4.6,-60.8,2.3),(5.2,-63.6,2.2),(-5.1,-73.4,2.4),(4.9,-75.8,2.5),(-4.8,-83.6,2.6)):
    magnolia(*by(o,v),h)
for o,rows in ((-12.5,(-46.6,-59.4,-72.4,-84.6)),(12.5,(-36.6,-49.4,-62.6,-75.8,-87.4))):
    for a,b in zip(rows,rows[1:]):                       # bulbs from tree to tree, a post halfway
        u,v = by(o,(a+b)/2)
        f.vertical(u,v,0,2.3,.022,'efe8d8',n=6)
        for c in (a,b):
            bulbs(f,(u,v,2.28),(*by(o,c),1.9),17,.22)
place(f,'Tei • lumini')
twigs.draw('Crown clusters • ramuri',0,0,0)
crowns.flush('Crown clusters • tei')


# --- The city behind the hall --------------------------------------------------------------

town = bd.City('București',1862,near=18.,far=106.,top=.42,level=-.06,turn=spin,shrink=.36,
               storey=.6,pitch=.44,cell=(10.4,8.6),haze=(.05,.5),start=-4.)
town.plots = plots
lake = [(-10.2,45.),(-10.9,52.),(-10.3,59.),(-11.,66.),(-10.6,73.),(-13.2,80.),(-22.,86.),(-46.,90.)]


def shore(x, d):
    """Distance from the water of Lake Floreasca. Negative on the lake."""
    found = 99.
    for (a,b),(p,q) in zip(lake,lake[1:]):
        t = min(1.,max(0.,((x-a)*(p-a)+(d-b)*(q-b))/((p-a)**2+(q-b)**2)))
        found = min(found,hypot(x-a-t*(p-a),d-b-t*(q-b))-2.2)
    return found


def pane(b, a, out, u, z, w, h, mat, x=0., y=0.):
    """A window on a wall that stands `out` metres from (x, y) and faces the bearing a."""
    c, s = cos(a), sin(a)
    b.face([(x+p*c+out*s,y+p*s-out*c,q) for p,q in ((u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h))],mat)


def interwar(w, l, h, tone):
    """A block of the thirties: ribbon windows, two setbacks and a fin beside the entrance."""
    b, z = city_parts(), 0.
    front = bd.facade(tone,.34,.42,pane=(1.1,.5),frame='f6f0e4',glass=('33424f','93a9b6'),lit=.36)
    for k,share in enumerate((.74,.15,.11)):
        a, c, top = w*(1-.2*k)/2, l*(1-.24*k)/2, z+share*h
        plan = [(-a,-c),(a,-c),(a,c),(-a,c)]
        for (x,y),(u,v) in zip(plan,plan[1:]+plan[:1]):
            b.face([(x,y,z),(u,v,z),(u,v,top),(x,y,top)],front)
        b.block(0,0,top,2*a+.1,2*c+.1,.07,'f4ede0')
        z = top
    b.block(-.32*w,-l/2-.05,.54*h,.2,.16,1.08*h,'f4ede0')
    return b


def intercontinental(h, floors=17):
    """Three concave wings around one core, with a white balcony along every floor."""
    b, step = city_parts(), h/floors
    glazing = bd.facade('a9b4b8',.24,step,pane=(.82,.92),frame='d3d6d3',glass=('4b5c67','9db1bb'),lit=.42)
    def plan(k, z):
        ring = []
        for i in range(3):
            a, c = radians(90+120*i), radians(210+120*i)
            p = .235*h*cos(a)-.045*h*sin(a), .235*h*sin(a)+.045*h*cos(a)
            q = .235*h*cos(c)+.045*h*sin(c), .235*h*sin(c)-.045*h*cos(c)
            m = [2*.082*h*f((a+c)/2)-(u+v)/2 for f,u,v in zip((cos,sin),p,q)]
            ring += [(k*((1-t)**2*p[0]+2*t*(1-t)*m[0]+t*t*q[0]),
                      k*((1-t)**2*p[1]+2*t*(1-t)*m[1]+t*t*q[1]),z) for t in (0,.2,.4,.6,.8,1.)]
        return ring
    for i in range(floors):
        z = i*step
        low, high = plan(.965,z), plan(.965,z+.56*step)
        for k in range(len(low)):
            l = (k+1)%len(low)
            b.face([low[k],low[l],high[l],high[k]],glazing)
        rings(b,[high,plan(1.,z+.56*step),plan(1.,z+step),plan(.965,z+step)],'f1ebdf',False)
    b.face(plan(.97,h),'b7b0a4')
    b.vertical(0,0,h,h+1.1*step,.1*h,'cfc8bb',n=6)
    return b


def foisor(h):
    """Foișorul de Foc, the fire watchtower. Sixteen piers carry the gallery and the lookout."""
    b, brick, pale = city_parts(), 'b9654c', 'ecdcc0'
    lathe(b,0,0,[(0,.18*h),(.1*h,.175*h),(.115*h,.15*h),(.65*h,.138*h),(.7*h,.18*h),(.785*h,.18*h)],brick,16)
    for z,r,t in ((.11,.182,.02),(.375,.152,.014),(.61,.148,.014),(.705,.188,.018),(.79,.19,.02)):
        b.vertical(0,0,(z-t/2)*h,(z+t/2)*h,r*h,pale,n=16)
    for k in range(16):
        a = (k+.5)*tau/16
        b.vertical(.147*h*cos(a),.147*h*sin(a),.115*h,.65*h,.013*h,pale,n=4)
    for k in range(16):
        for z in (.17,.43):
            pane(b,k*tau/16,.153*h,0,z*h,.026*h,.12*h,'cool')
        pane(b,k*tau/16,.184*h,0,.725*h,.034*h,.045*h,'honey')
    lathe(b,0,0,[(.785*h,.12*h),(.9*h,.117*h),(.9*h,.142*h),(.922*h,.142*h),(.985*h,.03*h)],brick,16)
    b.vertical(0,0,.98*h,1.14*h,.008*h,'e9e4da',n=5)
    return b


def armenian(h):
    """The Armenian church, after Etchmiadzin: a cross in stone under faceted cones."""
    b, stone_, cap = city_parts(), 'f0e3ca', '9d968c'
    for w,l,y in ((.4*h,.86*h,0.),(.66*h,.34*h,.06*h)):
        b.block(0,y,.17*h,w,l,.34*h,stone_)
        a, c, o = w/2, l/2, .02*h
        if l > w:
            b.face([(-a,y-c,.34*h),(a,y-c,.34*h),(0,y-c,.47*h)],stone_)
            for s in (-1,1):
                roof = [(s*(a+o),y-c-o,.325*h),(s*(a+o),y+c,.325*h),(0,y+c,.475*h),(0,y-c-o,.475*h)]
                b.face(roof if s > 0 else roof[::-1],cap)
        else:
            for s in (-1,1):
                gable = [(s*a,y-c,.34*h),(s*a,y+c,.34*h),(s*a,y,.47*h)]
                b.face(gable if s > 0 else gable[::-1],stone_)
                roof = [(-a-o,y+s*(c+o),.325*h),(a+o,y+s*(c+o),.325*h),(a+o,y,.475*h),(-a-o,y,.475*h)]
                b.face(roof if s < 0 else roof[::-1],cap)
    for y,r,z0,z1,z2,n in ((.06*h,.155*h,.36*h,.62*h,.95*h,12),(-.36*h,.08*h,.4*h,.58*h,.78*h,8)):
        lathe(b,0,y,[(z0,r),(z1,r),(z1,1.16*r),(z1+.02*h,1.16*r)],stone_,n)
        lathe(b,0,y,[(z1+.02*h,1.18*r),(z2,.07*r)],cap,n)
        for k in range(n):
            pane(b,(k+.5)*tau/n,r*cos(pi/n)*1.03,0,z0+.09*h,.26*r,z1-z0-.13*h,'cool',0,y)
        b.vertical(0,y,z2-.02*h,z2+.05*h,.007*h,gold,n=4)
    pane(b,0,.435*h,0,0,.1*h,.2*h,'cool')
    return b


def biserica(h, cap='a9b8bb'):
    """A small Orthodox church with three drums, as they stand in the courtyards of the old suburbs."""
    b, white = city_parts(), 'f5ecd9'
    b.block(0,0,.2*h,.46*h,1.02*h,.4*h,white)
    for x,y in ((-.22*h,.14*h),(.22*h,.14*h),(0,.5*h)):
        b.vertical(x,y,0,.37*h,.15*h,white,n=10)
        b.vertical(x,y,.37*h,.46*h,.165*h,'8b7d74',.04*h,10)
    frieze(b,0,0,[(.39*h,.54*h,1.1*h),(.53*h,.2*h,.72*h)],'8b7d74')
    for x,y,r,z0,z1 in ((0,.14*h,.15*h,.44*h,.71*h),(-.13*h,-.29*h,.085*h,.44*h,.66*h),(.13*h,-.29*h,.085*h,.44*h,.66*h)):
        lathe(b,x,y,[(z0,r),(z1,r),(z1,1.16*r),(z1+.025*h,1.16*r)],white,12)
        z = z1+.025*h
        lathe(b,x,y,[(z,1.1*r),(z+.55*r,1.08*r),(z+1.1*r,.74*r),(z+1.5*r,.32*r),(z+1.95*r,.05*r)],cap,12)
        b.vertical(x,y,z+1.9*r,z+2.7*r,.035*r,gold,n=4)
        for k in range(8):
            pane(b,k*tau/8,1.01*r,0,z0+.3*(z1-z0),.26*r,.55*(z1-z0),'cool',x,y)
    for x in (-.13*h,0,.13*h):
        pane(b,0,.515*h,x,.02*h,.09*h,.22*h,'cool')
    return b


def circus(w):
    """The State Circus: a folded shell on a ring of glass."""
    b, n = city_parts(), 32
    def ring(r, z, fold):
        return [(w*r*(1+fold*(-1)**k)*cos(k*tau/n),w*r*(1+fold*(-1)**k)*sin(k*tau/n),
                 w*z*(1+4*fold*(-1)**k)) for k in range(n)]
    rings(b,[ring(.44,0.,0.),ring(.44,.1,0.)],'honey',False)
    rings(b,[ring(.5,.09,.05),ring(.4,.17,.035),ring(.22,.245,.02),ring(.06,.27,0.)],'c4d6da',False)
    b.vertical(0,0,.26*w,.3*w,.06*w,'eef1f0',n=12)
    return b


def sky_tower(h):
    """An ellipse of glass in two halves, one of them a few floors taller."""
    b, n = city_parts(), 24
    front = bd.facade('7d9fb3',.17,.22,pane=(.92,.8),frame='738896',glass=('3f5f7a','8fb2c9'),lit=.4)
    plan = [(.15*h*cos((k+.5)*tau/n),.1*h*sin((k+.5)*tau/n)) for k in range(n)]
    for half in (-1,1):
        top = h if half < 0 else .9*h
        side = [p for p in plan if p[0]*half > 0]
        side.sort(key=lambda p: atan2(p[1],p[0]*half)*half)
        for (x,y),(u,v) in zip(side,side[1:]):
            b.face([(x,y,0),(u,v,0),(u,v,top),(x,y,top)],front)
        b.face([(x,y,top) for x,y in side],'6d7f8a')
    a = max(y for x,y in plan)
    b.face([(.02*h,-a,.9*h),(.02*h,a,.9*h),(.02*h,a,h),(.02*h,-a,h)],'dfe6e8')
    return b


def horizon():
    group('17  •  Magheru, Floreasca and the Bărăgan')
    r = Random(1939)
    town.river(lake,4.4,trees=False)
    # The kit would let the lamps of the blocks float on the lake. Those on its quay are lower, and stay.
    light = town.spark
    def spark(x, d, height=1.):
        if height < 1. or shore(x,d) > .9:
            light(x,d,height)
    town.spark = spark
    town.avenue([(8.5,17.),(9.6,30.),(12.,48.),(16.4,70.),(24.,100.)],1.6)
    town.avenue([(-40.,16.),(-20.,21.5),(0.,27.5),(20.,33.),(44.,39.)],1.7)
    def far(name, u, top, parts, turn=spin, **look):
        x, d = town.spot(u,top)
        look.setdefault('haze',.75*town.air(d))
        return town.put(parts,x,d,turn,name=name,**look)
    # Along Magheru, a few hundred metres behind the hall.
    far('Hotel Ambasador',3.55,.4745,interwar(1.9,1.5,2.7,'f3e9d6'))
    far('Blocul Patria',6.65,.4735,interwar(2.7,1.5,2.05,'ecdcc0'),.36)
    far('Hotel Lido',-9.,.4725,interwar(2.2,1.5,2.5,'ead6b4'),.2)
    far('Blocul Scala',-12.6,.4735,interwar(2.4,1.5,3.,'efe2ca'))
    far('Blocul Eva',-16.6,.4705,interwar(2.1,1.5,2.7,'e6cfa9'),.33)
    far('InterContinental',7.05,.4465,intercontinental(5.3),.12,haze=.18)
    # The low suburbs with their churches.
    far('Foișorul de Foc',4.05,.4475,foisor(3.9),0.,flood=.4,haze=.12)
    town.reserve(6.4,39.,4.4,8.)
    far('Biserica Armenească',5.5,.457,armenian(2.6),.75,flood=.35,haze=.1)
    for u,top,h,turn,cap in ((4.75,.4655,1.8,.8,'a9b8bb'),(-8.5,.4475,1.9,-.6,'7f9f92'),(-13.9,.4535,2.2,.7,'a9b8bb'),
                             (-18.6,.4485,2.2,-.7,'7f9f92'),(8.15,.4345,1.6,.7,'7f9f92'),(12.4,.4385,2.1,-.7,'a9b8bb'),
                             (17.4,.4455,2.2,.75,'7f9f92'),(-3.6,.4395,1.6,.6,'a9b8bb')):
        far('Biserică',u,top,biserica(h,cap),turn,flood=.35)
    far('Circul Globus',-12.4,.4405,circus(3.2),0.,flood=.2)
    # Floreasca: towers beside the lake.
    far('SkyTower',-7.7,.4285,sky_tower(4.4),.2,haze=.24)
    far('Globalworth Tower',-8.6,.4266,bd.skyscraper(3.6,.95,.75,crown='slope',tone='6d8ba0',pitch=.17,storey=.22),.3,haze=.26)
    far('Floreasca Park',-10.2,.4285,bd.skyscraper(1.9,1.3,.8,style='ribbon',pitch=.17,storey=.24),.1)
    far('Floreasca Office',-11.3,.4275,bd.skyscraper(2.4,1.,.8,style='fins',pitch=.17,storey=.24),.25)
    # The rim of the city: the arena, power stations and blocks on the way to the plain.
    town.reserve(*town.spot(5.7,.4285),4.6,7.)
    far('Arena Națională',5.7,.4255,bd.stadium(3.6,tone='d5d8da',roof='eef0f0',masts=0),0.,flood=.4,haze=.26)
    for u,top,h in ((4.4,.4222,3.),(4.75,.4222,2.7),(13.6,.4222,3.4)):
        far('CET',u,top,bd.chimney(h,steam=1.3),0.,haze=.38)
    far('CET',14.6,.4232,bd.cooling_tower(1.7,steam=1.2),0.,haze=.4)
    # Lawns lead to the lake. Trees there would hide the water.
    town.reserve(-12.2,37.,8.8,19.)
    for _ in range(46):
        x, d = r.uniform(-16.,-8.), r.uniform(28.,46.)
        town.tree(x,d,r.uniform(.2,.42) if d < 38. else r.uniform(.14,.24))
    def where(x, d):
        u, v = (x+1.19)*ca+(d-.89)*sa, (d-.89)*ca-(x+1.19)*sa
        return v > (11.8 if abs(u) < 14.6 else 14.2)
    def kinds(x, d):
        if shore(x,d) < 3. or (-16.6 < x < -7.8 and 28. < d < 48.):
            return 'park'
        if d < 30.:
            return 'villas' if abs(x) < 13. else r.choice(('quarter','quarter','villas'))
        if d < 54.:
            return r.choice(('villas','villas','quarter','quarter','quarter','park','square'))
        if d < 85.:
            return r.choice(('estate','estate','estate','quarter','quarter','park','villas'))
        return r.choice(('field','copse','village','field','villas'))
    town.fill(kinds=kinds,where=where,apron=.5,leafy=.95,lamps=6,
              walls=('f1e6cf','e6d0a6','efe9dd','d9c0a0','dcd3c4','e2b994','cfc6ba'),
              roofs=('8e8f94','9a5c49','7d6358','6f7a80','a86a52','7c8f86'),
              roof=('hip','flat','hip','mansard','flat'),old=('hip','gable'),slabs=(4,5,6))
    town.stats()
    # The shallow end of the lake.
    b, lawn = city_parts(), bd._matter('7b8c55',town.haze,town.sky,shade=.7,grain=.9)
    x, d = lake[0]
    rim = [(x+3.4*cos(a),d-1.3+2.6*sin(a)) for a in (k*tau/20 for k in range(20))]
    for p,q in zip(rim,rim[1:]+rim[:1]):
        b.face([(u,v,town.base(v)-.05) for u,v in ((x,d-1.3),p,q)],lawn)
    b.draw('Lacul Floreasca • shore',0,0,0)
    # The plain ends in woods. On the clearest days the Carpathians stand above them in the north.
    bd.mountains('Carpații',[(-31,1.05),(-28,1.5),(-25.5,1.1),(-22,1.75),(-19.5,1.25),(-16,1.85),(-13.8,1.35),(-11.6,1.7),
                             (-9.9,1.2),(-7.6,1.42),(-5.8,.85),(-3.6,.62),(-1,.32),(2,.12),(6,.02),(31,.01)],
                 d=208.,foot=.4172,haze=.62,sky=.24,rugged=1.,snow=.85,treeline=.3,seed=7)
    bd.hills('Pădurile Ilfovului',[(-34,.3),(-26,.22),(-18,.34),(-10,.2),(-2,.3),(5,.22),(12,.36),(20,.24),(28,.34),(34,.26)],
             d=164.,foot=.4182,haze=.5,sky=.1,seed=9)


horizon()

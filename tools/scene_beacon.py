"""Lighthouse and skerries. Built with the shared helpers in landscapes.py."""
from math import radians
from country_homes import Frame, finish
from hillside import aim_camera, bevel, color, key, moments, palettes

# The mastheads, lantern and near end of the wooden landing all sit in
# the gap between price and chart. Leave space between the tower and sails.
distance, elevation = 214, 14.3
angle = radians(elevation)
aim_camera(xyz(0, -distance*cos(angle), 3.6+distance*sin(angle)), elevation, 373)
backdrop = sc.objects['Sun and sky']
backdrop.location.z += 2.42*358/focus
for layer in sc.objects:
    if layer.name.startswith('Valley '):
        layer.parent = backdrop

surface('Red ochre','cb412c',.48,texture=('99241c',(4,5,.75),.009))
surface('Limewash','fff7e3',.56,texture=('d6c8ae',(2,2,1.65),.006))
surface('Lamp shade','ffb05d',.46,glow=1.28)
surface('Lit room','e0944e',.64,glow=.78)
surface('Muslin','ffc584',.7,glow=.67)
surface('Spruce','276359',.37,.19)


def cottage(x,y,z,w,l,h):
    # Recess the casements into a timber shell, with the ridge along X.
    group('09  •  Keeper’s cottage')
    rise=l*.342
    box((x,y,z-.68),(w-.02,l-.045,1.38),'Granite',.04)
    box((x,y,z+h*.5),(w-.51,l-.51,h),'Lit room',.01)
    for sign in [-1,1]:
        a=x+sign*w/2
        mesh('Gable',[(a,y-l/2,z+h),(a,y+l/2,z+h),(a,y,z+h+rise)],[(0,1,2)],'Oxide')
        angle=atan2(rise,l/2)
        panel=box((x,y+sign*(l*.25+.064),z+h+.5*rise+.023),
                  (w+.44,l*.5/cos(angle)+.34,.12),'Slate',.026)
        panel.rotation_euler.x=-sign*angle
    box((x,y+l/2-.06,z+h*.5),(w,.12,h),'Red ochre')
    box((x+w/2-.06,y,z+h*.5),(.12,l,h),'Red ochre')
    group('10  •  White trim and standing seam')
    for sign in [-1,1]:
        for i in range(14):
            a=x+(w+.3)*(i/13-.5)
            rod((a,y,z+h+rise+.14),(a,y+sign*(l/2+.188),z+h+.011),.022,'Slate')
        box((x,y+sign*(l/2+.106),z+h-.056),(w+.42,.122,.17),'Limewash')
        rod((x-w/2-.171,y+sign*(l/2+.213),z+h-.104),
            (x+w/2+.171,y+sign*(l/2+.213),z+h-.104),.076,'Slate')
        for end in [-1,1]:
            edge=box((x+end*(w/2+.181),y+sign*(l*.25+.064),z+h+.5*rise-.102),
                     (.117,l*.5/cos(angle)+.34,.19),'Limewash',.012)
            edge.rotation_euler.x=-sign*angle
    rod((x-w/2-.24,y,z+h+rise+.135),(x+w/2+.24,y,z+h+rise+.135),.087,'Slate')
    for sign in [-1,1]:
        a=x+sign*(w/2-.079)
        rod((a,y-l/2-.17,z+.076),(a,y-l/2-.17,z+h-.112),.053,'Slate')
        for level in [.31,h-.38]:
            rod((a,y-l/2-.17,z+level),(a,y-l/2-.17,z+level+.06),.061,'Brass')
    # Round attic light on the exposed gable.
    p=Vector((x-w/2,y,z+h+.41))
    for depth,r,tone in [(.04,.316,'Limewash'),(.083,.246,trim),(.094,.201,'Lit room')]:
        rod(p,p-Vector((depth,0,0)),r,tone,n=36)
    for dy,dz in [(.215,0),(0,.215)]:
        rod(p+Vector((-.106,-dy,-dz)),p+Vector((-.106,dy,dz)),.022,trim)
    # Run the flue through the far slope so the evening shadow clears the light.
    flue=Vector((x+1.73,y+1.464,z+h+rise))
    box(flue-up*.19,(.422,.456,2.1),'Mortar')
    for i in range(-6,9):
        a,b=(.219,.476) if i%2 else (.446,.233)
        for side in [-1,1]:
            box(flue+Vector((side*(.223-a/2),side*(.238-b/2),-.365+i*.142)),
                (a,b,.137),'Clinker' if (i+side)%3 else 'Oxide',.006)
    box(flue+up*.876,(.55,.58,.119),'Basalt',.018)
    column(flue.x,flue.y,flue.z+.927,.146,.192,'Clinker',.126)
    flashing=box(flue-up*(1.4*rise/(l/2)-.103),(.632,.786,.046),'Slate')
    flashing.rotation_euler.x=-angle

    panes=Batch([glazing])
    def wall(cx,cy,rot,width,openings):
        def loc(u,out,v):
            return Vector((cx+cos(rot)*u+sin(rot)*out,cy+sin(rot)*u-cos(rot)*out,z+v))
        def board(u,out,v,breadth,depth,height,mat):
            box(loc(u,out,v),(breadth,depth,height),mat,.007,rot)
        # Butt the vertical boards to the lintel and sill, leaving a real reveal.
        count=round(width/.146)
        for i in range(count):
            width_i=width/count
            u=(i+.5)*width_i-width/2
            runs=[(0,h)]
            for center,half,sill in openings:
                if abs(u-center)<half:
                    runs=[(0,sill),(1.91,h)]
            for low,high in runs:
                if high<=low: continue
                board(u,-.052,(low+high)/2,width_i-.004,.104,high-low,'Red ochre')
                board(u-width_i/2,.012,(low+high)/2,.033,.032,high-low,'Oxide')
        for side in [-1,1]:
            board(side*(width/2-.065),.019,h*.5,.136,.101,h,'Limewash')
        for center,half,sill in openings:
            def piece(du,out,v,breadth,depth,height,mat):
                board(center+du,out,v,breadth,depth,height,mat)
            middle=.5*(1.91+sill)
            for side in [-1,1]:
                piece(side*half,.021,middle,.123,.15,2-sill,'Limewash')
                piece(side*(half-.078),-.032,middle,.058,.119,1.91-sill,'Spruce')
            piece(0,.036,1.939,2*half+.23,.197,.117,'Limewash')
            piece(0,.059,sill,2*half+.23,.234,.098,'Limewash')
            if sill==0:
                # Painted entrance with an oak threshold, brass knob and a wall lantern.
                piece(0,-.051,.95,half*2,.103,1.9,'Spruce')
                for side in [-1,1]:
                    piece(side*.17,.009,.58,.287,.042,.82,'Spruce')
                piece(0,.013,1.458,.606,.036,.615,trim)
                piece(0,.038,1.458,.53,.034,.539,'Lamp shade')
                piece(0,.061,1.458,.047,.034,.548,'Spruce')
                piece(0,.061,1.458,.549,.034,.047,'Spruce')
                piece(0,.23,-.071,1.16,.51,.16,oak)
                ball(loc(center+.308,.077,.92),(.055,.055,.055),'Brass')
                q=loc(center-.754,.188,1.714)
                for bottom,r,height,mat in [(-.16,.112,.05,trim),(-.114,.084,.214,'Light'),
                                            (.1,.14,.086,trim)]:
                    rod(q+up*bottom,q+up*(bottom+height),r,mat)
                rod(q+up*.136,loc(center-.754,0,1.85),.027,trim)
                lamp('Porch',loc(center-.754,.338,1.81),16,.21)
                continue
            # Folded muslin behind glass, with six panes and a lamp in one room.
            for side in [-1,1]:
                def pleat(i,j):
                    t,b=i/14,j/10
                    draw=.15+.073*sin(pi*b)
                    return loc(center+side*(half-.02-draw*t),-.133+.026*cos(5*pi*t),
                               sill+(1.93-sill)*b)
                grid_mesh('Curtain',14,10,pleat,'Muslin')
            if center<-.9:
                base=loc(center+.033,-.159,sill)
                rod(base,base+up*.334,.032,trim)
                rod(base+up*.326,base+up*.514,.143,'Lamp shade',.092)
            glass=[loc(center+s*half,-.058,v) for s,v in [(-1,sill),(1,sill),(1,1.91),(-1,1.91)]]
            panes.face(glass,0)
            lamp('Window',loc(center,.149,middle),5.5,.86,'ffb96f',target=loc(center,.87,.09))
            piece(0,-.004,middle,.044,.067,1.91-sill,'Limewash')
            for i in [1,2]:
                piece(0,-.002,sill+(1.91-sill)*i/3,half*2-.13,.065,.044,'Limewash')
    wall(x,y-l/2,0,w,[(-1.63,.51,.71),(-.076,.50,.71),(1.62,.486,0)])
    wall(x-w/2,y,-pi/2,l,[(-.745,.481,.71),(.745,.481,.71)])
    group('09  •  Casements')
    panes.flush('Casements')


# The granite outcrop drops away unevenly beneath a thin layer of turf.
group('09  •  Skerries light')
water(-1.33, near=-106, far=52, setback=distance-focus+8)
jetty_angle=-.237
across=xyz(cos(jetty_angle),sin(jetty_angle),0)
outward=across.cross(up)
landing=xyz(1.23,-4.54,0)


def jetty(x,d,z):
    return landing+across*x+outward*d+up*z


def turf(x,d):
    edge=sqrt((x/8.53)**2+(d/5.37)**2)
    edge+=.024*sin(x*2.1+d*.43)+.037*sin(d*2.26-x*.7)
    z=.061+.035*sin(x*1.8+d)-.024*sin(d*2.66-x)-24*max(0,edge-.78)**2
    # Cut a shallow notch in the turf for the stringers and lowest step.
    p=xyz(x,d,0)-landing
    t=max(0,min(1,(1.75-abs(p.dot(across)))/.51))
    return z+t*t*(3-2*t)*min(0,-.415-.58*p.dot(outward)-z)
def island(i,j):
    x,d=i*.2-11,j*.18-7.1
    return xyz(x,d,turf(x,d))
grid_mesh('Keeper’s island',110,79,island,'Meadow')

def shelf(p,r,h,block=False):
    # Exposed layers follow a common dip. Rounded boulders fill their joints.
    ob=rock(p,(1.23*r,.86*r,h),block)
    ob.rotation_euler=(rand(-.11,.11),rand(-.2,.036),-yaw+rand(-.48,.38))

for i in range(106):
    a=i*2.4
    x,d=8.06*sin(a),4.94*cos(a)
    if d<0 and -1.18<x<3.55: continue
    r=rand(.46,1.52)
    h=rand(.62,1.38) if abs(x)>5 or d>0 else rand(.58,.98)
    shelf(xyz(x,d,-.83),r,h*.834)
for i in range(58):
    x,d=rand(-8.5,8.5),rand(-9.87,-4.16)
    if abs(x)<-d*.7 or -4.14<x<4.56: continue
    shelf(xyz(x,d,-1.36),rand(.39,1.36),rand(.26,.68))
for i in range(90):
    side=1 if i%2 else -1
    x,d=side*rand(3.81,9.72),rand(-10.82,-4.55)
    if abs(x)<-d*.61: continue
    r=rand(.103,.53)
    shelf(xyz(x,d,-1.38),r,.61*r)
for i in range(430):
    x,d=rand(-7.86,7.87),rand(-5.2,3.71)
    z=turf(x,d)
    if z<-.52 or (d<-.51 and -.25<x<2.86): continue
    if -4.93<x<.88 and -3.8<d: continue
    h=rand(.19,.55) if -4.75<x<4 else rand(.22,.73)
    tuft(xyz(x,d,z-.06),h,.79*h,53,choose([0,0,1,2,2]))
for cx,cd in [(-5.22,-3.08),(-2.9,-4.47),(-1.56,-4.1),(3.16,-3.32),(5.56,-2.82),(6.53,-2.1)]:
    for i in range(19):
        x,d=rand(cx-.65,cx+.65),rand(cd-.33,cd+.33)
        h=rand(.18,.48)
        tuft(xyz(x,d,turf(x,d)-.061),h,.76*h,46,choose([1,2,2]))
for x,d,h in [(-7.53,1.14,5.72),(-6.49,.93,2.87),(-7.82,-.86,3.78),
              (7.32,.63,5.03),(6.52,2.18,2.68)]:
    pine(xyz(x,d,turf(x,d)-.13),h,1.14,True)
for x,d,z,r,h in [(2.71,-5.38,-1.19,.54,.45),(3.29,-4.99,-.748,.61,.387),
                  (2.42,-5.52,-1.27,.31,.228),(3.54,-5.56,-1.22,.43,.247)]:
    shelf(xyz(x,d,z),r,h)
for i in range(65):
    x=rand(2.39,3.76)
    d=rand(-5.18,-4.21)
    z=turf(x,d)
    if z<-.85 or z>-.1: continue
    h=rand(.117,.37)
    tuft(xyz(x,d,z-.043),h,.81*h,46,choose([0,0,1]))
cottage(-2.89,.03,.17,5.1,3.46,2.37)
# Keep the centre of the optic at (2.34, .97, 7.67) for the animated beam.
group('09  •  Lighthouse')
axis=xyz(2.34,.97,0)
def radial(a,r,z):
    return axis+xyz(r*sin(a),-r*cos(a),z)

def ring(z,r,h,tone,top=None):
    ob=rod(axis+up*z,axis+up*(z+h),r,tone,top,52)
    for cap in list(ob.data.polygons)[-2:]:
        cap.use_smooth=False

def radius(z):
    return 1.52-z*.082

ring(-.12,1.94,.59,'Granite',1.74)
ring(.47,1.78,.11,'Sandstone',1.74)
for bottom,top,tone in [(.58,3.07,'Limewash'),(3.07,4.72,'Red ochre'),(4.72,6.55,'Limewash')]:
    ring(bottom,radius(bottom),top-bottom,tone,radius(top))
ring(6.51,1.04,.29,'Limewash',1.36)
ring(6.8,1.39,.184,trim)
ring(6.98,.872,.24,'Red ochre')
ring(7.32,.354,.7,'Light')
ring(8.14,1.066,.134,trim)
ring(8.274,1.086,.586,'Red ochre',.182)

group('10  •  Cornices and lantern')
for z,r,h,tone,top in [(.58,1.573,.117,'Limewash',1.524),
                        (6.39,1.023,.089,'Limewash',1.076),
                        (6.467,1.084,.087,'Sandstone',1.084),
                        (6.756,1.39,.046,'Brass',1.396),
                        (6.953,1.413,.057,trim,1.407),
                        (7.18,.914,.076,'Brass',.905),
                        (7.224,.501,.116,trim,.436),
                        (8.028,.476,.102,trim,.49),
                        (8.115,.941,.054,'Brass',1.036),
                        (8.269,1.104,.064,'Oxide',1.084),
                        (8.791,.286,.115,'Oxide',.131),
                        (8.894,.144,.143,trim,.072),
                        (9.029,.061,.44,trim,.041)]:
    ring(z,r,h,tone,top)
ball(axis+up*9.49,(.081,.081,.089),'Brass')
# A segmented lens inside the eight glazed facets. Keep the hot core narrow.
for i in range(5):
    z=7.323+.141*i
    ring(z,.374,.071,'Lamp shade',.458)
    ring(z+.071,.458,.069,'Lamp shade',.374)
ring(7.551,.469,.241,'Light')
for i in range(8):
    a=(i+.5)*pi/4
    b=a+pi/4
    mesh('Lantern glass',[radial(j,.838,z) for j,z in [(a,7.247),(b,7.247),(b,8.168),(a,8.168)]],
         [(0,1,2,3)],glazing)
    rod(radial(a,.842,7.21),radial(a,.842,8.17),.042,trim)
    rod(radial(a,1.081,8.316),radial(a,.2,8.86),.021,'Oxide')
    rod(radial(a,.968,6.196),radial(a,1.312,6.818),.076,'Limewash',.122)
for i in range(18):
    a=(i+.5)*pi/9
    rod(radial(a,1.305,7),radial(a,1.305,7.673),.024,trim)
    for z,r in [(7.299,.016),(7.675,.029)]:
        rod(radial(a,1.305,z),radial(a+pi/9,1.305,z),r,trim if z<7.6 else 'Brass')
lamp('Lantern',axis+Vector((-.62,-.67,7.67)),196,.31,'ffab4b')

# Project each arched opening onto the tapered shaft. The sill and architrave
# stand proud of the glazing to catch the side light.
def arch(theta,z,half,height,depth,tone,glazed=False):
    t=xyz(cos(theta),sin(theta),0)
    points=[(-half,0),(half,0)]+[(half*cos(k*pi/16),height-half+half*sin(k*pi/16))
                               for k in range(17)]
    count=len(points)
    verts=[radial(theta,radius(z+v)+d,z+v)+u*t for d in [-.128,depth] for u,v in points]
    faces=[tuple(reversed(range(count))),tuple(range(count,2*count))]
    for i in range(count):
        j=(i+1)%count
        faces.append((i,j,j+count,i+count))
    mesh('Vault',verts,faces,tone)
    if glazed:
        offset=xyz(sin(theta),-cos(theta),0)*.004
        mesh('Arched pane',[v+offset for v in verts[count:]],[tuple(range(count))],glazing)

for a,z,shade in [(.33,3.412,'Lit room'),(-.29,5.112,'Lamp shade')]:
    arch(a,z-.048,.359,1.022,.068,'Sandstone')
    arch(a,z,.284,.908,.081,trim)
    arch(a,z+.058,.211,.778,.095,shade,True)
    p=radial(a,radius(z)+.102,z)
    n=xyz(sin(a),-cos(a),0)
    t=xyz(cos(a),sin(a),0)
    top=up-n*.082
    rod(p+top*.052,p+top*.842,.021,trim)
    for v in [.31,.619]:
        rod(p+top*v-t*.22,p+top*v+t*.22,.023,trim)
    box(p,(.83,.263,.131),'Limewash',.017,a-yaw)

arch(0,.555,.568,2.34,.117,'Sandstone')
arch(0,.568,.472,2.225,.134,trim)
arch(0,.623,.372,2.057,.146,'Lamp shade')
slab(2.34,-.595,1.453,.751,.064,1.709,trim).rotation_euler.x=-.082
for i in range(7):
    panel=slab(2.028+.104*i,-.608,1.453,.097,.073,1.706,wood)
    panel.rotation_euler.x=-.082
for z in [.89,2.06]:
    d=-.642+.082*(z-1.453)
    slab(2.154,d,z,.401,.039,.058,trim)
    for x in [2.035,2.266]:
        ball(xyz(x,d-.022,z),(.019,.019,.019),'Brass')
for z in [.648,2.29]:
    slab(2.34,.78-radius(z),z,.811,.116,.104,trim)
for a in [-.8,0,.8]:
    rod(xyz(2.34,-.536,2.307),xyz(2.34+.38*sin(a),-.51,2.307+.381*cos(a)),.024,trim)
ball(xyz(2.626,-.682,1.41),(.064,.064,.064),'Brass')
for i in range(4):
    slab(2.34,-1.736+.333*i,.1+.121*i,1.64-i*.084,.511,.235,'Sandstone',.027)
p=xyz(3.069,-.419,2.13)
rod(p-up*.137,p+up*.094,.098,'Strip')
rod(p+up*.094,p+up*.193,.147,trim,.061)
rod(p-up*.171,p-up*.137,.125,trim)
rod(p+up*.121,p+xyz(0,.341,.121),.026,trim)
lamp('Doorway',p+xyz(.028,-.176,0),24,.23)

# Plank landing set slightly across the inlet. Bare rock frames the approach.
group('09  •  Timber landing')
for i in range(43):
    box(jetty(0,i*.225,-.269),(2.06,.217,.142),choose([wood,'Floor',oak]),.015,jetty_angle-yaw)
for x in (-.83,.83):
    box(jetty(x,4.72,-.46),(.19,9.77,.25),wood,.017,jetty_angle-yaw)
for i in range(5):
    box(jetty(0,i*2.28,-.664),(2.26,.224,.189),wood,.014,jetty_angle-yaw)
    for x in (-1.11,1.11):
        p=jetty(x,i*2.28,-1.67)
        rod(p,p+up*2.1,.114,wood,.108,14)
        rod(p+up*.936,p+up*1.075,.127,trim,n=14)
group('10  •  Bollards and hawsers')
surface('Hemp','d8bb86',texture=('9c7238',(5,7,6),.004))
for x in [-1.11,1.11]:
    for i in range(5):
        p=jetty(x,i*2.28,.43)
        rod(p-up*.055,p+up*.024,.12,trim)
        for h in [.08,.128,.175]:
            rod(p-up*h,p-up*(h-.044),.126,'Hemp')
        if i in [0,4]:
            rod(p+up*.024,p+up*.186,.083,'Strip')
            rod(p+up*.186,p+up*.23,.107,trim,.064)
            lamp('Pier',p+up*.14,19,.19)
        if i:
            def rope(t):
                return p.lerp(prev,t)-up*(.106+1.11*t*(1-t))
            for j in range(11):
                rod(rope(j/11),rope((j+1)/11),.028,'Hemp',n=7)
        prev=p
# Hang the life ring from the outer face of the middle bollard.
center=jetty(1.308,4.56,.028)
tangent=-outward
normal=across
rod(jetty(1.11,4.56,.235),jetty(1.394,4.56,.235),.029,trim)
rod(jetty(1.394,4.56,.235),jetty(1.394,4.56,.338),.026,trim)
vertices,faces,colors=[],[],[]
for i in range(48):
    radial_axis=tangent*cos(i*pi/24)+up*sin(i*pi/24)
    for j in range(10):
        v=j*pi/5
        vertices.append(center+radial_axis*(.276+.066*cos(v))+normal*.066*sin(v))
        a=i*10
        b=(i+1)%48*10
        faces.append((a+j,b+j,b+(j+1)%10,a+(j+1)%10))
        colors.append(int(i%12<3))
mesh('Life ring',vertices,faces,['Red ochre','Limewash'],True,colors)


def flagstone(outline,top,bed):
    # Fit the flags edge to edge, with narrow sand joints. The lower
    # part of the flight bears on rock on both sides of the landing.
    centre=sum(outline,Vector())/len(outline)
    rim=[p.lerp(centre,.023) for p in outline]
    n=len(rim)
    vertices=[p+up*h for h in (bed,top) for p in rim]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n
        faces.append((i,j,n+j,n+i))
    bevel(mesh('Landing stone',vertices,faces,'Sandstone'),.021)


edges=[]
for x,d,width,a in [(1.257,-4.43,2.025,jetty_angle),(1.38,-4.03,1.96,-.275),
                    (1.56,-3.596,1.82,-.327),(1.81,-3.188,1.73,-.365),
                    (2.07,-2.769,1.625,-.236),(2.267,-2.381,1.587,-.15),
                    (2.34,-1.955,1.54,0)]:
    edges.append([xyz(x+s*width*cos(a)/2,d+s*width*sin(a)/2,0) for s in (-1,1)])
for j,h in enumerate((-.057,.077,.124,.144,.158,.17)):
    flagstone(edges[j]+edges[j+1][::-1],h,(-.84,-.462,-.194,-.113,-.103,-.101)[j])
# Short spur from the cottage's oak threshold to the bend in the path.
def doorstep(v):
    return [Vector((-1.27+u,-1.7-v,0)) for u in (-.552,.552)]
flagstone(doorstep(.49)[::-1]+doorstep(.876),.144,-.094)
flagstone(doorstep(.876)[::-1]+[e[0] for e in edges[2:5]],.131,-.096)

# Two sloops and a single-sailed dinghy crossing the inlet.
group('10  •  Sailing boats')
surface('Deep keel','1b4154',.31,.24)
surface('Sailcloth','fff3d8',.64,glow=.065)
surface('Canvas','dec397',.66)


def tender():
    """A clinker-built rowing boat on two short painters."""
    # Point the bow out from the piles. The sheer lifts towards both ends.
    x,v=-2.611,5.853
    p=jetty(x,v,-1.333)
    f=Frame('Keeper’s tender',p.dot(xyz(1,0,0)),p.dot(xyz(0,1,0)),p.z,-124.)
    surface('Hull • varnished oak','b56428',.396,texture=('773514',(1.6,3.1,9.),.01))
    surface('Hull • honey rail','e9b451',.39,texture=('bf7533',(1.5,3.,11.),.01))
    surface('Hull • claret','a42922',.413,texture=('7b2419',(2.3,2.1,7.),.011))
    planks='Hull • varnished oak'
    rail='Hull • honey rail'
    red='Hull • claret'
    stations=((-1.656,.362,.411),(-1.358,.491,.367),(-.928,.617,.303),
              (-.371,.683,.291),(.285,.644,.322),(.859,.55,.383),
              (1.286,.404,.477),(1.653,.206,.579),(1.904,.016,.697))

    def strake(station,side):
        u,w,h=station
        return [(u*.859,side*w*.528,-.221),(u*.934,side*w*.77,.023),
                (u*.961,side*w*.877,h-.197),(u*.977,side*w*.932,h-.121),
                (u*.989,side*w*.981,h-.052),(u,side*w,h),
                (u*.994,side*max(.12*w,w-.043),h+.009),
                (u*.978,side*max(.10*w,w*.874-.056),h-.151),
                (u*.924,side*max(.08*w,w*.527-.054),.058)]
    colors=('Deep keel',red,planks,'Pearl',red,rail,planks,planks)
    for j,(a,b) in enumerate(zip(stations,stations[1:])):
        for side in (-1,1):
            A,B=strake(a,side),strake(b,side)
            for k,mat in enumerate(colors):
                q=[A[k],B[k],B[k+1],A[k+1]]
                f.face(q if side<0 else q[::-1],mat)
            f.tube(A[5],B[5],.037,rail,n=6)
            if j:
                f.line([A[-1],A[-2],A[-3]],.021,wood,5)
        f.face([strake(a,1)[0],strake(b,1)[0],
                strake(b,-1)[0],strake(a,-1)[0]],'Deep keel')
        f.face([strake(a,-1)[-1],strake(b,-1)[-1],
                strake(b,1)[-1],strake(a,1)[-1]],'Floor')
    for a,sign in [(stations[0],-1),(stations[-1],1)]:
        A,B=strake(a,-1),strake(a,1)
        for k in range(6):
            q=[A[k],B[k],B[k+1],A[k+1]]
            f.face(q if sign>0 else q[::-1],planks if k<3 else rail)
        for k in (6,7):
            q=[A[k],B[k],B[k+1],A[k+1]]
            f.face(q if sign>0 else q[::-1],planks)
        f.tube(A[5],B[5],.036,rail,n=6)
    for x,w,h in [(-1.187,.87,.219),(-.227,1.157,.197),(.842,.923,.26)]:
        f.box(x,0,h,.266,w,.059,rail)
    for side in (-1,1):
        f.tube((-.922,.23*side,.273),(.893,.139*side,.331),.027,rail,n=6)
        f.beam((.88,.139*side,.331),(1.377,.104*side,.358),.071,.114,planks)
        f.tube((-.473,.673*side,.314),(-.473,.673*side,.416),.024,'Brass',n=6)
    for a,b in [(f.p(-1.511,.372,.398),jetty(-1.11,4.56,.196)),
                (f.p(1.821,.011,.651),jetty(-1.11,6.84,.249))]:
        def line(t):
            return a.lerp(b,t)-up*.936*t*(1-t)
        for j in range(8):
            rod(line(j/8),line((j+1)/8),.021,'Hemp',n=5)
    finish()


tender()


def sailboat(x,d,h,heading,coat,dinghy=False):
    def boat(s,t,z):
        # Longitudinal station, beam and height in units of mast length.
        return xyz(x+h*(s*cos(heading)-t*sin(heading)+z*.051),
                   d+h*(t*cos(heading)+s*sin(heading)), -1.332+h*z)
    # Flared bow, dark waterline and a narrow bright sheer strake.
    def hull(i,j,side):
        u=i/24
        depth,scale=[(-.063,.69),(.072,.95),(.088,.98),(.104,1)][j]
        return boat((u-.5)*.79*scale,.119*(1-u**2)**.73*scale*side,
                    depth+.048*(u-.41)**2+.019*u**5)
    for side in [-1,1]:
        for course,tone in enumerate([coat,'Pearl',wood]):
            grid_mesh('Sheer',24,1,lambda i,j:hull(i,j+course,side),tone)
    for j,tone in enumerate([coat,'Pearl',wood]):
        mesh('Transom',[hull(0,j,-1),hull(0,j+1,-1),hull(0,j+1,1),hull(0,j,1)],[(0,1,2,3)],tone)
    grid_mesh('Deck',24,2,lambda i,j:boat((i/24-.5)*.79,
              .119*(1-(i/24)**2)**.73*(j-1),.104+.048*(i/24-.41)**2+.019*(i/24)**5),oak)
    if not dinghy:
        for z,l,w,k,tone in [(.129,.218,.168,.057,'Pearl'),(.163,.24,.19,.018,oak)]:
            box(boat(-.061,0,z),(l*h,w*h,k*h),tone,.009,heading-yaw)
        for s in [-.122,-.045]:
            for side in [-1,1]:
                ball(boat(s,side*.085,.137),(.017*h,)*3,'Lit room')
    mast=.228 if dinghy else .034
    rod(boat(mast,0,.099),boat(mast,0,1.06),.009*h,wood,.005*h)
    rod(boat(mast,0,.204),boat(-.369,0,.22),.008*h,wood)
    for side in [-1,1]:
        rod(boat(mast,0,.95),boat(.374*side,0,.125),.003*h,'Hemp',n=5)
        if dinghy and side>0: continue
        def sail(i,j):
            u,v=i/12,j/18
            span=(.314 if side==1 else mast+.336)*(1-v)**(.95 if side==1 else .83)
            return boat(mast+side*(.014+span*u),-.066*sin(pi*u)*(1-v),
                (.164 if side==1 else .222)+v*(.679 if side==1 else .758)
                +(.041*u-.018*sin(pi*u))*(1-v))
        grid_mesh('Jib' if side==1 else 'Mainsail',12,18,sail,'Canvas' if side>0 else 'Sailcloth')
        for j in range(3,18,4):
            grid_mesh('Sail seam',12,1,lambda i,k:sail(i,j+.077*k)+xyz(0,-.0023*h,0),'Canvas')
    p=boat(mast,0,1.04)
    mesh('Masthead pennant',[p,p+xyz(-.162,-.02,-.033)*h,boat(mast,0,.97)],[(0,1,2)],'Oxide')
sailboat(-5.05,30.03,2.16,-.21,'Deep keel')
sailboat(5.864,24.874,2.69,.32,'Oxide')
sailboat(10.118,14.167,1.62,pi+.33,'Spruce',dinghy=True)

# Windward ledges, sheltered heather and a few uneven stands of trees.
group('10  •  Outer skerries')
surface('Juniper','788151',.84,texture=('35422c',(1.74,1.63,2.4),.028))
def skerry(cx,depth,span,height,stands):
    def point(u,v):
        x=cx+span*(u+.048*sin(cx+5*v+2*u))
        d=depth+2.21*v+.51*sin(3*u+cx)+.23*cos(11*u-v)
        rise=((1-u*u)*(1-v*v))**.73
        ridge=1+.24*sin(5*u+cx)+.126*cos(11*u+4*v)+.083*sin(16*v-7*u)
        return xyz(x,d,-1.52+height*ridge*rise)
    grid_mesh('Outer skerry',84,42,lambda i,j:point(i/42-1,j/21-1),'Juniper')
    for i in range(76):
        p=point(rand(-1,1),rand(-1,-.34))
        r=rand(.16,.56)
        shelf(p-up*r*.16,r,.38*r,i%5==1)
    for i in range(108):
        p=point(rand(-.95,.95),rand(-.74,.55))
        if p.z>-1.29:
            h=rand(.11,.33)
            tuft(p-up*.055,h,.86*h,39,choose([0,0,0,1]))
    for center,size,count in stands:
        for i in range(count):
            u=rand(center-.155,center+.155)
            v=rand(-.36,.61)
            if abs(u)>.424:
                v=.52*v-.163
            p=point(u,v)
            if p.z<-.916:
                p=point(.847*u,.732*v)
            pine(p-up*.13,size*rand(.47,1.14),rand(1.03,1.42))

skerry(-11.47,31.89,4.58,.886,[(-.51,1.39,4),(-.076,1.85,7),(.29,1.19,5),(.448,1.073,3)])
skerry(.44,33.9,3.68,.708,[(-.08,1.37,6),(-.39,.63,2),(.49,1.11,3)])
skerry(11.56,31.33,4.98,.912,[(-.63,1.23,5),(-.32,2.37,8),(.064,1.04,5),(.55,1.46,4)])

# Carry the bay under a low, hazy pine shore beyond the anchored boats.
# Irregular inlets break up the horizon, even from the high side of a tilt.
def coast(x, s):
    d = 43.3+2.21*sin(.38*x)+.51*cos(.93*x)+.25*sin(2.7*x)+s
    h = 1.32+.41*cos(.67*x-.21*s)+.33*sin(.29*x+s*.31)
    z = -1.64+min(1,max(0,(s+1)*.13))*h+.075*sin(x*3.44+.82*s)
    return xyz(x,d,z-.39*max(0,d-53))

def distant(name, hue):
    m = surface(name,hue,.91)
    nt = m.node_tree
    haze = nt.nodes.new('ShaderNodeEmission')
    for f, phase in moments:
        key(haze.inputs[0],'default_value',color(palettes[phase][7],.83),f)
    fade = nt.nodes.new('ShaderNodeMixShader')
    fade.inputs[0].default_value = .74
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],fade.inputs[1])
    nt.links.new(haze.outputs[0],fade.inputs[2])
    nt.links.new(fade.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return m

grid_mesh('Northern shore',340,54,lambda i,j:coast(i*.23-39.1,j*.39-3),
          distant('Distant outcrops','65735a'))
woods = Batch([distant('Waterside firs '+h,h) for h in ('253531','283c38','42543f')])
rng.seed(453)
for i in range(1580):
    x, s = rand(-37,37), rand(2.7,9.65)
    h = rand(.36,1.02)*(.91+.3*sin(.87*x)+.37*sin(.33*x+.43*s))
    if h<.32: continue
    p = coast(x,s)-up*.1
    # Stagger the whorls on the skyline. A shorter upwind side and
    # irregular tips break up the rows of identical cones in the bay.
    lean=xyz(.132*sin(3.21*i)+.053,.081*cos(.57*i),0)
    span=.27+.063*sin(i*.735)
    for k in range(4):
        foot=.181*k
        top=.54+.153*k
        tip=p+h*(up+lean)*top
        base=[]
        for j in range(8):
            a=j*pi/4+i*1.83+k*.943
            width=span*(1-.171*k)*(1-.235*(j%2)+.13*sin(3*a+k))
            z=foot+.093*(j%2)+.04*sin(5*a)
            base.append(p+h*((up+lean)*z+xyz(width*cos(a),width*sin(a),0)))
        for j in range(8):
            shade=(i+j//2+k)%2 + int(k>=2)
            woods.face([base[j-1],base[j],tip],shade)
woods.flush('Coastal woodland')

# A soft tidal line breaks up the lip of the far terrain. Nest a lighter
# row of exposed granite between the first pines and the dark reflection.
tidal = distant('Silver granite','686e70')
for i in range(217):
    x = i*.34-36.72
    if sin(x*.93)+.75*sin(x*2.47)<-.66: continue
    p = coast(x,rand(.01,1.83))
    size = rand(.24,.72)
    stone = rock(p-up*.04,(size,1.12*size,.31*size))
    stone.data.materials[0] = tidal

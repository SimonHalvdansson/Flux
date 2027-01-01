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


def paddlers():
    """Two sea kayaks on a diagonal through the gap between the skerries."""
    surface('Kayak • apricot','ffc338',.33,texture=('f68014',(2,6,9),.004))
    surface('Kayak • vermilion','fd5638',.34,texture=('bc241a',(2,6,9),.004))
    surface('Kayak • neoprene','24242f',.61)
    surface('Kayak • shell','236b92',.46)
    surface('Kayak • fleece','2a4052',.52)
    surface('Kayak • spray','bce5ea',.41,glow=.044)
    surface('Kayak • face','bb7349',.71)
    black='Kayak • neoprene'
    skin='Kayak • face'
    for x,d,a,side,paint,jacket,top in (
            (4.68,-13.74,145,1,'Kayak • apricot','Kayak • vermilion','Kayak • shell'),
            (.32,-20.96,139,-1,'Kayak • vermilion','Kayak • apricot','Kayak • fleece')):
        f=Frame('Return through the sound',x,d,-1.33,a)
        # A low, flared bow with a pale keel, a black seam around the
        # cockpit and two hatches under criss-crossed deck elastics.
        stations=[(-2.51,.018,.29),(-2.11,.088,.186),(-1.43,.213,.141),
                  (-.87,.291,.132),(-.17,.336,.139),(.41,.33,.152),
                  (1.17,.239,.178),(1.97,.121,.212),(2.56,.011,.328)]
        def section(u,r,h):
            return [(u,r*t,z) for t,z in ((0,-.17),(-.76,-.069),(-1,h-.073),
                                          (-.94,h),(-.62,h+.052),(0,h+.087),
                                          (.62,h+.052),(.94,h),(1,h-.073),(.76,-.069))]
        hull=[section(*row) for row in stations]
        for left,right in zip(hull,hull[1:]):
            for i in range(10):
                j=(i+1)%10
                f.face([left[i],right[i],right[j],left[j]],'Pearl' if i in (0,1,8,9) else paint)
        f.face(hull[0],paint)
        f.face(hull[-1][::-1],paint)
        for u,r,z in ((-1.15,.153,.221),(1.33,.125,.264)):
            f.lump(u,0,z,r*1.19,r,.027,black,n=10,bands=4)
            for s in (-1,1):
                f.tube((u-.22,s*r,z+.028),(u+.22,-s*r,z+.026),.013,'Hemp',n=4)
        f.lump(-.17,0,.232,.508,.273,.089,black,n=12,bands=4)
        f.lump(-.246,0,.446,.17,.225,.285,top,n=9,bands=4)
        f.lump(-.227,0,.528,.187,.239,.221,jacket,n=10,bands=5)
        f.tube((-.226,0,.452),(-.226,0,.502),.215,black,n=10)
        for s in (-1,1):
            f.line([(-.351,s*.134,.565),(-.269,s*.133,.732),(-.147,s*.135,.689)],.046,jacket)
            f.box(-.421,.1*s,.587,.013,.058,.082,'Pearl')
        f.tube((-.18,0,.653),(-.147,0,.798),.074,skin,n=7)
        f.lump(-.13,0,.849,.119,.113,.145,skin,n=10,bands=5)
        f.lump(-.144,0,.949,.132,.129,.09,'Sailcloth',n=10,bands=4)
        f.lump(-.021,0,.932,.116,.127,.018,'Sailcloth')
        f.tube((-1.57,0,.117),(-1.57,0,.566),.018,black)
        f.tube((-1.57,0,.545),(-1.57,0,.655),.049,'Light',n=8)
        f.light('Kayak • stern',(-1.57,0,.663),1.4,.13,'fff4d9')
        # Hands and blades share the tilted shaft. One blade dips just
        # under the water, with a broken stroke of foam behind its tip.
        def shaft(t):
            return .206-.246*t,side*.877*t,.532-.465*t
        f.tube(shaft(-1.03),shaft(1.03),.021,black,n=6)
        for s in (-1,1):
            hand=shaft(s*.369)
            elbow=(-.219 if s>0 else -.066,side*s*.338,.426 if s>0 else .568)
            f.tube((-.23,side*s*.188,.651),elbow,.083,top,.064,7)
            f.tube(elbow,hand,.067,top,.048,7)
            f.lump(*hand,.054,.054,.059,skin)
            uv=[(.738,.017),(.833,.067),(1.066,.103),(1.182,.078),(1.205,.027)]
            for i in range(len(uv)-1):
                f.face([(u+w*q,v,z-.37*w*q) for j,q in ((i,-1),(i+1,-1),(i+1,1),(i,1))
                        for t,w in [uv[j]] for u,v,z in [shaft(s*t)]], 'Sailcloth')
            for i in range(24):
                def eddy(j,outer):
                    t=j/24
                    r=.38+.77*t+.027*sin(t*21)+outer*(.043-.033*t)
                    return (-1.27-3.98*t,s*r,.013+.019*cos(j*1.4+s))
                f.face([eddy(i,0),eddy(i+1,0),eddy(i+1,1),eddy(i,1)],'Kayak • spray')
        for i in range(11):
            a=i*.48
            f.tube((-.241+.206*sin(a),side+.178*cos(a),.012),
                   (-.241+.206*sin(a+.42),side+.178*cos(a+.42),.016),.019,'Foam',n=4)
    finish()


paddlers()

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

# --- The archipelago ----------------------------------------------------------------------------
#
# Miles of water in thirty metres. Everything beyond the sails shrinks towards a low horizon of its own:
# `u` is the place in the frame (metres right of the centre), `v` the height in it. The nearest islands with
# the village and the steamer are modelled. Everything behind them belongs to the painted sky.

from random import Random

import backdrop as bd
import numpy as np
from city_kit import city_parts
from civic import rings

for layer in range(5):
    bpy.data.objects.remove(sc.objects[f'Valley {layer}'])
bd.air(dawn='c0a6b8', day='a5bcd6', evening='b299b2', dusk='74658e', night='26365c')
lens = bd.Lens()
LEVEL, HORIZON, EYE = -1.33, 7.2, 46.
WHITE, FALU, STONE = 'f3ede0', ('9a3022', 'a83a28', '8c2a20'), 'a79c92'
TILES, TARRED = ('9c4b33', '8a4230', 'a65a3e'), '43444a'


def afloat(u, v):
    """A point on the water: x, d, z and the length of a real metre there."""
    d = lens.d+(LEVEL-lens.z)*(focus*lens.c+v*lens.s)/(v*lens.c-focus*lens.s)
    k = lens.scale(d, LEVEL)
    return lens.x+u/k, d, LEVEL, (HORIZON-v)/EYE/k


def tint(name, tone, dark=.72, share=None, *, scale=(2.2,)*3, sky=.1, rough=.86):
    """A mottled colour behind this share of air. Returns the name of the material."""
    name = '%s • %s' % (name, tone)
    if name not in bpy.data.materials:
        surface(name, tone, rough, texture=(dark if isinstance(dark, str) else bd._shade(tone, dark), scale, .02))
        if share is not None:
            bd._fade(material(name), share, sky)
    return name


for i, (tone, glow) in enumerate((('ffc36e', 2.4), ('f29a4a', 1.6), ('', 0.), ('', 0.))):
    pane = surface('Small window %d' % i, ('30373d', '30373d', '3a444c', '262c31')[i], .26, .1, glow=glow)
    if glow:
        pane.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(tone)


# --- The open sea --------------------------------------------------------------------------------

def open_sea():
    """Let the bay run on to a horizon under the sun. Its far part is painted, with the same waves."""
    g = bd._Graph(material('Fjord'))
    end = g.nt.nodes['Material Output'].inputs['Surface']
    at = g.node('NewGeometry').outputs['Position']
    d, x = (g.node('VectorMath', at, axis, operation='DOT_PRODUCT').outputs['Value'] for axis in ((S, C, 0.), (C, -S, 0.)))
    away = g.node('MapRange', d, 39., 73.6, 0., 1., interpolation_type='SMOOTHSTEP').outputs[0]
    scatter = g.node('Emission')
    for frame, phase in moments:
        key(scatter.inputs[0], 'default_value', bd._air(phase, .55), frame)
    body = g.node('MixShader', g.math('MULTIPLY', away, .66), end.links[0].from_socket, scatter.outputs[0])
    # Broken glints on the crests in the direction of the sun.
    ray = g.math('DIVIDE', g.math('MULTIPLY', x, focus/lens.c), g.math('SUBTRACT', d, lens.d))
    side = g.math('DIVIDE', g.math('SUBTRACT', ray, -5.1), g.math('MULTIPLY_ADD', away, -.55, 1.15))
    band = g.math('EXPONENT', g.math('MULTIPLY', g.math('MULTIPLY', side, side), -1.))
    crest = g.node('CombineXYZ', g.math('MULTIPLY', x, 1.1), g.math('MULTIPLY', d, 5.2)).outputs[0]
    crest = g.node('MapRange', g.node('TexNoise', crest, None, 1., 2.5, .55).outputs[0], .47, .63, 0., 1.).outputs[0]
    power = g.daily(dict(evening=2.1, dawn=1.5, dusk=.12, day=0., night=0.))
    gold = g.node('Emission', color('ffc88c'), g.math('MULTIPLY', g.math('MULTIPLY', band, crest), g.math('MULTIPLY', away, power)))
    g.set(end, g.node('AddShader', body.outputs[0], gold.outputs[0]).outputs[0])
    material('Fjord').cycles.emission_sampling = 'NONE'

    def swell(i, j):
        # The waves of water() in landscapes.py. The sheet dips under the edge of the bay and runs on below it.
        x, d = .42*(i-150), 34.+(.1 if j > 40 else .45)*(j-40)
        shear = .54*cos(x*.68+d*.33)+.42*sin(.51*x-.43*d)
        gust = .68+.19*sin(.72*x+.6*d)+.13*sin(.33*x-.78*d)
        z = .023*sin(.39*x+1.64*d+shear)+.012*sin(1.17*x-2.36*d+.81*sin(.48*d))
        z += gust*(.008*sin(1.03*x+6.95*d+2*shear)+.004*sin(2.41*x-13.7*d+cos(x*2)+shear))
        return xyz(x, d, LEVEL+z*(1-.007*d)-.12*min(1., max(0., 51.9-d)))
    grid_mesh('Valley • open sea', 300, 436, swell, 'Fjord')


# --- Islands ---------------------------------------------------------------------------------------

grounds = []


def ground(share, m, bare):
    """Granite that the ice has polished, dark where the waves reach it, with turf and heather higher up."""
    mat = surface('Skerry • %d' % len(grounds), 'b5a79d', .82, texture=('6f635e', (.19/m, .19/m, .55/m), .035))
    grounds.append(mat)
    g = bd._Graph(mat)
    rock_, place = g.bs.inputs['Base Color'].links[0].from_socket, g.node('NewGeometry')
    h = g.math('DIVIDE', g.math('SUBTRACT', g.node('SeparateXYZ', place.outputs['Position']).outputs[2], LEVEL), m)
    flat = g.node('MapRange', g.node('SeparateXYZ', place.outputs['Normal']).outputs[2], .55, .84, 0., 1.).outputs[0]
    patch, joint = g.noise(.085/m, 4.), g.node('TexVoronoi', None, None, .16/m, feature='DISTANCE_TO_EDGE').outputs[0]
    g.set(joint.node.inputs[0], g.node('VectorMath', place.outputs['Position'], (1., .5, .4), operation='MULTIPLY').outputs[0])
    rock_ = g.blend(g.node('MapRange', g.math('ADD', joint, g.math('MULTIPLY', g.noise(.11/m, 2.), .34)), .13, .2, .42, 0.).outputs[0], rock_, color('5c524c'))
    lie = g.math('MULTIPLY_ADD', g.math('SUBTRACT', patch, .5), 17., h)
    dome = g.node('MapRange', g.noise(.052/m, 2.5), .5, .56, 1., .12).outputs[0]
    turf_ = g.math('MULTIPLY', g.math('MULTIPLY', g.node('MapRange', lie, 2.6+bare, 4.4+bare, 0., 1.).outputs[0], flat), dome)
    green = g.blend(g.node('MapRange', g.noise(.16/m, 3.), .36, .64, 0., 1.).outputs[0], color('7f8d46'), color('56622f'))
    tone = g.blend(turf_, rock_, green)
    tide = g.node('MapRange', g.math('MULTIPLY_ADD', patch, 1.6, h), 1.1, 2.2, .82, 0.).outputs[0]
    g.set(g.bs.inputs['Base Color'], g.blend(tide, tone, color('3b3834')))
    return bd._fade(mat, share, .12) if share else mat


class Isle:
    """A low island at (u, v) in the frame, `wide` frame metres across, `deep` scene metres from front to back
    and about `tall` real metres high. `humps` lists further knolls as (s, t, radius, height)."""

    def __init__(self, u, v, wide, deep, tall, seed, share, *, humps=(), bare=0., name='Outer skerry', grid=(72, 24)):
        self.x, self.d, _, self.m = afloat(u, v)
        self.a, self.b = .5*wide/lens.scale(self.d, LEVEL), .5*deep
        self.tall, self.seed, self.humps, self.share = tall, seed, humps, share
        nx, ny = grid
        s, t = np.meshgrid(np.linspace(-1.42, 1.42, nx+1), np.linspace(-1.42, 1.42, ny+1), indexing='ij')
        h = LEVEL+self.m*self.rise(s, t)
        grid_mesh(name, nx, ny, lambda i, j: xyz(self.x+self.a*s[i, j], self.d+self.b*t[i, j], h[i, j]), ground(share, self.m, bare))

    def rim(self, turn):
        """How far the shore lies from the middle in this direction."""
        q = self.seed
        return (1+.13*np.sin(2*turn+q)+.1*np.sin(3*turn-1.7*q)+.08*np.sin(5*turn+2.3*q)+.06*np.sin(8*turn-q)
                +.045*np.sin(13*turn+3*q))

    def rise(self, s, t):
        """Real metres above the water. s runs from left to right, t from the near to the far shore, both -1 to 1."""
        q = self.seed
        body = 1-(s*s+t*t)/self.rim(np.arctan2(t, s))**2
        x, y = self.a*s/self.m, self.b*t/self.m
        rough = .75*bd._noise(x*.034+q, y*.05, 3)+.3*bd._noise(x*.1-q, y*.13, 4)
        z = self.tall*np.maximum(body, 0.)**.55*(1+rough)+.55*bd._noise(x*.21+q, y*.24, 5)+.4*bd._noise(x*.4, y*.42+q, 6)
        for p, e, r, h in self.humps:
            z = z+h*np.exp(-((s-p)**2+(.6*(t-e))**2)/(r*r))*np.clip(3*body, 0, 1)
        return np.where(body > 0, z, 9*body)-.35

    def at(self, s, t, h=0.):
        """x, d, z and the length of a real metre on the ground."""
        return self.x+self.a*s, self.d+self.b*t, LEVEL+self.m*(float(self.rise(np.float64(s), np.float64(t)))+h), self.m

    def on(self, u, t, h=0.):
        """The same for a place in the frame."""
        return self.at((lens.x+u/lens.scale(self.d+self.b*t, LEVEL)-self.x)/self.a, t, h)

    def front(self, u, inwards=0.):
        """The point where the near shore meets the water, or some metres behind it."""
        t = next(k/100 for k in range(-140, 100) if self.on(u, k/100)[2] > LEVEL+.4*self.m)
        x, d, _, m = self.on(u, t+inwards*self.m/self.b)
        return x, d, LEVEL+.55*m, m


def boulders(land_, count, seed_):
    """Loose blocks along the water."""
    stone_ = material(tint('Boulders', 'aa9d92', '6b605a', land_.share, scale=(3., 3., 6.)))
    rng.seed(seed_)
    for _ in range(count):
        a = rand(0, 2*pi)
        r = float(land_.rim(np.float64(a)))*rand(.84, 1.)
        x, d, z, m = land_.at(r*cos(a), r*sin(a))
        size = m*rand(.7, 2.6)
        rock(xyz(x, d, max(z, LEVEL-.02)), (1.23*size, .86*size, .56*size)).data.materials[0] = stone_


class Trees:
    """Spruces, pines and birches of a few clumps each, behind this share of air."""

    needles_ = (('1f2f22', '2b3f2a', '3d5333'), ('22332a', '30463a', '45604a'), ('24321f', '35482a', '4c5f36'))
    crowns = (('2a3d24', '3f5630', '5a7040'), ('2d3f22', '475b2f', '667a42'))
    leaves_ = (('4b6231', '637c3b', '7f954a'), ('53692f', '6d8640', '8b9e52'), ('40592f', '557038', '6f8844'))

    def __init__(self, name, share, sky=.1, sprays=0):
        self.name, self.share, self.sky, self.sprays = name, share, sky, sprays
        self.points, self.faces, self.ids, self.mats, self.soft = [], [], [], [], []

    def tone(self, c):
        name = tint('Leaves %d' % round(100*self.share), c, .78, self.share, scale=(3.,)*3, sky=self.sky)
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def add(self, points, faces, tones, soft=False):
        k = len(self.points)
        self.soft.extend([soft]*len(faces))
        self.points.extend(xyz(*p) for p in points)
        self.faces.extend(tuple(k+i for i in f) for f in faces)
        self.ids.extend(self.tone(c) for c in tones)

    def stem(self, a, b, r, tone):
        (x, d, z), (i, j, k) = a, b
        self.add([(x-r, d, z), (x+r, d-r, z), (x+r, d+r, z), (i, j, k)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], [tone]*3)

    def clump(self, x, d, z, r, h, tones, rng, sides=6, shape=((0., .55), (.34, 1.), (.72, .72)), tip=1.):
        spin, points = rng.uniform(0, 6), []
        for e, g in shape:
            for i in range(sides):
                q, a = r*g*rng.uniform(.8, 1.18), spin+i*2*pi/sides
                points.append((x+q*cos(a), d+q*sin(a), z+h*(e+rng.uniform(-.06, .06))))
        points.append((x, d, z+h*tip))
        faces, shades, n = [], [], len(shape)
        for j in range(n):
            for i in range(sides):
                p, q = j*sides+i, j*sides+(i+1) % sides
                faces.append((p, q, q+sides, p+sides) if j < n-1 else (p, q, n*sides))
                shades.append(tones[min(len(tones)-1, j)])
        self.add(points, faces, shades, True)
        # Sprays of leaves break the outline.
        for _ in range(self.sprays):
            a, e, q = rng.uniform(0, 2*pi), rng.uniform(.02, 1.), r*rng.uniform(.9, 1.2)
            side, size = q*sin(pi*min(.98, .2+.75*e))**.6, .3*r*rng.uniform(.7, 1.4)
            at = x+side*cos(a), d+side*sin(a), z+h*(e*tip+rng.uniform(-.05, .05))
            leaf = [tuple(v+size*rng.uniform(-1, 1) for v in at) for _ in range(3)]
            self.add(leaf, [(0, 1, 2)], [tones[min(len(tones)-1, int(e*len(tones)*rng.uniform(.6, 1.4)))]])

    def spruce(self, at, tall, rng, tiers=8, sides=9):
        x, d, z, m = at
        h, spin, tones = tall*m, rng.uniform(0, 6), rng.choice(self.needles_)
        r, lean = h*rng.uniform(.15, .21), h*rng.uniform(-.04, .04)
        self.stem((x, d, z-.05*h), (x, d, z+.3*h), .02*h, '4a382c')
        for k in range(tiers):
            f = k/tiers
            low, top, size = .06+.88*f, min(1., .06+.88*f+1.7/tiers), r*(1-.93*f**1.1)
            ring = []
            for i in range(sides):
                far_ = 1 if i % 2 else .6
                q, a = size*far_*rng.uniform(.75, 1.2), spin+2.1*k+i*2*pi/sides
                ring.append((x+lean*low+q*cos(a), d+q*sin(a), z+h*(low-.03*far_+rng.uniform(-.02, .02))))
            self.add([*ring, (x+lean*top, d, z+h*top)], [(i, (i+1) % sides, sides) for i in range(sides)],
                     [tones[min(2, max(0, (3*k)//tiers+i % 2))] for i in range(sides)])

    def pine(self, at, tall, rng, clumps=7, sides=6):
        x, d, z, m = at
        h, spin, tones = tall*m, rng.uniform(0, 6), rng.choice(self.crowns)
        lean = h*rng.uniform(-.13, .13)
        self.stem((x, d, z-.05*h), (x+lean, d, z+.95*h), .022*h, '94583c')
        for k in range(clumps):
            f = (k+.5)/clumps
            a, out, size = spin+2.4*k, h*.2*(1-.75*f), h*(.17-.04*f)*rng.uniform(.8, 1.2)
            self.clump(x+lean*(.5+.5*f)+out*cos(a), d+out*sin(a), z+h*(.46+.45*f), size, .72*size, tones, rng, sides,
                       ((0., .6), (.3, 1.), (.75, .6)))

    def birch(self, at, tall, rng, clumps=8, sides=5):
        x, d, z, m = at
        h, spin, tones = tall*m, rng.uniform(0, 6), rng.choice(self.leaves_)
        self.stem((x, d, z-.05*h), (x, d, z+.7*h), .02*h, 'd9d0c2')
        for k in range(clumps):
            f = k/max(1, clumps-1)
            a, out, size = spin+2.4*k, .21*h*(1-f)**.6, h*(.19-.06*f)*rng.uniform(.85, 1.15)
            self.clump(x+out*cos(a), d+out*sin(a), z+h*(.14+.56*f), size, .32*h, tones, rng, sides)

    def bush(self, at, tall, rng):
        x, d, z, m = at
        self.clump(x, d, z-.1*tall*m, tall*m*rng.uniform(.6, 1.1), tall*m, rng.choice(self.leaves_+self.crowns), rng, 5)

    def draw(self):
        ob = mesh(self.name, self.points, self.faces, self.mats, False, self.ids)
        ob.data.polygons.foreach_set('use_smooth', self.soft)
        return ob


# --- Timber houses. p(a, q, h) turns metres to the right, inwards and up into the scene.

def local(at, turn=0., size=1.):
    x, d, z, m = at
    m *= size
    c, s = cos(turn), sin(turn)
    return lambda a, q, h: (x+m*(a*c-q*s), d+m*(a*s+q*c), z+m*h)


def solid(b, p, loops, mat, caps=False):
    """Loft rectangles, each (height, width, depth) or (height, width, depth, right, inwards)."""
    rows = []
    for h, w, l, *off in loops:
        a, q = (*off, 0., 0.)[:2]
        rows.append([p(a+i*w/2, q+j*l/2, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    rings(b, rows, mat, caps)


def turned(b, p, a, q, profile, mat, sides=8, caps=False):
    """Round or many-sided about the upright axis (a, q). The profile lists (height, radius)."""
    rings(b, [[p(a+r*cos((k+.5)*2*pi/sides), q+r*sin((k+.5)*2*pi/sides), h) for k in range(sides)]
              for h, r in profile], mat, caps)


def panel(b, f, u, low, wide, tall, mat, out=.06):
    """An opening on a wall. f(u, h, out) gives the points of that wall."""
    b.face([f(u-wide/2, low, out), f(u+wide/2, low, out), f(u+wide/2, low+tall, out), f(u-wide/2, low+tall, out)], mat)


def skin(b, points, mat, inside):
    """A face that looks away from the point `inside`."""
    p = [Vector(q) for q in points]
    out = (p[1]-p[0]).cross(p[2]-p[0]).dot(p[0]-Vector(inside)) > 0
    b.face(points if out else points[::-1], mat)


def house(b, p, w, l, eave, rise, paint, roof, *, gable=False, panes=(), ends=(), door=None, flue=None, trim=WHITE, foot=-2.5):
    """Painted boards with white corners on a stone footing. With `gable` the ridge runs away from the water.

    panes and ends list the windows of the front and of the right end as (across, up, wide, tall, light)."""
    i, j, mid = w/2, l/2, p(0, 0, eave)
    solid(b, p, [(foot, w+.3, l+.3), (.4, w+.3, l+.3)], STONE, True)
    solid(b, p, [(.4, w, l), (eave, w, l)], paint)
    run, wide = (j, i) if gable else (i, j)
    q = (lambda a, c, h: p(c, a, h)) if gable else p
    drop = .5*rise/wide
    for s in (-1, 1):
        skin(b, [q(s*run, -wide, eave), q(s*run, wide, eave), q(s*run, 0, eave+rise)], paint, mid)
        skin(b, [q(-run-.45, s*(wide+.5), eave-drop), q(run+.45, s*(wide+.5), eave-drop), q(run+.45, 0, eave+rise),
                 q(-run-.45, 0, eave+rise)], roof, mid)
        for e in (-1, 1) if trim else ():
            skin(b, [q(s*(run+.46), e*(wide+.5), eave-drop-.38), q(s*(run+.46), e*(wide+.5), eave-drop+.12),
                     q(s*(run+.46), 0, eave+rise+.12), q(s*(run+.46), 0, eave+rise-.45)], trim, mid)
        if trim:
            solid(b, p, [(.4, .55, .55, s*(i-.17), .17-j), (eave-.1, .55, .55, s*(i-.17), .17-j)], trim)
    if trim and not gable:
        solid(b, p, [(eave-drop-.32, w+.9, .12, 0, -j-.5), (eave-drop+.05, w+.9, .12, 0, -j-.5)], trim)
    front, end = (lambda u, h, out: p(u, -j-out, h)), (lambda u, h, out: p(i+out, u, h))
    for f, openings in ((front, panes), (end, ends)):
        for u, low, wide_, tall_, k in openings:
            if trim:
                panel(b, f, u, low-.25, wide_+.6, tall_+.5, trim, .06)
            panel(b, f, u, low, wide_, tall_, 'Small window %d' % k, .1)
    if door:
        u, tone = door
        panel(b, front, u, .4, 1.7, 2.45, trim or tone, .06)
        panel(b, front, u, .4, 1.15, 2.1, tone, .1)
    if flue is not None:
        solid(b, p, [(eave+.4*rise, 1., .8, *flue), (eave+rise+1.5, 1., .8, *flue)], 'a5573f', True)
        solid(b, p, [(eave+rise+1.5, 1.2, 1., *flue), (eave+rise+1.8, 1.2, 1., *flue)], '6e4338', True)


def boathouse(b, at, turn, rng, size=1.):
    """A net store with its gable and a wide door towards the water."""
    p = local(at, turn, size)
    w = rng.uniform(4.6, 5.6)
    house(b, p, w, 7.4, 2.9, 2.3, rng.choice(FALU), rng.choice((TARRED, TARRED, TILES[1])), gable=True, door=None, foot=-1.5,
          ends=((-1.6, 1.4, .9, 1., rng.choice((1, 2, 3))),))
    front = lambda u, h, out: p(u, -3.7-out, h)
    panel(b, front, 0, .4, 2.7, 2.35, WHITE, .06)
    for s in (-1, 1):
        panel(b, front, s*.62, .4, 1.1, 2.1, ('31443c', '5f2a20', '2f4a5c')[rng.randrange(3)], .1)
    panel(b, front, 0, 3.45, .8, .8, 'Small window %d' % rng.choice((0, 1, 2)), .1)


def cottage_(b, at, turn, rng, *, w=9.5, l=6., eave=3.1, rise=2.9, paint=None, roof=None, lit=.62, size=1., gable=False, door=None):
    p = local(at, turn, size)
    spots = [w*k for k in ((-.33, .33) if w < 8.5 else (-.36, -.17, .3))]
    light = lambda: rng.choice((0, 0, 1)) if rng.random() < lit else rng.choice((2, 3))
    floors = (1.35,) if eave < 4.5 else (1.35, 4.)
    house(b, p, w, l, eave, rise, paint or rng.choice(FALU), roof or rng.choice(TILES), gable=gable,
          panes=[(a, h, 1.05, 1.25, light()) for h in floors for a in spots]+([(0, eave+.7, 1., 1.1, light())] if gable else []),
          ends=[(a, h, .95, 1.2, light()) for h in floors for a in (-1.4, 1.4)]+([] if gable else [(0, eave+.35, .9, 1.05, light())]),
          door=(w*.08, door or rng.choice(('3f5b4c', '6d3527', '33536b'))), flue=(w*.2, .4))
    return p


def jetty_(b, p, a, near, far, wide=1.8, high=1., tone='9c8166'):
    """Planks on piles from q=near on the water to q=far at the shore."""
    solid(b, p, [(high-.25, wide, far-near, a, (near+far)/2), (high, wide, far-near, a, (near+far)/2)], tone, True)
    for k in range(max(2, round((far-near)/4))):
        q = near+.3+k*4.
        for s in (-1, 1):
            solid(b, p, [(-1.4, .28, .28, a+s*wide*.46, q), (high+.35, .28, .28, a+s*wide*.46, q)], '6f5a48', True)


def flag(b, p, a, q, tall=9., base=0., size=2.4):
    """The blue and yellow flag, carried by a light breeze from the left."""
    turned(b, p, a, q, [(base, .13), (base+tall, .07)], WHITE, 4)
    turned(b, p, a, q, [(base+tall, .2), (base+tall+.35, .05)], 'd9a63c', 5, True)
    top = base+tall-.25
    f = lambda u, h, out: p(a+.1+u, q+.25*sin(1.6*u)-out, top-size*.62+h-.12*u)
    for s in (0, 1):
        out = .04*s
        for (u0, u1, h0, h1) in ((((0., 1., 0., 1.)),) if not s else ((.3, .48, 0., 1.), (0., 1., .4, .6))):
            strip = [(u0+(u1-u0)*k/3)*size for k in range(4)]
            for m_, n_ in zip(strip, strip[1:]):
                quad = [f(m_, h0*size*.62, out), f(n_, h0*size*.62, out), f(n_, h1*size*.62, out), f(m_, h1*size*.62, out)]
                b.face(quad, 'e8b93a' if s else '2c5a94')


# --- Boats -------------------------------------------------------------------------------------------

PLAN = ((-.5, -.34), (-.2, -.5), (.18, -.48), (.38, -.28), (.5, 0), (.38, .28), (.18, .48), (-.2, .5), (-.5, .34))


def hull_(b, p, long, beam, sheer, mat, boot='7c3328', inside='c9a877', low=-.5, lift=.55):
    """A hull with a raised bow towards +a."""
    rows = [[p(a*long*s, q*beam*w, h+(sheer*lift*max(0., a+.1)**1.6*2.6 if h > .3 else 0.)) for a, q in PLAN]
            for h, s, w in ((low, .82, .6), (.22, .92, .88), (.24, .92, .89), (sheer, 1., 1.))]
    rings(b, rows[:2], boot, False)
    rings(b, rows[2:], mat, False)
    b.face([(x, d, z-.12*(z-p(0, 0, 0)[2])) for x, d, z in rows[-1]], inside)


def yacht(b, at, turn, rng, long=10., size=1.):
    """At its berth, the sail furled under a cover."""
    p, m = local(at, turn, size), at[3]*size
    hull_(b, p, long, .32*long, 1.15, rng.choice((WHITE, WHITE, 'efe6d2', '27425f', '7d2f28')), rng.choice(('7c3328', '27425f')))
    solid(b, p, [(1.05, .42*long, .2*long, -.02*long), (1.75, .36*long, .16*long, -.03*long)], WHITE, True)
    mast = 1.32*long
    b.tube(p(.08*long, 0, 1.), p(.08*long, 0, mast), .13*m, 'd9cdb8', .08*m, 4)
    b.tube(p(.08*long, 0, 2.5), p(-.36*long, 0, 2.4), .2*m, rng.choice(('2f5f86', '2f5f86', 'e9e0cc', '7b2e2a')), n=4)
    b.tube(p(.08*long, -.1*long, .62*mast), p(.08*long, .1*long, .62*mast), .06*m, 'd9cdb8', n=3)
    for a in (.49, -.48):
        b.tube(p(a*long, 0, 1.4), p(.08*long, 0, mast), .035*m, 'bdb4a6', n=3)


def motorboat(b, at, turn, rng, size=1.):
    p = local(at, turn, size)
    hull_(b, p, 6.6, 2.4, 1.05, rng.choice((WHITE, 'a3683c', WHITE, '3d6b7c')), rng.choice(('27425f', '7c3328')))
    solid(b, p, [(.95, 2.4, 1.7, .4), (2.2, 1.7, 1.5, .1)], rng.choice((WHITE, 'a3683c')), True)
    panel(b, lambda u, h, out: p(.3+u, -.83-out, h), 0, 1.35, 1.4, .55, 'Small window 2')


def racer(b, at, turn, rng, spin=None, heel=.12, size=1.):
    """A sloop under full sail, with a spinnaker for the leg before the wind."""
    x, d, z, m = at
    m *= size
    c, s = cos(turn), sin(turn)
    p = lambda a, q, h: (x+m*(a*c-(q+heel*h)*s), d+m*(a*s+(q+heel*h)*c), z+m*h)
    hull_(b, p, 11., 3.1, 1.2, rng.choice((WHITE, WHITE, '2d4a68', '8a322a', WHITE)))
    b.tube(p(.6, 0, 1.), p(.6, 0, 15.), .11*m, 'd9cdb8', .07*m, 4)

    def sail(tack, head, clew, belly, mat, n=4):
        rows = []
        for k in range(n+1):
            t = k/n
            a, e = [tack[i]+(head[i]-tack[i])*t for i in range(3)], [clew[i]+(head[i]-clew[i])*t**1.15 for i in range(3)]
            bow = belly*sin(pi*(.12+.8*t))
            rows.append([p(*a), p((a[0]+e[0])/2, (a[1]+e[1])/2+bow, (a[2]+e[2])/2), p(*e)])
        for q, r in zip(rows, rows[1:]):
            for i in (0, 1):
                quad = [q[i], q[i+1], r[i+1], r[i]]
                b.face(quad, mat)
                b.face([(x_, d_+.01*m, z_) for x_, d_, z_ in quad[::-1]], mat)
    cloth = tint('Sails', 'fbf5e6', .93, rough=.7)
    sail((.5, 0, 2.), (.5, 0, 14.6), (-4.6, 1.1, 2.1), .5, cloth)
    if spin:
        sail((5.6, -1.6, 3.4), (1., 0, 14.), (2.2, 3.2, 3.2), -1.6, tint('Sails', spin, .9, rough=.7), 6)
    else:
        sail((5.2, 0, 1.6), (.8, 0, 13.), (.2, .9, 1.9), .4, cloth)


def steamer(at, turn, share):
    """One of the white boats of the archipelago, all windows, with a tall ochre funnel."""
    b, p, m = city_parts(), local(at, turn), at[3]
    plan = ((-.5, -.26), (-.4, -.44), (-.1, -.5), (.2, -.48), (.38, -.28), (.5, 0), (.38, .28), (.2, .48), (-.1, .5), (-.4, .44), (-.5, .26))
    long, beam = 37., 7.6

    def ring(h, s, w, sheer=0.):
        return [p(a*long*s, q*beam*w, h+sheer*(2.4*max(0., a-.05)**2*4+.9*max(0., -a-.2)**2*4)) for a, q in plan]
    rings(b, [ring(-.8, .92, .8), ring(.35, .95, .95)], '8a3a2a')
    rings(b, [ring(.35, .951, .951), ring(2.2, .985, 1., .7), ring(2.21, .986, 1.01, .7), ring(2.55, .99, 1.01, .75)], WHITE)
    rings(b, [ring(2.5, .991, 1.014, .75), ring(2.95, 1., 1.014, .8)], '26303a')
    b.face(ring(2.8, .99, .98, .8), 'b08a5c')
    white, wood_, roof_ = 'f6f1e6', '9a5f34', 'cfc6b4'
    # Main deck with its long saloon, the promenade on top of it and the captain's bridge.
    for low, high, w, l, a in ((2.6, 5.3, 25., 6.7, -1.6), (5.6, 8., 15.5, 5., -2.6)):
        solid(b, p, [(low, w, l, a), (high, w, l, a)], white, True)
        solid(b, p, [(high, w+2.2, l+1., a), (high+.28, w+2.2, l+1., a)], roof_, True)
        for s in (-1, 1):
            f = lambda u, h, out: p(a+s*u, -s*(l/2+out), h) if s > 0 else p(a-u, l/2+out, h)
            n = round(w/1.85)
            for k in range(n):
                panel(b, f, (k+.5-n/2)*(w-1.4)/n, low+.95, 1.05, 1.15, 'Small window %d' % (0, 0, 1, 0, 0)[k % 5], .06)
        panel(b, lambda u, h, out: p(a+w/2+out, u, h), 0, low+.9, .7*l, 1.1, 'Small window 0', .06)
    solid(b, p, [(5.6, 3.6, 4.4, 8.), (8.3, 3.4, 4.2, 8.)], wood_, True)
    solid(b, p, [(8.3, 4.4, 5.6, 8.), (8.6, 4.4, 5.6, 8.)], white, True)
    panel(b, lambda u, h, out: p(8.+u, -2.2-out, h), 0, 6.8, 2.8, 1., 'Small window 1')
    panel(b, lambda u, h, out: p(9.8+out, u, h), 0, 6.8, 3.6, 1., 'Small window 1')
    # Rails, funnel, masts, lifeboats and the flag at the stern.
    for low, half, q in ((5.6, 13.4, 3.6), (8.3, 8.6, 2.9)):
        for s in (-1, 1):
            b.tube(p(-1.8-half, s*q, low+1.1), p(-1.8+half, s*q, low+1.1), .055*m, white, n=3)
            for k in range(10):
                a = -1.8-half+2*half*k/9
                b.tube(p(a, s*q, low), p(a, s*q, low+1.1), .045*m, white, n=3)
    turned(b, p, -.6, 0, [(8., 1.12), (13., 1.02)], 'dfa23a', 12)
    turned(b, p, -.6, 0, [(13., 1.1), (14.4, 1.06)], '272a2e', 12, True)
    for a, top in ((12.4, 14.5), (-11.5, 12.5)):
        b.tube(p(a, 0, 3.), p(a-.6, 0, top), .13*m, 'c08a52', .07*m, 5)
        b.tube(p(a-.6, 0, top), p(-.6, 0, 14.4), .03*m, '6f675c', n=3)
    for a in (-7.2, -4.):
        for s in (-1, 1):
            hull_(b, lambda i, j, h: p(a+i, s*2.6+j, 8.7+h), 4.6, 1.5, .9, WHITE, WHITE, 'c9a877', low=0., lift=.2)
    flag(b, p, -18.2, 0, 4.2, 2.8, 2.6)
    b.face([p(17.6, .02, 6.2), p(15.9, .02, 5.7), p(17.5, .02, 5.2)], '2c5a94')
    b.tube(p(17.6, 0, 3.6), p(17.6, 0, 6.4), .06*m, WHITE, n=3)
    b.add([p(-.6, -.05, 14.41)], [], WHITE)
    bd.veil(b, share, sky=.1).draw('Archipelago steamer', 0, 0, 0)
    # Short crests of the bow wave on both sides, and churned water behind the stern.
    rng, vs = Random(2), []
    for k in range(70):
        f = rng.random()**1.4
        a, q = (17.-44.*f, rng.choice((-1, 1))*(1.6+8.*f**.8)) if k % 3 else (-19.-24.*f, rng.uniform(-1.6, 1.6))
        n, w, lean = rng.uniform(.8, 2.4)*(1.2-.6*f), .34*(1.1-.7*f), .19*(q > 0)-.19*(q < 0) if k % 3 else 0.
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, d, z = p(a+i*n, q-i*n*lean+j*w, .3+.0025*k)
            vs.append(xyz(x, d, z))
    mesh('Wake', vs, [tuple(range(i, i+4)) for i in range(0, len(vs), 4)], 'Foam')


# --- The village and its harbour ------------------------------------------------------------------------

def church(b, p):
    """White boards, a shingled roof and a slender spire."""
    white, roof_ = 'f8f4ea', '4d5058'
    house(b, p, 17., 8.4, 5.6, 5.2, white, roof_, trim=None, foot=-5.)
    front = lambda u, h, out: p(u, -4.2-out, h)
    for u in (-3.6, -.4, 2.8, 6.):
        panel(b, front, u, 1.5, 1.3, 3.1, 'Small window %d' % (0, 1, 0, 0)[int(u) % 4])
    # The tower stands at the western gable, on the left.
    a = -10.2
    solid(b, p, [(-5., 5.8, 5.8, a), (.5, 5.8, 5.8, a)], STONE, True)
    solid(b, p, [(.5, 5.4, 5.4, a), (12.4, 5.2, 5.2, a)], white)
    solid(b, p, [(12.4, 6., 6., a), (12.8, 6., 6., a), (14.6, 3.6, 3.6, a)], roof_, True)
    solid(b, p, [(14.6, 3.2, 3.2, a), (17.6, 3.2, 3.2, a)], white)
    solid(b, p, [(17.6, 4., 4., a), (18., 3.6, 3.6, a), (20.5, 1.5, 1.5, a), (28.5, .12, .12, a)], roof_, True)
    turned(b, p, a, 0, [(28.4, .32), (28.9, .32)], 'd9a63c', 6, True)
    solid(b, p, [(28.9, .16, .16, a), (30.6, .16, .16, a)], 'd9a63c', True)
    solid(b, p, [(29.7, .9, .16, a), (29.9, .9, .16, a)], 'd9a63c', True)
    face_ = lambda u, h, out: p(a+u, -2.7-out, h)
    left_ = lambda u, h, out: p(a-2.7-out, -u, h)
    for f in (face_, left_):
        panel(b, f, 0, 8.6, 1.9, 2.4, '3d3f42')
        panel(b, f, 0, 4.2, 1., 2., 'Small window 1')
    panel(b, face_, 0, .6, 1.9, 3., '5a4030')
    panel(b, lambda u, h, out: p(a+u, -1.6-out, h), 0, 15.1, 1.7, 1.9, 'Small window 0')
    panel(b, lambda u, h, out: p(a-1.6-out, -u, h), 0, 15.1, 1.7, 1.9, 'Small window 0')


def lantern_(b, p, a, q, base, tall=4.6):
    """A post on the quay with a small light."""
    turned(b, p, a, q, [(base, .14), (base+tall, .1)], '3f4347', 4)
    turned(b, p, a, q, [(base+tall, .34), (base+tall+.6, .3)], bd._spark('ffc67a', 14.), 6, True)


def village():
    """Boathouses along the shore, cottages above them and the church on the highest rock."""
    rng, share = Random(5), .07
    land_ = Isle(7.9, 4.3, 9.4, 12., 6., 2.1, share, humps=((-.02, .3, .3, 9.), (.62, .1, .22, 5.), (-.62, .1, .25, 3.)), grid=(78, 30))
    b = city_parts()
    church(b, local(land_.on(7.75, .28, .5), .24, 1.))
    for u, t, turn, options in (
            (4.35, -.3, .1, dict(w=9., paint='e9dcc0')), (5.2, -.42, .25, {}), (6.05, -.34, -.1, dict(w=10.5, eave=5.6, paint='e3bd68', roof=TILES[0])),
            (5.55, .02, .2, dict(roof=TARRED)), (6.45, .06, .35, dict(w=8.)), (8.6, -.3, -.2, dict(w=9., paint=WHITE, door='33536b')),
            (9.45, -.2, .1, dict(roof=TARRED)), (10.4, -.28, .3, dict(w=8.)), (9.2, .22, .05, dict(w=8.)),
            (10.1, .2, -.2, dict(w=11., eave=5.4, paint='f0e4cc')), (11.2, .02, .4, {}), (4.9, .3, .3, dict(w=8., roof=TARRED)),
            (7.3, -.42, .15, dict(w=8., paint='d9c08c', roof=TARRED)), (8.0, -.5, -.05, dict(w=9.5))):
        cottage_(b, land_.on(u, t), turn, rng, **options)
    for u, t, tall in ((5.75, -.44, 10.), (8.9, -.34, 9.), (10.75, -.3, 9.)):
        flag(b, local(land_.on(u, t)), 0, 0, tall)
    bd.veil(b, share, sky=.1).draw('Fishing village', 0, 0, 0)
    b = city_parts()
    for u, turn in ((4.15, -.2), (4.62, -.12), (5.1, -.05), (5.56, .02), (6.04, .1), (10.4, .16), (10.9, .26), (11.4, .34)):
        at = land_.front(u, 1.6)
        boathouse(b, at, turn, rng)
        jetty_(b, local(at, turn), .4, -9.5, -3.4, 2.2, .5)
    bd.veil(b, share, sky=.1).draw('Boathouses', 0, 0, 0)
    wood_ = Trees('Coastal woodland', share, sprays=30)
    for u, t, kind, tall in ((4.75, -.18, 'birch', 9), (5.75, -.2, 'birch', 10), (6.75, -.25, 'birch', 9), (7.05, -.05, 'birch', 8), (8.95, -.05, 'birch', 10),
                             (9.85, -.08, 'birch', 9), (10.8, -.1, 'pine', 12), (11.55, -.2, 'pine', 11), (11.9, .1, 'pine', 12), (11.4, .4, 'spruce', 14),
                             (10.7, .45, 'pine', 14), (10.2, .6, 'spruce', 15), (9.7, .55, 'pine', 14), (9.3, .65, 'spruce', 13), (4.1, .1, 'pine', 11),
                             (4.45, .35, 'spruce', 13), (5.3, .5, 'pine', 14), (5.0, .6, 'spruce', 15), (5.9, .5, 'spruce', 14), (6.3, .4, 'pine', 13),
                             (3.8, -.2, 'pine', 9), (12.2, -.1, 'pine', 9)):
        getattr(wood_, kind)(land_.on(u, t), tall*rng.uniform(.9, 1.15), rng)
    for _ in range(70):
        wood_.bush(land_.on(rng.uniform(3.7, 12.1), rng.uniform(-.6, .6)), rng.uniform(.8, 2.4), rng)
    wood_.draw()
    boulders(land_, 46, 73)


def guest_harbour():
    """Sloops side by side at a floating pontoon, their covers on, before the village."""
    rng, share = Random(9), .05
    b = city_parts()
    at, turn = afloat(8.35, 3.42), -.1
    p, m = local(at, turn), at[3]
    solid(b, p, [(-.3, 36., 2.6), (.75, 36., 2.6)], 'ab957c', True)
    for a in (-17., -8.5, 0., 8.5, 17.):
        turned(b, p, a, 1.5, [(-1.5, .2), (2.6, .2)], '5b5148', 5, True)
    # A gangway to the quay on the shore, where the harbour master has his hut.
    solid(b, p, [(.8, 1.8, 13., 2., 7.5), (1.05, 1.8, 13., 2., 7.5)], 'a08a70', True)
    solid(b, p, [(-2., 30., 6., 3., 16.), (1.5, 30., 6., 3., 16.)], STONE, True)
    house(b, local(tuple([*p(8., 16., 1.1), m])), 4., 3.6, 2.6, 1.6, 'e3bd68', TARRED, panes=((-.9, 1.3, .9, 1., 0),), door=(.9, '2f4a5c'), foot=-.5)
    for a in (-6., 4., 15.):
        lantern_(b, p, a, 13.6, 1.5)
    for a in (-17.4, 0., 17.4):
        lantern_(b, p, a, .9, .7, 2.6)
    for k in range(9):
        a = -15.4+3.85*k
        if k not in (3,):
            q, i, _ = p(a+rng.uniform(-.2, .2), -7.1, 0)
            yacht(b, (q, i, LEVEL, m), turn+pi/2+rng.uniform(-.03, .03), rng, rng.uniform(9.2, 12.4))
        if k in (0, 2, 5, 6, 8):
            q, i, _ = p(a, 6.3, 0)
            (motorboat if k in (2, 6) else yacht)(b, (q, i, LEVEL, m), turn-pi/2, rng)
    for k, tone in enumerate(('c9402f', 'e8b93a', '2c5a94', WHITE)):
        lantern = p(-12.+7.*k, 14.5, 1.5)
        b.tube(lantern, p(-12.+7.*k, 14.5, 8.), .07*m, WHITE, n=4)
        b.face([p(-12.+7.*k, 14.4, 7.8), p(-12.+7.*k, 14.4, 6.6), p(-9.9+7.*k, 14.4, 6.5), p(-9.9+7.*k, 14.4, 7.7)], tone)
    bd.veil(b, share, sky=.1).draw('Guest harbour', 0, 0, 0)
    lamp('Harbour light', xyz(*p(-6., 12.4, 5.8)), 12., .3*m, 'ffb566')
    lamp('Harbour light', xyz(*p(15., 12.4, 5.8)), 12., .3*m, 'ffb566')


def near_island():
    """Pines on bare rock, a croft with its own boathouses and a day beacon on the point."""
    rng, share = Random(14), .05
    land_ = Isle(-10.9, 3.95, 9.6, 10.5, 6., 4.4, share, humps=((-.35, .2, .34, 6.), (.24, .24, .2, 3.)), grid=(78, 28))
    b = city_parts()
    for u, turn in ((-9.1, -.12), (-8.62, -.02), (-14., -.3)):
        at = land_.front(u, 1.6)
        boathouse(b, at, turn, rng)
        jetty_(b, local(at, turn), .4, -10.5, -3.4, 2.2, .5)
    cottage_(b, land_.on(-9.3, -.2), .3, rng, w=10., lit=1.)
    cottage_(b, land_.on(-8.55, .06), .1, rng, w=6.5, l=4.5, eave=2.6, rise=2., roof=TARRED)
    cottage_(b, land_.on(-10.4, -.34), .5, rng, w=7., l=5., eave=2.7, rise=2.1, roof=TARRED, lit=.3)
    flag(b, local(land_.on(-8.85, -.3)), 0, 0, 10.)
    p = local(land_.on(-6.95, .02), .3)
    # The beacon: a slatted red pyramid with a white barrel on top.
    for k in range(7):
        r, q = 2.7-.32*k, 2.7-.32*(k+.62)
        solid(b, p, [(1.3*k, 2*r, 2*r), (1.3*k+.85, 2*q, 2*q)], FALU[1] if k != 3 else WHITE, True)
    solid(b, p, [(-1., .5, .5), (10.4, .4, .4)], '6b3a2e')
    turned(b, p, 0, 0, [(10.4, .9), (12.1, .9)], WHITE, 8, True)
    q, i, z, m = afloat(-7.15, 3.35)
    motorboat(b, (q, i, z, m), 2.7, rng, 1.1)
    bd.veil(b, share, sky=.1).draw('Croft on the skerry', 0, 0, 0)
    wood_ = Trees('Coastal woodland', share, sprays=30)
    for i in range(150):
        u, t = rng.uniform(-15.6, -7.4), rng.uniform(-.5, .8)
        grove = .9*sin(1.9*u+2.)+.7*sin(3.1*u-3.*t)+1.5*t
        if grove < .5 or (u > -11.2 and t < .22) or land_.m*2.4 > land_.on(u, t)[2]-LEVEL:
            continue
        getattr(wood_, rng.choice(('pine', 'pine', 'spruce', 'spruce', 'spruce')))(land_.on(u, t), rng.uniform(8., 14.), rng)
    for u, t, kind, tall in ((-9.75, -.3, 'birch', 9), (-9.85, -.05, 'birch', 10), (-8.95, .12, 'birch', 9), (-8.15, .2, 'pine', 10), (-10.9, -.2, 'birch', 9)):
        getattr(wood_, kind)(land_.on(u, t), tall, rng)
    for _ in range(60):
        wood_.bush(land_.on(rng.uniform(-14.5, -7.4), rng.uniform(-.6, .4)), rng.uniform(.8, 2.2), rng)
    wood_.draw()
    boulders(land_, 46, 72)
    x, d, z, m = land_.on(-9.3, -.2)
    lamp('Croft light', xyz(*local((x, d, z, m), .3)(1., -4., 2.4)), 9., .25*m, 'ffb566')


def spar_buoys():
    """Red and green spars mark the fairway past the village."""
    b = city_parts()
    for u, v, tone, glow in ((-3.95, 3.72, '2f7a4f', '5fe08a'), (-.15, 3.62, 'c03a2c', 'ff5a3c'), (-4.05, 4.42, '2f7a4f', '5fe08a'), (.55, 4.72, 'c03a2c', 'ff5a3c'),
                             (3.35, 3.4, 'c03a2c', 'ff5a3c'), (13.1, 3.5, '2f7a4f', '5fe08a')):
        at = afloat(u, v)
        p, m = local(at), at[3]
        b.tube(p(0, 0, -1.), p(.5, 0, 5.2), .34*m, tone, .24*m, 6)
        b.tube(p(.2, 0, 1.8), p(.29, 0, 2.8), .35*m, WHITE, .33*m, 6)
        turned(b, p, .52, 0, [(5.2, .3), (5.9, .3)], bd._spark(glow, 9.), 5, True)
    bd.veil(b, .05, sky=.1).draw('Spar buoys', 0, 0, 0)


def eastern_farm():
    """A farm on the next island, seen in landscape."""
    rng, share = Random(19), .1
    land_ = Isle(17.2, 4.42, 5.6, 7.5, 7., 1.3, share, humps=((.3, .2, .3, 4.),), grid=(64, 26))
    b = city_parts()
    cottage_(b, land_.on(16.4, -.25), .2, rng, w=11., eave=5.2, paint='f0e4cc', lit=1.)
    house(b, local(land_.on(17.7, -.05), -.25), 15., 8., 4.2, 4.6, FALU[0], TILES[1], panes=((-4.5, 1.6, 1.2, 1.2, 3), (4.5, 1.6, 1.2, 1.2, 2)), door=(0., WHITE))
    cottage_(b, land_.on(15.6, -.1), .4, rng, w=7., l=5., eave=2.7, rise=2.1)
    flag(b, local(land_.on(16.95, -.35)), 0, 0, 10.)
    boathouse(b, land_.front(15.5, 1.6), -.2, rng)
    boulders(land_, 34, 71)
    bd.veil(b, share, sky=.1).draw('Farm on the island', 0, 0, 0)
    wood_ = Trees('Coastal woodland', share, sprays=30)
    for i in range(110):
        u, t = rng.uniform(14.4, 20.4), rng.uniform(-.2, .8)
        if (u < 18.1 and t < .28) or land_.m*2.4 > land_.on(u, t)[2]-LEVEL or sin(2.3*u)+sin(4.*t+u) < -.7:
            continue
        getattr(wood_, rng.choice(('pine', 'spruce', 'spruce')))(land_.on(u, t), rng.uniform(8., 14.), rng)
    for u, t in ((16., -.3), (16.95, -.1), (15.9, .1), (18.5, -.2)):
        wood_.birch(land_.on(u, t), rng.uniform(8., 10.), rng)
    wood_.draw()


def outer_islands():
    """More of the same behind it, in four planes that grow paler towards the horizon."""
    rng = Random(21)
    for u, v, wide, deep, tall, seed, share, woods_, cabins in (
            (.9, 5.55, 3.7, 3.6, 7., 1.2, .24, 55, 2), (-14.6, 5.6, 4.4, 3.6, 8., 3.1, .24, 70, 2), (14.4, 5.5, 4.6, 3.6, 8., 5.3, .24, 70, 2),
            (-7.6, 6.02, 3.4, 2.4, 9., 2.2, .38, 70, 1), (4.9, 6.06, 3.6, 2.4, 9., 6.1, .38, 75, 2), (11., 6.0, 4., 2.4, 9., .4, .38, 80, 2),
            (-18.4, 6.05, 4.2, 2.4, 9., 7.7, .38, 80, 1), (18.6, 6.1, 4.4, 2.4, 9., 8.4, .38, 80, 1),
            (-2.3, 6.5, 2.5, 1.5, 9., 3.9, .52, 60, 1), (2.6, 6.56, 3.4, 1.5, 10., 5.9, .52, 70, 1), (8.2, 6.52, 3.4, 1.5, 10., 1.9, .52, 70, 1),
            (-10.6, 6.55, 4., 1.5, 10., 9.2, .52, 80, 1), (14.4, 6.6, 5., 1.5, 10., 2.8, .52, 90, 1), (-15.6, 6.62, 4.6, 1.5, 10., 6.6, .52, 90, 1)):
        land_ = Isle(u, v, wide, deep, tall, seed, share, name='Valley • island', grid=(round(24*wide), 24))
        wood_ = Trees('Valley • wood', share, .2)
        for _ in range(woods_):
            for _ in range(20):
                s, t = rng.gauss(0, .42), rng.gauss(.12, .36)
                x, d, z, m = land_.at(s, t)
                if z-LEVEL > 3.4*m and sin(6.*s+seed)+sin(4.*t-3.*s+seed) > -1.:
                    break
            else:
                continue
            if rng.random() < .55:
                wood_.spruce((x, d, z, m), rng.uniform(9., 16.), rng, 5, 7)
            else:
                wood_.pine((x, d, z, m), rng.uniform(9., 14.), rng, 3, 5)
        wood_.draw()
        b = city_parts()
        for k in range(cabins):
            cottage_(b, land_.at((-.45, .3)[k]+rng.uniform(-.1, .1), -.5), rng.uniform(-.3, .3), rng, w=10., lit=1., size=1.15)
        bd.veil(b, share, sky=.2).draw('Valley • cabins', 0, 0, 0)
    for u, v, wide, seed, share in ((-3.3, 5.74, 1.2, 11., .28), (-4.15, 6.3, .7, 1., .4), (-6.1, 6.62, 1.1, 2., .5), (-.3, 6.78, 1.6, 3., .6), (5.6, 6.84, 2.2, 4., .6), (-3.6, 6.9, 1.1, 5., .64),
                                    (-7.9, 6.88, 1.8, 6., .62), (11.4, 6.86, 2.4, 7., .62), (-13.2, 6.88, 2.6, 8., .62), (16.8, 6.88, 2.4, 9., .62), (-18., 6.86, 2., 10., .62)):
        Isle(u, v, wide, .9, 5., seed, share, name='Valley • skerry', grid=(round(30*wide), 12), bare=6.)


def second_light():
    """A small lighthouse on a bare rock far out."""
    share = .3
    land_ = Isle(-7.55, 5.62, 1.5, 2.2, 5., 2.6, share, name='Valley • skerry', grid=(56, 20), bare=4.)
    b, p = city_parts(), local(land_.at(.1, 0), 0., 1.)
    turned(b, p, 0, 0, [(-1.5, 3.1), (0., 2.9), (6., 2.45)], WHITE, 10)
    turned(b, p, 0, 0, [(6., 2.45), (11., 2.1)], 'b8392a', 10)
    turned(b, p, 0, 0, [(11., 2.1), (17., 1.75)], WHITE, 10)
    turned(b, p, 0, 0, [(17., 2.6), (17.7, 2.6)], '3a3436', 10, True)
    turned(b, p, 0, 0, [(17.7, 1.5), (20.2, 1.5)], bd._spark('ffe2a0', 26.), 10)
    turned(b, p, 0, 0, [(20.2, 1.9), (21.6, 1.2), (22.8, .1)], 'b8392a', 10)
    house(b, local(land_.at(-.42, -.1), .2, 1.1), 8., 5., 2.8, 2.2, FALU[1], TARRED, panes=((-2.2, 1.2, 1.1, 1.2, 0), (2., 1.2, 1.1, 1.2, 1)), door=(0, WHITE))
    bd.veil(b, share, sky=.2).draw('Valley • outer light', 0, 0, 0)


def race():
    """A fleet of sloops that has just rounded its mark in the path of the sun."""
    rng = Random(33)
    b = city_parts()
    for u, v, turn, spin in ((-6.55, 4.92, 2.75, None), (-5.85, 5.04, 2.8, None), (-5.2, 5.2, 2.85, None), (-4.55, 5.06, 2.75, None),
                             (-4.1, 5.36, .25, 'c8452f'), (-5.55, 5.5, .3, 'e6b43c'), (-6.35, 5.42, .3, '3a6fa0'), (-4.85, 5.66, .3, 'd9e0e4')):
        racer(b, afloat(u, v), turn, rng, spin)
    bd.veil(b, .2, sky=.2).draw('Valley • regatta', 0, 0, 0)


def water_tower(h):
    """A concrete mushroom of the sixties."""
    b, p = city_parts(), local((0., 0., 0., h/40.))
    turned(b, p, 0, 0, [(-3., 3.6), (22., 3.), (24., 3.4), (31., 11.), (35., 11.6), (35.6, 11.)], 'd9d0c4', 14)
    turned(b, p, 0, 0, [(35.6, 11.), (37., 2.), (40., 1.6)], '9a9c9e', 14, True)
    for k in range(0, 14, 2):
        a = k*2*pi/14
        b.block(*p(11.4*cos(a), 11.4*sin(a), 34.), .03*h, .03*h, .02*h, bd._spark('ffc67a', 10.))
    b.block(*p(0, 0, 40.6), .035*h, .035*h, .035*h, bd._spark('ff4a32', 22.))
    return b


def mainland():
    """A low line of forest on both sides of the sun, with a water tower and a mast."""
    foot = .5-7.1/lens.rise
    bd.hills('mainland far', ((-31, .72), (-22, .9), (-15, .78), (-11.6, .5), (-9.6, .1), (-9., -.3), (.2, -.3), (1.1, .1), (3.4, .42), (7., .5), (10.6, .74), (14., .86),
                              (20., .78), (31., .95)), 88., foot, haze=.76, sky=.5, canopy=.04, woods=('4c5f56', '5e6f5a'), skirt=0, seed=9)
    far_ = bd.hills('mainland', ((-31, .4), (-24, .55), (-18, .36), (-14, .46), (-11, .34), (-9.4, .2), (-8.2, -.02), (-7.5, -.3), (3., -.3), (4.2, .02), (5.6, .2),
                                 (7.4, .26), (9.6, .44), (12., .34), (15., .5), (19., .38), (24., .55), (31., .45)), 82., foot, haze=.56, sky=.25, canopy=.05,
                    woods=('34493c', '4a5d44'), skirt=0, seed=4)
    # Spruce tips along the skyline and the lamps of a town at the water's edge.
    rng, wood_ = Random(3), Trees('Valley • forest line', .52, .25)
    for _ in range(900):
        u = rng.uniform(-24., 24.)
        if -8.6 < u < 4.6:
            continue
        x, d, z = far_.crest(u)
        wood_.spruce((x, d-.2, z-.12, .02), rng.uniform(7., 19.), rng, 2, 5)
    wood_.draw()
    b = city_parts()
    for _ in range(58):
        u = rng.gauss(*rng.choice(((9.2, 1.5), (13.5, 2.), (-12.5, 1.6), (-19., 1.5))))
        if -9. < u < 5.:
            continue
        x, z = lens.at(u, foot-(.03+.12*rng.random()**2)/lens.rise, 80.)
        b.block(x, 80., z, .11, .05, .1, 'e9ddca' if rng.random() < .6 else bd._spark(rng.choice(('ffc67a', 'ffe2b0', 'ffb060')), 16.))
    bd.veil(b, .5, sky=.25).draw('Valley • town lights', 0, 0, 0)
    bd.put(water_tower(1.75), 'water tower', *far_.crest(9.9), haze=.42, sky=.25, paint=True)
    x, d, z = far_.crest(-10.6)
    b, h = city_parts(), 1.9
    for k in range(6):
        b.tube((0, 0, h*k/6), (0, 0, h*(k+1)/6), .022, ('b8392a', 'e6ddd0')[k % 2], n=4)
    for k in (3, 6):
        b.block(0, -.03, h*k/6, .07, .07, .07, bd._spark('ff4a32', 22.))
    bd.put(b, 'mast', x, d, z-.1, haze=.4, sky=.3, paint=True)


open_sea()
group('10  •  Fishing village')
village()
guest_harbour()
near_island()
eastern_farm()
spar_buoys()
group('10  •  Steamer')
steamer(afloat(-1.75, 4.25), .16, .06)
group('10  •  Outer islands')
outer_islands()
second_light()
race()
group('08  •  Mainland')
mainland()

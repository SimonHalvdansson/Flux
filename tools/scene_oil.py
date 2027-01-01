"""North Sea platform seen past a rocky headland. Loaded from landscapes.py.

The rig and support boats stay at one scale in both camera views.
"""
from math import radians
from random import Random
import bpy
import backdrop as bd
from city_kit import city_parts
from civic import lathe, rings
from hillside import aim_camera, color, key, lift, moments, pitch, solar_position
from model_layers import oil_water_marks

wide = 'wide' in args
distance, target, horizon = (191.,4.44,37.) if wide else (201.,4.34,43.)
# Leave space beside the crane for the suspended winch in the wide view.
sightline = 1.51 if wide else 0.
elevation = 14.
tilt = radians(elevation)
aim_camera(xyz(sightline,-distance*cos(tilt),target+distance*sin(tilt)),elevation,distance+87)
sea = -1.44
# The sea of the model ends at `horizon`. The section 'Offing' paints the same water on behind it
# up to a farther skyline, with a coast of its own in place of the plain ridge.
edge_depth = distance+horizon*cos(tilt)-(sea-target)*sin(tilt)
offing = horizon+(7.9 if wide else 8.3)
lens = bd.Lens()
skyline = lens.see(0.,offing,sea)[1]
bpy.data.objects.remove(sc.objects['Valley 0'])
# Carry the low sun up to the new waterline, keeping the glow clear of the coast.
sun_z = solar_position('evening')[1]
raise_by = (.5-skyline)*lens.rise+.84-(sun_z-3.76*cos(pitch)-lift)
sc.objects['Afterglow'].delta_location.z = raise_by*(1+79/focus)/cos(pitch)
surface('Ochre jacket', 'ffb626', .53, .13, ('b77512', (6, 6, 1.4), .012))
surface('Lifting gear', 'ffc743', .4, .17, ('df8212', (8, 8, 2), .006))
surface('Vermilion', 'cf3b1b', .42, .19, ('832719', (5, 4, .8), .011))
surface('Salt line', '79422e', .65, .18, ('282832', (5, 4, 11), .031))
surface('Catwalk', '303947', .41, .37, ('191e29', (3, 3, 2), .008))
surface('Marine enamel', 'e1d7bc', .53, .12, ('a6a193', (7, 7, 1.4), .008))
surface('Stainless', 'e6d8c0', .31, .68, ('a1a4a8', (7, 7, 2), .006))
surface('Workroom', 'ffae5e', glow=4.6)
surface('Rescue orange', 'ff6b11', .37, .06)
surface('Red beacon', 'ff2407', glow=20)
surface('Deck lamp', 'ffba5f', glow=42)
foam=surface('Whitewater','f0fcff',.61,texture=('89b5c2',(10,12,6),.013),glow=.055)
graph=foam.node_tree
fade=graph.nodes.new('ShaderNodeAttribute')
fade.attribute_name='Foam coverage'
graph.links.new(fade.outputs['Fac'],graph.nodes.get('Principled BSDF').inputs['Alpha'])


def foam_strip(name,length,width,point,weight):
    # These shallow ribbons break at the surface. Their underside should
    # never cast opaque shadows or dark reflections on the water.
    strip=grid_mesh(name,length,width,point,'Whitewater')
    strip.visible_shadow=False
    strip.visible_glossy=False
    alpha=strip.data.attributes.new('Foam coverage','FLOAT','POINT')
    alpha.data.foreach_set('value',[weight(i/length,j/width) for i in range(length+1) for j in range(width+1)])


gold, yellow, red, steel = 'Ochre jacket', 'Lifting gear', 'Vermilion', 'Catwalk'
silver, enamel = 'Stainless', 'Marine enamel'
group('09  •  North Sea')
water(sea,near=-134,far=horizon,setback=distance-focus+10)

# A wind from the left breaks the crests into blue-white flecks. Use
# the height of the rendered swell so the marks track its reflection.
def breaking_sea():
    g = bd._Graph(material('Fjord'))
    point = g.node('NewGeometry').outputs['Position']
    h = g.node('SeparateXYZ',point).outputs['Z']
    across = g.node('VectorMath',point,(.78,3.9,.6),operation='MULTIPLY').outputs[0]
    gust = g.node('TexNoise',across,None,1.76,2.85,.52).outputs[0]
    tops = g.node('MapRange',h,sea+.013,sea+.055,0.,.61).outputs[0]
    foam = g.node('MapRange',g.math('ADD',tops,gust),.914,1.17,0.,.91).outputs[0]
    tint = g.bs.inputs['Base Color']
    g.set(tint,g.node('MixRGB',foam,tint.links[0].from_socket,color('d4ebe7')).outputs[0])
    g.set(g.bs.inputs['Roughness'],g.node('MapRange',foam,0.,1.,.1,.61).outputs[0])
    g.set(g.bs.inputs['Metallic'],g.node('MapRange',foam,0.,1.,.53,0.).outputs[0])


breaking_sea()

# At this shallow grazing angle the horizon reflects well into the foreground.
# This soft strip is visible to reflection rays alone.
glint = surface('Horizon reflection', 'ffb876', glow=1)
strength = glint.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
# Fall off across the solar path, preserving the blue troughs on either side.
nt=glint.node_tree
mask=nt.nodes.new('ShaderNodeAttribute')
mask.attribute_name='Sun falloff'
mix=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(mask.outputs['Fac'],mix.inputs[0])
nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
reflection=grid_mesh('Sun on swell',32,1,lambda i,j:xyz((i-16)*.117,horizon+1,sea+j*130),glint)
reflection.visible_shadow=False
reflection.visible_diffuse=False
falloff=reflection.data.attributes.new('Sun falloff','FLOAT','POINT')
falloff.data.foreach_set('value',[exp(-((i-16)/5.7)**2) for i in range(33) for j in range(2)])
reflection.visible_camera = False
reflection.visible_glossy = True
for frame,phase in moments:
    key(reflection, 'location', xyz(sightline+solar_position(phase)[0]*edge_depth/focus,0,0), frame)
    key(reflection, 'hide_render', phase in ('day','night'), frame)
    key(strength,'default_value',dict(evening=5,day=.5,dawn=3,dusk=.6,night=.02)[phase],frame)

# Rotate the structure slightly so the jacket and the working decks have visible depth.
angle = .31
def at(x, y, z):
    return xyz(x*cos(angle)-y*sin(angle), y*cos(angle)+x*sin(angle), z)

def block(x, y, z, w, l, h, mat, b=.0):
    return box(at(x,y,z), (w,l,h), mat, b, angle-yaw)

def tube(x, y, z, h, r, mat):
    rod(at(x,y,z), at(x,y,z+h), r, mat, n=24)

def handrail(a,b,count,h=.25):
    for i in range(count+1):
        p = a.lerp(b, i/count)
        rod(p,p+up*h,.014,yellow,n=6)
    for f in (.48,1):
        rod(a+up*h*f,b+up*h*f,.012,yellow,n=6)

def circling_foam(p):
    # Water piles up on the windward side and breaks into shorter arcs in the lee.
    for i in range(13):
        phase = i*2.4
        span = rand(.29,1.82)
        radius = rand(.465,.843)
        def arc(u,v):
            a = phase-u*span/16
            thickness = (.068+.044*sin(17*a))*sin(pi*u/16)
            r = radius+.039*sin(7*a)+thickness*v
            h=(.041-.045*abs(v-1))+.027*sin(27*a)+.021*cos(13*a)
            return p+xyz(r*cos(a),r*sin(a),h)
        foam_strip('Current around jacket',16,2,arc,lambda t,u:.95*sin(pi*t)*sin(pi*u))

# Main jacket, splash-zone sleeves, tie beams and diagonal compression members.
legs = [(-3.24,-1.96),(3.24,-1.96),(3.24,1.96),(-3.24,1.96)]
for i,(x,y) in enumerate(legs):
    u,v = legs[(i+1)%4]
    tube(x,y,sea-.32,4.42,.475,gold)
    tube(x,y,sea-.29,.76,.486,'Salt line')
    for bottom,top in [(-.947,2.25),(2.25,-.947)]:
        rod(at(x,y,bottom),at(u,v,top),.142,gold,n=14)
    rod(at(x,y,-.98),at(u,v,-.98),.079,'Salt line')
    for sign in (-1,1):
        rod(at(x,y,.65), at(x+sign*1.27,y,2.44),.107,gold)

group('10  •  Fender sleeves and splash zone')
for i,(x,y) in enumerate(legs):
    circling_foam(at(x,y,sea))
    # Horizontal weld seams, a weathered lower collar and marine growth.
    for h,r,w,mat in [(-1.3,.499,.16,steel),(-1.04,.51,.1,'Salt line'),
                      (-.95,.5,.056,gold),(.38,.481,.035,yellow),(1.98,.495,.07,gold)]:
        tube(x,y,h,w,r,mat)
    for j in range(3):
        a = x-.23+j*.23
        tube(a,y+.59,sea-.17,3.92,.079,'Salt line')
        tube(a,y+.59,.36,1.9,.079,steel)
    if y > 0:
        continue
    # Landing ladder, paired rubber fenders and a grated step.
    sign = -1 if x < 0 else 1
    block(x+sign*.64, y, -.7, .61, .94, .083, steel)
    for dx in (.54,.77):
        tube(x+sign*dx,y-.4,-.77,3.18,.029,yellow)
        tube(x+sign*.988,y+(dx-.65)*4,sea-.12,1.72,.081,steel)
        rod(at(x+sign*.94,y+(dx-.65)*4,.13),at(x,y,.48),.043,gold)
    for step in range(21):
        h=-.62+step*.142
        rod(at(x+sign*.54,y-.4,h),at(x+sign*.77,y-.4,h),.018,steel,n=6)
    # Lower landing struts and vertical risers descend beneath the surface.
    for j in range(3):
        d=y+.72-.351*j
        tube(x-sign*.727,d,sea-.31,1.152,.046,'Salt line')
        rod(at(x,d,-.417),at(x-sign*.727,d,-.599),.053,steel)
        rod(at(x-sign*.615,d,-.568),at(x,d,sea),.032,steel)
    lamp('Landing light',at(x-sign*.732,y-.11,-.356),9.8,.17,'ffc17a')

# Deep girder deck, lower production floor and upper equipment mezzanine.
group('09  •  Platform')
for z,w,l in [(2.52,10.98,5.91),(3.41,10.52,5.54)]:
    block(0,0,z,w,l,.21,gold,.022)
    block(0,0,z+.114,w+.04,l+.04,.044,steel)
    for j in range(-7,8):
        block(j*.702,0,z-.173,.112,l-.025,.188,steel)
    for y in (-2.27,0,2.27):
        block(0,y,z-.18,w,.18,.22,gold)
for x in (-3.2,-.3,2.8):
    block(x,.1,3.03,2.43,3.11,.69,steel)
group('10  •  Service gantries')
for j in range(-6,7):
    for y in (-2.55,2.55):
        block(.8*j,y,2.97,.115,.115,.74,gold)
        if j%2:
            for sign in (-1,1):
                rod(at(.8*j,y,2.66), at(.8*(j+sign),y,3.29), .038,gold,n=8)
for j in range(4):
    rod(at(-4.7,-1.97,2.73+.145*j), at(4.72,-1.97,2.73+.145*j),.055,
        ['Aluminium',red,yellow,steel][j])
for x in [-5.11, 1.02, 4.34]:
    handrail(at(x-.59,-3.02,2.66),at(x+.18,-3.02,3.55),4)
    for i in range(8):
        block(x-.59+i*.11,-2.86,2.66+i*.127,.14,.46,.048,steel)
for side in [-1,1]:
    for y in [-1.66,-.42,.95,1.87]:
        rod(at(side*3.27,y,1.31),at(side*5.25,y,2.41),.069,gold)

# White accommodation block with a cantilevered landing deck.
group('09  •  Living quarters and helideck')
block(-3.31,.25,4.87,3.36,3.83,2.65,enamel,.035)
p = at(-6.51,.59,4.79)
rod(p,p+up*.115,2.02,steel,n=8)
rod(p+up*.12,p+up*.14,1.94,'Patina',n=8)
for y in (-.36,1.54):
    rod(at(-4.91,y,3.61),at(-7.94,y,4.81),.083,gold)
    rod(at(-5.81,y,4.04),at(-5.81,y,4.81),.051,steel)

group('10  •  Helideck and accommodation fittings')
# Mark the landing circle clear of the overhanging crew quarters.
def landing_circle(i,j):
    a=-2*pi*i/40
    r=1.11+.117*j
    return p+at(r*cos(a),r*sin(a),.161)


grid_mesh('Touchdown circle',40,1,landing_circle,yellow)
for x in (-.37,.37):
    box(p+at(x,0,.166),(.213,1.53,.029),'Pearl',0,angle-yaw)
box(p+up*.166,(.544,.259,.029),'Pearl',0,angle-yaw)
for i in range(8):
    alpha=i*pi/4
    a,b=[p+at(2*cos(t),2*sin(t),.099) for t in (alpha,alpha+pi/4)]
    rod(a,b,.039,gold,n=8)
    ball(a+up*.08,(.034,)*3,'Deck lamp')
    rod(a,a+up*.084,.016,steel,n=6)

# Punched window surrounds sit below the floor stringers.
for level,lit in enumerate(['011101','100101','110011','001110']):
    z = 3.91+.651*level
    # Keep the top plate proud of the roof in both depth buffers.
    block(-3.31,.25,z+(.333 if level==3 else .305),3.47,3.94,.054,'Aluminium')
    for side in (-1,1):
        for j in range(6):
            x = -4.67+j*.54
            y = -1.34+j*.62
            tone = 'Workroom' if (j+level)%3 else 'Amber'
            if lit[j]=='0':
                tone='Blue glass'
            block(x,.25+side*1.927,z,.235,.043,.254,'Slate',.009)
            block(x,.25+side*1.951,z,.173,.019,.201,tone,.009)
            block(x,.25+side*1.969,z,.016,.02,.206,steel)
            block(-3.31+side*1.686,y,z,.046,.247,.234,'Slate')
            block(-3.31+side*1.707,y,z,.023,.18,.184,tone)
for j in range(7):
    block(-4.94+j*.54,-1.679,4.87,.033,.034,2.61,'Aluminium')
for x in (-4.98,-1.64):
    block(x,-1.68,4.87,.067,.085,2.65,'Pearl')
    handrail(at(x,-1.65,6.2),at(x,2.14,6.2),9,.19)
handrail(at(-4.98,-1.65,6.2),at(-1.64,-1.65,6.2),9,.19)
tube(-3.81,.42,6.2,.44,.066,steel)
tube(-3.81,.42,6.38,.07,.197,steel)
ball(at(-3.81,.42,6.78),(.323,)*3,'Pearl')
for x in [-4.8,-3.12]:
    tube(x,1.37,6.2,1.15,.019,steel)
    ball(at(x,1.37,7.37),(.043,)*3,'Deck lamp')
for x in [-4.52,-3.68,-2.33]:
    block(x,-.94,6.34,.51,.61,.23,'Aluminium',.029)
    for i in range(3):
        block(x,-1.25,6.28+.055*i,.4,.02,.024,steel)

# Enclosed rescue boat in a cradle below the crew quarters.
for h,radii,mat in [(3.957,(.779,.279,.249),'Rescue orange'),(3.941,(.792,.29,.047),steel)]:
    ob=ball(at(-4.019,-2.177,h),radii,mat)
    ob.rotation_euler.z=angle-yaw
for x in (-4.389,-3.649):
    for sign in (-1,1):
        rod(at(x,-2.173,3.591),at(x,-2.173+sign*.314,3.941),.032,steel)
    block(x,-1.951,4.106,.053,.046,1.091,enamel)
    rod(at(x,-1.952,4.632),at(x,-2.42,4.432),.042,enamel)
    rod(at(x,-2.243,4.487),at(x,-2.243,4.12),.012,steel,n=6)
for j in range(4):
    ball(at(-4.293+.185*j,-2.409,4.045),(.062,.032,.046),'Blue steel')

group('09  •  Process train and pressure vessels')
modules = [(.57,.65,4.92,3.76,3.61,2.74), (3.51,-.54,4.35,2.29,3.19,1.62),
           (1.1,-.15,6.47,2.27,2.31,.7)]
for x,y,z,w,l,h in modules:
    block(x,y,z,w,l,h,red,.034)
    block(x,y,z+h/2+.024,w+.06,l+.06,.067,steel,.017)
    block(x,y,z-h/2+.034,w+.06,l+.06,.067,'Oxide')
for x in (.14,.92):
    tube(x,-1.74,3.58,1.32,.323,silver)
    ball(at(x,-1.74,4.9),(.321,.321,.29),silver)

# Smooth bends between straight pipe runs. All route points use deck coordinates.
def pipe(route,r,mat=silver):
    pts=[at(*point) for point in route]
    line=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        cut=min(r*2.4,(b-a).length*.45,(c-b).length*.45)
        start=b+(a-b).normalized()*cut
        end=b+(c-b).normalized()*cut
        for j in range(7):
            t=j/6
            line.append(start.lerp(b,t).lerp(b.lerp(end,t),t))
    line.append(pts[-1])
    frames=[]
    normal=(pts[1]-pts[0]).cross(pts[2]-pts[1]).normalized()
    for i in range(len(line)):
        tangent=(line[min(i+1,len(line)-1)]-line[max(0,i-1)]).normalized()
        side=tangent.cross(normal).normalized()
        normal=side.cross(tangent)
        frames.append((normal,side))
    def point(i,j):
        a=j*pi/6
        u,v=frames[i]
        return line[i]+(u*cos(a)-v*sin(a))*r
    grid_mesh('Insulated run',len(line)-1,12,point,mat)

group('10  •  Pipe rack and service platforms')
for x,y,z,w,l,h in modules:
    for j in range(int(w/.14)):
        block(x-w/2+.06+.14*j,y-l/2,z,.032,.052,h,red,.01)
    for j in range(int(l/.14)):
        block(x+w/2,y-l/2+.06+.14*j,z,.052,.032,h,red,.01)
for x in (.14,.92):
    for z in (3.59,4.03,4.45,4.89):
        tube(x,-1.74,z,.028,.336,'Slate')
    tube(x,-1.74,5.14,.093,.092,'Brass')
    pipe([(x,-1.74,5.16),(x,-1.74,5.42),(x,-.92,5.42)],.058)
    pipe([(x,-1.84,3.92),(x,-2.22,3.92),(x,-2.22,3.41)],.042)
for j in range(3):
    x=-1.12+.226*j
    h=5.93-j*.24
    d=-1.66-.09*j
    pipe([(x,d,3.49),(x,d,h),(x+.57,d,h),(x+.57,-.81,h)],.088)
    for z in (4.91,5.07):
        tube(x,d,z,.051,.107,steel)
# Raised catwalk with a cabinet for the pump controls.
block(-1.19,-2.14,4.38,1.77,.65,.072,steel,.012)
block(-1.23,-1.89,3.97,1.46,.44,.78,enamel,.013)
for i in range(5):
    block(-1.77+.271*i,-2.12,4.11,.184,.017,.093,'Blue glass')
handrail(at(-2.08,-2.46,4.42),at(-.31,-2.46,4.42),6,.21)
handrail(at(-3.06,-2.46,3.58),at(-2.08,-2.46,4.42),4,.21)
for i in range(9):
    block(-3.06+.111*i,-2.23,3.58+.094*i,.136,.45,.043,'Slate')
for x in (-1.95,-.41):
    block(x,-2.37,3.93,.057,.066,.85,gold)
for z in (5.56,5.79):
    pipe([(-.25,-.97,z),(-.25,-1.42,z),(2.18,-1.42,z),(2.18,-1.42,3.46)],.062)
for x in (.31,1.17,1.86):
    block(x,-1.35,5.69,.049,.26,.41,steel)
for y in (-.41,.21,.83):
    tube(2.75,y,5.13,1.46,.091,silver)
    tube(2.75,y,6.52,.081,.127,steel)

# Offset louvres, access hatch, condensers and a pipe return to the lower gallery.
for x in (3.11,3.88):
    block(x,-2.174,4.59,.693,.09,.63,steel,.031)
    for i in range(7):
        block(x,-2.228,4.33+i*.083,.61,.071,.038,'Aluminium')
block(4.28,-2.17,3.85,.37,.08,.59,'Oxide',.013)
block(4.28,-2.22,3.95,.25,.03,.16,'Workroom')
for i in range(2):
    pipe([(2.66+i*.19,-2.28,3.51),(2.66+i*.19,-2.28,4.12-i*.17),
          (3.83,-2.28,4.12-i*.17),(3.83,-1.99,4.12-i*.17)],.052)
block(3.57,-1.63,5.43,1.43,.53,.43,'Aluminium',.023)
for i in range(4):
    block(3.57,-1.907,5.32+.082*i,1.34,.043,.042,'Slate')
handrail(at(2.42,-2.14,5.21),at(4.64,-2.14,5.21),6)
handrail(at(-.07,-1.33,6.86),at(2.27,-1.33,6.86),7)
handrail(at(2.27,-1.33,6.86),at(2.27,1.0,6.86),6)

group('09  •  Derrick and lifting gear')
# The primary truss tapers around the central lift.
def mast(i,t):
    r=.94-.56*t
    x,y=[(-1,-1),(1,-1),(1,1),(-1,1)][i%4]
    return at(.89+x*r,.27+y*r,6.82+5.68*t)
for i in range(4):
    rod(mast(i,0),mast(i,1),.073,steel)
    for j in range(6):
        a,b=j/6,(j+1)/6
        rod(mast(i,a),mast(i+1,a),.042,steel,n=8)
        rod(mast(i,a),mast(i+1,b),.031,steel,n=8)
        rod(mast(i,b),mast(i+1,a),.031,steel,n=8)
tube(.89,.27,6.83,5.6,.069,silver)
landings=[(8.77,1.96),(12.53,1.23)]
for z,w in landings:
    block(.89,.27,z,w,w,.103,steel)
group('10  •  Crown, hoist and marker lights')
block(.89,.27,10.15,.38,.33,.69,yellow,.039)
for z in (9.86,10.42):
    block(.89,.27,z,.43,.39,.066,steel)
for x in (.761,1.02):
    rod(at(x,.09,10.46),at(x,.09,12.56),.022,steel,n=6)
    rod(at(x,.09,12.56),at(x,.46,12.56),.174,gold)
for z,w in landings:
    for s in (-1,1):
        handrail(at(.89-w/2,.27+s*w/2,z),at(.89+w/2,.27+s*w/2,z),4,.18)
        handrail(at(.89+s*w/2,.27-w/2,z),at(.89+s*w/2,.27+w/2,z),4,.18)
        ball(at(.89+s*w*.42,.27-w/2,z-.069),(.034,)*3,'Deck lamp')
tube(.89,.27,12.54,.6,.045,steel)
ball(at(.89,.27,13.15),(.071,.071,.101),'Red beacon')
lamp('Aviation light',at(.89,.27,13.18),4,.16,'ff3420')

def stripes(x,y,z,w,h,count):
    # Painted diagonal bands across the front of a yellow safety panel.
    for j in range(count):
        u=x+w*(j/count-.5)
        spacing=w/count
        mesh('Safety markings',[at(u+spacing*du,y,z+h*dz) for du,dz in
             [(0,-.5),(.5,-.5),(.99,.5),(.49,.5)]],[(0,1,2,3)],steel)

# Pedestal cranes with a rotating drum, cab, counterweight and hook block.
def crane(x,y,z,dx,rise,k):
    sign=1 if dx>0 else -1
    def c(a,b,h):
        return at(x+sign*a*k,y+b*k,z+h*k)
    def casing(a,b,h,l,w,d,mat,fillet=.02):
        box(c(a,b,h),(l*k,w*k,d*k),mat,k*fillet,angle-yaw)
    group('09  •  Pedestal crane')
    tube(x,y,z-1.29*k,1.33*k,.29*k,gold)
    tube(x,y,z-.21*k,.19*k,.49*k,steel)
    casing(-.13,0,.056,1.68,1.14,.153,yellow,.032)
    casing(-.44,.023,.422,.936,.937,.61,gold,.061)
    casing(.387,-.36,.27,.71,.61,.29,yellow,.029)
    casing(.4,-.36,.621,.641,.59,.43,'Blue steel',.023)
    casing(.4,-.36,.856,.788,.719,.088,enamel)
    foot=c(.31,.123,.66)
    end=foot+xyz(dx,.15,rise)
    cross=(end-foot).cross(xyz(0,1,0)).normalized()
    def point(i,t):
        a=i*2*pi/3
        return foot.lerp(end,t)+(cross*cos(a)+xyz(0,sin(a),0))*k*(.36-.21*t)
    for i in range(3):
        rod(point(i,0),point(i,1),.057*k,yellow,n=8)
        for j in range(10):
            rod(point(i,j/10),point(i+1,(j+1)/10),.031*k,gold,n=6)
    group('10  •  Crane controls and rigging')
    for a in (.108,.41,.682):
        casing(a,-.667,.618,.031,.037,.433,yellow,.004)
    for h in (.369,.464,.559):
        casing(-.422,-.457,h,.686,.047,.035,steel,.009)
    stripes(x-sign*.44*k,y-.451*k,z+.235*k,.89*k,.134*k,4)
    for h in (-.31,-.67,-.98):
        tube(x,y,z+h*k,.061*k,.306*k,yellow)

    # A-frame carries the luffing cables over the winch drum.
    for s in (-1,1):
        head=c(-.5,s*.15,1.983)
        rod(c(-.882,s*.355,.709),head,.048*k,gold,n=8)
        rod(c(-.044,s*.35,.668),head,.056*k,yellow,n=8)
        rod(head,end+xyz(0,s*.097,.082)*k,.017*k,steel,n=6)
    rod(c(-.5,-.195,1.981),c(-.5,.195,1.981),.093*k,steel)
    rod(end-xyz(0,.157,0)*k,end+xyz(0,.157,0)*k,.17*k,gold)
    hook=end-up*1.81*k
    for s in (-1,1):
        rod(end+xyz(s*.137,0,0)*k,hook+xyz(s*.08,0,0)*k,.014*k,steel,n=6)
        rod(end+xyz(0,s*.155,0)*k,end+xyz(0,s*.177,0)*k,.091*k,steel)
    rod(hook-up*.153*k,hook+up*.118*k,.083*k,yellow,.13*k)
    rod(hook-up*.179*k,hook-up*.13*k,.09*k,steel)
    last=hook-up*.16*k
    for j in range(7):
        t=j*.73
        q=hook+xyz(-.068*cos(t),0,-.222-.071*sin(t))*k
        rod(last,q,.022*k,steel,n=6)
        last=q
    ball(end+up*.168*k,(.034*k,)*3,'Deck lamp')
    lamp('Cab light',c(.301,-.696,.749),1.7*k,.097*k)
crane(3.36,.71,6.09,4.94,5,1)
crane(-2.36,1.41,6.78,-2.03,1.94,.57)

group('10  •  Deck lights and barriers')
for h,w,d in [(2.65,5.47,2.93),(3.55,5.21,2.72)]:
    handrail(at(-w,-d,h),at(w,-d,h),26)
    for sign in [-1,1]:
        handrail(at(sign*w,-d,h),at(sign*w,d,h),13)
        stripes(sign*(w-.53),-d-.059,h-.134,1.03,.179,5)
for x in [-4.9,-2.19,.03,2.41,4.94]:
    tube(x,-2.68,3.56,.43,.019,steel)
    ball(at(x,-2.68,4),(.046,.046,.073),'Deck lamp')
    lamp('Working deck',at(x,-2.69,4.07),17,.15)
    lamp('Under deck',at(x,-2.56,2.24),31,.21,'ffac48')
    block(x,-2.956,2.318,.178,.102,.083,'Deck lamp',.012)
lamp('Jacket wash',at(0,-4.78,1.42),102,2.45,'ffb04c',at(0,0,1.34))
lamp('Derrick wash',at(1.27,-1.15,6.88),64,1.8,'ffbf79',at(.86,.13,9.81))
lamp('Pump hall',at(3.91,-3.72,5.741),33,1.86,'ffcd95',at(2.67,-1.94,5.45))
lamp('Drill floor',at(.18,-1.36,7.19),26,1.19,'ffc168',at(.61,.12,8.12))


# A supply vessel returning to the rig. In the wider frame, a low crew
# transfer boat approaches from the opposite direction.
def vessel(x,d,k,heading,crew=False):
    def pos(a,b,z):
        return xyz(x+k*(a*cos(heading)-b*sin(heading)),
                   d+k*(b*cos(heading)+a*sin(heading)),sea+z*k)
    def cabin(a,z,w,l,h,mat,b=0):
        box(pos(a,b,z),(w*k,l*k,h*k),mat,.014*k,heading-yaw)

    # Hull stations from transom to bow, with more flare towards the prow.
    group('09  •  Workboat')
    stations=[(-1.59,.27,0),(-1.54,.377,0),(-1.28,.408,0),(.18,.408,.022),
              (.663,.396,.071),(1.068,.357,.14),(1.44,.202,.199),
              (1.598,.083,.226),(1.68,0,.249)]
    outline=stations+[(a,-b,h) for a,b,h in reversed(stations[:-1])]
    n=len(outline)
    def ring(z,flare,sheer):
        return [pos(a*(.57+.43*flare),b*flare,z+sheer*h) for a,b,h in outline]
    rings=[ring(-.125,.711,.0),ring(.09,.88,.11),ring(.302,.993,.863),
           ring(.366,1,1),ring(.396,1,1)]
    for i,mat in enumerate([steel,'Patina' if crew else red,steel,'Pearl']):
        fs=[(j,n+j,n+(j+1)%n,(j+1)%n) for j in range(n)]
        if i==3:
            fs.append(tuple(reversed(range(n,2*n))))
        mesh('Seaward flare',rings[i]+rings[i+1],fs,mat)
    z=.499 if crew else .706
    bridge=.08 if crew else .411
    span=1.61 if crew else .979
    cabin(bridge,.514,span+.03,.681,.225,enamel)
    if not crew:
        cabin(bridge,.655,.886,.618,.202,'Pearl')
    cabin(bridge,z+.175,span,.677,.237,'Blue steel')
    cabin(bridge,z+.306,span+.137,.771,.076,'Pearl')
    rod(pos(bridge-.134,0,z+.27),pos(bridge-.134,0,z+.885),.021*k,steel,n=8)

    group('10  •  Wheelhouse and deck cargo')
    # Front and side glazing, mullions, exterior rail and hanging tyres.
    for side in (-1,1):
        cabin(bridge,z+.043,span+.071,.063,.064,enamel,side*.337)
        for i in range(7):
            a=bridge+span*(i/6-.5)
            cabin(a,z+.164,.031,.036,.211,'Pearl',side*.34)
        for i in (-1,0,1):
            cabin(bridge+side*span*.5,z+.166,.041,.03,.213,'Pearl',i*.312)
        if crew:
            # A rescue-orange belt, recessed doors and two lifebuoys
            # distinguish the low crew launch from the supply ship.
            cabin(bridge,.474,span+.041,.031,.094,'Rescue orange',side*.343)
            cabin(bridge-.49,.62,.194,.026,.317,steel,side*.357)
            cabin(bridge-.49,.669,.142,.029,.164,'Blue steel',side*.374)
            for bay in (0,2,4):
                cabin(bridge+span*((bay+.5)/6-.5),z+.163,.214,.009,.16,'Workroom',side*.34)
            def lifering(i,j):
                a,b=i*pi/10,j*pi/4
                r=.093+.023*cos(b)
                return pos(bridge+.416+r*cos(a),side*(.369+.023*sin(b)),.513+r*sin(a))
            grid_mesh('Lifebuoy',20,8,lifering,'Rescue orange')
            for i in (-1,1):
                cabin(bridge+.416+.093*i,.513,.053,.055,.044,'Pearl',.369*side)
            cabin(bridge+.16,z+.382,.471,.114,.114,'Rescue orange',side*.243)
        else:
            for i in range(4):
                cabin(.114+i*.19,.571,.101,.024,.083,'Blue glass',side*.341)
            cabin(-.42,.587,.203,.142,.39,red,side*.239)
            cabin(-.42,.827,.213,.152,.131,steel,side*.239)
        for a in (-1.23,-.851,.01,.93):
            def tyre(i,j):
                u,v=i*pi/7,j*pi/3
                r=.075+.026*cos(v)
                return pos(a+r*cos(u),side*(.411+.026*sin(v)),.28+r*sin(u))
            grid_mesh('Tyre fender',14,6,tyre,steel)
        # Forecastle bulwark follows the rising deck line.
        for i in range(4,len(stations)):
            a,b,h=stations[i]
            q=pos(a,side*b,.51+h)
            rod(q,pos(a,side*b,.392+h),.011*k,enamel,n=6)
            if i>4:
                rod(prev,q,.013*k,enamel,n=6)
            prev=q
    for i in range(2):
        cabin(-1.213+i*.341,.51,.302,.491,.21,'Aluminium' if i else yellow)
    for j in range(4):
        cabin(-1.213,.533,.311,.022,.205,steel,-.156+.106*j)
    cabin(bridge-.113,z+.682,.446,.084,.048,enamel)
    ball(pos(bridge+.281,0,z+.396),(.081*k,)*3,'Pearl')
    ball(pos(bridge-.134,0,z+.914),(.035*k,)*3,'Deck lamp')
    for side in (-1,1):
        ball(pos(bridge+.428,side*.354,z+.377),(.032*k,)*3,
             'Red beacon' if side>0 else 'Deck lamp')
    lamp('Running light',pos(bridge-.065,.383 if crew else -.383,z+.299),1.6*k,.093*k)
    if crew:
        lamp('Stern flood',pos(-.84,.195,.815),3.8,.164,'ffd2a4',pos(-1.29,.131,.432))

    # The raised lip of the bow wave breaks into several curling ribbons.
    for side in (-1,1):
        for crest in range(4):
            # A curved lip rises just abaft the bow, drops along the hull
            # and fans into progressively thinner streaks behind the boat.
            def wake(i,j):
                t=i/69
                a=1.644-t*(5.51+crest*1.01)
                b=.428*(1-(1-t)**21)+(.118+crest*.054)*(1.644-a)
                b+=.09*sin(6*a+crest)+.039*cos(17*a+crest)
                b+=(j-2)*(.073+rand(-.039,.048))*(1.24-t*t)
                bow=exp(-((a-1.22)/.421)**2)
                hollow=exp(-((a-.16)/.81)**2)
                h=(.028+(.047+.105*bow)*sin(pi*j/4)-.031*hollow
                   -.044*t+.02*sin(62*t+crest)+rand(-.036,.027))*min(1,k)
                return pos(a,side*b,h)
            foam_strip('Bow wave',69,4,wake,
                       lambda t,u:sin(pi*u)*(.94-.65*t)*(.68+.32*sin(61*t+crest))
                       *(1-.66*exp(-((t-.233)/.109)**2)))
    for j in range(5):
        foam_strip('Prop wash',52,2,lambda i,l:pos(
            -1.44-i*.111,.181*(j-2)+.11*sin(i*.37+j)+.103*l,
            rand(.023,.068)-i*.00049),lambda t,u:.84*(1-t)*sin(pi*u))

vessel(-8.81,7.94,1.096,-.28)
# Keep the launch out of the spill from the deck lights. On a wide
# phone it crosses nearer the rig so the entire hull clears a 21:9 crop.
launch, mark = oil_water_marks(wide)
vessel(*launch,1.77,pi-.41,crew=True)
group('09  •  Fairway mark')
buoy(*mark,sea)
circling_foam(xyz(*mark,sea))

# Layered stone ledges frame the open water. The low saddle just right of
# centre stays below the amber reflection, with a higher rim to windward.
group('12  •  Tidal pools')
rng.seed(1048)
span=17.3 if wide else 10.5
coast_edge=24.6 if wide else 21.5

def sea_oats(p,size):
    # A few taller sunlit seed heads arc in the prevailing wind.
    for j in range(22):
        a=p+xyz(rand(-.264,.264),rand(-.127,.127),0)
        dx=rand(-.36,.844)*size
        dy=rand(-.6,.6)*size
        h=rand(.73,1.22)*size
        edge=xyz(rand(.007,.014)*size,0,0)
        root=a
        for i in range(1,6):
            t=i/5
            b=root+xyz(dx*t*t,dy*t,h*(1.63*t-.63*t*t))
            tussock.face([a-edge,a+edge,b+edge,b-edge],3)
            if i>=4:
                for side in (-1,1):
                    head=a.lerp(b,.59)+xyz(side*.073,.048,.051)
                    tussock.leaf(a,head,.023,0,choose([3,4,5]),.018)
            a=b

def heath(p,size):
    # A spreading mat of heather with small sprays of bell-shaped flowers.
    for i in range(36):
        a=rand(0,2*pi)
        reach=rand(.16,1)
        radial=xyz(cos(a),sin(a),0)*size*reach
        root=p+.22*radial
        tip=p+radial*.91+up*(size*rand(.81,1.56)*(1-.47*reach))
        start=root.lerp(tip,.63)+up*.087
        side=xyz(-sin(a),cos(a),0)
        tussock.leaf(root,start,.045*size,a-yaw+pi*.5,choose([0,1,2]),.112)
        for j in range(3):
            bud=start.lerp(tip,j*.296)
            end=bud+up*size*.115+side*size*(.061 if j%2 else -.061)
            tussock.leaf(bud,end,size*.036,a-yaw,choose([6,6,8,7]))

def cliff(x,t):
    # Distance inland follows a winding contour, then falls to the cove.
    u=abs(x/span-.116)
    if u>.91:
        u=.91+.21*(1-exp(-((u-.91)/.21)))
    d=(-56+11*u if wide else -74+16*u)-t+sin(.817*x)*.967
    z=1.13+3.57*u-.092*t+min(0,t)*1.42
    z+=.419*cos(.721*x+.336*t)+.35*sin(1.18*x-.657*t)+.212*cos(.571*x+.541*t)
    z+=.116*sin(3.37*x+.852*t)+.069*cos(2.32*x-2.83*t)
    # Roll the near and lateral rims under water outside the moving camera's
    # footprint. At maximum tilt the headland can cross the entire lower edge.
    z-=2.2*max(0,abs(x)-coast_edge)+.82*max(0,t-26)
    return xyz(x,d,sea+z)

surface('Coastal turf','858444',.77,texture=('343121',(.82,.69,1.76),.044))
surface('Coastal gneiss','998a7f',.81,texture=('4e474b',(1.18,1.21,5.86),.117))
grid_mesh('Windward bluff',430,230,lambda i,j:cliff((i/215-1)*(coast_edge+3.6),37-.20*j),
          'Coastal turf')
# Broad, partially buried slabs protrude from the turf. Lower fragments sit
# at their feet, leaving patches of bare rock between the heather.
for u,t,r in [(-.99,1.44,2),(-.774,2,2.31),(-.538,4.36,1.62),(-.174,.58,1.22),
              (-.766,12,2.79),(-.312,8.21,1.99),(-.523,18,2.4),(.285,7.12,1.831),
              (.814,1.7,2.36),(.927,5.5,1.789),(.603,10.77,2.5),(.973,17.66,2.403),
              (-.923,21.72,2.562),(.795,18,1.921),(-1.27,2.55,2.34),(1.29,1.68,1.81)]:
    x=u*span
    for dx,dt,k in [(0,0,1),(-.782,.47,.53),(.697,.27,.38),(.29,.96,.424)]:
        q=cliff(x+dx*r,t+dt*r)
        h=r*k*rand(.691,1.03)
        stone=rock(q-up*(.443*h),(r*k,1.19*r*k,h))
        if stone.data.materials[0].name=='Lichen' and k>=.5:
            stone.data.materials[0]=material('Coastal gneiss')
        for v in stone.data.vertices:
            v.co.z+=.192*v.co.x-.083*v.co.y
        if k==1:
            rotate=stone.rotation_euler.to_matrix()
            ledges=[stone.location+rotate@v.co for v in stone.data.vertices if h*.28<v.co.z<h*.63]
            patch=choose(ledges)
            for j in range(8):
                root=patch+xyz(rand(-.374,.381),rand(-.376,.331),-.086)
                tuft(root,rand(.57,.88),.539,45,0)
                heath(root,rand(.56,.841))
# The sea oats and heather on the skyline of the bluff need a silhouette
# of their own in the model. Grass farther inland can follow the turf.
tussock.flush('Bank scrub • gneiss ledges')
for i in range(265 if wide else 247):
    x=rand(-coast_edge,coast_edge)
    t=rand(.16,21 if wide else 11+15*min(1,abs(x/span)))
    grass=choose([0,0,1,2,2,2])
    size=rand(.51,.981)
    if t < 2.4:
        tussock.flush('Heather')
    for j in range(7):
        a=x+rand(-.789,.796)
        b=t+rand(-.612,.611)
        root=cliff(a,b)-up*.069
        tuft(root,size*rand(.67,1.21),.594,42,grass)
        if not grass and j%3==0:
            sea_oats(root,size*1.71)
        elif grass==2 and j%2==0:
            heath(root,size*1.14)
    if t < 2.4:
        tussock.flush('Bank scrub • oats')

# Low, more sheltered growth at the front of the outcrop.
for i in range(41):
    x=span*(i/20-1)
    u=abs(x/span-.116)
    t=1+17.7*u if wide else 10+16.3*u
    for j in range(6):
        p=cliff(x+rand(-.49,.49),t+rand(-1.26,1.4))-up*.05
        tuft(p,rand(.43,.91),.573,38,0)
        if i%4:
            heath(p,rand(.571,.973))
        elif j%2==0:
            sea_oats(p,rand(.81,1.2))

# Neighbours in the field. The model's sea ends at `horizon`. The same water runs on behind it up
# to `offing`, painted on the sky, so that the other platforms and ships have a sea to stand in.
# A real metre takes t/eye_height metres of the frame, where t is the distance down from the skyline.
group('21  •  Offing')
bd.air(dawn='b99fbb',day='a9c6e0',evening='b3a2bd',dusk='6f6592',night='22305c')
crew = Random(77)
eye_height, low_sky = 52., .12
seam = (lens.see(0.,horizon,sea)[1]-skyline)*lens.rise


def spot(u, t):
    """Water at u and t, and the model size of a real metre there."""
    near, far = -70., offing
    for _ in range(40):
        d = (near+far)/2
        near, far = (d,far) if (lens.see(0.,d,sea)[1]-skyline)*lens.rise > t else (near,d)
    k = lens.scale(d,sea)
    return lens.x+u/k, d, t/eye_height/k


def stand(parts, name, u, t, turn=0., scale=1., **options):
    """Put something drawn in real metres on the water. Beyond the model's sea it is painted."""
    x, d, m = spot(u,t)
    options.setdefault('haze',.05 if t > seam else .1+.32*(1-t/seam))
    return bd.put(parts,name,x,d,sea,turn,paint=t < seam,sky=low_sky,scale=m*scale,**options)


def open_water(i, j):
    """The swell of water() in landscapes.py, carried on beyond its edge."""
    d = horizon-.6+(offing-horizon+.6)*j/110
    x = lens.x+(i/330-1)*25.4/lens.scale(d,sea)
    shear = .54*cos(x*.68+d*.33)+.42*sin(.51*x-.43*d)
    gust = .68+.19*sin(.72*x+.6*d)+.13*sin(.33*x-.78*d)
    z = .023*sin(.39*x+1.64*d+shear)+.012*sin(1.17*x-2.36*d+.81*sin(.48*d))
    z += gust*(.008*sin(1.03*x+6.95*d+2*shear)+.004*sin(2.41*x-13.7*d+cos(x*2)+shear))
    return xyz(x,d,sea-.02+z*1.38*(1-.007*d)*(1-.6*j/110))


water_tone = material('Fjord').copy()
water_tone.name = 'Offing'
bd._fade(water_tone,(horizon,0.,offing,.34),.3)
g = bd._Graph(water_tone)
out = g.nt.nodes['Material Output'].inputs['Surface']
place = g.node('NewGeometry').outputs['Position']
x, d = (g.node('VectorMath',place,v,operation='DOT_PRODUCT').outputs['Value'] for v in ((C,-S,0.),(S,C,0.)))
reach = g.math('ADD',g.math('MULTIPLY',g.math('SUBTRACT',d,lens.d),lens.c),(lens.z-sea)*lens.s)
aside = g.math('SUBTRACT',g.math('DIVIDE',g.math('MULTIPLY',g.math('SUBTRACT',x,lens.x),focus),reach),solar_position('evening')[0])
chop = g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',x,1.3),g.math('MULTIPLY',d,5.2)).outputs[0],None,1.,3.,.6).outputs[0]
# As wide and as bright as the model's track where the two meet, broken into glitter towards the skyline.
aside = g.math('MULTIPLY',aside,aside)
path = g.math('MULTIPLY',g.math('EXPONENT',g.math('MULTIPLY',g.math('MULTIPLY',aside,aside),-10.)),
              g.math('MAXIMUM',g.node('MapRange',d,horizon,horizon+5.,.92,.3).outputs[0],
                     g.node('MapRange',chop,.42,.6,0.,1.).outputs[0]))
gold = g.node('Emission')
for f,phase in moments:
    key(gold.inputs[0],'default_value',dict(evening=(1.91,1.03,.454,1.),dawn=(1.11,.598,.28,1.)).get(phase,(.219,.129,.092,1.)),f)
track = g.node('MixShader',g.math('MULTIPLY',path,g.daily(dict(evening=1.,dawn=1.,dusk=1.,day=0.,night=0.))))
g.nt.links.new(out.links[0].from_socket,track.inputs[1])
g.nt.links.new(gold.outputs[0],track.inputs[2])
g.nt.links.new(track.outputs[0],out)
grid_mesh('Valley • Nordsjøen',660,110,open_water,water_tone).visible_shadow = False


def under(i, j):
    """The far tab looks past the side edges of the model's water. Go on with the sea below it."""
    d = horizon+2.6-7.6*j
    return xyz(lens.x+(i/20-1)*27/lens.scale(d,sea),d,sea-.5)


grid_mesh('Valley • Havflate',40,11,under,water_tone).visible_shadow = False

# A snowy coast behind low islands, lowest where the sun goes down.
foot = skyline+.0006
bd.mountains('Øyene',[(-25,.42),(-20,.26),(-16.5,.4),(-13,.2),(-10.4,.3),(-9.,.1),(-7.4,.08),(-5.6,.24),(-3.,.12),(0,.06),(2.6,.16),
    (5.,.08),(7.6,.26),(10,.4),(13,.2),(16.5,.46),(20,.3),(25,.4)],offing+4,foot,haze=.4,sky=.1,rugged=.8,treeline=.2,
    cover=('4c5a55','5f6656'),rock=('7d7a84','5d5f70'),mist=.1,seed=6)
bd.mountains('Kystfjell',[(-26,1.),(-21.6,1.42),(-18.3,.72),(-15.2,1.12),(-12.2,.62),(-10.2,.5),(-8.2,.24),(-6.4,.42),(-3.7,.98),(-1.4,.5),
    (1.3,.7),(3.6,.42),(6.9,1.22),(9.9,.7),(12.8,1.06),(15.,.66),(18.2,1.5),(21.6,.8),(25,1.2)],offing+12,foot,
    haze=.5,sky=.2,rugged=.72,spread=5.,treeline=.12,snow=.52,mist=.26,cover=('5a6676','667080'),rock=('6f7386','565d75'),seed=31)
bd.mountains('Høyfjell',[(-27,1.5),(-23.6,1.3),(-18.4,1.62),(-14.,1.),(-12.,1.3),(-9.9,.5),(-8.2,.3),(-6.6,.5),(-5.2,1.02),(-2.2,.94),(-.4,1.12),
    (2.4,.7),(4.4,1.06),(6.2,.9),(9.6,1.48),(12.,1.),(15.2,1.66),(18.,1.1),(21.4,1.6),(26,1.3)],offing+20,foot,
    haze=.7,sky=.3,rugged=.6,spread=5.,treeline=.05,snow=.5,mist=.3,cover=('6a7488','727c8c'),rock=('7b8096','666d86'),seed=12)


# Steelwork in real metres.
def lattice(b, x, y, z0, z1, wide, top, bays, r, mat, long=None, sides=4):
    """A braced tower, `wide` across at z0 and `top` at z1. long stretches it along y."""
    def at(i, f):
        a, w = (i+.5)*2*pi/sides, (wide+(top-wide)*f)/2/cos(pi/sides)
        return x+w*cos(a), y+w*sin(a)*(long or 1.), z0+(z1-z0)*f
    for i in range(sides):
        b.tube(at(i,0),at(i,1),r,mat,n=5)
        for k in range(bays):
            f, g = k/bays, (k+1)/bays
            b.tube(at(i,f),at(i+1,g),.55*r,mat,n=3)
            b.tube(at(i+1,f),at(i,g),.55*r,mat,n=3)
            b.tube(at(i,g),at(i+1,g),.55*r,mat,n=3)


def lights(b, points, size=1.5):
    for x,y,z in points:
        b.block(x,y,z,size,.6*size,size,'Deck lights')


def helideck(b, x, y, z, r):
    lathe(b,x,y,[(z-1.4,.86*r),(z,r)],'c9c2b4',8,pi/8)
    lathe(b,x,y,[(z,.94*r),(z+.3,.94*r)],'4f7f68',8,pi/8)
    lathe(b,x,y,[(z+.3,.42*r),(z+.4,.42*r)],'efe9dc',10)


def jib(b, x, y, z, reach, rise, mat):
    b.vertical(x,y,z-9,z+3,1.7,mat,n=6)
    b.block(x,y,z+3.6,5.,4.4,4.2,mat)
    for s in (-1,1):
        b.tube((x,y+s*1.4,z+4),(x+reach,y,z+4+rise),.65,mat,.45,4)
    b.tube((x-1.5*(1 if reach > 0 else -1),y,z+12),(x+reach,y,z+4+rise),.3,'iron',n=3)
    b.tube((x,y,z+4),(x-1.5*(1 if reach > 0 else -1),y,z+12),.6,mat,n=4)
    b.tube((x+reach,y,z+4+rise),(x+reach,y,z+rise-14),.28,'iron',n=3)


def cabins(b, x, y, z, w, l, floors):
    """A white block of cabins with a row of windows on every floor."""
    b.block(x,y,z+1.9*floors,w,l,3.8*floors,'e9e2d5')
    b.block(x,y,z+3.8*floors+.5,w+1.6,l+1.6,1.,'a9adad')
    n = round(w/3.6)
    for k in range(floors):
        for i in range(n):
            if crew.random() < .74:
                b.block(x+((i+.5)/n-.5)*w*.94,y-l/2-.1,z+3.8*k+2.2,1.7,.3,1.6,'Cabin window')
        b.block(x,y-l/2-.15,z+3.8*k+.2,w,.3,.5,'b9b4a8')


for name,tone,glow in (('Deck lights','ffd9a0',dict(night=6.4,dusk=5.2,dawn=1.8,evening=.6,day=0.)),
                       ('Cabin window','ffc27a',dict(night=3.8,dusk=3.2,dawn=1.2,evening=.6,day=0.)),
                       ('Flare','ff9a3c',dict(night=11.,dusk=10.,dawn=8.,evening=7.,day=5.))):
    bs = surface(name,'5b6066' if name != 'Flare' else tone,.45).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tone)
    for f,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',glow[phase],f)


def field_centre():
    """Quarters, a drilling platform and a flare tower in one line, linked by two bridges."""
    b = city_parts()
    ochre, rust, grey = 'd9992f', 'a83c26', '8b9198'
    # Quarters
    lattice(b,-78,0,-4,22,36,31,2,1.5,ochre,.8)
    b.block(-78,0,23.4,42,30,3.2,ochre)
    cabins(b,-75,2,25,31,20,6)
    helideck(b,-90,-1,51.5,13)
    for s in (-1,1):
        b.tube((-92,s*7,50),(-86,s*7,40),.8,'c9c2b4',n=4)
    b.vertical(-64,4,48,64,.6,'e9e2d5',n=4)
    # Drilling and production
    lattice(b,0,0,-4,22,52,45,2,1.8,ochre,.72)
    for z in (23,32,41):
        b.block(0,0,z,60,34,1.8,ochre)
    for x,z,w,h,mat in ((-20,27.5,16,7.4,grey),(-1,27.5,17,7.4,rust),(18,27.5,15,7.4,'d8d0c1'),(-22,36.5,12,7.4,rust),
                        (-6,36.5,14,7.4,'d8d0c1'),(12,36.5,16,7.4,grey),(-19,46.5,15,9.,'d8d0c1'),(5,47,21,10.,rust)):
        b.block(x,0,z,w,30,h,mat)
    lattice(b,5,0,52,101,15,5.5,5,.95,'3c4350')
    b.block(5,0,102,8,7,2.4,'d9992f')
    jib(b,-27,-8,50,-34,24,'e0a63a')
    jib(b,26,8,50,33,30,'e0a63a')
    for x in (-24,-20,24):
        b.vertical(x,6,46,60,1.1,grey,n=6)
    # Flare tower
    lattice(b,67,0,-4,20,20,11,2,1.1,ochre,sides=3)
    lattice(b,67,0,20,84,8,3.2,7,.7,'c9c2b4',sides=3)
    b.block(67,0,21,15,12,1.6,ochre)
    # Bridges
    for a,c in ((-57,-30),(30,60)):
        n = round((c-a)/7)
        for z in (24.5,30.5):
            for s in (-2,2):
                b.tube((a,s,z),(c,s,z),.62,'c9b48a',n=4)
        for i in range(n):
            p, q = a+(c-a)*i/n, a+(c-a)*(i+1)/n
            b.tube((p,-2,24.5 if i%2 else 30.5),(q,-2,30.5 if i%2 else 24.5),.5,'c9b48a',n=3)
    lights(b,[(-98+6.5*i,-15.6,24) for i in range(7)]+[(-28+7*i,-17.6,z) for z in (24.6,33.6,42.6) for i in range(9)]
           +[(-54+8*i,-2.6,31.6) for i in range(3)]+[(34+8*i,-2.6,31.6) for i in range(4)]
           +[(5+s*5,-6,z) for s in (-1,1) for z in (62,76,90)]+[(67,-3,z) for z in (30,48,66)])
    b.block(5,0,105,2.4,2.4,2.8,bd._spark('ff4a30',11.))
    # The flame leans with the wind.
    rows = [[(67+.32*(z-84)+r*cos(a),r*sin(a),z) for a in (k*pi/4 for k in range(8))]
            for z,r in ((84.5,.9),(88,2.8),(92,3.1),(97,2.),(103,.2))]
    rings(b,rows,'Flare')
    return b


def jack_up():
    """A drilling rig that stands on three lattice legs."""
    b = city_parts()
    hull = [(-37,-25),(37,-25),(43,-14),(13,36),(-13,36),(-43,-14)]
    rings(b,[[(x*s,y*s,z) for x,y in hull] for z,s in ((17,.94),(19,1.),(27,1.))],'a8412b')
    rings(b,[[(x*1.01,y*1.01,z) for x,y in hull] for z in (25.6,27.2)],'e9e2d5')
    for x,y in ((-31,-13),(31,-13),(0,25)):
        lattice(b,x,y,-5,122,11,11,13,1.1,'5a6475',sides=3)
        b.block(x,y,30,15,15,7,'a9adad')
    lattice(b,0,-27,36,88,13,5,5,.9,'3c4350')
    b.block(0,-22,31.5,24,26,9,'c65a32')
    cabins(b,-4,9,27,34,12,3)
    helideck(b,-46,6,43,12)
    b.tube((-34,4,30),(-46,6,42),1.2,'c9c2b4',n=5)
    jib(b,27,8,36,26,22,'e0a63a')
    lights(b,[(-34+8.5*i,-26,27.5) for i in range(9)]+[(s*4,-32,z) for s in (-1,1) for z in (46,60,74)]+[(-31,-19,118),(31,-19,118),(0,19,118)])
    b.block(0,-27,90,2.2,2.2,2.6,bd._spark('ff4a30',11.))
    return b


def tanker():
    """A shuttle tanker with the loading station on its bow, which points to the right."""
    b = city_parts()
    plan = [(-120,-17),(-112,-21),(88,-21),(108,-14),(121,0),(108,14),(88,21),(-112,21),(-120,17)]
    for (z,s),(w,q),mat in (((-3,.96),(4,.985),'7c2c22'),((4,.985),(15,1.),'b8452e'),((15,1.),(16.4,1.003),'efe8da')):
        rings(b,[[(x*k,y*k,h) for x,y in plan] for h,k in ((z,s),(w,q))],mat)
    rings(b,[[(x,y,z) for x,y in ((84,-20.6),(108,-13.4),(120,0),(108,13.4),(84,20.6))] for z in (16.2,21.5)],'b8452e')
    b.block(102,0,26,13,14,9,'efe8da')
    b.block(107,0,33,3,9,6,'e0a63a')
    b.tube((104,0,34),(116,0,30),.9,'e0a63a',n=4)
    b.block(-14,0,18.6,170,4,2.6,'8f6a4a')
    for x in (-62,-34,-6,22,50,72):
        b.block(x,0,18.3,3.,34,1.8,'a9694a')
    jib(b,8,0,24,20,14,'e9e2d5')
    b.vertical(66,0,16,46,.8,'efe8da',n=5)
    cabins(b,-92,0,16,20,34,6)
    b.block(-92,0,41,12,42,3.4,'efe8da')
    b.block(-92,-21,41.2,10,.4,1.8,'Cabin window')
    b.block(-107,0,32,11,14,20,'2f4a68')
    b.vertical(-92,0,42,54,.7,'efe8da',n=4)
    lights(b,[(-80+19*i,-17,18.6) for i in range(9)]+[(-92,0,55),(66,0,47),(106,-8,31)])
    return b


def supply_ship():
    """A platform supply ship, bridge forward and cargo on the long deck. Its bow points to the left."""
    b = city_parts()
    plan = [(-44,0),(-37,-6.5),(-27,-9.6),(43,-9.6),(43,9.6),(-27,9.6),(-37,6.5)]
    for (z,s),(w,q),mat in (((-3,.96),(1.2,.98),'7c2c22'),((1.2,.98),(6.5,1.),'c65a32'),((6.5,1.),(7.6,1.),'efe8da')):
        rings(b,[[(x*k,y*k,h) for x,y in plan] for h,k in ((z,s),(w,q))],mat)
    rings(b,[[(x,y,z) for x,y in ((-44,0),(-37,-6.5),(-27,-9.6),(-11,-9.6),(-11,9.6),(-27,9.6),(-37,6.5))] for z in (7.6,12.6)],'efe8da')
    cabins(b,-21,0,12.4,17,17,3)
    b.block(-22,0,26,13,18,3.2,'efe8da')
    b.block(-22,-9.1,26.2,12,.3,1.5,'Cabin window')
    b.block(-22,0,28,14.4,19,.8,'c65a32')
    b.vertical(-20,0,28,41,.6,'efe8da',.4,5)
    b.block(-20,0,37,1.,7,.6,'efe8da')
    b.block(-12.6,0,20,4,9,8,'2f4a68')
    tones = ('c8452c','2f6f8f','d9992f','e9e2d5','4f7f68')
    for i in range(7):
        for j in range(3):
            if crew.random() < .8:
                b.block(-4+6.7*i,(j-1)*5.4,9.2+.6*(j == 1),5.6,4.4,3.4,tones[crew.randrange(5)])
    lights(b,[(-8+12*i,-9.9,8.2) for i in range(5)]+[(-20,0,42)],1.1)
    return b


def helicopter():
    """A crew helicopter on its way to the rig, its nose to the right."""
    b = city_parts()
    rings(b,[[(x,.5*w*cos(a),z+.5*h*sin(a)) for a in (k*pi/4 for k in range(8))][::-1]
             for x,w,h,z in ((-5.4,.8,1.,1.),(-3.,2.3,2.7,.3),(0,2.7,3.2,0),(3.6,2.6,3.,-.05),(5.3,1.8,1.9,-.35),(6.2,.4,.5,-.6))],'c8452c')
    rings(b,[[(x,.5*w*cos(a),z+.5*h*sin(a)) for a in (k*pi/4 for k in range(8))][::-1]
             for x,w,h,z in ((-12.4,.35,.45,1.6),(-9,.7,.8,1.3),(-5.2,1.,1.2,1.))],'efe8da')
    b.block(3.9,-.02,.5,2.3,2.66,1.,'2b3b4a')
    b.block(.1,-.02,.5,3.6,2.76,.7,'2b3b4a')
    b.block(-12.5,0,2.5,1.5,.3,2.4,'c8452c')
    b.block(-.4,0,1.9,3.8,1.5,.9,'c8452c')
    b.vertical(-.2,0,2.2,3.2,.26,'3a3f45',n=5)
    for a in (.25,.25+pi/2,.25+pi,.25+1.5*pi):
        c, s = cos(a), sin(a)
        b.add([(-.2+8.8*p*c-q*s,8.8*p*s+q*c,3.2+.5*p) for p,q in ((.06,-.3),(1.,-.34),(1.,.34),(.06,.3))],[(0,1,2,3),(3,2,1,0)],'3a3f45')
    for x in (3.4,-1.6):
        for s in (-1,1):
            b.block(x,s*1.1,-1.7,.8,.3,.9,'3a3f45')
    b.block(5.4,0,-1.1,.7,.7,.6,'Deck lights')
    b.block(-12.6,0,3.9,.5,.5,.5,bd._spark('ff4a30',9.))
    return b


def trawler():
    """A small stern trawler, about 27 m long, its bow to the right."""
    b = city_parts()
    plan = [(-13.,-3.2),(-12.4,-3.7),(5.,-3.9),(10.6,-2.2),(14.,0),(10.6,2.2),(5.,3.9),(-12.4,3.7),(-13.,3.2)]
    def sheer(x):
        return .018*max(0.,x+2)**2*.62
    for (z,s),(w,q),mat in (((-1.,.84),(.7,.93),'7c2c22'),((.7,.93),(2.7,1.),'2d5f86'),((2.7,1.),(3.2,1.01),'efe8da')):
        rings(b,[[(x*k,y*k,h+sheer(x)*(h > 1)) for x,y in plan] for h,k in ((z,s),(w,q))],mat)
    b.block(4.2,0,5.2,6.4,5.4,4.4,'efe8da')
    b.block(5.,0,8.5,4.4,4.6,2.4,'efe8da')
    b.block(5.,0,8.8,4.6,4.8,1.,'2b3b4a')
    b.block(5.,0,9.9,5.2,5.2,.35,'c8452c')
    b.vertical(3.,0,9.8,16.5,.17,'e0a63a',.09,5)
    for x in (-10.8,-9.2):
        for s in (-1,1):
            b.tube((x,s*3.,3.),(x+.8,s*2.2,10.),.2,'e0a63a',n=5)
    b.tube((-10.,-2.4,9.9),(-10.,2.4,9.9),.24,'e0a63a',n=5)
    b.tube((-10.,0,9.9),(3.,0,14.),.09,'3a3f45',n=3)
    b.tube((14.,0,5.8),(3.,0,16.),.07,'3a3f45',n=3)
    b.block(-6.,0,3.6,5.,4.6,1.4,'b98a3c')
    lathe(b,-8.6,0,[(3.2,.9),(4.6,1.1),(5.4,.5)],'3f7a5a',8)
    for x,y,z in ((5.,-2.8,7.2),(-9.4,-2.5,9.4),(3.,0,16.8)):
        b.block(x,y,z,.45,.45,.45,'Deck lights')
    return b


def gulls(name, u, t, count):
    """Gulls over the stern, larger than life so that they still read as birds."""
    x, d, m = spot(u,t)
    b = city_parts()
    for i in range(count):
        a, h = crew.uniform(-26,3), 6+17*crew.random()
        v, turn, lift_ = crew.uniform(-5,5), crew.uniform(-.7,.7), crew.uniform(.12,.5)
        w = crew.uniform(1.3,1.9)
        c, s = cos(turn), sin(turn)
        for side in (-1,1):
            wing = [(0,-.22,0),(0,.3,0),(side*.5*w,.28,lift_*w),(side*w,-.12,lift_*w*.66),(side*.5*w,-.16,lift_*w)]
            points = [(x+(a+p*c-q*s)*m,d+(v+p*s+q*c)*m,sea+(h+r)*m) for p,q,r in wing]
            b.add(points,[(0,1,2,3,4),(4,3,2,1,0)],'f4f1ea')
        b.block(x+a*m,d+v*m,sea+h*m,.24*m,1.1*m,.22*m,'f4f1ea')
    b.draw(name,0,0,0)


def wake(u, t, length, turn=0.):
    """Broken water along both sides of a hull, spreading behind it."""
    x, d, m = spot(u,t)
    c, s = cos(turn), sin(turn)
    for side in (-1,1):
        def crest(i, j):
            f = i/40
            a = length*(.47-1.9*f)
            v = side*(.02+.17*f**.8)*length+(j-1)*(.01+.03*f)*length+.16*sin(23*f)
            h = (.026*exp(-((f-.05)/.09)**2)+.005)*length*(1-abs(j-1))+.03
            return xyz(x+(a*c-v*s)*m,d+(a*s+v*c)*m,sea+h*m+.012)
        foam_strip('Bow wave',40,2,crest,lambda f,v:sin(pi*v)*(.9-.8*f)*(.7+.3*sin(47*f)))


# Portrait and landscape show different stretches of the same field.
if wide:
    stand(field_centre(),'Feltsenter',9.6,.86,.09,1.18,flood=.4)
    stand(jack_up(),'Borerigg',-6.1,.68,.32,1.08,flood=.4)
    stand(tanker(),'Bøyelaster',15.5,.5,-.1,1.05)
    stand(supply_ship(),'Forsyningsskip',12.8,1.7,.16)
    turbines = [((20.8*j-1810)/(10.4*j+104),1/(2+.2*j)) for j in range(8)]
    boat = -12.6, 2.5
else:
    stand(field_centre(),'Feltsenter',7.15,.86,.09,1.16,flood=.4)
    stand(jack_up(),'Borerigg',-6.,.68,.32,1.08,flood=.4)
    stand(tanker(),'Bøyelaster',3.3,.48,-.1,1.05)
    turbines = [(-4.5+.94*j,.42-.045*j) for j in range(5)]
    boat = 7., 2.6
stand(trawler(),'Tråler',*boat,.2,1.1)
wake(*boat,30,.2)
gulls('Måker',*boat,17)
for j,(u,t) in enumerate(turbines):
    b = bd.turbine(250,angle=.35+1.7*j,tone='b8bdc9')
    b.vertical(0,0,-4,17,5.4,'e0a63a',5.4,8)
    stand(b,'Hywind',u,t,.2,haze=.14+.03*j)
u, top, size = (7.3,.38,.06) if wide else (-5.9,.386,.06)
x, z = lens.at(u,top,offing-1)
bd.put(helicopter(),'Helikopter',x,offing-1,z,.18,paint=True,haze=.08,sky=low_sky,scale=size/lens.scale(offing-1,z))

# Villages along the shore, small enough to show only when their windows are lit.
shore = city_parts()
for _ in range(16):
    middle = crew.uniform(-22,22)
    for _ in range(crew.randint(4,9)):
        x, z = lens.at(crew.gauss(middle,.5),skyline-crew.uniform(.02,.11)/lens.rise,offing+2)
        shore.block(x,offing+2,z,*[crew.uniform(.024,.04)/lens.scale(offing+2,z)]*3,'Cabin window')
shore.draw('Valley • Kystlys',0,0,0).visible_shadow = False

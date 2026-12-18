"""North Sea platform seen past a rocky headland. Loaded from landscapes.py.

The rig and support boats stay at one scale in both camera views.
"""
from math import radians
from hillside import aim_camera, key, lift, moments, pitch, solar_position

wide = 'wide' in args
distance, target, horizon = (205.,4.08,37.) if wide else (228.,4.6,43.)
# Leave space beside the crane for the suspended winch in the wide view.
sightline = 1.51 if wide else 0.
elevation = 14.
tilt = radians(elevation)
aim_camera(xyz(sightline,-distance*cos(tilt),target+distance*sin(tilt)),elevation,distance+87)
sea = -1.44
# The elevated eye sees over the old skyline. Carry the hazy bank and the
# low sun up to the new waterline, keeping the glow clear of the headlands.
edge_depth = distance+horizon*cos(tilt)-(sea-target)*sin(tilt)
waterline = focus*(horizon*sin(tilt)+(sea-target)*cos(tilt))/edge_depth
sun_z = solar_position('evening')[1]
raise_by = waterline+.84-(sun_z-3.76*cos(pitch)-lift)
sc.objects['Valley 0'].parent = sc.objects['Sun and sky']
for layer,d in [('Valley 0',71),('Afterglow',79)]:
    sc.objects[layer].delta_location.z = raise_by*(1+d/focus)/cos(pitch)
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

# The distant headlands enter the frame from opposite sides. Their crests
# overlap the hazy skyline but never cover the sun.
for side, edge, height, depth in [(-1,6.9,.4,horizon-1), (1,5.3,.62,horizon-1), (1,8.9,.35,horizon-2)]:
    profile = []
    for i in range(401):
        u = i/400
        x = side*(edge+u*(39-edge))
        z = height*(1.7*sin(min(1,u*2.9)*1.57)+.17*sin(1.4*x)+.06*sin(4.6*x))
        z+=height*min(1,u*8)*(.037*sin(8.3*x)+.022*sin(19*x)+.018*cos(39*x))
        profile.extend([xyz(x,depth,sea-.15), xyz(x,depth,sea+z)])
    far_mesh('Outer skerries', profile, [(i,i+2,i+3,i+1) for i in range(0,800,2)],
             atmosphere('Sea haze', [(0,5),(1,6)], .63 if depth == horizon-2 else .86))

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
p = at(-5.67,1.12,4.79)
rod(p,p+up*.115,2.02,steel,n=8)
rod(p+up*.12,p+up*.14,1.94,'Patina',n=8)
for y in (.05,1.85):
    rod(at(-4.91,y,3.61),at(-7.1,y,4.81),.083,gold)
    rod(at(-5.81,y,4.04),at(-5.81,y,4.81),.051,steel)

group('10  •  Helideck and accommodation fittings')
for i in range(8):
    alpha=i*pi/4
    a,b=[p+at(2*cos(t),2*sin(t),.099) for t in (alpha,alpha+pi/4)]
    rod(a,b,.039,gold,n=8)
    ball(a+up*.08,(.034,)*3,'Deck lamp')
    rod(a,a+up*.084,.016,steel,n=6)

# Punched window surrounds sit below the floor stringers.
for level,lit in enumerate(['011101','100101','110011','001110']):
    z = 3.91+.651*level
    block(-3.31,.25,z+.305,3.47,3.94,.054,'Aluminium')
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
        if not crew:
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
    lamp('Running light',pos(bridge-.065,-.383,z+.299),1.6*k,.093*k)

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

vessel(-8.85,7.94,1.026,-.28)
if wide:
    vessel(12.89,14.61,.771,pi+.263,crew=True)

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
    d=(-64+11*u if wide else -93+15*u)-t+sin(.817*x)*.967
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
for i in range(265 if wide else 247):
    x=rand(-coast_edge,coast_edge)
    t=rand(.16,21 if wide else 11+15*min(1,abs(x/span)))
    grass=choose([0,0,1,2,2,2])
    size=rand(.51,.981)
    for j in range(7):
        a=x+rand(-.789,.796)
        b=t+rand(-.612,.611)
        root=cliff(a,b)-up*.069
        tuft(root,size*rand(.67,1.21),.594,42,grass)
        if not grass and j%3==0:
            sea_oats(root,size*1.71)
        elif grass==2 and j%2==0:
            heath(root,size*1.14)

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

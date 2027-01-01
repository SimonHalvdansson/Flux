"""A farm-scale biogas works in the German hill country, run by landscapes.py."""
from math import radians
from country_homes import Frame, finish
from hillside import aim_camera, color, key, moments, foliage

wide = 'wide' in args
# Open up the pasture around the tanks and see across both lids to the farm.
distance, target = (164.,3.45) if wide else (196.,3.)
elevation = 12.8
angle = radians(elevation)
aim_camera(xyz(.35,-distance*cos(angle),target+distance*sin(angle)),elevation,350)
extent = 18 if wide else 15
yard = -1.65
east, north = xyz(1,0,0), xyz(0,1,0)
surface('Membrane', '56734b', .374, .091, ('486847',(.54,.57,1), .002))
surface('Weld', '506b48', .39)
surface('Silo panels', 'ddd0b6', .63, .04, ('b2a48e',(1.24,1.73,.604),.008))
surface('Rebate', '98836a')
surface('Zinc', 'bbc4c9', .33, .61, ('939ea1',(4,5,6),.002))
surface('Steel tube', 'd5dad7', .247, .63)
surface('Gas orange', 'dc651e', .36, .19)
surface('Black enamel', '334142', .33, .47)
surface('Chalk plaster', 'fbeacc', texture=('cdbba1',(2.5,3.6,3.2),.013))
surface('Kiln red', 'b45631', texture=('833b23',(4,3,6), .01))
surface('Pan tiles', 'a04322', texture=('79321c',(5,4,4), .008))
surface('Ridge tiles', 'c25c3a', texture=('92311c',(3,5,3), .008))
surface('Chestnut', '744021', texture=('462917',(9,8,1.6), .012))
surface('Larch', '865b34', texture=('473424',(5,8,1), .018))
surface('Fire glass', 'ce843c', .27, .34, glow=1.08)
surface('Warm transom', 'ffb764', .28, .21, glow=1.28)
surface('Smoked pane', '85502e', .32, .43, glow=.72)
surface('Farm windows', 'ce924d', .29, .48, glow=.85)
surface('Ochre track', 'd5b684', texture=('926e47',(7,7,11),.044))
surface('Limestone chippings', 'e4cda9', texture=('b18e60',(14,10,6), .046))
surface('Tracks', 'bfa16e', texture=('88673e',(9,7,8),.039))
surface('Headland', 'a5954b', texture=('49612d',(.44,.53,.51),.093))
surface('Summer meadow', '99a844', texture=('415225',(1.48,1.76,2),.163))
surface('Maize field', '736536', texture=('463919',(2.9,2.9,6),.083))


def tube(a,b,r,mat='Steel tube',n=12):
    ob=rod(a,b,r,mat,n=n)
    for face in ob.data.polygons[-2:]: face.use_smooth=False
    return ob


def pipe(points,r,mat='Steel tube'):
    start=points[0]
    for a,b,c in zip(points,points[1:],points[2:]):
        u,v=(a-b).normalized(),(c-b).normalized()
        radius=min(r*1.85,(a-b).length*.47,(c-b).length*.47)
        center=b+radius*(u+v)
        tube(start,b+radius*u,r,mat,16)
        def bend(i,j):
            t=i*pi/16
            radial=u*sin(t)+v*cos(t)
            return center-radius*radial+r*(radial*sin(j*pi/8)+u.cross(v)*cos(j*pi/8))
        grid_mesh('Return bend',8,16,bend,mat)
        start=b+radius*v
    tube(start,points[-1],r,mat,16)


def digester(x,d,r,wall,cap,label,access=False):
    # Round shoulders with a continuous tangent across the membrane seams.
    # The shell is split into connected strips for the mobile projector.
    rim=yard+wall
    sphere=(r*r+cap*cap)/(2*cap)
    sweep=atan2(r,sphere-cap)
    def at(a,rad,h):
        return xyz(x+rad*cos(a),d+rad*sin(a),h)
    def normal(a,t):
        b=sweep*(1-t)
        return xyz(cos(a)*sin(b),sin(a)*sin(b),cos(b))
    def dome(a,t):
        wave=.024*(.5+.5*cos(24*a))*sin(t*pi)**.64
        return xyz(x,d,rim+cap-sphere)+normal(a,t)*(sphere+wave)

    group('09  •  '+label)
    rows=16
    for k in range(12):
        def angle(i):
            return pi*(k+i/12)/6
        grid_mesh('Tank wall',12,1,
                  lambda i,j: at(angle(i),r-.044,yard-.092+j*(wall+.097)),'Silo panels')
        cap_strip=grid_mesh('Fitted membrane',12,rows,
                           lambda i,j:dome(angle(i),j/rows),'Membrane')
        cap_strip.data.normals_split_custom_set_from_vertices(
            [normal(angle(i),j/rows) for i in range(13) for j in range(rows+1)])
    tube(xyz(x,d,rim-.22),xyz(x,d,rim-.103),r+.233,'Zinc',72)

    group('10  •  '+label+' fittings')
    def bead(rad,h,thickness,mat,opening=0):
        def vertex(i,j):
            a,b=-pi/2+opening+i*(2*pi-2*opening)/144,j*pi/4
            return at(a,rad+thickness*cos(b),h+thickness*sin(b))
        grid_mesh('Rolled band',144,8,vertex,mat)

    for i in range(24):
        a=pi*i/12
        grid_mesh('Tarpaulin seam',1,rows,
                  lambda j,k:dome(a+(j-.5)*.0046,k/rows)+normal(a,k/rows)*.006,'Weld')
    for i in range(40):
        a=pi*i/20
        tube(at(a,r-.044,yard),at(a,r-.044,rim-.16),.014,'Rebate',6)
        if not access or i!=30:
            tube(at(a,r+.184,rim-.19),at(a,r+.184,rim+.495),.021,'Steel tube',8)
        if i%2==0:
            tube(at(a,r-.043,rim-.5),at(a,r+.182,rim-.19),.032,'Zinc',8)
    for f in [.27,.52,.77]: bead(r-.041,yard+f*wall,.012,'Rebate')
    # Leave an opening in both rails where the top flight meets the walk.
    gap=pi/48 if access else 0
    for z in [rim+.149,rim+.492]: bead(r+.184,z,.023,'Steel tube',gap)
    if access:
        for a in [-pi/2-gap,-pi/2+gap]:
            tube(at(a,r+.184,rim-.19),at(a,r+.184,rim+.495),.021,'Steel tube',8)
        for z in [rim+.149,rim+.492]:
            tube(at(-pi/2+gap,r+.184,z),xyz(x+.362,-7.937,z),.023)
    bead(r+.235,rim-.209,.039,'Zinc')
    bead(r-.034,yard+.092,.068,'Concrete')
    bead(r,rim,.041,'Black enamel')
    tube(xyz(x,d,rim+cap-.005),xyz(x,d,rim+cap+.067),.105,'Zinc')
    tube(xyz(x,d,rim+cap+.058),xyz(x,d,rim+cap+.127),.03)
    # Warm reflection of low sunlight on the membrane, most apparent at
    # the curved shoulder. Keep the working lights independent of it.
    reflection=lamp('Canvas sheen',xyz(x-r*1.58,d+r*.92,rim+cap+.56),0,
                    r*.962,'ffbf75',xyz(x,d,rim+cap*.35))
    for frame,phase in moments:
        key(reflection.data,'energy',r*r*{'dawn':19,'evening':35,'dusk':2.15}.get(phase,0),frame)
    for a in [-2.503,-1.19]:
        p=at(a,r+.115,rim-.306)
        tube(p,p+up*.101,.093,'Zinc')
        tube(p-up*.046,p,.076,'Amber')
        lamp('Inspection light',p-up*.12,8,.267,'ffc984',at(a,r+.347,rim-2.14))


digester(-3.68,-1.64,5.57,4.36,3.067,'West digester',access=True)
digester(4.42,5.97,4.49,4.53,2.47,'East digester')

# Two flights and a service landing tangent to the near tank.
group('10  •  Access stairs')
def flight(a,b,width,steps):
    direction=Vector((b.x-a.x,b.y-a.y,0))
    side=up.cross(direction.normalized())
    angle=atan2(direction.y,direction.x)
    for k in range(steps):
        p=a.lerp(b,(k+.5)/steps)
        box(p,(direction.length/steps+.033,width,.049),'Zinc',.006,angle)
    for sign in [-1,1]:
        u=a+side*(width*.488*sign)
        v=b+side*(width*.488*sign)
        for h,r in [(-.094,.05),(.31,.018),(.62,.024)]:
            tube(u+up*h,v+up*h,r,'Steel tube' if h>0 else 'Zinc',8)
        for j in range(5):
            p=u.lerp(v,j/4)
            tube(p-up*.113,p+up*.623,.022,'Zinc',8)


flight(xyz(-8.4,-6.57,yard+.07),xyz(-5.87,-7.59,1.39),.721,17)
walk=yard+4.36-.103
flight(xyz(-5.07,-7.53,1.39),xyz(-4.09,-7.714,walk),.71,7)
slab(-8.542,-6.566,yard+.014,1.046,.937,.133,'Concrete')
for x,z,d,length in [(-5.45,1.39,-7.556,.956),(-3.68,walk,-7.714,.702)]:
    slab(x,d,z-.054,.903,length,.097,'Zinc')
    for offset in [-.362,.362]:
        slab(x+offset,-7.937,yard-.038,.234,.251,.211,'Concrete')
        tube(xyz(x+offset,-7.937,yard),xyz(x+offset,-7.937,z+.621),.032,'Zinc')
        tube(xyz(x+offset,-7.937,z-.83),xyz(x+offset,d+.24,z-.074),.032,'Zinc',8)
    for h in [.313,.621]:
        tube(xyz(x-.362,-7.937,z+h),xyz(x+.362,-7.937,z+h),.023)
    slab(x,-8.049,z-.086,.247,.062,.087,'Amber')
    lamp('Landing',xyz(x,-8.036,z-.23),9,.294,'ffbd67')

# Pipe manifold, inspection ports, relief stacks and instrument boxes.
group('09  •  Pump station')
for x,d in [(-.148,-7.36),(3.16,1.13)]:
    tube(xyz(x,d,yard),xyz(x,d,3.29),.104)
    tube(xyz(x,d,3.29),xyz(x,d,3.42),.133,'Zinc')
    rod(xyz(x,d,3.42),xyz(x,d,3.51),.167,'Steel tube',.041,16)
slab(-1.229,-7.669,yard+.031,2.574,1.88,.246,'Concrete')
slab(-1.116,-7.672,yard+.583,1.452,.533,1.023,'Black enamel')
group('10  •  Valves')
pipe([xyz(-2.18,-7.729,yard),xyz(-2.18,-7.729,1.021),xyz(-.631,-7.729,1.021),
      xyz(-.631,-5.37,1.021)],.173,'Gas orange')
for h in [-1.217,.471]:
    tube(xyz(-2.18,-7.729,h),xyz(-2.18,-7.729,h+.082),.202,'Chestnut')
for x in [-1.657,-.978]:
    tube(xyz(x,-7.729,1.021),xyz(x+.079,-7.729,1.021),.207,'Gas orange')
pipe([xyz(-2.333,-8.346,yard+.128),xyz(-2.333,-8.346,-.81),
      xyz(-1.539,-8.346,-.81),xyz(-1.539,-8.346,.085),
      xyz(-.321,-8.346,.085),xyz(-.321,-7.729,.085)],.059)
# A common header takes all three short valve branches up to the orange main.
tube(xyz(-1.741,-7.729,.085),xyz(-.304,-7.729,.085),.075)
tube(xyz(-1.086,-7.729,.085),xyz(-1.086,-7.729,1.021),.079)
for u in [-1.704,-1.083,-.532]:
    tube(xyz(u,-8.024,yard+.173),xyz(u,-8.024,-.546),.146,'Steel tube',16)
    for h in [yard+.292,-.662]:
        tube(xyz(u,-8.024,h),xyz(u,-8.024,h+.071),.167,'Zinc')
    pipe([xyz(u,-8.024,-.56),xyz(u,-8.024,.085),xyz(u,-7.729,.085)],.069)
    tube(xyz(u,-8.106,-.792),xyz(u,-8.29,-.792),.046,'Zinc')
    tube(xyz(u,-8.29,-.792),xyz(u,-8.361,-.792),.091,'Gas orange')
    tube(xyz(u,-8.024,-.339),xyz(u,-8.11,-.339),.079,'Black enamel')
    tube(xyz(u,-8.11,-.339),xyz(u,-8.133,-.339),.062,'Chalk plaster')
lamp('Manifold',xyz(-1.094,-8.78,.23),7,.337,'ffba74',xyz(-1.09,-7.673,-.795))
for x in [-2.67,.3]:
    slab(x,-7.91,yard-.018,.614,.596,.124,'Concrete')
    slab(x,-7.91,yard+.478,.49,.42,.963,'Chalk plaster')
    slab(x,-8.13,yard+.577,.351,.022,.471,'Zinc')
    slab(x,-8.157,yard+.618,.147,.014,.076,'Black enamel',0)


def brickwork():
    # Local X + Y wraps the brick courses around the corner of the engine room.
    graph=material('Kiln red').node_tree
    coords=graph.nodes.new('ShaderNodeTexCoord').outputs['Object']
    horiz=graph.nodes.new('ShaderNodeVectorMath')
    horiz.operation='DOT_PRODUCT'
    horiz.inputs[1].default_value=(1,1,0)
    graph.links.new(coords,horiz.inputs[0])
    split=graph.nodes.new('ShaderNodeSeparateXYZ')
    graph.links.new(coords,split.inputs[0])
    axes=graph.nodes.new('ShaderNodeCombineXYZ')
    graph.links.new(horiz.outputs['Value'],axes.inputs[0])
    graph.links.new(split.outputs['Z'],axes.inputs[1])
    brick=graph.nodes.new('ShaderNodeTexBrick')
    graph.links.new(axes.outputs[0],brick.inputs[0])
    for key_name,tone in [('Color1','9c4f31'),('Color2','74381e'),('Mortar','b18862')]:
        brick.inputs[key_name].default_value=color(tone)
    for key_name,value in [('Scale',1),('Brick Width',.231),('Row Height',.106),
                           ('Mortar Size',.006),('Mortar Smooth',.026)]:
        brick.inputs[key_name].default_value=value
    bs=graph.nodes['Principled BSDF']
    graph.links.new(brick.outputs[0],bs.inputs['Base Color'])
    bump=graph.nodes['Bump']
    graph.links.new(brick.outputs['Fac'],bump.inputs['Height'])
    bump.invert=True


brickwork()


def farmhouse(x,d,z,theta,w,length,wall,rise,engine=False,barn=False):
    s,c=sin(theta),cos(theta)
    def at(a,b,h):
        return xyz(x+a*c-b*s,d+a*s+b*c,z+h)
    def block(a,b,h,dx,dy,dz,m,edge=0):
        return box(at(a,b,h),(dx,dy,dz),m,edge,theta-yaw)
    def beam(a,b,r,m):
        tube(at(*a),at(*b),r,m,8)

    half=w/2
    peak=wall+rise
    eave=.245 if engine else .114
    section=[(-half,-.153),(half,-.153),(half,wall),(0,peak),(-half,wall)]
    group(('09' if engine else '10')+'  •  Farm buildings')
    shell=mesh('Engine room' if engine else 'Fachwerk',
               [(a,b,h) for b in [0,length] for a,h in section],
               [(0,1,2,3,4),(9,8,7,6,5)]+[(j,j+5,(j+1)%5+5,(j+1)%5) for j in range(5)],
               'Kiln red' if engine else 'Chalk plaster')
    shell.location=at(0,0,0)
    shell.rotation_euler.z=theta-yaw
    block(0,length/2,.097,w+.059,length+.059,.224,'Concrete',.013)
    pitch=atan2(rise,half)
    span=(half+eave)/cos(pitch)
    for sign in [-1,1]:
        roof=block(sign*(half+eave)/2,length/2,peak+.034-span*sin(pitch)/2,
                   span,length+2*eave,.118,'Pan tiles',.019)
        roof.rotation_euler.y=sign*pitch

    group('10  •  Roof tiles and carpentry')
    beam((0,-eave,peak+.108),(0,length+eave,peak+.108),.098 if engine else .052,'Ridge tiles')
    for sign in [-1,1]:
        tip=sign*(half+eave)
        hem=peak-span*sin(pitch)
        beam((0,-eave-.021,peak+.037),(tip,-eave-.021,hem+.037),
             .069 if engine else .038,'Chalk plaster' if engine else 'Chestnut')
        if engine:
            beam((tip,-eave,hem),(tip,length+eave,hem),.083,'Zinc')
            for offset in [.144,length-.144]:
                beam((sign*(half+.079),offset,.037),(sign*(half+.079),offset,hem),.062,'Zinc')
            for j in range(15):
                t=(j+.79)/15
                beam((tip*t,-eave,peak+.111-span*t*sin(pitch)),
                     (tip*t,length+eave,peak+.111-span*t*sin(pitch)),.022,'Ridge tiles')
            for j in range(44):
                b=-eave+(length+2*eave)*j/43
                beam((0,b,peak+.111),(tip,b,hem+.111),.033,'Ridge tiles')
        else:
            for j in range(15):
                b=-eave+(length+2*eave)*j/14
                beam((0,b,peak+.103),(tip,b,hem+.103),.012,'Ridge tiles')
    if engine:
        block(.492,length*.73,peak+.107,.377,.401,1.045,'Chalk plaster',.016)
        block(.492,length*.73,peak+.624,.462,.476,.126,'Zinc')
        block(.492,length*.73,peak+.758,.273,.281,.148,'Slate')
        block(-1.231,-.443,.016,1.503,.899,.178,'Concrete',.022)
        block(half+.31,length-.613,.001,.671,1.102,.157,'Concrete',.014)
    else:
        block(0,length*.68,peak+.105,.224,.21,.396,'Clinker')
        block(0,length*.68,peak+.31,.282,.264,.067,'Slate')
        for j in range(7):
            a=half*(j/3-1)
            h=peak-rise*abs(a)/half
            block(a,-.034,h/2,.076,.06,h,'Chestnut')
        for h in [.17,wall*.786,wall,wall+.45*rise]:
            block(0,-.047,h,w*(1-max(0,h-wall)/rise),.076,.074,'Chestnut')
        for sign in [-1,1]:
            beam((0,-.092,peak),(half*sign,-.092,wall),.047,'Chestnut')
            beam((half*sign,-.08,wall),(half*sign*.336,-.08,wall*.12),.048,'Chestnut')
            if barn:
                # The long threshing barn has dark vertical boarding over
                # a stone footing, with a pair of sliding doors in the centre.
                block(sign*half,length/2,wall*.49,.081,length,wall*.98,'Larch')
                for j in range(27):
                    block(sign*(half+.043),(j+.5)*length/27,wall*.517,.046,.021,
                          wall*.882,'Chestnut')
                block(sign*(half+.081),length*.5,wall*.45,.067,1.076,wall*.894,'Chestnut')
                block(sign*(half+.132),length*.5,wall*.45,.047,.031,wall*.894,'Larch')
                block(sign*(half+.087),length*.5,wall*.94,.136,1.381,.087,'Zinc')
                block(sign*half,length/2,.113,.151,length,.271,'Concrete')
                continue
            block(sign*half,length/2,wall*.817,.071,length,.085,'Chestnut')
            for j in range(10):
                block(sign*half,j*length/9,wall*.5,.071,.078,wall,'Chestnut')

    def window(center,bottom,width,height,side=0,door=False):
        # Flush inset panes with a shared transom and narrow timber frames.
        def panel(offset,h,a,b,depth,m):
            if side: block(side*(half+depth),center+offset,bottom+h,.047,a,b,m)
            else: block(center+offset,-depth,bottom+h,a,.047,b,m)
        frame=.063 if engine else .033
        panel(0,height/2,width+frame*3,height+frame*3,.048,'Chestnut')
        panel(0,height/2,width,height,.081,'Fire glass' if engine else
              choose(['Farm windows','Smoked pane','Blue glass']))
        if engine:
            panel(0,height*.826,width,height*.348,.093,'Warm transom')
            panel(0,height*.137,width,height*.274,.094,'Smoked pane')
            panel(0,height*.5,width,height,.103,glazing)
            for sign in [-1,1]:
                panel(sign*width*.248,height*.502,.022,height,.116,'Larch')
            panel(0,height/2,frame,height,.124,'Chestnut')
            panel(0,height*.653,width,frame,.131,'Chestnut')
            panel(0,height*.269,width,.037,.131,'Chestnut')
            for sign in [-1,1]:
                panel(sign*(width*.5+frame*.51),height/2,frame,height+.121,.132,'Chestnut')
            panel(0,-.064,width+.23,.089,.139,'Chalk plaster')
            if door:
                panel(0,height*.138,width,.27*height,.103,'Larch')
                panel(.167,height*.463,.149,.038,.178,'Brass')
            if side:
                lamp('Engine glow',at(side*(half+.27),center,bottom+.327),8,.65,'ffb365',
                     at(side*(half+.91),center,0))
            else:
                lamp('Porch',at(center,-.213,bottom+.437),11,.65,'ffb365',at(center,-1.207,0))
        else:
            panel(0,height*.569,width,.032,.111,'Chestnut')
            panel(0,height/2,.026,height,.118,'Chestnut')
    if engine:
        window(-1.231,.101,1.031,1.991,door=True)
        window(.804,.741,1.151,1.328)
        window(0,wall+.387,.483,.642)
        for b in [1.32,3.604,5.876]:
            window(b,.741,1.151,1.328,1)
        window(length-.613,.071,.734,1.943,1,True)
        block(-.279,-.19,2.333,.201,.273,.177,'Black enamel')
        block(-.279,-.213,2.223,.137,.163,.096,'Light')
        lamp('Porch light',at(-.279,-.348,2.169),12,.356,'ffbb7a',at(-.279,-.138,.378))
        for b in [.382,2.791,5.117,7.018]:
            block(half+.027,b,wall-.196,.183,.111,.308,'Chestnut')
    else:
        block(0,-.083,wall*.37,.587,.05,.746*wall,'Chestnut')
        sign=1 if theta<0 else -1
        bays=[.139,.283,.862] if barn else [.151,.387,.627,.864]
        for bay in bays:
            window(bay*length,wall*.273,.373,.429,sign)
        window(-w*.242,wall*.331,.301,.345)
        window(w*.242,wall*.331,.301,.345)
        lamp('Courtyard',at(-.73,-.51,.88),8,.44,'ffcf98')
        lamp('Lantern',at(.407,-.217,.872),3,.247,'ffaa51',at(.156,-.016,.446))


farmhouse(3.246,-9.138,yard,-.614,5.42,7.71,2.887,1.926,True)


def natural_height(x,d):
    front=max(0,-d-10)
    slope=min(1,front*.117)
    hill=min(1,max(0,(d-8)*.058))
    far=min(1,max(0,(d-26)*.061))
    undulation=.31*sin(.31*x+.21*d)+.23*cos(.36*x-.17*d)+.29*sin(.26*d)
    base=yard-.062-front*.132+slope*(.154*sin(.48*d+.14*x)+.147*sin(.33*x))
    upland=hill*hill*(3-2*hill)*(3.158+.23*sin(.28*x+.11*d))
    upland+=far*(undulation+.159*sin(.173*d+.51*x)+.382*exp(-.083*(x+8.46)**2))
    # A brow behind the farm, nearer on the right, where the land falls into the valley.
    fall=max(0,d-32.7+1.3*(exp(x-2.5)-1)/(exp(x-2.5)+1))
    return base+upland-fall*fall*.087


# Stagger the farmstead along the contours. The threshing barn sits at the
# end of the tractor lane, in the gap above the two digester caps.
holdings = [
    (-1.62,27.45,-.944,2.794,4.35,1.285,1.118,True),
    (-7.31,26.91,.817,2.276,3.306,1.145,.904,False),
    (-13.54,21.25,.792,3.29,4.362,1.326,1.124,False),
    (13.85,20.3,-.733,2.862,4.76,1.231,1.116,False),
]
terraces = []
for x,d,theta,w,l,*_ in holdings:
    c,s=cos(theta),sin(theta)
    u,v=x-s*l/2,d+c*l/2
    terraces.append((u,v,c,s,w/2,l/2,natural_height(u,v)))


def ground(x,d):
    # A level apron below each foundation eases into the sloping meadow.
    z=natural_height(x,d)
    if 15<d<36:
        for u,v,c,s,w,l,h in terraces:
            a,b=x-u,d-v
            edge=max(abs(a*c+b*s)-w,abs(b*c-a*s)-l)
            if edge<2:
                t=min(1,(2-edge)/1.65)
                z+=(h-z)*t*t*(3-2*t)
    return z


def field(x,d,h=0):
    return xyz(x,d,ground(x,d)+h)


def distant(name,tone,shade):
    m=surface(name,tone,texture=(shade,(.93,2,2),.063))
    graph=m.node_tree
    pos=graph.nodes.new('ShaderNodeNewGeometry')
    depth=graph.nodes.new('ShaderNodeVectorMath')
    depth.operation='DOT_PRODUCT'
    depth.inputs[1].default_value=north
    graph.links.new(pos.outputs['Position'],depth.inputs[0])
    fade=graph.nodes.new('ShaderNodeMapRange')
    fade.interpolation_type='SMOOTHSTEP'
    fade.inputs['From Min'].default_value=25
    fade.inputs['From Max'].default_value=59
    fade.inputs['To Max'].default_value=.107
    graph.links.new(depth.outputs['Value'],fade.inputs['Value'])
    haze=graph.nodes.new('ShaderNodeEmission')
    tones={'dawn':'bba7a1','day':'b8cddf','evening':'c6bebf','dusk':'bd83a2','night':'435590'}
    for f,phase in moments:
        key(haze.inputs[0],'default_value',color(tones[phase]),f)
    mix=graph.nodes.new('ShaderNodeMixShader')
    graph.links.new(fade.outputs[0],mix.inputs[0])
    graph.links.new(graph.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    graph.links.new(haze.outputs[0],mix.inputs[2])
    graph.links.new(mix.outputs[0],graph.nodes['Material Output'].inputs['Surface'])
    return m


group('11  •  Lower Saxony')
pastures=[distant('Hayfield','9eaa49','65772c'), distant('Barley','e3b454','b9963d'),
          distant('Clover','809338','4e6827'),distant('Beech wood','43602e','273c2c')]
distant('Stubble','cda353','af853a')
distant('Furrow','9a833e','80682c')


def boundary(x,i):
    limits=(8,23,30,37.3,44.6,50.3,61)
    return limits[i]+1.72*sin(.225*x+i*1.36)+.094*x*(-1)**i


def plot(i):
    def vertex(j,k):
        cut=2.56*sin((i+k/50)*1.093)
        x=cut+(j-100)*(.36+(-.01 if j>100 else .01)*cut)
        d=boundary(x,i)*(1-k/50)+boundary(x,i+1)*k/50
        return field(x,d)
    ob=grid_mesh('Contour field',200,50,vertex,pastures)
    patterns=[(2,0),(0,2),(1,0)]
    for face in ob.data.polygons:
        face.material_index=patterns[i][face.index>=5000]


for i in range(3): plot(i)


# Parallel harvesting passes along the contours of the barley field.
for n in range(42):
    def wheel_marks(j,k):
        t=(n+.363+(k-.5)*(.47 if n%5 else .75))/42
        cut=2.56*sin((2+t)*1.093)
        x=cut-(.106+j*.512)
        d=boundary(x,2)*(1-t)+boundary(x,3)*t
        return field(x,d,.013)
    grid_mesh('Stubble rows',64,1,wheel_marks,'Stubble' if n%5 else 'Furrow')

grid_mesh('Farm pasture',336,275,
          lambda i,j:field(-36+i*72/336,-79+(79+boundary(-36+i*72/336,0))*j/275),
          'Summer meadow')
for x,d,theta,w,l,h,g,barn in holdings:
    farmhouse(x,d,ground(x,d)-.047,theta,w,l,h,g,barn=barn)


# A two-rut tractor lane makes a broad turn across the meadow and rejoins
# the gravel apron between the engine-room door and the digester steps.
knots=[(-44,-70),(-35,-60),(-27,-50),(-18,-42),(-12,-34),(-5.4,-25.6),(-.14,-19.8),
       (1.132,-16.34),(-.722,-13.1),(-5.92,-10.4),(-10.09,-8.47),
       (-13.22,-3.44),(-13.86,3.9),(-11.53,14.34),(-6.18,24.1),(-1.62,27.45),(1.6,29.77)]


def lane(t):
    i=min(len(knots)-3,int(t)+1)
    f=t-(i-1)
    p,a,b,q=[Vector(v) for v in knots[i-1:i+3]]
    return a+.5*f*((b-p)+f*((2*p-5*a+4*b-q)+f*(3*(a-b)-p+q)))


def verge(t,offset,h):
    t=max(0,min(t,len(knots)-3))
    u=lane(t+.001)-lane(t-.001)
    x,d=lane(t)+Vector((u.y,-u.x)).normalized()*offset
    return field(x,d,h)


group('11  •  Tractor lane')
for center,width,h,tone in [(0,2.45,.042,'Tracks'),(0,2.25,.059,'Ochre track'),
                            (-.731,.591,.074,'Limestone chippings'),(.731,.591,.074,'Limestone chippings'),
                            (0,.326,.074,'Headland')]:
    grid_mesh('Wheel tracks',10,364,
              lambda i,j:verge(j*(len(knots)-3)/364,
              center+(i/10-.5)*width*(1+.051*sin(1.92*j)+.033*sin(4.761*j)),h),tone)


rng.seed(793)
chippings=Batch(['Rebate','Concrete','Chalk plaster'])
for j in range(923):
    t=rand(2.683,8.337)
    side=choose([-1,1])
    p=verge(t,side*rand(.351,1.18),.068)
    r=rand(.013,.047)
    a,b=east*r,north*r*1.24
    chippings.face([p-a-b,p+a-b,p+up*.71*r],j%3)
    chippings.face([p+a-b,p+a+b,p+up*.71*r],j%3)
    chippings.face([p-a+b,p-a-b,p+up*.71*r],j%3)
chippings.flush('Gravel')


def lane_distance(x,d):
    return min((x-u)**2+(d-v)**2 for u,v in lane_samples)**.5


def footpath_x(d):
    # Follow the diagonal from the engine-room threshold to the gravel verge.
    return 1.62+(d+9.304)*sin(.614)/cos(.614)


lane_samples=[lane(i/24) for i in range((len(knots)-3)*24+1)]
for j in range(7):
    p=field(-10.95+j*1.19,-18.56-.33*j,-.056)
    box(p+up*.571,(.121,.113,1.142),'Larch',.016,-yaw+.17*sin(j))
    if j:
        for h in [.361,.847]:
            tube(last+up*h,p+up*h,.018,'Zinc',6)
    last=p
for j in range(1,4):
    p=field(-3.817+.116*j,-20.55+1.626*j,-.056)
    box(p+up*.571,(.121,.113,1.142),'Larch',.016,-yaw+.17*sin(j))
    for h in [.361,.847]:
        tube(last+up*h,p+up*h,.018,'Zinc',6)
    last=p
for i in range(8):
    d=-9.304-i*.356
    box(field(footpath_x(d),d,.016),(1.217,.422,.178),'Concrete',.017,-yaw-.614)
for j in range(3):
    slab(-8.58,-7.206-.342*j,yard-.039,.867,.329,.174,'Concrete',.016)
for x,d in [(1.754,-10.89),(-7.93,-7.94)]:
    p=field(x,d)
    tube(p,p+up*.617,.064,'Black enamel')
    tube(p+up*.617,p+up*.741,.063,'Amber')
    tube(p+up*.741,p+up*.791,.088,'Black enamel')
    lamp('Yard bollard',p+up*.68,6,.163,'ffc577')


# Leafy hedges follow the field contours all the way up to the skyline.
group('11  •  Orchards and farm woods')
surface('Poplar', '627b38', texture=('26391e',(8,9,7),.157))
surface('Lime', '7b923e', texture=('29451e',(9,7,6),.146))
surface('Apple', '698231', texture=('34491f',(8,7,8),.166))
surface('Buckthorn', '7a8f33', texture=('38481f',(7,7,8),.118))
surface('Hydrangea', 'faf3dc', texture=('cebe89',(8,9,9),.086))
surface('Hedgerow', '648233', texture=('324918',(7,7,8),.118))
woods=Batch(['Poplar','Lime','Apple','Buckthorn','Hydrangea',pastures[3],'Hedgerow'])
leaf_colors=[foliage('Grove '+h,h) for h in ('7f8d38','bbc870','455927','97ad43','657929')]
leaf_spray=Batch(leaf_colors)
still_spray=Batch(leaf_colors)


def crown(p,w,h,shade=0,tips=0,wind=False):
    # Each lobed volume has a continuous silhouette. A few loose sprays
    # stand proud of the denser interior to catch warm slanting sunlight.
    m,n=8,4
    turn=rand(0,pi)
    k=len(woods.vs)
    woods.vs.append(p-up*h)
    for j in range(1,n):
        v=pi*(j/n-.5)
        for i in range(m):
            a=2*pi*i/m
            r=rand(.76,1.226)+.172*sin(3*a+v*4+turn)
            woods.vs.append(p+xyz(w*cos(v)*cos(a),w*cos(v)*sin(a),h*sin(v))*r)
            u=k+1+(j-1)*m+i
            t=k+1+(j-1)*m+(i+1)%m
            woods.fs.append((k,t,u) if j==1 else (u-m,t-m,t,u))
            woods.ids.append(shade)
    top=len(woods.vs)
    woods.vs.append(p+up*h)
    for i in range(m):
        woods.fs.append((top-m+i,top-m+(i+1)%m,top))
        woods.ids.append(shade)
    sprays=leaf_spray if wind else still_spray
    for i in range(tips):
        a=rand(0,2*pi)
        slope=rand(-.83,.97)
        extent=w*sqrt(1-slope*slope)*rand(.817,1.121)
        root=p+xyz(extent*cos(a),extent*sin(a),h*slope)
        size=rand(.217,.493)*w
        tone=choose([2,2,4,0,0,3,1])
        for u in [a-.56,a,a+.81]:
            ray=xyz(cos(u),sin(u),rand(-.61,1.08))
            side=ray.cross(north-up*.178).normalized()*size*.272
            mid=root+ray*size*.462+up*size*.146
            sprays.face([root,mid-side,root+ray*size,mid+side],tone)


def tree(x,d,h,poplar=False,wind=False):
    p=field(x,d,-.087)
    bend=rand(-.066,.066)
    tip=p+xyz(bend*h,.063,h*.881)
    knee=p+xyz(.026*h,.037,h*.187)
    trunk=h*(.021 if poplar else .036)
    rod(p,knee+up*.035,trunk,'Bark',trunk*.73,9)
    rod(knee,tip,trunk*.73,'Bark',.014,8)
    if poplar:
        for i in range(33):
            t=i/32
            a=i*2.41
            w=h*(.026+.039*sin(pi*t))
            seed=p.lerp(tip,.25+.76*t)
            q=seed+xyz(w*cos(a),w*sin(a),.052*h)*(1-.56*t)
            crown(q,w*1.027,h*(.105-.034*t),0,34,wind)
        return
    for i in range(16):
        a=i*2.389
        v=xyz(cos(a),sin(a),0)
        limb=knee.lerp(tip,rand(.066,.34))
        bud=p.lerp(tip,.483+i*.034)+v*h*(.263-.012*i)
        fork=limb.lerp(bud,.497)+v*.051*h
        rod(limb,fork,.013*h,'Bark',.009*h,7)
        rod(fork,bud,.009*h,'Bark',.006,7)
        for j in range(5):
            q=bud+xyz(rand(-.106,.106),rand(-.112,.112),rand(-.05,.114))*h
            w=rand(.057,.111)*h
            crown(q,w,w*rand(.9,1.27),1 if i%3 else 2,19,wind)


def hedge_clear(x,d,r):
    if d<30 and lane_distance(x,d)<1.37+r: return False
    return all(abs((x-u)*c+(d-v)*s)>w+r+.18 or abs((d-v)*c-(x-u)*s)>l+r+.18
               for u,v,c,s,w,l,_ in terraces)


rng.seed(8591)
# As many draws as the wood that stood on the ridge, which leaves the trees of the farm as they were.
rng.getrandbits(32*207640)
for j in range(315):
    x=-31.5+j*.201
    if sin(.539*x+4.24)<-.154: continue
    d=boundary(x,2)+rand(-.33,.33)
    r=rand(.105,.222)
    if not hedge_clear(x,d,r): continue
    crown(field(x,d,.065),r,r*rand(.8,1.43),5)
    if rand(0,1)<.17:
        crown(field(x,d,.276),.18,rand(.14,.311),5)
rng.getrandbits(32*34002)
for x,d,h in [(-7.21,30.45,4.376),(-6.02,30.91,4.273),(-4.83,30.32,4.387),
              (13.12,25,4.944),(14.49,26.1,4.88),(15.61,26.9,4.33)]:
    tree(x,d,h,True,True)
for x,d,h in [(-12.78,25.41,2.9),(-10.93,23.04,3.15),(-10.77,24.6,3.551),
              (-4.54,22.93,1.249),(-3.31,23.74,1.494),(-3.21,32.21,3.11),
              (3.49,27.59,2.672),(5.72,27.15,2.512),(7.29,25.86,2.214),
              (8.92,23.42,3.012),(10.322,23.85,2.891),(12.721,23.8,3.627),
              (-12.84,17.45,2.837),(-11.15,20.21,1.944),(-15.85,7.13,3.464)]:
    tree(x,d,h)
if wide:
    for x,d,h in [(-14.91,-5.72,5.73),(-17.431,-3.54,6.67),(-15.471,7.282,5.01),
                  (13.44,-3.73,4.837),(16.524,2,6.138),(12.82,7.22,4.831)]:
        tree(x,d,h,wind=True)
rng.seed(8765)
for i in range(183):
    x=rand(-16,16)
    d=20.13+.633*sin(x*.54)
    r=rand(.141,.32)
    if abs(x)<4.5 or not hedge_clear(x,d,r): continue
    crown(field(x,d,r*.31),r,r*rand(.63,1.1),6,6)
for x,d in [(-12.73,23.14),(-8.736,23.8),(-4.38,22.34),(.461,24.69),
            (4.72,23.703),(8.34,24.387),(11.537,18.03)]:
    for j in range(16):
        u,v=x+rand(-.873,.827),d+rand(-.354,.341)
        r=rand(.081,.243)
        if not hedge_clear(u,v,r): continue
        crown(field(u,v,r*.267),r,r*.857,6,9)


def thicket(x,d,size,flower=False):
    p=field(x,d)
    crown(p+up*.141*size,.451*size,.397*size,3)
    for i in range(33):
        a=i*2.41
        r=rand(.166,.48)
        q=p+xyz(r*cos(a),r*sin(a),.692-.841*r)*size
        w=rand(.125,.24)*size
        crown(q,w,w*1.11,3,29,True)
        if flower and i%3:
            crown(q+xyz(.31*w,-w*.684,w*.581),.428*w,.471*w,4)


for x,d,h,f in [(-10.16,-4.57,1.113,0),(-9.91,-5.27,1.08,0),
                (-9.49,-5.91,.824,0),(-3.616,-8.315,.476,0),
                (3.44,-10.51,.795,0),(4.13,-10.82,.923,0),(5.313,-11.72,1.302,1),
                (6.803,-10.408,.904,0),(8.541,-8.648,.773,0),(11.4,-6.212,1.367,1),
                (12.46,-5.931,.902,0),(13.041,-5.589,.792,0),(-15.74,-6.33,1.113,0)]:
    thicket(x,d,h,f)
if wide:
    # Fruit trees along the field edges, out of the portrait picture.
    for x,d,h in [(-30.3,21.6,2.3),(-28.2,22.3,2.6),(-26.1,22.9,2.2),(-24,23.4,2.5),(-21.9,23.8,2.1),
                  (17.4,25.2,2.4),(19.3,24.1,2.1),(21.2,23.1,2.5),(23.2,22,2.3),(25.2,21.1,2.6),(27.2,20.1,2.2)]:
        tree(x,d,h)
foliage_mesh=woods.flush('Orchard canopies')
foliage_mesh.data.polygons.foreach_set('use_smooth',[True]*len(foliage_mesh.data.polygons))
still_spray.flush('Summer leaves')
leaf_spray.flush('Wind • Poplar leaves')


# Harvest behind the tanks: round bales, a tractor on its way to the farm and a few cows.
group('11  •  Harvest')
surface('Straw','dcb65f',texture=('a57f38',(9,9,14),.06))
surface('Tractor green','3f7a35',.4)
surface('Fender yellow','e2b32f',.45)
surface('Tyres','2f302e',.8)
surface('Red coat','9a4f2c',.7)
surface('White coat','efe6d8',.75)
surface('Muzzle','4a3a33',.7)
harvest=Batch(['Straw','Tractor green','Fender yellow','Tyres','Smoked pane','Red coat','White coat','Muzzle','Larch','Zinc'])
STRAW,GREEN,YELLOW,TYRE,PANE,RED,WHITE,DARK,PLANK,METAL=range(10)


def axes(p,q,m):
    """Axes of something that stands between two points of the slope: metres ahead, left and up."""
    ahead=(q-p).normalized()
    left=up.cross(ahead).normalized()
    over=ahead.cross(left)
    base=p.lerp(q,.5)
    return lambda a,b,h: base+(ahead*a+left*b+over*h)*m


def crate(at,a,b,h,tone,taper=1.):
    k=len(harvest.vs)
    harvest.vs.extend(at(a[i]*(1 if j==0 else taper)+(0 if j==0 else (1-taper)*(a[0]+a[1])/2),b[n],h[j])
                      for j in (0,1) for i,n in ((0,0),(1,0),(1,1),(0,1)))
    for f in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
        harvest.fs.append(tuple(k+i for i in f))
        harvest.ids.append(tone)


def drum(at,a,b,h,r,w,tone,cap=None,n=14):
    """A wheel or a bale. Its axis points to the left."""
    k=len(harvest.vs)
    harvest.vs.extend(at(a+r*cos(2*pi*i/n),b+side*w/2,h+r*sin(2*pi*i/n)) for side in (1,-1) for i in range(n))
    for i in range(n):
        harvest.fs.append((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i))
        harvest.ids.append(tone)
    harvest.fs.extend((tuple(k+i for i in reversed(range(n))),tuple(k+n+i for i in range(n))))
    harvest.ids.extend([tone if cap is None else cap]*2)


bales=[(-29,31.4),(-26.4,32.3),(-23.7,31),(-21,32.1),(-18.4,31.7),(-15.8,32.5),(-10.4,32),(-8.8,31.2),
       (-10.7,9.2),(-9.8,12.4),(-20.4,13.6),(-23.2,11.2),(-24.6,15.7),(-18.6,17.4),
       (10.2,16.4),(11.7,17.5),(12.9,15.8),(17.2,17.6),(19.4,15.3),(21.8,17.9)]
for i,(x,d) in enumerate(bales):
    a=.4+2.4*i%pi
    r=.24
    at=axes(field(x-.2*cos(a),d-.2*sin(a),-.01),field(x+.2*cos(a),d+.2*sin(a),-.01),1.)
    drum(at,0,0,r*.96,r,.41,STRAW,n=16)


def on_lane(d):
    """The point where the tractor lane reaches this depth behind the tanks."""
    a,b=(min((abs(lane(i/40)[1]-e),i/40) for i in range(12*40,(len(knots)-3)*40+1))[1] for e in (d-.35,d+.35))
    return verge(a,-.05,.075),verge(b,-.05,.075)


# The tractor is 4.4 m long at the scale of the barns, and pulls a flat trailer with bales.
at=axes(*on_lane(19.4),.31)
for a,b,r,w in ((0,.9,.88,.55),(0,-.9,.88,.55),(2.45,.85,.6,.42),(2.45,-.85,.6,.42)):
    drum(at,a,b,r,r,w,TYRE)
    for side in (-1,1): drum(at,a,b+side*w*.51,r,r*.55,.03,YELLOW,n=10)
crate(at,(-.35,2.9),(-.3,.3),(.55,1.05),TYRE)
crate(at,(.95,3.1),(-.42,.42),(1.,1.75),GREEN)
crate(at,(3.1,3.16),(-.34,.34),(1.05,1.6),TYRE)
crate(at,(-.55,1.),(-.75,.75),(1.1,1.6),GREEN)
crate(at,(-.5,.95),(-.72,.72),(1.6,2.6),PANE,.86)
crate(at,(-.62,.95),(-.8,.8),(2.6,2.76),GREEN,.94)
for side in (-1,1): crate(at,(-.95,.75),(.62*side,1.18*side) if side>0 else (-1.18,-.62),(1.66,1.8),GREEN,.7)
crate(at,(1.35,1.45),(.44,.54),(1.7,2.75),TYRE)
at=axes(*on_lane(17.87),.31)
crate(at,(3.1,4.9),(-.07,.07),(.62,.75),TYRE)
crate(at,(-3.2,3.1),(-1.2,1.2),(.95,1.12),PLANK)
for a in (-1.9,-.8,2.1):
    for b in (-1,1): drum(at,a,b,.45,.45,.34,TYRE)
for a in (-3.15,3.05): crate(at,(a-.04,a+.04),(-1.2,1.2),(1.12,2.3),METAL)
for a in (-2.35,-.85,.65,2.15): drum(at,a,0,1.12+.74,.74,2.2,STRAW)
drum(at,-1.6,0,3.1,.74,2.2,STRAW)
drum(at,-.1,0,3.1,.74,2.2,STRAW)


def cow(x,d,turn,coat,grazing=True,m=.31):
    """Red pied cattle with white heads, 2.4 m long."""
    c,s=cos(turn),sin(turn)
    at=axes(field(x-.3*c,d-.3*s,-.02),field(x+.3*c,d+.3*s,-.02),m)
    n=8
    k=len(harvest.vs)
    rings=((-1.2,.12,1.18),(-1.12,.34,1.12),(-.75,.44,1.04),(-.1,.47,.98),(.5,.43,1.03),(.95,.33,1.16),(1.2,.16,1.26))
    harvest.vs.extend(at(a,.86*r*cos(2*pi*i/n),h+1.12*r*sin(2*pi*i/n)) for a,r,h in rings for i in range(n))
    for j in range(len(rings)-1):
        for i in range(n):
            harvest.fs.append((k+j*n+i,k+j*n+(i+1)%n,k+(j+1)*n+(i+1)%n,k+(j+1)*n+i))
            pale=i in (5,6) or sin(1.7*j+2.1*i+9*x)>.55
            harvest.ids.append(WHITE if pale else coat)
    for a in (-.92,.82):
        for b in (-.24,.24): crate(at,(a-.085,a+.085),(b-.075,b+.075),(0,.78),WHITE)
    if grazing:
        crate(at,(1.05,1.5),(-.15,.15),(.72,1.35),coat)
        crate(at,(1.35,1.72),(-.13,.13),(.2,.82),WHITE)
        crate(at,(1.42,1.74),(-.12,.12),(.12,.2),DARK)
    else:
        crate(at,(1.02,1.45),(-.15,.15),(1.1,1.7),coat)
        crate(at,(1.3,1.92),(-.14,.14),(1.38,1.72),WHITE)
        crate(at,(1.92,2.),(-.12,.12),(1.38,1.62),DARK)
    crate(at,(-1.26,-1.2),(-.03,.03),(.55,1.25),coat)


for x,d,turn,coat,grazing in ((9.7,9.4,2.7,RED,True),(11.1,11.2,.35,RED,False),(12.3,9.3,3.5,DARK,True),(12.1,13,2.9,RED,True),
                              (10.1,12.8,.2,DARK,True),(14.6,10.6,3.,RED,True),(17,12.6,.5,RED,True),(18.6,9.7,2.6,DARK,False),(20.3,12.1,3.3,RED,True)):
    cow(x,d,turn,coat,grazing)
harvest.flush('Bales, tractor and cattle')


# The near pasture follows the slope outside the bend. Keep the gate and
# stock on this side of the wheel tracks, in front of the engine house.
def pasture():
    rails = Frame('Meadow • split rails')
    posts = [(13.6,-12.7),(11.3,-12.84),(9.,-13.),(6.7,-13.32),(4.55,-13.87),
             (3.57,-15.8),(3.24,-17.84),(1.43,-21.03),(-.18,-22.92),(-1.95,-24.78),
             (-3.6,-26.71),(-5.11,-28.65),(-6.73,-30.69),(-8.38,-32.74),(-10.,-34.8),
             (-11.86,-36.72),(-13.72,-38.54),(-15.74,-40.22),(-17.92,-41.66)]
    for i,(x,d) in enumerate(posts):
        z = ground(x,d)
        gate = i in (6,7)
        thick, h = (.176,1.39) if gate else (.116,1.17+.047*sin(i*6.7))
        rails.box(x,d,z+.5*h-.07,thick,thick,h+.14,'Larch')
        if gate:
            rails.box(x,d,z+h,.19,.19,.064,'Zinc')
        if not i:
            continue
        a,b = posts[i-1]
        za = ground(a,b)
        if i == 7:
            # The diagonal rises from the lower hinge to the upper latch.
            for h in (.29,.67,1.07):
                rails.beam((x,d,z+h),(a,b,za+h),.09,.115,'Chestnut')
            rails.beam((x+.096,d-.055,z+1.07),(a+.096,b-.055,za+.29),.072,.102,'Chestnut')
            for h in (.31,1.07):
                rails.box(a,b,za+h,.23,.215,.103,'Black enamel')
            rails.box(x,d,z+1.06,.235,.22,.12,'Zinc')
        else:
            rails.beam((x,d,z+.948),(a,b,za+.948),.074,.116,'Larch')
            for h in (.34,.64):
                rails.tube((x,d,z+h),(a,b,za+h),.016,'Zinc',n=4)
    finish()


def heifer(x, d, angle, size, coat, grazing, step):
    """A piebald cow. The shoulders lean into the slope, hooves land on the grass."""
    f = Frame('Cattle • lower pasture',x,d,ground(x,d),angle)
    c, s = cos(radians(angle)), sin(radians(angle))
    grade = (ground(x+c,d+s)-ground(x-c,d-s))*.5
    f.x, f.d = (f.x+grade*up).normalized()*size, f.d*size
    f.z = f.x.cross(f.d).normalized()*size
    white = 'White coat'
    profile = [(-1.,.98,.19,.32),(-.87,1.,.345,.39),(-.65,.99,.365,.4),(-.43,.98,.379,.419),
               (-.23,.95,.4,.44),(-.06,.951,.41,.438),(.14,.97,.39,.408),(.33,1.,.362,.4),
               (.51,1.02,.349,.39),(.71,1.04,.277,.336)]
    def hide(i,j):
        u,h,r,b = profile[i]
        a = pi*j/6+.09*cos(i*4.1+j)
        return u+.063*sin(i*2+j*1.8),r*cos(a),h+b*sin(a)
    for i in range(len(profile)-1):
        for j in range(12):
            patch = sin(i*.95+x+.61*j)+.49*cos(i+j*1.93-x)+.28*sin(i*4.-1.15*j)
            tone = white if j in (8,9) or patch>.51 else coat
            f.face([hide(i,j),hide(i,(j+1)%12),hide(i+1,(j+1)%12),hide(i+1,j)],tone)
    for i in (0,len(profile)-1):
        f.face([hide(i,j) for j in range(12)][::1 if i else -1],coat)
    for s in (-1,1):
        for end in (-1,1):
            hip = (end*.646-.105,.184*s,.929)
            knee = (end*.702-.1+.067*s*step,.227*s,.47)
            u = end*.704-.08+.147*s*step*end
            foot = f.p(u,.226*s,0.)
            v = (ground(foot.dot(east),foot.dot(north))-foot.z)/f.z.z
            f.tube(hip,knee,.174,coat,.079,7)
            f.tube(knee,(u,.226*s,v+.069),.079,white,.047,6)
            f.lump(u+.027,.226*s,v+.053,.087,.059,.067,'Muzzle',n=6)
    z = .48 if grazing else 1.29
    f.tube((.5,0.,1.115),(.97,0.,z+.08),.324,coat,.181,8)
    f.lump(.612,0.,1.088,.245,.297,.272,coat,n=8,bands=5)
    f.lump(1.042,0,z,.209,.172,.22,white,n=8,bands=5)
    nose = (1.217,0.,z-.277) if grazing else (1.357,0.,z-.109)
    f.tube((1.051,0.,z),nose,.156,white,.119,8)
    f.lump(*nose,.118,.151,.086,'Muzzle',n=7)
    for s in (-1,1):
        f.tube((1.02,.122*s,z+.111),(.959,.32*s,z+.153),.067,coat,.039,6)
        f.lump(1.134,.146*s,z+.004,.032,.024,.031,'Black enamel',n=5)
        f.lump(.99,.271*s,z+.094,.032,.019,.047,'Fender yellow',n=5)
    f.tube((-.94,0.,1.23),(-1.11,.062*step,.51),.039,coat,.022,5)
    f.tube((-1.11,.062*step,.51),(-1.15,.097*step,.36),.051,'Muzzle',.014,5)


pasture()
heifer(5.64,-19.3,194.,.88,'Red coat',True,1.)
heifer(8.27,-18.39,229.,.68,'Red coat',False,-1.)
heifer(2.18,-26.26,-16.,.91,'Muzzle',True,-1.)
heifer(10.8,-23.2,12.,.81,'Muzzle',False,1.)
finish()


group('12  •  Valley and wooded hills')
# The farm stands on a spur. Behind its brow the land falls into a valley with a village, and all of that
# is painted on the sky. p and v are frame metres right of and above the middle of the portrait picture.
# The landscape view spreads p, so that the same things show between the trees of the farm.
import backdrop as bd
from bisect import bisect
from random import Random
from city_kit import city_parts
from civic import lathe, rings
land=Random(4711)
bd.air(dawn='c0a8b4',day='9fc0dd',evening='b7a5ab',dusk='75668b',night='24335e')
lens=bd.Lens()
spread,grown=(1.165,1.08) if wide else (1.,1.)
mist,low_sky=(42.,.03,69.,.2),.12
# The fields lie on a plane seen from 150 m above it. Its horizon is far above the picture, because the far
# side of the valley leans towards the viewer.
height,zoom,vanish,centre=150.,145.,12.2,1.
crest=((-30,6.3),(-22,6.55),(-15.5,6.3),(-11.4,5.95),(-8.1,5.7),(-5,6.05),(-1.6,6.42),(1.6,6.45),(4.6,6.08),(7.6,5.75),
       (10.6,5.68),(14,6.05),(18,6.45),(23,6.2),(30,6.3))


def ease(points,p):
    k=min(len(points)-1,max(1,bisect([a for a,_ in points],p)))
    (a,b),(c,e)=points[k-1],points[k]
    t=min(1,max(0,(p-a)/(c-a)))
    return b+(e-b)*t*t*(3-2*t)


def valley(p,v,lift=0.):
    """Ground of the valley at p and v, as x, d, z and the model size of a real metre."""
    s=max(-.12,(v-1.)/(ease(crest,p)-1.))
    d=41+27*min(1.,s)+30*max(0.,s-1)
    m=grown*(vanish-v)/height
    fold=.17*sin(.74*p+3.3*s+.4)+.09*sin(1.6*p-4.2*s+1.9)+.035*sin(3.7*p+9*s)
    v+=fold*sin(pi*min(1.,max(0.,s)))**.7-max(0.,s-1)*9
    x,z=lens.at(p*spread,.5-v/lens.rise,d)
    m/=lens.scale(d,z)
    return x,d,z+lift*m,m


def acre(a,b):
    """p and v of a place in the fields, a metres right and b metres away."""
    return centre+a*zoom/b,vanish-height*zoom/b


def matter(tone,**options):
    return bd._matter(tone,mist,low_sky,**options)


def lay(batch,tone,na,nb,vertex):
    k=len(batch.vs)
    batch.vs.extend(vertex(i/na,j/nb) for j in range(nb+1) for i in range(na+1))
    for j in range(nb):
        for i in range(na):
            q=k+j*(na+1)+i
            batch.fs.append((q,q+1,q+na+2,q+na+1))
            batch.ids.append(tone)


def smooth(name,batch):
    ob=batch.flush('Valley • '+name)
    ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
    return ob


# The ground goes on far below the brow, for the tabs that look over it.
sheet=Batch([matter('83964a',grain=.9)])
lay(sheet,0,420,96,lambda a,b: xyz(*valley(-28+56*a,-2.2+(ease(crest,-28+56*a)+2.2)*(b*1.045)**.7)[:3]))
smooth('Talgrund',sheet)

# Strips of stubble, maize, clover and plough. Every block of fields has a direction of its own.
crops=('e4bb5c','d9a94a','eccb78','93ab45','769638','587934','86603d','a07a50','b9bd60')
fields=Batch([matter(tone,grain=2.6) for tone in crops])
road=((-4,2100),(8,2260),(24,2480),(36,2680),(52,2860),(74,3010),(112,3160),(168,3310),(212,3470),(262,3680))
hedges=[]


def corner(i,j):
    b=(2130,2320,2510,2720,2940,3150,3370,3610,3900)[j]
    return 118*i+.16*(b-2900)+30*sin(2.1*i+1.7*j),b+44*sin(1.3*i+.8*j)


def parcel(quad,strips,turned):
    (a,b),(c,e),(f,g),(h,i)=quad
    last=None
    for k in range(strips):
        last=tone=land.choice([t for t in (0,0,1,1,2,2,3,4,5,5,6,8) if t!=last])
        def vertex(u,w):
            t=(k+.04+.92*u)/strips
            u,w=(w,t) if turned else (t,w)
            u,w=.015+.97*u,.03+.94*w
            p,v=acre((a*(1-u)+c*u)*(1-w)+(h*(1-u)+f*u)*w,(b*(1-u)+e*u)*(1-w)+(i*(1-u)+g*u)*w)
            return xyz(*valley(p,min(v,ease(crest,p)),2.4 if tone==5 else .7)[:3])
        lay(fields,tone,3,18 if turned else 12,vertex)


for j in range(8):
    for i in range(-7,7):
        quad=[corner(i,j),corner(i+1,j),corner(i+1,j+1),corner(i,j+1)]
        if abs(acre(*quad[0])[0])>28: continue
        turned=land.random()<.4
        parcel(quad,land.randint(4,7) if turned else land.randint(6,11),turned)
        hedges.append((quad[0],quad[1]))
        if land.random()<.5: hedges.append((quad[0],quad[3]))
smooth('Flur',fields)


# Hedges, copses and avenues. Crowns are lumps of a few faces, with their own light and shade.
leaf_tones=('4b6532','5f7b38','7a9145','3d5631','8d8a45')
groves=Batch([matter(tone,grain=3.4) for tone in leaf_tones])
def lump(x,d,z,r,h,tone):
    k=len(groves.vs)
    for a in range(5):
        w=pi*(a/4-.5)
        for b in range(7):
            c=b*2*pi/7+.4*a
            g=land.uniform(.82,1.14)
            groves.vs.append(xyz(x+r*g*cos(w)*cos(c),d+r*g*cos(w)*sin(c),z+h*sin(w)*(g if 0<a<4 else 1)))
    for a in range(4):
        for b in range(7):
            i,j=k+7*a+b,k+7*a+(b+1)%7
            groves.fs.append((i,j,j+7,i+7))
            groves.ids.append(tone)


def baum(p,v,tall,girth,tone=None,low=.18,lumps=2):
    """A tree or a bush of so many real metres."""
    x,d,z,m=valley(p,v)
    for n in range(lumps):
        r=girth*m/2*(1 if n==0 else land.uniform(.55,.8))
        h=tall*m*(1-low)/2*(1 if n==0 else land.uniform(.6,.85))
        lump(x+(land.uniform(-.7,.7)*girth*m/2 if n else 0),d-.2*r*n,z+low*tall*m+h,r,h,
             land.choice((0,0,1,1,2)) if tone is None else tone)


def off_road(a,b,gap=9.):
    return all(abs(a-(c+(f-c)*(b-e)/(g-e)))>gap for (c,e),(f,g) in zip(road,road[1:]) if e<=b<=g)


def clear(p,v):
    return ((p-3.8)/2.75)**2+((v-4.82)/.56)**2>1 and ((p-.1)/2.)**2+((v-5.18)/.34)**2>1


for (a,b),(c,e) in hedges:
    n=round(((c-a)**2+(.2*(e-b))**2)**.5/4.6)
    keep=land.uniform(.45,.95)
    for k in range(n):
        t=(k+land.random())/n
        x,y=a+(c-a)*t,b+(e-b)*t
        p,v=acre(x,y)
        if v>ease(crest,p)-.04 or not clear(p,v) or not off_road(x,y) or land.random()>keep: continue
        big=land.random()<.16
        baum(p,v,land.uniform(8,12) if big else land.uniform(2.6,4.6),land.uniform(6.5,9.5) if big else land.uniform(4,6.5),
             None,.2 if big else 0.,2 if big else 1)
for a,b in [(c+(f-c)*t/9,e+(g-e)*t/9) for (c,e),(f,g) in zip(road,road[1:]) for t in range(9)]:
    p,v=acre(a,b)
    if not clear(p,v): continue
    for side in (-1,1):
        q,_=acre(a+7.5*side,b)
        baum(q,v,land.uniform(6,7.6),land.uniform(5.6,7.),land.choice((1,1,2,4)),.28)
# Woods on the crest, thick and thin.
for k in range(1500):
    p=land.uniform(-27,27)
    top=ease(crest,p)
    if sin(.9*p+.7)+.7*sin(2.3*p+2.)<.25: continue
    v=top-abs(land.gauss(0,.11))
    if clear(p,v): baum(p,v,land.uniform(9,14),land.uniform(7,11),land.choice((0,0,3,3,1)),.08,1)
smooth('Hecken und Haine',groves)


def way(name,points,width,mat,lift):
    """A road through the fields, given in metres."""
    path=[tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e))
          for a,b,c,e in zip(points[:1]+points,points,points[1:],points[2:]+points[-1:]) for t in (k/10 for k in range(10))]
    vs=[xyz(*valley(*acre(a+side*width/2,b),lift)[:3]) for a,b in path for side in (-1,0,1)]
    mesh('Valley • '+name,vs,[(i,i+1,i+4,i+3) for i in range(len(vs)-3) if i%3<2],mat,True)


way('Landstraße',road,7.5,matter('b9a994'),1.1)

surface('Dorffenster','4b453d',.4)
surface('Hoflicht','55564f',.6)
for name,tone,glow in (('Dorffenster','ffb765',dict(night=3.2,dusk=2.8,dawn=1.2,evening=.7,day=0.)),
                       ('Hoflicht','ffc27a',dict(night=6.,dusk=4.8,dawn=1.4,evening=.3,day=0.))):
    bs=material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=color(tone)
    for f,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',glow[phase],f)


def haus(b,at,p,q,w,l,eave,ridge,turn=0.,wall='efe3cd',roof='a34a30',lit=0,solar=False,hip=0.):
    """A house in real metres, p to the right of `at` and q behind it. The ridge runs along w."""
    x,d,z,m=at
    c,s=cos(turn),sin(turn)
    def corner(u,v,h): return x+(p+u*c-v*s)*m,d+(q+u*s+v*c)*m,z+h*m
    def loop(a,e,h): return [corner(i*a/2,j*e/2,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    rings(b,[loop(w,l,-4.),loop(w,l,eave)],wall)
    e=loop(w+1.,l+1.2,eave-.3)
    r=[corner(-w/2-.5+hip,0,ridge),corner(w/2+.5-hip,0,ridge)]
    b.face([e[0],e[1],r[1],r[0]],roof)
    b.face([e[2],e[3],r[0],r[1]],roof)
    for i,j,o,side in ((1,2,1,1),(3,0,0,-1)):
        if hip: b.face([e[i],e[j],r[o]],roof)
        else: b.face([corner(side*w/2,-side*l/2,eave),corner(side*w/2,side*l/2,eave),corner(side*w/2,0,ridge-.2)],wall)
    if solar:
        def slope(u,t): return corner(u*w,-(l/2+.6)*(1-t),eave-.3+(ridge-eave+.3)*t+.25)
        for k in range(solar):
            u,v=((k+.04)/solar-.5)*.94,((k+.96)/solar-.5)*.94
            b.face([slope(u,.12),slope(v,.12),slope(v,.9),slope(u,.9)],'27406b')
    for j in range(lit):
        # On the side that faces the viewer, which is the gable of a house that stands end on.
        a=((j+.5)/lit-.5)*(l if turn>.8 else w)*.8
        low,high=.34*eave,min(.34*eave+1.9,eave-.3)
        wall_at=(lambda u,h: corner(-w/2-.1,-u,h)) if turn>.8 else (lambda u,h: corner(u,-l/2-.1,h))
        b.face([wall_at(a+u,h) for u,h in ((-.85,low),(.85,low),(.85,high),(-.85,high))],'Dorffenster')


def stand(parts,name,p,v,size,turn=0.,sink=.1,**options):
    x,d,z,_=valley(p,v)
    options.setdefault('haze',bd.mix((mist[1],),(mist[3],),min(1,max(0,(d-42)/27))**.75)[0])
    return bd.put(parts,name,x,d,z-sink*size,turn,paint=True,sky=low_sky,scale=grown*size/lens.scale(d,z),**options)


# The village: farmhouses round a church with a slate spire.
b=city_parts()
sites=[]
for k in range(2400):
    r,t=land.random()**.55,land.uniform(0,2*pi)
    p,v=3.8+2.6*r*cos(t),4.82+.47*r*sin(t)
    y=height*zoom/(vanish-v)
    if abs(p-4.15)<.5 and -.17<v-4.8<.1 or not off_road((p-centre)*y/zoom,y,7.): continue
    if any(abs(p-q)<.47 and abs(v-w)<.11 for q,w in sites): continue
    sites.append((p,v))
    haus(b,valley(p,v),0,0,land.uniform(9,14.5),land.uniform(7.5,9.5),land.uniform(4.8,6.6),land.uniform(9.,11.6),
         land.choice((-.45,-.2,.3,1.2,1.35)),land.choice(('f6ecda','ece0c6','faf3e4','e2cda8','c9947a')),
         land.choice(('a35a41','94503b','b0694c','8a4a3a','7b5148','a86245')),land.randint(1,3))
bd.veil(b,.07,0.,low_sky).draw('Valley • Dorf',0,0,0)
stand(bd.church(1.95,wall='cream',roof='slate',cap='slate',head='spire',slim=1.1),'Dorfkirche',4.15,4.74,1.,.8,haze=.06,flood=.35)
for p,v in sites:
    baum(p+land.choice((-1,1))*land.uniform(.26,.45),v+land.uniform(-.05,.07),land.uniform(5,8.5),land.uniform(4.5,7))
for k in range(56):
    t=land.uniform(0,2*pi)
    baum(3.8+2.85*cos(t)*land.uniform(.95,1.1),4.82+.53*sin(t)*land.uniform(.92,1.1),land.uniform(6,10),land.uniform(5.5,8.5))
smooth('Dorfgärten',groves)

# The second farm: dairy barns with solar roofs, silage clamps, two silos and the herd outside.
b=city_parts()
at=valley(.05,5.12)
haus(b,at,-22,0,46,17,5.,10.,.12,'d9cdb8','6b4a40',3,solar=7)
haus(b,at,24,16,44,17,5.,10.,.12,'c9b394','6b4a40',2,solar=7)
haus(b,at,33,-16,17,11,5.6,11.,.12,'f1e7d4','a34a30',3)
x,d,z,m=at
for k in range(2):
    lathe(b,x+(-50-7*k)*m,d+6*m,[(z-2*m,2.9*m),(z+15*m,2.9*m),(z+17.5*m,.6*m)],'6f8f7c',12)
for k,(tone,w) in enumerate((('e9e6df',30),('3f4240',26),('e9e6df',24))):
    haus(b,at,-30+34*k,-26,w,9,1.8,3.6,.12,'b7ada0',tone)
bd.veil(b,.1,0.,low_sky).draw('Valley • Aussiedlerhof',0,0,0)
b=city_parts()
for k in range(26):
    p,v=2.35+land.gauss(0,.4),5.5+land.gauss(0,.05)
    x,d,z,m=valley(p,v)
    m*=1.5
    coat=land.choice(('f3ede2','f3ede2','8a4a2c','33302e'))
    b.block(x,d,z+1.05*m,2.1*m,.7*m,.8*m,coat)
    b.block(x+land.choice((-1,1))*1.25*m,d,z+land.choice((.5,1.3))*m,.6*m,.35*m,.4*m,coat)
    b.block(x,d,z+.4*m,1.6*m,.5*m,.7*m,coat)
bd.veil(b,.1,0.,low_sky).draw('Valley • Milchkühe',0,0,0)

# A castle tower on its cone of basalt, wind turbines on the ridge and the hills behind them.
def foot(v): return .5-v/lens.rise
def range_of(points): return [(p*spread,h) for p,h in points]
berg=bd.hills('Burgberg',range_of([(-28,.15),(3.1,.15),(4.7,.7),(5.9,1.6),(6.7,1.95),(7.5,1.7),(8.9,.85),(10.9,.2),(28,.15)]),
              d=80,foot=foot(5.15),haze=.16,woods=('4c6340','6b7f49'),seed=5,spread=3.4)
for k in range(420):
    u,t=land.gauss(6.7,1.7)*spread,land.uniform(.05,.8)
    x,d,z=berg.slope(u,t)
    if abs(u/spread-6.85)<.62 and t<.2: continue
    r=land.uniform(.12,.2)*grown
    lump(x,d-.1,z+.7*r,r,r*land.uniform(.9,1.3),land.choice((0,0,1,3,3)))
smooth('Burgwald',groves)
x,d,z=berg.crest(6.7*spread)
bd.put(bd.tower(1.3*grown,.34*grown,wall='stone',cap='slate',head='tent',sides=16,storeys=4,share=.76,clock=False),'Bergfried',x,d,z-.1,
       haze=.12,flood=.6,paint=True)
bd.put(bd.castle(.62*grown,1.25*grown,wall='stone',roof='slate',towers=2,keep=False),'Burg',x+.55*grown,d-.5,z-.25,-.2,haze=.12,flood=.5,paint=True)
wald=bd.hills('Göttinger Wald',range_of([(-28,1.15),(-20,1.4),(-14.5,1.05),(-11,.65),(-8.3,.36),(-6,.5),(-3,.38),(1,.25),(5,.45),(8.5,.9),(11.5,1.2),
         (15,.85),(19,1.05),(28,.95)]),d=96,foot=foot(5.85),haze=.24,woods=('3a5644','6d8152'),seed=8,sky=.08,rugged=.5,canopy=.13)
bd.hills('Solling',range_of([(-28,.95),(-21,1.25),(-16,1.35),(-12,.95),(-9,.6),(-6.5,.8),(-4,1.15),(-.5,1.25),(3,.95),(6,.7),(9,.85),(13,1.25),(17,1.5),
         (22,1.25),(28,1.35)]),d=112,foot=foot(6.05),haze=.46,seed=12,sky=.16,rugged=.45,canopy=.09)
harz=bd.hills('Harz',range_of([(-28,1.45),(-19,1.35),(-13,1.05),(-8.4,.75),(-5,.9),(-2,1.),(1.4,1.35),(4.1,1.85),(6.6,1.5),(9.5,1.2),(13,1.25),(17,1.5),(21,1.65),
         (28,1.45)]),d=128,foot=foot(6.25),haze=.63,seed=19,sky=.3,mist=.1,rugged=.3)
bd.put(bd.tv_tower(.5,tone='e4e0da'),'Brockenturm',*harz.crest(4.1*spread),haze=.55,paint=True)
# Hamlets on the first slope, each with a church that shows from afar, among pale meadows.
b=city_parts()
for n,(p,t,h) in enumerate(((-6.55,.3,.62),(9.1,.36,.55),(-14.2,.34,.6),(15.9,.42,.6),(-22.5,.4,.6),(21.6,.4,.55))):
    x,d,z=wald.slope(p*spread,t)
    k=grown/lens.scale(d,z)
    bd.put(bd.church(h*k,wall='cream',roof='slate',cap='slate',head='spire',slim=1.15),'Fernkirche',x,d-.3,z-.04*k,.5+.7*n,haze=.2,flood=.45,paint=True,sky=.08)
    for j in range(12):
        q,s=p+land.gauss(0,.42),t+land.gauss(.02,.045)
        if abs(q-p)<.13: continue
        x,d,z=wald.slope(q*spread,s)
        haus(b,(x,d,z-.02*k,.0245*k),0,0,land.uniform(9,14),8,4.6,9.4,land.choice((-.4,.2,.5,1.2)),land.choice(('f3e8d4','e6d8bc')),
             land.choice(('a35a41','8a4a3a')),1)
bd.veil(b,.2,0.,.08).draw('Valley • Weiler',0,0,0).visible_shadow=False
for k,(p,h) in enumerate(((-2.5,1.85),(-.7,1.68),(.95,1.52),(2.45,1.38),(-20,1.5),(-17.9,1.6),(15.4,1.45),(17.2,1.35))):
    stand(bd.turbine(1.,angle=.35+1.31*k),'Windrad',p,ease(crest,p)-.03,h,haze=.1+.03*(k%4))

# The power line comes out of the valley on the left and climbs over the ridge.
def pylon(b,p,v,h):
    x,d,z,_=valley(p,v)
    k=grown*h/lens.scale(d,z)
    at=lambda u,t: (x+u*k,d,z+t*k)
    r=.0065*k
    for s in (-1,1):
        b.tube(at(.085*s,-.03),at(.03*s,.6),r,'3f4a4c',n=3)
        b.tube(at(.03*s,.6),at(.008*s,1.),r,'3f4a4c',n=3)
        for t,u in ((.62,.2),(.78,.15),(.92,.1)):
            b.tube(at(0,t+.03),at(u*s,t),r*.8,'3f4a4c',n=3)
            b.tube(at(0,t-.02),at(u*s,t),r*.8,'3f4a4c',n=3)
    for j in range(7):
        t,u=j*.09,(j+1)*.09
        w=[.085-.055*q/.6 for q in (t,u)]
        for s in (-1,1): b.tube(at(s*w[0],t),at(-s*w[1],u),r*.6,'3f4a4c',n=3)
    return [at(s*u,t-.02) for t,u in ((.62,.2),(.78,.15)) for s in (-1,1)]+[at(0,1.)]


b=city_parts()
last=None
for p,v,h in ((-19.5,3.5,3.3),(-14.6,4.2,2.6),(-11.1,4.75,2.05),(-8.75,5.12,1.62),(-7.,5.42,1.3),(-5.6,5.68,1.08),(-4.5,5.9,.9),(-3.6,6.08,.78)):
    ends=pylon(b,p,v,h)
    if last:
        for a,c in zip(last,ends):
            wire=[Vector(a).lerp(Vector(c),t/8)-up*(.34*h*t/8*(1-t/8)*1.4) for t in range(9)]
            for q,r in zip(wire,wire[1:]): b.tube(q,r,.009,'5b6063',n=3)
    last=ends
bd.veil(b,.14,0.,low_sky).draw('Valley • Stromleitung',0,0,0).visible_shadow=False

# Lamps in the village, at the farm and along the road, and more hamlets in the hills.
b=city_parts()
for p,v in ([(3.7+land.gauss(0,1.15),4.78+land.gauss(0,.2)) for k in range(30)]+[(-.25+land.uniform(-1.6,1.6),5.+land.uniform(-.12,.2)) for k in range(7)]
            +[acre(a+(f-a)*t/3,e+(g-e)*t/3) for (a,e),(f,g) in zip(road[4:],road[5:]) for t in range(3)]):
    x,d,z,m=valley(p,v)
    r=max(.5*m,.024/lens.scale(d,z))
    b.face([(x+i*r,d-.1,z+5.5*m+j*r) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],'Hoflicht')
b.draw('Valley • Laternen',0,0,0).visible_shadow=False


# The field is planted on the diagonal, leaving a wedge of uncropped meadow
# beside the lane. Nearest plants have folded leaves and branching tassels.
group('11  •  Silage maize')
maize_colors=[foliage('Maize '+tone,tone) for tone in
              ('374d20','41601e','628327','8b9f39','9d9f38','e5be58','ffd472','f0df91')]
maize_static=Batch(maize_colors)
maize_wind=Batch(maize_colors)


def strip(batch,a,b,edge,shade):
    batch.face([a-edge,a+edge,b+edge*.86,b-edge*.86],shade)


def corn(p,height,moving):
    leaves=maize_wind if moving else maize_static
    span=height*.311
    tilt=rand(-.254,.254)
    stalk=xyz(tilt,-.05,height)
    strip(maize_static,p,p+stalk*.919,east*.049*span,2)
    strip(maize_static,p,p+stalk*.919,north*.048*span,1)
    first=rand(-1.143,1.121)
    for j in range(11):
        level=.086+.068*j
        root=p+stalk*level
        ang=first+j*3.292+rand(-.187,.187)
        ray=xyz(cos(ang),sin(ang),0)
        side=xyz(-sin(ang),cos(ang),0)
        length=span*(1.227-.037*j)*rand(.91,1.17)
        fold=rand(-.57,.53)
        shade=choose([0,1,1,2]) if j<5 else choose([1,2,2,3])
        # Cambered blades turn upright as they approach the tassel.
        leaf=leaves if j>4 else maize_static
        for k in range(8):
            t=k/7
            lift=(.484*sin(pi*t)+(.069*j-.171)*t)*length
            mid=root+ray*(.824*t-.061*sin(6.28*t))*length+up*lift
            width=(.077+.882*sin(pi*t**.77))*(1-t**6)*span*.147
            rib=mid+up*(width*.115)
            delta=width*(side+up*(fold*t))
            left=mid+delta+up*width*.28
            right=mid-delta+up*width*.28
            if k==7:
                leaf.face([a,b,rib],shade)
                leaf.face([b,c,rib],shade+1)
            elif k:
                leaf.face([a,b,rib,left],shade)
                leaf.face([b,c,right,rib],shade+1)
            a,b,c=left,rib,right
    root=p+stalk*.893
    for j in range(7):
        a=j*2.399
        v=xyz(cos(a),sin(a),0)
        point=root+up*rand(.511,.723)*span+v*(.27 if j else .019)*span
        tip=root.lerp(point,.41)+up*.063*span
        strip(leaves,root,tip,.015*span*east,4)
        strip(leaves,tip,point,.014*span*east,choose([5,5,6,7]))
    if len(maize_static.vs)>150000: maize_static.flush('Maize stand')


maize_corner=(-3.45,-48.4)


def row(i,j):
    return maize_corner[0]+1.23*i+.943*j,maize_corner[1]+1.238*i-1.961*j


def cornfield(x,d):
    u,v=x-maize_corner[0],d-maize_corner[1]
    return u*1.961+v*.943>0 and u*1.238-v*1.23>0


def plough(i,j):
    return field(*row(i*.5,j*.5),.055)


# Keep the outer furrows on the pasture even in the uncropped model.
grid_mesh('Worked earth',39,28,plough,'Maize field')
rng.seed(1285)
for i in range(20):
    for j in range(15):
        x,d=row(i,j)
        if d<(-52 if wide else -68) or x>extent+1: continue
        p=field(x+rand(-.081,.081),d+rand(-.097,.097))
        h=(4.485-.037*i+.054*j)*rand(.921,1.081)
        corn(p,h,(i+2*j)%4==0 or min(i,j)==0)
if wide:
    # Landscape sees further to the right, on the last tab as far as 26 m.
    for i in range(12,28):
        for j in range(15):
            x,d=row(i,j)
            if d<-52 or not extent+1<x<27 and i<20 or x>27: continue
            corn(field(x+rand(-.081,.081),d+rand(-.097,.097)),(4.485-.037*i+.054*j)*rand(.921,1.081),(i+2*j)%4==0)
maize_static.flush('Maize stand')
maize_wind.flush('Wind • Silks and blades')


group('11  •  Hay meadow')
meadow=Batch(tussock.palette)
flowers=Batch([foliage('Meadow '+h,h) for h in
               ('7b8737','ffffd8','ffc549','a178cf','dcafd5','fff0ba')])


def grass(p,h,w,count):
    for j in range(count):
        a=rand(0,2*pi)
        v=xyz(cos(a),sin(a),0)
        tip=p+v*w*rand(.253,.874)+up*h*rand(.31,1.23)
        root=p+v*w*rand(.173,.689)
        bend=root.lerp(tip,.65)+up*h*.36
        edge=xyz(-sin(a),cos(a),.116)*rand(.013,.026)
        meadow.arch(root,bend,tip,edge,choose([2,2,0,1,3]))
    if len(meadow.vs)>180000: meadow.flush('Hayfield')


def wildflowers(p,h,kind,count):
    for k in range(count):
        a=rand(0,2*pi)
        v=xyz(cos(a),sin(a),0)
        q=p+v*rand(.173,.826)*h
        top=q+up*rand(.66,1.273)*h+v*h*.158
        strip(flowers,q,top,east*.011,0)
        if kind==3:
            for j in range(9):
                bud=top-up*h*(.313-j*.031)
                flowers.leaf(bud,bud+up*h*.087,h*(.053-.003*j),-yaw+.59*sin(j),3 if j<7 else 4)
        else:
            for j in range(5):
                b=j*1.257
                bud=top+xyz(cos(b),sin(b),.14)*h*.095
                flowers.leaf(top,bud,.049*h,b-yaw+1.57,kind,.048*h)
            flowers.leaf(top,top+up*.067*h,.036*h,-yaw,2)


rng.seed(9304)
for i in range(6530):
    x=rand(-extent,extent)
    d=rand(-46 if wide else -64,-9.3)
    if cornfield(x-.5,d-.5) or lane_distance(x,d)<1.132: continue
    if d>-12.36 and abs(x-footpath_x(d))<1.21: continue
    if d>-11.1 and 1.23<x<5.31: continue
    p=field(x,d,-.037)
    blotch=sin(.33*x+.72*d)+.72*sin(.435*x-.293*d)
    h=rand(.191,.428)*(.91+.169*blotch)
    w=rand(.316,.712)
    if i%6==0:
        tuft(p,h,w,19,1 if blotch>.53 else 0)
    else:
        grass(p,h,w,19)
    if i%27==0:
        wildflowers(p,h*1.46,choose([1,1,2,2,3]),8)
for j in range(664):
    i=rand(0,17)
    x,d=row(0,i) if j%2 else row(i,0)
    if abs(x)>extent: continue
    x+=rand(-.744,.163)
    d+=rand(-.241,.256)
    grass(field(x,d),rand(.192,.423),rand(.23,.46),16)
for j in range(637):
    x,d=choose([-1,1])*rand(9.673,extent+1),rand(-9.13,16.72)
    if lane_distance(x,d)<1.16: continue
    grass(field(x,d),rand(.156,.381),rand(.24,.537),15)
for i in range(753):
    t=rand(2.551,8.342)
    side=choose([-1,1])
    p=verge(t,side*rand(1.19,1.67),-.021)
    d=p.dot(north)
    if d>-12.36 and abs(p.dot(east)-footpath_x(d))<.95: continue
    grass(p,rand(.151,.309),rand(.156,.346),16)
    if i%12==0: wildflowers(p,.434,choose([1,2,2]),6)
    if i%3==0:
        grass(verge(t,rand(-.163,.163),.057),rand(.044,.127),.176,9)
for x,d,kind in [(-9.58,-62,1),(-8.07,-61,3),(-6.94,-63,3),(-5.23,-62,2),
                 (-4.71,-58,1),(-3.97,-61,3),(-1.26,-62,1),(-6.27,-53,2),
                 (-8.46,-48,3),(-7.66,-23,1),(-5.77,-17,3),(-4.17,-18,2),
                 (3.49,-17.56,2),(3.79,-16.9,1),(.18,-22.59,3),(-3.2,-26.3,1),
                 (-4.11,-27.64,2),(6.27,-13.37,1),(7.26,-13.88,3)]:
    p=field(x,d)
    wildflowers(p,rand(1.063,1.606),kind,26)
    for j in range(6): tuft(p,rand(.411,.862),.695,23,0)
if wide:
    # The hay carries on past both edges of the landscape frame, thinning out.
    rng.seed(9305)
    for i in range(2300):
        side=choose([-1,1])
        x,d=side*(extent-.3+(7.6 if side>0 else 6.2)*rand(0,1)**1.15),rand(-46,-9.3) if i%7 else rand(-9.3,13)
        if cornfield(x-.5,d-.5) or lane_distance(x,d)<1.132: continue
        blotch=sin(.33*x+.72*d)+.72*sin(.435*x-.293*d)
        h=rand(.191,.428)*(.91+.169*blotch)
        p=field(x,d,-.037)
        if i%6==0: tuft(p,h,rand(.316,.712),19,1 if blotch>.53 else 0)
        else: grass(p,h,rand(.316,.712),19)
        if i%31==0: wildflowers(p,h*1.46,choose([1,1,2,2,3]),8)
meadow.flush('Hayfield')
flowers.flush('Wind • Meadow flowers')

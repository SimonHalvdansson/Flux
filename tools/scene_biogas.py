"""A farm-scale biogas works in the German hill country, run by landscapes.py."""
from math import radians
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
    crest=max(0,d-55.31)
    return base+upland-crest*crest*.087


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
    patterns=[(2,0),(0,0),(2,0),(0,1),(1,2),(3,3)]
    for face in ob.data.polygons:
        face.material_index=patterns[i][face.index>=5000]


for i in range(6): plot(i)


def canopy(j,k):
    # Use a continuous mass at the back of the woods. Sparse individual
    # crowns remain visible on the skyline and along the field margins.
    x=j*.17-34
    d=49.174+k*.107+.71*sin(x*.671)
    edge=min(1,min(k,84-k)*.107)
    h=.147+.041*sin(14*x-9*d)+.053*sin(17*d+11*x)+.025*cos(31*x+21*d)
    return field(x,d,edge*(h+.133)-.057)


grid_mesh('Forest canopy',400,84,canopy,pastures[3])

# Parallel harvesting passes along the contours of both barley fields.
for parcel,side in [(3,1),(4,-1)]:
    for n in range(42):
        def wheel_marks(j,k):
            t=(n+.363+(k-.5)*(.47 if n%5 else .75))/42
            cut=2.56*sin((parcel+t)*1.093)
            x=cut+side*(.106+j*.512)
            d=boundary(x,parcel)*(1-t)+boundary(x,parcel+1)*t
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
for i in range(3580):
    x=rand(-32,32)
    d=rand(49.47,56.95)+.51*sin(x*.692)
    r=rand(.064,.141)
    crown(field(x,d,.154),r,r*rand(1.127,1.619),5)
for i in [2,3,4,5]:
    for j in range(315):
        x=-31.5+j*.201
        if sin(.539*x+2.12*i)<-.154: continue
        d=boundary(x,i)+rand(-.33,.33)
        r=rand(.105,.222)
        if i==2 and not hedge_clear(x,d,r): continue
        crown(field(x,d,.065),r,r*rand(.8,1.43),5)
        if rand(0,1)<.17:
            crown(field(x,d,.276),.18,rand(.14,.311),5)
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
foliage_mesh=woods.flush('Orchard canopies')
foliage_mesh.data.polygons.foreach_set('use_smooth',[True]*len(foliage_mesh.data.polygons))
still_spray.flush('Summer leaves')
leaf_spray.flush('Wind • Poplar leaves')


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
                 (-8.46,-48,3),(-7.66,-23,1),(-5.77,-17,3),(-4.17,-18,2)]:
    p=field(x,d)
    wildflowers(p,rand(1.063,1.606),kind,26)
    for j in range(6): tuft(p,rand(.411,.862),.695,23,0)
meadow.flush('Hayfield')
flowers.flush('Wind • Meadow flowers')

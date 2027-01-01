"""Amsterdam at the blue hour. One shared canal model for both views.

The camera looks north-east up the canal to the Herengracht. Behind the gables lie the old
town with the Westertoren on the left and the Oude Kerk on the right, Central Station at the
head of the Damrak, the IJ and the polders of Waterland.
"""

from hillside import aim_camera, bevel, color, foliage

# High enough to look over the gables, and still through the vault to the three
# glowing cellar doors. The clock and the waterline fit together above the chart.
incline = 13.
distance = 328.
aim_camera(xyz(0,-distance*cos(incline*pi/180),7.3+distance*sin(incline*pi/180)),incline,575)

rng.seed(1764)
group('10  •  Herengracht')
level = -1.5
# The sheet ends under the quays.
water(level,near=-140,far=8,setback=-82)
# Sheltered water still picks up the breeze at the mouth of the canal.
canal = bpy.data.objects['Inlet']
canal.scale.z = .473
canal.location.z = level*(1-canal.scale.z)
waves = material('Fjord').node_tree.nodes
waves['Bump'].inputs['Distance'].default_value = .037
waves['Principled BSDF'].inputs['Roughness'].default_value = .034
for stop,shade in zip(waves['Color Ramp'].color_ramp.elements,('142b2a','32645c')):
    stop.color = color(shade)

iron = 'Canal iron'
ivory = 'Painted timber'
lead = 'Roof lead'
gold = 'Gilt bronze'
surface(iron,'302e2e',.29,.57,('101621',(4,3,8),.014))
surface(gold,'ecb95b',.24,.7)
surface(ivory,'fff5d8',.43,texture=('d6c5ae',(6,9,1),.009))
surface(lead,'4d5964',.41,.41,('1c2836',(5,3,2),.012))
surface('Capping','efd8b8',.65,.05,('968676',(6,4,8),.039))
surface('Dock','67544d',.63,texture=('2f2826',(4,7,8),.06))
surface('Quay','947467',.63,texture=('534d4a',(3,6,2),.03))
surface('Faded red','a6492c',.53,texture=('622823',(4,4,5),.023))
surface('Barge enamel','225e53',.35,.12,('0f2f29',(7,3,5),.015))
surface('Deep sapphire','366587',.29,.47)
surface('Fanlight','7c8796',.145,.57,('26313d',(2,1,3),.009))
surface('Golden room','ff982d',.34,.15,('774320',(2,2,.47),.014),glow=2.24)
surface('Coffee room','ba814e',.33,.15,('473127',(2,3,2),.01),glow=.281)
surface('Parchment','ffcb79',.33,.06,glow=.927)
surface('Lantern glass','ffac32',.2,.07,glow=4.82)
surface('Filament','ffeda1',.23,glow=14)
surface('Day curtain','e6d3b3',.69,texture=('867968',(9,2,1),.018))

# Keep the joint pitch in metres. Local X+Y carries the courses around wall
# corners, Y runs along the roof ridge, and X spans the cobbled street.
def laid(name,colors,unit,plane,rough,metal,joint,soft,strength,depth):
    m = surface(name,colors[0],rough,metal)
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    uv = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    if plane!='street':
        axes = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(uv,axes.inputs[0])
        mapping = nt.nodes.new('ShaderNodeCombineXYZ')
        if plane=='wall':
            along = nt.nodes.new('ShaderNodeMath')
            along.operation = 'ADD'
            for i in (0,1):
                nt.links.new(axes.outputs[i],along.inputs[i])
            nt.links.new(along.outputs[0],mapping.inputs[0])
            nt.links.new(axes.outputs['Z'],mapping.inputs[1])
        else:
            for i in (0,1):
                nt.links.new(axes.outputs[1-i],mapping.inputs[i])
        uv = mapping.outputs[0]
    tile = nt.nodes.new('ShaderNodeTexBrick')
    nt.links.new(uv,tile.inputs['Vector'])
    for key,tone in zip(('Color1','Color2','Mortar'),colors):
        tile.inputs[key].default_value = color(tone)
    for key,val in [('Scale',1),('Mortar Size',joint),('Mortar Smooth',soft),
                    ('Brick Width',unit[0]),('Row Height',unit[1])]:
        tile.inputs[key].default_value = val
    bump = nt.nodes.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Distance'].default_value = depth
    bump.inputs['Strength'].default_value = strength
    nt.links.new(tile.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    nt.links.new(tile.outputs['Color'],bs.inputs['Base Color'])
    return nt,bs,tile

def brickwork(name,light,dark,joint,course=.087):
    laid(name,(light,dark,joint),(2.48*course,course),'wall',.69,0,course*.065,.41,.38,.018)

brickwork('Oxblood','9c4937','57261f','a77e65')
brickwork('Coffee','52352e','291e1f','775e50')
brickwork('Merchant','844533','432420','916b54')
brickwork('Ginger','ba6340','6e3024','bd916b')
brickwork('Charcoal','423c3b','191920','625752')
brickwork('Bridge brick','985846','503633','af8d74',.112)
brickwork('Wharf','796155','4e443d','96836d',.145)

# Bake the thousands of narrow frame mouldings and metalwork as one mesh
# per finish. Principal forms remain separate for the mobile depth pass.
solids = {}
def piece(mat,vertices,faces):
    vs,fs = solids.setdefault(mat,([],[]))
    start = len(vs)
    vs.extend(vertices)
    fs.extend(tuple(start+i for i in face) for face in faces)

def around(p,axis,right,r,n):
    across = axis.cross(right)
    return [p+(right*cos(i*2*pi/n)+across*sin(i*2*pi/n))*r for i in range(n)]

def sides(r,n):
    """Slim rods are a few pixels wide. They need fewer sides, and no end faces."""
    return min(n,4 if r < .03 else 5 if r < .055 else 6 if r < .09 else n),r > .06

def line(a,b,r,mat,tip=None,n=7):
    v = b-a
    n,capped = sides(max(r,tip or 0),n)
    axis = up if abs(v.z)<.95*v.length else xyz(1,0,0)
    right = v.cross(axis).normalized()
    axis = v.normalized()
    piece(mat,around(a,axis,right,r,n)+around(b,axis,right,r if tip is None else tip,n),
          [(i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n)] +
          ([tuple(reversed(range(n))),tuple(range(n,2*n))] if capped else []))

def pipe(path,r,mat,n=6):
    """One tube along the path. It skips points that lie a few millimetres off a straight run."""
    def off(p,a,b):
        v = b-a
        t = (p-a).dot(v)/max(1e-9,v.length_squared)
        return (p-a-v*min(1,max(0,t))).length
    kept,i = [path[0]],0
    while i < len(path)-1:
        j = i+1
        while j+1 < len(path) and all(off(p,path[i],path[j+1]) < .006 for p in path[i+1:j+1]):
            j += 1
        kept.append(path[j])
        i = j
    n,capped = sides(r,n)
    way = [(b-a).normalized() for a,b in zip(kept,kept[1:])]
    right = way[0].cross(up if abs(way[0].z)<.95 else xyz(1,0,0)).normalized()
    rings,m = [],len(kept)
    for k,p in enumerate(kept):
        axis = (way[max(0,k-1)]+way[min(m-2,k)]).normalized()
        right = (right-axis*right.dot(axis)).normalized()
        rings += around(p,axis,right,r,n)
    piece(mat,rings,[(k*n+i,k*n+(i+1)%n,k*n+(i+1)%n+n,k*n+n+i) for k in range(m-1) for i in range(n)] +
          ([tuple(reversed(range(n))),tuple(range((m-1)*n,m*n))] if capped else []))

# These little glass bulbs and finials are only a few pixels across even
# in the full bake. Share their low-resolution profile with the ironwork.
def finial(p,r,mat):
    vs = [p-up*r,p+up*r]
    fs = []
    for i in range(3):
        t = (i-1)*pi/4
        for j in range(6):
            a = j*pi/3
            vs.append(p+xyz(cos(a)*cos(t),sin(a)*cos(t),sin(t))*r)
            v = i*6+j+2
            w = i*6+(j+1)%6+2
            if i == 0:
                fs.append((0,w,v))
            else:
                fs.append((v-6,w-6,w,v))
            if i == 2:
                fs.append((1,v,w))
    piece(mat,vs,fs)

class Plot:
    """A local frame with a facade at d=0, facing towards negative d."""
    def __init__(self,x,d,z=0,angle=0,scale=1):
        self.scale = scale
        self.origin = xyz(x,d,z)
        self.right = xyz(cos(angle),sin(angle),0)
        self.inward = xyz(-sin(angle),cos(angle),0)
        self.angle = angle-yaw

    def __call__(self,x,d,z):
        return self.origin+(self.right*x+self.inward*d+up*z)*self.scale

    def box(self,x,d,z,w,l,h,mat,edge=.012):
        return box(self(x,d,z),(w*self.scale,l*self.scale,h*self.scale),mat,edge*self.scale,self.angle)

    def bar(self,x,d,z,w,l,h,mat):
        p = self(x,d,z)
        u,v,f = self.right*(w*self.scale/2),self.inward*(l*self.scale/2),up*(h*self.scale/2)
        # Nobody sees the underside, nor the back when the facade looks towards the camera.
        faces = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(1,5,7,3)]
        if cos(self.angle+yaw) < .6:
            faces.append((2,3,7,6))
        piece(mat,[p+i+j+k for i in (-u,u) for j in (-v,v) for k in (-f,f)],faces)

    def wall(self,label,profile,d,depth,mat,edge=.008):
        n = len(profile)
        verts = [(x*self.scale,y*self.scale,z*self.scale) for y in (d,d+depth) for x,z in profile]
        faces = [tuple(range(n)),tuple(reversed(range(n,2*n)))]
        faces.extend((i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n))
        ob = mesh(label,verts,faces,mat)
        ob.location = self.origin
        ob.rotation_euler.z = self.angle
        return bevel(ob,edge*self.scale)

def flush():
    for mat,(vs,fs) in solids.items():
        mesh('Joinery • '+mat,vs,fs,mat)
    solids.clear()

# One continuous cut arch and a cambered roadway, including the intrados.
bridge_d = -15.34
B = Plot(-.39,bridge_d,level,.13)
span,rise = 5.86,3.59
def path_height(x):
    return 4.54-.009*x*x
def arch(a,r=0):
    return (span+r)*cos(a),.08+(rise+r)*sin(a)

group('09  •  Brick vault')
profile = [(-11,-1),(-span,-1)]+[arch(pi-i*pi/43) for i in range(44)]
profile += [(span,-1),(11,-1)]+[(x,path_height(x)) for x in range(11,-12,-1)]
B.wall('Canal bridge',profile,0,3.9,'Bridge brick',.018)
group('10  •  Keystone and coping')
for sign in (-1,1):
    B.box(sign*(span+.217),-.027,.098,.584,.306,.193,'Travertine',.026)
    for j in range(4):
        B.box(sign*(span+.926+j*.842),-.018,.062,.833,.139,.305,
              'Dock' if j%2 else 'Quay',.013)
for i in range(43):
    a,b = (i+.015)*pi/43,(i+.985)*pi/43
    width = .565 if i==21 else .413
    B.wall('Voussoir',[arch(a),arch(a,width),arch(b,width),arch(b)],-.091,.235,
           'Capping' if i % 7 != 1 else 'Travertine',.018)
for i in range(32):
    x = -11+i*.6875
    h = path_height(x)
    k = path_height(x+.68)
    B.wall('Deck cornice',[(x,h-.15),(x+.68,k-.15),(x+.68,k+.09),(x,h+.09)],
           -.19,4.26,'Capping',.019)
for i in range(27):
    x,z = arch((i+.74)*pi/27.48,-.043)
    line(B(x,-.056,z),B(x,.051,z+.093),.032,iron,n=5)
    finial(B(x,-.032,z),.071,'Lantern glass')
    if i%4==1:
        lamp('Arch filament',B(x,-.21,z),4,.153,'ffad4e')

# The roof slates sit in staggered courses along each roof plane.
def slate(name,a,b):
    laid(name,(a,b,'171c24'),(.307,.176),'roof',.464,.213,.007,.66,.39,.026)

slate('Violet slate','544653','302d3a')
slate('Welsh slate','436071','192734')
slate('Worn slate','64646b','30313b')

# Front profiles of the canal houses. The stepped gable is capped one
# course at a time. Curved shoulders on the adjoining houses meet a neck.
def shoulders(kind,w,rise):
    a = w/2
    if kind == 'step':
        path = [(a,0)]
        for i in range(1,6):
            v = rise*i/5
            path += [(a*(6-i)/6,v),(a*(5-i)/6,v)]
        return path[:-1]
    if kind in ('neck','bell'):
        path = [(a,0),(a,.14)]
        for i in range(13):
            t = i/12
            x = 1-(.67 if kind=='neck' else .715)*(1-(1-t)**(2.25 if kind=='neck' else 2.76))
            path.append((a*x,.15+rise*(.67*t**1.54)))
        path.append((path[-1][0],rise))
        return path
    return [(a,0),(0,rise)]

# Stepped reveals, curtains and timber sashes in front of the deep glazing.
def sash(L,u,z,w,h,room,attic=False,store=False):
    detailed = w>.635
    f = .056 if detailed else .036
    casing = ivory if not attic else 'Capping'
    # Recess the iron backing inside the painted frame. Running the sides
    # flush with the lintel leaves black seams in oblique light.
    L.bar(u,-.041,z,w+1.64*f,.071,h+1.64*f,iron)
    L.bar(u,-.088,z,w,.057,h,room)
    if detailed:
        if not attic and rand(0,1)<.53:
            for sign in (-1,1):
                pleat = rand(.04,.135)*w
                L.bar(u+sign*(w-pleat)/2,-.129,z,pleat,.019,h,'Day curtain')
        if not store and rand(0,1)<.345:
            length = rand(.12,.37)*h
            L.bar(u,-.135,z+(h-length)/2,w,.024,length,choose(['Linen','Quay','Day curtain']))
        # Small readable silhouettes behind the clear shop windows. Keep the
        # reveal deep enough that the glass catches the sunset independently.
        if store:
            for k in range(2):
                t = -.39+k*.101
                L.bar(u,-.131,z+t*h,w*.831,.022,.037,'Dock')
                for j in range(5):
                    size = .039+.039*(1+sin(j*2.31+u*1.09+k))
                    L.bar(u+(j-2)*w*.147,-.131,z+t*h+size/2+.018,
                          w*.094,.023,size,('Leather','Barge enamel','Dock')[(j+k)%3])
            for k in (-1,1):
                x = u+w*.243*k
                L.bar(x,-.131,z+.375*h,.011,.022,.197*h,iron)
                L.bar(x,-.132,z+.257*h,w*.129,.021,.047,'Dock')
                L.bar(x,-.13,z+.236*h,w*.09,.022,.028,'Lantern glass')
        elif not attic and room!='Fanlight':
            L.bar(u+w*.222,-.133,z-h*.409,.16,.024,.116,'Dock')
            for j in (-1,0,1):
                line(L(u+w*.222,-.134,z-h*.411),L(u+w*.222+j*.112,-.134,z-h*(.239+.051*abs(j))),
                     .012,iron,.021,n=4)
        # A real glass pane over the joinery. The frame casts a narrow shadow inside.
        piece('Low iron glass',[L(u+dx*w,-.149,z+dz*h) for dx,dz in
             ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],[(0,1,2,3)])
    for side in (-1,1):
        L.bar(u+side*(w+f)/2,-.134,z,f,.15,h+f*.4,casing)
        L.bar(u,-.141,z+side*(h+f)/2,w+2.25*f,.156,f,casing)
    L.bar(u,-.143,z-h/2-f,w+f*3.8,.25,f*1.68,ivory)
    L.bar(u,-.172,z+h*.14,w,.053,f*.85,iron if attic else 'Dock')
    L.bar(u,-.171,z,w*.039,.041,h,'Dock' if store else iron)
    if detailed:
        L.bar(u,-.157,z+h*.323,w,.041,.021,iron)
        L.bar(u,-.157,z-h*.179,w,.041,.018,iron)
        if w>.91:
            for side in (-1,1):
                L.bar(u+side*w*.253,-.157,z,.016,.05,h,iron)
        if not attic:
            # Light stone inserts break up the brick lintel.
            for j in (-1,0,1):
                L.bar(u+j*w*.464,-.047,z+h/2+f*2.21,.108,.091,.106,'Capping')

def entrance(L,u,w,h,paint):
    L.bar(u,-.111,.474*h,w,.213,.948*h,paint)
    for sign in (-1,1):
        L.bar(u+sign*w*.54,-.178,h*.46,.13,.329,h*.939,ivory)
        L.bar(u+sign*w*.54,-.177,h*.903,.196,.41,.125,'Capping')
        for t in (.26,.54):
            L.bar(u+sign*w*.222,-.23,t*h,w*.365,.05,h*.23,iron)
            L.bar(u+sign*w*.222,-.272,t*h,w*.286,.064,h*.202,paint)
    L.bar(u,-.236,h*.729,w,.084,h*.051,ivory)
    L.bar(u,-.237,h*.81,w*.956,.081,h*.127,'Golden room')
    L.bar(u,-.187,h*.971,w+.39,.451,.119,ivory)
    for dx in (-.259,0,.259):
        L.bar(u+w*dx,-.293,h*.811,.028,.046,h*.131,iron)
    L.bar(u,-.297,.47*h,.276,.068,.062,gold)
    L.bar(u,-.302,.062,w+.31,.584,.16,'Capping')

def detail_house(L,w,h,peak,kind,floors,index):
    high = w>3.44
    a = w/2
    pitch = h/floors
    shop = high and index in (1,2,4)
    door = 1 if index%3 else 0
    if shop:
        L.bar(0,-.026,pitch*.548,w,.079,pitch*1.042,'Capping')
        for i in range(4):
            u = (i-1.5)*w*.302
            L.bar(u,-.19,pitch*.5,.124,.35,pitch,ivory)
            L.bar(u,-.193,pitch*.952,.249,.366,.157,'Capping')
        L.bar(0,-.201,pitch,w+.09,.52,.164,ivory)
        L.bar(0,-.151,pitch+.142,w+.026,.359,.091,lead)
    if high:
        line(L(a-.05,-.18,.063),L(a-.05,-.18,h),.059,lead)
        for k in range(1,floors+1):
            v = k*pitch-.19
            line(L(a-.05,-.18,v),L(a-.05,-.18,v+.057),.078,'Aluminium')
        L.bar(0,-.073,h-.132,w,.083,.114,'Quay')
    for i in range(floors):
        for j in range(3):
            u = (j-1)*w*.302
            v = (i+.49)*pitch
            if i==0 and j==door:
                paint = ('Barge enamel','2c394d','5f2421','Barge enamel','543522')[index%5]
                entrance(L,u,w*.212,pitch*.965,paint)
                continue
            room = choose(('Coffee room','Golden room','Golden room','Parchment')) if i==0 else choose((
                'Fanlight','Fanlight','Fanlight','Coffee room','Coffee room','Golden room'))
            if index==3 and i==2 and j==1:
                room = 'Golden room'
            sash(L,u,v,w*(.191 if i==0 else .176),pitch*(.772 if i==0 else .694),room,store=i==0)
        if i and high:
            for side in (-1,1):
                x = side*w*.169
                line(L(x-.061,-.103,pitch*i-.064),L(x+.063,-.103,pitch*i+.075),.023,iron)
                line(L(x+.066,-.103,pitch*i-.064),L(x-.061,-.103,pitch*i+.075),.023,iron)
        if i and index==2:
            L.bar(0,-.06,pitch*i-.052,w+.043,.149,.046,'Capping')
    if kind=='step':
        for sign in (-1,1):
            sash(L,.094*w*sign,h+.248*peak,.13*w,.296*peak,'Fanlight',True)
        sash(L,0,h+.636*peak,.137*w,.228*peak,'Coffee room',True)
    elif kind in ('bell','neck'):
        sash(L,0,h+.244*peak,.196*w,.322*peak,'Golden room' if index==3 else 'Coffee room',True)
        sash(L,0,h+.663*peak,.151*w,.265*peak,'Fanlight',True)
        if high:
            for sign in (-1,1):
                side = sign*(.5*w-.281)
                t = [i/41 for i in range(42)]
                scroll = [L(side+sign*(.031+.184*k)*cos(k*2.66*pi),-.15,
                            h+.374+(.031+.184*k)*sin(k*2.66*pi)) for k in t]
                pipe(scroll,.042,ivory,7)
                line(L(side,-.118,h+.374),L(side,-.196,h+.374),.073,gold,n=12)
            if kind=='bell':
                L.bar(0,-.139,h+peak,.272,.174,.417,ivory)
                ball(L(0,-.097,h+peak+.48),(.136,.15,.19),'Capping')
    else:
        sash(L,0,h+.27*peak,.16*w,.31*peak,'Coffee room',True)
    if high:
        v = h+.873*peak
        L.bar(0,-.413,v,.109,.884,.122,iron)
        line(L(0,-.828,v),L(0,-.828,v-.181),.017,gold)
        line(L(0,-.764,v-.057),L(0,-.111,v-.268),.033,iron)
    # Overlapping courses of slate and rounded ridge tiles.
    roof_h = peak*.72
    for sign in (-1,1):
        for j in range(13):
            f = j/13
            u = sign*(w/2+.088)*f
            v = h+roof_h*(1-f)+.126
            line(L(u,.256,v),L(u,5.982,v),.016,lead,n=5)
    line(L(0,.183,h+roof_h+.116),L(0,6.05,h+roof_h+.116),.074,lead)


lots = []
def house(x,d,w,h,peak,wall,kind,angle=.32,z=.825,depth=5.65,floors=4):
    L = Plot(x,d,z,angle)
    lots.append((L,w,h,peak,kind,floors))
    a = w/2
    L.box(0,depth/2+.073,h/2,w-.012,depth,h,wall,.023)
    if d<-15:
        # The street slopes towards the water on both sides of the vault.
        L.bar(0,depth/2+.073,-.614,w-.014,depth,1.234,'Wharf')
    flank = shoulders(kind,w,peak)
    profile = [(-a,0),(a,0)]+[(u,h+v) for u,v in flank]
    profile.extend((-u,h+v) for u,v in reversed(flank) if u>.001)
    L.wall('Canal gable',profile,-.025,.265,wall,.014)
    ridge = peak*.72
    finish = 'Welsh slate' if kind=='step' else 'Violet slate' if kind=='neck' else 'Worn slate'
    L.wall('Loft',[(-a,h-.02),(a,h-.02),(0,h+ridge)],.16,depth-.08,wall)
    for sign in (-1,1):
        edge = a+.088
        slope = L.box(sign*edge/2,depth/2+.24,h+ridge*.5+.035,
                      sqrt(edge**2+ridge**2)+.12,depth+.16,.116,finish)
        slope.rotation_euler.y = sign*atan2(ridge,edge)
    if w>3 and kind!='neck':
        pos = -1.291 if kind=='step' else .66 if kind=='bell' else -.41
        flue_base = h+ridge-(.872 if kind=='step' else 0)
        L.box(pos,depth*.68,flue_base+.039,.373,.485,1.21,wall)
        L.bar(pos,depth*.68,flue_base+.641,.462,.591,.135,'Capping')
        for offset in (-.121,.121):
            line(L(pos,depth*.68+offset,flue_base+.69),L(pos,depth*.68+offset,flue_base+.942),.077,'Faded red',n=10)
    L.bar(0,-.071,.195,w+.03,.21,.39,'Capping')
    L.bar(0,-.072,h+.051,w+.113,.264,.116,ivory)
    if kind == 'step':
        for sign in (-1,1):
            for u,v in flank[1::2]:
                width = a/6
                if u > width+.001:
                    L.bar(sign*(u-width/2),.063,h+v,width+.142,.51,.118,ivory)
                elif sign > 0:
                    # A single cap crosses the top of the stepped gable.
                    L.bar(0.,.063,h+v,2*width+.142,.51,.118,ivory)
    elif kind in ('neck','bell'):
        for sign in (-1,1):
            pipe([L(sign*(u-.043),-.113,h+v) for u,v in flank],.079,ivory,10)
        b = flank[-1][0]
        cap = b+.21
        L.bar(0,.053,h+peak,cap*2,.54,.142,ivory)
        if kind=='neck':
            arc = [(cap*cos(i*pi/24),h+peak+.421*sin(i*pi/24)) for i in range(25)]
            L.wall('Pediment',arc,-.081,.325,'Capping')
            pipe([L(u,-.145,v) for u,v in arc],.061,ivory,9)
            inner = [L(u*.836,-.123,h+peak+(v-h-peak)*.762) for u,v in arc]
            pipe(inner,.029,gold,7)
        else:
            # Late baroque bell gable with a broken pediment, rosette and
            # limestone scrolls curving inward to meet the central cartouche.
            for sign in (-1,1):
                curve = []
                for i in range(23):
                    t = i/22
                    u = cap*(1-t*.84)
                    v = peak-.164+.478*(t*t*(3-2*t))
                    curve.append((u,v))
                L.wall('Crest carving',[(sign*cap,h+peak-.25),(sign*cap*.155,h+peak-.25)]+
                       [(sign*u,h+v) for u,v in reversed(curve)],-.153,.431,'Capping')
                pipe([L(sign*u,-.213,h+v) for u,v in curve],.062,ivory,8)
                scroll = [L(sign*(.564+(.145*t+.031)*sin(t*pi*2.46)),-.187,
                            h+peak-.141+(.145*t+.031)*cos(t*pi*2.46)) for t in [j/33 for j in range(34)]]
                pipe(scroll,.035,ivory,6)
            for rad,d,m in ((.281,-.251,ivory),(.212,-.298,'Quay'),(.138,-.33,gold)):
                line(L(0,d+.108,h+peak+.113),L(0,d,h+peak+.113),rad,m,n=16)
            for j in range(8):
                a = j*pi/4
                line(L(.066*cos(a),-.342,h+peak+.113+.066*sin(a)),
                     L(.177*cos(a),-.342,h+peak+.113+.177*sin(a)),.037,ivory,.017,n=5)

group('09  •  Seventeenth century frontage')
def row(start,d,angle,items,z=.825):
    for width,h,peak,mat,gable,floors in items:
        house(start+width*cos(angle)/2,d+width*sin(angle)/2,width,h,peak,mat,gable,angle,z,floors=floors)
        start += width*cos(angle)
        d += width*sin(angle)
    return start,d

x,d = row(-17.16,-8.24,.324,[
    (4.48,7.78,2.43,'Coffee','neck',4),
    (4.55,8.08,2.54,'Charcoal','peak',4),
    (4.81,7.91,2.81,'Oxblood','step',4),
    (4.06,7.58,2.74,'Charcoal','neck',4),
    (4.08,7.32,2.61,'Merchant','bell',4)])
row(x,d,.54,[
    (2.38,4.81,1.48,'Charcoal','neck',3),
    (2.11,4.46,1.37,'Oxblood','step',3),
    (2.38,4.58,1.36,'Merchant','peak',3),
    (2.25,4.72,1.25,'Charcoal','bell',3)])
row(11.09,1.48,-.64,[
    (3.11,5.35,1.74,'Ginger','neck',3),
    (3.3,6.55,2.45,'Charcoal','step',3),
    (4.1,6.32,2.39,'Merchant','neck',3),
    (4.18,7.43,1.85,'Coffee','peak',4)])

group('10  •  Glazed shopfronts')
for i,inputs in enumerate(lots):
    detail_house(*inputs,i)

# The belfry of the Oude Kerk. It grows around its clock, so the dial keeps its place.
group('09  •  Clock tower')
grown = 1.8
T = Plot(7.626,19.06,5.694-4.256*grown,.24,grown)
def stem(a,b,r,mat,tip=None,n=7):
    line(T(*a),T(*b),r*grown,mat,None if tip is None else tip*grown,n)
T.box(0,0,2.38,1.748,1.88,5.609,'Merchant')
T.box(0,0,5.51,1.287,1.31,1.038,lead)
for u in (-.248,.248):
    T.bar(u,-.677,5.553,.102,.085,.734,'Capping')
for x in (-.839,.839):
    T.bar(x,-.911,4.22,.116,.27,1.358,'Capping')
for z,w,h,m in [(3.551,2,.15,'Capping'),(4.836,1.89,.17,'Capping'),
                (5.052,1.891,.182,lead),(5.147,1.71,.125,ivory),
                (6.265,1.57,.129,ivory),(6.37,1.56,.11,lead),
                (6.462,1.248,.084,ivory)]:
    T.box(0,0,z-.3 if z>6 else z,w,w,h,m)
for x in (-.584,.584):
    for d in (-.58,.58):
        stem((x,d,5.137),(x,d,6.008),.104,'Capping',.071,8)
        stem((x,d,6.037),(x,d,6.463),.071,gold,.019,8)
for i in range(8):
    a = i*pi/4
    u,v = .416*cos(a),.416*sin(a)
    stem((u,v,6.151),(u,v,6.953),.079,'Capping',.064,8)
for h,j,r,t,m in [(6.52,6.829,.251,.245,iron),(7.23,7.342,.599,.577,ivory),
                  (7.342,7.553,.49,.253,lead),(7.541,7.756,.25,.275,gold),
                  (7.756,7.976,.275,.386,lead),(7.976,8.176,.386,.23,lead),
                  (8.176,8.283,.256,.132,gold),(8.283,8.553,.135,.03,lead),
                  (8.572,9.02,.033,.022,gold)]:
    stem((0,0,h-.3),(0,0,j-.3),r,m,t,14)
stem((-.137,0,8.597),(.137,0,8.597),.024,gold)
ball(T(0,0,8.33),(.086*grown,.086*grown,.117*grown),gold)
for loc,mat,r in [(-.959,'Capping',.49),(-1,gold,.45),(-1.056,iron,.398)]:
    stem((0,loc+.056,4.256),(0,loc,4.256),r,mat,n=28)
for i in range(12):
    a = i*pi/6
    stem((.319*cos(a),-1.061,4.256+.319*sin(a)),(.377*cos(a),-1.061,4.256+.377*sin(a)),.019,'Strip',n=5)
for u,v in ((-.251,.164),(.172,.173)):
    stem((0,-1.078,4.256),(u,-1.078,4.256+v),.026,'Strip')
lamp('Belfry',T(.18,-.53,6.544),8.,.4,'ffda94')
lamp('Tower wash',T(.1,-1.74,3.85),80,1.1,'ffcc83',T(0,-.94,5.839))

# Stone quays. Step the two banks up to the slightly arched road.
group('10  •  Quays')
# Tumbled setts laid across the towpath. The paving follows the approach
# gradient right up to the stone coping at either end of the arch.
def pavers(name,tone,shade,size):
    nt,bs,block = laid(name,(tone,shade,'524741'),(size*1.61,size),
                       'street',.64,.08,size*.036,.87,.56,.031)
    # The porous setts dry at uneven rates, leaving satin patches.
    damp = nt.nodes.new('ShaderNodeTexNoise')
    damp.inputs['Scale'].default_value = .716
    damp.inputs['Detail'].default_value = 2.1
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],damp.inputs[0])
    wet = nt.nodes.new('ShaderNodeMapRange')
    wet.inputs[1].default_value = .221
    wet.inputs[2].default_value = .641
    wet.inputs[3].default_value = .222
    wet.inputs[4].default_value = .736
    nt.links.new(damp.outputs['Fac'],wet.inputs[0])
    nt.links.new(wet.outputs[0],bs.inputs['Roughness'])
    mottle = nt.nodes.new('ShaderNodeMixRGB')
    mottle.blend_type = 'MULTIPLY'
    mottle.inputs[0].default_value = .517
    nt.links.new(block.outputs[0],mottle.inputs[1])
    nt.links.new(damp.outputs['Fac'],mottle.inputs[2])
    nt.links.new(mottle.outputs[0],bs.inputs['Base Color'])

pavers('Setts','99594a','603e39',.29)
pavers('Cobblestones','bfa895','775e52',.392)
Q = Plot(0,-8,.825,.19)
Q.box(0,7,-1.55,96,14,3.017,'Wharf')
Q.box(0,7,-.037,96,14,.079,'Setts')
Q.box(0,0,0,18.8,.449,.202,'Capping')
for i in range(-5,6):
    x = i*3.251+.426
    d = -8.09+x*.192
    city_lamp(x,d,.91,h=2.653,power=11)

def bank_x(sign,d):
    return sign*9.14+.044*(-d-18)-.00055*max(0,-d-47)**2

def bank_h(d):
    high = bridge_d+1.85
    if d>high:
        return .812+1.23*exp(-((d-high)/3.35)**2)
    return .216+1.82*exp(-((d-high)/10.11)**2)

bank_segments = 157
for sign in (-1,1):
    vs = []
    faces = []
    for i in range(bank_segments+1):
        d = 3-i
        x = bank_x(sign,d)
        h = bank_h(d)
        vs.extend([(x,d,-2.17),(x,d,h),(x+sign*45,d,h),(x+sign*45,d,-2.17)])
        if i:
            for j in range(3):
                k = (i-1)*4+j
                f = (k,k+4,k+5,k+1)
                faces.append(f if sign>0 else tuple(reversed(f)))
            if d>-8+x*.192:
                continue
            px,py,pz = vs[-7]
            a = xyz((px+x)/2,(py+d)/2,(pz+h)/2)
            cap = box(a,(.52,1.006,.174),'Capping',.015,-yaw+atan2(x-px,1))
            cap.rotation_euler.x = atan2(pz-h,1)
    # Keep one continuous ground chart across the long strips of setts.
    quay = mesh('Towpath',vs,faces,['Wharf','Cobblestones'],indices=[0,1,0]*bank_segments)
    quay.rotation_euler.z = -yaw

def post(p,h,fat=.052):
    def section(a,b,r,k,mat=iron):
        line(p+up*a*h,p+up*b*h,h*fat*r,mat,h*fat*k,7)
    section(0,.079,1.86,1.68)
    section(.079,.178,1.28,1.24)
    section(.178,.95,1,.78)
    section(.92,.972,1.19,1.22)
    section(.97,.997,1.08,1.07,gold)
    section(.996,1.07,1.22,.05)

# Wrought iron balustrades, following the camber on both sides.
for d,height in ((.64,1.34),(3.78,1.21)):
    for i in range(13):
        x = (i-6)*1.8
        p = B(x,d,path_height(x)+.091)
        post(p,height)
        if i:
            for a,r in ((.19,.026),(.56,.036),(.926,.047)):
                line(prev+up*height*a,p+up*height*a,r,iron,n=8)
            for t in (.28,.72):
                v = prev.lerp(p,t)
                line(v+up*height*.19,v+up*height*.926,.018,iron,n=6)
        prev = p

# Extend mooring eyes over the coping so the lines clear the lip of the
# quay. Keep the two lines outboard of the cabin, even at the steep rise.
launch_posts = []
barge_eyes = []
for sign in (-1,1):
    for i in range(41):
        d = bridge_d-1.28-3.41*i
        x = bank_x(sign,d)+sign*.121
        h = 1.172
        p = xyz(x,d,bank_h(d)+.093)
        post(p,h,.061)
        if sign == 1 and i in (2,5,15,17):
            root = p+up*h*.423
            eye = root+xyz(-.426,0,0)
            line(root,eye,.051,iron,n=9)
            ring = eye-up*.128
            pipe([ring+xyz(.036*cos(t*pi/9),.128*cos(t*pi/9),.128*sin(t*pi/9))
                  for t in range(19)],.028,gold,7)
            eyes = barge_eyes if i <= 5 else launch_posts
            eyes.append(ring-up*.123)
        finial(p+up*h*1.031,.073*h,iron)
        if i:
            for k,r in ((.331,.032),(.935,.038)):
                line(prev+up*prev_h*k,p+up*h*k,r*h,iron,n=10)
            if i>3 and i%4==2:
                line(p+up*h*.211,p+up*h*.211+xyz(-sign*.371,0,0),.051,gold,n=8)
                ring = p+up*(h*.211-.144)+xyz(-sign*.379,0,0)
                pipe([ring+xyz(.098*cos(t*pi/9),.106*cos(t*pi/9),.174*sin(t*pi/9))
                      for t in range(19)],.025,gold,7)
                if sign==-1 and i==10:
                    bow_ring = ring
        prev,prev_h = p,h
    for i in range(59):
        d = -34.3-i*1.493
        x = bank_x(sign,d)
        alt = 'Capping' if i%3 else 'Sandstone'
        angle = atan2(bank_x(sign,d-.5)-bank_x(sign,d+.5),1)
        sett = box(xyz(x+sign*.468,d,bank_h(d)+.023),(.451,1.491,.061),alt,.026,-yaw+angle)
        sett.rotation_euler.x = atan2(bank_h(d+.74)-bank_h(d-.74),1.49)

# From water level, arched cellar doors open onto a low timber landing.
# Their fanlights and shaded dock lamps throw broken streaks under the span.
for k in (-1,0,1):
    x = .753+2.83*k
    archway = [(x-.913,-2.121),(x+.913,-2.121)]
    archway += [(x+.913*cos(i*pi/18),-.941+.559*sin(i*pi/18)) for i in range(19)]
    Q.wall('Waterside cellar',archway,-.069,.198,'Dock')
    pipe([Q(u,-.163,z) for u,z in archway[2:]],.095,'Quay')
    for sign in (-1,1):
        u = x+.39*sign
        Q.bar(u,-.172,-1.43,.741,.131,1.254,'Barge enamel')
        for i in (-1,0,1):
            Q.bar(u+.207*i,-.246,-1.232,.153,.067,.627,
                  ('Golden room','Coffee room','Parchment')[i+k-1])
        Q.bar(u,-.287,-1.201,.677,.063,.043,iron)
        Q.bar(x+sign*.881,-.125,-1.519,.153,.164,1.22,'Quay')
    Q.bar(x,-.212,-.772,1.617,.134,.061,iron)
for i in range(13):
    slab(0,-9.525-i*.197,-1.314,10.81,.185,.147,'Dock',.015)
for x in (-4.83,-2.61,-.48,1.74,3.83):
    d = -11.723
    line(xyz(x,d,-1.83),xyz(x,d,-.21),.114,'Dock',.087,10)
    line(xyz(x,d,-.29),xyz(x,d,-.19),.121,iron,.128,10)
    line(xyz(x,d,-.183),xyz(x,d,.058),.081,'Lantern glass',.094,8)
    line(xyz(x,d,.059),xyz(x,d,.127),.117,iron,.025,8)
    lamp('Landing',xyz(x,d-.266,-.15),18,.19,'ff9825')
    lamp('Cellar',xyz(x,-10.105,-.148),9,.414,'ffc475',xyz(x,-8.5,-1.014))

# Leaning city bikes, with curved mudguards, spoked wheels and leather saddles.
surface('Wine red','8a271c',.29,.36)
surface('British green','134331',.32,.37)
surface('Leather','8b5325',.47)
def bicycle(x,d,scale,direction,frame,dutch,path=B):
    def f(u,v,w):
        a = x+direction*u*scale
        road = path_height(a)+.12 if path is B else .025
        return path(a,d+(v+.07*w)*scale,road+w*scale)
    def tube(a,b,r,m=None):
        line(f(*a),f(*b),r*scale,m or frame,n=7)
    for side in (-1,1):
        u = .592*side
        def ring(t,r,z=.42):
            return f(u+r*cos(t),0,z+r*sin(t))
        for r,s,m in [(.414,.032,iron),(.38,.011,'Aluminium')]:
            pipe([ring(t*pi/18,r) for t in range(37)],scale*s,m)
        for j in range(10):
            line(f(u,0,.42),ring(pi*j/5,.38),.005*scale,'Aluminium',n=4)
        pipe([ring(t*pi/18,.461) for t in range(1,18)],scale*.019,frame)
        tube((u,-.063,.42),(u,.063,.42),.041,gold)
    base = (-.112,-.052,.346)
    fork = (.454,-.052,.962)
    seat = (-.331,-.052,1.016)
    back = (-.592,-.052,.42)
    for a,b in ((base,fork),(base,seat),(base,back),(back,seat),
                (fork,(.592,-.052,.42)),(seat,(-.368,-.052,1.136))):
        tube(a,b,.031)
    if dutch:
        pipe([f(-.25,-.059,.632),f(.07,-.059,.529),f(.304,-.059,.841),f(.446,-.059,.936)],scale*.032,frame)
    else:
        line(f(*seat),f(*fork),scale*.032,frame)
    tube((-.514,-.039,1.13),(-.21,-.039,1.14),.068,'Leather')
    tube(fork,(.379,-.042,1.244),.029,'Aluminium')
    tube((.385,-.285,1.239),(.385,.215,1.239),.024,'Aluminium')
    for v in (-.284,.215):
        tube((.385,v,1.239),(.193,v,1.3),.029,'Leather')
    pipe([f(-.112+.148*cos(i*pi/9),-.098,.346+.148*sin(i*pi/9)) for i in range(19)],scale*.021,iron)
    tube((-.112,-.1,.346),(-.261,-.163,.203),.022,'Aluminium')

for bike in [(-6.32,.218,1.154,-1,iron,True),(-.57,.228,1.204,1,'British green',False),
             (5.724,.216,1.217,-1,'Wine red',True)]:
    bicycle(*bike)

# A converted tjalk. The ends pull up and round inwards, leaving a narrow
# walk along either side of the teak deck. The cabin roof is cambered too.
group('10  •  Woonboot')
# Lie along the quay with a little room for the fenders.
H = Plot(7.99,-29.06,level,-1.445,.511)
stations = [(-7.95,.06,.617),(-7.88,.428,.59),(-7.57,.962,.467),(-7.09,1.464,.314),
            (-6.37,1.784,.176),(-5.16,1.96,.068),(-3.42,2.018,.021),(-1,2.028,0),
            (2.4,2.023,.019),(4.58,1.979,.081),(5.58,1.862,.141),(6.22,1.611,.206),
            (6.72,1.144,.269),(6.935,.611,.354),(7,.051,.385)]
layers = [(-.47,.787,iron),(.041,.947,iron),(.23,.994,'Barge enamel'),
          (.873,1.004,'Barge enamel'),(1.062,1,ivory),(1.138,.984,'Leather'),(1.27,.97,None)]
for sign in (-1,1):
    winding = (0,1,2,3) if sign<0 else (3,2,1,0)
    for x,w,sheer in stations:
        points = [H(x,sign*w*k,z+sheer) for z,k,_ in layers]
        if x>stations[0][0]:
            for i,(_,_,mat) in enumerate(layers[:-1]):
                piece(mat,[prev[i],points[i],points[i+1],prev[i+1]],[winding])
        prev = points
    for z,k,r,m in ((.167,.999,.058,'Faded red'),(.86,1.012,.052,iron),
                    (1.169,.99,.056,'Leather'),(1.253,.98,.041,gold)):
        pipe([H(x,k*sign*w,z+sheer) for x,w,sheer in stations],r*H.scale,m)
for x,w,sheer in (stations[0],stations[-1]):
    piece(iron,[H(x,sign*w*k,z+sheer) for sign in (-1,1) for z,k,_ in layers],
          [(i,i+1,i+8,i+7) if x<0 else (i+7,i+8,i+1,i) for i in range(6)])
for (x,w,h),(u,v,j) in zip(stations,stations[1:]):
    piece(iron,[H(x,-w*.787,h-.47),H(u,-v*.787,j-.47),H(u,v*.787,j-.47),H(x,w*.787,h-.47)],
          [(0,3,2,1)])
    piece('Quarter sawn oak',[H(x,-w*.977,h+1.27),H(u,-v*.977,j+1.27),
                              H(u,v*.977,j+1.27),H(x,w*.977,h+1.27)],[(0,1,2,3)])
for x in (-7.36,6.33):
    line(H(x,0,1.38),H(x,0,2.12),.086*H.scale,iron,n=10)
    line(H(x,0,2.07),H(x,0,2.16),.143*H.scale,gold,n=10)
for x in (-5.74,-1.54,3.84,5.31):
    line(H(x,-1.838,1.36),H(x,-2.113,1.012),.024*H.scale,'Quay')
    line(H(x,-2.113,1.012),H(x+.043,-2.247,.226),.165*H.scale,'Quay' if x==-1.54 else iron,.128*H.scale,14)
    line(H(x,-2.113,1.012),H(x-.019,-2.086,1.09),.166*H.scale,'Dock',.056*H.scale,10)
for cleat,anchor in zip((-7.36,6.33),barge_eyes):
    rope = [H(cleat,0,2.073).lerp(anchor,t/16)-up*.266*sin(t*pi/16) for t in range(17)]
    pipe(rope,.036,'Quarter sawn oak')

H.box(-.19,0,2.344,10.32,2.93,2.16,'Barge enamel',.041)
for i in range(17):
    z = 1.304+i*.128
    H.bar(-.19,-1.48,z,10.24,.035,.019,iron)
for i in range(8):
    x = -4.651+1.271*i
    door = i==2
    h = 1.94 if door else 1.41
    z = 3.21-h/2
    H.bar(x,-1.504,z,1.156,.09,h+.152,iron)
    H.bar(x,-1.568,z,1.074,.084,h+.058,'Quarter sawn oak')
    if door:
        H.bar(x,-1.627,z,.964,.07,h,'Barge enamel')
        H.bar(x-.366,-1.699,2.064,.104,.068,.082,gold)
        H.bar(x,-1.68,2.737,.728,.045,.811,'Coffee room')
        continue
    room = ['Golden room','Coffee room','','Golden room','Parchment','Coffee room','Golden room','Parchment'][i]
    H.bar(x,-1.629,z,.981,.049,h,room)
    for j in (-1,1):
        H.bar(x+j*.432,-1.682,z,.116,.039,h,'Day curtain')
    H.bar(x,-1.724,z,.063,.076,h,iron)
    H.bar(x,-1.725,z+.258,.992,.079,.069,iron)
    H.bar(x,-1.648,z-h/2-.038,1.183,.317,.072,'Leather')
for sign in (-1,1):
    H.bar(5.014,sign*.682,2.534,.143,1.163,1.427,'Leather')
    H.bar(5.091,sign*.682,2.534,.052,1.04,1.289,'Golden room')
    H.bar(5.133,sign*.682,2.534,.046,.051,1.337,iron)
    H.bar(5.133,sign*.682,2.82,.051,1.09,.064,iron)
    H.bar(-.19,sign*1.59,3.417,10.87,.291,.158,ivory)
    for z,r in [(1.493,.033),(1.593,.021)]:
        line(H(-5.41,sign*1.516,z),H(4.953,sign*1.516,z),r*H.scale,gold)
for x in (-5.356,4.976):
    beam = [(j-6)*.245 for j in range(13)]
    ends = [H(x,beam[0],3.362),H(x,beam[-1],3.362)]
    ends.extend(H(x,d,3.759-.079*d*d) for d in reversed(beam))
    if x<0:
        ends.reverse()
    piece('Barge enamel',ends,[tuple(range(len(ends)))])
for i in range(6):
    x = -4.418+i*1.693
    H.bar(x,1.508,2.438,1.206,.114,1.183,'Leather')
    H.bar(x,1.58,2.438,1.074,.051,1.065,'Fanlight')
    H.bar(x,1.611,2.59,1.088,.052,.047,iron)
    H.bar(x,1.611,2.438,.043,.047,1.073,iron)
for i in range(13):
    d = (i-6)*.285
    z = 3.762-.079*d*d
    H.box(-.19,d,z,10.93,.307,.121,lead,.018).rotation_euler.x = -.158*d
for x in (-4.294,-1.311,3.19):
    H.box(x,0,3.851,1.454,.961,.16,'Leather')
    H.box(x,0,3.951,1.31,.818,.064,'Blue glass')
    for u in (-1,0,1):
        H.bar(x+u*.314,0,3.996,.053,.812,.025,iron)
for z,k,r,m in ((3.741,3.914,.243,iron),(3.914,4.603,.128,lead),(4.603,4.672,.217,iron)):
    line(H(1.501,.418,z),H(1.501,.418,k),r*H.scale,m,n=16)
lamp('Saloon',H(-3.86,-2.016,2.441),4,.318,'ffb45f',H(-4.463,-1.38,3.367))
lamp('Galley',H(1.859,-2.148,2.181),5.2,.359,'ffb35d',H(2,-1.59,1.541))

# A small rowing boat tied to the opposite bank. The narrow shell opens
# towards the thwarts, with a pair of oars stowed along the gunwales.
R = Plot(-5.64,-54.31,level,-1.203)
for side in (-1,1):
    winding = (0,1,2,3) if side>0 else (3,2,1,0)
    for j in range(19):
        t = j*pi/18
        u = -2.39*cos(t)
        w = side*.883*sin(t)
        h = .466+.224*cos(t)**2
        section = [R(u,w*k,z) for k,z in ((0,-.264),(.666,-.147),(1,h),(.892,h),(.675,.149),(0,.149))]
        if j:
            for i,m in enumerate((iron,'Wine red',ivory,'Leather','Quarter sawn oak')):
                piece(m,[prev[i],prev[i+1],section[i+1],section[i]],[winding])
            line(prev[2],section[2],.038,ivory)
        prev = section
    R.bar(side*.978,0,.389,.396,1.388,.075,'Leather')
    line(R(-1.02,side*.644,.514),R(1.303,side*.489,.483),.042,'Quarter sawn oak')
    R.bar(1.487,side*.481,.482,.577,.137,.062,'Quarter sawn oak')
pipe([R(-2.31,0,.666).lerp(bow_ring,t/12)-up*.447*sin(t*pi/12)
      for t in range(13)],.023,'Quarter sawn oak')

# A low open launch tied fore and aft along the market quay. A raised
# ridgepole under the striped canvas keeps rain off the after seats.
launch = Plot(bank_x(1,-71.18)-1.77,-71.18,level,-1.553)
for side in (-1,1):
    for j in range(25):
        u = j/12-1
        x = 3.18*u
        beam = side*(1.027-.376*u*u-.625*max(0,u)**3)
        gunwale = .621+.216*u*u
        rib = [launch(x,beam*k,z) for k,z in
               ((0,-.34),(.83,-.081),(1,gunwale-.165),(1,gunwale),(.91,gunwale),(.69,.17),(0,.17))]
        if j:
            for i,mat in enumerate((iron,'Deep sapphire',ivory,'Leather','Quarter sawn oak','Dock')):
                piece(mat,[prev[i],rib[i],rib[i+1],prev[i+1]],
                      [(0,1,2,3) if side < 0 else (3,2,1,0)])
            line(prev[3],rib[3],.043,'Quarter sawn oak',n=5)
        if j <= 10:
            ridge = launch(x,0,1.076-.084*u*u)
            if j:
                piece('Deep sapphire' if j%5 else ivory,[prev[3],rib[3],ridge,last_ridge],[(0,1,2,3)])
            last_ridge = ridge
        if j in (0,24):
            piece('Deep sapphire',[rib[k] for k in (0,1,2,3)]+[launch(x,0,gunwale)],[(0,1,2,3,4)])
        prev = rib
for x,w in ((.21,1.81),(1.72,1.46)):
    launch.bar(x,0,.532,.39,w,.087,'Quarter sawn oak')
for side,anchor in zip((-1,1),launch_posts):
    cleat = launch(side*2.83,.68 if side < 0 else .28,.843)
    line(cleat-up*.129,cleat+up*.057,.058,gold)
    pipe([cleat.lerp(anchor,j/12)-up*.245*sin(pi*j/12) for j in range(13)],.029,'Dock')

# A low rondvaartboot, leaving the bridge. Rounded ends and sliding glass
# bays keep the roof within the arch. The two open bays show the saloon.
def rondvaartboot():
    f = Plot(-.85,-23.44,level,-1.84,.84)
    surface('Canal vermilion','ce472e',.32,.16,('902821',(3,3,7),.012))
    surface('Canal glass','36586a',.17,.5,('254253',(3,3,4),.008))
    red = 'Canal vermilion'
    outline = [(-8.6,.29),(-8.35,1.17),(-7.88,1.7),(-7.1,1.91),(-6.,1.96),(4.8,1.96),
               (5.9,1.9),(6.89,1.68),(7.73,1.29),(8.43,.65),(8.76,.04)]
    for s in (-1,1):
        prev = None
        for x,w in outline:
            y, h = w*s,.94+.2*(abs(x)/8.76)**5
            edge = [f(x,y*t,z) for t,z in ((.78,-.58),(.98,.16),(1.,.573),(1.01,.678),(1.,h),(0.,h))]
            if prev:
                for i,mat in enumerate((iron,red,ivory,red,'Quarter sawn oak')):
                    piece(mat,[prev[i],edge[i],edge[i+1],prev[i+1]],[tuple(range(4))[::-s]])
                line(prev[3],edge[3],.078,iron,n=5)
            prev = edge
        for x in (-6.61,-3.4,.6,3.38,5.69):
            line(f(x,s*1.95,.95),f(x+.09,s*1.995,.28),.105,ivory,.09,7)
        pipe([f(x,s*w*.91,1.46) for x,w in outline[-5:]],.036,ivory)
        for x,w in outline[-5:]:
            line(f(x,s*w*.91,.98),f(x,s*w*.91,1.46),.031,ivory)
    for x,w in (outline[0],outline[-1]):
        piece(red,[f(x,t*w,z) for t,z in ((-.78,-.58),(.78,-.58),(1,1.1),(-1,1.1))],
              [(0,1,2,3) if x>0 else (3,2,1,0)])
    f.bar(-1.21,0.,1.02,12.24,3.68,.31,ivory)
    for s in (-1,1):
        f.bar(-1.19,s*1.845,1.07,12.1,.08,.074,gold)
    # Cream frames, cool skylights and warm side panes.
    def hoop(x):
        return [f(x,d,z) for d,z in ((-1.79,1.14),(-1.75,1.86),(-1.6,2.11),(-1.29,2.26),
                                     (0.,2.41),(1.29,2.26),(1.6,2.11),(1.75,1.86),(1.79,1.14))]
    ribs = [hoop(-7.1+i*1.3) for i in range(10)]
    for bay,(a,b) in enumerate(zip(ribs,ribs[1:])):
        for j in range(8):
            if bay in (3,4) and j in (3,4):
                continue
            mat = 'Canal glass' if j in (2,3,4,5) else ('Golden room','Coffee room','Parchment')[bay%3]
            piece(mat,[a[j],b[j],b[j+1],a[j+1]],[(0,1,2,3)])
    for i,rib in enumerate(ribs):
        pipe(rib,.062 if i in (0,9) else .042,ivory,n=5)
    for i in (1,3,5,7):
        line(ribs[0][i],ribs[-1][i],.04,ivory,n=5)
    piece('Canal glass',ribs[0],[tuple(range(9))])
    piece('Canal glass',ribs[-1],[tuple(reversed(range(9)))])
    for i in range(2,6):
        x = -6.44+i*1.3
        for s in (-1,1):
            f.bar(x-.35,s*.93,1.41,.17,1.03,.54,'Leather')
            line(f(x,s*1.18,1.28),f(x,s*1.18,1.75),.21,('284b60','c6792f','678267','a03a2d')[i%4],.175,7)
            line(f(x,s*1.18,1.73),f(x+.02,s*1.18,1.97),.123,'c38b65',.115,7)
            line(f(x+.02,s*1.18,1.91),f(x+.02,s*1.18,2.035),.14,'49372e',.093,7)
    # A raised pilothouse with sloping screens and a navigation light.
    f.bar(5.61,0.,1.23,1.74,2.46,.54,red)
    f.bar(5.62,0.,1.53,1.8,2.5,.14,ivory)
    f.bar(5.51,0.,1.93,1.61,2.28,.66,'Canal glass')
    for s in (-1,1):
        for v in (-1.,0.,1.):
            line(f(5.52+.805*s,v*1.146,1.58),f(5.52+.805*s,v*1.146,2.31),.046,ivory)
        f.bar(6.34,s*.61,1.68,.035,.92,.073,'Parchment')
        f.bar(7.74,1.29*s,1.42,.115,.125,.087,'Lantern glass')
    lamp('Cabin light',f(4.19,2.06,1.58),5.,.27,'ffbd73',f(4.3,2.13,.1))
    f.bar(5.55,0.,2.31,1.94,2.55,.115,ivory)
    line(f(5.88,0.,2.35),f(5.88,0.,2.58),.089,'Lantern glass')
    lamp('Bow light',f(8.63,0,1.47),8.,.18,'ffbd73',f(8.14,0.,.42))
    # Bow waves and a tapering propeller wash in the existing canal sheet.
    for vertex in canal.data.vertices:
        p = vertex.co-f.origin
        x, y = p.dot(f.right)/f.scale, abs(p.dot(f.inward))/f.scale
        if -19. < x < 9. and y < 8.:
            t = 8.74-x
            k = y-1.68*(1.-exp(-t*.58))-.194*t
            bow = .109*exp(-k*k*1.8-.101*t)*cos(7.3*k)
            wash = .042*exp(-y*y*.8-.17*abs(x+8.5))*sin(7.*x+2.3*y) if x < -8. else 0.
            vertex.co.z += (bow+wash)*f.scale


rondvaartboot()

# Corner houses stand back from the canal walk. Their lower roofs let
# the sun reach the underside of the bridge between the trees.
group('10  •  Canal corners')
for i,(x,d,w,h,peak,mat,kind,a,floors) in enumerate([
        (-16.31,-20.6,5.86,7.951,2.811,'Merchant','bell',.604,4),
        (-14.616,-39.5,5.117,6.72,2.56,'Coffee','step',.48,3),
        (16.11,-23.76,5.83,6.15,2.394,'Ginger','neck',-.455,3)]):
    house(x,d,w,h,peak,mat,kind,a,bank_h(d),depth=5.65,floors=floors)
    detail_house(*lots[-1],i+2)

group('11  •  Elms')
leaves.palette = [foliage('Elm '+tone,tone) for tone in
                  ['354517','4b641d','647d21','93a13a','b2b533']]
# Fine outer sprays on the three skyline elms. Breaks between the branching
# crowns leave enough negative space to read the clock and curved gables.
def elm(x,d,z,h,spread):
    foot = xyz(x,d,z)
    def trunk(t):
        return foot+h*xyz(.02*sin(5.6*t),-.019*sin(3.7*t),t)
    for i in range(8):
        line(trunk(i*.097),trunk((i+1)*.097),(.024-.0026*i)*h,'Bark',(.0215-.0026*i)*h,10)
    for i in range(15):
        a = i*2.4+.33
        side = xyz(cos(a),sin(a),0)
        f = i/15
        limb = trunk(.224+.46*f)
        tip = limb+h*(side*(.154-.118*f)*spread+up*rand(.216,.306))
        mid = limb.lerp(tip,.533)+side*.023*h-up*.041*h
        line(limb,mid,.0101*h,'Bark',.0071*h)
        line(mid,tip,.0071*h,'Bark',.0031*h)
        for j in range(7):
            b = a+j*2.4
            branch = xyz(cos(b),sin(b),0)
            p = mid.lerp(tip,rand(.38,.989))
            q = p+h*(branch*rand(.029,.084)*spread+up*rand(.055,.152))
            line(p,q,h*.0037,'Bark',h*.0016,n=5)
            for k in range(3):
                v = a+k*2.4+b
                bud = q+h*xyz(.026*cos(v),.027*sin(v),rand(-.024,.044))
                line(q,bud,.0016*h,'Bark',.0006*h,n=4)
                for _ in range(21):
                    t = rand(0,2*pi)
                    out = xyz(cos(t),sin(t),rand(-.972,.992))
                    root = bud+out*rand(.006,.036)*h
                    end = root+out*h*rand(.007,.016)-up*h*.002
                    leaves.leaf(root,end,h*rand(.0039,.0061),t+1.565,choose((0,1,1,2,2,3,4)),.006*h)
for x,d,h,w in ((3.703,-4.92,9.52,.673),(-10.493,-9.1,8.28,.94),(10.669,-3.77,8.82,1.022)):
    elm(x,d,.838,h,w)
for x,d,h,w in ((13.38,-1.84,6.83,1.021),(-14.07,-9.831,9.177,1.06)):
    city_tree(x,d,.838,h,w,True)
for x,d,h,w in [(-12.41,-21,8.08,.86),(-11.787,-32.6,7.802,.93),(-11.411,-48.461,6.51,1.06),
                (12.16,-15.87,8,.943),(13.98,-32.4,7.16,1.14),(14.358,-48.63,6.88,.91)]:
    city_tree(x,d,bank_h(d),h,w,True)

# Small hydrangeas with dense heads of pale and raspberry-pink florets.
group('11  •  Flowers and stoops')
surface('Flowerpot','b86645',.69,texture=('6d3925',(4,5,3),.043))
surface('Rose rim','c17d55',.59,texture=('8d5339',(2,3,6),.007))
surface('Loam','362821',.88)
hort = Batch([foliage('Petal '+tone,tone) for tone in
             ('617e31','395721','8ea13d','e65076','9a2348','ff82a1','ffafbd','ed778d','fff0c6','cc1747')])

def bloom(p,s,palette):
    for i in range(71):
        a,b = 2.4*i,(i+.5)/60-.206
        v = xyz(cos(a)*sqrt(1-b*b),sin(a)*sqrt(1-b*b),b)
        o = p+v*rand(.741,.982)*s
        dx = v.cross(up).normalized()*s*rand(.143,.251)
        dy = dx.cross(v)
        hort.face([o-dx,o+dy,o+dx,o-dy],choose(palette))

def hydrangeas(p,h,count=7):
    for i in range(count):
        a = 2.4*i
        f = rand(.18,.76)
        stem = xyz(cos(a)*h*f,sin(a)*h*f,h*rand(.526,.965)*(1.34-f*.66))
        tip = p+stem
        line(p,tip,.017*h,'Bark',n=4)
        for j in range(11):
            t = j*2.4+a
            v = xyz(cos(t),sin(t),rand(-.671,.282))
            u = p+stem*rand(.228,.821)
            hort.leaf(u,u+v*h*rand(.274,.634),h*rand(.095,.179),t+1.56,choose((0,1,1,2)),h*.117)
        bloom(tip,h*rand(.168,.318),choose(((3,4,5,9),(5,6,7,8),(3,5,6,9),(4,5,3,9))))

def pot(p,r):
    for bottom,top,a,b,m in ((0,.118,.7,.72,'Rose rim'),(.099,1.27,.698,1,'Flowerpot'),
                              (1.17,1.37,1.051,1.069,'Rose rim'),(1.37,1.385,.94,.941,'Loam')):
        line(p+up*r*bottom,p+up*r*top,r*a,m,r*b,22)
    hydrangeas(p+up*r*1.381,r*1.57,12)

for x,d,r in [(-9.124,-40.627,.621),(-10.163,-39.85,.458),(-9.533,-27.32,.596),
              (-10.541,-33.861,.447),(-9.42,-43.97,.464),(11.457,-40.21,.523),
              (11.813,-35.18,.541),(-9.761,-48.263,.521),(13.941,-18.38,.547)]:
    pot(xyz(x,d,bank_h(d)),r)
for x in (-4.16,3.021,8.695):
    h = path_height(x)+1.072
    B.box(x,.016,h,1.786,.58,.466,'Barge enamel',.05)
    B.bar(x,.002,h+.21,1.844,.677,.086,'Leather')
    for dx in (-.523,0,.525):
        hydrangeas(B(x+dx,-.077,h+.237),.643)
    for dx in (-.692,.692):
        pipe([B(x+dx,.016,h-.227),B(x+dx,.634,h-.232),
              B(x+dx,.634,h+.349),B(x+dx,.495,h+.362)],.046,iron)

for x,d,h,r in ((-6.136,-.873,1.465,.403),(-5.697,.046,1.342,.358),
                (-.716,-1.732,1.343,.216),(4.205,-1.723,1.415,.292),(6.015,-.89,1.521,.348)):
    pot(H(x,d,h),r*H.scale)

for i in (1,2,4,6):
    L,w,h,peak,kind,floors = lots[i]
    u = w*(.302 if i%2 else -.302)
    z = (1.95 if i==2 else 1.024)*h/floors
    L.box(u,-.312,z,1.159,.491,.313,'Barge enamel',.036)
    for side in (-1,1):
        line(L(u+side*.385,-.481,z-.139),L(u+side*.385,0,z-.409),.036,iron)
    hydrangeas(L(u,-.445,z+.138),.431)
    hydrangeas(L(u+.338,-.445,z+.164),.411)

# Creeping vines along door jambs and the pipework next to the brick steps.
for i in (1,2,4):
    L,w,h,_,_,_ = lots[i]
    for j in range(16):
        sign = -1 if i==4 else 1
        u = sign*w*.43+rand(-.16,.16)
        z = rand(.05,h*.27)
        for k in range(33):
            z += rand(.027,.134)
            u = .911*u+.089*sign*w*.43+rand(-.081,.081)
            t = rand(0,2*pi)
            start = L(u,-.29+rand(-.131,.02),z)
            hort.leaf(start,start+xyz(cos(t)*.21,sin(t)*.207,rand(-.134,.051)),.081,t+1.57,choose((0,1,2)),.074)
hort.flush('Geraniums & hydrangeas')['breeze'] = .34

# Spent florets and a handful of leaves collect in the lee of the rail.
litter = Batch([foliage('Petal drift '+t,t) for t in
                ('886045','85832a','df8a2f','cc896d','a73740','d95c75')])
rng.seed(365)
for j in range(290):
    d = rand(-58,-26)
    x = bank_x(-1,d)-rand(.19,1.83)
    tip = rand(.012,.068)
    p = xyz(x,d,bank_h(d)+.087)
    a = rand(0,2*pi)
    v = xyz(cos(a),sin(a),0)
    litter.leaf(p,p+v*rand(.105,.243)-up*tip,rand(.034,.082),a+1.57-yaw,choose((0,0,0,1,1,2)),.031)
for x,d in [(-9.883,-40.63),(-10.83,-35.24),(-11.12,-28.61)]:
    for j in range(38):
        a = rand(0,2*pi)
        p = xyz(x+rand(-2.212,2.622),d+rand(-3.642,3.327),bank_h(d)+.034)
        litter.leaf(p,p+xyz(.134*cos(a),.132*sin(a),-.011),.061,a+1.57-yaw,choose((1,2,3,4,5)),.014)
for x,d in [(-3.53,-42.53),(-2.82,-53.41),(.66,-51.14),(7.898,-40.12)]:
    for j in range(14):
        p = xyz(x+rand(-1.36,1.447),d+rand(-2.672,2.93),level+.014)
        a = rand(0,2*pi)
        litter.leaf(p,p+xyz(.174*cos(a),.174*sin(a),.007),.068,a+1.57-yaw,choose((0,1,2)),.012)
litter.flush('Along the towpath')

# Door lanterns and a little reflected warmth beneath the plaster cornices.
def townhouse_lamp(L,u,z,r):
    L.bar(u,-.31,z,r*.51,r*1.8,r*.65,iron)
    p = L(u,-.572,z-.127)
    pipe([L(u,-.266,z),L(u,-.392,z+.25),L(u,-.572,z+.25),p+up*.281],.022,iron)
    line(p,p+up*.247,r,'Lantern glass',r*1.335,6)
    line(p+up*.262,p+up*.364,r*1.58,iron,r*.196,6)
    line(p-up*.066,p,r*.26,iron,r*1.24,6)
    lamp('Stoop light',p+xyz(0,-.186,.085),8,.218,'ffaf53')
for i in (1,2,3,4,7):
    L,w,h,_,_,floors = lots[i]
    u = 0 if i%3 else -.302*w
    townhouse_lamp(L,u+.143*w,h/floors*.782,.102)
    if i<5:
        lamp('Window spill',L(-.118*w,-1.46,1.314),24,.93,'ffc079',L(.127*w,-.24,3.51))
        lamp('Brick wash',L(.18*w,-1.15,h*.784),15,1.725,'ffb96d',L(0,-.09,h))

for x in (-7.071,.812,7.904):
    p = B(x,.341,path_height(x)-.164)
    v = path_height(x)-.158
    B.bar(x,-.195,v,.283,.226,.104,iron)
    B.bar(x,-.237,v-.069,.227,.147,.037,'Strip')
    lamp('Bridge step lights',p-up*.174+xyz(0,-1.405,0),20,1.273,'ffa754',p-up*1.285)
    lamp('Bicycle path',B(x,1.025,path_height(x)+1.656),16,.633,'ffc579',B(x,.151,path_height(x)+.19))

# Flared glass with a suspended burner, cast iron stem and turned collars.
globe = surface('Low iron gaslight','ef9436',.18,.21,glow=1.91)
globe.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .379

def gaslight(x,d,h,power):
    foot = xyz(x,d,bank_h(d))
    def axis(z):
        return foot+up*z*h
    def band(a,b,r,t,m=iron,n=16):
        part = rod(axis(a),axis(b),r*h,m,t*h,n)
        part.rotation_euler.z = -yaw+.123
        return part
    for z,y,r,t in [(0,.032,.054,.049),(.032,.056,.049,.052),(.056,.088,.044,.037),
                    (.088,.171,.031,.028),(.171,.183,.039,.034),(.183,.223,.034,.019),
                    (.223,.667,.017,.011),(.663,.731,.013,.011),
                    (.731,.766,.012,.023),(.766,.795,.023,.051)]:
        band(z,y,r,t)
    for z,r in ((.033,.054),(.083,.039),(.165,.035),(.19,.035),(.236,.021),
                (.675,.018),(.722,.017),(.759,.021),(.791,.055)):
        band(z,z+.009,r,r)
    for z,r in ((.092,.035),(.741,.016),(.802,.052)):
        band(z,z+.004,r,r,gold)
    band(.795,.917,.048,.076,globe,6).visible_shadow=False
    band(.79,.842,.008,.011,gold,12)
    ball(axis(.857),(.014*h,.014*h,.025*h),'Filament')
    for i in range(6):
        a = pi*i/3+.123
        u = xyz(cos(a),sin(a),0)
        line(axis(.792)+u*h*.049,axis(.923)+u*h*.077,h*.0041,iron,n=7)
        v = axis(.771)+u*h*.011
        pipe([v,axis(.764)+u*h*.043,axis(.793)+u*h*.049],h*.0036,iron)
    band(.915,.927,.086,.089,n=6)
    band(.927,.968,.087,.033,n=6)
    band(.968,.974,.031,.026)
    band(.974,.987,.016,.01,gold)
    ball(axis(.988),(.011*h,.011*h,.014*h),iron)
    band(.996,1.016,.009,.001)
    lamp('Warm gaslight',axis(.867),power,.082*h,'ffac53')
    lamp('Lantern pool',axis(.476),power*1.65,h*.29,'ffba66',foot+xyz(-1.7,-2.83,0))

gaslight(-9.413,-35.336,4.281,46)
gaslight(11.302,-32.21,4.281,46)
city_lamp(8.14,bridge_d+2.18,2.31,h=4.331,power=28)

# Striped valances shade the western café and the tables under its windows.
group('10  •  Pavement cafés')
surface('Canvas','e7cea0',.81,texture=('c49d76',(3,5,8),.012))
surface('Claret','95463a',.79,texture=('642e2e',(3,5,8),.012))
def side_windows(plot,side):
    L,w,h,_,_,floors = plot
    for storey in range(floors):
        z = (storey+.496)*h/floors
        for j in range(3):
            d = .883+j*1.907
            a = side*w/2
            room = 'Coffee room' if (j+storey)%3 else 'Fanlight'
            L.bar(a+side*.032,d,z,.125,1.094,1.563,ivory)
            L.bar(a+side*.114,d,z,.06,.907,1.42,room)
            L.bar(a+side*.154,d,z,.041,.055,1.469,iron)
            for v in (-.217,.312):
                L.bar(a+side*.158,d,z+v,.046,.953,.043,iron)
            L.bar(a+side*.104,d,z-.795,.281,1.208,.112,'Capping')

L,w,h,_,_,floors = lots[-2]
for j in range(15):
    a = (j-7.5)*.341
    b = a+.342
    mat = 'Canvas' if j%2 else 'Claret'
    piece(mat,[L(a,-.19,2.624),L(a,-1.824,2.062),L(b,-1.824,2.062),L(b,-.19,2.624),
               L(a,-1.824,1.879),L((a+b)/2,-1.824,1.828),L(b,-1.824,1.879)],
              [(0,1,2,3),(1,4,5,6,2)])
for x in (-2.52,2.52):
    pipe([L(x,-.17,1.364),L(x,-1.824,2.07),L(x,-.17,2.609)],.037,iron)
line(L(-2.593,-1.824,2.06),L(2.593,-1.824,2.06),.034,iron)
lamp('Coffee bar',L(0,-1.136,2.05),49,.846,'ffbb67',L(0,-.72,.49))

# Round pedestal tables, bentwood chairs and small votive candles.
def table(x,d,angle):
    p = xyz(x,d,bank_h(d))
    def disc(z,t,r,mat,end=None,n=16):
        line(p+up*z,p+up*t,r,mat,end,n)
    disc(.011,.089,.358,iron,.216)
    disc(.073,.906,.089,iron,.057,8)
    disc(.887,.978,.654,'Leather',n=24)
    disc(.978,1.005,.649,'Capping',n=24)
    disc(1.01,1.187,.084,'Lantern glass',.073,8)
    disc(1.186,1.201,.089,gold,.076,8)
    for sign in (-1,1):
        t = angle if sign==1 else angle+3.428
        r = xyz(cos(t),sin(t),0)
        v = xyz(-sin(t),cos(t),0)
        cup = p+r*.411+v*.093
        line(cup+up*1.011,cup+up*1.039,.151,ivory,n=8)
        line(cup+up*1.04,cup+up*1.155,.062,ivory,.089,8)
        loc = p+r*1.088
        line(loc+up*.531,loc+up*.614,.336,'Leather',n=12)
        for j in (-1,1):
            for k in (-1,1):
                leg = r*j+v*k
                line(loc+leg*.244,loc+leg*.201+up*.56,.035,iron,n=5)
            line(loc+r*.19+v*j*.241+up*.517,loc+r*.306+v*j*.29+up*1.087,.037,'Leather')
        for level in (.875,1.125):
            hoop = [loc+up*level+r*(.284+.124*sin(t*pi/8))+v*(.309*cos(t*pi/8)) for t in range(9)]
            pipe(hoop,.044,'Leather',n=6)

table(-14.574,-44.21,.34)
table(-11.83,-42.934,-.481)
table(13.867,-29.644,-.391)
table(12.269,-38.053,.253)
table(14.547,-39.051,-.606)

# A pleated sunshade at the water's edge.
canopy = xyz(13.102,-36.755,bank_h(-36.755))
line(canopy,canopy+up*3.636,.065,'Quarter sawn oak')
line(canopy,canopy+up*.147,.38,iron,.234)
for i in range(10):
    def panel(offset,r,h):
        a = 2*pi*(i+offset)/10
        return canopy+xyz(cos(a)*r,sin(a)*r,h)
    rim = [panel(0,2.497,2.664),panel(.5,2.338,2.632),panel(1,2.497,2.664)]
    crown = [panel(t,.647,3.264) for t in (0,.5,1)]
    lower = [p-up*.177 for p in rim]
    piece('Canvas',rim+crown+[canopy+up*3.56],[(0,1,4,3),(1,2,5,4),(3,4,6),(4,5,6)])
    piece('Claret',rim+lower,[(0,3,4,1),(1,4,5,2)])
    pipe([canopy+up*3.556,crown[0],rim[0]],.021,'Leather')
    line(canopy+up*2.349,crown[0],.027,'Quarter sawn oak')
lamp('Café',canopy+up*2.49,61,.726,'ffb862',canopy+xyz(-.19,-2.3,.46))

# The stepping stones at the entrance transition to lower greenery.
for x,d in [(-14.22,-25.4),(14.57,-26.104)]:
    slab(x,d,bank_h(d)+.316,2.413,1.162,.632,'Dock',.045)
    for k in (-1,0,1):
        hydrangeas(xyz(x+.69*k,d,bank_h(d)+.638),.774,5)
hort.flush('Terrace flowers')['breeze'] = .44

# Follow the corners around the cross streets. Each terrace shares the
# gables, tiled roofs and courtyard windows of the canal houses. Their
# smaller panes have simpler glazing, with an occasional lit upper room.
group('10  •  Cross streets')
def terrace(side,x,d,turn,plots,corner=False):
    for w,h,peak,mat,kind in plots:
        dx = side*w*cos(turn)
        dd = -w*sin(turn)
        floors = 4 if h>7 else 3
        house(x+dx/2,d+dd/2,w,h,peak,mat,kind,-side*turn,
              bank_h(d+dd/2),floors=floors)
        L = lots[-1][0]
        storey = h/floors
        for i in range(floors):
            for j in (-1,0,1):
                u,z = j*w*.295,(i+.48)*storey
                if i==0 and j==side:
                    entrance(L,u,w*.195,storey*.897,'Barge enamel')
                    continue
                room = choose(('Fanlight','Fanlight','Fanlight','Coffee room','Golden room'))
                width,height = w*.184,storey*.681
                L.bar(u,-.062,z,width+.115,.152,height+.102,ivory)
                L.bar(u,-.154,z,width,.064,height,room)
                L.bar(u,-.195,z,.045,.044,height,iron)
                L.bar(u,-.211,z+height*.153,width,.057,.046,ivory)
                L.bar(u,-.139,z-height/2-.049,width+.218,.313,.085,'Capping')
        sash(L,0,h+.273*peak,w*.133,peak*.316,'Fanlight',attic=True)
        x,d = x+dx,d+dd
    if corner:
        side_windows(lots[-1],side)
        townhouse_lamp(L,side*w*.132,storey*.862,.124)

terrace(-1,-18.14,-8.84,.208,[
    (4.28,7.51,2.21,'Ginger','step'),(4.51,7.24,2.67,'Charcoal','neck'),
    (4.38,8.18,2.03,'Merchant','peak'),(4.21,7.29,2.38,'Coffee','bell'),
    (4.87,7.74,2.12,'Oxblood','step'),(4.92,6.53,2.27,'Coffee','neck'),
    (5.11,7.38,2.62,'Ginger','peak')])
terrace(1,24.19,-7.48,.25,[
    (4.63,7.22,2.29,'Oxblood','bell'),(4.08,7.98,2.13,'Charcoal','step'),
    (4.84,7.54,2.62,'Coffee','neck'),(4.13,7.53,2.44,'Merchant','peak'),
    (5.16,6.85,2.36,'Ginger','step'),(4.17,7.66,2.18,'Charcoal','neck')])

terrace(-1,-18.72,-22.268,.604,[
    (4.83,7.11,2.18,'Coffee','peak'),(4.39,7.67,2.41,'Charcoal','step'),
    (4.96,6.56,2.08,'Oxblood','neck'),(5.05,6.18,2.29,'Ginger','bell'),
    (4.05,6.43,1.98,'Coffee','peak'),(5.86,6.61,2.27,'Merchant','step')],corner=True)
terrace(1,18.73,-25.04,.455,[
    (4.27,6.94,2.62,'Charcoal','step'),(5.12,7.18,2.38,'Merchant','neck'),
    (4.31,6.16,1.93,'Coffee','peak'),(4.56,6.62,2.46,'Ginger','bell'),
    (4.87,6.96,2.12,'Charcoal','step'),(5.37,6.29,1.92,'Oxblood','neck')],corner=True)

terrace(-1,-16.89,-40.68,.48,[
    (4.44,6.26,2.13,'Merchant','peak'),(4.94,6.51,2.09,'Charcoal','bell'),
    (4.13,5.82,1.86,'Ginger','step'),(4.71,6.02,2.11,'Coffee','neck')],corner=True)
terrace(1,15.09,-43.7,.495,[
    (4.24,5.81,2.04,'Coffee','step'),(5.41,6.86,2.58,'Oxblood','neck'),
    (4.11,6.51,2.13,'Charcoal','peak'),(5.14,5.71,2.38,'Merchant','bell')],corner=True)

# At the next junction the façades turn along the towpath. Offset the
# entrances to leave an open space at the café on the eastern bank.
terrace(-1,-16.61,-59.46,1.33,[
    (4.81,5.52,1.68,'Coffee','step'),(5.43,6.01,1.91,'Ginger','bell'),
    (4.17,5.82,1.68,'Merchant','peak'),(5.3,6.49,2.14,'Charcoal','neck')],corner=True)
terrace(1,19.79,-64.18,1.409,[
    (5.51,6.44,1.82,'Merchant','peak'),(4.72,6.51,2.14,'Charcoal','neck'),
    (5.62,5.94,1.91,'Oxblood','step')],corner=True)

# A second row encloses the eastern lane. Look along its façades when
# the last tab opens a view past the end of the café block.
terrace(1,33.28,-57.44,1.379,[
    (4.74,6.33,1.75,'Ginger','neck'),(4.21,5.78,2.01,'Coffee','peak'),
    (4.45,5.89,1.97,'Oxblood','step'),(4.83,6.33,1.76,'Charcoal','bell')],corner=True)
for x,d,h in [(29.96,-60.45,7.22),(31.72,-69.64,5.97),(-29.83,-66.12,6.74)]:
    city_tree(x,d,bank_h(d),h,1.24,True)
    city_lamp(x-1.45,d+1.48,bank_h(d),h=3.74,power=19)
group('11  •  Canal walk')
for side in (-1,1):
    vs,fs = [],[]
    for i in range(103):
        d = -52-i
        # A darker strip of setts and two narrow kerbstones. The service
        # lane turns out toward the cross street beside the corner shops.
        a = 3.95
        # A flush crossing into the lane between the market and the café.
        b = 32.42 if i<=4 or 31<=i<=36 else 7.42
        for u in (a-.15,a,b,b+.15):
            vs.append((bank_x(side,d)+side*u,d,bank_h(d)+.024))
        if i:
            for j in range(3):
                k = (i-1)*4+j
                quad = (k,k+4,k+5,k+1)
                fs.append(quad if side>0 else tuple(reversed(quad)))
    lane = mesh('Towpath',vs,fs,['Capping','Setts'],indices=[0,1,0]*(len(fs)//3))
    lane.rotation_euler.z = -yaw

for x,d,h,w in [(-23.74,-28.81,10.91,1.31),(26.11,-32.18,9.76,1.14),
                (-18.67,-46.31,6.97,1.24),(22.73,-51.81,6.51,1.19),
                (-10.55,-62.75,5.59,1.12),(13.66,-63.43,7.91,1.26),
                (-15.47,-74.28,6.73,1.09),(14.11,-82.16,6.29,1.23),
                (-12.446,-88.62,6.63,1.129)]:
    city_tree(x,d,bank_h(d),h,w,True)

for side,d in ((-1,-52.48),(1,-56.14),(-1,-68.72),(1,-75.16),(-1,-84.12)):
    x = bank_x(side,d)+side*.931
    city_lamp(x,d,bank_h(d),h=3.82,power=23)
def towpath_seat(P):
    for j in (-1,1):
        P.bar(j*.919,0,.273,.108,.624,.544,iron)
        P.bar(j*.919,.28,.836,.098,.091,.671,iron)
    for j in (-1,0,1):
        P.bar(0,j*.204,.571,2.59,.178,.071,'Quarter sawn oak')
        P.bar(0,.222,.939+j*.153,2.59,.049,.132,'Quarter sawn oak')

for side,d in ((-1,-54.22),(1,-50.34),(-1,-65.07),(1,-69.11),(-1,-81.12),
               (1,-89.21),(-1,-112.15),(1,-118.15)):
    towpath_seat(Plot(bank_x(side,d)+side*3.19,d,bank_h(d),-side*1.54))

for side,d,m in ((-1,-50.26,iron),(1,-53.22,'British green'),(-1,-71.43,'Wine red')):
    P = Plot(bank_x(side,d)+side*.55,d,bank_h(d),side*1.43)
    bicycle(0,0,1.03,-1,m,True,P)

flush()

# Continue the cross streets at the outer edges of the pulled-back view.
# The short lower terraces sit well behind the trees on the canal walk.
group('11  •  Flower market')
# Carry the terraces through the lower edge of the wide camera. Stagger
# the ridges on opposite banks and leave a lane behind each frontage.
terrace(-1,-17.26,-92.86,1.494,[
    (4.94,5.23,1.91,'Coffee','neck'),(5.16,5.64,1.77,'Ginger','peak'),
    (4.84,5.77,1.92,'Charcoal','step'),(4.42,6.53,2.16,'Merchant','bell'),
    (5.02,6.18,1.86,'Oxblood','neck'),(4.65,5.31,1.94,'Ginger','step'),
    (5.12,5.81,2.03,'Charcoal','peak'),(4.28,6.35,1.76,'Coffee','neck')],corner=True)
terrace(1,21.31,-94.45,1.605,[
    (5.18,5.01,2.28,'Oxblood','step'),(4.84,5.79,1.71,'Merchant','peak'),
    (5.41,5.51,1.86,'Ginger','bell'),(4.31,5.13,1.92,'Coffee','neck'),
    (4.94,6.43,2.13,'Charcoal','step'),(4.45,6.21,1.94,'Merchant','peak'),
    (5.13,5.26,1.76,'Coffee','bell'),(4.73,6.04,2.01,'Oxblood','neck')],corner=True)
for side,x in ((-1,-33.16),(1,39.23)):
    for j in range(8):
        d = -79.45-j*5.1
        city_house(x,d,bank_h(d),5.08,6.9,6.7+.66*sin(2.4*j+side),
                   wall='brick',
                   roof=('step','dutch','front')[j%3],rot=-side*pi/2,
                   floors=3,bays=3,detail=0,roof_mat='slate')

# A small handcart, turned slightly towards the water. The flower trays
# lift out of the slatted bed and the red valance catches the late sun.
cart = Plot(-9.351,-87.447,bank_h(-87.447)+.031,1.047)
for sign in (-1,1):
    cart.bar(sign*1.122,0,.356,.077,.065,.682,'Quarter sawn oak')
    for j in (-1,1):
        cart.bar(sign*1.137,j*.341,1.411,.047,.048,1.838,'Barge enamel')
    cart.bar(0,sign*.409,.713,2.477,.072,.511,'Barge enamel')
    cart.bar(0,sign*.444,.947,2.584,.065,.063,ivory)
    cart.bar(0,sign*.449,.527,2.583,.063,.048,gold)
    x,y,z = -.739,sign*.524,.34
    wheel = [cart(x+.323*cos(j*pi/7),y,z+.323*sin(j*pi/7)) for j in range(15)]
    pipe(wheel,.031,iron,6)
    for q in wheel[:-1:2]:
        line(cart(x,y,z),q,.017,'Quarter sawn oak',n=4)
    for j in range(12):
        u,v = -1.551+j*.259,-1.551+(j+1)*.259
        tone = 'Canvas' if j%2 else 'Claret'
        piece(tone,[cart(t,s*sign,h) for t in (u,v)
                    for s,h in ((0,2.648),(.841,2.39),(.841,2.206))],
              [(0,3,4,1),(1,4,5,2)])
cart.bar(0,0,.5,2.579,.845,.117,'Quarter sawn oak')
cart.bar(.218,0,.711,3.015,.756,.087,'Quarter sawn oak')
cart.bar(0,0,2.593,3.096,.048,.121,ivory)
for i in range(5):
    x = (i-2)*.483
    cart.bar(x,0,.922,.452,.699,.223,'Rose rim')
    cart.bar(x,0,1.132,.435,.673,.221,'617a32')
    for j in range(8):
        t = 2.39*j
        u,v = x+.156*cos(t),.253*sin(t)
        z = 1.227+.033*(j%3)
        line(cart(u,v,z-.064),cart(u,v,z+.132),.047,('d9423c','ffc553','de4b73','ffecd4','ac233b')[i],.084,5)
lamp('Flower cart',cart(.246,-.172,2.204),6,.364,'ffc97f',cart(.26,-.194,.81))

for side,d,h in ((-1,-99.,6.21),(1,-96.2,6.62),(-1,-115.84,6.64),(1,-112.1,6.17)):
    x = bank_x(side,d)+side*(3.592 if side==-1 else 2.51)
    city_tree(x,d,bank_h(d),h,1.131,True,twigs=False)

for x,d,h in ((30.857,-86.543,6.914),(34.926,-94.411,7.38),(-27.31,-87.72,7.11)):
    city_tree(x,d,bank_h(d),h,1.162,True,twigs=False)
    towpath_seat(Plot(x-1.952,d,bank_h(d),-1.104))

for side,d in ((1,-86.681),(-1,-93.19),(1,-102.172),(-1,-107.54),(1,-119.15),
               (-1,-122.018),(1,-132.628),(-1,-139.918)):
    x = bank_x(side,d)+side*.923
    foot = xyz(x,d,bank_h(d)+.024)
    for a,b,r,k,m in ((0,.314,.161,.129,iron),(.311,.869,.104,.073,iron),
                      (.856,2.957,.061,.043,iron),(2.896,3.124,.041,.169,iron),
                      (3.121,3.606,.167,.241,'Lantern glass'),(3.598,3.843,.312,.043,iron)):
        line(foot+up*a,foot+up*b,r,m,k,7)
    finial(foot+up*3.871,.068,gold)
    if d > -130:
        lamp('Quay light',foot+up*2.914,16,.293,'ffae63')

from civic import strollers
paths=[(side*span+bank_x(side,d),d,bank_h(d)+.026,count) for side,span,d,count in (
       (-1,1.463,-38.39,2),(1,2.193,-46.271,1),(-1,1.847,-60.82,1),
       (1,1.943,-72.88,2),(-1,1.562,-86.356,1),(-1,1.631,-103.847,2))]
strollers('Canal walkers',8437,paths,['8c2931','485572','d28f37','1d3251','596561'],1.517)

flush()

# The city beyond the gables, from the Herengracht to the polders across the IJ.
import backdrop as bd
from city_kit import city_parts
from civic import frieze, lathe, rings
from math import ceil, floor

surface('Emperor blue','2b66c0',.36,.22)
surface('Dial blue','1b2540',.4,.2)
GABLES = {
    # The right half of each profile, as shares of the width and of the gable's height.
    'step': [(.5,0),(.5,.22),(.375,.22),(.375,.45),(.25,.45),(.25,.68),(.125,.68),(.125,1)],
    'neck': [(.5,0),(.5,.1),(.36,.26),(.25,.52),(.23,.94),(0,1.1)],
    'bell': [(.5,0),(.48,.18),(.36,.38),(.26,.64),(.21,.94),(0,1.04)],
    'spout': [(.5,0),(.09,.9),(.09,1.06)],
}


def behind(x):
    """Back walls of the canal houses."""
    if x < -17.2:
        return -2.1-.211*(-18.1-x)
    if x < 3.7:
        return -2.1+.336*(x+17.2)
    if x < 11.6:
        return 4.9+.6*(x-3.7)
    if x < 24.:
        return 9.6-.745*(x-11.6)
    return -.7-.255*(x-24.)


class Gordel(bd.City):
    """The kit's city with canal houses under white copings, and elms along the canals."""
    elm = ()

    def canal(self,points,width,elms=1.45,step=3.2):
        """A canal through (x, d) points, between two rows of elms with crowns of the given radius."""
        k = self.size(sum(d for _,d in points)/len(points))
        self.river(points,width,trees=False)
        for x,d,u,v in bd._walk(points,step*k):
            for g in (-1,1):
                if self.rng.random() < .88:
                    r = elms*self.size(d)
                    o = width/2+.85*r
                    self.elm = (*self.elm,(x-g*v*o,d+g*u*o,r*self.rng.uniform(.8,1.15)))

    def ring(self,j,width,elms=2.):
        """A canal along row j of the street plan. The elms stand as high as the gables."""
        c,s = cos(self.turn),sin(self.turn)
        a,b = self.cell
        way = []
        for i in range(-150,151):
            u,v = i*3.*c-(j+.5)*b*s,i*3.*s+(j+.5)*b*c
            x,d = self.place(u,v)
            if self.start-6 < d < self.far+6 and abs(x) < self.lens.reach(d)+8:
                way.append((x,d))
        k = self.size(sum(d for _,d in way)/len(way))
        self.canal(way,width*k,elms,4.4)

    def row(self,x,d):
        u,v = self.plan(x,d)
        return floor((v*cos(self.turn)-u*sin(self.turn))/self.cell[1])

    def _house(self,e,n,u,c,bays,deep,floors,m,style):
        rng,p,h = self.rng,m.pitch,m.storey
        kind = style['roof'] if isinstance(style['roof'],str) else rng.choice(style['roof'])
        if kind not in GABLES or m.k > 2 or n[1] < 0:
            return super()._house(e,n,u,c,bays,deep,floors,m,dict(style,roof='gabled' if kind in GABLES else kind))
        w,q = bays*p,deep*p
        def at(s,t,z=0.):
            return e[0]*(u+s)+n[0]*(c+t),e[1]*(u+s)+n[1]*(c+t),z
        x,d,_ = at(w/2,q/2)
        if not self.free(x,d,w,q,atan2(e[1],e[0])):
            return
        corners = (0,0),(w,0),(w,q),(0,q)
        z = floor(min(self.ground(*at(*v)[:2]) for v in corners)/h)*h
        eave = z+h*(floors+rng.uniform(.08,.3))
        b,i = self.batch(d),rng.randrange(len(m.walls))
        roof = rng.choice(m.roofs)
        seen = [self.lens.see(*at(*v,eave)) for v in corners]
        self.roofs.append((d,min(u for u,_ in seen),max(u for u,_ in seen),max(t for _,t in seen)))
        for (s,t),(k,o) in zip(corners[:2]+corners[3:],corners[1:3]+corners[:1]):
            b.add([at(s,t,z-1.4*h),at(k,o,z-1.4*h),at(k,o,eave),at(s,t,eave)],[(0,1,2,3)],m.walls[i])
        rise = style['rise']*w
        top,low = eave+rise,.12*h
        b.face([at(0,q,eave-low),at(0,.1*h,eave-low),at(w/2,.1*h,top),at(w/2,q,top)],roof)
        b.face([at(w,.1*h,eave-low),at(w,q,eave-low),at(w/2,q,top),at(w/2,.1*h,top)],roof)
        tall = rise+.3*h
        half = [(a*w,v*tall) for a,v in GABLES[kind]]
        ring = [(w/2+a,v) for a,v in half]+[(w/2-a,v) for a,v in half[::-1] if a]
        b.face([at(s,0,eave+v) for s,v in ring],m.plain[i])
        # Farther back the copings thin out, or the skyline would flicker.
        coping,k = (.17,.15,.1)[m.k]*h,.05*h
        for (a,v),(r,y) in zip(half,half[1:]):
            if kind == 'step' and abs(y-v) > 1e-6:
                continue
            for g in (-1,1):
                if kind == 'step':
                    edge = [(a+k,v+.5*coping),(r-k,v+.5*coping),(r-k,v-.6*coping),(a+k,v-.6*coping)]
                else:
                    edge = [(a+k,v),(r+k,y+.3*coping),(max(0.,r-.9*coping),y-.4*coping),(a-.9*coping,v)]
                face = [at(w/2+g*s,-.04*h,eave+o) for s,o in edge]
                b.face(face if g < 0 else face[::-1],white)
        if kind == 'step':
            b.face([at(w/2+s,-.04*h,eave+o) for s,o in ((-.15*w,tall-.5*coping),(.15*w,tall-.5*coping),
                                                        (.15*w,tall+.6*coping),(-.15*w,tall+.6*coping))],white)
        b.face([at(s,-.04*h,eave+o) for s,o in ((0,-.1*h),(w,-.1*h),(w,.06*h),(0,.06*h))],white)
        # Attic hatch under the hoisting beam.
        b.face([at(w/2+s,-.05*h,eave+o) for s,o in ((-.2*p,.3*h),(.2*p,.3*h),(.2*p,.95*h),(-.2*p,.95*h))],'smoke')
        if rng.random() < .7:
            b.block(*at(rng.choice((.3,.7))*w,q*rng.uniform(.4,.8),top-.2*h),.3*p,.3*p,1.1*h,rng.choice(self.stacks))


def side(a,u,v):
    """A point u along and v out from side a of a square tower. Side 0 looks towards the viewer."""
    return u*cos(a*pi/2)+v*sin(a*pi/2),u*sin(a*pi/2)-v*cos(a*pi/2)


def opening(b,a,out,u,z,w,h,mat):
    pts = [(-w/2,0),(w/2,0)]+[(w/2*cos(i*pi/6),h-w/2+w/2*sin(i*pi/6)) for i in range(7)]
    b.face([(*side(a,u+p,out),z+q) for p,q in pts],mat)


def dial(b,a,out,z,r,face='Dial blue'):
    for k,(size,mat) in enumerate(((1.,'Capping'),(.9,face))):
        b.face([(*side(a,size*r*cos(i*pi/10),out+.012*(k+1)),z+size*r*sin(i*pi/10)) for i in range(20)],mat)
    for i in range(12):
        t = i*pi/6
        b.face([(*side(a,r*(q*cos(t)-p*sin(t)),out+.04),z+r*(q*sin(t)+p*cos(t)))
                for q,p in ((.62,-.045),(.82,-.045),(.82,.045),(.62,.045))],gold)
    for t,l in ((.65,.46),(2.2,.66)):
        b.face([(*side(a,r*(q*cos(t)-p*sin(t)),out+.045),z+r*(q*sin(t)+p*cos(t)))
                for q,p in ((-.1,-.04),(l,-.04),(l,.04),(-.1,.04))],gold)


def westertoren(h):
    """Brick shaft, three grey stone tiers that step back, a red dial and the emperor's blue crown."""
    b = city_parts()
    w = .136*h
    stone,pale = 'a59c8f','d3cabb'
    b.block(0,0,.25*h,w,w,.5*h,'Merchant')
    for i in (-1,1):
        for j in (-1,1):
            b.block(i*.47*w,j*.47*w,.25*h,.1*w,.1*w,.5*h,'Capping')
    for z,t,o in ((.2,.01,1.08),(.36,.01,1.08),(.497,.022,1.18)):
        b.block(0,0,z*h,o*w,o*w,t*h,'Capping')
    for a in range(4):
        for u in (-.13,.13):
            opening(b,a,.505*w,u*w,.4*h,.15*w,.075*h,'smoke')
        opening(b,a,.505*w,0,.26*h,.16*w,.05*h,'smoke')
        opening(b,a,.505*w,0,.12*h,.16*w,.05*h,'smoke')
    # Each tier: its floor, height and width.
    for k,(z,t,s) in enumerate(((.508,.122,.84),(.642,.118,.65),(.772,.092,.47))):
        s *= w
        b.block(0,0,(z+.5*t)*h,.78*s,.78*s,t*h,stone)
        for a in range(4):
            if k:
                opening(b,a,.4*s,0,(z+(.055 if k == 1 else .012))*h,.34*s,(t-(.07 if k == 1 else .03))*h,'curtain')
            else:
                opening(b,a,.4*s,0,(z+.02)*h,.4*s,(t-.04)*h,'8d8478')
                b.face([(*side(a,.09*s*cos(i*pi/4),.41*s),(z+.06)*h+.11*s*sin(i*pi/4)) for i in range(8)],'Emperor blue')
            for u in (-.31,.31,.45):
                b.vertical(*side(a,u*s,.45*s),(z+.006)*h,(z+t-.008)*h,.05*s,pale,n=5)
        b.block(0,0,(z+t-.002)*h,1.2*s,1.2*s,.017*h,pale)
        b.block(0,0,(z+t+.01)*h,.98*s,.98*s,.012*h,lead)
        for a in range(4):
            q = side(a,.54*s,.54*s)
            urn = 'Emperor blue' if k == 0 else pale
            lathe(b,*q,[((z+t+.006)*h,.04*s),((z+t+.018)*h,.085*s),((z+t+.03)*h,.05*s)],urn,6)
            lathe(b,*q,[((z+t+.03)*h,.05*s),((z+t+.045)*h,.012*s)],gold,5)
    for a in range(4):
        # The dials stand in square frames that break through the cornice.
        b.block(*side(a,0,.29*w),.672*h,*((.4*w,.1*w) if a%2 == 0 else (.1*w,.4*w)),.062*h,pale)
        dial(b,a,.345*w,.672*h,.19*w,'a3392c')
    # The crown: a gilded circlet with points, and blue caps that close in an ogee.
    r = .035*h
    lathe(b,0,0,[(.876*h,.6*r),(.881*h,.95*r),(.893*h,.98*r)],gold,12)
    for i in range(8):
        a = i*pi/4+pi/8
        e = [(1.02*r*cos(a+t),1.02*r*sin(a+t),z*h) for t,z in ((-.26,.891),(.26,.891),(0,.907))]
        b.face(e,gold)
    curve = [(.891,.86),(.901,1.),(.912,1.06),(.923,.98),(.933,.77),(.941,.5),(.949,.27),(.956,.16)]
    lathe(b,0,0,[(z*h,q*r) for z,q in curve],'Emperor blue',16)
    for i in range(8):
        a = i*pi/4
        for (z,q),(y,o) in zip(curve[1:],curve[2:]):
            b.tube((1.01*q*r*cos(a),1.01*q*r*sin(a),z*h),(1.01*o*r*cos(a),1.01*o*r*sin(a),y*h),.07*r,gold,n=4)
    lathe(b,0,0,[(.954*h,.12*r),(.96*h,.32*r),(.968*h,.32*r),(.974*h,.1*r)],gold,8)
    b.tube((0,0,.97*h),(0,0,h),.06*r,gold,n=4)
    b.face([(.05*r,0,.983*h),(.8*r,0,.98*h),(.8*r,0,.996*h),(.05*r,0,.994*h)],gold)
    return b


def keyser(h,plan=4):
    """Hendrick de Keyser's towers: a brick shaft and cream lanterns that grow lighter towards the top.

    plan 4 is the Zuiderkerk with its columns and red dials, 8 the stout old Montelbaanstoren.
    """
    b,t = city_parts(),pi/8
    cream,shade = 'f3ecdc','cfc7b6'
    def ring(rows,mat,n=8):
        lathe(b,0,0,[(z*h,r*h) for z,r in rows],mat,n,t)
    def columns(z,y,r,size):
        for a in range(8):
            b.vertical(r*h*cos(a*pi/4+t),r*h*sin(a*pi/4+t),z*h,y*h,size*h,cream,n=5)
    def arches(z,y,r,width,mat):
        for a in range(8):
            c,s,o,q = cos(a*pi/4),sin(a*pi/4),r*h*cos(t)+.0015*h,.5*width*h
            pts = [(-q,z*h),(q,z*h),(q,y*h-q),(.6*q,y*h-.25*q),(0,y*h),(-.6*q,y*h-.25*q),(-q,y*h-q)]
            b.face([(o*c-u*s,o*s+u*c,v) for u,v in pts],mat)
    if plan == 4:
        w = .178*h
        b.block(0,0,.25*h,w,w,.5*h,'Merchant')
        for i in (-1,1):
            for j in (-1,1):
                b.block(i*.47*w,j*.47*w,.25*h,.1*w,.1*w,.5*h,'Capping')
        for z,o,q in ((.2,1.06,.01),(.36,1.06,.01),(.482,1.07,.018),(.503,1.17,.018)):
            b.block(0,0,z*h,o*w,o*w,q*h,'Capping')
        for a in range(4):
            opening(b,a,.505*w,0,.39*h,.3*w,.08*h,'Capping')
            for u in (-.07,.07):
                opening(b,a,.512*w,u*w,.397*h,.1*w,.062*h,'smoke')
            for z in (.08,.25):
                opening(b,a,.505*w,0,z*h,.16*w,.06*h,'smoke')
            lathe(b,*side(a,.5*w,.5*w),[(.512*h,.045*w),(.53*h,.07*w),(.552*h,.012*w)],cream,5)
        ring([(.51,.079),(.63,.077)],cream)
        arches(.527,.61,.0795,.034,shade)
        columns(.512,.63,.092,.0085)
        ring([(.628,.106),(.645,.108),(.652,.08)],cream)
        ring([(.65,.066),(.693,.064)],cream)
        for a in range(4):
            b.block(*side(a,0,.058*h),.672*h,*((.062*h,.018*h) if a%2 == 0 else (.018*h,.062*h)),.054*h,cream)
            dial(b,a,.0675*h,.672*h,.025*h,'b8402f')
        ring([(.693,.072),(.7,.072),(.708,.056)],'9aa0a4')
        ring([(.705,.051),(.755,.049)],cream)
        arches(.715,.746,.0515,.02,'smoke')
        ring([(.753,.061),(.772,.061)],cream)
        lantern = .772,.866,.032,.043
    else:
        ring([(0,.128),(.05,.122),(.502,.112)],'Merchant')
        for z,r in ((.27,.12),(.375,.117)):
            ring([(z,r),(z+.009,r)],'Capping')
        arches(.4,.485,.1135,.05,'6d3a2c')
        arches(.29,.33,.1165,.022,'Capping')
        arches(.11,.155,.12,.024,'Capping')
        ring([(.5,.122),(.518,.122)],cream)
        w = .15*h
        b.block(0,0,.557*h,w,w,.08*h,cream)
        for a in range(4):
            dial(b,a,.5*w,.558*h,.036*h,'23262c')
        b.block(0,0,.602*h,1.14*w,1.14*w,.013*h,cream)
        ring([(.608,.073),(.622,.058)],'9aa0a4')
        ring([(.615,.057),(.714,.053)],cream)
        arches(.642,.7,.0565,.024,'smoke')
        ring([(.712,.067),(.747,.067)],cream)
        arches(.722,.74,.067,.034,shade)
        lantern = .747,.84,.027,.037
    z,y,r,o = lantern
    # An open lantern, a little cage and the vane.
    ring([(z,.45*r),(y,.45*r)],'smoke',6)
    columns(z,y,r,.0062)
    ring([(y-.004,o),(y+.011,o),(y+.022,.55*o)],cream)
    ring([(y+.02,.3*o),(y+.034,.62*o),(y+.05,.6*o),(y+.066,.2*o),(y+.08,.1*o)],cream)
    lathe(b,0,0,[((y+.078)*h,.002*h),((y+.088)*h,.0105*h),((y+.098)*h,.002*h)],gold,6)
    b.tube((0,0,(y+.09)*h),(0,0,h),.003*h,gold,n=4)
    b.face([(.003*h,0,.985*h),(.03*h,0,.98*h),(.03*h,0,.996*h),(.003*h,0,.993*h)],gold)
    return b


def centraal(l):
    """Central Station on its island: two clock towers beside the main hall, long wings, and the train shed."""
    b = city_parts()
    brick,trim,roof = 'b4573a','ecd6b0','4b566a'
    wall = bd.facade(brick,.028*l,.034*l,pane=(.5,.62),frame=trim,lit=.6,glow=1.6)
    b.block(0,.08*l,-.03*l,1.24*l,.52*l,.06*l,'Quay')
    for x,w,d,z in ((0,1.,.09,.105),(0,.24,.12,.15),(-.46,.1,.12,.13),(.46,.1,.12,.13),(-.27,.07,.11,.125),(.27,.07,.11,.125)):
        b.block(x*l,0,z*l/2,w*l,d*l,z*l,wall)
        b.block(x*l,0,z*l,1.01*w*l,(d+.012)*l,.008*l,trim)
        frieze(b,x*l,0,[(z*l,1.02*w*l,(d+.016)*l),((z+.45*d)*l,max(.02,w-d)*l,.004*l)],roof)
    for s in (-1,1):
        x = .087*s*l
        b.block(x,-.068*l,.125*l,.05*l,.05*l,.25*l,brick)
        for z in (.11,.16,.245):
            b.block(x,-.068*l,z*l,.055*l,.055*l,.007*l,trim)
        b.block(x,-.0945*l,.21*l,.036*l,.004*l,.036*l,'f6e2ac')
        opening(b,0,.0945*l,x,.12*l,.018*l,.034*l,'honey')
        frieze(b,x,-.068*l,[(.248*l,.058*l,.058*l),(.325*l,.006*l,.006*l)],roof)
        for i in (-1,1):
            for j in (-1,1):
                lathe(b,x+i*.024*l,-.068*l+j*.024*l,[(.25*l,.007*l),(.283*l,.001*l)],trim,4)
        b.tube((x,-.068*l,.32*l),(x,-.068*l,.355*l),.002*l,gold,n=4)
    # The iron roof over the platforms runs along the water behind the building.
    arc = [(.09*cos(i*pi/6),.05+.105*sin(i*pi/6)) for i in range(7)]
    rows = [[((k/8-1)*.42*l,(.16+v)*l,z*l) for v,z in arc] for k in range(17)]
    for k,(p,q) in enumerate(zip(rows,rows[1:])):
        b.add(p+q,[(i,i+1,i+8,i+7) for i in range(6)],'9fb1bc' if k%2 else '7f95a3')
    b.add(rows[0]+rows[-1],[tuple(range(7))[::-1],tuple(range(7,14))],'d5dde0')
    return b


def eye(l):
    """The film museum across the IJ: white folds that rise to a prow over a band of glass."""
    b = city_parts()
    def fold(points,mat):
        # Along the quay, out from it, and the height, which is drawn a third steeper.
        b.face([(x*l,y*l,1.3*z*l) for x,y,z in points],mat)
    white_,shingle = 'fdfbf6','dfe1e2'
    glass = bd.facade('3c4b56',.021*l,.026*l,pane=(.94,.86),frame='71808a',glass=('2c3d49','7f9dac'),lit=.5,glow=1.7)
    brow = (-.171,-.13,.096),(-.015,-.11,.13),(.31,-.07,.2),(.5,-.1,.196)
    edge = (-.171,-.15,.077),(.152,-.16,.096),(.384,-.15,.123),(.476,-.13,.139)
    back = (-.329,.05,.116),(-.07,.12,.149),(.18,.1,.199)
    fold([*edge,brow[3],brow[2],brow[1],brow[0]],white_)
    fold([brow[0],brow[1],brow[2],back[2],back[1],back[0]],'eef0f0')
    fold([(-.415,-.06,.034),(-.348,-.09,.018),(-.213,-.12,.027),(-.335,-.1,.067),(-.329,-.1,.079),edge[0],brow[0],
          back[0],(-.402,.0,.107),(-.482,-.02,.095),(-.5,-.03,.061)],shingle)
    fold([(-.329,-.09,.08),(-.213,-.11,.024),(.06,-.11,.03),(.16,-.14,.097),edge[0]],glass)
    fold([(.055,-.13,.033),(.268,-.12,.037),(.293,-.12,.085),edge[3],edge[2],edge[1]],white_)
    fold([(.116,-.135,.038),(.246,-.135,.038),(.25,-.135,.075)],glass)
    b.block(.03*l,-.02*l,.018*l,.52*l,.16*l,.036*l,glass)
    b.block(.08*l,-.03*l,.002*l,.86*l,.3*l,.014*l,'cfcac0')
    return b


def adam(h):
    """The former Shell tower: a pale grid turned over its plinth, with a lit crown."""
    b = city_parts()
    r = .15*h
    b.block(0,0,.06*h,.56*h,.36*h,.12*h,'d4d2cc')
    b.block(0,-.181*h,.07*h,.5*h,.006*h,.05*h,'honey')
    wall = bd.facade('c3c9cf',.045*h,.042*h,pane=(.72,.6),frame='eef0f0',glass=('24364a','6d8ba4'),lit=.42,glow=1.5)
    b.vertical(0,0,.12*h,.8*h,r,wall,n=4)
    b.vertical(0,0,.8*h,.835*h,.8*r,'smoke',n=4)
    b.vertical(0,0,.835*h,.95*h,1.1*r,wall,n=4)
    b.vertical(0,0,.95*h,.962*h,1.14*r,'e8e6e0',n=4)
    b.vertical(0,0,.962*h,1.*h,.6*r,'c9482f',n=4)
    return b


def nemo(l):
    """The science museum rises from the harbour like the bow of a green ship."""
    b = city_parts()
    # Sections from the bow to the stern: position, height of the deck, half width at the foot and at the deck.
    hull = [(-.6,.6,.0,.03),(-.5,.585,.05,.12),(-.36,.55,.12,.2),(-.1,.47,.17,.23),(.2,.36,.18,.23),(.5,.24,.17,.2)]
    for (x0,z0,u0,v0),(x1,z1,u1,v1) in zip(hull,hull[1:]):
        f0,f1 = (.26 if x == -.6 else .1 if x == -.5 else 0. for x in (x0,x1))
        for g in (-1,1):
            for lo,hi,tone in ((0.,.34,'2f7d6a'),(.34,.42,'cfe0d2'),(.42,1.,'57a78f')):
                q = [(x*l,g*(u+(v-u)*t)*l,(f+(z-f)*t)*l) for x,z,u,v,f,t in
                     ((x0,z0,u0,v0,f0,lo),(x1,z1,u1,v1,f1,lo),(x1,z1,u1,v1,f1,hi),(x0,z0,u0,v0,f0,hi))]
                b.face(q if g < 0 else q[::-1],tone)
        b.face([(x0*l,-v0*l,z0*l),(x1*l,-v1*l,z1*l),(x1*l,v1*l,z1*l),(x0*l,v0*l,z0*l)],'c4b196')
    x,z,u,v = hull[-1]
    b.face([(x*l,-u*l,0),(x*l,u*l,0),(x*l,v*l,z*l),(x*l,-v*l,z*l)],'57a78f')
    b.block(.12*l,-.2*l,.05*l,.5*l,.03*l,.07*l,'honey')
    b.block(0,0,-.02*l,1.05*l,.5*l,.05*l,'Quay')
    return b


def indiaman(l):
    """The replica of the Amsterdam, a three-master with furled sails and a high stern."""
    b = city_parts()
    plan = ((-.5,-.3),(-.2,-.5),(.25,-.46),(.42,-.24),(.5,0),(.42,.24),(.25,.46),(-.2,.5),(-.5,.3))
    sheer = (.24,.15,.14,.17,.2,.17,.14,.15,.24)
    w = .27*l
    for z0,z1,q,m in ((-.05,.4,.84,'2c2624'),(.4,.66,.95,'d9a545'),(.66,1.,1.,'6b4330')):
        rings(b,[[(x*l*(1 if q == 1 or x < 0 else .97),y*w*q,k*l*z) for (x,y),k in zip(plan,sheer)] for z in (z0,z1)],m)
    b.block(-.44*l,0,.25*l,.12*l,.6*w,.06*l,'d9a545')
    for x,top in ((-.3,.68),(.02,.92),(.3,.76)):
        b.vertical(x*l,0,.1*l,top*l,.016*l,'8a6238',.008*l,n=5)
        for z,o in ((.42,.21),(.66,.16),(.86,.1)):
            b.tube(((x-.6*o)*l,-.8*o*l,z*top*l),((x+.6*o)*l,.8*o*l,z*top*l),.022*l,'f1e8d6',n=5)
        for g in (-1,1):
            b.tube((x*l,0,.9*top*l),((x-.06)*l,g*.5*w,.13*l),.004*l,'5a4638',n=3)
    b.tube((.45*l,0,.18*l),(.7*l,0,.34*l),.012*l,'8a6238',n=4)
    return b


def silodam(l):
    """Housing on a pier in the IJ, stacked and coloured like a container ship."""
    b = city_parts()
    for i in range(7):
        for j in range(4):
            tone = ('c8543a','e3c15a','5d7f92','efe6d6','8a4a36','6f8f7a','d98a4a')[(i*3+j*5)%7]
            b.block((i-3)*l/7,0,(j+.7)*.065*l,l/7.1,.16*l,.062*l,bd.facade(tone,.036*l,.065*l,lit=.4))
    for i in range(6):
        b.block((i-2.5)*l/6,0,-.02*l,.03*l,.12*l,.1*l,'8d8a86')
    return b


town = Gordel('Grachtengordel',1613,near=8.,far=100.,top=.432,level=.78,turn=.3,shrink=.42,cell=(18.,15.),
              storey=1.5,pitch=1.,street=.9,warp=.1,haze=(.03,.42),start=-14.)
white = bd._matter('efe6d6',town.haze,town.sky,shade=.92,grain=.8)


def horizon():
    def city(u,d,parts,turn=.3,**look):
        """Stand a landmark at u in the frame, d metres away."""
        town.put(parts,u/town.lens.scale(d,town.base(d)),d,turn,**look)
    # The Damrak leads up to the station, the Singel to the EYE, the Oudeschans to the old harbour.
    town.canal([(4.3,23.),(5.1,33.),(4.9,45.)],4.7)
    town.canal([(4.9,45.),(4.,60.),(2.6,74.),(1.6,90.)],3.9)
    town.canal([(-7.6,30.),(-9.4,42.),(-12.2,58.)],4.4)
    town.canal([(-12.2,58.),(-15.6,72.),(-20.,90.)],3.6)
    town.canal([(22.2,24.),(20.2,40.),(18.8,55.)],4.2)
    town.canal([(18.8,55.),(19.4,70.),(20.6,92.)],9.5,elms=1.2)
    canals = 2,5
    for j in canals:
        town.ring(j,5.6)
    # The Oude Kerk behind its own belfry.
    town.reserve(7.63,19.06,4.8,4.8,.24).reserve(7.4,12.,5.4,11.)
    town.put(bd.church(16.,0,wall='brick',roof='slate',nave=.7),12.8,25.5,-1.1,name='Oude Kerk',haze=.03,flood=.15)
    # Open squares in front of the towers keep their clocks in sight.
    town.reserve(-15.4,12.5,5.6,19.).reserve(14.9,42.5,4.2,11.,-.05)
    town.put(westertoren(15.4),-15.6,24.,.18,name='Westertoren',haze=.02,flood=.4)
    town.put(bd.church(15.,0,wall='brick',roof='slate',nave=.6),-13.4,31.,-.5,name='Westerkerk',haze=.05,flood=.15)
    city(-2.6,50.,bd.domed(6.9,4.5,wall='d9c7a4',cap='6f8680',wings=1.95,drum=.17),.12,name='Paleis op de Dam',haze=.12,flood=.35)
    city(6.3,50.,keyser(9.8,8),.3,name='Montelbaanstoren',haze=.08,flood=.4)
    city(4.8,79.,bd.domed(6.8,3.9,wall='9a7058',cap='56646f',wings=1.2,turrets=2,portico=False),.35,
         name='Sint-Nicolaaskerk',haze=.16,flood=.35)
    city(13.4,38.,keyser(12.6,4),.25,name='Zuiderkerk',haze=.05,flood=.4)
    city(-15.6,42.,bd.church(10.4,2,wall='redbrick',roof='slate',cap='slate',head='spire',crossing='tower'),.7,
         name='Posthoornkerk',haze=.1,flood=.3)
    city(-11.4,60.,bd.church(8.4,0,wall='brick',roof='redtile',crossing='turret',nave=.5,cap='5d6a75'),.9,
         name='Noorderkerk',haze=.14,flood=.2)
    city(17.6,70.,bd.church(8.6,1,wall='brick',roof='slate',cap='slate',head='needle'),.8,name='Oostelijke kerk',haze=.2,flood=.3)
    for x,d,r in town.elm:
        town.tree(x,d,r)
    def kinds(x,d):
        if town.row(x,d) in canals:
            return None
        return 'old' if town.rng.random() < .82 or d < 40 else 'quarter'
    town.fill(kinds=kinds,where=lambda x,d: behind(x)+1.5 < d < 85.,
              old=('step','neck','bell','spout','neck','gable'),rise=.72,floors=(3,4,4,5),roof=('gable','hip','mansard'),
              walls=('6b4034','8c4a36','54382f','a0563a','7a3f30','a58a72','5d4a40'),
              roofs=('8c4a3a','a2553f','4a4f5c','5b5f6b','74504a','b0603f'),
              lit=.34,lamps=5,apron=.5,leafy=.45)
    town.stats()

    bay = bd.water('Het IJ',near=84.,far=150.,level=town.base(84.)-.6,top=.404,haze=(.1,.36),glitter=2.)
    noord = bd.plain('Waterland',31,near=150.,far=214.,level=bay.base(150.)+.1,top=.3945,haze=(.3,.6),paint=130.,fill=False)
    def afloat(u,d,parts,turn=0.,**look):
        bd.put(parts,look.pop('name'),u/bay.lens.scale(d,bay.base(d)),d,bay.base(d)+look.pop('lift',0.),turn,**look)
    afloat(.5,93.5,centraal(17.),.05,name='Centraal Station',haze=.2,flood=.3,lift=.7)
    afloat(8.,88.,nemo(6.6),.42,name='NEMO',haze=.14,flood=.25,lift=.2)
    afloat(8.7,75.,indiaman(5.4),2.6,name='VOC-schip Amsterdam',haze=.08,lift=1.5)
    afloat(-9.4,97.,silodam(7.),.2,name='Silodam',haze=.2,lift=.4)
    for u,d,l,kind,turn,hull in ((4.6,112.,4.4,'ferry',.15,'2b5f9a'),(-1.6,122.,4.4,'ferry',3.3,'2b5f9a'),
                                 (12.6,108.,10.,'cruise',.1,'f4f1ea'),(-7.9,112.,1.7,'sail',.5,None),
                                 (7.4,118.,1.8,'sail',2.6,None),(-14.,122.,10.,'cargo',3.,'7a2f2a'),(5.9,132.,1.7,'sail',.2,None)):
        look = dict(hull=hull) if hull else {}
        afloat(u,d,bd.ship(l,kind,**look),turn,name=f'IJ {kind} {d:.0f}',haze=bay.air(d)*.7,paint=True)

    def across(u,top,parts,turn=0.,**look):
        x,d = noord.spot(u,top)
        bd.put(parts,look.pop('name'),x,d,noord.ground(x,d),turn,paint=True,**look)
    across(-5.,.4032,eye(9.),.1,name='EYE',haze=.12,flood=.4)
    across(-3.2,.4026,adam(4.3),.5,name="A'DAM Toren",haze=.16,flood=.2)
    across(-1.2,.4015,bd.windmill(2.6),.3,name="Molen d'Admiraal",haze=.24)
    across(-11.2,.4028,bd.crane(5.2,'slewing',tone='6b7f8a'),.2,name='NDSM-kraan',haze=.22)
    for u,turn in ((-15.6,.1),(-14.,.3)):
        across(u,.402,bd.crane(4.,'harbour',tone='3c6e8f'),turn,name=f'Havenkraan {u}',haze=.3)
    across(-18.4,.4,bd.chimney(5.,steam=2.4),name='Hemweg',haze=.34)
    bd.put(bd.bridge(17.,1.7,'arch',tone='c9d0d2'),'Schellingwouderbrug',12.6/bay.lens.scale(147.,bay.base(147.)),147.,
           bay.base(147.),-.12,haze=.34,paint=True)
    for u,top,h in ((5.4,.3952,3.),(6.7,.3956,3.2),(8.3,.3951,2.9),(9.9,.3955,3.1),(17.2,.3956,3.2),(19.4,.3953,3.),
                    (-9.6,.3952,3.),(-12.7,.3956,3.2),(-17.,.3952,3.),(-20.4,.3955,3.2)):
        across(u,top,bd.turbine(h,angle=.4+u),.2,name=f'Windturbine {u}',haze=.4)
    def shore(x,d):
        if d > 163:
            return noord.farmland(x,d)
        return 'industry' if x < -26 else 'villas' if noord.rng.random() < .6 else 'estate'
    noord.fill(kinds=shore,paving='93905a',lamps=0,glow=.12,leafy=.55,slabs=(3,4,5),
               roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'))


group('12  •  Grachtengordel tot Waterland')
horizon()

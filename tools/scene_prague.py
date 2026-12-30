"""The Vltava, Charles Bridge, Malá Strana and the Hradčany ridge.

In front lies a summer evening on both banks: a carousel, a café, a beer garden and a bandstand under
groups of trees, steps where the swans are fed, and on the water the landing stage, two restaurant
ships, tour boats, pedal boats and the ice breakers of the bridge."""
from math import acos, hypot
from random import Random
from hillside import TreeSpan, aim_camera, bevel, camera, color, foliage, key, moments
from city_kit import city_bond, city_material, city_parts, city_paving
from city_plots import Plots
from civic import frieze, lathe, strollers

# Sight down the six vaults from above the Old Town embankment, towards the
# west-north-west. The long lens keeps the near landing in proportion to the
# tower across the river. The tilt opens the slope up to the Castle behind it.
elevation = 8.4
pitch = elevation*pi/180
aim_camera(xyz(-2.717, -361.3, 1.5+361.3*sin(pitch)/cos(pitch)), elevation, 620)
camera.data.clip_end = 960
import backdrop as bd

# A private stream keeps the bridge independent of changes to planted banks.
dice = Random(1307)
pick, roll = dice.choice, dice.uniform
level = -.819
deck = 2.37
quay_offset = 10.08
surface('Vltava ashlar','bb9f80',.72,texture=('675544',(2.4,2.4,4.7),.022))
surface('Mortared stone','907862',.8,texture=('57483f',(3.2,3.2,5),.022))
surface('Prague coping','ccb397',.65,texture=('8e7863',(3.3,3.4,3.6),.012))
surface('River stain','564940',.39,texture=('2b2827',(3.3,3.4,3.6),.017))
surface('Old Town stone','806856',.77,texture=('473e36',(4,4,6),.018))
surface('Carved stone','987b60',.64,texture=('504033',(4,4,5),.014))
surface('Sandstone figures','584538',.57,texture=('302b29',(5,4,7),.009))
surface('Storm slate','34384a',.72,.08,('151824',(4,3,6),.012))
material('Storm slate').node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.14
surface('Bohemian bronze','41382e',.36,.56)
surface('Gilt finial','e6ac48',.27,.64)
surface('Gas mantle','ffaf43',.25,glow=9.7)
surface('Candlelight','ffc06e',.38,glow=1.7)
surface('Walnut frame','624232',.53)
surface('Tower glass','3d4246',.24,.32)
surface('Window reveal','262325',.8)
surface('Bell metal','628e80',.46,.41,('386961',(3,2,1.1),.009))
surface('Aged copper','548778',.46,.32,('386056',(5,3,1.4),.011))
surface('Tiled roof','bd5834',.59,texture=('8a3525',(4,6,10),.009))
surface('Dressed limestone','ebd2ad',.7,texture=('b29372',(3,3,4),.011))
for mat in ('Vltava ashlar','Old Town stone','Mortared stone'):
    city_bond(material(mat),True)
for mat in ('tile','redtile','Tiled roof'):
    city_bond(city_material(mat),course=.094)
city_bond(material('Storm slate'),course=.146)
bridge_blocks=['Ashlar '+str(i) for i in range(6)]
for mat,tone in zip(bridge_blocks,['9e846d','b19579','a88b73','826d5c','b29880','b39b85']):
    surface(mat,tone,.72,texture=('665342',(3.2,3.4,6.4),.012))

gold='Gilt finial'
iron='Bohemian bronze'
soot='Sandstone figures'
dark='Window reveal'
slate='Storm slate'
rim='Prague coping'
limestone='Dressed limestone'

group('12  •  Vltava')
lens = bd.Lens()

# Allow a full tree crown between the parapet and the first façade.
# The bridge abutment and gateway stay anchored to the same landing.
def bank_d(x):
    return -16.68+quay_offset+.083*x-.941*max(0,x-3.28)

def inlet(columns=132,rows=364,near=-187.):
    """The slow swell in the mesh, from past the closest ray to the far quay.

    The ripples that spread the reflections of the lamps are too short for
    it. Add their slopes to the normal, on top of the grain of the water.
    """
    def wave(i,j):
        t=j/rows
        x=lens.x+(2*i/columns-1)*max(33.,1.06*lens.reach(near-(8+near)*t))
        d=near+(bank_d(x)+.42-near)*t
        shear=.54*cos(x*.68+d*.33)+.42*sin(.51*x-.43*d)
        z=.023*sin(.39*x+1.64*d+shear)+.012*sin(1.17*x-2.36*d+.81*sin(.48*d))
        return xyz(x,d,level+z)
    grid_mesh('Inlet',columns,rows,wave,'Fjord')
    nt=material('Fjord').node_tree
    nodes,link=nt.nodes,nt.links.new
    nodes['Color Ramp'].color_ramp.elements[0].color=color('16342e')
    nodes['Color Ramp'].color_ramp.elements[1].color=color('518475')
    nodes['Principled BSDF'].inputs['Roughness'].default_value=.098
    nodes['Principled BSDF'].inputs['Metallic'].default_value=.593
    nodes['Bump'].inputs['Distance'].default_value=.057
    place=nodes.new('ShaderNodeNewGeometry').outputs['Position']
    def math(op,*values):
        n=nodes.new('ShaderNodeMath')
        n.operation=op
        for socket,v in zip(n.inputs,values):
            if isinstance(v,(int,float)): socket.default_value=v
            else: link(v,socket)
        return n.outputs[0]
    def along(u,v,shift=0.):
        n=nodes.new('ShaderNodeVectorMath')
        n.operation='DOT_PRODUCT'
        link(place,n.inputs[0])
        n.inputs[1].default_value=xyz(u,v,0)
        return math('ADD',n.outputs['Value'],shift)
    gust=math('MULTIPLY_ADD',math('SINE',along(.72,.6)),.19,.68)
    gust=math('MULTIPLY_ADD',math('SINE',along(.33,-.78)),.13,gust)
    bend=math('MULTIPLY',math('SINE',along(.51,-.43)),.9)
    height=math('MULTIPLY',math('SINE',math('ADD',along(1.03,6.95),bend)),.008)
    height=math('MULTIPLY_ADD',math('SINE',math('ADD',along(2.41,-13.7),bend)),.004,height)
    height=math('MULTIPLY',height,gust)
    height=math('MULTIPLY_ADD',math('SINE',along(4.43,16.1,.7)),.0018,height)
    ripple=nodes.new('ShaderNodeBump')
    ripple.inputs['Strength'].default_value=1.
    ripple.inputs['Distance'].default_value=1.
    link(height,ripple.inputs['Height'])
    link(ripple.outputs[0],nodes['Bump'].inputs['Normal'])

inlet()

def frame(x,d,z,rot=0):
    """Local coordinates in a building or along the bridge."""
    a,b=cos(rot),sin(rot)
    return lambda u,v,h:xyz(x+u*a-v*b,d+v*a+u*b,z+h)

def solid(at,x,d,z,w,l,h,mat,fillet=.012):
    origin=at(0,0,0)
    axis=at(1,0,0)-origin
    dims=(w*axis.length,l*(at(0,1,0)-origin).length,h*(at(0,0,1)-origin).length)
    return box(at(x,d,z),dims,mat,fillet,atan2(axis.y,axis.x))

class Ornaments:
    """Batch small swept profiles and stonework with shared indexed vertices."""
    def __init__(self):
        self.vs,self.fs,self.slots,self.ids=[],[],{},[]
        self.crown_faces=[]

    def add(self,vs,fs,mat):
        k=len(self.vs)
        self.vs.extend(vs)
        self.fs.extend(tuple(k+i for i in f) for f in fs)
        self.ids.extend([self.slots.setdefault(mat,len(self.slots))]*len(fs))

    def flush(self,name,smooth=False):
        if self.vs:
            ob=mesh(name,self.vs,self.fs,list(self.slots),smooth,self.ids)
            TreeSpan.save(ob,self.crown_faces)
            self.__init__()
            return ob

    def prism(self,base,top,mat):
        n=len(base)
        if (base[1]-base[0]).cross(base[-1]-base[0]).dot(top[0]-base[0])<0:
            base=base[::-1]
            top=top[::-1]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.add(base+top,faces,mat)

    def block(self,at,x,d,z,w,l,h,mat,cap=None):
        def face(a,b,v):
            return [at(x+i*a/2,d+j*b/2,v) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.prism(face(w,l,z-h/2),face(*(cap or (w,l)),z+h/2),mat)

    def rod(self,a,b,r,mat,tip=None,n=8):
        t=(b-a).normalized()
        u=t.orthogonal().normalized()
        v=t.cross(u)
        vec=[u*cos(k*2*pi/n)+v*sin(k*2*pi/n) for k in range(n)]
        self.prism([a+r*w for w in vec],[b+(r if tip is None else tip)*w for w in vec],mat)

    def turned(self,at,x,d,profile,mat,n=12):
        vs,fs=[],[]
        for z,r in profile:
            k=len(vs)
            for i in range(n):
                a=2*pi*i/n
                vs.append(at(x+r*cos(a),d+r*sin(a),z))
                if k:
                    j=(i+1)%n
                    fs.append((k+i-n,k+j-n,k+j,k+i))
        fs.extend((tuple(reversed(range(n))),tuple(range(k,k+n))))
        self.add(vs,fs,mat)

    def orb(self,p,r,mat,height=1):
        small=r<.048
        steps=4 if small else 6
        angles=[i*pi/(2*steps+1) for i in range(-steps,steps+1,2)]
        self.turned(lambda x,d,z:p+xyz(x,d,z),0,0,
                    [(r*height*sin(a),r*cos(a)) for a in angles],mat,7 if small else 10)

orn=Ornaments()
block,tube,turned,orb=orn.block,orn.rod,orn.turned,orn.orb

def arch_points(r,h,n=24,pointed=False):
    # Two circular arcs meeting on the centreline for Gothic portals.
    c=(h*h-r*r)/(2*r) if pointed else 0
    a=acos(c/(r+c))
    for i in range(n+1):
        t=2*i/n-1
        theta=a*(1-abs(t))
        yield ((r+c)*cos(theta)-c)*(1 if t>0 else -1),h*sin(theta)/sin(a)

def vault(at,x,d,z,r,h,depth,top,mat,pointed=False):
    # A continuous solid spandrel, including the entire intrados.
    vs,fs=[],[]
    for dx,dz in arch_points(r,h,24,pointed):
        k=len(vs)
        for side,y in ((-1,z+dz),(1,z+dz),(1,top),(-1,top)):
            vs.append(at(x+dx,d+side*depth/2,y))
        if k:
            for i in range(4):
                j=k+i
                m=k+(i+1)%4
                fs.append((j-4,m-4,m,j))
    fs.extend(((3,2,1,0),(k,k+1,k+2,k+3)))
    bevel(mesh('Stone vault',vs,fs,mat),.015)

def moulding(at,x,d,z,r,h,w,depth,mats,pointed=False,n=24):
    def shape(a,b):
        return [at(x+dx,d,z+dz) for dx,dz in arch_points(a,b,n,pointed)]
    inner,outer=shape(r,h),shape(r+w,h+w)
    inward=at(0,depth,0)-at(0,0,0)
    for i in range(n):
        pts=[inner[i],inner[i+1],outer[i+1],outer[i]]
        orn.prism(pts,[p+inward for p in pts],pick(mats))

def lantern(at,x,d,z,h=1.77,power=6):
    column=[(0,.104),(.08,.104),(.11,.075),(.22,.061),(.25,.039),(.72,.027),
            (.745,.063),(.77,.088)]
    turned(at,x,d,[(z+h*y,h*r*.63) for y,r in column],iron,10)
    turned(at,x,d,[(z+.76*h,.051*h),(z+.914*h,.073*h)],'Gas mantle',6)
    for i in range(6):
        a=i*pi/3
        def corner(r,f):
            return at(x+h*r*cos(a),d+h*r*sin(a),z+h*f)
        tube(corner(.053,.76),corner(.075,.914),.006*h,iron,n=4)
    turned(at,x,d,[(z+h*y,h*r) for y,r in ((.911,.089),(.93,.087),(.973,.026),(1,.009))],iron,8)
    orb(at(x,d,z+h),h*.013,gold)
    if power:
        lamp('Lantern',at(x,d-.079*h,z+h*.727),power,.099*h,'ff9d3b')

# U follows the paving from the near embankment. V runs across the span,
# positive toward the church, with the nearest parapet facing -V.
angle=1.078
tx,td=6.38,-17.6+quay_offset
bridge=frame(tx,td,0,angle)
gate_at=frame(tx,td,deck,angle-pi/2)

def gate(x,d,z):
    return gate_at(.892*x,d,.836*z)


# Each vault has the same rise, depth and span. Anchor the abutment to
# the gate, then build the river walk out from the furthest pier.
piers=tuple(-2.55-(6-i)*6.747 for i in range(7))
half=1.31
spring=level+.631
rise=deck-spring-.659
pier=.68

group('09  •  Charles Bridge')
for i,u in enumerate(piers):
    solid(bridge,u,0,(level+deck)/2-.21,2*pier,2*half,deck-level+.42,'Mortared stone',.025)
    if i:
        a=piers[i-1]
        vault(bridge,(a+u)/2,0,spring,(u-a)/2-pier,rise,2*half,deck-.045,'Mortared stone')
        solid(bridge,(a+u)/2,0,deck-.032,u-a,2*half+.08,.12,rim,.014)
        for s in (-1,1):
            solid(bridge,(a+u)/2,s*(half-.078),deck+.22,u-a,.19,.415,'Mortared stone')
solid(bridge,(piers[-1]+.2)/2,0,deck-.032,.2-piers[-1],2*half+.08,.12,rim,.014)
for s in (-1,1):
    solid(bridge,(piers[-1]-1.29)/2,s*(half-.078),deck+.22,-1.29-piers[-1],.19,.415,'Mortared stone')

def prow(u,side,z,w,length):
    return [bridge(u+s*w,v*side,level+.786*(z-level)) for s,v in
            ((-1,1.21),(1,1.21),(1,1.74),(.16,length),(-.16,length),(-1,1.74))]

# Each cutwater is an independent solid in the depth mesh.
for u in piers:
    for side in (-1,1):
        for z,h,w,length,mat in [(level-.22,.49,.856,3.04,'River stain'),
                                 (level+.27,.147,.89,3.04,rim),
                                 (level+.417,1.74,.764,2.91,'Vltava ashlar'),
                                 (level+2.157,.124,.815,2.98,rim)]:
            orn.prism(prow(u,side,z,w,length),prow(u,side,z+h,w,length),mat)
        foot=prow(u,side,level+2.281,.827,3.027)
        if side<0:foot.reverse()
        tip=bridge(u,side*1.38,level+2.429)
        orn.add(foot+[tip],[(j,(j+1)%6,6) for j in range(6)],'Mortared stone')
        orn.flush('Cutwater')

group('10  •  Bridge stonework')
def course(at,x0,x1,d,z,h,scale=.51):
    if x1-x0<.046:return
    n=max(1,round((x1-x0)/scale))
    ends=[x0]+[x0+(x1-x0)*(j+roll(-.18,.18))/n for j in range(1,n)]+[x1]
    for a,b in zip(ends,ends[1:]):
        block(at,(a+b)/2,d,z,b-a-.01,roll(.034,.055),h-.009,pick(bridge_blocks))

for i,u in enumerate(piers):
    for j in range(16):
        course(bridge,u-pier,u+pier,-half,level+.099+j*.199,.199)
    for side in (-1,1):
        # Joints follow the angled nose of each pier.
        for j in range(8):
            pts=prow(u,side,level+.435+j*.214,.775,2.926)
            for k in (1,2,3,4,5):
                a,b=pts[k],pts[(k+1)%6]
                n=3 if k in (2,4) else 1
                for m in range(n):
                    p=a.lerp(b,(m+.012)/n)
                    q=a.lerp(b,(m+.988)/n)
                    orn.add([p,q,q+up*.159,p+up*.159],[(0,1,2,3)],pick(bridge_blocks))
        toe=prow(u,side,level+2.281,.827,3.027)
        tip=bridge(u,side*1.38,level+2.429)
        for a,b in zip(toe[1:],toe[2:]):
            tube(a,tip,.014,'Carved stone',n=5)
            for t in (.328,.647):
                tube(a.lerp(tip,t),b.lerp(tip,t),.011,'Old Town stone',n=4)
    if not i:continue
    a=piers[i-1]
    cx,r=(a+u)/2,(u-a)/2-pier
    # Ring stones deepen at the crown. Lay horizontal courses up to the curve.
    moulding(bridge,cx,-half-.079,spring,r-.029,rise-.019,.335,.13,
             [rim,'Vltava ashlar','Ashlar 1','Ashlar 4'],n=31)
    moulding(bridge,cx,-half-.042,spring,r+.29,rise+.3,.087,.068,['Mortared stone'])
    for j in range(13):
        z=spring+.099+j*.197
        gap=(r+.364)*sqrt(max(0,1-((z-spring-.075)/(rise+.384))**2))
        course(bridge,a+pier,cx-gap,-half,z,.198)
        course(bridge,cx+gap,u-pier,-half,z,.198)
    block(bridge,cx,-half-.091,spring+rise+.167,.245,.198,.481,rim,(.375,.198))
    # Broad blocks wrap from the inner face to the crown of each vault.
    arc=list(arch_points(r-.013,rise-.015,29))
    for j,(p,q) in enumerate(zip(arc,arc[1:])):
        for k in range(6):
            va=2*half*(k/6-.5)+.009
            vb=2*half*((k+1)/6-.5)-.009
            def joint(f,v):
                return bridge(cx+p[0]+(q[0]-p[0])*f,v,spring+p[1]+f*(q[1]-p[1]))
            orn.add([joint(.021,va),joint(.979,va),joint(.979,vb),joint(.021,vb)],
                    [(0,1,2,3)],pick(bridge_blocks))
    lamp('Spandrel wash',bridge(cx-.36,-3.72,level+1.41),49,1.83,
         'ffcf94',bridge(cx+.79,-half,1.97))
    lamp('Light under arch',bridge(cx-.43,-.31,level+.47),17,.49,
         'ff9e3f',bridge(cx,.52,spring+rise-.48))
    # Low lamps sheltered on the inner side of the arch.
    block(bridge,u-pier-.217,-1.01,level+.08,.47,.69,.447,'River stain')
    block(bridge,u-pier-.217,-1.01,level+.316,.48,.72,.094,rim)
    lantern(bridge,u-pier-.226,-1.19,level+.347,.891,15)

for s in (-1,1):
    a,b=piers[0],-1.29
    v=s*(half-.078)
    for j in range(3):
        course(bridge,a,b,v-.093,deck+.097+j*.128,.127,.57)
    for j in range(62):
        length=(b-a)/62
        block(bridge,a+length*(j+.5),v,deck+.458,length-.012,.246,.09,rim)
    for a,b in zip(piers,piers[1:]):
        x=a+(b-a)*(.57 if s<0 else .31)
        lantern(bridge,x,s*1.058,deck+.018,1.744,25 if s==-1 else 15)
# Bond the paving in the opposite direction to the face of the arch.
length=(-piers[0]-1.28)/88
for j in range(7):
    width=.32
    v=(j-3)*width
    for i in range(88):
        x=piers[0]+(i+.5+.5*(j%2))*length
        block(bridge,x,v,deck+.027,length-.011,width-.009,.027,
              (rim,rim,'Vltava ashlar','Ashlar 5')[(i*71+j*11+i*j*7)%4])
orn.flush('Bridge • parapets and voussoirs')

# Groups of Baroque sculptures, each with a different gesture and fall of cloth.
def figure(p,h,pose,turn):
    axis=xyz(cos(turn),sin(turn),0)*h
    depth=xyz(-sin(turn),cos(turn),0)*h
    lean=.048*sin(1.76*pose+.84)
    def pt(x,d,z):
        return p+axis*(x+z*lean)+depth*d+up*(z*h)
    def limb(a,b,r,t):
        tube(pt(*a),pt(*b),r*h,soot,t*h,n=10)
    def fold(i,j):
        z,r=[(0,.148),(.037,.154),(.18,.136),(.34,.114),(.54,.123),(.613,.097),
             (.63,.102),(.692,.114),(.776,.137),(.816,.126),(.849,.065)][j]
        a=pi*i/10
        wave=a+.39*sin(3*z+pose)
        f=1+(.116-.067*z)*sin(7*wave)+.054*cos(11*a+9*z)
        sweep=.162*(1-z)**3
        return pt(r*f*cos(a)+.026*sin(6*z+pose),r*.71*f*sin(a)+sweep*.54,z)
    grid_mesh('Mantle',20,10,fold,soot)
    limb((0,0,.79),(0,-.018,.926),.059,.039)
    orb(pt(0,-.019,.911),h*.061,soot,1.27)
    orb(pt(0,.004,.947),h*.064,soot,.86)
    orb(pt(0,-.072,.913),h*.014,soot,1.44)
    if pose%3==0:
        limb((0,-.061,.882),(.008,-.079,.819),.041,.014)
    elbows=[(-.17,-.09,.66),(.17,-.092,.654)]
    hands=[((.042,-.149,.72),(.202,-.155,.81)),
           ((-.138,-.124,.765),(-.03,-.151,.604)),
           ((-.217,-.078,.874),(.09,-.131,.612)),
           ((-.04,-.138,.751),(.043,-.14,.755)),
           ((-.188,-.099,.52),(.238,-.102,.791))][pose%5]
    for k,(elbow,hand) in enumerate(zip(elbows,hands)):
        limb((.21*(k-.5),0,.786),elbow,.071,.052)
        limb(elbow,hand,.066,.034)
        orb(pt(*hand),h*.031,soot,1.25)
    # Diagonal drapery and an attribute for each saint.
    for q in range(3):
        prev=pt(-.118,-.018,.76-q*.081)
        for i in range(1,9):
            t=i/8
            point=pt(-.118+.23*t,-.038-.065*sin(pi*t),.756-q*.081-.252*sin(t*1.57))
            tube(prev,point,.012*h,soot,n=6)
            prev=point
    if pose%5 in (0,2):
        s=1 if pose%5==0 else -1
        tube(pt(s*.186,-.152,.14),pt(s*.221,-.152,1.184),.012*h,iron,n=7)
        tube(pt(s*.125,-.152,1.067),pt(s*.314,-.152,1.067),.013*h,gold,n=7)
        orb(pt(s*.221,-.152,1.184),.014*h,gold)
    elif pose%5==1:
        block(pt,-.051,-.149,.696,.161,.045,.174,iron)
        block(pt,-.055,-.175,.69,.026,.009,.085,gold)
        block(pt,0,-.014,.982,.123,.108,.059,soot,(.146,.129))
        block(pt,0,-.014,1.015,.146,.129,.023,soot,(.038,.037))
    if pose%5 in (1,3):
        prev=pt(.099,.04,.943)
        for j in range(5):
            a=pi*j/4
            star=pt(.099*cos(a),.04,.943+.108*sin(a))
            if j:tube(prev,star,.0035*h,iron,n=4)
            orb(star,.012*h,gold)
            prev=star

for i,u in enumerate(piers[1:-1]):
    for side in (-1,1):
        if side==1 and i%2==1: continue
        v=side*1.24
        s=.925
        for z,w,l,h,m in [(.12,.91,.68,.24,'Vltava ashlar'),(.29,.8,.61,.115,rim),
                          (.744,.662,.492,.795,'Carved stone'),(1.15,.768,.58,.083,rim),
                          (1.246,.92,.636,.13,'Old Town stone'),(1.355,.69,.52,.099,'Carved stone')]:
            block(bridge,u,v,deck+z*s,w*s,l*s,h*s,m)
        block(bridge,u,v-.25*s,deck+.77*s,.44*s,.038,.56*s,'Old Town stone')
        block(bridge,u,v-.27*s,deck+.77*s,.328*s,.015,.428*s,iron)
        orb(bridge(u,v-.3*s,deck+.81*s),.073*s,gold,1.23)
        pose=(3,1,2,4,0)[i] if side<0 else i+1
        figure(bridge(u,v,deck+1.399*s),1.98*s,pose,-.58+.31*i)
        if side<0:
            lamp('Gilt rim',bridge(u-1.037,v+.157,deck+1.729*s),17,.409,'ffa545',
                 bridge(u,v,deck+2.636*s))
orn.flush('Bridge • statuary and tablets')

def arch_window(at,x,d,z,w,h,frame_mat,glass=dark,pointed=True,bar=True):
    r=w/2
    rise=w*(.58 if pointed else .42)
    sill=z+h-rise
    pts=[at(x-r,d,z)]+[at(x+dx,d,sill+dz) for dx,dz in arch_points(r,rise,12,pointed)]
    pts.append(at(x+r,d,z))
    orn.prism(pts,[p+at(0,.036,0)-at(0,0,0) for p in pts],glass)
    moulding(at,x,d-.044,sill,r,rise,.094*w,.079,[frame_mat],pointed,12)
    for k in (-1,1):
        block(at,x+k*w*.547,d-.016,(sill+z)/2,.094*w,.091,sill-z,frame_mat)
    block(at,x,d-.036,z-.033,w*1.31,.156,.081,frame_mat)
    if bar:
        block(at,x,d-.019,z+h*.476,.056*w,.03,.963*h,frame_mat)
        block(at,x,d-.02,z+h*.48,w,.033,.048*w,iron)

group('09  •  Staroměstská mostecká věž')
tower='Old Town stone'
edge='Carved stone'
solid(gate,0,0,-2.318,4.55,3.51,4.64,'Vltava ashlar',.05)
solid(gate,0,-1.983,-2.327,2.72,1.24,4.61,'Mortared stone',.035)
for s in (-1,1):
    solid(gate,s*1.51,0,1.702,.98,2.86,3.404,tower,.018)
vault(gate,0,0,1.39,1.02,1.397,2.86,3.405,tower,True)
solid(gate,0,0,5.24,4.0,2.86,3.71,tower,.022)
solid(gate,0,0,7.136,4.24,3.09,.256,edge,.03)
solid(gate,0,0,7.48,4.05,2.95,.54,tower,.022)

group('10  •  Old Town bridge tower')
# Arcades, archivolts and a ribbed vaulted entrance through the tower.
for r,h,offset,w,m in [(1.015,1.397,.08,.09,edge),(1.104,1.49,.061,.065,iron),
                        (1.166,1.556,.097,.114,edge),(1.27,1.67,.048,.068,'Vltava ashlar')]:
    moulding(gate,0,-1.43-offset,1.39,r,h,w,offset+.018,[m],True,28)
    for s in (-1,1):
        block(gate,s*(r+w/2),-1.43-offset/2,.701,w,offset+.02,1.407,m)
for d in (-.91,0,.91):
    moulding(gate,0,d,1.39,.984,1.345,.067,.094,[edge],True)
    for s in (-1,1):
        block(gate,s*.985,d,.71,.086,.094,1.43,edge)
lamp('Vault light',gate(0,-.44,2.13),29,.42,'ffb059')
for s in (-1,1):
    lantern(gate,s*.782,-.6,.021,1.45,15 if s<0 else 0)
    lamp('Gate uplight',gate(s*1.47,-2.95,.62),31,.71,'ffbf74',gate(s*1.32,-1.42,2.52))
    for x in (-1.91,1.91):
        block(gate,x,s*1.37,3.53,.235,.226,7.061,edge)
        for j in range(16):
            block(gate,x,s*1.389,j*.439+.205,.292,.24,.214,tower)
for z,w,d,h,mat in [(3.11,4.163,3.006,.102,edge),(4.394,4.221,3.091,.161,edge),
                    (4.514,4.121,2.997,.058,rim),(6.931,4.203,3.025,.096,edge),
                    (7.304,4.339,3.173,.096,rim),(7.751,4.331,3.162,.14,edge)]:
    block(gate,0,0,z,w,d,h,mat)

# Tracery on both long faces, narrow lancets in the return elevations.
for s in (-1,1):
    front=lambda x,d,z:gate(x*s,d*s,z)
    side=lambda x,d,z:gate(-d*s,x*s,z)
    for j in range(3):
        x=(j-1)*.972
        arch_window(front,x,-1.46,4.714,.497,1.47,edge,
                    'Candlelight' if j!=1 else 'Tower glass')
        for k in (-1,1):
            turned(front,x+k*.392,-1.465,[(4.514,.097),(4.76,.068),(6.347,.063),
                                           (6.403,.112),(6.81,.012)],edge,8)
            tube(front(x+k*.391,-1.491,5.894),front(x,-1.513,6.584),.043,edge)
        block(front,x,-1.486,6.055,.45,.099,.036,iron)
        orb(front(x,-1.53,6.486),.072,gold)
    for k in (-1,1):
        arch_window(side,k*.538,-2.026,4.73,.376,1.5,edge,'Tower glass')
        arch_window(side,k*.54,-2.022,1.07,.211,.81,edge)
    arch_window(front,0,-1.478,3.286,.62,.894,edge,dark)
    figure(front(0,-1.559,3.284),.794,3,.21)
    # Carved shields and gilded bosses flank the niche.
    for k in (-1,1):
        x=k*1.175
        shield=[front(x+dx,-1.499,z) for dx,z in ((-.284,3.97),(-.222,3.522),
                (0,3.341),(.222,3.522),(.284,3.97))]
        orn.prism(shield,[p+front(0,.09,0)-front(0,0,0) for p in shield],edge)
        block(front,x,-1.556,3.749,.199,.04,.273,gold)
        orb(front(x,-1.568,3.721),.102,'Oxide')
    for j in range(12):
        x=(j-5.5)*.324
        block(front,x,-1.527,7.514,.222,.075,.249,dark)
        if j%3==1:
            orb(front(x,-1.589,7.51),.063,gold)
        block(front,x,-1.514,6.915,.156,.18,.23,edge,(.228,.221))
    for j in range(8):
        block(side,(j-3.5)*.32,-2.054,7.513,.227,.073,.242,dark)

orn.flush('Gate • arcade, shields and tracery')

# Flared dark roof, high ridge and four octagonal corner turrets.
group('09  •  Tower canopy')
block(gate,0,0,7.978,4.315,3.165,.472,slate,(3.411,2.62))
block(gate,0,0,9.766,3.412,2.623,3.124,slate,(1.037,.086))
orn.flush('Tower • roof')
group('10  •  Tower lanterns')
block(gate,0,0,11.334,1.166,.135,.101,iron)
for side in (-1,1):
    for j in range(-5,6):
        tube(gate(1.705*j/5,side*1.317,8.2),gate(.516*j/5,side*.047,11.338),.013,iron)
    for sign in (-1,1):
        x,d=1.98*side,1.415*sign
        turned(gate,x,d,[(6.373,.061),(6.791,.236),(7.06,.255),(7.21,.294),
                        (7.777,.254),(7.831,.329)],tower,8)
        turned(gate,x,d,[(7.78,.365),(8.014,.251),(9.312,.025)],slate,8)
        tube(gate(x,d,9.21),gate(x,d,9.551),.023,gold)
        orb(gate(x,d,9.38),.063,gold)
    x=.515*side
    tube(gate(x,0,11.27),gate(x,0,12.162),.044,gold,.011)
    orb(gate(x,0,11.733),.112,gold)
    orb(gate(x,0,12.041),.046,gold)
    lamp('Sandstone wash',gate(side*1.59,-2.104,4.62),33,.48,
         'ffbd72',gate(side*1.02,-1.42,5.48))
lamp('Gallery light',gate(3.118,-1.119,4.009),22,.759,'ffd197',gate(2.009,-.47,2.891))
lamp('Slates',gate(-.19,-2.144,7.91),25,.641,'ffdeb0',gate(.12,-.98,9.28))
orn.flush('Gate • pinnacles')

# The two river terraces meet beneath the tower. Behind them Malá Strana fills
# the bowl between Petřín, the Castle and Letná.
group('12  •  Prague terraces')
surface('Castle hill','8a8e57',.81,texture=('3e4b35',(.93,.84,2),.025))
surface('Golden lane','c9aa87',.79,texture=('776657',(8,6,4),.014))
city_paving(material('Golden lane'),.493,.281,angle-yaw)
bd.air(evening='b3a3bd')
praha=bd.City('Malá Strana',1757,start=-44.,near=8.,far=82.,top=.44,level=.441,turn=.27,shrink=.42,
              cell=(9.6,7.6),storey=.8,pitch=.58,street=.5,haze=(.02,.3),sky=.06)
praha.hill(-2.,49.,23.,3.9,13.)     # Hradčany
praha.hill(-29.,60.,16.,5.6,16.)    # Petřín
praha.hill(34.,44.,22.,2.2,15.)     # Letná
hill=praha.ground

def city_ground(i,j):
    x=.75*i-57
    start=bank_d(x)
    d=start+(16-start)*j/24
    return xyz(x,d,hill(x,d)-.03)
grid_mesh('Castle hill',142,24,city_ground,'Castle hill')

def rail(chain,z,h=.55):
    """Cast-iron posts and two handrails along (x, d) points. For long embankments."""
    for (x,d),(u,v) in zip(chain,chain[1:]):
        length=hypot(u-x,v-d)
        at=frame(x,d,z,atan2(v-d,u-x))
        n=max(1,round(length/(2.31*h)))
        for i in range(n):
            s=i*length/n
            block(at,s,0,.084*h,.148*h,.148*h,.168*h,iron)
            turned(at,s,0,[(.12*h,.062*h),(.95*h,.041*h),(1.02*h,.085*h),(1.1*h,.03*h)],iron,5)
        for t,r in ((.94,.035),(.434,.022)):
            tube(at(0,0,h*t),at(length,0,h*t),r*h,iron,n=4)

for x0,x1,landing_x in [(-57,3.28,-9.21),(3.28,49,13.168)]:
    d0,d1=bank_d(x0),bank_d(x1)
    city_quay(x0,d0,x1,d1,.545,2.44,.52,'sandstone',solid_wall=True)
    quay_angle=atan2(d1-d0,x1-x0)
    gap=.543*cos(quay_angle)
    start,stop=landing_x-gap,landing_x+gap
    rail([(x0,d0),(start,bank_d(start))],.55,.437)
    rail([(stop,bank_d(stop)),(x1,d1)],.55,.437)
    # Short flights of stairs down to the stone river landings.
    step=frame(landing_x,bank_d(landing_x),.545,quay_angle)
    for j in range(8):
        h=1.638-.129*j
        block(step,0,-.329-.203*j,h/2-1.635,1.12,.203,h,'Vltava ashlar')
        block(step,0,-.329-.203*j,h-1.628,1.144,.21,.046,rim)
        if j in (0,3,7):
            tube(step(.515,-.329-.203*j,h-1.637),step(.515,-.329-.203*j,h-1.177),.018,iron)
    tube(step(.515,-.329,.464),step(.515,-1.75,-.442),.022,iron)
    block(step,0,-2.36,-1.427,2.192,1.026,.78,'River stain')
    block(step,0,-2.36,-1.063,2.237,1.071,.117,rim)
    lantern(step,.819,-2.073,-1.004,1.109,7)
    for u in (-.862,.862):
        turned(step,u,-2.734,[(-1.015,.085),(-.957,.082),(-.932,.053),
                              (-.828,.051),(-.813,.084),(-.788,.078)],iron,8)
    n=round((x1-x0)/2.27)
    for i in range(n):
        x=x0+(i+.34)*(x1-x0)/n
        d=bank_d(x)+.276
        if abs(x-tx)>2.26 and abs(x-landing_x)>.63:
            lantern(xyz,x,d,.44,1.523,14 if i%3==1 and -24<x<23 else 0)

# Continue the landing through the arch. The flights descend to the
# terrace, with a solid cheek wall below each tread, even in side views.
solid(gate,0,2.14,-1.29,4.45,2.89,2.59,'Vltava ashlar')
drop=(deck-hill(tx,td))/.836
for i in range(18):
    tread=3.705+.25*i
    z=-drop*(i+1)/18
    block(gate,0,tread,(z-drop-.106)/2,3.68,.251,drop+.106+z,'Vltava ashlar')
    block(gate,0,tread,z+.009,3.74,.256,.052,rim)
for side in (-1,1):
    block(gate,side*2.04,2.36,.156,.18,2.22,.47,'Vltava ashlar')
    lantern(gate,side*1.91,3.34,.383,1.36,0)
    for i in (0,5,11,17):
        x,d,z=side*1.722,3.705+.25*i,-drop*(i+1)/18
        tube(gate(x,d,z),gate(x,d,z+.638),.029,iron)
    tube(gate(x,3.705,.638-drop/18),gate(x,d,z+.638),.036,iron)
orn.flush('Vltava • gaslights and landing')

# The round drum of St Nicholas and its neighbouring belfry.
group('10  •  Chrám svatého Mikuláše')
def section(at,x,d,z,rotation=0,scale=1):
    a,b=cos(rotation),sin(rotation)
    return lambda u,v,h:at(x+scale*(u*a-v*b),d+scale*(u*b+v*a),z+scale*h)

def dome(at,radius,spring,height,metal,ribs=12):
    rings=[]
    for k in range(13):
        t=k*pi/25
        rings.append((spring+height*sin(t),radius*cos(t)))
    skin=Ornaments()
    skin.turned(at,0,0,rings,metal,3*ribs)
    skin.flush('St Nicholas • copper shell',True)
    for j in range(ribs):
        a=j*pi*2/ribs
        prev=None
        for z,r in rings:
            p=at(r*1.006*cos(a),r*1.006*sin(a),z+.006*radius)
            if prev is not None:
                tube(prev,p,.018*radius,'Aged copper',n=6)
            prev=p

def crown(at,z,r):
    turned(at,0,0,[(z+r*a,r*b) for a,b in ((0,1.14),(.17,1.14),(.23,.96),(.38,.98),
           (.66,1.18),(1.04,1.08),(1.41,.69),(1.68,.376),(2.11,.18),(2.56,.06))],'Bell metal',16)
    orb(at(0,0,z+2.48*r),r*.23,gold)
    tube(at(0,0,z+2.32*r),at(0,0,z+3.38*r),r*.057,gold)
    tube(at(-.29*r,0,z+3.06*r),at(.29*r,0,z+3.06*r),r*.061,gold)

def cupola(at):
    turned(at,0,0,[(2.18,1.16),(3.08,1.19),(3.18,1.28),(3.28,1.28),
            (3.38,1.144),(4.88,1.144),(5.04,1.257),(5.15,1.258)],limestone,32)
    for z,r in ((3.14,1.31),(3.36,1.194),(4.74,1.206),(4.96,1.293),(5.18,1.31)):
        turned(at,0,0,[(z-.032,r),(z+.037,r)],rim,32)
    for j in range(12):
        a=2*pi*j/12
        bay=section(at,0,0,0,a)
        arch_window(bay,0,-1.151,3.55,.284,1.044,limestone,
                    'Candlelight' if j in (1,4,9) else dark,False)
        turned(bay,.296,-1.116,[(3.36,.092),(3.457,.092),(3.562,.062),
               (4.693,.068),(4.801,.113)],limestone,10)
        orb(bay(.312,-1.154,5.146),.065,gold)
        block(bay,.306,-1.137,4.813,.17,.198,.102,rim)
        tube(bay(0,-1.134,5.628),bay(0,-1.227,5.648),.091,'Aged copper',n=12)
        tube(bay(0,-1.222,5.648),bay(0,-1.243,5.653),.054,dark,n=12)
    dome(at,1.274,5.159,1.207,'Bell metal')
    turned(at,0,0,[(6.269,.399),(6.418,.426),(6.491,.348),(6.997,.331)],
           'Aged copper',16)
    for j in range(8):
        bay=section(at,0,0,0,j*pi/4)
        arch_window(bay,0,-.346,6.507,.142,.385,'Bell metal',dark,False,False)
    crown(at,6.979,.287)

church=frame(-5.236,7.52,.638,-.12)
solid(church,1.12,0,-.116,6.419,2.31,.236,limestone)
solid(church,1.12,0,1.55,6.42,2.32,3.1,limestone,.019)
block(church,1.52,0,3.751,5.953,2.55,1.354,'Tiled roof',(4.84,.064))
for j in range(9):
    x=j*.665-1.548
    arch_window(church,x,-1.176,1.331,.305,1.239,rim,'Tower glass',False)
    block(church,x-.332,-1.19,1.547,.097,.226,3.091,limestone)
block(church,1.1,-1.15,3.074,6.5,.232,.136,rim)
cupola(church)
bell=section(church,-1.933,-.368,0)
solid(bell,0,0,-.116,1.232,1.184,.236,limestone)
solid(bell,0,0,2.589,1.232,1.184,5.173,limestone)
for j,z in enumerate((2.69,3.058,4.32,5.144)):
    block(bell,0,0,z,1.38,1.331,.115,rim)
for j in range(4):
    side=section(bell,0,0,0,j*pi/2)
    arch_window(side,0,-.628,3.219,.441,.884,limestone,dark,False,False)
    for s in (-1,1):
        block(side,s*.52,-.604,3.89,.126,.11,2.481,limestone)
    tube(side(0,-.617,4.74),side(0,-.678,4.74),.302,limestone,n=20)
    tube(side(0,-.684,4.74),side(0,-.702,4.74),.253,iron,n=20)
    tube(side(0,-.711,4.74),side(.138,-.711,4.832),.02,gold)
    tube(side(0,-.711,4.74),side(-.083,-.711,4.877),.013,gold)
    for j in range(12):
        a=j*pi/6
        def mark(r):
            return side(r*sin(a),-.706,4.74+r*cos(a))
        tube(mark(.181),mark(.224),.009,gold,n=4)
    for s in (-1,1):
        tube(side(.611*s,-.629,5.116),side(0,-.663,5.331),.052,limestone)
block(bell,0,0,5.541,1.486,1.422,.703,'Aged copper',(.81,.76))
turned(bell,0,0,[(5.797,.555),(5.95,.544),(6.04,.399),(6.559,.409)],'Bell metal',12)
for j in range(8):
    side=section(bell,0,0,0,j*pi/4)
    arch_window(side,0,-.413,6.036,.221,.38,'Aged copper',dark,False,False)
crown(bell,6.517,.422)
lamp('Dome wash',church(-.68,-2.16,3.17),26,.763,'ffd18c',church(0,-.964,4.57))
lamp('Copper crown',church(.614,-1.935,5.201),18,.576,'c6edff',church(0,-.964,5.664))
lamp('Clock wash',bell(-.56,-1.461,3.01),18,.52,'ffc479',bell(0,-.62,4.19))
orn.flush('St Nicholas • belfry and dome')

# Soft, time-dependent aerial colour unites the distant palace ridge. Keep
# its roof edges, arcades, windows and pinnacles fully modelled in the round.
def distant(name,tone,fade=.23):
    mat=surface(name,tone,.67)
    nt=mat.node_tree
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=fade
    veil=nt.nodes.new('ShaderNodeEmission')
    palette={'dawn':('ffbb91',.69),'day':('c7d7ee',1.04),'evening':('ffbb95',.78),
             'dusk':('bd8ca1',.22),'night':('5266be',.077)}
    for f,m in moments:
        tint,gain=palette[m]
        key(veil.inputs[0],'default_value',color(tint,gain),f)
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    nt.links.new(veil.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
    return name

group('11  •  Hradčany')
pale=distant('Palace render','efd2ad')
wheat=distant('Bohemian limestone','c2a481',.154)
mullion=distant('Sandstone tracery','d2b287',.136)
leaden=distant('Prague lead','31394b',.089)
lancet=distant('Cathedral glass','272e3e',.083)
ochre=distant('Castle ochre','e0b083')
scarlet=distant('Hradčany tiles','ae4a33',.149)
blue=distant('Court slate','44536a',.116)

def crest(p):
    """Move the castle, drawn 21 m behind the quay, up to the ridge at 45 m."""
    return xyz(-.3,45.4,3.05)+(p-xyz(-.3,21,2.4))*1.05

def palace(x,d,z,w,b,h,roof,rot=0,wall=pale):
    at=frame(x,d,z+.087,rot)
    block(at,0,0,h/2,w,b,h,wall)
    block(at,0,0,h+.011,w+.098,b+.098,.082,limestone)
    block(at,0,0,h+.207,w+.063,b+.066,.391,roof,(max(.38,w-b*.73),.045))
    for side in (-1,1):
        block(at,side*(w*.5-.083),-b/2,h/2,.113,.091,h,limestone)
    n=max(3,round(w/.309))
    for j in range(n):
        u=(j-(n-1)/2)*(w-.23)/n
        for k in (0,1,2):
            top=h*(k+.62)/3
            m=pick([lancet,lancet,lancet,blue,'Candlelight'])
            block(at,u,-b/2-.009,top,.123,.041,h*.146,m)
            block(at,u,-b/2-.043,top-h*.082,.169,.053,.032,limestone)
        if j%4==2:
            block(at,u,b*.019,h+.384,.131,.162,.354,wheat)
            block(at,u,b*.019,h+.568,.162,.192,.061,pale)
    block(at,0,-b/2,h*.326,w,.087,.046,limestone)
    if w<1.5:
        # Projecting pediment above the pavilion in the long palace front.
        points=[at(-w*.532,-b*.556,h),at(w*.532,-b*.556,h),at(0,-b*.556,h+w*.248)]
        orn.prism(points,[p+at(0,.418,0)-at(0,0,0) for p in points],pale)
        for end in (0,1):
            tube(points[end],points[-1],.039,limestone,n=6)
        tube(at(0,-b*.549,h+w*.097),at(0,-b*.58,h+w*.097),.071,ochre,n=10)
    else:
        for j in range(1,n):
            if j%5==0:
                block(at,j*w/n-w/2,-b*.511,h*.5,.061,.078,h,limestone)

# The long Castle façade breaks around courtyards and the Old Royal Palace.
for x,d,z,w,l,h,m,a in [
        (-10.86,21.2,2.02,3.2,1.68,1.48,scarlet,.09),
        (-7.94,20.84,2.29,2.94,1.76,1.61,blue,.08),
        (-4.08,20.79,2.51,5.37,1.72,1.787,blue,-.032),
        (-.29,20.41,2.769,2.37,1.88,1.478,scarlet,-.104),
        (2.14,20.79,2.73,2.63,1.65,1.636,scarlet,.186),
        (4.74,21.57,2.58,2.78,1.97,1.83,scarlet,.18),
        (7.37,21.78,2.26,2.78,1.54,1.46,blue,-.11),
        (10.42,21.57,2.04,3.45,1.416,1.17,scarlet,-.071)]:
    palace(x,d,z,w,l,h,m,a,pick([pale,pale,ochre]))
for x in (-6.81,-1.44,3.381):
    palace(x,20.03,2.65,1.31,1.97,1.89,blue if x<0 else scarlet,-.09)
for i in range(6):
    x=-8.39+3.242*i
    lamp('Palace wash',crest(xyz(x,17.68,3.15)),35,1.4,'ffcc92',crest(xyz(x,19.94,3.86)))
# Paired white towers of St George's between the cathedral and the bridge tower.
for x in (3.86,4.46):
    at=frame(x,23.86,2.163,.21)
    block(at,0,0,1.26,.453,.477,2.54,pale)
    for z in (1.973,2.532):block(at,0,0,z,.502,.531,.063,mullion)
    for j in range(4):
        face=section(at,0,0,0,j*pi/2)
        for u in (-.08,.08):
            arch_window(face,u,-.249,2.161,.104,.274,pale,lancet,False,False)
            block(face,u,-.249,1.811,.061,.031,.154,lancet)
    block(at,0,0,2.943,.528,.538,.785,blue,(.03,.03))
    orb(at(0,0,3.369),.041,gold)
orn.vs=[crest(v) for v in orn.vs]
orn.flush('Castle • courts and galleries')

# St Vitus. The apse and side aisles are lower than the nave. A row of
# projecting flyers buttresses the high windows on the south side.
def cathedral(x,d,z):
    return minster(x*1.078,d,z*.962)

minster=frame(-.301,22.844,3.018,.199)
block(cathedral,0,0,1.21,6.14,1.395,2.41,wheat)
block(cathedral,0,0,2.838,6.335,1.572,.887,blue,(6.212,.041))
block(cathedral,0,0,3.287,6.383,.075,.066,leaden)
turned(cathedral,3.025,0,[(0,.694),(2.428,.694)],wheat,12)
turned(cathedral,3.025,0,[(2.368,.78),(3.288,.038)],blue,12)
for k in range(25):
    x=(k-12)*.258
    for s in (-1,1):
        tube(cathedral(x,s*.787,2.397),cathedral(x,s*.022,3.279),.016,leaden,n=5)
    if k%3==1:
        tube(cathedral(x,0,3.297),cathedral(x,0,3.391),.011,leaden,n=4)
        orb(cathedral(x,0,3.39),.021,gold)
for s in (-1,1):
    block(cathedral,0,s*.861,.614,6.104,.507,1.226,wheat)
    block(cathedral,0,s*.901,1.42,6.161,.533,.417,blue,(6.123,.045))
    for j in range(12):
        x=(j-5.5)*.51
        block(cathedral,x,s*1.236,.781,.113,.324,1.557,mullion,(.079,.157))
        tube(cathedral(x,s*1.276,1.522),cathedral(x,s*1.276,2.239),.077,leaden,.008)
        tube(cathedral(x,s*1.247,1.61),cathedral(x,s*.702,2.157),.051,leaden,n=6)
        tube(cathedral(x,s*1.247,1.391),cathedral(x,s*.702,1.933),.029,wheat,n=6)
        block(cathedral,x,s*.728,2.017,.084,.094,.86,mullion)
        tube(cathedral(x,s*.784,2.411),cathedral(x,s*.777,2.929),.053,leaden,.005)
        if j==11:continue
        side=section(cathedral,x,0,0,pi if s==1 else 0)
        arch_window(side,-s*.254,-.709,1.615,.289,.728,wheat,lancet)
        arch_window(side,-s*.254,-1.119,.42,.194,.627,wheat,lancet,True,False)

def steeple(at,w,z,rise,paint):
    block(at,0,0,z/2,w,w,z,paint)
    for v in (z*.648,z-.108,z):
        block(at,0,0,v,w+.071,w+.071,.077,mullion)
    for j in range(4):
        side=section(at,0,0,0,j*pi/2)
        arch_window(side,0,-w*.5-.016,.68*z,.449*w,.252*z,wheat,lancet)
        if w>.4:
            arch_window(side,0,-w*.5-.016,.34*z,.337*w,.27*z,wheat,lancet)
            for u in (-.419*w,.419*w):
                block(side,u,-w*.5-.04,.672*z,.069,.067,z*.672,mullion)
                tube(side(u,-w*.5-.04,z),side(u,-w*.5-.04,z+.612*rise),.064,leaden,.004)
                tube(side(u,-w*.5-.04,z*.858),side(0,-w*.5-.04,z*1.053),.028,mullion)
        block(side,w*.481,-w*.491,z*.5,.064,.064,z,mullion)
        tube(side(w*.487,-w*.484,z),side(w*.487,-w*.484,z+.37*rise),.064,leaden,.002)
    turned(at,0,0,[(z,.602*w),(z+.71*rise,.131*w),(z+rise,.008)],leaden,8)
    for k in range(8):
        a=k*pi/4
        tube(at(.593*w*cos(a),.593*w*sin(a),z),
             at(.096*w*cos(a),.096*w*sin(a),z+.776*rise),.013,mullion,n=4)
    orb(at(0,0,z+rise),.041,gold)
    tube(at(0,0,z+rise),at(0,0,z+rise+.173),.011,gold)

for s in (-1,1):
    steeple(section(cathedral,-3.072,s*.863,0),.593,3.049,1.821,wheat)
steeple(section(cathedral,1.192,0,2.92),.223,.582,1.014,leaden)
# Great South Tower with paired lancets, gilt clock, copper cap and lantern.
great=section(cathedral,-1.072,-.999,0)
block(great,0,0,1.693,1.069,1.069,3.386,wheat)
for z in (2.12,2.46,3.31,3.446):
    block(great,0,0,z,1.182,1.182,.091,mullion)
for j in range(4):
    f=section(great,0,0,0,j*pi/2)
    for u in (-.182,.182):
        arch_window(f,u,-.548,1.27,.214,.776,mullion,lancet)
        arch_window(f,u,-.548,2.527,.217,.693,mullion,lancet)
    for h,r in ((-.592,.139),(-.61,.106)):
        tube(f(0,h+.026,2.312),f(0,h,2.312),r,gold if r>.12 else dark,n=16)
    block(f,.498,-.501,1.756,.119,.121,3.503,mullion)
    turned(f,.497,-.501,[(3.459,.107),(3.623,.079),(3.649,.095),(3.88,.071),
                         (3.936,.099),(4.169,.012)],leaden,8)
    orb(f(.497,-.501,4.181),.048,gold)
    for i in range(7):
        block(f,.141*(i-3),-.541,3.367,.062,.041,.119,lancet)
    for s in (-1,1):
        tube(f(.401*s,-.579,2.798),f(0,-.605,3.246),.026,wheat)
    for z in (1.26,2.511):
        block(f,0,-.541,z,.916,.124,.051,mullion)
block(great,0,0,3.641,1.117,1.117,.359,'Aged copper',(.694,.694))
turned(great,0,0,[(3.761,.388),(3.901,.411),(4.082,.297),(4.173,.249),
                   (4.233,.299),(4.268,.221),(4.552,.221),(4.589,.257)],'Aged copper',12)
for j in range(8):
    face=section(great,0,0,0,j*pi/4)
    arch_window(face,0,-.224,4.277,.096,.239,'Bell metal',dark,False,False)
    tube(face(0,-.412,3.907),face(0,-.248,4.177),.016,gold,n=5)
for z,r in ((3.811,.426),(4.184,.294),(4.541,.252),(4.857,.162)):
    turned(great,0,0,[(z-.013,r),(z+.013,r)],gold,16)
turned(great,0,0,[(4.559,.248),(4.649,.215),(4.756,.128),(4.838,.114),
                   (4.906,.149),(5.013,.067),(5.32,.012)],'Bell metal',12)
orb(great(0,0,5.263),.063,gold)
tube(great(0,0,5.242),great(0,0,5.616),.013,gold)
for x in (-2.51,.21,2.44):
    lamp('Cathedral light',crest(cathedral(x,-1.877,2.247)),17,.586,'ffca7b',crest(cathedral(x,-.691,2.031)))
lamp('Great South Tower',crest(great(-.836,-1.311,3.84)),27,.642,'ffd69f',crest(great(0,-.38,4.046)))
lamp('West front',crest(cathedral(-4.215,-1.61,2.949)),21,.63,'ffbe6b',crest(cathedral(-3.081,-1.118,3.125)))
orn.vs=[crest(v) for v in orn.vs]
orn.flush('St Vitus • cathedral, flying buttresses and spires')

# The irregular riverside blocks are wider than the small houses on the
# castle steps. Break the eaves at party walls and at the turns of the lanes.
def chimney(at,x,d,top,width):
    block(at,x,d,top-.417,width,width*.89,.834,limestone)
    block(at,x,d,top-.122,width+.022,width,.037,rim)
    block(at,x,d,top,width+.061,width+.037,.047,rim)
    for s in (-1,1):
        turned(at,x+s*.246*width,d,[(top,.032),(top+.092,.034),(top+.112,.043)],'Tiled roof',6)

group('09  •  Malá Strana')
plaster=['cream','cream','white','f1c58c','efc6aa','e0a57c','f0d4a3','rose','e8b184']
lots=Plots()
# Keep the tower, its stairs and St Nicholas clear. The axes of the two
# quays meet at a very different angle to the bridge, so the first house
# on the east bank steps back from it.
lots.reserve(tx,td,4.55*.892,3.51,angle-pi/2)
lots.reserve(tx+4.82*cos(angle),td+4.82*sin(angle),6.87,3.89,angle,fixed=True)
lots.reserve(-5.236+.927*cos(.12),7.52-.927*sin(.12),7.24,2.695,-.12)

for i,(x,d,w,l,h,a,roof,wall,rise) in enumerate([
        (-17.31,-14.28,4.26,2.89,3.822,.142,'hip','cream',1.18),
        (-12.93,-13.81,3.465,2.658,4.18,.013,'gable','f2cc98',1.065),
        (-9.121,-13.38,3.435,2.516,3.293,.169,'hip','white',1.139),
        (-5.385,-12.63,3.65,2.782,3.175,.182,'hip','edc299',1.239),
        (-1.803,-12.12,2.884,2.367,3.403,.02,'gable','e5ac7a',1.262),
        (1.004,-11.92,2.302,2.317,3.546,.071,'mansard','cream',1.154),
        (3.456,-11.72,2.155,2.478,3.779,.111,'hip','white',1.171),
        (10.82,-18.68,3.01,2.59,4.82,-.674,'gable','white',1.171),
        (13.34,-20.71,3.03,2.8,4.175,-.66,'hip','cream',1.358),
        (15.934,-22.79,3.23,2.674,4.718,-.649,'mansard','rose',1.316),
        (18.585,-24.94,3.132,2.813,4.44,-.693,'hip','edce8a',1.29),
        (21.244,-27.13,3.36,2.644,4.74,-.681,'gable','f6e1bc',1.31),
        (-21.533,-14.719,3.641,2.704,4.522,.049,'mansard','edb190',1.144)]):
    d+=quay_offset+(.76 if x>5 else .49)
    h*=.89
    lots.reserve(x,d,w+.135,l+.18,a,fixed=True)
    city_house(x,d,.383,w,l,h,wall,roof,a,floors=4 if h>3.95 else 3,slate_dormers=True,
               bays=round(w/.627),roof_mat='redtile' if i in (0,3,5,8,10) else 'tile',
               roof_h=rise,dormers=[1,3,0,2,1,1,2,2,1,3,0,2,3][i],chimney=2,detail=2 if 2<=i<=6 else 1,
               balconies=i in (1,5,9),seed=130+i)
    p=frame(x,d,.44,a)
    if i in (1,2,3,4,5,6,8,9):
        chimney(p,w*(-.177 if i%2 else .218),-.064*l,h+rise+.39,.209 if i%3 else .166)
    if i==3:
        chimney(p,-w*.357,-.063*l,h+rise+.199,.199)
    if i in (1,2,4,6,7,9,11):
        lamp('River house',p(-w*.21,-l*.56,.67),11,.4,'ffb971',p(-w*.24,-l*.47,1.64))

# Follow the bends in the quay to both ends of the landscape crop.
for i,(x,d,a) in enumerate([(-25.62,-5.148,.08),(-29.12,-5.48,.08),
                             (23.99,-19.06,-.693),(26.74,-21.398,-.697)]):
    lots.reserve(x,d+.49,3.496,2.89,a,fixed=True)
    city_house(x,d+.49,.383,3.326,2.68,3.86+.26*(i%3),('white','cream','rose','e0a57c')[i],
               'hip' if i%2 else 'gable',a,floors=3,bays=5,roof_mat='tile',
               roof_h=1.13,dormers=2,slate_dormers=True,detail=1,seed=210+i)

# Continue the same waterside blocks beyond the wide camera. The eastern
# frontage also turns away from the bridge as the river bends upstream.
for side,start,a in [(-1,29.12,.083),(1,26.74,-.708)]:
    for i in range(5):
        x=side*(start+(i+1)*3.672*cos(a))
        d=bank_d(x)+3.86/cos(a)
        lots.reserve(x,d,3.661,2.89,a,fixed=True)
        city_house(x,d,.383,3.485,2.68,3.607+.362*cos(i*1.831),plaster[(3*i+side)%9],
                   ('hip','gable','mansard')[i%3],a,floors=3,bays=5,
                   roof_mat='tile' if i%3 else 'redtile',roof_h=1.108,
                   dormers=1+(i%3),slate_dormers=True,detail=1,seed=431+i*side)

# The two heights of Kampa meet at the bridge. Draw the waterline, path
# and garden border from the same chain so they follow the swept bank.
group('12  •  Kampa')
surface('Kampa lawn','8dab50',.8,texture=('5c7a35',(1.6,2.2,3.),.05))
lower_level=-.073
east_level=-.174


def abutment(v):
    u=piers[0]-.49
    return tx+u*cos(angle)-v*sin(angle),td+u*sin(angle)+v*cos(angle)


garden=[(-57,-25),(-35,-34),(-24,-39),(-19,-42.35),
        abutment(half+.091),abutment(-half-.091),
        (-14.735,-52.62),(-16.012,-58.73),(-15.71,-63.7),(-15.71,-65.7),
        (-15.04,-70.88),(-14.65,-77.5),(-15.69,-86),(-19.84,-102),
        (-23.679,-127),(-31.4,-184)]
walk=[(-16.834,-53),(-14.312,-55.027),(-11.861,-58.412),(-9.362,-62.842),
      (-8.316,-67.26),(-7.28,-73),(-6.946,-79.29),(-7.283,-85.427),
      (-7.56970431145431,-86.8),(-8.739073680823681,-92.4),(-9.23,-94.751),(-13.181,-105.717),(-18.377,-132.17),(-25.13,-184)]
opposite=[(51,-56),(34.128,-63.53),(24.317,-69.83),(16.172,-77.23),
          (12.469,-84.27),(10.026,-92.078),(9.136,-101.662),(10.638,-113.19),
          (13.42,-126.32),(24.316,-149.942),(32.816,-184)]


def landing(chain,outer,z,width,openings=(),stairs=()):
    inward=1 if outer<0 else -1
    normals=[]
    for (x,d),(u,v) in zip(chain,chain[1:]):
        normals.append(Vector((v-d,x-u)).normalized()*inward)
    # Offset the paving along the bisector to keep the width at corners.
    edge=[]
    for i,(x,d) in enumerate(chain):
        a,b=normals[max(i-1,0)],normals[min(i,len(normals)-1)]
        n=(a+b)/(1+a.dot(b))
        edge.append(xyz(n.x,n.y,0))
    for j,((x,d),(u,v)) in enumerate(zip(chain,chain[1:])):
        a,b=xyz(x,d,z),xyz(u,v,z)
        lawn=[a,b,xyz(outer,v,z),xyz(outer,d,z)]
        orn.prism([p-up*(z-level+.299) for p in lawn],lawn,'Kampa lawn')
        for start,end,h,mat in [(0,width,.038,'Golden lane'),(width,width+.14,.093,rim)]:
            if start and any(abs(j-i)<=1 for i in openings): continue
            path=[a+edge[j]*start,b+edge[j+1]*start,b+edge[j+1]*end,a+edge[j]*end]
            orn.prism([p-up*.035 for p in path],[p+up*h for p in path],mat)
        city_quay(x,d,u,v,z+.049,z-level+.45,.461,'stone',solid_wall=True)
        if j not in (*openings,*stairs):
            rail([(x,d),(u,v)],z+.049,.548)


landing(garden,-60,deck,3.279,(4,8))
landing(walk,-36,lower_level,2.812,stairs=(8,))
landing(opposite,55,east_level,3.031)
# The deck continues into the upper garden. A stair connects both walks.
block(bridge,piers[0]-34,0,deck-.039,68,2*half,.132,'Golden lane')
block(xyz,-22.095,-64.7,deck-.038,8.201,2.0,.104,'Golden lane')
for i in range(18):
    x=-15.56+.253*i
    h=(deck-lower_level)*(17-i)/18
    block(xyz,x,-64.7,lower_level+h/2,.254,1.988,h+.061,'Vltava ashlar')
    block(xyz,x,-64.7,lower_level+h+.047,.266,2.052,.067,rim)
    if i in (0,4,9,13,17):
        for d in (-65.66,-63.74):
            a=xyz(x,d,lower_level+h)
            tube(a,a+up*.685,.029,iron)
for d in (-65.66,-63.74):
    tube(xyz(-15.56,d,deck+.549),xyz(-11.259,d,lower_level+.685),.037,iron)
orn.flush('River terraces')

# Linden trees. A handful of leaf sprays around each shaded bough gives a
# broken edge at distance. Use many more individual leaves along the river.
group('12  •  Linden walks')
leaves_tones=['37472c','495f30','677832','566d3a','8c9c41','a29f41','c0b555','ddad47']
green=Batch([foliage('Prague linden '+str(i),m) for i,m in enumerate(leaves_tones)])
crowns=Ornaments()
foliage_cores=['Linden shade '+str(i) for i in range(4)]
for m,tone in zip(foliage_cores,('3a462a','4d5a2d','55632b','6e7639')):
    surface(m,tone,.81,texture=('22331b',(12,11,16),.059))

def linden(x,d,z,h,width=1,detail=0,shrub=False,lean=0):
    rnd=Random(round(3417*x+71*d-35*z))
    r=rnd.uniform
    p=xyz(x,d,z)
    span=TreeSpan(x,d,z,green,crowns)
    trunk=p+xyz((lean+r(-.029,.029))*h,0,h*(.022 if shrub else .413))
    tube(p,trunk,.022*h,'Bark',.013*h,8 if detail else 5)
    tint=rnd.choice([0,0,1,2])
    branches=(6,11,13)[detail]
    for i in range(branches):
        t=i/(branches-1)
        a=i*2.4+r(-.31,.31)
        radius=h*r(.127,.174)*(1.064 if not detail else 1)
        spread=width*h*(1-t*t)*r(.152,.242)
        bud=trunk+xyz(cos(a)*spread,sin(a)*spread,h*(.113+.31*t+r(-.04,.051)))
        elbow=trunk.lerp(bud,.43)+up*r(.012,.085)*h
        if detail:
            # Keep the fine forks with the moving leaves. Only the trunk
            # should be left behind when the crown bends in the breeze.
            crowns.rod(trunk,elbow,.012*h,'Bark',.007*h,6)
            crowns.rod(elbow,bud,.008*h,'Bark',.003*h,5)
        else:
            crowns.rod(trunk,bud,.013*h,'Bark',.005*h,4)
        # A small irregular volume in shadow, with sprays projecting beyond it.
        vs=[bud-up*radius*.77]
        fs=[]
        rings,n=(4,8) if detail else (3,6)
        for j in range(1,rings+1):
            b=j*pi/(rings+1)-pi/2
            for k in range(n):
                u=k*2*pi/n+.17*j
                v=xyz(cos(u)*cos(b)*width,sin(u)*cos(b),sin(b)*1.09)
                vs.append(bud+v*radius*r(.53,.798))
                lo=1+(j-1)*n+k
                hi=1+(j-1)*n+(k+1)%n
                fs.append((0,hi,lo) if j==1 else (lo-n,hi-n,hi,lo))
        vs.append(bud+up*radius*.89)
        end=1+(rings-1)*n
        fs.extend((end+k,end+(k+1)%n,end+n) for k in range(n))
        crowns.add(vs,fs,foliage_cores[min(3,tint+rnd.randrange(2))])
        # Start each spray on the shaded core, even where a lobe narrows.
        for j in range((44,116,166)[detail]):
            # The triangular polar caps cover much less surface than the
            # middle rings. Sample more densely along the sides.
            face=fs[rnd.randrange(n,len(fs)-n)] if j%2 else rnd.choice(fs)
            i=rnd.randrange(len(face))
            root=vs[face[i]].lerp(vs[face[i-1]],r(.09,.95))
            root=root.lerp(vs[face[(i+1)%len(face)]],r(.05,.53))
            vec=(root-bud).normalized()
            v=vec.z
            a=atan2(vec.y,vec.x)
            twig=vec*r(.17,.307)+xyz(r(-.21,.21),r(-.21,.21),r(-.3,.097))
            size=r(.05,.115)*radius*(1.26 if not detail else 1.08)
            shade=min(7,tint+rnd.choice([0,1,1,2,2,3,4,5])+int(v>.63))
            green.leaf(root,root+twig*radius,size,a+1.7,shade,.46*size)
            if detail and j%3==1:
                # Pairs of smaller drooping leaves sit along the same twig.
                side=Vector((-sin(a),cos(a),-.57))*size
                mid=root+twig*(.44*radius)
                tip=root+twig*(1.06*radius)
                for f in (-1,1):
                    green.leaf(mid,tip+side*(2*f)-up*size, .69*size,a+f*.8,max(0,shade-1),.28*size)
    span.finish()

# Keep the large lindens on the open river walk, clear of the houses.
for x,h in [(-20.423,3.378),(-17.64,4.13),(-14.23,3.22),(-10.93,4.93),(-8.112,3.47),(-3.649,2.98),
            (.581,3.29),(3.731,3.55),(8.883,4.56),(12.321,3.796),(14.134,2.781),(17.3,5.252),
            (19.861,4.14),(21.526,3.788)]:
    linden(x,bank_d(x)+.749,.351,h,1.04,1)
for x in (-44.24,-39.739,-37.44,-32.468,-27.579,-23.895,24.16,27.492,30.456,35.017):
    linden(x,bank_d(x)+.921,.368,3.844+.617*sin(x*2.741),1.08)
orn.flush('Prague • terraces below the castle')
green.flush('Prague • orchard leaves')['breeze'] = .19
crowns.flush('Prague • orchard shade',True)['breeze'] = .16

def inland(chain,d,offset):
    for (x,a),(y,b) in zip(chain,chain[1:]):
        if b<=d<=a:
            slope=(y-x)/(b-a)
            return x+(d-a)*slope+offset*sqrt(1+slope*slope)


for chain,z,inset,depths in [
        (garden,deck,-.735,[-39.281,-44.311,-53.891,-62.709,-72.331,-81.676,-91.563]),
        (walk,lower_level,-.682,[-57.859,-64.571,-71.432,-78.218,-86.083,-94.09,-102.614,-111.854,-119.678]),
        (opposite,east_level,.742,[-67.149,-74.731,-82.638,-90.162,-98.477,-106.863,-115.092,-123.779])]:
    for i,d in enumerate(depths):
        lantern(xyz,inland(chain,d,inset),d,z+.038,1.759,17 if i%3==0 else 0)
# Further down the lamps are lit as well, but too far from the water to throw light on it.
for chain,z,inset,depths in [(garden,deck,-.735,(-101.2,-111.3,-121.9,-133.4)),(walk,lower_level,-.682,(-129.4,-140.6)),(opposite,east_level,.742,(-133.4,-144.2))]:
    for d in depths:
        lantern(xyz,inland(chain,d,inset),d,z+.038,1.759,0)

surface('Park bench','b98452',.6,texture=('80552f',(9.,1.6,3.),.004))
def seat(bench):
    """A park bench at the scale of the people who sit on it."""
    at=lambda u,v,h:bench(.62*u,.62*v,.62*h)
    for x in (-.607,.607):
        block(at,x,0,.154,.084,.214,.324,iron)
        block(at,x,0,.281,.081,.465,.069,iron)
        tube(at(x,.17,.269),at(x,.239,.701),.018,iron,n=5)
    for j in range(5):
        block(at,0,(j-2)*.084,.343,1.676,.071,.059,'Park bench')
    for j in range(3):
        block(at,0,.177+j*.014,.447+j*.095,1.676,.054,.079,'Park bench')

# The park seats face the bridge, set back from the cast-iron rail.
for chain,d,z,rot,inset in [
        (garden,-42.36,deck,-.659,-2.743),(garden,-55.619,deck,1.487,-2.607),
        (garden,-60.774,deck,1.623,-2.531),(walk,-68.564,lower_level,1.728,-2.29),
        (walk,-80.268,lower_level,1.617,-2.319),(walk,-88.378,lower_level,1.381,-2.307),
        (opposite,-80.647,east_level,-2.111,2.485),(opposite,-88.541,east_level,-1.887,2.424)]:
    seat(frame(inland(chain,d,inset),d,z+.038,rot))

# Two more lawns to stop at: a fountain and a café on the terrace, a bandstand below.
fountain,cafe,bandstand=(-28.9,-83.2),(-24.4,-70.4),(21.9,-100.8)

def trail(points,width,z):
    """A gravel path along (x, d) points, with rounded bends, just above the lawn."""
    for _ in range(3):
        bend=[points[0]]
        for (x,d),(u,v) in zip(points,points[1:]):
            bend+=[(x+.25*(u-x),d+.25*(v-d)),(x+.75*(u-x),d+.75*(v-d))]
        points=bend+[points[-1]]
    vs,fs=[],[]
    for i,(x,d) in enumerate(points):
        (a,b),(q,w)=points[max(0,i-1)],points[min(len(points)-1,i+1)]
        n=2*hypot(q-a,w-b)/width
        u,v=(b-w)/n,(q-a)/n
        vs+=[xyz(x+s*u,d+s*v,z+h) for s,h in ((1,-.05),(1,.034),(-1,.034),(-1,-.05))]
        if i:
            k=4*i-4
            fs+=[(k+j+1,k+j+5,k+j+4,k+j) for j in range(3)]
    orn.add(vs,fs,'Golden lane')

def court(x,d,z,r):
    turned(xyz,x,d,[(z-.05,r),(z+.035,r)],'Golden lane',30)

for z,width,ways in [
        (deck,1.35,[[(-20.3,-80.3),(-24.2,-80.4),(-26.6,-82.4),fountain],
                    [fountain,(-31.8,-81.2),(-33.8,-81.6)],
                    [fountain,(-29.4,-88.),(-30.6,-93.4),(-27.4,-99.),(-22.9,-101.9)],
                    [(-28.6,-96.4),(-31.4,-103.),(-31.2,-112.),(-28.4,-117.6),(-25.2,-118.9)],
                    [(-20.9,-70.3),(-24.,-70.6),(-28.6,-72.6)],
                    [(-25.4,-42.6),(-27.8,-50.),(-33.,-54.6),(-42.,-54.)]]),
        (east_level,1.3,[[(12.2,-96.4),(16.,-96.2),(19.,-98.6),bandstand],
                         [bandstand,(25.4,-97.4),(27.6,-88.),(24.,-81.8),(21.3,-75.4)],
                         [(27.2,-86.),(31.,-83.6),(36.,-84.),(48.,-86.5)],
                         [bandstand,(24.6,-105.),(26.2,-113.),(27.6,-121.),(28.8,-127.5),(27.,-133.8),(23.6,-136.6),(20.6,-137.3)]])]:
    for i,way in enumerate(ways):
        trail(way,width,z+.008*(i%2))
court(*fountain,deck,2.95)
court(*cafe,deck,2.9)
court(*bandstand,east_level,3.1)
for (x,d),z,radius,turns in [(fountain,deck,2.36,(.75,2.35,3.95,5.5)),(bandstand,east_level,2.72,(.35,1.45,2.7,4.05,5.6))]:
    for a in turns:
        seat(frame(x+radius*cos(a),d+radius*sin(a),z+.036,a-pi/2))
for x,d,z,rot in [(-29.7,-91.2,deck,1.5),(-29.6,-104.,deck,1.75),(-32.4,-111.4,deck,-1.5),(27.9,-90.8,east_level,-1.75),
                  (27.2,-109.6,east_level,-1.4),(16.9,-94.9,east_level,-.05)]:
    seat(frame(x,d,z+.036,rot))
for x,d,z in [(-26.2,-81.2,deck),(-31.4,-84.6,deck),(-28.6,-94.4,deck),(-28.3,-101.6,deck),(-32.7,-107.,deck),(-29.2,-118.6,deck),
              (-22.4,-69.1,deck),(-27.5,-54.,deck),(-36.,-54.2,deck),(17.4,-98.4,east_level),(24.7,-99.6,east_level),
              (28.6,-93.4,east_level),(25.6,-83.2,east_level),(32.,-82.6,east_level),(25.,-107.4,east_level),(27.7,-117.4,east_level)]:
    lantern(xyz,x,d,z+.02,1.62,0)

orn.flush('Kampa • cast iron lamps')

# An artist sketches the opposite roofs from the outside bend of the walk.
painters=frame(inland(walk,-82.822,-1.397),-82.822,lower_level+.038,-.232)
for a,b in ((-.232,-.105),(.232,-.105),(0,.292)):
    tube(painters(a,b,0),painters(a*.21,0,.891),.021,'Walnut frame',.015,5)
block(painters,0,-.076,.371,.529,.147,.034,'Walnut frame')
block(painters,0,-.081,.576,.467,.049,.378,'Pearl')
block(painters,0,-.108,.641,.424,.011,.207,'Patina')
block(painters,0,-.108,.451,.424,.011,.081,'Blue steel')
for i,dy in enumerate((.057,.084,.065,.111,.081)):
    block(painters,-.164+.082*i,-.122,.492+.5*dy,.076,.016,dy,'Tiled roof')
p=painters(0,-.534,0)
for side in (-1,1):
    tube(p+xyz(side*.079,.067*side,0),p+xyz(side*.027,0,.365),.037,slate,.048,6)
turned(painters,0,-.534,[(.281,.088),(.509,.103),(.624,.119)],'Oxide',8)
orb(painters(0,-.51,.699),.067,'Dressed limestone',1.19)
tube(painters(0,-.505,.746),painters(0,-.505,.765),.153,'Reed',n=10)
tube(painters(0,-.505,.765),painters(0,-.505,.823),.095,'Reed',.079)
tube(painters(.09,-.509,.574),painters(.167,-.341,.486),.044,'Oxide',.036,6)
tube(painters(.167,-.341,.486),painters(.116,-.237,.577),.034,'Dressed limestone',.025,6)
tube(painters(.116,-.255,.586),painters(.072,-.13,.556),.009,dark,n=4)
tube(painters(-.09,-.511,.574),painters(-.127,-.374,.388),.044,'Oxide',.034,6)
orn.flush('Kampa • plein air')

# --- Life on the river and in the parks ---
# Near things are built in real metres and reduced to the scale of the promenades, .4 of
# the model's metres to the metre.
near=.4
idle=Random(1357)
coats=('f6efe1','c93f30','2c6096','e6ae3a','3f8068','dd8f9c','5f6f92','eadcbd','b64f72','37476a','86acc2','df7139','fbf7ec','7a9a4a')
trousers=('2a3648','473d3a','4d5d5b','5d4637','7083a0','cbb68f','d8ccb2')
skins=('ecb089','e0a47a','c98c62','ecb089','8c5b43')
hairs=('4b362b','2e2722','c9a27b','8a5a35','d8c39a','a69e96','4b362b')

surface('Rubber','25272c',.7)
surface('Steel','a9b0b2',.45,.5)
surface('Bright timber','c08d55',.66,texture=('84592f',(9.,1.6,3.),.004))
surface('Boat oak','5a3a26',.5,texture=('35211a',(9.,1.6,3.),.004))
surface('River oak','6b5442',.82,texture=('3c2d24',(3.,3.,9.),.008))
surface('Shadow','1f1d20',.8)
surface('Weathered oak','a88f70',.85,texture=('71604d',(3.,3.,9.),.008))
surface('Between logs','51443a',.9)
surface('Cloth red','c23a2b',.63,texture=('94281e',(7.,7.,3.),.004),glow=.05)
surface('Cloth cream','fff4d8',.6,texture=('ead3a4',(7.,7.,3.),.004),glow=.09)
surface('Cloth green','2f6b4f',.63,texture=('224f3b',(7.,7.,3.),.004),glow=.04)
surface('Boat white','f7f2e7',.42,.08)
surface('Boat navy','26425c',.42,.1)
surface('Boat green','2c5a48',.42,.1)
surface('Bulb','ffd68a',.31,glow=5.4)
for name,tone in (('Wash white','eef5f3'),('Wash pale','a9c6c8'),('Wash thin','6b95a0')):
    surface(name,tone,.5)

def evening_glass(name,glass,light,rough=.24,**levels):
    """Panes and lit things that keep their own colour by day and glow from dusk."""
    shader=surface(name,light,rough,.1,glow=1.).node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=color(glass)
    for at,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',levels[phase],at)

evening_glass('Cabin pane','3b6072','ffb056',day=.01,evening=.5,dusk=1.2,night=1.15,dawn=.35)
evening_glass('Hatch pane','6f7f7c','ffb75e',day=.05,evening=.7,dusk=1.5,night=1.5,dawn=.45)
evening_glass('Penguin','f6c21c','ffc81e',.4,day=.12,evening=.3,dusk=.85,night=.9,dawn=.2)
# Flat colours need few texels. The houses behind keep their share of the texture.
for name,share in (('Rubber',.3),('Steel',.4),('Bright timber',.6),('Boat oak',.6),('River oak',.7),('Weathered oak',.7),
        ('Between logs',.3),('Shadow',.3),('Cloth red',.6),
                   ('Cloth cream',.6),('Cloth green',.6),('Boat white',.6),('Boat navy',.5),('Boat green',.5),('Cabin pane',.6),
                   ('Penguin',.4),('Wash white',.3),('Wash pale',.3),('Wash thin',.3)):
    material(name)['bake_density']=share


class Plot(city_parts):
    """Axes of its own inside a shared batch: x ahead or right, d to the left or away, z up, at scale k."""
    def __init__(self,into,x=0.,d=0.,z=0.,turn=0.,k=1.):
        super().__init__()
        self.into,self.origin,self.k=into,(x,d,z),k
        self.c,self.s=k*cos(turn),k*sin(turn)

    def where(self,x,d,z=0.):
        u,v,w=self.origin
        p=u+self.c*x-self.s*d,v+self.s*x+self.c*d,w+self.k*z
        return self.into.where(*p) if isinstance(self.into,Plot) else p

    def add(self,vs,fs,m):
        u,v,w=self.origin
        self.into.add([(u+self.c*x-self.s*d,v+self.s*x+self.c*d,w+self.k*z) for x,d,z in vs],fs,m)

    def strip(self,rows,m,closed=False):
        n=len(rows[0])
        self.add([p for row in rows for p in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def pipe(self,path,r,m,n=3):
        for a,b in zip(path,path[1:]):
            self.tube(a,b,r,m,n=n)

    def sleeve(self,a,b,r,m,tip,n=4):
        """A limb without ends: they are hidden in the body, the hand or the ground."""
        p,q=Vector(a),Vector(b)
        axis=(q-p).normalized()
        side=axis.orthogonal().normalized()
        other=axis.cross(side)
        disc=[side*cos(i*2*pi/n)+other*sin(i*2*pi/n) for i in range(n)]
        self.strip([[p+u*r for u in disc],[q+u*tip for u in disc]],m,True)


def ground_at(b,x,d,z,turn=0.,k=1.):
    """A frame in real metres on a lawn or a path at height z."""
    return Plot(b,x,d,z,turn,k*near)

def afloat(b,x,d,turn=0.,k=1.):
    return Plot(b,x,d,level,turn,k*near)

def glow_at(name,q,p,watts,radius,tone='ffbf74',toward=None):
    lamp(name,xyz(*q.where(*p)),watts,radius,tone,toward and xyz(*q.where(*toward)))

def rounds(q,rows,m,n=4,lid=True):
    """An upright round body through rings of (x, d, z, radius along x, radius along d), from below."""
    disc=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    q.strip([[(x+a*c,d+b*s,z) for c,s in disc] for x,d,z,a,b in rows],m,True)
    if lid:
        x,d,z,a,b=rows[-1]
        q.face([(x+a*c,d+b*s,z) for c,s in disc],m)

def spindle(q,rows,m,n=6):
    """A round body that lies along x, through rings of (x, d, z, half width, half height), from the tail."""
    disc=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    q.strip([[(x,d+a*c,z+b*s) for c,s in disc] for x,d,z,a,b in rows],m,True)
    x,d,z,a,b=rows[-1]
    q.face([(x,d+a*c,z+b*s) for c,s in disc],m)

def folk(q,x,d,z,turn,pose='stand',h=1.75,coat=None,legs=None,hat=None,hands=None,r=idle):
    """Somebody who stands at height z, or sits on an edge or on the ground at that height, looking along turn."""
    f=Plot(q,x,d,z,turn,h*r.uniform(.93,1.06))
    coat,legs,skin=coat or r.choice(coats),legs or r.choice(trousers),r.choice(skins)
    w=0. if pose=='stand' else -.42
    step=r.uniform(-.1,.1)
    for s in (-1,1):
        if pose=='stand':
            f.sleeve((s*step,s*.055,0),(0,s*.05,.48),.042,legs,.06)
        elif pose=='ride':
            f.sleeve((0,s*.055,.03),(.2,s*.06,-.12+.1*s),.052,legs,.04)
            f.sleeve((.2,s*.06,-.12+.1*s),(.06,s*.06,-.42+.1*s),.04,legs,.03)
        else:
            f.sleeve((0,s*.055,.045),(.25,s*.07,.05),.056,legs,.046)
            f.sleeve((.25,s*.07,.07),(.47,s*.09,.035) if pose=='ground' else (.28,s*.065,-.2),.043,legs,.03)
    rounds(f,[(0,0,w+.44,.08,.104),(0,0,w+.6,.068,.09),(.005,0,w+.77,.074,.126),(0,0,w+.835,.034,.05)],coat,lid=False)
    for i,s in enumerate((-1,1)):
        a,b,g=hands[i] if hands else (r.uniform(.03,.2),s*.145,.5)
        f.sleeve((0,s*.122,w+.79),(a,b,w+g),.035,coat if r.random()<.6 else skin,.025,3)
    rounds(f,[(.012,0,w+.81,.034,.036),(.02,0,w+.9,.06,.056),(.014,0,w+.96,.046,.043)],skin,lid=False)
    rounds(f,[(-.014,0,w+.88,.06,.06),(-.004,0,w+.955,.066,.063),(0,0,w+1.005,.03,.03)],hat or r.choice(hairs))
    return f

def guest(q,x,d,z,turn,h=1.75,r=idle,arms=False,coat=None,hat=None):
    """The part of a seated person that shows above a table, a bench or a gunwale, or from behind."""
    f=Plot(q,x,d,z,turn,h*r.uniform(.93,1.06))
    coat=coat or r.choice(coats)
    rounds(f,[(0,0,0,.09,.105),(0,0,.32,.074,.128),(0,0,.41,.035,.05)],coat,lid=False)
    if arms:
        for s in (-1,1):
            f.sleeve((0,s*.122,.36),(r.uniform(.05,.2),s*r.uniform(.1,.17),.1),.035,coat,.026,3)
    rounds(f,[(.015,0,.4,.047,.045),(.018,0,.52,.052,.048)],r.choice(skins),lid=False)
    rounds(f,[(-.012,0,.47,.06,.06),(0,0,.59,.034,.034)],hat or r.choice(hairs))
    return f

def lying(q,x,d,z,turn,r=idle,h=1.75):
    """Somebody stretched out in the grass, head at +x."""
    f=Plot(q,x,d,z,turn,h)
    skin,coat,legs=r.choice(skins),r.choice(coats),r.choice(trousers)
    for s in (-1,1):
        f.sleeve((-.5,s*.07,.03),(-.04,s*.05,.055),.035,legs,.055)
        f.sleeve((.3,s*.12,.05),(.5,s*.17,.04),.03,skin,.024,3)
    spindle(f,[(-.1,0,.06,.09,.055),(.3,0,.065,.12,.06),(.4,0,.06,.05,.04)],coat,5)
    spindle(f,[(.41,0,.06,.045,.045),(.48,0,.07,.055,.058),(.55,0,.065,.03,.035)],r.choice(hairs),5)

def hound(q,x,d,z,turn,tone,k=.95):
    f=Plot(q,x,d,z,turn,k)
    spindle(f,[(-.36,0,.42,.05,.05),(-.3,0,.42,.11,.11),(.12,0,.42,.12,.14),(.3,0,.5,.07,.09),(.42,0,.68,.08,.09),(.66,0,.66,.035,.035)],tone,5)
    for a in (-.26,.2):
        for s in (-1,1):
            f.tube((a,s*.07,.38),(a+.02,s*.07,0),.034,tone,.026,3)
    f.tube((-.34,0,.46),(-.54,0,.7),.028,tone,.012,3)

def bicycle(q,x,d,z,turn,tone,rider=None,lean=.1,k=1.08):
    """A bicycle on its stand, or with somebody in the saddle."""
    f=Plot(q,x,d,z,turn,k)
    lean=0. if rider else lean
    p=lambda a,b,s=0.:(a,s+lean*b,b)
    for c in (-.53,.53):
        for e in (-.025,.025):
            tyre=[[p(c+a*cos(i*pi/4),.345+a*sin(i*pi/4),e) for i in range(8)] for a in (.27,.36)]
            f.strip(tyre[::1 if e>0 else -1],'Rubber',True)
    for a,b,r in (((-.53,.345),(-.06,.3),.024),((-.06,.3),(-.2,.88),.028),((-.06,.3),(.36,.78),.03),
                  ((-.12,.55),(.34,.86),.026),((-.53,.345),(-.15,.7),.022),((.53,.345),(.32,1.05),.028)):
        f.tube(p(*a),p(*b),r,tone,n=3)
    f.tube(p(.27,1.08,-.27),p(.27,1.08,.27),.024,'Rubber',n=3)
    f.block(*p(-.22,.93),.28,.17,.08,'Rubber')
    if rider:
        folk(f,-.2,0,.97,0,'ride',1.7,rider,hands=((.27,-.13,.49),(.27,.13,.49)))

def shade_of(q,x,d,z,r,h,tones,n=8):
    """A parasol."""
    q.vertical(x,d,z,z+h,.05,'River oak',n=4)
    for i in range(n):
        a,c=i*2*pi/n+.2,(i+1)*2*pi/n+.2
        e,f=((x+r*cos(t),d+r*sin(t)) for t in (a,c))
        m=tones[i%len(tones)]
        q.face([(*e,z+.8*h),(*f,z+.8*h),(x,d,z+1.03*h)],m)
        q.face([(*e,z+.71*h),(*f,z+.71*h),(*f,z+.8*h),(*e,z+.8*h)],m)

def spark(q,x,d,z,r,m='Bulb'):
    """A small light, hanging from z."""
    q.add([(x,d,z),(x,d,z-2*r),*((x+.9*r*cos(t*pi/2),d+.9*r*sin(t*pi/2),z-r) for t in range(4))],
          [(0,2+t,2+(t+1)%4) for t in range(4)]+[(1,2+(t+1)%4,2+t) for t in range(4)],m)

def garland(q,a,b,sag,n,r=.12):
    """Bulbs on a wire between two points."""
    a,b=Vector(a),Vector(b)
    at=lambda t:a.lerp(b,t)-Vector((0,0,4*sag*t*(1-t)))
    q.pipe([at(i/6) for i in range(7)],.022,'Rubber')
    for i in range(n):
        spark(q,*at((i+.5)/n),r)

def bloom(q,x,d,z,r,m):
    """One round flower head or a clipped tuft."""
    q.add([(x,d,z+.8*r),(x,d,z-.8*r),*((x+r*cos(i*pi/2+9*z),d+r*sin(i*pi/2+9*z),z) for i in range(4))],
          [(0,2+i,2+(i+1)%4) for i in range(4)]+[(1,2+(i+1)%4,2+i) for i in range(4)],m)

def cloth(name,q,p,long,high,turn,paint,n=6):
    """A flag with its hoist at p, blown out along turn. paint gives the colour of a square."""
    b=city_parts()
    f=Plot(b,*q.where(*p),turn,q.k)
    def at(i,j):
        t=i/n
        return long*t,.075*long*t*sin(6.6*t+.8*j/n),-high*j/n-.12*long*t*t
    for i in range(n):
        for j in range(n):
            f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],paint(i,j))
    b.draw(name,0,0,0)['breeze']=1.

def czech(i,j):
    return '2b4f8c' if i+.6<3.2*(1-abs((j+.5)/3-1)) else 'f8f3e8' if j<3 else 'c9302c'

def of_prague(i,j):
    return 'f0b52f' if j<3 else 'c9302c'

def planked(q,plan,lines,floor,planks,rake=lambda u,w:0.):
    """A hull with its bow at +x. plan lists (x, half beam), lines run up from the keel as (share of the beam, height, strake above)."""
    lines=[(k,z if callable(z) else (lambda u,z=z:z),m) for k,z,m in lines]
    rows=[[[(u+rake(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lines]
    for a,b,(_,_,m) in zip(rows,rows[1:],lines):
        q.strip([a[0],b[0]],m)
        q.strip([b[1],a[1]],m)
        for i in (0,-1):
            q.face([a[0][i],b[0][i],b[1][i],a[1][i]][::-1 if i else 1],m)
    k=lines[-1][0]
    q.strip([[(u+rake(u,floor),s*k*b,floor) for u,b in plan] for s in (-1,1)],planks)

def outline(L,B,full=.16,fine=2.3,stern=.3,round_=.1):
    """Half the beam at t, from -.5 at the stern to .5 at the bow."""
    def half(t):
        if t>full:
            return B/2*max(.03,1-((t-full)/(.5-full))**fine)**.78
        return B/2*(1-stern*(max(0.,round_-.5-t)/round_)**2)
    return half

def wash(name,x,d,turn,L,B,n=50,k=1.,bow=1.,trail=1.,wide=1.):
    """White water at the stem, two waves that open out and a churned trail, in slivers that thin out astern."""
    b,r=city_parts(),Random(round(100*L+n))
    q=Plot(b,x,d,level,turn)
    laid=[]
    def sliver(u,v,t,l,w,a):
        # Slivers that cross lie at heights of their own.
        taken={h for p,s,e,h in laid if (p-u)**2+(s-v)**2<(l+e)**2}
        rank=next(h for h in range(99) if h not in taken)
        laid.append((u,v,l,rank))
        w*=wide
        c,s,z=cos(a),sin(a),.042+.0044*rank
        q.face([(u-l*c,v-l*s,z),(u+w*s,v-w*c,z),(u+l*c,v+l*s,z),(u-w*s,v+w*c,z)],
               ('Wash white','Wash pale','Wash thin')[min(2,max(0,int(3*t)))])
    for s in (-1,1):
        for i in range(n):
            t=(i+.8*r.random())/n
            e=(1-.45*t)*r.uniform(.7,1.3)*k
            sliver((.47-(.95+.6*trail)*t)*L,s*B*(.24+1.35*t**.85)*bow+r.uniform(-.14,.14)*t*B,1.1*t,.42*e,(.034+.02*t)*e,
                   pi-s*atan2(1.35*B*bow,1.6*L))
    for i in range(round(1.6*n)):
        t=r.random()**1.5
        e=(1-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*L-.9*trail*L*t,B*r.uniform(-.34,.34)*(1+.5*t),t*r.uniform(.6,1.25),.38*e,.05*e,r.uniform(-.1,.1))
    foam=b.draw(name,0,0,0)
    foam.visible_shadow=foam.visible_glossy=False

def oil_lamp(q,x,d,z,h=.8):
    """A brass lantern on a post at the stem or the stern of a boat."""
    q.vertical(x,d,z,z+h,.04,'Shadow',n=4)
    rounds(q,[(x,d,z+h,.09,.09),(x,d,z+h+.32,.15,.15)],'Gas mantle',5)
    rounds(q,[(x,d,z+h+.32,.2,.2),(x,d,z+h+.5,.03,.03)],'Shadow',5)

def tour_boat(q,r,awning,trim,full=.86):
    """A long boat of dark, varnished wood: a high stem, a canopy on turned posts, lanterns fore and aft."""
    L,B=15.,3.2
    half=outline(L,B,.04,2.1,.5,.3)
    top=lambda u:.86+.75*max(0.,2*u/L-.3)**2+.4*max(0.,-2*u/L-.45)**2
    planked(q,[(t*L,half(t)) for t in (-.5,-.44,-.3,-.1,.05,.18,.3,.39,.46,.5)],
            [(.62,-.4,'Boat oak'),(.9,.16,'Boat oak'),(1.,lambda u:top(u)-.24,'Bright timber'),(1.02,lambda u:top(u)-.14,'Boat oak'),
             (1.04,top,'Bright timber'),(.94,top,'Boat oak'),(.92,.3,'')],.3,'Bright timber',lambda u,w:.5*w*max(0.,2*u/L-.4)**2)
    for i in range(8):
        u=-4.7+1.12*i
        q.block(u,0,.66,.34,2.5,.08,'Bright timber')
        q.block(u-.2,0,.9,.06,2.5,.42,'Boat oak')
        for v in (-.95,-.32,.32,.95):
            if r.random()<full*(1. if abs(v)>.5 else .6):
                guest(q,u+.02,v,.7,r.uniform(-.5,.5),1.75 if r.random()<.85 else 1.3,r)
    # The canopy: a low vault of cloth in stripes, with a hem that hangs a hand's breadth down.
    arch=[(-1.62,2.44),(-1.,2.7),(0.,2.8),(1.,2.7),(1.62,2.44)]
    a,b,n=-5.5,4.3,12
    for i in range(n):
        u0,u1=a+(b-a)*i/n,a+(b-a)*(i+1)/n
        m=awning if i%2 else trim
        q.strip([[(u0,v,z) for v,z in arch],[(u1,v,z) for v,z in arch]][::-1],m)
        for s in (-1,1):
            hem=[(u0,s*1.63,2.44),(u1,s*1.63,2.44),(u1,s*1.63,2.2),(.5*(u0+u1),s*1.63,2.1),(u0,s*1.63,2.2)]
            q.face(hem[::s],m)
            spark(q,.5*(u0+u1),s*1.5,2.3,.11)
    for u in (-5.3,-2.1,1.1,4.1):
        for s in (-1,1):
            q.vertical(u,s*1.5,.8,2.45,.05,'Boat oak',n=4)
    oil_lamp(q,.462*L,0,top(.46*L)-.05,.75)
    oil_lamp(q,-.49*L,.7,top(-.49*L)-.05,.95)
    # The boatman in his white shirt and cap stands aft, his mate on the foredeck.
    folk(q,-6.35,0,.55,.1,coat='fbf7ec',legs='2a3648',hat='fbf7ec',hands=((.27,-.1,.6),(.27,.1,.6)),r=r)
    q.vertical(-5.95,0,.5,1.45,.05,'Boat oak',n=4)
    q.tube((-6.05,0,1.5),(-5.98,0,1.5),.34,'Bright timber',n=8)
    folk(q,5.4,.1,.62,.5,coat='fbf7ec',legs='2a3648',hat='2b4f8c',r=r)
    q.vertical(-.49*L,-.6,1.1,3.2,.04,'Bright timber',n=4)
    return -.49*L,-.6,3.2

def dining_ship(q,r,hull_paint,awning,L=23.,tables=7):
    """A moored ship with a glazed saloon and tables under striped awnings and bulbs on the upper deck."""
    B,e=5.8,L/23.
    half=outline(L,B,.26,2.4,.3,.1)
    top=lambda u:1.3+.6*max(0.,2*u/L-.3)**2
    planked(q,[(t*L,half(t)) for t in (-.5,-.46,-.3,0.,.26,.34,.41,.46,.49,.5)],
            [(.78,-.5,'River stain'),(.96,.16,'Boat white'),(.965,.3,hull_paint),(1.,lambda u:top(u)-.18,'Boat white'),(1.02,top,'Boat white'),
             (.95,top,'Boat white'),(.94,1.,'')],1.,'Bright timber',lambda u,w:.8*w*max(0.,2*u/L-.5)**2)
    a,b=-9.4*e,5.4*e
    q.block(.5*(a+b),0,2.1,b-a,4.4,2.2,'Boat white')
    n=round((b-a)/1.32)
    for i in range(n):
        u=a+(b-a)*(i+.5)/n
        for s in (-1,1):
            pane=[(u-.5,s*2.215,1.72),(u+.5,s*2.215,1.72),(u+.5,s*2.215,2.86),(u-.5,s*2.215,2.86)]
            q.face(pane[::-s],'Cabin pane')
            if s<0:
                q.block(u,s*2.23,1.45,1.12,.04,.26,hull_paint)
    for u,s in ((a-.015,-1),(b+.015,1)):
        for v in (-1.35,0.,1.35):
            pane=[(u,v-.5,1.72),(u,v+.5,1.72),(u,v+.5,2.86),(u,v-.5,2.86)]
            q.face(pane[::s],'Cabin pane')
    q.block(.5*(a+b),0,3.27,b-a+.8,5.1,.16,'Boat white')
    q.block(.5*(a+b),0,3.36,b-a+.5,4.8,.04,'Bright timber')
    floor=3.38
    for s in (-1,1):
        m=round((b-a)/1.5)
        for i in range(m+1):
            u=a+(b-a)*i/m
            q.vertical(u,s*2.4,floor,floor+.98,.035,'Boat white',n=3)
            if i%2:
                bloom(q,u,s*2.5,floor+.72,.26,('c93f30','dd8f9c','6f8f3a')[i%3])
        for h in (.52,.98):
            q.tube((a,s*2.4,floor+h),(b,s*2.4,floor+h),.03,'Boat white',n=3)
    # Tables for two and four, a candle on each.
    for i in range(tables):
        u=a+1.1*e+(b-a-2.*e)*i/(tables-1)
        for v in (-1.35,1.2):
            q.block(u,v,floor+.74,.95,.95,.06,'Cloth cream')
            q.vertical(u,v,floor,floor+.72,.07,'Shadow',n=4)
            spark(q,u,v,floor+1.,.1)
            for t,w,g in ((-.72,0,0.),(.72,0,pi),(0,.72,-pi/2),(0,-.72,pi/2)):
                if r.random()<(.8 if w==0 else .3):
                    guest(q,u+t,v+w,floor+.46,g+r.uniform(-.25,.25),r=r,arms=r.random()<.5)
    for u,v,g in ((a+2.1*e,0,.4),(b-3.,.1,2.8)):
        folk(q,u,v,floor,g,coat='fbf7ec',legs='2a3648',hands=((.3,-.12,.62),(.3,.12,.62)),r=r)
    # The awnings leave the fore part of the deck open to the sky.
    n=round((b-a-2.6)/.92)
    for i in range(n):
        u0,u1=a-.3+.92*i,a-.3+.92*(i+1)
        m=awning[i%2]
        for s in (-1,1):
            q.face([(u0,0,floor+2.75),(u1,0,floor+2.75),(u1,s*2.62,floor+2.12),(u0,s*2.62,floor+2.12)][::s],m)
            q.face([(u0,s*2.62,floor+2.12),(u1,s*2.62,floor+2.12),(u1,s*2.62,floor+1.9),(.5*(u0+u1),s*2.62,floor+1.82),(u0,s*2.62,floor+1.9)][::s],m)
            spark(q,.5*(u0+u1),s*2.5,floor+1.98,.12)
    end=a-.3+.92*n
    for i in range(5):
        u=a+(end-a-.2)*i/4
        for s in (-1,1):
            q.vertical(u,s*2.45,floor,floor+2.14,.045,'Bright timber',n=4)
    # Masts fore and aft with bulbs from one to the other, and two tables on the foredeck.
    fore,aft=(.44*L,0,top(.44*L)+5.6),(-.47*L,0,7.2)
    q.vertical(*fore[:2],1.,fore[2],.08,'Bright timber',.05,5)
    q.vertical(*aft[:2],1.,aft[2],.08,'Bright timber',.05,5)
    garland(q,fore,(end,0,floor+2.85),.35,round(9*e),.13)
    garland(q,aft,(a-.3,0,floor+2.85),.12,4,.13)
    for s in (-1,1):
        garland(q,fore,(b,s*2.4,floor+1.),.3,8,.12)
    for u,v in ((.31*L,-.9),(.34*L,1.)):
        shade_of(q,u,v,1.,1.1,2.3,awning)
        q.vertical(u,v,1.7,1.76,.5,'Boat white',n=8)
        for g in (.5,2.6,4.6):
            guest(q,u+.85*cos(g),v+.85*sin(g),1.42,g+pi,r=r)
    return -.495*L,1.2,3.4

def dolphin(b,x,d,h=2.6):
    """Three piles that lean together, to moor at."""
    q=afloat(b,x,d,.4)
    for i in range(3):
        a=2*pi*i/3
        q.tube((.75*cos(a),.75*sin(a),-1.),(.2*cos(a),.2*sin(a),h),.2,'River oak',.17,6)
    q.vertical(0,0,h-.55,h-.3,.48,'Steel',n=8)
    q.vertical(0,0,h,h+.16,.42,'Boat white',.2,8)

def ice_breaker(b,u):
    """The wedge of logs that keeps drifting ice off a pier of the old bridge."""
    x,d=bridge_at(u,-3.34)
    q=Plot(b,x,d,level,angle-pi/2,near)
    L,W,H=7.6,1.75,2.5
    n=6
    for s in (-1,1):
        # Dark behind the logs, which grow shorter towards the ridge.
        q.face([(-.1,s*W*.9,-.2),(L*.96,s*W*.16,-.2),(-.1,0,H*.93)][::s],'Between logs')
        for i in range(n):
            t=(i+.35)/n
            z=H*t-.1
            v=s*W*(1-t)
            q.tube((-.35,v,z),(L*(1-t)+.1,v*(.16+.84*t),z),.19,'Weathered oak',.17,6)
        q.vertical(-.2,s*W,-1.,.5,.2,'Weathered oak',n=6)
        q.vertical(L*.55,s*(W*.62),-1.,.42,.18,'Weathered oak',n=6)
    q.face([(-.1,-W*.9,-.2),(-.1,0,H*.93),(-.1,W*.9,-.2)],'Between logs')
    q.tube((-.6,0,H+.12),(L+.35,0,-.18),.24,'Weathered oak',.2,7)
    # An iron rail on the ridge takes the blows.
    q.tube((-.5,0,H+.36),(L+.2,0,.06),.07,'Shadow',n=4)
    q.vertical(-.45,0,-1.,H+.2,.22,'Weathered oak',n=6)

def bridge_at(u,v):
    """A place in the frame of the bridge, in the frame of the camera."""
    return tx+u*cos(angle)-v*sin(angle),td+u*sin(angle)+v*cos(angle)

def veteran(q,tone,r):
    """A pedal boat dressed up as an old motor car, on two floats."""
    for s in (-1,1):
        q.block(-.2,s*.72,.05,3.4,.52,.42,'Boat white')
        q.tube((1.5,s*.72,.05),(2.15,s*.72,.14),.26,'Boat white',.08,6)
    def ring(u,w,low,top):
        return [(u,-w,low),(u,w,low),(u,w,.6*top+.4*low),(u,.62*w,top),(u,-.62*w,top),(u,-w,.6*top+.4*low)]
    rows=[ring(*v) for v in ((-1.75,.5,.4,.95),(-1.5,.72,.28,1.2),(.3,.74,.28,1.2),(.5,.62,.28,1.24),(1.35,.44,.3,1.12))]
    q.strip(rows,tone,True)
    q.face(rows[0][::-1],tone)
    q.face(rows[-1],'Gilt finial')
    q.face([(1.36,-.33,.4),(1.36,.33,.4),(1.36,.33,1.02),(1.36,-.33,1.02)],'Shadow')
    q.face([(-1.3,-.6,1.214),(.2,-.6,1.214),(.2,.6,1.214),(-1.3,.6,1.214)],'Shadow')
    q.block(-1.2,0,1.36,.2,1.2,.44,'8a4a2c')
    for v in (-.32,.32):
        guest(q,-.8,v,.92,0.,r=r,arms=True)
        q.tube((1.32,v*1.6,.98),(1.52,v*1.6,.98),.15,'Gilt finial',.17,7)
        q.tube((1.52,v*1.6,.98),(1.54,v*1.6,.98),.14,'Gas mantle',n=7)
    q.pipe([(.36,-.6,1.2),(.24,-.6,1.78),(.24,.6,1.78),(.36,.6,1.2)],.035,'Gilt finial',4)
    for u in (-1.25,1.02):
        for s in (-1,1):
            q.tube((u,s*.78,.5),(u,s*.95,.5),.43,'Rubber',n=10)
            q.tube((u,s*.95,.5),(u,s*.97,.5),.3,'Boat white',n=8)
            fender=[(u+.53*cos(g),.5+.53*sin(g)) for g in (pi*(.06+.88*i/5) for i in range(6))]
            q.strip([[(p,s*.7,z) for p,z in fender],[(p,s*1.,z) for p,z in fender]][::s],tone)
        q.block(-.1,.9*(1 if u>0 else -1),.42,1.5,.24,.06,tone)
    q.tube((-1.78,0,.85),(-1.92,0,.85),.38,'Rubber',n=10)
    q.tube((-1.92,0,.85),(-1.94,0,.85),.25,'Boat white',n=8)

def pedal_swan(q,tone,r):
    spindle(q,[(-1.8,0,.55,.1,.2),(-1.5,0,.42,.5,.36),(-.6,0,.26,.8,.44),(.5,0,.26,.76,.44),(1.2,0,.32,.46,.38),(1.6,0,.42,.14,.2)],tone,8)
    q.face([(-1.05,-.5,.66),(.45,-.5,.66),(.45,.5,.66),(-1.05,.5,.66)],'3f7a8c')
    for s in (-1,1):
        q.face([(-1.75,s*.42,1.02),(-1.3,s*.66,.5),(.6,s*.76,.5),(.7,s*.72,.72),(-.2,s*.86,1.12)][::s],tone)
        q.face([(-1.75,s*.38,1.02),(-1.3,s*.58,.5),(.6,s*.68,.5),(.7,s*.66,.72),(-.2,s*.78,1.12)][::-s],tone)
        guest(q,-.35,s*.32,.62,0.,r=r,arms=True)
    q.pipe([(1.15,0,.5),(1.62,0,.98),(1.52,0,1.5),(1.4,0,1.92),(1.62,0,2.2)],.17,tone,6)
    spindle(q,[(1.46,0,2.16,.1,.12),(1.68,0,2.24,.17,.17),(1.86,0,2.2,.1,.1)],tone,6)
    q.tube((1.84,0,2.2),(2.18,0,2.08),.09,'d9702c',.03,5)

def rowing_eight(q,r):
    """A racing eight with its cox, all blades covered."""
    L,B=17.4,.62
    planked(q,[(t*L,B/2*max(.05,1-abs(2*t)**2.6)) for t in (-.5,-.42,-.28,-.1,.1,.28,.42,.5)],
            [(.5,-.12,'Boat white'),(.9,.08,'Boat white'),(1.,.26,'Bright timber'),(.9,.26,'Bright timber'),(.9,.2,'')],.2,'Bright timber')
    for i in range(8):
        u=-4.6+1.28*i
        s=(-1)**i
        guest(q,u,0,.26,pi,1.7,r,coat='fbf7ec')
        q.tube((u-.35,-s*.1,.72),(u-.5,s*3.4,.02),.03,'Bright timber',n=3)
        q.block(u-.5,s*3.6,.03,.2,.5,.04,'c9302c')
        for v in (-1,1):
            q.sleeve((u,v*.18,.8),(u-.36,s*(.1+.12*(v==s)),.72),.05,skins[0],.04,3)
    guest(q,-5.8,0,.24,0.,1.5,r,coat='2b4f8c')

def punt(q,tone,r,anglers=2):
    """A flat, square-ended river boat with anglers in it."""
    L,B=5.2,1.5
    planked(q,[(-2.6,.5),(-1.9,.72),(0.,.75),(1.7,.66),(2.6,.42)],
            [(.8,-.12,tone),(.96,.12,tone),(1.,lambda u:.42+.05*u*u*.4,'Bright timber'),(.9,lambda u:.42+.05*u*u*.4,'Bright timber'),
                    (.86,.1,'')],.1,'Bright timber')
    for i,u in enumerate((-.9,1.)[:anglers]):
        q.block(u,0,.36,.3,1.25,.06,'Bright timber')
        g=(-1.9,-.9)[i]
        folk(q,u,0,.4,g,'sit',coat=('5c7345','6b6a4a')[i],hat=('4a5a38','8a6a45')[i],hands=((.3,-.06,.6),(.33,.08,.64)),r=r)
        c,s=cos(g),sin(g)
        rod=[(u+t*c,t*s,z) for t,z in ((.45,.95),(2.4,1.9),(4.,2.3))]
        q.pipe(rod,.03,'Rubber')
        q.tube(rod[-1],(u+5.2*c,5.2*s,-.02),.012,'fbf7ec',n=3)
        bloom(q,u+5.2*c,5.2*s,.05,.09,'c93f30')

def bird(q,x,d,turn,k=1.6):
    """A mute swan."""
    f=Plot(q,x,d,0.,turn,k)
    spindle(f,[(-.42,0,.24,.02,.02),(-.33,0,.17,.1,.07),(-.12,0,.12,.17,.14),(.1,0,.1,.155,.125),(.26,0,.12,.07,.08)],'fbf8f0',7)
    f.pipe([(.2,0,.14),(.31,0,.25),(.29,0,.41),(.275,0,.55),(.32,0,.63),(.39,0,.62)],.04,'fbf8f0',5)
    f.tube((.38,0,.625),(.51,0,.58),.034,'dc6c39',.008,5)

def duck(q,x,d,turn,drake,k=1.5):
    f=Plot(q,x,d,0.,turn,k)
    spindle(f,[(-.3,0,.12,.015,.015),(-.18,0,.07,.09,.07),(.03,0,.06,.105,.085),(.19,0,.075,.045,.055)],'b5a996' if drake else '6d5a45',6)
    f.tube((.14,0,.08),(.18,0,.23),.04,'2c6149' if drake else '5a4936',.05,5)
    f.tube((.18,0,.225),(.31,0,.2),.032,'e4ab3a',.018,4)

def gull(q,x,d,z,turn,k=1.25,flying=True):
    """A black-headed gull on stretched wings, or sitting."""
    f=Plot(q,x,d,z,turn,k)
    spindle(f,[(-.3,0,.02,.02,.02),(-.1,0,0,.08,.07),(.14,0,.02,.07,.07),(.26,0,.04,.04,.04)],'fbf8f0',5)
    f.tube((.2,0,.05),(.3,0,.06),.05,'5a4438',.035,5)
    f.tube((.3,0,.05),(.38,0,.03),.018,'c2452f',.006,3)
    if not flying:
        return
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.1,.05,.04),(.14,.36,.16),.2,.18,'fbf8f0'),((.14,.36,.16),(-.1,.78,.1),.18,.04,'aab2ba')):
            f.face([(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)][::s],m)

def penguin(q,x,d,z,turn):
    """One of the yellow penguins that glow on their beam below the museum."""
    f=Plot(q,x,d,z,turn,1.3)
    rounds(f,[(0,0,0,.17,.2),(0,0,.22,.23,.25),(0,0,.52,.19,.21),(.01,0,.68,.12,.13),(.02,0,.8,.14,.14),(.01,0,.94,.07,.07)],'Penguin',6)
    f.tube((.12,0,.79),(.28,0,.77),.045,'Penguin',.01,4)
    for s in (-1,1):
        f.face([(.02,s*.2,.62),(-.08,s*.24,.56),(-.02,s*.33,.24),(.08,s*.27,.32)][::s],'Penguin')

def bread_steps():
    """Broad steps in the wall of the lower walk, where the swans and the gulls are fed."""
    (x0,d0),(x1,d1)=walk[8],walk[9]
    long,a=hypot(x1-x0,d1-d0),atan2(d1-d0,x1-x0)
    at=frame(x0,d0,0,a)
    place=lambda u,v:(x0+u*cos(a)-v*sin(a),d0+u*sin(a)+v*cos(a))
    foot,brink=level-.35,lower_level+.049
    tread=lambda j:brink-.13*(j+1)
    for j in range(6):
        v,z=.36+.32*j,tread(j)
        block(at,long/2,v,(z-.04+foot)/2,long-.02,.32,z-.04-foot,'Vltava ashlar')
        block(at,long/2,v+.008,z-.02,long-.01,.336,.044,rim)
    for u in (-.15,long+.15):
        for v0,v1,z in ((.12,1.2,brink+.004),(1.2,2.36,brink-.39)):
            block(at,u,(v0+v1)/2,(z-.07+foot)/2,.28,v1-v0,z-.07-foot,'Vltava ashlar')
            block(at,u,(v0+v1)/2,z-.035,.34,v1-v0+.05,.072,rim)
        lantern(at,u,2.1,brink-.39,1.24,0)
    orn.flush('Kampa • schody k labutím')
    b=city_parts()
    r=Random(48)
    out=a+pi/2
    for u,j,turn,h in ((.5,1,.3,1.75),(.95,1,-.4,1.75),(1.9,2,.1,1.75),(2.25,2,.5,1.2),(3.3,1,-.2,1.75),(3.7,1,.4,1.75),(4.7,2,0.,1.75),
            (5.2,1,-.5,1.75),(1.4,3,.3,1.75),(4.2,3,-.3,1.25)):
        x,d=place(u,.3+.32*j)
        folk(ground_at(b,x,d,tread(j)),0,0,.02,out+turn,'ground',h,r=r)
    # Bread for the birds, thrown from the lowest steps.
    for u,j,turn,h in ((.7,4,.2,1.2),(1.1,4,-.1,1.75),(2.7,4,.1,1.3),(3.1,3,.3,1.75),(3.5,4,-.2,1.1),(5.,4,-.3,1.75)):
        x,d=place(u,.36+.32*j)
        folk(ground_at(b,x,d,tread(j)),0,0,0,out+turn,h=h,hands=((.34,-.12,.72),(.18,.13,.6)),r=r)
    for u,v,turn in ((1.6,-.9,.2),(4.1,-1.1,-.3),(4.5,-.8,.1)):
        x,d=place(u,v)
        folk(ground_at(b,x,d,lower_level+.038),0,0,0,out+turn,r=r)
    x,d=place(5.4,-1.3)
    hound(ground_at(b,x,d,lower_level+.038),0,0,0,out+.6,'d9c49b')
    for u,v,turn in ((.4,3.1,.2),(1.3,2.7,-.3),(1.9,3.6,.4),(2.6,2.8,.1),(3.3,3.4,-.5),(3.9,2.7,.2),(4.7,3.2,-.2),(2.3,4.6,.5),
            (3.7,4.7,-.1),(1.,4.4,.8),(5.4,4.,-.6),(6.2,3.1,-.9)):
        bird(afloat(b,*place(u,v)),0,0,out+pi+turn,r.uniform(1.5,1.75))
    for i,(u,v,turn) in enumerate(((.8,2.4,.3),(2.2,2.35,-.4),(3.1,2.4,.2),(4.4,2.4,.5),(1.7,3.05,.1),(5.1,2.7,-.2))):
        duck(afloat(b,*place(u,v)),0,0,out+pi+turn,i%2==0)
    for u,v,z,turn in ((1.2,3.4,1.5,.4),(2.7,2.9,2.3,-.7),(3.8,3.9,1.9,.9),(4.9,3.,3.,-.2),(2.,4.9,3.4,1.4)):
        x,d=place(u,v)
        gull(Plot(b,x,d,level,0.,near),0,0,z,out+pi+turn,1.4)
    for u,v,turn in ((.2,5.4,.4),(2.9,5.6,-1.),(4.6,5.5,1.9),(5.9,5.2,.7),(6.6,4.3,-.4)):
        gull(afloat(b,*place(u,v)),0,0,.1,out+pi+turn,1.4,False)
    b.draw('Kampa • u labutí',0,0,0)

def landing_stage():
    """The pontoon of the tour boats, with a ticket booth and a queue."""
    b=city_parts()
    r=Random(77)
    q=afloat(b,-3.9,-76.5,.05)
    q.block(0,0,.2,12.4,3.5,.9,'Steel')
    q.block(0,0,.69,12.7,3.8,.12,'Bright timber')
    for u in (-5.9,-2.,2.,5.9):
        for v,h in ((-2.05,1.5),(2.05,2.1)):
            q.vertical(u,v,-1.,h,.17,'River oak',n=6)
            q.vertical(u,v,h,h+.15,.2,'Boat white',.08,6)
    for h in (1.2,1.7):
        q.tube((-5.9,1.8,h),(5.9,1.8,h),.04,'Steel',n=3)
    # The booth under its little copper roof.
    q.block(-3.5,.75,1.85,2.3,1.6,2.2,'Boat white')
    q.block(-3.5,.75,1.05,2.36,1.66,.6,'Boat navy')
    q.face([(-4.4,-.07,1.6),(-2.6,-.07,1.6),(-2.6,-.07,2.7),(-4.4,-.07,2.7)],'Hatch pane')
    q.face([(-2.33,.2,1.6),(-2.33,1.3,1.6),(-2.33,1.3,2.7),(-2.33,.2,2.7)],'Hatch pane')
    q.block(-3.5,-.2,1.5,2.3,.4,.08,'Bright timber')
    frieze(q,-3.5,.75,[(2.95,3.,2.4),(3.1,3.,2.4),(4.2,.14,.14)],'Aged copper')
    for u,v,turn,h in ((-3.2,-.9,pi/2,1.75),(-1.5,.4,2.6,1.75),(-.9,.7,-1.9,1.75),(-.4,.2,2.9,1.2),(.4,.6,-1.4,1.75),(1.,.3,-1.8,1.75),
            (1.9,.7,-1.2,1.75),
                       (2.4,.2,2.8,1.3),(3.2,.5,-1.6,1.75),(3.7,-.4,-1.9,1.75),(4.7,.4,-1.3,1.75),(5.3,-.5,-2.2,1.75),
                       (-.2,-.9,-1.3,1.75),(1.5,-1.,-1.7,1.75)):
        folk(q,u,v,.75,turn,h=h,r=r)
    folk(q,-5.2,-1.,.75,-.6,coat='fbf7ec',legs='2a3648',hat='2b4f8c',hands=((.3,-.1,.7),(.05,.15,.5)),r=r)
    bicycle(q,4.4,1.2,.75,.1,'c93f30')
    hound(q,-1.7,-.8,.75,-.9,'8a5a35')
    oil_lamp(q,-5.4,1.2,.7,2.2)
    oil_lamp(q,5.6,1.3,.7,2.2)
    # The gangway comes down from the lower walk.
    start,end=(inland(walk,-76.6,.1),-76.6,lower_level+.05),(-5.7,-76.55,level+.315)
    for v in (-.42,.42):
        p,w=((x,d+v,z) for x,d,z in (start,end))
        b.tube(p,w,.035,'iron',n=4)
        b.tube((p[0],p[1],p[2]+.4),(w[0],w[1],w[2]+.4),.02,'iron',n=4)
        for t in (0.,.5,1.):
            c=[p[i]+(w[i]-p[i])*t for i in range(3)]
            b.vertical(*c,c[2]+.4,.018,'iron',n=3)
    b.face([(end[0],end[1]-.4,end[2]+.02),(end[0],end[1]+.4,end[2]+.02),(start[0],start[1]+.4,start[2]+.02),
            (start[0],start[1]-.4,start[2]+.02)],'Bright timber')
    b.draw('Vltava • přístaviště lodí',0,0,0)
    glow_at('Přístaviště',q,(-1.2,-1.6,3.4),15,.3,'ffb563',(.4,.4,.8))

def on_the_vltava():
    """What floats between Kampa and the far embankment."""
    def launched(name,build,x,d,turn,k,*rest):
        b=city_parts()
        q=afloat(b,x,d,turn,k)
        p=build(q,*rest)
        b.draw(name,0,0,0)
        return q,p
    r=Random(1357)
    b=city_parts()
    for u in piers[:6]:
        ice_breaker(b,u)
    b.draw('Karlův most • ledolamy',0,0,0)
    # The restaurant ship off the bend of the lower walk, bow towards the open river.
    b=city_parts()
    x,d,turn=-2.5,-69.1,.1
    q=afloat(b,x,d,turn)
    p=dining_ship(q,r,'Boat green',('Cloth red','Cloth cream'))
    for u,v in ((-8.6,3.9),(8.4,3.6)):
        w=q.where(u,v)
        dolphin(b,*w[:2])
        q.tube((u,v,2.1),(u-.6*(1 if u>0 else -1),2.2,1.5),.05,'Rubber',n=3)
    # Its gangway from the walk.
    start,end=(inland(walk,-71.9,.1),-71.9,lower_level+.05),(*q.where(-6.9,-2.7)[:2],level+.55)
    for v in (-.3,.3):
        b.tube((start[0],start[1]+v,start[2]),(end[0],end[1]+v,end[2]),.03,'iron',n=4)
        b.tube((start[0],start[1]+v,start[2]+.38),(end[0],end[1]+v,end[2]+.38),.018,'iron',n=4)
    b.face([(end[0],end[1]-.3,end[2]+.02),(end[0],end[1]+.3,end[2]+.02),(start[0],start[1]+.3,start[2]+.02),
            (start[0],start[1]-.3,start[2]+.02)],'Bright timber')
    b.draw('Vltava • restaurace na lodi',0,0,0)
    cloth('Vltava • vlajka restaurace',q,p,2.2,1.4,pi-.5,czech)
    glow_at('Restaurace',q,(-2.4,-3.4,6.6),24,.6,'ffb866',(-2.4,.3,3.4))
    # Another lies at the far embankment, below the houses.
    q,p=launched('Vltava • loď u nábřeží',dining_ship,21.1,-23.6,-.709,.9,r,'Boat navy',('Cloth cream','Cloth green'),30.,9)
    cloth('Vltava • vlajka lodi',q,p,2.2,1.4,pi-.3,of_prague)
    # Two boats of dark wood: one makes for the landing stage, the other sets out for the bridge.
    a=2.42
    q,p=launched('Vltava • výletní loďka',tour_boat,4.7,-85.2,a,1.05,r,'Cloth red','Cloth cream')
    cloth('Vltava • vlajka loďky',q,p,1.5,.95,.35,czech)
    wash('Vltava • brázda loďky',4.7,-85.2,a,6.,1.25,34,.75,.8,.55,1.5)
    a=.52
    q,p=launched('Vltava • výletní loď',tour_boat,-2.6,-146.2,a,1.12,r,'Cloth green','Cloth cream')
    cloth('Vltava • vlajka lodě',q,p,1.5,.95,pi+.25,czech)
    wash('Vltava • brázda lodě',-2.6,-146.2,a,6.7,1.4,44,.9,.85,.6,1.3)
    glow_at('Loď',q,(-.4,0,2.35),10,.5,'ffb866')
    wash('Vltava • brázda parníku',5.6,-45.6,-.74,8.8,1.46,40,.95,.8,.45,1.6)
    # Pedal boats dressed as motor cars and swans, two of the cars at the hire stage.
    for x,d,turn,tone in ((3.7,-91.,2.35,'c23a2b'),(-4.7,-118.4,-.5,'e8b23a'),(6.4,-109.2,-1.5,'2c6096'),(4.8,-108.8,-1.35,'3f8068')):
        launched('Vltava • šlapadlo veterán',veteran,x,d,turn,1.1,tone,r)
    for x,d,turn,tone in ((-.4,-107.4,.85,'f6f3ea'),(-1.6,-59.3,2.5,'f6f3ea')):
        launched('Vltava • šlapadlo labuť',pedal_swan,x,d,turn,1.05,tone,r)
    launched('Vltava • osmiveslice',rowing_eight,22.6,-38.8,2.86,.95,r)
    wash('Vltava • brázda osmy',22.6,-38.8,2.86,6.6,.3,14,.4,1.,.4)
    launched('Vltava • rybáři',punt,14.6,-150.6,.5,1.1,'2f5b49',r)
    # Rowing boats under the wall of the right bank.
    b=city_parts()
    for i,d in enumerate((-117.6,-121.4,-125.2,-129.6)):
        x=inland(opposite,d,-1.05)
        part=city_parts()
        hull(part,2.05,.66,-.08,.2,('9c3f2c','f0ead8','2f6f8c','3f6f58')[i],'8a6442',.08)
        for u in (-.5,0.,.45):
            part.block(u,0,.17,.16,.56,.04,'a97a4f')
        f=Plot(b,x,d,level,-1.39+.09*(-1)**i)
        for m,k in part.slots.items():
            f.add(part.vs,[w for w,j in zip(part.fs,part.ids) if j==k],m)
        b.tube((*f.where(.95,0)[:2],level+.25),(inland(opposite,d-1.5,-.25),d-1.5,east_level-.2),.014,'Rubber',n=3)
    # The yellow penguins on their beam, and a few gulls that do not mind them.
    (x0,d0),(x1,d1)=(-9.25,-97.7),(-11.95,-105.2)
    turn=atan2(d1-d0,x1-x0)
    b.tube((x0,d0,level+.12),(x1,d1,level+.12),.13,'River oak',n=6)
    for i in range(5):
        t=i/4
        b.vertical(x0+(x1-x0)*t,d0+(d1-d0)*t,level-.4,level+.22,.1,'River oak',n=6)
    for i in range(10):
        t=(i+.7)/10.6
        penguin(ground_at(b,x0+(x1-x0)*t,d0+(d1-d0)*t,level+.24),0,0,0,turn+pi/2)
    for x,d,turn in ((-3.4,-131.4,.5),(-2.3,-133.2,2.8),(8.2,-139.6,1.9),(10.,-141.2,2.3),(9.1,-142.6,1.6)):
        bird(afloat(b,x,d),0,0,turn,1.65)
    for i,(x,d,turn) in enumerate(((5.9,-96.8,.6),(6.4,-97.6,.9),(5.5,-98.,.4),(-6.6,-111.8,2.),(-7.3,-112.6,1.7),(12.8,-138.4,.2),(13.5,-139.2,.5))):
        duck(afloat(b,x,d),0,0,turn,i%2==0)
    for x,d,z,turn in ((-1.4,-63.4,3.4,.6),(1.6,-72.6,2.6,2.4),(5.4,-86.4,2.2,.3),(-3.1,-101.6,2.8,2.7)):
        gull(Plot(b,x,d,level,0.,near),0,0,z,turn,1.4)
    b.draw('Vltava • ptáci a loďky',0,0,0)

def carousel(b,x,d,z,r):
    """An old merry-go-round with wooden horses under a striped roof."""
    q=ground_at(b,x,d,z,.2)
    lathe(q,0,0,[(-.1,4.5),(.36,4.5),(.36,4.36),(.42,4.3)],'Cloth red',20)
    lathe(q,0,0,[(.42,4.2),(.45,4.2)],'Bright timber',20)
    lathe(q,0,0,[(.45,1.15),(1.1,1.15),(1.1,1.),(3.7,1.)],'Cloth cream',10)
    lathe(q,0,0,[(1.35,1.05),(2.9,1.05)],'Hatch pane',10,caps=False)
    n=16
    at=lambda i,w,h:(w*cos(2*pi*i/n),w*sin(2*pi*i/n),h)
    for i in range(n):
        m=('Cloth red','Cloth cream')[i%2]
        for (w0,h0),(w1,h1) in zip(((4.95,3.95),(2.7,5.),(1.1,5.7)),((2.7,5.),(1.1,5.7),(.12,6.7))):
            q.face([at(i,w0,h0),at(i+1,w0,h0),at(i+1,w1,h1),at(i,w1,h1)],m)
        q.face([at(i,4.95,3.95),at(i,4.98,3.42),at(i+.5,4.98,3.2),at(i+1,4.98,3.42),at(i+1,4.95,3.95)],('Cloth cream','Cloth red')[i%2])
        q.face([at(i,4.9,3.9),at(i,1.,3.75),at(i+1,1.,3.75),at(i+1,4.9,3.9)],'Hatch pane')
        spark(q,*at(i,5.02,3.98),.15)
        spark(q,*at(i+.5,4.4,3.72),.12)
    lathe(q,0,0,[(6.6,.1),(6.8,.24),(7.05,.22),(7.3,.04)],'Gilt finial',7)
    for i in range(9):
        a=2*pi*i/9+.12
        w=3.3 if i%2 else 2.35
        u,v,lift=w*cos(a),w*sin(a),.25*sin(2.4*i)
        q.vertical(u,v,.45,3.8,.05,'Gilt finial',n=4)
        f=Plot(q,u,v,.18+lift,a+pi/2,.86)
        coat=('fbf7ec','8a5a35','3b302c','d9c49b','a69e96')[i%5]
        spindle(f,[(-.78,0,1.5,.08,.1),(-.62,0,1.5,.27,.32),(0,0,1.44,.24,.28),(.5,0,1.5,.26,.33),(.72,0,1.66,.14,.22)],coat,6)
        f.tube((.6,0,1.62),(.98,0,2.24),.2,coat,.13,5)
        f.tube((.93,0,2.26),(1.36,0,1.98),.14,coat,.08,5)
        for s in (-1,1):
            f.pipe([(.55,s*.14,1.4),(.86,s*.14,1.05),(.72,s*.14,.72)],.07,coat,4)
            f.pipe([(-.55,s*.14,1.4),(-.72,s*.14,1.),(-1.,s*.14,.72)],.07,coat,4)
        f.tube((-.74,0,1.56),(-1.05,0,.98),.07,'4a3d33',.03,4)
        f.block(-.02,0,1.76,.5,.44,.1,('c93f30','2c6096','3f8068')[i%3])
        if i%4!=3:
            folk(f,-.02,0,1.8,0.,'ride',1.3 if i%3 else 1.75,r=r,hands=((.3,-.05,.5),(.3,.05,.5)))
    for a,h in ((-.6,1.75),(-1.1,1.75),(-1.25,1.2),(-1.7,1.75),(-2.1,1.75),(-2.2,1.25),(-2.9,1.75),(.1,1.75)):
        folk(q,5.9*cos(a),5.9*sin(a),.09,a+pi+r.uniform(-.3,.3),h=h,r=r)

def playground(b,x,d,z,r):
    """Swings, a slide with its tower, a sandpit and a climbing frame."""
    q=ground_at(b,x,d,z,-.12)
    # The swings.
    for u in (-6.4,-2.2):
        for v in (-.9,.9):
            q.tube((u,v,0),(u,0,2.6),.07,'c93f30',n=4)
    q.tube((-6.5,0,2.6),(-2.1,0,2.6),.08,'c93f30',n=4)
    for u,t in ((-5.2,.34),(-3.3,-.2)):
        p=(2.1*sin(t),2.6-2.1*cos(t))
        for s in (-.24,.24):
            q.tube((u+s,0,2.6),(u+s,p[0],p[1]),.02,'Steel',n=3)
        q.block(u,p[0],p[1],.56,.28,.06,'Shadow')
        folk(q,u,p[0],p[1]+.03,-pi/2,'sit',1.25,hands=((.05,-.22,.95),(.05,.22,.95)),r=r)
    folk(q,-5.2,1.6,.0,-pi/2,hands=((.35,-.1,.7),(.35,.1,.7)),r=r)
    # The tower with its slide.
    for u in (.2,1.8):
        for v in (-.8,.8):
            q.vertical(u,v,0,2.7,.08,'Bright timber',n=4)
    q.block(1.,0,1.45,1.8,1.8,.1,'Bright timber')
    frieze(q,1.,0,[(2.65,2.2,2.2),(2.75,2.2,2.2),(3.6,.1,.1)],'2c6096')
    chute=[(1.9,1.5),(2.5,1.35),(3.7,.45),(4.4,.25)]
    q.strip([[(u,s*.36,h) for u,h in chute] for s in (-1,1)],'e6ae3a')
    for s in (-1,1):
        q.strip([[(u,s*.36,h) for u,h in chute],[(u,s*.4,h+.22) for u,h in chute]][::s],'c93f30')
    q.tube((.1,-.3,0),(.1,-.3,1.5),.04,'Steel',n=3)
    for h in (.4,.8,1.2):
        q.block(-.02,0,h,.1,1.,.07,'Bright timber')
    folk(q,1.2,.1,1.5,0.,h=1.15,r=r)
    folk(q,2.9,0,1.08,-.1,'ground',1.15,r=r)
    # The sandpit.
    lathe(q,-.6,-4.,[(-.05,1.95),(.24,1.95),(.24,1.75),(.1,1.72)],'Bright timber',10)
    lathe(q,-.6,-4.,[(.11,1.7),(.16,.9),(.34,.2)],'e8d3a4',10)
    for u,v,t in ((-1.5,-3.6,-.4),(-.2,-4.7,1.4),(.4,-3.5,-2.4)):
        folk(q,u,v,.2,t,'ground',1.05,r=r)
    # A dome to climb on.
    for i in range(6):
        a=pi*i/6
        arc=[(5.6+1.7*cos(a)*cos(t),-3.2+1.7*sin(a)*cos(t),1.7*sin(t)) for t in (pi*j/6 for j in range(7))]
        q.pipe(arc,.045,'3f8068',3)
    for h in (.85,1.45):
        w=sqrt(1.7**2-h*h)
        q.pipe([(5.6+w*cos(pi*j/5),-3.2+w*sin(pi*j/5),h) for j in range(11)],.04,'3f8068',3)
    folk(q,5.5,-3.3,1.72,-1.3,'sit',1.2,r=r)
    folk(q,4.3,-4.3,.55,.8,h=1.15,hands=((.24,-.12,.95),(.24,.12,.85)),r=r)
    for u,v,t in ((-7.6,-2.4,.3),(2.6,-2.,-2.2),(6.9,-1.,-2.5)):
        folk(q,u,v,0,t,r=r)

def stall(b,x,d,z,turn,awning,r):
    """A market stall. Its counter looks along -d."""
    q=ground_at(b,x,d,z,turn)
    q.block(0,0,.55,3.,1.5,1.1,'Bright timber')
    q.block(0,-.1,1.13,3.2,1.8,.08,'Boat white')
    q.block(0,.72,1.8,3.,.06,1.3,'Hatch pane')
    for s in (-1,1):
        q.vertical(s*1.45,-.8,1.1,2.35,.05,'Boat white',n=4)
        q.vertical(s*1.45,.7,1.1,2.75,.05,'Boat white',n=4)
    for i in range(6):
        u0,u1=-1.65+.55*i,-1.1+.55*i
        m=awning[i%2]
        q.face([(u0,-1.25,2.2),(u1,-1.25,2.2),(u1,.85,2.85),(u0,.85,2.85)],m)
        q.face([(u0,-1.25,1.95),(u1,-1.25,1.95),(u1,-1.25,2.2),(u0,-1.25,2.2)],m)
        spark(q,.5*(u0+u1),-1.2,1.95,.11)
        bloom(q,.5*(u0+u1),-.3+.3*(i%2),1.28,.17,('d9a45c','c93f30','e6ae3a','8a5a3c')[i%4])
    folk(q,.3,.35,.25,-pi/2,coat='fbf7ec',r=r)
    for u,v,t,h in ((-.8,-1.7,pi/2,1.75),(.5,-1.9,pi/2+.2,1.75),(.9,-2.1,pi/2,1.2)):
        folk(q,u,v,0,t,h=h,r=r)

def long_table(q,r,umbrella=None,seats=.75):
    q.block(0,0,.76,2.3,.62,.07,'Bright timber')
    for v in (-.72,.72):
        q.block(0,v,.45,2.3,.3,.06,'Bright timber')
        for u in (-.85,-.28,.28,.85):
            if r.random()<seats:
                guest(q,u,v,.48,(-pi/2 if v>0 else pi/2)+r.uniform(-.4,.4),r=r)
    q.block(0,0,.37,1.7,.9,.08,'River oak')
    q.block(0,0,.55,1.5,.08,.36,'River oak')
    for u in (-.7,.1,.6):
        q.vertical(u,.12,.8,.99,.06,'e9b04a',n=5)
    if umbrella:
        shade_of(q,0,0,.76,1.75,2.4,umbrella)

def river_garden():
    """A beer garden on the lower walk, with its bulbs strung between posts under the wall."""
    b=city_parts()
    r=Random(1516)
    z=lower_level
    q=ground_at(b,-13.75,-82.3,z,.16)
    q.block(0,0,1.25,4.6,2.4,2.5,'Boat green')
    q.face([(-1.9,-1.215,1.1),(1.9,-1.215,1.1),(1.9,-1.215,2.2),(-1.9,-1.215,2.2)],'Hatch pane')
    q.block(0,-1.45,1.05,4.4,.6,.08,'Bright timber')
    for i in range(8):
        u0,u1=-2.4+.6*i,-1.8+.6*i
        q.face([(u0,-2.6,2.25),(u1,-2.6,2.25),(u1,-1.21,2.6),(u0,-1.21,2.6)],('Cloth red','Cloth cream')[i%2])
        q.face([(u0,-2.6,2.),(u1,-2.6,2.),(u1,-2.6,2.25),(u0,-2.6,2.25)],('Cloth red','Cloth cream')[i%2])
    q.block(0,0,2.56,4.9,2.7,.12,'Bright timber')
    for u,v,t in ((-1.3,-2.,pi/2),(-.6,-2.2,pi/2+.3),(.7,-2.,pi/2-.2),(1.6,-2.3,2.2)):
        folk(q,u,v,0,t,r=r)
    for i,(x,d,t) in enumerate(((-11.5,-85.1,.1),(-13.7,-86.1,-.06),(-11.7,-87.6,.05),(-14.1,-88.8,.12),(-12.2,-90.2,-.1))):
        long_table(ground_at(b,x,d,z,t),r,(('Cloth cream','Cloth red'),None,('Cloth cream','Cloth cream'))[i%3])
    folk(ground_at(b,-12.6,-86.6,z,-1.2),0,0,0,0.,coat='fbf7ec',legs='2a3648',hands=((.3,-.12,.62),(.3,.12,.62)),r=r)
    tops=[]
    for x,d in ((-10.7,-83.9),(-10.9,-87.4),(-11.6,-91.4),(-15.1,-84.2),(-15.6,-88.2),(-16.2,-91.8)):
        f=ground_at(b,x,d,z)
        f.vertical(0,0,-.1,4.6,.07,'River oak',.05,5)
        tops.append((x,d,z+4.5*near))
    f=Plot(b,0,0,0,0,near)
    for i,j in ((0,3),(1,4),(2,5),(0,1),(1,2),(3,1),(4,2)):
        garland(f,*[tuple(v/near for v in tops[e]) for e in (i,j)],.6,10,.14)
    b.draw('Kampa • zahrádka u řeky',0,0,0)
    glow_at('Zahrádka',ground_at(b,-12.6,-88.6,z),(0,0,4.4),18,.4,'ffb866')

def balloons(b,x,d,z,turn,r):
    """Somebody who sells balloons, and a child who has just been given one."""
    q=ground_at(b,x,d,z,turn)
    folk(q,0,0,0,0.,coat='fbf7ec',hands=((.12,-.06,.72),(.2,.14,.6)),r=r)
    for i in range(15):
        a=2.399*i
        w=.17*sqrt(i+.5)
        u,v,h=.2+w*cos(a),-.1+w*sin(a),3.3-.32*w*w+.35*(i%3)
        bloom(q,u,v,h,.24,('c93f30','e6ae3a','2c6096','3f8068','dd8f9c')[i%5])
        if i%3==0:
            q.tube((.2,-.1,1.25),(u,v,h-.2),.012,'Boat white',n=3)
    folk(q,1.1,.2,0,pi,h=1.15,hands=((.1,-.1,.9),(.02,.14,.55)),r=r)
    bloom(q,1.,.1,2.1,.2,'c93f30')
    q.tube((1.,.1,1.05),(1.,.1,1.95),.012,'Boat white',n=3)
    folk(q,1.5,-.3,0,2.8,r=r)

def musicians(b,x,d,z,turn,r):
    """Double bass, violin and accordion, a hat on the paving and people who stop to listen."""
    q=ground_at(b,x,d,z,turn)
    for i,u in enumerate((-1.1,0.,1.1)):
        folk(q,u,0,0,-pi/2+r.uniform(-.2,.2),coat=('25272c','37476a','473d3a')[i],legs='25272c',hat=('25272c',None,'5d4637')[i],
             hands=(((.2,-.12,.62),(.24,.12,.7)),((.2,-.2,.72),(.22,.14,.82)),((.22,-.2,.62),(.22,.2,.62)))[i],r=r)
    f=Plot(q,-1.3,-.34,0,0.)
    rounds(f,[(0,0,.12,.24,.12),(0,0,.45,.34,.15),(0,0,.75,.24,.12),(0,0,1.05,.27,.13),(0,0,1.28,.1,.08)],'8a4a2c',7)
    f.tube((0,0,1.2),(0,.1,1.95),.05,'Shadow',n=4)
    q.tube((-.3,-.35,1.4),(.25,-.25,1.35),.06,'8a4a2c',.1,4)
    q.block(1.1,-.36,1.15,.6,.3,.42,'c93f30')
    lathe(q,.1,-1.5,[(0,.2),(.12,.18)],'25272c',7)
    for i in range(9):
        a=-pi/2+(i-4)*.36
        folk(q,(3.2+.5*(i%2))*cos(a),(3.2+.5*(i%2))*sin(a),0,a+pi+r.uniform(-.2,.2),h=1.75 if i%4 else 1.2,r=r)

def easel(b,x,d,z,turn,r,paints=True):
    """A painter of river views, with finished pictures leaning beside the easel."""
    q=ground_at(b,x,d,z,turn)
    for u,v in ((-.45,-.3),(.45,-.3),(0,.55)):
        q.tube((u,v,0),(u*.2,0,2.),.035,'Bright timber',n=3)
    q.block(0,-.12,1.35,1.2,.05,.85,'Boat white')
    q.face([(-.52,-.15,1.),(.52,-.15,1.),(.52,-.15,1.7),(-.52,-.15,1.7)],'86acc2')
    q.face([(-.52,-.16,1.),(.52,-.16,1.),(.52,-.16,1.25),(.1,-.16,1.42),(-.52,-.16,1.3)],'c8553a')
    if paints:
        folk(q,.15,-1.1,.5,pi/2,'sit',coat='2c6096',hat='c93f30',hands=((.34,-.08,.75),(.2,.14,.55)),r=r)
        q.block(.15,-1.12,.24,.5,.45,.46,'Bright timber')
    for i,u in enumerate((1.4,2.2)):
        q.face([(u-.33,-.1,.05),(u+.33,-.1,.05),(u+.33,.12,.8),(u-.33,.12,.8)],('e6ae3a','3f8068')[i])
        q.face([(u-.27,-.1,.12),(u+.27,-.1,.12),(u+.27,.08,.7),(u-.27,.08,.7)],('5f6f92','f6efe1')[i])

# Blankets on the lawns: place, height, direction, people, the colours of the cloth and what lies beside it.
blankets=(
    (-34.6,-66.8,deck,.4,3,'c93f30','f6efe1','dog'),(-31.6,-69.6,deck,1.5,2,'2c6096','86acc2',''),(-27.2,-60.2,deck,.2,4,'e6ae3a','f6efe1','bike'),
    (-30.4,-54.2,deck,2.,3,'3f8068','f6efe1',''),(-23.6,-57.2,deck,.9,2,'dd8f9c','f6efe1',''),(-28.8,-121.8,deck,.5,4,'c93f30','f6efe1','bike'),
    (-28.9,-103.1,deck,1.2,3,'86acc2',None,'dog'),(-28.2,-114.4,deck,.3,3,'e6ae3a','c93f30',''),(-29.8,-127.4,deck,1.7,2,'2c6096','f6efe1','bike'),
    (-14.4,-94.4,lower_level,.6,3,'f6efe1','c93f30',''),(-18.3,-109.6,lower_level,.4,2,'c93f30','f6efe1','dog'),
    (-21.9,-127.8,lower_level,.9,2,'2c6096','f6efe1',''),
    (17.2,-111.2,east_level,.4,4,'2c6096','f6efe1','dog'),(20.6,-114.8,east_level,1.4,3,'c93f30','f6efe1',''),
    (23.1,-109.6,east_level,.2,3,'e6ae3a','f6efe1','bike'),
    (16.4,-98.4,east_level,.8,2,'dd8f9c','f6efe1',''),(27.6,-83.4,east_level,1.9,3,'3f8068','eadcbd',''),
    (19.8,-85.6,east_level,.6,3,'86acc2','f6efe1','bike'),
    (19.4,-121.4,east_level,1.1,2,'f6efe1','2c6096',''),(24.2,-131.2,east_level,.5,3,'c93f30','e6ae3a',''),
    (32.9,-112.8,east_level,.6,3,'e6ae3a','f6efe1','dog'),(35.8,-118.6,east_level,1.2,4,'2c6096','f6efe1','bike'),
    (35.6,-94.,east_level,.3,2,'c93f30','f6efe1',''),(31.6,-122.4,east_level,1.8,2,'f6efe1','3f8068',''))

def picnic(b,x,d,z,a,people,tone,trim,r,extra=''):
    q=ground_at(b,x,d,z,a)
    w,l=2.9+.5*(people>3),2.3
    q.face([(-w/2,-l/2,.09),(w/2,-l/2,.09),(w/2,l/2,.09),(-w/2,l/2,.09)],tone)
    if trim:
        q.face([(-.36*w,-.34*l,.125),(.36*w,-.34*l,.125),(.36*w,.34*l,.125),(-.36*w,.34*l,.125)],trim)
    for i in range(people):
        e=i*2*pi/people+r.uniform(-.3,.3)
        folk(q,1.25*cos(e),.95*sin(e),.13,e+pi+r.uniform(-.5,.5),'ground',1.25 if i==people-1 and people>2 else 1.75,r=r)
    q.block(.12,.1,.3,.5,.34,.28,'c98a45')
    q.vertical(-.3,.22,.13,.5,.06,'2f6b58',.03,5)
    if people>2:
        q.vertical(.5,-.3,.13,.44,.1,'Bulb',n=5)
        q.vertical(.5,-.3,.44,.5,.13,'Rubber',.04,5)
    if 'dog' in extra:
        hound(q,2.4,-.6,0,2.6,'d9c49b')
    if 'bike' in extra:
        bicycle(q,-3.1,.5,0,1.2,'2c6096')
        bicycle(q,-3.5,.1,0,1.35,'c93f30')

def on_the_lawns():
    """Who spends the evening on Kampa and on the opposite bank."""
    r=Random(1896)
    b=city_parts()
    carousel(b,-24.2,-93.6,deck,r)
    b.draw('Kampa • kolotoč',0,0,0)
    cloth('Kampa • praporek kolotoče',ground_at(b,-24.2,-93.6,deck),(0,0,8.9),1.9,1.1,-.4,of_prague)
    b=city_parts()
    ground_at(b,-24.2,-93.6,deck).vertical(0,0,7.2,9.,.05,'Gilt finial',n=4)
    playground(b,-27.6,-109.3,deck,r)
    for x,d,cloth_ in ((-24.8,-77.3,('Cloth red','Cloth cream')),(-22.9,-76.7,('Cloth green','Cloth cream')),(-21.,-76.1,('e6ae3a','Cloth cream'))):
        stall(b,x,d,deck,.3,cloth_,r)
    musicians(b,-17.6,-54.2,deck+.038,.5,r)
    balloons(b,-10.7,-68.6,lower_level+.038,-.7,r)
    balloons(b,-18.1,-60.2,deck+.038,-1.1,r)
    balloons(b,inland(opposite,-99.4,1.8),-99.4,east_level+.038,-2.2,r)
    for d,turn in ((-73.4,1.45),(-78.2,1.6)):
        easel(b,inland(garden,d,-2.7),d,deck+.038,turn,r,d<-75)
    easel(b,inland(opposite,-88.9,.95),-88.9,east_level+.038,-1.1,r)
    b.draw('Kampa • trhovci a muzikanti',0,0,0)

    b=city_parts()
    for x,d,z,a,n,tone,trim,extra in blankets:
        picnic(b,x,d,z,a,n,tone,trim,r,extra)
    for x,d,z,a in ((-32.9,-72.9,deck,.4),(-32.6,-105.4,deck,2.4),(-28.7,-124.2,deck,1.),(23.4,-112.6,east_level,.6),
            (29.4,-87.,east_level,2.8),(17.,-115.8,east_level,2.)):
        lying(ground_at(b,x,d,z,a),0,0,.03,0.,r)
    # Riders and runners on the promenades.
    for chain,z,d,offset,way,tone,coat in (
            (garden,deck,-69.4,-1.1,1,'c93f30','f6efe1'),(garden,deck,-98.2,-1.4,-1,'2c6096','e6ae3a'),
            (garden,deck,-113.8,-1.8,1,'3f8068','c93f30'),(garden,deck,-131.,-1.2,-1,'e6ae3a','2c6096'),
            (walk,lower_level,-101.2,-1.1,1,'2c6096','fbf7ec'),(walk,lower_level,-119.4,-1.5,-1,'c93f30','86acc2'),
            (walk,lower_level,-61.2,-1.3,1,'37476a','df7139'),
            (opposite,east_level,-97.4,1.1,1,'3f8068','f6efe1'),(opposite,east_level,-116.6,1.3,-1,'df7139','37476a'),
            (opposite,east_level,-134.4,1.5,1,'2c6096','e6ae3a')):
        x,w=inland(chain,d,offset),inland(chain,d+.5,offset)
        a=atan2(.5,w-x)
        bicycle(ground_at(b,x,d,z+.038,a if way>0 else a+pi),0,0,0,0.,tone,coat)
    for chain,z,d,offset,way in ((garden,deck,-88.6,-1.2,1),(garden,deck,-88.,-1.7,1),(walk,lower_level,-79.4,-1.6,-1),
            (walk,lower_level,-111.4,-1.2,1),(opposite,east_level,-105.8,1.5,-1),(opposite,east_level,-126.,1.4,1)):
        x,w=inland(chain,d,offset),inland(chain,d+.5,offset)
        a=atan2(.5,w-x)
        folk(ground_at(b,x,d,z+.038,a if way>0 else a+pi),0,0,0,0.,hands=((.22,-.13,.66),(.02,.14,.6)),r=r)
    # They lean on the rail and watch the boats.
    for chain,z,spots in ((garden,deck,(-56.4,-57.,-67.8,-80.6,-81.1,-91.8,-104.6,-105.2)),
            (walk,lower_level,(-59.6,-60.1,-69.4,-70.,-81.4,-82.,-84.2,-97.2,-97.8,-108.4,-116.4,-117.,-126.2)),
                          (opposite,east_level,(-79.4,-80.,-90.4,-95.6,-96.2,-109.6,-110.2,-111.,-119.8,-123.4,-124.,-132.6,-139.4))):
        side=-1 if chain is not opposite else 1
        for d in spots:
            x=inland(chain,d,side*.52)
            folk(ground_at(b,x,d,z+.038),0,0,0,r.uniform(-.5,.5)+(0. if side<0 else pi),h=r.choice((1.75,1.75,1.75,1.3)),
                    hands=((.26,-.13,.66),(.26,.13,.66)),r=r)
    # Rows of chairs before the bandstand, couples who dance on the gravel beside it.
    for j in range(3):
        for i in range(9):
            a=-pi/2+(i-4)*(.2-.02*j)
            w=4.7+.62*j
            x,d=mx+w*cos(a),md+w*sin(a)
            q=ground_at(b,x,d,east_level,a+pi)
            q.block(0,0,.42,.44,.44,.06,'Boat white')
            q.block(-.2,0,.66,.05,.44,.44,'Boat white')
            for s in (-1,1):
                q.vertical(0,s*.18,0,.4,.035,'Boat white',n=3)
            if r.random()<.82:
                folk(q,0,0,.46,r.uniform(-.15,.15),'sit',1.75 if r.random()<.85 else 1.3,r=r)
    for x,d in ((25.6,-103.6),(26.5,-105.2),(24.9,-105.6)):
        a=r.uniform(0,6.)
        q=ground_at(b,x,d,east_level,a)
        folk(q,-.22,0,0,0.,hands=((.32,-.1,.72),(.3,.32,.78)),r=r)
        folk(q,.24,0,0,pi,hands=((.3,-.32,.78),(.32,.1,.72)),r=r)
    # Children with a ball, somebody who throws a stick for the dog.
    for x,d,z,a,h in ((-27.6,-56.6,deck,.6,1.3),(-26.1,-55.5,deck,3.7,1.25),(-25.8,-57.3,deck,2.3,1.75),(-32.6,-122.8,deck,.2,1.75),
                      (16.1,-105.5,east_level,.5,1.3),(17.4,-104.7,east_level,3.6,1.2),(17.2,-106.3,east_level,2.1,1.3),
                      (28.4,-112.2,east_level,2.2,1.75),
                      (-25.1,-120.8,deck,1.1,1.75),(18.6,-126.4,east_level,.8,1.75),(-19.8,-118.6,lower_level,1.4,1.75)):
        folk(ground_at(b,x,d,z,a),0,0,0,0.,h=h,hands=((.3,-.1,.85),(.05,.15,.6)) if h>1.7 else None,r=r)
    bloom(ground_at(b,-26.8,-56.2,deck),0,0,.16,.17,'c93f30')
    bloom(ground_at(b,16.8,-105.2,east_level),0,0,.16,.17,'e6ae3a')
    for x,d,z,a,tone in ((-31.4,-123.4,deck,.4,'8a5a35'),(27.2,-113.4,east_level,2.2,'2b2723'),(-24.5,-122.,deck,2.6,'d9c49b'),
            (19.6,-127.2,east_level,.2,'8a5a35')):
        hound(ground_at(b,x,d,z,a),0,0,0,0.,tone)
    b.draw('Kampa • večer v parku',0,0,0)

# --- Trees, shrubs and the lawns ---
class Figure:
    """A number in a material, so that the plan of the lawns reads like plain arithmetic."""
    def __init__(self,tree,socket):
        self.tree,self.socket=tree,socket

    def do(self,op,*rest,clamp=False):
        n=self.tree.nodes.new('ShaderNodeMath')
        n.operation,n.use_clamp=op,clamp
        for slot,v in zip(n.inputs,(self,*rest)):
            if isinstance(v,Figure):
                self.tree.links.new(v.socket,slot)
            else:
                slot.default_value=v
        return Figure(self.tree,n.outputs[0])

    def __add__(self,v): return self.do('ADD',v)
    def __sub__(self,v): return self.do('SUBTRACT',v)
    def __mul__(self,v): return self.do('MULTIPLY',v)
    __radd__,__rmul__=__add__,__mul__
    def __rsub__(self,v): return self*-1.+v

    def below(self,edge,soft=.03):
        """1 below the edge, 0 above it, with a soft change of the given width."""
        return ((edge-self)*(1./soft)).do('ADD',.5,clamp=True)

    def above(self,edge,soft=.03):
        return 1.-self.below(edge,soft)


class Plan:
    """Draws on flat ground by the x and d of the camera's frame."""
    def __init__(self,name):
        self.tree=material(name).node_tree
        place=self.tree.nodes.new('ShaderNodeNewGeometry').outputs['Position']
        self.axes=[]
        for v in (xyz(1,0,0),xyz(0,1,0),xyz(0,0,1)):
            n=self.node('ShaderNodeVectorMath',place)
            n.operation='DOT_PRODUCT'
            n.inputs[1].default_value=v
            self.axes.append(Figure(self.tree,n.outputs['Value']))
        n=self.node('ShaderNodeCombineXYZ',*(a.socket for a in self.axes[:2]))
        self.flat=n.outputs[0]
        self.shader=self.tree.nodes['Principled BSDF']
        self.tone=self.shader.inputs['Base Color'].links[0].from_socket

    def node(self,kind,*sockets):
        n=self.tree.nodes.new(kind)
        for a,b in zip(sockets,n.inputs):
            self.tree.links.new(a,b)
        return n

    def noise(self,scale,detail=2.):
        n=self.tree.nodes.new('ShaderNodeTexNoise')
        self.tree.links.new(self.flat,n.inputs['Vector'])
        n.inputs['Scale'].default_value,n.inputs['Detail'].default_value=scale,detail
        return Figure(self.tree,n.outputs[0])

    def flowers(self,scale):
        """The distance to the nearest of many scattered points, and random figures of that point."""
        n=self.tree.nodes.new('ShaderNodeTexVoronoi')
        self.tree.links.new(self.flat,n.inputs['Vector'])
        n.inputs['Scale'].default_value=scale
        split=self.node('ShaderNodeSeparateColor',n.outputs['Color'])
        return Figure(self.tree,n.outputs['Distance']),[Figure(self.tree,s) for s in split.outputs]

    def course(self,figure,points):
        """A line through the given points, as one figure of another."""
        (a,b),(low,top)=((min(v),max(v)) for v in zip(*points))
        n=self.tree.nodes.new('ShaderNodeFloatCurve')
        line=n.mapping.curves[0].points
        for i,(u,v) in enumerate(sorted(points)):
            u,v=(u-a)/(b-a),(v-low)/(top-low)
            p=line[i] if i<2 else line.new(u,v)
            p.location=u,v
            p.handle_type='VECTOR'
        n.mapping.update()
        self.tree.links.new(((figure-a)*(1./(b-a))).socket,n.inputs['Value'])
        return Figure(self.tree,n.outputs[0])*(top-low)+low

    def paint(self,tone,share):
        n=self.node('ShaderNodeMixRGB',share.socket,self.tone)
        n.inputs[2].default_value=color(tone)
        self.tone=n.outputs[0]

    def finish(self):
        self.tree.links.new(self.tone,self.shader.inputs['Base Color'])


# Ground that is trodden or gravelled: middle, half its size and the tone.
yards=((*cafe,4.1,3.7,'c2b27c',.75),(-24.2,-93.6,3.3,2.9,'cbb88a',.9),(-27.4,-110.1,3.7,2.6,'cdb887',.6),(*bandstand,4.8,5.1,'c0b27b',.7),
       (-22.9,-77.5,3.1,1.5,'c6b482',.8),(-13.,-87.1,3.3,5.4,'d8c69e',1.),(*fountain,4.1,3.8,'a9b064',.6))

def paint_lawns():
    """Mown and long grass, drifts of flowers and trodden earth on the three lawns."""
    p=Plan('Kampa lawn')
    x,d,h=p.axes
    fine,broad=p.noise(3.1),p.noise(.24,3.)
    rough=(fine-.5)*.5
    upper,right=h.above(1.,.2),x.above(3.,1.)
    wave=lambda v:v.do('SINE')
    ring=lambda a,b,u,v:((x-a)*(x-a)*(1./u**2)+(d-b)*(d-b)*(1./v**2)).do('SQRT')
    # Left to flower where nobody sits, short round the clearings and the paths.
    swell=wave(x*.43+d*.27+.4)*.42+wave(x*.31+d*-.39+2.2)*.38+wave(x*.19+d*.13)*.2-.1
    for a,b,u,v in ((-27.6,-56.,5.6,5.4),(-28.9,-83.2,5.2,4.6),(-27.4,-108.8,5.4,6.),(-28.6,-126.,4.,4.6),(21.4,-106.4,6.6,8.4),
            (21.4,-84.8,5.6,5.),(22.4,-127.,5.,6.)):
        swell=swell.do('MINIMUM',(ring(a,b,u,v)-1.)*.6)
    long=(swell+(fine-.5)*.5).above(.05,.24)
    p.paint('a3b95f',broad.above(.54,.16)*.55)
    p.paint('6a8a3c',broad.below(.43,.14)*.6)
    p.paint('a2ba5f',wave((x*.42+d)*2.3).above(0.,.7)*p.noise(.17).above(.47,.1)*(1.-long)*.42)
    p.paint('b3a95d',long*(fine*.75+.1))
    p.paint('5f7c31',long*p.noise(5.6).below(.47,.1)*.62)
    for scale,share,size,where,tones in (
            (3.4,.4,.23,long,('fffaf0','ffd84d','fffaf0')),(2.5,.3,.21,long*right,('dd4a30','7f72c4','f6c83e')),
            (2.6,.3,.21,long*(1.-right),('d8412f','fff4e0','8f7cc8')),(3.7,.09,.2,1.-long,('fffaf0','ffe27a','fffaf0'))):
        away,(a,b,c)=p.flowers(scale)
        for k,tone in enumerate(tones):
            p.paint(tone,away.below(size,.1)*where*b.above(1.-share,.01)*a.above(k/3.,.01)*a.below((k+1)/3.,.01))
    # The grass beside the promenades is worn, as are the yards.
    for chain,width,side,where in ((garden,3.6,-1.,upper),(walk,3.1,-1.,(1.-upper)*(1.-right)),(opposite,3.3,1.,(1.-upper)*right)):
        line=sorted((b,a) for a,b in chain if -160.<b<-44.)
        off=((x-p.course(d,line))*side+rough*.6-width).do('ABSOLUTE')
        p.paint('b8a873',off.below(.24,.4)*where*.62*d.above(line[0][0],.5)*d.below(line[-1][0],.5))
    for a,b,u,v,tone,share in yards:
        near_=ring(a,b,u,v)+rough*.32
        p.paint(tone,near_.below(.98,.3)*share)
        p.paint('8f8657',near_.below(.94,.3)*fine.below(.45,.14)*share*.4)
    p.finish()


def sun_leaves(label,tones,power):
    """Foliage with a little light of its own, so that no crown near the viewer turns into a dark lump."""
    result=[foliage(label+' '+tone,tone) for tone in tones]
    for m,tone in zip(result,tones):
        shader=m.node_tree.nodes['Principled BSDF']
        shader.inputs['Emission Color'].default_value=color(tone)
        for frame_,phase in moments:
            gain=dict(day=.24,evening=.44,dawn=.31,night=.02,dusk=.09)[phase]
            key(shader.inputs['Emission Strength'],'default_value',power*gain,frame_)
    return result


# Middle of the crown, half its width and half its height as shares of the tree, boughs, leaves on
# each and their size, bark, then the tones from the shade up to the light.
kinds={
    'lípa':(.63,.255,.36,46,54,.030,'Bark',('3c5a22','4f7029','658434','809b3d','a0b34e')),
    'kaštan':(.60,.30,.36,52,52,.032,'Bark',('355426','47692a','5c7f32','74933b','8fa849')),
    'bříza':(.60,.185,.385,34,44,.026,'Birch bark',('5d7d33','7a993f','95ae4c','b3c161','c9cf7c')),
    'topol':(.55,.105,.455,44,44,.021,'Bark',('3f6029','56772f','6e8d38','87a045','a4b557')),
    'buk':(.60,.27,.36,46,52,.030,'Bark',('4b2730','65333a','7f4244','99564c','b0715a')),
    'vrba':(.62,.30,.36,42,36,.034,'Bark',('5f7a35','7a9443','94ab52','adbd66','c5cd7f')),
}
surface('Birch bark','ddd5c6',.7,texture=('6d655c',(5.,5.,22.),.003))

# Loose groups of two or three kinds, with clearings between them: kind, place and height.
treeline=(
    # The upper garden, from the bridge to the lower edge of the picture.
    ('topol',-39.5,-46.,deck,6.2),('topol',-40.8,-48.5,deck,5.6),('topol',-38.4,-49.2,deck,5.),
    ('lípa',-34.5,-60.,deck,4.6),('buk',-36.3,-62.4,deck,4.2),('bříza',-33.2,-63.2,deck,3.6),
    ('kaštan',-26.5,-66.5,deck,4.4),('kaštan',-22.8,-66.2,deck,4.),('kaštan',-28.2,-69.9,deck,4.2),
    ('lípa',-34.2,-76.,deck,4.8),('lípa',-35.8,-78.6,deck,4.6),('bříza',-32.7,-77.4,deck,3.5),
    ('kaštan',-33.2,-91.6,deck,4.6),('bříza',-32.2,-94.2,deck,3.5),
    ('lípa',-33.6,-113.4,deck,5.),('kaštan',-32.9,-116.6,deck,4.6),('buk',-35.,-109.4,deck,4.4),
    ('lípa',-31.8,-133.4,deck,5.2),
    # Along the lower walk.
    ('vrba',-12.7,-71.6,lower_level,4.5),
    ('bříza',-15.2,-97.5,lower_level,3.4),('bříza',-16.5,-99.6,lower_level,3.8),
    ('vrba',-23.6,-137.,lower_level,5.4),('bříza',-22.3,-131.8,lower_level,3.8),
    # The opposite bank.
    ('vrba',19.4,-82.4,east_level,4.6),('bříza',20.8,-80.7,east_level,3.6),
    ('topol',32.4,-74.,east_level,6.4),('topol',34.,-75.2,east_level,5.8),('topol',33.4,-77.2,east_level,5.2),
    ('kaštan',29.8,-93.6,east_level,4.6),('lípa',31.6,-95.4,east_level,4.4),('buk',30.8,-91.,east_level,4.),
    ('lípa',15.9,-91.4,east_level,4.2),('bříza',17.3,-92.8,east_level,3.3),
    ('kaštan',24.7,-121.4,east_level,4.6),('lípa',26.1,-123.4,east_level,4.2),('bříza',23.3,-123.2,east_level,3.4),
    ('lípa',25.6,-137.4,east_level,4.8),('kaštan',24.5,-139.8,east_level,4.4),
    # Beyond the edge of the first view, where the camera looks on the last pages.
    ('kaštan',36.4,-103.8,east_level,4.6),('lípa',38.3,-105.4,east_level,4.8),('bříza',35.5,-106.,east_level,3.5),
    ('lípa',33.6,-127.4,east_level,4.6),('buk',35.4,-129.2,east_level,4.3),('lípa',40.2,-89.2,east_level,4.4),
)
# Flowering shrubs that tie the groups to the ground: place, height and the tones of their blossom.
blossoms={'růže':('dc3d5c','ed7588','ffb199'),'šeřík':('9b7cc0','b99ad6','d9c3ea'),'bílá':('fff8e6','fdeed2','ffffff'),'zlatá':('f7bb36',
        'ffda61','ffe797')}
shrubbery=(
    (-38.9,-50.8,deck,.9,'bílá'),(-40.6,-50.4,deck,.8,None),(-33.8,-64.6,deck,.8,'růže'),(-35.6,-64.2,deck,.9,'šeřík'),
    (-28.9,-71.6,deck,.7,'bílá'),(-21.9,-67.7,deck,.6,'růže'),(-33.7,-79.4,deck,.9,'růže'),(-35.2,-80.6,deck,.8,'zlatá'),(-32.,-78.9,deck,.7,None),
    (-25.4,-105.6,deck,.8,'šeřík'),(-26.8,-105.2,deck,.7,'bílá'),(-31.9,-96.,deck,.8,'růže'),(-33.9,-93.4,deck,.8,'bílá'),
    (-33.9,-118.4,deck,.9,'růže'),(-31.7,-117.9,deck,.7,None),(-34.4,-111.2,deck,.8,'zlatá'),
    (-30.6,-134.6,deck,.9,'bílá'),(-20.2,-111.2,lower_level,.7,'růže'),(-20.9,-116.2,lower_level,.8,'růže'),(-21.9,-122.8,lower_level,.8,'bílá'),
    (-13.9,-73.,lower_level,.8,'růže'),(-12.1,-73.2,lower_level,.6,None),(-13.9,-79.2,lower_level,.8,'bílá'),(-14.2,-96.2,lower_level,.6,'šeřík'),
    (-17.6,-101.2,lower_level,.8,'růže'),(-19.2,-113.4,lower_level,.7,'bílá'),(-20.4,-119.8,lower_level,.8,'růže'),
    (-22.6,-125.4,lower_level,.7,'zlatá'),
    (-24.3,-139.,lower_level,.8,'bílá'),
    (18.4,-83.9,east_level,.8,'růže'),(20.4,-84.1,east_level,.7,None),(25.1,-78.6,east_level,.7,'zlatá'),
    (31.4,-76.2,east_level,.8,'bílá'),(35.4,-77.6,east_level,.8,'růže'),
    (29.6,-95.6,east_level,.8,'šeřík'),(32.6,-93.4,east_level,.8,None),(32.4,-97.4,east_level,.9,'růže'),
    (16.4,-93.8,east_level,.7,'růže'),(14.9,-92.6,east_level,.6,'bílá'),
    (24.9,-125.2,east_level,.9,'bílá'),(22.6,-121.6,east_level,.7,'růže'),(26.7,-125.,east_level,.7,'zlatá'),
    (25.4,-141.4,east_level,.9,'růže'),(27.2,-138.9,east_level,.8,'bílá'),
    (19.3,-129.4,east_level,.7,'šeřík'),(20.4,-130.9,east_level,.7,None),(37.2,-106.8,east_level,.8,'růže'),(34.9,-104.,east_level,.7,'bílá'),
    (32.6,-129.,east_level,.8,'zlatá'),(36.8,-128.,east_level,.8,'šeřík'),(38.8,-90.6,east_level,.8,'bílá'),
)


def near_tree(leaf,wood,x,d,z,h,kind,r):
    """A tree of many small leaves on boughs in a loose shell. Little grows inside, where no light reaches."""
    mid,wide,tall,boughs,per,size,bark,tones=kinds[kind]
    foot=Vector((x,d,z))
    root=xyz(x,d,z)
    toward=lambda v:xyz(v.x,v.y,v.z)
    span=TreeSpan(x,d,z,leaf)
    fork=foot+Vector((r.uniform(-.025,.025),r.uniform(-.025,.025),mid-.7*tall))*h
    wood.tube(foot-Vector((0,0,.05*h)),foot.lerp(fork,.12),.027*h,bark,.02*h,8)
    wood.tube(foot.lerp(fork,.12),fork,.02*h,bark,.015*h,7)
    for i in range(6):
        a=2.399*i+r.uniform(-.2,.2)
        end=foot+Vector((.66*wide*cos(a),.66*wide*sin(a),mid+tall*(.13*i-.36)))*h
        knee=fork.lerp(end,.5)+Vector((0,0,.02*h))
        wood.tube(fork,knee,.01*h,bark,.007*h,3)
        wood.tube(knee,end,.007*h,bark,.002*h,3)
    spin=r.uniform(0,6.)
    for i in range(boughs):
        t=1.-2.*(i+.5)/boughs
        if kind=='vrba':
            t=abs(t)**1.25
        a=2.399*i+spin
        out=sqrt(1.-t*t)*(1.-.22*max(0.,t))
        f=r.uniform(.72,1.)
        c=root+toward(Vector((wide*f*out*cos(a),wide*f*out*sin(a),mid+f*tall*t)))*h
        shades=(2,3,3,4,4) if t>.45 else (1,2,3,3,4) if t>-.1 else (0,1,1,2) if t>-.6 else (0,0,1)
        if kind=='vrba':
            # Long whips that hang from the dome almost to the grass.
            fall=r.uniform(.72,1.)*(mid+f*tall*t-.07)
            for j in range(per+26):
                s=(j+r.random())/(per+26)
                p=c+toward(Vector((.05*cos(a)*sin(pi*s)+r.uniform(-.022,.022),.05*sin(a)*sin(pi*s)+r.uniform(-.022,.022),-fall*s)))*h
                g=r.uniform(0,2.*pi)
                way=toward(Vector((.35*cos(g),.35*sin(g),-1.)))
                leaf.leaf(p,p+way*h*size*r.uniform(1.,1.5),.32*size*h,g+pi/2.,r.choice((1,2,3,3,4) if s<.6 else (0,1,2,3)),0.)
            continue
        for j in range(per):
            g=r.uniform(0,2.*pi)
            way=toward(Vector((cos(g),sin(g),r.uniform(-.8,1.05))))
            stem=c+way*h*r.uniform(.006,.05+.1*wide)
            tip=stem+way*h*size*r.uniform(.75,1.1)-Vector((0,0,.006*h))
            leaf.leaf(stem,tip,r.uniform(.4,.55)*size*h,g+pi/2.,r.choice(shades),h*.008)
        if kind=='kaštan' and t>-.35 and r.random()<.8:
            # The white candles stand upright on the outer twigs.
            p=c+toward(Vector((.05*cos(a),.05*sin(a),.02)))*h
            for e in range(3):
                side=toward(Vector((cos(e*pi/3.+spin),sin(e*pi/3.+spin),0.)))*.011*h
                leaf.face([p-side,p+side,p+Vector((0,0,.062*h))],len(tones))
    span.finish()


def near_trees():
    r=Random(1893)
    leaves={}
    for kind,row in kinds.items():
        palette=sun_leaves('Kampa '+kind,row[-1],.5)
        if kind=='kaštan':
            palette+=sun_leaves('Kampa svíce',('fbf3df',),.4)
        leaves[kind]=Batch(palette)
    wood=city_parts()
    for kind,x,d,z,h in treeline:
        near_tree(leaves[kind],wood,x,d,z,h,kind,r)
    wood.draw('Kampa • kmeny',0,0,0)
    tones=('4a6a2c','6a8a38','8aa649','a5b95c')
    colours=[c for row in blossoms.values() for c in row]
    bush=Batch(sun_leaves('Kampa keř',tones,.45)+sun_leaves('Kampa květ',colours,.3))
    toward=lambda v:xyz(v.x,v.y,v.z)
    for x,d,z,h,flower in shrubbery:
        span=TreeSpan(x,d,z,bush)
        root=xyz(x,d,z)
        n=300 if flower else 360
        for i in range(n):
            a,t=2.399*i,(i+.5)/n
            p=Vector((.95*sqrt(t)*cos(a),.72*sqrt(t)*sin(a),.98*sqrt(max(0.,1.-t))*r.uniform(.72,1.)))*h
            w=r.uniform(0,2.*pi)
            s=root+toward(p)
            way=toward(Vector((cos(w),sin(w),r.uniform(-.2,.9))))
            bush.leaf(s,s+way*.2*h,.07*h,w+pi/2.,min(3,max(0,int(4.*p.z/h+r.uniform(-1.2,.8)))),.02*h)
        if flower:
            first=len(tones)+colours.index(blossoms[flower][0])
            for i in range(120):
                a,t=2.399*i+1.,(i+.5)/120
                s=root+toward(Vector((.99*sqrt(t)*cos(a),.76*sqrt(t)*sin(a),1.02*sqrt(max(0.,1.-t))+.03))*h)
                w=r.uniform(0,2.*pi)
                side=toward(Vector((cos(w),sin(w),r.uniform(-.2,.3))))*.055*h
                rise_=toward(Vector((-.4*sin(w),.4*cos(w),1.)))*.05*h
                bush.face([s-side,s+rise_,s+side,s-rise_],first+r.randrange(3))
        span.finish()
    # Ivy and wild vine hang over the wall between the garden and the lower walk.
    chain=[(inland(garden,d,0.),d) for d in (-68.-1.2*i for i in range(72))]
    for (x,d),(u,v) in zip(chain,chain[1:]):
        thick=max(0.,sin(.41*d+1.)*.55+sin(.93*d)*.35+.18)
        n=round(125*thick)
        if not n:
            continue
        span=TreeSpan(x,d,lower_level,bush)
        line=Vector((u-x,v-d,0.)).normalized()
        out=Vector((-line.y,line.x,0.)) if line.y<0 else Vector((line.y,-line.x,0.))
        flat=toward(line)
        for i in range(n):
            t,drop=r.random(),r.random()**1.4*(.5+1.7*thick)*r.uniform(.6,1.1)
            p=toward(Vector((x+(u-x)*t,d+(v-d)*t,deck+.07-drop))+out*r.uniform(.265,.36))
            way=toward(out*r.uniform(.05,.6)+line*r.uniform(-.5,.5)-Vector((0,0,r.uniform(.6,1.))))
            bush.leaf(p,p+way*.17,.062,atan2(flat.y,flat.x)+r.uniform(-.6,.6),min(3,max(0,round(2.6-1.1*drop+r.uniform(-1.,.8)))),0.)
        span.finish()
    for kind,batch in leaves.items():
        batch.flush('Kampa • leaves • '+kind)['breeze']=.34
    bush.flush('Kampa • leaves • keře a břečťan')['breeze']=.3

# --- Summer on both lawns ---
group('12  •  Kampa • léto')
def sitter(b,x,d,z,a,tone,legs='3d4654',h=.7):
    """Someone on a bench, a chair or a thwart. z is the seat, a the direction they face."""
    folk(b,x,d,z,a,'sit',h,tone,legs)

def parasol(b,x,d,z,tone,seats=2):
    b.vertical(x,d,z,z+1.12,.022,'joinery',n=4)
    lathe(b,x,d,[(z+.88,.72),(z+.93,.73),(z+1.18,.04)],tone,8)
    b.vertical(x,d,z+.33,z+.37,.24,'white',n=8)
    for k in range(3):
        a=k*2.1+x
        u,v=x+.42*cos(a),d+.42*sin(a)
        b.block(u,v,z+.115,.19,.19,.23,'timber')
        b.block(u+.09*cos(a),v+.09*sin(a),z+.33,.17,.17,.05,'timber')
        if k<seats:
            sitter(b,u,v,z+.23,a+pi,('d8693a','efe3c4','5a7f96','8d3b34','6d8a5d')[int(7*x+k)%5])

b=city_parts()
fx,fd=fountain
lathe(b,fx,fd,[(deck,1.36),(deck+.3,1.36),(deck+.3,1.46),(deck+.38,1.46)],'stone',20)
lathe(b,fx,fd,[(deck+.381,1.3),(deck+.386,1.3)],'5d8fa6',20)
lathe(b,fx,fd,[(deck+.3,.24),(deck+.62,.15),(deck+.86,.13),(deck+.93,.62),(deck+1.02,.66)],'stone',14)
lathe(b,fx,fd,[(deck+1.,.1),(deck+1.4,.07),(deck+1.46,.27),(deck+1.52,.29)],'stone',12)
lathe(b,fx,fd,[(deck+1.5,.05),(deck+1.86,.035),(deck+2.02,.004)],'e6f2f5',7)
for i in range(7):
    # Thin arcs of water from the upper bowl to the basin.
    a=i*2*pi/7
    arc=[(fx+q*cos(a),fd+q*sin(a),deck+h) for q,h in ((.27,1.52),(.5,1.58),(.74,1.34),(.94,.86),(1.02,.4))]
    for q,w in zip(arc,arc[1:]):
        b.tube(q,w,.021,'e6f2f5',.026,3)
# The café. A glazed kiosk between the lindens, with parasols on the court.
kx,kd=cafe[0]-.5,cafe[1]+1.72
b.block(kx,kd,deck+.1,3.5,1.7,.14,'stone')
b.block(kx,kd,deck+.66,3.1,1.35,1.02,'honey')
for i in range(8):
    for s in (-1,1):
        b.block(kx+(i-3.5)*.445,kd+s*.69,deck+.66,.07,.07,1.02,'joinery')
b.block(kx,kd-.7,deck+.32,3.1,.06,.34,'4d6a58')
frieze(b,kx,kd,[(deck+1.17,3.9,2.1),(deck+1.25,3.9,2.1),(deck+1.62,1.7,.1)],'zinc')
b.block(kx,kd-1.08,deck+1.3,1.3,.05,.22,'9c2f2a')
for i,(x,d) in enumerate([(-1.9,-.5),(-.35,-1.5),(1.3,-.9),(.4,.15),(2.1,.5),(-1.3,-2.1)]):
    parasol(b,cafe[0]+x,cafe[1]+d,deck+.035,('f3e6c8','c8553a')[i%2],seats=(2,3,2,1,2,2)[i])
# The bandstand under the lindens of the lower lawn.
mx,md=bandstand
lathe(b,mx,md,[(east_level,1.72),(east_level+.34,1.72),(east_level+.34,1.8),(east_level+.4,1.8)],'stone',8,pi/8)
for i in range(8):
    a=pi/8+i*pi/4
    x,d=mx+1.52*cos(a),md+1.52*sin(a)
    b.vertical(x,d,east_level+.4,east_level+1.92,.05,'white',.042,n=6)
    u,v=mx+1.52*cos(a+pi/4),md+1.52*sin(a+pi/4)
    if i!=5:
        for h in (.52,.78):
            b.tube((x,d,east_level+.4+h-.26),(u,v,east_level+.4+h-.26),.022,'white',n=4)
    b.tube((x,d,east_level+1.66),(.7*x+.3*u,.7*d+.3*v,east_level+1.88),.024,'white',n=4)
    b.tube((u,v,east_level+1.66),(.7*u+.3*x,.7*v+.3*d,east_level+1.88),.024,'white',n=4)
lathe(b,mx,md,[(east_level+1.88,1.72),(east_level+2.,1.76),(east_level+2.02,2.02),(east_level+2.12,1.96),(east_level+2.4,1.16),
               (east_level+2.66,.62),(east_level+2.78,.42),(east_level+3.02,.4),(east_level+3.06,.52),(east_level+3.22,.22),(east_level+3.5,.02)],
      '5c7f78',8,pi/8)
for i in range(5):
    a=.5+i*1.05
    sitter(b,mx+.86*cos(a),md+.86*sin(a),east_level+.63,-pi/2+.3*cos(a),'2f3440','2f3440')
    b.block(mx+.86*cos(a),md+.86*sin(a),east_level+.52,.17,.17,.22,'iron')
    b.block(mx+.86*cos(a)+.05,md+.86*sin(a)-.34,east_level+.93,.2,.03,.13,'e9dfc6')
b.draw('Kampa • fountain, café and bandstand',0,0,0)
lamp('Fountain',xyz(fx+.1,fd-1.9,deck+1.5),20,.5,'ffc98a',xyz(fx,fd,deck+.8))
lamp('Café',xyz(cafe[0],cafe[1]-.3,deck+1.9),26,.7,'ffb469',xyz(*cafe,deck))
lamp('Bandstand',xyz(mx,md-.4,east_level+1.75),24,.6,'ffbe78',xyz(mx,md-1.2,east_level))

# Readers on the benches.
b=city_parts()
tones=('d36e24','efe2c2','8f3f30','4f7288','65805c','c9a23f','b0506a')
for i,(x,d,z,a) in enumerate([(-28.1,-80.97,deck,-1.9),(-30.65,-81.5,deck,-.8),(-27.1,-84.8,deck,2.4),(-29.5,-91.3,deck,-.05),
        (-29.4,-103.8,deck,.2),(-32.6,-111.2,deck,3.),(22.9,-98.2,east_level,-2.),(24.4,-100.2,east_level,3.1),(19.5,-100.,east_level,-.1),
        (20.2,-103.,east_level,.9),(27.7,-91.,east_level,3.1),(17.2,-95.,east_level,-1.6)]):
    sitter(b,x,d,z+.25,a,tones[i%7])
b.draw('Kampa • readers',0,0,0)
paint_lawns()
on_the_lawns()
river_garden()
near_trees()

# On the water: an excursion steamer below the bridge, a landing stage with
# rowing boats and pedal swans on the right bank, and real swans on the left.
def hull(b,length,beam,low,high,tone,floor,sheer=.13):
    """A round-bilged hull along x with its bow at +x, planked over just below the rail."""
    rows=[]
    for t,w,s in ((0,.62,.5),(.05,.8,.35),(.2,.97,.1),(.45,1.,0),(.68,.93,.06),(.84,.68,.3),(.94,.34,.7),(1.,.03,1.)):
        x,y,h=(t-.5)*length,w*beam/2,high+sheer*s
        rows.append([(x,-y,h),(x,-.93*y,low+.45*(high-low)),(x,-.62*y,low),(x,.62*y,low),(x,.93*y,low+.45*(high-low)),(x,y,h)])
    n=6
    b.add([v for row in rows for v in row],
          [(k*n+j,k*n+n+j,k*n+n+j+1,k*n+j+1) for k in range(len(rows)-1) for j in range(n-1)]+[tuple(range(n))],tone)
    rim=[(x,.93*y,h-.07) for row in rows for x,y,h in (row[0],)]
    b.add(rim+[(x,-y,h) for x,y,h in rim],[(k,k+1,k+1+len(rim),k+len(rim)) for k in range(len(rim)-1)],floor)

def steamer():
    b=city_parts()
    hull(b,8.8,1.46,-.12,.42,'26425c','a97a4f')
    hull(b,8.9,1.52,.32,.44,'f4efe2','a97a4f')
    b.block(-.35,0,.68,5.2,1.12,.56,'f4efe2')
    for s in (-1,1):
        for i in range(11):
            b.block(-2.65+.46*i,s*.565,.72,.27,.03,.26,'honey' if i%3 else 'cool')
        # Paddle boxes with a painted fan.
        vs=[(.15+.72*cos(k*pi/8),s*y,.24+.72*sin(k*pi/8)) for y in (.57,.86) for k in range(9)]
        b.add(vs,[(k,k+1,k+10,k+9) for k in range(8)],'26425c')
        b.face([v for v in vs[9:]][::-s],'f4efe2')
        for k in range(1,8,2):
            b.tube((.15,s*.875,.26),(.15+.62*cos(k*pi/8),s*.875,.26+.62*sin(k*pi/8)),.03,'c23b2c',n=3)
        for i in range(15):
            b.vertical(-3.1+.42*i,s*.58,.97,1.2,.012,'f4efe2',n=3)
        b.tube((-3.15,s*.58,1.2),(2.85,s*.58,1.2),.014,'f4efe2',n=4)
    b.block(-.3,0,.975,5.6,1.24,.05,'c9a06d')
    for x in (-2.7,-1.5,-.5):
        for s in (-1,1):
            b.vertical(x,s*.5,1.,1.66,.018,'f4efe2',n=4)
    frieze(b,-1.6,0,[(1.66,2.7,1.24),(1.7,2.7,1.24),(1.78,2.5,.8)],'e9dcc0')
    b.block(1.72,0,1.28,.8,.82,.6,'f4efe2')
    b.block(1.74,0,1.36,.84,.86,.26,'cool')
    b.block(1.72,0,1.61,1.,1.,.06,'26425c')
    lathe(b,.5,0,[(1.,.17),(2.02,.15)],'c23b2c',12)
    lathe(b,.5,0,[(1.62,.165),(1.76,.163)],'f4efe2',12)
    lathe(b,.5,0,[(1.98,.165),(2.2,.185)],'2b2b2e',12)
    b.vertical(3.35,0,.45,1.9,.026,'c9a06d',.014,n=5)
    b.vertical(-4.1,0,.5,1.32,.02,'c9a06d',n=4)
    for h,m in ((1.24,'f4f1ea'),(1.12,'c9302c')):
        b.block(-4.36,0,h,.5,.02,.12,m)
    b.block(-4.21,0,1.18,.2,.03,.24,'2b4f8c')
    for i in range(13):
        x,s=-2.7+.42*i,(-1,1)[i%2]
        if x<.1 or x>2.3:
            sitter(b,x,s*(.22+.1*(i%3)),1.12,s*pi/2,tones[i%7],h=.62)
    for x in (2.75,3.05,-3.5):
        b.vertical(x,.1,.42,.86,.075,tones[int(9*x)%7],.09,n=6)
        b.vertical(x,.1,.86,1.02,.06,'d9a17c',n=6)
    return b

def swan(b,x,d,z,a,k=1.):
    c,s=cos(a),sin(a)
    at=lambda u,h:(x+k*u*c,d+k*u*s,z+k*h)
    b.tube(at(-.24,.06),at(.02,.05),.05*k,'f6f3ea',.13*k,7)
    b.tube(at(.02,.05),at(.22,.07),.13*k,'f6f3ea',.05*k,7)
    b.tube(at(-.33,.16),at(-.02,.09),.02*k,'f6f3ea',.11*k,5)
    for p,q in ((at(.18,.08),at(.27,.24)),(at(.27,.24),at(.23,.38)),(at(.23,.38),at(.31,.43))):
        b.tube(p,q,.03*k,'f6f3ea',.028*k,5)
    b.tube(at(.3,.43),at(.4,.4),.02*k,'d9702c',.006*k,4)

def rowboat(b,x,d,a,tone,oars=True):
    part=city_parts()
    hull(part,2.05,.62,-.08,.2,tone,'8a6442',.08)
    for u in (-.45,.2):
        part.block(u,0,.17,.16,.56,.04,'a97a4f')
    sitter(part,-.45,0,.19,0.,tones[int(5*abs(x))%7])
    sitter(part,.2,0,.19,pi,tones[int(3*abs(d))%7])
    if oars:
        for s in (-1,1):
            part.tube((.02,s*.3,.3),(-.32,s*.98,.02),.016,'c9a06d',n=4)
    c,s=cos(a),sin(a)
    for m,i in part.slots.items():
        faces=[f for f,k in zip(part.fs,part.ids) if k==i]
        b.add([(x+u*c-v*s,d+u*s+v*c,level+h) for u,v,h in part.vs],faces,m)

ship=steamer()
ship.draw('Vltava • parník',5.6,-45.6,level,-.74)
b=city_parts()
px,pd,a=6.7,-103.4,-1.44
at=lambda u,v:(px+u*cos(a)-v*sin(a),pd+u*sin(a)+v*cos(a))
stage=city_parts()
stage.block(0,0,.2,6.4,1.5,.1,'timber')
for u in (-2.6,-.9,.9,2.6):
    stage.block(u,0,.06,.9,1.3,.24,'5a6166')
for u in (-3.05,-1.,1.05,3.05):
    for s in (-1,1):
        stage.vertical(u,s*.68,-.2,.86,.05,'6d5138',n=6)
        stage.vertical(u,s*.68,.82,.9,.06,'white',.03,n=6)
stage.block(1.9,.25,.62,1.1,.8,.74,'f1ead8')
stage.block(1.9,-.17,.66,.7,.06,.36,'cool')
frieze(stage,1.9,.2,[(.98,1.5,1.2),(1.03,1.5,1.2),(1.32,.5,.06)],'c8553a')
stage.draw('Vltava • přístaviště',px,pd,level,a)
# A gangway spans from the promenade to the floating stage.
gate_x=inland(opposite,-102.,-.16)
for s in (-1,1):
    b.tube((gate_x,-102.+.34*s,east_level+.6),(7.2,-102.+.34*s,level+.75),.022,'iron',n=4)
    b.tube((gate_x,-102.+.34*s,east_level+.06),(7.2,-102.+.34*s,level+.26),.03,'iron',n=4)
b.add([(gate_x+.1,-102.36,east_level+.08),(gate_x+.1,-101.64,east_level+.08),(7.1,-101.64,level+.28),(7.1,-102.36,level+.28)],[(0,1,2,3),(3,2,1,0)],'timber')
for i,u in enumerate((-2.4,-1.35,-.3,.75)):
    # Pedal boats in the shape of swans, nose out.
    x,d=at(u,-1.45)
    c,s=cos(a-pi/2),sin(a-pi/2)
    tone=('f6f3ea','f0b9c4','f6f3ea','f3d684')[i]
    b.tube((x-.55*c,d-.55*s,level+.12),(x+.2*c,d+.2*s,level+.1),.26,tone,.27,8)
    b.tube((x+.2*c,d+.2*s,level+.1),(x+.62*c,d+.62*s,level+.14),.27,tone,.1,8)
    b.block(x-.1*c,d-.1*s,level+.36,.34,.34,.1,'3f7a8c')
    for p,q,r0,r1 in (((.5,.16),(.66,.56),.09,.06),((.66,.56),(.56,.84),.06,.055),((.56,.84),(.72,.9),.075,.05)):
        b.tube((x+p[0]*c,d+p[0]*s,level+p[1]),(x+q[0]*c,d+q[0]*s,level+q[1]),r0,tone,r1,6)
    b.tube((x+.72*c,d+.72*s,level+.9),(x+.86*c,d+.86*s,level+.85),.04,'d9702c',.012,5)
for x,d,h,tone in [(2.9,-62.4,2.5,'9c3f2c'),(.6,-96.,.7,'3f6f58'),(-5.4,-104.2,2.3,'d9b04c'),(26.4,-47.,2.4,'2f6f8c'),(-22.5,-23.5,.2,'9c3f2c'),(1.7,-118.6,-.5,'f0ead8')]:
    rowboat(b,x,d,h,tone)
for x,d,h in [(8.3,-90.6,2.6),(7.4,-91.6,2.9),(-10.9,-107.2,-.4),(-10.1,-108.1,.1),(3.4,-133.,.6),(4.2,-134.1,.8)]:
    swan(b,x,d,level-.01,h)
b.draw('Vltava • boats and swans',0,0,0)
bread_steps()
landing_stage()
on_the_vltava()

# Small visitors on the river walk and the central promenade. Leave the
# full stone parapet and the paired rows of saints visible in silhouette.
visitors=[(tx+u*cos(angle)-v*sin(angle),td+u*sin(angle)+v*cos(angle),deck+.041,n)
          for u,v,n in ((-39.24,.104,2),(-29.17,.13,1),(-25.12,-.421,2),
                         (-14.481,.071,2),(-9.312,-.21,1),(-6.408,.187,3))]
visitors.extend((inland(chain,d,offset),d,z+.038,n) for chain,d,z,offset,n in (
    (garden,-47.45,deck,-1.849,2),(garden,-58.73,deck,-1.396,1),
    (walk,-62.21,lower_level,-1.07,2),(walk,-77.27,lower_level,-1.441,2),
    (walk,-92.641,lower_level,-1.209,1),(opposite,-82.42,east_level,1.697,2),
    (opposite,-93.478,east_level,1.743,3),(opposite,-101.35,east_level,1.232,1),
    (garden,-41.2,deck,-1.6,2),(garden,-68.9,deck,-1.9,3),(garden,-76.4,deck,-1.2,1),(garden,-84.6,deck,-1.7,2),
    (garden,-95.2,deck,-1.9,2),(garden,-106.4,deck,-1.4,3),(garden,-119.4,deck,-1.8,2),(walk,-70.4,lower_level,-1.8,1),
    (walk,-99.4,lower_level,-1.7,2),(walk,-108.4,lower_level,-1.4,1),(walk,-117.2,lower_level,-1.6,2),
    (opposite,-72.4,east_level,1.6,2),(opposite,-79.2,east_level,1.3,1),(opposite,-109.4,east_level,1.6,2),
    (opposite,-121.6,east_level,1.5,3)))
visitors.extend((x,d,z+.036,n) for x,d,z,n in (
    (-27.4,-82.2,deck,2),(-30.2,-84.6,deck,1),(-29.2,-88.4,deck,2),(-31.2,-104.6,deck,2),(-28.9,-62.6,deck,2),(-32.6,-71.6,deck,3),
    (-36.4,-79.4,deck,1),(-34.6,-54.8,deck,2),(-22.6,-71.4,deck,2),(-24.6,-73.6,deck,1),(-24.9,-80.4,deck,2),
    (21.2,-103.6,east_level,3),(23.6,-103.1,east_level,2),(19.9,-98.6,east_level,2),(17.4,-96.6,east_level,1),(27.3,-89.6,east_level,2),
    (24.6,-82.6,east_level,2),(25.9,-111.6,east_level,2),(33.,-83.9,east_level,2),(6.9,-101.9,level+.22,2),(6.4,-104.4,level+.22,1)))
strollers('Vltava • an afternoon walk',1958,visitors,
          ('d36e24','f0e0bc','91412e','4e6f83','5d7568','303748','be3a22'),.699)

# Behind the quays the camera looks west-north-west: Smíchov and Petřín on the
# left, the Castle in the middle, Letná and the plain below Říp on the right.
group('14  •  Malá Strana')
r=Random(1348)

def along(points,x):
    """Height of a polyline at x, level beyond both ends."""
    for (a,p),(b,q) in zip(points,points[1:]):
        if x<b:
            return p+(q-p)*max(0.,(x-a)/(b-a))
    return points[-1][1]

def edge(x):
    """Where the streets give way to orchards, palace gardens and the woods of Letná."""
    return along([(-62,83),(-52,66),(-45,44),(-36,33),(-28,30.5),(-19,33),(-13,30.5),(13,30.5),(20,34),(62,37)],x)

def seen(site,x,d,tall=2.4,start=12.):
    """Whether something of this height clears the ground in front of it."""
    u,top=lens.see(x,d,site.ground(x,d)+tall*site.size(d))
    q=min(d-3.,72.)
    while q>start:
        a=lens.x+u/lens.scale(q,hill(x,q))
        if lens.see(a,q,hill(a,q))[1]<top:
            return False
        q-=3.
    return True

def slope(i,j):
    x,d=1.6*i-64,15.5+1.3*j
    return xyz(x,d,hill(x,d)-(.025 if d>edge(x)-.6 else .2))
grid_mesh('Castle hill',80,39,slope,distant('Petřín meadows','84904f',.15))

views=[]
def grove(count,x0,x1,d0,d1,r0,r1,keep):
    """Loose woods. keep gives the chance of a tree at (x, d). None may hide a monument."""
    for _ in range(count):
        x,d=r.uniform(x0,x1),r.uniform(d0,d1)
        size=r.uniform(r0,r1)
        if not (r.random()<keep(x,d) and praha.plots.fits(x,d,size,size) and seen(praha,x,d,2.*size/praha.size(d))):
            continue
        u,top=lens.see(x,d,hill(x,d)+2.1*size)
        if all(d>q or abs(u-a)>w+.4*size or top>low for a,w,low,q in views):
            praha.tree(x,d,size)

def ledge(points,h,w,mat,merlons=0.):
    """A garden or town wall along (x, d) points, stepping up with the ground."""
    b=city_parts()
    for (x,d),(u,v) in zip(points,points[1:]):
        n=max(1,round(hypot(u-x,v-d)/1.1))
        a=atan2(v-d,u-x)
        for i in range(n):
            s=(i+.5)/n
            p,q=x+(u-x)*s,d+(v-d)*s
            low=min(hill(x+(u-x)*(i+k)/n,d+(v-d)*(i+k)/n) for k in (0,1))-.3
            top=max(hill(x+(u-x)*(i+k)/n,d+(v-d)*(i+k)/n) for k in (0,1))+h
            m=1.02*hypot(u-x,v-d)/n
            c,e=cos(a),sin(a)
            # Neighbours overlap a little, so every other block is a few millimetres narrower.
            half=w/2-.003*(i%2)
            corners=[(p+c*f*m/2-e*g*half,q+e*f*m/2+c*g*half) for f,g in ((-1,-1),(1,-1),(1,1),(-1,1))]
            b.add([(*k,z) for z in (low,top) for k in corners],
                  [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
            if merlons:
                for f in (-.33,0,.33):
                    o,l=p+c*f*m,q+e*f*m
                    ring=[(o+c*g*.09*m-e*k*half,l+e*g*.09*m+c*k*half) for g,k in ((-1,-1),(1,-1),(1,1),(-1,1))]
                    b.add([(*k,z) for z in (top,top+merlons) for k in ring],
                          [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    return b

def lookout(h):
    """Petřín lookout tower: four curved legs, two galleries and a glazed cabin."""
    b=city_parts()
    steel='8a7461'
    rows=[(0.,.118),(.1,.088),(.2,.066),(.3,.05),(.42,.041),(.56,.034),(.7,.029),(.84,.025)]
    for (z,s),(y,t) in zip(rows,rows[1:]):
        for k in range(4):
            a,c=pi/4+k*pi/2,pi/4+(k+1)*pi/2
            p,q=(s*cos(a)*h,s*sin(a)*h,z*h),(t*cos(a)*h,t*sin(a)*h,y*h)
            m,n=(s*cos(c)*h,s*sin(c)*h,z*h),(t*cos(c)*h,t*sin(c)*h,y*h)
            b.tube(p,q,.0085*h,steel,n=4)
            b.tube(p,n,.0042*h,steel,n=3)
            b.tube(m,q,.0042*h,steel,n=3)
            b.tube(q,n,.005*h,steel,n=3)
    b.vertical(0,0,0,.84*h,.013*h,'a08a74',n=6)
    lathe(b,0,0,[(0,.07*h),(.035*h,.07*h),(.06*h,.01*h)],'cream',8)
    lathe(b,0,0,[(.295*h,.05*h),(.305*h,.075*h),(.33*h,.075*h)],steel,8)
    lathe(b,0,0,[(.83*h,.026*h),(.85*h,.048*h),(.862*h,.048*h)],steel,8)
    lathe(b,0,0,[(.862*h,.04*h),(.895*h,.04*h)],'honey',8)
    lathe(b,0,0,[(.895*h,.05*h),(.905*h,.047*h),(.93*h,.026*h),(.94*h,.014*h),(.96*h,.014*h),(1.*h,.002*h)],steel,8)
    return b

def summerhouse(w):
    """Queen Anne's Summer Palace: an arcade below a copper roof like an upturned hull."""
    b=city_parts()
    l,h=.4*w,.2*w
    b.block(0,0,h/2,.86*w,.72*l,h,'cream')
    b.block(0,0,h+.012*w,1.02*w,1.06*l,.024*w,'stone')
    for k,(span,out,n) in enumerate(((w,l/2,11),(w,l/2,11),(l,w/2,5),(l,w/2,5))):
        for i in range(n):
            s=((i/(n-1))-.5)*.97*span
            x,y=((s,-out),(s,out),(-out,s),(out,s))[k]
            b.vertical(x,y,0,h,.009*w,'white',n=5)
    b.block(0,0,h+.06*w,.84*w,.7*l,.075*w,'cream')
    rows=[(.0,.0),(.02,.06),(.05,.12),(.09,.17),(.14,.21),(.17,.27),(.18,.32)]
    base=h+.095*w
    frieze(b,0,0,[(base+z*w,.9*w*(1-t),.76*l*(1-1.02*t/.33)) for z,t in rows],'copper')
    return b

def international(h):
    """The stepped tower of the Hotel International with its star."""
    b=city_parts()
    sand='d9c3a0'
    window=bd.facade(sand,.13,.17,pane=(.5,.6),lit=.34)
    def slab(x,y,z,w,l,t):
        for k,(p,q) in enumerate(((w,l),(l,w),(w,l),(l,w))):
            a=k*pi/2
            e=[(x+s*p/2*cos(a)+q/2*sin(a),y+s*p/2*sin(a)-q/2*cos(a)) for s in (-1,1)]
            b.face([(*e[0],z),(*e[1],z),(*e[1],z+t),(*e[0],z+t)],window)
        b.block(x,y,z+t,w*1.05,l*1.05,.02*h,'stone')
    slab(0,0,0,.72*h,.2*h,.26*h)
    for s in (-1,1):
        slab(s*.3*h,-.02*h,0,.12*h,.28*h,.33*h)
    slab(0,0,.26*h,.24*h,.2*h,.32*h)
    slab(0,0,.58*h,.15*h,.15*h,.17*h)
    for i in (-1,1):
        for j in (-1,1):
            b.vertical(i*.1*h,j*.085*h,.58*h,.7*h,.016*h,'stone',.002*h,n=4)
    frieze(b,0,0,[(.76*h,.13*h,.13*h),(.84*h,.06*h,.06*h),(.95*h,.012*h,.012*h)],'copper')
    lathe(b,0,0,[(.94*h,.004*h),(.965*h,.03*h),(1.*h,.002*h)],'c8322a',4)
    return b

def metronome(h):
    b=city_parts()
    b.block(0,0,.08*h,.5*h,.3*h,.16*h,'9b9184')
    b.tube((0,0,.12*h),(.3*h,0,.97*h),.022*h,'c23a2c',.006*h,5)
    b.block(.17*h,0,.6*h,.09*h,.06*h,.05*h,'c23a2c')
    b.tube((-.13*h,0,.14*h),(.06*h,0,.3*h),.012*h,'c23a2c',n=4)
    return b

def domes(w):
    """The three white domes of the Štefánik observatory."""
    b=city_parts()
    b.block(0,0,.12*w,w,.34*w,.24*w,'cream')
    for x,s in ((-.38*w,.15*w),(0,.2*w),(.38*w,.15*w)):
        lathe(b,x,0,[(0,s),(.26*w,s)]+[(.26*w+s*sin(a),s*cos(a)) for a in (.3,.7,1.1,1.45)],'white',10)
    return b


praha.plots.plots.extend(lots.plots)
praha.reserve(-.3,45.6,31.,8.)
def skyline(u,top,parts,turn=.3,*,wide=0.,low=.004,**look):
    """Stand a monument at a place in the frame, with a clear view of its upper part.

    No tree in front of it rises above the frame line `low` below its foot."""
    x,d=praha.spot(u,top)
    praha.put(parts,x,d,turn,**look)
    if wide:
        views.append((u,wide,top+low,d))

# Spires among the roofs.
praha.put(bd.church(7.6,1,wall='cream',head='needle',cap='slate',slim=.8),-.9,17.6,.9,name='Svatý Tomáš',flood=.35)
for x in (-14.6,-13.2):
    praha.put(bd.tower(4.7,1.06,wall='stone',head='pyramid',cap='redtile',share=.86,clock=False),x,8.6,.2,name='Panna Marie pod řetězem',flood=.25)
praha.put(bd.church(5.6,1,wall='white',head='onion'),-21.5,15.2,-.7,name='Panna Marie Vítězná',flood=.3)
praha.put(bd.church(5.4,2,wall='cream',head='helm'),16.4,9.5,.6,name='Svatý Josef',flood=.3)
praha.put(bd.domed(6.6,4.4,wall='cream',cap='copper',wings=2.3),23.5,-8.4,-.66,name='Strakova akademie',flood=.35)
skyline(-15.6,.4475,bd.church(4.6,2,wall='sandstone',head='needle',cap='slate'),.35,wide=.5,name='Svatý Václav na Smíchově',flood=.3)
for u,h in ((-19.3,4.6),(-18.5,3.8)):
    skyline(u,.4475,bd.chimney(h,bands=None,tone='a5553f'),name='Pivovar Staropramen')

# Petřín, with the Hunger Wall climbing to the lookout tower and Strahov on its shoulder.
hunger=[(-33.2,31.),(-31.2,38.),(-30.6,45.),(-28.2,51.),(-27.2,57.)]
bd.put(ledge(hunger,.5,.3,'e2cfae',.2),'Hladová zeď',0,0,0,haze=.14)
for (x,d),(u,v) in zip(hunger,hunger[1:]):
    praha.reserve((x+u)/2,(d+v)/2,hypot(u-x,v-d)+.5,1.7,atan2(v-d,u-x))
skyline(-7.35,.4075,lookout(4.6),.35,wide=.3,name='Petřínská rozhledna',haze=.1,flood=.5)
skyline(-9.2,.4015,bd.church(2.2,2,wall='white',head='onion',cap='copper'),.5,wide=.55,name='Svatý Vavřinec',flood=.3)
skyline(-11.3,.401,domes(3.),.2,wide=.75,name='Štefánikova hvězdárna',flood=.2)
skyline(-5.45,.4185,bd.church(3.1,2,wall='white',head='helm',cap='slate',slim=1.1),.35,wide=.6,name='Strahov',flood=.35)
skyline(-6.75,.4215,bd.castle(1.3,4.4,style='palace',wall='white',roof='redtile',towers=0,keep=False),.12,wide=1.1,low=0.,name='Strahovský klášter',flood=.2)

# The south gardens under the Castle. Two walls hold the terraces.
def bastion(x0,x1,d,low,top,mat='sandstone'):
    b=city_parts()
    n=round((x1-x0)/.92)
    for i in range(n):
        x=x0+(i+.5)*(x1-x0)/n
        foot=hill(x,d)-low
        b.block(x,d,(foot+top)/2,(x1-x0)/n+.01,.5,top-foot,mat)
        b.block(x+.5*(x1-x0)/n,d-.3,(foot+top-.12)/2,.17,.2,top-.12-foot,'stone')
        b.block(x,d-.02,top+.02,(x1-x0)/n+.01,.62,.07,'cream')
    return b
bd.put(bastion(-12.6,13.,44.05,.3,3.08),'Hrad • opěrná zeď',0,0,0,haze=.16,flood=.2)
bd.put(ledge([(-13.5,39.),(-6.,39.8),(4.,40.),(12.8,39.2)],.34,.3,'sandstone'),'Jižní zahrady',0,0,0,haze=.15)
for x in (-7.6,2.4):
    praha.put(bd.tower(1.5,.62,wall='cream',head='dome',share=.62,storeys=1,clock=False,sides=8),x,41.2,.1,name='Pavilon v zahradě',flood=.3)
b=city_parts()
for i in range(9):
    # St Wenceslas vineyard below the eastern end of the palace.
    for k in range(5):
        x,d=11.6+1.05*k,33.6+.62*i
        b.block(x,d,hill(x,d)+.08,.96,.2,.3,('6d7f3c','7b8a45')[(i+k)%2])
bd.put(b,'Svatováclavská vinice',0,0,0,haze=.13)
praha.reserve(13.7,36.1,6.,6.2)

# Letná and the Summer Palace.
skyline(7.8,.4345,summerhouse(3.9),.12,wide=1.,name='Letohrádek královny Anny',flood=.45)
skyline(11.6,.438,metronome(2.6),.1,wide=.6,name='Metronom')
skyline(9.6,.437,bd.domed(2.1,1.5,wall='cream',cap='copper',wings=1.5,portico=False),.1,wide=.6,name='Kramářova vila',flood=.35)

def wood(x,d):
    if d<edge(x)+.4: return 0.
    if x<-13:
        # Orchards below, beeches along the crest.
        t=(d-edge(x))/22
        return .35 if t<.45 else .95
    if x<13:
        return .9 if d>40.6 or d<38.6 else .1
    return .85
grove(1250,-50,-12,31,61,.5,.76,wood)
grove(420,-14,14,30.5,43.4,.3,.5,wood)
grove(640,13,56,33,51,.5,.74,wood)

def quarter(x,d):
    if x<-34 and d>30:
        return r.choice(('quarter','quarter','estate','industry','park'))
    return r.choice(('old','old','quarter')) if d<21 else r.choice(('villas','old','villas','villas'))

praha.fill(kinds=quarter,where=lambda x,d: d<edge(x) and (d-bank_d(x))*(.728 if x>3.28 else .997)>5.7 and seen(praha,x,d),
           walls=('f2dcb4','efc6a0','f4e8d2','e7b184','edd08e','e2bda0','d9d0b4'),
           roofs=('b3553a','a34a34','bf6341','95452f','a85c40'),lamps=2)
praha.stats()

# The plateau beyond the Castle. It only shows between the hills.
group('15  •  Praha 6')
plateau=bd.City('Praha 6',1948,near=72.,far=176.,top=.4185,level=-1.75,turn=.42,shrink=.46,cell=(7.4,6.),
                storey=.29,pitch=.22,street=.36,haze=(.3,.56),sky=.12,paint=60.)
plateau.put(international(5.6),*plateau.spot(6.95,.4295),.25,name='Hotel International',flood=.3)
def suburbs(x,d):
    return r.choice(('villas','estate','quarter','park') if d<104 else ('estate','estate','park','field'))
plateau.fill(kinds=suburbs,where=lambda x,d: seen(plateau,x,d,1.8),leafy=.3,lamps=0,
             walls=('efe3cc','e6d2b4','f0ece2','d9c4aa','dcd8ce'),roofs=('b0634a','a2543f','8f7a70'),slabs=(3,4,5,7))
plateau.stats()

# On clear days Říp and the volcanic cones of the Bohemian uplands stand on the
# horizon to the right. The wooded Brdy with the Cukrák mast close it on the left.
bd.hills('České středohoří',[(-34,.4),(6,.3),(7.2,.35),(7.75,1.),(8.1,2.1),(8.6,2.1),(8.95,1.),(9.5,.35),(11.4,.5),(12.6,.8),(13.3,1.5),
         (13.9,.9),(15.,1.5),(15.6,2.5),(16.3,1.3),(17.6,.8),(18.7,1.7),(19.6,.9),(21.2,1.3),(22.6,.7),(34,.6)],
         d=222.,foot=.4172,haze=.55,sky=.14,seed=5,detail=.8,woods=('5b7486','7d8f8e'),canopy=0.)
brdy=bd.hills('Brdy',[(-34,1.2),(-25,1.5),(-21.5,1.05),(-18.6,1.5),(-15.8,1.),(-12,.7),(-6,.45),(3,.35),(6,.3),(10,.5),(13.6,.3),(18,.55),(22,.4),(34,.6)],
              d=192.,foot=.4178,haze=.44,sky=.1,seed=3,detail=.8)
bd.put(bd.tv_tower(3.4,wide=.7),'Cukrák',*brdy.crest(-18.4),haze=.4,paint=True)

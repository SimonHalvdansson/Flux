"""The Vltava, Charles Bridge, Malá Strana and the Hradčany ridge."""
from math import acos
from random import Random
from hillside import bevel, color, foliage, key, moments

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
water(level,near=-109.8)
river=material('Fjord').node_tree.nodes
river['Color Ramp'].color_ramp.elements[0].color=color('16342e')
river['Color Ramp'].color_ramp.elements[1].color=color('518475')
river['Principled BSDF'].inputs['Roughness'].default_value=.098
river['Principled BSDF'].inputs['Metallic'].default_value=.593
river['Bump'].inputs['Distance'].default_value=.057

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

    def add(self,vs,fs,mat):
        k=len(self.vs)
        self.vs.extend(vs)
        self.fs.extend(tuple(k+i for i in f) for f in fs)
        self.ids.extend([self.slots.setdefault(mat,len(self.slots))]*len(fs))

    def flush(self,name,smooth=False):
        if self.vs:
            ob=mesh(name,self.vs,self.fs,list(self.slots),smooth,self.ids)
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
angle=1.113
tx,td=6.38,-17.6+quay_offset
bridge=frame(tx,td,0,angle)
gate_at=frame(tx,td,deck,angle-pi/2)

def gate(x,d,z):
    return gate_at(.915*x,d,.893*z)
piers=(-49.15,-40.8,-32.7,-24.7,-16.97,-9.52,-2.55)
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
        lantern(bridge,x,s*1.058,deck+.018,1.83 if s==-1 else 1.65,25 if s==-1 else 15)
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
        s=(1.25-.092*i)*(.84 if side>0 else 1)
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
    lantern(gate,s*.782,-.6,.021,1.45,11)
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
block(gate,0,0,7.995,4.315,3.165,.438,slate,(3.411,2.62))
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

# The two river terraces meet beneath the tower. Continue the town uphill,
# letting Hradčany crest just beneath the cathedral.
group('12  •  Prague terraces')
surface('Castle hill','8a8e57',.81,texture=('3e4b35',(.93,.84,2),.025))
surface('Golden lane','c9aa87',.79,texture=('776657',(8,6,4),.014))
def bank_d(x):
    return -15.36+quay_offset+.083*x-.941*max(0,x-3.28)

def hill(x,d):
    t=max(0,min(1,(d-10.41)/7.69))
    q=t*t*(3-2*t)
    shoulder=1-.69*(abs(x)/22)**1.61
    return .441+q*(2.703*shoulder+.18*sin(.87*x+.23*d)+.086*sin(x*2.4-d*.42))-max(0,d-24)*.41

def city_ground(i,j):
    x=.5*i-24
    start=bank_d(x)
    d=start+(38-start)*j/76
    return xyz(x,d,hill(x,d))
grid_mesh('Castle hill',96,76,city_ground,'Castle hill')
for x0,x1,landing_x in [(-24,3.28,-9.21),(3.28,24,13.168)]:
    d0,d1=bank_d(x0),bank_d(x1)
    city_quay(x0,d0,x1,d1,.545,2.44,.52,'sandstone')
    quay_angle=atan2(d1-d0,x1-x0)
    gap=.543*cos(quay_angle)
    start,stop=landing_x-gap,landing_x+gap
    city_rail(x0,d0,start,bank_d(start),.55,.437,'iron')
    city_rail(stop,bank_d(stop),x1,d1,.55,.437,'iron')
    # Short flights of stairs down to the stone river landings.
    step=frame(landing_x,bank_d(landing_x),.545,quay_angle)
    for j in range(8):
        h=1.638-.129*j
        block(step,0,-.329-.203*j,h/2-1.635,1.12,.209,h,'Vltava ashlar')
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
            lantern(xyz,x,d,.44,1.523,9 if x<1 or x>9 else 0)

# Bridge landing and ramp disappearing into the streets behind the passage.
solid(gate,0,2.14,-1.31,4.45,2.89,2.57,'Vltava ashlar')
for i in range(18):
    block(gate,0,3.54+.25*i,-.09-.116*i,3.68,.254,.18,rim)
for side in (-1,1):
    block(gate,side*2.04,2.36,.156,.18,2.22,.47,'Vltava ashlar')
    lantern(gate,side*1.91,3.34,.383,1.36,7)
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
    turned(at,0,0,rings,metal,36)
    for j in range(ribs):
        a=j*pi*2/ribs
        prev=None
        for z,r in rings:
            p=at(r*cos(a),r*sin(a),z)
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
        (-11.9,21.4,1.82,5.67,1.68,1.53,scarlet,.09),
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
    lamp('Palace wash',xyz(x,17.68,3.15),35,1.4,'ffcc92',xyz(x,19.94,3.86))
# Paired white towers of St George's behind the eastern roofs.
for x in (9.44,10.064):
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
    lamp('Cathedral light',cathedral(x,-1.877,2.247),17,.586,'ffca7b',cathedral(x,-.691,2.031))
lamp('Great South Tower',great(-.836,-1.311,3.84),27,.642,'ffd69f',great(0,-.38,4.046))
lamp('West front',cathedral(-4.215,-1.61,2.949),21,.63,'ffbe6b',cathedral(-3.081,-1.118,3.125))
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
houses=Random(1743)
plaster=['cream','cream','white','f1c58c','efc6aa','e0a57c','f0d4a3','rose','e8b184']
for i,(x,d,w,l,h,a,roof,wall,rise) in enumerate([
        (-17.31,-14.28,4.61,2.89,3.822,.216,'hip','cream',1.18),
        (-12.93,-13.81,3.56,2.658,4.18,-.163,'gable','f2cc98',1.065),
        (-9.121,-13.38,3.696,2.516,3.293,.252,'hip','white',1.139),
        (-5.385,-12.63,3.887,2.782,3.175,.182,'hip','edc299',1.239),
        (-1.803,-12.12,3.116,2.367,3.403,-.134,'gable','e5ac7a',1.262),
        (1.004,-11.92,2.526,2.317,3.546,.071,'mansard','cream',1.154),
        (3.456,-11.72,2.252,2.478,3.779,.111,'hip','white',1.171),
        (10.071,-17.16,3.14,2.59,4.82,-.634,'gable','white',1.171),
        (12.76,-19.25,3.324,2.8,4.175,-.66,'hip','cream',1.358),
        (15.478,-21.41,3.456,2.674,4.718,-.649,'mansard','rose',1.316),
        (18.302,-23.62,3.524,2.813,4.44,-.617,'hip','edce8a',1.29),
        (21.031,-25.846,3.413,2.644,4.74,-.661,'gable','f6e1bc',1.31),
        (-21.533,-14.719,3.853,2.704,4.522,-.082,'mansard','edb190',1.144)]):
    d+=quay_offset
    h*=.89
    city_house(x,d,.383,w,l,h,wall,roof,a,floors=4 if h>3.95 else 3,
               bays=round(w/.627),roof_mat='redtile' if i in (0,3,5,8,10) else 'tile',
               roof_h=rise,dormers=[1,3,0,2,1,1,2,2,1,3,0,2,3][i],chimney=2,detail=2 if 2<=i<=6 else 1,
               balconies=i in (1,5,9),seed=130+i)
    p=frame(x,d,.44,a)
    if i in (1,2,3,4,5,6,8,9):
        chimney(p,w*(-.177 if i%2 else .218),-.064*l,h+rise+.39,.209 if i%3 else .166)
    if i==3:
        chimney(p,-w*.357,-.063*l,h+rise+.199,.199)
    lamp('River house',p(-w*.21,-l*.56,.67),8,.4,'ffb971',p(-w*.24,-l*.47,1.64))

group('10  •  Rooftops')
def street(left,right,d,h,spread,detail,depth=2.11):
    x=left
    while right-x>1.12:
        w=houses.uniform(1.51,3.27) if detail else houses.uniform(1.43,2.846)
        if right-x-w<1.21:w=right-x
        offset=houses.uniform(-.52,.52)
        u=x+w/2
        v=d+offset*.523+.347*sin(.867*u+d*.266)
        v+=max(0,min(quay_offset,5.87-d*.488))
        rise=h+houses.uniform(-spread,spread)+.34*sin(.678*u+.52*d)
        if d<0:rise-=.47*exp(-((u+4.9)/3.67)**2)
        base=hill(u,v)-(.117 if v<10 else .241)
        roof=houses.choice(['hip','gable','gable','hip','mansard','front','hip'])
        rot=houses.uniform(-.247,.279)+.145*cos(u+d)
        crown=houses.uniform(.631,1.06) if d<5 else houses.uniform(.423,.821)
        city_house(u,v,base,w*.938,depth*houses.uniform(.781,1.018),rise,houses.choice(plaster),
                   roof,rot,floors=max(2,round(rise/1.054)),bays=round(w/.578),
                   roof_mat=houses.choice(['tile','redtile','tile','redtile','Tiled roof']),
                   roof_h=crown,detail=detail,dormers=houses.choice([0,0,1,1,2]),door=d<4,
                   chimney=houses.choice([1,1,2]),seed=round((u+47)*83+d*94))
        x+=w

street(-20.22,5.08,-7.771,3.988,.51,1,2.137)
street(9.37,20.45,-12.532,4.432,.58,1,2.221)
street(-20.0,19.987,-3.541,3.443,.541,1)
street(-20.1,-8.614,1.552,3.645,.631,1)
street(-.893,19.979,1.541,3.362,.376,1)
street(-19.93,19.77,6.808,2.78,.434,0,1.831)
street(-19.57,19.91,10.641,2.08,.307,0,1.751)
street(-19.944,-9.454,15.71,1.829,.313,0,1.435)
street(7.338,20.134,15.695,1.98,.412,0,1.373)
for x,d,w,l,h in [(-2.863,14.252,2.153,1.246,1.533),(3.336,13.117,2.649,1.317,1.943),
                  (6.094,14.892,1.624,1.478,1.576),(-6.27,15.179,2.012,1.42,1.615)]:
    city_house(x,d,hill(x,d)-.284,w,l,h,'cream','hip',rot=.13,floors=2,bays=5,
               roof_mat='redtile',roof_h=.656,detail=0)
# Follow the outer bends of the quay beyond the end of the central streets.
for side in (-1,1):
    for i,(d,h,w) in enumerate([(1.3,4.12,3.82),(4.07,4.58,3.54),
                                (7.35,3.81,3.42),(10.59,3.34,3.956),(13.61,3.65,4.331)]):
        x=side*(21.424+.179*sin(i))
        v=d-(9.64 if side>0 and i==0 else 5.67 if side>0 and i==1 else 0)
        city_house(x,v,hill(x,v)-.153,w,2.504,h,plaster[i*2],
                   ['hip','gable','hip','front','gable'][i],.16*side,
                   floors=3,bays=6,roof_mat='tile' if i%2 else 'redtile',roof_h=1.024,
                   dormers=i%3,detail=0,seed=52+i)
# Smaller spires and onion lanterns punctuate the distant side streets.
for x,d,z,w,h in [(-13.8,5.41,.411,1.224,5.371),(2.4,4.617,.421,.65,4.756),
                  (11.2,8.483,.535,.96,4.671),(16.39,14.84,1.217,.725,3.932)]:
    b=frame(x,d+max(0,5.87-d*.488),z,.17)
    block(b,0,0,h*.5,w,w,h,limestone)
    block(b,0,0,h,w*1.127,w*1.127,.112,rim)
    for j in range(4):
        front=section(b,0,0,0,j*pi/2)
        arch_window(front,0,-w/2-.01,h-w*.995,w*.359,w*.751,rim,dark,False,False)
    if x<0 or x>10:
        crown(b,h+.04,w*.48)
    else:
        block(b,0,0,h+.74,w*1.12,w*1.12,1.478,slate,(.045,.045))
        orb(b(0,0,h+1.51),.048,gold)
orn.flush('Town • spires')

# Lower wooded embankments frame the water at the foot of both views.
group('12  •  Kampa')
def landing(chain,outer,z,access=None):
    for j,((x,d),(u,v)) in enumerate(zip(chain,chain[1:])):
        top=[xyz(x,d,z),xyz(u,v,z),xyz(outer,v,z),xyz(outer,d,z)]
        orn.prism([p-up*(z-level+.299) for p in top],top,'Golden lane')
        city_quay(x,d,u,v,z+.049,z-level+.45,.461,'stone')
        if j==access: continue
        if v < -111.68:
            u=x+(u-x)*(-111.68-d)/(v-d)
            v=-111.68
        city_rail(x,d,u,v,z+.049,.548)
landing([(-23,-38),(-16.506,-51.124),(-14.156,-52.245),(-13.428,-56),(-12.95,-62),
         (-12.623,-69),(-11.478,-76),(-11.17,-83)],-24,deck,access=1)
landing([(-13.926,-64),(-10.34,-75),(-8.736,-83),(-7.392,-93),(-6.283,-99),
         (-4.362,-106),(-1.738,-115)],-22,-.073)
landing([(23,-72),(14.649,-87),(11.692,-96),(10.947,-105),(8.013,-115)],24,-.174)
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
            tube(trunk,elbow,.012*h,'Bark',.007*h,6)
            tube(elbow,bud,.008*h,'Bark',.003*h,5)
        else:
            tube(trunk,bud,.013*h,'Bark',.005*h,4)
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
        for j in range((44,133,199)[detail]):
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
            size=r(.05,.115)*radius*(1.26 if not detail else 1.)
            shade=min(7,tint+rnd.choice([0,1,1,2,2,3,4,5])+int(v>.63))
            green.leaf(root,root+twig*radius,size,a+1.7,shade,.46*size)
            if detail and j%3==1:
                # Pairs of smaller drooping leaves sit along the same twig.
                side=Vector((-sin(a),cos(a),-.57))*size
                mid=root+twig*(.44*radius)
                tip=root+twig*(1.06*radius)
                for f in (-1,1):
                    green.leaf(mid,tip+side*(2*f)-up*size, .69*size,a+f*.8,max(0,shade-1),.28*size)

plants=Random(104)
for i in range(123):
    x=plants.uniform(-17.91,17.91)
    d=plants.uniform(11.71,18.831)
    h=plants.uniform(.715,1.726)+.177*sin(3.1*x)
    linden(x,d,hill(x,d)-.089,h,plants.uniform(.877,1.414))
for i in range(43):
    x=plants.uniform(-9.861,9.751)
    d=plants.uniform(15.41,18.447)
    linden(x,d,hill(x,d)-.16,plants.uniform(1.37,2.326),plants.uniform(.97,1.32))
for x,d,h in [(-16.23,-5.127,3.86),(-10.716,-5.398,4.733),(-8.249,-2.018,4.134),
              (-2.769,-5.468,3.635),(.576,-6.148,3.884),(4.618,-4.981,4.829),
              (11.917,-4.68,3.898),(16.687,-8.293,4.665)]:
    linden(x,d+max(0,min(quay_offset,5.87-d*.488)),.365,h,1.22)
for x,h in [(-20.423,3.378),(-17.64,4.13),(-14.23,3.22),(-10.93,4.93),(-8.112,3.47),(-3.649,2.98),
            (.581,3.29),(3.731,3.55),(8.883,4.56),(12.321,3.796),(14.134,2.781),(17.3,5.252),
            (19.861,4.14),(21.526,3.788)]:
    linden(x,bank_d(x)+.797,.351,h,1.13,1)
orn.flush('Prague • terraces below the castle')
green.flush('Prague • orchard leaves')['breeze'] = .19
crowns.flush('Prague • orchard shade',True)['breeze'] = .16

for x,d,z,h,s in [
        (-18.24,-53,deck,5.516,1.22),(-16.869,-57.2,deck,4.367,1.076),
        (-16.596,-64.4,deck,4.882,1.153),(-13.571,-70.2,deck,5.484,1.176),
        (-16.327,-73.4,deck,4.169,1.105),(-12.767,-78.4,deck,3.71,1.24),
        (-10.818,-81.5,-.084,6.461,1.164),(-9.586,-86.3,-.084,6.118,1.261),
        (-8.601,-93.52,-.084,5.965,1.244),(-7.28,-99.4,-.084,5.679,1.168),
        (-6.367,-104.46,-.084,5.164,1.36),(-4.348,-108.663,-.084,4.411,1.265),
        (-2.931,-110.019,-.084,2.63,1.233),(15.13,-91,-.177,5.37,1.111),
        (13.497,-98.417,-.177,4.682,1.169),(11.949,-103.385,-.177,4.105,1.182),
        (10.259,-107.423,-.177,3.294,1.032),(10.03,-109.874,-.177,2.351,1.145)]:
    lean=.214 if x==-7.28 else .139 if x==-4.348 else -.193 if x==11.949 else 0
    linden(x,d,z,h,s,2 if abs(x)<12.3 else 1,lean=lean)
# Layer young trees over the trunks in the foreground and beside the steps.
for x,d,z,h,s in [
        (-17.7,-73,deck,4.36,1.32),(-15.589,-77.12,deck,4.357,1.334),
        (-13.6,-81.2,deck,3.734,1.431),(-13.1,-96,-.083,5.25,1.47),
        (-10.64,-99,-.083,5.613,1.45),(-9.626,-104,-.083,5.227,1.35),
        (-7.141,-107.144,-.083,4.516,1.44),(-5.539,-109.673,-.083,3.436,1.47),
        (-3.71,-110.21,-.083,2.765,1.49),(-2.93,-110.42,-.083,1.741,1.25),
        (11.61,-109.84,-.197,3.586,1.34)]:
    linden(x,d,z,h,s,1)
for x,d,z in [(-14.445,-64.686,deck),(-12.764,-71.377,deck),(-8.561,-87,-.05),
              (-5.814,-103,-.05),(11.713,-102,-.16)]:
    lantern(xyz,x,d,z,2.236,14)
# Low spreading bushes carry the canopy over the paving at the foot of the walk.
for i in range(10):
    x=-11.295+1.07*i+plants.uniform(-.182,.182)
    d=plants.uniform(-110.677,-110.422)
    h=plants.uniform(1.82,2.57)+.366*cos(i*.922)
    linden(x,d,-.216,h,plants.uniform(1.33,1.91),1,True)
for x,d,h in [(-17.13,-81.71,2.484),(-15.81,-82.1,2.356),(-14.02,-82.4,1.723),
              (-12.504,-82.071,2.407),(-11.982,-82.86,1.606)]:
    linden(x,d,deck-.133,h,1.854,1,True)
for x,d,h in [(-5.771,-109.842,3.485),(-3.41,-110.448,2.827),
              (-2.611,-110.617,2.41),(9.524,-109.856,3.172)]:
    linden(x,d,-.163,h,1.691,2,True)
for x,d,h in [(-11.115,-107.659,4.982),(-8.965,-109.113,4.88),(-7.369,-109.914,3.86),
              (-10.011,-108.226,5.63),(-4.713,-108.71,4.321),
              (-16.471,-78.287,4.387),(-14.573,-80.331,3.727)]:
    linden(x,d,deck-.15 if d>-83 else -.176,h,1.422,1,True)
for x,d,h in [(-21.13,-44.31,4.276),(-20.53,-51.73,4.887),(-18.59,-59.43,4.281),
              (-20.05,-69.26,4.67),(-18.936,-72.32,5.922),(-21.18,-79.53,5.427),
              (-19.76,-81.414,4.36),(20.469,-78.22,4.876),(18.253,-82.417,4.38),
              (16.214,-85.784,4.952),(20.897,-87.136,5.647)]:
    linden(x,d,deck-.083 if x<0 else -.214,h,1.397,1)
for x,d in [(-21.02,-82.59),(-19.427,-82.46),(-17.977,-82.315)]:
    linden(x,d,deck-.13,3.387,1.627,1,True)
orn.flush('Kampa • linden branches and cast iron lamps')
green.flush('Kampa • leaves')['breeze'] = .39
crowns.flush('Kampa • linden shade',True)['breeze'] = .31

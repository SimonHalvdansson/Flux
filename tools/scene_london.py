"""Tower Bridge from the north bank, with a launch returning up the Thames.

Loaded by landscapes.py. Both camera crops use the same geometry and lights.
"""

from collections import defaultdict
from hillside import aim_camera, color, key, moments

# Look down on the crossing just enough to separate the launch from the
# bascule deck. The towers hide the full bus at both ends of its route.
distance = 232
angle = 11.5
aim_camera(xyz(0,-distance*cos(angle*pi/180),2.45+distance*sin(angle*pi/180)),angle,338)

river = -2.14
bridge_angle = .541
# The crowns are 63 m above the roadway and the central span is 66 m
# between the stonework. The entire crossing uses one local scale.
stone_half = 1.265
half_span = stone_half + (15.839 - 3.547)*33/63
anchorage = half_span + 1.146 + 13.32 - 1.335

# Fittings use local coordinates in each façade. Build them into one mesh per
# material so every mullion, rivet and baluster needn't be its own object.
fittings = defaultdict(lambda: ([], []))


def detail(points, faces, mat):
    vs, fs = fittings[mat]
    start = len(vs)
    vs.extend(points)
    fs.extend(tuple(start+i for i in face) for face in faces)


def assemble(label):
    for mat, (vs, fs) in fittings.items():
        mesh(label+' • '+mat, vs, fs, mat)
    fittings.clear()


sides = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]


def beam(a,b,width,mat,depth=None):
    axis = (b-a).normalized()
    u = axis.cross(up if abs(axis.z)<.94 else xyz(0,1,0)).normalized()
    v = axis.cross(u)
    u *= width/2
    v *= (depth or width)/2
    detail([p+i*u+j*v for p in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],sides,mat)


class Local:
    def __init__(self,origin,angle=0,scale=1):
        self.p, self.angle, self.k = origin, angle, scale
        self.u = xyz(cos(angle),sin(angle),0)*scale
        self.v = xyz(-sin(angle),cos(angle),0)*scale
        self.w = up*scale

    def __call__(self,x,y,z):
        return self.p + self.u*x + self.v*y + self.w*z

    def at(self,x=0,y=0,z=0,turn=0,k=1):
        return Local(self(x,y,z),self.angle+turn,self.k*k)

    def block(self,x,y,z,w,d,h,mat,fillet=None):
        p = self(x,y,z)
        if fillet is not None:
            ob=box(p,(w*self.k,d*self.k,h*self.k),mat,fillet*self.k,self.angle-yaw)
            ob.rotation_euler.y=-atan2(self.u.z,self.k)
            return ob
        a,b,c = self.u*(w/2), self.v*(d/2), self.w*(h/2)
        detail([q+i*a+j*b for q in (p-c,p+c) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],sides,mat)

    def bar(self,a,b,width,mat):
        beam(self(*a),self(*b),width*self.k,mat)

    def spindle(self,x,y,z,r,h,mat,tip=None,n=16):
        return rod(self(x,y,z),self(x,y,z+h),r*self.k,mat,
                   (tip if tip is not None else r)*self.k,n=n)

    def extrude(self,section,y0,y1,mat,solid=False):
        # Counter-clockwise section seen from the front, extruded away.
        n=len(section)
        vs=[self(x,y,z) for y in (y0,y1) for x,z in section]
        fs=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
        fs.extend((j,n+j,n+(j+1)%n,(j+1)%n) for j in range(n))
        if solid:
            return mesh(mat,vs,fs,mat)
        detail(vs,fs,mat)


# London stock stone. Diagonal projection of world coordinates wraps masonry
# courses round both faces of a tower, even where the road passes through it.
def masonry(name,light,dark,angle,width,height):
    m=surface(name,light,.74,texture=(dark,(3,4,7),.029))
    nt=m.node_tree
    geometry=nt.nodes.new('ShaderNodeNewGeometry')
    axes=nt.nodes.new('ShaderNodeCombineXYZ')
    for i,axis in enumerate([xyz(cos(angle)-sin(angle),sin(angle)+cos(angle),0),up]):
        dot=nt.nodes.new('ShaderNodeVectorMath')
        dot.operation='DOT_PRODUCT'
        nt.links.new(geometry.outputs['Position'],dot.inputs[0])
        dot.inputs[1].default_value=axis
        nt.links.new(dot.outputs['Value'],axes.inputs[i])
    brick=nt.nodes.new('ShaderNodeTexBrick')
    nt.links.new(axes.outputs[0],brick.inputs['Vector'])
    for kind,value in [('Scale',1),('Brick Width',width),('Row Height',height),
                       ('Mortar Size',height*.031),('Mortar Smooth',.68),
                       ('Color1',color(light)),('Color2',color(dark)),('Mortar',color('544943'))]:
        brick.inputs[kind].default_value=value
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs[0].default_value=.71
    bs=nt.nodes.get('Principled BSDF')
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    nt.links.new(brick.outputs['Color'],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    return name


ashlar=masonry('Portland stone','dfcbb6','b09c90',bridge_angle,.394,.171)
granite=masonry('Tidal granite','bd9e84','8c776a',bridge_angle,.358,.186)
surface('Dressed limestone','f2e4ca',.64,texture=('c0ae96',(4.3,5.2,4.2),.022))
surface('Tide line','5a5850',.32,texture=('2c3433',(3,5,15),.052))
surface('Chamfer','887767',.74)
surface('Welsh slate','555765',.39,.15,('2b303a',(6,7,13),.024))
surface('Roof seam','777579',.33,.42)
surface('Tower blue','47a7cf',.36,.11,('217bb3',(6,7,12),.007))
surface('Bridge glass','35485a',.24,.41)
surface('Prussian blue','194568',.43,.3)
surface('Cable white','eef3e9',.36,.25)
surface('Gilt','ffb544',.3,.57)
surface('Roundel red','bd2823',.42,.1)
surface('Cast iron','383738',.273,.671,('17181d',(2.41,3.5,6.55),.016))
surface('Antique brass','bb8d49',.287,.547,('684828',(2.45,1.84,3.67),.019))
iron,bronze='Cast iron','Antique brass'
surface('Lead','27313b',.45,.37)
surface('Pavement','826e62',.73)
surface('Road','434044',.76)
surface('Coach red','fe2413',.33,.14,glow=.073)
surface('Bus glass','304657',.271,.274,glow=.221)
surface('Curtain','deb780',.471,.036,glow=.661)
surface('Tyre','171922',.65)
surface('Window light','ffbe72',glow=3.2)
surface('Gaslight','ffbb5f',glow=24)
surface('Ferry lamp','ffac47',glow=38)
surface('Aged brass','866545',.424,.446)
surface('Mooring iron','483a35',.511,.274)
for fixture in ('Ferry lamp','Gaslight'):
    bulb=material(fixture).node_tree.nodes['Principled BSDF']
    key(bulb.inputs['Emission Strength'],'default_value',.127,frames['day'])
trim,lead,slate='Dressed limestone','Lead','Welsh slate'
blue,white,navy='Tower blue','Cable white','Prussian blue'
gilt,shadow='Gilt','Chamfer'

group('10  •  The Thames')
water(river,setback=distance-focus)
water_nodes=material('Fjord').node_tree.nodes
water_nodes['Principled BSDF'].inputs['Roughness'].default_value=.077
water_nodes['Principled BSDF'].inputs['Metallic'].default_value=.593
water_nodes['Bump'].inputs['Distance'].default_value=.083
water_nodes['Color Ramp'].color_ramp.elements[0].color=color('202a3d')
water_nodes['Color Ramp'].color_ramp.elements[1].color=color('53627b')
bridge=Local(xyz(.083,-2.12,river-.639),bridge_angle,.79)


def parapet(f,w,z):
    f.block(0,-.025,z,w,.167,.149,trim)
    for j in range(round(w/.233)):
        x=(j+.5)*w/round(w/.233)-w/2
        f.block(x,-.024,z+.129,.118,.149,.155,trim)


def arch(f,x,z,w,h,lit=False):
    # Twin cusped reveals, leaded lights and a projecting drip mould.
    r=w*.5
    spring=z+h-w*.596
    shape=[(-r,z),(r,z),(r,spring),(.86*r,spring+.42*r),
           (.47*r,spring+.88*r),(0,spring+1.192*r),(-.47*r,spring+.88*r),
           (-.86*r,spring+.42*r),(-r,spring)]
    q=f.at(x)
    q.extrude(shape,-.038,-.009,shadow)
    q.extrude([(.79*a,spring+.87*(b-spring)) for a,b in shape],-.056,-.037,
              'Window light' if lit else 'Bridge glass')
    for j in range(1,len(shape)):
        a,b=shape[j],shape[(j+1)%len(shape)]
        q.bar((a[0],-.063,a[1]),(b[0],-.063,b[1]),.053,trim)
    q.block(0,-.071,(z+spring)/2,.046,.052,spring-z+.15,trim)
    q.block(0,-.074,z+(spring-z)*.43,w*.88,.051,.038,trim)
    q.block(0,-.073,spring-.098,w*.91,.043,.033,lead)
    q.block(0,-.047,z,w+.102,.142,.076,trim)
    for side in (-1,1):
        q.block(side*r,-.089,(z+spring)/2,.061,.082,spring-z,trim)
        q.block(side*r,-.099,spring,.087,.103,.065,trim)
        q.block(side*r*.449,-.072,(z+spring)/2,.012,.022,spring-z,lead)
        q.bar((0,-.078,spring-.021),(side*r*.694,-.078,spring+r*.225),.027,trim)


def frieze(f,w,z):
    f.block(0,-.062,z,w,.207,.095,trim)
    f.block(0,-.037,z-.089,w,.153,.074,shadow)
    for i in range(round(w/.22)):
        x=(i+.5)*w/round(w/.22)-w/2
        f.block(x,-.061,z-.192,.112,.205,.125,trim)


def gable(f,z,width):
    q=f.at(z=z)
    shape=[(-width/2,0),(width/2,0),(width/2,.67),(0,1.92),(-width/2,.67)]
    q.extrude(shape,-.088,.752,ashlar)
    for side in [-1,1]:
        q.bar((0,-.149,1.967),(side*width*.53,-.149,.617),.117,trim)
        arch(q.at(y=-.093),side*.241,.093,.37,.949,side==1)
        q.spindle(side*.505*width,-.137,.509,.049,.51,trim,n=8)
        q.spindle(side*.505*width,-.137,1.019,.061,.22,trim,0,n=8)
    rod(q(0,-.113,1.327),q(0,-.146,1.327),.152,trim,n=16)
    rod(q(0,-.135,1.327),q(0,-.155,1.327),.103,'Bridge glass',n=16)
    q.spindle(0,-.139,1.9,.038,.317,trim,.01,n=8)


def caisson(f,profile,mat):
    # The ends of each massive pier are rounded cutwaters.
    vs=[]
    for h,r,reach in profile:
        for side in (-1,1):
            for j in range(13):
                a=j*pi/12
                vs.append(f(side*r*cos(a),side*(reach+r*.83*sin(a)),h))
    n=26
    fs=[tuple(range(n-1,-1,-1)),tuple(range(len(vs)-n,len(vs)))]
    for j in range(len(profile)-1):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            fs.append((a,b,b+n,a+n))
    mesh('Cutwater',vs,fs,mat)


def tower_core(f):
    caisson(f,[(-.341,1.942,2.65),(.47,1.942,2.65)],'Tide line')
    caisson(f,[(.44,1.921,2.65),(1.301,1.921,2.65),(1.937,1.722,2.251)],granite)
    caisson(f,[(1.937,1.722,2.251),(2.581,1.722,2.251),(2.641,1.782,2.251),
                (3.375,1.771,2.251)],granite)
    caisson(f,[(3.344,1.829,2.258),(3.465,1.829,2.258)],trim)
    for side in [-1,1]:
        f.block(0,side*1.733,4.545,2.53,1.023,2.17,ashlar,.022)
    f.block(0,0,8.87,2.53,4.482,6.54,ashlar,.031)
    # True barrel vault through the tower.
    portal=f.at(-1.265,0,0,-pi/2)
    shape=[(1.225*cos(pi*j/20),4.462+1.152*sin(pi*j/20)) for j in range(20,-1,-1)]
    portal.extrude(shape+[(1.225,5.717),(-1.225,5.717)],0,2.53,shadow,True)
    for x in (-1.168,1.168):
        for y in (-2.177,2.177):
            f.spindle(x,y,6.89,.312,5.94,ashlar,.267)
            f.spindle(x,y,12.811,.331,1.466,slate,.018)
    # Hipped lead roof.
    vs=[]
    for h,w,d in [(12.05,1.27,2.248),(12.487,1.101,1.996),(14.808,.169,.562)]:
        vs.extend(f(i*w,j*d,h) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)])
    fs=[(i+j,i+(j+1)%4,i+(j+1)%4+4,i+j+4) for i in (0,4) for j in range(4)]
    mesh('Lead roof',vs,fs+[(8,9,10,11)],slate)


def tower_finish(f):
    for h,r,reach,mat in [(.427,1.973,2.65,shadow),(1.263,1.953,2.65,granite),
                          (2.069,1.761,2.251,trim),(2.614,1.793,2.251,shadow)]:
        caisson(f,[(h,r,reach),(h+.078,r,reach)],mat)
    for z in [5.99,7.967,9.598,11.976]:
        f.block(0,0,z,2.663,4.638,.104,trim,.016)
        f.block(0,0,z-.099,2.611,4.577,.093,shadow)
    # Pointed lookouts with glazed lanterns, pale blue ironwork, and bronze
    # mooring rings inset in the stone on the river side.
    for sign in (-1,1):
        q=f.at(0,-sign*2.823,3.467,0 if sign==1 else pi)
        q.spindle(0,0,0,.564,.148,ashlar,n=8)
        q.spindle(0,0,.141,.496,.424,'Bridge glass',n=8)
        for i in range(8):
            bay=q.at(turn=i*pi/4)
            bay.block(0,-.479,.362,.276,.031,.273, 'Window light' if i in (0,1,6) else 'Bus glass')
            bay.block(.185,-.483,.347,.04,.042,.429,blue)
        q.spindle(0,0,.553,.571,.107,trim,n=8)
        q.spindle(0,0,.65,.589,.187,slate,.226,n=8)
        q.spindle(0,0,.838,.239,.103,lead,.161,n=8)
        q.spindle(0,0,.942,.052,.171,gilt,.017,n=8)
        for side in (-1,1):
            x=side*1.028
            q.spindle(x,.01,0,.066,.674,lead,.026,n=8)
            q.spindle(x,.01,.657,.058,.181,'Ferry lamp',.094,n=8)
            q.spindle(x,.01,.836,.117,.134,lead,.017,n=8)
            if sign==1:
                lamp('Pier lamps',q(x,-.264,.689),9.4*f.k,.193,'ffaf54')
        for i in range(-8,9):
            a=i*pi/16
            p=q(1.748*sin(a),.57-1.446*cos(a),.016)
            beam(p,p+up*.261*f.k,.027,lead)
            if i>-8 and i!=-1:
                for h in (.097,.261):
                    beam(prev+up*h*f.k,p+up*h*f.k,.026,bronze)
            prev=p
            if i%3==0:
                x=1.774*sin(a)
                y=.567-1.473*cos(a)
                hole=q.at(x,y,-.383,atan2(.83*sin(a),cos(a)))
                rod(hole(0,0,0),hole(0,-.039,0),.089*f.k,shadow,n=14)
                rod(hole(0,-.022,0),hole(0,-.061,0),.054*f.k,lead,n=12)
        for j in range(-4,5):
            a=j*pi/6.5
            p=q(1.924*sin(a),.174-1.603*cos(a),-2.933)
            rod(p,p+up*.463*f.k,.062*f.k,shadow,n=8)
        # Mooring irons and a vertical service ladder follow the battered
        # pier wall through the high water line.
        for x in (-.919,.919):
            link=q(x,-.827,-.885)
            for j in range(12):
                a=j*pi/6
                b=(j+1)*pi/6
                beam(link+q.u*.106*cos(a)+q.w*.106*sin(a),
                     link+q.u*.106*cos(b)+q.w*.106*sin(b),.031*f.k,'Mooring iron')
            q.block(x,-.741,-.78,.144,.203,.109,'Aged brass')
        ladder=[(-.132,-1.027),(-1.471,-1.012),(-2.172,-1.592),(-3.603,-1.592)]
        for x in (-.513,-.219):
            q.bar((x,-1.027,-.132),(x,-1.027,.284),.031,'Mooring iron')
            q.bar((x,-1.027,.284),(x,-.771,.284),.031,bronze)
            q.bar((x,-.771,.284),(x,-.771,.012),.031,'Mooring iron')
            for (z,y),(h,d) in zip(ladder,ladder[1:]):
                q.bar((x,y,z),(x,d,h),.031,'Mooring iron')
        for (z,y),(h,d) in zip(ladder,ladder[1:]):
            count=round((z-h)/.169)
            for j in range(count):
                q.bar((-.513,y+(d-y)*j/count,z+(h-z)*j/count),
                      (-.219,y+(d-y)*j/count,z+(h-z)*j/count),.031,'Mooring iron')
    for sign in [-1,1]:
        # Broad outer faces and the tall road portal.
        end=f.at(sign*1.265,0,0,sign*pi/2)
        for y in (-1.698,1.698):
            arch(end,y,3.756,.511,1.694)
            end.block(y,-.023,5.347,.431,.086,.491,blue,.017)
            end.block(y,-.088,5.383,.133,.073,.228,gilt)
        for level,h,w,count in [(6.259,1.36,.489,5),(8.249,.986,.467,5),(10.463,1.203,.485,5)]:
            for j in range(count):
                x=(j-(count-1)/2)*.623
                arch(end,x,level,w,h,(j+int(level))%3==0)
        for z in [6.008,9.633,12.017]:
            frieze(end,4.381,z)
        end.block(0,-.119,10.293,3.313,.298,.099,trim)
        end.block(0,-.099,10.187,3.151,.19,.088,shadow)
        for j in range(-3,4):
            x=j*.483
            end.block(x,-.114,9.963,.164,.197,.409,trim)
            end.bar((x,-.239,10.245),(x,-.087,9.871),.117,trim)
        for j in range(-2,3):
            x=j*.621
            end.block(x,-.176,10.527,.057,.116,.403,bronze)
            for z in (10.459,10.681):
                end.block(x,-.202,z,.599,.061,.043,bronze)
        parapet(end,4.15,12.108)
        gable(end,12.126,1.747)
        for i in range(4):
            x=(i-1.5)*.762
            end.block(x,-.093,7.696,.127,.269,2.912,trim)
            end.spindle(x,-.136,9.117,.108,.349,trim,.019,n=8)
        # Ribbed archway and illuminated vault.
        for j in range(3):
            d=-.126+j*.445
            radius=1.208-.052*j
            curve=[(radius*cos(i*pi/16),d,4.46+(radius-.083)*sin(i*pi/16)) for i in range(17)]
            for a,b in zip(curve,curve[1:]):
                end.bar(a,b,.131 if not j else .087,trim if not j else navy)
            for side in (-1,1):
                end.block(side*radius,d,3.969,.127,.117,1.028,trim if not j else blue)
        end.block(0,-.15,5.595,.227,.178,.423,trim,.022)
        for j in range(13):
            a=j*pi/13+.022
            b=(j+1)*pi/13-.022
            section=[(r*cos(t),4.46+(r-.083)*sin(t)) for r,t in
                     [(1.258,a),(1.388,a),(1.388,b),(1.258,b)]]
            end.extrude(section,-.109,-.012,trim)
        end.block(0,-.256,5.596,.142,.088,.241,bronze,.017)
        for side in (-1,1):
            end.block(side*1.219,-.089,4.427,.291,.218,.123,trim)
        # Narrow faces, flanked by the round corner turrets.
        face=f.at(0,sign*2.241,0,pi if sign==1 else 0)
        for z,h in [(3.826,1.682),(6.248,1.286),(8.221,1.065),(10.387,1.22)]:
            for j in [-1,0,1]:
                arch(face,j*.562,z,.48,h,j==0 and z!=8.221)
        for z in [6.01,9.62,12.01]:
            frieze(face,2.469,z)
        parapet(face,2.46,12.106)
        gable(face,12.095,1.461)
        face.block(0,-.121,10.136,.571,.197,.531,shadow,.044)
        for r,y,m in [(.25,-.206,trim),(.209,-.242,gilt),(.149,-.277,navy)]:
            rod(face(0,y,10.124),face(0,y-.047,10.124),r*f.k,m,n=18)
        for i in range(4):
            x,z=.068*cos(pi*i/2),10.124+.068*sin(pi*i/2)
            rod(face(x,-.308,z),face(x,-.34,z),.043*f.k,gilt,n=8)
        for x in (-.571,.571):
            face.block(x,-.117,10.101,.331,.19,.297,trim)
            face.block(x,-.231,10.17,.169,.057,.188,bronze)
            face.bar((x,-.129,10.01),(x,-.322,9.707),.076,trim)
        # Deep mouldings, slender pinnacles and gilt weather vanes.
        for y in (-2.177,2.177):
            x=sign*1.168
            q=f.at(x,y)
            q.spindle(0,0,6.414,.135,.609,trim,.318)
            for z,r in [(6.997,.345),(8.012,.324),(9.584,.367),(9.74,.331),
                        (11.961,.326),(12.727,.338),(12.834,.368)]:
                q.spindle(0,0,z,r,.089,trim)
            for i in range(8):
                a=i*pi/4
                q.bar((.331*cos(a),.331*sin(a),12.869),(0,0,14.307),.021,'Roof seam')
            q.spindle(0,0,14.263,.024,.578,gilt,.008,n=8)
            q.spindle(0,0,14.262,.068,.097,gilt,.05,n=8)
            q.bar((-.111,0,14.569),(.111,0,14.569),.045,gilt)
            for z in [8.55,10.73,12.318]:
                for a in [0,pi/2,pi,pi*1.5]:
                    slot=q.at(turn=a)
                    slot.block(0,-.294,z,.067,.044,.214,lead)
                    slot.block(0,-.304,z-.104,.112,.057,.042,trim)
    for i in range(13):
        for side in (-1,1):
            t=i/6-1
            f.bar((side*1.112,2.003*t,12.481),(side*.172,.555*t,14.77),.022,'Roof seam')
    for sign in (-1,1):
        for j in range(1,12):
            t=j/12
            x=1.114*(1-t)+.171*t
            y=2.003*(1-t)+.557*t
            z=12.48+2.298*t
            f.bar((sign*x,-y,z),(sign*x,y,z),.012,lead)
    f.block(0,0,14.84,.469,1.397,.138,lead,.029)
    for j in [-1,0,1]:
        f.spindle(0,j*.511,14.862,.022,.977 if not j else .441,gilt,n=8)
        if j:
            f.bar((0,j*.534,14.932),(0,0,15.517),.044,gilt)
    f.bar((-.18,0,15.606),(.18,0,15.606),.041,gilt)
    # Warm grazing light across the courses. A softer light picks out the
    # pale stone on the lee side and the pinnacles above the walkway.
    lamp('Gateway',f(0,0,5.072),55*f.k,.48,'ffae51')
    lamp('Gable floodlight',f(2.71,-5.153,6.81),72*f.k,1.841,'ffcd8b',f(0,-2.2,9.14))
    lamp('Lanterns',f(-2.91,-2.931,10.144),61*f.k,1.483,'ffeacd',f(-1.07,.215,12.424))
    lamp('River pier',f(.742,-4.37,2.515),16*f.k,.419,'ffbf76',f(.381,-2.21,3.719))
    # Long, narrow light sources model light spilling from the windows above
    # the masonry. Their specular contribution catches the crests of the waves.
    for x,h,power,height in [(-2.09,3.466,5.2,.811),(-.803,5.615,8.84,1.627),
                             (-.683,8.363,4.35,.899),(1.287,4.266,7.14,1.113)]:
        p=f(x,-4.179,h)
        reflection=lamp('Reflected lanterns',p,power,.138,'ffa238',p+xyz(0,-12,-2.067))
        reflection.data.shape='RECTANGLE'
        reflection.data.size_y=height*f.k
        reflection.visible_diffuse=False
    for side in (-1,1):
        lamp('Masonry uplight',f(side*.778,-2.712,3.681),25*f.k,.214,'ffc077',
             f(side*.587,-2.254,6.056))
        lamp('Tower lantern',f(side*1.59,-.711,6.168),14*f.k,.143,'ffbf6a')
        lamp('High light',f(side*1.548,-1.437,9.313),7.7*f.k,.211,'ffb860')
        lamp('Lower gallery',f(side*.844,-2.643,6.287),6.7*f.k,.122,'ffa657')
        f.block(side*.844,-2.376,6.204,.111,.251,.068,'Ferry lamp')
        f.block(side*.844,-2.37,6.259,.147,.292,.071,lead)
        f.block(side*1.335,-1.484,9.413,.178,.155,.088,'Ferry lamp')


near_tower=bridge.at(-half_span)
far_tower=bridge.at(half_span)
group('09  •  Tower Bridge')
for tower in (near_tower,far_tower):
    tower_core(tower)
group('10  •  Neo-Gothic tracery')
for tower in (near_tower,far_tower):
    tower_finish(tower)
assemble('Turrets and tracery')

# A level road, upper walkways, and abutments share the bridge axes.
south = -half_span + stone_half
north = half_span - stone_half
deck = bridge


def girder(a,b,t,h,width,height,mat,solid=False):
    vs=[deck(s,t+side*width/2,h+v*height/2) for v in (-1,1)
        for s,side in [(a,-1),(b,-1),(b,1),(a,1)]]
    if solid:
        mesh('Bridge span',vs,sides,mat)
    else:
        detail(vs,sides,mat)


def balustrade(a,b,t,h):
    n=round((b-a)*6)
    for j in range(n+1):
        s=a+(b-a)*j/n
        beam(deck(s,t,h),deck(s,t,h+.279),.028 if j%5 else .062,blue)
    for dz,w,mat in [(.067,.034,navy),(.184,.026,white),(.283,.052,blue)]:
        girder(a,b,t,h+dz,w,w,mat)


def chain(sign,t,u,layer):
    start=sign*(half_span+1.146)
    h=3.926+6.099*(1-u)**2-.516*layer
    return deck(start+sign*u*13.32,t,h)


def suspension_rail(sign,t,layer):
    # A continuous rectangular section follows the curve of the chain. One
    # compact mesh per chord preserves the suspension silhouette on mobile.
    vs=[]
    for i in range(33):
        u=i/32
        p=chain(sign,t,u,layer)
        tangent=(chain(sign,t,u+.001,layer)-chain(sign,t,u-.001,layer)).normalized()
        normal=tangent.cross(bridge.v).normalized()
        vs.extend(p+bridge.v*(.071*x)+normal*(.076*y)
                  for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)])
    faces=[(i+j,i+(j+1)%4,i+(j+1)%4+4,i+j+4) for i in range(0,128,4) for j in range(4)]
    mesh('Suspension chain',vs,faces+[(3,2,1,0),(128,129,130,131)],blue)


approach=54
spans=[(-approach,south),(south,north),(north,approach)]
group('09  •  Bascule deck and high-level walkways')
for a,b in spans:
    girder(a,b,0,3.356,3.769,.281,navy,True)
for y in (-1.381,1.381):
    girder(south,north,y,10.091,.791,.956,'Bridge glass',True)
for sign in (-1,1):
    for t in (-1.927,1.927):
        for layer in (0,1):
            suspension_rail(sign,t,layer)

group('10  •  Enamelled steel')
lamp('Twilight fill',xyz(-6.473,-10.12,6.88),151,6.1,'c6d9fa',xyz(.81,0,4.01))
lamp('Bascule wash',xyz(2.67,-8.5,1.816),114,3.1,'ffdfbd',xyz(.18,0,2.717))
lamp('Walkway floodlight',deck(0,-4.12,8.941),19,2.747,'d0e4ff',deck(0,-1.314,10.152))
for a,b in spans:
    girder(a,b,0,3.501,2.31,.072,'Road')
    for i in range(round((b-a)/.91)):
        girder(a+i*.91,a+i*.91+.311,0,3.541,.035,.009,white)
    for side in (-1,1):
        t=side*1.902
        girder(a,b,t*.79,3.545,.759,.109,'Pavement')
        girder(a,b,t,3.446,.109,.142,trim)
        girder(a,b,t,3.271,.094,.193,blue)
        girder(a,b,t,3.144,.17,.106,navy)
        girder(a,b,t,3.585,.16,.066,white)
        balustrade(a,b,t,3.605)
        for j in range(round((b-a)/.749)):
            s=a+(j+.5)*.749
            beam(deck(s,t,3.134),deck(s,t,3.567),.064,blue)
            if j%2==0:
                girder(s-.077,s+.077,t*1.033,3.361,.063,.061,'Window light')
        # Hinged spans with a shallow, curved soffit.
        if a==south:
            def keel(u):
                return 3.054-.978*(abs(u-.5)*2)**1.88
            for j in range(24):
                u,v=j/24,(j+1)/24
                x,y=a+(b-a)*u,a+(b-a)*v
                p,q=deck(x,t,keel(u)),deck(y,t,keel(v))
                beam(p,q,.125,blue)
                beam(p,deck(x,t,3.204),.061,blue)
                if j<12:
                    beam(p,deck(y,t,3.152),.055,white)
                else:
                    beam(q,deck(x,t,3.152),.055,white)
                if j%3==0:
                    beam(p,deck(x,0,keel(u)+.127),.088,navy)

# Paired high-level covered walkways with trussed galleries and gilt crests.
for t in (-1.381,1.381):
    girder(south,north,t,9.577,.963,.149,navy)
    girder(south,north,t,10.601,.924,.134,blue)
    girder(south,north,t,10.682,.952,.064,trim)
    for side in (-1,1):
        edge=t+.424*side
        for h,d,mat in [(9.668,.098,blue),(9.789,.097,white),
                        (10.492,.096,white),(10.561,.079,blue)]:
            girder(south,north,edge,h,.093,d,mat)
        for j in range(18):
            a=south+(north-south)*j/18
            b=south+(north-south)*(j+1)/18
            beam(deck(a,edge,9.583),deck(a,edge,10.631),.074,blue)
            for lo,hi in [(9.817,10.493),(10.493,9.817)]:
                beam(deck(a,edge,lo),deck(b,edge,hi),.051,white)
            girder(a,b,edge,10.161,.046,.034,blue)
            girder((a+b)/2-.034,(a+b)/2+.034,edge,10.161,.091,.096,gilt)
            if j%3==0:
                girder(a-.077,a+.074,edge*1.008,10.081,.143,1.179,trim)
                girder(a-.028,a+.028,edge*1.021,10.069,.149,.881,blue)
    for j in range(8):
        x=south+(north-south)*(j+.5)/8
        beam(deck(x,t-.41,9.488),deck(x,t+.41,9.488),.13,navy)
        girder(x-.174,x+.174,t,9.461,.76,.061,'Window light')
    for j in range(35):
        a=south+(north-south)*j/35
        b=south+(north-south)*(j+1)/35
        for low,high in [(9.411,9.621),(9.621,9.411)]:
            beam(deck(a,t-.402,low),deck(b,t-.402,high),.031,white)
    girder(south,north,t,9.386,.908,.076,blue)
    badge=bridge.at(0,t+(-.528 if t<0 else .528),9.806,0 if t<0 else pi)
    badge.extrude([(-.427,0),(.427,0),(.385,.807),(0,1.14),(-.385,.807)],-.059,.123,trim)
    for side in (-1,1):
        badge.bar((side*.421,-.084,.796),(0,-.084,1.151),.047,gilt)
        badge.spindle(side*.413,0,.703,.046,.441,gilt,.013,n=8)
    for r,d,mat in [(.317,.073,gilt),(.252,.083,navy),(.196,.091,white)]:
        rod(badge(0,-d,.559),badge(0,-d-.028,.559),r*badge.k,mat,n=16)
    badge.block(0,-.131,.555,.078,.045,.37,'Roundel red')
    badge.block(0,-.132,.555,.371,.046,.075,'Roundel red')
    badge.spindle(0,0,1.084,.054,.282,gilt,.008,n=8)

# The four pale blue suspension chains turn down into the shore anchorages.
for sign in (-1,1):
    start=sign*(half_span+1.146)
    for t in (-1.927,1.927):
        def suspension(u,layer=0):
            return chain(sign,t,u,layer)
        for j in range(32):
            u,v=j/32,(j+1)/32
            beam(suspension(u,j%2),suspension(v,1-j%2),.071,white)
            beam(suspension(u,1)-up*.087,suspension(v,1)-up*.087,.036,white)
            if j%2==0:
                s=start+sign*u*13.32
                beam(suspension(u,1),deck(s,t,3.554),.057,white)
                girder(s-.047,s+.047,t,3.481,.181,.556,blue)
                if j<25:
                    beam(suspension(u,1)+up*.05,suspension(u,1)-up*.168,.089,navy)
                    p=suspension(u,1)-up*.021
                    rod(p-bridge.v*.104,p+bridge.v*.104,.041,bronze,n=8)
            if j%6==1 and j<27:
                ball(suspension(u,1),(.047,)*3,'Gaslight')
    f=near_tower if sign<0 else far_tower
    for y in (-1.927,1.927):
        f.block(1.241*sign,y,9.771,.324,.31,.922,navy,.044)
        rod(f(1.287*sign,y-.174,9.851),f(1.287*sign,y+.174,9.851),.138*f.k,gilt,n=16)
    for y in [-1.795,1.795]:
        for j in range(6):
            s=sign*(half_span+2.585+j*2.38)
            p=deck(s,y,3.522)
            rod(p,p+up*.847,.023,lead,n=8)
            rod(p+up*.783,p+up*.968,.078,'Ferry lamp',.102,n=6)
            rod(p+up*.967,p+up*1.054,.129,lead,.014,n=6)
            if y<0 and j%2==0:
                lamp('Suspension lamps',p+up*.741,9.6,.241,'ffb367')

assemble('Riveted ironwork')

# Stone anchorages at the ends of the suspension chains, with stepped
# buttresses, cornice blocks and pairs of blue cast-iron housings.
for sign in (-1,1):
    pier=bridge.at(sign*anchorage)
    group('09  •  Abutment')
    length=approach-anchorage-1.336
    wing=pier.at(sign*(1.336+length/2))
    wing.block(0,0,1.318,length,4.286,3.717,granite,.031)
    pier.block(0,0,.157,3.224,5.376,.808,'Tide line',.067)
    pier.block(0,0,1.846,2.891,5.167,2.694,granite,.063)
    pier.block(0,0,3.254,3.149,5.378,.591,ashlar,.041)
    group('10  •  Chain anchorages')
    # Arched bays continue the masonry beneath the viaduct approaches.
    wing.block(0,0,.213,length,4.414,.621,'Tide line')
    wing.block(0,0,2.877,length,4.463,.194,shadow)
    wing.block(0,0,3.112,length,4.532,.266,trim)
    bays=round(length/3.1)
    for j in range(bays+1):
        x=(j/bays-.5)*length
        wing.block(x,0,1.607,.234,4.494,2.46,ashlar)
        if j<bays:
            arch(wing.at(y=-2.149),x+length/(2*bays),.791,1.086,1.676,j%3==0)
            wing.spindle(x,-2.044,3.258,.061,.863,lead,.034,n=8)
            wing.spindle(x,-2.044,4.119,.072,.171,'Gaslight',.096,n=6)
            wing.spindle(x,-2.044,4.29,.113,.118,lead,.008,n=6)
    pier.block(0,0,.609,3.12,5.301,.183,shadow)
    pier.block(0,0,3.567,3.231,5.447,.152,trim)
    for side in (-1,1):
        pier.block(side*1.184,0,1.794,.389,5.682,2.847,granite,.037)
        pier.block(0,side*2.27,3.993,1.388,.956,.782,ashlar,.029)
        pier.block(0,side*2.241,4.397,1.562,1.039,.179,trim,.021)
        pier.block(0,side*2.373,4.589,1.227,.723,.326,ashlar,.029)
        pier.block(0,side*2.352,4.771,1.287,.878,.137,trim,.022)
        for j in (-1,1):
            pier.spindle(j*.519,side*2.417,4.827,.139,.308,trim,.082,n=8)
            pier.spindle(j*.519,side*2.417,5.124,.097,.211,blue,.013,n=8)
            pier.block(j*.449,side*2.722,3.954,.069,.117,.63,blue)
        pier.block(0,side*2.744,3.946,.67,.071,.328,navy)
        pier.block(0,side*2.793,3.941,.441,.076,.113,gilt)
        face=pier.at(y=side*2.587,turn=pi if side>0 else 0)
        for j in (-1,0,1):
            arch(face,j*.59,1.041,.441,1.142,not j)
        for j in range(11):
            face.block((j-5)*.251,-.118,2.821,.156,.228,.311,trim)
        lamp('Chain house',pier(-.411,side*3.121,3.363),12,.211,'ffb458')
    assemble('Anchorage fittings')


def double_decker(s,t):
    bus=bridge.at(s,t,3.547,k=.761)
    red='Coach red'
    group('09  •  Bus body')
    bus.block(0,0,.808,2.908,.718,1.261,red,.089)
    bus.block(0,0,1.429,2.774,.692,.136,red,.064)
    group('10  •  Saloon windows')
    bus.block(0,0,.823,2.911,.731,.057,'Pearl',.018)
    bus.block(0,0,.229,2.942,.738,.089,lead,.018)
    for side in (-1,1):
        for level,z in enumerate((.611,1.157)):
            for j in range(7):
                x=-1.161+j*.389
                bus.block(x,side*.36,z,.324,.029,.289,'Bus glass',.021)
                bus.block(x,side*.376,z+.078,.306,.018,.021,'Aluminium')
                bus.block(x-.076,side*.382,z-.086,.101,.018,.094,lead)
                if (j+level)%3:
                    bus.block(x,side*.382,z+.116,.286,.012,.034,'Curtain')
                    bus.block(x+.099,side*.378,z-.015,.049,.012,.196,'Curtain')
            for y in (-.151,.151):
                bus.block(side*1.453,y,z,.028,.259,.313,'Bus glass',.011)
        for x in (-.984,.912):
            for r,t1,t2,mat in [(.181,.334,.39,'Tyre'),(.107,.39,.398,'Aluminium'),
                                (.071,.398,.402,red)]:
                rod(bus(x,side*t1,.182),bus(x,side*t2,.182),r*bus.k,mat,n=18)
        bus.block(-1.451,side*.254,.342,.043,.114,.059,'Gaslight')
        bus.block(1.451,side*.262,.329,.038,.072,.051,'Roundel red')
        bus.bar((-1.316,side*.362,.807),(-1.433,side*.491,.742),.029,lead)
        bus.block(-1.449,side*.491,.696,.044,.054,.107,lead)
    # Split windscreen, projecting bonnet and rounded radiator grille.
    bus.block(-1.513,-.139,.396,.199,.371,.359,red,.05)
    bus.block(-1.607,-.108,.396,.037,.241,.253,lead,.018)
    for j in range(4):
        bus.block(-1.631,-.113,.301+.064*j,.017,.218,.014,'Aluminium')
    bus.block(-1.457,0,.891,.042,.559,.147,lead)
    bus.block(-1.484,0,.89,.026,.245,.054,'Curtain')
    bus.block(1.206,-.371,.507,.372,.043,.462,red,.023)
    for x in [1.127,1.297]:
        bus.block(x,-.399,.541,.117,.019,.418,'Bridge glass')
    bus.block(1.203,-.407,.318,.401,.046,.034,'Aluminium')
    lamp('Bus lights',bus(-1.62,-.09,.376),2,.18,'ffe3ae')
    lamp('Cab wash',bus(-.795,-2.258,1.552),11,.477,'ffeacc',bus(0,-.3,1.031))


# Travel from the far tower into the near tower on the downstream lane.
# The visible masonry stands forward of the road. Shift both stops toward
# the far end of the deck to allow the bus to disappear inside each portal.
lane=-.412
start=half_span+.967
end=-half_span+.776
center=.5*(start+end)
before_bus=set(sc.objects)
double_decker(center,lane)
assemble('Double-decker')
for ob in set(sc.objects)-before_bus:
    ob['actor']=True
sc['actor_start']=tuple(bridge(start,lane,3.547))
sc['actor_center']=tuple(bridge(center,lane,3.547))
sc['actor_end']=tuple(bridge(end,lane,3.547))
sc['actor_seconds']=14.0

# River wall and converted warehouses on the opposite shore.
group('11  •  Downriver')
rng.seed(742)
quay_z=-1.182
slab(0,20.466,quay_z-.707,78,18.85,1.392,'Tide line')
city_quay(-38,11.062,38,11.062,quay_z,1.47,.567,rail=False)
city_rail(-38,10.93,38,10.93,quay_z,.257)
for i in range(-17,18):
    for dx in (-.113,.113):
        x=i*2.167+dx+.117
        p=xyz(x,10.647,river-.146)
        rod(p,p+up*.964,.063,'Mooring iron',n=8)
    p=xyz(i*2.167+.117,10.622,river+.816)
    beam(p+xyz(-.28,0,0),p+xyz(.28,0,0),.136,'Mooring iron')
for i in range(24):
    x=-18.31+i*1.594
    city_lamp(x,11.59,quay_z,.715,power=3 if i%3==0 else 0)
    if i%3!=1:
        city_tree(x+.544,11.973,quay_z,rand(1.342,2.063),1.37)
# Leave room for the roadway as it meets the far bank.
x=-20.4
while x<20:
    w=min(rand(1.746,3.544),21.12-x)
    floors=choose([2,3,3,4])
    city_house(x+w/2,13.572,quay_z,w,1.729,floors*rand(.326,.452),
               choose(['brick','redbrick','sandstone','stone']),choose(['flat','hip','gable']),
               floors=floors,bays=round(w/.33),roof_mat='slate',roof_h=rand(.218,.467),
               detail=1,chimney=2,dormers=0,door=False)
    x+=w+.024
for i,pos in enumerate((-37.277,-34.21,-31.143,-28.076,-25.009,-21.942,34.31,37.377)):
    levels = (4,3,4,3,3,4,4,3)[i]
    city_house(pos,13.572,quay_z,3.044,1.729,.386*levels,
               ('redbrick','brick','stone','sandstone','brick')[i%5],('hip','gable','flat')[i%3],
               floors=levels,bays=6+i%3,roof_mat='slate',roof_h=.084 if i%3==2 else .37,
               detail=1,chimney=2,dormers=0,door=False)
for x in [-19.904-1.594*i for i in range(12)]+[29.54+1.594*i for i in range(5)]:
    city_lamp(x,11.59,quay_z,.715,power=0)
    city_tree(x+.49,11.973,quay_z,1.609,1.31)

assemble('Thames mooring beams')

# Cooler, softer glass and brick tones recede into the atmospheric skyline.
def distance_tone(name,base,mist):
    m=surface(name,base,.316,.254)
    bs=m.node_tree.nodes['Principled BSDF']
    for frame,phase in moments:
        hue={'dawn':'b6b2ce','evening':'a5adcc','day':'ccdffb','dusk':'957594','night':'405379'}[phase]
        key(bs.inputs['Emission Color'],'default_value',color(hue),frame)
    bs.inputs['Emission Strength'].default_value=mist
    return name


roofline=distance_tone('Skyline haze','a0aac3',.47)
smoke=distance_tone('London haze','7a8294',.259)
pewter=distance_tone('Pewter glass','526578',.104)
glass=distance_tone('Silvered glass','68829c',.139)
midnight=distance_tone('Curtain wall','28475d',.061)
glint=distance_tone('Glazing bar','9facb8',.137)
surface('Lit office','ffd889',glow=1.72)
surface('Fluorescent','e8ecdf',glow=1.044)


def trading_floor(x,d,w,h,facing):
    f=Local(xyz(x,d,quay_z),facing)
    depth=w*rand(.682,1.277)
    floor=choose([.171,.206,.211,.236])
    levels=round(h/floor)
    h=levels*floor
    shell=choose([pewter,midnight,glass])
    spandrel=choose([smoke,pewter,glint])
    f.block(0,0,h/2,w,depth,h,shell,.016)
    f.block(0,0,h+.127,w*.681,depth*.694,.263,spandrel)
    f.block(0,0,h+.281,w*.726,depth*.733,.047,shell)
    if rand(0,1)>.48:
        f.spindle(w*.228,0,h+.277,.018,rand(.187,.572),pewter,n=6)
    for j in range(2,levels):
        z=floor*j
        f.block(0,0,z,w+.031,depth+.036,.048,spandrel)
        if j%4==0:
            f.block(0,0,z+.041,w+.052,depth+.053,.047,pewter)
        if rand(0,1)>.347:
            side=1 if facing<0 else -1
            for a in range(2):
                u=rand(-.344,.344)
                m=choose(['Fluorescent','Lit office',smoke,midnight,glint,midnight])
                f.block(u*w,-depth*.5,z+floor*.467,w*rand(.094,.27),.014,floor*.493,m)
                if a==1:
                    f.block(side*w*.5,u*depth,z+floor*.465,.014,.163*depth,.464*floor,m)
    for j in range(round(w/.193)):
        f.block((j+.5)*w/round(w/.193)-w/2,-depth/2,h/2,.018,.041,h,spandrel)


for d,mat,min_h,max_h in [(30.91,roofline,1.307,1.971),(24.9,smoke,1.619,2.894)]:
    for i in range(-13,58):
        x=i*.891-19.55
        recess=exp(-.077*x*x)
        f=Local(xyz(x,d-4.01*recess+rand(-1,1.47),quay_z),rand(-.411,.447))
        w,h=rand(.483,1.462),rand(min_h,max_h)
        h*=1-.286*recess
        f.block(0,0,(h-1.327)/2,w,1.147,h+1.327,mat)
        f.block(.12,0,h+.084,w*.491,.677,.168,mat)
        for j in range(round(h/.262)):
            f.block(0,-.577,j*.262,w,.032,.029,roofline)
        if i%5==0:
            f.block(0,0,h+.249,.036,.044,.565,pewter)
for j in range(-54,150):
    x=(j-47)*.407
    q=Local(xyz(x,34.177,river),.181*cos(j))
    h=1.017+.124*cos(j*3.13)+.273*sin(j*1.91)
    q.block(0,0,h/2,.461,.668,h,roofline)
    if j%4==0:
        q.block(.044,0,h+.088,.117,.089,.187,roofline)
# Only the distant ribbons of low roofs share the horizon. Keep the
# glass, spandrels and lit windows of each closer building at one depth.
assemble('Thames skyline')
for x in [-18.3,-16.2,-14.25,-11.41,-9.86,-8.11,-6.42,-3.68,-1.77,-.14,
          1.337,3.92,6.25,9.825,11.748,13.61,15.775,17.953]:
    h=rand(2.313,3.867)*(1-.279*exp(-.081*x*x))
    trading_floor(x,rand(16.41,18.615),rand(1.33,2.412),h,rand(-.43,.4))

# Keep the silhouettes and the variation of the nearer water independent
# of the rows filling the very edges of the panorama.
river_seed=rng.getstate()
for side in (-1,1):
    for j in range(24):
        tower=Local(xyz(side*(20.08+j*.794),30.1+rand(-.47,.73),river),rand(-.317,.318))
        h=rand(2.479,3.151)
        tower.block(0,0,h/2,1.107,1.018,h,roofline)
        tower.block(.087,0,h+.062,.538,.671,.158,roofline)
    for d,x,w in [(18.21,20.314,2.331),(16.831,22.311,2.041),
                  (17.584,24.578,2.314),(18.112,26.613,2.064),
                  (20.27,28.98,2.31),(21.33,31.417,2.311),(23.497,33.914,2.23),
                  (23.711,36.436,2.337)]:
        trading_floor(side*x,d,w,rand(2.937,4.022),side*.28)
rng.setstate(river_seed)


# Close the channel between the cathedral and London Bridge station.
# Stagger the towers so a change of camera opens up different streets.
# Their steelwork stays cooler than the bridge's Portland limestone.
facade = distance_tone('City blue glass','56829b',.235)
grid = distance_tone('City mullion','b3c3ce',.185)
night_glass = distance_tone('City bottle glass','305265',.147)
ochre = distance_tone('City sandstone','ae8969',.136)


def swiss_re():
    # The diagonal atriums wind around the floors. Model each glass band
    # and its steel ring as continuous strips around the curved envelope.
    base = Local(xyz(-1.79,21.24,quay_z),.154)
    levels, sides = 24, 24
    def point(j,i):
        t = j/levels
        a = (i+.48*j)*2*pi/sides
        radius = (.74+.746*t-.18*t*t)*sqrt(max(.001,1-t**2.38))
        return base(radius*cos(a),radius*sin(a),6.84*t)
    for j in range(levels):
        for i in range(sides):
            a,b,c,d = point(j,i),point(j,i+1),point(j+1,i+1),point(j+1,i)
            m = night_glass if i%4==0 else facade if (i+j)%2 else glass
            detail([a,b,c,d],[(0,1,2),(0,2,3)],m)
            beam(a,d,.018,grid)
            beam(b,d,.013,grid)
            beam(a,b,.023 if j%3==0 else .014,grid)
            if (i*5+3*j)%17==1 and j<18:
                beam(a.lerp(d,.29),b.lerp(c,.29),.048,'Lit office')
    base.spindle(0,0,6.804,.11,.066,grid,.016,n=12)


def wedge(x,d,h,w,turn):
    # A tapered braced tower. The lift shafts stand proud of the flat back.
    tower = Local(xyz(x,d,quay_z),turn)
    def point(t,sign,side):
        return tower(w*(.5 if sign==1 else .32*t-.5),side*.44*w,h*t)
    for side in (-1,1):
        low = [point(0,-1,side),point(0,1,side)]
        high = [point(1,-1,side),point(1,1,side)]
        detail(low+high,[(0,1,3,2) if side<0 else (1,0,2,3)],facade)
        for j in range(5):
            t,u = j/5,(j+1)/5
            a,b = point(t,-1,side),point(t,1,side)
            c,e = point(u,-1,side),point(u,1,side)
            for alpha,beta in ((a,c),(b,e),(a,e),(b,c),(a,b)):
                beam(alpha,beta,.039,grid)
            for k in range(1,5):
                f = k*.2
                beam(a.lerp(c,f),b.lerp(e,f),.027,glint)
        tower.block(.47*w,side*.231*w,.492*h,.213*w,.387*w,.984*h,smoke)
        tower.block(.513*w,side*.231*w,h,.14*w,.203*w,.35,glint)
    for sign in (-1,1):
        detail([point(t,sign,side) for t in (0,1) for side in (-1,1)],
               [(0,1,3,2) if sign==1 else (1,0,2,3)],night_glass)
    detail([point(1,i,j) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)],pewter)


swiss_re()
wedge(.65,21.26,6.03,1.62,-.285)
wedge(-20.4,23.94,4.46,1.76,.343)
for x,d,w,h in [(-23.4,24,1.46,3.83),(-17.54,22.1,2.11,5.26),
                 (-10.22,20.31,1.32,4.11),(-8.86,21.32,1.05,3.31),
                 (-4.13,20.54,1.44,3.38),(2.58,22.04,1.36,4.14),
                 (17.82,23.31,1.49,3.52),(20.34,23.71,1.88,5.69),
                 (22.13,24.68,1.21,4.19),(27.12,25.54,1.67,3.13)]:
    tower = Local(xyz(x,d,quay_z),.284*cos(x*.86))
    curtain = facade if w > 1.5 else smoke if w < 1.26 else glass
    tower.block(0,0,h*.5,w,w*.95,h,curtain)
    tower.block(.08*w,.06,h+.179,w*.78,w*.71,.358,smoke)
    tower.block(.17*w,.13,h+.46,w*.45,w*.52,.23,pewter)
    count = 7 if w>1.5 else 4
    for n in range(count+1):
        tower.block((n/count-.5)*w,-.48*w,h*.5,.041,.062,h,ochre if x<0 else grid)
    for n in range(1,24):
        tower.block(0,0,n*h/24,w+.043,w*.97,.046,glint if n%5 else smoke)
        if (n*7+int(x))%9<3:
            tower.block(.23*w*sin(n*1.5+x),-.48*w,(n+.5)*h/24,w*.32,.02,.069,'Lit office')
    tower.spindle(.246*w,.1,h+.527,.013,.515,smoke,.008,n=5)
assemble('City of London')


def shard():
    # Separate slivers of curtain wall finish at different heights, leaving
    # the split silhouette of the open spire visible against the sky.
    f=Local(xyz(10.34,20.947,quay_z),.058)
    footprint=[(-1.32,-.32),(-.522,-1.13),(.867,-.899),(1.29,-.069),(.513,1.087),(-1.073,.758)]
    crown=[(-.168,.021),(-.086,-.12),(.03,-.117),(.119,-.049),(.018,.12),(-.112,.106)]
    for i,mat in enumerate((pewter,glass,glint,glass,pewter,midnight)):
        def point(t,u):
            a=i
            b=(i+1)%6
            dx,dy=footprint[b][0]-footprint[a][0],footprint[b][1]-footprint[a][1]
            x=footprint[a][0]+dx*u
            y=footprint[a][1]+dy*u
            px=crown[a][0]+u*(crown[b][0]-crown[a][0])
            py=crown[a][1]+u*(crown[b][1]-crown[a][1])
            h=[7.533,7.228,7.656,6.872,7.506,7.157][i]
            return f((1-t)*x+t*px,(1-t)*y+t*py,t*(h-.19*u))
        p,q,r,s=point(0,0),point(0,1),point(1,1),point(1,0)
        detail([p,q,r,s],[(0,1,2,3)],mat)
        beam(p,s,.036,glint)
        beam(q,r,.026,glint)
        for j in range(1,51):
            t=j/50
            beam(point(t,0),point(t,1),.023 if j%4 else .046,glint if j%4==0 else pewter)
            if j%7==4 and j<40:
                beam(point(t,.041),point(t,.704),.029,'Lit office')
        for j in range(1,7):
            beam(point(0,j/7),point(.99,j/7),.011,glint)
        if i%2==0:
            beam(s,s+up*.233,.029,glint)


shard()

# A lead dome and stepped office roofs break up the silhouette at either
# end of the skyline, beyond the bounds of the portrait composition.
dome=Local(xyz(-13.026,15.867,quay_z),-.221)
dome.block(0,0,1.385,3.38,1.873,2.771,pewter,.026)
dome.block(0,0,2.78,3.552,2.021,.19,glint)
for q,w in [(dome.at(y=-.953),3.38),(dome.at(x=1.693,turn=pi/2),1.873)]:
    q.block(0,0,2.673,w+.077,.161,.141,smoke)
    q.block(0,0,1.421,w+.077,.137,.074,glint)
    q.extrude([(-w/2,2.791),(w/2,2.791),(0,3.253)],-.148,.273,smoke)
    for sign in (-1,1):
        q.bar((sign*w/2,-.184,2.793),(0,-.184,3.274),.084,glint)
    n=round(w/.404)
    for i in range(n+1):
        x=w*(i/n-.5)
        q.spindle(x,-.119,.292,.061,2.331,glint,.044,n=8)
        q.block(x,-.121,2.557,.136,.131,.119,glint)
        if i<n:
            q.block(x+w/(2*n),-.032,2.013,.211,.049,.614,
                    'Curtain' if i%4==2 else midnight)
dome.spindle(0,0,2.868,1.077,.18,glint,n=24)
dome.spindle(0,0,3.048,.972,1.131,pewter,n=24)
dome.spindle(0,0,4.154,1.068,.144,glint,n=24)
dome.spindle(0,0,4.271,.86,.261,midnight,n=24)
for j in range(22):
    q=dome.at(turn=j*pi/11)
    q.spindle(0,-.997,3.072,.063,1.077,glint,.055,n=8)
    q.block(0,-.979,3.148,.16,.142,.169,glint)
    if j%5==0:
        q.at(turn=.14).block(0,-.979,3.64,.134,.048,.722,'Curtain')
for j in range(9):
    a,b=j*pi/18,(j+1)*pi/18
    dome.spindle(0,0,4.504+sin(a)*1.057,.872*cos(a),
                 1.057*(sin(b)-sin(a)),midnight,.872*cos(b),n=28)
    for k in range(14):
        q=dome.at(turn=k*pi/7)
        q.bar((.878*cos(a),0,4.504+sin(a)*1.057),
              (.878*cos(b),0,4.504+sin(b)*1.057),.022,smoke)
dome.spindle(0,0,5.54,.209,.355,glint,n=10)
dome.spindle(0,0,5.894,.211,.165,pewter,.081,n=10)
dome.spindle(0,0,6.039,.049,.254,bronze,.027,n=8)
lamp('Cupola',dome(-1.576,-2.334,3.322),12,1.44,'ffe6c5',dome(0,0,4.541))
for j in (-1,1):
    dome.block(j*1.339,0,3.122,.467,.523,1.163,smoke)
    dome.spindle(j*1.339,0,3.697,.266,.495,pewter,.05,n=8)

for x,w,h in [(12.031,1.231,4.794),(13.228,1.212,5.754),(14.399,.931,4.238)]:
    floor=Local(xyz(x,19.91,quay_z),.262)
    floor.block(0,0,h/2,w,1.4,h,pewter)
    floor.block(0,0,h+.122,.919*w,1.013,.243,smoke)
    for j in range(5):
        floor.block(w*(j/4-.5),-.699,h/2,.049,.049,h,glint)
    for level in range(10,round(h/.144)):
        floor.block(0,0,level*.144,w+.027,1.434,.024,smoke)
        if level%6==4:
            floor.block(-.115,-.711,level*.144+.065,w*.431,.027,.036,'Lit office')
        elif level%7==2:
            floor.block(.234,-.711,level*.144+.065,w*.269,.027,.033,'Fluorescent')
    floor.block(.141,0,h+.309,.516*w,.89,.131,pewter)
    if h>5:
        for x0 in (-.21,.26):
            floor.spindle(x0,.08,h+.354,.019,.371,smoke,.012,n=6)
assemble('Cathedral and City offices')

# A timber and enamel river launch with a raised wheelhouse, glazed saloon
# and a curved bow wave. Heading up the Thames into the last of the light.
surface('Mahogany','a85c32',.362,.09,('652f1e',(2,13,5),.019))
surface('Hull enamel','12314b',.29,.26)
surface('Sea glass','d9ecfa',.289,.22,('9b9995',(3,5,4),.011))
surface('Wake','eaf9ff',.291,texture=('72a3ac',(8,6,4),.048),glow=.075)
surface('Saloon pane','d27d3c',.251,.153,glow=2.336)
boat=Local(xyz(1.051,-11.67,river),2.527,.56)
timber, enamel='Mahogany','Sea glass'
group('09  •  River launch')
stations=[(-3.371,.695,.042),(-3.262,.881,.035),(-2.973,.962,.026),
          (-2.451,1.013,.009),(.54,1.027,0),(1.318,1.002,.025),(1.987,.94,.067),
          (2.432,.788,.121),(2.882,.538,.196),(3.29,.219,.286),(3.598,0,.381)]
outline=stations+[(a,-b,h) for a,b,h in reversed(stations[:-1])]
layers=[(-.231,.816,'Hull enamel'),(.102,.919,'Roundel red'),(.159,.942,'Hull enamel'),
        (.497,.982,enamel),(.557,1.01,lead),(.626,1,timber),(.682,.991,timber)]
n=len(outline)
for j,((z,r,m),(h,spread,_)) in enumerate(zip(layers,layers[1:])):
    vs=[boat(x*(.7+.3*scale),y*scale,level+sheer*max(0,level/.682))
        for level,scale in [(z,r),(h,spread)] for x,y,sheer in outline]
    fs=[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    if j==len(layers)-2:
        fs.append(tuple(reversed(range(n,2*n))))
    mesh('Launch hull',vs,fs,m)
boat.block(-.251,0,1.289,5.202,1.639,1.137,enamel,.058)
boat.block(-.25,0,1.917,5.483,1.816,.147,enamel,.064)
boat.block(.822,0,2.414,2.038,1.447,.936,timber,.046)
boat.block(.814,0,2.933,2.237,1.634,.118,enamel,.035)
group('10  •  Launch joinery')
boat.block(-.247,0,.797,5.274,1.691,.218,timber,.031)
boat.block(-.25,0,1.782,5.241,1.687,.183,timber,.025)
boat.block(-1.067,0,1.309,3.746,1.669,.837,timber,.013)
boat.block(.818,0,2.797,2.139,1.534,.109,timber,.034)
boat.block(-.251,0,1.852,5.421,1.801,.056,timber,.021)
for sign in (-1,1):
    for j in range(9):
        x=-2.499+j*.568
        glass_mat='Saloon pane' if j<6 and j!=2 else 'Bridge glass'
        boat.block(x,sign*.836,1.309,.439,.059,.604,glass_mat,.026)
        boat.block(x,sign*.874,1.454,.482,.036,.036,timber)
        boat.block(x-.21,sign*.874,1.311,.044,.045,.603,'Brass')
        if j%3:
            boat.block(x-.132,sign*.872,1.26,.076,.017,.464,'Window light')
    for j in range(4):
        x=.079+j*.482
        boat.block(x,sign*.729,2.449,.377,.054,.577,
                   'Bridge glass' if j==2 else 'Saloon pane',.021)
        boat.block(x,sign*.765,2.557,.361,.029,.027,timber)
    for j in range(3):
        y=(j-1)*.459
        boat.block(-.28+sign*2.668,y,1.293,.082,.33,.578,
                   'Saloon pane' if j==1 else 'Bridge glass',.029)
        boat.block(.823+sign*1.021,y,2.446,.047,.352,.528,'Bridge glass',.014)
        boat.block(-2.992,y,1.419,.031,.353,.037,timber)
    # Open decks, rails, fenders and navigation lamps.
    for j in range(8):
        x=-2.956+.384*j
        boat.bar((x,sign*.787,1.981),(x,sign*.787,2.296),.026,lead)
    boat.bar((-2.956,sign*.787,2.294),(-.271,sign*.787,2.294),.042,timber)
    for j in range(7):
        x=-3.241+.462*j
        boat.bar((x,sign*.973,.672),(x,sign*.973,1.098),.027,white)
    boat.bar((-3.241,sign*.973,1.096),(-.468,sign*.973,1.096),.037,timber)
    boat.bar((-3.241,sign*.973,.863),(-.468,sign*.973,.863),.024,lead)
    # Lifebuoy with four pale grip bands.
    for i in range(16):
        a,b=pi*i/8,pi*(i+1)/8
        boat.bar((-1.994+.204*cos(a),sign*.85,2.197+.204*sin(a)),
                 (-1.994+.204*cos(b),sign*.85,2.197+.204*sin(b)),.069,
                 'Coach red' if i%4 else white)
    for x in (-2.693,-1.468,.009,1.411):
        boat.spindle(x,sign*1.036,.463,.071,.411,'Tyre',n=10)
        boat.bar((x,sign*1.03,.723),(x,sign*.846,.993),.022,lead)
    for j in range(3):
        x=1.63+.276*j
        y=.98-j*.041
        rod(boat(x,sign*y,.416),boat(x,sign*(y+.063),.416),.062,bronze,n=12)
        rod(boat(x,sign*(y+.054),.416),boat(x,sign*(y+.071),.416),.042,lead,n=12)
    for j in range(5,len(stations)):
        x,y,sheer=stations[j]
        p=boat(x,sign*y,.666+sheer)
        beam(p,p+up*.352,.027,white)
        if j>5:
            beam(previous,p+up*.352,.039,timber)
        previous=p+up*.352
    lamp('Launch saloon',boat(-.981,sign*1.024,1.427),6,.285,'ffb264')
    ball(boat(1.82,sign*.73,2.862),(.086,)*3,'Gaslight' if sign==1 else 'Roundel red')
for z,r,h,mat in [(1.981,.176,.53,timber),(2.514,.192,.148,lead)]:
    boat.spindle(-.798,0,z,r,h,mat)
boat.spindle(.71,0,2.974,.036,.951,lead,.02)
boat.bar((.428,0,3.504),(.998,0,3.504),.047,lead)
ball(boat(.71,0,3.977),(.069,)*3,'Gaslight')
boat.bar((-3.238,-.973,1.091),(-3.238,.973,1.091),.039,timber)
boat.bar((-3.189,0,.687),(-3.448,0,1.983),.036,lead)
detail([boat(-3.436,0,1.946),boat(-3.407,0,1.672),boat(-3.942,.076,1.688)],[(0,1,2)],'Coach red')
assemble('Launch fittings')

# Breaking wavelets spread out behind the stern, with two foamy wake lines.
for side in (-1,1):
    for j in range(3):
        def bow_wash(u,v):
            t=u/77
            a=3.516-t*11.41
            offset=1.04*(1-(1-t)**19)+t*(1.019+.342*j)+.059*sin(6.84*a+.82*j)
            width=(.082+.046*j)*(1-t**2)
            crest=.026+.051*sin(v*pi/2)-.092*t+rand(-.064,.052)
            return boat(a,side*(offset+width*(v-1)),crest+.032*cos(4.625*a+j))
        grid_mesh('Bow tide',77,2,bow_wash,'Wake').visible_shadow=False
    for j in range(8):
        def stern_wash(u,v):
            t=u/37
            a=-3.183-t*9.391
            offset=.368+j*.099+t*(.401+.042*j)+.107*cos(3.177*a+j)
            return boat(a,side*(offset+v*.141),.053+rand(-.076,.045)-t*.083)
        grid_mesh('Stern wake',37,1,stern_wash,'Wake').visible_shadow=False

# Rain-polished promenade paving and a limestone river wall. The diagonal
# recedes towards the left and keeps the middle of the river open.
group('12  •  Embankment')
bank_angle=-1.036
bank=Local(xyz(0,-58,-1.338),bank_angle,.61)
coping=masonry('Embankment ashlar','c2b09a','877561',bank_angle,1.23,.472)
surface('Lamp base','91887f',.54,texture=('645951',(2.5,2.2,4.7),.045))
surface('Coping stone','d3bdaa',.469,texture=('998679',(1.51,1.33,2.7),.068))
lantern=surface('Lamp glass','e8c692',.293,.056)
graph=lantern.node_tree
bs=graph.nodes['Principled BSDF']
geom=graph.nodes.new('ShaderNodeNewGeometry')
facing=graph.nodes.new('ShaderNodeVectorMath')
facing.operation='DOT_PRODUCT'
graph.links.new(geom.outputs['Normal'],facing.inputs[0])
graph.links.new(geom.outputs['Incoming'],facing.inputs[1])
tint=graph.nodes.new('ShaderNodeMixRGB')
graph.links.new(facing.outputs['Value'],tint.inputs[0])
tint.inputs[1].default_value=color('a6480d')
tint.inputs[2].default_value=color('ffbf65')
graph.links.new(tint.outputs[0],bs.inputs['Emission Color'])
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',
        dict(day=.11,dawn=2.79,evening=3.57,dusk=4.1,night=4.33)[phase],frame)
surface('Wet granite','887777',.163,.244,('453e44',(2.4,1.76,3.61),.017))
surface('Wet flagstone','79685d',.201,.211,('49454a',(2.4,1.66,3.91),.024))
surface('Rain sheen','867d79',.117,.322,('464555',(1.39,1.36,2.83),.011))
for finish in ['Rain sheen','Wet granite','Wet flagstone']:
    graph=material(finish).node_tree
    bs=graph.nodes['Principled BSDF']
    puddles=graph.nodes.new('ShaderNodeMapRange')
    puddles.interpolation_type='SMOOTHERSTEP'
    puddles.inputs['From Min'].default_value=.298
    puddles.inputs['From Max'].default_value=.752
    puddles.inputs['To Min'].default_value=.051
    puddles.inputs['To Max'].default_value=bs.inputs['Roughness'].default_value*1.65
    graph.links.new(graph.nodes['Noise Texture'].outputs['Fac'],puddles.inputs['Value'])
    graph.links.new(puddles.outputs[0],bs.inputs['Roughness'])
# Continue the angled river wall around the lower corners as the eye turns.
bank.block(-24,-31.1,-.877,180,62,1.576,'Basalt',.011)
bank.block(-24,0,-.278,180,.957,2.963,coping,.023)
bank.block(-24,0,.113,180,1.108,.213,'Lamp base',.017)
bank.block(-24,0,1.116,180,1.053,.098,'Lamp base',.013)
for j in range(-14,88):
    a=-89+j*1.777
    bank.block(a,0,1.291,1.754,1.236,.296,'Coping stone',.046)
    if j%5==4:
        bank.block(a,0,.673,1.536,1.303,1.332,coping,.031)
        bank.block(a,0,1.392,1.817,1.446,.348,'Coping stone',.048)
        bank.block(a,-.669,.612,.429,.092,.637,bronze,.031)
        bank.block(a,-.734,.627,.273,.06,.416,'Window light',.031)
        bank.block(a,-.822,.92,.588,.287,.117,iron,.022)
        for x in (-1,0,1):
            bank.block(a+x*.112,-.773,.636,.016,.022,.463,iron)
        lamp('Wall inset',bank(a,-.941,.602),8.71,.312,'ffb159')
for j in range(63):
    y=-1.039-j*.979
    x=-113.91+rand(-1.43,0)
    while x<65.6:
        w=rand(1.187,2.24)
        floor=choose(['Wet granite','Wet flagstone','Wet granite','Rain sheen'])
        z=rand(-.055,-.037)
        # Shallow bevel on each flagstone catches a sliver of reflected light.
        vs=[]
        for dz,bevel in [(-.055,0),(.026,0),(.06,.021)]:
            vs.extend(bank(x+w/2+u*(w/2-.011-bevel),y+v*(.478-bevel),z+dz)
                      for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)])
        faces=[(i+j0,i+(j0+1)%4,i+(j0+1)%4+4,i+j0+4) for i in (0,4) for j0 in range(4)]
        detail(vs,faces+[(8,9,10,11)],floor)
        x+=w
assemble('Flagstones')


def lamp_standard(f):
    for z,w,h,m in [(.207,1.481,.406,coping),(1.02,1.291,1.244,coping),
                    (1.604,1.472,.237,'Coping stone'),(1.793,1.19,.168,iron),
                    (1.914,1.063,.139,iron)]:
        f.block(0,0,z,w,w,h,m,.041)
    # Stepped and fluted cast-iron standard, brass rings and acanthus leaves.
    def lathe(profile,mat,n=24):
        for (z,r),(h,s) in zip(profile,profile[1:]):
            f.spindle(0,0,z,r,h-z,mat,s,n)
    lathe([(1.971,.636),(2.108,.636),(2.193,.547),(2.434,.514),
           (2.711,.381),(3.297,.328),(3.436,.247),(5.726,.162),(5.846,.311),
           (6.029,.227),(6.172,.368),(6.331,.389),(6.54,.532)],iron)
    for z,r,w in [(2.123,.627,.093),(2.44,.548,.12),(2.712,.437,.083),
                  (3.283,.382,.089),(3.489,.303,.083),(5.73,.251,.074),
                  (6.157,.416,.069),(6.485,.578,.094)]:
        f.spindle(0,0,z,r,w,bronze if z in [3.489,5.73] else iron,n=24)
    for j in range(12):
        q=f.at(turn=j*pi/6)
        q.bar((0,-.238,3.494),(0,-.172,5.704),.041,iron)
        q.bar((0,-.379,2.719),(0,-.337,3.271),.058,iron)
    for j in range(6):
        q=f.at(turn=j*pi/3)
        for k in range(13):
            a=.45+4.72*k/13
            b=.45+4.72*(k+1)/13
            q.bar((0,-.397-.138*cos(a),5.928+.295*sin(a)),
                  (0,-.397-.138*cos(b),5.928+.295*sin(b)),.063,iron)
    # Pearl-shaped lantern enclosed by bowed struts and a pressed metal lid.
    profile=[(6.554,.45),(6.677,.647),(7.091,.856),(7.614,.961),(8.016,.942),(8.121,.876)]
    lathe(profile,'Lamp glass',32)
    for j in range(8):
        q=f.at(turn=j*pi/4)
        for (za,ra),(zb,rb) in zip(profile,profile[1:]):
            q.bar((0,-ra,za),(0,-rb,zb),.076,iron)
    lathe([(8.019,1.039),(8.124,1.041),(8.199,.896),(8.261,.84),
           (8.496,.637),(8.673,.316),(8.726,.153),(8.84,.143)],iron,32)
    for j in range(8):
        q=f.at(turn=pi*j/4)
        q.bar((0,-.864,8.247),(0,-.663,8.51),.036,bronze)
        q.bar((0,-.663,8.51),(0,-.325,8.697),.036,bronze)
    lathe([(8.126,1.039),(8.163,1.04)],bronze,32)
    lathe([(8.812,.131),(8.921,.199),(9.037,.126),(9.192,.036)],bronze)
    lathe([(6.65,.65),(6.714,.7)],iron,32)
    lathe([(7.992,.979),(8.034,.977)],bronze,32)
    lamp('Globe',f(0,-.616,6.271),187*f.k*f.k,1.181*f.k,'ffb665')
    lamp('Reflection on wet paving',f(0,-.646,4.22),126*f.k*f.k,.937*f.k,
         'ffa858',f(0,-2.448,.046))


# Keep the lamp standards parallel and evenly spaced along the Embankment.
for i in range(-5,16):
    if i==11:  # Leave the road clear where it crosses the river wall.
        continue
    lamp_standard(bank.at(3.25-i*7.24,-1.653,k=.461))
assemble('Gas lanterns')

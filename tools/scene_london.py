"""Tower Bridge from Butler's Wharf on the south bank, with a launch returning up the Thames.

The camera looks north-north-west, about 328 degrees. The near end of the bridge is its south
end, and the evening sun goes down on the left, beyond the river. The banks of the Pool are
drawn closer together than they are and the skyline is pulled in, both in their true order:
the Shard, City Hall, HMS Belfast, London Bridge with St Paul's above it, the City behind the
middle of the bridge, and the Tower of London in front of its far end.

Coordinates are screen-right, away from the camera and up, in metres. The bridge, its people,
cars and boats are 6.5 times smaller than life. Everything upstream shrinks further.
Loaded by landscapes.py. Both camera crops use the same geometry and lights.
"""

from collections import defaultdict
from math import atan2, exp, hypot, tan
from random import Random
from civic import frieze as hipped, lathe as turned, polygon, rings, saloon, strollers, tyre_offset
from hillside import TreeSpan, aim_camera, color, key, moments

# Look down on the crossing just enough to separate the launch from the
# bascule deck. The towers hide the full bus at both ends of its route.
distance = 232
angle = 11.5
aim_camera(xyz(0,-distance*cos(angle*pi/180),2.45+distance*sin(angle*pi/180)),angle,480)
import backdrop as bd  # reads the camera above
lens = bd.Lens()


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

# Both shores, (x, d) from the near end to London Bridge, rounded at the corners.
def shore(points):
    way=[(x,d) for x,d,*_ in bd._walk(points,1.)]
    def across(d):
        for (a,b),(p,q) in zip(way,way[1:]):
            if b<=d<=q:
                return a+(p-a)*(d-b)/(q-b)
        return way[0][0] if d<way[0][1] else way[-1][0]
    return way,across


south_bank,south_x=shore([(58,-138),(40,-110),(28,-98),(17,-84),(8.2,-70.5),(1.2,-57.5),(-4.2,-45),(-8.4,-33),(-11.9,-22),
                     (-14.5,-13),(-13.4,-7),(-11.2,0),(-10.1,6),(-10.1,11),(-10.9,18),(-11.9,26),(-12.5,38.2)])
north_bank,north_x=shore([(58,-60),(42,-40),(37,-27),(31.5,-17),(25.5,-8.5),(20,-1.5),(15.6,4.3),(14.2,6.35),(8.42,12.58),
                     (5.2,15.6),(2.4,17.1),(-.6,17.9),(-3.6,19.2),(-6.,22.),(-7.4,26.5),(-8.2,32),(-8.4,38.2)])


def pool():
    """The swell of water() between the shores, on a grid that widens with the frame.

    The last tab moves the camera far to the right, so the near water goes on beyond the picture there.
    """
    wet_stone(river)
    near,far,nx,ny=-114,38.4,240,760
    vs,place,fs=[],{},[]
    def node(i,j):
        if (i,j) not in place:
            d=near+(far-near)*j/ny
            x=(i/nx-.5)*2.06*lens.reach(d)
            shear=.54*cos(x*.68+d*.33)+.42*sin(.51*x-.43*d)
            gust=.68+.19*sin(.72*x+.6*d)+.13*sin(.33*x-.78*d)
            z=.023*sin(.39*x+1.64*d+shear)+.012*sin(1.17*x-2.36*d+.81*sin(.48*d))
            z+=gust*(.008*sin(1.03*x+6.95*d+2*shear)+.004*sin(2.41*x-13.7*d+cos(x*2)+shear))
            place[i,j]=len(vs)
            vs.append(xyz(x,d,river+z*(1-.007*max(0,d))))
        return place[i,j]
    for j in range(ny):
        d=near+(far-near)*(j+.5)/ny
        left,right=south_x(d)-1.3,north_x(d)+1.3
        aside=1.+.55*max(0.,1.-(d-near)/110.)
        for i in range(round(nx*(1+aside)/2)):
            if left<((i+.5)/nx-.5)*2.06*lens.reach(d)<right:
                fs.append((node(i,j),node(i+1,j),node(i+1,j+1),node(i,j+1)))
    mesh('Inlet',vs,fs,'Fjord',True)


group('10  •  The Thames')
pool()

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
                        (10.482,.076,white),(10.561,.079,blue)]:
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


# The City, Southwark and everything between them stand on one receding ground.
group('11  •  The Pool of London')
town=bd.City('City of London',1666,near=30.,far=104.,start=-17.,top=.4335,level=-1.15,turn=.47,shrink=.4,
             cell=(7.8,6.4),storey=.37,pitch=.35,street=.46,haze=(.04,.5),paint=80.)
quay_z=-1.15
surface('Ragstone','a3967f',.78,texture=('7d7160',(3,3,5),.03))
surface('Caen stone','f1e8d6',.72,texture=('d2c5ae',(3,3,5),.02))
surface('River wall','a59683',.7,texture=('74695d',(2.2,2.2,3.4),.03))
for stone,course in (('Ragstone',.13),('Caen stone',.12),('River wall',.17)):
    city_bond(material(stone),True,course=course)
lawn=bd._matter('6f8552',town.haze,town.sky,shade=.72,grain=.9)
flags=bd._matter('b0a291',town.haze,town.sky,shade=.84,grain=.8,pools=.3)
red_lamp,street_light=bd._spark('ff4a30',9.),bd._spark('ffc47a',5.)


def stand(b,part,x,y,z=0.,turn=0.,k=1.):
    """Add a turned copy of one batch to another."""
    c,s=k*cos(turn),k*sin(turn)
    n=len(b.vs)
    b.vs.extend((x+u*c-v*s,y+u*s+v*c,z+w*k) for u,v,w in part.vs)
    b.fs.extend(tuple(n+i for i in f) for f in part.fs)
    slots=[b.slots.setdefault(m,len(b.slots)) for m in part.slots]
    b.ids.extend(slots[i] for i in part.ids)


def aloft(u,d,top):
    """Where to stand something at depth d whose tip shall appear at u and top, and how tall it is."""
    x,z=lens.at(u,top,d)
    return x,d,z-town.ground(x,d)


def shoreline(name,way,side,low,high,floor_at):
    """River wall with a coping, and the ground behind it. The river is on the right for side=1."""
    wall,floor=city_parts(),city_parts()
    way=[p for p in way if low<=p[1]<=high]
    for (x,d),(p,q) in zip(way,way[1:]):
        a,b=town.ground(x,d),town.ground(p,q)
        def quad(batch,rows,m):
            batch.face(rows[::side],m)
        quad(wall,[(x,d,river-.75),(p,q,river-.75),(p,q,river+.32),(x,d,river+.32)],'Tide line')
        quad(wall,[(x,d,river+.32),(p,q,river+.32),(p,q,max(b,river+.33)),(x,d,max(a,river+.33))],'River wall')
        o,i=side*.05,-side*.32
        quad(wall,[(x+o,d,a-.07),(p+o,q,b-.07),(p+o,q,b+.05),(x+o,d,a+.05)],'Coping stone')
        quad(wall,[(x+o,d,a+.05),(p+o,q,b+.05),(p+i,q,b+.05),(x+i,d,a+.05)],'Coping stone')
        quad(wall,[(x+i,d,a+.05),(p+i,q,b+.05),(p+i,q,b-.05),(x+i,d,a-.05)],'Coping stone')
        quad(floor,[(x,d,a-.02),(p,q,b-.02),(-side*62,q,b-.02),(-side*62,d,a-.02)],floor_at(d))
    # Timber fenders, wherever the face of the wall can be seen.
    for (x,d),(p,q) in zip(way,way[1:]):
        if side<0 or d>-14:
            top=town.ground(x,d)
            for f in (0,.5):
                wall.block(x+(p-x)*f+side*.07,d+(q-d)*f,(river+top)/2-.12,.075,.085,top-river+.1,'4a3a30')
    wall.draw(name+' • river wall',0,0,0)
    floor.draw(name+' • ground',0,0,0)


def wet(name,tone,dark,size,rough):
    """Paving after a shower, laid along the river. Puddles hold the light of the lamps."""
    m=surface(name,tone,rough,.12,(dark,(2.4,1.7,3.7),.014))
    city_paving(m,*size,-1.21)
    nt=m.node_tree
    puddle=nt.nodes.new('ShaderNodeMapRange')
    puddle.interpolation_type='SMOOTHERSTEP'
    for slot,value in (('From Min',.31),('From Max',.66),('To Min',.07),('To Max',rough*1.5)):
        puddle.inputs[slot].default_value=value
    nt.links.new(nt.nodes['Noise Texture'].outputs['Fac'],puddle.inputs['Value'])
    nt.links.new(puddle.outputs[0],nt.nodes['Principled BSDF'].inputs['Roughness'])


wet('York stone','a08c7c','6f625c',(.62,.36),.3)
wet('Granite setts','81756e','544c4a',(.24,.15),.34)
wet('Courtyard brick','85756a','574a44',(.3,.12),.5)
surface('Coping stone','d3bdaa',.469,texture=('998679',(1.51,1.33,2.7),.068))
shoreline('Southwark',south_bank,1,-137,38.3,lambda d: 'Courtyard brick' if d<-12 else flags)
shoreline('City',north_bank,-1,-59,38.3,lambda d: flags)


def merlons(b,x,y,z,length,along,m,step=.24,h=.12,t=.11):
    n=max(2,round(length/step))
    for i in range(n):
        o=((i+.5)/n-.5)*length
        b.block(x+(o if along else 0),y+(0 if along else o),z+h/2,*((.56*length/n,t) if along else (t,.56*length/n)),h,m)


def castle_walls():
    """Both rings of the Tower of London. x runs downstream along the wharf, y inland."""
    b=city_parts()
    rag='Ragstone'
    def wall(x,y,p,q,h,t=.26):
        w,l=p-x+t,q-y+t
        b.block((x+p)/2,(y+q)/2,h/2,w,l,h,rag)
        for s in (-1,1):
            if w>l: merlons(b,(x+p)/2,y+s*(t/2-.05),h,w,True,rag)
            else: merlons(b,x+s*(t/2-.05),(y+q)/2,h,l,False,rag)
    def keep(x,y,w,l,h):
        b.block(x,y,h/2,w,l,h,rag)
        b.block(x,y,h-.05,w+.06,l+.06,.07,rag)
        for s in (-1,1):
            merlons(b,x,y+s*(l/2-.03),h,w,True,rag,.2)
            merlons(b,x+s*(w/2-.03),y,h,l,False,rag,.2)
        for k in range(2):
            for a,out,span in ((0,l/2,w),(1,w/2,l)):
                for u in (-.24,.24):
                    bd._pane(b,x,y,a*pi/2,out+.006,u*span,(.28+.36*k)*h,.09,.2*h,'honey' if k and u<0 else 'smoke')
    def drum(x,y,r,h):
        turned(b,x,y,[(0,r*1.08),(.16*h,r),(h-.1,r),(h-.1,r*1.07),(h,r*1.07)],rag,14)
        for i in range(9):
            a=i*2*pi/9
            b.block(x+cos(a)*r*.98,y+sin(a)*r*.98,h+.055,.12,.12,.13,rag)
        for a in (-2.2,-1.35,-.5,.35):
            bd._pane(b,x,y,a+pi/2,r*.99,0,.55*h,.08,.24*h,'smoke',steps=2)
    # Low towers face the wharf, taller ones guard the inner ward.
    for line in ((-9.,2.3,5.2,2.3,1.),(5.2,2.3,5.2,14.5,1.),(-7.6,4.7,3.5,4.7,1.7),(3.5,4.7,3.5,13.6,1.7)):
        wall(*line)
    for x,y,w,l,h in ((-5.4,2.35,.8,.7,1.35),(.9,2.35,.75,.7,1.3),(3.1,2.35,.7,.7,1.55),(5.1,2.4,.75,.75,1.35),
                      (-4.3,4.75,.75,.8,2.15),(3.55,8.1,.7,.75,2.2),(3.55,11.,.7,.75,2.2)):
        keep(x,y,w,l,h)
    for x,y,r,h in ((-9.2,2.3,.42,1.7),(-8.3,2.3,.42,1.7),(-2.55,4.7,.62,2.35),(.9,4.7,.46,2.2),(3.5,4.7,.5,2.5),(-7.6,4.7,.45,2.3)):
        drum(x,y,r,h)
    turned(b,.62,4.95,[(2.1,.17),(2.75,.17)],rag,8)
    # St Thomas's Tower stands over the wide water gate.
    gate=-1.35
    b.block(gate,2.3,.72,2.5,.95,1.44,rag)
    merlons(b,gate,1.86,1.44,2.5,True,rag,.2)
    b.block(gate,2.36,1.62,2.2,.7,.36,'e8dcc2')
    hipped(b,gate,2.36,[(1.8,2.36,.86),(2.12,1.9,.05)],'8b5a45')
    for s in (-1,1):
        drum(gate+s*1.28,2.02,.27,1.85)
        for i in range(4):
            b.block(gate+s*(.18+.26*i),2.0,1.62,.045,.03,.36,'5a4436')
    for y,m,w,h in ((1.815,'e3d6bd',1.36,.62),(1.808,'3a3431',1.2,.55)):
        b.face([(gate+u*w/2,y,.04+v*h) for u,v in ((-1,0),(1,0),(1,.45),(.8,.78),(.42,.95),(0,1),(-.42,.95),(-.8,.78),(-1,.45))],m)
    for i in range(7):
        b.block(gate+(i-3)*.17,1.8,.27,.022,.02,.4,'8d6f55')
    # The moat has long been a lawn.
    for x,y,w,l in ((-1.9,1.78,14.4,.6),(6.05,8.2,1.2,12.6),(-2.,8.6,10.6,7.4)):
        b.block(x,y,.012,w,l,.05,lawn)
    return b


def white_tower():
    """William the Conqueror's keep in pale Caen stone, with Wren's windows and the lead caps on its turrets."""
    b=city_parts()
    caen='Caen stone'
    w,l,h,apse=3.7,3.3,3.15,.74
    nave=l/2-.88
    b.block(0,0,h/2,w,l,h,caen)
    b.block(0,0,.12,w+.16,l+.16,.24,caen)
    turned(b,w/2,-nave,[(0,apse),(h-.02,apse)],caen,14)
    for a,span,out in ((0,w,l/2),(1,l,w/2),(2,w,l/2),(3,l,w/2)):
        flat=a%2==0
        for i in range(5):
            u=(i/4-.5)*(span-1.5)
            b.block(*bd._turned(0,0,a*pi/2,u+.2,out+.025),h/2,*((.12,.07) if flat else (.07,.12)),h,caen)
            u,far=(i/4-.5)*(span-1.35),out
            if a==1 and i<2:
                # The chapel of St John bulges out at this corner.
                if i==0: continue
                u,far=-nave,out+apse
            for k,(z,q) in enumerate(((.5,.34),(1.18,.5),(2.02,.62))):
                bd._pane(b,0,0,a*pi/2,far+.012,u,z-.03,.25,q+.06,'fbf5e8')
                bd._pane(b,0,0,a*pi/2,far+.018,u,z,.17,q,'honey' if (i+2*k+a)%4==0 else 'smoke')
        merlons(b,*bd._turned(0,0,a*pi/2,0,out-.05),h,span,flat,caen,.23,.14,.1)
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        x,y,top=i*(w/2-.2),j*(l/2-.2),h+.95
        if (i,j)==(1,1):
            turned(b,x,y,[(0,.42),(top,.42)],caen,14)
        else:
            b.block(x,y,top/2,.7,.7,top,caen)
        b.block(x,y,top-.02,.78,.78,.08,caen)
        for a in range(4):
            bd._pane(b,x,y,a*pi/2,.36,0,h+.3,.14,.4,'smoke')
            for s in (-.29,0,.29):
                b.block(*bd._turned(x,y,a*pi/2,s,.35),top+.08,.13,.13,.13,caen)
        turned(b,x,y,[(top+.03,.31),(top+.14,.35),(top+.27,.3),(top+.42,.14),(top+.58,.05),(top+.86,.012)],'8d99a3',10)
        b.block(x,y,top+.8,.05,.05,.05,'bronze')
        b.block(x+.09,y,top+.9,.17,.02,.09,'bronze')
    b.vertical(0,.2,h,h+1.5,.018,'e9e4d8',n=5)
    b.block(.27,.2,h+1.33,.52,.02,.3,'2b4a8c')
    b.block(.27,.2,h+1.33,.53,.026,.07,'c8322b')
    b.block(.27,.2,h+1.33,.08,.026,.31,'c8322b')
    return b


def inner_ward():
    """The Waterloo Block with the Crown Jewels, and the red New Armouries."""
    b=city_parts()
    pale='c9bda6'
    b.block(-1.7,13.4,1.,8.4,1.2,2.,bd.facade(pale,.3,.42,pane=(.42,.6),frame='e9dfc9',lit=.4))
    for s in (-1,1):
        merlons(b,-1.7,13.4+s*.55,2.,8.4,True,pale,.26)
    for x in (-5.9,-2.7,-.7,2.5):
        b.block(x,13.1,1.25,.75,1.2,2.5,pale)
        merlons(b,x,12.55,2.5,.75,True,pale,.2)
    b.block(1.5,8.6,.55,1.05,4.4,1.1,bd.facade('a4583f',.3,.42,pane=(.45,.62),frame='ead9bf',lit=.45))
    hipped(b,1.5,8.6,[(1.1,1.25,4.6),(1.62,.05,3.4)],'6d5a55')
    return b


fort=8.42,12.58,atan2(-.733,.68)
def wharf(x,y):
    return fort[0]+x*cos(fort[2])-y*sin(fort[2]),fort[1]+x*sin(fort[2])+y*cos(fort[2])


for part,x,y,flood in ((castle_walls(),0,0,.14),(white_tower(),-3.5,7.35,.42),(inner_ward(),0,0,.2)):
    bd.put(part,'Tower of London',*wharf(x,y),quay_z,fort[2],haze=.02,flood=flood)
town.reserve(*wharf(-1.5,7.4),17.5,15.6,fort[2])


def loft(b,rows,skin,cap=None):
    """Join outlines of equal length, counterclockwise from above, from bottom to top."""
    n=len(rows[0])
    for low,high in zip(rows,rows[1:]):
        for i in range(n):
            j=(i+1)%n
            b.face([low[i],low[j],high[j],high[i]],skin(i) if callable(skin) else skin)
    if cap:
        b.face(rows[-1],cap)


def beacon(b,x,y,z,r=.05):
    b.block(x,y,z,r,r,r,red_lamp)


def shard(h):
    """Eight leaning panes that never quite meet at the tip."""
    b=city_parts()
    skin=[bd.facade(t,.15,.16,pane=(.98,.7),frame=f,glass=g,lit=.24,glow=1.3) for t,f,g in
          (('8ba3b4','c3d2dc',('7b98ad','a3bccb')),('6f8a9f','9db3c3',('587890','7b9ab0')),('9db3c0','d3dfe5',('8fabbd','b5cad6')))]
    r=.118*h
    plan=[(-.42,-1.),(.36,-1.),(1.,-.34),(1.,.4),(.4,1.),(-.34,1.),(-1.,.36),(-1.,-.4)]
    for k,tip in enumerate((.955,1.,.94,.985,.93,.975,.965,.99)):
        (x,y),(p,q)=plan[k],plan[(k+1)%8]
        s=1-.955*tip
        b.face([(x*r,y*r,0),(p*r,q*r,0),(p*r*s,q*r*s,tip*h),(x*r*s,y*r*s,tip*h)],skin[k%3])
        b.tube((x*r,y*r,0),(x*r*s,y*r*s,tip*h),.012,'d9e4ea',.006,n=3)
    b.vertical(0,0,.8*h,.945*h,.014*h,'honey',.006*h,n=6)
    b.block(.3*r,.9*r,.09*h,2.1*r,1.3*r,.18*h,skin[1])
    beacon(b,0,0,.985*h)
    return b


def city_hall(h):
    """The leaning glass egg. It bends away from the river, to the left."""
    b=city_parts()
    skin=bd.facade('5e7788',.2,.24,pane=(1.1,.6),frame='c4d0d6',glass=('5b7a8c','86a4b4'),lit=.34,glow=1.4)
    rows=[]
    for z,r,lean in ((0,.32,.0),(.09,.4,.02),(.22,.47,.055),(.37,.5,.12),(.52,.485,.2),(.66,.43,.275),(.78,.345,.33),(.88,.24,.365),(.96,.12,.385),(1.,.02,.39)):
        rows.append([((r*cos(a)-lean)*h,.92*r*sin(a)*h,z*h) for a in (i*pi/9 for i in range(18))])
    loft(b,rows,skin,'8ea2ad')
    turned(b,0,0,[(-.05*h,.52*h),(.03*h,.52*h)],'c9bfb0',18)
    return b


def cathedral(h):
    """St Paul's. x points east along the choir, h is the height to the cross."""
    b=city_parts()
    stone,lead,dark='efe5d3','9dabb1','smoke'
    wall=.265*h
    def body(x,y,w,l):
        b.block(x,y,wall/2,w,l,wall,stone)
        for z,t in ((.135*h,.012*h),(wall,.02*h)):
            b.block(x,y,z,w+.014*h,l+.014*h,t,stone)
        hipped(b,x,y,[(wall,w*.92,l*.8),(wall+.045*h,w*.8,.02*h) if w>l else (wall+.045*h,.02*h,l*.8)],lead)
    body(-.06*h,0,1.3*h,.31*h)
    body(0,0,.3*h,.66*h)
    turned(b,.59*h,0,[(0,.12*h),(wall,.12*h)],stone,12)
    for z,q in ((.03*h,.075*h),(.165*h,.07*h)):
        for i in range(12):
            u=(1.24*(i+.5)/12-.68)*h
            if abs(u)>.17*h:
                bd._pane(b,0,0,0,.158*h,u,z,.034*h,q,dark)
        for u in (-.09,0,.09):
            bd._pane(b,0,0,0,.333*h,u*h,z,.034*h,q,dark)
            bd._pane(b,0,0,pi/2,.153*h,(abs(u)-.24)*h,z,.03*h,q,dark)
    # Peristyle, attic, lead dome and lantern.
    turned(b,0,0,[(.25*h,.185*h),(.375*h,.185*h),(.375*h,.158*h),(.52*h,.158*h),(.52*h,.19*h),(.538*h,.19*h),(.538*h,.152*h),(.6*h,.152*h)],stone,20)
    for i in range(20):
        p=bd._turned(0,0,i*pi/10,0,.18*h)
        b.vertical(*p,.375*h,.52*h,.0085*h,'fbf4e6',n=4)
        if i%2==0:
            bd._pane(b,0,0,i*pi/10+pi/20,.157*h,0,.4*h,.026*h,.09*h,dark)
            bd._pane(b,0,0,i*pi/10+pi/20,.152*h,0,.552*h,.022*h,.035*h,dark)
    turned(b,0,0,[(.6*h,.158*h)]+[(.6*h+.205*h*sin(a),.156*h*cos(a)) for a in (.25,.5,.75,1.,1.22)],lead,20)
    turned(b,0,0,[(.785*h,.05*h),(.8*h,.05*h),(.8*h,.034*h),(.875*h,.034*h),(.88*h,.044*h),(.9*h,.03*h),(.935*h,.012*h)],stone,10)
    b.vertical(0,0,.93*h,.955*h,.016*h,'bronze',n=6)
    b.block(0,0,.977*h,.007*h,.007*h,.045*h,'bronze')
    b.block(0,0,.98*h,.028*h,.007*h,.007*h,'bronze')
    # The west front with its portico and two bell towers.
    b.block(-.735*h,0,.12*h,.05*h,.26*h,.24*h,stone)
    polygon(b,[(-.735*h-.03*h,.24*h),(-.735*h+.03*h,.24*h),(-.735*h,.3*h)],-.12*h,.24*h,stone)
    for s in (-1,1):
        x,y=-.69*h,s*.165*h
        bd._shaft(b,x,y,0,.38*h,.105*h,stone,stone,3,'smoke',clock=s<0)
        turned(b,x,y,[(.38*h,.05*h),(.47*h,.05*h),(.475*h,.06*h),(.485*h,.046*h),(.53*h,.034*h),(.545*h,.036*h),(.575*h,.016*h)],stone,8)
        for k in range(8):
            bd._pane(b,x,y,k*pi/4+pi/8,.047*h,0,.395*h,.02*h,.065*h,dark,steps=2)
        b.vertical(x,y,.57*h,.6*h,.007*h,'bronze',n=4)
    return b


def monument(h):
    """Wren's Doric column with the gilded urn of fire."""
    b=city_parts()
    stone='e4d9c4'
    for z,w,t in ((.02,.2,.04),(.1,.155,.13),(.18,.175,.025)):
        b.block(0,0,z*h,w*h,w*h,t*h,stone)
    turned(b,0,0,[(.19*h,.062*h),(.215*h,.05*h),(.5*h,.047*h),(.775*h,.041*h),(.8*h,.058*h),(.815*h,.058*h)],stone,14)
    b.block(0,0,.825*h,.135*h,.135*h,.022*h,stone)
    for i in range(4):
        b.block(*bd._turned(0,0,i*pi/2,0,.062*h),.85*h,*((.125*h,.004*h) if i%2==0 else (.004*h,.125*h)),.034*h,'bronze')
    turned(b,0,0,[(.835*h,.032*h),(.895*h,.032*h),(.9*h,.04*h),(.91*h,.022*h)],stone,10)
    turned(b,0,0,[(.905*h,.014*h),(.925*h,.034*h),(.95*h,.04*h),(.965*h,.026*h),(1.*h,.004*h)],'Gilt',10)
    for i in range(7):
        a=i*2*pi/7
        b.tube((.02*h*cos(a),.02*h*sin(a),.955*h),(.042*h*cos(a),.042*h*sin(a),.99*h),.011*h,'Gilt',.001*h,n=4)
    return b


def fenchurch(h):
    """The Walkie-Talkie leans out over its own feet, with a glazed garden under a curved roof."""
    b=city_parts()
    fins=bd.facade('c2ccd0',.13,.15,pane=(.62,1.1),frame='eef1ef',glass=('36546a','8fb0c2'),lit=.36,glow=1.5)
    glass=bd.facade('6f8b9c',.2,.15,pane=(1.1,.72),frame='b9c9d1',glass=('5f8197','86a7b8'),lit=.3,glow=1.5)
    n=24
    def ring(z,w,l,drop=0.):
        out=[]
        for i in range(n):
            a=(i+.5)*2*pi/n
            c,s=cos(a),sin(a)
            r=(abs(c)**5+abs(s)**5)**(-.2)
            out.append((w/2*r*c,l/2*r*s,z*h-drop*h*(r*c)**2))
        return out
    rows=[ring(z,w*h,l*h) for z,w,l in ((0,.225,.17),(.15,.235,.178),(.35,.26,.19),(.55,.292,.203),(.75,.327,.216),(.9,.352,.224))]
    rows.append(ring(.985,.358*h,.226*h,.045))
    loft(b,rows,lambda i: fins if abs(sin((i+1)*2*pi/n))<.6 else glass)
    loft(b,[ring(.985,.358*h,.226*h,.045),ring(1.,.3*h,.17*h,.03),ring(1.004,.12*h,.05*h,0.)],'b9ccd4','b9ccd4')
    loft(b,[ring(.905,.36*h,.232*h),ring(.965,.364*h,.234*h,.035)],'honey')
    beacon(b,0,0,1.01*h)
    return b


def tower42(h):
    """Three rounded leaves of different height around the lift core, with steel fins."""
    b=city_parts()
    skin=bd.facade('8a939a',.1,.15,pane=(.5,1.1),frame='d9dee0',glass=('27333d','5f7583'),lit=.4,glow=1.5)
    r=.082*h
    for k,top in enumerate((1.,.955,.91)):
        a=2*pi*k/3+.35
        x,y=.075*h*cos(a),.075*h*sin(a)
        plan=[(x+r*cos(a+t),y+r*sin(a+t)) for t in (-2.1,-1.35,-.55,.55,1.35,2.1)]
        loft(b,[[(*p,z) for p in plan] for z in (0,.965*top*h)],skin,'5d666d')
        loft(b,[[(*p,z) for p in plan] for z in (.965*top*h,top*h)],'d6dade','5d666d')
    b.vertical(0,0,0,.985*h,.06*h,'aab3b8',n=6)
    beacon(b,.075*h*cos(.35),.075*h*sin(.35),1.015*h)
    return b


def bishopsgate(h):
    """22 Bishopsgate, the broadest and tallest of the cluster: folded glass with stepped shoulders."""
    b=city_parts()
    skins=[bd.facade(t,.14,.15,pane=(.94,.8),frame=f,glass=g,lit=.3,glow=1.5) for t,f,g in
           (('7c97a9','a9c0cd',('6787a0','8dadbf')),('6a879a','93abba',('527289','7595a9')),('91a9b8','c4d5de',('86a4b6','aac4d1')))]
    w=.128*h
    plan=[(-.9,-.55),(-.35,-.8),(.45,-.72),(.95,-.35),(1.,.35),(.5,.8),(-.4,.82),(-1.,.3)]
    def tier(x,k,z0,z1):
        o=[((p*k+x)*w,q*k*w*.95,0) for p,q in plan]
        loft(b,[[(p,q,z0*h) for p,q,_ in o],[(p,q,z1*h) for p,q,_ in o]],lambda i: skins[i%3],'8497a3')
    tier(0,1.,0,.9)
    tier(.1,.84,.9,.955)
    tier(.16,.62,.955,1.)
    beacon(b,.2*w,0,1.01*h)
    return b


def leadenhall(h):
    """The Cheesegrater. Its south face leans back over the whole height, the lift shafts stand behind."""
    b=city_parts()
    glass=bd.facade('7d97a8',.13,.14,pane=(.96,.76),frame='b9cad4',glass=('6b8ca2','92b1c2'),lit=.34,glow=1.5)
    side=bd.facade('6b8698',.13,.14,pane=(.9,.76),frame='9fb4c1',glass=('4f6f87','7190a5'),lit=.34,glow=1.5)
    w,l,t=.098*h,.32*h,.022*h
    b.face([(-w,-l/2,0),(w,-l/2,0),(w,l/2-t,h),(-w,l/2-t,h)],glass)
    b.face([(w,-l/2,0),(w,l/2,0),(w,l/2,h),(w,l/2-t,h)],side)
    b.face([(-w,l/2,0),(-w,-l/2,0),(-w,l/2-t,h),(-w,l/2,h)],side)
    b.face([(w,l/2,0),(-w,l/2,0),(-w,l/2,h),(w,l/2,h)],side)
    b.face([(-w,l/2-t,h),(w,l/2-t,h),(w,l/2,h),(-w,l/2,h)],'8497a3')
    # Seven-storey bays of the steel frame.
    for k in range(9):
        z=k/8*h
        y=-l/2+(l-t)*k/8-.006
        b.tube((-w,y,z),(w,y,z),.009,'e8edee',n=3)
        if k<8:
            Y,Z=-l/2+(l-t)*(k+1)/8-.006,(k+1)/8*h
            for s in (-1,1):
                b.tube((s*w,y,z),(0,Y,Z) if k%2 else (s*w,Y,Z),.009,'e8edee',n=3)
                if not k%2: b.tube((0,y,z),(s*w,Y,Z),.009,'e8edee',n=3)
    b.block(0,l/2+.03*h,.47*h,1.5*w,.05*h,.94*h,'c9b768')
    for s in (-1,1):
        beacon(b,s*.8*w,l/2,h+.03)
    return b


def scalpel(h):
    """52 Lime Street, folded like paper up to one sharp corner."""
    b=city_parts()
    pale=bd.facade('8fa8b7',.13,.14,pane=(.96,.78),frame='c6d6de',glass=('88a6b8','abc6d4'),lit=.36,glow=1.5)
    dark=bd.facade('5b7487',.13,.14,pane=(.96,.78),frame='8ca3b1',glass=('48677d','64859b'),lit=.36,glow=1.5)
    w,l=.125*h,.115*h
    a,c,e,g=(-w,-l),(w,-l),(w,l),(-w,l)
    tl,tr,br,bl=(-.55*w,-.35*l,.62*h),(.72*w,-.2*l,.865*h),(.9*w,.85*l,h),(-.6*w,.8*l,.73*h)
    b.face([(*a,0),(*c,0),tr],pale)
    b.face([(*a,0),tr,tl],dark)
    b.face([(*c,0),(*e,0),br],dark)
    b.face([(*c,0),br,tr],pale)
    b.face([(*e,0),(*g,0),bl],pale)
    b.face([(*e,0),bl,br],dark)
    b.face([(*g,0),(*a,0),tl],pale)
    b.face([(*g,0),tl,bl],dark)
    b.face([tl,tr,br,bl],'a9bdc8')
    for p,q in (((*a,0),tr),((*c,0),tr),(tr,br),(tl,tr),((*c,0),br),((*a,0),tl)):
        b.tube(p,q,.01,'eef3f4',n=3)
    beacon(b,*br[:2],h+.03)
    return b


def gherkin(h):
    """30 St Mary Axe, with its dark spirals."""
    b=city_parts()
    pale=bd.facade('8aa7b3',.12,.13,pane=(.95,.8),frame='c3d5da',glass=('7698a5','9bbac4'),lit=.32,glow=1.5)
    dark=bd.facade('34505f',.12,.13,pane=(.95,.8),frame='5d7a88',glass=('2a4656','416070'),lit=.2,glow=1.5)
    n=24
    profile=((0,.131),(.07,.139),(.15,.147),(.23,.153),(.31,.1565),(.39,.157),(.47,.154),(.55,.147),(.63,.137),(.71,.122),(.78,.104),(.85,.08),(.91,.055),(.955,.032),(.985,.014),(1.,.002))
    rows=[]
    for k,(z,r) in enumerate(profile):
        rows.append([(r*h*cos((i+.5*k)*2*pi/n),r*h*sin((i+.5*k)*2*pi/n),z*h) for i in range(n)])
    for k,(low,high) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            j=(i+1)%n
            m=('43606f' if k>11 else dark) if i%6<2 else ('9db7c1' if k>12 else pale)
            b.face([low[i],low[j],high[j],high[i]],m)
    beacon(b,0,0,1.004*h,.04)
    return b


def lloyds(h):
    """Service towers of ribbed steel around a glass barrel vault, with blue cranes on top."""
    b=city_parts()
    glass=bd.facade('7a8b96',.15,.14,pane=(.9,.62),frame='c5cfd4',glass=('3f5868','93b0be'),lit=.6,glow=1.5)
    steel=bd.facade('aeb7ba',.3,.07,pane=(1.1,.4),frame='d5dadb',glass=('6f7c84','9fabb1'),lit=0.)
    b.block(0,0,.36*h,.52*h,.36*h,.72*h,glass)
    arc=[(.15*h*cos(i*pi/8),.72*h+.2*h*sin(i*pi/8)) for i in range(9)]
    polygon(b,arc,-.2*h,.4*h,'b7cbd3')
    for x,y,t in ((-.3,-.2,.98),(-.06,-.24,.86),(.3,-.2,1.),(.33,.12,.9),(-.33,.14,.92)):
        b.block(x*h,y*h,t*h/2,.12*h,.12*h,t*h,steel)
        b.block(x*h,y*h,t*h,.15*h,.15*h,.05*h,'d5dadb')
        b.tube((x*h,y*h,t*h),(x*h+.1*h,y*h-.02*h,(t+.11)*h),.008*h,'2f6db3',n=4)
    return b


def office(h,w,l=None,**look):
    return bd.skyscraper(h,w,l,**{**dict(pitch=.14,storey=.16,podium=False,lit=.4),**look})


# From left to right as the camera sees them: (u, depth, top of the frame) and a turn. The Shard
# stands for the whole of Southwark, the rest is the City with its cluster behind the bridge.
def raise_(part,u,d,top,turn=0.,**look):
    x,d,h=aloft(u,d,top)
    town.put(part(h),x,d,turn,**look)


raise_(shard,-8.1,33.,.3775,.3,name='The Shard',haze=.05)
raise_(cathedral,-6.32,58.,.3975,-.78,name='St Paul’s Cathedral',flood=.5,haze=.13)
raise_(monument,-5.38,47.,.4265,.2,name='The Monument',flood=.5,haze=.08)
raise_(fenchurch,-1.55,40.,.3965,.42,name='20 Fenchurch Street',haze=.06)
raise_(tower42,-.52,60.,.395,0.,name='Tower 42',haze=.14)
raise_(bishopsgate,.22,56.,.3745,.3,name='22 Bishopsgate',haze=.12)
raise_(leadenhall,1.0,48.,.3865,-.85,name='Leadenhall Building',haze=.08)
raise_(scalpel,1.78,43.,.3965,-.2,name='The Scalpel',haze=.06)
raise_(lloyds,1.36,42.,.4235,-.3,name='Lloyd’s',haze=.06,flood=.2)
raise_(gherkin,6.2,46.,.3885,0.,name='30 St Mary Axe',haze=.08)
raise_(lambda h: office(h,.7,.55,style='ribbon',crown='mast',tone='a9b7bf'),7.62,60.,.3885,.3,name='Heron Tower',haze=.14)
for u,d,top,w,l,style,crown,tone,turn in (
        (-2.2,86,.4115,.6,.5,'slab','flat','a3988c',.6),(-1.02,92,.4135,.6,.5,'slab','flat','a3988c',.6),
        (-3.1,82,.411,.6,.5,'slab','flat','a3988c',.6),
        (.72,66,.3915,.55,.6,'glass','steps','8ba2b0',.2),(-.1,70,.4065,.7,.5,'fins','flat','9aa7ae',.1),
        (1.62,72,.4045,.6,.5,'ribbon','flat','b7bfc2',.4),(2.7,58,.4,.8,.6,'glass','flat','4a5d6a',.15),
        (3.5,52,.396,.7,.6,'fins','slope','93a7b2',.25),(4.3,60,.402,.6,.6,'glass','flat','7f97a6',.2),
        (6.95,66,.401,.62,.6,'glass','notch','86a0ae',.25),(8.25,72,.4055,.5,.75,'glass','slope','7690a1',.5),
        (8.75,78,.4125,.45,.5,'fins','flat','a8b2b6',.4),(5.3,56,.4195,.8,.7,'round','flat','8aa1ad',.2),
        (-4.2,54,.4225,1.,.7,'stone','flat',None,.4),(-7.2,48,.4405,1.1,.8,'stone','flat',None,.3),
        (10.4,70,.4205,.7,.6,'stone','flat','b8a48e',.3),(12.6,80,.4175,.55,.5,'slab','flat',None,.5),
        (13.4,82,.4185,.55,.5,'slab','flat',None,.5),(16.3,62,.4165,.9,.7,'glass','steps','6f93a8',.3),
        (18.9,74,.4155,.55,.5,'slab','mast','b9b0a4',.4),(20.6,76,.4175,.55,.5,'slab','flat','b9b0a4',.4),
        (-11.5,44,.396,1.15,1.,'stone','twin','a9a49a',.4),(-13.2,58,.4115,.6,.6,'slab','flat',None,.3),
        (-15.1,64,.4055,.7,.6,'glass','sail','7d8f99',.5),(-16.6,60,.4145,.6,.6,'slab','flat','bda38c',.2),
        (-19.4,52,.4175,.8,.6,'slab','flat',None,.4)):
    x,d,h=aloft(u,d,top)
    town.put(office(h,w,l,style=style,crown=crown,tone=tone),x,d,turn)


def custom_house(w=4.4):
    """The long Portland stone front with its raised centre of Ionic columns."""
    b=city_parts()
    stone='e9dcc4'
    for x,l,h in ((0,1.3,1.24),(-1.45,1.6,1.02),(1.45,1.6,1.02)):
        b.block(x,0,h/2,l,1.,h,stone)
        b.block(x,0,h,l+.06,1.06,.06,stone)
        b.block(x,-.52,.36,l,.05,.05,stone)
        hipped(b,x,0,[(h+.03,l*.96,.9),(h+.2,l*.8,.05)],'8c96a0')
        n=5 if l<1.4 else 6
        for i in range(n):
            u=x+((i+.5)/n-.5)*l*.92
            bd._pane(b,u,0,0,.507,0,.08,.13,.22,'honey' if i%3==0 else 'smoke',steps=3)
            bd._pane(b,u,0,0,.507,0,.46,.12,.3,'honey' if i%4==1 else 'cool',steps=3)
            b.block(u,-.505,.88,.1,.01,.12,'smoke')
    for i in range(6):
        b.vertical((i-2.5)*.21,-.6,.42,1.08,.033,'f6ecd8',n=7)
    b.block(0,-.58,1.12,1.24,.2,.09,stone)
    b.block(0,-.58,.39,1.24,.2,.06,stone)
    return b


def billingsgate():
    """The old fish market: yellow brick arcades between two French pavilions, gold fish on the vanes."""
    b=city_parts()
    brick,stone,slate='d1ab6c','ecdfc6','6f7a86'
    b.block(0,0,.5,3.,1.1,1.,brick)
    hipped(b,0,0,[(1.,3.,1.14),(1.34,2.9,.4)],slate)
    for s in (-1,1):
        b.block(s*1.5,0,.62,.62,1.2,1.24,brick)
        hipped(b,s*1.5,0,[(1.24,.7,1.28),(1.6,.42,.9)],slate)
        b.vertical(s*1.5,-.3,1.58,1.84,.016,'bronze',n=4)
        b.block(s*1.5,-.3,1.84,.2,.02,.08,'Gilt')
    for i in range(9):
        u=(i-4)*.29
        bd._pane(b,u,0,0,.556,0,.04,.2,.42,'honey' if i%2 else 'smoke')
        bd._pane(b,u,0,0,.556,0,.58,.15,.28,'cool')
    b.block(0,-.56,.52,3.,.05,.06,stone)
    b.block(0,-.56,.98,3.,.07,.06,stone)
    polygon(b,[(-.42,1.),(.42,1.),(0,1.26)],-.6,.1,stone)
    return b


def trinity_square(h=2.4):
    """The white Edwardian tower of the Port of London, stepped above a rotunda front."""
    b=city_parts()
    stone='f0e8d8'
    skin=bd.facade('e6dcc8',.22,.3,pane=(.4,.62),frame='f5eee0',lit=.4)
    b.block(0,0,.24*h,1.35*h,1.05*h,.48*h,skin)
    b.block(0,0,.49*h,1.39*h,1.09*h,.03*h,stone)
    b.block(0,0,.58*h,.5*h,.46*h,.2*h,stone)
    b.block(0,0,.74*h,.38*h,.34*h,.2*h,stone)
    for a in range(4):
        out=.17*h if a%2==0 else .19*h
        bd._pane(b,0,0,a*pi/2,out+.004*h,0,.66*h,.11*h,.17*h,'smoke')
        for u in (-.15,-.1,.1,.15):
            b.vertical(*bd._turned(0,0,a*pi/2,u*h,out+.012*h),.65*h,.84*h,.012*h,stone,n=5)
    for z,w,t in ((.85,.42,.03),(.89,.32,.05),(.93,.24,.05),(.97,.15,.05)):
        b.block(0,0,z*h,w*h,.9*w*h,t*h,stone)
    turned(b,0,0,[(.99*h,.05*h),(1.03*h,.02*h)],stone,8)
    return b


def wren(h,lead='71807f',stone='e9e0cf'):
    """St Dunstan in the East: a stone needle standing on four flying ribs."""
    b=city_parts()
    bd._shaft(b,0,0,0,.52*h,.16*h,stone,stone,3,'smoke',pointed=True)
    for i in (-1,1):
        for j in (-1,1):
            turned(b,i*.075*h,j*.075*h,[(.52*h,.018*h),(.62*h,.016*h),(.69*h,.002*h)],stone,4,pi/4)
            b.tube((i*.07*h,j*.07*h,.53*h),(i*.02*h,j*.02*h,.67*h),.011*h,stone,n=4)
    turned(b,0,0,[(.655*h,.03*h),(.68*h,.045*h),(.71*h,.034*h),(.985*h,.003*h)],stone,8)
    b.block(0,.34*h,.12*h,.26*h,.5*h,.24*h,stone)
    hipped(b,0,.34*h,[(.24*h,.28*h,.52*h),(.34*h,.02*h,.44*h)],lead)
    return b


def terrace(kinds):
    """A close row of river fronts, (width, depth, height, wall, window look) from left to right."""
    b=city_parts()
    x=-sum(k[0] for k in kinds)/2
    for w,l,h,tone,look in kinds:
        skin=bd.facade(tone,.17,.2,**look)
        b.block(x+w/2,0,h/2,w,l,h,skin)
        b.block(x+w/2,0,h,w+.03,l+.03,.05,bd._shade(tone,.86))
        b.block(x+w*.45,.05,h+.1,w*.5,l*.5,.18,bd._shade(tone,.74))
        x+=w+.05
    return b


glazed=dict(pane=(.94,.78),frame='b9c8d0',glass=('4c6b80','9dbccb'),lit=.5,glow=1.5)
masonry_front=dict(pane=(.5,.62),frame='efe6d4',lit=.42)
ribboned=dict(pane=(1.1,.55),frame='e0dcd2',glass=('30475a','8aa6b6'),lit=.45,glow=1.5)
south_side=lambda d: south_x(d)-1.25
for part,x,d,turn,name,look in (
        # North bank, from the Tower to London Bridge.
        (terrace([(1.,.9,1.2,'d9d2c4',ribboned),(.8,.9,1.45,'8fa5b1',glazed)]),3.35,19.2,-.4,'Three Quays',{}),
        (terrace([(1.15,.9,1.3,'e2dccf',ribboned)]),1.95,19.8,-.34,'Sugar Quay',{}),
        (custom_house(),-.98,20.5,-.34,'Custom House',dict(flood=.4)),
        (billingsgate(),-5.,22.9,-.82,'Old Billingsgate',dict(flood=.35)),
        (terrace([(1.,1.,1.7,'7f98a5',glazed),(1.1,1.,1.9,'e4dac6',masonry_front)]),-6.1,29.6,-1.35,'Northern and Shell',{}),
        (terrace([(1.15,1.1,2.1,'eee6d6',masonry_front)]),-7.0,36.4,-1.4,'Adelaide House',dict(flood=.25)),
        (wren(2.95),-1.15,25.2,.3,'St Dunstan in the East',dict(flood=.4)),
        (bd.church(2.9,wall='d9cbb2',cap='5f6c74',head='helm',roof='6f7a86',storeys=3),-4.7,30.5,.5,'St Magnus the Martyr',dict(flood=.35)),
        (bd.church(2.9,wall='b98a62',cap='copper',head='needle',roof='copper',storeys=3),2.45,23.8,-.6,'All Hallows by the Tower',dict(flood=.35)),
        (trinity_square(),15.9,31.8,-.35,'Trinity Square',dict(flood=.45)),
        (bd.church(3.3,wall='f1e9da',cap='e6dcc9',head='spire',roof='6f7a86',storeys=3),25.6,46.,.4,'Christ Church Spitalfields',dict(flood=.4)),
        # South bank, from the bridge to London Bridge.
        (city_hall(3.05),-11.75,5.4,.1,'City Hall',dict(haze=.03)),
        (terrace([(1.7,1.5,2.15,'7d97a6',glazed),(1.4,1.5,1.9,'93a9b4',glazed)]),south_side(12.4)-1.1,12.4,1.35,'More London',{}),
        (terrace([(1.6,1.6,2.3,'86a0ae',glazed)]),south_side(12.4)-3.9,9.4,1.25,'More London',{}),
        (terrace([(1.5,1.4,2.05,'8aa1ad',glazed)]),south_side(16.8)-1.2,16.6,1.4,'More London',{}),
        (terrace([(1.2,.8,1.3,'c9a273',masonry_front)]),south_side(20.6)-.85,20.3,1.47,'Hay’s Galleria',{}),
        (terrace([(1.2,.8,1.3,'c9a273',masonry_front)]),south_side(23.)-.85,23.1,1.47,'Hay’s Galleria',{}),
        (bd.hall(1.35,1.5,1.45,wall='d9cbb2',roof='9fb6bf',glass='honey'),south_side(21.7)-.85,21.7,1.47,'Hay’s Galleria • vault',{}),
        (terrace([(1.9,1.1,1.5,'d8ccb6',ribboned),(1.6,1.1,1.35,'b98f66',masonry_front)]),south_side(27.)-.9,27.2,1.5,'Cottons Centre',{}),
        (terrace([(1.6,1.2,1.75,'c7a08c',ribboned)]),south_side(33.6)-.9,33.8,1.5,'No 1 London Bridge',{})):
    town.put(part,x,d,turn,name=name,**look)
raise_(lambda h: bd.church(h,spires=0,wall='c9b79c',roof='6f7a86',crossing='tower',head='needle',pointed=True),-7.75,42.5,.4385,.9,name='Southwark Cathedral',flood=.35)


def power_station(h):
    """Tate Modern: a low brick box and one square chimney."""
    b=city_parts()
    brick='94604a'
    b.block(0,0,.13*h,1.7*h,.4*h,.26*h,brick)
    b.block(0,0,.27*h,1.6*h,.24*h,.05*h,'c7dbe2')
    b.block(0,-.2*h,.5*h,.13*h,.13*h,h,brick)
    for u in (-.04,0,.04):
        b.block(u*h,-.266*h,.62*h,.012*h,.01*h,.7*h,'6f4636')
    return b


raise_(power_station,-7.2,63.,.4265,.2,name='Tate Modern',haze=.2)


def london_bridge(a,b):
    """Three flat spans of pale concrete, the plainest crossing on the river."""
    (x,d),(p,q)=a,b
    l=hypot(p-x,q-d)+1.2
    part=city_parts()
    top=town.ground(0,d)+.05-river
    def soffit(u):
        k=min(2,int((u+.5)*3+1e-6))
        mid,half=(k+.5)/3-.5,1/6
        return top-.13-.3*top*min(1.,abs(u-mid)/half)**2.6
    line=[(u*l,soffit(u)) for u in (i/30-.5 for i in range(31))]
    polygon(part,line+[(l/2,top),(-l/2,top)],-.42,.84,'d8cdbb')
    for u in (-1/6,1/6):
        part.block(u*l,0,.14*top,.26,1.0,.9*top,'c3b5a1')
        part.block(u*l,0,-.2,.34,1.1,.5,'8e8272')
    for s in (-1,1):
        part.block(0,s*.42,top+.045,l,.05,.09,'e6dccb')
    for i in range(9):
        u=(i/8-.5)*l*.96
        for s in (-1,1):
            part.vertical(u,s*.4,top,top+.32,.012,'5b5f66',n=4)
            part.block(u,s*.4,top+.33,.05,.05,.05,street_light)
    for i,m in ((-3,'d32f26'),(-1,'2f3a48'),(1,'e9e4d8'),(2,'d32f26')):
        h=.24 if m=='d32f26' else .11
        part.block(i*l*.13,-.16 if i%2 else .16,top+h/2+.03,.42 if h>.2 else .26,.14,h,m)
    return bd.put(part,'London Bridge',(x+p)/2,(d+q)/2,river,atan2(q-d,p-x),haze=.06,flood=.4)


london_bridge((south_x(37.6),37.6),(north_x(37.9),37.9))


# Potters Fields: lawns and plane trees between the bridge and City Hall.
green=city_parts()
green.face([(x,d,quay_z+.012) for x,d in ((-17.8,-6.6),(-14.6,-6.6),(-13.,-1.),(-13.4,2.6),(-14.2,7.2),(-17.8,7.2))],lawn)
green.face([(x,d,quay_z+.024) for x,d in ((-16.6,-6.6),(-16.1,-6.6),(-13.4,2.2),(-14.1,2.2))],flags)
green.face([(x,d,quay_z+.024) for x,d in ((-17.8,3.1),(-13.6,2.2),(-13.6,2.6),(-17.8,3.5))],flags)
green.draw('Potters Fields',0,0,0)
sower=Random(1894)
for x,d in ((-15.1,-5.6),(-14.3,-3.8),(-13.7,-1.9),(-16.,-3.1),(-17.2,-5.3),(-17.4,-1.4),(-15.5,-.2),(-13.6,.9),
            (-17.1,1.9),(-15.2,1.6),(-16.4,4.6),(-14.6,4.2),(-17.3,6.5),(-15.2,6.6)):
    city_tree(x,d,quay_z,sower.uniform(1.35,1.9),1.2,twigs=False)
# Trees and lamps along both quays, in loose groups.
for x_at,side,places in ((south_x,-1,(8.8,10.1,14.6,18.9,19.8,25.,30.4)),(north_x,1,(18.2,23.6,24.8,31.))):
    for d in places:
        city_tree(x_at(d)+side*.72,d,town.ground(0,d),.8*town.size(d)*sower.uniform(.85,1.2),1.2,twigs=False)
    for i in range(9):
        d=(5. if side<0 else 18.)+2.3*i*(1. if side<0 else .85)
        town.spark(x_at(d)+side*.3,d,1.1)
for x in (-2.7,-1.75,-.3,.6):
    city_tree(x,19.3-.33*x,quay_z,.68*sower.uniform(.85,1.2),1.25,twigs=False)
for i in range(10):
    x=-8.6+1.5*i
    if abs(x+1.35)>.9:
        city_tree(*wharf(x,.8),quay_z,sower.uniform(.85,1.15),1.25,twigs=False)
    if i%2:
        town.spark(*wharf(x+.7,.3),1.2)
guns=city_parts()
for i in range(8):
    x=-7.4+1.55*i
    if abs(x+1.35)>.8:
        p,q=wharf(x,.42)
        c,s=sin(fort[2]),-cos(fort[2])
        guns.tube((p-.1*c,q-.1*s,quay_z+.1),(p+.2*c,q+.2*s,quay_z+.13),.035,'iron',.026,n=6)
        guns.block(p,q,quay_z+.05,.1,.1,.09,'7a3c2c')
# Traitors' Gate opens into the river wall below the wharf.
for w,h,m,o in ((1.3,.68,'d8c9ae',.075),(1.12,.6,'2b2a2c',.085)):
    guns.face([(*wharf(-1.35+u*w/2,-o),river-.05+v*h+.12) for u,v in ((-1,-.4),(1,-.4),(1,.5),(.8,.8),(.42,.95),(0,1),(-.42,.95),(-.8,.8),(-1,.5))],m)
for i in range(6):
    p,q=wharf(-1.35+(i-2.5)*.17,-.095)
    guns.block(p,q,river+.28,.02,.02,.5,'8d6f55')
guns.draw('Tower Wharf',0,0,0)
strollers('Tower Wharf • visitors',71,[(*wharf(x,y),quay_z,n) for x,y,n in ((-6.7,.9,3),(-4.2,1.1,2),(-2.6,.6,3),(.2,1.,3),(1.6,.55,2),(3.4,1.1,3),(4.6,.7,2))],
          ('b8402f','e9e2d2','2f5d86','d9a441','4d6b52'),.27)


# The river bends away behind London Bridge, between Southwark and St Paul's.
town.river([(-10.2,36.),(-10.6,41.),(-12.4,46.),(-16.5,50.5),(-24.,54.),(-36.,57.),(-60.,60.)],4.,drop=.5,trees=False)


def ashore(x,d):
    """Where the kit may build: behind the quays and the road over the bridge, outside everything placed by hand."""
    road=(x-.083)*tan(bridge_angle)-2.12
    if d>38.4:
        return True   # the kit keeps to the banks of its own river
    if x<0 and x<south_x(d)+3:
        return x<south_x(d)-1.7 and d>road+3.6 and not (x>-18.2 and d<8.)
    return x>north_x(d)+2.2 and d>max(road+4.2,3.)


def quarters(x,d):
    """Terraces, with slabs of flats farther out. Gardens keep the view of St Paul's open, as the law does."""
    if 44<d<57.5 and abs(lens.see(x,d,0.)[0]+6.2)<1.7:
        return 'park'
    return 'estate' if 50<d<82 and town.rng.random()<.62 else 'quarter'


town.fill(quarters,where=ashore,fit=True,
          walls=('b3946a','c4a983','9c5b42','a9694b','d9cdb8','8a969d','e2d7c3','7b8b97','b9aa96'),
          roofs=('63697a','7a7d84','877f76','565f6b','7c5c4d'),roof=('flat','flat','hip','mansard','flat'),old=('flat','gable','gabled'),
          floors=(3,3,4,4,5),slabs=(4,5,6),parks=.06,squares=.03,leafy=.55,lit=.34,lamps=5,pane=(.42,.52),frame='cfc3b0',
          paving='a0958a',lawn='71855a',glow=.6)
town.stats()

# Only the horizon is painted: Hampstead and Highgate, the ridge towards Alexandra Palace and the last roofs.
heights=bd.hills('Northern Heights',[(-34,.12),(-26,.1),(-21,.16),(-15,.1),(-10,.14),(-7.4,.26),(-4.6,.5),(-3.,.72),(-1.6,.84),(-.7,.8),(.4,.68),(1.8,.6),
                 (3.4,.56),(4.6,.66),(5.7,.72),(6.7,.54),(8.4,.32),(11.,.18),(15.,.2),(19.,.32),(24.,.36),(34.,.3)],d=150.,foot=.4342,haze=.5,lights=36)
bd.hills('Hertfordshire',[(-34,.2),(-22,.26),(-13,.2),(-6,.42),(0,.55),(6,.66),(12,.5),(20,.4),(34,.34)],d=190.,foot=.4342,haze=.74,seed=9)


def palace(w):
    """Alexandra Palace: a long glazed hall with a rose window, and the first television mast."""
    b=city_parts()
    b.block(0,0,.07*w,w,.2*w,.14*w,'c9a585')
    b.block(0,-.02*w,.1*w,.2*w,.24*w,.2*w,'d6b698')
    polygon(b,[(-.11*w,.2*w),(.11*w,.2*w),(0,.27*w)],-.14*w,.24*w,'b7c6cc')
    for s in (-1,1):
        b.block(s*.47*w,0,.1*w,.08*w,.22*w,.2*w,'c9a585')
    b.vertical(.47*w,0,.2*w,.62*w,.012*w,'e4ded2',.004*w,n=4)
    beacon(b,.47*w,0,.63*w,.02*w)
    return b


bd.put(palace(2.1),'Alexandra Palace',*heights.crest(5.5),-.1,haze=.36,paint=True,flood=.3)
bd.put(bd.domed(1.15,.8,cap='copper',wall='d9cbb8'),'St Joseph’s on Highgate Hill',*heights.crest(-.8),0.,haze=.36,paint=True,flood=.2)
x,z=lens.at(-6.95,.4335,112.)
bd.put(bd.tv_tower(2.3,tone='9fb0b8',pods=2,pod=.7,wide=1.5,mast='9fb0b8'),'BT Tower',x,112.,z-.35,haze=.32,paint=True)
x,z=lens.at(5.22,.4345,112.)
bd.put(bd.stadium(1.9,1.4,.42,masts=0,tone='c7d2d8'),'Emirates Stadium',x,112.,z-.1,.2,haze=.3,paint=True)


# A timber and enamel river launch with a raised wheelhouse, glazed saloon
# and a curved bow wave. Heading up the Thames into the last of the light.
surface('Mahogany','a85c32',.362,.09,('652f1e',(2,13,5),.019))
surface('Hull enamel','12314b',.29,.26)
surface('Sea glass','d9ecfa',.289,.22,('9b9995',(3,5,4),.011))
surface('Wake','eaf9ff',.291,texture=('72a3ac',(8,6,4),.048),glow=.075)
surface('Saloon pane','d27d3c',.251,.153,glow=2.336)
boat=Local(xyz(14.1,-24.5,river),2.527,.56)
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


group('12  •  Boats in the Pool')


def hull(b,plan,rows,skins,deck):
    """Loft a hull from (z, scale) rows. plan is counterclockwise from above."""
    ring=[[(x*s,y*s if abs(x)<9 else y,z) for x,y in plan] for z,s in rows]
    loft(b,ring[:2],skins[0])
    for k,(low,high) in enumerate(zip(ring[1:],ring[2:])):
        loft(b,[low,high],skins[min(k+1,len(skins)-1)])
    b.face(ring[-1],deck)


def cruiser(l):
    """HMS Belfast: twelve six-inch guns in four turrets, two funnels, and her Arctic camouflage."""
    b=city_parts()
    light,mid,dark='c6d1d5','93a6b1','5d707d'
    stations=((-.5,.022,.036),(-.47,.034,.036),(-.38,.046,.036),(-.2,.052,.036),(-.02,.053,.037),(.0,.053,.054),(.14,.05,.056),(.28,.039,.06),(.38,.025,.065),(.45,.012,.07),(.5,.001,.075))
    paint=(mid,mid,light,dark,dark,light,mid,dark,light,mid)
    for (x,w,z),(p,v,t),m in zip(stations,stations[1:],paint):
        for s in (-1,1):
            low=[(x*l,s*.82*w*l,-.03*l),(p*l,s*.8*v*l,-.03*l)]
            mean=[(x*l,s*.96*w*l,.008*l),(p*l,s*.94*v*l,.008*l)]
            high=[(p*l,s*v*l,t*l),(x*l,s*w*l,z*l)]
            b.face((low+mean[::-1])[::-s],'2e3338')
            b.face((mean+high)[::-s],m)
        b.face([(x*l,-w*l,z*l),(p*l,-v*l,t*l),(p*l,v*l,t*l),(x*l,w*l,z*l)],'9b9184')
    b.face([(-.5*l,.022*l,.036*l),(-.5*l,-.022*l,.036*l),(-.5*l,-.019*l,-.03*l),(-.5*l,.019*l,-.03*l)],mid)
    b.face([(0,-.053*l,.037*l),(0,.053*l,.037*l),(0,.053*l,.054*l),(0,-.053*l,.054*l)][::-1],mid)
    def house(x,z,a,w,h,m):
        b.block(x*l,0,(z+h/2)*l,a*l,w*l,h*l,m)
    house(.135,.055,.17,.066,.03,light)
    house(.14,.085,.1,.056,.028,mid)
    house(.145,.113,.065,.05,.022,light)
    house(.15,.135,.035,.034,.016,dark)
    house(-.02,.054,.15,.05,.024,mid)
    house(-.15,.036,.11,.062,.034,light)
    house(-.165,.07,.06,.045,.022,mid)
    house(-.225,.036,.05,.045,.028,dark)
    for x,m in ((.05,light),(-.085,mid)):
        turned(b,x*l,0,[(.07*l,.026*l),(.15*l,.023*l)],m,10,stretch=.72)
        turned(b,x*l,0,[(.15*l,.0245*l),(.158*l,.0245*l)],'2e3338',10,stretch=.72)
    for x,top in ((.098,.265),(-.045,.25)):
        for u,v in ((-.016,-.016),(.016,-.016),(0,.018)):
            b.tube(((x+u)*l,v*l,.08*l),(x*l,0,top*l),.0035*l,light,.0018*l,n=4)
        for z,w in ((.17,.03),(.205,.022),(.232,.05)):
            b.tube((x*l,-w*l,z*l),(x*l,w*l,z*l),.0022*l,light,n=3)
        b.block(x*l,0,.186*l,.02*l,.024*l,.012*l,mid)
    for x,z,aft in ((.33,.063,1),(.262,.08,1),(-.292,.056,-1),(-.36,.036,-1)):
        if abs(x)<.3:
            turned(b,x*l,0,[(.035*l,.027*l),(z*l,.027*l)],mid,10)
        b.block(x*l,0,(z+.011)*l,.052*l,.046*l,.022*l,light if x in (.33,-.292) else dark)
        for y in (-.013,0,.013):
            b.tube(((x+aft*.026)*l,y*l,(z+.013)*l),((x+aft*.088)*l,y*l,(z+.03)*l),.0032*l,mid,n=5)
    for x in (.0,-.05,-.1):
        for s in (-1,1):
            b.block(x*l,s*.04*l,.068*l,.026*l,.018*l,.016*l,light)
            b.tube((x*l,s*.045*l,.072*l),((x+.03)*l,s*.05*l,.086*l),.002*l,dark,n=4)
    b.tube((-.495*l,0,.036*l),(-.51*l,0,.09*l),.0018*l,light,n=3)
    b.face([(-.51*l,0,.088*l),(-.545*l,.006*l,.082*l),(-.542*l,.006*l,.062*l),(-.506*l,0,.066*l)],'f4efe6')
    b.face([(-.506*l,.001*l,.066*l),(-.542*l,.007*l,.062*l),(-.545*l,.007*l,.082*l),(-.51*l,.001*l,.088*l)],'d8413a')
    for x,z in ((.12,.125),(.16,.1),(-.02,.085),(-.16,.095),(.3,.066),(-.4,.04),(-.27,.07)):
        for s in (-1,1):
            b.block(x*l,s*.034*l,z*l,.006*l,.006*l,.006*l,street_light)
    return b


def spritsail(l):
    """A Thames sailing barge under rust-red canvas, her sprit across the mainsail."""
    b=city_parts()
    rust,deep='7a3c2b','653022'
    plan=((-.5,-.075),(-.2,-.11),(.2,-.11),(.42,-.07),(.5,0),(.42,.07),(.2,.11),(-.2,.11),(-.5,.075))
    hull(b,[(x*l,y*l) for x,y in plan],((-.03*l,.9),(.012*l,.95),(.062*l,1.),(.072*l,1.01)),('3a3f42','262a2e','e6dcc4'),'a9835a')
    for s in (-1,1):
        b.face([(.05*l,s*.118*l,.06*l),(-.02*l,s*.13*l,-.01*l),(-.11*l,s*.13*l,-.005*l),(-.02*l,s*.118*l,.06*l)][::s],'6f4a34')
        b.face([(.05*l,s*.117*l,.06*l),(-.02*l,s*.129*l,-.01*l),(-.11*l,s*.129*l,-.005*l),(-.02*l,s*.117*l,.06*l)][::-s],'6f4a34')
    b.block(-.02*l,0,.085*l,.4*l,.12*l,.03*l,'5b7a86')
    b.block(-.33*l,0,.095*l,.1*l,.09*l,.05*l,'e6dcc4')
    b.vertical(.2*l,0,.07*l,.82*l,.012*l,'c98f55',.008*l,n=6)
    b.vertical(.2*l,.012*l,.7*l,1.12*l,.008*l,'c98f55',.004*l,n=5)
    b.tube((.19*l,.01*l,.14*l),(-.21*l,.05*l,.93*l),.009*l,'c98f55',.006*l,n=5)
    b.vertical(-.4*l,0,.07*l,.42*l,.007*l,'c98f55',.004*l,n=5)
    def sail(points,m,belly=.03):
        # Fill the middle of each cloth with wind.
        n=len(points)
        mid=tuple(sum(p[i] for p in points)/n+(belly*l if i==1 else 0) for i in range(3))
        for p,q in zip(points,points[1:]+points[:1]):
            b.face([p,q,mid],m)
            b.face([(q[0],q[1]+.002*l,q[2]),(p[0],p[1]+.002*l,p[2]),(mid[0],mid[1]+.002*l,mid[2])],m)
    at=lambda x,y,z:(x*l,y*l,z*l)
    sail([at(.185,.01,.13),at(-.27,.06,.15),at(-.205,.05,.915),at(.185,.01,.68)],rust,.045)
    sail([at(.19,.015,.7),at(-.2,.05,.925),at(.195,.015,1.1)],deep)
    sail([at(.21,.01,.66),at(.215,.03,.12),at(.485,.01,.085)],rust)
    sail([at(-.41,0,.13),at(-.6,.03,.14),at(-.56,.03,.36),at(-.41,0,.39)],deep,.015)
    b.tube((.5*l,0,.08*l),(.2*l,0,.8*l),.0022*l,'5b5450',n=3)
    for s in (-1,1):
        b.tube((.13*l,s*.1*l,.07*l),(.2*l,0,.78*l),.0022*l,'5b5450',n=3)
    return b


def catamaran(l,stripe='2a6fb0'):
    """A Thames Clipper: two slim hulls under a long glazed cabin."""
    b=city_parts()
    for s in (-1,1):
        plan=[(x*l,(s*.085+y)*l) for x,y in ((-.5,-.035),(.3,-.035),(.44,-.018),(.5,0),(.44,.018),(.3,.035),(-.5,.035))]
        loft(b,[[(x*.98,y,-.03*l) for x,y in plan],[(x,y,.025*l) for x,y in plan]],'20303c')
        loft(b,[[(x,y,.025*l) for x,y in plan],[(x,y,.05*l) for x,y in plan]],stripe,'f5f2ea')
    b.block(-.03*l,0,.06*l,.9*l,.235*l,.022*l,'f5f2ea')
    b.block(-.06*l,0,.092*l,.7*l,.215*l,.045*l,'f5f2ea')
    for s in (-1,1):
        for i in range(8):
            b.block((-.36+i*.086)*l,s*.108*l,.094*l,.074*l,.004*l,.026*l,'honey' if i%3 else '22303b')
    b.face([(.292*l,-.09*l,.072*l),(.292*l,.09*l,.072*l),(.262*l,.085*l,.114*l),(.262*l,-.085*l,.114*l)],'22303b')
    b.block(-.08*l,0,.119*l,.68*l,.225*l,.01*l,'f5f2ea')
    b.block(.1*l,0,.138*l,.13*l,.13*l,.034*l,'f5f2ea')
    b.block(.105*l,0,.14*l,.134*l,.134*l,.017*l,'22303b')
    b.block(.095*l,0,.158*l,.15*l,.145*l,.007*l,stripe)
    b.tube((.05*l,-.05*l,.16*l),(.03*l,0,.2*l),.005*l,'f5f2ea',n=4)
    b.tube((.05*l,.05*l,.16*l),(.03*l,0,.2*l),.005*l,'f5f2ea',n=4)
    b.vertical(.03*l,0,.2*l,.24*l,.003*l,'f5f2ea',n=4)
    b.block(.03*l,0,.243*l,.012*l,.012*l,.012*l,street_light)
    return b


def lighter(l,cargo):
    """A dumb barge, its hold covered or heaped."""
    b=city_parts()
    plan=((-.5,-.1),(-.43,-.125),(.43,-.125),(.5,-.1),(.5,.1),(.43,.125),(-.43,.125),(-.5,.1))
    hull(b,[(x*l,y*l) for x,y in plan],((-.03*l,.86),(.01*l,.95),(.062*l,1.),(.07*l,1.)),('5e3b30','2c3136','c7a24a'),'6d5a4c')
    b.block(0,0,.078*l,.78*l,.2*l,.02*l,'51453c')
    for x in (-.46,.46):
        for y in (-.075,.075):
            b.vertical(x*l,y*l,.07*l,.09*l,.009*l,'iron',n=6)
    if cargo=='boxes':
        for i,m in enumerate(('d8a53a','c4562f','d8a53a','3f6f8d')):
            b.block((-.285+.19*i)*l,0,.127*l,.176*l,.17*l,.08*l,m)
    elif cargo=='timber':
        for i in range(5):
            for j in range(3-i//3):
                b.block((-.3+.15*i)*l,(j-1)*.055*l,.1*l,.14*l,.05*l,.034*l,'c99a62')
    else:
        polygon(b,[(-.37*l,.088*l),(.37*l,.088*l),(.33*l,.125*l),(-.33*l,.125*l)],-.09*l,.18*l,cargo)
    b.vertical(.45*l,0,.07*l,.2*l,.004*l,'iron',n=4)
    b.block(.45*l,0,.205*l,.018*l,.018*l,.018*l,street_light)
    return b


def patrol(l):
    """A police launch: dark blue hull, white cabin, chequered band and a blue lamp."""
    b=city_parts()
    plan=((-.5,-.13),(.1,-.15),(.34,-.1),(.5,0),(.34,.1),(.1,.15),(-.5,.13))
    hull(b,[(x*l,y*l) for x,y in plan],((-.04*l,.84),(.03*l,.94),(.1*l,1.),(.112*l,1.)),('20262c','1c3a63','f1eee6'),'b9b4a8')
    b.block(-.02*l,0,.17*l,.42*l,.2*l,.12*l,'f4f1ea')
    b.block(.0*l,0,.2*l,.4*l,.206*l,.05*l,'22303b')
    b.block(-.03*l,0,.238*l,.44*l,.21*l,.014*l,'f4f1ea')
    for s in (-1,1):
        for i in range(8):
            b.block((-.36+i*.065)*l,s*.143*l,.075*l,.034*l,.012*l,.03*l,'f2c230' if i%2 else 'f4f1ea')
        b.tube((-.46*l,s*.12*l,.18*l),(-.26*l,s*.12*l,.18*l),.006*l,'d9dde0',n=4)
    b.vertical(-.12*l,0,.24*l,.42*l,.007*l,'d9dde0',n=4)
    b.block(.05*l,0,.26*l,.03*l,.08*l,.024*l,bd._spark('4f86ff',9.))
    b.block(-.12*l,0,.43*l,.016*l,.016*l,.016*l,street_light)
    b.block(-.3*l,0,.15*l,.07*l,.05*l,.12*l,'2f4d78')
    return b


def afloat(part,name,x,d,turn,haze=0.,trail=0.,beam_=.3):
    """Set a boat on the water. trail draws a wake of that length behind the stern."""
    length=max(v[0] for v in part.vs)
    bd.put(part,name,x,d,river,turn,haze=haze)
    if not trail:
        return
    c,s=cos(turn),sin(turn)
    chop=Random(round(100*x))
    def at(u,v,z):
        return xyz(x+u*c-v*s,d+u*s+v*c,river+z)
    for side in (-1,1):
        for j in range(3):
            def bow(i,k):
                t=i/26
                return at(length*(.86-.9*t)-trail*.45*t,side*(beam_*(.25+.9*min(1.,3*t))+t*(.34+.22*j)*trail*.3+(.05+.03*j)*k*(1-t)),
                          .03-.05*t+chop.uniform(-.012,.012))
            grid_mesh('Bow tide',26,1,bow,'Wake').visible_shadow=False
    def churn(i,k):
        t=i/30
        return at(-length*.96-trail*t,(k/4-.5)*beam_*(1.1+1.1*t)+.05*sin(5*t*trail+k),.02-.04*t+chop.uniform(-.02,.016))
    grid_mesh('Stern wake',30,4,churn,'Wake').visible_shadow=False


afloat(cruiser(5.3),'HMS Belfast',-9.5,26.8,2.3,haze=.04)
afloat(spritsail(2.15),'Sailing barge',-2.05,12.2,2.8,trail=1.8,beam_=.24)
afloat(catamaran(2.5),'Thames Clipper',1.75,13.2,2.75,trail=4.4,beam_=.31)
afloat(patrol(1.6),'Police launch',8.9,-15.6,.3,trail=3.2,beam_=.25)
for x,d,l,turn,cargo in ((-9.6,-14.4,2.6,-1.05,'boxes'),(-8.75,-15.2,2.6,-1.02,'3f6b5a'),(-9.55,-17.6,2.5,-1.1,'timber')):
    afloat(lighter(l,cargo),'Thames lighter',x,d,turn)


# Butler's Wharf. The riverside walk leaves the south end of the bridge and follows the river
# wall towards the camera: lamps, benches and cafés, then the brick warehouses of Shad Thames.
# Everything here keeps the bridge's scale, so a grown person is 27 cm tall.
group('13  •  Butler’s Wharf')
wall=[p for p in south_bank if p[1]<=-12.4][::-1]
so_far=[0.]
for (x,d),(p,q) in zip(wall,wall[1:]):
    so_far.append(so_far[-1]+hypot(p-x,q-d))


def quay(s,t=0.):
    """The point s metres down the river wall from the bridge and t metres back from the water, with the bearing there."""
    k=max(0,min(len(wall)-2,sum(r<=s for r in so_far)-1))
    f=(s-so_far[k])/(so_far[k+1]-so_far[k])
    (a,b),(x,d),(p,q),(e,g)=(wall[max(0,min(len(wall)-1,k+i))] for i in (-1,0,1,2))
    # Blend the bearings of the neighbours, so that rows bend with the wall.
    u,v=(p-a)*(1-f)+(e-x)*f,(q-b)*(1-f)+(g-d)*f
    n=hypot(u,v)
    return x+(p-x)*f+v/n*t,d+(q-d)*f-u/n*t,atan2(v,u)


def strip(b,s0,s1,t0,t1,z,mat,step=1.):
    """Paving between two distances from the water, with its edge."""
    n=max(1,round((s1-s0)/step))
    rows=[[(*quay(s0+(s1-s0)*i/n,t)[:2],z) for t in (t0,t1)] for i in range(n+1)]
    for (a,c),(e,g) in zip(rows,rows[1:]):
        b.face([a,c,g,e],mat)
        for (p,q,_),(u,v,_) in ((a,e),(g,c)):
            b.face([(p,q,quay_z-.03),(p,q,z),(u,v,z),(u,v,quay_z-.03)],mat)


length=so_far[-1]
paths=city_parts()
strip(paths,-.4,length,.3,2.7,quay_z+.02,'York stone',.9)
strip(paths,-.4,length,2.7,2.82,quay_z+.05,'Coping stone',.9)
strip(paths,-.4,length,2.82,7.1,quay_z+.02,'Granite setts',.9)
strip(paths,-.4,length,7.1,7.22,quay_z+.05,'Coping stone',.9)
# Lawns with low kerbs between the young planes.
for i in range(23):
    s=4.95+3.05*i
    if s+2.3<length:
        strip(paths,s,s+2.3,5.85,6.85,quay_z+.05,'Coping stone',.6)
        strip(paths,s+.05,s+2.25,5.9,6.8,quay_z+.062,lawn,.6)
# Iron railing along the edge of the wall, with a chain of posts. It opens at the landing pier,
# the old stairs and the way down to the houseboats.
z=quay_z+.05
pier_gate,stairs,moorings_gate=37.4,47.95,62.9
for i in range(round(length/.62)):
    if any(abs(.62*i+.31-s)<.5 for s in (pier_gate,stairs,moorings_gate)):
        continue
    a,c=quay(.62*i,.14),quay(.62*i+.62,.14)
    paths.vertical(*a[:2],z,z+.2,.011,'iron',n=4)
    paths.block(*a[:2],z+.215,.034,.034,.034,'iron')
    for h in (.07,.13,.19):
        paths.tube((*a[:2],z+h),(*c[:2],z+h),.0065,'iron',n=3)
paths.draw('Butler’s Wharf • walk',0,0,0)


def parasol(cloth,guests=2,rng=rng):
    """A café table under its parasol. The chairs and guests turn to each other."""
    b=city_parts()
    n,r,top=8,.36,.47
    rim=[(r*cos(i*2*pi/n),r*sin(i*2*pi/n),top-.1) for i in range(n)]
    for i in range(n):
        p,q=rim[i],rim[(i+1)%n]
        b.face([p,q,(0,0,top)],cloth)
        b.face([(p[0],p[1],p[2]-.035),(q[0],q[1],q[2]-.035),q,p],cloth)
        b.face([q,p,(0,0,top-.02)],'f1dcb8')
    b.vertical(0,0,0,top+.04,.009,'d9c7a8',n=4)
    b.vertical(0,0,.105,.118,.1,'e9dfcd',n=8)
    b.block(0,0,.14,.03,.03,.03,street_light)
    for i in range(guests):
        a=.6+i*pi*(1 if guests==2 else 2/3)
        x,y=.17*cos(a),.17*sin(a)
        b.block(x,y,.055,.075,.075,.012,'7c4a34')
        b.block(x*1.24,y*1.24,.1,.03+.05*abs(sin(a)),.03+.05*abs(cos(a)),.09,'7c4a34')
        coat=('b5432f','e6dcc8','2e5579','6d8b57','d59c3c')[rng.randrange(5)]
        b.vertical(x,y,.06,.165,.034,coat,.028,n=6)
        b.vertical(x,y,.165,.205,.02,'d19a76',.022,n=6)
        b.vertical(x,y,.195,.215,.024,('3a2a22','c79b62','241f1d')[i%3],.014,n=6)
    return b


def bench():
    b=city_parts()
    for x in (-.2,.2):
        b.block(x,0,.045,.02,.11,.09,'iron')
        b.block(x,.06,.115,.02,.02,.13,'iron')
    for i in range(3):
        b.block(0,-.035+.036*i,.095,.48,.028,.012,'8a5a3a')
    for z in (.13,.165):
        b.block(0,.07,z,.48,.012,.025,'8a5a3a')
    return b


def trough(w=.8):
    """An oak planter with clipped box and lavender."""
    b=city_parts()
    b.block(0,0,.065,w,.2,.13,'6f5846')
    for z in (.035,.1):
        b.block(0,0,z,w+.012,.212,.01,'4c4a48')
    seed=Random(round(w*100))
    n=round(w/.13)
    for i in range(n):
        x=((i+.5)/n-.5)*(w-.06)
        r=seed.uniform(.07,.095)
        turned(b,x,seed.uniform(-.02,.02),[(.12,r*.7),(.12+r*.7,r),(.12+1.5*r,r*.72),(.12+1.9*r,r*.12)],('55703f','6d8a4c','7e78a6')[i%3],7,seed.uniform(0,1))
    return b


def cyclist(coat,frame):
    """Someone on a bicycle, riding towards +x."""
    b=city_parts()
    for x in (-.085,.085):
        for i in range(12):
            a,c=i*pi/6,(i+1)*pi/6
            b.tube((x+.054*cos(a),0,.057+.054*sin(a)),(x+.054*cos(c),0,.057+.054*sin(c)),.0045,'22242a',n=3)
        for i in range(4):
            a=i*pi/4+.3
            b.tube((x-.052*cos(a),0,.057-.052*sin(a)),(x+.052*cos(a),0,.057+.052*sin(a)),.0014,'c9cdd0',n=3)
    joints=dict(back=(-.085,0,.057),crank=(-.012,0,.05),seat=(-.042,0,.138),head=(.055,0,.135),front=(.085,0,.057))
    for p,q in (('back','crank'),('back','seat'),('crank','seat'),('crank','head'),('seat','head'),('head','front')):
        b.tube(joints[p],joints[q],.005,frame,n=4)
    b.tube((.055,0,.135),(.05,0,.165),.004,'22242a',n=4)
    b.tube((.048,-.04,.166),(.048,.04,.166),.004,'22242a',n=4)
    b.block(-.044,0,.145,.042,.024,.01,'5a3527')
    for s in (-1,1):
        knee=(.018,s*.02,.108 if s>0 else .092)
        b.tube((-.038,s*.017,.152),knee,.014,'2f3a4c',.011,n=5)
        b.tube(knee,(-.008,s*.024,.06 if s>0 else .034),.011,'2f3a4c',.008,n=5)
        b.tube((.006,s*.03,.222),(.046,s*.034,.17),.009,coat,.007,n=5)
    b.tube((-.04,0,.15),(.004,0,.228),.027,coat,.024,n=6)
    turned(b,.014,0,[(.232,.012),(.247,.02),(.267,.021),(.284,.012)],'d19a76',7)
    turned(b,.013,0,[(.266,.024),(.284,.02),(.294,.006)],'e8e2d4',7)
    b.block(.074,0,.14,.012,.012,.012,street_light)
    return b


def anchor():
    """An old Admiralty anchor on a plinth of river-wall stone."""
    b=city_parts()
    b.block(0,0,.035,.86,.5,.07,'Coping stone')
    b.block(0,0,.085,.72,.38,.04,'Coping stone')
    m='3b3a3c'
    b.tube((-.32,0,.15),(.24,0,.46),.028,m,.02,n=6)
    for s in (-1,1):
        last=(-.32,0,.15)
        for i in range(1,6):
            a=i*.24
            p=(-.32+.26*(1-cos(a)),s*.3*sin(a),.15+.12*(1-cos(a)))
            b.tube(last,p,.03-.003*i,m,.027-.003*i,n=6)
            last=p
        b.add([(last[0]+x,last[1]+s*y,last[2]+z) for x,y,z in ((-.05,-.02,0),(.02,-.05,.02),(.05,.05,.05),(0,.03,-.02))],[(0,1,2,3)[::s],(3,2,1,0)[::s]],m)
    b.tube((.2,-.24,.47),(.2,.24,.4),.022,m,n=6)
    for s in (-1,1):
        b.block(.2,s*.25,.435-s*.035,.05,.05,.05,m)
    for i in range(10):
        a,c=i*pi/5,(i+1)*pi/5
        b.tube((.29,.05*cos(a),.49+.05*sin(a)),(.29,.05*cos(c),.49+.05*sin(c)),.01,m,n=4)
    return b


def lantern(h=1.08):
    """A plainer copy of the kit's street light for the places without a real lamp."""
    b=city_parts()
    for z,q,r,s,m,n in ((0,.06,.055,.045,'iron',8),(.06,.21,.034,.028,'iron',8),(.21,.79,.018,.014,'iron',6),(.77,.795,.03,.05,'iron',6),
                        (.795,.92,.047,.077,'opal',6),(.92,.985,.086,.02,'iron',6)):
        b.vertical(0,0,z*h,q*h,r*h,m,s*h,n)
    return b


fitted,busy=city_parts(),Random(1873)
visitors=[]
# Lamps and benches between them, facing the water.
for i in range(24):
    s=1.6+3.5*i
    x,d,a=quay(s,.52)
    if i%2==0 and i<20:
        city_lamp(x,d,quay_z+.02,1.08,power=15.,rot=a)
    else:
        stand(fitted,lantern(),x,d,quay_z+.02,a)
    if i%3!=2:
        x,d,a=quay(s+1.75,.62)
        stand(fitted,bench(),x,d,quay_z+.02,a)
# Five cafés, each two rows of parasols between planters.
awnings=(('e9dcc2','e9dcc2','a83c2f'),('2f5a78','e9dcc2','2f5a78'),('c9742f','e9dcc2','c9742f'),('a83c2f','e9dcc2','a83c2f'))
for k,(s0,n) in enumerate(((13.6,6),(25.,7),(37.6,7),(50.2,8),(64.5,6))):
    cloth=awnings[k%4]
    for i in range(n):
        for j,t in enumerate((3.5,4.55)):
            x,d,a=quay(s0+.98*i+.45*j+busy.uniform(-.08,.08),t+busy.uniform(-.07,.07))
            stand(fitted,parasol(cloth[(i+j)%3],2+busy.randrange(2),busy),x,d,quay_z+.02,a+busy.uniform(-.6,.6))
    for s in (s0-.85,s0+.98*n+.25):
        for t in (3.35,4.3):
            x,d,a=quay(s,t)
            stand(fitted,trough(.8),x,d,quay_z+.02,a+pi/2)
    for i in range(n//2):
        x,d,a=quay(s0+.4+1.9*i,5.45)
        stand(fitted,trough(1.1),x,d,quay_z+.02,a)
    x,d,_=quay(s0+.49*n,4.)
    for u in (.22,.78):
        x,d,_=quay(s0+.98*n*u,4.05)
        lamp('Café',xyz(x,d,quay_z+.62),21.,.3,'ffa94f')
        for i in range(9):
            # Strings of bulbs between the parasols.
            x,d,_=quay(s0+.98*n*u+(i-4)*.32,4.05+.55*sin(i*1.9))
            fitted.block(x,d,quay_z+.56-.02*(i%2),.03,.03,.03,street_light)
    visitors.append((*quay(s0+.5*n,2.95)[:2],quay_z+.02,3))
x,d,a=quay(33.4,2.05)
stand(fitted,anchor(),x,d,quay_z+.02,a+2.6,1.1)
for s,t,coat,frame in ((46.2,1.75,'c23b2e','2d5d8c'),(47.0,1.38,'e3b23c','8f2f2a')):
    x,d,a=quay(s,t)
    stand(fitted,cyclist(coat,frame),x,d,quay_z+.02,a+pi,1.06)
for s in (20.9,45.4,58.9):
    # Bicycles left at a rack.
    for i in range(4):
        x,d,a=quay(s+.17*i,3.2)
        fitted.tube((x-.1*cos(a+pi/2),d-.1*sin(a+pi/2),quay_z+.1),(x+.1*cos(a+pi/2),d+.1*sin(a+pi/2),quay_z+.1),.007,('2d5d8c','8f2f2a','3d3f45','4f7d57')[i],n=3)
fitted.draw('Butler’s Wharf • cafés and benches',0,0,0)
for i in range(34):
    s=2.4+2.05*i+busy.uniform(-.7,.7)
    visitors.append((*quay(s,busy.choice((1.05,1.4,1.75,2.1,2.4)))[:2],quay_z+.02,busy.choice((1,2,2,2,3,4))))
for i in range(9):
    visitors.append((*quay(8.+6.6*i,6.5+busy.uniform(-.4,.3))[:2],quay_z+.02,busy.choice((2,2,3))))
strollers('Butler’s Wharf • strollers',29,visitors,('b8402f','e9e2d2','2f5d86','d9a441','4d6b52','7a4a78','c97b52'),.27)
# Young planes along the setts.
for i in range(24):
    s=3.2+3.05*i
    x,d,_=quay(s,6.35)
    city_tree(x,d,quay_z+.02,min(busy.uniform(1.5,2.05),1.+.14*s),1.15,twigs=False)


def phone_box():
    b=city_parts()
    red='c8281f'
    b.block(0,0,.015,.17,.17,.03,'4c4a48')
    b.block(0,0,.2,.15,.15,.34,red)
    for a in range(4):
        b.face([(*bd._turned(0,0,a*pi/2,u,.077),z) for u,z in ((-.052,.09),(.052,.09),(.052,.33),(-.052,.33))],'honey')
        for u in (-.018,.018):
            b.block(*bd._turned(0,0,a*pi/2,u,.078),.21,.006,.006,.24,red)
        for z in (.13,.17,.21,.25,.29):
            b.block(*bd._turned(0,0,a*pi/2,0,.078),z,*((.104,.004) if a%2==0 else (.004,.104)),.006,red)
        b.block(*bd._turned(0,0,a*pi/2,0,.08),.352,*((.1,.008) if a%2==0 else (.008,.1)),.022,'f4ecd8')
    hipped(b,0,0,[(.37,.17,.17),(.395,.16,.16),(.42,.05,.05)],red)
    return b


street=city_parts()
for s,t in ((11.4,2.95),(11.65,2.95),(48.4,2.95)):
    x,d,a=quay(s,t)
    stand(street,phone_box(),x,d,quay_z+.02,a)
street.draw('Butler’s Wharf • telephone boxes',0,0,0)
paints=('1c1d20','1c1d20','8f2a24','dfe1e0','2f4f74','6f7a80','1f3b34','c9b48a')
for i in range(15):
    s=2.2+3.9*i+busy.uniform(-.8,.8)
    x,d,a=quay(s,7.72)
    saloon('Shad Thames • parked cars',x,d,quay_z+tyre_offset(.7),.7,a+pi*(i%3==0),paints[busy.randrange(8)],taxi=i%5==1)


def warehouse(w,l,floors,tone,ridges=2):
    """A brick wharf building. x runs along the river, the gable ends carry the loading doors."""
    b=city_parts()
    pitch,storey=.42,.5
    nx,ny=max(2,round(w/pitch)),max(2,round(l/pitch))
    w,l,h=nx*pitch,ny*pitch,floors*storey
    brick=bd.facade(tone,pitch,storey,pane=(.4,.5),frame='dcb48c',lit=.4)
    plain,slate=bd._matter(tone,shade=.8,grain=2.4),bd._matter('6a6e7a',shade=.7,grain=3.2)
    for a,span,out in ((0,w,l/2),(1,l,w/2),(2,w,l/2),(3,l,w/2)):
        p,q=bd._turned(0,0,a*pi/2,-span/2,out),bd._turned(0,0,a*pi/2,span/2,out)
        b.face([(*p,-.05),(*q,-.05),(*q,h),(*p,h)],brick)
    for z,t in ((storey*.98,.03),(h,.05)):
        b.block(0,0,z,w+.06,l+.06,t,'d6b792')
    one=l/max(1,ridges)
    rise=.34*one
    if not ridges:
        # A flat lead roof with a terrace, a glazed penthouse and the old water tank.
        b.block(0,0,h+.1,w,l,.1,plain)
        b.block(0,0,h+.16,w-.16,l-.16,.03,'8d8a86')
        b.block(-.18*w,.1*l,h+.36,.42*w,.5*l,.4,bd.facade('8d99a0',.3,.4,pane=(.9,.8),frame='c9d1d4',glass=('4f6472','8399a5'),lit=.6))
        b.block(-.18*w,.1*l,h+.58,.45*w,.55*l,.04,'5d6468')
        for x in (.2,.3,.4):
            for y in (-.34,.3):
                stand(b,trough(.42),x*w,y*l,h+.17)
        turned(b,.34*w,.02*l,[(h+.3,.24),(h+.68,.24),(h+.8,.04)],'6b4a36',10)
        for s in (-1,1):
            b.block(.34*w+s*.17,.02*l,h+.24,.04,.34,.16,'4c4a48')
    for k in range(ridges):
        y=(k+.5)*one-l/2
        for s in (-1,1):
            b.face([(s*w/2,y-one/2,h),(s*w/2,y+one/2,h),(s*w/2,y,h+rise)][::s],plain)
            b.face([(-w/2-.04,y+s*(one/2+.02),h-.01),(w/2+.04,y+s*(one/2+.02),h-.01),(w/2+.04,y,h+rise+.02),(-w/2-.04,y,h+rise+.02)][::-s],slate)
            for i in range(max(1,round(w/1.3))):
                x=((i+.5)/max(1,round(w/1.3))-.5)*w
                at=lambda u,v:(u,y+s*(one/2)*(1-v),h+rise*v+.035)
                b.face([at(x-.17,.35),at(x+.17,.35),at(x+.17,.72),at(x-.17,.72)][::-s],'honey' if (i+k)%3==0 else 'cool')
        b.block(w*.31,y+.16*one,h+rise,.16,.3,.5,plain)
        for i in (-1,0,1):
            b.vertical(w*.31,y+.16*one+i*.08,h+rise+.25,h+rise+.36,.028,'b8674a',n=6)
        # Loading doors under a hoist, one stack on every gable.
        for f in range(1,floors):
            for s in (-1,1):
                b.block(s*(w/2+.01),y,f*storey+.24,.02,.3,.36,'e5d6b4' if f%2 else '35566b')
                b.block(s*(w/2+.07),y,f*storey+.035,.16,.4,.025,'4c4a48')
        for s in (-1,1):
            b.tube((s*w/2,y,h+.1),(s*(w/2+.34),y,h+.1),.02,'4c4a48',n=4)
            b.tube((s*(w/2+.3),y,h+.1),(s*(w/2+.3),y,h-.4),.005,'4c4a48',n=3)
    b.lattice=pitch,storey,nx,ny
    return b


def footbridge(span):
    """An iron gangway from one warehouse to the other. x runs across the lane."""
    b=city_parts()
    m='3d4a52'
    b.block(0,0,0,span,.26,.03,'8a6a50')
    for s in (-1,1):
        b.block(0,s*.13,.22,span,.02,.02,m)
        for i in range(4):
            x,p=(i/4-.5)*span,((i+1)/4-.5)*span
            b.tube((x,s*.13,.02+.2*(i%2)),(p,s*.13,.22-.2*(i%2)),.009,m,n=3)
    return b


bricks=('a4603f','b57a50','93553d','c39a68','8a4c38','ad6d49','cbb393')
masons,lanes=Random(1871),city_parts()
for row in range(9):
    t=11.2+4.55*row
    s=(14.,12.,8.5,7.,4.5,3.,2.,1.5,1.)[row]+masons.uniform(0,2)
    while s<(96,92,84,74,64,56,50,46,42)[row]:
        w=masons.choice((3.4,4.2,5.,5.9))
        x,d,a=quay(s+w/2,t+1.75)
        # Lower towards the road over the bridge, so that its arches stay in sight.
        clear=(x-.083)*tan(bridge_angle)-2.12-d
        if clear>3.6 and lens.see(x,d,0.)[0]>-25.5:
            floors=2 if clear<7 else 3 if clear<10.5 else 4 if clear<15 else masons.choice((5,5,6,6))
            bd.put(warehouse(w,3.35 if floors>3 else 2.6,floors,masons.choice(bricks),masons.choice((0,1,2,2)) if floors>3 else 1),'Shad Thames',x,d,quay_z,a)
            if row<8 and floors>4:
                for f in (2,3,4)[:masons.randrange(1,4)]:
                    x,d,a=quay(s+w*masons.uniform(.3,.8),t+4.02)
                    if lens.see(x,d,0.)[1]<1.02:
                        stand(lanes,footbridge(1.25),x,d,quay_z+f*.5+.05,a+pi/2)
            elif floors<4:
                x,d,a=quay(s+w*masons.uniform(.2,.8),t+4.)
                city_tree(x,d,quay_z,masons.uniform(1.3,1.8),1.2,twigs=False)
        s+=w+masons.choice((.05,.05,.9,1.5))
lanes.draw('Shad Thames • iron footbridges',0,0,0)


def brewhouse():
    """The Anchor Brewhouse beside the bridge, kept low so that the road stays in sight, with its white cupola."""
    b=warehouse(4.2,2.6,3,'8a4c38',1)
    b.block(-1.2,0,1.75,1.05,1.05,1.5,'8a4c38')
    b.block(-1.2,0,2.5,1.15,1.15,.08,'e9e2d2')
    b.block(-1.2,0,2.72,.86,.86,.4,bd.facade('ece6d8',.29,.4,pane=(.5,.7),frame='fbf6ea',lit=.7))
    b.block(-1.2,0,2.93,.98,.98,.05,'e9e2d2')
    turned(b,-1.2,0,[(2.95,.38),(3.1,.36),(3.24,.24),(3.32,.09),(3.36,.1),(3.48,.09),(3.56,.02),(3.8,.012)],'8d99a3',12)
    return b


x,d,a=quay(8.6,12.3)
bd.put(brewhouse(),'The Anchor Brewhouse',x,d,quay_z,a)
# A small green with planes closes the lane towards the arches.
square=city_parts()
corner=[quay(s,t)[:2] for s,t in ((3.4,8.6),(6.6,8.6),(6.2,10.6),(4.6,11.4))]
square.face([(x,d,quay_z+.02) for x,d in corner],lawn)
square.draw('Horselydown • green',0,0,0)
for s,t,h in ((4.2,9.2,1.35),(5.6,9.9,1.5),(5.,10.9,1.3),(8.,16.4,1.4),(9.2,18.6,1.5),(10.2,20.6,1.35)):
    x,d,_=quay(s,t)
    city_tree(x,d,quay_z,h,1.2,twigs=False)


# The north bank below the bridge: the Tower Hotel, St Katharine Docks and the wharves of Wapping.
group('14  •  St Katharine Docks')


def tower_hotel():
    """Brown concrete terraces that step down to the river at both ends."""
    b=city_parts()
    skin=bd.facade('a08d7c',.24,.27,pane=(.72,.5),frame='c9b8a4',lit=.45)
    for x,y,w,l,h in ((0,0,3.,1.5,11),(-2.1,0,1.4,1.4,9),(2.1,0,1.4,1.4,9),(-3.1,0,.9,1.3,7),(3.1,0,.9,1.3,7),(-3.9,0,.8,1.2,5),(3.9,0,.8,1.2,5),
                      (0,-1.1,1.5,.9,8),(0,-1.7,1.4,.6,5),(0,1.2,1.6,1.2,9)):
        b.block(x,y,h*.135,w,l,h*.27,skin)
        b.block(x,y,h*.27,w+.05,l+.05,.05,'c4b4a0')
        b.block(x+.1*w,y,h*.27+.09,.5*w,.4*l,.16,'8f7f70')
    b.block(0,-1.9,.2,2.6,.9,.4,bd.facade('8d99a0',.3,.4,pane=(.9,.8),frame='c9d1d4',lit=.8))
    b.block(0,-1.9,.42,2.7,1.,.04,'c4b4a0')
    return b


def ivory_house():
    """Yellow brick, seven bays of round arches and a clock turret with a weather vane."""
    b=city_parts()
    skin=bd.facade('c9a468',.36,.44,pane=(.5,.62),frame='ead9b6',lit=.5)
    b.block(0,0,.88,4.4,1.3,1.76,skin)
    hipped(b,0,0,[(1.76,4.5,1.4),(2.1,4.2,.05)],'6a6e7a')
    b.block(0,0,1.45,.62,.8,2.9,'c9a468')
    for a in range(4):
        b.face([(*bd._turned(0,0,a*pi/2,.17*cos(i*pi/6),(.4 if a%2==0 else .31)+.01),2.62+.17*sin(i*pi/6)) for i in range(12)],'f4ecd8')
    hipped(b,0,0,[(2.9,.72,.9),(3.02,.6,.76)],'e4d3b0')
    turned(b,0,0,[(3.02,.2),(3.3,.2),(3.32,.26),(3.5,.04),(3.8,.01)],'6f8f85',8)
    return b


def yacht(l):
    return bd.ship(l,'sail',hull='f0ece4')


bd.put(tower_hotel(),'The Tower Hotel',20.5,1.45,quay_z,-.922,flood=.12)
bd.put(ivory_house(),'Ivory House',29.3,6.6,quay_z,-.35,flood=.3)
dock=city_parts()
basin=[(25.2,-4.6),(31.6,-3.4),(33.4,3.6),(26.6,4.2)]
dock.face([(x,d,quay_z+.012) for x,d in basin],bd._wet(None,.1,'24404e'))
for (x,d),(p,q) in zip(basin,basin[1:]+basin[:1]):
    n=hypot(p-x,q-d)
    u,v=.16*(q-d)/n,-.16*(p-x)/n
    dock.face([(x,d,quay_z+.05),(x+u,d+v,quay_z+.05),(p+u,q+v,quay_z+.05),(p,q,quay_z+.05)],'Coping stone')
    dock.face([(p,q,quay_z+.05),(p,q,quay_z),(x,d,quay_z),(x,d,quay_z+.05)],'Coping stone')
for j,(d,x0,x1) in enumerate(((-2.7,26.2,31.),(-.3,26.4,31.9),(2.2,27.1,32.6))):
    dock.block((x0+x1)/2,d,quay_z+.05,x1-x0,.13,.05,'b99a76')
    x=x0+.3
    while x<x1-.2:
        for s in (-1,1):
            stand(dock,yacht(masons.uniform(.85,1.2)),x,d+s*.62,quay_z+.02,s*pi/2+masons.uniform(-.05,.05))
        x+=masons.uniform(.5,.74)
dock.draw('St Katharine Docks • marina',0,0,0)
for w,l,floors,tone,x,d,turn,ridges in ((3.4,2.4,3,'b57a50',26.1,7.2,-.25,1),(4.2,2.4,4,'a4603f',35.4,1.2,1.35,2),(3.4,2.4,4,'c39a68',24.,3.5,1.3,1),
                                      (4.2,2.5,4,'93553d',26.9,-7.9,-.96,2),(5.,2.5,5,'c39a68',29.75,-12.5,-.99,2),(4.2,2.5,4,'a4603f',32.6,-16.9,-1.02,1),
                                      (5.,2.5,5,'8a4c38',35.2,-21.8,-1.07,2),(5.,2.5,4,'b57a50',37.8,-27.4,-1.12,2),(4.2,2.5,5,'ad6d49',33.6,-9.6,-.99,0)):
    bd.put(warehouse(w,l,floors,tone,ridges),'Wapping wharves',x,d,quay_z,turn)
for w,l,floors,tone,x,d,turn,ridges in ((4.2,2.4,3,'a4603f',36.6,10.6,.5,1),(5.,2.4,4,'cbb393',33.,10.9,-.4,1),(3.4,2.4,3,'b57a50',38.6,5.2,1.3,1)):
    bd.put(warehouse(w,l,floors,tone,ridges),'St Katharine Docks • warehouses',x,d,quay_z,turn)
green=city_parts()
for points in (((15.8,6.2),(17.3,4.4),(18.1,5.),(16.6,6.9)),((22.2,-1.9),(24.6,-5.2),(25.4,-4.7),(23.1,-1.2)),((23.2,2.6),(25.2,2.8),(25.4,5.),(23.7,5.3))):
    green.face([(x,d,quay_z+.02) for x,d in points],lawn)
green.draw('St Katharine Docks • lawns',0,0,0)
for x,d,h in ((16.8,5.4,1.5),(17.9,3.7,1.25),(16.4,7.,1.6),(22.3,-3.2,1.4),(23.7,-4.6,1.5),(24.7,-2.6,1.3),(23.6,1.3,1.5),(33.5,-4.9,1.6),(24.1,6.2,1.4),(28.2,-5.3,1.4)):
    city_tree(x,d,quay_z,h,1.2,twigs=False)
posts=city_parts()
for i in range(11):
    d=3.6-2.1*i
    stand(posts,lantern(.95),north_x(d)+.42,d,quay_z)
posts.draw('St Katharine Docks • lanterns',0,0,0)
lamp('Tower Hotel',xyz(19.6,-1.,quay_z+1.6),26,.7,'ffb768')
strollers('St Katharine’s Way',51,[(north_x(d)+u,d,quay_z,n) for d,u,n in ((3.4,1.1,2),(1.2,.9,3),(-1.6,1.,2),(-3.9,.8,3),(-6.1,1.,2),(-8.3,.7,2),(5.2,1.9,4))],
          ('b8402f','e9e2d2','2f5d86','d9a441'),.27)


# The water in front of the bridge. Sizes stay at the scale of the crossing: a grown person is
# 27 cm tall, the sailing barge 4.5 m long. Boats and moorings are measured in frames of their own.
group('15  •  Lower Pool')
surface('Barge black','26272c',.46)
surface('Barge red','7c3427',.62)
surface('Barge green','2f5a4c',.42)
surface('Tanned canvas','a5522f',.82,texture=('8a4021',(1.3,1.3,5.),.012))
surface('Dark canvas','8c4124',.82,texture=('74351b',(1.3,1.3,5.),.012))
surface('Pale canvas','efe2c6',.8,texture=('dccaa6',(1.3,1.3,5.),.01))
surface('River white','f4f2ea',.36)
surface('River blue','1f62ad',.33)
surface('River sky','57a9dd',.33)
surface('River navy','1b2c44',.35)
surface('Deck boards','a98560',.72,texture=('8a6a49',(2.,14.,14.),.008))
surface('Deck grey','7d8489',.7)
surface('Foreshore shingle','b49c7c',.88,texture=('6f6151',(7.,7.,7.),.05))
surface('Foreshore mud','6f6353',.3,texture=('4a433a',(3.,3.,3.),.03))
for name,tone in (('Wash white','eef5f4'),('Wash pale','b3cdd6'),('Wash thin','7d9fb3')):
    surface(name,tone,.5)


def evening_glass(name,glass,light,**levels):
    """Panes that keep their own colour by day and warm up from dusk."""
    shader=surface(name,light,.22,.2,glow=1.).node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=color(glass)
    for frame,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',levels[phase],frame)


evening_glass('Cabin glass','33505f','ffb055',day=.01,evening=.16,dusk=1.1,night=1.15,dawn=.2)
evening_glass('Porthole','46565c','ffb865',day=.02,evening=.5,dusk=2.,night=2.1,dawn=.6)
# Flat paint needs few texels. The bridge and the wharves keep their share of the texture.
for name in ('Barge black','Barge red','Barge green','River white','River blue','River sky','River navy','Deck grey','Cabin glass','Wash white','Wash pale','Wash thin'):
    material(name)['bake_density']=.55
bulb=bd._spark('ffc985',7.)


class Berth(city_parts):
    """Local axes inside a shared batch: x ahead, y to the left and z up, at scale k."""
    def __init__(self,into,x=0.,y=0.,z=0.,turn=0.,k=1.):
        super().__init__()
        self.into,self.origin,self.k=into,(x,y,z),k
        self.c,self.s=cos(turn)*k,sin(turn)*k
        self.size=k*getattr(into,'size',1.)

    def where(self,x,y,z=0.):
        u,v,w=self.origin
        p=u+self.c*x-self.s*y,v+self.s*x+self.c*y,w+self.k*z
        return self.into.where(*p) if isinstance(self.into,Berth) else p

    def add(self,vs,fs,m):
        u,v,w=self.origin
        self.into.add([(u+self.c*x-self.s*y,v+self.s*x+self.c*y,w+self.k*z) for x,y,z in vs],fs,m)


def ribbon(q,rows,m):
    """Quads between rows of equal length."""
    n=len(rows[0])
    q.add([p for row in rows for p in row],
          [(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n-1)],m)


def rope(q,path,r=.005,m='d9ccb0',n=3):
    for a,b in zip(path,path[1:]):
        q.tube(a,b,r,m,n=n)


def slack(a,b,sag,n=5):
    """Points of a line that hangs between a and b."""
    a,b=Vector(a),Vector(b)
    return [a.lerp(b,i/n)-up*4*sag*(i/n)*(1-i/n) for i in range(n+1)]


def festoon(q,a,b,sag,n,r=.017):
    """Bulbs on a wire."""
    rope(q,slack(a,b,sag),.004,'Tyre')
    for i in range(n):
        p=Vector(a).lerp(Vector(b),(i+.5)/n)-up*(4*sag*(i+.5)/n*(1-(i+.5)/n)+.02)
        tuft(q,*p,r,bulb)


def tuft(q,x,y,z,r,m):
    """A flower head, a bulb or a clipped ball."""
    q.add([(x,y,z+r),(x,y,z-r),*((x+r*cos(i*pi/2+x*9),y+r*sin(i*pi/2+x*9),z) for i in range(4))],
          [(0,2+i,2+(i+1)%4) for i in range(4)]+[(1,2+(i+1)%4,2+i) for i in range(4)],m)


def rounds(q,rows,m,n=4):
    """An upright body through rings of (x, y, z, radius along x, radius along y), from below."""
    disc=[(cos(2*pi*(i+.5)/n),sin(2*pi*(i+.5)/n)) for i in range(n)]
    rings(q,[[(x+a*u,y+b*v,z) for u,v in disc] for x,y,z,a,b in rows],m)


coats=('b8402f','e9e2d2','2f5d86','d9a441','4d6b52','7a4a78','c97b52','f4efe4','33415c','8fb3c4')
skins=('d19a76','b57a55','8a5a40','ebb890')
hairs=('3a2a22','241f1d','c79b62','6a4a34','8f8a84')
trousers=('2f3a4c','443b3a','4a595f','594236','8b7f6b')
idle=Random(1894)


def person(q,x,y,z,turn=0.,pose='stand',h=.27,coat=None,legs=None,hat=None,hands=None,r=idle):
    """Somebody who stands at z, or sits on an edge or on the ground at that height, looking along turn."""
    f=Berth(q,x,y,z,turn,h*r.uniform(.94,1.06)/getattr(q,'size',1.))
    coat,legs,skin=coat or r.choice(coats),legs or r.choice(trousers),r.choice(skins)
    low=0. if pose=='stand' else -.42
    step=r.uniform(-.1,.1)
    for s in (-1,1):
        if pose=='stand':
            f.tube((s*step,s*.055,0),(0,s*.05,.48),.045,legs,.062,3)
        else:
            f.tube((0,s*.055,.045),(.25,s*.07,.05),.058,legs,.048,3)
            f.tube((.25,s*.07,.07),(.47,s*.09,.035) if pose=='ground' else (.28,s*.065,-.2),.045,legs,.032,3)
    rounds(f,[(0,0,low+.44,.085,.11),(0,0,low+.77,.08,.135),(0,0,low+.84,.036,.05)],coat)
    for i,s in enumerate((-1,1)):
        u,v,w=hands[i] if hands else (r.uniform(.03,.2),s*.145,.5)
        f.tube((0,s*.122,low+.79),(u,v,low+w),.037,coat,.027,3)
    rounds(f,[(.014,0,low+.82,.046,.044),(.018,0,low+.95,.06,.054)],skin)
    rounds(f,[(-.014,0,low+.88,.064,.064),(0,0,low+1.,.046,.046)],hat or r.choice(hairs))
    return f


def guest(q,x,y,z,turn=0.,h=.27,r=idle,coat=None):
    """The part of a seated person that shows above a table, a bench or a gunwale."""
    f=Berth(q,x,y,z,turn,h*r.uniform(.94,1.06)/getattr(q,'size',1.))
    rounds(f,[(0,0,0,.09,.11),(0,0,.33,.08,.135),(0,0,.41,.036,.05)],coat or r.choice(coats))
    rounds(f,[(.015,0,.4,.05,.048),(.018,0,.52,.055,.05)],r.choice(skins))
    rounds(f,[(-.012,0,.47,.064,.064),(0,0,.59,.036,.036)],r.choice(hairs))


def shell(q,plan,lines,deck,boards,rake=lambda x,z: 0.):
    """A hull with its bow at +x. plan lists (x, half beam) from the stern. lines run up from the
    keel as (share of the beam, height, paint of the strake above)."""
    level=lambda z: z if callable(z) else (lambda x: z)
    lines=[(k,level(z),m) for k,z,m in lines]
    deck=level(deck)
    planks=[[[(x+rake(x,z(x)),s*k*w,z(x)) for x,w in plan] for s in (-1,1)] for k,z,_ in lines]
    for a,b,(_,_,m) in zip(planks,planks[1:],lines):
        ribbon(q,[a[0],b[0]],m)
        ribbon(q,[b[1],a[1]],m)
        for i in (0,-1):
            q.face([a[0][i],b[0][i],b[1][i],a[1][i]][::-1 if i else 1],m)
    k=lines[-1][0]
    ribbon(q,[[(x+rake(x,deck(x)),s*k*w,deck(x)) for x,w in plan] for s in (-1,1)],boards)


def panes(q,a,e,y,z0,z1,n,m='Cabin glass',gap=.14):
    """A row of n panes on both sides of a cabin that runs from a to e, y metres from its middle."""
    w=(e-a)/n
    for s in (-1,1):
        for i in range(n):
            u,k=a+w*(i+.5),w*(.5-gap)
            p=[(u-k,s*y,z0),(u+k,s*y,z0),(u+k,s*y,z1),(u-k,s*y,z1)]
            q.face(p if s<0 else p[::-1],m)


def lights(q,x,w,z0,z1,n,m='Cabin glass',lean=0.,s=1):
    """The same across an end of the cabin. s=1 looks ahead, lean takes the top back."""
    for i in range(n):
        c,k=w*((i+.5)/n-.5),.42*w/n
        p=[(x,c-k,z0),(x,c+k,z0),(x-s*lean,c+k,z1),(x-s*lean,c-k,z1)]
        q.face(p if s>0 else p[::-1],m)


def rail(q,path,h,r=.006,m='River white',step=.4):
    """Posts and two rails along points on a deck."""
    for a,c in zip(path,path[1:]):
        a,c=Vector(a),Vector(c)
        for t in (h,.52*h):
            q.tube(a+up*t,c+up*t,r,m,n=3)
        n=max(1,round((c-a).length/step))
        for i in range(n):
            p=a.lerp(c,i/n)
            q.vertical(p.x,p.y,p.z,p.z+h,r,m,n=3)
    q.vertical(*path[-1],path[-1][2]+h,r,m,n=3)


def lifebuoy(q,x,y,z,turn=0.,k=1.):
    """A ring that hangs upright, seen along the y axis of its frame."""
    f=Berth(q,x,y,z,turn,k)
    for i in range(8):
        a,c=i*pi/4,(i+1)*pi/4
        for (u,v),(w,t) in zip(((.026,-.006),(.04,-.014),(.054,-.006)),((.04,-.014),(.054,-.006),(.04,.008))):
            f.face([(u*cos(a),v,u*sin(a)),(w*cos(a),t,w*sin(a)),(w*cos(c),t,w*sin(c)),(u*cos(c),v,u*sin(c))],
                   'River white' if i%2 else 'd9532f')


def flag(name,p,long,high,turn,paint,n=6):
    """A cloth with its hoist at p, blown out along turn. paint gives the colour of each square."""
    b=city_parts()
    c,s=cos(turn),sin(turn)
    def at(i,j):
        t=i/n
        fold=.075*long*t*sin(6.6*t+.8*j/n)
        return p[0]+c*long*t-s*fold,p[1]+s*long*t+c*fold,p[2]-high*j/n-.12*long*t*t
    for i in range(n):
        for j in range(n):
            b.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],paint(i,j))
    b.draw(name,0,0,0)['breeze']=1.


def ensign(i,j):
    """Red, with the Union in the corner of the hoist."""
    if i<3 and j<3:
        return 'f4efe4' if i==1 and j==1 else 'c8281f' if i==1 or j==1 else '24386b'
    return 'c8281f'


def tower_flags():
    """The Union and the City of London, picked out in the same breeze as the barge."""
    red,white,blue='c61f35','f7f4ea','15346c'
    def union(i,j):
        x,y=i-14.5,j-14.5
        if abs(x)<1.5 or abs(y)<3: return red
        if abs(x)<2.5 or abs(y)<5: return white
        dist=abs(x)-abs(y)
        if abs(dist)>2.3: return blue
        return red if (x*y<0 and dist>=0) or (x*y>0 and dist<0) else white
    def city(i,j):
        sword=(i==4 and 1<=j<=8) or (j==6 and 3<=i<=5)
        return red if sword or 9<=i<=10 or 8<=j<=11 else white
    for f,paint,n in ((near_tower,union,30),(far_tower,city,20)):
        f.spindle(0,0,15.743,.031,1.618,'Cable white',.023,n=7)
        f.spindle(0,0,17.34,.052,.079,gilt,.028,n=8)
        p=f(0,0,17.269)
        point=p.dot(xyz(1,0,0)),p.dot(xyz(0,1,0)),p.z
        flag('Tower Bridge • '+paint.__name__,point,1.132,.566,-.37,paint,n)


def shrub(q,x,y,z,w,h,n,r,tones=(0,2,1,2,3,1,2,0)):
    """A bush of loose leaves, w wide and h high, darker inside than where the sun falls."""
    u,v,level=q.where(x,y,z)
    span=TreeSpan(u,v,level,leaves)
    for i in range(n):
        a,e=2.399*i+r.uniform(-.4,.4),1-1.86*(i+.5)/n
        c=(1-e*e)**.5
        k=r.uniform(.72,1.05)
        p=Vector((u+.5*w*c*cos(a)*k,v+.5*w*c*sin(a)*k,level+h*(.5+.5*e*k)))
        way=Vector((c*cos(a)+r.uniform(-.7,.7),c*sin(a)+r.uniform(-.7,.7),e*.6+r.uniform(-.5,.5))).normalized()
        tip=p+way*r.uniform(.09,.135)
        leaves.leaf(xyz(*p),xyz(*tip),r.uniform(.036,.052),a+1.57,tones[r.randrange(len(tones))] if e>-.35 else (4,0)[i%2],.008)
    span.finish()


def sapling(q,x,y,z,h,w,r):
    """A small tree in a tub or in the earth of a barge: one stem, a crown of three loose balls."""
    top=h*.42
    q.tube((x,y,z-.03),(x+.02*h,y,z+top+.2*h),.018*h+.004,'Bark',.01*h,5)
    turn=r.uniform(0,2)
    for i in range(3):
        a=2.1*i+turn
        q.tube((x,y,z+top*.8),(x+.24*w*cos(a),y+.24*w*sin(a),z+top+.2*h),.009*h,'Bark',.004*h,3)
        shrub(q,x+.2*w*cos(a),y+.2*w*sin(a),z+top-.02*h+.1*h*i,.76*w,.44*h,92,r)


def wash(x,d,turn,L,B,n=50,k=1.,trail=1.):
    """Broken water at the stem, two waves that open out and a churned trail, in slivers that thin out astern."""
    b,r=city_parts(),Random(round(100*L)+n)
    q=Berth(b,x,d,river,turn)
    laid=[]
    def sliver(u,v,t,l,w,a):
        # Slivers that cross lie at heights of their own.
        taken={h for p,s,e,h in laid if hypot(p-u,s-v)<l+e}
        level=next(h for h in range(99) if h not in taken)
        laid.append((u,v,l,level))
        c,s,z=cos(a),sin(a),.042+.0044*level
        q.face([(u-l*c,v-l*s,z),(u+w*s,v-w*c,z),(u+l*c,v+l*s,z),(u-w*s,v+w*c,z)],('Wash white','Wash pale','Wash thin')[min(2,int(3*t))])
    for s in (-1,1):
        for i in range(n):
            t=(i+.8*r.random())/n
            e=(1-.45*t)*r.uniform(.7,1.3)*k
            sliver((.46-(.95+.6*trail)*t)*L,s*B*(.24+1.35*t**.85)+r.uniform(-.14,.14)*t*B,1.1*t,.42*e,(.034+.02*t)*e,pi-s*atan2(1.35*B,1.6*L))
    for i in range(round(1.7*n)):
        t=r.random()**1.5
        e=(1-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*L-.9*trail*L*t,B*r.uniform(-.38,.38)*(1+.5*t),t*r.uniform(.6,1.25),.38*e,.05*e,r.uniform(-.1,.1))
    foam=b.draw('Lower Pool • wash',0,0,0)
    foam.visible_shadow=foam.visible_glossy=False


def canvas(q,tack,clew,peak,throat,m,belly,n=6):
    """A sail between four corners. It fills towards +y, its seams run up the cloth."""
    tack,clew,peak,throat=(Vector(p) for p in (tack,clew,peak,throat))
    def at(i,j,back):
        u,v=i/n,j/n
        p=tack.lerp(clew,u).lerp(throat.lerp(peak,u),v)
        return p+Vector((0,belly*sin(pi*u**.8)*(1-.75*v*v)*(.55+.45*sin(pi*min(1.,v+.25)))-.007*back,0))
    for i in range(n):
        for j in range(n):
            front,rear=([at(a,b,k) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))] for k in (0,1))
            q.face(front,m[i%len(m)])
            q.face(rear[::-1],m[i%len(m)])


def sailing_barge(q,r,sails=True,trim='Barge green'):
    """A Thames sailing barge of 29 m: flat and black, leeboards on her sides, and the long sprit
    across a tanned mainsail. At her moorings the canvas is brailed up to the masts."""
    L,B=4.5,1.
    sheer=lambda x: .25+.17*max(0.,(x/L-.08)/.42)**2+.07*max(0.,(-.2-x/L)/.3)**2
    deck=lambda x: sheer(x)-.075
    half=lambda t: B/2*(max(.02,1-((t-.2)/.3)**2.4)**.7 if t>.2 else 1-.3*max(0.,(-.3-t)/.2)**1.6)
    shell(q,[(t*L,half(t)) for t in (-.5,-.46,-.4,-.28,-.1,.1,.2,.29,.36,.42,.46,.485,.5)],
          [(.86,-.16,'Barge red'),(.97,.025,'Barge black'),(1.,lambda x: sheer(x)-.1,'River white'),(1.004,lambda x: sheer(x)-.08,trim),
           (1.012,sheer,'timber'),(.95,sheer,trim),(.94,deck,'')],deck,'Deck boards')
    for s in (-1,1):
        # Leeboards, like the wing of a beetle.
        y=.51 if s>0 else -.55
        polygon(q,[(.45,.3),(.34,.36),(-.55,.31),(-.74,.18),(-.62,.01),(-.2,-.03),(.36,.19)],y,.04,'5a3c2b')
        for u in (-.42,-.1,.2):
            q.block(u,s*.555,.17,.03,.012,.24-.1*abs(u-.1),'Barge black')
    # Hatches, windlass, skylight and wheel.
    q.block(-.55,0,deck(0)+.045,1.75,.6,.09,'Barge black')
    q.block(-.55,0,deck(0)+.1,1.66,.52,.03,'56756a')
    for u in (-1.1,-.55,0.):
        q.block(u,0,deck(0)+.117,.03,.53,.012,'timber')
    q.block(1.05,0,deck(1.)+.04,.46,.44,.08,'56756a')
    q.tube((1.58,-.17,deck(1.58)+.09),(1.58,.17,deck(1.58)+.09),.045,'timber',n=7)
    for s in (-1,1):
        q.block(1.58,s*.19,deck(1.58)+.07,.06,.04,.16,'Barge black')
    q.block(-1.42,0,deck(-1.4)+.055,.34,.42,.11,'timber')
    for s in (-1,1):
        q.face([(-1.55,s*.03,deck(-1.4)+.117),(-1.29,s*.03,deck(-1.4)+.117),(-1.29,s*.18,deck(-1.4)+.117),(-1.55,s*.18,deck(-1.4)+.117)][::s],'Porthole')
    q.tube((-1.93,0,deck(-1.9)+.17),(-1.9,0,deck(-1.9)+.17),.1,'timber',n=9)
    q.vertical(-1.88,0,deck(-1.9),deck(-1.9)+.17,.03,'Barge black',n=5)
    # Spars. The topmast stands before the mainmast, the sprit crosses the sail from its foot to the peak.
    m='c08a52'
    foot,hounds,truck=(.62,0,deck(.6)),(.58,0,2.2),(.7,0,4.2)
    peak=(-1.02,.34,2.84) if sails else (-.62,.16,3.02)
    q.tube(foot,hounds,.05,m,.036,7)
    q.tube((.68,0,1.98),truck,.03,m,.012,6)
    q.tube((.58,.05,.42),peak,.036,m,.022,6)
    q.tube((-1.72,0,deck(-1.7)),(-1.74,0,1.42),.026,m,.014,6)
    q.tube((2.02,0,sheer(2.)-.03),(2.95,0,.66),.03,m,.018,6)
    for z in (2.05,2.2):
        q.block(.63,0,z,.16,.09,.035,'Barge black')
    line='4b4540'
    for s in (-1,1):
        for u in (.45,.6,.32):
            q.tube((u,s*.49,sheer(u)),(.58,s*.02,2.12),.0055,line,n=3)
        q.tube((.28,s*.49,sheer(.3)),(.69,0,3.35),.0045,line,n=3)
        q.tube((-1.5,s*.44,sheer(-1.5)),peak,.0045,line,n=3)
        q.tube((-1.78,s*.4,sheer(-1.8)),(-1.74,0,1.3),.0045,line,n=3)
    q.tube((2.16,0,sheer(2.16)),(.62,0,2.14),.006,line,n=3)
    q.tube((2.93,0,.67),(.7,0,4.05),.0045,line,n=3)
    q.tube((2.93,0,.64),(2.24,0,.1),.0045,line,n=3)
    tan,dark=('Tanned canvas','Tanned canvas','Dark canvas'),('Dark canvas','Tanned canvas')
    if sails:
        canvas(q,(.54,.03,.5),(-1.4,.42,.58),(-1.,.36,2.76),(.54,.03,2.06),tan,.24,8)
        canvas(q,(.6,.03,2.16),(-.98,.35,2.86),(.63,.03,3.98),(.68,.02,4.02),dark,.14,5)
        canvas(q,(2.06,.02,.62),(.76,.22,.56),(.68,.03,2.),(.72,.02,2.05),tan,.14,5)
        canvas(q,(2.86,.02,.8),(1.45,.3,1.1),(.76,.03,3.5),(.8,.02,3.55),('Pale canvas',),.16,5)
        canvas(q,(-1.76,.02,.5),(-2.62,.2,.54),(-2.42,.17,1.42),(-1.76,.02,1.32),tan[1:],.07,4)
        q.tube((-1.74,.02,.52),(-2.43,.17,1.44),.014,m,.01,5)
        q.tube((-1.4,.42,.57),(-1.52,.1,deck(-1.5)),.005,line,n=3)
    else:
        # Brailed up: a bundle of canvas along the mast, a second one round the topmast.
        for path in (((.5,.03,.55),(.4,.08,1.2),(.36,.1,1.75),(.48,.05,2.1)),((.62,.03,2.25),(.58,.04,2.7),(.64,.02,3.2)),((-1.77,.03,.5),(-1.84,.05,.9),(-1.76,.02,1.3))):
            for i,(a,c) in enumerate(zip(path,path[1:])):
                q.tube(a,c,(.075,.1,.08)[i],tan[(i+1)%3],(.1,.08,.035)[i],6)
        rounds(q,[(2.3,0,.5,.05,.05),(2.34,0,.62,.1,.08),(2.4,0,.68,.03,.03)],'Dark canvas',6)
    for u,v in ((1.9,.16),(1.9,-.16),(-2.1,.3),(-2.1,-.3)):
        q.vertical(u,v,deck(u),deck(u)+.09,.026,'Barge black',n=6)
    q.vertical(.62,0,4.18,4.27,.008,m,n=4)
    if sails:
        person(q,-2.06,0,deck(-2.06),0,hands=((.24,-.12,.62),(.24,.12,.6)),coat='33415c',hat='241f1d',r=r)
        person(q,-1.62,.26,deck(-1.6),-.4,r=r)
        for u,v,a in ((-1.05,.24,pi/2),(-.8,.24,pi/2),(-.3,.23,pi/2),(-.05,-.22,-pi/2),(-.75,-.23,-pi/2)):
            person(q,u,v,deck(0)+.12,a+r.uniform(-.3,.3),'sit',r=r)
        person(q,1.78,.12,deck(1.8),.2,r=r)
    else:
        for i in range(7):
            tuft(q,*Vector((-1.4,.05,1.05)).lerp(Vector((.5,.05,1.4)),i/6),.018,bulb)
    q.block(.62,0,4.29,.03,.03,.03,street_light)
    if sails:
        # Dressed with bulbs from the bowsprit over the truck and the peak to the stern.
        line=[(2.94,0,.72),(.69,0,4.17),(-1.04,.36,2.92),(-1.75,0,1.46),(-2.22,0,sheer(-2.2)+.1)]
        for a,e,n in zip(line,line[1:],(11,6,4,3)):
            festoon(q,a,e,.05,n,.024)
    lifebuoy(q,-1.7,.47,sheer(-1.7)+.02,pi)
    return truck


def dinghy(q,paint='River white',seats='timber',L=.68,B=.27):
    """The small open boat behind or beside a larger one."""
    top=lambda x: .075+.04*abs(2*x/L)**2.4
    half=lambda t: B/2*max(.04,1-max(0.,t/.5)**2.6)**.75*(1-.35*max(0.,-t/.5)**2)
    shell(q,[(t*L,half(t)) for t in (-.5,-.3,0.,.2,.35,.45,.5)],
          [(.6,-.04,paint),(.92,.03,paint),(1.,top,'timber'),(.9,top,seats),(.8,.03,'')],.03,seats)
    for t in (-.28,.08):
        q.block(t*L,0,.062,.05,B*.86,.012,'timber')


def river_bus(q,r):
    """A fast catamaran of the river buses: two slim hulls, one long saloon and the wheelhouse on top."""
    for s in (-1,1):
        shell(Berth(q,0,s*.47),[(-2.7,.15),(-2.5,.17),(-1.2,.18),(.6,.18),(1.5,.15),(2.1,.1),(2.5,.05),(2.72,.008)],
              [(.55,-.14,'River navy'),(.94,.035,'River navy'),(1.,.19,'River blue'),(1.04,.292,'River white')],.29,'River white',
              lambda x,z: .55*z*max(0.,(x-1.4)/1.3)**2)
    top=lambda k,z: [(x,y*k,z) for x,y in ((-2.68,-.655),(1.55,-.655),(2.35,-.4),(2.35,.4),(1.55,.655),(-2.68,.655))]
    rings(q,[top(1.,.262),top(1.,.336)],'River white')
    q.face(top(.95,.341),'Deck grey')
    # Saloon with a raked front and an unbroken band of glass.
    a,e,z,h=-1.72,1.34,.336,.41
    q.block((a+e)/2,0,z+h/2,e-a,1.16,h,'River white')
    panes(q,a+.05,e-.06,.585,z+.15,z+.32,10,gap=.045)
    lights(q,a-.005,1.0,z+.02,z+.33,3,s=-1)
    nose=[[(1.76,s*.46,z),(1.76,s*.46,z+.1),(e,s*.58,z+h),(e,s*.58,z)] for s in (-1,1)]
    q.face([nose[0][0],nose[1][0],nose[1][1],nose[0][1]],'River white')
    q.face([nose[0][1],nose[1][1],nose[1][2],nose[0][2]],'River white')
    q.face([nose[0][0],nose[0][1],nose[0][2],nose[0][3]],'River white')
    q.face([nose[1][3],nose[1][2],nose[1][1],nose[1][0]],'River white')
    for i in range(4):
        # Four panes lie on the slope of the front.
        c=[(-.5+(i+f)/4) for f in (.06,.94)]
        q.face([(1.76-.42*t+.005,w*(.92+.24*t),z+.1+.31*t+.005) for t,w in ((.12,c[0]),(.12,c[1]),(.9,c[1]),(.9,c[0]))],'Cabin glass')
    q.block((a+e)/2-.02,0,z+h+.018,e-a+.16,1.24,.036,'River white')
    q.block((a+e)/2-.05,0,z+h+.045,e-a-.12,1.02,.026,'dfe4e4')
    # Two blue waves along the side.
    for s in (-1,1):
        for pts,m in ((((a,.01),(1.05,.01),(.62,.115),(a,.115)),'River blue'),(((a,.122),(.6,.122),(.42,.142),(a,.142)),'River sky')):
            p=[(u,s*.5855,z+w) for u,w in pts]
            q.face(p if s<0 else p[::-1],m)
    # Wheelhouse, mast, rafts and air intakes.
    y=z+h+.058
    q.block(.62,0,y+.05,.8,.78,.1,'River white')
    q.block(.6,0,y+.18,.72,.72,.17,'Cabin glass')
    for u,v in ((.25,-.35),(.25,.35),(.95,-.35),(.95,.35),(.6,-.355),(.6,.355),(.955,0)):
        q.block(u,v,y+.18,.035,.035,.174,'River white')
    q.block(.62,0,y+.285,.9,.84,.036,'River white')
    q.block(.6,0,y+.311,.7,.64,.018,'River blue')
    for s in (-1,1):
        q.tube((.2,s*.16,y+.3),(.08,0,y+.62),.012,'River white',n=4)
        q.tube((-.62,s*.4,y+.03),(-.34,s*.4,y+.03),.042,'River white',n=7)
        lifebuoy(q,-1.95,s*.6,z+.16,0 if s<0 else pi,1.1)
        lifebuoy(q,1.95,s*.5,z+.14,0 if s<0 else pi,1.)
    q.vertical(.08,0,y+.6,y+.82,.008,'River white',n=4)
    q.block(.08,0,y+.52,.035,.3,.03,'Deck grey')
    q.block(.08,0,y+.835,.026,.026,.026,street_light)
    for u in (-1.45,-1.12,-.82):
        q.block(u,0,y+.045,.22,.4,.09,'c9d1d4')
        q.block(u,0,y+.094,.16,.3,.01,'Deck grey')
    # The open deck aft, where people stand in the wind.
    rail(q,[(-1.76,-.61,z),(-2.62,-.61,z),(-2.62,.61,z),(-1.76,.61,z)],.17)
    rail(q,[(1.6,-.6,z),(2.28,-.36,z),(2.28,.36,z),(1.6,.6,z)],.15)
    for u,v,a in ((-2.5,-.4,pi),(-2.52,-.12,pi+.2),(-2.5,.3,pi-.3),(-2.2,-.5,-pi/2),(-2.05,.48,pi/2),(-1.95,.1,.4),(-2.2,.12,2.2)):
        person(q,u,v,z+.005,a+r.uniform(-.2,.2),r=r)
    person(q,2.02,.1,z+.005,.2,coat='1b2c44',hat='f4efe4',r=r)
    q.vertical(-2.64,0,z,z+.5,.008,'River white',n=4)
    return -2.64,0,z+.5


def tug(q,r,paint='Barge black',house='efe0bd',funnel='b23a2b',at_work=True):
    """A stout river tug with her wheelhouse forward and tyres all round."""
    L,B=2.7,.94
    sheer=lambda x: .21+.23*max(0.,(x/L+.05)/.55)**1.8
    deck=lambda x: sheer(x)-.06
    half=lambda t: B/2*(max(.05,1-((t-.12)/.38)**2.3)**.75 if t>.12 else 1-.4*max(0.,(-.32-t)/.18)**1.8)
    shell(q,[(t*L,half(t)) for t in (-.5,-.47,-.4,-.3,-.1,.12,.24,.33,.41,.46,.485,.5)],
          [(.72,-.18,'Barge red'),(.94,.03,paint),(1.,lambda x: sheer(x)-.075,'River white'),(1.006,lambda x: sheer(x)-.05,paint),
           (1.01,sheer,'timber'),(.93,sheer,house),(.92,deck,'')],deck,'Deck grey')
    for i in range(6):
        for s in (-1,1):
            u=-1.05+.36*i
            v=half(u/L)+.005
            q.tube((u,s*v,sheer(u)-.1),(u,s*(v+.045),sheer(u)-.1),.075,'Tyre',.068,8)
    for a in (-.6,-.2,.2,.6):
        q.block(1.33*L/2.7-.1*a*a,.42*a,sheer(1.3)-.03,.08,.16,.13,'Tyre')
    z=.17
    # Deckhouse, wheelhouse above it, funnel behind.
    q.block(.28,0,z+.16,1.22,.56,.34,house)
    q.block(.28,0,z+.34,1.3,.64,.028,'timber')
    for u in (-.2,.05,.3,.55):
        for s in (-1,1):
            q.tube((u,s*.279,z+.2),(u,s*.287,z+.2),.045,'Porthole',n=8)
    q.block(.52,0,z+.4,.62,.56,.1,house)
    q.block(.52,0,z+.51,.56,.5,.16,'Cabin glass')
    for u in (.24,.52,.8):
        for v in (-.25,.25):
            q.block(u,v,z+.51,.035,.035,.164,house)
    for v in (-.085,.085):
        for u in (.24,.8):
            q.block(u,v,z+.51,.035,.03,.164,house)
    q.block(.52,0,z+.605,.74,.66,.034,'timber')
    lathe_=[(z+.35,.13),(z+.62,.125),(z+.63,.125)]
    turned(q,-.12,0,lathe_,funnel,10,stretch=.76)
    turned(q,-.12,0,[(z+.63,.128),(z+.7,.126)],'Barge black',10,stretch=.76)
    turned(q,-.12,0,[(z+.47,.132),(z+.53,.131)],'River white',10,stretch=.76)
    q.vertical(.3,0,z+.62,z+1.12,.013,'River white',.008,5)
    q.tube((.3,-.14,z+.95),(.3,.14,z+.95),.007,'River white',n=4)
    for w in (z+1.14,z+1.0):
        q.block(.3,0,w,.028,.028,.028,street_light)
    for s in (-1,1):
        q.block(.52,s*.35,z+.5,.12,.02,.07,'b8402f' if s>0 else '2f7d57')
        lifebuoy(q,-.02,s*.292,z+.2,0 if s<0 else pi,1.)
        q.vertical(1.05,s*.2,deck(1.05),deck(1.05)+.1,.026,'Barge black',n=6)
    # Towing hook and bitts on the low deck aft.
    q.vertical(-.62,0,deck(-.6),deck(-.6)+.16,.04,'Barge black',n=7)
    q.tube((-.62,-.12,deck(-.6)+.12),(-.62,.12,deck(-.6)+.12),.024,'Barge black',n=5)
    q.tube((-.9,-.36,deck(-.9)+.13),(-.9,.36,deck(-.9)+.13),.018,'timber',n=5)
    if at_work:
        person(q,-.42,.3,deck(-.4),pi+.3,coat='e0792c',hat='e8b422',r=r)
        person(q,1.1,-.02,deck(1.1),.1,coat='33415c',r=r)
    return -.62,0,deck(-.6)+.15


def container(q,x,y,z,tone,rib,turn=0.):
    """A twenty-foot box with ribbed sides and a pair of doors."""
    f=Berth(q,x,y,z,turn)
    f.block(0,0,.2,.93,.37,.4,tone)
    for s in (-1,1):
        for i in range(8):
            u=-.385+.11*i
            p=[(u-.026,s*.19,.035),(u+.026,s*.19,.035),(u+.026,s*.19,.365),(u-.026,s*.19,.365)]
            f.face(p if s<0 else p[::-1],rib)
        p=[(s*.47,-.012,.03),(s*.47,.012,.03),(s*.47,.012,.37),(s*.47,-.012,.37)]
        f.face(p if s>0 else p[::-1],rib)


def swim_barge(q,L=3.5,B=.98,paint='Barge black',top=.27):
    """The hull of a Thames lighter: flat, both ends cut back under water."""
    rake=lambda x,z: (.62*(z-top) if abs(x)>L/2-.01 else 0.)*(1 if x>0 else -1)
    shell(q,[(-L/2,B/2-.05),(-L/2+.16,B/2),(L/2-.16,B/2),(L/2,B/2-.05)],
          [(.95,-.12,'Barge red'),(.985,.05,paint),(1.,top-.055,'8a4a34'),(1.012,top-.03,paint),(1.012,top,paint),(.93,top,paint),(.93,top-.06,'')],
          top-.06,'5a4a40',rake)
    for u in (-L/2+.12,L/2-.12):
        for s in (-1,1):
            q.vertical(u,s*.3,top-.06,top+.05,.03,'Barge black',n=6)


def container_lighter(q,r,stack,L=3.5):
    """A lighter with containers. stack lists for every place how many stand there."""
    swim_barge(q,L)
    q.block(0,0,.225,L-.5,.84,.03,'Barge black')
    paints=(('e9b32a','c9921c'),('c2402c','9c2f20'),('e9b32a','c9921c'),('3f74a0','30597d'))
    for i,row in enumerate(stack):
        for j,n in enumerate(row):
            for k in range(n):
                container(q,.98*(i-1),.2*(2*j-1),.243+.404*k,*paints[(i+2*j+3*k+r.randrange(2))%(4 if k else 3)])
    q.vertical(L/2-.2,0,.2,.62,.01,'Barge black',n=4)
    q.block(L/2-.2,0,.635,.028,.028,.028,street_light)


def cutter(q,r,shirt='c8281f',blade='f4efe4'):
    """A Thames cutter as the watermen race them: six at the oars, a cox, a flag at the stern.
    Measured in life size, so set it down at the scale of the scene."""
    L,B=10.4,1.55
    rim=lambda x: .42+.32*abs(2*x/L)**2.6
    half=lambda t: B/2*max(.03,1-abs(2*t)**2.3)**.8
    shell(q,[(t*L,half(t)) for t in (-.5,-.46,-.38,-.25,0.,.25,.38,.46,.5)],
          [(.55,-.2,'timber'),(.9,.08,'timber'),(.97,lambda x: rim(x)-.13,'River navy'),(1.,rim,'River white'),(.86,rim,'timber'),(.8,.16,'')],.16,'Deck boards')
    for i in range(6):
        x,s=2.9-1.05*i,(-1)**i
        f=Berth(q,x,0,.38,pi)
        q.block(x,0,.34,.26,1.2,.05,'timber')
        skin=r.choice(skins)
        rounds(f,[(0,0,0,.13,.19),(.1,0,.3,.11,.16),(.22,0,.58,.12,.22),(.26,0,.7,.06,.09)],shirt)
        rounds(f,[(.29,0,.68,.06,.06),(.32,0,.82,.1,.09),(.31,0,.94,.07,.07)],skin)
        rounds(f,[(.27,0,.8,.1,.1),(.29,0,.93,.1,.1),(.3,0,1.,.05,.05)],r.choice(hairs))
        hand,lock=Vector((.86,-s*.08,.42)),Vector((.45,s*.98*B/2,.22))
        for t in (-1,1):
            f.tube((.05,t*.1,.04),(.62,t*.12,.2),.09,'f4efe4',.07,4)
            f.tube((.2,t*.2,.56),tuple(hand+Vector((0,t*.1,0))),.055,shirt if t>0 else skin,.045,3)
        reach=lambda t: hand.lerp(lock,t)
        f.tube(tuple(reach(0)),tuple(reach(3.9)),.045,'e2c690',n=4)
        p=[tuple(reach(t)+Vector((w,0,.0))) for t,w in ((3.7,-.09),(4.7,-.1),(4.7,.1),(3.7,.09))]
        f.face(p if s<0 else p[::-1],blade)
    f=Berth(q,-3.9,0,.44)
    rounds(f,[(0,0,0,.15,.2),(0,0,.5,.12,.23),(0,0,.64,.06,.09)],'33415c')
    rounds(f,[(.03,0,.62,.06,.06),(.05,0,.76,.1,.09),(.04,0,.88,.07,.07)],'ebb890')
    rounds(f,[(0,0,.76,.1,.1),(.01,0,.88,.12,.11),(.02,0,.95,.05,.05)],'241f1d')
    q.block(-3.9,0,.36,.4,1.1,.05,'timber')
    q.vertical(-4.9,0,.6,1.9,.03,'timber',n=4)
    return -4.9,0,1.9


def kayak(q,r,paint,coat,side=1):
    """A sea kayak with one blade in the water, in life size too."""
    disc=[(cos(i*pi/3),sin(i*pi/3)) for i in range(6)]
    rings(q,[[(2.5*u,.33*max(.06,1-u*u)**.7*c,.1+.2*u*u+.17*max(.18,1-u*u)**.5*e) for c,e in disc] for u in (-1.,-.8,-.45,0.,.45,.8,1.)],paint)
    rounds(q,[(-.1,0,.24,.36,.24),(-.1,0,.31,.33,.22)],'Tyre',8)
    f=Berth(q,-.15,0,-.44,0.,1.76)
    skin=r.choice(skins)
    rounds(f,[(0,0,.42,.08,.105),(.02,0,.77,.075,.13),(.015,0,.835,.036,.05)],coat)
    rounds(f,[(.03,0,.82,.035,.035),(.035,0,.9,.06,.055),(.03,0,.97,.043,.04)],skin)
    rounds(f,[(0,0,.88,.063,.063),(.01,0,.965,.066,.062),(.015,0,1.01,.03,.03)],r.choice(('f4efe4','2f5d86','3a2a22')))
    a,c=(.45,-1.05*side,1.05),(.5,1.05*side,.1)
    q.tube(a,c,.03,'Tyre',n=4)
    for p,g in ((a,.12),(c,-.12)):
        blade=[(p[0]-.12,p[1],p[2]),(p[0]+.12,p[1],p[2]),(p[0]+.1,p[1]*1.36,p[2]+g*1.1),(p[0]-.1,p[1]*1.36,p[2]+g*1.1)]
        q.face(blade,'e9b32a')
        q.face([(x,y,z-.02) for x,y,z in blade[::-1]],'e9b32a')
    for t in (-1,1):
        f.tube((.02,t*.12,.79),(.3,t*.3,.62-.1*t*side),.032,coat,.024,3)


def swan(q,x,y,turn,k=.17):
    f=Berth(q,x,y,0,turn,k)
    disc=[(cos(i*pi/3),sin(i*pi/3)) for i in range(6)]
    rings(f,[[(u,w*c,z+h*e) for c,e in disc] for u,z,w,h in ((-.42,.24,.02,.02),(-.33,.17,.1,.07),(-.12,.12,.17,.14),(.1,.1,.155,.125),(.26,.12,.07,.08))],'fbf8f0')
    rope(f,[(.2,0,.14),(.31,0,.27),(.28,0,.45),(.29,0,.58),(.39,0,.62)],.045,'fbf8f0',4)
    f.tube((.38,0,.625),(.51,0,.58),.036,'dc6c39',.01,4)


def gull(q,x,y,z,turn,k=.15,flying=False):
    f=Berth(q,x,y,z,turn,k)
    disc=[(cos(i*2*pi/5),sin(i*2*pi/5)) for i in range(5)]
    rings(f,[[(u,w*c,v+h*e) for c,e in disc] for u,v,w,h in ((-.32,.1,.02,.02),(-.1,.1,.09,.08),(.14,.13,.08,.08),(.28,.2,.05,.05))],'fbf8f0')
    f.tube((.27,0,.2),(.4,0,.18),.02,'e9b32a',.006,3)
    for s in (-1,1):
        f.face([(.12,s*.09,.13),(-.34,s*.05,.12),(-.12,s*.1,.05)][::-s],'9aa4ad')


def rescue_launch():
    """A Thames lifeboat in a turn. Orange collar, open cockpit and a low arch over the jets."""
    group('13  •  Lower Pool')
    b,r=city_parts(),Random(421)
    x,d,turn,k=2.37,-36.42,-.253,.206
    q=Berth(b,x,d,river,turn,k)
    surface('Rescue orange','ff5c15',.45,glow=.094)
    surface('Rescue blue','3a99ff',.29,glow=8.)
    orange='Rescue orange'
    rim=lambda x: .79+.48*max(0.,(x-1.2)/3.8)**1.9
    plan=[(-5.,1.36),(-4.52,1.59),(-3.,1.682),(.28,1.698),(1.87,1.616),
          (3.26,1.314),(4.23,.839),(4.91,.312),(5.02,.059)]
    shell(q,plan,[(.62,-.42,'River navy'),(.82,.23,'Barge black'),
                  (.96,lambda x:rim(x)-.33,orange),(1.,lambda x:rim(x)-.12,'Tyre'),
                  (1.,lambda x:rim(x)+.017,orange),(.94,lambda x:rim(x)+.23,orange),
                  (.78,rim,'River navy'),(.77,.55,'')],.55,'Deck grey')
    for s in (-1,1):
        rope(q,[(a,s*.881*w,rim(a)+.247) for a,w in plan],.047,'Tyre',5)
        for u in (-4.1,-2.66,-1.22,.22,1.66):
            q.block(u,s*1.46,1.013,.26,.299,.108,'River white')
        q.block(-4.91,s*.74,.348,.796,.56,.4,'Tyre')
        rope(q,[(-3.83,s*1.2,.592),(-4.08,s*.83,2.55),(-4.08,0,2.55)],.077,orange,6)
        q.tube((-3.07,s*1.22,.58),(-4.01,s*.87,2.29),.055,'Deck grey',n=5)
        q.block(-4.08,s*.77,2.679,.4,.33,.18,'Rescue blue')
        q.block(-1.23,s*.571,.786,.671,.43,.43,'Tyre')
        q.block(-1.516,s*.571,1.154,.149,.42,.725,'Tyre')
    q.vertical(-4.08,0,2.55,3.97,.049,'Deck grey',.028,n=6)
    q.vertical(-4.08,0,3.81,4.03,.098,bulb,n=5)
    q.block(-4.07,0,2.843,.379,.876,.241,'River white')
    q.block(.25,0,.89,1.186,2.082,.748,orange)
    for s in (-1,1):
        q.block(.271,1.055*s,1.285,.943,.112,.5,'River navy')
        q.tube((.934,s*1.015,1.1),(.57,s*1.016,1.842),.041,'River white',n=5)
    q.face([(.854,-1.,1.207),(.854,1.,1.207),(.552,1.,1.815),(.552,-1.,1.815)],'Sea glass')
    q.tube((.544,-1.03,1.857),(.544,1.03,1.857),.044,'Deck grey')
    q.block(2.23,0,.82,1.37,1.67,.554,'River navy')
    q.block(2.43,0,1.103,.71,.7,.067,'River white')
    for u,v in ((-1.18,-.567),(-1.18,.567),(-2.595,-.81),(-2.595,.81)):
        crew=person(q,u,v,.985 if u>-2 else .56,pose='sit' if u>-2 else 'stand',
                    h=.354,coat='ffbf29',legs='River navy',hat='River white',
                    hands=((.34,-.14,.709),(.34,.14,.709)),r=r)
        rounds(crew,[(0,0,.13 if u>-2 else .55,.104,.136),
                      (0,0,.359 if u>-2 else .779,.1,.153)],orange,6)
    for u,v in ((-.19,-1.07),(-.19,1.07),(4.85,0)):
        tuft(q,u,v,1.493,.148,bulb)
    b.draw('Lower Pool • rescue launch',0,0,0)
    lamp('Launch • work light',xyz(*q.where(-3.33,0,2.54)),6.71,.105,'ffcf88')
    lamp('Launch • console',xyz(*q.where(-.46,-.64,1.62)),2.42,.08,'ffbf71')
    # The wake bends away from the straight line of the pier. Stagger the crests so
    # that each rises above the ripples and reflections remain broken between them.
    spray=city_parts()
    wake=Berth(spray,x,d,river,turn)
    for edge in (False,True):
        for side in (-1,1):
            for i in range(116):
                t=r.random()**1.54
                u=(.88-7.34*t) if edge else (-.878-4.73*t)
                spread=(.065+.427*(1-exp(-2.85*(.88-u)))+.188*(.88-u)) if edge else .106
                scatter=.128+.502*t if edge else .249+.183*t
                v=.067*min(0,u)**2+side*spread+scatter*r.uniform(-.7,1.)
                length=r.uniform(.071,.32)*(1-.44*t)
                w=r.uniform(.014,.091)*(1-.52*t)
                slope=.134*min(0,u)+r.uniform(-.275,.231)
                if edge:
                    slope-=side*(.188+1.217*exp(-2.85*(.88-u)))
                z=r.uniform(.045,.11)+(.071 if edge else .03)*(1.-t)**5
                crest=r.uniform(.002,.053)*(1.-t)
                wake.face([(u-length,v-length*slope,z),(u,v-w,z+crest),
                           (u+length,v+length*slope,z+.011),(u,v+w,z+.005)],
                          ('Wash white','Wash pale','Wash thin')[min(2,int(2.61*t+r.random()*.94))])
            # Detached spray above the shoulders of the bow.
            if edge:
                for i in range(24):
                    u=r.uniform(-.307,.81)
                    v=side*(.414-.238*u+r.uniform(.014,.188))
                    z=r.uniform(.092,.245)
                    wake.face([(u,v,z),(u-.14,v+side*.114,z-.058),
                               (u-.041,v+side*.073,z+.035)],'Wash white')
    foam=spray.draw('Lower Pool • turning wake',0,0,0)
    foam.visible_shadow=foam.visible_glossy=False


def under_way():
    """What moves on the river. The tow and the barge head for the bridge, the river bus comes from it."""
    r=Random(1894)
    b=city_parts()
    at=1.94,-18.6,2.62
    q=Berth(b,at[0],at[1],river,at[2])
    truck=sailing_barge(q,r)
    small=Berth(q,-3.55,.12,0,.06)
    dinghy(small)
    rope(q,slack((-2.24,.1,.3),(-3.2,.12,.09),.05),.0045)
    b.draw('Lower Pool • sailing barge',0,0,0)
    flag('Lower Pool • bob of the barge',q.where(truck[0],0,4.24),.36,.17,-.35,lambda i,j: 'c8281f' if (i-2.5)**2+(j-2.5)**2>3. else 'f4efe4')
    flag('Lower Pool • ensign of the barge',q.where(-2.42,.17,1.42),.34,.21,-.35,ensign)
    wash(*at,4.5,.98,30,.55,.8)
    lamp('Barge lantern',xyz(*q.where(-.6,.8,.62)),9.,.2,'ffb468')

    b=city_parts()
    at=22.4,-14.6,-.36
    q=Berth(b,at[0],at[1],river,at[2])
    staff=river_bus(q,r)
    b.draw('Lower Pool • river bus',0,0,0)
    flag('Lower Pool • ensign of the river bus',q.where(*staff),.34,.21,pi-.6,ensign)
    wash(*at,5.4,1.4,64,.8,1.7)

    # The tow: a tug, a short wire and two lighters full of containers.
    b=city_parts()
    way,x,d=2.72,14.9,-37.2
    c,s=cos(way),sin(way)
    q=Berth(b,x,d,river,way)
    hook=tug(q,r)
    row=q
    last=hook
    for k,(gone,bend,stack) in enumerate(((3.95,.05,((2,1),(2,2),(1,2))),(7.75,.11,((1,2),(2,2),(2,1))))):
        f=Berth(b,x-c*gone+s*bend*gone*.5,d-s*gone-c*bend*gone*.5,river,way+bend)
        container_lighter(f,r,stack)
        for v in (-.3,.3):
            a,e=Vector(row.where(last[0],v*(k>0),last[2])),Vector(f.where(1.63,v,.3))
            rope(b,slack(a,e,.03),.007,'3b3a3c')
        row,last=f,(-1.63,0,.3)
    person(row,-1.2,-.44,.21,2.,coat='e0792c',r=r)
    b.draw('Lower Pool • tow',0,0,0)
    wash(x,d,way,2.7,.94,24,.5,.9)

    b=city_parts()
    at=7.81,-30.2,2.2
    q=Berth(b,at[0],at[1],river,at[2],.154)
    staff=cutter(q,r)
    b.draw('Lower Pool • rowing cutter',0,0,0)
    flag('Lower Pool • flag of the cutter',q.where(*staff),.17,.11,-.3,ensign)
    wash(*at,1.6,.26,13,.3,.8)
    for i,(x,d,a,paint,coat,side) in enumerate(((6.6,-50.4,1.9,'dc6c39','2f5d86',1),(7.75,-52.1,2.15,'e9b32a','b8402f',-1))):
        b=city_parts()
        kayak(Berth(b,x,d,river,a,.165),r,paint,coat,side)
        b.draw('Lower Pool • kayak',0,0,0)
        wash(x,d,a,.8,.11,7,.2,.8)


tower_flags()
under_way()
rescue_launch()


def wharf_frame(b,s,out=0.,z=0.,turn=0.,k=1.):
    """A frame at the river wall, s metres from the bridge: x downstream along the wall, y over the water, z from its level."""
    x,d,a=quay(s,-out)
    return Berth(b,x,d,river+z,a+turn,k)


ground=quay_z+.02-river


def gangway(b,a,e,wide=.36,h=.2,m='River white'):
    """A trussed gangway between two points of the scene."""
    a,e=Vector(a),Vector(e)
    along=(e-a).normalized()
    side=along.cross(up).normalized()*wide/2
    n=max(4,round((e-a).length/.4))
    for i in range(n):
        p,t=a.lerp(e,i/n),a.lerp(e,(i+1)/n)
        b.face([p-side,t-side,t+side,p+side],'Deck boards')
        b.face([p+side-up*.03,t+side-up*.03,t-side-up*.03,p-side-up*.03],'Deck boards')
        for s in (-1,1):
            k=side*s
            for v in (0.,h):
                b.tube(p+k+up*v,t+k+up*v,.012,m,n=3)
            b.tube(p+k+up*h*(i%2),t+k+up*h*(1-i%2),.008,m,n=3)


def landing_pier():
    """A floating landing pier for the river buses, with its shelter, and an old saloon launch on its lines."""
    r=Random(1999)
    b=city_parts()
    q=wharf_frame(b,pier_gate-1.,3.45)
    # Pontoon with fenders and a deck of boards.
    q.block(0,0,.03,6.4,1.34,.3,'River navy')
    q.block(0,0,.149,6.46,1.4,.05,'River white')
    q.block(0,0,.188,6.3,1.24,.03,'Deck boards')
    for s in (-1,1):
        for i in range(9):
            q.tube((-2.9+.7*i,s*.705,.1),(-2.66+.7*i,s*.705,.1),.045,'Tyre',n=6)
    z=.203
    rail(q,[(-3.1,-.6,z),(.74,-.6,z)],.18)
    rail(q,[(1.26,-.6,z),(3.1,-.6,z),(3.1,.6,z)],.18)
    rail(q,[(-3.1,-.6,z),(-3.1,.6,z),(-2.6,.6,z)],.18)
    # Shelter: a glass wall towards the land under a wing of white steel that glows from below.
    for u in (-2.8,-1.9,-1.,-.1):
        q.vertical(u,-.42,z,z+.6,.018,'River white',n=5)
        q.tube((u,-.42,z+.58),(u,.3,z+.7),.016,'River white',n=4)
    for i in range(5):
        u=-2.78+.535*i
        for s in (-1,1):
            p=[(u,-.44+.004*s,z+.06),(u+.5,-.44+.004*s,z+.06),(u+.5,-.44+.004*s,z+.5),(u,-.44+.004*s,z+.5)]
            q.face(p if s<0 else p[::-1],'Cabin glass')
    wing=[(-.54,.6),(-.3,.655),(0.,.7),(.34,.73)]
    x0,x1=-3.,.1
    for lift,m,flip in ((.018,'River white',1),(0.,'dfe4e4',-1)):
        ribbon(q,[[(u,v,z+w+lift) for u in (x0,x1)] for v,w in wing][::flip],m)
    for u,flip in ((x0,1),(x1,-1)):
        for (v,w),(t,h) in zip(wing,wing[1:]):
            q.face([(u,v,z+w),(u,v,z+w+.018),(u,t,z+h+.018),(u,t,z+h)][::flip],'River blue')
    for (v,w),flip in ((wing[0],1),(wing[-1],-1)):
        q.face([(x0,v,z+w),(x1,v,z+w),(x1,v,z+w+.018),(x0,v,z+w+.018)][::flip],'River blue')
    q.block(-1.45,-.06,z+.665,2.4,.05,.012,'Porthole')
    for u in (-2.3,-1.3,-.4,2.2):
        v=-.3 if u<1 else -.42
        q.block(u,v,z+.1,.7,.14,.018,'timber')
        for s in (-1,1):
            q.block(u+s*.27,v,z+.045,.03,.1,.09,'Deck grey')
    for u,v,a in ((-1.5,-.29,.1),(-.55,-.29,-.2),(-.2,-.29,.2),(2.04,-.4,-.1),(2.36,-.4,.3)):
        person(q,u,v,z+.11,pi/2+a,'sit',r=r)
    # A board of sailings, buoys, and everybody who waits on the open deck for the next boat.
    q.block(.42,-.52,z+.34,.5,.03,.3,'River blue')
    q.face([(.21,-.501,z+.24),(.63,-.501,z+.24),(.63,-.501,z+.44),(.21,-.501,z+.44)][::-1],'River white')
    q.face([(.21,-.539,z+.24),(.63,-.539,z+.24),(.63,-.539,z+.44),(.21,-.539,z+.44)],'River white')
    for u in (.24,.6):
        q.vertical(u,-.52,z,z+.5,.012,'Deck grey',n=4)
    for u in (-2.9,2.9):
        lifebuoy(q,u,-.62,z+.12,0,1.1)
    for u,v,a,n in ((.42,.3,pi/2,2),(.92,.42,1.2,1),(1.2,.05,2.4,3),(1.72,.38,pi/2,2),(1.86,-.05,.5,1),(2.3,.32,1.9,3),(2.86,.15,pi,2),(2.74,-.3,2.6,1)):
        for i in range(n):
            person(q,u+.13*i-.06*n,v+r.uniform(-.07,.07),z,a+r.uniform(-.5,.5),h=.19 if i==2 else .27,r=r)
    dog(Berth(q,1.52,-.2,z,.4),'d9c49b')
    # Steel piles hold the pontoon as the tide lifts and drops it.
    for u in (-3.35,3.35):
        for v in (-.38,.42):
            q.vertical(u,v,-.4,1.5,.075,'Deck grey',n=9)
            q.vertical(u,v,1.5,1.6,.085,'River white',.02,9)
            q.vertical(u,v,1.3,1.42,.08,'e9b32a',n=9)
            q.vertical(u,v,-.4,.14,.079,'Foreshore mud',n=9)
    # The gangway from the walk, with its gate.
    g=wharf_frame(b,pier_gate)
    top,foot=Vector(g.where(0,-.34,ground+.05)),Vector(q.where(1.,-.52,z+.03))
    gangway(b,top,foot)
    for s in (-1,1):
        g.vertical(s*.24,-.42,ground,ground+.62,.022,'River blue',n=6)
    g.block(0,-.42,ground+.66,.66,.06,.13,'River blue')
    g.block(0,-.455,ground+.66,.5,.012,.06,'River white')
    for t,a in ((.3,0),(.55,pi),(.8,0)):
        p=top.lerp(foot,t)
        person(b,p.x,p.y,p.z+.004,atan2(g.s,g.c)+pi/2+a,r=r)
    b.draw('Lower Pool • landing pier',0,0,0)
    b=city_parts()
    f=wharf_frame(b,pier_gate-1.3,4.72,0,pi)
    saloon_launch(f,r)
    for u,t in ((-1.5,1.6),(1.5,-1.95)):
        rope(b,slack(f.where(u,.34,.3),q.where(t,.6,.24),.03),.006)
    b.draw('Lower Pool • saloon launch',0,0,0)
    lamp('Landing pier',xyz(*q.where(1.2,.2,z+.75)),6.,.3,'ffc27c')


def saloon_launch(q,r):
    """An excursion boat of the thirties: varnished saloon, benches on the roof."""
    L,B=3.9,.84
    sheer=lambda x: .24+.1*abs(2*x/L)**2.4
    half=lambda t: B/2*(max(.03,1-((t-.12)/.38)**2.2)**.8 if t>.12 else 1-.45*max(0.,(-.28-t)/.22)**2)
    shell(q,[(t*L,half(t)) for t in (-.5,-.47,-.4,-.28,-.05,.12,.25,.35,.42,.47,.5)],
          [(.8,-.12,'Barge red'),(.95,.03,'River white'),(1.,lambda x: sheer(x)-.075,'Barge green'),(1.01,sheer,'timber'),(.93,sheer,'River white'),(.92,.17,'')],.17,'Deck boards')
    q.block(-.1,0,.31,2.5,.64,.28,'Mahogany')
    panes(q,-1.28,1.08,.324,.27,.4,9)
    lights(q,1.154,.56,.27,.4,3)
    q.block(-.1,0,.462,2.66,.74,.026,'River white')
    q.block(-.1,0,.48,2.56,.66,.012,'Deck boards')
    z=.487
    rail(q,[(-1.36,.33,z),(-1.36,-.33,z),(1.14,-.33,z),(1.14,.33,z),(-1.36,.33,z)],.15)
    for i in range(6):
        for s in (-1,1):
            u=-1.1+.32*i
            q.block(u,s*.16,z+.075,.08,.22,.014,'timber')
            q.block(u-.05,s*.16,z+.12,.012,.22,.06,'timber')
            for v in (-.055,.06):
                if r.random()<.55:
                    guest(q,u,s*.16+v,z+.084,r.uniform(-.5,.5),r=r)
    q.block(1.32,0,.36,.3,.5,.36,'Mahogany')
    lights(q,1.476,.46,.4,.52,3)
    panes(q,1.18,1.46,.254,.4,.52,1)
    q.block(1.32,0,.556,.4,.6,.026,'River white')
    turned(q,-1.22,0,[(z,.06),(z+.26,.056)],'Barge green',8)
    turned(q,-1.22,0,[(z+.26,.06),(z+.31,.058)],'Barge black',8)
    q.vertical(1.7,0,.2,1.05,.01,'timber',n=4)
    q.vertical(-1.9,0,.26,.75,.01,'timber',n=4)
    festoon(q,(1.7,0,1.03),(-1.22,0,z+.34),.05,15)
    for u,v,a in ((-1.62,.1,pi),(1.62,-.08,.3)):
        person(q,u,v,.17,a,r=r)


def foreshore():
    """Low water at the old stairs: a hard of stones and shingle, the stumps of a jetty and two people who look for finds."""
    r=Random(1666)
    s0,s1,nu,nv=41.6,57.4,46,8
    def reach(t):
        return max(0.,sin(pi*t))**.55*(4.75+.5*sin(7.3*t+1.)+.3*sin(19.*t))
    def height(t,v):
        return -.17+(.45*max(0.,sin(pi*t))**.5+.17)*(1-v)**.8
    def beach(i,j):
        t,v=i/nu,j/nv
        x,d,_=quay(s0+(s1-s0)*t,.05-(reach(t)+.35)*v)
        return xyz(x,d,river+height(t,v)+.022*sin(4.3*x+1.7*d)*(1-v)*(j>0)+r.uniform(-.008,.008))
    ob=grid_mesh('Horselydown • old hard',nu,nv,beach,'Foreshore shingle')
    ob.data.materials.append(material('Foreshore mud'))
    for p in ob.data.polygons:
        if p.center.z-river<.075:
            p.material_index=1
    def level(s,out):
        t=(s-s0)/(s1-s0)
        return height(t,min(1.,max(0.,(out+.05)/(reach(t)+.35))))

    b=city_parts()
    # Stone stairs run straight out from the wall.
    q=wharf_frame(b,stairs)
    n,tread,rise=15,.17,.056
    for i in range(n):
        z=ground-.02-rise*i
        q.block(0,.1+tread*i,(z-.4)/2,.84,tread+.01,z+.4,('Coping stone','River wall')[i%2])
    for s in (-1,1):
        for i in range(0,n,4):
            q.vertical(s*.39,.1+tread*i,ground-.05-rise*i,ground+.2-rise*i,.013,'iron',n=4)
        q.tube((s*.39,.1,ground+.19),(s*.39,.1+tread*(n-1),ground+.19-rise*(n-1)),.009,'iron',n=3)
    for i,u,a in ((4,-.2,.1),(4,.05,-.1),(9,.18,.2)):
        person(q,u,.02+tread*i,ground-.02-rise*i,pi/2+a,'sit',r=r)
    person(q,-.1,.1+tread*12,ground-.02-rise*12,pi/2,r=r)
    # Oak posts of a jetty that is long gone, some still under their beam.
    q=wharf_frame(b,54.6)
    for i in range(7):
        for s in (-1,1):
            if (i,s) in ((3,1),(5,-1)):
                continue
            h=.66-.06*i+r.uniform(-.12,.1)
            u,v=s*.3+r.uniform(-.03,.03),1.15+.62*i
            q.tube((u,v,-.35),(u+r.uniform(-.05,.05),v+.03,h),.055,'6b5644',.047,6)
            q.vertical(u,v,-.35,.05,.0585,'Foreshore mud',n=6)
    q.tube((-.42,1.15,.55),(.44,1.16,.6),.04,'6b5644',n=5)
    q.tube((-.4,2.38,.42),(.42,2.41,.4),.04,'6b5644',n=5)
    gull(q,-.31,3.63,.42,1.2)
    gull(q,.02,1.16,.62,2.4)
    # Two with a bucket and a small spade, bent over what the tide has left. A dog waits.
    for s,out,a,coat,hat in ((49.7,3.25,.6,'d9a441','4d6b52'),(51.9,2.75,2.3,'2f5d86','c97b52')):
        f=wharf_frame(b,s,out,level(s,out))
        bent(f,a,coat,hat,r)
        f.vertical(.24,.12,0,.08,.038,'b8402f' if a<1 else 'f4efe4',.046,7)
    dog(wharf_frame(b,50.8,3.1,level(50.8,3.1),2.6),'8a5a35')
    f=wharf_frame(b,46.7,3.2,level(46.7,3.2))
    person(f,0,0,0,1.2,r=r)
    person(f,.18,.02,0,1.9,h=.18,r=r)
    # Boulders at the foot of the stairs, baulks and weed that the river has left.
    for i in range(26):
        s=r.uniform(43.4,55.4)
        out=r.uniform(1.6,3.9)*sin(pi*(s-s0)/(s1-s0))**.5
        k=r.uniform(.035,.09)
        f=wharf_frame(b,s,out,level(s,out),r.uniform(0,3))
        rounds(f,[(0,0,-.03,1.2*k,k),(.1*k,0,.35*k,k,.8*k),(.1*k,.1*k,.75*k,.45*k,.35*k)],('8a7a68','6b6055','5d6b4a')[i%3],5)
    for s,out,a in ((48.9,3.0,.3),(53.1,2.3,1.9),(44.2,2.2,.9)):
        f=wharf_frame(b,s,out,level(s,out)+.02,a)
        f.block(0,0,0,.7,.07,.06,'6b5644')
    for s,out,a in ((44.4,2.9,.4),(45.1,3.2,2.),(52.9,3.2,1.),(48.3,3.6,2.6)):
        gull(wharf_frame(b,s,out,level(s,out)-.01),0,0,0,a)
    # A skiff left upside down above the tide.
    f=wharf_frame(b,45.9,2.5,level(45.9,2.5)+.1,.5)
    keel=lambda k,z: [(-.42*k,-.13*k,z),(.3*k,-.14*k,z),(.5*k,0,z),(.3*k,.14*k,z),(-.42*k,.13*k,z)]
    rings(f,[keel(1.,-.1),keel(.92,0.),keel(.7,.06)],'Barge green')
    b.draw('Lower Pool • old stairs and jetty',0,0,0)

    # Small waves run up the shingle and leave a broken edge of foam.
    b=city_parts()
    t=.04
    while t<.95:
        long=r.uniform(.012,.03)
        for k in range(r.choice((1,2,2))):
            m,w=(('Wash white',.03),('Wash pale',.022))[k]
            line=[]
            for u in (t+.004*k,t+.5*long,t+long):
                v=1-((.022-.016*k+.17)/(.45*sin(pi*u)**.5+.17))**1.25
                out=(reach(u)+.35)*v-.05+.09*k+.02*sin(63*u)
                line.append((u,out))
            (a,p0),(c,p1),(e,p2)=line
            mid=quay(s0+(s1-s0)*c,-p1-w)[:2],quay(s0+(s1-s0)*c,-p1+w)[:2]
            ends=quay(s0+(s1-s0)*a,-p0)[:2],quay(s0+(s1-s0)*e,-p2)[:2]
            z=river+.055+.006*k
            b.face([(*ends[0],z),(*mid[1],z),(*ends[1],z),(*mid[0],z)],m)
        t+=long*r.uniform(.8,1.3)
    b.draw('Lower Pool • lapping water',0,0,0).visible_shadow=False


def bent(q,turn,coat,hat,r):
    """Somebody who stoops to look at the ground."""
    f=Berth(q,0,0,0,turn,.27)
    for s in (-1,1):
        f.tube((-.04,s*.08,0),(-.06,s*.07,.46),.05,'2f3a4c',.07,4)
        f.tube((.26,s*.1,.62),(.34,s*.1,.2),.036,coat,.028,3)
    f.tube((-.08,0,.44),(.28,0,.66),.1,coat,.12,5)
    rounds(f,[(.36,0,.58,.05,.05),(.38,0,.68,.065,.06),(.36,0,.76,.04,.04)],r.choice(skins))
    rounds(f,[(.37,0,.7,.085,.08),(.36,0,.79,.04,.04)],hat,6)


def dog(q,tone,k=.155):
    f=Berth(q,0,0,0,0,k)
    disc=[(cos(i*2*pi/5),sin(i*2*pi/5)) for i in range(5)]
    rings(f,[[(u,w*c,z+h*e) for c,e in disc] for u,z,w,h in ((-.36,.42,.05,.05),(-.3,.42,.11,.11),(.12,.42,.12,.14),(.3,.5,.07,.09),(.42,.68,.08,.09),(.66,.66,.035,.035))],tone)
    for a in (-.26,.2):
        for s in (-1,1):
            f.tube((a,s*.07,.38),(a+.02,s*.07,0),.036,tone,.028,3)
    f.tube((-.34,0,.46),(-.54,0,.7),.03,tone,.014,3)


landing_pier()
foreshore()


# Below the wharf old lighters and barges lie abreast in the river, with gardens in their holds.
paintwork=(('Barge green','River white'),('23344f','e9b32a'),('7a2f2a','efe0bd'),('Barge black','c2402c'),('3f6d86','River white'),('4a5a3c','efe0bd'),('5b3a56','River white'))
blooms=('d8402f','f0a4a8','f4efe4','e9b32a','b05a9a','7d8f45','6d8a35')


def pots(q,x0,x1,y,z,n,r):
    """A row of pots and boxes in flower."""
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n
        q.block(x,y,z+.028,.07,.07,.056,'b8674a' if r.random()<.6 else '3f5661')
        tuft(q,x,y,z+.09,.05,'55703f' if r.random()<.5 else '6d8a4c')
        tuft(q,x+r.uniform(-.02,.02),y+r.uniform(-.02,.02),z+.13,.028,r.choice(blooms))


def washing(q,a,e,n,r):
    """Clothes on a line."""
    a,e=Vector(a),Vector(e)
    rope(q,slack(a,e,.02),.004,'e9e2d2')
    along=(e-a).normalized()
    for i in range(n):
        p=a.lerp(e,(i+.6)/(n+.2))-up*.02
        w,h=r.uniform(.05,.085),r.uniform(.1,.19)
        m=r.choice(('f4efe4','c4543c','8fb3c4','f4efe4','e9b32a','2f5d86'))
        k=[p-along*w,p+along*w,p+along*w*.9-up*h,p-along*w*.9-up*h]
        off=along.cross(up)*.003
        q.face([c+off for c in k],m)
        q.face([c-off for c in k[::-1]],m)


def deck_chair(q,x,y,z,turn,m,r,taken=False):
    f=Berth(q,x,y,z,turn)
    for s in (-1,1):
        f.tube((.12,s*.05,0),(-.1,s*.05,.17),.008,'timber',n=3)
        f.tube((-.08,s*.05,0),(.1,s*.05,.1),.008,'timber',n=3)
    ribbon(f,[[(u,s*.05,w) for u,w in ((.1,.1),(0.,.05),(-.1,.17))] for s in (-1,1)],m)
    ribbon(f,[[(u,s*.05,w-.004) for u,w in ((.1,.1),(0.,.05),(-.1,.17))] for s in (1,-1)],m)
    if taken:
        guest(f,-.01,0,.06,0,.25,r)


def dutch_barge(q,r,L=4.,paint=0,house='Mahogany',top='c9c2ae',things='',boards=False):
    """A Dutch sailing barge that has become a home: full bows, a long coach roof, the wheelhouse aft."""
    B=.24*L
    paint,trim=paintwork[paint%len(paintwork)]
    sheer=lambda x: .23+.15*abs(2*x/L)**2.6
    deck=lambda x: sheer(x)-.05
    half=lambda t: B/2*max(.16,1-abs(2*t)**4.6)**.55
    shell(q,[(t*L,half(t)) for t in (-.5,-.49,-.46,-.4,-.3,-.1,.12,.3,.4,.46,.49,.5)],
          [(.8,-.12,'Barge red'),(.96,.03,paint),(1.015,lambda x: sheer(x)-.085,trim),(1.02,lambda x: sheer(x)-.06,paint),(1.01,sheer,'timber'),(.94,sheer,paint),(.93,deck,'')],deck,'Deck boards')
    a,e,w=-.15*L,.33*L,.33*B
    z=.17
    q.block((a+e)/2,0,z+.12,e-a,2*w,.24,house if house!='Mahogany' else 'efe0bd')
    panes(q,a+.06,e-.06,w+.005,z+.09,z+.19,max(4,round((e-a)/.27)),'Porthole' if L>4.1 else 'Cabin glass',.2)
    for t,h in ((1.,.254),(.62,.276)):
        q.block((a+e)/2,0,z+h,e-a+.05-.2*(1-t),2*w*t+.05,.028,top)
    roof=z+.29
    # Wheelhouse with panes all round and a roof that overhangs.
    c,l=-.24*L,.13*L
    q.block(c,0,z+.13,l,1.66*w,.26,house)
    q.block(c,0,z+.36,l-.03,1.62*w,.2,'Cabin glass')
    for i in (-1,0,1):
        for s in (-1,1):
            q.block(c+i*(l/2-.02),s*.81*w,z+.36,.034,.034,.204,house)
    for s in (-1,1):
        q.block(c+s*(l/2-.015),0,z+.36,.034,.03,.204,house)
    q.block(c,0,z+.475,l+.1,1.9*w,.03,'River white')
    q.block(c,0,z+.498,l-.02,1.6*w,.018,top)
    # Bow: windlass, bollards and the mast in its tabernacle.
    q.tube((.4*L,-.13,deck(.4*L)+.08),(.4*L,.13,deck(.4*L)+.08),.04,'Barge black',n=6)
    for u in (.44*L,-.45*L):
        for s in (-1,1):
            q.vertical(u,s*.14,deck(u),deck(u)+.09,.02,'Barge black',n=5)
    q.vertical(a+.22*(e-a),.2*w,roof,roof+.2,.02,'Deck grey',n=6)
    q.vertical(a+.22*(e-a),.2*w,roof+.2,roof+.225,.04,'Deck grey',.01,6)
    if boards:
        for s in (-1,1):
            y=1.02*B/2 if s>0 else -1.02*B/2-.035
            polygon(q,[(.34,.27),(.24,.32),(-.42,.27),(-.56,.14),(-.44,.0),(-.1,-.02),(.28,.17)],y,.035,'timber')
    mast=.36*L
    if 'mast' in things:
        q.vertical(mast,0,.2,1.75,.028,'c08a52',.014,6)
        festoon(q,(.49*L,0,sheer(.49*L)+.04),(mast,0,1.66),.05,10)
        festoon(q,(mast,0,1.66),(c,0,z+.56),.14,15)
        q.vertical(c,0,z+.5,z+.58,.01,'c08a52',n=4)
    elif 'boom' in things:
        q.tube((mast,0,.52),(c+.1,0,z+.56),.028,'c08a52',.018,6)
        q.vertical(mast,0,.2,.6,.04,'Barge black',n=5)
    if 'wash' in things:
        q.vertical(e-.05,.1,roof,roof+.34,.01,'timber',n=4)
        washing(q,(e-.05,.1,roof+.33),(c+l/2,.1,z+.47),7,r)
    if 'sun' in things:
        for i in range(3):
            u=a+.3+.3*i
            p=[(u,-.8*w,roof+.03),(u+.26,-.8*w,roof+.03),(u+.26,-.1*w,roof+.1),(u,-.1*w,roof+.1)]
            q.face(p,'River navy')
            q.face([(x,y,v-.012) for x,y,v in p[::-1]],'Deck grey')
    if 'pots' in things:
        pots(q,a+.3,e-.1,.72*w,roof,round((e-a)/.21),r)
        pots(q,a+.5,e-.4,-.75*w,roof,round((e-a)/.42),r)
    if 'chairs' in things:
        deck_chair(q,a+.62,-.2*w,roof,.5,'c4543c',r,True)
        deck_chair(q,a+.92,.25*w,roof,-.4+pi,'e9b32a',r,True)
    if 'tea' in things:
        x=-.38*L
        q.vertical(x,0,deck(x),deck(x)+.1,.012,'timber',n=4)
        q.vertical(x,0,deck(x)+.1,deck(x)+.112,.1,'River white',n=8)
        for t in (.4,2.4,4.3):
            guest(q,x+.19*cos(t),.17*sin(t),deck(x)+.05,t+pi,.27,r)
    if 'bike' in things:
        stand_in(q,e-.42,.1,roof,.2)
    return roof


def stand_in(q,x,y,z,turn):
    """A bicycle that leans on a rail."""
    f=Berth(q,x,y,z,turn)
    for u in (-.085,.085):
        for i in range(8):
            a,c=i*pi/4,(i+1)*pi/4
            p=[(u+k*cos(t),0,.058+k*sin(t)) for k,t in ((.044,a),(.057,a),(.057,c),(.044,c))]
            f.face(p,'22242a')
            f.face([(x,.004,z) for x,_,z in p[::-1]],'22242a')
    for a,c in (((-.085,.056),(-.01,.05)),((-.01,.05),(-.035,.135)),((-.01,.05),(.055,.13)),((-.035,.13),(.055,.13)),((.085,.056),(.05,.165))):
        f.tube((a[0],0,a[1]),(c[0],0,c[1]),.0055,'8f2f2a',n=3)
    f.block(-.037,0,.145,.045,.026,.012,'22242a')


def garden_barge(q,r,L=4.5,B=1.14):
    """A lighter filled with earth: lawn, box, flowers and small trees that turn with the tide."""
    top=.33
    swim_barge(q,L,B,'Barge black',top)
    q.block(0,0,top-.05,L-.42,.9*B,.03,'5a4636')
    q.block(0,0,top-.028,L-.5,.84*B,.03,'7c9150')
    # A path of boards, box along the edge and beds inside it.
    q.block(0,0,top-.008,L-.56,.2,.02,'Deck boards')
    n=round((L-.7)/.27)
    for s in (-1,1):
        for i in range(n):
            x=-L/2+.45+(L-.9)*(i+.5)/n
            if r.random()<.9:
                q.block(x,s*.4*B,top+.05,(L-.9)/n*.92,.07,.12+r.uniform(-.01,.02),('4f7029','55703f','5f7f31')[i%3])
            for k in range(2):
                if r.random()<.66:
                    tuft(q,x+r.uniform(-.09,.09),s*(.26+r.uniform(-.05,.06))*B,top+.03+r.uniform(0,.05),r.uniform(.035,.055),r.choice(blooms))
    for x,y,h,w in ((-.36*L,.2*B,1.05,.72),(-.02*L,-.22*B,.82,.6),(.3*L,.2*B,1.2,.78)):
        sapling(q,x,y,top,h,w,r)
    for x,y,w,h in ((-.2*L,.24*B,.3,.26),(.14*L,.24*B,.34,.3),(-.42*L,-.2*B,.3,.34),(.4*L,-.2*B,.3,.28)):
        shrub(q,x,y,top-.02,w,h,40,r)
    # Bench and table, a glass house at one end.
    q.block(.15*L,-.2*B,top+.09,.4,.1,.015,'timber')
    q.block(.15*L,-.2*B-.05,top+.15,.4,.014,.08,'timber')
    for s in (-1,1):
        q.block(.15*L+s*.15,-.2*B,top+.04,.02,.09,.09,'timber')
        person(q,.15*L+.1*s,-.2*B,top+.1,pi/2+.3*s,'sit',r=r)
    x=-.2*L
    q.block(x,-.21*B,top+.14,.5,.34,.28,'Cabin glass')
    for u in (-.25,-.083,.083,.25):
        for v in (-.17,.17):
            q.block(x+u,-.21*B+v,top+.145,.02,.02,.294,'River white')
    rings(q,[[(x+u*.27,-.21*B+v*.19,top+.285) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[(x+u*.26,-.21*B+v*.012,top+.41) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],'cfe0df')


def ark(q,r,skin='8fa8a0',roof='74834f'):
    """A floating house: boarded walls on a black pontoon, a roof of stonecrop and a terrace in front."""
    L,B=3.5,1.12
    q.block(0,0,.04,L,B,.32,'Barge black')
    q.block(0,0,.205,L+.04,B+.04,.03,'Deck boards')
    z=.22
    q.block(-.35,0,z+.24,2.5,.94,.48,skin)
    panes(q,-1.5,.8,.475,z+.14,z+.36,6,gap=.2)
    lights(q,.905,.8,z+.05,z+.38,2)
    q.block(-.35,0,z+.495,2.62,1.06,.03,'River white')
    q.block(-.35,0,z+.515,2.52,.96,.02,roof)
    q.block(-.9,0,z+.72,1.2,.72,.4,'efe0bd' if skin!='efe0bd' else '8fa8a0')
    panes(q,-1.44,-.36,.365,z+.62,z+.82,3,gap=.2)
    lights(q,-.295,.6,z+.58,z+.84,2)
    q.block(-.9,0,z+.935,1.32,.84,.03,'River white')
    q.block(-.9,0,z+.955,1.22,.74,.02,roof)
    q.vertical(-1.2,.15,z+.96,z+1.2,.026,'Deck grey',n=6)
    rail(q,[(-.24,-.46,z+.525),(.84,-.46,z+.525),(.84,.46,z+.525),(-.24,.46,z+.525)],.15)
    pots(q,0,.75,.38,z+.525,5,r)
    deck_chair(q,.2,-.1,z+.525,.3,'2f5d86',r,True)
    deck_chair(q,.5,-.2,z+.525,2.6,'f4efe4',r)
    rail(q,[(.95,-.52,z),(1.7,-.52,z),(1.7,.52,z),(.95,.52,z)],.16)
    q.vertical(1.32,.12,z,z+.1,.012,'timber',n=4)
    q.vertical(1.32,.12,z+.1,z+.112,.11,'River white',n=8)
    for t in (.3,2.2,4.1):
        guest(q,1.32+.2*cos(t),.12+.19*sin(t),z+.05,t+pi,.27,r)
    pots(q,-1.55,.7,-.51,z,8,r)


def narrowboat(q,r,sides_='8a2c26',panel='2f5a4c'):
    """A canal boat with painted panels, strayed down from Limehouse."""
    L,B=2.9,.36
    sheer=lambda x: .15+.06*abs(2*x/L)**3
    half=lambda t: B/2*max(.1,1-abs(2*t)**7)**.6
    shell(q,[(t*L,half(t)) for t in (-.5,-.48,-.43,-.3,0.,.3,.4,.46,.5)],
          [(.95,-.09,'Barge black'),(1.,.05,'Barge black'),(1.01,lambda x: sheer(x)-.02,'c2402c'),(1.,sheer,'Barge black'),(.9,sheer,'Barge black'),(.88,.1,'')],.1,'Deck boards')
    a,e,w=-1.02,.98,.142
    q.block((a+e)/2,0,.2,e-a,2*w,.2,sides_)
    for s in (-1,1):
        for u,v in ((-.62,.5),(.0,.5),(.6,.5)):
            p=[(u-v/2,s*(w+.004),.135),(u+v/2,s*(w+.004),.135),(u+v/2,s*(w+.004),.275),(u-v/2,s*(w+.004),.275)]
            q.face(p if s<0 else p[::-1],panel)
        for u in (-.78,-.46,-.16,.16,.44,.76):
            q.tube((u,s*(w+.004),.21),(u,s*(w+.013),.21),.034,'Porthole',n=8)
    q.block((a+e)/2,0,.308,e-a+.03,2*w+.03,.018,'c2402c')
    pots(q,-.3,.8,0,.317,6,r)
    q.tube((-.9,.06,.335),(-.35,.06,.335),.012,'e9b32a',n=4)
    q.vertical(-.72,0,.317,.43,.018,'Barge black',n=6)
    person(q,-1.2,0,.1,0.,h=.25,r=r)


def moorings():
    """The houseboats of the lower Pool, in tiers on both sides of a floating jetty."""
    r=Random(1970)
    jetty=6.2
    b=city_parts()
    for i in range(13):
        s=59.4+2.42*i
        q=wharf_frame(b,s+1.2,jetty)
        q.block(0,0,.06,2.36,.44,.16,'Deck grey')
        q.block(0,0,.15+.005*(i%2),2.4,.48,.03,'Deck boards')
        if i%2==0:
            for v in (-.3,.3):
                q.vertical(-1.15,v,-.4,1.15+.1*(i%4),.055,'5a4636',n=7)
                q.vertical(-1.15,v,-.4,.12,.059,'Foreshore mud',n=7)
        if i%2:
            q.vertical(.4,.17,.165,.98,.012,'Barge black',.009,5)
            q.vertical(.4,.17,.94,1.03,.034,bulb,.045,6)
            q.vertical(.4,.17,1.03,1.05,.056,'Barge black',.02,6)
        if i%3==1:
            pots(q,-.8,-.1,-.17,.165,4,r)
        if i%3==2:
            stand_in(q,.1,-.12,.165,0.)
    # The way down from the walk.
    g=wharf_frame(b,moorings_gate)
    a,e=g.where(0,-.34,ground+.05),g.where(0,jetty-.3,.19)
    gangway(b,a,e,.34)
    for s in (-1,1):
        g.vertical(s*.23,-.42,ground,ground+.6,.02,'Barge green',n=5)
    g.block(0,-.42,ground+.6,.56,.05,.05,'Barge green')
    for t,k in ((.22,pi/2),(.6,-pi/2)):
        p=Vector(a).lerp(Vector(e),t)
        person(b,p.x,p.y,p.z+.004,atan2(g.s,g.c)+k,r=r)
    for s,a in ((60.6,.1),(68.4,pi),(68.7,pi),(74.2,0),(79.3,pi)):
        q=wharf_frame(b,s,jetty,.165)
        person(q,0,r.uniform(-.1,.1),0,a,r=r)
    b.draw('Lower Pool • floating jetty',0,0,0)
    fleet=(('dutch',60.4,5.42,0,dict(L=3.9,paint=0,things='mast pots tea')),('garden',61.9,7.02,pi,{}),
           ('dutch',61.4,8.22,0,dict(L=4.1,paint=4,house='Mahogany',things='boom wash chairs',boards=True)),
           ('ark',65.3,5.32,0,{}),('dutch',65.5,4.12,pi,dict(L=3.8,paint=2,top='7d8489',things='boom sun pots')),
           ('dutch',66.7,6.92,pi,dict(L=4.3,paint=3,things='mast chairs bike',boards=True)),('garden',66.6,8.1,0,{}),('barge',66.9,9.4,pi,{}),
           ('narrow',71.6,5.72,0,{}),('narrow',72.0,5.28,pi,dict(sides_='2f5a4c',panel='c2402c')),('garden',71.9,4.42,0,{}),
           ('dutch',71.8,6.95,0,dict(L=4.,paint=1,house='efe0bd',things='boom wash pots tea')),('ark',71.7,8.12,pi,dict(skin='b8674a')),
           ('dutch',76.6,5.45,pi,dict(L=4.2,paint=5,things='mast sun pots')),('dutch',76.4,4.35,0,dict(L=3.9,paint=6,things='boom chairs bike',boards=True)),
           ('garden',76.5,7.02,pi,{}),('dutch',76.7,8.2,pi,dict(L=4.,paint=0,things='boom wash sun')),('tug',71.2,9.3,0,{}),
           ('ark',81.2,5.32,0,dict(skin='efe0bd')),('dutch',81.4,6.95,0,dict(L=4.2,paint=2,things='boom pots')),('garden',81.3,8.1,0,{}))
    for i,(kind,s,out,turn,more) in enumerate(fleet):
        b=city_parts()
        q=wharf_frame(b,s,out,0,turn+r.uniform(-.02,.02))
        if kind=='dutch':
            dutch_barge(q,r,**more)
        elif kind=='garden':
            garden_barge(q,r,**more)
        elif kind=='ark':
            ark(q,r,**more)
        elif kind=='narrow':
            narrowboat(q,r,**more)
        elif kind=='barge':
            sailing_barge(q,r,False,'23344f')
        else:
            tug(q,r,'23344f','efe0bd','2f5a4c',False)
        b.draw('Lower Pool • '+dict(dutch='Dutch barge',garden='garden barge',ark='floating house',narrow='narrow boat',barge='barge at her moorings',tug='old tug')[kind],0,0,0)
    # Dinghies at the sterns, planks from deck to deck, lines to the piles.
    b=city_parts()
    for s,out,a,m in ((58.9,5.5,.5,'c2402c'),(59.0,6.95,2.2,'River white'),(64.3,9.4,.8,'2f5d86'),(69.3,4.2,.3,'e9b32a'),(74.2,9.2,1.2,'River white'),(74.3,4.4,2.6,'Barge green')):
        dinghy(wharf_frame(b,s,out,0,a),m)
    for s,out,wide in ((62.6,7.62,.5),(66.2,7.5,.5),(66.0,4.72,.5),(72.4,7.53,.5),(71.3,4.9,.42),(77.2,7.6,.5),(76.,4.9,.42),(67.3,8.74,.5)):
        q=wharf_frame(b,s,out,.4)
        q.block(0,0,0,.2,wide,.022,'Deck boards')
    for s,out,x in ((59.4,5.9,1.),(64.2,6.5,-1.),(64.3,5.9,1.),(69.1,6.5,-1.),(69.1,5.9,1.),(73.9,6.5,-1.)):
        q=wharf_frame(b,s,out)
        rope(q,slack((0,0,.55),(x*.7,.25 if out>jetty else -.25,.36),.03),.006)
    b.draw('Lower Pool • planks and dinghies',0,0,0)
    for s,out,power in ((62.4,6.2,5.),(69.2,6.2,5.),(76.,6.2,5.)):
        x,d,_=quay(s,-out)
        lamp('Moorings',xyz(x,d,river+1.1),power,.3,'ffbe78')


moorings()


def stall(q,r,cloth,goods):
    """A market stall: a striped awning over a counter with crates."""
    q.block(0,0,.1,.92,.3,.2,'timber')
    q.block(0,0,.21,.98,.36,.022,'Deck boards')
    for i in range(6):
        m=r.choice(goods)
        x=-.4+.16*i
        q.block(x,-.03,.24,.14,.24,.045,'c99a62')
        for k in (-.055,.055):
            tuft(q,x,k-.03,.272,.05,m)
    for u in (-.5,.5):
        for v,h in ((-.26,.5),(.24,.6)):
            q.vertical(u,v,0,h,.012,'Deck grey',n=4)
    n=8
    for i in range(n):
        a,c=-.56+1.12*i/n,-.56+1.12*(i+1)/n
        m=cloth if i%2 else 'f4efe4'
        q.face([(a,-.36,.49),(c,-.36,.49),(c,.3,.62),(a,.3,.62)],m)
        q.face([(a,-.36,.43),(c,-.36,.43),(c,-.36,.49),(a,-.36,.49)],m)
        q.face([(a,.3,.615),(c,.3,.615),(c,-.36,.485),(a,-.36,.485)],'d9ccb0')
    q.block(0,-.05,.5,.05,.05,.04,bulb)
    person(q,r.uniform(-.2,.2),.27,0,-pi/2,coat=r.choice(coats),r=r)


def ice_cream_van(q):
    """An old ice cream van, cream above and pink below, with its hatch open."""
    q.block(.06,0,.17,.78,.34,.2,'e79aa6')
    q.block(-.05,0,.34,.62,.33,.2,'f4efe4')
    q.block(.33,0,.31,.16,.3,.1,'33505f')
    q.block(-.05,0,.455,.66,.35,.025,'e79aa6')
    for u in (-.2,.32):
        for s in (-1,1):
            q.tube((u,s*.13,.07),(u,s*.178,.07),.07,'Tyre',n=9)
    for s in (-1,1):
        p=[(-.27,s*.17,.29),(.13,s*.17,.29),(.13,s*.17,.42),(-.27,s*.17,.42)]
        q.face(p if s<0 else p[::-1],'Porthole')
    q.face([(-.3,-.17,.43),(-.3,-.33,.49),(.16,-.33,.49),(.16,-.17,.43)][::-1],'f4efe4')
    q.face([(-.3,-.17,.426),(-.3,-.33,.486),(.16,-.33,.486),(.16,-.17,.426)],'e79aa6')
    q.block(-.07,-.195,.285,.44,.05,.014,'f4efe4')
    turned(q,-.2,.06,[(.46,.015),(.6,.05)],'d8a05a',7)
    turned(q,-.2,.06,[(.6,.058),(.66,.05),(.71,.015)],'f4efe4',7)


def quayside():
    """People along the river wall and a Saturday market where the setts were bare."""
    r=Random(1756)
    b=city_parts()
    at=lambda s,t,turn=0.: wharf_frame(b,s,-t,ground,turn)
    # Leaning on the railing, looking out.
    for s,n in ((3.6,2),(17.7,2),(24.2,1),(40.9,2),(45.3,2),(52.6,2),(57.5,3),(59.9,1),(65.7,2),(71.4,2),(74.9,3),(78.2,1)):
        for i in range(n):
            person(at(s+.17*i,.27),0,0,0,pi/2+r.uniform(-.35,.35),hands=((.17,-.1,.68),(.17,.1,.68)),h=.2 if i==2 else .27,r=r)
    for s,t,a,n in ((60.6,1.5,0,2),(63.9,1.3,pi,2),(67.,1.9,0,3),(72.3,1.8,0,2),(73.6,2.3,pi,1),(76.2,1.4,0,3),(79.6,1.6,pi,2)):
        q=at(s,t,a)
        for i in range(n):
            person(q,r.uniform(-.05,.05),.13*(i-(n-1)/2),0,r.uniform(-.2,.2),h=.19 if i==2 else .27,r=r)
    dog(at(67.5,2.2,.2),'3a2a22')
    dog(at(79.2,1.9,pi),'d9c49b')
    for s,t,a,coat,frame in ((58.7,2.3,0,'e9b32a','2f5d86'),(75.2,2.45,pi,'b8402f','3d3f45')):
        x,d,c=quay(s,t)
        stand(b,cyclist(coat,frame),x,d,quay_z+.02,c+a,1.06)
    # Someone paints the bridge.
    q=at(56.4,1.25,pi*.8)
    for u,v in ((.12,-.07),(.12,.07),(.24,0)):
        q.tube((u,v,0),(.16,0,.3),.006,'timber',n=3)
    q.block(.135,0,.2,.012,.2,.15,'f4efe4')
    q.block(.127,.01,.2,.004,.15,.09,'5f93b8')
    person(q,-.1,0,0,0,coat='8fb3c4',hat='e2c690',hands=((.26,-.1,.72),(.05,.15,.55)),r=r)
    # Bicycles of the houseboat people at their gate, and their letter boxes.
    for i in range(5):
        stand_in(at(61.2+.16*i,.42,pi/2+.15),0,0,0,0)
    q=at(64.05,.45)
    q.block(0,0,.2,.34,.08,.2,'Barge green')
    for i in range(3):
        q.block(-.1+.1*i,-.043,.23,.07,.006,.05,'e9b32a')
    ice_cream_van(at(71.9,3.5,pi+.12))
    for i,(u,v,a) in enumerate(((-.1,-.5,pi/2),(.06,-.68,pi/2+.2),(-.05,-.88,pi/2-.2),(.2,-.9,2.4),(.02,-1.08,pi/2))):
        person(at(71.9,3.5,0),u,-v*1.,0,-a,h=(.27,.19,.27,.18,.27)[i],r=r)
    fruit,bread,flowers_=('c8281f','e9b32a','7d9a3c','e0792c'),('c98a45','b8763a','e2c690'),('d8402f','f0a4a8','f4efe4','b05a9a','e9b32a')
    for i,(s,t,cloth,goods) in enumerate(((74.6,3.35,'b8402f',fruit),(76.,3.3,'2f5d86',bread),(77.4,3.35,'4d6b52',flowers_),(78.8,3.3,'d9a441',fruit),(80.2,3.35,'b8402f',bread),
                                          (75.3,5.,'4d6b52',flowers_),(76.7,5.05,'d9a441',fruit),(78.1,5.,'2f5d86',bread),(79.5,5.05,'b8402f',flowers_))):
        q=at(s,t,0 if i<5 else pi)
        q=Berth(q,0,0,0,pi)
        stall(q,r,cloth,goods)
        for k in range(r.choice((1,1,2,2))):
            person(q,-.35+.26*k+r.uniform(-.05,.05),-.5+r.uniform(-.06,.04),0,pi/2+r.uniform(-.4,.4),r=r)
    # Bulbs from pole to pole above it.
    poles=[at(s,t).where(0,0,.95) for s,t in ((73.4,2.98),(73.7,5.5),(77.4,2.98),(77.6,5.5),(81.2,2.98),(81.3,5.5))]
    for p in poles:
        b.vertical(p[0],p[1],quay_z+.02,p[2]+.02,.014,'timber',.01,5)
    for i,k in ((0,2),(2,4),(0,3),(3,4),(3,5)):
        festoon(b,poles[i],poles[k],.08,10)
    b.draw('Butler’s Wharf • market and quayside',0,0,0)
    lamp('Market',xyz(*quay(77.4,4.2)[:2],quay_z+.95),9.,.3,'ffb868')


quayside()

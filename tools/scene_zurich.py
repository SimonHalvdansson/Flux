"""Zürich. West light on the Grossmünster, the blue lake and the Limmat.

The two riverbanks, bridges and lake are modelled in metres from the waterline.
The surrounding hills are positioned by elevation in the orthographic view.
"""
from math import asin, atan2, cos, hypot, pi, sin, sqrt
from random import Random
from mathutils.noise import noise
from hillside import color, foliage, key, moments, pitch

P,Q=cos(pitch),sin(pitch)
waterline=0
surface('Molasse','e8cfad',.72,texture=('bea382',(3.7,3.7,5),.012))
surface('Fine ashlar','ebd5b4',.68,texture=('c5ac8d',(2.3,2.3,5),.009))
surface('Drip stone','bca07f',.7,texture=('876c55',(4.7,5,2),.014))
surface('Deep reveal','5e4638',.64)
surface('Bell room','201d25',.6)
surface('Vault glass','734228',.3,.43,('271f1e',(2,2,3),.005),.38)
surface('Glazed slate','405879',.37,.31,('1e304f',(4.2,4,2.1),.004))
surface('Slate seam','657584',.36,.52)
surface('Copper roof','42887a',.41,.41,('22685d',(6.4,6.4,.75),.006))
surface('Folded copper','83b7a0',.39,.57)
surface('Dial','182837',.34,.32)
surface('Gilt','f9bd4f',.27,.6,glow=.31)
surface('Old silver','8c918c',.31,.74)
surface('Clock lamp','ffbb61',.35,.24,glow=3.2)
surface('River wall','c0aa93',.73,texture=('8b8076',(3,4,5),.019))
city_bond(material('Molasse'),True)
city_bond(material('River wall'),True)


def local(x,d,z,rot,u,v,dz=0):
    return x+u*cos(rot)-v*sin(rot),d+u*sin(rot)+v*cos(rot),z+dz


def ashlar(x,d,z,w,l,h,rot,mat='Molasse',r=.014):
    return box(xyz(x,d,z),(w,l,h),city_material(mat),r,rot-yaw)


def needle(b,z0,z1,r,m,tip=None,n=12):
    b.vertical(0,0,z0,z1,r,m,tip,n)


class Elevation:
    """Local drawing plane, with depth from the face of the stone outwards."""
    def __init__(self,parts,angle,offset,u=0,v=0):
        self.b=parts
        self.along=Vector((cos(angle),sin(angle),0))
        self.out=Vector((sin(angle),-cos(angle),0))
        self.o=self.out*offset+Vector((u,v,0))

    def at(self,x,z,relief):
        return self.o+self.along*x+up*z+self.out*relief

    def line(self,x,z,X,Z,y,r,m,n=6):
        self.b.tube(self.at(x,z,y),self.at(X,Z,y),r,m,n=n)

    def panel(self,profile,base,outer,m):
        n=len(profile)
        vs=[self.at(x,z,t) for t in (outer,base) for x,z in profile]
        fs=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
        fs.extend((i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n))
        self.b.add(vs,fs,m)

    def box(self,x,z,w,h,base,outer,m):
        a,c=w/2,h/2
        self.panel([(x-a,z-c),(x+a,z-c),(x+a,z+c),(x-a,z+c)],base,outer,m)

    def strip(self,outer,inner,base,top,m):
        n=len(outer)
        vs=[self.at(x,z,d) for d in (top,base) for path in (outer,inner) for x,z in path]
        fs=[]
        for i in range(n-1):
            a,b,c,d=i,n+i,2*n+i,3*n+i
            fs.extend([(a,a+1,b+1,b),(a,c,c+1,a+1),(b,b+1,d+1,d),(c,d,d+1,c+1)])
        self.b.add(vs,fs,m)

    def roundel(self,x,z,r,y,t,m,n=24):
        self.b.tube(self.at(x,z,y),self.at(x,z,y+t),r,m,n=n)


def arch(x,z,w,h,point=.708,n=8):
    """Pair of circular arcs struck from the springing line."""
    r=w*.5
    rise=min(w*point,h*.825)
    radius=(r*r+rise*rise)/(2*r)
    angle=asin(min(1,rise/radius))
    right=[(x+r,z)]
    for i in range(n+1):
        t=angle*i/n
        right.append((x+r-radius*(1-cos(t)),z+h-rise+radius*sin(t)))
    return right+[(2*x-a,b) for a,b in reversed(right[:-1])]


def lancet(f,x,z,w,h,base=.002,glass='Bell room',pair=False):
    y=base
    f.panel(arch(x,z,w,h),y-.006,y+.019*w,'Deep reveal')
    f.strip(arch(x,z,1.164*w,h+.095*w),arch(x,z,.996*w,h),y-.008,y+.099*w,'Fine ashlar')
    f.strip(arch(x,z,.986*w,h-.012*w),arch(x,z,.851*w,h-.122*w),
            y+.008*w,y+.059*w,'Drip stone')
    f.panel(arch(x,z,.838*w,h-.132*w),y+.014*w,y+.039*w,glass)
    f.box(x,z-.02*w,1.246*w,.098*w,y-.003,y+.135*w,'Fine ashlar')
    if pair:
        for sign in (-1,1):
            a=x+.193*w*sign
            f.strip(arch(a,z,.385*w,h-.415*w),arch(a,z,.314*w,h-.463*w),
                    y+.027*w,y+.078*w,'Fine ashlar')
            f.box(a,z+(h-.612*w)*.5,.026*w,h-.612*w,y+.043*w,y+.068*w,'Old silver')
        f.roundel(x,z+h-.319*w,w*.109,y+.039*w,.041*w,'Fine ashlar',14)
        f.roundel(x,z+h-.319*w,w*.073,y+.074*w,.016*w,'Vault glass',14)
    else:
        f.box(x,z+h*.374,.046*w,.763*h,y+.024*w,y+.056*w,'Deep reveal')
    for side in (-1,1):
        f.box(x+side*w*.531,z+h-w*.692,.143*w,.072*w,
              y+.043*w,y+.146*w,'Fine ashlar')


def cap(b,rings,sides,material):
    vs=[(r*cos((i+.5)*2*pi/sides),r*sin((i+.5)*2*pi/sides),z)
        for z,r in rings for i in range(sides)]
    fs=[]
    for j in range(len(rings)-1):
        for i in range(sides):
            a=j*sides+i
            c=j*sides+(i+1)%sides
            fs.append((a,c,c+sides,a+sides))
    fs.extend((tuple(reversed(range(sides))),tuple(range(len(vs)-sides,len(vs)))))
    b.add(vs,fs,material)


def gross_tower(x,d,z,rot):
    w=1.708
    group('09  •  Grossmünster')
    ashlar(x,d,z+4.031,w,w,8.062,rot,'Molasse',.021)
    rod(xyz(x,d,z+8.058),xyz(x,d,z+10.42),.831,'Molasse',.80,8)
    group('10  •  Twin belfries')
    b=city_parts()
    for height,width,thick,m in [(.126,1.86,.249,'Drip stone'),(1.87,1.76,.072,'Fine ashlar'),
        (4.066,1.816,.127,'Drip stone'),(4.149,1.852,.061,'Fine ashlar'),
        (5.975,1.827,.118,'Drip stone'),(6.05,1.877,.047,'Fine ashlar'),
        (7.865,1.848,.105,'Drip stone'),(7.973,1.979,.104,'Fine ashlar'),
        (8.056,1.941,.062,'Drip stone'),(8.466,1.968,.066,'Fine ashlar')]:
        b.block(0,0,height,width,width,thick,m)
    for j in range(4):
        f=Elevation(b,j*pi/2,w*.5)
        for side in (-1,1):
            for low,high in [(.22,4.01),(4.18,5.926),(6.063,7.825)]:
                f.box(side*.777,(low+high)/2,.149,high-low,-.018,.041,'Fine ashlar')
        f.box(0,3.47,.101,.424,.001,.012,'Deep reveal')
        f.box(0,1.14,.113,.37,.001,.012,'Deep reveal')
        for level in (4.38,6.254):
            lancet(f,0,level,.826,1.388,glass='Bell room' if level>5 else 'Vault glass',pair=True)
        for k in range(12):
            f.box((k-5.5)*.142,3.986,.082,.084,.009,.058,'Fine ashlar')
        for k in range(10):
            f.box((k-4.5)*.204,8.263,.074 if 0<k<9 else .119,.421,-.008,.1,'Molasse')
            f.box((k-4.5)*.204,8.395,.111,.084,-.013,.113,'Fine ashlar')
    # An octagonal lantern set back from the openwork parapet.
    cap(b,[(8.05,.871),(8.54,.808),(10.298,.828),(10.359,.862)],8,'Molasse')
    needle(b,10.34,10.398,.92,'Drip stone',.923,16)
    for i in range(8):
        f=Elevation(b,i*pi/4,.764)
        f.box(0,9.096,.095,.318,.002,.027,'Drip stone')
        f.box(0,9.096,.045,.25,.027,.041,'Deep reveal')
        f.panel([(-.324,9.606),(.324,9.606),(0,10.249)],0,.143,'Fine ashlar')
        for side in (-1,1):
            f.line(side*.296,9.636,0,10.245,.151,.038,'Drip stone')
        f.box(0,9.598,.63,.058,.058,.17,'Drip stone')
        f.roundel(0,9.837,.069,.138,.016,'Drip stone',10)
        a=(i+.5)*pi/4
        u,v=cos(a),sin(a)
        b.vertical(.842*u,.842*v,8.404,9.663,.059,'Fine ashlar',.041,8)
        b.vertical(.888*u,.888*v,9.578,9.749,.081,'Fine ashlar',.057,6)
        b.vertical(.888*u,.888*v,9.749,10.006,.057,'Drip stone',.007,6)
    rings=[(10.38+.949*sin(i*pi/16),max(.047,.874*cos(i*pi/16))) for i in range(9)]
    cap(b,rings,16,'Glazed slate')
    for i in range(8):
        a=(i+.5)*pi/4
        def point(ring):
            h,r=ring
            return cos(a)*r,sin(a)*r,h
        for c,e in zip(rings,rings[1:]):
            b.tube(point(c),point(e),.016,'Slate seam',.013,5)
    needle(b,11.293,11.874,.035,'Gilt',.014)
    needle(b,11.383,11.496,.063,'Gilt',.126)
    needle(b,11.496,11.59,.126,'Gilt',.043)
    needle(b,11.742,11.83,.038,'Gilt',.043)
    b.draw('Romanesque tower',x,d,z,rot)
    for side in (-1,1):
        p=xyz(*local(x,d,z,rot,side*.644,-1.782,4.126))
        lamp('Belfry uplight',p,9.3,1.138,'ffbd7d',xyz(x,d,z+7.213))
    lamp('Lantern wash',xyz(*local(x,d,z,rot,-1.91,-3.087,8.241)),48.7,2.112,
         'ffbf82',xyz(x,d,z+9.73))
    lamp('Dome wash',xyz(x-1.291,d-1.771,z+12.027),8.83,2.664,'a8ccff',xyz(x,d,z+10.8))


def nave(x,d,z,w,l,h,rise,bays,rot,turret=False):
    # Broad pitched nave with a polygonal apse at the left end.
    a,c=w*.5,l*.5
    cut=.602*c
    plan=[(-a+cut,-c),(a,-c),(a,c),(-a+cut,c),(-a,c-cut),(-a,-c+cut)]
    mass=city_parts()
    vs=[(u,v,t) for t in (0,h) for u,v in plan]
    fs=[tuple(reversed(range(6))),tuple(range(6,12))]
    fs.extend((i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6))
    wall='Molasse' if turret else 'Fine ashlar'
    mass.add(vs,fs,wall)
    top=h+rise
    eaves=[(u*(1+.08/a),v*(1+.097/c),h-.054) for u,v in plan]
    ridge=[(-a+c,0,top),(a+.08,0,top)]
    mass.add(eaves+ridge,[(0,1,7,6),(2,3,6,7),(3,4,6),(4,5,6),(5,0,6)],'slate')
    mass.add([eaves[1],eaves[2],ridge[1]],[(0,1,2)],wall)
    mass.draw('Church and apse',x,d,z,rot)
    group('10  •  Church masonry')
    b=city_parts()
    for j,((u,v),(U,V)) in enumerate(zip(plan,plan[1:]+plan[:1])):
        width=hypot(U-u,V-v)
        n=bays if j in (0,2) else 2 if j==1 else 1
        f=Elevation(b,atan2(V-v,U-u),0,(u+U)/2,(v+V)/2)
        for t,height,relief,m in [(.117,.231,.096,'Drip stone'),(.279,.063,.107,wall),
                (.369*h,.056,.04,'Drip stone'),(.382*h,.051,.055,'Fine ashlar'),
                (h-.196,.164,.044,'Drip stone'),(h-.109,.085,.072,'Fine ashlar')]:
            f.box(0,t,width+.023,height,-.009,relief,m)
        pitch=width/n
        for i in range(n):
            u=(i+.5-.5*n)*pitch
            span=min(.747,.563*pitch)
            lancet(f,u,.404*h,span,.47*h,glass='Vault glass',pair=span>.69)
            for k in range(6):
                f.box(u+pitch*(k-2.5)/6,h-.231,.059,.112,.001,.043,'Fine ashlar')
            if i:
                f.box(u-pitch*.5,h*.47,.123,.94*h,-.023,.095,'Molasse')
                f.box(u-pitch*.5,h*.285,.162,.52*h,-.023,.167,'Molasse')
                f.box(u-pitch*.5,h*.542,.201,.062,-.013,.182,'Fine ashlar')
        if j!=1:
            b.tube(eaves[j],eaves[(j+1)%6],.043,'Slate seam')
    for i,p in enumerate(eaves):
        b.tube(p,ridge[int(i in (1,2))],.033,'Slate seam',n=7)
    b.tube(*ridge,.04,'Slate seam',n=8)
    for j in (-1,1):
        for i in range(1,round(w/.419)):
            u=-a+c+(w-c)*i/round(w/.419)
            b.tube((u,0,top),(u,j*(c+.097),h-.054),.009,'Slate seam',n=5)
    if turret:
        u=.412
        b.vertical(u,0,top-.263,top+.533,.166,'Guild red',.143,8)
        b.vertical(u,0,top+.517,top+.603,.194,'Drip stone',.196,8)
        b.vertical(u,0,top+.593,top+.731,.211,'Glazed slate',.11,8)
        b.vertical(u,0,top+.723,top+1.18,.124,'Glazed slate',.02,8)
        b.vertical(u,0,top+1.17,top+1.42,.017,'Gilt',n=8)
        b.tube((u-.068,0,top+1.34),(u+.068,0,top+1.34),.011,'Gilt')
        b.vertical(u,0,top+1.169,top+1.252,.053,'Gilt',.041,8)
    b.draw('Nave clerestory',x,d,z,rot)


def grossmunster():
    x,d,z,rot=-4.093,-1.89,.996,-.462
    for i in [-1,1]:
        gross_tower(*local(x,d,z,rot,i*1.77,0),rot)
    group('09  •  Cathedral nave')
    ashlar(x,d,z+1.77,2.071,1.43,3.54,rot)
    group('10  •  West portal')
    b=city_parts()
    f=Elevation(b,0,.724)
    f.panel([(-.981,3.5),(.981,3.5),(0,4.266)],-.204,.014,'Molasse')
    lancet(f,0,1.577,.993,1.697,glass='Vault glass',pair=True)
    for sign in (-1,1):
        f.line(0,4.271,.985*sign,3.517,.041,.07,'Glazed slate')
    b.draw('Choir',x,d,z,rot)
    group('09  •  Nave')
    nave(-9.653,.167,.987,8.757,3.282,4.107,1.291,6,-.086,True)


def dial(f,z):
    f.roundel(0,z,.508,.161,.041,'Gilt',48)
    f.roundel(0,z,.482,.195,.021,'Dial',48)
    for k in range(12):
        angle=k*pi/6
        a,c=sin(angle),cos(angle)
        f.line(a*.339,z+c*.339,a*.442,z+c*.442,.229,.023,'Gilt')
        for i in (-1,1):
            f.line(a*.384,z+c*.384,a*.423+i*c*.041,z+c*.423-i*a*.041,.228,.011,'Gilt')
    for a,r in [(-1.08,.277),(.894,.368)]:
        f.line(-.078*sin(a),z-.078*cos(a),r*sin(a),z+r*cos(a),.24,.019,'Gilt')
    f.roundel(0,z,.054,.234,.038,'Gilt',16)


def fraumunster():
    x,d,z,rot=6.297,.94,1.21,.254
    w=1.534
    group('09  •  Fraumünster')
    ashlar(x,d,z+2.069,w,w,5.838,rot,'Fine ashlar',.019)
    group('10  •  Clock face and verdigris')
    b=city_parts()
    for height,thick in [(1.336,.073),(3.476,.088),(5.221,.102)]:
        b.block(0,0,height,w+.119,w+.119,thick,'Drip stone')
        b.block(0,0,height+.055,w+.148,w+.148,.046,'Fine ashlar')
    for j in range(4):
        f=Elevation(b,j*pi/2,w/2)
        f.panel([(-w*.5,5.21),(w*.5,5.21),(0,6.558)],-.069,.087,'Fine ashlar')
        for side in [-1,1]:
            f.box(side*.697,2.821,.149,4.836,.003,.063,'Molasse')
            f.line(side*.841,5.123,0,6.604,.102,.054,'Copper roof')
        lancet(f,0,3.646,.628,.957,glass='Vault glass',pair=True)
        f.box(0,2.718,.117,.528,.009,.023,'Deep reveal')
        dial(f,5.27)
    # The long, slim patinated spire springs from four steep clock gables.
    rings=[(5.118,1.146),(5.694,.904),(6.51,.695),(7.56,.492),(9.31,.238),(10.72,.025)]
    for i in range(4):
        a=(i+.5)*pi/2
        def point(pair):
            t,r=pair
            return r*cos(a),r*sin(a),t
        for c,e in zip(rings,rings[1:]):
            b.tube(point(c),point(e),.022,'Folded copper',.017,5)
        u,v=cos(a)*1.097,sin(a)*1.097
        b.vertical(u,v,5.12,5.812,.037,'Gilt',.014,8)
    cap(b,rings,4,'Copper roof')
    needle(b,10.51,11.456,.033,'Gilt',.021)
    needle(b,10.673,10.76,.061,'Gilt',.089)
    needle(b,10.76,10.817,.089,'Gilt',.033)
    b.tube((-.172,0,11.269),(.172,0,11.269),.023,'Gilt')
    b.draw('Fraumünster steeple',x,d,z,rot).scale.z=.955
    for side in [-1,1]:
        p=xyz(*local(x,d,z,rot,side*.679,-1.699,3.889))
        lamp('Clock tower',p,10.564,.91,'ffcc80',xyz(x,d,z+5.147))
    lamp('Copper spire',xyz(x-1.311,d-2.275,z+6.445),39.7,1.385,'8cccd3',xyz(x,d,z+8.098))
    group('09  •  Abbey')
    nave(5.021,-.846,.397,3.612,2.736,2.896,1.171,3,rot)
    # The short cross-arm projects from the church toward the square.
    group('09  •  Abbey transept')
    x,d,z=5.847,-2.097,.396
    nave(x,d,z,2.758,1.962,2.824,1.21,2,rot-pi/2)
    g=city_parts()
    f=Elevation(g,0,1.471)
    f.roundel(0,3.252,.247,.011,.044,'Drip stone')
    f.roundel(0,3.252,.197,.048,.041,'Vault glass')
    f.roundel(0,3.252,.034,.091,.008,'Fine ashlar')
    for j in range(8):
        a=j*pi/4
        f.line(0,3.252,.198*cos(a),3.252+.198*sin(a),.087,.009,'Fine ashlar')
    g.draw('Transept oculus',x,d,z,rot)


# The mountain front has actual depth. Two scene attributes let the late sun
# touch individual ridges of snow without losing the blue of the distant faces.
def alpine_material(layer):
    names=['Range High Alps','Range Blue foothills','Range Lakeshore']
    m=surface(names[layer],['899db9','7e92a6','536559'][layer])
    nt=m.node_tree
    n,link=nt.nodes.new,nt.links.new
    def attribute(name):
        a=n('ShaderNodeAttribute')
        a.attribute_name=name
        return a.outputs['Fac']
    gradient=attribute('Sunward')
    snow=attribute('Snow')
    rock=n('ShaderNodeMixRGB')
    ice=n('ShaderNodeMixRGB')
    blend=n('ShaderNodeMixRGB')
    link(gradient,rock.inputs[0])
    link(gradient,ice.inputs[0])
    link(snow,blend.inputs[0])
    link(rock.outputs[0],blend.inputs[1])
    link(ice.outputs[0],blend.inputs[2])
    for frame,phase in moments:
        dark,bright,blue,white,gain={
            'night':(['152a58','132247','0c182d'],['2f4372','2c3c5f','192832'],'40507e','6a78a0',.61),
            'dawn':(['8c90b9','726f9b','535573'],['d0b4cc','b698aa','8e8382'],'c2c2e8','ffcaab',1.28),
            'day':(['7696bf','5b7eaa','415d70'],['bbd8e6','8fb4c6','768f70'],'ccdceb','fff9ef',1.33),
            'evening':(['6b83ae','516d97','37516a'],['b0bad1','91a5c1','728770'],'a7bde3','ffe1bd',1.28),
            'dusk':(['545a83','434e78','263457'],['b993ad','7b7b9e','575773'],'9697bf','ffc09f',.78),
        }[phase]
        for socket,tint,power in [(rock.inputs[1],dark[layer],gain),(rock.inputs[2],bright[layer],gain),
                                 (ice.inputs[1],blue,gain),(ice.inputs[2],white,gain*1.6)]:
            key(socket,'default_value',color(tint,power),frame)
    emission=n('ShaderNodeEmission')
    link(blend.outputs[0],emission.inputs[0])
    link(emission.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return m


def clamp(t):
    return min(1,max(0,t))


def alps():
    group('08  •  Alps and wooded foothills')
    peaks=[(-24,7.04),(-22.41,6.02),(-21.35,6.61),(-20,6.93),(-17.92,6.23),(-16.31,7.21),(-14.91,6.63),(-13.7,6.91),
        (-11.7,6.14),(-10.58,6.67),(-9.15,7.26),(-7.84,6.42),(-6.44,6.05),
        (-5.82,6.47),(-4.49,5.91),(-3.26,6.44),(-2.37,6.16),(-1.31,6.6),(-.43,6.82),
        (.539,7.26),(1.07,7.04),(1.57,6.46),(2.44,6.76),(3.27,7.157),(3.61,6.81),
        (4.27,6.5),(5.21,6.81),(6.274,6.37),(7.07,6.523),(8.425,6.02),(9.48,6.23),
        (10.43,6.974),(11.17,6.43),(12.47,6.04),(13.728,6.7),(14.13,6.83),
        (15.62,6.21),(17.44,6.62),(19,5.73),(20.91,6.84),(21.86,6.33),(23.8,6.81)]
    def crest(x,layer):
        if layer==0:
            for (a,p),(c,q) in zip(peaks,peaks[1:]):
                if x<=c: return p+(q-p)*(x-a)/(c-a)
        if layer==1:
            return 5.21+.29*cos(x*.683+.42)+.256*sin(x*1.273+.28)+.29*sin(.34*x)
        return 3.741+.385*cos(x*.56+1.94)+.285*sin(x*1.1+.62)+.283*sin(x*.851+.41)
    for layer,(count,rows,depth,reach) in enumerate([(1168,42,80.8,5.4),(771,16,74.5,5.1),(852,14,68.5,5.1)]):
        vs,fs,sun,snow=[],[],[],[]
        def field(u,v):
            return noise((u,v,13.7+layer*5.472))
        def height(x,t):
            shape=crest(x,layer)
            sharp=(.191*field(2.4*x,1.42*t)+.101*field(5.8*x,2.48*t)
                  +.071*field(12.43*x,4*t)+.038*field(18.61*x,6*t))
            fold=field(1.4*x-2*t,2.7*t)+.332*field(3.4*x-7*t,4.4*t)
            woodland=.165*field(31*x,1.4*t) if layer==2 else 0
            return (1-t)*(shape+sharp/(1+layer)+woodland)+2.16*t+.257*sin(pi*t)*fold
        for i in range(count+1):
            x=(i/count-.5)*44.48
            for j in range(rows+1):
                t=j/rows
                y=height(x,t)
                dx=(crest(x+.147,layer)-crest(x-.147,layer))/.294
                u=x+t*(.34*sin(1.03*x+layer)+.21)
                d=depth-reach*t+.29*sin(.87*x+t*3.4)
                vs.append(back(u,y+3.76*P,d))
                if i and j:
                    k=len(vs)-1
                    fs.append((k-rows-2,k-rows-1,k,k-1))
                # Tributary gullies follow the fall line down each face.
                # Distort the sample domain so the snow line breaks into spurs.
                flow=.178*field(1.2*u,1.1*y)+.054*field(4.8*u,2.41*y)
                axis=u+.524*y+flow
                contour=field(.769*u,.77*y)
                ridge=field(2.716*axis,1.46*y)
                fracture=.62*field(6.1*axis,2.83*y)+.39*field(11.824*axis,8.19*y)
                shading=.327+dx*.518+.606*contour+.484*ridge+.653*fracture
                sun.append(clamp(shading*(1-.784*t)+t*.379))
                melt=y-5.965+.714*contour+.458*ridge+.867*fracture-.294*abs(dx)
                snow.append(clamp(10*melt) if layer==0 else 0.)
        ob=far_mesh('Alpine relief '+str(layer),vs,fs,alpine_material(layer))
        for name,values in [('Sunward',sun),('Snow',snow)]:
            ob.data.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',values)


def lakefront():
    group('12  •  Far shore')
    rng=Random(610)
    b=city_parts()
    def distant(tone):
        m=surface('Far shore '+tone,tone,.79)
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value=color(tone)
        for f,phase in moments:
            gain={'day':.618,'dawn':.55,'evening':.636,'dusk':.241,'night':.094}[phase]
            key(bs.inputs['Emission Strength'],'default_value',gain,f)
        return m
    trees=[distant(t) for t in ('47606c','3c565e','627451','737f58','415a53')]
    walls=[distant(t) for t in ('c9b79e','dfcfb8','e1be90','bb837b','879caf')]
    roofs=[distant(t) for t in ('8391a0','667489','a77265')]
    def ground(x,d):
        return .012+max(0,d-37.16)*(.083+.038*sin(2.74*x)+.041*cos(1.15*x))
    for i in range(306):
        x=rng.uniform(-22.1,22.1)
        d=rng.uniform(37.18,39.83)
        w=rng.uniform(.085,.264)
        h=w*rng.uniform(.436,.86)
        base=ground(x,d)-.046
        wall=rng.choice(walls)
        roof=rng.choice(roofs)
        b.block(x,d,base+h*.5,w,w*.64,h,wall)
        b.add([(x+a*w,d+c*w,base+h+r*w) for a,c,r in
               [(-.54,-.38,0),(.54,-.38,0),(.54,.38,0),(-.54,.38,0),(-.36,0,.336),(.36,0,.336)]],
              [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],roof)
        if i%3==0: b.block(x,d-w*.33,base+h*.67,w*.51,.014,.034,'honey')
    for i in range(1232):
        x=rng.uniform(-22.1,22.1)
        d=rng.uniform(37,40.06)
        h=(1+.339*sin(x*2.46)+.117*sin(x*8))*rng.uniform(.082,.266)
        z=ground(x,d)
        w=h*rng.uniform(.224,.615)
        v=[(x+w*r*cos(i*pi/3),d+w*r*sin(i*pi/3),z+t*h)
           for t,r in [(-.148,.79),(.414,1),(.802,.711)] for i in range(6)]
        v.append((x+w*.121,d,z+h))
        fs=[(i+u,(i+1)%6+u,(i+1)%6+u+6,i+u+6) for i in range(6) for u in (0,6)]
        fs.extend((i+12,(i+1)%6+12,18) for i in range(6))
        b.add(v,fs,rng.choice(trees))
    # Low bank between the settlement and its reflections.
    vs=[(x,d,ground(x,d)-.024) for d in (36.96,37.91,39.23,40.15)
        for x in [k*.1-22 for k in range(441)]]
    fs=[(i,i+1,i+442,i+441) for i in range(441*3) if i%441<440]
    b.add(vs,fs,trees[0])
    b.draw('Lakeside villas',0,0,0)


def sailboat():
    group('10  •  White sail')
    x,d=1.654,24.11
    b=city_parts()
    plan=[(-.609,0),(-.251,-.167),(.423,-.142),(.587,-.105),(.587,.105),(.423,.142),(-.251,.167)]
    for z,t,r,R,m in [(-.036,.057,.737,.91,'white'),(.057,.078,.91,.95,'Glazed slate'),
                      (.078,.147,.95,1,'white')]:
        vs=[(x*f,d*f,h+.074*x*x) for f,h in [(r,z),(R,t)] for x,d in plan]
        fs=[(i,(i+1)%7,(i+1)%7+7,i+7) for i in range(7)]
        b.add(vs,fs+[tuple(range(7,14))],m)
    b.block(.206,0,.178,.407,.204,.066,'white')
    b.block(.19,-.11,.192,.274,.012,.029,'Dial')
    b.tube((.087,0,.226),(-.556,0,.271),.014,'Fine ashlar')
    for a in (-.598,.578):
        b.tube((.092,0,1.539),(a,0,.166),.004,'iron',n=5)
    b.vertical(.092,0,.131,1.669,.013,'Fine ashlar')
    for sign,width,top in [(1,.546,1.394),(-1,.614,1.598)]:
        vs,fs=[],[]
        for j in range(13):
            t=j/12
            for i in range(9):
                f=i/8
                vs.append((.092+sign*(.044+width*f*(1-t)),.031*sin(t*pi)-.098*sin(f*pi)*(1-t),
                           .202+(top-.202)*t+.064*f*(1-t)))
                k=len(vs)-1
                if i and j: fs.append((k-10,k-9,k,k-1))
        b.add(vs,fs,'Silk' if sign<0 else 'joinery')
    b.add([(.078,0,1.653),(-.197,0,1.616),(.078,0,1.558)],[(0,1,2)],'redbrick')
    b.draw('Lake sloop',x,d,0,-.112)
    for j in range(3):
        def ripple(i,q):
            a=pi*(.882*i/26-.948)
            r=.194+.077*j+sin(pi*i/26)*q*.033
            return xyz(x+.986*r*cos(a)*2.94,d+r*sin(a),.016+.017*sin(3*a+j))
        grid_mesh('Tender wake',26,1,ripple,'Foam')


surface('Water course','847961',.71,texture=('554d42',(1.08,1.37,3),.032))
surface('Old flagstones','c9b8a5',.68,texture=('938477',(2.81,2,3.32),.014))
surface('Vault','897661',.62,texture=('574638',(2,3,4),.018))
surface('Promenade','c1b9aa',.57,texture=('8a827a',(4.53,4.53,.54),.021))
bridge_x,bridge_d,bridge_rot=-4.238,-34.863,.326
quay_top=1.451


def bridge_pos(u,v,z):
    return local(bridge_x,bridge_d,z,bridge_rot,u,v)


def lantern(x,d,z,h,rot=0,brightness=31):
    body=city_lamp(x,d,z,h,power=0,rot=rot)
    body.visible_shadow=False
    lamp('Quay light',xyz(x,d,z+.821*h),h*h*brightness,h*.076,'ffab43')


def reflected_sun():
    # Reflected sunlight reaches the shaded side of the Limmat in the evening.
    lamp('Terrace window',xyz(-13.014,-101.04,7.817),184.51,3.274,'ffb269',xyz(-7.47,-97.169,3.108))
    for origin,target,power,size in [
        ((-7.86,-42.33,10.48),(-5.58,-30.14,3.972),1864,8.1),
        ((-1.611,-31.45,12.316),(1.832,-23.14,5.448),1627,3.1),
        ((-11.623,-102.814,8.531),(-7.141,-95.874,4.162),302,4.6)]:
        bounce=lamp('Golden reflection',xyz(*origin),power,size,'ffcb88',xyz(*target))
        for frame,phase in moments:
            gain={'night':.033,'dawn':.642,'day':.271,'evening':1,'dusk':.11}[phase]
            key(bounce.data,'energy',power*gain,frame)


def quay_block(name,outline,z,mat='Promenade',base=-.245):
    vs=[xyz(x,d,h) for h in (base,z) for x,d in outline]
    n=len(outline)
    fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(name,vs,fs,city_material(mat))


def paving_material():
    # Lay narrow setts across the promenade. Retain the underlying stone grain.
    nt=material('Promenade').node_tree
    bs=nt.nodes['Principled BSDF']
    link=nt.links.new
    axes=nt.nodes.new('ShaderNodeMapping')
    axes.inputs['Rotation'].default_value=(0,0,yaw+.193)
    link(nt.nodes['Texture Coordinate'].outputs['Object'],axes.inputs['Vector'])
    setts=nt.nodes.new('ShaderNodeTexBrick')
    link(axes.outputs['Vector'],setts.inputs['Vector'])
    for socket,value in [('Scale',1),('Brick Width',.433),('Row Height',.237),
                         ('Mortar Size',.009),('Mortar Smooth',.735),
                         ('Color1',color('fffdf7')),('Color2',color('c7beb0')),
                         ('Mortar',color('827a71'))]:
        setts.inputs[socket].default_value=value
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.389
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(setts.outputs['Color'],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump')
    bump.invert=True
    bump.inputs['Distance'].default_value=.016
    bump.inputs['Strength'].default_value=.376
    link(setts.outputs['Fac'],bump.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs['Normal'],bs.inputs['Normal'])


def banks():
    group('12  •  Limmat embankments')
    paving_material()
    left=[(-24,-53.921),(-3.488,-35.817),(-3.146,-33.175),(1.621,-25.48),(2.35,-20.48),
          (1.42,-12.13),(-.86,-11.9)]
    right=[(24,-45.15),(12.89,-30.672),(9.36,-26.88),(6.44,-23.568),(5.673,-16.78),(5.82,-11.67)]
    quay_block('Rathausquai',left+[(-24,-11.9)],quay_top)
    quay_block('Stadthausquai',list(reversed(right))+[(24,-11.67)],quay_top)
    for edge in (left,right):
        for (x,d),(u,v) in zip(edge,edge[1:]):
            city_quay(x,d,u,v,quay_top+.021,quay_top+.212,.456)
    upper_left=[(-24,-11.96),(-.826,-11.96),(-.793,9.12),(-24,14.3)]
    upper_right=[(5.78,-11.71),(24,-11.71),(24,18),(3.635,11.01),(3.022,2.39),(3.075,-5.97)]
    quay_block('Grossmünster terrace',upper_left,.996)
    quay_block('Abbey square',upper_right,.414)
    city_quay(-.846,-11.95,-.846,9.14,1.008,1.37,.31)
    for (x,d),(u,v) in zip(upper_right[3:],upper_right[4:]+upper_right[:1]):
        city_quay(x,d,u,v,.427,.76,.295)
    steps=city_parts()
    for i in range(6):
        h=(i+1)*.174
        d=-10.164-i*.312
        steps.block(6.864,d,h/2,2.152,.316,h,'Old flagstones')
        steps.block(6.864,d+.111,h-.023,2.179,.128,.053,'Fine ashlar')
        for x in (5.883,7.845):
            if i in (0,3,5): steps.vertical(x,d,h,h+.438,.024,'iron',n=6)
    for x in (5.883,7.845):
        steps.tube((x,-10.164,.612),(x,-11.724,1.482),.024,'iron')
    steps.draw('Abbey steps',0,0,.414,0,.005)
    city_rail(1.434,-12.183,2.223,-19.879,quay_top,.421)
    for x,d in [(1.078,-14.66),(1.471,-18.704)]:
        flowers(x,d,quay_top,1.276,.476,.381,'stone',-1.472)


def upstream():
    # The second crossing carries the avenue of lindens over the narrow channel.
    group('12  •  Upper arcade')
    b=city_parts()
    d=-21.872
    r=1.019
    for x in (3.012,5.463):
        vs,fs=[],[]
        for j in range(21):
            a=pi*j/20
            u=x-r*cos(a)
            z=.181+.873*sin(a)
            vs.extend((u,v,t) for t in (z,1.419) for v in (-1.924,1.924))
            if j:
                for face in [(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:
                    fs.append(tuple(i+4*j-4 for i in face))
        b.add(vs,fs,'River wall')
        f=Elevation(b,0,1.924)
        for j in range(15):
            a=pi*j/15+.006
            c=pi*(j+1)/15-.006
            f.panel([(x-(r+t)*cos(q),.181+(.873+t)*sin(q))
                     for t,q in [(0,a),(0,c),(.201,c),(.201,a)]],-.021,.064,'Old flagstones')
    for x,w in [(1.654,.705),(4.237,.42),(6.897,.846)]:
        b.block(x,0,.601,w,3.848,1.595,'River wall')
        b.vertical(x,-1.924,-.156,.267,.29,'Water course',.283)
        b.vertical(x,-1.924,.267,.54,.284,'River wall',.042)
    b.block(4.291,0,1.426,5.95,3.974,.117,'Old flagstones')
    b.draw('Walkway',0,d,0)
    for v in (-1.922,1.922):
        city_rail(1.936,d+v,6.6,d+v,1.481,.429,style='picket')
    for x in (2.873,5.396):
        lantern(x,d-1.733,1.481,1.833)


blossom=Batch([surface('Geranium '+c,c,.51,glow=.18)
               for c in ('af132a','d51d29','ff5742','f93747','ffe9c7')])


def flowers(x,d,z,w,depth,h,mat,rot):
    city_planter(x,d,z,w,depth,h,mat,rot)
    rng=Random(round(x*259+d*17))
    for i in range(round(w/depth*4)):
        a=w*rng.uniform(-.494,.494)
        v=depth*rng.uniform(-.596,-.172)
        head=xyz(*local(x,d,z+h,rot,a,v,depth*rng.uniform(.124,.516)))
        r=depth*rng.uniform(.136,.253)
        col=rng.choice([0,1,1,2,3,4])
        for j in range(5):
            angle=j*1.257+i
            direction=xyz(cos(angle),sin(angle),rng.uniform(-.627,.842))
            tip=head+direction*r+up*r*.266
            blossom.leaf(head,tip,.69*r,angle+1.571-yaw,col,r*.573)


def river_bridge():
    piers=[1.122,.747,.686,.627,.892]
    spans=[4.843,4.173,3.582,3.09]
    length=sum(piers)+sum(spans)
    depth=1.055
    def top(x):
        return quay_top+.031+.367*sin(pi*x/length)
    group('09  •  Münsterbrücke')
    detail=city_parts()
    for i,w in enumerate(spans):
        start=sum(piers[:i+1])+sum(spans[:i])
        r=w/2
        mid=start+r
        rise=top(mid)-.66
        # One continuous stone barrel, open from front to back.
        def curve(a,lip=0):
            return mid-(r+lip)*cos(a),.214+(rise+lip)*sin(a)
        vs,fs,ids=[],[],[]
        for j in range(33):
            x,h=curve(j*pi/32)
            vs.extend(xyz(*bridge_pos(x,v,z)) for z in (h,top(x)-.089) for v in (-depth,depth))
            if j:
                a=j*4-4
                for k,face in enumerate([(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]):
                    fs.append(tuple(a+t for t in face))
                    ids.append(1 if k==0 else 0)
        mesh('Stone barrel',vs,fs,['River wall','Vault'],indices=ids)
        for sign in (-1,1):
            face=Elevation(detail,0 if sign<0 else pi,depth)
            n=23-2*i
            for j in range(n):
                a=j*pi/n+.006
                c=(j+1)*pi/n-.006
                t=.312 if j==n//2 else .259
                profile=[curve(a),curve(c),curve(c,t),curve(a,t)]
                if sign>0: profile=[(-x,z) for x,z in reversed(profile)]
                stone='Fine ashlar' if j==n//2 else 'River wall' if j%4==1 else 'Old flagstones'
                face.panel(profile,-.037,.083+.008*cos(j*4.47),stone)
        for side in (-1,1):
            p=xyz(*bridge_pos(mid+side*(r-.363),-.322,.379))
            target=xyz(*bridge_pos(mid+side*(r-.623),-.848,.983))
            light=lamp('Vault light',p,7.3,.487,'ffb65d',target)
            light.visible_glossy=False
    for i,w in enumerate(piers):
        a=sum(spans[:i])+sum(piers[:i])
        p=a+w/2
        h=top(p)
        x,d,z=bridge_pos(p,0,h*.494-.144)
        ashlar(x,d,z,w,2*depth,h+.312,bridge_rot,'River wall')
        for sign in (-1,1):
            v=sign*depth
            detail.vertical(p,v,-.175,.283,w*.63,'Water course',w*.613,16)
            detail.vertical(p,v,.283,.343,w*.638,'Drip stone',w*.626,16)
            detail.vertical(p,v,.343,.654,w*.594,'River wall',.041,16)
            detail.block(p,v,h-.536,.387,.156,.73,'Molasse')
            detail.block(p,v,h-.858,.452,.169,.126,'Drip stone')
            detail.block(p,v,h+.329,.384,.394,.667,'Fine ashlar')
            detail.block(p,v,h+.681,.444,.464,.11,'Drip stone')
        detail.block(p,-depth-.104,h-.574,.182,.094,.239,'Clock lamp')
        lamp('Pier light',xyz(*bridge_pos(p,-depth-.321,h-.672)),4.452,.159,'ff9a34')
        lantern(*bridge_pos(p,-depth,h+.732),2.22-i*.152,bridge_rot,66)
        if i==len(piers)-1: continue
        q=p+w/2+spans[i]+piers[i+1]/2
        for sign in (-1,1):
            v=sign*depth
            for t,r in [(.086,.024),(.504,.016),(.572,.031)]:
                detail.tube((p,v,top(p)+t),(q,v,top(q)+t),r,'iron',n=6)
            n=round((q-p)*5.04)
            for j in range(1,n):
                a=p+(q-p)*j/n
                b=top(p)+(top(q)-top(p))*j/n
                detail.vertical(a,v,b+.033,b+.553,.0123,'iron',n=5)
                if j%3==0:
                    detail.vertical(a,v,b+.479,b+.596,.036,'bronze',.031,6)
        for f in (.269,.685):
            a=p+(q-p)*f
            flowers(*bridge_pos(a,-depth-.144,top(a)+.142),
                    .884,.396,.211,'bottle',bridge_rot)
    count=round(length/.643)
    for j in range(count):
        a=j*length/count
        c=(j+1)*length/count
        vs=[(x,v,top(x)+dz) for dz in (-.175,0) for v in (-depth-.097,depth+.097)
            for x in (a+.003,c-.003)]
        detail.add(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],'Old flagstones')
    group('10  •  Bridge stonework and iron')
    detail.draw('Münsterbrücke carvings',bridge_x,bridge_d,0,bridge_rot)

surface('Guild red','bb5346',texture=('983e31',(3.4,3.4,1.9),.01))
surface('Duck egg','71959c',.54,.09,('4f7382',(4,8,.43),.007))
surface('River green','557769',.54,.09,('31524b',(4,8,.43),.007))
surface('Bakery','ed9c51',.29,.44,('9a552d',(7.7,2,1.4),.003),2.782)
surface('Boutique','7c634d',.24,.42,('3e322e',(6,4,1),.003),.33)
surface('Canvas','f8ede0',.68,texture=('dbc5a5',(11,11,21),.003))
surface('Stripe','ceab82',.68,texture=('b69d84',(11,11,21),.003))
surface('Walnut','805034',.49,texture=('453026',(5,7,1),.006))
surface('Café trim','36524a',.39,.28)
surface('Wine red','913e32',.56)


def cafe_sets(b,u,v,a):
    b.vertical(u,v,.012,.055,.147,'iron',n=10)
    b.vertical(u,v,.044,.478,.023,'iron',n=8)
    b.vertical(u,v,.463,.506,.249,'timber',n=16)
    b.vertical(u,v,.504,.516,.227,'Walnut',n=16)
    b.vertical(u+.048,v,.515,.599,.036,'joinery',.039,10)
    b.vertical(u-.112,v+.05,.515,.558,.048,'Amber',n=8)
    for sign in [-1,1]:
        x=u+sign*.454*cos(a)
        y=v+sign*.454*sin(a)
        b.vertical(x,y,.269,.306,.144,'Walnut',n=12)
        for end in (-1,1):
            for side in (-1,1):
                q=(x+sign*end*.096,y+side*.096)
                b.vertical(*q,.001,.66 if end>0 else .284,.014,'iron',n=5)
        b.block(x+sign*.096,y,.557,.037,.237,.127,'timber')


def shopfront(f,w,h,n,style):
    material='Wine red' if style=='arcade' else 'Café trim'
    f.box(0,h*.504,w-.026,h*.988,-.017,.157,'Fine ashlar' if style=='arcade' else material)
    f.box(0,h*.066,w,.132*h,.146,.214,'Drip stone')
    pitch=(w-.126)/n
    for j in range(n):
        u=pitch*(j-(n-1)*.5)
        width=pitch*.73
        glass='Bakery' if j%3!=1 else 'Boutique'
        if style=='arcade':
            f.panel(arch(u,.077,width,.809*h,.5),.146,.174,glass)
            f.strip(arch(u,.066,width+.176,.864*h,.5),arch(u,.066,width,.808*h,.5),
                    .147,.236,'Molasse')
            f.box(u,h*.881,.128,.146,.226,.261,'Fine ashlar')
        else:
            f.box(u,h*.451,width*1.125,h*.731,.15,.173,glass)
        f.box(u,h*.582,width*1.08,.053,.173,.209,material)
        for side in (-1,1):
            f.box(u+side*.157*width,h*.338,.033,h*.536,.173,.211,material)
            if j!=1:
                f.box(u+side*.275*width,h*.192,width*.414,h*.155,.174,.212,material)
        if j==1: f.box(u,h*.243,.032,h*.134,.197,.236,'Gilt')
        for side in [-1,1]:
            f.box(u+width*side*.466,h*.329,.031,h*.535,.173,.211,material)
    f.box(0,h*.948,w,.073,.123,.234,'Fine ashlar')
    if style=='arcade': return
    # Alternating fabric gores, scalloped valance and fine metal stays.
    n=max(7,round(w/.186))
    for j in range(n):
        x=w*(j/n-.5)*.962
        X=x+w*.962/n
        mat='Stripe' if j%6==0 else 'Canvas'
        a,b=h*.929,h*.744
        points=[f.at(x,a,.194),f.at(X,a,.194),f.at(X,b,1.123),f.at(x,b,1.123),
                f.at(X,b-.092,1.123),f.at(x,b-.092,1.123),f.at((x+X)/2,b-.114,1.123)]
        f.b.add(points,[(0,3,2,1),(3,5,6,4,2)],mat)
    for x in (-w*.457,w*.457):
        f.b.tube(f.at(x,h*.539,.18),f.at(x,h*.735,1.106),.011,'iron',n=5)


def guild_house(u,d,z,w,h,rot,wall,shutters,style,depth=2.916,bays=3,floors=4):
    center=local(u,d,z,rot,0,depth*.5)
    s=h/floors
    roof='hip' if style=='arcade' else 'gable'
    city_house(*center,w,depth,h,wall,roof,rot,floors=floors,bays=bays,
               roof_mat='slate',roof_h=s*.77,shutters=shutters,chimney=True,
               door=False,detail=2 if s>1.17 else 1)
    group('10  •  Waterfront café')
    b=city_parts()
    f=Elevation(b,0,0)
    shopfront(f,w,s,bays,style)
    width=w/(bays+.21)
    for level in (1,2):
        if level>=floors: continue
        for i in range(bays):
            x=(i-(bays-1)*.5)*width
            height=z+(level+.191)*s
            if level==1 or style=='arcade':
                flowers(*local(u,d,height,rot,x,-.161),.742*width,.226*s,.092*s,
                        'iron' if style=='arcade' else 'terracotta',rot)
    if s>1.375 and style!='arcade':
        for i in (-1,1):
            cafe_sets(b,i*.295*w,-1.508,.12*i)
    b.draw('Café arcades',u,d,z,rot)
    for a in (-.311,.311):
        p=xyz(*local(u,d,z,rot,a*w,-.444,.576*s))
        lamp('Window spill',p,10.77,.459,'ffac49')


def old_town():
    group('09  •  Merchants’ houses')
    # The riverbank recedes to the right. The increasingly narrow frontages
    # turn the corner onto the upper quay before reaching the steeples.
    rot=.218
    start=-23.739
    for i,(end,h,m,shutters,shop) in enumerate([
        (-20.48,6.592,'Guild red',False,'canvas'),(-17.13,5.88,'ochre','River green','arcade'),
        (-13.82,6.72,'rose','Duck egg','canvas'),
        (-10.113,6.28,'white','River green','arcade'),(-6.42,6.499,'cream','Duck egg','canvas'),
        (-3.323,6.034,'Guild red',False,'arcade')]):
        u=.5*(start+end)
        d=-31.48+(u+3.323)*sin(rot)/cos(rot)
        group('09  •  Merchants’ houses')
        guild_house(u,d,quay_top,(end-start)/cos(rot)-.038,h,rot,m,shutters,shop)
        start=end
    for i,(u,d,w,h,m,sh) in enumerate([(-2.664,-28.44,3.455,5.564,'white','River green'),
        (-1.282,-25.16,3.52,5.147,'rose','Duck egg'),(.066,-21.89,3.336,4.423,'cream',False)]):
        group('09  •  Promenade')
        guild_house(u,d,quay_top,w,h,1.174,m,sh,'canvas',depth=2.86)
    group('12  •  City above the Limmat')
    rng=Random(3213)
    for i in range(-2,10):
        x=-18.31+i*1.88
        city_house(x,-13.83,quay_top,1.863,2.217,rng.uniform(2.83,3.91),
            rng.choice(['sandstone','ochre','cream','rose','white','sage']),
            rng.choice(['hip','gable']),.044,roof_mat='slate',roof_h=.903,detail=1,floors=3,bays=3)
    # Houses facing the abbey square.
    for i in range(8):
        x=8.67+1.847*i
        city_house(x,-2.386+i*.063,.414,1.824,2.126,rng.uniform(2.99,3.719),
            rng.choice(['cream','rose','white','sage']),rng.choice(['hip','gable']),
            -.089,roof_mat='slate',roof_h=.718,detail=1,floors=4,bays=3)
    for x,d,w,h,m in [(9.38,-14.99,2.165,3.061,'cream'),(11.351,-16.09,2.21,3.644,'white'),
                     (13.443,-17.34,2.35,3.214,'ochre'),(15.864,-18.71,2.812,3.987,'rose'),
                     (18.315,-20,2.418,4.289,'cream'),(20.71,-21.41,2.884,4.747,'white'),
                     (23.002,-22.61,2.386,5.079,'ochre')]:
        city_house(x,d,quay_top,w,2.174,h,m,'gable',-.51,floors=3,bays=3,
                   roof_mat='redtile' if m=='white' else 'slate',roof_h=.782,
                   detail=1,dormers=True,shutters='River green')


def terraces():
    group('10  •  Riverside terraces')
    for x,d,rot,size in [(-19.689,-40.726,.197,1.038),(-16.137,-39.581,.254,1.064),
                         (12.418,-20.678,-.517,.847),(15.784,-23.44,-.527,.933),
                         (18.533,-25.016,-.518,1.004)]:
        b=city_parts()
        cafe_sets(b,-.614,-.363,.927)
        cafe_sets(b,.655,.044,1.005)
        b.vertical(0,0,.015,.097,.212,'River wall',.188)
        b.vertical(0,0,.072,2.103,.028,'Walnut',.021)
        b.vertical(0,0,2.034,2.113,.061,'bronze',.037)
        apex=(0,0,2.053)
        for j in range(12):
            a,c=pi*j/6,pi*(j+1)/6
            u=(1.129*cos(a),1.129*sin(a),1.743)
            v=(1.129*cos(c),1.129*sin(c),1.743)
            b.add([apex,u,v,(*u[:2],1.646),(*v[:2],1.646)],[(0,1,2),(1,3,4,2)],
                  'Stripe' if j%3==0 else 'Canvas')
            b.tube((0,0,1.79),u,.011,'Walnut',n=5)
        b.draw('Parasol and tables',x,d,quay_top,rot).scale=(size,)*3
        lamp('Café table',xyz(x,d-.104,quay_top+1.398*size),4.362,.365,'ffb44f')
    for x,d,rot in [(-15.326,-43.783,.691),(-11.181,-40.073,.619),
                    (11.857,-27.356,-.821),(15.553,-31.531,-.796),(18.711,-35.344,-.794)]:
        b=city_parts()
        for sign in (-1,1):
            for k in (-1,1):
                b.vertical(sign*.563,k*.147,.004,.342,.021,'iron',n=6)
            b.tube((sign*.563,.147,.282),(sign*.563,.204,.713),.021,'iron',n=6)
            b.tube((sign*.563,-.177,.309),(sign*.563,.177,.309),.021,'iron',n=6)
        for i in range(4):
            b.block(0,.099*(i-1.5),.351,1.461,.087,.047,'Walnut')
        for i in range(3):
            b.block(0,.142+.013*i,.485+.087*i,1.449,.04,.073,'Walnut')
        b.draw('Promenade seat',x,d,quay_top,rot,.006)
        flowers(*local(x,d,quay_top,rot,1.378,0),.878,.528,.39,'stone',rot)
    blossom.flush('Scarlet geraniums')['breeze'] = .36


def sun_leaves(label,tones,power):
    result=[foliage(label+' '+t,t) for t in tones]
    for m,t in zip(result,tones):
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value=color(t)
        for frame,phase in moments:
            gain={'day':.267,'evening':.486,'dawn':.334,'night':.024,'dusk':.105}[phase]
            key(bs.inputs['Emission Strength'],'default_value',power*gain,frame)
    return result


def avenue():
    greens=sun_leaves('Linden',('58732b','789232','506422','9faf35','748a29','bfb437'),.564)
    leaf=Batch(greens)
    rng=Random(12843)
    for x,d,z,h,spread in [(.374,-25.74,quay_top,6.155,1.008),(2.15,-20.627,1.483,4.071,1.017),
                           (4.088,-21.798,1.483,5.023,.964),(6.914,-22.631,quay_top,3.875,.931)]:
        p=xyz(x,d,z)
        b=city_parts()
        b.vertical(0,0,0,h*.023,h*.132,'stone',n=24)
        b.vertical(0,0,h*.021,h*.024,h*.119,'earth',n=24)
        k=Vector((.028*h,0,.349*h))
        b.tube((0,0,0),k,.031*h,'Bark',.021*h,12)
        # Fork low, then divide into four tiers of outward-curving boughs.
        for i in range(14):
            a=2.399*i+rng.uniform(-.16,.16)
            radius=(.201 if i<5 else .169 if i<10 else .077 if i<13 else .017)*spread
            end=Vector((radius*cos(a),radius*sin(a),.514+.0287*i))*h
            joint=k.lerp(end,.43)+up*h*.045
            b.tube(k,joint,h*.014,'Bark',h*.011,8)
            b.tube(joint,end,h*.012,'Bark',h*.006,6)
            for j in range(6):
                t=a+j*2.399
                reach=rng.uniform(.044,.087)*h
                twig=end+Vector((cos(t),sin(t),rng.uniform(.111,1.196)))*reach
                b.tube(joint.lerp(end,.71),twig,.005*h,'Bark',.001*h,5)
                center=p+xyz(*twig)
                interior=rng.choice([0,0,2,2,4])
                for m in range(9):
                    angle=t+m*2.399
                    direction=xyz(cos(angle),sin(angle),rng.uniform(-.411,.61))
                    leaf.leaf(center-direction*h*.056,center+direction*h*.079,h*.036,
                              angle-yaw+1.571,interior,h*.034)
                for m in range(48):
                    angle=rng.uniform(0,pi*2)
                    direction=xyz(cos(angle),sin(angle),rng.uniform(-.87,1.188))
                    stem=center+direction*h*rng.uniform(.018,.082)
                    tip=stem+direction*h*rng.uniform(.021,.041)-up*h*.008
                    shade=rng.choice([0,1,1,2,3,3,4,4,5] if i>3 else [0,1,1,2,3,4,4])
                    leaf.leaf(stem,tip,rng.uniform(.009,.014)*h,angle-yaw+1.571,shade,h*.011)
        b.draw('Linden',x,d,z)
    leaf.flush('Avenue foliage')['breeze'] = .31


def promenade():
    group('12  •  Promenade trees and streetlights')
    leaves.palette=sun_leaves('Chestnut',('48582b','7c9231','495d23','9ea24a','638033'),.872)
    avenue()
    for x,d,h in [(-21.08,-45.818,5.92),(-17.93,-40.097,5.32),(-14.19,-38.13,4.843),(-11.3,-36.898,4.228),
                  (1.154,-16.477,3.733),
                  (7.79,-15.34,2.816),(9.56,-18.697,4.418),(11.816,-22.08,3.557),
                  (14.16,-26.76,3.73),(17.73,-29.06,5.591),(20.572,-30.848,6.44)]:
        city_tree(x,d,quay_top,h,1.125,True)
    for x,d,h in [(4.173,-7.86,2.47),(8.507,-7.09,3.72),(10.72,-7.811,4.006),
                  (13.65,-6.52,5.03),(-1.542,-7.54,2.15),(-8.78,-7.48,3.81)]:
        city_tree(x,d,.414 if x>0 else .996,h,1.247)
    for x,d,h in [(-20.993,-50.342,3.174),(-17.3,-45.78,2.96),(-12.445,-42.398,2.582),(-8.215,-38.81,2.574),
                  (-5.625,-36.839,2.499),(-.694,-28.331,2.395),(-2.773,-32.21,2.506),
                  (8.242,-18.31,1.704),(11.92,-25.796,1.96),(15.38,-29.892,1.98),
                  (16.45,-34.279,2.326),(19.411,-38.481,2.789),(21.61,-41.765,3.114)]:
        lantern(x,d,quay_top,h)
    for x,d in [(4.827,-7.6),(7.338,-6.006),(10.927,-6.09),(-1.144,-7.72)]:
        lantern(x,d,.414 if x>0 else .996,1.725)
    city_rail(-22.51,-52.65,-4.756,-36.528,quay_top,.588)
    city_rail(14.603,-32.795,23.117,-43.977,quay_top,.639,style='picket')
    city_rail(-3.094,-33.175,1.559,-25.48,quay_top,.571,style='picket')
    city_rail(1.559,-25.48,1.799,-23.77,quay_top,.562)
    city_rail(12.89,-30.672,6.44,-23.568,quay_top,.452,style='picket')
    city_rail(5.998,-19.94,5.729,-16.78,quay_top,.458)
    city_rail(3.267,-6.003,5.578,-11.294,.414,.422)
    for x,d,h in [(-18.382,-41.081,2.278),(13.913,-27.423,2.259),
                  (10.464,-26.912,2.158),(8.973,-24.918,2.044)]:
        lantern(x,d,quay_top,h)

surface('Gunmetal','74654c',.31,.708,('2f2d2b',(4.7,4.7,2.1),.013))
surface('Cut granite','b6a993',.691,texture=('877967',(4,3,7),.037))
surface('Rose limestone','c0ab97',.676,texture=('938375',(4,3,6),.033))
surface('Lake granite','a49f91',.711,texture=('77766d',(4,3,4),.023))


def close_quay():
    # The paving and the posts follow the actual line of the near river edge.
    slope=-3.37
    def front(x): return -79.6+slope*(x+10.5)
    rot=atan2(slope,1)
    x0=-22.789
    d0=front(x0)
    z=1.936
    length=(10.3-x0)/cos(rot)
    def lay(parts,name,bevel):
        # Ease the promenade away from the far quay as the river turns west.
        points=[]
        for u,v,h in parts.vs:
            x=x0+cos(rot)*u-sin(rot)*v
            t=max(0,-13.12-x)
            bend=2.79*t*t/(2.63+t)
            points.append((u-bend*sin(rot),v-bend*cos(rot),h))
        parts.vs=points
        parts.draw(name,x0,d0,z,rot,bevel)
    group('10  •  Lower promenade')
    b=city_parts()
    rng=Random(1936)
    for i in range(round(length)):
        b.block((i+.5)*length/round(length),-8,-1.18,length/round(length),16,2.286,'Lake granite')
    n=round(length/1.502)
    for i in range(n):
        u=(i+.5)*length/n
        b.block(u,-.394,-.131,length/n-.012,.931,.275,'Cut granite')
    lay(b,'Quay and coping',.023)
    paving=city_parts()
    for j in range(17):
        count=round(length/rng.uniform(1.18,1.62))
        for i in range(count):
            u=(i+.5)*length/count-j%2*.562
            v=-1.283-j*.831
            stone=rng.choice(['Cut granite','Cut granite','Rose limestone','Lake granite'])
            paving.block(u,v,-.074+rng.uniform(-.014,.014),length/count-.029,.797,.148,stone)
    lay(paving,'Granite pavers',.028)
    fixtures=city_parts()
    previous=None
    for x in [-22.018,-20.431,-18.807,-17.423,-15.793,-13.993,-11.97,-9.69,-7.23,-4.55,-1.49,1.892,5.68,9.86]:
        u=(x-x0)/cos(rot)
        v=-.383
        h=1.201+.073*(x+18.81)
        r=.139*h
        fixtures.block(u,v,.103*h,r*2.46,r*2.46,.206*h,'Cut granite')
        fixtures.block(u,v,.532*h,r*2,r*2,.831*h,'Cut granite')
        fixtures.block(u,v,.897*h,r*2.17,r*2.17,.061*h,'Rose limestone')
        fixtures.vertical(u,v,.924*h,.954*h,r*1.242,'Gunmetal',r*.944,16)
        fixtures.vertical(u,v,.954*h,.999*h,r*.882,'Gunmetal',r*.945,16)
        fixtures.vertical(u,v,.999*h,1.036*h,r*1.156,'Gunmetal',r*1.213,16)
        fixtures.vertical(u,v,1.036*h,1.068*h,r*1.213,'Gunmetal',r*1.092,16)
        fixtures.vertical(u,v,1.068*h,1.105*h,r*1.092,'Gunmetal',r*.466,16)
        if previous:
            a,height=previous
            for level in (.286,.822):
                fixtures.tube((a,v,level*height),(u,v,level*h),.038*height,'Gunmetal',.038*h,16)
                for side,pos,size in [(1,a,height),(-1,u,h)]:
                    fixtures.tube((pos,v,level*size),(pos+side*.16*size,v,level*size),
                                  .067*size,'Gunmetal',.057*size,12)
        previous=u,h
    lay(fixtures,'Waterside rail',.011)
    hydrangeas(-8.102,-98.264,z,.187)


def hydrangeas(x,d,z,rot):
    # Each floret is carried on a hemispherical head above the broad serrated leaves.
    names=['782535','c34264','ef86a0','f5b5bf','f5d2c3','f5ead3']
    petals=Batch([foliage('Hydrangea '+h,h) for h in names])
    greens=Batch(sun_leaves('Hydrangea',('335423','5e7629','5c8136','8c9c38','223e2a'),.473))
    rng=Random(417)
    trough=city_parts()
    trough.block(0,0,.167,2.724,2.327,.334,'Lake granite')
    trough.block(0,0,.701,2.602,2.236,.741,'Rose limestone')
    trough.block(0,0,1.081,2.577,2.191,.035,'Lake granite')
    trough.block(0,0,1.482,2.644,2.274,.773,'Rose limestone')
    trough.block(0,0,1.913,2.678,2.314,.113,'Cut granite')
    trough.block(0,0,2.083,2.766,2.394,.243,'Rose limestone')
    trough.block(0,0,2.206,2.511,2.152,.033,'earth')
    trough.draw('Sandstone flower trough',x,d,z,rot,.039)
    z+=.295
    stems=city_parts()
    def leaf(p,a,length,tilt,lift,shade):
        forward=xyz(cos(a),sin(a),tilt)
        across=xyz(-sin(a),cos(a),0)
        prev=None
        for j in range(9):
            t=j/8
            width=length*.32*sin(pi*t)**.77*(.91 if j%2 else 1.04)
            line=p+forward*length*t+up*length*lift*sin(pi*t)
            left=line+across*width-up*width*.338
            right=line-across*width-up*width*.439
            if prev:
                u,v,w=prev
                greens.face([u,v,line,left],shade)
                greens.face([v,w,right,line],shade)
            prev=left,line,right
    root=Vector((0,0,1.91))
    for i in range(118):
        a=i*2.399
        reach=rng.uniform(.31,1.63)
        stem=root+Vector((cos(a),sin(a),0))*reach+up*rng.uniform(.18,.859)
        stems.tube(root,stem,.018,'bottle',.009,5)
        p=xyz(*local(x,d,z,rot,*stem))
        for j in range(3):
            leaf(p,a+.76*(j-1),rng.uniform(.439,.779),rng.uniform(-.584,.793),.34,
                 rng.choice([0,0,1,2,3,4]))
    blooms=[(-1.29,-.63,3.571,.396,2),(-.693,-.712,3.809,.434,1),
            (-.32,-1.148,3.269,.439,3),(.448,-.669,3.449,.487,1),(1.243,-.725,3.114,.342,4),
            (1.308,-.146,3.576,.45,2),(.914,.114,4.093,.462,3),(.004,-.009,4.29,.534,2),
            (-1.008,.092,4.008,.395,4),(-1.54,.273,3.312,.469,1),(.469,.857,3.816,.513,1),
            (1.585,-.671,2.854,.329,2),(.318,-1.389,2.722,.326,2),(-1.418,-.747,2.848,.401,2)]
    for a,b,h,r,tint in blooms:
        stem=Vector((a,b,h))
        stems.tube(root,stem,.021,'bottle',.013,6)
        p=xyz(*local(x,d,z,rot,*stem))
        for j in range(8):
            leaf(p-up*r*.533,j*2.399,rng.uniform(.364,.614),rng.uniform(-1.1,.063),
                 .277,rng.choice([0,0,1,2,4]))
        for i in range(97):
            alpha=i*2.399
            t=i/96*1.424-.424
            normal=xyz(sqrt(1-t*t)*cos(alpha),sqrt(1-t*t)*sin(alpha),t)
            side=normal.orthogonal().normalized()
            other=normal.cross(side)
            u=p+normal*r*rng.uniform(.77,1.071)
            for k in range(4):
                angle=alpha+.5*pi*k
                edge=side*cos(angle)+other*sin(angle)
                half=normal.cross(edge)
                size=r*rng.uniform(.145,.201)
                tip=u+normal*.34*size+edge*size
                shade=min(5,max(0,tint+rng.choice([-1,0,0,0,1])))
                petals.face([u,tip-half*.563*size,tip+edge*.34*size,tip+half*.563*size],shade)
    stems.draw('Hydrangea stems',x,d,z,rot)
    greens.flush('Hydrangea leaves')['breeze'] = .41
    petals.flush('Hydrangea flowers')['breeze'] = .41


def framing_bough():
    """Late-summer lime leaves catching sunlight above the near quay."""
    group('10  •  Overhanging linden')
    tree=city_parts()
    rng=Random(9361)
    greens=Batch(sun_leaves('Gold leaf',('765519','93831b','b8941d','bf8617','ada72a','69721e'),.357))
    def leaf(origin,angle,length):
        forward=Vector((cos(angle),rng.uniform(-.7,.7),sin(angle))).normalized()
        across=Vector((-sin(angle),0,cos(angle)))
        turn=rng.uniform(-1.249,1.671)
        across=across*cos(turn)+forward.cross(across)*sin(turn)
        normal=forward.cross(across)
        curve=rng.uniform(-.13,.21)
        hue=rng.choice([0,1,1,2,3,3,4,5])
        stem=origin+forward*length*.167
        tree.tube(origin,stem,.009,'Bark',.006,4)
        old=None
        for t,w in [(0,0),(.136,.223),(.323,.314),(.468,.284),(.549,.292),
                    (.819,.136),(.84,.14),(1,0)]:
            mid=stem+length*(forward*t+sin(pi*t)*(normal*.146+across*curve)+up*(t*(1-t)*.42))
            points=[xyz(*(mid+length*w*(across*u-normal*.42*abs(u)))) for u in (-1,0,1)]
            if old:
                a,b,c=old
                d,e,f=points
                if not w:
                    greens.face([a,b,e],hue)
                    greens.face([b,c,e],hue)
                elif t==.136:
                    greens.face([a,e,d],hue)
                    greens.face([a,f,e],hue)
                else:
                    greens.face([a,b,e,d],hue)
                    greens.face([b,c,f,e],hue)
            old=points
    def point(x,y,d):
        return Vector((x,d,3.76+(y-d*Q)/P))
    trunk=[Vector((-25.781,-92.64,1.931)),point(-25.53,3.71,-90.4),point(-22.69,10.21,-83.09),
           point(-21.704,16.889,-77.663),point(-15.637,20.828,-78.84),point(-13.68,22.828,-78.664)]
    # Carry the leaf clusters on a few unevenly spaced forks. Secondary growth
    # starts along each parent, with a bend away from the trunk before it droops.
    twig_rng=Random(9362)
    def limb_to(a,b,r,s,curve):
        points=[a.lerp(b,t)+curve*(4*t*(1-t)) for t in (0,.217,.473,.695,.858,1)]
        tree.limb(points,r,s)
        return points

    for i,(a,b) in enumerate(zip(trunk,trunk[1:])):
        limb_to(a,b,.563-i*.087,.476-i*.087,Vector((.061,.28,(-1)**i*.255)))
    def arm(a,x,y,d,r,s,bend):
        return limb_to(a,point(x,y,d),r,s,Vector(bend))

    arch=arm(trunk[3],-16.36,15.65,-77.68,.264,.113,(.12,-.28,.46))
    low=arm(arch[1],-19.54,11.59,-78.91,.163,.079,(.47,.58,.25))
    mid=arm(trunk[4],-11.46,17.64,-77.73,.201,.095,(.45,-.57,.16))
    upper=arm(trunk[5],-8.56,21.24,-78.49,.173,.079,(-.07,.38,.26))
    for i,(a,x,y,d) in enumerate([
            (arch[3],-16.48,13.812,-77.62),(mid[3],-12.475,14.699,-77.42),
            (mid[5],-9.816,14.783,-78.605),(mid[5],-8.038,15.653,-79.353),
            (mid[2],-11.462,18.844,-79.412),(upper[2],-9.638,19.658,-79.71),
            (upper[4],-6.847,16.332,-78.045),(upper[5],-7.12,19.683,-79.713),
            (upper[5],-5.774,20.929,-78.914),(upper[1],-9.327,22.518,-77.231),
            (low[4],-17.715,9.153,-78.724),(low[5],-18.982,8.332,-78.581),
            (arch[5],-15.63,14.118,-77.31),(arch[5],-13.876,13.648,-77.124),
            (mid[4],-8.573,14.596,-78.061),(upper[4],-5.271,19.047,-77.339),
            (low[5],-20.313,7.441,-78.251)]):
        b=point(x,y,d)
        curve=Vector((twig_rng.uniform(-.59,.43),sin(i*2.41)*.589,twig_rng.uniform(.19,.731)))
        shoot=limb_to(a,b,twig_rng.uniform(.068,.091),.016,curve)
        for j in range(7):
            m=j//2+2
            fork=shoot[m] if m==5 else shoot[m].lerp(shoot[m+1],.49*(j%2))
            tip=fork+Vector((.173+.76*cos(j*2.37+i),rng.uniform(-.72,.86),rng.uniform(-.82,.83)))
            tree.tube(fork,tip,.022,'Bark',.009,5)
            for k in range(7):
                launch=fork.lerp(tip,rng.uniform(.338,1))
                angle=rng.uniform(-2.969,.839)
                leaf(launch,angle,rng.uniform(.393,.905))
    for a,angle in [(arch[2],-.52),(low[2],-2.21),(mid[1],.19),(upper[1],-.91)]:
        tip=a+Vector((1.32*cos(angle),-.32,1.42*sin(angle)))
        tree.tube(a,tip,.051,'Bark',.016,7)
        for j in range(13):
            leaf(a.lerp(tip,.48+.04*j),angle+(-1)**j*rng.uniform(.3,1.37),rng.uniform(.49,.85))
    tree.draw('Linden bough',0,0,0)
    greens.flush('Sidelit leaves')['breeze'] = .44


def zurich():
    alps()
    backdrop=set(sc.objects)
    group('12  •  Limmat and Zürichsee')
    water(waterline)
    nt=material('Fjord').node_tree
    nt.nodes['Principled BSDF'].inputs['Metallic'].default_value=.464
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.092
    nt.nodes['Bump'].inputs['Distance'].default_value=.061
    nt.nodes['Color Ramp'].color_ramp.elements[0].color=color('115869')
    nt.nodes['Color Ramp'].color_ramp.elements[1].color=color('3399a1')
    lakefront()
    sailboat()
    banks()
    river_bridge()
    upstream()
    grossmunster()
    fraumunster()
    old_town()
    promenade()
    terraces()
    leaves.flush('Chestnut canopy')['breeze'] = .35
    close_quay()
    framing_bough()
    reflected_sun()
    # Set the whole city further down the sight line. This leaves space for
    # the handrail to pass below the frame without crossing the camera plane.
    for ob in sc.objects:
        if ob not in backdrop:
            ob.location+=xyz(0,26.8,-26.8*Q/P)


zurich()

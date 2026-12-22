"""Zürich. West light on the Grossmünster, the blue lake and the Limmat.

The two riverbanks, bridges and lake are modelled in metres from the waterline.
The Alpine ridges line up with the far shore across the full view.
"""
from math import asin, atan2, cos, hypot, pi, sin, sqrt
from random import Random
from mathutils.noise import noise
from hillside import aim_camera, color, foliage, key, moments, pitch

# Look over the whole stretch of river between the bridge and the churches.
# Place the reference plane on the church terraces. The snow line and the
# skyline share this plane, so pulling back preserves their relative height.
sightline=258
aim_x,aim_d,aim_z=.82,-7.65,3.65
view_cos,view_sin=cos(pitch),sin(pitch)
eye_d=aim_d-sightline*view_cos
eye_z=aim_z+sightline*view_sin
aim_camera(xyz(aim_x,eye_d,eye_z),pitch*180/pi,382)
shore_d=29.35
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
surface('Quay limestone','d4c6b0',.72,texture=('958977',(2.8,2.8,6.1),.012))['bake_density']=1.18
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
    x,d,z,rot=-5.283,-9.54,.996,-.462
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
    nave(-10.843,-7.483,.987,8.757,3.282,4.107,1.291,6,-.086,True)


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
    x,d,z,rot=7.487,-6.71,1.21,.254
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
    nave(6.211,-8.496,.397,3.612,2.736,2.896,1.171,3,rot)
    # The short cross-arm projects from the church toward the square.
    group('09  •  Abbey transept')
    x,d,z=7.037,-9.747,.396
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
    peaks=[(-50,6.18),(-47.2,6.91),(-44.7,5.96),(-42.9,6.46),(-40,7.1),(-38.7,6.54),
        (-36.2,7.28),(-33.3,5.86),(-31.6,6.48),(-29.8,6.29),(-28.5,7.11),(-26.6,6.3),
        (-25,7.04),(-22.41,6.02),(-21.35,6.61),(-20,6.93),(-17.92,6.23),(-16.31,7.21),(-14.91,6.63),(-13.7,6.91),
        (-11.7,6.14),(-10.58,6.67),(-9.15,7.26),(-7.84,6.42),(-6.44,6.05),
        (-5.82,6.47),(-4.49,5.91),(-3.26,6.44),(-2.37,6.16),(-1.31,6.6),(-.43,6.82),
        (.539,7.26),(1.07,7.04),(1.57,6.46),(2.44,6.76),(3.27,7.157),(3.61,6.81),
        (4.27,6.5),(5.21,6.81),(6.274,6.37),(7.07,6.523),(8.425,6.02),(9.48,6.23),
        (10.43,6.974),(11.17,6.43),(12.47,6.04),(13.728,6.7),(14.13,6.83),
        (15.62,6.21),(17.44,6.62),(19,5.73),(20.91,6.84),(21.86,6.33),(25,6.81),
        (26.2,6.03),(27.5,6.52),(28.7,6.28),(31,7.43),(31.8,6.97),(34.4,6.34),
        (36.6,6.49),(39.2,5.91),(41.3,7.06),(44.1,6.2),(46.4,6.93),(48.4,6.14),(50,6.46)]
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
            base=1.25 if layer==2 else 2.16
            return (1-t)*(shape+sharp/(1+layer)+woodland)+base*t+.257*sin(pi*t)*fold
        # Extend the skyline to either side, preserving every sample of the
        # central ridge and its snow line in the reference camera.
        flank=count//2
        for i in range(-flank,count+flank+1):
            x=(i/count-.5)*48.4
            for j in range(rows+1):
                t=j/rows
                y=height(x,t)
                dx=(crest(x+.147,layer)-crest(x-.147,layer))/.294
                u=x+t*(.34*sin(1.03*x+layer)+.21)
                d=depth-reach*t+.29*sin(.87*x+t*3.4)
                # Project from the high eye through the profile, retaining
                # the actual depth and folds of all three mountain faces.
                scale=(d-eye_d)/(sightline*view_cos-y*view_sin)
                vs.append(xyz(aim_x+u*scale,d,eye_z+(y*view_cos-sightline*view_sin)*scale))
                if i>-flank and j:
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
        return .012+max(0,d-shore_d-.16)*(.083+.038*sin(2.74*x)+.041*cos(1.15*x))
    shore_width=48
    for i in range(674):
        x=rng.uniform(-shore_width,shore_width)
        d=shore_d+rng.uniform(.18,2.83)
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
    for i in range(2682):
        x=rng.uniform(-shore_width,shore_width)
        d=shore_d+rng.uniform(0,3.06)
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
    xs=[k*.1 for k in range(-480,481)]
    n=len(xs)
    vs=[(x,d,ground(x,d)-.024) for d in (shore_d-.04,shore_d+.91,shore_d+2.23,shore_d+3.15)
        for x in xs]
    fs=[(i,i+1,i+n+1,i+n) for i in range(n*3) if i%n<n-1]
    b.add(vs,fs,trees[0])
    b.draw('Lakeside villas',0,0,0)


def sailboat():
    group('10  •  White sail')
    x,d=2.56,16.46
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
bridge_x,bridge_d,bridge_rot=-4.238,-33.45,.24
quay_top=1.451
quay_angle=atan2(35.756,40.512)
landing=local(-3.488,-35.817,0,quay_angle,-6.16,0)


def bridge_pos(u,v,z):
    return local(bridge_x,bridge_d,z,bridge_rot,u,v)


def river_launch():
    """Low glazed launch tied up below the Rathausquai."""
    group('10  •  Limmat landing')
    blue='Lake blue'
    glass='Cabin glass'
    surface(blue,'236aaa',.38,.26,('103976',(3,3,7),.006))
    surface(glass,'94b8c2',.21,.47,('334a5a',(3,3,4),.004),glow=.526)
    dock=city_parts()
    # The quay, high landing, steps and low landing all use one datum.
    tread=.204
    step=(quay_top+.021-.314)/12
    dock.block(-5.97,-.427,quay_top-.055,.88,1.187,.152,'Old flagstones')
    for x in (-6.267,-5.711):
        dock.tube((x,-.192,.643),(x,-.889,quay_top-.082),.069,'iron',n=6)
    for j in range(12):
        x=-5.53+tread*(j+.5)
        z=quay_top+.021-(1+j)*step
        dock.block(x,-.634,z/2-.022,tread+.004,.773,z+.044,'River wall')
        dock.block(x,-.634,z-.017,tread+.009,.811,.034,'Fine ashlar')
    dock.block(-.018,-.654,.238,6.142,.763,.101,'Walnut')
    for j in range(36):
        dock.block(-3.09+(j+.5)*.171,-.654,.293,.165,.784,.042,'timber')
    for x in (-2.97,-1.47,.031,1.537,2.966):
        dock.vertical(x,-.992,-.294,.441,.067,'Walnut',n=9)
        dock.vertical(x,-.992,.414,.451,.081,'iron',n=9)
    for v in (-1.005,-.268):
        for j in range(5):
            x=-5.53+3*j*tread
            z=quay_top+.021-3*j*step
            dock.vertical(x,v,z-.118,z+.409,.019,'iron',n=6)
        dock.tube((-5.53,v,quay_top+.43),(-5.53+12*tread,v,.723),.024,'Walnut')
    for x in (-6.39,-5.53):
        dock.vertical(x,-1.005,quay_top,quay_top+.43,.022,'iron',n=7)
    dock.tube((-6.39,-1.005,quay_top+.43),(-6.39,.298,quay_top+.607),.026,'iron')
    dock.tube((-6.39,-1.005,quay_top+.43),(-5.53,-1.005,quay_top+.43),.026,'Walnut')
    dock.tube((-5.53,-.268,quay_top+.43),(-5.53,.298,quay_top+.607),.026,'iron')
    dock.draw('Schifflände • steps and landing',*landing,quay_angle)

    p=city_parts()
    mooring=-1.751
    # The sheer rises at both ends. Follow it with the rubbing strake
    # and paint stripe, from the round transom to the fine bow.
    frames=[(-2.866,.197,.06),(-2.718,.447,.032),(-2.361,.573,.018),
            (-1.784,.612,0),(1.524,.612,0),(2.21,.543,.043),
            (2.653,.362,.089),(2.93,.155,.137),(3.069,0,.171)]
    plan=[(x,-v,z) for x,v,z in frames]+frames[-2::-1]
    rings=[(-.187,.646,'iron'),(.031,.906,blue),(.203,.967,blue),
           (.284,.991,'joinery'),(.314,1.,'iron'),(.362,1.,'joinery')]
    rows=[[(x*(.96+.04*s),v*s,z+t) for x,v,t in plan] for z,s,_ in rings]
    n=len(plan)
    for a,b,(_,_,mat) in zip(rows,rows[1:],rings[1:]):
        p.add(a+b,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],mat)
    p.add(rows[-1],[tuple(range(n))],'Walnut')
    p.add(rows[0],[tuple(reversed(range(n)))],'iron')
    # A shallow barrel vault keeps the wheelhouse and glazed saloon
    # below the crown of the stone arches.
    p.block(-.097,0,.401,4.313,.967,.106,'joinery')
    p.block(-.112,0,.469,4.219,.978,.062,blue)
    p.block(-.112,0,.639,4.181,.929,.307,glass)
    for s in (-1,1):
        for j in range(11):
            x=-2.202+j*.418
            p.block(x,s*.468,.636,.039,.037,.346,'joinery')
        p.block(-.112,s*.472,.787,4.246,.039,.051,'joinery')
        for y in (-.682,-.278,.278,.682):
            x=s*2.381
            p.vertical(x,.473*y,.372,.529,.018,'bronze',n=6)
        p.tube((s*2.381,-.329,.531),(s*2.381,.329,.531),.019,'bronze')
        p.tube((s*2.381,.322,.471),(s*2.96,-mooring-.992,.432),.016,'Canvas')
    for j in range(8):
        a=-.493+.986*j/8
        b=a+.986/8
        p.add([(x,v,.917-.514*v*v) for v in (a,b) for x in (-2.238,2.014)],
              [(0,1,3,2)],'joinery' if j in (0,7) else glass)
    for j in range(11):
        x=-2.202+j*.418
        for i in range(8):
            a,b=(i-4)*.12325,(i-3)*.12325
            p.tube((x,a,.919-.514*a*a),(x,b,.919-.514*b*b),.014,'joinery',n=5)
    for x in (-1.774,.7,1.791):
        p.tube((x,-.477,.462),(x,-.617,.187),.012,'Canvas',n=5)
        p.vertical(x,-.621,.107,.301,.051,'Canvas',n=8)
    p.block(1.364,0,.933,.396,.316,.073,blue)
    p.vertical(1.457,0,.966,1.053,.046,'Clock lamp',n=8)
    p.vertical(-2.539,0,.371,.999,.013,'bronze',n=6)
    center=local(*landing,quay_angle,0,mooring)
    p.draw('Limmat • moored launch',*center,quay_angle)
    # The first vertex of the square ensign stays fixed to the staff.
    flag=city_parts()
    for i in range(7):
        for j in range(7):
            def at(u,v):
                return (-2.539-u*.047,.018*sin(.94*u),.969-v*.047-.007*u)
            cross=i==3 and 0<j<6 or j==3 and 0<i<6
            flag.add([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],[(0,1,2,3)],
                     'Canvas' if cross else 'Wine red')
    flag.draw('Limmat • ensign',*center,quay_angle)['breeze']=1.


def lantern(x,d,z,h,rot=0,brightness=31):
    body=city_lamp(x,d,z,h,power=0,rot=rot)
    body.visible_shadow=False
    lamp('Quay light',xyz(x,d,z+.821*h),h*h*brightness,h*.076,'ffab43')


def reflected_sun():
    # Reflected sunlight reaches the shaded side of the Limmat in the evening.
    for origin,target,power,size in [
        ((-7.86,-42.33,10.48),(-5.58,-30.14,3.972),1864,8.1),
        ((-1.611,-31.45,12.316),(1.832,-23.14,5.448),1627,3.1)]:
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
    left=[(-44,-71.573),(-3.488,-35.817),(-3.146,-33.175),(1.621,-25.48),(2.35,-20.48),
          (1.42,-12.13),(-.86,-11.9)]
    right=[(44,-71.214),(12.89,-30.672),(9.36,-26.88),(6.44,-23.568),(5.673,-16.78),(5.82,-11.67)]
    quay_block('Rathausquai',left+[(-44,-11.9)],quay_top)
    quay_block('Stadthausquai',list(reversed(right))+[(44,-11.67)],quay_top)
    for edge in (left,right):
        for (x,d),(u,v) in zip(edge,edge[1:]):
            city_quay(x,d,u,v,quay_top+.021,quay_top+.212,.456,'Quay limestone')
    upper_left=[(-44,-11.96),(-.826,-11.96),(-.793,9.12),(-48,14.3)]
    upper_right=[(5.78,-11.71),(44,-11.71),(48,18),(3.635,11.01),(3.022,2.39),
                 (3.075,-5.97),(4.157,-10.56)]
    quay_block('Grossmünster terrace',upper_left,.996)
    quay_block('Abbey square',upper_right,.414)
    city_quay(-.846,-11.95,-.846,9.14,1.008,1.37,.31)
    city_quay(*upper_left[2],*upper_left[3],1.008,1.37,.31)
    for (x,d),(u,v) in zip(upper_right[2:],upper_right[3:]+upper_right[:1]):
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
    steps.draw('Abbey steps',2.94,0,.414,0,.005)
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
    # Land the end piers on the masonry returns. All four vaults remain
    # open to the river even when viewed along the eastern approach.
    piers=[1.01,.728,.683,.678,.942]
    spans=[3.78,3.63,3.26,3.047]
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
        lantern(*bridge_pos(p,-depth,h+.732),2.032,bridge_rot,66)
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
            # Hook two brackets to the actual balusters. Keep the trough
            # horizontal above the curving deck and clear of the ironwork.
            z=top(a)+.142
            for side in (-1,1):
                j=round((f+side*.291/(q-p))*n)
                u=p+(q-p)*j/n
                detail.block(u,-depth-.177,z-.023,.052,.418,.051,'iron')
                detail.block(u,-depth-.026,z+.064,.052,.069,.217,'iron')
            flowers(*bridge_pos(a,-depth-.249,z),.884,.396,.211,'bottle',bridge_rot)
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
    # The row turns the corner onto the upper quay before reaching the steeples.
    rot=.218
    start=-41.93
    for end,h,m,shutters,shop in [
        (-38.28,6.191,'Guild red','River green','arcade'),(-34.51,6.928,'rose',False,'canvas'),
        (-30.94,6.482,'white','Duck egg','arcade'),(-27.46,6.038,'ochre',False,'canvas'),
        (-23.739,6.871,'cream','River green','arcade'),
        (-20.48,6.592,'Guild red',False,'canvas'),(-17.13,5.88,'ochre','River green','arcade'),
        (-13.82,6.72,'rose','Duck egg','canvas'),
        (-10.113,6.28,'white','River green','arcade'),(-6.42,6.499,'cream','Duck egg','canvas'),
        (-3.323,6.034,'Guild red',False,'arcade')]:
        u=.5*(start+end)
        d=-31.48+(u+3.323)*sin(rot)/cos(rot)
        group('09  •  Merchants’ houses')
        guild_house(u,d,quay_top,(end-start)/cos(rot)-.337,h,rot,m,shutters,shop)
        start=end
    for i,(u,d,w,h,m,sh) in enumerate([(-2.664,-28.44,3.455,5.834,'white','River green'),
        (-1.282,-25.16,3.52,5.519,'rose','Duck egg'),(.066,-21.89,3.336,5.674,'cream',False)]):
        group('09  •  Promenade')
        # Set the short return back from the corner of the long terrace.
        # There is room for the café tables between it and the river rail.
        guild_house(u-1.024,d+1.539,quay_top,w-.287,h,1.174,m,sh,'canvas',depth=2.86)
    group('12  •  City above the Limmat')
    rng=Random(3213)
    for i in range(-2,10):
        x=-18.31+i*1.88
        city_house(x,-13.83,quay_top,1.643,2.217,rng.uniform(2.83,3.91),
            rng.choice(['sandstone','ochre','cream','rose','white','sage']),
            rng.choice(['hip','gable']),.044,roof_mat='slate',roof_h=.903,detail=1,floors=3,bays=3)
    # Houses facing the abbey square.
    for i in range(8):
        x=8.67+1.847*i
        city_house(x,-2.386+i*.063,.414,1.624,2.126,rng.uniform(2.99,3.719),
            rng.choice(['cream','rose','white','sage']),rng.choice(['hip','gable']),
            -.089,roof_mat='slate',roof_h=.718,detail=1,floors=4,bays=3)
    for x,d,w,h,m in [(9.38,-14.99,2.165,3.061,'cream'),(11.351,-16.09,2.21,3.644,'white'),
                     (13.443,-17.34,2.35,3.214,'ochre'),(15.864,-18.71,2.812,3.987,'rose'),
                     (18.315,-20,2.418,4.289,'cream'),(20.71,-21.41,2.884,3.747,'white'),
                     (23.002,-22.61,2.386,4.079,'ochre'),(25.33,-23.91,2.83,4.397,'white'),
                     (27.74,-25.26,2.61,3.819,'sage'),(30.15,-26.61,2.81,3.992,'rose'),
                     (32.73,-28.05,2.97,4.612,'cream'),(35.37,-29.53,2.98,4.03,'white'),
                     (37.91,-30.95,2.74,3.895,'ochre'),(40.12,-32.19,2.2,4.06,'cream')]:
        city_house(x,d,quay_top,w-.289,2.174,h,m,'gable',-.51,floors=3,bays=3,
                   roof_mat='redtile' if m=='white' else 'slate',roof_h=.782,
                   detail=1,dormers=True,shutters='River green')
    # Smaller houses nest behind the merchants' shops along the lake.
    for side in (-1,1):
        for i in range(10):
            x=side*(24.115+i*2.086)
            d,z=(-13.83,quay_top) if side<0 else (-2.154,.414)
            city_house(x,d,z,1.858,2.153,rng.uniform(3.17,4.21),
                rng.choice(['rose','white','cream','ochre','sage']),rng.choice(['hip','gable']),
                -.061*side,roof_mat='slate' if i%5 else 'redtile',roof_h=.92,
                detail=1,floors=3,bays=3)

    # A second bend in the Stadthausquai leaves a small square between
    # the bridge and the shallow arcades facing the water.
    run=0
    for w,h,m,shutters,shop in [
        (3.67,5.41,'cream','River green','arcade'),(3.84,5.85,'Guild red',False,'canvas'),
        (3.51,5.93,'white','Duck egg','canvas'),(3.88,6.17,'ochre',False,'arcade'),
        (3.54,5.68,'cream','River green','canvas'),(3.66,5.82,'rose',False,'arcade')]:
        x,d,z=local(23.291,-35.234,quay_top,-.906,run+w/2,0)
        group('09  •  Quayside arcades')
        guild_house(x,d,z,w-.312,h,-.906,m,shutters,shop)
        run+=w


def courtyards():
    # The back streets show between the pitched roofs from above. Keep
    # the low workshops below the public fronts and leave passages between
    # blocks for the lanes running from the market towards the lake.
    group('12  •  Courtyards')
    rng=Random(6072)
    for x,d,z,angle,length,count,depth,h in [
        (-41.31,-29.97,quay_top,.117,31.28,9,3.68,3.76),
        (-41.24,-19.56,quay_top,.036,34.44,10,3.31,3.54),
        (-42.1,-5.15,.996,.08,23.85,7,3.38,2.87),
        (-42.5,4.06,.996,-.081,24.24,8,2.73,2.11),
        (15.24,4.14,.414,.085,27.12,9,2.8,1.99),
        (18.46,-7.91,.414,-.065,23.67,7,2.97,2.74),
        (21.6,-15.36,quay_top,-.159,20.44,6,3.37,2.84),
        (31.14,-22.6,quay_top,-.38,11.48,4,2.51,3.21)]:
        ends=[0]+[length*i/count+rng.uniform(-.31,.31) for i in range(1,count)]+[length]
        for i,(a,b) in enumerate(zip(ends,ends[1:])):
            u,v,_=local(x,d,z,angle,(a+b)*.5,0)
            w=b-a-(1.086 if i%5==3 else .371)
            city_house(u,v,z,w,depth,h+rng.uniform(-.36,.36),
                       rng.choice(['white','sandstone','cream','ochre','rose']),
                       rng.choice(['hip','gable']),angle,detail=0,bays=3,floors=2,
                       roof_mat='slate' if rng.random()>.184 else 'redtile',roof_h=depth*.254)

    # Clipped hedging and pale walks inside the two cloister gardens.
    for x,d,z,w,depth,rot in [(-10.36,2.31,.996,10.63,6.81,-.086),
                              (9.57,5.27,.414,7.94,7.164,.014)]:
        b=city_parts()
        b.block(0,0,.029,w,depth,.058,'Old flagstones')
        for i in (-1,1):
            for j in (-1,1):
                u,v=i*w*.25,j*depth*.25
                width,h=w*.5-.764,depth*.5-.764
                b.block(u,v,.066,width,h,.04,'7d944a')
                for k in (-1,1):
                    b.block(u+k*width/2,v,.242,.141,h,.331,'48592d')
                    b.block(u,v+k*h/2,.242,width,.141,.331,'48592d')
        b.draw('Cloister gardens',x,d,z,rot)


def terraces():
    group('10  •  Riverside terraces')
    for x,d,rot,size in [(-31.143,-43.103,.187,1.103),(-26.422,-42.207,.201,.966),
                         (-19.689,-40.726,.197,1.038),(-16.137,-39.581,.254,1.064),
                         (12.418,-20.678,-.517,.847),(15.784,-23.44,-.527,.933),
                         (18.533,-25.016,-.518,1.004),(22.022,-37.909,-.912,.958),
                         (24.695,-41.183,-.844,1.045)]:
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
    for x,d,rot in [(-29.49,-56.66,.691),(-24.897,-52.546,.731),
                    (-15.326,-43.783,.691),(-11.181,-40.073,.619),
                    (11.857,-27.356,-.821),(15.553,-31.531,-.796),(18.711,-35.344,-.794),
                    (24.314,-43.541,-.917),(27.858,-48.121,-.912)]:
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
    for x,d,z,h,spread in [(.374,-25.74,quay_top,5.27,.981),(2.15,-20.627,1.483,3.46,1.017),
                           (4.431,-21.798,1.483,4.37,.964),(6.914,-22.631,quay_top,3.32,.931)]:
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
    for x,d,h in [(-34.436,-53.66,4.426),(-30.291,-49.903,5.269),(-25.893,-47.552,5.841),
                  (-21.08,-45.818,4.22),(-17.93,-40.097,4.49),(-14.19,-38.13,4.013),(-11.3,-36.898,4.228),
                  (1.154,-16.477,3.35),
                  (7.21,-15.887,2.51),(9.56,-18.697,3.92),(11.816,-22.08,3.557),
                  (14.16,-26.76,3.73),(17.73,-29.06,4.139),(20.572,-30.848,4.426),
                  (22.863,-34.721,4.098),(26.475,-44.993,4.602),(30.637,-50.482,4.566)]:
        city_tree(x,d,quay_top,h,1.125,True)
    for x,d,h in [(3.63,-4.92,2.47),(9.21,-7.09,3.15),(11.72,-7.811,4.006),
                  (13.65,-6.52,5.03),(-1.542,-7.54,2.15),(-15.98,-6.39,3.81),
                  (-16.49,4.41,2.18),(-4.13,2.33,2.09),(5.02,3.41,2.15),(14.23,6.61,2.29)]:
        city_tree(x,d,.414 if x>0 else .996,h,1.247)
    for x,d in [(-31.67,-59.84),(-26.187,-54.62),(-20.993,-50.342),
                (-17.3,-45.78),(-12.445,-42.398),(-8.215,-38.81),
                (-5.625,-36.839),(-.694,-28.331),(-2.156,-31.002),
                (8.242,-18.31),(11.92,-25.796),(15.38,-29.892),
                (16.45,-34.279),(19.411,-38.481),(21.61,-41.765),
                (25.477,-46.163),(29.752,-51.816),(33.892,-57.126)]:
        lantern(x,d,quay_top,2.228)
    for x,d in [(3.904,-7.536),(8.906,-5.89),(10.927,-6.09),(-1.144,-7.72)]:
        lantern(x,d,.414 if x>0 else .996,1.725)
    a,b=(local(*landing,quay_angle,x,.298)[:2] for x in (-6.39,-5.53))
    city_rail(-43.1,-70.49,*a,quay_top,.588)
    city_rail(*b,-4.756,-36.528,quay_top,.588)
    city_rail(-4.756,-36.528,-3.64,-35.698,quay_top,.588)
    city_rail(-3.64,-35.698,-3.47,-34.734,quay_top,.588)
    city_rail(13.318,-31.075,43.19,-69.83,quay_top,.639,style='picket')
    city_rail(-2.612,-32.119,1.559,-25.48,quay_top,.571,style='picket')
    city_rail(1.559,-25.48,1.799,-23.77,quay_top,.562)
    city_rail(11.035,-28.33,6.44,-23.568,quay_top,.452,style='picket')
    city_rail(5.998,-19.94,5.729,-16.78,quay_top,.458)
    city_rail(3.267,-6.003,4.334,-10.425,.414,.422)
    city_rail(4.334,-10.425,5.578,-11.294,.414,.422)
    for x,d,h in [(-18.382,-41.081,2.278),(13.913,-27.423,2.259),
                  (10.464,-26.912,2.158),(8.973,-24.918,2.044)]:
        lantern(x,d,quay_top,h)

surface('Cut granite','b6a993',.691,texture=('877967',(4,3,7),.037))
surface('Rose limestone','c0ab97',.676,texture=('938375',(4,3,6),.033))
surface('Lake granite','a49f91',.711,texture=('77766d',(4,3,4),.023))


def hydrangeas(x,d,z,rot,scale):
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
    trough.draw('Sandstone flower trough',x,d,z,rot,.039).scale=(scale,)*3
    z+=.295*scale
    origin=xyz(x,d,z)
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
        p=xyz(*local(0,0,0,rot,*stem))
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
        p=xyz(*local(0,0,0,rot,*stem))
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
    stems.draw('Hydrangea stems',x,d,z,rot).scale=(scale,)*3
    for batch,name in [(greens,'Hydrangea leaves'),(petals,'Hydrangea flowers')]:
        ob=batch.flush(name)
        ob.location=origin
        ob.scale=(scale,)*3
        ob['breeze']=.41


def zurich():
    alps()
    group('12  •  Limmat and Zürichsee')
    water(waterline,near=-136,far=shore_d+.07,setback=112)
    nt=material('Fjord').node_tree
    nt.nodes['Principled BSDF'].inputs['Metallic'].default_value=.464
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.092
    nt.nodes['Bump'].inputs['Distance'].default_value=.061
    nt.nodes['Color Ramp'].color_ramp.elements[0].color=color('115869')
    nt.nodes['Color Ramp'].color_ramp.elements[1].color=color('3399a1')
    lakefront()
    sailboat()
    banks()
    river_launch()
    river_bridge()
    upstream()
    grossmunster()
    fraumunster()
    old_town()
    courtyards()
    promenade()
    terraces()
    leaves.flush('Chestnut canopy')['breeze'] = .35
    # A single planter beside the seats, in the same scale as the other quay features.
    hydrangeas(-9.494,-40.107,quay_top,.69,.238)
    reflected_sun()


zurich()

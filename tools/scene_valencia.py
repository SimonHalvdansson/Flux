"""València. The Hemisfèric reflected in a pool in the old Turia riverbed.

u follows the long axis of the eye and v crosses the park. The town and the
opera stage have their own scale in the distance.

The horizon is that of the north-west, with the cathedral's Micalet straight
behind the eye: the old town, the gardens in the bed of the Turia, the blocks
of the Eixample, the teeth of the Serra Calderona and Javalambre far inland.
"""
from math import hypot, radians
from random import Random
import numpy as np
from civic import arch, archivolt, frieze, lathe, rings, strollers
from city_districts import District
from hillside import aim_camera, color, foliage, key, moments

pitch = 11.5
sight = radians(pitch)
distance = focus*1.113
eye_d, eye_z = -distance*cos(sight), 2.2+distance*sin(sight)
aim_camera(xyz(0,eye_d,eye_z),pitch,480)
import backdrop as bd
axis = radians(8.41)
pool_z = 0.
promenade = .117


def rotate(x,y,a,u,v):
    return x+cos(a)*u-sin(a)*v, y+sin(a)*u+cos(a)*v


def turia(u,v):
    return rotate(-.381,.12,axis,u,v)


def place(b,name,u=0,v=0,z=0,a=0,*,smooth=False):
    ob = b.draw(name,*turia(u,v),z,axis+a)
    if smooth:
        faces = ob.data.polygons
        faces.foreach_set('use_smooth',[True]*len(faces))
    return ob


def panel(b,points,finish):
    b.add(points,[tuple(range(len(points)))],finish)


def patch(b,n,k,point,finish,*,reverse=False):
    verts = [point(i/n,j/k) for i in range(n+1) for j in range(k+1)]
    faces = []
    for i in range(n):
        for j in range(k):
            p = i*(k+1)+j
            face = (p,p+k+1,p+k+2,p+1)
            faces.append(face[::-1] if reverse else face)
    b.add(verts,faces,finish)


def tube(b,path,radius,m,n=6):
    """A continuous section around a polyline in space."""
    path = [Vector(p) for p in path]
    normal = (path[1]-path[0]).normalized().orthogonal().normalized()
    rows = []
    for i,c in enumerate(path):
        direction = path[min(i+1,len(path)-1)]-path[max(i-1,0)]
        tangent = direction.normalized()
        lateral = tangent.cross(normal).normalized()
        normal = lateral.cross(tangent)
        rows.append([c+radius*(normal*cos(j*pi*2/n)+lateral*sin(j*pi*2/n))
                     for j in range(n)])
    rings(b,rows,m)


def wash(name,source,target,power,size,tint='ffbe69'):
    def world(p):
        return xyz(*turia(*p[:2]),p[2])
    ob = lamp(name,world(source),power,size,tint,world(target))
    for frame,phase in moments:
        dim = dict(dawn=.446,day=.012,evening=.263,dusk=.851,night=1.)
        key(ob.data,'energy',dim[phase]*power,frame)


ceramic = 'Trencadís'
milk = 'White concrete'
rim = 'Ivory rib'
frame = 'White enamel'
weld = 'Standing seam'
dark = 'Satin aluminium'
glass = 'Low iron glass'
gold = 'Honeyed light'
surface(ceramic,'f7f8fe',.47,.04,('ced6e2',(17,18,22),.002))
surface(milk,'fcf8e9',.65,texture=('d8d5cd',(8,8,8),.005))
surface(rim,'fffcf6',.58,.08,('e1e3e8',(12,11,8),.004))
surface(frame,'efede0',.34,.26,('b9c4cf',(8,6,7),.004))
surface(weld,'9ba8b7',.51,.22)
surface(dark,'465863',.49,.37)
surface(gold,'ffb431',.39,glow=4.611)
surface('Wall light','ffdc89',.37,glow=6.144)
surface('Iris','7eacb4',.38,.14,('548590',(13,14,11),.004))
surface('Iris key','9ec1c3',.48,.25)
surface('Skylight','67a4af',.24,.29,('39717e',(4,3,6),.002))
surface('Parquet','c98944',.58,texture=('98522d',(1,11,9),.007))
surface('Oak wall','b67839',.63,texture=('7b4822',(18,11,1),.006))
glazing = material(glass).node_tree.nodes['Principled BSDF']
glazing.inputs['Base Color'].default_value = color('69b5bf')
glazing.inputs['Roughness'].default_value = .141

# The long roof and the glass shutters are cut from the same spindle.
# Revolving the circular meridian means the top of the arch is never flat.
reach = 8.847
rise = 4.653
radius = (reach*reach+rise*rise)/(2*rise)
lid = radians(33.83)
sill = .151


def envelope(x,theta,offset=0):
    r = sqrt(radius*radius-x*x)-radius+rise+offset
    return Vector((x,r*sin(theta),sill+r*cos(theta)))


def eyelid():
    b = city_parts()
    for t in (-1,1):
        def crown(u,v):
            x = (u*2-1)*reach
            y = envelope(x,pi/2).y
            return envelope(x,(v*2-1)*lid,.037 if t>0 else -.062*min(1.,y*4))
        patch(b,48,24,crown,ceramic if t>0 else milk,reverse=t<0)
    place(b,'Hemisfèric • shell',smooth=True)
    b = city_parts()
    for i in range(1,40):
        x = reach*(i/20-1)
        tube(b,[envelope(x,lid*(j/8-1),.039) for j in range(17)],.011,weld,4)
    for j in range(-4,5):
        tube(b,[envelope((i/20-1)*reach,lid*j/5,.04) for i in range(41)],.009,weld,4)
    # Seven long arches tie the white tripod at either end to its opposite.
    for j in range(-3,4):
        tube(b,[envelope((i/24-1)*reach,lid*j/3,-.129) for i in range(49)],
             .099,rim,8)
    for side in (-1,1):
        tube(b,[envelope((i/24-1)*reach,lid*side,.008) for i in range(49)],.111,rim,8)
        for j in range(20):
            x = (j-10)*.78
            b.tube(envelope(x,lid*side,-.144),envelope(x+.78,0,-.128),
                   .028,dark,n=5)
    place(b,'Hemisfèric • arches and panel joints')


def shutter(t,k,side,offset=0):
    # A very slight splay from the cill to the upper arch.
    x = (7.318+.401*k)*t
    return envelope(x,side*(pi/2-(pi/2-lid)*k),offset)


def glass_doors(side):
    b = city_parts()
    fixed = .514
    for l,h,offset in ((0.,fixed,0.),(fixed,1.,.013)):
        patch(b,36,5,lambda t,k:shutter(t*2-1,l+k*(h-l),side,offset),
              glass,reverse=side>0)
    # A second pane above the hinged gates catches the higher, cooler sky.
    patch(b,36,5,lambda t,k:shutter(t*2-1,fixed+k*(1.-fixed),side,-.051),
          glass,reverse=side>0)
    place(b,'Hemisfèric • curved glazing',smooth=True)
    b = city_parts()
    # The glazed gates meet the fixed strip of clerestories on a larger
    # tube. The lower hinges sit on the edge of the shallow pool.
    for k in range(11):
        t = k*fixed/5 if k<6 else fixed+(1-fixed)*(k-5)/5
        tube(b,[shutter(i/18-1,t,side,.019) for i in range(37)],
             .071 if k==5 else .057 if k==0 else .018,rim if k in (0,5) else weld,6)
    for i in range(37):
        t = i/18-1
        for l,h in ((0.,fixed),(fixed,1.)):
            posts = [shutter(t,l+(h-l)*j/5,side,.039) for j in range(6)]
            tube(b,posts,.046 if h==1 or i%2==0 else .021,frame,6)
            if h==1:
                tube(b,[shutter(t,l+(h-l)*j/5,side,-.089) for j in range(6)],
                     .034,weld,5)
            if i%2==0:
                # The adjoining sections share the central hinge pin.
                for k in ((l,h) if l==0. else (h,)):
                    b.tube(shutter(t,k,side,.13),shutter(t,k,side,-.111),.053,rim,n=6)
    for i in range(-17,18):
        a,c = (i-.5)/18,(i+.5)/18
        b.tube(shutter(a,fixed,side,-.073),shutter(c,1.,side,-.066),.014,dark,n=4)
    place(b,'Hemisfèric • movable screens')


def tripod(sign):
    # Three separate splayed legs, two following the junction with the glass.
    b = city_parts()
    for side in (-1,1):
        tube(b,[shutter(sign,j/12,side,.043) for j in range(13)],.131,milk,7)
        rows = []
        for i in range(13):
            t = i/12
            x = sign*(8.809-1.093*t)
            y = side*(.117+.817*sin(t*pi*.5))
            z = .115+.931*t+.087*t*t
            c = Vector((x,y,z))
            wide = Vector((.073*sign,.163*side,.011))
            normal = Vector((.223*sign,-.039*side,.163))*(.794+.176*t)
            rows.append([c-wide-normal,c+wide-normal,c+wide+normal,c-wide+normal])
        rings(b,rows,ceramic)
        tube(b,[envelope((7.423+j*.121)*sign,side*lid,-.047)
                for j in range(12)],.111,milk,8)
        top = envelope(7.271*sign,lid*side,-.182)
        b.tube((8.763*sign,.36*side,.144),top,.166,milk,.102,8)
        b.tube((7.227*sign,1.642*side,.154),top,.121,frame,.082,8)
        p = shutter(sign,.007,side)
        b.vertical(p.x,p.y,.074,.319,.216,milk,.161,12)
    b.block(sign*8.741,0,.239,.514,.753,.276,milk)
    place(b,'Hemisfèric • tripod')


def eye_plinth():
    b = city_parts()
    outline = []
    for side in (-1,1):
        for i in range(49):
            x = side*(i/24-1)*reach
            y = envelope(x,pi/2).y
            outline.append((x,-side*(y+.272)))
    def ring(z,f):
        return [(x*f,y*f,z) for x,y in outline]
    for l,h,f,g,m in [(-.366,.049,1.,1.,'Skylight'),(.039,.127,1.,1.011,milk),
                      (.122,.151,1.011,1.011,rim)]:
        rings(b,[ring(l,f),ring(h,g)],m)
    place(b,'Hemisfèric • waterline')


def auditorium():
    b = city_parts()
    w = 2.877

    def dome(a,t,r=w):
        return Vector((r*cos(a)*cos(t),r*sin(a)*cos(t),r*sin(t)-.091))

    patch(b,40,15,lambda a,t:dome(2*pi*a,t*1.569),'Iris')
    place(b,'Hemisfèric • planetarium',smooth=True)
    b = city_parts()
    for i in range(24):
        tube(b,[dome(i*pi/12,j*pi/32,w+.012) for j in range(17)],.014,'Iris key',5)
    for i in range(1,7):
        tube(b,[dome(j*pi/24,i*pi/14,w+.016) for j in range(49)],.013,'Iris key',5)
    for z,r,h,m in [(.146,3.079,.114,dark),(.248,3.023,.082,'Parquet'),
                    (.33,2.971,.061,gold),(.39,2.896,.049,frame)]:
        b.vertical(0,0,z,z+h,r,m,n=48)
    for side in (-1,1):
        # Warm timber galleries flank the cool sphere.
        x = side*4.558
        b.block(x,0,.513,2.971,1.934,.722,'Oak wall')
        b.block(x,0,.894,3.303,2.581,.129,'Parquet')
        b.block(x,0,.823,3.139,2.517,.04,gold)
        for j in range(6):
            u = x+(j-2.5)*.467
            b.block(u,0,.476,.343,1.993,.52,'honey' if j in (0,3) else 'curtain')
            b.vertical(u,-1.176,.139,.944,.044,frame,n=6)
            b.vertical(u,-1.025,.951,1.284,.013,frame,n=5)
            b.block(u,0,.958,.392,2.37,.021,'Oak wall')
        b.block(x,-1.031,1.276,2.884,.036,.046,frame)
        for j in range(4):
            u = side*(3.283+j*.681)
            top = envelope(u,0,-.151)
            p = (u,-.533,.965)
            b.tube(p,top,.089,rim,.039,7)
            b.tube(p,envelope(u,-lid,-.13),.083,rim,.06,7)
            # Suspend each pendant from the inner radius at this bay.
            r = envelope(u,0,-.062).z-sill
            ceiling = sill+sqrt(r*r-.731**2)
            b.vertical(u,-.731,1.764,ceiling+.017,.019,dark,n=5)
            b.vertical(u,-.731,ceiling-.048,ceiling+.024,.081,frame,n=8)
            b.vertical(u,-.731,1.686,1.793,.129,'Wall light',.046,10)
        lamp('Gallery',xyz(*turia(x,-1.543),1.387),7.87,.521,'ffb045')
    place(b,'Hemisfèric • galleries')
    wash('Dome washer',(0,-3.867,.233),(0,0,1.792),25.61,2.11,'a0dcea')


def hemisferic():
    group('09  •  Hemisfèric')
    eye_plinth()
    eyelid()
    for side in (-1,1):
        glass_doors(side)
        tripod(side)
    auditorium()
    wash('Water blue',(0,-6.214,1.109),(0,-3.793,2.737),57.424,3.64,'98e1ff')
    for side in (-1,1):
        wash('Blush',(side*5.773,-4.931,1.119),(side*5.647,-1.944,2.653),
             47.166,2.386,'ffcd93')
        wash('Shell gleam',(side*2.814,-2.291,6.741),(side*2.617,-.971,4.273),
             42.074,3.177,'b8e7ff')


limit = 15.197
back_edge = 8.698
surface('Promenade','f2dfc5',.71,texture=('c7beaf',(11,11,9),.005))
surface('Turia lawn','859942',.74,texture=('425f37',(2,2,3),.016))


def front(u):
    return -35.382+18.811*(abs(u/limit)**2.034)


def pool():
    group('10  •  Estany')
    # Much shorter, shallower ripples than the open harbour. The model
    # still uses the water pass and carries the live surface reflections.
    nt = material('Fjord').node_tree
    a,b = nt.nodes['Color Ramp'].color_ramp.elements
    a.color = color('378d9e')
    b.color = color('8ccacd')
    nt.nodes['Bump'].inputs['Distance'].default_value = .0034
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .037
    nt.nodes['Principled BSDF'].inputs['Metallic'].default_value = .463

    def ripple(i,j):
        u = (i/98-1)*limit
        v = front(u)+(back_edge-front(u))*j/214
        p = .37*cos(u*.871+v*.297)+.411*sin(.381*u-.36*v)
        z = .0037*sin(.694*u+2.167*v+p)
        z += .0027*sin(1.551*u-3.136*v+p)+.00161*sin(1.711*u+7.631*v-p)
        shelter = .336+.138*cos(.143*v)
        return xyz(*turia(u,v),pool_z+shelter*z)
    grid_mesh('Inlet',196,214,ripple,'Fjord')


def caiacs():
    """Clear kayaks for two on the lake. Leave the long reflection of the
    eye open between them. The paddles dip on opposite sides of the boats."""
    group('10  •  Caiacs de vidre')
    for name,tint in (('Taronja','ee5922'),('Groc','ffbf19'),('Blau','087ca2'),('Marí','1e354b'),
                      ('Rostre','bb784e'),('Salpicadura','c7f1ec'),('Banyador','319692')):
        surface(name,tint,.42)
    for u,v,angle,trim,pair,phase in ((-10.57,-16.6,-.36,'Blau',True,1),
                                      (-7.55,-25.4,.21,'Taronja',True,-1),
                                      (1.14,-25.9,2.39,'Groc',False,1),
                                      (5.38,-15.,2.96,'Taronja',True,-1)):
        b = city_parts()
        l = 1.21 if pair else .94
        # A continuous see-through shell. The two narrow, polished rims
        # and four hoops still catch the sun where the hull is invisible.
        def at(a,t):
            fullness = (.019+.981*sin(pi*a))**.7
            return ((a-.5)*l,.119*fullness*sin(t),.082-.111*fullness*cos(t)+.032*(1.-fullness))
        patch(b,18,10,lambda a,t: at(a,pi*(t-.5)),glass,reverse=True)
        for s in (-1,1):
            tube(b,[at(i/18,s*pi*.5) for i in range(19)],.011,frame,5)
            tube(b,[at(i/18,s*1.18) for i in range(19)],.007,trim,5)
            # Short broken highlights along the outside of the bow wave.
            for row in range(2):
                tube(b,[(l*(.48-.71*t),s*(.047+.142*t+.026*row+.044*sin(pi*t)),.006)
                        for t in [(j+2*row)/10 for j in range(8)]],.005-row*.002,'Salpicadura',3)
        for a in (.18,.39,.63,.84):
            tube(b,[at(a,pi*(j/8-.5)) for j in range(9)],.006,weld,4)
        for s in (-1,1):
            b.block(s*.442*l,0.,.094,.072,.078,.032,trim)
        b.vertical(.445*l,0.,.11,.137,.017,'Wall light',n=6)
        people = ((-.256,phase,'Groc'),(.12,-phase,'Taronja')) if pair else ((-.126,phase,'Blau'),)
        for x,s,vest in people:
            b.block(x,0.,.057,.113,.134,.032,'Marí')
            b.block(x-.056,0.,.098,.019,.118,.11,'Marí')
            b.vertical(x,0.,.075,.209,.049,vest,.066,n=8)
            b.vertical(x,0.,.139,.157,.06,'Marí',n=8)
            b.vertical(x+.012,0.,.209,.279,.041,'Rostre',.037,n=8)
            b.vertical(x+.025,0.,.275,.286,.053,milk,n=8)
            b.vertical(x+.012,0.,.286,.317,.04,trim,.021,n=8)
            # Hands on the shaft, bent knees and feet resting in the bow.
            def shaft(t):
                return Vector((x+.093+.103*t,s*.341*t,.18-.178*t))
            for sign in (-1,1):
                tube(b,[(x,sign*.031,.081),(x+.098,sign*.034,.117),(x+.192,sign*.044,.042)],.021,'Banyador')
                sleeve = (x,.059*sign*s,.193)
                elbow = (x+.025,.102*sign*s,.148-.025*sign)
                b.tube(sleeve,elbow,.026,milk,n=6)
                b.tube(elbow,shaft(sign*.34),.017,'Rostre',n=6)
            b.tube(shaft(-1.),shaft(1.),.009,dark,n=5)
            # A flat, flared blade, broadest just short of its tip.
            for sign in (-1,1):
                blade = [shaft(sign*t)+Vector((w,0.,w*.66)) for t,w in
                         ((.68,0.),(.82,.036),(.98,.046),(1.077,.023),(1.077,-.023),(.98,-.046),(.82,-.036))]
                panel(b,blade,trim)
            tip = shaft(1.)
            for radius in (.069,.124):
                tube(b,[(tip.x+radius*cos(j*.52),tip.y+radius*.68*sin(j*.52),.007) for j in range(10)],.005,'Salpicadura',3)
        ob = place(b,'Estany • caiac',u,v,0.,angle)
        ob.scale = (1.25,1.25,1.25)
        wash('Estany • fanal',(*rotate(u,v,angle,.46*l,-.06),.37),(u,v,.16),1.8,.093,'ffca7d')


# The city behind the park, with streets turned away from the line of sight.
town = bd.City('València',2607,near=21.,far=104.,top=.398,level=promenade-.03,turn=axis+.29,shrink=.42,
               cell=(8.4,7.2),storey=.46,pitch=.35,street=.54,haze=(.04,.38),start=9.,paint=80.)


def ground(d):
    return town.base(d)+.03-promenade


def beyond(x,d):
    """Distance across the park behind the long axis of the eye."""
    return (d-.12)*cos(axis)-(x+.381)*sin(axis)


def banks():
    b = city_parts()
    for side in (-1,1):
        b.block(11.967*side,0,.032,6.616,1.116,.167,milk)
        for sign in (-1,1):
            b.block(11.973*side,sign*.558,.091,6.621,.041,.089,rim)
    place(b,'Hemisfèric • footbridges')

    def north(i,j):
        u = i*2.37-53.
        v = back_edge+1.983*j
        x,d = turia(u,v)
        return xyz(x,d,promenade+ground(d))
    # The streets of the city continue from here, 3 cm lower.
    grid_mesh('Road bed',46,4,north,'Promenade')

    def south(i,j):
        u = (i/64-1)*limit
        q = front(u)
        v = q-(1.-j/49)*(q+131.)
        return xyz(*turia(u,v),promenade)
    grid_mesh('Road bed',128,49,south,'Turia lawn')
    for side in (-1,1):
        def strip(i,j):
            u = (limit+(i if side>0 else 24-i)*1.853)*side
            # Match the adjacent lawn vertex for vertex. T-junctions
            # otherwise open hairline gaps after position quantization.
            q = front(limit)
            if j <= 49:
                v = q-(1.-j/49)*(q+131.)
            else:
                v = q+(back_edge-q)*(j-49)/11
            return xyz(*turia(u,v),promenade)
        grid_mesh('Road bed',24,60,strip,'Turia lawn')


# The Palau is viewed obliquely beyond the opposite bank. Its long roof
# is carried at the rear and sweeps forward above the concert hall.
opera_u,opera_v,opera_scale = 9.173,16.3,1.25
opera_angle = radians(-91.846)
surface('Porcelain panels','fffdfa',.43,.06,('d7dde6',(12,12,14),.004))
surface('Corten','b48655',.48,.27,('704829',(9,7,12),.005))
surface('Bronze soffit','c49565',.51,.21,('875334',(6,2,7),.005),.093)
surface('Louvers','595343',.52,.23,('433932',(7,6,1),.004))
surface('Bronze fins','cb9b61',.51,.39,('8c7152',(8,8,7),.004))
surface('Gallery soffit','dbb582',.55,.09,('bf8e5a',(6,7,8),.004),.148)
# Keep the eye and the Palau smooth while reserving space for the
# overlapping palm fronds in front of the pool.
for finish in (ceramic,glass,'Porcelain panels','Iris'):
    material(finish)['bake_density'] = 1.24


def theatre(b,label,turn=0.,*,smooth=False):
    ob = place(b,'Palau de les Arts • '+label,opera_u,opera_v,promenade,
               opera_angle+turn,smooth=smooth)
    ob.scale = (opera_scale,)*3
    return ob


def opera(x,y,z):
    u,v = rotate(opera_u,opera_v,opera_angle,opera_scale*x,opera_scale*y)
    return u,v,opera_scale*z+promenade


def feather():
    b = city_parts()
    def crown(t,k,low=False):
        x = -7.563+14.584*t
        z = .146+5.092*(1.-(1.-t)**2.617)-.308*t**7
        w = sin(pi*t)**.64
        y = (.107+1.539*w)*k
        depth = .112+.421*w
        return (x,y,z+depth*(-.337+.777*k*k-(.532-.326*k*k if low else 0.)))

    patch(b,48,12,lambda t,k:crown(t,k*2-1),'Porcelain panels')
    patch(b,48,12,lambda t,k:crown(t,k*2-1,True),'Bronze soffit',reverse=True)
    for side in (-1,1):
        patch(b,48,1,lambda t,k:crown(t,side,bool(k)),milk,reverse=side<0)
    theatre(b,'swept canopy',smooth=True)
    b = city_parts()
    for side in (-1,1):
        tube(b,[crown(i/48,side) for i in range(49)],.043,rim,7)
        for j in range(1,48):
            # Follow the soffit. A single chord disappears inside the
            # curved roof before it reaches the centre rib.
            path = [crown(j/48,side*i/6,True) for i in range(7)]
            tube(b,path,.021,'Bronze fins',5)
    for j in range(5):
        k = (j-2)*.371
        tube(b,[crown(i/48,k) for i in range(49)],.012,weld,5)
    tube(b,[crown(i/48,0,True) for i in range(49)],.096,milk,8)
    b.block(-7.481,0,.143,.627,.478,.446,milk)
    theatre(b,'feather ribs')


def shell(side):
    b = city_parts()
    def bezier(t,a,b,c,d):
        s = 1.-t
        return a*s*s*s+3.*b*t*s*s+3.*c*t*t*s+d*t*t*t

    def skin(t,k,offset=0):
        lo = bezier(t,4.239,-4.726,-8.152,2.693)
        hi = bezier(t,4.388,1.738,-4.313,2.821)
        z0 = bezier(t,.139,.828,4.307,4.061)
        z1 = bezier(t,.123,.85,2.174,4.012)
        x = lo+(hi-lo)*k
        z = z0+(z1-z0)*k
        arc = sqrt(max(.061,1.-((z-2.143)/2.367)**2))
        width = 2.831*(1-.369*(x/5.167)**2)*arc
        return (x,(width+offset)*side,z)

    patch(b,36,9,skin,'Porcelain panels',reverse=side<0)
    patch(b,36,9,lambda t,k:skin(t,k,-.136),'Gallery soffit',reverse=side>0)
    theatre(b,'ceramic shields',smooth=True)
    b = city_parts()
    for k in (0.,1.):
        patch(b,36,1,lambda t,h:skin(t,k,-h*.136),rim)
        tube(b,[skin(i/36,k,.012) for i in range(37)],.037,rim,6)
    x,y,z = skin(0.,.5)
    b.block(x,y,z-.062,.429,.477,.218,milk)
    theatre(b,'shell edge')


def opera_gallery(z,w,h,shift,depth):
    b = city_parts()
    def point(t,s,x0,z,r):
        a = (t-.5)*pi*2
        y = s*sin(a)
        return (x0+w*cos(a),r*y,z)
    def edge(zlo,zhi,r,material):
        patch(b,44,1,lambda t,k:point(t,1,shift,zlo+(zhi-zlo)*k,r),material)
    edge(z,z+h,depth,'Skylight')
    for i in range(44):
        t = (i+.5)/44
        x,y,_ = point(t,1,shift,z,depth)
        b.vertical(x,y,z,z+h,.038,rim,n=6)
        if i%3==0:
            p = point(t,1,shift,z+h*.911,depth+.029)
            q = point(t+.017,1,shift,z+h*.911,depth+.029)
            b.tube(p,q,.018,gold,n=5)
    for top,width,radius,tone in [(z+.033,w+.232,depth+.279,'Gallery soffit'),
                                  (z+.112,w+.271,depth+.294,milk),
                                  (z+.131,w+.278,depth+.311,rim)]:
        lathe(b,shift,0,[(top-.066,width),(top,width+.013)],tone,44,stretch=radius/width)
    if z>.764:
        for side in (-1,1):
            b.tube((shift+1.814,depth*.853*side,z),(shift+2.103,side*1.267,z-.773),
                   .098,milk,.064,7)
    theatre(b,'cantilevered gallery')


def balcony_shield(side):
    """White flanks meeting at the prow below the high-level terrace."""
    b = city_parts()
    def front(t,k,r=0.):
        x0 = 5.197-1.21*t*t
        x1 = 4.654-1.147*t-.383*t*t
        z0 = 2.264-1.549*t*t
        z1 = 2.297+4.343*t-2.289*t*t
        width = 2.617*t*(1-k)+1.158*t*k+.538*sin(k*pi)*t
        return (x0+(x1-x0)*k+.434*sin(k*pi)*t+r,side*width,z0+(z1-z0)*k)

    patch(b,24,11,front,'Porcelain panels',reverse=side<0)
    patch(b,24,11,lambda t,k:front(t,k,-.146),'Gallery soffit',reverse=side>0)
    theatre(b,'facing shells',smooth=True)
    b = city_parts()
    for k in (0.,1.):
        patch(b,24,1,lambda t,j:front(t,k,-.146*j),rim)
        tube(b,[front(i/24,k) for i in range(25)],.048,rim,7)
    patch(b,11,1,lambda k,r:front(1.,k,-.146*r),rim)
    tube(b,[front(1.,i/11) for i in range(12)],.047,rim)
    for i in range(4):
        t = .092+i*.251
        b.tube(front(1.,t,-.138),(2.323,side*1.431,2.637),
               .079,milk,.086,7)
    theatre(b,'upper veranda')


def opera_house():
    group('10  •  Palau de les Arts Reina Sofía')
    b = city_parts()
    lathe(b,-.109,0,[(-.193,5.509),(.077,5.433),(.213,5.336)],milk,42,stretch=.538)
    lathe(b,-.222,0,[(.198,3.093),(1.481,3.568),(3.026,2.737)],
          'Louvers',36,stretch=.396)
    b.block(-1.167,0,3.162,2.342,1.817,1.331,'Corten')
    theatre(b,'auditorium')
    opera_gallery(.278,4.729,.938,-.044,1.51)
    opera_gallery(1.128,4.006,.841,-.136,1.613)
    opera_gallery(1.942,3.529,.693,.017,1.743)
    opera_gallery(2.561,2.934,.27,.148,1.711)
    b = city_parts()
    # Barred oval clerestory below the free tip of the canopy.
    def arc(t,x):
        return (x,1.483*cos(t*pi),2.812+1.117*sin(t*pi))
    patch(b,24,1,lambda t,k:arc(t,k*5.799-2.883),'Louvers')
    for i in range(17):
        x = -2.913+5.847*i/16
        tube(b,[arc(t/20,x) for t in range(21)],.037,'Bronze fins',5)
    theatre(b,'barrel roof')
    for side in (-1,1):
        b = city_parts()
        x = 2.931
        arch(b,0,-x,2.766,2.918,1.189,1.138,'Corten',18)
        for j in range(19):
            a = (j+.5)/19*pi
            b.vertical(1.418*cos(a),-x-.019,2.829,2.829+1.082*sin(a),
                       .038,'Louvers' if j%4 else 'Bronze fins',n=6)
        archivolt(b,0,-x-.12,2.807,1.486,1.116,.124,.213,rim,24)
        b.block(0,-x-.124,2.797,3.117,.184,.111,milk)
        theatre(b,'auditorium end',side*pi/2)
    for side in (-1,1):
        shell(side)
        balcony_shield(side)
    feather()
    for side in (-1,1):
        wash('Opera lamps',opera(3.728,side*3.647,.923),opera(.743,side*1.982,2.441),
             47.117,1.752,'ffe2bd')
    wash('Plume',opera(5.33,-1.876,2.982),opera(2.714,.313,4.517),
         27.374,1.416,'ffbc71')
    wash('Prow',opera(6.381,.271,1.231),opera(3.182,.371,3.614),
         55.114,2.286,'ffc07d')


old_town = District('Ciutat Vella • landmarks',1165,.151)


surface('Micalet','d6ae71',.71,texture=('a67347',(7,8,11),.012))
surface('Cobalt tiles','456299',.34,.23,('253969',(8,9,8),.008))
surface('Blue glaze','7297ce',.34,.29,('505893',(9,8,8),.007))


def micalet():
    b = city_parts()
    wall = 'Micalet'
    trim = 'cream'
    lathe(b,0,0,[(-.021,.712),(2.616,.596),(3.591,.589)],wall,8,pi/8)
    for z,r in ((.894,.728),(1.717,.693),(2.601,.672),(3.481,.664),
                (3.597,.681),(3.773,.692)):
        lathe(b,0,0,[(z,r-.081),(z+.057,r),(z+.089,r)],trim,8,pi/8)
    for j in range(8):
        a = j*pi/4
        def point(x,y,z):
            return rotate(0,0,a,x,y)+(z,)
        for side in (-1,1):
            x = .183*side
            b.tube(point(x,-.571,2.643),point(x,-.571,3.521),.036,trim,n=5)
            b.tube(point(x,-.58,3.288),point(0,-.578,3.489),.026,trim,n=5)
        panel(b,[point(-.134,-.576,2.737),point(.134,-.576,2.737),
                 point(.134,-.576,3.253),point(0,-.576,3.442),
                 point(-.134,-.576,3.253)],'smoke')
        b.tube(point(0,-.603,2.738),point(0,-.603,3.368),.017,wall,n=5)
        for i in (-1,0,1):
            x = i*.127
            b.tube(point(x,-.593,3.617),point(x,-.593,3.791),.032,trim,n=5)
        b.tube(point(.217,-.587,3.472),point(.217,-.587,3.974),
               .057,wall,.012,6)
    for side in (-1,1):
        b.block(side*.221,0,4.026,.166,.237,.587,wall)
        b.block(side*.221,0,4.205,.198,.258,.072,trim)
    archivolt(b,0,-.126,4.151,.177,.202,.087,.253,wall)
    b.block(0,0,4.327,.521,.264,.127,trim)
    b.vertical(0,0,4.351,4.573,.099,wall,.026,7)
    b.vertical(0,0,4.522,4.706,.021,'bronze',n=5)
    b.tube((-.082,0,4.632),(.082,0,4.632),.016,'bronze',n=5)
    b.vertical(0,0,3.934,4.18,.108,'bronze',.062,8)
    # A little larger than the houses at its foot, as it leads the skyline.
    b.vs = [tuple(1.2*c for c in p) for p in b.vs]
    old_town.finish(b,*turia(-2.298,19.318),promenade,axis-.325)
    wash('Bells',(-2.931,17.446,3.184),(-2.324,19.138,4.415),22.826,.978)


def blue_dome():
    b = city_parts()
    b.block(0,0,.998,2.744,3.408,2.027,'sandstone')
    frieze(b,0,0,[(1.974,2.893,3.552),(2.561,.047,2.371)],'tile')
    lathe(b,0,0,[(1.638,1.07),(2.262,.928),(2.963,.928)],'Micalet',16,pi/16)
    for z,w in ((2.221,1.031),(2.814,.992),(2.871,1.027)):
        b.vertical(0,0,z,z+.057,w,'cream',n=16)
    for j in range(16):
        t = j*pi/8
        x,y = cos(t),sin(t)
        p = Vector((.942*x,.942*y,2.329))
        w = Vector((-.088*y,.088*x,0))
        panel(b,[p-w,p+w,p+w+up*.379,p-w+up*.379],'honey' if j%3==0 else 'cool')
        b.vertical(.896*x-.176*y,.896*y+.176*x,2.231,2.865,.038,'cream',n=5)
    def dome(t,a):
        angle = t*1.44
        return (.991*cos(angle)*cos(a),.991*cos(angle)*sin(a),2.919+.884*sin(angle))
    patch(b,40,8,lambda a,t:dome(t,a*pi*2),'Cobalt tiles')
    for i in range(16):
        t = i*pi/8
        tube(b,[dome(j/8,t) for j in range(9)],.021,'cream' if i%2 else 'Blue glaze',5)
    b.vertical(0,0,3.792,3.862,.174,'cream',n=12)
    b.vertical(0,0,3.818,4.051,.056,'bronze',.017,6)
    b.tube((-.074,0,3.986),(.074,0,3.986),.018,'bronze',n=5)
    old_town.finish(b,*turia(-5.46,19.746),promenade,axis-.191)
    wash('Tiles',(-6.447,17.451,2.812),(-5.428,19.737,2.897),18.33,1.417,'ffce8b')


def openings(b,sides,radius,z,w,h,finish,*,turn=0.,shift=0.):
    """One round-headed opening on each side of a polygonal tower."""
    for j in range(sides):
        a = j*2*pi/sides+turn
        rows = [(-w/2,z),(w/2,z)]+[(w/2*cos(k*pi/4),z+h-w/2+w/2*sin(k*pi/4)) for k in range(5)]
        panel(b,[(*rotate(0,0,a,p+shift,-radius),q) for p,q in rows],finish)


def santa_catalina():
    """The hexagonal baroque belfry, with a small temple of twisted columns on top."""
    b = city_parts()
    for z,h,r in ((0.,1.36,.6),(1.36,1.14,.565),(2.5,1.04,.54),(3.54,1.02,.52)):
        lathe(b,0,0,[(z,r),(z+h-.1,r*.98)],'Micalet',6)
        lathe(b,0,0,[(z+h-.12,r*1.02),(z+h-.03,r*1.17),(z+h+.02,r*1.06)],'cream',6)
        for j in range(6):
            b.vertical(r*.98*cos(j*pi/3),r*.98*sin(j*pi/3),z+.02,z+h-.1,.052,'cream',n=5)
        openings(b,6,r*.875,z+.24*h,.2,.5*h,'smoke')
    openings(b,6,.47,3.74,.29,.62,'smoke')
    lathe(b,0,0,[(4.56,.3),(5.18,.28)],'smoke',6)
    for j in range(6):
        b.vertical(.34*cos(j*pi/3),.34*sin(j*pi/3),4.56,5.2,.05,'cream',n=5)
    lathe(b,0,0,[(5.18,.42),(5.26,.4),(5.42,.27),(5.5,.12),(5.74,.1),(5.94,.015)],'Cobalt tiles',8)
    b.tube((0,0,5.9),(0,0,6.2),.02,'bronze',n=4)
    return b


def cathedral():
    """Nave and transept beside the Micalet, under the two glazed storeys of the lantern."""
    b = city_parts()
    b.block(0,0,.86,4.7,1.9,1.72,'Micalet')
    b.block(.5,.1,.98,1.7,3.3,1.96,'Micalet')
    frieze(b,0,0,[(1.7,4.86,2.06),(2.12,4.4,.05)],'tile')
    frieze(b,.5,.1,[(1.94,1.86,3.46),(2.36,.05,3.)],'tile')
    lathe(b,.5,0,[(1.9,.86),(2.78,.85),(2.82,.92),(2.88,.92),(2.9,.84),(3.6,.83),(3.65,.92),(3.76,.92)],
          'Micalet',8,pi/8)
    lathe(b,.5,0,[(3.76,.84),(3.98,.1)],'tile',8,pi/8)
    for j in range(8):
        a = (j+.5)*pi/4
        b.vertical(.5+.86*cos(a),.86*sin(a),2.,3.78,.055,'cream',n=5)
        b.vertical(.5+.86*cos(a),.86*sin(a),3.76,4.12,.06,'cream',.012,5)
    # Alabaster fills the paired windows of both storeys.
    parts = city_parts()
    for z,h,r in ((2.12,.58,.8),(2.95,.56,.782)):
        for side in (-1,1):
            openings(parts,8,r,z,.19,h,'cool',shift=.125*side)
    b.add([(x+.5,y,z) for x,y,z in parts.vs],parts.fs,'cool')
    return b


def serranos():
    """The two polygonal towers of the old north gate, with galleries on corbels."""
    b = city_parts()
    for side in (-1,1):
        x = 1.12*side
        lathe(b,x,0,[(0,.86),(.3,.78),(2.1,.74),(2.16,.92),(2.42,.92)],'ead6ae',10)
        for j in range(10):
            a = (j+.5)*pi/5
            b.block(x+.86*cos(a),.86*sin(a),2.5,.2,.2,.2,'ead6ae')
        lathe(b,x,.12,[(2.4,.56),(2.98,.55)],'ead6ae',8)
        # The open vaulted rooms show as dark arches in each upper storey.
        for a in (-.9,-.3,.3,.9):
            lathe(b,x+.755*sin(a),-.755*cos(a),[(1.32,.09),(1.72,.08),(1.8,.02)],'smoke',5)
    b.block(0,.12,1.02,1.5,.9,2.04,'ead6ae')
    for j in range(4):
        b.block((j-1.5)*.36,-.28,2.13,.2,.16,.2,'ead6ae')
    arch(b,0,-.35,.02,.66,1.16,.33,'smoke',8)
    return b


def tiled_dome(h,w,lantern=True):
    """A parish church under a dome of cobalt tiles with pale ribs."""
    b = city_parts()
    r = .4*w
    b.block(0,0,.2*h,w,1.25*w,.4*h,'sandstone')
    frieze(b,0,0,[(.39*h,1.05*w,1.3*w),(.5*h,.04*w,.9*w)],'tile')
    lathe(b,0,0,[(.36*h,1.08*r),(.4*h,1.1*r),(.42*h,r),(.6*h,r),(.61*h,1.08*r),(.635*h,1.08*r)],'cream',12)
    openings(b,12,.985*r,.45*h,.24*r,.13*h,'smoke',turn=pi/12)
    rows = [(.99*r*cos(t*1.42),.63*h+.27*h*sin(t*1.42)) for t in (0,.2,.4,.6,.8,1.)]
    lathe(b,0,0,[(z,q) for q,z in rows],'Cobalt tiles',24)
    for j in range(8):
        a = j*pi/4
        tube(b,[(q*cos(a),q*sin(a),z+.005) for q,z in rows],.024*w,'cream',4)
    if lantern:
        lathe(b,0,0,[(.885*h,.2*r),(.965*h,.18*r)],'cream',8)
        lathe(b,0,0,[(.965*h,.27*r),(.99*h,.2*r),(1.03*h,.02*r)],'Cobalt tiles',8)
    b.tube((0,0,h),(0,0,1.1*h),.014*w,'bronze',n=4)
    return b


# The bed of the Turia, a long garden that bends round the old town from the right.
turia_bed = [(11.6,20.),(15.4,30.),(15.9,41.),(11.6,51.),(3.,58.),(-10.,63.),(-28.,66.)]


def gardens(x,d):
    best = 99.
    for (a,b),(p,q) in zip(turia_bed,turia_bed[1:]):
        t = min(1.,max(0.,((x-a)*(p-a)+(d-b)*(q-b))/((p-a)**2+(q-b)**2)))
        best = min(best,hypot(x-a-t*(p-a),d-b-t*(q-b)))
    return best


def ciutat():
    group('12  •  València')
    for u,v,w,l,a in ((-2.298,19.318,2.4,2.4,-.325),(-5.46,19.746,3.7,4.3,-.191),
                      (opera_u,opera_v+1.,10.6,18.6,opera_angle+pi/2),
                      (-21.467,14.071,18.4,6.8,0),(23.841,13.387,17.4,6.6,0)):
        town.reserve(*turia(u,v),w,l,axis+a)
    town.avenue([(-10.6,19.),(-12.6,30.),(-15.2,44.),(-19.,62.)],1.25)
    def skyline(u,top,parts,turn=.3,ahead=5.,**look):
        x,d = town.spot(u,top)
        # Keep the houses in front of it from hiding its foot.
        town.reserve(x*(1-.004*ahead),d-.62*ahead,2.8,ahead,.1)
        town.put(parts,x,d,turn,**look)
    # The old town. Its towers and tiled domes keep their order as seen from the south-east.
    town.put(cathedral(),*turia(.62,22.1),axis-.325,name='La Seu',haze=.1,flood=.22)
    skyline(-5.75,.4495,santa_catalina(),.2,name='Santa Caterina',haze=.11,flood=.3,scale=.62)
    skyline(-8.85,.4405,tiled_dome(3.7,2.5),.25,name='Escoles Pies',haze=.13,flood=.28)
    skyline(-3.1,.4285,tiled_dome(3.1,2.1),-.2,name='Sant Joan del Mercat',haze=.17,flood=.28)
    skyline(-7.35,.4245,bd.hall(3.6,2.6,1.7,naves=2,wall='e9d2a6',roof='7f97a4',trim='f0e6d0'),.3,
            name='Mercat Central',haze=.22,flood=.3)
    skyline(-.55,.4235,serranos(),.3,name='Torres de Serrans',haze=.17,flood=.24,scale=.8)
    skyline(1.75,.4265,tiled_dome(3.3,2.3),.4,name='Sant Pius V',haze=.17,flood=.28)
    # High-rises beside the gardens and along the avenues to the north-west.
    for u,top,h,w,style,tone,crown in (
            (.65,.4065,2.9,.95,'ribbon','d9d6d0','flat'),(-1.75,.4055,2.7,.95,'slab','e6dac6','flat'),
            (-9.9,.4085,2.6,1.1,'slab','e8d6b8','flat'),(10.35,.4215,3.6,1.05,'slab','ecdfc8','flat'),
            (12.2,.4115,3.9,1.1,'stone','c98f68','flat'),(14.6,.4085,3.3,1.2,'slab','f0e8d8','flat'),
            (17.4,.4075,4.1,1.05,'ribbon','cfcac0','steps'),(20.6,.4095,3.1,1.2,'slab','d9a981','flat'),
            (-13.6,.4095,2.9,1.2,'slab','f0e6d4','flat'),(-16.8,.4075,3.4,1.1,'stone','d8b48c','flat'),
            (-20.4,.4095,2.8,1.2,'slab','e2c39c','flat')):
        skyline(u,top,bd.skyscraper(h,w,.75*w,style=style,crown=crown,tone=tone,pitch=.14,storey=.155),
                town.turn,3.,name='Torres del Túria',haze=.27)
    r = Random(4410)
    def kinds(x,d):
        if gardens(x,d)<3.6*town.size(d)+.5:
            return 'park'
        if x<7.-.1*d and x>-15.-.12*d and d<47.:
            return 'old' if r.random()<.93 else 'square'
        kind = r.choice(('quarter','quarter','quarter','estate','quarter','park') if d<74. else
                        ('quarter','estate','villas','copse','field','estate'))
        # Only low roofs behind the bells of the Micalet.
        return 'old' if abs(x+.028*(d+178.))<3.8 else kind
    town.fill(kinds=kinds,where=lambda x,d: beyond(x,d)>13.4,rise=.2,roof=('flat','flat','hip'),
              old=('hip','gable','gable'),walls=('f0dcb4','e6bd8a','d79f6e','f3e8d2','c98a62','e2cda6','d6c09a'),
              roofs=('b8694a','a85c42','c27c56','9a5a43','c79a78'),trees=('4b6a3a','3a5835','6a7f41','808a48'),
              crops=('6f8a48','8a9a52','5f7d43','b3a05c'),lawn='80924f',paving='b9a68d',leafy=.95,cypress=.14,pines=.24,
              lit=.35,lamps=6,glow=.7,slabs=(5,6,7,8))
    town.stats()
    bd.hills('Camp de Túria',[(-34,.42),(-24,.6),(-15,.4),(-9,.52),(-4,.34),(2,.46),(7,.6),(12,.44),(19,.7),(34,.6)],
             d=122.,foot=.3975,haze=.3,woods=('4b6a48','6e8152'),canopy=.08,seed=3,lights=46,detail=.72)
    # Peaks of red sandstone and pine woods, from Portaceli to the Garbí. The
    # ranges dip behind the Palau, so that its canopy stands against the sky.
    bd.mountains('Serra Calderona',[(-34,.45),(-20,.5),(-13,.45),(-9.6,.7),(-8.2,.5),(-6.4,.66),(-5.9,.88),(-5.4,.6),
                 (-4.9,.72),(-4.3,.48),(-3.,.68),(-2.5,1.14),(-2.,.78),(-1.5,1.),(-1.,.58),(-.2,.74),(.4,1.14),(.8,.9),
                 (1.4,1.5),(1.9,1.),(2.4,1.24),(3.,.82),(3.8,.98),(4.4,.7),(5.4,.86),(6.2,.62),(7.2,.78),(8.,1.1),
                 (8.7,1.84),(9.2,1.38),(9.7,1.6),(10.3,1.1),(11.4,1.38),(12.5,2.06),(13.1,1.48),(13.8,1.75),(14.6,1.18),
                 (15.8,1.42),(16.8,1.86),(17.4,1.36),(18.2,1.52),(19.,1.08),(21.,1.58),(22.,1.1),(23.4,.96),(34,1.)],
                 d=152.,foot=.3965,haze=.32,sky=.08,rugged=.85,
                 rock=('b98f7c','8c7070'),cover=('4f6b58','6f7f5c'),treeline=.8,seed=14,detail=.8)
    # Javalambre, ninety kilometres inland.
    bd.mountains('Javalambre',[(-34,.95),(-26,1.2),(-20,1.08),(-14,1.4),(-10,1.52),(-6.8,1.74),(-3.4,1.86),(0,1.6),
                 (3,1.24),(5,.92),(7,.78),(9,.9),(12,1.15),(18,1.1),(34,.95)],d=190.,foot=.3955,haze=.5,sky=.14,rugged=.6,
                 rock=('8f8896','70708a'),cover=('75827c','85896f'),seed=9,detail=.66)


def museum():
    """The Science Museum has a row of projecting ribs above the arcade."""
    group('11  •  Museu de les Ciències')
    b = city_parts()
    n = 17
    span = 1.016
    width = n*span
    b.block(0,.498,1.787,width,3.929,3.576,'Skylight')
    b.block(0,.129,.561,width,4.129,1.113,'Corten')
    b.block(0,-.294,1.178,width+.142,5.365,.213,rim)
    b.block(0,-.071,3.736,width+.173,5.411,.149,'Skylight')
    for k in range(6):
        y = .147+k*.281
        b.block(0,y,3.879-k*.063,width+.211,.211,.126,frame)
    for i in range(7):
        z = 1.433+i*.336
        b.block(0,-1.513,z,width,.089,.046,weld)
    for i in range(n+1):
        x = (i-n*.5)*span
        # The openings vary in width from the foot to the cantilever.
        rows = []
        profile = [(1.253,-2.723,.128,.216),(1.56,-2.468,.157,.161),
                   (2.311,-1.993,.186,.161),(2.774,-1.916,.188,.171),
                   (3.121,-2.146,.174,.161),(3.761,-2.713,.142,.313),
                   (3.994,-2.91,.108,.462)]
        for z,y,a,w in profile:
            rows.append([(x-a,y-w,z),(x+a,y-w,z),(x+a,y+w,z),(x-a,y+w,z)])
        rings(b,rows,ceramic)
        b.tube((x,-2.667,.019),(x,-2.241,1.162),.094,rim,.166,7)
        b.tube((x,-2.591,.137),(x,-1.761,1.106),.084,rim,.047,6)
        b.block(x,-1.534,2.427,.079,.213,2.44,frame)
        b.tube((x,-3.342,3.991),(x,2.643,3.789),.071,rim,n=6)
        for sign in (-1,1):
            b.tube((x,-1.882,2.248),(x+sign*.5,-1.533,1.307),.036,rim,n=5)
            b.tube((x,-1.877,2.994),(x+sign*.46,-1.511,3.659),.031,frame,n=5)
        if i==n:
            continue
        p = x+span/2
        b.block(p,-1.967,.558,.832,.098,.851,'curtain' if i%3 else 'honey')
        b.block(p,-2.657,1.047,.327,.047,.044,gold)
        b.block(p,-.073,3.659,.781,4.794,.084,dark)
        b.block(p,-2.994,1.266,.944,.035,.029,frame)
    place(b,'Museum • gallery ribs',-21.467,14.071,promenade)
    for u in (-28.373,-24.386,-20.427,-16.364,-13.416):
        wash('Colonnade',(u,9.268,1.571),(u,12.186,2.946),23.662,1.372,'acdaff')


def winter_garden():
    group('11  •  Umbracle')
    b = city_parts()
    b.block(0,0,.341,16.228,5.214,.712,milk)
    b.block(0,0,.717,16.316,5.296,.144,rim)
    b.block(0,0,.808,15.721,4.833,.067,'Turia lawn')
    def arch_point(x,t):
        return (x,-2.489*cos(t*pi),.779+3.353*sin(t*pi))
    for j in range(29):
        x = (j-14)*.558
        tube(b,[arch_point(x,i/22) for i in range(23)],.059,rim,6)
        b.block(x,-2.633,.377,.458,.093,.461,'cool' if j%2 else 'curtain')
    for j in range(13):
        t = j/12
        b.tube(arch_point(-7.843,t),arch_point(7.843,t),.026,frame,n=5)
    for k in range(3):
        x = (k-1)*5.2
        lamp('Umbracle',xyz(*turia(23.841+x,12.141),1.161),8.4,.326,'ffb338')
    place(b,'Umbracle • white trellis',23.841,13.387,promenade)


surface('Sintered stone','f5dfbd',.66,texture=('cdb393',(9,9,8),.006))
surface('Flags','ebd9c5',.72,texture=('c2ac9e',(12,13,9),.009))
surface('Paver joint','907d68',.77)
surface('Glazed paver','638690',.51,texture=('456176',(7,8,9),.006))
surface('Saffron tile','dfab57',.44,texture=('b87c34',(6,6,9),.005))
surface('Grass edging','77954a',.74,texture=('466438',(8,9,8),.009))


def pool_edge():
    """Parallel courses of stone follow both straight sides and the curved end."""
    group('10  •  Pool surround')
    corners = []
    for i in range(96):
        u = (i/48-1)*limit
        corners.append(Vector((u,front(u))))
    for i in range(48):
        corners.append(Vector((limit,front(limit)+(back_edge-front(limit))*i/48)))
    for i in range(64):
        corners.append(Vector((limit*(1-i/32),back_edge)))
    for i in range(48):
        corners.append(Vector((-limit,back_edge+(front(limit)-back_edge)*i/48)))
    n = len(corners)
    offsets = []
    for j,p in enumerate(corners):
        a = (p-corners[j-1]).normalized()
        b = (corners[(j+1)%n]-p).normalized()
        offsets.append(Vector((a.y+b.y,-a.x-b.x))/(1+a.dot(b)))
    def point(j,w,z):
        x,y = corners[j]+offsets[j]*w
        return (x,y,z)
    b = city_parts()
    for j in range(n):
        sections = ((-.038,-.194),(-.038,.126),(-.018,.159),(.156,.159),
                    (.168,.141),(1.968,.141),(1.981,.171),(2.094,.171),(2.094,.083))
        shades = (milk,rim,frame,milk,'Paver joint',milk,rim,milk)
        for (r,z),(h,y),m in zip(sections,sections[1:],shades):
            panel(b,[point(j-1,r,z),point(j-1,h,y),point(j,h,y),point(j,r,z)],m)
    place(b,'Bank',0,0)
    b = city_parts()
    r = Random(232)
    for j in range(n):
        for i in range(4):
            a = .18+i*.447
            q = a+.441
            m = 'Glazed paver' if j%4==0 and i==3 else r.choice(('Sintered stone','Flags'))
            points = [Vector(point(k,h,.149)) for k,h in ((j-1,a),(j-1,q),(j,q),(j,a))]
            a,b0,c,d = points
            panel(b,[a.lerp(d,.01),b0.lerp(c,.01),c.lerp(b0,.01),d.lerp(a,.01)],m)
    place(b,'Ground cover • limestone flags',0,0)

    b = city_parts()
    for j in range(0,n,3):
        u,v,z = point(j,.263,.144)
        if abs(v)<.748 or v>0 and j%2:
            continue
        b.vertical(u,v,z,z+.174,.052,frame,.039,7)
        b.vertical(u,v,z+.171,z+.233,.048,'Wall light',n=7)
        b.vertical(u,v,z+.233,z+.257,.052,dark,.039,7)
        if j%24==0:
            lamp('Reflection',xyz(*turia(u,v),.413),2.4,.127,'ffb453')
    place(b,'Pool • bollard lamps')
    for side in (-1,1):
        b = city_parts()
        for j in range(17):
            x = (9.024+.373*j)*side
            for sign in (-1,1):
                b.vertical(x,.543*sign,.125,.341,.013,frame,n=5)
                if j%4==0:
                    b.vertical(x,.543*sign,.337,.368,.031,gold,n=6)
        for z in (.219,.337):
            for sign in (-1,1):
                b.block(12.083*side,.543*sign,z,6.166,.024,.019,frame)
        place(b,'Carl Sagan • balustrades')


def avenue(v):
    return .139*v+2.733*sin((v+31.61)*.127)


def plaza():
    group('10  •  Passeig')
    b = city_parts()
    for j in range(181):
        v = -34.244-j*.517
        w = avenue(v)
        t = avenue(v-.517)
        for lo,hi,m in ((-1.486,-1.342,milk),(-1.342,-1.123,'Flags'),
                        (-1.123,1.123,'Sintered stone'),(1.123,1.342,'Flags'),
                        (1.342,1.486,milk)):
            panel(b,[(t+lo,v-.517,.138),(t+hi,v-.517,.138),
                     (w+hi,v,.138),(w+lo,v,.138)],m)
    for side in (-1,1):
        for y,width in ((0.,2.148),(-27.717,1.663)):
            x = limit+.826 if y==0 else 11.132
            lo,hi = (x,46.) if side>0 else (-46.,-x)
            panel(b,[(lo,y-width/2,.132),(hi,y-width/2,.132),
                     (hi,y+width/2,.132),(lo,y+width/2,.132)],'Sintered stone')
    place(b,'Ground cover • paths')
    v = -52.381
    u = avenue(v)
    b = city_parts()
    # The central walk opens around a small tiled compass rose.
    for radius,z,m in ((4.297,.143,milk),(4.163,.151,'Glazed paver'),
                       (3.886,.154,'Sintered stone'),(2.716,.157,'Flags'),
                       (2.561,.163,'Glazed paver'),(2.417,.167,'Sintered stone')):
        b.vertical(0,0,.132,z,radius,m,n=64)
    def tip(k,r):
        return (r*cos(k*pi/8),r*sin(k*pi/8),.172)
    for i in range(16):
        p = tip(i,2.326 if i%4==0 else 1.937 if i%2==0 else 1.417)
        panel(b,[(0,0,.172),tip(i-.5,.764),p],'Glazed paver')
        panel(b,[(0,0,.172),p,tip(i+.5,.764)],'Cobalt tiles')
        panel(b,[tip(i-.372,2.518),tip(i,2.612),tip(i+.372,2.518),tip(i,2.425)],
              milk if i%2 else 'Saffron tile')
    b.vertical(0,0,.166,.178,.452,milk,n=24)
    b.vertical(0,0,.176,.183,.348,'Saffron tile',n=24)
    place(b,'Ground cover • glazed compass rose',u,v)


surface('Phoenix bark','a57745',.78,texture=('523622',(11,9,13),.017))
surface('Palm bark ridge','916c44',.71,texture=('4d391d',(9,10,12),.007))
frond_colors = (('344228','4e5e30','75833d','9d9d48','bdaa54'),
                ('3c4530','456037','638343','7d9c47','b7b852'),
                ('3d3d23','696633','858536','aba449','cab05c'))
for tones in frond_colors:
    for c in tones:
        foliage('Frond '+c,c)


class Crown:
    """The foliage of one plant. Only what shows from the camera is built."""
    grid = np.array([(u,v) for u in (.12,.37,.63,.88) for v in (.12,.37,.63,.88)])

    def __init__(self):
        self.b,self.cores,self.boughs,self.leaves = city_parts(),[],[],[]

    def bough(self,p,radii,rows,tint):
        self.cores.append((p,radii))
        self.boughs.append((rows,tint))

    def leaf(self,points,tint):
        self.leaves.append((points,tint))

    def shown(self,ray):
        """Draw the plant into a depth buffer along the ray. Returns the visible share of each leaf."""
        away = ray/np.linalg.norm(ray)
        side = np.cross((0.,0.,1.),away)
        side /= np.linalg.norm(side)
        axes = np.stack((side,np.cross(away,side)),1)
        quads = np.array([[tuple(q) for q in points] for points,_ in self.leaves])
        u,v = self.grid[:,:1],self.grid[:,1:]
        share = np.concatenate(((1-u)*(1-v),u*(1-v),u*v,(1-u)*v),1)
        p = np.einsum('kc,ncj->nkj',share,quads)
        near = p@away
        q,s = (p[:,:,None]-self.centre)/self.radii,away/self.radii
        a,b,c = (s*s).sum(-1),(q*s).sum(-1),(q*q).sum(-1)-1
        free = ~((c<0) | ((b<0) & (b*b>a*c))).any(-1)
        size = .146*np.median(np.linalg.norm(quads[:,2]-quads[:,0],axis=1))
        cell = np.floor(p@axes/size).astype(int)
        cell -= cell.min((0,1))
        cell = cell[...,0]*(cell[...,1].max()+1)+cell[...,1]
        front = np.full(cell.max()+1,-1e9)
        np.maximum.at(front,cell[free],near[free])
        return (free & (near>front[cell]-.6*size)).mean(1)

    def finish(self,x,d,z,turn=0.):
        self.centre = np.array([tuple(p) for p,_ in self.cores]).reshape(-1,3)
        self.radii = np.array([r for _,r in self.cores]).reshape(-1,3)
        for k,(rows,tint) in enumerate(self.boughs):
            # Leave out the faces buried in a neighbouring bough.
            vs = np.array([[tuple(p) for p in row] for row in rows])
            others = np.arange(len(self.cores))!=k
            inside = ((((vs[:,:,None]-self.centre[others])/self.radii[others])**2).sum(-1)<.92).any(-1)
            n = len(rows[0])
            faces = [(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for j in range(len(rows)-1) for i in range(n)
                     if not inside[j:j+2,[i,(i+1)%n]].all()]
            if not inside[-1].all():
                faces.append(tuple(range(len(rows)*n-n,len(rows)*n)))
            if faces:
                self.b.add([tuple(p) for row in rows for p in row],faces,tint)
        # The camera travels a little to either side.
        across,away = rotate(0,0,-turn,-x,eye_d-d)
        left,centre,right = (self.shown(np.array((*rotate(0,0,yaw,across,away),eye_z-z))) for yaw in (-.1,0,.1))
        for (points,tint),keep in zip(self.leaves,(centre>.3) | (np.maximum(left,right)>.55)):
            if keep:
                panel(self.b,points,tint)
        return self.b


def crown(b,h,base,r,detail,colors):
    """Arching, pinnate date fronds, each with an individual curve and twist."""
    count = (13,19,25)[detail]
    for j in range(count):
        t = j/count
        a = j*2.399+r.uniform(-.239,.227)
        e = Vector((cos(a),sin(a),0))
        side = Vector((-sin(a),cos(a),0))
        reach = (.341+.177*sin(pi*t)-.214*t**5)*h*r.uniform(.773,1.089)
        slope = r.uniform(.456,.712)*h
        bend = (.853-.634*t**1.37)*h
        twist = h*r.uniform(-.097,.096)
        steps = (9,15,23)[detail]
        def point(s):
            # Young central fronds point up. On older outer fronds the
            # stem curves below the crown by its last quarter.
            p = base+e*reach*s+side*twist*s*s
            return p+up*(slope*s-bend*s*s)
        index = r.choice((0,1,1,2,2,3)) if j<count*.72 else r.choice((1,2,2,3))
        if detail==2:
            tube(b.b,[point(k/9) for k in range(10)],h*.003,colors[index+1],4)
        for k in range(steps):
            s,q = k/steps,(k+1)/steps
            p,next_p = point(s),point(q)
            tip = next_p+up*.004*h
            w = h*(.006+.011*(1-s))
            b.leaf([p-w*side,next_p-.713*w*side,tip+.713*w*side,p+w*side],colors[index])
            if k==0:
                continue
            reach_k = h*.094*(sin(pi*(s+.031))**.51)
            for sign in (-1,1):
                delta = reach_k*r.uniform(.77,1.22)
                leaf = delta*(sign*.737*side+(.51+.161*s)*e-up*r.uniform(.266,.741))
                mid = p.lerp(next_p,.667)+leaf*.686+up*(.221*delta)
                end = tip+leaf
                rib = p.lerp(next_p,.136)
                i = index if r.random()<.61 else min(index+1,4)
                b.leaf([rib,mid+(next_p-p)*.429,end,mid-(next_p-p)*.429],colors[i])


def palm(u,v,h,*,z=promenade,detail=1):
    x,d = turia(u,v)
    r = Random(round(937*u+751*v+h*343))
    trunk,leaves = city_parts(),Crown()
    tilt = Vector((r.uniform(-.137,.133),r.uniform(-.067,.062),0))*h
    tones = ['Frond '+tone for tone in frond_colors[r.randrange(3)]]
    def stem(t):
        return tilt*(t*(1.743-.743*t))+up*(h*t)
    rows = []
    n = (6,8,10)[detail]
    for t,w in ((-.041,.054),(.106,.036),(.443,.028),(.847,.027),
                (.939,.043),(1.,.044)):
        rows.append([stem(t)+h*w*Vector((cos(i*2*pi/n),sin(i*2*pi/n),0)) for i in range(n)])
    rings(trunk,rows,'Phoenix bark')
    if detail:
        for j in range(6 if detail==1 else 12):
            t = .093+j*(.123 if detail==1 else .067)
            a = stem(t)
            trunk.tube(a,stem(t+.014),.037*h,'Palm bark ridge',.031*h,7)
        for j in range(13):
            t = j*2.399
            e = Vector((cos(t),sin(t),0))
            p = stem(.927)+e*.041*h
            leaves.b.tube(p,p+e*.047*h-up*.087*h,h*.019,'Palm bark ridge',.004*h,4)
    crown(leaves,h,stem(.976),r,detail,tones)
    trunk.draw('Date palm • trunk',x,d,z)
    ob = leaves.finish(x,d,z).draw('Linden canopy • Phoenix',x,d,z)
    ob['breeze'] = .384
    ob['crown_faces'] = [0.,float(len(ob.data.polygons)),0.,0.,0.]


def palms():
    group('13  •  Palms')
    r = Random(3215)
    for u,v,h in ((-14.886,-23.241,3.493),(-12.461,-30.937,3.347),
                  (-11.137,-33.241,2.166),(1.917,-39.494,3.694),
                  (.154,-42.741,2.389),(5.947,-38.488,3.186),
                  (10.796,-31.219,3.717),(13.924,-25.736,3.636)):
        palm(u,v,h,detail=2)
    for j in range(8):
        for side in (-1,1):
            u = side*(18.49+.23*cos(j*1.281))
            v = 6.431-3.634*j
            if abs(v)<1.341:
                continue
            palm(u,v,r.uniform(2.663,4.183))
        palm(16.891+j*1.972,13.683,r.uniform(1.616,2.562),
             z=promenade+.836)
    for j,u in enumerate((-33.33,-31.06,-28.663,-24.627,-22.488,-19.642,-17.522,
                          -15.01,-12.674,-10.882,-8.446,-6.173,-4.782,1.39,
                          3.947,6.271,7.067,10.674,12.673,14.319,17.119,19.641)):
        h = r.uniform(1.793,2.924) if j%4 else r.uniform(2.436,3.173)
        v = 9.711+r.uniform(-.107,.117)
        # Keep the opera house façade clear between the two groups.
        if 5.413<u<9.811:
            continue
        if 4.463<u<11.896:
            h *= .794
        b = city_parts()
        b.vertical(0,0,.139,.244,.284,milk,n=12)
        b.vertical(0,0,.241,.262,.231,'earth',n=12)
        place(b,'Turia • palm well',u,v)
        palm(u,v,h,z=.256)
    # Two receding rows flank a winding path through the nearer garden.
    for j in range(17):
        v = -42.177-j*3.779
        for side in (-1,1):
            if abs(v+52.381)<5.06:
                continue
            u = avenue(v)+side*r.uniform(2.861,3.441)
            # Open the avenue around the compass rose. Follow the
            # outside of the bend with the taller row of palms.
            if side<0 and 4<=j<=10:
                u -= (1.85,3.24,4.14,4.56,4.31,3.21,1.91)[j-4]
            h = r.uniform(2.554,4.062)
            if (j>=2 or side<0) and v>-88.:
                palm(u,v,h,detail=2 if v> -82.113 else 1)
    for u,v,h in ((-13.615,-49.651,3.015),(-4.127,-51.169,2.628),
                  (-4.456,-55.154,3.167),(-14.47,-53.614,3.58),
                  (-21.681,-37.19,3.416),(-16.457,-42.638,3.93),
                  (3.769,-48.691,3.259),(8.113,-44.678,3.664)):
        palm(u,v,h,detail=2)


garden_tones = {
    'citrus': ('20422d','3c662e','678331','96a83b','bcc755'),
    'myrtle': ('193634','344e30','4e752a','708e38','9fb742'),
    'olive': ('354638','536549','788d53','9faa65','c1c87d'),
    'cypress': ('162f2a','243b2a','354d27','486530','738435'),
    'violet': ('751836','ab0d52','db216e','fa418c','ff82ac'),
    'bracts': ('802046','ad1f69','c32e83','eb479d','ff8fc1'),
    'oleander': ('8c3f44','d04851','ec6f65','f79688','ffd4ad'),
    'saffron': ('995025','cf7120','ed9f30','ffc64d','ffe572'),
    'blossom': ('826044','b68d6f','dbbe98','fce4bc','fff3dc')}
for colors in garden_tones.values():
    for c in colors:
        foliage('Garden '+c,c)
surface('Citrus stem','805939',.78,texture=('503c26',(7,7,1.13),.017))
fruit = 'Valencian orange'
surface(fruit,'ff9d23',.52,texture=('f57413',(11,11,9),.012))


def clump(b,center,w,h,species,r,detail):
    palette = ['Garden '+c for c in garden_tones[species]]
    rows = []
    for j,(z,radius) in enumerate(((-.841,.416),(-.267,.756),(.414,.671),(.816,.334))):
        outline = []
        for i in range(6):
            a = (i+.367*j)*pi/3
            span = w*radius*r.uniform(.746,.971)
            offset = Vector((span*cos(a),span*sin(a),h*(z*.891+.107*cos(3*a))))
            outline.append(center+offset)
        rows.append(outline)
    b.bough(center,(.6*w,.6*w,.62*h),rows,r.choice(palette[:3]))
    for i in range(detail):
        a = i*2.399+r.uniform(-.323,.333)
        z = r.uniform(-.818,.993)
        out = w*sqrt(1.-z*z)
        d = Vector((out*cos(a),out*sin(a),z*h))
        cross = Vector((-sin(a),cos(a),r.uniform(-.294,.411)))
        p = center+d*r.uniform(.494,.731)
        q = p+(d-up*.155*h)*r.uniform(.349,.641)
        m = p.lerp(q,.523)+up*.079*h
        width = w*r.uniform(.134,.257)
        idx = r.choice((1,1,2,3)) if z<0 else r.choice((1,2,2,3,3,4))
        b.leaf([p,m+cross*width,q,m-cross*width],palette[idx])


def canopy(b,label,u,v,z):
    ob = place(b.finish(*turia(u,v),z,axis),'Linden canopy • '+label,u,v,z,smooth=True)
    ob['breeze'] = .317
    # The whole plant belongs to one row of the bake.
    ob['crown_faces'] = [0.,float(len(ob.data.polygons)),0.,0.,0.]


def cypress(u,v,h,*,z=promenade):
    b = city_parts()
    r = Random(round(1361*u+91*v))
    b.vertical(0,0,-.014,h*.464,h*.041,'Citrus stem',h*.027,7)
    place(b,'Cypress • trunk',u,v,z)
    b = Crown()
    lean = r.uniform(.013,.045)
    for j in range(10):
        a = j*2.399
        t = j/9
        w = (1.-t**2)*.039
        p = h*Vector((w*cos(a)+lean*t*t,w*sin(a),.257+.633*t))
        clump(b,p,h*(.126-.093*t**1.874),h*(.173-.057*t),'cypress',r,33)
    canopy(b,'cypress',u,v,z)


def orange(u,v,h,*,z=promenade):
    r = Random(round(1381*u+1167*v))
    b = city_parts()
    shade = Crown()
    split = Vector((0,0,.307*h))
    b.tube((0,0,-.054),split,h*.036,'Citrus stem',.021*h,6)
    tones = r.choice(('citrus','myrtle','olive'))
    for j in range(7):
        t = 2.399*j
        reach = (.227 if j<4 else .164 if j<6 else .014)*h
        p = Vector((reach*cos(t),reach*sin(t),(.526+j*.047)*h))
        b.tube(split,p,h*.016,'Citrus stem',.006*h,5)
        radius = h*r.uniform(.176,.258)
        clump(shade,p,radius,radius*.946,tones,r,112)
        if tones=='citrus':
            for j in range(3):
                t = r.uniform(0,pi*2)
                c = p+radius*Vector((cos(t),sin(t),-.134))
                shade.b.vertical(c.x,c.y,c.z-.039,c.z+.052,.041,fruit,.027,5)
    place(b,'Orange tree • stem',u,v,z)
    canopy(shade,'citrus grove',u,v,z)


def bougainvillea(u,v,h,flower,*,z=promenade):
    b = Crown()
    r = Random(round(663*u+1283*v))
    tones = r.choice(('citrus','myrtle'))
    for j in range(7):
        t = j*2.399
        reach = (.449 if j<5 else .177)*h
        p = Vector((reach*cos(t),reach*.891*sin(t),(.265+.058*j)*h))
        w = h*r.uniform(.281,.431)
        clump(b,p,w,h*.371,tones,r,21)
        if flower is None:
            continue
        for k in range(2):
            a = t+r.uniform(-.711,.691)
            q = p+Vector((w*cos(a)*.573,w*sin(a)*.573,h*r.uniform(.141,.347)))
            radius = r.uniform(.113,.263)*h
            clump(b,q,radius,radius*.718,flower,r,19)
    canopy(b,'bougainvillea',u,v,z)


def flower_border(u,w):
    slope = (front(u+.039)-front(u-.039))/.078
    d = w/hypot(1.,slope)
    return u+slope*d,front(u)-d


def flowers():
    group('13  •  Bougainvillea')
    r = Random(8638)
    colors = ('violet','bracts','oleander',None,'violet','bracts',None,'saffron')
    for j in range(34):
        u = (j-16.5)*.844
        x,y = flower_border(u,r.uniform(2.997,3.383))
        if abs(x-avenue(y))<2.247 or abs(y+27.717)<1.553:
            continue
        w = r.uniform(.716,1.448) if u< -7.417 or u>1.267 else r.uniform(.381,.684)
        flower = r.choice(colors) if u< -7.417 or u>1.267 else 'bracts'
        bougainvillea(x,y,w,flower)
        if j%3:
            a,c = flower_border(u+.376,4.418)
            if abs(a-avenue(c))>2.376 and abs(c+27.717)>1.67:
                bougainvillea(a,c,w*r.uniform(.813,1.239),r.choice(colors))
    for side in (-1,1):
        for j in range(24):
            v = 7.731-j*.991
            if abs(v)<1.846:
                continue
            u = (limit+r.uniform(2.881,3.258))*side
            h = r.uniform(.604,1.148)
            bougainvillea(u,v,h,r.choice(colors))
            if j%4==1:
                cypress(u+.983*side,v,r.uniform(2.147,3.774))
    for j in range(49):
        u = (j-24)*.717
        v = 11.637+.331*sin(j*3.29)
        if -12.417<u<3.21 or 12.116<u<15.334:
            bougainvillea(u,v,r.uniform(.743,1.217),r.choice(colors))
    for j in range(20):
        u = (j-10)*1.367
        if -12.19<u<3.21 or 12.217<u<15.351:
            cypress(u+.148,12.473,r.uniform(1.847,3.021))
    # Alternate the colour of the flowering shrubs along the winding path.
    for side in (-1,1):
        for j in range(53):
            v = -38.206-j*1.037
            if abs(v+52.381)<4.781:
                continue
            u = avenue(v)+side*r.uniform(2.374,2.839)
            h = r.uniform(.479,.993)
            if v>-82.:
                bougainvillea(u,v,h,colors[(j//5+2*side)%len(colors)])


def orchard():
    group('13  •  Orange grove')
    r = Random(4213)
    beds = [(-16.974,-2.866),(-16.88,-7.411),(-18.46,-23.73),(-14.758,-32.641),
            (-13.015,-35.289),(-10.347,-36.81),(.169,-46.712),(3.983,-41.848),
            (6.983,-35.701),(9.369,-36.117),(13.623,-30.168),(18.324,-22.632)]
    for u,v in beds:
        orange(u,v,r.uniform(1.113,2.024))
    cypresses = []
    for j in range(15):
        v = -3.238-j*3.247
        for side in (-1,1):
            if abs(v+27.717)<1.64:
                continue
            u = side*r.uniform(20.74,22.673)
            orange(u,v,r.uniform(1.527,2.847))
            if j%2==0:
                cypresses.append((u+1.119*side,v-.815))
                cypress(*cypresses[-1],r.uniform(2.05,3.894))
    for i in range(16):
        for j in range(12):
            u = (j-7)*3.761+r.uniform(-.89,.833)
            v = -34.784-i*3.673+r.uniform(-.74,.882)
            if abs(u-avenue(v))<4.625 or hypot(u-avenue(-52.381),v+52.381)<5.777:
                continue
            x,d = turia(u,v)
            if abs(x)>23.084 or v> -49.62 and not 12.176<abs(u)<19.661:
                continue
            if r.random()<.21:
                continue
            h = r.uniform(1.626,3.411)
            if u<avenue(v):
                # Carry the grove round the outside of the same palm
                # avenue, leaving the spacing between orange trees intact.
                u -= 4.821*max(0.,min(1.,(v+86.)/7.,(-v-50.)/9.))
            if any(hypot(u-x,v-y)<1.04 for x,y in cypresses):
                u += 1.32 if u<0 else -1.32
            shown = turia(u,v)[1]>-86.
            if shown:
                orange(u,v,h)
            if r.random()<.632:
                spot = u+r.uniform(-.734,.787),v+r.uniform(-1.328,-.631)
                flower = r.choice((None,'violet','bracts',None,'oleander'))
                if shown:
                    bougainvillea(*spot,h*.386,flower)
    for u in (-11.47,-9.413,-7.367,-6.264,-4.122,-2.715):
        orange(u,11.389,r.uniform(1.704,2.66))
    for j in range(10):
        u = 16.767+1.557*j
        bougainvillea(u,12.109,r.uniform(.471,.836),r.choice(('bracts','violet','oleander')),
                     z=promenade+.836)


def path_light(u,v,z,high=False,power=None):
    """One real light serves a few neighbours. Every glass keeps its own glow."""
    b = city_parts()
    h = .966 if high else .436
    lathe(b,0,0,[(0,.07),(.086,.053),(h*.76,.031),(h*.824,.054)],frame,8)
    if high:
        b.tube((0,0,h*.806),(.041,0,h*1.031),.023,dark,n=6)
        b.tube((-.099,0,h*.976),(.172,0,h*1.014),.056,rim,.021,8)
        b.block(.026,0,h-.054,.153,.053,.046,'Wall light')
    else:
        b.vertical(0,0,h*.81,h,.038,'Wall light',.061,7)
        b.vertical(0,0,h,h+.031,.063,dark,.047,7)
    place(b,'Garden • path lights',u,v,z)
    power = (3.189 if high else 1.287) if power is None else power
    if power:
        lamp('Warm paving',xyz(*turia(u+.085,v-.039),z+.736*h),power,.167,'ffc16a')


def bench(u,v,z,a=0.):
    b = city_parts()
    for side in (-1,1):
        b.block(side*.271,0,.063,.086,.229,.133,rim)
        b.block(side*.271,-.129,.185,.032,.029,.215,frame)
    for j in range(5):
        b.block(0,(j-2)*.047,.143,.743,.041,.032,'Oak wall')
    for j in range(3):
        b.block(0,-.111,.184+.046*j,.707,.034,.041,'Oak wall')
    place(b,'Garden • teak bench',u,v,z,a)


def walks():
    group('14  •  Passeig dels Xiprers')
    r = Random(617)
    paths = []
    def walkers(u,v,n,z=.151):
        paths.append((*turia(u,v),z,n))
    for i in range(23):
        u = (i-11)*1.284+r.uniform(-.28,.251)
        x,y = flower_border(u,r.uniform(.638,1.527))
        walkers(x,y,r.choice((1,1,2,2,3)))
        if i%3==1:
            x,y = flower_border(u+.361,1.689)
            bench(x,y,.149,atan2(front(u+.08)-front(u-.08),.16))
        if i%3==2 and not -9.73<u< -5.406:
            x,y = flower_border(u-.474,1.841)
            path_light(x,y,.153)
    for side in (-1,1):
        for j in range(5):
            walkers(side*(9.461+1.186*j),r.uniform(-.236,.27),r.choice((1,2)),.116)
        for j in range(17):
            v = 7.729-1.454*j
            u = limit+r.uniform(.621,1.361)
            walkers(u*side,v,r.choice((1,2,2,3)))
        for j in range(6):
            v = 6.799-j*4.361
            path_light((limit+1.818)*side,v,.152,True)
            bench((limit+1.717)*side,v-1.067,.153,side*pi/2)
        for j in range(3):
            u = side*(19.741+3.552*j)
            walkers(u,.023,2,.132)
    for i in range(23):
        u = i*1.276-14.21
        walkers(u,9.128,r.choice((1,2)))
    for i in range(27):
        v = -36.637-i*1.867
        walkers(avenue(v)+r.uniform(-.564,.534),v,r.choice((1,1,2,2,3)),.143)
    for j in range(12):
        v = -39.274-j*4.17
        if abs(v+52.381)>4.888:
            for side in (-1,1):
                u = avenue(v)+side*1.381
                path_light(u,v,.141,j%3==0,None if j%3==0 else 2.6 if (j+(side>0))%2 else 0)
                if j%3==1:
                    d = v+.817
                    angle = atan2(.16,avenue(d+.08)-avenue(d-.08))
                    bench(avenue(d)+side*1.351,d,.137,angle+(pi if side<0 else 0))
    v = -52.381
    for i in range(6):
        t = i*pi/3
        w = avenue(v)+4.083*cos(t)
        d = v+4.083*sin(t)
        path_light(w,d,.15,True,6.2 if i%2==0 else 0)
        t += .154
        bench(avenue(v)+4.013*cos(t),v+4.013*sin(t),.15,t+pi/2)
    strollers('Turia • visitors',328,paths,('42657a','df5d32','eee0c1','ae2b1f',
              '234451','375250','ffac32','bf6544','66656b','f4cda1','862f51'),.251)
    # Gentle evening pools of light along the foliage and the museum steps.
    for u in (-15.876,-10.447,-6.349,-2.193,1.913,11.885,14.173):
        wash('Palm wash',(u,9.11,.511),(u,11.193,1.441),7.741,1.113,'ffb35b')
    for u in (-13.2,-10.45,-8.41,-1.42,1.337,3.226,5.847,8.463,11.492):
        x,y = flower_border(u,2.047)
        p,q = flower_border(u,3.553)
        wash('Bougainvillea',(x,y,.411),(p,q,.649),3.789,.814,'ffd08d')


hemisferic()
pool()
caiacs()
banks()
opera_house()
ciutat()
micalet()
blue_dome()
museum()
winter_garden()
pool_edge()
plaza()
palms()
flowers()
orchard()
walks()

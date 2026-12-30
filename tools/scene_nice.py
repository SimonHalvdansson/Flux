"""Nice • a slice of the Promenade des Anglais from the Baie des Anges.

The two wings of the palace are laid out from its southeast rotunda.
Local u runs east along the sea, v is inland along the rue de Rivoli.
"""
from math import hypot, radians
from random import Random
from city_districts import District
from civic import arch, archivolt, frieze, lathe, palm_stem, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments

incline=11.931
distance=232.217
eye=xyz(0,-distance*cos(radians(incline)),4.321+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=490)
import backdrop as bd
hotel=(.127,3.147)
axis=radians(-49.4)
level=.931


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(u,v,z=0):
    return *move(*hotel,axis,u,v),level+z


def street(x,d):
    return move(0,0,-axis,x-hotel[0],d-hotel[1])


def draw(p,name,u=0,v=0,z=0,a=0):
    return p.draw(name,*site(u,v,z),axis+a)


def panel(p,x,y,z,w,L,h,m):
    p.block(x,y,z+h*.5,w,L,h,m)


def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def oval(p,x,y,z,w,d,h,m,n=10):
    lathe(p,x,y,[(z+h*t,r*w) for t,r in [(-1,.114),(-.742,.707),
          (-.317,.941),(.231,.977),(.767,.633),(.992,.129)]],m,n,stretch=d/w)


def ease(t):
    s=min(1,max(0,t))
    return s*s*(3-2*s)


def bond(name,light,dark,w,h,stone=True):
    m=city_bond(surface(name,light,.733,texture=(dark,(1.713,2.367,2.193),.022)),stone)
    brick=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    brick.inputs['Brick Width'].default_value=w
    brick.inputs['Row Height'].default_value=h
    brick.inputs['Mortar Size'].default_value=h*.042
    return m


surface('Pale stone','f4e9d0',.718,texture=('c0b09e',(.773,1.812,.723),.017))
surface('Lime','fff8df',.691,texture=('dfd3bb',(.831,.922,1.761),.019))
surface('Carved stone','e1d1b2',.671,texture=('a68f74',(1.313,.917,1.273),.026))
surface('Paving','cebdb0',.731,texture=('aa8762',(2.821,2.514,1.612),.017))
surface('Lead','426477',.521,.573,('233340',(.589,.911,.673),.013))
surface('Seams','7996a4',.411,.463,('476574',(.571,.723,.614),.014))
surface('Leaf gold','fada78',.342,.573,('bf7715',(.843,.758,1.172),.009),glow=.137)
surface('Old copper','62847d',.418,.371,('304d4e',(.783,.724,1.417),.016))
surface('Dark bronze','584840',.433,.51,('302323',(.819,1.316,.934),.013))
surface('Wrought iron','46474d',.417,.677,('171b23',(.873,.661,1.337),.011))
surface('Teak','8f5034',.716,texture=('592d21',(2.616,4.619,.373),.016))
surface('Oak','533427',.731,texture=('2a2024',(2.177,3.768,.476),.017))
surface('Lime frame','f7f1d8',.683,texture=('cbb593',(.651,.791,.573),.019))
surface('Lantern','ffe291',.337,glow=3.418)
surface('Warm glass','f9a845',.34,.194,('a55524',(.782,1.743,.415),.012),glow=1.641)
surface('Gallery glass','35465a',.461,.193,('1e2232',(.423,.673,1.171),.008))
surface('Linen','fffbec',.737,texture=('d9caa3',(1.643,.697,.837),.027))
surface('Ivory','fff9ed',.611,texture=('e7d8cb',(.618,1.451,1.611),.018))
surface('Cornice','fff1d4',.631,texture=('d9be9b',(.716,1.328,.914),.029))
surface('Limestone','fff4e7',.698,texture=('d5b9a3',(.876,1.736,1.114),.017))
surface('Steel glass','6d8999',.276,.41,('23374e',(1.769,2.843,.873),.009))
surface('Salmon','ffb594',.689,texture=('d37b63',(.393,.613,.811),.024))
surface('Mandarin','f9995e',.713,texture=('c55233',(.633,.581,.677),.019))
surface('Ochre','ffc568',.742,texture=('d27f33',(.557,.661,.714),.019))
surface('Biscuit','ffe5b6',.732,texture=('cd9867',(.719,.671,.615),.019))
surface('Lemon','ffdc91',.717,texture=('daaa57',(.729,.683,.616),.018))
surface('Blue wash','9aceec',.726,texture=('5d91b7',(.517,.623,.72),.017))
surface('Rose','e68872',.716,texture=('bf5037',(.561,.478,.717),.023))
surface('Sea green','68af9f',.736,texture=('367769',(.516,.644,.731),.019))
surface('Red cloth','db5241',.717,texture=('a32a28',(.613,.851,1.767),.022))
surface('Teal','2c7a81',.695,texture=('1b4851',(.731,.521,1.843),.026))
surface('Stucco','fffaf3',.647,texture=('ddd5d4',(1.117,1.393,1.761),.014))
surface('Moulding','fffaed',.613,texture=('d7bdad',(1.741,1.96,1.221),.013))
surface('Empire','6a777e',.378,.61,('273a40',(1.347,1.761,.471),.013))
surface('Verdigris','86cebd',.398,.37,('438f84',(.877,1.661,1.381),.019))
surface('Mint','afe5ce',.447,.376,('76b7a9',(2.333,2.141,.736),.014))
surface('Porphyry','bea092',.694,texture=('8a6a6a',(1.712,1.741,1.661),.012))
surface('Rose tiles','ffa6ab',.511,.163,('be5166',(.651,.713,.511),.024))
surface('Rose rib','ffbbc1',.438,.237,('ea7a83',(1.224,1.811,3.441),.009))
surface('Deep rose','df7487',.641,.171,('903e58',(1.244,1.131,.774),.024))
surface('Roman tile','db734a',.723,texture=('a33d2a',(1.326,3.434,6.146),.028))
city_bond(city_material('Roman tile'),course=.081)
surface('Ridge tile','ef936d',.671,texture=('c14428',(.846,3.317,7.421),.013))
surface('Glazing','40536b',.284,.373,('183247',(1.418,4.341,2.311),.006))
surface('Blue chair','378ee1',.484,.264,('1544ae',(1.437,1.798,2.721),.011))
surface('Gilt letters','ffe380',.279,.479,('e5a942',(1.411,1.244,.373),.009),glow=.937)
surface('Lawn','849956',.831,texture=('537433',(4.418,3.863,.412),.017))
surface('Boulevard','7d8191',.783,texture=('565766',(3.617,3.142,.471),.012))
surface('Promenade','ddcab4',.721,texture=('a48c8a',(2.873,1.411,.365),.019))
surface('Shingle','d0b9a6',.739,texture=('826f6e',(11.041,11.083,4.763),.043))
bond('Limestone blocks','ead6c1','b39a82',.671,.346)
bond('Rusticated','fffaf0','dacabc',.771,.271)


def patch(p,x,y,z,w,L,m):
    p.add([(x+s*.5*w,y+t*.5*L,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],m)


group('09  •  Baie des Anges')
# The shallows turn turquoise approaching the pebble beach. Use the
# same inland vector for the shader, the shingle and each wave crest.
nt=material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value=.026
shader=nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value=.128
shader.inputs['Metallic'].default_value=.327
shader.inputs['Specular IOR Level'].default_value=.351
ramp=shader.inputs['Base Color'].links[0].from_node
ramp.color_ramp.elements[0].color=color('0b485f')
ramp.color_ramp.elements[1].color=color('1a7da5')
pos=nt.nodes.new('ShaderNodeNewGeometry')
along=nt.nodes.new('ShaderNodeVectorMath')
along.operation='DOT_PRODUCT'
along.inputs[1].default_value=xyz(-sin(axis),cos(axis),0)
nt.links.new(pos.outputs['Position'],along.inputs[0])
tide=nt.nodes.new('ShaderNodeMapRange')
tide.inputs['From Min'].default_value=-31
tide.inputs['From Max'].default_value=-12
tide.inputs['To Max'].default_value=.71
nt.links.new(along.outputs['Value'],tide.inputs['Value'])
mix=nt.nodes.new('ShaderNodeMixRGB')
nt.links.new(tide.outputs[0],mix.inputs[0])
nt.links.new(ramp.outputs[0],mix.inputs[1])
mix.inputs[2].default_value=color('43c7c2')
nt.links.new(mix.outputs[0],shader.inputs['Base Color'])
foam=nt.nodes.new('ShaderNodeAttribute')
foam.attribute_name='Foam'
grain=nt.nodes.new('ShaderNodeTexNoise')
grain.inputs['Scale'].default_value=5.47
grain.inputs['Detail'].default_value=3.117
grain.inputs['Roughness'].default_value=.61
nt.links.new(pos.outputs['Position'],grain.inputs[0])
mask=nt.nodes.new('ShaderNodeMapRange')
mask.interpolation_type='SMOOTHSTEP'
mask.inputs['From Min'].default_value=.229
mask.inputs['From Max'].default_value=.596
nt.links.new(grain.outputs['Fac'],mask.inputs[0])
blend=nt.nodes.new('ShaderNodeMath')
blend.operation='MULTIPLY'
nt.links.new(foam.outputs['Fac'],blend.inputs[0])
nt.links.new(mask.outputs[0],blend.inputs[1])
white=nt.nodes.new('ShaderNodeBsdfDiffuse')
white.inputs['Color'].default_value=color('e9fcfa')
surf=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(blend.outputs[0],surf.inputs[0])
nt.links.new(shader.outputs[0],surf.inputs[1])
nt.links.new(white.outputs[0],surf.inputs[2])
nt.links.new(surf.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
bubbles=[]
seawall=-10.147


def shore(u):
    return -15.453+.31*cos(.576*u)+.241*sin(.862*u)+.12*sin(1.757*u+.147)


def shore_height(u,v):
    t=(v-shore(u))/(seawall-shore(u))
    return .042+.376*t+.249*ease(t/.521)+.036*sin(.786*u+2.718*v)*t


def beach(i,j):
    u=(i-228)*.334
    v=shore(u)-1.266+(seawall+.041-shore(u)+1.266)*j/17
    return xyz(*site(u,v,shore_height(u,v)-level))


def pavement(i,j):
    u=-75.41+i*.937
    # The paving ends behind the blocks of the Buffa, and just inland of the
    # promenade where that runs on towards the airport.
    end=max(9.3,(33.4-site(u,0)[1])/cos(axis))
    x,d,z=site(u,seawall+(end-seawall)*j/81)
    return xyz(x,d,z)


def waves(i,j):
    x=(i-214)*.277
    end=hotel[1]+((x-hotel[0])*sin(axis)-12.821)/cos(axis)
    t=1-j/512
    d=end-t*(end+114.453)*(.457+.543*t)
    u,v=street(x,d)
    phase=.634*sin(.624*u+.26*v)+.437*cos(.671*u-1.432*v)
    z=.021*cos(.477*u+2.363*v+phase)+.017*sin(1.217*u-2.61*v+1.168*phase)
    z+=.008*sin(3.486*u+5.146*v+.717*sin(1.263*u))+.004*sin(8.113*v-2.14*u)
    distance_out=shore(u)-v
    swell=.733+.317*cos(1.341*u+.877*v)
    q=distance_out+.119*sin(1.417*u)+.107*cos(.954*u+1.914*v)
    # A scalloped swash followed by interrupted crests. The outer
    # breakers move independently of the shape of the pebble beach.
    wash=ease(1.681-3.347*abs(q-.658))*(.817+.207*sin(3.47*u+.71*v))
    crest=distance_out+.394*sin(.728*u)+.156*cos(1.173*u+.43*v)
    wash+=.487*ease(1.866-4.101*abs(crest-2.078))*swell*swell
    wash+=.227*ease(1.631-3.616*abs(crest-4.113+.471*sin(u*.493)))*swell*swell
    bubbles.append(min(1.,wash*1.26))
    z*=.241+.817*ease((distance_out-.414)/6.814)
    return xyz(x,d,z+.018*wash)


grid_mesh('Fine shingle',456,17,beach,'Shingle')
grid_mesh('Bank',164,81,pavement,'Paving')
bay=grid_mesh('Baie des Anges • mer',428,512,waves,'Fjord')
bay.data.attributes.new(name='Foam',type='FLOAT',domain='POINT').data.foreach_set('value',bubbles)
p=city_parts()
panel(p,0,seawall+.07,-.874,150,.19,.891,'Limestone blocks')
panel(p,0,seawall-.034,-.051,150,.164,.098,'Cornice')
draw(p,'Promenade • perré')


group('10  •  Promenade des Anglais')
p=city_parts()
patch(p,0,-9.143,.011,149,2.041,'Promenade')
patch(p,0,-5.916,.013,149,4.376,'Boulevard')
patch(p,0,-8.461,.018,149,.657,'Teal')
patch(p,0,-5.867,.02,149,.881,'Pale stone')
patch(p,0,-5.867,.024,149,.753,'Lawn')
patch(p,4.413,14.427,.016,2.107,36.31,'Boulevard')
for i in range(-59,60):
    for v in (-4.54,-7.17,-8.471):
        patch(p,i*1.231,v,.025,.473,.036,'Lime')
for v in (-3.811,-5.331,-6.393,-8.017,-8.756):
    patch(p,0,v,.021,149,.071,'Lime')
for u in (-36.317,-18.377,4.416,21.117,37.241):
    patch(p,u,-5.866,.027,1.919,1.089,'Boulevard')
    for i in range(13):
        patch(p,u-.35,-4.141-i*.294,.031,1.024,.164,'Ivory')
    for v in (-3.971,-7.917):
        patch(p,u,v,.033,1.316,.068,'Ivory')
for i in range(7):
    patch(p,3.613+i*.271,-2.831,.027,.133,.941,'Ivory')
draw(p,'Marble tiles • Promenade')


group('11  •  Le Negresco')
windows=Random(6814)
glass=['Glazing','Steel glass','Gallery glass','smoke','honey','amber','curtain']
def cupola(p,x,y,z,r,h,m,trim,count=12):
    rows=[(z+h*sin(j*pi/15),r*cos(j*pi/15)) for j in range(8)]
    lathe(p,x,y,rows,m,count*2)
    lathe(p,x,y,[(z-h*.054,r*1.011),(z+h*.079,r*1.027)],trim,count*2)
    for j in range(count):
        a=j*2*pi/count
        for (Z,R),(H,Q) in zip(rows,rows[1:]):
            rail(p,x+R*cos(a),y+R*sin(a),Z,x+Q*cos(a),y+Q*sin(a),H,.012*r,trim,4)


def finial(p,x,y,z,h):
    lathe(p,x,y,[(z,.146*h),(z+.237*h,.183*h),(z+.311*h,.093*h),
          (z+.533*h,.123*h),(z+h,.017*h)],'Pale stone',7)
    oval(p,x,y,z+h*.839,h*.076,h*.076,h*.088,'Leaf gold',6)


def statue(p,x,y,z,h,kind=0):
    # A robed figure extends one arm from the pavilion.
    m='Moulding'
    attire='Ivory' if kind%2 else 'Stucco'
    side=1 if kind%2 else -1
    rows=[]
    for a,w,u,tilt in [(.012,.194,0,0),(.087,.162,-.021,-.023),
                       (.347,.119,.029,.024),(.531,.104,.022,.038),
                       (.692,.128,-.021,.063),(.741,.143,-.016,.026),(.794,.083,0,.012)]:
        row=[]
        for j in range(12):
            t=j*pi/6+tilt
            r=w*(1 if j%2 else .774)
            row.append((x+h*(u*side+r*cos(t)),y+h*(.711*r*sin(t)+tilt*.413),z+a*h))
        rows.append(row)
    rings(p,rows,attire)
    lathe(p,x,y-.026*h,[(z+t*h,r*h) for t,r in
          [(.768,.039),(.819,.064),(.899,.069),(.933,.044),(.942,.016)]],m,8)
    if kind==2:
        lathe(p,x,y,[(z+.897*h,.087*h),(z+.937*h,.083*h),(z+.969*h,.053*h)],m,7)
    for s in (-1,1):
        joint=(x+s*.174*h,y-.048*h,z+h*(.62 if s==side else .567))
        hand=(x+(s*.241 if s==side else 0)*h,y-.134*h,z+h*(.744 if s==side else .578))
        p.tube((x+s*.091*h,y,z+.714*h),joint,.067*h,m,.059*h,n=6)
        p.tube(joint,hand,.057*h,m,.039*h,n=6)
    p.block(x,y-.021*h,z+.013*h,.357*h,.253*h,.068*h,m)


def palissade(p,x,y,z,w,h,style):
    # Slender dark rails on the upper stories, carved returns on the
    # continuous lower balcony. The sill projects beyond the shutter.
    stone=style=='stone'
    m='Moulding' if stone else 'Empire'
    step=.071 if stone else .093
    n=max(2,round(w/step))
    c=.031 if stone else .016
    panel(p,x,y-.076,z-.061,w+.079,.236,.057,'Moulding')
    if stone:
        panel(p,x,y-.117,z-.136,w+.043,.131,.081,'Stucco')
    panel(p,x,y-.163,z+h-.033,w+.049,.071,.037,m)
    for i in range(n+1):
        u=x+w*(i/n-.5)
        panel(p,u,y-.161,z-.014,c,.034,h-.026,m)
        if stone and i%2==0:
            panel(p,u,y-.161,z+.057,.057,.066,.071,'Moulding')
    for s in (-1,1):
        panel(p,x+s*w*.5,y-.092,z+h-.029,c,.137,.033,m)


def french(p,x,y,z,w,h,*,curve=0,guard=None,trim='Moulding',lux=None):
    tone=lux or windows.choice(glass)
    if curve:
        arch(p,x,y-.019,z-.046,w+.087,h+.091,curve+.033,trim,8)
        arch(p,x,y-.034,z,w,h,curve,tone,8)
        panel(p,x,y-.044,z+h-.011,.091,.061,.103,'Stucco')
    else:
        pane(p,x,y-.018,z-.041,w+.077,h+.082,trim)
        pane(p,x,y-.034,z,w,h,tone)
        panel(p,x,y-.057,z+h+.016,w+.107,.077,.054,'Moulding')
    pane(p,x,y-.041,z,.023,h,'Lime frame')
    pane(p,x,y-.044,z+h*.689,w,.026,'Lime frame')
    if guard:
        palissade(p,x,y,z,w+.097,.174 if guard=='iron' else .216,guard)
    else:
        panel(p,x,y-.041,z-.056,w+.093,.116,.057,'Limestone')


def pilaster(p,x,y,z,h,r=.064):
    lathe(p,x,y,[(z+v,r*w) for v,w in [
          (0,1.611),(.087,1.521),(.137,1.194),(.191,1.117),(h-.161,.928),
          (h-.131,1.382),(h-.037,1.717),(h,1.713)]],'Moulding',8)
    panel(p,x,y,z+h-.054,r*3.416,r*3.422,.069,'Stucco')
    for s in (-1,1):
        rail(p,x+s*r*1.144,y,z+h-.091,x+s*r*1.144,y-r*1.536,z+h-.091,
             r*.668,'Moulding',5)


def storey(p,x,y,w,i,rich=True):
    z=(1.749,2.693,3.623,4.539)[i]
    h=(.637,.641,.637,.617)[i]
    french(p,x,y,z,w,h,curve=.141 if i==3 else 0,
           guard='iron' if i in (1,2) else None)
    if rich and i in (0,3):
        if i==0:
            for s in (-1,1):
                panel(p,x+s*(w*.5+.027),y-.044,z,.056,.064,h,'Moulding')
        else:
            archivolt(p,x,y-.063,z+h-.141,w*.498,.151,.044,.076,'Moulding',7)


def entry(p,x,y,w,bright=None):
    arch(p,x,y-.014,.094,w+.087,1.244,.373,'Moulding',8)
    arch(p,x,y-.042,.094,w,1.209,.347,bright or windows.choice(
         ('Warm glass','Glazing','Gallery glass','honey','amber')),9)
    pane(p,x,y-.056,.913,w,.043,'Dark bronze')
    for s in (-1,0,1):
        pane(p,x+s*w*.31,y-.047,.117,.027,.796,'Dark bronze')
    archivolt(p,x,y-.091,.951,w*.5,.356,.062,.096,'Stucco',9)
    panel(p,x,y-.087,1.283,.134,.079,.137,'Stucco')


def lucarne(p,x,y,z,w,round_top=False):
    panel(p,x,y+.178,z,w+.163,.492,.593,'Stucco')
    french(p,x,y-.071,z+.049,w,.446,curve=.091)
    for s in (-1,1):
        panel(p,x+s*(w*.5+.037),y-.081,z+.036,.054,.124,.493,'Moulding')
    if round_top:
        arch(p,x,y-.08,z+.522,w+.123,.238,.216,'Moulding',9)
        archivolt(p,x,y-.143,z+.527,w*.5+.074,.211,.051,.241,'Lime',8)
    else:
        polygon(p,[(x-w*.89,z+.531),(x+w*.89,z+.531),(x,z+.757)],
                y-.107,.263,'Moulding')
        for s in (-1,1):
            rail(p,x+s*(w*.5+.123),y-.118,z+.511,x,y-.119,z+.746,.037,'Ivory')
    panel(p,x,y-.083,z+.496,w+.193,.173,.058,'Lime')


def urn(p,x,y,z,h):
    lathe(p,x,y,[(z+u*h,v*h) for u,v in [(0,.137),(.116,.161),(.239,.074),(.37,.197),
          (.51,.193),(.686,.124),(.71,.176),(.776,.147),(.783,.051)]],'Moulding',9)
    p.vertical(x,y,z+.77*h,z+h,.081*h,'Leaf gold',.011*h,n=6)
    for s in (-1,1):
        oval(p,x+s*.186*h,y,z+.473*h,.064*h,.067*h,.123*h,'Ivory',6)


group('12  •  La rotonde')
def crown(p):
    # Letter strokes follow the drum in plan. Attach the dark stems
    # behind each gilt letter, so that the sign also reads in sunlight.
    paths={
        'L': [[(0,1),(0,0),(.69,0)]],
        'E': [[(.7,1),(0,1),(0,0),(.7,0)],[(0,.51),(.551,.51)]],
        'N': [[(0,0),(0,1),(.7,0),(.7,1)]],
        'G': [[(.711,.81),(.55,1),(.19,1),(0,.761),(0,.19),(.19,0),(.62,0),(.711,.16),
              (.711,.414),(.384,.414)]],
        'R': [[(0,0),(0,1),(.521,1),(.717,.806),(.663,.606),(.514,.491),(0,.491)],
              [(.322,.491),(.774,0)]],
        'S': [[(.69,.846),(.536,1),(.163,1),(0,.793),(.077,.627),(.658,.39),
              (.717,.173),(.586,0),(.134,0),(-.011,.186)]],
        'C': [[(.704,.846),(.579,1),(.153,1),(0,.804),(0,.182),(.147,0),(.571,0),(.704,.14)]],
        'O': [[(.016,.163),(0,.79),(.151,1),(.54,1),(.694,.833),(.718,.193),
              (.567,0),(.137,0),(.016,.163)]]}
    h=.276
    for i,ch in enumerate('LE NEGRESCO'):
        for path in paths.get(ch,()):
            def letter(t,r):
                a=pi*.25+(i-5+t[0]-.343)*h/2.194
                return r*sin(a),-r*cos(a),5.564+t[1]*h
            for v,w in zip(path,path[1:]):
                p.tube(letter(v,2.303),letter(w,2.303),.025,'Dark bronze',n=5)
                p.tube(letter(v,2.343),letter(w,2.343),.021,'Gilt letters',n=5)


p=city_parts()
radius=2.167
lathe(p,0,0,[(.038,2.071),(1.433,2.136),(1.594,2.143),(5.436,radius)],'Stucco',48)
for z,r,h,m in [(0,2.214,.134,'Carved stone'),(.132,2.171,.111,'Moulding'),
                (1.348,2.208,.071,'Moulding'),(1.416,2.23,.188,'Ivory'),
                (1.589,2.324,.101,'Moulding'),(4.237,2.19,.074,'Pale stone'),
                (4.291,2.247,.168,'Moulding'),(5.217,2.193,.116,'Moulding'),
                (5.311,2.304,.139,'Stucco'),(5.417,2.336,.081,'Verdigris'),
                (5.489,2.203,.084,'Lime'),(5.555,2.189,.323,'Empire'),
                (5.877,2.224,.053,'Leaf gold'),(5.912,2.271,.069,'Mint')]:
    p.vertical(0,0,z,z+h,r,m,n=48)
crown(p)
draw(p,'Negresco • rotonde')


# The main door occupies three bays on the bisector of both wings.
for i in range(-5,6):
    a=pi*.25+i*pi/10
    p=city_parts()
    y=-radius
    if abs(i)>1:
        entry(p,0,y+.041,.481)
    for k in range(4):
        storey(p,0,y,.356,k)
    if i<5:
        pilaster(p,.342,y+.011,1.694,2.591,.081)
        panel(p,.342,y-.026,4.441,.104,.093,.793,'Stucco')
    palissade(p,0,y,1.753,.703,.216,'stone')
    palissade(p,0,y,4.549,.546,.179,'iron')
    draw(p,'Negresco • travée',a=a)


p=city_parts()
lathe(p,0,0,[(0,2.177),(.041,2.244),(.069,2.266),(.141,2.224)],'Verdigris',48)
profile=[(.12,2.216),(.24,2.164),(.763,2.121)]
for j in range(1,13):
    phi=1.481*j/12
    profile.append((.763+2.121*sin(phi),2.121*cos(phi)))


def dome_ring(z,r):
    # Keep the raised ribs and tile laps on a single skin. Slender
    # tubes clipping the dome baked the inside of the ribs in shadow.
    arc=min(.041,.019/r)
    points=[]
    for j in range(30):
        a=j*pi/15
        for offset,lift in ((-arc,0),(0,.018),(arc,0),(pi/30,0)):
            points.append(((r+lift)*cos(a+offset),(r+lift)*sin(a+offset),z))
    return points


for (z,r),(Z,R) in zip(profile,profile[1:]):
    lip=(z+.039*(Z-z),r+.039*(R-r))
    lo,mid,hi=dome_ring(z,r),dome_ring(*lip),dome_ring(Z,R)
    for i in range(len(lo)):
        j=(i+1)%len(lo)
        if i%4<2:
            p.add([lo[i],lo[j],hi[j],hi[i]],[(0,1,2,3)],'Rose rib')
        else:
            p.add([lo[i],lo[j],mid[j],mid[i]],[(0,1,2,3)],'Deep rose')
            p.add([mid[i],mid[j],hi[j],hi[i]],[(0,1,2,3)],'Rose tiles')
lathe(p,0,0,[(2.771,.491),(2.819,.617),(2.913,.621),(2.991,.486)],'Verdigris',24)
p.vertical(0,0,2.981,3.341,.431,'Glazing',n=14)
for j in range(14):
    a=j*pi/7
    x,y=.419*cos(a),.419*sin(a)
    p.vertical(x,y,2.977,3.413,.039,'Mint',.027,n=6)
    if j%3==0:
        p.vertical(x,y,3.011,3.38,.069,'honey',n=6)
cupola(p,0,0,3.343,.531,.267,'Verdigris','Mint',10)
p.vertical(0,0,3.61,4.574,.024,'Empire',.016,n=6)
p.vertical(0,0,4.563,4.649,.039,'Leaf gold',.017,n=6)
draw(p,'Negresco • coupole rose',0,0,5.924)
tricolour('Negresco • tricolore',*site(0,0,10.473),.927,
          ['194e9d','fff7ec','e24540'],.197,vertical=True)


for i in range(-4,5):
    p=city_parts()
    a=pi*.25+i*pi/8
    y=-2.18
    panel(p,0,y+.152,6.026,.556,.406,.141,'Verdigris')
    rail(p,0,y+.14,6.441,0,y-.052,6.441,.232,'Glazing',14)
    rail(p,0,y-.061,6.253,0,y-.061,6.636,.016,'Verdigris')
    rail(p,-.194,y-.061,6.446,.193,y-.061,6.446,.017,'Mint')
    archivolt(p,0,y-.091,6.441,.204,.212,.056,.177,'Mint',15,0,2*pi)
    archivolt(p,0,y-.067,6.441,.26,.269,.043,.177,'Verdigris',11)
    for s in (-1,1):
        panel(p,s*.224,y-.017,6.101,.083,.164,.316,'Verdigris')
        oval(p,s*.271,y-.063,6.164,.086,.043,.097,'Mint',7)
    finial(p,0,y+.016,6.688,.186)
    draw(p,'Negresco • œil-de-bœuf',a=a)


# The bronze-and-glass porte-cochère fans out over the drop-off.
p=city_parts()
for i in range(4):
    panel(p,0,-2.417+.064*i,.019+.038*i,2.331-.076*i,.909-.124*i,.041,'Carved stone')
arch(p,0,-2.166,.153,1.929,1.339,.491,'Empire')
arch(p,0,-2.181,.159,1.711,1.271,.447,'Warm glass')
archivolt(p,0,-2.233,.977,.897,.457,.085,.381,'Dark bronze')
for i in range(-2,3):
    x=i*.313
    panel(p,x,-2.207,.153,.053,.066,1.193-.211*(i/2)**2,'Dark bronze')
    panel(p,x,-2.241,.173,.017,.021,1.147-.211*(i/2)**2,'Leaf gold')
panel(p,0,-2.234,.176,1.663,.051,.084,'Empire')
panel(p,0,-2.243,.917,1.677,.041,.048,'Dark bronze')
for a in (.483,1.063,2.089,2.664):
    rail(p,0,-2.229,.93,.823*cos(a),-2.229,.956+.427*sin(a),.021,'Dark bronze')
for s in (-1,1):
    pilaster(p,s*.996,-2.011,.124,1.307,.099)
    p.vertical(s*1.117,-3.314,.017,1.381,.037,'Dark bronze',n=6)
    rail(p,s*1.114,-3.276,.864,s*1.231,-3.681,1.264,.023,'Dark bronze')
    p.vertical(s*1.117,-3.312,.057,.341,.081,'Empire',.067,n=6)
    oval(p,s*1.109,-3.357,1.044,.073,.081,.101,'Lantern',7)
    panel(p,s*.717,-2.211,.719,.051,.064,.046,'Leaf gold')


def awning(u,t):
    return u*(1.077+.354*t),-1.931-t*(1.841-.343*u*u),1.377+.161*(1-u*u)-.148*t


for j in range(16):
    s=(j-8)/8
    t=s+.125
    x,y,z=awning(s,1)
    X,Y,Z=awning(t,1)
    p.add([awning(s,0),awning(t,0),(X,Y,Z),(x,y,z),(x,y,z-.094),(X,Y,Z-.094)],
          [(0,3,2,1),(3,4,5,2)],'Leaf gold' if j%2==0 else 'Warm glass')
    rail(p,*awning(s,0),x,y,z,.021,'Empire')
    rail(p,x,y,z,X,Y,Z,.031,'Empire')
    rail(p,x,y,z-.094,X,Y,Z-.094,.021,'Leaf gold')
draw(p,'Negresco • marquise',a=pi*.25)


group('13  •  Pavillons de la Promenade et de Rivoli')
def wing(width,a,s,front=False):
    p=city_parts()
    bays=15 if front else 13
    step=(width-.376)/bays
    # One taller three-bay pavilion stands forward of each long wing.
    # The side wing returns round the hotel garden.
    L=4.218 if front else 4.016
    panel(p,0,L*.5,.017,width,L,1.491,'Rusticated')
    panel(p,0,L*.5,1.483,width,L,3.91,'Stucco')
    for z,h,y,m in [(0,.153,.096,'Carved stone'),(1.384,.158,.127,'Stucco'),
                    (1.517,.126,.191,'Moulding'),(4.193,.191,.127,'Moulding'),
                    (4.351,.097,.193,'Ivory'),(5.24,.127,.107,'Stucco'),
                    (5.342,.154,.176,'Moulding'),(5.47,.058,.211,'Verdigris')]:
        panel(p,0,L*.5,z,width+y, L+2*y,h,m)
    frieze(p,0,L*.5,[(5.503,width+.064,L+.084),
           (6.349,width-.386,L-.373),(6.684,width-1.173,L-1.313)],'Rose tiles')
    panel(p,0,L*.5,6.66,width-1.033,L-1.171,.098,'Verdigris')
    panel(p,0,L*.5,6.743,width-1.216,L-1.397,.043,'Seams')
    for j in range(-(bays//2),bays//2+1):
        x=j*step
        if abs(j)<2:
            continue
        entry(p,x,0,.617)
        for i in range(4):
            storey(p,x,0,.387,i,rich=front)
        palissade(p,x,0,1.729,step,.214,'stone')
        palissade(p,x,0,4.517,step,.171,'iron')
        if j!= -2:
            pilaster(p,x+.495*step,.017,1.691,2.501,.069)
        if abs(j)%2==0:
            lucarne(p,x,0,5.529,.438,(j//2)%2==0)
        else:
            # Half round skylights between the dormers.
            rail(p,x,.403,5.921,x,.043,5.887,.141,'Glazing',9)
            archivolt(p,x,.011,5.887,.123,.123,.046,.146,'Verdigris',9,0,2*pi)
    A=1.587*step
    panel(p,0,-.071,.037,2*A,.491,5.416,'Stucco')
    for z,w,D,h,m in [(1.36,.167,.546,.217,'Ivory'),(1.526,.263,.658,.152,'Moulding'),
                      (4.217,.211,.647,.194,'Moulding'),(5.19,.163,.74,.216,'Stucco'),
                      (5.373,.297,.803,.179,'Ivory')]:
        panel(p,0,-.113,z,2*A+w,D,h,m)
    for j in (-1,0,1):
        entry(p,j*step,-.31,.687,'honey' if j==0 else 'Gallery glass')
        for i in range(4):
            storey(p,j*step,-.31,.417,i)
        palissade(p,j*step,-.311,1.736,step,.219,'stone')
        palissade(p,j*step,-.336,4.536,step,.171,'iron')
    for j in (-1.5,-.5,.5,1.5):
        pilaster(p,j*step,-.341,1.641,2.611,.097)
        rail(p,j*step,-.457,5.246,j*step,-.514,5.246,.084,'Leaf gold',7)
    frieze(p,0,L*.5-.037,[(5.5,2*A+.176,L+.893),
           (6.893,2*A-.213,L+.263),(7.166,2*A-.281,L-.176)],'Deep rose')
    panel(p,0,L*.5-.071,7.123,2*A-.246,L+.017,.117,'Verdigris')
    panel(p,0,L*.5-.071,7.22,2*A-.214,L+.011,.043,'Mint')
    panel(p,0,-.153,6.947,2*A-.179,.137,.063,'Mint')
    for j in range(15):
        x=(j-7)*(A-.077)/7
        panel(p,x,-.231,6.983,.031,.057,.189,'Verdigris')
    for sign in (-1,1):
        for t in (-1,1):
            urn(p,sign*(A-.243),L*.5-.046+t*(L*.5-.291),7.257,.696)
        lucarne(p,sign*.821,-.417,5.541,.347,True)
        statue(p,sign*(A-.173),-.487,5.537,.807,1+sign)
    panel(p,0,-.304,5.463,.927,.613,1.003,'Moulding')
    french(p,0,-.624,5.631,.527,.694,curve=.217)
    arch(p,0,-.581,6.346,1.03,.451,.421,'Moulding',10)
    archivolt(p,0,-.663,6.373,.547,.437,.074,.317,'Stucco',11)
    rail(p,0,-.596,6.533,0,-.713,6.533,.124,'Leaf gold',10)
    for sign in (-1,1):
        urn(p,sign*.507,-.579,6.344,.354)
    # Each end has a mansard return and a pair of full-height bays.
    middle=1.442+width*.5
    u,v=move(0,0,a,s*middle,-1.161)
    draw(p,'Negresco • Promenade' if front else 'Negresco • Rivoli',u,v,0,a)
    p=city_parts()
    for j in range(4):
        x=(j-1.5)*.821
        entry(p,x,0,.497)
        for i in range(4):
            storey(p,x,0,.379,i,False)
        lucarne(p,x,0,5.533,.407,j%2==1)
    x,y=move(u,v,a,s*width*.5,L*.5)
    draw(p,'Negresco • retour',x,y,0,a+s*pi/2)


wing(14.227,0,-1,True)
wing(12.917,pi/2,1)
p=city_parts()
panel(p,-9.534,12.427,.046,12.137,3.739,5.393,'Limestone')
panel(p,-13.721,7.019,.024,3.672,9.291,5.427,'Limestone')
frieze(p,-9.534,12.427,[(5.411,12.33,4.043),(5.813,11.347,3.113)],'Seams')
frieze(p,-13.721,7.019,[(5.411,3.783,9.16),(5.813,2.974,8.113)],'Seams')
for i in range(4):
    panel(p,-13.711+i*2.717,11.836,5.684,.643,.617,.276,'Lead')
    panel(p,-13.711+i*2.717,11.836,5.927,.737,.674,.069,'Verdigris')
panel(p,-7.274,6.774,.037,9.732,8.617,1.636,'Paving')
cupola(p,-7.614,6.831,1.614,3.287,1.817,'Steel glass','Seams',12)
draw(p,'Negresco • Salon royal')

terracotta=['Ivory','Moulding','Ochre','Lemon','Salmon','Limestone','Biscuit','Rose']
# The camera looks west-north-west. Les Baumettes and Fabron rise on the left, Saint-Philippe
# and Cimiez on the right, with the valley of the Magnan open behind the dome.
nice=bd.City('Nice',3813,start=31.,near=34.,far=112.,level=.89,top=.405,turn=axis+.12,cell=(9.6,8.),
             storey=.62,pitch=.46,haze=(.05,.42),shrink=.42)
for x,d,r,L,h in [(-17.5,69,12.5,16,5.4),(-44,82,19,15,7.6),(12.5,88,11,15,3.4),(30,72,15,18,7.2)]:
    nice.hill(x,d,r,h,L)


def slope(x,d):
    return nice.ground(x,d)-nice.base(d)


def horizon():
    group('14  •  Arrière-pays niçois')
    def stand(u,top,parts,turn=.4,**look):
        nice.put(parts,*nice.spot(u,top),turn,**look)
    stand(4.3,.4195,bd.church(5.4,2,wall='f1e8d8',trim='e0d3bd',head='crown',roof='slate',nave=.8),.75,
          name='Basilique Notre-Dame',flood=.3)
    stand(2.55,.4085,bd.domed(3.1,wall='f4efe5',cap='f1ebe0',wings=1.25,portico=False,drum=.12),.3,
          name='Sainte-Jeanne-d’Arc',flood=.35)
    stand(3.3,.408,bd.tower(4.1,.5,wall='f4efe5',trim='e6dccb',head='pyramid',cap='f1ebe0',clock=False,storeys=6),.3,
          name='Sainte-Jeanne-d’Arc • clocher',flood=.35)
    nice.put(bd.castle(2.5,7.6,style='palace',wall='f3e6cb',roof='b86245',towers=2),27.5,64.,-.5,
             name='Le Régina',flood=.3)
    nice.put(bd.castle(2.2,3.4,style='palace',wall='e9b49a',roof='b86245',towers=2,keep=False),-15.2,57.,.35,
             name='Château des Ollières',flood=.35)
    nice.put(bd.bridge(15.,2.6,'beam',tone='ddd6c9',stone='d6cdbd',deck=.92,spans=7,width=.55),-3.4,97.,.05,
             name='Viaduc du Magnan',sink=.6)
    for u,top,h in ((-9.6,.3985,2.5),(-8.6,.3965,2.9),(-5.1,.4,2.3),(9.4,.4,2.7),(12.2,.395,2.4),(-13.4,.385,2.6)):
        stand(u,top,bd.skyscraper(h,1.5,.7,style='slab',tone='efe6d6',pitch=.17,storey=.2),axis+.5,name='Résidence')
    r=Random(951)
    def kinds(x,d):
        if slope(x,d)>1.1:
            return r.choice(('villas','villas','villas','estate' if abs(x)>21 else 'villas','park'))
        return r.choice(('quarter',)*7+('park','square')) if d<82 else r.choice(('quarter','villas','villas','park'))
    nice.fill(kinds=kinds,where=lambda x,d: d>33 and street(x,d)[1]>7.2,
              walls=('f3dfb4','eec08a','e9a988','f4ead6','dd8d6d','f0cf7e','e7b7a4','d9c7a6'),
              roofs=('bd6546','a9553c','c97c58','b5714f'),roof=('hip','hip','hip','flat'),rise=.17,floors=(4,5,5,6),
              trees=('3f5a35','56703c','34503a','728247'),cypress=.24,pines=.22,leafy=1.1,slabs=(5,6,7),apron=.5,lawn='74854e',paving='b7a897',lamps=6)
    nice.stats()
    # The evening sun sinks into the saddle at u=7.
    bd.mountains('Mercantour',[(-33,1.4),(-24,2.),(-16,1.7),(-10,2.4),(-7.2,2.2),(-5,3.2),(-3.4,2.7),(-.7,3.9),(.7,3.3),(2.6,4.7),
                 (3.9,3.8),(4.9,4.2),(6.1,3.1),(7.2,2.5),(8.4,3.4),(9.8,4.5),(11.3,3.6),(13,4.1),(15.6,3.1),(18.4,3.6),(22,2.6),
                 (27,2.9),(33,2.1)],d=208.,foot=.4015,haze=.43,sky=.12,snow=2.5,treeline=.42,seed=21)
    bd.mountains('Cheiron',[(-33,1.6),(-24,2.1),(-19,1.8),(-13.5,2.5),(-9,2.2),(-5.6,2.6),(-2.4,2.3),(.4,1.5),(3.4,1.),(6,1.2),
                 (10,1.1),(14,1.6),(20,1.3),(26,1.7),(33,1.2)],d=182.,foot=.4025,haze=.38,sky=.08,rugged=.55,snow=2.4,
                 treeline=.7,rock=('b8aea4','8d8894'),seed=5)
    # The limestone cliffs of the Baous drop sheer towards the sea.
    bd.mountains('Baous',[(-33,.7),(-20,.9),(-12.4,.8),(-9.,.9),(-5.6,.9),(-5.1,1.9),(-3.9,2.05),(-3.2,1.1),(-2.2,1.),(-1.8,1.65),(-.7,1.7),
                 (-.1,.7),(1.4,.5),(3.6,.5),(6.2,.75),(9,1.3),(11.6,2.),(13.8,1.3),(18,.9),(24,1.4),(33,.8)],d=158.,foot=.4035,
                 haze=.27,sky=.05,rugged=.7,treeline=.62,rock=('c9b8a4','9d8f86'),cover=('5c6b4a','76814f'),seed=9,lights=60)


group('15  •  La Buffa')
distant=District('Rues de France • toitures',7123,.182)
near=District('Rues de France • façades',7145,.083,spaced_dormers=True)
city=Random(3682)
church=(12.35,27.2)
church_u,church_v=street(*church)
ochres=terracotta+['Mandarin','Ivory','Limestone','Sea green','Blue wash']


def block_row(u0,u1,v,L):
    u=u0
    while u<u1-1.6:
        w=min(u1-u,city.uniform(3.313,5.436))
        x,d,z=site(u+.5*w,v+.5*L)
        u+=w+city.choice((.126,.153,.45,1.019))
        if d>30.741 or abs(x)>43.661:
            continue
        floors=city.choice([4,4,5,6]) if d<21 else city.choice([3,4,4,5])
        h=floors*city.uniform(.737,.913)
        zone=distant if d>18.141 else near
        roof=city.choice(['flat','hip','hip','hip','hip'])
        paint,dormers=city.choice(ochres),d<16 and city.random()<.511
        # Leave the cypress ring around Saint-Nicolas clear of the eaves.
        a,b=street(x,d)
        if hypot(max(0,abs(a-church_u)-w/2),max(0,abs(b-church_v)-L/2))<3.61:
            continue
        zone.house(x,d,level-.263,w,L-.154,h+.263,floors,paint,
                   'Paving' if roof=='flat' else 'Roman tile',axis,
                   style=roof,rise=.11*w,bays=round(w/.693),chimneys=2 if roof=='hip' else 0,
                   dormers=dormers,trim='Ivory',roof_detail=d<18)


for j in range(10):
    v=16.387+j*4.613
    block_row(-44.311,2.674,v,4.266)
    block_row(5.836,41.943,v,4.266)
for j in range(2):
    v=5.281+5.386*j
    block_row(-42.713,-18.287,v,4.883)
    block_row(18.773,49.116,v,4.883)


for i in range(3,6):
    u=-47.312-5.263*i
    h=city.uniform(3.291,4.412)
    distant.house(*site(u,1.314),5.139,4.947,h,5,city.choice(ochres),'Roman tile',
                  axis,style='hip',rise=.527,bays=6,chimneys=2)
for i in range(3):
    near.house(*site(53.941+5.273*i,1.714),5.123,4.96,4.427,5,city.choice(ochres),
               'Roman tile',axis,style='hip',rise=.514,bays=6,chimneys=2)


group('16  •  Façades du bord de mer')
def pitched(p,x,d,z,w,L,h,m):
    a,b=.5*w,.5*L
    t=a-min(a*.88,b*.84)
    p.add([(x+u,d+v,z+r) for u,v,r in
          [(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-t,0,h),(t,0,h)]],
          [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],m)
    rail(p,x-t,d,z+h,x+t,d,z+h,.037,'Ridge tile')



def store_blind(p,x,y,z,w,m):
    for j in range(7):
        u=x+w*(j/7-.5)
        a=u+w/7
        p.add([(u,y,z),(a,y,z),(a,y-.437,z-.214),(u,y-.437,z-.214),
              (u,y-.437,z-.303),(a,y-.437,z-.303)],
              [(3,2,1,0),(3,4,5,2)],'Linen' if j%2 else m)


def facade(p,w,H,n,floors,style):
    h0=1.134
    pitch=(H-h0-.193)/floors
    step=w/n
    blind=city.choice(['Teal','Ochre','Red cloth','Linen','Blue chair'])
    shutter=city.choice(['Old copper','Lead','Sea green'])
    for i in range(n):
        x=step*(i+.5)-.5*w
        arch(p,x,-.019,.046,.694*step,.937,.227,'Ivory',6)
        arch(p,x,-.031,.066,.596*step,.857,.173,city.choice(glass),6)
        panel(p,x,-.043,.063,.036,.037,.81,'Moulding')
        if i%2==1 or style==1:
            store_blind(p,x,-.047,.976,step*.966,blind)
        for j in range(floors):
            z=h0+j*pitch+.109
            W=min(.341,.4*step)
            h=pitch*.671
            french(p,x,0,z,W,h,curve=.094 if style==0 and j==floors-1 else 0)
            if style!=0:
                for s in (-1,1):
                    pane(p,x+s*.713*W,-.019,z,.361*W,h,shutter)
            if style==0 or j in (0,floors-1) and style==1:
                p.block(x,-.071,z-.037,.719*step,.191,.066,'Ivory')
                panel(p,x,-.151,z+.124,.713*step,.026,.026,'Wrought iron')
                for s in (-1,0,1):
                    pane(p,x+s*.339*step,-.151,z-.024,.029,.154,'Wrought iron')
        if style==0:
            pilaster(p,x+.48*step,.016,h0,H-h0-.136,.067)
        if style==1:
            panel(p,x,-.093,H-.031,.141,.157,.241,'Limestone')


def palais(u,v,w,L,H,floors,m,style,east_side=False):
    # Allow for the projecting cornices within each seafront plot.
    w-=.16
    p=city_parts()
    panel(p,0,L*.5,0,w,L,1.136,'Carved stone')
    panel(p,0,L*.5,1.134,w,L,H-1.171,m)
    for z,h,r in [(1.044,.107,.137),(H-.21,.044,.071),(H-.149,.193,.193)]:
        panel(p,0,L*.5,z,w+r,L+r,h,'Ivory')
    if style!=0:
        pitched(p,0,L*.5,H+.043,w+.133,L+.113,.619 if style==1 else .407,'Roman tile')
    else:
        frieze(p,0,L*.5,[(H+.04,w+.126,L+.128),(H+.711,w-.409,L-.393)],'Lead')
        panel(p,0,L*.5,H+.697,w-.351,L-.33,.088,'Seams')
        for j in range(7):
            lucarne(p,(j-3)*w/7,-.053,H+.026,.353,j in (0,3,6))
    for s in (-1,1):
        x=s*.343*w
        panel(p,x,L*.377,H+.131,.347,.397,.676,'Pale stone')
        panel(p,x,L*.377,H+.779,.393,.436,.063,'Cornice')
        for j in (-1,1):
            p.vertical(x+j*.094,L*.377,H+.803,H+1.019,.061,'Roman tile',n=6)
    facade(p,w,H,round(w/.918),floors,style)
    draw(p,'Promenade • façade',u,v)
    if east_side:
        p=city_parts()
        facade(p,L,H,round(L/.918),floors,style)
        draw(p,'Promenade • façade latérale',u+w*.5,v+L*.5,0,pi/2)


palais(-22.41,-1.377,8.216,5.516,5.114,5,'Ivory',0,True)
palais(-29.447,-1.216,5.737,5.176,4.627,4,'Salmon',1)
palais(-35.311,-1.283,5.838,5.47,4.831,4,'Lemon',2)
palais(-41.626,-1.07,5.893,5.11,4.237,4,'Biscuit',1,True)
palais(21.963,-.74,7.934,5.786,5.343,5,'Ivory',0)
palais(28.613,-.913,5.21,5.618,4.676,4,'Biscuit',1)
palais(34.241,-1.062,5.936,5.764,4.721,4,'Rose',2,True)
palais(41.716,-.924,6.273,5.704,5.216,5,'Lemon',1)
palais(48.113,-.991,6.33,5.674,4.619,4,'Salmon',2)


palais(-47.291,-1.186,5.21,5.274,4.236,4,'Ivory',2)
palais(-52.653,-1.121,5.216,5.157,3.911,3,'Lemon',1)
palais(-57.932,-.717,5.043,5.133,3.741,3,'Salmon',2)


group('17  •  Les jardins de la villa Masséna')
# The shallow semicircular peristyle carries the first-floor terrace.
# Set back from the street, the villa faces its sheltered flower garden.
villa=(11.697,5.117)
p=city_parts()
panel(p,0,2.966,0,8.411,5.963,.43,'Limestone blocks')
panel(p,0,2.961,.417,8.411,5.971,3.396,'Ivory')
panel(p,0,2.961,3.793,8.506,6.041,.164,'Stucco')
panel(p,0,2.961,3.917,8.617,6.146,.117,'Moulding')
pitched(p,0,2.961,4.031,8.398,5.953,.636,'Roman tile')
for z in (.401,1.697,2.913):
    panel(p,0,2.947,z,8.557,6.167,.153,'Cornice')
for i in range(9):
    x=(i-4)*.941
    if abs(i-4)>1:
        panel(p,x,-.126,1.524,.674,.261,.103,'Moulding')
        panel(p,x,-.127,2.724,.701,.266,.111,'Moulding')
    french(p,x,-.057,.627,.454,.847,curve=.173)
    french(p,x,-.053,1.977,.466,.777)
    french(p,x,-.051,3.191,.457,.471,curve=.11)
    if i<8:
        panel(p,x+.471,-.037,1.844,.136,.176,1.911,'Stucco')
for s in (-1,1):
    for i in range(4):
        u=s*(i*.897+.239)
        panel(p,u,-.031,3.991,.137,.124,.317,'Moulding')
        panel(p,u,-.036,4.284,.161,.117,.046,'Ivory')
panel(p,0,-.011,4.309,7.779,.137,.064,'Cornice')
for i in range(6):
    p.vertical(0,-.11,.061*i,.066+i*.061,2.411-.126*i,'Carved stone',n=30)
p.vertical(0,-.107,.364,.487,1.823,'Moulding',n=32)
for i in range(8):
    a=i*pi/7
    x,y=1.617*cos(a),-1.617*sin(a)-.104
    lathe(p,x,y,[(.42,.141),(.584,.126),(.617,.093),(1.583,.076),
          (1.611,.118),(1.714,.129)],'Porphyry',8)
    p.vertical(x,y,1.583,1.697,.137,'Ivory',n=6)
p.vertical(0,-.129,1.661,1.797,1.831,'Moulding',n=36)
for j in range(36):
    a=j*pi/35
    x,y=1.727*cos(a),-1.727*sin(a)-.129
    p.vertical(x,y,1.79,2.042,.061 if j%5==0 else .039,'Ivory',n=5)
    if j>0:
        rail(p,x,y,2.041,prev[0],prev[1],2.041,.047,'Pale stone')
    prev=x,y
draw(p,'Villa Masséna • péristyle',*villa)
p=city_parts()
for i in range(6):
    u=(i-2.5)*.893
    french(p,u,-.03,.649,.463,.821,curve=.166)
    french(p,u,-.03,1.913,.463,.827)
    french(p,u,-.03,3.131,.463,.511,curve=.096)
draw(p,'Villa Masséna • aile',villa[0]+4.217,villa[1]+2.961,0,pi/2)
p=city_parts()
patch(p,11.736,5.177,.024,12.134,14.237,'Lawn')
patch(p,11.627,.457,.031,1.331,4.781,'Pale stone')
patch(p,11.673,2.983,.032,9.361,.841,'Pale stone')
draw(p,'Marble tiles • pelouse')
p=city_parts()
for u in (5.883,17.391):
    panel(p,u,4.641,.014,.131,13.142,.359,'Limestone')
    panel(p,u,4.641,.347,.153,13.186,.063,'Moulding')
for s in (-1,1):
    u=11.637+s*3.307
    panel(p,u,-1.93,.021,4.914,.157,.271,'Limestone')
    for z in (.317,.747):
        panel(p,u,-1.93,z,4.91,.031,.046,'Wrought iron')
    for i in range(32):
        panel(p,u-2.317+i*.149,-1.93,.291,.028,.031,.477,'Wrought iron')
    for i in range(4):
        x=u+s*(i-1.5)*1.571
        panel(p,x,-1.934,.037,.161,.174,.877,'Carved stone')
        panel(p,x,-1.934,.87,.241,.237,.087,'Moulding')
        urn(p,x,-1.934,.952,.304)
for sign in (-1,1):
    x=11.697+sign*1.837
    p.vertical(x,.053,.019,.097,1.07,'Porphyry',n=22)
    p.vertical(x,.053,.089,.121,.969,'Lawn',n=22)
draw(p,'Villa Masséna • grilles')


group('18  •  Palmiers de la Promenade')
surface('Date palm','9a7859',.813,texture=('63452e',(1.172,1.377,4.187),.061))
surface('Dry frond','927342',.781,texture=('6e5431',(1.417,1.513,3.661),.043))
grove=Random(2761)
palms=city_parts()
fronds=Batch([foliage('Palm • '+h,h) for h in ['244323','385226','698634','93a743',
                                                '465024','65572c','839839','3a6834','9b732e']])


def palm(x,d,z,h):
    # A feather palm. Each curved rib sweeps up out of the crown
    # before dropping, the paired leaflets hanging below the midrib.
    r=h*.025
    close=abs(x)<18
    count=29 if close else 19
    root=Vector((x,d,z-.044))
    tilt=Vector((grove.uniform(-.083,.091),grove.uniform(-.064,.036),1))*h
    trunk=root+tilt*.817
    palm_stem(palms,root,tilt,r)
    palms.tube(trunk-tilt*.111,trunk+tilt*.041,r*1.583,'Teak',r*1.977,n=9)
    for j in range(count):
        t=2.399*j+grove.uniform(-.17,.17)
        u=(j+.1)/count
        angle=grove.uniform(.134,.21)+.33*u
        drop=.433-.169*u
        length=(.181+.16*sin((u+.2)*pi))*grove.uniform(.913,1.117)
        body=grove.choice([0,1,4,5]) if u<.29 else grove.choice([0,1,7,2])
        tip=grove.choice([4,5,8]) if u<.17 else grove.choice([2,3,6,7])
        across=xyz(-sin(t),cos(t),0)
        out=xyz(cos(t),sin(t),0)

        def stem(v):
            return xyz(*trunk)+h*(up*((angle-drop*v)*v+.027*u)+out*(v*length))

        size=grove.uniform(.047,.073)*h
        for j0 in range(7):
            a,b=stem(j0/7),stem((j0+1)/7)
            w=across*h*(.009-.00093*j0)
            fronds.face([a-w,b-w*.72,b+w*.72,a+w],tip if j0>5 else body)
        segments=23 if close else 15
        for k in range(segments):
            s=.141+.859*k/segments
            w=size*(.923+.171*sin(4.427*s)-.614*s*s)*grove.uniform(.857,1.121)
            base=stem(s)
            for side in (-1,1):
                end=base+w*(out*(.486+.667*s)+across*side-up*(.261+.91*s))
                mid=base.lerp(end,.421)+up*.179*w
                q=out*((.226 if close else .311)*w)
                fronds.face([base,mid-q,end,mid+q],body if k%4 else tip)


def flush_palms():
    global palms
    # The long trunks stay rigid, with the moving fronds attached at
    # the crown. A leaf card blurred and bowed the stems in parallax.
    palms.draw('Promenade • palm trunks',0,0,0)
    palms=city_parts()
    fronds.flush('Promenade leaves • palm fronds')['breeze']=.447


# Phoenix palms stand in the median and at the hotel gardens. Keep an
# opening opposite the main door and the pedestrian crossing.
median=[-63.174,-59.317,-55.141,-51.473,-47.991,-44.163,-40.527,-33.128,-29.441,-25.88,-22.197,-15.18,-11.41,
        -7.762,-4.372,-1.133,2.058,11.988,15.667,18.843,23.894,27.717,
        31.452,34.861,39.776,43.211,46.711,50.739,54.672,58.479,62.176]
for i,u in enumerate(median):
    h=grove.uniform(2.613,3.674)
    palm(*site(u,-5.872,.021),h)
flush_palms()
fronts=[(-35.857,-3.24,3.431),(-26.741,-3.317,3.096),(-19.811,-3.179,3.374),
        (-14.327,-3.281,3.173),(-8.747,-3.171,3.907),(-4.837,-2.981,3.251),
        (-1.647,-2.471,2.247),(2.661,.771,3.011),(2.836,4.561,3.683),
        (6.231,-1.271,3.735),(9.471,2.171,3.747),(14.227,2.617,3.964),
        (15.41,-1.063,2.364),(16.719,3.461,3.627),(7.346,3.231,1.989),
        (17.011,-1.186,2.513),(19.171,-2.326,3.223),(23.631,-3.036,3.931),
        (28.073,-2.471,3.373),(32.447,-2.779,3.071),(39.961,-3.066,3.271)]
for u,v,h in fronts:
    palm(*site(u,v,.031),h)
flush_palms()
p=city_parts()
walk=[-57.316,-51.677,-46.213,-40.314,-35.631,-28.697,-24.751,-17.451,-12.923,-8.917,-3.14,
      2.246,6.887,16.941,20.316,25.217,31.417,36.37,41.511,46.131,52.017,57.213,62.477]
for u in walk:
    h=grove.uniform(2.347,3.331)
    palm(*site(u,-9.071,.041),h)
    patch(p,u,-9.071,.027,.611,.574,'Ivory')
    patch(p,u,-9.071,.031,.477,.456,'Lawn')
flush_palms()
draw(p,'Marble tiles • plantations')


group('19  •  Les coupoles de Saint-Nicolas')
surface('Majolica','529381',.426,.264,('235d55',(.836,.918,1.714),.009))
surface('Rosy brick','dd9972',.751,texture=('b7674d',(1.416,2.343,.317),.013))


def bulb(p,x,y,z,r,gold=False):
    a='Leaf gold' if gold else 'Majolica'
    b='Gilt letters' if gold else 'Verdigris'
    profile=[(.011,.594),(.279,.974),(.699,.976),(1.167,.743),(1.574,.341),
             (1.841,.121),(2.317,.044)]
    lathe(p,x,y,[(z+t*r,u*r) for t,u in profile],a,12)
    for i in range(8):
        angle=i*pi*.25
        for (t,u),(T,U) in zip(profile,profile[1:]):
            rail(p,x+r*u*cos(angle),y+r*u*sin(angle),z+t*r,
                 x+r*U*cos(angle),y+r*U*sin(angle),z+T*r,.025*r,b,4)
    p.vertical(x,y,z+2.047*r,z+2.783*r,.041*r,'Leaf gold',n=5)
    rail(p,x-.264*r,y,z+2.489*r,x+.264*r,y,z+2.489*r,.04*r,'Leaf gold')
    rail(p,x-.19*r,y,z+2.253*r,x+.177*r,y,z+2.147*r,.031*r,'Leaf gold')


p=city_parts()
panel(p,0,0,.017,3.091,3.091,3.531,'Rosy brick')
panel(p,0,0,3.411,3.216,3.216,.151,'Limestone')
for s in (-1,1):
    for t in (-1,1):
        x,y=s*1.346,t*1.346
        p.vertical(x,y,3.461,4.437,.274,'Ivory',n=9)
        p.vertical(x,y,4.091,4.441,.288,'Rosy brick',n=9)
        bulb(p,x,y,4.417,.387)
for i in range(3):
    u=(i-1)*.946
    arch(p,u,-1.579,3.541,.931,.783,.557,'Rosy brick',8)
    archivolt(p,u,-1.614,3.767,.403,.533,.043,.123,'Lime',8)
    arch(p,u,-1.641,3.591,.477,.431,.296,'Majolica',7)
p.vertical(0,0,3.561,4.999,.671,'Biscuit',n=16)
for i in range(12):
    a=i*pi/6
    p.vertical(.66*cos(a),.66*sin(a),3.956,4.827,.087,'Glazing',n=6)
p.vertical(0,0,4.814,4.986,.736,'Ivory',n=16)
bulb(p,0,0,4.981,.778)
panel(p,-.41,-2.484,.019,1.218,1.189,3.431,'Rosy brick')
p.vertical(-.41,-2.484,3.424,4.174,.591,'Moulding',n=8)
frieze(p,-.41,-2.484,[(4.131,1.161,1.161),(5.252,.247,.247)],'Majolica')
bulb(p,-.41,-2.484,5.219,.247,True)
bd.put(p,'Cathédrale Saint-Nicolas',*church,level,-.214,haze=.1,flood=.12,scale=1.22)



group('20  •  Les pins parasols')
woods=Random(37814)
branches=city_parts()
greens=['1d4329','32612c','49792e','779534','96ae36','bdd149','536e26',
        '748045','6c987a','92b78e','adb04a','376b52','b2b88c','9d9136',
        'd5ac3b','487341','849d39','dbb744']
leaves=Batch([foliage('Nice canopy '+t,t) for t in greens])
shades=[(0,1,2),(1,2,3),(0,11,15),(6,2,4),(0,7,8),(1,15,16),
        (2,16,5),(6,3,10),(1,7,9),(1,2,16),(6,13,14)]


def flush():
    global branches
    branches.draw('Evergreen canopy • trunks',0,0,0)
    branches=city_parts()
    if leaves.vs:
        leaves.flush('Evergreen canopy')['breeze']=.342


def crownlet(c,r,h,shade,detail):
    shadow,green,lit=shade
    # An asymmetric heart, with a broken fringe of small leaf sprays.
    rim=[]
    for i in range(7):
        a=2*pi*i/7
        rim.append(c+xyz(r*.539*cos(a),r*.539*sin(a),h*woods.uniform(-.133,.151)))
    bottom=c-up*h*.516
    top=c+up*h*.49
    for i,v in enumerate(rim):
        u=rim[(i+1)%7]
        leaves.face([bottom,u,v],woods.choice((shadow,shadow,green)))
        leaves.face([v,u,top],woods.choice((shadow,green,green,lit)))
    N=28 if detail else 13
    for i in range(N):
        a=i*2.399+woods.uniform(-.213,.241)
        t=woods.uniform(-.717,1.)
        edge=xyz(-sin(a),cos(a),0)
        side=xyz(cos(a),sin(a),0)
        reach=side*r*sqrt(1-t*t)+up*h*t
        bud=c+reach*.416
        point=c+reach*woods.uniform(.897,1.246)
        mid=bud.lerp(point,.547)+up*h*.134
        v=edge*r*woods.uniform(.179,.329)
        tone=woods.choice((green,lit,green) if t>.129 else (green,shadow))
        leaves.face([bud,mid+v,point,mid-v],tone)
        if detail or i%2:
            for s in (-1,1):
                stem=mid+v*s*.394
                tip=point+s*v*woods.uniform(.591,1.114)+up*h*woods.uniform(-.111,.091)
                body=stem.lerp(tip,.416)+up*h*.083
                b=v*woods.uniform(.231,.537)
                leaves.face([stem,body+b,tip,body-b],woods.choice((green,tone,lit)))


def tree(x,d,z,h,spread=1,pine=False,tone=None,fine=False):
    span = TreeSpan(x, d, z, leaves, branches)
    base=Vector((x,d,z-.121))
    fork=base+Vector((woods.uniform(-.037,.049),-.017,.507 if pine else .29))*h
    branches.tube(base,fork,.042*h,'Oak',.023*h,n=5)
    shade=shade_pine if pine else (tone or woods.choice(shades))
    count=(12 if fine else 8) if not pine else (10 if fine else 7)
    for i in range(count):
        t=i*2.399+woods.uniform(-.312,.264)
        k=(i+.5)/count
        radial=spread*woods.uniform(.727,1.167)*(.297 if pine else .226)
        radial*=1.14-.927*k*k
        elevation=(.746+.163*k if pine else .414+.417*k)
        tip=base+Vector((radial*cos(t),radial*sin(t),elevation))*h
        joint=fork.lerp(tip,.474)-up*h*(.037 if pine else .014)
        if i%2 or pine or fine:
            branches.tube(fork,joint,h*.016,'Oak',h*.009,n=4)
            branches.tube(joint,tip,h*.009,'Oak',h*.004,n=4)
        r=h*woods.uniform(.173,.249)
        crownlet(xyz(*tip),r*spread,(.519 if pine else .967)*r,shade,fine)
    span.finish()


shade_pine=(0,6,2)


def cypress(x,d,z,h,spread=1):
    span = TreeSpan(x, d, z, leaves, branches)
    shade=woods.choice([(0,1,4),(0,2,4),(1,4,5),(0,1,8),(1,7,8)])
    r=woods.uniform(.066,.104)*h*spread
    branches.vertical(x,d,z-.127,z+.824*h,.214*r,'Oak',.071*r,n=5)
    lean=woods.uniform(-.373,.317)*r
    for i in range(67):
        t=(i+.31)/67
        a=i*2.399+woods.uniform(-.21,.195)
        k=(.6+.451*sin((t+.091)*pi))*(1-.876*t*t)*woods.uniform(.772,1.174)
        base=xyz(x+t*lean,d,z+(.119+t*.817)*h)
        out=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        end=base+out*r*k+up*h*(.098-.031*t)
        v=side*r*k*.594
        mid=base.lerp(end,.744)-up*.037*h
        tone=woods.choice((shade[0],shade[1],shade[1],shade[2]))
        leaves.face([base,mid+v,end,mid-v],tone)
        for j in (-1,1):
            core=mid+j*v*.511
            tip=core+out*k*r*.341+up*woods.uniform(.047,.139)*h
            edge=v*.49
            leaves.face([core,core+edge+up*h*.047,tip,core-edge+up*h*.047],
                        woods.choice((tone,tone,shade[2])))
    span.finish()


# Maritime pines, cypresses and broad-leaved evergreens in the little
# park. Keep a path between the seafront gate and the rotunda.
for u,v,h,spread,pine in [(6.663,1.674,3.873,.977,True),(6.974,7.612,3.887,.947,False),
                          (8.367,-.944,1.431,1.111,False),(7.114,4.571,2.677,1.041,True),
                          (15.814,.991,3.487,1.214,True),(16.811,6.774,3.173,.89,False),
                          (15.81,-1.114,1.076,1.041,False),(16.291,10.781,4.137,.947,True),
                          (6.677,12.016,4.426,1.317,True)]:
    tree(*site(u,v,.023),h,spread,pine,fine=True)
for u,v,h in [(7.417,1.087,2.417),(7.219,.716,2.81),(8.274,3.814,2.614),
              (16.651,-.436,2.514),(16.116,.636,2.917),(16.317,6.712,2.713),
              (6.417,10.671,3.116),(6.946,10.397,2.617)]:
    cypress(*site(u,v,.031),h)
flush()
parks=Random(3547)
for U in (-17.384,3.151,17.516,37.79):
    for j in range(15):
        u=U+parks.uniform(-.176,.214)
        v=j*2.817+1.016
        x,d,z=site(u,v,.031)
        if abs(x)>39 or d>30.516 or -3.7<u<6.3 and v<10.1:
            continue
        if v>15 and U!=2.841 or v>5.216 and U>35:
            continue
        h=parks.uniform(2.918,4.436)
        if d>19:
            nice.tree(x,d,.23*h,z)
        elif j%4==0:
            cypress(x,d,z,h)
        else:
            tree(x,d,z,h,.719,j%3==0)
flush()
for i in range(120):
    # Each line follows a cross street between the apartment blocks.
    u=-37.741+7.13*(i//10)+parks.uniform(-2.87,2.89)
    v=16.171+4.613*(i%10)
    x,d,z=site(u,v,.021)
    if abs(x)>43 or d>31.316 or d<1.171 or abs(u-4.413)<1.233:
        continue
    if abs(x-church[0])<2.071 and abs(d-church[1])<2.741:
        continue
    h=parks.uniform(3.123,4.183)
    if d>15:
        nice.tree(x,d,.23*h,z)
    elif parks.random()<.49:
        cypress(x,d,z,h)
    else:
        tree(x,d,z,h,.679,parks.random()<.51)
for i in range(10):
    a=i*.614
    cypress(church[0]+2.814*cos(a),church[1]+3.261*sin(a),level,
            parks.uniform(3.727,4.589),1.234)
flush()
horizon()


group('21  •  Galets et bord d’eau')
beach_rng=Random(7624)
stones=['8f8279','6b6d7b','8f7775','ab9180','e0c19e','ebd8c8','695d57','d6d6cf']
p=city_parts()
for i in range(7600):
    u=beach_rng.uniform(-55,61)
    v=shore(u)+beach_rng.uniform(-.317,4.886)
    if v>seawall-.107:
        continue
    h=shore_height(u,v)-level
    r=beach_rng.uniform(.017,.054)
    a=beach_rng.uniform(-pi,pi)
    vs=[(*move(u,v,a,r*cos(t),.679*r*sin(t)),h+.016) for t in [j*pi*.4 for j in range(5)]]
    p.add(vs+[(u,v,h+.016+r*.568)],[(5,j,(j+1)%5) for j in range(5)],beach_rng.choice(stones))
draw(p,'Ground cover • galets')


def beach_draw(p,name,u,v,dz=0,a=0):
    return draw(p,name,u,v,shore_height(u,v)-level+dz,a)


def parasol(p,x,y,z,h,r,m):
    p.vertical(x,y,z-.141,z+h,.022,'Teak',.017,n=5)
    p.vertical(x,y,z+h-.011,z+h+.041,.031,'Linen',.022,n=5)
    for i in range(12):
        a,b=i*pi/6,(i+1)*pi/6
        c=(a+b)*.5
        p.add([(x,y,z+h),(x+r*cos(a),y+r*sin(a),z+h-.159),
               (x+r*cos(b),y+r*sin(b),z+h-.159),
               (x+r*cos(a),y+r*sin(a),z+h-.241),
               (x+r*cos(b),y+r*sin(b),z+h-.241),
               (x+r*cos(c),y+r*sin(c),z+h-.274)],
              [(0,1,2),(1,3,5,4,2)],m if i%2 else 'Linen')


def bed(p,x,y,z,m):
    for s in (-1,1):
        for t in (-1,1):
            panel(p,x+.113*s,y+.157*t,z-.093,.027,.027,.221,'Teak')
    panel(p,x,y,z+.093,.277,.59,.043,'Linen')
    panel(p,x,y-.067,z+.134,.267,.402,.023,m)
    p.add([(x+.134*s,y+v,z+h) for s,v,h in [(-1,.14,.153),(1,.14,.153),
           (1,.309,.281),(-1,.309,.281)]],[(0,1,2,3)],m)


for start,v0,n,rows,shade in [(-32.41,-12.249,5,2,'Blue chair'),
                                (-21.36,-12.167,6,2,'Teal'),
                                (-12.441,-13.04,5,2,'Verdigris'),
                                (-4.431,-13.063,4,2,'Verdigris'),
                                (6.264,-12.176,7,2,'Blue chair'),
                                (18.717,-12.617,5,2,'Red cloth'),
                                (31.227,-12.413,6,1,'Blue chair'),
                                (42.167,-12.677,7,2,'Teal')]:
    p=city_parts()
    for j in range(n):
        for k in range(rows):
            u=start+j*1.146+.133*k
            v=v0-k*1.117
            z=shore_height(u,v)-level
            h=beach_rng.uniform(.661,.777)
            if j%5!=3 or k==0 and j>2:
                tone='Linen' if shade=='Verdigris' or j%4==2 and k==1 else shade
                parasol(p,u,v+.111,z,h,.483 if shade=='Verdigris' else .46,tone)
            else:
                p.vertical(u,v+.106,z-.039,z+h,.017,'Teak',n=5)
                p.vertical(u,v+.106,z+.314,z+h,.069,shade,.021,n=7)
            for s in (-1,1):
                x=u+s*.231
                bed(p,x,v-.011,shore_height(x,v)-level,'Linen' if shade=='Verdigris' else shade)
    draw(p,'Plage • transats et parasols')


# Occasional independent shade on the public stretches of the beach.
for u,v,m in [(-39.271,-12.41,'Lemon'),(-26.1,-12.911,'Red cloth'),(-14.137,-13.713,'Lemon'),
              (1.614,-13.417,'Red cloth'),(4.233,-13.341,'Lemon'),(14.753,-12.374,'Teal'),
              (16.429,-13.416,'Blue chair'),(26.826,-13.314,'Lemon'),(28.471,-12.714,'Red cloth'),
              (44.177,-14.471,'Mandarin'),(52.773,-12.717,'Ochre')]:
    p=city_parts()
    parasol(p,0,0,0,.627,.42,m)
    panel(p,.074,0,.017,.343,.599,.021,m)
    beach_draw(p,'Plage • parasol',u,v,a=beach_rng.uniform(-.4,.41))


group('22  •  La plage du Negresco')
# A low white trellis with a central arch. An opening between the beds
# carries the boardwalk down the steep shingle at the edge of the bay.
surface('Platane','d3a875',.714,texture=('9e764a',(.771,3.119,1.211),.013))
p=city_parts()
club=-6.234
deck=.721
panel(p,0,-11.296,deck-.191,13.527,2.071,.191,'Platane')
for j in range(19):
    patch(p,0,-10.374-.104*j,deck+.006,13.48,.014,'Teak')
for s in (-1,1):
    x=s*3.683
    panel(p,x,-12.271,deck,.211,.223,.837,'Ivory')
    panel(p,x,-12.271,deck+.814,.276,.261,.043,'Moulding')
    for i in range(7):
        x=s*(.846+i*.921)
        for j in (-12.014,-10.711):
            panel(p,x,j,deck,.069,.077,.834,'Linen')
        panel(p,x,-11.363,deck+.826,.066,1.576,.059,'Linen')
    for i in range(4):
        panel(p,s*3.599,-10.671-i*.467,deck+.821,5.736,.053,.073,'Linen')
    for i in range(3):
        panel(p,s*3.637,-10.961-i*.43,deck+.85,5.261,.247,.019,'Linen')
    for i in range(4):
        x=s*(.757+.547*i)
        rail(p,x,-12.091,deck+.076,x+s*.497,-12.091,deck+.747,.017,'Ivory',4)
        rail(p,x,-12.091,deck+.747,x+s*.497,-12.091,deck+.076,.017,'Ivory',4)
    panel(p,s*1.817,-12.093,deck+.739,2.207,.041,.052,'Ivory')
    panel(p,s*1.817,-12.092,deck+.021,2.231,.113,.224,'Lawn')
    panel(p,s*.731,-12.023,deck,.091,.093,.771,'Ivory')
for i in range(5):
    archivolt(p,0,-12.087+.364*i,deck+.731,.689,.411,.071,.091,'Ivory',12)
panel(p,-4.347,-11.49,deck,2.336,.427,.463,'Mint')
panel(p,-4.347,-11.49,deck+.41,2.456,.499,.068,'Ivory')
for x in (-5.453,-4.963,-4.471,-3.971,-3.484):
    p.vertical(x,-11.836,deck+.014,deck+.256,.037,'Empire',n=5)
    p.vertical(x,-11.836,deck+.233,deck+.314,.116,'Linen',n=7)
for x in (1.311,2.493,4.616,5.691):
    p.vertical(x,-11.431,deck+.013,deck+.243,.041,'Teak',n=5)
    p.vertical(x,-11.431,deck+.214,deck+.277,.256,'Ivory',n=10)
    for s in (-1,1):
        panel(p,x+s*.39,-11.431,deck+.011,.187,.216,.177,'Verdigris')
        panel(p,x+s*.461,-11.431,deck+.146,.046,.231,.246,'Ivory')
for j in range(19):
    y=-12.39-j*.134
    z=deck+(shore_height(club,y)-deck+.036)*min(1.,j*.24)
    panel(p,0,y,z-.046,1.114,.136,.063,'Platane')
draw(p,'Negresco • pergola',club,0,-level)


group('23  •  Les chaises bleues')
p=city_parts()
entrances=(-48.317,-34.261,-23.571,club,4.174,15.613,29.317,40.381,53.921)
edge=-67.717
for u in [*entrances,67.71]:
    end=u-.613
    count=round((end-edge)/.497)
    for j in range(count+1):
        x=edge+(end-edge)*j/count
        panel(p,x,-10.164,.043,.029,.033,.296,'Ivory')
    for h in (.157,.326):
        panel(p,(end+edge)*.5,-10.163,h,end-edge,.037,.027,'Lime')
    edge=u+.613
for u in entrances:
    for j in range(6):
        v=-10.224-.121*j
        step=(deck if u==club else shore_height(u,-10.871))+.017
        h=(step-level)*(j+1)/6
        panel(p,u,v,h-.11,1.271,.136,.129,'Pale stone')
    for sign in (-1,1):
        x=u+sign*.619
        rail(p,x,-10.151,.349,x,-10.928,h+.317,.021,'Ivory')
        panel(p,x,-10.911,h,.047,.046,.327,'Ivory')
draw(p,'Promenade • rambarde')


def chairs(u,n):
    p=city_parts()
    for i in range(n):
        x=u+i*.237
        panel(p,x,-9.654,.129,.179,.177,.029,'Blue chair')
        for sign in (-1,1):
            X=x+sign*.082
            panel(p,X,-9.716,.013,.016,.014,.209,'Blue chair')
            panel(p,X,-9.598,.013,.016,.014,.289,'Blue chair')
            panel(p,X,-9.657,.213,.024,.171,.017,'Blue chair')
        for j in range(2):
            panel(p,x,-9.593,.21+j*.046,.176,.017,.036,'Blue chair')
    draw(p,'Promenade • chaises bleues')


for u,n in [(-41.712,8),(-31.126,7),(-27.671,8),(-20.141,10),(-16.741,10),
            (-12.697,11),(-9.271,7),(-4.871,9),(.416,8),(6.147,12),(11.714,9),
            (17.337,9),(22.517,10),(25.417,8),(31.171,8),(34.973,9),(43.17,8),
            (47.316,10),(55.771,9)]:
    chairs(u,n)


group('24  •  La Prom’')
surface('Cabriolet red','d62132',.341,.24,('9d131b',(.714,1.361,2.416),.012))
surface('Lacquer','484353',.284,.511,('181b21',(1.41,2.13,.871),.009))
surface('Azur','266ed1',.361,.197,('2152a1',(1.94,1.539,2.076),.011))
surface('Globe','fff1ce',.314,glow=3.677)
p=city_parts()
lights=[]


def garden_lamp(p,u,v,h,twin=False):
    lathe(p,u,v,[(.027,.092),(.237,.081),(.317,.044),(h-.237,.027),
          (h-.219,.044),(h-.136,.033)],'Empire',6)
    for s in (-1,1) if twin else (0,):
        x=u+s*.268
        if twin:
            rail(p,u,v,h-.47,x,v,h-.279,.023,'Empire')
            p.vertical(x,v,h-.297,h-.171,.026,'Empire',n=6)
        p.vertical(x,v,h-.217,h-.171,.049,'Leaf gold',.074,n=6)
        lathe(p,x,v,[(h-.184,.071),(h-.118,.099),(h-.047,.079),(h,.021)],'Globe',7)
    lights.append(site(u,v-.117,h-.114))


for i in range(-11,12):
    u=.141+i*4.931
    if min(abs(u-x) for x in walk)<.441:
        u-=.761
    garden_lamp(p,u,-9.071,1.447,i%3==0)
for i,u in enumerate((-39.117,-32.441,-26.073,-20.737,-16.116,-11.726,-7.332,
                      -2.816,1.716,5.941,10.314,15.142,18.117,22.742,26.117,
                      31.041,36.621,41.476,46.831)):
    garden_lamp(p,u,-3.313,1.637,i%2==0)
for i in range(5):
    garden_lamp(p,3.086,1.417+3.333*i,1.511)
draw(p,'Promenade • réverbères')


# A pair of drop-off bays flank the doors. The sea-side carriageway
# runs east, the inland side west, separated by planted islands.
for u,v,m in [(-38.719,-6.777,'Teal'),(-30.717,-4.931,'Lime'),(-26.343,-7.606,'Lacquer'),
              (-22.871,-4.19,'Azur'),(-20.761,-6.723,'Lime'),(-15.114,-4.167,'Teal'),
              (-11.337,-7.589,'Ivory'),(-7.716,-6.783,'Cabriolet red'),(-5.233,-4.114,'Azur'),
              (-1.417,-7.593,'Empire'),(2.316,-4.171,'Lacquer'),(6.141,-6.784,'Ivory'),
              (9.413,-4.116,'Teal'),(12.491,-7.561,'Cabriolet red'),(17.621,-4.961,'Lime'),
              (22.731,-6.787,'Azur'),(27.117,-4.161,'Teal'),(29.114,-7.693,'Lemon'),
              (34.411,-6.716,'Lime'),(40.417,-4.161,'Lacquer'),(45.421,-7.574,'Azur')]:
    saloon('Promenade • voiture',*site(u,v,.016),1.034,axis if v< -5.8 else axis+pi,m)
for u,v,m in [(3.811,-.773,'Ivory'),(4.936,2.917,'Lacquer'),(3.847,7.551,'Empire')]:
    saloon('Rue de Rivoli • taxi',*site(u,v,.019),1.141,axis+(pi*.5 if u>4 else -pi*.5),m,taxi=True)


# A long black motor car waiting just to the right of the curved canopy.
p=city_parts()
frieze(p,0,0,[(.049,1.214,.493),(.173,1.274,.524),(.247,1.214,.506)],'Lacquer')
frieze(p,-.096,0,[(.213,.849,.476),(.379,.663,.411)],'Steel glass')
panel(p,-.086,0,.369,.713,.439,.043,'Lacquer')
for s in (-1,1):
    for t in (-1,1):
        rail(p,.393*s,.227*t,.117,.394*s,.291*t,.117,.107,'Empire',10)
        rail(p,.393*s,.284*t,.117,.394*s,.297*t,.117,.071,'Cornice',8)
        rail(p,s*.591,t*.169,.181,s*.644,t*.174,.181,.039,'Lantern' if s==1 else 'Cabriolet red',7)
    panel(p,-.081,s*.227,.237,.021,.036,.134,'Empire')
panel(p,.628,0,.118,.041,.191,.121,'Seams')
for i in range(-2,3):
    panel(p,.654,.034*i,.131,.013,.014,.119,'Leaf gold')
panel(p,.61,0,.247,.061,.016,.046,'Leaf gold')
draw(p,'Hôtel • limousine',2.824,-.637,.023,-pi*.5)


clothes=['dd5d29','14469f','1e745f','efd0a1','f23f54','f7eecf','87b6ce','fcea7f']
guests=Random(4612)
walkers=[]
for i in range(-19,23):
    u=i*2.134+guests.uniform(-.481,.544)
    n=guests.choice((1,2,2,3))
    walkers.append((*site(u,-9.371,.013),n))
for u,v,n in [(-23.683,-2.411,3),(-16.316,-2.131,2),(-12.147,-2.514,2),
              (-9.141,-2.873,1),(-6.711,-2.447,2),(-5.443,-3.017,2),
              (-3.314,-2.541,3),(-.617,-2.134,1),(.181,-2.416,2),
              (1.391,-2.837,2),(2.876,-2.331,1),(3.237,.131,2),(2.334,1.337,2),
              (2.137,3.116,1),(2.776,6.174,2),(5.176,-2.443,2),(7.673,-2.881,2),
              (9.753,-2.637,3),(11.147,-2.317,1),(13.173,-2.81,2),
              (17.429,-2.414,1),(19.117,-3.114,2),(25.763,-2.177,3),(29.617,-2.634,2),
              (33.116,-2.613,2),(37.214,-3.074,1)]:
    walkers.append((*site(u,v,.017),n))
for u,v,n in [(-30.441,-14.313,2),(-22.646,-13.741,1),(-18.317,-14.331,2),
              (-8.776,-14.914,2),(-2.617,-14.873,1),(1.765,-11.914,2),
              (4.537,-14.317,2),(7.337,-14.163,1),(10.163,-14.774,2),
              (14.227,-13.481,3),(17.247,-12.674,2),(27.314,-12.217,2)]:
    walkers.append((*site(u,v,shore_height(u,v)-level),n))

def walkway(x,d,z):
    u,v=street(x,d)
    return shore_height(u,v) if v<seawall else z


strollers('Promenade • visiteurs',4197,walkers,clothes,.387,ground=walkway)



group('25  •  Bougainvillées et massifs')
vine=Random(11719)
petals=Batch([foliage('Vine leaves '+h,h) for h in
              ('224522','416421','677b29','779335','adc64c')])
blossoms=Batch([surface('Bracts '+h,h,glow=.068) for h in
                ('a31552','da1d69','f46095','b02074','ed3a9d','ff96bd',
                 'aa3241','ec4c55','ff9982','954777','d4a5bd','fce3d6')])


def cluster(x,d,z,r,tone):
    # Small angular leaves under the bright paper-like bracts.
    bud=xyz(x,d,z)
    for j in range(21):
        a=j*2.399
        t=vine.uniform(-.777,.964)
        v=xyz(cos(a),sin(a),t)
        u=xyz(-sin(a),cos(a),0)
        endpoint=bud+r*v*vine.uniform(.683,1.179)
        shade=vine.choice((0,1,2,3) if t<.217 else (1,2,3,4))
        heart=bud.lerp(endpoint,.567)+up*.23*r
        petals.face([bud,heart-u*r*.279,endpoint,heart+u*r*.279],shade)
        for s in (-1,1):
            start=bud.lerp(endpoint,.68)
            end=start+r*(v*.449+s*u*.321)
            mid=start.lerp(end,.611)+up*.077*r
            side=(start-end).cross(up).normalized()*.157*r
            petals.face([start,mid-side,end,mid+side],vine.choice((1,2,3,4)))
        if tone is None or j%3==0:
            continue
        body=endpoint+up*r*.102
        for k in range(4):
            t=k*pi*.5+a
            w=vine.uniform(.23,.423)*r
            tip=body+xyz(cos(t)*w,sin(t)*w,(.267+.093*k)*r)
            blossoms.leaf(body,tip,w*.612,t+pi*.5,tone+vine.choice((0,1,1,2)),w*.337)


def planter(x,d,z,r,tone):
    p=city_parts()
    lathe(p,0,0,[(0,r*.586),(1.021*r,r*.837),(1.066*r,r),(1.241*r,r),
                 (1.241*r,r*.777),(1.063*r,r*.666)],'Roman tile',7)
    p.vertical(0,0,r,1.069*r,r*.711,'Oak',n=7)
    p.draw('Promenade • terre cuite',x,d,z)
    for j in range(5):
        t=j*2.399
        cluster(x+r*.679*cos(t),d+r*.679*sin(t),z+r*1.512,.981*r,tone)



# Banks of pink blooms on the sides of the pergola, with a few long
# straggling branches slipping over the front edge of the trellis.
for s in (-1,1):
    for j in range(19):
        u=club+s*(.71+.304*j)
        h=deck+.874+vine.uniform(-.064,.053)
        cluster(*site(u,-12.074,h-level),vine.uniform(.123,.237),3 if j%5 else None)
        if j<8:
            cluster(*site(u,-12.217,deck+.211-level),.173,3 if j%2 else 6)
    for k in range(3):
        for j in range(5):
            u=club+s*(.79+k*2.774)
            cluster(*site(u,-12.127,deck+.184*j+.147-level),.169,0 if j%3==0 else None)
    for i in range(17):
        x=11.697+s*1.837
        a=i*2*pi/17
        cluster(*site(x+.783*cos(a),.053+.783*sin(a),.191),.216,(i%3)*3)
for u in [-34.166,-28.77,-23.123,-16.847,-12.371,-8.771,-5.834,-2.627,
          -.457,3.036,10.747,15.174,19.118,22.917,25.89,30.717,37.617]:
    for i in range(5):
        h=vine.uniform(.099,.134)
        u0=u+(i-2)*.287
        cluster(*site(u0,-5.867,h),.189,3 if i%2 else 6)
for j,(u,v) in enumerate([(-19.127,-2.147),(-13.777,-2.061),(-11.471,-2.016),(-7.872,-2.116),
                          (-5.414,-2.447),(-2.412,-2.103),(.779,-2.737),(2.364,-.917),
                          (2.153,2.741),(2.031,5.143),(2.076,8.631),(5.717,-2.161),
                          (10.687,-2.316),(12.736,-2.291),(20.133,-1.916),(24.831,-1.781)]):
    planter(*site(u,v,.024),.151,3*(j%3))
for s in (-1,1):
    for j in (2,3,6):
        a,L,n=(0,14.227,15) if s<0 else (pi/2,12.917,13)
        x,d=move(0,0,a,s*(1.442+L*.5-j*(L-.376)/n),-1.339)
        cluster(*site(x,d,1.923),.151,3 if j%2 else 0)
petals.flush('Promenade leaves • jardinières')['breeze']=.227
blossoms.flush('Bougainvillea')


group('26  •  Piste cyclable')
def bicycle(u,v,jersey,heading):
    p=city_parts()
    for x in (-.146,.146):
        archivolt(p,x,-.011,.086,.074,.074,.013,.022,'Wrought iron',12,0,2*pi)
        p.tube((x,-.021,.086),(x,.021,.086),.019,'Seams',n=5)
        rail(p,x,0,.086,x*.717,0,.239,.011,'Empire')
        rail(p,x,0,.086,-.017,0,.097,.009,'Empire')
    rail(p,-.107,0,.223,.119,0,.194,.013,'Azur')
    rail(p,-.008,0,.093,-.091,0,.224,.011,'Azur')
    rail(p,-.017,0,.097,.117,0,.181,.013,'Azur')
    panel(p,-.077,0,.227,.097,.064,.016,'Lacquer')
    rail(p,.119,-.087,.237,.119,.087,.237,.011,'Empire')
    for s in (-1,1):
        knee=(.044,s*.056,.156-.039*s)
        p.tube((-.068,.026*s,.253),knee,.023,'Lacquer',n=5)
        p.tube(knee,(-.026,.069*s,.103-.061*s),.019,'c27e56',n=5)
        rail(p,.031,.041*s,.344,.119,.069*s,.231,.016,'d89b6d')
    p.tube((-.074,0,.241),(.027,0,.354),.049,jersey,n=6)
    p.vertical(.047,0,.363,.434,.041,'c98961',.037,n=6)
    p.vertical(.051,0,.407,.457,.057,'Ivory',.036,n=7)
    draw(p,'Promenade • cycliste',u,v,.019,heading)


for u,v,m in [(-16.331,-8.626,'Red cloth'),(-9.178,-8.31,'Lemon'),
              (-8.423,-8.31,'Cabriolet red'),(-1.137,-8.631,'Ivory'),
              (2.127,-8.617,'Red cloth'),(7.173,-8.337,'Verdigris'),
              (13.616,-8.633,'Lemon'),(23.716,-8.637,'Red cloth')]:
    bicycle(u,v,m,0 if v< -8.47 else pi)


group('27  •  Les bouées')
surface('Safety yellow','ffcf29',.437,.153,('e97f11',(1.714,3.161,.643),.017))
surface('Paddle','ff7727',.336,.276,('d04124',(1.034,1.841,.436),.009))
p=city_parts()
for i in range(34):
    u=-36.431+i*2.664
    v=-22.791+1.073*cos(.11*u)
    r=.157+.021*cos(4.216*i) if i%3==0 else .107
    lathe(p,u,v,[(.021+r*h,r*e) for h,e in [(-.9,.42),(-.2,.98),(.4,.86),(.95,.3)]],'Safety yellow' if i%3==0 else 'Paddle' if i%3==1 else 'Ivory',8 if i%3==0 else 7)
    if i%3==0:
        p.vertical(u,v,.021+r*.9,.021+r*1.4,r*.3,'Ivory',n=6)
draw(p,'Baignade • balisage',0,0,-level)


# A small sea kayak beyond the swimming area. Both paddlers hold
# double-ended blades, one just entering the water on the near side.
p=city_parts()
run=[(-.919,.011,.109),(-.737,.067,.097),(-.541,.111,.079),(-.187,.137,.076),
     (.194,.136,.074),(.56,.104,.081),(.796,.044,.113),(.973,.008,.162)]
for h,H,r,R,m in [(-.713,.079,.613,.949,'Paddle'),(.071,.719,.949,1,'Safety yellow'),
                  (.703,.867,1.,.967,'Ivory'),(.861,1.091,.967,.751,'Safety yellow')]:
    rings(p,[[(x,w*k*s,z*t) for s,row in [(-1,run),(1,run[::-1])] for x,w,z in row]
             for t,k in [(h,r),(H,R)]],m,False)
p.add([(x,w*.75*s,z*1.091) for s,row in [(-1,run),(1,run[::-1])] for x,w,z in row],
      [tuple(range(16))],'Safety yellow')
for x,s,m in [(-.347,1,'Ivory'),(.294,-1,'Azur')]:
    lathe(p,x,0,[(.061,.109),(.086,.139),(.103,.133)],'Empire',9,stretch=.614)
    p.tube((x-.031,0,.106),(x+.039,0,.264),.054,m,.071,n=6)
    p.tube((x-.017,0,.132),(x+.023,0,.231),.071,'Paddle',.087,n=6)
    p.vertical(x+.06,0,.271,.359,.043,'d48f6d',.04,n=7)
    p.vertical(x+.063,0,.331,.381,.056,m,.036,n=6)
    panel(p,x+.099,0,.332,.083,.081,.017,m)
    for side in (-1,1):
        t=s*side
        rail(p,x+.039,side*.041,.236,x+.131,side*.129,.197+t*.051,.018,'d48f6d')
        b=(x+.137,side*.307,.197+t*.142)
        c=(x+.141,side*.453,.197+t*.214)
        rail(p,x+.131,0,.197,*b,.011,'Lacquer')
        p.tube(b,c,.026,'Ivory',.044,n=6)
draw(p,'Baie des Anges • kayak double',29.121,-27.381,-level,.313)


group('29  •  Devant la plage')
# The bay between the viewer and the hotel: the timber pier of a beach club in
# the lower right corner, an old schooner at anchor, pointus and a sailing
# class. A metre is .22 units on the shingle and grows to .4 at the pier, so
# that people and hulls stay legible in front.
large=Random(3107)
for name_,tone,rough,metal,grain_,share in [
        ('Planches','cfae86',.71,0,('a07e5b',(2.6,2.9,3.4),.007),.55),
        ('Planches claires','dfc49d',.72,0,('b8946b',(2.6,2.9,3.4),.007),.55),
        ('Planches grises','b9a48a',.74,0,('8b755e',(2.6,2.9,3.4),.007),.55),
        ('Orange coach','f0702a',.5,.05,None,.6),
        ('Aile grise','a9b4bd',.6,0,None,.4),
        ('Pilotis','8d7054',.79,0,('5c4634',(3.1,3.4,1.),.012),.5),
        ('Pilotis mouillés','3b332b',.47,0,('231f1b',(3.1,3.4,1.),.01),.4),
        ('Blanc marine','faf6ec',.36,.05,('e4ddcd',(1.3,2.,4.),.003),.7),
        ('Acajou','9a4a22',.22,.1,('632a14',(1.2,8.,10.),.003),.7),
        ('Espar','d79c55',.37,.02,('ab6b31',(1.3,6.,6.),.003),.6),
        ('Pont latté','dcb886',.62,0,('bb9058',(1.1,9.,9.),.003),.6),
        ('Voile ocre','c96a30',.8,0,('9f4b1e',(2.4,2.6,2.),.006),.6),
        ('Voile écrue','f6ead0',.8,0,('decba6',(2.4,2.6,2.),.006),.6),
        ('Toile citron','ffd23f',.76,0,('ecae22',(3.1,3.,2.),.004),.6),
        ('Toile marine','2b5a9c',.76,0,('1b3f72',(3.1,3.,2.),.004),.6),
        ('Carène','a83c2b',.5,.05,None,.5),
        ('Jaune pointu','f4b52e',.42,.1,('dc9320',(1.6,.9,2.),.004),.7),
        ('Bleu pointu','2c75bd',.4,.12,('1e5a98',(1.6,.9,2.),.004),.7),
        ('Rouge pointu','cf3a2a',.42,.1,('a4281f',(1.6,.9,2.),.004),.7),
        ('Vert pointu','2f8069',.42,.1,('205e4d',(1.6,.9,2.),.004),.7),
        ('Bleu clair','86c4e4',.42,.08,('62a4c9',(1.6,.9,2.),.004),.7),
        ('Inox','e3e9ec',.29,.55,None,.3),
        ('Filet','c9772c',.8,0,('7f4517',(9.,9.,7.),.02),.5),
        ('Cordage','dcc394',.7,0,None,.3),
        ('Terre cuite','c4693f',.7,0,None,.4),
        ('Laurier','3c5f33',.8,0,None,.4),
        ('Canisse','d9bf8d',.86,0,('a98b5a',(1.1,13.,5.),.02),.6),
        ('Écume','e6f3f3',.5,0,None,.3),
        ('Écume pâle','a2ccd8',.5,0,None,.3),
        ('Écume fine','6aa6c0',.5,0,None,.3)]:
    surface(name_,tone,rough,metal,grain_)['bake_density']=share
surface('Guirlande','ffd894',.3,glow=6.2)['bake_density']=.4


def veilleuse(name,glass,light,**levels):
    """Glass or cloth with its own colour by day, lit from inside after sunset."""
    m=surface(name,light,.3,.12,glow=1.)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=color(glass)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',levels[phase],frame)
    m['bake_density']=.6


veilleuse('Hublot','3c5968','ffbd66',day=.01,evening=.35,dusk=1.5,night=1.6,dawn=.25)
veilleuse('Toile éclairée','f3e7cb','ffc278',day=.0,evening=.05,dusk=.42,night=.5,dawn=.04)
veilleuse('Fond du bar','8a5a34','ffb865',day=.05,evening=.8,dusk=2.1,night=2.3,dawn=.4)
hauts=('f7f1e2','d2402f','2f6aa8','f2b83a','3f8f7f','e88a6a','fbf8f0','e3d3b0','5b86ad','c9527a')
bas=('2c3a4d','e9e0cc','5a4a40','8f9fae','3d5d84','cbb48c')
maillots=('d2402f','23599b','f2b83a','1f3247','d95a80','2f9488','f08a3c','fbf8f0')
peaux=('e0a67c','d1915f','c27f56','a5663f','e9b890','85563c')
cheveux=('3a2a24','2a2320','6b4731','a77c4e','8f8982','4a352b')


def metre(d):
    return .22+.18*min(1.,max(0.,(-14.-d)/56.))


def houle(x,d):
    """Height of the water, the same waves as above without the surf."""
    u,v=street(x,d)
    phase=.634*sin(.624*u+.26*v)+.437*cos(.671*u-1.432*v)
    z=.021*cos(.477*u+2.363*v+phase)+.017*sin(1.217*u-2.61*v+1.168*phase)
    z+=.008*sin(3.486*u+5.146*v+.717*sin(1.263*u))+.004*sin(8.113*v-2.14*u)
    return z*(.241+.817*ease((shore(u)-v-.414)/6.814))


class Bord(city_parts):
    """Axes of a boat or a deck in a shared batch, in units of k: u ahead, v to port, w up.
    Heel lifts the port side, pitch the bow."""
    def __init__(self,into,x,d,z=0.,turn=0.,k=1.,heel=0.,pitch=0.):
        super().__init__()
        self.into,self.origin=into,(x,d,z)
        c,s,a,b,e,f=cos(turn),sin(turn),cos(heel),sin(heel),cos(pitch),sin(pitch)
        self.axes=[(k*(c*i-s*j),k*(s*i+c*j),k*h) for i,j,h in ((e,0,f),(-b*f,a,b*e),(-a*f,-b,a*e))]

    def place(self,u,v,w):
        return tuple(o+u*i+v*j+w*h for o,i,j,h in zip(self.origin,*self.axes))

    def where(self,u,v,w=0.):
        p=self.place(u,v,w)
        return self.into.where(*p) if isinstance(self.into,Bord) else p

    def add(self,vs,fs,m):
        self.into.add([self.place(*p) for p in vs],fs,m)

    def nappe(self,rows,m,closed=False):
        n=len(rows[0])
        self.add([p for row in rows for p in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def corps(self,anneaux,m):
        """A closed body through rings with the same number of points."""
        self.nappe(anneaux,m,True)
        self.face(anneaux[0][::-1],m)
        self.face(anneaux[-1],m)

    def droit(self,rows,m,n=6):
        """Rings of (u, v, w, radius along u, radius along v), from below."""
        tour=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
        self.corps([[(u+a*c,v+b*s,w) for c,s in tour] for u,v,w,a,b in rows],m)

    def fuseau(self,rows,m,n=7):
        """Rings of (u, v, w, half width, half height), from the tail."""
        tour=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
        self.corps([[(u,v+a*c,w+b*s) for c,s in tour] for u,v,w,a,b in rows],m)

    def fil(self,path,r,m,n=4):
        for a,b in zip(path,path[1:]):
            self.tube(a,b,r,m,n=n)


def quidam(q,u,v,w,turn=0.,assis=False,h=None,haut=None,jambes=None,bain=None,bras=True,chapeau=None):
    """Somebody who stands at height w or sits on a seat of that height and looks along turn."""
    f=Bord(q,u,v,w,turn,h or large.uniform(1.6,1.84))
    peau=large.choice(peaux)
    if bain:
        haut,jambes=(bain if large.random()<.45 else peau),peau
    haut,jambes=haut or large.choice(hauts),jambes or large.choice(bas)
    if assis:
        for s in (-1,1):
            f.tube((0,s*.055,.045),(.25,s*.07,.05),.054,jambes,.045,5)
            f.tube((.25,s*.07,.065),(.275,s*.065,-.21),.042,jambes,.032,5)
    else:
        pas=large.uniform(-.09,.09)
        for s in (-1,1):
            f.tube((s*pas,s*.055,0),(0,s*.05,.48),.038,jambes,.057,5)
    z=-.42*assis
    f.droit([(0,0,z+.44,.076,.1),(0,0,z+.58,.068,.088),(.006,0,z+.76,.072,.124),(0,0,z+.835,.034,.05)],haut,5)
    if bain and haut==peau:
        f.droit([(0,0,z+.41,.084,.108),(0,0,z+.55,.08,.102)],bain,5)
    for s in (-1,1) if bras else ():
        f.tube((0,s*.12,z+.79),(large.uniform(.02,.17),s*.15,z+.51),.033,peau if bain or large.random()<.6 else haut,.025,4)
    f.droit([(.012,0,z+.82,.03,.032),(.02,0,z+.89,.056,.051),(.016,0,z+.96,.043,.04)],peau,5)
    f.droit([(-.013,0,z+.88,.058,.059),(-.004,0,z+.955,.061,.059),(0,0,z+1.005,.028,.028)],chapeau or large.choice(cheveux),5)
    if chapeau:
        f.droit([(0,0,z+.93,.125,.12),(0,0,z+.95,.12,.115)],chapeau,7)
    return f,peau


def bronzeur(q,u,v,w,turn,bain=None,dos=False):
    """Somebody stretched out, head at +u."""
    f=Bord(q,u,v,w,turn,large.uniform(1.62,1.8))
    peau,bain=large.choice(peaux),bain or large.choice(maillots)
    for s in (-1,1):
        f.tube((-.5,s*.06,.035),(-.05,s*.05,.055),.03,peau,.05,5)
        f.tube((.32,s*.12,.05),(.12 if dos else .5,s*(.2 if dos else .17),.04),.03,peau,.022,4)
    f.fuseau([(-.1,0,.06,.09,.055),(.08,0,.06,.085,.055),(.1,0,.06,.09,.056)],bain,6)
    f.fuseau([(.1,0,.06,.088,.055),(.3,0,.065,.12,.06),(.4,0,.06,.05,.04)],peau if large.random()<.6 else bain,6)
    f.fuseau([(.41,0,.06,.045,.045),(.48,0,.07,.055,.058),(.55,0,.065,.03,.035)],large.choice(cheveux),6)


def nageur(b,x,d,turn,bonnet,k=None):
    """Head, shoulders and arms at the surface."""
    f=Bord(b,x,d,houle(x,d)+.004,turn,1.7*(k or metre(d)))
    peau=large.choice(peaux)
    f.fuseau([(-.34,0,-.05,.06,.04),(-.12,0,0,.13,.07),(.04,0,.01,.14,.075),(.12,0,.0,.05,.05)],peau,6)
    f.droit([(.17,0,.03,.045,.045),(.19,0,.1,.06,.055),(.18,0,.16,.045,.042)],peau,6)
    f.droit([(.165,0,.11,.066,.06),(.165,0,.165,.058,.053),(.17,0,.2,.024,.022)],bonnet,6)
    f.tube((.02,-.15,.03),(.34,-.24,.03),.034,peau,.025,4)
    f.tube((.02,.15,.03),(.2,.33,.02),.034,peau,.025,4)


def coque(q,plan,virures,elan=lambda u,w: 0.):
    """A hull with its bow at +u. plan lists (u, half beam) from the stern. The strakes run up from the keel as
    (share of the beam, height, paint of the strake above). The last pair is the inside of the bulwark."""
    virures=[(k,z if callable(z) else (lambda u,z=z: z),m) for k,z,m in virures]
    rangs=[[[(u+elan(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in virures]
    for i,(a,b,(_,_,m)) in enumerate(zip(rangs,rangs[1:],virures)):
        q.nappe([a[0],b[0]],m)
        q.nappe([b[1],a[1]],m)
        if i<len(virures)-2:
            q.face([a[0][0],b[0][0],b[1][0],a[1][0]],m)
            q.face([a[1][-1],b[1][-1],b[0][-1],a[0][-1]],m)
    return rangs


class Mousse:
    """White water in slivers that follow the waves. Those that touch lie at heights of their own."""
    def __init__(self):
        self.b,self.pose=city_parts(),[]

    def trait(self,x,d,l,w,a,teinte):
        pris={h for u,v,r,h in self.pose if hypot(x-u,d-v)<l+r}
        rang=next(h for h in range(99) if h not in pris)
        self.pose.append((x,d,l,rang))
        c,s=cos(a),sin(a)
        rim=[(x+l*u*c-w*v*s,d+l*u*s+w*v*c) for u,v in ((-1,0),(0,-1),(1,0),(0,1))]
        z=max(houle(x,d),sum(houle(*p) for p in rim)/4)+.017+.0065*rang
        self.b.add([(*p,z) for p in rim],[(0,1,2,3)],('Écume','Écume pâle','Écume fine')[min(2,max(0,int(3*teinte)))])

    def draw(self,name):
        ob=self.b.draw(name,0,0,0)
        ob.visible_shadow=ob.visible_glossy=False


def sillage(name,x,d,turn,L,B,n=60,k=1.,etrave=1.):
    """Broken water at the stem, two waves that open out and a churned trail that thins out astern."""
    r,f=Random(round(100*L+n)),Mousse()
    def trait(u,v,t,l,w,a):
        f.trait(*move(x,d,turn,u,v),l,w,turn+a,t)
    for s in (-1,1):
        for i in range(n):
            t=(i+.8*r.random())/n
            e=(1-.5*t)*r.uniform(.6,1.3)*k
            trait((.4-2.*t)*L,s*B*(.3+1.5*t**.85)*etrave+r.uniform(-.08,.08)*(.4+t)*B,1.2*t+r.uniform(-.05,.2),.36*e,(.038+.016*t)*e,pi-s*atan2(1.5*B*etrave,2.*L)+r.uniform(-.12,.12))
    for i in range(round(3.4*n)):
        t=r.random()**1.35
        e=(1-.55*t)*r.uniform(.5,1.2)*k
        trait(-.5*L-2.2*L*t,B*r.uniform(-.34,.34)*(1+.5*t),1.25*t+r.uniform(-.15,.3),.28*e,.054*e,r.uniform(-.16,.16))
    f.draw(name)


def pavillon(name,x,d,z,l,h,turn,teinte,n=6,pointe=0.):
    """A flag with its hoist at (x, d) and its top at z, blown out along turn. A pennant narrows by the share pointe."""
    b,c,s=city_parts(),cos(turn),sin(turn)
    def at(i,j):
        t=i/n
        pli=.075*l*t*sin(6.6*t+.8*j/n)
        return x+c*l*t-s*pli,d+s*l*t+c*pli,z-h*(.5+(j/n-.5)*(1-pointe*t))-.12*l*t*t
    for i in range(n):
        for j in range(n):
            b.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],teinte(i,j))
    b.draw(name,0,0,0)['breeze']=1.


def guirlande(q,a,b,creux,n,r=.1):
    """Bulbs on a wire between two points."""
    a,b=Vector(a),Vector(b)
    at=lambda t: a.lerp(b,t)-up*4*creux*t*(1-t)
    m=max(4,round(n/3))
    q.fil([at(i/m) for i in range(m+1)],.022,'Empire',3)
    for i in range(n):
        p=at((i+.5)/n)-up*.1
        q.add([p+up*r,p-up*r,*(p+Vector((.9*r*cos(t*pi/2),.9*r*sin(t*pi/2),0)) for t in range(4))],
              [(0,2+t,2+(t+1)%4) for t in range(4)]+[(1,2+(t+1)%4,2+t) for t in range(4)],'Guirlande')


def ombrelle(q,u,v,w,r,h,toiles,n=8):
    q.vertical(u,v,w-.05,w+h,.045,'Blanc marine',n=5)
    for i in range(n):
        a,c=i*2*pi/n+.2,(i+1)*2*pi/n+.2
        e,f=((u+r*cos(t),v+r*sin(t)) for t in (a,c))
        m=toiles[i%len(toiles)]
        q.face([(*e,w+.8*h),(*f,w+.8*h),(u,v,w+1.02*h)],m)
        q.face([(*e,w+.7*h),(*f,w+.7*h),(*f,w+.8*h),(*e,w+.8*h)],m)


def bouee_ronde(q,u,v,w,turn=0.,r=.36):
    """A life ring that hangs upright and shows its face along -v."""
    f=Bord(q,u,v,w,turn)
    for i in range(8):
        a,c=i*pi/4,(i+1)*pi/4
        f.nappe([[(R*r*cos(t),y*r,R*r*sin(t)) for t in (a,c)] for R,y in ((.5,-.1),(.75,-.25),(1.,-.1),(.75,.15))],
                'Blanc marine' if i%2 else 'Cabriolet red')


def pointu(q,fond,robe,liston,pavois,taud=None):
    """Seven metres of painted wood, pointed at both ends, with the tall stem head of the coast, the capian."""
    demi=lambda u: 1.2*max(0.,1-abs(u/3.4)**2.5)**.78+.035
    livet=lambda u: .62+.42*abs(u/3.4)**2.2+.08*u/3.4
    elan=lambda u,w: .26*(u/3.4)**3*(w-.2)
    us=(-3.4,-3.2,-2.7,-2.1,-1.3,-.4,.5,1.3,2.,2.6,3.1,3.4)
    coque(q,[(u,demi(u)) for u in us],
          [(.2,-.42,fond),(.78,.06,robe),(1.,lambda u:livet(u)-.31,liston),(1.07,lambda u:livet(u)-.27,liston),(1.07,lambda u:livet(u)-.17,liston),
           (1.,lambda u:livet(u)-.14,pavois),(1.01,livet,'Espar'),(1.05,lambda u:livet(u)+.03,'Espar'),(.93,lambda u:livet(u)+.03,'Espar'),(.93,lambda u:livet(u)-.09,'')],elan)
    pont=lambda u: livet(u)-.09
    bord=lambda u,k,w: (u+elan(u,w),k*demi(u),w)
    # Decks fore and aft with a little camber, narrow side decks round the well.
    for part in ((.9,1.4,2.,2.6,3.1,3.38),(-3.38,-3.,-2.6,-2.1)):
        q.nappe([[bord(u,k,pont(u)+h) for u in part] for k,h in ((-.94,0),(0,.07),(.94,0))],'Bleu clair' if robe=='Blanc marine' else 'Voile écrue')
    puits=(-2.1,-1.3,-.4,.4,.9)
    for s in (-1,1):
        rows=[[bord(u,s*k,pont(u)) for u in puits] for k in (.94,.7)]
        q.nappe(rows if s<0 else rows[::-1],'Bleu clair' if robe=='Blanc marine' else 'Voile écrue')
        mur=[[bord(u,s*.7,.12) for u in puits],[bord(u,s*.7,pont(u)+.1) for u in puits]]
        q.nappe(mur if s>0 else mur[::-1],'Espar')
        q.fil([bord(u,s*.71,pont(u)+.09) for u in puits],.035,'Acajou',4)
    q.nappe([[bord(u,k,.12) for u in puits] for k in (-.7,.7)],'Pont latté')
    for u,e in ((-2.1,1),(.9,-1)):
        a,c=bord(u,-.72,0.),bord(u,.72,0.)
        cote=[(u,a[1],.1),(u,c[1],.1),(u,c[1],pont(u)+.12),(u,a[1],pont(u)+.12)]
        q.face(cote[::e],'Espar')
    q.block(-.55,0,.4,.95,.62,.56,'Blanc marine')
    q.block(-.55,0,.7,1.05,.72,.05,pavois if pavois!='Blanc marine' else liston)
    for u in (-1.75,.45):
        q.block(u,0,.52,.3,1.35,.07,'Espar')
    # The stem head and the stern post with rudder and tiller.
    q.tube((3.4,0,-.4),(3.79,0,1.6),.075,'Blanc marine',.07,6)
    q.droit([(3.79,0,1.56,.09,.09),(3.8,0,1.63,.14,.12),(3.81,0,1.76,.1,.09)],liston,6)
    q.tube((-3.38,0,-.4),(-3.66,0,1.28),.07,'Blanc marine',.06,6)
    q.block(-3.74,0,.32,.36,.07,1.3,liston)
    q.tube((-3.72,0,1.12),(-2.5,.08,1.18),.032,'Espar',n=4)
    for u in (2.7,-2.75):
        for s in (-1,1):
            q.vertical(u,s*.34,pont(u),pont(u)+.32,.05,'Espar',n=5)
    if taud:
        arc=[(1.02*sin(a),1.05+1.05*cos(a)**.7) for a in (-pi/2+.02,-1.05,-.52,0,.52,1.05,pi/2-.02)]
        for u in (-1.95,-.55,.85):
            q.fil([(u,v,w) for v,w in arc],.03,'Inox',3)
        for i in range(6):
            q.nappe([[(u,v,w+.03-.05*(u>-1.9)*(u<.8)) for u in (-2.05,-.55,.95)] for v,w in arc[i:i+2]],taud[i%len(taud)])


def mat_latin(q,toile,vent=1.,large_=False):
    """The short mast and the long yard of a lateen sail, furled along the boat or set and drawing."""
    q.tube((.72,0,.2),(.98,0,3.7),.075,'Espar',.05,6)
    q.droit([(.985,0,3.7,.06,.06),(.99,0,3.82,.07,.07),(1.,0,3.9,.02,.02)],'Cabriolet red',5)
    if not large_:
        a,c=Vector((3.35,.22,1.75)),Vector((-3.35,.1,2.75))
        q.fil([a.lerp(c,t/5)+Vector((0,0,.12*sin(t*pi/5))) for t in range(6)],.05,'Espar',5)
        q.fuseau([(a.lerp(c,t)[0],a.lerp(c,t)[1],a.lerp(c,t)[2]-.1+.12*sin(t*pi),r,r) for t,r in ((.97,.03),(.8,.1),(.55,.14),(.3,.13),(.08,.03))],toile,6)
        for s in (-1,1):
            q.fil([(.97,0,3.55),(-.1,s*1.1,.75)],.02,'Cordage',3)
        return
    bas_,haut_,ecoute=Vector((3.5,.1*vent,1.05)),Vector((-2.35,.55*vent,8.3)),Vector((-2.95,1.55*vent,1.55))
    q.fil([bas_.lerp(haut_,t/7)+Vector((.12*sin(t*pi/7),0,.18*sin(t*pi/7))) for t in range(8)],.055,'Espar',5)
    n,m=11,9
    def voile(i,j):
        s,t=.01+.985*i/n,j/m
        p=bas_.lerp(haut_,s).lerp(ecoute,t)
        return p+Vector((.12*sin(s*pi)*(1-t),vent*14.*(1-t)*(1-s)*(1-t)*s*t*.8+.04*vent,.18*sin(s*pi)*(1-t)))
    for i in range(n):
        m_=toile if i not in (3,4) else 'Voile écrue' if toile!='Voile écrue' else 'Voile ocre'
        for j in range(m-1):
            q.face([voile(i,j),voile(i+1,j),voile(i+1,j+1),voile(i,j+1)],m_)
        q.face([voile(i,m-1),voile(i+1,m-1),tuple(ecoute+Vector((0,.04*vent,0)))],m_)
    q.fil([ecoute,(-2.5,.5*vent,.95)],.022,'Cordage',3)
    for s in (-1,1):
        q.fil([(.97,0,3.55),(-.4,s*1.12,.75)],.02,'Cordage',3)


def filet(q,u,v,w,a,b,h,bouchons=9,m='Filet'):
    """A net thrown down in folds, with its corks."""
    n=10
    q.corps([[(u+a*r*large.uniform(.85,1.1)*cos(2*pi*i/n),v+b*r*large.uniform(.85,1.1)*sin(2*pi*i/n),w+h*(t+large.uniform(-.08,.08)*(0<t<1)))
              for i in range(n)] for t,r in ((-.1,1.),(.36,.95),(.7,.72),(.95,.36),(1.,.08))],m)
    for i in range(bouchons):
        c=i*2.399
        r=.35+.6*i/bouchons
        q.droit([(u+a*r*cos(c),v+b*r*sin(c),w+h*(1.12-r*r*.8)+z,e,e) for z,e in ((-.06,.02),(0,.07),(.06,.02))],'Safety yellow' if i%3 else 'Voile écrue',5)


def mouillage(q,u,w,longueur=3.6,teinte='Paddle'):
    """A line from the bow to a mooring buoy."""
    a,c=Vector((u,0,w)),Vector((u+longueur,.35,.16))
    q.fil([a.lerp(c,t/5)-up*.5*(t/5)*(1-t/5) for t in range(6)],.025,'Cordage',3)
    q.droit([(u+longueur,.35,z,r,r) for z,r in ((-.3,.14),(-.08,.3),(.14,.3),(.32,.1))],teinte,8)


def goelette(q):
    """A white schooner of about 1910, 24 metres on deck, sails furled and bulbs from end to end."""
    livet=lambda u: 1.35+1.*max(0.,(u+2.)/14.)**2+.32*max(0.,(-u-4.)/8.)**2
    elan=lambda u,w: (w-livet(u))*(1.05*max(0.,(u-4.)/8.)**1.3-1.5*max(0.,(-u-4.)/8.)**1.3)
    plan=[(-11.9,.72),(-11.2,1.2),(-9.6,1.75),(-7.4,2.16),(-4.6,2.45),(-1.4,2.56),(1.6,2.47),(4.4,2.12),(6.8,1.6),(9.,1.),(10.8,.45),(12.,.05)]
    demi=lambda u: next(b+(c-b)*(u-a)/(e-a) for (a,b),(e,c) in zip(plan,plan[1:]) if u<=e)
    coque(q,plan,[(.3,-.8,'Carène'),(.88,.22,'Vert pointu'),(.91,.36,'Blanc marine'),(1.,lambda u:livet(u)-.42,'Leaf gold'),(1.003,lambda u:livet(u)-.35,'Blanc marine'),
                  (1.01,livet,'Acajou'),(1.05,lambda u:livet(u)+.02,'Acajou'),(1.05,lambda u:livet(u)+.1,'Acajou'),(.94,lambda u:livet(u)+.1,'Blanc marine'),(.94,lambda u:livet(u)-.42,'')],elan)
    pont=lambda u: livet(u)-.42
    q.nappe([[(u+elan(u,pont(u)),k*b,pont(u)+(.05 if k==0 else 0)) for u,b in plan] for k in (-.94,0,.94)],'Pont latté')
    # Portholes on both sides, a hair in front of the planking.
    for s in (-1,1):
        for i in range(9):
            u=-6.6+1.5*i
            w=.68
            b=(.91+.09*(w-.36)/(livet(u)-.78))*demi(u)+.03
            tour=[(u+.14*cos(t*pi/4),s*b,w+.14*sin(t*pi/4)) for t in range(8)]
            q.face(tour if s<0 else tour[::-1],'Hublot')
    def rouf(u0,u1,b,h,n,toit='Blanc marine'):
        w=pont((u0+u1)/2)
        for m,z0,z1,e in (('Acajou',-.1,h,0.),(toit,h,h+.1,.12)):
            q.corps([[(u0-e,-b-e,w+z),(u1+e,-b*.92-e,w+z),(u1+e,b*.92+e,w+z),(u0-e,b+e,w+z)] for z in (z0,z1)],m)
        for i in range(n):
            u=u0+(u1-u0)*(i+.5)/n
            for s in (-1,1):
                v=s*(b-.08*b*(u-u0)/(u1-u0)+.02)
                l=.3*(u1-u0)/n
                rang=[(u-l,v,w+.34*h),(u+l,v,w+.34*h),(u+l,v,w+.8*h),(u-l,v,w+.8*h)]
                q.face(rang if s<0 else rang[::-1],'Hublot')
        v0=[(u1+.02,s*b*.5,w+z) for s,z in ((-1,.34*h),(1,.34*h),(1,.8*h),(-1,.8*h))]
        q.face(v0,'Hublot')
        return w+h+.1
    toit=rouf(-7.2,-3.4,1.15,.95,4)
    rouf(-.4,2.8,1.05,.8,3)
    rouf(5.2,6.2,.55,.42,1,'Hublot')
    q.block(-5.3,0,toit+.05,2.6,.1,.08,'Espar')
    q.droit([(8.6,0,pont(8.6)+z,r,r) for z,r in ((0,.26),(.2,.16),(.42,.24),(.5,.1))],'Leaf gold',7)
    # Two masts with crosstrees, shrouds, booms and gaffs with the sails made fast on them.
    for u,h,fin,barre in ((4.1,17.2,-.2,2.35),(-2.1,19.6,-11.8,2.3)):
        w=pont(u)
        q.tube((u,0,w),(u-.35,0,h),.17,'Espar',.075,7)
        q.droit([(u-.35,0,h-.05,.1,.1),(u-.35,0,h+.12,.13,.13),(u-.35,0,h+.22,.03,.03)],'Blanc marine',6)
        x=u-.35*.62
        q.block(x,0,.62*h,.1,2.5,.09,'Espar')
        for s in (-1,1):
            q.fil([(u-.35,0,h-.3),(x,s*1.2,.62*h),(x-.1,s*(demi(u)-.04),livet(u)+.1)],.028,'Empire',3)
            for e in (.75,1.5):
                q.fil([(x,0,.66*h),(u-e,s*(demi(u-e)-.04),livet(u-e)+.1)],.028,'Empire',3)
        a,c=Vector((u-.28,0,w+barre)),Vector((fin,0,w+barre+.35))
        q.tube(a,c,.1,'Espar',.075,6)
        for dz,r,e in ((.27,.25,.96),(.62,.1,.8)):
            pts=[(t,k*r) for t,k in ((.02,.5),(.1,1.05),(.35,1.),(.7,.82),(.94,.45),(1.,.12))]
            if dz>.5:
                q.tube(a+Vector((0,0,dz)),a.lerp(c,e)+Vector((0,0,dz-.1)),r,'Espar',.06,5)
            else:
                q.fuseau([(*(a.lerp(c,t*e)+Vector((0,0,dz)))[:],k,k*1.15) for t,k in pts][::-1],'Voile écrue',7)
        for t in (.15,.3,.45,.6,.75,.9):
            p=a.lerp(c,t*.96)
            q.droit([(p[0],0,p[2]+z,.04,r) for z,r in ((.02,.2),(.27,.29),(.53,.18))],'Toile marine',6)
        q.fil([(u-.33,0,.86*h),(fin*.6+u*.4,0,w+barre+.75)],.026,'Empire',3)
    # Bowsprit with the furled jib, bobstay, forestays and the stay between the masts.
    beau=(16.4,0,3.35)
    q.tube((10.4,0,livet(10.4)+.14),beau,.13,'Espar',.07,6)
    q.fuseau([(u,0,2.41+(u-10.4)*.157+.09+r,r,r) for u,r in ((16.1,.03),(15.,.13),(13.4,.18),(12.,.15),(11.3,.05))],'Voile écrue',6)
    q.fil([beau,(11.3,0,.5)],.035,'Empire',3)
    for p,r in (((3.75,0,17.),beau),((3.8,0,13.6),(12.,0,livet(12)+.1)),((-2.4,0,19.4),(3.75,0,17.)),((-2.43,0,19.4),(-11.7,0,livet(-11.7)+.1))):
        q.fil([p,r],.028,'Empire',3)
    guirlande(q,(16.3,0,3.5),(3.75,0,17.1),1.1,20,.13)
    guirlande(q,(3.75,0,17.1),(-2.4,0,19.5),.5,8,.13)
    guirlande(q,(-2.4,0,19.5),(-11.8,0,livet(-11.8)+1.7),1.2,22,.13)
    # An awning over the after deck, with the table laid below it.
    w=pont(-9.)
    for s in (-1,1):
        rows=[[(u,s*2.05,w+2.05) for u in (-11.1,-9.3,-7.5)],[(u,s*1.1,w+2.62) for u in (-11.1,-9.3,-7.5)],[(u,0,w+2.98) for u in (-11.1,-9.3,-7.5)]]
        q.nappe(rows if s<0 else rows[::-1],'Toile éclairée')
        for u in (-11.,-7.6):
            q.vertical(u,s*min(2.,.9*demi(u)),pont(u),w+2.06,.035,'Inox',n=4)
    q.block(-9.2,0,w+.72,1.7,.95,.07,'Espar')
    q.vertical(-9.2,0,w+.0,w+.7,.12,'Acajou',n=6)
    for u in (-9.6,-8.8):
        q.droit([(u,0,w+.76,.1,.1),(u,0,w+1.02,.1,.1)],'Lantern',6)
    for u,v,a in ((-9.8,.95,-pi/2),(-9.,.95,-pi/2),(-9.5,-.95,pi/2),(-8.7,-.95,pi/2)):
        quidam(q,u,v,w+.5,a+large.uniform(-.2,.2),True)
        q.block(u,v+.05*(1 if v>0 else -1),w+.24,.62,.5,.46,'Blanc marine')
    # The crew on deck.
    quidam(q,8.,.55,pont(8.),1.2,haut='fbf8f0',jambes='2c3a4d')
    quidam(q,3.4,1.5,pont(3.4),2.1,haut='fbf8f0',jambes='2c3a4d',chapeau='Blanc marine')
    quidam(q,-2.9,1.75,pont(-2.9),1.7,haut='2f6aa8',jambes='e9e0cc')
    quidam(q,1.1,-.3,pont(1.)+.92,.6,True,bain='d2402f')
    bronzeur(q,2.,.35,pont(2.)+.92,pi,'23599b')
    # The ladder down to the tender on the near side.
    h=pont(-1.2)
    for i in range(6):
        q.block(-1.-.36*i,2.86,h-.05-.24*i,.34,.62,.05,'Espar')
    for v in (2.58,3.14):
        q.fil([(-.9,v,h+.9),(-3.,v,h-.45)],.03,'Inox',4)
        q.fil([(-.85,v,h-.02),(-2.98,v,h-1.4)],.04,'Blanc marine',4)
    # Anchor chain, staff and jack.
    q.fil([(10.3,.6,1.5),(10.9,.85,.7),(11.2,1.,-.3)],.045,'Empire',4)
    q.tube((-11.75,0,livet(-11.8)+.1),(-12.25,0,livet(-11.8)+1.75),.045,'Espar',n=5)


def canot(q):
    """A varnished runabout with two cockpits, white leather and a chrome windscreen."""
    plan=[(-3.6,.96),(-2.7,1.12),(-1.2,1.2),(.2,1.16),(1.3,1.01),(2.2,.75),(3.,.4),(3.55,.12),(3.7,.03)]
    livet=lambda u: .8+.22*max(0.,(u+.6)/4.3)**1.7-.12*max(0.,(-u-1.)/2.6)
    demi=lambda u: next(b+(c-b)*(u-a)/(e-a) for (a,b),(e,c) in zip(plan,plan[1:]) if u<=e)
    elan=lambda u,w: .75*max(0.,(u-1.)/2.7)**1.4*(w-livet(u))-.3*max(0.,(-u-2.6)/1.)*(livet(u)-w)*-1.
    coque(q,plan,[(.55,-.3,'Carène'),(.86,.14,'Blanc marine'),(.9,.24,'Acajou'),(1.,lambda u:livet(u)-.05,'Inox'),(1.02,livet,'Acajou'),(.9,lambda u:livet(u)+.05,'')],elan)
    bord=lambda u,k,w: (u+elan(u,w),k*demi(u),w)
    def tole(us,m,k0=-.9,k1=.9,z=.05):
        q.nappe([[bord(u,k,livet(u)+z+h) for u in us] for k,h in ((k0,0),(k0/2+k1/2,.05),(k1,0))],m)
    tole((1.15,1.7,2.2,3.,3.55,3.68),'Acajou')
    tole((-.95,-.72),'Acajou')
    tole((-3.58,-2.9,-2.15),'Acajou')
    # Two maple seams on the foredeck and on the engine hatch.
    for k in (-.34,.3):
        for us in ((1.17,2.2,3.),(-3.55,-2.17)):
            q.nappe([[(p[0],p[1],p[2]+.035) for p in (bord(u,k+e,livet(u)+.05+.05*(1-abs(k+e)/.9)) for u in us)] for e in (0,.05)],'Pont latté')
    for us in ((-2.15,-1.5,-.95),(-.72,.2,1.15)):
        for s in (-1,1):
            rows=[[bord(u,s*k,livet(u)+.05) for u in us] for k in (.9,.76)]
            q.nappe(rows if s<0 else rows[::-1],'Acajou')
            mur=[[bord(u,s*.76,w) for u in us] for w in (.3,.62)]+[[bord(u,s*.76,livet(u)+.05) for u in us]]
            q.nappe(mur if s>0 else mur[::-1],'Voile écrue')
        q.nappe([[bord(u,k,.3) for u in us] for k in (-.76,.76)],'Pont latté')
        a=us[0]
        q.block(a+.33,0,.46,.55,1.55*demi(a)*.92,.3,'Voile écrue')
        q.block(a+.09,0,.72,.15,1.55*demi(a)*.92,.5,'Voile écrue')
    for s in (-1,1):
        rang=[(1.08,s*.02,livet(1.)+.05),(.72,s*.98,livet(1.)+.05),(.5,s*.9,livet(1.)+.52),(.84,s*.02,livet(1.)+.56)]
        q.face(rang[::s],'Hublot')
        q.fil([rang[1],rang[2],rang[3]],.022,'Inox',4)
    q.vertical(3.25,0,livet(3.25)+.05,livet(3.25)+.2,.05,'Inox',n=6)
    q.tube((-3.45,0,livet(-3.45)+.05),(-3.7,0,1.55),.022,'Inox',n=4)
    quidam(q,-.3,-.42,.61,.05,True,haut='fbf8f0',jambes='e9e0cc',chapeau='Voile écrue')
    quidam(q,-.3,.42,.61,-.15,True,bain='d2402f')
    quidam(q,-1.75,.1,.61,.4,True,haut='2f6aa8')


def deriveur(q,teinte,vent=1.,seconde=None):
    """A small training dinghy with its sail drawing and a child on the gunwale."""
    plan=[(-1.75,.48),(-.9,.66),(.1,.67),(1.,.49),(1.55,.24),(1.8,.06)]
    livet=lambda u: .4+.12*max(0.,u/1.8)**2
    coque(q,plan,[(.35,-.2,'Blanc marine'),(.9,.12,'Blanc marine'),(1.,lambda u:livet(u)-.09,teinte),(1.07,livet,teinte),(.86,livet,'Blanc marine'),(.8,.16,'')])
    q.nappe([[(u,k*b,.16) for u,b in plan] for k in (-.8,.8)],'Voile écrue')
    q.block(.98,0,.42,.13,.96,.06,'Espar')
    pied,tete=Vector((.98,0,.95)),Vector((.82,vent*.06,5.35))
    q.tube((.99,0,.2),tete+up*.06,.045,'Inox',.03,5)
    ecoute=Vector((-1.6,vent*.72,.98))
    q.tube(pied-up*.05,ecoute-up*.05,.035,'Inox',n=4)
    n,m=7,4
    def voile(i,j):
        s,t=i/n,j/m
        a=pied.lerp(tete,s)
        corde=(1-s)**.8*(1.-.02)+.05
        return a+Vector((-2.56*corde*t,vent*(.72*corde*t*(1+.35*s)+.34*sin(pi*min(1.,1.15*t))*(1-s)**.5),0))
    for i in range(n):
        for j in range(m):
            q.face([voile(i,j),voile(i,j+1),voile(i+1,j+1),voile(i+1,j)],(seconde or teinte) if i>4 or seconde and i==0 else 'Voile écrue')
    quidam(q,-.62,-vent*.5,.45,vent*pi/2,True,1.42,large.choice(('f07f2c','f2c53d','d2402f')),'2c3a4d',chapeau=None)
    q.tube((-1.75,0,.42),(-.8,-vent*.12,.5),.025,'Espar',n=4)
    q.block(-1.86,0,.02,.07,.26,.9,'Espar')


def zodiac(q):
    """The coach's inflatable."""
    for s in (-1,1):
        q.fil([(-2.5,s*.86,.34),(1.1,s*.86,.36),(2.05,s*.55,.44),(2.55,0,.52)],.26,'Orange coach',7)
        q.tube((-2.9,s*.86,.33),(-2.5,s*.86,.34),.1,'Orange coach',.26,7)
    q.block(-.35,0,.22,4.1,1.3,.12,'Bleu clair')
    q.block(.35,0,.66,.5,.62,.85,'Blanc marine')
    q.add([(.58,-.3,1.08),(.58,.3,1.08),(.4,.28,1.42),(.4,-.28,1.42)],[(0,1,2,3)],'Hublot')
    q.block(-.62,0,.5,.55,.6,.5,'Toile marine')
    q.block(-2.62,0,.72,.42,.36,.62,'Empire')
    q.block(-2.66,0,.2,.22,.18,.8,'Empire')
    q.fil([(-2.15,-.75,.5),(-2.2,-.7,1.75),(-2.2,.7,1.75),(-2.15,.75,.5)],.035,'Inox',4)
    quidam(q,-.22,0,.27,.12,haut='d2402f',jambes='2c3a4d',chapeau='Blanc marine')


def pedalo(q,teinte):
    """Two floats, a wheel in its box, two pairs of seats side by side."""
    for s in (-1,1):
        q.corps([[(u,s*.62+v*b,w) for v,w in ((-.27,.36),(-.25,-.02),(0,-.14),(.25,-.02),(.27,.36))]
                 for u,b in ((-1.7,.75),(-1.45,1.),(1.05,1.),(1.6,.62),(1.86,.12))][::-1],teinte)
    q.block(-.1,0,.4,2.7,1.62,.09,'Blanc marine')
    q.block(-1.05,0,.62,.95,.42,.36,teinte)
    for s in (-1,1):
        q.block(-.28,s*.42,.6,.5,.52,.32,'Blanc marine')
        q.face([(-.52,s*.42-.26,.7),(-.52,s*.42+.26,.7),(-.72,s*.42+.25,1.3),(-.72,s*.42-.25,1.3)][::-1],'Blanc marine')
        q.face([(-.56,s*.42-.26,.7),(-.56,s*.42+.26,.7),(-.76,s*.42+.25,1.3),(-.76,s*.42-.25,1.3)],teinte)
        q.block(.62,s*.42,.6,.2,.3,.3,teinte)
        quidam(q,-.3,s*.42,.8,.0,True,bain=large.choice(maillots))


def planche(q,teinte,pagaie=1,enfant=False):
    """A paddle board and the one who stands on it."""
    plan=[(-1.6,.2),(-1.2,.34),(-.2,.41),(.8,.36),(1.35,.2),(1.65,.03)]
    rang=lambda k,w,e=0.: [(u,s*k*b,w+e*max(0.,u-.6)**2) for s,row in ((-1,plan),(1,plan[::-1])) for u,b in row]
    q.corps([rang(.8,-.05,.1),rang(1.,.05,.1),rang(.96,.11,.1)],teinte)
    q.nappe([[(u,k,.118) for u in (-1.05,.55)] for k in (-.25,.25)],'Toile citron' if teinte!='Toile citron' else 'Toile marine')
    if enfant:
        quidam(q,-.1,0,.34,0.,True,1.3,bain=large.choice(maillots))
    f,peau=quidam(q,-.35 if enfant else .05,0,.12,.06,bain=large.choice(maillots),bras=False)
    f.tube((.03,.05*pagaie,1.02),(.24,.36*pagaie,-.06),.012,'Empire',n=4)
    f.tube((.21,.32*pagaie,.06),(.27,.4*pagaie,-.17),.03,'Safety yellow',.055,4)
    for s,w in ((-1,.98),(1,.6)):
        f.tube((0,s*.12,.79),(.03+(.98-w)*.24,pagaie*(.05+(.98-w)*.35),w),.03,peau,.024,4)


def mouette(q,u,v,w,turn=0.,k=1.):
    """A gull that rests, head at +u."""
    f=Bord(q,u,v,w,turn,k)
    f.fuseau([(-.34,0,.14,.015,.02),(-.2,0,.15,.06,.05),(0,0,.16,.1,.09),(.14,0,.2,.07,.075),(.2,0,.27,.045,.05)],'Blanc marine',6)
    f.fuseau([(.15,0,.3,.05,.05),(.23,0,.31,.05,.05),(.28,0,.3,.02,.02)],'Blanc marine',5)
    f.tube((.27,0,.3),(.36,0,.285),.018,'Safety yellow',.006,4)
    for s in (-1,1):
        f.face([(.1,s*.09,.22),(-.1,s*.12,.2),(-.42,s*.03,.16),(-.12,s*.05,.255)][::s],'Aile grise')
        f.tube((.0,s*.04,0),(.0,s*.04,.1),.012,'Safety yellow',n=3)


def transat(q,u,v,w,turn,m):
    """A sun bed, head at +u."""
    f=Bord(q,u,v,w,turn)
    f.block(-.28,0,.27,1.34,.62,.07,'Blanc marine')
    f.block(-.28,0,.335,1.3,.56,.06,m)
    f.nappe([[(.39,k,.36),(.98,k,.68)] for k in (-.28,.28)],m)
    f.nappe([[(.41,k,.27),(1.01,k,.6)] for k in (-.31,.31)][::-1],'Blanc marine')
    for a in (-.8,.3):
        f.block(a,0,.12,.07,.6,.24,'Blanc marine')


def chaise(q,u,v,w,turn,m='Blue chair'):
    """The blue chair of the Promenade, facing +u."""
    f=Bord(q,u,v,w,turn)
    f.block(0,0,.45,.44,.46,.04,m)
    f.add([(-.2,-.22,.62),(-.2,.22,.62),(-.29,.22,.94),(-.29,-.22,.94)],[(0,1,2,3)],m)
    for s in (-1,1):
        f.tube((.2,s*.2,0),(.17,s*.2,.44),.022,m,n=3)
        f.tube((-.24,s*.2,0),(-.18,s*.2,.44),.022,m,n=3)
        f.tube((-.18,s*.2,.44),(-.29,s*.2,.94),.022,m,n=3)


def table_mise(q,u,v,w,nappe_='Blanc marine',feu=True):
    q.droit([(u,v,w+z,r,r) for z,r in ((.0,.2),(.05,.06))],'Empire',6)
    q.vertical(u,v,w+.05,w+.5,.045,'Empire',n=4)
    q.droit([(u,v,w+z,r,r) for z,r in ((.47,.47),(.73,.44),(.755,.43))],nappe_,9)
    if feu:
        q.droit([(u+.05,v,w+z,r,r) for z,r in ((.76,.075),(.86,.1),(.97,.06))],'Lantern',6)
    for a in (.7,2.9,4.6):
        q.vertical(u+.27*cos(a),v+.27*sin(a),w+.755,w+.9,.03,'Bleu clair' if a<1 else 'Blanc marine',n=5)


lauriers=Batch([foliage('Laurier '+h,h) for h in ('3b6637','568547','7fa458')]+[surface('Laurier fleuri '+h,h) for h in ('e4647f','f4aab8','f8efe2')])
def pot(q,u,v,w,h=1.,fleur=3):
    """An oleander in a terracotta pot. Its leaves move with those of the palms."""
    q.droit([(u,v,w+z*h,r*h,r*h) for z,r in ((0,.24),(.42,.34),(.5,.38),(.52,.3))],'Terre cuite',8)
    q.droit([(u,v,w+z*h,r*h,r*h) for z,r in ((.5,.1),(.8,.42),(1.35,.46),(1.62,.16))],'Laurier',7)
    for i in range(96):
        t=(i+.5)/96
        a,e=2.39996*i,1.5*t-.42
        c,s=cos(e),sin(e)
        r=h*large.uniform(.9,1.12)
        bout=lambda f: xyz(*q.where(u+.8*r*f*c*cos(a),v+.8*r*f*c*sin(a),w+h*1.08+.86*r*f*s))
        lauriers.leaf(bout(.52),bout(1.),.031*h,a+axis+pi/2,(0,1,1,2)[i%4],.01)
        if i%7==3:
            for j in range(3):
                p=bout(.98+.05*j)
                lauriers.leaf(p-up*.03,p+up*.05,.034*h,a+j*1.1,fleur if j else 4,0.)


def borne(q,u,v,w,h=.75):
    """A low light on the deck. Its glass glows, it needs no lamp."""
    q.vertical(u,v,w,w+h,.07,'Blanc marine',n=6)
    q.vertical(u,v,w+h,w+h+.16,.075,'Lantern',n=6)
    q.vertical(u,v,w+h+.16,w+h+.21,.11,'Blanc marine',n=6)


def voguer(name,x,d,turn,corps,k=None,heel=0.,pitch=0.,z=0.):
    b=city_parts()
    corps(Bord(b,x,d,z,turn,k or metre(d),heel,pitch))
    return b.draw(name,0,0,0)


# The pier. Its axes run along the beach (u), towards the shingle (v) and up,
# in metres from the corner that stands out in the water.
corner=site(55.8,-49.9)[:2]
sol=1.7
sur=lambda b: Bord(b,*corner,0.,axis,.4)
bois=('Planches','Planches claires','Planches','Planches grises','Planches claires')
for i in range(3):
    b=city_parts()
    q=sur(b)
    q.block(13.+26.*i,11.,1.48,25.98,21.9,.22,'Pilotis mouillés')
    for j in range(52):
        u=26.*i+.02+.5*j
        coupe=(8.4,13.2,10.8)[j%3]+large.uniform(-.6,.6)
        for k,(v0,v1) in enumerate(((-.16,coupe-.02),(coupe+.02,22.1))):
            q.face([(u,v0,sol),(u+.455,v0,sol),(u+.455,v1,sol),(u,v1,sol)],bois[(j*j+j//3+2*k)%5])
        q.face([(u,-.16,sol-.09),(u+.455,-.16,sol-.09),(u+.455,-.16,sol),(u,-.16,sol)],bois[(j*j+j//3)%5])
    b.draw('Ponton • planches',0,0,0)
b=city_parts()
q=sur(b)
q.block(13.,57.1,1.48,5.7,69.9,.22,'Pilotis mouillés')
for j in range(140):
    v=22.16+.5*j
    q.face([(9.95,v,sol+.004),(16.05,v,sol+.004),(16.05,v+.455,sol+.004),(9.95,v+.455,sol+.004)],bois[(j*j+j//4)%5])
q.block(16.05,57.1,1.42,.16,70.,.4,'Pilotis')
for j in range(10):
    for u in (10.3,15.8):
        q.vertical(u,26.+7.*j,.4,1.4,.17,'Pilotis',n=6)
        q.vertical(u,26.+7.*j,-1.2,.4,.175,'Pilotis mouillés',n=6)
b.draw('Ponton • passerelle',0,0,0)

b=city_parts()
q=sur(b)
for i in range(6):
    q.block(6.5+13.*i,.02,1.37,12.98,.2,.46,'Pilotis')
for i in range(19):
    u,haut=.5+4.2*i,i%2==0
    v,h=(-.38,2.75) if haut else (.55,1.4)
    q.vertical(u,v,.42,h,.2,'Pilotis',n=7)
    q.vertical(u,v,-1.2,.42,.206,'Pilotis mouillés',n=7)
    if haut:
        q.vertical(u,v,h,h+.12,.23,'Blanc marine',n=7)
        q.vertical(u,v,h-.5,h-.36,.212,'Bleu pointu',n=7)
    q.vertical(u,4.7,-1.2,1.4,.19,'Pilotis mouillés',n=6)
    if i<18 and i%2:
        for a,c in ((.12,1.3),(1.3,.12)):
            q.tube((u,.55,a),(u+4.2,.55,c),.07,'Pilotis',n=4)
# Ropes on white posts round the sides that are not for mooring.
def garde(path,pas,basse=True):
    for a,c in zip(path,path[1:]):
        a,c=Vector(a),Vector(c)
        n=max(1,round((c-a).length/pas))
        pts=[a.lerp(c,i/n) for i in range(n+1)]
        for p in pts[:-1] if c!=Vector(path[-1]) else pts:
            q.vertical(p[0],p[1],p[2],p[2]+1.08,.06,'Blanc marine',n=4)
        for p,r in zip(pts,pts[1:]):
            for h in (1.02,.55)[:1+basse]:
                q.fil([p+up*h,p.lerp(r,.5)+up*(h-.12),r+up*h],.024,'Cordage',3)
garde([(.15,3.,sol),(.15,21.9,sol),(9.9,21.9,sol)],3.2)
garde([(16.1,21.9,sol),(74.,21.9,sol)],3.6)
b.draw('Ponton • pilotis',0,0,0)
b=city_parts()
q=sur(b)
garde([(10.,22.5,sol),(10.,92.,sol)],3.5,False)
garde([(16.,22.5,sol),(16.,92.,sol)],3.5)
for j in range(9):
    borne(q,10.35 if j%2 else 15.65,24.2+7.*j,sol)
b.draw('Ponton • garde-corps',0,0,0)

# Bathing ladder, life ring, flag pole, and bulbs from post to post along the edge.
b=city_parts()
q=sur(b)
for v in (2.35,2.95):
    q.fil([(v,.75,sol),(v,.65,sol+.95),(v,-.05,sol+1.05),(v,-.5,sol+.7),(v,-.5,-.7)],.042,'Inox',5)
for i in range(5):
    q.tube((2.35,-.5,1.5-.34*i),(2.95,-.5,1.5-.34*i),.034,'Inox',n=4)
q.vertical(.75,1.3,sol,sol+7.6,.075,'Blanc marine',.045,n=6)
q.droit([(.75,1.3,sol+7.6+z,r,r) for z,r in ((0,.08),(.09,.13),(.18,.03))],'Leaf gold',6)
q.block(4.75,.5,sol+.7,.12,.1,1.4,'Blanc marine')
q.block(4.75,.44,sol+1.05,.9,.05,.95,'Bleu pointu')
bouee_ronde(q,4.75,.38,sol+1.05)
mats=[.5+8.4*i for i in range(9)]
for u in mats:
    q.vertical(u,-.38,2.87,4.9,.05,'Blanc marine',n=5)
for u,U in zip(mats,mats[1:]):
    guirlande(q,(u,-.38,4.86),(U,-.38,4.86),.62,13,.12)
b.draw('Ponton • bord',0,0,0)

# Sun beds in pairs under their parasols.
def solarium(us,rangs,toiles,seed):
    r=Random(seed)
    b=city_parts()
    q=sur(b)
    for i,u in enumerate(us):
        for j,v in enumerate(rangs):
            a=pi/2+r.uniform(-.05,.05)
            for s in (-1,1):
                transat(q,u+.62*s,v,sol,a,toiles[(i+j)%2][0])
            ombrelle(q,u+.02,v+1.15,sol,1.62,2.35+r.uniform(-.06,.06),toiles[(i+j)%2])
            for s in (-1,1):
                if r.random()<.42:
                    bronzeur(q,u+.62*s,v+.05,sol+.4,a,dos=r.random()<.3)
            if r.random()<.5:
                q.block(u,v-.9,sol+.2,.34,.34,.4,'Espar')
                q.vertical(u,v-.9,sol+.4,sol+.58,.045,'Rouge pointu',n=5)
    b.draw('Ponton • transats',0,0,0)
jaune,bleu=('Toile citron','Blanc marine'),('Toile marine','Blanc marine')
solarium([8.6,13.2,17.8,22.4],(5.6,),(jaune,bleu),11)
solarium([3.6,8.2,17.9,22.5],(11.4,),(bleu,jaune),12)
solarium([3.6,20.4],(17.3,),(jaune,bleu),13)
solarium([53.4,58.2,63.,67.8],(5.4,11.4,17.2),(jaune,bleu),14)

# The restaurant with its bar, tables, blue chairs and lines of bulbs.
b=city_parts()
q=sur(b)
hôtes=[]
for i,(u,v) in enumerate([(28.4,3.6),(33.,3.2),(37.6,3.7),(42.2,3.3),(46.8,3.6),(30.6,8.1),(35.3,8.6),(40.,8.),(44.7,8.5),(49.,8.2)]):
    table_mise(q,u,v,sol)
    for j,a in enumerate((.2,.2+pi/2,.2+pi,.2+1.5*pi) if i%3 else (.5,.5+pi)):
        x,y=u+.92*cos(a),v+.92*sin(a)
        chaise(q,x,y,sol,a+pi)
        if (3*i+2*j)%5<3:
            hôtes.append((x,y,sol+.48,a+pi))
for i,(u,v) in enumerate([(33.,3.2),(42.2,3.3),(30.6,8.1),(40.,8.),(49.,8.2)]):
    ombrelle(q,u,v,sol,2.05,2.75,('Toile éclairée','Blanc marine'),8)
b.draw('Ponton • tables',0,0,0)
b=city_parts()
q=sur(b)
for x,y,h,a in hôtes:
    quidam(q,x,y,h,a+large.uniform(-.12,.12),True)
b.draw('Ponton • convives',0,0,0)
b=city_parts()
q=sur(b)
coins=[(26.,1.2),(38.2,1.),(51.4,1.2),(26.,11.6),(38.2,12.),(51.4,11.6)]
for u,v in coins:
    q.vertical(u,v,sol,sol+4.3,.06,'Blanc marine',n=5)
for i,j in ((0,4),(1,3),(1,5),(2,4),(0,3),(2,5)):
    guirlande(q,(*coins[i],sol+4.26),(*coins[j],sol+4.26),.55,13,.12)
b.draw('Ponton • guirlandes',0,0,0)
b=city_parts()
q=sur(b)
u0,v0=41.,18.4
q.block(u0,v0+1.62,sol+1.45,7.,.14,2.9,'Blanc marine')
q.face([(u0-3.36,v0+1.53,sol+.1),(u0+3.36,v0+1.53,sol+.1),(u0+3.36,v0+1.53,sol+2.6),(u0-3.36,v0+1.53,sol+2.6)],'Fond du bar')
for s in (-1,1):
    q.block(u0+3.45*s,v0,sol+1.42,.14,3.4,2.84,'Bleu clair')
q.block(u0,v0-1.55,sol+.55,6.7,.5,1.1,'Bleu clair')
q.block(u0,v0-1.62,sol+1.13,7.1,.78,.08,'Espar')
for h in (.95,1.6,2.15):
    q.block(u0,v0+1.4,sol+h,6.4,.26,.05,'Espar')
    for i in range(18):
        q.vertical(u0-3.05+.36*i,v0+1.38,sol+h+.03,sol+h+.33,.055,('Vert pointu','Lacquer','Toile citron','Rouge pointu','Blanc marine')[(3*i+round(9*h))%5],.03,n=5)
q.corps([[(u0-a,v0-1.95-e,sol+h),(u0+a,v0-1.95-e,sol+h),(u0+a,v0+1.95,sol+h+.25),(u0-a,v0+1.95,sol+h+.25)] for h,a,e in ((2.88,3.75,0),(3.05,3.75,0))],'Canisse')
for i in range(14):                                               # scalloped awning over the counter
    a,c=u0-3.7+7.4*i/14,u0-3.7+7.4*(i+1)/14
    m=('Bleu pointu','Blanc marine')[i%2]
    q.face([(a,v0-3.2,sol+2.42),(c,v0-3.2,sol+2.42),(c,v0-1.97,sol+2.92),(a,v0-1.97,sol+2.92)],m)
    q.face([(a,v0-3.2,sol+2.42),(a/2+c/2,v0-3.2,sol+2.12),(c,v0-3.2,sol+2.42)],m)
for i in range(6):
    u=u0-2.6+1.04*i
    q.vertical(u,v0-2.4,sol,sol+.72,.05,'Inox',n=5)
    q.vertical(u,v0-2.4,sol+.72,sol+.8,.21,'Rouge pointu',n=8)
for u in (u0-2.6,u0+.52,u0+1.56):
    quidam(q,u,v0-2.4,sol+.82,pi/2+large.uniform(-.3,.3),True)
quidam(q,u0-.6,v0-.55,sol,-pi/2,haut='fbf8f0',jambes='2c3a4d')
quidam(q,u0+1.7,v0-.55,sol,-pi/2-.4,haut='fbf8f0',jambes='2c3a4d')
for u in (u0-2.2,u0,u0+2.2):
    q.vertical(u,v0-1.6,sol+2.2,sol+2.88,.015,'Empire',n=3)
    q.droit([(u,v0-1.6,sol+z,r,r) for z,r in ((1.96,.14),(2.12,.18),(2.25,.05))],'Globe',7)
b.draw('Ponton • bar',0,0,0)

# Oleanders in pots, low lights, and the people who stroll, bathe and look at the bay.
b=city_parts()
q=sur(b)
for i,(u,v) in enumerate([(9.2,20.9),(17.1,20.9),(26.2,14.2),(26.2,20.9),(36.6,14.4),(45.6,14.6),(51.6,14.2),(51.4,20.8),(1.2,9.2)]):
    pot(q,u,v,sol,1.12+.1*(i%3),3 if i%3 else 5)
for u,v in ((1.,14.8),(1.1,6.2),(26.,6.4),(11.,8.6),(6.,14.4),(20.2,14.4),(15.6,8.4),(51.6,4.6),(60.8,14.4)):
    borne(q,u,v,sol)
b.draw('Ponton • pots',0,0,0)
lauriers.flush('Promenade leaves • lauriers')['breeze']=.3
b=city_parts()
q=sur(b)
for u,v,h,a,assis,bain in [(6.7,.2,sol,-pi/2+.1,True,'f2b83a'),(7.5,.2,sol,-pi/2-.2,True,'23599b'),(16.4,.2,sol,-pi/2+.3,True,'d95a80'),
                           (1.6,3.4,sol,-1.9,False,'d2402f'),(3.6,2.1,sol,2.7,False,'1f3247'),(2.65,-.68,.5,pi/2,False,'2f9488'),
                           (12.4,2.2,sol,.2,False,None),(13.3,2.4,sol,3.2,False,None),(20.6,1.9,sol,.1,False,None),(24.6,2.6,sol,-2.4,False,None),
                           (12.4,18.4,sol,1.4,False,None),(13.4,18.7,sol,1.6,False,None),(29.6,12.6,sol,.4,False,None),
                           (12.2,33.,sol,1.5,False,None),(13.5,41.,sol,-1.6,False,None),(14.3,41.4,sol,-1.5,False,None),(12.,52.,sol,1.6,False,'f08a3c'),
                           (13.,53.,sol,1.5,False,None),(14.2,63.,sol,-1.6,False,None),(13.2,64.,sol,-1.7,False,None),(12.4,74.,sol,1.5,False,None)]:
    quidam(q,u,v,h,a,assis,bain=bain,chapeau='Voile écrue' if not bain and large.random()<.3 else None)
quidam(q,31.8,11.4,sol,-1.2,haut='fbf8f0',jambes='2c3a4d')       # the waiter with his tray
q.vertical(32.08,11.05,sol+1.36,sol+1.39,.24,'Inox',n=9)
for u,v in ((32.,11.),(32.18,11.12)):
    q.vertical(u,v,sol+1.39,sol+1.6,.045,'Toile citron',n=5)
mouette(q,.5,-.38,2.87,2.2)
b.draw('Ponton • promeneurs',0,0,0)


# Boats made fast at the pier. Lines run to its posts.
flotte=dict(bleu=('Carène','Bleu pointu','Jaune pointu','Blanc marine'),jaune=('Vert pointu','Jaune pointu','Bleu pointu','Blanc marine'),
            rouge=('Bleu pointu','Rouge pointu','Blanc marine','Jaune pointu'),blanc=('Carène','Blanc marine','Rouge pointu','Bleu clair'),
            vert=('Carène','Vert pointu','Blanc marine','Jaune pointu'))
def amarre(u,v,a,teintes,bouts,taud=None,voile=None,garni=0):
    b=city_parts()
    q=sur(b)
    f=Bord(q,u,v,0,a)
    pointu(f,*flotte[teintes],taud)
    if voile:
        mat_latin(f,voile)
    if garni:
        filet(f,1.55,0,1.02,.75,.62,.42)
        f.block(-1.25,.42,.38,.5,.34,.3,'Espar')
        mouette(f,3.05,.05,1.02,2.6)
    for (e,s),p in bouts:
        a_,c=Vector(f.where(e,s,.95)),Vector(q.where(*p))
        b.tube(a_,a_.lerp(c,.5)-up*.09,.011,'Cordage',n=3)
        b.tube(a_.lerp(c,.5)-up*.09,c,.011,'Cordage',n=3)
    b.draw('Pointu au ponton',0,0,0)
amarre(9.6,-2.35,pi+.06,'jaune',[((2.7,-.3),(.5,-.38,2.3)),((-2.7,-.3),(17.3,-.38,2.3))],voile='Voile ocre',garni=1)
amarre(23.4,28.6,-.1,'bleu',[((2.7,-.3),(29.,21.9,2.4)),((-2.7,-.3),(17.8,21.9,2.4))],taud=('Toile marine','Blanc marine'))
amarre(33.6,28.9,pi-.06,'rouge',[((2.7,.3),(28.,21.9,2.4)),((-2.7,.3),(38.,21.9,2.4))],voile='Voile écrue')
amarre(43.4,28.4,.07,'blanc',[((2.7,-.3),(48.,21.9,2.4)),((-2.7,-.3),(39.,21.9,2.4))],taud=('Toile citron','Blanc marine'))
tricolore=lambda i,j: ('25468f','f4f2ec','cf2f35')[min(2,i//2)]
vent=.19
def hisser(name,q,u,v,w,l,h,teinte,n=6,pointe=0.):
    x,d,z=q.where(u,v,w)
    pavillon(name,x,d,z,l,h,vent,teinte,n,pointe)
hisser('Ponton • pavillon',sur(city_parts()),.75,1.3,sol+7.5,1.05,.68,lambda i,j: ('Toile citron','Blanc marine')[i%2])


# The schooner at anchor with her tender, head to wind.
def ancree(q):
    goelette(q)
    f=Bord(q,-2.2,4.1,0,pi+.12)
    coque(f,[(-1.9,.42),(-1.2,.68),(0,.78),(1.,.66),(1.6,.34),(1.95,.05)],
          [(.3,-.25,'Blanc marine'),(.9,.1,'Blanc marine'),(1.,lambda u:.52+.05*u*u,'Acajou'),(1.03,lambda u:.6+.05*u*u,'Acajou'),(.9,lambda u:.6+.05*u*u,'Pont latté'),(.86,.2,'')])
    f.nappe([[(u,k*v,.2) for u,v in ((-1.85,.42),(-1.2,.68),(0,.78),(1.,.66),(1.6,.34))] for k in (-.84,.84)],'Pont latté')
    for u in (-.95,.35):
        f.block(u,0,.45,.28,1.3,.06,'Acajou')
    quidam(f,-.95,.1,.48,2.9,True,haut='fbf8f0',jambes='2c3a4d')
    q.fil([(-4.1,4.,.62),(-4.9,3.2,1.2),(-5.4,2.4,1.8)],.025,'Cordage',3)
large=Random(907)
goel,mg=(-6.1,-45.8,radians(207)),.333
voguer('Goélette',*goel,ancree,mg)
hisser('Goélette • pavillon',Bord(city_parts(),*goel[:2],0,goel[2],mg),-12.25,0,3.3,.88,.57,tricolore)
hisser('Goélette • flamme',Bord(city_parts(),*goel[:2],0,goel[2],mg),-2.46,0,19.75,.95,.17,lambda i,j: 'Rouge pointu' if i<2 else 'Blanc marine',5,.75)


# Pointus on the bay: one hauls its net, one is under sail, one lies under its awning.
def pecheur(q):
    pointu(q,*flotte['bleu'])
    mat_latin(q,'Voile écrue')
    filet(q,1.5,-.1,1.,.8,.7,.46)
    quidam(q,-1.3,-.38,.14,-1.5,haut='f2b83a',jambes='2c3a4d',chapeau='Voile écrue')
    quidam(q,-1.95,.3,.56,.3,True,haut='f7f1e2',jambes='3d5d84',chapeau='Toile marine')
    q.fil([(-1.2,-.78,1.05),(-1.35,-1.3,.7),(-1.8,-2.1,.05)],.05,'Filet',4)
    q.tube((-3.55,0,1.25),(-3.6,0,2.35),.035,'Empire',n=4)
    q.tube((-3.6,0,2.35),(-4.05,0,2.3),.03,'Empire',n=4)
    q.droit([(-4.05,0,z,r,r) for z,r in ((1.94,.1),(2.08,.19),(2.22,.08))],'Guirlande',7)
    q.vertical(-4.05,0,2.22,2.3,.21,'Blanc marine',.07,n=7)
    mouette(q,3.1,0,1.1,2.7)
def bourlinguer(q):
    pointu(q,*flotte['blanc'])
    mat_latin(q,'Voile ocre',1.,True)
    quidam(q,-1.85,-.42,.62,.5,True,haut='2f6aa8',jambes='e9e0cc',chapeau='Voile écrue')
    quidam(q,.4,-.5,.62,1.2,True,haut='d2402f')
def paresse(q):
    pointu(q,*flotte['vert'],('Toile citron','Blanc marine'))
    quidam(q,.45,.25,.56,-2.4,True)
    quidam(q,-1.75,-.25,.56,.5,True)
    q.tube((2.1,.3,1.),(4.6,1.5,2.3),.018,'Empire',n=3)
    mouillage(q,3.4,.95)
peche=(-6.3,-71.2,radians(24))
voguer('Pointu du pêcheur',*peche,pecheur,.42,heel=.05)
latine=(-19.6,-47.2,radians(238))
voguer('Pointu à la voile',*latine,bourlinguer,.37,heel=-.1)
sillage('Sillage • voile latine',*latine,1.8,.72,34,.95,.8)
voguer('Pointu au taud',-13.2,-54.4,radians(158),paresse,.36)

# Corks of the net in a wide bow, with a flagged buoy at its end.
b=city_parts()
x0,d0=move(*peche,-.8,-.9)
arc=[]
for i in range(23):
    t=i/22
    arc.append((x0+4.*t+.18*sin(9*t),d0-2.9*sin(pi*t*.86)+.1*cos(11*t)))
for i,(x,d) in enumerate(arc):
    z=houle(x,d)
    r=.085 if i%4 else .125
    q=Bord(b,x,d,z,1.1*i)
    q.droit([(0,0,h*r,e*r,e*r) for h,e in ((-.9,.4),(-.2,1.),(.45,.85),(.95,.3))],'Safety yellow' if i%4==0 else 'Blanc marine' if i%2 else 'Orange coach',6)
b.vertical(*arc[-1],-.1,1.05,.022,'Blanc marine',n=5)
b.vertical(*arc[-1],-.12,.16,.17,'Orange coach',.1,n=8)
b.draw('Filet • lièges',0,0,0)
pavillon('Filet • fanion',*arc[-1],1.05,.36,.24,vent,lambda i,j: 'Orange coach',4)


# A runabout on its way from the pier to the schooner.
vedette=(5.2,-46.5,radians(152))
voguer('Canot en acajou',*vedette,canot,.36,pitch=.05)
sillage('Sillage • canot',*vedette,2.75,.9,74,1.2)


# The sailing class: eight dinghies on two tacks, and the coach.
for i,(x,d,a,t,s) in enumerate([(-26.6,-16.4,133,'Rouge pointu',None),(-23.3,-25.2,128,'Bleu pointu',None),(-20.3,-19.1,241,'Toile citron',None),
                                (-17.6,-26.6,236,'Rouge pointu',None),(-15.2,-34.2,131,'Vert pointu',None),(-23.4,-14.8,239,'Bleu pointu',None),
                                (-25.,-31.,136,'Toile citron',None),(-13.6,-21.4,138,'Bleu pointu','Bleu clair')]):
    v=1. if a>180 else -1.
    voguer('Dériveur-école',x,d,radians(a),lambda q: deriveur(q,t,v,s),1.12*metre(d),heel=-.13*v)
moniteur=(-14.8,-40.6,radians(70))
voguer('Zodiac du moniteur',*moniteur,zodiac,.33,pitch=.03)
sillage('Sillage • moniteur',*moniteur,1.6,.66,32,.85)


# Bathers: the raft, pedal boats, paddle boards, and swimmers inside the line of buoys.
def radeau(q):
    for u in (-2.6,2.6):
        q.tube((u,-2.35,.08),(u,2.35,.08),.36,'Bleu pointu',n=8)
    q.block(0,0,.52,6.6,5.,.12,'Pilotis')
    for i in range(12):
        u=-3.28+.55*i
        q.face([(u,-2.55,.62),(u+.5,-2.55,.62),(u+.5,2.55,.62),(u,2.55,.62)],bois[(i*i+i//2)%5])
    for v in (-.3,.3):
        q.fil([(3.,v-1.4,.62),(3.,v-1.4,1.5),(3.5,v-1.4,1.5),(3.5,v-1.4,-.5)],.05,'Inox',4)
    q.vertical(-2.9,2.2,.62,3.6,.05,'Blanc marine',n=5)
    ombrelle(q,-1.7,1.1,.62,1.5,2.2,('Toile citron','Blanc marine'))
    bronzeur(q,-1.4,-.6,.62,1.9)
    bronzeur(q,.3,.9,.62,1.5)
    for u,v,a,s in ((-.4,-2.35,-pi/2,True),(.5,-2.35,-pi/2+.3,True),(1.7,-1.2,-2.2,False),(2.2,1.2,.5,False),(1.2,.2,2.5,False)):
        quidam(q,u,v,.62,a,s,bain=large.choice(maillots))
large=Random(411)
voguer('Radeau des baigneurs',-8.7,-14.3,axis+.12,radeau,.25)
pavillon('Radeau • fanion',*Bord(city_parts(),-8.7,-14.3,0,axis+.12,.25).where(-2.9,2.2,3.55),.32,.2,vent,lambda i,j: 'Bleu clair',4)
voguer('Pédalo',-11.6,-24.6,radians(28),lambda q: pedalo(q,'Jaune pointu'),.3)
voguer('Pédalo',-13.1,-30.2,radians(205),lambda q: pedalo(q,'Rouge pointu'),.31)
for x,d,a,m,s,e in ((8.6,-42.2,196,'Rouge pointu',1,False),(17.,-53.6,161,'Orange coach',-1,True),(-2.6,-33.,12,'Toile citron',1,False),(14.6,-47.8,20,'Blanc marine',1,False)):
    voguer('Planche à pagaie',x,d,radians(a),lambda q: planche(q,m,s,e),1.08*metre(d))
b=city_parts()
for i,(u,v) in enumerate([(3.4,-17.6),(5.1,-20.7),(10.6,-17.1),(11.3,-19.4),(14.6,-18.3),(21.8,-17.5),(22.6,-20.6),(31.4,-18.6),(38.4,-17.8),(39.6,-19.9),(47.2,-18.8),(-3.6,-18.4),(-9.8,-19.2)]):
    nageur(b,*site(u,v)[:2],axis+(1.1,-2.,2.9,.2,-1.1)[i%5],('Safety yellow','Rouge pointu','Blanc marine','Orange coach','Toile citron')[i%5],.26)
nageur(b,*sur(b).where(.6,-3.4)[:2],1.1,'Safety yellow',.4)
nageur(b,*sur(b).where(-2.6,1.4)[:2],-.4,'Rouge pointu',.4)
b.draw('Baigneurs',0,0,0)


group('28  •  Les lumières de la baie')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)



for pt in lights:
    flood('Promenade • lampes',xyz(*pt),6.417,.349,'ffd084')
for u in (-13.017,-10.247,-6.884,-4.13):
    flood('Negresco • baies',xyz(*site(u,-1.614,.634)),3.747,.471,'ffb968')
for v in (2.416,5.571,9.714,12.171):
    flood('Negresco • baies',xyz(*site(1.694,v,.614)),3.214,.457,'ffae63')
for u in (-41.717,-36.373,-32.171,-27.314,-23.134,-19.647,19.411,24.317,
          27.417,31.671,36.716,39.716,44.313,49.677):
    flood('Promenade • boutiques',xyz(*site(u,-1.997,.617)),5.41,.581,'ffb36a')
for u,v in [(-11.31,-11.414),(-8.617,-11.453),(-3.77,-11.543),(-1.471,-11.537)]:
    flood('Plage • terrasse',xyz(*site(u,v,.381)),3.116,.396,'ffd98a')
for u,v,z,U,V,Z,w,col in [
        (-13.872,-4.873,2.447,-13.314,-1.417,3.744,31,'ffe5ad'),
        (-9.314,-4.177,2.717,-8.534,-1.747,4.331,26,'ffcf85'),
        (-5.446,-4.181,1.927,-4.971,-1.167,3.437,24,'ffdd98'),
        (4.137,3.147,2.411,1.367,3.334,3.117,23,'ffcf89'),
        (4.717,8.749,2.647,1.547,8.183,3.431,31,'ffdf9c'),
        (4.171,12.147,2.416,1.231,12.441,3.716,24,'ffdd9d'),
        (2.73,-3.616,1.841,1.457,-1.377,3.441,21,'ffd391'),
        (-1.271,-4.714,3.419,.416,-1.833,4.376,17,'ffc972'),
        (3.674,-.171,3.131,1.817,-.147,4.137,13,'ffbd6e'),
        (-3.691,-2.881,7.314,-.931,-1.916,7.447,22,'fff1d9'),
        (2.917,-3.491,6.176,1.127,-1.311,7.724,24,'ffdcad'),
        (4.071,.681,6.617,1.714,.431,7.143,16,'ffe4b3'),
        (.741,-2.676,9.816,.087,0,9.213,16,'faf7f1'),
        (-8.341,-3.311,5.713,-8.613,-1.143,6.416,14,'ffcf98'),
        (4.316,7.619,5.516,1.337,7.996,6.343,18,'ffc080'),
        (11.716,1.533,2.171,11.731,5.337,2.737,26,'ffcf80'),
        (15.717,2.041,1.623,14.731,5.616,3.017,22,'ffeeac'),
        (-21.73,-4.416,2.117,-22.316,-1.137,3.441,13,'ffe0ac'),
        (22.41,-4.337,2.416,22.121,-.947,3.661,19,'ffce98')]:
    flood('Promenade • façade',xyz(*site(u,v,z)),w,.943,col,xyz(*site(U,V,Z)))
for a in (-.227,.237):
    t=pi*.25+a
    flood('Negresco • marquise',xyz(*site(2.881*sin(t),-2.881*cos(t),.857)),
          3.174,.346,'ffc263')
for x,d,z,w in [(9.79,24.153,5.147,17),(13.738,22.673,6.414,26)]:
    flood('Saint-Nicolas • coupoles',xyz(x,d,z),w,.963,'f0dca9',xyz(*church,7.4))

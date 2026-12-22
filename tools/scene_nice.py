"""Nice • a slice of the Promenade des Anglais from the Baie des Anges.

The two wings of the palace are laid out from its southeast rotunda.
Local u runs east along the sea, v is inland along the rue de Rivoli.
"""
from math import hypot, radians
from mathutils.noise import noise
from random import Random
from city_districts import District, ridge
from city_plots import fit_plot
from civic import arch, archivolt, frieze, lathe, palm_stem, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments

incline=11.931
distance=232.217
eye=xyz(0,-distance*cos(radians(incline)),4.321+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=337)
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
    back=53.124+13.764*ease((-u-31)/24)
    end=(back-site(u,0)[1])/cos(axis)
    x,d,z=site(u,seawall+(end-seawall)*j/81)
    return xyz(x,d,z-.132*max(0,d-back+10)**1.691)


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



group('14  •  Arrière-pays niçois')
def haze(tone,opacity):
    m=surface('Riviera light '+tone,tone,.86)
    nt=m.node_tree
    shader=nt.nodes['Principled BSDF']
    shader.inputs['Specular IOR Level'].default_value=.124
    tint=nt.nodes.new('ShaderNodeEmission')
    tones=dict(dawn='dbb2c8',day='99b9df',evening='9a93a4',dusk='925f78',night='25355a')
    for frame,phase in moments:
        key(tint.inputs[0],'default_value',color(tones[phase]),frame)
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=opacity
    nt.links.new(shader.outputs[0],mix.inputs[1])
    nt.links.new(tint.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return m


hills=Random(8629)
for j,(d0,z0,m) in enumerate([(68.371,-3.076,haze('827798',.727)),(56.436,-1.571,haze('58627e',.581))]):
    jitter=[hills.uniform(-.051,.057) for i in range(961)]

    def horizon(i,k):
        x=(i-480)*.169
        d=d0+(k-11)*.483
        a=x+.174*(k-11)*cos(.367*x+.115*k)
        h=z0+.851*cos(.317*a+1.67*j)+.463*sin(.251*a+.137*j)
        h+=.273*sin(.727*a+j)+.143*cos(1.473*a+3.141*j)+jitter[i]*exp(-.261*(k-11)**2)
        h+=2.419*exp(-((x+24.731)/13.31)**2)+2.724*exp(-((x-17.941)/11.75)**2)
        h-=1.479*exp(-((x-2.147)/8.419)**2)
        h+=.726*noise(Vector((.392*a,.477*d,.862)))+.294*noise(Vector((.996*a,.598*d,6.748)))
        return xyz(x,d,h-.053*(k-11)**2-3.371*ease((-x-33)/10))

    grid_mesh('Wooded ridge • Préalpes',960,15,horizon,m)

woods=['314a38','526b42','285447','526843','688743','305446','42633f']
# The promenade recedes to the left. Leave the full road corridor
# clear before the first wooded slope, even at the outer orbit angle.
hill=ridge('Fabron',6157,58.441,-.458,2.074,.411,woods,trees=1480)
belt=District('Far mansards • Fabron',3813,.387)
terracotta=['Ivory','Moulding','Ochre','Lemon','Salmon','Limestone','Biscuit','Rose']
terrace_rng=Random(5129)
for i in range(128):
    row,col=divmod(i,32)
    x=-27.571+col*2.412+row*.337+terrace_rng.uniform(-.214,.214)
    d=53.016+row*1.723+terrace_rng.uniform(-.157,.157)
    z=hill(x,d)
    w=terrace_rng.uniform(.81,1.962)
    h=terrace_rng.uniform(.467,1.073)
    paint=terrace_rng.choice(terracotta)
    turn=terrace_rng.uniform(-.191,.191)
    width,depth=fit_plot(w+.089,1.344,turn)
    belt.house(x,d,z-.723,width,depth,h+.723,3,paint,'Roman tile',
               turn,style='hip',rise=.184,bays=3,chimneys=0)


def avenues(x0,x1,d,s,band):
    x=max(x0,hotel[0]+(6.327-(d-hotel[1])*cos(axis))/(-sin(axis)))
    while x<x1:
        w=terrace_rng.uniform(.744,1.263)*s
        L=s*.986
        if abs(x)<9:
            h=terrace_rng.uniform(2.387,3.226)
        else:
            h=terrace_rng.uniform(2.67,4.117)
        roof=terrace_rng.choice(['flat','hip','hip','hip'])
        paint=terrace_rng.choice(terracotta)
        turn=terrace_rng.uniform(-.058,.073)
        width,depth=fit_plot(w,L,turn)
        band.house(x+w*.5,d,-.147,width,depth,h,4,paint,
                   'Paving' if roof=='flat' else 'Roman tile',turn,
                   style=roof,bays=4,chimneys=0,rise=.341)
        x+=w+terrace_rng.uniform(.091,.747)


mist=District('Far mansards • Baumettes',5821,.294)
for j in range(3):
    avenues(-51,51,35.727+j*3.047,2.646,mist)


group('15  •  La Buffa')
distant=District('Rues de France • toitures',7123,.182)
near=District('Rues de France • façades',7145,.083,spaced_dormers=True)
city=Random(3682)
church=(21.173,25.461)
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
        # Leave the cypress ring around Saint-Nicolas clear of the eaves.
        a,b=street(x,d)
        if hypot(max(0,abs(a-church_u)-w/2),max(0,abs(b-church_v)-L/2))<3.61:
            continue
        zone.house(x,d,level-.263,w,L-.154,h+.263,floors,city.choice(ochres),
                   'Paving' if roof=='flat' else 'Roman tile',axis,
                   style=roof,rise=.11*w,bays=round(w/.693),chimneys=2 if roof=='hip' else 0,
                   dormers=d<16 and city.random()<.511,trim='Ivory',roof_detail=d<18)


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
distant.finish(p,*church,level,-.214)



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
        if j%4==0:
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
    if parks.random()<.49:
        cypress(x,d,z,h)
    else:
        tree(x,d,z,h,.679,parks.random()<.51)
for i in range(10):
    a=i*.614
    cypress(church[0]+2.814*cos(a),church[1]+3.261*sin(a),level,
            parks.uniform(3.727,4.589),1.234)
flush()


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
for i in range(15):
    u=-36.431+i*7.993
    v=-22.791+1.073*cos(.11*u)
    r=.111+.018*cos(4.216*i)
    oval(p,u,v,.021,r,r,r,'Safety yellow',8)
    p.vertical(u,v,r*.71,r*1.171,r*.377,'Ivory',n=6)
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
for x,d,z,w in [(18.614,22.414,5.147,17),(22.561,20.934,6.414,26)]:
    flood('Saint-Nicolas • coupoles',xyz(x,d,z),w,.963,'f0dca9',xyz(*church,6.437))

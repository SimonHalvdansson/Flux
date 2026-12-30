"""Boccadasse • from the Ligurian Sea, looking up to the fishermen's church.

The cove is laid out around Piazza Nettuno. The left flank slopes down
from the belvedere, the opposite flank climbs to Capo Santa Chiara.
Shingle, foam and the little wooden boats share a shoreline profile.

In front of the cove the gozzi swing at their buoys around a boat rigged for
the night catch. Rocks with bathers close the picture in both lower corners.
"""
from math import atan2, hypot, radians
from random import Random
from city_districts import District
from city_plots import fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, strollers
from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments
from mathutils.bvhtree import BVHTree

incline=10.25
distance=249.
eye=xyz(0,-distance*cos(radians(incline)),4.761+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=365)
firpo=(-8.26,4.617)
church_axis=radians(25.681)
terrace=3.433
piazza=.731


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def church(x,y,z):
    return *move(*firpo,church_axis,x,y),terrace+z


def church_part(p,label,x=0,y=0,z=0,a=0):
    return p.draw(label,*church(x,y,z),church_axis+a)


def ease(t):
    q=min(1,max(0,t))
    return q*q*(3-2*q)


def line(path,x):
    a,u=path[0]
    if x<=a: return u
    for b,v in path[1:]:
        if x<=b: return u+(v-u)*(x-a)/(b-a)
        a,u=b,v
    return u


def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def bond(name,light,dark,w,h,stone=False):
    m=city_bond(surface(name,light,.742,texture=(dark,(2.212,2.023,2.416),.021)),stone)
    tex=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    tex.inputs['Brick Width'].default_value=w
    tex.inputs['Row Height'].default_value=h
    return m


def panel(p,x,y,z,w,L,h,m):
    p.block(x,y,z+h*.5,w,L,h,m)


def oval(p,x,y,z,w,d,h,m,n=10):
    lathe(p,x,y,[(z+h*t,r*w) for t,r in [(-1,.133),(-.723,.671),
          (-.236,.965),(.329,.938),(.786,.634),(.98,.139)]],m,n,stretch=d/w)


surface('Carrara','fff2d9',.746,texture=('d3c6a9',(2.162,1.483,.967),.013))
surface('White lime','fff5cd',.746,texture=('c3b397',(3.648,1.632,2.162),.019))
surface('Warm lintel','eac797',.736,texture=('bfa47d',(1.417,2.146,1.822),.019))
surface('Sunlit gesso','fff5df',.766,texture=('eaddc9',(3.464,2.141,1.332),.018))
surface('Slate plinth','6c6770',.78,texture=('393c44',(2.632,1.293,2.116),.038))
surface('Slate ridge','858082',.637,.162,('484951',(.418,1.964,.676),.011))
surface('Patinated copper','7e9187',.451,.497,('364f57',(.611,1.312,.874),.016))
surface('Lead apron','9299ad',.419,.443,('516075',(.528,.461,.813),.014))
surface('Antique gold','ffd06b',.361,.67,('bd7728',(.621,1.576,.464),.006),glow=.171)
surface('Bell bronze','bf8b4f',.433,.629,('533920',(.407,1.147,.299),.01))
surface('Cane','d89755',.669,texture=('8e4d2b',(4.123,1.713,.314),.012))
surface('Gate','78432b',.768,texture=('3f251e',(4.761,1.611,.312),.02))
surface('Cast iron','364441',.451,.534,('112327',(.381,.618,.42),.009))
surface('Ex voto','273245',.282,.182,('112235',(1.702,2.842,.411),.011))
surface('Sunset glass','ffc764',.337,.271,('653522',(2.148,2.882,.728),.009),glow=.816)
surface('Cafe amber','ffbe56',.327,.186,('a44c1e',(3.637,1.272,.411),.013),glow=1.249)
surface('Window','5a625d',.337,.361,('162233',(4.541,1.737,.879),.016))
surface('Lamplight','ffdf88',.317,glow=4.17)
bond('Bardiglio','bab3af','736d68',.372,.237,True)
bond('Ligurian slate','888284','4b4e57',.38,.269)
bond('Mineral grey','a7a0a1','5c6371',.391,.263)
bond('Painted tiles','dc7043','984027',.381,.254)
bond('Terracotta','c7552e','8e321d',.364,.272)
bond('Dusk tiles','8e5940','644034',.327,.274)
bond('Sea wall','958575','554b48',.761,.277,True)
bond('Tuff','bfa587','79685a',.846,.372,True)
bond('Fortification','c79165','8d593f',.916,.465,True)
bond('Quay flags','bfad96','928071',1.782,1.041,True)

group('09  •  Mar Ligure')
tideline=[(-69,-21.417),(-51,-14.249),(-41,-10.047),(-38,-13.782),
          (-32,-11.533),(-27,-16.654),(-21,-12.216),(-17,-8.713),
          (-13,-8.312),(-10,-6.719),(-7,-5.192),(-5,-3.829),
          (-3,-2.718),(0,-2.229),(1.6,-1.982),(4,-2.641),
          (6,-4.212),(8,-5.813),(10,-8.493),(11.7,-13.746),
          (13.8,-17.818),(16.4,-22.177),(19,-21.816),
          (21,-24.617),(24,-22.413),(27,-17.241),(29,-11.743),
          (32,-7.747),(37,-5.861),(41,-8.611),(48,-13.333),(68,-18.219)]


def shore(x):
    drift=.151*sin(2.433*x+.41)+.117*cos(3.712*x-.617)+.088*sin(1.317*x)
    return line(tideline,x)+drift*(.347+.953*ease((abs(x)-4)/3))


def sea(x,d):
    swell=sin(.273*x+1.347*d+.51*cos(x*.631+.449*d))
    sway=sin(.499*x-1.517*d+.42*sin(x*.117+.721*d))
    t=.684*sin(.621*x+.427*d)+.527*cos(.364*x-1.041*d)
    z=.022*swell+.011*sway+.008*sin(1.216*x-2.473*d+t)
    z+=.006*cos(5.611*d+.627*x+t)+.003*sin(9.86*d-.783*x+sway)
    return z*(.632+.368*ease(-d*.036))


# Pale shallows and the ragged, short crests in the cove are attributes
# on the same water grid as the hulls' reflections.
def water_shader():
    nt=material('Fjord').node_tree
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.131
    bs.inputs['Metallic'].default_value=.298
    bs.inputs['Specular IOR Level'].default_value=.381
    nt.nodes['Bump'].inputs['Distance'].default_value=.047
    base=bs.inputs['Base Color']
    ramp=base.links[0].from_node.color_ramp
    ramp.elements[0].color=color('124965')
    ramp.elements[1].color=color('3a808f')
    foam=nt.nodes.new('ShaderNodeAttribute')
    foam.attribute_name='Foam'
    sand=nt.nodes.new('ShaderNodeAttribute')
    sand.attribute_name='Shallows'
    hue=nt.nodes.new('ShaderNodeMixRGB')
    hue.inputs[2].default_value=color('349f9e')
    nt.links.new(sand.outputs['Fac'],hue.inputs[0])
    nt.links.new(base.links[0].from_socket,hue.inputs[1])
    nt.links.new(hue.outputs[0],base)
    grain=nt.nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value=6.12
    grain.inputs['Detail'].default_value=3.317
    grain.inputs['Roughness'].default_value=.692
    nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Object'],grain.inputs[0])
    mask=nt.nodes.new('ShaderNodeMapRange')
    mask.interpolation_type='SMOOTHSTEP'
    mask.inputs['From Min'].default_value=.356
    mask.inputs['From Max'].default_value=.59
    nt.links.new(grain.outputs['Fac'],mask.inputs[0])
    blend=nt.nodes.new('ShaderNodeMath')
    blend.operation='MULTIPLY'
    nt.links.new(foam.outputs['Fac'],blend.inputs[0])
    nt.links.new(mask.outputs[0],blend.inputs[1])
    white=nt.nodes.new('ShaderNodeBsdfDiffuse')
    white.inputs['Color'].default_value=color('e3fffc')
    mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(blend.outputs[0],mix.inputs[0])
    nt.links.new(bs.outputs[0],mix.inputs[1])
    nt.links.new(white.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])


def tide():
    bubbles=[]
    shallows=[]
    def wave(i,j):
        # Finer sample spacing on the narrow strip of sand.
        t=j/866
        d=19.-154*(1-t)*(.467+.533*(1-t))
        u=i/241-1
        x=u*(1+d/distance)*(36.5+11.8*u*u)
        coast=shore(x)
        A=coast-d
        swell=.73+.328*cos(1.121*x+.719*d)
        q=A+.226*sin(1.427*x)+.111*cos(.923*x+2.141*d)
        wash=ease(1.722-4.181*abs(q-.229))
        wash+=.488*ease(1.931-4.538*abs(q-1.973))*swell
        if abs(x)>.97:
            wash+=.207*ease(2.587-abs(q-1.1))*ease((abs(x)-4.617)*.226)
        if -34.3<d< -7.131 and abs(x)>6:
            for ax,ad,w,L in [(-12.71,-17.21,4.53,7.34),(-17.12,-17.113,2.77,7.26),
                              (13.03,-20.61,2.79,5.98),(15.31,-25.517,4.21,3.67),
                              (19.61,-26.241,2.19,5.37)]:
                u=(x-ax+.314*sin(2.31*d+.41*x))/w
                v=(d-ad+.517*sin(.61*d+.941*x))/L
                r=u*u+v*v+.138*sin(1.873*x+1.317*d)+.084*cos(2.871*x-1.881*d)
                wash+=.57*ease(1.273-1.817*abs(1.-r))*swell
        bubbles.append(min(1.,wash*swell))
        shallows.append((.384+.516*swell)*ease(1-A*.073))
        return xyz(x,d,sea(x,d)+.023*wash)
    ob=grid_mesh('Boccadasse • inlet',482,866,wave,'Fjord')
    for attr,values in [('Foam',bubbles),('Shallows',shallows)]:
        items=ob.data.attributes.new(name=attr,type='FLOAT',domain='POINT')
        items.data.foreach_set('value',values)


water_shader()
tide()

group('10  •  Pebble beach')
surface('Fine shingle','caac8e',.78,texture=('8f7d6a',(6.181,6.312,2.547),.041))
surface('Damp shingle','806858',.613,texture=('544340',(5.391,4.261,3.213),.034))
surface('Cliff','958478',.78,texture=('625755',(3.674,2.347,1.463),.046))


def beach(x,d):
    t=d-shore(x)
    z=.1134*t
    if t<0: return max(-.492,z)
    z+=.031*sin(3.327*x+.871*d)+.027*cos(2.754*d-.42*x)
    return min(piazza-.008,z)


def shingle(i,j):
    x=(i-84)*.133
    d=shore(x)+(j-23)*.141
    return xyz(x,d,beach(x,d)-.831*ease((abs(x)-7.497)*.358))


pebbles=grid_mesh('Fine shingle',168,128,shingle,'Fine shingle')
pebbles.data.materials.append(material('Damp shingle'))
for f in pebbles.data.polygons:
    if f.center.z<.161+.014*sin(4.217*f.center.x): f.material_index=1


# The stone platforms follow the full turn of the headlands, including
# their side and back faces. Each slab is extruded from its plan.
def slab(p,plan,z,H,m):
    area=sum(x*plan[(i+1)%len(plan)][1]-d*plan[(i+1)%len(plan)][0]
             for i,(x,d) in enumerate(plan))
    if area<0: plan=list(reversed(plan))
    N=len(plan)
    faces=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]
    faces.extend((j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N))
    p.add([(x,d,h) for h in (z,H) for x,d in plan],faces,m)


def embankment(name,front,z,h,m,back):
    plan=front+[(front[-1][0],back),(front[0][0],back)]
    p=city_parts()
    slab(p,plan,z,h-.059,m)
    slab(p,plan,h-.065,h,'Quay flags')
    for i,(x,d) in enumerate(front[:-1]):
        X,D=front[i+1]
        rail(p,x,d,h-.051,X,D,h-.051,.123,'Warm lintel',5)
    p.draw(name,0,0,0)


belvedere=[(-52,-4.386),(-30,-3.867),(-24,-3.917),(-18,-2.417),
           (-13,-3.974),(-9.181,-3.047),(-6.283,-1.614),(-4.502,.139),
           (-4.116,3.016),(-4.116,7.994)]
embankment('Belvedere • Firpo',belvedere,-.812,terrace,'Sea wall',17.197)
seawall=[(6.816,3.601),(6.816,.086),(7.722,-1.871),(9.337,-5.341),
         (11.142,-7.541),(13.717,-6.741)]
embankment('Piazza • sea wall',seawall,-.729,1.264,'Tuff',13.216)
salita=[(14.617,8.117),(14.446,-.477),(14.516,-5.421),(15.119,-9.269),
        (19.771,-11.111),(25.416,-6.533),(35.474,1.417),(49.433,1.277)]
embankment('Salita • Santa Chiara',salita,-.743,3.485,'Sea wall',17.417)
p=city_parts()
slab(p,[(-5.143,3.431),(3.82,3.259),(6.94,1.337),(9.641,4.224),
        (8.747,16.385),(-7.123,16.385)],-.083,piazza,'Quay flags')
p.draw('Piazza Nettuno',0,0,0)


def coast_floor(x,d):
    run=d-shore(x)
    land=ease((run-.147)*.168)
    edge=ease(max(0,abs(x-1.441)-6.819)*.241)
    east=ease((x-11.824)*.119)
    cliff=1.861+.618*sin(.342*x-.112*d)+.336*sin(.877*x-.33*d)+1.27*east
    lip=beach(x,d)-.069
    height=(1-edge)*lip+edge*(-.617+land*(cliff+.318))
    old=ease((d-11.173)*.061)
    bank=2.144+.622*cos(.341*x)+.617*sin(.193*x-.288*d)
    height=height*(1-old)+old*bank
    # Tuck the natural rock under the walk without flattening the cape.
    if 14<x<31:
        edge=line(salita[3:],x)
        height-=ease((d-edge+1.042)*.913)*max(0,height-3.355)
    return height


def bank(i,j):
    x=(i-116)*.571
    a=shore(x)-5.681
    d=a+(38.181-a)*j/172
    return xyz(x,d,coast_floor(x,d))


grid_mesh('Shore',232,172,bank,'Cliff')

group('11  •  Sant’Antonio in Boccadasse')
surface('Sant’Antonio','ffdf95',.759,texture=('d49b64',(2.164,2.712,1.271),.013))
surface('Oro pallido','ffe4b4',.773,texture=('e4b678',(1.317,1.221,2.617),.023))
surface('Firpo ochre','edb15a',.749,texture=('b77a48',(3.631,1.678,.931),.017))
surface('Blue shade','435c69',.398,.342,('162e46',(2.271,1.926,.661),.011))
surface('Gesso relief','f1e3c8',.81,texture=('d1bd9d',(1.411,1.682,2.141),.009))


def crucifix(p,x,y,z,h):
    lathe(p,x,y,[(z,.114*h),(z+h*.216,.137*h),(z+h*.364,.065*h)],'Lead apron',8)
    p.vertical(x,y,z+h*.274,z+h,.031*h,'Antique gold',.021*h,n=5)
    rail(p,x-.243*h,y,z+.767*h,x+.243*h,y,z+.767*h,.03*h,'Antique gold')
    for X,Z in [(x-.248*h,z+h*.767),(x+.248*h,z+h*.767),(x,z+h)]:
        oval(p,X,y,Z,.043*h,.044*h,.052*h,'Antique gold',6)


def roundel(p,x,y,z,r,clock):
    for v,t,m in [(0,1,'Carrara'),(.062,.845,'Gate'),
                  (.093,.761,'White lime' if clock else 'Ex voto')]:
        rail(p,x,y+.03,z,x,y-.068-v,z,r*t,m,20)
    for j in range(12):
        u=sin(j*pi/6)
        v=cos(j*pi/6)
        s=.526 if clock else 0
        rail(p,x+u*s*r,y-.165,z+v*s*r,x+u*.697*r,y-.165,z+v*.697*r,
             .021 if clock else .013,'Cast iron' if clock else 'Cane',5)
    if clock:
        for a,t in [(-1.139,.429),(1.032,.637)]:
            rail(p,x,y-.199,z,x+t*r*sin(a),y-.201,z+t*r*cos(a),.026,'Cast iron')
    else:
        for j in range(12):
            a=j*pi/6
            b=a+pi/6
            rail(p,x+r*.362*cos(a),y-.169,z+r*.362*sin(a),
                 x+r*.362*cos(b),y-.169,z+r*.362*sin(b),.016,'Cane',5)


p=city_parts()
panel(p,0,0,-.286,4.284,6.057,4.318,'Sant’Antonio')
panel(p,0,0,0,4.351,6.173,.399,'Slate plinth')
panel(p,0,0,.372,4.382,6.21,.069,'Carrara')
for z,H,w,L,m in [(3.683,.104,4.411,6.187,'White lime'),(3.817,.121,4.497,6.251,'Warm lintel'),
                  (3.947,.164,4.653,6.328,'Carrara')]:
    panel(p,0,0,z,w,L,H,m)
polygon(p,[(-2.228,4.027),(2.228,4.027),(0,5.332)],-3.13,6.278,'Oro pallido')
p.add([(x,y,z) for y in (-3.263,3.233) for x,z in
       [(-2.417,3.987),(2.417,3.987),(0,5.413)]],[(1,4,5,2),(0,2,5,3)],'Ligurian slate')
rail(p,0,-3.329,5.417,0,3.273,5.417,.097,'Slate ridge',7)
for side in (-1,1):
    rail(p,0,-3.278,5.387,side*2.411,-3.278,4.003,.111,'Carrara',5)
    rail(p,0,-3.177,5.181,side*1.828,-3.177,4.089,.048,'Warm lintel',5)
    panel(p,1.928*side,-3.041,.414,.236,.211,3.348,'Oro pallido')
    panel(p,1.907*side,-3.081,3.548,.396,.281,.172,'White lime')
    panel(p,1.904*side,-3.071,.423,.371,.264,.186,'Carrara')
    panel(p,2.117*side,-1.113,.284,.153,.312,3.407,'Warm lintel')
    for j in (-1,0,1):
        panel(p,2.128*side,j*2.724,.411,.171,.248,3.192,'Oro pallido')
    crucifix(p,side*2.029,-3.148,4.186,.437)
crucifix(p,0,-3.175,5.387,.911)
# The entrance is set in slate at the base of a plain plaster gable.
# Above its double door sit a pale lunette and a deep circular window.
panel(p,0,-3.061,.051,1.329,.157,1.917,'Carrara')
panel(p,0,-3.164,.047,1.011,.076,1.749,'Gate')
for s in (-1,1):
    panel(p,s*.253,-3.191,.116,.439,.077,1.574,'Cane')
    for z in (.218,.911):
        panel(p,s*.253,-3.234,z,.343,.061,.628,'Gate')
    rail(p,.064*s,-3.249,.721,.061*s,-3.324,.721,.049,'Antique gold')
    panel(p,s*.62,-3.139,.157,.153,.153,1.651,'Gesso relief')
    panel(p,s*.63,-3.12,.071,.268,.284,.211,'Carrara')
panel(p,0,-3.112,1.784,1.533,.261,.099,'Warm lintel')
panel(p,0,-3.182,1.863,1.612,.297,.123,'Carrara')
arch(p,0,-3.077,1.934,1.23,.596,.587,'Warm lintel')
archivolt(p,0,-3.184,1.931,.614,.626,.117,.209,'Carrara',14)
p.vertical(0,-3.157,1.964,2.317,.168,'Gesso relief',.081,n=8)
oval(p,0,-3.163,2.374,.09,.057,.097,'Carrara')
for s in (-1,1): rail(p,0,-3.143,2.216,s*.261,-3.116,2.128,.073,'Gesso relief')
roundel(p,0,-3.029,3.161,.47,False)
for j in range(3):
    panel(p,0,-3.639+j*.171,.053*j,1.772-.113*j,.679,.068,'Bardiglio')
church_part(p,'Sant’Antonio • sailors’ chapel')

for side in (-1,1):
    p=city_parts()
    for j in range(-2,3):
        x=j*1.161
        arch(p,x,-.021,1.736,.638,1.487,.311,'Blue shade')
        archivolt(p,x,-.058,2.914,.321,.317,.061,.101,'White lime',8)
        for s in (-1,1):
            panel(p,x+s*.348,-.027,1.731,.061,.064,1.193,'White lime')
        panel(p,x,-.112,1.621,.847,.211,.131,'Carrara')
        panel(p,x,-.043,1.714,.043,.063,1.476,'Cane')
        panel(p,x,-.04,2.698,.639,.067,.067,'Cane')
    church_part(p,'Sant’Antonio • nave',2.143*side,0,0,side*pi/2)

bell=(-2.168,-.471)
p=city_parts()
panel(p,0,0,-.181,1.634,1.634,5.311,'Firpo ochre')
for z,w,h,m in [(0,1.797,.346,'Slate plinth'),(3.833,1.746,.197,'White lime'),
                (5.017,1.761,.111,'White lime'),(5.167,1.844,.144,'Carrara'),
                (6.867,1.742,.117,'Warm lintel'),(6.973,1.844,.108,'Carrara')]:
    panel(p,0,0,z,w,w,h,m)
for i in (-1,1):
    for j in (-1,1):
        panel(p,i*.757,j*.757,.311,.189,.189,4.872,'Oro pallido')
        panel(p,i*.681,j*.681,5.216,.338,.338,1.673,'White lime')
        panel(p,i*.671,j*.671,6.638,.432,.432,.163,'Carrara')
        lathe(p,.757*i,.757*j,[(7.045,.132),(7.214,.138),(7.477,.031)],'Carrara',7)
lathe(p,0,0,[(5.597,.409),(5.63,.455),(5.739,.363),(5.896,.319),
             (6.224,.251),(6.306,.173),(6.419,.11)],'Bell bronze',13)
p.vertical(0,0,5.417,6.96,.053,'Cast iron',n=6)
oval(p,0,0,5.477,.082,.082,.102,'Bell bronze')
frieze(p,0,0,[(7.031,1.571,1.571),(7.339,1.371,1.371)],'Oro pallido')
lathe(p,0,0,[(7.251,.856),(7.393,.753),(7.597,.697),(7.839,.467),
             (7.968,.231),(8.037,.127),(8.211,.081)],'Lead apron',12)
for i in range(8):
    a=i*pi/4
    for r,z,R,Z in [(.772,7.398,.697,7.604),(.697,7.604,.467,7.841),(.467,7.841,.109,8.044)]:
        rail(p,r*cos(a),r*sin(a),z,R*cos(a),R*sin(a),Z,.026,'Patinated copper')
crucifix(p,0,0,8.107,.873)
church_part(p,'Sant’Antonio • bell tower',*bell)
for i in range(4):
    p=city_parts()
    if i in (0,1,3): roundel(p,0,0,4.519,.467,True)
    for j in range(3):
        z=1.996+j*.516
        arch(p,0,-.018,z,.211,.336,.094,'Ex voto',6)
    archivolt(p,0,-.039,6.267,.431,.451,.114,.234,'White lime',11)
    for s in (-1,1):
        panel(p,s*.494,.041,5.237,.111,.231,1.061,'White lime')
        panel(p,s*.491,-.014,6.169,.192,.263,.076,'Warm lintel')
    a=i*pi/2
    X,D=move(*bell,a,0,-.821)
    church_part(p,'Sant’Antonio • carved surrounds',X,D,0,a)

group('12  •  The fishermen’s houses')
# Slaked lime and iron oxide over a cooler plaster ground.
palette=[
    ('Peach','ff9a75','ba594b'),('Saffron','ffc34c','db7b2e'),
    ('Mimosa','ffdd78','c28c41'),('Coral','f0654e','ae322c'),
    ('Shrimp','f89377','c55441'),('Custard','ffe79a','d6a45f'),
    ('Pistachio','bdd19f','739a78'),('Pink salt','f6b79f','c87760'),
    ('Butter white','fff1c9','d0bca1'),('Paprika','d45732','9d3c2a'),
    ('Cantaloupe','f6a13e','c7612d'),('Watermelon','e87762','b74743'),
    ('Wisteria','c79488','844c52'),('Sea blue','8dbabc','588080'),
    ('Brick rose','d86355','983d38'),('Olive','85975f','45603b')]
for name_,light,dark in palette:
    surface(name_,light,.742,texture=(dark,(2.153,1.633,2.186),.018))
roofs=['Ligurian slate','Ligurian slate','Mineral grey','Slate ridge',
       'Painted tiles','Painted tiles','Terracotta','Dusk tiles']
facades=['Peach','Mimosa','Custard','Shrimp','Saffron','Butter white',
         'Watermelon','Brick rose','Coral','Pistachio','Pink salt']
# The creuze or stepped lanes fit through the gaps between the rows.
quayside=[
    (-2.286,6.543,piazza,2.681,3.943,5.317,.083,'Peach','Ligurian slate',4,3),
    (1.257,6.154,piazza,3.436,4.136,6.681,-.024,'Mimosa','Mineral grey',4,3),
    (5.20,5.814,piazza,3.534,4.351,7.531,-.139,'Watermelon','Ligurian slate',5,3),
    (9.30,4.615,1.264,3.568,3.937,6.376,-.328,'Saffron','Ligurian slate',4,3),
    (10.184,.125,1.264,3.098,3.476,6.813,-1.149,'Peach','Painted tiles',5,3),
    (11.75,-3.339,1.264,3.829,3.477,5.813,-1.149,'Coral','Mineral grey',4,4),
    (-3.118,11.532,.919,3.217,4.711,6.131,.051,'Pink salt','Painted tiles',4,4),
    (.609,11.409,1.183,3.333,4.361,7.216,-.027,'Coral','Ligurian slate',5,3),
    (4.191,11.371,1.313,2.869,4.197,6.633,.071,'Pistachio','Ligurian slate',4,3),
    (8.247,10.703,1.322,3.716,4.637,7.312,-.214,'Cantaloupe','Slate ridge',5,4),
    (12.176,8.827,1.347,3.411,3.989,5.814,-.143,'Butter white','Terracotta',4,3),
]

surface('Bottle green','255449',.616,texture=('123b32',(1.337,1.716,4.214),.018))
surface('Rosemary green','457c5d',.762,texture=('25503b',(1.625,1.248,4.372),.019))
surface('Pale olive','799b73',.684,texture=('3e674b',(1.118,1.823,3.873),.014))
surface('Marine shutters','367484',.652,texture=('1c4758',(2.131,2.513,3.194),.017))
surface('Salvia','729a94',.647,texture=('376261',(1.616,1.223,4.284),.017))
surface('Pesto','51886a',.724,texture=('28523b',(1.213,1.687,3.112),.018))
surface('Screen','e1bf9d',.712,texture=('ab8160',(6.116,.728,2.113),.014))
surface('Burgundy cloth','bd453e',.731,texture=('762927',(1.347,1.417,1.31),.016))
surface('Linen','ffefca',.768,texture=('ddc89f',(1.377,2.549,1.961),.019))
surface('Pale stone','dbc8a5',.763,texture=('a88c72',(1.617,.862,2.167),.012))
surface('Brick pot','c56242',.649,texture=('703322',(2.137,1.129,.814),.019))
shades=['Bottle green','Rosemary green','Pale olive','Marine shutters','Salvia','Pesto']
glazing=['Window','Window','Window','cool','amber','curtain','Sunset glass','Ex voto']
homes=Random(5378)
boxes=[]


def lintel(p,x,y,z,w,h,m,cover=False):
    for k,r,s,col in [(0,.02,1,'White lime'),(.021,.037,.883,m)]:
        pane(p,x,y-r,z+k,w*s,h-k*2,col)
    panel(p,x,y-.041,z-.071,w*1.163,.144,.081,'Carrara')
    if cover:
        panel(p,x,y-.06,z+h-.044,w*1.134,.108,.094,'Warm lintel')


def shutter(p,x,z,w,h,paint,shut,detail):
    # Closed, half-open and tightly folded louvres. A few slats catch
    # the light even where the outer blade is in full shade.
    for s in (-1,1):
        a=pi if shut else homes.choice([0,.116,.297,.418])
        u=x+.472*w*s
        W=w*.463
        v=-.078
        X=u+s*W*cos(a)
        Y=v-W*sin(a)
        Z=z+h
        q=.038*sin(a)*s
        l=.038*cos(a)
        p.add([(U,V,H) for H in (z,Z) for U,V in
               [(u,v),(X,Y),(X-q,Y-l),(u-q,v-l)]],
              [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],paint)
        if detail:
            for i in (1,4,7):
                T=z+h*i*.126
                rail(p,u-q*.5,v-l*.5,T,X-q*.5,Y-l*.5,T,.026,paint,4)
            rail(p,X,Y,z,X,Y,Z,.023,paint,4)


def roof(p,w,L,h,peak,tile,hip):
    # Thin, overhanging planes with a ridge parallel to the long wall.
    U=w*.5+.109
    V=L*.5+.109
    r=U*(1-hip)
    points=[(-U,-V,h),(U,-V,h),(U,V,h),(-U,V,h),(-r,0,peak),(r,0,peak)]
    p.add(points,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],tile)
    lower=points[:4]
    for i in range(4):
        A,B=lower[i],lower[(i+1)%4]
        rail(p,*A,*B,.068,'Slate ridge')
        rail(p,*A,*points[4 if i in (0,3) else 5],.043,'Slate ridge')
    rail(p,*points[4],*points[5],.056,'Slate ridge')
    panel(p,0,0,h-.114,U*2-.21,V*2-.197,.121,'Pale stone')
    count=homes.randrange(1,3)
    for i in range(count):
        x=homes.uniform(-.428,.428)*w if i==0 else .322*w
        if count==2 and i==0:
            x=min(-.076*w,x)
        y=homes.uniform(.087,.24)*L
        top=peak+homes.uniform(.034,.416)
        panel(p,x,y,h-.076,.301,.271,top-h+.086,'Warm lintel')
        panel(p,x,y,top-.122,.332,.29,.126,'Pale stone')
        for s in (-1,1):
            p.vertical(x+s*.077,y,top,top+.234,.058,'Brick pot',.079,n=6)


def shopfront(p,x,w,height,paint,kind):
    if kind==0:
        arch(p,x,-.031,0,w,height,w*.491,'Gate')
        archivolt(p,x,-.077,height-.491*w,w*.516,w*.49,.074,.098,'White lime',8)
        panel(p,x,-.059,.047,w*.92,.093,height-w*.541,paint)
        panel(p,x,-.128,height-w*.593,w*.987,.104,.053,'Cane')
        for s in (-1,1):
            panel(p,x+s*w*.271,-.112,.131,w*.294,.039,height-w*.736,'Bottle green')
            panel(p,x+s*w*.537,-.026,0,.092,.134,height-w*.487,'White lime')
        panel(p,x,-.091,.071,.062,.101,height-w*.572,'Cane')
    else:
        arch(p,x,-.024,.104,w,height-.12,w*.347,'Cafe amber' if kind==2 else 'Gate')
        archivolt(p,x,-.073,height-.016-.347*w,w*.512,w*.346,.063,.117,'Pale stone',8)
        for k in range(3):
            panel(p,x+(k-1)*w*.476,-.046,.132,.048,.077,height-.292,'Gate')
        panel(p,x,-.078,height-.409,w,.059,.059,'Gate')
        panel(p,x,-.041,.087,w,.053,.094,'Cane')


def canopy(p,x,y,z,w,m):
    for i in range(15):
        u=x+(i/15-.5)*w
        U=u+w/15
        p.add([(u,y,z),(U,y,z),(U,y-.716,z-.236),(u,y-.716,z-.236),
               (u,y-.716,z-.372),(U,y-.716,z-.372)],
              [(0,3,2,1),(3,4,5,2)],'Linen' if i%2 else m)
    for s in (-1,1):
        rail(p,x+s*w*.497,y,z-.587,x+s*w*.497,y-.714,z-.261,.018,'Cast iron')


def balcony(p,x,z,w):
    panel(p,x,-.227,z,w+.241,.579,.103,'Carrara')
    for u in (-w*.431,w*.431):
        rail(p,x+u,-.384,z,x+u,-.048,z-.221,.043,'Slate plinth',4)
    for i in range(15):
        u=x+w*(i/14-.5)
        rail(p,u,-.444,z+.048,u,-.444,z+.512,.018,'Cast iron')
    rail(p,x-w/2,-.444,z+.521,x+w/2,-.444,z+.521,.031,'Cast iron')
    rail(p,x-w/2,-.444,z+.231,x+w/2,-.444,z+.231,.018,'Cast iron')
    for s in (-1,1):
        rail(p,x+s*w*.5,-.444,z+.521,x+s*w*.5,0,z+.521,.026,'Cast iron')

def house(index,x,d,z,w,L,h,a,wall,tile,stories,n):
    paint=shades[(index*7+1)%len(shades)]
    if index in (0,2,4,5,7): paint='Bottle green'
    p=city_parts()
    height=h/stories
    panel(p,0,0,-.394,w,L,h+.395,wall)
    panel(p,0,0,-.471,w+.053,L+.053,.762,'Pale stone')
    panel(p,0,0,.224,w+.063,L+.072,.139,'Bardiglio')
    panel(p,0,0,h-.173,w+.147,L+.139,.083,'White lime')
    if index in (0,3,5):
        panel(p,0,0,height-.087,w+.054,L+.061,.121,'Pale stone')
    if index in (1,2,4,5):
        for s in (-1,1):
            panel(p,s*(w*.5-.093),-L*.501,.359,.178,.041,h-.467,'Warm lintel')
            for j in range(stories-1):
                panel(p,s*(w*.5-.145),-L*.506,(j+1)*height,.274,.038,.126,'Carrara')
    roof(p,w,L,h,h+min(w,L)*homes.uniform(.196,.281),tile,homes.uniform(.487,.797))
    p.draw('Boccadasse • '+wall,x,d,z,a)
    faces=[0]
    if a<-.081 and index!=4: faces.append(1)
    if a>0 or index in (1,5): faces.append(-1)
    for side in faces:
        p=city_parts()
        if side:
            X,D=move(x,d,a,w*.5*side,0)
        else:
            X,D=move(x,d,a,0,-L*.5)
        face=a+side*pi*.5
        N=max(3,round(L/.984)) if side else n
        span=(L if side else w)/N
        width=min(.464*span,.318*height)
        for j in range(N):
            u=(j-(N-1)*.5)*span
            if side==0 and index<6:
                door=j==(0 if index%2==0 else N-1)
                shopfront(p,u,span*.694,height-.214,paint,0 if door else 1+int(index!=4))
                if door:
                    panel(p,u,-.162,0,span*.923,.328,.083,'Pale stone')
            else:
                lintel(p,u,0,.417,width,height-.642,homes.choice(glazing))
            for i in range(1,stories):
                balcony_bay=(side==0 and i==1 and index in (0,2,5) and 0<j<n)
                b=i*height
                sill=.223*height if not balcony_bay else .113
                l=height*.837-sill
                lit=homes.choice(glazing)
                if j==0 and i==1 and index in (0,1,2,4,5): lit='Sunset glass'
                lintel(p,u,0,b+sill,width,l,lit,index<=5)
                if side==0 or index in (3,4,5):
                    panel(p,u,-.041,b+sill+.034,.043,.045,l-.067,'Screen')
                    if index in (1,4,5):
                        panel(p,u,-.043,b+sill+.573*l,width-.024,.052,.039,'Screen')
                closed=homes.random()<.173 and lit!='Sunset glass'
                shutter(p,u,b+sill,width,l,paint,closed,not side and index<6)
                if index<6 and not side and (i*5+j+index)%7==2 and not balcony_bay:
                    panel(p,u,-.151,b+sill-.033,width+.141,.201,.153,'Brick pot')
                    boxes.append((*move(X,D,face,u,-.166),z+b+sill+.067,index))
        if side==0:
            rail(p,-w*.487,-.086,.096,-w*.487,-.086,h-.109,.033,'Patinated copper')
            if index in (1,3):
                canopy(p,0,-.038,height-.123,w*.912,
                       'Burgundy cloth' if index==1 else 'Bottle green')
            if index in (0,2,5):
                balcony(p,.486*span,height-.011,(N-1.107)*span)
        p.draw('Boccadasse • louvres',X,D,z,face)


for j,row in enumerate(quayside): house(j,*row)

group('13  •  Gozzi on the shingle')
surface('Painted keel','b33723',.558,texture=('6b261e',(1.186,.686,2.232),.013))
surface('Port red','de4130',.467,.125,('812121',(1.143,.873,2.189),.011))
surface('Racing blue','2971b7',.431,.163,('164184',(2.182,.743,1.226),.01))
surface('Azure','51aebb',.414,.154,('146a85',(1.613,3.267,1.173),.011))
surface('Marine gold','ffbe3a',.539,.133,('dd7321',(1.23,.611,1.872),.009))
surface('Reef white','fffbeb',.403,.166,('d8e1e4',(1.176,3.182,1.431),.009))
surface('Pine deck','d8a16a',.651,texture=('995b34',(.548,5.173,3.418),.011))
surface('Teak','a96233',.574,texture=('713319',(.451,4.681,1.643),.009))
surface('Hemp','d5b380',.7,texture=('916d41',(4.186,1.786,2.823),.011))
surface('Fishing net','395953',.717,texture=('1a312c',(7.11,6.131,2.461),.017))


def gozzo(x,d,a,length,paint,trim,ashore=False,awning=False,moored=True,band='Reef white'):
    # Raked bow and stern, rockered keel and a short deck at each end.
    # On land pitch the whole hull over two timber launching rollers.
    k=length/4.66
    p=city_parts()
    if ashore:
        lo,hi=[beach(*move(x,d,a,s*length*.211,0)) for s in (-1,1)]
        slope=(hi-lo)/(.422*length)
        z=.5*(lo+hi)+.352*k
    else:
        slope=0
        z=0
    pitch=k/hypot(1.,slope)
    def point(u,v,h):
        return pitch*(u-slope*h),k*v,pitch*(h+slope*u)
    def plank(u,h,width,span,thickness,m):
        # A seat or launching timber pitches with the rest of the boat.
        p.add([point(u+i*width*.5,j*span*.5,h+t*thickness*.5)
               for t in (-1,1) for j in (-1,1) for i in (-1,1)],
              [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)
    def keel(t,i,s):
        b=(1-t*t)**.693*(1-.051*t)*.834
        h,w,u=[(-.314,0,.827),(-.17,.618,.888),(.081,.916,.947),(.237,.979,.978),
               (.381,1,1),(.471,1,1.003),(.487,.899,.985),(.067,.763,.919),
               (-.061,0,.87)][i]
        return point(t*2.329*u,s*b*w,h+.181*t*t+.059*t)
    palette=['Painted keel',paint,paint,band,trim,'Teak','Pine deck','Pine deck']
    for s in (-1,1):
        for j in range(16):
            t=(j-8)/8
            T=t+.125
            for i,m in enumerate(palette):
                q=[keel(t,i,s),keel(T,i,s),keel(T,i+1,s),keel(t,i+1,s)]
                p.add(q,[(0,1,2,3) if s<0 else (0,3,2,1)],m)
            p.tube(keel(t,5,s),keel(T,5,s),.042*k,'Reef white',n=5)
            p.tube(keel(t,3,s),keel(T,3,s),.028*k,trim,n=4)
            if j%2 and abs(t)<.841:
                p.tube(keel(t,6,s),keel(t,7,s),.038*k,'Teak',n=5)
            if -6<j-8<7 and not j%3:
                p.tube(keel(t,6,s),keel(t,5,s),.058*k,'Teak',n=4)
        p.tube(keel(s,0,s),keel(s,5,s),.061*k,'Teak',n=5)
        tip=point(s*2.391,0,1.067 if s>0 else .751)
        p.tube(keel(s,5,s),tip,.061*k,'Reef white',.052*k,n=5)
        for j in range(6,8):
            u=s*j/8
            U=u+s*.125
            p.add([keel(u,6,-1),keel(u,6,1),keel(U,6,1),keel(U,6,-1)],
                  [(0,1,2,3) if s<0 else (3,2,1,0)],'Pine deck')
    for u in (-1.031,0,1.031):
        plank(u,.319,.293,1.541-.129*abs(u),.077,'Pine deck')
    for s in (-1,1):
        a0=point(-1.339,.336*s,.41)
        a1=point(.961,.596*s,.552)
        a2=point(1.393,.642*s,.574)
        p.tube(a0,a1,.033*k,'Teak',n=5)
        p.tube(a1,a2,.079*k,'Marine gold',.086*k,n=5)
    if awning:
        def canvas(u,v):
            return point(u,v,1.478-.247*v*v)
        for s in (-1,1):
            v=.612*s
            for u in (-1.342,.211):
                base=keel(u/(2.329*.985),6,s)
                p.tube(base,canvas(u,v),.032*k,'Cast iron',n=5)
            p.tube(canvas(-1.41,v),canvas(.329,v),.026*k,'Cast iron',n=5)
        for i in range(10):
            v=.153*(i-5)
            V=v+.153
            p.add([canvas(u,y) for u in (-1.41,.329) for y in (v,V)],
                  [(0,2,3,1)],'Linen' if i%2==0 else trim)
        for s in (-1,1):
            for i in (-1,0,1):
                u=i*.677
                p.tube(point(u,.876*s,.191),point(u,.859*s,.448),.091*k,
                       'Reef white' if i else 'Port red',.081*k,n=6)
    if ashore:
        for s in (-1,1):
            u=s*.211*4.66
            plank(u,-.361,.157,2.147,.235,'Gate')
            for j in (-1,1):
                p.tube(point(u,j*.417,-.319),point(u,j*.542,-.067),.106*k,'Teak',n=4)
            p.tube(point(u,0,-.271),point(u,0,-.101),.096*k,'Teak',n=5)
    elif moored:
        # A bright mooring buoy and a hawser just clear of the water.
        u=2.953
        oval(p,*point(u,.178,.047),.171*k,.171*k,.196*k,'Marine gold')
        p.tube(point(u,.178,.214),point(u,.178,.307),.041*k,'Cast iron',n=5)
        def rope(t):
            return point(u-.661*t,.178*(1-t),.274+.48*t-.732*t*(1-t))
        for i in range(6):
            p.tube(rope(i/6),rope((i+1)/6),.019*k,'Hemp',n=5)
    return p.draw('Boccadasse • gozzo',x,d,z,a)


gozzo(4.787,.276,-1.193,3.211,'Racing blue','Reef white',True)
gozzo(2.923,.712,-1.086,3.143,'Port red','Marine gold',True)
gozzo(.713,1.221,-.652,2.744,'Azure','Racing blue',True)
gozzo(-1.654,.493,-2.312,2.741,'Marine gold','Reef white',True)
gozzo(-4.217,-11.383,-.288,3.724,'Port red','Racing blue')
gozzo(4.677,-30.916,2.847,4.347,'Reef white','Racing blue',awning=True)
gozzo(-1.266,-53.167,.413,4.073,'Azure','Port red')

group('14  •  Via Aurora and the belvedere')
surface('Blue railing','4485a6',.479,.387,('1e4656',(2.417,1.619,1.08),.016))
surface('Tarred pine','604437',.738,texture=('3d241d',(1.213,3.421,.611),.021))


def fence(p,x,d,z,X,D,Z,h=.491,m='Cast iron',close=False):
    N=max(1,round(hypot(X-x,D-d)/(.194 if close else .647)))
    posts=p.__dict__.setdefault('posts',set())  # two railings that meet share the post there
    for j in range(N+1):
        t=j/N
        u=(1-t)*x+t*X
        v=(1-t)*d+t*D
        H=(1-t)*z+t*Z
        r=.024 if close and j%4 and j<N else .047
        if (round(u,2),round(v,2),round(H,2)) in posts:
            continue
        posts.add((round(u,2),round(v,2),round(H,2)))
        p.vertical(u,v,H-.051,H+h+.016,r,m,n=5)
    for H,r in ((h,.043),(h*.457,.021)):
        rail(p,x,d,z+H,X,D,Z+H,r,m)


def stairs(start,end,w,n,paint='Carrara'):
    x,d,z=start
    X,D,Z=end
    L=hypot(X-x,D-d)
    a=atan2(D-d,X-x)
    p=city_parts()
    for j in range(n):
        u=(j+.5)*L/n
        h=z+(Z-z)*j/n
        panel(p,u,0,-.367,L/n+.003,w,h+.368,'Sea wall')
        panel(p,u,0,h-.049,L/n+.033,w+.038,.063,paint)
    for s in (-1,1):
        y=s*(w*.5-.081)
        fence(p,0,y,z,L,y,Z,.487,'Blue railing')
        rail(p,.036,y,z,L,y,Z,.084,'Bardiglio',5)
    p.draw('Crêuza • steps',x,d,0,a)


p=city_parts()
for i,(x,d) in enumerate(belvedere[:-1]):
    X,D=belvedere[i+1]
    if i==5:
        fence(p,x,d,terrace,-8.617,-2.771,terrace,.429,'Blue railing',True)
        fence(p,-7.388,-2.173,terrace,X,D,terrace,.429,'Blue railing',True)
        continue
    fence(p,x,d,terrace,X,D,terrace,.429,'Blue railing',i>=4)
for i,(x,d) in enumerate(seawall[1:-1]):
    X,D=seawall[i+2]
    fence(p,x,d,1.264,X,D,1.264,.421,'Cast iron',True)
for i,(x,d) in enumerate(salita[:-1]):
    X,D=salita[i+1]
    fence(p,x,d,3.485,X,D,3.485,.457,'Cast iron',i<4)
p.draw('Lungomare • cast iron',0,0,0)
stairs((-7.437,-2.614,terrace),(-4.412,-2.747,1.823),1.076,12)
stairs((-3.981,-2.126,1.823),(-3.47,1.232,.453),1.084,11)
p=city_parts()
slab(p,[(-4.493,-3.234),(-3.434,-3.264),(-3.327,-1.969),(-4.613,-2.047)],
     -.481,1.823,'Tuff')
fence(p,-4.453,-3.171,1.823,-3.489,-3.187,1.823,.46,'Blue railing')
fence(p,-3.489,-3.187,1.823,-3.432,-2.133,1.823,.46,'Blue railing')
slab(p,[(-8.671,-3.341),(-7.291,-3.236),(-7.264,-1.713),(-8.634,-1.317)],
     -.566,terrace,'Sea wall')
fence(p,-8.617,-3.257,terrace,-7.421,-3.161,terrace,.44,'Blue railing')
for j in range(5):
    panel(p,6.76-j*.211,1.692,.411,.226,1.573,.863-.113*j,'Warm lintel')
    panel(p,6.731-j*.211,1.691,1.241-.113*j,.246,1.573,.063,'Carrara')
p.draw('Crêuza • landings',0,0,0)

group('15  •  Split beds of slate')
def bedding(name,light,dark,rough,bump,metal=0.):
    # All outcrops share a tilted bedding plane. Let the fine grain
    # run across the exposed face and the shoulder of a ledge.
    m=surface('Punta • '+name,light,rough,metal,(dark,(.943,.716,6.17),bump))
    tree=m.node_tree
    grain=next(n for n in tree.nodes if n.type=='VECT_MATH')
    tilt=tree.nodes.new('ShaderNodeVectorRotate')
    tilt.rotation_type='X_AXIS'
    tilt.inputs['Angle'].default_value=-.186
    tree.links.new(grain.inputs[0].links[0].from_socket,tilt.inputs['Vector'])
    tree.links.new(tilt.outputs[0],grain.inputs[0])


bedding('wet','695952','302e34',.354,.025,.167)
bedding('ochre','a77e63','624c43',.729,.028)
bedding('rose','a68673','614d4a',.786,.031)
bedding('iron','817b7a','51474a',.786,.024)
bedding('tufa','b0997e','716353',.756,.022)
bedding('limestone','c1ab90','80695b',.772,.024)
surface('Punta • quartz','ded4c6',.637,texture=('ad9f8f',(1.316,.738,4.186),.024))
stones=['Punta • rose','Punta • iron','Punta • iron','Punta • ochre','Punta • tufa']
quarry=Random(57128)


def crag(p,x,d,w,L,h,a,z=-.11):
    # Broad, jointed ledges with a chipped edge and a wet foot. Keep
    # bedding continuous from one face to the next around each stone.
    count=quarry.choice((7,8,9))
    bed=round(.32*x+.14*d+.633*sin(.74*x)+quarry.uniform(-.42,.42))
    strata=stones[bed%len(stones)]
    cap='Punta • limestone' if quarry.random()<.231 else strata
    fissure=Random(round(7539*x+1861*d+317*h))
    across=fissure.uniform(-.18,.104)
    inland=fissure.uniform(.044,.358)
    narrow=fissure.uniform(.674,1.076)
    tilt=quarry.uniform(.068,.231)
    rim=[]
    for i in range(count):
        t=(i+quarry.uniform(-.103,.103))*2*pi/count
        scale=quarry.uniform(.84,1.121)/(abs(cos(t))**3+abs(sin(t))**3)**(1/3)
        rim.append((w*scale*cos(t),L*narrow*scale*sin(t)))
    tide=z<.142
    ledge=quarry.uniform(.519,.737)
    section=[(-.736,.911),(.221,1.),(ledge,.913)]
    if h>.84:
        section.extend([(ledge+.067,.85),(.91,.827)])
    section.append((1.,quarry.uniform(.377,.81)))
    if h>.84 and fissure.random()<.426:
        # A long sheared face beside a shorter, stepped neighbour.
        section[2:5]=[(.436,1.023),(.594,.876),(.782,.741)]
    rows=[]
    for j,(f,k) in enumerate(section):
        row=[]
        for u,v in rim:
            amount=quarry.uniform(.967,1.033)*k
            X,D=move(x,d,a,u*amount+tilt*f*w,v*amount+f*.103*L)
            slope=inland*(D-d)+across*(X-x)
            Z=z+h*f+max(-h*.21,min(h*.21,slope))
            if j==1 and tide:
                Z=min(z+h*.321,.078+.031*sin(3.127*X+.881*D))
            elif f<1.:
                Z+=h*quarry.uniform(-.017,.017)
            else:
                Z+=h*fissure.uniform(-.043,.056)
            if j:
                Z=max(Z,rows[-1][len(row)][2]+.019*h)
            row.append((X,D,Z))
        rows.append(row)
    p.add(rows[0],[tuple(reversed(range(count)))],strata)
    p.add(rows[-1],[tuple(range(count))],cap)
    for j in range(len(rows)-1):
        tone='Punta • wet' if j==0 and tide else strata
        if j==len(rows)-2:
            tone=cap
        for i in range(count):
            U=(i+1)%count
            A,B,C,D=rows[j][i],rows[j][U],rows[j+1][U],rows[j+1][i]
            p.add([A,B,C,D],[(0,1,2,3)],tone)


for s in (-1,1):
    p=city_parts()
    for i in range(53):
        x=s*(7.738+i*.913+quarry.uniform(-.366,.277))
        a=shore(x)
        high=ease((abs(x)-8.438)*.221)
        if s>0:
            high=.36+1.319*ease((x-10.416)*.221)
        n=5 if abs(x)<27 else 2
        for j in range(n):
            rise=.268+j/(n-1)*.903
            w=quarry.uniform(.652,1.547)*rise
            L=quarry.uniform(.773,1.913)*rise
            d=a-1.178+j*quarry.uniform(.803,1.277)
            h=quarry.uniform(.627,1.674)*rise*(.428+.628*high)
            crag(p,x,d,w,L,h,s*quarry.uniform(.317,.887))
    p.draw('Santa Chiara • shale ledges',0,0,0)
p=city_parts()
for x,d,w,L,h in [(-5.716,-4.441,1.241,1.211,1.213),(-7.342,-4.967,1.311,1.841,1.73),
                  (-8.447,-6.161,1.31,1.927,1.461),(-10.817,-5.185,1.762,2.116,1.932),
                  (-11.776,-7.216,1.331,1.787,1.431),(-12.217,-4.983,1.417,1.981,2.526),
                  (7.643,-3.834,.624,.822,.573),(8.261,-5.173,.813,1.234,.964),
                  (8.937,-6.941,.74,1.872,1.413),(10.422,-7.211,1.533,2.233,1.39),
                  (11.741,-8.387,1.123,2.124,1.431),(13.916,-7.271,2.213,2.514,3.24)]:
    crag(p,x,d,w,L,h*.802,.461 if x>0 else -.479)
    for j in range(4):
        k=quarry.uniform(.147,.514)
        crag(p,x+w*quarry.uniform(-1.12,1.138),d-L*quarry.uniform(.741,1.391),
             w*k,L*k,h*k*.774,.374 if x>0 else -.437)
p.draw('Firpo • tide pools',0,0,0)

chips=Batch(['Punta • wet','Punta • iron','Punta • ochre','Punta • tufa','Punta • quartz'])
for i in range(4821):
    x=quarry.uniform(-6.116,7.816)
    d=shore(x)+quarry.uniform(-.271,5.318)
    z=beach(x,d)
    if z>.677: continue
    r=quarry.uniform(.013,.059)
    u=xyz(r,0,0)
    v=xyz(0,r*quarry.uniform(.487,.968),0)
    a=xyz(x,d,z-.003)
    q=a+up*r*quarry.uniform(.441,.997)
    for j,axis in enumerate((u,v,-u,-v)):
        other=(v,-u,-v,u)[j]
        chips.face([a+axis,a+other,q],(i+1)%5 if j else i%5)
chips.flush('Shale chips • beach')

group('16  •  Albaro and the Apennines')
# Folded ridges, a cool notch behind the cross and a warm olive orchard
# on the nearer shoulder. Each has real depth and its own fall of light.
def haze(tone,opacity):
    m=surface('Genoese haze '+tone,tone,.86)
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


hills=Random(6113)


def summit(x,k):
    valley=exp(-((x+13.7)/7.872)**2)
    return ((3.764 if k==0 else 3.873)+.891*sin(.191*x+1.997*k)+.691*cos(.271*x+.723*k)
            +.327*sin(.574*x+1.217*k)+.131*sin(1.191*x+2.037*k)-valley*1.603)


for k,(D,m) in enumerate([(64.687,haze('486279',.643)),(57.417,haze('4a6357',.385))]):
    rough=[hills.uniform(-.078,.091) for i in range(701)]
    def mountain(i,j):
        x=(i-350)*.234
        b=(j-23)*.591
        X=x+.237*b*cos(.213*x+.379*j)
        d=D+b+.681*sin(.371*x)
        # Sweep the spurs down to the valley instead of extruding the
        # skyline vertically. The two ranges meet at a shallow saddle.
        across=X-.43*b*cos(.11*X+1.37*k)
        h=summit(across,k)-.043*b*b+.119*sin(.917*X+.123*b)+rough[i]
        h+=.061*b*sin(.236*x+.31*b)+.18*cos(.61*x+.763*b)*cos(.411*b)
        h+=.121*sin(1.871*x+.273*b)+.046*cos(3.711*x+.347*b)+hills.uniform(-.068,.091)
        return xyz(x,d,h)
    grid_mesh('Wooded ridge • hills of Albaro',700,35,mountain,m)


def upland(x,d):
    z=coast_floor(x,min(d,33.216))
    h=z+.431+.599*sin(.427*x+.119*d)+.534*cos(.281*x-.161*d)
    h+=.97*ease((d-38)*.084)
    h-=ease((d-49)*.097)*4.11
    h-=1.827*exp(-((x+11.71)/6.23)**2)
    return h


def woodland(i,j):
    x=(i-103)*.681
    d=29.691+j*.433
    return xyz(x,d,upland(x,d))


grid_mesh('Wooded ridge • terraces',206,73,woodland,haze('486347',.186))
far=District('Far mansards • olive groves',634,.283)
north=District('Albaro • streets',917,.261)
near=District('Via della Casa • villa',7116,.093)
distant=['Butter white','Custard','Mimosa','Pink salt','Peach','White lime','Butter white']


def roofs_between(A,B,d,w,h,level,style):
    a=A
    while a<B-1.731:
        W=min(B-a,hills.uniform(.771,1.241)*w)
        L=hills.uniform(.599,.708)*w
        X=a+.5*W
        D=d+hills.uniform(-.183,.173)
        if d<3 and X>29:
            # The eastern wall turns inland. Shorten this block and move
            # it back onto the stone platform before the end of the bay.
            D,L=3.063+.49*(D-d),2.201
        H=h*hills.uniform(.731,1.116)
        if level is None:
            Z=coast_floor(X,D)-.386
            if d>40: Z-=.744
        else:
            Z=level-.211
        dip=exp(-((X+11.659)/6.873)**2)
        if D>28:
            H*=1-.241*dip
            if D>36: Z=min(Z-1.573*dip,upland(X,D)-.313)
        paint=hills.choice(distant if d>24 else facades)
        turn=hills.uniform(-.179,.192)
        width,depth=fit_plot(W+.119,L,turn,overhang=.092)
        style.house(X,D,Z,width,depth,H,hills.choice((3,4)),paint,hills.choice(roofs),turn,
                    style=hills.choice(['gable','hip','hip','hip','flat']),rise=L*.222,
                    bays=3,chimneys=1 if d<25 else hills.randrange(2))
        a+=W+hills.uniform(.297,w*.216+.327)


for d,w,H in [(50.241,1.697,1.162),(47.927,1.852,1.713),(45.119,2.126,2.132),
              (41.733,2.513,2.217),(38.736,2.841,2.481),(35.46,3.119,2.633),
              (31.817,3.841,3.472),(27.972,3.642,3.719),(23.876,4.166,4.173),
              (19.219,4.833,5.137),(15.817,3.652,4.881)]:
    roofs_between(-61,61,d,w,H,None,far if d>35 else north)
for d,w,H in [(11.473,4.883,4.777),(6.578,4.773,4.336),(1.177,4.416,4.211)]:
    roofs_between(-51.,(-16.37 if d>3 else -22.68),d,w,H,terrace,near)
    roofs_between(24.71 if d<=7 else 15.161,46,d,w,H,3.485,near)
for x,d,z,w,L,h,a,m,tile in [
        (-12.977,10.473,terrace,3.287,4.184,4.333,.216,'Brick rose','Painted tiles'),
        (-7.913,11.873,terrace,4.716,3.822,3.746,-.077,'Custard','Dusk tiles'),
        (-14.231,3.921,terrace,3.521,4.112,4.164,.178,'Peach','Mineral grey'),
        (-20.561,.538,terrace,3.142,3.041,3.157,.071,'Custard','Ligurian slate')]:
    city_house(x,d,z,w,L,h,m,'hip',a,floors=3,bays=4,roof_mat=tile,
               shutters=True,detail=1,dormers=False,roof_h=.861)

group('17  •  Capo Santa Chiara')
# Gino Coppedè's castle above the eastern headland. The red-brick
# upper walls step out over corbels and pairs of arched openings.
bond('Turcke • brick','bb674f','854833',.309,.137)
surface('Travertine','efceb0',.784,texture=('be976e',(2.416,.736,1.976),.017))
castle=(20.061,-4.617)
gate=-.276


def manor(label,x,d,z,w,L,h,count,tower):
    U,V=move(*castle,gate,x,d)
    p=city_parts()
    panel(p,0,0,-.419,w,L,h+.417,'Turcke • brick')
    panel(p,0,0,-.637,w+.114,L+.114,2.083,'Fortification')
    for level in (1.433,2.977,h-1.968):
        panel(p,0,0,level,w+.181,L+.181,.133,'Travertine')
    if tower:
        panel(p,0,0,h-.49,w+.251,L+.251,.181,'Warm lintel')
        panel(p,0,0,h-.311,w+.447,L+.447,.482,'Turcke • brick')
    else:
        frieze(p,0,0,[(h-.009,w+.318,L+.262),(h+.917,w*.451,L*.381)],'Terracotta')
    p.draw(label,U,V,z,gate)
    for i in (0,1,-1,2):
        p=city_parts()
        X,D=move(U,V,gate+i*pi/2,0,-(L if i%2==0 else w)*.5)
        W=L if i%2 else w
        N=count if not i%2 else max(1,round(W*count/w))
        span=W/N
        for j in range(N):
            u=span*(j+.5-.5*N)
            arch(p,u,-.097,.254,.671,1.136,.311,'Ex voto',7)
            arch(p,u,-.019,1.789,.626,.91,.299,homes.choice(glazing),7)
            archivolt(p,u,-.078,2.411,.324,.301,.056,.083,'Travertine',7)
            if tower:
                arch(p,u,-.018,3.211,.337,1.187,.131,'Window',7)
                arch(p,u,-.014,4.972,.422,1.111,.181,'Sunset glass',7)
            H=h-1.728
            for side in (-1,1):
                v=u+side*.214
                arch(p,v,-.041,H,.384,.891,.182,homes.choice(glazing),7)
                archivolt(p,v,-.081,H+.709,.198,.181,.076,.103,'Travertine',7)
                panel(p,u+side*.436,-.041,H,.067,.138,.697,'Travertine')
            panel(p,u,-.086,H-.037,1.047,.161,.097,'Travertine')
            p.vertical(u,-.071,H,H+.693,.05,'Travertine',n=6)
            panel(p,u,-.117,H+.673,.143,.133,.087,'Travertine')
        if tower:
            for j in range(5):
                u=(j-2)*(W+.221)/4.
                panel(p,u,-.112,h-.693,.193,.268,.409,'Fortification')
                panel(p,u,-.153,h+.114,.352,.181,.494,'Turcke • brick')
                panel(p,u,-.156,h+.533,.381,.221,.079,'Travertine')
        p.draw(label,X,D,z,gate+i*pi/2)


manor('Türcke • loggia',.631,.677,3.485,6.741,4.731,5.001,5,False)
manor('Türcke • battlements',-1.618,-1.441,3.485,2.753,2.738,8.291,2,True)
p=city_parts()
slab(p,[(-4.333,-3.817),(1.918,-3.615),(2.863,-2.819),(2.863,-1.307),
        (-4.143,-1.269)],-.065,1.503,'Fortification')
fence(p,-4.172,-3.717,1.503,1.877,-3.541,1.503,.466,'Cast iron',True)
p.draw('Türcke • sea terrace',*castle,3.485,gate)
for x,d,w,L,h,a,m,tile in [(17.741,3.942,4.231,5.318,5.313,.137,'Custard','Painted tiles'),
                           (22.474,5.113,3.611,4.341,5.946,-.161,'Peach','Mineral grey')]:
    city_house(x,d,3.485,w,L,h,m,'hip',a,floors=4,bays=4,shutters=True,balconies=True,
               roof_mat=tile,roof_h=.892,detail=1,dormers=0)

group('18  •  Pineta')
# Distant villa terraces and little stone pines break up the lower slopes.
hill_crowns=city_parts()
woods=['295540','4d6b42','778746','587242','819052','496648']
for j in range(2546):
    x=hills.uniform(-62,62)
    d=hills.uniform(39.441,53.198)
    z=upland(x,d)+.027
    r=hills.uniform(.108,.461)
    oval(hill_crowns,x,d,z,r,r*.828,r*hills.uniform(.483,1.291),hills.choice(woods),5)
forest=District('Wooded ridge • scattered pine',931,.144)
forest.finish(hill_crowns,0,0,0)
for j in range(47):
    row,col=divmod(j,24)
    x=-33.54+2.748*col+1.193*row+hills.uniform(-.591,.514)
    if -16.<x< -7.126: continue
    d=51.969+1.536*row+hills.uniform(-.093,.116)
    z=upland(x,d)-.321
    w=hills.uniform(.574,1.11)
    far.house(x,d,z,w,.973*w,hills.uniform(.863,1.717),3,
              hills.choice(distant),hills.choice(roofs),hills.uniform(-.244,.376),
              style='hip',rise=.263*w,bays=3,chimneys=0)


wood=Random(85766)
greens=['173420','2a4625','385326','58672e','607236','6d8633','839449','adac61',
        '41614b','597448','899964','bdc37b','687935','4b6228']
crowns=Batch([foliage('Pigna '+str(i),m) for i,m in enumerate(greens)])
branches=city_parts()


def flush_grove():
    global branches
    branches.draw('Olive crowns • boughs',0,0,0)
    branches=city_parts()
    crowns.flush('Olive crowns')['breeze']=.359


def spray(bud,r,h,shade,detail):
    # Olive sprays have a silvery underside and long lanceolate tips.
    dark,green,tip=shade
    for j in range(16 if detail else 10):
        a=j*2.399+wood.uniform(-.162,.181)
        t=wood.uniform(-.866,.951)
        out=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        axis=out*r*sqrt(1-t*t)+up*t*h
        mid=bud+axis*.621+up*h*.161
        body=wood.choice((green,green,tip) if t>.134 else (green,dark))
        crowns.face([bud,mid-side*r*.277,bud+axis,mid+side*r*.277],body)
        for k in range(6 if detail else 3):
            u=wood.uniform(.186,.998)
            foot=bud+axis*u
            sign=(-1 if k%2 else 1)
            end=foot+(out*.341+side*wood.uniform(.121,.419)*sign+
                      up*wood.uniform(-.137,.383))*r
            shoulder=foot.lerp(end,.57)+up*r*.037
            v=(foot-end).cross(up).normalized()*r*wood.uniform(.065,.129)
            crowns.face([foot,shoulder-v,end,shoulder+v],wood.choice((green,tip,body)))


def olive(x,d,z,h,spread=1,detail=False):
    span = TreeSpan(x, d, z, crowns, branches)
    r=h*.053
    base=Vector((x,d,z-.111))
    fork=base+Vector((wood.uniform(-.09,.078),-.03,.314))*h
    branches.tube(base,fork,r,'Tarred pine',.629*r,n=6)
    shade=wood.choice([(2,9,10),(8,10,11),(1,4,6),(2,6,7),(0,4,10)])
    count=16 if detail else 10
    for j in range(count):
        t=j*2.399+wood.uniform(-.191,.197)
        f=(j+.5)/count
        k=spread*wood.uniform(.214,.333)*(1.144-.777*f*f)
        end=base+Vector((k*cos(t),k*sin(t),.511+.366*f))*h
        joint=fork.lerp(end,.531)-up*h*.077
        branches.tube(fork,joint,r*.372,'Tarred pine',r*.249,n=5)
        branches.tube(joint,end,r*.251,'Tarred pine',r*.093,n=4)
        rr=wood.uniform(.141,.216)*h
        spray(xyz(*end),rr*spread,.711*rr,shade,detail)
    span.finish()


def cypress(x,d,z,h,spread=1):
    span = TreeSpan(x, d, z, crowns, branches)
    shade=wood.choice([(0,1,4),(0,2,4),(1,4,5),(0,1,8),(1,3,13)])
    r=wood.uniform(.066,.104)*h*spread
    branches.vertical(x,d,z-.127,z+.824*h,.214*r,'Tarred pine',.071*r,n=5)
    lean=wood.uniform(-.373,.317)*r
    for i in range(93):
        t=(i+.31)/93
        a=i*2.399+wood.uniform(-.21,.195)
        k=(.6+.451*sin((t+.091)*pi))*(1-.876*t*t)*wood.uniform(.772,1.174)
        base=xyz(x+t*lean,d,z+(.119+t*.817)*h)
        out=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        end=base+out*r*k+up*h*(.098-.031*t)
        v=side*r*k*.594
        mid=base.lerp(end,.744)-up*.037*h
        tone=wood.choice((shade[0],shade[1],shade[1],shade[2]))
        crowns.face([base,mid+v,end,mid-v],tone)
        for j in (-1,1):
            core=mid+j*v*.511
            tip=core+out*k*r*.341+up*wood.uniform(.047,.139)*h
            edge=v*.49
            crowns.face([core,core+edge+up*h*.047,tip,core-edge+up*h*.047],
                        wood.choice((tone,tone,shade[2])))
    span.finish()


def pine(x,d,z,h,spread=1):
    span = TreeSpan(x, d, z, crowns, branches)
    # A bare leaning trunk opens into a broad, flat-topped crown.
    base=Vector((x,d,z-.121))
    fork=base+Vector((wood.uniform(-.103,.091),-.022,.492))*h
    elbow=base.lerp(fork,.42)+Vector((.014*h,-.033*h,0))
    branches.tube(base,elbow,.036*h,'Tarred pine',.027*h,n=7)
    branches.tube(elbow,fork,.027*h,'Tarred pine',.022*h,n=7)
    shade=wood.choice([(0,2,6),(1,3,5),(0,1,4),(1,3,12),(0,4,7)])
    for i in range(9):
        a=i*2.399+wood.uniform(-.147,.167)
        y=wood.uniform(-.08,.07)
        r=(1-(i/9.)**1.7)*wood.uniform(.218,.391)*h*spread
        end=fork+Vector((r*cos(a),r*sin(a),(.218+.168*i/8+y)*h))
        joint=fork.lerp(end,.51)+Vector((.023*h*cos(a),.034*h*sin(a),-.046*h))
        branches.tube(fork,joint,.017*h,'Tarred pine',.012*h,n=6)
        branches.tube(joint,end,.012*h,'Tarred pine',.008*h,n=5)
        k=wood.uniform(.126,.226)*h
        spray(xyz(*end),k*spread,k*.667,shade,True)
        for j in range(3):
            delta=wood.uniform(.326,.741)*k
            t=a+j*2.139
            v=end+Vector((cos(t),sin(t),.377))*delta
            spray(xyz(*v),.719*k*spread,.547*k,shade,False)
    span.finish()


pine(-13.63,-.774,terrace,4.74,1.113)
olive(-9.871,-1.417,terrace,2.466,1.017,True)
olive(-5.017,1.797,terrace,1.551,1.01,True)
pine(-5.334,9.287,terrace,6.472,1.141)
pine(1.647,14.267,.961,9.127,1.047)
pine(13.617,4.319,1.317,7.216,1.172)
olive(12.596,-6.471,1.264,2.147,1.161,True)
for x,d,z,h in [(-16.941,1.633,terrace,4.616),(-15.621,.314,terrace,4.981),
                (-4.622,6.221,terrace,5.544),(-4.143,8.327,terrace,6.276),
                (-6.991,14.281,terrace,6.319),(-2.721,14.548,piazza,9.747),
                (6.176,13.887,1.337,8.629),(12.147,5.698,1.264,6.486),
                (13.187,3.111,1.264,7.428),(14.791,1.619,3.485,5.761),
                (14.964,.719,3.485,5.181),(15.263,-4.444,3.485,3.417)]:
    cypress(x,d,z,h,.821)
flush_grove()
# Plant the lanes between the terraces. Leave the stone pines in front
# of the villas and the narrower cypresses among the upper roofs.
for i in range(23):
    row,col=divmod(i,8)
    x=-40.651+2.947*col+wood.uniform(-.593,.521)
    d=(3.841,9.027,13.802)[row]+wood.uniform(-.087,.093)
    z=terrace
    if i%7==0: pine(x,d,z,wood.uniform(4.454,6.921))
    elif i%2==0: cypress(x,d,z,wood.uniform(3.117,6.872))
    else: olive(x,d,z,wood.uniform(4.617,6.183),1.113)
for x,d,h in [(15.193,-7.071,3.784),(21.796,-8.163,4.731),(24.839,-4.863,5.743),
              (26.717,-4.441,4.227),(28.411,-2.614,5.411),
              (-16.959,-.035,3.296),(-22.961,-.431,4.426)]:
    pine(x,d,terrace if x<0 else 3.485,h)
for j in range(31):
    row,col=divmod(j,8)
    x=25.433+col*1.912+wood.uniform(-.387,.422)
    d=(4.522,9.027,13.802,0)[row]+wood.uniform(-.058,.061)
    if row==3:
        x=26.611+col*1.214
        d=-3.647+.724*col
    if j%4==0: olive(x,d,3.485,wood.uniform(3.117,5.741))
    else: cypress(x,d,3.485,wood.uniform(3.136,6.931))
flush_grove()


group('19  •  Bougainvillea')
vine=Random(11719)
petals=Batch([foliage('Vine leaves '+h,h) for h in
              ('224522','416421','677b29','779335','adc64c')])
blossoms=Batch([surface('Bracts '+h,h,glow=.068) for h in
                ('a31552','da1d69','f46095','b02074','ed3a9d','ff96bd',
                 'aa3241','ec4c55','ff9982','954777','d4a5bd','fce3d6')])


def cluster(x,d,z,r,tone):
    # Small angular leaves under the bright paper-like bracts.
    bud=xyz(x,d,z)
    for j in range(26):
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
        if tone is None or j%3==0: continue
        body=endpoint+up*r*.102
        for k in range(4):
            t=k*pi*.5+a
            w=vine.uniform(.21,.398)*r
            tip=body+xyz(cos(t)*w,sin(t)*w,.056+.016*k)
            blossoms.leaf(body,tip,w*.612,t+pi*.5,tone+vine.choice((0,1,1,2)),w*.337)


def trellis(x,d,z,a,w,h,tone):
    p=city_parts()
    for s in (-1,1):
        p.vertical(s*w*.5,0,-.071,h,.039,'Tarred pine',.021,n=5)
        for j in range(5):
            u=s*(w*.5-.161*sin(.719*j*pi))
            v=.063*cos(.642*j*pi)
            if j:
                rail(p,X,D,Z,u,v,j*h*.25,.057,'Tarred pine')
            X,D,Z=u,v,j*h*.25
            cluster(*move(x,d,a,u,v),z+Z,.276 if j==0 else .421,tone if j>=2 else None)
    rail(p,-w*.5,0,h,w*.5,0,h,.058,'Tarred pine')
    for j in range(round(5*w)):
        t=vine.random()
        u=w*(t-.5)
        k=vine.uniform(-.257,.291)
        drop=vine.uniform(-.23,.259)-.467*(.5+.5*sin(3.611*u))**3
        cluster(*move(x,d,a,u,k),z+h+drop,vine.uniform(.264,.573),tone)
    p.draw('Boccadasse • climbing vine',x,d,z,a)


def planter(x,d,z,r,tone):
    p=city_parts()
    lathe(p,0,0,[(0,r*.586),(1.021*r,r*.837),(1.066*r,r),(1.241*r,r),
                 (1.241*r,r*.777),(1.063*r,r*.666)],'Brick pot',7)
    p.vertical(0,0,r,1.069*r,r*.711,'Tarred pine',n=7)
    p.draw('Boccadasse • terracotta',x,d,z)
    for j in range(5):
        t=j*2.399
        cluster(x+r*.679*cos(t),d+r*.679*sin(t),z+r*1.512,.981*r,tone)


# Bougainvillea cascades over the sunward edge of the two stone quays.
def cascade(x,d,z,X,D,h,tone):
    p=city_parts()
    run=hypot(X-x,D-d)
    a=atan2(D-d,X-x)
    size=round(run*3.211)
    for j in range(size+1):
        t=j/size
        r=vine.uniform(.241,.457)
        u=run*t
        v=vine.uniform(-.171,.047)
        drop=(sin(t*2.83+.256)**2*.716+.284)*h
        drop*=.467+.554*(.5+.5*cos(3.491*u))**3
        rail(p,u,.146,.153,u,v,-drop*.741,.027,'Tarred pine',5)
        cluster(*move(x,d,a,u,v),z+.177,r,tone)
        for i in range(round(drop/.247)):
            U=u+vine.uniform(-.122,.123)
            V=v+vine.uniform(-.221,-.021)
            k=i*.247
            cluster(*move(x,d,a,U,V),z-k,r*(1-.337*k/h),None if i%5==3 else tone)
    p.draw('Santa Chiara • winding shoots',x,d,z,a)


for x,d,z,j in boxes:
    for k in (-1,0,1):
        cluster(x+k*.173,d,z,.167,(j%3)*3)
cascade(-12.993,-3.961,terrace,-9.887,-3.247,2.731,0)
cascade(-8.634,-3.273,terrace,-7.794,-3.219,1.138,6)
cascade(10.861,-7.216,1.264,13.371,-6.909,1.157,3)
cascade(14.507,-5.398,3.485,15.079,-9.21,2.248,0)
cascade(20.889,-10.169,3.485,24.671,-7.133,1.876,6)
trellis(-14.419,1.417,terrace,.171,3.412,2.893,3)
trellis(15.846,-1.651,3.485,-.413,2.616,2.937,9)
for i,(x,d,z,r) in enumerate([
        (-8.117,.116,terrace,.281),(-5.376,1.431,terrace,.34),
        (-7.063,-1.081,terrace,.247),(-13.932,-2.716,terrace,.328),
        (-2.891,4.106,piazza,.281),(-.767,4.121,piazza,.244),
        (3.271,3.529,piazza,.278),(5.886,2.917,piazza,.219),
        (7.842,.371,1.264,.214),(10.668,-6.414,1.264,.27),
        (15.682,-8.276,3.485,.345),(21.383,-8.281,3.485,.341)]):
    planter(x,d,z,r,i%3*3)
petals.flush('Crown clusters • vine leaves')['breeze']=.231
blossoms.flush('Bougainvillea')

group('20  •  The headlands')
# Small interlocking strata and rosemary follow the base of the walls.
# Thick, dark slate is exposed below the older pale beds.
p=city_parts()
for j in range(284):
    s=1 if j%2 else -1
    x=s*quarry.uniform(12.014,44.614)
    if x<0:
        wall=line(belvedere,x)
        d=wall-quarry.uniform(.573,3.447)
    else:
        wall=line(salita,max(15.3,x))
        d=wall-quarry.uniform(1.173,4.823)
    if d<shore(x)+.471: continue
    w=quarry.uniform(.274,1.617)
    L=quarry.uniform(.442,1.938)
    loc=coast_floor(x,d)
    h=min(3.743-loc,quarry.uniform(.741,1.873))
    if h>.118:
        crag(p,x,d,w,L,h,s*.478,loc-.247)
    if j%4 or x>18:
        for i in range(3):
            X=x+quarry.uniform(-.519,.572)
            D=d+quarry.uniform(-.617,.674)
            H=coast_floor(X,D)
            if H<.927: continue
            r=quarry.uniform(.317,1.081)
            spray(xyz(X,D,H+.214),r,r*.871,wood.choice([(1,4,6),(0,2,4),(2,3,7)]),False)
for x,d in [(-13.116,-4.616),(-15.668,-3.971),(-19.114,-4.318),(-22.373,-5.462),
            (-28.392,-5.576),(12.731,-8.127),(14.466,-7.331),(17.27,-12.737),
            (20.781,-12.887),(22.274,-11.161),(24.126,-10.331),(27.101,-7.228)]:
    h=coast_floor(x,d)
    if h>.4: olive(x,d,h-.037,wood.uniform(1.641,3.063),1.213,True)
p.draw('Santa Chiara • cuttings',0,0,0)
flush_grove()
# Separate, wave-cut runs of rock towards the mouth of the cove.
p=city_parts()
for x,d,a,L,h in [(-17.614,-17.417,-1.261,8.619,1.712),
                  (-13.916,-15.916,-.871,6.418,1.418),
                  (-12.681,-17.164,-1.117,7.331,.864),
                  (-10.437,-14.653,-1.143,4.287,.637),
                  (12.631,-21.716,-1.818,5.311,1.033),
                  (14.861,-25.111,-2.118,6.261,1.264),
                  (19.334,-27.475,-1.137,4.627,1.324)]:
    for j in range(23):
        t=quarry.uniform(-1,1)
        r=.257+sqrt(1-t*t)*quarry.uniform(.274,1.139)
        X,D=move(x,d,a,t*L,quarry.uniform(-1.251,1.258))
        crag(p,X,D,r*1.367,.937*r,max(.381,h*r),a+.161*quarry.uniform(-1,1))
p.draw('Punta • rocks and spray',0,0,0)

group('21  •  Piazza Nettuno')
# A net on the beach, terracotta pots, low benches and the little
# baskets used to carry the catch up the steps to the village.
surface('Creel','dfa85d',.731,texture=('8f6136',(2.773,4.121,6.613),.022))
surface('Net knots','95a483',.733,texture=('446451',(3.167,3.416,3.621),.02))
surface('Blue linen','8eb5d1',.743,texture=('4f83a1',(1.418,1.122,1.643),.013))
surface('Fair blue','315a9d',.705,texture=('243876',(2.658,2.736,2.827),.013))
market=Random(8634)


def creel(p,x,y,z,r):
    lathe(p,x,y,[(z,.74*r),(z+.926*r,.967*r),(z+.961*r,1.023*r),
                 (z+1.079*r,1.023*r),(z+1.094*r,.843*r),(z+.716*r,.663*r)],'Creel',10)
    for j in range(10):
        a=j*pi/5
        u=r*cos(a)
        v=r*sin(a)
        rail(p,x+.731*u,y+.731*v,z+.084*r,x+u,y+v,z+.971*r,.047*r,'Cane',4)
    p.vertical(x,y,z+.643*r,z+.793*r,.649*r,'Fishing net',n=8)


p=city_parts()
for x,d in [(1.317,2.663),(1.794,2.451),(5.491,1.983),(-2.311,1.922),
            (-2.637,.89),(-1.362,3.21),(-1.114,3.436),(-.959,3.213),(5.811,1.811)]:
    z=beach(x,d)
    creel(p,x,d,z,market.uniform(.124,.216))
for i in range(29):
    t=market.uniform(-.419,.517)
    v=market.uniform(-.241,.198)
    X=5.276+t
    D=-1.117+v+t*.131
    z=beach(X,D)
    h=.081+.146*exp(-4.172*(t*t+v*v))
    oval(p,X,D,z+.387*h,.131,.128,h*.711,market.choice(['Net knots','Fishing net']),6)
for j in range(13):
    u=j/12.
    X=4.791+1.093*u
    D=-1.327+.117*sin(u*6.27)
    z=beach(X,D)+.19+.083*sin(3.144*u)
    oval(p,X,D,z,.064,.084,.079,'Marine gold' if j%3 else 'Port red',6)
p.draw('Boccadasse • baskets and cork floats',0,0,0)


def washing(x,d,z,L,a):
    p=city_parts()
    def line_z(t): return -.717*t*(1-t)+.047*t
    for s in (0,1):
        rail(p,s*L,0,line_z(s),s*L,.284,line_z(s)-.093,.023,'Cast iron',5)
    for i in range(14):
        t=i/14
        T=t+1/14
        rail(p,t*L,0,line_z(t),T*L,0,line_z(T),.013,'Tarred pine',5)
    for i,m in enumerate(('Linen','Blue linen','Sunlit gesso','Fair blue','Coral')):
        u=(i+.453)/5
        h=market.uniform(.265,.441)
        for j in range(6):
            t=u+(j-3)*.022
            T=t+.022
            def corner(v,r):
                curl=.081*sin(v*41.822+r*1.716)+.024*cos(46.*v)
                return (v*L+r*.06*sin(27.*v),curl*r,line_z(v)-h*r)
            p.add([corner(v,r) for v,r in ((t,0),(T,0),(T,1),(t,1))],[(0,1,2,3)],m)
    p.draw('Albaro • washed linen',x,d,z,a)


washing(-3.138,4.381,piazza+3.106,2.214,.084)
washing(3.241,3.77,piazza+4.143,2.846,-.147)
washing(10.996,-5.726,1.264+2.911,2.894,.431)

def cafe_table(p,x,y,paint,detail):
    p.vertical(x,y,0,.317,.036,'Cast iron',n=5)
    p.vertical(x,y,.299,.342,.251,'Linen',n=9)
    p.vertical(x,y,.327,.479,.043,'Marine shutters',.024,n=5)
    for s in (-1,1):
        X=x+s*.392
        p.block(X,y,.19,.252,.264,.042,paint)
        for u in (-1,1):
            Y=y+u*.113
            p.block(X+.112*s,Y,.223,.031,.034,.463,paint)
            p.block(X-.112*s,Y,.091,.031,.034,.184,paint)
        if detail:
            p.block(X+.107*s,y,.341,.043,.26,.061,paint)
        p.block(X+.109*s,y,.447,.039,.273,.058,paint)


def umbrella(p,x,y,z,r,m):
    p.vertical(x,y,0,z,.031,'Teak',n=6)
    p.vertical(x,y,z+.018,z+.111,.039,'Antique gold',.027,n=5)
    for j in range(12):
        a=j*pi/6
        b=(j+1)*pi/6
        u,v=r*cos(a),r*sin(a)
        U,V=r*cos(b),r*sin(b)
        p.add([(x,y,z+.084),(x+u,y+v,z-.211),(x+U,y+V,z-.211),
               (x+U,y+V,z-.297),(x+u,y+v,z-.297)],
              [(0,1,2),(1,4,3,2)],m if j%2 else 'Linen')


for x,d,z,a,cloth in [
        (-15.693,-1.226,terrace,.126,'Burgundy cloth'),(-17.828,-1.233,terrace,.12,'Linen'),
        (-22.877,-2.491,terrace,.041,'Linen'),(-25.037,-2.635,terrace,.041,'Rosemary green'),
        (25.069,-1.519,3.485,.147,'Linen'),(27.231,-1.81,3.485,.177,'Linen')]:
    p=city_parts()
    for i in (-1,1):
        cafe_table(p,0,.594*i,'Teak',True)
    umbrella(p,0,0,1.167,.967,cloth)
    p.draw('Via Aurora • café',x,d,z,a)
for i in range(4):
    x=.011+i*.822
    p=city_parts()
    cafe_table(p,0,0,'Bottle green',True)
    ob=p.draw('Piazza Nettuno • trattoria',x,3.796,piazza,-.033)
    ob.scale=(.703,)*3
for x,d,z,a in [(-10.161,-2.263,terrace,.278),(-14.683,-2.827,terrace,-.211),
                (-20.731,-2.633,terrace,.181),(16.512,-8.743,3.485,-.417)]:
    p=city_parts()
    for u in (-.417,.417):
        panel(p,u,0,0,.067,.446,.293,'Cast iron')
        panel(p,u,.177,.201,.071,.068,.318,'Cast iron')
    for i in range(4):
        panel(p,0,i*.096-.139,.274,1.276,.088,.039,'Teak')
    for i in range(2):
        panel(p,0,.169,.33+i*.113,1.229,.046,.09,'Teak')
    p.draw('Sea wall • benches',x,d,z,a)

outings=[]
for x,d,n in [(-2.872,2.427,1),(-.364,2.991,2),(4.256,2.633,2),
              (5.513,1.443,1),(5.781,-.714,1),(2.751,-1.269,2),
              (-.743,-1.141,2),(-.243,1.181,1),(-2.931,-.566,1)]:
    outings.append((x,d,beach(x,d)+.011,n))
for x,d,n in [(-6.582,-.861,2),(-7.183,-1.864,1),(-5.437,.141,2),(-8.331,-2.632,2),
              (-10.822,-.412,1),(-12.621,-2.772,3),(-15.524,-2.596,2),
              (-16.952,-1.994,1),(-19.621,-1.698,2),(-23.617,-.937,1),
              (-26.336,-3.117,2),(-27.361,-1.808,3),(-31.512,-1.911,2)]:
    outings.append((x,d,terrace,n))
for x,d,n in [(7.323,-.361,2),(8.912,-3.342,1),(10.341,-5.712,2),(11.839,-6.386,1)]:
    outings.append((x,d,1.264,n))
for x,d,n in [(15.32,-2.513,2),(16.039,-7.414,1),(16.317,-8.241,1),
              (18.172,-9.739,2),(19.341,-9.641,2),(20.691,-8.553,3),
              (24.717,-5.574,2),(26.917,-3.627,1),(29.47,-1.55,2)]:
    outings.append((x,d,3.485,n))
for i in (3,9):
    s=(i+.492)/12
    outings.append((-7.437+3.025*s,-2.614-.133*s,terrace-1.61*i/12+.021,1))
coats=['bf5a3d','ae383d','628b9b','4c596a','784257','497a62','f6b43d','fff1dc','367694']
strollers('Boccadasse • visitors',314,outings,coats,.591)

group('22  •  Along the promenade')
def lamp_post(p,x,y,z,h,k=1,double=False):
    # One tapered shaft carries either a single lantern or a pair.
    lathe(p,x,y,[(z+t*h,w*k) for t,w in [(0,.096),(.122,.089),(.178,.037),
                                          (.689,.027),(.728,.063)]],'Cast iron',5)
    if double:
        rail(p,x-.196*h,y,z+.731*h,x+.196*h,y,z+.731*h,.021*h,'Cast iron')
    for s in (-1,1) if double else (0,):
        u=x+s*.182*h
        if double:
            rail(p,x,y,z+.589*h,u,y,z+.731*h,.011*h,'Cast iron',4)
        p.vertical(u,y,z+.721*h,z+.887*h,.078*k,'Lamplight',.122*k,n=6)
        p.vertical(u,y,z+.881*h,z+.958*h,.154*k,'Cast iron',.034*k,n=6)
        p.vertical(u,y,z+.937*h,z+h,.037*k,'Antique gold',.008*k,n=4)
        if not double:
            for i in (0,3):
                a=i*pi/3
                rail(p,u+.079*k*cos(a),y+.079*k*sin(a),z+.717*h,
                    u+.122*k*cos(a),y+.122*k*sin(a),z+.893*h,.012*k,'Cast iron',4)


def lamppost(x,d,z,h=2.013,twin=False):
    p=city_parts()
    lamp_post(p,0,0,.037,h,h*.533,twin)
    p.draw('Boccadasse • seafront lamps',x,d,z,.092)
    lamp('Lungomare',xyz(x,d,z+h*.731),8.87*h,.421,'ffb269')


for x,d in [(-5.467,-.181),(-8.912,-2.311),(-12.171,-3.366),(-17.311,-1.716),
            (-21.688,-2.874),(-26.342,-3.573),(-31.721,-3.521),(-38.454,-3.571)]:
    lamppost(x,d,terrace,1.913,x< -14.)
for x,d in [(15.046,-1.631),(14.827,-5.171),(16.431,-9.249),(19.711,-10.663),
            (23.934,-7.213),(26.83,-4.761),(31.161,-1.347),(34.29,1.142)]:
    lamppost(x,d,3.485,1.919,x>20.)
for x,d in [(7.418,.517),(9.456,-4.877),(12.418,-6.927)]:
    lamppost(x,d,1.264,1.743)
lamppost(-.484,3.681,piazza,1.796)
lamppost(5.424,2.884,piazza,1.771)


group('23  •  Evening lanterns')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)


for x,d,z,X,D,H,w,m in [
        (-1.733,-6.842,1.862,-.474,-3.016,3.421,33,'ffd699'),
        (2.349,-5.977,2.933,.771,-3.122,2.671,32,'ffda9a'),
        (4.169,-1.411,2.061,1.873,-1.441,2.917,24,'ffc074'),
        (-3.563,-3.911,5.836,-2.063,-.991,6.146,39,'ffe4b1'),
        (-4.171,-1.161,7.741,-2.214,-.216,7.839,14,'ffd391')]:
    flood('Sant’Antonio • gesso',xyz(*church(x,d,z)),w,1.312,m,xyz(*church(X,D,H)))
flood('Campanile',xyz(*church(-2.168,-.471,5.849)),5,.346,'ffae54')
for x,d,z,w in [(-2.431,3.672,1.838,11),(.618,3.893,1.78,13),
                 (3.783,3.216,1.861,15),(7.341,1.768,2.364,12),
                 (9.737,-5.237,2.366,14),(11.516,-6.297,2.438,17),
                 (-3.767,-2.226,2.429,11),(-6.317,-3.677,3.317,13)]:
    flood('Piazza • warm amber',xyz(x,d,z),w,.579,'ffb66a')
for x,d,z,X,D,H,w,m in [
        (-2.918,.119,3.836,-2.091,4.79,5.183,23,'ffe9c1'),
        (2.017,-.281,4.634,2.433,4.061,5.693,37,'ffe1a7'),
        (5.876,-.123,5.184,4.163,3.965,6.021,28,'ffce8a'),
        (7.336,-3.718,4.238,10.467,-1.851,6.517,29,'ffefbd'),
        (11.838,-9.136,4.072,12.118,-5.267,5.372,32,'ffbc6d'),
        (16.516,-11.427,7.433,17.331,-5.883,7.197,44,'ffd386'),
        (18.117,-10.663,11.741,17.631,-7.813,10.883,31,'ffdea1'),
        (22.631,-9.419,5.341,21.14,-6.481,6.812,28,'ffc482'),
        (-14.814,-3.328,6.427,-14.242,1.572,6.714,37,'ffdb98'),
        (-20.334,-4.447,5.684,-19.716,-1.515,6.814,26,'ffd7a2')]:
    flood('Lungomare • reflections',xyz(x,d,z),w,1.713,m,xyz(X,D,H))

group('24  •  In front of the cove')
# Bathers have the slate ledges in both lower corners. Between them lie the
# gozzi, each at its buoy, and a boat rigged for the night catch. People stand
# a metre tall here, in scale with the hulls.
near=Random(1892)
bedding('near slate','7b6f66','413934',.77,.036)
bedding('near shale','635b58','353030',.78,.036)
bedding('near marl','927962','57473b',.77,.038)
bedding('near crest','ab957a','6e5e4e',.78,.036)
bedding('near foot','453e39','201d1d',.33,.028,.1)
surface('Bathing kerb','ddd2bd',.72,texture=('a99c86',(2.6,2.7,5.2),.011))
surface('Bathing wall','a08f7c',.77,texture=('62564b',(2.3,2.9,4.4),.024))
surface('Bathing flags','cfc2aa',.71,texture=('a4967f',(1.6,1.9,2.3),.011))
city_paving(material('Bathing flags'),.83,.57,.12)
surface('Ladder steel','e9eef0',.31,.55)
surface('Sailcloth','f4e4c1',.78,texture=('dcc393',(3.1,3.3,2.2),.006))
surface('Tan sailcloth','c4683c',.78,texture=('9c4c2b',(3.1,3.3,2.2),.006))
surface('Sage green','4f8a69',.43,.14,('2f6249',(2.182,.743,1.226),.01))
surface('Tarpaulin','3f6ea6',.74,texture=('2a4d7c',(4.2,4.4,5.1),.013))
surface('Agave','8fa893',.62,texture=('62806f',(4.4,4.1,1.3),.009))
surface('Bather orange','ef7a35',.46)
for name,tone in (('Foam white','dcebea'),('Foam pale','a5cfd6'),('Foam thin','74abba')):
    surface(name,tone,.5)
# Broad and plain surfaces need few texels. The village keeps its share of them.
for name,share in (('Punta • near slate',.5),('Punta • near shale',.5),('Punta • near marl',.5),('Punta • near crest',.5),('Punta • near foot',.4),
                   ('Bathing kerb',.6),('Bathing wall',.5),('Bathing flags',.55),('Ladder steel',.2),('Sailcloth',.5),('Tan sailcloth',.5),('Sage green',.7),
                   ('Tarpaulin',.5),('Agave',.4),('Bather orange',.4),('Foam white',.3),('Foam pale',.3),('Foam thin',.3)):
    material(name)['bake_density']=share
shirts=('f5efe0','c93f30','2f6397','e4ab3a','3f7e6c','d8785a','6b84a1','e9dcbd','b44e70','35425f','fbf6ea')
trousers=('2a3546','453c3b','4b5a5a','c9b48c','6f8094','5a4336')
suits=('c93f30','23558c','e4ab3a','1f3247','d8577d','2f8f86','f08a3c')
tans=('dc9f74','d08f63','c07d54','a8683f','e6b088','8a5a40')
hairs=('3b2b25','2a2320','6b4630','a87f52','8f8a84','3b2b25','4a352b')


def after_dark(name,glass,light,**levels):
    """Glass that keeps its own colour by day and is lit from dusk."""
    m=surface(name,light,.24,.2,glow=1.)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=color(glass)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',levels[phase],frame)
    m['bake_density']=.6


after_dark('Wheelhouse glass','4a6b78','ffb35c',day=.01,evening=.3,dusk=1.25,night=1.2,dawn=.22)
after_dark('Night catch','f3ecd6','ffe3a6',day=.04,evening=1.4,dusk=8.5,night=9.,dawn=.5)


class Afloat(city_parts):
    """Local axes in a shared batch: u ahead, v to the left, w up. Pitch lifts the bow, heel the left side."""
    def __init__(self,into,x=0.,y=0.,z=0.,turn=0.,k=1.,heel=0.,pitch=0.):
        super().__init__()
        self.into,self.origin=into,(x,y,z)
        c,s,a,b,e,f=cos(turn),sin(turn),cos(heel),sin(heel),cos(pitch),sin(pitch)
        self.axes=[(k*(c*i-s*j),k*(s*i+c*j),k*h) for i,j,h in ((e,0,f),(-b*f,a,b*e),(-a*f,-b,a*e))]

    def place(self,u,v,w):
        return tuple(o+u*i+v*j+w*h for o,i,j,h in zip(self.origin,*self.axes))

    def where(self,u,v,w=0.):
        p=self.place(u,v,w)
        return self.into.where(*p) if isinstance(self.into,Afloat) else p

    def add(self,vs,fs,m):
        self.into.add([self.place(*p) for p in vs],fs,m)

    def strip(self,rows,m,closed=False):
        n=len(rows[0])
        self.add([p for row in rows for p in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def loft(self,rings,m):
        """A closed body through rings with the same number of points."""
        self.strip(rings,m,True)
        self.face(rings[0][::-1],m)
        self.face(rings[-1],m)

    def upright(self,rows,m,n=5):
        """Rings of (u, v, w, radius along u, radius along v), from below."""
        ring=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
        self.loft([[(u+a*c,v+b*s,w) for c,s in ring] for u,v,w,a,b in rows],m)

    def spindle(self,rows,m,n=7):
        """Rings of (u, v, w, half width, half height), from the tail."""
        ring=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
        self.loft([[(u,v+a*c,w+b*s) for c,s in ring] for u,v,w,a,b in rows],m)

    def pipe(self,path,r,m,n=4):
        for a,b in zip(path,path[1:]):
            self.tube(a,b,r,m,n=n)


def figure(q,u,v,w,turn,seated=False,h=None,coat=None,legs=None,suit=None,arms=True,hat=None):
    """Somebody who stands at height w or sits on a seat of that height, looking along turn. A suit makes a bather."""
    f=Afloat(q,u,v,w,turn,h or near.uniform(.95,1.07))
    skin=near.choice(tans)
    if suit:
        coat,legs=suit if near.random()<.45 else skin,skin
    coat,legs=coat or near.choice(shirts),legs or near.choice(trousers)
    if seated:
        for s in (-1,1):
            f.tube((0,s*.055,.045),(.25,s*.07,.05),.054,legs,.045,5)
            f.tube((.25,s*.07,.065),(.275,s*.065,-.21),.042,legs,.032,5)
    else:
        step=near.uniform(-.09,.09)
        for s in (-1,1):
            f.tube((s*step,s*.055,0),(0,s*.05,.48),.038,legs,.057,5)
    z=-.42*seated
    f.upright([(0,0,z+.44,.076,.1),(0,0,z+.58,.068,.088),(.006,0,z+.76,.072,.124),(0,0,z+.835,.034,.05)],coat)
    if suit and coat==skin:
        f.upright([(0,0,z+.41,.084,.108),(0,0,z+.55,.08,.102)],suit)
    for s in (-1,1) if arms else ():
        f.tube((0,s*.12,z+.79),(near.uniform(.02,.17),s*.15,z+.51),.033,skin if suit or near.random()<.6 else coat,.025,4)
    f.upright([(.012,0,z+.82,.03,.032),(.02,0,z+.89,.056,.051),(.016,0,z+.96,.043,.04)],skin)
    f.upright([(-.013,0,z+.88,.058,.059),(-.004,0,z+.955,.061,.059),(0,0,z+1.005,.028,.028)],hat or near.choice(hairs))
    if hat:
        f.upright([(0,0,z+.93,.125,.12),(0,0,z+.95,.12,.115)],hat,7)
    return f,skin


def sunbather(q,u,v,w,turn,suit=None,face_up=True):
    """Somebody stretched out on a towel, head at +u."""
    f=Afloat(q,u,v,w,turn,near.uniform(.97,1.08))
    skin,suit=near.choice(tans),suit or near.choice(suits)
    for s in (-1,1):
        f.tube((-.5,s*.06,.035),(-.05,s*.05,.055),.03,skin,.05,5)
        f.tube((.32,s*.12,.05),(.5 if face_up else .12,s*(.17 if face_up else .2),.04),.03,skin,.022,4)
    f.spindle([(-.1,0,.06,.09,.055),(.08,0,.06,.085,.055),(.1,0,.06,.09,.056)],suit,6)
    f.spindle([(.1,0,.06,.088,.055),(.3,0,.065,.12,.06),(.4,0,.06,.05,.04)],skin if near.random()<.6 else suit,6)
    f.spindle([(.41,0,.06,.045,.045),(.48,0,.07,.055,.058),(.55,0,.065,.03,.035)],near.choice(hairs),6)


def swimmer(q,u,v,turn,cap,k=1.):
    """Head, shoulders and arms at the surface."""
    f=Afloat(q,u,v,.02,turn,k)
    skin=near.choice(tans)
    f.spindle([(-.34,0,-.05,.06,.04),(-.12,0,0,.13,.07),(.04,0,.01,.14,.075),(.12,0,.0,.05,.05)],skin,6)
    f.upright([(.17,0,.03,.045,.045),(.19,0,.1,.06,.055),(.18,0,.16,.045,.042)],skin,6)
    f.upright([(.165,0,.11,.066,.06),(.165,0,.165,.058,.053),(.17,0,.2,.024,.022)],cap,6)
    f.tube((.02,-.15,.03),(.34,-.24,.03),.034,skin,.025,4)
    f.tube((.02,.15,.03),(.2,.33,.02),.034,skin,.025,4)


def hull(q,plan,lines,floor,deck,rake=lambda u,w: 0.):
    """Bow at +u. plan lists (u, half beam), lines run up from the keel as (share of the beam, height, strake above)."""
    lines=[(k,z if callable(z) else (lambda u,z=z: z),m) for k,z,m in lines]
    rows=[[[(u+rake(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lines]
    for i,(a,b,(_,_,m)) in enumerate(zip(rows,rows[1:],lines)):
        q.strip([a[0],b[0]],m)
        q.strip([b[1],a[1]],m)
        if i==len(lines)-2:
            # The inside of the transom stands a plank's breadth ahead of its face.
            q.face([(u+.06,v,w) for u,v,w in (a[1][0],b[1][0],b[0][0],a[0][0])][::-1],m)
            continue
        q.face([a[0][0],b[0][0],b[1][0],a[1][0]],m)
        q.face([a[1][-1],b[1][-1],b[0][-1],a[0][-1]],m)
    k=lines[-1][0]
    q.strip([[(u+rake(u,floor),s*k*b,floor) for u,b in plan] for s in (-1,1)],deck)


class Foam:
    """Thin slivers and ragged patches. Those that touch lie at heights of their own, just above the ripples."""
    def __init__(self):
        self.b,self.laid=city_parts(),[]

    def add(self,x,d,l,w,a,tone,ragged=False):
        taken={h for u,v,r,h in self.laid if hypot(x-u,d-v)<l+r}
        level=next(h for h in range(99) if h not in taken)
        self.laid.append((x,d,l,level))
        c,s,z=cos(a),sin(a),.052+.0046*level
        rim=[(cos(t*pi/4)*near.uniform(.55,1.),sin(t*pi/4)*near.uniform(.5,1.)) for t in range(8)] if ragged else ((-1,0),(0,-1),(1,0),(0,1))
        self.b.face([(x+l*u*c-w*v*s,d+l*u*s+w*v*c,z) for u,v in rim],('Foam white','Foam pale','Foam thin')[min(2,int(3*tone))])

    def draw(self,name):
        foam=self.b.draw(name,0,0,0)
        foam.visible_shadow=foam.visible_glossy=False


def wash(name,x,d,turn,L,B,n=60,k=1.,bow=1.):
    """Broken water at the stem, two waves that open out and a churned trail that thins out astern."""
    r,f=Random(round(100*L+n)),Foam()
    def sliver(u,v,t,l,w,a):
        f.add(*move(x,d,turn,u,v),l,w,turn+a,t)
    for s in (-1,1):
        for i in range(n):
            t=(i+.8*r.random())/n
            e=(1-.45*t)*r.uniform(.7,1.3)*k
            sliver((.47-1.9*t)*L,s*B*(.24+1.6*t**.85)*bow+r.uniform(-.14,.14)*t*B,1.1*t,.62*e,(.05+.03*t)*e,pi-s*atan2(1.6*B*bow,1.9*L))
    for i in range(round(1.8*n)):
        t=r.random()**1.5
        e=(1-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*L-1.25*L*t,B*r.uniform(-.36,.36)*(1+.6*t),t*r.uniform(.6,1.25),.56*e,.075*e,r.uniform(-.1,.1))
    f.draw(name)


def cloth(name,x,d,z,l,h,turn,paint,n=6):
    """A flag with its hoist at (x, d) and its top at z, blown out along turn."""
    b,c,s=city_parts(),cos(turn),sin(turn)
    def at(i,j):
        t=i/n
        fold=.075*l*t*sin(6.6*t+.8*j/n)
        return x+c*l*t-s*fold,d+s*l*t+c*fold,z-h*j/n-.12*l*t*t
    for i in range(n):
        for j in range(n):
            b.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],paint(i,j))
    b.draw(name,0,0,0)['breeze']=1.


def bulbs(q,a,b,sag,n):
    """Bulbs on a wire between two poles."""
    a,b=Vector(a),Vector(b)
    at=lambda t: a.lerp(b,t)-up*4*sag*t*(1-t)
    q.pipe([at(i/6) for i in range(7)],.012,'Cast iron',3)
    for i in range(n):
        p=at((i+.5)/n)-up*.045
        q.add([p+up*.05,p-up*.05,*(p+Vector((.045*cos(t*pi/2),.045*sin(t*pi/2),0)) for t in range(4))],
              [(0,2+t,2+(t+1)%4) for t in range(4)]+[(1,2+(t+1)%4,2+t) for t in range(4)],'opal')


def life_ring(q,u,v,w,turn=0.):
    """A ring that hangs upright, seen along the v axis of its frame."""
    f=Afloat(q,u,v,w,turn)
    for i in range(8):
        a,c=i*pi/4,(i+1)*pi/4
        f.strip([[(R*cos(t),y,R*sin(t)) for t in (a,c)] for R,y in ((.1,-.02),(.15,-.05),(.2,-.02),(.15,.03))],
                'fff8ec' if i%2 else 'c93f30')


def parasol(q,u,v,w,r,h,colours):
    q.vertical(u,v,w-.1,w+h,.026,'Teak',n=5)
    for i in range(8):
        a,c=i*pi/4+.2,(i+1)*pi/4+.2
        e,f=((u+r*cos(t),v+r*sin(t)) for t in (a,c))
        m=colours[i%2]
        q.face([(*e,w+.8*h),(*f,w+.8*h),(u,v,w+1.03*h)],m)
        q.face([(*e,w+.71*h),(*f,w+.71*h),(*f,w+.8*h),(*e,w+.8*h)],m)


def towel(q,u,v,w,turn,tones,l=1.24,b=.5):
    f=Afloat(q,u,v,w,turn)
    n=len(tones)
    for i,m in enumerate(tones):
        f.block(l*((i+.5)/n-.5),0,.012,l/n,b,.03,m)


def deck_chair(q,u,v,w,turn,tones,guest=None):
    """Striped canvas on a folding frame, facing +u."""
    f=Afloat(q,u,v,w,turn)
    path=[(.46,.3),(.12,.17),(-.16,.26),(-.52,.78)]
    for i,m in enumerate(tones):
        a,b=(-.24+.48*j/len(tones) for j in (i,i+1))
        f.strip([[(x,y,z) for y in (b,a)] for x,z in path[::-1]],m)
    for s in (-1,1):
        f.tube((.5,s*.26,.31),(-.42,s*.26,.01),.022,'Teak',n=4)
        f.tube((-.54,s*.26,.8),(.3,s*.26,.01),.022,'Teak',n=4)
    if guest:
        g=Afloat(f,-.12,0,.27,0,.92,pitch=.62)
        skin=near.choice(tans)
        g.upright([(.02,0,0,.085,.105),(.02,0,.14,.078,.1),(.02,0,.36,.076,.125),(.01,0,.43,.034,.05)],guest)
        g.upright([(.03,0,.43,.05,.05),(.035,0,.52,.056,.052),(.03,0,.6,.03,.03)],skin)
        g.upright([(.005,0,.49,.058,.06),(.01,0,.58,.058,.056),(.01,0,.63,.026,.026)],near.choice(hairs))
        for s in (-1,1):
            f.tube((-.02,s*.07,.27),(.26,s*.08,.36),.05,skin,.042,5)
            f.tube((.26,s*.08,.36),(.55,s*.08,.3),.04,skin,.03,5)
            f.tube((-.33,s*.16,.55),(-.06,s*.2,.36),.03,skin,.024,4)


def agave(q,u,v,w,r):
    """A rosette of stiff, folded blades."""
    for i in range(17):
        a=i*2.399+near.uniform(-.2,.2)
        t=(i+.5)/17
        out,lift=r*(1-.62*t),r*(.22+.85*t)
        c,s=cos(a),sin(a)
        b=.11*r
        at=lambda k,z,side=0.: (u+k*out*c-side*b*s,v+k*out*s+side*b*c,w+z*lift)
        for m,j in (('Agave',1),('Sage green' if i%3==0 else 'Agave',-1)):
            edge=[at(.05,.02,.8*j),at(.55,.72,j)]
            fold=[at(.08,-.06),at(.58,.6)]
            tip=at(1.,1.)
            f=[edge[0],fold[0],fold[1],edge[1]] if j>0 else [fold[0],edge[0],edge[1],fold[1]]
            q.face(f,m)
            q.face([edge[1],fold[1],tip] if j>0 else [fold[1],edge[1],tip],m)


bed=.27
near_beds=('slate','shale','crest','slate','shale','marl','slate','shale','slate','marl')


def boulder(p,x,d,w,L,top,a,z=-.13,ledge=False):
    """One jointed block, w and L being half its length and breadth, cut along bedding planes that run through the whole
    shore and dip to the right. Hard pale beds stand proud of the shale. A ledge is broad and fairly level."""
    plan=[]
    for s,t in ((1,1),(-1,1),(-1,-1),(1,-1)):
        u,v=s*w*near.uniform(.86,1.1),t*L*near.uniform(.86,1.1)
        corner=[(u,v-t*L*near.uniform(.22,.66)),(u-s*w*near.uniform(.2,.62),v)] if near.random()<.66 else [(u,v)]
        plan.extend(corner if s*t>0 else corner[::-1])
    k=round((top+.19*x-.1*d)/bed)
    gx,gd=ledge_fall if ledge else (-.19+near.uniform(-.05,.05),.1+near.uniform(-.05,.05))
    if not ledge:
        top=k*bed-.19*x+.1*d+near.uniform(-.06,.06)
    tide=z<.05
    rows=[]
    def ring(scale,wobble,height):
        row=[]
        for i,((u,v),e) in enumerate(zip(plan,wobble)):
            X,D=move(x,d,a,u*scale*e,v*scale*e)
            Z=height(X,D)
            row.append((X,D,max(Z,rows[-1][i][2]+.005) if rows else Z))
        rows.append(row)
    def course(m):
        A,B=rows[-2:]
        for i in range(len(plan)):
            j=(i+1)%len(plan)
            q=[Vector(v) for v in (A[i],A[j],B[j],B[i])]
            bend=[(q[(e+1)%4]-q[e]).cross(q[(e+2)%4]-q[e]).dot((q[(e+2)%4]-q[e]).cross(q[(e+3)%4]-q[e])) for e in (0,1)]
            if bend[0]>0: p.face(q,m)
            else:
                # A folded side goes in as two triangles.
                e=0 if bend[0]>bend[1] else 1
                p.add(q,[(e,e+1,e+2),(e,e+2,(e+3)%4)],m)
    even=[1.]*len(plan)
    ring(.96,even,lambda X,D: z)
    if tide:
        ring(1.02,even,lambda X,D: .1+.024*sin(3.1*X+.9*D))
        course('Punta • near foot')
        feet.append([(X,D) for X,D,_ in rows[1]])
    count=max(1,int((top-(.14 if tide else z))/bed+.5))
    for j in range(count-1,-1,-1):
        kind=near_beds[(k-j)%len(near_beds)]
        m='Punta • near '+kind
        scale={'shale':.93,'crest':1.05}.get(kind,1.)*(1-.035*(count-1-j))
        wobble=[near.uniform(.95,1.05) for _ in plan]
        chip=near.randrange(len(plan)) if j==0 and not ledge else -1
        plane=lambda j: lambda X,D: top-j*bed+gx*(X-x)+gd*(D-d)
        ring(scale,wobble,plane(j+1))
        course(below if j<count-1 else m)
        ring(scale*.985,wobble,plane(j))
        if chip>=0:
            X,D,Z=rows[-1][chip]
            rows[-1][chip]=X,D,max(rows[-2][chip][2]+.005,Z-near.uniform(.05,.19))
        course(m)
        below=m
    p.face(rows[-1],m)


ledge_fall=-.06,.12
feet=[]
half=lambda d: 18.7+.1385*(d+118.5)     # from the middle to the side of the full frame, at the water


class Outcrop:
    """Slate along a waterline and in rows behind it, as far as a corner outside the picture.
    level(x, d, metres from the water) gives the height to fill up to, cap(x, d, reach) what a stair or a terrace leaves,
    less than nothing where no stone may lie."""
    def __init__(self,waterside,corner,level,ledges,turn,cap):
        self.p,self.shore,self.ring,self.ledges=city_parts(),waterside,waterside+[corner],ledges
        feet.clear()
        turned=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(self.ring,self.ring[1:]+self.ring[:1]))
        self.side=1 if turned>0 else -1
        for x,d,w,L,top,a in ledges.values():
            boulder(self.p,x,d,w,L,top,a,max(-.13,top-1.2),True)
        def room(x,d,r):
            # What lies in front of a ledge or beside it stays lower.
            low=cap(x,d,r)
            for X,D,w,L,top,_ in ledges.values():
                if abs(x-X)<w+.8*r and -L-.8*r<d-D<.5*L: low=min(low,top-.22)
            return low
        taken=lambda x,d,r: any(((x-X)/(w+r))**2+((d-D)/(L+r))**2<1 for X,D,w,L,_,_ in ledges.values())
        for x,d,nx,nd,a in self.edge(lambda: near.uniform(1.3,2.2)):
            w,L=near.uniform(.85,1.6),near.uniform(.7,1.15)
            X,D=x+nx*L*.8,d+nd*L*.8
            if taken(X,D,-.35) or cap(X,D,L)<0: continue
            boulder(self.p,X,D,w,L,max(.3,min(room(X,D,L),level(X,D,L)+near.uniform(-.2,.2))),a+near.uniform(-.25,.25))
            if near.random()<.6 and cap(x-nx*.5,d-nd*.5,.4)>0:
                k=near.uniform(.26,.62)
                e=near.uniform(.1,.95)
                boulder(self.p,x-nx*e,d-nd*e,k*1.3,k,near.uniform(.16,.5),a+near.uniform(-.7,.7))
        d=-111.5
        while d<-58:
            x=-35.+near.uniform(0,2)
            while x<35:
                X,D=x+near.uniform(-.6,.6),d+near.uniform(-.7,.7)
                x+=near.uniform(2.1,2.8)
                e=self.inland(X,D)
                if e<1.5 or not -half(D)-2.2<X<half(D)+5.5 or taken(X,D,.1) or cap(X,D,1.2)<0: continue
                w,L=near.uniform(1.25,2.1),near.uniform(1.05,1.6)
                top=max(.3,min(room(X,D,1.4),level(X,D,e)+near.uniform(-.26,.3)))
                boulder(self.p,X,D,w,L,top,turn+near.uniform(-.3,.3),max(-.13,top-near.uniform(.8,1.3)))
            d+=2.45
        self.settle()
        for _ in range(420):
            # Broken slabs lie about on the beds.
            x,d=near.uniform(-half(-60)-2,half(-60)+5),near.uniform(-106,-60)
            z=self.top(x,d)
            if self.inland(x,d)<.8 or z<.25 or cap(x,d,.5)<9 or taken(x,d,-.1) or abs(x)>half(d)+3: continue
            r=near.uniform(.22,.62)
            boulder(self.p,x,d,1.4*r,.9*r,z+near.uniform(.09,.2),near.uniform(-.8,.8),z-.14,True)
        self.settle()
        self.feet=[*feet]

    def settle(self):
        self.tree=BVHTree.FromPolygons([tuple(v) for v in self.p.vs],self.p.fs)

    def edge(self,step):
        """Points along the water with the direction inland and the bearing of the shore."""
        for (x,d),(X,D) in zip(self.shore,self.shore[1:]):
            l=hypot(X-x,D-d)
            s=near.uniform(0,.8)
            while s<l:
                t=s/l
                yield x+(X-x)*t,d+(D-d)*t,-self.side*(D-d)/l,self.side*(X-x)/l,atan2(D-d,X-x)
                s+=step()

    def inland(self,x,d):
        """Metres from the water, negative outside."""
        away,odd=99.,False
        for i,((a,b),(A,B)) in enumerate(zip(self.ring,self.ring[1:]+self.ring[:1])):
            if (b>d)!=(B>d) and x<a+(d-b)*(A-a)/(B-b):
                odd=not odd
            if i<len(self.shore)-1:
                t=max(0.,min(1.,((x-a)*(A-a)+(d-b)*(B-b))/((A-a)**2+(B-b)**2)))
                away=min(away,hypot(x-a-t*(A-a),d-b-t*(B-b)))
        return away if odd else -away

    def top(self,x,d):
        hit=self.tree.ray_cast(Vector((x,d,30)),Vector((0,0,-1)))[0]
        return hit.z if hit else 0.

    def ledge(self,q,name,u=0.,v=0.):
        """Axes on a sloping ledge, right and inland from its middle."""
        x,d,_,_,z,_=self.ledges[name]
        gx,gd=ledge_fall
        return Afloat(q,x+u,d+v,z+gx*u+gd*v,heel=atan2(gd,1),pitch=atan2(gx,1))

    def foam(self,name):
        """A ragged white hem round every stone that stands in the open water and paler patches beyond it."""
        b,level=city_parts(),0
        for foot in self.feet:
            x,d=(sum(p[i] for p in foot)/len(foot) for i in (0,1))
            if self.inland(x,d)>1.9 or abs(x)>half(d)+5: continue
            rim=[]
            for (a,c),(A,C) in zip(foot,foot[1:]+foot[:1]):
                n=max(1,round(hypot(A-a,C-c)/.42))
                rim.extend((a+(A-a)*i/n,c+(C-c)*i/n) for i in range(n))
            for m,least,most,share,z in (('Foam pale',.08,.55,.6,.05),('Foam white',.02,.24,.6,.05155)):
                reach=[near.uniform(least,most) for _ in rim]
                level=(level+1)%23
                for i,(u,v) in enumerate(rim):
                    if near.random()>share: continue
                    j=(i+1)%len(rim)
                    q=[]
                    for (X,D),k in ((rim[i],-.05),(rim[i],reach[i]),(rim[j],reach[j]),(rim[j],-.05)):
                        l=hypot(X-x,D-d)
                        q.append((X+(X-x)/l*k,D+(D-d)/l*k,z+.0031*level))
                    if any(self.top(X,D)<.02 for X,D,_ in q[1:3]):
                        b.face(q,m)
        f=Foam()
        for x,d,nx,nd,a in self.edge(lambda: near.uniform(.1,.7)):
            e=near.uniform(0,2.2)
            X,D=x-nx*e,d-nd*e
            if self.top(X,D)>.02 or abs(X)>half(D)+5: continue
            f.add(X,D,near.uniform(.08,.34),near.uniform(.05,.16),a+near.uniform(-.4,.4),min(.99,.25+.36*e+near.uniform(0,.2)),True)
        hem=b.draw(name,0,0,0)
        hem.visible_shadow=hem.visible_glossy=False
        f.draw(name)


    def draw(self,name):
        """Leave out what is seen neither from the camera on its way through the tabs nor by the sun."""
        eyes=[Vector(v) for v in ((-2.6,-245,44.5),(-2.6,-245,53),(11,-244.7,45),(11,-244.7,55.5),(4,-245,49),
                                  (2300,-966,759),(1400,-1640,2440),(-2300,-920,690))]
        vs,out=[Vector(v) for v in self.p.vs],city_parts()
        tones=list(self.p.slots)
        for f,i in zip(self.p.fs,self.p.ids):
            pts=[vs[j] for j in f]
            c=sum(pts,Vector())/len(pts)
            n=sum(((a-c).cross(b-c) for a,b in zip(pts,pts[1:]+pts[:1])),Vector())
            if n.length<1e-7: continue
            n.normalize()
            spots=[c]+[c+(a.lerp(b,t)-c)*k for k in (.96,.7,.35) for a,b in zip(pts,pts[1:]+pts[:1]) for t in (0,.25,.5,.75)]
            if any((e-c).dot(n)>0 and any(self.tree.ray_cast(s+n*.004,(e-s).normalized())[0] is None for s in spots) for e in eyes):
                out.add(pts,[tuple(range(len(pts)))],tones[i])
        out.draw(name,0,0,0)


def lantern(name,p,power,size,tint='ffb66a',**share):
    """A lamp of the evening. Shares of its power replace those of the street lamps."""
    light=lamp(name,p,power,size,tint)
    for frame,phase in moments:
        if phase in share:
            key(light.data,'energy',power*share[phase],frame)


# The left rocks: a stair, a terrace with deck chairs, and a point with a ladder.
deck_place,deck_turn=(-16.4,-81.2),-.1
stair=(-24.7,-79.35,3.35),(-19.72,-80.25,1.5)
ladder_place=(-8.35,-88.7)


def left_level(x,d,e):
    west=ease((-x-15.5)/8.5)
    return .58+.44*ease(e/2.4)+west*(.45+1.95*ease((d+84)/7))*ease(e/3.2)+.55*ease((-d-96)/9)


def left_cap(x,d,r):
    c,s=cos(deck_turn),sin(deck_turn)
    u,v=c*(x-deck_place[0])+s*(d-deck_place[1]),c*(d-deck_place[1])-s*(x-deck_place[0])
    if abs(u)<3.35+.9*r and -1.75-.9*r<v<1.75+.9*r: return 1.02
    (a,b,z),(A,B,Z)=stair
    t=((x-a)*(A-a)+(d-b)*(B-b))/((A-a)**2+(B-b)**2)
    off=(d-b-t*(B-b))
    if -.1<t<1.1 and abs(off)<.62+.9*r: return z+(Z-z)*t-.62
    if hypot(x-ladder_place[0],d-ladder_place[1])<.75+.6*r: return -1.
    if hypot(x-ladder_place[0],d-ladder_place[1])<1.6+r: return .66
    return 9.


left=Outcrop([(-36,-57),(-30,-61),(-26.6,-64.2),(-23.6,-68.4),(-20.4,-71.6),(-17.2,-74.6),(-13.2,-77.3),(-9.6,-79.2),(-6.6,-81.2),
              (-4.6,-84.2),(-5.4,-87.4),(-8.6,-89.2),(-12.2,-90.6),(-14.4,-93.6),(-14.2,-98.2),(-16.2,-103.4),(-15.4,-114)],(-36,-114),left_level,
             {'point':(-7.,-83.7,1.8,1.5,.98,-.2),'middle':(-10.9,-83.,1.8,1.5,1.12,.1),'front':(-12.4,-87.6,1.8,1.2,.86,-.15),
              'lower':(-17.4,-87.2,2.2,1.4,1.05,.1),'corner':(-18.4,-94.4,2.1,1.6,1.4,-.1)},-.32,left_cap)
right=Outcrop([(38,-66),(31.5,-70.5),(27.2,-74.6),(24.2,-79.2),(20.8,-82.6),(17.6,-85.3),(14.9,-88.2),(13.6,-91.4),(15.2,-94.6),
               (18.2,-96.4),(19.6,-100.2),(18.4,-105.6),(19.4,-114)],(38,-114),
              lambda x,d,e: .56+.46*ease(e/2.4)+1.35*ease((x-18.5)/8)*ease(e/3.)+.4*ease((-d-97)/8),
              {'point':(15.9,-90.7,1.7,1.4,.88,.1),'flat':(19.7,-88.2,2.1,1.5,1.2,.2),'seat':(19.,-93.4,1.8,1.3,1.1,-.1),
               'high':(23.7,-91.2,2.1,1.6,1.95,.1),'back':(24.9,-82.2,1.9,1.5,1.65,.2)},.35,lambda x,d,r: 9.)
for rocks in (left,right):
    rocks.draw('Riviera • near rocks')
    rocks.foam('Riviera • foam at the rocks')


def bathing_terrace():
    b=city_parts()
    q=Afloat(b,*deck_place,0,deck_turn)
    w,l,z=3.3,1.7,1.5
    rim=[(-w,-l),(w,-l),(w,l),(-w,l)]
    q.strip([[(*c,h) for c in rim] for h in (0,z-.14)],'Bathing wall',True)
    edge=[(1.02*u,1.035*v) for u,v in rim]
    q.strip([[(*c,h) for c in edge] for h in (z-.14,z)],'Bathing kerb',True)
    q.face([(*c,z-.14) for c in edge[::-1]],'Bathing kerb')
    inner=[(.965*u,.93*v) for u,v in rim]
    for i in range(4):
        j=(i+1)%4
        q.face([(*edge[i],z),(*edge[j],z),(*inner[j],z),(*inner[i],z)],'Bathing kerb')
    for i in range(2):
        u,U=(inner[0][0]+(inner[1][0]-inner[0][0])*t for t in (i/2,(i+1)/2))
        q.face([(u,inner[0][1],z),(U,inner[0][1],z),(U,inner[2][1],z),(u,inner[2][1],z)],'Bathing flags')
    for u in (-3.05,3.05):
        lamp_post(q,u,1.47,z,2.05,1.05)
    bulbs(q,(-3.05,1.47,z+1.9),(3.05,1.47,z+1.9),.36,13)
    parasol(q,-1.75,.35,z,.98,1.78,('c93f30','Linen'))
    parasol(q,1.35,.55,z,.94,1.7,('2f6397','Linen'))
    for u,v,a,tones,guest in ((-2.45,-.55,-.8,('c93f30','fff8ec','c93f30','fff8ec','c93f30'),'1f3247'),(-1.25,-.45,-.95,('2f6397','fff8ec','2f6397','fff8ec','2f6397'),None),
                              (.62,-.3,-.7,('e4ab3a','fff8ec','e4ab3a','fff8ec','e4ab3a'),'d8577d'),(1.85,-.42,-.85,('3f7e6c','fff8ec','3f7e6c','fff8ec','3f7e6c'),None)):
        deck_chair(q,u,v,z,a,tones,guest)
    for u,a in ((-.35,-pi/2),(-.02,-pi/2-.2),(2.9,-.9)):
        figure(q,u if u<2 else 3.24,-1.55 if u<2 else -.6,z,a,True,suit=near.choice(suits))
    figure(q,2.55,.6,z,-.4,suit='23558c')
    figure(q,2.85,.95,z,-1.4,coat='fff8ec',hat='e9d3a4')
    figure(q,-.35,1.1,z,-1.9,coat='c93f30',legs='f5efe0')
    q.block(-1.78,-.05,z+.2,.34,.34,.4,'Creel')
    life_ring(q,-3.05,1.4,z+1.05)
    q.vertical(3.05,-1.4,z,z+3.5,.032,'Reef white',.022,n=6)
    x,d,_=q.where(3.05,-1.4)
    b.draw('Riviera • bathing terrace',0,0,0)
    cloth('Riviera • flag of Genoa',x,d,z+3.44,1.12,.76,radians(152),lambda i,j: 'cf2430' if i==3 or j==3 else 'fff8ec',7)
    # The stair comes down from the road beyond the left edge.
    b=city_parts()
    (x,d,z),(X,D,Z)=stair
    L,n,w=hypot(X-x,D-d),10,.56
    q=Afloat(b,x,d,0,atan2(D-d,X-x))
    for i in range(n):
        u,U,h=L*i/n,L*(i+1)/n,z+(Z-z)*i/n
        low=h+(Z-z)/n
        q.face([(u,-w,.2),(U,-w,.2),(U,-w,h-.05),(u,-w,h-.05)],'Bathing wall')
        q.face([(U,-w,low),(U,w,low),(U,w,h-.05),(U,-w,h-.05)],'Bathing wall')
        q.block((u+U)/2+.01,0,h-.026,L/n+.045,2*w+.07,.052,'Bathing kerb')
    for s in (-1,1):
        fence(q,.02,s*(w-.07),z-.02,L-.05,s*(w-.07),Z+.14,.6,'Blue railing')
    slab(b,[(-29.,-80.2),(-24.74,-79.95),(-24.6,-78.65),(-29.,-78.4)],.4,2.95,'Bathing wall')
    lamp_post(b,-24.2,-78.45,2.9,2.1,1.05)
    b.draw('Riviera • stair to the terrace',0,0,0)
    # A small landing with the ladder on the point.
    b=city_parts()
    q=Afloat(b,*ladder_place,0,.5)
    q.block(0,0,.36,2.3,1.3,1.,'Bathing wall')
    q.block(0,0,.91,2.4,1.4,.1,'Bathing kerb')
    for s in (-1,1):
        q.pipe([(.5+.2*s,-.35,.94),(.5+.2*s,-.38,1.62),(.5+.2*s,-.62,1.76),(.5+.2*s,-.8,1.55),(.5+.2*s,-.8,-.3)],.028,'Ladder steel',5)
    for i in range(6):
        q.tube((.3,-.8,.02+.2*i),(.7,-.8,.02+.2*i),.02,'Ladder steel',n=4)
    figure(q,-.35,-.2,.96,-1.3,suit='c93f30')
    figure(q,-.95,-.55,.96,-pi/2+.2,True,suit='2f8f86')
    b.draw('Riviera • landing with a ladder',0,0,0)


def bathers():
    b=city_parts()
    q=left.ledge(b,'point')
    towel(q,-.75,-.25,0,.12,('c93f30','fff8ec','c93f30','fff8ec','c93f30'))
    sunbather(q,-.72,-.25,.03,.12,'23558c')
    towel(q,.55,.28,0,-.35,('23558c','2f8f86','23558c'))
    sunbather(q,.55,.28,.03,-.35,'d8577d',False)
    q=left.ledge(b,'middle')
    towel(q,-.35,-.1,0,.25,('e4ab3a','f08a3c','e4ab3a','f08a3c'))
    figure(q,-.45,-.1,.03,-.7,True,suit='1f3247')
    q=left.ledge(b,'front')
    towel(q,.1,0,0,.05,('fff8ec','2f6397','fff8ec'))
    sunbather(q,.08,0,.03,.05,'e4ab3a')
    q=left.ledge(b,'lower')
    towel(q,.5,.1,0,-.15,('2f8f86','fff8ec','2f8f86','fff8ec'))
    sunbather(q,.5,.1,.03,-.15,'c93f30',False)
    figure(q,-.85,.2,0,-1.1,True,suit='d8577d')
    q=left.ledge(b,'corner')
    towel(q,.2,-.1,0,.2,('c93f30','e4ab3a','c93f30'))
    figure(q,.05,-.1,.03,-1.2,True,suit='23558c')
    for o,x,d,a,suit in ((left,-5.6,-84.8,.7,'e4ab3a'),(left,-10.1,-82.4,.9,'c93f30'),(right,18.35,-87.75,2.4,'23558c')):
        figure(b,x,d,o.top(x,d),a,suit=suit)
    q=right.ledge(b,'flat')
    parasol(q,-.55,.3,0,.98,1.8,('e4ab3a','Linen'))
    towel(q,-.75,-.3,0,.1,('fff8ec','c93f30','fff8ec'))
    sunbather(q,-.75,-.3,.03,.1,'2f8f86')
    towel(q,.75,-.1,0,-.2,('2f6397','fff8ec','2f6397','fff8ec'))
    figure(q,.6,-.1,.03,-2.2,True,suit='c93f30')
    q=right.ledge(b,'seat')
    figure(q,-.6,-.4,0,-2.,True,suit='f08a3c')
    figure(q,-.15,-.45,0,-1.7,True,suit='1f3247')
    q=right.ledge(b,'high')
    towel(q,0,0,0,.1,('d8577d','fff8ec','d8577d','fff8ec'))
    sunbather(q,0,0,.03,.1,'1f3247')
    # An angler on the right point.
    x,d=14.95,-91.3
    z=right.top(x,d)
    f,_=figure(b,x,d,z,2.55,h=.97,coat='2f6397',legs='c9b48c',hat='e9d3a4',arms=False)
    for s in (-1,1):
        f.tube((0,s*.12,.79),(.27,s*.03,.62),.032,'2f6397',.025,4)
    f.pipe([(-.25,0,.42),(.3,0,.66),(1.6,0,1.45),(2.9,0,2.05),(4.,0,2.3)],.016,'Creel',4)
    creel(b,x+.62,d+.3,right.top(x+.62,d+.3)-.02,.17)
    for o,x,d,r in ((left,-21.,-76.4,.62),(left,-23.3,-83.2,.7),(left,-20.4,-90.6,.66),(left,-16.9,-96.6,.6),(left,-12.4,-78.9,.46),(left,-20.2,-98.6,.74),
                    (right,22.2,-85.4,.6),(right,21.6,-94.8,.66),(right,26.2,-88.2,.8),(right,22.4,-99.2,.72),(right,20.8,-91.2,.5)):
        agave(b,x,d,o.top(x,d)-.04,r)
    b.draw('Riviera • bathers',0,0,0)


def gunwale(t,s,k):
    """A point on the rail of a gozzo in its own axes, t from -1 at the stern to 1 at the bow."""
    return 2.343*t*k,s*.834*k*(1-t*t)**.693*(1-.051*t),(.487+.181*t*t+.059*t)*k


def oars_inside(q,k):
    for s in (-1,1):
        q.tube((-1.75*k,s*.17*k,.41*k),(1.5*k,s*.27*k,.47*k),.02,'Hemp',n=4)
        q.block(1.62*k,s*.27*k,.475*k,.5*k,.12*k,.02,'Reef white')


def net_heap(q,u,v,w,a,b,h,corks=9,m='Fishing net'):
    """A net thrown down in folds, with its corks."""
    n=11
    rings=[[(u+a*r*near.uniform(.85,1.1)*cos(2*pi*i/n),v+b*r*near.uniform(.85,1.1)*sin(2*pi*i/n),w+h*(t+near.uniform(-.08,.08)*(0<t<1)))
            for i in range(n)] for t,r in ((-.1,1.),(.36,.95),(.7,.72),(.95,.36),(1.,.08))]
    q.loft(rings,m)
    for i in range(corks):
        c=i*2.399
        r=.35+.6*i/corks
        q.upright([(u+a*r*cos(c),v+b*r*sin(c),w+h*(1.12-r*r*.8)+z,e,e) for z,e in ((-.07,.03),(0,.075),(.07,.03))],
                  'Marine gold' if i%3 else 'Port red',5)


def tarpaulin(q,k,tone,t0=-.8,t1=.62):
    """Canvas laced over a boat that is not going out."""
    n=7
    rows=[]
    for i in range(n+1):
        t=t0+(t1-t0)*i/n
        u,v,w=gunwale(t,1,k)
        rows.append([(u,s*(e*v+o*k),w+h*k) for s,e,o,h in ((1,1,.075,-.08),(1,1,.066,.056),(1,.42,0,.17),(1,0,0,.22),
                                                             (-1,.42,0,.17),(-1,1,.066,.056),(-1,1,.075,-.08))])
    q.strip(rows,tone)
    for i in (0,-1):
        r=rows[i]
        q.face(r if i==0 else r[::-1],tone)


def gozzi():
    """Four at their buoys and one on its way home, rowed standing up and looking ahead."""
    b=city_parts()
    x,d,a,l=17.5,-53.4,radians(205),4.1
    gozzo(x,d,a,l,'Port red','Reef white',band='Port red')
    q,k=Afloat(b,x,d,0,a),l/4.66
    oars_inside(q,k)
    net_heap(q,-1.15*k,0,.12,.52,.46,.36,7)
    creel(q,.55*k,.2,.3*k,.17)
    x,d,a,l=22.4,-61.2,radians(18),4.3
    gozzo(x,d,a,l,'Sage green','Marine gold',band='Sage green')
    q,k=Afloat(b,x,d,0,a),l/4.66
    tarpaulin(q,k,'Linen',-.86,.12)
    creel(q,1.*k,-.12,.3*k,.2)
    oars_inside(q,k)
    x,d,a,l=26.,-47.8,radians(162),4.1
    gozzo(x,d,a,l,'Azure','Reef white',band='Azure')
    tarpaulin(Afloat(b,x,d,0,a),l/4.66,'Tarpaulin')
    # The nearest one has gone out for squid, with a lantern on its stern.
    x,d,a,l=3.4,-84.2,radians(196),4.45
    gozzo(x,d,a,l,'Reef white','Racing blue')
    q,k=Afloat(b,x,d,0,a),l/4.66
    f,skin=figure(q,.0,0,.36*k,pi/2+.5,True,h=.97,coat='fbf6ea',legs='35425f',hat='e4ab3a',arms=False)
    for s in (-1,1):
        f.tube((0,s*.12,.37),(.27,s*.03,.24),.032,skin,.025,4)
    f.pipe([(-.05,0,.12),(.35,0,.27),(1.3,0,.72),(2.3,0,1.02)],.015,'Creel',4)
    net_heap(q,1.12*k,0,.14,.45,.4,.3,6,'Net knots')
    creel(q,-.8*k,.3,.33*k,.18)
    creel(q,-.95*k,-.22,.33*k,.16)
    q.vertical(-1.9*k,0,.5*k,1.42,.022,'Cast iron',n=5)
    lathe(q,-1.9*k,0,[(1.42,.05),(1.44,.085),(1.62,.095),(1.64,.06)],'Night catch',7)
    lathe(q,-1.9*k,0,[(1.63,.12),(1.7,.05),(1.76,.02)],'Cast iron',7)
    lantern('Riviera • lantern',xyz(*q.where(-1.9*k,0,1.95)),7,.2,evening=.35,dusk=1.2,night=1.5)
    x,d,a,l=-4.1,-70.6,radians(38),4.5
    gozzo(x,d,a,l,'Racing blue','Marine gold',moored=False,band='Racing blue')
    q,k=Afloat(b,x,d,0,a),l/4.66
    f,skin=figure(q,-.42*k,0,.13,0,h=1.,coat='fff1dc',legs='35425f',hat='c93f30',arms=False)
    for s in (-1,1):
        hand=(.3*k,s*.2,.93)
        q.tube((-.42*k,s*.12,.92),hand,.034,skin,.026,4)
        pin=gunwale(.24,s,k)
        out=Vector(pin)+Vector((0,0,.07))-Vector(hand)
        blade=Vector(hand)+out*((hand[2]+.02)/-out.z)
        q.tube(Vector(hand)-out*.12,blade,.019,'Hemp',n=4)
        side=Vector((.1,0,.03))
        q.face([blade-side-out*.42,blade+side-out*.42,blade+side*1.25,blade-side*1.25][::s],'Reef white')
    figure(q,-1.62*k,0,.36*k,0,True,coat='d8577d',hat='e9d3a4')
    net_heap(q,1.05*k,0,.14,.5,.42,.32,6)
    b.draw('Riviera • gear in the gozzi',0,0,0)
    wash('Riviera • wash of the gozzo',x,d,a,l,1.4,20,.55,.8)


def night_boat(q):
    """A boat of some eight metres for the anchovies: nets on the after deck, the great lamp over the stern."""
    sheer=lambda u: .86+.62*max(0.,(u+.3)/4.4)**2+.1*max(0.,(-u-1.4)/2.8)**2
    rake=lambda u,w: .5*max(0.,(u-1.6)/2.5)**2*max(0.,w)-.16*max(0.,(-u-3.4)/.8)*w
    plan=[(-4.2,.86),(-3.7,1.08),(-2.4,1.3),(-.8,1.36),(.8,1.3),(2.,1.08),(2.9,.78),(3.6,.42),(4.1,.07)]
    hull(q,plan,[(.3,-.34,'Painted keel'),(.88,.09,'Reef white'),(.965,lambda u:.6*sheer(u),'Racing blue'),(1.,lambda u:sheer(u)-.06,'Teak'),
                 (1.05,sheer,'Teak'),(.95,lambda u:sheer(u)+.03,'Reef white'),(.91,.44,'')],.44,'Pine deck',rake)
    fore=[(u+rake(u,sheer(u)),.93*b,sheer(u)-.04) for u,b in [(1.45,1.2),*plan[5:]]]
    q.strip([[(u,b,z),(u,-b,z)] for u,b,z in fore],'Pine deck')
    u,b,z=fore[0]
    q.face([(u,b,.44),(u,-b,.44),(u,-b,z),(u,b,z)],'Reef white')
    q.block(2.3,0,1.13,.62,.62,.16,'Reef white')
    # Wheelhouse with panes all round.
    house=lambda f,w: [(-1.25,-.72,w),(f,-.72,w),(f,.72,w),(-1.25,.72,w)]
    q.loft([house(.5,.4),house(.5,1.5)],'Reef white')
    q.strip([house(.5,1.5),house(.32,2.08)],'Wheelhouse glass',True)
    q.loft([house(.32,2.08),house(.3,2.2)],'Reef white')
    q.block(-.42,0,2.245,2.05,1.74,.09,'Racing blue')
    for s in (-1,1):
        for (u,w),(U,W) in (((.5,1.49),(.32,2.09)),((-1.25,1.49),(-1.25,2.09)),((-.42,1.49),(-.42,2.09))):
            q.tube((u,s*.725,w),(U,s*.725,W),.038,'Reef white',n=4)
    q.tube((.51,0,1.49),(.33,0,2.09),.034,'Reef white',n=4)
    q.face([(-1.262,.36,.46),(-1.262,-.2,.46),(-1.262,-.2,1.95),(-1.262,.36,1.95)],'Teak')
    life_ring(q,-.05,.77,1.13,pi)
    # Mast with its light, a derrick for the net and the stays.
    q.tube((.1,0,2.28),(.02,0,4.7),.05,'Teak',.032,6)
    q.block(.04,0,4.02,.06,.98,.05,'Teak')
    lathe(q,.02,0,[(4.7,.05),(4.74,.075),(4.86,.07),(4.92,.03)],'Lamplight',6)
    q.tube((.0,0,2.62),(-2.95,0,3.55),.04,'Teak',.028,6)
    q.pipe([(.02,0,4.5),(-2.92,0,3.55),(-2.92,0,2.5)],.012,'Hemp',3)
    q.pipe([(.03,0,4.6),(4.5,0,1.55)],.012,'Cast iron',3)
    for s in (-1,1):
        q.pipe([(.03,0,4.55),(-1.9,s*1.34,.9)],.012,'Cast iron',3)
    # The lamp for the night catch hangs clear of the stern.
    q.pipe([(-3.75,0,.5),(-3.95,0,1.75),(-4.25,0,2.25),(-4.95,0,2.42)],.042,'Cast iron',5)
    lathe(q,-4.92,0,[(1.6,.08),(1.68,.2),(1.84,.27),(1.99,.24)],'Night catch',9)
    lathe(q,-4.92,0,[(1.96,.4),(2.05,.36),(2.24,.15),(2.42,.05)],'Reef white',9)
    net_heap(q,-2.55,-.18,.42,.98,.78,.56,15)
    net_heap(q,-3.4,.42,.42,.5,.4,.36,6,'Net knots')
    for i,m in enumerate(('Fair blue','Marine gold','Fair blue')):
        q.block(-1.72+.02*i,.86-.05*i,.55+.2*i,.52,.36,.19,m)
    for u in (-2.9,-1.1,.9):
        q.tube((u,1.45,.86),(u,1.47,.3),.095,'Reef white' if u<0 else 'Port red',n=6)
        q.tube((u,1.42,.86),(u,1.3,.93),.014,'Hemp',n=3)
    figure(q,-3.45,-.35,.44,.3,coat='e4ab3a',legs='e4ab3a',h=.99)
    figure(q,-1.68,.35,.44,2.6,coat='2f6397',legs='2a3546',h=.97,hat='c93f30')
    figure(q,2.95,.1,1.12,2.9,True,coat='fff1dc',legs='35425f')
    # Moored by the bow.
    q.upright([(6.5,-.3,z,r,r) for z,r in ((-.12,.12),(.02,.27),(.2,.27),(.34,.1))],'Bather orange',9)
    a,c=Vector((4.62,0,1.32)),Vector((6.5,-.3,.34))
    q.pipe([a.lerp(c,i/5)-up*.9*(i/5)*(1-i/5) for i in range(6)],.02,'Hemp',4)


def lateen():
    """A gozzo under its lateen sail, close to the wind and heeling to port."""
    x,d,a,l,heel=-16.4,-56.8,radians(27),4.75,-.085
    ob=gozzo(x,d,a,l,'Reef white','Port red',moored=False)
    ob.rotation_euler.x=heel
    b=city_parts()
    q,k=Afloat(b,x,d,0,a,heel=heel),l/4.66
    head=(.62,.1,3.35)
    q.tube((.8*k,0,-.02),head,.052,'Teak',.036,6)
    low,peak,clew=Vector((2.62,.14,.86)),Vector((-1.3,.2,5.75)),Vector((-2.02,.62,1.2))
    q.pipe([low.lerp(peak,t/6)+Vector((0,.0,.16*sin(t*pi/6))) for t in range(7)],.036,'Teak',5)
    n,m=10,9
    def sail(i,j):
        s,t=.015+.97*i/n,j/m
        p=low.lerp(peak,s).lerp(clew,t)
        return p+Vector((0,27*(1-t)*(1-s)*(1-t)*s*t*.62+.03,.16*sin(s*pi)*(1-t)))
    for i in range(n):
        for j in range(m-1):
            q.face([sail(i,j),sail(i+1,j),sail(i+1,j+1),sail(i,j+1)],'Tan sailcloth' if i in (2,6) else 'Sailcloth')
        q.face([sail(i,m-1),sail(i+1,m-1),clew+Vector((0,.03,0))],'Tan sailcloth' if i in (2,6) else 'Sailcloth')
    q.pipe([clew,(-1.75,.35,.62)],.014,'Hemp',3)
    q.pipe([head,(-1.0,-.82,.5)],.012,'Hemp',3)
    q.pipe([head,(.2,-.86,.5)],.012,'Hemp',3)
    figure(q,-1.66,-.2,.36*k,.2,True,coat='2f6397',legs='f5efe0',hat='e9d3a4')
    figure(q,-.35,-.42,.36*k,1.2,True,coat='c93f30',legs='35425f')
    q.tube((-1.8,-.05,.72),(-2.5,0,.86),.02,'Teak',n=4)
    b.draw('Riviera • lateen rig',0,0,0)
    wash('Riviera • wash of the sailing boat',x,d,a,l,1.45,24,.6,.8)


def kayak(q,tone,shirt):
    q.spindle([(-1.8,0,.17,.02,.02),(-1.35,0,.08,.14,.1),(-.5,0,.05,.27,.14),(.4,0,.05,.27,.14),(1.3,0,.09,.14,.1),(1.8,0,.2,.02,.02)],tone,8)
    q.upright([(-.12,0,.13,.42,.215),(-.12,0,.215,.4,.2)],'Cast iron',9)
    f=Afloat(q,-.16,0,.12,0,.95)
    f.upright([(0,0,0,.087,.102),(0,0,.31,.072,.127),(0,0,.41,.035,.05)],shirt,5)
    f.upright([(.015,0,.4,.045,.042),(.015,0,.52,.05,.046)],near.choice(tans),5)
    f.upright([(-.01,0,.47,.058,.058),(0,0,.59,.032,.032)],near.choice(hairs),5)
    a,c=Vector((.36,-1.02,.12)),Vector((.3,1.0,.72))
    q.tube(a,c,.015,'Reef white',n=4)
    for p,s in ((a,1),(c,-1)):
        o=(c-a).normalized()*s
        side=Vector((.085,0,.02))
        q.face([p-side-o*.16,p+side-o*.16,p+side*.8+o*.2,p-side*.8+o*.2][::-s],'Marine gold')
    for s in (-1,1):
        q.tube((-.15,s*.12,.44),a.lerp(c,.5+.17*s),.028,shirt,.022,4)


def rescue_raft(q):
    """The red rowing raft every Italian beach keeps, two floats and a bench."""
    for s in (-1,1):
        q.spindle([(-1.35,s*.42,.1,.03,.04),(-1.12,s*.42,.05,.15,.13),(.9,s*.42,.05,.15,.13),(1.38,s*.42,.19,.03,.03)],'Port red',7)
        for u in (-.72,.0,.72):
            q.block(u,s*.42,.2,.09,.09,.14,'Reef white')
    for u,w,z in ((-.72,.22,.285),(0,.36,.3),(.72,.22,.285)):
        q.block(u,0,z,w,1.04,.05,'Reef white')
    f,skin=figure(q,-.02,0,.33,pi,True,h=.84,suit='c93f30',hat='fff8ec',arms=False)
    for s in (-1,1):
        q.tube((-.34,s*.1,.6),(-.42,s*1.55,.02),.017,'Hemp',n=4)
        q.tube((-.02,s*.1,.63),(-.33,s*.1,.6),.026,skin,.02,4)
        q.block(-.42,s*1.5,.05,.13,.34,.02,'Reef white')


def gull(q,x,d,z,turn,k=.6):
    f=Afloat(q,x,d,z,turn,k)
    f.spindle([(-.3,0,.02,.02,.02),(-.1,0,0,.08,.07),(.14,0,.02,.07,.07),(.26,0,.04,.04,.04)],'fbf8f0',6)
    f.tube((.26,0,.04),(.36,0,.02),.02,'e4ab3a',.006,4)
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.1,.05,.04),(.14,.36,.16),.2,.18,'fbf8f0'),((.14,.36,.16),(-.1,.78,.1),.18,.04,'aab2ba')):
            f.face([(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)][::s],m)


def resting_gull(q,u,v,w,turn,k=.72):
    f=Afloat(q,u,v,w,turn,k)
    for s in (-1,1):
        f.tube((.0,s*.045,0),(0,s*.045,.16),.012,'e4ab3a',n=3)
    f.spindle([(-.34,0,.2,.015,.015),(-.2,0,.22,.075,.05),(-.02,0,.24,.115,.095),(.13,0,.28,.09,.09),(.2,0,.34,.05,.06)],'fbf8f0',7)
    f.spindle([(-.42,0,.23,.015,.012),(-.2,0,.265,.085,.04),(.0,0,.3,.105,.05),(.08,0,.31,.04,.03)],'aab2ba',7)
    f.spindle([(.13,0,.36,.05,.055),(.2,0,.42,.062,.06),(.27,0,.42,.035,.035)],'fbf8f0',6)
    f.tube((.28,0,.415),(.39,0,.395),.02,'e4ab3a',.007,4)


def in_the_cove():
    """A line of floats from the beach to the rocks and swimmers inside it. A raft keeps an eye on them."""
    b=city_parts()
    path=[(-1.9,-4.9),(-1.55,-7.6),(-.2,-10.6),(2.4,-12.9),(5.4,-13.1),(8.1,-11.6),(9.9,-9.5)]
    lengths=[hypot(X-x,D-d) for (x,d),(X,D) in zip(path,path[1:])]
    n=22
    for i in range(n):
        s=sum(lengths)*i/(n-1)
        for (x,d),(X,D),l in zip(path,path[1:],lengths):
            if s<=l+1e-6: break
            s-=l
        x,d=x+(X-x)*s/l,d+(D-d)*s/l
        big=i%7==3
        r=.21 if big else .125
        b2=[(x,d,z*r,e*r,e*r) for z,e in ((-.7,.5),(0,1.),(.75,.86),(1.3,.3))]
        Afloat(b).upright(b2,'Bather orange' if i%2 else 'Reef white',7)
    for x,d,a,cap in ((.9,-6.7,.3,'c93f30'),(2.5,-8.6,2.5,'fbf6ea'),(3.4,-8.9,2.2,'e4ab3a'),(5.9,-7.4,-2.6,'2f6397'),(1.1,-9.9,1.1,'f08a3c'),(4.3,-11.4,.2,'3b2b25')):
        swimmer(b,x,d,a,cap,1.12)
    rescue_raft(Afloat(b,6.7,-9.9,.02,2.2,.92))
    swimmer(b,-6.4,-90.9,2.5,'c93f30',1.05)
    swimmer(b,11.6,-94.6,.9,'fbf6ea',1.05)
    swimmer(b,10.7,-93.4,.7,'e4ab3a',1.05)
    kayak(Afloat(b,17.2,-36.9,0,radians(202)),'Marine gold','c93f30')
    # Two gulls have the mooring buoy to themselves.
    q=Afloat(b,8.1,-87.4,0,.3,1.,heel=.07)
    q.upright([(0,0,z,r,r) for z,r in ((-.2,.3),(-.05,.44),(.1,.46))],'Port red',12)
    q.upright([(0,0,z,r,r) for z,r in ((.1,.46),(.26,.45))],'Reef white',12)
    q.upright([(0,0,z,r,r) for z,r in ((.26,.45),(.4,.39),(.46,.16))],'Port red',12)
    resting_gull(q,-.12,.12,.44,2.6)
    resting_gull(q,.2,-.14,.42,.4,.66)
    for x,d,z,a in ((-12.9,-66.,4.6,.7),(1.7,-73.,3.6,2.5),(17.4,-74.,4.2,2.1),(-19.4,-66.,6.4,.2),(-18.3,-66.8,5.9,.35)):
        gull(b,x,d,z,a)
    b.draw('Riviera • swimmers, floats and gulls',0,0,0)


def stone_pine(x,d,z,h):
    """At the head of the stair: a bare trunk that leans to the sea and a flat crown in tiers."""
    span=TreeSpan(x,d,z,crowns,branches)
    base=Vector((x,d,z-.3))
    elbow,fork=base+Vector((.035,-.01,.34))*h,base+Vector((.02,-.02,.6))*h
    branches.tube(base,elbow,.034*h,'Tarred pine',.027*h,n=7)
    branches.tube(elbow,fork,.027*h,'Tarred pine',.022*h,n=7)
    n=17
    for i in range(n):
        a=i*2.399+wood.uniform(-.16,.16)
        t=sqrt((i+.5)/n)
        r=.35*h*t
        end=fork+Vector((r*cos(a)+.02*h,r*sin(a),(.31-.13*t*t+wood.uniform(-.02,.02))*h))
        joint=fork.lerp(end,.56)+Vector((0,0,-.055*h))
        branches.tube(fork,joint,.015*h*(1.2-.4*t),'Tarred pine',.01*h,n=5)
        branches.tube(joint,end,.01*h,'Tarred pine',.005*h,n=4)
        shade=wood.choice([(0,2,5),(1,2,4),(1,3,5),(0,2,4)])
        spray(xyz(*end),.15*h,.062*h,shade,True)
        out=end+Vector((.09*h*cos(a+1.1),.09*h*sin(a+1.1),-.012*h))
        spray(xyz(*out),.1*h,.045*h,shade,False)
    span.finish()


bathing_terrace()
bathers()
gozzi()
lateen()
b=city_parts()
place=(4.1,-67.6,0,radians(153))
night_boat(Afloat(b,*place))
b.draw('Riviera • boat for the night catch',0,0,0)
q=Afloat(city_parts(),*place)
lantern('Riviera • night catch',xyz(*q.where(-5.1,0,1.2)),46,.32,'ffe2ad',evening=.22,dusk=1.3,night=1.9)
x,d,_=q.where(.04,.47)
cloth('Riviera • ensign',x,d,3.98,.87,.56,radians(150),lambda i,j: ('2f7d4f','fff8ec','cf2430')[i//2],6)
in_the_cove()
for x,d,z,w in ((-18.9,-80.4,3.5,52),(-13.7,-80.9,3.5,52),(-24.,-79.3,4.9,30)):
    lantern('Riviera • terrace lamps',xyz(x,d,z),w,.32,'ffb269',evening=.4)
stone_pine(-23.3,-73.6,left.top(-23.3,-73.6),6.7)
flush_grove()

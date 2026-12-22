"""Seville • the Plaza de España and the wooded edge of María Luisa.

The arcades, provincial benches and rowing canal share a centre. Angles
increase clockwise from the Royal Pavilion. Draw the bridges radially,
with real vaults under the spans and a return channel along the chord.
"""
from math import atan2, hypot, radians, tan
from mathutils.noise import noise
from random import Random
from city_districts import District
from city_plots import fit_plot
from civic import arch, archivolt, frieze, lathe, palm_stem, polygon, rings, strollers, tricolour
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

incline=11.11
distance=254
eye=xyz(0,-distance*cos(radians(incline)),4.713+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=389)
centre=(20.937,-24.584)
azimuth=radians(-33.92)
radius=43.714
waterline=24.281
breadth=7.298
outer=waterline+breadth/2
inner=waterline-breadth/2
gate=3.933
paving=.613
half=pi/2
bridges=tuple(map(radians,(-64.13,-16.913,16.913,64.13)))


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def local(u,v,z):
    return *move(*centre,-azimuth,u,v),z


def radial(a,r,z):
    return centre[0]+sin(azimuth+a)*r,centre[1]+cos(azimuth+a)*r,z


def place(p,name,a,r,z=0,turn=0):
    return p.draw(name,*radial(a,r,z),turn-azimuth-a)


def rod(p,x,d,z,u,v,h,w,m,n=5):
    p.tube((x,d,z),(u,v,h),w,m,n=n)


def panel(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def brick(name,light,dark,ashlar=False):
    return city_bond(surface(name,light,.721,texture=(dark,(2.761,1.396,2.472),.014)),ashlar)


def tile(name,light,dark,shine=.372,metal=.146):
    return surface(name,light,shine,metal,(dark,(2.611,2.951,5.61),.008))


group('09  •  The rowing canal')
brick('Carmona','d68450','ae4d2b')
brick('New brick','eea269','cf6842')
brick('Umber','9a482f','682c22')
brick('Walls','ae6847','5a3d32',True)
brick('Limestone','edcba0','cb926c',True)
brick('Footing','ca905d','9d6444',True)
tile('Azul','3569a7','123977')
tile('Cobalt','25478f','102656')
tile('Lake blue','63b6d8','2f6d9b')
tile('Triana','368577','18505a')
tile('Ochre','ffc451','db8121')
tile('Snow','fffce1','d5d9ce')
tile('Laurel','6a8d46','165344')
tile('Coral','e96e3f','982721')
tile('Indigo','393963','1b2233')
tile('Gilt','fac36b','b06b25',.271,.593)
tile('Brass','d5a356','80512f',.419,.627)
tile('Dark iron','3d3b42','17212b',.436,.617)
tile('Fired clay','dd7449','913f26',.693,.061)
tile('Canal stain','635e4a','323a31',.741,.022)
tile('Cordovan marble','fff4db','d6b392',.633,.089)
tile('Marble shade','e7c49d','b78668',.631,.073)
tile('Warm stone','ffd698','d6793c',.723,.036)
tile('Sill','e6914e','a94424',.686,.059)
tile('Entablature','b65b3c','803123',.695,.016)
tile('Mosaic grout','fff1d2','dcb188',.659,.021)
tile('White stucco','f9f4de','d4b798',.721,.014)
tile('Dry gravel','e6bf85','be9157',.836,.013)
tile('Brick paving','d49462','b76f44',.787,.014)
tile('Sandstone','eab982','c0845b',.792,.028)
tile('Cream paving','f3cf93','d3a577',.751,.014)
tile('Foliage green','7d993c','426327',.885,.021)
tile('Wood','724423','3b241d',.738,.016)
tile('Beams','553324','321d1d',.712,.014)
tile('Recess','613a30','2f2426',.776,.02)
tile('Wrought iron','40413d','212332',.493,.482)
tile('Bottle glass','35405a','172638',.312,.321)
surface('Lit window','ffd58c',.274,.296,('e79655',(1.413,1.162,.841),.007),1.771)
surface('Distant pane','dd8444',.321,.265,('613327',(4.112,1.117,.76),.009),.419)
surface('Beacon','ffbd5c',.271,.278,glow=3.778)
surface('Warm lantern','ffe7a4',.283,.142,glow=4.781)
surface('Shade lamp','ffb95d',.298,.142,glow=2.714)
city_bond(surface('Tile roof','b87c49',.671,texture=('5a4634',(4.331,2.133,3.41),.021)),course=.112)


def checks(name,step,tint):
    # A checkerboard laid out in the axes of the square, uninterrupted
    # across the joints between the straight and the curved walks.
    nt=material(name).node_tree
    bs=nt.nodes['Principled BSDF']
    turn=nt.nodes.new('ShaderNodeVectorRotate')
    turn.inputs['Axis'].default_value=(0,0,1)
    turn.inputs['Angle'].default_value=yaw+azimuth+pi/4
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],turn.inputs['Vector'])
    checker=nt.nodes.new('ShaderNodeTexChecker')
    checker.inputs['Scale'].default_value=1/step
    checker.inputs['Color1'].default_value=color('fffded')
    checker.inputs['Color2'].default_value=color(tint)
    nt.links.new(turn.outputs[0],checker.inputs['Vector'])
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.583
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    nt.links.new(checker.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])


checks('Cream paving',.521,'aa765f')
checks('Brick paving',.419,'a65e46')
lagoon=material('Fjord').node_tree
shader=lagoon.nodes['Principled BSDF']
tones=shader.inputs['Base Color'].links[0].from_node.color_ramp
tones.elements[0].color=color('215253')
tones.elements[1].color=color('699f9f')
lagoon.nodes['Bump'].inputs['Distance'].default_value=.014
shader.inputs['Roughness'].default_value=.088
shader.inputs['Metallic'].default_value=.473


def canal(i,j):
    x=i*.136-10.831
    d=j*.132-48.311
    u=x+.638*cos(.57*d-.284*x)+.39*sin(.496*x+1.331*d)
    z=.011*cos(.361*u+1.888*d)+.007*sin(1.114*u-3.774*d)
    z+=.003*cos(.93*u+7.723*d)+.002*sin(2.336*u-15.29*d)
    return xyz(x,d,z)


grid_mesh('Inlet',456,397,canal,'Fjord')


def ribbon(name,a,b,r,R,z,m,segments=144):
    grid_mesh(name,segments,2,
              lambda i,j:xyz(*radial(a+(b-a)*i/segments,r+(R-r)*j/2,z)),m)


def rectangle(name,x,X,d,D,z,m):
    grid_mesh(name,4,4,lambda i,j:xyz(*local(x+(X-x)*i/4,d+(D-d)*j/4,z)),m)


# A continuous semicircle with two straight arms returning to the
# entrance from the park. The three short shores are the ends of
# the arms and the paved approach across the break in the channel.
def perimeter(i,j):
    a=-half+pi*i/192
    stop=min(116.,(42.171-centre[1])/max(.111,cos(azimuth+a)))
    return xyz(*radial(a,outer+(stop-outer)*j/16,paving))


grid_mesh('Canal bank',192,16,perimeter,'Dry gravel')
ribbon('Towpath',-half,half,outer,53.691,paving+.016,'Cream paving')
ribbon('Canal bank',-half,half,.381,inner,paving,'Cream paving')
ribbon('Road bed',-half,half,outer+.131,outer+.411,paving+.031,'Brick paving')
ribbon('Road bed',-half,half,outer+2.817,outer+3.317,paving+.031,'Sandstone')
ribbon('Road bed',-half,half,inner-1.573,inner-.288,paving+.023,'Sandstone')
ribbon('Road bed',-half,half,inner-2.067,inner-1.673,paving+.023,'Brick paving')
ribbon('Road bed',-half,half,38.176,38.691,paving+.033,'Brick paving')
p=city_parts()
p.vertical(0,0,.213,paving,.423,'Cream paving',n=20)
p.draw('Road bed',*centre,0)
rectangle('Road bed',-gate,gate,-breadth,.451,paving+.007,'Cream paving')
for s in (-1,1):
    rectangle('Road bed',*sorted((s*outer,s*116)),-breadth,0,paving,'Dry gravel')
    rectangle('Towpath',*sorted((s*outer,s*51.17)),-breadth,0,paving+.021,'Cream paving')
rectangle('Road bed',-116,116,-18.347,-breadth,paving,'Cream paving')
rectangle('Road bed',-116,116,-18.367,-17.58,paving+.021,'Brick paving')
rectangle('Bank',-116,116,-147,-18.348,paving,'Foliage green')


def quay(a,r,L,sign,x=None,d=None,turn=0):
    # Local y points out of the water, towards the balustrade.
    p=city_parts()
    for z,t,b,m in [(.166,.666,.293,'Walls'),(.041,.237,.316,'Canal stain'),
                    (.508,.147,.357,'Footing'),(.611,.096,.423,'Cordovan marble')]:
        p.block(0,sign*.098,z,L+.139,b,t,m)
    if x is None:
        place(p,'Plaza • canal edging',a,r)
    else:
        p.draw('Plaza • canal edging',*local(x,d,0),turn-azimuth)


for r,side in [(outer,1),(inner,-1)]:
    for j in range(84):
        a=-half+(j+.5)*pi/84
        quay(a,r,2*r*tan(half/84),side)
for s in (-1,1):
    quay(0,0,outer-gate,-1,s*(outer+gate)/2,-breadth)
    quay(0,0,inner-gate,1,s*(inner+gate)/2,0)
    quay(0,0,breadth,s,s*outer,-breadth/2,-half)
    quay(0,0,breadth,-s,s*gate,-breadth/2,-half)

group('10  •  The provincial galleries')
art=Random(14762)
panes=['Lit window','Bottle glass','Distant pane','Bottle glass','Distant pane','Recess','amber']


def moulding(p,x,y,z,w,side,h,finish):
    p.block(x,y,z+h/2,w,side,h,finish)


def cornice(p,x,y,z,w,L,style='Warm stone'):
    for u,k,t,m in [(0,.021,.091,'Entablature'),(.089,.089,.071,style),
                    (.158,.149,.063,'Fired clay')]:
        moulding(p,x,y,z+u,w+k,L+k,t,m)


def knob(p,x,y,z,s,m='Cobalt'):
    lathe(p,x,y,[(z+s*u,s*r) for u,r in [(0,.154),(.143,.159),(.177,.09),(.374,.117),
                                         (.587,.046),(.632,.073),(.689,.034)]],m,8)
    p.vertical(x,y,z+.671*s,z+.911*s,.051*s,'Gilt',.014*s,n=6)


def marble(p,x,y,z,h,r,detail=True):
    k=r/.118
    for a,w,t,m in [(z,.348,.158,'Marble shade'),(z+.134*k,.281,.092,'Cordovan marble'),
                    (z+h-.173*k,.298,.114,'Marble shade'),(z+h-.082*k,.344,.097,'Warm stone')]:
        moulding(p,x,y,a,w*k,w*k,t*k,m)
    p.vertical(x,y,z+.157*k,z+h-.124*k,r,'Cordovan marble',r*.784,n=8)
    if detail:
        for u,w in [(z+.197*k,.141),(z+h-.239*k,.129)]:
            p.vertical(x,y,u,u+.046*k,w*k,'Gilt',n=8)
        for i in (-1,1):
            rod(p,x+i*.093*k,y-.147*k,z+h-.092*k,x+i*.093*k,y+.146*k,z+h-.092*k,
                .047*k,'Cordovan marble',6)


def vault(p,x,y,z,rx,rz,w,ceiling,length,m,n=12):
    # A masonry spandrel with a continuous soffit. The opening stays
    # empty all the way to the back wall of the arcade.
    row=[(x+w*.5,z),(x+rx,z)]
    row.extend((x+rx*cos(i*pi/n),z+rz*sin(i*pi/n)) for i in range(1,n+1))
    row.append((x-w*.5,z))
    vs=[]
    faces=[]
    for j,(u,h) in enumerate(row):
        k=len(vs)
        vs.extend([(u,y,h),(u,y,ceiling),(u,y+length,ceiling),(u,y+length,h)])
        if j:
            for a in range(4):
                faces.append((k-4+a,k-4+(a+1)%4,k+(a+1)%4,k+a))
    faces.extend(((3,2,1,0),(k,k+1,k+2,k+3)))
    p.add(vs,faces,m)


def rosette(p,x,y,z,r,detailed):
    for a,b,k,m in [(.13,.36,1.254,'Umber'),(.28,.417,1.162,'Warm stone'),
                    (.39,.506,.846,'Azul')]:
        p.tube((x,y-a*r,z),(x,y-b*r,z),r*k,m,n=10)
    if detailed:
        # A pale profile in a glazed cartouche in the spandrels.
        p.tube((x,y-.481*r,z+.172*r),(x,y-.671*r,z+.172*r),r*.381,'Cordovan marble',n=7)
        polygon(p,[(x-.574*r,z-.511*r),(x+.522*r,z-.511*r),(x+.036*r,z+.133*r)],
                y-.619*r,.217*r,'Marble shade')


def doorway(p,x,y,z,w,h,m,detail):
    rise=w*.5
    arch(p,x,y-.024,z,w,h,rise,'Recess',8)
    arch(p,x,y-.041,z+.038,w-.071,h-.089,rise-.032,m,8)
    p.block(x,y-.064,z+h*.371,.043,.059,h*.773,'Wood')
    p.block(x,y-.063,z+h-rise,w,.061,.037,'Beams')
    for s in (-1,1):
        p.block(x+s*w*.519,y-.043,z+(h-rise)*.5,.079,.113,h-rise,'Sill')
    if detail:
        archivolt(p,x,y-.083,z+h-rise,rise,rise,.079,.121,'Warm stone',8)
        p.block(x,y-.081,z+.033,w+.121,.162,.097,'Marble shade')


def lattice(p,x,y,z,L,h,n,finish='Snow',rail='Cobalt',detail=True):
    # Glazed balusters stand between a two-tone ceramic plinth and cap.
    for u,w,t,m in [(0,.141,.151,finish),(.137,.116,.056,'Ochre'),
                    (.803,.138,.147,finish),(.936,.186,.064,rail)]:
        p.block(x,y,z+h*(u+t*.5),L,w,t*h,m)
    for j in range(n):
        u=x+L*((j+.5)/n-.5)
        if detail:
            lathe(p,u,y,[(z+h*t,h*r) for t,r in [(.18,.11),(.36,.119),
                                                   (.633,.053),(.829,.121)]],finish,5)
        else:
            p.block(u,y,z+.497*h,h*.152,.091,h*.641,finish)


def loggia(p,x,y,z,w,spring,rise,top,detailed,upper=False):
    r=w*.406
    vault(p,x,y,spring,r,rise,w+.046,top,.363,'Carmona',10)
    archivolt(p,x,y-.064,spring,r-.016,rise-.016,.073,.114,
              'Warm stone' if upper else 'New brick',10)
    if detailed:
        archivolt(p,x,y-.051,spring,r+.079,rise+.079,.041,.086,'Entablature',10)
        for i in (-1,0,1):
            a=half+i*.642
            p.block(x+(r+.052)*cos(a),y-.047,spring+(rise+.083)*sin(a),
                    .103,.148,.133,'Warm stone')
    u=x-w/2
    rosette(p,u,y-.036,top-.253,.164 if w>1.876 else .139,detailed)
    for offset in (-.114,.114):
        marble(p,u+offset,y+.086,z,spring-z,.093 if w<1.91 else .104,detailed)
    p.block(u,y+.112,spring-.021,.493,.449,.107,'New brick')
    if upper:
        lattice(p,x,y-.038,z+.044,w-.36,.414,6,'Marble shade','Warm stone',False)


def clay_roof(p,delta,L,z,rise,detailed):
    # The eaves describe a smaller circle than the ridge. Let the tiles
    # fan out so neighbouring bays meet along the same radial seam.
    front,crest,rear=-.189,L*.484,L+.137
    def span(y):
        return (radius+y)*tan(delta/2)
    def strip(a,b,h,k,m):
        p.add([(u*span(y),y,Z+lift) for u,lift,y,Z in
               [(a,h,front,z),(b,k,front,z),(b,k,crest,z+rise),(a,h,crest,z+rise)]],
              [(0,1,2,3)],m)

    p.add([(-span(crest),crest,z+rise),(span(crest),crest,z+rise),
           (span(rear),rear,z),(-span(rear),rear,z)],[(0,1,2,3)],'Tile roof')
    rod(p,-span(crest),crest,z+rise,span(crest),crest,z+rise,.063,'Azul',8)
    if not detailed:
        strip(-1,1,0,0,'Tile roof')
        return
    n=max(5,round(2*span(crest)/.136))
    for j in range(n):
        a,b=2*j/n-1,2*(j+1)/n-1
        mid=(a+b)*.5
        w=.205*(b-a)
        glaze='Lake blue' if j%8 in (1,2) else 'Indigo' if j%8==0 else 'Fired clay'
        strip(a,mid-w,0,0,'Tile roof')
        strip(mid-w,mid,0,.033,glaze)
        strip(mid,mid+w,.033,0,glaze)
        strip(mid+w,b,0,0,'Tile roof')


def bench_panel(p,w,i,detailed):
    # Cobalt borders and small, individually coloured landscapes. The
    # yellow bands of the benches step down from the painted tile walls.
    x=0
    y=-.321
    p.block(x,y,.374,w,.174,.738,'New brick')
    p.block(x,y-.139,.333,w*.921,.412,.236,'Snow')
    p.block(x,y-.281,.439,w*.928,.284,.087,'Azul')
    for t,width,m in [(.079,w*.966,'Azul'),(.099,w*.914,'Snow'),(.118,w*.793,'Ochre'),
                     (.144,w*.727,'Lake blue' if i%3 else 'Triana')]:
        k=width/w
        panel(p,x,y-t,.746-.276*k,width,.554*k,m)
    for side in (-1,1):
        p.block(side*.461*w,y-.171,.308,.164,.647,.641,'Snow')
        p.block(side*.461*w,y-.171,.626,.187,.676,.082,'Cobalt')
    if detailed:
        for j in range(4):
            u=w*(.31-.203*j)
            H=.11+.127*sin(i*.73+j*3.75)**2
            panel(p,u*.831,y-.149,.557,w*.161,H,['Laurel','Snow','Fired clay','Ochre'][(i+j)%4])
            if (j+i)%2==1:
                u*=.831
                polygon(p,[(u-.078*w,.555+H),(u+.078*w,.555+H),(u,.697+H)],y-.154,.012,'Umber')
        arch(p,-.173*w,y-.163,.744,.158,.147,.079,'Ochre',6)
        for j in range(5):
            p.block((j-2)*w*.151,y-.361,.361,.099,.022,.114,'Cobalt' if j%2 else 'Lake blue')


def wing(a,b,first):
    # Twelve bays per wing. Each aligns exactly with a provincial
    # bench and with a medallion over a pair of slender marble columns.
    delta=(b-a)/12
    w=2*radius*tan(delta/2)
    R=radius+2.017
    W=2*R*tan(delta/2)
    for j in range(12):
        t=a+(j+.5)*delta
        x,d,_=radial(t,radius,0)
        detailed=abs(x)<27.631 and d> -29
        p=city_parts()
        i=first+j
        p.block(0,.971,.563,w+.163,2.351,1.134,'Carmona')
        p.block(0,.961,1.071,w+.198,2.382,.136,'Warm stone')
        p.block(0,2.676,1.997,W+.177,2.399,4.093,'Carmona')
        p.block(0,1.751,3.911,W+.132,3.773,.986,'Carmona')
        p.block(0,1.761,3.391,W+.184,3.771,.181,'Warm stone')
        loggia(p,0,-.057,1.139,w,2.437,.688,3.441,detailed)
        doorway(p,0,1.466,1.167,w*.617,1.791,art.choice(panes),detailed)
        if detailed:
            for k in range(4):
                p.block((k-1.5)*.389,.721,3.245,.116,1.67,.091,'Beams')
        p.block(0,-.167,1.114,w+.073,.106,.046,'Cobalt')
        for k in (-1,1):
            u=w*.218*k
            panel(p,u,-.147,3.633,w*.238,.449,art.choice(panes))
            p.block(u,-.147,4.101,w*.327,.113,.078,'Warm stone')
            p.block(u,-.149,3.585,w*.338,.153,.071,'Sill')
            p.block(u,-.158,3.869,.028,.023,.497,'Wood')
        cornice(p,0,1.726,4.171,W+.117,3.921)
        clay_roof(p,delta,3.894,4.386,.862,detailed)
        lattice(p,0,-.229,1.133,w-.173,.346,7,'Warm stone','Cobalt',False)
        bench_panel(p,w,i,detailed)
        place(p,'Plaza • gallery and province',t,radius,paving+.024)
        if j%2==0 or abs(x)<16:
            lamp('Gallery',xyz(*radial(t,radius+.674,paving+2.652)),9,.338,'ffbb73')


palace_end=radians(11.472)
pavilion_half=radians(4.864)
tower_start=radians(86.764)
for j,(a,b) in enumerate([(-tower_start,-pi/4-pavilion_half),(-pi/4+pavilion_half,-palace_end),
                          (palace_end,pi/4-pavilion_half),(pi/4+pavilion_half,tower_start)]):
    wing(a,b,12*j)

group('11  •  The Royal Pavilion')
front=radius-1.336
step_level=paving+.047


def parapet(p,x,y,z,w,n):
    p.block(x,y,z+.087,w,.163,.174,'Marble shade')
    p.block(x,y,z+.376,w,.137,.077,'New brick')
    for i in range(n+1):
        u=x+(i/n-.5)*w
        p.block(u,y,z+.241,.134,.143,.417,'Carmona')
        if not i%3:
            knob(p,u,y,z+.421,.477,'Azul')


def crown(p,x,y,z,r,high):
    # Glazed courses alternate round each four-sided lantern. A
    # faceted blue spire takes over from the little green dome.
    for s,t,m in [(0,.169,'Carmona'),(.169,.221,'Warm stone'),(.221,.397,'New brick')]:
        frieze(p,x,y,[(z+high*s,r*(1.461-.616*s),r*(1.461-.616*s)),
                      (z+high*t,r*(1.461-.616*t),r*(1.461-.616*t))],m)
    for side in (-1,1):
        for f in (-1,1):
            knob(p,x+side*.619*r,y+f*.619*r,z+high*.188,.683*r,'Azul')
    p.vertical(x,y,z+.394*high,z+.443*high,.838*r,'Warm stone',.821*r,n=8)
    for j in range(8):
        a=j*pi/4
        u,v=x+.772*r*cos(a),y+.772*r*sin(a)
        p.vertical(u,v,z+.247*high,z+.445*high,.11*r,'Marble shade',.074*r,n=6)
    profile=[(.432,.771),(.477,.817),(.525,.756),(.601,.481),(.641,.336),(.689,.283)]
    lathe(p,x,y,[(z+high*t,r*k) for t,k in profile],'Triana',12)
    for j in range(8):
        a=j*pi/4
        for (t,b),(u,c) in zip(profile[1:],profile[2:]):
            rod(p,x+r*b*cos(a),y+r*b*sin(a),z+t*high,x+r*c*cos(a),y+r*c*sin(a),
                z+u*high,.027*r,'Warm stone')
    p.vertical(x,y,z+.677*high,z+.841*high,.349*r,'Cobalt',.078*r,n=8)
    p.vertical(x,y,z+.832*high,z+high,.039*r,'Gilt',.017*r,n=6)
    p.vertical(x,y,z+.868*high,z+.922*high,.124*r,'Gilt',.088*r,n=7)


def arms(p,x,y,z,k):
    # A royal escutcheon. The shield is quartered in blue, yellow
    # and oxblood, and has a three-pointed crown above the frame.
    for s,t,m in [(1,0,'Warm stone'),(.863,.071,'Azul'),(.693,.102,'Snow')]:
        polygon(p,[(x+a*k*s,z+b*k*s) for a,b in [(-.497,-.263),(0,-.623),
                    (.497,-.263),(.497,.486),(-.497,.486)]],y-t*k,.14*k,m)
    for i in (-1,1):
        for j in (-1,1):
            panel(p,x+i*.147*k,y-.123*k,z+j*.143*k-.113*k,.249*k,.247*k,
                  'Coral' if i*j>0 else 'Ochre')
    for i in (-1,0,1):
        u=x+i*.224*k
        p.vertical(u,y-.071*k,z+.449*k,z+k*(.706-.079*abs(i)),.073*k,'Gilt',.113*k,n=6)
    p.block(x,y-.096*k,z+.498*k,.747*k,.171*k,.127*k,'Gilt')


def palace_tower(x,side):
    p=city_parts()
    w=3.314
    p.block(0,1.951,3.214,w,5.101,6.572,'Carmona')
    p.block(0,1.363,6.779,w-.218,3.67,.91,'New brick')
    for z in (.062,1.036,3.537,5.83,6.247):
        cornice(p,0,1.939,z,w+.127,5.239)
    for i in (-1,1):
        for j in range(3):
            h,H=[(.113,1.067),(1.213,3.581),(3.756,5.896)][j]
            u=i*1.412
            p.block(u,-.644,(h+H)/2,.284,.358,H-h,'New brick')
            p.block(u,-.827,(h+H)/2,.127,.059,H-h,'Sill')
            p.block(u,-.751,H-.071,.418,.372,.131,'Warm stone')
        for j in range(2):
            knob(p,i*1.376,-.579+j*2.856,6.463,.871,'Triana')
    doorway(p,0,-.611,.156,1.598,3.039,'Wood',True)
    archivolt(p,0,-.809,2.368,.941,.938,.147,.224,'Warm stone',11)
    for j in (-1,1):
        marble(p,1.023*j,-.796,.174,2.246,.145)
        doorway(p,j*.413,-.614,3.966,.626,1.476,'Lit window' if j==side else 'Distant pane',True)
    p.block(0,-.807,3.763,2.313,.681,.17,'Warm stone')
    lattice(p,0,-1.074,3.856,2.331,.397,11,'Marble shade','Cobalt')
    for j in (-1,0,1):
        arch(p,j*.636,-.491,6.494,.481,.623,.249,'Recess',7)
    p.block(0,1.369,7.239,3.34,3.846,.168,'Marble shade')
    p.block(0,1.361,7.379,3.148,3.651,.113,'Fired clay')
    parapet(p,0,-.389,7.42,2.714,8)
    crown(p,0,.916,7.394,1.027,3.242)
    p.draw('Pavilion • corner tower',*local(x,front,step_level),-azimuth)
    p=city_parts()
    for h in (1.486,4.142):
        for i in (-1,0,1):
            doorway(p,i*1.422,-1.683,h,.836,1.612,art.choice(panes),True)
    p.draw('Pavilion • upper rooms',*local(x,front+1.947,step_level),-azimuth+side*half)


for s in (-1,1):
    palace_tower(7.187*s,s)
p=city_parts()
p.block(0,4.157,3.461,11.291,5.391,7.052,'Carmona')
p.block(0,.753,.573,11.489,2.086,1.227,'Footing')
p.block(0,.754,1.111,11.518,2.347,.171,'Marble shade')
p.block(0,.76,3.614,11.529,1.941,.246,'New brick')
p.block(0,.818,6.046,11.641,2.342,.529,'Carmona')
p.block(0,.697,6.698,11.627,1.567,.861,'New brick')
p.block(0,.596,7.229,11.616,1.383,.242,'Carmona')
for j in range(5):
    x=(j-2)*2.241
    for i,(z,spring,rise,top,w) in enumerate([(1.188,2.584,.819,3.689,1.431),
                                                (3.854,5.037,.731,6.161,1.312)]):
        loggia(p,x,-.199,z,2.241,spring,rise,top,True,i==1)
        doorway(p,x,1.432,z+.036,w,top-z-.226,'Lit window' if (i+j)%3 else 'Distant pane',True)
        for s in (-1,1):
            p.block(x+.684*s,.714,top-.218,.206,1.867,.128,'Beams')
        lamp('Pavilion lamps',xyz(*local(x,front+.524,step_level+spring+.123)),15,.373,'ffc16b')
    if j!=2:
        for s in (-1,1):
            doorway(p,x+s*.423,-.101,6.433,.566,.661,art.choice(panes),False)
        lattice(p,x,-.249,1.187,1.839,.398,8,'Marble shade','Cobalt',False)
    for z in (3.683,6.146,7.127):
        cornice(p,x,-.167,z,2.259,.437)
    parapet(p,x,-.079,7.322,2.178,6)
for s in (-1,1):
    for z,h in [(1.178,1.425),(3.847,1.231)]:
        for u in (-.117,.117):
            marble(p,s*5.593+u,-.104,z,h,.106,True)
# Triple stepped plinth and grand stair, with blue handrails.
def stair(j):
    return front-.462-.272*j,1.193-(j+1)*.131


for j in range(9):
    v,h=stair(j)
    p.block(0,v-front,.5*h-.013,4.19,.298,h+.049,'Marble shade')
for s in (-1,1):
    x=s*2.176
    polygon(p,[(x-.139,.091),(x+.139,.091),(x+.139,1.596),(x-.139,1.596)],-.622,.419,'Carmona')
    for j in range(7):
        v=-.593-j*.386
        h=1.477-j*.174
        p.block(x,v,h*.5,.286,.415,h,'Carmona')
    rod(p,x,-.241,1.556,x,-2.978,.311,.059,'Cobalt')
    knob(p,x,-2.891,.415,.494,'Azul')
    for j in range(2):
        marble(p,s*(1.267+j*.25),-.487,3.862,1.321,.106)
    p.block(s*1.351,-.386,6.399,.288,.522,2.669,'New brick')
    p.block(s*1.362,-.511,7.42,.441,.581,.438,'Warm stone')
    knob(p,s*1.344,-.451,7.622,.923,'Triana')
p.block(0,.251,6.794,2.476,1.327,1.446,'Carmona')
polygon(p,[(-1.645,7.379),(1.645,7.379),(0,8.838)],-.427,.878,'Carmona')
arch(p,0,-.468,6.514,1.943,1.657,.849,'Warm stone')
arch(p,0,-.49,6.549,1.798,1.501,.809,'New brick')
for i in (-1,1):
    rod(p,1.681*i,-.479,7.351,0,-.479,8.872,.083,'Warm stone')
    rod(p,1.622*i,-.527,7.261,0,-.527,8.69,.053,'Sill')
arms(p,0,-.553,7.257,1.116)
knob(p,0,-.412,8.811,.707,'Cobalt')
frieze(p,0,3.497,[(7.013,11.87,6.921),(8.162,8.184,2.511)],'Fired clay')
cornice(p,0,3.491,7.017,11.918,6.992)
place(p,'Royal Pavilion • galleries and stair',0,front,step_level)
p=city_parts()
p.vertical(0,0,7.922,11.001,.037,'Dark iron',.021,n=8)
p.vertical(0,0,10.978,11.106,.051,'Gilt',.027,n=7)
place(p,'Pavilion • flagstaff',0,front+2.187,step_level)
tricolour('Spanish colours',*radial(0,front+2.187,step_level+10.951),1.563,
          ['aa172e','f6ac23','f6ac23','aa172e'],.131)

group('12  •  Side pavilions')
for s in (-1,1):
    a=s*pi/4
    R=radius-.874
    p=city_parts()
    p.block(0,2.33,2.661,7.732,6.493,5.402,'Carmona')
    p.block(0,2.191,4.189,4.107,6.882,4.794,'New brick')
    p.block(0,2.441,1.287,2.314,7.527,2.772,'Carmona')
    cornice(p,0,2.274,.096,7.891,6.793)
    cornice(p,0,2.311,3.517,7.904,6.697)
    cornice(p,0,2.338,5.219,7.924,6.811)
    cornice(p,0,2.183,6.463,4.321,7.036)
    for j in (-1,1):
        u=2.913*j
        doorway(p,u,-.931,.293,1.164,2.811,'Distant pane',True)
        doorway(p,u,-.939,3.947,.934,1.076,'Bottle glass',True)
        for k in (-1,1):
            x=u+.736*k
            p.block(x,-.996,2.771,.196,.304,5.136,'New brick')
            p.block(x,-1.009,3.602,.247,.349,.154,'Warm stone')
        lattice(p,u,-1.193,3.828,1.61,.382,8,'Marble shade','Cobalt',False)
        knob(p,u,-.793,5.437,1.149,'Triana')
        for i in range(3):
            x=(1.491+.239*i)*j
            marble(p,x,-1.462,.312,1.981,.113)
            marble(p,x,-1.371,3.844,1.175,.102)
        p.block(1.712*j,-1.36,3.439,.318,.423,1.457,'Warm stone')
        p.block(1.701*j,-1.337,5.622,.361,.421,1.437,'Carmona')
        knob(p,1.667*j,-1.297,6.647,.816,'Azul')
    doorway(p,0,-1.346,.011,2.041,3.129,'Wood',True)
    archivolt(p,0,-1.556,2.191,1.216,1.143,.171,.332,'Warm stone',13)
    for j in (-1,0,1):
        doorway(p,.736*j,-1.273,3.893,.621,1.289,'Lit window' if j else 'Recess',True)
    p.block(0,-1.613,3.739,3.317,.924,.178,'Marble shade')
    lattice(p,0,-2.012,3.841,3.348,.413,15,'Snow','Cobalt')
    arms(p,0,-1.286,5.897,.917)
    polygon(p,[(-2.411,6.587),(2.411,6.587),(0,7.676)],-1.366,.711,'New brick')
    for sign in (-1,1):
        rod(p,sign*2.419,-1.429,6.597,0,-1.429,7.691,.069,'Warm stone')
    knob(p,0,-1.183,7.617,.649,'Triana')
    frieze(p,0,2.117,[(6.654,4.237,6.731),(7.652,.142,2.883)],'Tile roof')
    for j in (-1,1):
        frieze(p,j*2.89,2.231,[(5.407,2.153,6.368),(6.306,.143,4.353)],'Fired clay')
    place(p,'Plaza • side pavilion',a,R,step_level)
    for k in (-1,1):
        p=city_parts()
        for j in range(4):
            doorway(p,(j-1.52)*1.406,-3.913,1.047,1.064,1.941,art.choice(panes),True)
            doorway(p,(j-1.52)*1.406,-3.915,3.993,.77,1.071,art.choice(panes),False)
        place(p,'Plaza • pavilion return',a,R+2.34,step_level,k*half)

group('13  •  Four ceramic bridges')
half_run=breadth*.5+1.439
width=2.247


def over(x):
    return paving+.025+1.348*(1-(x/half_run)**2)


def under(x):
    return .191+1.221*max(0,1-(x/(breadth*.532))**2)**.671


def on_bridge(a,x,y,z):
    u,d,_=radial(a,waterline,0)
    return *move(u,d,half-azimuth-a,x,y),z


def lamp_post(p,x,y,z,h,k=1,double=False):
    # One continuous, tapered iron shaft for both the bridge lanterns
    # and the paired streetlights. Keep the brass and glass distinct.
    lathe(p,x,y,[(z+t*h,w*k) for t,w in [(0,.096),(.122,.089),(.178,.037),
                                          (.689,.027),(.728,.063)]],'Dark iron',5)
    if double:
        rod(p,x-.196*h,y,z+.731*h,x+.196*h,y,z+.731*h,.021*h,'Dark iron')
    for s in (-1,1) if double else (0,):
        u=x+s*.182*h
        if double:
            rod(p,x,y,z+.589*h,u,y,z+.731*h,.011*h,'Dark iron',4)
        p.vertical(u,y,z+.721*h,z+.887*h,.078*k,'Warm lantern',.122*k,n=6)
        p.vertical(u,y,z+.881*h,z+.958*h,.154*k,'Wrought iron',.034*k,n=6)
        p.vertical(u,y,z+.937*h,z+h,.037*k,'Gilt',.008*k,n=4)
        if not double:
            for i in (0,3):
                a=i*pi/3
                rod(p,u+.079*k*cos(a),y+.079*k*sin(a),z+.717*h,
                    u+.122*k*cos(a),y+.122*k*sin(a),z+.893*h,.012*k,'Dark iron',4)


def street_lamp(x,d,z,h,style='single',power=16,rot=0):
    p=city_parts()
    double=style=='double'
    lamp_post(p,0,0,0,h,h*.559,double)
    p.draw('Plaza • street light',x,d,z,rot)
    lamp('Plaza lantern',xyz(x,d,z+.812*h),power*(1.299 if double else 1),
         h*(.239 if double else .119),'ffc57f')


def pier(p,x,y,z,k,light=False):
    for a,H,w,m in [(0,.116,.417,'Azul'),(.082,.476,.321,'Snow'),
                    (.542,.057,.424,'Ochre'),(.591,.069,.449,'Cobalt')]:
        p.block(x,y,z+k*(a+H*.5),k*w,k*w,H*k,m)
    for s in (-1,1):
        Y=y+s*.172*k
        panel(p,x,Y,z+.147*k,.196*k,.321*k,'Azul')
        panel(p,x,y+s*.179*k,z+.243*k,.094*k,.133*k,'Ochre')
    if light:
        lamp_post(p,x,y,z+.643*k,1.321*k,k)
    else:
        knob(p,x,y,z+.639*k,.418*k,'Cobalt')


def glazed_band(p,coords,y0,y1,m):
    rows=[[(x,y0,z),(x,y1,z),(x,y1,Z),(x,y0,Z)] for x,z,Z in coords]
    rings(p,rows,m)


for k,a in enumerate(bridges):
    stations=[half_run*(j/24-1) for j in range(49)]
    p=city_parts()
    b=width/2
    glazed_band(p,[(x,under(x),over(x)-.116) for x in stations],-b,b,'Footing')
    glazed_band(p,[(x,over(x)-.124,over(x)-.047) for x in stations],-b-.106,b+.106,'Cobalt')
    glazed_band(p,[(x,over(x)-.049,over(x)) for x in stations],-b-.059,b+.059,'Cream paving')
    for s in (-1,1):
        x=s*(breadth*.5+.811)
        p.block(x,0,.317,1.517,width+.371,.653,'Footing')
        # Three courses of blue, white and gold glaze follow the radius
        # of the barrel vault, with a diamond on every other voussoir.
        y=s*b
        for low,high,projection,m in [(.008,.124,.036,'Cobalt'),(.121,.29,.054,'Snow'),
                                      (.272,.317,.046,'Ochre')]:
            pts=[(x,under(x)+low,under(x)+high) for x in stations]
            glazed_band(p,pts,*sorted((y-.014*s,y+projection*s)),m)
        pts=[(x,under(x)+.311,over(x)-.097) for x in stations]
        glazed_band(p,pts,*sorted((y-.014*s,y+s*.041)),'Azul')
        for j,x in enumerate(stations[2:-2]):
            z=under(x)+.19
            polygon(p,[(x-.088,z),(x,z-.071),(x+.088,z),(x,z+.072)],
                    y+s*.066,.012,'Cobalt' if j%2 else 'Lake blue')
            if j%2==1:
                z=(under(x)+over(x))*.5+.113
                r=min(.157,(over(x)-under(x)-.402)*.383)
                polygon(p,[(x-r,z),(x,z-r),(x+r,z),(x,z+r)],
                        y+s*.046,.013,'Ochre' if j%4==1 else 'Snow')
        v=y-s*.072
        for u,h,w,m in [(0,.076,.096,'Snow'),(.071,.047,.088,'Azul'),
                        (.408,.061,.093,'Snow'),(.462,.047,.127,'Cobalt')]:
            glazed_band(p,[(x,over(x)+u,over(x)+u+h) for x in stations],v-w,v+w,m)
        for j in range(4):
            x0=-half_run+j*.5*half_run
            for i in range(9):
                x=x0+.221+i*(half_run*.5-.442)/8
                z=over(x)
                lathe(p,x,v,[(z+h,r) for h,r in [(.106,.064),(.218,.059),(.322,.031),(.424,.056)]],
                      'Snow' if i%2 else 'Lake blue',5)
        for j in range(5):
            x=(j-2)*.5*half_run
            z=over(x)
            light=j==2 or j in (0,4)
            pier(p,x,v,z,1 if light else .812,light)
            if light:
                lamp('Ceramic bridge lamps',xyz(*on_bridge(a,x,v,z+1.624)),12,.273,'ffc078')
    place(p,'Plaza • ceramic bridge',a,waterline,turn=half)
    for s in (-1,1):
        wash=lamp('Azure tiles',xyz(*on_bridge(a,2.114*s,2.979,.738)),24,1.304,'fff0c1',
                  xyz(*on_bridge(a,1.583*s,1.151,1.683)))
        wash.visible_glossy=False
        lamp('Tile uplight',xyz(*on_bridge(a,3.716*s,.113,1.591)),7,.293,'ffc174')

footpaths=[]
for j,a in enumerate(bridges):
    for x,v,n in [(-4.183,.216,1),(-2.417,-.277,2),(-.417,.228,2),
                  (.795,-.441,1),(2.483,.191,1),(4.399,-.163,2)]:
        if j%2 and x< -2:
            v=-v
        footpaths.append((*on_bridge(a,x,v,over(x)+.009),n))
palette=['57303a','904737','fbdeac','eaa245','417479','c34329','fff1dc','39486c']
def bridge_surface(x,d,z):
    # Project each footfall along its bridge. Using the group centre
    # alone leaves one walker floating on the steep approaches.
    dx,dy=x-centre[0],d-centre[1]
    a=min(bridges,key=lambda t:abs(atan2(dx,dy)-azimuth-t))
    return over(dx*sin(azimuth+a)+dy*cos(azimuth+a)-waterline)


strollers('Bridge walkers',353,footpaths,palette,.486,ground=bridge_surface)

group('14  •  North and south towers')
# The towers mark the ends of the crescent. The upper belfry is
# open on four sides with slender paired columns below the copper cap.
tower_r=radius+1.536
for s in (-1,1):
    a=s*half
    p=city_parts()
    p.block(0,0,3.967,5.821,5.821,8.149,'Carmona')
    p.block(0,0,8.879,4.984,4.989,2.269,'New brick')
    for z,w in [(.236,5.869),(.721,5.712),(3.203,5.737),(5.236,5.844),
                (7.697,5.949),(7.89,6.116),(9.413,5.449),(9.937,5.311)]:
        cornice(p,0,0,z,w,w+.331)
    for i in (-1,1):
        for j in (-1,1):
            p.block(2.731*i,2.731*j,4.227,.549,.503,7.667,'New brick')
            p.block(2.842*i,2.842*j,4.141,.449,.417,7.424,'Fired clay')
            knob(p,2.711*i,2.796*j,8.116,.933,'Triana')
            knob(p,2.344*i,2.471*j,10.099,.816,'Azul')
            p.block(1.601*i,1.628*j,11.611,.451,.461,3.221,'Carmona')
            marble(p,1.827*i,1.834*j,10.234,2.779,.172,True)
    for z,w in [(10.171,4.511),(12.922,4.369),(13.163,4.688)]:
        cornice(p,0,0,z,w,w)
    crown(p,0,0,13.347,2.256,4.979)
    place(p,'Plaza • end tower',a,tower_r,step_level)
    for k in range(4):
        p=city_parts()
        for j in (-1,0,1):
            x=j*1.427
            doorway(p,x,-2.933,.661,.901,2.371,'Wood' if not j else art.choice(panes),True)
            doorway(p,x,-2.931,3.673,.816,1.417,art.choice(panes),True)
            doorway(p,x,-2.933,5.894,.931,1.601,art.choice(panes),True)
        for j in (-1,1):
            x=j*2.091
            marble(p,x,-3.107,.613,2.641,.166)
            marble(p,x,-3.107,5.507,2.069,.159)
            p.block(x,-2.974,4.111,.272,.286,2.391,'New brick')
            p.block(x,-2.484,8.817,.234,.214,1.479,'Warm stone')
            marble(p,j*1.237,-1.919,10.316,1.616,.111,True)
            knob(p,j*1.953,-2.144,13.436,.979,'Triana')
        lattice(p,0,-3.137,5.474,4.032,.402,17,'Marble shade','Cobalt',False)
        lattice(p,0,-2.831,8.164,4.583,.456,16,'Marble shade','Fired clay',False)
        p.block(0,-2.528,8.779,4.113,.147,1.37,'Carmona')
        for j in (-1,0,1):
            doorway(p,1.158*j,-2.614,8.429,.641,.921,art.choice(panes),True)
        vault(p,0,-2.017,11.898,1.199,.944,3.976,13.114,.416,'New brick')
        archivolt(p,0,-2.131,11.898,1.194,.967,.129,.191,'Warm stone')
        lattice(p,0,-1.983,10.413,2.519,.472,12,'Marble shade','Cobalt')
        place(p,'Plaza • tower returns',a,tower_r,step_level,k*half)
    lamp('Tower lantern',xyz(*radial(a,tower_r,step_level+11.914)),57,.993,'ffc379')

group('15  •  Triana balustrades')
# The long balustrades have deliberate breaks in front of the four
# bridge ramps. Every bay is a chord, with the end pier on the arc.
def parapet_end(p,x,z,luminous):
    p.block(x,0,z+.221,.236,.224,.452,'Warm stone')
    p.block(x,0,z+.157,.169,.241,.146,'Azul')
    p.block(x,0,z+.468,.356,.319,.091,'Snow')
    p.block(x,0,z+.516,.331,.317,.036,'Ochre')
    if luminous:
        lamp_post(p,x,0,z+.573,1.494,.97)
    else:
        lathe(p,x,0,[(z+.521,.086),(z+.613,.098),(z+.787,.026)],'Azul',5)
        p.vertical(x,0,z+.776,z+.836,.026,'Gilt',n=4)


def parapet_span(x,d,rot,L,n):
    p=city_parts()
    for j in range(n):
        u=L*j/n
        lattice(p,u+L/(2*n),0,0,L/n,.416,max(4,round(L/n/.211)),
                'Cordovan marble','Azul',False)
        lit=0<j<n and j%3==1
        parapet_end(p,u,0,lit)
        if lit:
            lamp('Plaza • canal lamp',xyz(*move(x,d,rot,u,0),paving+1.753),12,.221,'ffb867')
    parapet_end(p,L,0,False)
    p.draw('Plaza • straight balustrade',x,d,paving+.039,rot)


for r in (inner-.124,outer+.124):
    starts=[-half]+[a+1.427/r for a in bridges]
    stops=[a-1.427/r for a in bridges]+[half]
    for a,b in zip(starts,stops):
        n=max(2,round((b-a)*r/2.314))
        delta=(b-a)/n
        L=2*r*sin(delta*.5)
        for j in range(n):
            t=a+(j+.5)*delta
            p=city_parts()
            lattice(p,0,0,0,L,.416,round(L/.207),'Cordovan marble','Azul',False)
            lit=0<j<n-1 and j%3==2
            parapet_end(p,-.5*L,0,lit)
            if j==n-1:
                parapet_end(p,L*.5,0,False)
            place(p,'Plaza • curved balustrade',t,r*cos(delta*.5),paving+.041)
            if lit:
                lamp('Plaza • canal lamp',xyz(*radial(t-delta/2,r,paving+1.756)),
                     11,.231,'ffc57e')
for s in (-1,1):
    turn=-azimuth+(pi if s==-1 else 0)
    for r,v in [(inner,-.031),(outer,-breadth-.112)]:
        x,d,z=local(gate*s,v,0)
        parapet_span(x,d,turn,r-gate,round((r-gate)/2.457))
    for r in (outer,gate):
        x,d,z=local(s*r,-breadth+.143,0)
        parapet_span(x,d,half-azimuth,breadth-.393,3)

# The park elevation of the nearest gallery has paired arched windows,
# much quieter than the open loggia and ceramics on the canal side.
for j in range(12):
    a=-tower_start+(pi*-.25-pavilion_half+tower_start)*(j+.5)/12
    p=city_parts()
    for i in (-1,1):
        for z in (.827,2.791):
            doorway(p,i*.576,-.011,z,.636,1.227,'Bottle glass' if j%3 else 'Distant pane',False)
    p.block(0,-.043,2.248,2.683,.137,.073,'Warm stone')
    p.block(1.27,-.094,2.181,.161,.248,4.341,'New brick')
    place(p,'Plaza • gallery back',a,radius+3.888,paving+.017,pi)

group('16  •  Rowboats')
tile('Boat enamel','fcf5e7','cebda8')
tile('Teak','c89353','864528',.601,.059)
tile('Button','8e4827','391d1b',.547,.141)
tile('Ochre hull','f8ba44','c26219',.516,.115)
tile('Splash','b9e7dc','78bcc0',.291,.251)
tile('Day shirt','d0e0da','829fbc',.819,.023)
tile('Straw hat','ffce72','b06a31',.776,.046)


def skiff(x,d,t,paint,coat):
    p=city_parts()
    # Solid, double-skinned hull. This low ridge on the inside edge
    # leaves a visible open cockpit behind the two thwarts.
    ribs=[(-.991,.227,.193),(-.909,.327,.193),(-.563,.39,.186),(-.076,.418,.179),
          (.393,.387,.19),(.791,.263,.223),(1.067,.058,.293)]
    plan=[(u,-v,h) for u,v,h in ribs]+[(u,v,h) for u,v,h in ribs[::-1]]
    shape=[(.871,.714,-.422),(.971,.873,.288),(.986,.923,.581),(1,1,1),
           (.991,.963,1.077),(.946,.861,.967),(.821,.731,.068)]
    for i,m in enumerate([paint,'Boat enamel',paint,'Boat enamel','Teak','Boat enamel']):
        rows=[[(u*k,v*r,h*z) for u,v,h in plan] for k,r,z in shape[i:i+2]]
        rings(p,rows,m,False)
    p.add(rows[-1],[tuple(range(len(plan)))],'Teak')
    for u,w in [(-.683,.621),(.151,.714),(.687,.469)]:
        p.block(u,0,.164,.17,w,.046,'Teak')
    for side in (-1,1):
        u=.136
        y=side*.391
        p.vertical(u,y,.171,.241,.023,'Brass',n=6)
        p.tube((.382,.037*side,.336),(-.281,1.094*side,.073),.016,'Teak',n=5)
        p.tube((-.263,1.069*side,.078),(-.423,1.393*side,-.003),.061,'Teak',.031,n=5)
    for i,(u,h,m) in enumerate([(.134,.319,'Day shirt'),(-.691,.341,coat)]):
        sig=1 if i else -1
        for side in (-1,1):
            p.tube((u,.043*side,.189),(u+sig*.143,.043*side,.144),.026,'Indigo',n=5)
            p.tube((u-sig*.017,.072*side,h+.013),(u+(.157 if i else .219),.069*side,.279 if i else .345),
                   .019,'dc9f75',n=6)
        p.vertical(u,0,.194,h+.032,.061,m,.079,n=8)
        p.vertical(u,0,h+.019,h+.137,.061,'eca672',.053,n=7)
        p.vertical(u,0,h+.103,h+.166,.066,'Button',.051,n=7)
        if i:
            p.vertical(u,0,h+.104,h+.121,.101,'Straw hat',n=10)
            p.vertical(u,0,h+.119,h+.173,.061,'Straw hat',.047,n=8)
    p.draw('Plaza • rowing boat',x,d,.007,t)


for a,r,offset,hull,coat in [(-79.4,24.067,-.41,'Triana','f6c06e'),
                             (-25.91,25.711,-.697,'Coral','eeaf38'),
                             (-3.971,23.377,-.039,'Ochre hull','d63219'),
                             (6.86,25.713,.511,'Coral','f9c06c'),
                             (37.51,23.645,.466,'Coral','f5c765'),
                             (77.736,24.813,.729,'Azul','ad3338')]:
    x,d,h=radial(radians(a),r,0)
    skiff(x,d,offset-azimuth-radians(a),hull,coat)
for u,v,a,hull in [(-14.574,-3.84,-.712,'Triana'),(-8.519,-2.383,.471,'Coral'),
                   (8.16,-3.932,-.371,'Azul')]:
    x,d,h=local(u,v,0)
    skiff(x,d,a-azimuth,hull,'f9b451')

group('17  •  The Vicente Traver fountain')
tile('Pool','649a9d','24565f',.168,.417)
surface('Spray','dffdf5',.253,.194,('9fc9c6',(5,6,.861),.009),.349)
surface('Foam white','f9f5e7',.291,.111,glow=.437)
fountain=local(0,8.142,paving+.018)
p=city_parts()
for z,r,h,m in [(.004,5.039,.038,'Sandstone'),(.041,4.619,.021,'Brick paving'),
                (.063,4.398,.017,'Marble shade'),(.078,4.112,.038,'Footing'),
                (.114,3.217,.111,'Carmona'),(.224,3.042,.242,'Limestone'),
                (.457,3.098,.077,'Marble shade'),(.531,2.792,.007,'Pool')]:
    p.vertical(0,0,z,z+h,r,m,n=56)
for j in range(32):
    t=j*pi/16
    vs=[(r*cos(t+u),r*sin(t+u),.122) for r,u in
        [(3.432,0),(3.741,-.083),(4.113,0),(3.741,.083)]]
    p.add(vs,[(0,1,2,3)],'Marble shade' if j%2 else 'Lake blue')
lathe(p,0,0,[(.533,.497),(.747,.289),(.808,.494),(.838,.226),(.964,.133)],'Warm stone',16)
mist=Random(8913)
for count,r0,r1,z,h in [(24,.716,2.411,.543,.451),(15,.324,1.433,.781,.863),
                        (13,.18,.721,.94,1.027),(7,.047,.31,.979,1.714)]:
    for j in range(count):
        a=2*pi*j/count
        H=h*mist.uniform(.83,1.191)
        # Continue each jet through the bend without any internal caps.
        rows=[]
        for k in range(9):
            u=k/8
            r=r0+(r1-r0)*u
            q=Vector((r*cos(a),r*sin(a),z*(1-u)+.526*u+4*H*u*(1-u)))
            along=Vector(((r1-r0)*cos(a),(r1-r0)*sin(a),.526-z+4*H*(1-2*u))).normalized()
            v=Vector((-sin(a),cos(a),0))
            w=along.cross(v)
            size=.024 if count>13 else .031
            rows.append([q+size*(v*cos(i*half)+w*sin(i*half)) for i in range(4)])
            if k==5:
                p.vertical(q.x+.041,q.y-.028,q.z,q.z+.064,.021,'Foam white',n=4)
        rings(p,rows,'Spray',False)
p.draw('Plaza • central fountain',*fountain)
for j in range(5):
    a=j*2*pi/5
    lamp('Fountain',xyz(fountain[0]+.811*cos(a),fountain[1]+.811*sin(a),paving+.852),
         4,.418,'b3d0f9',xyz(fountain[0],fountain[1],paving+1.931))

group('18  •  The skyline beyond the pavilion')
# The Almohad shaft is seen in the notch between the end of the main
# roof and the next pavilion. A Renaissance belfry and tiny bronze
# vane stand out above the lower ochre roofs of the old city.
brick('Giralda stone','e7c57d','b4844f',True)
tile('Pale stucco','fff6dc','e5c699',.755,.029)
tile('Yellow stucco','eec154','be833d',.717,.038)
tile('Peach stucco','ffbc8e','d37858',.736,.017)
tile('Coral stucco','e37d4b','b34832',.769,.022)
tile('Hoops','6a7844','3e4837',.488,.553)
tile('Clay pantiles','d97644','96402b',.746,.051)
tile('Pale stone','e5c897','aa8052',.727,.063)
tile('Honey stone','efa85d','bf7033',.723,.032)
tile('Vane','795d38','352d28',.514,.584)
cathedral=District('Plaza • Santa María',1241,.128)
bell=(10.563,29.827,paving)
angle=.283
p=city_parts()
p.block(0,0,2.724,1.778,1.778,5.591,'Giralda stone')
p.block(0,0,6.872,1.231,1.231,.823,'Giralda stone')
for z,w,h,m in [(.18,1.937,.111,'Pale stone'),(1.576,1.873,.09,'Pale stone'),
                (4.911,1.812,.091,'Honey stone'),(5.264,1.921,.077,'Pale stone'),
                (5.369,1.989,.074,'Honey stone'),(5.453,1.946,.063,'Pale stone'),
                (6.419,1.967,.071,'Pale stone'),(6.512,2.039,.066,'Honey stone'),
                (6.591,2.116,.074,'Pale stone'),(7.224,1.412,.089,'Pale stone')]:
    moulding(p,0,0,z,w,w,h,m)
for i in (-1,1):
    for j in (-1,1):
        x,d=.897*i,.897*j
        p.block(x*.947,d*.947,5.953,.179,.172,1.029,'Warm stone')
        lathe(p,x,d,[(6.661,.091),(6.722,.126),(6.881,.071),(6.949,.101)],'Hoops',7)
        for s in (-1,0,1):
            rod(p,x,d,6.933,x+.087*s,d+.084*s,7.213-.073*abs(s),.017,'Hoops')
        knob(p,x*.695,d*.695,7.281,.328,'Vane')
        marble(p,x*.447,d*.447,7.303,.458,.043,False)
lathe(p,0,0,[(7.239,.494),(7.631,.513),(7.752,.491),(7.889,.392),(8.071,.176)],'Giralda stone',12)
for h,r in [(7.201,.693),(7.614,.577),(7.737,.647),(8.047,.234)]:
    p.vertical(0,0,h,h+.061,r,'Pale stucco',n=12)
p.vertical(0,0,8.047,8.728,.021,'Vane',n=7)
lathe(p,0,0,[(8.092,.041),(8.191,.127),(8.261,.128),(8.368,.059)],'Vane',10)
p.vertical(0,0,8.335,8.612,.087,'Hoops',.051,n=6)
p.vertical(0,0,8.601,8.694,.036,'Hoops',.051,n=6)
p.tube((-.047,0,8.539),(.238,0,8.483),.029,'Vane',n=5)
polygon(p,[(-.316,8.547),(-.117,8.579),(-.067,8.737),(-.244,8.682)],-.031,.031,'Hoops')
cathedral.finish(p,*bell,angle)
for j in range(4):
    p=city_parts()
    for i in (-1,0,1):
        x=i*.571
        y=-.891
        w=.478 if not i else .397
        vault(p,x,y,6.104,w*.481,.246,.621,6.481,.146,'Honey stone',7)
        archivolt(p,x,y-.041,6.117,w*.479,.247,.039,.068,'Pale stucco',7)
        for s in (-1,1):
            p.vertical(x+s*w*.564,y,5.417,6.129,.057,'Pale stone',n=6)
        lathe(p,x,y+.082,[(5.821,.127),(5.881,.096),(6.012,.069)],'Vane',7)
        p.vertical(x,y+.077,6.006,6.337,.021,'Vane',n=5)
    for h in (1.78,2.563,3.362,4.169):
        for s in (-1,1):
            arch(p,s*.111,-.91,h,.164,.451,.129,'Recess',6)
            archivolt(p,s*.112,-.947,h+.344,.095,.139,.032,.072,'Pale stucco',5)
        p.block(0,-.913,h+.539,.541,.078,.046,'Pale stone')
    for i in (-1,1):
        for k in range(7):
            x=i*.564
            z=2.293+.394*k
            for t in (-1,1):
                rod(p,x,-.912,z-.186,x+.177*t,-.912,z,.018,'Pale stone',4)
                rod(p,x+.177*t,-.912,z,x,-.912,z+.192,.018,'Pale stone',4)
    for k in range(13):
        arch(p,(k-6)*.129,-.919,5.038,.087,.18,.049,'Umber',5)
    for i in (-1,0,1):
        arch(p,i*.323,-.632,6.781,.169,.281,.073,'Recess',5)
    cathedral.finish(p,*bell,angle+j*half)

# Only the high nave and pinnacles break through the rooftops.
p=city_parts()
p.block(-5.388,1.538,1.498,8.872,3.696,3.097,'Pale stone')
p.block(-5.496,1.613,2.394,8.698,1.826,2.67,'Giralda stone')
frieze(p,-5.47,1.613,[(3.716,8.832,1.912),(4.189,8.292,.128)],'Marble shade')
for i in range(11):
    u=-9.77+.858*i
    p.block(u,-.281,1.614,.149,.22,3.373,'Pale stone')
    rod(p,u,-.281,3.117,u,.721,3.743,.071,'Pale stone')
    p.vertical(u,-.281,3.247,3.937,.134,'Pale stone',.013,n=6)
    p.vertical(u,.697,3.629,4.318,.091,'Pale stone',.013,n=6)
    if i<10:
        arch(p,u+.42,.664,3.041,.467,.644,.217,'Indigo',6)
cathedral.finish(p,*bell,angle)
for x,d,u,h,power in [(8.073,28.631,10.112,6.37,39),(11.434,27.771,10.589,6.591,25),
                      (9.393,28.219,10.31,8.121,21)]:
    lamp('Giralda lights',xyz(x,d,h-2.014),power,1.113,'ffd18d',xyz(u,29.613,h))

city=District('Plaza • the white city',879,.271)
far=District('Plaza • Triana roofs',923,.393)
town=Random(15343)
walls=['Pale stucco','Pale stucco','Yellow stucco','White stucco','White stucco',
       'Peach stucco','Coral stucco','White stucco','Marble shade']
roofs=['Fired clay','Clay pantiles','Tile roof','Footing','Clay pantiles','Sandstone']


def skyline(X,U,d,h,L,section):
    x=X
    while x<U-1.381:
        w=min(town.uniform(1.761,3.183),U-x)
        H=h*town.uniform(.744,1.261)
        q=town.choice(('hip','flat','gable','hip','flat'))
        depth=d+town.uniform(-.097,.103)
        wall,roof=town.choice(walls),town.choice(roofs)
        turn=town.uniform(-.164,.177)
        width,length=fit_plot(w,L,turn)
        section.house(x+w/2,depth,paving,width,length,H,2 if H<2.43 else 3,
                      wall,roof,turn,style=q,rise=town.uniform(.334,.611),
                      bays=max(2,round(width/.663)),chimneys=1)
        x+=w+town.uniform(.067,.167)


for d,h in [(40.136,1.364),(37.127,1.584),(34.137,1.927)]:
    skyline(-58,58,d,h,2.137,far)
for l,r,d,h in [(-57,1.141,30.734,1.927),(12.127,56,30.734,2.374),(-56,.613,26.811,2.294),
                (7.113,58,26.531,2.417),(-56,5.238,22.736,2.899),(-56,-2.671,18.237,2.644),
                (-56,-9.742,14.564,2.773),(-56,-16.131,10.763,2.667),(-56,-22.619,6.431,2.996),
                (-56,-26.631,2.188,2.881),(-56,-30.172,-1.892,3.113),(-56,-31.691,-6.434,3.663),
                (-56,-31.521,-13.346,3.683),(-56,-32.218,-20.114,4.249),
                (-56,-31.136,-26.417,4.281),(-56,-30.628,-33.619,4.339)]:
    skyline(l,r,d,h,2.638,city)

for j,(x,d,h) in enumerate([(-35.973,6.613,5.316),(-25.291,23.311,4.174),(-21.68,13.931,5.314),
                           (-16.391,25.643,3.648),(-10.214,32.438,3.743),(20.799,31.462,3.737),
                           (37.114,27.114,4.277),(45.624,34.618,3.473)]):
    p=city_parts()
    p.block(0,0,h/2,1.266,1.261,h,'Yellow stucco' if j%2 else 'Coral stucco')
    for i in (-1,1):
        arch(p,i*.256,-.668,h-.983,.386,.754,.21,'Recess',6)
        knob(p,i*.547,-.569,h+.189,.468,'Cobalt')
    cornice(p,0,0,h-.023,1.349,1.348,'Pale stucco')
    p.vertical(0,0,h+.201,h+1.144,.617,'Triana' if j%2 else 'Cobalt',.08,n=8)
    p.vertical(0,0,h+1.124,h+1.427,.016,'Dark iron',n=5)
    p.block(0,0,h+1.297,.172,.032,.031,'Dark iron')
    city.finish(p,x,d,paving,.219 if j%2 else -.271)

group('19  •  Bitter oranges and cypresses')
wood=Random(7189)
twigs=Random(718)
greens=['1b3e24','285335','46732e','61812d','96a92d','bfd63f',
        '476335','899737','aac451','d6ac3f','d99333','25453a','7fa441']
crowns=Batch([foliage('Orange leaf '+str(j),m) for j,m in enumerate(greens)])
branches=city_parts()


def spray(bud,r,h,shade,fine):
    dark,body,sun=shade
    # Groups of broad, three-lobed leaves at the end of a drooping
    # stem. The youngest leaves open above the older, darker pair.
    for j in range(21 if fine else 12):
        a=j*2.399+wood.uniform(-.339,.354)
        u=wood.uniform(-.91,1.02)
        side=xyz(-sin(a),cos(a),0)
        out=xyz(cos(a),sin(a),0)
        stem=out*r*sqrt(1-.831*u*u)+up*h*u
        base=bud+stem*.471+up*h*.121
        mid=base+stem*.218
        tip=bud+stem
        leaf=wood.choice((body,sun,body) if u>.224 else (dark,body))
        t=side*r*.286
        crowns.face([bud,mid-t,tip,mid+t],leaf)
        for k in range(4 if fine else 3):
            origin=base.lerp(tip,wood.uniform(.121,1.028))
            offset=wood.uniform(.142,.376)*(-1 if k%2 else 1)
            end=origin+(out*.253+side*offset+up*wood.uniform(-.23,.166))*r
            axis=(end-origin).cross(up).normalized()*r*wood.uniform(.086,.169)
            shoulder=origin.lerp(end,.632)+up*.041*r
            colour=wood.choice((leaf,body,sun) if u>-.163 else (dark,leaf))
            crowns.face([origin,shoulder-axis,end,shoulder+axis],colour)


def shade_tree(x,d,z,h,spread=1,yellow=False):
    span = TreeSpan(x, d, z, crowns, branches)
    base=Vector((x,d,z-.071))
    fork=base+Vector((.021,-.008,.383))*h
    branches.tube(base,fork,.028*h,'Bark',.017*h,n=7)
    shade=wood.choice([(2,7,5),(6,4,9),(3,9,10)]) if yellow else wood.choice([
        (0,1,7),(0,6,4),(1,2,4),(6,3,8),(1,6,2),(0,11,12)])
    fine=-96<d<11 and abs(x)<29
    n=14 if fine else 10
    for j in range(n):
        a=j*2.399+wood.uniform(-.19,.211)
        level=(j+.5)/n
        w=spread*(.477+sin((level+.1)*pi)*.47)*wood.uniform(.145,.229)
        tip=base+Vector((.026+w*cos(a),-.008+w*sin(a),.459+.429*level))*h
        joint=fork.lerp(tip,.462)+up*.034*h
        if j%2==0 or fine:
            branches.tube(fork,joint,h*.012,'Bark',h*.007,n=5)
            branches.tube(joint,tip,h*.007,'Bark',h*.003,n=5)
        r=wood.uniform(.12,.167)*h
        spray(xyz(*tip),spread*r,r*1.077,shade,fine)
        if d< -47 and abs(x)<27:
            # The crowns nearest the eye show a few small, curled tips.
            for i in range(23):
                t=i*2.399+a
                side=xyz(-sin(t),cos(t),0)
                axis=xyz(cos(t),sin(t),twigs.uniform(-.886,.866))
                bud=xyz(*tip)+r*axis*.681
                end=bud+r*(axis*.472+up*twigs.uniform(-.229,.177))
                edge=side*r*twigs.uniform(.079,.164)
                heart=bud.lerp(end,.497)+up*.081*r
                crowns.face([bud,heart-edge,end,heart+edge],twigs.choice(shade))
    span.finish()


def leaves_flush():
    global branches
    branches.draw('Laranjeiras • branches',0,0,0)
    branches=city_parts()
    crowns.flush('Laranjeiras')['breeze']=.342


tile('Bitter orange','ffb02b','ea620f',.561,.047)
tile('Blood orange','ef6018','bd3a11',.643,.037)
tile('Golden rind','ffd645','f68514',.637,.037)
tree_rng=Random(41371)
oranges=city_parts()
pots=city_parts()


def fruit_tree(x,d,z,h,planted=True):
    span = TreeSpan(x, d, z, crowns, branches)
    # Round, grafted heads on forked trunks. Small clusters of fruit
    # sit just outside the foliage on the underside of each spray.
    k=h/3
    if planted:
        for u,w,t,m in [(.043,.466,.107,'Footing'),(.109,.49,.037,'Snow'),
                        (.144,.458,.061,'Azul'),(.196,.491,.048,'Marble shade'),
                        (.227,.398,.019,'earth')]:
            pots.vertical(x,d,z+u,z+u+t,w,m,n=12)
    p=Vector((x,d,z-.037))
    fork=p+Vector((.054,-.017,1.163))*k
    branches.tube(p,fork,.097*k,'Bark',.067*k,n=8)
    shade=tree_rng.choice([(0,1,4),(0,2,8),(1,3,5),(11,1,8)])
    for j in range(21):
        t=j*2.399+tree_rng.uniform(-.223,.241)
        u=(j+.5)/21
        r=k*(.537+.329*sin((u+.171)*pi))*tree_rng.uniform(.837,1.072)
        tip=p+Vector((r*cos(t),r*sin(t),k*(1.497+1.163*u)))
        elbow=fork.lerp(tip,.581)+up*.091*k
        branches.tube(fork,elbow,.039*k,'Bark',.027*k,n=5)
        branches.tube(elbow,tip,.026*k,'Bark',.013*k,n=5)
        a=k*tree_rng.uniform(.364,.519)
        spray(xyz(*tip),a,a*.973,shade,True)
        if j>=18:
            continue
        for m in range(2+(j%3==1)):
            f=t+tree_rng.uniform(-.991,.982)
            seed=tip+Vector((.913*a*cos(f),.913*a*sin(f),tree_rng.uniform(-.314,.151)*k))
            R=tree_rng.uniform(.053,.082)*k
            mat=tree_rng.choice(['Bitter orange','Golden rind','Bitter orange','Blood orange'])
            lathe(oranges,seed.x,seed.y,[(seed.z+b*R,c*R) for b,c in
                                         [(-.917,.449),(-.066,1.),(.889,.514)]],mat,5)
    span.finish()


for j,t in enumerate((-84,-77,-71,-57,-51,-43,-36,-29,-23,-9,-2,5,11,
                      22,28,34,41,48,54,59,71,77,84)):
    h=tree_rng.uniform(2.539,3.416)
    if -24<t<7:
        h*=.882
    fruit_tree(*radial(radians(t),31.89,paving+.03),h)
for j,t in enumerate((-79,-71,-56,-43,12,24,31,38,53,71,78)):
    fruit_tree(*radial(radians(t),17.333,paving+.029),tree_rng.uniform(2.216,2.69))
for j in range(18):
    u=-50.613+j*3.774
    if abs(u)<4.371:
        continue
    fruit_tree(*local(u,-10.923,paving+.008),tree_rng.uniform(2.947,3.683))
pots.draw('Plaza • glazed tree wells',0,0,0)
oranges.draw('Laranjeiras • bitter oranges',0,0,0)['breeze']=.214
leaves_flush()

group('20  •  Parque de María Luisa')
tile('Date palm','947459','61442c',.813,.061)
tile('Dry frond','9c7e45','675231',.781,.043)
tile('Garden kerb','eac397','c38761',.722,.037)
tile('Pale walk','e8c591','be8f54',.796,.019)
tile('Topiary','6b952e','2c471f',.834,.027)
tile('Rose gravel','d38367','8a5041',.784,.034)
grove=Random(634)
palms=city_parts()
fronds=Batch([foliage('Palm • '+h,h) for h in ['244323','385226','698634','93a743',
                                                '465024','65572c','839839','3a6834','9b732e']])


def palm(x,d,z,h):
    # A feather palm. Each curved rib sweeps up out of the crown
    # before dropping, the paired leaflets hanging below the midrib.
    r=h*.029
    root=Vector((x,d,z-.044))
    tilt=Vector((grove.uniform(-.083,.091),grove.uniform(-.064,.036),1))*h
    trunk=root+tilt*.817
    palm_stem(palms,root,tilt,r)
    palms.tube(trunk-tilt*.111,trunk+tilt*.041,r*1.583,'Wood',r*1.977,n=9)
    for j in range(22):
        t=2.399*j+grove.uniform(-.17,.17)
        u=(j+.1)/22
        angle=grove.uniform(.134,.21)+.33*u
        drop=.433-.169*u
        length=(.184+.153*sin((u+.2)*pi))*grove.uniform(.913,1.117)
        body=grove.choice([0,1,4,5]) if u<.29 else grove.choice([0,1,7,2])
        tip=grove.choice([4,5,8]) if u<.17 else grove.choice([2,3,6,7])
        across=xyz(-sin(t),cos(t),0)
        out=xyz(cos(t),sin(t),0)

        def stem(v):
            return xyz(*trunk)+h*(up*((angle-drop*v)*v+.027*u)+out*(v*length))

        size=grove.uniform(.041,.067)*h
        for j0 in range(7):
            a,b=stem(j0/7),stem((j0+1)/7)
            w=across*h*(.009-.00093*j0)
            fronds.face([a-w,b-w*.72,b+w*.72,a+w],tip if j0>5 else body)
        for k in range(23):
            s=.158+.839*k/23
            w=size*(.923+.171*sin(4.427*s)-.614*s*s)*grove.uniform(.857,1.121)
            base=stem(s)
            for side in (-1,1):
                end=base+w*(out*(.486+.667*s)+across*side-up*(.221+.731*s))
                mid=base.lerp(end,.421)+up*.179*w
                q=out*(.211*w)
                fronds.face([base,mid-q,end,mid+q],body if k%4 else tip)


boulevard=[(-28.473,-28.61,7.334),(-31.474,-19.09,6.41),(-32.716,-3.697,6.218),
           (-31.882,.172,5.424),(-25.396,8.573,5.133),(-20.439,12.617,5.637),
           (-13.552,12.447,5.117),(-27.841,-39.361,6.621),(-27.181,-45.941,7.68),
           (-13.139,-39.483,5.793),(31.471,-12.616,6.211),(32.771,-15.217,6.774)]
for x,d,h in boulevard:
    palm(x,d,paving,h)
for u,v,h in [(-41.813,-11.432,6.893),(-28.141,-14.222,5.827),(-17.531,-13.528,5.317),
              (-9.819,-14.668,5.712),(-3.627,-13.937,5.431),(4.831,-14.017,5.127),
              (-54.476,-31.637,7.927),(-62.77,-29.134,7.912),(-44.71,-43.298,5.719)]:
    palm(*local(u,v,paving),h)
for t,r,h in [(-73.61,37.21,5.173),(-39.117,36.193,4.311),
              (13.774,36.632,3.797),(24.871,36.616,4.213),(39.3,36.143,3.842)]:
    palm(*radial(radians(t),r,paving),h)
palms.draw('Plaza • feather palm trunks',0,0,0)
fronds.flush('Laranjeiras • fronds')['breeze']=.428

# The park has two long walks crossing the avenue under the palms.
# Trim paving and planting against the frame in camera coordinates.
crossings=(-19.841,-34.017,-56.289,-78.113,-96.971)
avenues=(-92.119,-76.08,-61.81,-46.841,-31.731,-16.433,-1.312)
hedge_u=(-87.861,-71.819,-57.586,-42.621,-27.511,-12.214)
hedge_v=(-25.317,-40.139,-50.741,-64.411,-72.413)


def planted(u,v):
    return min(abs(u-x) for x in hedge_u)<1.718 and min(abs(v-y) for y in hedge_v)<3.949


for v in crossings:
    rectangle('Road bed',-116,93,v-1.314,v+1.314,paving+.037,'Pale walk')
    rectangle('Road bed',-116,93,v-.138,v+.138,paving+.061,'Rose gravel')
    for s in (-1,1):
        rectangle('Road bed',-116,93,v+s*1.282-.079,v+s*1.282+.079,
                  paving+.057,'Garden kerb')
for u in avenues:
    rectangle('Road bed',u-.961,u+.961,-122,-18.22,paving+.022,'Pale walk')
    for s in (-1,1):
        rectangle('Road bed',u+s*.921-.063,u+s*.921+.063,-122,-18.22,paving+.031,'Garden kerb')
    v=-19.641
    while v> -98:
        v-=grove.uniform(1.733,3.914)
        if min(abs(v-z) for z in crossings)<1.746:
            continue
        for s in (-1,1):
            x,d,h=local(u+s*grove.uniform(1.723,2.163),v,paving)
            if d< -126 or abs(x)>45+.139*d or grove.random()<.199:
                continue
            height=grove.uniform(2.771,5.713)
            shade_tree(x,d,h,height,grove.uniform(.861,1.313),grove.random()<.129)
            if s>0 and grove.random()<.413:
                street_lamp(*local(u+.977,v,paving+.029),1.673,power=21)
leaves_flush()

for row in (-22.971,-31.097,-37.411,-47.712,-53.112,-59.673,-75.111,-81.711,-93.473):
    u=-111
    while u<21:
        u+=grove.uniform(1.584,4.311)
        v=row+grove.uniform(-.513,.523)
        x,d,z=local(u,v,paving)
        if abs(x)>45+.139*d or d< -123 or min(abs(u-U) for U in avenues)<2.727 or planted(u,v):
            continue
        h=grove.uniform(2.827,5.661)
        if row> -37:
            h*=.839
        shade_tree(x,d,z,h,grove.uniform(.842,1.217),grove.random()<.123)
leaves_flush()
# Foliage between the city blocks, rising here and there to a slim
# dark cypress behind the bright roofs of the provincial galleries.
for d0,x0,x1 in [(32.54,-47,48),(28.78,-47,18),(24.621,-47,18),
                 (20.513,-47,15),(16.411,-47,2.13),(12.641,-45,-4.617),
                 (8.573,-41,-13.412),(4.311,-41,-18.61),(.154,-46,-22.813),
                 (-4.174,-47,-26.639),(-9.619,-45,-27.431),(-16.741,-46,-28.117),
                 (-23.32,-46,-27.116),(-30.038,-46,-26.71),(-37.131,-43,-26.827),
                 (-45.473,-42,-23.67),(-51.171,-41,-23.617)]:
    x=x0
    while x<x1:
        x+=grove.uniform(1.293,2.687)
        d=d0+grove.uniform(-.116,.114)
        if (0<x<12 and 27<d<33) or hypot(x-centre[0],d-centre[1])<49.314:
            continue
        if any(hypot(x-u,d-v)<.959 for u,v,h in boulevard):
            continue
        h=grove.uniform(1.473,2.473) if d>21 else grove.uniform(2.941,5.813)
        if d< -35:
            h*=1.169
        spread=grove.uniform(.813,1.216)
        if grove.random()<.189:
            h*=1.176
            spread=.364
        shade_tree(x,d,paving,h,spread,grove.random()<.187)
leaves_flush()

group('21  •  The square')
# A calesa on the broad walk. The folded leather hood follows the rear
# seat and the paired shafts meet the breastcollar at the front.
tile('Horse chestnut','aa5632','632818',.642,.074)
tile('Andalusian','fff4db','b8b5ae',.678,.051)
tile('Carriage lacquer','244639','0d211f',.372,.404)
tile('Carriage leather','572c24','241b1d',.646,.097)
tile('Ochre paint','ffd254','b5712e',.468,.132)
tile('Wine leather','ab2920','721e1a',.512,.177)


def carriage(x,d,t,coat,ground=0):
    p=city_parts()
    p.block(-.297,0,.297,1.294,.481,.127,'Carriage lacquer')
    p.block(-.516,0,.448,.776,.513,.233,'Carriage lacquer')
    p.block(-.603,0,.574,.507,.511,.046,'Wine leather')
    p.block(-.244,0,.523,.119,.49,.094,'Ochre paint')
    p.block(-.777,0,.651,.058,.546,.219,'Wine leather')
    p.block(.081,0,.547,.321,.53,.114,'Carriage leather')
    p.block(.212,0,.417,.178,.487,.174,'Carriage lacquer')
    for u,r in [(-.726,.269),(.176,.196)]:
        for s in (-1,1):
            v=s*.327
            rod(p,u,0,r,u,v+s*.062,r,.038,'Dark iron')
            for j in range(14):
                a=j*pi/7
                b=(j+1)*pi/7
                rod(p,u,v,r,u+r*cos(a),v,r+r*sin(a),.011,'Ochre paint',4)
                rod(p,u+r*cos(a),v,r+r*sin(a),u+r*cos(b),v,r+r*sin(b),.024,'Dark iron',5)
            rod(p,u,v,r,u,v+s*.083,r,.046,'Ochre paint')
    for s in (-1,1):
        v=.277*s
        p.block(-.469,v,.506,.798,.061,.166,'Carriage lacquer')
        p.block(-.469,v,.539,.813,.072,.024,'Ochre paint')
        p.vertical(-.161,v,.548,.716,.041,'Warm lantern',.061,n=5)
        p.vertical(-.161,v,.711,.802,.068,'Carriage lacquer',.012,n=5)
        rod(p,.052,v,.352,1.379,.117*s,.443,.023,'Ochre paint')
        rod(p,.16,s*.079,.768,1.46,s*.081,.623,.013,'Carriage leather',4)
    hood=[(-.938,.591),(-.883,.887),(-.739,1.061),(-.497,1.109),(-.289,1.087)]
    for u,v in zip(hood,hood[1:]):
        vs=[(q,y,h) for q,h in (u,v) for y in (-.316,.316)]
        p.add(vs,[(0,2,3,1)],'Carriage leather')
        for s in (-1,1):
            p.add([(-.637,.299*s,.644),(u[0],.316*s,u[1]),(v[0],.316*s,v[1])],[(0,1,2)],'Carriage lacquer')
            rod(p,u[0],.317*s,u[1],v[0],.317*s,v[1],.014,'Ochre paint')
    for u,v,z,m in [(-.547,-.113,.599,'d8472c'),(-.651,.121,.592,'308386'),(.081,-.047,.601,'fff3d6')]:
        p.vertical(u,v,z,z+.229,.078,m,.093,n=7)
        p.vertical(u,v,z+.213,z+.343,.063,'e29e61',n=7)
        p.vertical(u,v,z+.309,z+.378,.073,'Button',.051,n=7)
        if u>0:
            p.vertical(u,v,z+.322,z+.348,.108,'Indigo',n=8)
            p.vertical(u,v,z+.342,z+.439,.079,'Indigo',.061,n=8)
    # The shoulder and croup have separate contours. Hocks bend back,
    # the forelegs forward, with the four hooves planted on the paving.
    profile=[(.681,.454,.079,.113),(.753,.449,.137,.149),(.884,.436,.122,.129),
             (1.019,.427,.137,.128),(1.163,.438,.121,.137),(1.214,.47,.082,.094)]
    rings(p,[[(u,a*cos(i*pi/5),z+b*sin(i*pi/5)) for i in range(10)] for u,z,a,b in profile],coat)
    p.tube((1.108,0,.484),(1.289,0,.743),.153,coat,.066,n=9)
    p.tube((1.287,0,.737),(1.492,0,.583),.093,coat,.059,n=8)
    p.tube((1.448,0,.609),(1.499,0,.573),.064,'Button',.05,n=8)
    for j in range(7):
        s=j/7
        p.tube((1.007+.241*s,0,.549+.265*s),(1.04+.239*s,0,.596+.229*s),
               .044,'Button',.035,n=6)
        p.tube((.738-.169*s,0,.528-.393*s),(.695-.166*s,0,.419-.364*s),
               .036,'Button',.051,n=6)
    for side in (-1,1):
        v=side*.037
        rod(p,1.336,v,.697,1.336,v*2.22,.697,.019,'Dark iron')
        p.tube((1.267,v,.756),(1.281,v*1.641,.853),.028,coat,.006,n=5)
        rod(p,1.284,v*2,.758,1.479,v*1.54,.612,.013,'Carriage leather')
        for u,b in [(.779,-.067),(1.126,.051)]:
            v=.079*side
            knee=u+b+.046*side
            hoof=u+.097*side
            p.tube((u,v,.461),(knee,v,.206),.058,coat,.021,n=6)
            p.tube((knee,v,.207),(hoof,v,.054),.024,coat,.019,n=6)
            p.vertical(hoof,v,-.018,.067,.034,'Button',.023,n=6)
    rod(p,.947,-.124,.336,.947,-.126,.542,.017,'Carriage leather')
    rod(p,1.079,-.121,.517,1.221,-.117,.427,.022,'Carriage leather')
    p.draw('Plaza • calesa',x,d,paving+ground+.018,t)


# The two carriages on the crescent follow its tangent, in opposite directions.
for x,d,t,coat in [(-4.849,-4.986,0,'Andalusian'),(22.184,10.366,pi,'Horse chestnut')]:
    carriage(x,d,t-atan2(x-centre[0],d-centre[1]),coat,.016)
x,d,h=local(-33.86,-13.791,paving)
carriage(x,d,-azimuth,'Horse chestnut')

group('22  •  Fountains, lanterns and the evening paseo')
beds=[(-46.71,-12.766,2.321,2.193),(-41.826,-8.651,2.963,1.919),
      (-36.555,-9.16,3.759,2.422),(-28.351,-9.131,3.52,1.943),
      (-21.9,-9.134,4.352,2.336),(-9.161,-9.134,2.171,1.969),
      (8.268,-9.119,2.292,2.167),(-48.171,-15.472,2.233,2.117),
      (-39.112,-15.457,4.913,2.943),(-17.681,-15.519,4.626,2.81),
      (-12.128,-15.872,1.871,1.899),(-6.161,-15.486,2.923,2.811)]
shrubs=[(-7.784,-30.164,.799,0),(-7.113,-31.073,.714,2),
        (-8.111,-23.514,.714,0),(-8.341,-23.977,.677,2),
        (8.874,-22.621,.793,0),(8.223,-22.971,.699,0),
        (7.846,-23.648,.771,2),(5.889,-25.886,.817,4),
        (-10.269,-36.084,.994,2),(-9.134,-35.281,.892,0)]
visitors=Random(3425)
routes=[]
for r,theta in [(40.691,4.783),(37.381,3.138),(33.628,4.919),(29.219,5.131),
                (18.63,6.279),(13.588,8.213)]:
    t=-89
    while t<84:
        t+=visitors.uniform(theta*.814,theta*1.263)
        a=radians(t)
        u=r+visitors.uniform(-.537,.449)
        x,d,z=radial(a,u,paving+(.018 if u>outer else .003))
        if abs(x)>37 or min(abs(a-b)*r for b in bridges)<1.747:
            continue
        if (u>39 and (abs(t)<13 or abs(t)>84)) or (u<20 and abs(t)<14):
            continue
        if hypot(x-fountain[0],d-fountain[1])<5.68:
            continue
        n=visitors.choice((1,1,2,2,2,3,4))
        if any(hypot(x-X,d-D)<R+.426 for X,D,R,c in shrubs):
            continue
        if any(hypot(x-X,d-D)<.814 for X,D,h in boulevard):
            continue
        routes.append((x,d,z,n))
for u,j in [(-.917,1),(-.463,6),(.791,3),(1.421,7)]:
    v,h=stair(j)
    routes.append((*local(u,v,step_level+h+.013),2))
for v in (-9.173,-12.443,-15.281,-20.117,-34.328,-56.557,-78.093):
    for j in range(24):
        u=3.693-j*3.514+visitors.uniform(-.783,.826)
        row=v+visitors.uniform(-.443,.327)
        x,d,z=local(u,row,paving+(.039 if row<-18.347 else .003))
        if abs(x)>35+.136*d or d< -115:
            continue
        if any(abs(u-X)<w/2+.431 and abs(row-Y)<L/2+.429 for X,Y,w,L in beds):
            continue
        if d> -64 or j%2==0:
            routes.append((x,d,z,visitors.choice((1,1,2,2,3))))
for i in range(17):
    a=2*pi*i/17
    r=visitors.uniform(3.456,3.843)
    routes.append((*local(r*cos(a),8.142+r*sin(a),paving+.137),visitors.choice((1,2,2,3))))
strollers('Plaza • evening paseo',4117,routes,palette,.488)

for t in (-85,-78,-71,-58,-51,-39,-32,-25,-10,-5,5,11,22,29,37,51,58,73,81):
    a=radians(t)
    x,d,z=radial(a,39.863,paving+.024)
    street_lamp(x,d,z,1.984,'double',22,-azimuth-a)
for i in range(18):
    u=-49.351+i*3.813
    if abs(u)<3.1:
        continue
    x,d,z=local(u,-17.941,paving+.021)
    street_lamp(x,d,z,2.114,power=23,rot=-azimuth)
for i in range(8):
    a=2*pi*i/8+pi/8
    x,d,z=local(6.837*cos(a),8.142+6.837*sin(a),paving+.02)
    street_lamp(x,d,z,2.141,'double',25,a-azimuth+half)


def ceramic_seat(x,d,z,t):
    p=city_parts()
    p.block(0,0,.164,1.337,.361,.314,'New brick')
    p.block(0,0,.311,1.383,.421,.071,'Snow')
    p.block(0,.139,.478,1.343,.127,.266,'Azul')
    p.block(0,.144,.642,1.381,.186,.073,'Snow')
    for j in range(7):
        u=(j-3)*.172
        p.block(u,.065,.498,.117,.033,.186,'Snow' if j%2 else 'Ochre')
    for s in (-1,1):
        p.block(s*.683,0,.243,.163,.481,.477,'Cordovan marble')
        p.block(s*.683,0,.479,.196,.514,.064,'Cobalt')
    p.draw('Plaza • ceramic seat',x,d,z,t)


for j in range(12):
    u=-47.213+j*4.483
    if abs(u)<3.4:
        continue
    ceramic_seat(*local(u,-17.329,paving+.003),pi-azimuth)
for a in (-76.133,-47.113,-26.694,9.161,36.123,51.327,72.612):
    t=radians(a)
    ceramic_seat(*radial(t,30.793,paving+.014),-azimuth-t)
for t in (-81.761,-70.387,-51.131,-41.814,-31.283):
    a=radians(t)
    x,d,z=radial(a,34.681,paving+.024)
    city_planter(x,d,z,1.416,.522,.277,'Azul',-azimuth-a)

group('23  •  Light on the brickwork')
# Rake along the brick arches with warm light. Cooler washes behind
# the domes outline the tower tops against the evening roofs.
for u,v,h,x,y,H,power,r,c in [
        (-8.961,-4.911,.961,-7.521,-.721,4.821,74,1.437,'ffb969'),
        (-4.117,-3.191,1.221,-3.626,-.146,3.692,49,.871,'ffcb7f'),
        (.537,-4.612,1.217,.291,-.263,4.819,64,1.411,'ffc877'),
        (4.177,-3.688,.781,4.113,-.146,3.911,47,.893,'ffbf71'),
        (8.311,-4.112,1.379,7.283,-.713,4.892,56,1.171,'ffbe71'),
        (5.821,-4.524,4.666,6.411,-.644,6.923,48,1.317,'ffd28d'),
        (-5.433,-4.281,4.431,-6.718,-.63,6.891,51,1.314,'ffce84'),
        (-2.961,-3.892,4.969,-1.911,-.411,7.818,45,.987,'ffd892'),
        (2.916,-3.973,4.856,.578,-.372,7.744,51,1.611,'ffce7b')]:
    lamp('Plaza • Puerta de Castilla',xyz(*local(u,front+v,h)),power,r,c,
         xyz(*local(x,front+y,H)))
for side in (-1,1):
    x=7.167*side
    for u,v,h,H,w,m in [(.981,-1.971,8.736,9.937,22,'ffba69'),
                        (-1.611,3.941,8.711,9.872,12,'a0d9ff')]:
        lamp('Plaza • cupola',xyz(*local(x+u,front+v,h)),w,.895,m,
             xyz(*local(x,front+.911,H)))
    a=side*pi/4
    lamp('Plaza • doors',xyz(*radial(a,radius-7.216,1.291)),107,1.421,'ffbf75',
         xyz(*radial(a,radius-.763,5.672)))
    for t in (-.059,.059):
        lamp('Plaza • stonework',xyz(*radial(a+t,radius-5.313,2.61)),36,1.127,'ffad63',
             xyz(*radial(a+t,radius-1.217,5.591)))
    for j in range(4):
        a=side*half
        t=azimuth+a+j*half+.341
        x,d,z=radial(a,tower_r,.011)
        for h,v,r,w,m in [(1.013,6.544,6.622,121,'ffc878'),(5.437,10.29,5.142,81,'ffa455'),
                          (10.531,13.696,4.911,61,'ffc364'),(13.851,16.927,4.146,73,'b3d6ff')]:
            lamp('Plaza • tower',xyz(x-r*sin(t),d-r*cos(t),h),w,1.529,m,xyz(x,d,v))
for t in (-83,-71,-58,-38,-27,-16,17,27,37,53,62,74):
    a=radians(t)
    lamp('Plaza • loggia',xyz(*radial(a,radius-4.316,1.461)),47,1.22,'ffb86e',
         xyz(*radial(a,radius,4.723)))
# Lower lights illuminate the oranges and the boat hulls while leaving
# the reflections of the arcades intact in the water pass.
for t,r in [(-79.4,24.067),(-25.91,25.711),(-3.971,23.377),(6.86,25.713)]:
    x,d,z=radial(radians(t),r,.219)
    wash=lamp('Rowboat • lantern',xyz(x+.418,d-1.178,1.464),8,.83,'ffe0a3',xyz(x,d,z))
    wash.visible_glossy=False
for t in (-71,-58,-46,-33,-23,-9,-2,5,11,22,32,43,53,71):
    x,d,z=radial(radians(t),31.89,paving)
    lamp('Bitter orange',xyz(x+.641,d-1.283,z+.271),14,.994,'ffca7b',xyz(x,d,z+2.127))
lamp('Bronze vane',xyz(9.621,27.244,6.692),17,1.227,'ffd79c',xyz(10.412,29.74,8.678))
lamp('Bandera',xyz(*local(1.731,front-.942,9.684)),13,.947,'ffe7c7',
     xyz(*local(.527,front+2.177,10.914)))

group('24  •  Bougainvillea and low planting')
petals=Batch([foliage('Bougainvillea '+h,h) for h in ('264d23','46712a','72913c','a1b441')])
blossoms=Batch([surface('Bloom '+h,h,glow=.213) for h in
                ('b12155','f43375','f96386','ff91ad','ffb667','ffe8c2')])
petal_rng=Random(471)


def flowerbed(x,d,z,r,tone,shrub=1):
    # Irregular clumps, deep shadows in the centre and a ring of bracts
    # standing a little above the foliage at the sunward edge.
    for j in range(round(46*r*r)):
        a=j*2.399
        f=petal_rng.random()**.5
        X,Y=r*f*cos(a),r*f*sin(a)
        p=xyz(x+X,d+Y,z+.057)
        height=shrub*(.132+.561*sqrt(1-f*f)*petal_rng.uniform(.636,1.123))
        spray=p+up*height
        for k in range(12):
            t=k*2.4+a
            width=petal_rng.uniform(.048,.091)
            tip=spray+xyz(cos(t)*width*2.61,sin(t)*width*2.61,petal_rng.uniform(-.076,.131))
            petals.leaf(p,tip,width,t+pi*.5,petal_rng.choice([0,1,1,2,2,3]),.096)
        if j%4 and f<.958:
            spray+=up*petal_rng.uniform(.094,.154)
            h=petal_rng.choice([tone,tone,tone+1])
            for k in range(9):
                t=k*2.4
                v=xyz(cos(t)*.075,sin(t)*.075,.039+.006*k)
                blossoms.leaf(spray,spray+v,.05,t+pi*.5,h if k%2 else tone+1,.035)


# Rose-coloured sprays alternate with the clipped beds along the
# shaded avenue. Keep a broad break on the axis of the two bridges.
for j,(u,v,r) in enumerate([(-46.71,-12.766,1.051),(-42.21,-8.651,.937),(-41.31,-8.63,.828),
                           (-37.164,-9.014,1.291),(-36.213,-9.238,.821),(-35.714,-9.268,.737),
                           (-29.018,-9.115,.921),(-27.644,-9.135,.736),(-22.657,-9.134,1.221),
                           (-20.79,-9.213,.921),(-9.161,-9.134,.981),(8.268,-9.119,1.113),
                           (-48.171,-15.472,.974),(-40.212,-15.34,1.418),(-39.072,-15.621,1.215),
                           (-38.171,-15.478,1.483),(-18.316,-15.529,1.493),(-16.839,-15.177,1.213),
                           (-12.128,-15.872,.863),(-6.161,-15.486,1.373)]):
    x,d,z=local(u,v,paving+.018)
    flowerbed(x,d,z+.163,r,0 if j%3 else 2,1.884)
for u,v,w,L in beds:
    p=city_parts()
    p.block(0,0,.091,w,L,.199,'Footing')
    p.block(0,0,.176,w+.071,L+.076,.044,'Marble shade')
    p.block(0,0,.191,w-.117,L-.117,.026,'earth')
    p.draw('Garden bed',*local(u,v,paving),-azimuth)
for x,d,r,c in shrubs:
    flowerbed(x,d,paving+.026,r,c,1.28)
for u in hedge_u:
    for v in hedge_v:
        x,d,z=local(u,v,paving+.011)
        if d< -122 or abs(x)>45+.127*d:
            continue
        p=city_parts()
        p.block(0,0,.071,2.71,7.133,.164,'Garden kerb')
        p.block(0,0,.061,2.431,6.773,.21,'Topiary')
        p.draw('Road bed',x,d,z,-azimuth)
        for j in (-1,0,1):
            X,D,h=local(u,v+j*1.813,z+.159)
            flowerbed(X,D,h,1.112,2*((j+int(u))%3),1.247)
petals.flush('Laranjeiras • flower beds')['breeze']=.177
blossoms.flush('Trailing flowers')

group('25  •  The hills')
skyline_hills=District('Wooded ridge • Aljarafe',434,.629)
tile('Faded hills','958f71','766c62',.892,.033)


def hills(i,j):
    x=.18*(i-351)
    d=48.633+.411*j
    z=-.439+.391*sin(x*.37+.767)+.412*sin(x*.135)+.298*noise((x*.376,d*.149,.873))
    z+=1.132*exp(-((x-31.147)/13.186)**2)+.741*exp(-((x+16.296)/9.247)**2)
    return xyz(x,d,z-.034*(j-11)**2)


grid_mesh(skyline_hills.name,702,28,hills,skyline_hills.tone('Faded hills'))

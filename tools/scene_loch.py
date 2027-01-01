"""A whitewashed croft, a timber reading room and an autumn Highland loch.

The place is invented. The view runs west-south-west, about 250 degrees, down a sea loch to its mouth,
so that the October sun sets over the open water. A tower castle on an islet, a village with its kirk
and pier, a lighthouse on the cape, a ferry and an islet with Scots pines lie on the way. Beyond them
four planes of hills overlap like the wings of a stage.
"""
from math import hypot, radians
from random import Random
from city_kit import city_parts
from civic import rings
from country_homes import Frame, finish
from hillside import aim_camera, color, foliage, key, moments, sun, sunset, summit


# Hold the house at the same scale on both lenses. Turn the building around
# the ridge so the view catches the gable window as well as the old façade.
elevation = 13.15
distance, target, centre = 151.25, 2.98, .82
angle = radians(elevation)
aim_camera(xyz(centre,-distance*cos(angle),target+distance*sin(angle)),elevation,495)
# Skimming light across the harl keeps texture in the whitewash and lets the
# shadows of the roof edge and the window bars reach into the thick wall.
key(sun.data,'energy',4.791,frames['evening'])
key(sun,'rotation_quaternion',xyz(1,-.17,.364).to_track_quat('Z','Y'),frames['evening'])
az = radians(30.75)
ax, ay = xyz(cos(az),sin(az),0), xyz(-sin(az),cos(az),0)
origin = xyz(-.216,.358,0)
deck = .434
left, right = -1.898, 7.998
front = -2.616
eave, ridge = 3.667, 5.962
wing = -6.677
door = 3.304
stair = 1.312


def croft(x,y,z):
    return origin+ax*x+ay*y+up*z


def block(x,y,z,w,d,h,mat,b=.009,turn=0):
    return box(croft(x,y,z),(w,d,h),mat,b,az-yaw+turn)


def post(x,y,bottom,top,r,mat,tip=None,n=12):
    return rod(croft(x,y,bottom),croft(x,y,top),r,mat,tip,n)


def bar(a,b,r,mat,n=8):
    return rod(croft(*a),croft(*b),r,mat,n=n)


group('10  •  Lime harl and sandstone')
surface('Lime harl','fffcf1',.85,texture=('d9cbb9',(5.7,6.1,4.7),.151))
surface('Limewash','fff8ee',.81,texture=('d4c5ad',(8,7,4),.078))
surface('Stone reveal','d7cbbb',.81,texture=('9d8a78',(8,5,7),.039))
surface('Sash','f7eed9',.43,texture=('bfaf93',(.6,7,14),.006))
surface('Sage','627050',.59,texture=('384937',(14,6,.86),.012))
surface('Sage edge','8b966f',.47,texture=('485d39',(12,7,1.2),.012))
surface('Sage shadow','313b2f',.63,texture=('182917',(11,7,1.2),.012))
surface('Aged brass','c09049',.33,.81)
surface('Cast iron','302d2e',.43,.56,('191719',(14,7,9),.009))
surface('Lead','645f63',.43,.467,('31353e',(8,7,13),.012))
surface('Warm shade','ffd098',.62,glow=1.326)
surface('Lamp glass','ffcb7c',.39,glow=8)
surface('Oatmeal linen','e3cb9a',texture=('99755b',(36,37,41),.007))
surface('Ochre','cf8446',texture=('a15f30',(22,21,31),.004))
surface('Olive book','72713c',texture=('454825',(9,8,1),.004))
surface('Fired clay','c27b4c',texture=('724129',(7,6,3),.021))
surface('Soapstone','676459',texture=('3d3b35',(6,8,8),.036))
surface('Stoneware','ceab7d',texture=('806045',(8,9,3),.02))
surface('Earthenware','f8e8c7',.31,texture=('967d63',(9,8,4),.014))
iron = 'Cast iron'
harl = 'Lime harl'
glazing.node_tree.nodes['Mix Shader'].inputs[0].default_value = .108

# A continuous stone relief under the lime coat. Using world coordinates
# carries the larger stones across each lintel and the neighbouring pier.
nt = material(harl).node_tree
mottle = nt.nodes['Noise Texture']
grain = nt.nodes.new('ShaderNodeVectorMath')
grain.operation = 'MULTIPLY'
grain.inputs[1].default_value = (2.11,2.22,3.95)
nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],grain.inputs[0])
stones = nt.nodes.new('ShaderNodeTexVoronoi')
stones.feature = 'DISTANCE_TO_EDGE'
stones.inputs['Scale'].default_value = 1
nt.links.new(grain.outputs[0],stones.inputs['Vector'])
coat = nt.nodes.new('ShaderNodeMapRange')
coat.interpolation_type = 'SMOOTHSTEP'
coat.inputs['From Max'].default_value = .149
coat.inputs['To Max'].default_value = .241
nt.links.new(stones.outputs['Distance'],coat.inputs[0])
relief = nt.nodes.new('ShaderNodeMath')
relief.operation = 'ADD'
nt.links.new(mottle.outputs[0],relief.inputs[0])
nt.links.new(coat.outputs[0],relief.inputs[1])
nt.links.new(relief.outputs[0],nt.nodes['Bump'].inputs['Height'])


def gable(x0, x1, half, base, top, mat):
    verts = [croft(x,y,z) for x in (x0,x1) for y,z in
             ((-half,base),(half,base),(0,top))]
    return mesh('Crow step',verts,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],mat)


# A hollow shell with deep openings. The warm reveal comes from the rooms
# and the real sash bars rather than from colouring a solid wall yellow.
block((left+right)/2,0,deck-.029,right-left,5.15,.124,'Floor')
block((left+right)/2,0,eave-.061,right-left,5.115,.16,'Silk')
block((left+right)/2,2.449,(eave+deck)/2,right-left,.334,eave-deck,harl)
for x in (left+.171,right-.171):
    block(x,0,(eave+deck)/2,.342,5.214,eave-deck,harl)
    gable(x-.176,x+.176,2.623,eave-.01,ridge+.059,harl)


def front_wall(a,b,z0,z1):
    if b-a>.003 and z1>z0:
        block((a+b)/2,front+.183,(z0+z1)/2,b-a,.366,z1-z0,harl,.012)


def sash(x,w,lo,hi):
    y = front+.163
    for side in (-1,1):
        block(x+side*(w/2-.034),y,(lo+hi)/2,.078,.122,hi-lo,'Sash')
        block(x+side*(w/2+.029),front+.154,(lo+hi)/2,.064,.342,hi-lo,'Limewash',.011)
    for z in (lo+.035,hi-.031):
        block(x,y,z,w,.12,.078,'Sash')
    block(x,front-.004,lo-.048,w+.218,.463,.107,'Stone reveal',.016)
    block(x,front-.025,lo+.004,w+.225,.456,.048,'Limewash')
    block(x,front+.053,hi+.078,w+.374,.294,.152,'Limewash',.019)
    block(x,y-.049,(lo+hi)/2,w,.117,.063,'Sash')
    for half in range(2):
        bottom, top = lo+half*(hi-lo)/2, lo+(half+1)*(hi-lo)/2
        pane = y+.026-half*.047
        for sign in (-1,1):
            block(x+sign*w/6,pane-.022,(bottom+top)/2,.022,.044,top-bottom,'Sash',.003)
        block(x,pane-.029,(bottom+top)/2,w,.052,.028,'Sash',.003)
        mesh('Glazing • sash',[croft(u,pane,z) for u,z in
             ((x-w*.5,bottom),(x+w*.5,bottom),(x+w*.5,top),(x-w*.5,top))],[(0,1,2,3)],glazing)


windows = ((.586,1.076,1.236,2.991),(6.055,1.069,1.236,2.991))
end = left
for x,w,lo,hi in (windows[0],(door,1.224,deck,2.981),windows[1]):
    start = x-w*.5
    front_wall(end,start,deck,eave)
    front_wall(start,x+w*.5,deck,lo)
    front_wall(start,x+w*.5,hi,eave)
    if x!=door:
        sash(x,w,lo,hi)
    end = x+w*.5
front_wall(end,right,deck,eave)

group('11  •  Six-panel door and storm lamp')
for side in (-1,1):
    block(door+side*.585,front+.11,1.691,.108,.231,2.56,'Sage edge')
    block(door+side*.626,front+.104,1.70,.09,.33,2.591,'Limewash')
block(door,front+.068,2.982,1.265,.178,.101,'Sage edge')
block(door,front+.003,3.056,1.492,.324,.144,'Limewash')
block(door,front+.122,1.579,1.106,.108,2.284,'Sage shadow')
block(door,front+.064,2.687,1.071,.138,.071,'Sage')
block(door,front+.018,deck+.03,1.203,.446,.063,'Stone reveal')
for j in range(4):
    block(door+(j-1.5)*.354,front+.079,2.829,.031,.061,.258,'Sage edge')
mesh('Glazing • transom',[croft(door+x,front+.132,z) for x,z in
     ((-.527,2.702),(.527,2.702),(.527,2.961),(-.527,2.961))],[(0,1,2,3)],glazing)
for x in (-.473,0,.473):
    block(door+x,front+.043,1.576,.136,.083,2.239,'Sage')
for z,h in ((.561,.172),(1.19,.131),(1.71,.143),(2.597,.136)):
    block(door,front+.039,z,1.049,.082,h,'Sage')
for sign in (-1,1):
    x = door+sign*.238
    for a,b in ((.661,1.114),(1.274,1.618),(1.801,2.511)):
        block(x,front+.043,(a+b)/2,.332,.046,b-a,'Sage edge')
        block(x,front+.018,(a+b)/2,.273,.032,b-a-.054,'Sage',.013)
block(door,front-.023,1.721,.328,.039,.083,'Aged brass')
block(door,front-.04,1.717,.261,.019,.039,iron)
block(door-.434,front-.029,1.527,.082,.034,.211,'Aged brass')
ball(croft(door-.434,front-.108,1.556),(.056,.067,.056),'Aged brass')
block(door,front-.046,3.389,.134,.074,.196,iron)
for j in range(9):
    def neck(t):
        return croft(door,front-.051-.182*(1-cos(t*pi)),3.403+.136*sin(t*pi))
    rod(neck(j/9),neck((j+1)/9),.021,iron,n=8)
post(door,front-.415,3.316,3.416,.061,iron)
post(door,front-.415,3.188,3.339,.215,iron,.064,22)
post(door,front-.415,3.158,3.188,.218,iron,n=22)
ball(croft(door,front-.415,3.151),(.083,.083,.086),'Lamp glass')
lamp('Porch light',croft(door,front-.42,3.028),32,.246,'ffb766',croft(door,front-.117,2.008))
lamp('Storm lantern',croft(door,front-.413,3.038),6.6,.132,'ffbd67')


group('12  •  Ballachulish slate')
slate = []
for i,(light,dark) in enumerate((('686875','393e48'),('74747c','43454b'),('71717c','353943'),
                                 ('635f60','31333e'),('777377','424552'),('656574','353748'))):
    label = 'Roof slate '+str(i)
    slate.append(surface(label,light,.53,.093,(dark,(6,7,12),.047)))
surface('Lichen gold','ae8b44',texture=('665e35',(9,7,7),.022))
surface('Attic glass','4b5864',.24,.36)
pane = material('Attic glass').node_tree.nodes['Principled BSDF']
pane.inputs['Emission Color'].default_value = color('ffb062')
for f,phase in moments:
    key(pane.inputs['Emission Strength'],'default_value',
        {'night':.819,'dusk':.808,'evening':.361,'day':.022,'dawn':.427}[phase],f)
pitch = atan2(ridge-eave,2.688)
roof_length = 2.733/cos(pitch)
mid = (left+right)*.5


def tile(x,side,q,h,w,d,thick,mat,b=.005):
    ob = block(x,side*(q*cos(pitch)+h*sin(pitch)),ridge-q*sin(pitch)+h*cos(pitch),
               w,d,thick,mat,b)
    ob.rotation_euler.x = -side*pitch
    return ob


for side in (-1,1):
    tile(mid,side,roof_length/2,-.068,right-left-.17,roof_length,.184,'Lead')
    lo,hi = left+.18,right-.18
    for j in range(15):
        # Overlapping courses with split slates at alternate verges.
        step = roof_length/15
        width = (hi-lo)/29
        for i in range(29+j%2):
            a = max(lo,lo+(i-.5*(j%2))*width)
            b = min(hi,lo+(i+1-.5*(j%2))*width)
            h = rand(.038,.053)
            ob = tile((a+b)/2,side,(j+.503)*step+rand(-.008,.008),h,b-a-.009,
                      step+.016,.047,choose(slate),.006)
            ob.rotation_euler.x -= side*.037
    for x in (left+.078,right-.078):
        tile(x,side,roof_length/2,.041,.261,roof_length+.099,.187,'Limewash',.018)
    gutter_y = side*2.765
    bar((left+.047,gutter_y,eave-.058),(right-.047,gutter_y,eave-.058),.067,iron,12)
    for j in range(9):
        x = left+.408+1.128*j
        bar((x-.029,gutter_y,eave-.058),(x+.029,gutter_y,eave-.058),.075,'Lead',10)
    x = right-.137
    bar((x,gutter_y,eave-.06),(x,side*2.682,eave-.274),.054,iron)
    post(x,side*2.682,deck,eave-.255,.051,iron)
    for z in (.78,1.89,3.01):
        post(x,side*2.682,z,z+.04,.061,'Lead')

# A run of half-round ridge caps and two copper-flashed roof lights.
for i in range(29):
    a = left+.112+(right-left-.224)*i/29
    b = left+.112+(right-left-.224)*(i+1)/29
    bar((a,0,ridge+.048),(b-.008,0,ridge+.048),.128,choose(slate),12)
for x in (.786,5.573):
    q = 1.887
    tile(x,-1,q,.097,1.017,1.096,.051,'Lead')
    tile(x,-1,q,.136,.823,.988,.077,iron)
    tile(x,-1,q,.182,.683,.846,.043,'Attic glass')
    for s in (-1,1):
        tile(x+s*.373,-1,q,.199,.046,.962,.062,'Stone reveal')
        tile(x,-1,q+s*.454,.206,.804,.043,.062,'Stone reveal')
    tile(x,-1,q,.213,.026,.843,.033,'Lead')

# A little ochre lichen along the shaded beds of the slates.
weather = Batch(['Lichen gold','Lichen','Soapstone'])
for i in range(243):
    x = rand(left+.228,right-.248)
    q = rand(.104,roof_length-.071)
    if cos(x*2.371+q*4.2)+sin(x*.76-q*2.347)<.241:
        continue
    p = croft(x,-q*cos(pitch)-.086*sin(pitch),ridge-q*sin(pitch)+.086*cos(pitch))
    slope = ay*cos(pitch)+up*sin(pitch)
    for j in range(7):
        r = rand(.009,.046)
        s = p+ax*rand(-.101,.104)+slope*rand(-.053,.072)
        weather.face([s-ax*r,s-slope*r*.853,s+ax*r*.941,s+slope*r],choose([0,0,1,2]))
weather.flush('Slate lichen')


group('13  •  Paired chimney pots')
surface('Stack mortar','81786b',texture=('48403b',(4,5,7),.029))
stack = []
for i,(light,dark) in enumerate((('a19782','635845'),('888077','514a45'),('b5a38d','655441'),
                                ('9f917a','695742'),('a2a095','544d42'))):
    stack.append(surface('Quarried block '+str(i),light,texture=(dark,(7,6,9),.054)))
surface('Chimney pot','cb9362',texture=('865432',(9,11,6),.021))
for x in (left+.138,right-.138):
    block(x,0,ridge+.241,.659,.779,1.329,'Stack mortar')
    for j in range(5):
        z = ridge-.28+j*.26
        count = 1+j%2
        for i in range(count):
            block(x+.703*((i+.5)/count-.5),0,z,.706/count-.012,.835,.247,choose(stack),.019)
    block(x,0,ridge-.166,.772,.882,.104,'Lead')
    block(x,0,ridge+.914,.843,.979,.141,'Stone reveal',.026)
    block(x,0,ridge+1.008,.81,.938,.058,'Lead')
    for sign in (-1,1):
        y = sign*.192
        post(x,y,ridge+1.027,ridge+1.349,.139,'Chimney pot',.122,18)
        post(x,y,ridge+1.343,ridge+1.432,.156,'Chimney pot',.153,18)
        post(x,y,ridge+1.43,ridge+1.438,.117,iron,n=18)


group('14  •  Brass lamps and window seats')
def lamp_shade(x,y,z,power,r):
    post(x,y,z-.086,z+.198,r,'Warm shade',r*.621,16)
    post(x,y,z-.112,z-.081,r*.642,'Lamp glass')
    lamp('Reading light',croft(x,y,z-.134),power,.239,'ffb45c')


def shelf(x0,x1,y,z,n):
    for i in range(n):
        z0 = z+i*.414
        block((x0+x1)/2,y,z0,x1-x0,.304,.056,wood)
        x = x0+.053
        while x<x1-.082:
            w = rand(.051,.119)
            h = rand(.209,.347)
            block(x+w/2,y,z0+h*.5+.03,w-.008,.218,h,
                  choose(['Olive book','924533','8d5437','6f6e63','dcc8a3','474c54','86633f']),.004)
            x += w
            if rng.random()<.071:
                x += rand(.07,.218)


for i,(x,w,lo,hi) in enumerate(windows):
    # Splayed window seats and parted curtains leave the upper panes clear.
    block(x,-1.929,1.044,1.679,.721,.282,oak)
    for sign in (-1,1):
        for j in range(5):
            block(x+sign*(.441+j*.052),-2.167+.04*cos(pi*j),2.201,
                  .091,.099,1.989,'Ochre',.037)
    block(x,-.042,2.013,3.958,.197,3.184,'Warm oak')
    block(x+.221,-.186,2.533,1.53,.081,.757,wood)
    block(x+.221,-.249,2.533,1.428,.051,.642,'Linen')
    block(x+.221,-.291,2.533,.894,.036,.46,'Olive book')
    block(x,-.608,1.119,2.773,.872,1.272,oak)
    for j in range(7):
        block(x-1.11+j*.364,-1.076,1.157,.342,.096,1.165,
              choose(['Quarter sawn oak','Warm oak']))
    if i:
        shelf(x-.48,x+1.706,-.359,1.809,3)
    p = x+.256
    post(p,-1.886,1.201,1.314,.121,'Fired clay',.094)
    post(p,-1.886,1.309,1.642,.027,'Aged brass')
    lamp_shade(p,-1.886,1.721,52,.259)
    lamp('Firelight',croft(x+.196,-.897,2.974),68,1.038,'ffbd77',
         croft(x-.518,-.361,1.742))
    block(x+(.834 if i else -.361),-1.978,1.259,.28,.176,.031,'Olive book')
block(door,-1.024,2.142,1.343,.194,2.968,oak)
lamp('Hall',croft(door,-1.527,2.61),41,.34,'ffbd71')


group('15  •  Charred timber reading room')
cladding = []
for i,(light,dark) in enumerate((('443b34','201d1d'),('514940','292222'),
                                ('2d292a','1b191b'),('453a31','1d1916'))):
    cladding.append(surface('Charred larch '+str(i),light,.76,.015,(dark,(23,8,.54),.032)))
surface('Anthracite','3b3c44',.41,.37,('21242c',(1,4,6),.009))
surface('Roof seam','22232c',.33,.43)
surface('Glazing bars','28252a',.42,.44)
surface('Hearth','786957',.53,texture=('3e3932',(5,3,5),.061))
room = (wing+left)*.5
half = 2.401
gutter = 3.316
apex = 5.009
an = atan2(apex-gutter,half)
length = half/cos(an)
width = left-wing
block(room,0,deck+.029,width,half*2,.124,'Floor')
for side in (-1,1):
    block(room,side*(half-.12),(gutter+deck)/2,width,.169,gutter-deck,wood)
    for j in range(33):
        x = wing+width*(j+.5)/33
        block(x,side*half,(gutter+deck)/2,width/33-.009,.13,gutter-deck,
              choose(cladding),.004)
    def sheet(x,q,h,w,l,t,mat):
        ob = block(x,side*(q*cos(an)+h*sin(an)),apex-q*sin(an)+h*cos(an),
                   w,l,t,mat,.004)
        ob.rotation_euler.x = -side*an
    sheet(room-.046,length/2,-.075,width+.187,length+.117,.163,oak)
    sheet(room-.046,length/2,.058,width+.191,length+.131,.118,'Anthracite')
    for j in range(11):
        sheet(wing-.117+(width+.131)*j/10,length/2,.146,.034,length+.137,.083,'Roof seam')
    sheet(wing-.138,length/2,.037,.173,length+.211,.316,'Glazing bars')
    block(room-.049,side*(half+.079),gutter+.018,width+.216,.101,.131,'Roof seam')
    block(wing-.126,side*(half-.007),(gutter+deck)/2,.193,.182,gutter-deck,'Glazing bars')
block(room-.057,0,apex+.131,width+.228,.145,.074,'Anthracite')
block(wing-.126,0,deck+.107,.193,half*2,.163,'Glazing bars')
block(wing-.126,0,gutter-.119,.168,half*2,.063,'Glazing bars')
for y in (-1.134,0,1.134):
    top = apex-abs(y)*sin(an)/cos(an)
    block(wing-.135,y,(deck+top)/2,.114,.053,top-deck,'Glazing bars')
pane_x = wing-.089
mesh('Glazing • picture window',[croft(pane_x,y,z) for y,z in
     ((half,deck+.112),(-half,deck+.112),(-half,gutter),(0,apex),(half,gutter))],
     [(0,1,2,4),(4,2,3)],glazing)
# Interior cedar boarding and a fitted bookcase run into the old gable wall.
block(room,half-.221,1.96,width-.122,.153,3.054,'Quarter sawn oak')
for x in (-6.502,-5.526,-4.55,-3.574,-2.598):
    block(x,half-.353,1.845,.059,.396,2.72,wood)
shelf(-6.474,-2.612,half-.377,.654,6)
block(-4.696,-.137,deck+.123,3.606,3.612,.023,'Oatmeal linen')
sofa(*croft(-5.59,-.365,deck+.151),1.47,az-yaw-pi/2+.193)
post(-6.107,1.009,deck+.091,deck+.148,.247,iron,n=16)
post(-6.107,1.009,deck+.146,1.906,.027,'Aged brass')
lamp_shade(-6.107,1.009,2.074,72,.337)
post(-5.859,.654,deck+.121,.965,.061,wood,n=10)
post(-5.859,.654,.948,1.012,.329,oak,n=20)
post(-5.868,.616,1.008,1.147,.078,'Earthenware',.073,14)
block(-3.892,-2.114,1.029,1.782,.408,1.137,'Hearth',.019)
lamp('Recess light',croft(-4.751,.448,3.206),117,1.491,'ffb970',croft(-5.441,2.103,1.938))
lamp('Rafter light',croft(-4.408,.147,4.324),47,.776,'ffba79')


group('16  •  Flagstone terrace')
surface('Pointing','787167',texture=('504944',(9,7,14),.035))
surface('Worn flags','afa696',texture=('76685e',(3,4,7),.056))
surface('Blue flags','9d9ba1',texture=('645e5f',(3,5,7),.053))
surface('Rust flags','b69a82',texture=('776154',(3,5,7),.057))
surface('Sandstone steps','b4a08d',texture=('837264',(7,6,4),.036))
edge = -4.263
outside = wing-.506
east = right+.35
block((east+outside)*.5,(edge+2.86)*.5,.081,east-outside,2.86-edge,.582,'Pointing',.016)
for j in range(12):
    size = .866 if j%3 else .709
    depth = (2.86-edge)/12
    for i in range(23):
        a = max(outside,outside+size*(i-(j%2)*.473))
        b = min(east,outside+size*(i+1-(j%2)*.473))
        if b-a<.079:
            continue
        y = edge+(j+.5)*depth
        if a>wing and b<right and -2.11<y<2.1:
            continue
        block((a+b)*.5,y,deck-.037+rand(-.005,.005),b-a-.017,depth-.016,.074,
              choose(['Worn flags','Worn flags','Blue flags','Rust flags']),.013)


def wall(length,place,heading):
    # Bond the fieldstones in three courses. The lowest course extends into
    # the hill, including the corners exposed by the wide camera.
    for j in range(3):
        count = round(length/(.47 if j%2 else .536))
        step = length/count
        for i in range(count):
            t = (i+.5)*step+rand(-.021,.021)
            z = -.117+j*.212+rand(-.017,.017)
            size = (step*rand(.476,.522),rand(.131,.194),rand(.102,.126))
            ob = rock(place(t,z),size,True)
            ob.rotation_euler.z += az-yaw+heading


for a,b in ((outside,stair-.964),(stair+.964,east)):
    wall(b-a,lambda t,z: croft(a+t,edge-.027,z),0)
for x in (outside,east):
    wall(2.86-edge,lambda t,z: croft(x,edge+t,z),pi/2)
for j in range(3):
    z = deck-(j+1)*.179
    y = edge-.19-.379*j
    block(stair,y,z-.138,1.919,.407,.264,'Pointing')
    for i in range(3):
        block(stair+(i-1)*.644,y-.022,z-.047,.634,.392,.094,'Sandstone steps',.013)
for sign in (-1,1):
    for j in range(2):
        ob = rock(croft(stair+sign*1.067,edge-.273-j*.331,-.072-j*.057),(.174,.184,.187),True)
        ob.rotation_euler.z += az-yaw


group('17  •  Timber bench and glazed pots')
surface('Old bench','aa8d6d',texture=('64513e',(.91,16,23),.02))
surface('Heather wool','c3ae8b',texture=('7c6654',(35,27,42),.009))
surface('Wool check','704c3a',texture=('442f29',(35,29,43),.01))
bx,by = -3.692,-2.987
for sign in (-1,1):
    x = bx+sign*1.029
    block(x,by-.281,deck+.332,.076,.074,.671,'Old bench')
    block(x,by+.293,deck+.511,.079,.081,1.028,'Old bench').rotation_euler.x = -.112
    block(x,by,deck+.672,.084,.758,.077,'Old bench')
    block(x,by,deck+.372,.083,.734,.077,'Old bench')
    block(bx,by+sign*.273,deck+.313,2.054,.069,.119,'Old bench')
for j in range(7):
    block(bx,by-.267+j*.088,deck+.423,2.113,.079,.044,'Old bench',.005)
for j in range(21):
    block(bx+(j-10)*.094,by+.311,deck+.704,.066,.062,.524,'Old bench').rotation_euler.x = -.132
block(bx,by+.334,deck+.971,2.153,.086,.122,'Old bench')
# Recess the lamp under the folded edge. Its gentle pool picks out the bench
# and the vertical grain of the dark boards after the sunlight has gone.
block(bx,-half-.078,gutter-.059,.153,.067,.018,'Warm shade')
lamp('Bench light',croft(bx,-half-.104,gutter-.128),8.4,.268,'ffbf77',
     croft(bx,-half-.428,deck+.412))


def blanket(i,j):
    x = bx-.549+(i/24-.5)*.53
    f = j/30
    y = by-.33+max(0,f-.242)*.76
    z = deck+.227+min(f,.242)
    z += .013*sin(i*1.142+f)+.007*sin(i*2.83)
    return croft(x,y,z)


rug = grid_mesh('Wool throw',24,30,blanket,['Heather wool','Wool check'])
for i,p in enumerate(rug.data.polygons):
    p.material_index = int((i//30)%9 in (0,2) or (i%30)%11 in (1,3))
for i in range(13):
    p = blanket(i*2,0)
    rod(p,p-up*rand(.062,.113),.009,'Heather wool',n=5)


fleurs = Batch([foliage('Lavender '+h,h) for h in
                ('3b4729','6c752e','879645','7d426c','b27898','b69aba','6a3e58')])
def pot(x,y,z,r,h,bloom=True):
    post(x,y,z,z+h,r*.731,'Stoneware',r,18)
    post(x,y,z+h*.872,z+h*1.014,r*1.057,'Stoneware',r*1.098,18)
    post(x,y,z+h,z+h*1.023,r*.961,'Soapstone')
    p = croft(x,y,z+h)
    for j in range(146):
        a = 2.399*j
        v = ax*cos(a)+ay*sin(a)
        f = rand(.126,1)
        root = p+v*(r*f*.468)
        tip = p+(v*(f*1.328)+up*rand(.673,1.389)*(1.5-.71*f))*r
        fleurs.leaf(root,tip,.026,a+az-yaw+pi/2,j%3,.041)
        if bloom and j%2==0:
            q = tip+(tip-root)*.39
            fleurs.leaf(tip,q,.021,a+az-yaw+pi/2,choose([3,3,4,5,6]))
    fleurs.flush('Hydrangea • lavender')


for side in (-1,1):
    pot(door+side*1.218,-3.162,deck,.297,.456)
pot(-5.533,-3.087,deck,.323,.513,False)
pot(-6.073,1.854,deck+.114,.252,.344,False)


group('18  •  Croft and shore')
surface('Heather peat','99844b',texture=('5e4d31',(1.14,1.27,1.316),.159))
surface('Shell and granite','c9ad86',texture=('877158',(6,8,4),.047))
surface('Scree','938c76',texture=('5f594d',(12,13,12),.033))
level = -2.114


def ease(x):
    t = min(1,max(0,x))
    return t*t*(3-2*t)


def shore(x):
    return 21.3+1.707*sin(.232*x+.561)+.834*cos(.436*x)+.434*sin(1.537*x)


def land(x,d):
    # Soft ground rises away from the croft before rolling down to the loch.
    u = (x+.216)*cos(az)+(d-.358)*sin(az)
    v = -(x+.216)*sin(az)+(d-.358)*cos(az)
    rim = max(-7.82-u,u-8.953,-5.6-v,v-3.5)
    hummock = (.271*sin(.411*x+.234*d)+.158*cos(.861*x-.371*d)+.064*sin(1.732*x+.842*d)
               +.056*cos(2.264*x-.917*d)+.047*sin(2.81*d-.89*x))
    path = ease((abs(way(d)-x)-.663)/2.12) if d<0 and abs(x)<7 else 1.
    ground = -.182+ease(rim/3.842)*(.154+.876*path*hummock+.078*abs(x)*ease((abs(x)-8)/7))
    waterline = shore(x)
    return ground-(ground-level+.5)*ease((d-waterline+5.018)/6.867)


def ground(i,j):
    x,d = i*.243-30.618,j*.238-70.448
    return xyz(x,d,land(x,d))


# C1-continuous bends keep the path tangent to the steps. Each end of the
# gravel ribbon is buried in the turf instead of ending in a vertical strip.
steps = croft(stair,edge-1.074,-.117)
start_x = steps.dot(xyz(1,0,0))
start_d = steps.dot(xyz(0,1,0))
walk = ((0,start_x,.492),(2.9,start_x+.336,-.173),(11.3,.434,-.195),
        (15.61,.145,.073),(24.47,2.248,.248),(29.543,2.795,-.082),
        (41.728,-1.643,-.162),(50.734,-2.138,.104),(72,1.252,.072))


def way(d):
    t = max(-.7,start_d-d)
    for i,(b,q,m) in enumerate(walk[1:]):
        if t<=b:
            a,p,n = walk[i]
            u = (t-a)/(b-a)
            return p+(q-p)*u*u*(3-2*u)+(b-a)*u*(1-u)*(n*(1-u)-m*u)
    return walk[-1][1]


def verge(d):
    return .608+.062*sin(.33*d)+.029*sin(1.067*d)+.021*cos(4.044*d)+.252*exp(-.194*(d-start_d)**2)


def gravel(i,j):
    d = start_d+.647-(420-j)*.164
    t = i/7-1
    x = way(d)+t*verge(d)
    z = land(x,d)+.042-.089*t**10+.006*cos(17*x+8*d)
    return xyz(x,d,z)


grid_mesh('Shore turf',252,432,ground,'Heather peat')
grid_mesh('Towpath',14,420,gravel,'Shell and granite')


group('19  •  Loch water and rocky promontories')
pond = material('Fjord').node_tree
for node in pond.nodes:
    if node.type=='BUMP':
        node.inputs['Distance'].default_value = .038
    elif node.type=='VALTORGB':
        node.color_ramp.elements[0].color = color('192638')
        node.color_ramp.elements[1].color = color('454a5c')
    elif node.type=='BSDF_PRINCIPLED':
        node.inputs['Roughness'].default_value = .122
        node.inputs['Metallic'].default_value = .484


def wave(i,j):
    d = 9.24+.206*j
    x = (i-128)*.231*(1+d/focus)
    drift = .628*sin(.473*x+.712*d)+.291*cos(1.072*x-.364*d)
    z = .019*sin(1.293*d+drift+.416*x)+.011*sin(3.628*d-.713*x+drift*.651)
    z += .0062*sin(.413*x+9.367*d+drift*2.1)
    return xyz(x,d,level+z)


grid_mesh('Highland loch',256,227,wave,'Fjord')
# A streak of sunlight viewed by the ripples. Match the depth of the actual
# sun so the two travel together when the observer orbits the croft.
gleam = surface('Sun on the loch','ffd893')
nt = gleam.node_tree
light = nt.nodes.new('ShaderNodeEmission')
beam = nt.nodes.new('ShaderNodeTexCoord')
location = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(beam.outputs['Generated'],location.inputs[0])
profile = nt.nodes.new('ShaderNodeValToRGB')
profile.color_ramp.interpolation = 'EASE'
for el in profile.color_ramp.elements:
    el.color = color('000000')
profile.color_ramp.elements.new(.172).color = color('2f1911')
profile.color_ramp.elements.new(.5).color = color('ffac64')
profile.color_ramp.elements.new(.828).color = color('2f1911')
nt.links.new(location.outputs['X'],profile.inputs[0])
nt.links.new(profile.outputs[0],light.inputs['Color'])
shine = nt.nodes.new('ShaderNodeAddShader')
nt.links.new(light.outputs[0],shine.inputs[0])
nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],shine.inputs[1])
nt.links.new(shine.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
limb = sc.objects['Sun and sky'].matrix_world @ back(sunset,summit+.12,79)
depth = limb.dot(xyz(0,1,0))
offset = limb.dot(xyz(1,0,0))
sun_patch = far_mesh('Sun glint',[xyz(x,depth,z) for x,z in
                    ((-6.44,31),(6.44,31),(6.44,116),(-6.44,116))],[(0,1,2,3)],gleam)
sun_patch.visible_camera = False
sun_patch.visible_glossy = True
for f,phase in moments:
    key(light.inputs['Strength'],'default_value',{'evening':3.4,'dawn':2.3,'dusk':.36}.get(phase,0),f)
    key(sun_patch,'location',xyz(-offset if phase=='dawn' else offset,0,0),f)
surface('Brae','908053',texture=('44362c',(1.184,.873,1.098),.185))


def headland(x,d):
    swell = .167*cos(.925*x+.211*d)+.131*sin(1.743*x-.231*d)+.097*cos(1.473*d)
    return level+(.723+.061*x+swell)*ease((x-3.537)/9.31)*exp(-((d-39.37+.352*x)/5.51)**2)-.377


def cape(i,j):
    x = 2+i*.194
    d = 16.53+j*.218
    return xyz(x,d,headland(x,d))


grid_mesh('Headland',188,172,cape,'Brae')


group('20  •  Shingle and boulders')
wet_stone(level)
for i in range(96):
    x = rand(-26,26)
    d = shore(x)+rand(-2.62,1.79)
    r = rand(.193,.89)
    rock(xyz(x,d,land(x,d)-r*.222),(r*1.176,r*.832,r*.719))
for i in range(72):
    x = rand(5.39,27.86)
    d = 39.37-.352*x+rand(-7.34,-2.57)
    z = headland(x,d)
    if z<level-.124:
        continue
    r = rand(.176,.729)
    rock(xyz(x,d,z-.156*r),(r*1.488,r*.912,r*.689))
for x,d,r in ((-5.547,-9.516,.721),(-6.096,-8.948,.359),(5.89,-9.311,.494),
              (-9.367,.838,.794),(-14.92,-8.14,1.052),(10.16,1.28,.764),
              (-10.984,-30.071,.742),(7.489,-33.168,.453),(11.27,-25.18,.835)):
    rock(xyz(x,d,land(x,d)-.064),(r*1.21,r*.931,r*.713))

# Small flecks of angular aggregate and a worn centre to the footpath.
grit = Batch(['Scree','Sandstone steps','Worn flags','Slate','Pointing'])
for i in range(6956):
    d = rand(-67.9,start_d-.322)
    f = rand(-1.224,1.224)
    x = way(d)+verge(d)*f
    h = land(x,d)+max(.006,.043-.096*f**10)
    p = xyz(x,d,h)
    radius = rand(.01,.038)*(.763+.92*abs(f))
    a = rand(0,6)
    u = xyz(cos(a),sin(a),0)*radius
    v = xyz(-sin(a),cos(a),0)*radius
    shade = choose([0,0,1,1,2,3,4])
    tip = p+up*(radius*.643)
    grit.face([p-u,p-v,tip,p+v],shade)
    grit.face([p+v,tip,p-v,p+u],shade)
grit.flush('Shale chips')


group('21  •  Bog cotton and gold moor grass')
grass = Batch([foliage('Bent grass '+h,h) for h in
               ('423d20','686527','867231','a08541','b4904a','b7a15c','dbb873','efd592','eadbb1')])
# The high bank falls away to open water. Keep the heather and bent
# grass here in the far foliage layer so their tips can break its edge.
rim_grass = Batch(grass.palette)


def rim(x,d):
    return d>12.15 and abs(x)>7.1


def on_moor(x,d,clearance=0):
    # Preserve the gravel, terrace and shore. The edge of the path gradually
    # loses definition in the grass rather than making a second hard border.
    if d>shore(x)-2.88 or (d<start_d+.47 and abs(x-way(d))<verge(d)+clearance):
        return False
    if -9.244<x<10.133 and -8.794<d<7.748:
        u = (x+.216)*cos(az)+(d-.358)*sin(az)
        v = -(x+.216)*sin(az)+(d-.358)*cos(az)
        if outside-.183-clearance<u<east+.183+clearance and edge-.17-clearance<v<3.096+clearance:
            return False
        if abs(u-stair)<1.018+clearance and edge-1.19-clearance<v<edge+.03:
            return False
    return True


def random_ground():
    d = rand(-66.89,23)
    # Extend the heather beyond the view at the far ends of a swipe.
    lower = -24.1-(.228 if d>0 else .116)*d
    upper = 25.6+(.174 if d>0 else .098)*d
    return rand(lower,upper),d


def bristle(p,h,n,r,seed=False,*,blades=grass):
    lean = xyz(.133+.191*cos(.35*p.x+.728*p.y),-.083,0)*h
    for i in range(n):
        a = 2.399*i+rand(-.318,.318)
        side = xyz(cos(a),sin(a),0)
        f = rand(.086,1.082)
        root = p+side*(r*f*.398)
        height = h*rand(.667,1.163)*(1.152-.33*f)
        tip = root+lean+side*(r*f*.847)+up*(height*(1-.364*f))
        bend = root+lean*.341+side*(r*f*.24)+up*height
        w = xyz(-sin(a),cos(a),.128)*rand(.009,.022)
        shade = choose([0,1,1,2,2,3,3,4,5,6])
        blades.arch(root,bend,tip,w,shade)
    if seed:
        for j in range(3):
            a = j*2.4+rand(-.4,.4)
            tip = p+lean*1.84+xyz(cos(a)*r*.844,sin(a)*r*.844,h*rand(1.039,1.457))
            w = xyz(.004,0,.004)
            blades.face([p-w,p+w,tip+w,tip-w],choose([3,4,5]))
            blades.leaf(tip,tip+up*.076+lean*.461,.017,a,choose([6,6,7,8]))


for i in range(148672):
    x,d = random_ground()
    if not on_moor(x,d,-.042):
        continue
    a = rand(0,2*pi)
    p = xyz(x,d,land(x,d)-.033)
    h = rand(.12,.245)*(.982+.27*sin(.682*x-.712*d))
    blades = rim_grass if rim(x,d) else grass
    blades.leaf(p,p+xyz(.127*cos(a)+.038,.121*sin(a),h),rand(.017,.036),a-yaw+pi/2,
                choose([0,0,1,1,2,2,3,4,5,6]),.044)
    if len(grass.vs)>183000:
        grass.flush('Ground cover')
grass.flush('Ground cover')
for i in range(5132):
    x,d = random_ground()
    if not on_moor(x,d):
        continue
    h = (.276+.063*sin(x*2.34-.812*d)+.052*cos(.562*d+1.223*x))*rand(.818,1.428)
    bristle(xyz(x,d,land(x,d)-.031),h,int(rand(14,25)),h*1.157,i%7==0,
            blades=rim_grass if rim(x,d) else grass)
    if len(grass.vs)>163000:
        grass.flush('Ornamental grasses')
for i in range(766):
    d = rand(-66.24,start_d-.73)
    x = way(d)+choose((-1,1))*(verge(d)+rand(.026,.561))
    bristle(xyz(x,d,land(x,d)-.017),rand(.104,.292),13,rand(.137,.253),i%12==0)
grass.flush('Ornamental grasses')
for i in range(759):
    x = rand(5.241,26.569)
    d = 39.37-.352*x+rand(-6.818,2.21)
    z = headland(x,d)
    if z>level+.146:
        bristle(xyz(x,d,z-.056),rand(.171,.449),12,rand(.269,.669),i%11==0)
grass.flush('Ornamental grasses • far shore')
rim_grass.flush('Wind • Coastal foliage • bent grass')


group('22  •  Bell heather and autumn bracken')
heath = Batch([foliage('Moorland '+h,h) for h in
               ('342c21','3f4621','635428','746332','85754a','633751','975279',
                '9b5671','b66a8d','ca84a7','dfa7bd','a76793','704467')])
fern = Batch([foliage('Bracken '+h,h) for h in
              ('60391f','a04e23','ba662b','ce7a39','917331','a68d43')])


rim_heath = Batch(heath.palette)


def bell_heather(x,d,r,h,tone):
    # Tight hemispherical shrubs. The canopy below the flowering shoots is
    # dark and fairly continuous, with the length of each spike falling off
    # towards the edges. Small colonies share a dominant flower colour.
    sprigs = rim_heath if rim(x,d) else heath
    p = xyz(x,d,land(x,d)-.052)
    # The exposed heather leans along the slope, with low, ragged edges
    # and a taller lee side. Keep its roots clear of the gravel.
    phase = 2.064*x+.643*d
    r *= 1.139+.157*sin(phase)+.086*cos(1.82*d-.256*x)
    h *= .892+.143*cos(.974*x+2.292*d)
    a = rand(0,6)
    along = .93+.295*cos(phase)
    side = xyz(cos(a),sin(a),0)*along
    perp = xyz(-sin(a),cos(a),0)*rand(.66,1.22)
    dx = (land(x+r,d)-land(x-r,d))/(2*r)
    dd = (land(x,d+r)-land(x,d-r))/(2*r)
    for axis in (side,perp):
        axis.z = .87*(axis.dot(xyz(dx,dd,0)))

    def lobe(a):
        shape = 1+.125*cos(3*a+phase)+.112*sin(2*a-.377*phase)
        v = (side*cos(a)+perp*sin(a))*shape
        if d<start_d and abs(way(d)-x)<1.818+r:
            clearance = abs(way(d)-x)-verge(d)+.127
            if v.x*(way(d)-x)>0:
                v *= min(1.,max(.232,clearance/max(.023,r*abs(v.x))))
        return v
    for k in range(9):
        b = k*2.399
        center = p+lobe(b)*(r*rand(.11,.641))
        top = center+up*(h*rand(.49,.81))
        ribs = []
        for j in range(7):
            a = j*2*pi/7
            ribs.append(center+(side*cos(a)+perp*sin(a))*(r*rand(.264,.486))+up*h*rand(.189,.413))
        for j in range(7):
            sprigs.face([ribs[j-1],ribs[j],top],choose((0,1,1,2,3,5)))
            sprigs.face([ribs[j],ribs[j-1],center-up*.069],0)
    for j in range(117):
        a = j*2.399
        v = lobe(a)
        f = sqrt(rand(.032,1.272))
        root = p+v*(r*f*.774)
        tip = p+v*(r*f*1.099)+up*(h*rand(.84,1.217)*(1.132-.549*f*f+.089*sin(3*a+phase)))
        sprigs.leaf(root,tip,.051,a,choose([1,1,2,3,4,5]),.063)
        if j%4:
            spike = tip-root
            q = tip+spike*rand(.102,.352)
            idx = choose((tone,tone,tone,5,6,7,8,11,12))
            sprigs.leaf(tip-spike*.26,q,.028,a+1.476,idx,.008)
            if j%3==0:
                sprigs.leaf(tip,q+v*.049,.022,a+.178,choose([8,9,10]),.011)


def bracken(x,d,scale):
    p = xyz(x,d,land(x,d)-.024)
    for i in range(7):
        a = 2.399*i+rand(-.392,.347)
        v,w = xyz(cos(a),sin(a),0)*scale,xyz(-sin(a),cos(a),0)*scale
        size = rand(.427,.866)
        h = rand(.469,.946)*scale
        shade = choose([1,2,2,3,4,5])
        def stem(t):
            return p+v*(size*t**1.64)+up*h*(1-(1.371*t-1)**2)
        for j in range(10):
            root = stem(j*.1)
            tip = stem((j+1)*.1)
            fern.face([root-w*.008,root+w*.008,tip+w*.006,tip-w*.006],0)
            if j<2:
                continue
            for sign in (-1,1):
                q = root+w*(sign*.024*(10-j))+v*.129-up*.056
                fern.leaf(root,q,.028*scale,a-yaw,shade,.023)


for i in range(264):
    x,d = random_ground()
    if not on_moor(x,d,.91):
        continue
    tone = choose((5,6,6,7,7,8,9,11,12))
    for j in range(choose([2,3,4,6])):
        u,v = x+rand(-1.137,1.143),d+rand(-.929,.792)
        if not on_moor(u,v,.42):
            continue
        r = rand(.317,.693)
        bell_heather(u,v,r,rand(.326,.623),tone)
    if len(heath.vs)>164000:
        heath.flush('Heather')
for x,d,r in ((-5.611,-10.26,.72),(-4.527,-10.95,.63),(-4.396,-10.26,.39),
              (-2.393,-12.707,.61),(-1.763,-13.331,.64),(4.946,-12.72,.71),
              (5.791,-11.784,.78),(4.168,-13.829,.43),(3.281,-17.167,.437),
              (-5.227,-19.427,.712),(-4.453,-19.983,.512),(-4.72,-18.879,.418),
              (-1.441,-25.978,.598),(-.883,-27.114,.621),(.196,-28.831,.547),
              (4.894,-32.729,.539),(5.499,-31.981,.46),(-5.669,-36.767,.625),
              (.363,-42.741,.629),(1.418,-44.691,.63),(1.955,-43.793,.617)):
    bell_heather(x,d,r,.88*r,choose([6,7,8,9,11]))
heath.flush('Heather')
rim_heath.flush('Wind • Coastal foliage • bell heather')
for i in range(284):
    x,d = random_ground()
    if on_moor(x,d,.592):
        bracken(x,d,rand(.427,.986))
fern.flush('Heather • bracken')


group('23  •  Rowan berries and birch bark')
rng.seed(294)
birch_bark = surface('Silver bark','d7ba8c',.83,texture=('55483a',(1.336,1.571,6.77),.043))
bands = birch_bark.node_tree.nodes['Color Ramp'].color_ramp.elements
bands[0].position,bands[1].position = .373,.519
surface('Rowan branch','65523d',texture=('3d2d23',(2,2,14),.033))
surface('Twig','614333',.79)
surface('Rowan red','de5421',.369)
surface('Scarlet','a82a13',.411)
surface('Amber berry','ee751a',.372)
rowan = Batch([foliage('Rowan leaves '+h,h) for h in
               ('715c20','8c6a1e','9d5b16','bf6e19','c07924','d29529','daa740','b33817')]
              +['Twig','Rowan red','Scarlet','Amber berry','Silver bark'])


def fruit(p,size):
    # A spray of red berries hanging below the narrow leaves.
    for j in range(8):
        a = j*2.399
        center = p+xyz(cos(a)*.072,sin(a)*.072,rand(-.189,-.113))*size
        side = xyz(-sin(a),cos(a),.023)*(.005*size)
        rowan.face([p-side,p+side,center+side,center-side],8)
        r = rand(.029,.053)*size
        points = [center+xyz(cos(k*pi/2),sin(k*pi/2),0)*r for k in range(4)]
        shade = choose([9,9,10,11])
        for k in range(4):
            rowan.face([points[k-1],points[k],center+up*r],shade)
            rowan.face([points[k],points[k-1],center-up*r],shade)


def spray(p,side,h,shade,hero):
    angle = atan2(side.y,side.x)
    for j in range(5 if hero else 3):
        a = angle+2.399*j
        v = Vector((cos(a),sin(a),rand(-.581,.814)))
        w = Vector((-sin(a),cos(a),.236))
        tip = p+(v*rand(.172,.438)+side*.196)*h
        rowan.face([p-w*(.009*h),p+w*(.009*h),tip+w*(.004*h),tip-w*(.004*h)],8)
        for k in range(5):
            root = p.lerp(tip,.213+.172*k)
            for sign in (-1,1):
                endpoint = root+(w*sign*rand(.087,.171)+v*rand(.057,.116)-up*rand(.028,.106))*h
                rowan.leaf(root,endpoint,.046*h,a+rand(-.36,.36),
                           choose([shade,shade,shade,min(7,shade+1),max(0,shade-1)]),.025*h)
    if hero and rng.random()<.236:
        fruit(p,h)


def rowan_bough(a,b,r,tip,shade=8):
    # The wood above the fork moves with the leaves, keeping the larger
    # limbs inside the canopy even when the view swings around the eaves.
    axis = (b-a).normalized()
    x = axis.cross(up).normalized()
    y = axis.cross(x)
    sides = 7 if shade==12 else 5
    ring = [x*cos(2*pi*i/sides)+y*sin(2*pi*i/sides) for i in range(sides)]
    a = a-axis*(r*.618)
    for j,v in enumerate(ring):
        u = ring[j-1]
        rowan.face([a+u*r,a+v*r,b+v*tip,b+u*tip],shade)
    rowan.face([b+t*tip for t in ring],shade)


def rowan_tree(x,d,h,hero=False):
    p = xyz(x,d,land(x,d)-.139)
    scale = h/9.611
    forks = [p+xyz(u,v,z)*scale for u,v,z in
             ((0,0,0),(.199,.018,1.902),(.477,.128,3.086),(.403,.198,4.169),(.752,.282,5.41))]
    radii = (.261,.179,.139,.097)
    for j in range(3):
        rod(forks[j],forks[j+1],radii[j]*scale,'Silver bark',radii[j+1]*scale,11)
    rowan_bough(forks[3],forks[4],.097*scale,.064*scale,12)
    for j,(start,u,v,z) in enumerate(((1,-1.606,.63,6.339),(2,2.342,-.576,5.639),
                                      (2,-2.219,-.284,6.923),(3,.264,1.969,7.614),
                                      (3,1.647,-1.197,7.761),(4,-.88,-.369,8.306),
                                      (4,.5,.119,8.568),(4,2.117,.595,7.621))):
        base = forks[start]
        end = p+xyz(u,v,z)*scale
        a = atan2(v,u)
        bow = xyz(cos(a)*.468,sin(a)*.532,.123)*scale
        elbow = base.lerp(end,.469)-bow*.436
        if start<3:
            rod(base,elbow,.089*scale,'Silver bark',.049*scale,9)
        else:
            rowan_bough(base,elbow,.072*scale,.045*scale,12)
        rowan_bough(elbow,end,.051*scale,.019*scale)
        for k in range(9 if hero else 6):
            b = a+k*2.399
            root = elbow.lerp(end,.162+.096*k if hero else .229+.151*k)
            spread = xyz(cos(b),sin(b),0)
            tip = root+(spread*rand(.582,1.239)+up*rand(.31,1.277))*scale
            # Leave a window of sky between the outer boughs and the new gable.
            if hero and (tip-p).dot(xyz(1,0,0))>1.719*scale:
                tip.z = max(tip.z,p.z+scale*6.326)
            rowan_bough(root,tip,.027*scale,.009*scale)
            shade = choose([0,1,1,2,3,3,4,5,6])
            for n in range(9 if hero else 5):
                c = b+2.399*n
                side = xyz(cos(c),sin(c),0)
                node = root.lerp(tip,rand(.33,1))
                q = node+(side*rand(.242,.794)+up*rand(-.16,.49))*scale
                edge = xyz(-sin(c),cos(c),.169)*(.011*scale)
                rowan.face([node-edge,node+edge,q+edge*.38,q-edge*.38],8)
                spray(q,side,(.958 if hero else 1.438)*scale,shade,hero)
    rowan.flush('Crown clusters • rowan')


rowan_tree(-8.861,-2.893,9.671,True)
for x,d,h in ((-15.611,6.741,5.611),(-17.928,8.538,4.366),(17.471,8.318,4.823),
              (14.969,8.927,3.762),(21.171,11.317,3.486)):
    rowan_tree(x,d,h)


group('24  •  Virginia creeper and potted bay')
vine = Batch([foliage('Autumn climber '+h,h) for h in
              ('68281c','ab4920','8e481d','b66a2b','845420','6f722b','465528','849339')])
for j in range(5):
    start = croft(left-.04,front-.089,deck)
    for k in range(15):
        u = left-.073+.143*sin(.82*k+1.72*j)+(.198-.081*j)*k*.154
        z = deck+(k+1)*(.159+.023*j)
        end = croft(u,front-.084-.036*cos(.827*k+j),z)
        rod(start,end,.017,'Rowan branch',.011,n=6)
        start = end
        for n in range(4):
            a = n*2.399+k*.517
            side = ax*cos(a)+ay*sin(a)
            tip = end+side*rand(.078,.286)-up*rand(.032,.137)
            vine.leaf(end,tip,rand(.032,.083),a+az-yaw+pi/2,choose([0,1,2,2,3,4,5]),.043)
vine.flush('Hydrangea • autumn creeper')
root = croft(-5.533,-3.087,deck+.493)
for j in range(15):
    a = j*2.399
    side = ax*cos(a)+ay*sin(a)
    tip = root+side*rand(.219,.426)+up*rand(.471,.869)
    rod(root,tip,.012,'Rowan branch',.006,n=5)
    for k in range(17):
        b = k*2.399
        q = tip-up*rand(.016,.242)
        v = ax*cos(b)+ay*sin(b)
        vine.leaf(q,q+v*.136+up*rand(.011,.107),.037,b+az-yaw+pi/2,choose([5,6,6,7]),.047)
vine.flush('Hydrangea • bay')


def stag(x,d,turn):
    """A red deer in winter coat, pausing on the brae above the loch."""
    coat, mane, boot = 'Stag • russet', 'Stag • ruff', 'Stag • hoof'
    buff, antler = 'Stag • straw', 'Stag • antler'
    surface(coat,'9e5228',.77,texture=('763516',(4,4,7),.022))
    surface(mane,'68341f',.81,texture=('482119',(6,4,2),.021))
    surface(boot,'30201b',.63)
    surface(buff,'e5b16f',.74)
    surface(antler,'89603c',.63)
    f = Frame('Red deer',x,d,land(x,d),turn)
    f.lump(.038,0,1.003,.756,.228,.311,coat,n=12,bands=6)
    f.lump(-.39,0,1.012,.293,.24,.349,coat,n=10,bands=5)
    f.lump(.517,0,1.034,.295,.223,.307,coat,n=10,bands=5)
    f.lump(.715,0,1.061,.118,.166,.216,buff,n=8,bands=4)
    f.tube((.717,0,1.217),(.86,0,1.071),.057,coat,.024)
    f.tube((-.474,0,1.035),(-.812,0,1.66),.26,mane,.113,9)
    f.tube((-.574,0,1.167),(-.666,0,.837),.169,mane,.026)
    head = f.child(-.838,0,1.68,19.)
    head.lump(0,0,0,.204,.124,.152,coat,n=9,bands=5)
    head.tube((-.069,0,.003),(-.334,0,-.126),.132,coat,.062,8)
    head.lump(-.327,0,-.121,.067,.072,.044,boot,n=8,bands=4)
    head.tube((-.141,0,-.108),(-.293,0,-.161),.054,buff,.036)

    for sign in (-1,1):
        head.lump(-.104,sign*.101,.039,.026,.02,.021,boot)
        head.tube((.042,sign*.083,.051),(.158,sign*.268,.145),.039,coat,.021)
        head.lump(.11,sign*.185,.102,.056,.081,.056,buff)
        root = (.048,sign*.079,.107)
        # Brow, bez and trez tines rise below a small forked crown.
        line = [(root,.051),((.091,sign*.183,.267),.042),
                ((.227,sign*.351,.426),.037),((.49,sign*.367,.591),.032),
                ((.651,sign*.345,.764),.019),((.679,sign*.361,.867),.004)]
        for (a,r),(b,t) in zip(line,line[1:]):
            head.tube(a,b,r,antler,t,6)
        for j,point in ((1,(-.128,.224,.361)),(2,(.018,.407,.598)),
                        (3,(.382,.38,.851)),(4,(.79,.395,.819))):
            u,v,h = point
            head.tube(line[j][0],(u,sign*v,h),.026,antler,.005,6)

        # Legs extend to the local ground on both sides of the hill.
        ca,sa = cos(radians(turn)),sin(radians(turn))
        for rear in (False,True):
            u = .447 if rear else -.391
            ankle = u+(.083-.092*sign if rear else -.086+.105*sign)
            ex = x+(ankle-.022)*ca-.138*sign*sa
            ed = d+(ankle-.022)*sa+.138*sign*ca
            floor = land(ex,ed)-f.origin.z-.031
            if rear:
                f.lump(.475,sign*.104,.867,.179,.125,.242,coat,n=8,bands=5)
            knee = (u-.06,sign*.142,.707 if rear else .649)
            hock = (ankle+(.092 if rear else .052),sign*.142,.381+floor*.47)
            foot = (ankle,sign*.138,floor+.091)
            f.tube((u,sign*.071,1.073),knee,.164,coat,.087,7)
            f.tube(knee,hock,.094,coat,.048,7)
            f.tube(hock,foot,.049,mane,.031,6)
            f.tube(foot,(ankle-.042,sign*.138,floor),.044,boot,.051,6)
    finish()


stag(10.661,12.147,17.6)


def garden_dyke():
    """A croft boundary of rough local stone, with upright coping and a timber gate."""
    group('26  •  Down to the gate')
    pick=Random(722)
    f=Frame('Croft • drystone dyke')
    surface('Gneiss','928c84',.83,texture=('555051',(7,9,19),.037))
    surface('Slate grey','757a7a',.83,texture=('454646',(6,9,17),.032))
    surface('Lichen stone','ab9f79',.86,texture=('7a785a',(8,11,8),.036))
    stone=('Scree','Gneiss','Slate grey','Soapstone','Gneiss','Lichen stone')
    d0=-11.63
    x0=way(d0)
    def course(x):
        t=x-x0
        return d0+.212*t+.51*sin(t*.21)-.018*t*t
    def point(x,offset,height):
        d=course(x)
        return x,d+offset,land(x,d)+height

    # Each end dies into a bank of bracken. Vary the joints from course
    # to course. The short capstones bind across the full thickness.
    for side in (-1,1):
        for row in range(5):
            head=row==4
            t=.934
            while t<17.5:
                w=pick.uniform(.14,.25) if head else pick.uniform(.29,.68)
                middle=t+w*.5
                x=x0+side*middle
                scale=1-.64*ease((t-10.35)/6.41)
                z=.18*row*scale
                base=z-(.17 if row==0 else .022)
                top=z+pick.uniform(.141,.264)*scale if head else z+.18*scale
                half=.224 if head else .291-.021*row
                radius=half*pick.uniform(.9,1.1)
                size=w*.509
                outline=[(-.76,-1),(.83,-1),(1,-.61),(1,.74),(.57,1),
                         (-.64,1),(-1,.68),(-1,-.78)]
                verts=[]
                for h,shrink in ((base,1),(top,.74 if head else .984)):
                    for u,v in outline:
                        verts.append(point(x+size*u*shrink+pick.uniform(-.019,.019),
                                           radius*v*shrink,h+pick.uniform(-.028,.028)))
                faces=[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
                f.shape(verts,faces+[tuple(range(8,16))],pick.choice(stone))
                t+=w
        for _ in range(23):
            x=x0+side*pick.uniform(1.21,12.84)
            f.lump(*point(x,-.275,.033),.19,.157,.119,pick.choice(stone),pick,n=6,bands=3)
    for side in (-1,1):
        p=Frame('Croft • gateposts',*point(x0+side*.857,0,0),17.)
        p.box(0,0,.554,.198,.191,1.44,'Sage')
        p.box(0,0,1.24,.223,.218,.078,'Sage edge')
        if side==1:
            p.tube((0,0,1.257),(0,0,1.317),.117,iron,n=8)
            p.tube((0,0,1.312),(0,0,1.573),.091,'Lamp glass',.118,8)
            p.tube((0,0,1.569),(0,0,1.687),.169,iron,.037,8)
            for j in range(4):
                a=j*pi/2
                p.tube((.094*cos(a),.094*sin(a),1.297),(.13*cos(a),.13*sin(a),1.573),.013,iron)
            p.light('Gate light',(0,-.186,1.435),26,.28,'ffc275')
            p.light('Threshold',(-.206,0,1.384),23,.324,'ffd7a6',(-.83,0,.02))
            p.light('Pool on the path',(-.116,-.17,1.449),26,.39,'ffc387',(-1.745,-2.373,.23))
        else:
            p.box(0,-.23,.876,.41,.32,.437,'9d3023')
            p.box(0,-.237,1.12,.451,.381,.07,'b94526')
            p.box(0,-.402,.972,.29,.021,.052,iron)
            p.box(0,-.402,.809,.14,.027,.09,'Oatmeal linen')

    # The gate swings in towards the left side of the garden path. Put
    # the hinges on the post rather than floating the gate over the dyke.
    gate=Frame('Croft • gate',*point(x0-.762,-.014,0),64.)
    for u in (.045,1.487):
        gate.box(u,0,.622,.093,.081,1.017,'Sage')
    for z in (.226,.538,.947):
        gate.box(.765,0,z,1.496,.07,.093,'Sage edge')
    for i in range(1,8):
        gate.box(.191*i,.016,.603,.052,.041,.778,'Sage')
    gate.beam((.074,-.046,.206),(1.422,-.046,.94),.095,.045,'Sage')
    for z in (.213,.941):
        gate.box(.147,-.052,z,.369,.042,.068,iron)
        gate.tube((-.029,-.048,z-.084),(-.029,-.048,z+.084),.032,iron)
    gate.box(1.501,-.042,.824,.157,.069,.064,'Aged brass')
    finish()


def sheepdog(d):
    """Black and white collie at the bend, with a raised white-tipped tail."""
    dark,white,tan='24222c','fff0d5','b16e38'
    x=way(d)+.123
    p=Frame('Croft • collie',x,d,land(x,d)+.035,-38)
    p.x*=1.1
    p.d*=1.1
    p.z*=1.1
    p.lump(-.03,0,.473,.417,.159,.202,dark,n=11,bands=6)
    p.lump(.218,0,.493,.172,.176,.237,white,n=10,bands=5)
    p.tube((.221,0,.532),(.318,0,.727),.167,white,.129,9)
    p.tube((.282,0,.644),(.303,0,.689),.153,'bc3323',.147,10)
    p.lump(.409,-.05,.59,.026,.023,.039,'Aged brass')
    head=p.child(.343,0,.791,-28)
    head.lump(0,0,0,.168,.151,.159,dark,n=10,bands=6)
    head.lump(.094,0,.021,.085,.048,.125,white)
    head.lump(.16,0,-.068,.148,.092,.084,white,n=9,bands=4)
    head.lump(.272,0,-.04,.057,.062,.043,'211e1c')
    head.lump(.192,0,-.146,.05,.053,.041,'e37668')
    for s in (-1,1):
        head.tube((-.04,s*.093,.071),(-.111,s*.15,.255),.088,dark,.012,6)
        head.lump(.102,.108*s,.039,.029,.021,.024,tan)
        head.lump(.13,.098*s,.016,.021,.025,.025,'191512')
        for back in (True,False):
            u=-.302 if back else .246
            step=.089*s*(-1 if back else 1)
            knee=(u+(.042 if back else -.023),.093*s,.263)
            heel=(u+step*.82,.095*s,.118)
            p.tube((u,s*.092,.481),knee,.092,dark if back else white,.06,7)
            p.tube(knee,heel,.06,dark if back else white,.038,7)
            p.tube(heel,(u+step,s*.097,.042),.043,white,.032,6)
            p.lump(u+step+.027,s*.097,.044,.087,.047,.055,white)
    for a,b,r,q,c in [((-.341,0,.524),(-.597,.076,.44),.071,.102,dark),
                      ((-.597,.076,.44),(-.839,.09,.633),.102,.085,dark),
                      ((-.839,.09,.633),(-.961,.07,.819),.085,.019,white)]:
        p.tube(a,b,r,c,q,8)
    finish()


garden_dyke()
sheepdog(-14.63)


# --- The far side of the loch ----------------------------------------------------------------
#
# A mile of water in fifty metres. Everything beyond the croft shrinks towards a low horizon of its
# own: `u` is the place in the frame (metres right of the centre), `v` the height in it. The shore,
# its buildings and the islets are modelled. All hills behind them belong to the painted sky.

import backdrop as bd
import numpy as np

group('25  •  Opposite shore')
bd.air(dawn='c0a6ba', day='a3b9d2', evening='a590b0', dusk='78668f', night='26355a')
lens = bd.Lens()
HORIZON, EYE = 5., 11.


def follow(line, u):
    """The height of a smooth line through points (u, v)."""
    for (a, p), (b, q) in zip(line, line[1:]):
        if u <= b:
            return p+(q-p)*ease((u-a)/(b-a))
    return line[-1][1]


def afloat(u, v):
    """A point on the water: x, d, z and the length of a real metre there."""
    d = lens.d+(level-lens.z)*(focus*lens.c+v*lens.s)/(v*lens.c-focus*lens.s)
    k = lens.scale(d, level)
    return lens.x+u/k, d, level, (HORIZON-v)/EYE/k


def tint(name, tone, dark=.72, share=None, *, scale=(2.2, 2.2, 2.2), sky=.05, rough=.88):
    """A mottled colour behind this share of air. Returns the name of the material."""
    name = '%s • %s' % (name, tone)
    if name not in bpy.data.materials:
        surface(name, tone, rough, texture=(dark if isinstance(dark, str) else bd._shade(tone, dark), scale, .02))
        if share is not None:
            bd._fade(material(name), share, sky)
    return name


for i, (tone, glow) in enumerate((('ffc36e', 2.3), ('f29a4a', 1.5), ('', 0.), ('', 0.))):
    pane = surface('Small window %d' % i, ('30373d', '30373d', '3a444c', '262c31')[i], .26, .1, glow=glow)
    if glow:
        pane.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(tone)


# --- Parts of buildings. p(a, q, h) turns metres to the right, inwards and up into the scene.

def local(at, turn=0., size=1.):
    x, d, z, m = at
    m *= size
    c, s = cos(turn), sin(turn)
    return lambda a, q, h: (x+m*(a*c-q*s), d+m*(a*s+q*c), z+m*h)


def solid(b, p, loops, mat, caps=False):
    """Loft rectangles, each (height, width, depth) or (height, width, depth, right, inwards)."""
    rows = []
    for h, w, l, *off in loops:
        a, q = (*off, 0., 0.)[:2]
        rows.append([p(a+i*w/2, q+j*l/2, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    rings(b, rows, mat, caps)


def turned(b, p, a, q, profile, mat, sides=8, caps=False):
    """Round or many-sided about the upright axis (a, q). The profile lists (height, radius)."""
    rings(b, [[p(a+r*cos((k+.5)*2*pi/sides), q+r*sin((k+.5)*2*pi/sides), h) for k in range(sides)]
              for h, r in profile], mat, caps)


def panel(b, f, u, low, wide, tall, mat, out=.06):
    """An opening on a wall. f(u, h, out) gives the points of that wall."""
    b.face([f(u-wide/2, low, out), f(u+wide/2, low, out), f(u+wide/2, low+tall, out), f(u-wide/2, low+tall, out)], mat)


def gabled(b, p, w, l, eave, rise, wall_, roof, a=0., q=0., base=-1.5, crow=False):
    """Walls, gables and a roof with its ridge along the front. `crow` steps the gables."""
    i, j, drop = w/2, l/2, .35*rise/(l/2)
    solid(b, p, [(base, w, l, a, q), (eave, w, l, a, q)], wall_)
    for s in (-1, 1):
        gable = [p(a+s*i, q-j, eave), p(a+s*i, q+j, eave), p(a+s*i, q, eave+rise)]
        b.face(gable if s > 0 else gable[::-1], wall_)
        slope = [p(a-i, q+s*(j+.35), eave-drop), p(a+i, q+s*(j+.35), eave-drop), p(a+i, q, eave+rise), p(a-i, q, eave+rise)]
        b.face(slope if s < 0 else slope[::-1], roof)
        for k in range(5) if crow else ():
            for e in (-1, 1):
                y = q+e*j*(1-(k+.5)/5)
                solid(b, p, [(eave+rise*k/5-.3, .55, j/5, a+s*i, y), (eave+rise*(k+1)/5+.25, .55, j/5, a+s*i, y)], wall_, True)


def stack(b, p, a, q, low, high, mat, pots='a8653f', w=1.15, l=.8):
    solid(b, p, [(low, w, l, a, q), (high, w, l, a, q)], mat, True)
    for s in (-1, 1):
        turned(b, p, a+.27*s*w, q, [(high, .17), (high+.7, .14)], pots, 5, True)


class Wood:
    """Birch, oak and alder in autumn. Every tree is a few rounded clumps, dark below and light on top."""

    gold, russet, alder = ('4c3f22', '85682f', 'ab8640'), ('452e20', '774a28', '9a6233'), ('283322', '3d482b', '565c34')

    def __init__(self, name, share):
        self.name, self.share, self.trunks = name, share, city_parts()
        self.points, self.faces, self.ids, self.mats = [], [], [], []

    def tone(self, c):
        name = tint('Birch %d' % round(100*self.share), c, .78, self.share, scale=(3.,)*3)
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def tree(self, at, tall, wide, colours, rng, clumps=4, sides=6, trunk=None):
        x, d, z, m = at
        h, r, spin = tall*m, wide*m/2, rng.uniform(0, 6)
        tones = [self.tone(c) for c in colours]
        if trunk:
            self.trunks.tube((x, d, z-.3*m), (x, d, z+.5*h), .028*h, trunk, .015*h, 4)
        for k in range(clumps):
            f = k/(clumps-1) if clumps > 1 else .5
            low, high = (.1+.4*f, .64+.36*f) if clumps > 1 else (-.05, 1.)
            if not trunk and k == 0:
                low = -.05
            a, out, size = spin+2.4*k, .52*r*(1-f)*(clumps > 1), r*(.86-.2*f)*rng.uniform(.85, 1.15)
            first = len(self.points)
            for e, g in ((0., .58), (.36, 1.), (.75, .86)):
                for i in range(sides):
                    q, w = size*g*rng.uniform(.84, 1.16), a+i*2*pi/sides
                    self.points.append(xyz(x+out*cos(a)+q*cos(w), d+out*sin(a)+q*sin(w), z+h*(low+(high-low)*(e+rng.uniform(-.06, .06)))))
            self.points.append(xyz(x+out*cos(a), d+out*sin(a), z+h*(high-.06*(high-low))))
            for j in range(3):
                for i in range(sides):
                    p, q = first+j*sides+i, first+j*sides+(i+1) % sides
                    self.faces.append((p, q, q+sides, p+sides) if j < 2 else (p, q, first+3*sides))
                    self.ids.append(tones[min(2, max(0, j+(clumps > 1)*((f > .8)-(f < .2))))])

    def draw(self):
        if self.trunks.vs:
            bd.veil(self.trunks, self.share).draw(self.name+' • trunks', 0, 0, 0)
        return mesh(self.name, self.points, self.faces, self.mats, True, self.ids)


def scots_pine(b, at, tall, rng, needles_, bark):
    """A bare red trunk that leans a little, with flat clouds of needles on its upper half."""
    x, d, z, m = at
    h, lean, turn_ = tall*m, rng.uniform(-.16, .16), rng.uniform(0, 6)

    def stem(t):
        return x+lean*h*t*t, d, z+h*t
    for k in range(4):
        b.tube(stem(k/4-.03), stem((k+1)/4), h*(.027-.005*k), bark, h*(.022-.005*k), 5)
    for k, (t, out, size) in enumerate(((.52, .2, .15), (.62, -.24, .17), (.7, .17, .19), (.8, -.13, .21), (.88, .1, .2), (.96, 0., .17))):
        if k < 2 and rng.random() < .3:
            continue
        a = turn_+2.4*k
        px, pd, pz = stem(t)
        cx, cd, r = px+out*h*cos(.4*sin(a)), pd+.12*h*sin(a), size*h*rng.uniform(.85, 1.15)
        b.tube(stem(t-.1), (cx, cd, pz), .009*h, bark, .005*h, 3)
        loops = [[(cx+r*g*rng.uniform(.82, 1.16)*cos(i*2*pi/8), cd+r*g*rng.uniform(.82, 1.16)*sin(i*2*pi/8), pz+r*e*rng.uniform(.85, 1.15))
                  for i in range(8)] for e, g in ((-.16, .5), (.02, 1.), (.26, .82), (.46, .34))]
        for j, (p, q) in enumerate(zip(loops, loops[1:])):
            for i in range(8):
                n = (i+1) % 8
                b.face([p[i], p[n], q[n], q[i]], needles_[min(2, j+(rng.random() < .25))])
        b.face(loops[-1], needles_[2])


# --- Shores ------------------------------------------------------------------------------------

wrack = ('b08840', '5f4425')
shingle = ('a89a86', '6a6058')
moor = ('746838', '49382a')
pasture = ('7f7f3e', '55502c')
turf = ('84783c', '4a4728')


class Strand:
    """Low ground from the waterline `edge` to the skyline `brow`, both lists of (u, v).

    Where the brow sinks below the horizon of the water, the land ends in a cape. `point` gives the left
    end of the land as u at the near and at the far side."""

    def __init__(self, name, edge, brow, share, seed, columns=104, back=57., ground=('Moor', moor), point=None):
        self.edge, self.brow, self.back, self.seed, self.point = edge, brow, back, seed, point
        rows = (-.12, -.04, 0., .035, .07, .12, .19, .27, .36, .46, .57, .68, .79, .9, 1., 1.15, 1.45)
        mats = [tint(label, *tones, share, scale=scale) for label, tones, scale in (
            ('Wrack', wrack, (2.6,)*3), ('Shingle', shingle, (3.,)*3), (*ground, (.55, .55, 1.6)))]
        left, right, n = edge[0][0], edge[-1][0], len(rows)-1
        ob = grid_mesh(name, columns, n, lambda i, j: xyz(*self.at(left+(right-left)*i/columns, rows[j])[:3]), mats)
        for i, face in enumerate(ob.data.polygons):
            face.material_index = (0, 0, 0, 1)[min(3, i % n)] if i % n < 4 else 2

    def at(self, u, t, h=0.):
        near = afloat(u, follow(self.edge, u)+.045*sin(2.1*u+self.seed)+.03*sin(5.3*u))[1]
        deep = max(.8, self.back-near)
        d = near+deep*t
        top = lens.at(u, .5-(follow(self.brow, u)+.07*sin(1.9*u+self.seed)+.04*sin(4.7*u))/lens.rise, near+deep)[1]
        dry = min(1., max(0., (top-level)/.12))
        if self.point:
            a, e = self.point
            dry *= ease((u-a-(e-a)*t-.08*sin(9*t))/.4)
        if t < 0:
            z = level+4.*t
        elif t <= 1:
            z = level+(top-level)*t**.8+dry*(.1*min(1., t/.1)+.12*float(bd._noise(u*1.3, t*3.+self.seed, 5))*sin(pi*t))
        else:
            z = top+.1*dry-3.*(t-1)
        z -= .6*(1-dry)
        k = lens.scale(d, z)
        m = (HORIZON-follow(self.edge, u))/EYE/(1+.6*max(0., t))/k
        return lens.x+u/k, d, z+h*m, m


def dyke(b, land_, points, mat, tall=1.4):
    """A dry-stone wall over the ground through points (u, t)."""
    path = [((a+(c-a)*k/7), (e+(g-e)*k/7)) for (a, e), (c, g) in zip(points, points[1:]) for k in range(7)]+[points[-1]]
    foot = [(*land_.at(*q), tall*(1+.16*sin(31.*q[0]+17.*q[1]))) for q in path]
    for (x, d, z, m, h), (i, j, k, n, g) in zip(foot, foot[1:]):
        r = .45*m
        b.add([(x, d-r, z-.3*m), (i, j-r, k-.3*m), (i, j-.6*r, k+g*n), (x, d-.6*r, z+h*m), (i, j+r, k+g*n), (x, d+r, z+h*m)],
              [(0, 1, 2, 3), (3, 2, 4, 5)], mat)


def flock(b, land_, places, rng, wool='ece4d2', face_='3a322e'):
    for u, t in places:
        p = local(land_.at(u, t), rng.uniform(0, 6), 1.25)
        solid(b, p, [(.35, .9, .4), (.6, 1.25, .62), (1.05, 1.15, .55), (1.2, .7, .25)], wool, True)
        solid(b, p, [(.75, .3, .3, .75), (1.2, .22, .24, .85)], face_, True)


def cottage(b, at, turn, w, rng, *, door_='7a3027', size=1.25, lit=.7, slate_='4d525c', wall_='f3ecdc'):
    """A whitewashed cottage with its long side towards the water."""
    p = local(at, turn, size)
    gabled(b, p, w, 5.4, 2.7, 2.7, wall_, slate_)
    for s in (-1, 1):
        stack(b, p, s*(w/2-.4), 0., 4.7, 6.5, wall_)
    front = lambda u, h, out: p(u, -2.7-out, h)
    side_ = lambda u, h, out: p(w/2+out, u, h)
    panel(b, front, 0., 0., 1.05, 2.05, door_)
    for u in (-w*.3, w*.3):
        panel(b, front, u, .85, 1.15, 1.25, 'Small window %d' % rng.choice((0, 0, 1) if rng.random() < lit else (2, 3)))
    panel(b, side_, .1, 3., .8, .95, 'Small window %d' % rng.choice((1, 2)))


# --- The castle and its islet ------------------------------------------------------------------

def islet(at, long, wide, tall, seed, share, name='Outer skerry'):
    """A rocky hump with weed at the waterline and turf on top. Returns the height of its middle."""
    x, d, z, m = at
    mats = [tint(label, *tones, share, scale=scale) for label, tones, scale in (
        ('Wrack', wrack, (2.6,)*3), ('Skerry', ('82776a', '4a4340'), (2.4,)*3), ('Turf', turf, (.8,)*3))]
    profile = ((1.16, -1.6), (1.04, -.25), (1., .35), (.93, 1.), (.84, 1.9), (.7, 2.5), (.45, 2.85), (0., 3.))

    def point(i, j):
        a = i*2*pi/36
        r, h = profile[j]
        r *= 1+(.1*sin(3*a+seed)+.07*sin(5*a-seed)+.06*sin(9*a+2*seed))*min(1., 2*r)
        return xyz(x+long*m*r*cos(a), d+wide*m*r*sin(a), z+m*tall/3*h*(1+.16*sin(4*a+seed)*r))
    ob = grid_mesh(name, 36, 7, lambda i, j: point(-i, j), mats)
    for i, face in enumerate(ob.data.polygons):
        face.material_index = (0, 0, 1, 1, 2, 2, 2)[i % 7]
    b, rng, stone = city_parts(), Random(round(10*seed)), tint('Skerry', '8d8375', '544c47', share, scale=(2.4,)*3)
    for k in range(17):
        a, r = rng.uniform(0, 2*pi), rng.uniform(.86, 1.03)
        p = local((x+long*m*r*cos(a), d+wide*m*r*sin(a), z+.25*m, m), rng.uniform(0, 6), rng.uniform(.5, 1.35))
        loops = [[p(g*rng.uniform(.8, 1.25)*cos(i*pi/3), .8*g*rng.uniform(.8, 1.25)*sin(i*pi/3), h)
                  for i in range(6)] for h, g in ((-.5, 1.2), (.5, 1.1), (1.1, .5))]
        rings(b, loops, stone, True)
    b.draw(name+' boulders', 0, 0, 0)
    return x, d, z+m*tall, m


def tower_castle(at, turn, share):
    """A tower house of five storeys with corner turrets and a cap-house, its hall and a barmkin wall."""
    b, p = city_parts(), local(at, turn)
    stone = tint('Castle rubble', 'b5a58d', '8a7a66', scale=(5., 5., 6.))
    trim, slate_, dark = tint('Castle rubble', 'cbbda5', .82), tint('Castle slates', '535560', .7, scale=(5., 5., 12.)), '2b2623'
    # The keep, its corbelled parapet and the crow-stepped cap-house behind the wall walk.
    solid(b, p, [(-3, 11.6, 9.6), (.4, 11.2, 9.2), (1.6, 10.5, 8.5), (12.4, 10.5, 8.5)], stone)
    solid(b, p, [(12.4, 10.9, 8.9), (12.9, 11.4, 9.4), (13.9, 11.4, 9.4)], trim, True)
    for u in (-4.2, -1.4, 1.4, 4.2):
        solid(b, p, [(13.8, 1.5, .6, u, -4.4), (14.8, 1.5, .6, u, -4.4)], trim, True)
    for q in (-2.9, 0., 2.9):
        for s in (-1, 1):
            solid(b, p, [(13.8, .6, 1.5, s*5.4, q), (14.8, .6, 1.5, s*5.4, q)], trim, True)
    gabled(b, p, 7.4, 5.4, 15.9, 3.3, stone, slate_, base=13., crow=True)
    for s in (-1, 1):
        stack(b, p, s*3.2, 0., 18., 20.6, trim)
    for a, q in ((-5.2, -4.2), (5.2, -4.2), (5.2, 4.2)):
        turned(b, p, a, q, [(9.6, .15), (10.9, 1.3), (15.3, 1.3), (15.3, 1.5), (15.6, 1.5)], stone, 10)
        turned(b, p, a, q, [(15.6, 1.62), (19., .03)], slate_, 10)
        panel(b, lambda u, h, out: p(a+u, q-1.24-out, h), 0., 13., .35, 1.1, dark)
    front = lambda u, h, out: p(u, -4.25-out, h)
    left_ = lambda u, h, out: p(-5.25-out, -u, h)
    for u, h, w, t, k in ((-2.4, 9.6, 1.05, 1.7, 0), (1.9, 9.6, 1.05, 1.7, 1), (-2.4, 6.2, .9, 1.5, 2), (2.2, 6.2, .9, 1.5, 0), (-.2, 3.4, .6, 1.1, 3),
                          (2.6, 3.2, .6, 1.1, 3)):
        panel(b, front, u, h, w, t, 'Small window %d' % k)
    for u, h, k in ((-1.6, 9.8, 1), (1.6, 6.4, 3), (-1.2, 3.6, 3)):
        panel(b, left_, u, h, .85, 1.4, 'Small window %d' % k)
    # The hall range steps down towards the gate.
    gabled(b, p, 10.4, 6.6, 6.6, 3.6, stone, slate_, a=10.2, q=.6, base=-3., crow=True)
    stack(b, p, 14.9, .6, 9.4, 12., trim)
    hall = lambda u, h, out: p(10.2+u, -2.7-out, h)
    for u, k in ((-3.3, 1), (-.4, 0), (2.6, 0)):
        panel(b, hall, u, 3.5, 1.05, 1.9, 'Small window %d' % k)
    gabled(b, p, 4.2, 5., 4.8, 2.4, stone, slate_, a=17.8, q=-1., base=-3., crow=True)
    panel(b, lambda u, h, out: p(19.9+out, u-1., h), 0., 0., 2.1, 2.9, dark)
    # The barmkin follows the rock. A squat bastion guards its corner.
    ring = ((-10.5, 3.), (-9.6, -5.6), (-1., -9.2), (9., -8.4), (17.4, -5.6), (19.6, -3.4))
    for k, ((a, q), (c, r)) in enumerate(zip(ring, ring[1:])):
        n = hypot(c-a, r-q)
        i, j, top = -(r-q)/n*.8, (c-a)/n*.8, 3.6-.25*k
        b.add([p(a, q, -4), p(c, r, -4), p(c, r, top), p(a, q, top), p(c+i, r+j, top), p(a+i, q+j, top), p(c+i, r+j, -1), p(a+i, q+j, -1)],
              [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], stone)
    turned(b, p, -9.6, -5.6, [(-4, 2.5), (4.6, 2.25), (4.6, 2.5), (5.4, 2.5)], stone, 9, True)
    turned(b, p, -9.6, -5.6, [(5.41, 1.9), (5.42, 1.9)], dark, 9, True)
    bd.veil(b, share, .21).draw('Tower castle', 0, 0, 0)


def causeway(start, end, share):
    """Three arches of rubble from the islet to the shore."""
    (x, d, z, m), (i, j, _, n) = start, end
    b = bd.bridge(hypot(i-x, j-d), 5.4*m, 'stone', spans=3, width=3.6*m, stone=tint('Castle rubble', 'a89882', '75685a', scale=(5., 5., 6.)))
    bd.put(b, 'Castle bridge', (x+i)/2, (d+j)/2, level-.02, atan2(j-d, i-x), haze=share, flood=.12)


# --- Boats and the fish farm ---------------------------------------------------------------------

def hull(b, p, long, beam, sheer, mat, boot, inside='6d5b48', low=-.6):
    """A clinker hull with a raised bow towards +a."""
    plan = ((-.5, -.34), (-.2, -.5), (.18, -.48), (.38, -.28), (.5, 0), (.38, .28), (.18, .48), (-.2, .5), (-.5, .34))
    rows = [[p(a*long*s, q*beam*w, h+(sheer*.55*max(0., a+.1)**1.6*2.6 if h > .3 else 0.)) for a, q in plan]
            for h, s, w in ((low, .82, .6), (.22, .92, .88), (.24, .92, .89), (sheer, 1., 1.))]
    rings(b, rows[:2], boot, False)
    rings(b, rows[2:], mat, False)
    b.face([p(a*long*.97, q*beam*.92, sheer*.8+(sheer*.4*max(0., a)*1.6)) for a, q in plan], inside)


def fishing_boat(name, at, turn, mat, rng, share, size=1.):
    """A small creel boat with its wheelhouse forward, on a mooring."""
    b, p = city_parts(), local(at, turn, size)
    white = 'eee7d8'
    hull(b, p, 9.6, 3.3, 1.5, mat, '7c3328')
    solid(b, p, [(1.2, 2.6, 2., .9), (3.5, 2.4, 1.8, .9)], white, True)
    solid(b, p, [(3.5, 2.9, 2.2, .95), (3.65, 2.9, 2.2, .95)], mat, True)
    front = lambda u, h, out: p(.9+u, -1.-out, h)
    for u in (-.6, .5):
        panel(b, front, u, 2.4, .75, .7, 'Small window %d' % rng.choice((0, 1)))
    b.tube(p(-.3, 0, 3.5), p(-.3, 0, 7.6), .07*at[3]*size, white, .04*at[3]*size, 4)
    b.tube(p(-.3, 0, 6.2), p(-3.8, 0, 4.4), .05*at[3]*size, white, .04*at[3]*size, 4)
    solid(b, p, [(1.3, .12, 1.4, -3.4), (3.1, .12, 1.4, -3.4)], '8c6a45', True)
    for k in range(3):
        solid(b, p, [(1.2, .7, .9, -2.2+.85*k, .3*(k % 2)), (1.75, .6, .8, -2.2+.85*k, .3*(k % 2))], ('4f5f63', '6b7a55')[k % 2], True)
    turned(b, p, 6.6, -.9, [(-.3, .3), (.3, .5), (.65, .3)], 'd9642f', 7, True)
    bd.veil(b, share).draw(name, 0, 0, 0)


def ferry(at, turn, share):
    """An open double-ended ferry with its ramps up and a few cars on deck."""
    b, p = city_parts(), local(at, turn)
    black, white, red = '23262d', 'eee8dc', 'b43a2a'
    plan = ((-.5, -.3), (-.42, -.5), (.42, -.5), (.5, -.3), (.5, .3), (.42, .5), (-.42, .5), (-.5, .3))
    rings(b, [[p(a*22*s, q*8.4, h) for a, q in plan] for h, s in ((-.6, .9), (.5, .95))], red, False)
    rings(b, [[p(a*22*s, q*8.4, h) for a, q in plan] for h, s in ((.5, .951), (2., 1.), (2.6, 1.))], black, False)
    b.face([p(a*21.6, q*8.1, 1.7) for a, q in plan], '6d6f70')
    for s in (-1, 1):
        solid(b, p, [(1.8, .25, 5., s*11.1), (5., .25, 4.6, s*12.2)], white, True)
        b.tube(p(s*6.5, -3.9, 2.6), p(s*6.5, -3.9, 9.), .1*at[3], white, n=4)
    # Accommodation along the far side, wheelhouse and funnel on top of it.
    solid(b, p, [(1.8, 12., 2.2, 0, 2.9), (4.8, 12., 2.2, 0, 2.9)], white, True)
    solid(b, p, [(4.8, 4.2, 3.4, -.6, 2.2), (7.3, 3.8, 3., -.6, 2.2)], white, True)
    solid(b, p, [(7.3, 4.6, 3.8, -.6, 2.2), (7.6, 4.6, 3.8, -.6, 2.2)], white, True)
    solid(b, p, [(4.8, 1.8, 1.5, 3.6, 2.9), (7.4, 1.6, 1.4, 3.6, 2.9)], red, True)
    solid(b, p, [(7.4, 1.65, 1.45, 3.6, 2.9), (8.1, 1.6, 1.4, 3.6, 2.9)], black, True)
    for k in range(6):
        panel(b, lambda u, h, out: p(u, 4.+out, h), -4.6+1.8*k, 3.1, 1., .9, 'Small window 0')
    panel(b, lambda u, h, out: p(u, 3.9+out, h), -.6, 5.9, 3.2, .9, 'Small window 1')
    for a, mat in ((-6., '8d2f2a'), (-1.2, 'c9ccc9'), (3.8, '3d5f7c')):
        solid(b, p, [(1.8, 4., 1.8, a, -1.6), (2.6, 4., 1.8, a, -1.6)], mat, True)
        solid(b, p, [(2.6, 2.6, 1.6, a-.2, -1.6), (3.2, 1.8, 1.4, a-.2, -1.6)], '2f3a42', True)
    bd.veil(b, share).draw('Car ferry', 0, 0, 0)


def fish_farm(places, share):
    """Floating collars, each with a handrail."""
    b = city_parts()
    collar, net = '3b4148', '6b7069'
    for u, v in places:
        x, d, z, m = afloat(u, v)
        r = 2.5*m

        def ring(k, size, h):
            return x+r*size*cos(k*2*pi/20), d+r*size*sin(k*2*pi/20), z+h*m
        for k in range(20):
            for lo, hi, h, mat in ((.94, 1.06, .22, collar), (.8, .88, .16, collar)):
                b.face([ring(k, hi, h), ring(k+1, hi, h), ring(k+1, lo, h), ring(k, lo, h)], mat)
            b.face([ring(k, 1.06, -.3), ring(k+1, 1.06, -.3), ring(k+1, 1.06, .22), ring(k, 1.06, .22)], collar)
            b.tube(ring(k, .97, .95), ring(k+1, .97, .95), .055*m, net, n=3)
            if k % 4 == 0:
                b.tube(ring(k, 1., .2), ring(k, .97, 1.), .05*m, net, n=3)
    bd.veil(b, share).draw('Fish farm', 0, 0, 0)


# --- The village and the headlands -------------------------------------------------------------------

def bay():
    """The opposite shore from the birch woods past the castle to the lighthouse on its cape."""
    rng = Random(61)
    share = .16
    far = Strand('Valley • loch 0', ((-31, 3.6), (-20, 3.7), (-12, 3.72), (-6, 3.78), (-2, 3.86), (.6, 3.94),
                                     (2.6, 4.02), (4.4, 4.16), (5.5, 4.34), (6.5, 4.6)),
                 ((-31, 5.3), (-22, 5.24), (-14, 5.3), (-7, 5.2), (-3, 5.17), (0., 5.17), (2.6, 5.24), (4.4, 5.14),
                  (5.3, 5.06), (6., 5.02), (6.3, 4.94), (6.5, 4.6)), share, 3)
    # Tower castle, bridge and boats on the water in front of it.
    top = islet(afloat(-3.3, 3.32), 15.5, 11., 2.6, 1.3, .1)
    tower_castle((top[0]-.55, top[1], top[2]-.1*top[3], .8*top[3]), .5, .12)
    causeway(afloat(-1.55, 3.45), far.at(.55, .03), .12)
    b = city_parts()
    walls_, doors = ('f3ecdc', 'f6f0e4', 'efe0c8', 'f3ecdc'), ('8a3429', '2f5570', '3d5a44', 'b98a3c')
    # The road, the row of cottages above it and the kirk on its knoll.
    road = [far.at(-1.+.2*k, .115+.01*sin(k), .25) for k in range(28)]
    b.add([(x, d+s*2.*m, z) for x, d, z, m in road for s in (-1, 1)], [(2*k, 2*k+2, 2*k+3, 2*k+1) for k in range(27)], 'b9a98f')
    for k, (u, t, w, turn_) in enumerate(((1.34, .16, 10.5, .3), (2.2, .24, 9.5, .42), (2.98, .15, 10.5, .22),
                                          (3.72, .27, 8., 1.2), (4.38, .17, 10., .3), (5.3, .24, 8., .3))):
        cottage(b, far.at(u, t), turn_, w, rng, door_=doors[k % 4], wall_=walls_[k % 4], size=1.02)
    kirk = local(far.at(2.5, .66), .4, 1.12)
    grey, slate_ = tint('Kirk', 'ded3c0', 'b3a797'), '454a54'
    gabled(b, kirk, 14., 6.6, 4.4, 4.2, grey, slate_)
    solid(b, kirk, [(8., 1.6, 1.4, 6.7), (10.4, 1.6, 1.4, 6.7)], grey, True)
    solid(b, kirk, [(10.4, 2., 1.8, 6.7), (12.6, .1, .1, 6.7)], slate_, True)
    for u in (-4.6, -1.6, 1.4, 4.4):
        panel(b, lambda a, h, out: kirk(a, -3.3-out, h), u, 1.2, .9, 2.4, 'Small window 1')
    panel(b, lambda a, h, out: kirk(7.+out, a, h), 0., 3.6, 1.1, 2.4, 'Small window 1')
    # Crofts run up the hill in strips between their dykes.
    stone = tint('Dyke', '8f8778', '4f4a43', scale=(9., 9., 16.))
    for u, lean in ((-.75, .25), (.3, .2), (1.55, .1), (3.5, .1), (4.4, .1)):
        dyke(b, far, ((u, .3), (u+lean*.5, .62), (u+lean, .97)), stone)
    dyke(b, far, ((-1.1, .62), (.4, .66), (1.45, .64)), stone)
    flock(b, far, [(rng.uniform(-.5, 1.3), rng.uniform(.4, .9)) for _ in range(12)]+[(rng.uniform(3.5, 4.3), rng.uniform(.45, .85)) for _ in range(5)], rng)
    bd.veil(b, share).draw('Village on the loch', 0, 0, 0)
    # The pier with its shed, creels and a lantern.
    b = city_parts()
    (x, d, z, m), (i, j, _, _) = afloat(1.62, 3.42), far.at(1.86, .05)
    p, n = local((x, d, level, m), atan2(j-d, i-x)-pi/2), hypot(i-x, j-d)/m
    rubble = tint('Pier', '9b8f7f', '665c52', scale=(4., 4., 5.))
    solid(b, p, [(-1.5, 4.4, n+2., 0, n/2), (1.7, 4., n+2., 0, n/2)], rubble, True)
    solid(b, p, [(-1.5, 8.4, 4.4, 2., 1.), (1.72, 8., 4., 2., 1.)], rubble, True)
    solid(b, p, [(1.7, 2.6, 3.2, 4.2, 1.4), (4., 2.6, 3.2, 4.2, 1.4), (5.2, .2, 3.2, 4.2, 1.4)], '6f4434', True)
    for k in range(5):
        solid(b, p, [(1.7, .9, .9, -1.2+.9*(k % 2), 2.+1.1*k), (2.4, .8, .8, -1.2+.9*(k % 2), 2.+1.1*k)], ('5a6a5c', '3f5a70')[k % 2], True)
    b.tube(p(-.9, -.4, 1.7), p(-.9, -.4, 6.4), .12*m, '3b3b3d', n=5)
    turned(b, p, -.9, -.4, [(6.4, .35), (7.1, .3)], 'Lamp glass', 6, True)
    bd.veil(b, .12).draw('Village pier', 0, 0, 0)
    lamp('Pier light', xyz(*p(-.9, -1.4, 6.)), 14., .3*m, 'ffb566')
    fishing_boat('Fishing boat • Mairi', afloat(.02, 3.14), .24, '2f5f86', rng, .08, .95)
    fishing_boat('Fishing boat • Silver Darling', afloat(3.05, 3.6), 2.75, '9a3a2c', rng, .12, 1.)
    fishing_boat('Fishing boat • Eala', afloat(-17.5, 3.12), .3, '37604d', rng, .08, .95)
    # The lighthouse and its keeper's cottage at the mouth of the loch.
    b = city_parts()
    at = far.at(5.98, .55)
    p = local(at, .3, 1.15)
    white, buff = 'f3ede0', 'c08a45'
    turned(b, p, 0, 0, [(-1., 2.6), (0., 2.3), (13.5, 1.55)], white, 12)
    turned(b, p, 0, 0, [(13.5, 2.1), (14.2, 2.1)], buff, 12, True)
    turned(b, p, 0, 0, [(14.2, 1.15), (16., 1.15)], bd._spark('ffe2a0', 16.), 10)
    turned(b, p, 0, 0, [(16., 1.4), (16.9, .8), (17.8, .05)], '2f3136', 10)
    cottage(b, far.at(5.62, .5), .3, 8., rng, wall_=white, slate_='4d525c', size=1.1)
    bd.veil(b, .2).draw('Lighthouse', 0, 0, 0)
    # Birches in their autumn gold along the shore and around the houses, darker alders at the water.
    wood = Wood('Birch wood on the shore', share)
    kinds, bark = (wood.gold, wood.russet, wood.alder, wood.alder), 'cfc4b2'
    for i in range(1500):
        u, t = rng.uniform(-20.5, 5.2), rng.uniform(.1, 1.02)
        grove = sin(u*1.27+1.)+.7*sin(u*2.9-t*4.)+1.1*(t-.45)
        if u > -4.8:
            grove -= .5 if t > .72 else 9.
        elif -13.4 < u < -10.8:
            grove -= 1. if t > .8 else 9.
        if grove < .15:
            continue
        near_ = t < .5
        wood.tree(far.at(u, t), rng.uniform(5., 9.), rng.uniform(3.8, 6.), rng.choice(kinds), rng,
                  4 if near_ else 2, 6 if near_ else 5, bark if near_ else None)
    for u, t in ((.86, .3), (1.78, .3), (1.86, .42), (3.36, .34), (-.6, .2), (-.42, .27), (.05, .34), (.4, .42), (4.0, .32),
                 (2.02, .62), (3.0, .6), (3.1, .7), (4.9, .3), (-13.05, .36), (-12.75, .52), (-11.2, .4)):
        wood.tree(far.at(u, t), rng.uniform(6., 8.5), rng.uniform(4.5, 6.), rng.choice(kinds[:3]), rng, 5, 6, bark)
    for i in range(210):
        u, t = rng.uniform(-21., 5.), rng.uniform(.12, .98)
        wood.tree(far.at(u, t), rng.uniform(.9, 2.2), rng.uniform(2., 5.), rng.choice((wood.alder, wood.gold, ('3f2f20', '6a4a28', '8a6534'))), rng, 1, 5)
    wood.draw()
    b = city_parts()
    at = far.at(-12.1, .3)
    cottage(b, at, .26, 9., rng, lit=1., size=1.15)
    dyke(b, far, ((-13.1, .2), (-12.3, .16), (-11.3, .18), (-10.9, .4), (-11., .75)), stone)
    dyke(b, far, ((-13.1, .2), (-13.3, .55), (-13.1, .9)), stone)
    flock(b, far, [(rng.uniform(-12.9, -11.3), rng.uniform(.5, .85)) for _ in range(8)], rng)
    bd.veil(b, share).draw('Bothy by the wood', 0, 0, 0)
    lamp('Bothy light', xyz(*local(at, .26, 1.15)(0., -3.6, 2.6)), 9., .25*at[3], 'ffb566')


def narrows():
    """What floats in the mouth of the loch: the fish farm, the ferry and an islet with Scots pines."""
    rng = Random(8)
    fish_farm(((5.75, 3.36), (6.55, 3.36), (7.35, 3.36), (6.1, 3.66), (6.82, 3.66)), .12)
    ferry(afloat(7.05, 4.2), 2.95, .2)
    at = islet(afloat(8.62, 3.62), 9., 6.5, 2.4, 4.1, .12)
    b = city_parts()
    needles_ = [tint('Scots pine', c, .75, scale=(3.,)*3) for c in ('1f2f26', '314633', '4b5f3e')]
    bark = tint('Scots pine', '9c5a37', '5c3a2a', scale=(3.,)*3)
    x, d, z, m = at
    for a, q, h in ((-5.6, .5, 11.5), (-3., -1.5, 14.5), (-.8, 1.6, 16.), (1.8, -.8, 13.5), (4., 1.2, 15.), (6., -.6, 10.5)):
        scots_pine(b, (x+a*m, d+q*m, z-.5*m, m), h, rng, needles_, bark)
    bd.veil(b, .12).draw('Islet with Scots pines', 0, 0, 0)


def second_croft():
    """The next croft along this side of the water, with its fields, dykes and sheep."""
    rng = Random(23)
    share = .1
    near = Strand('Farm pasture', ((9.5, 4.02), (10.2, 3.92), (11.5, 3.78), (13., 3.6), (15., 3.42), (18., 3.25), (31., 3.)),
                  ((9.5, 3.7), (10.1, 4.5), (10.4, 5.03), (10.8, 5.18), (12.2, 5.18), (14., 5.22), (18., 5.36), (31., 5.5)),
                  share, 7, columns=72, ground=('Pasture', pasture), point=(9.95, 11.))
    b = city_parts()
    stone = tint('Dyke', '8f8778', '4f4a43', scale=(9., 9., 16.))
    cottage(b, near.at(11.55, .42), .34, 11., rng, lit=1., size=1.2, door_='2f5570')
    p = local(near.at(12.75, .46), .34, 1.2)
    gabled(b, p, 8., 5., 2.4, 2.2, stone, '7a4a38')
    panel(b, lambda u, h, out: p(u, -2.5-out, h), 0., 0., 2., 2., '3d3029')
    for points in (((10.85, .44), (11., .3), (12.4, .28), (14.2, .34), (17., .3)), ((13.4, .32), (13.7, .6), (14.1, 1.)), ((16., .33), (16.4, .66), (16.9, 1.)),
                   ((11.35, .66), (12., .72), (13.75, .68), (16.4, .7), (19., .66)), ((12.2, .72), (12.4, 1.))):
        dyke(b, near, points, stone)
    flock(b, near, [(rng.uniform(13.9, 16.), rng.uniform(.38, .64)) for _ in range(9)]+[(rng.uniform(16.4, 18.6), rng.uniform(.36, .62)) for _ in range(6)]
          + [(rng.uniform(12.6, 13.6), rng.uniform(.12, .24)) for _ in range(4)], rng)
    wood = Wood('Birches at the second croft', share)
    kinds, bark = (wood.gold, wood.russet, wood.alder), 'd9cfc0'
    for i in range(170):
        u, t = rng.uniform(11.4, 24.), rng.uniform(.3, 1.02)
        if sin(u*1.7+.6)+.8*sin(u*3.1+t*5.)+1.5*(t-.86) < .9 or (t < .7 and u < 13.8):
            continue
        wood.tree(near.at(u, t), rng.uniform(4.5, 7.5), rng.uniform(3.6, 5.4), rng.choice(kinds), rng, 4 if t < .7 else 3, 6, bark if t < .8 else None)
    for u, t in ((11.2, .6), (12.25, .7), (13.15, .86), (13.66, .7)):
        wood.tree(near.at(u, t), rng.uniform(5.5, 7.5), rng.uniform(4, 5.5), rng.choice(kinds), rng, 5, 6, bark)
    for i in range(60):
        wood.tree(near.at(rng.uniform(10.6, 24.), rng.uniform(.1, .26)), rng.uniform(.8, 1.8), rng.uniform(1.6, 3.6), rng.choice(kinds), rng, 1, 5)
    wood.draw()
    bd.veil(b, share).draw('Second croft', 0, 0, 0)
    at = near.at(11.55, .42)
    lamp('Croft light', xyz(*local(at, .34, 1.2)(0., -3.6, 2.6)), 9., .25*at[3], 'ffb566')


# --- The painted hills ---------------------------------------------------------------------------------

def plane(name, d, foot, haze, line, **options):
    return bd.mountains(name, [(u, v-foot) for u, v in line], d, .5-foot/lens.rise, haze=haze, **options)


def upon(ridge_, u, t):
    """A point between the vertices of a painted slope, t from 0 at the crest to 1 at the foot."""
    us, points = ridge_.us, ridge_.points
    i, j = (u-us[0])/(us[1]-us[0]), min(max(t, 0.), .999)*ridge_.rows
    a, e = min(len(us)-2, max(0, int(i))), int(j)
    i, j = i-a, j-e
    return tuple((1-i)*((1-j)*points[a, e]+j*points[a, e+1])+i*((1-j)*points[a+1, e]+j*points[a+1, e+1]))


def wash(name, ridge_, tone, share):
    """Blend a colour into a painted slope. share(U, T) gives 0 to 1, T runs from the crest to the foot."""
    T, U = np.meshgrid(np.arange(ridge_.points.shape[1])/ridge_.rows, ridge_.us)
    data = bpy.data.objects['Valley • '+name].data.attributes['Tint'].data
    rgba = np.empty(4*len(data), np.float32)
    data.foreach_get('color', rgba)
    rgba, k = rgba.reshape(-1, 4), np.clip(share(U, T), 0, 1).ravel()[:, None]
    rgba[:, :3] = rgba[:, :3]*(1-k)+np.array(color(tone)[:3])*k
    data.foreach_set('color', rgba.ravel())


def burn(b, ridge_, u, start, end, wide, mat):
    """A thread of white water that finds its way down the hollows of a slope. Returns its course (t, u)."""
    path, n, lean = [], round((end-start)*44), 0.
    for k in range(n+1):
        t = start+(end-start)*k/n
        way = min((-.05, -.03, -.015, 0., .015, .03, .05), key=lambda e: upon(ridge_, u+e, min(1., t+.03))[2]+30.*(e-.7*lean)**2)
        lean = .6*lean+.4*way
        u += lean+.014*sin(.6*k+3*u)
        x, d, z = upon(ridge_, u, t)
        path.append((u, lens.see(x, d, z)[1], d-.8, t))
    # Follow the general fall of the slope and not every fold of the mesh.
    tops = [sum(q[1] for q in path[max(0, k-2):k+3])/len(path[max(0, k-2):k+3]) for k in range(n+1)]
    # White where the water falls, lost among the heather in between.
    full = [max(0., .3+1.5*float(bd._noise(.21*j+7.3*u, 2.7, 9)))*(.45+.55*j/n) for j in range(n+1)]
    for k in range(n):
        if full[k]+full[k+1] < .02:
            continue
        quad = []
        for j, s in ((k, -1), (k, 1), (k+1, 1), (k+1, -1)):
            x, z = lens.at(path[j][0]+s*wide*full[j]/2, tops[j], path[j][2])
            quad.append((x, path[j][2], z))
        b.face(quad, mat)
    return [q[3] for q in path], [q[0] for q in path]


def cloud(name, u, v, wide, tall, d, seed, share=.92):
    """A bank of cloud that drags across a summit."""
    T, W = np.meshgrid(np.linspace(-1, 1, 121), np.linspace(-1, 1, 41), indexing='ij')
    puff = bd._fractal(T*wide*.42+seed, W*tall*.8, seed, 5, .5)
    # Dense against the slope on the left, torn into rags down the wind.
    edge = 1-np.abs(T)**(1.6+.9*(T < 0))-np.abs(W*(1+.35*T)+.2*np.sin(2.*T+seed))**1.8
    cover_ = np.clip(1.25*edge+(.55+.5*T)*puff-.08, 0, 1)
    cover_ = share*cover_*cover_*(3-2*cover_)*np.clip((1-np.abs(T))/np.where(T > 0, .6, .15), 0, 1)*np.clip((1-np.abs(W))/.35, 0, 1)
    light = np.clip(.55+.28*W+.5*puff, .25, 1.)
    mat = bd._painted(name, .45, .3, (3., .03), 'eceaee')
    nt = mat.node_tree
    end = nt.nodes['Material Output'].inputs['Surface']
    shown, clear, share_ = (nt.nodes.new('ShaderNode'+k) for k in ('MixShader', 'BsdfTransparent', 'Attribute'))
    share_.attribute_name = 'Cover'
    nt.links.new(share_.outputs['Fac'], shown.inputs[0])
    nt.links.new(clear.outputs[0], shown.inputs[1])
    nt.links.new(end.links[0].from_socket, shown.inputs[2])
    nt.links.new(shown.outputs[0], end)
    points = []
    for a, e in zip((u+T*wide/2+.12*wide*W*.3).ravel(), (v+W*tall/2+.1*T*tall).ravel()):
        x, z = lens.at(a, .5-e/lens.rise, d)
        points.append(xyz(x, d, z))
    i, j = np.meshgrid(np.arange(120), np.arange(40), indexing='ij')
    k = (i*41+j).ravel()
    ob = mesh('Valley • '+name, points, np.stack((k, k+41, k+42, k+1), 1).tolist(), mat, True)
    ones = np.ones(T.shape)
    for label, kind, slot, data in (('Sunlight', 'FLOAT_COLOR', 'color', np.stack((.42*light, .42*light, .7*light, ones), -1)),
                                    ('Tint', 'FLOAT_COLOR', 'color', np.stack((.78*ones, .78*ones, .82*ones, ones), -1)),
                                    ('Openness', 'FLOAT', 'value', .5+.45*light), ('Mist', 'FLOAT', 'value', .45*ones), ('Cover', 'FLOAT', 'value', cover_)):
        ob.data.attributes.new(label, kind, 'POINT').data.foreach_set(slot, data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


def highlands():
    """Four planes. Their spurs interlock around the mouth of the loch, where the evening sun goes down."""
    group('08  •  Highland ridges')
    plane('Cuillin', 160., 4.5, .78, (
        (-31, 7.8), (-24, 8.2), (-17, 7.7), (-8, 7.8), (0, 7.6), (3.4, 7.5), (4.6, 7.8), (5.5, 7.95), (6.2, 8.25), (6.7, 8.15), (7.3, 8.3), (7.8, 7.95),
        (8.6, 8.2), (9.4, 7.7), (10.6, 7.9), (12., 7.5), (18., 7.8), (24, 7.6), (31, 7.9)),
        rock=('7c8596', '667084'), cover=('707884', '727a70'), treeline=.2, rugged=.8, mist=.4, sky=.4, seed=12, detail=.55, spread=8.)
    ben = plane('Beinn Mhòr', 128., 4.4, .46, (
        (-31, 8.4), (-25, 8.8), (-20.5, 8.2), (-16, 8.7), (-12, 8.1), (-9, 7.95), (-7, 8.1), (-5.4, 8.4), (-4, 9.1), (-2.9, 9.75), (-2.1, 9.95), (-1.2, 9.65),
        (0, 9.35), (.9, 9.05), (2, 8.3), (3.2, 7.75), (4.3, 7.4), (5.3, 6.8), (6.2, 6.), (7., 5.2), (7.8, 4.7), (8.6, 4.8), (9.4, 5.6), (10.4, 6.9), (11.6, 8.),
        (13, 8.8), (14.6, 9.), (16, 8.6), (18.5, 8.), (22, 8.6), (26, 8.3), (31, 8.5)),
        rock=('887b74', '514b52'), cover=('4a4633', '65543b'), treeline=.6, rugged=.74, snow=4.85, mist=.5, sky=.16, seed=5, detail=.8, spread=11.)
    mid = plane('Sgùrr na Ciste', 100., 4.2, .32, (
        (-31, 7.8), (-26, 8.1), (-21, 7.6), (-17, 8.0), (-13, 7.8), (-10, 7.75), (-7.6, 7.35), (-5.4, 6.7), (-3.4, 6.55), (-1.4, 6.85), (.6, 7.15), (2.4, 7.2),
        (3.8, 6.95), (4.9, 6.45), (5.9, 5.7), (6.8, 4.95), (7.6, 4.3), (8.4, 4.), (9.4, 4.6), (10.4, 5.6), (12, 6.8),
        (14, 7.6), (17, 7.95), (20, 7.6), (24, 8.0), (31, 7.8)),
        rock=('655c58', '474348'), cover=('403f2a', '57472d'), treeline=1., rugged=.6, mist=.55, sky=.1, seed=8, detail=.75, spread=8.)
    near = plane('Druim', 78., 3.7, .16, (
        (-31, 6.9), (-24, 7.3), (-19, 6.9), (-15, 7.4), (-11.5, 7.1), (-9, 7.), (-7.2, 6.55), (-5.8, 5.95), (-4.6, 5.5), (-3.4, 5.4), (-2.2, 5.55), (-1, 5.9),
        (.6, 6.3), (2., 6.42), (3.3, 6.15), (4.5, 5.55), (5.4, 5.), (6.1, 4.5), (7, 3.9), (9, 3.9), (9.8, 4.6), (10.8, 5.5),
        (12.5, 6.3), (15, 6.8), (18, 7.1), (22, 7.2), (31, 6.9)),
        rock=('5a534a', '413d3b'), cover=('33351f', '4a3a22'), treeline=1.3, rugged=.5, mist=.2, sky=.05, seed=21, detail=.9, spread=5.6)
    # Planted spruce with straight edges that run up the hill. The slope itself takes the dark tone and
    # single trees stand on it. Birch and oak in autumn colours fill the hollows along the foot.
    rng, b = Random(17), city_parts()
    for name, ridge_, share, size, plots in (
            ('Druim', near, .06, 1., ((-10.4, -8.4, .1, .5, -.8), (.7, 1.8, .1, .34, .7), (3.3, 4.1, .16, .5, .6),
                                      (-17.5, -14.6, .12, .5, .7), (13.4, 16., .12, .46, -.8))),
            ('Sgùrr na Ciste', mid, .24, .72, ((-12.6, -10.4, .16, .4, -.7), (-3.6, -2.2, .12, .36, .6), (14.5, 17., .18, .42, .6)))):
        tones = [tint('Spruce %d' % round(100*share), c, .8, share) for c in ('141a0c', '1a210f', '232a14')]
        for u0, u1, t0, t1, lean in plots:
            def plot(U, T):
                off = U-lean*(T-t0)+.12*np.sin(9*T+u0)
                return .8*np.clip((off-u0)/.1, 0, 1)*np.clip((u1-off)/.1, 0, 1)*np.clip((T-t0)/.04, 0, 1)*np.clip((t1-T)/.04, 0, 1)
            wash(name, ridge_, '26301f', plot)
            for _ in range(round(210*(u1-u0)*(t1-t0)/size/size)):
                t = rng.uniform(t0, t1)
                x, d, z = upon(ridge_, rng.uniform(u0, u1)+lean*(t-t0), t)
                h, turn_ = size*rng.uniform(.1, .17)/lens.scale(d, z), rng.uniform(0, 6)
                foot = [(x+.26*h*cos(k*.5*pi+turn_), d+.26*h*sin(k*.5*pi+turn_), z-.1*h) for k in range(4)]
                for k in range(4):
                    b.face([foot[k], foot[(k+1) % 4], (x, d, z+h)], tones[(k+rng.randrange(2)) % 3])
    wood = Wood('Valley • birch wood', .07)
    kinds = (('2b2213', '4c3c18', '6b4f20'), ('2a1c11', '4c2d17', '633c1c'), ('1c2213', '2c3318', '404220'))

    def grove(U, T):
        return np.sin(U*1.3+T*3.)+.8*np.sin(U*2.7-T*8.+2.)+5.5*(T-.52)
    wash('Druim', near, '4b3a1e', lambda U, T: .75*np.clip((grove(U, T)-.1)/.6, 0, 1)*np.clip((T-.2)/.1, 0, 1))
    for i in range(7200):
        u, t = rng.uniform(-22, 22), rng.uniform(.24, .66)
        if grove(u, t) < .5:
            continue
        x, d, z = upon(near, u, t)
        wood.tree((x, d, z, 1/lens.scale(d, z)), rng.uniform(.09, .15), rng.uniform(.09, .15), rng.choice(kinds), rng, 1, 4)
    wood.draw().visible_shadow = False
    b.draw('Valley • forestry', 0, 0, 0).visible_shadow = False
    # Burns fall from the corries in dark gullies of their own.
    b, foam = city_parts(), []
    for k, share in enumerate((.28, .44, .58)):
        foam.append(surface('Burn • %d' % k, 'aab3ba', .5))
        bd._fade(foam[-1], share, .1)
    for name, ridge_, u, start, end, wide, k in (
            ('Druim', near, -8.1, .1, .96, .046, 0), ('Druim', near, 3.75, .1, .96, .046, 0), ('Druim', near, -12.6, .1, .96, .046, 0),
            ('Druim', near, 17.6, .1, .96, .046, 0),
            ('Sgùrr na Ciste', mid, -2.05, .08, .8, .044, 1), ('Sgùrr na Ciste', mid, 12.7, .08, .8, .044, 1),
            ('Beinn Mhòr', ben, -.6, .16, .72, .042, 2), ('Beinn Mhòr', ben, 13.7, .16, .72, .042, 2)):
        ts, course = burn(b, ridge_, u, start, end, wide, foam[k])
        wash(name, ridge_, '2a2a22', lambda U, T: .7*np.exp(-((U-np.interp(T, ts, course))/(.09+.16*T))**2)*np.clip((T-start+.06)/.08, 0, 1))
    b.draw('Valley • burns', 0, 0, 0).visible_shadow = False
    cloud('Cloud on the ben', -1.2, 8.72, 8.8, 1.15, 104., 3)
    cloud('Cloud on the eastern top', 14.6, 8.6, 5.6, 1.2, 104., 11)


bay()
narrows()
second_croft()
highlands()

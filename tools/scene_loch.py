"""A whitewashed croft, a timber reading room and an autumn Highland loch."""
from math import radians
from country_homes import Frame, finish
from mathutils import noise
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


# Four folded faces step back from the far shore. Measure the crest profiles
# on the camera plane, then solve for their world positions at each depth.
# The foot of the first ridge continues below the water all along the loch.
def peak(x,k):
    if k == 0:
        h = (5.894+.383*sin(.508*x-.833)+.472*sin(.307*x-.633)
             +.934*exp(-((x-8.124)/3.562)**2))
    elif k == 1:
        h = (6.614+.544*sin(.39*x-1.21)+.481*cos(.692*x+.26)
             +.67*exp(-((x-4.147)/3.41)**2))
    elif k == 2:
        h = (6.924+2.396*exp(-((x+1.446)/4.25)**2)+.491*exp(-((x+8.468)/3.165)**2)
             +.179*cos(.782*x+1.65))
    else:
        h = (7.45+1.027*exp(-((x-6.936)/2.134)**2)+.467*sin(.31*x+3.6)
             +.295*sin(.711*x-1.1))
    return h+.096*sin(1.982*x+3.16*k)+.054*cos(4.126*x-k)+.025*sin(9.842*x+4.22*k)+.011*cos(23.18*x)


def hills_material(k):
    mat = atmosphere('Range Highland '+str(k),[(0,8),(1,6)])
    nt = mat.node_tree
    ramp = nt.nodes['Color Ramp'].color_ramp
    fog = nt.nodes.new('ShaderNodeAttribute')
    fog.attribute_name = 'Valley mist'
    blend = nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(fog.outputs['Fac'],blend.inputs[0])
    radiance = nt.nodes['Emission'].inputs[0]
    nt.links.new(radiance.links[0].from_socket,blend.inputs[1])
    nt.links.new(blend.outputs[0],radiance)
    palettes = {
        'evening': ('3e4250','625653','4c5264','796570','5f586b','a2796b','786888','b58b81','b8afbf'),
        'dawn': ('3c3844','675055','514457','89605c','69576a','a2736b','866875','b88977','d6bac2'),
        'day': ('404f41','666843','455657','70725e','5d6d78','888574','788da0','a4a198','bbcde4'),
        'dusk': ('2d2836','583d42','3e344e','755660','55496b','92637a','7c5774','9d6472','a88eb5'),
        'night': ('121927','1c2941','1c263b','2a3958','222e4b','354568','2c3961','4a527e','4b5981'),
    }
    for f,phase in moments:
        tones = palettes[phase]
        for j,el in enumerate(ramp.elements):
            key(el,'color',color(tones[k*2+j]),f)
        key(blend.inputs[2],'default_value',color(tones[-1]),f)
    return mat


def ridge_band(k):
    nx,ny = 844,47
    values, haze = [], []
    c,s = cos(angle),sin(angle)
    def mountain(i,j):
        u = (i/nx-.5)*59.7
        t = j/ny
        # High shoulders and diagonal gullies, softened beneath the cloud.
        top = peak(u,k)
        toe = (2.74 if not k else 3.184)+.126*cos(.615*u+k)
        v = toe+(top-toe)*t
        seam = noise.fractal((.411*u,.444*v,k+1.631),.734,2.03,4)
        rake = .732*u+.872*sin(.366*u+k)+.413*seam
        crease = noise.fractal((.563*u,1.513*v-rake,1.661*k),.786,2.061,5)
        fine = noise.fractal((.932*u+.327*(v-top),3.37*v-rake,1.771*k),.689,2.234,4)
        v += .361*crease*t*(1-t)
        d = 46.16+9.316*k+6.323*t+.331*crease+.52*sin(.613*u+4*k)
        scale = (d+distance*c)/(focus*c-v*s)
        point = xyz(centre+u*scale,d,target+(v*scale-d*s)/c)
        aspect = (peak(u-.157,k)-peak(u+.157,k))*1.271
        tone = .926+.258*aspect+.164*seam+.338*crease+.289*fine
        values.append(max(.423,tone))
        altitude = (4.526,5.93,6.939,7.51)[k]
        center = altitude+.267*sin(.523*u+1.56*k)+.183*cos(.354*u-.33*k)+.104*fine
        band = exp(-((v-center)/max(.171,.306+.12*sin(.43*u-k)+.14*seam))**2)
        haze.append((.079 if k==0 else .283)*band*(.68+.29*cos(u*.776+k)+.37*crease)+.04*(1-t))
        return point

    terrain = grid_mesh('Valley • loch '+str(k),nx,ny,mountain,hills_material(k))
    terrain.visible_shadow = terrain.visible_diffuse = False
    for label, data in (('Hillside light',values),('Valley mist',haze)):
        attr = terrain.data.attributes.new(label,'FLOAT','POINT')
        attr.data.foreach_set('value',data)


# The first range physically meets the water and occludes it in the motion
# mask. Only the three higher ridges belong to the distant sky collection.
group('25  •  Opposite shore')
ridge_band(0)
group('08  •  Highland ridges')
for k in range(1,4):
    ridge_band(k)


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


def bristle(p,h,n,r,seed=False):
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
        grass.arch(root,bend,tip,w,shade)
    if seed:
        for j in range(3):
            a = j*2.4+rand(-.4,.4)
            tip = p+lean*1.84+xyz(cos(a)*r*.844,sin(a)*r*.844,h*rand(1.039,1.457))
            w = xyz(.004,0,.004)
            grass.face([p-w,p+w,tip+w,tip-w],choose([3,4,5]))
            grass.leaf(tip,tip+up*.076+lean*.461,.017,a,choose([6,6,7,8]))


for i in range(148672):
    x,d = random_ground()
    if not on_moor(x,d,-.042):
        continue
    a = rand(0,2*pi)
    p = xyz(x,d,land(x,d)-.033)
    h = rand(.12,.245)*(.982+.27*sin(.682*x-.712*d))
    grass.leaf(p,p+xyz(.127*cos(a)+.038,.121*sin(a),h),rand(.017,.036),a-yaw+pi/2,
               choose([0,0,1,1,2,2,3,4,5,6]),.044)
    if len(grass.vs)>183000:
        grass.flush('Ground cover')
grass.flush('Ground cover')
for i in range(5132):
    x,d = random_ground()
    if not on_moor(x,d):
        continue
    h = (.276+.063*sin(x*2.34-.812*d)+.052*cos(.562*d+1.223*x))*rand(.818,1.428)
    bristle(xyz(x,d,land(x,d)-.031),h,int(rand(14,25)),h*1.157,i%7==0)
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


group('22  •  Bell heather and autumn bracken')
heath = Batch([foliage('Moorland '+h,h) for h in
               ('342c21','3f4621','635428','746332','85754a','633751','975279',
                '9b5671','b66a8d','ca84a7','dfa7bd','a76793','704467')])
fern = Batch([foliage('Bracken '+h,h) for h in
              ('60391f','a04e23','ba662b','ce7a39','917331','a68d43')])


def bell_heather(x,d,r,h,tone):
    # Tight hemispherical shrubs. The canopy below the flowering shoots is
    # dark and fairly continuous, with the length of each spike falling off
    # towards the edges. Small colonies share a dominant flower colour.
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
            heath.face([ribs[j-1],ribs[j],top],choose((0,1,1,2,3,5)))
            heath.face([ribs[j],ribs[j-1],center-up*.069],0)
    for j in range(117):
        a = j*2.399
        v = lobe(a)
        f = sqrt(rand(.032,1.272))
        root = p+v*(r*f*.774)
        tip = p+v*(r*f*1.099)+up*(h*rand(.84,1.217)*(1.132-.549*f*f+.089*sin(3*a+phase)))
        heath.leaf(root,tip,.051,a,choose([1,1,2,3,4,5]),.063)
        if j%4:
            spike = tip-root
            q = tip+spike*rand(.102,.352)
            idx = choose((tone,tone,tone,5,6,7,8,11,12))
            heath.leaf(tip-spike*.26,q,.028,a+1.476,idx,.008)
            if j%3==0:
                heath.leaf(tip,q+v*.049,.022,a+.178,choose([8,9,10]),.011)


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

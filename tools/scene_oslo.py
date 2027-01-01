"""Bjørvika from the fjord: the opera, Barcode, the town that climbs behind it and the long spruce ridges.

The camera looks north-east. The opera stands at bearing 35, Plaza at 24, Grefsenkollen at 26, Grønland
church at 54 and MUNCH at 63 degrees, which gives half a frame metre per degree near the middle. What lies
farther round is drawn closer: City Hall (317) and Akershus (302) on the left, Vålerenga church (78),
Ekeberg (130) and Sørenga (133) on the right.
"""
import numpy as np
from hillside import aim_camera, bevel, color

# Centre the complete diagonal quay, leaving room for the kayak under
# the folds of the Opera House and the Barcode skyline behind them.
incline = 12.44
aim_camera(xyz(2.65,-224*cos(incline*pi/180),2.52+224*sin(incline*pi/180)),incline)

surface('Bianco Carrara','fffdfa',.41,texture=('cecfd5',(1.7,3.6,.77),.005))
surface('Pearl marble','fcfcfe',.4,texture=('d9d5d5',(1.7,3,.93),.004))
surface('Cloud marble','f0f1f5',.37,texture=('caced5',(2,4,.93),.004))
surface('Stone bedding','969aa4',.72)
surface('Slate paver','928880',.57,texture=('4b4c51',(4,6,2.2),.014))
surface('Interlock','b2b1aa',.62,texture=('6f6761',(5,6,3.2),.011))
surface('Dark sheet metal','56626c',.43,.49,('354651',(11,14,6),.003),glow=.04)
surface('Pressed aluminium','606e7c',.48,.48)
surface('Brushed aluminium','55606c',.51,.46)
surface('Titanium','465259',.35,.5)
surface('Seam','191f25',.43,.34)
surface('Patinated frame','526161',.27,.63)
surface('Oak rib','ca8e35',.4,texture=('835027',(5,4,.24),.003))
surface('Honey oak','935a1e',.51,texture=('492817',(10,12,.21),.005),glow=.09)
surface('Wall washer','ffb10d',.32,glow=7.3)
surface('Footlight','ffc337',.27,glow=14)
surface('Cove lamp','ffb92b',.27,glow=3.4)
surface('Harbour brass','857552',.28,.75)
surface('Museum limestone','eee4d5',.43,texture=('b5b7b8',(2,4,1),.006))

# The translucent glass picks up the sky above the warm timber galleries.
glass = material('Low iron glass').node_tree
glass.nodes['Principled BSDF'].inputs['Base Color'].default_value = color('72b8ca')
position = glass.nodes.new('ShaderNodeSeparateXYZ')
glass.links.new(glass.nodes.new('ShaderNodeNewGeometry').outputs[0],position.inputs[0])
reflection = glass.nodes.new('ShaderNodeMapRange')
reflection.inputs['From Min'].default_value = .3
reflection.inputs['From Max'].default_value = 6.5
reflection.inputs['To Min'].default_value = .16
reflection.inputs['To Max'].default_value = .58
glass.links.new(position.outputs['Z'],reflection.inputs['Value'])
glass.links.new(reflection.outputs[0],glass.nodes['Mix Shader'].inputs[0])

stone_tiles = ['Bianco Carrara','Pearl marble','Cloud marble']
pavers = Batch(stone_tiles)
beds = Batch(['Stone bedding'])

def on_plane(a,b,c,p):
    normal = (b-a).cross(c-a)
    return p - up*((p-a).dot(normal)/normal.z)

def quad(a,b,c,d,u,v):
    return a.lerp(b,u).lerp(d.lerp(c,u),v)

def plate(name, corners, thickness, mat, edge=.009):
    corners = list(corners)
    n = len(corners)
    bottom = [p-up*thickness for p in corners]
    faces = [tuple(range(n)),tuple(reversed(range(n,n*2)))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,i+n,j+n,j))
    return bevel(mesh(name,corners+bottom,faces,mat),edge)

def beam(a,b,w,mat,h=None,r=.004):
    axis = b-a
    ob = box((a+b)*.5,(w,h or w,axis.length),mat,r)
    ob.rotation_euler = axis.to_track_quat('Z','Y').to_euler()
    return ob

def marble(corners,cols,rows,thickness,edge=True):
    a,b,c,d = corners
    plate('Marble field',corners,thickness,'Bianco Carrara',.013)
    # Individual gently varied white slabs. Recessed narrow beds on top,
    # and downward returns on each exposed edge.
    def point(u,v):
        return quad(a,b,c,d,u/cols,v/rows)
    beds.face([p+up*.004 for p in corners],0)
    for i in range(cols):
        for j in range(rows):
            u,v = i+.012,j+.009
            x,y = i+.988,j+.991
            tile = [point(u,v),point(x,v),point(x,y),point(u,y)]
            pavers.face([p+up*.009 for p in tile],choose([0,0,0,1,1,1,2]))
    if edge:
        for j in range(1,cols):
            p = point(j,0)
            rod(p+up*.006,p-up*(thickness-.006),.005,'Stone bedding',n=5)

def curtain(bl,br,tr,tl,bays,levels=2,posts=.052,shared_start=False):
    mesh('Fjord glazing',[bl,br,tr,tl],[(0,1,2,3)],glazing)
    # Return the glass fins into the gallery, normal to each frontage.
    offset = up.cross(br-bl).normalized()*.173
    for i in range(1 if shared_start else 0,bays+1):
        u = i/bays
        a,b = bl.lerp(br,u),tl.lerp(tr,u)
        if (b-a).length < .04:
            continue
        width = posts*(1.41 if i in (0,bays) else 1)
        beam(a,b,width,'Patinated frame',h=width*1.28)
        if i%3==0 and b.z-a.z>2:
            # The curtain is stiffened by deep glass fins.
            mesh('Glass fin',[a,b,b+offset,a+offset],[(0,1,2,3)],glazing)
    for j in range(levels+1):
        t = j/levels
        beam(bl.lerp(tl,t),br.lerp(tr,t),posts*(.92 if j in (0,levels) else .53),'Patinated frame')

waterline = -.68
group('10  •  Inner Oslofjord')
water(waterline,near=-111,far=13,setback=109)
# The sheltered basin has smaller ripples than the open fjord.
inlet = bpy.data.objects['Inlet']
inlet.scale.z = .64
inlet.location.z = waterline*(1-inlet.scale.z)
sky = sc.world.node_tree
fill = sky.nodes.new('ShaderNodeMapRange')
sky.links.new(sky.nodes.new('ShaderNodeLightPath').outputs['Is Glossy Ray'],fill.inputs['Value'])
fill.inputs['To Min'].default_value = 1.
fill.inputs['To Max'].default_value = .42
sky.links.new(fill.outputs[0],sky.nodes.get('Background').inputs['Strength'])
sea = material('Fjord').node_tree
sea.nodes['Principled BSDF'].inputs['Roughness'].default_value = .084
sea.nodes['Bump'].inputs['Distance'].default_value = .019
sea.nodes['Color Ramp'].color_ramp.elements[0].color = color('091d2d')
sea.nodes['Color Ramp'].color_ramp.elements[1].color = color('1c5664')

# The waterside edge of the forecourt runs obliquely through both frames.
def edge_d(x):
    return -11.04-.49*x

def corner(x,t):
    return xyz(x,edge_d(x)+.178+t*.714,.009)

group('09  •  Forecourt')
quay = [xyz(x,edge_d(x),0) for x in (-10.12,14.7)]
plate('Opera quay',[v-up*.14 for v in quay]+[xyz(14.7,11,-.14),xyz(-10.12,11,-.14)],1.46,'Interlock')
plate('Promenade',quay+[xyz(14.7,10.97,0),xyz(-10.12,10.97,0)],.16,'Pearl marble')
group('10  •  Harbour promenade')
# The granite beds follow the quay, with staggered joints.
beds.face([corner(x,j)-up*.005 for x,j in
           ((-10.11,0),(14.69,0),(14.69,6),(-10.11,6))],0)
piazza = Batch(['Pearl marble','Museum limestone','Cloud marble'])
for j in range(6):
    for i in range(34):
        a = max(-10.11,-10.11+(i-.5*(j%2))*.752)
        b = min(14.69,-10.11+(i+1-.5*(j%2))*.752)
        if b-a<.046:
            continue
        piazza.face([corner(a+.007,j),corner(b-.007,j),corner(b-.007,j+.961),
                     corner(a+.007,j+.961)],choose([0,1,1,2]))
piazza.flush('Paving stones')
# The warm lamps leave an elongated core in the reflections, softened by
# surface motion. These light cards remain invisible to camera and shadow rays.
glint = surface('Promenade reflection','ffae29',glow=2.86)
nt = glint.node_tree
uv = nt.nodes.new('ShaderNodeTexCoord')
axis = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(uv.outputs['Generated'],axis.inputs[0])
taper = nt.nodes.new('ShaderNodeMapRange')
taper.inputs['To Min'].default_value = .93
taper.inputs['To Max'].default_value = 0
nt.links.new(axis.outputs['Z'],taper.inputs['Value'])
mix = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(taper.outputs[0],mix.inputs[0])
nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])

# Measure coping and masonry along the diagonal. Stagger the joints by
# half a stone, cutting both ends back to the corners of the quay.
def course(n, stagger=False):
    for i in range(n+int(stagger)):
        u = i-.5*stagger
        a = -10.12+24.82*max(u,0)/n
        b = -10.12+24.82*min(u+1,n)/n
        yield (a+b)*.5, (b-a)*sqrt(1+.49**2)-.012

for j in range(2):
    stones = [choose(['Slate paver','Interlock','Interlock','Interlock']) for _ in range(36)]
    for i,(x,length) in enumerate(course(36,j==1)):
        box(xyz(x,edge_d(x)-.07,-.369-j*.306),(length,.122,.294),
            stones[i%36],.008,-yaw-atan2(.49,1),'Quay blocks')
for x,length in course(30):
    box(xyz(x,edge_d(x),-.103),(length,.39,.211),'Museum limestone',.013,
        -yaw-atan2(.49,1),'Quay blocks')
for i in range(15):
    x = -9.62 + i*1.695
    p = xyz(x,edge_d(x)+.37,.008)
    rod(p,p+up*.305,.062,'Titanium',.057,12)
    rod(p+up*.265,p+up*.398,.084,'Footlight',.082,12)
    rod(p+up*.396,p+up*.423,.085,'Harbour brass',.075,12)
    lamp('Promenade light',p+up*.401,7.6,.136,'ffb64e')
    rod(p+up*.225,p+up*.259,.072,'Harbour brass')
    q = p+xyz(0,-.641,-.133)
    reach = 2.25+.37*sin(i*4.68)
    path = far_mesh('Lamp on water',[q+xyz(a,0,h) for a,h in
                    [(-.083,0),(.083,0),(.072,reach),(-.072,reach)]],[(0,1,2,3)],glint)
    path.visible_camera = False
    path.visible_glossy = True

# The leading fold descends over the low triangular entrance.
# A second roof rises in the other direction above the foyer.
A,B,C,D = [xyz(*p) for p in [(-8.35,-3.45,4.94),(3.36,-9.22,.036),
                              (4.24,.11,1.51),(-5.14,-1.78,4.03)]]
E,F,G = xyz(10.85,-9.55,.036),xyz(12.39,-2.91,.06),xyz(11.38,5.7,2.04)
H,I,J = xyz(-5.27,-1.88,4.87),xyz(4.57,-.11,7.11),xyz(11.54,5.91,4.81)
K,L = xyz(4.02,9.63,5.59),xyz(-7.86,6.8,4.29)
D = on_plane(A,B,C,D)
L = on_plane(H,I,K,L)
F = on_plane(B,E,C,F)
group('09  •  Folded marble')
marble((A,B,C,D),14,12,.435)
marble((B,E,F,C),9,11,.25)
T = C.lerp(F,.479)+up*.024
V = F+up*1.123
plate('East slope',[C,T,G],.254,'Pearl marble')
plate('Return slope',[T,V,G],.254,'Pearl marble')
marble((H,I,K,L),12,8,.59)
plate('East canopy',[I,J,K],.59,'Pearl marble')
# A single plane for the west return. The end of the upper fold at L
# sets the fall of the whole terrace, including the outer glazing.
W = on_plane(A,D,L,xyz(-9.3,4.76,0))
plate('West terraces',[A,D,L,W],.38,'Bianco Carrara')
M,N = xyz(13.96,-4.31,.06),xyz(13.46,8.86,1.82)
# The east ramp is a fold, with a deliberate crease running from the
# end of the clerestory down to the corner of the rehearsal wing.
plate('East return',[V,M,N],.29,'Bianco Carrara')
plate('East return',[V,N,G],.29,'Bianco Carrara')
plate('Low wing',[E,M,F],.29,'Pearl marble')
# Glazing extends right down to the points where the two roofs meet.
base_a = A-up*A.z
tip = A.lerp(B,.915)
curtain(base_a,tip-up*tip.z,tip-up*.433,A-up*.433,12,3,.064)
curtain(D,C,I-up*.579,H-up*.579,13,3,.063)
# The two long frontages share the entire inclined mullion from C to I.
curtain(C,G,J-up*.579,I-up*.579,9,3,.063,shared_start=True)
curtain(W-up*W.z,base_a,A-up*.38,W-up*.38,8,3)
curtain(G,N,xyz(13.46,8.86,3.13),J-up*.58,4,2)
curtain(M-up*M.z,N-up*N.z,N,M,9,1)
stop = T.lerp(V,.239)
curtain(stop-up*.25,F,V-up*.25,stop-up*.243,6,1,.048)
# Recess this triangular window into the low wing, under the V–M marble fascia.
inset = up.cross(M-F).normalized()*.023
curtain(F+inset,M+inset,M+inset,V-up*.245+inset,4,1,.047)
beam(T,V,.079,'Bianco Carrara')
for j in range(8):
    t = j/7
    p = T.lerp(V,t) + xyz(0,.414,-.4)
    beam(p,p-up*.539,.16,choose(['Cove lamp','Oak rib','Cove lamp']))
plate('Studio roof',[J,xyz(13.46,8.86,3.72),K],.59,'Pearl marble')

# Vertical stage fly tower and its warm, finely jointed metal panels.
fly = xyz(4.89,9.76,0)
fly_x,fly_y = xyz(.908,-.419,0),xyz(.419,.908,0)
def stage(x,y,z):
    return fly+fly_x*x+fly_y*y+up*z
fly_angle = -yaw-atan2(.419,.908)
box(stage(0,0,3.992),(5.56,5.02,7.99),'Dark sheet metal',.025,fly_angle)
group('10  •  Fly tower cladding')
# Close the backstage volume to the stepped soffits at the rear.
backstage = [W, L, K, xyz(13.46,8.86,3.72)]
for a,b in zip(backstage,backstage[1:]):
    base,end = a-up*a.z,b-up*b.z
    mesh('Rehearsal wing',[base,end,b,a],[(0,1,2,3)],'Museum limestone')
    bays = max(1,round((b-a).length*2))
    for i in range(bays):
        t = i/bays
        beam(base.lerp(end,t),a.lerp(b,t)-up*.31,.023,'Aluminium')
    for h in (1.08,1.91):
        beam(base+up*h,end+up*h,.135,'Patinated frame')

for j in range(7):
    h = 5.26 + .423*j
    beam(stage(-2.79,-2.52,h),stage(2.79,-2.52,h),.007,'Seam')
    beam(stage(2.79,-2.52,h),stage(2.79,2.52,h),.007,'Seam')
for j in range(9):
    x,y = -2.78 + 5.56*j/8,-2.51 + 5.02*j/8
    beam(stage(x,-2.519,5),stage(x,-2.519,7.982),.007,'Seam')
    beam(stage(2.791,y,5),stage(2.791,y,7.982),.007,'Seam')
# Raised, pressed discs on the aluminium screen of the stage house.
# Reverse the relief rhythm from one sheet to the next.
perforations=city_parts()
for front in (True,False):
    half=2.78 if front else 2.51
    for j in range(7):
        for k in range(8):
            for mx,my in ((1,1),(3,1),(2,2),(1,3),(3,3)):
                u=(k+mx/4)*half/4-half
                v=5.26+.423*(j+my/4)
                if v>7.95:
                    continue
                shift=.011 if (k+j)%3 else .007
                r=.039 if (k*3+j*5+mx+my)%4 else .028
                p=(u,-2.507,v) if front else (2.776,u,v)
                q=(u,-2.51-shift,v) if front else (2.78+shift,u,v)
                perforations.tube(p,q,r,'Pressed aluminium' if (j+k)%4 else 'Brushed aluminium',r*.48,9)
perforations.draw('Fly tower • embossed discs',4.89,9.76,0,-atan2(.419,.908))
box(stage(0,0,7.99),(5.59,5.04,.056),'Titanium',.009,fly_angle)
box(stage(0,0,8.018),(5.51,4.96,.018),'Dark sheet metal',.004,fly_angle)
for a in (-1.76,.42):
    box(stage(a,1.12,8.038),(1.39,.66,.031),'Seam',.003,fly_angle)
    for i in range(13):
        box(stage(a-.617+i*.102,1.12,8.076),(.072,.612,.053),'Dark sheet metal',.003,fly_angle)
beds.flush('Grouted joints')
pavers.flush('Marble tiles')

# Dark oak ribs around the auditorium behind the two open galleries.
group('10  •  The wave wall')
def wall(t):
    return -4.03+14.83*t, 3.88+.87*cos(t*6.52)+3*t

for i in range(112):
    t = i/111
    x,d = wall(t)
    h = 3.61 + 1.53*sin(pi*t)
    slab(x,d,h/2,.14,.33,h,'Honey oak')
    slab(x,d-.196,h/2,.048,.09,h,'Oak rib')
for i in range(8):
    x,d = wall((i+.5)/8)
    lamp('Oak glow',xyz(x,d-1.12,2.55),45,1.6,'ffba1d',xyz(x,d+.31,3.45))
    slab(x,d-.31,2.15,.056,.062,2.11,'Wall washer')
    slab(x,d-.302,1.66,1.16,.073,2.36,'Anodized bronze')
    slab(x,d-.36,1.61,.92,.076,2.24,'Oak rib')
    for step in (-.27,.27):
        slab(x+step,d-.431,1.72,.079,.06,1.77,'Cove lamp')
        slab(x+step,d-.441,2.687,.24,.07,.075,'Wall washer')

# Mezzanine edges follow the sweep of the bent timber wall.
def gallery(t):
    x,d = wall(t)
    d = max(.45+.2*x,d-1.52)
    return xyz(x,d,3.74+.55*sin(pi*t))

for j in range(32):
    p,q = gallery(j/32),gallery((j+1)/32)
    depth = xyz(0,1.29,0)
    plate('Balcony',[p,q,q+depth,p+depth],.143,'Oak rib')
    beam(p-up*.111,q-up*.111,.042,'Wall washer')
    beam(p,p+up*.46,.029,'Brass')
    beam(p+up*.46,q+up*.46,.038,'Brass')
    mesh('Balustrade',[p,q,q+up*.44,p+up*.44],[(0,1,2,3)],glazing)
    if j%4==1:
        rod(p,p-up*2.75,.076,'Honey oak')
        lamp('Gallery',p+up*.18,5,.26,'ffcd74')

# A stair climbs behind the short return of the glass corner.
for i in range(23):
    a = i/23
    stair = xyz(3.35+a*4.65,1.13+a*3.48,1.23+a*2.65)
    towards = xyz(4.65/23,3.48/23,2.65/23)
    box(stair,(.269,.946,.125),'Oak rib',.009,-yaw+.642)
    for side in (-1,1):
        p = stair+xyz(-.276,.367,0)*side
        beam(p,p+up*.512,.025,'Brass')
        beam(p+up*.512,p+up*.512+towards,.049,'Oak rib')
        beam(p-up*.041,p-up*.041+towards,.034,'Wall washer')
for i in range(10):
    x = -2.98+i*1.27
    d = .56 + x*.25 + max(0,x-4.2)*.69
    z = 4.47+1.68*sin(i*.326)
    p = xyz(x,d,z-.74)
    rod(p,p+up*.83,.014,'Harbour brass',n=8)
    rod(p,p+up*.052,.062,'Cove lamp',n=10)
    lamp('Pendant',p,9.6,.175,'ffbf6d')
    rod(p-up*.614,p-up*.69,.038,'Cove lamp',n=9)
    rod(p-up*1.34,p-up*1.406,.056,'Footlight',n=9)
    rod(p,p-up*1.41,.009,'Harbour brass',n=7)
    if i%2:
        beam(p+up*.55,p-up*1.13,.024,'Titanium')

# Return gallery, counter and reading lights tucked behind the glass corner.
def visitor(t):
    return xyz(-2.72+t*6.12,.251+t*.649,3.433-.876*t)

for j in range(22):
    p,q = visitor(j/22),visitor((j+1)/22)
    span = xyz(0,.69,0)
    plate('Visitors gallery',[p,q,q+span,p+span],.159,'Anodized bronze')
    beam(p,q,.091,'Oak rib')
    beam(p-up*.109,q-up*.109,.048,'Wall washer')
    beam(p,p+up*.46,.021,'Brass')
    beam(p+up*.46,q+up*.46,.028,'Harbour brass')
for j in range(13):
    x = -.88+j*.666
    h = 2.46+.081*j
    p = xyz(x,1.36+.14*x,h)
    rod(p,p-up*.61,.057,'Oak rib',n=10)
    rod(p-up*.64,p-up*.71,.083,'Footlight',n=10)
    if j%3==1:
        lamp('Reception',p-up*.78,22,.31,'ffb427')
for i in (1,4,7,10):
    t = i/13
    rod(D.lerp(C,t)+xyz(0,.24,.03),H.lerp(I,t)+xyz(0,.24,-.48),.081,'Titanium',n=12)


# Triangular west entrance, seen through two rows of bronze mullions.
tangent = (B-A).xy.normalized()
tangent = Vector((tangent.x,tangent.y,0))
inward = up.cross(tangent)
angle = atan2(tangent.y,tangent.x)
def lobby(t,d,h):
    return base_a + tangent*t + inward*d + up*h

def joinery(t,d,h,w,l,height,m):
    box(lobby(t,d,h),(w,l,height),m,.006,angle)

for i in range(34):
    t = .17+i*.334
    h = 4.396-.376*t
    joinery(t,2.04,h*.5,.333,.23,h,'Honey oak')
    joinery(t,1.91,h*.5,.064,.061,h,'Oak rib')
for i in range(9):
    t = .62+i*1.259
    h = 4.346-.376*t
    joinery(t,1.88,h*.4,.873,.115,h*.76,'Anodized bronze')
    joinery(t,1.78,h*.4,.727,.081,h*.727,'Honey oak')
    joinery(t,1.714,h*.4,.113,.026,h*.689,'Wall washer')
    for sign in (-1,1):
        joinery(t+sign*.329,1.717,h*.4,.064,.042,h*.701,'Brass')
        joinery(t+sign*.411,1.703,h*.45,.056,.039,h*.761,'Oak rib')
    lamp('Welcome lantern',lobby(t,1.09,h*.58),14.2,.38,'ffbe22')
for i in range(2):
    h = 1.27+i*1.26
    w = (4.4-h-.16)/.376
    joinery(w*.5,.91,h,w,1.62,.137,'Oak rib')
    joinery(w*.5,.081,h-.017,w,.067,.072,'Harbour brass')
    joinery(w*.5,.22,h-.103,w,.048,.048,'Wall washer')
    joinery(w*.5,.229,h+.385,w,.043,.035,'Brass')
    for j in range(int(w/.31)):
        joinery(.15+j*.31,.216,h+.205,.018,.025,.378,'Brass')
for i in range(6):
    t = .54+i*1.26
    h = 4.381-.376*t
    rod(lobby(t,.72,0),lobby(t,.72,h),.074,'Oak rib')

# Lower lobby entrance doors, threshold strips and passage to the quayside.
for i in range(3):
    t = .89+i*1.19
    joinery(t,.073,1.04,1.151,.131,.097,'Anodized bronze')
    for side in (-1,1):
        joinery(t+side*.443,.045,.538,.067,.124,1.03,'Harbour brass')
        joinery(t+side*.083,-.056,.47,.036,.102,.37,'Brass')
        joinery(t+side*.249,.23,.611,.078,.097,.91,'Honey oak')
        joinery(t+side*.436,.34,1.081,.129,.114,.071,'Footlight')
for i in range(15):
    p = lobby(.28+i*.491,.911,.77)
    rod(p,p-up*.58,.023,'Brass',n=6)
    if i%3==0:
        ball(p,(.073,)*3,'Cove lamp')
for j in range(3):
    joinery(.203,3.16,1.02+j*.932,.21,4.82,.081,'Oak rib')
    for i in range(5):
        joinery(.284,1.34+i*.852,.837+j*.923,.054,.046,.137,'Cove lamp')
joinery(2.09,2.3,1.36,4.13,.1,2.72,'Honey oak')

# A return of oak fins and open bays along the narrow west face.
for j in range(13):
    t = j/12
    x,d = -7.91-t*.843,-2.63+t*7.31
    slab(x,d,1.591,.091,.083,3.172,'Honey oak')
    if j%3==1:
        slab(x-.07,d,1.991,.07,.121,.183,'Cove lamp')
for h in (1.27,2.53,3.28):
    beam(xyz(-7.91,-2.63,h),xyz(-8.753,4.68,h),.124,'Oak rib')

# Share one mesh between the many small components of each tower,
# and likewise for the crowns in the hillside forest.
class GeometryBatch:
    def __init__(self):
        self.mats = []
        self.vs,self.fs,self.indices = [],[],[]

    def append(self,pts,faces,mat):
        if mat not in self.mats:
            self.mats.append(mat)
        k = len(self.vs)
        self.vs.extend(pts)
        self.fs.extend(tuple(k+i for i in face) for face in faces)
        self.indices.extend([self.mats.index(mat)]*len(faces))

    def panel(self,p,a,b,c,mat):
        self.append([p+a*i+b*j+c*k for k in (-1,1) for j in (-1,1) for i in (-1,1)],
                    [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat)

    def flush(self,name,smooth=False):
        return mesh(name,self.vs,self.fs,self.mats,smooth,self.indices)

group('10  •  Dronning Eufemias gate')
slab(0,19.86,-.61,100,18.78,1.41,'Slate paver')
slab(0,19.93,.098,100,18.96,.12,'Museum limestone')
for material_name,tone in [('Champagne','bc9a72'),('Mill aluminium','d7d9d9'),
                           ('Umber','644b41'),('Sand white','ded8cc'),
                           ('Ocean','48616a'),('Ceramic','32383b')]:
    surface(material_name,tone,.42,.13)
surface('Office blue','344c5b',.24,.47,('1e293a',(1.2,.88,.56),.002))
surface('Office green','405557',.25,.33)
surface('Office dusk','604537',.31,.21,glow=.067)
surface('Office worklight','ffbe4f',.26,.15,glow=1.27)
surface('Office curtains','995b38',.43,.24,glow=.27)
surface('Office warmth','cc8743',.31,.13,glow=.52)
surface('Office shade','252d38',.28,.53)

def office(x,d,w,l,h,turn,floors,bays,finish,style,built=True):
    u,v = xyz(cos(turn),sin(turn),0), xyz(-sin(turn),cos(turn),0)
    anchor = xyz(x,d,.152)
    storey = h/floors
    body = GeometryBatch()
    def panel(a,b,z,dx,dy,dz,mat):
        body.panel(anchor+u*a+v*b+up*z,u*(.5*dx),v*(.5*dy),up*(.5*dz),mat)

    if built:
        box(anchor+up*h*.5,(w,l,h),'Office shade',.013,turn-yaw)
        box(anchor+up*h,(w+.14,l+.14,.072),finish,.009,turn-yaw)
        box(anchor+up*(h+.042),(w-.086,l-.086,.034),'Titanium',.004,turn-yaw)
    if style in ('marble','wood','stack'):
        roof = rand(.2,.48)
        panel(-w*.166,.1,h+.106,w*roof,l*roof,.115,'Slate')
        for j in range(5):
            panel(-w*.166,l*(.148-.053*j),h+.166,w*.19,.027,.014,'Titanium')
    if style=='glass':
        for j in range(5):
            panel(w*.17,l*(.23-.088*j),h+.077,w*.263,l*.058,.04,'Blue steel')
    for side in (-1,1):
        panel(0,side*l/2,h+.089,w+.12,.033,.111,finish)
        panel(side*w/2,0,h+.089,.03,l+.11,.111,finish)
    for side in range(4):
        length,depth = (w,l) if side%2==0 else (l,w)
        count = max(3,round(bays*length/w))
        bw = length/count
        def facade(t,q,z,width,thick,height,mat):
            a,b = t-length*.5, -depth*.5-q
            if side>=2:
                a,b = -a,-b
            if side%2:
                panel(-b,a,z,thick,width,height,mat)
            else:
                panel(a,b,z,width,thick,height,mat)
        pier = bw*(.31 if style in ('marble','stack') else .175)
        recess = .085 if style in ('marble','stack','wood') else .044
        for i in range(count+1):
            depth_fin = recess*(1.65 if style=='wood' and i%3==1 else 1)
            facade(bw*i,depth_fin*.5,h*.5,pier,depth_fin,h,finish)
            if style=='wood':
                facade(bw*i+.066,depth_fin*.5,h*.5,.026,depth_fin,h,finish)
        for j in range(floors):
            tall = j==0
            line = .045 if style in ('wood','glass') else .078
            if style=='stack' and j%3==0:
                line = .13
            facade(length*.5,recess*.52,j*storey+.026,length+.063,recess*.99,line,finish)
            if style=='glass' and j%2==0:
                facade(length*.5,.012,j*storey+.076,length,.023,.059,'Ceramic')
            for i in range(count):
                m = choose(['Office blue','Office shade','Office green','Office shade',
                            'Office blue','Office shade','Office dusk'])
                if (i+j)%2==0 and style=='marble':
                    m='Office blue'
                lit = .39 if tall else (.17 if style in ('glass','wood') else .09)
                if rand(0,1)<lit:
                    m = choose(['Office warmth','Office worklight','Office warmth'])
                if style=='stack' and (i+2*(j//3))%6 in (1,2):
                    m = finish
                facade((i+.5)*bw,.005,storey*(j+.5),bw-pier,.014,storey-.025,m)
                if style in ('wood','glass'):
                    facade((i+.5)*bw,.012,storey*(j+.5),.024,.042,storey-.023,finish)
        if style=='stack':
            for j in range(1,floors-1,3):
                a = (1+(j//3)%2)*bw
                facade(a,.177,storey*j,2.12*bw,.363,.084,finish)
                facade(a,.329,storey*j+.16,2.12*bw,.017,.232,'Office green')
    if built:
        body.flush('Barcode • '+style)

# Offset spines of white concrete, tinted glazing and recessed timber fins. The library stands on two
# of these plots. Their blocks are only drawn from the dice, so that the neighbours keep their windows.
library = {(-14.98,14.46),(-10.31,14.58)}
for specs in [
    (-18.42,17.85,3.6,3.43,4.6,-.36,10,9,'Sand white','stack'),
    (-15.0,20.27,2.25,2.44,5.04,-.41,11,7,'Umber','wood'),
    (-11.53,21.33,3.06,2.82,3.72,-.27,8,8,'Ocean','glass'),
    (-8.02,21.84,2.53,2.32,5.04,-.39,10,9,'Mill aluminium','marble'),
    (-5.51,21.3,1.53,2.18,3.74,-.47,8,5,'Umber','stack'),
    (-2.6,21.69,2.59,2.12,4.81,-.39,10,8,'Champagne','wood'),
    (.44,21.71,2.25,2.64,3.97,-.46,9,7,'Sand white','marble'),
    (3.95,21.68,3.18,2.92,3.33,-.44,8,9,'Ceramic','stack'),
    (7.27,20.96,2.71,2.43,3.62,-.31,9,7,'Mill aluminium','glass'),
    (10.47,21.51,2.64,3.28,3.13,-.18,8,8,'Champagne','marble'),
    (14.64,21.7,3.56,3.14,4.57,-.36,10,9,'Ocean','stack'),
    (18.23,20.8,2.17,3.18,4.29,-.47,9,5,'Ceramic','glass'),
    (-14.98,14.46,4.17,3.52,2.96,-.34,8,10,'Sand white','glass'),
    (-10.31,14.58,3.94,3.45,3.81,-.23,9,9,'Umber','wood'),
    (-5.11,16.87,2.87,2.71,4.32,-.4,10,8,'Ceramic','glass'),
    (-.46,16.76,2.36,2.53,4.04,-.48,9,7,'Titanium','glass'),
    (4.52,16.32,3.26,2.91,3.84,-.33,8,8,'Champagne','marble'),
    (10.38,16.27,3.43,2.79,3.54,-.34,8,9,'Ocean','glass'),
    (14.88,16.08,3.73,3.13,2.82,-.31,7,8,'Sand white','stack'),
    (18.56,14.96,2.41,2.92,3.62,-.28,7,6,'Umber','wood'),
]:
    office(*specs,built=specs[:2] not in library)

# Continue the street into the wide picture without changing the placement
# of the trees along the quay.
street_state = rng.getstate()
office(-21.41,21.28,3.16,2.92,3.72,-.27,8,8,'Ocean','glass')
office(-19.93,13.73,3.85,2.58,2.68,-.28,6,9,'Umber','wood')
office(21.59,20.59,3.33,2.84,4.63,-.38,10,9,'Mill aluminium','marble')
office(21.89,15.28,3.18,2.72,2.84,-.28,6,8,'Ocean','glass')
office(25.25,20.28,3.06,2.87,3.84,-.32,8,8,'Champagne','wood')
office(25.33,15.11,2.98,2.85,3.21,-.28,7,7,'Umber','wood')
office(-24.02,14.27,3.18,3.02,3.82,-.28,8,6,'Ceramic','stack')
office(29.47,21.78,3.53,3.12,4.07,-.25,9,8,'Sand white','stack')
office(30.35,15.16,4.68,3.35,2.91,-.17,6,10,'Ceramic','glass')
rng.setstate(street_state)

# Sixty-two cottages on the old ridge drew from the same dice as the trees along the quay. Go through
# the motions, and the planting stays as it was.
for _ in range(62):
    choose(range(9))
    for _ in range(5): rand(0,1)
    for n in (4,3,3,2,2): choose(range(n))

# The red touring kayak is a scale cue against the white stone.
group('10  •  Harbour paddle')
surface('Touring red','d92b1c',.32,.08)
surface('Graphite rim','25282c',.3,.4)
surface('Paddle yellow','ffc220',.32,.14)
surface('Buoyancy vest','ffac07',.53)
surface('Storm jacket','182032')
surface('Sunlit face','a66548')
surface('Wake','90b5c6',.196,.19,glow=.035)
kayak = xyz(-2.05,-14.68,waterline)
forward = xyz(-.795,.609,0).normalized()
near_side = up.cross(forward)
boat_angle = atan2(forward.y,forward.x)
def at(x,y,z):
    return kayak+forward*x+near_side*y+up*z

def oval(x,y,z,w,l,h,mat):
    ob = ball(at(x,y,z),(w,l,h),mat)
    ob.rotation_euler.z = boat_angle
    return ob

def boat(i,j):
    t,a = i/18-1,j*pi/8
    taper = max(.001,1-t*t)**.857
    return at(2.075*t,.263*sin(a)*taper,.012+.135*abs(t)**4+.145*cos(a)*taper)
hull = grid_mesh('Touring kayak',36,16,boat,['Touring red','Graphite rim'])
for face in hull.data.polygons:
    if 5<=face.index%16<=10:
        face.material_index = 1
for side in (1,-1):
    for i in range(23):
        def rim(t):
            return at(t*2.048,side*.257*(1-t*t),.031+.135*t**4)
        rod(rim(i/11.5-1),rim((i+1)/11.5-1),.015,'Graphite rim',n=6)
oval(-.138,0,.138,.467,.197,.075,'Graphite rim')
oval(.84,0,.142,.144,.125,.043,'Graphite rim')
for t in (-1.09,1.09,1.25):
    rod(at(t,-.153,.121),at(t,.153,.127),.011,'Storm jacket',n=6)
# Seated paddler, bent elbows, a slanted double paddle and its shadow.
oval(-.139,0,.248,.22,.164,.123,'Storm jacket')
oval(-.142,0,.423,.158,.167,.231,'Storm jacket').rotation_euler.y = .13
oval(-.137,0,.418,.182,.197,.237,'Buoyancy vest').rotation_euler.y = .13
oval(-.104,0,.725,.109,.102,.142,'Sunlit face')
oval(-.126,0,.809,.126,.119,.091,'Storm jacket')
oval(-.016,0,.816,.104,.113,.018,'Storm jacket')
for side in (-1,1):
    rod(at(-.27,side*.084,.349),at(-.169,side*.107,.606),.022,'Graphite rim',n=7)
dip = at(.925,1.27,-.091)
sky_end = at(-.286,-1.21,1.143)
rod(dip,sky_end,.019,'Graphite rim',n=9)
for side in (-1,1):
    shoulder = at(-.121,side*.142,.548)
    elbow = at(-.211+.164*side,side*.326,.462-.065*side)
    hand = dip.lerp(sky_end,.478-.164*side)
    rod(shoulder,elbow,.071,'Storm jacket',.061,n=10)
    rod(elbow,hand,.061,'Storm jacket',.043,n=10)
    ball(elbow,(.061,)*3,'Storm jacket')
    ball(hand,(.053,)*3,'Sunlit face')
    paddle = ball(dip.lerp(sky_end,.5-side*.424),(.083,.037,.216),'Paddle yellow')
    paddle.rotation_euler = (sky_end-dip).to_track_quat('Z','Y').to_euler()

# Displace the actual fjord surface. The narrow V and diverging ripples
# catch reflections and stay registered with the water mask on the phone.
verts = np.empty(len(inlet.data.vertices)*3,dtype=np.float32)
inlet.data.vertices.foreach_get('co',verts)
water_xyz = verts.reshape((-1,3))
x,y = water_xyz[:,0]-kayak.x, water_xyz[:,1]-kayak.y
aft = -forward.x*x-forward.y*y
band = (aft>-2) & (aft<19)
t = aft[band]
side = np.abs(near_side.x*x[band]+near_side.y*y[band])
trail = side-(.26+.296*t)
envelope = np.maximum(0,1-(t+2)/21)*np.minimum(1,(t+2)/2)
waves = .044*np.cos(15*trail)*np.exp(-trail**2*5)
waves += .018*np.cos(13*(trail+.37))*np.exp(-(trail+.31)**2*2.7)
water_xyz[band,2] += envelope*waves/inlet.scale.z
inlet.data.vertices.foreach_set('co',verts)
inlet.data.update()
del water_xyz,verts,x,y,aft,band,t,side,trail,envelope,waves
for side in (-1,1):
    for j in range(7):
        # Broken crests of the converging ripples just behind the stern.
        def spray(i,k):
            q = i/14
            t = .83+j*.843+q*.71
            offset = .224+.302*t+.019*sin(5*t+.57*j)
            offset += (.055+.17*(j%2))*(1-q) + .067*k*sin(q*pi)
            return at(-t,side*offset,.029+.011*cos(t*8+j)+.007*k)
        foam = grid_mesh('Paddle trail',14,1,spray,'Wake')
        foam.visible_shadow = foam.visible_glossy = False
for j in range(2):
    def ring(i,k):
        t = i*pi/14
        r = .159+.148*j+.031*k+.029*sin(5*t)
        return at(.79+r*cos(t),1.09+r*sin(t),.022+.017*cos(5*t))
    grid_mesh('Paddle ripples',28,1,ring,'Wake')

# On either side of the opera island the urban quay slips into view.
group('10  •  Waterfront walk')
for a,b in ((-19,-10.14),(14.72,19),(-29.8,-19),(19,29.8),(-49.8,-29.8),(29.8,49.8)):
    city_quay(a,10.46,b,10.46,.173,1.18,.28,'stone')
    for l,r in [(-49.8,-32.4),(-20.5,20.74),(31.83,49.8)]:
        if max(a,l)<min(b,r):
            city_rail(max(a,l),10.37,min(b,r),10.37,.172,.324,'iron')
    for j in range(round((b-a)/1.36)):
        x = a+.61+1.31*j
        city_tree(x,11.28,.153,h=rand(1.33,2.14),spread=1.35,well=True)
        if j%2==1:
            city_lamp(x-.21,10.73,.173,.872,'modern',1.45 if abs(x-2.65)<31 else 0)
    for j in range(round((b-a)/1.79)):
        x = a+.75+j*1.77
        slab(x,10.91,.293,.78,.196,.074,'Warm oak')
        for u in (-.26,.26):
            slab(x+u,10.91,.213,.059,.174,.113,'Titanium')
leaves.flush('Bjørvika street trees')['breeze'] = .24

# Low mooring steps on the east side of the quay.
for j in range(7):
    slab(14.68+.128*j,-3.73,-.501-.051*j,.159,13.18,.943-.081*j,'Interlock')
for j in range(5):
    p = xyz(14.2,-11.22+j*3.43,.016)
    rod(p,p+up*.282,.063,'Titanium')
    rod(p+up*.259,p+up*.368,.07,'Footlight')
    lamp('Pier cap',p+up*.34,1.7,.08,'ffae44')

# Timber sauna rafts tied to a slender gangway, a local harbour detail
# for the wider frame. The floating dock sits just above the fjord.
group('10  •  Badstue')
surface('Sauna boards','9b562a',.61,texture=('59381f',(12,11,.57),.006))
surface('Black spruce','453a32',.46,texture=('262021',(10,13,.68),.008))
surface('Float','1d2429',.33)
surface('Lifering','e14821',.36)
raft = xyz(-14.74,2.81,waterline+.187)
turn = -.27
walk = xyz(cos(turn),sin(turn),0)
across = up.cross(walk)
def dock(u,v,z):
    return raft+u*walk+v*across+up*z

def floating(u,v,z,w,l,h,m,b=.005):
    box(dock(u,v,z),(w,l,h),m,b,turn-yaw)

floating(0,0,-.129,5.76,2.82,.195,'Float',.021)
for j in range(44):
    floating(-2.819+j*.131,0,-.029,.128,2.88,.072,'Sauna boards')
floating(0,-1.429,-.072,5.83,.074,.176,'Honey oak')
for i in (-2.67,-1.5,.62,2.18,2.67):
    floating(i,-1.491,-.091,.119,.084,.266,'Float')

for x,w,h,mat in [(-1.19,2.72,1.28,'Black spruce'),(1.31,1.74,1.06,'Sauna boards')]:
    for i in (-1,1):
        floating(x+i*w*.489,.264,h*.5,.095,1.79,h,mat)
    floating(x,1.138,h*.5,w,.104,h,mat)
    for j in range(14):
        floating(x+w*((j+.5)/14-.5),1.038,h*.5,w*.059,.122,h,'Oak rib')
    for j in range(3):
        floating(x,.67-j*.141,.51-j*.178,w*.96,.48,.161,'Oak rib')
        floating(x,.415-j*.141,.523-j*.178,w*.94,.018,.027,'Cove lamp')
    for j in range(18):
        if j>1 and j<13: continue
        floating(x+w*((j+.5)/18-.5),-.649,h*.5,w*.049,.102,h,mat)
    for j in (2,6,10,13):
        floating(x+w*(j/18-.5),-.656,h*.5,.047,.082,h,'Black spruce')
    floating(x,-.64,.094,w,.09,.184,mat)
    a,b = dock(x-w*.398,-.671,.171),dock(x+w*.228,-.671,.171)
    roof_h = h+.017
    mesh('Sauna window',[a,b,b+up*(roof_h-.17),a+up*(roof_h-.17)],[(0,1,2,3)],glazing)
    lamp('Sauna glow',dock(x,.144,h*.668),18,.29,'ffad40')
    ridge_h = h+w*.173
    for side in (-1,1):
        lip = dock(x+side*w*.539,-.776,h)
        peak = dock(x,-.776,ridge_h)
        tail = across*2.068
        plate('Sauna roof',[lip,peak,peak+tail,lip+tail],.067,'Black spruce')
        for j in range(13):
            p = lip+across*.165*j
            beam(p,p+(peak-lip),.013,'Titanium',r=.001)
    mesh('Sauna gable',[dock(x-w*.5,-.649,h),dock(x+w*.5,-.649,h),dock(x,-.649,ridge_h)],
         [(0,1,2)],mat)
    p = dock(x+w*.26,.661,h)
    rod(p,p+up*.785,.084,'Titanium',n=14)
    rod(p+up*.72,p+up*.806,.114,'Black spruce',n=14)
for x in (-.42,-.134):
    beam(dock(x,-1.56,-.328),dock(x,-1.56,.34),.031,'Aluminium')
    beam(dock(x,-1.56,.34),dock(x,-1.161,.34),.031,'Aluminium')
    beam(dock(x,-1.161,.34),dock(x,-1.161,.017),.031,'Aluminium')
for j in range(3):
    beam(dock(-.42,-1.56,-.111*j),dock(-.134,-1.56,-.111*j),.038,'Aluminium')
ring_center = dock(2.01,-.813,.591)
for i in range(16):
    def rim_point(k):
        return ring_center+walk*(.193*cos(k*pi/8))+up*(.193*sin(k*pi/8))
    rod(rim_point(i),rim_point(i+1),.034,'Pearl marble' if i%4==1 else 'Lifering',n=7)
start,end = dock(2.57,1.28,.04),xyz(-11.69,10.58,.174)
left,right = walk*.348,-walk*.348
plate('Gangway',[start+right,start+left,end+left,end+right],.123,'Sauna boards')
for edge in (left,right):
    beam(start+edge+up*.331,end+edge+up*.331,.027,'Aluminium')
    for j in range(12):
        p = start.lerp(end,j/11)+edge
        beam(p,p+up*.331,.026,'Titanium')

# A handful of visitors gives the public roof and its granite steps
# a human scale. Place their shoes directly on the promenade stones.
group('10  •  On the marble steps')
def visitor_on_quay(x,inset,angle,h,coat,scarf,skin,stride=0):
    origin = xyz(x,edge_d(x)+inset,.008)
    front = xyz(cos(angle),sin(angle),0)
    side = up.cross(front)
    def point(u,v,z):
        return origin + (front*u+side*v+up*z)*h
    def oval(u,v,z,w,d,r,paint):
        ob = ball(point(u,v,z),(w*h,d*h,r*h),paint)
        ob.rotation_euler.z = angle-yaw
    def limb(p,q,r,s,m):
        rod(point(*p),point(*q),h*r,m,h*s,n=7)
    for sign in (-1,1):
        foot = stride*sign
        knee = (.043+foot*.62,sign*.054,.256)
        limb((0,sign*.052,.513),knee,.051,.044,'384353')
        limb(knee,(foot,sign*.066,.043),.043,.028,'384353')
        oval(foot+.029,sign*.066,.029,.072,.041,.028,'251f1a')
        elbow = (-.038-foot*.49,sign*.138,.628)
        limb((0,sign*.117,.769),elbow,.049,.042,coat)
        limb(elbow,(.058-foot*.69,sign*.13,.479),.042,.026,coat)
        oval(.058-foot*.69,sign*.13,.466,.024,.026,.041,skin)
    oval(.002,0,.638,.091,.127,.204,coat)
    oval(.005,0,.481,.095,.119,.077,coat)
    oval(.015,0,.827,.098,.094,.049,scarf)
    limb((.019,.052,.827),(.097,.038,.692),.032,.029,scarf)
    oval(.02,0,.913,.071,.063,.089,skin)
    oval(-.006,0,.932,.064,.068,.074,'472e1d')
    oval(.006,0,.967,.083,.071,.053,coat)


visitor_on_quay(-6.16,2.41,1.39,.807,'303c4d','d19151','cc8b65',.076)
visitor_on_quay(-5.67,2.28,1.68,.748,'a95433','fbefc9','d69c73',-.057)
visitor_on_quay(.37,1.68,-.38,.813,'264657','782e23','8e5037',.146)
visitor_on_quay(7.27,1.91,-1.48,.81,'41495a','b28340','ad6845')
visitor_on_quay(7.86,1.97,-2.21,.758,'b27e49','344658','d69879')

# The eastern gallery stands on its own island. Its bent aluminium screen
# rises over the low glazed hall, distinct from the rectangular offices.
group('10  •  Munch brygge')
surface('Gallery screen','81939e',.52,.34,('647684',(7,3,.79),.004))
slab(26.285,6.29,-.48,11.09,8.54,1.24,'Interlock')
slab(26.285,6.29,.115,11.09,8.54,.091,'Museum limestone')
for a,b in [((20.74,10.46),(20.74,2.02)),((20.74,2.02),(31.83,2.02)),
            ((31.83,2.02),(31.83,10.46))]:
    city_quay(*a,*b,.171,1.223,.35,'stone',rail=.332)
for i in range(6):
    city_lamp(21.24+i*1.994,2.443,.166,.989,'modern',2.7)
for x in (21.66,30.72):
    for d in (4.05,6.32,8.59):
        city_tree(x,d,.161,1.961,1.49,well=True)
leaves.flush('Gallery lindens')['breeze'] = .22


def exhibition_hall(x,d):
    office(x,d,6.97,4.63,1.337,-.108,2,15,'Mill aluminium','glass')
    u,v = xyz(cos(-.108),sin(-.108),0),xyz(-sin(-.108),cos(-.108),0)
    origin = xyz(x+.57,d,.15)
    def corner(a,b,z):
        shift = max(0,z-4.81)*.487
        return origin+u*(a-shift)+v*b+up*z
    # Light glints along the folded edges of the metal fins. Thin bands
    # of glazing separate them at the restaurant and the upper galleries.
    corners = [(-1.823,-2.032),(1.823,-2.032),(1.823,2.032),(-1.823,2.032)]
    screen = GeometryBatch()
    for a,b in zip(corners,corners[1:]+corners[:1]):
        a0,b0 = corner(*a,0),corner(*b,0)
        across = b0-a0
        front = across.cross(up).normalized()
        for low,high,n in [(1.37,4.81,7),(4.81,7.39,5)]:
            skin = [corner(*a,low),corner(*b,low),corner(*b,high),corner(*a,high)]
            screen.append(skin,[(0,1,2,3)],'Office green')
            for j in range(n):
                z0 = low+(high-low)*j/n
                z1 = low+(high-low)*(j+1)/n
                p = corner(*a,z0)+front*.019
                q = corner(*a,z1)+front*.019
                screen.panel(p+across*.5,across*.515,-front*.065,up*.021,'Titanium')
                glass = (j in (0,n-1) and high>5) or (j==4 and high<5)
                for i in range(26):
                    c = p+across*((i+.5)/26)
                    if glass:
                        if (i+3*j)%15 in (3,4,11):
                            points = [c+front*.014+across*t+(q-p)*s for t,s in
                                      [(-.018,.061),(.018,.061),(.018,.912),(-.018,.912)]]
                            screen.append(points,[(0,1,2,3)],'Office curtains')
                        screen.panel(c+front*.036+(q-p)*.5,across*.0019,-front*.032,(q-p)*.5,'Brushed aluminium')
                    else:
                        width = .016 if i%8 else .011
                        mat = 'Gallery screen' if (i+5*j)%11 else 'Brushed aluminium'
                        screen.panel(c+(q-p)*.5+front*.019,across*width+front*.017,
                                     -front*.019,(q-p)*.471,mat)
    screen.flush('Bent screen')
    plate('Roof terrace',[corner(1.029*a,1.029*b,7.44) for a,b in corners],.094,'Titanium')


exhibition_hall(26.33,6.53)

# On the opposite bank granite steps lead down to a timber pontoon.
group('10  •  Ferry landing')
for i in range(9):
    slab(-26.45,10.37-.368*i,-.514-.036*i,11.9,.389,1.36-.071*i,'Interlock')
slab(-26.45,6.785,waterline+.072,11.97,1.19,.192,'Black spruce')
for i in range(7):
    slab(-26.45,6.276+i*.17,waterline+.18,11.99,.159,.039,'Sauna boards')
for i in range(7):
    p = xyz(-32.08+1.855*i,6.16,waterline)
    rod(p-up*.47,p+up*.435,.095,'Black spruce')
    rod(p+up*.403,p+up*.46,.105,'Titanium')
    if i%2==0:
        city_lamp(-32.08+1.855*i,8.424,-.221,1.21,'modern',2.68)


def harbour_ferry(x,d):
    # The hull narrows at both ends below the wheelhouse windows.
    def point(u,v,h):
        return xyz(x+u,d+v,waterline+h)
    def cabin(u,v,z,w,l,h,m):
        slab(x+u,d+v,waterline+z,w,l,h,m,.013)
    outline = [(-3.39,-.46),(-2.67,-.94),(2.67,-.94),(3.39,-.46),
               (3.39,.46),(2.67,.94),(-2.67,.94),(-3.39,.46)]
    for z,h,m,factor in [(.218,.38,'Office blue',1),(.398,.202,'Pearl marble',1.009),
                         (.461,.078,'Float',1.032),(.516,.068,'Pearl marble',1.011)]:
        plate('Harbour ferry',[point(u*factor,v*factor,z) for u,v in outline],h,m)
    cabin(0,0,.786,5.18,1.588,.584,'Office shade')
    cabin(0,0,1.103,5.56,1.81,.107,'Pearl marble')
    cabin(.151,0,1.304,1.51,1.232,.363,'Office blue')
    cabin(.151,0,1.511,1.726,1.449,.089,'Bianco Carrara')
    cabin(.151,0,1.58,.591,.576,.103,'Aluminium')
    for side in (-1,1):
        for i in range(15):
            x0 = -2.424+i*.348
            cabin(x0,.801*side,.774,.297,.057,.42,
                  'Office warmth' if i%5 in (0,3) else 'Office green')
            cabin(x0,.81*side,.976,.31,.035,.056,'Aluminium')
        for i in range(5):
            cabin(.149+.295*(i-2),.63*side,1.302,.264,.037,.237,'Office green')
        for i in (-2,-1,1,2):
            rod(point(i*1.118,side*.939,.184),point(i*1.118,side*.981,.501),.082,'Float')
        cabin(2.039*side,0,1.234,.72,1.187,.174,'Pearl marble')
        cabin(2.039*side,0,1.333,.684,.735,.066,'Lifering')
        q = point(2.859*side,.7,.538)
        rod(q,xyz(x+side*3.713,6.16,waterline+.34),.019,'Harbour brass')
        rod(q,q+up*.27,.058,'Titanium')
        city_rail(x+side*3.02,d-.445,x+side*3.02,d+.445,waterline+.511,.293)
    rod(point(.186,0,1.569),point(.186,0,2.089),.032,'Titanium',.017)
    rod(point(-.094,0,1.814),point(.466,0,1.814),.035,'Pearl marble')
    ball(point(.186,0,2.123),(.046,)*3,'Cove lamp')


harbour_ferry(-26.55,4.89)

# --- Behind Barcode ----------------------------------------------------------------------------------------
# The phone looks over the roofs of Grønland and Tøyen towards Lillomarka, and up Groruddalen to the right
# of the opera. The wide picture gathers what lies farther round: Akershus, City Hall and Holmenkollen on
# the left, Vålerenga, Ekeberg and Sørenga on the right.
import backdrop as bd

town = bd.City('Oslo',1048,near=30.,far=110.,top=.383,level=.12,turn=.24,shrink=.42,cell=(8.8,6.8),
               storey=.5,pitch=.42,street=.62,haze=(.05,.42),start=29.4)
lens = town.lens
bd.air(evening='95a3c4',day='a9c2dc')


def gabled(b,x,y,w,l,z,h,roof,wall,along=False):
    """A pitched roof over a block, its ridge towards the viewer or along the street."""
    if along:
        ends = [[(x+i*w/2,y+j*l/2,z) for j in (-1,1)]+[(x+i*w/2,y,z+h)] for i in (-1,1)]
        slopes = [ends[0][0],ends[1][0],ends[1][2],ends[0][2]],[ends[1][1],ends[0][1],ends[0][2],ends[1][2]]
        walls = [ends[0][1],ends[0][0],ends[0][2]],ends[1]
    else:
        ends = [[(x+i*w/2,y+j*l/2,z) for i in (-1,1)]+[(x,y+j*l/2,z+h)] for j in (-1,1)]
        slopes = [ends[0][0],ends[0][2],ends[1][2],ends[1][0]],[ends[0][1],ends[1][1],ends[1][2],ends[0][2]]
        walls = ends[0],[ends[1][1],ends[1][0],ends[1][2]]
    for q in slopes: b.face(q,roof)
    for q in walls: b.face(q,wall)


def openings(b,x,y,w,rows,mat='smoke'):
    """Round-headed openings on the four sides of a tower of width w. rows are (z, height, number)."""
    for z,h,n in rows:
        for k in range(4):
            for i in range(n):
                bd._pane(b,x,y,k*pi/2,w/2+.012,(i-(n-1)/2)*.4*w,z,.24*w,h,mat)


def rampart(b,plan,z0,z1,wall,top):
    """Raise a wall over a counterclockwise plan and lay a floor on it."""
    for p,q in zip(plan,plan[1:]+plan[:1]):
        b.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],wall)
    b.face([(*p,z1) for p in plan],top)


def plaza(h=9.9,w=1.36,l=2.):
    """Oslo Plaza, slim and all mirror glass. One steep plane cuts the top and ends in a sharp ridge."""
    b,eave = bd.city_parts(),.85*h
    glass = bd.facade('566e7f',.15,.27,pane=(.9,.86),frame='8b9eaa',glass=('1f3647','7c9db2'),lit=.16)
    b.block(.3,0,.5,3.2,3.1,1.,bd.facade('b9b2a6',.3,.5,pane=(.7,.6),lit=.7))
    b.block(0,0,eave/2,w,l,eave,glass)
    b.face([(-w/2,-l/2,eave),(w/2,-l/2,eave),(-w/2,-l/2,h)],glass)
    b.face([(w/2,l/2,eave),(-w/2,l/2,eave),(-w/2,l/2,h)],glass)
    b.face([(-w/2,l/2,eave),(-w/2,-l/2,eave),(-w/2,-l/2,h),(-w/2,l/2,h)],glass)
    b.face([(w/2,-l/2,eave),(w/2,l/2,eave),(-w/2,l/2,h),(-w/2,-l/2,h)],'a9c3d2')
    # The glass lift climbs the outside to the bar under the roof.
    b.block(w/2+.04,-.55,.46*h,.09,.3,.92*eave,'9fbccb')
    b.block(0,-l/2-.012,eave-.13,w*.94,.02,.15,'honey')
    return b


def posthuset(h=8.3):
    """The old post office tower: two slabs of unequal height with a strip of glass between them."""
    b = bd.city_parts()
    pale = bd.facade('b3b9bb',.2,.32,pane=(.72,.5),frame='d6dad9',glass=('2b3a46','8ba4b3'),lit=.3)
    strip = bd.facade('50636f',.16,.32,pane=(.92,.86),frame='8ea0aa',lit=.55)
    b.block(0,0,.5,3.4,2.1,1.,bd.facade('a7a197',.3,.5,pane=(.8,.6),lit=.6))
    b.block(-.03,.08,.46*h,.36,1.1,.92*h,strip)
    for x,y,w,top in ((-.76,0,1.12,h),(.7,.12,1.1,.93*h)):
        b.block(x,y,top/2,w,1.3,top,pale)
        b.block(x,y,top+.17,.84*w,1.08,.34,strip)
        b.block(x,y,top+.38,w+.05,1.36,.07,'dfe2e0')
    return b


def gronland_church(h=6.2):
    """Grønland church, brick in the round-arch style. Four small spires stand about the tall one."""
    b = bd.city_parts()
    brick,trim,roof,cap = '9f4d35','c48f6c','565f69','5c7f76'
    w,z = 1.02,.55*h
    b.block(0,2.2,1.05,1.86,3.4,2.1,brick)
    gabled(b,0,2.2,1.98,3.5,2.1,1.,roof,brick)
    for x in (-1.16,1.16):
        b.block(x,2.3,.7,.5,3.,1.4,brick)
        for i in range(5):
            bd._pane(b,x,2.3,pi/2 if x>0 else -pi/2,.262,(i-2)*.56,.42,.2,.66,'honey')
    b.block(0,0,z/2,w,w,z,brick)
    for q in (.34,.62,.985):
        b.block(0,0,q*z,w*1.1,w*1.1,.09,trim)
    openings(b,0,0,w,((.14*z,.46,1),(.4*z,.17*z,2),(.67*z,.24*z,2)))
    for i in (-1,1):
        for j in (-1,1):
            bd.lathe(b,.42*w*i,.42*w*j,[(z-.05*h,.14*w),(z+.05*h,.14*w),(z+.19*h,.01*w)],cap,6)
    bd.lathe(b,0,0,[(z,.52*w),(z+.05*h,.44*w),(z+.43*h,.02*w)],cap,8,pi/8)
    b.vertical(0,0,z+.42*h,z+.47*h,.02*w,'d9a441',n=4)
    return b


def valerenga_church(h=4.2):
    """Vålerenga church, grey granite with the tower set to one side."""
    b = bd.city_parts()
    stone,roof,cap = '8d8c88','4d565e','638a7c'
    b.block(0,1.3,.75,1.7,3.,1.5,stone)
    gabled(b,0,1.3,1.84,3.1,1.5,1.05,roof,stone)
    for i in (-1,0,1):
        bd._pane(b,0,1.3,0,1.512,.42*i,.5,.24,.95-.2*abs(i),'honey')
    w,z = .92,.56*h
    b.block(-1.1,.1,z/2,w,w,z,stone)
    openings(b,-1.1,.1,w,((.3*z,.3,1),(.66*z,.24*z,2)))
    bd.lathe(b,-1.1,.1,[(z,.72*w),(z+.07*h,.5*w),(z+.41*h,.02*w)],cap,4,pi/4)
    b.vertical(-1.1,.1,z+.4*h,z+.46*h,.02,'d9a441',n=4)
    return b


def city_hall():
    """City Hall, two square brick towers over the great hall."""
    b = bd.city_parts()
    brick = bd.facade('8c4c35',.26,.42,pane=(.36,.5),frame='8c4c35',glass=('2a2226','7d6a66'),lit=.26)
    for x,h in ((-1.62,5.),(1.62,5.35)):
        b.block(x,0,h/2,1.45,1.6,h,brick)
        b.block(x,0,h+.06,1.55,1.7,.12,'b99a84')
        b.block(x,0,h+.27,1.05,1.2,.3,'70412f')
    b.block(0,.1,1.25,1.9,1.4,2.5,bd.facade('985540',.48,1.25,pane=(.5,.76),frame='b98d72',lit=.8))
    b.block(0,-.8,.6,6.2,1.5,1.2,brick)
    b.face([(1.62+.3*cos(i*pi/6),-.82,4.55+.3*sin(i*pi/6)) for i in range(12)],'d9b36a')
    return b


def akershus():
    """Akershus from the bay: old walls on a green hill, the steep castle roofs and the two brick towers."""
    b = bd.city_parts()
    stone,grass,tile,brick = '77736c','62724a','7a4334','8a4b36'
    wall = bd.facade('a8917d',.5,.62,pane=(.26,.42),frame='a8917d',glass=('2a2c30','6d7478'),lit=.4)
    pale = bd.facade('cdb98f',.42,.5,pane=(.4,.54),frame='e6dcc4',lit=.4)
    rampart(b,[(-6.,.4),(-5.,-1.5),(-2.9,-1.1),(-1.5,-2.5),(1.2,-1.9),(2.5,-2.7),(4.6,-1.2),(6.6,-.9),(6.8,3.4),(-6.,3.4)],
            -2.4,.1,stone,grass)
    rampart(b,[(-3.6,-.5),(-2.2,-1.1),(2.7,-.9),(3.4,.4),(3.4,3.2),(-3.6,3.2)],0.,.62,stone,'8b866f')
    for x,y,w,l,h,along in ((-.5,-.2,4.5,1.,1.5,True),(-.3,2.1,4.7,1.,1.3,True),(1.9,.9,1.,2.7,1.42,False),
                            (-2.8,.9,.9,2.5,1.2,False)):
        b.block(x,y,.6+h/2,w,l,h,wall)
        gabled(b,x,y,w*1.03,l*1.12,.6+h,.95,tile,'9b8573',along)
        for k in (-1,0,1):
            b.block(x+(.3*w*k if along else 0),y+(0 if along else .3*l*k),.6+h+.95,.13,.13,.36,brick)
    # Blåtårnet has a low cap of lead, Romerikstårnet a pointed one of copper.
    b.block(.55,.62,2.25,.8,.8,3.5,brick)
    openings(b,.55,.62,.8,((3.1,.5,2),))
    bd.lathe(b,.55,.62,[(4.,.62),(4.1,.58),(4.34,.34),(4.48,.27),(4.7,.27),(4.76,.34),(4.92,.18),(5.4,.02)],'6f7f8a',8,pi/8)
    b.vertical(-1.7,1.,.5,3.8,.4,brick,n=8)
    bd.lathe(b,-1.7,1.,[(3.8,.5),(3.96,.42),(5.3,.02)],'5d8f7c',8)
    # Barracks along the northern wall, and the flag on the bastion.
    for x,y,w,h in ((4.9,1.,2.3,1.1),(5.6,2.6,2.,1.)):
        b.block(x,y,.1+h/2,w,.9,h,pale)
        gabled(b,x,y,w*1.04,1.,.1+h,.6,'6b4238','cdb98f',along=True)
    b.vertical(3.,-1.5,.1,2.7,.03,'e8e4da',n=4)
    for z0,z1,u0,u1,tone in ((2.2,2.66,0,.72,'b8292f'),(2.37,2.49,0,.72,'f2efe8'),(2.2,2.66,.17,.29,'f2efe8'),
                             (2.405,2.455,0,.72,'27396b'),(2.2,2.66,.205,.255,'27396b')):
        y = -1.5-.004*(('b8292f','f2efe8','27396b').index(tone))-.002*(u1 < .5)
        b.face([(3.+u0,y,z0),(3.+u1,y,z0-.03*u1),(3.+u1,y,z1-.03*u1),(3.+u0,y,z1)],tone)
    return b


def havnelageret():
    """The harbour warehouse of 1920, a block of concrete broken up by towers, bays and big roofs."""
    b = bd.city_parts()
    tone,roof = 'a99f8d','5f4640'
    wall = bd.facade(tone,.34,.4,pane=(.5,.6),frame=tone,glass=('1e2a33','66808f'),lit=.22)
    b.block(0,0,1.2,8.,2.8,2.4,wall)
    b.block(0,0,2.44,8.2,3.,.08,'bdb3a0')
    bd.frieze(b,0,0,[(2.48,8.1,2.9),(3.,7.4,1.7),(3.2,6.6,.5)],roof)
    for x in (-3.1,3.1):
        b.block(x,-.95,1.45,1.24,1.2,2.9,wall)
        bd.frieze(b,x,-.95,[(2.9,1.36,1.32),(3.4,.62,.6),(3.66,.05,.05)],roof)
    for x in (-1.24,0,1.24):
        b.block(x,-1.42,1.4,.72,.12,2.8,wall)
        bd.polygon(b,[(x-.4,2.8),(x+.4,2.8),(x,3.2)],-1.5,.5,tone)
    return b


def cruise_ship(l=19.):
    """A white ship at Vippetangen, five decks of lit cabins and a red funnel. The bow points to +x."""
    b = bd.city_parts()
    w,h = .125*l,.062*l
    plan = ((-.5,-.44),(-.42,-.5),(.24,-.5),(.4,-.28),(.5,0),(.4,.28),(.24,.5),(-.42,.5),(-.5,.44))
    for z0,z1,a,c,tone in ((-.3,.12*h,.955,.96,'9c2f2a'),(.12*h,.62*h,.96,.985,'f0eee9'),(.62*h,.74*h,.985,.99,'27508a'),
                           (.74*h,1.06*h,.99,1.,'f0eee9')):
        bd.rings(b,[[(x*l*k,y*w*(.9+.1*k),z) for x,y in plan] for z,k in ((z0,a),(z1,c))],tone)
    cabins = bd.facade('f2f0ea',.42,.42,pane=(.66,.56),frame='ffffff',glass=('2d4252','8fb0c4'),lit=.5)
    z = 1.06*h
    for k in range(5):
        a,c = .92-.035*k,.38-.045*k
        n = .92-.05*k
        x0,x1 = (-.5+.05*k)*l*.94,c*l
        b.block((x0+x1)/2,0,z+.21,x1-x0,n*w,.42,cabins)
        b.block((x0+x1)/2+.02*l,0,z+.43,x1-x0+.03*l,n*w+.12,.04,'f7f6f2')
        if k == 1:
            for i in range(9):
                x = -.36*l+.066*l*i
                b.tube((x-.36,-n*w/2-.16,z+.2),(x+.36,-n*w/2-.16,z+.2),.15,'dd6a26',.1,n=6)
        z += .44
    b.block(.12*l,0,z+.17,.16*l,.62*w,.34,bd.facade('f2f0ea',.42,.42,pane=(.9,.6),lit=.8))
    funnel = [[(-.2*l+x*.062*l+lean,y*.32*w,z+q) for x,y in ((-1,-.7),(1,-.7),(1.2,0),(1,.7),(-1,.7),(-1.2,0))]
              for q,lean in ((0,0),(1.05,-.22),(1.1,-.23),(1.5,-.32))]
    bd.rings(b,funnel[:2],'c23a2e')
    bd.rings(b,funnel[2:],'22344f')
    b.vertical(.2*l,0,z+.3,z+1.5,.06,'e6e4de',.02,n=5)
    bd.lathe(b,.06*l,0,[(z,.12),(z+.2,.3),(z+.44,.32),(z+.62,.2),(z+.68,.02)],'f4f3ef',8)
    return b


def deichman():
    """The main library: narrow frosted panels between strips of glass, and a top floor that leans out."""
    b = bd.city_parts()
    skin = bd.facade('bac6c7',.26,.62,pane=(.44,1.1),frame='bac6c7',glass=('2b414d','7896a2'),lit=.66,glow=.95)
    b.block(-.1,.15,.3,5.2,3.,.6,bd.facade('3c4950',.4,.6,pane=(.94,.9),lit=.9))
    b.block(-.15,0,1.4,5.6,3.5,1.7,skin)
    b.block(.25,-.12,2.52,6.6,3.85,.54,skin)
    for z in (.62,2.24,2.79):
        b.block(.25 if z > 1 else -.15,-.12 if z > 1 else 0,z,6.64 if z > 1 else 5.64,3.89 if z > 1 else 3.54,.05,'aab6b8')
    # The folded roof carries the leaning storey. Three light shafts break through it.
    n,x0,w = 5,-3.05,1.32
    for i in range(n):
        a,c,peak = x0+i*w,x0+(i+1)*w,x0+(i+.4)*w
        for y,back in ((-2.05,False),(1.81,True)):
            q = [(a,y,2.81),(c,y,2.81),(peak,y,2.99)]
            b.face(q[::-1] if back else q,'c3cecf')
        b.face([(a,-2.05,2.81),(peak,-2.05,2.99),(peak,1.81,2.99),(a,1.81,2.81)],'98a5a9')
        b.face([(peak,-2.05,2.99),(c,-2.05,2.81),(c,1.81,2.81),(peak,1.81,2.99)],'b9c4c6')
        if i%2 == 0:
            b.block(peak+.1,.5,3.02,.5,1.1,.2,'cool')
    return b


def sorenga(w,l,floors,step=0,tone='5b4749'):
    """A block of flats at Sørenga: blue-red brick with golden timber in the recessed balconies."""
    b = bd.city_parts()
    wall = bd.facade(tone,.34,.46,pane=(.5,.62),frame='8a6a52',glass=('2a3640','8fa3ae'),lit=.36)
    h = .46*floors
    b.block(0,0,h/2,w,l,h,wall)
    b.block(0,0,h+.03,w+.06,l+.06,.07,'4c4144')
    b.block(.12*w,.1*l,h+.16,.3*w,.4*l,.24,'707477')
    if step:
        b.block(-.5*w-.55,0,.23*(floors-step),1.1,l,.46*(floors-step),wall)
        b.block(-.5*w-.55,0,.46*(floors-step)+.03,1.1,.94*l,.07,'6f7f4e')
    for j in range(1,floors):
        for x in (-.31*w,.02*w,.33*w):
            if (j+round(x*3))%3:
                b.block(x,-l/2-.02,.46*j+.24,.17*w,.05,.38,'b98242')
                b.block(x,-l/2-.12,.46*j+.05,.19*w,.24,.03,'cfc9c0')
                b.block(x,-l/2-.23,.46*j+.13,.19*w,.015,.15,'9fb3bb')
    return b


def rise(x,d):
    """Ekeberg stands to the right of this line."""
    return x-(39.-.1*(d-46.))


def where(x,d):
    return d < 43.5 or rise(x,d) < 0


def district(x,d):
    u = lens.see(x,d,town.base(d))[0]
    chance = town.rng.random()
    if abs(x+29.5) < 9. and d < 42:
        return 'park'                       # the slopes of Akershus
    if 2.4 < u < 5.8 and 48 < d < 66:
        return 'park'                       # Tøyen, with the botanical garden
    if 65 < d < 73:
        return 'copse' if chance < .55 else 'villas'
    if d > 73:
        return 'copse' if chance < (.42 if 3.4 < u < 12 else .26) else 'villas'
    return 'park' if chance < .1 else 'villas' if d > 56 and chance < .4 else 'quarter'


def tower_blocks():
    """The suburbs of Groruddalen: rows of tower blocks that climb both sides of the valley."""
    dice = town.rng
    for d,h,cols in ((77.,2.3,(4.3,5.8,10.4)),(85.,2.3,(3.4,5.,6.4,9.5,11.2)),
                     (93.,2.3,(2.6,4.2,5.6,8.9,10.3,12.)),(101.,2.2,(3.4,4.9,6.4,8.3,9.7,11.4,12.9))):
        for u in cols:
            b = bd.city_parts()
            floors = dice.choice((5,7,8,9,10))
            w,l,t = .3*dice.choice((3,4,4,5)),.66,.25*floors*h/2.4
            b.block(0,0,t/2,w,l,t,bd.facade(dice.choice(('b9b3a6','aaa69c','b39f86','c3beb2')),.3,.25,pane=(1.1,.5),
                                            frame='d2ccc0',lit=.4,haze=town.haze,sky=town.sky))
            b.block(0,0,t+.1,.4*w,.6*l,.2,'8b8f92')
            x = lens.x+(u+dice.uniform(-.2,.2))/lens.scale(d)
            town.put(b,x,d+dice.uniform(-1.4,1.4),dice.choice((.1,.16,-.7)),name='Groruddalen')


def skyline():
    """Everything a local looks for, from left to right."""
    bd.put(havnelageret(),'Havnelageret',-29.3,14.9,.15,-.05)
    bd.put(cruise_ship(),'Cruise ship at Vippetangen',-37.4,21.4,.1,pi-.05,flood=.1)
    for x,w,tone in ((-36.,3.2,'8f5240'),(-39.9,3.5,'b99d72'),(-44.,3.6,'8f5240')):
        shed = bd.city_parts()
        shed.block(0,0,.42,w,2.,.84,bd.facade(tone,.4,.42,pane=(.4,.5),lit=.2))
        gabled(shed,0,0,w+.1,2.1,.84,.45,'5b5f63',tone,along=True)
        bd.put(shed,'Harbour shed',x,14.2,.15,-.04)
    x,d = -28.6,35.
    town.hill(x,d+1.,8.5,2.3,5.5)
    bd.put(akershus(),'Akershus',x,d,2.35,.06,haze=.05,flood=.2)
    town.reserve(x,d+.8,13.4,5.6,.06)
    town.put(city_hall(),*town.spot(-13.2,.4255),.3,name='City Hall',flood=.17)
    town.put(bd.church(5.4,wall='8a5642',trim='c09a7e',roof='565d64',cap='5fa08a',head='tiers',slim=1.,nave=.6),
             *town.spot(-9.75,.4285),-.94,name='Cathedral',flood=.15)
    bd.put(posthuset(),'Posthuset',-10.5,27.,.15,.1,haze=.03)
    bd.put(plaza(10.5),'Oslo Plaza',-7.25,28.2,.15,-.16,haze=.03)
    town.put(gronland_church(),*town.spot(7.55,.436),-.3,name='Grønland church',flood=.11)
    town.hill(34.8,48.,5.,1.1,5.)
    town.put(valerenga_church(4.8),*town.spot(16.7,.419),.45,name='Vålerenga church',flood=.24)
    tower_blocks()
    for x,d,w,l,floors,step,turn,tone in (
            (35.6,13.9,3.2,2.6,6,0,-.08,'5b4749'),(40.,14.2,3.,2.7,7,2,-.08,'66504a'),(45.2,14.,3.4,2.6,5,0,-.08,'5b4749'),
            (34.2,19.4,2.9,2.6,7,2,-.1,'9a958e'),(39.2,19.8,3.2,2.6,8,0,-.1,'5b4749'),(44.4,19.8,3.,2.6,7,2,-.1,'9a958e')):
        bd.put(sorenga(w,l,floors,step,tone),'Sørenga',x,d,.15,turn)
    town.fill(district,walls=('d3b784','e0d2b2','c9b08c','d9d4c6','b07a5c','9c5a48','e6dabd','c7c1b2','cfa878'),
              roofs=('4b5159','5a6067','596269','6b4a40','7a4b3e','50565c','646a6e'),roof=('hip','gable','mansard','hip'),
              floors=(4,4,5,5),frame='e6dcc8',pane=(.46,.6),where=where,apron=.3,lit=.56,glow=.8,lamps=4,
              trees=('47603a','587040','3a5038','64763f','2f4736'),leafy=1.7,slabs=(5,6,7),
              paving='9a958e',lawn='6f8250',crops=('5d6d45','667548'))
    town.stats()


def holmenkollen():
    """The ski jump, a white sweep on slim legs."""
    b = bd.city_parts()
    curve = [(-1.+2.5*t,2.3*(1-t)**1.9) for t in [i/12 for i in range(13)]]
    for (x,z),(u,v) in zip(curve,curve[1:]):
        b.face([(x,-.05,z-.16),(u,-.05,v-.1),(u,-.05,v+.06),(x,-.05,z+.08)],'e9edf0')
        b.face([(x,-.05,z+.08),(u,-.05,v+.06),(u,.25,v+.06),(x,.25,z+.08)],'f6f7f8')
    b.block(-1.05,0,2.42,.42,.34,.3,bd.facade('dfe5e8',.12,.15,pane=(.9,.7),lit=.9))
    for x,z in ((-.82,1.9),(-.5,1.32)):
        b.vertical(x,.05,-.4,z,.045,'c5ccd1',n=5)
    for i in (1,4,7,10):
        b.block(curve[i][0],-.1,curve[i][1]+.12,.1,.06,.1,bd._spark('f4f7ff',5.))
    return b


def lodge():
    """The timber restaurant on Grefsenkollen, lit until late."""
    b = bd.city_parts()
    timber = '6b4630'
    for x,y,w,l,h,along in ((0,0,2.4,.9,.7,True),(-.9,-.3,.8,1.2,.85,False),(1.,-.2,.7,1.,.75,False)):
        b.block(x,y,h/2,w,l,h,timber)
        gabled(b,x,y,w*1.1,l*1.1,h,.5,'3f4a45',timber,along)
    for x in (-1.05,-.75,-.3,0,.3,.85,1.12):
        b.block(x,-.92 if x < -.6 else -.72 if x > .6 else -.47,.42,.2,.04,.34,bd._spark('ffbf6a',2.6))
    return b


def ekeberg_restaurant():
    """The white functionalist restaurant of 1929, its terraces stepping out of the slope."""
    b = bd.city_parts()
    white = 'ebe6da'
    for x,y,z,w,l,h in ((0,0,.1,3.,1.3,.5),(.1,.1,.6,2.6,1.1,.5),(.1,.05,.88,2.8,1.3,.07),(.5,.25,1.12,1.7,.8,.42),
                        (.5,.2,1.36,1.9,1.,.07),(-.95,.3,1.1,.4,.5,.62),(-.35,-.85,.32,2.5,.6,.06)):
        b.block(x,y,z,w,l,h,white)
    for x0,y,z,n,w,h in ((-1.08,-.465,.62,9,.262,.3),(-.24,-.165,1.14,6,.245,.26)):
        for i in range(n):
            b.block(x0+w*i,y,z,w*.8,.03,h,'honey' if (3*i)%4 else 'cool')
    return b


def horizon():
    """Long, level ridges of spruce. The valley of Groruddalen opens to the right of the opera."""
    # Tryvann and Voksenåsen lie farthest off, a ruler's edge with one dip where Maridalen comes in.
    far = bd.hills('Nordmarka',[(-31,1.72),(-26,1.82),(-22,1.88),(-18,1.92),(-14,1.95),(-11.5,1.86),(-9.6,1.62),(-8.2,1.42),
                                (-6.6,1.4),(-5,1.5),(-2,1.56),(1,1.5),(4,1.32),(6.6,1.12),(9.4,1.1),(12.5,1.24),
                                (16,1.36),(20,1.42),(25,1.42),(31,1.36)],
                   d=215.,foot=.3825,haze=.6,sky=.16,seed=5,rugged=.2,woods=('3a504b','465d54'),canopy=.05,detail=.8)
    bd.put(bd.tv_tower(3.4,pod=.45,wide=.9),'Tryvannstårnet',*far.crest(-11.2),haze=.45,paint=True)
    middle = bd.hills('Lillomarka',[(-31,1.2),(-24,1.32),(-19,1.3),(-15.6,1.24),(-13.2,1.1),(-11.4,.8),(-9.6,.42),
                                    (-8.6,.46),(-7.4,.84),(-6.2,1.24),(-5.,1.6),(-4.,1.8),(-2.8,1.84),(-1.,1.74),
                                    (1.4,1.6),(3.4,1.32),(5.4,1.02),(7.4,.78),(9.2,.7),(11.,.82),(13.,1.08),
                                    (15.4,1.28),(18,1.4),(22,1.46),(31,1.42)],
                      d=168.,foot=.3825,haze=.36,sky=.1,seed=14,rugged=.26,woods=('2a4038','37503f'),canopy=.075,detail=.85)
    bd.put(holmenkollen(),'Holmenkollen',*middle.crest(-12.7),haze=.24,paint=True,scale=.92)
    bd.put(lodge(),'Grefsenkollen',*middle.crest(-3.1),haze=.2,paint=True,scale=.5)
    # The ski slope below the lodge, a pale line that is lit after dark.
    run,line,d = bd.city_parts(),[],middle.points[0,0,1]-5.
    for i in range(8):
        t = .04+.07*i
        u,top = lens.see(*middle.slope(-3.4-1.1*t,t))
        line.append([(x,d,z) for x,z in (lens.at(u+w,top,d) for w in (-.05-.07*t,.05+.07*t))])
    for (a,b),(p,q) in zip(line,line[1:]):
        run.face([p,q,b,a],'73865f')
        run.block(b[0]+.1,d-.1,b[2],.07,.03,.07,bd._spark('fff0d0',3.4))
    bd.put(run,'Grefsenkleiva',0,0,0,haze=.3,paint=True)
    bd.hills('Årvollåsen',[(-31,.8),(-25,.92),(-20,.86),(-15,.66),(-11,.34),(-9,.24),(-6.8,.52),(-4.6,.86),(-2,.98),(1,.92),
                           (3.2,.64),(5.,.3),(7.4,.16),(9.6,.24),(12.,.56),(14.6,.84),(18,1.),(24,1.04),(31,.96)],
             d=132.,foot=.3845,haze=.27,sky=.05,seed=23,rugged=.3,woods=('2a4038','3a5142'),canopy=.1,detail=.9,
             lights=(64,-20.,17.))


def spruces(name,spots,tones=('2b4235','34503c','3f5a41'),seed=7):
    """Conifers with three ragged whorls. spots are (x, d, z, height)."""
    dice,trees = np.random.default_rng(seed),bd.city_parts()
    mats = [bd._matter(t,town.haze,town.sky,shade=.55,grain=4.,bump=.07,rough=.95) for t in tones]
    for x,d,z,h in spots:
        turn,mat = dice.uniform(0,2*pi),mats[dice.integers(len(mats))]
        for low,high,r in ((.06,.52,.25),(.32,.76,.19),(.58,1.,.13)):
            foot = [(x+h*r*q*cos(turn+k*2*pi/6),d+h*r*q*sin(turn+k*2*pi/6),z+h*(low+.05*(k%2)))
                    for k,q in enumerate(dice.uniform(.84,1.16,6))]
            trees.add(foot+[(x,d,z+high*h)],[(k,(k+1)%6,6) for k in range(6)],mat)
    ob = trees.draw(name,0,0,0)
    ob.rotation_euler.z = 0
    ob.data.transform(bd._to_world)


def ekeberg():
    """The steep wooded side of Ekeberg, with villas, the restaurant and the tram on its way up."""
    for x,d,r,h,q in ((43.8,56.,4.2,2.9,7.),(51.,56.,6.,4.6,7.5),(61.,56.,7.,4.6,7.5)):
        town.hill(x,d,r,h,q)
    dice = np.random.default_rng(1909)
    line = [(40.6+.7*i,48.6+.3*i) for i in range(18)]
    house = 45.4,53.4
    villas = [(42.6,47.6),(44.4,48.4),(47.6,48.7),(50.,50.),(51.6,48.9),(49.4,54.),(52.6,53.),(54.4,51.)]
    earth = bd.city_parts()
    ground = bd._matter('4d5a3c',town.haze,town.sky,shade=.7,grain=.9)
    n,m = 30,18
    def at(i,j):
        x,d = 36.5+.86*i,42.5+1.15*j
        return x,d,town.ground(x,d)-(.25 if rise(x,d) < .4 else .03)
    for i in range(n):
        for j in range(m):
            if rise(at(i,j)[0],at(i,j)[1]) > -1.2:
                earth.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],ground)
    ob = earth.draw('Ekeberg • slope',0,0,0)
    ob.rotation_euler.z = 0
    ob.data.transform(bd._to_world)
    def open_at(x,d):
        near = [abs(x-a)*.8 < 1. and -1.7 < d-b < .5 for a,b in villas]
        tram = min(abs(x-a)+(0 if -1.15 < d-b < .3 else 9) for a,b in line) < .5
        return any(near) or tram or (abs(x-house[0]) < 1.6 and -1.7 < d-house[1] < .8)
    firs = []
    for _ in range(2300):
        x,d = dice.uniform(37.5,61.),dice.uniform(43.4,61.)
        if rise(x,d) < .35 or open_at(x,d) or abs(x-lens.x) > lens.reach(d):
            continue
        if dice.random() < .56:
            firs.append((x,d,town.ground(x,d)-.05,dice.uniform(.8,1.35)))
        else:
            town.tree(x,d,dice.uniform(.24,.42))
    spruces('Ekeberg • spruces',firs)
    for k,(x,d) in enumerate(villas):
        b,tone = bd.city_parts(),('ece6d8','d9b46a','a4483a','e9e2d0')[k%4]
        w,l,h = .92,.74,.62
        b.block(0,0,h/2-.2,w,l,h+.4,bd.facade(tone,.23,.31,pane=(.44,.56),frame='f7f3ea',lit=.5))
        gabled(b,0,0,w+.12,l+.12,h,.42,('5a4a44','4b5157')[k%2],tone,along=k%3>0)
        town.put(b,x,d,(.1,-.25,.3)[k%3],name='Ekeberg villa')
    x,d = house
    town.put(ekeberg_restaurant(),x,d,-.08,name='Ekeberg restaurant',haze=.08,flood=.16,sink=.1)
    rail = bd.city_parts()
    bed = [(x,d,town.ground(x,d)+.08) for x,d in line]
    for p,q in zip(bed,bed[1:]):
        rail.face([(p[0],p[1]-.24,p[2]),(q[0],q[1]-.24,q[2]),(q[0],q[1]+.3,q[2]),(p[0],p[1]+.3,p[2])],'8f877a')
        rail.face([(p[0],p[1]-.24,p[2]-.5),(q[0],q[1]-.24,q[2]-.5),(q[0],q[1]-.24,q[2]),(p[0],p[1]-.24,p[2])],'77736a')
        rail.vertical(p[0],p[1]+.26,p[2],p[2]+.62,.016,'4b5157',n=4)
    bd.put(rail,'Ekebergbanen',0,0,0,haze=.1)
    tram = bd.city_parts()
    skin = bd.facade('3f86bd',.2,.42,pane=(.8,.5),frame='dfe9ef',lit=.95)
    a,b = bed[4],bed[7]
    for i in range(3):
        t = i/3+.02
        p,q = ([u+(v-u)*k for u,v in zip(a,b)] for k in (t,t+.3))
        dx,dd,dz = (v-u for u,v in zip(p,q))
        for low,high,out,mat in ((.05,.1,.12,'5b6066'),(.1,.36,.14,skin),(.36,.41,.12,'e9ecec')):
            ring = [(x,d-s*out,z+k) for k in (low,high) for x,d,z,s in ((*p,1),(*q,1),(*q,-1),(*p,-1))]
            tram.add(ring,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)
    bd.put(tram,'Tram on Ekebergbanen',0,0,0,haze=.06)


# --- On the fjord -----------------------------------------------------------------------------------------
# Everything keeps clear of the opera: the traffic of the islands on the left, sails and swimmers on the right.
group('12  •  On the fjord')
surface('Foam','b4cad4',.34,glow=.02)
# Low sun shines through the canvas. By day and after dark it is plain cloth.
canvas = bd._Graph(surface('Sailcloth','efe3ca',.8))
canvas.bs.inputs['Emission Color'].default_value = color('f3cf9c')
canvas.set(canvas.bs.inputs['Emission Strength'],canvas.daily(dict(dawn=.2,day=.06,evening=.34,dusk=.05,night=0.)))


def wash(x,d,turn,beam,reach,height,froth=0):
    """Press a spreading wake into the fjord, the way the kayak does, and lay broken crests along it."""
    ahead,start = xyz(cos(turn),sin(turn),0),xyz(x,d,waterline)
    out = up.cross(ahead)
    verts = np.empty(len(inlet.data.vertices)*3,np.float32)
    inlet.data.vertices.foreach_get('co',verts)
    p = verts.reshape(-1,3)
    u,v = p[:,0]-start.x,p[:,1]-start.y
    aft = -ahead.x*u-ahead.y*v
    band = (aft > -beam*2) & (aft < reach)
    t = aft[band]
    trail = np.abs(out.x*u[band]+out.y*v[band])-(beam+.27*t)
    swell = np.maximum(0,1-(t+beam*2)/(reach+beam*2))*np.minimum(1,(t+beam*2)/(beam*2))
    k = 3.4/beam**.7
    p[band,2] += height*swell*(np.cos(k*trail)*np.exp(-(trail*k*.17)**2)
                               +.4*np.cos(k*.86*(trail+.9*beam))*np.exp(-(trail+.9*beam)**2*(k*.12)**2))/inlet.scale.z
    inlet.data.vertices.foreach_set('co',verts)
    inlet.data.update()
    for side in (-1,1):
        for j in range(froth):
            def spray(i,q):
                e = i/14
                s = beam*(.5+j*1.05+.9*e)
                w = beam*(.92+.04*sin(7*e+j)+(.1+.24*(j%2))*(1-e))+.27*s+.17*beam*q*sin(e*pi)
                return start-ahead*s+out*(side*w)+up*(.05+.4*height*cos(3*e+j))
            foam = grid_mesh('Ferry trail',14,1,spray,'Wake')
            foam.visible_shadow = foam.visible_glossy = False
    if froth:
        # Turbulent water straight behind the propellers breaks up into patches.
        for j,(a,b,o) in enumerate(((.95,2.3,0.),(2.2,3.3,.18),(3.2,4.4,-.2),(4.5,5.2,.12),(5.5,6.3,-.1))):
            def churn(i,q):
                e = i/12
                w = beam*(.62-.06*j)*sin(pi*min(1,e+.12*(j==0)))**.6*(1+.2*sin(11*e+3*j))
                return start-ahead*(beam*(a+(b-a)*e))+out*(beam*o+w*(q-1)+.08*beam*sin(8*e+j))+up*(.045+.012*sin(17*e+q))
            foam = grid_mesh('Ferry trail',12,2,churn,'Foam')
            foam.visible_shadow = foam.visible_glossy = False


def flag(b,x,y,z,s=1.):
    """The Norwegian flag on a staff, flying aft."""
    b.vertical(x,y,z,z+.62*s,.014*s,'e8e4da',n=4)
    for lift,z0,z1,u0,u1,tone in ((0,0,1,0,1,'b8292f'),(1,.4,.6,0,1,'f2efe8'),(1,0,1,.27,.47,'f2efe8'),
                                  (2,.46,.54,0,1,'27396b'),(2,0,1,.33,.41,'27396b')):
        for face in (-1,1):
            q = [(x-.46*s*u,y+face*(.004*(lift+1)+.002*(u1 < 1)),z+(.34+.27*v)*s-.06*s*u) for u,v in ((u0,z0),(u1,z0),(u1,z1),(u0,z1))]
            b.face(q[::face],tone)


def person(b,x,y,z,coat,k=1.,trousers='2c3440'):
    b.vertical(x,y,z,z+.2*k,.045*k,trousers,.05*k,n=6)
    b.vertical(x,y,z+.19*k,z+.42*k,.062*k,coat,.05*k,n=6)
    bd.lathe(b,x,y,[(z+.42*k,.02*k),(z+.46*k,.042*k),(z+.52*k,.04*k),(z+.555*k,.012*k)],'c98f6f',6)


def hull(b,l,w,low,high,sheer,tones,belly=.72):
    """A round-bilged hull with its bow at +x. tones are for the bottom, the sides and the rail."""
    plan = [(-.5,.3),(-.43,.42),(-.2,.5),(.08,.49),(.3,.33),(.43,.14),(.5,0)]
    outline = [(x,-y) for x,y in plan]+[(x,y) for x,y in plan[-2::-1]]
    def ring(z,k,stretch=1.):
        return [(x*l*stretch,y*w*k,z+sheer*max(0,2*abs(x)-.3)**2*(z > 0)) for x,y in outline]
    bd.rings(b,[ring(low,belly*.7,.9),ring(.05,belly+.12,.95)],tones[0])
    bd.rings(b,[ring(.05,belly+.12,.95),ring(.62*high,.97,.985),ring(high,1.)],tones[1])
    bd.rings(b,[ring(high,1.04,1.005),ring(high+.05,1.04,1.005)],tones[2])


def sail(b,corners,belly,tone,n=5):
    """Cloth between four corners, filled to one side. A jib repeats its head."""
    a,c,e,f = [np.array(v,float) for v in corners]
    rows = []
    for i in range(n+1):
        for j in range(n+1):
            u,v = i/n,j/n
            p = (a*(1-u)+c*u)*(1-v)+(f*(1-u)+e*u)*v
            rows.append((p[0],p[1]+belly*sin(pi*u)*(1-.55*v)*(.35+.65*sin(pi*min(1,v+.25))),p[2]))
    m = n+1
    quads = [(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(n) for j in range(n)]
    b.add(rows,quads,tone)
    b.add([(x,y+.006,z) for x,y,z in rows],[q[::-1] for q in quads],tone)


def island_ferry(l=5.):
    """The ferry to the islands: green sides, a white saloon, and passengers on the open upper deck."""
    b = bd.city_parts()
    w,white,green = .31*l,'f3f1ea','2f7552'
    plan = ((-.5,-.38),(-.45,-.48),(.2,-.5),(.4,-.32),(.5,0),(.4,.32),(.2,.5),(-.45,.48),(-.5,.38))
    for z0,z1,a,c,tone in ((-.2,.1,.93,.95,'20272b'),(.1,.4,.95,.99,green),(.4,.5,1.,1.01,white),(.5,.55,1.03,1.03,green)):
        bd.rings(b,[[(x*l*k,y*w*k,z) for x,y in plan] for z,k in ((z0,a),(z1,c))],tone)
    b.block(-.06*l,0,.82,.74*l,.84*w,.54,white)
    b.block(-.06*l,0,1.12,.8*l,.96*w,.07,white)
    b.block(-.06*l,0,1.165,.78*l,.92*w,.03,'8b8f8d')
    for i in range(9):
        for s in (-1,1):
            b.block(-.385*l+.081*l*i,s*(.42*w+.006),.86,.3,.02,.27,'honey' if i%4 else 'cool')
    b.block(.316*l,0,.86,.02,.62*w,.27,'honey')
    # Wheelhouse, mast, railing, benches and the people on deck.
    b.block(.2*l,0,1.4,.17*l,.56*w,.44,white)
    b.block(.2*l,0,1.45,.18*l,.575*w,.2,'cool')
    b.block(.195*l,0,1.65,.22*l,.66*w,.06,green)
    b.vertical(.17*l,0,1.66,2.2,.03,white,.018,n=5)
    b.block(.17*l,0,2.02,.03,.36,.03,white)
    b.block(.17*l,0,2.22,.06,.06,.06,bd._spark('fff3da',6.))
    x0,x1,y = -.445*l,.1*l,.45*w
    for h in (1.3,1.44):
        for p,q in (((x0,-y),(x1,-y)),((x0,y),(x1,y)),((x0,-y),(x0,y))):
            b.tube((*p,h),(*q,h),.013,white,n=4)
    for i in range(9):
        for s in (-1,1):
            b.vertical(x0+(x1-x0)*i/8,s*y,1.16,1.45,.014,white,n=4)
    for i in range(4):
        b.block(-.36*l+.11*l*i,0,1.27,.1,.6*w,.05,'a8703f')
    for i,(px,py,coat) in enumerate(((-.4,-.24,'b8442f'),(-.33,-.3,'2f5b7a'),(-.24,.1,'d9a93c'),(-.18,-.28,'5d6b4a'),
                                     (-.07,-.3,'d8d2c4'),(-.02,-.26,'a63f5a'),(.06,.12,'35424e'))):
        person(b,px*l,py*w*1.1,1.16,coat,.92)
    for x in (-.3,.02):
        ring = [(x*l+.1*cos(i*pi/4),-y-.03,1.36+.1*sin(i*pi/4)) for i in range(8)]
        for p,q in zip(ring,ring[1:]+ring[:1]):
            b.tube(p,q,.024,'e0592a',n=4)
    flag(b,-.485*l,0,.55,1.15)
    return b


def ketch(l=5.6):
    """A wooden gaff ketch under full sail."""
    b = bd.city_parts()
    wood,spar,cloth = '6d4023','b98246','Sailcloth'
    hull(b,l,.27*l,-.3,.46,.26,('3b4a3f',wood,'d9c08a'))
    b.block(-.04*l,0,.5,.8*l,.19*l,.04,'c09560')
    for x,w,h in ((-.27,.13,.2),(.02,.17,.17),(.2,.1,.13)):
        b.block(x*l,0,.52+h/2,w*l,.1*l,h,'8a5630')
        b.block(x*l,0,.53+h,w*l+.05,.1*l+.05,.03,'d8c79f')
    b.tube((.47*l,0,.72),(.68*l,0,.92),.035,spar,.02,n=6)
    for x,top,boom,gaff,foot in ((.13*l,4.5,.31*l,.23*l,.92),(-.29*l,3.5,.21*l,.15*l,.98)):
        b.vertical(x,0,.4,top,.05,spar,.025,n=6)
        peak = x-gaff,top-.12
        throat = x-.05,top-.95
        b.tube((x-.04,-.02,foot),(x-boom,-.06,foot+.05),.03,spar,n=5)
        b.tube((throat[0],0,throat[1]),(peak[0],-.05,peak[1]),.026,spar,n=5)
        sail(b,((x-.07,-.02,foot+.05),(x-boom+.03,-.05,foot+.1),(peak[0]+.03,-.05,peak[1]-.04),(throat[0]-.01,-.02,throat[1]-.04)),
             -.26,cloth)
        for s in (-1,1):
            for k in (-.12,.1):
                b.tube((x+k,s*.12*l,.52),(x,0,top-.75),.009,'3a332c',n=3)
    for foot,tack,head in (((.17*l,-.04,.95),(.43*l,0,.82),(.145*l,0,3.5)),((.3*l,-.04,1.06),(.665*l,0,.95),(.16*l,0,4.15))):
        sail(b,(foot,tack,head,head),-.16,cloth)
    b.tube((-.29*l,0,3.42),(.13*l,0,4.35),.008,'3a332c',n=3)
    b.block(.13*l,0,4.55,.07,.07,.09,bd._spark('fff1d6',6.))
    b.block(-.44*l,0,.92,.1,.1,.13,bd._spark('ffc27a',4.))
    for x,y,coat in ((-.41,.03,'d9a93c'),(-.36,-.05,'2f5b7a'),(.09,-.05,'b8442f')):
        person(b,x*l,y*l,.5,coat,.95)
    flag(b,-.49*l,0,.62,1.05)
    return b


def sloop(l=3.,tone='f2f0ea',stripe='27508a',cloth='f6f3ea'):
    """A small sailing boat with its crew on the windward rail."""
    b = bd.city_parts()
    hull(b,l,.31*l,-.1,.2,.05,(stripe,tone,'b98a52'))
    b.block(-.03*l,0,.235,.72*l,.2*l,.03,'c9a06d')
    b.block(.1*l,0,.29,.24*l,.17*l,.12,tone)
    top = 1.36*l
    b.vertical(.1*l,0,.2,top,.018,'e4e1d8',.01,n=5)
    b.tube((.09*l,0,.4),(-.4*l,-.05*l,.42),.013,'e4e1d8',n=4)
    sail(b,((.085*l,0,.45),(-.39*l,-.05*l,.47),(.07*l,0,top-.05),(.085*l,0,top-.03)),-.07*l,cloth,4)
    head = (.11*l,0,1.12*l)
    sail(b,((.14*l,-.05*l,.4),(.48*l,0,.27),head,head),-.05*l,cloth,4)
    b.block(.1*l,0,top+.03,.05,.05,.06,bd._spark('fff1d6',6.))
    person(b,-.2*l,.09*l,.2,'c8452f',.62)
    person(b,-.31*l,.02*l,.2,'2f5b7a',.62)
    return b


def swan(k=1.,grey=False):
    b = bd.city_parts()
    tone = 'a89f95' if grey else 'fbf8f0'
    bd.lathe(b,0,0,[(-.05,.2),(.05,.3),(.14,.27),(.21,.13)],tone,10,stretch=.52)
    for s in (-1,1):
        b.tube((.13,.09*s,.13),(-.33,.05*s,.25),.085,tone,.012,n=6)
    neck = [(.2,0,.12),(.3,0,.24),(.25,0,.37),(.235,0,.48),(.29,0,.56)]
    for u,v in zip(neck,neck[1:]):
        b.tube(u,v,.042,tone,n=6)
    b.tube((.27,0,.565),(.37,0,.545),.055,tone,.04,n=6)
    b.tube((.37,0,.545),(.46,0,.49),.034,'d9702c',.012,n=5)
    b.vs = [tuple(k*q for q in v) for v in b.vs]
    return b


def raft_sauna():
    """A second, smaller sauna: a dark cabin with one big window on its own float."""
    b = bd.city_parts()
    b.block(0,0,.02,2.9,2.3,.24,'20282c')
    for i in range(18):
        b.block(-1.37+.161*i,0,.16,.15,2.34,.05,'9b6235')
    b.block(.2,.3,.82,1.7,1.36,1.26,'2f3230')
    for i in range(11):
        b.block(-.61+.162*i,-.39,.82,.05,.03,1.24,'4a4741')
    b.block(.36,-.402,.86,1.06,.02,.82,'honey')
    for x in (.005,.36,.715):
        b.block(x,-.42,.86,.04,.03,.84,'20282c')
    b.block(.36,-.423,.66,1.08,.03,.05,'7a4a28')
    b.block(-.45,-.405,.72,.34,.03,.96,'7a4a28')
    b.block(.2,.3,1.48,1.86,1.52,.07,'9b6235')
    for x in (-.66,.2,1.06):
        b.vertical(x,-.4,1.5,1.86,.018,'d8d4ca',n=4)
    b.tube((-.66,-.4,1.85),(1.06,-.4,1.85),.016,'d8d4ca',n=4)
    b.vertical(.75,.62,1.46,2.16,.08,'868d92',n=8)
    b.vertical(.75,.62,2.1,2.19,.115,'33383b',n=8)
    for s in (-1.3,-1.06):
        b.vertical(s,-1.16,-.3,.62,.022,'c9ced1',n=4)
    for z in (-.1,.08,.28):
        b.tube((-1.3,-1.16,z),(-1.06,-1.16,z),.018,'c9ced1',n=4)
    person(b,-.95,-.5,.18,'c98f6f',.95,'2f5b7a')
    return b


def sea_bath():
    """The sea bath at Sørenga: timber decks about a pool in the fjord, with a diving tower."""
    b = bd.city_parts()
    for x,y,w,l in ((0,2.5,6.6,1.7),(-2.7,-.64,1.2,4.5),(2.7,-.64,1.2,4.5),(0,-2.5,4.18,.8)):
        b.block(x,y,-.06,w-.06,l-.06,.26,'39332c')
        n = round(w/.2)
        for i in range(n):
            b.block(x-w/2+w*(i+.5)/n,y,.1,w/n*.9,l,.06,('b07a48','a56f40','bb8551')[(i*i+i//2)%3])
    for y in (-1.1,.35):
        for i in range(13):
            b.block(-1.98+.33*i,y,-.03,.18,.09,.09,'e6e2d8' if i%3 else 'c8452f')
    # Broad steps for sunbathing climb towards the quay.
    for i in range(3):
        b.block(-1.6,2.62+.26*i,.21+.16*i,3.1-.02*i,.3,.18,'b88452')
    for x in (2.36,3.04):
        for y in (-1.5,-.7):
            b.vertical(x,y,.1,2.5 if y > -1 else 2.05,.045,'e9e6de',n=6)
    for z,l in ((1.15,1.5),(1.98,1.1)):
        b.block(2.7,-1.3-.2*(z < 1.5),z,.8,l,.07,'b07a48')
        for x in (2.33,3.07):
            b.tube((x,-1.7,z+.36),(x,-.68,z+.36),.018,'e9e6de',n=4)
    for i in range(9):
        b.tube((2.5,-.66,.2+.23*i),(2.9,-.66,.2+.23*i),.016,'e9e6de',n=4)
    for i in range(5):
        b.block(1.9-.02*i,3.2,.3,.05,.05,.4,'e9e6de')
    b.block(1.7,2.9,.52,1.3,.8,.8,'8a5a34')
    b.block(1.7,2.9,.95,1.44,.94,.06,'4c4f50')
    b.block(1.7,2.485,.5,.7,.03,.42,'honey')
    for x,y,z,coat in ((-2.5,-1.8,.13,'c98f6f'),(-2.8,.5,.13,'d6a07f'),(-.7,2.5,.3,'c8452f'),(-2.2,2.9,.46,'e6d7a8'),
                       (.6,-2.45,.13,'c98f6f'),(2.62,-1.9,1.2,'d6a07f')):
        person(b,x,y,z,coat,.95,'27508a')
    return b


def afloat(parts,name,x,d,turn,wake=None,**options):
    if wake:
        wash(x,d,turn,*wake)
    return bd.put(parts,name,x,d,waterline,turn,**options)


afloat(island_ferry(),'Island ferry',-20.6,-9.2,pi+.34,(.78,17.,.075,7))
afloat(ketch(),'Ketch in the harbour',29.6,-12.2,pi+.42,(.62,9.,.036))
afloat(sloop(),'Sailing boat',19.3,-8.6,-.35,(.36,7.,.022))
afloat(sloop(2.8,'f2f0ea','a8392e'),'Sailing boat',-27.4,-15.6,.5,(.34,7.,.022))
afloat(sloop(2.7,'d9c9a4','2f5b4a'),'Sailing boat',35.4,-17.4,-.5,(.34,7.,.022))
for x,d,turn,k,grey in ((-9.9,-20.9,.5,.95,False),(-8.7,-21.7,.3,.9,False),(-9.9,-22.1,.7,.64,True),(-9.2,-22.7,.4,.62,True),
                        (13.6,-22.9,2.7,.95,False),(14.8,-22.2,2.9,.9,False)):
    bd.put(swan(k,grey),'Swan',x,d,waterline+.03,turn)
bd.put(raft_sauna(),'Badstue • small raft',-20.3,5.2,waterline+.1,-.12)
bd.put(sea_bath(),'Sørenga • sea bath',36.6,6.2,waterline+.24,0.)


def beside(p):
    """Camera-local (x, d, z) of a point in the scene."""
    return cos(yaw)*p.x-sin(yaw)*p.y,sin(yaw)*p.x+cos(yaw)*p.y,p.z


def wood_smoke(smoke, amount):
    """A wood fire makes far less smoke than the power stations this shape was drawn for."""
    cover = smoke.data.attributes['Cover'].data
    share = np.empty(len(cover),np.float32)
    cover.foreach_get('value',share)
    cover.foreach_set('value',amount*share)


# The ovens are lit. Pale smoke stands over the three pipes.
for k,p in enumerate((dock(-1.19+2.72*.26,.661,1.28+.8),dock(1.31+1.74*.26,.661,1.06+.8),
                      xyz(-20.3+.75*cos(.12)+.62*sin(.12),5.2-.75*sin(.12)+.62*cos(.12),waterline+2.28))):
    smoke = bd.plume('Badstue',*beside(p),2.7,mouth=.1,lean=.62,wide=.2,haze=.3,seed=3+k,paint=False)
    wood_smoke(smoke,.55)


group('12  •  Above Bjørvika')
bd.put(deichman(),'Deichman library',-12.75,14.45,.15,-.16)
ekeberg()
skyline()
horizon()


# --- The near shore ---------------------------------------------------------------------------------------
# A timber boardwalk comes in from the lower right corner. Its tip points at the opera, broad bathing steps go down
# into the fjord on its left side and the saunas lie along the other. Everything in this part is built in metres and
# drawn a little over half that size, `mål` units to the metre, which suits the people on the marble.
from math import hypot, radians
from random import Random
from hillside import focus, foliage

mål = .55
odde, vinkel = (7.1,-76.7), radians(26)
nær = Random(1905)

surface('Bryggeplank','b98a5c',.66,texture=('8e6440',(5.2,5.6,7.),.006))
surface('Bryggeplank lys','c89d6e',.66,texture=('9d7450',(5.2,5.6,7.),.006))
surface('Bryggeplank mørk','a5764b',.68,texture=('7a5334',(5.2,5.6,7.),.006))
surface('Brygge skygge','2c2622',.8)
surface('Ospepanel','b4763f',.62,texture=('855029',(7.,7.,.6),.006))
surface('Tjæret panel','3a322d',.6,texture=('231f1d',(7.,7.,.6),.006))
surface('Rødmalt panel','9c3526',.6,texture=('742519',(7.,7.,.6),.006))
surface('Badstue ild','ffb454',.3,texture=('d9742c',(3.1,3.1,3.7),.002),glow=2.1)
surface('Lysekjede','ffdf9e',.3,glow=6.)
surface('Lakkert furu','b5672a',.3,.05,('7d3f17',(1.4,1.8,9.),.003))
surface('Skrog hvit','f6f3ea',.36,.04)
surface('Skrog blå','23486b',.38,.05)
surface('Skrog grønn','28563f',.4,.05)
surface('Bunnstoff','8c3a2a',.5,.05)
surface('Tan seil','a34e28',.8,texture=('7c3519',(3.6,3.9,4.4),.008))
surface('Bryggestål','98a2a8',.46,.45)
surface('Plen','6b8748',.88,texture=('4c6636',(1.7,1.9,3.),.02))
surface('Eng','75854a',.9,texture=('51623a',(2.9,3.3,3.),.03))
surface('Strå','8d9656',.85)
surface('Strå lyst','bdb67c',.85)
surface('Gangsti','c9b999',.92,texture=('a8977a',(6.,6.6,5.),.012))
surface('Strandrose','d9658f',.7)
surface('Svaberg','a9a29a',.75,texture=('7d7670',(2.1,2.4,2.8),.03))
surface('Isglass lyst','e6f1f5',.12,.25)
surface('Isglass','a9cad8',.09,.45)
surface('Isglass dypt','5f8ea6',.08,.55)
surface('Never','e9e4d8',.7,texture=('8d877c',(5.,5.,16.),.004))
for name_,tone_ in (('Skum hvit','dfeaed'),('Skum lys','a9c3ce'),('Skum blek','6d92a3')):
    surface(name_,tone_,.5)
bjørkeløv = [foliage(f'Bjørkeløv {i}',tone_,(shade_,(7.8,8.2,8.6),.01)) for i,(tone_,shade_) in
             enumerate((('476a35','32502a'),('5e853f','446531'),('7aa04a','587c38'),('9ab75f','749647')))]
jakker = ('f4efe2','c8402f','2f5d8c','e2a93b','3f7d6d','d98a9a','5a6b8c','e8dcc0','33415c','7fa3b8','dd6a3a')
bukser = ('293445','443b3a','4a595f','594236','6d7f92','2c2f38')
badetøy = ('c8402f','2f5d8c','e2a93b','3f7d6d','d6547a','1f2a3c','f0e6d2','7a4b8c')
hud_, hår_ = ('ebad87','ebad87','e3a27c','c1845a','875644'), ('49342a','322a23','c9a279','8a5a35','d8c39a','a8a29a')
tau = '4a4038'


class Deler(bd.city_parts):
    """A batch with strips, turned profiles and pipes."""
    def strip(self, rows, m, closed=False):
        n = len(rows[0])
        self.add([p for row in rows for p in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def lathe(self, x, y, profile, m, n=8):
        self.strip([[(x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n),z) for j in range(n)] for z,r in profile],m,True)

    def pipe(self, path, r, m, n=5):
        for a,b in zip(path,path[1:]):
            self.tube(a,b,r,m,n=n)


class Sted(Deler):
    """Local axes in metres inside a shared batch: u forward, v to the left, w up."""
    def __init__(self, into, x=0., y=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.pos, self.c, self.s, self.k = into, (x,y,z), cos(turn)*k, sin(turn)*k, k

    def add(self, vs, fs, m):
        x, y, z = self.pos
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def where(self, u, v, w=0.):
        x, y, z = self.pos
        p = x+self.c*u-self.s*v, y+self.s*u+self.c*v, z+self.k*w
        return self.into.where(*p) if isinstance(self.into,Sted) else p


def sjø(u, top, z=waterline):
    """The point (x, d) of the fjord that appears u metres right of the centre and at `top` in the frame."""
    v, b = (.5-top)*lens.rise, z-lens.z
    a = b*(focus*lens.c+v*lens.s)/(v*lens.c-focus*lens.s)
    return lens.x+u*(a*lens.c-b*lens.s)/focus, lens.d+a


def flyter(b, u, top, turn, k=mål):
    return Sted(b,*sjø(u,top),waterline,radians(turn),k)


def brygge(b):
    """The boardwalk's own axes: u along its far edge, v positive over the water beyond it, w above the fjord."""
    return Sted(b,*odde,waterline,vinkel,mål)


def ringer(q, rows, m, n):
    disc = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    bd.rings(q,[[(u+a*c,v+b*s,w) for c,s in disc] for u,v,w,a,b in rows],m)


def kropp(q, rows, m, n=5):
    """An upright round body through rings of (u, v, w, radius along u, radius along v)."""
    ringer(q,rows,m,n)


def spindel(q, rows, m, n=7):
    """A round body that lies along u, through rings of (u, v, w, half width, half height)."""
    disc = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    bd.rings(q,[[(u,v+a*c,w+b*s) for c,s in disc] for u,v,w,a,b in rows],m)


def folk(q, u, v, w, turn, sitter=False, bad=False, h=None, jakke=None, r=nær, bakke=False):
    """Somebody who stands at height w, or sits on something of that height, or on the ground. Bathers wear next to nothing."""
    f = Sted(q,u,v,w,turn,h or r.uniform(1.6,1.86))
    hud = r.choice(hud_)
    jakke, ben = jakke or r.choice(badetøy if bad else jakker), hud if bad else r.choice(bukser)
    if sitter:
        for s in (-1,1):
            f.tube((0,s*.055,.04),(.25,s*.07,.05),.052,ben,.043,5)
            f.tube((.25,s*.07,.06),(.47,s*.09,.03) if bakke else (.28,s*.065,-.19),.041,ben,.03,5)
    else:
        step = r.uniform(-.08,.08)
        for s in (-1,1):
            f.tube((s*step,s*.055,0),(0,s*.05,.48),.036,ben,.055,5)
    z = -.42*sitter
    topp = hud if bad and r.random() < .5 else jakke
    kropp(f,[(0,0,z+.44,.074,.097),(0,0,z+.58,.066,.086)],jakke)
    kropp(f,[(0,0,z+.58,.066,.086),(.006,0,z+.76,.07,.12),(0,0,z+.835,.034,.05)],topp)
    for s in (-1,1):
        f.tube((0,s*.12,z+.79),(r.uniform(.02,.16),s*.145,z+.51),.03,hud if bad else jakke,.023,4)
    kropp(f,[(.012,0,z+.82,.03,.032),(.02,0,z+.89,.055,.05),(.016,0,z+.96,.043,.04)],hud)
    kropp(f,[(-.013,0,z+.88,.057,.058),(-.004,0,z+.955,.06,.058),(0,0,z+1.005,.028,.028)],r.choice(hår_))


def solbader(q, u, v, w, turn, r=nær):
    """Somebody on their back on a striped towel."""
    f = Sted(q,u,v,w,turn)
    a, b = r.choice((('f4efe2','2f5d8c'),('e8c25a','f4efe2'),('c8402f','f4efe2'),('3f7d6d','f4efe2'),('d98a9a','f4efe2')))
    for i in range(4):
        f.face([(-1.+.5*i,-.45,.03),(-.5+.5*i,-.45,.03),(-.5+.5*i,.45,.03),(-1.+.5*i,.45,.03)],a if i%2 else b)
    hud, drakt = r.choice(hud_), r.choice(badetøy)
    spindel(f,[(-.12,0,.13,.15,.08),(.12,0,.13,.13,.09)],drakt,6)
    spindel(f,[(.12,0,.13,.13,.09),(.42,0,.15,.19,.1),(.52,0,.13,.07,.06)],hud if r.random() < .5 else drakt,6)
    spindel(f,[(.5,0,.13,.05,.05),(.62,0,.15,.085,.09),(.74,0,.15,.06,.06)],hud,6)
    f.block(.72,0,.12,.12,.2,.12,r.choice(hår_))
    for s in (-1,1):
        f.tube((-.1,s*.08,.12),(-.85,s*r.uniform(.08,.16),.08),.075,hud,.04,5)
        f.tube((.42,s*.2,.13),(-.05,s*.3,.08),.045,hud,.03,4)


def rekkverk(q, a, b, w, h=1., n=None, m='Skrog hvit', r=.025, siste=True):
    """Posts and two rails between two points (u, v). The last post is left out where the next stretch begins with one."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    n = n or max(1,round(l/1.4))
    for i in range(n+siste):
        x, y = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n
        q.vertical(x,y,w,w+h,r,m,n=4)
    for z in (.55*h,h):
        q.tube((*a,w+z),(*b,w+z),r,m,n=4)


def norsk_flagg(x, d, z, l, turn):
    """A flag with its hoist at (x, d) and its top at z, blown out along `turn`."""
    b, c, s = bd.city_parts(), cos(turn), sin(turn)
    def p(u, v):
        fold = .1*l*u*sin(7.4*u+1.1*v)
        return x+c*l*u-s*fold, d+s*l*u+c*fold, z-.727*l*v-.2*l*u*(.5+.5*u)
    us = (0.,.14,.273,.318,.409,.455,.6,.8,1.)
    vs = (0.,.375,.4375,.5625,.625,1.)
    for a,e in zip(us,us[1:]):
        for i,j in zip(vs,vs[1:]):
            blue = a == .318 or i == .4375
            white = .27 < a < .45 or .37 < i < .6
            b.face([p(a,i),p(e,i),p(e,j),p(a,j)],'27396b' if blue else 'f2efe8' if white else 'b8292f')
    b.draw('Norsk flagg',0,0,0)['breeze'] = 1.


def kjølvann(navn, u, top, turn, L, B, n=60, k=mål, s_=1., bov=1.):
    """White water at the bow, two waves that open out and a churned trail, in slivers just above the ripples."""
    b, r = bd.city_parts(), Random(round(100*L+n))
    q = flyter(b,u,top,turn,k)
    def stripe(u, v, t, l, w, drei):
        c, s, z = cos(drei), sin(drei), (.05+.0009*(12*len(b.fs)%31))/k
        q.face([(u-l*c,v-l*s,z),(u+w*s,v-w*c,z),(u+l*c,v+l*s,z),(u-w*s,v+w*c,z)],('Skum hvit','Skum lys','Skum blek')[min(2,int(3*t))])
    for s in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1-.45*t)*r.uniform(.7,1.3)*s_
            stripe((.47-1.9*t)*L,s*B*(.24+1.6*t**.85)*bov+r.uniform(-.14,.14)*t*B,1.1*t,1.05*e,(.09+.05*t)*e,pi-s*atan2(1.6*B*bov,1.9*L))
    for i in range(round(1.8*n)):
        t = r.random()**1.5
        e = (1-.35*t)*r.uniform(.6,1.25)*s_
        stripe(-.49*L-1.25*L*t,B*r.uniform(-.36,.36)*(1+.6*t),t*r.uniform(.6,1.25),.95*e,.13*e,r.uniform(-.1,.1))
    b.draw(navn,0,0,0)


def skrog(q, plan, lag, bunn, dekk, skyv=lambda u,w: 0.):
    """A hull with its bow at +u. plan lists (u, half beam), lag the lines from the keel upwards as (share of the beam, height, strake above)."""
    rows = [[[(u+skyv(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lag]
    for a,b,(_,_,m) in zip(rows,rows[1:],lag):
        q.strip([a[0],b[0]],m)
        q.strip([b[1],a[1]],m)
        for i in (0,-1):
            q.face([a[0][i],b[0][i],b[1][i],a[1][i]],m)
    k = lag[-1][0]
    q.strip([[(u+skyv(u,bunn(u)),s*k*b,bunn(u)) for u,b in plan] for s in (-1,1)],dekk)


# --- Boats and rafts ---

def badstue(q, panel='Ospepanel', L=9., B=5.4, l=5.4, b=3.5, h=2.55, u0=.6, v0=.45, gjester=5, r=nær, rund=False):
    """A floating sauna: a cabin on a raft, one gable all window, a stove pipe, a terrace on the roof and a ladder into the fjord."""
    for s in (-1,1):
        q.block(0,s*.33*B,.05,L-.3,.26*B,.62,'Brygge skygge')
    q.block(0,0,.42,L,B,.14,'Brygge skygge')
    n = round(L/.42)
    for i in range(n):
        q.block(-L/2+(i+.5)*L/n,0,.52,.93*L/n,B+.06,.08,('Bryggeplank','Bryggeplank lys','Bryggeplank mørk')[(i*i+i//2)%3])
    z = .56
    q.block(u0,v0,z+h/2,l,b,h,panel)
    for s in (-1,1):
        m = round(l/.42)
        for i in range(m+1):
            q.block(u0+l*(i/m-.5),v0+s*(b/2+.02),z+h/2,.07,.06,h,panel)
    for i in range(round(b/.42)+1):
        q.block(u0+l/2+.02,v0+b*(i/round(b/.42)-.5),z+h/2,.06,.07,h,panel)
    # The big window, people on the benches against the glow of the stove.
    x = u0-l/2
    q.block(x-.04,v0,z+.53*h,.1,.84*b,.78*h,'Badstue ild')
    q.block(x-.12,v0,z+.36*h,.1,.8*b,.07,'Ospepanel')
    for i in range(3):
        s = Sted(q,x-.12,v0+(i-1)*.25*b,z+.37*h,pi,1.62)
        hud = r.choice(('8f5a3c','a5674a','744632'))
        s.block(-.02,0,.16,.05,.19,.3,hud)
        s.block(-.02,0,.4,.05,.1,.14,hud)
    for v in (-.42,-.14,.14,.42):
        q.block(x-.16,v0+v*b,z+.53*h,.08,.07,.8*h,'Tjæret panel')
    for w in (.13,.93):
        q.block(x-.16,v0,z+w*h,.09,.88*b,.08,'Tjæret panel')
    # The land side: a door, a long low window and firewood.
    y = v0-b/2
    q.block(u0+.3*l,y-.07,z+.98,.85,.08,1.96,'Lakkert furu')
    q.block(u0+.3*l,y-.12,z+1.35,.4,.05,.55,'Badstue ild')
    if rund:
        # Recessed, round stove window with a laminated timber surround.
        cx = u0-.21*l
        for R,d,m in ((1.04,.102,'Tjæret panel'),(.966,.144,'Bryggeplank lys'),(.856,.168,'Badstue ild')):
            q.tube((cx,y-d+.046,z+1.48),(cx,y-d,z+1.48),R,m,n=32)
        for i in (-1,1):
            q.block(cx+i*.32,y-.184,z+1.48,.066,.058,1.62,'Tjæret panel')
        q.block(cx,y-.202,z+1.19,1.63,.048,.072,'Tjæret panel')
    else:
        q.block(u0-.18*l,y-.07,z+1.6,2.1,.08,.72,'Badstue ild')
        for i in (-1,0,1):
            q.block(u0-.18*l+1.03*i,y-.11,z+1.6,.07,.08,.8,'Tjæret panel')
    for i in range(7):
        q.vertical(u0-.18*l-.95+.27*i,y-.32 if rund else y-.17,z+.02,z+.02+.24*(1+i%3),.12,'Never',n=5)
    # Roof terrace.
    t = z+h
    q.block(u0,v0,t+.06,l+.36,b+.36,.12,'Tjæret panel')
    n = round((l+.3)/.45)
    for i in range(n):
        q.block(u0+(l+.3)*((i+.5)/n-.5),v0,t+.15,.92*(l+.3)/n,b+.3,.05,('Bryggeplank lys','Bryggeplank')[i%2])
    t += .175
    e = l/2+.08, b/2+.08
    for a,c in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
        rekkverk(q,(u0+a[0]*e[0],v0+a[1]*e[1]),(u0+c[0]*e[0],v0+c[1]*e[1]),t,.95,siste=False)
    q.block(u0+.1*l,v0+.33*b,t+.42,.62*l,.42,.08,'Bryggeplank lys')
    q.block(u0+.1*l,v0+.33*b,t+.2,.5*l,.3,.38,'Tjæret panel')
    p = u0+.33*l, v0+.12*b
    q.vertical(*p,t-.05,t+1.55,.13,'Brygge skygge',n=8)
    q.vertical(*p,t+1.45,t+1.62,.2,'Bryggestål',.05,n=8)
    for i in range(gjester):
        if i < 2:
            folk(q,u0+(-.12+.24*i)*l,v0+.3*b,t+.46,-pi/2+r.uniform(-.4,.4),True,r.random() < .7)
        else:
            folk(q,u0+r.uniform(-.38,.2)*l,v0+r.uniform(-.34,.05)*b,t,r.uniform(pi,2*pi),False,r.random() < .6)
    # Bulbs along the rail, a lifebuoy, and the ladder into the water.
    for i in range(8):
        q.vertical(u0-e[0]+2*e[0]*i/7,v0-e[1]-.03,t+.8,t+.95,.05,'Lysekjede',n=5)
    ring = [(u0+.44*l+.3*cos(i*pi/5),y-.12,z+1.5+.3*sin(i*pi/5)) for i in range(11)]
    for i,(a,c) in enumerate(zip(ring,ring[1:])):
        q.tube(a,c,.075,'Skrog hvit' if i%5 == 0 else 'e14821',n=5)
    for s in (-.26,.26):
        q.pipe([(-L/2+1.1+s,-B/2+.35,z),(-L/2+1.1+s,-B/2+.3,z+.95),(-L/2+1.1+s,-B/2-.12,z+.95),(-L/2+1.1+s,-B/2-.14,-.5)],.035,'Bryggestål',4)
    for i in range(3):
        q.tube((-L/2+.84,-B/2-.14,.42-.27*i),(-L/2+1.36,-B/2-.14,.42-.27*i),.03,'Bryggestål',n=4)
    return t


def tønnebadstue(q, r=nær):
    """A barrel of a sauna on its float."""
    L, B = 7.2, 4.2
    q.block(0,0,.2,L-.2,B-.2,.5,'Brygge skygge')
    for i in range(17):
        q.block(-L/2+(i+.5)*L/17,0,.5,.93*L/17,B,.08,('Bryggeplank','Bryggeplank lys','Bryggeplank mørk')[(i*i+i//2)%3])
    n, u0, u1, R, z = 18, -1.5, 2.9, 1.3, 1.86
    disc = [(R*cos(2*pi*i/n+.17),z+R*sin(2*pi*i/n+.17)) for i in range(n)]
    for i in range(n):
        (a,b_),(c,d) = disc[i],disc[(i+1)%n]
        q.face([(u0,a,b_),(u1,a,b_),(u1,c,d),(u0,c,d)],('Ospepanel','Bryggeplank','Ospepanel')[i%3])
    q.face([(u1,a,b_) for a,b_ in disc],'Ospepanel')
    q.face([(u0+.16,a,b_) for a,b_ in disc[::-1]],'Badstue ild')
    for u in (u0+.05,u0+1.5,u1-1.4,u1-.05):
        q.strip([[(u+o,1.015*a,z+1.015*(b_-z)) for a,b_ in disc] for o in (-.05,.05)],'Tjæret panel',True)
    q.block(u0+.08,0,z,.1,.08,2.5,'Tjæret panel')
    q.block(u0+.08,0,z+.2,.1,2.5,.08,'Tjæret panel')
    for s in (-1,1):
        q.block(u0+1.6,s*.95,.72,2.4,.2,.36,'Brygge skygge')
    q.vertical(1.6,0,z+1.2,z+2.5,.12,'Brygge skygge',n=8)
    q.vertical(1.6,0,z+2.4,z+2.6,.19,'Bryggestål',.05,n=8)
    q.block(-2.9,1.2,.95,.9,1.3,.1,'Bryggeplank lys')
    folk(q,-2.6,-.6,.54,2.6,False,True)
    folk(q,-2.9,1.1,1.,pi,True,True)
    for s in (-.26,.26):
        q.pipe([(-2.9+s,-B/2+.3,.54),(-2.9+s,-B/2+.25,1.45),(-2.9+s,-B/2-.12,1.45),(-2.9+s,-B/2-.14,-.5)],.035,'Bryggestål',4)


def øybåt(q, L=23., B=6.6, r=nær):
    """The ferry to the islands: white, rounded alike at both ends, a saloon that is all windows and benches in the open above."""
    def halv(t):
        return B/2*max(.05,1-abs(2*t)**3.2)**.62
    plan = [(t*L,halv(t)) for t in (-.5,-.485,-.45,-.4,-.32,-.2,0.,.2,.32,.4,.45,.485,.5)]
    løft = lambda u: .55*max(0.,abs(u/L)-.3)/.2*abs(u/L)*2
    skrog(q,plan,[(.86,lambda u:-.4,'Bunnstoff'),(.93,lambda u:.12,'Skrog blå'),(.96,lambda u:.5,'Skrog hvit'),(1.,lambda u:1.25+løft(u),'Skrog blå'),
                  (1.02,lambda u:1.45+løft(u),'Skrog hvit'),(1.02,lambda u:1.62+løft(u),'Skrog hvit'),(.96,lambda u:1.62+løft(u),'Skrog hvit'),(.96,lambda u:1.2,'')],
          lambda u:1.2,'8b9594')
    def rund(t0, k, z0, z1, m, tak=None):
        """A wall that follows the rounded plan between -t0 and t0."""
        ts = [t0*x for x in (-1.,-.985,-.93,-.82,-.6,-.3,0.,.3,.6,.82,.93,.985,1.)]
        side = [(t*L,k*B/2*max(.12,1-abs(t/t0)**6)**.5) for t in ts]
        ring = side+[(u,-v) for u,v in side[::-1]]
        q.strip([[(u,v,z) for u,v in ring] for z in (z0,z1)],m,True)
        if tak:
            q.strip([[(u,v,z1) for u,v in side],[(u,-v,z1) for u,v in side]],tak)
        return side
    rund(.36,.86,1.2,1.95,'Skrog hvit')
    s_ = rund(.355,.845,1.95,2.95,'honey')
    rund(.365,.87,2.95,3.3,'Skrog hvit')
    rund(.4,.97,3.3,3.46,'Skrog hvit','8b9594')
    n = 15
    for s in (-1,1):
        for i in range(n+1):                                            # mullions, and every third pane dark
            u = .31*L*(2*i/n-1)
            y = .845*B/2*max(.12,1-abs(u/L/.355)**6)**.5
            q.block(u,s*(y+.02),2.45,.16,.1,1.02,'Skrog hvit')
            if i < n and i%3 == 1:
                q.block(u+.31*L/n,s*(y+.008),2.45,.31*L*2/n-.1,.05,.98,'cool')
    for s in (-1,1):
        q.block(s*.33*L,0,2.4,.12,1.5,1.7,'Skrog blå')
    # Upper deck.
    t = 3.46
    ts = [(.385*x*L,.92*B/2*max(.12,1-abs(x)**6)**.5) for x in (-1.,-.97,-.86,-.6,-.2,.2,.6,.86,.97,1.)]
    ring = ts+[(u,-v) for u,v in ts[::-1]]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        for z in (.5,.98):
            q.tube((*a,t+z),(*b,t+z),.03,'Skrog hvit',n=4)
        l = hypot(b[0]-a[0],b[1]-a[1])
        for i in range(max(1,round(l/1.5))):
            f = i/max(1,round(l/1.5))
            q.vertical(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,t,t+.98,.028,'Skrog hvit',n=4)
    q.block(0,0,t+1.15,3.6,3.1,2.3,'Skrog hvit')                        # wheelhouse with windows all round
    q.block(0,0,t+1.62,3.7,3.2,.8,'cool')
    for u in (-1.86,-.62,.62,1.86):
        for v in (-1.62,1.62):
            q.block(u,v,t+1.62,.14,.08,.82,'Skrog hvit')
    q.block(0,0,t+2.36,4.4,3.8,.14,'Skrog blå')
    q.vertical(0,0,t+2.4,t+4.7,.09,'Skrog hvit',.05,6)
    q.block(0,0,t+3.5,.1,1.5,.1,'Skrog hvit')
    q.vertical(0,0,t+4.7,t+4.86,.11,'Lysekjede',n=6)
    q.block(-.5,.9,t+2.75,.9,.5,.6,'e2852f')
    for s in (-1,1):
        for i in range(4):
            u = s*(.115+.062*i)*L
            q.block(u,0,t+.42,.5,.62*B,.08,'Bryggeplank lys')
            q.block(u-.22*s,0,t+.72,.07,.62*B,.36,'Bryggeplank lys')
            for v in (-.27,-.18,-.08,.03,.13,.24):
                if r.random() < .62:
                    f = Sted(q,u,v*B,t+.46,(0. if s > 0 else pi)+r.uniform(-.5,.5),r.uniform(1.6,1.84))
                    kropp(f,[(0,0,0,.085,.1),(0,0,.31,.07,.125),(0,0,.41,.035,.05)],r.choice(jakker),4)
                    kropp(f,[(.015,0,.4,.045,.042),(.015,0,.52,.05,.046)],r.choice(hud_),4)
                    kropp(f,[(-.01,0,.47,.058,.058),(0,0,.59,.032,.032)],r.choice(hår_),4)
    for u,v,turn in ((.36*L,.8,.2),(.355*L,-1.,-.5),(-.36*L,.6,2.8),(.2*L,-2.6,-1.4),(-.17*L,2.5,1.6)):
        folk(q,u,v,t,turn)
    for u,v,turn in ((.43*L,.7,.1),(.44*L,-.6,-.2),(-.43*L,.5,pi)):
        folk(q,u,v,1.2,turn)
    for s in (-1,1):
        for e in (-1,1):
            rekkverk(q,(s*.41*L,e*.72*halv(.41)),(s*.475*L,e*.7*halv(.475)),1.6+.3,.75,2)
        for i in range(7):
            q.lathe(L*(-.36+.12*i),s*(1.03*halv(-.36+.12*i)+.08),[(.35,.06),(.45,.15),(.95,.15),(1.05,.06)],'Brygge skygge',6)
        for i in (-1,1):
            ring = [(i*.17*L+.36*cos(j*pi/4),s*(.485*B+.02),t+.72+.36*sin(j*pi/4)) for j in range(9)]
            for a,b in zip(ring,ring[1:]):
                q.tube(a,b,.085,'e14821',n=4)
    q.vertical(-.41*L,0,t,t+3.2,.045,'Skrog hvit',.03,5)
    return q.where(-.41*L-.05,0,t+3.1)


def snekke(q, r=nær):
    """A double-ended motor boat of varnished pine with a little cabin, going home."""
    L, B = 8.2, 2.9
    plan = [(t*L,B/2*max(.03,(1-abs(2*t)**2.5))**.78) for t in (-.5,-.47,-.41,-.3,-.1,.1,.3,.41,.47,.5)]
    topp = lambda u: .82+.5*abs(2*u/L)**2.3
    skrog(q,plan,[(.62,lambda u:-.3,'Bunnstoff'),(.86,lambda u:.1,'Skrog hvit'),(.93,lambda u:.45*topp(u),'Skrog hvit'),(1.,lambda u:topp(u)-.16,'Skrog blå'),(1.01,topp,'Lakkert furu'),
                  (1.04,lambda u:topp(u)+.08,'Lakkert furu'),(.93,lambda u:topp(u)+.08,'Lakkert furu'),(.88,lambda u:.45,'')],lambda u:.45,'Bryggeplank lys')
    q.block(.3*L,0,.98,.24*L,.5*B,.12,'Bryggeplank lys')
    u, l, b, h = .06*L, 2.5, .6*B, 1.5
    q.block(u,0,.45+h/2,l,b,h,'Lakkert furu')
    q.block(u,0,.45+h+.05,l+.35,b+.3,.12,'Skrog hvit')
    for s in (-1,1):
        for i in (-1,0,1):
            q.block(u+.76*i,s*(b/2+.02),.45+.68*h,.56,.07,.42,('honey','amber','honey')[i])
        q.block(u+s*(l/2+.02),0,.45+.68*h,.07,.7*b,.42,'honey')
    q.vertical(u-.2,.1,.45+h,3.1,.04,'Skrog hvit',n=5)
    q.vertical(u-.2,.1,3.1,3.28,.08,'Lysekjede',n=6)
    q.block(-.24*L,0,.72,1.5,.5,.5,'Lakkert furu')
    for s in (-1,1):
        q.block(-.27*L,s*.32*B,.8,.34*L,.34,.08,'Bryggeplank')
    folk(q,-.14*L,.1,.5,0.,jakke='33415c')
    folk(q,-.3*L,.31*B,.84,-pi/2,True)
    folk(q,-.34*L,-.31*B,.84,pi/2,True)
    q.tube((-.47*L,0,1.3),(-.53*L,0,2.5),.04,'Lakkert furu',.025,5)
    return q.where(-.53*L,0,2.45)


def skøyte(q, r=nær, vind=1.):
    """An old pilot cutter: round at both ends, gaff rigged, all her sails tanned with bark."""
    L, B = 11.2, 4.1
    plan = [(t*L,B/2*max(.03,(1-abs(2*t)**2.7))**.72) for t in (-.5,-.47,-.41,-.32,-.15,.05,.22,.35,.43,.475,.5)]
    topp = lambda u: 1.05+.85*max(0.,u/L*2)**2.2+.55*max(0.,-u/L*2)**2.2
    skrog(q,plan,[(.6,lambda u:-.45,'Bunnstoff'),(.88,lambda u:.08,'Skrog hvit'),(.96,lambda u:.6*topp(u),'Skrog hvit'),(1.,lambda u:topp(u)-.14,'Skrog grønn'),(1.02,topp,'Lakkert furu'),
                  (1.05,lambda u:topp(u)+.1,'Lakkert furu'),(.93,lambda u:topp(u)+.1,'Lakkert furu'),(.92,lambda u:topp(u)-.28,'')],lambda u:topp(u)-.28,'Bryggeplank lys')
    d = .8
    q.block(-.04*L,0,d+.32,3.3,1.7,.64,'Lakkert furu')
    q.block(-.04*L,0,d+.67,3.5,1.9,.08,'Bryggeplank lys')
    for s in (-1,1):
        for i in (-1,0,1):
            q.block(-.04*L+1.*i,s*.87,d+.36,.46,.06,.26,'honey')
    q.block(.26*L,0,d+.24,1.1,1.1,.3,'Lakkert furu')
    m, top = .12*L, 11.
    q.tube((m,0,d-.2),(m-.1,0,top),.14,'Lakkert furu',.07,8)
    q.tube((.44*L,0,1.75),(.5*L+3.2,0,2.35),.11,'Lakkert furu',.06,7)
    bom, gaffel = (m-7.,1.1*vind,2.2), (m-4.6,1.35*vind,10.1)
    q.tube((m-.1,0,2.),bom,.1,'Lakkert furu',.07,6)
    q.tube((m-.15,0,7.3),gaffel,.08,'Lakkert furu',.05,6)
    def seil(a, b, c, e, bug, n=5):
        """A bellied cloth: foot from a to b, head from e to c."""
        rows = []
        for j in range(n+1):
            f = j/n
            rows.append([tuple((a[k]+(b[k]-a[k])*g)*(1-f)+(e[k]+(c[k]-e[k])*g)*f+(vind*bug*sin(pi*g)*(.35+.65*sin(pi*min(1.,f+.2))) if k == 1 else 0.) for k in range(3)) for g in (0.,.25,.5,.75,1.)])
        q.strip(rows,'Tan seil')
    seil((m-.25,.03,2.25),(bom[0]+.2,bom[1],2.5),(gaffel[0]+.15,gaffel[1],9.95),(m-.3,.04,7.2),.55)
    fok, klyver = (.47*L,0,2.), (.5*L+3.,0,2.4)
    seil((fok[0]-.2,0,2.2),(m+.35,.55*vind,2.3),(m+.12,.03,7.9),(m+.14,0,8.),.4,4)
    seil((klyver[0]-.2,0,2.65),(.3*L,.75*vind,2.7),(m+.2,.06,9.6),(m+.25,0,9.7),.5,4)
    for s in (-1,1):
        for o in (-.6,.3):
            q.tube((m+o,s*1.02*B/2*.95,1.3),(m-.08,s*.04,8.7),.022,tau,n=3)
    q.tube(klyver,(m-.08,0,10.6),.02,tau,n=3)
    q.tube((-.47*L,0,1.7),(m-.1,0,10.6),.02,tau,n=3)
    q.vertical(m-.1,0,top,top+.2,.09,'Lysekjede',n=6)
    q.vertical(-.33*L,.5,d,d+1.,.03,'Skrog hvit',n=4)
    q.vertical(-.33*L,.5,d+1.,d+1.22,.09,'Lysekjede',n=6)
    folk(q,-.36*L,.1,d+.1,0.,jakke='33415c')
    folk(q,-.24*L,-1.15,d+.5,pi/2,True,jakke='e2a93b')
    folk(q,.3*L,.3,d+.4,.4,jakke='c8402f')
    q.tube((-.49*L,0,1.7),(-.55*L,0,3.4),.045,'Lakkert furu',.03,5)
    return q.where(-.55*L,0,3.35)


def kajakk(q, farge, r=nær, fase=1):
    """A sea kayak with its paddler, one blade in the water."""
    spindel(q,[(u*2.6,0,.1+.18*u*u,.31*max(.05,1-u*u)**.7,.18*max(.15,1-u*u)**.5) for u in (-1.,-.8,-.5,-.15,.2,.55,.82,1.)],farge)
    kropp(q,[(-.1,0,.23,.34,.25),(-.1,0,.32,.32,.23)],'Graphite rim',8)
    f = Sted(q,-.15,0,-.44,0.,1.76)
    jakke, hud = r.choice(('e2a93b','c8402f','dd6a3a')), r.choice(hud_)
    kropp(f,[(0,0,.42,.074,.1),(.01,0,.6,.066,.09),(.02,0,.77,.07,.122),(.015,0,.835,.034,.05)],jakke)
    kropp(f,[(.03,0,.82,.03,.032),(.035,0,.89,.055,.05),(.03,0,.96,.043,.04)],hud)
    kropp(f,[(.0,0,.88,.06,.06),(.01,0,.955,.063,.06),(.015,0,1.01,.03,.03)],r.choice(('f4efe2','2f5d8c','49342a')))
    a, e = (.45,-1.05*fase,1.05), (.5,1.05*fase,.12)
    q.tube(a,e,.022,'Graphite rim',n=4)
    for p,g in ((a,.12),(e,-.12)):
        q.face([(p[0]-.1,p[1],p[2]),(p[0]+.1,p[1],p[2]),(p[0]+.08,p[1]*1.32,p[2]+g*1.1),(p[0]-.08,p[1]*1.32,p[2]+g*1.1)],'Paddle yellow')
    for t in (-1,1):
        f.tube((.02,t*.12,.79),(.3,t*.3,.62-.1*t*fase),.03,jakke,.022,4)


def svømmer(q, hette, bøye=False, r=nær):
    """A swimmer: a bright cap, shoulders and one arm on its way forward."""
    hud = r.choice(hud_)
    kropp(q,[(.02,0,.02,.1,.1),(.03,0,.16,.12,.11)],hud,7)
    kropp(q,[(0,0,.12,.13,.13),(-.01,0,.24,.115,.11),(-.01,0,.31,.05,.05)],hette,7)
    spindel(q,[(-.75,0,.06,.05,.03),(-.3,0,.08,.2,.07),(-.02,0,.05,.18,.05)],hud,6)
    q.tube((-.12,.2,.1),(.42,.32,.2),.055,hud,.04,5)
    q.tube((.42,.32,.2),(.75,.24,.03),.04,hud,.03,5)
    if bøye:
        spindel(q,[(-2.1,.1,.12,.05,.05),(-2.,.1,.14,.2,.16),(-1.5,.1,.14,.2,.16),(-1.4,.1,.12,.05,.05)],'f0641e')
        q.tube((-1.42,.1,.13),(-.5,0,.1),.015,tau,n=3)
    for i in range(5):
        a = pi+(i-2)*.42
        for l,w in ((.55,.05),(.9,.045)):
            c, s = cos(a)*l*1.3, sin(a)*l
            q.face([(c-.1*sin(a),s+.16*cos(a),.1),(c*.94,s*.94,.105),(c+.1*sin(a),s-.16*cos(a),.1),(c*1.06,s*1.06,.105)],'Skum lys')


def isfjell(q):
    """The iceberg off the opera: shards of glass in steel frames that lean across one another, on a white float. It turns with the tide."""
    r = Random(17)
    kant = [(7.3*r.uniform(.86,1.08)*cos(i*2*pi/9),6.6*r.uniform(.86,1.08)*sin(i*2*pi/9)) for i in range(9)]
    q.strip([[(k*u,k*v,w) for u,v in kant] for w,k in ((-.4,.98),(.45,1.),(.85,.9))],'Skrog hvit',True)
    q.face([(.9*u,.9*v,.85) for u,v in kant],'Skrog hvit')
    glass = ('Isglass lyst','Isglass','Isglass dypt','Isglass','Skrog hvit')
    for n,(fot,topp,lag) in enumerate(((((-5.6,-3.4),(2.6,-4.),(3.4,2.2),(-4.6,3.2)),(-3.4,-.8,13.),(.27,.58)),
                                       (((-1.4,-4.7),(6.,-3.6),(6.2,1.8),(0.,2.6)),(4.4,-1.8,9.4),(.4,)),
                                       (((-3.6,0.),(4.4,-.4),(5.,5.),(-4.2,5.2)),(1.2,4.4,11.4),(.34,.66)),
                                       (((-6.9,-4.),(-1.8,-6.),(-.6,-2.2)),(-6.2,-5.4,5.8),()),
                                       (((1.4,-6.1),(6.1,-4.4),(4.2,-1.6)),(5.8,-6.2,4.4),()))):
        fot, topp = [Vector((u,v,.8)) for u,v in fot], Vector(topp)
        nivå = [[p.lerp(topp,f) for p in fot] for f in (0.,*lag)]
        for j,rad in enumerate(nivå):
            for i,p in enumerate(rad):
                nabo = rad[(i+1)%len(rad)]
                m = glass[(3*n+2*i+3*j)%5]
                if j+1 < len(nivå):
                    q.face([tuple(p),tuple(nabo),tuple(nivå[j+1][(i+1)%len(rad)]),tuple(nivå[j+1][i])],m)
                else:
                    q.face([tuple(p),tuple(nabo),tuple(topp)],m)
                q.tube(tuple(p),tuple(nabo),.11,'Bryggestål',n=4)
        for p in fot:
            q.tube(tuple(p),tuple(topp),.15,'Bryggestål',n=4)


def måke(b, x, d, z, turn, k=mål):
    """A gull on stretched wings."""
    q = Sted(b,x,d,z,turn,k)
    spindel(q,[(-.3,0,.02,.02,.02),(-.1,0,0,.08,.07),(.14,0,.02,.07,.07),(.26,0,.04,.04,.04)],'Skrog hvit',6)
    q.tube((.26,0,.04),(.36,0,.02),.02,'e2a93b',.006,4)
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.1,.05,.04),(.14,.36,.16),.2,.18,'Skrog hvit'),((.14,.36,.16),(-.1,.78,.1),.18,.04,'b9bfc6')):
            q.face([(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)][::s],m)


def sittende_måke(q, u, v, w, turn):
    f = Sted(q,u,v,w,turn)
    spindel(f,[(-.34,0,.2,.02,.02),(-.12,0,.22,.1,.09),(.1,0,.25,.09,.1),(.2,0,.3,.04,.04)],'Skrog hvit',6)
    spindel(f,[(-.4,0,.24,.02,.02),(-.1,0,.3,.105,.05),(.06,0,.32,.06,.03)],'9aa5ae',6)
    f.tube((.14,0,.28),(.2,0,.44),.055,'Skrog hvit',.05,5)
    f.tube((.22,0,.44),(.34,0,.42),.022,'e2a93b',.01,4)


def ærfugl(q, hann=True):
    """An eider."""
    spindel(q,[(-.36,0,.16,.03,.03),(-.2,0,.1,.13,.09),(.05,0,.09,.15,.11),(.24,0,.12,.06,.07)],'f1efe8' if hann else '6b4a33',6)
    if hann:
        spindel(q,[(-.38,0,.12,.03,.03),(-.2,0,.08,.14,.07),(.0,0,.06,.155,.06)],'22252a',6)
    q.tube((.18,0,.14),(.24,0,.32),.055,'f1efe8' if hann else '6b4a33',.065,5)
    q.tube((.24,0,.33),(.44,0,.27),.045,'8aa06a' if hann else '4c3626',.02,4)


# --- The boardwalk ---

def sykkel(q, u, v, w, turn, farge, held=.1):
    f = Sted(q,u,v,w,turn)
    p = lambda x,y,z: (x,y+held*z,z)
    for c in (-.53,.53):
        f.strip([[p(c+a*cos(i*pi/5),y,.345+a*sin(i*pi/5)) for i in range(10)] for a,y in ((.3,-.02),(.345,-.02),(.345,.02),(.3,.02))],'Graphite rim',True)
    for a,b,r in (((-.53,0,.345),(-.06,0,.3),.018),((-.06,0,.3),(-.2,0,.88),.022),((-.06,0,.3),(.36,0,.78),.024),((-.12,0,.55),(.34,0,.86),.02),((-.53,0,.345),(-.15,0,.7),.016),((.53,0,.345),(.32,0,1.05),.022)):
        f.tube(p(*a),p(*b),r,farge,n=4)
    f.tube(p(.27,-.27,1.08),p(.27,.27,1.08),.02,'Graphite rim',n=4)
    f.block(*p(-.22,0,.93),.27,.16,.07,'Graphite rim')


def bjørk(løv, stamme, u, v, w, h, r, k=1.):
    """A birch: a white stem with dark marks and an oval crown of many small sprays that hang at their tips."""
    U = r.uniform
    fot = Vector((u,v,w))
    topp = fot+Vector((U(-.5,.5),U(-.4,.4),h))
    knekk = fot.lerp(topp,.45)+Vector((U(-.2,.2),U(-.2,.2),0))
    midt = lambda f: fot.lerp(knekk,f/.45) if f < .45 else knekk.lerp(topp,(f-.45)/.55)
    stamme.strip([[tuple(p+Vector((g*h*cos(j*2*pi/7),g*h*sin(j*2*pi/7),0.))) for j in range(7)] for p,g in ((fot,.019),(fot.lerp(knekk,.4),.0155),(knekk,.0125),(topp,.003))],'Never',True)
    for i in range(15):                                                   # short dark marks in the bark
        f, a = .02+.026*i, -pi/2-vinkel+(-1)**i*U(.1,1.5)
        p, g = midt(f), h*(.0193-.0165*f)
        e = Vector((-sin(a),cos(a),0.))*g*U(.45,.95)
        c = p+Vector((g*cos(a),g*sin(a),0.))*1.03
        t = Vector((0.,0.,h*U(.0035,.008)))
        stamme.face([tuple(c-e),tuple(c-t),tuple(c+e),tuple(c+t)],'Graphite rim')
    bred = lambda f: k*h*(.225*sin(pi*min(1.,max(0.,(f-.17)/.86))**.78)**.75+.004)        # half width of the crown
    for f,m in ((.42,0),(.6,0),(.77,1)):                                  # a shaded heart, so that no sky shows through
        c, q = midt(f), .74*bred(f)
        rows = []
        for dz,width in ((-1.,.3),(-.45,.95),(.4,.92),(1.,.34)):
            rows.append([tuple(c+Vector((q*width*U(.85,1.1)*cos(j*2*pi/7),q*width*U(.85,1.1)*sin(j*2*pi/7),.115*h*dz))) for j in range(7)])
        løv.strip(rows,bjørkeløv[m],True)
        løv.add(rows[0]+rows[3],[(6,5,4,3,2,1,0),(7,8,9,10,11,12,13)],bjørkeløv[m])

    def kvast(p, size, tint, ut):
        """A drop of leaves: broad above, drawn out below, leaning away from the stem."""
        a0, rows = U(0,2*pi), []
        for dz,width,skyv in ((.72,.42,-.1),(.22,1.,.02),(-.5,.82,.2),(-1.3,.22,.34)):
            a0 += .5
            rows.append([tuple(p+ut*(size*skyv)+Vector((size*width*U(.8,1.18)*cos(a0+j*.4*pi),size*width*U(.8,1.18)*sin(a0+j*.4*pi),size*(dz+U(-.16,.16))))) for j in range(5)])
        løv.strip(rows[:3],bjørkeløv[tint],True)
        løv.strip(rows[2:],bjørkeløv[max(0,tint-1)],True)
        løv.add(rows[0]+rows[3],[(0,1,2,3,4),(9,8,7,6,5)],bjørkeløv[tint])
        for j in range(5):
            az = a0+j*2.4
            axis = Vector((cos(az),sin(az),U(-1.1,.2)))+ut*.5
            stem, tip = p+axis*size*.55, p+axis*size*U(1.05,1.4)-up*size*.4
            edge = Vector((-axis.y,axis.x,U(-.3,.3)))*size*.24
            c = stem.lerp(tip,.45)
            løv.add([tuple(stem),tuple(c-edge),tuple(tip),tuple(c+edge)],[(0,1,2),(0,2,3)],bjørkeløv[max(0,min(3,tint+r.choice((-1,0,0,1))))])
    n = 31
    for i in range(n):
        f = .27+.71*(i+.5)/n
        a = 2.39996*i+U(-.25,.25)
        ut = Vector((cos(a),sin(a),0.))
        reach = bred(f)*U(.74,1.)
        c = midt(f)
        e = c+ut*reach+up*(.02*h)
        if i%3 == 0:
            stamme.tube(tuple(c),tuple(c.lerp(e,.7)),.0052*h,'Never',.002*h,4)
        kvast(e,h*U(.062,.084)*(1.16-.42*f),max(0,min(3,round(.35+2.1*f+U(-.7,.7)))),ut)


def busk(q, u, v, w, R, r=nær, blomst='Strandrose'):
    """A low round shrub of beach roses."""
    a0, rows = r.uniform(0,6.), []
    for dz,width in ((-.1,.86),(.32,1.),(.68,.72),(.88,.3)):
        rows.append([(u+R*width*r.uniform(.84,1.16)*cos(a0+j*pi/4),v+.86*R*width*r.uniform(.84,1.16)*sin(a0+j*pi/4),w+R*(dz+r.uniform(-.06,.06))) for j in range(8)])
    for i in range(3):
        q.strip(rows[i:i+2],bjørkeløv[min(2,i)],True)
    q.face(rows[3],bjørkeløv[2])
    for i in range(7 if blomst else 0):
        a, f = r.uniform(0,2*pi), r.uniform(.25,.9)
        x, y, z, e = u+R*(1.1-.5*f*f)*cos(a), v+.86*R*(1.1-.5*f*f)*sin(a), w+R*f*.95, .1
        q.add([(x-e,y,z),(x,y-e,z),(x+e,y,z),(x,y+e,z),(x,y,z+1.2*e)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],blomst)


def strå(q, u, v, w, h, r=nær, n=6):
    """A tuft of long grass."""
    for i in range(n):
        a = i*2.4+r.random()
        c, s, l = cos(a), sin(a), h*r.uniform(.7,1.15)
        q.face([(u+.1*c+.05*s,v+.1*s-.05*c,w),(u+.1*c-.05*s,v+.1*s+.05*c,w),(u+(.1+.34*l)*c+.1*l,v+(.1+.34*l)*s,w+l)],'Strå lyst' if r.random() < .3 else 'Strå')


def piknik(q, u, v, w, turn, gjester=3, farge='c8402f', r=nær):
    """Friends round a basket on a blanket."""
    f = Sted(q,u,v,w,turn)
    for i in range(5):
        f.face([(-1.1+.44*i,-.95,.035),(-.66+.44*i,-.95,.035),(-.66+.44*i,.95,.035),(-1.1+.44*i,.95,.035)],farge if i%2 else 'f0e9da')
    f.block(.1,.1,.2,.5,.34,.32,'Honey oak')
    for i in range(gjester):
        a = 2.2*i+.5
        folk(f,.78*cos(a),.66*sin(a),.05,a+pi+r.uniform(-.4,.4),True,r.random() < .3,bakke=True)


def flate(q, us, vs, w, m):
    """Open ground in one sheet, in squares."""
    q.strip([[(u,v,w) for u in us] for v in vs],m)


def strandbrygga():
    """Timber decks at the tip of the land, bathing steps, a ladder, people on towels, and a lawn with birches behind."""
    group('27  •  Strandbrygga')
    r, h = nær, 1.1
    b = Deler()
    q = brygge(b)
    # The body in pieces, so that only those in the picture take room on the phone.
    for i in range(6):
        for j in range(5):
            q.block(6.6+13.*i,-6.4-12.6*j,(h-.16-1.)/2,12.98 if i else 13.,12.58 if j else 12.6,h-.16+1.,'Brygge skygge')
    b.draw('Strandbrygga • bærelag',0,0,0)
    b = Deler()
    q = brygge(b)
    toner = ('Bryggeplank','Bryggeplank lys','Bryggeplank mørk')
    for i in range(172):                                                # boards across the outer walk
        q.block(.235+.46*i,-4.5,h-.06,.43,9.,.1,toner[(i*i+i//3)%3])
    for i in range(112):                                                # and across the walk beside the steps
        q.block(4.5,-9.25-.46*i,h-.06,9.,.43,.1,toner[(i*i+i//2)%3])
    b.draw('Strandbrygga • plank',0,0,0)
    b = Deler()
    q = brygge(b)
    for i in range(27):
        q.block(1.5+2.9*i,-.16,h+.12,2.86,.24,.2,'Bryggeplank mørk')    # kerb along the far edge
    for v in (-1.6,-4.4,*[-29.-2.9*i for i in range(11)]):
        q.block(.16,v,h+.12,.24,2.7,.2,'Bryggeplank mørk')
    for v in (-.2,-3.,-5.9,*[-27.3-3.2*i for i in range(10)]):          # piles
        q.vertical(-.22,v,-1.6,h+.5,.2,'Honey oak',n=8)
        q.vertical(-.22,v,h+.5,h+.58,.22,'Skrog hvit',n=8)
    for u in (12.,25.,38.,51.):
        q.vertical(u,.3,-1.,h+.7,.2,'Honey oak',n=8)
        q.vertical(u,.3,h+.7,h+.78,.22,'Skrog hvit',n=8)
    # Four broad steps down into the fjord, between low cheeks.
    for i in range(4):
        z = h-.24*(i+1)
        q.block(-.5-.98*i,-16.5,z-.5,.98,20.,1.,'Brygge skygge')
        for j in range(2):
            for k in range(4):
                q.block(-.26-.98*i-.48*j,-9.02-5.*k,z+.03,.45,4.94,.06,toner[(i+j+k)%3])
    for v in (-6.4,-26.6):
        q.block(-2.,v,.3,4.1,.24,1.4,'Bryggeplank mørk')
    for v in (-13.2,-19.8):                                             # handrails into the water
        q.pipe([(.5,v,h),(.5,v,h+.95),(-3.9,v,.95),(-4.7,v,.6),(-4.7,v,-.4)],.045,'Bryggestål',6)
        for u in (-1.,-2.9):
            q.vertical(u,v,h-.24*round(.5-u),h+.95+.216*(u-.5),.035,'Bryggestål',n=5)
    for s in (-.28,.28):                                                # and a ladder beside them
        q.pipe([(.7,-4.4+s,h),(.65,-4.4+s,h+.95),(-.1,-4.4+s,h+1.05),(-.5,-4.4+s,h+.6),(-.5,-4.4+s,-.5)],.04,'Bryggestål',5)
    for i in range(4):
        q.tube((-.5,-4.68,.95-.3*i),(-.5,-4.12,.95-.3*i),.032,'Bryggestål',n=4)
    b.draw('Strandbrygga • trapp og kant',0,0,0)

    # The lawn behind the boards: a steel edge, worn rock, a shower and a kiosk for ice cream.
    b = Deler()
    q = brygge(b)
    sti = -20.2, -22.6
    langs = [9.+12.*i for i in range(7)]
    flate(q,langs,(sti[0],-9.6),h+.34,'Plen')
    flate(q,langs,(sti[1],sti[0]),h+.27,'Gangsti')
    flate(q,langs,(sti[1]-36.,sti[1]-24.,sti[1]-12.,sti[1]),h+.34,'Eng')
    for v in sti:
        q.strip([[(u,v,w) for u in langs] for w in (h+.27,h+.34)],'Honey oak')
    for v0,v1 in ((-9.55,sti[0]),(sti[1],-57.6)):                        # steel-hard oak along the boards, open where the path begins
        q.block(9.1,(v0+v1)/2,h+.14,.12,v0-v1-.03,.5,'Honey oak')
    q.block(8.75,(sti[0]+sti[1])/2,h+.03,.62,2.3,.26,'Bryggeplank mørk')
    q.block(45.,-9.5,h+.14,72.,.12,.5,'Honey oak')
    for u,v,k in ((12.4,-13.2,1.3),(14.2,-14.2,.8),(25.4,-13.4,1.1),(11.9,-24.6,1.35),(13.5,-25.5,.7),(17.4,-24.4,.8)):
        rows = []
        for z,s in ((.1,1.),(.55,.92),(.9,.55)):
            rows.append([(u+k*s*r.uniform(.85,1.2)*cos(a*pi/4),v+k*.75*s*r.uniform(.85,1.2)*sin(a*pi/4),h+z*k) for a in range(8)])
        bd.rings(q,rows,'Svaberg')
    # Beach roses between the boards and the lawn, long grass round the stones, along the path and under the trees.
    for u,v,R in ((23.6,-10.7,.95),(25.3,-10.5,.8),(27.,-10.8,1.),(29.2,-10.6,.85),(31.2,-10.8,1.05),(33.4,-10.6,.85),(35.6,-10.7,1.),(38.2,-10.7,.95),(43.8,-10.6,.9),(46.1,-10.8,1.),(48.4,-10.6,.85),(10.3,-31.4,.8),(10.5,-33.2,1.),(10.4,-35.6,.85),(10.6,-37.9,1.)):
        busk(q,u,v,h+.3,R)
    for i in range(260):
        k = r.random()
        if k < .3:
            u, v = r.uniform(9.5,36.), sti[1]-.25-1.1*r.random()**2
        elif k < .5:
            u, v = 9.45+1.3*r.random()**2, r.uniform(-24.,-42.)
        elif k < .62:
            a = r.uniform(0,2*pi)
            u, v = 12.4+1.7*cos(a), -13.3+1.2*sin(a)
        else:
            a, e = r.uniform(0,2*pi), r.uniform(.4,4.4)
            u, v = (21.4 if i%4 else 43.)+1.2*e*cos(a), -27.6+e*sin(a)
            if v > sti[1]-.2: continue
        strå(q,u,v,h+.33,r.uniform(.5,.95))
    q.vertical(8.2,-29.5,h,h+2.5,.05,'Bryggestål',n=6)
    q.tube((8.2,-29.5,h+2.45),(7.6,-29.5,h+2.4),.04,'Bryggestål',n=5)
    q.vertical(7.6,-29.5,h+2.28,h+2.4,.12,'Bryggestål',n=7)
    f = Sted(q,19.6,-13.4,h+.34,0.)
    f.block(0,0,1.3,3.4,2.3,2.6,'Rødmalt panel')
    f.block(0,0,2.7,4.1,3.,.2,'Skrog hvit')
    f.block(-.2,-1.17,1.65,2.1,.08,.95,'honey')
    f.block(-.2,-1.36,1.12,2.4,.5,.08,'Bryggeplank lys')
    f.block(-1.72,.1,1.6,.08,1.2,.8,'honey')
    for i in range(6):
        f.face([(-1.4+.4*i,-1.18,2.5),(-1.+.4*i,-1.18,2.5),(-1.+.4*i,-2.2,2.24),(-1.4+.4*i,-2.2,2.24)],'Skrog hvit' if i%2 else 'c8402f')
    kropp(f,[(1.2,-.4,2.8,.1,.1),(1.2,-.4,3.5,.32,.32)],'dfae71',8)      # a big cone on its roof
    kropp(f,[(1.2,-.4,3.5,.34,.34),(1.2,-.4,3.75,.36,.36),(1.2,-.4,4.02,.2,.2)],'f3d9dc',8)
    for a,v,t in ((-.6,-2.4,pi/2),(.5,-2.6,pi/2+.3)):
        folk(f,a,v,0.,t)
    for i in range(5):
        sykkel(q,11.6+.7*i,-10.4,h+.34,pi/2+.08,r.choice(('33415c','c8402f','3f7d6d','e8dcc0','2a2624')),.06)
    b.draw('Strandbrygga • plen og kiosk',0,0,0)

    # Loungers, low lights along the edges, two lamp posts and a lifebuoy.
    b = Deler()
    q = brygge(b)
    for u,v in ((4.6,-3.4),(7.6,-3.3),(16.4,-4.6),(19.4,-4.5),(30.,-4.6),(33.,-4.6),(43.4,-4.6),(46.4,-4.5),(4.7,-31.5),(4.8,-34.6)):
        q.block(u,v,h+.24,1.7,2.1,.1,'Bryggeplank lys')
        q.add([(u-.85,v+o,h+z) for o,z in ((-1.05,.3),(-1.05,.12),(-1.9,.82),(-1.9,.72))]+[(u+.85,v+o,h+z) for o,z in ((-1.05,.3),(-1.05,.12),(-1.9,.82),(-1.9,.72))],
              [(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,1,3,2),(4,6,7,5)],'Bryggeplank lys')
        for s in (-.7,.7):
            q.block(u+s,v,h+.1,.12,1.7,.2,'Honey oak')
    for u,v in ((.7,-2.2),(8.3,-.8),(14.5,-.8),(20.8,-.8),(27.1,-.8),(33.4,-.8),(39.7,-.8),(46.,-.8),(.8,-28.2),(.8,-33.),(.8,-38.),(.8,-43.)):
        q.vertical(u,v,h,h+.72,.1,'Honey oak',n=6)
        q.vertical(u,v,h+.72,h+.92,.11,'Footlight',n=6)
    for u,v,w in ((8.6,-6.6,1),(8.6,-28.2,1),(25.,-8.6,0),(41.,-8.6,0)):
        q.vertical(u,v,h,h+5.2,.09,'Titanium',.06,7)
        q.vertical(u,v,h+5.2,h+5.32,.42,'Titanium',.3,8)
        q.vertical(u,v,h+5.06,h+5.2,.3,'Lysekjede',.36,8)
        if w:
            lamp('Strandbrygga • lykt',xyz(*q.where(u,v,h+4.6)),46,.25,'ffc27a')
    ring = [(9.,-5.2+.34*cos(i*pi/5),h+1.25+.34*sin(i*pi/5)) for i in range(11)]
    q.block(9.1,-5.2,h+.75,.1,.12,1.5,'Skrog hvit')
    for i,(a,c) in enumerate(zip(ring,ring[1:])):
        q.tube(a,c,.085,'Skrog hvit' if i%5 == 0 else 'e14821',n=5)
    b.draw('Strandbrygga • benker og lys',0,0,0)

    # Bathers on the steps, on towels and along the edge.
    b = Deler()
    q = brygge(b)
    for i,v,sitter,turn in ((0,-8.,1,pi),(0,-8.8,1,pi+.2),(1,-11.2,1,pi-.2),(2,-14.8,0,pi+.4),(1,-16.,1,pi),(0,-17.2,1,pi+.1),(0,-18.,1,pi-.2),(2,-21.4,1,pi),(1,-22.4,1,pi+.2),(3,-18.4,0,pi),(3,-10.,0,pi-.5),(0,-24.4,1,pi),(1,-25.2,1,pi-.1)):
        z = h-.24*(i+1)+.06
        folk(q,-.3-.98*i,v,z+(.02 if sitter else 0.),turn+r.uniform(-.2,.2),bool(sitter),True)
    for u,v,turn in ((2.6,-9.6,.2),(4.4,-12.2,-.1),(3.,-15.8,.15),(5.8,-18.4,.1),(3.2,-21.6,-.2),(6.2,-14.8,.3),(2.8,-24.8,.1),(12.2,-3.,1.5),(14.2,-3.4,1.7),(23.2,-3.2,1.6),(25.4,-3.6,1.4),(6.6,-22.6,.2)):
        solbader(q,u,v,h-.01,turn+r.uniform(-.1,.1))
    for u,v in ((4.6,-3.6),(16.8,-4.8),(19.,-4.7),(30.4,-4.8),(43.6,-4.8)):
        folk(q,u,v+.4,h+.3,pi/2,True,True)
    for u,v,turn in ((6.2,-6.4,2.8),(7.,-7.,-.4),(1.6,-5.4,pi),(10.6,-2.2,1.5),(28.,-2.,1.4),(28.8,-2.2,1.8),(36.,-5.4,.2),(36.8,-6.2,.1),(48.6,-6.4,.3),(49.4,-7.,.1),(40.2,-2.2,1.7),(7.2,-26.4,-1.6),(6.6,-27.,-1.5),(3.6,-29.6,2.6)):
        folk(q,u,v,h,turn,False,r.random() < .45)
    for u,n in ((9.4,2),(21.6,3),(34.4,2)):                              # legs over the far edge
        for i in range(n):
            folk(q,u+.64*i,-.2,h+.22,pi/2+r.uniform(-.3,.3),True,r.random() < .6)
    for u,v,turn in ((15.4,-17.8,.4),(17.6,-18.4,-.3),(23.6,-17.6,1.2),(27.6,-17.4,.2),(41.2,-17.4,.3),(43.4,-16.6,-.2)):
        solbader(q,u,v,h+.35,turn)
    piknik(q,12.4,-17.6,h+.34,.5,3,'c8402f')
    piknik(q,14.6,-28.4,h+.34,-.3,4,'2f5d8c')
    piknik(q,12.6,-35.,h+.34,.9,2,'e2a93b')
    for u,v,turn in ((13.6,-21.3,.2),(14.3,-21.9,.1),(22.4,-21.2,pi+.1)):  # and strollers on the path
        folk(q,u,v,h+.27,turn)
    b.draw('Strandbrygga • badegjester',0,0,0)
    b = Deler()
    q = brygge(b)
    for u,v,turn in ((-.22,-27.3,2.6),(-.22,-33.7,pi),(12.,.3,2.2)):
        sittende_måke(q,u,v,h+(.58 if u < 0 else .78),turn)
    b.draw('Strandbrygga • måker',0,0,0)

    løv, stamme = Deler(), Deler()
    lq, sq = brygge(løv), brygge(stamme)
    for u,v,høyde,frø in ((19.8,-26.8,9.4,3),(22.6,-25.2,8.,8),(22.,-30.,8.8,21),(31.,-15.,9.,12),(36.6,-13.6,7.8,5),(47.6,-14.8,9.2,31),(43.4,-27.4,8.6,44)):
        bjørk(lq,sq,u,v,h+.3,høyde,Random(frø))
    stamme.draw('Strandbrygga • bjørkestammer',0,0,0)
    løv.draw('Birch canopy • Strandbrygga',0,0,0)['breeze'] = .34


def loke(q):
    """The little red sauna out on the fjord. Towels dry on the rail, swimmers use the low side."""
    roof = badstue(q,'Rødmalt panel',9.6,5.6,5.6,3.6,2.6,.7,.4,6,Random(11),rund=True)
    for x,m in ((-.94,'Skrog blå'),(.053,'b8292f')):
        for j in range(9):
            w = roof+.983-.113*j
            y = -1.57+.052*sin(j*.73)
            q.face([(x+u,yy,zz) for u,yy,zz in
                    ((-.4,y,w),(.4,y,w),(.4,-1.57+.052*sin((j+1)*.73),w-.113),
                     (-.4,-1.57+.052*sin((j+1)*.73),w-.113))],
                   'Skrog hvit' if j in (1,6,8) else m)
        q.block(x,-1.506,roof+.967,.804,.186,.046,m)
    # Two rails to the sun deck and a line of warm bulbs round the porch.
    for v in (1.14,1.76):
        q.pipe([(-2.88,v,.54),(-2.37,v,roof+.65),(-2.09,v,roof+.67),(-2.09,v,roof)],.048,'Bryggestål')
    for j in range(9):
        w = .77+j*.31
        u = -2.88+.51*(w-.54)/(roof+.11)
        q.tube((u,1.14,w),(u,1.76,w),.053,'Bryggeplank lys',n=5)
    for x in (-4.41,-2.19):
        q.vertical(x,-2.38,.54,3.08,.049,'Lakkert furu',n=6)
    cable = []
    for i in range(17):
        t = i/16
        p = (-4.41+2.22*t,-2.38,3.04-1.43*t*(1-t))
        cable.append(p)
        if i%2:
            q.vertical(*p[:2],p[2]-.16,p[2],.063,'Lysekjede',.044,n=6)
    q.pipe(cable,.018,'Graphite rim',4)
    q.vertical(3.47,-1.38,roof,roof+2.55,.048,'Skrog hvit',.034,n=6)
    norsk_flagg(*q.where(3.47,-1.38,roof+2.48),1.14,.24)
    smoke = bd.plume('Loke',*q.where(2.548,.832,roof+1.62),1.47,
                     mouth=.061,lean=.78,wide=.185,haze=.32,seed=92,paint=False)
    wood_smoke(smoke,.48)
    for u,v,turn in ((-3.9,1.4,pi),(-3.4,-1.6,-2.2)):
        folk(q,u,v,.56,turn,False,True)
    folk(q,-4.5,.5,.6,pi,True,True)
    lamp('Badstue • glød',xyz(*q.where(-3.6,.4,2.1)),26,.2,'ffac55')
    lamp('Loke • terrassen',xyz(*q.where(-3.4,-2.,2.4)),9,.17,'ffb367')
    lamp('Loke • lykt',xyz(*q.where(.22,-2.38,2.74)),7,.16,'ffba75')


def badstuene():
    """Three saunas on lines along the far edge of the boardwalk, and one that has gone out for a swim."""
    group('28  •  Badstuflåter')
    for navn,u,v,slag in (('Badstue • Ask',9.2,4.1,'Tjæret panel'),('Badstue • Tønna',19.6,3.6,None),('Badstue • Embla',30.6,4.2,'Ospepanel')):
        b = Deler()
        k = brygge(b)
        q = Sted(k,u,v,0.,0.)
        if slag:
            badstue(q,slag)
        else:
            tønnebadstue(q)
        l = 4.4 if slag else 3.5
        for s in (-1,1):
            k.pipe([(u+s*l,v-1.6,.6),(u+s*(l+.7),v-2.6,.62),(u+s*(l+1.5),-.3,1.45)],.035,tau,4)
        k.add([(u+1.9+x,y,z) for x in (-.5,.5) for y,z in ((-.6,1.22),(v-1.7,.6),(-.6,1.3),(v-1.7,.68))],[(0,1,3,2),(4,6,7,5),(2,3,7,6),(0,4,5,1),(0,2,6,4),(1,5,7,3)],'Bryggeplank lys')
        b.draw(navn,0,0,0)
    lamp('Badstue • glød',xyz(*Sted(brygge(Deler()),9.2,4.1,0.,0.).where(-3.9,.4,2.)),22,.2,'ffac55')
    b = Deler()
    q = flyter(b,.624,.721,31.,.56)
    loke(q)
    b.draw('Badstue • Loke',0,0,0)


def på_fjorden():
    """The ferry, the old pilot cutter, a motor boat and what swims and paddles between them."""
    group('29  •  Trafikken på fjorden')
    for navn,bygg,u,top,turn,k,L,B,n,s_,flagg in (('Øybåten',øybåt,-15.9,.674,17.,.47,23.,6.6,90,1.3,1.9),('Losskøyta',skøyte,12.4,.6957,197.,.5,11.2,4.,34,.8,1.5),
                                                  ('Snekka',snekke,-4.85,.797,220.,.54,8.2,2.9,34,.8,1.1)):
        b = Deler()
        q = flyter(b,u,top,turn,k)
        x, d, z = bygg(q)
        if navn == 'Øybåten':
            lamp('Øybåten • dekk',xyz(*q.where(6.,0,6.)),26,.3,'ffc27a')
        b.draw(navn,0,0,0)
        norsk_flagg(x,d,z,flagg*k,.35)
        kjølvann(f'Kjølvann • {navn}',u,top,turn,L,B,n,k,s_,.8)
    b = Deler()
    kajakk(flyter(b,-13.8,.8087,24.,.64),'f0c02c')
    kajakk(flyter(b,-11.3,.8304,10.,.64),'2f7fb0',fase=-1)
    b.draw('Kajakker',0,0,0)
    kjølvann('Kjølvann • kajakk',-13.8,.8087,24.,5.2,.7,14,.64,.45)
    kjølvann('Kjølvann • kajakk',-11.3,.8304,10.,5.2,.7,14,.64,.45)
    b = Deler()
    for u,top,turn,hette,bøye in ((.6,.909,150.,'f0641e',False),(1.9,.937,20.,'f2e33c',False),(2.6,.892,200.,'e8437a',False),(-1.5,.9,175.,'f2e33c',False),(4.6,.968,130.,'3fb7d6',False),
                                  (-8.4,.944,40.,'e8437a',False),(2.9,.79,25.,'f0641e',True),(4.2,.803,30.,'f2e33c',True)):
        svømmer(flyter(b,u,top,turn,.62),hette,bøye)
    b.draw('Badende i vannet',0,0,0)
    b = Deler()
    for u,top,turn,farge in ((-3.19,.723,20.,'f0641e'),(-2.38,.748,142.,'e2de35'),(.66,.757,203.,'da386f')):
        svømmer(flyter(b,u,top,turn,.57),farge,r=Random(round(top*1000)))
    b.draw('Loke • svømmetur',0,0,0)
    b = Deler()
    for u,top,turn,farge,fase in ((-5.93,.917,28.,'edaa21',1),(-3.51,.887,33.,'c8402f',-1)):
        kajakk(flyter(b,u,top,turn,.58),farge,Random(162+fase),fase)
        kjølvann('Kjølvann • kajakk',u,top,turn,5.2,.7,14,.58,.39)
    b.draw('Kajakker • Sørenga',0,0,0)
    b = Deler()
    isfjell(flyter(b,4.05,.632,24.,.19))
    b.draw('Isfjellet utenfor operaen',0,0,0)
    b = Deler()
    for u,top,turn,hann in ((-17.6,.888,20.,True),(-16.7,.896,35.,False),(-18.2,.9,10.,True),(-17.2,.909,28.,False),(-16.1,.887,40.,True)):
        ærfugl(flyter(b,u,top,turn,.75),hann)
    b.draw('Ærfugl',0,0,0)
    b = Deler()
    for u,top,h,turn in ((-9.6,.73,6.,20.),(-3.89,.745,7.,160.),(18.,.77,7.,200.),(-19.,.8,5.,40.),(1.2,.86,5.,15.),(11.,.86,8.,140.)):
        x, d = sjø(u,top)
        måke(b,x,d,waterline+mål*h,radians(turn),.68)
    b.draw('Måker over fjorden',0,0,0)


strandbrygga()
badstuene()
på_fjorden()

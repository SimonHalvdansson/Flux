"""Bjørvika, across the water towards the opera, Barcode and the wooded ridge."""
import numpy as np
import random
from hillside import aim_camera, bevel, color, key, moments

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

def curtain(bl,br,tr,tl,bays,levels=2,posts=.052):
    mesh('Fjord glazing',[bl,br,tr,tl],[(0,1,2,3)],glazing)
    # Return the glass fins into the gallery, normal to each frontage.
    offset = up.cross(br-bl).normalized()*.173
    for i in range(bays+1):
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
curtain(C,G,J-up*.579,I-up*.579,9,3,.063)
curtain(W-up*W.z,base_a,A-up*.38,W-up*.38,8,3)
curtain(G,N,xyz(13.46,8.86,3.13),J-up*.58,4,2)
curtain(M-up*M.z,N-up*N.z,N,M,9,1)
stop = T.lerp(V,.239)
curtain(stop-up*.25,F,V-up*.25,stop-up*.243,6,1,.048)
curtain(F,M,M,V-up*.245,4,1,.047)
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

def office(x,d,w,l,h,turn,floors,bays,finish,style):
    u,v = xyz(cos(turn),sin(turn),0), xyz(-sin(turn),cos(turn),0)
    anchor = xyz(x,d,.152)
    storey = h/floors
    body = GeometryBatch()
    def panel(a,b,z,dx,dy,dz,mat):
        body.panel(anchor+u*a+v*b+up*z,u*(.5*dx),v*(.5*dy),up*(.5*dz),mat)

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
    body.flush('Barcode • '+style)

# Offset spines of white concrete, tinted glazing and recessed timber fins.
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
    office(*specs)

# Continue the street beyond both panoramic edges without changing the
# placement of the portrait trees and hillside cottages.
street_state = rng.getstate()
office(-21.41,21.28,3.16,2.92,3.72,-.27,8,8,'Ocean','glass')
office(-19.93,13.73,3.85,2.58,2.68,-.28,6,9,'Umber','wood')
office(21.59,20.59,3.33,2.84,4.63,-.38,10,9,'Mill aluminium','marble')
office(21.89,15.28,3.18,2.72,2.84,-.28,6,8,'Ocean','glass')
office(25.25,20.28,3.06,2.87,3.84,-.32,8,8,'Champagne','wood')
office(-25.38,20.67,3.45,2.83,4.41,-.37,10,9,'Mill aluminium','marble')
office(25.33,15.11,2.98,2.85,3.21,-.28,7,7,'Umber','wood')
office(-24.02,14.27,3.18,3.02,3.82,-.28,8,6,'Ceramic','stack')
office(-27.69,14.65,3.06,2.87,2.96,-.29,7,8,'Ocean','glass')
for specs in [
    (-29.52,20.82,3.72,3.25,4.73,-.25,10,8,'Umber','wood'),
    (-33.62,21.41,3.42,3.81,3.18,-.28,7,8,'Sand white','stack'),
    (-38.09,20.69,4.19,2.78,4.41,-.21,9,9,'Ocean','glass'),
    (-42.56,19.86,3.67,3.22,3.52,-.18,8,8,'Champagne','wood'),
    (-46.86,19.31,3.91,2.68,3.65,-.23,8,9,'Ceramic','glass'),
    (-32.41,15.12,4.24,3.82,2.38,-.19,5,9,'Mill aluminium','marble'),
    (-37.89,14.55,4.86,3.09,3.03,-.23,7,10,'Umber','wood'),
    (-43.12,14.67,4.13,2.92,2.74,-.06,6,9,'Titanium','glass'),
    (29.47,21.78,3.53,3.12,4.07,-.25,9,8,'Sand white','stack'),
    (33.22,21.05,3.1,3.53,3.57,-.25,8,7,'Ocean','glass'),
    (37.17,21.31,3.82,3.12,4.49,-.21,10,8,'Umber','wood'),
    (41.94,21.17,4.64,3.04,3.88,-.25,8,9,'Mill aluminium','marble'),
    (46.83,20.04,3.48,2.94,3.62,-.14,8,8,'Champagne','glass'),
    (30.35,15.16,4.68,3.35,2.91,-.17,6,10,'Ceramic','glass'),
    (35.88,14.91,4.06,3.34,3.72,-.18,8,9,'Sand white','stack'),
    (40.74,15.61,3.81,3.89,2.64,-.09,6,8,'Umber','wood'),
    (45.62,15.34,4.69,3.92,2.81,-.12,6,9,'Ocean','glass'),
]:
    office(*specs)
rng.setstate(street_state)

# The hillside starts immediately behind the offices, with broad stands of
# birch below the crest and a lower saddle towards the opening of the fjord.
group('10  •  Ekeberg')
def elevation(x,d):
    climb = max(0,min(1,(d-26.1)/11))
    height = 4.19+1.731*exp(-.009*(x-11)**2)+1.163*exp(-.014*(x+24)**2)
    height += .318*sin(.33*x)+.106*sin(.88*x)
    return height*(.139+.861*climb)+.083*sin(.89*x+.55*d)+.062*sin(.36*x-.89*d)
surface('Hillside earth','425346',texture=('2c413b',(.46,.31,.47),.017))
grid_mesh('Wooded ridge',384,44,lambda i,j:xyz(i*.3-57.6,26.1+j*.25,
          elevation(i*.3-57.6,26.1+j*.25)),'Hillside earth')
surface('Close spruce','30483d',.9)
surface('Distant spruce','374b47',.86)
surface('Canopy','43553b',.86)
surface('Gilt leaves','57603e',.81)
surface('High birch','4d5f41',.86)
surface('Pine ridge','303f3d')

def mist(mat,amount):
    tree=material(mat).node_tree
    blend = tree.nodes.new('ShaderNodeMixShader')
    blend.inputs[0].default_value = amount
    veil = tree.nodes.new('ShaderNodeEmission')
    tints = dict(dawn='b898a8',evening='8e9ba6',dusk='766582',night='3f4b69',day='a2bacd')
    for frame,phase in moments:
        key(veil.inputs[0],'default_value',color(tints[phase]),frame)
    tree.links.new(tree.nodes['Principled BSDF'].outputs[0],blend.inputs[1])
    tree.links.new(veil.outputs[0],blend.inputs[2])
    tree.links.new(blend.outputs[0],tree.nodes['Material Output'].inputs[0])

for m in ('Hillside earth','Close spruce','Distant spruce','Canopy','Gilt leaves','High birch','Pine ridge'):
    mist(m,.461)
    material(m).node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12
forest = GeometryBatch()
growth = random.Random(31458)
def tree_top(x,d,h,spruce=False):
    base = xyz(x,d,elevation(x,d)-h*.215)
    stand = sin(x*.44+d*.79)+.62*cos(x*.89-.48*d)+.27*sin(d*.97-x*1.14)
    if spruce:
        mat = 'Close spruce' if stand<-.44 else 'Distant spruce' if stand<.79 else 'Pine ridge'
    else:
        mat = 'Canopy' if stand<.31 else 'High birch' if stand<1.23 else 'Gilt leaves'
    # Pin the crown to its lower ring. A compact round cap and a ragged
    # whorl partway up the spruce break the triangular silhouette at the crest.
    radii = [(.05,.29),(.46,.147),(.39,.207),(.96,.014)] if spruce else [
             (.03,.32),(.5,.52),(.817,.416),(.946,.228)]
    vs,fs = [],[]
    h *= .93 + .073*sin(.64*x+.9*d)
    orientation = growth.random()*pi
    lean = growth.uniform(-.11,.11)
    for j,(z,r) in enumerate(radii):
        for k in range(5):
            a = k*2*pi/5+.21*j+orientation
            radius = r*growth.uniform(.91,1.16)
            vs.append(base+xyz(radius*cos(a)+z*lean,radius*sin(a),z*growth.uniform(.96,1.057))*h)
            if j:
                p,q = 5*j+k,5*j+(k+1)%5
                fs.append((p-5,q-5,q,p))
    forest.append(vs,fs+[tuple(range(len(vs)-5,len(vs)))],mat)

# Individual needles would sparkle on a moving phone. Model the crowns
# and plant them in small stands, tapering off on the distant skyline.
for i in range(8600):
    x,d = growth.uniform(-54,54),growth.uniform(29.4,37.08)
    reach = .51+.49*min(1,(37.1-d)/2.72)
    h = growth.uniform(.351,.671)*reach
    tree_top(x,d,h,d>36.33 or growth.random()<.145)
for i in range(1375):
    x = i*.08-55+growth.uniform(-.048,.048)
    tree_top(x,37.1-growth.random()*.123,
             growth.uniform(.119,.276)*(.87+.21*sin(x*1.89)),True)
forest.flush('Oslo hills',True)

# The terraces stop below the forest line. Two softer northern ridges in
# the same far pass give the woods a receding silhouette behind Barcode.
for j,(name,depth,crest,tint,veil) in enumerate([
    ('Marka woodland',47.1,5.64,'415459',.625),
    ('Marka horizon',59.5,5.26,'445773',.793),
]):
    surface(name,tint,.87,texture=('304045',(.93,.86,1.37),.004))
    mist(name,veil)
    edge = random.Random(1229+j)
    tips = [edge.uniform(-.053,.143) for _ in range(1131)]
    def hillside(i,k):
        x = i*.114-64.41
        d = depth-5.+k*.8
        rolling = (1.13*cos(x*.136+j*2.67)+.49*sin(.291*x+2*j)
                   +.29*cos(.68*x+.501)+.175*sin(1.19*x+1.84*j))
        # Carry the wooded flank down behind the valley floor, including
        # the two saddles visible from the camera near the quay.
        slope = max(0., (6-k)/6)
        needles = tips[i] * max(0.,1.-.36*abs(k-6))
        return xyz(x,d,crest+rolling+needles-12*slope**2-.095*max(0,k-6)**2)
    grid_mesh('Oslo hills • '+name,1130,10,hillside,name)

# Houses picked out between the trees share the hill's atmospheric haze.
walls = ['958575','855545','aca194','b19a7f']
shingles = ['674846','8a5445','433c39']
surface('Hill lamp','ffae53',glow=1.8)
surface('Hill window','263345')
for m in walls+shingles+['Hill window','Hill lamp']:
    mist(m,.197)
for i in range(62):
    x = choose([-36,-25.6,-12.7,-3.15,.87,11.6,15.7,28.3,36.7]) + rand(-2,2)
    d = rand(33.33,36.29)
    z = elevation(x,d)+.067
    w,l,h = rand(.19,.387),rand(.25,.432),rand(.178,.318)
    slab(x,d,z+h*.36,w,l,h,choose(walls))
    for side in (-1,1):
        roof = slab(x,d+side*l*.26,z+.85*h,w+.027,l*.595,.039,choose(shingles))
        roof.rotation_euler.x = -.46*side
    for u in (-1,1):
        slab(x+u*w*.25,d-l*.507,z+h*.607,w*.192,.017,.086,choose(['Hill window','Hill lamp']))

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
            city_lamp(x-.21,10.73,.173,.872,'modern',1.45)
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
    plate('Roof terrace',[corner(*a,7.44) for a in corners],.094,'Titanium')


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

# Behind Barcode, the shorter painted buildings climb towards the
# forest. Build the older street fronts in three steps, seated on
# Ekeberg's ground profile. A blue glass tower punctuates the station end.
from city_districts import District

group('12  •  Above Bjørvika')
office(-7.22,25.04,1.94,2.36,7.48,-.43,22,7,'Ocean','glass')
# The hotel's recessed top floor has a silver roof and paired aerials.
for z,w,l,h,m in ((7.835,1.69,2.03,.28,'Office blue'),(8.017,1.77,2.14,.092,'Mill aluminium'),
                  (8.139,.83,1.37,.174,'Slate')):
    box(xyz(-7.22,25.04,z),(w,l,h),m,.007,-.43-yaw)
for x in (-7.436,-7.214):
    rod(xyz(x,25.11,8.19),xyz(x,25.11,8.661),.018,'Titanium',.009,n=5)
office(-9.76,25.02,2.18,2.14,5.34,-.37,15,7,'Mill aluminium','marble')
office(13.4,25.57,2.18,2.49,5.58,-.312,15,6,'Ocean','stack')
office(16.3,25.8,2.13,2.48,6.25,-.329,18,7,'Champagne','wood')
office(-26.38,25.32,2.94,2.48,5.48,-.32,14,6,'Ceramic','marble')
office(30.92,25.53,2.24,2.03,5.665,-.238,16,6,'Ocean','glass')
for i,(d,haze) in enumerate(((26.27,.083),(29.65,.141),(32.42,.229))):
    lane = District('Oslo • Grønlikaia',1848+i,haze)
    pick = lane.rng
    x = -47.
    while x < 47:
        w = pick.uniform(1.34,2.89)*(1.-i*.142)
        mid = x+w/2
        x += w+pick.uniform(.012,.162)
        if i==0 and any(a-w/2 < mid < b+w/2 for a,b in
                        ((-27.9,-24.5),(-11.1,-5.84),(11.86,17.66),(29.41,32.32))):
            continue
        if i==1 and abs(mid-9.13)<w/2+.71:
            continue
        s = d+.43*sin(mid*.77+i)
        base = .15 if i==0 else elevation(mid,s)-.59
        floors = pick.choice((6,7,8,9)) if i==0 else pick.choice((4,5,6))
        tall = .49*floors if i==0 else .55+floors*(.45-.065*i)
        # Fit the rotated footprint, including eaves, between its two
        # neighbours. Keep the existing rhythm of windows and dormers.
        angle = .151*sin(mid*.463)-.055
        depth = 1.56-.17*i
        fit = (w-.054)/(w*cos(angle)+depth*abs(sin(angle)))
        bays = max(2,round(w*floors/(tall*.82)))
        lane.house(mid,s,base,w*fit,depth*fit,tall,floors,
                   pick.choice(('redbrick','brick','rose','cream','white','ochre','sage','stone')),
                   pick.choice(('zinc','copper','slate','redtile','tile','slate')),
                   angle,bays=bays,
                   style=pick.choice(('hip','gable','hip','flat')), dormers=(i==0))
    if i==1:
        lane.lantern(9.13,d,elevation(9.13,d)-.49,4.652,1.286,'redbrick',rot=.14)

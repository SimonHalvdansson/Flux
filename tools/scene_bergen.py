"""Bergen: Bryggen across Vågen from above Strandkaien, with Fløyen climbing behind it.

The wharf has its own axes. u runs along the quay to the right, w inland from its edge.
The fish market closes the harbour on the right, Byfjorden opens on the left.
"""
from bisect import bisect
from math import cos, degrees, floor, hypot, pi, radians, sin
from random import Random

from mathutils import Vector, noise

from country_homes import Frame, finish
from hillside import aim_camera, color, foliage, key, moments

pitch, distance, target = 9.8, 205., 5.9
eye = radians(pitch)
aim_camera(xyz(0., -distance*cos(eye), target+distance*sin(eye)), pitch, 430.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd

lens = bd.Lens()
turn = -14.
ca, sa = cos(radians(turn)), sin(radians(turn))
kaihøyde = .62
flatt = kaihøyde+.014                          # top of the paving


def kai(u, w):
    return u*ca-w*sa, u*sa+w*ca


def lokal(x, d):
    return x*ca+d*sa, d*ca-x*sa


def glatt(a, b, x):
    t = max(0.,min(1.,(x-a)/(b-a)))
    return t*t*(3-2*t)


def kurve(points):
    """Eased interpolation through (x, value) pairs."""
    xs = [p[0] for p in points]
    def at(x):
        i = max(1,min(len(xs)-1,bisect(xs,x)))
        (a,p),(b,q) = points[i-1],points[i]
        return p+(q-p)*glatt(a,b,x)
    return at


# --- Finishes ----------------------------------------------------------------------------

def flate(name, lys, mørk, ru=.7, skala=(1.5,1.5,2.1), relieff=.012, metall=0.):
    return surface(name,lys,ru,metall,(mørk,skala,relieff))


def kledning(name, lys, mørk, bord=.088):
    """Painted weatherboards. The lap shadow follows the height and turns every corner."""
    m = surface(name,lys,.6,texture=(mørk,(2.7,2.7,.62),.003))
    nt = m.node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']
    split = new('ShaderNodeSeparateXYZ')
    link(new('ShaderNodeNewGeometry').outputs['Position'],split.inputs[0])
    rows, lap = new('ShaderNodeMath'), new('ShaderNodeMath')
    rows.operation, lap.operation = 'DIVIDE', 'FRACT'
    rows.inputs[1].default_value = bord
    link(split.outputs['Z'],rows.inputs[0])
    link(rows.outputs[0],lap.inputs[0])
    ramp = new('ShaderNodeValToRGB')
    a, b = ramp.color_ramp.elements
    a.position, b.position = .1, .3
    a.color, b.color = (.34,.31,.33,1.), (1.,1.,1.,1.)
    link(lap.outputs[0],ramp.inputs[0])
    mix = new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = .8
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])


def rute(name, glass, lys, styrke, kveld=.3):
    """Dark glass by day, a lit room behind it from the evening on."""
    nt = surface(name,glass,.2).node_tree
    bs = nt.nodes['Principled BSDF']
    if styrke:
        rom = nt.nodes.new('ShaderNodeTexNoise')
        rom.inputs['Scale'].default_value = 3.1
        nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],rom.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        a, b = ramp.color_ramp.elements
        a.position, b.position = .3, .66
        a.color, b.color = color(lys,.45), color(lys)
        nt.links.new(rom.outputs['Fac'],ramp.inputs[0])
        nt.links.new(ramp.outputs[0],bs.inputs['Emission Color'])
        for frame,phase in moments:
            level = dict(dawn=kveld,day=.02,evening=kveld,dusk=.85,night=1.)[phase]
            key(bs.inputs['Emission Strength'],'default_value',styrke*level,frame)


def heller(name, b, l):
    """Flagstones laid along the wharf, large enough to read from this low angle."""
    nt = material(name).node_tree
    bs = nt.nodes['Principled BSDF']
    sett, legg = nt.nodes.new('ShaderNodeTexBrick'), nt.nodes.new('ShaderNodeVectorRotate')
    legg.rotation_type = 'Z_AXIS'
    legg.inputs['Angle'].default_value = yaw-radians(turn)
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],legg.inputs['Vector'])
    nt.links.new(legg.outputs[0],sett.inputs['Vector'])
    for key_,value in (('Scale',1.),('Brick Width',b),('Row Height',l),('Mortar Size',.018),('Mortar Smooth',.3),
                       ('Color1',color('fffaf2')),('Color2',color('bdb5ad')),('Mortar',color('77706b'))):
        sett.inputs[key_].default_value = value
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = .8
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    nt.links.new(sett.outputs['Color'],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])


def våt(name):
    """Rain left in the hollows of the paving."""
    nt = material(name).node_tree
    hollow, wet = nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeMapRange')
    hollow.inputs['Scale'].default_value = .34
    hollow.inputs['Detail'].default_value = 3.
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],hollow.inputs['Vector'])
    for key_,value in (('From Min',.5),('From Max',.62),('To Min',.52),('To Max',.19)):
        wet.inputs[key_].default_value = value
    nt.links.new(hollow.outputs['Fac'],wet.inputs[0])
    nt.links.new(wet.outputs[0],nt.nodes['Principled BSDF'].inputs['Roughness'])


def dis(names, begin, far, strength):
    """Cool air in front of the mountainside. It keeps the wharf clear of the slope."""
    for name in names:
        nt = material(name).node_tree
        new, link = nt.nodes.new, nt.links.new
        depth = new('ShaderNodeVectorMath')
        depth.operation = 'DOT_PRODUCT'
        depth.inputs[1].default_value = xyz(0,1,0)
        link(new('ShaderNodeNewGeometry').outputs['Position'],depth.inputs[0])
        fade = new('ShaderNodeMapRange')
        fade.inputs['From Min'].default_value, fade.inputs['From Max'].default_value = begin, far
        fade.inputs['To Max'].default_value = strength
        link(depth.outputs['Value'],fade.inputs[0])
        air, mix = new('ShaderNodeEmission'), new('ShaderNodeMixShader')
        for frame,phase in moments:
            key(air.inputs[0],'default_value',color(bd.AIR[phase]),frame)
        out = nt.nodes['Material Output'].inputs['Surface']
        link(fade.outputs[0],mix.inputs[0])
        link(out.links[0].from_socket,mix.inputs[1])
        link(air.outputs[0],mix.inputs[2])
        link(mix.outputs[0],out)


for name,lys,mørk in (('Bryggerød','93302a','6b1f1d'),('Dypbrun','71382c','4b231e'),('Okergul','cf9440','a06b2b'),
                      ('Oker','bf7631','935221'),('Kalkhvit','ece5d6','cbbfad'),('Rustrød','a8432c','7c2b20'),
                      ('Tjære','4a3a33','2e2624')):
    kledning(name,lys,mørk)
for name,lys,mørk,ru in (('Hvitmalt','f4efe3','ddd4c4',.55),('Skygge','2c2726','1c1a1b',.9),('Grønn dør','3f5a4b','263a31',.5),
                         ('Blå dør','48637a','2f4458',.5),('Rød dør','7d2c25','561c1b',.5),('Granitt','b9b2a6','88817a',.7),
                         ('Kobber','6f9c8c','47705f',.55),('Puss • krem','d3bb8c','b0935f',.75),('Puss • hvit','e4ded1','c4bbaa',.75),
                         ('Puss • rosa','d8a68e','b9816b',.75),('Puss • gul','ddb463','b98a3d',.75),('Puss • grå','b3b4ae','8d8f8b',.75),
                         ('Skorstein','8d6555','664338',.8),('Betong','c4bdae','9f978a',.8),('Berg','8b8a86','5e5f5e',.85),('Bygrunn','8d8780','66625f',.8)):
    flate(name,lys,mørk,ru)
flate('Eik','8a5a36','5d3a25',.55,(3.,3.,14.))
flate('Jern','3a3c42','24262b',.45,metall=.4)
flate('Messing','d0a04a','94692f',.35,metall=.5)
for name,lys,mørk,rad in (('Teglpanne','b8553a','81382a',.105),('Gammel panne','96493a','653029',.105),('Mørk panne','6d4038','472a29',.105),
                          ('Skifer','4d5968','323c49',.09),('Rød teglstein','a4492f','7a3022',.062),('Mørk tegl','85483a','5e3028',.062),
                          ('Gul teglstein','cda667','a57d45',.062)):
    city_bond(flate(name,lys,mørk,.62),course=rad)
for name,lys,mørk in (('Kaistein','a8a196','78726c'),('Gråstein','a09b91','6d6964'),('Lys stein','c8bda9','9d917e'),
                      ('Kleber','959a92','686e6b')):
    city_bond(flate(name,lys,mørk,.76),True)
flate('Brolagt','77716e','544f4f',.5)
heller('Brolagt',.62,.4)
våt('Brolagt')
rute('Rute • varm','453e3d','ff8a28',1.7,.62)
rute('Rute • gyllen','43454a','ffa038',1.35,.34)
rute('Rute • gardin','574a44','d8702f',.8,.16)
rute('Rute • mørk','33404d','ffffff',0.)
rute('Rute • himmel','566c82','ffffff',0.)
lyse = ('Rute • varm','Rute • varm','Rute • gyllen','Rute • gyllen','Rute • gardin','Rute • mørk','Rute • himmel','Rute • mørk')
surface('Lyktelys','ffbd66',glow=5.)

# --- Small parts -------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x-w/2,d,z),(x+w/2,d,z),(x+w/2,d,z+h),(x-w/2,d,z+h)],mat)


def plate(f, points, tykk, mat):
    """A slab on a flat face whose corners run anticlockwise seen from outside."""
    p = [Vector(q) for q in points]
    n = (p[1]-p[0]).cross(p[-1]-p[0]).normalized()*tykk
    k = len(p)
    f.shape(p+[q+n for q in p],[tuple(reversed(range(k))),tuple(range(k,2*k))]
            +[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mat)


def saltak(f, b, e, r, d0, d1, mat, ut=.07, tykk=.05):
    """Gable roof over a house of width b, with the ridge running inland."""
    k = 1+2*ut/b
    for s in (-1,1):
        p = [(s*b/2*k,d0,e+r-r*k),(s*b/2*k,d1,e+r-r*k),(0,d1,e+r),(0,d0,e+r)]
        plate(f,p if s>0 else p[::-1],tykk,mat)


def pyramide(f, x, d, z, b, l, h, mat, topp=0.):
    a = [(x+s*b/2,d+t*l/2,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    c = [(x+s*b/2*topp,d+t*l/2*topp,z+h) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    f.shape(a+c,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],mat)


def valm(f, b, l, z, h, mat, ut=.08):
    """Hipped roof on a plan centred on the frame, ridge along x."""
    a, c, r = b/2+ut, l/2+ut, max(.02,b/2-l/2)
    f.shape([(-a,-c,z),(a,-c,z),(a,c,z),(-a,c,z),(-r,0,z+h),(r,0,z+h)],
            [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],mat)


def gavl(b, e, r):
    return [(-b/2,0),(b/2,0),(b/2,e),(0,e+r),(-b/2,e)]


def vindu(f, x, z, w, h, lys, ramme='Hvitmalt', spr=(1,2), t=.034):
    """Small-paned casements on the front of a frame, sill at z."""
    panel(f,x,-.008,z,w,h,lys)
    for s in (-1,1):
        f.box(x+s*(w+t)/2,-.014,z+h/2,t,.052,h+2*t,ramme)
        f.box(x,-.016,z+h/2+s*(h+t)/2,w,.056,t,ramme)
    for i in range(1,spr[0]+1):
        f.box(x-w/2+w*i/(spr[0]+1),-.012,z+h/2,.017,.022,h,ramme)
    for j in range(1,spr[1]+1):
        f.box(x,-.011,z+h*j/(spr[1]+1),w,.02,.015,ramme)


def lite_vindu(f, x, z, w, h, lys, ramme):
    if ramme: panel(f,x,-.011,z-.02,w+.05,h+.045,ramme)
    panel(f,x,-.022,z,w,h,lys)


def spissbue(f, x, z, w, h, lys, ramme='Lys stein', d=0.):
    """Pointed church window with a pale surround."""
    for k,mat in ((1.32,ramme),(1.,lys)):
        a, y = w*k/2, d-(.012 if k>1 else .024)
        top = z+h+(k-1)*w*.7
        f.face([(x-a,y,z-(k-1)*.12),(x+a,y,z-(k-1)*.12),(x+a,y,z+h*.62),(x+.62*a,y,z+h*.62+(top-z-h*.62)*.62),
                (x,y,top),(x-.62*a,y,z+h*.62+(top-z-h*.62)*.62),(x-a,y,z+h*.62)],mat)


def dør(f, x, w, h, blad, ramme='Hvitmalt'):
    panel(f,x,-.007,0.,w,h*.78,blad)
    panel(f,x,-.007,h*.81,w,h*.19,'Rute • gyllen')
    for s in (-1,1):
        f.box(x+s*(w+.05)/2,-.016,h/2,.05,.07,h+.04,ramme)
    f.box(x,-.016,h*.795,w,.05,.03,ramme)
    f.box(x,-.026,h+.03,w+.16,.1,.06,ramme)
    f.box(x,-.1,.03,w+.1,.2,.06,'Granitt')


def lykt(x, d, z, h, watt=0., tone='ffc27c', arm=0., hode=1.):
    """A small iron lamp post. Only the brighter ones light the ground."""
    f = Frame('Lykter',x,d,z)
    f.tube((0,0,-.05),(0,0,.16*h),.034*h,'Jern',.022*h,5)
    f.tube((0,0,.16*h),(0,0,.86*h),.019*h,'Jern',.013*h,5)
    for s in ((-1,1) if arm else (0,)):
        if s: f.tube((0,0,.82*h),(s*arm,0,.84*h),.01*h,'Jern',n=4)
        f.tube((s*arm,0,.84*h),(s*arm,0,.95*h),.036*h*hode,'Lyktelys',.056*h*hode,6)
        f.tube((s*arm,0,.95*h),(s*arm,0,1.02*h),.07*h*hode,'Jern',.008*h,6)
    if watt:
        lamp('Gatelykt',f.p(0,-.06*h,.9*h),watt,.2*h,tone)


def flagg(f, x, d, z, h, stang=0.):
    """The Norwegian flag flying to the right of its staff."""
    if stang:
        f.tube((x,d,z-stang),(x,d,z+h*1.12),.016*(1+stang*.3),'Hvitmalt',.008,5)
    b = h*22/16
    k = h/16
    for d1,mat,rects in ((-.008,'ba2f35',[(0,0,22,16)]),(-.014,'f2efe8',[(6,0,4,16),(0,6,22,4)]),(-.02,'233a69',[(7,0,2,16),(0,7,22,2)])):
        for a,c,p,q in rects:
            for s in (1,-1):
                pts = [(x+(a+i*p)*k,d+s*d1+.05*b*sin(5.*(a+i*p)/22),z+(c+j*q)*k-.012*(a+i*p)*k*3) for i,j in ((0,0),(1,0),(1,1),(0,1))]
                f.face(pts[::s],mat)

# --- Water and terrain -------------------------------------------------------------------

group('10  •  Vågen')


def bølge(x, d):
    z = .021*sin(.39*x+1.3*d+.6*sin(.3*d))+.012*sin(1.1*x-1.9*d+.8*sin(.5*d))
    return z+.0065*sin(2.2*x+4.3*d)+.003*sin(3.7*x-8.1*d+cos(2.*x))


def basseng(name, near, far, nx, ny, left, right):
    def point(i, j):
        d = near+(far-near)*j/ny
        x = (left+(right-left)*i/nx)*(distance+d)/distance
        return xyz(x,d,bølge(x,d))
    grid_mesh(name,nx,ny,point,'Fjord')


basseng('Vågen',-46.,11.,200,280,-31.,29.)
basseng('Byfjorden',11.,50.,54,104,-31.,-12.)

strand = kurve([(2,-19.6),(8,-18.9),(16,-18.),(28,-17.6),(40,-18.6),(50,-19.5)])
# The skyline of Fløyen in frame metres: right of the centre, above the centre.
kam = kurve([(-26,-.4),(-17,0.),(-15.2,1.5),(-13.2,3.2),(-11,4.6),(-8.6,5.55),(-6,6.1),(-3.4,6.4),(-.6,6.65),(2.3,6.65),
             (3.6,6.2),(4.9,5.2),(6.3,3.9),(7.8,2.5),(9.6,1.3),(12,.5),(16,.3),(26,.3)])
fot, topp = 15.2, 33.5
_topp = {}


def toppen(u):
    """Height of the ridge above the wharf at u, solved from the profile in the frame."""
    i = floor(u)
    def solve(n):
        if n not in _topp:
            x, d = kai(n,topp)
            z = 6.
            for _ in range(3):
                z = lens.at(0.,.5-kam(x*lens.scale(d,z))/lens.rise,d)[1]
            _topp[n] = z
        return _topp[n]
    return solve(i)*(1-u+i)+solve(i+1)*(u-i)


def land(x, d):
    u, w = lokal(x,d)
    t = (w-fot)/(topp-fot)
    h = toppen(u)-1.02
    if t < 0:
        z = kaihøyde+.4*glatt(8.,fot,w)
    elif t <= 1:
        z = 1.02+h*(.6*t+.4*glatt(0,1,t))
        # Spurs and gullies run down the slope and break the light on the forest.
        spor = noise.noise((.3*u+.05*w,.075*w,1.7))+.42*noise.noise((.77*u,.15*w,4.))
        z += h*.1*spor*sin(pi*t)**.7*glatt(.05,.4,t)
    else:
        z = 1.02+h-(9.*(t-1)**2+3.4*(t-1))*(1-glatt(9.,14.,u))
    z += .6*glatt(7.,13.,u)*glatt(24.,50.,d)
    return -1.+(z+1.)*glatt(-1.9,1.1,x-strand(d)) if w > 4 else z


def lia(u, w):
    x, d = kai(u,w)
    return x, d, land(x,d)


def bilde(x, d, z):
    """Position in the frame: metres right of the centre and above it."""
    s, top = lens.see(x,d,z)
    return s, (.5-top)*lens.rise


def grense(s):
    """The upper edge of the houses in frame metres."""
    return 4.05-.0145*(s+.2)**2


flate('Li','6f8b4a','40602f',.9,(.9,.9,1.3),.03)
flate('Skogbunn','33502f','20372a',.9,(1.2,1.2,1.6),.03)


def grunn():
    nx, ny = 196, 134
    vs, fs, ids = [], [], []
    for i in range(nx+1):
        a = -25.+56.*i/nx
        near = (4.4+a*sa)/ca
        for j in range(ny+1):
            d = near+(49.-near)*(j/ny)
            x = a*(1+.0048*max(0.,d))
            vs.append(xyz(x,d,land(x,d)))
            if i < nx and j < ny:
                k = i*(ny+1)+j
                fs.append((k,k+ny+1,k+ny+2,k+1))
                s, y = bilde(x,d,vs[-1].z)
                u, w = lokal(x,d)
                by = w<fot-.6 or s>8.8+.8*noise.noise((d,x,0.))
                if by and u < -10. and w > 5.6: by = False
                ids.append(0 if by else 2 if y>grense(s)-.3+.5*noise.noise((.4*x,.4*d,3.)) else 1)
    mesh('Bank',vs,fs,['Bygrunn','Li','Skogbunn'],True,ids)


grunn()

group('11  •  Kaien')


def belegg(u0, u1, w0, w1):
    """Level flagstones in the wharf axes, in tiles that keep their perspective in the phone model."""
    nx, ny = round((u1-u0)/1.6), round((w1-w0)/1.6)
    grid_mesh('Quay coping',nx,ny,lambda i,j: xyz(*kai(u0+(u1-u0)*i/nx,w0+(w1-w0)*j/ny),flatt),'Brolagt')


f = Frame('Kaimur',0.,0.,0.,turn)
for i in range(44):
    f.box(-20.1+i*.92,.2,kaihøyde-.055,.905,.46,.15,'Granitt')
for i in range(14):
    f.box(-19.235+i*2.93,2.2,-.24,2.93,3.9,1.5,'Kaistein')
f.box(-19.4,8.,-.2,2.2,9.,1.55,'Kaistein')
for i in range(28):
    f.box(-19.6+i*1.42,-.09,.08,.13,.13,1.12,'Tjære')
belegg(-20.5,19.7,.4,5.6)
finish()

# --- Bryggen -----------------------------------------------------------------------------

group('12  •  Bryggen')
front = 3.6
brygge = Frame('Bryggen',0.,0.,0.,turn)


def gård(u, b, e, r, vegg, list_, seed, *, lener=0., fag=4, inngang=1, tak='Teglpanne', heis=False):
    """A merchant's house, gable to the harbour. Eaves at e, the ridge r above them."""
    rng = Random(seed)
    g = brygge.child(u,front,kaihøyde)
    g.z = g.z+g.x*lener
    g.prism(gavl(b,e,r),0.,5.2,vegg)
    g.box(0,2.6,.06,b+.03,5.24,.12,'Granitt')
    saltak(g,b,e,r,-.13,5.3,tak)
    g.tube((0,-.13,e+r+.045),(0,5.3,e+r+.045),.05,tak,n=6)
    for s in (-1,1):
        g.box(s*(b/2-.03),-.012,e/2,.075,.045,e,list_)
        g.beam((s*(b/2+.07),-.1,e-r*.14/b-.02),(0,-.1,e+r-.02),.1,.07,list_)
    for z,h in ((e*.345,.03),(e*.68,.03),(e,.06)):
        g.box(0,-.022,z,b,.07,h,list_)
    step = (b-.22)/fag
    for k in range(fag):
        x = (k-(fag-1)/2)*step
        if k == inngang:
            dør(g,x,.31,.8,rng.choice(('Grønn dør','Blå dør','Rød dør','Eik')),list_)
        else:
            vindu(g,x,.3,step-.14,.5,rng.choice(lyse[:4]),list_,(2,1))
        for z,h in ((e*.4,e*.165),(e*.735,e*.155)):
            vindu(g,x,z,.255,h,rng.choice(lyse),list_)
    for x in (-.25,.25):
        vindu(g,x,e+.17,.24,.4,rng.choice(lyse),list_)
    vindu(g,0,e+r*.5,.2,.3,rng.choice(lyse),list_,(1,1))
    if heis:
        g.box(0,-.2,e+r*.81,.07,.52,.07,'Eik')
        g.tube((0,-.42,e+r*.8),(0,-.42,e+r*.62),.008,'Jern',n=4)
        g.box(0,-.42,e+r*.6,.05,.03,.07,'Jern')
    for d in ((1.5,3.7) if rng.random()<.5 else (2.4,)):
        g.box(rng.uniform(-.15,.15),d,e+r+.08,.24,.24,.52,'Rød teglstein')
    if rng.random()<.7:
        g.box(rng.choice((-.42,.42))*b,-.16,e*.33,.03,.3,.24,rng.choice(('Messing','Grønn dør','Blå dør')))
    # Two lower ranges run back from the wharf either side of the passage.
    for s in (-1,1):
        a = g.child(s*b*.255,5.2)
        w, h = b*.46, e*rng.uniform(.74,.84)
        a.prism(gavl(w,h,w*.62),0.,5.2,rng.choice(('Tjære','Dypbrun','Okergul','Rustrød')))
        saltak(a,w,h,w*.62,0.,5.25,rng.choice(('Teglpanne','Mørk panne')),.05)
    return g


def smau(u, b, h, lykt=False):
    """The boarded passage between two houses, with a lamp somewhere far in."""
    g = brygge.child(u,front,kaihøyde)
    g.box(0,2.9,h/2,b+.1,5.,h,'Tjære')
    if b > .25:
        panel(g,0,.392,0.,b,.95,'Rute • varm' if lykt else 'Skygge')
        g.box(0,.2,1.02,b+.1,.4,.1,'Eik')
    else:
        g.box(0,.32,h/2,b+.1,.1,h,'Skygge')


u = -9.5
for b,e,r,vegg,lener,gap,extra in (
        (2.12,3.02,2.05,'Bryggerød',.012,.17,dict(inngang=2)),
        (2.36,3.24,2.3,'Okergul',-.014,.15,dict(heis=True,tak='Gammel panne')),
        (1.86,2.72,2.02,'Dypbrun',.02,.34,dict(inngang=0,fag=3)),
        (2.36,3.36,2.42,'Kalkhvit',-.006,.15,dict(inngang=1)),
        (2.16,2.94,2.06,'Rustrød',.018,.32,dict(inngang=3,heis=True,tak='Gammel panne')),
        (2.44,3.28,2.44,'Oker',-.018,.14,dict(inngang=2,fag=5)),
        (1.96,2.86,2.16,'Bryggerød',.01,.16,dict(inngang=1,fag=3,tak='Mørk panne'))):
    g = gård(u+b/2,b,e,r,vegg,'Hvitmalt',round(97*u),lener=lener,**extra)
    if vegg == 'Kalkhvit':
        # Enhjørningsgården keeps its white unicorn above the second row of windows.
        g.box(0,-.1,e+.72,.3,.16,.05,'Messing')
        g.lump(0,-.17,e+.84,.15,.055,.075,'Hvitmalt',n=7)
        g.tube((.1,-.17,e+.86),(.18,-.18,e+1.02),.045,'Hvitmalt',.032,6)
        g.lump(.21,-.18,e+1.03,.055,.03,.035,'Hvitmalt',n=6)
        g.tube((.22,-.18,e+1.05),(.28,-.18,e+1.2),.011,'Messing',.003,4)
        for a,c in ((-.11,-.08),(-.07,-.02),(.08,.05),(.1,.17)):
            g.tube((a,-.17,e+.82),(c,-.17,e+.73),.018,'Hvitmalt',.012,4)
    u += b+gap
    smau(u-gap/2,gap,2.7,gap>.3)


def steingård(u, b, e, r, mur, kant, seed, *, trinn=False, karnapp=False, tak='Skifer'):
    """The same outline in brick and stone from after 1900, a storey taller."""
    rng = Random(seed)
    g = brygge.child(u,front-.04,kaihøyde)
    g.prism(gavl(b,e,r),0.,6.6,mur)
    g.box(0,-.02,.62,b+.02,.12,1.24,'Lys stein')
    g.box(0,-.05,1.26,b+.05,.2,.08,kant)
    saltak(g,b-.1,e,r-.1,.16,6.7,tak,.05)
    n = 3 if b<2.7 else 4
    step = (b-.3)/n
    for k in range(n):
        x = (k-(n-1)/2)*step
        rund = [(x+a*(step/2-.08),.72+(step/2-.08)*c) for a,c in ((-1,0),(-.8,.6),(-.31,.95),(.31,.95),(.8,.6),(1,0))]
        g.face([(rund[-1][0],-.088,.06),*((p,-.088,q) for p,q in reversed(rund)),(rund[0][0],-.088,.06)][::-1],
               'Rute • varm' if k!=1 else 'Grønn dør')
        for j,z in enumerate((1.5,2.42,3.3)):
            if z+.6 > e: continue
            vindu(g,x,z,.3,.56 if j<2 else .5,rng.choice(lyse),'Hvitmalt',(1,2))
            g.box(x,-.03,z+(.64 if j<2 else .58),.44,.08,.07,kant)
            g.box(x,-.04,z-.05,.42,.1,.045,kant)
    for z in (2.32,3.2,e):
        g.box(0,-.02,z,b+.02,.08,.045,kant)
    for x in (-.42,0.,.42):
        vindu(g,x,e+.22,.24,.46,rng.choice(lyse),'Hvitmalt')
        g.box(x,-.03,e+.75,.34,.07,.05,kant)
    vindu(g,0,e+r*.52,.22,.34,rng.choice(lyse),'Hvitmalt',(1,1))
    for s in (-1,1):
        if trinn:
            for k in range(6):
                q = (k+.5)/6
                g.box(s*(b/2)*(1-q)+s*.02,.06,e+r*q+.09,b/12+.05,.24,r/6+.2,mur)
                g.box(s*(b/2)*(1-q)+s*.02,.06,e+r*(q+1/12)+.13,b/12+.09,.3,.05,kant)
        else:
            g.beam((s*(b/2+.03),.05,e-.02),(0,.05,e+r+.07),.15,.27,kant)
            g.box(s*(b/2-.02),.03,e+.05,.26,.32,.2,kant)
    g.box(0,.05,e+r+.12,.24,.26,.2,kant)
    g.lump(0,.05,e+r+.31,.085,.085,.11,kant)
    if karnapp:
        g.prism([(-.42,1.42),(.42,1.42),(.42,3.12),(-.42,3.12)],-.26,.26,kant)
        for z in (1.56,2.42):
            for x in (-.2,.2):
                vindu(g.child(d=-.26),x,z,.26,.5,rng.choice(lyse[:5]),'Hvitmalt')
        pyramide(g,0,-.13,3.12,.92,.34,.26,'Kobber',.4)
    g.box(.3*b,3.,e+r*.6,.3,.5,1.1,'Rød teglstein')


for b,e,r,mur,kant,extra in ((2.56,4.1,2.2,'Rød teglstein','Lys stein',dict(karnapp=True)),
                             (2.3,3.9,2.2,'Mørk tegl','Lys stein',dict(tak='Teglpanne')),
                             (2.6,4.25,2.25,'Rød teglstein','Lys stein',dict(trinn=True)),
                             (2.36,3.95,2.1,'Mørk tegl','Lys stein',dict(karnapp=True))):
    steingård(u+b/2,b,e,r,mur,kant,round(53*u),**extra)
    u += b+.05
gård(u+1.2,2.2,2.62,1.9,'Okergul','Hvitmalt',18,inngang=2,tak='Mørk panne')
finish()


def kjøttbasaren():
    """The meat bazaar at the foot of Vetrlidsallmenningen, brick banded with white."""
    f = Frame('Kjøttbasaren',*kai(21.75,5.),kaihøyde,turn)
    b, l, h = 3.3, 2.4, 2.5
    for k in range(14):
        f.box(0,l/2,(k+.5)*h/14,b+(.02 if k%2 else 0),l+(.02 if k%2 else 0),h/14+.002,'Rød teglstein' if k%2==0 else 'Lys stein')
    for k in range(4):
        x = (k-1.5)*.77
        panel(f,x,-.02,.08,.5,.8,'Rute • varm')
        spissbue(f,x,1.35,.36,.72,'Rute • gyllen','Lys stein',-.02)
    for x in (-.95,.95):
        g = f.child(x,0,h)
        for k in range(5):
            w = 1.3*(1-k/5.4)
            g.box(0,.1,.11+k*.24,w,.22,.24,'Rød teglstein' if k%2==0 else 'Lys stein')
        lite_vindu(g,0,.3,.2,.34,'Rute • gyllen','Lys stein')
        saltak(g.child(0,.1),1.2,0.,1.,0.,l-.1,'Skifer',.03)
    f.child(0,l/2).box(0,0,h+.2,b,l*.4,.4,'Skifer')
    f.tube((-b/2,0,0),(-b/2,0,h+.7),.34,'Rød teglstein',n=10)
    f.tube((-b/2,0,h+.7),(-b/2,0,h+1.9),.42,'Kobber',.02,10)


kjøttbasaren()
finish()

# --- Bergenhus and Mariakirken -----------------------------------------------------------

group('13  •  Bergenhus')


def rosenkrantztårnet(f):
    """Grey rubble keep: a broad front, a higher tower behind and a copper cupola."""
    stein = 'Gråstein'
    f.box(0,1.35,2.,2.7,2.7,4.1,stein)
    f.box(.3,1.75,4.6,1.75,1.75,1.3,stein)
    for a,c,b,l in ((0,.06,2.86,.2),(0,2.66,2.86,.2),(-1.34,1.35,.2,2.7),(1.34,1.35,.2,2.7)):
        f.box(a,c,4.13,b,l,.2,'Granitt')
        n = 7
        for k in range(n):
            q = (k-(n-1)/2)/n
            f.box(a+q*b*(b>l),c+q*l*(l>b),4.31,.2,.2,.2,stein)
    f.box(.3,1.75,5.3,1.9,1.9,.12,'Granitt')
    pyramide(f,.3,1.75,5.36,1.8,1.8,.62,'Skifer',.32)
    f.tube((.3,1.75,5.95),(.3,1.75,6.28),.2,'Lys stein',n=8)
    f.lump(.3,1.75,6.34,.27,.27,.25,'Kobber',n=8,bands=4)
    f.tube((.3,1.75,6.5),(.3,1.75,6.95),.02,'Messing',.006,4)
    for x,z,w,h in ((-.8,.95,.2,.42),(.1,1.05,.2,.42),(.85,.9,.2,.42),(-.7,2.05,.24,.5),(.2,2.1,.24,.5),(.95,2.,.2,.42),
                    (-.8,3.15,.24,.5),(0.,3.2,.24,.5),(.8,3.15,.24,.5)):
        lite_vindu(f,x,z,w,h,'Rute • gyllen' if (x*10+z*7)%3<1.6 else 'Rute • mørk','Lys stein')
    g = f.child(.3,.87,4.13)
    for x in (-.4,.4):
        lite_vindu(g,x,.42,.2,.4,'Rute • varm','Lys stein')
    spissbue(f,-.1,.04,.42,.72,'Eik')
    s = f.child(1.35,1.35,0.,90.)
    for x,z in ((-.6,1.6),(.5,1.7),(-.5,2.9),(.6,2.8)):
        lite_vindu(s,x,z,.2,.42,'Rute • gyllen' if x>0 else 'Rute • mørk','Lys stein')


def håkonshallen(f):
    """The royal hall: steep slate between crow-stepped gables, tall pointed windows."""
    b, l, e, r = 5.4, 2.4, 2.45, 1.75
    f.box(0,l/2,-.2,b+.1,l+.1,.6,'Gråstein')
    g = f.child(b/2,l/2,0.,90.)
    g.prism(gavl(l,e,r),0.,b,'Gråstein')
    saltak(g,l,e,r,.2,b-.2,'Skifer',.04)
    for d in (.09,b-.09):
        for s in (-1,1):
            for k in range(7):
                q = (k+.5)/7
                g.box(s*l/2*(1-q),d,e+r*q+.12,l/14+.03,.24,r/7+.22,'Gråstein')
                g.box(s*l/2*(1-q),d,e+r*(q+1/14)+.2,l/14+.05,.28,.04,'Granitt')
        g.box(0,d,e+r+.24,.26,.26,.3,'Gråstein')
    for k in range(6):
        x = (k-2.5)*.82
        spissbue(f,x,1.02,.4,1.14,'Rute • gyllen' if k!=2 else 'Rute • varm')
        lite_vindu(f,x,.32,.16,.26,'Rute • mørk','Lys stein')
    s = f.child(b/2,l/2,0.,90.)
    for x in (-.5,.5):
        spissbue(s,x,1.05,.36,1.05,'Rute • varm')
    spissbue(s,0.,e+.2,.3,.62,'Rute • gyllen')


rosenkrantztårnet(Frame('Rosenkrantztårnet',*kai(-13.7,5.2),kaihøyde,turn))
håkonshallen(Frame('Håkonshallen',*kai(-17.6,7.4),kaihøyde+.1,turn))
f = Frame('Festningsmur',0.,0.,0.,turn)
for a,b in ((-19.4,-15.9),(-15.1,-11.8)):
    f.box((a+b)/2,4.2,kaihøyde+.34,b-a,.34,.7,'Gråstein')
    f.box((a+b)/2,4.2,kaihøyde+.71,b-a+.04,.42,.07,'Granitt')
f.box(-15.5,4.2,kaihøyde+.93,.95,.42,.2,'Gråstein')
panel(f,-15.5,4.3,kaihøyde,.8,.84,'Eik')
flagg(f,-11.6,5.,kaihøyde+2.6,.62,2.6)


def mariakirken(f):
    """Bergen's oldest church: two square towers with slated spires, the nave behind."""
    stein = 'Kleber'
    g = f.child(0,.9)
    g.prism(gavl(1.95,2.3,1.35),0.,4.2,stein)
    saltak(g,1.95,2.3,1.35,.1,4.3,'Skifer',.08)
    for s in (-1,1):
        g.prism([(s*.95-.34,0),(s*.95+.34,0),(s*.95+.34,1.35 if s>0 else 1.75),(s*.95-.34,1.75 if s>0 else 1.35)],.2,3.6,stein)
        t = f.child(s*.86,.55)
        t.box(0,0,2.25,1.12,1.12,4.5,stein)
        for z in (1.5,3.02,4.46):
            t.box(0,0,z,1.2,1.2,.07,'Lys stein')
        pyramide(t,0,0,4.5,1.26,1.26,.42,'Skifer',.74)
        pyramide(t,0,0,4.92,.93,.93,1.75,'Skifer',.02)
        t.tube((0,0,6.6),(0,0,7.02),.022,'Messing',.008,5)
        t.lump(0,0,6.7,.06,.06,.06,'Messing',n=6)
        for a in (0.,90.,-90.):
            w = t.child(turn=a).child(d=-.56)
            for x in (-.2,.2):
                spissbue(w,x,3.3,.24,.8,'Rute • varm' if a==0. else 'Skygge')
            lite_vindu(w,0.,2.15,.14,.4,'Rute • mørk','Lys stein')
    f.box(0,.7,1.5,.7,.5,3.,stein)
    spissbue(f.child(d=.45),0.,0.,.46,.95,'Eik')
    spissbue(f.child(d=.45),0.,1.5,.36,.9,'Rute • gyllen')
    f.prism([(-.4,3.),(.4,3.),(0.,3.62)],.45,.5,stein)
    s = f.child(1.3,3.,0.,90.)
    for x in (-1.2,-.4,.4,1.2):
        spissbue(s,x,.4,.24,.66,'Rute • gyllen')


kx, kd = -7.6, 19.6
mariakirken(Frame('Mariakirken',kx,kd,land(kx,kd)-.05,turn+3.))
finish()

# --- The slope ---------------------------------------------------------------------------

group('14  •  Fjellsiden')
for name,lys,mørk in (('Hus • hvit','f4f0e6','ddd6c8'),('Hus • krem','e7d3a8','c9ad7c'),('Hus • oker','cf9a4c','a87433'),
                      ('Hus • rød','9e3f31','76291f'),('Hus • grå','a9b3b4','838d90'),('Hus • blå','8fabbd','6b889c'),
                      ('Hus • rosa','d9a48c','b8806a'),('Hus • grønn','8fa287','6c8067')):
    kledning(name,lys,mørk,.07)
for name,lys,mørk in (('Hustak • tegl','ad573f','7d3a29'),('Hustak • mørk','4e4c51','353539'),('Hustak • rød','c06a4a','8f4730')):
    city_bond(flate(name,lys,mørk,.68),course=.07)
flate('Grunnmur','8f8a82','67635f',.8)
flate('Vei','8a857f','66625f',.7)
farger = (('Hus • hvit',)*13+('Hus • krem',)*3+('Hus • oker',)*2+('Hus • rød',)*2
          +('Hus • grå','Hus • blå','Hus • rosa','Hus • grønn'))
taktyper = ('Hustak • tegl','Hustak • tegl','Hustak • rød','Hustak • mørk','Hustak • mørk')

opptatt = [(kx+.6,kd+2.,3.2)]


def ledig(x, d, r):
    return all(hypot(x-a,d-c) > r+q for a,c,q in opptatt)


# Fløibanen climbs from behind the wharf to the top station in one straight line.
bunn, topp_ = (-2.3,17.), (2.35,33.2)


def bane(s):
    """Point on the funicular track, s from 0 at the bottom to 1 at the top."""
    x, d = bunn[0]+(topp_[0]-bunn[0])*s, bunn[1]+(topp_[1]-bunn[1])*s
    z = sum(land(bunn[0]+(topp_[0]-bunn[0])*q,bunn[1]+(topp_[1]-bunn[1])*q) for q in (s-.05,s,s+.05))/3
    return x, d, z+.07


def ved_banen(x, d):
    a, b = topp_[0]-bunn[0], topp_[1]-bunn[1]
    s = max(0.,min(1.,((x-bunn[0])*a+(d-bunn[1])*b)/(a*a+b*b)))
    return hypot(x-bunn[0]-a*s,d-bunn[1]-b*s)


rute('Stue • varm','453e3d','ff8a2c',5.6,.24)
rute('Stue • gyllen','43454a','ffb04c',4.2,.16)
stuer = ('Stue • varm','Stue • varm','Stue • varm','Stue • gyllen','Stue • gyllen','Stue • gyllen','Rute • mørk','Rute • himmel')


def trehus(f, b, l, h, r, vegg, tak, rng, *, langs=False, side=1, ark=False, lyst=stuer, etg=.4, fag=.29):
    """A town house, front centre at the origin, gable or eaves to the harbour."""
    ramme = 'Hvitmalt' if vegg != 'Hus • hvit' else None
    f.box(0,l/2,-.3,b*.98,l*.98,.62,'Grunnmur')
    if langs:
        g = f.child(b/2,l/2,0.,90.)
        g.prism(gavl(l,h,r),0.,b,vegg)
        saltak(g,l,h,r,-.05,b+.05,tak,.05,.03)
    else:
        f.prism(gavl(b,h,r),0.,l,vegg)
        saltak(f,b,h,r,-.06,l+.05,tak,.05,.03)
    mål_ = min(1.5,max(1.,b))
    m = max(1,round(h/etg))
    n = max(2,round(b/fag))
    q = min(.12,.42*b/n)
    for j in range(m):
        for k in range(n):
            lite_vindu(f,(k-(n-1)/2)*(b-.1)/n,(j+.3)*h/m,q,.5*h/m,rng.choice(lyst),ramme)
        s = f.child(side*b/2,l/2,0.,90.*side)
        for k in range(2):
            lite_vindu(s,(k-.5)*l*.45,(j+.3)*h/m,q,.5*h/m,rng.choice(lyst),ramme)
    if not langs:
        lite_vindu(f,0.,h+.12*r,q*1.1,.32*r,rng.choice(lyst),ramme)
    elif ark:
        a = f.child(rng.choice((-.2,0.,.2))*b,.02,h-.02)
        w = min(.4,b*.36)
        a.prism(gavl(w,.2,.16),0.,l*.4,vegg)
        saltak(a,w,.2,.16,-.04,l*.4,tak,.035,.025)
        lite_vindu(a,0.,.05,.11,.16,rng.choice(lyst),ramme)
    f.box(rng.uniform(-.2,.2)*b if langs else .1*b,l*.5,h+r*.9,.075*mål_,.075*mål_,.28*mål_,'Skorstein')


rekker = 20


def terrasse(k, u):
    return 15.7+.86*k-.006*k*k+.27*sin(.41*u+1.9*k)+.16*sin(1.1*u+k)


hus = Frame('Lia • trehus')
gater = Frame('Ground cover • gater')
murer = Frame('Lia • hagemurer')
rng = Random(320)
tomter, bakkelys = [], []

# Skansen fire station with its lookout tower stands on its own shelf above the wharf.
skx, skd = -3.9, 24.2
skz = land(skx,skd)+.12
opptatt.append((skx,skd+.4,1.35))

for k in range(rekker):
    u = -30.+.7*(k%2)
    mål = max(.46,1.-.034*k)
    while u < 25:
        b = rng.uniform(.66,1.06)*mål
        u += b/2
        x, d, z = lia(u,terrasse(k,u)+rng.uniform(-.1,.1))
        s, y = bilde(x,d,z)
        u += b/2+(rng.uniform(.03,.13) if rng.random()<.72 else rng.uniform(.25,.75))
        tett = 1.-.4*glatt(2.2,grense(s),y)
        if x < strand(d)+1.3 or s > 10.8 or y > grense(s)-.15 or rng.random() > tett:
            continue
        if not ledig(x,d,.5*b) or ved_banen(x,d+.3) < .5*b+.3:
            continue
        tomter.append((x,d+.35,b))
        a = turn+rng.uniform(-13.,11.)+7.*sin(.6*u+k)
        langs = rng.random()<.42
        l = rng.uniform(.66,.9)*mål
        w = b*(1.2 if langs else .95)
        trehus(hus.child(x,d,z+.06,a),w,l,rng.uniform(.58,.9)*mål,(.4*l if langs else .52*w)*rng.uniform(.9,1.15),
               rng.choice(farger),rng.choice(taktyper),rng,langs=langs,side=1 if a<0 else -1,ark=rng.random()<.6)
    # A narrow street follows every terrace, held up by garden walls here and there.
    last = None
    for j in range(150):
        u = -30.+j*.36
        w = terrasse(k,u)-.36*mål
        x, d, z = lia(u,w)
        s, y = bilde(x,d,z)
        ok = x > strand(d)+1.2 and s < 11 and y < grense(s)-.1 and ledig(x,d,.1)
        q = [(x,d,z+.035),(lambda x,d,z:(x,d,z+.035))(*lia(u,w+.2*mål))] if ok else None
        if last and q:
            gater.face([last[0],q[0],q[1],last[1]],'Vei')
            if noise.noise((.31*u,2.7*k,0.)) > .02:
                p0, p1 = [(a[0],a[1]-.02,a[2]) for a in (last[0],q[0])]
                murer.shape([(*p0[:2],p0[2]-.24),(*p1[:2],p1[2]-.24),(*p1[:2],p1[2]+.07),(*p0[:2],p0[2]+.07),
                             (p0[0],p0[1]+.05,p0[2]+.07),(p1[0],p1[1]+.05,p1[2]+.07)],[(0,1,2,3),(3,2,5,4)],'Grunnmur')
            if (j+3*k)%7 == 0:
                bakkelys.append((q[0][0],q[0][1],z,s,y))
        last = q
print('Trehus', len(tomter))


def fjellveien():
    """The level promenade above the last houses, a string of lamps after dark."""
    vei, last = [], None
    for i in range(100):
        u = -27.+.34*i
        lo, hi = 19., 32.
        for _ in range(14):
            w = (lo+hi)/2
            s, y = bilde(*lia(u,w))
            lo, hi = (w,hi) if y < grense(s)+.12 else (lo,w)
        x, d, z = lia(u,w)
        if x < strand(d)+1.2 or s > 6.4: continue
        vei.append((x,d,z))
    for p,q in zip(vei,vei[1:]):
        gater.face([(p[0],p[1]-.1,land(p[0],p[1]-.1)+.05),(q[0],q[1]-.1,land(q[0],q[1]-.1)+.05),
                    (q[0],q[1]+.12,land(q[0],q[1]+.12)+.05),(p[0],p[1]+.12,land(p[0],p[1]+.12)+.05)],'Vei')
        murer.face([(p[0],p[1]-.11,p[2]-.16),(q[0],q[1]-.11,q[2]-.16),(q[0],q[1]-.11,q[2]+.07),(p[0],p[1]-.11,p[2]+.07)],'Grunnmur')
    return vei


fjellvei = fjellveien()


def skansen():
    f = Frame('Skansen brannstasjon',skx,skd,skz,turn+6.)
    f.box(0,.55,-.5,2.3,1.5,1.05,'Kaistein')
    trehus(f.child(.12),1.4,.9,.78,.36,'Hus • hvit','Hustak • mørk',Random(1903),langs=True,lyst=lyse[:4])
    for x in (-.28,.12):
        panel(f,x+.12,-.022,.02,.26,.36,'Rød dør')
    t = f.child(-.66,.42)
    t.box(0,0,1.1,.5,.5,2.2,'Hvitmalt')
    t.box(0,0,2.2,.64,.64,.05,'Hvitmalt')
    for a in (0.,90.,-90.):
        w = t.child(turn=a).child(d=-.255)
        panel(w,0.,-.004,1.76,.4,.34,'Rute • varm')
        for x in (-.2,0.,.2):
            w.box(x,-.012,1.93,.035,.03,.36,'Hvitmalt')
        for z in (.6,1.2):
            lite_vindu(w,0.,z,.14,.27,'Rute • gyllen','Hus • grå')
    pyramide(t,0,0,2.22,.72,.72,.42,'Hustak • mørk',.1)
    t.tube((0,0,2.6),(0,0,3.),.014,'Hvitmalt',.006,4)
    flagg(f,.98,-.1,1.05,.3,1.05)


skansen()


def fløibanen():
    f = Frame('Fløibanen')
    n = 46
    rows = []
    for i in range(n+1):
        s = i/n
        x, d, z = bane(s)
        b = .2+.15*glatt(.4,.45,s)*glatt(.6,.55,s)
        rows.append(((x-b,d,z),(x+b,d,z),(x-b-.12,d-.02,z-.5),(x+b+.12,d-.02,z-.5),b))
    for p,q in zip(rows,rows[1:]):
        f.face([p[0],p[1],q[1],q[0]],'Sviller')
        f.face([p[2],p[0],q[0],q[2]],'Kaistein')
        f.face([p[1],p[3],q[3],q[1]],'Kaistein')
        spor = (-1,1) if p[4] > .28 else (0,)
        for m in spor:
            for r in (-.07,.07):
                f.beam((p[0][0]+p[4]+m*(p[4]-.18)+r,p[0][1],p[0][2]+.02),(q[0][0]+q[4]+m*(q[4]-.18)+r,q[0][1],q[0][2]+.02),.022,.022,'Skinne')
    # The two cars pass each other halfway, so they are always as far from the loop.
    for s,tone in ((.4,'Vogn rød'),(.83,'Vogn blå')):
        (x,d,z), (x1,d1,z1) = bane(s-.03), bane(s+.03)
        fall = (z1-z)/hypot(x1-x,d1-d)
        g = f.child(x,d,z,90.-14.5)
        L = 1.05
        for a,c,mat in ((.05,.12,'Jern'),(.12,.27,tone),(.27,.43,'Rute • varm'),(.43,.5,'Hvitmalt')):
            g.prism([(0,a),(L,a+fall*L),(L,c+fall*L),(0,c)],-.15,.3,mat)
        panel(g.child(turn=-90.),0.,-.012,.29,.22,.13,'Rute • varm')
        for s_ in (.0,.33,.66,1.):
            g.box(L*s_,0,.35+fall*L*s_,.035,.315,.18,tone)
    for i in range(19):
        x, d, z = bane(.06+i*.05)
        if i%2: x += .36
        else: x -= .36
        f.tube((x,d,z-.2),(x,d,z+.27),.012,'Jern',n=4)
        f.lump(x,d,z+.29,.046,.046,.046,'Lyktelys',n=5,bands=2)


flate('Sviller','8a7f73','5d5450',.85)
flate('Skinne','c3c0bb','8f8d8b',.35,metall=.5)
flate('Vogn rød','c23a2a','932a20',.35)
flate('Vogn blå','2f66a8','244d80',.35)
fløibanen()


def fløien():
    """The white restaurant of 1925 and the top station with its viewpoint."""
    x, d, z = bane(1.)
    f = Frame('Fløien folkerestaurant',x,d,z-.12,-4.)
    k = .66
    def kloss(a, c, h, b, l, t, mat): f.box(a*k,c*k,h*k,b*k,l*k,t*k,mat)
    kloss(.45,.5,-.7,4.,1.9,1.5,'Kaistein')
    kloss(.45,-.47,.21,4.,.03,.03,'Hvitmalt')
    for i in range(15): kloss(-1.5+i*.28,-.47,.12,.03,.03,.2,'Hvitmalt')
    # Station to the left, open towards the track.
    kloss(-.1,.35,.3,.95,.9,.6,'Puss • hvit')
    panel(f,-.1*k,-.12*k,.06*k,.72*k,.4*k,'Rute • varm')
    for i in (-.36,-.12,.12,.36): kloss(-.1+i,-.12,.26,.04,.06,.46,'Hvitmalt')
    valm(f.child(-.1*k,.35*k),.95*k,.9*k,.6*k,.27*k,'Hustak • mørk',.05)
    # Restaurant: a tall middle under a hipped roof between two lower wings.
    kloss(1.5,.55,.31,2.1,.92,.62,'Puss • hvit')
    valm(f.child(1.5*k,.55*k),2.1*k,.92*k,.61*k,.36*k,'Hustak • tegl',.05)
    kloss(1.5,.5,.48,1.05,1.02,.96,'Puss • hvit')
    valm(f.child(1.5*k,.5*k),1.05*k,1.02*k,.95*k,.45*k,'Hustak • tegl',.06)
    for i in range(7):
        lite_vindu(f,(1.5+(i-3)*.29)*k,.13*k,.17*k,.36*k,'Rute • varm','Hus • grå') if abs(i-3)>1 else None
    g = f.child(d=-.01*k)
    for i in (-1,0,1):
        for h,t in ((.13,.34),(.6,.24)):
            lite_vindu(g,(1.5+i*.3)*k,h*k,.18*k,t*k,'Rute • varm','Hus • grå')
    flagg(f,-1.3*k,.2*k,.62,.26,.62)
    lamp('Utsikten',f.p(.4,-.7,.6),11.,.25,'ffc987')
    lamp('Utsikten',f.p(1.3,-.6,.4),7.,.2,'ffc27c')


fløien()
finish()

# --- Forest and gardens ------------------------------------------------------------------

group('15  •  Skogen')
for name,tone in (('Gran 0','22382a'),('Gran 1','2b4a30'),('Gran 2','3a5d36'),('Gran 3','4f743c'),('Gran 4','6d8b47'),
                  ('Bjørk 0','4d6c33'),('Bjørk 1','68873b'),('Bjørk 2','86a147'),('Bjørk 3','a6b758')):
    foliage(name,tone)


def gran(f, x, d, z, h, tone, rng):
    """Three ragged skirts of spruce boughs."""
    first = len(f.parts.faces)
    r, lean, a0 = h*rng.uniform(.18,.26), rng.uniform(-.05,.05)*h, rng.uniform(0,6.)
    for k,(a,b,q) in enumerate(((.05,.52,1.),(.3,.76,.72),(.55,1.,.45))):
        ring = [(x+lean*a+r*q*cos(a0+i*pi/5)*(1. if i%2 else .56)*rng.uniform(.85,1.15),
                 d+r*q*sin(a0+i*pi/5)*(1. if i%2 else .56),z+h*(a-(.05 if i%2 else -.03))) for i in range(10)]
        f.shape(ring+[(x+lean*b,d,z+b*h)],[(i,(i+1)%10,10) for i in range(10)],'Gran %d'%max(0,min(4,tone+k-1)))
    f.parts.crown_faces.append((first,len(f.parts.faces),xyz(x,d,z)))


def bjørk(f, x, d, z, h, tone, rng, stamme=None):
    """A light, open crown: two shaded cores under loose sprays of leaves."""
    first = len(f.parts.faces)
    if stamme:
        stamme.tube((x,d,z-.05),(x+.03*h,d,z+.6*h),.03*h,'Bjørkestamme',.012*h,4)
    for a,c,q in ((0.,.52,.27),(.05,.76,.19)):
        f.lump(x+a*h,d,z+c*h,q*h,q*h,.24*h,'Bjørk %d'%max(0,tone-1),rng,6,3)
    for i in range(26):
        a, v = i*2.4+rng.random(), rng.uniform(-.9,1.)
        q = .3*h*(1-v*v)**.5*rng.uniform(.75,1.1)
        p = (x+q*cos(a),d+q*sin(a),z+h*(.62+.36*v))
        e = rng.uniform(.07,.13)*h
        t = 'Bjørk %d'%max(0,min(3,tone+round(v+rng.uniform(-.6,.6))))
        f.face([(p[0]-e,p[1],p[2]-.5*e),(p[0]+.3*e,p[1]-e,p[2]-.2*e),(p[0]+e,p[1],p[2]+.5*e),(p[0]-.2*e,p[1]+.6*e,p[2]+e)],t)
    f.parts.crown_faces.append((first,len(f.parts.faces),xyz(x,d,z)))


surface('Bjørkestamme','cfc8ba')
skog, løv, stammer = Frame('Forest canopy'), Frame('Crown clusters • hager'), Frame('Bjørkestammer')
rng = Random(1918)
antall = [0,0]
for i in range(34000):
    u, w = rng.uniform(-31.,25.), 15.6+20.2*rng.random()**.85
    x, d, z = lia(u,w)
    s, y = bilde(x,d,z)
    if x < strand(d)+.7 or z < 1.15 or abs(s) > 24.6 or s > 8.6 and y < 1.9:
        continue
    kant = y-grense(s)+.75*noise.noise((.45*x,.45*d,5.))
    if kant < -.25 and rng.random() < .8 or ved_banen(x,d) < .44 or not ledig(x,d,.1):
        continue
    if -1.1 < x-topp_[0] < 1.9 and -.9 < d-topp_[1] < 1.2: continue
    if any(hypot(x-a,d-c) < .52*b+.1 for a,c,b in tomter): continue
    if abs(kant) < 1.2 and any(hypot(x-a,d+.12-c) < .24 for a,c,_ in fjellvei): continue
    # Sunlit spurs are lighter than the gullies. A few clouds leave their shade on the wood.
    lys = (land(x-.5,d)-land(x+.5,d))*-1.3+(land(x,d+.5)-land(x,d-.5))*.5
    sky = noise.noise((.12*x+3.,.16*d,0.))
    tone = .9+1.7*lys+2.4*sky+rng.uniform(-.7,.7)
    h = rng.uniform(.22,.42)*(1.1-.014*(w-15))
    if noise.noise((.33*x+8.,.42*d,2.))+.5*(1-glatt(-.2,1.2,kant)) > .3 and rng.random() < .62 or kant < -.25:
        bjørk(løv,x,d,z-.03,h*1.05,max(0,min(3,round(tone*.8))),rng)
        antall[1] += 1
    else:
        gran(skog,x,d,z-.03,h,max(0,min(4,round(tone))),rng)
        antall[0] += 1
print('Graner og bjørker', antall)
hager = 0
for i in range(2600):
    k = rng.randrange(rekker)
    u = rng.uniform(-30.,24.)
    x, d, z = lia(u,terrasse(k,u)+rng.uniform(-.45,.45))
    s, y = bilde(x,d,z)
    if x < strand(d)+1. or s > 10.5 or y > grense(s) or ved_banen(x,d) < .42 or not ledig(x,d,.15): continue
    if any(hypot(x-a,d-c) < .5*b+.16 for a,c,b in tomter): continue
    bjørk(løv,x,d,z-.03,rng.uniform(.3,.72),rng.choice((0,1,1,2,2,3)),rng,stammer)
    hager += 1
print('Hagetrær', hager)
f = Frame('Berg')
for i in range(15):
    # Short cliffs step out of the wood where the slope is steepest.
    u, w = rng.uniform(-24.,6.), rng.uniform(26.5,31.5)
    x, d, z = lia(u,w)
    if ved_banen(x,d) < 1.: continue
    for j in range(5):
        a = x+(j-2)*rng.uniform(.13,.2)
        f.lump(a,d+rng.uniform(-.05,.05),land(a,d)+.02,rng.uniform(.12,.2),.12,rng.uniform(.1,.24),'Berg',rng,5,3)
finish()
dis(['Li','Skogbunn','Grunnmur','Vei','Berg']+['Gran %d'%i for i in range(5)]+['Bjørk %d'%i for i in range(4)]
    +['Hus • '+n for n in ('hvit','krem','oker','rød','grå','blå','rosa','grønn')]
    +['Hustak • '+n for n in ('tegl','mørk','rød')],14.,42.,.2)

# --- Mountains ---------------------------------------------------------------------------

group('16  •  Fjell')
bd.air(evening='a4a6c6')
bd.mountains('Gullfjellet',[(-30,1.6),(-20,2.2),(-10,2.6),(0,2.9),(3.4,3.2),(5.6,3.75),(7,3.5),(10,2.9),(14,3.3),(17.5,3.8),(21,3.1),(30,2.)],
             d=112.,foot=.44,haze=.55,sky=.14,rugged=.75,treeline=.1,snow=2.3,mist=.2,detail=.55,seed=12)
rundemanen = bd.mountains('Rundemanen',[(-30,0.),(-20.5,.3),(-18,1.3),(-15.6,2.9),(-13.4,3.7),(-11.4,3.4),(-9.8,3.75),(-7.4,4.75),(-5.2,4.5),
             (-1.5,3.6),(3,2.4),(9,1.1),(30,0.)],d=82.,foot=.446,haze=.4,rugged=.55,treeline=.6,soft=True,mist=.16,detail=.62,seed=4)
ulriken = bd.mountains('Ulriken',[(-30,-.3),(1,.2),(4.6,1.3),(6.2,2.5),(7.7,3.5),(9.2,3.45),(11.2,2.95),(13.5,2.5),(16.5,1.95),(20,1.4),(25,.9),(30,.6)],
             d=68.,foot=.44,haze=.28,rugged=.75,treeline=.52,mist=.17,detail=.66,seed=9)
askøy = bd.hills('Askøy',[(-30,.7),(-26.5,1.05),(-23.4,.8),(-21.6,.95),(-19.4,.6),(-17.6,.35),(-16,.05),(-14,-.5),(30,-.9)],d=57.,foot=.4475,haze=.3,
                 spread=1.6,mist=.1,detail=.5,seed=3)
årstad = bd.hills('Årstad',[(-30,-1.5),(1,-1.5),(3.6,.4),(5.2,1.5),(7.4,2.),(9.6,1.9),(12.2,2.3),(14.6,2.05),(17.4,2.45),(20.4,2.2),(23.6,2.7),(30,2.9)],
                  d=53.,foot=.468,haze=.17,spread=3.4,mist=.06,detail=.55,seed=8)


def grend(navn, fjell, u0, u1, t0, t1, antall, luft, mål=1.):
    """Pale houses and evening windows on a painted slope, in small groups."""
    r, b = Random(antall), city_parts()
    klynger = [(r.uniform(u0,u1),r.uniform(t0,t1)) for _ in range(max(2,antall//7))]
    for _ in range(antall):
        u, t = r.choice(klynger)
        x, d, z = fjell.slope(min(u1,max(u0,u+r.gauss(0,.6)*mål)),min(t1,max(t0,t+r.gauss(0,.06)*mål)))
        k = mål/lens.scale(d)
        w, h = r.uniform(.12,.19)*k, r.uniform(.08,.11)*k
        l, v = .7*w, r.choice(('Puss • hvit','Puss • hvit','Puss • hvit','Puss • krem','Hus • rød','Hus • oker'))
        b.block(x,d,z,w,l,2*h,v)
        a, c, e, m = .56*w, .62*l, z+h, z+h+.52*w
        if r.random() < .5:
            b.add([(x-a,d-c,e),(x+a,d-c,e),(x+a,d,m),(x-a,d,m)],[(0,1,2,3)],'Hustak • '+r.choice(('tegl','rød','mørk')))
        else:
            b.add([(x-.5*w,d-l/2,e),(x+.5*w,d-l/2,e),(x,d-l/2,m)],[(0,1,2)],v)
            b.add([(x-a,d-c,e),(x,d-c,m),(x,d+c,m),(x-a,d+c,e),(x+a,d-c,e),(x+a,d+c,e)],[(0,1,2,3),(1,4,5,2)],'Hustak • '+r.choice(('tegl','rød','mørk')))
        for q in (-.24,.2):
            if r.random() < .72:
                b.add([(x+(q+i)*w,d-l/2-.02,z+j*h) for i,j in ((-.1,.3),(.1,.3),(.1,.75),(-.1,.75))],[(0,1,2,3)],r.choice(('Stue • varm','Stue • gyllen')))
    bd.put(b,navn,0,0,0,haze=luft,paint=True)


grend('Årstad • grend',årstad,3.8,24.,.06,.95,270,.1,1.6)
grend('Askøy • grend',askøy,-24.5,-18.6,.3,.85,26,.24)

# --- The town towards Ulriken ------------------------------------------------------------

group('17  •  Byen')
flate('Kirkestein','a39a8b','736c62',.8)
city_bond(material('Kirkestein'),True)
bytak = ('Hustak • tegl','Hustak • tegl','Skifer','Hustak • mørk','Mørk panne')
bypuss = ('Puss • krem','Puss • hvit','Puss • rosa','Puss • gul','Puss • grå','Hus • hvit','Rød teglstein','Gul teglstein')


def domkirken(f):
    """Grey stone cathedral with one square tower under a low copper cap."""
    st = 'Kirkestein'
    f.box(0,0,2.5,1.5,1.5,5.,st)
    for z in (1.9,3.6,4.96):
        f.box(0,0,z,1.62,1.62,.09,'Lys stein')
    for a in (0.,90.,-90.):
        w = f.child(turn=a).child(d=-.75)
        for x in (-.3,.3):
            spissbue(w,x,3.8,.28,.85,'Skygge')
        spissbue(w,0.,2.2,.32,.9,'Rute • gyllen')
    pyramide(f,0,0,5.,1.66,1.66,.75,'Kobber',.4)
    f.tube((0,0,5.7),(0,0,6.15),.24,'Lys stein',n=8)
    f.tube((0,0,6.15),(0,0,7.3),.32,'Kobber',.02,8)
    f.lump(0,0,7.3,.06,.06,.06,'Messing',n=6)
    g = f.child(.75,.1,0.,90.)
    g.prism(gavl(1.7,2.5,1.5),-4.2,4.2,st)
    saltak(g,1.7,2.5,1.5,-4.25,0.,'Mørk panne')
    for k in range(5):
        spissbue(f.child(d=-.75),1.35+k*.68,.9,.32,1.15,'Rute • gyllen')


def korskirken(f):
    """Renaissance gables in red brick and a slender copper lantern."""
    for a,b,l in ((0.,1.7,2.4),(90.,1.7,2.4)):
        g = f.child(turn=a)
        g.prism(gavl(b,2.,1.5),-l/2,l,'Mørk tegl')
        saltak(g,b,2.,1.5,-l/2+.12,l/2-.12,'Mørk panne')
        for d in (-l/2,l/2):
            for s in (-1,1):
                for k in range(5):
                    q = (k+.5)/5
                    g.box(s*b/2*(1-q),d,2.+1.5*q+.1,.22,.2,.4,'Lys stein')
        spissbue(g.child(d=-l/2),0.,.7,.5,1.3,'Rute • gyllen')
    f.box(0,0,3.9,.72,.72,1.,'Lys stein')
    for z,r,q,h in ((4.4,.5,.3,.5),(4.9,.26,.26,.45),(5.35,.34,.02,1.3)):
        f.tube((0,0,z),(0,0,z+h),r,'Kobber' if h!=.45 else 'Lys stein',q,8)


def blokk(f, b, l, h, etg, fag, mat, lys=.4, seed=1):
    """A post-war slab with ribbons of windows."""
    rng = Random(seed)
    f.box(0,l/2,h/2,b,l,h,mat)
    f.box(0,l/2,h+.05,b*.4,l*.6,.22,mat)
    for side,w in ((None,b),(1,l)):
        g = f if side is None else f.child(b/2,l/2,0.,90.)
        n = fag if side is None else max(2,round(fag*l/b))
        for j in range(etg):
            z = (j+.28)*h/etg
            for k in range(n):
                q = rng.random()
                panel(g,(k-(n-1)/2)*w*.94/n,-.01,z,w*.94/n-.03,.5*h/etg,
                      'Rute • gyllen' if q<lys*.6 else 'Rute • varm' if q<lys else 'Rute • mørk')


domx, domd = kai(12.6,31.)
domkirken(Frame('Domkirken',domx,domd,land(domx,domd),turn-6.))
kox, kod = kai(6.7,29.5)
korskirken(Frame('Korskirken',kox,kod,land(kox,kod),turn+8.))
rx, rd = kai(15.2,38.)
blokk(Frame('Rådhuset',rx,rd,land(rx,rd),turn-3.),1.75,.75,3.7,13,13,'Betong',.35,14)
by = [(domx+1.6,domd+.2,2.4),(kox,kod,1.8),(rx,rd+.4,1.7)]
bygater = []
byhus = Frame('Byen • gårder')
rng = Random(1702)
kvartal = 0
for k,(d0,mål) in enumerate(((13.,1.),(17.5,1.),(22.,.98),(26.,.94),(29.6,.9),(33.,.86),(36.2,.82),(39.2,.78),(42.,.74),(44.6,.7),(47.,.66))):
    x = 8.
    while x < 31.:
        b = rng.uniform(1.25,2.2)*mål
        x += b/2
        d = d0+.7*sin(.33*x+1.4*k)+rng.uniform(-.12,.12)
        u, w = lokal(x,d)
        s, y = bilde(x,d,land(x,d))
        x += b/2+(rng.uniform(.02,.1) if rng.random()<.76 else rng.uniform(.7,1.3))
        if w < 11.2 or s > 24.8 or s < 8.2-.12*(k-4)*(k>4) or any(hypot(x-b/2-a,d-c) < q+.6*b for a,c,q in by):
            continue
        h = rng.uniform(1.25,2.05)*mål
        trehus(byhus.child(x-b/2,d,land(x,d),turn+rng.uniform(-7.,7.)),b,rng.uniform(1.2,1.5)*mål,h,rng.uniform(.5,.78)*mål,
               rng.choice(bypuss),rng.choice(bytak),rng,langs=rng.random()<.72,ark=True,etg=.42*mål+.04,fag=.33*mål+.03)
        kvartal += 1
        if kvartal%5 == 0: bygater.append((x-b/2+.3,d-.55))
print('Bygårder', kvartal)
# Haukeland and the slabs of Landås stand on the first rise under Ulriken.
for u,d,b,h,etg in ((13.2,45.6,3.2,2.1,7),(16.9,46.6,2.1,2.9,9),(9.9,46.8,2.3,1.4,5),(20.6,47.2,2.6,1.7,6),(24.6,46.4,2.2,2.2,8)):
    x = u*(1+.0048*d)
    blokk(Frame('Haukeland',x,d,land(x,d)-.05,-4.),b,.8,h,etg,round(b*4.5),'Puss • hvit',.5,round(u*10))
finish()

# --- Sandviken and the fjord -------------------------------------------------------------

group('18  •  Sandviken')
rng = Random(1814)
sjø = Frame('Sandviken • sjøboder')
for i in range(17):
    d = 13.5+i*1.95+rng.uniform(-.2,.2)
    mål = 1.-.016*(d-13)
    x = strand(d)+.55
    b = rng.uniform(1.15,1.6)*mål
    f = sjø.child(x,d,.3,-62.+rng.uniform(-8,8))
    f.box(0,.9*mål,-.35,b+.15,2.1*mål,.8,'Kaistein')
    trehus(f,b,1.7*mål,rng.uniform(1.,1.5)*mål,.62*b,rng.choice(('Hus • hvit','Hus • rød','Hus • oker','Hus • rød','Hus • hvit','Hus • krem')),
           rng.choice(taktyper),rng,side=1)
# Sandvikskirken, the neo-Gothic brick church above the boathouses.
sx, sd = -14.3, 30.
f = Frame('Sandvikskirken',sx,sd,land(sx,sd)-.1,-10.)
f.box(0,0,1.1,.7,.7,2.4,'Mørk tegl')
pyramide(f,0,0,2.3,.8,.8,1.7,'Skifer',.02)
for a in (0.,90.): spissbue(f.child(turn=a).child(d=-.35),0.,1.5,.22,.5,'Rute • gyllen')
g = f.child(.35,.05,0.,90.)
g.prism(gavl(.9,1.05,.75),-2.,2.,'Mørk tegl')
saltak(g,.9,1.05,.75,-2.05,0.,'Skifer')
for k in range(4): spissbue(f.child(d=-.4),.7+k*.42,.35,.18,.52,'Rute • varm')
finish()

# --- Ships and boats ---------------------------------------------------------------------

group('19  •  Båter')
for name,lys,mørk,ru in (('Hvit lakk','f6f4ee','d9d6cd',.3),('Rød lakk','b2332a','812320',.35),('Blå lakk','2f5880','203d5c',.35),
                         ('Grønn lakk','3f6f5c','2a4c40',.35),('Svart lakk','2a2d33','191b20',.3),('Ferniss','a8642f','74401f',.3),
                         ('Dekk','c6a171','99774c',.6),('Mastegul','dba84b','b07f2f',.4),('Tau','5a5148','3c352f',.8),
                         ('Seil','ece5d5','c9bfab',.8),('Oransje','e0662a','b34a1d',.5)):
    flate(name,lys,mørk,ru)
surface('Skum','dbe8ea',.5)


def halvbredde(t, b, hekk=.7):
    """Half the beam at t, from 0 at the stern to 1 at the stem."""
    if t < .42: return b/2*(hekk+(1-hekk)*sin(min(1.,t/.42)*pi/2))
    return b/2*max(.015,cos(((t-.42)/.58)**1.7*pi/2))


def skrog(f, l, b, h, under, side, stripe, rekke, *, hekk=.7, spring=.3, baug=.06, n=11, smal=False):
    """Lofted hull afloat at z=0 with the bow at +x. The deck lies at .8 h."""
    høyder = ((.94,.09),(1.,.5),(1.02,.8)) if not smal else ((.945,.09),(1.01,.74),(1.02,.8))
    last = None
    for i in range(n+1):
        t = i/n
        w = halvbredde(t,b,hekk)
        top = h*(1+spring*((t-.42)/.58)**2*(1. if t > .42 else .45))
        spiss = baug*l*max(0.,(t-.7)/.3)**2
        half = [(0.,-.38*h),(.62*w,-.3*h),(.92*w,-.02*h),*((k*w,z*top) for k,z in høyder),(1.02*w,top),(.93*w,top),(.92*w,.8*top)]
        row = [[((t-.5)*l+spiss*max(0.,z/top),s*y,z) for y,z in half] for s in (-1,1)]
        if last:
            for k,(p,q) in enumerate(zip(last,row)):
                for j,m in enumerate((under,under,under,side,stripe,side,rekke,rekke)):
                    face = [p[j],q[j],q[j+1],p[j+1]]
                    f.face(face if k == 0 else face[::-1],m)
            f.face([last[0][8],row[0][8],row[1][8],last[1][8]],'Dekk')
        else:
            f.face([*row[0][:7],*row[1][:7][::-1]],side)
        last = row


def ruterad(f, x0, x1, n, b, z, w, h, lys):
    """The same row of panes along both sides of a cabin of width b."""
    for s in (1,-1):
        a = f.child(turn=0. if s > 0 else 180.)
        for k in range(n):
            panel(a,s*(x0+(x1-x0)*k/max(1,n-1)),-b/2-.006,z,w,h,lys if isinstance(lys,str) else lys[k%len(lys)])


def kjølvann(f, l, b, lengde):
    """Short dabs of foam that spread and thin out astern."""
    r = Random(round(l*100))
    for k in range(34):
        q = k/34
        s = r.choice((-1,1))
        x = l*.42-(l*.9+lengde)*q
        y = s*b*(.3+.95*q)*r.uniform(.86,1.1) if q < .5 or r.random() < .6 else s*b*r.uniform(0.,.6)
        e = r.uniform(.05,.15)*l*(1.1-.7*q)
        c = r.uniform(.05,.12)*b*(1.1-.7*q)
        f.face([(x-e,y,.03),(x-.3*e,y-c,.03),(x+e,y-.2*c*s,.034),(x+.2*e,y+c,.032)],'Skum')


def lehmkuhl():
    """The white barque Statsraad Lehmkuhl at the fortress quay, yellow masts and furled sails."""
    f = Frame('Statsraad Lehmkuhl',*kai(-14.35,-1.75),0.,turn+1.)
    l, b, h = 13.8, 1.75, 1.22
    skrog(f,l,b,h,'Blå lakk','Hvit lakk','Mastegul','Ferniss',hekk=.55,spring=.42,baug=.075,n=20,smal=True)
    for k in range(24):
        t = .09+.033*k
        for s in (-1,1):
            f.lump((t-.5)*l,s*halvbredde(t,b,.55)*1.0,.5*h,.05,.022,.05,'Rute • varm' if k%5 else 'Rute • mørk',n=6)
    for s in (-1,1):
        for k in range(20):
            t = .04+.0475*k
            q = halvbredde(t,b,.55)*.97
            top = h*(1+.42*((t-.42)/.58)**2*(1. if t > .42 else .45))
            f.tube(((t-.5)*l,s*q,top),((t-.5)*l,s*q,top+.2),.012,'Hvit lakk',n=4)
    d = .8*h
    for x,w,c,t,mat in ((-.33,1.5,.9,.36,'Hvit lakk'),(-.12,1.3,.8,.32,'Ferniss'),(.09,1.5,.85,.34,'Hvit lakk'),(.31,1.2,.7,.3,'Ferniss')):
        f.box(x*l,0,d+t/2,w,c,t,mat)
        f.box(x*l,0,d+t,w+.1,c+.1,.04,'Dekk')
        ruterad(f,x*l-w*.36,x*l+w*.36,5,c,d+.12,.14,.14,'Rute • varm')
    for x in (-.22,-.02,.2):
        for s in (-1,1):
            f.child(x*l,s*b*.4,d+.3,3.).lump(0,0,0,.42,.13,.13,'Hvit lakk',n=6)
    # Bowsprit with the stays of the headsails.
    nese = (.655*l,0,1.75*h)
    f.tube((.47*l,0,1.36*h),nese,.055,'Mastegul',.03,6)
    master = ((.235*l,8.7),(-.02*l,9.2),(-.285*l,8.2))
    for k,(x,topp__) in enumerate(master):
        f.tube((x,0,d),(x-.1,0,.56*topp__),.085,'Mastegul',.065,7)
        f.tube((x-.1,0,.54*topp__),(x-.16,0,topp__),.058,'Mastegul',.022,6)
        f.box(x-.09,0,.55*topp__,.34,.5,.04,'Hvit lakk')
        if k < 2:
            # Braced round for the wind along the quay, which also shows them from the city.
            for q,w in ((.31,1.95),(.46,1.8),(.555,1.66),(.66,1.42),(.755,1.2),(.86,.92)):
                z, y = q*topp__, x+.09-.12*q
                for s in (-1,1):
                    vx, vd = -s*w*.8, s*w*.6
                    f.tube((y,0,z),(y+vx,vd,z+.02),.04,'Mastegul',.02,5)
                    f.tube((y,-.03,z+.06),(y+vx*.93,vd*.93-.03,z+.07),.062,'Seil',.03,5)
        else:
            f.tube((x-.1,0,.31*topp__),(x-2.35,0,.35*topp__),.045,'Mastegul',.028,5)
            f.tube((x-.1,0,.62*topp__),(x-1.7,0,.78*topp__),.038,'Mastegul',.022,5)
            f.tube((x-.15,0,.335*topp__),(x-2.2,0,.375*topp__),.075,'Seil',.04,6)
        for s in (-1,1):
            for q in range(6):
                f.tube((x+.1-.17*q,s*b*.5,h),(x-.09,s*.1,(.55 if q<4 else .8)*topp__),.0085,'Tau',n=3)
            for q in range(1,7):
                z = h+(.55*topp__-h)*q/8
                e = 1-(z-h)/(.55*topp__-h)
                f.tube((x+.1*e-.09*(1-e),s*(b*.5*e+.1*(1-e)),z),(x-.42*e-.09*(1-e),s*(b*.5*e+.1*(1-e)),z),.006,'Tau',n=3)
    for a,z in ((.31,.56),(.66,.72),(1.,.9)):
        x,h_ = master[0]
        f.tube((x-.13,0,z*h_),(.47*l+(nese[0]-.47*l)*a,0,1.36*h+(nese[2]-1.36*h)*a),.009,'Tau',n=3)
    for (x,h0),(x1,h1) in zip(master,master[1:]):
        for a,c in ((.55,.2),(.78,.5),(.97,.72)):
            f.tube((x1-.1,0,a*h1),(x-.05,0,c*h0),.009,'Tau',n=3)
    f.tube((master[2][0]-.15,0,.97*master[2][1]),(-.5*l,0,1.15*h),.009,'Tau',n=3)
    flagg(f,-.5*l-.62,0,h+.78,.42,.55)
    for x,z in ((master[0][0]-.16,8.72),(master[1][0]-.16,9.22),(master[2][0]-.16,8.22)):
        f.lump(x,0,z,.04,.04,.04,'Lyktelys',n=5,bands=2)
    lamp('Skipslys',f.p(.17*l,-1.1,2.3),14.,.2,'ffd9a0')
    lamp('Skipslys',f.p(-.17*l,-1.1,2.3),14.,.2,'ffd9a0')


def beffen(f, l=3.1):
    """The little harbour ferry between Dreggekaien and Munkebryggen."""
    b, h = .36*l, .15*l
    skrog(f,l,b,h,'Svart lakk','Rød lakk','Hvit lakk','Hvit lakk',hekk=.62,spring=.28)
    d = .8*h
    f.box(-.05*l,0,d+.085*l,.56*l,.76*b,.17*l,'Hvit lakk')
    ruterad(f,-.27*l,.17*l,7,.76*b,d+.065*l,.05*l,.075*l,('Rute • varm','Rute • gyllen','Rute • varm'))
    f.box(-.07*l,0,d+.18*l,.68*l,.9*b,.018*l,'Rød lakk')
    f.box(.1*l,0,d+.24*l,.17*l,.5*b,.11*l,'Hvit lakk')
    ruterad(f,.055*l,.145*l,2,.5*b,d+.235*l,.06*l,.055*l,'Rute • gyllen')
    panel(f.child(.186*l,0,0,90.),0,0,d+.235*l,.4*b,.055*l,'Rute • gyllen')
    panel(f.child(.231*l,0,0,90.),0,0,d+.07*l,.6*b,.07*l,'Rute • varm')
    f.box(.1*l,0,d+.3*l,.21*l,.6*b,.018*l,'Rød lakk')
    f.tube((-.12*l,0,d+.18*l),(-.13*l,0,d+.3*l),.035*l,'Rød lakk',n=8)
    f.tube((.06*l,0,d+.3*l),(.05*l,0,d+.52*l),.008*l,'Hvit lakk',n=4)
    f.lump(.05*l,0,d+.53*l,.014*l,.014*l,.014*l,'Lyktelys',n=5,bands=2)
    for s in (-1,1):
        for k in range(4):
            f.lump((-.3+.17*k)*l,s*b*.54,.45*h,.028*l,.02*l,.045*l,'Svart lakk',n=6)
        for k in range(5):
            f.tube(((.27+.05*k)*l,s*b*(.38-.05*k),d),((.27+.05*k)*l,s*b*(.38-.05*k),d+.09*l),.004*l,'Hvit lakk',n=3)
    flagg(f,-.52*l,0,h+.07*l,.07*l,.07*l)
    kjølvann(f,l,b,1.3*l)
    lamp('Fergelys',f.p(.05*l,-.6*b,d+.32*l),5.,.12,'ffdca6')


def hurtigbåt(f, l=4.7):
    """The express boat to Sognefjorden, a white catamaran leaving the harbour."""
    b = .27*l
    for s in (-1,1):
        skrog(f.child(0,s*b*.38),l,.24*b,.1*l,'Blå lakk','Hvit lakk','Blå lakk','Hvit lakk',hekk=.9,spring=.1,baug=.09)
    f.box(-.02*l,0,.094*l,.84*l,b*.98,.03*l,'Hvit lakk')
    f.prism([(-.4*l,.1*l),(.37*l,.1*l),(.27*l,.185*l),(-.38*l,.185*l)],-.44*b,.88*b,'Hvit lakk')
    f.prism([(-.3*l,.185*l),(.17*l,.185*l),(.08*l,.25*l),(-.29*l,.25*l)],-.36*b,.72*b,'Hvit lakk')
    ruterad(f,-.36*l,.24*l,13,.88*b,.118*l,.038*l,.045*l,('Rute • gyllen','Rute • mørk','Rute • varm'))
    ruterad(f,-.26*l,.05*l,8,.72*b,.2*l,.034*l,.03*l,('Rute • mørk','Rute • gyllen'))
    for s in (1,-1):
        g = f.child(turn=0. if s > 0 else 180.)
        g.face([(-s*.38*l if s > 0 else -.3*l,-.442*b,.166*l),(.3*l if s > 0 else .38*l,-.442*b,.166*l),
                (.29*l if s > 0 else .38*l,-.442*b,.178*l),(-.38*l if s > 0 else -.29*l,-.442*b,.178*l)],'Rød lakk')
    f.box(.0*l,0,.275*l,.1*l,.3*b,.05*l,'Hvit lakk')
    f.tube((-.02*l,0,.29*l),(-.05*l,0,.39*l),.01*l,'Hvit lakk',.005*l,5)
    f.box(-.045*l,0,.35*l,.02*l,.36*b,.012*l,'Hvit lakk')
    kjølvann(f,l,b,1.7*l)


def snekke(f, l, side, rng, kalesje='Blå lakk'):
    """Clinker-built double-ender with a small canopy."""
    b, h = .32*l, .15*l
    skrog(f,l,b,h,'Rød lakk',side,'Ferniss' if side != 'Ferniss' else 'Hvit lakk','Ferniss',hekk=.12,spring=.5,baug=.05,n=9)
    f.box(-.04*l,0,.8*h+.035*l,.22*l,.42*b,.07*l,'Ferniss')
    if rng.random() < .6:
        f.prism([(.02*l,.8*h),(.24*l,.8*h),(.2*l,.8*h+.16*l),(.02*l,.8*h+.17*l)],-.33*b,.66*b,kalesje)
    for s in (-1,1):
        f.lump(rng.uniform(-.2,.2)*l,s*.53*b,.5*h,.035*l,.028*l,.05*l,'Hvit lakk',n=6)
    f.tube((-.44*l,0,h),(-.47*l,0,h+.17*l),.006*l,'Hvit lakk',n=4)


def skøyte(f, l, side, rng):
    """A coastal fishing boat, wheelhouse aft and derrick forward."""
    b, h = .34*l, .19*l
    skrog(f,l,b,h,'Rød lakk',side,'Hvit lakk','Hvit lakk',hekk=.62,spring=.62,baug=.07)
    d = .8*h
    f.box(-.24*l,0,d+.115*l,.25*l,.56*b,.23*l,'Hvit lakk')
    f.box(-.24*l,0,d+.235*l,.3*l,.66*b,.02*l,side)
    ruterad(f,-.31*l,-.17*l,3,.56*b,d+.13*l,.055*l,.065*l,('Rute • gyllen','Rute • mørk'))
    g = f.child(-.115*l,0,0,90.)
    for x in (-.15,.15): panel(g,x*b,-.004,d+.13*l,.22*b,.065*l,'Rute • gyllen')
    f.box(.05*l,0,d+.03*l,.2*l,.46*b,.06*l,'Dekk')
    f.tube((.2*l,0,d),(.18*l,0,.78*l),.016*l,'Ferniss',.008*l,6)
    f.tube((.2*l,0,d+.07*l),(-.06*l,0,.47*l),.011*l,'Ferniss',.007*l,5)
    f.tube((-.27*l,0,d+.24*l),(-.28*l,0,.72*l),.012*l,'Hvit lakk',.006*l,5)
    for a in (((.18*l,0,.77*l),(.49*l,0,1.55*h)),((.18*l,0,.77*l),(-.28*l,0,.71*l)),((-.28*l,0,.71*l),(-.49*l,0,1.2*h))):
        f.tube(*a,.004*l,'Tau',n=3)
    for k in range(5):
        f.lump(rng.uniform(.24,.36)*l,rng.uniform(-.2,.2)*b,d+.035*l,.034*l,.034*l,.034*l,'Oransje' if k%2 else 'Seil',n=6)
    f.box(-.02*l,.2*b,d+.045*l,.1*l,.16*b,.05*l,'Blå lakk')
    f.lump(.18*l,0,.79*l,.013*l,.013*l,.013*l,'Lyktelys',n=5,bands=2)


def seilbåt(f, l, side, rng):
    """A classic wooden yacht at her moorings, sail furled under a cover."""
    b, h = .25*l, .12*l
    skrog(f,l,b,h,'Rød lakk',side,'Mastegul' if side != 'Ferniss' else 'Hvit lakk','Ferniss',hekk=.5,spring=.32,baug=.1)
    d = .8*h
    f.box(.02*l,0,d+.03*l,.34*l,.5*b,.06*l,'Ferniss')
    ruterad(f,-.09*l,.13*l,4,.5*b,d+.024*l,.045*l,.024*l,'Rute • gyllen')
    f.box(-.3*l,0,d+.012*l,.2*l,.46*b,.03*l,'Dekk')
    m, z = 1.24*l, d+.17*l
    f.tube((.1*l,0,d),(.09*l,0,m),.011*l,'Ferniss',.006*l,6)
    f.tube((.09*l,0,z),(-.36*l,0,z+.02*l),.01*l,'Ferniss',.007*l,5)
    f.tube((.06*l,0,z+.022*l),(-.33*l,0,z+.038*l),.022*l,rng.choice(('Seil','Blå lakk','Rød lakk','Seil')),.012*l,5)
    for a in ((.52*l,0,1.32*h),(-.49*l,0,1.05*h),(.07*l,-.5*b,h),(.07*l,.5*b,h)):
        f.tube((.09*l,0,.98*m),a,.0032*l,'Tau',n=3)
    f.box(.09*l,0,.66*m,.012*l,.3*l,.008*l,'Ferniss')


def hurtigruten(f, l=6.4):
    """The coastal express on her way out past Askøy."""
    b, h = .15*l, .085*l
    skrog(f,l,b,h,'Rød lakk','Svart lakk','Rød lakk','Hvit lakk',hekk=.75,spring=.35,baug=.06)
    for x0,x1,z,t in ((-.44,.3,.07,.045),(-.4,.25,.115,.04),(-.32,.2,.155,.036)):
        f.prism([(x0*l,z*l),(x1*l,z*l),((x1-.02)*l,(z+t)*l),(x0*l,(z+t)*l)],-.45*b,.9*b,'Hvit lakk')
        ruterad(f,(x0+.03)*l,(x1-.04)*l,18,.9*b,(z+.012)*l,.016*l,.018*l,('Rute • gyllen','Rute • varm','Rute • mørk'))
    f.box(-.16*l,0,.235*l,.1*l,.4*b,.085*l,'Rød lakk')
    f.box(-.16*l,0,.272*l,.104*l,.42*b,.022*l,'Svart lakk')
    f.tube((.17*l,0,.19*l),(.16*l,0,.3*l),.008*l,'Hvit lakk',.004*l,5)


lehmkuhl()
beffen(Frame('Beffen',4.6,-13.2,0.,17.))
hurtigbåt(Frame('Ekspressbåt',-11.4,-19.2,0.,169.))
hurtigruten(Frame('Kystruten',-22.,27.,0.,128.))
rng = Random(1070)
småbåter = Frame('Småbåter')
# Berths along Bryggen, the fish market and Strandkaien, all in wharf axes.
for u,w,l,yaw,slag,tone in (
        (-3.7,-.62,2.4,2.,1,'Blå lakk'),(.6,-.5,1.6,181.,0,'Ferniss'),(3.1,-.52,1.4,3.,0,'Hvit lakk'),
        (7.9,-.66,2.5,179.,1,'Grønn lakk'),(12.2,-.6,2.5,-2.,2,'Ferniss'),(15.8,-.6,2.2,183.,1,'Rød lakk'),
        (17.9,-3.2,2.4,176.,2,'Hvit lakk'),(17.8,-5.1,1.8,182.,0,'Ferniss'),(17.7,-7.,2.6,178.,1,'Blå lakk'),(17.8,-9.,2.3,183.,2,'Ferniss'),
        (17.7,-11.1,2.1,177.,1,'Hvit lakk'),(17.9,-13.,1.8,184.,0,'Hvit lakk'),(17.6,-15.2,2.8,180.,1,'Rød lakk'),(17.8,-17.4,2.6,177.,2,'Hvit lakk'),
        (17.8,-19.5,1.9,181.,0,'Ferniss'),(17.5,-21.7,2.7,179.,1,'Grønn lakk'),(17.8,-24.,2.5,183.,2,'Ferniss'),(17.8,-26.2,2.,178.,0,'Hvit lakk'),
        (14.6,-28.7,2.9,3.,1,'Blå lakk'),(11.2,-28.6,3.4,181.,2,'Hvit lakk'),(7.7,-28.8,2.4,-2.,0,'Ferniss'),(4.3,-28.6,3.3,2.,1,'Rød lakk'),
        (.6,-28.6,3.6,178.,2,'Ferniss'),(-2.9,-28.8,2.4,4.,0,'Hvit lakk'),(-6.2,-28.6,3.,181.,1,'Grønn lakk'),(-9.6,-28.6,3.3,-1.,2,'Hvit lakk'),
        (12.8,-30.9,2.3,1.,0,'Hvit lakk'),(9.4,-31.,2.9,180.,2,'Ferniss'),(5.9,-30.9,2.2,2.,0,'Ferniss'),(-.9,-31.,2.8,-1.,1,'Hvit lakk'),
        (-4.6,-30.9,2.4,182.,0,'Ferniss'),(-8.2,-31.,2.7,0.,2,'Blå lakk'),(-14.6,-30.6,2.9,3.,1,'Rød lakk'),(-18.4,-29.6,3.2,178.,2,'Ferniss'),
        (10.6,-22.4,1.8,38.,0,'Hvit lakk'),(-4.6,-9.2,2.5,24.,2,'Hvit lakk'),(-16.4,-9.4,1.7,-28.,0,'Ferniss')):
    x, d = kai(u,w)
    f = småbåter.child(x,d,rng.uniform(-.02,.02),turn+yaw)
    (snekke if slag == 0 else skøyte if slag == 1 else seilbåt)(f,l,tone,rng)
brygge2 = Frame('Flytebrygge',0.,0.,0.,turn)
for i in range(33):
    brygge2.box(-11.6+i*.88,-29.75,.16,.86,.8,.12,'Eik' if i%2 else 'Dekk')
    if i%4 == 0: brygge2.tube((-11.6+i*.88,-29.34,-.4),(-11.6+i*.88,-29.34,.9),.055,'Tjære',n=6)
brygge2.box(2.4,-29.75,.03,29.,.7,.18,'Granitt')
for u in (-6.4,2.,10.6):
    plate(brygge2,[(u-.3,-34.,.6),(u+.3,-34.,.6),(u+.3,-30.1,.22),(u-.3,-30.1,.22)],.05,'Eik')
    for s in (-1,1): brygge2.tube((u+s*.28,-34.,.95),(u+s*.28,-30.1,.56),.014,'Hvitmalt',n=4)
for x,d,l,yaw in ((-20.4,18.,1.7,30.),(-23.6,36.,1.9,-15.),(-20.6,41.,1.5,60.)):
    seilbåt(småbåter.child(x,d,0.,yaw),l,'Hvit lakk',rng)
finish()

# --- Summits -----------------------------------------------------------------------------

group('20  •  Master og taubane')
for navn,lys in (('Fjern rød','b8362f'),('Fjern hvit','e4e0dc'),('Fjern grå','85858f')):
    flate(navn,lys,lys,.8)


def mast(navn, fjell, u, h, farger, luft, n=7, hus=True):
    """A lattice mast on a painted summit, h in frame metres."""
    x, d, z = fjell.crest(u)
    k = 1/lens.scale(d)
    b = city_parts()
    for i in range(n):
        b.tube((0,0,(i/n)*h*k-.05),(0,0,((i+1)/n)*h*k-.05),(.042-.026*i/n)*k,farger[i%len(farger)],(.042-.026*(i+1)/n)*k,5)
    b.block(0,0,h*k,.035*k,.035*k,.035*k,'Rød lys')
    if hus:
        b.block(.2*k,0,.06*k,.36*k,.2*k,.15*k,'Fjern hvit')
        for a in (-.1,0.,.1): b.block((.2+a)*k,-.105*k,.07*k,.055*k,.01*k,.06*k,'Stue • gyllen')
    bd.put(b,navn,x,d-.1,z,haze=luft,paint=True)
    return x, d-.1, z


surface('Rød lys','ff4a34',glow=4.)
topp1 = mast('Ulriken • mast',ulriken,7.72,1.,('Fjern rød','Fjern hvit'),.16)
mast('Rundemanen • mast',rundemanen,-7.4,.46,('Fjern rød','Fjern hvit'),.3)
mast('Rundemanen • radio',rundemanen,-6.3,.32,('Fjern grå','Fjern grå'),.3,hus=False)
mast('Sandviksfjellet • pilen',rundemanen,-13.4,.36,('Fjern grå','Fjern grå'),.3,hus=False)
# Ulriksbanen swings from Haukeland up to the summit station, a red and a white car on the way.
b = city_parts()
a, c = Vector(årstad.slope(9.4,.1)), Vector((topp1[0]+.25,topp1[1]-.5,topp1[2]+.14))
prev = None
for i in range(17):
    q = i/16
    p = a.lerp(c,q)-Vector((0,0,1.1*q*(1-q)))
    if prev: b.tube(prev,p,.024,'Fjern grå',n=3)
    if i in (6,11):
        b.block(p.x,p.y,p.z-.18,.27,.18,.27,'Fjern rød' if i == 6 else 'Fjern hvit')
        b.block(p.x,p.y-.1,p.z-.15,.21,.02,.1,'Stue • gyllen')
    prev = p
b.block(a.x,a.y,a.z-.08,.44,.34,.34,'Fjern hvit')
b.block(a.x,a.y,a.z+.11,.54,.42,.06,'Fjern grå')
for i in (-1,0,1): b.block(a.x+.13*i,a.y-.175,a.z-.06,.08,.02,.12,'Stue • gyllen')
bd.put(b,'Ulriksbanen',0,0,0,haze=.16,paint=True)

# --- Life on the quays -------------------------------------------------------------------

group('21  •  Kailiv')
for navn,lys,mørk in (('Duk rød','bf3327','8c231d'),('Duk oransje','e0803a','b85c27'),('Duk hvit','f1ece0','cfc6b5'),('Duk blå','36618c','274768'),
                      ('Is','dfe9ec','b5c7cf'),('Laks','e98a5e','c9643e'),('Reke','e26a4c','b94530'),('Bronse','5f6b58','3b4539'),
                      ('Regn gul','e8bd35','b98d22'),('Regn rød','c23b30','8e2822'),('Regn blå','2f5f93','22476f'),('Regn grønn','4c7a5b','355841'),
                      ('Regn svart','32353d','202229'),('Regn beige','c9b08a','9c8461'),('Bukse','3b4252','272c39'),('Hud','d9a07c','b57b59')):
    flate(navn,lys,mørk,.62)
for i,tone in enumerate(('3f5c2c','55763a','6f9345','8caa52','a9bf63','c0cc78')):
    foliage('Lauv %d'%i,tone)
lauv = ['Lauv %d'%i for i in range(6)]
for i,tone in enumerate(('d6455b','f0c24a','f2ead9','c06aa8','e8793a')):
    flate('Blomst %d'%i,tone,tone,.6)
regntøy = ('Regn gul','Regn gul','Regn gul','Regn rød','Regn rød','Regn blå','Regn blå','Regn grønn','Regn svart','Regn beige','Duk hvit')


def folk(f, x, d, z, rng, paraply=.2, mål=1.):
    """One walker in rain gear, some under an umbrella."""
    h = rng.uniform(.5,.6)*mål*(1. if rng.random() < .88 else .66)
    p = f.child(x,d,z,rng.uniform(0.,360.))
    jakke = rng.choice(regntøy)
    for s in (-1,1):
        p.tube((s*.055*h,s*.07*h*rng.random(),0),(s*.045*h,0,.46*h),.045*h,'Bukse' if rng.random() < .8 else 'Regn svart',n=4)
    p.tube((0,0,.36*h),(0,0,.84*h),.155*h,jakke,.1*h,6)
    p.lump(0,0,.92*h,.075*h,.08*h,.095*h,jakke if rng.random() < .45 else 'Hud',n=6)
    if rng.random() < paraply:
        p.tube((.1*h,0,.6*h),(.1*h,0,1.2*h),.012*h,'Jern',n=3)
        p.tube((.1*h,0,1.08*h),(.1*h,0,1.3*h),.36*h,rng.choice(('Regn rød','Regn svart','Regn gul','Duk blå','Duk hvit')),.02*h,8)


def parasoll(f, x, d, z, r, mat):
    f.tube((x,d,z),(x,d,z+.98),.018,'Eik',n=5)
    f.tube((x,d,z+.84),(x,d,z+1.04),r,mat,.02,8)
    f.tube((x,d,z+.8),(x,d,z+.845),r,mat,r,8)
    f.tube((x,d,z+.27),(x,d,z+.3),.19,'Eik',n=8)
    for a in range(3):
        f.box(x+.34*cos(2.1*a+x),d+.34*sin(2.1*a+x),z+.1,.13,.13,.2,'Eik')


def kasser(f, x, d, z, rng, n=5):
    """Stacked fish boxes."""
    for k in range(n):
        g = f.child(x+rng.uniform(-.24,.24),d+rng.uniform(-.14,.14),z+.05+.1*(k%3),rng.uniform(-20,20))
        g.box(0,0,0,.27,.18,.095,rng.choice(('Is','Duk blå','Duk hvit','Oransje')))


kaifolk = Frame('Folk • Bryggen')
bord = Frame('Uteservering')
rng = Random(1360)
for i in range(58):
    folk(kaifolk,*kai(rng.uniform(-19.,19.),rng.choice((rng.uniform(.7,1.4),rng.uniform(1.6,3.1)))),flatt,rng,.16)
for i,u in enumerate((-8.7,-7.7,-5.9,-4.9,-1.7,-.7,1.5,2.5,5.,6.,8.4,9.5,13.1,14.2)):
    x, d = kai(u,2.75+rng.uniform(-.08,.08))
    parasoll(bord,x,d,flatt,.44,'Duk hvit' if i//2%2 else 'Duk rød')
utstyr = Frame('Kaiutstyr')
for i in range(26):
    x, d = kai(-19.+i*1.46,.36)
    utstyr.tube((x,d,flatt),(x,d,flatt+.17),.07,'Jern',.085,7)
for u in (-10.6,-2.5,4.,11.3,16.8):
    kasser(utstyr,*kai(u,.9),flatt,rng)
måker = Frame('Måker')
for x,d,z,w,a in ((-2.6,-15.4,2.6,.36,20.),(-1.4,-17.,3.5,.34,-35.),(.7,-15.8,2.1,.36,60.),(6.1,-22.6,2.9,.38,10.),(7.4,-20.4,3.8,.34,-20.),
                  (-8.6,-24.6,2.4,.38,40.),(-14.2,-13.4,3.1,.34,15.),(12.6,-24.,3.,.38,-50.),(1.8,-26.6,2.7,.38,30.),(-5.2,-7.2,3.3,.32,-10.)):
    f = måker.child(x,d,z,a)
    f.lump(0,0,0,.05*w,.2*w,.045*w,'Hvit lakk',n=5)
    for s in (-1,1):
        f.face([(0,-.09*w,.01),(s*.34*w,-.05*w,.17*w),(s*.32*w,.08*w,.16*w),(0,.09*w,.01)],'Hvit lakk')
        f.face([(s*.34*w,-.05*w,.17*w),(s*.66*w,.06*w,.1*w),(s*.32*w,.08*w,.16*w)],'Fjern grå')
finish()

# --- Strandkaien and the fish market -----------------------------------------------------

group('22  •  Strandkaien')
ytre, indre = -34., 19.6                       # the harbour's edges on this side and at the market
f = Frame('Kaimur',0.,0.,0.,turn)
f.box(-4.,ytre-1.55,-.04,72.,3.,1.3,'Kaistein')
for i in range(13):
    f.box(indre+1.55,ytre-.9+3.08*(i+.5),-.045,3.,3.08,1.3,'Kaistein')
for i in range(52):
    f.box(-28.4+i*.93,ytre-.2,kaihøyde-.05,.915,.42,.14,'Granitt')
for i in range(36):
    f.box(indre+.2,ytre+.3+i*.95,kaihøyde-.05,.42,.935,.14,'Granitt')
for i in range(30):
    f.box(-26.5+i*1.55,ytre+.08,.1,.14,.14,1.1,'Tjære')
for i in range(21):
    f.box(indre-.08,ytre+1.+i*1.6,.1,.14,.14,1.1,'Tjære')
belegg(-40.,46.,ytre-48.,ytre-.42)
belegg(indre+.42,46.,ytre-.42,5.6)
torg = Frame('Fisketorget',0.,0.,0.,turn)
teltlys = []


def telt(f, b, l, tone, rng):
    """A market stall under striped canvas, fish on ice along the counter."""
    h, r = .86, .46
    for x in (-b/2,b/2):
        for d in (-l/2,l/2):
            f.tube((x,d,0),(x,d,h),.02,'Hvitmalt',n=5)
    n = 8
    for k in range(n):
        a, c = -b/2-.06+(b+.12)*k/n, -b/2-.06+(b+.12)*(k+1)/n
        m = tone if k%2 == 0 else 'Duk hvit'
        for s in (-1,1):
            q = [(a,s*(l/2+.07),h),(c,s*(l/2+.07),h),(c,0,h+r),(a,0,h+r)]
            plate(f,q if s < 0 else q[::-1],.012,m)
            q = [(a,s*(l/2+.075),h-.13),(c,s*(l/2+.075),h-.13),(c,s*(l/2+.075),h+.01),(a,s*(l/2+.075),h+.01)]
            f.face(q if s < 0 else q[::-1],m)
    for s in (-1,1):
        q = [(s*(b/2+.055),-l/2-.05,h),(s*(b/2+.055),l/2+.05,h),(s*(b/2+.055),0,h+r-.01)]
        f.face(q if s > 0 else q[::-1],tone)
    f.box(0,-l*.24,.17,b*.92,.34,.34,'Duk hvit' if rng.random() < .5 else 'Duk blå')
    f.box(0,-l*.24,.36,b*.95,.4,.05,'Is')
    for k in range(9):
        f.lump((k-4)*b*.098,-l*.24+rng.uniform(-.09,.09),.4,.065,.05,.035,rng.choice(('Laks','Laks','Reke','Is','Oransje','Grønn lakk')),n=5,bands=2)
    f.box(0,l*.32,.24,b*.7,.2,.48,'Eik')
    for x in (-b*.28,b*.28):
        f.lump(x,0,h+r*.35,.05,.05,.055,'Lyktelys',n=6)
    teltlys.append(f.p(0,-.1,h-.02))


rng = Random(1276)
toner = ('Duk rød','Duk oransje','Duk rød','Duk blå')
for i,u in enumerate((3.5,5.75,8.,10.25,12.5,14.75,17.,19.25,21.5,23.75)):
    telt(torg.child(u,ytre-7.6+rng.uniform(-.1,.1),flatt,rng.uniform(-2.5,2.5)),1.95,1.6,toner[i%4],rng)
for i in range(9):
    telt(torg.child(indre+2.9+rng.uniform(-.1,.1),ytre+4.6+i*2.95,flatt,-90.+rng.uniform(-3,3)),2.05,1.6,toner[(i+1)%4],rng)
for i in range(4):
    telt(torg.child(indre+6.1,ytre+3.4+i*2.95,flatt,90.),2.05,1.6,toner[(i+2)%4],rng)


def bu(f, b, l, e, r, vegg, tak):
    """A boarded quay shed with double doors and floats on the wall."""
    f.box(0,l/2,-.02,b+.06,l+.06,.14,'Granitt')
    f.prism(gavl(b,e,r),0.,l,vegg)
    saltak(f,b,e,r,-.12,l+.1,tak,.1,.05)
    for s in (-1,1):
        f.box(s*(b/2-.03),-.012,e/2,.07,.04,e,'Hvitmalt')
        f.beam((s*(b/2+.09),-.09,e-r*.2/b-.02),(0,-.09,e+r-.02),.1,.06,'Hvitmalt')
        panel(f,s*.24,-.01,.06,.46,.92,'Grønn dør')
        f.box(s*.485,-.02,.53,.05,.05,1.,'Hvitmalt')
    f.box(0,-.02,1.02,1.02,.06,.06,'Hvitmalt')
    vindu(f,0,e+.12,.34,.4,'Rute • varm')
    for k in range(4):
        f.lump(b*.37,-.05,.5+.17*k,.07,.05,.085,'Oransje' if k%2 else 'Duk hvit',n=6)
    s = f.child(b/2,l/2,0.,90.)
    for x in (-.32,.32):
        vindu(s,x*l,.5,.3,.42,'Rute • gyllen')


for u,w,b,l,e,r,vegg,tak in ((-7.9,-41.,2.3,3.,1.35,1.05,'Bryggerød','Mørk panne'),(-5.2,-40.7,2.1,3.2,1.5,1.,'Okergul','Teglpanne'),
                             (-2.65,-41.2,2.2,2.8,1.3,1.05,'Kalkhvit','Mørk panne'),(-10.8,-41.4,2.5,3.,1.45,1.1,'Rustrød','Teglpanne')):
    bu(torg.child(u,w-l,flatt),b,l,e,r,vegg,tak)
finish()

group('23  •  Strandgaten')
biler = Frame('Biler')


def bil(x, d, vinkel, tone, varebil=False):
    f = biler.child(x,d,flatt,vinkel)
    f.prism([(-.72,.12),(.72,.12),(.73,.3),(.42,.35),(-.7,.36)],-.27,.54,tone)
    if varebil:
        f.prism([(-.71,.35),(.4,.35),(.3,.66),(-.7,.68)],-.26,.52,tone)
    else:
        f.prism([(-.56,.35),(.32,.35),(.12,.55),(-.42,.55)],-.23,.46,'Rute • himmel')
        f.box(-.15,0,.555,.5,.42,.02,tone)
    for a in (-.44,.44):
        for s in (-1,1):
            f.tube((a,s*.2,.13),(a,s*.285,.13),.13,'Regn svart',n=8)
    for s in (-1,1):
        f.box(.725,s*.18,.25,.02,.1,.06,'Lyktelys')
        f.box(-.725,s*.18,.27,.02,.1,.05,'Rød lakk')


rng = Random(1905)
for u,w,a,tone,v in ((-1.5,-46.4,4.,'Rød lakk',False),(2.4,-46.6,182.,'Hvit lakk',True),(6.8,-46.4,1.,'Blå lakk',False),(12.4,-46.7,180.,'Regn gul',False),
                     (17.2,-46.4,-2.,'Hvit lakk',False),(23.4,-46.6,178.,'Grønn lakk',True),(28.6,-46.4,1.,'Regn svart',False),
                     (-6.2,-46.6,181.,'Regn beige',False)):
    bil(*kai(u,w),turn+a,tone,v)


flate('Asfalt','4c4b51','3b3a40',.55)
våt('Asfalt')


def holberg(f):
    """Ludvig Holberg looks out from his granite plinth at Vågsallmenningen."""
    for b,z,h,mat in ((1.7,0.,.12,'Granitt'),(1.3,.12,.12,'Granitt'),(.62,.24,.86,'Granitt'),(.76,1.1,.09,'Granitt')):
        f.box(0,0,z+h/2,b,b,h,mat)
    f.tube((-.08,0,1.19),(-.06,0,1.62),.075,'Bronse',.07,6)
    f.tube((.09,.02,1.19),(.05,0,1.62),.075,'Bronse',.07,6)
    f.tube((0,0,1.5),(0,0,2.02),.19,'Bronse',.13,8)
    f.lump(0,-.01,2.17,.085,.09,.11,'Bronse',n=8,bands=4)
    f.tube((-.15,0,2.),(-.27,-.1,1.68),.045,'Bronse',.035,5)
    f.tube((.15,0,2.),(.28,-.12,1.75),.045,'Bronse',.035,5)
    f.tube((.29,-.14,1.8),(.33,-.18,1.19),.014,'Bronse',n=4)
    f.tube((0,0,2.24),(0,0,2.27),.15,'Bronse',.13,8)


holberg(Frame('Holberg',*kai(13.4,-54.2),flatt,turn+8.))
møbler = Frame('Benker')


merker = Frame('Ground cover • gatemerker',0.,0.,0.,turn)
merker.face([(a,b,flatt+.012) for a,b in ((-37.,ytre-14.3),(49.,ytre-14.3),(49.,ytre-10.9),(-37.,ytre-10.9))],'Asfalt')
# Pale bands in the setts run towards the harbour and lead the eye with them.
for k in range(12):
    u = -12.6+k*4.
    if k not in (6,7): merker.box(u,ytre-24.5,flatt+.012,.26,20.2,.016,'Lys stein')
    merker.box(u,ytre-5.7,flatt+.012,.26,10.2,.016,'Lys stein')
for w in (ytre-15.6,ytre-26.4,ytre-32.):
    merker.box(9.4,w,flatt+.006,44.26,.26,.012,'Lys stein')
for i in range(24):
    merker.box(-14.+i*2.05,ytre-12.6,flatt+.018,.9,.07,.014,'Duk hvit')
for u0 in (6.,20.6):
    for k in range(7):
        merker.box(u0+k*.28,ytre-12.6,flatt+.018,.16,2.1,.014,'Duk hvit')
for w0 in (ytre-10.9,ytre-14.3):
    merker.box(6.,w0,flatt+.02,86.,.16,.06,'Granitt')
for i in range(24):
    # A ring of pale setts around the plinth.
    a = i*pi/12
    for r_,b in ((1.75,.44),(2.7,.68)):
        merker.child(13.4+r_*cos(a),-54.2+r_*sin(a),flatt+.02,degrees(a)+90.).box(0,0,0,b,.24,.022,'Granitt' if (i+(r_>2))%2 else 'Lys stein')


def blomstertorg(u, w, rng):
    """Buckets of cut flowers under a parasol."""
    x, d = kai(u,w)
    parasoll(møbler,x,d,flatt,.6,'Duk hvit')
    f, g = møbler.child(x,d,flatt,turn), Frame('Terrace flowers',x,d,flatt,turn)
    for i in range(3):
        f.box(0,-.62+.3*i,.07+.09*i,1.6,.28,.14+.18*i,'Eik')
        for k in range(8):
            p = (-.7+.2*k,-.62+.3*i,.14+.18*i)
            f.tube(p,(p[0],p[1],p[2]+.12),.06,'Kobber' if (k+i)%2 else 'Blå dør',.075,6)
            tone = rng.choice(('Blomst 0','Blomst 1','Blomst 2','Blomst 3','Blomst 4'))
            g.lump(p[0],p[1],p[2]+.15,.085,.085,.05,'Lauv 1',rng,5,2)
            for j in range(5):
                a = 2.4*j
                g.lump(p[0]+.05*cos(a),p[1]+.05*sin(a),p[2]+.2,.034,.034,.03,tone,n=5,bands=2)


def benk(x, d, vinkel):
    f = møbler.child(x,d,flatt,vinkel)
    for k in range(3): f.box(0,-.08+.08*k,.21,.9,.06,.025,'Eik')
    for k in range(2): f.box(0,.13,.3+.09*k,.9,.025,.06,'Eik')
    for s in (-1,1): f.box(s*.36,.03,.11,.04,.24,.2,'Jern')


def bed(u, w, b, l, rng):
    """A raised bed: granite kerb, clipped box and summer flowers."""
    x, d = kai(u,w)
    f, g, h = Frame('Bedkanter',x,d,flatt,turn), Frame('Terrace flowers',x,d,flatt,turn), Frame('Terrace flowers • hekk',x,d,flatt,turn)
    f.box(0,0,.12,b,l,.24,'Granitt')
    h.box(0,0,.2,b-.2,l-.2,.12,'Lauv 0')
    for i in range(round(b*l*42)):
        p, q = rng.uniform(-.5,.5)*(b-.36), rng.uniform(-.5,.5)*(l-.36)
        kant = abs(p) > b/2-.38 or abs(q) > l/2-.38
        if kant: h.lump(p,q,.32,.12,.12,.1,'Lauv %d'%rng.choice((1,2,2,3)),rng,5,2)
        else: g.lump(p,q,.31+.04*rng.random(),.085,.085,.07,rng.choice(('Blomst 0','Blomst 0','Blomst 1','Blomst 2','Blomst 4','Lauv 3')),rng,5,2)


for u,w,b,l in ((7.6,-54.4,2.8,1.3),(19.2,-54.4,2.8,1.3),(11.,-59.4,2.2,1.1),(15.8,-59.4,2.2,1.1)):
    bed(u,w,b,l,Random(round(u*10)))
for u,w,a in ((11.,-51.6,0.),(15.8,-51.6,0.),(10.4,-56.4,80.),(16.4,-56.6,-80.),(5.4,-50.6,0.),(21.,-50.7,0.),
              (-2.,-37.,180.),(1.4,-36.4,180.),(12.6,-36.2,180.),(17.2,-36.2,180.)):
    benk(*kai(u,w),turn+a)
for u,w,mat in ((9.3,-61.,'Duk rød'),(9.1,-62.7,'Duk rød'),(9.2,-64.4,'Duk rød'),(17.9,-61.4,'Duk hvit'),(18.,-63.1,'Duk hvit'),(17.9,-64.8,'Duk hvit')):
    parasoll(møbler,*kai(u,w),flatt,.56,mat)
for u,w in ((25.6,-41.2),(27.9,-41.4),(1.,-41.6)):
    blomstertorg(u,w,Random(round(10*u)))
utstyr = Frame('Kaiutstyr')
gateliv = Frame('Folk • Strandkaien')
rng = Random(1849)
for i in range(200):
    slag = rng.random()
    if slag < .4: u, w = rng.uniform(-15.,24.), rng.uniform(ytre+.9,ytre-5.6)
    elif slag < .6: u, w = rng.uniform(1.,26.), rng.uniform(ytre-9.2,ytre-10.6)
    elif slag < .78: u, w = rng.uniform(indre+.9,indre+1.6), rng.uniform(ytre+1.,2.)
    else: u, w = rng.gauss(13.4,4.4), rng.uniform(-62.,-49.4)
    if hypot(u-13.4,w+54.2) < 1.2 or abs(w+54.4) < 1. and min(abs(u-7.6),abs(u-19.2)) < 1.8 or abs(w+59.4) < .9 and abs(abs(u-13.4)-2.4) < 1.4: continue
    folk(gateliv,*kai(u,w),flatt,rng,.3,1.12)
for u in (-13.6,-3.4,1.2,7.2,11.8,16.4):
    kasser(utstyr,*kai(u,ytre-1.6+rng.uniform(-.3,.3)),flatt,rng,7)
for u,w in ((-13.,ytre-2.6),(4.6,ytre-2.2),(14.4,ytre-2.3)):
    # Nets drying over a trestle, with their corks.
    x, d = kai(u,w)
    f = utstyr.child(x,d,flatt,turn+rng.uniform(-12,12))
    f.tube((-.8,0,.62),(.8,0,.62),.025,'Eik',n=5)
    for s in (-1,1):
        f.tube((s*.7,-.22,0),(s*.7,0,.64),.022,'Eik',n=4)
        f.tube((s*.7,.22,0),(s*.7,0,.64),.022,'Eik',n=4)
        f.face([(-.62,s*.24,.04),(.62,s*.24,.04),(.6,0,.66),(-.6,0,.66)][::-s],'Grønn dør')
    for k in range(7): f.lump(-.6+.2*k,-.25,.06,.045,.045,.045,'Oransje',n=5,bands=2)
for i in range(19):
    x, d = kai(-16.+i*2.15,ytre-.42)
    utstyr.tube((x,d,flatt),(x,d,flatt+.18),.075,'Jern',.09,7)
for i in range(13):
    x, d = kai(indre+.42,ytre+2.+i*2.6)
    utstyr.tube((x,d,flatt),(x,d,flatt+.18),.075,'Jern',.09,7)

# Old houses of Strandgaten rise from the near corners and frame the quay.
nære = Frame('Strandgaten • gårder')
for u,w,b,l,e,r,vegg,tak,a in ((-3.6,-58.6,3.,3.6,2.3,1.5,'Kalkhvit','Teglpanne',-4.),(-.2,-59.6,2.7,3.4,2.6,1.4,'Okergul','Mørk panne',3.),
                               (3.3,-60.2,2.9,3.4,2.2,1.5,'Bryggerød','Teglpanne',-2.),
                               (6.8,-62.6,2.7,3.4,2.5,1.4,'Puss • krem','Mørk panne',2.),(20.3,-62.2,2.7,3.4,2.4,1.5,'Dypbrun','Gammel panne',-2.),
                               (23.6,-59.4,2.8,3.4,2.5,1.4,'Kalkhvit','Mørk panne',2.),(27.,-58.6,3.,3.4,2.3,1.5,'Rustrød','Teglpanne',-3.),
                               (30.4,-57.6,2.8,3.4,2.6,1.4,'Okergul','Teglpanne',2.)):
    x, d = kai(u,w-l)
    f = nære.child(x,d,flatt,turn+a)
    f.prism(gavl(b,e,r),0.,l,vegg)
    saltak(f,b,e,r,-.12,l+.12,tak,.1,.06)
    f.tube((0,-.12,e+r+.06),(0,l+.12,e+r+.06),.06,tak,n=6)
    f.box(.12*b,l*.45,e+r+.1,.34,.3,.7,'Skorstein')
    f.box(0,l/2,.08,b+.06,l+.06,.18,'Granitt')
    for s in (-1,1):
        f.box(s*(b/2-.05),-.014,e/2,.12,.05,e,'Hvitmalt')
        f.beam((s*(b/2+.1),-.1,e-r*.2/b-.03),(0,-.1,e+r-.03),.13,.07,'Hvitmalt')
    f.box(0,-.02,e,b,.07,.08,'Hvitmalt')
    f.box(0,-.018,1.22,b,.05,.05,'Hvitmalt')
    vindu(f,0,e+.28,.36,.55,'Rute • varm')
    for s in (-1,1):
        g = f.child(s*b/2,l/2,0.,90.*s)
        for x_ in (-.32,0.,.32):
            for z in (.5,1.45): vindu(g,x_*l,z,.32,.52,rng.choice(lyse),'Hvitmalt')
    for x_ in (-.3,0.,.3):
        vindu(f,x_*b,1.5,.32,.52,rng.choice(lyse),'Hvitmalt')
        if x_: vindu(f,x_*b,.42,.32,.56,rng.choice(lyse[:5]),'Hvitmalt')
    dør(f,0.,.38,.92,rng.choice(('Grønn dør','Blå dør','Rød dør')))
finish()

# --- Trees and lamps ---------------------------------------------------------------------

group('24  •  Trær og lys')
def lind(x, d, z, h, rng, r=.33):
    """A street tree with a full, rounded crown."""
    f, stamme = Frame('Linden canopy'), Frame('Trestammer')
    first = len(f.parts.faces)
    stamme.tube((x,d,z-.1),(x+.02*h,d,z+.4*h),.03*h,'Bark',.02*h,7)
    summer = rng.choice((0,0,1))
    for i in range(12):
        t = (i+.5)/12
        a, q = 2.4*i+rng.uniform(-.2,.2), r*h*(1-.62*t)*rng.uniform(.7,1.05)
        p = (x+q*cos(a),d+q*sin(a),z+h*(.46+.42*t))
        stamme.tube((x+.02*h,d,z+.36*h),p,.011*h,'Bark',.004*h,4)
        s = h*rng.uniform(.15,.2)*(1.1-.3*t)
        f.spray(*p,s,s,.82*s,lauv[min(5,summer+round(2.6*t+.6))],rng,close=True,shades=lauv)
    f.parts.crown_faces.append((first,len(f.parts.faces),xyz(x,d,z)))


rng = Random(1070)
for u,w,h in ((7.4,-50.2,2.5),(19.4,-50.1,2.6),(2.6,-51.4,2.7),(24.4,-51.2,2.6),(8.6,-57.6,2.7),(18.9,-58.,2.8),(13.6,-61.6,2.6),(11.2,-50.4,2.4),(15.8,-50.3,2.4),(10.9,-65.6,2.6),
              (-8.6,-49.4,2.8),(-12.8,-47.6,2.6),(30.2,-50.,2.8),(16.4,-65.4,2.7),
              (-11.4,8.3,2.),(-10.6,11.4,2.3),(-12.4,13.2,2.2),(-15.4,12.6,2.3),(-20.2,6.4,1.6),(-14.,16.2,2.),(-9.,14.4,1.9),
              (26.6,-37.7,2.3),(22.2,-.9,2.1),(24.4,2.2,2.2),(25.4,-3.8,2.2)):
    x, d = kai(u,w)
    lind(x,d,land(x,d)-.02 if w > 6 else flatt-.02,h,rng)

for i in range(17):
    u = -18.6+i*2.3
    lykt(*kai(u,1.25),flatt,1.35,22. if u > -11. else 14.)
for u in (-7.9,-3.2,1.6,6.2,10.8,15.4):
    # Warm floodlights on the gables, the way the wharf is lit in the evening.
    lamp('Fasadelys',brygge.p(u,.9,kaihøyde+.4),78.,.7,'ffb873',brygge.p(u,front,kaihøyde+3.6))
for i in range(9):
    lykt(*kai(-13.4+i*4.1,ytre-1.05),flatt,1.75,170. if i%2 == 0 else 0.,arm=.2)
for i in range(6):
    lykt(*kai(indre+1.05,ytre+3.+i*5.6),flatt,1.75,140. if i%2 == 0 else 0.,arm=.2)
for u,w,watt in ((9.6,-52.8,210.),(17.4,-52.8,210.),(3.,-49.2,170.),(24.,-49.2,170.),(13.4,-48.9,0.),(-5.8,-49.,170.),(8.4,-59.6,190.),(18.6,-60.2,190.)):
    lykt(*kai(u,w),flatt,1.8,watt,arm=.2)
for i,p in enumerate(teltlys):
    if i%3 == 0: lamp('Teltlys',p,16.,.12,'ffcf8c')
rng = Random(1702)
rng.shuffle(bakkelys)
sterke = []
for x,d,z,s,y in bakkelys:
    ekte = y > -.4 and len(sterke) < 24 and all(hypot(s-a,(y-c)*1.6) > 1.35 for a,c in sterke)
    if ekte: sterke.append((s,y))
    lykt(x,d,z,.44,6. if ekte else 0.,'ffb060',hode=1.6)
for i,(x,d) in enumerate(bygater):
    lykt(x,d,land(x,d),.7,9. if i%3 == 0 else 0.,hode=1.2)
for x,d,z in fjellvei[::3]:
    lykt(x,d-.08,z,.4,0.,hode=1.7)
for p,q,watt in ((kai(-13.4,3.),(kai(-13.7,5.2),3.),48.),(kai(-17.4,4.9),(kai(-17.4,7.4),2.4),48.)):
    lamp('Festningslys',xyz(*p,kaihøyde+.3),watt,.5,'ffc98f',xyz(*q[0],q[1]))
lamp('Kirkelys',xyz(kx-.7,kd-2.4,1.6),40.,.4,'ffd29c',xyz(kx,kd,4.8))
lamp('Kirkelys',xyz(domx-.8,domd-2.6,2.4),40.,.4,'ffd29c',xyz(domx,domd,5.6))
lamp('Kirkelys',xyz(kox-.9,kod-2.7,3.2),30.,.4,'ffd29c',xyz(kox,kod,4.4))
finish()
print('Lamper på lia', len(sterke), 'av', len(bakkelys))

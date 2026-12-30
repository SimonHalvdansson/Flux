"""Le Havre. The Catène de Containers on the Quai de Southampton, from above the outer harbour looking north-west (bearing 320 degrees).

We see the south-east side of everything. From left to right in their true order: the museum MuMa with the pierced concrete sculpture on its
terrace (301 degrees), the beach (315), the lighthouse of the Cap de la Hève (318), the arches (320), the tower of St Joseph's (325), the
Volcan (342) and the town hall (350). The open Channel and the evening sun are in the west, on the left.

Liberties: museum, Volcan and town hall stand closer to the arches than they do, and distances shrink towards the horizon. The quay faces us a
little more, the footbridge crosses its basin slantwise. The 36 containers are split 21 to 15. The nearer quay with its crane, garden and stall, the
three-master and the boats are invented."""
from math import asinh, atan2, ceil, cos, cosh, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from city_kit import city_paving
from civic import tricolour
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 14., 3.5
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
PRES, LOIN, skyline = 10., 104., .4345          # the quays are level up to PRES, the sea meets the skyline at LOIN


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Béton clair','e8ddc9','cdbfa6'), ('Béton ocre','dfc8a0','bfa57c'), ('Béton rose','e2c0a8','c39c84'), ('Béton gris','d0cabd','aaa396'), ('Béton sable','dccdb1','bbaa8a'),
        ('Béton chaud','d6bd9c','b39a78'), ('Béton brut','cfc7b8','a59c8c'), ('Béton du port','bdb5a7','938b7e'), ('Enduit blanc','fbf8f1','e6e0d4'), ('Pierre','d0c4ae','a99c86'),
        ('Granit','bcb1a2','8f8577'), ('Mur de quai','9a9184','6a6156'), ('Dalles','d9cfbd','b9ad98'), ('Dalles claires','e6ddcb','c9bea8'), ('Pavés','c5b8a4','a29580'),
        ('Enrobé','73757c','56585f'), ('Gazon','83a355','5b7d3c'), ('Galets','d9cdb6','b3a68e'), ('Sable mouillé','a99a80','857760'), ('Enrochement','988f84','6b635a'),
        ('Gravillon','b7afa2','938b7f'), ('Zinc','a9b1b4','838d92'), ('Ardoise','6a727b','4c535c'), ('Brique','b3664a','8a4a36'), ('Bois','9a7350','6e4f36'), ('Pont','c79c6a','a27a4d'),
        ('Écorce','7b6955','54453a'), ('Craie','f6f1e4','d8d0bd')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
city_paving(material('Dalles'),.9,.9,radians(-13.))
city_paving(material('Dalles claires'),.6,.6,radians(-13.))
city_paving(material('Béton du port'),2.2,2.2,radians(-42.7))
for name,tone in (
        ('Blanc','fbf9f3'), ('Crème','f1e6cf'), ('Rouge','cf382c'), ('Bleu','2b66ab'), ('Bleu clair','74b2d6'), ('Marine','20365f'), ('Vert','2f8a5c'), ('Vert clair','8fbf4e'), ('Jaune','f4c23c'),
        ('Orange','ee7d2e'), ('Rose','e26d94'), ('Violet','7b55a8'), ('Turquoise','38b0ab'), ('Noir','27282d'), ('Carène','8c3b2f'), ('Ocre','d9a552'), ('Toile','f6f0e2'), ('Peau','dca27b'),
        ('Peau claire','efc1a2'), ('Peau foncée','a26b48'), ('Cheveux','3a2b23'), ('Blond','b8925d'), ('Gomme','2b2b30'), ('Porte','54443a'), ('Grue','e3b13a'), ('Grue sombre','b98a24'),
        ('Gréement','43382f'), ('Vergue','c98f4b')):
    surface(name,tone,.52)
surface('Coque noire','2a2d35',.36,.05)
surface('Aluminium','cdd4d6',.34,.45,texture=('b3bcc0',(2.2,2.2,2.2),.003))
surface('Lames','eef0ed',.62,texture=('d9dcd8',(2.,2.,2.),.003))
surface('Acier','8d979b',.45,.35,texture=('6c767b',(2.2,2.2,2.6),.005))
surface('Fer','31363a',.42,.4)
surface('Inox','c9cfd1',.25,.7)
surface('Verre','35505f',.16,.3)
surface('Verrière','a7c3cb',.16,.25)
surface('Or','e3b340',.3,.75)
surface('Lanterne','ffd693',.32,glow=6.)
surface('Feu blanc','fff0c8',.3,glow=8.)
surface('Feu rouge','ff3a2c',.32,glow=6.)
surface('Feu vert','36e79a',.32,glow=5.)
surface('Fanal','fff3cf',.2,glow=22.)


def lueur(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


vitres = []
for i,(base,shade,tint,gain) in enumerate((
        ('5a7485','344a59','986549',.02), ('66777f','3a434c','c78747',.05), ('4e6675','2c3943','ffc065',.6),
        ('4f4f54','26262c','ffbe73',1.5), ('5a4a44','2c2429','ef9340',1.15), ('655f5d','2d2c33','ffcf8c',1.9))):
    vitres.append('Vitre %d'%i)
    surface(vitres[-1],base,.24,.2,(shade,(6.,6.,2.),.001))
    lueur(vitres[-1],tint,gain,(.45,.02,.35,.95,1.05))
for i,(base,shade,gain) in enumerate((('3f6272','243f4c',.55), ('4b707f','2c4a57',.9), ('355565','1e3542',.35))):        # the glazed skin of the museum
    surface('Vitre du musée %d'%i,base,.2,.1,(shade,(1.2,1.2,2.),.001))
    lueur('Vitre du musée %d'%i,'ffd9a0',gain,(.4,.02,.25,.95,1.05))

for family,tones in (
        ('Platane',('33502d','456636','5a7e3f','729348','8ca957','a8c064','c4d27c')),
        ('Pin',('26402f','325039','426347','557653','6d8c60','87a16f','a3b684')),
        ('Haie',('3a5633','4d6c3a','628143','7a974f','94ab5f','aebe74','c8ce8d'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d8436a','f4bb3e','9a92d6','f3ead8','e98fae')):
    foliage('Fleur %d'%i,tone,(tone,(9.,9.,9.),.02))


def vitre(rng, chaud=False):
    return vitres[rng.choice((2,3,3,4,4,5) if chaud else (0,0,0,1,1,2,2,3,4,5))]


def vitrail(name, large, haut, gain, tons):
    """A lattice of concrete filled with small panes, each in a colour of its own. They glow at night."""
    mat = surface(name,'b9ad9b',.62)
    nt = mat.node_tree
    add, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']
    def maths(op, a, b=0., clamp=False):
        node = add('ShaderNodeMath')
        node.operation, node.use_clamp = op, clamp
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,(int,float)):
                socket.default_value = v
            else:
                link(v,socket)
        return node.outputs[0]
    geo = add('ShaderNodeNewGeometry')
    P, N = geo.outputs['Position'], geo.outputs['True Normal']
    def vector(op, a, b):
        node = add('ShaderNodeVectorMath')
        node.operation = op
        link(a,node.inputs[0])
        link(b,node.inputs[1])
        return node
    def z(v):
        node = add('ShaderNodeSeparateXYZ')
        link(v,node.inputs[0])
        return node.outputs[2]
    along, up = maths('DIVIDE',z(vector('CROSS_PRODUCT',N,P).outputs[0]),large), maths('DIVIDE',z(P),haut)
    cell = add('ShaderNodeCombineXYZ')
    for socket,v in zip(cell.inputs,(maths('FLOOR',along),maths('FLOOR',up),maths('ROUND',maths('DIVIDE',vector('DOT_PRODUCT',N,P).outputs['Value'],.31)))):
        link(v,socket)
    chance = add('ShaderNodeTexWhiteNoise')
    chance.noise_dimensions = '3D'
    link(cell.outputs[0],chance.inputs[0])
    ramp = add('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    points = ramp.color_ramp.elements
    while len(points) < len(tons):
        points.new(.5)
    for i,tone in enumerate(tons):
        points[i].position = i/len(tons)
        points[i].color = color(tone)
    link(chance.outputs['Value'],ramp.inputs[0])
    def within(v, half):
        return maths('MULTIPLY',maths('SUBTRACT',half,maths('ABSOLUTE',maths('SUBTRACT',maths('FRACT',v),.5))),16.,True)
    pane = maths('MULTIPLY',within(along,.43),within(up,.43))
    glass, wall = add('ShaderNodeMixRGB'), add('ShaderNodeMixRGB')
    glass.inputs[0].default_value = .34
    glass.inputs[1].default_value = color('3a3f47')
    link(ramp.outputs[0],glass.inputs[2])
    link(pane,wall.inputs[0])
    wall.inputs[1].default_value = color('cbbfac')
    link(glass.outputs[0],wall.inputs[2])
    link(wall.outputs[0],bs.inputs['Base Color'])
    link(ramp.outputs[0],bs.inputs['Emission Color'])
    lit = add('ShaderNodeMath')
    lit.operation = 'MULTIPLY'
    link(pane,lit.inputs[0])
    for frame,phase in moments:
        key(lit.inputs[1],'default_value',gain*{'dawn':.35,'day':.015,'evening':.16,'dusk':.9,'night':1.}[phase],frame)
    link(lit.outputs[0],bs.inputs['Emission Strength'])


vitrail('Claustra',.088,.112,2.3,('ff9b2e','ffc23d','ff6a2a','ffd77a','e8432f','ffb35a','8fcf5a','ff8a3c','4fb5c9','ffcf52','c569c9','ff7a33','ffe19a','4f8fe0'))


# --- The lie of the land ---------------------------------------------------------------------

_recul = lens.recede(PRES,-.75,LOIN,skyline)
_d = np.linspace(-95.,130.,1126)
_m = np.array([_recul(e) for e in _d.tolist()])


def mer(d):
    """Height of the water."""
    return np.interp(d,_d,_m) if np.ndim(d) else float(np.interp(d,_d,_m))


def franc(d):
    """Height of the quays above the water."""
    k = np.interp(d,(-10.,10.,40.,LOIN),(.75,.75,.4,.12))
    return k if np.ndim(d) else float(k)


def sol(d):
    return mer(d)+franc(d)


def petit(d):
    """How much things shrink on their way to the horizon."""
    k = np.exp(-.85*np.clip((np.asarray(d,float)-8.)/96.,0.,1.))
    return k if np.ndim(d) else float(k)


def place_en(u, d):
    """x of something that shall appear at u in the frame."""
    return u/lens.scale(d,sol(d))


def bord(x):
    """The edge of the Quai de Southampton."""
    return -7.2-.231*(x-.4)


def ville(s, r):
    """A point of the rebuilt city: s metres to the right along the quay, r metres inland from the first row of blocks."""
    return .4+.974*s+.225*r, 9.8-.225*s+.974*r


def sud(s, r):
    """A point of the near quay: s metres along its edge to the right, r metres in from the water."""
    return -17.5+.735*s-.678*r, -30.5-.678*s-.735*r


def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def courbe(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[-1]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def a_droite(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


plage = [(-9.6,30.5),(-8.1,37.),(-6.4,45.),(-4.8,53.),(-3.5,60.),(-2.5,70.),(-1.9,80.),(-1.65,92.),(-1.5,LOIN)]          # the waterline of the beach
port = [(-16.9,7.),(-13.,7.6),(-9.2,8.6),(-7.5,10.4),(-7.1,14.),(-7.1,27.)]                                                # the quays of the marina
greve = [(x+1.3*petit(d),d) for x,d in plage]                                                                              # the paving ends under the shingle
terre = [(-16.4,bord(-16.4)),(80.,bord(80.)),(110.,LOIN)]+greve[::-1]+[plage[0]]+port[::-1]+[(-17.7,5.4),(-17.9,.6),(-17.4,-2.2)]
bassin = [(17.6,5.1),(48.,-1.9),(50.6,8.4),(18.6,15.8)]                                                                    # the Bassin du Commerce
rive_sud = [sud(-46.,17.),sud(-9.,0.),sud(80.,0.),sud(80.,60.),sud(-60.,60.)]


def dedans(loop, X, D):
    """True for the points inside an outline."""
    inside = np.zeros(np.shape(X),bool)
    for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1]):
        if b != q:
            inside ^= ((b > D) != (q > D)) & (X < (p-a)*(D-b)/(q-b)+a)
    return inside


def dense(loop, step, closed=True):
    """The outline with extra points, so that no edge is longer than step."""
    out = []
    for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1] if closed else loop[1:]):
        n = max(1,ceil(hypot(p-a,q-b)/step))
        out += [(a+(p-a)*i/n,b+(q-b)*i/n) for i in range(n)]
    return out if closed else out+[loop[-1]]


def ecart(line, X, D):
    """Distance of points from a polyline."""
    best = np.full(np.shape(X),1e9)
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((X-p[0])*u+(D-p[1])*v)/max(1e-9,u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(X-p[0]-t*u,D-p[1]-t*v))
    return best


def nappe(name, loop, mat, step=1.6, lift=-.05, trou=None, level=sol):
    """Ground inside an outline, in small enough triangles to follow the falling land. trou is left open."""
    rim = dense(loop,step)
    rings = [rim]+([dense(trou,step)] if trou else [])
    xs, ds = zip(*rim)
    X, D = np.meshgrid(np.arange(min(xs)+.5*step,max(xs),step),np.arange(min(ds)+.5*step,max(ds),step))
    use = dedans(rim,X,D)
    X, D = X[use], D[use]
    edge = np.array([p for r in rings for p in r])
    clear = np.array([np.min((edge[:,0]-x)**2+(edge[:,1]-d)**2) > (.45*step)**2 for x,d in zip(X,D)],bool) if len(X) else use[use]
    points, sides = [], []
    for r in rings:
        k = len(points)
        points += [Vector(p) for p in r]
        sides += [(k+i,k+(i+1)%len(r)) for i in range(len(r))]
    points += [Vector(p) for p in zip(X[clear].tolist(),D[clear].tolist())]
    vs, _, fs, *_ = delaunay_2d_cdt(points,sides,[],1,1e-4)
    if trou:
        middle = np.array([[sum(vs[i][a] for i in f)/len(f) for a in (0,1)] for f in fs])
        fs = [f for f,hole in zip(fs,dedans(trou,middle[:,0],middle[:,1])) if not hole]
    return mesh(name,[xyz(p.x,p.y,level(p.y)+lift) for p in vs],[tuple(f) for f in fs],mat)


# --- Building blocks ---------------------------------------------------------------------------

def panneau(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisme(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def rond(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def ruban(f, line, r0, r1, z, mat):
    """A strip between two offsets of a sampled line, z above the ground."""
    for a,b in zip(line,line[1:]):
        f.face([(x,d,sol(d)+z) for x,d in (a_droite(a,r1),a_droite(b,r1),a_droite(b,r0),a_droite(a,r0))],mat)


def tourne(f, x=0., d=-1., marge=.12):
    """True if a wall of the frame with this normal can be seen from the camera, with some room for the tabs."""
    n = x*f.x+d*f.d
    way = xyz(lens.x,lens.d,lens.z)-f.origin
    return (n.x*way.x+n.y*way.y)/hypot(way.x,way.y) > -marge


def mur_de_quai(name, line, mur='Mur de quai', rand='Granit', breite=.24, step=1.2, defenses=0.):
    """A quay along a stretch of bank, with the water on the right-hand side, its coping with mitred corners and rubber fenders."""
    f = Frame(name)
    line = dense(line,step,False)
    way = [atan2(q-b,p-a) for (a,b),(p,q) in zip(line,line[1:])]
    way = [way[-1],*way,way[0]] if line[0] == line[-1] else [way[0],*way,way[-1]]
    corner = []                                    # from each point to the inner edge of the coping
    for (a,b),s,t in zip(line,way,way[1:]):
        bend = (t-s+pi)%(2*pi)-pi
        e = breite*petit(b)/max(.45,cos(.5*bend))
        corner.append((-e*sin(s+.5*bend),e*cos(s+.5*bend)))
    for (a,b),(p,q),(u,v),(s,t) in zip(line,line[1:],corner,corner[1:]):
        f.face([(a,b,mer(b)-.3),(p,q,mer(q)-.3),(p,q,sol(q)-.05),(a,b,sol(b)-.05)],mur)
        f.face([(a,b,mer(b)-.02),(p,q,mer(q)-.02),(p-.04*s,q-.04*t,mer(q)+.1),(a-.04*u,b-.04*v,mer(b)+.1)],'Sable mouillé')
        f.face([(a-.2*u,b-.2*v,sol(b)-.08),(p-.2*s,q-.2*t,sol(q)-.08),(p-.2*s,q-.2*t,sol(q)+.03),(a-.2*u,b-.2*v,sol(b)+.03)],rand)
        f.face([(a-.2*u,b-.2*v,sol(b)+.03),(p-.2*s,q-.2*t,sol(q)+.03),(p+s,q+t,sol(q)+.03),(a+u,b+v,sol(b)+.03)],rand)
    if defenses:
        for a,b,way in courbe(line[::3]+line[-1:],defenses)[1:-1]:
            g = f.child(a,b,0.,degrees(way))
            g.box(0.,-.08,mer(b)+.36,.16,.12,.56,'Gomme')


# --- The outer harbour and the Channel -----------------------------------------------------------

# What is under way, as (x, d, heading, length, strength of the wake).
route = [(4.5,-45.,157.,3.5,1.),(-11.6,-17.4,14.,3.1,.8),(11.4,-22.6,188.,4.6,.7),(15.4,-34.,28.,2.9,.7),(-18.6,-9.6,152.,2.,.5),(-24.,40.,200.,2.,.4),(-13.4,52.,20.,1.5,.3),(-19.,66.,30.,1.4,.3)]


def eau():
    """Water that mirrors the sky as a level sheet although it falls towards the horizon, with lanes of wind, foam and the light of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.1),('Metallic',.3),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('10505f')
    ramp.color_ramp.elements[1].color = color('2c8492')
    out = ramp.outputs[0]
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def product(a, b):
        node = add('ShaderNodeMath')
        node.operation = 'MULTIPLY'
        link(a,node.inputs[0])
        link(b,node.inputs[1])
        return node.outputs[0]
    fall, back, level = add('ShaderNodeAttribute'), add('ShaderNodeVectorMath'), add('ShaderNodeVectorMath')
    fall.attribute_name = 'Pente'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Fond','6fc0b2'),('Vent','7fb2c2')):
        mix = add('ShaderNodeMixRGB')
        link(field(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.8
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The path of light lies below the setting sun, and at dawn below the rising one.
    path = add('ShaderNodeMixRGB')
    link(field('Soir'),path.inputs[1])
    link(field('Matin'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.2,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f4fbfa')
    lace = add('ShaderNodeMath')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    link(product(field('Écume'),grain((3.2,3.2,1.),.2,.5)),lace.inputs[0])
    link(product(field('Écume'),grain((10.,10.,1.),.26,.46)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def sillage(X, D):
    """White water behind whatever is under way."""
    out = np.zeros(X.shape)
    fine = np.interp(D,(-52.,-24.,-6.,24.,26.),(.13,.13,.22,.34,.7))        # no finer than the rows of the sheet
    for x,d,turn,l,power in route:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.13*l-.24*(back+.3*l))/(fine+.03*back))**2)*np.exp(-back/(1.3*l))*(s < .42*l)
        trail = np.exp(-(v/(np.maximum(fine,.06+.1*l)+.1*back))**2)*np.exp(-back/(2.*l))*(s < -.36*l)
        out = np.maximum(out,power*np.maximum(.8*arms,trail))
    return out


def attributs(ob, fields):
    for label,values in fields.items():
        vector = values.ndim == 2
        ob.data.attributes.new(label,'FLOAT_VECTOR' if vector else 'FLOAT','POINT').data.foreach_set('vector' if vector else 'value',values.astype(np.float32).ravel())


def rade():
    """Calm water in the harbour, a light swell off the beach, wind on the Channel."""
    eau()
    points, faces, fields = [], [], []
    for rows,n in ((np.concatenate([np.arange(a,b-1e-6,s) for a,b,s in ((-80.,-58.,1.4),(-58.,-40.,.3),(-40.,-8.,.36),(-8.,25.,.5))]+[[25.]]),210),
                   (np.arange(25.,LOIN+.1,1.129),110)):
        t = np.linspace(-1.,1.,n+1)[:,None]
        X = np.array([lens.reach(d)+3. for d in rows])*t
        D = np.broadcast_to(rows,X.shape)
        Z = .012*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.007*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D))
        Z = Z*np.interp(D,(-40.,-8.,30.,60.),(.9,.55,.4,.1))
        shore = ecart(plage,X,D)*np.where(D > 30.5,1.,9.)
        wash = shore-.25-.2*np.sin(1.1*D)-.1*np.sin(2.7*D)
        foam = np.maximum(sillage(X,D),.9*np.exp(-(wash/.45)**2))
        foam = np.maximum(foam,.5*np.exp(-((shore-1.7-.3*np.sin(.7*D))/.4)**2)*(.5+.5*np.sin(.9*D+1.)))
        u = X*np.array([lens.scale(d,mer(d)) for d in rows])
        away = np.clip((D-6.)/60.,0.,1.)
        fields.append({
            'Écume':np.clip(foam,0.,1.),
            'Fond':np.clip(.75*np.exp(-shore/2.6),0.,1.),
            'Vent':np.clip((.05+.34*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.2*away,0.,.6),
            **{label:np.exp(-((u-at)/(.8+.03*np.maximum(0.,-20.-D)))**2)*np.interp(D,(-70.,-28.,20.,80.),(.2,.9,.8,1.)) for label,at in (('Soir',sunset),('Matin',sunrise))}})
        k, m = len(points), X.shape[1]
        points += [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(mer(D)+Z).ravel()),1).tolist()]
        dry = np.zeros(X.shape,bool)               # leave out the cells that lie well below the land
        for loop in (terre,rive_sud):
            dry |= dedans(loop,X,D) & (ecart(loop+loop[:1],X,D) > 1.4)
        i, j = np.nonzero(~(dry[:-1,:-1] & dry[1:,:-1] & dry[1:,1:] & dry[:-1,1:]))
        q = k+i*m+j
        faces += np.stack((q,q+m,q+m+1,q+1),1).tolist()
        slope = np.array([(mer(d+.2)-mer(d-.2))/.4 for d in rows])
        fields[-1]['Pente'] = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3))
    used = np.zeros(len(points),bool)
    used[np.array(faces).ravel()] = True
    new = np.cumsum(used)-1
    ob = mesh('Avant-port',[p for p,u in zip(points,used) if u],[tuple(f) for f in new[np.array(faces)].tolist()],'Fjord',True)
    attributs(ob,{label:np.concatenate([f[label].reshape(-1,3) if label == 'Pente' else f[label].ravel() for f in fields])[used] for label in fields[0]})


def bassin_du_commerce():
    """The long basin behind the quay, with its own sheet of water."""
    (a,b),(c,e),(p,q),(s,t) = bassin
    ni, nj = 60, 22
    def at(i, j):
        u, v = i/ni, j/nj
        x = (a+(c-a)*u)*(1.-v)+(s+(p-s)*u)*v
        d = (b+(e-b)*u)*(1.-v)+(t+(q-t)*u)*v
        return x, d
    pts = np.array([at(i,j) for i in range(ni+1) for j in range(nj+1)])
    X, D = pts[:,0], pts[:,1]
    Z = np.array([sol(d)-.36 for d in D])+.006*np.sin(.8*X+4.1*D)+.004*np.cos(1.9*X-3.2*D)
    ob = grid_mesh('Bassin du Commerce',ni,nj,lambda i,j: xyz(X[i*(nj+1)+j],D[i*(nj+1)+j],Z[i*(nj+1)+j]),'Fjord')
    slope = np.array([(sol(d+.2)-sol(d-.2))/.4 for d in D])
    zero = np.zeros(len(X))
    attributs(ob,{'Écume':zero,'Fond':zero+.12,'Vent':zero+.12,'Soir':zero,'Matin':zero,'Pente':np.repeat((slope/np.hypot(1.,slope))[:,None],3,1)})


# --- La Catène de Containers -----------------------------------------------------------------------

echelle = .351                                     # model metres per metre of the arches, 28 metres high
LONG, LARGE, HAUT = 6.06*echelle, 2.44*echelle, 2.59*echelle
grande, petite = (-1.03,.4,30.,21,8.8), (1.67,-.95,-35.,15,6.)            # middle, bearing, number of containers and rise of the inner side
peintures = ('1f9e98','ee7d2e','f7f3ea','7bc4e0','1f4b8f','b3272c','ffd23f','7a4fa8','d5322c','a8d04a','e85d8f',
             '2563b0','f39c35','2f9a55','f3efe4','c9356e','35b7c4','f4c430','5b3f91','3cb371','e4572e',
             'fbd35a','8c2f2a','9ad0ea','ef6f53','20365f','c4d93d','f29bb5','fbf9f3','f0802a','2f86c9','7db83a','d8432f','8e5bb5','12806a','f2b705')


def racine(f, lo, hi):
    up = f(lo) > 0.
    for _ in range(60):
        mid = (lo+hi)*.5
        lo, hi = (mid,hi) if (f(mid) > 0.) == up else (lo,mid)
    return (lo+hi)*.5


def chainette(n, rise, chord):
    """The inner side of an arch: a hanging chain turned over and cut into n equal chords, as (x, z) from foot to foot."""
    def half(a):
        def y(x):
            return a*(cosh(x/a)-1.)
        x = 0. if n%2 == 0 else racine(lambda t: 2.*t-chord,0.,chord)
        out = [(x,y(x))]
        for _ in range(n//2):
            p, q = out[-1]
            x = racine(lambda t: hypot(t-p,y(t)-q)-chord,p,p+chord)
            out.append((x,y(x)))
        return out
    a = racine(lambda a: half(a)[-1][1]-rise,.35,30.)
    side = [(x,rise-z) for x,z in half(a)]
    return [(-x,z) for x,z in side[::-1]][:-1 if n%2 == 0 else None]+side


def tole(f, w, h, n, mat, creux=.026):
    """A corrugated sheet in the wall plane."""
    step = w/n
    line = [(-.5*w+step*(i+t),creux*k) for i in range(n) for t,k in ((0.,0.),(.3,0.),(.5,1.),(.8,1.))]+[(.5*w,0.)]
    for (a,p),(b,q) in zip(line,line[1:]):
        f.face([(a,p,-.5*h),(b,q,-.5*h),(b,q,.5*h),(a,p,.5*h)],mat)


def conteneur(f, mat):
    """A steel box: x along its length, d outwards from the arch, z along the chain."""
    x, d, z, w = LONG*.5, LARGE*.5, HAUT*.5, .058
    for i in (-1,1):
        for j in (-1,1):
            f.box(i*(x-w*.5),j*(d-w*.5),0.,w,w,2.*z-.004,mat)                                     # corner posts
            f.box(0.,j*(d-.029),i*(z-.036),2.*x-2.*w+.02,.044,.066,mat)                           # rails along the sides
            f.box(j*(x-.029),0.,i*(z-.036),.044,2.*d-2.*w+.02,.066,mat)                           # and across the ends
            for k in (-1,1):
                f.box(i*(x-.035),j*(d-.035),k*(z-.03),.082,.082,.064,'Acier')
    for j in (-1,1):
        f.face([(-x+.05,-d+.05,j*(z-.012)),(x-.05,-d+.05,j*(z-.012)),(x-.05,d-.05,j*(z-.012)),(-x+.05,d-.05,j*(z-.012))][::j],mat)
        tole(f.child(0.,j*(d-.014),0.,0. if j < 0 else 180.),2.*x-2.*w,2.*z-.13,15,mat)
    tole(f.child(-x+.014,0.,0.,-90.),2.*d-2.*w,2.*z-.13,5,mat)
    g = f.child(x-.012,0.,0.,90.)                                                                 # the doors
    panneau(g,0.,0.,0.,2.*d-2.*w,2.*z-.13,mat)
    g.box(.008,-.002,0.,.014,.012,2.*z-.14,'Noir')
    for u in (-.27,-.11,.12,.28):
        g.tube((u,-.016,-z+.07),(u,-.016,z-.07),.011,'Acier',n=4)
        g.box(u,-.02,-.1,.05,.02,.035,'Acier')


def arche(name, at, tons):
    """One chain of containers on its two plinths. Neighbours touch along the inner side and gape on the outer one."""
    cx, cd, turn, n, rise = at
    a = radians(turn)
    along, across, up = xyz(cos(a),sin(a),0.), xyz(-sin(a),cos(a),0.), xyz(0.,0.,1.)
    f, z0 = Frame(name,cx,cd,sol(cd),turn), .2
    line = chainette(n,rise,HAUT+.058)
    for i,((x,z),(s,t)) in enumerate(zip(line,line[1:])):
        l = hypot(s-x,t-z)
        c, q = (s-x)/l, (t-z)/l
        g = f.child()
        g.x, g.d, g.z = across, c*up-q*along, c*along+q*up
        g.origin = f.p(.5*(x+s),0.,z0+.5*(z+t))+g.d*(LARGE*.5)
        if (i*7+n)%5 < 2:                          # the doors of some face us
            g.x, g.d = -g.x, -g.d
        conteneur(g,tons[i])
        g.x, g.d = across, c*up-q*along
        if i:                                      # steel wedges between the boxes
            for u in (-.72,.72):
                h = f.child()
                h.x, h.d, h.z = g.x, g.d, g.z
                h.origin = f.p(x,u,z0+z)+g.d*.1
                h.box(0.,0.,0.,.2,.15,.09,'Acier')
    for x,s in ((line[0][0],-1),(line[-1][0],1)):
        f.box(x+s*.42,0.,.13,1.36,LONG+.34,.28,'Béton brut')
        f.box(x+s*.42,0.,.0,1.7,LONG+.68,.1,'Pierre')
    return f, line


def catene():
    """La Catène de Containers: two chains of 21 and 15 containers, each through the opening of the other."""
    for i,tone in enumerate(peintures):
        surface('Peinture %02d'%i,tone,.42,.05,texture=(tone,(1.5,1.5,1.5),.0))
    names = ['Peinture %02d'%i for i in range(36)]
    f, line = arche('Catène • grande arche',grande,names[:21])
    g, small = arche('Catène • petite arche',petite,names[21:])
    for h,l,watts in ((f,line,230.),(g,small,110.)):
        for x,s in ((l[0][0],-1),(l[-1][0],1)):
            for e in (-1,1):
                h.box(x+s*2.7,e*2.2,.1,.16,.16,.14,'Fer')
            h.light('Catène • projecteur',(x+s*2.9,-2.4,.3),watts,.3,'ffe3bd',(.35*x,0.,.72*max(z for _,z in l)))
    f.light('Catène • projecteur',(-1.,-7.75,.3),520.,.4,'ffe3bd',(.0,0.,8.8))
    f.light('Catène • projecteur',(-4.2,-4.9,.3),340.,.4,'ffe3bd',(-1.4,0.,8.7))


# --- People, cars, trees and street furniture ------------------------------------------------------

habits = ('Blanc','Blanc','Bleu','Rouge','Jaune','Bleu clair','Vert','Rose','Marine','Orange','Turquoise','Crème','Violet')


def personne(f, rng, h=.5, assis=False):
    h *= rng.uniform(.88,1.08)
    cloth, legs = rng.choice(habits), rng.choice(('Marine','Marine','Crème','Porte','Bleu','Noir'))
    skin, step = rng.choice(('Peau','Peau','Peau claire','Peau foncée')), rng.uniform(.02,.1)*h
    if assis:                                      # the seat is at the height of the knees
        for s in (-1,1):
            f.line([(s*.055*h,0.,.29*h),(s*.06*h,-.22*h,.29*h),(s*.06*h,-.25*h,.02*h)],.045*h,legs,n=4)
        low = -.18*h
    else:
        for s in (-1,1):
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=5)
        low = 0.
    for s in (-1,1):
        f.tube((s*.11*h,0.,.76*h+low),(s*.15*h,-s*step-.03*h,.46*h+low),.03*h,skin,n=4)
    f.tube((0.,0.,.42*h+low),(0.,0.,.8*h+low),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h+low,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h+low),(0.,.01*h,h+low),.076*h,rng.choice(('Cheveux','Blond','Bois','Cheveux','Blanc')),.045*h,n=6)


def gens(name, spots, rng, h=.5):
    """Couples and small groups around (x, d, how many), on the ground there."""
    f = Frame(name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.6*h
            p, q = x+r*cos(a)+rng.uniform(-.04,.04), d+r*sin(a)+rng.uniform(-.04,.04)
            personne(f.child(p,q,sol(q)-.03,rng.uniform(0.,360.)),rng,h)


def cycliste(f, rng, h=.5):
    """A cyclist riding towards +x."""
    for x in (-.3,.3):
        f.tube((x*h,-.012,.2*h),(x*h,.012,.2*h),.2*h,'Gomme',n=12)
        f.tube((x*h,-.014,.2*h),(x*h,.014,.2*h),.15*h,'Zinc',n=12)
    f.line([(-.3*h,0.,.2*h),(-.06*h,0.,.55*h),(.26*h,0.,.56*h),(.3*h,0.,.2*h)],.02*h,rng.choice(('Rouge','Bleu','Noir','Turquoise')),n=4)
    for s in (-1,1):
        f.line([(-.08*h,s*.05*h,.66*h),(.1*h,s*.06*h,.5*h),(.02*h,s*.06*h,(.24-.08*s)*h)],.045*h,'Marine',n=4)
        f.tube((.06*h,s*.09*h,.98*h),(.27*h,s*.1*h,.68*h),.03*h,'Peau',n=3)
    f.tube((-.08*h,0.,.62*h),(.05*h,0.,1.04*h),.1*h,rng.choice(('Jaune','Rouge','Bleu clair','Orange')),.12*h,n=6)
    f.lump(.09*h,0.,1.15*h,.075*h,.07*h,.085*h,'Peau',n=6,bands=2)
    f.lump(.08*h,0.,1.19*h,.085*h,.08*h,.07*h,'Blanc',n=6,bands=2)


def banc(f, w=.8):
    f.box(0.,0.,.16,w,.2,.035,'Bois')
    f.box(0.,.12,.3,w,.03,.13,'Bois')
    for s in (-1,1):
        f.box(s*w*.38,.02,.08,.04,.2,.15,'Fer')
        f.box(s*w*.38,.135,.24,.035,.02,.2,'Fer')


def lampadaire(f, h=2.4, watts=0.):
    """A lamp post of the promenade: a slim mast with a column of light at its head, and a real light if watts is given."""
    k = h**.7
    f.tube((0.,0.,0.),(0.,0.,.12*h),.032*k,'Fer',.03*k,n=8)
    f.tube((0.,0.,.1*h),(0.,0.,.84*h),.019*k,'Fer',.015*k,n=6)
    f.tube((0.,0.,.84*h),(0.,0.,.97*h),.032*k,'Lanterne',n=8)
    f.tube((0.,0.,.97*h),(0.,0.,h),.05*k,'Fer',.036*k,n=8)
    f.tube((0.,0.,.825*h),(0.,0.,.845*h),.046*k,'Fer',n=8)
    if watts:
        f.light('Lampadaire',(0.,-.12*h,.9*h),watts,.12,'ffc27c')


def voiture(f, l, lack, van=False):
    """A small car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lack)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],lack if van and i != 1 else 'Verre')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,lack)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Gomme',n=7)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Feu blanc')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Feu rouge')


laques = ('Blanc','Noir','Zinc','Bleu','Rouge','Marine','Blanc','Bleu clair','Zinc','Jaune','Vert')


def arbre(f, h, r, rng, count=11, family='Platane', name='Crown clusters • Platanes', close=False):
    """A full broadleaf crown made of sprays, dark below and pale at the top, on a short trunk."""
    f.tube((0.,0.,-.05),(.02*h,0.,h*.6),.045*h**.7,'Écorce',.026*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        t = (i+.5)/count
        a = 2.39996*i+.7*rng.random()
        q = .7*r*sqrt(max(.03,1.-(2.*t-.9)**2))*rng.uniform(.82,1.1)
        size = r*rng.uniform(.44,.58)*(1.-.2*t)*(11./count)**(.2 if count < 16 else .3)
        crown.spray(q*cos(a),q*sin(a),h*(.4+.5*t),size,size,.86*size,'%s %d'%(family,min(5,max(1,1+round(2.6*t)+rng.randint(0,1)))),rng,n=6,close=close)
    crown.finish_crown(first)


def pin(f, h, rng):
    """A coastal pine: a leaning trunk below flat tufts."""
    lean = .13*h
    f.line([(0.,0.,-.05),(.3*lean,0.,.4*h),(lean,0.,.8*h)],.028*h,'Écorce',n=5)
    crown = f.child(name='Crown clusters • Pins')
    first = len(crown.parts.faces)
    for i in range(6):
        a = 2.4*i+rng.random()
        q, s = .2*h*sqrt((i+.2)/6), h*rng.uniform(.17,.24)
        crown.spray(lean+q*cos(a),q*sin(a),h*(.98-.05*i),s,s,.42*s,'Pin %d'%rng.randint(2,4),rng,n=6)
    crown.finish_crown(first)


def massif(f, w, l, rng, tons=(0,1,3)):
    """A bed of flowers in a low kerb."""
    f.box(0.,0.,.05,w,l,.12,'Pierre')
    g = f.child(name='Terrace flowers • Massifs')
    for i in range(round(34*w*l/.5)):
        x, d, r = rng.uniform(-.45,.45)*w, rng.uniform(-.42,.42)*l, rng.uniform(.05,.09)
        g.lump(x,d,.13+.5*r,r,r,r,'Haie %d'%rng.randint(1,4),rng,n=6,bands=2)
        g.lump(x+.03,d-.02,.15+1.2*r,.55*r,.55*r,.5*r,'Fleur %d'%rng.choice(tons),rng,n=5,bands=2)


def parterre(f, w, l, rng, tons=(0,1,3)):
    """A lawn in a low kerb with a ribbon of flowers along its front."""
    f.box(0.,0.,.02,w,l,.1,'Pierre')
    f.box(0.,0.,.035,w-.14,l-.14,.1,'Gazon')
    g = f.child(name='Terrace flowers • Massifs')
    n = round(w*8)
    for i in range(n):
        for y in (-.36*l,-.2*l):
            x, r = ((i+.5)/n-.5)*(w-.3)+rng.uniform(-.03,.03), rng.uniform(.05,.085)
            g.lump(x,y,.08+.6*r,r,r,r,'Haie %d'%rng.randint(1,4),rng,n=6,bands=2)
            g.lump(x+.02,y-.02,.09+1.3*r,.6*r,.6*r,.55*r,'Fleur %d'%rng.choice(tons),rng,n=5,bands=2)


def haie(a, b, rng, h=.36, tone=2):
    """A clipped hedge between two points of the ground."""
    n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/.4))
    crown = Frame('Crown clusters • Haies')
    first = len(crown.parts.faces)
    for i in range(n+1):
        x, d = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n
        crown.spray(x,d,sol(d)+.55*h,.29,.29,.6*h,'Haie %d'%rng.randint(tone-1,tone+1),rng,n=5)
    crown.finish_crown(first)


vent = 28.                                         # where the wind blows to. All cloth follows it


def sur_place(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


def drapeau(f, h, l, bandes=('Bleu','Blanc','Rouge'), droit=True, o=0.):
    """A flag on its pole."""
    f.tube((0.,0.,0.),(0.,0.,h),.012+.005*h,'Blanc',.009,n=6)
    f.lump(0.,0.,h+.02,.03,.03,.03,'Or',n=6,bands=2)
    tricolour('Drapeaux',*sur_place(f.p(0.,0.,.985*h)),l,bandes,radians(vent+o),vertical=droit)


# --- MuMa and Le Signal ----------------------------------------------------------------------------

musee = -10.5, 2.2, -13.


def muma(rng):
    """The museum of 1961: a low box of glass and aluminium below a floating screen of louvres."""
    f = Frame('MuMa',*musee[:2],sol(2.)-.02,musee[2])
    w, l, h = 7.9, 4.2, 1.72
    f.box(0.,0.,.07,w+.7,l+.7,.18,'Béton brut')
    f.box(0.,-.1,.03,w+1.3,l+1.3,.1,'Pierre')
    f.box(0.,0.,.9,w-.5,l-.5,1.4,'Béton gris')                                   # keeps the light of one side from the other
    sides = ((f.child(0.,-l*.5),w),(f.child(w*.5,0.,0.,90.),l),(f.child(0.,l*.5,0.,180.),w),(f.child(-w*.5,0.,0.,-90.),l))
    for g,long in sides:
        if not tourne(g):
            panneau(g,0.,0.,.16+h*.5,long,h,'Aluminium')
            continue
        n = round(long/.39)
        step = long/n
        for i in range(n):
            x = (i+.5)*step-long*.5
            plain = long > 5. and (i < 3 or i in (9,10))                        # closed bays with grey panels
            for j,(low,up) in enumerate(((.16,.74),(.74,1.3),(1.3,.16+h))):
                panneau(g,x,.0,(low+up)*.5,step,up-low,('Béton gris' if j else 'Aluminium') if plain else 'Vitre du musée %d'%rng.choice((0,0,1,1,2)))
        for i in range(n+1):
            g.box(i*step-long*.5,-.03,.16+h*.5,.03,.08,h,'Aluminium')
        for z in (.16,.74,1.3):
            g.box(0.,-.012,z+.012,long,.05,.035,'Aluminium')
    f.box(0.,0.,.16+h+.05,w+.34,l+.34,.1,'Blanc')
    f.box(0.,0.,.16+h+.12,w-.3,l-.3,.05,'Béton gris')
    # The louvres that shade the glass roof stand on posts well above it.
    top = .16+h+.42
    for i in range(9):
        for y in (-l*.5+.3,0.,l*.5-.3):
            f.tube(((i/8-.5)*(w-.3),y,.16+h+.08),((i/8-.5)*(w-.3),y,top),.018,'Aluminium',n=5)
    for y in (-l*.5-.26,l*.5+.26):
        f.box(0.,y,top,w+.9,.05,.09,'Aluminium')
    for x in (-w*.5-.42,w*.5+.42):
        f.box(x,0.,top,.05,l+.47,.09,'Aluminium')
    n = 34
    for i in range(1,n):
        x = (i/n-.5)*(w+.84)
        f.shape([(x+a,y,top+b) for y in (-l*.5-.23,l*.5+.23) for a,b in ((-.06,-.035),(-.045,-.045),(.06,.035),(.045,.045))],
                [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'Lames')
    # The way in: a flight of steps and a canopy at the corner.
    g = f.child(w*.5-.9,-l*.5)
    for i in range(3):
        g.box(0.,-.42-.16*i,.13-.045*i,1.5,.2,.05,'Pierre')
    g.box(0.,-.3,.98,1.3,.56,.04,'Blanc')
    for s in (-1,1):
        g.tube((s*.56,-.5,.1),(s*.56,-.5,.97),.014,'Aluminium',n=5)
    for x in (-2.6,0.,2.4):
        f.light('MuMa • salle',(x,-l*.5-.9,1.),9.,.3,'ffd9a0')


def le_signal():
    """Adam's concrete eye on the terrace: a pointed leaf, pierced by an opening that frames the harbour."""
    f = Frame('Le Signal',-8.25,-2.6,sol(-2.)-.02,-7.)
    k = 4.5                                        # 22 metres long, a little smaller for its distance
    outer = [(-.5,.185),(-.4,.255),(-.27,.325),(-.12,.365),(.03,.36),(.18,.315),(.33,.235),(.5,.115),(.37,.075),(.24,.035),(.13,.0),(-.02,-.01),(-.17,.0),(-.27,.05),(-.39,.115)]
    inner = [(-.25,.2),(-.17,.26),(-.06,.29),(.06,.28),(.17,.23),(.27,.155),(.16,.115),(.04,.095),(-.08,.1),(-.17,.14)]
    eye, n = (.01,.19), 60
    def reach(loop, a):
        """Where the ray from the eye meets an outline."""
        u, v = cos(a), sin(a)
        best = 0.
        for (x,z),(p,q) in zip(loop,loop[1:]+loop[:1]):
            x, z, p, q = x-eye[0], z-eye[1], p-eye[0], q-eye[1]
            det = u*(q-z)-v*(p-x)
            if abs(det) > 1e-9:
                r, t = (x*(q-z)-z*(p-x))/det, (x*v-z*u)/det
                if r > 0. and -1e-6 <= t <= 1.000001:
                    best = max(best,r)
        return best
    def smooth(loop):
        r = [reach(loop,2*pi*i/n) for i in range(n)]
        for _ in range(2):
            r = [.25*r[i-1]+.5*r[i]+.25*r[(i+1)%n] if abs(r[i]-.5*(r[i-1]+r[(i+1)%n])) < .06 else r[i] for i in range(n)]
        return r
    far, near = smooth(outer), smooth(inner)
    def point(r, i, side):
        a = 2*pi*i/n
        x, z = eye[0]+r*cos(a), eye[1]+r*sin(a)
        deep = .055*(1.-(abs(x)/.56)**2)
        return k*x, side*k*deep, k*z+.14
    vs = [point(r[i],i,s) for s in (-1,1) for r in (far,near) for i in range(n)]
    fs = []
    for i in range(n):
        j = (i+1)%n
        fs += [(i,j,n+j,n+i)[::-1],(2*n+i,2*n+j,3*n+j,3*n+i),(i,2*n+i,2*n+j,j)[::-1],(n+i,3*n+i,3*n+j,n+j)]
    f.shape(vs,fs,'Béton brut')
    f.box(-.05*k,0.,.06,.52*k,.62,.16,'Pierre')
    f.light('Le Signal • projecteur',(-.4,-1.5,.12),14.,.2,'ffdcae',(0.,0.,.8))


# --- The rebuilt city ------------------------------------------------------------------------------

def facade(g, n, etages, pas, haut, rez, trame, fond, rng, balcons=(1,), chaud=False):
    """One side of a block: a frame of posts and floors, plain panels between them and tall windows in their surrounds."""
    w, top = n*pas, rez+etages*haut
    g.face([(-w*.5,.03,rez),(w*.5,.03,rez),(w*.5,.03,top),(-w*.5,.03,top)],fond)
    for i in range(n+1):
        g.box(min(w*.5-.035,max(-w*.5+.035,i*pas-w*.5)),0.,(rez+top)*.5,.055,.074,top-rez,trame)
    for k in range(etages):
        z = rez+k*haut
        g.box(0.,.008,z+.03,w-.01,.06,.06,trame)
        for i in range(n):
            x = (i+.5)*pas-w*.5
            panneau(g,x,.018,z+.265,.18,.33,vitre(rng,chaud))
            g.box(x+.008,.012,z+.265,.012,.014,.33,'Crème')
            for s in (-1,1):
                g.box(x+s*.1,.01,z+.265,.026,.05,.38,trame)
            g.box(x,.006,z+.443,.23,.06,.028,trame)
            g.box(x,.004,z+.086,.23,.07,.024,trame)
        if k in balcons:
            g.box(0.,-.1,z+.025,w-.03,.2,.036,trame)
            for h in (.12,.2):
                g.tube((-w*.5+.03,-.185,z+.03+h),(w*.5-.03,-.185,z+.03+h),.007,'Fer',n=3)
            m = 2*n
            for i in range(m+1):
                g.tube(((i/m-.5)*(w-.07),-.185,z+.04),((i/m-.5)*(w-.07),-.185,z+.23),.006,'Fer',n=3)


def immeuble(f, nx, ny, etages, trame, fond, rng, *, pas=.43, haut=.5, rez=.68, galerie=True, attique=False, balcons=(0,)):
    """A block of the rebuilt city: shops behind a colonnade, storeys in a frame of concrete, a cornice and a flat roof."""
    w, l, top = nx*pas, ny*pas, rez+etages*haut
    deep = .4 if galerie else 0.
    f.box(0.,.5*deep,rez*.5,w-.02,l-deep-.02,rez,fond)
    sides = ((f.child(0.,-l*.5),nx,0),(f.child(w*.5,0.,0.,90.),ny,1),(f.child(0.,l*.5,0.,180.),nx,2),(f.child(-w*.5,0.,0.,-90.),ny,3))
    for g,n,k in sides:
        if tourne(g):
            facade(g,n,etages,pas,haut,rez,trame,fond,rng,balcons if k == 0 else ())
        else:
            g.face([(-n*pas*.5,.03,rez),(n*pas*.5,.03,rez),(n*pas*.5,.03,top),(-n*pas*.5,.03,top)],fond)
    front = sides[0][0]
    f.box(0.,0.,rez-.015,w+.02,l+.02,.07,trame)
    for i in range(nx):                            # shop windows, in the shade of the gallery
        x = (i+.5)*pas-w*.5
        panneau(front,x,deep-.012,.33,.33,.46,vitre(rng,True))
        front.box(x+.17+.045,deep-.02,rez*.5,.05,.06,rez-.05,trame)
    if galerie:
        for i in range(nx+1):
            x = min(w*.5-.05,max(-w*.5+.05,i*pas-w*.5))
            front.tube((x,.05,0.),(x,.05,rez-.04),.043,trame,.037,n=8)
            front.box(x,.05,rez-.07,.12,.12,.04,trame)
    for g,n,k in sides[1:]:
        if tourne(g):
            for i in range(1 if galerie else 0,n):
                panneau(g,(i+.5)*pas-n*pas*.5,.004,.36,.2,.36,vitre(rng))
    f.box(0.,0.,top+.035,w+.2,l+.2,.07,trame)
    f.box(0.,0.,top+.09,w+.12,l+.12,.05,trame)
    z = top+.115
    if attique:                                    # a last storey set back behind a terrace
        f.box(0.,.12,z+.19,w-.5,l-.62,.4,fond)
        g = f.child(0.,-l*.5+.43,z)
        for i in range(nx-1):
            panneau(g,(i-(nx-2)*.5)*pas,-.006,.19,.24,.3,vitre(rng))
        f.box(0.,.12,z+.41,w-.36,l-.48,.05,trame)
        z += .435
        w, l = w-.5, l-.62
    f.face([(-w*.5,-l*.5,z+.004),(w*.5,-l*.5,z+.004),(w*.5,l*.5,z+.004),(-w*.5,l*.5,z+.004)],'Gravillon')
    for i in range(max(2,nx//3)):
        x = ((i+.5)/max(2,nx//3)-.5)*w*.86+rng.uniform(-.1,.1)
        y = rng.uniform(-.2,.25)*l
        if i%2:
            f.box(x,y,z+.13,.26,.13,.26,fond)
            for s in (-.06,.06):
                f.tube((x+s,y,z+.25),(x+s,y,z+.34),.026,'Béton rose',n=6)
        else:
            f.box(x,y,z+.11,.42,.4,.22,trame)
            f.box(x,y,z+.235,.48,.46,.03,fond)
    return z


pierres = (('Béton clair','Béton ocre'),('Béton gris','Béton rose'),('Béton clair','Béton sable'),('Béton sable','Béton chaud'),('Béton clair','Béton rose'),('Béton gris','Béton clair'))


def front_de_mer(rng):
    """The first rows of blocks behind the quay, with the opening of the rue de Paris behind the small arch."""
    f = Frame('Front de mer')
    turn = -13.
    for s,r,nx,ny,etages,look,options in ((-1.6,1.2,7,5,4,0,dict(balcons=(0,3))),(4.3,1.2,8,5,5,1,dict(balcons=(0,),attique=False)),(8.1,1.4,7,5,4,2,dict(attique=True)),
                                          (-1.8,6.,6,4,5,3,dict(balcons=(1,))),(4.1,6.2,7,4,4,4,dict(balcons=(0,),attique=True)),(7.7,6.4,6,4,5,5,dict(balcons=(0,4))),
                                          (11.2,12.9,7,5,5,0,dict(balcons=(0,))),(15.,12.7,8,5,4,2,dict(balcons=(0,3))),(18.9,12.9,7,5,5,4,dict(balcons=(1,),attique=True)),(22.9,12.7,8,5,4,1,dict(balcons=(0,))),
                                          (26.9,12.9,7,5,5,3,dict(balcons=(0,4))),(30.9,12.7,8,4,4,5,dict(balcons=(0,)))):
        x, d = ville(s,r)
        immeuble(f.child(x,d,sol(d)-.03,turn),nx,ny,etages,*pierres[look],rng,**options)
        if r < 2.:
            g = f.child(x,d,sol(d),turn)
            for e in (-1,1):
                g.light('Front de mer • galerie',(e*.22*nx*.43*2.,-ny*.215-.35,.5),4.,.15,'ffc98a')


def saint_joseph():
    """Perret's church: a square nave of raw concrete and above it an octagonal lantern, all of it a lattice of coloured glass."""
    d = 38.
    f = Frame('Saint-Joseph',place_en(6.75,d),d,sol(d)-.03,-13.)
    def ailes(w, z0, z1, n):
        """A square storey with claustra between its pillars."""
        f.box(0.,0.,(z0+z1)*.5,w-.12,w-.12,z1-z0,'Béton sable')
        for a in (0.,90.,180.,270.):
            g = f.child(0.,0.,0.,a).child(0.,-w*.5)
            if not tourne(g):
                continue
            for i in range(n):
                panneau(g,(i-(n-1)*.5)*w/n,.03,(z0+z1)*.5+.04,w/n-.1,z1-z0-.2,'Claustra')
            for i in range(n+1):
                g.box(min(w*.5-.04,max(-w*.5+.04,(i/n-.5)*w)),.0,(z0+z1)*.5,.08,.1,z1-z0,'Béton sable')
        f.box(0.,0.,z1+.03,w+.12,w+.12,.07,'Béton clair')
    ailes(2.8,0.,1.02,6)
    ailes(1.95,1.02,1.72,4)
    r, n = .5, 8
    def octogone(z, r):
        return [(r*cos(pi/8+i*pi/4),r*sin(pi/8+i*pi/4),z) for i in range(8)]
    square = [(x*.8,y*.8,1.78) for x,y in ((1.,.42),(.42,1.),(-.42,1.),(-1.,.42),(-1.,-.42),(-.42,-1.),(.42,-1.),(1.,-.42))]
    f.shape(square+octogone(2.12,.53),[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)],'Béton sable')
    levels = [(2.12,3.42,.5),(3.42,4.52,.465),(4.52,5.18,.41)]
    for z0,z1,r in levels:
        rond(f,[(z0,r-.03),(z1,r-.03)],'Claustra',8)
        for i in range(8):
            a = pi/8+i*pi/4
            f.tube((r*cos(a),r*sin(a),z0),(r*cos(a),r*sin(a),z1),.042,'Béton clair',n=5)
        m = round((z1-z0)/.22)
        for k in range(1,m):
            rond(f,[(z0+(z1-z0)*k/m-.012,r-.012),(z0+(z1-z0)*k/m+.012,r-.012)],'Béton sable',8)
        rond(f,[(z1-.03,r+.03),(z1+.03,r+.035)],'Béton clair',8)
    rond(f,[(5.18,.3),(5.62,.28)],'Claustra',8)
    rond(f,[(5.62,.33),(5.67,.33)],'Béton clair',8)
    rond(f,[(5.67,.17),(5.95,.13),(6.02,.03)],'Béton clair',8)
    f.tube((0.,0.,6.),(0.,0.,6.2),.014,'Fer',n=4)
    f.box(0.,0.,6.14,.1,.016,.016,'Fer')
    for x in (-1.7,1.5):
        f.light('Saint-Joseph • projecteur',(x,-2.2,1.5),26.,.3,'ffcf94',(0.,0.,3.4))


def volcan():
    """Niemeyer's Volcan: a white cone cut off at the top, and its lower companion with a slanting rim, on a sunken square."""
    d = 11.6
    f = Frame('Le Volcan',place_en(13.6,d),d,sol(d)-.03,-13.)
    n = 56
    def cone(g, profile, slant=0., rim=.05, sink=.16):
        ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
        top = profile[-1][0]
        rows = profile+[(top,profile[-1][1]-rim),(top-sink,profile[-1][1]-rim-.03)]
        vs = [(r*u,r*v,z*(1.+slant*u*(z/top)**2)) for z,r in rows for u,v in ring]
        m = len(rows)
        g.shape(vs,[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(m-1) for i in range(n)]+[tuple(range(n*m-n,n*m))],'Enduit blanc')
    cone(f,[(0.,2.),(.1,1.86),(.3,1.62),(.6,1.38),(1.,1.19),(1.45,1.07),(1.9,1.01),(2.3,1.)])
    g = f.child(-2.65,-1.75,0.,200.)
    cone(g,[(0.,1.16),(.08,1.06),(.22,.92),(.45,.8),(.75,.72),(1.1,.69)],.16,.04,.12)
    f.box(0.,-2.6,.03,8.4,3.2,.05,'Dalles claires')
    for x in (-.5,0.,.5):                          # the dark entrance under the big cone
        a = -pi*.5+x*.5
        h = f.child(1.76*cos(a),1.76*sin(a),0.,degrees(a)+90.)
        h.box(0.,.08,.17,.36,.2,.34,'Verre')
        h.box(0.,.0,.36,.4,.3,.05,'Enduit blanc')
    rng = Random(4)
    for x,y in ((2.5,-2.),(3.2,-2.9),(-.9,-3.4),(1.2,-3.2)):
        massif(f.child(x,y,.03,rng.uniform(0.,40.)),.9,.4,rng)
    for x,y,watts,aim in ((-4.6,-3.5,12.,(-2.65,-1.75,.7)),(2.5,-3.5,24.,(0.,0.,1.4))):
        f.light('Le Volcan • projecteur',(x,y,.3),watts,.3,'fff0dc',aim)


def passerelle():
    """The white footbridge over the Bassin du Commerce, hung from one mast."""
    a, b = (20.2,3.8), (24.8,15.4)
    n = 24
    f = Frame('Passerelle du Commerce')
    way = atan2(b[1]-a[1],b[0]-a[0])
    ux, ud = sin(way), -cos(way)
    def at(t, o=0., up=0.):
        x, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
        return x+o*ux, d+o*ud, sol(d)+.06+.62*sin(pi*t)+up
    w = .26
    for i in range(n):
        s, t = i/n, (i+1)/n
        f.face([at(s,w),at(t,w),at(t,-w),at(s,-w)],'Bois')
        f.face([at(s,-w,-.13),at(t,-w,-.13),at(t,w,-.13),at(s,w,-.13)],'Blanc')
        for o in (-w,w):
            quad = [at(s,o,-.13),at(t,o,-.13),at(t,o,.03),at(s,o,.03)]
            f.face(quad if o > 0. else quad[::-1],'Blanc')
            f.tube(at(s,o,.26),at(t,o,.26),.011,'Blanc',n=4)
            f.tube(at(s,o,.14),at(t,o,.14),.007,'Blanc',n=3)
            f.tube(at(s,o,.0),at(s,o,.26),.009,'Blanc',n=3)
    x, d, z = at(.3)
    foot, head = (x+1.1*w*ux,d+1.1*w*ud,sol(d)-.5), (x-.5*(b[0]-a[0])/11.8+1.1*w*ux,d-.5*(b[1]-a[1])/11.8+1.1*w*ud,sol(d)+4.1)
    f.tube(foot,head,.085,'Blanc',.045,n=8)
    foot = (x-1.1*w*ux,d-1.1*w*ud,sol(d)-.5)
    f.tube(foot,(head[0]-.25*w*ux,head[1]-.25*w*ud,head[2]-.05),.085,'Blanc',.045,n=8)
    for t in (.02,.1,.18,.42,.52,.62,.72,.82,.92):
        for o in (-w,w):
            f.tube(at(t,o,.02),head,.007,'Blanc',n=3)


def hotel_de_ville():
    """The town hall: a long low palace with a colonnade and the ribbed tower at its side."""
    d = 45.
    f = Frame('Hôtel de Ville',place_en(17.4,d),d,sol(d)-.03,-13.)
    rng = Random(9)
    f.box(-3.4,.3,.55,6.2,1.5,1.1,'Béton ocre')
    f.box(-3.4,.3,1.14,6.5,1.8,.08,'Béton clair')
    g = f.child(-3.4,-.46)
    for i in range(15):
        g.tube(((i/14-.5)*6.1,-.06,0.),((i/14-.5)*6.1,-.06,1.08),.05,'Béton clair',n=7)
    for i in range(14):
        panneau(g,((i+.5)/14-.5)*6.1,-.004,.56,.24,.72,vitre(rng,True))
    w, h, n, m = 1.24, 3.6, 6, 13
    f.box(0.,0.,h*.5,w-.06,w-.06,h,'Béton ocre')
    for a in (0.,90.,180.,270.):
        g = f.child(0.,0.,0.,a).child(0.,-w*.5)
        if not tourne(g):
            continue
        for i in range(n+1):
            g.box(min(w*.5-.03,max(-w*.5+.03,(i/n-.5)*w)),0.,h*.5,.05,.08,h,'Béton clair')
        for k in range(m):
            for i in range(n):
                panneau(g,((i+.5)/n-.5)*w,.024,(k+.58)*h/m,.125,.17,vitre(rng))
            g.box(0.,.012,(k+1)*h/m-.01,w-.02,.05,.03,'Béton sable')
    f.box(0.,0.,h+.03,w+.14,w+.14,.08,'Béton clair')
    for i in range(-2,3):                          # the open belvedere
        for x,y in ((i*.2,-.42),(i*.2,.42),(-.42,i*.2),(.42,i*.2)):
            f.tube((x,y,h+.07),(x,y,h+.4),.025,'Béton clair',n=5)
    f.box(0.,0.,h+.24,.62,.62,.34,'Béton sable')
    f.box(0.,0.,h+.43,1.04,1.04,.07,'Béton clair')
    f.box(0.,0.,h+.53,.5,.5,.14,'Béton sable')
    f.tube((0.,0.,h+.6),(0.,0.,h+1.05),.012,'Blanc',n=4)
    f.lump(0.,0.,h+1.06,.03,.03,.03,'Feu rouge',n=6,bands=2)
    f.light('Hôtel de Ville • projecteur',(-1.4,-2.4,1.6),22.,.3,'ffd09a',(0.,0.,2.4))


def porte_oceane():
    """The two square towers at the end of the avenue by the beach."""
    rng = Random(12)
    for u,d,h in ((.62,58.,1.95),(1.9,62.,1.95)):
        f = Frame('Porte Océane',place_en(u,d),d,sol(d)-.03,-13.)
        w, n, m = 1.08, 5, 9
        f.box(0.,0.,h*.5,w-.05,w-.05,h,'Béton chaud')
        for a in (0.,90.,270.):
            g = f.child(0.,0.,0.,a).child(0.,-w*.5)
            if not tourne(g):
                continue
            for i in range(n+1):
                g.box(min(w*.5-.03,max(-w*.5+.03,(i/n-.5)*w)),0.,h*.5,.05,.07,h,'Béton clair')
            for k in range(m):
                for i in range(n):
                    panneau(g,((i+.5)/n-.5)*w,.02,(k+.55)*h/m,.12,.13,vitre(rng))
                g.box(0.,.008,(k+1)*h/m-.01,w-.02,.05,.025,'Béton clair')
        f.box(0.,0.,h+.03,w+.12,w+.12,.07,'Béton clair')
        f.box(0.,.1,h+.16,.5,.4,.2,'Béton sable')


def cote(d):
    """x of the waterline at a depth."""
    if d < 27.:
        return port[-1][0]
    return float(np.interp(d,[p[1] for p in plage],[p[0] for p in plage]))


def arriere_plage(d):
    """x where the beach ends and the town begins."""
    return cote(d)+3.1*petit(d)*(1.+.5*exp(-((d-42.)/14.)**2))


def reconstruction(rng):
    """Straight streets of pale concrete behind the first rows, lower houses and gardens towards the hill."""
    t = bd.City('Le Havre • Centre reconstruit',1945,near=16.,far=LOIN,top=skyline,level=sol(16.),turn=radians(-13.),shrink=.44,cell=(6.6,5.4),storey=.47,pitch=.35,street=.46,haze=(.03,.44),start=16.2)
    t.ground = lambda x,d: sol(d)
    church, hall = place_en(6.75,38.), place_en(17.4,45.)
    t.reserve(church,38.,3.6,3.6,radians(-13.))
    t.reserve(church+.9,34.4,3.4,3.,radians(-13.))
    t.reserve(hall-1.7,45.,9.4,2.6,radians(-13.))
    t.reserve(hall-1.7,40.6,9.,5.4,radians(-13.))
    for u,d in ((.62,58.),(1.9,62.)):
        t.reserve(place_en(u,d),d,1.4,1.4,radians(-13.))
    def wo(x, d):
        if d < 16.3 or x < arriere_plage(d)+1.9*petit(d):
            return False
        s, r = (x-.4)*.974-(d-9.8)*.225, (x-.4)*.225+(d-9.8)*.974
        if r < 8.4 and s < 11.2:
            return False
        return not dedans([(10.8,4.),(49.,-3.),(53.2,15.4),(12.6,24.6)],np.array([x]),np.array([d]))[0]
    def art(x, d):
        u = x*lens.scale(d,sol(d))
        if d > 74. or (d > 58. and u < 3.):
            return 'villas'
        return 'quarter'
    t.fill(art,where=wo,fit=True,walls=('efe2ca','e8cfa4','ecc9ae','dcd4c4','e6d6b8','e2c6a2','f1e7d4'),roofs=('8d8a86','9a6a55','7c7f86'),roof=('flat','flat','flat','flat','flat','hip'),floors=(4,4,5,5,6),
           pane=(.44,.62),lamps=0,lit=.32,leafy=1.1,glow=.34,paving='b3a89a',lawn='7f9a58',parks=.09,squares=.03)
    t.stats()


# --- Beach, marina and the head of the harbour ----------------------------------------------------

def la_plage(rng):
    """The shingle beach with its rows of white cabins, each painted in stripes of the rainbow."""
    ds = np.linspace(30.,96.,45)
    left = [(cote(d)-.5,d) for d in ds]
    right = [(arriere_plage(d),d) for d in ds]
    ni, nj = len(ds)-1, 10
    def at(i, j):
        t = j/nj
        d = ds[i]
        x = left[i][0]+(right[i][0]-left[i][0])*t
        z = mer(d)-.06+(sol(d)+.01-mer(d)+.06)*min(1.,t*2.)**.75
        return xyz(x,d,z)
    ob = grid_mesh('Fine shingle',nj,ni,lambda i,j: at(j,i),'Galets')
    f = Frame('Cabanes de plage')
    tons = ('Rouge','Orange','Jaune','Vert clair','Vert','Turquoise','Bleu clair','Bleu','Violet','Rose')
    n = 0
    for row,(share,first) in enumerate(((.5,31.4),(.66,32.),(.82,31.))):
        d = first
        while d < 84.:
            k = petit(d)*1.18
            x = cote(d)+(arriere_plage(d)-cote(d))*share
            way = degrees(atan2(cote(d+1.)-cote(d-1.),2.))
            g = f.child(x,d,sol(d)-.03,-90.-way+rng.uniform(-3.,3.))
            w, l, h = .44*k, .6*k, .42*k
            g.box(0.,0.,h*.5,w,l,h,'Blanc')
            g.face([(-w*.5,-l*.5,h),(w*.5,-l*.5,h),(0.,-l*.5,1.42*h)],'Blanc')
            g.face([(w*.5,l*.5,h),(-w*.5,l*.5,h),(0.,l*.5,1.42*h)],'Blanc')
            over = .05*k
            for s in (-1,1):
                quad = [(s*(w*.5+over),-l*.5-over,h-.02*k),(s*(w*.5+over),l*.5+over,h-.02*k),(0.,l*.5+over,1.46*h),(0.,-l*.5-over,1.46*h)]
                g.face(quad if s > 0 else quad[::-1],('Aluminium','Zinc','Béton gris')[(n+row)%3])
            c = n*3+row
            for side,long in ((g.child(0.,-l*.5),w),(g.child(w*.5,0.,0.,90.),l),(g.child(-w*.5,0.,0.,-90.),l)):
                m = 3 if long < .5*k else 4
                for i in range(m):
                    panneau(side,(i-(m-1)*.5)*long/m,-.012*k,h*.5,long/m*.62,h*.86,tons[(c+i)%10])
            n += 1
            d += .86*k*rng.uniform(.95,1.05)+(1.4*k if rng.random() < .05 else 0.)
    # Bathers and strollers on the shingle, parasols in between.
    for i in range(34):
        d = rng.uniform(31.5,62.)
        k = petit(d)
        x = cote(d)+rng.uniform(.25,.42)*(arriere_plage(d)-cote(d))
        g = f.child(x,d,mer(d)+(sol(d)-mer(d))*.86,rng.uniform(0.,360.))
        if i%4 == 0:
            g.tube((0.,0.,0.),(0.,0.,.5*k),.012*k,'Blanc',n=4)
            rond(g,[(.38*k,.3*k),(.4*k,.29*k),(.52*k,.02)],rng.choice(('Rouge','Jaune','Turquoise','Orange','Rose')),8)
        else:
            personne(g,rng,.42*k)


def coque(f, l, beam, ton, bande, sheer=1., tableau=False, pont='Pont'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if tableau else .3,.97),(-.4,.9 if tableau else .66,.87),(-.2,.99,.8),(0.,1.,.76),(.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Carène',ton,ton,bande,bande,'Bois')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],pont)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],ton)
        last = flanks


def voile(f, a, b, c, belly, mat, n=4, bande=None):
    """A bellied triangular sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t = j/(n+1.)
        row = []
        for i in range(n+1):
            u = i/n
            p = [a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t for k in range(3)]
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(p[k]+belly[k]*q for k in range(3)))
        rows.append(row)
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],bande if bande and j in (1,2) else mat)


def voilier(f, l, bande, wind=1., voiles=True):
    """A sailing yacht, under way or at her berth with the sails stowed."""
    coque(f,l,.29*l,'Blanc',bande,.85,True)
    f.box(-.02*l,0.,.13*l,.36*l,.17*l,.06*l,'Blanc')
    f.box(0.,0.,.135*l,.27*l,.176*l,.026*l,'Verre')
    m = 1.32*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.012*l,'Inox',.007*l,n=4)
    if not voiles:
        f.tube((.06*l,0.,.27*l),(-.36*l,.05*l*wind,.285*l),.026*l,bande,n=5)
        for x in (.5,-.48):
            f.tube((.08*l,0.,.98*m),(x*l,0.,.13*l),.004*l,'Inox',n=3)
        return
    f.tube((.08*l,0.,.23*l),(-.4*l,.06*l*wind,.25*l),.012*l,'Inox',n=4)
    voile(f,(.06*l,0.,.27*l),(-.39*l,.07*l*wind,.28*l),(.07*l,0.,.99*m),(0.,.09*l*wind,0.),'Toile',4,bande)
    voile(f,(.5*l,0.,.17*l),(.02*l,.13*l*wind,.24*l),(.1*l,0.,.9*m),(0.,.08*l*wind,0.),'Toile',4)


def digue(rng):
    """The northern breakwater: a mound of rocks with a walkway, and the red light at its head."""
    line = courbe([(-9.1,29.8),(-13.,29.4),(-17.4,27.2),(-21.6,23.4),(-24.8,18.4),(-26.6,13.6)],.8)
    f = Frame('Digue Nord')
    for a,b in zip(line,line[1:]):
        k, q = petit(a[1]), petit(b[1])
        for s in (-1,1):
            low = [(*a_droite(p,s*1.25*e),mer(p[1])-.25) for p,e in ((a,k),(b,q))]
            top = [(*a_droite(p,s*.45*e),mer(p[1])+.62*e) for p,e in ((a,k),(b,q))]
            quad = [low[0],low[1],top[1],top[0]]
            f.face(quad if s > 0 else quad[::-1],'Enrochement')
        f.face([(*a_droite(a,.46*k),mer(a[1])+.64*k),(*a_droite(b,.46*q),mer(b[1])+.64*q),(*a_droite(b,-.46*q),mer(b[1])+.64*q),(*a_droite(a,-.46*k),mer(a[1])+.64*k)],'Béton brut')
        for s in (-1,1):
            for _ in range(7 if s < 0 else 5):
                t, o = rng.random(), rng.uniform(.5,1.3)*s
                x, d = (a_droite(a,o*k)[i]+(b[i]-a[i])*t for i in (0,1))
                r = rng.uniform(.15,.27)*k
                f.lump(x,d,mer(d)+.62*k*max(0.,(1.25-abs(o))/.8)+.01,r,r*rng.uniform(.75,1.),r*rng.uniform(.6,.8),'Enrochement',rng,n=6,bands=3)
    x, d, _ = line[-1]
    k = petit(d)
    g = f.child(x,d,mer(d))
    rond(g,[(-.3,1.5*k),(.5*k,1.1*k),(.68*k,1.05*k)],'Béton brut',14)
    rond(g,[(.68*k,.36*k),(2.5*k,.24*k)],'Blanc',12)
    rond(g,[(1.35*k,.325*k),(1.95*k,.285*k)],'Rouge',12)
    rond(g,[(2.5*k,.38*k),(2.56*k,.38*k)],'Rouge',12)
    rond(g,[(2.56*k,.17*k),(2.84*k,.17*k)],'Verrière',10)
    rond(g,[(2.84*k,.22*k),(3.02*k,.03)],'Rouge',10)
    g.lump(0.,0.,2.7*k,.09*k,.09*k,.1*k,'Feu rouge',n=8)


def marina(rng):
    """Pontoons full of yachts between the museum and the beach."""
    f = Frame('Port de plaisance')
    boats = Frame('Port de plaisance • voiliers')
    for (a,b),(c,e) in (((-8.,13.4),(-17.6,14.6)),((-7.8,18.4),(-19.2,19.4)),((-7.8,23.2),(-17.8,24.6))):
        k = petit(b)
        n = round(hypot(c-a,e-b)/.5)
        way = atan2(e-b,c-a)
        for i in range(n):
            p, q = i/n, (i+1)/n
            x0, d0, x1, d1 = a+(c-a)*p, b+(e-b)*p, a+(c-a)*q, b+(e-b)*q
            f.shape([(x+o*sin(way),d-o*cos(way),mer(d)+z) for x,d in ((x0,d0),(x1,d1)) for o in (-.15,.15) for z in (.0,.1)],[(1,3,7,5),(0,1,5,4)[::-1],(2,3,7,6)],'Bois')
        m = int(hypot(c-a,e-b)/.62)
        for i in range(m):
            for s in (-1,1):
                if rng.random() < .16:
                    continue
                t = (i+.6)/m
                x, d = a+(c-a)*t, b+(e-b)*t
                l = rng.uniform(1.15,1.65)*k
                o = s*(.24+.5*l)
                voilier(boats.child(x+o*sin(way),d-o*cos(way),mer(d)+.01,degrees(way)+(-90. if s > 0 else 90.)),l,rng.choice(('Bleu','Marine','Rouge','Vert','Jaune','Bleu clair')),rng.choice((-1.,1.)),False)


# --- Horizon ---------------------------------------------------------------------------------------

def horizon():
    """The Channel with ships at anchor, the chalk of the Cap de la Hève with its lighthouse, and the green hill of Sainte-Adresse."""
    bd.water('Manche',near=103.,far=150.,level=mer(103.)-.25,top=skyline+.0004,right=4.,glitter=1.)
    crest = [(-31.,-3.),(-3.,-3.),(-2.2,-.4),(-1.8,.6),(-1.2,1.05),(0.,1.32),(1.,1.47),(2.,1.52),(3.2,1.5),(5.,1.6),(7.,1.45),(9.5,1.75),(12.5,1.7),(16.,1.95),(20.,1.8),(24.,2.1),(31.,2.2)]
    bd.hills('Côte de Sainte-Adresse',crest,150.,skyline+.0004,haze=.24,woods=('557a4c','8fa862'),seed=11,soft=False,rugged=.2,canopy=.035,lights=(110,2.,26.),skirt=lambda u: 0. if u < -2. else 2.6)
    # The chalk, falling sheer into the sea at the cape, with two lines of flint and a cap of clay and turf. Green slopes cover it towards the beach.
    rng, d = Random(8), 141.
    f = Frame('Valley • Cap de la Hève')
    layers = [(0.,'d6c9ab'),(.12,'f4ead3'),(.4,'e6d9bd'),(.46,'fcf5e4'),(.7,'eadec4'),(.75,'fbf3e0'),(.91,'cfb98e')]
    chalk = [bd._matter(t,.1,.05,shade=.92,grain=.5).name for _,t in layers]
    grass, slope = bd._matter('7b9b50',.16).name, bd._matter('789654',.24,shade=.76,grain=1.1).name
    k = 1./lens.scale(d)
    n, west, east = 66, -2.72, 2.4
    def bout(u):
        """Height of the turf at its back."""
        return float(np.interp(u,(-2.72,-2.6,-2.5,-2.46,-2.36,-2.1,-1.6,-1.,0.,1.,1.5,2.4),(.04,.2,.4,.84,1.06,1.2,1.32,1.4,1.47,1.5,1.52,1.53)))
    def haut(u):
        return bout(u)-float(np.interp(u,(-2.5,-2.2,-1.4,0.,.8,1.5),(.02,.1,.2,.2,.12,.0)))+(.025*sin(9.*u)+.02*sin(17.*u+1.) if -2.3 < u < 1.1 else 0.)
    def pied(u):
        """Where the green slope ends and the chalk begins."""
        return float(np.interp(u,(-2.72,-2.2,-1.4,-.8,-.2,.4,.9,1.5,2.4),(0.,.02,.08,.2,.45,.82,1.18,1.52,1.53)))
    def bas(u):
        """The lower edge of that slope, a spur in front of the hill."""
        return float(np.interp(u,(.4,.8,1.2,1.6,2.,2.4),(0.,.13,.52,.74,1.2,1.52)))
    def wall(u, t):
        full = max(0.,haut(u)-pied(u))
        h, e = pied(u)+full*t, 1. if u < 0. else min(1.,full/.2)       # where the chalk runs out it meets the slope
        x, z = lens.at(u,skyline+.0006-h/48.28,d)
        return x, d+e*((.34*sin(1.9*u+.4)+.1*sin(5.1*u+2.)+.04*sin(8.7*u))*(1.-.4*t)+.7*t+1.6*max(0.,-1.9-u))-(1.-e)*(1.8-.8*h), z
    def pente(u, h):
        """A point of the green slope, all of it in one plane."""
        e = d-1.8+.8*h
        x, z = lens.at(u,skyline+.0006-h/48.28,e)
        return x, e, z
    us = [west+(east-west)*i/n for i in range(n+1)]
    net = [[wall(u,t) for t in [t for t,_ in layers]+[1.]] for u in us]
    for i,(u,v) in enumerate(zip(us,us[1:])):
        for j,tone in enumerate(chalk):
            f.face([net[i][j],net[i+1][j],net[i+1][j+1],net[i][j+1]],tone)
        (x,z), (e,y) = lens.at(u,skyline+.0006-bout(u)/48.28,d+4.6), lens.at(v,skyline+.0006-bout(v)/48.28,d+4.6)
        if u > -2.45:
            f.face([net[i][-1],net[i+1][-1],(e,d+4.6,y),(x,d+4.6,z)],grass)
        if pied(v) > .02:
            f.face([pente(u,bas(u)),pente(v,bas(v)),pente(v,pied(v)),pente(u,pied(u))],slope)
    # The lighthouse of the Hève: an octagonal white tower with a red lantern.
    u, h = -.66, .56*k
    x, z = lens.at(u,skyline-(bout(u)-.07)/48.28,d+3.)
    g = Frame('Valley • Phare de la Hève',x,d+3.,z)
    white, red = bd._matter('fffaf0',.05,.05,shade=.9).name, bd._matter('d23b2c',.05,.05).name
    rond(g,[(-.2*h,.2*h),(.06*h,.2*h),(.06*h,.13*h),(.72*h,.09*h)],white,8)
    rond(g,[(.72*h,.14*h),(.77*h,.14*h)],red,8)
    rond(g,[(.77*h,.08*h),(.9*h,.08*h)],'Fanal',8)
    rond(g,[(.9*h,.115*h),(1.02*h,.02*h)],red,8)
    g.box(.34*h,0.,.06*h,.4*h,.2*h,.2*h,white)
    # Villas on the hill of Sainte-Adresse and Ingouville.
    v = Frame('Valley • Villas de la côte')
    walls = [bd._matter(t,.2,.05).name for t in ('f1e6d2','ead2b4','f6f1e6','dcc0a4','e6d8c4')]
    roofs = [bd._matter(t,.2,.05).name for t in ('9c5a47','6d727c','a9674e','7d6a62')]
    for i in range(150):
        u = rng.uniform(.8,24.)
        full = float(np.interp(u,[p[0] for p in crest],[p[1] for p in crest]))
        t = rng.uniform(.16,.86)
        e = 140.-3.*(1.-t)
        x, z = lens.at(u,skyline-full*t/48.28,e)
        w, h = rng.uniform(.13,.24)*k, rng.uniform(.1,.17)*k
        g, wall_, roof = v.child(x,e,z,rng.uniform(-24.,10.)), rng.choice(walls), rng.choice(roofs)
        g.box(0.,0.,h*.2,w,w*.8,h*1.4,wall_)
        g.shape([(s*w*.56,y*w*.46,h*.88) for y in (-1,1) for s in (-1,1)]+[(-w*.3,0.,h*1.45),(w*.3,0.,h*1.45)],[(0,1,5,4),(3,2,4,5),(1,3,5),(2,0,4)],roof)
        for s in (-.26,.02,.27):
            if rng.random() < .8:
                panneau(g,s*w,-w*.4-.02,h*.5,.13*w,.32*h,rng.choice(vitres))
    for u,d,l,turn,hull in ((-7.5,99.,2.9,.12,'2f4f73'),(-13.6,100.,2.5,pi-.2,'7d3a30'),(-20.2,98.,3.3,.24,'3d4a42'),(-17.2,101.,1.9,pi+.1,'2f4f73')):
        bd.put(bd.ship(l,'container',hull=hull),'Rade • porte-conteneurs',u/lens.scale(d,mer(d)),d,mer(d)-.02,turn,haze=.16)


# --- Ships and boats in the harbour ---------------------------------------------------------------

def bateau_pilote(f, l):
    """The pilots' white launch, with two men at the rail."""
    coque(f,l,.31*l,'Blanc','Marine',1.05,True,'Béton gris')
    for s in (-1,1):                               # a fender of rubber all around
        f.line([(-.47*l,s*.125*l,.115*l),(-.2*l,s*.163*l,.1*l),(.16*l,s*.15*l,.105*l),(.36*l,s*.1*l,.13*l),(.49*l,s*.012*l,.18*l)],.016*l,'Gomme',n=5)
    prisme(f,[(-.24*l,-.1*l),(.1*l,-.1*l),(.17*l,-.05*l),(.17*l,.05*l),(.1*l,.1*l),(-.24*l,.1*l)],.1*l,.2*l,'Blanc')
    low = [(-.18*l,-.092*l),(.09*l,-.092*l),(.15*l,-.045*l),(.15*l,.045*l),(.09*l,.092*l),(-.18*l,.092*l)]
    up = [(-.17*l,-.08*l),(.05*l,-.08*l),(.1*l,-.04*l),(.1*l,.04*l),(.05*l,.08*l),(-.17*l,.08*l)]
    for i in range(6):
        j = (i+1)%6
        f.face([(*low[i],.2*l),(*low[j],.2*l),(*up[j],.285*l),(*up[i],.285*l)],vitres[2])
        f.tube((*low[i],.2*l),(*up[i],.285*l),.008*l,'Blanc',n=4)
    prisme(f,[(-.21*l,-.094*l),(.07*l,-.094*l),(.13*l,0.),(.07*l,.094*l),(-.21*l,.094*l)],.285*l,.303*l,'Orange')
    f.tube((-.08*l,0.,.3*l),(-.1*l,0.,.5*l),.009*l,'Blanc',n=5)
    f.box(-.09*l,0.,.41*l,.018*l,.15*l,.016*l,'Blanc')
    f.tube((-.093*l,0.,.45*l),(-.093*l,0.,.468*l),.034*l,'Blanc',n=10)
    f.lump(-.1*l,0.,.51*l,.013*l,.013*l,.014*l,'Feu blanc',n=6,bands=2)
    f.lump(-.1*l,0.,.485*l,.012*l,.012*l,.012*l,'Feu rouge',n=6,bands=2)
    for i in range(9):                             # the rail
        x = (-.44+.105*i)*l
        w = .135*l*(1. if x < .1*l else max(.12,1.-((x/l-.1)/.42)**2))
        for s in (-1,1):
            f.tube((x,s*w,.1*l),(x,s*w,.19*l),.0045*l,'Inox',n=3)
            if i < 8:
                y = x+.105*l
                v = .135*l*(1. if y < .1*l else max(.12,1.-((y/l-.1)/.42)**2))
                f.tube((x,s*w,.19*l),(y,s*v,.19*l),.0045*l,'Inox',n=3)
    f.line([(.02*l+.055*l*cos(a*pi/4),-.101*l,.15*l+.03*l*sin(a*pi/4)) for a in range(9)],.007*l,'Orange',n=4)
    rng = Random(3)
    for x,y in ((-.33,.04),(-.36,-.05)):
        g = f.child(x*l,y*l,.115*l,rng.uniform(0.,360.))
        h = .5
        personne(g,rng,h)


def remorqueur(f, l, ton='Rouge'):
    """A harbour tug with a dark hull, a wheelhouse of glass and a towing hook."""
    coque(f,l,.36*l,ton,'Noir',1.25)
    for s in (-1,1):
        f.line([(-.47*l,s*.1*l,.15*l),(-.2*l,s*.19*l,.13*l),(.16*l,s*.17*l,.135*l),(.36*l,s*.12*l,.17*l),(.49*l,s*.012*l,.23*l)],.022*l,'Gomme',n=5)
    prisme(f,[(-.16*l,-.11*l),(.2*l,-.11*l),(.25*l,-.05*l),(.25*l,.05*l),(.2*l,.11*l),(-.16*l,.11*l)],.12*l,.31*l,'Blanc')
    prisme(f,[(-.02*l,-.09*l),(.14*l,-.09*l),(.19*l,-.04*l),(.19*l,.04*l),(.14*l,.09*l),(-.02*l,.09*l)],.31*l,.46*l,'Blanc')
    prisme(f,[(-.024*l,-.094*l),(.142*l,-.094*l),(.194*l,-.042*l),(.194*l,.042*l),(.142*l,.094*l),(-.024*l,.094*l)],.36*l,.43*l,'Verre','Blanc')
    prisme(f,[(-.05*l,-.11*l),(.16*l,-.11*l),(.22*l,0.),(.16*l,.11*l),(-.05*l,.11*l)],.46*l,.478*l,'Orange')
    for s in (-1,1):
        f.tube((-.1*l,s*.07*l,.3*l),(-.11*l,s*.07*l,.5*l),.03*l,'Marine',n=8)
        for i in range(3):
            panneau(f.child((-.09+.12*i)*l,s*.11*l,0.,90.+90.*s),0.,-.003*l,.24*l,.05*l,.05*l,vitres[(3,1,4)[i]])
    f.tube((.06*l,0.,.47*l),(.05*l,0.,.74*l),.009*l,'Blanc',n=5)
    f.box(.055*l,0.,.6*l,.014*l,.13*l,.014*l,'Blanc')
    f.lump(.05*l,0.,.75*l,.015*l,.015*l,.015*l,'Feu blanc',n=6,bands=2)
    f.tube((-.28*l,-.07*l,.18*l),(-.28*l,.07*l,.18*l),.05*l,'Ocre',n=10)
    for s in (-1,1):
        for x in (-.02,.18):
            f.tube((x*l,s*.2*l,.1*l),(x*l,s*.17*l,.1*l),.045*l,'Gomme',n=9)


def bac(f, l):
    """A small ferry with an open upper deck and its passengers."""
    coque(f,l,.25*l,'Blanc','Bleu',.95)
    f.box(-.04*l,0.,.155*l,.72*l,.2*l,.11*l,'Blanc')
    f.box(-.04*l,0.,.216*l,.76*l,.22*l,.014*l,'Bleu')
    for s in (-1,1):
        g = f.child(-.04*l,s*.1*l,0.,90.+90.*s)
        for i in range(12):
            panneau(g,(i/11-.5)*.66*l,-.004*l,.165*l,.042*l,.052*l,vitres[(3,5,4)[i%3]])
        f.box(-.12*l,s*.105*l,.262*l,.58*l,.005*l,.005*l,'Inox')
        f.box(-.12*l,s*.105*l,.242*l,.58*l,.004*l,.004*l,'Inox')
        for i in range(9):
            f.tube(((-.4+.07*i)*l,s*.105*l,.22*l),((-.4+.07*i)*l,s*.105*l,.264*l),.003*l,'Inox',n=3)
    for i in range(16):
        x, y = (-.38+.034*i)*l, (-.06,0.,.06)[i%3]*l
        f.tube((x,y,.222*l),(x,y,.272*l),.013*l,habits[(3*i)%len(habits)],n=6)
        f.lump(x,y,.286*l,.01*l,.01*l,.012*l,'Peau',n=5,bands=2)
    prisme(f,[(.17*l,-.08*l),(.26*l,-.08*l),(.29*l,-.03*l),(.29*l,.03*l),(.26*l,.08*l),(.17*l,.08*l)],.22*l,.31*l,'Blanc')
    prisme(f,[(.168*l,-.082*l),(.262*l,-.082*l),(.293*l,-.032*l),(.293*l,.032*l),(.262*l,.082*l),(.168*l,.082*l)],.255*l,.292*l,'Verre','Blanc')
    f.tube((-.2*l,0.,.22*l),(-.215*l,0.,.34*l),.034*l,'Bleu',.031*l,n=10)
    f.tube((.2*l,0.,.31*l),(.19*l,0.,.45*l),.006*l,'Blanc',n=4)
    f.lump(.19*l,0.,.455*l,.01*l,.01*l,.01*l,'Feu blanc',n=5,bands=2)


def trois_mats(f, k, rng):
    """A three-masted barque at the quay, bow towards +x, her yards bare. All measures in metres of the ship."""
    def p(*v):
        return tuple(k*c for c in v)
    def bout(a, b, r, mat='Gréement', end=None, n=3):
        f.tube(p(*a),p(*b),k*r,mat,None if end is None else k*end,n)
    def lisse(v):
        """The sheer of the rail."""
        return 3.5+2.2*max(0.,(v-.5)/.5)**2+1.3*max(0.,(.42-v)/.42)**2
    def flanc(v, z):
        """A point of the hull's side. v runs from the stern to the stem, z from the water up."""
        h = min(1.,max(0.,z/lisse(v)))
        aft, stem = -15.4-3.6*h**.7, 16.6+2.6*h**1.5
        if v < .45:
            t = (.45-v)/.45
            s = max(0.,1.-t**(2.3+1.6*h))**(1./(1.+1.1*h))
        else:
            t = max(0.,(v-.55)/.45)
            s = max(0.,1.-t**(1.9+.75*h))**(1./(.95+.35*h))
        return aft+(stem-aft)*v, 3.9*(.93+.07*h)*s*(1.+.1*min(0.,z)), z
    n, share = 34, (0.,.2,.46,.6,.76,.86,.95,1.)
    def level(v, j):
        return -1. if j == 0 else .35 if j == 1 else .35+(lisse(v)-.35)*share[j-1]
    tones = ('Carène','Coque noire','Coque noire','Blanc','Coque noire','Coque noire','Or','Vergue')
    for s in (-1,1):
        rows = [[(lambda q: p(q[0],s*q[1],q[2]))(flanc(i/n,level(i/n,j))) for j in range(9)] for i in range(n+1)]
        for a,b in zip(rows,rows[1:]):
            for j in range(8):
                quad = [a[j],b[j],b[j+1],a[j+1]]
                f.face(quad if s < 0 else quad[::-1],tones[j])
    def pont(v):
        return lisse(v)-(.15 if v < .24 or v > .86 else .95)
    inner = [(v,flanc(v,lisse(v))) for v in [.004+i*.992/n for i in range(n+1)]]
    for (v,a),(w,b) in zip(inner,inner[1:]):
        z = pont((v+w)*.5)
        c, e = flanc(v,z), flanc(w,z)
        f.face([p(c[0],-c[1]+.15,z),p(e[0],-e[1]+.15,z),p(e[0],e[1]-.15,z),p(c[0],c[1]-.15,z)],'Pont')
        for s in (-1,1):
            f.face([p(c[0],s*(c[1]-.15),z),p(e[0],s*(e[1]-.15),z),p(b[0],s*(b[1]-.12),b[2]),p(a[0],s*(a[1]-.12),a[2])][::-s],'Crème')
    for i in range(12):                            # painted ports in the white band
        v = .2+.05*i
        for s in (-1,1):
            x, y, z = flanc(v,.35+(lisse(v)-.35)*.53)
            x2, y2, _ = flanc(v+.01,z)
            g = f.child(k*x,k*s*y,k*z,degrees(atan2(s*(y2-y),x2-x))+(180. if s > 0 else 0.))
            panneau(g,0.,-.007,0.,k*.55,k*.36,'Coque noire')
    # Deckhouses, boats, hatch and wheel.
    for x,z,w,l,h in ((8.6,pont(.7),2.8,3.4,2.),(-3.6,pont(.42),3.,5.4,2.),(-11.6,pont(.18),2.6,3.4,1.5)):
        f.box(*p(x,0.,z+h*.5),*p(l,w,h),'Vergue')
        f.box(*p(x,0.,z+h+.06),*p(l+.4,w+.4,.14),'Blanc')
        for s in (-1,1):
            g = f.child(k*x,s*k*w*.5,0.,90.+90.*s)
            for i in range(3):
                panneau(g,k*(i-1)*l*.28,-.004,k*(z+.62*h),k*.6,k*.6,vitre(rng,True))
    f.box(*p(3.4,0.,pont(.6)+.35),*p(3.,2.2,.7),'Bois')
    for x,y in ((-3.6,2.3),(-3.6,-2.3)):
        coque(f.child(*p(x,y,pont(.42)+2.5)),k*4.6,k*1.5,'Blanc','Vergue',.9)
    wheel = [p(-15.2,.8*cos(i*pi/5),pont(.08)+1.1+.8*sin(i*pi/5)) for i in range(10)]
    f.line(wheel+wheel[:1],k*.07,'Bois',n=4)
    # Bowsprit with its stays.
    a, tip = (17.6,0.,5.2), (27.6,0.,8.2)
    bout(a,tip,.3,'Vergue',.12,8)
    def beaupre(t):
        return tuple(a[i]+(tip[i]-a[i])*t for i in range(3))
    q = beaupre(.5)
    strut = q[0]-.3, 0., q[2]-2.1
    bout(q,strut,.07,'Blanc',n=4)
    for t in (.5,.98):
        bout(beaupre(t),strut,.045)
    bout(strut,(17.9,0.,1.6),.05)
    for s in (-1,1):
        bout(beaupre(.97),(16.6,s*2.,4.8),.045)
    # Masts: fore and main with square yards, the mizzen with gaff and boom.
    masts = ((9.8,31.4,.03,True),(-.6,33.4,.045,True),(-10.,28.6,.06,False))
    yards = ((10.2,15.4,.26),(14.6,14.2,.23),(18.2,12.4,.2),(22.2,10.2,.17),(26.,7.8,.14))
    fly = []
    for m,(x0,top,lean,square) in enumerate(masts):
        def at(z, x0=x0, lean=lean):
            return x0-lean*z
        g = top/33.4
        hune, barres = 12.6*g, 21.6*g
        bout((at(2.6),0.,2.6),(at(hune),0.,hune),.32,'Vergue',.28,9)
        bout((at(hune),0.,hune),(at(barres),0.,barres),.25,'Vergue',.2,8)
        bout((at(barres)+.25,0.,barres-1.2),(at(top)+.25,0.,top),.15,'Vergue',.07,7)
        f.lump(*p(at(top)+.25,0.,top+.1),k*.2,k*.2,k*.14,'Or',n=6,bands=2)
        f.box(*p(at(hune)+.35,0.,hune),*p(1.9,2.8,.16),'Blanc')
        f.box(*p(at(barres)+.15,0.,barres),*p(1.,1.8,.12),'Blanc')
        fly.append((at(top)+.25,0.,top))
        turn = radians(38. if m == 0 else 34.)     # braced round, as in harbour
        for z,length,r in yards if square else ():
            z, length = z*g, length*g
            x, half = at(z)+.6, length*.5
            def arm(u, dz=0., out=0., x=x, z=z, half=half):
                return x+out-u*half*sin(turn), u*half*cos(turn), z+dz
            for s in (-1,1):
                bout(arm(0.),arm(s),r,'Vergue',.5*r,7)
                lift = min(top-.6,z+.28*length)
                bout(arm(.95*s),(at(lift)+.15,0.,lift),.035)
                bout(arm(.86*s,.2),arm(.05*s,.24),.07,'Toile',.13,5)                    # sails furled along the yard
        for s in (-1,1):
            low = [(at(3.6)-.4-.95*i,s*3.75,lisse((at(3.6)-.4-.95*i+17.5)/36.)) for i in range(5)]
            high = (at(hune)+.1,s*.6,hune-.2)
            for q in low:
                bout(q,high,.045)
            for i in range(1,9):
                t = i/9.5
                bout(*[tuple(q[c]+(high[c]-q[c])*t for c in range(3)) for q in (low[0],low[-1])],.028)
            low = [(at(hune)+.3-.65*i,s*1.36,hune+.08) for i in range(3)]
            high = (at(barres),s*.22,barres-.2)
            for q in low:
                bout(q,high,.036)
            for i in range(1,7):
                t = i/7.5
                bout(*[tuple(q[c]+(high[c]-q[c])*t for c in range(3)) for q in (low[0],low[-1])],.024)
            for z,back in ((barres,5.2),(.93*top,6.8)):
                x = at(3.6)-back
                bout((x,s*3.6,lisse(max(0.,(x+17.5)/36.))),(at(z),s*.08,z),.036)
    for (x0,top,lean,_),(x1,top1,lean1,_) in zip(masts,masts[1:]):
        for z,low in ((12.4,4.),(21.,13.),(.95*top1,.62*top)):
            bout((x1-lean1*z,0.,z),(x0-lean*low-.4,0.,low),.04)
    x0, top, lean, _ = masts[0]
    for z,t in ((12.4,-.05),(20.,.4),(25.,.7),(30.,.98)):
        bout((x0-lean*z,0.,z),beaupre(max(0.,t)) if t > 0. else (18.,0.,5.4),.045)
    x0, top, lean, _ = masts[2]
    bout((x0-.4,0.,6.),(-20.6,0.,6.8),.16,'Vergue',.1,6)
    bout((x0-.6,0.,14.),(-17.4,0.,18.6),.13,'Vergue',.08,6)
    bout((x0-.6,0.,6.5),(-19.8,0.,7.2),.3,'Toile',.2,6)
    bout((-20.6,0.,6.8),(x0-lean*20.,0.,20.),.03)
    f.lump(*p(masts[1][0]-.045*33.,0.,33.8),k*.17,k*.17,k*.17,'Feu rouge',n=5,bands=2)
    return p, fly


def navires(rng):
    """The ships and boats of the outer harbour."""
    f = Frame('Bateau pilote')
    x, d, way, l, _ = route[0]
    bateau_pilote(f.child(x,d,mer(d)+.03,way),l)
    f = Frame('Remorqueurs et bac')
    for i,ton in ((1,'Rouge'),(3,'Vert')):
        x, d, way, l, _ = route[i]
        remorqueur(f.child(x,d,mer(d)+.03,way),l,ton)
    x, d, way, l, _ = route[2]
    bac(f.child(x,d,mer(d)+.03,way),l)
    f = Frame('Voiliers')
    for i,bande in ((4,'Bleu'),(5,'Rouge'),(6,'Marine'),(7,'Orange')):
        x, d, way, l, _ = route[i]
        voilier(f.child(x,d,mer(d)+.02,way),l,bande,rng.choice((-1.,1.)))
    # The barque lies along the quay, bow to the west.
    f, k = Frame('Trois-mâts'), .285
    x, d = 11.1, bord(11.1)-1.42
    ship = f.child(x,d,mer(d)+.02,167.)
    p, fly = trois_mats(ship,k,rng)
    tricolour('Drapeaux',*sur_place(ship.p(*p(-20.4,0.,6.9))),.95,('Bleu','Blanc','Rouge'),radians(vent),vertical=True)
    lines = Frame('Amarres')
    for (u,v,w),s in (((17.,-1.2,4.6),3.6),((16.4,-1.6,4.4),7.6),((-15.,-3.,4.2),18.),((-16.,-2.4,4.4),14.4)):
        a, b = sur_place(ship.p(*p(u,v,w))), (s,bord(s)+.42,.2)
        lines.line([tuple(a[c]+(b[c]-a[c])*t-(.5*t*(1.-t) if c == 2 else 0.) for c in range(3)) for t in (0.,.25,.5,.75,1.)],.014,'Toile',n=4)
    a, b = sur_place(ship.p(*p(2.,-3.4,3.4))), (10.2,bord(10.2)+1.1,.03)
    lines.beam(a,b,.24,.04,'Aluminium')
    for u,v,w in ((-6.,3.2,3.),(8.,3.,3.2)):
        ship.light('Trois-mâts',p(u,-v,w+1.6),3.,.2,'ffcf94')
    # Mooring dolphins with their walkway, and the buoys of the fairway.
    f = Frame('Ducs d’Albe')
    spots = [(15.,-27.6),(17.6,-28.2),(20.2,-28.8),(22.8,-29.4)]
    for i,(x,d) in enumerate(spots+[(7.6,-50.4)]):
        z = mer(d)
        for a in range(4):
            u, v = .2*cos(pi/4+a*pi/2), .2*sin(pi/4+a*pi/2)
            f.tube((x+1.5*u,d+1.5*v,z-.5),(x+u,d+v,z+1.05),.085,'Acier',n=8)
        f.box(x,d,z+1.12,.74,.74,.16,'Béton brut')
        f.box(x-.33,d-.3,z+.62,.1,.1,1.,'Gomme')
        f.tube((x,d,z+1.2),(x,d,z+1.36),.08,'Fer',.1,n=8)
        f.tube((x+.24,d+.2,z+1.2),(x+.24,d+.2,z+1.78),.016,'Blanc',n=4)
        f.lump(x+.24,d+.2,z+1.82,.045,.045,.05,'Feu vert' if i%2 else 'Feu rouge',n=6,bands=2)
    for (x,d),(p_,q) in zip(spots,spots[1:]):
        z = mer(d)+1.14
        f.beam((x+.36,d-.08,z),(p_-.36,q+.08,z),.26,.05,'Aluminium')
        for s in (-.12,.12):
            f.tube((x+.36,d+s,z+.24),(p_-.36,q+s,z+.24),.01,'Blanc',n=3)
    f = Frame('Balises')
    for x,d,h,ton in ((-9.5,-29.,1.4,'Rouge'),(3.2,-31.6,1.3,'Vert'),(-20.8,3.4,1.4,'Rouge')):
        g = f.child(x,d,mer(d))
        rond(g,[(-.1*h,.24*h),(.1*h,.26*h),(.17*h,.2*h)],ton,12)
        for i in range(4):
            a = pi/4+i*pi/2
            g.tube((.15*h*cos(a),.15*h*sin(a),.16*h),(.05*h*cos(a),.05*h*sin(a),.8*h),.014*h,ton,n=4)
        rond(g,[(.78*h,.08*h),(.82*h,.08*h)],ton,8)
        rond(g,[(.82*h,.04*h),(.92*h,.04*h)],'Feu rouge' if ton == 'Rouge' else 'Feu vert',8)


# --- The nearer quay ---------------------------------------------------------------------------------

def grue(f, h):
    """A level-luffing harbour crane on its portal, the jib towards +x."""
    a, b, c = 1.2, .95, 2.05                        # half the gauge, half the length of the portal and its height
    for x in (-a,a):
        f.box(x,0.,.2,.2,2.*b+.5,.22,'Grue sombre')
        for y in (-b,b):
            f.beam((x,y,.28),(.62*x,.66*y,c),.2,.18,'Grue')
            for e in (-.12,.12):
                f.tube((x-.05,y+e,.1),(x+.05,y+e,.1),.1,'Fer',n=9)
    for y in (-.66*b,.66*b):
        f.box(0.,y,c,1.7,.18,.26,'Grue')
    for x in (-.62*a,.62*a):
        f.box(x,0.,c,.18,1.5,.24,'Grue')
    f.box(0.,0.,c+.17,1.72,1.52,.09,'Grue sombre')
    f.tube((0.,0.,c+.2),(0.,0.,c+.5),.46,'Fer',.42,n=16)
    for y in (-.8,.8):                             # a ladder and the rail of the platform
        for i in range(5):
            f.tube((-.84+.42*i,y*.94,c+.2),(-.84+.42*i,y*.94,c+.46),.011,'Fer',n=3)
        f.tube((-.84,y*.94,c+.46),(.84,y*.94,c+.46),.012,'Fer',n=3)
    z = c+.5
    f.box(-.25,0.,z+.06,2.1,1.1,.12,'Grue sombre')
    f.box(-.62,0.,z+.58,1.3,1.,.92,'Grue')          # the machine house
    f.box(-.62,0.,z+1.07,1.4,1.1,.07,'Grue sombre')
    f.box(-1.36,0.,z+.38,.24,.84,.58,'Béton du port')
    for s in (-1,1):
        g = f.child(-.62,s*.5,0.,90.+90.*s)
        for i in range(3):
            panneau(g,(i-1)*.38,-.006,z+.68,.2,.26,'Verre')
    f.box(.46,-.3,z+.52,.62,.46,.72,'Grue')         # the cab
    for g,w in ((f.child(.77,-.3,0.,90.),.4),(f.child(.46,-.53,0.,0.),.54),(f.child(.46,-.07,0.,180.),.54)):
        panneau(g,0.,-.006,z+.62,w,.4,vitres[5])
    f.box(.48,-.3,z+.91,.72,.54,.05,'Grue sombre')
    foot, tip, peak = (.5,0.,z+.3), (.5+.62*h,0.,z+.74*h), (-.5,0.,z+2.35)
    n = 11
    def jib(t, s, e):
        w = .3*(1.-.72*t)*(1. if t > .0 else .9)
        thick = .34*sin(pi*min(1.,.12+.88*t))**.8
        x, zz = foot[0]+(tip[0]-foot[0])*t, foot[2]+(tip[2]-foot[2])*t
        return x-e*thick*.77, s*w, zz+e*thick*.64
    for i in range(n):
        t, q = i/n, (i+1)/n
        for s in (-1,1):
            for e in (0.,1.):
                f.tube(jib(t,s,e),jib(q,s,e),.036,'Grue',n=5)
            f.tube(jib(t,s,0.),jib(t,s,1.),.018,'Grue',n=4)
            f.tube(jib(t,s,i%2),jib(q,s,1-i%2),.018,'Grue',n=4)
        for e in (0.,1.):
            f.tube(jib(t,-1,e),jib(t,1,e),.018,'Grue',n=4)
            f.tube(jib(t,-1 if i%2 else 1,e),jib(q,1 if i%2 else -1,e),.014,'Grue',n=3)
    for s in (-1,1):                               # the trestle that holds the jib, with counterweight and ropes
        f.tube((-.1,s*.42,z+.12),(peak[0],s*.16,peak[2]),.05,'Grue',n=6)
        f.tube((-1.16,s*.42,z+1.1),(peak[0],s*.16,peak[2]),.042,'Grue',n=6)
        f.tube((peak[0],s*.14,peak[2]),(tip[0]-.2,s*.08,tip[2]-.1),.011,'Fer',n=3)
        f.tube((peak[0],s*.1,peak[2]),(foot[0]+.55*(tip[0]-foot[0]),s*.12,foot[2]+.55*(tip[2]-foot[2])+.3),.011,'Fer',n=3)
        f.tube((tip[0],s*.05,tip[2]),(tip[0],s*.03,tip[2]-.36*h),.01,'Fer',n=3)
    f.tube((peak[0],-.22,peak[2]),(peak[0],.22,peak[2]),.08,'Fer',n=8)
    f.tube((tip[0],-.09,tip[2]),(tip[0],.09,tip[2]),.1,'Grue sombre',n=10)
    f.box(tip[0],0.,tip[2]-.38*h,.16,.12,.24,'Rouge')
    f.tube((tip[0],0.,tip[2]-.38*h-.12),(tip[0],0.,tip[2]-.38*h-.3),.02,'Fer',n=4)
    f.lump(tip[0],0.,tip[2]+.16,.05,.05,.06,'Feu rouge',n=6,bands=2)
    f.light('Grue • projecteur',(1.,-.9,z+.1),14.,.2,'ffe2b8',(1.6,-.4,0.))


def bollard(f, k=1.):
    rond(f,[(0.,.17*k),(.04*k,.17*k),(.06*k,.1*k),(.2*k,.09*k),(.24*k,.15*k),(.3*k,.15*k),(.33*k,.08*k)],'Fer',10)


def table(f, rng, tuch, k=1.8):
    """A café table below a parasol, with its guests."""
    f.tube((0.,0.,0.),(0.,0.,.5*k),.012*k,'Blanc',n=6)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(.31*k*cos(a),.31*k*sin(a),.4*k),(.31*k*cos(b),.31*k*sin(b),.4*k),(0.,0.,.54*k)],tuch if i%2 else 'Blanc')
        f.face([(.31*k*cos(b),.31*k*sin(b),.4*k),(.31*k*cos(a),.31*k*sin(a),.4*k),(.31*k*cos(a),.31*k*sin(a),.375*k),(.31*k*cos(b),.31*k*sin(b),.375*k)][::-1],tuch if i%2 else 'Blanc')
    f.tube((0.,0.,.15*k),(0.,0.,.165*k),.1*k,'Blanc',n=10)
    for a in (20.,140.,260.):
        g = f.child(0.,0.,0.,a+rng.uniform(-20.,20.)).child(0.,-.18*k)
        g.box(0.,0.,.07*k,.09*k,.09*k,.02*k,'Bois')
        g.box(0.,-.04*k,.13*k,.09*k,.015*k,.1*k,'Bois')
        if rng.random() < .85:
            g.tube((0.,0.,.08*k),(0.,0.,.19*k),.032*k,rng.choice(habits),.026*k,n=6)
            g.lump(0.,0.,.22*k,.022*k,.022*k,.028*k,'Peau',n=6,bands=2)
            g.lump(0.,-.006*k,.235*k,.025*k,.025*k,.024*k,rng.choice(('Cheveux','Blond','Bois')),n=6,bands=2)


def kiosque(f, rng):
    """An ice-cream stall below a striped awning."""
    f.box(0.,0.,.5,1.36,.86,1.,'Bleu clair')
    f.box(0.,0.,.06,1.42,.92,.12,'Bleu')
    f.box(0.,0.,1.03,1.5,1.,.06,'Blanc')
    panneau(f,0.,-.436,.68,1.12,.44,vitres[5])
    f.box(0.,-.5,.43,1.24,.16,.05,'Blanc')
    for x in (-.4,.38):
        f.tube((x,-.44,.46),(x,-.44,.88),.014,'Blanc',n=4)
    n = 9
    for i in range(n):
        x, y = (i/n-.5)*1.5, ((i+1)/n-.5)*1.5
        tone = 'Rouge' if i%2 == 0 else 'Blanc'
        f.face([(x,-.92,.86),(y,-.92,.86),(y,-.44,1.02),(x,-.44,1.02)],tone)
        f.face([(x,-.92,.77),(y,-.92,.77),(y,-.92,.86),(x,-.92,.86)],tone)
        f.face([(x,-.44,1.0),(y,-.44,1.0),(y,-.915,.84),(x,-.915,.84)],tone)
    rond(f.child(0.,0.,1.06),[(0.,.02),(.24,.13),(.27,.13)],'Vergue',10)            # a cone with a scoop on the roof
    f.lump(0.,0.,1.39,.13,.13,.12,'Rose',n=9)
    f.lump(0.,0.,1.5,.09,.09,.08,'Crème',n=9)
    f.light('Kiosque',(0.,-.95,.7),12.,.2,'ffcf94')


def jardin(rng):
    """A garden on the near side of the road: lawns between paths of fine gravel, hedges, beds of flowers and old plane trees."""
    way = -42.7
    f = Frame('Quai du Midi • jardin')
    nappe('Gravel',[sud(-12.,8.3),sud(50.,8.3),sud(50.,26.),sud(-12.,26.)],'Gravillon',1.6,-.036)
    for s0,s1 in ((-9.,-1.4),(.2,8.4),(10.,17.8),(20.6,28.4),(30.,38.),(39.6,48.)):
        for r0,r1 in ((8.8,13.),(15.,21.6)):
            loop = [sud(s0,r0),sud(s1,r0),sud(s1,r1),sud(s0,r1)]
            nappe('Continuous park',loop,'Gazon',1.4,-.018)
            for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1]):
                f.beam((a,b,.0),(p,q,.0),.09,.09,'Pierre')
            if s0 < 38.:
                haie(sud(s0+.3,r0+.34),sud(s1-.3,r0+.34),rng)
    # A round bed where the paths meet, benches around it.
    x, d = sud(19.2,14.)
    g = f.child(x,d,-.03)
    rond(g,[(0.,.98),(.14,.98),(.14,.86),(.09,.84)],'Pierre',20)
    h = g.child(name='Terrace flowers • Massifs')
    for i in range(90):
        a, r = 2.39996*i, .8*sqrt((i+.5)/90)
        e = rng.uniform(.06,.09)
        h.lump(r*cos(a),r*sin(a),.13+.6*e,e,e,e,'Haie %d'%rng.randint(1,4),rng,n=6,bands=2)
        h.lump(r*cos(a)+.02,r*sin(a)-.02,.15+1.3*e+.12*(1.-r),.62*e,.62*e,.55*e,'Fleur %d'%(0 if r > .58 else 1 if r > .3 else 3),rng,n=5,bands=2)
    for s,r,t,seated in ((16.6,14.6,0.,2),(22.,14.6,0.,1),(13.2,13.4,180.,0),(24.6,13.4,180.,2),(28.8,11.,-90.,0)):
        g = f.child(*sud(s,r),-.03,way+t)
        banc(g,1.15)
        for i in range(seated):
            personne(g.child((i-.5)*.5,.02,.0),rng,.62,True)
    for s,r,w in ((14.6,10.7,2.2),(24.8,11.2,2.2),(5.,10.8,2.),(12.8,17.4,2.),(25.6,17.6,2.),(33.4,11.,2.)):
        massif(f.child(*sud(s,r),-.03,way),w,.8,rng,rng.choice(((0,1,3),(1,2,3),(0,3,4))))
    for s,r,h,w,close in ((12.,9.9,3.3,1.35,True),(17.2,11.6,3.2,1.3,True),(21.4,10.3,3.1,1.25,True),(27.6,10.2,3.2,1.3,True),(32.,10.,3.2,1.3,True),(7.6,10.4,3.4,1.4,True),(2.6,10.2,3.5,1.4,False),(-3.,10.6,3.4,1.4,False),
                          (10.8,12.6,3.4,1.4,True),(16.8,16.6,3.6,1.5,True),(22.,16.4,3.5,1.4,True),(13.6,15.8,3.4,1.4,True),(19.4,19.4,3.7,1.5,False),(24.4,19.6,3.6,1.5,True),(27.8,15.8,3.4,1.4,True),(8.,16.4,3.6,1.5,False),(15.,20.2,3.6,1.5,False)):
        arbre(f.child(*sud(s,r),-.04,way),h,w,rng,36 if close else 20,close=close)
    for s,r in ((9.3,14.),(14.6,14.),(24.4,14.),(29.2,8.)):
        lampadaire(f.child(*sud(s,r),-.04,way+180.),2.2,55.)
    people = Frame('Quai du Midi • promeneurs')
    for s,r,n in ((19.,12.,2),(20.6,15.4,1),(15.2,14.2,2),(18.9,16.8,2),(23.6,14.2,3),(9.2,11.6,2),(26.6,14.,1),(29.2,13.4,2)):
        a = rng.uniform(0.,2*pi)
        for i in range(n):
            x, d = sud(s+(i-(n-1)*.5)*.42*cos(a),r+(i-(n-1)*.5)*.42*sin(a))
            personne(people.child(x,d,-.04,rng.uniform(0.,360.)),rng,.62*(.7 if n > 1 and i and rng.random() < .3 else 1.))


def quai_du_midi(rng):
    """The nearer quay: crane rails, bollards, lamps, benches, anglers and strollers, plane trees behind them."""
    nappe('Gravel',rive_sud,'Béton du port',1.6,-.05)
    mur_de_quai('Quai du Midi',[sud(-46.,17.),sud(-9.,0.),sud(80.,0.)],defenses=2.6)
    way = -42.7
    f = Frame('Quai du Midi • mobilier')
    for r in (1.2,3.6):                            # the rails of the crane, sunk in the paving
        for s in range(-6,62,4):
            p, q = sud(s,r), sud(s+4,r)
            f.line([(*p,-.04),(*q,-.04)],.028,'Acier',n=4)
    mesh('Road bed',[xyz(*sud(s,r),-.02) for s in range(-8,66,2) for r in (5.7,7.5)],[(2*i,2*i+1,2*i+3,2*i+2)[::-1] for i in range(36)],'Enrobé')
    for i in range(60):
        s = -7.4+1.1*i
        f.face([(*sud(s+u,6.6+v),-.012) for u,v in ((0.,-.03),(0.,.03),(.5,.03),(.5,-.03))],'Blanc')
    grue(Frame('Grue du port',*sud(18.7,2.4),-.04,way+66.),6.6)
    for i in range(24):
        s = -5.+3.1*i
        bollard(f.child(*sud(s,.5),-.03,way),1.15)
    for i,s in enumerate((-4.6,.2,5.,9.8,14.4,22.7,28.6,35.,42.)):
        lampadaire(f.child(*sud(s,.95),-.04,way+180.),1.8 if s > 15. else 2.4,(60. if s > 15. else 70.) if s < 34. else 0.)
    for s,r,t,seated in ((23.6,2.05,180.,2),(12.4,2.8,180.,1),(7.6,2.6,180.,2),(2.6,2.6,180.,0),(-2.4,2.7,180.,2)):
        g = f.child(*sud(s,r),-.04,way+t)
        banc(g,1.15)
        for i in range(seated):
            personne(g.child((i-.5)*.5,.02,.0),rng,.62,True)
    # Trees in their kerbs, the nearest ones inside the strip below the chart.
    for s,r,h,w,close in ((31.9,4.9,2.6,1.02,True),(9.6,4.9,3.2,1.3,True),(5.4,4.8,3.4,1.4,True),(1.2,4.8,3.2,1.3,True),(-3.,4.9,3.3,1.35,False),(35.4,4.6,2.8,1.1,False),(-7.4,5.,3.2,1.3,False)):
        g = f.child(*sud(s,r),-.04,way)
        g.box(0.,0.,.06,1.,1.,.14,'Granit')
        g.box(0.,0.,.09,.8,.8,.12,'Gazon')
        arbre(g,h,w,rng,36 if close else 20,close=close)
    for s,r in ((28.4,2.7),(15.6,4.9),(10.4,2.9)):
        massif(f.child(*sud(s,r),-.04,way),1.3,.5,rng)
    kiosque(f.child(*sud(22.,3.6),-.04,-14.),rng)
    for s,r,tone in ((26.1,3.1,'Jaune'),(28.,2.5,'Turquoise')):
        table(f.child(*sud(s,r),-.04,rng.uniform(0.,60.)),rng,tone)
    # Anglers on the edge, strollers, cyclists, a coil of rope and lobster pots.
    people = Frame('Quai du Midi • promeneurs')
    for s in (20.9,26.2,8.6):
        g = people.child(*sud(s,.42),-.02,way+180.+rng.uniform(-14.,14.))
        personne(g,rng,.62)
        g.tube((.1,-.1,.36),(.16,-1.35,.92),.011,'Bois',.005,n=4)
        g.tube((.16,-1.35,.92),(.17,-1.5,-.6),.003,'Blanc',n=3)
        g.tube((.3,.12,0.),(.3,.12,.16),.09,'Bleu',.11,n=9)
    for s,r,n in ((21.2,5.1,2),(22.4,5.3,1),(20.9,1.7,1),(24.7,1.5,2),(26.4,1.4,1),(28.2,1.5,2),(20.6,3.6,1),(22.9,6.1,2),(16.4,1.5,2),(17.,5.,2),(13.8,1.8,2),(10.6,1.7,2),(6.2,1.7,3),(4.2,3.,2),(-.4,2.,2),(8.2,6.4,2),(14.4,6.9,2),(31.4,2.,2),(12.,7.9,2),(3.6,7.8,2),(19.2,5.1,2)):
        a = rng.uniform(0.,2*pi)
        for i in range(n):
            x, d = sud(s+(i-(n-1)*.5)*.42*cos(a),r+(i-(n-1)*.5)*.42*sin(a))
            personne(people.child(x,d,-.04,rng.uniform(0.,360.)),rng,.62*(.7 if n > 1 and i and rng.random() < .3 else 1.))
    for s,r,t in ((20.4,6.15,180.),(9.,6.1,180.),(1.6,7.,0.),(26.3,6.9,0.)):
        cycliste(people.child(*sud(s,r),-.02,way+t),rng,.62)
    for s,r in ((22.,.95),(16.,1.)):
        g = f.child(*sud(s,r),-.03)
        for i in range(4):
            g.line([(.2*cos(a*pi/5)*(1.-.12*i),.2*sin(a*pi/5)*(1.-.12*i),.03+.04*i) for a in range(11)],.024,'Toile',n=5)
    for i in range(7):
        g = f.child(*sud(11.6+.32*(i%4),1.05+.26*(i//4)),-.03,way)
        for k in range(1+(i*3)%2):
            g.box(0.,0.,.1+.19*k,.28,.2,.16,('Bleu','Vert','Turquoise')[(i+k)%3])
    g = f.child(*sud(27.4,.95),-.03,way+180.)       # a lifebuoy on its post
    g.tube((0.,0.,0.),(0.,0.,.62),.02,'Blanc',n=5)
    g.line([(.13*cos(a*pi/6),-.04,.5+.13*sin(a*pi/6)) for a in range(13)],.034,'Rouge',n=6)
    for s in (6.8,7.9,9.):
        drapeau(f.child(*sud(s,3.4),-.03),3.6,1.1,(('Bleu','Blanc','Rouge'),('Rouge','Blanc','Rouge'),('Bleu clair','Blanc','Bleu clair'))[int(s)%3])
    for s,r,t,van,lack in ((5.6,6.15,0.,True,'Bleu clair'),(12.4,7.05,180.,False,'Rouge')):
        voiture(f.child(*sud(s,r),-.02,way+t),1.4,lack,van)
    jardin(rng)


def mouettes(rng):
    """Gulls over the quay, behind the pilot boat and round the arches."""
    f = Frame('Mouettes')
    for i in range(26):
        x, d, z = ((rng.uniform(-6.,8.),rng.uniform(-50.,-43.),rng.uniform(.9,2.4)) if i < 9 else (rng.uniform(-14.,-6.),rng.uniform(-10.,2.),rng.uniform(2.6,5.4)) if i < 17
                   else (rng.uniform(4.,16.),rng.uniform(-24.,-6.),rng.uniform(1.4,4.4)))
        g, lift, k = f.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.08), .95
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Blanc',n=6)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Blanc')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Zinc')


# --- The Quai de Southampton ----------------------------------------------------------------------

boulevard = courbe([ville(44.,-4.4),ville(30.,-4.4),ville(16.,-4.4),ville(4.,-4.4),ville(-3.4,-4.3),(-5.,10.4),(-5.3,18.),(-5.2,26.),(-4.9,33.),(-2.6,45.),(-.9,58.),(.6,78.)],.7)


def quais(rng):
    """The quay of the arches: slabs, a boulevard with cars, lawns with plane trees, lamps and strollers."""
    nappe('Bank',terre,'Dalles',1.6,-.05,trou=bassin)
    mur_de_quai('Quai de Southampton',[greve[0],plage[0]]+port[::-1]+[(-17.7,5.4),(-17.9,.6),(-17.4,-2.2),(-16.4,bord(-16.4)),(80.,bord(80.))],defenses=2.4)
    mur_de_quai('Quais du bassin',[bassin[1],bassin[0],bassin[3],bassin[2]])
    def bande(name, line, r0, r1, mat, z):
        """A strip along a sampled line that follows the falling ground."""
        vs = [xyz(x,d,sol(d)+z) for p in line for x,d in (a_droite(p,r1*petit(p[1])),a_droite(p,r0*petit(p[1])))]
        return mesh(name,vs,[(2*i,2*i+1,2*i+3,2*i+2)[::-1] for i in range(len(line)-1)],mat)
    bande('Road bed',boulevard,-1.05,1.05,'Enrobé',-.02)
    f = Frame('Boulevard • marquage')
    for i in range(2,len(boulevard)-8,2):
        a, b = boulevard[i], boulevard[i+1]
        k = petit(a[1])
        f.face([(*a_droite(p,o*k),sol(p[1])-.008) for p,o in ((a,.035),(a,-.035),(b,-.035),(b,.035))],'Blanc')
    for s in (-1,1):
        for a,b in zip(boulevard,boulevard[1:]):
            k, q = petit(a[1]), petit(b[1])
            f.shape([(*a_droite(p,s*o*e),sol(p[1])+z) for p,e in ((a,k),(b,q)) for o,z in ((1.04,-.05),(1.04,.02),(1.14,.02),(1.14,-.05))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(0,4,5,1),(1,5,6,2),(2,6,7,3)][:3] if s > 0 else [(4,5,1,0),(5,6,2,1),(6,7,3,2)],'Pierre')
    trees = Frame('Boulevard • troncs')
    def rangee(first, last, step, r, h, close=True):
        s = first
        while s < last:
            x, d = ville(s,r)
            g = trees.child(x,d,sol(d)-.03,rng.uniform(0.,90.))
            g.box(0.,0.,.03,.5,.5,.08,'Gazon')
            arbre(g,h*rng.uniform(.92,1.08),h*.42,rng,13 if close else 10,close=close)
            s += step*rng.uniform(.94,1.06)
    nappe('Continuous park',[ville(14.6,-8.2),ville(40.,-8.2),ville(40.,-6.1),ville(14.6,-6.1)],'Gazon',1.4,-.025)
    rangee(15.4,39.,2.2,-7.2,2.)
    rangee(2.7,8.8,1.95,-2.35,1.9)
    rangee(17.4,38.,2.4,-2.3,1.7)
    rangee(17.2,38.,2.1,11.05,1.4,False)                 # along the far side of the basin
    for p in boulevard[::3]:                       # up the street to the beach
        if p[0] < -.6 and 12.4 < p[1] < 56.:
            k = petit(p[1])
            x, d = a_droite(p,1.75*k)
            arbre(trees.child(x,d,sol(d)-.03,rng.uniform(0.,90.)),1.75*k*rng.uniform(.92,1.08),.72*k,rng,9)
    for x,d,h in ((-15.9,.9,2.3),(-16.4,3.6,2.6),(-15.2,5.7,2.1),(-6.9,7.,2.1),(-5.8,4.9,1.8),(-13.9,6.5,2.2),(-12.,6.7,2.),(-10.2,7.1,2.1),(-8.5,7.2,1.9)):
        pin(trees.child(x,d,sol(d)-.03),h,rng)
    # Cars on both lanes.
    cars = Frame('Boulevard • voitures')
    i = 3
    while i < len(boulevard)-4:
        x, d, way = boulevard[i]
        k, side = petit(d), 1 if rng.random() < .5 else -1
        p = a_droite(boulevard[i],side*.5*k)
        voiture(cars.child(*p,sol(d)-.02,degrees(way)+(0. if side > 0 else 180.)),1.15*k,rng.choice(laques),rng.random() < .2)
        i += rng.randint(3,6)
    # Lamps along the edge of the quay and the boulevard.
    f = Frame('Quai • lampadaires')
    for i,x in enumerate((-14.6,-11.4,-5.9,7.6,11.6,15.6,19.6,23.6,27.6)):
        lampadaire(f.child(x,bord(x)+1.,sol(-5.)-.03,-13.),1.7,20. if x < 24. else 0.)
    for i in range(6,len(boulevard)-14,7):
        x, d = a_droite(boulevard[i],-1.35*petit(boulevard[i][1]))
        lampadaire(f.child(x,d,sol(d)-.02,degrees(boulevard[i][2])+180.),1.6*petit(d),15.*petit(d)**2 if i%2 == 0 and d < 40. else 0.)
    for i in range(22):
        x = -15.+2.6*i
        bollard(f.child(x,bord(x)+.42,sol(-5.)-.02),.75)
    for x,t in ((-6.3,0.),(6.9,0.),(9.4,0.),(-12.6,0.),(13.4,0.),(17.4,0.)):
        banc(f.child(x,bord(x)+1.75,sol(-5.)-.03,-13.+t),.8)
    for x,d in ((6.7,-4.6),(8.9,-5.),(-6.4,-1.55)):
        massif(f.child(x,d,sol(d)-.03,-13.),1.3,.5,rng)
    for x,w,tons in ((-2.35,2.1,(0,1,3)),(1.15,2.1,(1,2,3))):
        parterre(f.child(x,bord(x)+2.3,sol(-5.)-.03,-13.),w,.9,rng,tons)
    drapeau(f.child(8.2,-6.4,sol(-6.)-.03),3.1,1.)
    # Visitors under the arches and on the terraces.
    gens('Visiteurs',[(-2.6,-3.6,2),(-.6,-5.,3),(.6,-3.4,2),(3.5,-5.1,2),(3.,-2.6,1),(-1.6,-1.2,2),(-3.4,-5.3,2),(6.4,-6.6,2),(-6.2,-4.3,2),(-5.6,1.4,3),(.2,1.8,2),(4.8,1.6,2),(7.,-1.6,2),(8.6,-7.2,1),(5.6,-5.4,2),
                      (-1.6,3.4,1),(2.8,.4,2),(-9.6,-3.4,2),(-7.5,-1.1,1),(-11.4,-3.,3),(-12.8,-2.4,2),(-14.6,-1.4,2)],rng,.46)
    gens('Passants',[(*ville(s,r),n) for s,r,n in ((3.4,-1.4,2),(5.6,-1.2,1),(7.6,-1.5,2),(9.4,-1.3,3),(1.5,-1.,2),(1.6,2.,2),(-1.2,-1.4,2),(1.4,5.,1),(11.8,-1.6,2),(13.4,-3.2,2),(12.6,-6.6,2),(16.2,-6.8,1),(19.,-7.,2),(22.,-6.8,2))],rng,.42)
    cycliste(f.child(*ville(8.2,-6.6),sol(3.)-.03,-13.),rng,.44)
    cycliste(f.child(*ville(-1.2,-6.5),sol(3.)-.03,167.),rng,.44)


def gare_maritime(rng):
    """The low terminal of the cruise ships between the quay and the basin."""
    x, d = ville(22.4,-10.6)
    f = Frame('Gare maritime',x,d,sol(d)-.03,-13.)
    w, l, h = 9.4, 2.1, .86
    f.box(0.,0.,h*.5,w-.06,l-.06,h,'Béton gris')
    g = f.child(0.,-l*.5)
    for i in range(24):
        panneau(g,((i+.5)/24-.5)*w,-.004,h*.48,w/24-.04,h*.72,vitre(rng))
        g.box((i/24-.5)*w,-.03,h*.5,.035,.08,h,'Aluminium')
    f.box(0.,-.18,h+.04,w+.3,l+.7,.09,'Blanc')
    f.box(-1.4,.1,h+.2,3.,1.2,.24,'Béton clair')
    f.box(2.6,.1,h+.16,.8,.7,.16,'Zinc')
    for x in (-3.,1.,4.):
        f.light('Gare maritime',(x,-l*.5-.5,.7),4.,.2,'ffd9a0')


def dans_le_bassin(rng):
    """Yachts along the quays of the Bassin du Commerce."""
    f = Frame('Bassin du Commerce • voiliers')
    (a,b),_,_,(s,t) = bassin
    for i in range(15):
        u = .9+1.05*i
        if 5. < u < 8.6 and i%2:
            continue
        x, d = s+u*.974+.08, t-u*.225-.62
        voilier(f.child(x,d,sol(d)-.35,-13.+90.+rng.uniform(-4.,4.)),rng.uniform(1.05,1.4),rng.choice(('Bleu','Rouge','Marine','Vert')),1.,False)
    for u in (1.6,3.,10.4,12.,13.8):
        x, d = a+u*.974+.1, b-u*.225+.66
        voilier(f.child(x,d,sol(d)-.35,-13.-90.+rng.uniform(-4.,4.)),rng.uniform(1.05,1.4),rng.choice(('Bleu','Orange','Marine')),1.,False)


# --- Build ---------------------------------------------------------------------------------------------

loin = ['Béton clair','Béton ocre','Béton rose','Béton gris','Béton sable','Béton chaud','Béton brut','Dalles','Pierre','Enrobé','Gazon','Galets','Gravillon','Enrochement','Bois','Blanc','Crème','Claustra','Enduit blanc',
        'Rouge','Orange','Jaune','Vert clair','Vert','Turquoise','Bleu clair','Bleu','Violet','Rose','Vitre 0','Vitre 1','Vitre 2','Vitre 3','Vitre 4','Vitre 5','Écorce','Granit','Zinc']
haze(loin+['%s %d'%(k,i) for k in ('Platane','Pin') for i in range(7)],16.,110.,.42)

group('09  •  Avant-port et Manche')
rade()
bassin_du_commerce()
navires(Random(14))
group('10  •  Catène de Containers')
catene()
group('11  •  Quai de Southampton')
quais(Random(11))
gare_maritime(Random(12))
group('12  •  MuMa et Le Signal')
muma(Random(3))
le_signal()
group('13  •  Ville reconstruite')
front_de_mer(Random(45))
saint_joseph()
volcan()
passerelle()
dans_le_bassin(Random(8))
hotel_de_ville()
porte_oceane()
reconstruction(Random(6))
group('14  •  Plage et digue')
la_plage(Random(17))
digue(Random(5))
marina(Random(7))
group('15  •  Cap de la Hève')
horizon()
group('16  •  Quai du Midi')
quai_du_midi(Random(20))
mouettes(Random(21))
finish()

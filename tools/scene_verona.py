"""Verona. Ponte Pietra, the Roman theatre and Castel San Pietro from above the cathedral, looking east (85 degrees)."""
from math import atan2, copysign, cos, hypot, pi, radians, sin, sqrt
from random import Random

import bmesh

from hillside import TreeSpan, aim_camera, color, focus, foliage

pitch, mira = 12.5, 3.4
slope = radians(pitch)
aim_camera(xyz(0.,-focus*cos(slope),mira+focus*sin(slope)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,mira))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers

caso = Random(1298)
adige = -1.55
panes = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber','cool')

for name,tone,shade in (
        ('Intonaco ocra','e8b56a','cb9148'), ('Intonaco giallo','f3d798','dab66c'), ('Intonaco rosa','e4a88f','c6866d'),
        ('Intonaco rosso','c4705a','a25340'), ('Intonaco crema','f4e4c8','d9c4a0'), ('Intonaco bianco','f8f0e2','ddd1bd'),
        ('Intonaco salmone','ecbd96','d09b70'), ('Intonaco tortora','cfc0ab','ab9b84'), ('Intonaco oliva','cbc49e','a8a178'),
        ('Stucco','f6eddc','ddd0ba'), ('Lastricato','b3a493','8c7e70'), ('Ciottoli','9d9185','786c62'),
        ('Ghiaia','cdbb99','a8946f'), ('Erba','7f9550','586f3a'), ('Siepe','4f6b36','35502a'), ('Pendio','8b8f56','646c3b'), ('Terra','8f7a58','6b5a40')):
    surface(name,tone,.78,texture=(shade,(2.3,2.5,1.6),.013))
for name,tone,shade in (('Pietra romana','efe6d4','c9bda6'), ('Pietra','e6dbc7','bfb29b'), ('Tufo','d6bd8a','b0945f'),
                        ('Muraglione','b7a78f','8d7e69'), ('Gradoni','dcd3c2','b0a693'), ('Ammonitico','f3e6da','d6bfae'),
                        ('Mura','c4a588','9b7c62')):
    city_bond(surface(name,tone,.78,texture=(shade,(2.6,2.8,3.1),.016)),True)
for name,tone,shade in (('Cotto','a1664f','774839'), ('Cotto chiaro','bd8262','96614a'), ('Cotto asburgico','c39272','9d6c50')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.4,2.6,3.),.014)))
surface('Rosso Verona','d08e78',.6,texture=('ab6a57',(2.,2.2,2.6),.012))
surface('Piombo','8f9aa3',.5,.3,('66727c',(3.,3.,1.2),.01))
surface('Ferro','2f3431',.45,.45)
surface('Rame','7fae9a',.5,.25,('557f70',(3.,3.,1.4),.012))
surface('Legno','8a5a3a',.62,texture=('5d3a25',(4.,4.,.7),.012))
surface('Tela','efe3cb',.8)
surface('Tela verde','7f9a78',.8)
surface('Tela rossa','b8503f',.8)
surface('Globo','ffe2ad',.3,glow=5.2)
intonaci = ('Intonaco ocra','Intonaco giallo','Intonaco rosa','Intonaco rosso','Intonaco crema','Intonaco bianco','Intonaco salmone',
            'Intonaco tortora','Intonaco crema','Intonaco giallo','Intonaco oliva','Cotto chiaro')


def coppi(name, tone, shade, step=.15):
    """Curved tiles. The ribs run down the slope of any roof, whatever its bearing."""
    nt = city_bond(surface(name,tone,.8,texture=(shade,(1.1,1.3,2.1),.02)),course=.07).node_tree
    add, link = nt.nodes.new, nt.links.new
    def maths(op, a, b=0.):
        n = add('ShaderNodeMath')
        n.operation = op
        for socket,v in zip(n.inputs,(a,b)):
            if isinstance(v,(int,float)):
                socket.default_value = v
            else:
                link(v,socket)
        return n.outputs[0]
    place, split, side = add('ShaderNodeNewGeometry'), add('ShaderNodeSeparateXYZ'), add('ShaderNodeCombineXYZ')
    unit, dot, mix, bump = add('ShaderNodeVectorMath'), add('ShaderNodeVectorMath'), add('ShaderNodeMixRGB'), add('ShaderNodeBump')
    link(place.outputs['True Normal'],split.inputs[0])
    link(maths('MULTIPLY',split.outputs[1],-1.),side.inputs[0])
    link(split.outputs[0],side.inputs[1])
    unit.operation, dot.operation = 'NORMALIZE', 'DOT_PRODUCT'
    link(side.outputs[0],unit.inputs[0])
    link(place.outputs['Position'],dot.inputs[0])
    link(unit.outputs[0],dot.inputs[1])
    rib = maths('SINE',maths('MULTIPLY',dot.outputs['Value'],2*pi/step))
    shader = nt.nodes['Principled BSDF']
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', .7
    link(shader.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(maths('ADD',maths('MULTIPLY',rib,.2),.8),mix.inputs[2])
    link(mix.outputs[0],shader.inputs['Base Color'])
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = .03, .6
    link(rib,bump.inputs['Height'])
    link(shader.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],shader.inputs['Normal'])


for name,tone,shade in (('Coppo','c07a4c','8f5234'), ('Coppo nuovo','cf8a58','a4623c'), ('Coppo antico','a96f4c','76492f'),
                        ('Coppo chiaro','cc9d6e','9f724a'), ('Coppo bruno','94624a','66402f')):
    coppi(name,tone,shade)
tegole = ('Coppo','Coppo nuovo','Coppo antico','Coppo','Coppo chiaro','Coppo bruno')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def morbido(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def linea(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]


def spline(a, b, c, e, t):
    return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)


def curva(points, n=8):
    """A smooth line through the points."""
    q = [points[0],*points,points[-1]]
    out = [tuple(spline(*(q[i+k][j] for k in range(4)),t/n) for j in range(2)) for i in range(len(points)-1) for t in range(n)]
    return out+[points[-1]]


def lato(line, x, d):
    """Distance from a bank, positive on the left-hand side as the river flows."""
    best = 1e9, 1.
    for (a,b),(c,e) in zip(line,line[1:]):
        u, v = c-a, e-b
        t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
        p, q = x-a-t*u, d-b-t*v
        if p*p+q*q < best[0]:
            best = p*p+q*q, u*q-v*p
    return copysign(sqrt(best[0]),best[1])


def quad(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def slab(b, low, m, t=.05):
    """A sloping board over four corners: left and right of the near edge, then of the far edge."""
    b.add([*low,*((u,v,w+t) for u,v,w in low)],
          ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


# The Adige comes towards us round the cathedral's peninsula and turns away to the right below the bridge.
# Right bank and left bank at the same places, from upstream to downstream.
sezioni = ((-7.6,-80.,-19.8,-80.), (-7.4,-64.,-19.5,-64.), (-7.2,-50.,-19.,-50.), (-6.6,-38.,-18.4,-38.), (-5.2,-28.,-17.2,-27.),
           (-2.4,-19.,-15.,-15.), (1.2,-15.8,-13.45,-10.), (4.4,-12.4,-11.2,-4.), (5.9,-9.2,-8.65,1.1), (6.35,-6.5,-5.75,5.75), (11.5,-3.2,.8,9.3),
           (18.,-1.,8.5,11.6), (26.,.6,18.,13.6), (36.,2.,30.,15.5), (52.,3.8,50.,17.6))
destra, sinistra = curva([s[:2] for s in sezioni]), curva([s[2:] for s in sezioni])

# Height of the left bank above the receding plain, in columns of x and rows of d.
colonne = (-44.,-30.,-22.,-16.,-11.5,-8.,-5.,-2.5,0.,3.,6.,9.,12.,15.,19.,25.,44.)
altezze = (
    (6.,(.3,.3,.2,.1,0,0,0,0,0,0,0,0,0,0,0,0,0)),
    (9.,(.8,.7,.5,.3,.1,.05,.1,.05,0,0,0,0,0,0,0,0,0)),
    (12.,(1.4,1.3,1.,.7,.5,.5,.8,.6,.35,.1,.1,.1,.1,0,0,0,0)),
    (15.,(1.9,1.8,1.5,1.2,1.1,1.4,1.9,1.7,1.2,.7,.5,.5,.4,.2,0,0,0)),
    (18.,(2.3,2.2,2.,1.8,1.9,2.5,3.,3.1,2.7,1.8,1.4,1.3,1.,.5,.1,0,0)),
    (21.,(2.7,2.6,2.4,2.3,2.5,3.1,3.3,3.3,3.2,2.6,2.2,2.,1.6,.8,.3,.1,0)),
    (25.,(3.1,3.,2.8,2.7,2.7,2.9,3.1,3.1,3.,2.7,2.4,2.2,1.9,1.2,.5,.2,0)),
    (30.,(3.4,3.4,3.3,3.1,2.9,2.8,2.7,2.6,2.5,2.4,2.3,2.2,2.,1.4,.7,.2,0)),
    (36.,(3.7,3.9,3.9,3.6,3.2,2.9,2.7,2.5,2.3,2.2,2.1,2.,1.8,1.4,.7,.2,0)),
    (44.,(3.6,3.9,4.,3.7,3.2,2.8,2.5,2.3,2.1,1.9,1.8,1.7,1.5,1.1,.6,.1,0)),
    (54.,(3.1,3.4,3.5,3.2,2.7,2.3,2.,1.8,1.5,1.3,1.2,1.,.8,.5,.2,0,0)),
    (66.,(2.5,2.7,2.7,2.4,2.,1.6,1.4,1.2,1.,.8,.6,.5,.3,.1,0,0,0)),
    (80.,(1.7,1.7,1.6,1.4,1.2,1.,.8,.6,.5,.4,.3,.2,.1,0,0,0,0)),
    (100.,(.7,.7,.6,.5,.4,.3,.3,.2,.2,.1,.1,0,0,0,0,0,0)))

town = bd.City('Veronetta',1520,near=16.,far=104.,top=.425,level=0.,turn=.42,shrink=.4,cell=(8.4,6.6),storey=.56,
               pitch=.4,street=.5,haze=(.05,.5),paint=62.,start=12.5)


def rilievo(x, d):
    x = min(43.9,max(-43.9,x))
    i = next(k for k in range(1,len(colonne)) if x < colonne[k])-1
    t = (x-colonne[i])/(colonne[i+1]-colonne[i])
    def riga(k):
        r = altezze[min(len(altezze)-1,max(0,k))][1]
        return spline(*(r[min(len(r)-1,max(0,i+j))] for j in (-1,0,1,2)),t)
    if d <= altezze[0][0]:
        return max(0.,riga(0))*morbido((d+4.)/10.)
    if d >= altezze[-1][0]:
        return max(0.,riga(len(altezze)-1))
    k = next(k for k in range(1,len(altezze)) if d < altezze[k][0])-1
    s = (d-altezze[k][0])/(altezze[k+1][0]-altezze[k][0])
    return max(0.,spline(*(riga(k+j) for j in (-1,0,1,2)),s))


castello, convento, teatro = (-3.3,21.6,3.2,.04), (8.3,22.5,2.15,.16), (6.,14.7,.12,.3)
# Level terraces cut into the hill: x, d, width, length, turn, height and the run of the slope around them.
piani = ((*castello[:2],10.2,6.6,castello[3],castello[2],1.2), (*convento[:2],7.4,3.8,convento[3],convento[2],.7))


def terra(x, d):
    e = lato(sinistra,x,d) if d < 20. else 99.
    if e <= 0.:
        return 0.
    z = town.base(d)+rilievo(x,d)*morbido((e-1.6)/3.)
    for a,b,w,l,turn,h,soft in piani:
        u, v = (x-a)*cos(turn)+(d-b)*sin(turn), (d-b)*cos(turn)-(x-a)*sin(turn)
        r = hypot(max(0.,abs(u)-w/2),max(0.,abs(v)-l/2))
        if r < soft:
            z = h+(z-h)*morbido(r/soft)
    a, b, h, turn = teatro
    u, v = (x-a)*cos(turn)+(d-b)*sin(turn), (d-b)*cos(turn)-(x-a)*sin(turn)
    r = hypot(u,v) if v > 0 else hypot(max(0.,abs(u)-5.),max(0.,-v-1.6))+4.95*(abs(u) > 1.)
    if r < 6. and v > -2.6:
        cavea = h-.12+max(0.,r-1.7)*.47*(v > 0)
        z = cavea+(z-cavea)*morbido((r-5.05)/.95)
    return z


town.ground = terra


group('09  •  Adige')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .03
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .12
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2c6a5a'), color('79b094')


corso = [0.]
for (a,b),(c,e) in zip(destra,destra[1:]):
    corso.append(corso[-1]+hypot(c-a,e-b))


def onda(i, j, n=40):
    k, r = min(i//3,len(destra)-2), i/3-min(i//3,len(destra)-2)
    a, b, c, e = (p+(q-p)*r for p,q in zip((*destra[k],*sinistra[k]),(*destra[k+1],*sinistra[k+1])))
    t = (j/n)*1.04-.02
    x, d = a+(c-a)*t, b+(e-b)*t
    # Long swells lie across the current, with a chop that follows it.
    s = .95*(corso[k]+r*(corso[k+1]-corso[k]))+.6*sin(5.*t)
    return xyz(x,d,adige+.018*sin(2.1*s+3.*sin(4.*t))+.01*sin(5.3*s-7.*t)+.007*sin(11.*t*4.+1.7*s))


grid_mesh('Adige',3*(len(destra)-1),40,onda,'Fjord')

group('10  •  Rive')
p = city_parts()
for (a,b),(c,e) in zip(destra,destra[1:]):
    for t in range(4):
        u, v = [(a+(48.-a)*k/4,b) for k in (t,t+1)], [(c+(48.-c)*k/4,e) for k in (t,t+1)]
        p.face([(*u[0],0.),(*u[1],0.),(*v[1],0.),(*v[0],0.)],'Lastricato')
p.draw('Road bed',0,0,0)
passi = [0.,.5,1.,1.6,2.2,2.8,3.4,4.,4.6]+[5.2+.6*i for i in range(26)]+[21.+1.2*i for i in range(16)]+[41.+3.*i for i in range(17)]


def pendio(i, j):
    a, b = sinistra[max(0,i-1)], sinistra[min(len(sinistra)-1,i+1)]
    u, v = b[0]-a[0], b[1]-a[1]
    k = hypot(u,v)
    # Upstream the rows of this fan would cross far outside the frame, so they end sooner.
    out = min(16.,passi[j])+max(0.,passi[j]-16.)*(.18+.82*morbido((i-52)/20.))
    x, d = sinistra[i][0]-v/k*out, sinistra[i][1]+u/k*out
    return xyz(x,d,terra(x,d)-(.04 if j else 0.))


ob = grid_mesh('Castle hill',len(sinistra)-1,len(passi)-1,pendio,'Lastricato')
ob.data.materials.append(material('Pendio'))
ob.data.materials.append(material('Ghiaia'))
for face in ob.data.polygons:
    i, j = divmod(face.index,len(passi)-1)
    x, d = [(p+q)/2 for p,q in zip(sinistra[i],sinistra[i+1])]
    a, b = [q-p for p,q in zip(sinistra[i],sinistra[i+1])]
    x, d = x-b/hypot(a,b)*passi[j], d+a/hypot(a,b)*passi[j]
    if passi[j] > 2.5:
        face.material_index = 2 if hypot(x-teatro[0],d-teatro[1]) < 5.7 or (passi[j] < 4.8 and d < 8. and x > -13.) else 1
    face.select = d > 63.
# Beyond the last modelled houses the hill belongs to the painted distance. As real ground it would lie
# in the shade of the painted roofs and show behind the town as a dark band on the last tab.
lontano = ob.copy()
lontano.name, lontano.data = 'Valley • Castle hill', ob.data.copy()
ob.users_collection[0].objects.link(lontano)
for part,far in ((ob,True),(lontano,False)):
    shape = bmesh.new()
    shape.from_mesh(part.data)
    bmesh.ops.delete(shape,geom=[f for f in shape.faces if f.select == far],context='FACES')
    shape.to_mesh(part.data)
    shape.free()


def muro(p, line, s, h=.42, m='Muraglione', cap='Pietra'):
    """The embankment wall with a parapet and its coping. s=1 for land on the right-hand side of the line."""
    secs = []
    for i,(x,d) in enumerate(line):
        a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        u, v = b[0]-a[0], b[1]-a[1]
        k = hypot(u,v)
        n = s*v/k, -s*u/k
        secs.append([(x+n[0]*e,d+n[1]*e,z) for e,z in ((-.1,-2.6),(0.,h),(-.05,h),(-.05,h+.07),(.27,h+.07),(.27,h),(.22,h),(.22,-.1))])
    for a,b in zip(secs,secs[1:]):
        for i in range(7):
            f = [a[i],b[i],b[i+1],a[i+1]]
            p.face(f if s < 0 else f[::-1],cap if 0 < i < 6 else m)
    p.face(secs[0] if s < 0 else secs[0][::-1],m)
    p.face(secs[-1][::-1] if s < 0 else secs[-1],m)


p = city_parts()
muro(p,[q for q in destra if q[1] < -7.2],1)
muro(p,[q for q in destra if q[0] > 7.6],1)
muro(p,[q for q in sinistra if q[0] < -6.7]+[(-6.2,5.12)],-1)
muro(p,[(-5.08,6.32)]+[q for q in sinistra if q[0] > -4.6],-1)
p.draw('Muraglioni',0,0,0)


group('11  •  Ponte Pietra')


testa, coda = (-5.75,5.75), (6.35,-6.5)
lungo, asse = hypot(coda[0]-testa[0],coda[1]-testa[1]), atan2(coda[1]-testa[1],coda[0]-testa[0])
largo = 1.44


def piano(u):
    """The roadway climbs to a hump above the third arch."""
    return .2+.66*sin(pi*(min(1.,max(0.,u/lungo)))**.88)


def volta(a, b, z, rise):
    return a,b,(lambda u: -2.6),(lambda u: z+rise*sqrt(max(0.,1-((2*u-a-b)/(b-a))**2)))


# Two Roman arches with a flood opening between them, two of 1520 beside the great roundel, and the Scaliger arch at the tower.
archi = ((.42,3.16,-1.35,1.3), (3.84,6.66,-1.35,1.42), (7.32,10.2,-1.35,1.42), (10.86,13.7,-1.35,1.32), (14.26,17.06,-1.3,1.06))
tondo, piena = (10.53,.02,.33), (3.5,.36,-.72,.62)
piloni = [(b+c)/2 for (_,b,*_),(c,*_) in zip(archi,archi[1:])]
vani = [volta(*q) for q in archi]
vani.append((tondo[0]-tondo[2],tondo[0]+tondo[2],lambda u: tondo[1]-sqrt(max(0.,tondo[2]**2-(u-tondo[0])**2)),
             lambda u: tondo[1]+sqrt(max(0.,tondo[2]**2-(u-tondo[0])**2))))
vani.append((piena[0]-piena[1]/2,piena[0]+piena[1]/2,lambda u: piena[2],
             lambda u: piena[2]+piena[3]-piena[1]/2+sqrt(max(0.,(piena[1]/2)**2-(u-piena[0])**2))))


def ponte_pietra(p):
    q, half = Plot(p,*testa,0.,asse), largo/2
    cuts = sorted({round(u,4) for u in [i*lungo/90 for i in range(91)]+[a+(b-a)*(1-cos(pi*k/18))/2 for a,b,*_ in vani for k in range(19)]})
    for s,t in zip(cuts,cuts[1:]):
        if t-s < .002:
            continue
        m, stone = (s+t)/2, 'Pietra romana' if t < 7.02 else 'Cotto'
        hole = next((v for v in vani if v[0] < m < v[1]),None)
        solid = [((-2.6,-2.6),(piano(s),piano(t)))] if hole is None else [((-2.6,-2.6),(hole[2](s),hole[2](t))),((hole[3](s),hole[3](t)),(piano(s),piano(t)))]
        for (a,b),(c,e) in solid:
            if c-a < .001 and e-b < .001:
                continue
            q.face([(s,-half,a),(t,-half,b),(t,-half,e),(s,-half,c)],stone)
            q.face([(t,half,b),(s,half,a),(s,half,c),(t,half,e)],stone)
        if hole:
            q.face([(s,half,hole[3](s)),(t,half,hole[3](t)),(t,-half,hole[3](t)),(s,-half,hole[3](s))],stone)
            if hole[2](m) > -2.5:
                q.face([(s,-half,hole[2](s)),(t,-half,hole[2](t)),(t,half,hole[2](t)),(s,half,hole[2](s))],stone)
        q.face([(s,-half,piano(s)),(t,-half,piano(t)),(t,half,piano(t)),(s,half,piano(s))],'Lastricato')
        for v in (-1,1):
            for lo,hi,w,m_ in ((0.,.24,.1,'Cotto'),(.24,.3,.17,'Pietra')):
                y0, y1 = v*half-w/2-v*.05, v*half+w/2-v*.05
                q.add([(u,y,piano(u)+h) for h in (lo,hi) for y in (y0,y1) for u in (s,t)],
                      ((4,5,7,6),(0,1,5,4),(3,2,6,7)),m_)
    for a,b,lo,hi in vani:
        stone = 'Pietra romana' if b < 7. else 'Cotto'
        if hi(a)-lo(a) > .01:
            q.face([(a,-half,lo(a)),(a,half,lo(a)),(a,half,hi(a)),(a,-half,hi(a))],stone)
            q.face([(b,half,lo(b)),(b,-half,lo(b)),(b,-half,hi(b)),(b,half,hi(b))],stone)
    for s in (0,1):
        f = Plot(q,0,0,0) if s == 0 else Plot(q,lungo,0,0,pi)
        for a,b,z,rise in archi:
            u = (a+b)/2 if s == 0 else lungo-(a+b)/2
            archivolt(f,u,-half-.035,z,(b-a)/2,rise,.17 if b < 7. else .15,.05,'Pietra' if b > 7. else 'Pietra romana',18)
        u = tondo[0] if s == 0 else lungo-tondo[0]
        archivolt(f,u,-half-.045,tondo[1],tondo[2],tondo[2],.13,.06,'Pietra',24,0.,2*pi)
        u = piena[0] if s == 0 else lungo-piena[0]
        archivolt(f,u,-half-.035,piena[2]+piena[3]-piena[1]/2,piena[1]/2,piena[1]/2,.08,.05,'Pietra romana',10)
    # The Roman part ends in a cornice below the brick parapet, the brick part in a string course.
    for s,t in zip(cuts,cuts[1:]):
        for v in (-1,1):
            q.add([(u,v*half+o,piano(u)+h) for h in (-.07,0.) for o in (-.045,.045) for u in (s,t)],((0,1,5,4),(3,2,6,7),(4,5,7,6),(1,0,2,3)),'Pietra')
    for u in piloni:
        stone = 'Pietra romana' if u < 4. else 'Pietra'
        w = .33
        for v,reach in ((-1,.62),(1,.36)):
            y = v*half
            plan = [(u-w,y),(u,y+v*reach),(u+w,y)]
            rings(q,[[(a,b,z) for a,b in (plan if v > 0 else plan)][::1 if v < 0 else -1] for z in (-2.6,-.78)],stone)
            top = [(u-w,y,-.78),(u,y+v*reach,-.78),(u+w,y,-.78),(u,y,-.36)]
            for i,j in ((0,1),(1,2)):
                tri = [top[i],top[j],top[3]]
                q.face(tri if v < 0 else tri[::-1],stone)
    return q


p = city_parts()
via = ponte_pietra(p)
p.draw('Ponte Pietra',0,0,0)


def torre(q):
    """The gate tower of 1298 on the city side."""
    half = .82
    q.block(0,0,-.95,2*half+.16,2*half+.16,2.4,'Muraglione')
    q.block(0,0,2.2,2*half,2*half,3.94,'Cotto chiaro')
    for i in (-1,1):
        for j in (-1,1):
            for k in range(9):
                w = .3 if k%2 else .2
                q.block(i*(half-w/2+.015),j*(half-.1+.015),.45+.42*k,w,.2,.2,'Tufo')
    for z,w in ((1.72,.05),(3.,.05),(4.12,.14)):
        q.block(0,0,z,2*half+w,2*half+w,.07,'Pietra')
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        if k%2 == 1:
            arch(f,0,-half-.012,.2,.86,1.2,.43,'reveal',12)
            archivolt(f,0,-half-.05,.97,.43,.43,.11,.06,'Pietra',12)
            for s in (-1,1):
                f.block(s*.485,-half-.02,.58,.11,.06,.78,'Pietra')
        for z,w,h in ((2.1,.24,.46),(3.3,.3,.5)):
            for u in ((0.,) if z < 3. else (-.36,.36)):
                arch(f,u,-half-.014,z,w+.1,h+.07,w/2+.05,'Pietra',8)
                arch(f,u,-half-.024,z+.02,w,h,w/2,'reveal' if z > 3. else 'honey',8)
    tetto(q,2*half,2*half,4.17,.62,'Coppo','padiglione',.2)


def tetto(q, w, l, z, rise, m, style='padiglione', o=.13, wall=None, colmo='Coppo chiaro'):
    """A low roof of curved tiles over a plan of w x l that is centred on q."""
    a, b = w/2+o, l/2+o
    if style in ('capanna','fronte'):
        f = q if style == 'capanna' else Plot(q,0,0,0,pi/2)
        if style == 'fronte':
            a, b, w, l = b, a, l, w
        drop = rise*o/(l/2)
        for s in (-1,1):
            near, far = ((-b,z-drop),(0.,z+rise)) if s < 0 else ((0.,z+rise),(b,z-drop))
            slab(f,[(u,v,h) for v,h in (near,far) for u in (-a,a)],m,.06)
        for s in (-1,1):
            tri = [(s*w/2,-l/2,z),(s*w/2,l/2,z),(s*w/2,0.,z+rise)]
            f.face(tri if s > 0 else tri[::-1],wall)
        f.tube((-a,0,z+rise+.06),(a,0,z+rise+.06),.05,colmo,n=6)
        return
    e, g = (a-.94*b,.01) if w >= l else (.01,b-.94*a)
    base = [(-a,-b),(a,-b),(a,b),(-a,b)]
    top = [(-e,-g),(e,-g),(e,g),(-e,g)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(s,t) in zip(base,top):
        q.tube((u,v,z+.01),(s,t,z+rise),.04,colmo,n=5)
    if max(e,g) > .05:
        q.tube((-e,-g,z+rise),(e,g,z+rise),.05,colmo,n=6)


p = city_parts()
ingresso = Plot(p,*Plot(p,*testa,0.,asse).point(lungo+.98,0)[:2],0.,asse)
torre(ingresso)
p.draw('Torre di Ponte Pietra',0,0,0)


group('12  •  Case')
plots = Plots()
imposte = ('Persiane verdi','Persiane verdi','Persiane brune','Persiane grigie')
for name,tone in (('Persiane verdi','4f6f55'),('Persiane brune','7b4a34'),('Persiane grigie','8b9590')):
    surface(name,tone,.62)


def finestra(f, u, y, z, w, h, trim, shutter, detail=2, glass=None):
    """A casement with a stone surround and open shutters in the wall v = y."""
    glass = glass or caso.choice(panes)
    if detail < 2:
        quad(f,u,y-.012,z-.035,w+.08,h+.07,trim)
        quad(f,u,y-.022,z,w,h,glass)
        if shutter:
            for s in (-1,1):
                quad(f,u+s*(.75*w+.045),y-.018,z-.01,.5*w,h+.02,shutter)
        return
    quad(f,u,y-.012,z-.045,w+.1,h+.09,trim)
    quad(f,u,y-.022,z,w,h,glass)
    f.block(u,y-.035,z-.05,w+.16,.07,.035,trim)
    quad(f,u,y-.03,z,.022,h,'joinery')
    quad(f,u,y-.03,z+.6*h,w,.018,'joinery')
    if shutter:
        for s in (-1,1):
            f.block(u+s*(.77*w+.03),y-.03,z+h/2,.52*w,.03,h+.03,shutter)


def balcone(f, u, y, z, w, reach=.2, h=.27):
    f.block(u,y-reach/2,z-.025,w,reach,.05,'Pietra')
    f.block(u,y-reach+.012,z+h,w,.02,.02,'Ferro')
    n = max(4,round(w/.08))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),y-reach+.012,z,.013,h,'Ferro')
    for s in (-1,1):
        f.block(u+s*(w/2-.01),y-reach/2,z+h,.02,reach,.02,'Ferro')


def camino(q, u, v, z0, z1, w=.17):
    """A plastered chimney under a little roof of tiles."""
    q.block(u,v,(z0+z1)/2,w,w*1.4,z1-z0,caso.choice(('Intonaco bianco','Cotto chiaro','Intonaco tortora','Cotto')))
    q.block(u,v,z1+.05,w*.7,w*1.1,.1,'reveal')
    slab(q,[(u-.75*w,v-w,z1+.1),(u,v-w,z1+.2),(u-.75*w,v+w,z1+.1),(u,v+w,z1+.2)],'Coppo',.03)
    slab(q,[(u,v-w,z1+.2),(u+.75*w,v-w,z1+.1),(u,v+w,z1+.2),(u+.75*w,v+w,z1+.1)],'Coppo',.03)


fioriere = []


def altana(q, u, v, z, w=1.5, l=1.2, tenda=0):
    """A timber terrace on posts above the ridge, for drying clothes and for summer evenings."""
    for i in (-1,1):
        for j in (-1,1):
            q.block(u+i*(w/2-.05),v+j*(l/2-.05),z+.02,.07,.07,1.16,'Legno')
    q.block(u,v,z+.24,w,l,.06,'Legno')
    for s in (-1,1):
        for h in (.36,.5):
            q.block(u,v+s*(l/2-.03),z+h,w,.03,.025,'Legno')
            q.block(u+s*(w/2-.03),v,z+h,.03,l,.025,'Legno')
    if tenda:
        for i in range(5):
            q.block(u,v+(i/4-.5)*(l-.1),z+1.12,w+.14,.04,.05,'Legno')
        for s in (-1,1):
            q.block(u+s*(w/2-.05),v,z+1.07,.05,l+.14,.05,'Legno')
        for i in range(6):
            lathe(q,u+(i/5-.5)*.9*w,v-l/2-.03,[(z+.94-.05*sin(pi*i/5),.012),(z+.97-.05*sin(pi*i/5),.03),(z+1.-.05*sin(pi*i/5),.012)],'Globo',5)
        if tenda > 1:
            for i in range(6):
                a, b = u+(i/6-.5)*.8*w, u+((i+1)/6-.5)*.8*w
                slab(q,[(a,v-.4*l,z+1.1),(b,v-.4*l,z+1.1),(a,v+.4*l,z+1.26),(b,v+.4*l,z+1.26)],'Tela' if i%2 else 'Tela verde',.02)
    q.vertical(u+.16*w,v-.1*l,z+.27,z+.46,.018,'Ferro',n=5)
    lathe(q,u+.16*w,v-.1*l,[(z+.46,.15),(z+.48,.15)],'Pietra',9)
    for s in (-1,1):
        q.block(u+.16*w+s*.24,v-.1*l,z+.35,.11,.13,.03,'Legno')
        q.block(u+.16*w+s*.3,v-.1*l,z+.43,.02,.13,.17,'Legno')
    for s in (-.36,-.12,.12,.36):
        fioriere.append((q.point(u+s*w,v-l/2-.02,z+.56),q,.2))


def casa(p, x, d, z, w, l, floors, turn=0., *, s=.58, wall='Intonaco ocra', roof='Coppo', trim='Stucco', style='padiglione',
         shutter='Persiane verdi', shop=False, detail=2, terrace=0, balcony=0, stacks=1, bays=None, base=None, blind=()):
    """A town house of w x l centred on (x, d). Its front looks towards -v. blind lists the party walls: 1 right, 3 left."""
    q = Plot(p,x,d,z,turn)
    h = floors*s+.12
    q.block(0,0,(h-1.2)/2,w,l,h+1.2,wall)
    for side,face in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        # Sides that turn their back to the camera stay plain.
        if face < .06 or side in blind:
            continue
        span, out = (l,w/2) if side%2 else (w,l/2)
        n = bays or max(1,round(span/.86))
        f, t = Plot(q,0,0,0,side*pi/2), span/n
        if base and not shop:
            f.block(0,-out,.09,span+.03,.05,.18,base)
        for j in range(floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*.97
                if j == 0:
                    k = .3*t
                    if shop and side == 0:
                        arch(f,u,-out-.012,0.,2*k+.12,.86*s,.2,trim,8)
                        arch(f,u,-out-.024,0.,2*k,.78*s,.18,caso.choice(('honey','amber','honey','bottle','smoke')),8)
                    elif (i*7+floors+round(9*w))%3:
                        finestra(f,u,-out,.3*s,.21,.42*s,trim,None,min(detail,1))
                    else:
                        quad(f,u,-out-.012,0.,.34,.82*s,trim)
                        quad(f,u,-out-.022,0.,.25,.75*s,caso.choice(('Legno','Persiane verdi','Persiane brune')))
                else:
                    low = j == floors-1 and floors > 2
                    tall = balcony == j and side == 0
                    finestra(f,u,-out,(j+(.02 if tall else .3 if low else .2))*s+.06,.25,(.72 if tall else .4 if low else .58)*s,trim,shutter,detail)
                    if tall and detail > 1:
                        balcone(f,u,-out,j*s+.07,.56)
                        if caso.random() < .5:
                            fioriere.append((f.point(u,-out-.22,j*s+.34),f,.5))
        if detail > 1:
            f.block(0,-out,s+.03,span+.03,.05,.045,trim)
        f.block(0,-out-.02,h-.04,span+.08,.12,.07,trim)
    a, b = (l,w) if style == 'fronte' else (w,l)
    rise = .19*min(w,l)+.06 if style == 'padiglione' else .19*b+.04
    tetto(q,w,l,h,rise,roof,style,.14,wall,'Coppo chiaro' if roof != 'Coppo chiaro' else 'Coppo')
    for i in range(stacks):
        u, v = (.3 if i%2 else -.32)*w*caso.uniform(.8,1.1), (.14 if i < 2 else -.2)*l*caso.uniform(.4,1.3)
        camino(q,u,v,h,h+rise*.8+caso.uniform(.14,.34))
    if terrace:
        altana(q,.05*w,.08*l,h+.62*rise,min(1.7,.62*w),min(1.35,.46*l),terrace-1)
    return q


def fila(name, seed, points, *, w=(2.1,3.1), l=(2.3,3.), floors=(2,3,3,4), detail=2, s=(.54,.62), shops=0., terraces=0., gaps=0.,
         sway=.05, step=.1, where=None, styles=('padiglione','capanna','padiglione','capanna','fronte'), high=9.):
    """Houses side by side. Their fronts follow the points, which run from left to right as seen from the street."""
    r, p = Random(seed), city_parts()
    run = [0.]
    for (x,d),(u,v) in zip(points,points[1:]):
        run.append(run[-1]+hypot(u-x,v-d))
    xs, ds = list(zip(run,(q[0] for q in points))), list(zip(run,(q[1] for q in points)))
    at, last, row = 0., (None,None), []
    k, m = r.uniform(*w), r.uniform(*l)
    while at+k < run[-1]+.3:
        a, b, c, e = linea(xs,at), linea(ds,at), linea(xs,at+k), linea(ds,at+k)
        t = atan2(e-b,c-a)
        o = m/2+r.uniform(-step,step)
        x, d = (a+c)/2-o*sin(t), (b+e)/2+o*cos(t)
        if abs(x) > town.lens.reach(d)+1.5 or not plots.fits(x,d,.92*k,.88*m,t) or (where and not where(x,d)):
            at += .25
            continue
        plots.reserve(x,d,k,m,t,fixed=True)
        if d > 8.:
            town.reserve(x,d,k+.3,m+.3,t)
        row.append((at,at+k,x,d,k,m,t+r.uniform(-sway,sway)))
        at += k+(r.uniform(.5,1.2) if r.random() < gaps else 0.)
        k, m = r.uniform(*w), r.uniform(*l)
    for i,(start,stop,x,d,k,m,t) in enumerate(row):
        z = min(terra(x+u*cos(t)-v*sin(t),d+u*sin(t)+v*cos(t)) for u in (-k/2,k/2) for v in (-m/2,m/2))
        last = r.choice([q for q in intonaci if q != last[0]]), r.choice([q for q in tegole if q != last[1]])
        blind = [side for side,near in ((3,i > 0 and start-row[i-1][1] < .1),(1,i < len(row)-1 and row[i+1][0]-stop < .1)) if near]
        casa(p,x,d,z,k+.01,m,min(high,r.choice(floors)),t,s=r.uniform(*s),wall=last[0],roof=last[1],
             trim=r.choice(('Stucco','Stucco','Pietra')),style=r.choice(styles),shutter=r.choice(imposte),shop=r.random() < shops,
             detail=detail,terrace=r.choice((1,1,2,3)) if r.random() < terraces else 0,balcony=r.choice((0,0,1,2)),
             stacks=r.choice((1,1,2,2,3)),base=r.choice((None,'Pietra','Muraglione')),blind=blind)
    p.draw(name,0,0,0)




group('13  •  Castel San Pietro')


def lati(q, w, l):
    """The walls of a block of w x l that can be seen: a frame that looks outwards, the length and the plane of the wall."""
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        a, b = f.point(0,0), f.point(0,1)
        if b[1]-a[1] > -.3:
            yield f, (l if k%2 else w), -(w if k%2 else l)/2


def merli(f, a, b, y, z, w=.24, h=.16, deep=.08, m='Stucco', coda=False):
    """Battlements from a to b on the wall head. coda cuts them into the swallowtails of the Scaligers."""
    n = max(1,round((b-a)/w))
    k = (b-a)/n
    for i in range(n):
        u, e = a+(i+.5)*k, .29*k
        if coda:
            polygon(f,[(u-e,z),(u+e,z),(u+e,z+h),(u,z+.5*h),(u-e,z+h)],y-deep/2,deep,m)
        else:
            f.block(u,y,z+h/2,2*e,deep,h,m)


def monofora(f, u, y, z, w, h, ring='Pietra', glass=None, b=.045, n=8):
    """A round-headed window in a stone ring."""
    arch(f,u,y-.014,z-.03,w+2*b,h+b+.03,w/2+b,ring,n)
    arch(f,u,y-.026,z,w,h,w/2,glass or caso.choice(panes),n)


def castel_san_pietro(q):
    """The Austrian barracks of 1852-58: four storeys of brick between two higher towers."""
    levels = ((.12,.3,.19),(.62,.36,.2),(1.14,.3,.19),(1.6,.22,.15))
    parts = [(0.,6.5,2.1,2.04,13,4)]+[(s*4.02,1.6,2.7,2.52,3,5) for s in (-1,1)]
    for x,w,l,h,bays,floors in parts:
        b = Plot(q,x,0,0)
        b.block(0,0,h/2-.15,w,l,h+.3,'Cotto asburgico')
        b.block(0,0,.02,w+.08,l+.08,.12,'Muraglione')
        for z in (.55,1.07,1.54,2.06)[:floors-1]:
            b.block(0,0,z,w+.04,l+.04,.035,'Ammonitico')
        for f,span,out in lati(b,w,l):
            n = max(2,round(span*bays/w))
            for i in range(n):
                u = ((i+.5)/n-.5)*(span-.16)
                for z,a,k in (levels+((2.12,.24,.17),))[:floors]:
                    if x == 0. and abs(u) < .3 and z < .5:
                        continue
                    monofora(f,u,out,z,k,a,'Ammonitico',caso.choice(('cool','smoke','reveal','cool','honey')))
            f.block(0,out-.02,h-.02,span+.1,.12,.06,'Ammonitico')
            m = round(span/.17)
            for i in range(m):
                f.block(((i+.5)/m-.5)*span,out-.03,h-.12,.07,.06,.12,'Ammonitico')
            lato_ = f.point(1,0)[1]-f.point(0,0)[1]
            a, c = (-span/2-.03,span/2+.03) if abs(lato_) < .5 else (-span/2,-span/2+.8) if lato_ > 0 else (span/2-.8,span/2)
            merli(f,a,c,out-.03,h,.25,.17)
        tetto(b,w-.3,l-.3,h-.2,.14,'Coppo bruno','padiglione',0.)
    q.block(0,-1.1,.36,.84,.14,.8,'Ammonitico')
    arch(q,0,-1.18,.04,.46,.62,.23,'reveal',10)
    for i in range(3):
        q.block(0,-1.3-.1*i,-.02-.04*i,1.1,.3,.1,'Pietra')
    # The terrace on the walls of the Visconti castle.
    q.block(0,-3.42,-.62,10.3,.26,1.56,'Muraglione')
    q.block(0,-3.42,.19,10.38,.34,.07,'Pietra')
    for s in (-1,1):
        q.block(s*5.1,-1.5,-.62,.26,3.6,1.56,'Muraglione')
        q.block(s*5.1,-1.5,.19,.34,3.76,.07,'Pietra')
        lathe(q,s*5.1,-3.42,[(-1.7,.4),(-.1,.32),(.2,.32),(.21,.37),(.28,.37)],'Muraglione',12)
    for i in range(9):
        if abs(i-4) > .5:
            q.block((i-4)*1.1,-3.6,-.68,.3,.22,1.5,'Muraglione')
    q.block(-.4,-5.05,-1.25,7.4,.24,1.2,'Muraglione')
    merli(q,-4.1,3.3,-5.05,-.65,.36,.16,.18,'Muraglione')


p = city_parts()
castel_san_pietro(Plot(p,*castello[:2],castello[2],castello[3]))
p.draw('Castel San Pietro',0,0,0)
plots.reserve(castello[0],castello[1]-.2,11.4,7.2,castello[3],fixed=True)
town.reserve(castello[0],castello[1],11.6,8.,castello[3])


group('14  •  Teatro Romano')


def teatro_romano(q):
    giri, passo, alzata = 15, .212, .1
    def at(r, a, z):
        return r*cos(a), r*sin(a), z
    # Rows further up are complete only in the middle, grass has taken the ends.
    for i in range(giri):
        r, z = 1.7+passo*i, alzata*i
        lo, hi = (.03,.97) if i < 8 else (.03+.03*(i-7)+.03*(i%2),.97-.012*(i-7)-.02*(i%3))
        n = 30
        for k in range(n):
            a, b = pi*(lo+(hi-lo)*k/n), pi*(lo+(hi-lo)*(k+1)/n)
            q.face([at(r,b,z),at(r,a,z),at(r,a,z+alzata),at(r,b,z+alzata)],'Gradoni')
            q.face([at(r,a,z+alzata),at(r+passo,a,z+alzata),at(r+passo,b,z+alzata),at(r,b,z+alzata)],'Pietra romana' if i%8 == 7 else 'Gradoni')
        for k in range(1,6):
            a = pi*k/6
            if lo+.03 < k/6 < hi-.03:
                c = Plot(q,*at(r+.06,a,z),a-pi/2)
                c.block(0,0,.03,.2,.13,.1,'Pietra romana')
    for s in (-1,1):
        # The side walls of the cavea.
        side = [(1.7,-.2),(4.95,-.2),(4.95,1.36),(4.1,1.3),(4.05,.98),(3.1,.9),(3.05,.6),(1.7,.34)]
        polygon(q,side if s > 0 else [(-u,z) for u,z in side[::-1]],-.34,.3,'Pietra romana')
        for i in range(3):
            arch(q,s*(4.45-.72*i),-.355,-.1,.42,.92-.2*i,.21,'reveal',8)
    # Ten arches of the loggia stand again above the left half.
    for k in range(10):
        a = pi*(.555+.037*k)
        c = Plot(q,*at(5.12,a,1.44),a-pi/2)
        for s in (-1,1):
            c.block(s*.27,0,.2,.1,.16,.56,'Pietra romana')
        archivolt(c,0,-.08,.42,.2,.2,.1,.16,'Pietra romana',8)
        c.block(0,0,.76+.004*(k%2),.66,.2,.07,'Pietra romana')
    # Retaining walls with niches carry the terraces on the right.
    for k in range(9):
        a = pi*(.05+.048*k)
        c = Plot(q,*at(5.05,a,1.3),a-pi/2)
        c.block(0,.1,.26,.8,.22,.9,'Tufo')
        c.block(0,.08,.73+.004*(k%2),.82,.3,.05,'Pietra')
        if k%2:
            arch(c,0,-.022,.06,.34,.5,.17,'reveal',8)
    polygon(q,[(-1.7,-.04),(1.7,-.04),(1.7,0.),(-1.7,0.)],-.1,.02,'Pietra romana')
    q.add([(0,0,-.01)]+[at(1.72,pi*k/18,-.01) for k in range(19)],[(0,k+1,k+2) for k in range(18)],'Ghiaia')
    # Stage: the ruined scene wall behind a timber floor for the summer festival.
    q.block(0,-.8,.02,3.7,1.,.2,'Legno')
    for i in range(14):
        u, h = -3.3+.5*i, .14+.34*abs(sin(2.3*i))*(.4+.6*(abs(i-6.5) > 3))
        q.block(u,-1.62,h/2-.1,.34,.3,h+.2,'Pietra romana')
        if i%3 == 0:
            q.vertical(u,-1.62,h,h+.5+.2*(i%2),.06,'Pietra romana',.052,8)
            q.block(u,-1.62,h+.55+.2*(i%2),.17,.17,.08,'Pietra romana')


def san_siro_e_libera(q):
    """The little church of the 10th century over the seats, with the double stair of the 17th in front."""
    q.block(0,0,.5,1.3,1.9,1.4,'Intonaco crema')
    tetto(q,1.3,1.9,1.2,.36,'Coppo','fronte',.1,'Intonaco crema')
    arch(q,0,-.965,.04,.34,.5,.17,'Legno',8)
    archivolt(q,0,-1.,.37,.17,.17,.06,.05,'Pietra',8)
    archivolt(q,0,-.99,1.02,.11,.11,.05,.04,'Pietra',12,0.,2*pi)
    q.add([(.11*cos(k*pi/6),-.964,1.02+.11*sin(k*pi/6)) for k in range(12)],[tuple(range(12))],'amber')
    for s in (-1,1):
        q.block(s*.27,-1.1,.62,.05,.3,.05,'Pietra')
        slab(q,[(s*.34 if s < 0 else 0.,-1.3,.68 if s < 0 else .84),(0. if s < 0 else .34,-1.3,.84 if s < 0 else .68),
                (s*.34 if s < 0 else 0.,-.93,.68 if s < 0 else .84),(0. if s < 0 else .34,-.93,.84 if s < 0 else .68)],'Coppo',.04)
    q.block(0,-1.24,-.5,.9,.6,1.04,'Pietra')
    for s in (-1,1):
        for i in range(9):
            q.block(s*(.5+.13*i),-1.36,-.52-.055*i,.13,.36,1.-.02*i,'Pietra')
        slab(q,[(min(s*.45,s*1.62),-1.58,.22 if s > 0 else -.3),(max(s*.45,s*1.62),-1.58,-.3 if s > 0 else .22),
                (min(s*.45,s*1.62),-1.52,.22 if s > 0 else -.3),(max(s*.45,s*1.62),-1.52,-.3 if s > 0 else .22)],'Pietra',.06)
    q.block(0,-1.55,.12,.9,.06,.24,'Pietra')
    q.block(.42,.75,1.7,.3,.3,.7,'Intonaco crema')
    arch(q,.42,.595,1.72,.14,.24,.07,'reveal',6)
    tetto(Plot(q,.42,.75,0),.3,.3,2.04,.14,'Coppo','padiglione',.05)


def san_girolamo(q):
    """The former convent, today the museum above the theatre."""
    parts = ((0.,.2,5.4,1.7,1.5,'Intonaco giallo'), (-2.2,-.75,1.5,1.6,1.28,'Intonaco crema'), (2.35,-.5,1.2,1.5,1.86,'Intonaco giallo'))
    for x,y,w,l,h,wall in parts:
        b = Plot(q,x,y,0)
        b.block(0,0,h/2-.4,w,l,h+.8,wall)
        for f,span,out in lati(b,w,l):
            n = max(1,round(span/.52))
            for i in range(n):
                u = ((i+.5)/n-.5)*(span-.1)
                if x == 0. and abs(f.s) < .1 and f.c > 0:
                    monofora(f,u,out,.02,.32,.56,'Pietra',caso.choice(('reveal','honey','reveal','smoke')))
                else:
                    finestra(f,u,out,.22,.17,.26,'Stucco',None,1)
                for z in (.88,1.36)[:1 if h < 1.7 else 2]:
                    finestra(f,u,out,z,.18,.3 if z < 1. else .24,'Stucco',None if i%2 else 'Persiane brune',1)
            f.block(0,out-.02,h-.03,span+.08,.1,.06,'Stucco')
        tetto(b,w,l,h,.2*min(w,l)+.08,'Coppo' if x else 'Coppo antico','padiglione',.13)
    q.block(-.6,.7,1.95,.34,.34,1.,'Cotto chiaro')
    for f,_,out in lati(Plot(q,-.6,.7,0),.34,.34):
        arch(f,0,out-.012,2.06,.16,.28,.08,'reveal',6)
    tetto(Plot(q,-.6,.7,0),.34,.34,2.44,.2,'Coppo','padiglione',.06)
    q.block(0,-1.95,-.62,7.4,.24,1.5,'Tufo')
    q.block(0,-1.95,.16,7.5,.32,.07,'Pietra')
    for i in range(7):
        arch(q,(i-3)*1.02,-2.085,-1.2,.62,1.05,.31,'reveal',8)
        archivolt(q,(i-3)*1.02,-2.1,-.46,.31,.31,.07,.03,'Pietra',8)


p = city_parts()
scena = Plot(p,*teatro[:3],teatro[3])
teatro_romano(scena)
san_siro_e_libera(Plot(scena,.35,6.4,1.62,-.12))
san_girolamo(Plot(p,*convento[:2],convento[2],convento[3]))
p.draw('Teatro Romano',0,0,0)
for x,d,w,l,t in ((5.6,16.1,10.8,8.8,.3), (*convento[:2],8.,5.,convento[3])):
    plots.reserve(x,d,w,l,t,fixed=True)
    town.reserve(x,d,w,l,t)


group('15  •  Scalone e funicolare')
giri = ((-4.5,8.1),(-4.3,9.5),(-2.3,10.6),(-4.7,11.7),(-2.2,12.9),(-4.8,14.2),(-2.3,15.4),(-4.2,16.5),(-3.6,17.6))
p = city_parts()
for (a,b),(c,e) in zip(giri,giri[1:]):
    t, via_ = atan2(e-b,c-a), hypot(c-a,e-b)
    n, s = round(via_/.17), -1 if c > a else 1
    for i in range(n):
        x, d = a+(c-a)*(i+.5)/n, b+(e-b)*(i+.5)/n
        q = Plot(p,x,d,terra(x,d),t)
        q.block(0,0,-.08,via_/n,.46,.36,'Gradoni')
        q.block(0,s*.26,.08,via_/n,.07,.5,'Pietra')
    Plot(p,c,e,terra(c,e),t).block(0,0,-.05,.72,.72,.32,'Gradoni')
piede, cima = (-13.4,12.2), (-9.3,20.4)
rampa = [(piede[0]+(cima[0]-piede[0])*i/36,piede[1]+(cima[1]-piede[1])*i/36) for i in range(37)]
verso = atan2(cima[1]-piede[1],cima[0]-piede[0])
nx, nd = -sin(verso), cos(verso)
for (a,b),(c,e) in zip(rampa,rampa[1:]):
    y, z = terra(a,b)+.12, terra(c,e)+.12
    def lungo_binario(o, w, h, m):
        p.face([(a+nx*(o+w),b+nd*(o+w),y+h),(a+nx*(o-w),b+nd*(o-w),y+h),(c+nx*(o-w),e+nd*(o-w),z+h),(c+nx*(o+w),e+nd*(o+w),z+h)],m)
    lungo_binario(0.,.36,0.,'Gradoni')
    for o in (-.15,.15):
        lungo_binario(o,.022,.03,'Ferro')
    for o in (-.36,.36):
        f = [(a+nx*o,b+nd*o,y-.5),(c+nx*o,e+nd*o,z-.5),(c+nx*o,e+nd*o,z),(a+nx*o,b+nd*o,y)]
        p.face(f if o < 0 else f[::-1],'Muraglione')
x, d = rampa[21]
q = Plot(p,x,d,terra(x,d)+.16,verso-pi/2)
q.block(0,0,.27,.46,.7,.46,'Tela rossa')
q.block(0,0,.34,.48,.6,.2,'cool')
q.block(0,0,.52,.5,.74,.05,'Stucco')
casa(p,piede[0]-.1,piede[1]-.75,terra(*piede)-.1,1.7,1.2,1,verso-pi/2,s=.7,wall='Intonaco giallo',roof='Coppo',shop=True,stacks=0,bays=3)
q = Plot(p,cima[0],cima[1]+.7,castello[2],verso-pi/2)
q.block(0,0,.3,1.1,1.,.6,'Intonaco crema')
arch(q,0,-.512,.02,.6,.52,.2,'cool',8)
tetto(q,1.1,1.,.6,.24,'Coppo','padiglione',.16)
p.draw('Scalone e funicolare',0,0,0)
for a,b in (giri[0],giri[-1]),(piede,cima):
    t = atan2(b[1]-a[1],b[0]-a[0])
    plots.reserve((a[0]+b[0])/2,(a[1]+b[1])/2,hypot(b[0]-a[0],b[1]-a[1])+(-3. if a == giri[0] else 1.),3. if a == giri[0] else 1.2,t,fixed=True)


group('16  •  Santo Stefano e San Giorgio')


def santo_stefano(q):
    """Bands of tuff and brick, and the octagonal drum with two orders of twin windows."""
    for i in range(16):
        q.block(0,0,-.3+.15*i,1.44,5.,.15,'Tufo' if i%2 else 'Cotto')
        if i < 11:
            for s in (-1,1):
                q.block(s*1.08,0,-.3+.15*i,.76,5.,.15,'Tufo' if i%2 else 'Cotto chiaro')
    tetto(q,1.44,5.,2.02,.36,'Coppo','fronte',.1,'Tufo')
    for s in (-1,1):
        q.add([(s*.68,-2.6,1.72),(s*1.56,-2.6,1.34),(s*1.56,2.6,1.34),(s*.68,2.6,1.72),
               (s*.68,-2.6,1.66),(s*1.56,-2.6,1.28),(s*1.56,2.6,1.28),(s*.68,2.6,1.66)],
              ((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3)) if s > 0 else ((3,2,1,0),(5,6,7,4),(1,5,4,0),(2,6,5,1),(3,7,6,2)),'Coppo')
        q.block(s*.55,-2.52,1.,.12,.06,2.,'Pietra')
        monofora(q,s*1.06,-2.5,.5,.16,.42,'Pietra')
    arch(q,0,-2.515,0.,.5,.78,.25,'Pietra',10)
    arch(q,0,-2.53,0.,.38,.7,.19,'Legno',10)
    for s in (-1,1):
        q.block(s*.3,-2.68,.72,.06,.36,.06,'Pietra')
    slab(q,[(-.4,-2.9,.78),(0.,-2.9,.98),(-.4,-2.5,.78),(0.,-2.5,.98)],'Coppo',.04)
    slab(q,[(0.,-2.9,.98),(.4,-2.9,.78),(0.,-2.5,.98),(.4,-2.5,.78)],'Coppo',.04)
    archivolt(q,0,-2.54,1.42,.2,.2,.06,.05,'Pietra',16,0.,2*pi)
    q.add([(.2*cos(k*pi/8),-2.512,1.42+.2*sin(k*pi/8)) for k in range(16)],[tuple(range(16))],'amber')
    for i in range(6):
        for s in (-1,1):
            f = Plot(q,0,0,0,s*pi/2)
            monofora(f,-2.+.8*i,-1.46,.42,.16,.4,'Pietra')
    r = 1.12
    lathe(q,0,1.2,[(1.2,r),(3.42,r),(3.42,r+.1),(3.52,r+.12)],'Cotto',8,pi/8)
    for k in range(8):
        f, y = Plot(q,0,1.2,0,k*pi/4), -r*cos(pi/8)
        for z,h in ((2.06,.42),(2.78,.44)):
            for u in (-.13,.13):
                monofora(f,u,y,z,.15,h,'Pietra',caso.choice(('smoke','cool','reveal')),.035,6)
        f.block(0,y-.02,2.62,.86,.06,.06,'Pietra')
        f.block(-.43,y+.0,2.5,.09,.07,1.9,'Pietra')
    lathe(q,0,1.2,[(3.5,r+.2),(3.56,r+.2),(4.0,.16),(4.02,.16)],'Coppo',8,pi/8)
    lathe(q,0,1.2,[(4.,.15),(4.3,.15),(4.3,.2),(4.5,.02)],'Pietra',8,pi/8)
    q.block(.9,2.1,1.3,.7,.7,3.4,'Tufo')
    for f,_,out in lati(Plot(q,.9,2.1,0),.7,.7):
        for u in (-.13,.13):
            monofora(f,u,out,2.3,.15,.42,'Pietra','reveal',.035,6)
    tetto(Plot(q,.9,2.1,0),.7,.7,3.,.42,'Coppo','padiglione',.08)


def san_giorgio(q):
    """The white front in two orders by the river, the lead dome of Sanmicheli and the stump of a campanile."""
    q.block(0,.1,1.2,3.1,6.2,2.9,'Cotto chiaro')
    tetto(Plot(q,0,.1,0),3.1,6.2,2.62,.6,'Coppo','fronte',.1,'Cotto chiaro')
    for f,span,out in lati(Plot(q,0,.1,0),3.1,6.2):
        if span > 4.:
            for i in range(6):
                f.block((i-2.5)*1.,out-.05,1.2,.16,.12,2.7,'Pietra')
                if i < 5:
                    monofora(f,(i-2.)*1.,out,1.3,.34,.7,'Pietra')
            f.block(0,out-.04,2.56,span+.1,.16,.12,'Pietra')
    y = -3.04
    q.block(0,y,.75,3.36,.16,1.9,'Ammonitico')
    q.block(0,y,2.3,3.2,.14,1.36,'Ammonitico')
    for z,w,d in ((1.62,3.5,.3),(1.72,3.44,.24),(2.94,3.4,.28)):
        q.block(0,y-.03,z,w,d,.08,'Pietra')
    for lo,hi,w in ((0.,1.56,.17),(1.78,2.88,.14)):
        for u in (-1.52,-1.02,-.5,.5,1.02,1.52):
            q.block(u,y-.11,(lo+hi)/2,w,.1,hi-lo,'Ammonitico')
            q.block(u,y-.12,hi-.06,w+.07,.13,.09,'Pietra')
            q.block(u,y-.12,lo+.06,w+.06,.13,.12,'Pietra')
    polygon(q,[(-1.74,2.98),(1.74,2.98),(0.,3.66)],y-.1,.2,'Ammonitico')
    for s in (-1,1):
        slab(q,[(min(0,s*1.82),y-.18,3.0 if s < 0 else 3.72),(max(0,s*1.82),y-.18,3.72 if s < 0 else 3.0),
                (min(0,s*1.82),y+.16,3.0 if s < 0 else 3.72),(max(0,s*1.82),y+.16,3.72 if s < 0 else 3.0)],'Pietra',.06)
    arch(q,0,y-.09,0.,.66,1.2,.33,'Pietra',12)
    arch(q,0,y-.1,0.,.5,1.1,.25,'Legno',12)
    for s in (-1,1):
        for z,h in ((.42,.72),(2.,.6)):
            monofora(q,s*.76,y-.075,z,.26,h,'Pietra','reveal')
            monofora(q,s*1.27,y-.075,z,.2,h*.85,'Pietra','reveal')
    monofora(q,0,y-.075,1.9,.5,.78,'Pietra','amber',.06,12)
    for i in range(3):
        q.block(0,y-.32-.16*i,-.02-.05*i,3.3,.5,.1,'Pietra')
    c = 1.5
    lathe(q,0,c,[(2.3,1.36),(3.0,1.36)],'Cotto chiaro',20)
    lathe(q,0,c,[(3.,1.3),(4.02,1.3)],'Ammonitico',20)
    lathe(q,0,c,[(4.,1.42),(4.1,1.42)],'Pietra',20)
    for k in range(20):
        f = Plot(q,0,c,0,k*pi/10)
        if f.point(0,1)[1] > f.point(0,0)[1]-.3:
            f.block(-.2,-1.33,3.5,.09,.09,1.,'Pietra')
            if k%2 == 0:
                monofora(f,0,-1.29,3.2,.2,.52,'Pietra',caso.choice(('smoke','honey','cool')),.04,6)
    lathe(q,0,c,[(4.1,1.36),(4.4,1.32),(4.72,1.2),(5.02,.98),(5.26,.7),(5.42,.38),(5.46,.3)],'Piombo',24)
    for k in range(12):
        a = k*pi/6
        for (z,r),(h,t) in zip(((4.1,1.38),(4.4,1.34),(4.72,1.22),(5.02,1.),(5.26,.72)),((4.4,1.34),(4.72,1.22),(5.02,1.),(5.26,.72),(5.44,.36))):
            q.tube((r*cos(a),c+r*sin(a),z),(t*cos(a),c+t*sin(a),h),.022,'Piombo',n=4)
    lathe(q,0,c,[(5.42,.3),(5.86,.26),(5.86,.34),(5.94,.34),(6.1,.2),(6.26,.04)],'Ammonitico',10)
    q.vertical(0,c,6.2,6.62,.016,'bronze',n=5)
    q.block(0,c,6.5,.16,.03,.03,'bronze')
    for z,m in ((.4,'Tufo'),(1.5,'Tufo'),(2.6,'Cotto chiaro')):
        q.block(1.1,2.6,z,1.24,1.24,1.1,m)
    q.block(1.1,2.6,3.2,1.34,1.34,.1,'Pietra')
    for f,_,out in lati(Plot(q,1.1,2.6,0),1.24,1.24):
        for u in (-.42,.42):
            f.block(u,out-.02,1.7,.16,.06,2.9,'Pietra')
        monofora(f,0,out,2.4,.3,.56,'Pietra','reveal')


p = city_parts()
stefano, giorgio = (-8.9,8.8,terra(-8.9,6.6)+.02,-.06), (-16.7,-12.2,0.,.02)
santo_stefano(Plot(p,*stefano))
san_giorgio(Plot(p,*giorgio,.92))
p.draw('Santo Stefano e San Giorgio',0,0,0)
for x,d,w,l,t in ((*stefano[:2],3.4,5.6,-.06), (stefano[0]+.2,stefano[1]-3.9,3.4,2.,0.), (*giorgio[:2],3.8,7.4,0.), (giorgio[0]-.4,giorgio[1]-4.6,4.6,2.2,0.)):
    plots.reserve(x,d,w,l,t,fixed=True)


group('17  •  Duomo e Vescovado')
duomo = (10.2,-29.6,0.,-.85)


def bifora(f, u, y, z, w, h, ring='Pietra', glass=None):
    """Twin lights under one arch."""
    arch(f,u,y-.012,z-.04,w+.1,h+.09,w/2+.05,ring,10)
    for s in (-1,1):
        arch(f,u+s*.24*w,y-.024,z,.38*w,.72*h,.19*w,glass or caso.choice(panes),6)
    f.add([(u+.13*w*cos(k*pi/4),y-.025,z+.84*h+.13*w*sin(k*pi/4)) for k in range(8)],[tuple(range(8))],glass or 'smoke')


def duomo_santa_maria(q):
    """u runs from the apse to the front. The side with the lancets looks up the river."""
    for i in range(20):
        m = 'Tufo' if i%3 else 'Cotto chiaro'
        q.block(.1,0,-.05+.1*i*1.55,9.8,4.2,.155,m)
    for i in range(6):
        q.block(.1,0,3.+.155*i+.05,9.6,2.,.155,'Tufo' if i%2 else 'Cotto chiaro')
    for s in (-1,1):
        q.add([(-4.9,s*.98,3.42),(5.05,s*.98,3.42),(5.05,s*2.26,2.98),(-4.9,s*2.26,2.98),(-4.9,s*.98,3.36),(5.05,s*.98,3.36),(5.05,s*2.26,2.92),(-4.9,s*2.26,2.92)],
              ((0,3,2,1),(4,5,6,7),(0,4,7,3),(3,7,6,2),(2,6,5,1)) if s < 0 else ((1,2,3,0),(7,6,5,4),(3,7,4,0),(2,6,7,3),(1,5,6,2)),'Coppo')
    tetto(Plot(q,.1,0,0),9.6,2.,3.92,.46,'Coppo antico','capanna',.14,'Tufo')
    f = q
    for i in range(8):
        u = -4.4+1.24*i
        f.block(u,-2.17,1.45,.2,.16,2.9,'Pietra')
        slab(f,[(u-.12,-2.3,2.86),(u+.12,-2.3,2.86),(u-.12,-2.1,2.98),(u+.12,-2.1,2.98)],'Pietra',.04)
        if i < 7:
            arch(f,u+.62,-2.112,.62,.5,1.84,.32,'Pietra',10)
            arch(f,u+.62,-2.124,.68,.36,1.68,.26,caso.choice(('cool','smoke','honey','cool')),10)
            f.block(u+.62,-2.14,1.4,.03,.03,1.4,'Pietra')
            for k in range(6):
                f.block(u+.2+.17*k,-2.13,2.72,.07,.08,.15,'Pietra')
            monofora(f,u+.62,-1.,3.46,.17,.3,'Pietra')
    f.block(.1,-2.14,2.86,9.9,.12,.08,'Pietra')
    f.block(.1,-1.02,3.86,9.7,.1,.08,'Pietra')
    f.block(.1,-2.15,.1,9.9,.16,.3,'Pietra')
    # The apse: slender pilasters below a carved frieze.
    lathe(q,-4.8,0,[(-.2,1.38),(3.1,1.38)],'Tufo',28)
    lathe(q,-4.8,0,[(2.76,1.44),(2.98,1.44)],'Pietra',28)
    lathe(q,-4.8,0,[(3.08,1.54),(3.14,1.54),(3.62,.04)],'Coppo',28)
    for k in range(20):
        a = pi/2+pi*(k+.5)/20
        q.block(-4.8+1.4*cos(a),1.4*sin(a),1.4,.09,.09,2.7,'Pietra')
    for k in range(3):
        g = Plot(q,-4.8,0,0,-pi/2+(k-1)*.9)
        monofora(g,0,-1.4,1.3,.2,.8,'Pietra','amber')
    # The front, banded in white and red, with the two-storey porch of Nicolo.
    g = Plot(q,5.02,0,0,pi/2)
    for i in range(24):
        z, w = .14*i, 4.3 if i < 21 else 4.3-.5*(i-20)
        g.block(0,-.02,z+.07,w,.2,.14,'Ammonitico' if i%2 else 'Rosso Verona' if i > 11 else 'Tufo')
    for i in range(9):
        g.block(0,-.02,3.36+.14*i+.07,2.2,.2,.14,'Ammonitico' if i%2 else 'Rosso Verona')
    polygon(g,[(-1.2,4.62),(1.2,4.62),(0.,5.28)],-.12,.2,'Ammonitico')
    for s in (-1,1):
        slab(g,[(min(0,s*1.28),-.2,4.6 if s < 0 else 5.34),(max(0,s*1.28),-.2,5.34 if s < 0 else 4.6),
                (min(0,s*1.28),.12,4.6 if s < 0 else 5.34),(max(0,s*1.28),.12,5.34 if s < 0 else 4.6)],'Pietra',.07)
        for u in (1.12,2.1):
            g.block(s*u,-.16,(4.6 if u < 2 else 3.2)/2,.16,.16,4.6 if u < 2 else 3.2,'Pietra')
            g.vertical(s*u,-.16,4.6 if u < 2 else 3.2,5.05 if u < 2 else 3.7,.08,'Ammonitico',.01,6)
        arch(g,s*1.6,-.13,.9,.42,1.7,.26,'Pietra',10)
        arch(g,s*1.6,-.142,.96,.3,1.56,.2,'cool',10)
        for z in (0.,1.66):
            for u,v in ((.42,-.86),(.42,-.2)):
                g.vertical(s*u,v,z+.02,z+1.02,.05,'Ammonitico',n=8)
                g.block(s*u,v,z+1.06,.15,.15,.09,'Pietra')
    archivolt(g,0,-.17,3.6,.5,.5,.13,.08,'Pietra',24,0.,2*pi)
    g.add([(.5*cos(k*pi/12),-.13,3.6+.5*sin(k*pi/12)) for k in range(24)],[tuple(range(24))],'amber')
    for k in range(12):
        a = k*pi/6
        g.tube((.1*cos(a),-.15,3.6+.1*sin(a)),(.5*cos(a),-.15,3.6+.5*sin(a)),.017,'Pietra',n=4)
    arch(g,0,-.135,0.,.62,1.1,.31,'Legno',12)
    g.block(0,-.52,1.22,1.06,.86,.12,'Ammonitico')
    archivolt(g,0,-.95,1.08,.36,.24,.1,.8,'Ammonitico',10)
    g.block(0,-.52,2.84,1.06,.86,.1,'Ammonitico')
    for s in (-1,1):
        slab(g,[(min(0,s*.62),-1.02,2.88 if s < 0 else 3.24),(max(0,s*.62),-1.02,3.24 if s < 0 else 2.88),
                (min(0,s*.62),-.1,2.88 if s < 0 else 3.24),(max(0,s*.62),-.1,3.24 if s < 0 else 2.88)],'Pietra',.05)
    polygon(g,[(-.54,2.88),(.54,2.88),(0,3.18)],-.95,.1,'Ammonitico')
    for i in range(3):
        g.block(0,-1.1-.2*i,-.03-.05*i,3.2+.3*i,.7,.1,'Pietra')


def campanile(q):
    """Tuff at the foot, Sanmicheli's white shaft, and the octagon of 1925 that never got its spire."""
    w = 1.66
    q.block(0,0,1.2,w+.1,w+.1,2.8,'Tufo')
    for z,h,e in ((2.6,.12,.24),(5.3,.14,.24),(7.22,.12,.34),(7.32,.1,.22)):
        q.block(0,0,z,w+e,w+e,h,'Pietra')
    q.block(0,0,3.96,w,w,2.62,'Ammonitico')
    q.block(0,0,6.28,w-.12,w-.12,1.84,'Ammonitico')
    for f,_,out in lati(q,w,w):
        for u in (-.72,-.26,.26,.72):
            f.block(u,out-.03,3.96,.13,.08,2.54,'Pietra')
        for s in (-1,1):
            for u in (.52,.74):
                f.vertical(s*u,out-.05,5.4,7.1,.055,'Ammonitico',n=8)
                f.block(s*u,out-.05,7.1,.15,.15,.08,'Pietra')
        for z,h in ((3.2,.5),(4.3,.5)):
            monofora(f,0,out,z,.18,h,'Pietra','reveal')
        arch(f,0,out+.045,5.56,.72,1.36,.36,'Pietra',12)
        arch(f,0,out+.03,5.62,.56,1.22,.28,'reveal',12)
        for u in (-.5,0.,.5):
            arch(f,u*1.04,out-.066,.4,.36,1.9,.18,'Pietra',8)
            arch(f,u*1.04,out-.078,.44,.28,1.8,.14,'Tufo',8)
        for i in range(9):
            f.vertical((i/8-.5)*(w+.1),out-.02,7.38,7.56,.022,'Pietra',n=5)
        f.block(0,out-.02,7.58,w+.16,.08,.05,'Pietra')
    for i in (-1,1):
        for j in (-1,1):
            q.block(i*(w/2-.02),j*(w/2-.02),7.5,.2,.2,.3,'Pietra')
            q.vertical(i*(w/2-.02),j*(w/2-.02),7.65,8.2,.075,'Ammonitico',.015,4)
    lathe(q,0,0,[(7.3,.7),(8.72,.7)],'Ammonitico',8,pi/8)
    lathe(q,0,0,[(8.7,.82),(8.8,.82),(8.86,.76),(8.98,.76)],'Pietra',8,pi/8)
    for k in range(8):
        f = Plot(q,0,0,0,k*pi/4)
        if f.point(0,1)[1] > f.point(0,0)[1]-.3:
            arch(f,0,-.7*cos(pi/8)-.012,7.62,.34,.9,.17,'Pietra',8)
            arch(f,0,-.7*cos(pi/8)-.024,7.64,.25,.82,.125,'reveal',8)
            f.block(-.27,-.7*cos(pi/8)-.0,8.1,.08,.08,1.1,'Pietra')


p = city_parts()
q = Plot(p,*duomo)
duomo_santa_maria(q)
campanile(Plot(q,.9,3.05,0))
p.draw('Duomo',0,0,0)
for u,v,w,l in ((0.,0.,12.6,4.8), (.9,3.05,2.4,2.2), (8.,.2,5.,5.4)):
    x, d, _ = q.point(u,v)
    plots.reserve(x,d,w,l,duomo[3],fixed=True)


def vescovado(q):
    """The bishops' palace: rounded battlements over a courtyard and the tower of 1172."""
    casa(q,0,0,0,5.8,1.9,3,0.,s=.6,wall='Intonaco giallo',roof='Coppo antico',trim='Pietra',shutter='Persiane brune',stacks=2,bays=8)
    casa(q,-2.1,-2.,0,1.7,2.4,2,0.,s=.6,wall='Intonaco crema',roof='Coppo',trim='Pietra',shutter='Persiane brune',stacks=1)
    for i in range(20):
        lathe(q,(i-9.5)*.3,-1.03,[(1.94,.1),(2.06,.1),(2.12,.06)],'Pietra',6)
    t = Plot(q,-3.5,.5,0)
    t.block(0,0,1.7,1.12,1.12,4.,'Tufo')
    for z in (1.3,2.5,3.66):
        t.block(0,0,z,1.2,1.2,.07,'Pietra')
    for f,span,out in lati(t,1.12,1.12):
        bifora(f,0,out,2.72,.5,.7,'Pietra','reveal')
        monofora(f,0,out,1.6,.2,.4,'Pietra')
        merli(f,-.58,.58,out-.02,3.7,.29,.26,.12,'Cotto chiaro',True)


p = city_parts()
vescovo = (.2,-28.6,0.,.62)
vescovado(Plot(p,*vescovo))
p.draw('Vescovado',0,0,0)
q = Plot(city_parts(),*vescovo)
for u,v,w,l in ((-.4,0.,8.2,2.6),(-2.1,-2.,2.4,3.)):
    x, d, _ = q.point(u,v)
    plots.reserve(x,d,w,l,vescovo[3],fixed=True)


def sant_anastasia(q):
    """The great brick church of the Dominicans by the river, with the tallest spire of the old town."""
    q.block(0,0,1.5,9.,3.7,3.2,'Cotto')
    q.block(-3.,0,1.6,1.7,5.,3.4,'Cotto')
    tetto(q,9.,3.7,3.1,.95,'Coppo','capanna',.12,'Cotto')
    tetto(Plot(q,-3.,0,0),1.7,5.,3.3,.42,'Coppo','fronte',.12,'Cotto')
    for i in range(7):
        q.block(-1.8+.98*i,-1.9,1.45,.2,.18,2.9,'Cotto')
        if i < 6:
            monofora(q,-1.31+.98*i,-1.85,1.1,.26,1.4,'Pietra')
    q.block(0,-1.88,2.98,9.,.12,.1,'Pietra')
    for y,r,h in ((0.,1.,2.9),(-1.3,.6,2.2),(1.3,.6,2.2)):
        lathe(q,-4.5,y,[(-.2,r),(h,r),(h,r+.08),(h+.08,r+.08),(h+.08+.5*r,.04)],'Cotto',14)
    t = Plot(q,-1.6,-2.62,0)
    t.block(0,0,3.,1.3,1.3,6.4,'Cotto')
    for z in (1.5,3.1,4.6,6.2):
        t.block(0,0,z,1.42,1.42,.08,'Pietra')
    for f,_,out in lati(t,1.3,1.3):
        for u in (-.58,.58):
            f.block(u,out-.02,3.1,.14,.06,6.1,'Cotto chiaro')
        for u in (-.3,0.,.3):
            monofora(f,u,out,4.84,.2,.96,'Pietra','reveal')
        merli(f,-.65,.65,out-.0,6.24,.32,.14,.1,'Pietra')
    lathe(t,0,0,[(6.2,.6),(7.,.56),(7.,.64),(7.08,.62),(8.9,.05)],'Cotto chiaro',8,pi/8)
    for i in (-1,1):
        for j in (-1,1):
            t.vertical(i*.52,j*.52,6.2,7.1,.11,'Cotto chiaro',.01,6)
    t.vertical(0,0,8.8,9.3,.02,'bronze',n=4)


p = city_parts()
anastasia = (20.9,-12.3,0.,-.85)
sant_anastasia(Plot(p,*anastasia))
p.draw('Sant’Anastasia',0,0,0)
q = Plot(city_parts(),*anastasia)
for u,v,w,l in ((-.4,0.,11.,5.2),(-1.6,-2.62,1.9,1.9)):
    x, d, _ = q.point(u,v)
    plots.reserve(x,d,w,l,anastasia[3],fixed=True)


group('18  •  Città vecchia')
griglia = .7
ex, ed = cos(griglia), sin(griglia)


def riva(x, d, margin):
    """True on the city side of the river, clear of the embankment."""
    return lato(destra,x,d) < -margin


# Gardens and streets that stay open: the bishops' garden, the way from the bridge and the square at the bridgehead.
for x,d,w,l,t in ((1.9,-19.6,5.8,5.4,.62), (5.9,-15.7,3.6,2.8,.75), (6.9,-11.7,3.6,2.2,1.1), (8.6,-10.6,4.4,2.2,-.785), (13.,-15.,12.,1.5,-.785)):
    plots.reserve(x,d,w,l,t,fixed=True)
p, ville = city_parts(), []
for i,(x,d,w,l,t,n) in enumerate(((-16.4,19.2,2.4,1.7,.3,2),(-20.2,15.,2.2,1.6,-.2,2),(-12.7,23.4,1.9,1.5,.35,2),(-20.4,22.4,2.6,1.8,.1,2),(-11.6,18.9,1.6,1.4,.5,2),
                                  (12.6,24.2,2.2,1.7,-.25,2),(15.6,25.6,2.4,1.7,-.1,3),(4.4,26.4,2.,1.5,.1,2),(-7.6,27.,2.1,1.6,.2,2),(-15.,28.,2.3,1.6,.2,2))):
    z = min(terra(x+a*w/2,d+b*l/2) for a in (-1,1) for b in (-1,1))
    casa(p,x,d,z,w,l,n,t,s=.5,wall=intonaci[(3*i+1)%len(intonaci)],roof=tegole[i%len(tegole)],detail=1,style='padiglione',stacks=2)
    plots.reserve(x,d,w+.5,l+.5,t,fixed=True)
    town.reserve(x,d,w+.8,l+.8,t)
    ville.append((x,d,w,l,t))
p.draw('Ville',0,0,0)
fila('Case • Via Ponte Pietra',31,[(10.2,-10.6),(18.,-18.4)],floors=(2,3,3),l=(2.2,2.6),shops=.7,terraces=.3,where=lambda x,d: riva(x,d,1.8))
fila('Case • Via Ponte Pietra B',32,[(16.6,-19.6),(8.2,-15.4)],floors=(1,2,2),l=(2.,2.3),w=(1.9,2.5),terraces=.4)
fila('Case • Lungofiume',33,[(-4.7,-28.6),(-5.6,-34.),(-6.1,-38.),(-6.7,-50.),(-6.95,-68.)],floors=(3,3,4,2),terraces=.4,where=lambda x,d: riva(x,d,1.2))
for i in range(-3,4):
    for j in range(-3,3):
        a, b = 3.+9.9*ex*i-8.3*ed*j, -44.4+9.9*ed*i+8.3*ex*j
        if -70. < b < -22. and abs(a) < 24.:
            c = [(a+u*4.3*ex-v*3.5*ed,b+u*4.3*ed+v*3.5*ex) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
            for k in range(4):
                fila(f'Case • isolato {i+3}{j+3}{k}',400+40*i+7*j+k,[c[k],c[(k+1)%4]],terraces=.26 if k < 2 else .1,shops=.3 if b > -50. else 0.,
                     floors=(2,3,3,4) if b < -36. else (2,2,3),where=lambda x,d: riva(x,d,1.7))
fila('Case • Bra Molinari',35,[(12.6,-8.6),(17.4,-8.4)],floors=(2,3),shops=.6,where=lambda x,d: riva(x,d,2.6))
# The left bank: the avenue up to Santo Stefano, the bridgehead, and Regaste Redentore below the theatre.
fila('Case • Lungadige San Giorgio',41,[(-17.8,-7.4),(-13.6,-1.6),(-11.4,2.6)],floors=(3,3,4),shops=.5)
fila('Case • Borgo Trento',42,[(-23.6,-7.),(-17.4,1.4),(-14.8,6.2)],floors=(2,3,3),detail=1)
fila('Case • Valdonega',43,[(-24.4,-.6),(-19.,5.4),(-14.6,9.4)],floors=(2,3),detail=1,gaps=.5)
fila('Case • Valdonega B',44,[(-24.4,6.),(-17.,11.2)],floors=(2,2,3),detail=1,gaps=.8,w=(1.8,2.4))
fila('Case • San Giorgio',45,[(-23.6,-20.),(-17.6,-19.6)],floors=(2,3,3))
fila('Case • Testa del ponte',46,[(-6.75,8.),(-5.,9.1)],floors=(3,4),w=(1.,1.05),l=(1.7,1.8),shops=1.)
fila('Case • Testa del ponte B',47,[(-3.5,9.5),(-.1,10.75)],floors=(3,3,2),w=(1.05,1.25),l=(1.4,1.6),shops=1.,step=.03)
fila('Case • Regaste Redentore',48,[(12.2,15.2),(18.,16.5),(31.,18.6)],floors=(3,3,4),w=(1.9,2.7),shops=.4)
fila('Case • Regaste Redentore B',49,[(12.2,19.4),(18.,20.4),(31.,22.6)],floors=(3,4),w=(2.,3.),detail=1)
fila('Case • Santo Stefano',50,[(-12.4,12.6),(-9.4,13.2)],floors=(2,3),detail=1,w=(1.6,2.2))


group('19  •  Colli')
quota = bd.City('Torricelle',77,near=16.,far=104.,top=.425,level=0.,turn=.3,shrink=.4,cell=(7.,5.2),storey=.52,pitch=.4,
                street=.34,haze=(.05,.5),paint=62.,start=12.5)
quota.ground = terra


def mura(name, points, h=.7, passo=.55, haze=.1, coda=True):
    """The city wall of Cangrande climbs over the hill, with open towers at its bends."""
    p = city_parts()
    for (a,b),(c,e) in zip(points,points[1:]):
        t, n = atan2(e-b,c-a), max(1,round(hypot(c-a,e-b)/passo))
        for i in range(n):
            (x,d), (y,g) = [(a+(c-a)*k/n,b+(e-b)*k/n) for k in (i,i+1)]
            q = Plot(p,(x+y)/2,(d+g)/2,min(terra(x,d),terra(y,g)),t)
            m = hypot(y-x,g-d)
            q.block(0,0,h/2-.3,m,.2,h+.6,'Mura')
            merli(q,-m/2,m/2,0,h,m/2,.17,.12,'Mura',coda)
    for x,d in points:
        q = Plot(p,x,d,terra(x,d),.2)
        q.block(0,0,.4,.86,.86,2.,'Mura')
        merli(q,-.43,.43,-.4,1.4,.29,.18,.1,'Mura',coda)
        merli(q,-.43,.43,.4,1.4,.29,.18,.1,'Mura',coda)
        quad(q,0,-.445,.7,.2,.3,'reveal')
    bd.put(p,name,0.,0.,0.,haze=haze)
    for (a,b),(c,e) in zip(points,points[1:]):
        for city in (town,quota):
            city.reserve((a+c)/2,(b+e)/2,hypot(c-a,e-b)+.8,1.2,atan2(e-b,c-a))


mura('Mura di San Felice',[(-8.6,24.),(-9.8,28.4),(-11.4,33.),(-13.2,38.)],haze=.12)
mura('Mura di San Giorgio',[(-15.4,41.),(-18.6,35.4),(-20.8,29.4),(-22.6,23.),(-24.4,16.6)],haze=.14)


def posto(u, top, d=30.):
    """The first ground beyond d that shows at u and top in the frame."""
    while d < 103.:
        x = u/town.lens.scale(d,terra(0.,d))
        if town.lens.see(x,d,terra(x,d))[1] <= top:
            break
        d += .2
    return x, d


def forte_san_felice():
    """The castle on the crown of the hill, a walled polygon with towers."""
    b = city_parts()
    plan = ((-1.9,-.9),(1.7,-1.1),(2.1,.9),(-1.6,1.1))
    for (x,y),(u,v) in zip(plan,plan[1:]+plan[:1]):
        q = Plot(b,(x+u)/2,(y+v)/2,0.,atan2(v-y,u-x))
        m = hypot(u-x,v-y)
        q.block(0,0,.3,m,.2,1.8,'Mura')
        merli(q,-m/2,m/2,0,1.2,.34,.18,.14,'Mura',True)
        lathe(b,x,y,[(-.6,.5),(1.5,.44),(1.5,.5),(1.62,.5)],'Mura',10)
    b.block(.3,.2,.9,1.3,.9,2.6,'Mura')
    tetto(Plot(b,.3,.2,0),1.3,.9,2.2,.3,'Coppo','padiglione',.08)
    return b


def santuario():
    """Our Lady of Lourdes, a round church on the round walls of an Austrian fort."""
    b = city_parts()
    lathe(b,0,0,[(-1.2,1.95),(.62,1.8),(.62,1.9),(.74,1.9)],'Tufo',28)
    lathe(b,0,0,[(.7,1.46),(1.92,1.46),(1.92,1.58),(2.04,1.58)],'Intonaco crema',28)
    lathe(b,0,0,[(2.04,1.5),(2.3,1.36),(2.62,1.),(2.8,.5),(2.84,.3)],'Rame',28)
    lathe(b,0,0,[(2.8,.3),(3.16,.27),(3.16,.34),(3.3,.05)],'Stucco',10)
    b.vertical(0,0,3.25,3.75,.025,'Ferro',n=4)
    b.block(0,0,3.6,.22,.03,.03,'Ferro')
    for k in range(-6,7):
        f = Plot(b,0,0,0,k*.22)
        arch(f,0,-1.475,.86,.2,.86,.1,'honey',6)
        f.block(.17,-1.47,1.3,.07,.08,1.2,'Stucco')
        if k%2 == 0:
            arch(f,0,-1.9,-.3,.26,.6,.13,'reveal',6)
    return b


x, d = -14.4,39.6
bd.put(forte_san_felice(),'Castel San Felice',x,d,terra(x,d),.12,haze=.14,flood=.25)
quota.reserve(x,d,6.2,4.4)
x, d = -19.6,47.
bd.put(santuario(),'Santuario di Lourdes',x,d,terra(x,d)+.15,0.,haze=.2,flood=.4,scale=.84)
quota.reserve(x,d,6.4,6.4)
# Austrian tower forts on the hills to the east.
for u,top,h in ((4.4,.4262,1.7),(10.2,.432,1.4)):
    x, d = posto(u,top,60.)
    b = city_parts()
    lathe(b,0,0,[(-.8,1.),(h,.94),(h,1.06),(h+.14,1.06),(h+.14,.9)],'Tufo',18)
    for k in range(-4,5):
        arch(Plot(b,0,0,0,k*.35),0,-.985,.7*h,.17,.26,.08,'reveal',5)
    bd.put(b,f'Torre massimiliana {u:.0f}',x,d,terra(x,d),haze=town.air(d))
    town.reserve(x,d,3.,3.)
    quota.reserve(x,d,3.,3.)


def in_organo():
    """Santa Maria in Organo: Sanmicheli's half-finished front and the brick tower with its little dome."""
    b = city_parts()
    b.block(0,1.6,1.05,2.6,5.4,2.5,'Cotto chiaro')
    tetto(Plot(b,0,1.6,0),2.6,5.4,2.3,.52,'Coppo','fronte',.1,'Cotto chiaro')
    b.block(0,-1.14,.8,2.8,.14,1.6,'Ammonitico')
    for i in (-1,0,1):
        arch(b,i*.86,-1.23,0.,.52,1.2,.26,'reveal',8)
    q = Plot(b,1.9,2.6,0)
    q.block(0,0,2.6,1.1,1.1,5.6,'Cotto')
    for z in (1.6,3.3,5.4):
        q.block(0,0,z,1.24,1.24,.09,'Pietra')
    for f,_,out in lati(q,1.1,1.1):
        bifora(f,0,out,4.1,.56,.96,'Pietra','reveal')
    lathe(q,0,0,[(5.4,.5),(6.2,.5),(6.2,.58),(6.28,.58)],'Cotto chiaro',8,pi/8)
    lathe(q,0,0,[(6.28,.54),(6.5,.46),(6.7,.3),(6.8,.1),(7.1,.02)],'Piombo',12)
    return b


def nazaro():
    """Santi Nazaro e Celso with its ribbed brick spire."""
    b = city_parts()
    b.block(0,1.6,1.1,2.8,5.6,2.6,'Tufo')
    tetto(Plot(b,0,1.6,0),2.8,5.6,2.4,.6,'Coppo','fronte',.1,'Tufo')
    archivolt(b,0,-1.24,1.9,.3,.3,.08,.05,'Pietra',14,0.,2*pi)
    arch(b,0,-1.22,0.,.6,1.1,.3,'Legno',8)
    q = Plot(b,-1.9,2.4,0)
    q.block(0,0,2.4,1.1,1.1,5.2,'Cotto')
    for z in (3.6,5.):
        q.block(0,0,z,1.24,1.24,.09,'Pietra')
    for f,_,out in lati(q,1.1,1.1):
        bifora(f,0,out,3.8,.56,.9,'Pietra','reveal')
        f.vertical(-.5,out+.06,5.,5.5,.1,'Pietra',.01,4)
        f.vertical(.5,out+.06,5.,5.5,.1,'Pietra',.01,4)
    lathe(q,0,0,[(5.,.56),(7.1,.03)],'Cotto chiaro',8,pi/8)
    return b


for b,name,u,top,turn,k in ((in_organo(),'Santa Maria in Organo',10.9,.462,-.35,.9), (nazaro(),'Santi Nazaro e Celso',18.9,.45,-.2,.84)):
    x, d = posto(u,top,24.)
    bd.put(b,name,x,d,terra(x,d),turn,haze=.6*town.air(d),flood=.35,scale=k)
    town.reserve(x-.6,d+1.4,6.,7.,turn)
for u,top,h,options in ((21.6,.441,5.6,dict(wall='Cotto chiaro',head='dome')), (15.2,.438,4.6,dict(wall='Cotto chiaro'))):
    town.put(bd.church(h,1,trim='Stucco',roof='Coppo',cap='Coppo',**options),*posto(u,top),-.3,flood=.3)


def quartieri(x, d):
    if rilievo(x,d) > .75:
        k = (x*3.1+d*2.3)%7
        return 'villas' if k < 2.2 else 'copse' if k < 5. else 'field'
    return 'old' if d < 44 else 'quarter' if (x*5+d)%7 > 1.6 else 'villas'


tinte = dict(walls=('f6e4c4','efcf98','e6ac86','d9c7ac','f8efdf','cd8a68','e9c39a'),roofs=('b8744a','a9653f','c58a5a','96593f','b07048'),
             old=('gable','gable','hip'),roof=('hip','gable'),rise=.17,lamps=0,pines=.14)
alto = lambda x,d: rilievo(x,d) > .62
quota.fill(quartieri,floors=(2,2,3),lit=.3,cypress=.36,drape=True,paving='8f9462',lawn='7f8f50',crops=('8c9557','9aa066','78894a','a59d62'),
           where=lambda x,d: (d > 26.+.1*abs(x) or (x < -24. and d > 13.)) and alto(x,d) and lato(sinistra,x,d) > 3.4,**tinte)
town.fill(quartieri,floors=(2,3,3,4),parks=.05,squares=.02,lit=.34,cypress=.3,
          where=lambda x,d: (d > 26. or x > linea(((12.,15.),(16.,12.6),(28.,13.2)),d)) and not alto(x,d) and lato(sinistra,x,d) > 5.,**tinte)


group('20  •  Orizzonte')
# Monte Baldo stands behind the left shoulder. The snow is on the Carega group, at 19 degrees, which puts it behind the sanctuary.
bd.mountains('Colli Euganei',[(11,.05),(13.4,.3),(14.6,.62),(15.6,.34),(17.,.5),(18.1,.86),(19.2,.4),(20.4,.62),(21.6,.25),(24,.1)],d=205.,foot=.4235,haze=.52,
             rugged=.4,seed=6)
bd.mountains('Piccole Dolomiti',[(-24,2.9),(-21.4,3.9),(-19.6,3.4),(-17.6,4.5),(-16.2,3.9),(-14.4,4.8),(-13.,4.),(-11.4,4.4),(-9.8,3.2),
                                 (-8.,2.3),(-5.6,1.7),(-2,1.2),(3.5,.9),(11,.6),(24,.3)],d=190.,foot=.424,haze=.31,snow=2.5)
bd.mountains('Lessini',[(-24,1.9),(-18,2.3),(-12,2.4),(-8.6,3.),(-5.,3.3),(-1.4,3.),(2.4,3.2),(5.6,2.5),(9,1.7),(13,1.),(17,.5),(24,.2)],d=160.,foot=.4245,haze=.32,
             rugged=.45,seed=4)
bd.hills('Colline orientali',[(-24,.9),(-10,1.1),(0,1.),(6,.95),(10,.72),(14,.42),(18,.2),(24,.1)],d=128.,foot=.425,haze=.24,seed=9,lights=60)
town.stats()
quota.stats()


group('21  •  Giardini e rive')


def accanto(line, off, start, stop, step):
    """Points beside a bank at even distances, with the bearing of the way. off counts away from the water."""
    run, out, at = 0., [], start
    for (a,b),(c,e) in zip(line,line[1:]):
        m = hypot(c-a,e-b)
        while run+m >= at and at <= stop:
            t, s = (at-run)/m, 1 if line is sinistra else -1
            out.append((a+(c-a)*t-s*(e-b)/m*off,b+(e-b)*t+s*(c-a)/m*off,atan2(e-b,c-a)))
            at += step
        run += m
    return out


p = city_parts()
orto = Plot(p,1.9,-19.6,0.,.62)
orto.block(0,0,.01,5.4,5.,.08,'Ghiaia')
for i in (-1,1):
    for j in (-1,1):
        o = Plot(orto,i*1.32,j*1.22,.05)
        o.block(0,0,.02,1.9,1.7,.05,'Erba')
        for w,l in ((1.9,1.7),(1.1,.9)):
            for s in (-1,1):
                o.block(0,s*l/2,.12,w+.1,.1,.2,'Siepe')
                o.block(s*w/2,0,.12,.1,l-.1,.2,'Siepe')
        lathe(o,0,0,[(.04,.24),(.2,.24),(.34,.18),(.44,.04)],'Siepe',10)
lathe(orto,0,0,[(0,.62),(.22,.62),(.22,.54),(.14,.54)],'Pietra',18)
lathe(orto,0,0,[(.1,.08),(.42,.05),(.44,.26),(.5,.28)],'Pietra',12)
orto.add([(.54*cos(k*pi/9),.54*sin(k*pi/9),.19) for k in range(18)],[tuple(range(18))],'cool')
for s in (-1,1):
    orto.block(0,s*2.56,.2,5.5,.12,.4,'Pietra')
    orto.block(s*2.7,0,.2,.12,5.,.4,'Pietra')
for i in range(6):
    for s in (-1,1):
        orto.vertical(-2.2+.88*i,s*2.36,.05,.22,.08,'Cotto chiaro',.11,8)
prato = Plot(p,5.9,-15.7,0.,.75)
prato.block(0,0,.02,3.,2.2,.08,'Erba')
for s in (-1,1):
    prato.block(0,s*1.15,.05,3.2,.1,.16,'Pietra')
    prato.block(s*1.55,0,.05,.1,2.2,.16,'Pietra')
    for u in (-.9,.4):
        prato.block(u,s*1.44,.13,.5,.16,.03,'Legno')
        prato.block(u,s*1.52,.23,.5,.02,.12,'Legno')
# The restaurant terrace beside the gate tower.
piazza = Plot(p,6.9,-11.7,0.,1.1)
piazza.block(0,0,.03,3.4,1.5,.1,'Legno')
for s in (-1,1):
    for i in range(12):
        piazza.block(-1.65+.3*i,s*.74,.24,.03,.03,.36,'Ferro')
    piazza.block(0,s*.74,.42,3.4,.035,.03,'Ferro')
for s in (-1,1):
    for i in range(3):
        piazza.vertical(-1.65+1.65*i,s*.74,.08,1.02,.018,'Ferro',n=5)
    for i in range(15):
        t = i/14
        lathe(piazza,-1.65+3.3*t,s*.74,[(.93-.14*abs(sin(2*pi*t)),.012),(.96-.14*abs(sin(2*pi*t)),.032),(.99-.14*abs(sin(2*pi*t)),.012)],'Globo',5)
ombrelloni = [(piazza.point(-1.2+.8*i,-.3+.6*(i%2)),.4) for i in range(4)]
ombrelloni += [((x,d,terra(x,d)),.38) for x,d in ((-8.6,5.3),(-7.7,5.6),(-6.6,6.1),(9.4,-9.4),(10.2,-10.),(11.3,-10.9),(12.4,-12.),(-13.6,-4.8),(-12.9,-3.1),
                                                  (17.6,-36.4),(18.4,-35.4),(16.8,-37.6))]
for i,((x,d,z),r) in enumerate(ombrelloni):
    q = Plot(p,x,d,z+.05)
    q.vertical(0,0,0,.6,.014,'Legno',n=5)
    lathe(q,0,0,[(.49,.8*r),(.52,.78*r),(.64,.03)],'Tela' if i%5 else 'Tela rossa',8,pi/8)
    lathe(q,0,0,[(.24,.14),(.26,.14)],'Stucco',8)
    q.vertical(0,0,0,.24,.02,'Ferro',n=4)
    for k in range(3):
        a = k*2.1+i
        q.block(.24*cos(a),.24*sin(a),.13,.1,.1,.02,'Legno')
        q.block(.29*cos(a),.29*sin(a),.2,.03,.1,.16,'Legno')
# Olive terraces and vines on the slopes beside the castle.
def muretto(points, h=.2):
    for (a,b),(c,e) in zip(points,points[1:]):
        t = atan2(e-b,c-a)
        q = Plot(p,(a+c)/2,(b+e)/2,min(terra(a,b),terra(c,e)),t)
        q.block(0,0,h/2-.06,hypot(c-a,e-b)+.03,.13,h+.12,'Muraglione')


ulivi, viti = [], []
for i,(d,a,b) in enumerate(((13.4,-24.,-15.4),(15.6,-23.,-14.2),(17.9,-24.,-13.4),(20.4,-22.,-12.6),(23.,-21.4,-11.4),(25.6,-20.,-11.6))):
    def poggio(x):
        return x, d+.5*sin(.42*x+i)+.02*(x+17.)**2
    n = round((b-a)/.62)
    muretto([poggio(a+(b-a)*k/n) for k in range(n+1)])
    for k in range(n):
        x, e = poggio(a+(b-a)*(k+.5)/n)
        if i%3 == 1:
            viti.extend((x,e+.55+.42*j) for j in range(3))
        elif (k+i)%3:
            ulivi.append((x+.2*sin(5.*k),e+.7+.75*(k%2),.85+.3*((k*7+i*3)%5)/5))
p.draw('Giardini',0,0,0)


group('22  •  Alberi')
crowns = Batch([foliage('Foglia '+h,h) for h in
                ('2f4a2b','42642f','587d38','77963f','97aa4d','24382b','33502f','3d5a3a','8f9c77','6f8260','566a4c','b2bb95')])
twigs, bosco = city_parts(), Random(45)
tiglio, cipresso, pino, ulivo, oleandro = (0,1,2,3,4), (5,6,7,6), (6,1,2), (10,9,8,11), (0,1,2,3)


def ciuffo(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+bosco.uniform(-.4,.4), bosco.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*bosco.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],bosco.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,bosco.uniform(.35,1.05))
            e = q+(out*.3+side*bosco.choice((-.42,.42))+up*bosco.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*bosco.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],bosco.choice(shade[1:] if u > -.1 else shade[:2]))


def albero(x, d, z, h, spread=1., shade=tiglio, sprigs=16, n=8):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.42*h),.027*h,'Bark',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosco.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,3)
        k = h*bosco.uniform(.16,.2)*(18/sprigs)**.36
        ciuffo(xyz(*c),k*spread,k,shade,n)
    span.finish()


def pino_domestico(x, d, z, h):
    """An umbrella pine with a bare trunk under a flat crown."""
    span = TreeSpan(x,d,z,crowns,twigs)
    top = z+.72*h
    twigs.tube((x,d,z-.1),(x+.04*h,d,top),.026*h,'Bark',.016*h,6)
    for j in range(13):
        a, w = 2.4*j, .4*h*sqrt((j+.5)/13)
        c = x+.04*h+w*cos(a), d+w*sin(a), z+h*(.92-.12*(w/(.4*h))**2)
        twigs.tube((x+.04*h,d,top-.06*h),c,.011*h,'Bark',.004*h,4)
        ciuffo(xyz(*c),.16*h,.075*h,pino,9)
    span.finish()


def cipresso_(x, d, z, h, n=26):
    """A dense spindle of upright sprays round a dark core."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.2*h),.022*h,'Bark',n=4)
    rows = [[xyz(x+.95*r*h*cos(k*pi/3),d+.95*r*h*sin(k*pi/3),z+t*h) for k in range(6)] for t,r in ((.05,.03),(.18,.062),(.45,.068),(.75,.044),(.97,.004))]
    for a,b in zip(rows,rows[1:]):
        for k in range(6):
            crowns.face([a[k],a[(k+1)%6],b[(k+1)%6],b[k]],5+k%2)
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = h*.066*min(1.,4*(t+.05))*(1.04-t)**.45
        ciuffo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.05+.88*t)),h*.05*(1.2-.7*t),h*.1,cipresso,7)
    span.finish()


def raccogli():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .3


def suolo(points, kind, h, spread=0.):
    for x,d in points:
        kind(x,d,terra(x,d),h*bosco.uniform(1-spread,1+spread))


# Beside the stairs, round the castle and over the theatre.
for (a,b),(c,e) in zip(giri[1:],giri[2:]):
    for t in (.12,.88):
        x, d = a+(c-a)*t, b+(e-b)*t+(.5 if t > .5 else .55)
        cipresso_(x,d,terra(x,d),bosco.uniform(1.05,1.6),22)
suolo(((-5.6,12.4),(-5.9,14.6),(-1.2,13.8),(-1.1,16.),(-6.3,16.4),(-.4,17.4)),cipresso_,1.7,.16)
raccogli()
suolo(((-8.3,18.9),(-8.5,21.6),(3.1,19.3),(3.,21.),(3.2,22.6),(5.7,21.5),(6.1,22.),(1.2,17.1)),cipresso_,2.1,.14)
suolo(((-7.9,18.6),(-7.1,18.55),(1.3,18.7),(-.2,15.4),(.4,13.2),(.1,17.1)),cipresso_,1.3,.1)
suolo(((3.6,24.2),(4.6,25.4),(5.9,25.9),(7.6,25.6),(9.4,25.2),(11.2,24.2),(12.2,22.4)),cipresso_,2.3,.16)
raccogli()
suolo(((2.4,24.8),(5.2,24.4),(12.6,21.),(-10.6,22.2)),pino_domestico,2.,.12)
suolo(((11.4,18.4),(10.9,20.6),(12.4,19.),(-10.9,15.2),(-12.2,17.2),(-10.,17.4),(-6.6,13.4),(-7.4,14.8),(-9.4,12.6)),albero,1.25,.2)
raccogli()
for i,(x,d,w,l,t) in enumerate(ville):
    q = Plot(city_parts(),x,d,0.,t)
    suolo([q.point(u,v)[:2] for u,v in ((-w/2-.5,-.2),(w/2+.5,.2),(.3*w,l/2+.6))[:2+i%2]],cipresso_,1.75,.2)
for x,d,h in ulivi:
    if plots.fits(x,d,.6,.6):
        albero(x,d,terra(x,d),h,1.25,ulivo,9,6)
raccogli()
for x,d in viti:
    if plots.fits(x,d,.3,.3):
        for k in range(3):
            ciuffo(xyz(x+.27*(k-1),d,terra(x,d)+.17),.17,.15,(1,2,3,4),4)
crowns.flush('Crown clusters • viti')
# Limes along both banks.
for x,d,t in accanto(sinistra,1.2,38.,92.,2.35):
    if plots.fits(x,d,.5,.5) and hypot(x+5.7,d-5.7) > 2.6 and abs(x) < town.lens.reach(d)+1.:
        albero(x,d,terra(x,d),bosco.uniform(1.55,1.85)+.03*max(0.,-d-8.),1.08,tiglio,17)
raccogli()
for x,d,t in accanto(destra,1.3,80.4,93.,1.9):
    albero(x,d,0.,bosco.uniform(1.15,1.4),1.05,tiglio,15)
for x,d,h in ((14.4,-6.4,1.4),(17.2,-6.,1.5),(19.8,-5.4,1.4),(-19.2,-15.6,1.7),(-20.2,-12.4,1.6),(-19.4,-9.4,1.5),(-20.4,-16.8,1.8),(-16.4,-19.4,1.5)):
    albero(x,d,terra(x,d),h,1.1)
raccogli()
for u,v,h in ((-2.45,2.1,1.35),(-2.45,-2.1,1.6),(2.45,-2.1,1.5)):
    x, d, _ = orto.point(u,v)
    cipresso_(x,d,0.,h,20)
for u,v in ((-1.,-.4),(.1,.5),(1.1,-.3)):
    x, d, _ = prato.point(u,v)
    albero(x,d,0.,.95,1.2,tiglio,13)
# Courtyards.
posti = 0
for k in range(900):
    x, d = bosco.uniform(-5.,19.), bosco.uniform(-62.,-24.)
    if posti < 26 and riva(x,d,2.4) and abs(x) < town.lens.reach(d) and plots.fits(x,d,1.25,1.25):
        plots.reserve(x,d,1.2,1.2,0.,fixed=True)
        posti += 1
        h = bosco.uniform(1.5,2.3)
        (cipresso_ if posti%4 == 1 else pino_domestico if posti%7 == 2 else albero)(x,d,0.,h*1.25 if posti%4 == 1 else h)
raccogli()
# Ivy hangs over the embankments and the terraces.
for line,start,stop,n in ((sinistra,36.,126.,80),(destra,24.,98.,44)):
    for k in range(n):
        x, d, t = accanto(line,-.06,bosco.uniform(start,stop),999.,1e3)[0]
        ciuffo(xyz(x,d,bosco.uniform(.1,.45)),bosco.uniform(.2,.36),bosco.uniform(.16,.34),oleandro,5)
crowns.flush('Crown clusters • edera')


group('23  •  Balconi fioriti')
fiori = Batch([foliage('Geranio '+h,h) for h in ('4a6b35','6b8a45','d2382f','e35d6a','f2ece0','c9268c')])
for (x,d,z),q,w in fioriere:
    tone, turn = bosco.choice((2,2,3,3,4,5)), q.turn
    for i in range(round(24*w)+4):
        a = (bosco.random()-.5)*w
        c = xyz(x+a*cos(turn)+bosco.uniform(-.03,.03),d+a*sin(turn)+bosco.uniform(-.03,.02),z+bosco.uniform(-.06,.05))
        e = c+xyz(bosco.uniform(-.05,.05),bosco.uniform(-.05,.01),bosco.uniform(-.07,.06))
        side = (e-c).cross(up).normalized()*.022
        fiori.face([c,c.lerp(e,.5)-side,e,c.lerp(e,.5)+side],tone if i%5 > 1 else i%2)
fiori.flush('Balconi • geraniums')


group('24  •  Fiume')
surface('Schiuma','eef4ec',.7)
surface('Gomma rossa','c8402f',.45)
surface('Gomma gialla','e8b13a',.45)
p = city_parts()


def gommone(x, d, turn, tone, seed):
    """A raft on its way down to the bridge, with a guide in the stern."""
    r, q = Random(seed), Plot(p,x,d,adige+.04,turn)
    plan = [(.62*cos(a)+.12*copysign(min(1.,abs(cos(a))*1.6),cos(a)),.27*sin(a)) for a in (k*pi/8 for k in range(16))]
    for (a,b),(c,e) in zip(plan,plan[1:]+plan[:1]):
        q.tube((a,b,.07),(c,e,.07),.085,tone,n=6)
    q.add([(u*.9,v*.9,.05) for u,v in plan],[tuple(range(16))],'Ferro')
    for u in (-.22,.22):
        q.tube((u,-.24,.1),(u,.24,.1),.06,tone,n=6)
    for i,(u,v) in enumerate(((-.62,0.),(-.3,-.22),(-.3,.22),(.02,-.22),(.02,.22),(.34,-.2),(.34,.2))):
        q.vertical(u,v,.1,.3,.055,('Tela rossa','Gomma gialla','cool')[i%3 if i else 2],.045,6)
        q.vertical(u,v,.3,.4,.036,'c1845a',.04,6)
        q.vertical(u,v,.37,.43,.046,('Gomma gialla','Tela rossa','Stucco')[r.randrange(3)],.02,6)
        s = 1 if v > 0 else -1
        q.tube((u+.04,v+s*.02,.27),(u+.16,v+s*.26,.04),.011,'Legno',n=4)
        q.block(u+.165,v+s*.27,.02,.05,.03,.11,'Gomma gialla')
    for s in (-1,1):
        q.face([(.3,s*.33,.01),(-.7,s*.36,.01),(-1.5,s*.52,.01),(-.6,s*.42,.01)][::s],'Schiuma')


for q in ((-6.4,-14.6,1.15,'Gomma rossa',1),(-9.4,-22.4,1.35,'Gomma gialla',2),(-3.2,-5.4,.8,'Gomma rossa',4),(-11.4,-33.,1.5,'Gomma rossa',3)):
    gommone(*q)
# White water below the piers, birds in the slack of the bend.
for u in piloni:
    for s in (-1,1):
        via.face([(u+s*.03,-1.42,adige+.05),(u+s*.1,-1.36,adige+.05),(u+s*.52,-.5,adige+.05),(u+s*.4,-.6,adige+.05)][::-s],'Schiuma')
    for k in range(5):
        v, w = 1.15+.34*k, .05+.02*(k%3)
        o = .14*sin(4.7*k+3.*u)
        via.face([(u+o-w,v,adige+.05),(u+o+w,v+.1,adige+.05),(u+1.3*o+.6*w,v+.62,adige+.05),(u+1.3*o-w,v+.5,adige+.05)],'Schiuma')
for i,(x,d) in enumerate(((-12.6,-13.),(-12.2,-14.1),(-13.2,-14.6),(-4.6,-23.4),(-5.,-24.6),(10.4,1.6),(11.6,2.2),(12.4,1.4),(-8.6,-40.),(-9.4,-41.2))):
    q = Plot(p,x,d,adige+.03,1.9*i)
    lathe(q,0,0,[(-.02,.05),(.05,.09),(.1,.05),(.12,.01)],'Stucco' if i%3 else 'Legno',8,stretch=.6)
    q.tube((.07,0,.08),(.11,0,.2),.018,'Stucco' if i%3 else 'Siepe',n=5)
    q.block(.13,0,.21,.06,.025,.03,'Gomma gialla')
for x,d,z,t in ((-9.,-9.,1.8,.4),(-7.8,-7.6,2.2,.7),(-6.4,-9.8,1.6,.2),(-10.6,-15.,2.6,.9),(-3.2,-13.4,2.5,.3),(-8.,-18.6,1.5,-.4)):
    q = Plot(p,x,d,z,t)
    for s in (-1,1):
        q.face([(-.05,0,0),(.05,0,0),(.03,s*.16,.07),(-.04,s*.16,.07)][::s],'Stucco')
        q.face([(-.04,s*.16,.07),(.03,s*.16,.07),(-.05,s*.32,.03)][::s],'Muraglione')
    q.tube((-.12,0,-.01),(.13,0,.01),.022,'Stucco',.012,5)
p.draw('Adige • gommoni',0,0,0)


group('25  •  Gente')
panni = ('b8473d','e9dcc4','35506e','d9a441','6f8f6a','f2efe8','8d5a78','4a4f57','c77f5b')
gente = Random(59)
passanti = [(*via.point(u,gente.uniform(-.36,.36))[:2],piano(u),n) for u,n in
            ((.6,3),(1.7,2),(2.9,2),(4.2,3),(5.3,1),(6.3,2),(7.6,4),(8.9,2),(10.1,2),(11.4,3),(12.6,2),(13.8,1),(15.1,3),(16.3,2))]
for x,d,t in accanto(sinistra,.62,56.,120.,2.4):
    passanti.append((x,d,terra(x,d),gente.choice((1,2,2,3))))
for x,d,n in ((-8.5,4.2,3),(-7.9,4.7,2),(-5.4,7.1,4),(-3.6,8.6,2),(-8.4,5.,3),(-2.2,9.1,2),(-17.1,-17.1,3),(-17.6,-18.4,2),(-16.3,-16.6,2),
              (7.9,-9.,3),(9.2,-10.6,2),(10.6,-12.2,3),(12.4,-13.8,2),(14.2,-15.6,3),(15.8,-17.2,2),(7.4,-9.6,2),(5.2,-13.4,2),(8.2,-13.4,3),(3.4,-16.6,2),
              (15.6,-36.,4),(16.6,-34.4,2),(17.4,-37.,3),(15.2,-38.4,2),(18.2,-33.8,2),(11.6,-6.4,2),(15.4,-5.,3),(18.6,-4.,2)):
    passanti.append((x,d,max(terra(x,d),0.),n))
for u,v in ((-1.6,1.),(1.4,-.2),(.2,-1.6),(-.1,1.7),(-2.2,-.1)):
    x, d, _ = orto.point(u,v)
    passanti.append((x,d,.06,2))
q = Plot(city_parts(),*castello)
for u,n in ((-4.4,2),(-3.2,3),(-1.5,2),(.6,4),(2.2,2),(3.6,3)):
    x, d, z = q.point(u,-2.7+.3*sin(u))
    passanti.append((x,d,z,n))
strollers('Gente • passeggiata',61,passanti,panni,.33)
q, seduti = Plot(city_parts(),*teatro), []
for k in range(22):
    i, a = gente.randrange(1,9), pi*gente.uniform(.1,.9)
    seduti.append((*q.point((1.81+.212*i)*cos(a),(1.81+.212*i)*sin(a))[:2],teatro[2]+.1*(i+1),1))
strollers('Gente • teatro',62,seduti,panni,.27)
for i,(s,off,tone) in enumerate(((61.,2.05,'cream'),(66.6,2.05,'b8473d'),(71.2,2.05,'35506e'),(104.5,1.7,'e9dcc4'),(110.,1.7,'8b9590'))):
    x, d, t = accanto(sinistra,off,s,999.,1e3)[0]
    saloon(f'Macchina {i+1}',x,d,terra(x,d)+.01,.84,t+(pi if i%2 else 0.),tone,taxi=i==1)


group('26  •  Luci')
def lampione(x, d, z, h=1., power=7., style='classic', rot=0.):
    city_lamp(x,d,z,h,style,power=power,rot=rot)


for i,(x,d,t) in enumerate(accanto(sinistra,.75,43.,87.,4.1)):
    lampione(x,d,terra(x,d),1.25,10. if i > 1 else 0.,'double' if i%3 == 2 else 'classic',t)
for i,(x,d,t) in enumerate(accanto(sinistra,.7,92.,124.,4.2)):
    lampione(x,d,terra(x,d),1.1,9. if i < 6 else 0.)
for i,(x,d,t) in enumerate(accanto(destra,.8,79.4,94.,3.6)):
    lampione(x,d,0.,1.1,8. if i < 3 else 0.)
for x,d,h,w in ((-5.2,7.5,1.2,9.),(-7.6,5.,1.2,9.),(3.,-15.6,1.,7.),(8.8,-9.1,1.05,8.),(11.8,-13.,1.05,8.),(14.8,-16.2,1.05,8.),(16.6,-35.6,1.4,13.),(18.4,-37.6,1.2,0.),
                (-17.8,-16.6,1.2,9.)):
    lampione(x,d,max(terra(x,d),0.),h,w,'double' if h > 1.3 else 'classic')
for i,(x,d) in enumerate(giri[1:-1]):
    lampione(x+(.42 if i%2 else -.42),d+.1,terra(x,d),.8,5. if i%2 == 0 else 0.)
# Lanterns in the narrow streets between the blocks.
for i in range(-3,3):
    for j in range(-3,3):
        x, d = 3.+9.9*ex*(i+.5)-8.3*ed*(j+.5), -44.4+9.9*ed*(i+.5)+8.3*ex*(j+.5)
        if -62. < d < -24. and riva(x,d,1.6) and abs(x) < town.lens.reach(d)-.5 and plots.fits(x,d,.3,.3):
            lampione(x,d,0.,1.3,15.)


def proiettore(name, x, d, z, at, power, size=.3, tint='ffca86'):
    lamp(name,xyz(x,d,z),power,size,tint,xyz(*at))


def illumina(name, q, spots):
    """Floodlights in the frame of a building: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        proiettore(name+' • proiettore',*q.point(*a),q.point(*b),power)


illumina('Ponte',via,[((u,-2.7,-1.2),(u+.1,-.7,-.3),w) for u,w in ((1.8,34.),(5.2,34.),(8.7,40.),(12.2,40.),(15.6,34.))])
illumina('Torre',ingresso,[((-.2,-2.7,.9),(0.,-.8,2.9),58.),((2.7,.1,.9),(.8,0.,2.9),46.)])
illumina('Castello',Plot(city_parts(),*castello),[((u,-3.,.3),(u*1.02,-1.,1.4),46.) for u in (-4.2,-2.1,0.,2.1,4.2)])
illumina('Teatro',scena,[((-1.4,-.4,.4),(-1.6,3.6,.7),40.),((1.4,-.4,.4),(1.6,3.6,.7),40.),((.35,4.7,1.9),(.35,5.5,2.4),9.)])
illumina('San Girolamo',Plot(city_parts(),*convento),[((-.2,-1.7,.3),(-.2,-.6,.8),14.),((2.4,-1.8,.3),(2.4,-1.2,1.),10.)])
illumina('Santo Stefano',Plot(city_parts(),*stefano),[((0.,-4.6,.3),(0.,-2.5,1.3),24.),((-1.8,-1.,2.2),(-.5,1.,3.),20.)])
illumina('San Giorgio',Plot(city_parts(),*giorgio,.92),[((-1.,-5.4,.3),(-.6,-3.,1.9),36.),((1.,-5.4,.3),(.6,-3.,1.9),36.),((-1.2,-1.4,3.2),(-.3,.6,4.4),24.)])
q = Plot(city_parts(),*duomo)
illumina('Duomo',q,[((-3.,-4.4,.6),(-3.,-2.1,1.7),34.),((.4,-4.4,.6),(.4,-2.1,1.7),34.),((8.,-1.,.4),(5.1,-.6,2.6),44.),((8.,1.2,.4),(5.1,.7,2.8),44.)])
illumina('Campanile',Plot(q,.9,3.05,0),[((-.2,-1.9,4.2),(0.,-.7,6.2),46.),((2.3,-.4,3.4),(.8,0.,5.4),40.),((-1.6,-1.6,6.6),(-.4,-.4,8.2),24.)])
illumina('Vescovado',Plot(city_parts(),*vescovo),[((-3.4,-1.5,1.2),(-3.5,0.,2.8),14.)])
illumina('Sant’Anastasia',Plot(city_parts(),*anastasia),[((-2.,-5.,2.6),(-1.6,-3.3,5.2),64.),((1.1,-2.7,3.2),(-1.,-2.6,5.4),40.),((1.6,-4.4,1.6),(1.4,-1.9,2.),34.)])

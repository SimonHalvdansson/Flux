"""L'Hospitalet de Llobregat. Toyo Ito's two towers on the Plaça d'Europa, looking north-east along the Gran Via (bearing 46 degrees).

The evening sun stands on the left. Drawn nearer than they are: the oval square (33 m towards the viewer), the Gran Via (8 m to the right),
the Fira (20 degrees), Collserola (40 degrees) and Montjuïc (6 to 15 degrees).
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_material, city_paving, city_pantiles, city_parts
from civic import tricolour
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, lighting, material, mesh, moments, surface

pitch, target = 13., 4.6
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
skyline = .425


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Asfalt','69686e','524f56',.88,.012), ('Asfalt clar','817f83','69676c',.88,.012), ('Panot','c6bdb0','a59b8d',.86,.012), ('Panot clar','ddd4c5','beb4a3',.86,.01), ('Panot rosa','d3ab92','b58b74',.86,.012),
        ('Formigó','c6c1b6','9f998d',.86,.014), ('Formigó blanc','eeeae0','d2ccbe',.7,.008), ('Gespa','86a14b','5b7b37',.95,.02), ('Gespa seca','a4aa58','7d8c42',.95,.02),
        ('Terra','8a6242','5d3f2b',.95,.02), ('Sauló','dfc596','bf9f6c',.92,.012), ('Totxo','b45f40','8b422a',.86,.016), ('Totxo clar','ca8159','a45d3b',.86,.016), ('Totxo fosc','8f4a34','672f22',.86,.016),
        ('Estuc crema','eedab2','d2b98c',.84,.012), ('Estuc ocre','deb06c','bd8c4c',.84,.012), ('Estuc blanc','efe7d8','d3c8b4',.84,.012), ('Estuc rosa','dda586','bd8163',.84,.012), ('Estuc gris','c9c2b5','a59d8f',.84,.012),
        ('Terrat','bd6f4d','965236',.84,.014), ('Grava','b9b2a6','968f83',.92,.016), ('Escorça','84694e','55412f',.9,.03), ('Escorça clara','b3a58a','857660',.9,.03),
        ('Tronc','8d7253','5f4934',.92,.04), ('Fusta','a3714a','6d4429',.7,.01), ('Fira blanc','f2f0ea','dad7cf',.42,.004), ('Cautxú','d8683f','b84d2b',.9,.006), ('Pista','3f78a8','2f5f8c',.8,.004)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone in (
        ('Blanc','f7f3ea'), ('Vermell','c8372b'), ('Blau','2f69a8'), ('Blau clar','7db2d6'), ('Marí','27374f'), ('Verd','3c7d52'), ('Tendal','23603f'), ('Groc','f0c140'), ('Taronja','e67b2e'), ('Rosa','dd7f97'),
        ('Lila','9c8cc4'), ('Gris','b6b4ae'), ('Gris fosc','5f6166'), ('Beix','d9c8a6'), ('Pell','d9a07a'), ('Pell fosca','a56d49'), ('Cabell','392a22'), ('Cabell clar','a67f50'), ('Goma','29292d'),
        ('Persiana','6f8a6d'), ('Ombra','3a302a'), ('Negre','2b2b30')):
    surface(name,tone,.6)
city_paving(material('Panot clar'),.5,.25,radians(26.))
city_paving(material('Panot'),.26,.26,radians(7.))
city_pantiles('Teula','cd7a52','9b5034',rib=.11,course=.06)
city_pantiles('Teula vella','b96a4b','85452f',rib=.11,course=.06)
surface('Ferro','30353a',.42,.4)
surface('Ferro blanc','eceae2',.5,.1)
surface('Zinc','aeb2b4',.35,.5)
surface('Alumini','d6dadb',.32,.35)
surface('Alumini fosc','596169',.34,.4)
surface('Bronze','8c7355',.36,.5)
surface('Fira plata','cfd5d9',.3,.45,('b3bbc1',(1.6,1.6,1.6),.004))
surface('Placa solar','2a3a5a',.2,.35)
surface('Barana','a9c4c6',.16,.3)
surface('Fanal','ffd693',.32,glow=6.)
surface('Pilot','ff4030',.32,glow=3.)
surface('Balisa','ff3b2d',.32,glow=8.)
hours = 'dawn','day','evening','dusk','night'


def llum(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[hours.index(phase)],frame)


vidres, cortina, cambres = [], [], []
for names,name,rough,metal,scale,tones,panes in (
        (vidres,'Vidre',.24,.2,(6.,6.,2.),(.4,.02,.27,.95,1.05),
         (('5b7488','35485a','986549',.02), ('66747e','37404d','c78747',.05), ('4e6274','2d3445','ffc065',.6), ('4c4b4e','232329','ffbe73',1.6), ('5a4c43','2c2428','f0a258',1.), ('67605c','2d2b32','ffd291',2.1))),
        (cortina,'Cortina',.12,.42,(1.9,1.9,1.4),(.3,.0,.22,.95,1.1),
         (('6f97ad','557d95','9ec4dc',.05), ('86acbf','6a91a6','b4d2e0',.05), ('5c8299','466a82','8fb8d4',.04), ('9fc0ce','83a8b9','c4dce6',.06), ('7d9fae','5f8395','ffd9a2',.9), ('8b9da2','6b7f88','ffcf8e',1.5))),
        (cambres,'Cambra',.2,.25,(4.,4.,2.),(.4,.0,.26,.95,1.1),
         (('33303d','1c1a25','7a2a24',.05), ('454452','272633','8a3428',.05), ('292733','15141c','6a2420',.04), ('5d6474','3a3f4e','8a3428',.05), ('5e403a','33211f','ffb060',1.5), ('74564a','452f27','ffd096',2.3)))):
    for i,(tone,shade,tint,gain) in enumerate(panes):
        names.append(f'{name} {i}')
        surface(names[-1],tone,rough,metal,(shade,scale,.001))
        llum(names[-1],tint,gain,tones)
surface('Vermell Ito','dc2130',.36,.08,('c01824',(1.8,1.8,.8),.002))
surface('Vermell fosc','a3141f',.42,.05,('7f0e18',(1.8,1.8,.8),.002))
surface('Vermell nucli','d8202c',.4,.05,('b81722',(1.8,1.8,.8),.002))
llum('Vermell Ito','ff2a26',1.,(.05,.0,.02,.2,.27))
llum('Vermell fosc','ff241f',1.,(.05,.0,.02,.18,.24))
llum('Vermell nucli','ff2a26',1.,(.12,.0,.05,.46,.58))
surface('Lluerna','f2ead8',.3)
llum('Lluerna','ffd9a0',1.,(.5,.0,.35,1.7,2.))
surface('Metro','d23a34',.4)
llum('Metro','ff3a30',1.,(.4,.05,.3,1.6,1.9))
surface('Piscina','5fc4d2',.08,.1,('3da6bc',(3.,3.,3.),.004))
llum('Piscina','49d2e6',1.,(.05,.0,.02,.45,.6))

for family,tones in (
        ('Palmera',('2d4a33','3d6238','54752f','708c3a','8aa647','a9ba58','c3cf78')),
        ('Pi',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Alzina',('22382a','2e4a30','3d5d38','4f7142','64864e','7d9b5e','9bb277')),
        ('Plàtan',('33512c','456632','587c39','6f9144','88a653','a3bb62','bdcc78')),
        ('Xicranda',('57508a','6f63a8','877abf','9d8ed0','b4a5de','c8bce9','dacff0'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3344a','ee7f94','f6c2c4','f7efe0','f2b84a','e2572f','b8406f')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidre(rng, warm=False):
    return vidres[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


def oficina(rng):
    return cortina[rng.choice((0,0,0,1,1,1,2,2,3,3,4,5))]


# --- Plan ------------------------------------------------------------------------------------

def suau(points, step, closed=False):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    n, fine = len(points), []
    for i in range(n if closed else n-1):
        p = [points[(i+k)%n if closed else max(0,min(n-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[0 if closed else -1][:2]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while walked < l:
            t = walked/l
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= l
    return out if closed else out+[(*fine[-1],out[-1][2])]


def al_costat(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def lluny(line, x, d):
    """Distance from (x, d) to a line of points."""
    best = np.full(np.shape(x),1e9)
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((x-p[0])*u+(d-p[1])*v)/(u*u+v*v+1e-12),0.,1.)
        best = np.minimum(best,np.hypot(x-p[0]-t*u,d-p[1]-t*v))
    return best


def rodo(a, b, r=1.1):
    """The smaller of two distances, with a rounded corner."""
    h = np.maximum(r-np.abs(a-b),0.)/r
    return np.minimum(a,b)-h*h*r*.25


eix = suau([(-3.2,-70.),(-4.,-57.),(-5.6,-38.),(-7.1,-19.),(-8.5,0.),(-9.2,14.),(-9.1,27.),(-7.9,45.),(-5.1,70.),(-.1,106.)],.6)
via = [p for p in eix if p[1] < 14.2]
fossa, fons = 1.45, -1.15                      # half the width of the sunken road, and its level
centre, gir = (-7.1,-19.), radians(4.6)        # the oval of the square
across, along = 9.4, 13.6
anella, vorera = 1.3, .06                      # width of the road around it, height of the pavements
passeig, talus = 1.4, 3.1                      # the walk along its edge, and where the lower garden begins
terrassa, jardi = -.28, -.62                   # levels of the garden

joan_carles = suau([(.4,-14.8),(3.2,-13.2),(8.,-10.6),(14.,-7.6),(21.,-4.4),(30.,-.6),(46.,6.)],.6)
carrers = [(joan_carles,1.15),
           ([(-40.,12.4),(9.5,12.4)],1.05), ([(9.5,12.4),(9.7,4.),(10.4,-9.4)],.62),
           ([(-3.,-32.7),(6.,-31.6),(16.,-30.2),(40.,-26.6)],.72), ([(-2.,-43.4),(6.,-42.4),(16.,-41.),(40.,-37.4)],.72), ([(15.4,-30.4),(17.,-8.)],.6), ([(16.3,-30.4),(14.2,-46.),(12.8,-72.)],.6),
           ([(-8.6,-35.4),(-16.,-36.3),(-40.,-39.)],.72), ([(-8.,-48.6),(-16.,-49.4),(-40.,-52.)],.62), ([(-16.6,-36.),(-15.2,-72.)],.55), ([(-17.,-20.),(-40.,-20.6)],.62), ([(-13.6,-5.6),(-24.,-5.4),(-40.,-5.4)],.6)]


def desviament(x, d):
    """Metres to the right of the middle of the Gran Via."""
    return (x-np.interp(d,[p[1] for p in eix],[p[0] for p in eix]))*.996


def oval(x, d):
    """Metres outside the garden of the square, negative inside."""
    u, v = (x-centre[0])*cos(gir)+(d-centre[1])*sin(gir), (d-centre[1])*cos(gir)-(x-centre[0])*sin(gir)
    q = np.hypot(u/across,v/along)+1e-9
    return (q-1.)*q/np.maximum(1e-6,np.hypot(u/across**2,v/along**2))


def vora(phi, s=0.):
    """A point s metres outside the garden, phi degrees from its right end towards the far one."""
    a, b = cos(radians(phi)), sin(radians(phi))
    n = hypot(a/across,b/along)
    u, v = across*a+s*a/across/n, along*b+s*b/along/n
    return centre[0]+u*cos(gir)-v*sin(gir), centre[1]+u*sin(gir)+v*cos(gir)


def voral(x, d):
    """Metres from the nearest kerb, positive on the pavements outside the square."""
    g = desviament(x,d)
    out = rodo(oval(x,d)-anella,np.abs(g)-np.where(g > 0.,np.interp(d,(-9.,-4.),(3.,2.3)),3.))
    for line,half in carrers:
        out = rodo(out,lluny(line,x,d)-half)
    return out


def sol(x, d):
    """Height of the ground."""
    s = oval(x,d)
    if abs(desviament(x,d)) < fossa and not 0. < s < anella:
        return fons
    return (0. if voral(x,d) < 0. else vorera) if s > 0. else vorera if s > -passeig else terrassa if s > -talus else jardi


def zona(name, field, area, step, z, mat, kerb=None, drop=.1):
    """A floor wherever field(x, d) is positive, cut out along smooth curves, with an upright edge in another finish."""
    x0, d0, x1, d1 = area
    X, D = np.meshgrid(np.arange(x0,x1+step,step),np.arange(d0,d1+step,step),indexing='ij')
    S = field(X,D)
    points, faces, slots, index = [], [], [], {}
    def vertex(k, x, d, h=z):
        if k not in index:
            index[k] = len(points)
            points.append(tuple(xyz(float(x),float(d),h)))
        return index[k]
    on = S > 0.
    full = on[:-1,:-1]&on[1:,:-1]&on[1:,1:]&on[:-1,1:]
    some = on[:-1,:-1]|on[1:,:-1]|on[1:,1:]|on[:-1,1:]
    for i in range(full.shape[0]):
        j = 0
        while j < full.shape[1]:
            if full[i,j]:
                k = j
                while k+1 < full.shape[1] and full[i,k+1]:
                    k += 1
                faces.append(tuple(vertex(p,X[p],D[p]) for p in ((i,j),(i+1,j),(i+1,k+1),(i,k+1))))
                slots.append(0)
                j = k+1
                continue
            if some[i,j]:
                c = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                ring, out, back = [], None, None
                for k in range(4):
                    p, q = c[k], c[(k+1)%4]
                    a, b = S[p], S[q]
                    if a > 0.:
                        ring.append(vertex(p,X[p],D[p]))
                    if (a > 0.) != (b > 0.):
                        t = a/(a-b)
                        e = (min(p,q),max(p,q)), X[p]+t*(X[q]-X[p]), D[p]+t*(D[q]-D[p])
                        ring.append(vertex(*e))
                        out, back = (e,back) if a > 0. else (out,e)
                if len(ring) > 2:
                    faces.append(tuple(ring))
                    slots.append(0)
                if kerb and out and back:
                    faces.append((vertex(('k',*out[0]),*out[1:],z-drop),vertex(('k',*back[0]),*back[1:],z-drop),vertex(*back),vertex(*out)))
                    slots.append(1)
            j += 1
    return mesh(name,points,faces,[mat]+([kerb] if kerb else []),False,slots)


def franja(f, line, a, b, z, mat):
    """The strip between two offsets of a sampled line."""
    for p,q in zip(line,line[1:]):
        f.face([(*al_costat(p,b),z),(*al_costat(q,b),z),(*al_costat(q,a),z),(*al_costat(p,a),z)],mat)


def ratlles(f, line, off, dash, gap, width=.035, z=.02):
    """Broken lines of paint on the road."""
    step = hypot(line[1][0]-line[0][0],line[1][1]-line[0][1])
    n, k = max(1,round(dash/step)), max(1,round((dash+gap)/step))
    for i in range(0,len(line)-n,k):
        franja(f,line[i:i+n+1],off-width/2,off+width/2,z,'Blanc')


def pas(f, x, d, turn, width, length, z=.02):
    """A zebra crossing: bars of the given length, side by side over the width."""
    g, n = f.child(x,d,z,turn), max(3,round(width/.2))
    for i in range(n):
        u = width*((i+.5)/n-.5)
        g.face([(u-.05,-length/2,0.),(u+.05,-length/2,0.),(u+.05,length/2,0.),(u-.05,length/2,0.)],'Blanc')


def mur(f, line, lo, hi, thick, mat, cap=None):
    """A wall along a line of points, hanging to its left."""
    for p,q in zip(line,line[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        if l < 1e-6:
            continue
        u, v = -(q[1]-p[1])/l*thick, (q[0]-p[0])/l*thick
        a, b, c, e = p[:2], q[:2], (q[0]+u,q[1]+v), (p[0]+u,p[1]+v)
        for r,s in ((a,b),(c,e)):
            f.face([(*r,lo),(*s,lo),(*s,hi),(*r,hi)],mat)
        f.face([(*a,hi),(*b,hi),(*c,hi),(*e,hi)],cap or mat)


def placa(f, x, d, z, w, h, mat):
    """An upright pane facing the front."""
    f.face([(x-w/2,d,z-h/2),(x+w/2,d,z-h/2),(x+w/2,d,z+h/2),(x-w/2,d,z+h/2)],mat)


def antihorari(loop):
    area = sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(loop,loop[1:]+loop[:1]))
    return loop if area > 0 else loop[::-1]


def llosa(f, loop, z, mat, drop=.1):
    """A flat slab with an upright edge."""
    loop = antihorari([p[:2] for p in loop])
    f.face([(x,d,z) for x,d in loop],mat)
    for (x,d),(u,v) in zip(loop,loop[1:]+loop[:1]):
        f.face([(x,d,z-drop),(u,v,z-drop),(u,v,z),(x,d,z)],mat)


# --- Planting --------------------------------------------------------------------------------

def palmera(f, h, rng, size=.62, count=30):
    """A Canary palm: a stout trunk and a round head of arching fronds."""
    lean, side, thick = rng.uniform(0.,.05)*h, rng.uniform(0.,2.*pi), .055*size/.62
    a, b = lean*cos(side), lean*sin(side)
    f.tube((0.,0.,-.02),(0.,0.,.07),thick*1.5,'Tronc',thick*1.1,7)
    f.tube((0.,0.,.06),(a,b,h),thick*1.1,'Tronc',thick*.95,7)
    crown = f.child(a,b,h,degrees(rng.uniform(0.,2.*pi)),name='Crown clusters • palmeres')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,.01,thick*1.9,thick*1.9,thick*2.1,'Fusta',rng,n=7)
    for i in range(count):
        y = (i+.5)/count                                   # from the oldest frond to the upright heart
        turn = 2.39996*i+rng.uniform(-.14,.14)
        rise, bend = radians(-26.+112.*y**.8+rng.gauss(0.,4.)), radians(78.-24.*y+rng.uniform(-9.,9.))
        length = size*(.84+.26*sin(pi*min(1.,1.1*y)))*rng.uniform(.9,1.08)
        ca, sa = cos(turn), sin(turn)
        q, z, spine, steps = 0., 0., [], 5
        for j in range(steps+1):
            t = j/steps
            e = rise-bend*t**1.3
            spine.append((q,z,e,t))
            q, z = q+length/steps*cos(e-bend*.5/steps), z+length/steps*sin(e-bend*.5/steps)
        tone = 1.+3.4*y+rng.uniform(-.7,.9)
        for (q0,z0,e,t),(q1,z1,_,t1) in zip(spine,spine[1:]):
            w = length*.24*sin(pi*(.14+.8*(t+t1)/2))**.8
            ahead, lift = w*(.5+.75*t), w*(.34*y-.36)
            for s in (-1,1):
                tip = q1+ahead*cos(e)-lift*sin(e), z1+ahead*sin(e)+lift*cos(e)
                p, o = (q0*ca,q0*sa,z0), (q1*ca,q1*sa,z1)
                v = (tip[0]*ca-s*w*sa,tip[0]*sa+s*w*ca,tip[1])
                crown.face((p,o,v) if s > 0 else (o,p,v),'Palmera %d'%max(0,min(6,int(tone+(.5 if s > 0 else 0.)+.9*t))))
    crown.finish_crown(first)


def floc(f, x, d, z, rx, rz, family, tone, rng, fans=9):
    """A tuft of a crown: a shaded core inside loose leaves, the palest on top."""
    f.lump(x,d,z,.82*rx,.82*rx,.8*rz,'%s %d'%(family,max(0,tone-1)),rng,n=6)
    start = rng.uniform(0.,2.*pi)
    for i in range(fans):
        a, v, r = start+2.39996*i, 1.8*(i+rng.uniform(.1,.9))/fans-.8, rng.uniform(.66,.92)
        u, hue = r*sqrt(max(0.,1.-v*v)), tone+round(1.5*v)+rng.choice((-1,0,0,1))
        for j in (-1,1):
            leaf(f,(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v*r),rx*rng.uniform(.4,.62),.27*rx,a+.62*j,rz*(.3*v+rng.uniform(-.24,.2)),'%s %d'%(family,max(0,min(6,hue+(j > 0)))))


def pi_pinyer(f, h, r, rng, count=8):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    lean = rng.uniform(.02,.1)*h
    fork = (lean*.5,0.,.58*h)
    f.tube((0.,0.,-.03),fork,.034*h,'Escorça',.024*h,n=6)
    for i in range(4):
        a = 1.6*i+rng.random()
        f.tube(fork,(lean+.56*r*cos(a),.56*r*sin(a),.82*h),.018*h,'Escorça',.008*h,n=4)
    crown = f.child(lean,0.,0.,name='Pinus pinea • jardins')
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.72*sqrt((i+.2)/count)
        s = r*rng.uniform(.42,.52)
        floc(crown,q*cos(a),q*sin(a),h*(.91-.07*(q/r)**2)+rng.uniform(-.02,.02)*h,s,.54*s,'Pi',rng.choice((2,3,3,4)),rng,11)
    crown.finish_crown(first)


def arbre(f, h, r, rng, family='Plàtan', count=6, name='Crown clusters • arbres', flat=.85, bark='Escorça clara'):
    """A broadleaf tree: a forked trunk under a crown of tufts."""
    lean = rng.uniform(-.03,.03)*h
    fork = (lean,0.,.42*h)
    f.tube((0.,0.,-.03),fork,.026*h+.006,bark,.018*h,n=5)
    middle = h-r*flat*.9
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube(fork,(lean+.4*r*cos(a),.4*r*sin(a),middle),.014*h,bark,.006*h,n=3)
    crown = f.child(lean,0.,0.,name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.15)/count)
        s = r*rng.uniform(.48,.6)
        floc(crown,q*cos(a),q*sin(a),middle+(.36*r-.74*q)*flat+rng.uniform(-.06,.06)*r,s,s*flat*1.05,family,rng.choice((2,2,3,3,4)),rng)
    crown.finish_crown(first)


def mata(f, r, rng, family='Alzina', bloom=None, count=2):
    """A shrub, some of them in flower."""
    crown = f.child(name='Crown clusters • mates')
    first = len(crown.parts.faces)
    for i in range(count):
        a = 2.1*i+rng.random()
        floc(crown,.4*r*cos(a),.4*r*sin(a),.6*r,.72*r,.64*r,family,rng.choice((2,3,3)),rng,7)
    if bloom is not None:
        for i in range(14):
            a, z = 2.39996*i, rng.uniform(.25,1.)
            q = r*1.02*sqrt(max(.05,1.-(1.35*z-.5)**2))
            leaf(crown,(q*cos(a),q*sin(a),1.15*r*z+.1*r),.36*r,.24*r,a+rng.uniform(-1.,1.),.12*r,'Flor %d'%bloom)
    crown.finish_crown(first)


def tanca(line, z, h, w, rng, family='Alzina'):
    """A clipped hedge along a line of points."""
    f = Frame('Clipped hedges • tanques')
    for p,q in zip(line,line[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        n = max(1,round(l/.3))
        for i in range(n):
            t = (i+.5)/n
            f.lump(p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),z+.5*h,.62*l/n+.02,.62*w+.02,.62*h,'%s %d'%(family,rng.choice((2,3,3,4))),rng,n=6)


def flors(x, d, z, rng, tone, count=9, spread=.2):
    """A drift of flowers."""
    f = Frame('Terrace flowers • parterres')
    for _ in range(count):
        a, b = x+rng.gauss(0.,spread), d+rng.gauss(0.,.8*spread)
        f.lump(a,b,z+.04,.06,.06,.055,'Plàtan %d'%rng.choice((2,3,4)),rng,n=5,bands=2)
        f.lump(a+.01,b-.01,z+.095,.05,.05,.035,'Flor %d'%tone,rng,n=5,bands=2)


# --- People, traffic and street furniture ----------------------------------------------------

teles = 'Blanc','Blanc','Blau','Vermell','Groc','Verd','Blau clar','Rosa','Lila','Marí','Taronja','Beix','Gris'
pintura = 'Blanc','Blanc','Gris','Gris','Gris fosc','Vermell','Blau','Marí','Beix','Blau clar'


def persona(f, rng, h=.24):
    h *= rng.uniform(.88,1.1)
    coat = rng.choice(teles)
    legs, skin = rng.choice(('Marí','Marí','Gris fosc','Beix','Ombra','Blau')), rng.choice(('Pell','Pell','Pell fosca'))
    step = rng.uniform(.02,.1)*h
    if rng.random() < .22:
        f.tube((0.,0.,.2*h),(0.,0.,.5*h),.15*h,coat,.08*h,n=6)
        legs = skin
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.032*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,coat,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6)
    f.lump(0.,.018*h,.935*h,.072*h,.072*h,.07*h,rng.choice(('Cabell','Cabell','Cabell','Cabell clar','Gris','Beix')),n=6)


def gent(spots, rng):
    """Couples and small groups around (x, d, how many)."""
    f = Frame('Gent')
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.15
            u, v = x+r*cos(a)+rng.uniform(-.03,.03), d+r*sin(a)+rng.uniform(-.03,.03)
            persona(f.child(u,v,sol(u,v)+.01,rng.uniform(0.,360.)),rng,.24 if i < 2 or rng.random() < .5 else .17)


def cotxe(f, l, paint, van=False, taxi=False):
    """A small car, nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,paint)
    top = .42*l if van else .35*l
    a, b, c, e = (-.48,.32,-.46,.2) if van else (-.42,.28,-.3,.1)
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],paint if van and i != 1 else 'Vidre 1')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,'Negre' if taxi else paint)
    if taxi:                                               # black with yellow doors, a green light on top
        f.box(0.,0.,.165*l,.5*l,.428*l,.1*l,'Groc')
        f.box(-.1*l,0.,top+.05*l,.06*l,.16*l,.05*l,'Verd')
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Goma',n=6)
    for s in (-1,1):
        for u,mat in ((.504,'Fanal'),(-.504,'Pilot')):
            f.face([(u*l,s*.14*l-.04*l,.155*l),(u*l,s*.14*l+.04*l,.155*l),(u*l,s*.14*l+.04*l,.2*l),(u*l,s*.14*l-.04*l,.2*l)][::1 if u > 0. else -1],mat)


def autobus(f, l=1.25):
    """A red and white town bus, nose towards +x."""
    f.box(0.,0.,.15*l,l,.215*l,.16*l,'Vermell')
    f.box(0.,0.,.205*l,l*1.004,.222*l,.09*l,'Vidre 3')
    for i in range(7):
        f.box((i/6-.5)*.97*l,0.,.205*l,.014*l,.226*l,.092*l,'Vermell')
    f.box(0.,0.,.262*l,.99*l,.21*l,.03*l,'Blanc')
    f.box(-.1*l,0.,.285*l,.4*l,.14*l,.03*l,'Gris')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.045*l),(u*l,s*.112*l,.045*l),.045*l,'Goma',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.075*l,.11*l,.01*l,.03*l,.02*l,'Fanal')
        f.box(-.5*l,s*.08*l,.11*l,.01*l,.02*l,.03*l,'Pilot')


def camio(f, tone, l=1.05):
    """A lorry with a box body, nose towards +x."""
    f.box(-.1*l,0.,.21*l,.76*l,.24*l,.28*l,tone)
    f.box(.41*l,0.,.155*l,.18*l,.225*l,.19*l,'Blanc')
    f.box(.47*l,0.,.2*l,.07*l,.21*l,.07*l,'Vidre 1')
    f.box(0.,0.,.06*l,.94*l,.17*l,.04*l,'Goma')
    for u in (-.36,-.26,.38):
        for s in (-1,1):
            f.tube((u*l,s*.08*l,.045*l),(u*l,s*.115*l,.045*l),.045*l,'Goma',n=8)


def banc(f):
    """A slatted bench, seen from its front."""
    for i in range(3):
        f.box(0.,-.035+.035*i,.085,.4,.026,.014,'Fusta')
    f.box(0.,.06,.15,.4,.012,.055,'Fusta')
    for s in (-1,1):
        f.box(s*.15,.012,.04,.018,.1,.08,'Ferro')
        f.tube((s*.15,.055,.08),(s*.15,.065,.17),.007,'Ferro',n=3)


def fanal(f, h=.8, arms=(1,), watts=0., tone='ffc583'):
    """A slim lamp post with flat heads over the road. Only some carry a real lamp, under the first head."""
    f.tube((0.,0.,0.),(0.,0.,h),.016,'Alumini fosc',.01,5)
    for s in arms:
        f.tube((0.,0.,h-.02),(s*.17,0.,h+.02),.007,'Alumini fosc',n=3)
        f.box(s*.2,0.,h+.028,.13,.05,.016,'Alumini fosc')
        f.box(s*.2,0.,h+.014,.1,.036,.012,'Fanal')
    if watts:
        f.light('Fanal',(arms[0]*.2,0.,h-.05),watts,.08,tone)


def ombrella(f, cloth, r=.27, h=.42):
    """A parasol over a small table and chairs."""
    f.tube((0.,0.,0.),(0.,0.,h+.07),.008,'Ferro blanc',n=4)
    rim = [(r*cos(pi*i/4),r*sin(pi*i/4)) for i in range(8)]
    for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
        f.face([(*p,h),(*q,h),(0.,0.,h+.085)],cloth if i%2 else 'Blanc')
        f.face([(*p,h-.025),(*q,h-.025),(*q,h),(*p,h)],cloth)
    f.tube((0.,0.,.13),(0.,0.,.142),.09,'Blanc',n=8)
    for a in (.5,2.6,4.4):
        u, v = .18*cos(a), .18*sin(a)
        f.box(u,v,.07,.07,.07,.014,'Fusta')
        f.box(u*1.2,v*1.2,.11,.02,.07,.09,'Fusta')


def tendal(f, x, d, z, w, l, drop, cloth, n=1):
    """A sun blind of w x l that hangs out of the wall at (x, d, z), in one colour or in n stripes."""
    for i in range(n):
        a, b = x-.5*w+w*i/n, x-.5*w+w*(i+1)/n
        f.shape([(a,d,z),(b,d,z),(b,d-l,z-drop),(a,d-l,z-drop),(b,d-l,z-drop-.035),(a,d-l,z-drop-.035)],[(3,2,1,0),(5,4,2,3)],cloth if i%2 == 0 else 'Blanc')


# --- Houses ----------------------------------------------------------------------------------

pintures = (('Estuc crema','Estuc blanc'),('Estuc ocre','Estuc blanc'),('Estuc blanc','Estuc gris'),('Totxo','Estuc blanc'),('Totxo clar','Estuc crema'),
            ('Estuc rosa','Estuc blanc'),('Estuc gris','Estuc blanc'),('Totxo','Estuc crema'),('Estuc crema','Estuc gris'))


solars = []                                     # plots with a building: x, d, width, length, turn


def solar(x, d, u, v, w, l, turn):
    c, n = cos(radians(turn)), sin(radians(turn))
    solars.append((x+u*c-v*n,d+u*n+v*c,w,l,turn))


def fora(x, d, plots=solars):
    """Metres to the nearest of the plots, negative inside."""
    s = np.full(np.shape(x),99.)
    for a,b,w,l,turn in plots:
        c, n = cos(radians(turn)), sin(radians(turn))
        u, v = np.abs((x-a)*c+(d-b)*n)-w/2, np.abs((d-b)*c-(x-a)*n)-l/2
        s = np.minimum(s,np.hypot(np.maximum(u,0.),np.maximum(v,0.))+np.minimum(np.maximum(u,v),0.))
    return s


def terrat(f, w, l, z, rng, trim, tone, k=1.):
    """A roof in use: tiles, parapet, stair head, washing, sun blinds, tanks, panels and pots."""
    f.box(0.,l/2,z+.006,w-.04,l-.04,.02,rng.choice(('Terrat','Terrat','Terrat','Estuc gris')))
    for x,d,a,b in ((0.,.02,w,.04),(0.,l-.02,w,.04),(-w/2+.02,l/2,.04,l-.08),(w/2-.02,l/2,.04,l-.08)):
        f.box(x,d,z+.055*k,a,b,.11*k,tone)
        f.box(x,d,z+.12*k,a+.01,b+.01,.018,trim)
    parts = max(1,round(w/1.5))
    for i in range(parts):
        c, p = w*((i+.5)/parts-.5), w/parts
        s = rng.choice((-1,1))
        x, d = c+.22*p*s, l*rng.uniform(.62,.74)
        if i%2 == 0:
            f.box(x,d,z+.15*k,.28*k,.36*k,.3*k,tone)
            f.box(x,d,z+.31*k,.33*k,.41*k,.025,rng.choice(('Teula','Estuc gris',trim)))
            placa(f,x-.02,d-.182*k,z+.12*k,.1*k,.21*k,'Persiana')
            f.tube((x,d,z+.3*k),(x,d,z+.64*k),.006,'Ferro',n=3)
            for j in range(3):
                f.tube((x-.075,d,z+(.52+.04*j)*k),(x+.075,d,z+(.52+.04*j)*k),.004,'Ferro',n=3)
        kind = rng.random()
        if kind < .3:                                      # washing
            y = l*.3
            for q in (-1,1):
                f.tube((c+q*p*.36,y,z),(c+q*p*.36,y,z+.23*k),.006,'Ferro',n=3)
            f.tube((c-p*.36,y,z+.225*k),(c+p*.36,y,z+.225*k),.003,'Ferro',n=3)
            for j in range(5):
                h = (.11-.018*(j%3))*k
                placa(f,c+p*(-.26+.13*j),y-.004,z+.222*k-h/2,p*.1,h,rng.choice(('Blanc','Blanc','Blau clar','Vermell','Groc','Rosa')))
        elif kind < .52:                                   # an awning over a table
            y, cloth = l*.44, rng.choice(('Tendal','Taronja','Beix','Blau','Vermell','Blanc'))
            for q in (-1,1):
                f.tube((c+q*p*.36,y-.36*k,z),(c+q*p*.36,y-.36*k,z+.22*k),.006,'Ferro blanc',n=3)
            tendal(f,c,y,z+.29*k,p*.78,.38*k,.07*k,cloth,rng.choice((1,1,6)))
            f.box(c,y-.2*k,z+.07*k,.16*k,.11*k,.012,'Blanc')
        elif kind < .78:                                   # tanks
            for j in range(2):
                f.tube((c+p*(-.2+.34*j),l*.32,z),(c+p*(-.2+.34*j),l*.32,z+.2*k),.08*k,rng.choice(('Estuc gris','Estuc blanc','Blau clar')),.08*k,8)
        else:                                              # solar panels
            for j in range(3):
                a = c+p*(-.27+.27*j)
                f.shape([(a-.1*k,l*.26,z+.03),(a+.1*k,l*.26,z+.03),(a+.1*k,l*.26+.16*k,z+.13*k),(a-.1*k,l*.26+.16*k,z+.13*k)],[(0,1,2,3)],'Placa solar')
        f.box(c-.2*p*s,l*.86,z+.06*k,.14*k,.09*k,.1*k,'Blanc')
        if rng.random() < .5:
            g, y = f.child(name='Terrace flowers • terrats'), rng.choice((.1,l-.1))
            for j in range(rng.randint(2,4)):
                u = c+p*rng.uniform(-.4,.4)
                f.tube((u,y,z+.01),(u,y,z+.07*k),.028*k,'Teula',.036*k,6)
                g.lump(u,y,z+.12*k,.06*k,.055*k,.07*k,'Alzina %d'%rng.choice((2,3,4)),rng,n=5)


def teulada(f, w, l, z, rise, trim, wall, tone='Teula'):
    """Two slopes of clay tiles, ridge along the street."""
    e, foot = .05, z+.02
    f.box(0.,l/2,z+.004,w+.02,l+2*e,.028,trim)
    for d,flip in ((-e,1),(l+e,-1)):
        f.face([(-w/2-.02,d,foot),(w/2+.02,d,foot),(w/2+.02,l/2,foot+rise),(-w/2-.02,l/2,foot+rise)][::flip],tone)
    low = foot+rise*e/(l/2+e)
    for s in (-1,1):
        x = s*w/2
        f.face([(x,0.,z-.01),(x,l,z-.01),(x,l,low),(x,l/2,foot+rise-.004),(x,0.,low)][::s],wall)
    f.tube((-w/2-.03,l/2,foot+rise),(w/2+.03,l/2,foot+rise),.022,'Teula vella',n=5)
    if w > .9:
        f.box(.26*w,.68*l,z+.18+.4*rise,.1,.1,.3,wall)
        f.box(.26*w,.68*l,z+.34+.4*rise,.13,.13,.025,trim)


def pisos(f, w, l, floors, rng, side=0, s=.33, tone=None, cloth=None, shops=True, tiled=False, fine=True, roof=True):
    """A block of flats, front at -d: shops, balconies with awnings and a roof in use. side shows a flank."""
    wall, trim = tone or rng.choice(pintures)
    cloth = cloth or rng.choice(('Tendal','Tendal','Verd','Estuc crema') if 'Totxo' in wall else ('Tendal','Tendal','Taronja','Estuc ocre','Blau'))
    low = (.44 if shops else .14)*s/.33
    top = low+s*floors
    f.box(0.,l/2,top/2-.2,w,l,top+.4,wall)
    bays = max(2,round(w/(1.7*s)))
    p, k = w/bays, s/.33
    for i in range(bays if shops else 0):
        x = w*((i+.5)/bays-.5)
        placa(f,x,-.006,.19*k,.8*p,.34*k,rng.choice(('Persiana','Fusta','Gris fosc')) if rng.random() < .22 else vidre(rng,True))
        if fine and rng.random() < .55:
            tendal(f,x,-.01,.41*k,.86*p,.24*k,.09*k,rng.choice(('Vermell','Verd','Beix','Blau','Taronja','Blanc')),rng.choice((1,1,5)))
    style = rng.choice(('seguit','parells','parells'))
    start = rng.randrange(3)
    for j in range(floors):
        z = low+s*j
        f.box(0.,-.004,z,w+.004,.018,.022*k,trim)
        balconies = [(0.,.95*w)] if style == 'seguit' else [(w*((i+.5)/bays-.5),.92*p) for i in range(bays) if (i+start)%3]
        for x,a in balconies if j or not shops or style == 'seguit' else ():
            f.box(x,-.09*k,z+.012,a,.18*k,.026*k,trim)
            f.box(x,-.178*k,z+.085*k,a,.012,.13*k,'Barana' if rng.random() < .3 else trim if style == 'seguit' else wall)
        for i in range(bays):
            x = w*((i+.5)/bays-.5)
            if fine:
                placa(f,x,-.005,z+.166*k,.6*p,.25*k,'Estuc blanc' if wall != 'Estuc blanc' else trim)
            placa(f,x,-.01,z+.162*k,.48*p,.215*k,vidre(rng))
            if rng.random() < .28:
                placa(f,x,-.015,z+.215*k,.5*p,.11*k,'Persiana')
            if (style == 'seguit' or (i+start)%3) and rng.random() < (.42 if fine else .3):
                tendal(f,x,-.02,z+.3*k,.86*p,.22*k,.1*k,cloth)
    for q in ((-1,1) if side == 2 else (side,) if side else ()):
        g = f.child(q*w/2,l/2,0.,90.*q)
        for j in range(floors):
            for x in (-.3*l,0.,.3*l) if l > 2. else (-.24*l,.24*l):
                if rng.random() < .75:
                    placa(g,x,-.006,low+s*j+.165*k,.17*k,.21*k,vidre(rng))
    if not roof:
        return top
    if tiled:
        teulada(f,w,l,top,.17*l,trim,wall,rng.choice(('Teula','Teula','Teula vella')))
    else:
        terrat(f,w,l,top,rng,trim,wall,k)
    return top


def rengle(name, x0, x1, d, l, floors, rng, z=vorera, turn=0., s=.33, gap=0., sides=False, **look):
    """A row of houses along a street, front at -d, from x0 to x1 in its own axes."""
    f = Frame(name,0.,d,z,turn)
    solar(0.,d,.5*(x0+x1),.5*l,x1-x0,l,turn)
    tones = rng.sample(pintures,len(pintures))
    x, i = x0, 0
    while x < x1-.7:
        w = min(rng.uniform(1.5,2.6)*s/.33,x1-x)
        if x1-x-w < .9:
            w = x1-x
        n = floors[i%len(floors)]
        tiled = look.get('tiled',n < 4 and rng.random() < .7)
        pisos(f.child(x+w/2,0.),w-.004,l,n,rng,2 if sides else 0,s,**{'tone': tones[i%len(tones)],**look,'tiled': tiled})
        x, i = x+w+gap, i+1


# --- Towers of the square --------------------------------------------------------------------

def coberta(f, w, l, z, rng, tone):
    """The roof of a tower: parapet, plant room, coolers and masts."""
    f.box(0.,0.,z+.01,w-.03,l-.03,.03,'Grava')
    for u,v,a,b in ((0.,-l/2+.03,w,.06),(0.,l/2-.03,w,.06),(-w/2+.03,0.,.06,l-.12),(w/2-.03,0.,.06,l-.12)):
        f.box(u,v,z+.1,a,b,.18,tone)
    f.box(.08*w,.1*l,z+.17,.5*w,.4*l,.32,'Gris')
    f.box(.08*w,.1*l,z+.345,.54*w,.44*l,.03,'Zinc')
    for i in range(3):
        f.box(w*(-.32+.2*i),-.3*l,z+.08,.22,.2,.13,'Blanc')
        f.tube((w*(-.32+.2*i),-.3*l,z+.14),(w*(-.32+.2*i),-.3*l,z+.16),.075,'Gris fosc',n=9)
    f.tube((.2*w,.2*l,z+.34),(.2*w,.2*l,z+.95),.012,'Ferro blanc',.006,4)
    f.box(.2*w,.2*l,z+.96,.035,.035,.035,'Balisa')


def torre(name, x, d, w, l, h, floors, bays, style, tone, turn=0., seed=1):
    """A tower at the square, finished on all four sides."""
    rng, f = Random(seed), Frame('Torres • '+name,x,d,vorera,turn)
    solar(x,d,0.,0.,w,l,turn)
    s = h/(floors+.6)
    base = 1.6*s
    f.box(0.,0.,base/2,w-.2,l-.2,base,vidres[5])
    for i in range(4):
        for v in (-1,1):
            f.box(w*(i/3-.5)*.94,v*(l/2-.05),base/2,.07,.07,base,tone)
    f.box(0.,0.,base+.03,w+.05,l+.05,.08,tone)
    for a,u,v,width in ((0.,0.,-l/2,w),(90.,w/2,0.,l),(180.,0.,l/2,w),(270.,-w/2,0.,l)):
        g, n = f.child(u,v,.004*(a%180. > 0.),a), max(2,round(bays*width/w))    # no two slabs level at the corners
        p, rows = width/n, floors-1
        def finestra(i, j, d, share=1., tall=1., mat=None):
            placa(g,width*((i+.5)/n-.5),d,base+s*(j+.5),share*p,tall*s,mat or vidre(rng))
        if style == 'totxo':                               # brick with loggias, blinds and balconies
            g.face([(-width/2,0.,base),(width/2,0.,base),(width/2,0.,h),(-width/2,0.,h)],tone)
            for j in range(rows):
                g.box(0.,-.004,base+s*j,width,.02,.03,'Estuc crema')
                for i in range(n):
                    finestra(i,j,-.006,.62,.7,'Estuc crema')
                    finestra(i,j,-.012,.5,.62)
                    if i%2 == 0:
                        x, z = width*((i+.5)/n-.5), base+s*j
                        g.box(x,-.08,z+.02,.95*p,.17,.03,'Estuc crema')
                        g.box(x,-.152,z+.1,.94*p,.012,.13,'Barana')
                        if rng.random() < .4:
                            tendal(g,x,-.02,z+.92*s,.9*p,.2,.1,'Tendal')
        elif style == 'bandes':                            # long white balconies round the corner
            for j in range(rows):
                for i in range(n):
                    finestra(i,j,.05)
                g.box(0.,-.03,base+s*j+.03,width+.18,.2,.05,tone)
                g.box(0.,-.125,base+s*j+.1,width+.2,.014,.12,'Barana' if j%3 else tone)
            for i in range(1,n):
                g.box(width*(i/n-.5),.03,(base+h)/2,.03,.04,h-base,'Gris fosc')
        elif style == 'graella':                           # a deep white grid that changes its measure
            for j in range(rows):
                for i in range(n):
                    finestra(i,j,.06)
                    if (i*7+j//3*5+seed)%4 == 0:
                        finestra(i,j,.05,.96,.4,'Barana')
            for j in range(floors):
                g.box(0.,.03,base+s*j,width,.09,.1 if j%3 == 0 else .05,tone)
            for i in range(n+1):
                g.box(width*(i/n-.5)*.955,.025,(base+h)/2,.085 if i%2 == 0 else .05,.09,h-base,tone)
        elif style == 'lames':                             # white fins of every length before the glass
            for j in range(rows):
                for i in range(n):
                    finestra(i,j,.05,mat=oficina(rng))
                # Return the rails into the front and rear bands. Their end
                # caps used to share a plane with the next facade at every floor.
                g.box(0.,.03,base+s*j,width-.12 if a%180 else width,.06,.035,'Alumini')
            for i in range(2*n+1):
                z, x = base+rng.uniform(0.,1.2)*s, width*(i/(2*n)-.5)
                while z < h-s:
                    r = min(h-z,s*rng.uniform(2.2,7.))
                    g.box(x,-.045,z+r/2,.03,.12,r,tone)
                    z += r+s*rng.uniform(.3,1.6)
        elif style == 'vidre':                             # dark curtain wall
            for j in range(rows):
                for i in range(n):
                    finestra(i,j,.0,mat=oficina(rng) if rng.random() < .62 else vidres[rng.choice((0,0,1,2,2,5))])
                g.box(0.,-.006,base+s*j,width+.02,.03,.03,tone)
            for i in range(n+1):
                g.box(width*(i/n-.5),-.008,(base+h)/2,.018,.04,h-base,tone)
        else:                                              # white walls with windows cut like leaves
            g.face([(-width/2,0.,base),(width/2,0.,base),(width/2,0.,h),(-width/2,0.,h)],tone)
            for j in range(rows):
                for i in range(n):
                    x, z, b = width*((i+.5)/n-.5), base+s*(j+.5), rng.uniform(-1.3,1.3)
                    for r,q in ((.62,0.),(.42,.9),(.42,-.9)):
                        e, o = b+q+pi/2, .5*min(p,s)*r*1.7
                        t = [(o*m*cos(e)-o*y*sin(e),o*m*sin(e)+o*y*cos(e)) for m,y in ((-.6,0.),(-.2,-.27),(.35,-.24),(1.,0.),(.35,.24),(-.2,.27))]
                        g.face([(x+a,-.007-.002*(q > 0.)-.004*(q < 0.),z+c) for a,c in t],vidre(rng))
    coberta(f,w,l,h,rng,tone if tone != 'Alumini fosc' else 'Gris fosc')
    return f


# --- Toyo Ito's towers ------------------------------------------------------------------------

hotel_at, realia_at = (4.9,-1.6), (-3.8,.8)
alt_hotel, plantes, alt_realia = 11.05, 26, 10.65


def corba(knots, t):
    """A smooth curve through (t, value) knots."""
    ts, vs = zip(*knots)
    i = next((k for k in range(len(ts)-1) if t <= ts[k+1]),len(ts)-2)
    def slope(k):
        lo, hi = max(0,k-1), min(len(ts)-1,k+1)
        return (vs[hi]-vs[lo])/(ts[hi]-ts[lo])
    h = ts[i+1]-ts[i]
    u = (t-ts[i])/h
    return (1+2*u)*(1-u)**2*vs[i]+u*(1-u)**2*h*slope(i)+u*u*(3-2*u)*vs[i+1]+u*u*(u-1)*h*slope(i+1)


def contorn(a, t, inset=0.):
    """The outline of the hotel at height share t: three lobes that turn and open as they climb."""
    r = corba(((0.,1.36),(.14,1.24),(.34,1.25),(.6,1.45),(.84,1.7),(1.,1.82)),t)-inset
    lobe = corba(((0.,.04),(.25,.075),(.6,.13),(1.,.19)),t)
    r *= 1.+lobe*cos(3.*(a-.42-1.2*t))+.03*cos(a+1.9*t-.6)
    return r*cos(a), r*sin(a)


def hotel():
    f = Frame('Hotel Porta Fira',*hotel_at,vorera)
    solar(*hotel_at,0.,0.,3.,3.,0.)
    rng = Random(2010)
    s, n, m, drift = alt_hotel/plantes, 90, 45, .7
    for i in range(n):                                       # the red tubes, a little past the roof
        rows, w = [], .27*2*pi/n
        for j in range(1,plantes+2):
            t = min(1.035,j/plantes)
            a = 2*pi*i/n+drift*t
            rows.append([(*contorn(a-w,t,.07),t*alt_hotel),(*contorn(a-.55*w,t),t*alt_hotel),(*contorn(a+.55*w,t),t*alt_hotel),(*contorn(a+w,t,.07),t*alt_hotel)])
        for p,q in zip(rows,rows[1:]):
            for k in range(3):
                f.face([p[k],p[k+1],q[k+1],q[k]],'Vermell Ito')
        # Above the roof the end and inside of each tube are visible.
        p, q = rows[-2:]
        f.face([p[3],p[0],q[0],q[3]],'Vermell fosc')
        f.face(q,'Vermell Ito')
        f.face(rows[0][::-1],'Vermell fosc')
    for j in range(1,plantes):                               # floors behind them
        def at(i, h):
            t = (j+h)/plantes
            return (*contorn(2*pi*i/m+drift*t,t,.12),t*alt_hotel)
        for i in range(m):
            blind = sin(1.7*i+.4*j)+sin(.55*i-.9*j+2.)+.9*rng.random() > 1.25      # closed panels in loose groups
            f.face([at(i,0.),at(i+1,0.),at(i+1,.26),at(i,.26)],'Vermell fosc')
            f.face([at(i,.26),at(i+.2,.26),at(i+.2,1.),at(i,1.)],'Vermell fosc')
            f.face([at(i+.2,.26),at(i+1,.26),at(i+1,1.),at(i+.2,1.)],'Vermell fosc' if blind else cambres[rng.choice((0,0,0,1,1,2,2,3,3,4,5))])
    f.face([(*contorn(2*pi*i/m+drift,1.,.12),alt_hotel) for i in range(m)],'Vermell fosc')
    # Return the cladding to the glazing at the two exposed floor plates.
    for t,side in ((1./plantes,-1),(1.,1)):
        for i in range(m):
            a,b = 2*pi*i/m+drift*t,2*pi*(i+1)/m+drift*t
            f.face([(*contorn(u,t,r),t*alt_hotel) for u,r in ((a,.054),(b,.054),(b,.12),(a,.12))][::side],'Vermell fosc')
    f.box(.1,.15,alt_hotel+.1,1.2,1.,.24,'Vermell fosc')
    ground = [contorn(2*pi*i/36,.02,.2) for i in range(36)]
    for i,(p,q) in enumerate(zip(ground,ground[1:]+ground[:1])):
        f.face([(*p,0.),(*q,0.),(*q,s),(*p,s)],vidres[5])
        f.tube((*p,0.),(*p,s),.012,'Vermell fosc',n=3)
    f.box(-.35,-1.52,.4,.8,.5,.03,'Vermell Ito')              # the porch
    for u in (-.7,0.):
        f.tube((u,-1.72,0.),(u,-1.72,.4),.014,'Alumini',n=5)


def realia():
    f = Frame('Torre Realia',*realia_at,vorera,-12.)
    rng = Random(2009)
    w, l, floors, bays, deep = 3.7,2.8,24,12,9
    solar(*realia_at,0.,0.,w,l,-12.)
    s = alt_realia/floors
    for turn,x,d,width,n in ((0.,0.,-l/2,w,bays),(90.,w/2,0.,l,deep),(180.,0.,l/2,w,bays),(270.,-w/2,0.,l,deep)):
        g = f.child(x,d,0.,turn)
        for j in range(1,floors):
            for i in range(n):
                a, b = width*(i/n-.5), width*((i+1)/n-.5)
                g.face([(a,0.,j*s),(b,0.,j*s),(b,0.,(j+1)*s),(a,0.,(j+1)*s)],oficina(rng))
            g.box(0.,-.012,j*s,width+.03,.03,.045,'Alumini')
        for i in range(n+1):
            g.box(width*(i/n-.5),-.014,(alt_realia+s)/2,.016,.036,alt_realia-s,'Alumini')
    f.box(0.,0.,alt_realia+.02,w+.05,l+.05,.09,'Alumini')
    f.box(-.5,.2,alt_realia+.15,1.5,1.1,.2,'Alumini fosc')
    for i in range(4):
        f.box(.5+.32*i,-.5,alt_realia+.12,.22,.5,.12,'Blanc')
    f.box(0.,0.,s/2,w-.3,l-.3,s,vidres[5])
    for i in range(5):
        for v in (-1,1):
            f.tube((w*(i/4-.5)*.95,v*(l/2-.07),0.),(w*(i/4-.5)*.95,v*(l/2-.07),s),.04,'Alumini',n=8)
    g, n, rows = f.child(.2,-l/2), 28, []                       # the red core shows through the front, wider at the foot and at the top
    for j in range(floors*2+1):
        t = j/floors/2
        r, c = corba(((0.,.66),(.16,.52),(.38,.48),(.66,.64),(1.,.86)),t), corba(((0.,.04),(.3,.13),(.62,-.08),(1.,.06)),t)
        rows.append([(c-r*cos(pi*i/n),-.034-.2*sin(pi*i/n)-(.014 if i%2 else 0.),.5*j*s) for i in range(n+1)])
    for p,q in zip(rows,rows[1:]):
        for i in range(n):
            g.face([p[i],p[i+1],q[i+1],q[i]],'Vermell nucli' if i%2 else 'Vermell fosc')
    for j in range(1,floors):                                   # the floors run on in front of it
        for (a,b,z),(u,v,_) in zip(rows[2*j][::2],rows[2*j][2::2]):
            g.face([(a,b-.016,z-.013),(u,v-.016,z-.013),(u,v-.016,z+.013),(a,b-.016,z+.013)],'Alumini')


def atri():
    """The low glass pavilion that joins the towers."""
    f = Frame('Atri',.75,.35,vorera)
    loop = [p[:2] for p in suau([(-2.4,-.6),(-1.3,-1.45),(.2,-1.1),(1.6,-1.6),(2.5,-.7),(2.1,.9),(.6,.8),(-1.,1.4),(-2.3,.7)],.24,True)]
    h, rng = .86, Random(4)
    for i,(p,q) in enumerate(zip(loop,loop[1:]+loop[:1])):
        f.face([(*p,0.),(*q,0.),(*q,h),(*p,h)],rng.choice((cortina[5],cortina[4],cortina[0],cortina[4],vidres[5],cortina[2])))
        f.tube((*p,0.),(*p,h),.011,'Alumini',n=3)
    c = [sum(p[k] for p in loop)/len(loop) for k in (0,1)]
    wide = [(c[0]+(x-c[0])*1.07,c[1]+(d-c[1])*1.1) for x,d in loop]
    f.face([(*p,h+.09) for p in wide],'Fira blanc')
    for p,q in zip(wide,wide[1:]+wide[:1]):
        f.face([(*p,h),(*q,h),(*q,h+.09),(*p,h+.09)],'Fira blanc')
        f.face([(*q,h),(*p,h),(c[0],c[1],h)],'Fira blanc')
    for x,d,r in ((-1.45,-.35,.3),(-.55,.35,.24),(.35,-.3,.34),(1.35,-.75,.26),(1.55,.2,.32),(-1.5,.55,.18),(.65,.4,.16),(.95,-1.05,.14)):
        f.tube((x,d,h+.09),(x,d,h+.15),r,'Fira blanc',n=16)
        f.lump(x,d,h+.14,.88*r,.88*r,.09,'Lluerna',n=12,bands=4)


# --- The square and the sunken road -----------------------------------------------------------

prats = [(1.4,7.4,10.8,5.4,0.), (13.2,5.4,5.,8.4,-4.), (12.8,-3.3,3.8,4.6,26.), (18.6,1.6,7.,3.4,16.), (26.6,2.4,6.,7.,14.), (25.,-5.6,8.,2.4,24.),   # beds on the right: x, d, width, length, turn
         (.1,-37.4,1.5,8.2,7.), (-.4,-50.4,1.4,12.,6.), (8.,-50.6,.9,6.4,7.)]
senders = [([(3.,-24.),(5.4,-23.4)],.2), ([(5.,-15.4),(9.,-18.8),(9.4,-20.)],.22), ([(9.4,-18.6),(15.,-14.2)],.22), ([(-18.,-33.),(-13.4,-34.4),(-10.4,-33.4)],.24), ([(-17.4,-24.2),(-24.,-30.)],.24), ([(-17.6,-13.),(-26.,-9.6)],.24),
           ([(-11.,3.6),(-24.,7.8)],.24), ([(-11.6,-4.),(-12.4,3.),(-12.6,11.)],.22), ([(-9.4,-45.8),(-24.,-47.2)],.22), ([(-12.6,-37.),(-13.,-52.)],.2), ([(-8.6,-56.6),(-24.,-58.)],.22), ([(-20.6,-37.),(-21.,-60.)],.2),
           ([(17.6,-24.6),(27.,-23.4)],.24), ([(18.,-15.),(27.,-10.)],.26), ([(21.4,-29.),(22.6,-6.)],.22)]


def gespes(x, d):
    """Metres inside the lawns. Whole plots are green on the left and round the white flats, the right has beds in the paving."""
    kerb, s = voral(x,d), np.full(np.shape(x),-9.)
    for a,b,w,l,turn in prats:
        c, n = cos(radians(turn)), sin(radians(turn))
        s = np.maximum(s,rodo(w/2-abs((x-a)*c+(d-b)*n),l/2-abs((d-b)*c-(x-a)*n),1.4))
    avenue = d-np.interp(x,[p[0] for p in joan_carles],[p[1] for p in joan_carles])
    plots = np.where(desviament(x,d) < 0.,kerb-.85,np.minimum(np.minimum(d+31.4-.13*x,-3.6-avenue),x-3.2))
    s = np.minimum(np.minimum(np.maximum(s,plots),kerb-.5),fora(x,d)-.14)
    for line,half in senders:
        s = np.minimum(s,lluny(line,x,d)-half)
    return s


def terra():
    """Asphalt, pavements and lawns outside the oval."""
    def calcada(x, d):
        g, s = np.abs(desviament(x,d))-fossa-.05, oval(x,d)          # 5 cm under the walls of the sunken road
        return np.maximum(np.minimum(g,s),np.maximum(np.minimum(s,anella-s),1.2-np.abs(d-12.4)))
    def davant(x, d):                                      # the light stone round the towers and the fair
        return np.minimum(desviament(x,d),d-np.interp(x,[p[0] for p in joan_carles],[p[1] for p in joan_carles]))
    area = -34.,-68.,36.,14.6
    zona('Road bed • calçades',calcada,area,.7,0.,'Asfalt')
    zona('Voreres • panot',lambda x,d: np.minimum(voral(x,d),-davant(x,d)),area,.4,vorera,'Panot','Formigó')
    zona('Voreres • plaça',lambda x,d: np.minimum(voral(x,d),davant(x,d)),area,.4,vorera,'Panot clar','Formigó blanc')
    zona('Continuous park • gespes',gespes,area,.36,vorera+.04,'Gespa','Formigó blanc',.05)
    f, c, n = Frame('Voreres • llistes'), cos(radians(26.)), sin(radians(26.))
    for i in range(-12,24):                                # darker bands across the stone, from the avenue to the towers
        run = None
        for j in range(-60,70):
            x, d = .95*i*c-.3*j*n, .95*i*n+.3*j*c
            free = -10.5 < d < 11. and davant(x,d) > 1. and voral(x,d) > .3 and gespes(x,d) < -.15 and hypot(x-4.9,d+1.6) > 1.6 and fora(x,d) > .1 and not (-6.2 < x < 3.6 and -1.4 < d < 2.8) and not (13. < x < 27. and d > 6.2)
            if free and run is None:
                run = x, d
            elif not free and run is not None:
                if hypot(x-run[0],d-run[1]) > .7:
                    f.face([(run[0]-.035*c,run[1]-.035*n,vorera+.012),(run[0]+.035*c,run[1]+.035*n,vorera+.012),(x+.035*c,d+.035*n,vorera+.012),(x-.035*c,d-.035*n,vorera+.012)],'Panot rosa')
                run = None


def gran_via(rng):
    """The sunken road: walls with a parapet, decks for the ring road, a planted middle strip and signs."""
    f = Frame('Gran Via • fossa')
    franja(f,via,-fossa,fossa,fons,'Asfalt clar')
    for s in (-1,1):
        line = [al_costat(p,s*fossa) for p in (via if s < 0 else via[::-1])]
        for p,q in zip(line,line[1:]):
            m = float(oval(.5*(p[0]+q[0]),.5*(p[1]+q[1])))
            top = -.2 if 0. < m < anella or p[1] > 11.4 else .14 if m > -passeig else terrassa+.14 if m > -talus else jardi+.14
            mur(f,(p,q),fons,top,.1,'Formigó','Formigó blanc')
        for p in line[::2]:
            if p[1] < 11.:
                f.box(p[0]-s*.02,p[1],fons+.24,.06,.09,.48,'Formigó blanc')
        for off in (.55,.98):
            ratlles(f,via,s*off,.6,1.2,.03,fons+.012)
        franja(f,via,s*1.38-.012,s*1.38+.012,fons+.012,'Blanc')
        franja(f,via,s*.14-.012,s*.14+.012,fons+.012,'Blanc')
        mur(f,[al_costat(p,s*.1) for p in (via if s < 0 else via[::-1])],fons,fons+.09,.03,'Formigó blanc')
    middle = [p[:2] for p in via if p[1] < 10.6]
    tanca(middle,fons+.03,.13,.13,rng,'Alzina')
    for p in middle[::2]:
        if rng.random() < .6:
            flors(p[0],p[1],fons+.13,rng,rng.choice((1,1,2,3)),4,.09)
    for level in (0.,anella):                              # both edges of the two decks
        for start in (0,180):
            line = [vora(a,level) for a in range(start,start+181,3)]
            line = [p for p in line if abs(desviament(*p)) < fossa+.3]
            mur(f,line if level == 0. else line[::-1],-.24,.15,.07,'Formigó blanc')
    mur(f,[(-11.2,11.2),(-7.,11.2)],-.24,.15,.07,'Formigó blanc')
    # Give the north portal a ceiling and a dark end behind the parapet.
    # From the lower tabs the eye used to see the distant park through it.
    f.box(-9.12,12.62,-.19,3.11,2.78,.18,'Formigó')
    f.box(-9.14,13.78,-.69,3.06,.09,1.02,'Negre')
    for u in (-10.31,-9.75,-8.51,-7.95):
        f.box(u,11.205,-.236,.24,.075,.038,'Lluerna')
        f.box(u,12.08,-.291,.21,.071,.038,'Lluerna')
    for d,panels in ((-40.4,((.42,'Blau',.6),(1.05,'Blau',.5))),(-3.4,((.4,'Blau',.56),(1.06,'Verd',.56)))):
        p = min(via,key=lambda q: abs(q[1]-d))
        g = f.child(p[0],p[1],fons,degrees(p[2])-90.)
        for u in (.12,1.42):
            g.tube((u,0.,0.),(u,0.,1.12),.022,'Alumini fosc',n=5)
        g.box(.77,0.,1.1,1.36,.05,.04,'Alumini fosc')
        for u,tone,w in panels:
            g.box(u,-.035,1.04,w,.02,.3,tone)
            for k in range(3):
                placa(g,u-.05*k*(k == 2),-.047,1.12-.075*k,w*(.7,.52,.36)[k],.026,'Blanc')
            g.box(u,-.034,1.04,w+.03,.018,.33,'Blanc')


camins = [([(-3.9,-28.6),(-2.9,-26.),(-2.7,-22.6),(-3.2,-19.2),(-3.,-15.6),(-3.8,-12.),(-5.6,-9.6)],.24), ([(-5.4,-18.9),(-3.2,-19.2)],.26), ([(-1.3,-22.6),(-2.8,-22.4)],.22), ([(-1.4,-14.8),(-3.,-15.3)],.22),
          ([(-9.6,-28.8),(-12.,-26.),(-13.2,-21.),(-13.1,-16.6),(-11.8,-11.8),(-9.8,-9.2)],.24), ([(-9.,-19.2),(-13.1,-19.3)],.26)]
rodones = [(-3.2,-19.2,1.12), (-3.35,-24.6,.8), (-3.4,-13.4,.85), (-11.1,-13.1,.95)]


def jardins(rng):
    """The gardens on both sides of the road: a walk under trees, a terrace and a lawn at the bottom."""
    area = -17.6,-34.,4.,-4.
    side = lambda x,d: np.abs(desviament(x,d))-fossa-.05
    def cami(x, d):
        s = np.full(np.shape(x),-9.)
        for line,half in camins:
            s = np.maximum(s,half-lluny(line,x,d))
        for a,b,r in rodones:
            s = np.maximum(s,r-np.hypot(x-a,d-b))
        return s
    baix = lambda x,d: np.minimum(-talus-.06-oval(x,d),side(x,d))
    mig = lambda x,d: np.minimum(np.minimum(-passeig-.06-oval(x,d),oval(x,d)+talus),side(x,d))
    pas_alt = lambda x,d: .17-np.abs(oval(x,d)+2.25)
    zona('Voreres • passeig',lambda x,d: np.minimum(np.minimum(-oval(x,d),oval(x,d)+passeig),side(x,d)),area,.3,vorera,'Panot rosa','Formigó blanc')
    zona('Gravel • terrassa',lambda x,d: np.minimum(mig(x,d),pas_alt(x,d)),area,.24,terrassa,'Sauló')
    zona('Continuous park • terrassa',lambda x,d: np.minimum(mig(x,d),-pas_alt(x,d)),area,.24,terrassa,'Gespa seca')
    zona('Gravel • jardí',lambda x,d: np.minimum(baix(x,d),cami(x,d)),area,.24,jardi,'Sauló')
    zona('Continuous park • jardí',lambda x,d: np.minimum(baix(x,d),-cami(x,d)),area,.24,jardi+.02,'Gespa')
    f = Frame('Murs • jardins')
    escales = (18,-24,160,205)
    for level,lo,hi in ((-passeig,terrassa-.04,vorera+.13),(-talus,jardi-.04,terrassa+.08)):
        for a in range(0,360,3):
            p, q = vora(a,level), vora(a+3,level)
            m, n = (abs(float(desviament(*r)))-fossa-.06 for r in (p,q))
            if max(m,n) <= 0. or any(abs((a+1.5-e+180)%360-180) <= 3. for e in escales):
                continue
            if min(m,n) < 0.:                              # end on the wall of the road
                r = tuple(u+m/(m-n)*(v-u) for u,v in zip(p,q))
                p, q = (p,r) if m > 0. else (r,q)
            mur(f,(p,q),lo,hi,.07,'Formigó blanc')
    for e in escales:                                      # steps down to the lawn
        a, b = vora(e,-passeig), vora(e,-passeig-1.)
        g = f.child(*a,0.,degrees(atan2(b[1]-a[1],b[0]-a[0]))-90.)
        for i in range(5):
            g.box(0.,.06+.12*i,vorera-.035-.068*i-.1,.72,.13,.2,'Formigó blanc')
        for i in range(5):
            g.box(0.,1.62+.12*i,terrassa-.035-.068*i-.1,.72,.13,.2,'Formigó blanc')
        for u in (-.38,.38):
            g.tube((u,0.,vorera+.17),(u,.62,terrassa+.17),.01,'Alumini',n=4)
            g.tube((u,1.6,terrassa+.17),(u,2.2,jardi+.17),.01,'Alumini',n=4)
    # A footbridge of wood and white steel over the road.
    p = min(via,key=lambda q: abs(q[1]+19.))
    g = Frame('Passera',p[0],p[1],0.,degrees(p[2])-90.)
    deck = [(2.5*(i/8-1.),jardi+.06+.46*(1.-(i/8-1.)**2)) for i in range(17)]
    for (u,z),(v,y) in zip(deck,deck[1:]):
        g.face([(u,-.28,z),(v,-.28,y),(v,.28,y),(u,.28,z)],'Fusta')
        for q in (-1,1):
            g.face([(u,q*.29,z-.07),(v,q*.29,y-.07),(v,q*.29,y+.02),(u,q*.29,z+.02)][::-q],'Fira blanc')
            g.tube((u,q*.28,z+.17),(v,q*.28,y+.17),.011,'Fira blanc',n=4)
            g.tube((u,q*.28,z),(u,q*.28,z+.17),.007,'Fira blanc',n=3)
    # A ball court in the left half, a playground and beds of flowers.
    g = f.child(-11.,-23.3,jardi+.03,8.)
    llosa(g,[(-1.05,-1.9),(1.05,-1.9),(1.05,1.9),(-1.05,1.9)],.03,'Cautxú',.05)
    g.face([(-.85,-1.65,.045),(.85,-1.65,.045),(.85,1.65,.045),(-.85,1.65,.045)],'Pista')
    for d in (-1.65,0.,1.65):
        g.box(0.,d,.05,1.7,.03,.006,'Blanc')
    for u in (-.85,.85):
        g.box(u,0.,.05,.03,3.3,.006,'Blanc')
    for q in (-1,1):
        g.tube((0.,q*1.78,.03),(0.,q*1.78,.5),.018,'Ferro',n=5)
        g.box(0.,q*1.7,.52,.3,.02,.2,'Blanc')
        g.tube((0.,q*1.6,.45),(0.,q*1.61,.45),.05,'Taronja',n=8)
    x, d, r = rodones[0]
    g = f.child(x,d,jardi+.01)
    g.face([(.95*cos(2*pi*i/28),.95*sin(2*pi*i/28),.012) for i in range(28)],'Cautxú')
    g.face([(.2+.42*cos(2*pi*i/20),.1+.36*sin(2*pi*i/20),.022) for i in range(20)],'Pista')
    for q in (-1,1):                                       # a climbing frame with a slide
        for t in (0.,.3):
            g.tube((-.3+q*.13,t,0.),(-.3+q*.13,t,.62),.014,'Blau',n=5)
    g.box(-.3,.15,.38,.3,.32,.025,'Fusta')
    g.shape([(-.45,-.03,.62),(-.15,-.03,.62),(-.15,.33,.62),(-.45,.33,.62),(-.3,.15,.8)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Vermell')
    g.shape([(-.4,0.,.39),(-.2,0.,.39),(-.2,-.62,.04),(-.4,-.62,.04)],[(3,2,1,0)],'Groc')
    g.line([(.2+.4*cos(pi*k/8),.1,.4*sin(pi*k/8)) for k in range(9)],.013,'Groc',n=4)
    g.line([(.2,.1+.4*cos(pi*k/8),.4*sin(pi*k/8)) for k in range(9)],.013,'Vermell',n=4)
    for x,d,r in rodones[1:]:
        g = f.child(x,d,jardi)
        g.tube((0.,0.,0.),(0.,0.,.1),.6*r,'Formigó blanc',n=24)
        g.tube((0.,0.,.09),(0.,0.,.11),.54*r,'Terra',n=24)
        for i in range(26):
            a, q = 2.39996*i, .5*r*sqrt((i+.5)/26)
            flors(x+q*cos(a),d+q*sin(a),jardi+.1,rng,(0,4,1,3)[int(3.99*(i+.5)/26)],2,.03)


# --- The foot of the towers ------------------------------------------------------------------

def metro(x, d, turn, label):
    """A glass entrance to line 9 with a flight of steps and the red diamond."""
    f = Frame('Metro',x,d,vorera,turn)
    f.box(0.,0.,.008,1.7,.78,.02,'Ombra')
    for i in range(6):
        f.box(-.62+.14*i,0.,.03-.012*i,.13,.6,.02,'Formigó')
    for q in (-1,1):
        f.box(0.,q*.37,.2,1.6,.02,.4,'Barana')
        f.box(0.,q*.37,.41,1.64,.035,.025,'Alumini')
        for i in range(5):
            f.box(-.78+.39*i,q*.37,.2,.022,.035,.4,'Alumini')
    f.box(.78,0.,.2,.02,.74,.4,'Barana')
    f.box(.42,0.,.44,.84,.86,.03,'Alumini')
    f.tube((-.92,-.3,0.),(-.92,-.3,.92),.016,'Alumini fosc',n=5)
    for y,flip in ((-.325,1),(-.275,-1)):
        f.face([(-.92,y,.82),(-.78,y,.96),(-.92,y,1.1),(-1.06,y,.96)][::flip],'Metro')
        placa(f,-.92,y-.004*flip,.96,.13,.045,'Blanc')
    f.light(label,(.3,0.,.34),7.,.1,'ffd2a0')


def castellers():
    """A tres de set on the esplanade. The pinya supports four rows of three, then the dosos and two climbers."""
    x,d = .72,-4.93
    f = Frame('Colla Jove',x,d,vorera+.007)
    rng = Random(2000)
    verd = '619443'
    def membre(g,h,pinya=False,casc=False):
        pell = rng.choice(('Pell','Pell','Pell fosca'))
        for s in (-1,1):
            g.tube((s*.087*h,0.,0.),(s*.06*h,0.,.486*h),.058*h,'Blanc',.074*h,n=5)
            g.tube((s*.126*h,0.,.733*h),(s*.19*h,-.121*h,.652*h),.049*h,verd,n=5)
            g.tube((s*.19*h,-.121*h,.652*h),(s*.19*h,-.36*h,(1.03 if pinya else .726)*h),.042*h,pell,n=5)
        g.tube((0.,0.,.46*h),(0.,0.,.8*h),.132*h,verd,.162*h,n=7)
        g.tube((0.,0.,.417*h),(0.,0.,.531*h),.142*h,'Goma',n=7)
        g.lump(0.,-.024*h,.881*h,.079*h,.079*h,.106*h,pell,n=6)
        g.lump(0.,-.012*h,.943*h,.094*h,.092*h,.079*h,'Marí' if casc else rng.choice(('Vermell','Cabell','Cabell clar')),n=6)
    for n,r in ((10,.235),(14,.402),(17,.559)):        # concentric rings facing the centre
        for i in range(n):
            a = 2*pi*(i+r)/n
            membre(f.child(r*cos(a),r*sin(a),0.,degrees(a)-90.),rng.uniform(.309,.371),True)
    z = 0.
    for h in (.402,.394,.384,.352):
        for i in range(3):
            a = pi*(2*i/3+.5)
            membre(f.child(.116*cos(a),.116*sin(a),z,degrees(a)-90.),h)
        z += .787*h
    for s in (-1,1):
        membre(f.child(.081*s,.0,z,-90.*s),.313,casc=True)
    z += .248
    # A crouch across the shoulders, then a raised hand at the summit.
    for s in (-1,1):
        f.tube((s*.097,0.,z),(s*.058,-.014,z+.086),.031,'Blanc',n=6)
        f.tube((s*.053,-.061,z+.09),(s*.106,.013,z+.129),.024,'Blanc',n=5)
    f.lump(0.,.022,z+.089,.103,.058,.055,verd,n=7)
    f.lump(-.094,-.018,z+.073,.041,.049,.046,'Marí',n=7)
    f.tube((0.,0.,z+.116),(0.,-.044,z+.257),.043,verd,n=7)
    f.lump(0.,-.053,z+.288,.032,.038,.045,'Pell',n=7)
    f.lump(0.,-.042,z+.311,.041,.041,.035,'Vermell',n=7)
    f.tube((-.034,-.035,z+.22),(-.094,.0,z+.122),.018,'Pell',n=6)
    f.tube((.031,-.032,z+.229),(.103,-.068,z+.377),.018,'Pell',n=6)
    f.lump(.103,-.068,z+.38,.023,.018,.035,'Pell',n=6)
    for i in range(29):
        a = 2*pi*i/29
        r = rng.uniform(.895,1.128)
        persona(f.child(r*cos(a),r*sin(a),0.,degrees(a)-90.),rng,.308)
    focus_llum((x-1.05,d-.95,1.63),(x,d,.57),22.,.36,'ffe0b9',1.22)


def esplanada(rng):
    """Flags, palms, benches, a café and the taxi rank between the towers and the avenue."""
    f = Frame('Esplanada',0.,0.,vorera)
    for i,(x,palette) in enumerate(((-2.7,('2a4f9e',)),(-1.95,('f3c52e','c8202c')*4+('f3c52e',)),(-1.2,('b8202a','f3c52e','f3c52e','b8202a')))):
        d = -4.2-.18*i
        f.tube((x,d,0.),(x,d,1.62),.016,'Alumini',.01,6)
        f.lump(x,d,1.64,.022,.022,.022,'Groc',n=6)
        tricolour('Bandera %d'%(i+1),x+.012,d,vorera+1.58,.56,palette,-.22)
    for x,d,turn in ((1.5,-3.4,8.),(2.5,-3.2,0.),(-.1,-2.3,20.),(6.9,-3.5,40.),(8.,-2.,70.),(7.9,1.6,95.)):
        g = f.child(x,d,0.,turn)                          # white planters with a seat round them
        loop = [(.55*cos(2*pi*i/18),.32*sin(2*pi*i/18)) for i in range(18)]
        for p,q in zip(loop,loop[1:]+loop[:1]):
            g.face([(*p,0.),(*q,0.),(*q,.13),(*p,.13)],'Fira blanc')
        g.face([(*p,.13) for p in loop],'Terra')
        for u in (-.27,.1,.34):
            mata(g.child(u,rng.uniform(-.06,.06),.1),.17,rng,rng.choice(('Alzina','Plàtan')),rng.choice((None,0,1,4)))
    for i,(x,d) in enumerate(((3.05,-4.7),(3.65,-5.1),(2.5,-5.2),(3.2,-5.7),(4.2,-4.6))):
        ombrella(f.child(x,d,0.,rng.uniform(0.,90.)),('Vermell','Beix')[i%2])
    f.light('Cafè',(3.2,-5.1,.4),6.,.1,'ffc27c')
    metro(.35,-6.6,38.,'Metro')
    metro(-5.75,-5.3,96.,'Metro nord')
    g = Frame('Troncs')
    for x,d,h in ((2.5,-9.1,1.45),(3.9,-8.4,1.6),(5.35,-7.7,1.4),(6.8,-6.9,1.55),(8.2,-6.1,1.45),(-.6,-8.,1.35),(8.9,-.2,1.3),(9.,3.6,1.4),(-1.2,3.6,1.5),(2.2,3.4,1.6)):
        palmera(g.child(x,d,vorera),h,rng)
        f.tube((x,d,0.),(x,d,.02),.17,'Terra',n=12)
    for i in range(7):
        banc(f.child(1.9+.98*i,-7.9+.5*i,0.,206.))
    for x,d,h,r in ((-4.7,5.6,1.,.44),(-3.1,6.8,1.15,.5),(-1.5,5.4,.95,.42),(.1,7.,1.2,.52),(1.7,5.8,1.,.45),(3.3,7.2,1.15,.5),(4.9,5.7,1.05,.46),(6.4,7.1,1.2,.52),(7.7,5.6,1.,.44),(-3.9,9.,1.1,.48),(-1.9,9.2,1.05,.46),(.6,9.1,1.15,.5),(2.9,9.3,1.,.45),(5.2,9.,1.15,.5),(7.4,9.2,1.05,.46)):
        arbre(g.child(x,d,vorera+.03,rng.uniform(0.,360.)),h*rng.uniform(.94,1.06),r,rng,rng.choice(('Plàtan','Plàtan','Alzina')))


def focus_llum(at, to, watts, size=.18, tint='ffc9a0', spread=1.5):
    """A floodlight at (x, d, z) aimed at another point, only on when it gets dark."""
    ob = lamp('Projector',xyz(*at),watts,size,tint,xyz(*to))
    ob.visible_glossy = False                              # no white spot in the glass
    data = ob.data
    data.spread = spread
    for frame,m in moments:
        key(data,'energy',watts*lighting[m][-1]*dict(evening=.12,day=0.,dawn=.4).get(m,1.),frame)


# --- The trade fair --------------------------------------------------------------------------

def pavello(name, x, d, w, l, h, waves, turn=5.):
    """A hall under a silver roof that rolls like the sea, with skylights and fields of solar panels."""
    z = min(town.ground(x,d-l/2),town.ground(x,d+l/2),vorera)
    f = Frame('Fira • '+name,x,d,town.ground(x,d)+.02,turn)
    nx, ny = 12*waves, 9
    def p(i, j):
        u, v = i/nx, j/ny
        return w*(u-.5),l*(v-.5),h+.16*sin(2*pi*waves*u+.9*sin(2.6*v))+.09*sin(4.6*v+2.*u)
    for i in range(nx):
        for j in range(ny):
            k = i%12
            mat = 'Cortina 4' if k == 0 and 0 < j < ny-1 else 'Placa solar' if 3 <= k <= 9 and k != 6 and j%3 and 0 < j < ny-1 else 'Fira plata'
            f.face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],mat)
    low = z-.4-town.ground(x,d)
    ring = [p(i,0) for i in range(nx+1)]+[p(nx,j) for j in range(1,ny+1)]+[p(i,ny) for i in range(nx-1,-1,-1)]+[p(0,j) for j in range(ny-1,0,-1)]
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        f.face([(*a[:2],a[2]-.34),(*b[:2],b[2]-.34),b,a],'Fira blanc')
        f.face([(*a[:2],low),(*b[:2],low),(*b[:2],b[2]-.34),(*a[:2],a[2]-.34)],'Cortina %d'%((2,2,4,2,1)[i%5]) if i%9 else 'Fira blanc')


def fira(rng):
    """The white front of the fair: a wave on flared legs over a pool, and the halls behind it."""
    f = Frame('Fira • entrada',19.6,11.,vorera,6.)
    w, n, bows, deep = 12.4, 78, 6, .75
    def rows(i):
        u = i/n
        t = (u*bows)%1. if i < n else 1.
        return w*(u-.5), 1.3*(1.-abs(2.*t-1.)**3.4)*(1.+.12*sin(7.*u+1.)), 1.86+.2*sin(2*pi*1.6*u+.6)
    for i in range(n):
        (a,lo,hi), (b,lp,hp) = rows(i), rows(i+1)
        f.face([(a,0.,lo),(b,0.,lp),(b,0.,hp),(a,0.,hi)],'Fira blanc')
        f.face([(b,0.,lp),(a,0.,lo),(a,deep,lo),(b,deep,lp)],'Fira blanc')
        f.face([(a,0.,hi),(b,0.,hp),(b,2.6,hp-.1),(a,2.6,hi-.1)],'Fira blanc')
        if i%2 == 0:
            c = rows(min(n,i+2))
            f.face([(a,deep,0.),(c[0],deep,0.),(c[0],deep,1.5),(a,deep,1.5)],rng.choice((vidres[5],cortina[5],cortina[4],cortina[1],vidres[3])))
    for s in (-1,1):
        f.box(s*(w/2-.03),1.33,.86,.06,2.58,1.72,'Fira blanc')
    for i in range(0,bows,2):
        f.light('Fira',(w*((i+.5)/bows-.5),.4,1.),11.,.15,'ffd8a8')
    loop = [p[:2] for p in suau([(14.2,7.9),(15.6,6.7),(17.4,7.3),(19.2,6.6),(21.2,7.4),(22.6,8.6),(21.2,9.7),(18.8,9.3),(16.6,9.9),(14.7,9.3)],.3,True)]
    c = [sum(p[k] for p in loop)/len(loop) for k in (0,1)]
    k, rounds = len(loop), 4
    points = [xyz(c[0]+(x-c[0])*r/rounds,c[1]+(d-c[1])*r/rounds,vorera+.025) for r in range(1,rounds+1) for x,d in loop]+[xyz(*c,vorera+.025)]
    # The phone's portrait picture ends beside this pond, and moving water has to show in both. So it lies still.
    quieta = material('Fjord').copy()
    quieta.name = 'Aigua quieta'
    mesh('Estany • Fira',points,[(j*k+i,j*k+k+i,j*k+k+(i+1)%k,j*k+(i+1)%k) for j in range(rounds-1) for i in range(k)]+[(i,(i+1)%k,rounds*k) for i in range(k)],[quieta],True)
    g = Frame('Estany • vora')
    mur(g,loop[::-1]+loop[-1:],vorera-.02,vorera+.07,.14,'Fira blanc')
    trunks = Frame('Troncs')
    for x,d,r in ((16.3,8.4,.42),(18.6,7.9,.36),(20.6,8.6,.46)):
        g.tube((x,d,0.),(x,d,.15),r,'Fira blanc',n=22)
        g.tube((x,d,.14),(x,d,.16),.9*r,'Gespa',n=22)
        palmera(trunks.child(x,d,.15),rng.uniform(1.1,1.35),rng,.56)
    for i in range(6):                                     # banners on masts
        x, d = 13.4+1.9*i, 5.3+.55*i-.1*(i > 3)
        if voral(x,d) < .4:
            continue
        g.tube((x,d,0.),(x,d,1.25),.014,'Alumini',n=5)
        g.box(x+.13,d,.9,.24,.012,.62,('Vermell','Blau','Taronja','Verd')[i%4])
        g.box(x+.13,d-.008,1.06,.16,.004,.1,'Blanc')
    for q in (('1',13.9,20.2,11.,10.4,1.7,3),('2',13.6,32.2,11.,10.4,1.8,3),('3',27.2,19.8,12.,12.,1.8,3),('4',26.6,34.,12.,12.4,1.9,3)):
        pavello('pavelló '+q[0],*q[1:])
    walk = Frame('Fira • passera')                         # the raised walk between the halls
    line = [(20.7,13.2),(20.4,20.),(20.1,28.),(19.8,41.)]
    for p,q in zip(suau(line,1.2),suau(line,1.2)[1:]):
        h, k = town.ground(*p[:2])+1.15, town.ground(*q[:2])+1.15
        for a,b,za,zb,mat in ((-.5,.5,.5,.5,'Fira blanc'),(-.44,-.44,0.,.46,'Cortina 5'),(.44,.44,0.,.46,'Cortina 5')):
            (x,d), (u,v), (e,m), (o,r) = al_costat(p,a), al_costat(p,b), al_costat(q,b), al_costat(q,a)
            walk.face([(x,d,h+za),(u,v,h+zb),(e,m,k+zb),(o,r,k+za)] if a != b else [(x,d,h+za),(o,r,k+za),(o,r,k+zb),(x,d,h+zb)],mat)
        walk.tube((*p[:2],h-1.4),(*p[:2],h),.05,'Fira blanc',.1,6)


# --- Blocks near the viewer ------------------------------------------------------------------

def moderna(f, w, l, floors, rng, sides=(0,1,2,3), s=.34):
    """A white block: long windows, wooden shutters, deep balconies and a garden on the roof."""
    h = .1+s*floors
    f.box(0.,0.,h/2-.1,w,l,h+.2,'Fira blanc')
    for k in sides:
        a, u, v, width = ((0.,0.,-l/2,w),(90.,w/2,0.,l),(180.,0.,l/2,w),(270.,-w/2,0.,l))[k]
        g, n = f.child(u,v,0.,a), max(2,round(width/.52))
        p = width/n
        for j in range(floors):
            z = .1+s*j
            for i in range(n):
                x = width*((i+.5)/n-.5)
                r = rng.random()
                placa(g,x,-.006,z+.15,.84*p,.24,'Fusta' if r < .24 else vidre(rng))
                if r > .7:
                    placa(g,x+.2*p,-.012,z+.15,.42*p,.24,'Fusta')
            if j:
                g.box(0.,-.09,z,width*.97,.18,.035,'Fira blanc')
                g.box(0.,-.176,z+.08,width*.97,.01,.12,'Barana')
    f.box(0.,0.,h+.01,w-.06,l-.06,.02,'Estuc gris')
    for u,v,a,b in ((0.,-l/2+.02,w,.04),(0.,l/2-.02,w,.04),(-w/2+.02,0.,.04,l-.08),(w/2-.02,0.,.04,l-.08)):
        f.box(u,v,h+.06,a,b,.12,'Fira blanc')
    n = max(2,round(max(w,l)/1.1))
    for i in range(n):
        t = (i+.5)/n-.5
        x, d = (t*w,0.) if w > l else (0.,t*l)
        r = rng.random()
        if r < .3:
            f.box(x,d,h+.15,.4,.44,.3,'Fira blanc')
            f.box(x,d,h+.31,.46,.5,.025,'Zinc')
        elif r < .62:
            for q in (-.24,0.,.24):
                f.shape([(x-.32,d+q-.1,h+.04),(x+.32,d+q-.1,h+.04),(x+.32,d+q+.08,h+.13),(x-.32,d+q+.08,h+.13)],[(0,1,2,3)],'Placa solar')
        else:
            f.box(x,d,h+.03,.8,.8,.025,'Fusta')
            ombrella(f.child(x-.12,d,h+.04),rng.choice(('Blanc','Beix','Taronja')))
            for q in (-.32,.32):
                mata(f.child(x+q,d+.32,h+.03),.13,rng,'Alzina',rng.choice((None,1,4)))


def illa_blanca(rng):
    """White flats round a courtyard with a pool, open towards the viewer."""
    f = Frame('Cases • illa blanca',9.6,-25.4,vorera,7.)
    solar(9.6,-25.4,.1,.4,9.1,8.1,7.)
    moderna(f.child(-3.4,.6),2.1,7.6,4,rng)
    moderna(f.child(3.6,.4),2.1,8.,4,rng)
    moderna(f.child(.1,3.43),4.84,2.,5,rng,(0,2))
    llosa(f,[(-2.3,-3.6),(2.5,-3.6),(2.5,2.36),(-2.3,2.36)],.03,'Gespa',.06)
    llosa(f,[(-1.6,-2.),(1.9,-2.),(1.9,.5),(-1.6,.5)],.05,'Panot clar',.05)
    loop = [(-1.,-1.5),(1.3,-1.5),(1.3,-.2),(-1.,-.2)]
    f.face([(x,d,.062) for x,d in loop],'Piscina')
    for x,d,tone in ((-1.3,.25,'Taronja'),(-.6,.28,'Blanc'),(.1,.25,'Blau clar'),(.8,.28,'Blanc'),(1.62,-.5,'Groc')):
        f.box(x,d,.09,.34,.14,.02,tone)
        f.box(x-.14,d,.12,.08,.14,.06,tone)
    for x,d in ((-1.95,-1.6),(2.2,-2.6),(2.2,1.3)):
        palmera(f.child(x,d,.02),rng.uniform(1.,1.3),rng,.54)
    for x,d in ((-1.9,1.1),(-1.7,-3.),(-.5,1.5),(1.,1.6)):
        arbre(f.child(x,d,.02),rng.uniform(.7,.85),.34,rng,'Alzina',5)
    ombrella(f.child(1.6,.2,.05),'Taronja')
    f.light('Piscina',(.1,-.8,.6),9.,.2,'9fe6ee')


def placeta(rng):
    """A small square in front of the old houses: planes, a café, a kiosk, a pergola and benches."""
    f = Frame('Placeta',4.7,-48.6,vorera,7.)
    for i,(x,d) in enumerate(((-2.7,2.6),(-1.9,2.2),(-2.7,1.8),(-1.1,2.7),(-1.2,1.9),(-2.,1.4),(-.4,2.3))):
        ombrella(f.child(x,d,0.,rng.uniform(0.,90.)),('Tendal','Tendal','Taronja')[i%3])
    g = f.child(1.5,2.3,0.,-10.)                              # a kiosk with a pointed roof
    g.tube((0.,0.,0.),(0.,0.,.36),.3,'Verd',n=8)
    g.tube((0.,0.,.16),(0.,0.,.3),.306,'Vidre 5',n=8)
    g.tube((0.,0.,.36),(0.,0.,.4),.42,'Tendal',n=8)
    g.tube((0.,0.,.4),(0.,0.,.56),.4,'Tendal',.05,8)
    llosa(f,[(.9*cos(2*pi*i/26)-.1,.9*sin(2*pi*i/26)-1.) for i in range(26)],.09,'Formigó blanc')   # a round bed
    f.face([(.8*cos(2*pi*i/26)-.1,.8*sin(2*pi*i/26)-1.,.1) for i in range(26)],'Gespa')
    for i in range(44):
        a, q = 2.39996*i, .7*sqrt((i+.5)/44)
        flors(*pla(f.p(-.1+q*cos(a),-1.+q*sin(a),0.)),vorera+.09,rng,(4,1,0,0)[int(3.99*(i+.5)/44)],2,.03)
    palmera(f.child(-.1,-1.,.1),1.5,rng)
    g = f.child(2.6,-.9,0.,78.)                               # a pergola under bougainvillea
    for u in (-.9,-.3,.3,.9):
        for v in (-.22,.22):
            g.tube((u,v,0.),(u,v,.42),.014,'Ferro blanc',n=4)
        g.box(u,0.,.43,.025,.6,.03,'Fusta')
    for i in range(7):
        g.box(0.,-.27+.09*i,.455,2.1,.02,.02,'Fusta')
    vine = g.child(name='Crown clusters • mates')
    first = len(vine.parts.faces)
    for i in range(9):
        floc(vine,-.95+.24*i,rng.uniform(-.16,.16),.5,.2,.09,'Alzina',3,rng,6)
        for _ in range(6):
            leaf(vine,(-.95+.24*i+rng.gauss(0.,.1),rng.uniform(-.28,.28),.57),.08,.05,rng.uniform(0.,6.),.02,'Flor 6')
    vine.finish_crown(first)
    for x,d,h,r in ((-3.3,.5,1.1,.52),(-3.2,-.9,1.15,.54),(-2.5,-2.3,1.15,.56),(-1.2,-2.9,1.1,.52),(.4,-2.8,1.15,.55),(1.9,-2.6,1.1,.52),(3.3,-2.3,1.1,.52),(3.4,.9,1.15,.55),(3.1,2.4,1.05,.5),(.4,2.9,1.,.46),(1.1,.5,1.05,.5),(-1.5,.6,1.05,.5)):
        f.tube((x,d,0.),(x,d,.02),.17,'Terra',n=12)
        arbre(f.child(x,d,0.,rng.uniform(0.,360.)),h,r,rng,'Plàtan',7,'Plane trees • placeta')
    for x,d,turn in ((-1.4,-1.3,-70.),(1.2,-1.3,80.),(-.1,-2.2,0.),(-.1,.2,180.)):
        banc(f.child(x,d,0.,turn))
    f.light('Terrassa',(-1.8,2.1,.42),9.,.12,'ffc27c')


def pla(p):
    """World point to (x, d)."""
    o, a, b = xyz(0.,0.,0.), xyz(1.,0.,0.), xyz(0.,1.,0.)
    q = p-o
    return q.dot(a-o),q.dot(b-o)


def davant(rng):
    """The blocks at the bottom of the frame: flats with green awnings, older houses, brick slabs on lawns."""
    street = lambda name,x0,x1,d,l,floors,turn=7.1,**look: rengle('Cases • '+name,x0,x1,d,l,floors,rng,turn=turn,sides=True,**look)
    street('Can Serra',.95,13.3,-41.65,2.5,(7,6,8,7,6,8,7))
    street('Can Serra dins',1.3,13.6,-35.9,2.3,(4,5,4,3,5),shops=False,fine=False)
    street('Can Serra est',16.6,26.,-41.7,2.5,(6,7,5,8))
    street('Can Serra est dins',17.,26.,-36.2,2.4,(5,4,6),fine=False)
    street('illa est',18.3,25.6,-28.3,2.4,(5,6,4,6))
    street('illa est dins',18.4,25.6,-22.,2.4,(6,5,7),fine=False)
    street('placeta est',9.9,13.6,-53.2,2.3,(4,5))
    street('placeta est dins',10.,13.4,-48.2,2.2,(5,4,6))
    street('Centre',.9,12.9,-58.6,2.5,(3,2,3,2,3,2))
    street('Centre est',15.6,25.,-52.6,2.4,(4,3,5,4))
    street('Centre est sud',15.4,25.,-59.4,2.4,(3,2,3,3))
    slab = dict(turn=-4.6,tone=('Totxo','Estuc crema'),cloth='Tendal',shops=False,tiled=False)
    for name,x0,x1,d,floors in (('Gornal 1',-15.6,-9.9,-44.6,(6,)),('Gornal 2',-24.6,-18.2,-45.2,(6,)),('Gornal 3',-14.6,-9.6,-54.6,(5,)),('Gornal 4',-23.6,-17.,-55.2,(6,))):
        f = Frame('Cases • '+name,0.,0.,vorera)
        solar(.5*(x0+x1),d,0.,.85,x1-x0,1.7,slab['turn'])
        pisos(f.child(.5*(x0+x1),d,0.,slab['turn']),x1-x0,1.7,floors[0],rng,2,.33,slab['tone'] if name[-1] in '13' else ('Estuc crema','Estuc blanc'),'Tendal',False)


def torres(rng):
    """The ring of towers round the square."""
    torre('totxo',-18.9,-27.2,2.7,2.3,6.7,19,5,'totxo','Totxo',-4.,3)
    torre('bandes',-19.4,-13.4,2.5,2.4,7.5,22,5,'bandes','Fira blanc',4.,5)
    torre('vidre',-16.2,-1.6,2.5,2.4,8.3,25,7,'vidre','Alumini fosc',-3.,7)
    torre('graella',-14.8,5.9,2.5,2.3,7.4,21,6,'graella','Fira blanc',5.,9)
    torre('oest',-24.6,-8.6,2.6,2.3,6.9,20,5,'graella','Estuc crema',3.,13)
    torre('oest 2',-21.8,5.,2.4,2.4,6.3,18,5,'totxo','Totxo clar',-3.,15)
    torre('lames',12.1,4.6,2.3,2.2,7.7,22,6,'lames','Blanc',-4.,11)
    torre('fulles',20.9,.2,2.7,2.1,8.7,24,8,'fulles','Fira blanc',12.,17)


# --- The old quarter behind the square -------------------------------------------------------

def fabrica(rng):
    """A brick mill, now studios: arched windows, a saw-tooth shed with roof lights and a tall chimney."""
    f = Frame('Fàbrica',-.75,14.35,town.ground(0.,16.),2.)
    w, l, floors, s = 3.6,2.3,3,.45
    h = .1+s*floors
    f.box(0.,l/2,h/2-.2,w,l,h+.4,'Totxo clar')
    n = 8
    for i in range(n+1):
        f.box(w*(i/n-.5),-.02,h/2,.06,.05,h,'Estuc crema')
    for j in range(floors+1):
        f.box(0.,-.025,.08+s*j,w+.03,.06,.05,'Estuc crema')
        for i in range(n if j < floors else 0):
            x, y = w*((i+.5)/n-.5), .15+s*j
            for r,k,mat in ((.145,-.006,'Estuc crema'),(.115,-.012,vidre(rng,rng.random() < .5))):
                f.face([(x-r,k,y),(x+r,k,y),*((x+r*cos(pi*q/6),k,y+.2+(r-.02)*sin(pi*q/6)) for q in range(7))],mat)
            f.box(x,-.018,y+.14,.012,.012,.28,'Ferro blanc')
            f.box(x,-.018,y+.2,.21,.012,.012,'Ferro blanc')
    for q in (-1,1):
        g = f.child(q*w/2,l/2,0.,90.*q)
        for j in range(floors):
            for i in range(5):
                placa(g,l*((i+.5)/5-.5),-.01,.32+s*j,.22,.28,vidre(rng,True))
    teulada(f,w,l,h+.03,.42,'Estuc crema','Totxo clar')
    for i in range(5):
        g = f.child(w/2+.32+.6*i,.15)
        g.shape([(-.3,0.,-.2),(.3,0.,-.2),(.3,0.,.62),(-.3,0.,1.02),(-.3,2.4,-.2),(.3,2.4,-.2),(.3,2.4,.62),(-.3,2.4,1.02)],[(0,1,2,3),(5,4,7,6),(1,5,6,2)],'Totxo clar' if i%2 else 'Estuc rosa')
        g.face([(-.3,0.,1.02),(.3,0.,.62),(.3,2.4,.62),(-.3,2.4,1.02)],'Teula')
        g.face([(-.3,2.4,.64),(-.3,0.,.64),(-.3,0.,1.02),(-.3,2.4,1.02)],'Cortina 5')
        placa(g,0.,-.012,.26,.3,.4,vidres[5] if i%2 else 'Verd')
    chimney(Frame('Xemeneia',2.35,17.3,town.ground(2.35,17.3)),3.7)


def chimney(f, h, r=.17):
    """A round brick stack on an octagonal foot."""
    f.tube((0.,0.,-.3),(0.,0.,.18*h),1.45*r,'Totxo',1.3*r,8)
    f.tube((0.,0.,.18*h),(0.,0.,.2*h),1.5*r,'Totxo clar',1.4*r,8)
    f.tube((0.,0.,.2*h),(0.,0.,.94*h),1.12*r,'Totxo',.72*r,14)
    for i in range(4):
        z = h*(.34+.15*i)
        q = r*(1.12-.4*(z/h-.2)/.74)
        f.tube((0.,0.,z),(0.,0.,z+.02),q*1.06,'Ferro',q*1.06,14)
    for a,b,p,q,mat in ((.93,.95,.8,.98,'Totxo clar'),(.95,.975,.98,.98,'Totxo clar'),(.975,1.,.84,.8,'Totxo fosc')):
        f.tube((0.,0.,a*h),(0.,0.,b*h),p*r,mat,q*r,14)


def barri_vell(rng):
    """The first streets of Santa Eulàlia: flats with awnings, tanks and washing."""
    floor = Frame('Voreres • barri')
    for i in range(34):
        a, b = 13.55+.5*i, 14.05+.5*i
        (p,q) = town.ground(0.,a)-.01, town.ground(0.,b)-.01
        for x0,x1,mat in ((-34.,-11.,'Panot'),(-11.,-7.4,'Asfalt' if i < 2 else 'Panot'),(-7.4,36.,'Panot')):
            h = .046 if mat == 'Asfalt' else 0.
            floor.face([(x0,a,p+h),(x1,a,p+h),(x1,b,q+h),(x0,b,q+h)],mat if i%7 or h else 'Asfalt clar')
    for k,(d,l,floors) in enumerate(((14.3,1.9,(4,3,5,4,3,6,4)),(17.5,1.9,(5,4,6,4,5,3,6)),(20.9,1.9,(4,6,5,7,4,5)),(24.4,2.,(6,4,5,7,5,4,8)))):
        s, z = .33*town.size(d+1.), town.ground(0.,d+.5)
        for part,x0,x1 in (('oest',-33.,-11.7),('est',-6.9,-2.6 if k == 0 else 7.8),('mur',5.2,8.),('nord',8.2,12.6)):
            if part == 'mur' and k or part == 'nord' and k > 2:
                continue
            f = Frame(f'Cases • Santa Eulàlia {k+1} {part}',0.,d+(1.6 if part == 'mur' else 0.),z,rng.uniform(-1.5,1.5))
            x, i = x0, rng.randrange(6)
            while x < x1-.8:
                w = min(rng.uniform(1.3,2.3),x1-x)
                if x1-x-w < .9:
                    w = x1-x
                if not (k == 1 and x < 2.75 and x+w > 1.95):          # room for the chimney
                    n = floors[i%len(floors)]
                    pisos(f.child(x+w/2,0.),w-.004,l,n,rng,2,s,tiled=n < 5 and rng.random() < .45,fine=k < 2,shops=k == 0)
                x, i = x+w+(.6 if rng.random() < .14 else 0.), i+1


def mercat(rng):
    """The weekly market: two rows of stalls under striped canopies beside the avenue."""
    f = Frame('Mercat')
    line = [p for p in joan_carles if 5.4 < p[0] < 13.4]
    for i,p in enumerate(line[::1]):
        for k,off in enumerate((2.1,3.15)):
            if (i*3+k)%7 == 6:
                continue
            x, d = al_costat(p,off)
            g = f.child(x,d,vorera,degrees(p[2]))
            for u in (-.23,.23):
                for v in (-.16,.16):
                    g.tube((u,v,0.),(u,v,.3),.008,'Ferro blanc',n=3)
            tone = ('Vermell','Tendal','Taronja','Blau','Verd','Groc')[(i+2*k)%6]
            for side in (-1,1):
                for j in range(4):
                    a, b = -.27+.135*j, -.27+.135*(j+1)
                    g.face([(a,0.,.42),(b,0.,.42),(b,side*.24,.3),(a,side*.24,.3)][::-side],tone if j%2 else 'Blanc')
            g.box(0.,-.02,.13,.44,.24,.03,'Fusta')
            for j in range(4):
                g.box(-.165+.11*j,-.02,.16,.095,.2,.05,rng.choice(('Vermell','Taronja','Groc','Verd','Lila','Rosa')))
            if rng.random() < .8:
                persona(g.child(rng.uniform(-.15,.15),(.3 if k else -.3),0.,rng.uniform(0.,360.)),rng)


# --- Traffic, lamps and people ----------------------------------------------------------------

def punt(line, d):
    return min(line,key=lambda p: abs(p[1]-d))


def transit(rng):
    """Traffic on the right-hand side of every road."""
    f = Frame('Trànsit')
    def at(p, off, z=.0, away=True):
        x, d = al_costat(p,off)
        return f.child(x,d,z,degrees(p[2])+(0. if away else 180.))
    taken = []
    for lane,start,step in ((.35,-63.,6.1),(.77,-60.,5.2),(1.2,-61.6,6.7)):
        for away in (True,False):
            d = start+(0. if away else 2.3)
            while d < 11.:
                p = punt(via,d)
                kind = rng.random()
                g = at(p,lane if away else -lane,fons+.01,away)
                if lane > 1. and kind < .3:
                    camio(g,rng.choice(('Blanc','Blau clar','Taronja','Blanc')))
                elif lane > 1. and kind < .45:
                    autobus(g)
                else:
                    cotxe(g,rng.uniform(.44,.5),rng.choice(pintura),rng.random() < .2,kind > .92)
                d += step*rng.uniform(.75,1.3)
    def carrer(line, off, places, away=True, z=.01, taxi=False, van=.2):
        for t in places:
            i = min(len(line)-1,max(0,round(t*(len(line)-1))))
            p = line[i]
            cotxe(at(p,off,z,away),rng.uniform(.44,.49),rng.choice(pintura),rng.random() < van,taxi)
    jc = [p for p in joan_carles if 3. < p[0] < 30.]
    carrer(jc,.42,(.2,.44,.62,.83))
    carrer(jc,-.42,(.3,.52,.92),False)
    carrer(jc,-.95,(.16,.185,.21,.235,.26),False,taxi=True)
    carrer(jc,.95,(.36,.39,.415,.5,.525,.55,.7,.73,.76,.79),van=.1)
    autobus(at(jc[round(.31*len(jc))],.42))
    autobus(at(jc[round(.7*len(jc))],-.42,away=False))
    ring = [(*vora(a,anella/2),0.) for a in range(0,360,2)]
    ring = [(x,d,atan2(ring[(i+1)%180][1]-d,ring[(i+1)%180][0]-x)) for i,(x,d,_) in enumerate(ring)]
    for a in (8,52,118,150,176,214,246,292,318,340):          # round the square, against the clock
        p = ring[a//2]
        if a in (118,292):
            autobus(at(p,.28))
        else:
            cotxe(at(p,rng.choice((-.3,.3))),rng.uniform(.44,.49),rng.choice(pintura),rng.random() < .2,a in (52,214))
    south = [p for p in via if -64. < p[1] < -34.4]
    north = [p for p in via if -3. < p[1] < 11.]
    for k in range(44):                                       # parked along the side roads
        p = south[round(k*(len(south)-1)/43)]
        for s in (-1,1):
            if rng.random() < .82 and voral(*al_costat(p,s*3.3)) > .05:
                cotxe(at(p,s*2.72,.01,s > 0),rng.uniform(.43,.48),rng.choice(pintura),rng.random() < .15)
    for d in (-58.,-51.,-46.5,-39.):
        cotxe(at(punt(south,d),2.05,.01),.47,rng.choice(pintura))
        cotxe(at(punt(south,d+3.),-2.05,.01,False),.47,rng.choice(pintura))
    autobus(at(punt(south,-54.),-2.05,.01,False))
    for d in (-1.,6.):
        cotxe(at(punt(north,d),1.95,.01),.47,rng.choice(pintura))
        cotxe(at(punt(north,d+2.),-2.2,.01,False),.47,rng.choice(pintura))
    for i in range(34):                                       # the avenue beyond, up to the first bend
        p = punt(eix,15.+1.35*i)
        k, z = town.size(p[1]), town.ground(p[0],p[1])+.09
        for away in (True,False):
            x, d = al_costat(p,(.32 if i%2 else .72)*k*(1 if away else -1))
            if rng.random() < .8:
                cotxe(f.child(x,d,z,degrees(p[2])+(0. if away else 180.)),.47*k,rng.choice(pintura),rng.random() < .2)
    for line,half in carrers[1:]:                             # one car on the move and a row at the kerb
        way = suau([p for p in line],.56)
        for i,p in enumerate(way):
            x, d = al_costat(p,half-.2)
            lane = lens.reach(d)+1.5
            if abs(p[0]) > lane or float(voral(*al_costat(p,half+.12))) < .04 or oval(p[0],p[1]) < anella+.6 or abs(desviament(p[0],p[1])) < 3.6:
                continue
            if rng.random() < .55:
                cotxe(f.child(x,d,.01,degrees(p[2])),rng.uniform(.43,.48),rng.choice(pintura),rng.random() < .15)
            if i%17 == 8:
                cotxe(f.child(*al_costat(p,-.18),.01,degrees(p[2])+180.),.47,rng.choice(pintura))


def marques():
    """Paint on the roads."""
    f = Frame('Road bed • marques')
    ratlles(f,[p for p in joan_carles if 3.4 < p[0] < 34.],0.,.6,.6)
    ring = [vora(a,anella/2) for a in range(0,360,2)]
    ring = [(x,d,atan2(ring[(i+1)%180][1]-d,ring[(i+1)%180][0]-x)) for i,(x,d) in enumerate(ring)]
    ratlles(f,ring,0.,.5,.7)
    for s,a,b in ((1,-66.,-34.),(-1,-66.,-34.)):
        franja(f,[p for p in via if a < p[1] < b],s*2.4-.015,s*2.4+.015,.02,'Blanc')
    for x,d,turn,width,length in ((3.6,-13.1,117.,2.1,.5),(9.2,-9.9,117.,2.1,.5),(10.,-8.5,5.,1.1,.4),(-2.9,-33.8,7.,1.1,.4),(-2.9,-32.,97.,1.2,.4),(-1.7,-9.2,-40.,1.2,.5),(2.5,-22.6,75.,1.2,.5),(14.,-31.,7.,1.2,.5),(-17.4,-16.6,97.,1.2,.5),(-1.6,-43.2,97.,1.2,.4),(6.,-42.4,97.,1.2,.5)):
        pas(f,x,d,turn,width,length)


def enllumenat():
    """Street lamps. Every other one is a real light, the rest are only bright heads."""
    f = Frame('Fanals')
    W = 32.
    k = 0
    for d in (-62.5,-57.5,-52.5,-47.5,-42.5,-37.5,-3.,1.8,6.6):
        p = punt(via,d)
        for s in (-1,1):
            x, y = al_costat(p,s*(fossa+.22))
            fanal(f.child(x,y,0.,degrees(p[2])-90.),1.,(-s,s),2.6*W if (k+(s > 0))%2 or d > -4. else 0.)
        k += 1
    for i,a in enumerate(range(0,360,18)):                    # round the oval
        x, d = vora(a,-.22)
        if abs(desviament(x,d)) > fossa+.5:
            u, v = vora(a,.5)
            fanal(f.child(x,d,vorera,degrees(atan2(v-d,u-x))),.86,(-1,1),W if i%2 == 0 else 0.)
    for i,p in enumerate([p for p in joan_carles if 3.6 < p[0] < 27.][::5]):
        for s in (-1,1):
            x, d = al_costat(p,s*1.42)
            if float(voral(x,d)) > .1:
                fanal(f.child(x,d,vorera,degrees(p[2])+90.*s),.86,(1,),W if (i+(s > 0))%2 else 0.)
    for x,d,turn,power in ((-6.05,2.6,180.,1),(-6.3,8.4,180.,1),(1.2,2.7,0.,0),(8.9,2.,0.,1),(8.95,7.6,0.,0),(-1.9,-5.7,30.,1),(6.,-4.4,30.,1),(3.9,-7.,30.,0),(1.3,-1.9,0.,0),
                           (10.6,1.6,180.,1),(10.6,8.,180.,0),(13.9,-1.4,20.,1),(17.,5.2,20.,1),(23.4,5.8,20.,0),(3.,10.6,90.,1),(-3.4,10.6,90.,0),(7.6,10.6,90.,0),(-12.6,10.7,90.,1),(-18.4,10.7,90.,0),
                           (2.,-41.95,-90.,1),(5.4,-41.5,-90.,0),(9.,-41.1,-90.,1),(12.4,-40.65,-90.,0),(3.7,-43.65,90.,0),(7.2,-43.2,90.,1),(1.,-46.6,0.,1),(8.2,-46.,180.,1),(7.4,-50.6,180.,0),(1.2,-51.6,0.,1),(5.2,-30.75,-90.,0),(10.8,-30.,-90.,1),
                           (15.,-24.6,0.,1),(15.5,-18.,0.,0),(3.85,-21.4,180.,1),(-11.6,-37.4,-90.,1),(-17.8,-38.6,-90.,0),(-12.2,-50.2,-90.,1),(-18.4,-50.6,-90.,0),(-17.9,-31.,0.,0),(-18.6,-21.,90.,1),(-17.6,-7.2,0.,1),(-18.4,-4.4,90.,0)):
        fanal(f.child(x,d,vorera,turn),.82,(1,),W if power else 0.)
    for x,d in ((-4.35,-20.3),(-2.45,-14.4),(-3.6,-25.9),(-9.9,-21.2),(-12.3,-15.2),(-10.3,-26.)):       # down in the gardens
        fanal(f.child(x,d,jardi,40.),.7,(1,),.8*W)


def arbrat(rng):
    """Trees along the roads and in the gardens."""
    f = Frame('Troncs')
    def planta(x, d, kind, k=1., room=.35):
        z = sol(x,d)
        if abs(x) > lens.reach(d)+2. or z == fons or (oval(x,d) > anella and voral(x,d) < .16):
            return
        g = f.child(x,d,z,rng.uniform(0.,360.))
        k *= rng.uniform(.9,1.1)
        if kind == 'palmera':
            palmera(g,1.35*k,rng)
        elif kind == 'pi':
            pi_pinyer(g,1.35*k,.6*k,rng)
        elif kind == 'xicranda':
            arbre(g,1.05*k,.5*k,rng,'Xicranda',6,'Crown clusters • xicrandes',.8)
        elif kind == 'mata':
            mata(g,.2*k,rng,'Alzina',rng.choice((None,None,0,1,2,6)))
        else:
            arbre(g,1.1*k,.46*k,rng,kind)
    for i,a in enumerate(range(4,364,9)):                     # the walk round the garden
        x, d = vora(a,-1.02)
        if abs(desviament(x,d)) > fossa+.6 and all(abs((a-e+180)%360-180) > 5. for e in (18,-24,160,205)):
            planta(x,d,'palmera' if i%4 == 0 else 'Plàtan',.9)
    for a in range(0,360,7):                                  # shrubs and pines on the terrace
        s = rng.uniform(-2.95,-2.65) if rng.random() < .6 else rng.uniform(-1.9,-1.65)
        x, d = vora(a+rng.uniform(-2.,2.),s)
        if abs(desviament(x,d)) > fossa+.4 and all(abs((a-e+180)%360-180) > 6. for e in (18,-24,160,205)):
            planta(x,d,'mata' if rng.random() < .75 else 'Alzina',1. if rng.random() < .75 else .62)
    for a in range(0,360,3):                                  # a hedge above the lower wall, and drifts of flowers
        p, q = vora(a,-talus+.2), vora(a+3,-talus+.2)
        if min(abs(desviament(*p)),abs(desviament(*q))) > fossa+.3 and all(abs((a+1.5-e+180)%360-180) > 4. for e in (18,-24,160,205)):
            if a%60 < 42:
                tanca((p,q),terrassa,.13,.13,rng)
            elif a%6 == 0:
                flors(*vora(a,-talus+.3),terrassa,rng,(1,0,4,2,6,3)[a//60],9,.14)
    for x,d,tone in ((-4.7,-21.7,4),(-4.2,-17.9,0),(-1.6,-19.2,1),(-2.,-23.8,2),(-4.9,-25.9,1),(-2.2,-15.6,4),(-4.4,-11.6,0),(-9.4,-20.2,4),(-12.4,-20.4,1),(-9.6,-15.3,0),(-12.6,-15.,4),(-10.2,-26.8,1),(-9.6,-11.3,2)):
        flors(x,d,jardi+.02,rng,tone,14,.24)
    for x,d,kind,k in ((-4.9,-23.6,'Alzina',.8),(-1.55,-22.1,'Plàtan',.8),(-4.75,-18.1,'Plàtan',.85),(-1.45,-16.2,'Alzina',.8),(-2.3,-11.9,'Plàtan',.85),(-4.3,-9.7,'palmera',.8),(-4.4,-28.3,'palmera',.8),(-2.3,-26.7,'palmera',.85),(-13.,-22.6,'Alzina',.8),(-9.4,-18.1,'Plàtan',.8),
                       (-12.2,-11.9,'palmera',.9),(-9.3,-24.6,'palmera',.9),(-12.2,-26.8,'Alzina',.8),(-10.6,-18.,'palmera',.85),(-9.6,-9.9,'Alzina',.8),(-1.75,-20.9,'xicranda',1.05),(-1.7,-17.6,'xicranda',1.1),(-4.6,-20.9,'xicranda',.95),(-4.7,-16.6,'xicranda',1.),(-1.9,-24.6,'pi',.95),(-4.7,-24.9,'pi',1.05),(-4.55,-22.8,'palmera',.9),(-1.95,-13.6,'pi',1.),
                       (-4.8,-14.4,'palmera',1.),(-4.9,-12.2,'xicranda',.95),(-3.3,-10.8,'Plàtan',.9),(-5.,-27.2,'xicranda',.95),(-3.1,-27.9,'Plàtan',.8),
                       (-9.6,-21.6,'pi',1.05),(-12.9,-24.,'pi',.95),(-12.6,-18.,'xicranda',1.05),(-9.5,-16.6,'pi',1.1),(-11.7,-16.,'pi',.9),(-9.7,-13.4,'xicranda',1.),(-12.7,-13.9,'Plàtan',.9),(-10.9,-10.4,'Plàtan',.9),(-9.3,-26.6,'Plàtan',.9),(-10.9,-27.3,'xicranda',.9)):
        planta(x,d,kind,k)
    for a,b in ((-68.,-34.6),(-3.2,10.8)):                    # flowering hedges on the parapet
        for s in (-1,1):
            line = [al_costat(p,s*(fossa+.36))[:2] for p in via if a < p[1] < b]
            tanca(line,.0,.15,.13,rng,'Plàtan')
            for x,d in line[::1]:
                if rng.random() < .5:
                    flors(x,d,.09,rng,rng.choice((1,6,1,2)),3,.08)
    for i in range(24):                                       # both sides of the sunken road
        d = -66.+1.35*i
        for s in (-1,1):
            x, y = al_costat(punt(via,d),s*3.42)
            planta(x,y,'palmera' if i%5 == 2 else 'Plàtan',1.)
    for i,p in enumerate([p for p in joan_carles if 4.6 < p[0] < 30.][::3]):
        for s in (-1,1):
            x, y = al_costat(p,s*1.75)
            if s > 0 or x > 10.8:
                planta(x,y,'palmera' if i%2 == 0 else 'Plàtan',.95)
    for line,s,step,kind in ((carrers[1][0],1,1.6,'Plàtan'),(carrers[2][0],1,1.5,'Plàtan'),(carrers[3][0],-1,1.5,'Plàtan'),(carrers[4][0],1,1.7,'Alzina'),(carrers[5][0],-1,1.6,'Plàtan'),(carrers[5][0],1,1.6,'Plàtan'),(carrers[6][0],-1,1.6,'Alzina'),(carrers[6][0],1,1.6,'Alzina'),
                             (carrers[7][0],1,1.6,'Plàtan'),(carrers[7][0],-1,1.6,'Plàtan'),(carrers[8][0],1,1.5,'Alzina'),(carrers[8][0],-1,1.5,'Alzina'),(carrers[9][0],1,1.7,'Plàtan'),(carrers[10][0],1,1.5,'Plàtan'),(carrers[10][0],-1,1.5,'Plàtan'),(carrers[11][0],1,1.4,'Plàtan')):
        half = next(h for l,h in carrers if l is line)
        for p in suau(line,step)[1:]:
            x, d = al_costat(p,s*(half+.3))
            if oval(x,d) > anella+.4 and abs(desviament(x,d)) > 3.8 and voral(x,d) > .16:
                planta(x,d,kind,.86)
    X, D = np.random.default_rng(11).uniform((-27.,-61.),(27.,11.),(6000,2)).T
    room, near = np.minimum(gespes(X,D),fora(X,D)-.2), []
    for x,d,r in zip(X.tolist(),D.tolist(),room.tolist()):    # loose trees and shrubs on the lawns
        if r > .2 and abs(x) < lens.reach(d)+1.4 and all(hypot(x-a,d-b) > c for a,b,c in near):
            small = r < .42 or rng.random() < .3
            near.append((x,d,.62 if small else 1.12))
            planta(x,d,'mata' if small else rng.choice(('Plàtan','Plàtan','Alzina','pi','pi','xicranda','palmera')),1.)


def vianants(rng):
    """People on the squares, the walks and the pavements."""
    spots = [(-4.5,-3.7,2),(-2.2,-3.2,3),(-.9,-3.1,2),(.6,-4.2,4),(1.4,-5.9,2),(2.,-7.2,3),(3.9,-6.4,2),(5.,-5.7,1),(6.2,-5.4,3),(7.4,-4.6,2),(5.9,-3.7,2),(-.4,-5.4,2),(1.5,-2.4,2),(3.1,-3.6,2),(7.6,.2,2),(8.8,1.4,1),(-.9,-6.6,1),(-3.4,-5.9,2),
             (3.4,-9.6,1),(5.6,-8.4,2),(10.9,-5.6,2),(12.2,-6.7,1),(15.6,-5.2,2),(18.4,-3.6,1),(13.4,6.4,2),(15.4,5.9,2),(17.8,5.7,3),(19.8,5.5,1),(21.6,6.2,2),(23.4,7.6,2),(16.,10.5,3),(18.6,10.4,2),(21.,10.5,4),(24.4,10.2,2),
             (2.1,-48.,3),(3.3,-46.6,2),(4.9,-47.1,3),(6.,-46.3,2),(6.9,-48.6,2),(4.,-50.6,2),(5.7,-50.6,1),(2.7,-44.5,2),(5.,-44.1,1),(7.8,-43.6,2),(10.4,-43.4,2),(12.2,-43.1,1),(1.6,-42.6,2),
             (-2.7,-19.8,3),(-3.7,-18.6,2),(-3.1,-16.6,1),(-2.8,-23.,2),(-4.4,-19.,2),(-11.2,-22.2,2),(-10.6,-24.1,3),(-13.1,-19.6,1),(-12.4,-25.2,2),(-7.1,-19.,2),
             (-.6,-31.4,2),(-1.4,-36.,1),(-1.2,-39.6,2),(-.6,-46.5,2),(-1.,-52.,2),(-8.6,-45.,1),(-9.,-39.5,2),(4.4,-28.6,1),(4.6,-23.,2),(5.2,-17.8,2),(7.4,-15.4,2),(10.8,-13.6,1),(9.2,-25.6,2),(10.6,-24.3,1),(8.4,-24.6,2)]
    spots += [(*vora(a,s),n) for a,s,n in ((2,-.5,2),(28,-.6,3),(40,-.45,1),(56,-.6,2),(68,-.5,2),(118,-.5,2),(138,-.6,1),(170,-.5,2),(196,-.6,2),(232,-.5,3),(312,-.6,2),(326,-.5,1),(344,-.6,3),(10,-2.25,2),(48,-2.25,1),(330,-2.25,2),(150,-2.25,2),(188,-2.25,1))]
    gent([(x,d,n) for x,d,n in spots if sol(x,d) != fons and (oval(x,d) < 0. or voral(x,d) > .12 or oval(x,d) > anella)
          and hypot(x-.72,d+4.93)>1.31],rng)
    f = Frame('Bancs')
    for a in (8,34,46,62,122,142,174,220,238,308,322,350):
        x, d = vora(a,-.72)
        u, v = vora(a,-.1)
        banc(f.child(x,d,vorera,degrees(atan2(v-d,u-x))+90.))


# --- The city and the mountains ---------------------------------------------------------------

town = bd.City('Santa Eulàlia',7703,near=14.,far=106.,top=skyline,level=-.04,turn=.13,shrink=.38,cell=(8.4,7.2),storey=.4,pitch=.33,street=.56,haze=(.02,.42),sky=.1)


def girat(b, x, y, profile, mat, n=10):
    """A turned shape from (height, radius) pairs."""
    ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    for (z,r),(y1,q) in zip(profile,profile[1:]):
        for (a,c),(e,g) in zip(ring,ring[1:]+ring[:1]):
            b.face([(x+a*r,y+c*r,z),(x+e*r,y+g*r,z),(x+e*q,y+g*q,y1),(x+a*q,y+c*q,y1)],mat)


def sagrada_familia():
    """The basilica as it stands since 2026, the tower of Jesus and its cross above the others."""
    b, stone, pale = city_parts(), 'cdb692', 'e3d3b4'
    b.block(0,0,.13,.62,.24,.3,stone)
    b.block(0,0,.13,.22,.5,.3,stone)
    def spire(x, y, h, r, mat=stone):
        b.vertical(x,y,0.,.62*h,r,mat,.82*r,n=8)
        b.vertical(x,y,.62*h,.95*h,.82*r,mat,.16*r,n=8)
        b.vertical(x,y,.95*h,h,.3*r,'e9c25a',.12*r,n=6)
    spire(0,0,.93,.075,pale)
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        spire(.105*u,.105*v,.78,.042,pale)
    spire(.25,0,.8,.055,pale)
    for u in (-.115,-.04,.04,.115):
        for v in (-.27,.27):
            spire(u,v,.66-1.1*abs(u),.03)
    for v in (-.12,-.04,.04,.12):
        spire(-.36,v,.68-.9*abs(v),.032)
    shine = bd._spark('fff0d0',5.)
    b.block(0,0,.965,.02,.02,.07,shine)
    b.block(0,0,.97,.06,.02,.02,shine)
    return b


def glories():
    """The rounded tower at Glòries, red at the foot and blue above, lit in its own colours after dark."""
    b = city_parts()
    def r(z):
        return .118*(1. if z < .56 else sqrt(max(0.,1.-((z-.56)/.46)**2)))
    for i,(tone,dusk) in enumerate((('a8574a','ff4a3a'),('8f6a86','d24a8a'),('6f86b0','5a6cff'),('8fb2cf','4aa0ff'))):
        surface('Glòries %d'%i,tone,.3,.15)
        llum('Glòries %d'%i,dusk,1.4,(.4,0.,.4,.9,1.))
        for k in range(4):
            p, q = (4*i+k)/16, (4*i+k+1)/16
            girat(b,0,0,[(p,r(p)),(q,max(.004,r(q)))],'Glòries %d'%i,14)
    return b


def tibidabo():
    """The church of the Sacred Heart, with the gilded Christ on top."""
    b, stone = city_parts(), 'd3c6ae'
    b.block(0,0,.12,.62,.44,.24,'9a8b77')
    b.block(0,0,.36,.44,.34,.26,stone)
    for u in (-1,1):
        for v in (-1,1):
            b.vertical(.17*u,.12*v,.24,.6,.04,stone,n=6)
            b.vertical(.17*u,.12*v,.6,.7,.04,stone,.004,n=6)
    b.vertical(0,0,.45,.74,.075,stone,.06,n=8)
    b.vertical(0,0,.74,.86,.05,stone,.02,n=8)
    b.vertical(0,0,.86,.98,.02,'e0ad45',.014,n=6)
    b.block(0,0,.945,.11,.016,.018,'e0ad45')
    return b


def agulla():
    """Calatrava's white mast on the Olympic ring: a leaning trunk, an open hoop and a needle through it."""
    b, white = city_parts(), 'f3f1ec'
    line = [(0.,0.,0.),(-.035,0.,.16),(-.06,0.,.32),(-.055,0.,.46),(-.02,0.,.56)]
    for (p,q),r,s in zip(zip(line,line[1:]),(.036,.032,.034,.04),(.032,.034,.04,.046)):
        b.tube(p,q,r,white,s,8)
    for u in (-.07,.07):
        b.tube((u,.03,0.),(-.02,0.,.14),.016,white,.02,5)
    hoop = [(.035+.125*cos(radians(a)),0.,.63+.125*sin(radians(a))) for a in range(-150,131,20)]
    for i,(p,q) in enumerate(zip(hoop,hoop[1:])):
        b.tube(p,q,.012+.014*sin(pi*i/14),white,.012+.014*sin(pi*(i+1)/14),7)
    b.tube((-.02,0.,.52),(.045,0.,.66),.03,white,.024,7)
    b.tube((.045,0.,.6),(.03,0.,1.),.02,white,.004,7)
    b.block(.03,0.,.99,.018,.018,.018,bd._spark('ff4a30',9.))
    return b


def castell():
    """The fortress on top of Montjuïc."""
    b = city_parts()
    b.add([(-.5,-.2,0.),(.5,-.2,0.),(.5,.2,0.),(-.5,.2,0.),(-.44,-.15,.13),(.44,-.15,.13),(.44,.15,.13),(-.44,.15,.13)],
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'c9b28c')
    b.block(.05,0,.17,.4,.16,.1,'d8c49e')
    b.block(.2,0,.27,.06,.06,.14,'d8c49e')
    return b


def palau_nacional():
    """The palace over the fountains: a wide front, a great dome and four towers."""
    b, wall, cap = city_parts(), 'd9c6a0', 'b98f62'
    b.block(0,0,.16,1.5,.34,.32,wall)
    b.block(0,-.04,.2,.5,.42,.4,wall)
    girat(b,0,0,[(.4,.17),(.52,.17),(.56,.165),(.66,.13),(.74,.07),(.78,.02),(.84,.012),(.92,.004)],cap,14)
    for u,h in ((-.34,.62),(.34,.62),(-.62,.5),(.62,.5)):
        b.block(u,0,h/2,.1,.1,h,wall)
        girat(b,u,0,[(h,.06),(h+.06,.045),(h+.12,.004)],cap,8)
    return b


def justicia(seed):
    """The city of justice: plain blocks in soft colours, ruled by tall windows."""
    out, rng = [], Random(seed)
    for tone,w,l,h in (('c99c8d',1.7,1.3,2.9),('d8c6a0',1.3,1.5,2.2),('a7b39c',1.5,1.2,3.3),('b9b3ab',2.3,1.2,1.8),('c9a478',1.2,1.2,2.5),('d9d2c6',1.6,1.,1.5)):
        b, p = city_parts(), .17
        nx, ny, nz = round(w/p), round(l/p), round(h/.19)
        w, l, h = nx*p, ny*p, nz*.19
        skin = bd.facade(tone,p,.19,pane=(.5,.86),frame=tone,glass=('2f3a42','8a9aa4'),lit=.24)
        c = [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]
        for e,q in zip(c,c[1:]+c[:1]):
            b.face([(*e,0.),(*q,0.),(*q,h),(*e,h)],skin)
        b.face([(*q,h) for q in c],bd._shade(tone,.86))
        b.block(rng.uniform(-.1,.1)*w,.1*l,h+.05,.4*w,.4*l,.12,bd._shade(tone,.8))
        b.lattice = p,.19,nx,ny
        out.append(b)
    return out


def ciutat():
    """Santa Eulàlia and Sants, with Barcelona's landmarks at the far edge."""
    t = town
    t.avenue([p[:2] for p in eix if p[1] > 13.9],3.6)
    t.reserve(21.6,27.6,27.6,28.,.09)
    def stand(parts, u, d, size, name, turn=0., flood=.3, haze=None):
        """A landmark that is size frame metres high and appears at u."""
        k = 1./lens.scale(d,t.base(d))
        t.put(parts,u*k,d,turn,name=name,scale=size*k,flood=flood,haze=haze,clear=.1)
    for b,x,d,turn in zip(justicia(36),(-12.6,-14.9,-16.6,-13.6,-11.6,-15.9),(36.6,37.4,40.2,41.4,40.,43.6),(.1,.1,.1,.1,.1,.1)):
        t.put(b,x,d,turn,name='Ciutat de la Justícia',clear=.12)
    t.put(bd.tower(2.3,.52,wall='brick',head='tent',cap='redtile'),-13.4,31.4,.13,name='Santa Eulàlia de Provençana',flood=.5,clear=.2)
    t.put(bd.hall(1.2,2.4,.9,wall='brick',roof='b9674a'),-12.2,32.,.13,name='Santa Eulàlia de Provençana nau',flood=.3,clear=.1)
    stand(bd.stadium(1.,.8,.24),-13.6,66.,2.3,'Camp Nou',.2,.4)
    for x,d,h in ((9.4,43.,2.5),(-1.7,38.,2.7),(3.6,54.,2.4),(-19.6,52.,2.4)):
        t.put(bd.chimney(h,r=.045*h,tone='a9583e',bands=None,lights=False),x,d,name='Xemeneies',clear=.25)
    for u,d,h,w,style,crown,tone in ((-10.7,72.,1.3,.42,'slab','flat','e4ded2'),(-9.5,80.,1.5,.34,'glass','flat','8ea2b0'),(-15.4,78.,1.4,.4,'ribbon','flat','e0dcd2'),(-16.6,74.,1.1,.44,'slab','flat','dfd3c0'),
                                     (3.3,84.,1.1,.34,'glass','flat','8b9dab'),(1.85,82.,1.,.4,'slab','flat','e2d8c6'),(6.7,78.,1.2,.36,'fins','flat','d6d2c8'),(2.45,90.,1.05,.26,'ribbon','flat','d9d3c8')):
        k = 1./lens.scale(d,t.base(d))
        t.put(bd.skyscraper(h*k,w*k,style=style,crown=crown,tone=tone,pitch=.15,storey=.17,podium=False),u*k,d,.3,name='Torres de Barcelona',clear=.1)
    # Here the church stays clear of the hotel's crown on all three tabs.
    stand(sagrada_familia(),-.8,96.,2.2,'Sagrada Família',.5,.62,.2)
    stand(glories(),.9,98.,1.35,'Torre Glòries',0.,0.,.24)
    def barri(x, d):
        n = float(bd._noise(np.array([.15*x]),np.array([.17*d]),61)[0])
        if d < 46.:
            return 'industry' if n > .34 else 'quarter' if n > -.3 else 'old'
        return 'estate' if n > .34 else 'park' if t.rng.random() < .07 else 'quarter' if n > -.4 else 'old'
    t.fill(barri,walls=('f2e7d0','ecd6ac','dfb98a','f1ebdf','cc9570','dcc9aa','bd7f61'),roofs=('b9674a','c57a55','a9583e','cf8f68','b0694c'),roof=('flat','flat','hip','flat'),old=('flat','gabled','hip'),
           rise=.17,floors=(4,5,5,6,7),slabs=(7,9,11),trees=('4d6638','688045','3c5736','7f8f4d'),paving='a39a90',lit=.34,lamps=4,leafy=.8,pines=.2,apron=.5,
           where=lambda x,d: d > 28.8 and not (x > 7.6 and d < 42.4))
    t.stats()


def horitzo():
    """Collserola on the left, Montjuïc on the right, the coastal range far behind."""
    foot, down = skyline-.0006, -.9
    bd.hills('Serralada de Marina',[(-31,down),(-9,.2),(-4.,.9),(-1.6,1.2),(.4,1.42),(2.4,1.2),(4.6,1.34),(7.,.9),(12.,.5),(31.,down)],206.,foot,haze=.6,sky=.18,seed=4,detail=.6)
    serra = bd.hills('Collserola',[(-31,2.1),(-24,2.6),(-19,2.3),(-14.5,2.9),(-12,2.6),(-9.9,2.7),(-8.5,2.86),(-6.9,3.36),(-5.6,2.8),(-4.2,2.2),(-2.6,1.7),(-1.2,1.1),(.2,.6),(1.6,.1),(3.4,down),(31.,down)],176.,foot,haze=.42,seed=7,detail=.78)
    bd.hills('Tres Turons',[(-31,.8),(-22,1.1),(-17,.8),(-12.6,1.2),(-9.6,.7),(-6.4,.9),(-3.6,.6),(-1.8,.9),(-.6,.7),(.8,.3),(2.,down),(31.,down)],150.,foot,haze=.32,woods=('4d6a4a','7f8f5a'),detail=.66,seed=11,lights=(120,-23.,1.))
    juic = bd.hills('Montjuïc',[(-31,down),(3.4,down),(4.4,.2),(6.2,.9),(8.,1.5),(10.4,2.1),(12.8,2.8),(14.4,3.),(16.6,2.6),(19.6,1.7),(23.,.9),(31.,.4)],132.,foot,haze=.2,canopy=.09,seed=11,detail=.85)
    def dalt(parts, range_, u, d, size, name, haze, flood=0., turn=0., t=None, sink=.05):
        k = 1./lens.scale(d,-6.)
        x, e, z = range_.crest(u) if t is None else range_.slope(u,t)
        bd.put(parts,name,x,e-.6,z-sink,turn,haze=haze,flood=flood,paint=True,scale=size*k)
    dalt(bd.tv_tower(1.,pod=.4,wide=.95,tone='a4a7aa',mast='bdb8b0'),serra,-8.5,176.,2.3,'Torre de Collserola',.2)
    dalt(tibidabo(),serra,-6.9,176.,1.05,'Tibidabo',.18,.7,-.3)
    dalt(agulla(),juic,8.5,132.,2.6,'Agulla olímpica',.06,.55,0.,.42)
    dalt(palau_nacional(),juic,7.55,132.,.72,'Palau Nacional',.12,.75,.35,.46)
    dalt(bd.stadium(1.,.8,.2,masts=0),juic,10.2,132.,1.5,'Estadi Olímpic',.14,.5,.2,.4)
    dalt(castell(),juic,14.4,132.,1.15,'Castell de Montjuïc',.16,.5,-.1)


# ---------------------------------------------------------------------------------------------

rng = Random(1925)
group('09  •  Collserola i Montjuïc')
horitzo()
group('10  •  Torres Porta Fira')
hotel()
realia()
atri()
esplanada(rng)
castellers()
hx, hd = hotel_at
for a,b in ((-2.4,-2.6),(1.9,-2.9),(3.1,.6),(-2.6,1.6)):
    focus_llum((hx+a,hd+b,.12),(hx+.3*a,hd+.3*b,5.4),62.,.2,'ff9a86',1.3)
rx, rd = realia_at
for a,b in ((-1.6,-3.2),(1.7,-3.1)):
    focus_llum((rx+a,rd+b,.12),(rx+.3*a,rd-1.2,5.6),52.,.2,'dfe6ff',1.3)
lamp('Atri',xyz(.75,.35,.55),16.,.3,'ffd09a')
group('11  •  Plaça d’Europa')
torres(rng)
group('12  •  Cases')
davant(rng)
illa_blanca(rng)
placeta(rng)
group('13  •  Gran Via i jardins')
terra()
gran_via(rng)
jardins(rng)
marques()
arbrat(rng)
group('14  •  Fira Gran Via')
fira(rng)
mercat(rng)
group('15  •  Trànsit i gent')
transit(rng)
enllumenat()
vianants(rng)
group('16  •  Santa Eulàlia')
fabrica(rng)
barri_vell(rng)
group('17  •  Barcelona')
ciutat()
for ob in sc.objects:
    if ob.type == 'LIGHT' and ob.name.startswith('Fanal'):
        ob.visible_glossy = False                          # no white spots in the glass of the towers
finish()

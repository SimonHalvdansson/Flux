"""Reggio Emilia: the high-speed station Mediopadana on the plain of the Po.

The viewer stands above the fields north-east of the station and looks south-west, about 220 degrees. The station of 2013, 483 metres
long, shows its entrance on the north side: a wave of white steel portals, one a metre, with glass between them, on top of the railway
viaduct. Here every wave has eleven portals instead of twenty-five and there are twelve waves instead of nineteen. Behind it run the
A1 motorway and, on the right, the three white bridges by the same architect: a tied arch 221 metres long over railway and motorway and
two cable-stayed bridges over the roundabouts at its ends, each hung from a tall hoop that stands across the road. They are really more
than a kilometre further west and have been moved in beside the station.

Then come the saw-tooth halls of the old Reggiane works and the town, from the left: the unfinished octagonal tower of San Prospero,
the cathedral with its gilded Madonna, the theatre and the basilica of the Ghiara. All of them show their backs, since their fronts
look west and south. On the horizon Monte Cusna, the flat rock of Bismantova (209 degrees), the ruin of Canossa (224 degrees),
Rossena and the hills of Quattro Castella. The evening sun sets on the right.

The farm with its porta morta, the octagonal village dairy, the herd of red and white cows, fields, lanes and the car park in front are
typical of the plain but composed. The local line to Guastalla passes under the station and out towards the viewer. Trains, lorries and
road signs carry no names. Farms, animals and people are drawn larger towards the viewer, see grande().
"""
from math import atan2, ceil, cos, floor, hypot, pi, radians, sin, sqrt, tau
from random import Random

from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 14.5, 236., 3.3
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, rings, strollers, tricolour
from hillside import Batch, TreeSpan, color, foliage, key, moments

lens = bd.Lens()
griglia = radians(26.)          # railway, motorway and the fields of the plain run up to the right
CU, SU = cos(griglia), sin(griglia)
centro = -1.2,-1.               # the middle of the station
town = bd.City('Reggio',766,near=15.,far=104.,top=.436,level=0.,turn=radians(17.),shrink=.4,cell=(8.4,6.8),
               storey=.44,pitch=.33,street=.5,warp=.2,haze=(.03,.42),paint=60.,start=2.)


def piano(u, v):
    """A place on the plan of the plain: u metres along the railway, v metres away from it."""
    return centro[0]+CU*u-SU*v, centro[1]+SU*u+CU*v


def carta(x, d):
    """The other way round: a place in the picture as u and v."""
    x, d = x-centro[0], d-centro[1]
    return CU*x+SU*d, CU*d-SU*x


def terra(d):
    """The plain is level as far as the motorway, then it sinks with the town."""
    return 0. if d <= town.near else town.base(d)


def grande(d):
    """Farms, trees, animals and people grow towards the viewer. The station and all behind it keep their size."""
    return 1.+.035*max(0.,-d-12.)


def in_vista(x, d, margin=.8):
    return abs(x) < lens.reach(d)+margin


# --- Materials -------------------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Cemento','bdb8ae','9d978d'), ('Cemento chiaro','ddd8ce','c3bdb1'), ('Asfalto','6d6b6f','59575b'), ('Asfalto chiaro','8a8786','767371'),
        ('Lastricato','d3cabb','b5ab9c'), ('Ghiaia','d9c9a8','b7a480'), ('Massicciata','93877c','6d635b'), ('Traversa','8d857c','6c655d'),
        ('Pista ciclabile','b5705a','985844'), ('Argine','7e9a4c','5d7a38'), ('Prato rasato','86a64c','688a3a'), ('Siepe','4d6b34','385227'),
        ('Terra battuta','b3916b','93734f'), ('Paglia','dcbb6c','b8954a'), ('Fieno','b9b36a','979249'), ('Ocra','eab565','c98f45'),
        ('Crema','f4e6ca','d9c5a0'), ('Bianco','f4efe4','dad2c3'), ('Pietra','d9cdb9','b9ab95'), ('Intonaco grigio','cfc8bc','b1a99c'),
        ('Carrareccia','cdb68d','ac9468')):
    surface(name,tone,.84,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade,course in (('Mattone','b87a5e','92563f',.07), ('Mattone chiaro','cb9374','a86d52',.07), ('Cotto','bd8364','99604a',.11)):
    city_bond(surface(name,tone,.8,texture=(shade,(1.4,1.5,2.),.016)),course=course)
for name,tone,shade in (('Coppo','c57c5b','8f543c'), ('Coppo nuovo','d2916d','a4674a'), ('Coppo antico','b07257','7a4c3b')):
    city_pantiles(name,tone,shade)
for name,tone,rough,metal in (
        ('Acciaio bianco','efece5',.42,0.), ('Cavo','f6f4ee',.5,0.), ('Acciaio','c2c8cb',.36,.45), ('Rotaia','a89c93',.3,.6), ('Ferro','3b3e42',.45,.35), ('Palo','959b9c',.5,.3),
        ('Gomma','2a2a2d',.75,0.), ('Riga','f3efe5',.7,0.), ('Ombra','372d28',.85,0.), ('Ombra chiara','6e5a4c',.85,0.), ('Persiana verde','4b7257',.6,0.),
        ('Persiana bruna','7b4c38',.6,0.), ('Legno','8a5b3d',.7,0.), ('Legno chiaro','c79a68',.7,0.), ('Rosso treno','c61f28',.26,.1), ('Rosso scuro','93161f',.3,.1),
        ('Grigio treno','a9afb4',.35,.3), ('Treno bianco','f0f0ec',.35,.05), ('Treno azzurro','2f7fae',.35,.05), ('Treno verde','3f9a6c',.35,.05), ('Nero lucido','23272c',.22,.2),
        ('Verde autostrada','1f7a4d',.6,0.), ('Crosta','e2a94a',.5,0.), ('Pasta','f1d793',.6,0.), ('Rosso trattore','c8402c',.4,.05), ('Tela','f6f0e2',.75,0.),
        ('Manto rosso','a9532f',.8,0.), ('Manto rosso scuro','8c4226',.8,0.), ('Manto bianco','f0e9dc',.8,0.), ('Muso','d9a893',.7,0.), ('Pelle','d79a78',.7,0.),
        ('Nero','26262a',.7,0.), ('Airone','fbfaf5',.6,0.)):
    surface(name,tone,rough,metal)
for name,tone,glow in (('Globo','ffe6b0',5.2), ('Faro','fff1cf',7.), ('Fanale','ff4a34',6.), ('Striscia','ffe2ae',2.6)):
    surface(name,tone,.35,glow=glow)
for name,tone,light,rough,glow in (('Vetro stazione','4c7187','ffa94e',.13,.07), ('Vetro stazione chiaro','6389a0','ffb866',.13,.13), ('Atrio','2f4350','ffc983',.14,.85),
                                   ('Atrio chiaro','526b78','ffd59a',.14,1.15), ('Finestrino','222b33','ffd08a',.16,.75)):
    surface(name,tone,rough,.3,glow=glow).node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(light)
panes = ('cool','smoke','cool','curtain','smoke','amber','honey')
UU, VV = tuple(xyz(CU,SU,0.)), tuple(xyz(-SU,CU,0.))


def filari(name, foglia, ombra, suolo, passo, *, lungo='u', quota=.5, sfuma=.22, grana=5.5, rotto=.7, rilievo=.05, carreggiate=0., macchie=.16, seme=0.):
    """A field with rows at `passo` metres. foglia and ombra are the light and the dark of the leaves, suolo shows between the rows."""
    mat = surface(name,foglia,.93)
    g = bd._Graph(mat)
    P = g.node('NewGeometry').outputs['Position']
    a = g.node('VectorMath',P,VV if lungo == 'u' else UU,operation='DOT_PRODUCT').outputs['Value']
    b = g.node('VectorMath',P,UU if lungo == 'u' else VV,operation='DOT_PRODUCT').outputs['Value']
    fine = g.noise(grana,3.)
    riga = g.math('MULTIPLY_ADD',g.math('SINE',g.math('MULTIPLY_ADD',a,tau/passo,seme)),.5,.5)
    pianta = g.math('ADD',riga,g.math('MULTIPLY',g.math('SUBTRACT',fine,.5),rotto*2.))
    t = g.node('MapRange',pianta,quota-sfuma,quota+sfuma,0.,1.).outputs[0]
    luce = g.node('MapRange',g.noise(grana*2.1,2.),.36,.66,0.,1.).outputs[0]
    verde = g.blend(luce,color(ombra),color(foglia))
    tinta = g.blend(t,color(suolo),verde)
    if carreggiate:
        # The wheel tracks of the sprayer, two at a time.
        m = g.math('PINGPONG',g.math('ADD',a,97.),carreggiate/2)
        dentro = g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',m,.17)),.045)
        tinta = g.blend(g.math('MULTIPLY',dentro,.62),tinta,color(suolo))
    chiazze = g.node('MapRange',g.noise(.42,2.),.3,.7,1.-macchie,1.+macchie).outputs[0]
    tono = g.node('VectorMath',tinta,operation='SCALE')
    g.set(tono.inputs['Scale'],chiazze)
    g.set(g.bs.inputs['Base Color'],tono.outputs[0])
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .6, rilievo
    g.set(bump.inputs['Height'],t)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


filari('Campo di grano','ecca74','c99a45','a97c3c',.13,quota=.34,grana=9.,rotto=.5,rilievo=.03,carreggiate=2.7,macchie=.1)
filari('Medica','7fae4a','4f7f34','5c6b33',.2,quota=.24,grana=7.,rotto=.8,rilievo=.03,macchie=.14)
filari('Medica falciata','b8b864','8f9a4a','7d9145',.95,quota=.5,sfuma=.3,grana=8.,rotto=.35,rilievo=.06,macchie=.08)
filari('Pomodori','6f9a42','44702f','8d6646',.5,quota=.42,grana=6.,rotto=.55,rilievo=.09,macchie=.1)
filari('Barbabietole','6fa04a','3f7434','83603f',.3,quota=.45,grana=8.,rotto=.6,rilievo=.06,macchie=.1)
filari('Stoppie','dbbf7c','b89655','a98650',.26,quota=.42,grana=9.,rotto=.5,rilievo=.03,macchie=.1)
filari('Arato','8f6b4c','6b4c36','533a2a',.34,quota=.4,grana=6.,rotto=.4,rilievo=.07,macchie=.12)
filari('Pascolo','86a851','5c8138','6f8d43',1.7,quota=.35,sfuma=.5,grana=4.2,rotto=1.4,rilievo=.03,macchie=.2)
filari('Vigneto','8fae55','6a8c40','9a8258',.9,quota=.55,sfuma=.2,grana=6.,rotto=.3,rilievo=.03,macchie=.1)
filari('Vigneto largo','8fae55','6a8c40','9a8258',1.4,quota=.6,sfuma=.2,grana=6.,rotto=.3,rilievo=.03,macchie=.1)
filari('Prato di pianura','83a04d','5f7f3a','6c8a42',2.6,quota=.3,sfuma=.6,grana=3.4,rotto=1.5,rilievo=.03,macchie=.18)


# --- Tools -----------------------------------------------------------------------------------------------------------

class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def quad(f, u, y, z, w, h, m):
    """An upright pane that looks at the viewer, z is its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def piatto(f, u, v, z, w, l, m):
    f.face([(u-w/2,v-l/2,z),(u+w/2,v-l/2,z),(u+w/2,v+l/2,z),(u-w/2,v+l/2,z)],m)


def linea(points, t):
    """A smooth value at t between the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            s = (t-a)/(b-a)
            return p+(q-p)*s*s*(3.-2.*s)
    return points[-1][1]


def morbida(points, passo=.7):
    """Evenly spaced points on a smooth curve through the given ones."""
    pts, dense = [points[0],*points,points[-1]], []
    for row in zip(pts,pts[1:],pts[2:],pts[3:]):
        for i in range(16):
            t = i/16
            dense.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(*row)))
    dense.append(tuple(points[-1]))
    run = [0.]
    for p,q in zip(dense,dense[1:]):
        run.append(run[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    n, out, j = max(2,round(run[-1]/passo)), [], 0
    for i in range(n+1):
        s = run[-1]*i/n
        while j < len(run)-2 and run[j+1] < s:
            j += 1
        t = (s-run[j])/max(1e-9,run[j+1]-run[j])
        out.append(tuple(p+(q-p)*t for p,q in zip(dense[j],dense[j+1])))
    return out


def accanto(points, o):
    """The same line o metres further to its left."""
    row = []
    for i,(x,d) in enumerate(points):
        (a,b), (c,e) = points[max(0,i-1)], points[min(len(points)-1,i+1)]
        k = o/hypot(c-a,e-b)
        row.append((x-(e-b)*k,d+(c-a)*k))
    return row


def nastro(p, points, a, b, z, m, orlo=0.):
    """A strip between two distances from a line, laid over the land. orlo closes its edges downwards."""
    lo, hi = accanto(points,a), accanto(points,b)
    for (x,d),(X,D),(u,v),(U,V) in zip(lo,lo[1:],hi,hi[1:]):
        if not in_vista(x,d,3.):
            continue
        p.face([(x,d,terra(d)+z),(X,D,terra(D)+z),(U,V,terra(V)+z),(u,v,terra(v)+z)],m)
        if orlo:
            p.face([(x,d,terra(d)+z-orlo),(X,D,terra(D)+z-orlo),(X,D,terra(D)+z),(x,d,terra(d)+z)],m)
            p.face([(U,V,terra(V)+z-orlo),(u,v,terra(v)+z-orlo),(u,v,terra(v)+z),(U,V,terra(V)+z)],m)


def distante(points, x, d):
    """Metres between a place and a line."""
    best = 1e9
    for (a,b),(c,e) in zip(points,points[1:]):
        l = (c-a)**2+(e-b)**2
        t = min(1.,max(0.,((x-a)*(c-a)+(d-b)*(e-b))/l))
        best = min(best,hypot(x-a-t*(c-a),d-b-t*(e-b)))
    return best


def loft(q, rows, m, *, caps=(True,True)):
    """A skin along +u over equal outlines, each of them from the foot of the near side over the top. m is one finish or one per strip."""
    n = len(rows[0])
    for a,b in zip(rows,rows[1:]):
        for j in range(n-1):
            q.face([a[j],b[j],b[j+1],a[j+1]],m if isinstance(m,str) else m[j])
    last = m if isinstance(m,str) else m[1]
    if caps[0]:
        q.face(rows[0],last)
    if caps[1]:
        q.face(rows[-1][::-1],last)


def costola(p, pts, n, wide, deep, m):
    """A box girder along points in an upright plane. n is the level direction across it, wide and deep are functions from 0 to 1."""
    k, s, rows = len(pts)-1, Vector((n[0],n[1],0.)), []
    for i,c in enumerate(pts):
        t = (Vector(pts[min(k,i+1)])-Vector(pts[max(0,i-1)])).normalized()
        o, w, h = s.cross(t), wide(i/k)/2, deep(i/k)/2
        rows.append([tuple(Vector(c)+a*w*s+b*h*o) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))])
    for a,b in zip(rows,rows[1:]):
        for j in range(4):
            p.face([a[j],b[j],b[(j+1)%4],a[(j+1)%4]],m)
    p.face(rows[0],m)
    p.face(rows[-1][::-1],m)


lumi = []      # (place, watts, size) of the street lamps that really shine
verdi = []     # (x, d, height, kind) of the trees


# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Pianura')
canale = -25.                   # the middle of the ditch on the plan
acqua = -.2
capezzagna = morbida([piano(-7.7,-12.9),piano(-7.7,-20.),piano(-7.7,-27.4),(5.,-34.),(5.3,-41.),(4.6,-49.),(2.9,-57.5),(1.1,-66.),(.1,-75.),(-.3,-98.)])
RU, RV = 15.6,-10.65             # the roundabout under the northern bridge
provinciale = morbida([piano(u,v) for u,v in ((-62.,-12.9),(-30.,-12.9),(0.,-12.9),(RU-8.3,-12.9),(RU-4.9,-12.4),(RU-2.36,RV-.76))])
provinciale_est = morbida([piano(u,v) for u,v in ((RU+2.45,RV+.3),(RU+5.3,-10.3),(28.,-10.2),(46.,-10.2))])
ferrovia_locale = 6.6           # the branch line to the Po passes under the station


def suolo():
    p = city_parts()
    vs = [-106.,-98.,-90.,-82.,-74.,-66.,-58.,-50.,-42.,-34.,-28.5,canale-1.3]
    ovest = [canale+1.3,-21.,-17.,-13.,-9.,-5.,-1.,3.,6.]+[6.+.9*i for i in range(1,17)]
    def quota_suolo(d, v):                   # it dips under the first streets of the town
        return terra(d)-.07*min(1.,max(0.,v-14.4))
    for rows in (vs,ovest):
        for a,b in zip(rows,rows[1:]):
            for i in range(-36,32):
                u = 2.*i
                pts = [(*piano(s,t),t) for s,t in ((u,a),(u+2.,a),(u+2.,b),(u,b))]
                if any(in_vista(x,d,2.5) for x,d,_ in pts):
                    p.face([(x,d,quota_suolo(d,v)) for x,d,v in pts],'Prato di pianura')
    for i in range(-24,14):
        u = 2.*i
        for (a,z),(b,w) in (((canale-1.3,0.),(canale-.85,-.34)),((canale+.85,-.34),(canale+1.3,0.))):
            p.face([(*piano(u,a),z),(*piano(u+2.,a),z),(*piano(u+2.,b),w),(*piano(u,b),w)],'Argine')
    p.draw('Field',0,0,0)


suolo()
# Continue the road beneath the overpass at the join between the fields
# and the town. Follow the falling street level beyond the last ramp.
from city_details import ground_patch
ground_patch('Asfalto',(-3.25,2.25),(22.,31.),lambda x,d: terra(d),
             cells=(6,12),below=.11)
grid_mesh('Canale',330,9,lambda i,j: xyz(*piano(-47.+.22*i,canale-1.03+2.06*j/9),
          acqua+.0045*sin(1.9*i+1.3*j)+.003*sin(.7*i-2.1*j)),'Fjord')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .006
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .05
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2c5148'), color('6f9b8f')

fila_c, fila_d, fila_e, fila_f = (-23.2,-14.7), (-42.,-26.8), (-58.4,-42.9), (-76.,-59.3)
campi = [(-62.,-46.,*fila_c,'Medica',0.), (-45.2,-33.2,*fila_c,'Vigneto',0.), (-32.6,-20.8,*fila_c,'Pomodori',0.), (-20.2,-8.7,*fila_c,'Medica falciata',0.),
         (-6.7,5.6,*fila_c,'Campo di grano',.09), (7.7,13.6,*fila_c,'Pomodori',0.), (20.4,32.,*fila_c,'Barbabietole',0.), (32.6,48.,*fila_c,'Stoppie',0.),
         (-62.,-47.4,*fila_d,'Arato',0.), (-46.8,-35.2,*fila_d,'Campo di grano',.12), (-34.4,-25.6,*fila_d,'Prato rasato',0.), (7.7,14.6,*fila_d,'Vigneto',0.),
         (20.8,36.,*fila_d,'Campo di grano',.1),
         (-68.,-51.,*fila_e,'Medica',0.), (-50.4,-39.4,*fila_e,'Vigneto largo',0.), (-38.8,-15.,*fila_e,'Pascolo',0.), (-14.,-4.4,*fila_e,'Pomodori',0.),
         (-3.8,5.6,*fila_e,'Medica falciata',0.), (7.7,20.,*fila_e,'Barbabietole',0.),
         (-72.,-46.,*fila_f,'Stoppie',0.), (-45.4,-33.4,*fila_f,'Medica',0.), (-24.4,-11.2,-62.2,-59.3,'Stoppie',0.), (-21.4,-11.2,-64.5,-62.2,'Stoppie',0.),
         (-24.4,-21.4,-64.5,-62.2,'Campo di grano',.14), (-24.4,-11.2,-76.,-64.5,'Campo di grano',.14), (-10.6,5.6,*fila_f,'Medica',0.),
         (-60.,-32.,-104.,-76.6,'Campo di grano',.14), (-31.,-2.,-104.,-76.6,'Vigneto',0.)]


def parcelle():
    p = city_parts()
    for u0,u1,v0,v1,m,alto in campi:
        c = [piano(u,v) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
        z = max(.02,alto)
        p.face([(x,d,z) for x,d in c],m)
        if alto:
            for (x,d),(e,f) in ((c[0],c[1]),(c[3],c[0])):        # the two edges that the viewer sees
                p.face([(x,d,.0),(e,f,.0),(e,f,z),(x,d,z)],m)
    p.draw('Crop rotation',0,0,0)


parcelle()


def larghezza(d):
    return .2*grande(d)


def sentiero():
    """The farm lane, wider towards the viewer, with a green strip in the middle."""
    p = city_parts()
    for a,b,z,m in ((-1.75,1.75,.032,'Argine'),(-1.,1.,.046,'Carrareccia'),(-.2,.2,.052,'Argine')):
        for (x,d),(e,f) in zip(capezzagna,capezzagna[1:]):
            if -26.6 < -(x-centro[0])*SU+(d-centro[1])*CU < -23.4:
                continue
            l = hypot(e-x,f-d)
            i = capezzagna.index((x,d))
            (s,t), (g,h) = capezzagna[max(0,i-1)], capezzagna[min(len(capezzagna)-1,i+2)]
            n0, n1 = Vector((-(f-t),e-s)).normalized(), Vector((-(h-d),g-x)).normalized()
            k0, k1 = larghezza(d), larghezza(f)
            p.face([(x+n0.x*a*k0,d+n0.y*a*k0,z),(e+n1.x*a*k1,f+n1.y*a*k1,z),(e+n1.x*b*k1,f+n1.y*b*k1,z),(x+n0.x*b*k0,d+n0.y*b*k0,z)],m)
    p.draw('Wheel tracks',0,0,0)


sentiero()


# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Stazione Mediopadana')
onde, passi = 12, 11            # nineteen waves of twenty-five portals in reality
inizio, fine_ = -10.6, 10.6
banchina, piano_ferro = .93, .76
giro = [0.,.14,.27,.4,.445,.5,.56,.63,.71,.8,.9,1.]


def scala(u):
    """The wave is drawn a little larger at the near end."""
    return 1.24-.42*(u-inizio)/(fine_-inizio)


tappe = [inizio]
medio = sum(1./scala(inizio+(fine_-inizio)*(i+.5)/400) for i in range(400))/400*(fine_-inizio)/(onde*passi)
for i in range(onde*passi):
    s = medio*scala(tappe[-1])
    tappe.append(tappe[-1]+medio*scala(tappe[-1]+.5*s))
tappe = [inizio+(u-inizio)*(fine_-inizio)/(tappe[-1]-inizio) for u in tappe]


def sagoma(i, t):
    """The outline of portal i, from its foot at t = 0 over the shoulder at .4 to the crown at 1. High and slim on the crest of a wave,
    low and wide in its trough."""
    k, c = scala(tappe[i]), cos(tau*i/passi)
    crown, shoulder, high, foot = 2.32+.26*c, 2.3-.34*c, 1.5+.4*c, 1.95
    if t < .4:
        s = t/.4
        return k*(foot+(shoulder-foot)*s**1.4), k*high*s
    a = (t-.4)/.6*pi/2
    return k*shoulder*cos(a)**.72, k*(high+(crown-high)*sin(a)**.8)


def profilo(i):
    """The outer edge of a portal, its inner edge and the line of the glass between two of them, as (v, z)."""
    k, half = scala(tappe[i]), [sagoma(i,t) for t in giro]
    out = [(-y,z) for y,z in half]+half[-2::-1]
    n, rows = len(out), [out]
    for deep in (1.,.55):
        row = []
        for j,(y,z) in enumerate(out):
            (a,b), (c,e) = out[max(0,j-1)], out[min(n-1,j+1)]
            h = deep*k*(.17-.09*max(0.,giro[min(j,n-1-j)]-.4)/.6)/hypot(c-a,e-b)
            row.append((y+(e-b)*h,z-(c-a)*h))
        rows.append(row)
    return rows


# A lighting study for the home of the Tricolore. Leave the white steel bare
# by daylight and wash the outside of four waves in each colour at night.
tricolore = ('Portali • verde','Portali • bianco','Portali • rosso')
for name,tint,energy in zip(tricolore,('0aff90','fff6e0','ff2031'),(.81,.51,1.18)):
    steel = surface(name,'efece5',.42)
    bs = steel.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',energy*dict(dawn=0.,day=0.,evening=0.,dusk=.58,night=1.)[phase],frame)


def stazione():
    p, g, b = city_parts(), city_parts(), city_parts()
    q, f, s = (Plot(o,*centro,0.,griglia) for o in (p,g,b))
    righe = [profilo(i) for i in range(len(tappe))]
    for i,(u,(out,inn,_)) in enumerate(zip(tappe,righe)):
        t = .027*scala(u)
        wash = tricolore[min(2,3*i//(onde*passi))]
        over = 3 if abs(u-ferrovia_locale) < .5 else 0     # the portals over the local line stand on a beam
        for a,c,e,h in list(zip(out,out[1:],inn,inn[1:]))[over:]:
            q.face([(u-t,*a),(u+t,*a),(u+t,*c),(u-t,*c)],wash)
            q.face([(u-t,*e),(u-t,*a),(u-t,*c),(u-t,*h)],'Acciaio bianco')
            q.face([(u+t,*e),(u-t,*e),(u-t,*h),(u+t,*h)],'Acciaio bianco')
    n = len(righe[0][0])
    for i in range(len(tappe)-1):
        u, w, k, l = tappe[i], tappe[i+1], scala(tappe[i]), scala(tappe[i+1])
        lo, hi = righe[i][2], righe[i+1][2]
        for j in range(3,n-4):
            f.face([(u,*lo[j]),(w,*hi[j]),(w,*hi[j+1]),(u,*lo[j+1])],'Vetro stazione' if (i+2*j)%5 else 'Vetro stazione chiaro')
        # Ground floor of glass behind the legs, the edge of the platform above it, the far platform.
        e, h = -1.5*k, -1.5*l
        if abs((u+w)/2-ferrovia_locale) > .46:
            f.face([(u,e,.03),(w,h,.03),(w,h,.7),(u,e,.7)],'Atrio chiaro' if i%passi in (4,5,6) else 'Atrio')
        e, h = -1.82*k, -1.82*l
        s.face([(u,e,.68),(w,h,.68),(w,h,banchina),(u,e,banchina)],'Acciaio bianco')
        s.face([(u,e,banchina),(w,h,banchina),(w,-1.34,banchina),(u,-1.34,banchina)],'Lastricato')
        s.face([(u,1.34,banchina),(w,1.34,banchina),(w,-h,banchina),(u,-e,banchina)],'Lastricato')
        s.face([(u,1.34,piano_ferro),(w,1.34,piano_ferro),(w,1.34,banchina),(u,1.34,banchina)],'Cemento chiaro')
    for v in (-1.44,1.44):
        s.face([(inizio,v-.02,banchina+.004),(fine_,v-.02,banchina+.004),(fine_,v+.02,banchina+.004),(inizio,v+.02,banchina+.004)],'Ocra')
    k = scala(inizio)
    f.face([(inizio,1.5*k,.03),(inizio,-1.5*k,.03),(inizio,-1.5*k,.68),(inizio,1.5*k,.68)],'Atrio')
    for i in range(14):                      # seats, boards and lifts on the near platform
        u = inizio+1.1+1.45*i
        s.block(u,-1.66,banchina+.05,.3,.06,.03,'Legno chiaro')
        s.block(u,-1.66,banchina+.02,.24,.03,.04,'Acciaio')
        if i%3 == 1:
            s.block(u+.5,-1.7,banchina+.17,.2,.03,.13,'Nero lucido')
            s.vertical(u+.5,-1.7,banchina,banchina+.12,.012,'Acciaio',n=4)
    for u in (-6.6,3.4):
        s.block(u,-1.56,banchina+.18,.3,.3,.36,'Atrio chiaro')
    # The local line passes underneath.
    t = ferrovia_locale
    s.face([(t-.62,.6,.0),(t+.62,.6,.0),(t+.62,.6,.7),(t-.62,.6,.7)],'Ombra')
    for o in (-.56,.56):
        s.block(t+o,-.55,.34,.12,2.3,.68,'Cemento chiaro')
    s.block(t,-1.78,.72,1.3,.3,.14,'Cemento chiaro')
    # The porch in the middle.
    s.block(-.6,-2.72,.64,3.4,1.,.05,'Acciaio bianco')
    s.face([(-2.2,-3.16,.612),(-2.2,-2.3,.612),(1.,-2.3,.612),(1.,-3.16,.612)],'Striscia')
    for u in (-2.1,-1.1,-.1,.9):
        s.vertical(u,-3.1,.03,.62,.022,'Acciaio bianco',n=6)
    for u in (-2.42,1.24):
        s.vertical(u,-3.2,.026,1.26,.014,'Acciaio',n=6)
        for j,m in enumerate(('117352','fff9ef','cf2337')):
            quad(s,u+.067+j*.128,-3.21,.635,.128,.575,m)
    p.draw('Mediopadana • portali',0,0,0)
    g.draw('Mediopadana • vetri',0,0,0)
    b.draw('Mediopadana • banchine',0,0,0)


stazione()


def su_ferro(u, v=0.):
    """The deck of the viaduct on the plan: it follows the land on the far right."""
    x, d = piano(u,v)
    return x, d, terra(piano(u,0.)[1])


def viadotto():
    p = city_parts()
    for a,b in ((-46.,inizio),(fine_,44.)):
        n = round((b-a)/1.3)
        for i in range(n):
            u, w = a+(b-a)*i/n, a+(b-a)*(i+1)/n
            (x,d,z), (e,f,y) = su_ferro(u), su_ferro(w)
            if not in_vista(x,d,2.):
                continue
            def riga(v0, z0, v1, z1, m):
                p.face([(*piano(u,v0),z+z0),(*piano(w,v0),y+z0),(*piano(w,v1),y+z1),(*piano(u,v1),z+z1)],m)
            riga(-1.62,.5,-1.62,.87,'Cemento chiaro')
            riga(-1.62,.87,-1.54,.87,'Cemento chiaro')
            riga(1.54,piano_ferro,1.54,.87,'Cemento chiaro')
            riga(1.54,.87,1.62,.87,'Cemento chiaro')
            riga(-1.54,piano_ferro,1.54,piano_ferro,'Massicciata')
            if i%2 == 0:
                q = Plot(p,x,d,z,griglia)
                frieze(q,0.,0.,[(-.1,.3,1.7),(.36,.3,1.7),(.52,.42,2.7)],'Cemento')
    q = Plot(p,*centro,0.,griglia)
    u = -34.
    while u < 40.:
        x, d, z = su_ferro(u)
        if in_vista(x,d):
            for v in (-1.02,-.34,.34,1.02):
                q.face([(u,v-.17,z+piano_ferro+.006),(u+.075,v-.17,z+piano_ferro+.006),(u+.075,v+.17,z+piano_ferro+.006),(u,v+.17,z+piano_ferro+.006)],'Traversa')
        u += .165
    for a in range(-34,40,2):
        (x,d,z), (e,f,y) = su_ferro(a), su_ferro(a+2)
        if in_vista(x,d,2.):
            for v in (-1.02,-.34,.34,1.02):
                for s in (-.09,.09):
                    q.face([(a,v+s-.011,z+piano_ferro+.034),(a+2,v+s-.011,y+piano_ferro+.034),(a+2,v+s+.011,y+piano_ferro+.034),(a,v+s+.011,z+piano_ferro+.034)],'Rotaia')
                    q.face([(a,v+s-.011,z+piano_ferro),(a+2,v+s-.011,y+piano_ferro),(a+2,v+s-.011,y+piano_ferro+.034),(a,v+s-.011,z+piano_ferro+.034)],'Rotaia')
    # Masts and wires outside the station.
    pali = [inizio-.7-3.1*i for i in range(9)][::-1], [fine_+.7+3.1*i for i in range(10)]
    for fila in pali:
        for i,u in enumerate(fila):
            x, d, z = su_ferro(u)
            if not in_vista(x,d,1.5):
                continue
            o = Plot(q,u,0.,z+.8)
            for s in (-1,1):
                o.vertical(0.,1.56*s,0.,.96,.022,'Palo',.016,n=5)
                for v in (.34,1.02):
                    o.tube((0.,1.56*s,.9),(0.,s*v,.8),.009,'Palo',n=3)
                    o.tube((0.,1.56*s,.66),(0.,s*v,.72),.008,'Palo',n=3)
            if i+1 < len(fila):
                w = fila[i+1]
                y = su_ferro(w)[2]
                for v in (-1.02,-.34,.34,1.02):
                    q.tube((u,v,z+1.52),(w,v,y+1.52),.0045,'Ferro',n=3)
                    q.tube((u,v,z+1.62),((u+w)/2,v,(z+y)/2+1.55),.004,'Ferro',n=3)
                    q.tube(((u+w)/2,v,(z+y)/2+1.55),(w,v,y+1.62),.004,'Ferro',n=3)
    p.draw('Viadotto',0,0,0)


viadotto()


def carrozza(p, u, v, l, muso=0, *, z=None, h=.47, w=.175, corpo='Rosso treno', tetto='Grigio treno', gonna='Grigio treno', porte='Rosso scuro', dove=None, k=1.):
    """A coach of length l around u on track v. muso gives its left or right end a long nose."""
    x, d, base = dove(u,v) if dove else su_ferro(u,v)
    q = Plot(p,x,d,base+(piano_ferro+.036 if z is None else z),griglia if dove is None else dove.turn,k)
    outline = ((-.8,.09),(-1.,.17),(-1.,.55),(-.94,.8),(-.6,.98),(.6,.98),(.94,.8),(1.,.55),(1.,.17),(.8,.09))
    m = [gonna,corpo,corpo,corpo,tetto,corpo,corpo,corpo,gonna]
    def taglio(a, high, wide, drop=0.):
        return [(a,o*w*wide,max(.05,t*h*high-drop*(1.-t))) for o,t in outline]
    tail = [(l/2-.02,1.,1.)]
    nose = [(l/2-1.05,1.,1.),(l/2-.72,.93,.99),(l/2-.42,.76,.94),(l/2-.2,.58,.83),(l/2-.05,.42,.62),(l/2,.32,.42)]
    left = [(-a,b,c) for a,b,c in (nose if muso < 0 else tail)][::-1]
    right = nose if muso > 0 else tail
    loft(q,[taglio(*r_) for r_ in left+right],m)
    a, b = left[-1][0]+(.0 if muso < 0 else .08), right[0][0]-(.0 if muso > 0 else .08)
    n = max(3,round((b-a)/.21))
    for i in range(n):
        c = a+(i+.5)*(b-a)/n
        if i in (0,n-1):
            quad(q,c,-w-.003,.12*h,.105,.66*h,porte)
            quad(q,c,-w-.005,.48*h,.06,.2*h,'Finestrino')
        else:
            quad(q,c,-w-.003,.45*h,.8*(b-a)/n,.25*h,'Finestrino')
    if muso:                                 # windscreen and lights
        s = muso
        f = [(s*(l/2-.62),-.62*w,.875*h),(s*(l/2-.36),-.55*w,.71*h),(s*(l/2-.36),.55*w,.71*h),(s*(l/2-.62),.62*w,.875*h)]
        q.face([(e,o,t+.012) for e,o,t in (f if s > 0 else f[::-1])],'Nero lucido')
        for o in (-.34,.34):
            if dove:
                q.block(s*(l/2-.035),o*w,.367*h,.035,.045,.026,'Faro' if muso > 0 else 'Fanale')
            else:
                q.block(s*(l/2-.05),o*w,.3*h,.03,.035,.025,'Faro' if muso < 0 else 'Fanale')
        if dove:                              # regional livery on the Guastalla shuttle
            quad(q,(a+b)/2,-w-.006,.225*h,b-a,.072,'Treno verde')
            for side in (-1,1):
                q.face([(s*(l/2+u),side*y*w,z*h) for u,y,z in
                        ((-.36,.82,.578),(-.05,.51,.35),(-.17,.65,.62),(-.6,.68,.921))][::s*side],'Treno azzurro')
    for s in (-1,1):
        c = s*(l/2-.42)
        q.block(c,0.,.035,.42,1.5*w,.06,'Ferro')
        for o in (-.12,.12):
            q.tube((c+o,-.8*w,.035),(c+o,-.72*w,.035),.036,'Gomma',n=8)
    q.block(0.,0.,h,.5*l,.9*w,.022,tetto)
    return q


def pantografo(q, u, h=.47):
    for a,b in (((-.02,-.07,h),(.1,0.,h+.11)),((-.02,.07,h),(.1,0.,h+.11)),((.1,0.,h+.11),(-.03,0.,h+.2)),((-.03,-.09,h+.2),(-.03,.09,h+.2))):
        q.tube((u+a[0],*a[1:]),(u+b[0],*b[1:]),.007,'Ferro',n=3)


def treni():
    p = city_parts()
    l, n = 2.56, 11
    for i in range(n):
        u = -12.9+l*(i+.5)
        q = carrozza(p,u,-1.02,l-.05,-1 if i == 0 else 1 if i == n-1 else 0)
        if i in (2,8):
            pantografo(q,.6)
    p.draw('Treno rosso',0,0,0)
    p = city_parts()
    for i in range(5):
        u = -33.4+l*(i+.5)
        q = carrozza(p,u,.34,l-.05,1 if i == 4 else 0,corpo='Treno bianco',gonna='Treno azzurro',porte='Treno azzurro',tetto='Grigio treno')
        if i == 2:
            pantografo(q,.6)
    p.draw('Treno bianco',0,0,0)


treni()


# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Autostrada del Sole')
corsie = 9.7,13.3               # its two edges on the plan
vernici = ('Bianco','Bianco','Acciaio','Acciaio','Ferro','Nero lucido','c0392f','35506e','5c7f9c','8c9296','d9a441','3f6b57','7b2f36')
teloni = ('35506e','c0392f','d9a441','3f7a5c','e9e4d8','e9e4d8','c7ccd0','2f7fae','b8552f','e9e4d8')
caso = Random(1959)


def auto(q, l, paint, luci=True, tipo='berlina'):
    """A small car along u, its nose at +u."""
    w = .205*l
    alto = {'berlina':.31,'monovolume':.37,'furgone':.46}[tipo]*l
    a, b, c, e = {'berlina':(-.47,-.32,.12,.3),'monovolume':(-.48,-.42,.1,.34),'furgone':(-.49,-.485,.2,.36)}[tipo]
    def guscio(rows, m):
        rings(q,[[(x0*l,-y*w,z*l),(x1*l,-y*w,z*l),(x1*l,y*w,z*l),(x0*l,y*w,z*l)] for x0,x1,y,z in rows],m)
    guscio([(-.49,.49,.94,.055),(-.5,.5,1.,.12),(-.485,.47,.96,.195)],paint)
    guscio([(a,e,.93,.195),(b,c,.76,alto/l-.012)],'Nero lucido' if tipo != 'furgone' else paint)
    guscio([(b-.01,c+.01,.77,alto/l-.014),(b+.01,c-.01,.7,alto/l)],paint)
    for s in (-.3,.31):
        q.block(s*l,0.,.055*l,.15*l,2.02*w,.11*l,'Gomma')
    if luci:
        for s in (-.64,.64):
            q.face([(.499*l,(s-.27)*w,.1*l),(.499*l,(s+.27)*w,.1*l),(.49*l,(s+.27)*w,.165*l),(.49*l,(s-.27)*w,.165*l)],'Faro')
            q.face([(-.507*l,(s+.27)*w,.1*l),(-.507*l,(s-.27)*w,.1*l),(-.503*l,(s-.27)*w,.165*l),(-.503*l,(s+.27)*w,.165*l)],'Fanale')


def camion(q, l, paint, telo, tipo='telone'):
    """An articulated lorry of length l, its cab at +u."""
    w = .078*l
    q.block(.42*l,0.,.125*l,.125*l,2*w,.19*l,paint)
    q.block(.405*l,0.,.232*l,.095*l,1.8*w,.03*l,paint)
    q.block(.4845*l,0.,.165*l,.006*l,1.8*w,.07*l,'Nero lucido')
    for s in (-1,1):
        q.block(.44*l,s*1.005*w,.165*l,.05*l,.006*l,.055*l,'Nero lucido')
        q.block(.4875*l,s*.66*w,.06*l,.005*l,.5*w,.026*l,'Faro')
        q.block(-.4995*l,s*.7*w,.058*l,.005*l,.5*w,.028*l,'Fanale')
    if tipo == 'cisterna':
        q.tube((-.48*l,0.,.16*l),(.33*l,0.,.16*l),.082*l,'Acciaio',n=12)
        q.block(-.08*l,0.,.25*l,.5*l,.5*w,.012*l,'Palo')
        for u in (-.3,-.05,.2):
            q.tube((u*l,0.,.16*l),(u*l+.012*l,0.,.16*l),.0845*l,'Palo',n=12)
    else:
        q.block(-.075*l,0.,.168*l,.84*l,2.06*w,.215*l,telo)
        q.block(-.075*l,0.,.062*l,.845*l,2.08*w,.014*l,'Palo')
        for i in range(1,8):
            q.block((-.495+.84*i/8)*l,-1.034*w,.17*l,.006*l,.006*l,.2*l,'Palo' if tipo == 'telone' else telo)
    q.block(-.05*l,0.,.045*l,.72*l,1.2*w,.02*l,'Ferro')
    for u in (-.4,-.33,-.26,.3,.43):
        q.block(u*l,0.,.031*l,.052*l,1.98*w,.062*l,'Gomma')


def corriera(q, l, paint, fascia):
    w = .105*l
    q.block(0.,0.,.155*l,l,2*w,.24*l,paint)
    q.block(0.,0.,.075*l,1.004*l,2.02*w,.05*l,fascia)
    for i in range(7):
        q.block((-.4+.125*i)*l,0.,.185*l,.112*l,2.02*w,.09*l,'Finestrino')
    q.block(.4995*l,0.,.18*l,.008*l,1.7*w,.12*l,'Finestrino')
    q.block(0.,0.,.285*l,.5*l,1.4*w,.025*l,'Acciaio')
    for u in (-.33,.32):
        q.block(u*l,0.,.035*l,.09*l,2.03*w,.07*l,'Gomma')
    for s in (-.7,.7):
        q.block(.501*l,s*w,.07*l,.006*l,.3*w,.025*l,'Faro')


def sulla_strada(p, u, v, z=.03):
    x, d = piano(u,v)
    return Plot(p,x,d,terra(d)+z,griglia)


def autostrada():
    p = city_parts()
    a0, a1 = corsie
    m = (a0+a1)/2
    asse = [piano(u,m) for u in range(-44,62,2)]
    h = (a1-a0)/2
    nastro(p,asse,-h,h,.03,'Asfalto')
    for s in (-1,1):
        for o,l in ((.2,.02),(1.4,.02)):                         # yellowish edges of the lanes and the hard shoulder
            nastro(p,asse,*sorted((s*o-l/2,s*o+l/2)),.036,'Riga')
        nastro(p,asse,*sorted((s*h,s*(h+.09))),.05,'Cemento')
    nastro(p,asse,-.12,.12,.036,'Prato rasato')
    p.draw('Road bed',0,0,0)
    p = city_parts()
    u = -42.
    while u < 60.:
        x, d = piano(u,m)
        if in_vista(x,d):
            for v in (m-1.,m-.6,m+.6,m+1.):
                piatto(sulla_strada(p,u,v,.037),0.,0.,0.,.32,.016,'Riga')
        u += .8
    u = -42.
    while u < 60.:                           # crash barriers
        x, d = piano(u,m)
        if in_vista(x,d):
            for v in (a0+.05,m-.13,m+.13,a1-.05):
                q = sulla_strada(p,u,v)
                q.vertical(0.,0.,0.,.1,.011,'Palo',n=4)
                w = sulla_strada(p,u+1.,v)
                (x0,d0,z0), (x1,d1,z1) = q.point(0.,0.,0.), w.point(0.,0.,0.)
                p.face([(x0,d0-.012,z0+.07),(x1,d1-.012,z1+.07),(x1,d1-.012,z1+.115),(x0,d0-.012,z0+.115)],'Acciaio')
        u += 1.
    for u,s in ((-22.,1),(-4.5,-1),(6.4,1),(28.,-1)):            # sign gantries, the boards stay blank
        x, d = piano(u,m+s*.95)
        if in_vista(x,d):
            q = sulla_strada(p,u,m)
            v0, v1 = sorted((s*.02,s*1.95))
            for v in (v0,v1):
                q.vertical(0.,v,0.,1.02,.028,'Palo',n=6)
            q.block(0.,(v0+v1)/2,1.02,.05,v1-v0+.06,.05,'Palo')
            for v in (.52,1.18):
                q.block(-.03 if s < 0 else .03,s*v,.92,.02,.56,.3,'Verde autostrada')
                q.block(-.04 if s < 0 else .04,s*v,.92,.012,.5,.24,'3a9163')
    p.draw('Autostrada • guardrail',0,0,0)
    p = city_parts()
    for s in (-1,1):                         # they drive on the right
        for o,fast in ((1.2,0),(.8,1),(.4,2)):
            u = -42.+caso.uniform(0.,2.)
            while u < 58.:
                v = m+s*o
                q = sulla_strada(p,u,v,.034)
                q = Plot(q,0.,0.,0.,0. if s < 0 else pi)
                x, d = piano(u,v)
                if fast == 0 and caso.random() < .62 or fast == 1 and caso.random() < .22:
                    l = caso.uniform(1.6,1.85)
                    if in_vista(x,d,1.):
                        kind = caso.choice(('telone','telone','telone','cassone','cisterna'))
                        if caso.random() < .1:
                            corriera(q,1.35,'Bianco',caso.choice(('c0392f','35506e','3f7a5c')))
                        else:
                            camion(q,l,caso.choice(('Bianco','c0392f','35506e','d9a441','3f7a5c','Bianco')),caso.choice(teloni),kind)
                    u += l+caso.uniform(.35,1.9)
                else:
                    if in_vista(x,d,1.):
                        auto(q,caso.uniform(.5,.57),caso.choice(vernici),True,caso.choice(('berlina','berlina','monovolume','furgone')))
                    u += caso.uniform(.95,3.2)
    p.draw('Traffico in autostrada',0,0,0)


autostrada()


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Vele di Calatrava')
arco_at, asse_ponti = (8.5,10.7), radians(32.)     # the road crosses line and motorway, a few degrees off the square
quote = [(-35.,.04),(-26.6,.1),(-22.,.62),(-19.,1.),(-14.,1.12),(-9.,1.5),(-4.,1.72),(3.,1.7),(9.,1.42),(13.,1.12),(20.,.9),(23.5,.45),(27.,.08),(40.,.04)]


def sul_ponte(v, o=0., h=0.):
    """A point v metres along the road over the three bridges, o to its right and h above the road."""
    x = arco_at[0]+cos(asse_ponti)*o-sin(asse_ponti)*v
    d = arco_at[1]+sin(asse_ponti)*o+cos(asse_ponti)*v
    xc, dc = arco_at[0]-sin(asse_ponti)*v, arco_at[1]+cos(asse_ponti)*v
    return x, d, terra(dc)+quota(v)+h


def quota(v):
    """Height of the road over the plain: a polyline with its corners rounded."""
    total = 0.
    for i in range(9):
        t = v+(i-4)*.55
        for (a,p),(b,q) in zip(quote,quote[1:]):
            if a <= t <= b:
                total += p+(q-p)*(t-a)/(b-a)
                break
        else:
            total += .04
    return total/9


def largo(v):
    """Half the width of the road. It shrinks with the distance."""
    return linea([(-30.,.62),(-21.,.74),(-11.,.8),(-8.,1.16),(8.,1.02),(11.,.64),(26.,.5),(36.,.42)],v)


gemelli = (-17.,6.5,8.,1.), (16.6,4.9,6.2,.76)      # place on the road, height, half the length, scale


def ponti():
    p, w = city_parts(), city_parts()
    n = 104
    vs = [-37.+62.6*i/n for i in range(n+1)]       # the road goes on in the town
    bordi = -1.,-.93,-.16,.16,.93,1.
    for i in range(n):
        a, b = vs[i], vs[i+1]
        if not in_vista(*sul_ponte(a)[:2],2.):
            continue
        ha, hb = largo(a), largo(b)
        def riga(o0, z0, o1, z1, m):
            p.face([sul_ponte(a,o0*ha,z0),sul_ponte(a,o1*ha,z1),sul_ponte(b,o1*hb,z1),sul_ponte(b,o0*hb,z0)],m)
        ponte = quota((a+b)/2) > .3
        riga(-.93,0.,-.12,0.,'Asfalto chiaro')
        riga(.12,0.,.93,0.,'Asfalto chiaro')
        riga(-.12,.012,.12,.012,'Acciaio bianco' if ponte else 'Prato rasato')
        if i%2:
            for o in (-.52,.52):
                riga(o-.012,.006,o+.012,.006,'Riga')
        if not ponte:
            riga(-1.,.0,-.93,.0,'Cemento')
            riga(.93,.0,1.,.0,'Cemento')
            continue
        riga(-1.,.05,-.93,.05,'Acciaio bianco')
        riga(.93,.05,1.,.05,'Acciaio bianco')
        riga(-1.,-.1,-1.,.05,'Acciaio bianco')
        if quota((a+b)/2) > 1.3 or i%2:                 # the slender parapet stands on every rib
            for o in (-.985,.985):
                p.tube(sul_ponte(a,o*ha,.05),sul_ponte(a,o*ha,.2),.0085,'Acciaio bianco',n=3)
        for o in (-.985,.985):
            for h in (.12,.2):
                p.tube(sul_ponte(a,o*ha,h),sul_ponte(b,o*hb,h),.007,'Acciaio bianco',n=3)
        # The box under the middle and the ribs that carry the lanes.
        lo = [sul_ponte(t,s*.34*h,-.34) for t,h in ((a,ha),(b,hb)) for s in (-1,1)]
        p.face([lo[0],lo[2],sul_ponte(b,-.42*hb,-.06),sul_ponte(a,-.42*ha,-.06)][::-1],'Cemento chiaro')
        p.face([sul_ponte(a,-1.*ha,-.1),sul_ponte(a,-.4*ha,-.28),sul_ponte(a,-.4*ha,-.06),sul_ponte(a,-1.*ha,-.05)],'Acciaio bianco')
    # Green ramps between and beyond the bridges.
    for v0,v1 in ((-27.4,-23.4),(-11.6,-8.8),(9.,11.3),(21.4,25.4)):
        m = 6
        for i in range(m):
            a, b = v0+(v1-v0)*i/m, v0+(v1-v0)*(i+1)/m
            for s in (-1,1):
                f = [sul_ponte(a,s*largo(a),-.02),sul_ponte(b,s*largo(b),-.02),
                     sul_ponte(b,s*(largo(b)+1.5*quota(b)),-quota(b)-.03),sul_ponte(a,s*(largo(a)+1.5*quota(a)),-quota(a)-.03)]
                p.face(f if s < 0 else f[::-1],'Argine')
        for v,s in ((v0,-1),(v1,1)):
            if quota(v) > .4:
                f = [sul_ponte(v,-largo(v)-1.4*quota(v),-quota(v)-.03),sul_ponte(v,largo(v)+1.4*quota(v),-quota(v)-.03),sul_ponte(v,largo(v),-.05),sul_ponte(v,-largo(v),-.05)]
                p.face(f if s < 0 else f[::-1],'Cemento chiaro')
    normale = cos(asse_ponti), sin(asse_ponti)
    # The great arch stands along the middle of the road.
    v0, v1, alto = -8.15, 8.3, 3.55
    def arco(t):
        x, d, _ = sul_ponte(v0+(v1-v0)*t)
        z = terra(sul_ponte(v0+(v1-v0)*t)[1])+linea([(0.,quota(v0)-.12),(1.,quota(v1)-.12)],t)
        return x, d, z+alto*(1.-abs(2.*t-1.)**2.15)
    costola(p,[arco(i/56) for i in range(57)],normale,lambda t: .3-.1*sin(pi*t),lambda t: .34-.16*sin(pi*t),'Acciaio bianco')
    n = 27
    for i in range(n):
        t = .075+.85*i/(n-1)
        x, d, z = arco(.5+(t-.5)*.86)
        for s in (-.05,.05):
            w.tube((x+s*normale[0],d+s*normale[1],z-.05),sul_ponte(v0+(v1-v0)*t,s*2.2,.02),.0105,'Cavo',n=3)
    # The twin bridges hang from a tall hoop that stands across the road.
    for v,alto,half,k in gemelli:
        x, d, _ = sul_ponte(v)
        g = terra(d)
        punti = []
        for i in range(49):
            a = -.17*pi+1.34*pi*i/48
            punti.append((.335*alto*cos(a)*(1.-.1*max(0.,sin(a))**2),.5+.5*sin(a)))
        basso = punti[0][1]
        punti = [(x+normale[0]*o,d+normale[1]*o,g+(z-basso)/(1.-basso)*alto-.04) for o,z in punti]
        costola(p,punti,(-normale[1],normale[0]),lambda t: k*(.34-.12*sin(pi*t)),lambda t: k*(.3-.12*sin(pi*t)),'Acciaio bianco')
        for s in (-1,1):
            for i in range(13):
                y = v+s*half*(.15+.8*i/12)
                for j in (9+round(1.12*i),48-9-round(1.12*i)):
                    w.tube(punti[j],sul_ponte(y,.04*(1 if j < 24 else -1),.02),.0098*max(k,.86),'Cavo',n=3)
    p.draw('Vele • ponti',0,0,0)
    w.draw('Vele • stralli',0,0,0)
    p = city_parts()
    for v,s in ((-33.,1),(-29.4,-1),(-24.5,1),(-20.2,-1),(-15.4,1),(-13.6,-1),(-7.,1),(-3.4,-1),(-1.2,1),(2.8,-1),(5.4,1),(9.2,-1),(12.6,1),(17.4,-1),(20.,1),(24.6,-1)):
        o = -s*.52*largo(v)                  # they drive on the right
        x, d, z = sul_ponte(v,o,.008)
        q = Plot(p,x,d,z,asse_ponti+(pi/2 if s > 0 else -pi/2))
        if caso.random() < .22:
            camion(q,1.6,'Bianco',caso.choice(teloni))
        else:
            auto(q,.54,caso.choice(vernici),True,caso.choice(('berlina','monovolume')))
    p.draw('Traffico sui ponti',0,0,0)


ponti()


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Strade e parcheggi')
rotonda = sul_ponte(-17.)[:2]


def anello(p, x, d, r0, r1, z, m, n=36, stretch=1.):
    for i in range(n):
        a, b = tau*i/n, tau*(i+1)/n
        p.face([(x+r0*cos(a),d+stretch*r0*sin(a),z),(x+r1*cos(a),d+stretch*r1*sin(a),z),(x+r1*cos(b),d+stretch*r1*sin(b),z),(x+r0*cos(b),d+stretch*r0*sin(b),z)][:4],m)


def strade():
    p = city_parts()
    for line in (provinciale,provinciale_est):
        nastro(p,line,-.5,.5,.03,'Asfalto')
        nastro(p,line,-.475,-.455,.036,'Riga')
        nastro(p,line,.455,.475,.036,'Riga')
    nastro(p,provinciale[:-3],-1.12,-.76,.034,'Pista ciclabile')
    anello(p,*rotonda,1.72,2.66,.031,'Asfalto')
    anello(p,*rotonda,1.62,1.72,.05,'Cemento chiaro')
    anello(p,*rotonda,.0,1.62,.045,'Prato rasato')
    anello(p,*rotonda,.7,1.15,.055,'c96a8c',24)
    x, d = sul_ponte(20.)[:2]
    for i in range(24):
        a, b = tau*i/24, tau*(i+1)/24
        for r0,r1,m,h in ((1.3,2.1,'Asfalto',.03),(0.,1.3,'Prato rasato',.045)):
            p.face([(x+r*cos(t),d+r*sin(t),terra(d+r*sin(t))+h) for r,t in ((r0,a),(r1,a),(r1,b),(r0,b))],m)
    p.draw('Road bed',0,0,0)
    p = city_parts()
    for line in (provinciale,provinciale_est):
        for (x,d),(e,f) in zip(line[::2],line[1::2]):
            if in_vista(x,d):
                q = Plot(p,(x+e)/2,(d+f)/2,.037,atan2(f-d,e-x))
                piatto(q,0.,0.,0.,.36,.02,'Riga')
    # Guard rail and reflector posts beside the fields.
    for i,(x,d) in enumerate(accanto(provinciale,-1.34)):
        if in_vista(x,d) and i%3 == 0 and distante(capezzagna,x,d) > .7:
            p.vertical(x,d,0.,.16,.013,'Bianco',n=4)
            p.vertical(x,d,.11,.14,.0145,'c0392f',n=4)
    p.draw('Strada provinciale',0,0,0)


strade()

posti = []                      # the parked cars: u, v, direction


def piazzale():
    """Forecourt and car park between the station and the road."""
    p, g = city_parts(), city_parts()
    r = Random(83)
    def rett(o, u0, v0, u1, v1, z, m):
        o.face([(*piano(u,v),z) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],m)
    for i in range(0,len(tappe)-1,3):        # the walk follows the waves
        u, w = tappe[i], tappe[min(i+3,len(tappe)-1)]
        e, h = 2.18*scala(u), 2.18*scala(w)
        p.face([(*piano(u,-4.),.026),(*piano(w,-4.),.026),(*piano(w,-1.4*scala(w)),.026),(*piano(u,-1.4*scala(u)),.026)],'Lastricato')
    rett(p,-14.4,-11.75,5.4,-4.02,.024,'Asfalto chiaro')
    rett(p,-2.4,-12.4,-1.1,-11.75,.024,'Asfalto chiaro')
    p.draw('Road bed',0,0,0)
    p = city_parts()
    q = Plot(p,*centro,0.,griglia)
    q.block(-3.6,-4.06,.03,21.4,.08,.05,'Cemento chiaro')
    file = (-6.32,1),(-7.42,-1),(-8.72,1),(-9.82,-1),(-11.12,1)
    for v,s in file:
        for i in range(56):
            u = -13.8+.315*i
            if -2.6 < u < -.9 or u > 3.6:
                continue
            piatto(q,u-.157,v,.031,.012,.58,'Riga')
            if r.random() < .8:
                posti.append((u,v+r.uniform(-.02,.02),r.choice((-1,1))))
    for v in (-6.87,-9.27):                  # planted strips between two rows of cars
        for u0,u1 in ((-14.,-2.75),(-.75,3.6)):
            q.block((u0+u1)/2,v,.035,u1-u0,.26,.05,'Siepe')
            n = round((u1-u0)/1.12)
            for i in range(n):
                verdi.append((*piano(u0+(i+.5)*(u1-u0)/n,v),r.uniform(.95,1.15),'tiglio'))
    for u0,u1 in ((-14.4,-2.4),(-1.1,5.4)):
        q.block((u0+u1)/2,-11.68,.06,u1-u0,.12,.12,'Siepe')
    for i in range(7):                       # zebra in front of the porch
        piatto(q,-1.5+.17*i,-4.62,.031,.08,.86,'Riga')
    # Bus stands and taxis on the right.
    for i,(paint,band) in enumerate((('Bianco','c0392f'),('2f7fae','Bianco'))):
        x, d = piano(1.7+1.75*i,-4.9)
        corriera(Plot(p,x,d,.028,griglia),1.36,paint,band)
    for i in range(5):
        x, d = piano(-7.6+.72*i,-4.42)
        o = Plot(p,x,d,.028,griglia)
        auto(o,.53,'Bianco')
        o.block(-.03,0.,.172,.06,.12,.022,'Striscia')
    for u in (-5.6,1.9,3.6):                  # shelters
        o = Plot(q,u,-3.78,.03)
        o.block(0.,0.,.42,1.,.34,.02,'Acciaio bianco')
        for a in (-.44,.44):
            o.vertical(a,.12,0.,.42,.012,'Palo',n=4)
        o.block(0.,.05,.1,.7,.1,.02,'Legno chiaro')
    for i,(u,v,s) in enumerate(posti):
        x, d = piano(u,v)
        auto(Plot(p,x,d,.026,griglia+s*pi/2),r.uniform(.49,.56),r.choice(vernici),False,r.choice(('berlina','berlina','monovolume')))
    p.draw('Piazzale',0,0,0)


piazzale()


def ferrovia_reggio_guastalla():
    """The local line runs out under the viaduct, straight across the fields to the north."""
    p = city_parts()
    t = ferrovia_locale
    def rett(u0, v0, u1, v1, z, m):
        p.face([(*piano(u,v),z) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],m)
    rett(t-.42,-23.4,t+.42,2.6,.05,'Massicciata')
    rett(t-.42,-104.,t+.42,-26.6,.05,'Massicciata')
    for s in (-1,1):
        for a,b in ((-23.4,2.6),(-104.,-26.6)):
            f = [(*piano(t+s*.56,a),.0),(*piano(t+s*.56,b),.0),(*piano(t+s*.42,b),.05),(*piano(t+s*.42,a),.05)]
            p.face(f if s > 0 else f[::-1],'Massicciata')
    p.draw('Gravel',0,0,0)
    p = city_parts()
    q = Plot(p,*centro,0.,griglia)
    v = -70.
    while v < 2.6:
        x, d = piano(t,v)
        if in_vista(x,d) and not -26.4 < v < -23.6:
            piatto(q,t,v,.057,.38,.075,'Traversa')
        v += .165
    for s in (-.09,.09):
        q.block(t+s,-33.7,.088,.024,72.,.05,'Rotaia')
    q.block(t,-25.,.0,.62,3.,.12,'Ferro')                         # plate girder over the ditch
    for s in (-1,1):
        q.block(t+s*.33,-25.,.1,.05,3.1,.26,'Ferro')
    q.block(t+.62,-5.6,.1,.5,4.4,.2,'Cemento chiaro')             # the halt
    q.block(t+.4,-5.6,.202,.04,4.4,.006,'Ocra')
    q.block(t+.7,-5.2,.66,.46,1.5,.03,'Acciaio bianco')
    for o in (-5.8,-4.6):
        q.vertical(t+.78,o,.2,.66,.014,'Palo',n=4)
    for s,o in ((-1,-13.95),(1,-11.75)):                          # crossing gates
        q.vertical(t+s*.5,o,0.,.24,.03,'Bianco',n=6)
        for i in range(6):
            q.block(t+s*(.44-.17*i),o,.2,.17,.025,.03,'Bianco' if i%2 else 'c0392f')
        q.block(t+s*.62,o,.34,.09,.03,.09,'c0392f')
        q.vertical(t+s*.62,o,0.,.3,.012,'Palo',n=4)
    x, d = piano(t,-8.4)
    def dove(u, v):
        return (*Plot(None,*piano(t,0.),0.,griglia-pi/2).point(u,v)[:2],0.)
    dove.turn = griglia-pi/2
    for u,m in ((5.4,-1),(7.75,1)):
        carrozza(p,u,0.,2.3,m,z=.113,corpo='Treno bianco',gonna='Treno verde',porte='Treno azzurro',tetto='Grigio treno',dove=dove,h=.44,w=.165)
    lamp('Guastalla • fari',xyz(*piano(t,-8.93),.285),8.,.12,'fff0cc',xyz(*piano(t,-10.37),.07))
    q.block(t+.71,-5.2,.629,.324,1.328,.014,'Striscia')
    lamp('Guastalla • fermata',xyz(*piano(t+.71,-5.2),.573),4.,.12,'ffeabf')
    p.draw('Ferrovia Reggio-Guastalla',0,0,0)


ferrovia_reggio_guastalla()


# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Podere')
caso = Random(4)


def arcata(f, a, b, y, z0, z1, n, r, spring, deep, wall, soffit=None, *, steps=8):
    """A wall from u = a to b with n open arches of radius r. deep is the thickness of the wall."""
    bay, soffit = (b-a)/n, soffit or wall
    for i in range(n):
        c = a+(i+.5)*bay
        row = [(c-r*cos(pi*j/steps),spring+r*sin(pi*j/steps)) for j in range(steps+1)]
        for p,q in zip(row,row[1:]):
            f.face([(p[0],y,p[1]),(q[0],y,q[1]),(q[0],y,z1),(p[0],y,z1)],wall)
            f.face([(p[0],y,p[1]),(p[0],y+deep,p[1]),(q[0],y+deep,q[1]),(q[0],y,q[1])],soffit)
        for s in (-1,1):
            e, g = sorted((c+s*r,c+s*bay/2))
            if g-e > .004:
                f.face([(e,y,z0),(g,y,z0),(g,y,z1),(e,y,z1)],wall)
            side = [(c+s*r,y,z0),(c+s*r,y+deep,z0),(c+s*r,y+deep,spring),(c+s*r,y,spring)]
            f.face(side if s < 0 else side[::-1],soffit)


def capanna(q, w, l, z, rise, m, wall, o=.05, t=.022):
    """A gable roof over a plan of w x l centred on q. The ridge runs along u."""
    a, b = w/2+o, l/2+o
    low = z-rise*o/(l/2)
    for s in (-1,1):
        for f in ([(-a,s*b,low),(a,s*b,low),(a,0.,z+rise),(-a,0.,z+rise)], [(-a,s*b,low-t),(a,s*b,low-t),(a,s*b,low),(-a,s*b,low)]):
            q.face(f if s < 0 else f[::-1],m)
        for e in (-1,1):
            f = [(e*a,s*b,low-t),(e*a,s*b,low),(e*a,0.,z+rise),(e*a,0.,z+rise-t)]
            q.face(f if s*e > 0 else f[::-1],m)
            f = [(e*w/2,-l/2,z),(e*w/2,l/2,z),(e*w/2,0.,z+rise-t)]
            if s > 0:
                q.face(f if e > 0 else f[::-1],wall)
    q.tube((-a,0.,z+rise),(a,0.,z+rise),.022,'Coppo nuovo',n=6)


def padiglione(q, w, l, z, rise, m, o=.05, t=.022):
    """A hipped roof of curved tiles over a plan of w x l centred on q."""
    a, b = w/2+o, l/2+o
    e, g = (max(.02,a-.8*b),.006) if w >= l else (.006,max(.02,b-.8*a))
    base, top = [(-a,-b),(a,-b),(a,b),(-a,b)], [(-e,-g),(e,-g),(e,g),(-e,g)]
    rings(q,[[(u,v,z-t) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(i,j) in zip(base,top):
        q.tube((u,v,z+.004),(i,j,z+rise+.004),.016,'Coppo nuovo',n=5)
    if max(e,g) > .03:
        q.tube((-e,-g,z+rise),(e,g,z+rise),.02,'Coppo nuovo',n=6)


def finestra(f, u, y, z, w, h, trim='Crema', shutter='Persiana verde', glass=None, aperta=True):
    """A casement with a surround and shutters in the wall v = y."""
    quad(f,u,y-.004,z-.012,w+.03,h+.026,trim)
    if not aperta:
        quad(f,u,y-.01,z,w,h,shutter)
        return
    quad(f,u,y-.008,z,w,h,glass or caso.choice(panes))
    quad(f,u+.07*w,y-.011,z,.008,h,'Bianco')  # just off the middle, or the baker drops the pane behind it
    f.block(u,y-.012,z-.016,w+.05,.024,.012,trim)
    if shutter:
        for s in (-1,1):
            f.block(u+s*(.77*w+.012),y-.01,z+h/2,.5*w,.012,h+.008,shutter)


def gelosia(f, u, y, z, w, h, n, m, wall='Mattone chiaro'):
    """A lattice of brick: every other brick is left out, so that the hay gets air."""
    quad(f,u,y-.004,z,w,h,'Ombra')
    for i in range(n):
        for j in range(m):
            if (i+j)%2:
                quad(f,u-w/2+(i+.5)*w/n,y-.012,z+j*h/m,.98*w/n,.98*h/m,wall)


def camino(q, u, v, z0, z1, w=.055):
    q.block(u,v,(z0+z1)/2,w,1.3*w,z1-z0,'Mattone')
    for i in (-1,1):
        q.block(u,v+.48*i*w,z1+.012,.9*w,.24*w,.026,'Mattone')
    q.block(u,v,z1+.032,1.4*w,1.8*w,.014,'Coppo antico')


def rotoballa(q, u, v, r=.075, turn=0., m='Paglia', w=None):
    w = w or 1.6*r
    c, s = cos(turn)*w/2, sin(turn)*w/2
    q.tube((u-c,v-s,r),(u+c,v+s,r),r,m,n=14)
    for i in (-1,1):                         # the spiral in its ends
        for k in (.72,.42):
            q.tube((u+i*c,v+i*s,r),(u+i*(1.05-.04*k)*c,v+i*(1.05-.04*k)*s,r),k*r,'Fieno' if k > .5 else m,n=10)


def casa_colonica(p, x, d, k, turn=griglia, *, wall='Ocra', roof='Coppo antico', shutter='Persiana verde', torre=True, dentro=True):
    """The long farmhouse of the plain under one roof: the dwelling, the open passage called porta morta, the brick stable with the hayloft."""
    q = Plot(p,x,d,0.,turn,k)
    L, D, H = 2.7, 1.02, .8
    y = -D/2
    q.block(-.8,0.,H/2-.02,1.1,D,H+.04,wall)
    q.block(-.8,0.,.04,1.115,D+.015,.08,'Intonaco grigio')
    q.block(.765,0.,H/2-.02,1.17,D,H+.04,'Mattone')
    arcata(q,-.25,.18,y,0.,H,1,.165,.46,.1,'Mattone','Mattone chiaro')
    archivolt(q,-.035,y-.012,.46,.165,.165,.035,.014,'Pietra',8)
    q.face([(-.25,.42,0.),(.18,.42,0.),(.18,.42,H),(-.25,.42,H)],'Ombra chiara')
    q.face([(-.25,y,.006),(.18,y,.006),(.18,.42,.006),(-.25,.42,.006)],'Terra battuta')
    if dentro:                               # hay and a wheel in the passage
        q.block(-.02,.22,.16,.34,.3,.32,'Fieno')
        q.block(.02,.16,.36,.26,.26,.1,'Paglia')
        q.tube((-.16,-.3,.1),(-.13,-.3,.1),.095,'Legno',n=12)
    capanna(q,L,D,H,.29,roof,'Mattone')
    for i,u in enumerate((-1.18,-.8,-.42)):
        finestra(q,u,y,.42,.095,.155,shutter=shutter,aperta=i != 2)
        if i != 1:
            finestra(q,u,y,.12,.095,.14,shutter=shutter,glass='honey' if i == 0 else 'curtain')
        quad(q,u,y-.006,.665,.085,.05,'Ombra')
        quad(q,u,y-.004,.655,.105,.07,'Crema')
    quad(q,-.8,y-.004,.0,.15,.265,'Crema')
    quad(q,-.8,y-.01,.0,.11,.235,'Persiana bruna')
    q.block(-.8,y-.05,.012,.24,.1,.024,'Pietra')
    for z in (.36,.625):
        q.block(-.8,y-.008,z,1.1,.016,.014,'Crema')
    for u in (.2,.485,.77,1.055,1.33):       # brick piers, lattices between them, small stable windows below
        q.block(u,y-.012,H/2,.05,.03,H,'Mattone chiaro')
    q.block(.765,y-.01,.355,1.13,.02,.018,'Mattone chiaro')
    for i,u in enumerate((.342,.627,.912,1.192)):
        gelosia(q,u,y,.43,.2,.28,7,7)
        if i == 1:
            quad(q,u,y-.006,0.,.15,.24,'Persiana bruna')
        else:
            arch(q,u,y-.004,.13,.14,.13,.065,'Crema',6)
            arch(q,u,y-.009,.142,.115,.105,.052,'Ombra' if i else 'honey',6)
    f = Plot(q,0.,0.,0.,-pi/2)                  # the gable on the left
    finestra(f,.18,-1.35,.42,.09,.15,shutter=shutter)
    finestra(f,-.2,-1.35,.42,.09,.15,shutter=shutter)
    camino(q,-1.08,.16,.86,1.2)
    camino(q,-.5,.2,.86,1.19)
    if torre:                                # the dovecote
        t = Plot(q,-1.6,.1)
        t.block(0.,0.,.62,.5,.62,1.24,wall)
        for z in (.8,1.2):
            t.block(0.,0.,z,.53,.65,.025,'Mattone chiaro')
        padiglione(t,.5,.62,1.24,.17,roof,.045)
        finestra(t,0.,-.31,.44,.09,.15,shutter=shutter)
        finestra(t,0.,-.31,.12,.09,.14,shutter=shutter,glass='amber')
        for i in range(4):
            for j in range(2):
                arch(t,-.135+.09*i,-.316,.93+.11*j,.04,.05,.02,'Ombra',4)
        t.block(0.,-.325,.915,.4,.03,.012,'Pietra')
    return q


def fienile(p, x, d, k, turn=griglia, roof='Coppo'):
    """The barn: four big arches in front, lattices in the gable, hay up to the beams."""
    q = Plot(p,x,d,0.,turn,k)
    L, D, H = 2.2, 1.2, .74
    y = -D/2
    arcata(q,-L/2,L/2,y,0.,H,4,.205,.38,.11,'Mattone','Mattone chiaro')
    q.block(0.,D/2-.03,H/2,L,.06,H,'Mattone')
    for u in (-L/2+.03,L/2-.03):
        q.block(u,.025,H/2,.06,D-.17,H,'Mattone')
    q.face([(-L/2,y,.006),(L/2,y,.006),(L/2,D/2,.006),(-L/2,D/2,.006)],'Terra battuta')
    for i in range(5):
        u = -L/2+i*L/4
        q.block(min(L/2-.03,max(-L/2+.03,u)),y-.014,.19,.12,.03,.38,'Mattone chiaro')
    for i in range(4):
        archivolt(q,-L/2+(i+.5)*L/4,y-.01,.38,.205,.205,.035,.012,'Mattone chiaro',8)
    q.block(0.,y-.01,H-.02,L,.02,.03,'Mattone chiaro')
    for u,v,h,m in ((-.83,.2,.5,'Fieno'),(-.36,.28,.36,'Paglia'),(.84,.22,.56,'Fieno')):
        q.block(u,v,h/2,.44,.5,h,m)
        q.block(u+.04,v-.04,h+.05,.34,.38,.12,m)
    rotoballa(q,-.4,-.26,.085,.3)
    rotoballa(q,-.2,-.24,.085,.2)
    capanna(q,L,D,H,.33,roof,'Mattone')
    f = Plot(q,0.,0.,0.,-pi/2)
    gelosia(f,0.,-L/2,.38,.56,.3,13,7)
    gelosia(f,0.,-L/2,.75,.24,.16,7,5)
    for v in (-.42,.42):
        f.block(v,-L/2-.012,.35,.09,.03,.7,'Mattone chiaro')
    return q


def ruota(q, u, v, z, r, w, m='Gomma', hub='Ocra'):
    q.tube((u,v-w/2,z),(u,v+w/2,z),r,m,n=14)
    q.tube((u,v-w/2-.003,z),(u,v-w/2,z),.55*r,hub,n=10)


def trattore(p, x, d, k, turn, rimorchio=''):
    """A red tractor, with a trailer of hay behind it if asked."""
    q = Plot(p,x,d,.03,turn,k)
    q.block(.1,0.,.115,.24,.075,.09,'Rosso trattore')
    q.block(.225,0.,.11,.012,.07,.075,'Ferro')
    q.block(.02,0.,.075,.38,.05,.04,'Ferro')
    q.vertical(.13,.03,.16,.24,.008,'Ferro',n=5)
    rings(q,[[(u,v,z) for u,v in ((-.12,-.07),(.02,-.07),(.02,.07),(-.12,.07))] for z in (.15,.24)],'Finestrino')
    q.block(-.05,0.,.25,.17,.17,.014,'Rosso trattore')
    for s in (-1,1):
        ruota(q,-.08,s*.105,.085,.085,.05)
        ruota(q,.17,s*.09,.052,.052,.035)
        q.block(-.08,s*.1,.178,.17,.055,.012,'Rosso trattore')
        q.block(.232,s*.022,.13,.006,.02,.018,'Faro')
    if rimorchio:
        q.block(-.42,0.,.12,.46,.2,.03,'Legno')
        q.block(-.18,0.,.1,.1,.02,.02,'Ferro')
        for u in (-.52,-.36):
            for s in (-1,1):
                ruota(q,u,s*.085,.05,.05,.03)
        if rimorchio == 'fieno':
            for i in range(3):
                for j in range(2):
                    q.block(-.57+.15*i,-.05+.1*j,.18,.14,.095,.09,'Paglia')
            for i in range(2):
                q.block(-.5+.16*i,0.,.265,.15,.1,.08,'Paglia')
    return q


def mietitrebbia(p, x, d, k, turn):
    """A combine harvester at work, its header towards +u."""
    q = Plot(p,x,d,.02,turn,k)
    rings(q,[[(a*u,b*v,z) for u,v in ((-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.))] for z,a,b in ((.1,.3,.13),(.2,.36,.15),(.33,.34,.15),(.36,.3,.13))],'Rosso trattore')
    q.block(-.05,0.,.375,.34,.2,.06,'Ferro')
    q.block(-.05,0.,.4,.3,.16,.04,'Paglia')
    rings(q,[[(.3+u*a,v*.105,z) for u,v in ((-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.))] for z,a in ((.22,.085),(.39,.1))],'Finestrino')
    q.block(.3,0.,.4,.24,.24,.018,'Rosso trattore')
    q.block(-.4,0.,.2,.12,.22,.14,'Rosso scuro')
    q.face([(.3,-.07,.2),(.56,-.07,.08),(.56,.07,.08),(.3,.07,.2)],'Ocra')
    q.block(.6,0.,.075,.09,.76,.1,'Rosso trattore')
    for s in (-1,1):
        ruota(q,.2,s*.165,.095,.095,.06)
        ruota(q,-.3,s*.14,.055,.055,.04)
        q.block(.62,s*.385,.1,.2,.012,.14,'Ferro')
        for u in (.27,.33):
            q.block(u,s*.1,.418,.02,.03,.018,'Faro')
    for i in range(6):                       # the reel
        t = tau*i/6
        q.block(.69+.075*cos(t),0.,.15+.075*sin(t),.012,.74,.012,'Ocra')
    for v in (-.36,-.12,.12,.36):
        for i in range(3):
            t = pi*i/3
            q.tube((.69-.075*cos(t),v,.15-.075*sin(t)),(.69+.075*cos(t),v,.15+.075*sin(t)),.004,'Ocra',n=3)
    q.tube((-.1,.15,.36),(-.42,.24,.4),.022,'Rosso trattore',n=6)


podere = piano(-19.3,-31.4)
casa_q = fien_q = None


def fattoria():
    global casa_q, fien_q
    g = city_parts()
    q = Plot(g,*centro,0.,griglia)
    # The yard: gravel, with a round-cornered way out to the lane.
    lane = [i for i,(x,d) in enumerate(capezzagna) if carta(x,d)[1] < -37.6][0]
    x, d = capezzagna[lane]
    out = carta(x,d)
    edge = [(-24.9,-40.6),(-23.9,-41.6),(-14.4,-41.6),(-12.9,-40.4),(-12.5,-39.9),(out[0]-.2,out[1]-.62),(out[0]-.2,out[1]+.62),(-11.7,-37.6),(-11.,-36.2),(-10.8,-32.4),
            (-11.4,-29.5),(-24.4,-29.4)]
    q.face([(u,v,.026) for u,v in edge],'Ghiaia')
    g.draw('Road bed',0,0,0)
    p = city_parts()
    q = Plot(p,*centro,0.,griglia)
    casa_q = casa_colonica(p,*podere,2.05)
    fien_q = fienile(p,*piano(-13.,-31.2),1.92)
    # The brick threshing floor with its kerb of stone.
    q.block(-18.5,-36.1,.03,4.6,3.5,.05,'Pietra')
    q.block(-18.5,-36.1,.036,4.36,3.26,.052,'Cotto')
    for i in range(5):                       # wheat laid out to dry, raked into ridges
        for j in range(13):
            a = -20.3+.28*j
            s = .1*sin(1.7*j+i)
            q.face([(a,-37.4+.52*i+s,.064),(a+.28,-37.4+.52*i+.1*sin(1.7*j+1.7+i),.064),(a+.28,-37.02+.52*i,.115),(a,-37.02+.52*i,.115)],'Paglia')
            q.face([(a,-37.02+.52*i,.115),(a+.28,-37.02+.52*i,.115),(a+.28,-36.9+.52*i,.064),(a,-36.9+.52*i,.064)],'Paglia')
    # Hen house and bread oven on the left.
    f = Plot(q,-23.75,-35.7,0.,0.,2.05)
    f.block(0.,0.,.2,.72,.42,.4,'Mattone')
    capanna(f,.72,.42,.4,.12,'Coppo','Mattone',.035)
    for u in (-.22,0.,.22):
        arch(f,u,-.216,0.,.12,.17,.06,'Ombra',6)
        quad(f,u,-.22,.0,.12,.05,'Legno')
        quad(f,u,-.214,.25,.11,.07,'Ombra')
    # Pergola in front of the dwelling, a table laid under it.
    f = Plot(casa_q,-.98,-.72)
    for u in (-.36,0.,.36):
        for v in (-.17,.17):
            f.vertical(u,v,0.,.27,.011,'Legno',n=5)
        f.block(u,0.,.275,.014,.42,.014,'Legno')
    for v in (-.17,-.06,.06,.17):
        f.block(0.,v,.287,.82,.01,.01,'Legno')
    f.block(0.,-.02,.085,.46,.1,.012,'Tela')
    for u in (-.19,.19):
        f.block(u,-.02,.04,.012,.08,.08,'Legno')
    for v in (-.115,.075):
        f.block(0.,v,.048,.46,.03,.01,'Legno')
    for i in range(5):
        f.vertical(-.18+.09*i,-.04+.03*(i%2),.091,.112,.009,('Crosta','Rosso scuro','Bianco')[i%3],n=6)
    # Well, trough, wash on the line, dung heap, woodpile.
    f = Plot(q,-15.3,-35.4,0.,.3,2.)
    lathe(f,0.,0.,[(0.,.075),(.1,.075),(.1,.058),(.03,.056)],'Mattone chiaro',12)
    for s in (-1,1):
        f.block(s*.07,0.,.17,.016,.016,.16,'Legno')
    capanna(Plot(f),.17,.12,.25,.05,'Coppo','Legno',.02)
    f.tube((-.07,0.,.2),(.07,0.,.2),.014,'Legno',n=6)
    f = Plot(q,-15.,-39.7,0.,.12,2.1)
    for u in (-.4,0.,.4):
        f.vertical(u,0.,0.,.2,.008,'Legno',n=4)
    f.tube((-.4,0.,.19),(.4,0.,.19),.0025,'Tela',n=3)
    for i in range(11):
        if i != 5:
            w, h = caso.uniform(.045,.066), caso.uniform(.06,.12)
            f.block(-.36+.072*i,0.,.19-h/2,w,.004,h,caso.choice(('Tela','Tela','Tela','e8b8a0','5c86a6','d9a441')))
    f = Plot(q,-22.7,-33.6,0.,0.,2.)
    for j in range(3):
        for i in range(9-j):
            f.tube((-.12+.03*i+.015*j,-.05,.016+.026*j),(-.12+.03*i+.015*j,.05,.016+.026*j),.015,'Legno chiaro' if (i+j)%3 else 'Legno',n=6)
    trattore(p,*piano(-12.2,-34.6),2.1,griglia-2.5,'fieno')
    for i,(u,v) in enumerate(((-11.6,-33.),(-11.5,-32.4),(-10.9,-32.9))):
        rotoballa(Plot(q,u,v,0.,0.,2.),0.,0.,.08,.4+.3*i)
    # Kitchen garden behind a low fence.
    for i in range(5):
        q.block(-23.4,-41.+.62*i,.04,2.5,.4,.07,'Arato')
    for a,b,n in (((-24.9,-41.5),(-21.9,-41.5),9),((-24.9,-41.5),(-24.9,-37.7),11),((-21.9,-41.5),(-21.9,-37.7),11)):
        for i in range(n+1):
            u, v = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n
            q.vertical(u,v,0.,.3,.022,'Legno chiaro',n=4)
        q.tube((*a,.26),(*b,.26),.012,'Legno chiaro',n=4)
        q.tube((*a,.13),(*b,.13),.012,'Legno chiaro',n=4)
    p.draw('Podere',0,0,0)


fattoria()


def al_lavoro():
    """The harvest: the combine in the wheat, bales on the mown lucerne."""
    p = city_parts()
    mietitrebbia(p,*piano(-19.95,-63.35),2.25,griglia+pi)
    r = Random(6)
    for u0,u1,v0,v1,m in ((-19.4,-9.4,-22.2,-15.4,'Fieno'),(-3.,4.8,-57.6,-43.8,'Fieno'),(33.6,46.,-22.,-15.6,'Paglia')):
        for i in range(3):
            for j in range(4 if v1-v0 > 8. else 3):
                u, v = u0+(u1-u0)*(i+.5+r.uniform(-.2,.2))/3, v0+(v1-v0)*(j+.5+r.uniform(-.15,.15))/(4 if v1-v0 > 8. else 3)
                x, d = piano(u,v)
                if in_vista(x,d):
                    rotoballa(Plot(p,x,d,.02,griglia,grande(d)),0.,0.,.085,r.uniform(-.5,.5),m)
    trattore(p,*piano(1.6,-50.4),2.3,griglia,'')
    p.draw('Mietitura',0,0,0)


al_lavoro()


def staccionata(p, points, h=.2, passo=1.15):
    """A cattle fence of posts and two rails."""
    for (u,v),(s,t) in zip(points,points[1:]):
        n = max(1,round(hypot(s-u,t-v)/passo))
        for i in range(n):
            a, b = [(u+(s-u)*j/n,v+(t-v)*j/n) for j in (i,i+1)]
            (x,d), (e,f) = piano(*a), piano(*b)
            if not in_vista(x,d,1.5):
                continue
            k, w = grande(d), grande(f)
            p.vertical(x,d,0.,h*k*.62,.012*k,'Legno chiaro',n=5)
            for z in (.3,.54):
                p.tube((x,d,z*h*k),(e,f,z*h*w),.006*k,'Legno chiaro',n=4)


# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Caseificio')
caseificio = piano(-5.6,-34.4)


def casello(p, x, d, k):
    """The old cheese dairy of the villages: an octagon of brick whose upper walls are open lattices, a lantern for the steam on the roof."""
    q = Plot(p,x,d,0.,griglia+pi/8,k)
    r = .5                                   # to the corners
    a = r*cos(pi/8)
    lathe(q,0.,0.,[(0.,r),(.6,r)],'Mattone',8,pi/8)
    lathe(q,0.,0.,[(0.,1.02*r),(.07,1.02*r)],'Pietra',8,pi/8)
    lathe(q,0.,0.,[(.56,1.05*r),(.6,1.09*r),(.63,1.09*r)],'Mattone chiaro',8,pi/8)
    for i in range(8):
        f = Plot(q,0.,0.,0.,i*pi/4)
        if f.point(0,1)[1]-f.point(0,0)[1] < .06:
            continue
        gelosia(f,0.,-a,.3,.27,.22,7,7)
        if i%8 in (0,):
            quad(f,0.,-a-.005,0.,.17,.25,'Crema')
            quad(f,0.,-a-.01,0.,.13,.22,'honey')
        else:
            arch(f,0.,-a-.004,.09,.13,.15,.06,'Crema',6)
            arch(f,0.,-a-.009,.1,.105,.128,.05,'amber',6)
    for i in range(8):
        t = i*pi/4+pi/8
        q.block(.985*r*cos(t),.985*r*sin(t),.3,.05,.05,.58,'Mattone chiaro')
    lathe(q,0.,0.,[(.615,1.2*r),(.63,1.2*r),(.8,.34*r)],'Coppo',8,pi/8)
    for i in range(8):
        t = i*pi/4+pi/8
        q.tube((1.2*r*cos(t),1.2*r*sin(t),.632),(.34*r*cos(t),.34*r*sin(t),.803),.012,'Coppo nuovo',n=5)
    lathe(q,0.,0.,[(.78,.3*r),(.92,.3*r)],'Ombra',8,pi/8)
    for i in range(8):
        t = i*pi/4+pi/8
        q.block(.3*r*cos(t),.3*r*sin(t),.855,.03,.03,.14,'Mattone chiaro')
    lathe(q,0.,0.,[(.915,.44*r),(.925,.44*r),(1.,.02)],'Coppo',8,pi/8)
    q.vertical(0.,0.,1.,1.1,.006,'Ferro',n=4)
    return q


def forma(q, u, v, z, r=.05, h=.052, m='Crosta', upright=False):
    """A wheel of cheese. It is drawn much too large, so that one can see what it is."""
    if upright:
        q.tube((u,v-h/2,z+r),(u,v+h/2,z+r),r,m,n=12)
        q.tube((u,v-h/2-.002,z+r),(u,v-h/2,z+r),.8*r,'Pasta',n=10)
    else:
        q.vertical(u,v,z,z+h,r,m,n=12)
        q.vertical(u,v,z+h,z+h+.002,.82*r,'Pasta',n=10)


def carretto(p, x, d, k, turn, n=6):
    """A flat cart full of cheese."""
    q = Plot(p,x,d,.03,turn,k)
    q.block(0.,0.,.075,.42,.19,.016,'Legno chiaro')
    for u in (-.13,.13):
        for s in (-1,1):
            ruota(q,u,s*.085,.034,.034,.016,'Gomma','Acciaio')
    q.tube((-.21,-.05,.08),(-.25,-.05,.19),.006,'Ferro',n=4)
    q.tube((-.21,.05,.08),(-.25,.05,.19),.006,'Ferro',n=4)
    q.tube((-.25,-.05,.19),(-.25,.05,.19),.006,'Ferro',n=4)
    for i in range(n):
        forma(q,-.135+.135*(i%3),0. if n <= 3 else -.05+.1*(i//3%2),.083+.055*(i//6))
    if n > 6:
        return q
    forma(q,.07,.0,.138)
    return q


def latteria():
    """The dairy with its store: behind the arches the wheels ripen on their shelves."""
    p, g = city_parts(), city_parts()
    q = Plot(g,*centro,0.,griglia)
    q.face([(u,v,.026) for u,v in ((-8.8,-39.2),(-8.1,-40.2),(1.2,-40.2),(1.9,-39.4),(1.9,-31.6),(1.2,-31.),(-7.4,-31.),(-7.9,-31.6))],'Ghiaia')
    lane = min(capezzagna,key=lambda s: abs(carta(*s)[1]+37.4))
    a, b = carta(*lane)
    q.face([(a+.2,b-.6,.024),(-8.3,b-.6,.024),(-8.3,b+.6,.024),(a+.2,b+.6,.024)],'Ghiaia')
    g.draw('Road bed',0,0,0)
    k = 1.86
    casello(p,*piano(-6.2,-33.9),k)
    # The store: five open arches with shelves of cheese in the light.
    q = Plot(p,*piano(-1.8,-33.4),0.,griglia,k)
    L, D, H = 2.3, .92, .56
    y = -D/2
    arcata(q,-L/2,L/2,y,0.,H,5,.175,.3,.07,'Crema','Crema')
    q.block(0.,D/2-.02,H/2,L,.04,H,'Crema')
    for u in (-L/2+.02,L/2-.02):
        q.block(u,.015,H/2,.04,D-.11,H,'Crema')
    q.face([(-L/2,y,.008),(L/2,y,.008),(L/2,D/2,.008),(-L/2,D/2,.008)],'Cotto')
    q.face([(-L/2,-.06,0.),(L/2,-.06,0.),(L/2,-.06,H),(-L/2,-.06,H)],'Ombra chiara')
    for i in range(5):
        u = -L/2+(i+.5)*L/5
        archivolt(q,u,y-.01,.3,.175,.175,.03,.012,'Mattone chiaro',8)
        if i != 2:
            for j in range(4):
                q.block(u,-.14,.05+.105*j,.36,.13,.012,'Legno chiaro')
                for c in range(3):
                    forma(q,u-.115+.115*c,-.14,.057+.105*j,.05,.056)
    q.block(-L/2+.5*L,y-.09,.505,.5,.2,.02,'Legno')
    quad(q,-L/2+.5*L,y+.075,0.,.3,.4,'honey')
    q.block(0.,y-.01,H-.02,L,.02,.03,'Mattone chiaro')
    capanna(q,L,D,H,.26,'Coppo nuovo','Crema')
    f = Plot(q,0.,0.,0.,-pi/2)
    for v in (-.2,.2):
        finestra(f,v,-L/2,.22,.1,.15,glass='honey')
    camino(q,.7,.18,.6,.9)
    lathe(q,-.6,.0,[(.74,.07),(.88,.07),(.9,.1),(.95,.02)],'Acciaio',10)
    # A second row of wheels in the open: carts in front of the store.
    for u,v,t,n in ((-5.4,-36.6,.25,6),(-3.7,-36.9,-.3,6),(-1.9,-36.7,.1,6),(.1,-36.9,.4,3)):
        carretto(p,*piano(u,v),k*1.12,griglia+t,n)
    f = Plot(p,*piano(-7.5,-35.9),0.,griglia,k)
    for i in range(9):                       # churns
        u, v = -.16+.075*(i%5), -.02+.08*(i//5)
        lathe(f,u,v,[(0.,.03),(.07,.03),(.09,.017),(.11,.017),(.112,.022),(.122,.022)],'Acciaio',8)
    # The milk lorry, a small one.
    x, d = piano(-.9,-38.6)
    c = Plot(p,x,d,.03,griglia+pi,k)
    c.block(.27,0.,.12,.13,.17,.17,'Bianco')
    c.block(.337,0.,.155,.006,.15,.07,'Nero lucido')
    c.block(.3,-.087,.155,.06,.006,.06,'Nero lucido')
    c.block(-.02,0.,.05,.66,.13,.025,'Ferro')
    c.tube((-.36,0.,.145),(.17,0.,.145),.078,'Acciaio',n=14)
    for u in (-.36,-.1,.16):
        c.tube((u,0.,.145),(u+.012,0.,.145),.081,'Treno azzurro',n=14)
    for u in (-.24,.25):
        for s in (-1,1):
            ruota(c,u,s*.075,.04,.04,.03,'Gomma','Acciaio')
    p.draw('Caseificio',0,0,0)


latteria()


# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Vacche rosse')
mandria = Random(1200)
profilo_vacca = (-.5,0.),(-1.,.3),(-.92,.74),(-.4,1.),(.4,1.),(.92,.74),(1.,.3),(.5,0.)


def mucca(p, x, d, l, turn, posa='pascola', coat='Manto rosso', white=.3):
    """A cow of length l with its head at +u: grazing, standing or lying down."""
    q = Plot(p,x,d,.02,turn,l)
    giu = -.25 if posa == 'giace' else 0.
    rows = [(-.44,.07,.42,.58),(-.4,.115,.33,.62),(-.24,.135,.3,.615),(-.02,.15,.27,.6),(.16,.135,.29,.625),(.27,.1,.33,.63),(.33,.06,.42,.61)]
    skin = [[(u,w*o,giu+a+(b-a)*t) for o,t in profilo_vacca] for u,w,a,b in rows]
    patches = [(mandria.uniform(-.4,.3),mandria.randrange(7)) for _ in range(3)] if white else []
    def tone(i, j):
        u = (rows[i][0]+rows[i+1][0])/2
        return 'Manto bianco' if any(abs(u-a)+.075*abs(j-b) < white for a,b in patches) else coat
    for i,(a,b) in enumerate(zip(skin,skin[1:])):
        for j in range(7):
            q.face([a[j],b[j],b[j+1],a[j+1]],tone(i,j))
    q.face(skin[0],coat)
    q.face(skin[-1][::-1],coat)
    s = mandria.uniform(-.06,.06)
    if posa == 'pascola':
        neck, poll, nose = (.3,0.,.5), (.45,s,.24), (.52,1.5*s,.05)
    else:
        neck, poll, nose = (.3,0.,.54+giu), (.46,s,.72+giu), (.6,1.6*s,.6+giu)
    q.tube(neck,poll,.1,coat,.062,7)
    q.tube(poll,nose,.062,'Manto bianco' if white > .25 else coat,.042,7)
    n = Vector(nose)+(Vector(nose)-Vector(poll)).normalized()*.02
    q.tube(nose,tuple(n),.043,'Muso',.036,7)
    for o in (-1,1):
        q.tube((poll[0]-.01,poll[1]+o*.05,poll[2]+.03),(poll[0]-.02,poll[1]+o*.12,poll[2]+.035),.022,coat,.006,4)
        q.tube((poll[0]-.02,poll[1]+o*.035,poll[2]+.05),(poll[0]+.02,poll[1]+o*.085,poll[2]+.12),.01,'Tela',.003,4)
    if posa == 'giace':
        q.tube((.18,-.1,.05),(.34,-.13,.04),.03,coat,.02,4)
        q.tube((-.28,-.12,.05),(-.1,-.17,.03),.04,coat,.02,4)
    else:
        for i,(u,o) in enumerate(((-.34,-1),(-.34,1),(.22,-1),(.22,1))):
            e = u+mandria.uniform(-.05,.05)
            q.tube((u,.08*o,.36),(e,.08*o,.17),.036,coat,.022,5)
            q.tube((e,.08*o,.17),(e,.08*o,0.),.022,'Manto bianco' if white else coat,.02,5)
        q.tube((-.2,0.,.33),(-.2,0.,.23),.07,'Muso',.045,7)
    q.tube((-.44,0.,.57+giu),(-.47,.02,.27+max(0.,-giu)*.2),.014,coat,.009,4)


def pascolo():
    p = city_parts()
    # In real metres: a cow is 2.4 m long and 1.4 m high.
    folk = [(-20.4,-44.4,0),(-22.6,-46.2,1),(-25.4,-44.5,0),(-18.9,-47.,2),(-27.6,-47.2,0),(-23.8,-48.8,0),(-20.6,-50.,1),(-30.4,-45.3,0),(-31.6,-48.9,2),
            (-26.6,-51.2,0),(-28.6,-54.,1),(-24.4,-53.8,0),(-22.4,-52.4,0),(-33.8,-46.6,0),(-34.6,-51.4,1),(-31.4,-53.2,0),(-29.7,-50.6,1),(-25.6,-56.4,0),(-31.8,-56.8,0),(-36.4,-49.4,0)]
    for i,(u,v,how) in enumerate(folk):
        x, d = piano(u,v)
        t = (.2,2.7,.9,3.5,-.5,2.2,.05,3.9,2.95,-.25,3.3,.55)[i%12]
        mucca(p,x,d,.285*grande(d)*(1. if i%6 else .7),griglia+t,('pascola','in piedi','giace')[how],'Manto rosso' if i%3 else 'Manto rosso scuro',(.3,.0,.24,.36,.0,.28)[i%6])
    q = Plot(p,*piano(-29.2,-43.6),0.,griglia,2.5)              # trough
    q.block(0.,0.,.045,.5,.12,.09,'Cemento chiaro')
    q.block(0.,0.,.091,.46,.08,.004,'7fa6a4')
    staccionata(p,[(-38.8,-42.7),(-15.6,-42.7)])
    staccionata(p,[(-38.8,-58.6),(-38.8,-42.7)])
    lane = [carta(x,d) for x,d in accanto(capezzagna,-.95) if -58.6 < carta(x,d)[1] < -42.7]
    staccionata(p,lane[::2])
    p.draw('Vacche rosse',0,0,0)


pascolo()


def gallina(p, x, d, k, turn, m='Tela'):
    q = Plot(p,x,d,.03,turn,k)
    q.tube((-.016,0.,.024),(.012,0.,.026),.012,m,.009,6)
    q.tube((-.016,0.,.026),(-.034,0.,.044),.009,m,.003,4)
    q.tube((.012,0.,.028),(.022,0.,.045),.007,m,.005,5)
    q.block(.024,0.,.053,.01,.003,.01,'Rosso treno')
    q.tube((.022,0.,.044),(.032,0.,.043),.003,'Ocra',.001,3)
    for s in (-1,1):
        q.tube((0.,s*.005,.016),(0.,s*.005,0.),.0016,'Ocra',n=3)


def airone(p, x, d, z, k, turn):
    """A little egret beside the water."""
    q = Plot(p,x,d,z,turn,k)
    for s in (-1,1):
        q.tube((0.,s*.006,.05),(0.,s*.006,0.),.0022,'Nero',n=3)
    q.tube((-.045,0.,.055),(.02,0.,.075),.016,'Airone',.013,6)
    q.tube((.02,0.,.075),(.014,0.,.115),.008,'Airone',.005,5)
    q.tube((.014,0.,.115),(.03,0.,.13),.006,'Airone',.006,5)
    q.tube((.03,0.,.13),(.056,0.,.124),.003,'Nero',.001,3)


def anatra(p, x, d, k, turn, m='Ombra chiara'):
    q = Plot(p,x,d,acqua+.004,turn,k)
    q.tube((-.026,0.,.012),(.016,0.,.01),.013,m,.011,6)
    q.tube((-.026,0.,.012),(-.042,0.,.022),.009,m,.002,4)
    q.tube((.016,0.,.012),(.024,0.,.032),.006,m,.007,5)
    q.tube((.024,0.,.034),(.04,0.,.031),.004,'Ocra',.002,4)


def cortile_vivo():
    p = city_parts()
    r = Random(21)
    for i in range(24):
        u, v = r.uniform(-22.8,-16.6), r.uniform(-40.6,-37.4)
        gallina(p,*piano(u,v),2.6,r.uniform(0.,tau),('Tela','Manto rosso','Tela','Ombra chiara')[i%4])
    for i,u in enumerate((-31.,-22.4,-15.2,-11.6,-2.6,.8,11.4,18.6)):
        x, d = piano(u,canale+(1.55 if i%2 else -1.5))
        airone(p,x,d,.0,2.1,r.uniform(0.,tau))
    for u,v,k in ((-16.4,-44.1,2.4),(-24.8,-46.1,2.4),(-28.6,-49.2,2.5),(-20.8,-54.6,2.7)):       # among the cattle
        airone(p,*piano(u,v),.02,k,r.uniform(0.,tau))
    for i in range(12):
        u = (-18.4,-3.4,3.2,14.4)[i%4]+r.uniform(-1.2,1.2)
        anatra(p,*piano(u,canale+r.uniform(-.6,.6)),2.4,griglia+(0. if i%4 else pi)+r.uniform(-.5,.5),('Ombra chiara','Tela','Verde autostrada')[i%3])
    # The dog of the farm and the brick bridge of the lane.
    q = Plot(p,*piano(-15.6,-38.2),.03,.8,2.2)
    q.tube((-.035,0.,.045),(.03,0.,.048),.016,'Ombra chiara',.017,6)
    q.tube((.03,0.,.055),(.05,0.,.075),.011,'Ombra chiara',.012,5)
    q.tube((.05,0.,.077),(.074,0.,.07),.008,'Ombra chiara',.005,5)
    q.tube((-.035,0.,.05),(-.065,0.,.075),.005,'Ombra chiara',.002,4)
    for u in (-.03,.025):
        for s in (-1,1):
            q.tube((u,s*.01,.04),(u,s*.01,0.),.005,'Ombra chiara',n=4)
    p.draw('Animali del cortile',0,0,0)
    p = city_parts()
    x, d = piano(-7.7,canale)
    q = Plot(p,x,d,0.,griglia-pi/2)          # along the lane, towards the viewer
    q.block(0.,0.,.012,3.4,1.24,.06,'Carrareccia')
    for s in (-1,1):
        q.block(0.,s*.66,.09,3.5,.12,.34,'Mattone')
        q.block(0.,s*.66,.27,3.56,.17,.035,'Pietra')
    f = Plot(q,0.,0.,0.,pi/2)
    for s in (-1,1):
        q.block(s*1.15,0.,-.17,.36,1.2,.33,'Mattone')
    p.draw('Ponte sul canale',0,0,0)


cortile_vivo()


def ciclista(p, x, d, z, k, turn, maglia, corsa=True):
    """A person on a bicycle, bent over the bars in a race and upright on the way to the fields."""
    q = Plot(p,x,d,z,turn,k)
    for u in (-.052,.052):
        ring = [(u+.034*cos(tau*i/12),0.,.035+.034*sin(tau*i/12)) for i in range(12)]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            q.tube(a,b,.0028,'Gomma',n=3)
    for a,b in (((-.052,0.,.035),(-.012,0.,.082)),((-.012,0.,.082),(.036,0.,.078)),((.036,0.,.088),(.052,0.,.035)),((.036,0.,.078),(-.002,0.,.035)),((-.052,0.,.035),(-.002,0.,.035))):
        q.tube(a,b,.0024,maglia,n=3)
    q.tube((.04,-.02,.094),(.04,.02,.094),.0026,'Gomma',n=3)
    spalla = (.026,0.,.142) if corsa else (-.004,0.,.158)
    q.tube((-.014,0.,.092),spalla,.0125,maglia,.0165,7)
    q.tube((spalla[0]+.004,0.,spalla[2]+.004),(spalla[0]+.013,0.,spalla[2]+.03),.0085,'Pelle',.0095,6)
    q.tube((spalla[0]+.01,0.,spalla[2]+.026),(spalla[0]+.016,0.,spalla[2]+.036),.0125,'Bianco' if corsa else 'Paglia',.006,6)
    for s in (-1,1):
        q.tube((spalla[0],s*.017,spalla[2]-.004),(.038,s*.018,.096),.0045,'Pelle',n=4)
        g = (.024,s*.011,.072) if s > 0 else (.018,s*.011,.092)
        f = (-.004,s*.012,.02) if s > 0 else (.006,s*.012,.05)
        q.tube((-.012,s*.008,.092),g,.0082,'Nero',.0065,5)
        q.tube(g,f,.006,'Pelle',.0045,5)


def pedali():
    p = city_parts()
    r = Random(8)
    maglie = ('c0392f','2f7fae','d9a441','f2efe8','3f8f63','c0392f','5b4a8a','e07a3a')
    # A club on its evening ride out of the fields.
    i0 = min(range(len(capezzagna)),key=lambda i: abs(capezzagna[i][1]+51.))
    for i in range(9):
        a, b = capezzagna[i0-i//2*1], capezzagna[i0-i//2-1]
        t = atan2(b[1]-a[1],b[0]-a[0])
        k = grande(a[1])*1.06
        o = (.15 if i%2 else -.13)*k
        x, d = a[0]-sin(t)*o, a[1]+cos(t)*o
        ciclista(p,x,d,.055,k,t,maglie[i%8])
    for u,s,m in ((-18.4,1,3),(-12.6,1,0),(-11.9,1,6),(-3.2,-1,4),(2.4,1,1),(3.1,1,2),(-24.,-1,7),(9.4,-1,5),(-31.,1,2)):
        x, d = piano(u,-13.84)
        ciclista(p,x,d,.04,1.2,griglia+(0. if s > 0 else pi),maglie[m],m%3 == 0)
    for i,(j,m) in enumerate(((6,6),(9,3))):
        a, b = capezzagna[j], capezzagna[j+1]
        t = atan2(b[1]-a[1],b[0]-a[0])
        k = grande(a[1])*1.06
        ciclista(p,a[0]+.12*sin(t),a[1]-.12*cos(t),.055,k,t,maglie[m],False)
    p.draw('Ciclisti',0,0,0)


pedali()


# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Reggio')
fuori = sul_ponte(25.6)[:2]


def dietro(x, d):
    """Behind the motorway and clear of the road that comes down from the bridges."""
    x, d = x-arco_at[0], d-arco_at[1]
    o, v = x*cos(asse_ponti)+d*sin(asse_ponti), d*cos(asse_ponti)-x*sin(asse_ponti)
    return carta(x+arco_at[0],d+arco_at[1])[1] > 14.6 and (v > 27. or abs(o) > (2.9 if 17. < v < 23. else 1.7))


def ottagono(b, u, v, rows, m):
    lathe(b,u,v,rows,m,8,pi/8)


def san_prospero():
    """The octagonal bell tower of 1536, three orders high and never finished, beside its basilica."""
    b = city_parts()
    for i,(z,h,r) in enumerate(((.3,1.62,.86),(2.02,1.5,.82),(3.62,1.36,.78))):
        ottagono(b,0.,0.,[(z,r),(z+h,r)],('cdbfa8','d3c6b0','d6cab5')[i])
        ottagono(b,0.,0.,[(z+h-.02,1.03*r),(z+h+.05,1.13*r),(z+h+.11,1.13*r)],'e8dfcd')
        for k in range(8):
            f = Plot(b,0.,0.,0.,k*pi/4)
            if f.point(0,1)[1]-f.point(0,0)[1] < .05:
                continue
            a = r*cos(pi/8)
            arch(f,0.,-a-.012,z+.3,.36,h*.64,.18,'e8dfcd',6)
            arch(f,0.,-a-.024,z+.34,.27,h*.58,.135,'5d5046' if i < 2 else '463c36',6)
            for s in (-1,1):
                f.block(s*.28,-a-.012,z+h/2,.07,.05,h,'e2d8c4')
    ottagono(b,0.,0.,[(0.,.95),(.22,.95),(.3,.88)],'b9ab94')
    for k in range(8):                       # the walls stop where the money ran out
        t = k*pi/4+pi/8
        b.block(.68*cos(t),.68*sin(t),5.12+.05*(k%3),.2,.2,.18+.1*(k%3),'c3b59d')
    # Nave, crossing and apse of the church on its right.
    q = Plot(b,2.5,.5)
    q.block(0.,0.,.75,2.9,1.1,1.5,'e9cfa2')
    capanna(q,2.9,1.1,1.5,.4,'b1684c','e9cfa2',.06)
    q.block(-.4,0.,.95,.95,1.9,1.9,'e5c795')
    capanna(Plot(q,-.4,0.,0.,pi/2),1.9,.95,1.9,.32,'a9634a','e5c795',.06)
    ottagono(q,-.4,0.,[(2.,.56),(2.62,.56)],'efdcb8')
    ottagono(q,-.4,0.,[(2.6,.64),(2.66,.64),(3.05,.1)],'a9634a')
    lathe(q,-1.5,0.,[(0.,.48),(1.15,.48),(1.2,.54),(1.55,.03)],'e5c795',10)
    return b


def duomo():
    """The cathedral from behind: apse, dome over the crossing and the octagonal tower with the gilded Madonna at the far end."""
    b = city_parts()
    b.block(0.,.7,.8,1.5,3.4,1.6,'d69a72')
    capanna(Plot(b,0.,.7,0.,pi/2),3.4,1.5,1.6,.5,'a9634a','d69a72',.06)
    b.block(0.,-.2,.85,3.,1.2,1.7,'dba57e')
    capanna(Plot(b,0.,-.2),3.,1.2,1.7,.38,'b1684c','dba57e',.06)
    lathe(b,0.,-1.,[(0.,.6),(1.25,.6),(1.3,.67),(1.7,.03)],'c98a66',12)
    ottagono(b,0.,-.2,[(1.8,.74),(2.5,.74)],'e6cba4')
    ottagono(b,0.,-.2,[(2.48,.82),(2.56,.82),(2.95,.6),(3.2,.2)],'9c5b45')
    ottagono(b,0.,-.2,[(3.15,.15),(3.42,.15),(3.44,.2),(3.6,.02)],'e6cba4')
    for k in range(8):
        f = Plot(b,0.,-.2,0.,k*pi/4)
        if f.point(0,1)[1]-f.point(0,0)[1] > .05:
            arch(f,0.,-.69,1.98,.2,.36,.1,'5d5046',6)
    # Tower and statue over the west front.
    ottagono(b,.0,2.3,[(1.6,.62),(3.55,.62)],'c9805d')
    for z in (2.5,3.5):
        ottagono(b,.0,2.3,[(z,.7),(z+.09,.7)],'ead9bd')
    ottagono(b,.0,2.3,[(3.59,.68),(3.8,.4),(3.86,.32)],'9c5b45')
    for k in range(8):
        f = Plot(b,0.,2.3,0.,k*pi/4)
        if f.point(0,1)[1]-f.point(0,0)[1] > .05:
            arch(f,0.,-.585,2.68,.26,.66,.13,'ead9bd',6)
            arch(f,0.,-.596,2.72,.18,.58,.09,'463c36',6)
    lathe(b,0.,2.3,[(3.86,.2),(4.2,.13),(4.42,.15),(4.5,.06),(4.58,.09),(4.68,.02)],'Oro',8)
    return b


def ghiara():
    """The basilica of the Ghiara: a Greek cross of brick, a slender dome and a bell tower of its own."""
    b = city_parts()
    for w,l in ((3.5,1.35),(1.35,3.5)):
        b.block(0.,0.,.95,w,l,1.9,'c98563')
    capanna(Plot(b),3.5,1.35,1.9,.4,'a9634a','c98563',.06)
    capanna(Plot(b,0.,0.,0.,pi/2),3.5,1.35,1.9,.401,'a9634a','c98563',.06)
    for i in (-1,1):
        for j in (-1,1):
            b.block(1.15*i,1.15*j,.6,1.15,1.15,1.2,'d2926d')
            lathe(b,1.15*i,1.15*j,[(1.2,.5),(1.35,.5),(1.55,.32),(1.66,.05)],'a9634a',8,pi/8)
    lathe(b,0.,0.,[(2.1,.8),(3.15,.8)],'d2926d',16)
    lathe(b,0.,0.,[(3.12,.86),(3.2,.9),(3.25,.88)],'f1e4cc',16)
    for i in range(16):
        t = tau*(i+.5)/16
        if sin(t) < .1:
            f = Plot(b,0.,0.,0.,t+pi/2)
            if i%2:
                arch(f,0.,-.81,2.4,.17,.52,.085,'f1e4cc',6)
                arch(f,0.,-.82,2.43,.12,.46,.06,'4a4644',6)
            f.block(.155,-.795,2.63,.05,.05,1.02,'f1e4cc')
    lathe(b,0.,0.,[(3.25,.84),(3.55,.8),(3.85,.68),(4.1,.5),(4.26,.3),(4.33,.18)],'a7a8a4',16)
    for i in range(8):
        t = tau*(i+.5)/8
        rows = [(3.25,.845),(3.55,.81),(3.85,.69),(4.1,.51),(4.3,.24)]
        for (z,r),(h,s) in zip(rows,rows[1:]):
            b.tube((r*cos(t),r*sin(t),z),(s*cos(t),s*sin(t),h),.026,'d8d6cd',n=4)
    lathe(b,0.,0.,[(4.3,.2),(4.38,.2),(4.38,.13),(4.78,.13),(4.8,.18),(4.86,.16),(5.05,.02)],'f1e4cc',10)
    lathe(b,0.,0.,[(5.04,.045),(5.11,.045),(5.16,.01)],'Oro',8)
    q = Plot(b,-1.75,1.5)
    q.block(0.,0.,1.75,.62,.62,3.5,'c07a59')
    for z in (1.4,2.5,3.5):
        q.block(0.,0.,z,.7,.7,.07,'f1e4cc')
    for k in range(4):
        f = Plot(q,0.,0.,0.,k*pi/2)
        if f.point(0,1)[1]-f.point(0,0)[1] > .05:
            arch(f,0.,-.322,2.66,.26,.66,.13,'463c36',6)
    ottagono(q,0.,0.,[(3.5,.31),(4.1,.31)],'d2926d')
    ottagono(q,0.,0.,[(4.08,.37),(4.14,.37),(4.3,.27),(4.42,.08),(4.62,.02)],'a7a8a4')
    return b


def teatro():
    """The town theatre from the rear: the high stage house, the long roofs and the statues along the parapet."""
    b = city_parts()
    b.block(0.,.9,.62,4.2,2.4,1.24,'f0e2c4')
    b.block(0.,.9,1.25,4.34,2.54,.07,'fbf3e1')
    padiglione(Plot(b,0.,.9),3.9,2.1,1.28,.42,'a9634a',.02)
    b.block(0.,-.5,1.,2.3,1.5,2.,'ecdcba')
    b.block(0.,-.5,2.,2.42,1.62,.08,'fbf3e1')
    padiglione(Plot(b,0.,-.5),2.3,1.5,2.04,.42,'b1684c',.04)
    for i in range(6):
        quad(b,-.9+.36*i,-1.262,.3,.15,.42,'6b5a4a')
        quad(b,-.9+.36*i,-1.262,1.,.15,.42,'6b5a4a' if i%3 else 'e9b56a')
    for s in (-1,1):
        for i in range(4):
            quad(b,s*(1.36+.2*i),-.312,.62,.1,.34,'6b5a4a')
    for i in range(15):
        b.vertical(-2.05+4.1*i/14,2.05,1.28,1.52,.035,'fbf3e1',.022,n=5)
        if i < 5:
            for s in (-1,1):
                b.vertical(s*2.08,-.2+.5*i,1.28,1.5,.035,'fbf3e1',.022,n=5)
    return b


def officine(w, l, n, wall, roof, glass, h=.62, tooth=.46):
    """A hall of the old engineering works. Its saw-tooth roof turns the glass to the north, to the viewer."""
    b = city_parts()
    b.block(0.,0.,h/2,w,l,h,wall)
    b.block(0.,0.,h,w+.05,l+.05,.05,'d9c6a6')
    bays = max(3,round(w/.62))
    for i in range(bays):
        u = -w/2+(i+.5)*w/bays
        quad(b,u,-l/2-.02,.1,.66*w/bays,h-.24,glass if i%3 else 'amber')
        b.block(u-w/bays/2,-l/2-.02,h/2,.08,.08,h,'d9c6a6')
        for z in (.3,.6):
            b.block(u,-l/2-.026,.1+(h-.24)*z,.66*w/bays,.012,.016,wall)
    step = l/n
    for i in range(n):
        v0, v1 = -l/2+i*step, -l/2+(i+1)*step
        z = h+.03
        b.face([(-w/2,v0+.04,z),(w/2,v0+.04,z),(w/2,v0+.16,z+tooth),(-w/2,v0+.16,z+tooth)],glass)
        b.face([(-w/2,v0+.16,z+tooth),(w/2,v0+.16,z+tooth),(w/2,v1,z),(-w/2,v1,z)],roof)
        b.face([(-w/2,v1,z),(-w/2,v0+.04,z),(-w/2,v0+.16,z+tooth)],wall)
        b.face([(w/2,v0+.04,z),(w/2,v1,z),(w/2,v0+.16,z+tooth)],wall)
        b.block(0.,v0+.155,z+tooth,w+.03,.05,.03,'d9c6a6')
        for j in range(1,2*bays):
            u = -w/2+(j-.36)*w/bays/2        # never at a quarter or half of the pane, or the baker drops the glass
            b.tube((u,v0+.038,z),(u,v0+.155,z+tooth),.012,wall,n=3)
    return b


def stadio():
    """Four separate stands round a rectangle of grass."""
    b = city_parts()
    b.block(0.,0.,.03,4.6,3.,.06,'7da24c')
    for i in range(6):
        b.block(-1.92+.768*i,0.,.062,.384,3.,.008,'93b75c')
    for k,(w,far,h) in enumerate(((5.,2.05,1.15),(3.3,2.9,.95),(5.,2.05,1.5),(3.3,2.9,.95))):
        f = Plot(b,0.,0.,0.,k*pi/2)
        f.face([(-w/2,far-.35,.1),(w/2,far-.35,.1),(w/2,far+.6,h),(-w/2,far+.6,h)],('b9433a','4b78a8','4b78a8','b9433a')[k])
        f.face([(w/2,far+.6,0.),(-w/2,far+.6,0.),(-w/2,far+.6,h),(w/2,far+.6,h)],'e9e4da')
        for s in (-1,1):
            t = [(s*w/2,far-.35,0.),(s*w/2,far+.6,0.),(s*w/2,far+.6,h),(s*w/2,far-.35,.1)]
            f.face(t if s > 0 else t[::-1],'e9e4da')
        f.block(0.,far+.2,h+.34,w+.1,1.2,.05,'f3f0e8')
        for i in range(6):
            u = -w/2+w*i/5
            f.vertical(u,far+.64,0.,h+.52,.035,'dfe3e4',n=4)
            f.tube((u,far+.64,h+.5),(u,far-.36,h+.38),.02,'dfe3e4',n=4)
    for i in (-1,1):
        for j in (-1,1):
            b.vertical(3.35*i,2.6*j,0.,2.4,.04,'dfe3e4',n=5)
            b.block(3.35*i,2.6*j,2.5,.5,.1,.3,'f7f3e6')
    return b


surface('Oro','e8b548',.24,.85,glow=.35)
town.avenue([fuori,(-6.4,36.),(-7.6,46.),(-7.9,60.),(-7.2,78.),(-6.6,103.)],.62)
town.avenue([(-34.,45.),(-20.,40.),(-7.2,42.),(6.,47.),(20.,56.),(44.,70.)],.7)
town.reserve(*sul_ponte(20.)[:2],5.,5.)
monumenti = {'San Prospero':(-7.7,.4625), 'Duomo':(-4.55,.4625), 'Ghiara':(-1.95,.4595), 'Teatro':(-2.9,.4685)}
for name,parts,u,top,turn,k,flood in (
        ('San Prospero',san_prospero(),*monumenti['San Prospero'],.1,.92,.3), ('Duomo',duomo(),*monumenti['Duomo'],-.12,.9,.26),
        ('Ghiara',ghiara(),*monumenti['Ghiara'],.2,.86,.3), ('Teatro',teatro(),*monumenti['Teatro'],-.1,.7,.22),
        ('Stadio',stadio(),-14.4,.486,.3,.92,.25)):
    town.put(parts,*town.spot(u,top),turn,scale=k,name=name,flood=flood)
# The old Reggiane works lie right behind the motorway, with nothing in front of them but trees.
for i,(parts,u,v) in enumerate(((officine(5.2,3.,5,'b06a50','97938c','cool'),.5,18.9),(officine(4.4,3.,5,'c08a69','a3664e','smoke'),5.4,18.9),
                                (officine(4.6,2.6,4,'b57a60','9a9692','cool'),-5.,19.3))):
    town.put(parts,*piano(u,v),griglia,scale=.85,name=f'Officine {i+1}',flood=.16)
b = city_parts()
b.vertical(0.,0.,0.,2.7,.15,'b4705a',.1,n=10)
b.vertical(0.,0.,2.66,2.76,.13,'d9c6a6',n=10)
b.block(.9,.1,.9,.34,.34,1.8,'d0b48e')
b.vertical(.9,.1,1.8,2.3,.36,'e2d3b8',n=12)
b.vertical(.9,.1,2.3,2.42,.38,'a9634a',.05,n=12)
town.put(b,*piano(2.7,21.5),griglia,name='Ciminiera',flood=.1)
town.reserve(*piano(1.4,16.2),18.,3.4,griglia)


def campanile(h, w):
    """The brick tower of a parish church, with its nave."""
    b = city_parts()
    b.block(0.,0.,h/2,w,w,h,'b87a5e')
    b.block(0.,0.,h,1.16*w,1.16*w,.05,'ead9bd')
    padiglione(Plot(b),w,w,h+.03,.9*w,'a9634a',.05)
    arch(b,0.,-w/2-.012,h-.95*w,.5*w,.72*w,.25*w,'463c36',6)
    b.block(1.1*w,.6*w,.24*h,1.5*w,2.6*w,.48*h,'e6cba4')
    capanna(Plot(b,1.1*w,.6*w,0.,pi/2),2.6*w,1.5*w,.48*h,.4*w,'a9634a','e6cba4',.04)
    return b


for i,(u,top,h,w) in enumerate(((3.3,.453,2.6,.5),(-12.7,.451,2.7,.5),(12.6,.452,2.8,.52),(7.7,.449,2.4,.46),(18.6,.457,2.7,.5),(-19.4,.455,2.8,.54))):
    town.put(campanile(h,w),*town.spot(u,top),.2+.1*i,scale=.95,name=f'Campanile {i+1}',flood=.24)


def quartiere(x, d):
    q, v = town.rng.random(), carta(x,d)[1]
    if v < 21.:
        return 'field' if q < .5 else 'industry' if q < .75 else 'villas'
    if d < 62. and x < 6.:
        return 'old' if q < .62 else 'quarter' if q < .88 else 'park'
    return 'villas' if q < .42 else 'quarter' if q < .62 else 'industry' if q < .72 else 'park' if q < .9 else 'field'


town.fill(quartiere,walls=('f0d08a','e6b765','f3e0b0','e09a68','cf7c5f','f3ead8','e8b79c'),
          roofs=('b87156','a5614a','c58665','945a46'),roof=('hip','gable','hip'),old=('gable','hip'),rise=.18,
          lamps=0,glow=1.2,lit=.34,cypress=.04,slabs=(4,5,6),leafy=.85,apron=.5,where=dietro,fit=True)
town.stats()


# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Appennino')
bd.plain('Campagna',31,near=102.,far=140.,level=town.base(102.)-.05,top=.4285,haze=(.26,.44),paint=60.,villages=0.)
bd.mountains('Crinale',[(-40,.9),(-30,1.4),(-24,1.1),(-19,1.6),(-15.4,1.5),(-12.8,1.9),(-11.2,2.35),(-10.1,2.9),(-9.5,3.05),(-8.7,2.5),(-7.8,2.15),(-6.6,1.75),(-5.,1.9),(-3.9,2.05),
    (-2.9,2.5),(-2.,2.05),(-.9,1.9),(.3,2.3),(1.2,1.85),(2.6,1.6),(4.4,1.8),(6.4,1.45),(9.,1.55),(12.,1.25),(15.4,1.5),(19.,1.15),(24.,1.3),(30.,1.),(40.,.8)],
    d=214.,foot=.4265,haze=.45,sky=.2,snow=1.45,rock=('7c87ab','5c688f'),cover=('566c92','6a80a2'),treeline=.4,seed=17,rugged=.62,detail=.85)
# The flat rock of Bismantova stands in front of the snow, its walls catch the light.
bd.mountains('Pietra di Bismantova',[(-14.,.12),(-9.,.35),(-7.2,.62),(-6.72,.92),(-6.66,1.4),(-6.5,1.5),(-5.9,1.54),(-5.2,1.5),(-4.72,1.45),(-4.62,.9),(-4.2,.66),(-2.6,.4),(.5,.12)],
    d=192.,foot=.4268,haze=.33,sky=.16,rock=('cdb096','957e76'),cover=('5f7f68','7a977a'),treeline=.5,seed=5,rugged=.34,detail=1.2,extent=15.,skirt=0.)
colline = bd.hills('Colline',[(-40,.5),(-24,.75),(-16,.5),(-12,.7),(-8.6,.5),(-5.8,.45),(-3.2,.62),(-.6,.5),(1.2,.8),(2.3,1.05),(3.4,.75),(5.,.62),(6.2,.98),(7.2,.6),(8.2,.72),(8.7,1.1),
    (9.2,.7),(9.6,1.15),(10.1,.7),(10.6,1.05),(11.2,.68),(11.7,.95),(12.6,.6),(17,.8),(24,.6),(40,.5)],
    d=170.,foot=.4275,haze=.2,woods=('43654d','688a5c'),seed=12,detail=.8)


def rocca(kind):
    """The castles of the countess Matilda: the ruin of Canossa on its white cliff, Rossena, Bianello."""
    b = city_parts()
    if kind == 'Canossa':
        rings(b,[[(u*w,v*.5*w,z) for u,v in ((-1.,-.7),(-.2,-1.),(.8,-.8),(1.05,.2),(.3,1.),(-.8,.8))] for z,w in ((-.5,1.5),(.35,1.05),(.8,.9),(.85,.8))],'e9dcc6')
        for u,w,h in ((-.62,.12,.5),(-.35,.3,.24),(.05,.16,.62),(.32,.26,.3),(.62,.1,.44)):
            b.block(u,0.,.8+h/2,w,.14,h,'c9a788')
    elif kind == 'Rossena':
        rings(b,[[(u*w,v*.5*w,z) for u,v in ((-1.,-.8),(.9,-.9),(1.1,.4),(0.,1.),(-1.1,.5))] for z,w in ((-.4,1.3),(.3,.95),(.55,.8))],'a9735c')
        b.block(-.05,0.,.85,1.1,.5,.7,'c28e70')
        b.block(-.5,0.,1.2,.36,.4,1.3,'b87f63')
        b.block(.42,0.,1.05,.3,.36,1.,'c99a7a')
        capanna(Plot(b,.05,0.),.7,.46,1.2,.2,'8e5642','c28e70',.03)
    else:
        b.block(0.,0.,.35,.9,.5,1.1,'dcbd92')
        b.block(-.28,0.,.8,.3,.34,1.4,'d0a87e')
        padiglione(Plot(b,.1,0.),.62,.46,.9,.2,'9c5b45',.03)
        padiglione(Plot(b,-.28,0.),.3,.34,1.5,.18,'9c5b45',.03)
    return b


for kind,u,k,sink in (('Canossa',2.3,.62,.12),('Rossena',6.2,.55,.16),('Bianello',9.6,.46,.1),('Monte Lucio',8.7,.3,.08),('Monte Vetro',10.6,.3,.08)):
    x, d, z = colline.crest(u)
    bd.put(rocca(kind),kind,x,d-.2,z-sink,0.,haze=.2,flood=.3,paint=True,scale=k)


# ---------------------------------------------------------------------------------------------------------------------
group('19  •  Verde')
bosco = Random(45)
crowns = Batch([foliage('Foglia '+h,h) for h in
                ('31502c','47692f','5f8038','7d9a42','9bae4e','2b4630','3a5a3a','4c7042','5c8a4c','79a554','a6bd62','b5bf74')])
fiori = Batch([foliage('Fiore '+h,h) for h in ('4c7034','6f9440','8fb04f','d8402c','e8a23c','f3e6c8','b9d06a')])
twigs = city_parts()
chiome = {'albero':(0,1,2,3,4),'noce':(1,1,2,3,3),'tiglio':(1,2,3,4),'pero':(7,8,9,10),'gelso':(1,2,3,4),'pioppo':(1,2,3,4),'siepe':(6,7,2,3),'vite':(1,2,3,10),'canna':(8,9,10,11)}


def ciuffo(p, r, h, shade, n, leaf=1., extra=3):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+bosco.uniform(-.4,.4), bosco.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*bosco.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],bosco.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(extra):
            q = p.lerp(tip,bosco.uniform(.35,1.05))
            e = q+(out*.3+side*bosco.choice((-.42,.42))+up*bosco.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*bosco.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],bosco.choice(shade[1:] if u > -.1 else shade[:2]))


def albero(x, d, h, shade, sprigs=20, n=10, spread=1., leaf=.8, crown=.32):
    """A round tree. crown is where the leaves begin, as a share of the height."""
    g = terra(d)
    span = TreeSpan(x,d,g,crowns,twigs)
    twigs.tube((x,d,g-.1),(x,d,g+(crown+.1)*h),.027*h,'Bark',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosco.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), g+h*(crown+(.86-crown)*t)
        if j%2 == 0:
            twigs.tube((x,d,g+(crown+.04)*h),c,.011*h,'Bark',.004*h,3)
        k = h*bosco.uniform(.16,.2)*(18/sprigs)**.36
        ciuffo(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def pioppo(x, d, h, shade, wide=.085, n=30):
    """A Lombardy poplar: a dense spindle of upright sprays round a dark core."""
    g = terra(d)
    span = TreeSpan(x,d,g,crowns,twigs)
    twigs.tube((x,d,g-.1),(x,d,g+.2*h),.022*h,'Bark',n=4)
    rows = [[xyz(x+.95*t*wide/.066*h*cos(k*pi/3),d+.95*t*wide/.066*h*sin(k*pi/3),g+z*h) for k in range(6)]
            for z,t in ((.07,.03),(.18,.058),(.45,.064),(.75,.042),(.97,.004))]
    for a,b in zip(rows,rows[1:]):
        for k in range(6):
            crowns.face([a[k],a[(k+1)%6],b[(k+1)%6],b[k]],shade[k%2])
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = h*wide*min(1.,4*(t+.05))*(1.04-t)**.45
        ciuffo(xyz(x+w*cos(a),d+w*sin(a),g+h*(.07+.86*t)),h*.05*(1.2-.7*t)*(wide/.066)**.6,h*.1,shade,7)
    span.finish()


def gelso(x, d, h, shade, n=27):
    """A pollarded mulberry: a thick trunk with a knotted head, from which the young shoots spray upwards."""
    span = TreeSpan(x,d,0.,crowns,twigs)
    a = bosco.uniform(0.,tau)
    lean = .05*h*cos(a), .05*h*sin(a)
    twigs.tube((x,d,-.1),(x+lean[0],d+lean[1],.36*h),.05*h,'Bark',.04*h,7)
    twigs.tube((x+lean[0],d+lean[1],.33*h),(x+lean[0],d+lean[1],.45*h),.07*h,'Bark',.05*h,7)
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = h*.36*sqrt(t)*bosco.uniform(.86,1.08)
        c = x+lean[0]+w*cos(a), d+lean[1]+w*sin(a), h*(.9-.42*t**1.6)
        if j%2:
            twigs.tube((x+lean[0],d+lean[1],.42*h),c,.011*h,'Bark',.004*h,3)
        ciuffo(xyz(*c),.16*h,.13*h,shade,9,.72)
    span.finish()


def cespuglio(x, d, h, shade, n=6):
    for j in range(n):
        a = 2.4*j
        ciuffo(xyz(x+.44*h*sqrt(j/n)*cos(a),d+.3*h*sqrt(j/n)*sin(a),terra(d)+h*(.66-.42*j/n)),.34*h,.34*h,shade,8,.72,2)


def fronda(q, a0, a1, b0, b1, z, n, kind, k=1.):
    """Leaves over a pergola, a row of vines, a bed or a strip of tomatoes, in the frame q."""
    into = crowns if kind in ('vite','filare') else fiori
    for j in range(n):
        s, t = 2.4*j+bosco.uniform(-.5,.5), bosco.random()
        c = xyz(*q.point(bosco.uniform(a0,a1),bosco.uniform(b0,b1),z+({'filare':.26,'vite':.03}.get(kind,0.))*k*t))
        o, e, w = xyz(cos(s),sin(s),0)*k, up*k, xyz(-sin(s),cos(s),0)*k
        if kind in ('vite','filare'):
            m, d = bosco.uniform(.07,.11), -.03 if t < .5 else .03
            into.face([c-o*m*.5,c-w*m*.6+e*d,c+o*m+e*(d-.02),c+w*m*.6+e*d] if kind == 'vite' or j%3 == 0 else
                      [c-e*m*.7+o*m*.2,c+w*m*.62,c+e*m*.62-o*m*.15,c-w*m*.62],bosco.choice(chiome['vite']))
            continue
        h = .06
        for f in (-1,1):
            into.face([c,c+o*f*h*.7-w*.025+e*h,c+o*f*h*1.7+e*h*.8,c+o*f*h*.7+w*.025+e*h],j%3)
        if kind == 'pomodori' and j%2 or kind == 'papaveri' or kind == 'fiori' and j%3 == 0:
            g = c+e*h*(1.2 if kind != 'pomodori' else .8)+o*.03
            into.face([g-w*.022,g-o*.02+e*.016,g+w*.022,g+o*.02+e*.022],3 if kind != 'fiori' else 3+(j//3)%3)


def raccogli():
    """Hand the leaves collected so far to one object, so that no mesh grows too large."""
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    leaves = crowns.flush('Crown clusters')
    if leaves:
        leaves['breeze'] = .3


r = Random(77)
colture = Plot(city_parts(),*centro,0.,griglia)     # only a frame, nothing is drawn into it
# Mulberries along the lane, poplars along the ditch, pears in the orchard of the farm.
for i in range(6,len(capezzagna)-1):
    x, d = capezzagna[i]
    if d > -29.5 or i%6 not in (0,3):
        continue
    s = 1 if i%6 else -1
    (a,b), (c,e) = capezzagna[i-1], capezzagna[i+1]
    l, o = hypot(c-a,e-b), s*1.02*grande(d)*.72
    x, d = x-(e-b)/l*o, d+(c-a)/l*o
    u, v = carta(x,d)
    if not (-41.6 < v < -29.) and in_vista(x,d):
        verdi.append((x,d,.72*grande(d)*r.uniform(.94,1.1),'gelso'))
for i in range(27):
    u = -46.+1.72*i
    if u < -24.6 or 1.6 < u < 5.4 or u > 8.6 and u < 24.:
        verdi.append((*piano(u+r.uniform(-.1,.1),canale+(1.85 if u < 0 else -1.8)),r.uniform(2.9,3.5),'pioppo'))
for i in range(5):
    for j in range(7):
        verdi.append((*piano(-33.4+1.72*i,-40.8+2.08*j),r.uniform(1.15,1.4),'pero'))
for u,v,h,kind in ((-25.9,-31.4,3.5,'noce'),(-23.9,-29.,2.9,'noce'),(-10.7,-41.2,2.5,'noce'),(-15.9,-29.2,2.4,'albero'),(-9.95,-29.7,1.9,'albero'),(-12.2,-38.3,1.35,'pero'),
        (2.7,-31.4,2.7,'albero'),(3.4,-34.8,2.3,'noce'),(2.9,-38.6,2.6,'albero'),(-8.4,-30.4,2.1,'albero'),(-4.4,-30.2,1.7,'albero'),
        (-37.2,-44.,2.4,'albero'),(-36.4,-56.2,3.1,'noce'),(-28.3,-8.4,2.1,'noce'),(-24.4,-9.4,1.7,'albero'),(-30.6,-6.,1.8,'albero'),(21.7,-16.4,1.8,'albero'),(26.8,-18.6,2.2,'noce'),
        (28.4,-16.4,1.7,'albero')):
    verdi.append((*piano(u,v),h*r.uniform(.95,1.05),kind))
# Loose groups on the meadows round the station, on the ramps and along the roads.
alberate = Plots()
for u,v,w,l in ((-4.4,-7.8,20.6,9.),(0.,0.,23.,6.),(RU,RV,7.4,7.4),(6.6,-10.,2.6,60.),(-27.,-7.2,6.,4.4)):
    alberate.reserve(*piano(u,v),w,l,griglia,fixed=True)
for _ in range(900):
    u, v = r.uniform(-42.,46.), r.uniform(-11.6,8.)
    x, d = piano(u,v)
    o, along = (x-arco_at[0])*cos(asse_ponti)+(d-arco_at[1])*sin(asse_ponti), (d-arco_at[1])*cos(asse_ponti)-(x-arco_at[0])*sin(asse_ponti)
    folto = sin(.31*u+1.)+sin(.83*u+.6*v)
    if abs(v) < 3.1 or abs(o) < 3.4 or not in_vista(x,d) or folto < .5 or len(verdi) > 176:
        continue
    if 5. < u < 15. and v > 3.:
        continue
    if alberate.fits(x,d,1.05,1.05):
        alberate.reserve(x,d,1.05,1.05,fixed=True)
        verdi.append((x,d,r.uniform(.95,1.5),r.choice(('albero','albero','tiglio','noce'))))
for i in range(40):                          # along the country road
    u = -40.+2.3*i
    x, d = piano(u,-14.32 if u < RU-3. else -11.5)
    if in_vista(x,d) and min(abs(u-t) for t in (-7.7,6.6)) > 1.5 and not abs(u-RU) < 3.6:
        verdi.append((x,d,r.uniform(.8,1.05),'tiglio' if i%4 else 'albero'))
for i in range(74):                          # a screen of trees between the motorway and the town
    u = -44.+1.36*i+r.uniform(-.3,.3)
    x, d = piano(u,r.uniform(13.9,14.5))
    if in_vista(x,d) and sin(.45*u)+.6*sin(1.3*u) > -.7 and dietro(x+.2,d+1.4):
        verdi.append((x,d,r.uniform(.75,1.2),r.choice(('albero','tiglio','noce'))))
# Rows of vines with their posts.
pali = city_parts()
for u0,u1,v0,v1 in ((7.7,14.6,-42.,-26.8),(-45.2,-33.2,-23.2,-14.7),(-50.4,-39.4,-58.4,-42.9)):
    largo_ = 1.4 if v1 < -42. else .9         # the distance between two rows
    v = v0+.5*largo_
    while v < v1:
        x0, x1 = [t for t in range(ceil(u0*2),floor(u1*2)+1) if in_vista(*piano(t/2,v),.6)][:1], [t for t in range(ceil(u0*2),floor(u1*2)+1) if in_vista(*piano(t/2,v),.6)][-1:]
        if x0 and x1[0]-x0[0] > 1 and piano(0,v)[1] > -84.:
            a, b = x0[0]/2, x1[0]/2
            k = (.5 if v1 < -42. else .72)*grande(piano((a+b)/2,v)[1])
            for i in range(round((b-a)/1.7)+1):
                x, d = piano(min(b,a+1.7*i),v)
                pali.vertical(x,d,0.,.36*k,.012*k,'Legno chiaro',n=4)
            fronda(colture,a,b,v-.06*k,v+.06*k,.1*k,round(36*(b-a)/k),'filare',k)
        v += largo_
pali.draw('Pali delle viti',0,0,0)
raccogli()
# Tomatoes, beds, poppies in the wheat and beside the lane, reeds in the ditch.
for i in range(31):
    v = -58.4+.25+.5*i
    fronda(colture,-14.,-4.4,v-.06,v+.06,.02,60,'pomodori',1.9)
for i in range(17):
    v = -23.2+.25+.5*i
    if v < -14.8:
        fronda(colture,-32.6,-20.8,v-.05,v+.05,.02,34,'pomodori',1.5)
        fronda(colture,7.7,13.6,v-.05,v+.05,.02,18,'pomodori',1.5)
for i in range(5):
    fronda(colture,-24.55,-22.25,-41.14+.62*i,-40.86+.62*i,.07,46,'fiori' if i%2 else 'pomodori',1.7)
for u0,u1,v0,v1,n in ((-24.4,-11.2,-59.6,-59.1,110),(-24.6,-23.9,-76.,-59.3,90),(-6.7,5.6,-23.6,-23.1,60),(-38.6,-26.,-59.2,-58.7,60)):
    fronda(colture,u0,u1,v0,v1,.02,n,'papaveri',2.)
for i in range(4,len(capezzagna)-1):
    x, d = capezzagna[i]
    if d < -30.:
        k = grande(d)
        for o in (-.42*k,.42*k):
            fronda(Plot(city_parts(),x+o,d,.03,0.),-.1,.1,-.35,.35,0.,3,'papaveri' if i%3 == 0 else 'fiori',.8*k)
fiori.flush('Terrace flowers')
for i in range(150):
    u, s = r.uniform(-46.,25.), r.choice((-1,1))
    x, d = piano(u,canale+s*r.uniform(.92,1.12))
    if in_vista(x,d) and abs(u+7.7) > 1.4 and abs(u-6.6) > .9:
        for j in range(4):
            h, a = r.uniform(.34,.62), r.uniform(0.,tau)
            c = xyz(x+.16*cos(2.4*j)*sqrt(j),d+.1*sin(2.4*j)*sqrt(j),-.24)
            t, w = c+up*h+xyz(cos(a),sin(a),0)*.14*h, xyz(-sin(a),cos(a),0)*.028
            crowns.face([c-w,c+w,c.lerp(t,.6)+w,t,c.lerp(t,.6)-w],r.choice(chiome['canna']))
for (u,v),(s,t),h in (((-20.6,-14.45),(-9.2,-14.45),.4),((-15.,-59.),(-11.6,-59.),.6),((-3.9,-42.45),(5.4,-42.45),.7),((-14.4,-42.45),(-13.,-42.45),.7),
                      ((-3.9,-58.8),(5.4,-58.8),.8),((7.9,-26.5),(24.,-26.5),.6),((-60.,-42.4),(-39.2,-42.4),.8),((-39.1,-58.8),(-39.1,-43.),.75)):
    n = round(hypot(s-u,t-v)/(.62*h))        # wild hedges between the fields
    for i in range(n+1):
        x, d = piano(u+(s-u)*i/n+r.uniform(-.1,.1),v+(t-v)*i/n+r.uniform(-.12,.12))
        if in_vista(x,d) and r.random() < .86:
            cespuglio(x,d,h*r.uniform(.7,1.3),chiome['siepe'])
fronda(casa_q,-1.35,-.61,-.92,-.52,.3,190,'vite',1.7)
raccogli()
verdi.sort(key=lambda q: q[1])
for i,(x,d,h,kind) in enumerate(verdi):
    shade = chiome[kind]
    if not in_vista(x,d,1.2):
        continue
    if kind == 'pioppo':
        pioppo(x,d,h,shade)
    elif kind == 'gelso':
        gelso(x,d,h,shade)
    else:
        near = (46,11,.62) if h > 2.6 else (26,10,.72) if h > 1.6 else (14,9,.86)
        albero(x,d,h,shade,near[0],near[1],{'pero':1.1,'tiglio':.86,'noce':1.2}.get(kind,r.uniform(.94,1.12)),near[2],{'pero':.26,'tiglio':.3,'noce':.26}.get(kind,.3))
    if i%24 == 23:
        raccogli()
raccogli()
print('ALBERI',len(verdi),flush=True)


# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Gente')
panni = ('b8473d','e9dcc4','35506e','d9a441','6f8f6a','f2efe8','8d5a78','4a4f57','c77f5b','7fb0c4')
gente = Random(59)


def folla(name, box, n, seed, size=.185, z=.03, keep=lambda u,v: True, palette=panni):
    """People in twos and threes on a part of the plan."""
    folk = []
    while len(folk) < n:
        u, v = gente.uniform(*box[0]), gente.uniform(*box[1])
        if keep(u,v):
            folk.append((*piano(u,v),z,gente.choice((1,1,2,2,3))))
    strollers('Gente • '+name,seed,folk,palette,size)


folla('piazzale',((-10.4,5.),(-3.95,-2.55)),30,61,keep=lambda u,v: v < -2.3*scala(u))
folla('parcheggio',((-13.4,3.),(-11.4,-5.2)),14,62,.18)
folla('fermata',((7.05,7.35),(-7.4,-3.8)),4,63,.18,.2)
folla('ciclabile',((-26.,5.),(-13.98,-13.7)),6,64,.2)
for i,(u,v,size,seed,palette) in enumerate(((-17.6,-34.,.36,70,panni),(-20.6,-38.7,.37,71,panni),(-14.2,-39.35,.37,72,panni),(-13.7,-34.7,.36,73,panni),(-23.4,-39.6,.37,74,panni),
        (-29.8,-46.4,.42,75,panni),(-4.9,-36.2,.35,76,('f6f2e8',)),(-3.1,-36.5,.35,77,('f6f2e8',)),(-1.2,-36.2,.35,78,('f6f2e8',)),(-6.6,-35.6,.35,79,('f6f2e8',)),
        (.9,-36.4,.35,80,('f6f2e8',)),(-2.9,-38.2,.35,81,('35506e',)),(-9.4,-37.9,.36,82,panni))):
    strollers(f'Gente • {i+1}',seed,[(*piano(u,v),.032,(2,3,1,1,1,1,1,2,1,2,1,1,2)[i])],palette,size)
# Supper under the pergola.
p = city_parts()
for i in range(8):
    f = Plot(casa_q,-.98-.18+.12*(i%4),-.72+(-.115 if i < 4 else .075),.055)
    tone = panni[i]
    f.vertical(0.,0.,0.,.062,.017,tone,.02,n=6)
    f.vertical(0.,0.,.062,.086,.01,'Pelle',.0115,n=6)
    f.vertical(0.,0.,.08,.094,.0125,('49342a','322a23','c9a279')[i%3],.007,n=6)
p.draw('Gente • a cena',0,0,0)
for i,u in enumerate((-13.3,-12.5,-11.7)):
    x, d = piano(u,-3.5)
    pole = city_parts()
    pole.vertical(x,d,0.,2.1,.018,'Acciaio bianco',.012,n=6)
    pole.draw(f'Pennone {i+1}',0,0,0)
    tricolour(f'Bandiera {i+1}',x,d,2.08,.62,(('127350','fff6dc','bc1e2e'),('2d4fa0','2d4fa0','2d4fa0'),('bc1e2e','bc1e2e','fff6dc'))[i],.35,vertical=True)


# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Luci')


def lampione(p, x, d, k=1., watts=0., turn=0., z=0., braccia=(-1,)):
    """A plain street lamp: a post with one or two arms and flat heads."""
    q = Plot(p,x,d,z,turn,k)
    q.vertical(0,0,0.,1.,.016,'Palo',.01,n=5)
    for s in braccia:
        q.tube((0,0,.98),(0,s*.2,1.04),.009,'Palo',n=4)
        q.block(0,s*.22,1.035,.065,.15,.022,'Palo')
        q.block(0,s*.22,1.019,.05,.125,.012,'Globo')
    if watts:
        a, b, _ = q.point(0,braccia[0]*.22 if len(braccia) == 1 else 0.)
        lumi.append(((a,b,z+.96*k),watts*k*k,.09*k))


p = city_parts()
for v,us in ((-6.87,(-12.9,-9.6,-6.3,-3.4,1.4)),(-9.27,(-11.3,-8.,-4.7,-.4,3.))):
    for i,u in enumerate(us):
        lampione(p,*piano(u,v),1.,26.,griglia,0.,(-1,1))
for i,u in enumerate((-10.2,-7.4,-4.6,2.4,4.7)):
    lampione(p,*piano(u,-4.04),.86,20. if i%2 == 0 else 0.,griglia)
for i in range(18):
    u = -34.+3.6*i
    x, d = piano(u,-12.28 if u < RU-3. else -9.6)
    if in_vista(x,d,-.4) and min(abs(u-t) for t in (-7.7,6.6)) > 1. and abs(u-RU) > 3.2:
        lampione(p,x,d,1.12,24. if i%2 else 0.,griglia)
for i in range(18):                          # along the bridges
    v = -26.+3.1*i
    if quota(v) > .3 and not abs(v) < 8.6:
        for s in (-1,1):
            x, d, z = sul_ponte(v,s*.97*largo(v),.05)
            lampione(p,x,d,.62*largo(v)/.7,0.,asse_ponti+(pi/2 if s < 0 else -pi/2),z)
for u in range(-40,56,5):                    # on the motorway only the glow of the heads
    x, d = piano(u,11.5)
    if in_vista(x,d):
        lampione(p,x,d,1.15,0.,griglia,terra(d)+.03,(-1,1))
p.draw('Lampioni',0,0,0)
for at,watts,size in lumi:
    lamp('Mediopadana • lampione',xyz(*at),watts,size,'ffd9a8')
for i in range(7):                           # the light in the hall, and a soft one on the crest of the waves
    u = -9.+3.05*i
    lamp('Mediopadana • sala',xyz(*piano(u,-.6),1.62*scala(u)),58.,.5,'fff0d6',xyz(*piano(u,-1.9),.6))
for u,watts in ((-9.4,62.),(-4.8,56.),(.4,52.),(5.4,46.)):
    lamp('Mediopadana • proiettore',xyz(*piano(u-.6,-5.2),.35),watts,.35,'f4efe6',xyz(*piano(u+.4,-1.4),1.8))
for v,o,to,watts in ((-6.6,1.5,-3.6,60.),(6.8,1.4,3.8,54.)):
    x, d, z = sul_ponte(v,-o,-.4)
    lamp('Vele • arco grande',xyz(x,d,z),watts,.3,'f6f2ea',xyz(*sul_ponte(to,0.,3.)))
for v,alto,half,k in gemelli:
    for s in (-1,1):
        x, d, z = sul_ponte(v-2.2*k,s*.4,.2)
        lamp('Vele • arco gemello',xyz(x,d,z),62.*k,.25,'f6f2ea',xyz(*sul_ponte(v,s*1.6*k,.55*alto)))


def illumina(name, q, spots, tint='ffcf93', size=.16):
    """Lights in the frame of a building: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        lamp(name,xyz(*q.point(*a)),power,size,tint,xyz(*q.point(*b)))


illumina('Podere • luce',casa_q,[((-.03,-.2,.52),(-.03,.3,.1),9.),((-.98,-.72,.262),(-.98,-.72,0.),7.),((.35,-.95,.5),(.5,-.5,.2),9.)])
illumina('Mietitrebbia • fari',Plot(None,*piano(-19.95,-63.35),0.,griglia+pi,2.25),[((.72,0.,.36),(1.2,0.,0.),16.),((.4,.2,.36),(.7,.5,0.),7.)],'fff0d0')
illumina('Cortile • luce',colture,[((-15.8,-34.2,1.7),(-16.6,-35.6,0.),17.),((-9.4,-38.4,1.5),(-9.2,-38.6,0.),13.)])
illumina('Fienile • luce',fien_q,[((-.55,-.2,.6),(-.55,.1,.1),11.),((.5,-.2,.6),(.5,.1,.1),11.)])
latte_q = Plot(None,*piano(-1.8,-33.4),0.,griglia,1.86)
illumina('Caseificio • luce',latte_q,[((-.7,-.32,.5),(-.7,-.12,.2),8.),((.7,-.32,.5),(.7,-.12,.2),8.),((0.,-.9,.7),(0.,-.6,0.),13.)],'ffd7a0')
illumina('Casello • luce',Plot(None,*piano(-6.2,-33.9),0.,griglia,1.86),[((-.2,-.9,.4),(0.,-.4,.35),9.)])
print('LUCI',len(lumi),flush=True)

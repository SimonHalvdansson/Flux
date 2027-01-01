"""Erfurt. The Krämerbrücke over the Gera from the north-east, with the cathedral and St Severi on their hill.

The camera looks to 240 degrees (west-south-west) from a point some 250 m north-east of the bridge, so the evening sun
stands on the right. The bridge runs from the church of St Giles, its near eastern gate on the left, to 256 degrees. It is
drawn further from the line of sight, 38 degrees instead of 16, so that its north side with the arches shows. Cathedral
(240 degrees from the bridge), St Severi (245) and the Petersberg (270) keep their order, the town hall (232) moved a
little to the right, clear of the gate church. Choirs point east: the apse of the cathedral and the three spires of
St Severi face the viewer, and we see their north sides.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 17., 234., 3.7
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from city_details import festoon
from hillside import TreeSpan, color, foliage

NEAR, WASSER = 17., -1.6        # where the far town begins, and the level of the Gera
MITTE, WINKEL = (1.9,-1.), radians(52.)
plots, paint = Plots(), Random(1325)
town = bd.City('Altstadt',1117,near=NEAR,far=104.,top=.43,level=-.03,turn=.62,shrink=.4,cell=(9.4,8.),storey=.62,
               pitch=.46,haze=(.05,.5),paint=88.,start=8.)

for name,tone,shade in (
        ('Putz weiß','f6eedf','dccfb8'), ('Putz creme','f1dfb8','d5bc8e'), ('Putz ocker','e6b667','c18c49'),
        ('Putz gelb','efcf82','cda75a'), ('Putz rosa','dfa58d','bb7c68'), ('Putz rot','b9604b','914334'),
        ('Putz grün','b7c29c','8d9b74'), ('Putz blau','b3c0c6','889aa3'), ('Putz grau','cdc6ba','a69d92'),
        ('Rahmen','f4ede0','d9cdb9'), ('Pflaster','a3978a','7f7469'), ('Platten','c6b9a6','a29380'),
        ('Rasen','83974f','5b7338'), ('Kies','c9b99b','988768'), ('Laden grün','66805e','475d42'),
        ('Laden braun','8a5a3e','5f3c29'), ('Laden blau','668394','485f6d'), ('Tuch rot','bb4a33','8f3525'),
        ('Tuch creme','f0e4ca','d3c19d'), ('Tuch grün','5f7d5c','465f45'), ('Schatten','3a2f28','2a221d')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Sandstein','d8c29c','ab926b'), ('Bruchstein','c6b697','92805f'), ('Quader','cfbd9d','9c8868'),
                        ('Sockel','a99e90','7d7367'), ('Domstein','cdb68e','9f8a66')):
    surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.016))
for name in ('Bruchstein','Quader'):
    city_bond(material(name),course=.15)
city_paving(material('Platten'),.62,.44,WINKEL)
ziegel = [city_pantiles(*row,rib=.12) for row in (('Ziegel rot','b9583b','7f3625'), ('Ziegel hell','c8704c','934830'),
          ('Ziegel braun','914c39','613026'), ('Ziegel alt','a5674f','6e4034'), ('Ziegel dunkel','7d463a','512c27'), ('Ziegel moos','8b6750','5b4434'), ('Ziegel grau','6d5d58','463a38'))]
city_bond(surface('Schiefer','5b6673',.6,texture=('3c4753',(1.2,1.4,2.1),.016)),course=.11)
for name,tone,shade in (('Eiche','4a3327','2d1e17'), ('Eiche braun','6b4430','452a1e'), ('Eiche rot','7d3b2b','54271d'), ('Eiche grau','5d5852','403c38')):
    surface(name,tone,.72,texture=(shade,(4.,4.,.8),.01))
surface('Hecke','5d7a42',.85,texture=('38502a',(7.,7.,9.),.03))
surface('Eisen','30363c',.45,.35)
surface('Gold','edbd5a',.3,.65)
surface('Leuchte','ffe6b0',.3,glow=5.4)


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


def ort(u, v):
    """Scene position of a point u metres along the bridge (west) and v beside it (south)."""
    c, s = cos(WINKEL), sin(WINKEL)
    return MITTE[0]+u*c-v*s, MITTE[1]+u*s+v*c


def achse(x, d):
    """The other way round: scene position to the axes of the bridge."""
    c, s = cos(WINKEL), sin(WINKEL)
    return c*(x-MITTE[0])+s*(d-MITTE[1]), c*(d-MITTE[1])-s*(x-MITTE[0])


def glatt(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def lauf(v):
    """Middle and half width of the Gera, both along the bridge, v metres south of it. It bends towards the viewer
    downstream, and runs straight away from him above the bridge."""
    a, b = max(0.,-v-4.), max(0.,v-4.)
    m = -.0258*a*a+(.103*b*b if b < 6.2 else 3.96+1.28*(b-6.2))
    slope = .0516*a+min(1.28,.206*b)
    return m, (7.1-2.4*glatt((a-1)/10.)-1.6*glatt((a-10)/24.)-5.5*glatt((b-1)/8.))*hypot(1.,slope)


def abstand(u, v):
    """Distance from the water, negative on the east bank."""
    (a,_), (m,h), (b,_) = lauf(v-.05), lauf(v), lauf(v+.05)
    return (max(0.,u-m-h) if u > m else min(0.,u-m+h))/hypot(1.,(b-a)/.1)


def kante(v, s, o=0.):
    """A point o metres behind the bank s (-1 east, 1 west) at station v, in the axes of the bridge."""
    (a,p), (b,q), (m,h) = lauf(v-.05), lauf(v+.05), lauf(v)
    t = (b+s*q-a-s*p)/.1
    n = hypot(1.,t)
    return m+s*h+s*o/n, v-s*o*t/n


def pegel(d):
    """Level of the water. In the far town it falls with the ground."""
    return WASSER if d <= NEAR else town.base(d)-1.57*town.size(d)


def kappen(points, grenze):
    """The part of a floor polygon on this side of d = grenze."""
    out = []
    for (x,d,z),(X,D,Z) in zip(points,points[1:]+points[:1]):
        if d <= grenze:
            out.append((x,d,z))
        if (d <= grenze) != (D <= grenze):
            t = (grenze-d)/(D-d)
            out.append((x+(X-x)*t,grenze,z+(Z-z)*t))
    return out


# --- Ground and river ----------------------------------------------------------------------------

group('10  •  Gera')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .11
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('31594a'), color('8c9c72')


def welle(i, j):
    v = -58.+.25*i
    m, h = lauf(v)
    # In the sharp bend the channel and the stone wall use different
    # sampling intervals. Let the river run under the far abutment.
    x, d = ort(m+(h+.45+.81*glatt((v-10.)/4.))*(j/16-1),v)
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,pegel(d)+.012*cos(1.9*x-.7*d+t)+.006*sin(4.1*x+1.3*d+.6*t)+.004*sin(2.3*x-6.2*d))


grid_mesh('Gera',392,32,welle,'Fjord')
stationen = [-58.+.9*i for i in range(150)]
MARKT, WIESE = (-34.,-20.6,-10.4,7.2), 5.9        # Wenigemarkt: u0, u1, v0, v1. Width of the lawn on the near bank
boden, wand, krone, eisen = city_parts(), city_parts(), city_parts(), city_parts()
for a,b in zip(stationen,stationen[1:]):
    (m,h), (M,H) = lauf(a), lauf(b)
    for s in (-1,1):
        lawn = WIESE if s < 0 and b < -3 else 0.
        # The first strip starts at the lawn or the quay, square to the bank. The others follow the lines v = const.
        rand = [[kante(v,s,lawn)]+[(p+s*(q+o),v) for o in (16.,24.,34.,46.,60.,90.)] for v,p,q in ((a,m,h),(b,M,H))]
        for i in range(6):
            quad = [(*ort(*q),0.) for q in (rand[0][i],rand[0][i+1],rand[1][i+1],rand[1][i])]
            quad = kappen(quad[::s],NEAR)
            if len(quad) > 2:
                boden.face(quad,'Pflaster')
        if lawn or min(ort(m,a)[1],ort(M,b)[1]) > NEAR:
            continue
        def band(o0, z0, o1, z1, parts, m):
            """A strip along the bank between two lines, each an offset and a height."""
            quad = [(*ort(*kante(a,s,o0)),z0),(*ort(*kante(a,s,o1)),z1),(*ort(*kante(b,s,o1)),z1),(*ort(*kante(b,s,o0)),z0)]
            parts.face(kappen(quad[::s],NEAR) or quad[::s],m)
        band(0.,-2.1,0.,.0,wand,'Quader')
        if abs(ort(m,a)[0]) < 40:
            band(-.07,-.07,-.07,.07,krone,'Sandstein')
            band(-.07,.07,.36,.07,krone,'Sandstein')
            band(.36,.07,.36,0.,krone,'Sandstein')
            p, q = (ort(*kante(v,s,.13)) for v in (a,b))
            if q[1] < NEAR-1 and p[1] > -72 and not (-4.4 < b and a < 4.):
                eisen.tube((*p,.05),(*p,.52),.02,'Eisen',n=4)
                for z in (.3,.5):
                    eisen.tube((*p,z),(*q,z),.012,'Eisen',n=4)
u0, u1, v0, v1 = MARKT
boden.draw('Road bed',0,0,0)
p = city_parts()
p.face([(*ort(u,v),.02) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],'Platten')
p.draw('Wenigemarkt • Platten',0,0,0)
wand.draw('Kaimauer',0,0,0)
krone.draw('Quay coping',0,0,0)
eisen.draw('Geländer',0,0,0)


def böschung(o, v):
    """Height of the lawn on the near bank, o metres from the water."""
    return -1.86+1.88*glatt((o+.5)/3.9)+.03*sin(1.3*v+.8*o)*glatt((5.4-o)/2.)


def ufer_ost(v, o):
    """A point on the lawn, o metres from the water."""
    return (*ort(*kante(v,-1,o)),böschung(o,v))


def rasen(i, j):
    return xyz(*ufer_ost(-57.6+.45*i,-.5+.32*j))


def weg(i, j):
    v = -57.6+.45*i
    x, d, z = ufer_ost(v,4.5+.7*j/2+.2*sin(.31*v))
    return xyz(x,d,z+.022)


def bank(i, j):
    """The gravel that the Gera leaves in the slack water below the bridge."""
    t, w = i/13-1, j/5-1
    v = -9.8+3.5*t
    r = (abs(t)**2.4+abs(w)**2.2)
    u, v = kante(v,-1,-(1.35+.3*sin(2.2*t+.5)+.8*w*(1-.35*t)))
    return xyz(*ort(u,v),WASSER+.13-.3*r+.025*sin(5.1*v+3.*u)+.02*cos(7.3*u-2.1*v))


grid_mesh('Continuous park',121,20,rasen,'Rasen')
grid_mesh('Towpath',118,2,weg,'Kies')
grid_mesh('Gravel',26,10,bank,'Kies')


def ente(p, x, d, z, turn, k, body, head):
    """A duck, k metres long."""
    q = Plot(p,x,d,z,turn,k)
    rings(q,[[(a*u+o,b*w,h) for u,w in ((-.5,0),(-.25,-.21),(.15,-.24),(.42,0),(.15,.24),(-.25,.21))]
             for h,a,b,o in ((-.05,.7,.6,0.),(.12,1.,1.,0.),(.28,.86,.7,-.03))],body)
    q.face([(-.44,-.1,.24),(-.72,0.,.36),(-.44,.1,.24)],body)
    q.tube((.24,0,.22),(.36,0,.5),.075,head,n=5)
    q.block(.4,0,.52,.2,.15,.15,head)
    q.block(.54,0,.5,.12,.08,.04,'e0a23a')


p, r = city_parts(), Random(88)
for v,o in ((-7.6,1.2),(-8.6,1.6),(-9.7,1.1),(-10.6,1.5),(-11.6,1.2),(-9.3,3.2),(-10.2,3.6),(-6.6,2.9),(-13.4,2.6),(-14.,3.1),(-19.,2.),(-19.8,2.5)):
    drake = r.random() < .5
    ente(p,*ort(*kante(v,-1,-o)),WASSER+(.12 if o < 1.9 else .01),r.uniform(0,2*pi),.24,'9a8468' if not drake else 'b9b0a2','6d5640' if not drake else '2f5f48')
p.draw('Enten',0,0,0)


# --- Houses --------------------------------------------------------------------------------------

scheiben = ('cool','cool','smoke','cool','curtain','smoke','honey','honey','cool','amber')
läden = ('honey','amber','cool','honey','smoke')
blumen = ('c8372f','d9566b','e27a4c','c8372f','f0d9d2')


def flach(f, u0, u1, z0, z1, y, m, tief=0.):
    """An upright rectangle in the plane v = y, seen from the front. With tief it is a board that thick."""
    if tief:
        f.block((u0+u1)/2,y-tief/2+.01,(z0+z1)/2,u1-u0,tief+.02,z1-z0,m)
    else:
        f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def balken(f, a, b, w, y, m, tief=0.):
    """A timber of width w from a to b, both (u, z), in the plane v = y."""
    (u,z), (s,t) = a, b
    L = hypot(s-u,t-z)
    i, j = -(t-z)/L*w/2, (s-u)/L*w/2
    ring = [(u-i,z-j),(s-i,t-j),(s+i,t+j),(u+i,z+j)]
    if tief:
        polygon(f,ring,y-tief,tief+.02,m)
    else:
        f.face([(p,y,q) for p,q in ring],m)


def fenster(f, u, y, z, w, h, rahmen='Rahmen', stufe=1, laden=None, kasten=False):
    """A casement in the wall v = y. stufe 0 is a pane in its frame, 1 adds the sashes, 2 a sill."""
    flach(f,u-w/2-.026,u+w/2+.026,z-.026,z+h+.026,y-.012,rahmen)
    flach(f,u-w/2,u+w/2,z,z+h,y-.021,paint.choice(scheiben))
    if stufe:
        flach(f,u-.011,u+.011,z,z+h,y-.027,rahmen)
        flach(f,u-w/2,u+w/2,z+.62*h-.01,z+.62*h+.01,y-.027,rahmen)
    if stufe > 1:
        f.block(u,y-.035,z-.045,w+.12,.07,.035,rahmen)
    if laden:
        for s in (-1,1):
            flach(f,u+s*(.75*w+.03)-.24*w,u+s*(.75*w+.03)+.24*w,z-.01,z+h+.01,y-.012,laden,.022)
    if kasten:
        f.block(u,y-.09,z-.03,w+.06,.12,.09,'Laden braun')
        for i in range(7):
            a, c = u+(i-3)/6.4*w, paint.uniform(-.02,.03)
            f.face([(a-.05,y-.13+c,z+.02),(a+.05,y-.15+c,z+.02),(a+.03,y-.13+c,z+.12),(a-.03,y-.12+c,z+.13)],paint.choice(blumen) if i%3 else '5b7a3c')


def fachwerk(f, L, y, z, s, n, holz, muster='leiter', stufe=1, tief=0., kasten=0.):
    """A storey of timber framing on the wall v = y: sill, rail, plate, posts, a window in every bay and a figure below it."""
    t = L/n
    for lo,hi in ((0.,.075),(.34*s,.34*s+.045),(s-.06,s)):
        flach(f,-L/2,L/2,z+lo,z+hi,y-.012,holz,tief)
    for i in range(n+1):
        u = min(L/2-.03,max(-L/2+.03,-L/2+i*t))
        flach(f,u-.03,u+.03,z,z+s,y-.016,holz,tief)
    lo, hi = z+.075, z+.34*s
    for i in range(n):
        u, e = -L/2+(i+.5)*t, t/2-.03
        fenster(f,u,y,z+.45*s,min(.36,.58*t),.4*s,stufe=stufe,kasten=paint.random() < kasten)
        if muster == 'leiter':
            for c in (-.45,0.,.45):
                flach(f,u+c*e*1.1-.017,u+c*e*1.1+.017,lo,hi,y-.013,holz)
        elif muster == 'kreuz' or (muster == 'mann' and i%2):
            balken(f,(u-e,lo),(u+e,hi),.04,y-.013,holz)
            balken(f,(u-e,hi),(u+e,lo),.04,y-.0145,holz)
        else:
            for c in (-1,1):
                balken(f,(u+c*e,hi),(u+c*.15*e,lo),.045,y-.013,holz)


def giebel(f, L, y, h, rise, holz, walm=0.):
    """What fills a gable end: framing and windows in the loft, or two windows in a plastered one."""
    top = rise*(1-walm)
    if holz:
        flach(f,-L/2,L/2,h,h+.06,y-.012,holz)
        for t in (.36,.68):
            if t*rise < top:
                e = L/2*(1-t)
                flach(f,-e,e,h+t*rise,h+t*rise+.045,y-.012,holz)
        for c in (-1,1):
            balken(f,(c*(L/2-.02),h),(c*L/2*walm,h+top-.02),.07,y-.014,holz)
            balken(f,(c*.34*L,h+.04),(c*.2*L,h+.36*rise),.04,y-.013,holz)
            flach(f,c*.03*L-.02,c*.03*L+.02,h,h+.36*rise,y-.013,holz)
    w = min(.24,.12*L)
    for u,t in ((-.13*L,.1),(.13*L,.1),(0,.44)) if L > 1.9 else ((0,.12),):
        fenster(f,u,y,h+t*rise,w,.2*rise,stufe=0)


def dach(q, w, l, h, rise, m, wall, trim='Rahmen', walm=0., over=.13, verge=.06):
    """A tiled roof with its ridge along u over a body w x l. The slopes flatten at the eaves, walm is the hipped share."""
    a, b, k = w/2, l/2, 2*rise/l
    top, b1 = h+rise, b*walm
    run = min(b1,a-.03)
    knick = .24*b if walm < 1 else 0.
    A, B, Z = a+(verge if walm < 1 else over), b+over, h+k*knick
    e = h-.02 if knick else h-k*over
    for s in (-1,1):
        kante = [(-s*A,s*-(b-knick),Z),(s*A,s*-(b-knick),Z)] if knick else [(-s*A,-s*B,e),(s*A,-s*B,e)]
        ende = [(s*A,-s*b1,top-rise*walm),(s*(a-run),0.,top)] if 0 < walm < 1 else [(s*(a-run if walm else A),0.,top)]
        q.face(kante+ende+[(-u,v,z) for u,v,z in ende[::-1]],m)
        if knick:
            q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,-s*(b-knick),Z),(-s*A,-s*(b-knick),Z)],m)
        q.face([(-s*A,-s*B,e-.06),(s*A,-s*B,e-.06),(s*A,-s*B,e),(-s*A,-s*B,e)],trim)
        if walm:
            q.face([(s*A,-s*(b1 if walm < 1 else B),top-rise*walm if walm < 1 else e),
                    (s*A,s*(b1 if walm < 1 else B),top-rise*walm if walm < 1 else e),(s*(a-run),0.,top)],m)
        if walm < 1:
            q.face([(s*a,-s*b,h),(s*a,s*b,h)]+([(s*a,s*b1,top-rise*walm),(s*a,-s*b1,top-rise*walm)] if walm else [(s*a,0.,top)]),wall)
            for t in (-1,1):
                v = [(s*A,-t*s*(b-knick),Z-.06),(s*A,-t*s*b1,top-rise*walm-.06),(s*A,-t*s*b1,top-rise*walm),(s*A,-t*s*(b-knick),Z)]
                q.face(v if t > 0 else v[::-1],trim)
    q.block(0,0,top+.005,2*(a-run)+(.1 if not walm else 0.),.09,.05,m)


def gaube(q, u, b, h, k, t, w, f, wall, roof, stufe=1):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.5*w
    back, ridge = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    flach(q,u-.3*w,u+.3*w,z+.16*f,z+.92*f,v-.012,paint.choice(scheiben))
    if stufe:
        flach(q,u-.012,u+.012,z+.16*f,z+.92*f,v-.018,'Rahmen')
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.045, z+f-.04
    q.face([(u+e,v-.06,o),(u+e,back,o),(u,ridge,z+crest+.02),(u,v-.06,z+crest+.02)],roof)
    q.face([(u,v-.06,z+crest+.02),(u,ridge,z+crest+.02),(u-e,back,o),(u-e,v-.06,o)],roof)


def schlepp(q, u, b, h, k, t, w, f, wall, roof, stufe=1):
    """A shed dormer: its flatter roof runs up into the main one."""
    v, m = -b*(1-t), .42*k
    z, back = h+k*(v+b), v+f/(k-m)
    top = z+k*(back-v)
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u-w/2,v,z+f)],wall)
    n = max(1,round(w/.36))
    for i in range(n):
        c, e = u+((i+.5)/n-.5)*.9*w, .34*w/n
        flach(q,c-e,c+e,z+.2*f,z+.88*f,v-.012,paint.choice(scheiben))
        if stufe:
            flach(q,c-.011,c+.011,z+.2*f,z+.88*f,v-.018,'Rahmen')
    q.face([(u+w/2,v,z),(u+w/2,back,top),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,top),(u-w/2,v,z)],wall)
    e, o = w/2+.05, z+f-.07*m+.015
    q.face([(u-e,v-.07,o),(u+e,v-.07,o),(u+e,back,top+.015),(u-e,back,top+.015)],roof)
    q.face([(u-e,v-.07,o-.045),(u+e,v-.07,o-.045),(u+e,v-.07,o),(u-e,v-.07,o)],'Rahmen')


def schornstein(q, u, v, z0, z1, w=.19):
    q.block(u,v,(z0+z1)/2,w,1.3*w,z1-z0,paint.choice(('Putz rot','Putz weiß','Putz grau','Putz rot')))
    q.block(u,v,z1,w*1.3,w*1.6,.05,'Sockel')


def haus(p, x, d, w, l, floors, turn=0., *, holz=None, wall='Putz creme', roof='Ziegel rot', s=.74, rise=None, front=False,
         walm=0., muster='leiter', zwerch=False, gauben=0, form=gaube, shop=False, stacks=1, z=0., stufe=1, frei=True, laden=None):
    """A town house, w along the street and l deep, its front towards -v. A framed one leans out a little with every storey.

    holz is the timber of a framed house, None for a plastered one. front=True turns the gable to the street.
    turn is relative to the bridge. frei=False leaves the party walls bare.
    """
    q, turn = Plot(p,x,d,z,turn), turn+WINKEL
    over = .055 if holz else 0.
    n, top = max(2,round(w/.66)), floors*s
    deep = [l+2*over*j for j in range(floors)]
    for j,L in enumerate(deep):
        q.block(0,0,(j+.5)*s,w,L,s,wall)
    span = w if front else deep[-1]
    rise = rise or .62*span
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        across = side%2 == 0
        if facing < .08 or not (across or frei):
            continue
        f, m = Plot(q,0,0,0,side*pi/2), n if across else max(2,round(l/.8))
        for j,L in enumerate(deep):
            breit, y = (w,-L/2) if across else (L,-w/2)
            if j == 0:
                flach(f,-breit/2,breit/2,0.,.12*s,y-.014,'Sockel')
                for i in range(m):
                    u, t = (i+.5)*breit/m-breit/2, breit/m
                    if shop and side == 0:
                        flach(f,u-.44*t,u+.44*t,.02,.8*s,y-.012,holz or 'Rahmen')
                        flach(f,u-.38*t,u+.38*t,.08*s,.74*s,y-.021,paint.choice(läden))
                    elif i == m//2 and across:
                        flach(f,u-.14,u+.14,0.,.72*s,y-.016,'Rahmen')
                        flach(f,u-.11,u+.11,.02,.68*s,y-.023,'Eiche rot')
                    else:
                        fenster(f,u,y,.28*s,min(.32,.48*t),.46*s,stufe=stufe)
            elif holz:
                fachwerk(f,breit,y,j*s,s,m,holz,muster,stufe)
            else:
                for i in range(m):
                    fenster(f,(i+.5)*breit/m-breit/2,y,(j+.24)*s,min(.32,.46*breit/m),.54*s,stufe=stufe,laden=laden if across else None)
                f.block(0,y-.015,j*s,breit+.03,.04,.045,'Rahmen')
        if across == front:
            giebel(f,span,-(deep[-1] if front else w)/2,top,rise,holz,walm)
    trim = holz or 'Rahmen'
    if front:
        dach(Plot(q,0,0,0,pi/2),deep[-1],w,top,rise,roof,wall,trim,walm)
        for a in (-pi/2,pi/2):
            for i in range(min(2,gauben)) if cos(turn+a) > .08 else ():
                gaube(Plot(q,0,0,0,a),((i+.5)/min(2,gauben)-.5)*.62*l,w/2,top,2*rise/w,.3,.34,.2*rise,wall,roof,stufe)
    else:
        dach(q,w,deep[-1],top,rise,roof,wall,trim,walm)
        b = deep[-1]/2
        k = rise/b
        for g,facing in ((q,cos(turn)),(Plot(q,0,0,0,pi),-cos(turn))):
            if facing < .08:
                continue
            if zwerch:
                gaube(g,0,b+.03,top,k,0.,.44*w,.42*rise,wall,roof)
                if holz:
                    f = Plot(g,0,0)
                    for c in (-1,1):
                        flach(f,c*.2*w-.025,c*.2*w+.025,top,top+.42*rise,-b-.045,holz)
                        balken(f,(c*.21*w,top+.42*rise),(0,top+.42*rise+.21*w),.05,-b-.045,holz)
            for i in range(gauben):
                u = ((i+.5)/gauben-.5)*.94*w
                if not (zwerch and abs(u) < .32*w) and abs(u) < w/2-.2-run_walm(walm,b):
                    form(g,u,b,top,k,.3 if form is schlepp else .34,min(.62 if form is schlepp else .34,(.68 if form is schlepp else .5)*w/gauben),
                         .17*rise,wall,roof,stufe)
    for i in range(stacks):
        u, v = (.3 if i else -.33)*w*paint.uniform(.6,1.1), paint.uniform(.06,.25)*l
        if front or walm:
            u, v = (.2 if i else -.2)*w, paint.uniform(-.2,.2)*l
        schornstein(q,u,v,top,top+rise+paint.uniform(.1,.26))


def run_walm(walm, b):
    return .5*b*walm


# --- The bridge ----------------------------------------------------------------------------------

group('11  •  Krämerbrücke')
BÖGEN, PFEILER, HALB = (1.7,1.9,2.1,2.15,1.95,1.7), .55, 14.
STEIN, AUSSEN, GASSE = 2.85, 3.25, .85      # face of the masonry, face of the houses, half the width of the lane


def deck(u):
    return .1+.34*cos(pi*u/2/HALB)


p = city_parts()
br = Plot(p,*MITTE,0.,WINKEL)
u = ufer = -(sum(BÖGEN)+PFEILER*(len(BÖGEN)-1))/2
for i,w in enumerate(BÖGEN):
    n, fuß, kopf = 14, -1.25, deck(u+w/2)-.3
    kurve = [(u+w*(k/n),fuß+(kopf-fuß)*sqrt(max(0.,1-(2*k/n-1)**2))) for k in range(n+1)]
    for (a,z),(b,t) in zip(kurve,kurve[1:]):
        for s in (-1,1):
            br.face([(a,s*STEIN,z),(b,s*STEIN,t),(b,s*STEIN,deck(b)),(a,s*STEIN,deck(a))][::-s],'Bruchstein')
        br.face([(a,STEIN,z),(b,STEIN,t),(b,-STEIN,t),(a,-STEIN,z)],'Bruchstein')
    archivolt(br,u+w/2,-STEIN-.035,fuß,w/2,kopf-fuß,.17,.055,'Sandstein',n)
    # Lanterns hung beneath the springers during the festival. The spans
    # are lit from within, so each arch keeps its dark outer rim.
    if i in (1,2,3,4):
        x, d = ort(u+w/2,-STEIN+.36)
        lamp('Brückenfest • Gera',xyz(x,d,kopf-.45),18.,.19,'ffa752')
    if i < 5:
        br.block(u+w+.27,-STEIN-.46,-.694,.182,.295,.1,'Eisen')
        lathe(br,u+w+.27,-STEIN-.51,[(-.65,.056),(-.57,.089),(-.43,.074)],'Leuchte',7)
        lathe(br,u+w+.27,-STEIN-.51,[(-.426,.1),(-.37,.033)],'Eisen',7)
    u += w
    if i < 5:
        c, h = u+PFEILER/2, deck(u+PFEILER/2)
        br.block(c,0.,(h-2.2)/2,PFEILER,2*STEIN,h+2.2,'Bruchstein')
        rings(br,[[(c-e,-STEIN+.06,z),(c,-STEIN-o,z),(c+e,-STEIN+.06,z)] for z,e,o in ((-2.2,.33,.66),(-.86,.31,.62),(-.8,.36,.7),(-.72,.36,.7),(-.3,.2,.02))],'Quader')
        u += PFEILER
for s in (-1,1):
    a, b = sorted((s*HALB,-s*ufer))
    ring = [(a,-2.2),(b,-2.2)]+[(b+(a-b)*k/6,deck(b+(a-b)*k/6)) for k in range(7)]
    for v,o in ((-STEIN,1),(STEIN,-1)):
        br.face([(u,v,z) for u,z in ring][::o],'Bruchstein')
for i in range(28):
    a, b = -HALB+i, -HALB+i+1
    br.face([(a,-GASSE,deck(a)),(b,-GASSE,deck(b)),(b,GASSE,deck(b)),(a,GASSE,deck(a))],'Pflaster')


def altan(f, y, z, w, holz):
    """A wooden gallery on struts across a river front."""
    f.block(0,y-.18,z,w,.38,.05,holz)
    f.block(0,y-.34,z+.36,w,.045,.04,holz)
    for i in range(round(w/.13)+1):
        u = min(w/2-.02,-w/2+.02+.13*i)
        f.block(u,y-.34,z+.18,.05 if i%4 == 0 else .024,.03,.34,holz)
    for s in (-1,1):
        f.block(s*(w/2-.02),y-.17,z+.36,.04,.34,.04,holz)
        f.tube((s*.38*w,y+.02,z-.34),(s*.38*w,y-.3,z-.02),.026,holz,n=4)


def brückenhaus(u, w, s, wall, holz, roof, rise, muster, gauben, form, extra='', nord=True, ende=0):
    """A house on the bridge. The river side hangs over the water on beams and struts, the shop opens to the lane."""
    q = Plot(br,u,0.,deck(u),0. if nord else pi)
    l, n, top = AUSSEN-GASSE, max(2,round(w/.62)), 3*s
    out, b, dunkel = (.045 if holz else 0.), l/2, holz or 'Eiche'
    h = Plot(q,0.,-(AUSSEN+GASSE)/2)
    q.block(0,-AUSSEN+.07,-.075,w,.12,.13,dunkel)
    m = max(2,round(w/.5))
    for i in range(m):
        c = ((i+.5)/m-.5)*w
        q.block(c,-(AUSSEN+STEIN)/2-.03,-.055,.085,AUSSEN-STEIN+.2,.1,dunkel)
        q.tube((c,-STEIN+.02,-.44),(c,-AUSSEN+.08,-.1),.036,dunkel,n=4)
    laden = next((k for k in ('Laden grün','Laden braun','Laden blau') if k.split()[1] in extra),None)
    for j in range(3):
        y, z = -b-out*j, j*s
        h.block(0,-out*j/2,z+s/2,w,l+out*j,s,wall)
        if holz:
            fachwerk(h,w,y,z,s,n,holz,muster,1,.028,.3 if 'kasten' in extra else 0.)
        else:
            t = w/n
            for i in range(n):
                fenster(h,(i+.5)*t-w/2,y,z+.27*s,min(.32,.42*t),.52*s,stufe=2,laden=laden,kasten='kasten' in extra and j == 1)
            h.block(0,y-.015,z+.02,w,.05,.05,'Rahmen')
        f = Plot(h,0,0,0,pi)
        if j == 0:
            flach(f,-.46*w,.46*w,.03,.78*s,-b-.012,dunkel)
            for i in range(n):
                flach(f,((i+.08)/n-.5)*.9*w,((i+.92)/n-.5)*.9*w,.1,.7*s,-b-.022,paint.choice(('honey','amber','honey')))
            f.face([(-.42*w,-b-.02,.82*s),(-.42*w,-b-.34,.7*s),(.42*w,-b-.34,.7*s),(.42*w,-b-.02,.82*s)],paint.choice(('Tuch rot','Tuch creme','Tuch grün')))
        else:
            for i in range(n):
                fenster(f,((i+.5)/n-.5)*w,-b,z+.3*s,.3,.46*s,stufe=0)
        if ende:
            e = Plot(h,0,0,0,-ende*pi/2)
            if holz:
                fachwerk(e,l,-w/2,z,s,3,holz,muster,1)
            else:
                for i in range(3):
                    fenster(e,(i-1)*.76,-w/2,z+.27*s,.3,.5*s)
    L = l+2*out
    d = Plot(h,0.,-out)
    if ende:
        giebel(Plot(h,0,0,0,-ende*pi/2),l,-w/2,top,rise,holz)
    dach(d,w,L,top,rise,roof,wall,holz or 'Rahmen',over=.13,verge=.05 if ende else .015)
    k = 2*rise/L
    for g in (d,Plot(d,0,0,0,pi)):
        quer = 'zwerch' in extra and g is d
        if quer:
            gaube(g,0,L/2+.03,top,k,0.,.46*w,.4*rise,wall,roof)
            for c in (-1,1) if holz else ():
                flach(g,c*.21*w-.025,c*.21*w+.025,top,top+.4*rise,-L/2-.045,holz)
                balken(g,(c*.22*w,top+.4*rise),(0,top+.4*rise+.215*w),.05,-L/2-.045,holz)
        for i in range(gauben):
            c = ((i+.5)/gauben-.5)*.92*w
            if not quer or abs(c) > .3*w:
                form(g,c,L/2,top,k,.28,min(.66 if form is schlepp else .36,(.7 if form is schlepp else .5)*w/gauben),.19*rise,wall,roof)
    if nord and 'altan' not in extra:
        # Window boxes at slightly different levels. Let the nasturtiums
        # trail down the timbers without hiding a whole storey.
        garden = Random(round((u+HALB)*100))
        bed = ('db412d','ea8e32','ee7d99','f2e9d2','bd3745')[int(u+HALB)%5]
        level = 1. if 'kasten' not in extra else 2.
        height = (level+.16)*s
        for j in range(n):
            if (j+int(u+HALB))%3 == 0:
                continue
            pos = ((j+.5)/n-.5)*w
            ledge = -b-level*out-.118
            h.block(pos,ledge,height,.45,.194,.093,'Eiche braun')
            for i in range(8):
                a = pos+(i-3.5)*.052
                y = ledge-.076+garden.uniform(-.056,.055)
                z = height+garden.uniform(.069,.143)
                h.tube((a,ledge,height+.033),(a,y,z),.059,'48702f',.038,n=4)
                h.vertical(a,y,z-.04,z+.041,.065,bed if i%3 else 'f9dfbe',.04,n=5)
                if i%4 == 0:
                    h.tube((a,y,z),(a+.03,ledge-.158,height-.14),.039,'779747',.013,n=4)
                    h.vertical(a+.036,ledge-.158,height-.155,height-.062,.049,bed,.033,n=5)
    if 'altan' in extra:
        altan(h,-b-out,s+.04,.62*w,dunkel)
    schornstein(h,paint.choice((-.3,.3))*w,paint.uniform(.1,.24)*l,top,top+rise+paint.uniform(.16,.34),.2)


häuser = (
    (1.55,.8,'Putz weiß','Eiche','Ziegel rot',1.6,'leiter',1,schlepp,''), (1.9,.86,'Putz ocker',None,'Ziegel braun',1.72,'',2,gaube,'grün'),
    (1.35,.79,'Putz creme','Eiche rot','Ziegel hell',1.52,'kreuz',1,gaube,'kasten'), (2.2,.84,'Putz weiß','Eiche braun','Ziegel rot',1.7,'mann',2,gaube,'zwerch'),
    (1.6,.81,'Putz grün',None,'Ziegel alt',1.6,'',2,gaube,'braun kasten'), (1.75,.87,'Putz weiß','Eiche','Ziegel rot',1.72,'strebe',1,schlepp,'kasten'),
    (2.4,.8,'Putz rosa','Eiche grau','Ziegel hell',1.6,'leiter',3,gaube,'altan'), (1.45,.86,'Putz gelb',None,'Ziegel braun',1.66,'',1,gaube,'grün kasten'),
    (1.9,.8,'Putz creme','Eiche braun','Ziegel rot',1.58,'kreuz',2,schlepp,''), (1.3,.88,'Putz weiß','Eiche rot','Ziegel alt',1.74,'leiter',1,gaube,'kasten'),
    (2.1,.82,'Putz ocker','Eiche','Ziegel rot',1.64,'mann',2,gaube,'zwerch'), (1.7,.86,'Putz blau',None,'Ziegel hell',1.7,'',2,gaube,'blau'),
    (1.5,.79,'Putz weiß','Eiche braun','Ziegel braun',1.54,'strebe',1,schlepp,'altan'), (2.,.85,'Putz gelb','Eiche','Ziegel rot',1.68,'leiter',2,gaube,'kasten'),
    (1.6,.81,'Putz rot',None,'Ziegel alt',1.6,'',1,gaube,'braun'), (1.7,.84,'Putz weiß','Eiche','Ziegel hell',1.66,'mann',2,schlepp,''))
u = -HALB
for i,row in enumerate(häuser):
    brückenhaus(u+row[0]/2,row[0]-.012,*row[1:],ende=(i == 0)-(i == 15))
    u += row[0]
u = -HALB
for i,row in enumerate(häuser[8:]+häuser[:8]):
    brückenhaus(u+row[0]/2,row[0]-.012,*row[1:],nord=False,ende=(i == 15)-(i == 0))
    u += row[0]
bd.put(p,'Krämerbrücke',0,0,0,haze=0.,flood=.28)      # lit by its own lamps at night
plots.reserve(*ort(0,0),2*HALB+.2,6.9,WINKEL,fixed=True)


group('12  •  Ägidienkirche')


def spitz(f, u, y, z, w, h, m, rahmen='Sandstein', t=.06, stab=True):
    """A pointed window in the wall v = y."""
    def form(a, b, lo):
        return [(u-a,z-lo),(u+a,z-lo),(u+a,z+b-1.5*a),(u+.66*a,z+b-.62*a),(u,z+b),(u-.66*a,z+b-.62*a),(u-a,z+b-1.5*a)]
    for ring,out,mat in ((form(w/2+t,h+1.6*t,t),.2*t,rahmen),(form(w/2,h,0.),.4*t,m)):
        f.face([(p,y-out,q) for p,q in ring],mat)
    if stab:
        flach(f,u-.03*w-.004,u+.03*w+.004,z,z+h-.25*w,y-.55*t,rahmen)


p = city_parts()
k = Plot(p,*ort(-16.9,-.2),0.,WINKEL)      # u west, v south
L, B, T, SOCKEL = 2.7, 1.8, 4.35, 2.45
ost = Plot(k,0,0,0,-pi/2)                  # the front to the market, its u runs north
for v0,v1 in ((-B,-.425),(.825,B)):
    k.block(0,(v0+v1)/2,SOCKEL/2,2*L,v1-v0,SOCKEL,'Bruchstein')
k.block(0,0,(SOCKEL+T)/2,2*L,2*B,T-SOCKEL,'Bruchstein')
kurve = [(-.2-.625*cos(i*pi/12),1.36+.66*sin(i*pi/12)) for i in range(13)]
for f in (ost,Plot(k,0,0,0,pi/2)):
    s = 1 if f is ost else -1
    for (a,z),(b,t) in zip(kurve,kurve[1:]):
        a, b = (a,b) if s > 0 else (-b,-a)
        z, t = (z,t) if s > 0 else (t,z)
        f.face([(a,-L,z),(b,-L,t),(b,-L,SOCKEL),(a,-L,SOCKEL)],'Bruchstein')
        f.face([(a,-L+.5,z),(b,-L+.5,t),(b,-L,t),(a,-L,z)],'Quader')
    archivolt(f,-.2*s,-L-.035,1.36,.625,.66,.17,.055,'Sandstein',12)
    for c in (-.71,.71):
        f.block(-.2*s+c,-L-.01,.68,.17,.05,1.36,'Sandstein')
k.block(0,0,SOCKEL+.03,2*L+.1,2*B+.1,.09,'Sandstein')
k.block(0,0,T-.05,2*L+.12,2*B+.12,.1,'Sandstein')
dach(k,2*L,2*B,T,2.75,'Schiefer','Bruchstein','Sandstein',over=.14,verge=.05)
# The choir bay above the gateway.
erker = [(-.5,-.62),(.5,-.62),(.86,.04),(-.86,.04)]
def ring(z, g):
    return [(-.2+g*a,-L+g*b,z) for a,b in erker]
rings(ost,[ring(2.02,.24),ring(2.2,.62),ring(2.5,.98),ring(2.5,1.06),ring(2.62,1.06)],'Sandstein')
rings(ost,[ring(2.62,1.),ring(4.3,1.)],'Quader',False)
rings(ost,[ring(4.3,1.09),ring(4.42,1.09)],'Sandstein')
rings(ost,[ring(4.42,1.13),ring(5.5,.02)],'Schiefer')
spitz(ost,-.2,-L-.62,2.92,.5,1.24,'honey')
for s in (-1,1):
    spitz(Plot(ost,-.2+s*.68,-L-.29,0,s*1.072),0,0,2.92,.38,1.24,'honey')
for u,z,h in ((-1.42,3.05,.92),(1.18,3.05,.92),(-.5,5.62,.5),(.1,5.62,.5)):
    spitz(ost,u,-L,z,.3 if h > .6 else .2,h,'smoke',stab=False)
ost.block(0,-L,T+2.98,.07,.07,.5,'Sandstein')
ost.block(0,-L,T+3.06,.3,.07,.07,'Sandstein')
for u,m in ((-1.98,'smoke'),(-.72,'honey')):
    spitz(k,u,-B,2.75,.52,1.42,m)
    flach(k,u-.16,u+.16,.95,1.45,-B-.014,'Sandstein')
    flach(k,u-.12,u+.12,1.,1.4,-B-.024,'smoke')
for u in (-2.6,-1.35,-.1):
    rings(k,[[(u-.13,-B-o,z),(u+.13,-B-o,z),(u+.13,-B+.04,z),(u-.13,-B+.04,z)] for z,o in ((0.,.42),(1.7,.42),(1.86,.3),(3.3,.3),(3.75,.02))],'Quader')
# The tower on the river side of the gate. Its helm is not checked against a picture.
t, W = Plot(k,1.3,-2.75), 1.02
t.block(0,0,3.6,2*W,2*W,7.2,'Bruchstein')
frieze(t,0,0,[(0.,2.3,2.3),(.42,2.3,2.3),(.52,2.05,2.05)],'Sockel')
for i in range(22):
    for a,b in ((-1,-1),(1,-1),(-1,1)):
        w, l = (.3,.17) if i%2 else (.17,.3)
        t.block(a*(W+.02-w/2),b*(W+.02-l/2),.68+.3*i,w,l,.27,'Quader')
for z in (2.48,5.05):
    t.block(0,0,z,2*W+.12,2*W+.12,.1,'Sandstein')
for side in range(4):
    f = Plot(t,0,0,0,side*pi/2)
    for u in (-.36,.36):
        spitz(f,u,-W,5.4,.46,1.34,'Schatten',stab=False)
        for i in range(4):
            flach(f,u-.2,u+.2,5.5+.2*i,5.58+.2*i,-W-.035,'Eiche grau')
    for z in (1.4,3.5):
        spitz(f,0,-W,z,.2,.62,'smoke',stab=False)
    gaube(f,0,.98,7.72,2.44,.1,.36,.26,'Quader','Schiefer')
frieze(t,0,0,[(7.12,2.1,2.1),(7.24,2.36,2.36),(7.34,2.36,2.36)],'Sandstein')
frieze(t,0,0,[(7.34,2.5,2.5),(7.72,1.96,1.96),(10.05,.07,.07)],'Schiefer')
lathe(t,0,0,[(9.98,.03),(10.08,.1),(10.18,.03),(10.2,.018),(10.66,.014)],'Gold',8)
t.block(0,0,10.5,.26,.025,.025,'Gold')
p.draw('Ägidienkirche',0,0,0)
plots.reserve(*ort(-16.9,-.2),5.6,3.9,WINKEL,fixed=True)
plots.reserve(*ort(-15.6,-2.95),2.5,2.5,WINKEL,fixed=True)


# --- The old town on both banks ------------------------------------------------------------------

group('13  •  Altstadt')
putze = ('Putz creme','Putz weiß','Putz ocker','Putz grau','Putz rosa','Putz grün','Putz gelb','Putz blau','Putz creme')
gefache = ('Putz weiß','Putz creme','Putz weiß','Putz gelb','Putz rosa')
hölzer = ('Eiche','Eiche','Eiche braun','Eiche rot','Eiche grau')
dächer = 2*ziegel[:5]+ziegel[5:]
FUTTER = [achse(*q) for q in ((-16.6,-29.),(-15.6,-41.),(-17.1,-53.),(-16.2,-76.))]      # Futterstraße, from the market to the lower edge
höfe = []


def frei(u, v, r=1.15):
    """True where a house may stand: off the river and its lawn, the market, the place beside the church and Futterstraße."""
    if not -(WIESE+.3+r if v < -3 else 1.1+r) > (o := abstand(u,v)) and o < 1.9+r:
        return False
    u0, u1, v0, v1 = MARKT
    if u0 < u < u1+1. and v0 < v < v1 or u1 <= u < -9. and v0-1.2 < v < 2.:
        return False
    return bd._apart(FUTTER,u,v)[0] > 1.3+.85*r


def zeile(p, r, start, ende, *, w=(1.8,2.8), l=(2.2,2.7), floors=(2,3,3), s=.74, fach=.5, shop=0., vorn=.14, lücken=.05, eng=.94, tief=7.6):
    """Houses side by side from start to ende, both (u, v). Their fronts look to the right of that walk."""
    long = hypot(ende[0]-start[0],ende[1]-start[1])
    turn = atan2(ende[1]-start[1],ende[0]-start[0])
    t, last = 0., (None,None)
    while t < long-1.3:
        k, m = min(r.uniform(*w),long-t), r.uniform(*l)
        o = m/2+r.uniform(0.,.14)
        u = start[0]+(t+k/2)*cos(turn)-o*sin(turn)
        v = start[1]+(t+k/2)*sin(turn)+o*cos(turn)
        t += k+(r.uniform(.9,1.7) if r.random() < lücken else .02)
        x, d = ort(u,v)
        if abs(x) > 31.+.12*d or not -73 < d < tief or not frei(u,v) or not plots.fits(x,d,eng*k,.92*m,turn+WINKEL):
            continue
        plots.reserve(x,d,k,m,turn+WINKEL,fixed=True)
        holz = r.choice(hölzer) if r.random() < fach else None
        last = r.choice([q for q in (gefache if holz else putze) if q != last[0]]), r.choice([q for q in dächer if q != last[1]])
        gable = r.random() < vorn
        haus(Plot(p,*MITTE,0.,WINKEL),u,v,k-.04,m,r.choice(floors),turn,holz=holz,wall=last[0],roof=last[1],s=s*r.uniform(.94,1.06),
             rise=.62*(k if gable else m)*r.uniform(.94,1.14),front=gable,shop=r.random() < shop,walm=r.choice((0.,0.,.4)) if gable or r.random() < .1 else 0.,
             muster=r.choice(('leiter','kreuz','mann','strebe')),zwerch=not gable and k > 2.1 and r.random() < .3,
             gauben=r.choice((0,1,2,2,3)),form=r.choice((gaube,gaube,schlepp)),stacks=r.choice((1,1,2)),
             laden=r.choice((None,None,'Laden grün','Laden braun','Laden blau')))


def block(name, seed, ecken, seiten=(0,3,2,1), hof=True, **stil):
    """The rows around one block. ecken run counterclockwise, side k starts at corner k."""
    r, p = Random(seed), city_parts()
    for k in seiten:
        zeile(p,r,ecken[k],ecken[(k+1)%4],**stil)
    p.draw(name,0,0,0)
    if hof:
        höfe.append((ecken,r))


def krumm(u, v):
    """The streets are old, none of them is straight."""
    return u+.8*sin(.13*v+1.)+.35*sin(.31*u), v+.9*sin(.11*u+.6)+.3*sin(.27*v+.4*u)


def viereck(u0, u1, v0, v1):
    return [krumm(*q) for q in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]


# The fronts that matter most come first: the market, Futterstraße and the quays.
u0, u1, v0, v1 = MARKT
p, r = city_parts(), Random(501)
zeile(p,r,(u1+1.4,v1+.2),(u0-2.,v1+.2),shop=.7,floors=(3,3,2),s=.8,vorn=.3,fach=.6)
zeile(p,r,(u0,v1),(u0,v0+1.2),shop=.7,floors=(3,2,3),fach=.6)
p.draw('Wenigemarkt',0,0,0)
p = city_parts()
for (a,b),(c,d) in zip(FUTTER,FUTTER[1:]):
    n = hypot(c-a,d-b)
    e, f = 1.4*(d-b)/n, 1.4*(c-a)/n
    zeile(p,r,(c+e,d-f),(a+e,b-f),shop=.65,floors=(3,3,2,4),s=.72,w=(1.6,3.1),l=(2.2,3.),fach=.45,vorn=.4,lücken=.1)
    zeile(p,r,(a-e,b+f),(c-e,d+f),shop=.65,floors=(2,3,2,3),s=.72,w=(1.6,3.),l=(2.2,2.9),fach=.55,vorn=.4,lücken=.12)
p.draw('Futterstraße',0,0,0)
p = city_parts()
zeile(p,r,kante(4.6,-1,1.3),kante(8.6,-1,1.3),floors=(3,2))
zeile(p,r,kante(8.6,-1,1.3),kante(15.,-1,1.3),floors=(3,2))
p.draw('An der Stadtmünze',0,0,0)
stationen = (-4.8,-13.9,-22.,-28.8,-34.6,-39.7,-44.3,-48.5,-52.4,-56.)
for i,(a,b) in enumerate(zip(stationen,stationen[1:])):
    for j,(o,q) in enumerate(((3.1,11.2),(13.,21.2),(23.,31.2))):
        t = .45 if i else 0.
        block(f'Michaelisviertel {i+1}.{j+1}',700+10*i+j,[kante(b+t,1,o),kante(b+t,1,q),kante(a-t,1,q),kante(a-t,1,o)],(3,0,1,2),
              shop=.25 if j == 0 else 0.,floors=(3,3,2) if j == 0 else (2,3,3))
k = 0
for name,us,vs in (
        ('Kürschnergasse',(-20.4,-9.2),(3.,14.2,25.4,36.6)), ('Pilse',(-34.4,-23.),(9.8,21.,32.2,43.4)),
        ('Meienbergstraße',(-46.4,-58.,-69.6),(-6.6,4.6,15.8,27.,38.2)), ('Schottenstraße',(-46.4,-58.,-69.6,-81.2),(-17.8,-29.,-40.2,-51.4)),
        ('Gotthardtstraße',(-34.8,-23.4,-12.),(-22.4,-33.4,-44.4,-55.4))):
    for u in us:
        for v in vs:
            x, d = ort(u+4.8,v+4.8)
            if abs(x) < 36+.12*d and -80 < d < 13:
                k += 1
                block(f'{name} {k}',1000+10*k,viereck(u,u+9.7,v,v+9.5))


# --- Fischmarkt ----------------------------------------------------------------------------------

group('14  •  Fischmarkt')
town.plots = plots          # the far town keeps clear of everything placed here
fluss = [ort(lauf(v)[0],v) for v in [2.+1.5*i for i in range(26)]]
x, d = fluss[-1]
fluss += [(x-3.,d+8.),(x-12.,d+18.),(x-32.,d+30.)]
town.river(fluss,3.2,drop=1.57)
funke, ufer = town.spark, []


def spark(x, d, height=1.):
    """The Gera runs away from the viewer. Every third pair of its lanterns is enough, more of them merge into a bar of light."""
    if bd._apart(fluss,x,d)[0] < 2.2:
        ufer.append(x)
        if len(ufer)%6 not in (1,2):
            return
    funke(x,d,height)


town.spark = spark
kit = town._water
town._water = lambda way, half, drop: kit([q for q in way if q[1] > 52.],half,drop)
gold, stein = 'Gold', 'Domstein'


def spitzturm(p, x, y, z, r, h, m='Schiefer', n=4):
    lathe(p,x,y,[(z,r),(z+h,.02*r)],m,n,pi/n)


def rathaus(p):
    """Neo-Gothic, sandstone, with a stepped gable, tall windows on the main floor and a gilded ridge turret."""
    w, l, h = 3.3, 2.5, 2.05
    p.block(0,0,h/2-.4,w,l,h+.8,stein)
    for z,t in ((.66,.07),(1.5,.06),(h,.1)):
        p.block(0,0,z,w+.1,l+.1,t,'Sandstein')
    for side,breit,n in ((0,w,7),(1,l,5),(3,l,5)):
        f, y = Plot(p,0,0,0,side*pi/2), -(l if side == 0 else w)/2
        for i in range(n):
            u = ((i+.5)/n-.5)*.94*breit
            spitz(f,u,y,.06,.26,.5,'Schatten' if i != n//2 else 'Eiche',t=.03,stab=False)
            spitz(f,u,y,.76,.24,.66,'honey',t=.035)
            for c in (-.06,.06):
                flach(f,u+c-.045,u+c+.045,1.6,1.94,y-.012,paint.choice(('cool','honey','smoke')))
        for i in range(n+1):
            u = (i/n-.5)*.97*breit
            f.block(u,y-.02,h/2,.05,.07,h,'Sandstein')
            spitzturm(f,u,y-.02,h,.045,.26,'Sandstein')
    dach(p,w,l,h+.04,1.12,'Schiefer',stein,'Sandstein',over=.04,verge=.02)
    f = Plot(p,.1,0)
    y, stufen = -l/2-.1, ((.72,2.5),(.54,2.82),(.35,3.12),(.17,3.38))
    f.block(0,y+.05,h/2,1.44,.1,h,stein)
    lo = h
    for a,z in stufen:
        f.block(0,y+.06,(lo+z)/2,2*a,.12,z-lo,stein)
        f.block(0,y+.06,z,2*a+.05,.17,.035,'Sandstein')
        for s in (-1,1):
            spitzturm(f,s*(a-.05),y+.06,z,.05,.2,'Sandstein')
        lo = z
    lathe(f,0,y+.06,[(3.38,.02),(3.46,.06),(3.54,.02),(3.72,.012)],gold,6)
    for u in (-.36,0.,.36):
        spitz(f,u,y,.76,.26,.7,'honey',t=.035)
        spitz(f,u,y,1.6,.2,.44,'honey',t=.03,stab=False)
    for u in (-.22,.22):
        spitz(f,u,y,2.16,.17,.4,'cool',t=.03,stab=False)
    f.face([(.15*cos(i*pi/6),y-.03,2.8+.15*sin(i*pi/6)) for i in range(12)],gold)
    f.face([(.12*cos(i*pi/6),y-.036,2.8+.12*sin(i*pi/6)) for i in range(12)],'Rahmen')
    f.block(0,y-.1,.7,1.2,.24,.05,'Sandstein')
    t = -1.02
    lathe(p,t,0,[(2.9,.2),(3.62,.2)],stein,8,pi/8)
    for i in range(8):
        flach(Plot(p,t,0,0,i*pi/4),-.045,.045,3.2,3.52,-.195,'Schatten')
    lathe(p,t,0,[(3.6,.26),(3.66,.26),(4.5,.012)],'Schiefer',8,pi/8)
    lathe(p,t,0,[(4.46,.02),(4.53,.055),(4.6,.02),(4.78,.01)],gold,6)


def giebelhaus(p, w, l, s, wall, trim, roof, glanz=False):
    """A merchant's house of about 1600: three storeys, a scrolled gable in steps, trimmed with stone and a little gold."""
    n, h = max(3,round(w/.46)), 3*s
    p.block(0,0,h/2-.4,w,l,h+.8,wall)
    rise = .8*w
    dach(Plot(p,0,0,0,pi/2),l,w,h,rise-.12,roof,wall,trim,over=.05,verge=-.02)
    y = -l/2
    for j in range(3):
        for i in range(n):
            u = ((i+.5)/n-.5)*.94*w
            if j == 0:
                flach(p,u-.16,u+.16,.04,.78*s,y-.012,trim)
                flach(p,u-.13,u+.13,.08,.73*s,y-.02,paint.choice(läden))
            else:
                fenster(p,u,y,(j+.22)*s,.22,.56*s,trim)
        p.block(0,y-.02,(j+1)*s,w+.06,.09,.06,trim)
    stufen = ((.5,.0,.3),(.36,.3,.58),(.22,.58,.82),(.1,.82,1.))
    for a,lo,hi in stufen:
        p.block(0,y+.03,h+(lo+hi)/2*rise,2*a*w,.12,(hi-lo)*rise,wall)
        p.block(0,y+.02,h+hi*rise,2*a*w+.05,.17,.035,trim)
        for c in (-1,1):
            lathe(p,c*(a*w-.03),y+.03,[(h+hi*rise,.035),(h+hi*rise+.05,.05),(h+hi*rise+.2,.008)],gold if glanz else trim,5)
            archivolt(p,c*a*w,y-.035,h+lo*rise+.05,.03,.03,.06,.05,trim,6,-pi/2 if c < 0 else pi/2,pi/2 if c < 0 else 3*pi/2)
    for z,us in ((.06,(-.24,0.,.24)),(.36,(-.12,.12)),(.62,(0.,))):
        for u in us:
            fenster(p,u*w,y-.03,h+z*rise,.17,.2*rise,trim,0)
    lathe(p,0,y+.03,[(h+rise,.02),(h+rise+.07,.055),(h+rise+.14,.01)],gold,6)


teile = city_parts()
for x0,x1,d1 in ((-2.05,12.,38.),(-17.,-5.16,28.)):
    for i in range(8):
        a, b = NEAR-.02+(d1-NEAR)*i/8, NEAR-.02+(d1-NEAR)*(i+1)/8
        teile.face([(x,d,town.base(d)+(.03 if d < d1 else -.25)) for x,d in ((x0,a),(x1,a),(x1,b),(x0,b))],'Platten' if x0 > -5 else 'Pflaster')
for name,bau,x,d,turn in (
        ('rathaus',rathaus,-.15,25.6,.02), ('stadtwaage',lambda q: giebelhaus(q,1.3,2.2,.55,'Putz creme','Sandstein','Ziegel rot'),2.22,25.3,.03),
        ('breiter herd',lambda q: giebelhaus(q,1.75,2.3,.58,'Putz rot','Rahmen','Ziegel braun',True),5.95,25.1,-.04),
        ('gildehaus',lambda q: giebelhaus(q,1.6,2.3,.55,'Domstein','Rahmen','Ziegel rot',True),7.75,25.,-.05),
        ('ecke',lambda q: giebelhaus(q,1.5,2.2,.52,'Putz ocker','Rahmen','Ziegel hell'),9.4,24.8,-.08)):
    bau(Plot(teile,x,d,town.ground(x,d-1.2),turn))
    plots.reserve(x,d,3.7 if bau is rathaus else 1.9,3.,turn,fixed=True)
teile.vertical(1.1,25.4,town.ground(1.1,24.4)+2.9,town.ground(1.1,24.4)+4.1,.018,'Rahmen',n=5)
bd.put(teile,'Fischmarkt',0,0,0,haze=.1,flood=.16)
tricolour('Landesfahne',1.12,25.4,town.ground(1.1,24.4)+4.06,.62,('efe4d6','c2503f'),.1)
plots.reserve(3.4,16.6,11.2,15.6,0.,fixed=True)
plots.reserve(3.95,40.,2.1,36.,-.01,fixed=True)      # Marktstraße, open to the steps of the cathedral
# The Rathausbrücke, three flat arches behind the roofs of the Krämerbrücke.
teile = city_parts()
q = Plot(teile,-3.7,21.4,town.ground(0.,21.4),.04)
for i in range(3):
    a, w = -1.86+1.24*i, 1.1
    kurve = [(a+.07+w*k/8,-.9+.72*sqrt(max(0.,1-(k/4-1)**2))) for k in range(9)]
    for (u,z),(U,Z) in zip(kurve,kurve[1:]):
        q.face([(u,-1.,z),(U,-1.,Z),(U,-1.,.12),(u,-1.,.12)],'Quader')
        q.face([(u,1.,z),(U,1.,Z),(U,-1.,Z),(u,-1.,z)],'Quader')
for i in range(4):
    q.block(-1.86+1.24*i,0,-.8,.2,2.2,1.84,'Quader')
q.block(0,0,.13,6.4,2.1,.06,'Pflaster')
for s in (-1,1):
    q.block(0,s*1.03,.27,5.2,.09,.3,'Sandstein')
for u in (-2.2,-.75,.75,2.2):
    q.block(u,-1.03,.32,.2,.16,.4,'Sandstein')
bd.put(teile,'Rathausbrücke',0,0,0,haze=.07)
plots.reserve(-9.4,21.2,6.,1.9,.04,fixed=True)


# --- Cathedral hill ------------------------------------------------------------------------------

group('15  •  Domberg')
surface('Treppe','e9dfc6',.8,texture=('cdbf9f',(2.,2.2,2.6),.012))
MASS, HOCH = 1/14.5, 14.5      # scene metres to a real one, height of the terrace above the square
teile = city_parts()
g = Plot(teile,0,0,0,0.,MASS)         # u north, v west, in real metres


def lanzette(x, y, turn, z, w, h, m='smoke'):
    spitz(Plot(g,x,y,0,turn),0,0,z,w,h,m,'Sandstein',.8,stab=w > 2.6)


def domturm(x, y, w, z0, z1, tip, m, breit=1.):
    """A square tower with string courses, paired belfry windows, four pinnacles and an octagonal slate spire."""
    g.block(x,y,(z0+z1)/2,w,w,z1-z0,stein)
    n = max(2,round((z1-z0)/12))
    for i in range(1,n+1):
        g.block(x,y,z0+i*(z1-z0)/n,w+1.,w+1.,.9,'Sandstein')
    for side in range(4):
        f = Plot(g,x,y,0,side*pi/2)
        for u in (-.21*w,.21*w):
            spitz(f,u,-w/2,z1-(z1-z0)/n*.86,.22*w,(z1-z0)/n*.7,'Schatten','Sandstein',.5,stab=False)
        spitz(f,0,-w/2,z1-(z1-z0)/n*1.8,.16*w,(z1-z0)/n*.5,'smoke','Sandstein',.4,stab=False)
    for a in (-1,1):
        for b in (-1,1):
            spitzturm(g,x+a*.43*w,y+b*.43*w,z1,.13*w,.8*w)
    lathe(g,x,y,[(z1,.56*w*breit),(z1+.16*w,.47*w*breit),(tip,.2)],'Schiefer',8,pi/8)
    lathe(g,x,y,[(tip-.4,.3),(tip+.5,.8),(tip+1.2,.3),(tip+2.4,.16)],gold,6)


for u0,u1,v0,v1 in ((-66,-11,-28,74),(-11,11,0,74),(11,64,-10,74)):
    g.block((u0+u1)/2,(v0+v1)/2,(HOCH-14)/2,u1-u0,v1-v0,HOCH+14,'Quader')
    g.block((u0+u1)/2,v0+.4,HOCH+.6,u1-u0,1.4,1.6,'Sandstein')
for i in range(5):      # the arcades that carry the terrace of the choir, called Kavaten
    u = -60.5+9.8*i
    f = [(u-3.2*cos(k*pi/8),HOCH-6.5+3.2*sin(k*pi/8)) for k in range(9)][::-1]
    g.face([(a,-28.3,z) for a,z in [(u-3.2,1.),(u+3.2,1.)]+f],'Schatten')
    g.block(u+4.9,-28.9,HOCH/2,2.,2.6,HOCH,'Domstein')
for i in range(14):
    v = -39.+2.8*i
    g.block(0,v/2,(HOCH*(i+1)/14-14)/2,34.-.85*i,-v,HOCH*(i+1)/14+14,'Treppe')
for s in (-1,1):
    polygon(Plot(g,0,0,0,pi/2),[(-39,-2.),(0,-2.),(0,HOCH+1.2),(-39,1.2)],-s*11.6-.7 if s > 0 else 11.,1.4,'Sandstein')
# The cathedral: choir above the square, three towers across the axis, then the wide nave.
def chor(z, k, o=0.):
    return [(-36.+k*a,b+o*(b < 0)*-1.,z) for a,b in ((-4.6,-25.),(4.6,-25.),(7.8,-15.),(7.8,9.),(-7.8,9.),(-7.8,-15.))]
rings(g,[chor(HOCH-6,1.),chor(HOCH+27,1.)],stein)
rings(g,[chor(HOCH+26.4,1.08,.5),chor(HOCH+27.8,1.08,.5)],'Sandstein')
rings(g,[chor(HOCH+27.8,1.12,.7),[(-36.+a,b,HOCH+42.) for a,b in ((-.1,-17.),(.1,-17.),(.1,-16.),(.1,9.),(-.1,9.),(-.1,-16.))]],'Schiefer')
for x,y,turn in ((-38.3,-25.1,0.),(-33.7,-25.1,0.),(-29.8,-20.1,1.26),(-42.2,-20.1,-1.26)):
    lanzette(x,y,turn,HOCH+4.5,3.4 if turn else 2.7,20.,'honey')
for v in (-11.4,-5.6,.2,5.8):
    lanzette(-28.1,v,pi/2,HOCH+4.5,3.2,20.,'honey')
for u,v in ((-40.8,-25.8),(-31.2,-25.8),(-27.2,-15.6),(-27.2,-8.5),(-27.2,-2.7),(-27.2,3.)):
    g.block(u,v,HOCH+11.,1.7,1.7,26.,stein)
    spitzturm(g,u,v,HOCH+24.,1.3,7.,'Sandstein')
for u,z1,tip in ((-47.4,43.,67.),(-24.6,43.,67.),(-36.,50.,81.)):
    domturm(u,14.6,11.2,HOCH,HOCH+z1,HOCH+tip,3)
g.block(-36.,41.,HOCH+8.5,40.,42.,17.,stein)
rings(g,[[(-36+a*21,41+b*22,HOCH+17) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],
         [(-36+a*.1,41+b*17,HOCH+39) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]],'Schiefer')
for v in (25.,34.,43.,52.):
    lanzette(-15.9,v,pi/2,HOCH+3,4.4,11.)
    g.block(-15.2,v+4.6,HOCH+7.5,2.4,1.6,15.,stein)
rings(g,[[(-18+k*a,14.6+k*b,z) for a,b in ((0.,-8.),(10.,0.),(0.,8.))] for z,k in ((HOCH,1.),(HOCH+10,1.))],stein)
rings(g,[[(-18+k*a,14.6+k*b,z) for a,b in ((0.,-8.),(10.,0.),(0.,8.))] for z,k in ((HOCH+10,1.1),(HOCH+19,.02))],'Schiefer')
for s in (-1,1):
    spitz(Plot(g,-13.,14.6+s*4.,0,.9 if s < 0 else pi-.9),0,0,HOCH,4.4,8.5,'Schatten','Sandstein',.8,stab=False)
# St Severi: three slim spires across the choir, a hall under one large roof behind them.
g.block(33.,24.5,HOCH+9,32.,41.,18.,stein)
g.block(33.,24.5,HOCH+18,33.6,42.6,1.,'Sandstein')
rings(g,[[(33+a*17.2,24.5+b*21.8,HOCH+18.4) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],
         [(33+a*.1,24.5+b*10,HOCH+43) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]],'Schiefer')
for v in (10.,19.5,29.,38.5):
    lanzette(49.1,v,pi/2,HOCH+3,4.2,12.)
    g.block(49.8,v+4.7,HOCH+8,2.4,1.6,16.,stein)
for u in (27.7,38.3):
    lanzette(u,3.9,0.,HOCH+4,2.6,11.,'honey')
for u,z1,tip in ((22.4,36.,61.),(43.6,36.,61.),(33.,39.,67.)):
    domturm(u,1.2,7.6,HOCH,HOCH+z1,HOCH+tip,3,.94)
DOM = 5.05, 62.
z = town.ground(*DOM)-.24
bd.put(teile,'Dom und Severikirche',*DOM,z,-pi/6,haze=.2,flood=.42)
c, s = cos(pi/6)*MASS, -sin(pi/6)*MASS
def dom(u, v):
    return DOM[0]+u*c-v*s, DOM[1]+u*s+v*c
plots.reserve(*dom(-1,23),140*MASS,108*MASS,-pi/6,fixed=True)
plots.reserve(*dom(0,-62),130*MASS,66*MASS,-pi/6,fixed=True)
r = Random(31)
for u,v,h in ((56,-14,9),(50,-16,8),(44,-15,8),(37,-17,9),(30,-15,8),(23,-16,9),(60,-4,9),(66,8,10),(68,22,9),(16,-15,7),
              (-69,-20,9),(-72,-6,10),(-70,10,9),(-60,-21,6),(58,6,HOCH),(57,20,HOCH)):
    x, d = dom(u+r.uniform(-1.5,1.5),v)
    town.tree(x,d,r.uniform(5.,6.6)*MASS,z+(HOCH*MASS if h == HOCH else 0.))
teile = city_parts()
for i in range(26):
    x, d = dom(r.uniform(-44,44),r.uniform(-86,-50))
    q = Plot(teile,x,d,town.ground(x,d)+.03,r.uniform(-.6,.2))
    q.block(0,0,.1,.3,.2,.2,'Rahmen')
    rings(q,[[(a*.2,b*.15,.2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],[(a*.2,b*.01,.31) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]],r.choice(('Tuch rot','Tuch creme','Tuch grün','Tuch creme')))
bd.put(teile,'Domplatz • Marktstände',0,0,0,haze=.18)


# --- Petersberg ----------------------------------------------------------------------------------

group('16  •  Petersberg')
BERG = 26.4, 66.
town.hill(*BERG,17.,2.7,11.)
surface('Festung','bb9c74',.8,texture=('9a8260',(1.6,1.8,2.2),.02))
teile = city_parts()


def stern(z, g):
    """The curtain walls with their eight pointed bastions."""
    out = []
    for i in range(8):
        a = (i+.5)*pi/4
        for o,r in ((-.25,.76),(-.13,.84),(0.,1.2),(.13,.84),(.25,.76)):
            out.append((8.2*r*g*cos(a+o),4.7*r*g*sin(a+o),z))
    return out


rings(teile,[stern(-1.3,1.04),stern(.6,1.)],'Festung')
rings(teile,[stern(.6,1.014),stern(.69,1.014)],'Rahmen')
rings(teile,[stern(.69,1.),stern(.84,1.)],'Festung')
teile.face(stern(.846,.985),'Rasen')
for x,y,z in stern(0.,1.)[2::5]:      # a sentry box on the point of every bastion
    lathe(teile,x,y,[(.36,.04),(.62,.12),(.98,.12),(.98,.16),(1.2,.02)],'Festung',6)
kaserne = Plot(teile,-1.4,-.4,.84,.1)
kaserne.block(0,0,.42,6.4,.62,.84,'Putz creme')
dach(kaserne,6.4,.62,.84,.26,'Ziegel alt','Putz creme',walm=1.,over=.05)
for j in range(3):
    for i in range(26):
        u = ((i+.5)/26-.5)*6.2
        flach(kaserne,u-.05,u+.05,.09+.26*j,.24+.26*j,-.32,paint.choice(('smoke','cool','cool','honey')))
kirche = Plot(teile,4.1,.2,.84,.24)
kirche.block(0,0,.5,2.9,.86,1.,'Domstein')
dach(kirche,2.9,.86,1.,.5,'Ziegel rot','Domstein',over=.04,verge=.03)
for i in range(7):
    flach(kirche,(i-3)*.38-.05,(i-3)*.38+.05,.55,.86,-.44,'smoke')
haus2 = Plot(teile,-5.9,-.3,.84,.5)
haus2.block(0,0,.26,1.2,.5,.52,'Putz ocker')
dach(haus2,1.2,.5,.52,.3,'Ziegel braun','Putz ocker',over=.04)
z = town.ground(BERG[0],BERG[1]-5.6)-.14
bd.put(teile,'Zitadelle Petersberg',*BERG,z,-.08,haze=.17,flood=.24)
plots.reserve(*BERG,19.4,12.,-.08,fixed=True)
r = Random(12)
for i in range(90):
    a, k = r.uniform(.96*pi,2.04*pi), r.uniform(1.2,1.75)
    x, d = BERG[0]+9.*k*cos(a), BERG[1]+5.4*k*sin(a)
    town.tree(x,d,r.uniform(.28,.46))
for u,v in ((-3.4,1.3),(-2.2,1.6),(.6,1.4),(1.6,.9),(6.2,.4),(-4.8,.8),(2.4,-1.4),(3.2,-1.6)):
    town.tree(BERG[0]+u,BERG[1]+v,.34,z+.84)


# --- The town beyond -----------------------------------------------------------------------------

group('17  •  Türme der Stadt')
türme = (
    ('Allerheiligenkirche',bd.tower(3.8,.62,wall=stein,cap='Schiefer',head='needle',clock=False,share=.62),6.9,.4535,-.4),
    ('Allerheiligenkirche • Schiff',bd.church(2.6,0,wall=stein,trim='sandstone',roof='Ziegel braun',nave=.8),7.6,.4525,.9),
    ('Michaeliskirche',bd.church(5.2,1,wall='Putz creme',trim=stein,roof='Ziegel rot',cap='Schiefer',head='pyramid',clock=False,nave=.66),11.6,.4685,-.7),
    ('Predigerkirche',bd.church(8.2,0,wall=stein,trim='sandstone',roof='Ziegel alt',cap='Schiefer',crossing='turret',nave=.86),-7.3,.4535,-.95),
    ('Predigerkirche • Turm',bd.tower(5.,.78,wall=stein,cap='Schiefer',head='spire',clock=False),-5.3,.4525,-.95),
    ('Neuwerkskirche',bd.church(5.3,1,wall='Putz creme',trim=stein,roof='Ziegel rot',cap='copper',head='onion',nave=.6),-10.1,.4485,-.8),
    ('Wigbertikirche',bd.church(5.2,1,wall='Putz ocker',trim=stein,roof='Ziegel braun',cap='Schiefer',head='helm',nave=.66),-12.7,.4615,-1.),
    ('Barfüßerkirche',bd.church(7.4,0,wall=stein,trim='sandstone',roof='Schiefer',cap='Schiefer',crossing='turret',nave=.62),-15.6,.4555,-.9),
    ('Lorenzkirche',bd.church(5.8,1,wall='Putz weiß',trim=stein,roof='Ziegel rot',cap='Schiefer',head='spire',nave=.6),-18.9,.4625,-.8),
    ('Martinikirche',bd.church(4.6,1,wall='Putz weiß',trim=stein,roof='Ziegel rot',cap='Schiefer',head='helm',nave=.7),9.6,.4445,-.6),
    ('Andreaskirche',bd.church(5.2,1,wall=stein,trim='sandstone',roof='Ziegel rot',cap='Schiefer',head='pyramid',clock=False,nave=.7),18.6,.4665,-.5))
for name,parts,u,top,turn in türme:
    town.put(parts,*town.spot(u,top),turn,name=name,flood=.3)


def lage(x, d):
    """What stands where in the far town."""
    if hypot((x-BERG[0])/14.5,(d-BERG[1])/9.6) < 1.1:
        return 'park'
    return 'old' if d < 62 else 'quarter' if town.rng.random() < .78 else 'park'


town.fill(lage,walls=('f3dfba','e8c79a','efe3cc','d9c7ac','e6b99c','d8d3c4'),roofs=('b0563c','9c4936','bd6a49','8a4d3e','a86a50','75605a'),
          where=lambda x, d: not (-6.2 < x < 9.2 and d < 23.),lamps=5,glow=1.7,lit=.42)


group('18  •  Steigerwald und Thüringer Wald')
bd.air(day='93b5de',evening='a49cc2')
bd.mountains('Thüringer Wald',[(-40,1.5),(-26,1.75),(-21.3,2.15),(-18,1.85),(-14,1.7),(-9,1.75),(-5,1.6),(0,1.55),(3,1.6),(5.6,1.75),(6.9,2.05),(7.7,2.5),
              (8.4,2.62),(9.1,2.5),(9.9,2.05),(11.4,1.6),(14,1.3),(18,1.),(24,.7),(40,.5)],
             d=176.,foot=.431,haze=.46,sky=.12,rugged=.22,treeline=1.,seed=5,detail=.7,cover=('4d6a72','5f7d7c'),soft=True)
gleichen = bd.mountains('Drei Gleichen',[(-40,.2),(-13.4,.25),(-11.3,.6),(-10.5,1.3),(-9.8,.65),(-9.1,.45),(-8.5,.7),(-7.9,1.15),(-7.2,.6),(-6.5,.45),(-6.,.75),(-5.4,1.2),
                         (-4.7,.6),(-3.6,.3),(4,.2),(40,.2)],
                        d=152.,foot=.432,haze=.38,sky=.1,rugged=.12,treeline=1.4,seed=8,detail=.7,cover=('4e6b56','6f8258'))
for name,u,style in (('Wachsenburg',-10.5,'towers'),('Mühlburg',-7.9,'fort'),('Burg Gleichen',-5.4,'fort')):
    bd.put(bd.castle(.72,.86,wall='sandstone',roof='redtile',towers=2,style=style),name,*gleichen.crest(u),.3,haze=.34,paint=True)
bd.hills('Steiger',[(-40,2.9),(-27,2.75),(-21,2.45),(-17.4,2.05),(-15,1.5),(-13.2,.9),(-11.4,.4),(-8,.2),(3,.15),(10,.4),(16,.75),(24,.8),(40,.8)],
         d=132.,foot=.433,haze=.2,detail=.7,seed=3,woods=('2f4d36','56703c'),canopy=.13)


# --- Trees ---------------------------------------------------------------------------------------

group('19  •  Weiden, Linden und Höfe')
crowns = Batch([foliage('Laub '+h,h) for h in
                ('2f4a2c','3f6232','567d3a','74953f','96ad4b','4e7044','7f9f55','a5b563','c1c678','365c3b','5c8340')])
twigs, wood = city_parts(), Random(1212)
linde, weide, kastanie, birke = (0,1,2,3), (5,6,7,8), (0,1,10,3), (10,3,4,7)


def zweig(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def baum(x, d, z, h, spread=1., shade=linde, sprigs=18, n=9, leaf=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        zweig(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def trauerweide(x, d, z, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.05),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(18):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/18)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        zweig(xyz(*c),.13*h,.1*h,weide,8)
    for j in range(96):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        shade = wood.choice(weide)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],shade if i%3 else wood.choice(weide))
            q = e
    span.finish()


def hain():
    global twigs
    if crowns.vs:
        twigs.draw('Crown clusters • branches',0,0,0)
        twigs = city_parts()
        crowns.flush('Crown clusters')['breeze'] = .34


for v,o,h,lean in ((-17.4,1.,3.,.15),(-26.,1.,3.4,.2),(-34.,1.1,3.2,.2),(-41.5,1.,3.6,.25),(-48.5,1.1,3.6,.2)):
    x, d, z = ufer_ost(v,o)
    trauerweide(x,d,z,h,lean)
hain()
def schilf(x, d, z, h):
    span = TreeSpan(x,d,z,crowns,twigs)
    for _ in range(26):
        a, r = wood.uniform(0,2*pi), .34*sqrt(wood.random())
        p = xyz(x+r*cos(a),d+r*sin(a),z)
        lean, w = xyz(cos(a),sin(a),0)*wood.uniform(.02,.2)*h, xyz(-sin(a),cos(a),0)*.016
        q = p+lean*.4+up*h*wood.uniform(.5,.62)
        crowns.face([p,q-w,p+lean+up*h*wood.uniform(.85,1.1),q+w],wood.choice((5,6,7,2,3)))
    span.finish()


for i in range(30):
    v = -6.2-1.42*i+wood.uniform(-.5,.5)
    if not -13.6 < v < -7.:
        x, d, z = ufer_ost(v,wood.uniform(.1,.42))
        schilf(x,d,z,wood.uniform(.5,.85))
hain()
for v,o,h in ((-15.4,6.1,2.7),(-20.2,6.1,2.8),(-23.,5.9,3.2),(-29.6,6.,3.),(-36.4,6.1,3.3),(-39.6,5.9,2.9),(-45.8,5.55,3.1),(-51.,6.,3.4)):
    x, d, z = ufer_ost(v,o)
    baum(x,d,z,h,1.05,kastanie if o > 5.95 else linde,32,14,.78)
    plots.reserve(x,d,1.2,1.2,fixed=True)
for u,v,h in ((-17.8,-9.8,2.4),(-20.8,-11.2,2.7)):
    baum(*ort(u,v),0.,h,1.05,linde,24,12,.85)
for u,v,h in ((-32.4,5.4,2.6),(-28.,5.9,2.7),(-23.6,5.6,2.5),(-32.6,-3.4,2.6),(-32.4,-8.4,2.7)):
    baum(*ort(u,v),.02,h,1.,linde,22,11,.85)
hain()
for v in (-7.,-11.4,-15.6,-19.6,-23.2,-26.6,-29.8,-32.8,-35.8,-38.6,-41.4,-44.,-46.6,-49.,-51.4):
    baum(*ort(*kante(v,1,1.25)),0.,wood.uniform(2.,2.6),.95,linde,28,13,.84)
for x,d,h in ((-1.2,17.4,1.9),(-1.3,20.4,1.8),(6.6,18.6,2.1),(8.2,19.4,2.),(-1.1,13.,2.),(8.8,14.8,2.2)):
    baum(x,d,town.ground(x,d),h,.95,birke if x < 0 else linde,14,8)
hain()
gärten = city_parts()
# Gardens between the last houses and the lawn, behind a hedge.
tiefe = lambda v: 8.6+min(3.4,.3*max(0.,-38.-v))
for i in range(26):
    a, b = -34.-.85*i, -34.85-.85*i
    gärten.face([(*ort(*kante(v,-1,o)),.02) for v,o in ((a,tiefe(a)),(b,tiefe(b)),(b,WIESE),(a,WIESE))],'Rasen')
for v,o,h in ((-37.6,7.5,1.5),(-41.6,7.7,1.7),(-42.8,9.,2.3),(-44.6,8.2,1.4),(-47.4,8.6,2.2),(-49.4,10.4,2.5),(-52.6,8.4,1.8)):
    x, d = ort(*kante(v,-1,o))
    if plots.fits(x,d,1.,1.):
        baum(x,d,0.,h,1.25,birke if h < 1.75 else linde,20,11,.85)
        plots.reserve(x,d,1.2,1.2,fixed=True)
stück = []
for i in range(76):
    v = -34.-.29*i
    x, d = ort(*kante(v,-1,WIESE+.4))
    if i%19 > 1 and i < 75 and plots.fits(x,d,.4,.4):
        stück.append(v)
        continue
    if len(stück) > 3:
        # A clipped hedge as long as nothing stands in its way, with a gate every five metres.
        rings(gärten,[[(*ort(*kante(q,-1,WIESE+.4+s*w)),z) for s,way in ((1,stück),(-1,stück[::-1])) for q in way]
                      for z,w in ((0.,.18),(.4,.18),(.47,.12))],'Hecke')
        for q in stück[1:-1]:
            x, d = ort(*kante(q,-1,WIESE+.4+wood.uniform(-.06,.06)))
            span = TreeSpan(x,d,0.,crowns,twigs)
            zweig(xyz(x,d,.43),.17,.07,linde,5)
            span.finish()
    stück = []
hain()
for i,(ecken,r) in enumerate(höfe):
    mu, mv = (sum(q[j] for q in ecken)/4 for j in (0,1))
    zahl = 0
    for _ in range(26):
        a, c = r.random(), r.random()
        u, v = (ecken[0][j]*(1-a)*(1-c)+ecken[1][j]*a*(1-c)+ecken[2][j]*a*c+ecken[3][j]*(1-a)*c for j in (0,1))
        u, v = mu+.62*(u-mu), mv+.62*(v-mv)
        x, d = ort(u,v)
        if zahl > 2 or not -72 < d < 8 or abs(x) > 29+.12*d or not frei(u,v,.2) or not plots.fits(x,d,1.5,1.5,WINKEL):
            continue
        plots.reserve(x,d,1.7,1.7,WINKEL,fixed=True)
        q = Plot(gärten,*MITTE,0.,WINKEL)
        q.face([(u+1.1*cos(k*pi/5)*r.uniform(.8,1.1),v+1.1*sin(k*pi/5)*r.uniform(.8,1.1),.02) for k in range(10)],'Rasen')
        baum(x,d,0.,r.uniform(2.5,3.6),r.uniform(.9,1.1),r.choice((linde,kastanie,birke)),34,14,.78)
        zahl += 1
    if i%12 == 11:
        hain()
hain()
gärten.draw('Höfe',0,0,0)


# --- People, cafés and lamps ---------------------------------------------------------------------

group('20  •  Leute und Laternen')


def schirm(p, x, d, z, r, m):
    q = Plot(p,x,d,z)
    q.vertical(0,0,0.,.92,.018,'Eiche',n=4)
    lathe(q,0,0,[(.74,r),(.78,r),(.98,.03)],m,8,pi/8)


def tisch(p, x, d, z, a):
    q = Plot(p,x,d,z,a)
    q.vertical(0,0,.24,.26,.13,'Rahmen',n=8)
    q.vertical(0,0,0.,.24,.015,'Eisen',n=4)
    for s in (-1,1):
        q.block(s*.24,0,.13,.12,.12,.02,'Eiche braun')
        q.block(s*.3,0,.2,.02,.12,.16,'Eiche braun')


def sitzbank(p, x, d, z, turn):
    q = Plot(p,x,d,z,turn)
    q.block(0,0,.15,.6,.17,.03,'Eiche braun')
    q.block(0,.1,.27,.6,.03,.13,'Eiche braun')
    for s in (-1,1):
        q.block(s*.24,0,.07,.04,.16,.14,'Eisen')


def laterne(p, x, d, z, h=1.12):
    p.vertical(x,d,z,z+.12,.05,'Eisen',n=6)
    p.vertical(x,d,z+.1,z+h-.16,.022,'Eisen',.016,5)
    lathe(p,x,d,[(z+h-.17,.035),(z+h,.075)],'Leuchte',6)
    lathe(p,x,d,[(z+h,.095),(z+h+.07,.02)],'Eisen',6)


p, r = city_parts(), Random(77)
for u,v in [(-31.+1.75*i,4.4-.4*(i%2)) for i in range(6)]+[(-32.4,-3.2),(-32.2,-1.),(-25.4,-9.2),(-23.6,-9.6),(-27.2,-9.4)]:
    x, d = ort(u,v)
    schirm(p,x,d,.02,.62,r.choice(('Tuch creme','Tuch rot','Tuch creme','Tuch grün')))
    for _ in range(2):
        tisch(p,x+r.uniform(-.55,.55),d+r.uniform(-.5,.5),.02,r.uniform(0,pi))
for x,d in ((3.,14.6),(4.6,15.2),(6.2,15.),(-.6,16.2),(.8,16.8)):
    schirm(p,x,d,-.02,.6,r.choice(('Tuch creme','Tuch rot','Tuch grün')))
for v,o in ((-11.4,4.2),(-18.4,4.1),(-24.6,4.2),(-31.4,4.1),(-37.6,4.2),(-43.6,4.1),(-49.,4.2)):
    x, d, z = ufer_ost(v,o)
    a, b = kante(v-.5,-1,o), kante(v+.5,-1,o)
    sitzbank(p,x,d,z,atan2(b[1]-a[1],b[0]-a[0])+WINKEL+pi)
# The weekly market around the fountain.
for i in range(12):
    u, v, a = (-29.8+1.75*(i%4),(-7.4,-5.4,2.2)[i//4],.04*(-1)**i)
    q = Plot(p,*ort(u,v),.02,WINKEL+a)
    tuch = ('Tuch rot','Tuch creme','Tuch grün','Tuch creme')[(i+i//4)%4]
    q.block(0,0,.2,1.1,.42,.05,'Eiche braun')
    for j in range(9):
        q.block(-.46+.115*j,-.06+.06*(j%2),.26,.1,.13,.08,r.choice(('c8462f','d99a35','6f8f3f','e8d9b0','8b4a6a','e3b23c')))
    for a in (-.52,.52):
        for b in (-.3,.3):
            q.block(a,b,.36,.03,.03,.72,'Eiche braun')
    q.face([(-.62,-.44,.68),(.62,-.44,.68),(.62,.02,.86),(-.62,.02,.86)],tuch)
    q.face([(-.62,.02,.86),(.62,.02,.86),(.62,.42,.7),(-.62,.42,.7)],tuch)
    q.face([(-.62,-.44,.58),(.62,-.44,.58),(.62,-.44,.68),(-.62,-.44,.68)],tuch)
# The fountain.
q = Plot(p,*ort(-26.6,-.4),.02)
lathe(q,0,0,[(0.,1.1),(.12,1.1),(.12,1.)],'Sandstein',12)
lathe(q,0,0,[(.12,.86),(.42,.92),(.46,.92),(.46,.8),(.36,.8)],'Sandstein',12)
lathe(q,0,0,[(.36,.8),(.38,.8)],'cool',12)
lathe(q,0,0,[(.36,.16),(1.1,.1),(1.16,.24),(1.24,.24)],'Sandstein',8)
lathe(q,0,0,[(1.24,.1),(1.5,.12),(1.62,.05),(1.7,.09),(1.82,.03)],'Eiche grau',7)
p.draw('Schirme, Bänke und Brunnen',0,0,0)


def brückenfest():
    """The market ends in a juggler's ring. A small band plays behind him."""
    p = city_parts()
    q = Plot(p,*ort(-21.72,-3.86),.036,WINKEL-.52)
    for i in range(20):
        a,b = pi*i/10,pi*(i+1)/10
        q.face([(t*cos(r),t*sin(r),.005) for r,t in ((a,.06),(a,1.45),(b,1.45),(b,.06))],
               'Tuch rot' if i%2 else 'Tuch creme')
    for j,x in enumerate((-1.92,1.92)):
        q.vertical(x,.93,-.03,2.2,.037,'Eiche braun',n=6)
        lathe(q,x,.93,[(2.21,.02),(2.29,.086),(2.4,.013)],'Gold',7)
    row = festoon(q,(-1.92,.93,2.16),(1.92,.93,2.16),13,sag=.27,cord='Eisen',
                  flags=('Tuch rot','Tuch creme','Laden blau','e4b342'),drop=.29,breeze=-.13)
    for x,d,z in row[::2]:
        lathe(q,x,d,[(z,.035),(z+.053,.052),(z+.089,.017)],'Leuchte',6)
    for j,(x,v,m) in enumerate(((-.28,-.51,'d84936'),(-.94,.44,'42597a'),(.61,.61,'41765f'),(1.04,.19,'ac6637'))):
        g = Plot(q,x,v,.014,.22*(j-2))
        for s in (-1,1):
            g.tube((s*.099,.0,0.),(s*.027,0,.26),.032,'364354',n=5)
            g.tube((s*.067,0,.404),(s*.184,-.1,.59 if not j else .31),.025,m,n=5)
        g.vertical(0,0,.21,.449,.068,m,.089,n=7)
        lathe(g,0,0,[(.43,.036),(.5,.056),(.553,.051)],'d9a378',7)
        lathe(g,0,0,[(.536,.11),(.55,.069),(.62,.043)],'Tuch creme' if j else 'e0ae34',7)
        if j == 1:
            g.vertical(0,-.148,.195,.356,.131,'b64b33',n=9)
            g.vertical(0,-.148,.355,.372,.136,'Tuch creme',n=9)
        elif j:
            g.tube((0,-.049,.49),(.16,-.354,.452),.018,'Gold',.093,n=7)
        else:
            for x,z,m in ((-.24,.77,'facf46'),(-.13,1.055,'478bbc'),(.15,1.18,'d5412e'),(.24,.83,'facf46')):
                lathe(g,x,-.089,[(z-.052,.021),(z,.058),(z+.052,.018)],m,6)
    lamp('Wenigemarkt',xyz(*q.point(.1,-.57,1.53)),72.,.18,'ffd17f')
    p.draw('Krämerbrückenfest • Gaukler',0,0,0)
    watchers = []
    for j in range(14):
        a = -.92*pi+.99*pi*j/13
        r = 1.85+.157*cos(j*4.)
        x,d,_ = q.point(r*cos(a),r*sin(a))
        watchers.append((x,d,.027,1+(j%3 == 0)))
    strollers('Krämerbrückenfest • Publikum',342,watchers,
              ('b64232','3c6682','ddbb68','467064','f8ebda'),.396)


brückenfest()

sommer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
wege = [(*ort(r.uniform(-32.6,-21.6),r.uniform(-9.6,3.2)),.02,r.choice((1,2,2,3))) for _ in range(36)]
wege += [(*ort(r.uniform(-20.,-13.),r.uniform(-9.6,-4.6)),0.,r.choice((1,2,2,3))) for _ in range(8)]
wege += [(*ort(u,r.uniform(-.5,.5)),deck(u),2) for u in (-13.4,-11.,-7.,-2.,4.,9.,13.6)]
def gasse(t, o):
    """A point in Futterstraße, t from 0 at the market to 3 at the lower edge."""
    i = min(2,int(t))
    (a,b), (c,d) = FUTTER[i:i+2]
    n = hypot(c-a,d-b)
    return ort(a+(c-a)*(t-i)+o*(d-b)/n,b+(d-b)*(t-i)-o*(c-a)/n)


wege += [(*gasse(r.uniform(-.1,3.),r.uniform(-.95,.95)),0.,r.choice((1,2,2,3))) for _ in range(26)]
for _ in range(24):
    v, o = r.uniform(-50.,-5.), r.choice((r.uniform(4.5,5.2),r.uniform(2.6,4.2)))
    wege.append((*ufer_ost(v,o),r.choice((1,2,2,3))))
wege += [(*ort(*kante(r.uniform(-52.,-5.),1,r.uniform(.6,2.5))),0.,r.choice((1,2,2,3))) for _ in range(34)]
wege += [(*ort(r.uniform(13.,18.),r.uniform(-4.,1.)),0.,2) for _ in range(6)]
wege += [(x,d,town.ground(x,d)+.02,r.choice((1,2,2,3))) for x,d in ((r.uniform(-1.4,8.),r.uniform(12.6,23.)) for _ in range(26))]
wege += [(x,d,town.ground(x,d)+.05,2) for x,d in ((3.55+r.uniform(-.5,.5),r.uniform(26.,54.)) for _ in range(12))]
strollers('Erfurter',9,wege,sommer,.42)

def sitzend(p, x, d, z, a, hemd):
    """Someone on the grass, legs stretched out."""
    q = Plot(p,x,d,z,a,.42)
    q.vertical(0,0,.02,.42,.13,hemd,.11,6)
    q.vertical(0,0,.42,.64,.05,'ebad87',.085,6)
    q.vertical(0,.01,.58,.7,.09,r.choice(('49342a','322a23','c9a279')),.06,6)
    for s in (-1,1):
        q.tube((s*.07,-.05,.08),(s*.1,-.5,.07),.06,r.choice(('293445','4a595f','d8cfc0')),n=5)


p = city_parts()
for i in range(17):
    v, o = -6.4-2.5*i+r.uniform(-.7,.7), r.uniform(1.6,3.7)
    x, d, z = ufer_ost(v,o)
    a = r.uniform(0,2*pi)
    if i%2:
        q = Plot(p,x,d,z+.035,a)
        q.face([(-.42,-.32,0.),(.42,-.32,0.),(.42,.32,0.),(-.42,.32,0.)],r.choice(('Tuch rot','Tuch creme','Laden blau','Tuch grün')))
    for j in range(r.choice((2,2,3))):
        b = a+2.1*j
        sitzend(p,x+.26*cos(b),d+.26*sin(b),z+.03,b-pi/2+r.uniform(-.5,.5),r.choice(sommer))
p.draw('Auf der Wiese',0,0,0)

p = city_parts()
licht = []
for u,v,k in ((-33.4,6.4,1.4),(-28.6,-8.4,1.4),(-21.8,5.8,1.4),(-24.,1.6,1.),(-33.4,-1.6,1.2),(-21.4,-6.6,1.2),(-14.4,-6.,1.)):
    licht.append((*ort(u,v),0.,k))
for v in (-7.6,-16.,-22.6,-28.8,-35.,-40.6,-46.4):
    licht.append((*ufer_ost(v,4.3),1.))
for v in (-5.4,-13.4,-20.4,-26.6,-32.,-36.8,-41.4,-45.6,-49.6):
    licht.append((*ort(*kante(v,1,.75)),0.,1.2))
for i in range(8):
    licht.append((*gasse(.12+.36*i,.98 if i%2 else -.98),0.,1.4))
for x,d in ((-1.4,10.4),(-1.6,18.8),(2.4,13.4),(7.,12.6),(5.4,21.4),(.4,21.8)):
    licht.append((x,d,town.ground(x,d),1.3))
gassen = 0
for ecken,r in höfe:
    for q in ecken[1:3]:
        x, d = ort(q[0]+.7,q[1]+.7)
        if gassen < 17 and -70 < d < 7 and abs(x) < 26 and frei(*q,-.4) and plots.fits(x,d,.4,.4):
            plots.reserve(x,d,3.,3.,fixed=True)
            licht.append((x,d,0.,1.3))
            gassen += 1
for x,d,z,k in licht:
    laterne(p,x,d,z)
    lamp('Laterne',xyz(x,d,z+1.02),34.*k,.1,'ffc47c').visible_glossy = False
p.draw('Laternen',0,0,0)
for u in (-10.5,-3.,4.5,12.):
    lamp('Gasse',xyz(*ort(u,0.),deck(u)+1.5),46.,.1,'ffbe72')
lamp('Tor',xyz(*ort(-17.,0.),1.7),34.,.12,'ffc27a')
for u,v,z,ziel,watt in ((-18.4,-7.4,1.6,(-15.8,-3.8,5.6),110.),(-26.4,-2.6,2.6,(-19.6,-.2,3.6),130.)):
    lamp('Ägidienkirche • Strahler',xyz(*ort(u,v),z),watt,.5,'ffd9a8',xyz(*ort(*ziel[:2]),ziel[2])).visible_glossy = False

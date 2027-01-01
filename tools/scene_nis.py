"""Niš. The Ottoman fortress on the Nišava, the city across the bridge and Suva Planina behind it.

The camera hangs over the north-western bastion and looks south-south-east (bearing 160 degrees), so west is
on the right. The Stambol Gate turns its inner side to us and opens to the river, the Belgrade Gate faces the
evening sun. Čegar lies north-east, behind the camera. Suva Planina (bearing 125), the cathedral and the
stadium at Čair are pulled in towards the middle.
"""
from math import atan2, cos, exp, floor, hypot, log, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, mira = 17., 234., 4.
nagib = radians(pitch)
aim_camera(xyz(0.,-distance*cos(nagib),mira+distance*sin(nagib)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,mira))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage

plots, oko = Plots(), bd.Lens()

for name,tone,shade,scale in (
        ('Tešanik','d3c2a2','a08d6e',(1.5,1.7,1.9)), ('Tešanik svetli','eadcbf','c5b391',(2.6,2.8,3.1)),
        ('Tešanik tamni','b5a283','83715a',(1.7,1.9,2.2)), ('Kamen beli','f3ebda','d3c6ae',(2.6,2.8,3.1)),
        ('Granit','a89e95','7f756d',(2.6,2.8,3.1)), ('Beton','d8d3c8','b4ada0',(1.6,1.8,2.4)),
        ('Beton beli','efeae0','d0c8ba',(1.6,1.8,2.4)), ('Ploče','cbbca6','a4937c',(1.2,1.3,2.)),
        ('Staza','dcc9a6','baa37e',(1.1,1.3,2.)), ('Asfalt','7b7573','625c5b',(1.1,1.3,2.)),
        ('Trava','809b48','53762f',(.62,.74,1.6)), ('Trava bedem','92a753','647f38',(.9,1.1,1.8)),
        ('Malter žuti','f1c869','d29d47',(2.4,2.6,2.9)), ('Malter krem','f4e4c2','d8c197',(2.4,2.6,2.9)),
        ('Malter beli','f7efe0','dccfb8',(2.4,2.6,2.9)), ('Malter roza','e3a68f','c07d68',(2.4,2.6,2.9)),
        ('Malter oker','dfa45f','b77c41',(2.4,2.6,2.9)), ('Malter plavi','b6c8cd','8a9fa8',(2.4,2.6,2.9))):
    surface(name,tone,.78,texture=(shade,scale,.014))
for name,course in (('Tešanik',.17), ('Tešanik svetli',.15), ('Tešanik tamni',.17)):
    city_bond(material(name),True,course=course)
city_bond(surface('Opeka tanka','bb6b4a',.74,texture=('8a4a34',(2.,2.3,2.6),.012)),course=.05)
for name,tone,shade in (('Ćeramida','bf6340','8c402b'), ('Ćeramida stara','a96c54','74463a'), ('Crep','cb7a51','9c5236'),
                        ('Crep tamni','97503c','66332a')):
    city_bond(surface(name,tone,.76,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
surface('Olovo','929da8',.42,.42,('68727e',(3.,3.,1.6),.01))
surface('Bronza','6d5a44',.42,.5,('40352a',(3.,3.,2.),.012))
surface('Drvo','7a5033',.62,texture=('4f321f',(4.,4.,.6),.012))
surface('Gvožđe','35403f',.45,.35)
surface('Čelik','8fa3a8',.4,.4)
surface('Platno','fbf2de',.72)
surface('Beli LED','fff4e2',.3,glow=5.)
surface('Topla lampa','ffe2ac',.3,glow=5.)
surface('Svetlo keja','c9ac7c',.7,glow=.35)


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


def glatko(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def meko(t, w):
    """A ramp that starts at zero with a bend of width w."""
    return t if t > 30*w else w*log(1+exp(t/w))


def sever(x):
    """Upper edge of the northern quay. The Nišava flows to the right, along the fortress."""
    return 7.66-.1*x-.225*meko(x+6.,2.)


def jug(x):
    """Upper edge of the quay on the side of the city."""
    return sever(x)+13.2


def pomak(line, e):
    """The line moved e metres to its right, with mitred corners."""
    out = []
    for i,(x,d) in enumerate(line):
        ns = []
        for (a,b),(c,f) in zip(line[max(0,i-1):i+1],line[max(0,i-1)+1:i+2]):
            k = hypot(c-a,f-b)
            ns.append(((f-b)/k,(a-c)/k))
        u, v = (sum(n[j] for n in ns)/len(ns) for j in (0,1))
        s = max(.3,u*u+v*v)
        out.append((x+u/s*e,d+v/s*e))
    return out


def traka(p, xs, lo, hi, z, m, sub=1):
    for a,b in zip(xs,xs[1:]):
        for k in range(sub):
            p.face([(x,lo(x)+(hi(x)-lo(x))*t/sub,z) for x,t in ((a,k),(b,k),(b,k+1),(a,k+1))],m)


def krivulja(points, n=7):
    """A smooth line through the points."""
    q = [points[0],*points,points[-1]]
    out = []
    for i in range(len(points)-1):
        a, b, c, e = q[i:i+4]
        out += [tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-e[j])*t*t+(3*b[j]-a[j]-3*c[j]+e[j])*t**3) for j in (0,1))
                for t in (k/n for k in range(n))]
    return out+[points[-1]]


# --- The plan of the fortress. Its lines run clockwise, with the town outside on the left. ---
okret = -radians(18.)
ex, ed = cos(okret), sin(okret)
G = -4.9,.6                                      # Stambol Gate


def uz(x, d, s, o=0., t=(ex,ed)):
    """s metres along a wall from (x, d) and o metres outwards."""
    return x+s*t[0]-o*t[1], d+s*t[1]+o*t[0]


zapad, sever_zid = (-.52,-.854), (-.94,.341)     # the ways of the western and the northern wall
okret_z = atan2(.854,.52)                        # and the turn of a front in the western one
lice = uz(*G,0.,1.4)
JZ = uz(*lice,14.4)                              # south-western corner
SZ = uz(*JZ,28.,0.,zapad)                        # north-western corner
JI = uz(*lice,-11.)                              # south-eastern bastion
istok = .995,-.1
BG = uz(*JZ,20.6,0.,zapad)                       # Belgrade Gate
VG = uz(*SZ,8.4,0.,sever_zid)                    # Vidin Gate


def bastion(corner, t1, t2, shoulder, flank, reach):
    s1, s2 = uz(*corner,-shoulder,0.,t1), uz(*corner,shoulder,0.,t2)
    u, v = -t1[1]-t2[1], t1[0]+t2[0]
    k = hypot(u,v)
    return [s1,(s1[0]-t1[1]*flank,s1[1]+t1[0]*flank),(corner[0]+u/k*reach,corner[1]+v/k*reach),
            (s2[0]-t2[1]*flank,s2[1]+t2[0]*flank),s2]


B_JI = bastion(JI,istok,(ex,ed),3.6,1.5,2.7)
B_JZ = bastion(JZ,(ex,ed),zapad,4.6,2.3,6.4)
B_SZ = bastion(SZ,zapad,sever_zid,4.6,2.3,6.4)
zidovi = ([uz(*JI,-28.,0.,istok),*B_JI,uz(*lice,-3.5)],
          [uz(*lice,3.5),*B_JZ,uz(*BG,-1.6,0.,zapad)],
          [uz(*BG,1.6,0.,zapad),*B_SZ,uz(*VG,-1.4,0.,sever_zid)],
          [uz(*VG,1.4,0.,sever_zid),uz(*SZ,34.,0.,sever_zid)])
kurtine = ([uz(*JI,-28.,0.,istok),JI,uz(*lice,-3.5)],
           [uz(*lice,3.5),JZ,uz(*BG,-1.6,0.,zapad)],
           [uz(*BG,1.6,0.,zapad),SZ,uz(*VG,-1.4,0.,sever_zid)],
           [uz(*VG,1.4,0.,sever_zid),uz(*SZ,34.,0.,sever_zid)])
obris = [q for line in zidovi for q in line]


def van(x, d):
    """Distance to the outer face of the walls, positive outside."""
    best, inside = 1e9, False
    ring = [*obris,(-60.,obris[-1][1]),(-60.,obris[0][1])]
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        if a > -59. and c > -59.:
            u, v = c-a, e-b
            t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
            best = min(best,hypot(x-a-t*u,d-b-t*v))
        if (b > d) != (e > d) and x < a+(d-b)/(e-b)*(c-a):
            inside = not inside
    return -best if inside else best


# Đuke Dinića runs round the fortress outside the park.
ulica = krivulja([(40.,-8.6),(31.,-9.2),(24.,-9.8),(18.6,-13.4),uz(*JZ,13.,12.6,zapad),uz(*JZ,24.,12.8,zapad),(1.9,-40.),(-3.4,-43.6),(-10.,-42.6),
                  uz(*SZ,16.,14.,sever_zid),uz(*SZ,30.,14.,sever_zid),uz(*SZ,42.,14.,sever_zid)],6)


def iza_ulice(x, d):
    """Distance beyond the middle of the street, negative on the side of the fortress."""
    best, inside = 1e9, False
    ring = [*ulica,(-80.,60.),(80.,60.)]
    for i,((a,b),(c,e)) in enumerate(zip(ring,ring[1:]+ring[:1])):
        if i < len(ulica)-1:
            u, v = c-a, e-b
            t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
            best = min(best,hypot(x-a-t*u,d-b-t*v))
        if (b > d) != (e > d) and x < a+(d-b)/(e-b)*(c-a):
            inside = not inside
    return -best if inside else best


def visina(x, d):
    """The southern wall is a little lower, so that the river shows above it."""
    return .84+.16*glatko((-d-1.)/4.)


def teren(x, d):
    """Lawns inside the walls, the dry moat in the north and west, and the level town outside."""
    if d > 4.:
        return 0.
    e = van(x,d)
    deep = .95*glatko((-d-3.2)/4.)
    if e < 0.:
        return -deep*glatko((e+1.1)/.6)
    return -deep*(1.-glatko((e-4.)/2.2))-(.14*glatko((iza_ulice(x,d)+2.2)/1.) if e > 7. else 0.)


# ---------------------------------------------------------------------------------------------
group('09  •  Nišava')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .024
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .11
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('35604f'), color('86ab84')
voda, setnja = -1.38, -.9


def talas(i, j):
    x = -66.+i*.34
    lo, hi = sever(x)+2.2, jug(x)-1.5
    d = lo+(hi-lo)*j/30
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,voda+.012*cos(1.9*x-.7*d+t)+.006*sin(4.1*x+1.3*d+.6*t)+.004*sin(2.3*x-6.2*d))


grid_mesh('Nišava',388,30,talas,'Fjord')

group('10  •  Kej')
obala = [-66.+.8*i for i in range(166)]
p = city_parts()
for a,b in zip(obala,obala[1:]):
    p.face([(a,sever(a)+1.,setnja+.02),(b,sever(b)+1.,setnja+.02),(b,sever(b),0.),(a,sever(a),0.)][::-1],'Trava bedem')
p.draw('Canal bank',0,0,0)
p = city_parts()
traka(p,obala,lambda x: sever(x)+.95,lambda x: sever(x)+2.3,setnja,'Ploče')
traka(p,obala,lambda x: jug(x)-1.6,lambda x: jug(x)+.02,setnja,'Ploče')
for a,b in zip(obala,obala[1:]):
    p.face([(a,jug(a)-1.6,voda-.5),(b,jug(b)-1.6,voda-.5),(b,jug(b)-1.6,setnja),(a,jug(a)-1.6,setnja)],'Granit')
    p.face([(a,jug(a),setnja),(b,jug(b),setnja),(b,jug(b),-.5),(a,jug(a),-.5)],'Tešanik svetli')
    for o,z in ((.1,-.47),(1.06,.05)):
        for (u,l),(v,h) in (((-.12,-.05),(-.12,.05)),((-.12,.05),(.12,.05)),((.12,.05),(.12,-.05))):
            p.face([(a,jug(a)+o+u,z+l),(b,jug(b)+o+u,z+l),(b,jug(b)+o+v,z+h),(a,jug(a)+o+v,z+h)],'Kamen beli')
stube = -22.4,-13.4,13.6,21.
for x in stube:
    t = atan2(jug(x+.5)-jug(x-.5),1.)
    q = Plot(p,x,jug(x),0.,t)
    for i in range(9):
        z = setnja+.1*(i+1)
        q.block(0,-.12+.14*i,(z+setnja)/2-.05,1.7,.15,z-setnja+.1,'Ploče' if i%2 else 'Granit')
    for k in (-1,1):
        q.block(k*.91,.46,-.45,.12,1.36,.96,'Tešanik svetli')
p.draw('Kej • zidovi',0,0,0)
p = city_parts()
for a,b in zip(obala,obala[1:]):
    p.face([(a,jug(a)+.02,-.5),(b,jug(b)+.02,-.5),(b,jug(b)+1.,0.),(a,jug(a)+1.,0.)],'Trava bedem')
p.draw('Canal bank',0,0,0)

town = bd.City('Centar',1878,near=21.,far=104.,top=.412,level=0.,turn=.3,shrink=.4,cell=(8.6,6.8),storey=.56,
               pitch=.4,street=.54,haze=(.04,.46),paint=64.,start=10.)
tlo = town.base

# The blocks end at the edge of the quay, as if the kit had drawn the river.
osa = []
for i in range(30):
    x = -72.+5.*i
    osa.append((x,jug(x)+1.-15.*hypot(1.,jug(x+.5)-jug(x-.5))))
town.rivers.append((osa,30.,.45,False))
town._river = lambda *a: None
for i in range(48):
    town.reserve(-58.+2.5*i,jug(-58.+2.5*i)+2.7,2.8,2.8)
p, q = city_parts(), city_parts()
for a,b in zip(obala,obala[1:]):
    for part,lo,hi,z,m in ((p,.98,1.5,-.02,'Ploče'),(q,2.1,3.7,.05,'Asfalt')):
        part.face([(x,jug(x)+o,tlo(jug(x)+o)+z) for x,o in ((a,lo),(b,lo),(b,hi),(a,hi))],m)
p.draw('Road bed',0,0,0)
q.draw('Ulica na keju',0,0,0)


# ---------------------------------------------------------------------------------------------
group('11  •  Tvrđava')


def lawn(i, j):
    x = -44.+.62*i
    d = -76.+(sever(x)+76.)*j/136
    return xyz(x,d,teren(x,d))


grid_mesh('Continuous park',142,136,lawn,'Trava')


def bedem(p, line):
    """The scarp with its cordon and parapet."""
    form = ((-.24,-1.6,'Tešanik'), (-.03,.72,'Tešanik svetli'), (-.11,.74,'Tešanik svetli'), (-.11,.85,'Tešanik svetli'),
            (-.01,.88,'Tešanik'), (-.01,1.2,'Tešanik svetli'), (.5,1.28,'Tešanik'), (.5,.66,None))
    rows = [[(x,d,z*visina(x,d) if z > 0 else z) for x,d in pomak(line,e)] for e,z,_ in form]
    for lo,hi,(_,_,m) in zip(rows,rows[1:],form):
        for i in range(len(line)-1):
            p.face([lo[i+1],lo[i],hi[i],hi[i+1]],m)
    p.face([r[0] for r in rows],'Tešanik')
    p.face([r[-1] for r in rows[::-1]],'Tešanik')
    for (a,b),(c,e) in zip(line,line[1:]):
        L, t = hypot(c-a,e-b), atan2(e-b,c-a)
        n = floor((L-.5)/1.3)
        for j in range(n):
            s = (j+.5)*L/n
            x, d = a+(c-a)*s/L, b+(e-b)*s/L
            if abs(x) > 34.:
                continue
            q = Plot(p,x,d,1.2*visina(x,d),t)
            frieze(q,0,-.24,[(-.02,.84,.44),(.27,.84,.44),(.36,.7,.24)],'Tešanik')


def nasip(p, g, line):
    """The wall walk and the grass slope behind the parapet."""
    def ring(e, z):
        return [(x,d,z*visina(x,d)) for x,d in pomak(line,e)]
    a, b, c = ring(.48,.66), ring(1.35,.66), ring(2.6,-.03)
    for i in range(len(line)-1):
        p.face([a[i+1],a[i],b[i],b[i+1]],'Staza')
        g.face([b[i+1],b[i],c[i],c[i+1]],'Trava bedem')
    for i,s in ((0,1),(-1,-1)):
        g.face([a[i],(*a[i][:2],-.1),(*c[i][:2],-.1),b[i]][::s],'Trava bedem')


p, g = city_parts(), city_parts()
for line in zidovi:
    bedem(p,line)
for line in kurtine:
    nasip(p,g,line)
for points,corner,t1,t2 in ((B_JI,JI,istok,(ex,ed)),(B_JZ,JZ,(ex,ed),zapad),(B_SZ,SZ,zapad,sever_zid)):
    c = pomak([uz(*corner,-9.,0.,t1),corner,uz(*corner,9.,0.,t2)],.5)[1]
    floor_line = [uz(*points[0],0.,-.5,t1),*pomak(points,.45),uz(*points[4],0.,-.5,t2)]
    a, b, m, e, h, i, k = [(x,d,.655*visina(x,d)) for x,d in floor_line]
    c = *c,.655*visina(*c)
    g.face([c,k,i,h,e],'Trava bedem')
    g.face([c,e,m,b,a],'Trava bedem')
    # The gun ramp of the bastion.
    q = krivulja([c[:2],((c[0]+e[0])/2,(c[1]+e[1])/2),(c[0]+.8*(e[0]-c[0]),c[1]+.8*(e[1]-c[1]))],4)
    for (x,d),(u,v) in zip(q,q[1:]):
        n = hypot(u-x,v-d)
        o = .4*(d-v)/n,.4*(u-x)/n
        p.face([(x-o[0],d-o[1],.675*visina(x,d)),(u-o[0],v-o[1],.675*visina(u,v)),(u+o[0],v+o[1],.675*visina(u,v)),(x+o[0],d+o[1],.675*visina(x,d))],'Staza')
p.draw('Bedemi',0,0,0)
g.draw('Sloping meadow',0,0,0)


def lukovi(b, v, u0, u1, z0, z1, doors, m, trim, inner, depth, n=8):
    """A wall panel that faces -v, with round-headed openings (middle, width, crown) and a pane at the back of each."""
    at = u0
    for c,w,top in sorted(doors)+[(u1,0.,0.)]:
        b.face([(at,v,z0),(c-w/2,v,z0),(c-w/2,v,z1),(at,v,z1)],m)
        at = c+w/2
        if not w:
            break
        z = top-w/2
        curve = [(c-w/2*cos(i*pi/n),z+w/2*sin(i*pi/n)) for i in range(n+1)]
        for (a,e),(f,h) in zip(curve,curve[1:]):
            b.face([(a,v,e),(f,v,h),(f,v,z1),(a,v,z1)],m)
            b.face([(a,v,e),(a,v+depth,e),(f,v+depth,h),(f,v,h)],trim)
        for s in (-1,1):
            q = [(c+s*w/2,v,z0),(c+s*w/2,v+depth,z0),(c+s*w/2,v+depth,z),(c+s*w/2,v,z)]
            b.face(q[::-s],trim)
        arch(b,c,v+depth,z0,w,top-z0,w/2,inner,n)


def merloni(q, z, w, l, step=.62, h=.44, m='Tešanik'):
    """A toothed parapet round a terrace of w x l metres."""
    for a,b,L in ((0.,l/2,w),(pi,l/2,w),(pi/2,w/2,l),(-pi/2,w/2,l)):
        s = Plot(q,0.,0.,z,a)
        s.block(0,-b+.17,.14,L if a in (0.,pi) else L-.66,.34,.28,m)
        n = max(2,round(L/step))
        for i in range(n):
            u = ((i+.5)/n-.5)*(L-.02)
            frieze(s,u,-b+.17,[(.26,.4,.33),(.28+h*.62,.4,.33),(.28+h,.06,.1)],m)


def stambol(p):
    """The gate from inside: a deep vault to the river between the arches of the guard rooms."""
    q = Plot(p,*G,0.,okret)
    W, L, H = 7.4, 4.4, 3.7
    q.block(0,.43,H/2-.3,W,L-.86,H+.6,'Tešanik')
    f = -L/2
    lukovi(q,f,-W/2,-1.6,0.,H,[(-2.65,1.15,1.85)],'Tešanik','Tešanik tamni','honey',.8)
    lukovi(q,f,1.6,W/2,0.,H,[(2.65,1.15,1.85)],'Tešanik','Tešanik tamni','honey',.8)
    for s in (-1,1):
        x = s*W/2
        q.face([(x,f,0.),(x,f+.86,0.),(x,f+.86,H),(x,f,H)][::s],'Tešanik')
        archivolt(q,s*2.65,f-.05,1.85-.575,.575,.575,.14,.07,'Tešanik svetli',10)
        q.block(s*2.65,f+.06,2.75,.34,.16,.5,'reveal')
        q.block(s*2.65,f-.02,2.47,.5,.1,.07,'Tešanik svetli')
    # The bay of the vault stands forward.
    lukovi(q,f-.45,-1.62,1.62,0.,H+.25,[(0.,1.9,2.75)],'Tešanik','Tešanik tamni','reveal',1.2,12)
    for s in (-1,1):
        x = s*1.62
        q.face([(x,f-.45,0.),(x,f,0.),(x,f,H+.25),(x,f-.45,H+.25)][::s],'Tešanik')
    archivolt(q,0.,f-.52,2.75-.95,.95,.95,.2,.09,'Tešanik svetli',14)
    for s in (-1,1):
        q.block(s*1.05,f-.49,.9,.2,.09,1.8,'Tešanik svetli')
        q.block(s*1.44,f-.49,1.72,.16,.09,3.44,'Tešanik svetli')
    q.block(0,f-.49,3.36,3.04,.09,.18,'Tešanik svetli')
    # Through the vault shines the light of the quay. The oak leaves of the door stand open.
    arch(q,.12,f+.74,0.,.82,1.42,.41,'Svetlo keja',10)
    archivolt(q,.12,f+.68,1.01,.41,.41,.12,.05,'Tešanik tamni',10)
    for s in (-1,1):
        q.block(.12+s*.47,f+.71,.5,.12,.05,1.02,'Tešanik tamni')
    q.block(0,f-.1,.012,1.88,1.62,.03,'Staza')
    for s in (-1,1):
        r = Plot(q,s*.92,f-.3,0.,s*.32)
        r.block(-s*.04,.36,.98,.07,.74,1.94,'Drvo')
        for z in (.4,1.,1.6):
            r.block(-s*.085,.36,z,.03,.72,.07,'Gvožđe')
        q.block(s*2.65,f+.77,.24,1.12,.05,.48,'Drvo')
        for u in (-.36,0.,.36):
            q.block(s*2.65+u,f+.77,.8,.05,.05,1.5,'Drvo')
        q.block(s*2.65,f+.77,1.27,1.12,.05,.06,'Drvo')
    q.vertical(0,f+.1,2.2,2.72,.012,'Gvožđe',n=4)
    lathe(q,0,f+.1,[(1.94,.03),(1.98,.09),(2.18,.12),(2.22,.04)],'Topla lampa',6)
    # Cornice, terrace and teeth.
    q.block(0,0,H-.16,W+.18,L+.18,.16,'Tešanik svetli')
    q.block(0,f-.24,H+.12,3.4,.5,.16,'Tešanik svetli')
    q.block(0,0,H+.02,W-.1,L-.1,.1,'Staza')
    merloni(q,H+.04,W,L)
    t = Plot(q,0.,f-.24,H+.18,0.)
    for u in (-1.24,-.62,0.,.62,1.24):
        frieze(t,u,0.,[(0.,.44,.36),(.42,.44,.36),(.62,.06,.1)],'Tešanik')
    # Stairs climb from the wall walk to the terrace, behind them the wall steps up with its teeth.
    n, lo = 17, .555
    for s in (-1,1):
        for i in range(n):
            z = H-.02-(i+.5)*(H-lo)/n
            q.block(s*(W/2+(i+.5)*.215),-.2,z/2-.1,.216,1.25,z+.2,'Tešanik' if i%2 else 'Tešanik svetli')
            if i%2 == 0:
                q.block(s*(W/2+(i+1)*.215),-.88,z/2+.02,.43,.14,z+.46,'Tešanik')
        for i,z in enumerate((3.05,2.45,1.85,1.35)):
            u = s*(W/2+.46+.92*i)
            q.block(u,1.08,z/2-.4,.92,.62,z+.8,'Tešanik')
            frieze(q,u,1.2,[(z,.62,.34),(z+.3,.62,.34),(z+.44,.5,.1)],'Tešanik')
    q.vertical(0,.3,H,H+3.,.035,'Kamen beli',.022,n=6)
    return q


p = city_parts()
kapija = stambol(p)
p.draw('Stambol kapija',0,0,0,edge=.012)
x, d, z = kapija.point(0,.3,6.62)
tricolour('Zastava Srbije',x,d,z,1.25,('c6363c','0c4076','f6f3ee'),-.12)


def spoljna(p, at, turn, scale=1.):
    """One of the outer gates and its bridge over the moat."""
    q = Plot(p,*at,0.,turn,scale)
    W, L, H = 3.5, 2.3, 2.35
    q.block(0,.33,H/2-.8,W,L-.66,H+1.6,'Tešanik')
    f = -L/2
    lukovi(q,f,-W/2,W/2,0.,H,[(0.,1.25,1.72)],'Tešanik','Tešanik tamni','reveal',.6,10)
    q.block(0,f+.33,-.8,W,.66,1.6,'Tešanik')
    for s in (-1,1):
        x = s*W/2
        q.face([(x,f,0.),(x,f+.66,0.),(x,f+.66,H),(x,f,H)][::s],'Tešanik')
        q.block(s*1.49,f-.05,H/2,.5,.14,H,'Tešanik svetli')
        q.block(s*.76,f-.04,.55,.16,.1,1.1,'Tešanik svetli')
    archivolt(q,0.,f-.07,1.72-.625,.625,.625,.17,.09,'Tešanik svetli',12)
    q.block(0,f-.04,2.08,1.1,.08,.26,'Kamen beli')
    for s in (-1,1):
        r = Plot(q,s*.6,f+.1,0.,s*.3)
        r.block(-s*.03,.24,.6,.06,.48,1.2,'Drvo')
    arch(q,0.,f+.58,0.,.7,1.2,.35,'Svetlo keja',8)
    lamp('Kapija • ulaz',xyz(*q.point(.15,f-.146,1.224)),16.,.211,'ffba71')
    lamp('Kapija • luk',xyz(*q.point(-.496,f-1.593,1.637)),24.,.382,'ffdcad')
    q.block(0,0,H-.06,W+.16,L+.16,.14,'Tešanik svetli')
    merloni(q,H,W,L,.56,.34)
    # Two low arches carry the way over the moat.
    for i in range(2):
        v = f-1.35-i*2.5
        q.block(0,v,-.115,1.88,2.5,.17,'Tešanik')
        for s in (-1,1):
            r = Plot(q,s*.95,v,0.,s*pi/2)
            lukovi(r,0.,-1.25,1.25,-1.2,-.2,[(0.,1.5,-.3)],'Tešanik','Tešanik tamni','reveal',.5)
            archivolt(r,0.,-.017,-1.05,.75,.75,.087,.035,'Tešanik svetli',10)
            r.block(0,-.013,-.19,2.5,.094,.083,'Tešanik tamni')
            r.block(0,.08,.145,2.5,.17,.35,'Tešanik svetli')
            r.block(0,.08,.34,2.5,.219,.056,'Kamen beli')
    # The low arches end partway up the bank. Seat the road against
    # the hillside beyond, carrying the parapets over the abutment.
    q.block(0,-6.637,-.55,1.84,.774,1.04,'Tešanik')
    q.block(0,-1.2,-.116,1.88,.1,.172,'Tešanik')
    for s in (-1,1):
        q.block(.855*s,-6.574,.12,.181,.683,.284,'Tešanik')
        q.block(.855*s,-6.574,.286,.218,.681,.057,'Tešanik svetli')
        for y in (-3.75,-6.241):
            q.block(.897*s,y,.13,.287,.33,.632,'Tešanik')
            q.block(.897*s,y,.46,.322,.366,.078,'Kamen beli')
            lathe(q,.897*s,y,[(.49,.092),(.54,.077),(.691,.04)],'Gvožđe',6)
            lathe(q,.897*s,y,[(.686,.06),(.867,.089)],'Topla lampa',4,pi/4)
            lathe(q,.897*s,y,[(.86,.119),(.945,.011)],'Gvožđe',4,pi/4)
            lamp('Most • fenjer',xyz(*q.point(.897*s,y,.762)),5.8,.118,'ffcb93')
    return q


p = city_parts()
kapija_b = spoljna(p,uz(*BG,0.,-.55,zapad),okret_z)
p.draw('Beogradska kapija',0,0,0)
p = city_parts()
kapija_v = spoljna(p,uz(*VG,0.,-.5,sever_zid),atan2(-.341,.94),.88)
p.draw('Vidinska kapija',0,0,0)


group('12  •  Bali-begova džamija')
DZ = 1.15,-9.1
SCENA = -17.4,-6.2,.35
okret_dz = radians(23.)


def prozor(q, u, v, z, w, h, glass='honey', luk=False):
    """A window in a stone frame on a wall that faces -v."""
    q.block(u,v-.02,z+h/2,w+.12,.06,h+.12,'Kamen beli')
    if luk:
        arch(q,u,v-.055,z,w,h,w/2,glass,6)
    else:
        q.face([(u-w/2,v-.055,z),(u+w/2,v-.055,z),(u+w/2,v-.055,z+h),(u-w/2,v-.055,z+h)],glass)


def kupola(q, x, y, z, r, m='Olovo', rise=.92, sides=20, alem=.3):
    lathe(q,x,y,[(z-.08,1.05*r),(z,1.05*r),(z+.01,r)]+[(z+rise*r*sin(a),r*cos(a)) for a in (.2,.42,.64,.86,1.08,1.3)]+[(z+rise*r,.03)],m,sides)
    if alem:
        lathe(q,x,y,[(z+rise*r-.02,.05),(z+rise*r+.3*alem,.02),(z+rise*r+.42*alem,.07),(z+rise*r+.56*alem,.02),
                     (z+rise*r+.68*alem,.045),(z+rise*r+.8*alem,.01),(z+rise*r+1.25*alem,.006)],'Zlatni alem',6)


surface('Zlatni alem','e3b04c',.3,.7)


def dzamija(p):
    q = Plot(p,*DZ,0.,okret_dz)
    a, h = 2.9, 2.36
    q.block(0,-.5,.05,a+.5,a+1.6,.1,'Kamen beli')
    z = .1
    for i in range(7):
        q.block(0,0,z+.125,a,a,.25,'Tešanik svetli')
        q.block(0,0,z+.286,a+.02,a+.02,.072,'Opeka tanka')
        z += .322
    for i,o in enumerate((.06,.13,.2)):
        q.block(0,0,z+.035+.07*i,a+o,a+o,.07,'Opeka tanka' if i%2 else 'Tešanik svetli')
    z += .21
    frieze(q,0,0,[(z,a+.22,a+.22),(z+.2,2.5,2.5)],'Olovo')
    lathe(q,0,0,[(z+.02,1.36),(z+.44,1.36),(z+.44,1.45),(z+.51,1.45)],'Tešanik svetli',8,pi/8)
    for k in range(8):
        r = Plot(q,0,0,0,k*pi/4)
        arch(r,0,-1.262,z+.18,.2,.24,.1,'honey',5)
    kupola(q,0,0,z+.55,1.25,rise=.9,sides=24,alem=.5)
    for k in (0,1,-1):
        f = Plot(q,0,0,0,k*pi/2)
        for u in ((-.95,.95) if k == 0 else (-.72,.72)):
            prozor(f,u,-a/2,.42,.36,.66)
            prozor(f,u,-a/2,1.5,.26,.44,luk=True)
        if k:
            prozor(f,0.,-a/2,1.5,.26,.44,luk=True)
    # The porch has two bays and two little domes.
    f, o = -a/2, 1.15
    q.face([(-.3,f-.03,.1),(.3,f-.03,.1),(.3,f-.03,1.2),(-.3,f-.03,1.2)],'Drvo')
    q.block(0,f-.02,.72,.84,.05,1.3,'Kamen beli')
    q.face([(-.28,f-.05,.1),(.28,f-.05,.1),(.28,f-.05,1.16),(-.28,f-.05,1.16)],'Drvo')
    for u in (-1.33,0.,1.33):
        lathe(q,u,f-o,[(.1,.13),(.2,.13),(.22,.085),(1.02,.075),(1.1,.13),(1.16,.14)],'Kamen beli',10)
        q.block(u,f-o,1.2,.28,.28,.08,'Kamen beli')
    lukovi(q,f-o-.12,-1.47,1.47,1.24,1.98,[(-.665,1.04,1.78),(.665,1.04,1.78)],'Tešanik svetli','Opeka tanka','reveal',.24)
    for s in (-1,1):
        r = Plot(q,s*1.35,f-o/2,0.,s*pi/2)
        lukovi(r,-.12,-o/2-.12,o/2,1.24,1.98,[(0.,.8,1.68)],'Tešanik svetli','Opeka tanka','reveal',.24)
        r.block(o/2-.1,0,.67,.2,.24,1.14,'Tešanik svetli')
    q.block(0,f-o/2-.02,2.02,3.08,o+.4,.09,'Opeka tanka')
    q.block(0,f-o/2-.02,2.09,3.02,o+.34,.06,'Olovo')
    for s in (-1,1):
        kupola(q,s*.7,f-o/2-.02,2.17,.56,rise=.8,sides=16,alem=.22)
    return q


p = city_parts()
bali_beg = dzamija(p)
p.draw('Bali-begova džamija',0,0,0,edge=.006)


group('13  •  Hamam, arsenal i park')


def cetvorovodni(q, x, y, z, w, l, h, m='Ćeramida', over=.14):
    """A hipped roof with its eaves."""
    a, b = w+2*over, l+2*over
    k = min(a,b)
    q.block(x,y,z+.02,a,b,.06,'Drvo')
    frieze(q,x,y,[(z+.05,a,b),(z+.05+h,max(.03,a-k),max(.03,b-k))],m)


def hamam(p, x, d, turn):
    q = Plot(p,x,d,0.,turn)
    for i in range(3):
        q.block(0,0,.17+.36*i,4.,2.5,.28,'Tešanik')
        q.block(0,0,.335+.36*i,4.02,2.52,.08,'Opeka tanka')
    q.block(0,0,1.1,4.16,2.66,.1,'Opeka tanka')
    q.block(0,0,1.18,4.06,2.56,.1,'Olovo')
    for u,v,r in ((-1.02,0.,.92),(.62,-.48,.46),(.62,.5,.46),(1.52,-.48,.4),(1.52,.5,.4)):
        kupola(q,u,v,1.27,r,'Ćeramida stara' if r > .5 else 'Olovo',rise=.7,sides=16,alem=0.)
        for k in range(6 if r > .5 else 0):
            b = k*pi/3+.3
            q.vertical(u+.55*r*cos(b),v+.55*r*sin(b),1.27+.55*r,1.27+.66*r,.07,'honey',.05,n=6)
        lathe(q,u,v,[(1.27+.66*r,.11),(1.27+.84*r,.11),(1.27+.95*r,.02)],'honey' if r > .5 else 'Olovo',8)
    arch(q,-1.2,-1.27,0.,.6,.92,.3,'amber',6)
    for u in (.3,1.1,1.7):
        prozor(q,u,-1.26,.5,.2,.3,luk=True)


def arsenal(p, x, d, turn, L=7.2, l=2.4, H=1.35, n=7):
    """The arsenal of 1857 with its row of arched windows."""
    q = Plot(p,x,d,0.,turn)
    q.block(0,.18,H/2,L,l-.36,H,'Malter krem')
    f = -l/2
    pitch = L/n
    lukovi(q,f,-L/2,L/2,0.,H,[((i-(n-1)/2)*pitch,.56 if i != n//2 else .8,.98 if i != n//2 else 1.12) for i in range(n)],
           'Malter krem','Tešanik svetli','honey',.3)
    for s in (-1,1):
        q.face([(s*L/2,f,0),(s*L/2,f+.36,0),(s*L/2,f+.36,H),(s*L/2,f,H)][::s],'Malter krem')
        prozor(Plot(q,s*L/2,0,0,s*pi/2),0,0,.36,.4,.6,luk=True)
    q.block(0,f-.03,.08,L+.1,.1,.16,'Tešanik')
    q.block(0,0,H-.06,L+.12,l+.12,.12,'Tešanik svetli')
    cetvorovodni(q,0,0,H,L,l,.85)


def barutana(p, x, d, turn):
    """The powder store: thick walls under a ridged stone roof."""
    q = Plot(p,x,d,0.,turn)
    q.block(0,0,.42,1.9,2.6,.84,'Tešanik tamni')
    q.add([(s*1.05,v,.84) for v in (-1.38,1.38) for s in (-1,1)]+[(0,-1.38,1.5),(0,1.38,1.5)],
          [(0,4,5,2),(1,3,5,4),(0,1,4),(3,2,5),(0,2,3,1)],'Tešanik')
    arch(q,0,-1.31,0.,.5,.78,.25,'Drvo',6)
    for s in (-1,1):
        for v in (-.8,.8):
            q.block(s*1.02,v,.36,.2,.24,.72,'Tešanik')


def spomenik_milanu(p, x, d):
    """The white bullet that remembers a failed attempt on Prince Milan's life."""
    q = Plot(p,x,d,0.,.3)
    lathe(q,0,0,[(0,.95),(.1,.95),(.1,.78),(.2,.78),(.2,.62),(.3,.62)],'Granit',8,pi/8)
    lathe(q,0,0,[(.3,.42),(.44,.42),(.46,.34),(1.2,.34),(1.24,.37),(1.3,.37),(1.32,.33),(1.6,.29),(1.86,.2),(2.04,.09),(2.1,.01)],
          'Kamen beli',16)
    q.block(0,-.35,.82,.3,.04,.42,'Bronza')


def scena(p, x, d, turn):
    """The summer stage in its hollow."""
    q = Plot(p,x,d,0.,turn,.74)
    for i in range(7):
        r = 2.1+.42*i
        for k in range(16):
            a, b = pi*(.06+.88*k/16), pi*(.06+.88*(k+1)/16)
            z = .06+.15*i
            q.face([(r*cos(a),r*sin(a),z),((r+.4)*cos(a),(r+.4)*sin(a),z),((r+.4)*cos(b),(r+.4)*sin(b),z),(r*cos(b),r*sin(b),z)],
                   'Kamen beli' if k%5 else 'Staza')
            q.face([(r*cos(b),r*sin(b),z-.15),(r*cos(a),r*sin(a),z-.15),(r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z)][::-1],'Granit')
    n = [(5.04*cos(pi*(.06+.88*k/16)),5.04*sin(pi*(.06+.88*k/16))) for k in range(17)]
    for (a,b),(c,e) in zip(n,n[1:]):
        q.face([(a,b,.96),(a*1.32,b*1.32,-.05),(c*1.32,e*1.32,-.05),(c,e,.96)],'Trava bedem')
    for k,s in ((0,1),(16,-1)):
        a = pi*(.06+.88*k/16)
        rows = [(2.1+.42*i,.06+.15*i) for i in range(7)]
        q.face([(e*cos(a),e*sin(a),z) for e,z in [(2.1,-.05),*[v for i,(e,z) in enumerate(rows) for v in ((e,z),(e+.42,z))],(5.04,.96),(6.65,-.05)]][::s],'Trava bedem')
    q.block(0,-.75,.12,3.4,1.7,.24,'Drvo')
    q.block(0,-1.7,.75,3.8,.16,1.5,'Tešanik svetli')
    for s in (-1,1):
        q.vertical(s*1.7,.1,.2,1.75,.05,'Gvožđe',n=5)
    q.add([(-2.,-1.75,1.55),(2.,-1.75,1.55),(2.,.2,1.95),(-2.,.2,1.95)],[(0,1,2,3)],'Čelik')


p = city_parts()
hamam(p,4.55,-5.2,okret_z)
arsenal(p,*uz(*G,-9.6,-2.6),okret)
barutana(p,-20.5,-9.5,.5)
spomenik_milanu(p,-7.6,-9.4)
scena(p,*SCENA)
q = Plot(p,-14.6,-15.2,0.,-.12)
arsenal(q,0,0,0.,5.2,2.6,1.5,5)
p.draw('Građevine u tvrđavi',0,0,0)


def staza(p, line, w, z, m='Staza', *, banks=False):
    """A path along a smooth line."""
    line = krivulja(line)
    a, b = pomak(line,-w/2), pomak(line,w/2)
    for i in range(len(line)-1):
        slab = [(x,d,teren(x,d)+z) for x,d in (b[i],b[i+1],a[i+1],a[i])]
        p.face(slab,m)
        if banks:
            # A continuous edge down to the coarser park mesh, even on
            # the convex shoulder of the bank above the dry moat.
            for j,k in ((0,1),(2,3)):
                x,d,h = slab[j]
                u,v,g = slab[k]
                p.face([slab[k],slab[j],(x,d,h-.311),(u,v,g-.311)],'Ploče')


vrata = kapija.point(0,-2.7)[:2]
glavna = [vrata,(-6.1,-5.2),(-7.3,-9.2),(-8.2,-13.6),(-10.,-18.),kapija_v.point(0,3.)[:2],kapija_v.point(0,.6)[:2]]
ka_beogradskoj = [(-7.8,-12.),(-4.,-12.6),(-.4,-12.9),uz(*BG,0.,-3.6,zapad),uz(*BG,0.,-1.2,zapad)]
ka_sceni = [(-7.2,-9.),(-10.,-8.4),(-12.6,-9.6),(-15.,-11.6),(-19.,-12.4),(-25.,-10.6)]
ka_hamamu = [(-5.6,-3.8),(-2.4,-4.8),(.6,-5.6),(3.6,-5.8),(5.2,-6.4)]
uz_arsenal = [(-6.2,-5.4),(-9.4,-3.6),(-13.,-2.1),(-18.,-.6),(-26.,.8)]
p = city_parts()
for k,(line,w) in enumerate(((uz_arsenal,1.),(ka_hamamu,1.),(ka_sceni,1.05),(ka_beogradskoj,1.25),(glavna,1.9))):
    staza(p,line,w,.03+.012*k)
lathe(p,-7.6,-9.4,[(.02,1.75),(.096,1.75)],'Staza',24)
p.draw('Gravel',0,0,0)


group('14  •  Tvrđavski most')
M0 = -1.7,sever(-1.7)-.3
ugao = -radians(24.8)
mx, md = -sin(ugao), cos(ugao)
duzina = 1.
while M0[1]+duzina*md < jug(M0[0]+duzina*mx)+1.1:
    duzina += .02


def most(p):
    """A flat steel girder on two piers, for walkers only."""
    q = Plot(p,*M0,0.,ugao)
    L, w = duzina, 2.9
    q.block(0,L/2,.0,w,L,.12,'Ploče')
    for s in (-1,1):
        q.block(s*(w/2-.1),L/2,-.24,.16,L,.36,'Čelik')
        q.block(s*(w/2-.24),L/2,.09,.48,L,.07,'Kamen beli')
        for i in range(round(L/.62)+1):
            v = i*L/round(L/.62)
            q.block(s*(w/2-.05),v,.3,.045,.045,.44,'Gvožđe')
        for z,t in ((.52,.05),(.38,.02),(.26,.02)):
            q.block(s*(w/2-.05),L/2,z,t,L,t,'Gvožđe')
    q.block(0,L-.75,-.53,3.5,1.6,.92,'Tešanik svetli')
    for v in (.33*L,.63*L):
        q.block(0,v,-1.1,2.3,.42,1.36,'Beton')
        for s in (-1,1):
            q.vertical(s*1.15,v,-1.8,-.42,.21,'Beton',n=10)
    return q


p = city_parts()
prelaz = most(p)
p.draw('Tvrđavski most',0,0,0)
p = city_parts()
p.face([(*kapija.point(u,2.)[:2],.03) for u in (-1.7,1.7)]+[(*prelaz.point(u,.35)[:2],.03) for u in (1.5,-1.5)],'Staza')
p.draw('Gravel',0,0,0)


# ---------------------------------------------------------------------------------------------
group('15  •  Trg kralja Milana')
T = prelaz.point(0,duzina+5.2)[:2]
trg = Plot(city_parts(),*T,0.,ugao)
r = Random(1878)


def na_trgu(u, v):
    x, d, _ = trg.point(u,v)
    return x, d, tlo(d)


p = city_parts()
for i in range(12):
    for j in range(10):
        q = [na_trgu(-5.4+.9*(i+a),-5.4+1.08*(j+b)) for a,b in ((0,0),(1,0),(1,1),(0,1))]
        p.face([(x,d,z+.03) for x,d,z in q],'Kamen beli' if (i in (3,8) or j in (3,7)) else 'Ploče')
for (a,b),(c,e) in (((1.7,-5.4),(5.4,-5.4)),((5.4,-5.4),(5.4,-3.6))):
    lo, hi = na_trgu(a,b), na_trgu(c,e)
    p.face([(*lo[:2],-.6),(*hi[:2],-.6),(*hi[:2],hi[2]+.03),(*lo[:2],lo[2]+.03)],'Tešanik svetli')
q = Plot(p,*T,0.,ugao)
z = na_trgu(3.6,-5.4)[2]
q.block(3.56,-5.4,z+.06,3.76,.2,.16,'Kamen beli')
q.block(5.4,-4.6,z+.06,.2,1.4,.16,'Kamen beli')
p.draw('Trg • ploče',0,0,0)


def oslobodioci(p, x, d, z, turn, k=1.):
    """The Monument to the Liberators: reliefs round the pedestal, on top the horseman with the flag."""
    q = Plot(p,x,d,z,turn,k)
    frieze(q,0,0,[(0,2.3,2.9),(.1,2.3,2.9),(.1,1.95,2.5),(.2,1.95,2.5),(.2,1.6,2.1),(.32,1.6,2.1)],'Granit')
    frieze(q,0,0,[(.32,1.16,1.6),(1.12,1.,1.42),(1.12,1.1,1.52),(1.2,1.1,1.52),(1.2,.92,1.34),(2.05,.78,1.2),(2.05,.92,1.34),(2.16,.92,1.34)],'Kamen beli')
    for a,o,w in ((0.,.78,.78),(pi/2,.56,1.2),(-pi/2,.56,1.2)):
        s = Plot(q,0,0,0,a)
        for i in range(4):
            u = (i-1.5)*w/4
            s.vertical(u,-o+.0,.42,.9,.075,'Bronza',.06,n=6)
            s.vertical(u,-o+.0,.9,1.04,.05,'Bronza',n=6)
    z = 2.16
    q.block(0,0,z+.04,.46,1.12,.08,'Bronza')
    q.tube((0,.36,z+.72),(0,-.3,z+.76),.165,'Bronza',.15,n=9)
    q.tube((0,-.28,z+.78),(0,-.56,z+1.14),.12,'Bronza',.075,n=8)
    q.tube((0,-.52,z+1.16),(0,-.8,z+1.),.075,'Bronza',.045,n=7)
    for u,v,a,b in ((-.09,-.26,-.36,.06),(.09,-.28,-.52,.34),(-.09,.34,.42,.06),(.09,.3,.24,.06)):
        q.tube((u,v,z+.7),(u*1.1,(v+a)/2-.02,z+.4),.055,'Bronza',.04,n=6)
        q.tube((u*1.1,(v+a)/2-.02,z+.4),(u*1.1,a,z+b),.04,'Bronza',.032,n=6)
    q.tube((0,.4,z+.76),(0,.6,z+.34),.05,'Bronza',.02,n=6)
    q.tube((0,.02,z+.84),(0,-.03,z+1.3),.12,'Bronza',.1,n=8)
    lathe(q,0,-.04,[(z+1.3,.04),(z+1.36,.075),(z+1.46,.07),(z+1.52,.02)],'Bronza',7)
    q.tube((.1,-.02,z+1.22),(.24,-.12,z+1.12),.045,'Bronza',.035,n=6)
    q.tube((.24,-.12,z+.66),(.24,-.06,z+2.3),.02,'Bronza',n=5)
    cloth = [(.24,-.06+.12*i,z+2.26-.05*i+.04*sin(2.*i),z+1.74-.02*i+.05*sin(1.7*i)) for i in range(7)]
    for (a,b,c,e),(f,g,h,i) in zip(cloth,cloth[1:]):
        for s in (1,-1):
            q.face([(a+s*.006,b,e),(f+s*.006,g,i),(f+s*.006,g,h),(a+s*.006,b,c)][::s],'Bronza')


p = city_parts()
x, d, z = na_trgu(.6,.4)
oslobodioci(p,x,d,z+.03,ugao+.75,1.02)
x, d, z = na_trgu(-1.6,-3.6)
lathe(p,x,d,[(z+.03,.95),(z+.24,.95),(z+.24,.82),(z+.16,.82)],'Kamen beli',20)
lathe(p,x,d,[(z+.1,.82),(z+.17,.82)],'cool',20)
for k in range(8):
    a = k*pi/4
    p.tube((x+.5*cos(a),d+.5*sin(a),z+.16),(x+.16*cos(a),d+.16*sin(a),z+.62),.012,'Beli LED',.02,n=4)
for u,v,w,l in ((-2.9,1.9,2.6,3.),(3.6,1.9,2.4,3.),(3.4,-2.9,2.6,1.8)):
    q = [na_trgu(u+a*w/2,v+b*l/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    x, d, z = na_trgu(u,v)
    g = Plot(p,x,d,z,ugao)
    g.block(0,0,.07,w,l,.12,'Trava bedem')
    for s in (-1,1):
        g.block(0,s*l/2,.09,w+.1,.08,.16,'Kamen beli')
        g.block(s*w/2,0,.09,.08,l-.08,.16,'Kamen beli')
p.draw('Trg • spomenik',0,0,0)


def ambasador():
    """The hotel tower of 1968 on its broad foot."""
    b = city_parts()
    w, l, n, h = 3., 1.8, 16, .335
    b.block(-.3,.2,-.02,4.3,2.9,1.56,'Beton')
    for i in range(9):
        b.block(-.3+(i-4)*.47,-1.26,.36,.38,.04,.5,'honey' if i%3 else 'amber')
    b.block(-.3,-1.42,.7,4.3,.5,.07,'Beton beli')
    for u,v,q,e in ((-.3,-1.2,4.4,.1),(-.3,1.6,4.4,.1),(-2.42,.2,.1,2.8),(1.82,.2,.1,2.8)):
        b.block(u,v,.8,q,e,.14,'Beton beli')
    b.block(-1.96,.2,.79,.6,2.2,.1,'Trava bedem')
    b.block(0,.2,.76+n*h/2,w-.1,l-.1,n*h+.16,'Beton')
    for i in range(n):
        z = .84+i*h
        b.block(0,.2,z+.05,w,l,.1,'Beton beli')
        for k,a,o,m in ((0,w,l/2-.2,10),(1,l,w/2,5),(-1,l,w/2,5)):
            f = Plot(b,0,0 if k == 0 else .2,z,k*pi/2)
            for j in range(m):
                u = ((j+.5)/m-.5)*(a-.12)
                pane = r.choice(('cool',)*6+('smoke',)*3+('curtain',)*2+('honey',)*4+('amber',))
                f.face([(u+s*.36*a/m,-o+.045,t) for s,t in ((-1,.12),(1,.12),(1,h-.02),(-1,h-.02))],pane)
                f.block((j/m-.5)*(a-.12),-o+.015,h/2+.05,.075 if k == 0 else .09,.09,h-.1,'Beton beli')
    top = .84+n*h
    b.block(0,.2,top+.07,w+.1,l+.1,.14,'Beton beli')
    b.block(0,.25,top+.4,1.8,1.1,.56,'Beton')
    b.block(0,-.34,top+.42,1.7,.06,.26,'Beli LED')
    b.vertical(.5,.3,top+.6,top+1.7,.025,'Gvožđe',.01,n=5)
    return b


x, d, _ = na_trgu(-7.6,3.2)
bd.put(ambasador(),'Hotel Ambasador',x,d,tlo(d-1.7),.3,haze=.05)
town.reserve(x-.3,d,5.4,4.2,.3)
town.reserve(*na_trgu(0,1.2)[:2],12.4,13.6,ugao)

# The southern side of the square and the first houses of Obrenovićeva.
for i,(u,v,w,l,h,floors,wall,roof) in enumerate(((-3.7,7.4,2.9,2.2,2.1,3,'Malter krem','hip'),(-.9,7.7,2.5,2.4,1.8,3,'Malter roza','gable'),
                                                 (3.2,7.6,3.1,2.4,2.3,3,'Malter žuti','hip'),(6.4,5.6,2.6,2.6,1.7,2,'Malter beli','hip'),
                                                 (6.8,2.4,2.6,2.8,1.5,2,'Malter oker','gable'),(6.7,-.8,2.5,2.7,1.75,2,'Malter plavi','hip'))):
    x, d, z = na_trgu(u,v)
    city_house(x,d,z,w,l,h,wall,roof,ugao,floors=floors,roof_mat='Ćeramida' if i%2 else 'Crep',detail=1,seed=40+i,trim_mat='Kamen beli')
    town.reserve(x,d,w+.3,l+.3,ugao)


# ---------------------------------------------------------------------------------------------
group('16  •  Banovina i grad')


def banovina(b):
    """The university in the former seat of the county: a palace with a rounded wing towards the fortress."""
    W, L, h, n = 8.6, 3.2, 2.7, 13
    def front(q, w, m, y):
        for k in range(3):
            for i in range(m):
                u = ((i+.5)/m-.5)*(w-.3)
                prozor(q,u,y,.28+.86*k,.27,.5,r.choice(('cool','honey','smoke','amber','cool')),luk=k == 1)
        for z in (.94,1.8):
            q.block(0,y-.01,z,w+.04,.1,.07,'Kamen beli')
    b.block(0,0,h/2,W,L,h,'Malter žuti')
    b.block(0,-.12,h/2+.15,2.2,L+.24,h+.3,'Malter žuti')
    front(b,W,n,-L/2)
    front(Plot(b,0,-.12,.0,0.),2.2,3,-L/2-.13)
    for s in (-1,1):
        front(Plot(b,s*(W/2-L/2),0,0,s*pi/2),L,4,-L/2)
    b.block(0,0,h-.04,W+.17,L+.17,.14,'Kamen beli')      # behind the eaves board
    b.block(0,0,.1,W+.1,L+.1,.2,'Granit')
    cetvorovodni(b,0,0,h,W,L,.95,'Ćeramida',.1)
    cetvorovodni(b,0,-.1,h+.28,2.2,L+.2,.8,'Ćeramida',.1)
    x = -W/2
    lathe(b,x,0,[(0,1.72),(h+.1,1.72),(h+.1,1.84),(h+.22,1.84)],'Malter žuti',24)
    lathe(b,x,0,[(h+.2,1.86),(h+.95,.5),(h+1.1,.02)],'Ćeramida',24)
    for k in range(3):
        for i in range(12):
            q = Plot(b,x,0,0,-pi/2+(i-5.5)*.27)
            prozor(q,0,-1.7,.28+.86*k,.25,.5,r.choice(('cool','honey','smoke','amber','cool')),luk=k == 1)


UN = 22.7,sever(22.7)-4.6
p = city_parts()
banovina(Plot(p,*UN,0.,-.2,.9))
p.draw('Banovina',0,0,0)


def saborna():
    """Holy Trinity: five domes over three aisles, the clock tower in the west."""
    b = city_parts()
    b.block(0,0,.95,4.4,2.3,1.9,'Malter krem')
    b.block(0,0,.95,1.6,2.8,1.9,'Malter krem')
    b.block(0,0,1.92,4.6,2.5,.12,'Kamen beli')
    frieze(b,0,0,[(1.96,4.5,2.4),(2.4,3.6,.8)],'Olovo')
    for k,L in ((0,2.8),(pi,2.8)):
        q = Plot(b,0,0,0,k)
        polygon(q,[(-.8,1.9),(.8,1.9),(0,2.5)],-L/2-.02,.3,'Malter krem')
        for u in (-1.7,-1.1,1.1,1.7):
            prozor(q,u,-1.15,.5,.28,.9,'honey',True)
        prozor(q,0,-1.4,.5,.5,1.,'amber',True)
        archivolt(q,0,-1.44,1.62,.24,.24,.06,.05,'Kamen beli',12,0.,2*pi)
    def glava(x, y, z, s, w):
        lathe(b,x,y,[(z,w),(z+s,w),(z+s,1.12*w),(z+s+.06,1.12*w)],'Malter krem',12)
        for k in range(8):
            arch(Plot(b,x,y,0,k*pi/4),0,-w*1.0,z+.16*s,.3*w,.62*s,.15*w,'honey',4)
        kupola(b,x,y,z+s+.1,w*1.04,'Olovo',rise=1.05,sides=14,alem=.5)
    glava(0,0,2.2,.9,.62)
    for i in (-1,1):
        for j in (-1,1):
            glava(i*1.45,j*.72,2.,.55,.36)
    q = Plot(b,2.75,0,0,0)
    q.block(0,0,1.9,1.05,1.05,3.8,'Malter krem')
    for z in (1.5,2.6,3.76):
        q.block(0,0,z,1.18,1.18,.09,'Kamen beli')
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        prozor(f,0,-.525,2.85,.34,.66,'honey',True)
        lathe(Plot(f,0,-.53,2.05,0),0,0,[(0,.0),(0,.0)],'Kamen beli',3,caps=False)
        archivolt(f,0,-.55,2.05,.16,.16,.05,.04,'Kamen beli',12,0.,2*pi)
    lathe(q,0,0,[(3.8,.5),(4.3,.46),(4.34,.54),(4.4,.54)],'Malter krem',8,pi/8)
    kupola(q,0,0,4.45,.48,'Olovo',rise=1.3,sides=12,alem=.6)
    lathe(b,-2.2,0,[(0,.8),(1.5,.8),(1.5,.86),(1.6,.86)],'Malter krem',12)
    lathe(b,-2.2,0,[(1.6,.86),(2.05,.1)],'Olovo',12)
    return b


def cele_kula():
    """The chapel over the Skull Tower in its garden."""
    b = city_parts()
    b.block(0,0,.6,1.5,1.5,1.2,'Malter beli')
    b.block(0,0,1.22,1.66,1.66,.1,'Kamen beli')
    lathe(b,0,0,[(1.2,.66),(1.55,.66),(1.55,.74),(1.6,.74)],'Malter beli',8,pi/8)
    kupola(b,0,0,1.65,.7,'Olovo',rise=.8,sides=14,alem=.5)
    for k in range(4):
        arch(Plot(b,0,0,0,k*pi/2),0,-.76,.0 if k == 0 else .35,.4,.8 if k == 0 else .55,.2,'honey',6)
    return b


town.put(saborna(),*town.spot(8.4,.4365),-.22,name='Saborna crkva',haze=.13,flood=.35,scale=1.05)
town.put(cele_kula(),*town.spot(-13.6,.4255),.3,name='Ćele-kula',haze=.2,flood=.3,scale=1.25)
town.put(bd.stadium(7.,5.4,1.,masts=4,tone='d9d5cb'),*town.spot(-9.2,.4275),.25,name='Čair',haze=.2)
for u,top,h,w,l,style,turn in ((-17.4,.43,3.4,2.2,1.1,'slab',.2),(-15.2,.427,3.9,1.2,1.2,'slab',.5),(-12.2,.436,3.,2.6,1.,'slab',-.2),
                               (-5.6,.43,3.6,1.3,1.3,'slab',.4),(-4.2,.424,3.9,1.2,1.2,'slab',.4),(3.4,.425,3.4,1.2,1.2,'slab',.3),
                               (4.6,.4215,3.8,1.2,1.2,'slab',.3),(12.6,.43,3.2,2.4,1.,'slab',.25),(15.2,.426,3.7,1.2,1.2,'slab',.1),
                               (17.6,.432,3.,2.4,1.,'slab',-.2),(1.4,.432,3.1,1.6,1.3,'ribbon',.3),(19.8,.424,3.4,1.2,1.2,'slab',.4)):
    town.put(bd.skyscraper(h,w,l,style=style,pitch=.28,storey=.33,tone=r.choice(('ece6da','e4d2b6','d9d5cc','cf9a82'))),*town.spot(u,top),turn)


for x,o,h,w,tone,turn in ((-20.4,9.,3.5,5.,'ecdfc6',-.16),(-13.4,11.4,4.1,4.6,'d79a80',-.1),(-7.8,8.4,3.1,4.2,'e8e2d6',-.2),(21.4,11.,3.4,4.8,'ecdfc6',-.36)):
    town.put(bd.skyscraper(h,w,1.5,style='slab',pitch=.36,storey=.42,tone=tone),x,jug(x)+o,turn,name='Lamela',haze=.07)
    town.reserve(x+.4,jug(x)+o-2.4,w+1.,2.6,turn)
    for i in range(7):
        a, b = x+(i/6-.5)*w+r.uniform(-.2,.2), jug(x)+o-2.2+r.uniform(-.5,.5)
        town.tree(a,b,r.uniform(.4,.62))


def kvart(x, d):
    """Low roofs in the middle so that Suva Planina stands free, housing estates towards both sides."""
    k = (.618*floor(x/3.1)+.414*floor(d/4.7)) % 1.
    u = abs(oko.see(x,d,tlo(d))[0]-1.)
    if d < 34.:
        return 'quarter' if k < .86 else 'park'
    if u < 11.:
        return 'quarter' if k < .5 else 'villas' if k < .74 else 'park' if k < .9 else 'estate'
    return 'estate' if k < .36 else 'quarter' if k < .66 else 'villas' if k < .84 else 'park'


town.fill(kvart,walls=('f3e6cd','e9cfa4','efe3cf','d98f76','e6b99c','dcd6c9','f0d9a0','c9785f'),roofs=('b85a3e','a34c37','c46f4d','8f4f3f'),
          roof=('hip','gable','hip','flat'),floors=(2,3,3,4),lamps=4,lit=.32,glow=1.3,slabs=(4,5,5,7),
          where=lambda x,d: d > jug(x)-2.)

PIJACA, STANICA = (24.4,-17.2,.12), (17.4,-28.6,okret_z-pi/2)
mahala = bd.City('Beograd-mala',1521,near=0.,far=80.,top=.46,level=-.02,start=-76.,turn=.52,shrink=.6,cell=(8.4,6.6),storey=.56,
                 pitch=.4,street=.56,haze=(0.,.2),paint=70.)
mahala.reserve(*UN,15.,7.)
for (x,d,turn),w,l in ((PIJACA,10.4,7.6),(STANICA,10.6,7.6)):
    mahala.reserve(x,d,w,l,turn)
for i in range(0,len(ulica),2):
    mahala.reserve(*ulica[i],5.,5.,.6)


def napolju(x, d):
    if any(abs((x-a)*cos(t)+(d-b)*sin(t)) < 6.6 and abs((d-b)*cos(t)-(x-a)*sin(t)) < 5.2 for a,b,t in (PIJACA,STANICA)):
        return False
    return d < sever(x)-9. and iza_ulice(x,d) > 5.


mahala.fill(lambda x,d: 'villas' if mahala.rng.random() < .55 else 'quarter',walls=('f3e6cd','e9cfa4','efe3cf','e2a585','f0d9a0','dcd6c9'),
            roofs=('a9573e','964a39','b3694b','85503f'),roof=('hip','gable','gable'),floors=(2,2,3),lamps=0,lit=.3,glow=.9,parks=.05,
            where=napolju,apron=.5)


# ---------------------------------------------------------------------------------------------
group('17  •  Suva planina')
bd.air(day='9dbbdf',evening='a79dc0')
bd.mountains('Svrljiške planine',[(-40,1.5),(-30,1.9),(-25,2.1),(-21.5,2.4),(-19.4,2.05),(-17.4,1.7),(-16.,1.),(-15.,.5),(-13.,.3),(-8,.2),(40,.1)],
             d=196.,foot=.4095,haze=.48,sky=.12,rugged=.5,seed=5,treeline=.8)
bd.mountains('Suva planina',[(-40,.1),(-17.4,.2),(-15.4,.6),(-14.,1.15),(-13.1,1.8),(-12.2,2.15),(-11.5,2.75),(-10.7,2.8),(-9.7,3.2),(-8.7,3.24),(-7.5,3.56),(-6.3,3.72),
             (-5.1,3.52),(-3.7,3.42),(-2.1,3.2),(0,2.94),(2.,2.7),(4.2,2.3),(6.6,1.86),(9.4,1.4),(13.,.95),(20.,.5),(40.,.3)],
             d=178.,foot=.4095,haze=.27,sky=.06,rugged=.52,snow=2.85,rock=('b7aca6','7c7a86'),treeline=.55,cover=('4d6457','75835f'),seed=23,detail=1.)
bd.mountains('Babička gora i Radan',[(-40,.1),(1.,.5),(4.4,1.),(7.2,1.55),(9.4,1.75),(11.4,2.2),(13.4,2.36),(15.,2.05),(17.,2.2),(18.8,2.62),(20.4,2.3),(24,2.),(40,1.6)],
             d=188.,foot=.4095,haze=.55,sky=.16,rugged=.42,seed=41,treeline=1.2)
bd.hills('Seličevica',[(-40,-.3),(-6,-.2),(0,.25),(3.4,.8),(6.4,1.2),(9.,1.35),(11.6,1.75),(14.4,1.6),(17.2,1.9),(20.4,1.55),(24,1.7),(40,1.3)],
         d=146.,foot=.4095,haze=.26,seed=3,detail=.7,woods=('35523f','66794a'))
bd.hills('Sićevo i Gabrovac',[(-40,1.2),(-24,1.05),(-19,1.1),(-15,.75),(-10.6,.62),(-6.4,.78),(-2.,.6),(2.4,.52),(7.,.6),(12.,.75),(17.,.62),(22.,.8),(40,.7)],
         d=124.,foot=.411,haze=.19,seed=8,detail=.7,woods=('4c6843','8f9a55'),lights=70)
town.stats()
mahala.stats()


# ---------------------------------------------------------------------------------------------
group('18  •  Ulica, pijaca i stanica')
r = Random(1521)


def put(p, line, lo, hi, z, m, kerb=None):
    """A strip between two distances to the right of a line. A kerb closes both edges."""
    a, b = pomak(line,lo), pomak(line,hi)
    for i in range(len(line)-1):
        p.face([(*b[i],z),(*b[i+1],z),(*a[i+1],z),(*a[i],z)],m)
        for e,s in ((a,1),(b,-1)) if kerb else ():
            p.face([(*e[i],z),(*e[i+1],z),(*e[i+1],z-.22),(*e[i],z-.22)][::s],kerb)


p = city_parts()
put(p,ulica,-1.15,1.15,.03,'Asfalt')
for s in (-1,1):
    put(p,ulica,*sorted((s*1.15,s*2.05)),.075,'Ploče','Kamen beli')
q = city_parts()
at = 0.
for (a,b),(c,e) in zip(ulica,ulica[1:]):
    L, t = hypot(c-a,e-b), atan2(e-b,c-a)
    n = max(1,round(L/.9))
    for j in range(n):
        u = (j+.5)/n
        Plot(q,a+(c-a)*u,b+(e-b)*u,0.,t).block(0,0,.034,.42,.05,.02,'Beton beli')
for x,d,turn in (PIJACA,STANICA):
    w, l = (5.,3.6) if (x,d,turn) == PIJACA else (5.1,3.6)
    b = Plot(p,x,d,0.,turn)
    b.block(0,0,-.03,2*w,2*l,.14,'Ploče' if (x,d,turn) == PIJACA else 'Asfalt')
p.draw('Ulica Đuke Dinića',0,0,0)
q.draw('Oznake na putu',0,0,0)

# The promenade along the edge of the moat.
setaliste = krivulja([(24.,sever(24.)-1.5),(18.2,-.3),(18.6,-4.2),uz(*JZ,3.4,10.4,zapad),uz(*JZ,10.,7.9,zapad),uz(*JZ,18.,7.1,zapad),uz(*JZ,25.,7.2,zapad),
                      (1.,-33.6),(-2.6,-37.4),(-7.4,-36.8),uz(*SZ,7.5,7.7,sever_zid),uz(*SZ,18.,7.4,sever_zid),uz(*SZ,34.,7.4,sever_zid)],6)
p = city_parts()
staza(p,setaliste[::6],1.1,.03,banks=True)
prilaz = [kapija_b.point(0,v)[:2] for v in (-6.35,-7.,-8.2)]+[uz(*BG,1.4,10.9,zapad)]
staza(p,prilaz,1.5,.049,banks=True)
prilaz_v = [kapija_v.point(0,v)[:2] for v in (-6.35,-7.4)]+[uz(*VG,-.4,10.6,sever_zid),uz(*VG,-.4,12.1,sever_zid)]
staza(p,prilaz_v,1.4,.049,banks=True)
p.draw('Gravel',0,0,0)


def tezga(p, x, y, turn, m):
    """A market stall under its canopy."""
    q = Plot(p,x,y,0.,turn)
    q.block(0,0,.19,.9,.42,.3,'Drvo')
    for i in range(6):
        q.block((i-2.5)*.145,0,.36,.125,.36,.07,r.choice(('c8452f','e4a23a','6f9a3f','f1d9a0','8a3f5c','e06f3a','4f7f3a')))
    for u in (-.44,.44):
        for v in (-.26,.26):
            q.block(u,v,.38,.025,.025,.72,'Gvožđe')
    frieze(q,0,0,[(.7,1.08,.78),(.74,1.08,.78),(.94,1.08,.02)],m)


def autobus(p, x, d, turn, tone, L=2.5):
    q = Plot(p,x,d,.05,turn)
    q.block(0,0,.24,L,.52,.3,tone)
    q.block(0,0,.5,L-.04,.5,.24,'cool')
    q.block(0,0,.655,L,.52,.08,'Beton beli')
    q.block(.1*L,0,.72,.5*L,.36,.07,'Beton beli')
    for i in range(6):
        q.block((i-2.5)*L/5.4,0,.5,.045,.515,.25,tone)
    for u in (-.32,.3):
        q.tube((u*L,-.27,.1),(u*L,.27,.1),.1,'Gvožđe',n=10)


p = city_parts()
q = Plot(p,*PIJACA[:2],0.,PIJACA[2])
for j in range(5):
    for i in range(7):
        if (i,j) not in ((3,2),(3,1)):
            x, d, _ = q.point((i-3)*1.32,(j-2)*1.36+.1)
            tezga(p,x,d,PIJACA[2]+r.uniform(-.05,.05),r.choice(('c8503c','Platno','3f7a58','Platno','d9a441','3f6a8f')))
p.draw('Pijaca Tvrđava',0,0,0)
p = city_parts()
q = Plot(p,*STANICA[:2],0.,STANICA[2])
q.block(-.2,2.5,.62,7.4,1.5,1.24,'Malter krem')
for i in range(9):
    q.face([(-.2+(i-4)*.8+s*.31,1.74,z) for s,z in ((-1,.16),(1,.16),(1,1.),(-1,1.))],r.choice(('honey','cool','amber')))
q.block(-.2,2.1,1.3,7.8,2.7,.12,'Beton beli')
for i in range(5):
    q.vertical((i-2)*1.8-.2,.9,.04,1.26,.04,'Gvožđe',n=6)
for i,tone in enumerate(('d9d4c8','3f6a8f','f3efe4','b8473d','f3efe4')):
    x, d, _ = q.point((i-2)*1.75-.4,-1.2)
    autobus(p,x,d,STANICA[2]+pi/2+.24,tone)
p.draw('Autobuska stanica',0,0,0)
at = [i for i in range(4,len(ulica)-6,3)]
for k,i in enumerate(at):
    (a,b),(c,e) = ulica[i], ulica[i+1]
    t = atan2(e-b,c-a)
    s = 1 if k%2 else -1
    x, d = a+s*.55*sin(t), b-s*.55*cos(t)
    if k%7 == 3:
        p = city_parts()
        autobus(p,x,d,t,'c9402f',2.7)
        p.draw('Gradski autobus',0,0,0)
    else:
        saloon(f'Automobil {k+1}',x,d,.03,.92,t+(pi if s < 0 else 0.),r.choice(('cream','b8473d','35506e','e9dcc4','8b9590','5d6f5a')),taxi=k%6 == 2)


# ---------------------------------------------------------------------------------------------
group('19  •  Drveće')
crowns = Batch([foliage('Lišće '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','24402f','33573c','4a7048')])
twigs, wood = city_parts(), Random(5150)
lipa, platan, kesten, breza, crni_bor = (0,1,2,3), (1,2,3,4), (0,1,10,3), (10,3,4,7), (11,11,12,13)


def grancica(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top."""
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


def drvo(x, d, h, spread=1., shade=lipa, sprigs=18, n=9, leaf=1., z=None):
    z = teren(x,d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        grancica(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def bor(x, d, h, wide=.2, shade=crni_bor, n=46, z=None):
    """Pines and spruces, tiers of dark needles."""
    z = teren(x,d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.86*h),.02*h,'Bark',.004*h,5)
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = h*wide*(1.-t)**.8*min(1.,5.*(t+.06))
        grancica(xyz(x+w*cos(a),d+w*sin(a),z+h*(.13+.82*t)),h*(.085-.05*t),h*.07,shade,7)
    span.finish()


def red():
    """Close one row of trees."""
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .3


sadnja, stabla = Random(77), []
for (x,d),w,l,turn in ((G,14.4,6.2,okret), (DZ,4.2,6.2,okret_dz), ((4.55,-5.2),4.6,3.2,okret_z), (uz(*G,-9.6,-2.6),8.,3.4,okret), ((-20.5,-9.5),2.8,3.4,.5),
                       ((-7.6,-9.4),4.2,4.2,0.), (SCENA[:2],8.6,7.6,.35), ((-14.6,-15.2),6.2,3.6,-.12), (BG,3.,5.,okret_z), (VG,3.,5.,-.35), (UN,11.,5.,-.2)):
    plots.reserve(x,d,w,l,turn,fixed=True)
for line,w in ((glavna,2.2),(ka_beogradskoj,1.8),(ka_sceni,1.7),(ka_hamamu,1.7),(uz_arsenal,1.7),(setaliste[::6],1.35),(prilaz,2.),(prilaz_v,1.9),([(-2.4,-9.9),(-1.2,-9.9)],2.6)):
    for x,d in krivulja(line,4):
        plots.reserve(x,d,w,w,fixed=True)
kafane = [(-3.5,-3.1),(-2.3,-3.5),(-1.1,-3.9),(-8.7,-2.3),(-9.9,-1.9),(-9.,-3.3),(-10.3,-2.9)]
for x,d in kafane:
    plots.reserve(x,d,1.3,1.3,fixed=True)
# What the crowns must not cover, in the frame: left, right, top, bottom and the depth of the landmark.
cuvaj = ((-8.4,.4,.45,.588,-2.), (-1.1,3.8,.5,.627,-10.), (2.6,6.4,.55,.602,-5.), (-7.4,-5.2,.552,.618,-9.6), (-12.9,-8.6,.52,.592,-3.))
lit = [uz(*JZ,4.6+.4*i,0.,zapad) for i in range(48)]
stopa = [(oko.see(x,d,1.2)[0],oko.see(x,d,1.2)[1],oko.see(x,d,-.95)[1],d) for x,d in lit]


def zaklanja(x, d, z, h, w):
    """Whether a crown hides a landmark or the sunlit western wall."""
    (u,top), (_,low) = oko.see(x,d,z+h), oko.see(x,d,z+.3*h)
    k = w*oko.scale(d)
    if any(u+k > a and u-k < b and top < q and low > p and d < e for a,b,p,q,e in cuvaj):
        return True
    return any(abs(u-a) < k and top < p+.72*(q-p) and low > p and d < e-.5 for a,p,q,e in stopa)


def posadi(x, d, h, kind, spread=1.05, size=1.3, z=None):
    """Plant a tree where there is room and where it hides nothing."""
    z = teren(x,d) if z is None else z
    if plots.fits(x,d,size,size) and not zaklanja(x,d,z,h,.3*h*spread):
        plots.reserve(x,d,size,size,fixed=True)
        stabla.append((d,x,z,h,kind,spread))


# The quay of the city, the square and the bank under the southern wall.
for x in (-27.,-24.8,-21.6,-19.4,-17.2,-13.2,-11.,-6.2,-3.8,11.4,13.4,18.6,21.,25.,27.2):
    stabla.append((jug(x)+1.75,x,tlo(jug(x)+1.75),sadnja.uniform(1.9,2.5),lipa if sadnja.random() < .6 else kesten,1.))
for u,v,h in ((-3.4,1.4,1.7),(-2.6,2.7,1.9),(3.9,2.7,1.8),(3.2,1.2,1.6),(4.1,-3.,1.7),(2.7,-2.8,1.5),(-5.2,-1.6,2.),(-5.4,-3.8,2.2)):
    x, d, z = na_trgu(u,v)
    stabla.append((d,x,z,h,lipa,.95))
for x in (-26.,-23.,-20.6,-17.8,-9.8,4.,6.4,9.,19.,26.,28.):
    stabla.append((sever(x)-1.4,x,0.,sadnja.uniform(1.4,2.),lipa,.95))
# The park inside the walls, denser towards its edges.
for i in range(26):
    for j in range(16):
        x, d = -33.+1.9*i+sadnja.uniform(-.8,.8), -26.+2.*j+sadnja.uniform(-.8,.8)
        if van(x,d) < -3.3 and sadnja.random() < (.92 if x < -10. or d < -14. else .6):
            if sadnja.random() < .2:
                posadi(x,d,sadnja.uniform(2.4,3.5),crni_bor,.7,1.2)
            else:
                posadi(x,d,sadnja.uniform(1.9,3.1),sadnja.choice((lipa,lipa,platan,kesten,breza)),1.08,1.3)
# The belt between the moat and the street.
for i in range(34):
    for j in range(20):
        x, d = -34.+2.05*i+sadnja.uniform(-.8,.8), -42.+2.2*j+sadnja.uniform(-.8,.8)
        if van(x,d) > 6.4 and iza_ulice(x,d) < -2.6 and d < sever(x)-1.6 and sadnja.random() < .8:
            posadi(x,d,sadnja.uniform(2.,3.1),sadnja.choice((lipa,platan,platan,kesten)),1.1,1.25)
# Đuke Dinića is an avenue on its outer side.
for i in range(3,len(ulica)-3,2):
    (a,b),(c,e) = ulica[i], ulica[i+1]
    k = hypot(c-a,e-b)
    x, d = a-(e-b)/k*2.7, b+(c-a)/k*2.7
    if not (PIJACA[0]-5. < x and d > -24.):
        posadi(x,d,sadnja.uniform(1.9,2.4),lipa,1.,1.2,z=0.)
redovi = [15.5,8.,1.5,-3.5,-7.5,-11.5,-15.5,-20.,-25.,-31.]
for d,x,z,h,kind,spread in sorted(stabla,reverse=True):
    while redovi and d < redovi[0]:
        if crowns.vs:
            red()
        redovi.pop(0)
    if kind is crni_bor:
        bor(x,d,h,z=z)
    else:
        big = h > 2.2
        drvo(x,d,h,spread,kind,22 if big else 15,10 if big else 8,z=z)
red()

surface('Živica','56763a',.85,texture=('324c26',(5.,5.4,6.),.03))
cvece = Batch([foliage('Cvet '+h,h) for h in ('d8432f','f0b83c','f6efe0','c84f86','6f9641','4b6f45')])


def leja(x, d, z, w, l, turn=0., shades=(0,0,2), n=90, h=.13):
    """A bed of low flowers in a stone edge."""
    q = Plot(p,x,d,z,turn)
    q.block(0,0,.03,w,l,.08,'Kamen beli')
    q.block(0,0,.05,w-.1,l-.1,.08,'Živica')
    for _ in range(n):
        u, v = sadnja.uniform(-.46,.46)*(w-.12), sadnja.uniform(-.46,.46)*(l-.12)
        a, b, c = q.point(u,v,.08)
        k, t = sadnja.uniform(.7,1.2)*h, sadnja.uniform(0,pi)
        o, e = xyz(a,b,c), xyz(cos(t),sin(t),0)*.045
        tone = sadnja.choice(shades)
        cvece.face([o-e*.4,o+e*.4,o+e+up*k,o-e+up*k],5)
        cvece.face([o+up*k*.72-e*1.3,o+up*k*.8+xyz(sin(t),-cos(t),0)*.06,o+up*k*.86+e*1.3,o+up*k*1.1-xyz(sin(t),-cos(t),0)*.05],tone)


def klupa(x, d, turn, z=0.):
    q = Plot(p,x,d,z,turn)
    q.block(0,0,.12,.52,.15,.03,'Drvo')
    q.block(0,.08,.21,.52,.03,.12,'Drvo')
    for s in (-1,1):
        q.block(s*.2,0,.05,.04,.14,.12,'Gvožđe')


p = city_parts()
for k in range(8):
    a = k*pi/4+pi/8
    if k not in (1,6,3):
        leja(-7.6+2.2*cos(a),-9.4+2.2*sin(a),0.,1.15,.55,a+pi/2,((0,0,1),(1,2,1),(3,2,3))[k%3],60)
for x,d,w,l,t,shades in ((-3.3,-6.7,2.6,.7,-.28,(0,2,1)), (-.9,-7.4,1.5,.6,-.28,(1,1,2)), (-4.9,-1.95,.8,.42,okret,(0,0,2)), (-7.75,-1.05,.8,.42,okret,(0,0,2))):
    leja(x,d,0.,w,l,t,shades)
for u,v,w,l,shades in ((-2.9,.2,2.2,.42,(0,1,0)), (3.6,.2,2.,.42,(1,2,1)), (3.4,-2.2,2.2,.4,(0,2,0))):
    x, d, z = na_trgu(u,v)
    leja(x,d,z+.12,w,l,ugao,shades,60)
way = krivulja(glavna,2)
for (x,d),(u,v) in zip(way[2:-1:2],way[3::2]):
    t = atan2(v-d,u-x)
    klupa(x-1.02*sin(t),d+1.02*cos(t),t+pi)
for x,d,t in ((-2.2,-12.05,.05),(1.,-12.4,.05),(-10.2,-7.8,-.1),(-15.4,-10.6,.5)):
    klupa(x,d,t)
# The lapidarium beside the mosque: Roman steles, columns and sarcophagi in the grass.
for i in range(16):
    x, d = -2.9+.62*(i%5)+sadnja.uniform(-.1,.1), -10.8+.72*(i//5)+sadnja.uniform(-.1,.1)
    m, t = sadnja.choice(('Kamen beli','Granit','Tešanik svetli')), sadnja.uniform(-.4,.4)
    if i%4 == 0:
        lathe(p,x,d,[(0,.12),(.06,.12),(.07,.085),(sadnja.uniform(.35,.7),.075)],m,8)
    elif i%5 == 3:
        Plot(p,x,d,0.,t).block(0,0,.1,.42,.2,.22,m)
    else:
        q = Plot(p,x,d,0.,t)
        h = sadnja.uniform(.3,.52)
        q.block(0,0,h/2,.22,.09,h,m)
        frieze(q,0,0,[(h,.25,.11),(h+.09,.04,.1)],m)
p.draw('Leje, klupe i lapidarijum',0,0,0)
cvece.flush('Terrace flowers')['breeze'] = .2

p = city_parts()
for k,(x,d) in enumerate(kafane):
    lathe(p,x,d,[(0,.03),(.9,.02)],'Gvožđe',5)
    lathe(p,x,d,[(.72,.62),(.78,.62),(.96,.03)],'Platno' if k%3 else 'c8503c',8,pi/8,caps=False)
    for a in (.4,2.5,4.6):
        u, v = x+.38*cos(a), d+.38*sin(a)
        p.block(u,v,.1,.13,.13,.03,'Drvo')
        p.vertical(u,v,0,.1,.02,'Gvožđe',n=4)
    lathe(p,x,d,[(.2,.2),(.23,.2)],'Kamen beli',8)
p.draw('Kafane',0,0,0)


group('20  •  Ljudi i svetla')
odeca = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
r = Random(404)


def setaci(line, n, w):
    line, out = krivulja(line), []
    for _ in range(n):
        i, t = r.randrange(len(line)-1), r.random()
        (a,b),(c,e) = line[i], line[i+1]
        out.append((a+(c-a)*t+r.uniform(-w,w),b+(e-b)*t+r.uniform(-w,w),.06,r.choice((1,2,2,3))))
    return out


ljudi = setaci(glavna,20,.6)+setaci(ka_beogradskoj,9,.4)+setaci(ka_sceni,8,.3)+setaci(ka_hamamu,6,.3)+setaci(uz_arsenal,8,.3)
for _ in range(16):
    x, d, _z = prelaz.point(r.uniform(-1.05,1.05),r.uniform(.4,duzina-.4))
    ljudi.append((x,d,.07,r.choice((1,2,2,3))))
for _ in range(24):
    x, d, z = na_trgu(r.uniform(-4.8,4.8),r.uniform(-5.2,5.))
    ljudi.append((x,d,z+.04,r.choice((1,2,2,3))))
for _ in range(20):
    x = r.uniform(-24.,24.)
    ljudi.append((x,jug(x)-r.uniform(.4,1.2),setnja,r.choice((1,2))))
for _ in range(12):
    x = r.uniform(-24.,24.)
    ljudi.append((x,sever(x)+1.6,setnja,r.choice((1,2))))
for x,d,_,n in setaci(setaliste[::6],22,.35)+setaci(prilaz,3,.4)+setaci(prilaz_v,3,.4):
    ljudi.append((x,d,teren(x,d)+.04,n))
for u,v,count in ((-.46,-1.95,1),(-.22,-2.62,2),(.47,-3.07,1),(.37,-4.46,2),(-.39,-5.69,2)):
    ljudi.append((*kapija_b.point(u,v,-.029),count))
for _ in range(26):
    # On the pavements of the street.
    i, t = r.randrange(3,len(ulica)-3), r.random()
    (a,b),(c,e) = ulica[i], ulica[i+1]
    k, o = hypot(c-a,e-b), r.choice((-1.6,1.6))
    ljudi.append((a+(c-a)*t-(e-b)/k*o,b+(e-b)*t+(c-a)/k*o,.075,r.choice((1,2,2))))
for line in zidovi[1:3]:
    # A few look over the parapet from the wall walk.
    a, b = pomak(line,.95)[1:3] if line is zidovi[2] else pomak(line,.95)[4:6]
    for t in (.2,.45,.8):
        ljudi.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,.66,2))
q = Plot(city_parts(),*PIJACA[:2],0.,PIJACA[2])
for _ in range(18):
    x, d, _z = q.point(r.uniform(-4.4,4.4),(r.randrange(4)-1.5)*1.36+.1+r.uniform(-.12,.12))
    ljudi.append((x,d,.045,r.choice((1,2))))
q = Plot(city_parts(),*STANICA[:2],0.,STANICA[2])
for _ in range(9):
    x, d, _z = q.point(r.uniform(-3.6,3.4),r.uniform(.3,1.4))
    ljudi.append((x,d,.045,r.choice((1,2,2))))
strollers('Nišlije',9,ljudi,odeca,.35)

group('20  •  Džez')
surface('Mesing','edbc52',.32,.49,('cc8721',(3.,5.,6.),.016))
surface('Scena','1a3653',.63,texture=('302844',(3.,2.,1.),.018))
surface('Crveni lak','b53927',.37,.16)
surface('Barska svetla','ffa84a',.5,glow=2.)


def dzez():
    """A small fringe concert on the flat grass in the moat, not the main festival stage."""
    p = city_parts()
    q = Plot(p,*uz(*JZ,13.05,1.72,zapad),-.95,okret_z-.326)
    q.block(0,0,.097,4.52,1.38,.24,'Scena')
    q.block(0,0,.223,4.61,1.419,.043,'Drvo')
    q.block(0,-.698,.175,4.462,.036,.023,'Mesing')
    # Slim gilded ribs fan out behind the players. The centre stays
    # open above the shell so the merlons keep their silhouette.
    for i in range(-8,9):
        x = i*.216
        h = 1.363+.428*cos(i*.265)
        q.block(x,.537,h*.5+.124,.215,.078,h-.181,'Scena' if i%2 else '205573')
        q.block(x-.09,.486,h*.5+.193,.019,.027,h-.347,'Mesing')
        q.block(x,.513,h+.04,.218,.113,.033,'Mesing')
    for i in range(3):
        archivolt(q,0,.45,.917,.48+.132*i,.48+.132*i,.039,.029,
                  'Barska svetla' if i==1 else 'Mesing',18)
    for s in (-1,1):
        x = 2.007*s
        for i in range(2):
            h = .382+.262*i
            q.block(x,-.318,h,.345,.35,.254,'272536')
            q.tube((x,-.48,h),(x,-.507,h),.102,'111b24',.061,n=10)
        for i in (-1,1):
            q.vertical(x+.097*i,.284,.243,1.644,.019,'Čelik',n=5)
        for i in range(8):
            q.tube((x+.094*(-1)**i,.284,.307+.164*i),(x-.094*(-1)**i,.284,.471+.164*i),.01,'Čelik',n=4)
        q.block(x,.089,1.61,.304,.477,.072,'Gvožđe')
        for i in (-1,1):
            a = (x+.075*i,-.105,1.604)
            b = (x+.075*i-.108*s,-.148,1.449)
            q.tube(a,b,.057,'Gvožđe',.08,7)
            q.tube(b,(b[0]-.018*s,b[1]-.012,1.427),.068,'Topla lampa',n=7)
        lamp('Džez • reflektor',xyz(*q.point(1.724*s,-.187,1.4)),20.,.257,
             'ff9344' if s<0 else '63c5ff',xyz(*q.point(.568*s,0,.476)))
    lamp('Džez • front',xyz(*q.point(.12,-1.25,1.467)),30.,.43,'ffdfac')
    for j,(x,d,t,cloth) in enumerate(((-1.49,-.091,.33,'Platno'),(-.56,.146,.12,'ba4e34'),
                                      (-.166,-.233,.27,'Platno'),(.476,-.148,-.123,'e4a62d'),
                                      (1.375,.106,-.285,'63b59a'))):
        b = Plot(q,x,d,.246,t,1.174)
        skin = ('885139','d28c63','9d5936','ce8261','e3a878')[j]
        for s in (-1,1):
            b.tube((s*.061,-.016*s,.017),(s*.024,0,.227),.023,'272536',.031,5)
            b.tube((.054*s,-.018,.357),(.093*s,-.078,.276),.021,cloth,n=5)
            b.tube((.093*s,-.078,.276),(.057*s,-.16,.353 if j==2 else .298),.017,skin,n=5)
        b.vertical(0,0,.201,.374,.051,cloth,.069,7)
        b.vertical(0,-.014,.372,.473,.04,skin,.048,7)
        b.vertical(0,-.014,.439,.482,.05,'402823',.041,7)
        if j in (0,2,4):
            lathe(b,0,-.011,[(.447,.101),(.455,.087),(.456,.055),(.498,.044)],'Platno' if j!=2 else '272536',10)
        if j==0:  # upright bass
            b.vertical(.079,-.104,.0,.634,.018,'Drvo',n=5)
            lathe(b,.079,-.108,[(.04,.021),(.065,.082),(.136,.093),(.204,.046),
                               (.259,.071),(.32,.052),(.335,.011)],'Crveni lak',9)
            b.tube((.079,-.205,.077),(.081,-.129,.615),.009,'Platno',n=4)
            b.vertical(.079,-.104,.606,.664,.032,'Drvo',n=6)
        elif j==1:  # kit and brass cymbals
            for s in (-1,1):
                b.vertical(.163*s,-.17,0.,.384+.05*s,.007,'Čelik',n=4)
                b.vertical(.163*s,-.17,.381+.05*s,.417+.05*s,.102,'Mesing',.023,10)
                b.vertical(.093*s,-.158,.164,.257,.057,'Crveni lak',n=8)
                b.vertical(.093*s,-.158,.253,.268,.059,'Platno',n=8)
            b.tube((0,-.08,.112),(0,-.23,.112),.114,'Crveni lak',n=12)
            b.tube((0,-.23,.112),(0,-.242,.112),.103,'Platno',n=12)
        elif j in (2,3):
            start = (0,-.058,.402)
            for k,end in enumerate([(.037,-.162,.36),(.095,-.273,.374),(.129,-.349,.392)] if j==2 else
                                   [(.04,-.103,.342),(.104,-.164,.172),(.141,-.207,.239)]):
                b.tube(start,end,.013 if k<2 else .024,'Mesing',(.013,.021,.061)[k],n=8)
                start = end
            b.tube(start,(start[0]+.006,start[1]-.008,start[2]+.008),.049,'Bronza',n=8)
        else:  # keys
            b.block(0,-.146,.252,.4,.142,.081,'Crveni lak')
            b.block(0,-.135,.301,.39,.093,.021,'Platno')
            for s in (-1,1):
                b.tube((.17*s,-.144,0),(-.17*s,-.144,.25),.013,'Gvožđe',n=4)
    p.draw('Džez u rovu',0,0,0)
    guests = Random(259)
    crowd = []
    for i in range(18):
        for j in range(3):
            if guests.random()>.812:
                continue
            u = 10.174+.311*i+guests.uniform(-.092,.092)
            v = 2.816+.418*j+guests.uniform(-.137,.137)-.105*(u-13.)
            x,d = uz(*JZ,u,v,zapad)
            crowd.append((x,d,teren(x,d)+.011,1+int(guests.random()<.32)))
    strollers('Publika',443,crowd,odeca,.385)


dzez()
group('20  •  Ljudi i svetla')
p = city_parts()
svetla = []


def kandelaber(x, d, z, h=1.35, watts=0., tone='Topla lampa', tint='ffc47c'):
    """A slender post with an opal head."""
    lathe(p,x,d,[(z,.05),(z+.08,.045),(z+.1,.024),(z+h-.1,.016)],'Gvožđe',6)
    lathe(p,x,d,[(z+h-.12,.026),(z+h-.08,.058),(z+h,.078),(z+h+.06,.058),(z+h+.085,.02)],tone,8)
    if watts:
        svetla.append((x,d,z+h,watts,tint))


for i,(x,d) in enumerate(krivulja(glavna,3)[1:]):
    kandelaber(x+(1.15 if i%2 else -1.15),d+.1,0.,1.4,24. if i%2 == 0 else 0.,'Beli LED','fff0dc')
for i,(x,d) in enumerate(krivulja(ka_beogradskoj,2)[1:-1]):
    kandelaber(x,d-.85,0.,1.3,20. if i%2 == 0 else 0.,'Beli LED','fff0dc')
for line in (ka_sceni,uz_arsenal):
    for i,(x,d) in enumerate(krivulja(line,2)[2:-1]):
        kandelaber(x,d+.75,0.,1.3,18. if i%2 == 0 and x > -23. else 0.,'Beli LED','fff0dc')
for i in range(6):
    for s in (-1,1):
        x, d, z = prelaz.point(s*1.38,(i+.5)*duzina/6)
        kandelaber(x,d,.1,1.25,14. if (i+(s > 0))%3 == 0 else 0.)
for i in range(18):
    x = -25.+3.*i
    kandelaber(x,jug(x)+.5,0.,1.3,17. if i%2 == 0 else 0.)
for u,v in ((-4.6,-4.9),(4.6,-4.9),(-4.8,.4),(4.9,.2),(-2.2,4.9),(2.3,4.9)):
    x, d, z = na_trgu(u,v)
    kandelaber(x,d,z,1.4,22.)
for k,i in enumerate(range(5,len(ulica)-4,4)):
    (a,b),(c,e) = ulica[i], ulica[i+1]
    n, o = hypot(c-a,e-b), 1.5 if k%2 else -1.5
    kandelaber(a-(e-b)/n*o,b+(c-a)/n*o,.07,2.1,46. if k%2 == 0 or k in (5,7) else 0.)
for k,(x,d) in enumerate(krivulja(setaliste[::6],1)[2:-1]):
    kandelaber(x+.5,d+.55,teren(x+.5,d+.55),1.3,16. if k in (1,3,5,8) else 0.)
p.draw('Svetiljke',0,0,0)
for x,d,z,watts,tint in svetla:
    lamp('Niš • svetiljka',xyz(x,d,z),watts,.1,tint)


def reflektor(name, a, b, watts, size=.35, tint='ffd3a0', spread=150.):
    """A floodlight at a that points to b."""
    ob = lamp(name+' • reflektor',xyz(*a),watts,size,tint,xyz(*b))
    ob.visible_camera, ob.data.spread = False, radians(spread)


for u in (-3.,0.,3.):
    reflektor('Stambol kapija',kapija.point(u,-4.6,.2),kapija.point(u*.9,-2.2,2.2),70.)
lamp('Stambol kapija • prolaz',xyz(*kapija.point(0,-2.05,1.5)),26.,.2,'ffb765')
for u in (-1.6,1.6):
    reflektor('Bali-begova džamija',bali_beg.point(u,-4.4,.2),bali_beg.point(u*.5,-1.,1.8),42.)
reflektor('Beogradska kapija',kapija_b.point(1.71,-3.32,.398),kapija_b.point(.23,-1.1,1.1),58.)
for offset in (5.8,8.7,16.43,18.17):
    x, d = uz(*JZ,offset,3.18,zapad)
    a, b = uz(*JZ,offset,0.,zapad)
    reflektor('Bedem',(x,d,-.72),(a,b,.75),23.,.6,spread=74.)
for i,w in ((1,34.),(3,30.)):
    # The faces of the south-western and the north-western bastion.
    q = B_JZ if i == 1 else B_SZ
    (a,b),(c,e) = q[2], q[3]
    x, d, k = (a+c)/2, (b+e)/2, hypot(c-a,e-b)
    reflektor('Bastion',(x-(e-b)/k*4.2,d+(c-a)/k*4.2,-.6 if i == 3 else .2),(x,d,.7),w,.6,spread=74.)

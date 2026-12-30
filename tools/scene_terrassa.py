"""Terrassa. The Masia Freixa in the Parc de Sant Jordi, looking north-north-east (bearing about 17 degrees).

Nine parabolic arches of the south porch face the viewer, the west porch turns towards the evening sun and the tower stands
at the north-east corner. Behind the house the Rambla d'Ègara swings past the Vapor Aymerich with its field of brick vaults
and climbs towards Sant Llorenç del Munt with the table of La Mola and, left of it, Montcau. To the right stand the Torre
del Palau, the cathedral, the three churches of Ègara and, above the green Vallparadís ravine, the castle.

Drawn nearer the middle than a viewer a kilometre south of the house would see them: the mill by some 10 degrees, the Torre
del Palau and the cathedral by 17, Ègara, the castle and the ravine by 9. The Rambla really runs 340 m east of the park.
Montserrat lies far outside the picture, a quarter turn to the left.
"""
from math import atan2, cos, degrees, floor, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, surface

pitch, target = 16., 5.
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
skyline = .403


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Calç','f0e9db','ded2bd',.82,.012), ('Calç vella','ebe1cc','cfc1a6',.84,.014), ('Trencadís','efe9dc','cfccc2',.4,.01), ('Pedra','cdbd9f','a49275',.85,.014),
        ('Terracota','b98062','93593f',.75,.008), ('Vorada','d9cdb6','b7a88e',.85,.012), ('Sorra','dcc597','bfa170',.92,.012), ('Sorra clara','e6d4ab','cbb182',.92,.012),
        ('Voravia','cbc1b2','aa9f90',.86,.012), ('Asfalt','6c6a6e','525056',.88,.012), ('Asfalt clar','85817f','6b6868',.88,.012), ('Gespa','87a04c','5e7c38',.95,.02),
        ('Gespa seca','a4aa58','7d8c42',.95,.02), ('Terra','8a6242','5d3f2b',.95,.02), ('Totxo','b5623f','8d4329',.86,.016), ('Totxo clar','cb8156','a45d3a',.86,.016),
        ('Totxo fosc','8f452f','662c20',.86,.016), ('Volta','b0694b','874632',.84,.02), ('Volta clara','d6a281','b5765a',.84,.02), ('Terrat','bd6f4d','965236',.84,.014),
        ('Teula','c26c44','964a2f',.82,.02), ('Teula clara','d48a5c','ab623d',.82,.02), ('Estuc crema','eedab2','d2b98c',.84,.012), ('Estuc ocre','deb06c','bd8c4c',.84,.012),
        ('Estuc blanc','efe7d8','d3c8b4',.84,.012), ('Estuc rosa','dda586','bd8163',.84,.012), ('Estuc gris','c9c2b5','a59d8f',.84,.012), ('Escorça','84694e','55412f',.9,.03),
        ('Escorça clara','b3a58a','857660',.9,.03), ('Tronc','8d7253','5f4934',.92,.04), ('Marbre','e9e3d6','c9c0b0',.6,.008), ('Roca 0','a8977d','7a6a55',.92,.05), ('Roca 1','c0ad8e','8c7a62',.92,.05), ('Fusta','8a5a3a','5c3823',.7,.01), ('Fusta fosca','4b3226','31201a',.7,.01)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone in (
        ('Blanc','f7f3ea'), ('Vermell','c8372b'), ('Blau','2f69a8'), ('Blau clar','7db2d6'), ('Marí','27374f'), ('Verd','3c7d52'), ('Groc','f0c140'), ('Taronja','e67b2e'), ('Rosa','dd7f97'),
        ('Lila','9c8cc4'), ('Gris','b6b4ae'), ('Gris fosc','5f6166'), ('Beix','d9c8a6'), ('Pell','d9a07a'), ('Pell fosca','a56d49'), ('Cabell','392a22'), ('Cabell clar','a67f50'),
        ('Goma','29292d'), ('Persiana','6f8a6d'), ('Bronze','6d5a3e'), ('Ombra','3a302a')):
    surface(name,tone,.6)
surface('Ferro','30353a',.42,.4)
surface('Ferro blanc','eceae2',.5,.1)
surface('Zinc','aeb2b4',.35,.5)
surface('Zinc blau','7f9aa6',.4,.35)
surface('Vidre fosc','2c3a46',.16,.35)
surface('Fanal','ffd693',.32,glow=6.)
surface('Pilot','ff4030',.32,glow=3.)
surface('Lumbre','ffc27a',.4,glow=2.6)

vidres = []
for i,(tone,shade,tint,gain) in enumerate((
        ('5b7488','35485a','986549',.02), ('66747e','37404d','c78747',.05), ('4e6274','2d3445','ffc065',.6),
        ('4c4b4e','232329','ffbe73',1.6), ('5a4c43','2c2428','ef9340',1.2), ('67605c','2d2b32','ffd291',2.1))):
    vidres.append('Vidre %d'%i)
    bs = surface(vidres[-1],tone,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Palmera',('2d4a33','3d6238','54752f','708c3a','8aa647','a9ba58','c3cf78')),
        ('Pi',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Alzina',('22382a','2e4a30','3d5d38','4f7142','64864e','7d9b5e','9bb277')),
        ('Plàtan',('33512c','456632','587c39','6f9144','88a653','a3bb62','bdcc78')),
        ('Xiprer',('1c3323','27442b','345533','436639','547643','698c51','809f61')),
        ('Roser',('2f4a2a','3f5f31','517439','678943','7f9d50','98b061','b3c177'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3344a','ee7f94','f6c2c4','f7efe0','f2b84a','e2572f','b8406f')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidre(rng, warm=False):
    return vidres[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def smooth(points, step, closed=False):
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


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def anticlockwise(loop):
    area = sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(loop,loop[1:]+loop[:1]))
    return loop if area > 0 else loop[::-1]


def outward(loop, r):
    """The loop moved r metres outwards."""
    out = []
    for p,q,s in zip(loop[-1:]+loop[:-1],loop,loop[1:]+loop[:1]):
        a, b = s[0]-p[0], s[1]-p[1]
        n = hypot(a,b) or 1.
        out.append((q[0]+r*b/n,q[1]-r*a/n))
    return out


def slab(f, loop, z, mat, drop=.1):
    """A flat piece of ground with a short upright edge."""
    f.face([(x,d,z) for x,d in loop],mat)
    for (x,d),(u,v) in zip(loop,loop[1:]+loop[:1]):
        f.face([(x,d,z-drop),(u,v,z-drop),(u,v,z),(x,d,z)],mat)


def ribbon(f, line, a, b, z, mat):
    """The strip between two offsets of a sampled line."""
    for p,q in zip(line,line[1:]):
        (x,d),(u,v),(s,t),(g,h) = beside(p,b),beside(q,b),beside(q,a),beside(p,a)
        f.face([(x,d,z),(u,v,z),(s,t,z),(g,h,z)],mat)


def camera_plan(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def distance(line, x, d):
    """Metres from places (arrays) to a polyline."""
    best = np.full(np.broadcast(x,d).shape,1e9)
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((x-p[0])*u+(d-p[1])*v)/max(1e-9,u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(x-p[0]-t*u,d-p[1]-t*v))
    return best


def within(loop, x, d):
    """Metres to the edge of a closed loop, positive inside."""
    inside = np.zeros(np.broadcast(x,d).shape,bool)
    for p,q in zip(loop,loop[1:]+loop[:1]):
        if p[1] != q[1]:
            inside ^= ((p[1] > d) != (q[1] > d)) & (x < p[0]+(q[0]-p[0])*(d-p[1])/(q[1]-p[1]))
    return np.where(inside,1.,-1.)*distance(loop+loop[:1],x,d)


# --- Masia Freixa ------------------------------------------------------------------------------

terra = .06                                       # the paths of the park
masia = Frame('Masia • murs',.5,-.4,terra+.14,11.5)
ample, fons = 14., 8.4                            # nine bays to the south, five to the west
tram_s, tram_o = ample/9., fons/5.


def onada(t):
    """The scalloped crest of the porches: one low wave over every bay."""
    s = 2.*(t-floor(t))-1.
    return 1.-s*s


def coberta(u, v):
    """The roof of the ground floor. The waves of the south porch and of the west porch meet in a valley."""
    a, b = max(0.,v), max(0.,u+7.)
    w = min(1.,max(0.,(b-a)/1.2+.5))
    w = w*w*(3.-2.*w)
    return 2.34+.24*min(a,b,2.4)/2.4+.31*(w*onada((min(6.999,max(-7.,u))+7.)/tram_s)+(1.-w)*onada(min(4.9999,a/tram_o)))


def parabola(w, h, n=8, z=0.):
    """Points of a parabolic opening from the left foot to the right one."""
    return [(.5*w*s,z+h*(1.-s*s)) for s in (2.*i/n-1. for i in range(n+1))]


def grown(curve, r):
    """The curve moved r metres outwards."""
    out = []
    for i,(x,z) in enumerate(curve):
        (a,b),(c,e) = curve[max(0,i-1)],curve[min(len(curve)-1,i+1)]
        n = hypot(c-a,e-b)
        out.append((x-r*(e-b)/n,z+r*(c-a)/n))
    return out


def motllura(f, x, curve, r, out, mat='Calç'):
    """A raised band round an opening."""
    rim = grown(curve,r)
    for (a,b),(c,e),(p,q),(s,t) in zip(curve,curve[1:],rim,rim[1:]):
        f.face([(x+a,-out,b),(x+c,-out,e),(x+s,-out,t),(x+p,-out,q)],mat)
        f.face([(x+p,-out,q),(x+s,-out,t),(x+s,0.,t),(x+p,0.,q)],mat)
        f.face([(x+a,0.,b),(x+c,0.,e),(x+c,-out,e),(x+a,-out,b)],mat)


def finestra(f, x, z, w, h, glass, frame='Fusta fosca', band=.07, door=False):
    """A parabolic window with its joinery and a white moulding."""
    curve = parabola(w,h,10,z)
    f.face([(x+a,-.012,b) for a,b in curve],glass)
    inner = [(.86*a,z+(b-z)*.9) for a,b in curve]
    for (a,b),(c,e),(p,q),(s,t) in zip(curve,curve[1:],inner,inner[1:]):
        f.face([(x+a,-.03,b),(x+c,-.03,e),(x+s,-.03,t),(x+p,-.03,q)][::-1],frame)
    f.box(x,-.03,z+.46*h,.035,.03,.9*h,frame)
    f.box(x,-.03,z+(.62 if door else .42)*h,w*(.6 if door else .74),.03,.035,frame)
    f.box(x,-.03,z+.02,w*.98,.035,.05,frame)
    if band:
        motllura(f,x,curve,band,.05)
    if not door:
        f.box(x,-.05,z-.03,w+.22,.12,.06,'Calç')


def arcada(f, width, n, thick=.3, h=1.98, mat='Calç'):
    """The outer wall of a porch: slender piers, parabolic openings and a wavy crest."""
    bay = width/n
    a = .378*bay
    cuts = [-.5*bay]+[a*k/8. for k in range(-8,9)]+[.5*bay]
    for i in range(n):
        m = (i+.5)*bay
        for s,t in zip(cuts,cuts[1:]):
            low = [h*(1.-(x/a)**2) if abs(x) < a else 0. for x in (s,t)]
            top = [2.34+.31*(1.-(2.*x/bay)**2) for x in (s,t)]
            p, q = m+s, m+t
            f.face([(p,0.,low[0]),(q,0.,low[1]),(q,0.,top[1]),(p,0.,top[0])],mat)
            f.face([(q,thick,low[1]),(p,thick,low[0]),(p,thick,top[0]),(q,thick,top[1])],mat)
            if abs(s+t) < 2.*a:
                f.face([(p,0.,low[0]),(p,thick,low[0]),(q,thick,low[1]),(q,0.,low[1])],mat)
        motllura(f,m,parabola(2.*a,h,16),.085,.05,mat)
        # A vault runs from every arch to the wall of the house.
        curve = parabola(2.12*a,h+.04,10)
        for (p,b),(q,e) in zip(curve,curve[1:]):
            f.face([(m+p,thick,b),(m+p,1.68,b*.97),(m+q,1.68,e*.97),(m+q,thick,e)],'Calç vella') if min(b,e) > 1.1 else None


def grid(name, us, vs, height, mat, skip=None):
    """A smooth roof over the lattice us x vs of the house."""
    n, points = len(vs), [masia.p(u,v,height(u,v)) for u in us for v in vs]
    faces = [(i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1) for i in range(len(us)-1) for j in range(n-1)
             if not (skip and skip(.5*(us[i]+us[i+1]),.5*(vs[j]+vs[j+1])))]
    mesh(name,points,faces,[mat],True)


def gira(name, f, profile, mat, n=24):
    """A smooth turned body from (z, radius) pairs."""
    points = [f.p(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for z,r in profile for i in range(n)]
    faces = [(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for j in range(len(profile)-1) for i in range(n)]
    faces.append(tuple(range(len(points)-n,len(points))))
    mesh(name,points,faces,[mat],True)


def cupula(name, f, z, r, h, n=24, mat='Trencadís'):
    """A parabolic dome with a small finial."""
    gira(name,f,[(z,r*1.1),(z+.05,r*1.12),(z+.08,r*1.04)]+[(z+.08+h*t,r*sqrt(1.-t)) for t in (0.,.12,.26,.42,.58,.74,.87,.96)]+[(z+.08+.995*h,.05*r)],mat,n)
    f.tube((0.,0.,z+h),(0.,0.,z+h+.34*r),.1*r,'Calç',.03*r,8)
    f.lump(0.,0.,z+h+.4*r,.1*r,.1*r,.11*r,'Calç',n=8,bands=4)


def porxos():
    """The two porches, the floor, the wavy roof and the rooms behind."""
    f = masia
    f.box(0.,fons/2,-.08,ample+.9,fons+.9,.14,'Pedra')
    f.box(0.,fons/2,-.012,ample+.6,fons+.6,.024,'Terracota')
    for i in range(3):
        f.box(0.,-.5-.24*i,-.07-.04*i,2.3+.2*i,.3,.14,'Pedra')
    sud, oest, est, nord = f.child(-7.,0.), f.child(-7.,fons,0.,-90.), f.child(7.,0.,0.,90.), f.child(7.,fons,0.,180.)
    arcada(sud,ample,9)
    arcada(oest,fons,5)
    arcada(est,1.7,1,h=1.9)
    # The walls inside, with doors that stand open to lit rooms.
    f.box(.85,1.76,1.2,12.3,.12,2.4,'Calç vella')
    f.box(-5.24,5.05,1.2,.12,6.7,2.4,'Calç vella')
    inner = f.child(0.,1.7)
    for i,u in enumerate((-4.2,-2.55,-.95,0.6,2.2,3.8,5.5)):
        wide = i == 2 or i == 3
        finestra(inner,u,.0 if i%2 or wide else .5,.92 if wide else .74,1.72 if wide else 1.5 if i%2 else .96,vidres[(5,3,5,3,4,5,3)[i]],door=bool(i%2 or wide))
    side = f.child(-5.3,fons,0.,-90.)
    for i,u in enumerate((1.1,2.8,4.4,6.)):
        finestra(side,u,0. if i%2 else .5,.74,1.5 if i%2 else .96,vidres[(3,5,4,5)[i]],door=bool(i%2))
    est.box(5.05,.15,1.2,6.7,.3,2.4,'Calç')
    nord.box(5.9,.15,1.2,11.8,.3,2.4,'Calç')
    for u in (2.6,6.8):
        finestra(est,u,.6,.8,1.2,vidres[2])
    for u in (3.,5.,7.,10.):
        finestra(nord,u,.6,.8,1.2,vidres[3])
    us = [-7.14+14.28*i/108. for i in range(109)]
    vs = [-.14]+[fons*j/40. for j in range(41)]+[fons+.14]
    inside = lambda u,v: -3.7 < u < 3.8 and 2.9 < v < 6.1 or 5.1 < u < 6.5 and 6.8 < v < 8.2
    grid('Masia • coberta dels porxos',us,vs,lambda u,v: coberta(u,v)+.1,'Trencadís',inside)
    # The lip of the roof follows the wave along all four sides.
    lip = f.child(name='Masia • ràfecs')
    edge = [(u,-.14) for u in us]+[(7.14,v) for v in vs[1:]]+[(u,fons+.14) for u in us[::-1][1:]]+[(-7.14,v) for v in vs[::-1][1:]]
    for (a,b),(c,e) in zip(edge,edge[1:]):
        p, q = coberta(a,b), coberta(c,e)
        s, t = [(min(7.,max(-7.,x)),min(fons,max(0.,y))) for x,y in ((a,b),(c,e))]
        lip.face([(a,b,p),(c,e,q),(c,e,q+.1),(a,b,p+.1)],'Calç')
        lip.face([(*s,p),(*t,q),(c,e,q),(a,b,p)],'Calç')


def cos_central():
    """The storey that rises out of the porch roofs, with ten windows under three waves."""
    x0, x1, v0, v1 = -3.95, 4.1, 2.5, 6.5
    f, span = masia, (x1-x0)/3.
    def crest(u):
        return 4.02+.8*onada(min(2.9999,max(0.,(u-x0)/span)))
    us = [x0+(x1-x0)*i/36. for i in range(37)]
    for v,flip in ((v0,1),(v1,-1)):
        for a,b in zip(us,us[1:]):
            f.face([(a,v,2.4),(b,v,2.4),(b,v,crest(b)),(a,v,crest(a))][::flip],'Calç')
    for x,turn in ((x0,-90.),(x1,90.)):
        g = f.child(x,.5*(v0+v1),0.,turn)
        g.face([(-2.,0.,2.4),(2.,0.,2.4),(2.,0.,4.02),(-2.,0.,4.02)],'Calç')
        for u in (-.95,.95):
            finestra(g,u,2.86,.72,1.02,vidres[3 if u > 0 else 2])
    for i in range(3):
        x = x0+span*(i+.5)
        finestra(f.child(x,v0),0.,2.92,.98,1.36,vidres[(5,3,4)[i]])
        finestra(f.child(-x+x0+x1,v1,0.,180.),0.,2.92,.98,1.36,vidres[2])
    wide = [x0-.16+(x1-x0+.32)*i/54. for i in range(55)]
    deep = [v0-.2,v0,v0+1.,v0+2.,v0+3.,v1,v1+.2]
    grid('Masia • tres onades',wide,deep,lambda u,v: crest(u)+.1,'Trencadís')
    lip = f.child(name='Masia • ràfecs')
    for v,out,flip in ((v0,-.2,1),(v1,.2,-1)):
        for a,b in zip(wide,wide[1:]):
            lip.face([(a,v+out,crest(a)),(b,v+out,crest(b)),(b,v+out,crest(b)+.1),(a,v+out,crest(a)+.1)][::flip],'Calç')
            lip.face([(a,v,crest(a)),(b,v,crest(b)),(b,v+out,crest(b)),(a,v+out,crest(a))][::flip],'Calç')
    for x,flip in ((wide[0],1),(wide[-1],-1)):
        lip.face([(x,v1+.2,4.02),(x,v0-.2,4.02),(x,v0-.2,4.12),(x,v1+.2,4.12)][::flip],'Calç')


def torre():
    """The tower at the north-east corner: a square foot, an octagon, a lookout with a balcony and a dome."""
    f = masia.child(5.75,7.35,name='Masia • torre')
    r = .92
    f.box(0.,0.,1.95,2.*r,2.*r,3.9,'Calç')
    f.box(0.,0.,3.93,2.*r+.16,2.*r+.16,.1,'Calç')
    oct = f.child(turn=22.5)
    k = 1./cos(pi/8.)
    oct.tube((0.,0.,3.9),(0.,0.,7.),r*k*.97,'Calç',r*k*.93,8)
    for z,out in ((5.36,.07),(6.98,.14)):
        oct.tube((0.,0.,z),(0.,0.,z+.09),(r+out)*k,'Calç',(r+out)*k,8)
    for side in range(4):
        g = f.child(turn=90.*side).child(0.,-r)
        finestra(g,0.,2.95,.6,.76,vidres[(3,2,0,1)[side]],band=.05)
    for side in range(8):
        g = f.child(turn=45.*side).child(0.,-.95*r)
        finestra(g,0.,4.22,.36,.88,vidres[(3,4,2,3,0,2,3,1)[side]],band=.045)
        h = f.child(turn=45.*side).child(0.,-.93*r)
        finestra(h,0.,5.62,.46,1.16,'Lumbre' if side%2 == 0 else vidres[5],band=.05)
    # The balcony of the lookout.
    gira('Masia • balcó',f,[(5.28,r*.98),(5.4,r*1.34),(5.45,r*1.5),(5.52,r*1.5)],'Calç',24)
    for i in range(24):
        a, b = 2.*pi*i/24., 2.*pi*(i+1)/24.
        p, q = [(1.45*r*cos(t),1.45*r*sin(t)) for t in (a,b)]
        f.tube((*p,5.5),(*p,5.94),.013,'Ferro',n=4)
        f.tube((*p,5.94),(*q,5.94),.02,'Ferro',n=5)
    cupula('Masia • cúpula de la torre',f,7.04,r*1.02,1.5)


def rotonda():
    """The round room on the east side and the small domes on the roofs."""
    f = masia.child(7.,4.3,name='Masia • rotonda')
    gira('Masia • mur de la rotonda',f,[(0.,1.3),(3.75,1.3)],'Calç',32)
    for z in (2.42,3.68):
        gira('Masia • cornisa de la rotonda',f,[(z,1.3),(z,1.4),(z+.09,1.4),(z+.09,1.3)],'Calç',32)
    for i in range(7):
        g = f.child(turn=-54.+36.*i).child(0.,-1.3)
        finestra(g,0.,2.68,.42,.82,vidres[(3,2,5,3,2,4,1)[i]],band=.045)
        finestra(g,0.,.7,.5,1.2,vidres[(2,4,3,1,3,2,0)[i]],band=.05)
    cupula('Masia • cúpula de la rotonda',f,3.78,1.3,.86,32)
    for i,(u,v,s) in enumerate(((-6.1,.95,.3),(6.05,.95,.3),(-6.1,7.4,.3),(4.9,2.1,.24))):
        g = masia.child(u,v,coberta(u,v)+.02,name='Masia • torre')
        gira('Masia • cupulí %d'%i,g,[(0.,s*.8),(.36,s*.78)],'Calç',14)
        cupula('Masia • cúpula petita %d'%i,g,.36,s*.86,s*1.15,14)


# --- Trees -----------------------------------------------------------------------------------

def palmera(f, h, rng, size=1.6, thick=.15, count=40):
    """A Canary palm: a stout trunk, a pineapple of old stubs and a round head of arching fronds."""
    lean, side = rng.uniform(0.,.04)*h, rng.uniform(0.,2.*pi)
    a, b = lean*cos(side), lean*sin(side)
    f.tube((0.,0.,-.04),(0.,0.,.16),thick*1.6,'Tronc',thick*1.15,9)
    f.tube((0.,0.,.14),(a,b,h),thick*1.1,'Tronc',thick,9)
    crown = f.child(a,b,h,degrees(rng.uniform(0.,2.*pi)),name='Crown clusters • palmeres')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,.02,thick*1.9,thick*1.9,thick*2.1,'Fusta',rng,n=8)
    for i in range(count):
        y = (i+.5)/count                                   # from the oldest frond to the upright heart
        turn = 2.39996*i+rng.uniform(-.14,.14)
        rise = radians(-26.+112.*y**.8+rng.gauss(0.,4.))
        bend = radians(78.-24.*y+rng.uniform(-9.,9.))
        length = size*(.84+.26*sin(pi*min(1.,1.1*y)))*rng.uniform(.9,1.08)
        ca, sa = cos(turn), sin(turn)
        q, z, spine, steps = 0., 0., [], 7
        for j in range(steps+1):
            t = j/steps
            e = rise-bend*t**1.3
            spine.append((q,z,e,t))
            q, z = q+length/steps*cos(e-bend*.5/steps), z+length/steps*sin(e-bend*.5/steps)
        tone = 1.+3.4*y+rng.uniform(-.7,.9)
        for (q0,z0,e,t),(q1,z1,_,t1) in zip(spine,spine[1:]):
            w = length*.2*sin(pi*(.14+.8*(t+t1)/2))**.8
            ahead, lift = w*(.5+.75*t), w*(.34*y-.36)
            for s in (-1,1):
                tip = q1+ahead*cos(e)-lift*sin(e), z1+ahead*sin(e)+lift*cos(e)
                p, o = (q0*ca,q0*sa,z0), (q1*ca,q1*sa,z1)
                v = (tip[0]*ca-s*w*sa,tip[0]*sa+s*w*ca,tip[1])
                mat = 'Palmera %d'%max(0,min(6,int(tone+(.5 if s > 0 else 0.)+.9*t)))
                crown.face((p,o,v) if s > 0 else (o,p,v),mat)
    crown.finish_crown(first)


def pi_pinyer(f, h, r, rng, count=13):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    lean = rng.uniform(.02,.1)*h
    fork = (lean*.5,0.,.58*h)
    f.tube((0.,0.,-.04),fork,.034*h**.8,'Escorça',.024*h**.8,n=7)
    for i in range(5):
        a = 1.26*i+rng.random()
        f.tube(fork,(lean+.56*r*cos(a),.56*r*sin(a),.82*h),.018*h**.8,'Escorça',.008*h**.8,n=4)
    crown = f.child(lean,0.,0.,name='Pinus pinea • parc')
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.74*sqrt((i+.2)/count)
        s = r*rng.uniform(.32,.42)
        crown.spray(q*cos(a),q*sin(a),h*(.91-.07*(q/r)**2)+rng.uniform(-.02,.02)*h,s,s,s*.5,'Pi %d'%rng.choice((2,3,3,4)),rng,n=7,close=True)
    crown.finish_crown(first)


def xiprer(f, h, rng):
    f.tube((0.,0.,-.03),(0.,0.,.3*h),.026*h,'Escorça',.018*h,n=5)
    crown = f.child(name='Crown clusters • xiprers')
    first = len(crown.parts.faces)
    for i in range(6):
        s = h*(.115-.014*i)
        crown.spray(.01*h*sin(2.*i),0.,h*(.18+.144*i),s,s,.13*h,'Xiprer %d'%(1+(i+rng.randint(0,2))%4),rng,n=5)
    crown.finish_crown(first)


def arbre(f, h, r, rng, family='Plàtan', count=9, name='Crown clusters • arbres', flat=.8, bark='Escorça clara', close=False):
    """A broadleaf tree: a forked trunk under a crown of sprays."""
    lean = rng.uniform(-.03,.03)*h
    fork = (lean,0.,.46*h)
    f.tube((0.,0.,-.04),fork,.024*h**.9+.012,bark,.018*h**.9,n=6)
    middle = h-r*flat*.86
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube(fork,(lean+.4*r*cos(a),.4*r*sin(a),middle),.014*h**.9,bark,.006*h**.9,n=4)
    crown = f.child(lean,0.,0.,name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.15)/count)
        s = r*rng.uniform(.4,.52)
        crown.spray(q*cos(a),q*sin(a),middle+(.34*r-.72*q)*flat+rng.uniform(-.06,.06)*r,s,s,s*flat*1.05,'%s %d'%(family,rng.choice((2,2,3,3,4))),rng,n=6,close=close)
    crown.finish_crown(first)


# --- Park ------------------------------------------------------------------------------------

rambla = [(13.,-68.),(13.1,-44.),(13.2,-24.),(13.2,-8.),(12.4,3.4),(10.2,11.2),(4.8,16.2),(-1.6,19.6),(-5.7,25.6),(-7.4,35.),(-8.4,49.),(-9.4,69.),(-10.6,98.)]
carrer = [(-11.6,-68.),(-12.,-42.),(-13.,-24.),(-14.4,-6.),(-15.6,9.),(-16.2,20.)]
via, ponent = smooth(rambla,.8), smooth(carrer,.8)
near = [p for p in via if p[1] < 20.]
tanca = anticlockwise([beside(p,-3.3) for p in near if p[1] > -41.4 and p[0] > -1.]+[(-5.6,16.4),(-13.4,14.8)]+[beside(p,2.45) for p in ponent[::-1] if -41.4 < p[1] < 13.6])

estany_at, roser_at, glorieta_at, jordi_at, jocs_at, petanca_at = (-6.4,-19.2), (6.,-19.4), (.45,-10.6), (.2,-18.4), (-6.2,-35.4), (5.7,-35.4)
camins = [(smooth(line,.5),r) for line,r in (
    ([(.7,-43.),(.3,-37.6),(-1.1,-31.6),(-.9,-26.2),(.1,-20.)],.95),        # from the gate in the south
    ([(-1.,-17.),(-3.5,-14.),(-4.1,-10.4),(-2.9,-6.2),(-1.1,-1.6)],.66),    # both ways round the bandstand
    ([(1.5,-17.),(4.2,-14.),(5.,-10.4),(4.1,-6.),(2.4,-1.2)],.66),
    ([(.2,-17.),(.4,-12.)],.48),
    ([(-2.1,-19.2),(-3.1,-22.8),(-6.,-24.),(-8.8,-22.6),(-9.5,-19.2),(-8.7,-15.8),(-6.1,-14.4),(-3.7,-13.4)],.46),
    ([(-12.,-30.8),(-6.,-29.2),(-1.,-28.4),(4.6,-29.2),(10.6,-27.4)],.56),
    ([(2.4,-18.6),(3.6,-19.)],.55), ([(6.1,-22.),(6.3,-28.6)],.46), ([(-6.2,-29.4),(-6.4,-33.6)],.46), ([(5.6,-29.4),(5.7,-34.)],.46),
    ([(-4.,-9.6),(-7.4,-8.2),(-9.8,-5.4),(-10.2,-1.)],.52), ([(4.9,-9.4),(7.2,-8.4),(10.4,-7.6)],.52))]
rotllanes = [(*jordi_at,2.5,2.5), (*glorieta_at,1.8,1.8), (*roser_at,2.75,2.75), (*estany_at,2.5,1.75), (-5.2,-20.3,1.6,1.3), (-9.5,1.4,1.9,3.2), (*jocs_at,2.9,2.1),
             (*camera_plan(masia,7.,4.3),2.3,2.3)]


def camp(x, d):
    """Metres from the lawns to the nearest path, negative on the paths and outside the park."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s = within(tanca,x,d)-.32
    for line,r in camins:
        s = np.minimum(s,distance(line,x,d)-r)
    for a,b,p,q in rotllanes:
        s = np.minimum(s,(np.hypot((x-a)/p,(d-b)/q)-1.)*min(p,q))
    s = np.minimum(s,np.maximum(abs(x-petanca_at[0])-2.4,abs(d-petanca_at[1])-1.2))
    c, n = cos(radians(11.5)), sin(radians(11.5))
    u, v = (x-.5)*c+(d+.4)*n, (d+.4)*c-(x-.5)*n
    return np.minimum(s,np.hypot(np.maximum(abs(u)-7.45,0.),np.maximum(abs(v-4.2)-4.65,0.))-1.15)


def sol(x, d):
    """Height of the ground in the park. The lawns swell a little between the paths."""
    s = np.maximum(camp(x,d),0.)
    return terra+(s > 0.)*(.07+.36*(1.-np.exp(-(s/1.7)**2))*(.62+.38*np.sin(.85*np.asarray(x)+.35*np.asarray(d))))


def prat():
    """The lawns, cut out along the curves of the paths, with a low stone edge."""
    step = .3
    X, D = np.meshgrid(np.arange(-14.7,13.2,step),np.arange(-41.7,18.6,step),indexing='ij')
    S = camp(X,D)
    points, faces, index, vores = [], [], {}, []
    def vertex(k, x, d):
        if k not in index:
            index[k] = len(points)
            points.append((float(x),float(d)))
        return index[k]
    for i in range(X.shape[0]-1):
        for j in range(X.shape[1]-1):
            c = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            s = [S[k] for k in c]
            if max(s) <= 0.:
                continue
            ring, leave, enter = [], None, None
            for k in range(4):
                p, q, a, b = c[k], c[(k+1)%4], s[k], s[(k+1)%4]
                if a > 0.:
                    ring.append(vertex(p,X[p],D[p]))
                if (a > 0.) != (b > 0.):
                    t = a/(a-b)
                    v = vertex((min(p,q),max(p,q)),X[p]+t*(X[q]-X[p]),D[p]+t*(D[q]-D[p]))
                    ring.append(v)
                    leave, enter = (v,enter) if a > 0. else (leave,v)
            faces.append(tuple(ring))
            if leave is not None and leave != enter:
                vores.append((leave,enter))
    heights = sol(*np.array(points).T)
    mesh('Continuous park • gespa',[tuple(xyz(x,d,h)) for (x,d),h in zip(points,heights)],faces,['Gespa'],True)
    f, z = Frame('Parc • vorades'), terra+.1
    for p,q in vores:
        (a,b), (c,e) = points[p], points[q]
        n = hypot(c-a,e-b)
        if n > .01:
            u, v = .08*(e-b)/n, -.08*(c-a)/n
            f.face([(a+u,b+v,z),(c+u,e+v,z),(c,e,z),(a,b,z)],'Vorada')
            f.face([(a+u,b+v,terra),(c+u,e+v,terra),(c+u,e+v,z),(a+u,b+v,z)],'Vorada')


def tancat(rng):
    """A clipped hedge inside the pavement, open where the paths come in."""
    f = Frame('Clipped hedges • tanca')
    line = smooth(tanca,.7,True)
    for p,q in zip(line,line[1:]+line[:1]):
        x, d = .5*(p[0]+q[0]), .5*(p[1]+q[1])
        a = atan2(q[1]-p[1],q[0]-p[0])
        x, d = x-.22*sin(a), d+.22*cos(a)
        if min(float(distance(l,x,d))-r for l,r in camins) > .5 and not (x < -9. and 0. < d < 3.):
            h = rng.uniform(.4,.46)
            f.child(x,d,terra,degrees(a)).box(0.,0.,h*.5,hypot(q[0]-p[0],q[1]-p[1])+.06,.32+.02*sin(7.*x),h,'Alzina %d'%rng.choice((2,2,3)))


def glorieta():
    """The bandstand in front of the house: iron posts and a roof like a parasol."""
    f = Frame('Parc • glorieta',*glorieta_at,terra)
    k = f.child(turn=22.5)
    k.tube((0.,0.,-.02),(0.,0.,.1),1.52,'Pedra',1.52,8)
    k.tube((0.,0.,.1),(0.,0.,.22),1.32,'Pedra',1.32,8)
    k.tube((0.,0.,.22),(0.,0.,.235),1.22,'Terracota',1.22,8)
    posts = [(1.12*cos(pi/4*i),1.12*sin(pi/4*i)) for i in range(8)]
    for i,(p,q) in enumerate(zip(posts,posts[1:]+posts[:1])):
        k.tube((*p,.22),(*p,1.62),.035,'Ferro blanc',.028,6)
        k.tube((*p,.22),(*p,.34),.06,'Ferro blanc',.045,6)
        k.tube((*p,1.56),(*q,1.56),.032,'Ferro blanc',n=5)
        for t in (.16,.84):
            k.tube((p[0]+(q[0]-p[0])*(0. if t < .5 else 1.),p[1]+(q[1]-p[1])*(0. if t < .5 else 1.),1.32),(p[0]+(q[0]-p[0])*(.24 if t < .5 else .76),p[1]+(q[1]-p[1])*(.24 if t < .5 else .76),1.54),.016,'Ferro blanc',n=4)
        if i != 5:
            k.tube((*p,.6),(*q,.6),.02,'Ferro blanc',n=5)
            for j in range(1,6):
                a, b = p[0]+(q[0]-p[0])*j/6., p[1]+(q[1]-p[1])*j/6.
                k.tube((a,b,.23),(a,b,.6),.01,'Ferro blanc',n=4)
    rows = [(1.6,1.36),(1.68,1.32),(1.8,.98),(1.98,.6),(2.2,.27),(2.34,.13),(2.44,.1),(2.5,.02)]
    for (a,r),(b,s) in zip(rows,rows[1:]):
        k.tube((0.,0.,a),(0.,0.,b),r,'Zinc blau',s,8)
    k.lump(0.,0.,2.56,.05,.05,.06,'Ferro blanc',n=6)
    f.light('Glorieta',(0.,0.,1.44),16.,.12,'ffcf8a')


def sant_jordi():
    """The copy of Donatello's young saint with his shield, in a round of flowers."""
    f = Frame('Parc • Sant Jordi',*jordi_at,terra)
    f.tube((0.,0.,-.02),(0.,0.,.16),.98,'Vorada',.98,20)
    f.tube((0.,0.,.1),(0.,0.,.17),.88,'Terra',.88,20)
    f.box(0.,0.,.3,.62,.62,.3,'Pedra')
    f.box(0.,0.,.74,.46,.46,.6,'Pedra')
    f.box(0.,0.,1.07,.56,.56,.07,'Pedra')
    g = f.child(0.,0.,1.1,8.)
    for s in (-1,1):
        g.tube((s*.085,s*-.02,0.),(s*.06,0.,.42),.05,'Marbre',.062,7)
    g.tube((0.,0.,.4),(0.,0.,.72),.1,'Marbre',.135,8)
    g.tube((0.,0.,.4),(0.,0.,.5),.15,'Marbre',.1,8)
    g.tube((0.,.05,.1),(0.,.07,.76),.17,'Marbre',.1,7)
    g.tube((0.,0.,.72),(0.,0.,.8),.05,'Marbre',.045,6)
    g.lump(0.,-.01,.87,.066,.07,.085,'Marbre',n=8,bands=4)
    for s in (-1,1):
        g.tube((s*.13,0.,.7),(s*.17,-.04,.5),.036,'Marbre',.03,6)
        g.tube((s*.17,-.04,.5),(s*.08,-.13,.42),.03,'Marbre',.026,6)
    g.prism([(0.,.02),(.12,.2),(.13,.46),(-.13,.46),(-.12,.2)],-.17,.035,'Marbre')
    bed = Frame('Terrace flowers • Sant Jordi',*jordi_at,terra+.17)
    rng = Random(23)
    for i in range(54):
        a, r = 2.39996*i, .42+.4*sqrt((i%18)/18.)
        x, d = r*cos(a), r*sin(a)
        bed.lump(x,d,.05,.09,.09,.08,'Roser %d'%rng.choice((2,3,4)),rng,n=5,bands=2)
        bed.lump(x,d,.13,.06,.06,.05,'Flor %d'%(0 if r > .7 else 4),rng,n=5,bands=2)


def parterre(x, d, z, a0, a1, r0, r1, tone, rng, high=1.):
    """A curved flower bed between two radii, with a stone edge."""
    f, g = Frame('Parc • parterres',x,d,z), Frame('Terrace flowers • roser',x,d,z)
    n = max(3,round((a1-a0)*r1*2.2))
    turns = [a0+(a1-a0)*i/n for i in range(n+1)]
    loop = [(r1*cos(a),r1*sin(a)) for a in turns]+[(r0*cos(a),r0*sin(a)) for a in turns[::-1]]
    f.face([(*p,.11) for p in loop],'Terra')
    for p,q in zip(loop,loop[1:]+loop[:1]):
        f.face([(*p,-.05),(*q,-.05),(*q,.13),(*p,.13)],'Vorada')
    for p,q,e,h in zip(loop,loop[1:]+loop[:1],(rim := outward(loop,-.06)),rim[1:]+rim[:1]):
        f.face([(*p,.13),(*q,.13),(*h,.13),(*e,.13)],'Vorada')
    for i in range(round((a1-a0)*(r1*r1-r0*r0)*2.7)):
        a, r = rng.uniform(a0+.1/r1,a1-.1/r1), sqrt(rng.uniform((r0+.12)**2,(r1-.12)**2))
        u, v, h = r*cos(a), r*sin(a), rng.uniform(.2,.3)*high
        g.lump(u,v,.1+.5*h,.15,.15,.6*h,'Roser %d'%rng.choice((1,2,3)),rng,n=6)
        for k in range(6):
            b, q = 2.4*k+rng.random(), rng.uniform(.04,.13)
            g.lump(u+q*cos(b),v+q*sin(b),.12+h*rng.uniform(.75,1.15),.05,.05,.045,'Flor %d'%tone,rng,n=5,bands=2)


def roserar():
    """The rose garden: beds in two rings around an iron arbour."""
    x, d = roser_at
    f, g, rng = Frame('Parc • roserar',x,d,terra), Frame('Terrace flowers • roser',x,d,terra), Random(1959)
    def sector(*size):
        parterre(x,d,terra,*size,rng)
    for i,tone in enumerate((0,1,3,4,2,6)):
        sector(pi/3*i+.14,pi/3*(i+1)-.14,1.62,2.42,tone)
    for i,tone in enumerate((3,0,1)):
        sector(2*pi/3*i+.3,2*pi/3*(i+1)-.1,.72,1.12,tone)
    for i in range(6):
        a, b = pi/3*i, pi/3*(i+1)
        p, q = (.5*cos(a),.5*sin(a)), (.5*cos(b),.5*sin(b))
        f.tube((*p,0.),(*p,1.3),.02,'Ferro',n=5)
        f.line([(*p,1.3),(.36*cos(a),.36*sin(a),1.58),(0.,0.,1.74)],.016,'Ferro',n=4)
        f.tube((*p,1.3),(*q,1.3),.016,'Ferro',n=4)
        for k in range(5):
            z = .25+.3*k
            g.lump(p[0]+.03*sin(3.*k),p[1]+.03*cos(2.*k),z,.1,.1,.17,'Roser %d'%(2+k%3),rng,n=6)
            g.lump(p[0]+.09*sin(5.*k+i),p[1]+.09*cos(5.*k+i),z+.06,.05,.05,.05,'Flor %d'%(1 if i%2 else 0),rng,n=5,bands=2)
        g.lump(.3*cos(a),.3*sin(a),1.6,.17,.17,.1,'Roser %d'%(3+i%2),rng,n=6)
        g.lump(.28*cos(a+.4),.28*sin(a+.4),1.68,.07,.07,.05,'Flor %d'%(i%2),rng,n=5,bands=2)


def estany():
    """The pond with its rockery, reeds and ducks."""
    rng = Random(1968)
    loop = anticlockwise([p[:2] for p in smooth([(estany_at[0]+a,estany_at[1]+b) for a,b in ((-2.6,.1),(-1.9,1.3),(0.,1.8),(1.8,1.3),(2.6,0.),(2.8,-1.3),(1.6,-2.45),(.2,-2.2),(-1.2,-1.6))],.35,True)])
    n = 5
    cx, cd = sum(x for x,_ in loop)/len(loop), sum(d for _,d in loop)/len(loop)
    points = [xyz(cx+(x-cx)*r/n,cd+(d-cd)*r/n,terra+.03) for r in range(1,n+1) for x,d in loop]+[xyz(cx,cd,terra+.03)]
    k = len(loop)
    faces = [(j*k+i,j*k+k+i,j*k+k+(i+1)%k,j*k+(i+1)%k) for j in range(n-1) for i in range(k)]+[(i,(i+1)%k,n*k) for i in range(k)]
    mesh('Estany • aigua',points,faces,['Fjord'],True)
    f = Frame('Estany • pedres')
    for i,(x,d) in enumerate(loop):
        s = rng.uniform(.13,.24)
        f.lump(cx+(x-cx)*1.03,cd+(d-cd)*1.03,terra+.05,s,s*rng.uniform(.8,1.1),s*rng.uniform(.6,.9),'Roca %d'%rng.randrange(2),rng,n=6)
    for x,d,s in ((-.2,2.1,.62),(.8,2.,.5),(-1.1,1.9,.46),(.3,2.6,.7),(-.6,2.7,.56),(1.5,1.8,.34)):
        f.lump(estany_at[0]+x,estany_at[1]+d,terra+s*.55,s,.8*s,.85*s,'Roca %d'%rng.randrange(2),rng,n=8,bands=5)
    f.lump(estany_at[0]+.1,estany_at[1]+1.62,terra+.2,.24,.1,.24,'Ombra',n=8)
    reeds = Frame('Crown clusters • joncs')
    first = len(reeds.parts.faces)
    for a,b,count in ((-2.3,.7,16),(2.5,-.4,14),(.6,-2.3,12),(-1.6,1.3,10),(2.2,.8,8)):
        for i in range(count):
            leaf(reeds,(estany_at[0]+a+rng.gauss(0.,.16),estany_at[1]+b+rng.gauss(0.,.12),terra),rng.uniform(.06,.2),.035,rng.uniform(0.,2.*pi),rng.uniform(.4,.75),'Roser %d'%rng.randint(2,5))
    reeds.finish_crown(first)
    birds = Frame('Estany • ànecs')
    for x,d,turn,tone,s in ((-1.,-.2,30.,'Blanc',1.3),(-.5,.35,200.,'Blanc',1.3),(1.1,-.8,120.,'Fusta fosca',.8),(1.5,-.5,140.,'Fusta fosca',.8),(.6,-1.3,80.,'Gris',.8),(.2,.7,320.,'Fusta fosca',.8)):
        g = birds.child(estany_at[0]+x,estany_at[1]+d,terra+.03,turn)
        g.lump(0.,0.,.05*s,.17*s,.09*s,.075*s,tone,n=8,bands=4)
        g.lump(-.15*s,0.,.09*s,.06*s,.04*s,.04*s,tone,n=6)
        g.line([(.12*s,0.,.06*s),(.17*s,0.,.16*s),(.15*s,0.,.24*s)],.022*s,tone,n=5)
        g.lump(.17*s,0.,.25*s,.04*s,.03*s,.03*s,tone if tone != 'Fusta fosca' else 'Verd',n=6)
        g.tube((.2*s,0.,.245*s),(.25*s,0.,.235*s),.014*s,'Taronja',.005*s,4)


def jocs():
    """Swings, a slide and a climbing dome on sand."""
    x, d = jocs_at
    f = Frame('Parc • jocs',x,d,terra)
    f.face([(2.7*cos(2*pi*i/36),1.95*sin(2*pi*i/36),.02) for i in range(36)],'Sorra clara')
    g = f.child(-1.3,.3,0.,14.)
    for s in (-1,1):
        for t in (-1,1):
            g.tube((s*.8,t*.3,0.),(s*.7,0.,1.15),.025,'Vermell',n=5)
    g.tube((-.72,0.,1.15),(.72,0.,1.15),.028,'Groc',n=6)
    for u in (-.35,.35):
        for t in (-.09,.09):
            g.tube((u+t,0.,1.13),(u+t,0.,.33),.007,'Ferro',n=3)
        g.box(u,0.,.32,.24,.11,.03,'Fusta')
    g = f.child(1.25,.1,0.,-24.)
    for s in (-1,1):
        for t in (0.,.42):
            g.tube((s*.2,t,0.),(s*.2,t,1.25),.026,'Blau',n=5)
    g.box(0.,.21,.8,.44,.46,.04,'Fusta')
    g.shape([(-.17,0.,.8),(.17,0.,.8),(.17,-1.25,.08),(-.17,-1.25,.08),(-.2,0.,.92),(.2,0.,.92),(.2,-1.25,.18),(-.2,-1.25,.18)],[(0,1,2,3)[::-1],(0,3,7,4),(1,5,6,2)],'Groc')
    g.shape([(-.32,-.1,1.25),(.32,-.1,1.25),(.32,.52,1.25),(-.32,.52,1.25),(0.,.21,1.56)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Vermell')
    for i in range(5):
        g.tube((-.18,.46,.14+.15*i),(.18,.46,.14+.15*i),.014,'Blau',n=4)
    g = f.child(.1,-1.05)
    for i in range(3):
        a = pi/3*i
        g.line([(.5*cos(a)*cos(pi*k/8),.5*sin(a)*cos(pi*k/8),.5*sin(pi*k/8)) for k in range(9)],.014,'Blau',n=4)
    g.line([(.36*cos(2*pi*k/10),.36*sin(2*pi*k/10),.35) for k in range(11)],.014,'Vermell',n=4)


def petanca(rng):
    """The pensioners' pitch: grit between beams, a few players and their steel balls."""
    x, d = petanca_at
    f = Frame('Parc • petanca',x,d,terra)
    f.face([(-2.3,-1.1,.02),(2.3,-1.1,.02),(2.3,1.1,.02),(-2.3,1.1,.02)],'Sorra clara')
    for a,b,w,l in ((0.,-1.1,4.7,.09),(0.,1.1,4.7,.09),(-2.3,0.,.09,2.2),(2.3,0.,.09,2.2)):
        f.box(a,b,.05,w,l,.12,'Fusta')
    for i in range(6):
        f.lump(.9+rng.gauss(0.,.26),rng.gauss(0.,.26),.05,.034,.034,.034,'Zinc',n=6)
    f.lump(.95,.05,.04,.02,.02,.02,'Taronja',n=5,bands=2)
    for a,b,turn in ((-1.7,.1,-90.),(-1.9,-.45,-70.),(1.7,.5,80.),(1.5,-.6,120.),(-.4,1.35,180.),(.2,1.38,170.)):
        persona(f.child(a,b,.02,turn),rng)


def mata(f, r, rng, family='Alzina', bloom=None):
    """A shrub, some of them in flower."""
    crown = f.child(name='Crown clusters • mates')
    first = len(crown.parts.faces)
    for i in range(3):
        a = 2.1*i+rng.random()
        crown.spray(.45*r*cos(a),.45*r*sin(a),.6*r,.66*r,.66*r,.6*r,'%s %d'%(family,rng.choice((2,3,3))),rng,n=6)
    if bloom is not None:
        for i in range(26):
            a, z = 2.39996*i, rng.uniform(.25,1.)
            q = r*1.02*sqrt(max(.05,1.-(1.35*z-.5)**2))
            leaf(crown,(q*cos(a),q*sin(a),1.15*r*z+.1*r),.3*r,.2*r,a+rng.uniform(-1.,1.),.12*r,'Flor %d'%bloom)
    crown.finish_crown(first)


def sotabosc(rng):
    """Shrubs, box balls and drifts of flowers along the edges of the lawns."""
    soil, balls, drift = Frame('Troncs'), Frame('Clipped hedges • boixos'), Frame('Terrace flowers • gespa')
    taken = []
    for _ in range(4000):
        x, d = rng.uniform(-13.,10.4), rng.uniform(-41.,15.)
        room = float(camp(x,d))
        if not .3 < room < 1.1 or hypot(x,d+3.) < 2.6 or any(hypot(x-a,d-b) < 1.35 for a,b in taken):
            continue
        taken.append((x,d))
        z, kind = float(sol(x,d)), rng.random()
        if kind < .42:
            mata(soil.child(x,d,z-.03),rng.uniform(.3,.5),rng,rng.choice(('Alzina','Plàtan','Roser')),rng.choice((None,None,2,3,6,1)))
        elif kind < .56:
            r = rng.uniform(.2,.27)
            balls.lump(x,d,z+.8*r,r,r,r,'Alzina %d'%rng.choice((3,4)),None,n=10,bands=6)
        elif kind < .9:
            tone = rng.choice((0,3,4,5,6,1))
            for i in range(9):
                a, b = x+rng.gauss(0.,.2), d+rng.gauss(0.,.16)
                drift.lump(a,b,z+.07,.07,.07,.08,'Roser %d'%rng.choice((3,4,5)),rng,n=5,bands=2)
                drift.lump(a+.02,b-.02,z+.15,.05,.05,.045,'Flor %d'%tone,rng,n=5,bands=2)
        if len(taken) > 130:
            break


def test(f, rng, h=.34):
    """A clay pot with an orange tree or a rose."""
    f.tube((0.,0.,0.),(0.,0.,h),.13,'Terracota',.19,9)
    f.tube((0.,0.,h),(0.,0.,h+.05),.21,'Terracota',.21,9)
    mata(f.child(0.,0.,h),.3,rng,'Alzina',rng.choice((0,4,6)))


def ombrella(f, cloth, r=.62, h=1.):
    """A parasol over a small table and chairs."""
    f.tube((0.,0.,0.),(0.,0.,h+.16),.016,'Ferro blanc',n=5)
    rim = [(r*cos(pi*i/4),r*sin(pi*i/4)) for i in range(8)]
    for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
        f.face([(*p,h),(*q,h),(0.,0.,h+.2)],cloth if i%2 else 'Blanc')
        f.face([(*p,h-.06),(*q,h-.06),(*q,h),(*p,h)],cloth)
    f.tube((0.,0.,.3),(0.,0.,.33),.22,'Blanc',n=10)
    for a in (.5,2.6,4.4):
        u, v = .42*cos(a), .42*sin(a)
        f.box(u,v,.17,.17,.17,.03,'Fusta')
        f.box(u*1.2,v*1.2,.26,.05,.16,.2,'Fusta')


# --- People and small things -------------------------------------------------------------------

cloths = ('Blanc','Blanc','Blau','Vermell','Groc','Verd','Blau clar','Rosa','Lila','Marí','Taronja','Beix','Gris')


def persona(f, rng, h=.6, coat=None):
    h *= rng.uniform(.88,1.08)
    coat = coat or rng.choice(cloths)
    legs, skin = rng.choice(('Marí','Marí','Gris fosc','Beix','Fusta fosca','Blau')), rng.choice(('Pell','Pell','Pell fosca'))
    step = rng.uniform(.02,.1)*h
    if rng.random() < .22:
        f.tube((0.,0.,.2*h),(0.,0.,.5*h),.15*h,coat,.08*h,n=7)
        legs = skin
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.04*h,legs,.055*h,n=5)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=4)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,coat,.12*h,n=7)
    f.lump(0.,0.,.9*h,.062*h,.068*h,.082*h,skin,n=7,bands=3)
    f.lump(0.,.018*h,.93*h,.07*h,.07*h,.07*h,rng.choice(('Cabell','Cabell','Cabell','Cabell clar','Gris','Beix')),n=7,bands=3)


def colla(spots, rng):
    """Couples and small groups around (x, d, how many)."""
    f = Frame('Gent')
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.3
            u, v = x+r*cos(a)+rng.uniform(-.06,.06), d+r*sin(a)+rng.uniform(-.06,.06)
            z = float(sol(u,v)) if within(tanca,np.float64(u),np.float64(v)) > 0. else .02
            persona(f.child(u,v,z,rng.uniform(0.,360.)),rng,.6 if i < 2 or rng.random() < .5 else .42)


def banc(f):
    """A slatted bench, seen from its front."""
    for i in range(3):
        f.box(0.,-.08+.08*i,.19,.86,.06,.025,'Fusta')
    for i in range(2):
        f.box(0.,.13+.02*i,.3+.09*i,.86,.02,.06,'Fusta')
    for s in (-1,1):
        f.line([(s*.34,-.1,0.),(s*.34,-.08,.18),(s*.34,.12,.18),(s*.34,.16,.44)],.014,'Ferro',n=4)
        f.tube((s*.34,.12,.18),(s*.34,.16,0.),.014,'Ferro',n=4)


def fanal(f, h=1.5, light=True, watts=6., double=False):
    """An iron lamp post with one or two lanterns."""
    for (a,r),(b,q) in zip(*[iter([(0.,.07),(.1,.06),(.1,.045),(.2,.03),(.2,.026),(h*.88,.016)])]*2):
        f.tube((0.,0.,a),(0.,0.,b),r,'Ferro',q,7)
    for s in (-1,1) if double else (0,):
        x = s*.24
        if s:
            f.line([(0.,0.,h*.78),(x*.6,0.,h*.84),(x,0.,h*.86)],.012,'Ferro',n=4)
        f.tube((x,0.,h*.87),(x,0.,h*.98),.045,'Fanal',.075,8)
        f.tube((x,0.,h*.98),(x,0.,h*1.04),.09,'Ferro',.02,8)
    if light:
        f.light('Fanal',(0.,0.,h*.84),watts,.12,'ffc583')


paints = ('Blanc','Blanc','Gris','Gris','Gris fosc','Vermell','Blau','Marí','Beix','Blau clar')


def cotxe(f, l, paint, van=False):
    """A small car, nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,paint)
    top = .42*l if van else .35*l
    a, b, c, e = (-.48,.32,-.46,.2) if van else (-.42,.28,-.3,.1)
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],paint if van and i != 1 else 'Vidre fosc')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Goma',n=9)
    for s in (-1,1):
        f.box(.5*l,s*.14*l,.17*l,.012*l,.08*l,.04*l,'Fanal')
        f.box(-.5*l,s*.15*l,.18*l,.012*l,.07*l,.04*l,'Pilot')


def autobus(f, l=3.9):
    """A town bus, nose towards +x."""
    f.box(0.,0.,.19*l,l,.25*l,.24*l,'Vermell')
    f.box(0.,0.,.225*l,l*1.004,.256*l,.095*l,vidres[4])
    for i in range(7):
        f.box((i/6-.5)*.97*l,0.,.225*l,.014*l,.26*l,.1*l,'Vermell')
    f.box(0.,0.,.315*l,.97*l,.24*l,.02*l,'Blanc')
    f.box(-.1*l,0.,.335*l,.3*l,.16*l,.03*l,'Gris')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.1*l,.05*l),(u*l,s*.13*l,.05*l),.05*l,'Goma',n=9)


# --- Streets ------------------------------------------------------------------------------------

def carrers():
    f = Frame('Road bed • carrers')
    f.face([(-36.,-70.,-.06),(36.,-70.,-.06),(36.,3.,-.06),(20.6,3.,-.06),(17.4,19.,-.06),(-36.,19.,-.06)],'Asfalt')
    g = Frame('Voreres')
    slab(g,outward(tanca,1.2),.02,'Voravia')
    slab(Frame('Gravel • parc'),tanca,terra,'Sorra',.05)
    slab(g,anticlockwise([beside(p,2.1) for p in near if p[0] > 6.]+[beside(p,9.4) for p in near[::-1] if p[0] > 8.6 and p[1] > 4.]+[(36.,4.),(36.,-70.)]),.02,'Voravia')
    slab(g,anticlockwise([beside(p,-1.3) for p in ponent if p[1] < 15.]+[(-22.,14.6),(-22.,8.),(-36.,8.),(-36.,-70.)]),.02,'Voravia')
    slab(g,anticlockwise([(-9.4,-47.),(10.4,-47.),(10.4,-70.),(-9.4,-70.)]),.02,'Voravia')
    marks = Frame('Road bed • marques')
    for p,q in zip(near[::3],near[1::3]):
        ribbon(marks,[p,q],-.05,.05,-.03,'Blanc')
    for i in range(9):
        marks.box(-1.5+.55*i,-44.8,-.045,.3,2.6,.02,'Blanc')


def terrat(f, w, l, z, rng, trim, tone):
    """A roof terrace: tiles, parapet, stair head, light well, washing and tanks."""
    f.box(0.,l*.5,z+.01,w-.2,l-.2,.04,rng.choice(('Terrat','Terrat','Terracota','Estuc gris')))
    for x,d,a,b in ((0.,.06,w,.12),(0.,l-.06,w,.12),(-w*.5+.06,l*.5,.12,l-.24),(w*.5-.06,l*.5,.12,l-.24)):
        f.box(x,d,z+.16,a,b,.32,tone)
        f.box(x,d,z+.34,a+.05,b+(.05 if a > 1. else -.05),.05,trim)
    x, d = rng.choice((-.24,.24))*w, rng.uniform(.55,.72)*l
    f.box(x,d,z+.45,1.05,1.3,.9,tone)
    f.box(x,d,z+.93,1.2,1.45,.07,rng.choice(('Teula','Estuc gris',trim)))
    f.box(x-(.53 if x > 0 else -.53),d-.2,z+.36,.03,.36,.68,'Persiana')
    f.box(-x*.9,l*.42,z+.13,.95,.95,.26,tone)
    f.box(-x*.9,l*.42,z+.262,.72,.72,.01,'Ombra')
    kind = rng.random()
    if kind < .45:
        for s in (-1,1):
            f.tube((s*w*.3,l*.2,z),(s*w*.3,l*.2,z+.62),.016,'Ferro',n=4)
        f.tube((-w*.3,l*.2,z+.6),(w*.3,l*.2,z+.6),.006,'Ferro',n=3)
        for i in range(6):
            f.box(w*(-.25+.1*i),l*.2,z+.43-.02*(i%2),w*.075,.012,.3-.05*(i%3),rng.choice(('Blanc','Blanc','Blau clar','Vermell','Groc','Rosa')))
    elif kind < .72:
        for i in range(3):
            g = f.child(w*(-.26+.24*i),l*.2,z+.03)
            g.shape([(-.36,-.26,.08),(.36,-.26,.08),(.36,.26,.36),(-.36,.26,.36)],[(0,1,2,3)],'Vidre fosc')
            g.box(0.,.24,.18,.7,.03,.34,'Zinc')
    else:
        for i in range(2):
            f.tube((w*(-.2+.32*i),l*.2,z),(w*(-.2+.32*i),l*.2,z+.55),.24,rng.choice(('Estuc blanc','Blau clar')),.24,10)
    f.box(x*.4,l*.88,z+.18,.42,.28,.3,'Ferro blanc')
    if rng.random() < .6:
        g, y = f.child(name='Terrace flowers • terrats'), rng.choice((.32,l-.32))
        for i in range(rng.randint(4,8)):
            u = w*rng.uniform(-.42,.42)
            f.tube((u,y,z+.02),(u,y,z+.2),.09,'Terracota',.12,7)
            g.lump(u,y,z+.36,.19,.17,.2,'Alzina %d'%rng.choice((2,3,4)),rng,n=6)
            if rng.random() < .5:
                g.lump(u+.05,y-.08,z+.47,.09,.09,.08,'Flor %d'%rng.choice((0,1,4,6)),rng,n=5,bands=2)
    f.tube((x,d,z+.9),(x,d,z+1.9),.012,'Ferro',n=3)
    for k in range(3):
        f.tube((x-.2,d,z+1.55+.12*k),(x+.2,d,z+1.55+.12*k),.008,'Ferro',n=3)


def teulada(f, w, l, z, rise, trim, wall):
    """Two tiled slopes with their rows of channels, ridge along the street."""
    tone, other = ('Teula','Teula clara')
    e = .16
    f.box(0.,l*.5,z+.03,w+.06,l+2*e,.07,trim)
    for (d0,d1),flip in (((-e,l*.5),1),((l+e,l*.5),-1)):
        f.face([(-w*.5-.04,d0,z+.07),(w*.5+.04,d0,z+.07),(w*.5+.04,d1,z+.07+rise),(-w*.5-.04,d1,z+.07+rise)][::flip],tone)
        n = max(4,round(w/.24))
        for i in range(n):
            x = w*((i+.5)/n-.5)
            f.shape([(x-.06,d0,z+.07),(x+.06,d0,z+.07),(x+.06,d1,z+.07+rise),(x-.06,d1,z+.07+rise),(x,d0,z+.14),(x,d1,z+.14+rise)],[(0,4,5,3)[::flip],(4,1,2,5)[::flip],(0,1,4)[::flip]],other if i%3 == 1 else tone)
    foot = z+.07+rise*e/(l*.5+e)
    for x in (-w*.5,w*.5):
        f.face([(x,0.,z),(x,l,z),(x,l,foot),(x,l*.5,z+.07+rise),(x,0.,foot)],wall)
    f.tube((-w*.5-.05,l*.5,z+.1+rise),(w*.5+.05,l*.5,z+.1+rise),.07,other,n=6)


def bloc(f, w, l, floors, rng, side=1, s=.94):
    """A house of the town. Front at -d, side +1 shows the right-hand flank to the viewer."""
    tone, trim = rng.choice((('Estuc crema','Estuc blanc'),('Estuc ocre','Estuc blanc'),('Estuc blanc','Estuc gris'),('Totxo','Estuc blanc'),('Totxo clar','Estuc crema'),('Estuc rosa','Estuc blanc'),('Estuc gris','Estuc blanc')))
    low = 1.16
    top = low+s*floors
    f.box(0.,l*.5,top*.5-.1,w,l,top+.2,tone)
    f.box(0.,-.02,low*.5,w-.04,.06,low,'Pedra')
    bays = max(2,round(w/1.15))
    for i in range(bays):
        x = w*((i+.5)/bays-.5)
        f.box(x,-.06,.46,w/bays*.74,.03,.86,'Persiana' if rng.random() < .3 else vidre(rng,True))
        if rng.random() < .5:
            cloth = rng.choice(('Vermell','Verd','Beix','Blau','Taronja','Blanc'))
            f.shape([(x-w/bays*.42,-.05,1.04),(x+w/bays*.42,-.05,1.04),(x+w/bays*.42,-.55,.84),(x-w/bays*.42,-.55,.84),(x+w/bays*.42,-.55,.76),(x-w/bays*.42,-.55,.76)],[(0,3,2,1),(3,5,4,2)],cloth)
    balcony = rng.choice(('row','row','each'))
    for j in range(floors):
        z = low+s*j
        if balcony == 'row':
            f.box(0.,-.19,z+.03,w*.935,.38,.07,trim)
            f.box(0.,-.385,z+.2,w*.94,.03,.3,rng.choice((trim,tone)) if j == 0 else trim)
        for i in range(bays):
            x = w*((i+.5)/bays-.5)
            f.box(x,-.012,z+.42,.5,.03,.66,vidre(rng))
            f.box(x,-.03,z+.77,.62,.06,.05,trim)
            if rng.random() < .3:
                f.box(x,-.03,z+.6,.52,.04,.32,'Persiana')
            if balcony == 'each' and (i+j)%2 == 0:
                f.box(x,-.17,z+.05,.8,.34,.05,trim)
                f.box(x,-.33,z+.34,.8,.015,.02,'Ferro')
                for k in range(7):
                    f.box(x-.39+.13*k,-.33,z+.2,.014,.014,.28,'Ferro')
    g = f.child(side*w*.5,l*.5,0.,90.*side)
    for j in range(floors):
        for x in (-.27*l,.27*l):
            if rng.random() < .6:
                g.box(x,-.01,low+s*j+.46,.42,.03,.56,vidre(rng))
                g.box(x,-.03,low+s*j+.15,.54,.07,.05,trim)
    if floors > 2 or rng.random() < .3:
        terrat(f,w,l,top,rng,trim,tone)
    else:
        teulada(f,w,l,top,.2*l,trim,tone)
    return top


def illes():
    """The houses along both streets, one row that the frame shows and one behind it."""
    rng = Random(1877)
    def row(line, offset, turn, side, start, stop, storeys, name):
        i, g = 0, Frame(name)
        line = [p for p in line if start < p[1] < stop]
        walked = 0
        while walked < len(line)-4:
            w = rng.uniform(3.9,6.)
            k = min(len(line)-1,walked+round(w/.8))
            p, q = line[walked], line[k]
            a = atan2(q[1]-p[1],q[0]-p[0])
            m = (.5*(p[0]+q[0]),.5*(p[1]+q[1]),a)
            w = hypot(q[0]-p[0],q[1]-p[1])*1.004
            x, d = beside(m,offset)
            bloc(g.child(x,d,0.,degrees(a)+turn),w,5.4,storeys[i%len(storeys)],rng,side)
            x, d = beside(m,offset+(7.6 if offset > 0 else -7.6))
            if d < 2.:
                bloc(g.child(x,d,0.,degrees(a)+turn),w,5.,1+i%3,rng,side)
            walked, i = k, i+1
    row(ponent,-2.5,0.,-1,-64.,14.,(1,2,1,3,2,1,4,2,3,1,2,3,2,4),'Cases • ponent')
    row([p for p in near if p[0] > 8.2],3.6,180.,1,-64.,14.,(3,4,3,5,4,3,4,5,3,4,3,3,2,2,2,2),'Cases • rambla')


def voravia_sud(rng):
    """The pavement in front: a café under parasols, a bus shelter, planters and parked bicycles."""
    f = Frame('Voravia sud',0.,0.,.02)
    for i,(x,d) in enumerate(((3.1,-49.6),(4.9,-50.6),(6.5,-49.4),(8.3,-50.4),(5.7,-52.1),(7.6,-52.3),(3.7,-52.))):
        ombrella(f.child(x,d,0.,rng.uniform(0.,90.)),('Vermell','Vermell','Taronja')[i%3])
    for x in (2.2,9.4):
        for d in (-49.,-50.2,-51.4,-52.6):
            f.box(x,d,.13,.34,.9,.26,'Fusta')
            mata(f.child(x,d,.24),.3,rng,'Alzina',rng.choice((0,4,6)))
    for x,d in ((4.2,-51.1),(7.1,-50.9)):
        f.light('Cafè',(x,d,1.3),38.,.15,'ffc27c')
    g = f.child(-5.6,-48.1)
    for x in (-1.1,0.,1.1):
        g.tube((x,-.35,0.),(x,-.35,1.02),.02,'Ferro',n=5)
    g.box(0.,-.36,.56,2.2,.02,.72,'Vidre fosc')
    g.box(0.,-.02,1.04,2.5,.9,.05,'Ferro blanc')
    g.box(0.,-.2,.2,1.6,.2,.04,'Fusta')
    g.box(1.24,-.02,.58,.04,.6,.8,'Blau clar')
    for i in range(6):
        h = f.child(-2.4+.34*i,-49.,0.,90.+rng.uniform(-6.,6.))
        for u in (-.24,.24):
            h.line([(u+.15*cos(pi*k/6),0.,.15+.15*sin(pi*k/6)) for k in range(13)],.012,'Goma',n=4)
        h.line([(-.24,0.,.15),(-.06,0.,.36),(.16,0.,.36),(.24,0.,.15)],.013,rng.choice(cloths),n=4)
        h.line([(-.06,0.,.36),(0.,0.,.15),(.16,0.,.36)],.012,'Ferro',n=4)
    for x,d in ((-8.,-50.2),(-3.4,-51.2),(-.4,-50.6),(.4,-52.6),(-6.2,-52.8)):
        arbre(Frame('Troncs').child(x,d,.02,rng.uniform(0.,360.)),rng.uniform(2.3,2.7),rng.uniform(.95,1.15),rng,name='Plane trees • rambla')


def transit(rng):
    """Cars and buses on the Rambla and in the streets, those that go away on the right."""
    f = Frame('Trànsit')
    def at(line, d, off, away):
        p = min(line,key=lambda q: abs(q[1]-d))
        x, y = beside(p,off)
        return f.child(x,y,-.03,degrees(p[2])+(0. if away else 180.))
    for d in (-52.,-36.5,-27.,-11.,-3.,6.4):
        cotxe(at(near,d,.95,True),rng.uniform(1.45,1.6),rng.choice(paints),rng.random() < .2)
    for d in (-47.,-31.,-14.5,2.):
        cotxe(at(near,d,-.95,False),rng.uniform(1.45,1.6),rng.choice(paints),rng.random() < .2)
    autobus(at(near,-19.5,.98,True))
    autobus(at(near,-39.4,-1.,False))
    for i in range(13):
        d = -40.+4.1*i
        if i not in (4,9):
            cotxe(at(ponent,d,.92,True),rng.uniform(1.4,1.55),rng.choice(paints),rng.random() < .15)
    cotxe(at(ponent,-22.,-.45,False),1.5,'Vermell')
    for x,d,turn,tone in ((-6.8,-43.7,180.,'Groc'),(6.4,-45.9,0.,'Blanc'),(9.2,-43.8,180.,'Blau')):
        cotxe(f.child(x,d,-.03,turn),1.55,tone)


# --- Vapor Aymerich ---------------------------------------------------------------------------------

town = bd.City('Centre',4337,near=18.,far=106.,top=skyline,level=-.04,turn=.2,shrink=.36,cell=(8.8,7.4),storey=.72,pitch=.5,street=.62,haze=(.03,.42),sky=.1,start=3.)


def vapor():
    """Rows of brick shells, straight in the south and arched over a crescent of glass in the north."""
    files, trams, w, l = 7, 7, 2.05, 2.25
    u0, v0 = town.plan(-2.7,27.)
    c, s = cos(town.turn), sin(town.turn)
    def at(a, b, h):
        x, d = town.place(u0+a*w*c-b*l*s,v0+a*w*s+b*l*c)
        return tuple(xyz(x,d,town.ground(x,d)+h*town.size(d)))
    points, faces, slots = [], [], []
    n, m = 10, 6
    for j in range(trams):
        for i in range(files):
            k = len(points)
            for p in range(n+1):
                for q in range(m+1):
                    t = q/m
                    points.append(at(i+p/n,j+t,1.25+.92*t**.9*(1.-(2.*p/n-1.)**2)))
            for p in range(n):
                for q in range(m):
                    e = k+p*(m+1)+q
                    faces.append((e,e+m+1,e+m+2,e+1))
                    slots.append(1 if q == m-1 else 0)
    mesh('Vapor • voltes',points,faces,['Volta','Volta clara'],True,slots)
    points, faces, slots = [], [], []
    def panel(corners, mat):
        faces.append(tuple(range(len(points),len(points)+len(corners))))
        points.extend(at(*v) for v in corners)
        slots.append(mat)
    for i in range(files):
        panel([(i,0.,-.5),(i+1,0.,-.5),(i+1,0.,1.27),(i,0.,1.27)],0)
        panel([(i-.07,-.05,-.5),(i+.07,-.05,-.5),(i+.07,-.05,1.36),(i-.07,-.05,1.36)],1)
        for m in (.3,.7):
            arc = [(m+.12*cos(pi*k/6),-.012,.86+.17*sin(pi*k/6)) for k in range(7)]
            panel([(i+x,y,z) for x,y,z in [(m-.12,-.012,.26),(m+.12,-.012,.26)]+arc],2)
            panel([(i+m-.15,-.03,.2),(i+m+.15,-.03,.2),(i+m+.15,-.03,.26),(i+m-.15,-.03,.26)],1)
    panel([(0.,-.04,1.24),(files,-.04,1.24),(files,-.04,1.36),(0.,-.04,1.36)],1)
    for j in range(trams):
        for a,flip in ((0.,1),(files,-1)):
            panel([(a,j+1,-.5),(a,j,-.5),(a,j,1.3),(a,j+1,1.3)][::flip],0)
            for m in (.3,.7):
                e = -.012 if a == 0. else files+.012
                panel([(e,j+m+.13,.3),(e,j+m-.13,.3),(e,j+m-.13,1.),(e,j+m+.13,1.)][::flip],2)
    panel([(files,trams,-.5),(0.,trams,-.5),(0.,trams,1.3),(files,trams,1.3)],0)
    mesh('Vapor • murs',points,faces,['Totxo','Totxo clar',vidres[2]],False,slots)
    x, d = town.place(u0+(files*.5)*w*c-(trams*.5)*l*s,v0+(files*.5)*w*s+(trams*.5)*l*c)
    town.reserve(x,d+.6,14.6,15.4,town.turn)
    town.reserve(3.4,23.,13.,6.,town.turn)


teula = 'bd6d4c'


def nau(b, x, y, w, l, eave, ridge, along=True, wall='sandstone', roof=teula):
    """A nave of w x l with a gabled roof, its ridge along x or along y."""
    e = .05
    b.block(x,y,eave*.5-.1,*((l,w) if along else (w,l)),eave+.2,wall)
    def at(s, t, z):
        return (x+t,y+s,z) if along else (x+s,y+t,z)
    for s in (-1,1):
        quad = [at(s*(.5*w+e),-.5*l-e,eave-.04),at(s*(.5*w+e),.5*l+e,eave-.04),at(0.,.5*l+e,ridge),at(0.,-.5*l-e,ridge)]
        b.face(quad if (s > 0) != along else quad[::-1],roof)
        gable = [at(-.5*w,s*.5*l,eave),at(.5*w,s*.5*l,eave),at(0.,s*.5*l,ridge-.02)]
        b.face(gable if (s < 0) != along else gable[::-1],wall)


def campanar(b, x, y, w, z, h, wall='sandstone', roof=teula):
    """A square Romanesque belfry with twin openings and a low pyramid."""
    from civic import frieze
    b.block(x,y,(z+h)*.5,w,w,h-z,wall)
    frieze(b,x,y,[(h,1.16*w,1.16*w),(h+.42*w,.03*w,.03*w)],roof)
    for t in (.36,.74):
        k = z+(h-z)*t
        for s in (-.2,.2):
            b.block(x+s*w,y-.5*w,k,.2*w,.02,.17*(h-z),'smoke')
            b.block(x-.5*w,y+s*w,k,.02,.2*w,.17*(h-z),'smoke')


def egara():
    """The three churches of the bishops of Ègara, choirs to the east, above the ravine of Vallparadís."""
    from civic import lathe
    maria, miquel, pere = city_parts(), city_parts(), city_parts()
    nau(maria,-.4,0.,.95,2.,.86,1.24)
    nau(maria,.85,0.,.78,2.,.86,1.2,False)
    nau(maria,1.55,0.,.7,.7,.7,.98)
    campanar(maria,.85,0.,.66,1.,2.5)
    nau(miquel,0.,0.,.62,1.7,.9,1.2)
    nau(miquel,0.,0.,.62,1.7,.9,1.2,False)
    miquel.block(0.,0.,.3,1.55,1.55,.66,'sandstone')
    lathe(miquel,0.,0.,[(1.,.42),(1.5,.42)],'sandstone',8,pi/8)
    lathe(miquel,0.,0.,[(1.5,.5),(1.86,.03)],teula,8,pi/8)
    lathe(miquel,.85,0.,[(-.1,.3),(.6,.3)],'sandstone',10)
    lathe(miquel,.85,0.,[(.6,.34),(.82,.03)],teula,10)
    nau(pere,-.3,0.,.9,2.6,.98,1.34)
    nau(pere,.7,0.,.7,1.9,.92,1.24,False)
    campanar(pere,.68,.3,.6,1.,2.1)
    for x,y in ((1.2,0.),(1.02,.36),(1.02,-.36)):
        lathe(pere,x,y,[(-.1,.32),(.66,.32)],'sandstone',10)
        lathe(pere,x,y,[(.66,.36),(.92,.03)],teula,10)
    for b,x,y in ((maria,(-1.,-.6,-.2),-.475),(pere,(-1.2,-.7,-.2),-.45)):
        for u in x:
            b.block(u,y,.55,.09,.03,.3,'smoke')
    for b,name,x,d in ((maria,'Santa Maria',18.2,46.6),(miquel,'Sant Miquel',16.6,50.6),(pere,'Sant Pere',15.,55.4)):
        town.put(b,x,d,.29,name='Ègara • '+name,scale=2.*town.size(d),flood=.4,haze=.1,sink=.1)


def castell(w, h):
    """The square castle of Vallparadís, a charterhouse in its time: four corner towers round a court."""
    b = city_parts()
    for s in (-1,1):
        b.block(0.,s*.5*w,.3*h,w,.14*w,.8*h,'sandstone')
        b.block(s*.5*w,0.,.3*h,.14*w,w,.8*h,'sandstone')
        for t in (-1,1):
            b.block(s*.5*w,t*.5*w,.45*h,.27*w,.27*w,1.1*h,'sandstone')
            for i in range(8):
                a = pi/4*i
                b.block(s*.5*w+.115*w*(1. if cos(a) > .3 else -1. if cos(a) < -.3 else 0.),t*.5*w+.115*w*(1. if sin(a) > .3 else -1. if sin(a) < -.3 else 0.),1.05*h,.05*w,.05*w,.1*h,'sandstone')
        for u in (-.22,0.,.22):
            b.block(u*w,-.572*w,.45*h,.05*w,.01,.16*h,'smoke')
    nau(b,0.,.36*w,.24*w,.8*w,.62*h,.8*h)
    return b


def xemeneia(h, r):
    """A round factory chimney: a square foot, a tapering shaft and a corbelled head."""
    from civic import frieze, lathe
    b = city_parts()
    frieze(b,0.,0.,[(-.3,2.9*r,2.9*r),(.12*h,2.9*r,2.9*r)],'Totxo')
    frieze(b,0.,0.,[(.12*h,3.2*r,3.2*r),(.135*h,3.2*r,3.2*r)],'Totxo clar')
    lathe(b,0.,0.,[(.13*h,1.2*r),(.18*h,1.05*r),(.92*h,.62*r)],'Totxo',14)
    lathe(b,0.,0.,[(.9*h,.66*r),(.92*h,.78*r),(.95*h,.86*r),(.97*h,.86*r),(h,.7*r)],'Totxo clar',14)
    for t in (.3,.45,.6,.75,.86):
        q = r*(1.05-.43*(t-.18)/.74)
        lathe(b,0.,0.,[(t*h,q*1.05),((t+.008)*h,q*1.05)],'Ferro',14)
    return b


group('10  •  Masia Freixa')
porxos()
cos_central()
torre()
rotonda()
for u in (-5.9,-2.2,1.9,5.6):
    masia.light('Porxo',(u,.95,1.72),6.5,.1,'ffc27c')
for v in (3.4,6.4):
    masia.light('Porxo de ponent',(-6.1,v,1.72),6.5,.1,'ffc27c')
for u in (-5.6,-2.8,0.,2.8,5.6):
    masia.light('Focus de la façana',(u,-1.5,.06),11.,.22,'ffdcae',(u,.1,2.))
for u,v,w in ((4.7,4.6,14.),(-3.,-.9,9.),(2.6,-.9,9.)):
    masia.light('Focus de les cobertes',(u,v,2.95 if v > 0. else 2.75),w,.2,'ffdcae',(5.75,7.2,6.4) if v > 0. else (u+.6,2.6,3.6))

group('11  •  Parc de Sant Jordi')
carrers()
prat()
rng = Random(1959)
tancat(rng)
glorieta()
sant_jordi()
roserar()
estany()
jocs()
petanca(rng)
f = Frame('Parc • bancs')
for x,d,turn in ((-2.,-20.4,140.),(2.3,-16.4,-40.),(-2.,-16.6,40.),(-9.9,3.6,90.),(-10.6,.2,100.),(4.,-21.,140.),(8.1,-17.9,-60.),(-8.8,-24.,160.),(-3.6,-25.,-150.),(-1.7,-34.4,-86.),(2.1,-39.,90.),(-8.3,-33.6,40.),(8.,-33.8,-30.),(-5.6,-6.7,30.),(6.6,-6.6,-30.)):
    banc(f.child(x,d,float(sol(x,d)),turn))
for i,(x,d) in enumerate(((-2.6,-3.5),(4.5,-2.1),(-5.4,-11.6),(6.1,-11.6),(-2.5,-15.4),(2.9,-21.2),(-9.9,-17.),(9.2,-20.6),(-4.3,-26.4),(2.,-26.6),(-2.7,-36.),(2.6,-33.),(-9.4,-28.6),(8.8,-29.8),(-11.6,-2.6),(9.2,-3.4))):
    fanal(f.child(x,d,float(sol(x,d))),1.55,True,42.)

group('12  •  Arbres del parc')
soil = Frame('Troncs')


def planta(tree, x, d, *size, **look):
    """A tree of the park, on the lawn and clear of the paths."""
    if camp(x,d) < .12:
        print(f'TREE ON A PATH {tree.__name__} at {x:.1f} {d:.1f}: {float(camp(x,d)):.2f}')
    tree(soil.child(x,d,float(sol(x,d))-.03,rng.uniform(0.,360.)),*size,rng,**look)


for x,d,h,s in ((-8.6,-5.6,4.2,1.75),(8.5,-5.,4.4,1.8),(-11.,-7.8,3.7,1.6),(7.7,-12.2,3.8,1.6),(-3.4,-32.4,3.9,1.7),(3.9,-31.4,3.6,1.6),(-11.6,4.6,4.3,1.7)):
    planta(palmera,x,d,h,size=s)
for x,d,h,r in ((-12.2,9.6,5.4,2.1),(-9.9,-12.4,5.2,2.),(-9.6,-26.6,5.2,2.),(8.8,-24.8,5.,1.9),(-8.9,-38.6,5.2,2.),(8.4,-38.8,5.,1.9),(-7.6,12.8,4.8,1.9)):
    planta(pi_pinyer,x,d,h,r)
for x,d,h in ((-4.2,12.4,4.4),(-3.4,13.2,4.7),(4.9,11.1,4.2),(8.8,-.6,4.6),(8.9,-1.7,4.2),(-6.2,-15.6,3.4),(-5.6,-15.8,3.),(8.9,-14.8,4.2),(9.1,-13.9,3.8)):
    planta(xiprer,x,d,h)
for x,d,h,r,kind in ((-1.4,12.9,2.9,1.1,'Alzina'),(1.4,12.4,2.6,1.,'Alzina'),(3.8,12.2,2.9,1.1,'Alzina'),(-7.8,-11.2,3.,1.15,'Plàtan'),(-9.9,-22.3,3.6,1.3,'Alzina'),(9.3,-16.6,3.4,1.2,'Plàtan'),(3.6,-24.6,3.2,1.25,'Plàtan'),
                     (-1.8,-23.1,2.6,1.,'Plàtan'),(-4.4,-38.8,3.4,1.3,'Plàtan'),(2.2,-40.,3.,1.1,'Plàtan'),(-9.2,-33.9,3.6,1.4,'Alzina'),(9.2,-32.4,3.5,1.3,'Alzina'),(-7.2,-26.8,3.2,1.2,'Plàtan')):
    planta(arbre,x,d,h,r,family=kind,close=True)

rng = Random(1968)
sotabosc(rng)
for a0,a1,tone in ((3.5,4.3,0),(5.12,5.92,0),(.6,1.4,3),(1.74,2.54,3)):
    x, d = glorieta_at
    parterre(x,d,terra+.09,a0,a1,2.35,2.95,tone,rng)
for u in (-6.2,-3.1,3.1,6.2):
    test(masia.child(u,-.3,0.),rng)

group('13  •  Rambla d’Ègara')
illes()
voravia_sud(rng)
transit(rng)
pits = Frame('Rambla • escocells')
for i,p in enumerate(near[3::4]):
    for s in (-2.7,2.75):
        x, d = beside(p,s)
        if d < 18.:
            pits.box(x,d,.03,.6,.6,.03,'Terra')
            arbre(soil.child(x,d,.02,rng.uniform(0.,360.)),rng.uniform(2.9,3.4),rng.uniform(1.1,1.3),rng,name='Plane trees • rambla',count=10)
for i,p in enumerate([p for p in via if 20. < p[1] < 50.][::4]):
    k = town.size(p[1])
    for s in (-2.75*k,2.75*k):
        x, d = beside(p,s)
        arbre(soil.child(x,d,town.ground(x,d),rng.uniform(0.,360.)),rng.uniform(2.6,3.)*k,rng.uniform(1.,1.2)*k,rng,name='Plane trees • rambla',count=7)
for i,p in enumerate([p for p in via if 21. < p[1] < 50.][::6]):
    k = town.size(p[1])
    x, d = beside(p,(2.4 if i%2 else -2.4)*k)
    fanal(pits.child(x,d,town.ground(x,d),degrees(p[2])+90.),1.9*k,i in (0,2,4),16.*k,True)
for i,p in enumerate(near[5::8]):
    x, d = beside(p,2.5 if i%2 else -2.5)
    if d < 18.:
        fanal(pits.child(x,d,.02,degrees(p[2])+90.),1.9,d > -54.,16.,True)
for i,p in enumerate(ponent[3::9]):
    x, d = beside(p,-1.6)
    if d < 15.:
        fanal(pits.child(x,d,.02),1.6,d > -50. and i%2 == 0,14.)
for i,p in enumerate(ponent[6::5]):
    x, d = beside(p,1.75)
    if d < 13.:
        arbre(soil.child(x,d,.02,rng.uniform(0.,360.)),rng.uniform(2.2,2.7),rng.uniform(.7,.85),rng,'Alzina',5,'Courtyard trees • carrer')
for x in (-7.6,-4.2,3.6,7.4):
    arbre(soil.child(x,-48.4,.02,rng.uniform(0.,360.)),rng.uniform(2.6,3.),rng.uniform(.95,1.1),rng,name='Plane trees • rambla')

group('14  •  Vapor Aymerich i centre')
ravine = [(25.4,4.),(24.6,14.),(23.6,24.),(22.6,34.),(21.6,45.),(20.4,57.),(19.,73.),(19.6,92.)]
for x,d,_ in smooth(ravine,3.4):
    town.hill(x,d,2.7*town.size(d)+.5,-.62*town.size(d))
town.hill(16.6,51.,4.4,1.,6.4)
vapor()
town.put(xemeneia(6.8,.34),2.2,24.4,town.turn,name='Vapor • xemeneia',haze=.02)
town.avenue([p[:2] for p in via if 18.6 < p[1] < 50.],6.2,trees=False,lamps=False)
town.avenue([p[:2] for p in via if p[1] > 49.2],6.2)
for p in via[::2]:
    if p[1] > 19.:
        town.reserve(p[0],p[1],1.7,(7. if p[1] < 50. else 4.5)*town.size(p[1]),p[2])
town.put(bd.church(7.2,1,wall='sandstone',trim='stone',roof=teula,cap='stone',head='crown',nave=.66),*town.spot(9.75,.426),-1.22,name='Catedral del Sant Esperit',flood=.35,haze=.1)
town.put(bd.tower(3.2,1.2,wall='stone',head='merlons',sides=16,clock=False),*town.spot(6.35,.434),0.,name='Torre del Palau',flood=.35,haze=.08)
egara()
town.put(castell(2.4,1.5),*town.spot(19.3,.444),.25,name='Castell de Vallparadís',flood=.4,haze=.1)
for i,(u,top,h) in enumerate(((-12.6,.45,4.),(-4.6,.436,3.2),(-9.2,.434,3.4),(19.6,.47,4.2),(-17.4,.43,3.2),(4.4,.424,3.))):
    town.put(bd.chimney(h,r=.05*h,tone='b0634a',bands=None,lights=False),*town.spot(u,top),0.,name='Xemeneia %d'%i)


def vall(x, d):
    return float(distance(ravine,np.float64(x),np.float64(d)))


def vallparadis(rng):
    """The near end of the green valley."""
    line, n = [p for p in smooth(ravine,1.) if 4. < p[1] < 37.], 12
    def at(i, j):
        x, d = beside(line[i],(j/n-.5)*8.6*town.size(line[i][1]))
        return xyz(x,d,town.ground(x,d)+.05)
    grid_mesh('Continuous park • Vallparadís',len(line)-1,n,lambda i,j: at(i,j),'Gespa')
    f = Frame('Troncs')
    for i in range(34):
        p = line[rng.randrange(len(line))]
        k = town.size(p[1])
        x, d = beside(p,rng.uniform(-3.7,3.7)*k)
        g = f.child(x,d,town.ground(x,d),rng.uniform(0.,360.))
        if i%4 == 0:
            pi_pinyer(g,rng.uniform(3.4,4.)*k,rng.uniform(1.3,1.6)*k,rng,8)
        elif i%4 == 1:
            xiprer(g,rng.uniform(3.,3.8)*k,rng)
        else:
            arbre(g,rng.uniform(2.4,3.)*k,rng.uniform(1.,1.3)*k,rng,rng.choice(('Alzina','Plàtan')),6)


def ciutat(x, d):
    """Where the town of the kit takes over from the houses along the streets."""
    if d < 36. and vall(x,d) < 4.6*town.size(d):
        return False
    return d > 18.4 or d > 5. and (x < -21.4 or x > 16. and float(distance(via,np.float64(x),np.float64(d))) > 9.6)


def barri(x, d):
    """Vallparadís is a green valley, the old town lies east of the Rambla, villas and flats around them."""
    if hypot((x-18.6)/4.6,(d-43.)/6.) < 1.:
        return 'field'                                 # the slope below the churches
    if vall(x,d) < 3.*town.size(d):
        return 'park'
    if d < (64. if x > 6. else 33.):
        return 'old'
    if d > 92. or (x < -14. and d < 40.):
        return 'villas'
    return 'estate' if (x*.31+d*.17)%7. < 1. else 'quarter'


town.fill(barri,walls=('f2e7d0','ecd6ac','dfb98a','f1ebdf','cc9570','dcc9aa','bd7f61'),roofs=('b9674a','c57a55','a9583e','cf8f68','b0694c'),roof=('flat','flat','gabled','hip'),
          old=('gabled','flat','gabled','hip'),rise=.17,floors=(2,2,3,3,4),slabs=(4,5,6),trees=('4d6638','688045','3c5736','7f8f4d'),lawn='7f9150',crops=('7f9150','8a9a58'),paving='b5a592',
          lit=.32,lamps=4,leafy=.9,cypress=.1,pines=.25,apron=.5,where=ciutat)
town.stats()
vallparadis(Random(1300))

group('15  •  Sant Llorenç del Munt')
bd.air(day='9fb8d6',evening='a896bd')
foot = skyline+.001
bd.mountains('Montseny',[(-31,.6),(6.,.9),(12.,1.5),(17.,2.1),(20.4,2.6),(23.,3.1),(25.6,2.9),(31,2.2)],206.,foot,haze=.52,rugged=.5,sky=.16,seed=4)
bd.mountains('Montcau i Obac',[(-31,3.5),(-26,3.3),(-20,2.9),(-15.,2.75),(-12.4,2.95),(-10.2,3.6),(-8.6,3.05),(-5.,2.9),(-1.,2.7),(2.6,2.3),(7.7,1.9),(12.7,2.1),(16.,1.8),(20.,1.4),(25.,1.1),(31.,.8)],
             184.,foot,haze=.38,rugged=.7,rock=('b08c80','86686a'),cover=('4f6a55','6d8058'),treeline=.8,canopy=.03,sky=.1,seed=7)
mola = bd.mountains('La Mola',[(-31,1.),(-15.,1.2),(-10.4,1.9),(-8.7,2.7),(-7.7,3.5),(-7.1,4.45),(-6.7,4.62),(-5.2,4.72),(-3.6,4.66),(-3.1,4.5),(-2.6,3.7),(-1.9,3.1),(-.6,2.6),(1.4,2.1),(4.4,1.75),(8.,1.5),(13.,1.2),(31,.8)],
                    164.,foot,haze=.25,rugged=.5,rock=('c39a86','94716a'),cover=('46624a','66784e'),treeline=.68,canopy=.03,sky=.07,seed=11)
peu = bd.hills('Matadepera',[(-31,1.8),(-25,1.5),(-20,1.75),(-15,1.2),(-11,1.6),(-7,1.2),(-3,1.55),(1,1.15),(4.6,1.5),(9,1.1),(13,1.45),(17,1.05),(21,1.35),(25,1.),(31,1.2)],
               130.,foot,haze=.17,woods=('40594a','647650'),canopy=.09,rugged=.4,lights=60,seed=5)
b = city_parts()
nau(b,0.,0.,.4,.8,.32,.46,wall='sandstone',roof='terracotta')
campanar(b,-.22,0.,.24,.1,.74,wall='sandstone',roof='terracotta')
x, d, z = mola.crest(-4.7)
bd.put(b,'Monestir de la Mola',x,d,z-.12,0.,haze=.34,flood=.3,paint=True)
# The sanatorium at the foot of the hills, now film studios, and the villas of Matadepera.
b = city_parts()
wall = bd.facade('e6dccb',.2,.14,lit=.2)
for x,y,w,h in ((0.,0.,1.1,.98),(-1.3,.1,1.5,.72),(1.3,.1,1.5,.72)):
    b.block(x,y,.5*h-.3,w,.6,h+.6,wall)
    b.block(x,y,h+.04,w+.05,.66,.08,'stone')
bd.put(b,'Hospital del Tòrax',*peu.slope(3.6,.62),.1,haze=.26,paint=True)
b, rng = city_parts(), Random(1910)
for u,count in ((-18.,14),(-12.2,18),(-7.4,12),(-1.6,16),(7.4,12),(12.6,18),(18.2,14)):
    for _ in range(count):
        x, d, z = peu.slope(u+rng.gauss(0.,1.),min(.97,rng.uniform(.62,.98)))
        w, h = rng.uniform(.22,.36), rng.uniform(.16,.24)
        b.block(x,d-.04,z+.3*h,w,.7*w,h*1.4,rng.choice(('cream','stone','ochre','sandstone')))
        b.block(x,d-.04,z+1.1*h,w*1.12,.8*w,h*.26,'terracotta')
bd.put(b,'Matadepera • torres',0.,0.,0.,haze=.32,paint=True)

group('16  •  Gent')
colla([(.4,-39.6,2),(-.8,-34.,1),(.6,-30.,3),(-1.2,-28.4,2),(-.4,-24.4,2),(1.9,-19.8,2),(-1.7,-18.,3),(.6,-14.6,2),(-3.9,-12.,1),(4.7,-12.2,2),(-3.4,-7.6,2),(3.9,-6.,1),(.4,-3.,3),(-3.,-2.6,1),(5.6,-1.6,2),
       (-9.4,2.4,3),(-9.8,-1.4,1),(-7.6,-8.2,2),(-9.4,-20.4,2),(-6.8,-14.5,1),(4.,-19.2,2),(7.4,-21.,2),(7.8,-28.6,2),(-8.2,-29.9,2),(-6.8,-36.4,3),(-4.6,-34.6,2),(-5.4,-31.8,2),(9.4,-8.,2),(5.,-40.,0),
       (-3.2,-47.8,2),(1.4,-44.6,2),(5.4,-47.6,3),(-8.,-42.2,1)]+[(*beside(p,-2.95 if i%2 else 3.2),1+i%3) for i,p in enumerate(near[8:-8:7])]+[(*beside(p,1.9 if i%2 else -2.),1+i%2) for i,p in enumerate(ponent[8:-10:11])],rng)
finish()

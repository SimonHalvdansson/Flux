"""Modena. The Ghirlandina beside the cathedral, with the yellow roof of the motor museum and the station on the railway in front.

The view looks south, bearing 189 degrees, from above the houses north of the railway, so a place that is west of another
stands to the right of it here. From left to right follow the museum (189 degrees) with the Ducal Palace (216) behind it, the
tower (220), the cathedral (221), the station (253) and the stadium (256). The horizon is pressed together the same way.
The tower stands north of the choir and shows left of the church, the west front with its rose looks to the right.
The Ducal Palace turns its back to the railway: its front with the three towers looks at the square on the far side, from here
they rise over the court and its loggias.

The museum is drawn at about 1 : 5, the tower at 1 : 9.5, the streets between them are much shorter. The cathedral is
turned some twenty degrees to the viewer to show the rose. Moved into the frame, each on its true side: the synagogue
stands between palace and tower, the votive church and San Francesco to the right of the cathedral, station, park and stadium
further right, ducal garden and the temple for the fallen on the left. Monte Cimone (200 degrees) rises between museum and
tower, Corno alle Scale (189) to the left of it. The quarter north of the line and its workshop are invented.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tan
from random import Random

from hillside import aim_camera

pitch, distance, target = 17., 234., 4.7
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage

plots = Plots()
caso = Random(1898)
lens = bd.Lens()
griglia = radians(-11.)    # the railway and the streets along it run down to the right


def lotto(u, v):
    """A place on the plan of the museum and the railway: u metres along the line, v metres away from it."""
    return 1.4+cos(griglia)*u-sin(griglia)*v, 1.2+sin(griglia)*u+cos(griglia)*v


def mef(u, v):
    """The same on the plan of the museum, which stands twelve metres further east, to the left of the tower."""
    return lotto(u-12.,v)


def grande(d):
    """Houses, trees and people grow towards the viewer. Everything from the railway on keeps its size."""
    return 1.+.017*max(0.,-d-15.)


for name,tone,shade in (
        ('Ocra modenese','eab565','c48d42'), ('Ocra chiara','f2cf8e','d3a963'), ('Arancio','e59a62','bd7444'), ('Rosso modenese','cf6f51','a54f39'),
        ('Rosa antico','e9b7a0','c79079'),
        ('Crema','f5e6c9','d9c49c'), ('Bianco','f6efe3','dacdba'), ('Avorio','f3e7d0','d8c6a6'), ('Salmone','e7a488','c27e65'),
        ('Lastre','b7ab9d','978a7d'), ('Selciato','a3968a','81756a'), ('Asfalto','6f6c6e','5a585b'), ('Cemento','bdb8ae','9d978d'),
        ('Cemento chiaro','d9d3c7','bdb6a9'), ('Lastra','cdc6ba','b0a89c'), ('Ciottoli','b8ab9b','94877a'), ('Ghiaia','d6c6a9','b19f82'),
            ('Massicciata','8f8379','6a6059'), ('Prato inglese','86a64c','5a7d38'),
        ('Orto','7a5f45','5a4432'), ('Verdura','6f9440','48692f'), ('Traversa','6b5a4d','4e4138')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Marmo bianco','f8f1e6','dccfbd'), ('Marmo rosa','ecc7b4','cc9a88')):
    surface(name,tone,.64,texture=(shade,(2.6,2.8,3.1),.012))
for name,tone,shade in (('Pietra bianca','f4ebdd','d6c8b4'), ('Pietra di Modena','f1dfcf','d2b3a1')):
    city_bond(surface(name,tone,.72,texture=(shade,(1.9,2.1,2.8),.016)),True,course=.085)
for name,tone,shade in (('Mattone antico','bb6b4d','8c4836'), ('Mattone','c67a58','985440'), ('Cotto rosato','d39a7c','ab7058')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.4,1.5,2.),.018)),course=.075)
for name,tone,shade in (('Coppo','c9694a','964630'), ('Coppo nuovo','d97e58','aa5a3d'), ('Coppo antico','b05f47','7b4031'),
                        ('Coppo chiaro','d89a72','a86f51'), ('Coppo bruno','9e5a47','6d3c30')):
    city_pantiles(name,tone,shade)
giallo = surface('Alluminio giallo','f6c800',.5,.02,('e8b600',(.7,.8,.9),.004))
giallo.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .16     # or the sky bleaches it
surface('Fuga gialla','d69400',.6)
surface('Piombo','93a39f',.42,.34,('6b7c79',(3.1,3.3,1.2),.01))
surface('Piombo chiaro','b7c3bd',.4,.32)
surface('Acciaio','c9ced1',.35,.5)
surface('Rotaia','a89c93',.3,.6)
surface('Ferro','3a3d40',.45,.35)
surface('Palo','8b9290',.5,.3)
surface('Legno','7b4f36',.6,texture=('523322',(4.,4.,.6),.012))
surface('Ombra','3a2f29',.85)
surface('Ombra chiara','8f7d6e',.85)
surface('Persiane verdi','4f7358',.62)
surface('Persiane brune','7f4f3a',.62)
surface('Persiane grigie','8f9a94',.62)
surface('Tela','fbf5e6',.7)
surface('Tela rossa','c9533f',.7)
surface('Tela ocra','edb95c',.7)
surface('Rosso corsa','d41f16',.22,.08)
surface('Gomma','2a2a2c',.7)
surface('Globo','ffe6b0',.3,glow=5.4)
surface('Oro','f0bf58',.28,.65)
surface('Treno bianco','f1f1ec',.35,.1)
surface('Treno verde','1f8a6c',.35,.1)
surface('Treno grigio','7d868b',.45,.2)
for name,tone,light,glow in (('Vetrata','223945','ffc27a',.17), ('Vetrata alta','3c5f70','ffcf8e',.08), ('Feritoia','1f2b32','ffb85c',.4),
                             ('Finestrino','27353e','ffd08a',.5), ('Rosone','4a4550','ffb765',.9), ('Serra','a9c6c6','ffe0b0',.12)):
    glass = surface(name,tone,.14,.3,glow=glow).node_tree.nodes['Principled BSDF']
    glass.inputs['Emission Color'].default_value = color(light)
intonaci = ('Ocra modenese','Ocra chiara','Arancio','Rosso modenese','Rosa antico','Crema','Salmone','Ocra modenese','Bianco','Ocra chiara','Rosa antico')
tegole = ('Coppo','Coppo nuovo','Coppo','Coppo antico','Coppo nuovo','Coppo bruno')
imposte = ('Persiane verdi','Persiane verdi','Persiane brune','Persiane grigie')
panes = ('cool','smoke','cool','smoke','curtain','amber','honey')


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
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def lati(q, w, l, all=False):
    """The walls of a block of w x l that the camera sees: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        a, b = f.point(0,0), f.point(0,1)
        if all or b[1]-a[1] > .06*hypot(b[0]-a[0],b[1]-a[1]):
            yield k, f, (l if k%2 else w), -(w if k%2 else l)/2


def linea(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]


def morbida(points, n):
    """n+1 evenly spaced points on a smooth curve through the given ones."""
    pts, dense = [points[0],*points,points[-1]], []
    for row in zip(pts,pts[1:],pts[2:],pts[3:]):
        for i in range(12):
            t = i/12
            dense.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(*row)))
    dense.append(points[-1])
    run = [0.]
    for p,q in zip(dense,dense[1:]):
        run.append(run[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    out, j = [], 0
    for i in range(n+1):
        s = run[-1]*i/n
        while j < len(run)-2 and run[j+1] < s:
            j += 1
        t = (s-run[j])/max(1e-9,run[j+1]-run[j])
        out.append(tuple(p+(q-p)*t for p,q in zip(dense[j],dense[j+1])))
    return out


def finestrone(f, u, y, z, w, h, ring='Marmo bianco', glass='smoke', b=.045, n=8):
    """A round-headed window in a stone ring."""
    arch(f,u,y-.014,z-.03,w+2*b,h+b+.03,w/2+b,ring,n)
    arch(f,u,y-.026,z,w,h,w/2,glass,n)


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


def falde(q, w, l, z, rise, m, wall, over=.1, colmo='Coppo chiaro'):
    """A gable roof over a plan of w x l centred on q. The ridge runs along v."""
    a, b = w/2+over, l/2+over
    drop = rise*over/(w/2)
    for s in (-1,1):
        pts = [(s*a,-b,z-drop),(s*a,b,z-drop),(0.,b,z+rise),(0.,-b,z+rise)]
        q.face(pts if s > 0 else pts[::-1],m)
        low = [(x,y,h-.05) for x,y,h in pts]
        q.face(low[::-1] if s > 0 else low,m)
        q.face([low[0],low[1],pts[1],pts[0]] if s > 0 else [low[1],low[0],pts[0],pts[1]],m)
        for v in (-b,b):
            f = [(s*a,v,z-drop-.05),(s*a,v,z-drop),(0.,v,z+rise),(0.,v,z+rise-.05)]
            q.face(f if s*v > 0 else f[::-1],m)
        tri = [(-w/2,s*l/2,z),(w/2,s*l/2,z),(0.,s*l/2,z+rise)]
        q.face(tri if s < 0 else tri[::-1],wall)
    q.tube((0,-b,z+rise+.01),(0,b,z+rise+.01),.045,colmo,n=6)


def tetto(q, w, l, z, rise, m, style='padiglione', o=.12, wall=None, colmo='Coppo chiaro'):
    """A low roof of curved tiles over a plan of w x l that is centred on q."""
    if style in ('capanna','fronte'):
        f = q if style == 'fronte' else Plot(q,0,0,0,pi/2)
        falde(f,*((w,l) if style == 'fronte' else (l,w)),z,rise,m,wall,o,colmo)
        return
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-.94*b),.01) if w >= l else (.01,max(.03,b-.94*a))
    base = [(-a,-b),(a,-b),(a,b),(-a,b)]
    top = [(-e,-g),(e,-g),(e,g),(-e,g)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(s,t) in zip(base,top):
        q.tube((u,v,z+.01),(s,t,z+rise),.034,colmo,n=5)
    if max(e,g) > .05:
        q.tube((-e,-g,z+rise),(e,g,z+rise),.042,colmo,n=6)


def archetti(f, u0, u1, y, z, r=.05, m='Marmo bianco', dark='Ombra chiara'):
    """A corbel table: small round arches that hang below a string course at z."""
    n = max(2,round((u1-u0)/(2.6*r)))
    step = (u1-u0)/n
    for i in range(n):
        arch(f,u0+(i+.5)*step,y-.012,z-2.1*r,1.8*r,2.*r,.9*r,dark,5)
    for i in range(n+1):
        f.block(u0+i*step,y-.012,z-1.9*r,.6*r,.03,1.*r,m)


def luci(f, u, y, z, n, w, h, gap=.035, glass='Ombra', ring='Marmo bianco'):
    """n arched lights side by side with columns between them and a sill."""
    for i in range(n):
        c = u+(i-(n-1)/2)*(w+gap)
        arch(f,c,y-.014,z,w,h,w/2,glass,8)
        archivolt(f,c,y-.036,z+h-w/2,w/2,w/2,.024,.03,ring,8)
    for i in range(n+1):
        c = u+(i-n/2)*(w+gap)
        f.vertical(c,y-.026,z,z+h-w/2,.016,ring,n=6)
        f.block(c,y-.026,z+h-w/2,.05,.05,.03,ring)
    f.block(u,y-.026,z-.02,n*(w+gap)+.08,.07,.04,ring)


def balaustra(f, u, y, z, w, h=.17, step=.1, m='Marmo bianco'):
    f.block(u,y,z+.015,w,.06,.03,m)
    f.block(u,y,z+h,w,.06,.035,m)
    n = max(3,round(w/step))
    for i in range(n):
        f.block(u+((i+.5)/n-.5)*w,y,z+h/2,.03,.035,h-.04,m)


def prisma(q, rows, m, sides=8):
    """A tower with a side towards the front, from pairs of height and apothem."""
    lathe(q,0,0,[(z,a/cos(pi/sides)) for z,a in rows],m,sides,pi/sides)


# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Museo')
costole = 72
fronte = morbida([(-6.9,3.5,1.05),(-5.2,3.35,1.5),(-3.3,2.6,1.85),(-1.7,1.1,2.02),(-.75,-.9,1.95),(-.2,-2.9,1.6),(.9,-5.,.85)],costole)
giro = morbida([(-6.9,3.5,1.05),(-7.2,5.,.5),(-4.6,6.1,.34),(-.6,6.4,.32),(3.4,5.9,.32),(6.8,4.2,.32),(8.7,1.4,.32),(8.7,-1.9,.32),
                (6.8,-4.3,.32),(3.7,-5.5,.36),(.9,-5.,.85)],costole)


def guscio(t, s):
    """The bonnet. t runs along the glass front, s from there over the crest down to the ground on the far side."""
    i = min(costole-1,int(t*costole))
    k = t*costole-i
    a, b = ([p+(q-p)*k for p,q in zip(row[i],row[i+1])] for row in (fronte,giro))
    crest = a[2]+.42*sin(pi*min(1.,max(0.,t)))**.8
    if s < .24:
        z = a[2]+(crest-a[2])*(1-((.24-s)/.24)**2)
    else:
        z = b[2]+(crest-b[2])*max(0.,1-((s-.24)/.76)**2.3)**.62
    return a[0]+(b[0]-a[0])*s, a[1]+(b[1]-a[1])*s, z


def museo():
    fine = [0.,.03,.07,.12,.18,.24,.31,.38,.45,.52,.59,.66,.73,.79,.85,.9,.94,.97,.99,1.]
    def pelle(i, j):
        u, v, z = guscio(i/(2*costole),fine[j])
        return xyz(*mef(u,v),z)
    grid_mesh('Museo • cofano',2*costole,len(fine)-1,pelle,'Alluminio giallo')
    p = city_parts()
    q = Plot(p,*mef(0,0),0.,griglia)
    # The strips of aluminium run over the crest, every third joint shows.
    for i in range(3,costole-2,3):
        t = i/costole
        for a,b in zip(fine[1:],fine[2:-1]):
            e = .0011
            q.face([(u,v,z+.007) for u,v,z in (guscio(t-e,a),guscio(t-e,b),guscio(t+e,b),guscio(t+e,a))][::-1],'Fuga gialla')
    # Ten slits like the vents of a bonnet. The skin swells up to each of them, and their mouths look at the viewer.
    n, m = 22, 6
    for i,(t,a,b) in enumerate((t,a,b) for t in (.915,.845,.768,.685,.594) for a,b in ((.27,.5),(.57,.8))):
        def branchia(j, k):
            s, back = a+(b-a)*j/n, k/m
            u, v, z = guscio(t-.055*back,s)
            return xyz(*mef(u,v),z-.006+.2*sin(pi*j/n)**.7*(1-back)**1.6*(1+1.6*back))
        grid_mesh(f'Museo • feritoia {i+1}',n,m,branchia,'Alluminio giallo')
        for j in range(n):
            (u,v,z), (c,e,f) = guscio(t,a+(b-a)*j/n), guscio(t,a+(b-a)*(j+1)/n)
            h, k = (.2*sin(pi*i/n)**.7 for i in (j,j+1))
            q.face([(u,v,z-.02),(c,e,f-.02),(c,e,f+k-.012),(u,v,z+h-.012)],'Feritoia')
    # The lip over the glass, its soffit, and the glass itself, which leans out by twelve degrees.
    lip, low, head, foot = [], [], [], []
    for i,(u,v,z) in enumerate(fronte):
        (a,b,_), (c,e,_) = fronte[max(0,i-1)], fronte[min(costole,i+1)]
        k = hypot(c-a,e-b)
        nu, nv = (e-b)/k, -(c-a)/k                # towards the forecourt
        room = min(1.,i/5,(costole-i)/5)
        lip.append((u,v,z))
        low.append((u-.02*nu,v-.02*nv,z-.15*min(1.,.3+room)))
        o = .05+.36*room
        head.append((u-o*nu,v-o*nv,z-.17))
        o += tan(radians(12.5))*(z-.17)
        foot.append((u-o*nu,v-o*nv,.04))
    for i in range(costole):
        q.face([low[i],low[i+1],lip[i+1],lip[i]],'Alluminio giallo')
        q.face([head[i],head[i+1],low[i+1],low[i]],'Bianco')
        if 2 <= i < costole-2:
            rows = [[tuple(f+(h-f)*s for f,h in zip(foot[j],head[j])) for j in (i,i+1)] for s in (0.,.37,.69,1.)]
            for k,((a,b),(c,e)) in enumerate(zip(rows,rows[1:])):
                q.face([a,b,e,c],'Vetrata' if k < 2 else 'Vetrata alta')
        if 2 <= i <= costole-2 and i%2 == 0:
            q.tube(foot[i],head[i],.017,'Acciaio',n=4)
    for s in (.37,.69):
        for i in range(2,costole-2):
            a, b = ([f+(h-f)*s for f,h in zip(foot[j],head[j])] for j in (i,i+1))
            q.tube(a,b,.009,'Acciaio',n=3)
    # The plinth under the rim, and the step in front of the glass.
    for i in range(costole):
        (a,b,z), (c,e,h) = giro[i], giro[i+1]
        q.face([(c,e,h-.06),(a,b,z-.06),(a,b,z),(c,e,h)],'Fuga gialla')
        a, b, c, e = .985*a, .985*b, .985*c, .985*e
        q.face([(c,e,-.05),(a,b,-.05),(a,b,z-.05),(c,e,h-.05)],'Cemento')
    p.draw('Museo • vetrata e feritoie',0,0,0)
    return foot, head


piede, testa = museo()
plots.reserve(*mef(.4,.3),20.6,13.4,griglia,fixed=True)
vecchia, asse_vecchia = mef(-8.2,-2.4), griglia-radians(14.)


def casa_natale():
    """The brick workshop and the house beside it, both about 1830."""
    p = city_parts()
    q = Plot(p,*vecchia,0.,asse_vecchia)
    def porta(f, u, y, w, h, glass='honey'):
        arch(f,u,y-.014,0.,w+.12,h+.06,(w+.12)*.3,'Marmo bianco',8)
        arch(f,u,y-.026,0.,w,h,w*.3,glass,8)
        for s in (-.22,.22):
            f.block(u+s*w,y-.034,.42*h,.022,.016,.84*h,'Persiane verdi')
        f.block(u,y-.034,.62*h,w,.016,.03,'Persiane verdi')
    o = Plot(q,0,-1.24)
    o.block(0,0,.54,1.96,4.42,1.48,'Mattone antico')
    falde(o,1.96,4.42,1.28,.52,'Coppo antico','Mattone antico',.1)
    for k,f,span,y in lati(o,1.96,4.42):
        f.block(0,y,.05,span+.05,.06,.16,'Marmo rosa')
        f.block(0,y-.01,1.25,span+.06,.08,.05,'Marmo bianco')
        if k == 0:
            porta(f,0,y,.52,.92,'Persiane verdi')
            for s in (-1,1):
                finestra(f,s*.66,y,.42,.24,.46,'Marmo bianco',None)
            arch(f,0,y-.02,1.36,.22,.22,.11,'Ombra',8)
        else:
            for i in range(6):
                u = (i-2.5)*.7
                if i%2:
                    porta(f,u,y,.44,.86,caso.choice(('honey','amber')))
                else:
                    finestra(f,u,y,.4,.26,.52,'Marmo bianco',None,glass=caso.choice(('cool','honey')))
    o = Plot(q,.06,2.2)
    o.block(0,0,.8,2.3,2.4,2.,'Mattone antico')
    tetto(o,2.3,2.4,1.8,.46,'Coppo','padiglione',.12)
    for k,f,span,y in lati(o,2.3,2.4):
        for z in (.92,1.77):
            f.block(0,y-.01,z,span+.06,.08,.05,'Marmo bianco')
        for i in range(3):
            for j in range(2):
                finestra(f,(i-1)*.7,y,.3+.9*j,.2,.42,'Marmo bianco','Persiane verdi')
    camino(o,-.5,.3,1.9,2.5,.15)
    camino(o,.62,-.2,1.9,2.42,.15)
    p.draw('Casa natale e officina',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Ghirlandina')
torre, asse_torre = (-1.,13.6), radians(-17.)


def ghirlandina():
    p = city_parts()
    q = Plot(p,*torre,0.,asse_torre)
    piani = (0.,1.,1.86,2.72,3.58,4.44,5.4)
    for j,(z0,z1) in enumerate(zip(piani,piani[1:])):
        w = 1.36-.016*j
        q.block(0,0,(z0+z1)/2-(.2 if j == 0 else 0.),w,w,z1-z0+(.4 if j == 0 else 0.),'Pietra bianca')
        q.block(0,0,z1-.035,w+.12,w+.12,.07,'Marmo bianco')
        q.block(0,0,z1-.085,w+.05,w+.05,.03,'Marmo rosa')
        for k,f,span,y in lati(q,w,w):
            for s in (-1,1):
                f.block(s*(w/2-.08),y-.014,(z0+z1)/2-.04,.17,.04,z1-z0-.1,'Marmo bianco')
            archetti(f,-w/2+.17,w/2-.17,y,z1-.1,.044)
            if j == 0:
                f.block(0,y-.03,.14,span+.12,.08,.28,'Marmo rosa')
                finestrone(f,0,y,.46,.09,.26,b=.03)
            elif j == 1:
                finestrone(f,0,y,z0+.2,.13,.42,b=.035)
            elif j == 2:
                luci(f,0,y,z0+.17,2,.13,.44)
            elif j == 3:
                luci(f,0,y,z0+.16,2,.17,.49)
            elif j == 4:
                luci(f,0,y,z0+.15,3,.155,.5)
            else:
                luci(f,0,y,z0+.12,3,.235,.62,.045)
    # The first garland on the square shaft, the second one round the foot of the spire.
    top = piani[-1]
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        balaustra(f,0,-.66,top,1.34,.18,.11)
        lathe(f,.66,-.66,[(top,.05),(top+.24,.05),(top+.26,.065),(top+.42,.008)],'Marmo bianco',6)
    a = .52
    prisma(q,[(top-.02,a+.05),(top+.1,a+.05),(top+.12,a),(top+1.02,a)],'Pietra bianca')
    prisma(q,[(top+.96,a),(top+1.,a+.05),(top+1.05,a+.09),(top+1.1,a+.09)],'Marmo bianco')
    side = 2*a*tan(pi/8)
    for k in range(8):
        f = Plot(q,0,0,0,k*pi/4)
        luci(f,0,-a,top+.2,2,.115,.58,.03)
        archetti(f,-side/2+.03,side/2-.03,-a,top+.98,.034)
        g = Plot(q,0,0,0,k*pi/4+pi/8)
        g.vertical(0,-a/cos(pi/8),top+.1,top+.98,.028,'Marmo bianco',n=6)
        e = a+.05
        balaustra(f,0,-e,top+1.1,2*e*tan(pi/8),.17,.1)
        g.vertical(0,-e/cos(pi/8),top+1.1,top+1.34,.026,'Marmo bianco',.01,n=5)
    z, tip = top+1.1, 8.86
    prisma(q,[(z-.02,.43),(z+.12,.43),(tip,.028)],'Pietra bianca')
    for k in range(8):
        g = Plot(q,0,0,0,k*pi/4+pi/8)
        g.tube((0,-.43/cos(pi/8),z+.1),(0,-.028,tip),.018,'Marmo bianco',.01,n=4)
        f = Plot(q,0,0,0,k*pi/4)
        for h,s in ((z+.2,1.),(z+1.02,.68)) if k%2 else ((z+.2,1.),):
            y = -.43+(h-z)*.402/2.2
            f.block(0,y,h+.12*s,.17*s,.12*s,.26*s,'Marmo bianco')
            arch(f,0,y-.06*s-.008,h+.03*s,.095*s,.19*s,.047*s,'Ombra',6)
            f.face([(-.11*s,y-.075*s,h+.25*s),(.11*s,y-.075*s,h+.25*s),(0,y-.075*s,h+.4*s)],'Marmo bianco')
            for t in (-1,1):
                e = [(t*.11*s,y-.075*s,h+.25*s),(t*.11*s,y+.12*s,h+.25*s),(0,y+.16*s,h+.4*s),(0,y-.075*s,h+.4*s)]
                f.face(e if t > 0 else e[::-1],'Marmo bianco')
    lathe(q,0,0,[(tip-.02,.03),(tip+.02,.075),(tip+.075,.098),(tip+.13,.075),(tip+.17,.02)],'Oro',12)
    q.block(0,0,tip+.27,.024,.024,.24,'Oro')
    q.block(0,0,tip+.3,.13,.024,.024,'Oro')
    p.draw('Ghirlandina',0,0,0)
    plots.reserve(*torre,2.,2.,asse_torre,fixed=True)
    return q


torre_q = ghirlandina()


# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Duomo')
asse_duomo = radians(-28.)
sede = -2.3,-2.64           # the tower on the plan of the church
duomo_at = (torre[0]-cos(asse_duomo)*sede[0]+sin(asse_duomo)*sede[1], torre[1]-sin(asse_duomo)*sede[0]-cos(asse_duomo)*sede[1])


def abside(q, u, v, r, z0, z1, turn, wall, gallery=0, lights=3, rise=.5):
    """Half a cylinder under half a cone. It bulges towards local -v, turned about (u, v)."""
    f, n = Plot(q,u,v,0.,turn), 12
    pts = [(r*cos(pi+pi*i/n),r*sin(pi+pi*i/n)) for i in range(n+1)]
    for (a,b),(c,e) in zip(pts,pts[1:]):
        f.face([(a,b,z0),(c,e,z0),(c,e,z1),(a,b,z1)],wall)
        f.face([(1.06*a,1.06*b,z1),(1.06*c,1.06*e,z1),(1.06*c,1.06*e,z1+.06),(1.06*a,1.06*b,z1+.06)],'Marmo bianco')
        f.face([(a,b,z1),(c,e,z1),(1.06*c,1.06*e,z1),(1.06*a,1.06*b,z1)][::-1],'Marmo bianco')
        f.face([(1.06*a,1.06*b,z1+.06),(1.06*c,1.06*e,z1+.06),(0.,0.,z1+.06+rise*r)],'Coppo')
    for i in range(lights):
        g = Plot(f,0,0,0,(i-(lights-1)/2)*pi/(lights+.4))
        finestrone(g,0.,-r*.99,z0+.3*(z1-z0),.2*r,.26*(z1-z0),b=.03,n=6)
    for i in range(gallery):
        g = Plot(f,0,0,0,((i+.5)/gallery-.5)*pi*.96)
        arch(g,0,-r*.995-.012,z1-.46,.115,.32,.0575,'Ombra',6)
        g.vertical(.5*pi*.96*r/gallery,-r-.015,z1-.46,z1-.2,.014,'Marmo bianco',n=5)
        g.block(0,-r,z1-.5,.96*pi*r/gallery,.07,.04,'Marmo bianco')


def protiro(f, y, w, deep, h, tier):
    """A porch on two columns that stand on lions, with an open room above it and a gable."""
    r = .36*w
    for s in (-1,1):
        f.block(s*.4*w,y-deep+.09,.07,.13,.24,.14,'Marmo rosa')
        lathe(f,s*.4*w,y-deep-.02,[(.12,.05),(.19,.065),(.25,.045)],'Marmo rosa',6)
        f.vertical(s*.4*w,y-deep+.08,.14,h-r-.09,.032,'Marmo rosa',n=8)
        f.block(s*.4*w,y-deep+.08,h-r-.06,.1,.1,.07,'Marmo bianco')
        f.block(s*(.5*w-.045),y-deep/2+.05,h-.5*r,.09,deep-.1,r+.06,'Marmo bianco')
    arcata(f,-w/2,w/2,y-deep,h-r-.03,h,1,r,h-r-.03+.02,.1,'Marmo bianco',steps=12)
    f.block(0,y-deep/2,h+.025,w+.08,deep+.06,.05,'Marmo bianco')
    top = h+.05
    f.block(0,y-deep/2+.03,top+tier/2,w-.12,deep-.1,tier,'Marmo bianco')
    for i in (-1,0,1):
        arch(f,i*.26*w,y-deep+.08-.012,top+.03,.19*w,tier-.08,.095*w,'Ombra',7)
    falde(Plot(f,0,y-deep/2+.02),w-.06,deep,top+tier,.24*w,'Coppo','Marmo bianco',.05)


def duomo():
    p = city_parts()
    q = Plot(p,*duomo_at,0.,asse_duomo)
    L, A, N = 3.7, 1.46, .76                     # half the length, half the width with the aisles, half the nave
    ha, hb, hn, hr = 1.68, 2.12, 2.84, 3.46      # eaves and top of the aisles, eaves and ridge of the nave
    q.block(0,0,ha/2-.2,2*L,2*A,ha+.4,'Pietra di Modena')
    q.block(0,0,(hn+ha)/2,2*L-.02,2*N,hn-ha,'Cotto rosato')
    for s in (-1,1):
        pts = [(-L-.06,s*(A+.1),ha),(L-.05,s*(A+.1),ha),(L-.05,s*N,hb),(-L-.06,s*N,hb)]
        q.face(pts if s < 0 else pts[::-1],'Coppo')
        q.block(-.02,s*(A+.02),ha-.04,2*L+.08,.14,.07,'Marmo bianco')
    falde(Plot(q,0,0,0,pi/2),2*N,2*L-.1,hn,hr-hn,'Coppo','Cotto rosato',.08)
    # Tall blind arches on half columns run round the whole church. Each one holds three arches of the gallery.
    n = 9
    t = 2*L/n
    q.block(0,-A-.03,.06,2*L+.1,.1,.2,'Marmo rosa')
    for i in range(n+1):
        u = max(-L+.04,min(L-.04,-L+i*t))
        q.vertical(u,-A-.02,.1,1.16,.036,'Marmo bianco',n=7)
        q.block(u,-A-.02,1.16,.1,.1,.06,'Marmo bianco')
        q.block(u,-N-.015,(hb+hn)/2,.08,.04,hn-hb,'Mattone')
    q.block(0,-A-.02,.83,2*L,.07,.05,'Marmo bianco')
    for i in range(n):
        c = -L+(i+.5)*t
        finestrone(q,c,-N,hb+.16,.13,.36,b=.03,n=6)
        if i == 5:
            continue
        archivolt(q,c,-A-.05,1.17,.345,.345,.05,.06,'Marmo bianco',12)
        for j in (-1,0,1):
            arch(q,c+.19*j,-A-.014,.86,.15,.36,.075,'Ombra',7)
        for j in (-.5,.5):
            q.vertical(c+.19*j,-A-.02,.86,1.14,.015,'Marmo bianco',n=5)
        if i%2 == 0:
            finestrone(q,c,-A,.38,.1,.26,b=.03,n=6)
    archetti(q,-L+.08,L-.12,-N,hn-.05,.042)
    f = Plot(q,-L+5.5*t,0.)
    protiro(f,-A,.74,.5,1.06,.36)
    arch(f,0,-A-.014,0.,.46,.84,.23,'Marmo rosa',10)
    arch(f,0,-A-.026,0.,.34,.74,.17,'Legno',10)
    # The west front with its rose, two piers and three doors.
    f, y = Plot(q,0,0,0,pi/2), -L-.08
    polygon(f,[(-A-.03,-.1),(A+.03,-.1),(A+.03,ha+.1),(N+.06,hb+.14),(N+.06,hn+.14),(0,hr+.24),(-N-.06,hn+.14),(-N-.06,hb+.14),(-A-.03,ha+.1)],
            y,.3,'Pietra di Modena')
    for s in (-1,1):
        for (a,z),(b,h) in (((A+.09,ha+.06),(N+.12,hb+.13)),((N+.12,hn+.1),(0,hr+.24))):
            strip = [(s*a,z),(s*b,h),(s*b,h+.07),(s*a,z+.07)]
            polygon(f,strip[::-1] if s > 0 else strip,y-.05,.4,'Marmo bianco')
        f.block(s*(N+.02),y-.05,(hn+.3)/2,.17,.12,hn+.3,'Marmo bianco')
        f.block(s*(N+.02),y+.02,hn+.42,.2,.24,.26,'Pietra bianca')
        lathe(f,s*(N+.02),y+.02,[(hn+.55,.17),(hn+.6,.17),(hn+.98,.015)],'Pietra bianca',4,pi/4)
        f.block(s*(A-.05),y-.02,ha/2,.14,.06,ha,'Marmo bianco')
        for c,r in ((1.12,.25),(.56,.15)):
            archivolt(f,s*c,y-.04,1.2,r,r,.04,.05,'Marmo bianco',10)
            for j in (-1,0,1) if r > .2 else (-.5,.5):
                arch(f,s*c+.145*j,y-.014,.98,.11,.29,.055,'Ombra',6)
        arch(f,s*1.12,y-.014,0.,.36,.72,.18,'Marmo bianco',9)
        arch(f,s*1.12,y-.026,0.,.25,.62,.125,'Legno',9)
    f.block(0,y-.02,.95,2*A,.07,.05,'Marmo bianco')
    f.block(0,y-.02,.08,2*A+.1,.1,.2,'Marmo rosa')
    z, r = 2.32, .43
    f.face([(r*cos(2*pi*i/24),y-.014,z+r*sin(2*pi*i/24)) for i in range(24)],'Rosone')
    archivolt(f,0,y-.06,z,r,r,.085,.07,'Marmo bianco',28,0.,2*pi)
    archivolt(f,0,y-.05,z,.09,.09,.035,.05,'Marmo bianco',14,0.,2*pi)
    for i in range(16):
        a = 2*pi*i/16
        f.tube((.11*cos(a),y-.03,z+.11*sin(a)),(r*cos(a),y-.03,z+r*sin(a)),.012,'Marmo bianco',n=4)
    protiro(f,y,.92,.56,1.22,.4)
    arch(f,0,y-.014,0.,.56,.98,.28,'Marmo rosa',10)
    arch(f,0,y-.026,0.,.42,.86,.21,'Legno',10)
    lathe(f,0,y+.1,[(hr+.26,.06),(hr+.42,.05),(hr+.52,.03),(hr+.6,.035),(hr+.64,.01)],'Marmo bianco',6)
    # Three apses at the east end between two slender turrets.
    abside(q,-L+.02,0,.64,-.2,2.02,-pi/2,'Pietra di Modena',9)
    for s in (-1,1):
        abside(q,-L+.02,s*1.08,.35,-.2,1.36,-pi/2,'Pietra di Modena',5,1)
        lathe(q,-L+.05,s*(N-.04),[(ha,.1),(hn+.44,.1),(hn+.44,.13),(hn+.5,.13),(hn+.92,.012)],'Pietra bianca',8)
    # Two arches tie the tower to the choir.
    for s in (-1,1):
        g = Plot(q,sede[0]+.44*s,0,0,pi/2)
        archivolt(g,-1.71,-.05,.92,.2,.36,.09,.1,'Pietra bianca',10)
        q.block(sede[0]+.44*s,-1.71,1.47,.1,.56,.16,'Pietra bianca')
    p.draw('Duomo',0,0,0)
    plots.reserve(duomo_at[0]-.3,duomo_at[1]+.1,8.8,3.7,asse_duomo,fixed=True)
    return q


duomo_q = duomo()


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Palazzo Ducale')
ducale, asse_ducale = (-9.,13.9), radians(-12.)


def corte(q, w, l, wing, h, wall, roof, dress, loggia):
    """Four wings round a court. dress(k, f, span, y) adds the outer walls, loggia(f, span, y) those towards the court."""
    rise, o = .19*wing+.1, .1
    a, b, top = w/2, l/2, h+rise
    ring = lambda i,j: [(-i,-j),(i,-j),(i,j),(-i,j)]
    out, ridge, hole = ring(a+o,b+o), ring(a-wing/2,b-wing/2), ring(a-wing-o+.2,b-wing-o+.2)
    for k in range(4):
        e = (k+1)%4
        q.face([(*out[k],h),(*out[e],h),(*ridge[e],top),(*ridge[k],top)],roof)
        q.face([(*ridge[k],top),(*ridge[e],top),(*hole[e],h),(*hole[k],h)],roof)
        q.face([(*out[k],h-.05),(*out[e],h-.05),(*out[e],h),(*out[k],h)],roof)
        q.tube((*ridge[k],top),(*ridge[e],top),.04,'Coppo chiaro',n=5)
        q.tube((*out[k],h),(*ridge[k],top),.034,'Coppo chiaro',n=5)
    for k,f,span,y in lati(q,w,l,True):
        f.face([(-span/2,y,-.3),(span/2,y,-.3),(span/2,y,h),(-span/2,y,h)],wall)
        if f.point(0,1)[1] > f.point(0,0)[1]:
            dress(k,f,span,y)
        else:
            # The far wings turn their loggias to the court, and to the camera.
            i = Plot(q,0,0,0,(k+2)*pi/2)
            e, plane = span-2*wing+.2, (b if k%2 == 0 else a)-wing
            i.face([(-e/2,plane,0.),(e/2,plane,0.),(e/2,plane,h),(-e/2,plane,h)],wall)
            loggia(i,e,plane)
    q.block(0,0,0.,w-2*wing,l-2*wing,.05,'Lastre')


def statua(f, u, y, z, h=.34):
    lathe(f,u,y,[(z,.16*h),(z+.12*h,.16*h),(z+.14*h,.11*h),(z+.62*h,.14*h),(z+.8*h,.05*h),(z+.88*h,.08*h),(z+h,.03*h)],'Marmo bianco',6)


def palazzo_ducale():
    p = city_parts()
    q = Plot(p,*ducale,0.,asse_ducale)
    w, l, wing, h = 8.2, 5.3, 1.35, 2.36
    def dress(k, f, span, y):
        n = round(span/.55)
        for i in range(n):
            u = ((i+.5)/n-.5)*span*.97
            if k == 0 and abs(u) < .3:
                arch(f,u,y-.014,0.,.5,.72,.25,'Marmo bianco',10)
                arch(f,u,y-.026,0.,.36,.62,.18,'Ombra',10)
            else:
                quad(f,u,y-.012,.19,.22,.36,'Marmo bianco')
                quad(f,u,y-.022,.22,.15,.29,caso.choice(('smoke','cool','smoke')))
            quad(f,u,y-.012,.9,.25,.5,'Marmo bianco')
            quad(f,u,y-.022,.93,.17,.43,caso.choice(panes))
            f.face([(u-.16,y-.03,1.42),(u+.16,y-.03,1.42),(u,y-.03,1.52)],'Marmo bianco')
            quad(f,u,y-.012,1.75,.22,.32,'Marmo bianco')
            quad(f,u,y-.022,1.78,.15,.26,caso.choice(panes))
        for z,m in ((.76,'Marmo bianco'),(1.62,'Marmo bianco'),(h-.05,'Marmo bianco')):
            f.block(0,y-.01,z,span+.06,.08,.06,m)
        for s in (-1,1):
            f.block(s*(span/2-.08),y-.01,h/2,.18,.05,h,'Marmo bianco')
    def loggia(f, span, y):
        n = max(3,round(span/.6))
        for i in range(n):
            u = ((i+.5)/n-.5)*span
            for z,k in ((.1,.72),(1.22,.78)):
                arch(f,u,y-.014,z,.8*span/n,k,.4*span/n,'Marmo bianco',9)
                arch(f,u,y-.026,z,.62*span/n,k-.07,.31*span/n,'Ombra',9)
        f.block(0,y-.02,1.12,span,.1,.08,'Marmo bianco')
        f.block(0,y-.02,h-.12,span,.1,.08,'Marmo bianco')
    corte(q,w,l,wing,h,'Avorio','Coppo',dress,loggia)
    for u,side,top,rows in ((0.,2.,4.16,2),(-w/2+.77,1.56,3.24,1),(w/2-.77,1.56,3.24,1)):
        t = Plot(q,u,l/2-.72)
        t.block(0,0,top/2,side,1.56,top,'Avorio')
        t.block(0,0,h+.04,side+.12,1.68,.08,'Marmo bianco')
        t.block(0,0,top+.02,side+.2,1.76,.1,'Marmo bianco')
        for k,f,span,y in lati(t,side,1.56):
            for s in (-1,1):
                f.block(s*(span/2-.07),y-.01,(h+top)/2,.16,.05,top-h,'Marmo bianco')
            n = 3 if span > 1.8 else 2
            for j in range(rows):
                z = h+.2+.86*j
                for i in range(n):
                    finestrone(f,(i-(n-1)/2)*.5,y,z,.2,.46,glass=caso.choice(('smoke','cool','honey')),b=.04)
                if j:
                    f.block(0,y-.01,z-.1,span+.06,.07,.05,'Marmo bianco')
        for k in range(4):
            f = Plot(t,0,0,0,k*pi/2)
            span, y = (1.56,-side/2) if k%2 else (side,-.78)
            balaustra(f,0,y,top+.07,span,.18,.12)
            for i in range(3 if span > 1.8 else 2):
                statua(f,(i/(2 if span > 1.8 else 1)-.5)*span,y,top+.24)
        tetto(t,side-.3,1.2,top+.08,.2,'Coppo','padiglione',.02)
    q.vertical(0,l/2-.72,4.3,5.12,.018,'Acciaio',n=5)
    for u,v in ((-2.6,-1.9),(1.5,-2.),(3.4,-.6),(-3.5,.4)):
        camino(q,u,v,h+.1,h+.62,.16)
    p.draw('Palazzo Ducale',0,0,0)
    x, d, z = q.point(0,l/2-.72,5.1)
    tricolour('Palazzo Ducale • bandiera',x,d,z,.56,('2f8a57','f7f3ea','c9342c'),.16,vertical=True)
    plots.reserve(*ducale,w+.5,l+.5,asse_ducale,fixed=True)
    return q


# ---------------------------------------------------------------------------------------------------------------------
# Houses
def finestra(f, u, y, z, w, h, trim, shutter, detail=2, glass=None):
    """A casement with a surround and open shutters in the wall v = y."""
    glass = glass or caso.choice(panes)
    quad(f,u,y-.012,z-.035,w+.08,h+.07,trim)
    quad(f,u,y-.022,z,w,h,glass)
    if detail < 2:
        if shutter:
            for s in (-1,1):
                quad(f,u+s*(.75*w+.045),y-.018,z-.01,.5*w,h+.02,shutter)
        return
    f.block(u,y-.03,z-.045,w+.13,.06,.03,trim)
    quad(f,u,y-.03,z,.02,h,'joinery')
    if shutter:
        for s in (-1,1):
            f.block(u+s*(.77*w+.03),y-.026,z+h/2,.5*w,.026,h+.02,shutter)


def balcone(f, u, y, z, w, reach=.18, h=.24):
    f.block(u,y-reach/2,z-.02,w,reach,.045,'Marmo bianco')
    f.block(u,y-reach+.012,z+h,w,.018,.018,'Ferro')
    n = max(4,round(w/.08))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),y-reach+.012,z,.012,h,'Ferro')


def camino(q, u, v, z0, z1, w=.14):
    """A brick chimney under its own little roof of tiles."""
    q.block(u,v,(z0+z1)/2,w,w*1.4,z1-z0,caso.choice(('Crema','Cotto rosato','Ocra chiara','Mattone')))
    for i in (-1,1):
        q.block(u,v+i*.5*w,z1+.03,w*.9,w*.24,.07,'Mattone')
    q.block(u,v,z1+.08,w*1.35,w*1.75,.035,'Coppo antico')


def abbaino(q, u, y, z, wall, roof, w=.34):
    """A small dormer that lights the loft, where the vinegar ages. y is the plane of its window."""
    q.block(u,y+.3,z+.02,w,.6,.4,wall)
    quad(q,u,y-.012,z-.02,.62*w,.2,caso.choice(('smoke','honey')))
    f = Plot(q,u,y+.26,0.)
    for s in (-1,1):
        pts = [(s*(w/2+.05),-.34,z+.18),(s*(w/2+.05),.4,z+.18),(0,.4,z+.32),(0,-.34,z+.32)]
        f.face(pts if s > 0 else pts[::-1],roof)
    f.face([(-w/2,-.262,z+.2),(w/2,-.262,z+.2),(0,-.262,z+.31)],wall)


def altana(q, u, v, z, w=1.1, l=.9, wall='Ocra chiara', roof='Coppo'):
    """An open loggia above the roof, with a tiled roof of its own."""
    for i in (-1,1):
        for j in (-1,1):
            q.block(u+i*(w/2-.062),v+j*(l/2-.062),z+.22,.1,.1,.66,wall)
    q.block(u,v,z,w,l,.3,wall)
    for s in (-1,1):
        q.block(u,v+s*(l/2-.055),z+.2,w-.1,.05,.13,wall)
        q.block(u+s*(w/2-.055),v,z+.2,.05,l-.1,.13,wall)
    q.block(u,v,z+.33,w-.2,l-.2,.3,'Ombra')
    tetto(Plot(q,u,v),w,l,z+.55,.16,roof,'padiglione',.07)


def portico(f, span, y, h, n, wall, trim, deep=.4, t=.13):
    """An arcade with real depth. The body of the house has to start deep behind the plane y."""
    bay = span/n
    r = .37*bay
    arcata(f,-span/2,span/2,y,0.,h,n,r,h-r-.1,t,wall,trim)
    for i in range(n):
        u = -span/2+(i+.5)*bay
        archivolt(f,u,y-.02,h-r-.1,r,r,.035,.03,trim,8)
        # Shop windows in the shade behind the pillars.
        quad(f,u,y+deep-.012,0.,1.5*r,.72*h,trim)
        quad(f,u,y+deep-.022,.05,1.26*r,.58*h,caso.choice(('amber','honey','honey','amber','bottle')))


def bottega(f, u, y, w, h, tela):
    """A shop front under an awning."""
    quad(f,u,y-.012,0.,w,h,'Legno')
    quad(f,u,y-.022,.06,w-.1,h-.14,caso.choice(('amber','honey','opal','honey')))
    pts = [(u-w/2,y-.02,h+.05),(u+w/2,y-.02,h+.05),(u+w/2,y-.34,h-.1),(u-w/2,y-.34,h-.1)]
    f.face(pts[::-1],tela)
    f.face([(u-w/2,y-.34,h-.15),(u+w/2,y-.34,h-.15),(u+w/2,y-.34,h-.1),(u-w/2,y-.34,h-.1)],tela)


def casa(p, x, d, z, w, l, floors, turn=0., k=1., *, s=.46, wall='Ocra modenese', roof='Coppo', trim='Crema', style='padiglione',
         shutter='Persiane verdi', arcade=0, detail=2, balcony=0, stacks=1, bays=None, blind=(), pitch=.2, extra=None, shops=False):
    """A town house of w x l centred on (x, d), drawn k times as large. Its front looks towards -v.

    blind lists the party walls: 1 right, 3 left. extra adds a dormer or a loggia on the roof.
    """
    q = Plot(p,x,d,z,turn,k)
    h = floors*s+.12
    deep = .4 if arcade else 0.
    low = 1.16*s if arcade else 0.
    if arcade:
        q.block(0,deep/2,low/2-.3,w,l-deep,low+.6,wall)
        q.block(0,0,(h+low)/2,w,l,h-low,wall)
        portico(Plot(q,0,0,0),w,-l/2,low,arcade,wall,trim,deep)
    else:
        q.block(0,0,(h-.8)/2,w,l,h+.8,wall)
    for side,f,span,y in lati(q,w,l):
        if side in blind:
            continue
        n = bays if bays and side%2 == 0 else max(1,round(span/.6))
        t = span/n
        for j in range(floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*.97
                if j == 0:
                    if arcade and side == 0:
                        continue
                    if shops and side == 0:
                        bottega(f,u,y,.8*t,.8*s,caso.choice(('Tela','Tela rossa','Tela ocra','Tela')))
                    elif (i*7+floors+round(9*w))%3:
                        finestra(f,u,y,.32*s,.19,.42*s,trim,None,min(detail,1))
                    else:
                        arch(f,u,y-.012,0.,.34,.88*s,.17,trim,8)
                        arch(f,u,y-.022,0.,.25,.8*s,.125,caso.choice(('Legno','Persiane verdi','Persiane brune')),8)
                else:
                    small = j == floors-1 and floors > 2
                    tall = balcony == j and side%2 == 0
                    finestra(f,u,y,(j+(.04 if tall else .32 if small else .22))*s+.06,min(.2,.35*t),
                             (.74 if tall else .4 if small else .58)*s,trim,shutter,detail)
                    if tall and detail > 1 and i%2 == 0:
                        balcone(f,u,y,j*s+.08,.44)
        if detail > 1 and not (arcade and side):
            f.block(0,y,low+.02 if arcade else s+.03,span+.03,.05,.04,trim)
        f.block(0,y-.02,h-.035,span+.07,.1,.06,trim)
    b = w if style == 'fronte' else l
    rise = pitch*min(w,l)+.06 if style == 'padiglione' else pitch*b+.04
    tetto(q,w,l,h,rise,roof,style,.13,wall,'Coppo chiaro')
    for i in range(stacks):
        u, v = (.3 if i%2 else -.32)*w*caso.uniform(.8,1.1), (.14 if i < 2 else -.2)*l*caso.uniform(.4,1.3)
        camino(q,u,v,h,h+rise*.8+caso.uniform(.1,.26))
    if extra == 'altana':
        altana(q,.06*w,.04*l,h+.55*rise,min(1.1,.5*w),min(.9,.42*l),wall,roof)
    elif extra == 'abbaino' and style != 'fronte':
        # On the slope that faces the camera.
        for side,f,span,y in lati(q,w,l):
            if side%2 == 0:
                e = .5*(l/2+.13)
                abbaino(f,.08*span,y+e*.62,h+rise*.5,wall,roof)
    return q


def schiera(name, seed, points, *, w=(1.6,2.4), l=(1.9,2.2), floors=(2,3,3), detail=2, s=(.42,.48), arcades=0., gaps=0., shops=0.,
            sway=.025, step=.05, where=None, styles=('padiglione','capanna','capanna','padiglione','fronte'), extras=.14):
    """Houses side by side. Their fronts follow the points, and they stand on the left-hand side of that line."""
    r, p = Random(seed), city_parts()
    run = [0.]
    for (x,d),(u,v) in zip(points,points[1:]):
        run.append(run[-1]+hypot(u-x,v-d))
    xs, ds = list(zip(run,(q[0] for q in points))), list(zip(run,(q[1] for q in points)))
    at, last, row = 0., (None,None), []
    w1, l1 = r.uniform(*w), r.uniform(*l)
    while at < run[-1]:
        k = grande(linea(ds,at))
        a, b, c, e = linea(xs,at), linea(ds,at), linea(xs,at+k*w1), linea(ds,at+k*w1)
        if at+k*w1 > run[-1]+.3:
            break
        t = atan2(e-b,c-a)
        o = k*l1/2+r.uniform(-step,step)
        x, d = (a+c)/2-o*sin(t), (b+e)/2+o*cos(t)
        if abs(x) > lens.reach(d)+1.5 or not plots.fits(x,d,.92*k*w1,.9*k*l1,t) or (where and not where(x,d)):
            at += .2
            continue
        plots.reserve(x,d,k*w1,k*l1,t,fixed=True)
        row.append((at,at+k*w1,x,d,k,w1,l1,t+r.uniform(-sway,sway)))
        at += k*w1+(r.uniform(.4,1.) if r.random() < gaps else 0.)
        w1, l1 = r.uniform(*w), r.uniform(*l)
    for i,(start,stop,x,d,k,w1,l1,t) in enumerate(row):
        last = r.choice([q for q in intonaci if q != last[0]]), r.choice([q for q in tegole if q != last[1]])
        blind = [side for side,near in ((3,i > 0 and start-row[i-1][1] < .1),(1,i < len(row)-1 and row[i+1][0]-stop < .1)) if near]
        casa(p,x,d,0.,w1+.01,l1,r.choice(floors),t,k,s=r.uniform(*s),wall=last[0],roof=last[1],
             trim=r.choice(('Crema','Bianco','Marmo bianco')),style=r.choice(styles),shutter=r.choice(imposte),
             arcade=max(2,round(w1/.58)) if r.random() < arcades else 0,detail=detail,balcony=r.choice((0,0,1,2)),
             stacks=r.choice((1,1,2,2)),blind=blind,extra=r.choice(('altana','abbaino','abbaino')) if r.random() < extras else None,
             shops=r.random() < shops)
    for start,stop,x,d,k,w1,l1,t in row:
        q = Plot(p,x,d,0.,t,k)
        q.block(0,-l1/2-.15,.019,w1+.02,.3,.05,'Lastre')
    p.draw(name,0,0,0)
    return row


casa_natale()
ducale_q = palazzo_ducale()


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Sinagoga e Chiesa del Voto')


def cupola(q, u, v, z, r, drum, *, wall, lead='Piombo', rib='Piombo chiaro', high=1., lantern=.8, sides=24, bays=8):
    """A dome on a drum with windows, ribs, a lantern and a cross or a point."""
    lathe(q,u,v,[(z-.1,1.06*r),(z+.05,1.06*r),(z+.05,r),(z+drum-.08,r),(z+drum-.08,1.05*r),(z+drum-.03,1.09*r),(z+drum,1.09*r)],wall,sides)
    for i in range(bays):
        f = Plot(q,u,v,0.,2*pi*i/bays+pi/bays+pi/2)
        finestrone(f,0.,-r*.995,z+.22*drum,.26*r,.56*drum,glass='smoke',b=.03,n=6)
    h, n = r*high, 9
    profile = [(z+drum+h*sin(pi/2*i/n),1.03*r*cos(pi/2*i/n)) for i in range(n)]
    lathe(q,u,v,[*profile,(z+drum+h,.12*r)],lead,sides)
    for i in range(16):
        t = 2*pi*i/16
        pts = [(u+1.012*k*cos(t),v+1.012*k*sin(t),e+.004) for e,k in profile[::2]]
        for s,e in zip(pts,pts[1:]):
            q.tube(s,e,.014+.008*r,rib,n=3)
    t, k = z+drum+h, lantern*r
    lathe(q,u,v,[(t-.04,.26*k),(t+.05*k,.26*k),(t+.05*k,.2*k),(t+.4*k,.2*k),(t+.4*k,.25*k),(t+.46*k,.25*k)],'Marmo bianco',10)
    for i in range(8):
        quad(Plot(q,u,v,0.,2*pi*i/8),0.,-.2*k*.965,t+.1*k,.075*k,.25*k,'smoke')
    lathe(q,u,v,[(t+.46*k,.23*k),(t+.56*k,.2*k),(t+.68*k,.1*k),(t+.76*k,.03*k)],lead,10)
    q.block(u,v,t+.92*k,.016,.016,.34*k,'Oro')


def sinagoga():
    p = city_parts()
    q = Plot(p,-3.55,15.2,0.,griglia)
    q.block(0,0,.8,2.1,2.,2.,'Ocra chiara')
    for k,f,span,y in lati(q,2.1,2.):
        f.block(0,y-.01,1.76,span+.1,.1,.09,'Marmo bianco')
        for i in (-1,0,1):
            finestrone(f,.62*i,y,.95,.24,.6,glass='curtain')
            f.block(.62*i+.31,y-.01,1.1,.08,.05,1.3,'Marmo bianco')
    cupola(q,0,0,1.84,.74,.5,wall='Bianco',high=.86,lantern=.9)
    p.draw('Sinagoga',0,0,0)
    plots.reserve(-3.55,15.2,2.2,2.1,griglia,fixed=True)


def chiesa_del_voto():
    """The votive church after the plague of 1630, with an eight-sided tower over its crossing."""
    p = city_parts()
    q = Plot(p,9.3,12.6,0.,griglia-.05)
    q.block(0,.3,.7,1.7,2.9,1.8,'Cotto rosato')
    falde(Plot(q,0,.3),1.7,2.9,1.6,.38,'Coppo','Cotto rosato',.08)
    f, y = q, -1.24
    polygon(f,[(-.95,-.1),(.95,-.1),(.95,1.75),(-.95,1.75)],y,.2,'Bianco')
    polygon(f,[(-1.02,1.75),(1.02,1.75),(0,2.24)],y-.05,.3,'Bianco')
    for u in (-.84,-.42,.42,.84):
        f.block(u,y-.03,.84,.13,.08,1.68,'Marmo bianco')
    f.block(0,y-.04,1.7,2.,.1,.09,'Marmo bianco')
    finestrone(f,0,y,1.02,.34,.5,b=.05)
    arch(f,0,y-.014,0.,.5,.86,.25,'Marmo bianco',10)
    arch(f,0,y-.026,0.,.36,.76,.18,'Legno',10)
    o = Plot(q,0,.75)
    prisma(o,[(1.5,.8),(2.5,.8)],'Cotto rosato')
    prisma(o,[(2.44,.8),(2.48,.88),(2.55,.88)],'Marmo bianco')
    prisma(o,[(2.55,.92),(3.,.2)],'Coppo')
    for k in range(8):
        finestrone(Plot(o,0,0,0,k*pi/4),0,-.8,1.95,.2,.38,b=.035,n=6)
    lathe(o,0,0,[(2.94,.2),(3.3,.2),(3.3,.26),(3.35,.26),(3.56,.02)],'Marmo bianco',8,pi/8)
    o.block(0,0,3.66,.02,.02,.24,'Oro')
    p.draw('Chiesa del Voto',0,0,0)
    plots.reserve(9.3,12.75,2.2,3.5,griglia,fixed=True)


sinagoga()
chiesa_del_voto()


# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Strade')
via = [(-36.,11.6),(-20.,10.5),(-12.,9.95),(-5.,9.3),(1.,8.9),(7.,8.05),(14.,6.6),(24.,4.6),(36.,2.2)]      # Via Paolo Ferrari


def accanto(points, o):
    """The same line o metres further to its left."""
    row = []
    for i,(x,d) in enumerate(points):
        (a,b), (c,e) = points[max(0,i-1)], points[min(len(points)-1,i+1)]
        k = o/hypot(c-a,e-b)
        row.append((x-(e-b)*k,d+(c-a)*k))
    return row


def nastro(p, points, a, b, z, m, steps=6):
    """A level strip between two distances from a line."""
    lo, hi = accanto(points,a), accanto(points,b)
    for (x,d),(X,D),(u,v),(U,V) in zip(lo,lo[1:],hi,hi[1:]):
        for i in range(steps):
            s, t = i/steps, (i+1)/steps
            p.face([(x+(X-x)*s,d+(D-d)*s,z),(x+(X-x)*t,d+(D-d)*t,z),(u+(U-u)*t,v+(V-v)*t,z),(u+(U-u)*s,v+(V-v)*s,z)],m)


def corsia(points, half):
    """Keep a street free of houses."""
    for (x,d),(u,v) in zip(points,points[1:]):
        n = round(hypot(u-x,v-d)/1.6)+1
        for i in range(n):
            t = (i+.5)/n
            plots.reserve(x+(u-x)*t,d+(v-d)*t,hypot(u-x,v-d)/n+.2,2*half,atan2(v-d,u-x),fixed=True)


def strada(p, points, half, walk=.3):
    nastro(p,points,-half,half,.014,'Asfalto')
    for s in (-1,1):
        a, b = sorted((s*half,s*(half+walk)))
        nastro(p,points,a,b,.04,'Lastre')
        a, b = sorted((s*half,s*(half+.045)))
        nastro(p,points,a,b,.048,'Marmo bianco')
    line = [(x,d) for x,d in points]
    for (x,d),(u,v) in zip(line,line[1:]):
        n = round(hypot(u-x,v-d)/.9)
        for i in range(n):
            q = Plot(p,x+(u-x)*(i+.5)/n,d+(v-d)*(i+.5)/n,.022,atan2(v-d,u-x))
            q.face([(-.2,-.018,0),(.2,-.018,0),(.2,.018,0),(-.2,.018,0)],'Bianco')
    corsia(points,half+walk+.05)


p = city_parts()
p.face([(-46.,-70.,-.006),(46.,-70.,-.006),(46.,17.2,-.006),(-46.,17.2,-.006)],'Selciato')
p.draw('Road bed',0,0,0)
p = city_parts()
strada(p,via,.55)
viale = [mef(11.6,v) for v in (-6.2,-2.,2.,5.4)]
strada(p,viale,.45,.25)
p.draw('Strade',0,0,0)
# The small square in front of the west front.
sagrato = 6.6,10.9
plots.reserve(*sagrato,3.4,2.2,griglia,fixed=True)
p = city_parts()
q = Plot(p,*sagrato,0.,griglia)
q.face([(-2.5,-1.7,.014),(2.2,-1.7,.014),(2.2,3.9,.014),(-2.5,3.9,.014)],'Ciottoli')
for i in range(6):
    q.face([(-2.5+.9*i,-1.7,.022),(-2.34+.9*i,-1.7,.022),(-2.34+.9*i,3.9,.022),(-2.5+.9*i,3.9,.022)],'Lastra')
p.draw('Open forum • sagrato',0,0,0)

def giardini_ducali():
    """The garden of the dukes with Vigarani's pavilion, and the votive temple for the fallen beside the station."""
    p = city_parts()
    q = Plot(p,*palazzina,0.,griglia+.06)
    for u,w,l,h in ((0,1.9,1.7,1.72),(-2.1,2.4,1.3,1.18),(2.1,2.4,1.3,1.18)):
        o = Plot(q,u,0)
        o.block(0,0,h/2-.1,w,l,h+.2,'Crema')
        for k,f,span,y in lati(o,w,l):
            n = 3 if k == 0 else 1
            for i in range(n):
                finestrone(f,((i+.5)/n-.5)*span*.92,y,.12,.34,.78,glass=caso.choice(('smoke','cool','honey')))
            f.block(0,y-.01,h-.05,span+.08,.09,.08,'Marmo bianco')
        for k in range(4):
            f = Plot(o,0,0,0,k*pi/2)
            balaustra(f,0,-(w if k%2 else l)/2,h,(l if k%2 else w),.16,.13)
        o.block(0,0,h+.02,w-.1,l-.1,.05,'Piombo chiaro')
    prisma(q,[(1.7,.78),(2.34,.78)],'Crema')
    prisma(q,[(2.3,.78),(2.34,.86),(2.4,.86)],'Marmo bianco')
    prisma(q,[(2.4,.84),(2.78,.5),(2.96,.16)],'Piombo')
    for k in range(8):
        finestrone(Plot(q,0,0,0,k*pi/4),0,-.78,1.84,.22,.4,b=.035,n=6)
    lathe(q,0,0,[(2.94,.14),(3.2,.14),(3.2,.19),(3.26,.19),(3.42,.02)],'Marmo bianco',8)
    p.draw('Palazzina dei Giardini',0,0,0)
    p = city_parts()
    q = Plot(p,*tempio,0.,griglia-.1)
    q.block(0,0,.95,3.,1.7,2.3,'Mattone antico')
    q.block(0,0,.95,1.7,3.,2.3,'Mattone antico')
    q.block(0,0,2.12,2.2,2.2,.3,'Marmo bianco')
    for k,f,span,y in lati(q,1.7,3.):
        f.block(0,y-.02,2.02,1.82,.12,.12,'Marmo bianco')
        for s in (-.72,-.36,.36,.72):
            f.block(s,y-.03,.96,.11,.08,1.9,'Marmo bianco')
        finestrone(f,0,y,1.2,.32,.5)
        arch(f,0,y-.026,0.,.4,.86,.2,'Legno',9)
        polygon(f,[(-.95,2.08),(.95,2.08),(0,2.5)],y-.03,.3,'Marmo bianco')
    cupola(q,0,0,2.2,.98,.62,wall='Marmo bianco',high=.92,lantern=.7)
    p.draw('Tempio ai Caduti',0,0,0)
    plots.reserve(*palazzina,7.2,2.2,griglia,fixed=True)
    plots.reserve(*tempio,3.6,3.6,griglia,fixed=True)
    p = city_parts()
    edge = [(-33.+1.*i,linea(via,-33.+1.*i)+.98) for i in range(20)]
    for (x,d),(u,v) in zip(edge,edge[1:]):
        p.face([(x,d,.02),(u,v,.02),(u,18.1,.02),(x,18.1,.02)],'Prato inglese')
    # Gravel walks: one along the front of the pavilion and three from the street.
    (x,d), c, s = palazzina, cos(griglia+.06), sin(griglia+.06)
    at = lambda a,b,z: (x+c*a-s*b,d+s*a+c*b,z)
    p.face([at(-9.5,-1.75,.032),at(5.6,-1.75,.032),at(5.6,-1.,.032),at(-9.5,-1.,.032)],'Ghiaia')
    for a in (-6.4,0.,4.6):
        p.face([at(a-.34,-3.3,.032),at(a+.34,-3.3,.032),at(a+.34,-1.75,.032),at(a-.34,-1.75,.032)],'Ghiaia')
    p.draw('Field • Giardini Ducali',0,0,0)


palazzina, tempio = (-19.6,14.4), (-27.,13.6)
giardini_ducali()
plots.reserve(-23.,13.6,19.,6.4,griglia*.6,fixed=True)
parco = lambda x,d: ((x-17.6)/5.4)**2+((d-10.5)/2.7)**2 < 1
plots.reserve(17.6,10.5,11.,5.6,-.12,fixed=True)
p = city_parts()
oval = [(17.6+5.4*cos(2*pi*i/40),10.5+2.7*sin(2*pi*i/40)) for i in range(40)]
p.face([(x,d,.02) for x,d in oval],'Prato inglese')
for (x,d),(u,v) in zip(oval,oval[1:]+oval[:1]):
    f = lambda e,g,k: (17.6+(e-17.6)*k,10.5+(g-10.5)*k,.032)
    p.face([f(x,d,.86),f(x,d,.78),f(u,v,.78),f(u,v,.86)][::-1],'Ghiaia')
p.draw('Field • Parco Novi Sad',0,0,0)

schiera('Via Ferrari • mezzogiorno',21,accanto(via[3:6],.92),w=(1.5,2.1),l=(1.75,1.95),floors=(2,2,2,3),s=(.42,.45),arcades=.75,extras=.1,
        where=lambda x,d: x < 4.5)


def isolati(name, seed, wide, deep, where, floors=(2,3,3), arcades=.2, detail=2):
    """Blocks of houses round a yard on the grid of the old town."""
    r = Random(seed)
    for j in range(-9,9):
        i0 = r.uniform(-.5,.5)*wide
        for i in range(-7,8):
            a, b = (i-.5)*wide+i0, (j-.5)*deep
            x, d = lotto(a+wide/2,b+deep/2)
            if abs(x) > lens.reach(d)+4. or not (where(x,d) or where(x,d-deep/2) or where(x,d+deep/2)):
                continue
            o, cut = .45, r.uniform(-.3,.3)
            c = [lotto(u,v) for u,v in ((a+o,b+o+cut),(a+wide-o,b+o),(a+wide-o,b+deep-o),(a+o,b+deep-o+cut))]
            for e in range(4):
                schiera(f'{name} • {j+9}{i+7}{e}',seed+40*j+7*i+e,[c[e],c[(e+1)%4]],floors=floors,arcades=arcades,detail=detail,where=where)


strada_d = lambda x: linea(via,x)
centro = lambda x,d: x > 7.9 and strada_d(x)+.95 < d < 16.7
sotto = lambda x,d: not -21.5 < x < 1.6 and d < strada_d(x)-.95 and (d-1.2)*cos(griglia)-(x-1.4)*sin(griglia) > -4.6


# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Ferrovia')
binari = -7.2,-8.2,-10.8,-11.8,-13.,-14.,-15.


def rett(p, u0, v0, u1, v1, z, m):
    """A level rectangle on the plan of the railway."""
    p.face([(*lotto(u,v),z) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],m)


def in_vista(u, v, margin=.8):
    x, d = lotto(u,v)
    return abs(x) < lens.reach(d)+margin


def binario():
    p = city_parts()
    rett(p,-38.,-15.7,38.,-6.75,.05,'Massicciata')
    for a,b,i,j in ((-15.95,-15.7,0.,.05),(-6.75,-6.5,.05,0.)):
        p.face([(*lotto(-38.,a),i),(*lotto(38.,a),i),(*lotto(38.,b),j),(*lotto(-38.,b),j)],'Massicciata')
    for v in binari:
        for i in range(250):
            u = -37.5+.3*i
            if in_vista(u,v):
                rett(p,u,v-.27,u+.13,v+.27,.058,'Traversa')
    p.draw('Field • massicciata',0,0,0)
    p = city_parts()
    q = Plot(p,*lotto(0,0),0.,griglia)
    for v in binari:
        for s in (-1,1):
            q.block(0,v+s*.15,.082,75.,.032,.05,'Rotaia')
    # Portals carry the wires over the four running lines and the sidings.
    for i in range(10):
        u = -34.4+7.6*i
        if not in_vista(u,-11.):
            continue
        for v,h in ((-6.62,1.42),(-12.4,1.42),(-15.62,1.3)):
            q.tube((u,v,0.),(u,v,h),.03,'Palo',.022,n=5)
        for a,b,h in ((-12.4,-6.62,1.36),(-15.62,-12.4,1.26)):
            for z in (h,h-.12):
                q.tube((u,a,z),(u,b,z),.014,'Palo',n=4)
            n = round((b-a)/.42)
            for j in range(n):
                v, w = a+(b-a)*j/n, a+(b-a)*(j+1)/n
                q.tube((u,v,h-.12*(j%2)),(u,w,h-.12*((j+1)%2)),.009,'Palo',n=3)
        for v in binari:
            top = 1.24 if v > -12.4 else 1.14
            q.tube((u,v,top+.02),(u,v,1.02),.011,'Marmo bianco',n=3)
            if i < 9:
                q.tube((u,v,1.02),(u+7.6,v,1.02),.0055,'Ferro',n=3)
                if v > -12.4:
                    for a,b,z,w in ((0.,3.8,1.17,1.06),(3.8,7.6,1.06,1.17)):
                        q.tube((u+a,v,z),(u+b,v,w),.0055,'Ferro',n=3)
    # Signals on their own posts.
    for u,v in ((-6.2,-9.45),(-21.4,-9.45),(4.2,-12.4)):
        q.vertical(u,v,.05,.86,.018,'Ferro',n=5)
        q.block(u,v,.86,.13,.05,.3,'Gomma')
        for z,m in ((.93,'ff5a3c'),(.8,'ffd36b')):
            q.block(u,v-.03,z,.05,.02,.05,m)
    p.draw('Binari e linea aerea',0,0,0)


def carrozza(p, u, v, l, cab=0, *, fascia='Treno verde', corpo='Treno bianco', tetto_m='Treno grigio', glass='Finestrino'):
    """A coach of length l in the middle of the plan point (u, v). cab gives its left or right end a driver's window."""
    q = Plot(p,*lotto(u,v),.1,griglia)
    side = ((.2,.06),(.28,.1),(.29,.23),(.29,.4),(.285,.62),(.25,.73),(.13,.8))
    skin = ('Ferro',fascia,corpo,corpo,corpo,tetto_m)
    def end(s, z):
        return s*(l/2-(.46*max(0.,(z-.23)/.57)**1.5 if cab == s else .02))
    for i,m in enumerate(skin):
        (a,z), (b,w) = side[i], side[i+1]
        for s in (-1,1):
            f = [(end(-1,z),s*a,z),(end(1,z),s*a,z),(end(1,w),s*b,w),(end(-1,w),s*b,w)]
            q.face(f if s < 0 else f[::-1],m)
        for s in (-1,1):
            f = [(end(s,z),-a,z),(end(s,w),-b,w),(end(s,w),b,w),(end(s,z),a,z)]
            q.face(f if s < 0 else f[::-1],glass if cab == s and i == 3 else fascia if cab == s and i < 3 else m)
    a, z = side[-1]
    q.face([(end(-1,z),-a,z),(end(1,z),-a,z),(end(1,z),a,z),(end(-1,z),a,z)],tetto_m)
    n, room = 11, l-1.2
    for i in range(n):
        c, w = (i+.5)/n*room-room/2+.12*cab*-1, room/n
        if i in (2,8):
            quad(q,c,-.3,.12,.86*w,.52,fascia)
            quad(q,c,-.305,.36,.6*w,.24,glass)
        else:
            quad(q,c,-.297,.42,.84*w,.19,glass)
    for s in (-1,1):
        q.block(s*(l/2-.8),0,.03,.95,.44,.1,'Ferro')
        for o in (-.24,.24):
            for t in (-.15,.15):
                q.tube((s*(l/2-.8)+o,t-.02,.05),(s*(l/2-.8)+o,t+.02,.05),.075,'Gomma',n=9)
        if cab == s:
            for t in (-.19,.19):
                q.block(s*(l/2-.01),t,.17,.03,.07,.04,'Globo')
    for o in (-.9,.9):
        q.block(o,0,.82,.8,.3,.06,tetto_m)


def treno(name, u, v, n, l=5., **look):
    p = city_parts()
    for i in range(n):
        c = u+l/2+i*(l+.09)
        if in_vista(c,v,l):
            carrozza(p,c,v,l,-1 if i == 0 else 1 if i == n-1 else 0,**look)
            if i:
                Plot(p,*lotto(c-l/2-.045,v),.1,griglia).block(0,0,.4,.16,.4,.56,'Gomma')
    q = Plot(p,*lotto(u+l+1.2,v),0.,griglia)
    for a,b in (((-.02,-.16,.96),(.2,-.02,1.0)),((-.02,.16,.96),(.2,.02,1.0)),((.2,0,1.0),(-.06,0,1.02)),((-.06,-.18,1.02),(-.06,.18,1.02))):
        q.tube(a,b,.013,'Ferro',n=4)
    p.draw(name,0,0,0)


def merci():
    """A freight train on the sidings: clay for the tile works, a few tanks and containers."""
    p, r, u = city_parts(), Random(41), -23.
    for kind in 'lhhhtthccchhtc':
        l = 2.5 if kind != 'l' else 3.2
        q = Plot(p,*lotto(u+l/2,-14.),.1,griglia)
        q.block(0,0,.1,l-.1,.36,.07,'Ferro')
        for s in (-1,1):
            for t in (-.15,.15):
                for o in (-.17,.17):
                    q.tube((s*(l/2-.45)+o,t-.02,.05),(s*(l/2-.45)+o,t+.02,.05),.07,'Gomma',n=8)
        if kind == 'l':
            q.block(0,0,.36,l-.2,.5,.46,'Treno verde')
            q.block(.2,0,.72,.9,.54,.28,'Treno bianco')
            quad(q,.2,-.275,.68,.7,.17,'Finestrino')
            q.block(0,0,.2,l-.16,.53,.07,'Tela ocra')
        elif kind == 'h':
            rings(q,[[(-l/2+.3,-.16,.15),(l/2-.3,-.16,.15),(l/2-.3,.16,.15),(-l/2+.3,.16,.15)],
                     [(-l/2+.08,-.28,.42),(l/2-.08,-.28,.42),(l/2-.08,.28,.42),(-l/2+.08,.28,.42)],
                     [(-l/2+.08,-.28,.68),(l/2-.08,-.28,.68),(l/2-.08,.28,.68),(-l/2+.08,.28,.68)]],r.choice(('8f9aa0','9b6b52','7f8a8c')))
            for i in range(5):
                q.block((i-2)*(l-.2)/4,-.285,.55,.04,.03,.26,'Treno grigio')
            q.block(0,0,.69,l-.32,.46,.04,'c9a27a')
        elif kind == 't':
            q.tube((-l/2+.12,0,.46),(l/2-.12,0,.46),.27,r.choice(('d9dcdc','c3c9c9')),n=14)
            q.block(0,0,.75,.24,.2,.06,'Treno grigio')
        else:
            q.block(0,0,.43,l-.14,.5,.56,r.choice(('b8553d','3f6f8f','d9a441','5f8a72','e4e0d6')))
            for i in range(9):
                q.block((i-4)*(l-.3)/8,-.256,.43,.03,.02,.5,'Treno grigio')
        u += l+.12
    p.draw('Treno merci',0,0,0)


def marciapiedi():
    """The island platform with its roof on one row of posts, and the platform in front of the station."""
    p = city_parts()
    q = Plot(p,*lotto(0,0),0.,griglia)
    for a,b,v0,v1 in ((-4.6,37.,-9.98,-9.02),(-.7,14.1,-6.62,-5.7)):
        q.block((a+b)/2,(v0+v1)/2,.1,b-a,v1-v0,.22,'Cemento chiaro')
        for v in (v0+.1,v1-.1):
            rett(p,a,v-.03,b,v+.03,.2145,'Tela ocra')
    for a,b,v in ((-2.4,33.6,-9.5),(.5,12.9,-6.1)):
        n = round((b-a)/2.25)
        for i in range(n+1):
            u = a+(b-a)*i/n
            q.tube((u,v,.2),(u,v,1.08),.032,'Palo',n=6)
            for s in (-1,1):
                q.tube((u,v,.92),(u,v+s*.42,1.12),.016,'Palo',n=4)
        # A butterfly roof: it drains to the middle.
        for s in (-1,1):
            f = [(a-.5,v,1.09),(b+.5,v,1.09),(b+.5,v+s*.62,1.2),(a-.5,v+s*.62,1.2)]
            q.face(f if s > 0 else f[::-1],'Piombo chiaro')
            q.face([(x,y,z-.04) for x,y,z in (f[::-1] if s > 0 else f)],'Bianco')
            g = [(a-.5,v+s*.62,1.14),(b+.5,v+s*.62,1.14),(b+.5,v+s*.62,1.2),(a-.5,v+s*.62,1.2)]
            q.face(g if s < 0 else g[::-1],'Bianco')
        for i in range(n):
            u = a+(b-a)*(i+.5)/n
            q.block(u,v-.05,.31,.6,.14,.04,'Legno')
            q.block(u,v+.03,.38,.6,.03,.14,'Legno')
            q.block(u,v-.3,1.09,.5,.06,.02,'Globo')
    p.draw('Marciapiedi e pensiline',0,0,0)


binario()
treno('Treno regionale',-41.4,-8.2,7)
treno('Treno in stazione',2.2,-11.8,4,4.9,fascia='Treno grigio',corpo='e9d9a8')
merci()
marciapiedi()
plots.reserve(*lotto(0.,-11.2),80.,10.,griglia,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Stazione e stadio')
stazione_at, stadio_at = lotto(7.1,-4.45), lotto(19.6,-1.75)


def stazione():
    p = city_parts()
    q = Plot(p,*stazione_at,0.,griglia)
    for u,w,l,h,n in ((0.,3.7,2.1,2.35,5),(-4.,4.3,1.7,1.5,6),(4.,4.3,1.7,1.5,6)):
        o = Plot(q,u,0)
        o.block(0,0,h/2-.1,w,l,h+.2,'Ocra chiara')
        for k,f,span,y in lati(o,w,l):
            m = n if k == 0 else 2
            for i in range(m):
                c = ((i+.5)/m-.5)*span*.96
                finestrone(f,c,y,.0,.36,.82,glass=caso.choice(('honey','amber','cool')),b=.05)
                if h > 2.:
                    finestra(f,c,y,1.34,.24,.56,'Marmo bianco',None)
            for z in (1.12,h-.06):
                f.block(0,y-.01,z,span+.08,.09,.07,'Marmo bianco')
        tetto(o,w,l,h,.4,'Coppo','padiglione',.13)
    q.block(0,-1.02,2.72,.9,.16,.72,'Ocra chiara')
    q.block(0,-1.02,3.1,1.02,.24,.06,'Marmo bianco')
    q.face([(.24*cos(2*pi*i/20),-1.112,2.74+.24*sin(2*pi*i/20)) for i in range(20)],'opal')
    q.block(0,-1.12,2.8,.02,.012,.14,'Ferro')
    q.block(.05,-1.12,2.74,.1,.012,.02,'Ferro')
    p.draw('Stazione',0,0,0)
    plots.reserve(*stazione_at,12.8,2.7,griglia,fixed=True)


def stadio():
    """The football ground west of the station, with seats in yellow and blue."""
    p = city_parts()
    q = Plot(p,*stadio_at,0.,griglia)
    a, b = 3.1, 2.05
    q.face([(-a-.5,-b-.45,.02),(a+.5,-b-.45,.02),(a+.5,b+.45,.02),(-a-.5,b+.45,.02)],'Prato inglese')
    for i in range(8):
        if i%2:
            q.face([(-a+a*i/4,-b,.026),(-a+a*(i+1)/4,-b,.026),(-a+a*(i+1)/4,b,.026),(-a+a*i/4,b,.026)],'Verdura')
    for u,v,w,l in ((0,-b,2*a,.035),(0,b,2*a,.035),(-a,0,.035,2*b),(a,0,.035,2*b),(0,0,.035,2*b)):
        q.block(u,v,.032,w,l,.012,'Bianco')
    for k,w,rows,m in ((0,6.8,4,'Tela ocra'),(1,4.4,5,'3f6f9f'),(2,6.8,7,'Tela ocra'),(3,4.4,5,'3f6f9f')):
        f = Plot(q,0,0,0,k*pi/2)
        y = (b if k%2 == 0 else a)+.62
        for i in range(rows):
            f.block(0,-y-.24*i,.1+.1*i,w,.24,.36+.2*i,'Cemento chiaro')
            f.block(0,-y-.24*i+.02,.3+.2*i,w-.3,.12,.05,m)
        if rows > 5:
            top = .3+.2*rows
            for i in range(6):
                f.tube(((i-2.5)*w/5.2,-y-.24*rows,0.),((i-2.5)*w/5.2,-y-.24*rows,top+.9),.05,'Palo',n=5)
            f.block(0,-y-.24*rows+.62,top+.92,w+.2,1.7,.07,'Piombo chiaro')
    for i in (-1,1):
        for j in (-1,1):
            u, v = i*4.5, j*3.35
            q.tube((u,v,0.),(u,v,3.3),.06,'Palo',.035,n=6)
            q.block(u-.05*i,v-.05*j,3.42,.62,.12,.42,'Globo')
    p.draw('Stadio',0,0,0)
    plots.reserve(*stadio_at,10.6,8.4,griglia,fixed=True)


stazione()
stadio()
plots.reserve(*lotto(7.1,-1.7),12.6,2.9,griglia,fixed=True)
isolati('Centro',300,9.4,6.4,centro,arcades=.35)
isolati('Via Ferrari',500,8.6,5.6,sotto,floors=(2,2,3),arcades=0.)


# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Piazzale')
prati = city_parts()
rett(prati,-22.9,-6.3,-1.2,6.9,.012,'Prato inglese')


def piazzale():
    p = city_parts()
    for i in range(12):
        for j in range(9):
            u, v = -22.3+1.05*i, -6.15+1.05*j
            rett(p,u+.015,v+.015,u+1.035,v+1.035,.022,('Cemento chiaro','Lastra','Cemento chiaro')[(i*2+j)%3])
    rett(p,-22.4,-6.2,-9.65,3.35,.017,'Cemento')
    p.draw('Open forum • piazzale',0,0,0)
    p = city_parts()
    q = Plot(p,*mef(0,0),0.,griglia)
    for a,b in ((-10.95,-8.4),(-7.3,10.9)):
        q.block((a+b)/2,-6.38,.14,b-a,.1,.36,'Cemento chiaro')
        q.block((a+b)/2,-6.38,.335,b-a+.05,.15,.035,'Marmo bianco')
    for u in (-8.33,-7.37):
        q.block(u,-6.38,.26,.16,.16,.6,'Cemento chiaro')
        q.block(u,-6.38,.575,.21,.21,.035,'Marmo bianco')
    p.draw('Muro del piazzale',0,0,0)


def fuso(q, rows, m, tail=None):
    """A body along u from sections (u, half width, sill, belt, crown)."""
    loop = lambda u,w,a,b,c: [(u,-.86*w,a),(u,-w,a+.45*(b-a)),(u,-.93*w,b),(u,-.55*w,c),(u,.55*w,c),(u,.93*w,b),(u,w,a+.45*(b-a)),(u,.86*w,a)]
    r = [loop(*row) for row in rows]
    for a,b in zip(r,r[1:]):
        for j in range(7):
            q.face([a[j],b[j],b[j+1],a[j+1]],m)
    q.face(r[0],tail or m)
    q.face(r[-1][::-1],m)


def ruota(q, u, v, z, r, w):
    for s in (-1,1):
        q.tube((u,s*v-w/2,z),(u,s*v+w/2,z),r,'Gomma',n=12)
        q.tube((u,s*v-w/2-.004,z),(u,s*v+w/2+.004,z),.55*r,'Acciaio',n=9)


def gran_turismo(p, u, v, turn, l=.98, aperta=False):
    """A long-nosed sports car of about 1960, nose towards +u."""
    q = Plot(p,*mef(u,v),.024,griglia+turn,l)
    fuso(q,[(-.5,.1,.075,.13,.14),(-.475,.155,.06,.15,.175),(-.38,.183,.05,.168,.2),(-.27,.186,.05,.168,.196),(-.1,.176,.05,.158,.184),(.08,.178,.05,.158,.186),
            (.24,.184,.05,.156,.18),(.37,.176,.055,.14,.158),(.455,.145,.065,.115,.128),(.5,.085,.08,.1,.105)],'Rosso corsa')
    ruota(q,-.3,.168,.07,.072,.05)
    ruota(q,.29,.168,.07,.072,.05)
    ring = lambda a,b,w,z: [(a,-w,z),(b,-w,z),(b,w,z),(a,w,z)]
    if aperta:
        q.block(-.13,0,.186,.2,.21,.012,'Ombra')
        q.face([(-.02,-.13,.186),(-.02,.13,.186),(-.05,.12,.232),(-.05,-.12,.232)][::-1],'cool')
        q.block(-.25,-.05,.2,.05,.1,.03,'Rosso corsa')
    else:
        rings(q,[ring(-.34,.07,.142,.18),ring(-.22,-.05,.105,.262)],'smoke')
        rings(q,[ring(-.235,-.04,.112,.258),ring(-.215,-.06,.095,.272)],'Rosso corsa')
        for s in (-1,1):
            q.tube((-.34,s*.142,.184),(-.225,s*.106,.262),.012,'Rosso corsa',n=4)
            q.tube((.07,s*.142,.184),(-.045,s*.106,.262),.008,'Acciaio',n=4)
    q.block(.492,0,.085,.012,.13,.03,'Ombra')
    for s in (-1,1):
        q.block(.44,s*.105,.125,.05,.045,.02,'opal')
        q.block(-.497,s*.08,.125,.012,.05,.022,'b43020')
    q.face([(-.12+.05*cos(2*pi*i/12),-.187,.115+.05*sin(2*pi*i/12)) for i in range(12)],'Bianco')


def monoposto(p, u, v, turn, l=.92):
    """A cigar-shaped racing car of the fifties with open wheels."""
    q = Plot(p,*mef(u,v),.024,griglia+turn,l)
    fuso(q,[(-.5,.018,.1,.125,.135),(-.42,.062,.07,.16,.19),(-.3,.088,.055,.18,.225),(-.16,.096,.05,.175,.2),(.02,.096,.05,.17,.196),(.2,.088,.052,.158,.186),
            (.36,.07,.06,.14,.165),(.44,.05,.07,.125,.145)],'Rosso corsa')
    q.block(.446,0,.106,.012,.075,.05,'Ombra')
    q.block(-.17,0,.203,.13,.12,.012,'Ombra')
    q.face([(-.09,-.075,.196),(-.09,.075,.196),(-.12,.06,.25),(-.12,-.06,.25)][::-1],'cool')
    for u in (-.33,.29):
        q.tube((u,-.2,.08),(u,.2,.08),.01,'Acciaio',n=4)
        ruota(q,u,.2,.085,.088,.052)
    q.tube((.12,-.1,.12),(-.44,-.115,.13),.012,'Acciaio',n=5)
    q.face([(.27+.045*cos(2*pi*i/12),-.0935,.115+.045*sin(2*pi*i/12)) for i in range(12)],'Bianco')


piazzale()
p = city_parts()
for u,v,t,kind in ((-6.3,-4.75,.5,'gt'),(-5.15,-5.05,.5,'mono'),(-4.,-5.1,.5,'aperta'),(-2.85,-5.25,.5,'mono'),(-1.7,-5.35,.5,'gt'),(-4.7,-1.9,-.5,'gt'),
    (-3.7,-3.,-.35,'mono')):
    (monoposto if kind == 'mono' else gran_turismo)(p,u,v,t,**({'aperta':True} if kind == 'aperta' else {}))
p.draw('Auto da corsa',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Oltre la ferrovia')
corsie = (-17.05,.62,.26), (-27.15,.62,.28), (-39.2,.72,.32), (-53.6,.85,.36), (-69.5,.9,.4)   # lanes: v, half width, pavement
traverse, largo = (-34.4,-13.4,7.6,28.6), .6
verdi, siepi, fronde, macchine, cortili = [], [], [], [], []       # filled by the plots, planted in group 21
mattoni = 'Mattone','Cotto rosato','Ocra modenese','Mattone','Crema','Rosso modenese','Ocra chiara','Mattone antico','Rosa antico'


def vie():
    p = city_parts()
    for v,h,w in corsie:
        rett(p,-41.,v-h,50.,v+h,.014,'Asfalto')
        plots.reserve(*lotto(4.5,v),91.,2*(h+w)+.1,griglia,fixed=True)
        for a,b in zip((-41.-largo-w,)+traverse,traverse+(50.+largo+w,)):
            for s in (-1,1):
                for z,o,m in ((.04,w,'Lastre'),(.048,.05,'Marmo bianco')):
                    e, g = sorted((v+s*h,v+s*(h+o)))
                    rett(p,a+largo+w,e,b-largo-w,g,z,m)
        for i in range(75):
            u = -40.+1.2*i
            if in_vista(u,v) and min(abs(u+.3-t) for t in traverse) > 1.5:
                rett(p,u,v-.02,u+.6,v+.02,.02,'Bianco')
        for t in traverse:
            for s in (-1,1):
                for i in range(6):
                    e = v+(i-2.5)*h/3.2
                    rett(p,t+s*(largo+w+.3)-.17,e-.06,t+s*(largo+w+.3)+.17,e+.06,.02,'Bianco')
    for u in traverse:
        plots.reserve(*lotto(u,-43.),2*largo+.7,54.,griglia,fixed=True)
        for (v,h,w),(e,g,o) in zip(corsie,corsie[1:]):
            rett(p,u-largo,e+g,u+largo,v-h,.014,'Asfalto')
            for s in (-1,1):
                for z,b,m in ((.04,(w+o)/2,'Lastre'),(.048,.05,'Marmo bianco')):
                    i, j = sorted((u+s*largo,u+s*(largo+b)))
                    rett(p,i,e+g,j,v-h,z,m)
    p.draw('Strade oltre la ferrovia',0,0,0)


def recinto(q, W, gate, h=.24, wall='Mattone', hedge=.5):
    """A low wall towards the lane with a gate at a = gate, and a hedge behind it."""
    for a,b in ((-W/2,gate-.34),(gate+.34,W/2)):
        if b-a < .2:
            continue
        q.block((a+b)/2,.06,h/2,b-a,.1,h,wall)
        q.block((a+b)/2,.06,h+.018,b-a+.02,.15,.036,'Marmo bianco')
        if hedge:
            siepi.append((q,a+.1,.24,b-.06,.24,hedge,.2))
    for s in (-1,1):
        q.block(gate+s*.34,.06,.24,.14,.14,.5,wall)
        q.block(gate+s*.34,.06,.505,.19,.19,.036,'Marmo bianco')
    for i in range(7):
        q.block(gate+(i-3)*.085,.06,.2,.014,.014,.34,'Ferro')
    q.block(gate,.06,.36,.54,.014,.016,'Ferro')


def orto(q, a0, a1, b0, b1, r):
    """Vegetable beds with a path between them."""
    n = max(2,round((a1-a0)/.42))
    for i in range(n):
        a = a0+(i+.5)*(a1-a0)/n
        q.face([(a-.15,b0,.045),(a+.15,b0,.045),(a+.15,b1,.045),(a-.15,b1,.045)],'Orto')
        for s in (-1,1):
            q.block(a+s*.155,(b0+b1)/2,.035,.016,b1-b0,.05,'Legno')
        fronde.append((q,a-.1,a+.1,b0+.05,b1-.05,.06,int(26*(b1-b0)),'orto' if r.random() < .7 else 'fiori',r.uniform(.6,1.2)))


def pergola(q, a, b, w, l, h=.86):
    for i in (-1,1):
        for j in (-1,0,1):
            q.block(a+i*w/2,b+j*l/2,h/2,.05,.05,h,'Legno')
        q.block(a+i*w/2,b,h,.05,l+.2,.05,'Legno')
    for j in range(6):
        q.block(a,b+(j/5-.5)*l,h+.04,w+.24,.04,.04,'Legno')
    fronde.append((q,a-w/2,a+w/2,b-l/2,b+l/2,h+.09,int(110*w*l),'vite',1.))


def prato(q, a0, a1, b0, b1, m='Prato inglese', z=.03):
    prati.face([(*q.point(a,b)[:2],z) for a,b in ((a0,b0),(a1,b0),(a1,b1),(a0,b1))],m)


def pianta(q, a, b, h, kind='albero'):
    x, d, _ = q.point(a,b)
    verdi.append((x,d,q.k*h,kind))


def capanno(q, a, b, w, l, wall, roof='Coppo antico'):
    """A shed or a garage under a gable roof."""
    o = Plot(q,a,b)
    o.block(0,0,.34,w,l,.7,wall)
    falde(o,w,l,.69,.2,roof,wall,.07)
    quad(o,0,-l/2-.012,0.,.62*w,.56,'Persiane verdi')


def lampada_da_giardino(q, a, b):
    q.vertical(a,b,0.,.3,.012,'Ferro',n=5)
    q.block(a,b,.33,.06,.06,.07,'Globo')


def terreno(p, tipo, u0, u1, v0, v1, r):
    """A plot on the plan of the railway. The house stands at its far end, the garden towards the lane in front."""
    um = (u0+u1)/2
    k = grande(lotto(um,(v0+v1)/2)[1])
    W, D = (u1-u0)/k, (v1-v0)/k
    q = Plot(p,*lotto(um,v0),0.,griglia,k)
    side = r.choice((-1,1))
    def dimora(a, w, l, floors, back=.35, turn=0., **look):
        x, d, _ = q.point(a,D-back-l/2)
        look = dict(dict(wall=r.choice(mattoni),roof=r.choice(tegole),trim=r.choice(('Crema','Marmo bianco','Bianco')),
                         shutter=r.choice(imposte),stacks=r.choice((1,2,2))),**look)
        return casa(p,x,d,0.,w,l,floors,griglia+turn,k,**look)
    if tipo == 'villa':
        w, l = min(W-1.3,r.uniform(2.5,3.2)), r.uniform(2.2,2.6)
        a = -side*(W-w-.7)/2
        dimora(a,w,l,r.choice((2,2,3)),turn=r.uniform(-.05,.05),balcony=1,extra=r.choice((None,'altana','abbaino')),bays=3)
        front = D-.35-l
        recinto(q,W-.1,a,wall=r.choice(('Mattone','Cotto rosato','Cemento chiaro')))
        prato(q,-W/2+.05,W/2-.05,.1,D-.1)
        prato(q,a-.24,a+.24,.12,front,'Ghiaia',.036)
        if r.random() < .6:
            pergola(q,a+side*(w/2+.75),front+.7,1.,1.7)
        else:
            capanno(q,side*(W/2-.62),D-1.,.95,1.4,r.choice(mattoni))
        if r.random() < .55:
            orto(q,min(side*.45+a,side*(W/2-.3)),max(side*.45+a,side*(W/2-.3)),.75,min(front-.9,3.),r)
        else:
            pianta(q,side*(W/2-.9),1.5,r.uniform(1.9,2.5),r.choice(('albero','magnolia','frutto')))
        pianta(q,a+side*r.uniform(.8,1.3),front-r.uniform(.6,.9),r.uniform(1.4,1.9),'frutto')
        pianta(q,-side*(W/2-.5),r.uniform(1.,1.8),r.uniform(1.5,2.3),r.choice(('frutto','albero','cipresso')))
        cortili.append((q,a+.4,.5))
    elif tipo == 'bifamiliare':
        w, l, tones = min(1.95,(W-1.)/2), r.uniform(2.1,2.4), r.sample(mattoni,2)
        for i in (-1,1):
            dimora(i*w/2,w+.004*i,l,2,s=.47+.01*i,wall=tones[i > 0],roof='Coppo',blind=(1,) if i < 0 else (3,),bays=2,style='capanna',balcony=1,stacks=1)
        front = D-.35-l
        recinto(q,W-.1,-.8*w,wall='Cotto rosato')
        prato(q,-W/2+.05,W/2-.05,.1,D-.1)
        for i in (-1,1):
            prato(q,i*.8*w-.2,i*.8*w+.2,.12,front,'Lastre',.036)
        q.block(0,front/2+.1,.16,.05,front-.2,.32,'Cemento chiaro')
        orto(q,.12,.62*w,.8,2.9,r)
        pianta(q,-.3*w,1.5,r.uniform(1.4,1.9),'frutto')
        pianta(q,-W/2+.45,2.6,r.uniform(1.7,2.3),'albero')
        pianta(q,W/2-.42,3.2,r.uniform(1.4,2.),'frutto')
        cortili.append((q,-.4*w,.5))
    elif tipo == 'schiera':
        n = max(3,round((W-.1)/1.72))
        w, l = (W-.1)/n, 2.1
        front = D-.35-l
        prato(q,-W/2+.05,W/2-.05,.1,D-.1)
        for i in range(n):
            a = (i-(n-1)/2)*w
            dimora(a,w+.004*(i%2),l,2,s=.46+.014*(i%2),wall=('Mattone','Cotto rosato','Mattone','Ocra modenese','Mattone')[i%5],roof='Coppo',style='capanna',bays=2,
                   blind=(1,3) if 0 < i < n-1 else (1,) if i == 0 else (3,),stacks=1,shutter='Persiane verdi')
            prato(q,a-.5*w+.12,a-.5*w+.46,.12,front,'Lastre',.036)
            q.block(a+w/2,front/2,.17,.04,front,.34,'Legno')
            if i%2:
                orto(q,a-.3*w,a+.42*w,.8,front-1.3,r)
            else:
                pianta(q,a+.12*w,r.uniform(1.2,2.4),r.uniform(1.3,1.8),'frutto')
                if i == 2:
                    pergola(q,a+.1*w,front-.7,1.,1.1)
        recinto(q,W-.1,-.5*w,hedge=.36)
        cortili.append((q,.1*w,.45))
    elif tipo == 'palazzina':
        w, l = min(4.6,W-1.2), 2.7
        a = -side*(W-w-.6)/2
        o = dimora(a,w,l,4,s=.44,bays=4,wall=r.choice(('Ocra chiara','Mattone','Rosa antico','Arancio')),shutter='Persiane brune',stacks=2,extra=None,pitch=.14)
        for j in (1,2,3):
            for i in (-1,1):
                balcone(o,i*.25*w,-l/2,j*.44+.08,.42*w,.3)
        o.block(0,-l/2-.25,.62,.8,.5,.05,'Marmo bianco')
        front = D-.35-l
        prato(q,-W/2+.05,W/2-.05,.1,D-.1)
        prato(q,-W/2+.3,W/2-.3,1.,2.5,'Ghiaia',.036)
        prato(q,a-.3,a+.3,2.5,front,'Lastre',.036)
        for i in range(3):
            x, d, _ = q.point((i-1)*1.15+.2,1.75)
            macchine.append((x,d,griglia+pi/2+.04*i,.9*k,('c7ccd0','35506e','8d3b34','e8e4da','5b6a5f')[int(r.random()*5)]))
        recinto(q,W-.1,a,wall='Cemento chiaro')
        pianta(q,side*(W/2-.6),D-1.2,2.5,'albero')
        pianta(q,side*(W/2-.6),front-.7,2.2,'albero')
        pianta(q,a-side*1.4,front-.6,1.5,'magnolia')
        cortili.append((q,-a*.4,.55))
    elif tipo == 'officina':
        # A brick workshop whose glazed teeth look north, towards the viewer.
        w, tooth, n, h = W-1., 1.25, 4, 1.42
        l = tooth*n
        o = Plot(q,0,D-.4-l/2)
        o.block(0,0,h/2-.1,w,l,h+.2,'Mattone')
        for j in range(n):
            b = -l/2+j*tooth
            for s in (-1,1):
                tri = [(s*w/2,b,h),(s*w/2,b,h+.56),(s*w/2,b+tooth,h)]
                o.face(tri[::-1] if s > 0 else tri,'Mattone')
            quad(o,0,b,h,w,.56,'Bianco')
            m = round(w/.5)
            for i in range(m):
                quad(o,((i+.5)/m-.5)*(w-.1),b-.012,h+.08,.4,.38,'Serra')
            o.face([(-w/2-.06,b-.07,h+.59),(w/2+.06,b-.07,h+.59),(w/2+.06,b+tooth,h+.02),(-w/2-.06,b+tooth,h+.02)],'Coppo antico')
            o.block(0,b-.05,h+.575,w+.12,.05,.05,'Marmo bianco')
        for i in range(round(w/.95)):
            c = (i+.5)*w/round(w/.95)-w/2
            if i == round(w/.95)//2:
                quad(o,c,-l/2-.014,0.,.78,1.02,'Persiane verdi')
            else:
                finestrone(o,c,-l/2,.34,.46,.7,'Marmo bianco',caso.choice(('cool','honey','smoke')))
        o.block(0,-l/2-.02,1.2,w+.04,.06,.05,'Marmo bianco')
        lathe(q,W/2-.55,D-1.3,[(0.,.27),(.5,.27),(.5,.2),(4.3,.135),(4.3,.17),(4.45,.17),(4.45,.12)],'Mattone antico',12)
        prato(q,-W/2+.1,W/2-.1,.1,D-.42-l,'Ghiaia',.03)
        recinto(q,W-.1,.4,.34,hedge=0)
        for a in (-W/2+.7,W/2-.8):
            pianta(q,a,.9,2.1,'albero')
        x, d, _ = q.point(-1.5,1.2)
        macchine.append((x,d,griglia+.05,k,'e8e4da'))
        cortili.append((q,.9,.6))
    elif tipo == 'colonica':
        # An old farmhouse the town has grown around, with a barn on brick arches.
        dimora(-W/2+1.75,2.6,2.6,2,wall='Cotto rosato',roof='Coppo antico',style='capanna',shutter='Persiane verdi',bays=3,stacks=2,extra='abbaino')
        w, l, h = W-3.7, 2.5, 1.62
        o = Plot(q,W/2-w/2-.5,D-.5-l/2)
        m = max(2,round(w/1.25))
        arcata(o,-w/2,w/2,-l/2,0.,h,m,.36*w/m,.95,.2,'Mattone')
        o.block(0,.45,h/2-.02,w-.01,l-.9,h-.04,'Mattone antico')
        for s in (-1,1):
            o.block(s*(w/2-.1),-l/2+.55,h/2-.01,.2,.7,h-.02,'Mattone')
        falde(Plot(o,0,0,0,pi/2),l,w,h,.62,'Coppo antico','Mattone',.12)
        for i in range(m):
            o.block(((i+.5)/m-.5)*w,-l/2+.75,.2,.7*w/m,.4,.4,'e0b95f')
        front = D-3.2
        prato(q,-W/2+.05,W/2-.05,.1,D-.1)
        prato(q,-W/2+.5,W/2-.4,front-1.7,front,'Ghiaia',.036)
        lathe(q,.35,front-.8,[(0.,.24),(.3,.24),(.3,.28),(.36,.28),(.36,.18)],'Mattone antico',10)
        for i in range(5):
            b = .55+.5*i
            for j in range(8):
                q.block(-W/2+.5+j*(W-1.)/7,b,.21,.025,.025,.42,'Legno')
            fronde.append((q,-W/2+.5,W/2-.5,b-.09,b+.09,.2,int(60*(W-1.)),'filare',1.))
        for a,b,h in ((-W/2+.5,front-.6,2.1),(W/2-.45,front-1.1,2.4),(1.5,front-1.35,1.6)):
            pianta(q,a,b,h,'albero' if h > 2 else 'frutto')
        cortili.append((q,-.6,front-.9))
    else:
        # Allotments with a shed and a glasshouse.
        prato(q,-W/2+.05,W/2-.05,.1,D-.1)
        for j in range(3):
            for a,b in ((-W/2+.35,-.3),(.3,W/2-.35)):
                orto(q,a,b,.55+2.3*j,2.45+2.3*j,r)
        capanno(q,W/2-.8,D-.75,1.,.9,'Legno','Coppo')
        g = Plot(q,-W/2+1.2,D-.72)
        for m in ('Serra',):
            g.block(0,0,.24,1.6,.8,.48,m)
            falde(g,1.6,.8,.48,.26,m,m,.01,'Bianco')
        for i in range(5):
            g.block((i-2)*.39,-.41,.24,.03,.02,.48,'Bianco')
        for a,b,h in ((0.,1.5,1.5),(.05,4.1,1.7)):
            pianta(q,a,b,h,'frutto')
        recinto(q,W-.1,0.,.3,hedge=.4)
        cortili.append((q,.2,3.))


vie()
isolati_nord = {
    (0,0):('villa','bifamiliare','villa','palazzina'), (0,1):('villa','schiera','palazzina','bifamiliare'), (0,2):('villa','bifamiliare','officina','villa'),
    (0,3):('bifamiliare','villa','villa','villa'), (1,0):('villa','orti','villa'), (1,1):('bifamiliare','villa','villa','orti'),
        (1,2):('villa','schiera','palazzina'),
    (1,3):('villa','bifamiliare','villa'), (2,0):('palazzina','villa','villa'), (2,1):('orti','colonica','villa'), (2,2):('villa','villa','bifamiliare'),
    (2,3):('palazzina','villa','villa'), (3,0):('villa','villa','villa'), (3,1):('villa','villa','bifamiliare'), (3,2):('villa','schiera','villa'),
    (3,3):('villa','villa','villa')}
peso = {'schiera':1.35,'officina':1.3,'palazzina':1.2,'colonica':1.75,'orti':.95}
for (j,i),kinds in isolati_nord.items():
    r = Random(900+10*j+i)
    (v,h,w), (e,g,o) = corsie[j], corsie[j+1]
    a, b = traverse[i]+largo+w+.05, (traverse+(49.6,))[i+1]-largo-w-.05
    total, u = sum(peso.get(k,1.) for k in kinds), a
    p = city_parts()
    for kind in kinds:
        n = u+(b-a)*peso.get(kind,1.)/total
        if in_vista((u+n)/2,(v+e)/2,(n-u)/2+.5):
            terreno(p,kind,u+.04,n-.04,e+g+o+.04,v-h-w-.04,r)
        u = n
    p.draw(f'Case oltre la ferrovia {j+1}{i+1}',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('19  •  Centro storico')
town = bd.City('Centro storico',690,near=18.,far=96.,top=.452,level=0.,turn=-radians(14.),shrink=.42,cell=(7.6,6.2),
               storey=.4,pitch=.31,street=.5,warp=.2,haze=(.03,.42),paint=62.,start=16.4)
town.reserve(*ducale,9.,6.2,asse_ducale)
town.reserve(duomo_at[0]-.3,duomo_at[1]+.1,9.,4.,asse_duomo)
town.reserve(-3.55,15.2,2.4,2.3,griglia)
town.reserve(-23.5,17.3,20.,2.8)              # the garden


def campanile(h, w, spire, *, wall='Mattone antico', tip='Coppo antico', sides=8, nave=(3.4,2.,1.7), roof='Coppo'):
    """A church with a tall brick bell tower. The nave runs off to the right of it."""
    b = city_parts()
    b.block(0,0,h/2-.4,w,w,h+.8,wall)
    for z in (.42*h,.72*h,h-.03):
        b.block(0,0,z,1.12*w,1.12*w,.08,'Marmo bianco')
    for k,f,span,y in lati(b,w,w):
        for s in (-1,1):
            f.block(s*.44*w,y-.01,h/2,.12*w,.03,h,wall)
        luci(f,0,y,.76*h,2,.2*w,.17*h,.05*w)
        finestrone(f,0,y,.5*h,.16*w,.1*h,b=.03,n=6)
    lathe(b,0,0,[(h,.56*w),(h+.1*w,.5*w),(h+spire,.02)],tip,sides,pi/sides)
    for i in (-1,1):
        for j in (-1,1):
            lathe(b,i*.45*w,j*.45*w,[(h,.09*w),(h+.2*w,.09*w),(h+.5*w,.01)],'Marmo bianco',4,pi/4)
    b.vertical(0,0,h+spire,h+spire+.34*w,.014,'Oro',n=4)
    l, m, e = nave
    o = Plot(b,w/2+l/2-.1,.3*m)
    o.block(0,0,e/2-.4,l,m,e+.8,wall)
    falde(Plot(o,0,0,0,pi/2),m,l,e,.28*m,roof,wall,.08)
    for i in range(4):
        finestrone(o,(i-1.5)*l/4.4,-m/2,.45*e,.16,.36*e,b=.03,n=6)
    return b


for name,parts,at,turn,k,haze,flood in (
        ('San Francesco',campanile(4.6,.82,2.5),town.spot(9.9,.4725),-.2,.94,.05,.18),
        ('San Pietro',campanile(4.5,.78,2.1,tip='Piombo',nave=(3.8,2.3,2.1)),town.spot(-9.9,.4655),-.24,.96,.1,.17),
        ('Sant’Agostino',campanile(3.4,.8,.8,wall='Cotto rosato',sides=4,nave=(4.6,2.4,2.2)),town.spot(14.8,.4755),-.2,1.,.06,.16),
        ('San Bartolomeo',campanile(3.3,.66,1.3,wall='Cotto rosato',tip='Piombo',nave=(3.,1.8,1.6)),town.spot(1.7,.4665),-.2,.9,.12,.16),
        ('Santa Maria della Pomposa',campanile(3.,.62,.9,sides=4,nave=(2.6,1.7,1.4)),town.spot(18.8,.466),-.24,1.,.1,.14)):
    town.put(parts,*at,turn,scale=k,name=name,haze=haze,flood=flood)


def quartiere(x, d):
    q = town.rng.random()
    if d < 44:
        return 'old' if q < .66 else 'quarter' if q < .95 else 'park'
    if d < 66:
        return 'quarter' if q < .46 else 'villas' if q < .74 else 'old' if q < .84 else 'park'
    return 'villas' if q < .4 else 'estate' if q < .58 else 'industry' if q < .78 else 'park'


# The avenues with their trees follow the old walls.
town.avenue([(-46.,43.),(-20.,47.),(0.,48.5),(20.,47.),(46.,42.)],1.3,lamps=False)
town.fill(quartiere,walls=('f0d08a','e6b765','f3e0b0','e09a68','cf7c5f','f3ead8','e8b79c'),
          roofs=('b9684a','a45a40','c67d58','8d4f3b'),roof=('hip','gable','hip'),old=('gable','hip','gabled'),rise=.18,
          lamps=0,glow=1.2,lit=.34,cypress=.1,pines=.03,slabs=(4,5,6,7),leafy=.85,apron=.5)
town.stats()


# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Pianura e Appennino')
bd.air(day='98b8dc',evening='b09cc4')


def ceramica(w, sheds=3):
    """A tile works: long low halls with skylights and silos."""
    b = city_parts()
    for i in range(sheds):
        o, l = Plot(b,.3*i,1.6*i,0), w*(1-.1*i)
        o.block(0,0,.3,l,1.4,1.2,('eae6de','d9dfe2','efe3d2')[i%3])
        o.block(0,0,.93,l+.1,1.5,.07,'9aa6ac')
        quad(o,0,-.706,.56,l-.3,.16,'5d6b76')
        for j in range(round(l/.7)):
            o.block((j-(round(l/.7)-1)/2)*.66,0,.99,.3,.9,.07,'dfe8ea')
    for i in range(3):
        b.vertical(-w/2-.36-.44*i,.2,-.3,1.5,.19,'d9dde0',n=10)
    return b


land = bd.plain('Campagna',31,near=94.,far=138.,level=town.base(94.)-.05,top=.4365,haze=(.26,.44),paint=60.,fill=False)
for u,top,w,sheds,turn in ((7.2,.4442,5.4,3,-.2),(10.4,.4425,6.,3,-.16),(13.6,.444,5.,2,-.22),(17.,.4418,5.6,3,-.18),(-16.,.4432,4.8,2,.2),
    (3.4,.4412,4.6,2,-.2),(21.4,.4432,5.,2,-.2)):
    land.put(ceramica(w,sheds),*land.spot(u,top),turn,haze=.24)
for u,top,h,steam in ((8.9,.4432,2.3,1.7),(12.1,.4436,2.6,2.),(15.4,.443,2.2,1.6),(19.2,.4428,2.4,1.8)):
    land.put(bd.chimney(h,bands=None,lights=False,steam=steam),*land.spot(u,top),haze=.26)
land.fill(kinds=land.farmland,paving='93905a',lamps=0,glow=.12,roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'))
# The Apennines. Corno alle Scale stands above the museum, then follow Libro Aperto and Monte Cimone, left of the tower.
bd.mountains('Crinale',[(u-12.,h) for u,h in ((-28,.8),(-24,1.2),(-20.6,1.05),(-17.4,1.3),(-14.4,1.),(-11.4,1.25),(-8.4,1.05),(-5.8,1.4),(-3.6,1.55),(-1.6,2.),
    (-.4,1.85),(1.2,1.5),(2.6,1.3),(4.,1.5),(5.2,1.8),(6.1,1.74),(6.9,2.2),(7.7,2.64),(8.7,2.3),(9.9,1.8),(10.8,1.55),(11.9,1.75),(13.4,1.4),(15.6,1.55),
    (18.,1.3),(20.8,1.75),(23.2,1.6),(27,1.2),(30.6,1.45),(34.,1.1),(38.,1.3),(52,.9))],
    d=214.,foot=.4345,haze=.45,sky=.2,snow=1.4,rock=('7c87ab','5c688f'),cover=('566c92','6a80a2'),treeline=.42,seed=17,rugged=.6,detail=.85)
bd.mountains('Frignano',[(-40,.8),(-27,1.1),(-22,.9),(-17.6,1.2),(-13.,.9),(-9.,1.05),(-5.,.85),(-1.,1.),(3.,.8),(6.2,.95),(10.,1.2),(13.4,.95),(17.,1.3),
    (21.,1.),(25,1.2),(40,.8)],
    d=190.,foot=.435,haze=.34,sky=.14,rock=('76829a','627089'),cover=('4a6a76','5f8080'),rugged=.45,treeline=1.2,seed=8,detail=.75)
bd.hills('Colline modenesi',[(-40,.5),(-25,.7),(-20,.55),(-15.5,.8),(-11,.55),(-7,.7),(-2.6,.5),(1.4,.65),(5.4,.5),(9.4,.75),(12.6,.55),(16.8,.8),
    (20.4,.55),(24,.75),(40,.5)],
    d=170.,foot=.4358,haze=.22,woods=('43654d','688a5c'),seed=12,detail=.75)
colli = bd.hills('Colli del Lambrusco',[(-40,.3),(-24,.45),(-18,.3),(-12.4,.4),(-9.4,.62),(-7.6,.6),(-5.6,.3),(-1.,.36),(3.6,.28),(7.4,.45),(10.4,.36),
    (13.4,.42),(16.6,.34),(18.2,.66),(19.6,.64),(21.2,.36),(40,.3)],
    d=154.,foot=.437,haze=.12,woods=('587a42','8c9f58'),seed=9,lights=50,detail=.8)



def vigna(b, u0, u1, t0, t1, lean=0.):
    """Rows of vines that run down a slope, two columns of the hill's own net to a row."""
    n, m = round((u1-u0)/.17), max(1,round((t1-t0)*colli.rows))
    for i in range(n):
        for j in range(m):
            q = []
            for a,t in ((0,j),(1,j),(1,j+1),(0,j+1)):
                x, d, z = colli.slope(u0+(i+a)*.17+lean*t/m,t0+(t1-t0)*t/m)
                q.append((x,d-.3,z+.06))
            b.face(q[::-1],('a9ab5c','66823f')[i%2])


def castelvetro():
    """The brick towers of Castelvetro and the houses between them."""
    b = city_parts()
    for u,v,h,w in ((-1.3,0.,1.8,.42),(-.35,.4,2.5,.48),(.75,0.,1.5,.44),(1.55,.3,2.1,.4)):
        b.block(u,v,h/2-.4,w,w,h+.8,'b87a5c')
        b.block(u,v,h+.06,1.18*w,1.18*w,.22,'a4664a')
        lathe(b,u,v,[(h+.17,.86*w),(h+.5*w+.17,.02)],'8e5239',4,pi/4)
    for u,v,w,h,m in ((-2.1,.1,1.,.7,'ead3a8'),(-.9,-.3,1.1,.8,'e3bb8c'),(.2,-.2,1.2,.9,'e6d2ae'),(1.2,-.4,1.,.7,'e0b184'),(2.2,.1,1.1,.6,'ead3a8')):
        b.block(u,v,h/2-.3,w,.7,h+.6,m)
        falde(Plot(b,u,v,0.,pi/2),.7,w,h,.2,'9c5b41',m,.05,'9c5b41')
    return b


b = city_parts()
for row in ((-22.6,-20.4,.2,.7,.2),(-17.4,-15.2,.25,.8,-.2),(-12.4,-10.8,.3,.8,.2),(-6.6,-4.8,.25,.75,.15),(3.2,5.2,.25,.8,-.15),(6.4,8.6,.2,.75,.2),
    (12.4,14.4,.25,.8,-.2),(20.4,22.4,.2,.75,.2)):
    vigna(b,*row)
bd.put(b,'Vigneti',0,0,0,haze=.12,paint=True)
x, d, z = colli.crest(-8.5)
bd.put(castelvetro(),'Castelvetro',x,d,z-.1,-.1,haze=.17,paint=True,flood=.16,scale=.55)
x, d, z = colli.crest(18.9)
bd.put(bd.domed(1.5,1.1,wall='e3c9a4',cap='8f9a94',turrets=2),'Santuario di Fiorano',x,d,z-.1,-.1,haze=.18,paint=True,flood=.16)


# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Verde')
r = Random(77)


def pianta_in(x, d, h, kind='albero', free=.9, dove=plots):
    """Plant a tree where nothing else stands."""
    if dove.fits(x,d,free,free) and abs(x) < lens.reach(d)+1.:
        dove.reserve(x,d,free,free,fixed=True)
        verdi.append((x,d,h,kind))


# The Giardini Ducali lie next to the palace, seen from here on its left.
aiuole = Plots()
aiuole.reserve(*palazzina,6.6,1.9,griglia,fixed=True)
aiuole.reserve(*tempio,3.4,3.4,griglia,fixed=True)
for _ in range(700):
    x, d = r.uniform(-32.,-14.6), r.uniform(10.8,17.9)
    if d > linea(via,x)+1.5 and not (abs(x-palazzina[0]) < 3. and d < palazzina[1]):
        pianta_in(x,d,r.uniform(1.5,2.3),r.choice(('albero','albero','albero','magnolia','cedro')),1.2,aiuole)
for i in range(12):
    if i != 5:
        verdi.append((*mef(10.1,-5.5+1.02*i),r.uniform(1.05,1.3),'albero'))
for x in range(-14,16):
    pianta_in(x*1.35+.3,linea(via,x*1.35+.3)-1.12,r.uniform(.95,1.2),free=.8)
for _ in range(400):
    x, d = r.uniform(12.6,22.),r.uniform(8.6,12.6)
    if parco(x,d) and not parco(17.6+(x-17.6)*1.5,10.5+(d-10.5)*1.5):
        pianta_in(x,d,r.uniform(1.3,1.8),r.choice(('albero','albero','magnolia')),1.05,aiuole)
for u,v in ((-24.2,-4.9),(-25.6,-3.4),(-24.4,-1.9),(-25.8,-.8),(-24.2,.6),(-24.6,2.4),(12.1,.2),(9.7,.4),(7.1,.6),(4.5,.4),(1.9,.2)):
    pianta_in(*lotto(u,v),r.uniform(1.3,1.8),free=.8)
# Lombardy poplars beside the railway, out of the way of the museum.
for i in range(26):
    u = -31.+2.05*i
    if u < -25. or u > 14.5:
        pianta_in(*lotto(u,-16.02),r.uniform(2.6,3.4),'pioppo',.5)
# What is left between the houses of the town.
for _ in range(6000):
    d = r.uniform(-4.,16.)
    x = r.uniform(-1.,1.)*lens.reach(d)
    if len(verdi) > 236:
        break
    if plots.fits(x,d,1.15,1.15,griglia):
        rx = .5
        prati.face([(x+cos(griglia)*a-sin(griglia)*b,d+sin(griglia)*a+cos(griglia)*b,.03) for a,b in ((-rx,-rx),(rx,-rx),(rx,rx),(-rx,rx))],'Prato inglese')
        pianta_in(x,d,r.uniform(1.1,1.6),r.choice(('albero','albero','frutto','magnolia','cipresso')),1.)
print('ALBERI',len(verdi),flush=True)

crowns = Batch([foliage('Foglia '+h,h) for h in
                ('31502c','47692f','5f8038','7d9a42','9bae4e','2b4630','3a5a3a','4c7042','5c8a4c','79a554','a6bd62','55803f')])
fiori = Batch([foliage('Aiuola '+h,h) for h in ('47692f','6f9440','8fb04f','cf4a35','e8a23c','e06a86','f3e6c8')])
twigs, bosco = city_parts(), Random(45)
chiome = {'albero':(0,1,2,3,4),'magnolia':(5,6,7,2),'cedro':(5,6,5,7),'frutto':(11,8,9,10),'cipresso':(5,6,7,6),'pioppo':(1,2,3,4),'siepe':(6,7,11,2),
    'vite':(1,2,3,10)}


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


def albero(x, d, h, shade, sprigs=20, n=10, spread=1., leaf=.8, crown=.32):
    """crown is where the leaves begin, as a share of the height."""
    span = TreeSpan(x,d,0.,crowns,twigs)
    twigs.tube((x,d,-.1),(x,d,(crown+.1)*h),.027*h,'Bark',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosco.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), h*(crown+(.86-crown)*t)
        if j%2 == 0:
            twigs.tube((x,d,(crown+.04)*h),c,.011*h,'Bark',.004*h,3)
        k = h*bosco.uniform(.16,.2)*(18/sprigs)**.36
        ciuffo(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def fuso_verde(x, d, h, shade, wide=.066, n=24):
    """A dense spindle of upright sprays round a dark core: cypress or Lombardy poplar."""
    span = TreeSpan(x,d,0.,crowns,twigs)
    twigs.tube((x,d,-.1),(x,d,.2*h),.022*h,'Bark',n=4)
    rows = [[xyz(x+.95*t*wide/.066*h*cos(k*pi/3),d+.95*t*wide/.066*h*sin(k*pi/3),z*h) for k in range(6)]
            for z,t in ((.07,.03),(.18,.058),(.45,.064),(.75,.042),(.97,.004))]
    for a,b in zip(rows,rows[1:]):
        for k in range(6):
            crowns.face([a[k],a[(k+1)%6],b[(k+1)%6],b[k]],shade[k%2])
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = h*wide*min(1.,4*(t+.05))*(1.04-t)**.45
        ciuffo(xyz(x+w*cos(a),d+w*sin(a),h*(.07+.86*t)),h*.05*(1.2-.7*t)*(wide/.066)**.6,h*.1,shade,7)
    span.finish()


def siepe(q, a0, b0, a1, b1, h, w):
    """A clipped hedge: a dark core under a skin of leaves."""
    (x,d,_), (u,v,_) = q.point(a0,b0), q.point(a1,b1)
    l, h, w = hypot(u-x,v-d), h*q.k, w*q.k
    f = Plot(twigs,(x+u)/2,(d+v)/2,0.,atan2(v-d,u-x))
    f.block(0,0,h/2-.02,l,.86*w,h,'3a5a3a')
    for _ in range(round(74*l/q.k)):
        a, s = bosco.uniform(-.5,.5)*l, bosco.random()
        b, z, out = ((-.46*w,bosco.uniform(.12,1.)*h,(0,-1,.4)) if s < .56 else (bosco.uniform(-.5,.5)*w,h*.99,(0,-.2,1.)))
        c, o = xyz(*f.point(a,b,z)), xyz(*f.point(a+out[0],b+out[1],z+out[2]))-xyz(*f.point(a,b,z))
        k, t = bosco.uniform(.045,.075)*q.k, xyz(*f.point(1,0))-xyz(*f.point(0,0))
        t = (t*bosco.uniform(-1.,1.)+up*bosco.uniform(-.6,.6)).normalized()
        side = t.cross(o).normalized()*.45*k
        crowns.face([c-t*k,c-side+o*.3*k,c+t*k+o*.4*k,c+side+o*.3*k],bosco.choice(chiome['siepe']))


def fronda(q, a0, a1, b0, b1, z, n, kind, k):
    """Leaves over a bed, a pergola or a row of vines."""
    into = crowns if kind in ('vite','filare') else fiori
    for j in range(n):
        s, t = 2.4*j+bosco.uniform(-.5,.5), bosco.random()
        c = xyz(*q.point(bosco.uniform(a0,a1),bosco.uniform(b0,b1),z+({'filare':.26,'vite':.03}.get(kind,0.))*t))
        o, e = xyz(cos(s),sin(s),0)*q.k, up*q.k
        w = xyz(-sin(s),cos(s),0)*q.k
        if kind in ('vite','filare'):
            m, d = bosco.uniform(.07,.11), -.03 if t < .5 else .03
            into.face([c-o*m*.5,c-w*m*.6+e*d,c+o*m+e*(d-.02),c+w*m*.6+e*d],bosco.choice(chiome['vite']))
        else:
            h = .055*k
            for i in (0,1):
                f = 1 if i else -1
                into.face([c,c+o*f*h*.7-w*.02+e*h,c+o*f*h*1.7+e*h*.8,c+o*f*h*.7+w*.02+e*h],j%3)
            if kind == 'fiori' and j%2:
                g = c+e*h*1.3
                into.face([g-w*.022,g-o*.02+e*.014,g+w*.022,g+o*.02+e*.02],3+(j//2+int(9*k))%4)


def raccogli():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    leaves = crowns.flush('Crown clusters')
    if leaves:
        leaves['breeze'] = .3


for q,*where in siepi:
    siepe(q,*where)
for q,*where in fronde:
    fronda(q,*where)
raccogli()
fiori.flush('Terrace flowers')
verdi.sort(key=lambda q: q[1])
for i,(x,d,h,kind) in enumerate(verdi):
    shade = chiome[kind]
    if kind in ('cipresso','pioppo'):
        fuso_verde(x,d,h*(1.2 if kind == 'cipresso' else 1.),shade,.066 if kind == 'cipresso' else .085,22 if h < 3. else 30)
    else:
        near = (24,11,.76) if h > 3.2 else (19,10,.81) if d < -14. else (13,8,.92)
        albero(x,d,h,shade,near[0],near[1],{'frutto':1.12,'magnolia':.84,'cedro':.94}.get(kind,r.uniform(.94,1.12)),near[2],
               {'frutto':.26,'magnolia':.2,'cedro':.12}.get(kind,.32))
    if i%26 == 25:
        raccogli()
raccogli()
prati.draw('Field • giardini',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('22  •  Gente e macchine')
panni = ('b8473d','e9dcc4','35506e','d9a441','6f8f6a','f2efe8','8d5a78','4a4f57','c77f5b','7fb0c4')
gente = Random(59)


def folla(name, at, box, n, seed, size=.3, z=.03, keep=lambda u,v: True):
    """People in twos and threes on a part of the plan."""
    folk = []
    while len(folk) < n:
        u, v = gente.uniform(*box[0]), gente.uniform(*box[1])
        if keep(u,v):
            x, d = at(u,v)
            folk.append((x,d,z,gente.choice((1,2,2,3))))
    strollers('Gente • '+name,seed,folk,panni,size)


def fuori_vetro(u, v):
    """In front of the glass and clear of the old house."""
    a = min(range(costole+1),key=lambda i: hypot(piede[i][0]-u,piede[i][1]-v))
    i, j = max(0,a-1), min(costole,a+1)
    (x,y,_), (s,t,_) = piede[i], piede[j]
    side = (s-x)*(v-y)-(t-y)*(u-x)
    return side < -.25*hypot(s-x,t-y) and u > -6.5 and not (v < -4.4 and u < -1.)


folla('piazzale',mef,((-6.5,.8),(-5.9,3.)),26,61,keep=fuori_vetro)
folla('marciapiede',lotto,((-3.6,18.),(-9.8,-9.2)),13,62,z=.22,keep=lambda u,v: abs(v+9.5) > .12)
folla('stazione',lotto,((-.2,13.4),(-6.5,-5.85)),10,63,z=.22,keep=lambda u,v: abs(v+6.1) > .1)
folla('sagrato',lambda u,v: (sagrato[0]+u,sagrato[1]+v),((-1.5,1.5),(-1.,1.1)),9,64,.27)
folk = []
for i in range(34):
    x = -24.+1.45*i
    s = gente.choice((-1,1))
    if gente.random() < .8:
        folk.append((x,linea(via,x)+s*.74,.045,gente.choice((1,2,2))))
strollers('Gente • via',65,folk,panni,.27)
for j,(v,h,w) in enumerate(corsie[:4]):
    folk = []
    for i in range(22):
        u = -26.+2.9*i+gente.uniform(-.8,.8)
        if in_vista(u,v) and min(abs(u-t) for t in traverse) > .9 and gente.random() < .62:
            folk.append((*lotto(u,v+gente.choice((-1,1))*(h+.55*w)),.045,gente.choice((1,1,2,2,3))))
    strollers(f'Gente • lungo la ferrovia {j+1}',70+j,folk,panni,.31*grande(lotto(0,v)[1]))
folk = []
for q,a,b in cortili[::2]:
    x, d, _ = q.point(a+.3,b+.7)
    folk.append((x,d,.036,1))
strollers('Gente • giardini',80,folk,panni,.38)
for v,s,us in ((-17.05,1,(-19.,-8.5,2.4,12.6,21.)),(-17.05,-1,(-15.,-3.4,15.2)),(-27.15,1,(-7.2,11.4,20.8)),(-27.15,-1,(-18.4,2.8,17.)),(-39.2,1,(-2.6,14.8)),
               (-39.2,-1,(-10.,3.4,22.4)),(-53.6,1,(1.4,)),(-53.6,-1,(12.2,-6.4))):
    for u in us:
        k = grande(lotto(u,v)[1])
        x, d = lotto(u,v-s*.3*k)
        if in_vista(u,v):
            macchine.append((x,d,griglia+(0. if s > 0 else pi),.92*k,('c7ccd0','35506e','e8e4da','5b6a5f','8c9296','d9a441')[int(3*abs(u))%6]))
for x,s in ((-17.,1),(-9.4,-1),(11.,1),(17.5,-1)):
    macchine.append((x,linea(via,x)-s*.27,atan2(linea(via,x+1)-linea(via,x-1),2.)+(0. if s > 0 else pi),.86,('e8e4da','5b6a5f','35506e','c7ccd0')[int(abs(x))%4]))
for i,(x,d,t,l,paint) in enumerate(macchine):
    saloon(f'Macchina {i+1}',x,d,.024,l,t,paint)


# ---------------------------------------------------------------------------------------------------------------------
group('23  •  Luci')
lumi = []


def lampione(p, x, d, k=1., watts=0., turn=0., z=0.):
    """A plain modern street lamp: a post with an arm and a flat head."""
    q = Plot(p,x,d,z,turn,k)
    q.vertical(0,0,0.,1.12,.02,'Palo',.013,n=5)
    q.tube((0,0,1.1),(0,-.24,1.18),.011,'Palo',n=4)
    q.block(0,-.26,1.17,.075,.17,.026,'Palo')
    q.block(0,-.26,1.153,.055,.14,.014,'Globo')
    if watts:
        a, b, _ = q.point(0,-.26)
        lumi.append(((a,b,z+1.09*k),watts*k*k,.09*k))


def lanterna(p, x, d, k=1., watts=0., z=0.):
    """A cast-iron post with a globe, as in the old town."""
    q = Plot(p,x,d,z,0.,k)
    q.vertical(0,0,0.,.1,.045,'Ferro',.03,n=7)
    q.vertical(0,0,.1,.86,.018,'Ferro',.013,n=6)
    lathe(q,0,0,[(.86,.02),(.89,.05),(.94,.062),(.99,.05),(1.02,.02)],'Globo',8)
    if watts:
        # The light must be larger than the globe around it, or none gets out.
        lumi.append(((x,d,z+.94*k),watts*k*k,.1*k))


p = city_parts()
for j,(v,h,w) in enumerate(corsie[:4]):
    for i in range(16):
        u = (-30.6,-31.6,-30.2,-29.)[j]+(4.4,5.2,6.2,7.2)[j]*i
        x, d = lotto(u,v+h+.7*w)
        if in_vista(u,v,-.5) and min(abs(u-t) for t in traverse) > .7:
            lampione(p,x,d,1.12*grande(d),52. if abs(x) < 13. or i%2 else 0.,griglia)
for t in traverse:
    for v in (-22.4,-33.2,-46.4,-60.):
        x, d = lotto(t+largo+.2,v)
        if in_vista(t,v,-.5):
            lampione(p,x,d,1.12*grande(d),52.,griglia-pi/2)
for u,v,watts in ((-21.9,-3.9,0.),(-21.7,1.2,26.),(-18.6,-5.9,26.),(-12.6,-5.9,0.),(-2.6,-5.7,24.),(-2.5,3.4,24.),(.4,-4.9,24.),(11.1,-1.,24.)):
    lanterna(p,*lotto(u,v),1.05,watts)
for x,watts in ((-22.,24.),(-16.4,0.),(-12.6,24.),(-7.,0.),(8.6,24.),(12.4,0.),(16.4,24.),(21.,0.),(26.,24.)):
    lanterna(p,x,linea(via,x)+.75,1.,watts)
for u,v,watts in ((-1.6,-.7,0.),(1.4,-.8,24.),(-1.4,1.,24.),(1.5,1.,0.)):
    lanterna(p,sagrato[0]+u,sagrato[1]+v,1.,watts)
n = 0
for q,a,b in cortili[1::2]:
    x, d, _ = q.point(a,b+.35)
    if abs(x) < 17. and n < 14:
        lampada_da_giardino(Plot(p,x,d,0.,griglia,1.3*q.k),0.,0.)
        lumi.append(((x,d,.5*q.k),13.*q.k**2,.09*q.k))
        n += 1
p.draw('Lampioni',0,0,0)
print('LUCI',len(lumi),flush=True)
for at,watts,size in lumi:
    lamp('Modena • lampione',xyz(*at),watts,size,'ffc88a')


def illumina(name, q, spots, tint='ffd3a0', size=.4):
    """Floodlights in the frame of a building: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        lamp(name+' • proiettore',xyz(*q.point(*a)),power,size,tint,xyz(*q.point(*b)))


illumina('Ghirlandina',torre_q,[((-1.8,-3.2,2.2),(-.2,-.5,4.2),60.),((3.2,-2.8,3.2),(.5,0.,5.2),46.),((-1.4,-2.6,4.6),(0.,0.,7.2),36.),((1.8,-1.6,5.),
    (0.,0.,7.8),22.)],'ffe0b8')
illumina('Duomo',duomo_q,[((-.3,-3.2,2.4),(-.6,-1.4,1.3),20.),((2.3,-3.1,2.4),(2.2,-1.4,1.3),20.),((6.4,-1.8,.4),(3.8,0.,2.),64.),((6.4,1.6,.4),(3.8,.3,2.),40.)])
illumina('Palazzo Ducale',ducale_q,[((-2.4,-5.,.3),(-2.,-2.6,1.6),58.),((2.2,-5.,.3),(2.,-2.6,1.6),58.),((0.,.2,2.9),(0.,1.9,3.9),24.),((6.4,-1.,.3),
    (4.1,0.,1.6),30.)])
# Light falls out of the museum on the forecourt.
for t in (.2,.4,.6):
    (a,b,_), (c,e,_) = piede[int(t*costole)], piede[int(t*costole)+3]
    k = hypot(c-a,e-b)
    x, d = mef(a+.5*(e-b)/k,b-.5*(c-a)/k)
    lamp('Museo • luce della vetrata',xyz(x,d,.95),20.,.5,'ffd9a0',xyz(*mef(a+2.4*(e-b)/k,b-2.4*(c-a)/k),0.))
for u in (0.,6.,12.):
    lamp('Pensilina • luce',xyz(*lotto(u,-9.8),1.),12.,.3,'ffd9a0')

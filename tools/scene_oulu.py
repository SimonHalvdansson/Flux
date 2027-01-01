"""Oulu. Kauppatori, the market square by the harbour, from above the old town looking north-west (bearing about 315 degrees).

The streets run to the water on a bearing of about 299 degrees, so the square and its quay lean 16 degrees in the frame.
Seen from the policeman the order around the compass is the true one: the market hall on the left (221 degrees), the sea with
Hailuoto (271), Pikisaari straight ahead, the theatre (333), the library (343), the castle island (15), the cathedral (74).
A picture shows 13 degrees, so both flanks are folded in: the islands stand closer together than they do, the paper mill
(226) and the cathedral come in from far outside the frame. The policeman is 2.2 m tall in life and about five
times that here, on a plinth that is invented.
In the middle of May the sun sets at 316 degrees, over the last ice: it belongs on the left of Pikisaari.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

from mathutils import Vector

from city_kit import city_bond, city_parts, city_paving
from city_details import festoon
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 14., 3.6
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, skyline = -.5, .362                # the square is at zero, the gulf ends in a crisp line this far down the frame
meri = lens.recede(18.,sea,130.,skyline)


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Rappaus valkoinen','f3ede0','d8cfbf'), ('Rappaus kerma','efdfbd','d0ba93'), ('Rappaus okra','e3b978','bf9254'), ('Rappaus harmaa','c9c5bd','a29d95'), ('Rappaus vihreä','b9c3a4','929f7e'),
        ('Rappaus roosa','e0b09a','bb8a74'), ('Betoni valkoinen','f3f1ea','dcd7cc'), ('Betoni','bdb8ae','928c83'), ('Kivi','d9cfbe','b3a793'), ('Graniitti','b3aaa1','8a8179'), ('Graniitti tumma','726d6d','504c4f'),
        ('Punamulta','9c4232','752f24'), ('Punamulta vaalea','ad503a','853a2b'), ('Lauta keltainen','e2b65e','bd9042'), ('Lauta kerma','eedfb9','cdb98d'), ('Lauta valkoinen','f1ebdd','d2c9b8'),
        ('Lauta sininen','7f9fb4','5f7f95'), ('Lauta vihreä','8aa37e','6a835f'), ('Lauta harmaa','aaa79f','85827b'), ('Lauta roosa','cf8d77','a96b58'),
        ('Pelti musta','4d4f55','35373d'), ('Pelti punainen','85443a','63302a'), ('Pelti vihreä','6f9484','507364'), ('Pelti harmaa','9aa3a6','757e82'), ('Pelti ruskea','6d5148','4d3832'),
        ('Huopa','5b5654','403c3c'), ('Huopa harmaa','8a8783','6a6764'), ('Kiveys','bfb3a5','9b8f82'), ('Kiveys vaalea','d8cdbc','b7ab99'), ('Nupukivi','a89c90','81766c'), ('Asfaltti','6f7079','53545d'), ('Pyörätie','a4604f','824738'),
        ('Nurmi','8aa455','64803d'), ('Nurmi tumma','6b8546','4b6433'), ('Ranta','c7b391','9c8a70'), ('Hiekka','ecd9ae','cfb682'), ('Kallio','a99a8c','7c7067'), ('Muurikivi','a59a8e','756c65'),
        ('Tuohi','ebe5d8','b9b1a4'), ('Männynkuori','b57a4e','7f5236'), ('Puu','a97c55','7b563a'), ('Puu harmaa','a69a8b','7d7266'), ('Terva','4a3830','30241f'), ('Tammi','8a5a38','613c25'),
        ('Rauta','2f3338','1f2226'), ('Pronssi tumma','5a3d24','3c2817')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Valkoinen','fbf8f0'), ('Punainen','cf3730'), ('Laivasto','223a68'), ('Sininen','2f6fae'), ('Vaaleansininen','74b0d0'), ('Keltainen','f1bd3d'), ('Oranssi','f07a22'), ('Oranssi vaalea','f79a45'), ('Vihreä','2f8a62'),
        ('Musta','27282d'), ('Iho','dda27b'), ('Iho tumma','a36c49'), ('Hius','3b2b23'), ('Vaalea hius','c9a566'), ('Kumi','2c2c31'), ('Roosa','de7290'), ('Turkoosi','42b2ad'),
        ('Herne','7fb04a'), ('Lakka','f2a53a'), ('Mansikka','d3342f'), ('Peruna','c9a66b'), ('Lohi','ef8a6c'), ('Lila','8f66b0')):
    surface(name,tone,.55)
surface('Pronssi','96683a',.4,.32,('6a4526',(1.3,1.3,1.3),.006))
surface('Pronssi kirkas','d3a055',.3,.45,('a87738',(1.3,1.3,1.3),.004))
surface('Kylki','fbf6ea',.4,.05,('ece4d6',(1.1,1.1,3.),.004))
surface('Köysi','5a493d',.6)
surface('Masto','b98a5c',.7)
surface('Teräs','b3bcbf',.5,.2,('98a3a8',(2.2,2.2,2.6),.006))
surface('Kulta','e4b445',.3,.7)
surface('Lasi','2d4657',.18,.3)
surface('Lasi vaalea','9fbcc6',.2,.2)
surface('Jää','eef6f8',.35,0,('cfe2ea',(1.4,1.4,1.4),.01))
surface('Jään reuna','a9cfdc',.4)
surface('Lyhty','ffd796',.32,glow=6.)
surface('Lamppu','ffe2ae',.3,glow=8.)
surface('Punainen valo','ff3b2d',.32,glow=6.)
city_bond(surface('Tiili','a9583f',.82,texture=('84412f',(2.4,2.4,2.8),.012)))
kulma = xyz(cos(radians(16.)),sin(radians(16.)),0.)-xyz(0.,0.,0.)
city_paving(material('Kiveys'),.8,.8,atan2(kulma.y,kulma.x))
city_paving(material('Kiveys vaalea'),1.2,.6,atan2(kulma.y,kulma.x))
city_paving(material('Nupukivi'),.5,.5,atan2(kulma.y,kulma.x))


def hehku(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


ikkunat = []
for i,(base,shade,tint,gain) in enumerate((
        ('4d6b7f','2c4153','986549',.02), ('5d7280','313c4b','c78747',.05), ('466072','28323f','ffc065',.6),
        ('4c4d53','242429','ffbe73',1.6), ('594d47','2b2428','f0984a',1.25), ('655f5e','2c2b33','ffd292',2.))):
    ikkunat.append('Ikkuna %d'%i)
    surface(ikkunat[-1],base,.22,.2,(shade,(6.,6.,2.),.001))
    hehku(ikkunat[-1],tint,gain,(.4,.02,.2,.95,1.05))
surface('Lämpiö','466472',.14,.3,('27404c',(1.5,1.5,1.),.001))          # the glazed foyers of theatre and library
hehku('Lämpiö','ffc987',1.25,(.2,.01,.1,.85,1.))
surface('Kattolasi','6f97a6',.14,.25,('4a7082',(3.,3.,1.),.001))
hehku('Kattolasi','ffe2ae',1.,(.15,.01,.08,.8,1.))

foliage('Purje','fbf5e8',('efe6d3',(1.5,1.5,1.5),.004))       # sailcloth lets the low sun through
for family,tones in (
        ('Koivu',('3d5b2b','557836','6f9340','8bab50','a7c264','c0d47d','d6e19a')),
        ('Mänty',('22402c','2e5437','3d6642','4f7a4d','648d5a','7ca069','97b47e'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def lasi(rng, warm=False):
    return ikkunat[rng.choice((0,1,2,3,3,4,5) if warm else (0,0,0,0,1,1,1,2,3,5))]


# --- Plan geometry ---------------------------------------------------------------------------

ruutu = 16.                             # the street grid, turned from the x axis: s runs along the quay, t towards the water
cu, su = cos(radians(ruutu)), sin(radians(ruutu))
reuna = 12.4                            # the edge of the quay


def tori(s, t):
    return s*cu-t*su, s*su+t*cu


def paikka(name, s, t, z=0., turn=0.):
    return Frame(name,*tori(s,t),z,ruutu+turn)


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def kehana(points, n=9):
    """A smooth closed line through (u, d) points of the frame, as (x, d)."""
    p = [(u/lens.scale(d,meri(d)),d) for u,d in points]
    out = []
    for i in range(len(p)):
        a, b, c, e = (p[(i+k)%len(p)] for k in (-1,0,1,2))
        for j in range(n):
            t = j/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    return out


# The islands and shores, counterclockwise as (u, d), with their height and the width of the shore.
saaret = {name: (kehana(points),h,w) for name,points,h,w in (
    ('Vänmanninsaari',((.9,31.5),(2.2,28.6),(5.,27.4),(8.6,28.),(12.,30.6),(15.,34.6),(16.2,38.6),(14.2,42.),(10.5,42.6),(5.5,40.2),(2.,36.6)),.5,1.1),
    ('Pikisaari',((-10.6,52.),(-9.2,47.2),(-5.6,44.4),(-1.,43.8),(2.6,45.6),(5.,49.),(6.,54.),(4.,59.),(-1.,62.),(-6.,61.),(-9.6,57.)),.75,1.5),
    ('Kiikeli',((-32.,29.),(-22.,28.6),(-16.4,30.2),(-13.8,33.2),(-13.2,37.),(-14.8,41.),(-20.,43.),(-32.,43.)),.45,.9),
    ('Linnansaari',((13.6,50.6),(14.8,47.4),(17.2,46.4),(19.4,48.),(20.2,51.4),(19.2,54.6),(16.5,55.6),(14.4,54.)),.6,1.2),
    ('Itäranta',((17.2,17.),(17.7,24.),(18.6,31.),(20.4,39.),(22.6,47.),(24.4,56.),(34.,60.),(44.,40.),(44.,12.),(27.,10.)),.47,.9),
    ('Hietasaari',((-4.8,84.),(-3.8,76.),(0.,70.6),(4.4,69.8),(6.6,74.),(7.2,85.),(5.8,95.),(1.5,99.),(-2.6,95.)),.7,2.),
    ('Tuira',((7.6,86.),(8.4,77.),(12.,70.),(17.,66.),(25.,64.),(36.,64.),(42.,84.),(36.,104.),(14.,105.),(8.6,97.)),.8,1.6),
    ('Nuottasaari',((-34.,65.),(-23.,64.),(-17.4,65.4),(-15.4,69.),(-16.6,74.),(-22.,77.),(-34.,78.)),.6,1.2))}
kummut = [(16.9/lens.scale(50.6,meri(50.6)),50.8,2.7,2.3,1.25),(-2.,57.,6.,4.6,1.15)]     # the castle mound and the middle of Pikisaari: x, d, radii and height
_rajat = {name: (min(p[0] for p in line)-1.,max(p[0] for p in line)+1.,min(p[1] for p in line)-1.,max(p[1] for p in line)+1.) for name,(line,_,_) in saaret.items()}


def rannasta(line, x, d):
    """Distance from a closed shoreline, positive on land."""
    best, inside = 1e9, False
    for (a,b),(p,q) in zip(line,line[1:]+line[:1]):
        u, v = p-a, q-b
        t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
        best = min(best,hypot(x-a-t*u,d-b-t*v))
        if (b > d) != (q > d) and x < a+(d-b)*u/v:
            inside = not inside
    return best if inside else -best


def sisalla(name, x, d, marginaali=0.):
    a, b, c, e = _rajat[name]
    return a < x < b and c < d < e and rannasta(saaret[name][0],x,d) > marginaali


def maa(x, d):
    """The land of all islands: a stony slope out of the falling sea, then level ground."""
    best = -.45
    for name,(line,h,w) in saaret.items():
        a, b, c, e = _rajat[name]
        if a < x < b and c < d < e:
            best = max(best,-.45+(h+.45)*ease((rannasta(line,x,d)+.75*w)/(1.75*w)))
    return meri(d)+best+sum(h*exp(-((x-a)/r)**2-((d-b)/q)**2) for a,b,r,q,h in kummut)


def u_x(u, d):
    """The x that appears u metres right of the middle of the frame at depth d."""
    return u/lens.scale(d,meri(d))


varattu = []                            # footprints on the square: x, d and a radius


def varaa(x, d, r):
    varattu.append((x,d,r))
    return x, d


def vapaa(x, d, r):
    return all(hypot(x-a,d-b) > r+q for a,b,q in varattu)


# --- Building blocks -------------------------------------------------------------------------

def paikallinen(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


def nakyy(f, n, at=(0.,0.,0.)):
    """Whether a surface with this local normal faces the camera."""
    x, d, z = paikallinen(f.p(*at))
    a, b, c = paikallinen(f.x*n[0]+f.d*n[1]+f.z*n[2])
    return a*(lens.x-x)+b*(lens.d-d)+c*(lens.z-z) > 3.


def pinta(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def taso(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def sarma(f, loop, z0, z1, mat, top=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def sorvi(f, levels, mat, n=8, x=0., d=0., phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def pyramidi(f, x, d, z, w, l, h, mat):
    loop = [(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([a,b,(x,d,z+h)],mat)


def lape(f, a, b, c, e, mat, vali=.42, rima='sama', w=.045):
    """A slope of sheet metal from the eave a-b up to the ridge e-c, with standing seams."""
    f.face([a,b,c,e],mat)
    if not vali:
        return
    n = max(1,round(sqrt(sum((q-p)**2 for p,q in zip(a,b)))/vali))
    mix = lambda p,q,t: tuple(i+(j-i)*t for i,j in zip(p,q))
    for i in range(n+1):
        t = i/n
        o = .5*w/max(.01,sqrt(sum((q-p)**2 for p,q in zip(a,b))))
        lo, hi = [mix(a,b,min(1.,max(0.,t+k*o))) for k in (-1,0,1)], [mix(e,c,min(1.,max(0.,t+k*o))) for k in (-1,0,1)]
        lo[1], hi[1] = ((*p[:2],p[2]+.8*w) for p in (lo[1],hi[1]))
        for k in (0,1):
            f.face([lo[k],lo[k+1],hi[k+1],hi[k]],mat if rima == 'sama' else rima)


def katto(f, w, l, z, r, mat, muoto='auma', paaty=None, vali=.42):
    """A sheet-metal roof with its ridge along x: hipped, or gabled with walls of paaty. Slopes that face away stay plain."""
    a, b = w*.5, l*.5
    k = max(.03,a-.8*b) if muoto == 'auma' else a
    n, m = (max(1,round(w/vali)),max(1,round(l/vali))) if vali else (0,0)     # no seams for a vali of zero
    for s in (-1.,1.):
        f.face([(s*a,s*b,z),(-s*a,s*b,z),(-s*k,0.,z+r),(s*k,0.,z+r)],mat)
        if n and nakyy(f,(0.,s*r,b),(0.,s*b*.5,z)):
            for i in range(n+1):
                x = -a+w*i/n
                t = 1. if abs(x) <= k+.001 else max(0.,(a-abs(x))/(a-k))
                if t > .06:
                    _rima(f,(x,s*b,z),(x,s*b*(1.-t),z+r*t),(.0225,0.),mat)
        if muoto == 'auma':
            f.face([(s*a,-s*b,z),(s*a,s*b,z),(s*k,0.,z+r)],mat)
            if m and nakyy(f,(s*r,0.,a-k),(s*a*.7,0.,z)):
                for i in range(1,m):
                    d = -b+l*i/m
                    t = 1.-abs(d)/b
                    _rima(f,(s*a,d,z),(s*(a-(a-k)*t),d,z+r*t),(0.,.0225),mat)
        elif paaty:
            f.face([(s*(a-.12),-s*(b-.12),z-.02),(s*(a-.12),s*(b-.12),z-.02),(s*(a-.12),0.,z+r-.06)],paaty)
    if muoto == 'auma':
        f.tube((-k,0.,z+r),(k,0.,z+r),.035,mat,n=5)
        for i in (-1,1):
            for j in (-1,1):
                f.tube((i*a,j*b,z),(i*k,0.,z+r),.028,mat,n=4)
    else:
        f.box(0.,0.,z+r+.01,w,.1,.04,mat)
        for s in (-1,1):                        # barge boards
            for j in (-1,1):
                f.child(0.,0.,0.,90.).beam((j*b,-s*a,z-.02),(0.,-s*a,z+r-.02),.12,.05,'Valkoinen')
    f.face([(-a,-b,z-.05),(-a,b,z-.05),(a,b,z-.05),(a,-b,z-.05)],mat)
    for i,j,p,q in ((0,-1,w,.03),(0,1,w,.03),(-1,0,.03,l),(1,0,.03,l)):
        if muoto == 'auma' or j:
            f.box(i*a,j*b,z-.03,p,q,.09,'Valkoinen' if muoto != 'auma' else mat)


def _rima(f, a, b, o, mat):
    """One standing seam from a to b, o to either side."""
    lo, hi = ([(p[0]-o[0],p[1]-o[1],p[2]),(p[0],p[1],p[2]+.036),(p[0]+o[0],p[1]+o[1],p[2])] for p in (a,b))
    for k in (0,1):
        q = [lo[k],lo[k+1],hi[k+1],hi[k]]
        f.face(q,mat)


def sivut(f, w, l):
    """The four fronts of a w by l house as (frame, length, seen). A front faces -d in its own axes."""
    for turn,x,d,n in ((0.,0.,-l*.5,w),(90.,w*.5,0.,l),(180.,0.,l*.5,w),(-90.,-w*.5,0.,l)):
        g = f.child(x,d,0.,turn)
        yield g, n, nakyy(g,(0.,-1.,0.))


def ikkuna(f, x, z, w, h, rng, karmi='Valkoinen', d=0., warm=False, risti=True):
    pinta(f,x,d-.018,z,w+.09,h+.09,karmi)
    pinta(f,x,d-.034,z,w,h,lasi(rng,warm))
    if risti:
        pinta(f,x,d-.05,z,.03,h,karmi)
        pinta(f,x,d-.06,z+.17*h,w,.028,karmi)


def suippo(x, z, w, jalka, k=1., n=5):
    """Outline of a pointed opening from its sill z, counterclockwise. The arch springs at jalka."""
    r, arc = w*.5, [pi/3*i/n for i in range(n+1)]
    return [(x-r,z),(x+r,z)]+[(x-r+w*cos(a),jalka+k*w*sin(a)) for a in arc]+[(x+r-w*cos(a),jalka+k*w*sin(a)) for a in arc[-2::-1]]


def suippoikkuna(f, x, z, w, jalka, mat, karmi='Kivi', d=0., k=1., ruudut=2, o=.09):
    """A pointed window in a raised stone frame, with mullions."""
    f.prism(suippo(x,z-o,w+2*o,jalka,k),d-.07,.07,karmi)
    f.face([(a,d-.085,b) for a,b in suippo(x,z,w,jalka,k)],mat)
    for i in range(1,ruudut):
        a = x+w*(i/ruudut-.5)
        top = jalka+k*w*sqrt(max(0.,1.-(.5+abs(i/ruudut-.5))**2))
        f.box(a,d-.095,(z+top)*.5,.045,.03,top-z,karmi)
    f.box(x,d-.095,jalka,w,.03,.045,karmi)


glyfit = {'A':((0,0,1,4),(1,4,2,0),(.45,1.6,1.55,1.6)), 'E':((0,0,0,4),(0,0,2,0),(0,2,1.6,2),(0,4,2,4)), 'H':((0,0,0,4),(2,0,2,4),(0,2,2,2)), 'I':((0,0,0,4),), 'K':((0,0,0,4),(0,2,2,4),(.6,2.5,2,0)), 'L':((0,0,0,4),(0,0,1.8,0)), 'N':((0,0,0,4),(0,4,2,0),(2,0,2,4)),
          'O':((0,.6,0,3.4),(2,.6,2,3.4),(.5,0,1.5,0),(.5,4,1.5,4),(0,.6,.5,0),(1.5,0,2,.6),(2,3.4,1.5,4),(.5,4,0,3.4)), 'P':((0,0,0,4),(0,4,1.5,4),(1.5,4,2,3.2),(2,3.2,1.5,2),(1.5,2,0,2)),
          'R':((0,0,0,4),(0,4,1.5,4),(1.5,4,2,3.2),(2,3.2,1.5,2),(1.5,2,0,2),(1,2,2,0)), 'T':((0,4,2,4),(1,0,1,4)), 'U':((0,4,0,.7),(0,.7,.6,0),(.6,0,1.4,0),(1.4,0,2,.7),(2,.7,2,4)), 'V':((0,4,1,0),(1,0,2,4))}


def teksti(f, x, d, z, sana, h, r, mat):
    """Block letters on a front."""
    k = h/4.
    widths = [0. if c == 'I' else 2. for c in sana]
    o = x-(sum(widths)+.96*(len(sana)-1))*.5*k
    for c,w in zip(sana,widths):
        for a,b,p,q in glyfit.get(c,()):
            f.tube((o+a*k,d,z+b*k),(o+p*k,d,z+q*k),r,mat,n=4)
        o += (w+.96)*k


class Muoto:
    """Smooth lofted shapes in one mesh, in the axes of a frame and scaled by k."""
    def __init__(self, f, name, k=1.):
        self.f, self.name, self.k = f, name, k
        self.vs, self.fs, self.ids, self.mats = [], [], [], {}

    def lisaa(self, vs, fs, mat):
        k = len(self.vs)
        self.vs.extend(self.f.p(*(self.k*c for c in v)) for v in vs)
        self.fs.extend(tuple(k+i for i in f) for f in fs)
        self.ids.extend([self.mats.setdefault(mat,len(self.mats))]*len(fs))

    def pino(self, rows, mat, n=28, lid=True, pohja=False, nojaa=0.):
        """Stacked ellipses (z, x, d, rx, rd) from the bottom up. nojaa raises the front."""
        vs = [(x+p*cos(2*pi*i/n),d+q*sin(2*pi*i/n),z-nojaa*q*sin(2*pi*i/n)) for z,x,d,p,q in rows for i in range(n)]
        fs = [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rows)-1) for i in range(n)]
        if lid:
            fs.append(tuple(range(n*len(rows)-n,n*len(rows))))
        if pohja:
            fs.append(tuple(reversed(range(n))))
        self.lisaa(vs,fs,mat)

    def pallo(self, x, d, z, rx, rd, rz, mat, n=16, m=9):
        rows = [(z+rz*sin(pi*(j/m-.5)),x,d,max(.002,rx*cos(pi*(j/m-.5))),max(.002,rd*cos(pi*(j/m-.5)))) for j in range(m+1)]
        self.pino(rows,mat,n)

    def putki(self, points, mat, n=12):
        """A round limb through (x, d, z, r) points with rounded ends."""
        vs, fs = [], []
        for j,(x,d,z,r) in enumerate(points):
            a, b = points[max(0,j-1)], points[min(len(points)-1,j+1)]
            t = Vector((b[0]-a[0],b[1]-a[1],b[2]-a[2])).normalized()
            e = t.cross(Vector((0.,1.,0.)) if abs(t.y) < .8 else Vector((0.,0.,1.))).normalized()
            g = t.cross(e)
            vs += [tuple(Vector((x,d,z))+r*(cos(2*pi*i/n)*e+sin(2*pi*i/n)*g)) for i in range(n)]
        for j in range(len(points)-1):
            fs += [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for i in range(n)]
        fs += [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
        self.lisaa(vs,fs,mat)

    def valmis(self):
        return mesh(self.name,self.vs,self.fs,list(self.mats),True,self.ids)


# --- People, traffic and street furniture ------------------------------------------------------

def lyhtypylvas(f, h=1.7, watts=0., varret=1):
    """A lamp post with one or two heads, and a real light if watts is given."""
    f.tube((0.,0.,0.),(0.,0.,h),.016*h,'Rauta',.01*h,n=5)
    f.box(0.,0.,.05*h,.05*h,.05*h,.1*h,'Rauta')
    for s in ((0.,) if varret == 1 else (-1.,1.)):
        if s:
            f.tube((0.,0.,.96*h),(s*.13*h,0.,1.02*h),.008*h,'Rauta',n=4)
        f.lump(s*.13*h,0.,1.05*h,.045*h,.045*h,.05*h,'Lyhty',n=7)
    if watts:
        f.light('Lyhty',(0.,-.06,.93*h),watts,.12,'ffc27c')


def ihminen(f, rng, h=.72):
    h *= rng.uniform(.88,1.08)
    cloth = rng.choice(('Valkoinen','Valkoinen','Sininen','Punainen','Keltainen','Vaaleansininen','Vihreä','Roosa','Laivasto','Oranssi','Turkoosi','Lila'))
    legs, skin = rng.choice(('Laivasto','Laivasto','Musta','Rappaus kerma','Rappaus harmaa')), rng.choice(('Iho','Iho','Iho','Iho tumma'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,cloth if rng.random() < .6 else skin,n=4)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=7)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,h),.076*h,rng.choice(('Hius','Hius','Vaalea hius','Vaalea hius','Punainen','Valkoinen')),.045*h,n=6)


def vaki(name, spots, rng, h=.72):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.52*h
            ihminen(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def auto(f, l, lack, van=False):
    """A small car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lack)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],lack if van and i != 1 else 'Lasi')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,lack)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Kumi',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Lamppu')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Punainen valo')


def bussi(f, l, vari='Oranssi'):
    """A city bus, its nose towards +x."""
    w, h = .25*l, .3*l
    f.box(0.,0.,.5*h+.05*l,l,w,h-.02*l,vari)
    f.box(0.,0.,h+.052*l,.96*l,.9*w,.03*l,'Valkoinen')
    for s in (-1,1):
        f.box(0.,s*w*.5,.66*h+.05*l,.92*l,.02,.36*h,'Lasi')
        for u in (-.32,.32):
            f.tube((u*l,s*.4*w,.055*l),(u*l,s*.52*w,.055*l),.055*l,'Kumi',n=9)
        f.box(.5*l,s*.36*w,.1*l,.02,.05*l,.03*l,'Lamppu')
        f.box(-.5*l,s*.36*w,.1*l,.02,.05*l,.03*l,'Punainen valo')
    f.box(.5*l,0.,.68*h+.05*l,.02,.86*w,.42*h,'Lasi')


def pyora(f, rng, ajaja=True, h=.72):
    """A bicycle towards +x, with a rider or parked."""
    vari, r, a = rng.choice(('Punainen','Sininen','Musta','Vihreä','Turkoosi','Oranssi')), .2*h, .31*h
    ring = [(cos(2*pi*i/10),sin(2*pi*i/10)) for i in range(10)]
    for u in (-a,a):
        for (p,q),(b,c) in zip(ring,ring[1:]+ring[:1]):
            for s in (-1,1):
                f.face([(u+r*p,s*.012,r+r*q),(u+r*b,s*.012,r+r*c),(u+.8*r*b,s*.012,r+.8*r*c),(u+.8*r*p,s*.012,r+.8*r*q)][::-s],'Kumi')
    satula, ohjain, poljin = (-.1*h,.54*h), (.22*h,.6*h), (-.02*h,.18*h)
    for p,q in (((-a,r),satula),(satula,poljin),(poljin,(-a,r)),((-.08*h,.48*h),(.23*h,.5*h)),(poljin,(.24*h,.46*h)),((a,r),ohjain)):
        f.tube((p[0],0.,p[1]),(q[0],0.,q[1]),.016*h,vari,n=4)
    f.tube((ohjain[0],-.12*h,ohjain[1]),(ohjain[0],.12*h,ohjain[1]),.014*h,'Musta',n=4)
    f.box(satula[0],0.,.555*h,.14*h,.07*h,.03*h,'Musta')
    if ajaja:
        cloth = rng.choice(('Valkoinen','Keltainen','Sininen','Punainen','Oranssi','Turkoosi','Laivasto'))
        for s in (-1,1):
            f.tube((-.1*h,s*.05*h,.58*h),(.07*h,s*.06*h,.44*h-.07*h*s),.045*h,'Laivasto',n=4)
            f.tube((.07*h,s*.06*h,.44*h-.07*h*s),(-.02*h,s*.06*h,.16*h-.07*h*s),.036*h,'Laivasto',n=4)
            f.tube((.04*h,s*.1*h,.85*h),(.21*h,s*.1*h,.61*h),.028*h,cloth,n=4)
        f.tube((-.1*h,0.,.57*h),(.04*h,0.,.88*h),.085*h,cloth,.1*h,n=6)
        f.lump(.08*h,0.,.98*h,.06*h,.058*h,.075*h,'Iho',n=7)
        f.lump(.07*h,0.,1.02*h,.072*h,.066*h,.052*h,rng.choice(('Punainen','Valkoinen','Keltainen','Musta')),n=7)


def penkki(f, w=1.1):
    f.box(0.,0.,.28,w,.32,.05,'Puu')
    f.box(0.,.17,.5,w,.04,.22,'Puu')
    for s in (-1,1):
        f.box(s*w*.38,.02,.14,.06,.3,.28,'Rauta')


def kukkia(f, w, l, rng, z=.04, varit=('Oranssi','Keltainen','Punainen','Valkoinen','Oranssi vaalea')):
    """A bed or a box of low flowers."""
    f.box(0.,0.,z,w,l,2*z,'Nurmi tumma')
    for i in range(round(16*w*l/.45)):
        f.lump(rng.uniform(-.47,.47)*w,rng.uniform(-.42,.42)*l,2*z+.03,.085,.085,.075,rng.choice(varit),rng,n=5,bands=2)


def varjo(f, r, kangas, h=1.35):
    """A parasol."""
    f.tube((0.,0.,0.),(0.,0.,h),.02,'Valkoinen',n=4)
    sorvi(f,[(.8*h,r),(.82*h,.97*r),(1.04*h,.03)],kangas,8)


def poyta(f, rng, r=.24, varjossa=None):
    """A café table with its chairs, below a parasol if a cloth is given."""
    f.tube((0.,0.,0.),(0.,0.,.42),.025,'Rauta',n=4)
    sorvi(f,[(.42,r),(.46,r)],'Puu',8)
    # One rotation per table, with a little variation in each chair's
    # position. Independent full turns could put two seats on one spot.
    start = rng.uniform(0.,2*pi)
    for a in (start,start+2*pi/3+rng.uniform(-.15,.15),start+4*pi/3+rng.uniform(-.15,.15)):
        g = f.child(.46*cos(a),.46*sin(a),0.,degrees(a)-90.)
        g.box(0.,0.,.24,.24,.24,.04,'Puu')
        g.box(0.,.12,.38,.24,.03,.26,'Puu')
        for u in (-.1,.1):
            for v in (-.1,.1):
                g.box(u,v,.12,.025,.025,.24,'Rauta')
    if varjossa:
        varjo(f,.82,varjossa)


tuuli = 16.                             # where the wind blows to. The flags and the steam follow it


def siniristi(f, h, l, o=0.):
    """The blue cross of Finland on a white pole. The cloth moves in the app."""
    f.tube((0.,0.,0.),(0.,0.,h),.012+.006*h,'Valkoinen',.01,n=6)
    f.lump(0.,0.,h,.035,.035,.035,'Kulta',n=6)
    us, vs = (0.,.1,.19,.278,.361,.444,.55,.66,.77,.885,1.), (0.,.182,.364,.5,.636,.818,1.)
    b = city_parts()
    m = len(vs)
    points = [(l*u,.1*l*u*sin(6.4*u+.5*v),-.611*l*v-.1*l*u*u) for u in us for v in vs]
    for tone in ('Valkoinen','Sininen'):
        faces = [(i*m+j,i*m+j+1,i*m+j+m+1,i*m+j+m) for i in range(len(us)-1) for j in range(m-1) if (i in (3,4) or j in (2,3)) == (tone == 'Sininen')]
        used = sorted({k for quad in faces for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in faces],tone)
    b.draw('Siniristiliput',*paikallinen(f.p(0.,0.,.985*h)),radians(tuuli+o))['breeze'] = 1.


# --- Trees -----------------------------------------------------------------------------------

def koivu(f, h, r, rng, count=12, name='Crown clusters • Koivut', close=False):
    """A birch in its first leaves: a white stem and a loose, tall crown, paler towards the top."""
    f.tube((0.,0.,-.02),(.02*h,0.,h*.5),.026*h**.7,'Tuohi',.018*h**.7,n=6)
    f.tube((.02*h,0.,h*.5),(.0,0.,h*.86),.018*h**.7,'Tuohi',.006,n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        c = 1.-2.*(i+.5)/count
        a, q = 2.39996*i+rng.uniform(-.3,.3), .6*r*sqrt(max(0.,1.-.8*c*c))*(1.-.22*c)
        q *= rng.uniform(.85,1.12)
        k = r*rng.uniform(.36,.47)*(1.-.18*c)
        crown.spray(q*cos(a),q*sin(a),h*(.6+.31*c+rng.uniform(-.02,.02)),k,k,.145*h*rng.uniform(.9,1.1),
                    'Koivu %d'%max(1,min(5,round(3.2+1.3*c+rng.uniform(-.6,.6)))),rng,n=6,close=close)
    crown.finish_crown(first)


def manty(f, h, r, rng, count=6, name='Pine foliage • Männyt'):
    """A pine: a bare red stem below flat, dark clouds of needles."""
    lean = rng.uniform(-.06,.06)*h
    f.tube((0.,0.,-.02),(lean,0.,.82*h),.03*h**.8,'Männynkuori',.016*h**.8,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        c = i/max(1,count-1)
        a, q = 2.39996*i+rng.uniform(-.3,.3), .5*r*(1.-.7*c)
        k = r*rng.uniform(.42,.56)*(1.-.25*c)
        crown.spray(lean*(.6+.4*c)+q*cos(a),q*sin(a),h*(.6+.36*c),k,k,.085*h,'Mänty %d'%max(1,min(5,round(2.2+1.8*c+rng.uniform(-.5,.5)))),rng,n=6)
    crown.finish_crown(first)


def havumetsa(name, spots, rng):
    """Forest at a distance: spruces of two cones, pines on their stems and pale birches, from (x, d, height)."""
    f = Frame(name)
    for x,d,h in spots:
        z, kind = maa(x,d)-.05, rng.random()
        g = f.child(x,d,z)
        if kind < .68:
            for low,top,r in ((.08,.66,.2),(.4,1.,.145)):
                n, turn = 6, rng.uniform(0.,1.)
                ring = [(r*h*rng.uniform(.85,1.15)*cos(turn+2*pi*i/n),r*h*rng.uniform(.85,1.15)*sin(turn+2*pi*i/n),low*h) for i in range(n)]
                tone = rng.choice(('Kuusi 0','Kuusi 1','Kuusi 1','Kuusi 2'))
                for a,b in zip(ring,ring[1:]+ring[:1]):
                    g.face([a,b,(0.,0.,top*h)],tone)
        elif kind < .92:
            g.tube((0.,0.,0.),(0.,0.,.7*h),.025*h,'Männynkuori',.015*h,n=4)
            g.lump(0.,0.,.74*h,.18*h,.18*h,.12*h,rng.choice(('Kuusi 1','Kuusi 2')),rng,n=7)
            g.lump(.07*h,0.,.9*h,.12*h,.12*h,.09*h,'Kuusi 2',rng,n=6)
        else:
            g.tube((0.,0.,0.),(0.,0.,.5*h),.015*h,'Tuohi',n=4)
            g.lump(0.,0.,.56*h,.17*h,.17*h,.24*h,rng.choice(('Lehti 0','Lehti 1')),rng,n=7)
            g.lump(.05*h,0.,.8*h,.11*h,.11*h,.15*h,'Lehti 1',rng,n=6)


for name,tone,shade in (('Kuusi 0','2f4a35','20362a'),('Kuusi 1','3b5a3d','2a4530'),('Kuusi 2','4d6d47','3a5639'),('Lehti 0','8aa656','688542'),('Lehti 1','a3ba66','7f9a4c')):
    surface(name,tone,.9,texture=(shade,(5.,5.,5.),.03))


# --- Boats -----------------------------------------------------------------------------------

def runko(f, l, beam, vari, raita, sheer=1., pera=False, kansi='Puu'):
    """Swept hull along x with a sheer stripe and a gunwale. The waterline is at zero."""
    last = None
    for u,b,h in ((-.49,.72 if pera else .3,.97),(-.4,.9 if pera else .66,.87),(-.2,.99,.8),(.05,1.,.76),(.27,.8,.86),(.42,.42,1.06),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.95,.3*top),(1.02,.85*top),(1.05,top))
        flanks = [[((u*.98 if j < 1 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate((vari,vari,raita)):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],kansi)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],vari)
        last = flanks


def purje(f, a, b, c, vatsa, mat, n=4):
    """A bellied triangular sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t = j/(n+1.)
        row = []
        for i in range(n+1):
            u = i/n
            p = [a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t for k in range(3)]
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(p[k]+vatsa[k]*q for k in range(3)))
        rows.append(row)
    for low,up in zip(rows,rows[1:]):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],mat)


def soutuvene(f, l, vari, rng, soutaja=False):
    """A clinker-built rowing boat, wooden inside."""
    runko(f,l,.34*l,vari,'Valkoinen',.9,False,'Puu')
    for u in (-.3,-.06,.18):
        f.box(u*l,0.,.118*l,.07*l,.28*l,.02*l,'Puu harmaa')
    if soutaja:
        ihminen(f.child(-.06*l,0.,.02*l,90.),rng,.62)
        for s in (-1,1):
            f.tube((.0,s*.12*l,.17*l),(.06*l,s*.46*l,.0),.012*l,'Puu',n=4)


def moottorivene(f, l, raita):
    """A small cabin cruiser."""
    runko(f,l,.34*l,'Kylki',raita,1.05,True,'Puu')
    f.box(.06*l,0.,.18*l,.36*l,.24*l,.11*l,'Valkoinen')
    f.box(.07*l,0.,.205*l,.37*l,.245*l,.05*l,'Lasi')
    f.box(.04*l,0.,.245*l,.4*l,.26*l,.02*l,'Valkoinen')
    f.tube((-.05*l,0.,.25*l),(-.05*l,0.,.42*l),.008*l,'Teräs',n=4)


def purjevene(f, l, raita, tuulessa=1., purjeet=True):
    """A yacht under sail, or with a covered boom at her berth."""
    runko(f,l,.29*l,'Kylki',raita,.85,True)
    f.box(-.02*l,0.,.13*l,.36*l,.17*l,.06*l,'Valkoinen')
    f.box(0.,0.,.135*l,.27*l,.176*l,.026*l,'Lasi')
    m = 1.32*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.011*l,'Teräs',.007*l,n=4)
    if not purjeet:
        f.tube((.06*l,0.,.25*l),(-.36*l,.03*l*tuulessa,.265*l),.026*l,raita,n=5)
        for x in (.5,-.48):
            f.tube((.08*l,0.,.98*m),(x*l,0.,.13*l),.0036*l,'Köysi',n=3)
        return
    y = .07*l*tuulessa
    f.tube((.07*l,0.,.25*l),(-.38*l,y*1.6,.24*l),.01*l,'Teräs',n=4)
    purje(f,(.065*l,0.,.27*l),(-.37*l,y*1.6,.26*l),(.07*l,0.,.96*m),(0.,y*1.3,0.),'Purje')
    purje(f,(.49*l,0.,.17*l),(.02*l,y*1.5,.2*l),(.1*l,0.,.86*m),(0.,y*1.6,0.),'Purje')


def tynnyri(f, x, d, z, r=.13, h=.34, maaten=False):
    """A tar barrel, standing or lying across."""
    if maaten:
        f.tube((x,d-h*.5,z+r),(x,d,z+r),r*.86,'Tammi',r,n=8)
        f.tube((x,d,z+r),(x,d+h*.5,z+r),r,'Tammi',r*.86,n=8)
        return
    sorvi(f,[(z,r*.84),(z+.5*h,r),(z+h,r*.84)],'Tammi',8,x,d)
    for k in (.2,.8):
        sorvi(f,[(z+k*h-.02,r*.955),(z+k*h+.02,r*.955)],'Rauta',8,x,d,lid=False)


def tervavene(f, l, rng):
    """A tar boat: a long, narrow river boat under oars, with her load of barrels."""
    runko(f,l,.15*l,'Terva','Tammi',.62,False,'Puu')
    for i in range(7):
        tynnyri(f,(-.27+.075*i)*l,0.,.055*l,.026*l,.1*l,maaten=True)
    for u in (.3,.37):
        ihminen(f.child(u*l,0.,.04*l,90.),rng,.6)
        for s in (-1,1):
            f.tube((u*l,s*.05*l,.1*l),((u-.03)*l,s*.24*l,-.005*l),.006*l,'Puu',n=4)
    ihminen(f.child(-.4*l,0.,.06*l,90.),rng,.72)
    f.tube((-.4*l,.03*l,.13*l),(-.62*l,.1*l,-.01*l),.007*l,'Puu',n=4)


def kaljaasi(f, l):
    """A wooden coaster with two masts at the quay, her sails furled on the booms."""
    runko(f,l,.27*l,'Terva','Valkoinen',1.05,True,'Puu')
    deck = .125*l
    f.box(-.32*l,0.,deck+.05*l,.17*l,.15*l,.1*l,'Lauta valkoinen')
    f.box(-.32*l,0.,deck+.106*l,.19*l,.17*l,.014*l,'Pelti vihreä')
    for u in (-.36,-.32,-.28):
        pinta(f,u*l,-.077*l,deck+.06*l,.022*l,.035*l,'Ikkuna 3')
    f.box(-.02*l,0.,deck+.02*l,.13*l,.12*l,.05*l,'Punamulta')
    f.box(.29*l,0.,deck+.03*l,.05*l,.05*l,.06*l,'Tammi')
    for u,h,boom in ((.15,1.08,.3),(-.2,.92,.31)):
        f.tube((u*l,0.,.1*l),(u*l,0.,.74*h*l),.0125*l,'Masto',.01*l,n=7)
        f.tube((u*l,0.,.7*h*l),(u*l,0.,h*l),.008*l,'Masto',.004*l,n=5)
        f.box(u*l,0.,.72*h*l,.035*l,.05*l,.012*l,'Tammi')
        f.tube((u*l,0.,.24*l),((u-boom)*l,0.,.27*l),.009*l,'Masto',n=5)
        f.tube(((u-.01)*l,0.,.268*l),((u-boom*.92)*l,0.,.297*l),.021*l,'Purje',.016*l,n=6)
        f.tube((u*l,0.,.31*l),((u-boom*.72)*l,0.,.345*l),.007*l,'Masto',n=4)
        for s in (-1,1):
            for o in (-.035,0.,.035):
                f.tube(((u+o)*l,s*.137*l,.14*l),(u*l,0.,.73*h*l),.0022*l,'Köysi',n=3)
        f.tube((u*l,0.,h*l),((u-boom)*l,0.,.27*l),.002*l,'Köysi',n=3)
    f.tube((.45*l,0.,.18*l),(.7*l,0.,.255*l),.01*l,'Masto',.006*l,n=6)
    for a,b in (((.7,.255),(.15,1.02)),((.6,.225),(.15,.8)),((.15,1.06),(-.2,.9)),((-.2,.9),(-.49,.15))):
        f.tube((a[0]*l,0.,a[1]*l),(b[0]*l,0.,b[1]*l),.0022*l,'Köysi',n=3)
    siniristi(f.child(-.49*l,0.,.13*l),.2*l,.13*l)


# --- The policeman -----------------------------------------------------------------------------

poliisi = 1.6, -1.5


def toripolliisi(rng):
    """The round bronze policeman of the market square on his granite, hands behind his back."""
    g = Frame('Toripolliisi • jalusta',*varaa(*poliisi,2.2),0.,ruutu)
    sorvi(g,[(0.,2.),(.13,2.)],'Graniitti tumma',20)
    sorvi(g,[(.13,1.74),(.27,1.74)],'Graniitti',20)
    sorvi(g,[(.27,1.42),(.34,1.38),(.98,1.3),(1.03,1.4),(1.14,1.4)],'Graniitti',20)
    f = Frame('Toripolliisi',*poliisi,1.14,-24.)
    f.box(0.,-1.33,-.5,.9,.05,.36,'Pronssi')
    m = Muoto(f,'Toripolliisi • hahmo',4.5)
    vartalo = [(.2,0.,0.,.232,.185),(.212,0.,0.,.24,.193),(.3,0.,-.006,.244,.207),(.38,0.,-.015,.259,.23),(.44,0.,-.022,.272,.247),(.5,0.,-.026,.277,.252),(.56,0.,-.022,.269,.238),
               (.62,0.,-.013,.251,.21),(.675,0.,-.004,.232,.177),(.715,0.,0.,.21,.15),(.745,0.,.004,.172,.125),(.768,0.,.002,.118,.1),(.782,0.,0.,.095,.088)]
    m.pino(vartalo,'Pronssi',36,pohja=True)

    def edessa(x, z):
        """The front of the coat at this height."""
        for a,b in zip(vartalo,vartalo[1:]):
            if a[0] <= z <= b[0]:
                t = (z-a[0])/(b[0]-a[0])
                _, _, c, p, q = (i+(j-i)*t for i,j in zip(a,b))
                return c-q*sqrt(max(0.,1.-(x/p)**2))

    m.pino([(.448,0.,-.023,.28,.255),(.452,0.,-.024,.287,.262),(.49,0.,-.026,.289,.264),(.494,0.,-.026,.28,.255)],'Pronssi tumma',36,lid=False)
    for z in (.36,.545,.6,.655,.705):
        for s in (-1,1):
            m.pallo(s*.047,edessa(s*.047,z)-.003,z,.0145,.01,.0145,'Pronssi kirkas',10,5)
    for s in (-1,1):
        x = s*.115                              # trousers and boots, a little apart
        m.pino([(0.,x,-.04,.078,.122),(.012,x,-.042,.083,.13),(.03,x,-.042,.082,.128),(.055,x,-.03,.074,.104),(.08,x,-.004,.066,.074),(.12,x,.0,.069,.075)],'Pronssi tumma',18)
        m.pino([(.1,x,0.,.081,.085),(.125,x,0.,.088,.092),(.2,x,0.,.094,.1),(.26,x,0.,.1,.11)],'Pronssi',18)
        # the arm goes round to the back, a cuff above the hand
        m.pallo(s*.208,.004,.69,.066,.068,.062,'Pronssi',14,8)
        m.putki([(s*.214,.004,.692,.062),(s*.262,.026,.615,.061),(s*.292,.06,.53,.057),(s*.268,.13,.482,.053),(s*.2,.205,.462,.047),(s*.14,.238,.456,.043)],'Pronssi',14)
        m.putki([(s*.176,.222,.459,.05),(s*.146,.238,.456,.05)],'Pronssi tumma',14)
        m.pallo(s*.09,.258,.452,.055,.038,.042,'Pronssi',12,7)
        # shoulder strap and chest pocket
        m.putki([(s*.12,.002,.762,.016),(s*.2,.002,.742,.02),(s*.238,.002,.72,.014)],'Pronssi tumma',8)
        a, b, z = s*.115, s*.185, .618
        m.lisaa([(p,edessa(p,q)-o,q) for o in (.002,.012) for p,q in ((min(a,b),z),(max(a,b),z),(max(a,b),z+.03),(min(a,b),z+.03))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Pronssi tumma')
        # ears and cheeks
        m.pallo(s*.094,.006,.876,.013,.022,.028,'Pronssi',10,6)
        m.pallo(s*.047,-.06,.856,.035,.035,.031,'Pronssi',12,7)
    q = edessa(0.,.47)-.012
    m.lisaa([(i*.036,q-o,.47+j*.024) for o in (0.,.014) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Pronssi kirkas')
    m.pino([(.75,0.,.002,.128,.112),(.788,0.,-.002,.112,.104),(.796,0.,-.002,.098,.09)],'Pronssi tumma',22)
    m.pallo(0.,-.014,.822,.1,.096,.05,'Pronssi',20,8)             # the double chin
    m.pallo(0.,0.,.882,.09,.096,.098,'Pronssi',22,12)
    m.pallo(0.,-.104,.876,.021,.028,.019,'Pronssi kirkas',12,7)
    m.putki([(-.032,-.095,.842,.005),(0.,-.103,.837,.006),(.032,-.095,.842,.005)],'Pronssi tumma',6)
    for s in (-1,1):
        m.pallo(s*.035,-.088,.898,.012,.009,.01,'Pronssi tumma',8,5)
    # the peaked cap: a band, the crown that rises to the front, the shining visor and the badge
    m.pino([(.924,0.,.002,.097,.103),(.962,0.,0.,.101,.108)],'Pronssi tumma',26,lid=False)
    m.pino([(.96,0.,0.,.102,.109),(.983,0.,-.006,.133,.14),(.998,0.,-.008,.137,.145),(1.014,0.,-.004,.112,.118),(1.022,0.,0.,.05,.055)],'Pronssi',26,nojaa=.16)
    n = 14
    kaari = [pi*(1.11+.78*i/n) for i in range(n+1)]
    vs = [(r*cos(a)*.96,r*sin(a)*(1.06 if k%2 == 0 else 1.),z-.022*max(0.,-sin(a))*(k%2)) for k,(r,z) in enumerate(((.101,.94),(.152,.936),(.101,.93),(.152,.927))) for a in kaari]
    q = n+1
    m.lisaa(vs,[(i,i+1,q+i+1,q+i)[::-1] for i in range(n)]+[(2*q+i,2*q+i+1,3*q+i+1,3*q+i) for i in range(n)]+[(q+i,q+i+1,3*q+i+1,3*q+i)[::-1] for i in range(n)],'Pronssi tumma')
    m.pallo(0.,-.13,.985,.02,.01,.022,'Pronssi kirkas',12,7)
    m.putki([(.262,-.075,.462,.008),(.285,-.085,.43,.015),(.3,-.08,.27,.018)],'Pronssi tumma',10)        # the truncheon
    m.valmis()
    f.light('Toripolliisi',(-2.9,-4.6,1.),260.,.3,'ffdcac',(0.,0.,2.9))
    f.light('Toripolliisi',(3.,-4.1,.9),140.,.3,'ffcf96',(0.,0.,2.9))
    kukat = Frame('Toripolliisi • kukat',*poliisi,0.,ruutu)
    for i in range(90):
        a, r = 2*pi*i/90, rng.uniform(1.78,1.94)
        if not 4.35 < a < 5.1:
            kukat.lump(r*cos(a),r*sin(a),.18,.085,.085,.08,rng.choice(('Oranssi','Keltainen','Valkoinen','Nurmi','Nurmi tumma')),rng,n=5,bands=2)


# --- The market hall ---------------------------------------------------------------------------

def torni(f, x, d, z, w, mat='Tiili', lakki='Kivi'):
    """A pier with a stone cap and a small spire."""
    f.box(x,d,z*.5,w,w,z,mat)
    f.box(x,d,z+.05,w+.14,w+.14,.1,lakki)
    pyramidi(f,x,d,z+.1,w+.02,w+.02,1.5*w,'Pelti vihreä')
    f.lump(x,d,z+.1+1.55*w,.05,.05,.07,'Kulta',n=5)


def seina(f, s, x, d0, d1, z0, z1, mat):
    """A side wall at s*x that faces away from the middle of the house."""
    p, q = (d0,d1) if s > 0 else (d1,d0)
    f.face([(s*x,p,z0),(s*x,q,z0),(s*x,q,z1),(s*x,p,z1)],mat)


def kauppahalli(rng):
    """The market hall: a brick nave between low aisles, a wooden clerestory, pointed openings and a gable to the square."""
    f = paikka('Kauppahalli',-7.1,-8.5)
    a, b, n = 1.95, 3.35, 13.
    z1, z2, z3, top = 2.15, 2.8, 3.72, 5.15
    for t in (-6.6,-3.6,-.4,2.6):
        for s in (-8.9,-5.3):
            varaa(*tori(s,t),2.3)
    f.box(0.,n*.5,.16,2*b+.14,n+.14,.32,'Graniitti')
    for s in (-1,1):
        seina(f,s,b,0.,n,.3,z1,'Tiili')
        seina(f,s,a,0.,n,z2-.1,z3,'Lauta kerma')
        edge = [(s*a,0.,.3),(s*b,0.,.3),(s*b,0.,z1+.12),(s*a,0.,z2+.12)]
        f.face(edge if s > 0 else edge[::-1],'Tiili')
        f.beam((s*(b+.05),-.02,z1+.14),(s*a,-.02,z2+.14),.13,.34,'Kivi')
        e = b+.16
        slope = [(e,.02,z1-.05),(e,n+.1,z1-.05),(a,n+.1,z2),(a,.02,z2)] if s > 0 else [(-e,n+.1,z1-.05),(-e,.02,z1-.05),(-a,.02,z2),(-a,n+.1,z2)]
        lape(f,*slope,'Pelti musta',.5 if s < 0 else 0)
    f.face([(b,n,.3),(-b,n,.3),(-b,n,z1),(b,n,z1)],'Tiili')
    f.face([(a,n,z1),(-a,n,z1),(-a,n,z3),(0.,n,top),(a,n,z3)],'Lauta kerma')
    f.box(-b-.13,n*.5,z1-.1,.12,n,.1,'Kivi')
    # the wooden clerestory with its row of windows
    vasen = f.child(-a,n*.5,0.,-90.)
    for i in range(14):
        x = (i-6.5)*n/14
        ikkuna(vasen,x,(z2+z3)*.5+.06,.52,.5,rng,warm=True)
        vasen.box(x+n/28,-.02,(z2+z3)*.5,.07,.05,z3-z2,'Valkoinen')
    vasen.box(0.,-.03,z3-.05,n,.08,.1,'Valkoinen')
    # the roof of the nave with two louvred lanterns
    katto(f.child(0.,n*.5+.12,0.,90.),n-.1,2*a+.44,z3-.05,top-z3,'Pelti musta','harja',None,.5)
    for d in (4.4,9.2):
        f.box(0.,d,top+.16,.84,.84,.62,'Lauta kerma')
        for g,_,seen in sivut(f.child(0.,d,0.),.84,.84):
            if seen:
                for k in range(3):
                    pinta(g,0.,-.02,top+.14+.12*k,.6,.05,'Pelti ruskea')
        f.box(0.,d,top+.5,1.,1.,.06,'Valkoinen')
        pyramidi(f,0.,d,top+.52,1.02,1.02,.6,'Pelti vihreä')
    # the west side: a pair of lancets in every bay
    sivu = f.child(-b,n*.5,0.,-90.)
    bays = 8
    for i in range(bays):
        x = (i-(bays-1)*.5)*n/bays
        sivu.box(x+n/bays*.5-.02,-.06,z1*.5,.2,.14,z1,'Tiili')
        for o in (-.3,.3):
            suippoikkuna(sivu,x+o,.78,.4,1.3,lasi(rng,True),k=.9,ruudut=1,o=.06)
    sivu.box(0.,-.05,.62,n,.06,.09,'Kivi')
    # the gable
    d0 = -.1
    f.prism([(-a,.3),(a,.3),(a,z3+.32),(0.,top+.5),(-a,z3+.32)],d0,.34,'Tiili')
    for s in (-1,1):
        f.beam((s*(a+.04),.07,z3+.36),(0.,.07,top+.56),.15,.46,'Kivi')
        for i in range(8):                      # corbels climb below the coping
            t = (i+.6)/8.6
            f.box(s*a*(1.-t),d0-.05,z3+.1+(top-z3+.2)*t,.12,.1,.2,'Kivi' if i%2 else 'Tiili')
        torni(f,s*a,-.05,4.3,.42)
        torni(f,s*b,-.02,2.55,.4)
        suippoikkuna(f,s*(a+b)*.5,.85,.62,1.45,lasi(rng,True),d=-.01)
    torni(f,0.,.07,top+.42,.26,'Kivi')
    f.box(0.,d0-.03,2.8,3.4,.06,.46,'Kivi')
    teksti(f,0.,d0-.09,2.65,'KAUPPAHALLI',.3,.024,'Punamulta')
    for x,w,jalka in ((-.8,.54,3.56),(0.,.7,3.84),(.8,.54,3.56)):
        suippoikkuna(f,x,3.16,w,jalka,'Ikkuna 5',d=d0)
    f.tube((0.,d0-.07,4.95),(0.,d0,4.95),.25,'Kivi',n=14)
    f.tube((0.,d0-.09,4.95),(0.,d0-.06,4.95),.18,'Ikkuna 5',n=14)
    # the porch: a brick gable with wooden doors behind a pointed arch
    p = d0-.72
    f.prism([(-1.02,0.),(1.02,0.),(1.02,1.62),(0.,2.42),(-1.02,1.62)],p,.74,'Tiili')
    for s in (-1,1):
        f.beam((s*1.1,p+.1,1.61),(0.,p+.1,2.48),.12,.36,'Kivi')
        slope = [(1.12,p,1.6),(1.12,d0,1.6),(0.,d0,2.44),(0.,p,2.44)] if s > 0 else [(-1.12,d0,1.6),(-1.12,p,1.6),(0.,p,2.44),(0.,d0,2.44)]
        lape(f,*slope,'Pelti musta',.24)
        f.box(s*.98,p-.04,.85,.26,.2,1.7,'Tiili')
        f.box(s*.98,p-.04,1.74,.34,.28,.08,'Kivi')
        f.lump(s*.78,p-.22,1.36,.075,.075,.11,'Lyhty',n=6)
    f.prism(suippo(0.,.02,1.38,.94,.84),p-.07,.07,'Kivi')
    f.face([(x,p-.085,z) for x,z in suippo(0.,.02,1.16,.94,.84)],'Ikkuna 5')
    for s in (-1,1):
        f.box(s*.27,p-.1,.48,.5,.03,.9,'Tammi')
        pinta(f,s*.27,p-.125,.64,.32,.4,'Ikkuna 3')
        f.lump(s*.06,p-.14,.46,.03,.03,.03,'Kulta',n=5)
    f.box(0.,p-.1,.96,1.16,.04,.07,'Kivi')
    f.box(0.,p-.3,.05,2.6,.6,.1,'Graniitti')
    siniristi(f.child(0.,.07,top+.95),1.5,.95)
    f.light('Kauppahalli',(-1.5,-3.2,.3),26.,.25,'ffd49a',(-.6,0.,3.))
    f.light('Kauppahalli',(1.7,-2.9,.3),20.,.25,'ffd49a',(.6,0.,3.4))
    f.light('Kauppahalli',(-b-2.2,3.,1.7),14.,.25,'ffc98a',(-b,4.2,.8))
    f.light('Kauppahalli',(-b-2.2,9.,1.7),12.,.25,'ffc98a',(-b,9.6,.8))


# --- Stalls and storehouses ----------------------------------------------------------------------

def koju(f, rng, w=1.9, l=1.3, kangas='Oranssi', tavara=None):
    """A market stall: an orange canopy on four posts over a counter of crates."""
    h, top = 1.16, 1.62
    a, b = w*.5, l*.5
    for i in (-1,1):
        for j in (-1,1):
            f.tube((i*(a-.06),j*(b-.06),0.),(i*(a-.06),j*(b-.06),h),.022,'Puu',n=4)
    for s in (-1,1):
        f.face([(s*a,s*b,h),(-s*a,s*b,h),(-s*a,0.,top),(s*a,0.,top)],kangas)
        f.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0.,top)],kangas)
        y = s*(b+.005)
        for i in range(8):                      # the scalloped edge
            x = -a+w*(i+.5)/8
            f.face([(x-w/16,y,h),(x-w/16,y,h-.13),(x,y,h-.19),(x+w/16,y,h-.13),(x+w/16,y,h)][::-s],'Valkoinen' if i%2 else kangas)
    for k,(g,m,seen) in enumerate(sivut(f.child(0.,0.,h-.09),w,l)):
        if seen and k%2:
            pinta(g,0.,-.005,0.,m,.2,kangas)
    f.box(0.,-.2*l,.24,.94*w,.5*l,.46,'Puu')
    pinta(f,0.,-.2*l-.25*l-.012,.25,.9*w,.4,rng.choice(('Oranssi vaalea','Valkoinen','Lauta vihreä','Oranssi')))
    tavara = tavara or rng.choice((('Lakka','Mansikka','Herne'),('Peruna','Herne','Mansikka'),('Lohi','Lohi','Valkoinen'),('Lakka','Lakka','Mansikka'),('Keltainen','Roosa','Punainen')))
    for i in range(5):
        x, tone = (i-2)*.18*w, rng.choice(tavara)
        c = f.child(x,-.2*l,.47)
        c.box(0.,0.,.05,.16*w,.42*l,.1,'Puu harmaa')
        for k in range(5):
            c.lump(rng.uniform(-.05,.05)*w,rng.uniform(-.15,.15)*l,.12,.07,.07,.055,tone,n=5,bands=2)
    f.lump(0.,0.,1.12,.055,.055,.07,'Lyhty',n=6)
    ihminen(f.child(rng.uniform(-.3,.3)*w,.22*l,0.),rng)


def kojut(rng):
    """The stalls stand back to back in rows on the right of the square, a few flower sellers in front of the hall."""
    k = 0
    for t,turn in ((5.7,180.),(4.1,0.),(-.2,180.),(-1.8,0.),(-6.1,180.),(-7.7,0.)):
        for s in (6.1,8.35,10.6,14.1,16.35):
            if s > 15. and t < -5.:
                continue
            x, d = tori(s+rng.uniform(-.08,.08),t+rng.uniform(-.05,.05))
            if not vapaa(x,d,.6):
                continue
            varaa(x,d,1.05)
            f = Frame('Kojut %d'%(k%4),x,d,0.,ruutu+turn+rng.uniform(-1.5,1.5))
            koju(f,rng,kangas='Oranssi' if rng.random() < .82 else 'Oranssi vaalea')
            if k%4 == 0:
                f.light('Kojut',(0.,-.3,1.),5.,.2,'ffbd72')
            k += 1
    varaa(*tori(15.,-9.2),2.5)
    kahviteltta(paikka('Kojut 5',15.,-9.2,0.,2.),rng)
    for s,t in ((-11.9,-11.2),(-9.3,-11.6),(-4.4,-11.4)):
        x, d = varaa(*tori(s,t),1.1)
        koju(Frame('Kojut 5',x,d,0.,ruutu),rng,tavara=('Roosa','Keltainen','Punainen','Lila'))
        for o in (-.8,-.27,.27,.8):
            kukkia(Frame('Kojut • kukat',x+o,d-1.05+.28*o,0.,ruutu),.42,.4,rng,.1)
    f = Frame('Kojut 5',*tori(-4.4,-11.4),0.,ruutu)
    f.light('Kojut',(0.,-.3,1.),5.,.2,'ffbd72')


def kahviteltta(f, rng, w=4.2, l=2.6):
    """The coffee tent of the square: tables below one long orange canopy."""
    h, top = 1.42, 2.1
    a, b = w*.5, l*.5
    for i in (-1.,0.,1.):
        for j in (-1,1):
            f.tube((i*(a-.06),j*(b-.06),0.),(i*(a-.06),j*(b-.06),h),.028,'Valkoinen',n=5)
    for s in (-1,1):
        n = 6
        for i in range(n):                      # panels of cloth in two shades
            p, q = -a+w*i/n, -a+w*(i+1)/n
            f.face([(p,s*b,h),(q,s*b,h),(q,0.,top),(p,0.,top)][::-s],'Oranssi' if i%2 else 'Oranssi vaalea')
            y = s*(b+.006)
            f.face([(p,y,h),(p,y,h-.16),(.5*(p+q),y,h-.24),(q,y,h-.16),(q,y,h)][::-s],'Valkoinen' if i%2 else 'Oranssi')
        f.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0.,top)],'Oranssi')
    for i in range(4):
        x, d = (i-1.5)*w*.24, (-.42 if i%2 else .42)
        poyta(f.child(x,d),rng)
        for k in range(2):
            ihminen(f.child(x+rng.uniform(-.42,.42),d+rng.choice((-.5,.5)),-.12,rng.uniform(0.,360.)),rng,.7)
    for i in range(5):
        f.lump((i-2)*w*.2,0.,h+.2,.05,.05,.065,'Lyhty',n=6)
    f.light('Kahviteltta',(0.,-.2,1.3),16.,.3,'ffbd72')


def lautaseina(f, w, h, mat, vali=.2, z=0., paaty=0.):
    """Vertical battens on a boarded front, up to a gable of this height."""
    n = max(2,round(w/vali))
    for i in range(1,n):
        x = -w*.5+w*i/n
        top = h+paaty*(1.-abs(x)/(w*.5))
        f.box(x,-.012,(z+top)*.5,.035,.024,top-z,mat)


def aitta(f, w, l, h, r, rng, seina='Punamulta', kattopelti='Huopa', ovi='Puu', kyltti=None):
    """A salt storehouse of red boards with white corners, its gable to the square."""
    f.box(0.,0.,.1,w-.1,l-.1,.26,'Graniitti tumma')
    z = .2
    for k,(g,m,seen) in enumerate(sivut(f,w,l)):
        gable = k%2 == 0
        g.face([(-m*.5,0.,z),(m*.5,0.,z),(m*.5,0.,h),(-m*.5,0.,h)],seina)
        if gable:
            g.face([(-m*.5,0.,h),(m*.5,0.,h),(0.,0.,h+r)],seina)
        if not seen:
            continue
        lautaseina(g,m,h,'Punamulta vaalea' if seina == 'Punamulta' else seina,z=z,paaty=r if gable else 0.)
        for s in (-1,1):
            g.box(s*(m*.5-.03),-.02,(z+h)*.5,.1,.05,h-z,'Valkoinen')
        if gable:
            g.box(0.,-.035,.78,.92,.05,1.14,'Valkoinen')
            g.box(0.,-.05,.76,.78,.05,1.08,ovi)
            for s in (-1,1):
                g.beam((s*.36,-.08,.26),(s*.03,-.08,1.26),.05,.02,'Valkoinen')
                ikkuna(g,s*w*.34,.95,.32,.42,rng)
            g.box(0.,-.03,h+.3*r,.56,.05,.52,'Valkoinen')
            g.box(0.,-.05,h+.3*r,.46,.04,.44,ovi)
            g.box(0.,-.24,h+.76*r,.07,.5,.07,'Tammi')
            if kyltti:
                g.box(0.,-.06,h-.12,.13*len(kyltti)+.3,.04,.26,'Valkoinen')
                teksti(g,0.,-.095,h-.21,kyltti,.17,.014,'Laivasto')
        else:
            for x in (-.28*m,.28*m):
                ikkuna(g,x,.98,.34,.42,rng)
    o = f.child(0.,0.,0.,90.)
    katto(o,l+.36,w+.4,h-.04,r+.06,kattopelti,'harja',None,.36)
    f.box(0.,0.,h+r+.06,.16,l+.36,.05,kattopelti)


def terassi(f, w, l, rng, kangas='Purje', poydat=4):
    """A wooden deck with tables, parasols, a rail and lamps on a line."""
    f.box(0.,0.,.08,w,l,.16,'Puu')
    for i in range(round(w/.16)):
        f.box(-w*.5+.08+.16*i,0.,.166,.02,l,.012,'Puu harmaa')
    for i in range(poydat):
        poyta(f.child((i-(poydat-1)*.5)*w/poydat,rng.uniform(-.12,.12)*l,.17),rng,varjossa=kangas)
    for a in (-1,1):
        f.tube((a*w*.5,-l*.5,0.),(a*w*.5,-l*.5,1.5),.022,'Puu',n=4)
    n = 9
    points = [(-w*.5+w*i/n,-l*.5,1.5-.9*(i/n)*(1.-i/n)) for i in range(n+1)]
    f.line(points,.008,'Rauta',n=3)
    for p in points[1:-1]:
        f.lump(*p[:2],p[2]-.05,.035,.035,.045,'Lyhty',n=5,bands=2)


def aitat(rng):
    """The red storehouses along the quay: a gap on the right opens to the bridge."""
    f = 'Aitat'
    for s,w,h,r,kyltti in ((7.6,3.,1.75,1.2,None),(10.9,2.7,1.6,1.1,None),(17.1,3.2,1.85,1.3,None),(20.6,2.9,1.65,1.15,None),(-14.1,3.1,1.8,1.25,None),(-17.6,2.8,1.6,1.1,None),(-21.,3.1,1.75,1.2,None),(-24.4,2.9,1.6,1.1,None)):
        g = paikka(f,s,10.,0.)
        varaa(*tori(s,10.),1.9)
        aitta(g,w,2.9,h,r,rng,ovi=rng.choice(('Puu','Tammi','Lauta sininen')),kattopelti=rng.choice(('Huopa','Pelti musta','Huopa')))
        if s in (7.6,17.1,-14.1):
            varaa(*tori(s,7.7),1.3)
            terassi(paikka('Aitat • terassit',s,7.7),w,1.35,rng,rng.choice(('Purje','Oranssi vaalea')),3)
            g.light('Aitat',(0.,-3.6,1.5),26.,.3,'ffbe78')


# --- The quay and the ground ---------------------------------------------------------------------

def laatta(name, s0, s1, t0, t1, z, mat, ns=1, nt=1):
    """A level piece of ground between grid lines."""
    grid_mesh(name,ns,nt,lambda i,j: xyz(*tori(s0+(s1-s0)*i/ns,t0+(t1-t0)*j/nt),z),mat)


def alusta():
    """The paving of the square, Rantakatu in front of it and the pedestrian street that leads up from the town."""
    laatta('Hand-laid limestone paving',-38.,40.,-12.2,reuna-.24,0.,'Kiveys',26,9)
    # Extend the lower surface under the next one. From a low angle
    # the camera used to see through both changes of level.
    laatta('Road bed',-40.,44.,-17.2,-12.7,-.04,'Asfaltti',28,2)
    laatta('Towpath',-40.,44.,-12.9,-12.,-.02,'Pyörätie',28,1)
    for s0,s1 in ((-40.,-3.4),(5.2,44.)):
        laatta('Service lane',s0,s1,-18.6,-17.,0.,'Kiveys',12,1)
        laatta('Service lane',s0,s1,-25.4,-18.6,0.,'Kiveys',12,2)
        laatta('Service lane',s0,s1,-41.,-25.4,0.,'Betoni',12,5)
        laatta('Service lane',s0,s1,-62.4,-45.2,0.,'Betoni',12,5)
        laatta('Service lane',s0,s1,-84.,-66.,0.,'Betoni',12,5)
        for t0,t1 in ((-45.2,-41.),(-66.,-62.4)):
            laatta('Road bed',s0,s1,t0,t1,-.02,'Asfaltti',12,2)
    laatta('Hand-laid limestone paving',-3.4,5.2,-84.,-17.,0.,'Nupukivi',3,22)
    f = Frame('Reunakivet')
    for t in (-17.,-12.2):
        for i in range(28):
            g = f.child(*tori(-38.5+3.*i,t),-.02,ruutu)
            g.box(0.,0.,0.,2.96,.14,.09,'Graniitti')
    raita = Frame('Vaaleat raidat')
    for s in (-1.6,3.4):                        # pale runs of flags lead from the street to the policeman
        for i in range(24):
            raita.child(*tori(s,-81.+2.7*i),0.,ruutu).box(0.,0.,.005,.5,2.6,.05,'Kiveys vaalea')
    for i in range(18):
        raita.child(*tori(-28.+3.6*i,-14.95),0.,ruutu).box(0.,0.,-.03,1.5,.09,.03,'Valkoinen')
    for i in range(9):                          # the crossing
        raita.child(*tori(-2.8+.92*i,-14.95),0.,ruutu).box(0.,0.,-.028,.46,3.7,.034,'Valkoinen')


def laituri(rng):
    """The granite quay with its fender piles, bollards, ladders and wooden landing stages."""
    f, k = paikka('Laiturimuuri',0.,reuna), Frame('Quay coping',*tori(0.,reuna),0.,ruutu)
    a, b = -40., 21.4
    f.face([(b,0.,-.95),(a,0.,-.95),(a,0.,-.08),(b,0.,-.08)],'Graniitti tumma')
    f.face([(a,0.,-.95),(b,0.,-.95),(b,0.,-.08),(a,0.,-.08)],'Graniitti tumma')
    f.face([(b,0.,-.95),(b,-6.,-.95),(b,-6.,-.08),(b,0.,-.08)][::-1],'Graniitti tumma')
    n = 44
    for i in range(n):
        k.box(a+(b-a)*(i+.5)/n,-.13,-.02,(b-a)/n-.02,.34,.17,'Graniitti')
    for i in range(24):
        f.tube((a+1.+2.6*i,.07,-.9),(a+1.+2.6*i,.07,.12),.075,'Puu harmaa',n=6)
    for i in range(12):
        s = -33.+4.9*i
        sorvi(f,[(.05,.13),(.3,.1),(.32,.16),(.38,.16)],'Rauta',8,s,-.55)
    for s,t0,l,w,turn in ((-6.6,reuna,4.4,.95,90.),(-10.,reuna,4.,.95,90.),(5.4,reuna+.65,4.6,1.15,0.),(16.6,reuna+.6,5.,1.,0.),(-17.,reuna,4.6,1.,90.),(-21.5,reuna,4.4,1.,90.)):
        g = paikka('Laiturit',s,t0,sea+.2,turn)
        o = l*.5 if turn else 0.
        g.box(o,0.,0.,l,w,.1,'Puu')
        for i in range(round(l/.24)):
            g.box(o-l*.5+.12+.24*i,0.,.055,.03,w,.012,'Puu harmaa')
        for i in range(3):
            for j in (-1,1):
                g.tube((o+(i-1)*.45*l,j*w*.46,-.7),(o+(i-1)*.45*l,j*w*.46,.42),.055,'Puu harmaa',n=6)
    laituri_valot = ((-9.,18.),(-1.2,24.),(4.6,0.),(12.7,20.),(15.4,0.),(-12.4,0.),(-19.4,20.),(23.,0.))
    for s,w in laituri_valot:
        x, d = varaa(*tori(s,reuna-.9),.3)
        lyhtypylvas(Frame('Laituri • lyhdyt',x,d,0.,ruutu),1.9,w,2)


def satama(rng):
    """The boats at the quay and on the strait."""
    kaljaasi(paikka('Kaljaasi',.4,reuna+1.05,sea+.02,180.),6.4)
    f = 'Veneet'
    for s,t,l,vari,turn in ((-7.7,13.7,1.5,'Lauta valkoinen',88.),(-5.6,14.4,1.4,'Punamulta',94.),(-5.6,16.2,1.35,'Lauta sininen',86.),(-9.,14.,1.5,'Lauta vihreä',92.),(-11.2,15.,1.5,'Lauta valkoinen',90.),
                            (4.2,14.35,1.5,'Lauta sininen',2.),(6.6,14.4,1.5,'Punamulta',-3.),(15.4,14.2,1.5,'Lauta valkoinen',4.),(18.2,14.25,1.4,'Lauta vihreä',-2.),(-16.,15.,1.5,'Punamulta',90.),(-18.1,14.4,1.6,'Lauta valkoinen',88.)):
        soutuvene(paikka(f,s,t,sea,turn),l,vari,rng)
    for s,t,l,raita,turn in ((9.,15.9,2.4,'Laivasto',176.),(19.4,16.2,2.6,'Punainen',4.),(-20.4,15.2,2.3,'Laivasto',92.),(-22.6,14.8,2.4,'Turkoosi',88.),(-12.6,17.4,2.5,'Sininen',150.)):
        moottorivene(paikka(f,s,t,sea,turn),l,raita)
    for x,d,yaw,l,power in kulkijat:
        g = Frame('Veneet • matkalla',x,d,meri(d)+.02,yaw)
        if l > 4.:
            tervavene(g,l,rng)
        elif l > 2.5:
            purjevene(g,l,rng.choice(('Laivasto','Punainen','Sininen')),1. if cos(radians(yaw)) > 0 else -1.)
        elif l > 2.:
            moottorivene(g,l,'Laivasto')
        else:
            soutuvene(g,l,'Lauta valkoinen',rng,True)


# x, d, heading, length and strength of the wake of all that is under way
kulkijat = [(-6.4,31.6,-172.,5.,.5),(9.6,21.2,16.,2.3,.95),(3.6,18.8,170.,1.5,.3),(-13.4,24.5,196.,3.,.4),(-12.2,42.,14.,2.6,.3),(17.4,24.6,205.,2.2,.3),
            (-13.4,66.,10.,2.7,.2),(-19.,55.,190.,2.8,.2)]


def lokit(rng):
    """Gulls over the stalls, the quay and the boats."""
    f = Frame('Lokit')
    for i in range(24):
        x, d, z = ((rng.uniform(4.,15.),rng.uniform(-6.,8.),rng.uniform(2.6,4.6)) if i < 9 else (rng.uniform(-7.,9.),rng.uniform(13.,24.),rng.uniform(1.,4.4)) if i < 19
                   else (rng.uniform(-20.,-9.),rng.uniform(12.,30.),rng.uniform(.8,3.6)))
        g, lift, k = f.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.08), 1.15
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Valkoinen',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Valkoinen')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Teräs')


# --- The square -------------------------------------------------------------------------------

def valokalat():
    """An imagined Lumo installation. A shoal of pleated lanterns over the market."""
    colours = (('Loisto','f7d991','ffe5a2'),('Valolohi','dd543e','ff6446'),
               ('Muikku','3cabb6','58dfdf'),('Ahven','e19439','ffae39'))
    for name,tone,tint in colours:
        surface(name,tone,.69)
        hehku(name,tint,2.,(.55,.04,.5,.95,1.))

    def lantern(g, size, tone):
        # Short paper ribs, two side fins and a notched, folded tail.
        profile = ((-.33,.03),(-.19,.114),(-.12,.15),(.09,.171),(.15,.16),(.27,.127),(.34,.045))
        def band(x, r):
            return [(size*x,.62*size*r*cos(i*pi/3),size*r*sin(i*pi/3)) for i in range(6)]
        rows = [band(*p) for p in profile]
        for k,(a,b) in enumerate(zip(rows,rows[1:])):
            for i in range(6):
                j = (i+1)%6
                g.face((a[i],a[j],b[j],b[i]),'Loisto' if k in (1,3) else tone)
        g.face(rows[0][::-1],tone)
        g.face(rows[-1],tone)
        for sign in (-1,1):
            tail = ((-.3,0.,.04*sign),(-.52,.04,.16*sign),(-.46,-.03,0.),(-.3,0.,0.))
            fin = ((.04,sign*.09,-.01),(-.1,sign*.165,-.105),(-.09,sign*.075,.02))
            for points,mat in ((tail,tone),(fin,'Loisto')):
                g.face([tuple(size*u for u in p) for p in points],mat)
            g.lump(.218*size,sign*.085*size,.029*size,.027*size,.015*size,.026*size,'Laivasto',n=5,bands=2)

    f, wind = paikka('Kauppatori • valokalat',0.,0.), Random(2013)
    for side,posts in ((1,(-13.,-7.,-1.95)),(-1,(4.8,11.95,18.4))):
        for s in posts:
            f.tube((s,-12.04,0.),(s,-12.04,3.24),.038,'Rauta',.022,n=6)
            f.lump(s,-12.04,3.24,.057,.057,.084,'Pronssi kirkas',n=6)
        for a,b in zip(posts,posts[1:]):
            wire = festoon(f,(a,-12.04,3.18),(b,-12.04,3.18),5,sag=.35,cord='Rauta',radius=.017)
            for i,(s,t,h) in enumerate(wire):
                drop = .34+.28*(i%2)+wind.uniform(-.1,.1)
                f.lump(s,t,h,.039,.039,.045,'Loisto',n=5,bands=2)
                f.tube((s,t,h),(s,t,h-drop),.013,'Rauta',n=4)
                g = f.child(s,t,h-drop,(180. if side < 0 else 0.)+wind.uniform(-18.,18.))
                lantern(g,wind.uniform(.82,1.22),colours[(i+int(b))%3+1][0])
                if i == 2:
                    g.light('Valokalat',(0.,0.,-.27),26.,.4,'ffd698')


def torin_kalusteet(rng):
    """Lamps, benches, birches, barrels, flags, bicycles and the people of the square."""
    for s,t,w in ((-2.2,-8.6,34.),(4.4,-9.4,26.),(-2.2,-2.6,0.),(4.6,2.2,30.),(12.35,-3.9,34.),(18.2,-3.,22.),(12.35,2.,26.),(-2.4,5.6,26.),(11.6,-10.6,26.),(-13.,-9.4,26.),(-13.4,2.4,22.)):
        x, d = varaa(*tori(s,t),.3)
        lyhtypylvas(Frame('Tori • lyhdyt',x,d,0.,ruutu),2.1,w,2)
    for s,t,h in ((-14.6,-9.6,3.1),(-17.4,-7.,3.4),(-15.4,-3.4,2.9),(-20.6,-9.8,3.3),(-22.8,-5.4,3.2),(-18.8,.4,3.),(-14.8,3.8,2.8),(-23.6,1.8,3.3),(-26.,-8.6,3.4),(18.6,-10.8,3.1),(19.2,8.2,2.9),(-2.3,8.6,2.7)):
        x, d = varaa(*tori(s,t),.5)
        koivu(Frame('Tori • rungot',x,d),h*rng.uniform(.95,1.05),h*.36,rng,13,close=True)
        sorvi(Frame('Tori • rungot',x,d),[(0.,.55),(.1,.5)],'Ranta',12)
    for s,t,turn in ((-1.6,-5.4,90.),(-1.6,.6,90.),(4.4,-5.8,-90.),(-6.6,8.6,180.),(-3.6,9.6,180.),(-9.6,8.4,180.),(2.8,10.2,180.)):
        x, d = varaa(*tori(s,t),.6)
        penkki(Frame('Tori • penkit',x,d,0.,ruutu+turn))
    for s,t in ((-1.7,-11.4),(3.9,-11.8),(-1.7,-7.),(4.5,-7.6),(-1.4,3.4),(4.6,-1.6)):
        x, d = varaa(*tori(s,t),.5)
        g = Frame('Tori • kukkaruukut',x,d,0.,ruutu)
        sorvi(g,[(0.,.3),(.34,.42),(.4,.42)],'Kivi',10)
        for i in range(12):
            a, r = 2.4*i, .1*sqrt(i)
            g.lump(r*cos(a),r*sin(a),.46+.05*(1.-r/.34),.11,.11,.1,rng.choice(('Oranssi','Keltainen','Valkoinen','Oranssi vaalea','Punainen')),rng,n=5,bands=2)
    # tar barrels and fish crates by the ship
    g = paikka('Tynnyrit',3.3,10.9)
    varaa(*tori(3.3,10.9),.9)
    for x,d in ((-.5,.2),(-.2,-.05),(.1,.2),(.4,-.1),(-.35,.5),(0.,.52)):
        tynnyri(g,x,d,0.,.16,.42)
    tynnyri(g,-.04,.18,.42,.16,.42)
    for x,z in ((.95,.12),(1.3,.12),(1.12,.36)):
        g.box(x,.1,z,.32,.42,.22,'Puu')
    for t,o in ((-11.4,0.),(-9.9,5.),(-8.4,-4.)):
        siniristi(paikka('Liput',17.3,t),4.2,1.3,o)
        varaa(*tori(17.3,t),.3)
    for i in range(9):                          # parked bicycles by the hall, others under way
        pyora(paikka('Pyörät',-12.4,-7.6+.5*i,0.,rng.uniform(-6.,6.)),rng,False)
    for s,t,turn in ((-8.4,-12.5,0.),(1.2,-12.6,180.),(8.4,-12.5,0.),(13.2,-12.6,180.),(-15.2,-12.6,180.),(19.6,-12.5,0.),(1.8,-22.,84.),(0.2,-34.,96.),(2.4,-48.,86.)):
        pyora(paikka('Pyörät',s,t,0.,turn),rng)
    spots = []
    for _ in range(900):
        if len(spots) >= 92:
            break
        s, t = rng.uniform(-13.,18.),rng.uniform(-11.8,11.)
        x, d = tori(s,t)
        near = abs(x-poliisi[0]) < 1.5 and d < poliisi[1]
        if not vapaa(x,d,.34) or near and rng.random() < .75:
            continue
        varaa(x,d,.42)
        spots.append((x,d,0.,rng.choice((1,1,2,2,3))))
    x, d = poliisi
    for a,r,n in ((-2.5,2.5,2),(-.7,2.6,1),(-1.35,3.4,2)):        # posing with the policeman
        spots.append((x+r*cos(a),d+r*sin(a),0.,n))
    vaki('Tori • väki',spots,rng)


def liikenne(rng):
    """Cars and a bus on Rantakatu. They keep to the right."""
    f = Frame('Rantakatu • liikenne')
    for s,side,kind in ((-31.,1,'auto'),(-25.,-1,'auto'),(-19.,1,'bussi'),(-13.4,-1,'auto'),(-9.6,1,'auto'),(-6.4,-1,'paku'),(7.4,1,'auto'),(10.8,-1,'auto'),(15.6,1,'paku'),(17.8,-1,'bussi'),(24.6,1,'auto'),(27.,-1,'auto')):
        g = f.child(*tori(s,-14.95-side*.98),-.03,ruutu+(0. if side > 0 else 180.))
        if kind == 'bussi':
            bussi(g,4.2,'Oranssi' if side > 0 else 'Sininen')
        else:
            auto(g,1.75 if kind == 'auto' else 2.1,rng.choice(('Valkoinen','Teräs','Punainen','Sininen','Laivasto','Musta','Vaaleansininen','Keltainen')),kind == 'paku')
    for i in range(7):                          # parked by the storehouses west of the hall
        auto(paikka('Rantakatu • liikenne',-15.4-1.35*i,6.2,0.,90.+rng.uniform(-3.,3.)),1.7,rng.choice(('Valkoinen','Teräs','Punainen','Sininen','Laivasto','Musta')))


# --- The town in the foreground ------------------------------------------------------------------

def piippu(f, x, d, z, h, w=.42):
    f.box(x,d,z+h*.5,w,.8*w,h,'Tiili')
    f.box(x,d,z+h+.03,w+.1,.8*w+.1,.07,'Graniitti tumma')


def ikkunarivi(g, m, z, h, rng, takt, *, w=.44, karmi='Valkoinen', kork=.62, warm=False):
    """One storey of windows along a front, each on a sill."""
    n = max(1,round((m-.5)/takt))
    for i in range(n):
        x = (i-(n-1)*.5)*(m-.5)/n
        ikkuna(g,x,z+.53*h,w,kork*h,rng,karmi,warm=warm)
        g.box(x,-.04,z+.53*h-.5*kork*h-.07,w+.18,.08,.05,'Kivi')


def liikerivi(g, m, h, rng):
    """Shop windows with lit interiors below striped awnings."""
    n = max(2,round(m/1.7))
    for i in range(n):
        x, w = (i-(n-1)*.5)*m/n, m/n-.34
        pinta(g,x,-.02,.47*h,w+.1,.8*h,'Rauta')
        pinta(g,x,-.036,.45*h,w,.7*h,rng.choice(('Ikkuna 3','Ikkuna 4','Ikkuna 5','Ikkuna 2')))
        kangas = rng.choice(('Oranssi','Purje','Punamulta','Lauta vihreä','Laivasto'))
        g.face([(x-w*.5,-.62,.74*h),(x+w*.5,-.62,.74*h),(x+w*.5,-.03,.92*h),(x-w*.5,-.03,.92*h)],kangas)
        g.face([(x-w*.5,-.62,.66*h),(x+w*.5,-.62,.66*h),(x+w*.5,-.62,.74*h),(x-w*.5,-.62,.74*h)],'Valkoinen')


def talo(f, w, l, n, vari, pelti, rng, *, h=1.12, r=None, muoto='auma', takt=1.02, liike=False, lauta=False):
    """A town house of n storeys: plastered or boarded walls, a cornice and a standing-seam roof or a flat one to live on."""
    top = .24+n*h
    f.box(0.,0.,.12,w+.08,l+.08,.24,'Graniitti')
    for k,(g,m,seen) in enumerate(sivut(f,w,l)):
        g.face([(-m*.5,0.,.2),(m*.5,0.,.2),(m*.5,0.,top),(-m*.5,0.,top)],vari)
        if not seen:
            continue
        if lauta:
            lautaseina(g,m,top,vari,.3,.24)
            for s in (-1,1):
                g.box(s*(m*.5-.04),-.02,.5*top+.12,.13,.06,top-.24,'Valkoinen')
        for j in range(n):
            if j == 0 and liike:
                liikerivi(g,m,h+.2,rng)
            else:
                ikkunarivi(g,m,.24+j*h,h,rng,takt,w=.46 if not lauta else .4)
            if j and not lauta:
                g.box(0.,-.03,.24+j*h+.02,m+.06,.07,.06,'Rappaus valkoinen')
        g.box(0.,-.07,top-.05,m+.14,.16,.14,'Rappaus valkoinen')
        if k%2 == 0 and not liike:
            g.box(.18*m,-.05,.72,.62,.08,1.02,'Valkoinen')
            g.box(.18*m,-.08,.68,.48,.06,.9,'Tammi')
    if muoto == 'tasa':
        f.face([(-w*.5,-l*.5,top+.05),(w*.5,-l*.5,top+.05),(w*.5,l*.5,top+.05),(-w*.5,l*.5,top+.05)],'Huopa harmaa')
        for i,j,p,q in ((0,-1,w+.1,.12),(0,1,w+.1,.12),(-1,0,.12,l-.2),(1,0,.12,l-.2)):
            f.box(i*w*.5,j*l*.5,top+.17,p,q,.36,vari)
            f.box(i*w*.5,j*l*.5,top+.37,p+.06,q+.06*(j != 0),.05,'Pelti harmaa')
        f.box(.2*w,.12*l,top+.5,1.5,1.2,.95,'Rappaus harmaa')
        f.box(.2*w,.12*l,top+1.,1.64,1.34,.07,'Pelti harmaa')
        f.box(-.26*w,-.02*l,top+.12,.36*w,.6*l,.08,'Puu')
        poyta(f.child(-.34*w,-.12*l,top+.16),rng,varjossa=rng.choice(('Purje','Oranssi','Punamulta vaalea')))
        poyta(f.child(-.18*w,.1*l,top+.16),rng)
        for i in range(3):
            kukkia(f.child(-.4*w+.16*w*i,-.34*l,top+.05),.9,.34,rng,.14)
        for i in range(2):
            f.box((.05+.3*i)*w,-.28*l,top+.18,.8,.6,.26,'Teräs')
        ihminen(f.child(-.24*w,-.2*l,top+.16),rng)
        return top+.4
    r = r or .3*min(w,l)
    if muoto == 'auma':
        katto(f,w+.4,l+.4,top,r,pelti)
    else:
        katto(f,w+.4,l+.4,top,r,pelti,'harja',vari)
    piippu(f,-.24*w,.12*l,top+.5*r,.85*r)
    if w > 5.5:
        piippu(f,.27*w,-.05*l,top+.55*r,.8*r)
    # a roof ladder, and a dormer with its own small gable on the long slope
    b = .5*l+.2
    for x in (-.24*w-.42,-.24*w-.2):
        f.tube((x,-.8*b,top+.2*r+.06),(x,-.1*b,top+.9*r+.06),.014,'Teräs',n=4)
    for i in range(9):
        t = .22+.08*i
        f.tube((-.24*w-.42,-(1.-t)*b,top+t*r+.06),(-.24*w-.2,-(1.-t)*b,top+t*r+.06),.012,'Teräs',n=3)
    if n > 1 and rng.random() < .6:
        for x in ((.05*w,) if w < 6. else (-.02*w,.17*w)):
            y, z = -.62*b, top+.38*r
            f.box(x,y+.42,z+.195,.78,1.,.73,vari)
            ikkuna(f.child(x,y-.08,0.),0.,z+.24,.44,.46,rng)
            for s in (-1,1):
                f.face([(x+s*.48,y-.18,z+.54),(x+s*.48,y+1.,z+.54),(x,y+1.,z+.92),(x,y-.18,z+.92)][::s],pelti)
            f.face([(x-.4,y-.08,z+.56),(x+.4,y-.08,z+.56),(x,y-.08,z+.88)],vari)
    return top+r


seinat = ('Rappaus valkoinen','Rappaus kerma','Rappaus okra','Rappaus kerma','Rappaus harmaa','Rappaus vihreä','Rappaus roosa')
pellit = ('Pelti punainen','Pelti harmaa','Pelti vihreä','Pelti punainen','Pelti musta','Pelti ruskea')


def kaupunki(rng):
    """The blocks between the square and the viewer: low by Rantakatu, higher further back, trees in the yards."""
    f = 'Talot'
    tones = rng.sample(seinat,len(seinat))
    k = 0
    # s, t, turn, width, depth, storeys, kind, shops
    rows = [(-7.1,-28.1,0.,7.,4.6,2,'auma',0),(-14.4,-28.2,0.,6.6,4.6,2,'harja',0),(-21.8,-28.1,0.,7.2,4.8,2,'auma',0),(-29.6,-28.2,0.,7.4,4.6,2,'auma',0),(-37.,-28.2,0.,7.,4.6,2,'harja',0),
            (8.8,-28.1,0.,6.8,4.6,2,'auma',1),(16.,-28.2,0.,6.8,4.7,2,'tasa',0),(23.6,-28.1,0.,7.4,4.6,2,'auma',0),(31.4,-28.2,0.,7.4,4.6,3,'auma',0),
            (-5.9,-34.4,-90.,6.8,4.4,2,'auma',1),(7.6,-34.4,90.,6.8,4.4,3,'auma',1),
            (-7.3,-40.,0.,7.4,4.4,3,'auma',1),(-15.,-40.,0.,7.2,4.4,2,'harja',0),(-22.8,-40.,0.,7.6,4.4,3,'tasa',0),(-30.8,-40.,0.,7.4,4.4,3,'auma',0),
            (9.1,-40.,0.,7.4,4.4,3,'auma',1),(17.,-40.,0.,7.4,4.4,3,'auma',0),(25.,-40.,0.,7.6,4.4,3,'auma',0),(33.,-40.,0.,7.4,4.4,3,'auma',0),
            (-7.3,-48.,0.,7.4,5.,3,'auma',0),(-15.4,-48.,0.,7.8,5.,3,'auma',0),(-23.8,-48.,0.,7.8,5.,3,'auma',0),(-32.3,-48.,0.,8.,5.,3,'auma',0),
            (9.1,-48.,0.,7.4,5.,3,'tasa',0),(17.4,-48.,0.,8.,5.,3,'auma',0),(25.8,-48.,0.,8.,5.,3,'auma',0),(34.4,-48.,0.,8.,5.,3,'auma',0),
            (-6.1,-55.,-90.,7.6,4.8,3,'auma',1),(7.9,-55.,90.,7.6,4.8,3,'auma',1),
            (-7.6,-60.4,0.,8.,4.6,3,'auma',1),(-16.2,-60.4,0.,8.2,4.6,3,'auma',0),(-25.,-60.4,0.,8.4,4.6,3,'auma',0),(9.4,-60.4,0.,8.,4.6,3,'auma',1),(18.,-60.4,0.,8.2,4.6,3,'auma',0),(27.,-60.4,0.,8.4,4.6,3,'auma',0),(36.,-60.4,0.,8.4,4.6,3,'auma',0),
            (9.4,-69.,0.,8.,5.,3,'auma',0),(18.,-69.,0.,8.2,5.,3,'auma',0),(27.,-69.,0.,8.4,5.,3,'auma',0),(36.,-69.,0.,8.4,5.,3,'auma',0),(-7.6,-69.,0.,8.,5.,3,'auma',0)]
    for s,t,turn,w,l,n,muoto,liike in rows:
        x, d = tori(s,t)
        if abs(x)*lens.scale(d) > 29. or lens.see(x,d,4.)[1] > 1.03:
            continue
        lauta = muoto == 'harja'
        vari = rng.choice(('Lauta keltainen','Punamulta','Lauta kerma','Lauta sininen')) if lauta else tones[k%len(tones)]
        talo(paikka('%s %d'%(f,k%6),s,t,0.,turn+rng.uniform(-.4,.4)),w,l,n,vari,pellit[(5*k+k//6)%len(pellit)],rng,muoto=muoto,liike=bool(liike),lauta=lauta,h=1.12 if n < 3 else 1.16)
        k += 1
    # yards and the strip of park in front of the first row
    for s,t,h in ((-11.4,-34.6,3.),(-16.6,-34.,3.3),(-20.4,-35.4,2.9),(-25.6,-34.2,3.2),(-31.,-34.8,3.1),(12.6,-34.6,3.1),(18.2,-34.2,3.3),(22.6,-35.,2.9),(28.4,-34.4,3.2),
                  (-12.,-54.4,3.4),(-18.4,-54.6,3.2),(-24.,-54.2,3.4),(13.4,-54.4,3.3),(20.2,-54.6,3.4),(27.6,-54.4,3.2)):
        koivu(paikka('Pihat • rungot',s,t),h,h*.4,rng,11,'Crown clusters • Pihat')
    for s,t in ((-13.4,-33.8),(-22.8,-34.),(15.6,-34.2),(25.4,-34.),(-28.4,-35.)):
        auto(paikka('Pihat • autot',s,t,.0,rng.choice((0.,90.,180.))),1.7,rng.choice(('Valkoinen','Teräs','Punainen','Sininen','Musta')))
    for s0,s1 in ((-37.,-4.4),(6.2,37.)):
        g = paikka('Continuous park',.5*(s0+s1),-22.)
        taso(g,0.,0.,.05,s1-s0,4.6,'Nurmi')
        e = paikka('Reunakivet',.5*(s0+s1),-22.)
        for j in (-1,1):
            e.box(0.,j*2.36,.04,s1-s0+.1,.12,.12,'Graniitti')
        for i in (-1,1):
            e.box(i*.5*(s1-s0),0.,.04,.12,4.8,.12,'Graniitti')
    for s,t,h in ((-7.,-22.4,2.5),(-11.6,-21.6,2.8),(-17.,-22.6,2.6),(-22.4,-21.6,2.9),(-28.,-22.4,2.7),(-33.6,-21.8,2.8),(9.,-22.4,2.6),(14.6,-21.6,2.7),(20.4,-22.4,2.9),(26.4,-21.8,2.7),(32.,-22.4,2.8)):
        koivu(paikka('Rantakatu • rungot',s,t,.05),h,h*.38,rng,11,'Crown clusters • Rantakatu',True)


def kavelykatu(rng):
    """Kauppurienkatu: lamps, small trees in tubs, café tables and people on their way to the square."""
    for i in range(9):
        for s in (-2.3,4.1):
            t = -19.4-6.4*i
            if i%2 == (s > 0):
                lyhtypylvas(paikka('Katu • lyhdyt',s,t),2.,30. if i < 6 else 0.,2)
            else:
                g = paikka('Katu • rungot',s,t)
                sorvi(g,[(0.,.42),(.4,.5),(.46,.5)],'Kivi',10)
                koivu(g.child(0.,0.,.4),2.,.62,rng,8,'Crown clusters • Katu',True)
    for t,s in ((-24.6,-2.2),(-31.6,-2.3),(-37.2,-2.3),(-29.,4.),(-34.8,4.),(-51.,-2.3),(-56.,4.)):
        poyta(paikka('Katu • kahvilat',s,t),rng,varjossa=rng.choice(('Oranssi','Purje','Punamulta vaalea')))
    spots = []
    for _ in range(46):
        t = rng.uniform(-62.,-18.)
        spots.append((*tori(rng.uniform(-1.4,3.2),t),.03,rng.choice((1,1,2,2,3))))
    for i in range(16):
        spots.append((*tori(rng.uniform(-30.,30.),rng.choice((-17.8,-18.2))),0.,rng.choice((1,2,2))))
    vaki('Katu • väki',spots,rng)


def hotelli(rng):
    """The hotel on the right-hand side of the square, a pale block of the seventies with ribbon windows."""
    f = paikka('Hotelli',23.2,-1.6)
    w, l, n, h = 7.4, 15.4, 4, 1.02
    f.box(0.,0.,.14,w+.1,l+.1,.28,'Graniitti')
    top = .3+n*h
    for g,m,seen in sivut(f,w,l):
        g.face([(-m*.5,0.,.2),(m*.5,0.,.2),(m*.5,0.,top),(-m*.5,0.,top)],'Rappaus valkoinen')
        if not seen:
            continue
        k = round(m/.62)
        for j in range(n):
            z = .3+j*h
            pinta(g,0.,-.015,z+.55*h,m-.3,.56*h,'Rauta')
            for i in range(k):
                x = (i-(k-1)*.5)*(m-.3)/k
                pinta(g,x,-.03,z+.55*h,(m-.3)/k-.05,.5*h,lasi(rng,j == 0))
            g.box(0.,-.07,z+.12,m+.04,.14,.14,'Betoni valkoinen')
        g.box(0.,-.45,1.24,m*.8,.9,.1,'Betoni valkoinen')
        g.box(0.,-.06,top,m+.12,.12,.3,'Betoni valkoinen')
        teksti(g,.2*m if m > 10. else 0.,-.16,top+.12,'HOTELLI',.62,.04,'Lamppu')
    f.face([(-w*.5,-l*.5,top+.04),(w*.5,-l*.5,top+.04),(w*.5,l*.5,top+.04),(-w*.5,l*.5,top+.04)],'Huopa harmaa')
    f.box(.6,1.4,top+.42,3.2,5.,.8,'Rappaus harmaa')
    f.box(.6,1.4,top+.85,3.4,5.2,.07,'Pelti harmaa')
    for d in (-5.4,-3.2,-1.):
        poyta(f.child(-1.9,d,top+.05),rng,varjossa='Purje')
    for d in (5.4,6.4):
        f.box(-1.,d,top+.25,1.1,.7,.4,'Teräs')
    g = paikka('Hotelli',19.3,-6.4)
    g.light('Hotelli',(-.9,0.,1.),12.,.25,'ffd9a4',(1.4,0.,.8))


def lansipuoli(rng):
    """West of the hall: a wooden restaurant between the birches and lawns towards the water."""
    for s0,s1,t0,t1 in ((-25.4,-13.4,-11.2,-5.8),(-26.,-16.6,-1.6,2.6)):
        taso(paikka('Continuous park',.5*(s0+s1),.5*(t0+t1)),0.,0.,.05,s1-s0,t1-t0,'Nurmi')
    f = paikka('Ravintola',-20.2,-3.4)
    varaa(*tori(-20.2,-3.4),3.)
    talo(f,6.2,3.6,2,'Lauta keltainen','Pelti punainen',rng,h=1.05,muoto='harja',lauta=True,takt=.95)
    terassi(paikka('Ravintola',-15.6,-4.4,0.,-90.),3.,1.6,rng,'Oranssi',3)
    paikka('Ravintola',-15.6,-5.6).light('Ravintola',(-1.2,0.,1.4),12.,.25,'ffc98a',(-3.,1.,1.))


# --- The islands --------------------------------------------------------------------------------

def saari(name, kivi='Ranta', nurmi='Nurmi', renkaat=7):
    """The stony shore of an island and the turf inside it, draped over maa()."""
    line, h, w = saaret[name]
    n = len(line)
    mx, md = sum(p[0] for p in line)/n, sum(p[1] for p in line)/n
    inward = []
    for i in range(n):
        (a,b),(p,q) = line[i-1], line[(i+1)%n]
        k = hypot(p-a,q-b)
        inward.append((-(q-b)/k,(p-a)/k))

    def ranta(i, j):
        (x,d),(u,v) = line[i%n], inward[i%n]
        o = -.55+(w+.65)*j/6
        x, d = x+o*u, d+o*v
        return xyz(x,d,maa(x,d))

    def sisus(i, j):
        (x,d),(u,v) = line[i%n], inward[i%n]
        x, d = x+w*u, d+w*v
        k = 1.-.996*j/renkaat
        x, d = mx+(x-mx)*k, md+(d-md)*k
        return xyz(x,d,maa(x,d)+(.015 if j else -.02))
    grid_mesh('Shore',n,6,ranta,kivi)
    grid_mesh('Continuous park',n,renkaat,sisus,nurmi)


def silta(name, a, b, za, zb, kaari, w, mat='Valkoinen', pilarit=3, valot=0):
    """A slender footbridge between two (x, d) points."""
    n = 14
    points = [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,za+(zb-za)*i/n+kaari*4.*(i/n)*(1.-i/n)) for i in range(n+1)]
    f = Frame(name)
    m = hypot(b[0]-a[0],b[1]-a[1])
    u, v = -(b[1]-a[1])/m*w*.5, (b[0]-a[0])/m*w*.5
    for (x,d,z),(p,q,r) in zip(points,points[1:]):
        f.face([(x+u,d+v,z),(x-u,d-v,z),(p-u,q-v,r),(p+u,q+v,r)],'Puu harmaa')
        for s in (-1,1):
            e = [(x+s*u,d+s*v,z-.16),(p+s*u,q+s*v,r-.16),(p+s*u,q+s*v,r+.02),(x+s*u,d+s*v,z+.02)]
            f.face(e,mat)
            f.face(e[::-1],mat)
            f.tube((x+s*u,d+s*v,z+.42),(p+s*u,q+s*v,r+.42),.022,mat,n=4)
            f.tube((x+s*u,d+s*v,z),(x+s*u,d+s*v,z+.42),.018,mat,n=4)
    for i in range(1,pilarit+1):
        x, d, z = points[round(n*i/(pilarit+1))]
        for s in (-.7,.7):
            f.tube((x+s*u,d+s*v,z-1.9),(x+s*u,d+s*v,z-.1),.06,'Betoni',n=6)
    for i in range(valot):
        x, d, z = points[round(n*(i+.5)/valot)]
        lyhtypylvas(f.child(x+u,d+v,z),1.1,3.4 if i%2 == 0 else 0.)


def lamelli(g, x, z, w, h, vali, mat, d=0., syva=.09):
    """Vertical fins in front of a wall."""
    n = round(w/vali)
    for i in range(n+1):
        g.box(x-w*.5+w*i/n,d-syva*.5,z+h*.5,.07,syva,h,mat)


teatteri_xd = u_x(5.1,33.2), 33.2
kirjasto_xd = u_x(11.6,37.6), 37.6


def teatteri(rng):
    """The city theatre: white concrete steps up from a glazed foyer by the water to the fly tower."""
    x, d = teatteri_xd
    f = Frame('Kaupunginteatteri',x,d,maa(x,d)-.05,8.)
    f.box(0.,-.5,.12,8.4,6.4,.34,'Betoni')
    f.box(0.,-3.2,.04,6.4,1.,.3,'Betoni')
    f.box(-.2,-1.9,.95,7.2,1.9,1.4,'Lämpiö')
    f.box(-.2,-1.95,1.74,8.,2.7,.24,'Betoni valkoinen')
    for i in range(11):
        f.box(-3.9+.74*i,-3.08,.95,.13,.16,1.4,'Betoni valkoinen')
    for k in (.72,1.2):
        f.box(-.2,-2.88,k,7.2,.04,.05,'Valkoinen')
    for x0,d0,w,l,h in ((-1.,.3,5.2,3.4,3.),(-1.4,.9,3.,2.6,4.5),(2.9,.2,2.4,3.6,2.1),(-3.7,.4,1.2,2.6,2.)):
        f.box(x0,d0,.5*h+.1,w,l,h,'Betoni valkoinen')
        f.box(x0,d0,h+.12,w+.08,l+.08,.08,'Pelti harmaa')
        lamelli(f,x0,.5 if h < 2.6 else 1.9 if h < 4. else 3.12,w-.1,h-(.5 if h < 2.6 else 1.95 if h < 4. else 3.2),.24,'Betoni valkoinen',d0-.5*l)
        vasen = f.child(x0-.5*w,d0,0.,-90.)
        lamelli(vasen,0.,.4,l-.1,h-.45,.3,'Betoni valkoinen')
    for i,(tone,u) in enumerate((('Oranssi',2.2),('Sininen',2.9),('Punainen',3.6))):
        f.box(u,-1.66,1.35,.44,.05,.8,tone)
    pinta(f,2.9,-1.63,1.72,1.9,.3,'Ikkuna 3')
    for i in range(4):                          # steps down to the water
        f.box(-.2,-3.9-.26*i,.1-.12*i,5.4-.2*i,.3,.12,'Betoni')
    f.light('Teatteri',(-2.6,-6.2,.9),20.,.4,'ffe0b4',(-1.4,-1.2,2.4))
    f.light('Teatteri',(2.8,-6.,.9),14.,.4,'ffe0b4',(2.,-1.2,1.6))
    f.light('Teatteri',(-1.4,-3.2,3.),12.,.4,'fff0d8',(-1.4,0.,3.9))


def kirjasto(rng):
    """The library: a white frame of columns and beams before the glass, a field of glass pyramids on the roof."""
    x, d = kirjasto_xd
    f = Frame('Kirjasto',x,d,maa(x,d)-.05,12.)
    w, l, n, h = 6.6, 4.2, 2, 1.12
    f.box(0.,0.,.12,w+1.2,l+1.2,.34,'Betoni')
    f.box(0.,0.,.3+n*h*.5,w-.4,l-.4,n*h,'Lämpiö')
    for g,m,seen in sivut(f,w,l):
        if not seen:
            continue
        k = round(m/.82)
        for i in range(k+1):
            g.box(-m*.5+m*i/k,.0,.3+n*h*.5,.14,.16,n*h,'Betoni valkoinen')
        for j in range(1,n+1):
            g.box(0.,-.02,.3+j*h,m+.24,.3,.2,'Betoni valkoinen')
        for i in range(2*k):
            g.box(-m*.5+m*(i+.5)/(2*k),.16,.3+n*h*.5,.03,.03,n*h,'Valkoinen')
    top = .3+n*h+.1
    f.box(0.,0.,top,w+.3,l+.3,.16,'Betoni valkoinen')
    for i in range(5):
        for j in range(2):
            pyramidi(f,(i-2)*1.2,-.75+1.5*j,top+.08,.98,1.05,.62,'Kattolasi')
    f.box(2.2,1.,top+.45,1.6,1.6,.9,'Betoni valkoinen')
    f.box(-2.7,-2.5,.75,1.5,.9,1.1,'Betoni valkoinen')
    f.light('Kirjasto',(.4,-5.2,.8),18.,.4,'ffe0b4',(.2,-1.6,1.6))


def linna(rng):
    """The castle island: grey ruins on a mound and the little wooden observatory that was built on top of them."""
    x, d = kummut[0][:2]
    z = maa(x,d)
    f = Frame('Oulun linna',x,d,z-.1,6.)
    muuri = ((-1.7,-1.3,1.7,-1.35),(1.7,-1.35,1.9,1.1),(-1.7,-1.3,-1.9,1.))
    for a,b,p,q in muuri:                       # what is left of the walls, uneven at the top
        n = 7
        for i in range(n):
            g = f.child(a+(p-a)*(i+.5)/n,b+(q-b)*(i+.5)/n,-.7,degrees(atan2(q-b,p-a)))
            h = 1.15+rng.uniform(-.1,.42)
            g.box(0.,0.,h*.5,hypot(p-a,q-b)/n,rng.uniform(.34,.48),h,'Muurikivi')
    for k in range(5):
        pinta(f,-1.35+.68*k,-1.58,.1,.16,.26,'Rauta')
    f.box(0.,0.,.2,2.9,2.1,.9,'Muurikivi')
    f.box(0.,0.,.68,3.05,2.25,.1,'Kivi')
    # the observatory: two pale storeys of boards, a hipped roof and a square lantern
    g = f.child(0.,0.,.7)
    for c,_,seen in sivut(g,2.,1.6):
        m = 2. if abs(_-2.) < .01 else 1.6
        c.face([(-m*.5,0.,0.),(m*.5,0.,0.),(m*.5,0.,1.5),(-m*.5,0.,1.5)],'Lauta kerma')
        if seen:
            for s in (-1,1):
                c.box(s*m*.5,-.01,.75,.1,.06,1.5,'Valkoinen')
            for j in (0,1):
                for i in range(3 if m > 1.8 else 2):
                    ikkuna(c,(i-(1. if m > 1.8 else .5))*.6,.4+.72*j,.3,.42,rng,warm=True)
            c.box(0.,-.02,.76,m,.05,.07,'Valkoinen')
    katto(g,2.4,2.,1.5,.55,'Pelti vihreä',vali=.3)
    g.box(0.,0.,2.2,.9,.9,.8,'Lauta kerma')
    for c,m,seen in sivut(g,.9,.9):
        if seen:
            for s in (-.2,.2):
                ikkuna(c,s,2.25,.24,.4,rng,warm=True)
    g.box(0.,0.,2.62,1.06,1.06,.07,'Valkoinen')
    pyramidi(g,0.,0.,2.65,1.06,1.06,.55,'Pelti vihreä')
    siniristi(g.child(0.,0.,3.1),1.1,.6)
    line = saaret['Linnansaari'][0]
    for i in range(13):
        a = .3+.47*i
        px, pd = x+rng.uniform(2.9,3.7)*cos(a), d+rng.uniform(2.6,3.4)*sin(a)
        if rannasta(line,px,pd) > .5 and not (abs(px-x) < 2. and pd < d):
            h = rng.uniform(1.7,2.4)
            (manty if i%3 == 0 else koivu)(Frame('Linnansaari • rungot',px,pd,maa(px,pd)),h,h*.4,rng,6,'Crown clusters • Linnansaari')
    f.light('Oulun linna',(-1.6,-3.2,-.5),18.,.3,'ffd49a',(-.4,-1.2,.9))
    f.light('Oulun linna',(1.8,-3.,-.4),18.,.3,'ffd49a',(.6,-1.,1.4))


def puutalo(f, w, l, n, vari, pelti, rng, h=.66):
    """A small wooden house with white corners, a gable at each end and a glazed veranda."""
    top, r = .12+n*h, .34*l+.12
    f.box(0.,0.,.03,w+.04,l+.04,.2,'Graniitti')
    for k,(g,m,seen) in enumerate(sivut(f,w,l)):
        paaty = k%2 == 1
        g.face([(-m*.5,0.,.1),(m*.5,0.,.1),(m*.5,0.,top),(-m*.5,0.,top)],vari)
        if paaty:
            g.face([(-m*.5,0.,top),(m*.5,0.,top),(0.,0.,top+r-.03)],vari)
        if not seen:
            continue
        for s in (-1,1):
            g.box(s*m*.5,-.005,.5*top+.05,.08,.05,top-.1,'Valkoinen')
        bays = max(2,round(m/.62))
        for j in range(n):
            for i in range(bays):
                ikkuna(g,(i-(bays-1)*.5)*(m-.24)/bays,.14+(j+.54)*h,.24,.36,rng)
        if paaty:
            ikkuna(g,0.,top+.32*r,.24,.28,rng)
    katto(f,w+.24,l+.28,top-.02,r,pelti,'harja',None,.34)
    piippu(f,rng.uniform(-.2,.2)*w,.06,top+.55*r,.62*r+.1,.2)
    if rng.random() < .55:
        x = rng.choice((-.22,.22))*w
        f.box(x,-l*.5-.24,.34,.66,.5,.6,'Lauta valkoinen')
        pinta(f,x,-l*.5-.5,.4,.52,.3,lasi(rng,True))
        f.face([(x-.4,-l*.5-.56,.62),(x+.4,-l*.5-.56,.62),(x+.4,-l*.5,.84),(x-.4,-l*.5,.84)],pelti)


def pikisaari(rng):
    """The old seamen's island: wooden houses among birches, boat sheds and jetties along its shore."""
    line = saaret['Pikisaari'][0]
    paikat = []
    # three rows of houses, each a little higher than the one before it: u, d, turn, width, storeys
    for i,(u,d,turn,w,k) in enumerate(((-8.7,50.6,20.,2.3,1),(-6.6,48.9,10.,2.6,2),(-4.3,48.3,14.,2.4,1),(-2.1,48.2,9.,2.6,2),(.2,48.8,16.,2.3,1),(2.4,50.2,20.,2.5,2),(4.3,52.8,-74.,2.2,1),
                                       (-7.6,54.2,-72.,2.4,2),(-5.4,53.2,12.,2.5,1),(-3.2,52.9,15.,2.3,2),(-1.,52.9,-78.,2.5,2),(1.3,53.8,12.,2.4,1),(3.2,56.2,14.,2.5,2),
                                       (-6.4,57.6,12.,2.5,2),(-4.2,57.3,-76.,2.3,1),(-2.,57.1,10.,2.6,2),(.3,57.4,14.,2.4,2),(1.7,59.6,12.,2.4,1),(-3.,60.2,12.,2.5,2))):
        x = u_x(u,d)
        vari = ('Lauta sininen','Lauta keltainen','Punamulta','Lauta valkoinen','Lauta vihreä','Lauta kerma','Punamulta','Lauta harmaa','Lauta valkoinen','Lauta keltainen','Lauta roosa')[i%11]
        pelti = ('Pelti punainen','Pelti musta','Pelti harmaa','Pelti punainen','Huopa','Pelti ruskea','Pelti vihreä')[i%7]
        puutalo(Frame('Pikisaari %d'%(i%3),x,d,maa(x,d)-.06,turn+rng.uniform(-3.,3.)),w,rng.uniform(1.45,1.75),k,vari,pelti,rng)
        paikat.append((x,d))
    k = 0
    a, b, c, e = _rajat['Pikisaari']
    for _ in range(1500):
        if k >= 27:
            break
        x, d = rng.uniform(a,b), rng.uniform(c,e)
        if rannasta(line,x,d) < .8 or any(hypot(x-p,d-q) < 1.75 or abs(x-p) < 1. and p != x and 0. < q-d < 4. and d < 48. for p,q in paikat):
            continue
        h = rng.uniform(1.7,2.5)
        koivu(Frame('Pikisaari • rungot',x,d,maa(x,d)),h,h*.38,rng,7,'Crown clusters • Pikisaari')
        paikat.append((x,d))
        k += 1
    n = len(line)
    for i in range(n):                          # jetties and sheds where the shore faces the square
        x, d = line[i]
        if i%3 or not (x < 4.5 and d < 49.5):
            continue
        g = Frame('Pikisaari • ranta',x,d,meri(d)+.16,rng.uniform(-6.,14.))
        if i%2:
            g.box(0.,-.9,0.,.42,2.6,.07,'Puu harmaa')
            for j in (-2.1,-1.,.1):
                for s in (-1,1):
                    g.tube((s*.17,j,-.5),(s*.17,j,.2),.035,'Puu harmaa',n=5)
            soutuvene(Frame('Pikisaari • veneet',x+.75,d-1.3,meri(d-1.3),84.),1.15,rng.choice(('Lauta valkoinen','Punamulta','Lauta sininen')),rng)
            if i%4 == 1:
                purjevene(Frame('Pikisaari • veneet',x-.9,d-1.5,meri(d-1.5),88.),2.2,rng.choice(('Laivasto','Punainen')),1.,False)
        else:
            vari = ('Punamulta','Lauta harmaa','Punamulta','Lauta vihreä')[(i//6)%4]
            s = g.child(0.,.7,.02)
            s.box(0.,0.,.32,.8,1.1,.7,vari)
            pinta(s,0.,-.57,.32,.52,.54,'Puu')
            katto(s.child(0.,0.,0.,90.),1.36,1.06,.66,.38,'Huopa','harja',vari,0)
            soutuvene(Frame('Pikisaari • veneet',x+.6,d-.8,meri(d-.8)+.02,80.),1.,'Lauta valkoinen',rng)
    for u,d,w in ((-7.4,47.,7.),(-3.4,46.2,7.),(.8,47.4,7.),(-5.6,52.4,6.),(-1.4,53.,6.)):
        x = u_x(u,d)
        lyhtypylvas(Frame('Pikisaari • lyhdyt',x,d,maa(x,d)),1.5,w)


def kerrostalo(f, w, l, n, rng, vari='Rappaus valkoinen', h=.62):
    """A block of flats by the water: pale storeys with ribbon windows and glazed balconies."""
    top = .1+n*h
    for g,m,seen in sivut(f,w,l):
        g.face([(-m*.5,0.,-.3),(m*.5,0.,-.3),(m*.5,0.,top),(-m*.5,0.,top)],vari)
        if not seen:
            continue
        bays = max(2,round(m/.62))
        for j in range(n):
            z = .1+(j+.52)*h
            for i in range(bays):
                x = (i-(bays-1)*.5)*(m-.1)/bays
                pinta(g,x,-.02,z,m/bays-.16,.36,lasi(rng))
                if i%3 == 1 and m > 2.:
                    g.box(x,-.17,z-.22,m/bays+.04,.32,.06,'Valkoinen')
                    pinta(g,x,-.34,z-.06,m/bays+.02,.26,'Lasi vaalea')
    f.box(0.,0.,top+.05,w+.14,l+.14,.12,'Pelti harmaa')
    f.box(.2*w,0.,top+.3,.3*w,.5*l,.42,vari)


def kiikeli(rng):
    """The flats and the marina west of the square."""
    for u,d,w,n,turn in ((-15.3,34.6,3.2,4,16.),(-18.3,33.4,3.4,4,16.),(-21.6,32.4,3.4,5,16.),(-16.6,38.6,3.2,4,16.),(-20.2,38.,3.4,4,16.),(-24.6,31.6,3.4,4,16.),(-24.,37.4,3.4,5,16.)):
        x = u_x(u,d)
        kerrostalo(Frame('Kiikeli',x,d,maa(x,d)-.05,turn),w,2.2,n,rng,rng.choice(('Rappaus valkoinen','Rappaus kerma','Rappaus valkoinen','Rappaus harmaa')))
    line = saaret['Kiikeli'][0]
    for i in range(16):
        u, d = rng.uniform(-24.,-14.2), rng.uniform(30.4,41.)
        x = u_x(u,d)
        if rannasta(line,x,d) > .8:
            h = rng.uniform(1.7,2.4)
            koivu(Frame('Kiikeli • rungot',x,d,maa(x,d)),h,h*.38,rng,7,'Crown clusters • Kiikeli')
    f = Frame('Venesatama')
    for d,x0,x1 in ((21.6,-27.4,-16.2),(26.,-28.,-15.4)):
        z = meri(d)+.14
        f.box(.5*(x0+x1),d,z,x1-x0,.5,.09,'Puu harmaa')
        for i in range(8):
            x = x0+.9+i*(x1-x0-1.4)/7.
            l = rng.uniform(2.,2.9)
            s = 1 if i%2 else -1
            g = Frame('Venesatama • veneet',x,d+s*(.45+.5*l),meri(d)+.02,90.*s+rng.uniform(-2.,2.))
            if rng.random() < .8:
                purjevene(g,l,rng.choice(('Laivasto','Punainen','Sininen','Turkoosi')),1.,False)
            else:
                moottorivene(g,l*.8,'Laivasto')
        lyhtypylvas(f.child(x1-.2,d,z),1.2,4.)


def itaranta(rng):
    """The mainland on the right: the old town with the cathedral above its roofs."""
    alue = lambda x, d: sisalla('Itäranta',x,d,.7) and d > 19.
    kaup = bd.City('Vanhakaupunki',31,near=18.,far=130.,top=skyline,level=0.,turn=radians(ruutu),shrink=.5,cell=(6.4,5.4),storey=.62,pitch=.46,street=.5,haze=(.0,.3),start=18.6)
    kaup.ground = maa
    x, d = u_x(20.9,45.), 45.
    kaup.put(bd.church(8.6,1,wall='f0dcae',trim='cream',roof='6f7f78',cap='copper',head='needle',crossing='dome',clock=True,slim=.9),x,d,radians(-52.),name='Tuomiokirkko',haze=.06,flood=1.1,clear=.5)
    kaup.fill(('old','quarter','quarter'),walls=('f3ede0','efdfbd','e3b978','d9cfc0','e0b09a'),roofs=('7a4038','6f8f84','8f979a','55575c'),roof=('hip','gable','flat'),floors=(2,3,3,4),where=alue,fit=True,drape=True,
              lamps=2,lit=.34,leafy=1.1,trees=('6f8f45','86a552','4d6d42','9bb562'))
    kaup.stats()


def pohjoinen(rng):
    """Hietasaari with its forest and beach, Toppila with the silo and the stacks, the blocks of Tuira."""
    line = saaret['Hietasaari'][0]
    a, b, c, e = _rajat['Hietasaari']
    puut = []
    for _ in range(9000):
        if len(puut) >= 430:
            break
        x, d = rng.uniform(a,b), rng.uniform(c,e)
        if rannasta(line,x,d) > 1.5+1.6*(x*lens.scale(d,meri(d)) < -2.6 and d < 84.) and all(hypot(x-p,d-q) > .62 for p,q,_ in puut[-160:]):
            puut.append((x,d,rng.uniform(1.6,2.8)*(.5+.5*ease(rannasta(line,x,d)/6.))))
    havumetsa('Hietasaari • metsä',puut,rng)
    # the beach of Nallikari on the seaward side, its lighthouse and huts
    x, d = u_x(-4.5,80.4), 80.4
    bd.put(bd.lighthouse(3.4,wall='f6f1e6',bands='c2412f'),'Nallikarin majakka',x,d,maa(x,d)-.05,haze=.12)
    f = Frame('Nallikari')
    for u,d in ((-3.6,77.4),(-3.1,76.4),(-2.5,75.4),(-1.9,74.6),(-1.2,73.8)):
        x = u_x(u,d)
        g = f.child(x,d,maa(x,d)-.02,10.)
        g.box(0.,0.,.3,.9,.7,.6,rng.choice(('Lauta sininen','Punamulta','Lauta keltainen','Lauta valkoinen')))
        katto(g,1.1,.9,.6,.34,'Valkoinen','harja',None,0)
    # Tuira and Toppila
    line = saaret['Tuira'][0]
    alue = lambda x, d: sisalla('Tuira',x,d,1.)
    kaup = bd.City('Tuira',52,near=18.,far=130.,top=skyline,level=0.,turn=.35,shrink=.42,cell=(9.,7.4),storey=.62,pitch=.46,street=.6,haze=(.0,.42),start=60.)
    kaup.ground = maa
    for u,d,h,steam in ((9.4,84.,7.2,4.6),(10.5,85.,6.2,0.)):
        x = u_x(u,d)
        kaup.put(bd.chimney(h,tone='cfc6ba',bands='c2503a',steam=steam),x,d,name='Toppilan voimala %d'%round(u),haze=.2)
    for u,d,w,l,h,tone in ((9.9,82.4,4.4,2.6,2.6,'b9bfc0'),(12.6,83.,3.,2.4,1.9,'c9b79c')):
        x = u_x(u,d)
        b = city_parts()
        b.block(0.,0.,h*.5,w,l,h,tone)
        b.block(-.2*w,0.,h+.35,.4*w,.7*l,.7,tone)
        for i in range(9):
            b.block((i/8-.5)*(w-.1),-.5*l-.03,.5*h,.07,.06,h,'8f979a')
        for z in (.3,.62):
            b.block(0.,-.5*l-.02,z*h,.9*w,.05,.14*h,'4a5a66')
        kaup.put(b,x,d,.2,name='Toppila • kattilahuone',haze=.14)
    x, d = u_x(7.9,76.4), 76.4                  # the silo of the pulp mill, a tall pale prow
    b = city_parts()
    b.add([(-1.1,-.9,0.),(1.1,-.9,0.),(1.1,.9,0.),(-1.1,.9,0.),(-.35,-.6,4.4),(.35,-.6,4.4),(.35,.6,4.4),(-.35,.6,4.4),(-1.1,-.9,2.),(1.1,-.9,2.),(1.1,.9,2.),(-1.1,.9,2.)],
          [(0,1,9,8),(1,2,10,9),(2,3,11,10),(3,0,8,11),(8,9,5,4),(9,10,6,5),(10,11,7,6),(11,8,4,7),(4,5,6,7)],'e6ddcb')
    for i in range(7):                          # ribs, a stair window and the loading doors
        b.block(-.9+.3*i,-.93,1.,.06,.08,1.9,'cfc4b0')
    b.block(0.,-.8,3.,.2,.12,1.5,'4a5a66')
    for i in (-1,1):
        b.block(i*.5,-.95,.35,.5,.1,.6,'6d5a4a')
    b.block(0.,0.,4.46,.9,1.4,.12,'8f979a')
    kaup.put(b,x,d,.3,name='Toppilan siilo',haze=.1,flood=.1)
    kaup.fill(lambda x,d: 'industry' if x*lens.scale(d,meri(d)) < 13.4 and d > 76. else 'copse' if sin(.42*x+.31*d) > .25 or d > 92. else 'estate' if d > 70. else 'villas',
              walls=('f3ede0','e6dcc6','efdfbd','cfcbc4'),roofs=('7a4038','8f979a','6d5148','a59a90'),slabs=(4,5,6,8),floors=(2,3),where=alue,fit=True,drape=True,lamps=2,lit=.3,leafy=1.5,
              crops=('6f8a4c','7f9654'),trees=('3b5a3d','4d6d47','6f8f45','2f4a35'))
    kaup.stats()
    puut = []
    for _ in range(9000):
        if len(puut) >= 330:
            break
        d = rng.uniform(66.,103.)
        x = u_x(rng.uniform(12.,25.),d)
        if alue(x,d) and kaup.plots.fits(x,d,.4,.4) and (d > 88. or sin(.42*x+.31*d) > .1):
            puut.append((x,d,rng.uniform(1.4,2.5)))
    havumetsa('Tuira • metsä',puut,rng)
    # Merikoski: the long beam bridges across the river mouth
    for a,b,h in (((u_x(16.8,59.),59.),(u_x(26.,57.),57.),.9),((u_x(17.2,62.5),62.5),(u_x(26.,60.5),60.5),.9)):
        f = Frame('Merikosken sillat')
        n = 9
        for i in range(n):
            t, q = i/n, (i+1)/n
            p, r = [(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k) for k in (t,q)]
            zp, zr = meri(p[1])+h, meri(r[1])+h
            f.beam((*p,zp),(*r,zr),.26,.9,'Betoni valkoinen')
            f.tube((*p,zp-1.4),(*p,zp),.12,'Betoni',n=6)
            f.tube((*p,zp+.3),(*r,zr+.3),.03,'Teräs',n=4)


def paperitehdas(rng):
    """The board mill of Nuottasaari on the left, under white steam."""
    f = Frame('Nuottasaaren tehdas')
    for u,d,w,l,h,tone in ((-17.6,69.4,5.2,3.,2.4,'Rappaus harmaa'),(-20.6,68.4,4.8,3.4,3.4,'Pelti harmaa'),(-19.2,72.6,6.,3.,2.9,'Rappaus kerma'),(-23.4,69.,5.,3.4,2.4,'Tiili'),(-24.4,73.,5.4,3.2,3.2,'Rappaus harmaa'),(-16.8,72.8,2.6,2.2,1.6,'Tiili')):
        x = u_x(u,d)
        g = f.child(x,d,maa(x,d)-.1,10.)
        g.box(0.,0.,h*.5,w,l,h,tone)
        g.box(0.,0.,h+.05,w+.1,l+.1,.12,'Pelti harmaa')
        g.box(.2*w,.2,h+.4,.3*w,.5*l,.7,'Pelti harmaa')
        for c,m,seen in sivut(g,w,l):
            if seen:
                pinta(c,0.,-.03,.66*h,.9*m,.12*h,'Ikkuna 1')
                pinta(c,-.2*m,-.03,.2*h,.3*m,.26*h,'Lasi')
                n = round(m/.36)
                for i in range(n+1):
                    c.box((i/n-.5)*m,-.03,.5*h,.05,.06,h,tone)
                c.box(0.,-.04,.88*h,m,.05,.14*h,'Pelti vihreä')
        for i in range(3):
            g.tube((-.3*w+.5*i,-.1*l,h),(-.3*w+.5*i,-.1*l,h+.62),.17,'Teräs',n=8)
    for u,d,h,steam in ((-18.7,70.8,7.,5.8),(-21.8,71.4,8.,6.4),(-16.9,71.4,4.4,4.6)):
        x = u_x(u,d)
        bd.put(bd.chimney(h,tone='d5cdc2',bands='c2503a' if h > 5. else None,steam=steam),'Nuottasaari %d'%round(-u),x,d,maa(x,d)-.1,haze=.16)
    for u,d in ((-20.,66.6),(-17.8,67.4),(-23.,66.8)):         # timber yard
        x = u_x(u,d)
        for i in range(4):
            for j in range(3-i//2):
                f.tube((x-1.2,d+.32*i,maa(x,d)+.14+.26*j),(x+1.2,d+.32*i,maa(x,d)+.14+.26*j),.14,'Tammi',n=6)


def sillat():
    """The footbridges: from the square to the theatre, on to Pikisaari and across to the library shore."""
    a, b = tori(14.1,reuna-.4), (u_x(6.9,29.2),29.2)
    silta('Teatterisilta',a,b,.06,maa(*b)+.04,1.05,1.2,pilarit=3,valot=5)
    a, b = (u_x(2.9,38.),38.), (u_x(2.,46.6),46.6)
    silta('Pikisaarensilta',a,b,maa(*a)+.02,maa(*b)+.02,.75,.95,pilarit=2,valot=3)
    a, b = (u_x(15.4,36.6),36.6), (u_x(20.4,36.),36.)
    silta('Kirjastonsilta',a,b,maa(*a)+.02,maa(*b)+.02,.6,1.1,pilarit=2,valot=3)
    a, b = (u_x(18.9,49.),49.), (u_x(23.,47.4),47.4)
    silta('Linnansilta',a,b,maa(*a)+.02,maa(*b)+.02,.5,.9,pilarit=2,valot=0)


def teatterisaari(rng):
    """Birches, lamps and people around theatre and library."""
    line = saaret['Vänmanninsaari'][0]
    a, b, c, e = _rajat['Vänmanninsaari']
    pois = [(teatteri_xd[0],teatteri_xd[1]-.4,5.1,4.),(kirjasto_xd[0],kirjasto_xd[1],4.4,3.3)]
    k = 0
    for _ in range(1200):
        if k >= 26:
            break
        x, d = rng.uniform(a,b), rng.uniform(c,e)
        if rannasta(line,x,d) < .9 or any(abs(x-p) < w and abs(d-q) < l for p,q,w,l in pois):
            continue
        if abs(x-u_x(6.9,29.2)) < 1.4 and d < 31.:
            continue
        h = rng.uniform(1.9,2.7)
        if any(abs(x-p) < w+2.5 and d < q for p,q,w,l in pois[:2]):
            h *= .72                            # keep the fronts of both houses free
        koivu(Frame('Teatterisaari • rungot',x,d,maa(x,d)),h,h*.38,rng,9,'Crown clusters • Teatterisaari')
        pois.append((x,d,1.1,1.1))
        k += 1
    spots = []
    for _ in range(300):
        if len(spots) >= 20:
            break
        x, d = rng.uniform(a,b), rng.uniform(c,33.)
        if rannasta(line,x,d) > 1. and not any(abs(x-p) < w-.4 and abs(d-q) < l-.2 for p,q,w,l in pois):
            spots.append((x,d,maa(x,d),rng.choice((1,2,2))))
    vaki('Teatterisaari • väki',spots,rng,.62)


# --- The gulf ----------------------------------------------------------------------------------

def vesi():
    """The strait and the gulf: lanes of wind, wakes, and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('134a61')
    ramp.color_ramp.elements[1].color = color('2d7389')

    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']

    def math(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node

    mix = add('ShaderNodeMixRGB')
    link(field('Tuuli'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('86b4c4')
    link(mix.outputs[0],bs.inputs['Base Color'])

    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]

    # The sun sets on one side and rises on the other. Each has a path of its own.
    parts = []
    for label,share in (('Lasku',dict(evening=1.4,dusk=.16)),('Nousu',dict(dawn=.8))):
        node = math('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    link(math('MULTIPLY',math('ADD',*parts).outputs[0],grain((2.,2.,1.),.48,.66)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(math('MULTIPLY',field('Vaahto'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fields = {'Vaahto':[],'Tuuli':[],'Lasku':[],'Nousu':[]}

    def swell(i, j):
        d = 2.+100.*(j/200.)**1.25
        half = (24.8+.06*d)/lens.scale(d,meri(d))
        x = -half+2.*half*i/170.
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        froth = 0.
        for a,b,yaw,l,power in kulkijat:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                froth = max(froth,power*(rim+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        away, u = min(1.,max(0.,(d-8.)/60.)), x*lens.scale(d,meri(d))
        fields['Vaahto'].append(min(1.,froth))
        fields['Tuuli'].append(max(0.,min(.62,(.1+.34*away)*(.5+.5*sin(.42*d+.9*sin(.11*x+.4)+.07*x)*cos(.23*d-.05*x+1.))+.14*away)))
        for label,place in (('Lasku',sunset),('Nousu',sunrise)):
            fields[label].append(exp(-((u-place)/(.9+.022*max(0.,100.-d)))**2)*min(1.,max(0.,(d-6.)/30.)))
        z = .013*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll)+.02*fields['Vaahto'][-1]
        return xyz(x,d,meri(d)+z)
    ob = grid_mesh('Oulunsalmi',170,200,swell,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


def jaalautat(rng):
    """The last ice: floes in loose fields on the gulf, a few of them close to the shores."""
    f = Frame('Jäälautat')
    kentat = [((-11.5,49.),2.6,3.4,13,(.5,1.3)),((-14.6,58.),3.4,3.,15,(.6,1.6)),((-9.8,69.),4.,4.,22,(.7,2.1)),((-13.5,82.),5.,6.,22,(.9,2.8)),((-7.2,90.),3.,5.,14,(1.,2.8)),((-20.,54.),2.6,4.,10,(.5,1.4)),((-20.,88.),3.6,7.,12,(1.,2.8)),
              ((-.4,33.),1.5,3.,7,(.3,.8)),((-9.,36.),2.6,3.,8,(.35,1.))]
    for (u0,d0),ru,rd,count,(small,large) in kentat:
        for _ in range(count):
            a, q = rng.uniform(0.,2*pi), sqrt(rng.random())
            u, d = u0+ru*q*cos(a), d0+rd*q*sin(a)
            x = u_x(u,d)
            if any(sisalla(name,x,d,-1.4) for name in saaret) or any(hypot(x-k[0],d-k[1]) < 3. for k in kulkijat):
                continue
            r, n = rng.uniform(small,large)*.62, rng.choice((5,6,6,7))
            turn = rng.uniform(0.,6.28)
            loop = [(x+r*rng.uniform(.72,1.12)*cos(turn+2*pi*i/n),d+.8*r*rng.uniform(.72,1.12)*sin(turn+2*pi*i/n)) for i in range(n)]
            z = meri(d)
            sarma(f,loop,z-.06,z+.05+.03*r,'Jään reuna','Jää')
            if r > .8:                          # ridged edges where floes have met
                for _ in range(3):
                    i = rng.randrange(n)
                    p, c = loop[i], loop[(i+1)%n]
                    t = rng.random()
                    f.lump(p[0]+(c[0]-p[0])*t,p[1]+(c[1]-p[1])*t,z+.08,.16*r,.12*r,.12*r,'Jää',rng,n=5,bands=2)


def luodot(rng):
    """Skerries with a few pines at the edge of the open gulf."""
    f = Frame('Luodot')
    puut = []
    for u,d,r,count in ((-12.8,74.,1.5,5),(-8.4,63.6,.8,1),(-15.4,95.,2.2,7),(-10.,97.,1.7,5),(-20.6,82.,1.8,5),(-6.2,86.,1.1,2),(-17.6,48.,.9,1)):
        x = u_x(u,d)
        z = meri(d)
        for i in range(5):
            a = 2.4*i
            f.lump(x+.45*r*cos(a)*(i > 0),d+.3*r*sin(a)*(i > 0),z-.02,r*rng.uniform(.5,.8),r*rng.uniform(.35,.55),.26+.08*r,'Kallio',rng,n=8)
        for i in range(count):
            puut.append((x+rng.uniform(-.7,.7)*r,d+rng.uniform(-.3,.3)*r,z+.16,rng.uniform(1.1,2.1)))
    g = Frame('Luodot • männyt')
    for x,d,z,h in puut:
        c = g.child(x,d,z)
        c.tube((0.,0.,0.),(.05*h,0.,.8*h),.03*h,'Männynkuori',.014*h,n=4)
        for i in range(3):
            c.lump(.05*h+.1*h*cos(2.1*i),.1*h*sin(2.1*i),(.68+.13*i)*h,.24*h*(1.-.18*i),.2*h*(1.-.18*i),.09*h,rng.choice(('Kuusi 1','Kuusi 2')),rng,n=6)
    x, d = u_x(-5.3,70.), 70.                    # the beacon at the harbour entrance
    c = Frame('Merimerkki',x,d,meri(d))
    sorvi(c,[(-.2,.5),(.3,.42)],'Kallio',8)
    sorvi(c,[(.3,.2),(1.2,.15)],'Valkoinen',8)
    sorvi(c,[(1.2,.15),(1.8,.12)],'Punainen',8)
    c.lump(0.,0.,1.95,.11,.11,.15,'Punainen valo',n=7)


def horisontti():
    """The gulf behind the modelled water, the low line of Hailuoto and the turbines at sea."""
    laaja = bd.water('Perämeri',near=92.,far=130.,level=meri(92.)-.06,top=skyline,deep='2f6379',haze=(.2,.42),glitter=1.)
    bd.hills('Hailuoto',[(-31.,0.),(-25.,.16),(-21.,.3),(-17.,.36),(-13.,.3),(-9.6,.16),(-7.6,0.)],131.,skyline+.0004,haze=.62,skirt=0,detail=1.1)
    bd.hills('Koivuluoto',[(-3.6,0.),(-2.,.2),(2.,.42),(8.,.5),(14.,.62),(20.,.8),(31.,.9)],131.5,skyline+.0004,haze=.6,skirt=0,detail=1.1)
    for i,(u,h) in enumerate(((-14.4,3.4),(-13.,3.7),(-11.5,3.3),(-10.1,3.6),(-16.,3.2))):
        d = 121.-2.*i
        x = u/lens.scale(d,laaja.base(d))
        bd.put(bd.turbine(h,angle=.3+.7*i),'Tuulivoimala %d'%i,x,d,laaja.base(d)-.02,-.2,haze=.34,paint=True)
    d = 104.
    bd.put(bd.ship(3.4,'cargo',hull='7a2f2a'),'Rahtilaiva',u_x(-3.9,d),d,laaja.base(d),haze=.3,paint=True)


# --- Everything in its place ---------------------------------------------------------------------

rng = Random(1605)
group('10  •  Kauppatori')
alusta()
laituri(rng)
toripolliisi(rng)
kauppahalli(rng)
aitat(rng)
lansipuoli(rng)
hotelli(rng)
kojut(rng)
torin_kalusteet(rng)
valokalat()
liikenne(rng)
group('11  •  Kaupunki')
kaupunki(rng)
kavelykatu(rng)
group('12  •  Vesi ja veneet')
vesi()
satama(rng)
lokit(rng)
group('13  •  Saaret')
for name in saaret:
    saari(name,'Hiekka' if name == 'Hietasaari' else 'Ranta','Nurmi tumma' if name in ('Hietasaari','Tuira') else 'Nurmi')
teatteri(rng)
kirjasto(rng)
teatterisaari(rng)
sillat()
linna(rng)
pikisaari(rng)
kiikeli(rng)
itaranta(rng)
pohjoinen(rng)
paperitehdas(rng)
group('14  •  Perämeri')
jaalautat(rng)
luodot(rng)
horisontti()
haze(['Fjord'],20.,100.,.3)
haze(['Ranta','Hiekka','Kallio','Nurmi','Nurmi tumma','Jää','Jään reuna','Betoni valkoinen','Betoni','Lauta kerma','Lauta keltainen','Lauta valkoinen','Lauta sininen','Lauta vihreä','Lauta harmaa','Lauta roosa','Punamulta','Punamulta vaalea',
      'Pelti punainen','Pelti harmaa','Pelti musta','Pelti ruskea','Pelti vihreä','Huopa','Rappaus valkoinen','Rappaus kerma','Rappaus harmaa','Tiili','Tammi','Männynkuori','Tuohi','Valkoinen','Muurikivi',
      'Kuusi 0','Kuusi 1','Kuusi 2','Lehti 0','Lehti 1','Koivu 0','Koivu 1','Koivu 2','Koivu 3','Koivu 4','Koivu 5','Koivu 6'],30.,112.,.36)
finish()

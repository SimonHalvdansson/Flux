"""Bonn. The Münster above its square, and the Rhine bending away to the Siebengebirge."""
from math import atan, atan2, cos, hypot, pi, radians, sin, sqrt, tan
from random import Random

from city_kit import city_bond, city_parts, city_paving
from city_plots import Plots
from civic import tricolour
from country_homes import Frame, finish
from hillside import aim_camera, color, foliage, key, moments


pitch, distance, target = 13.6, 218., 5.62
angle = radians(pitch)
eye = distance*cos(angle), target+distance*sin(angle)
aim_camera(xyz(0., -eye[0], eye[1]), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd  # reads the camera above

for name, tone, shade in (
        ('Tuff','e3cba4','b89b74'), ('Tuffband','f2e2c2','cdb48f'), ('Trachyt','cfc3b0','a2937f'),
        ('Basalt','6f6a6d','4b464c'), ('Granit','a9a19c','79706d'), ('Schatten','3b302e','1c1719'),
        ('Eiche','6d4527','3b2518'), ('Gusseisen','35302f','1f1a1b'), ('Blei','8793a0','606b7a'),
        ('Postgelb','f1b548','d08f30'), ('Schlossgelb','efbf5c','cc9440'), ('Kalkweiß','fff3dd','dccab0'),
        ('Pflaster','b8aca0','8b7f76'), ('Platten','cfc4b6','a99c8e'), ('Bänderung','a59a92','7d726d'),
        ('Rasen','7b9440','55702e'), ('Wiese','8ea052','66803d'), ('Kies','dcc7a0','b99f78'),
        ('Ufer','839a56','5c7340'), ('Eiermann','dfe1e0','aeb4ba'), ('Putz','f6e6c8','dcc6a0')):
    surface(name, tone, .74, texture=(shade, (9.,8.,12.), .013))
for name, tone, shade, course in (('Schiefer','566173','343b4c',.062), ('Dachschiefer','4f5868','2f3543',.078),
                                  ('Ziegel','c46a46','8c4530',.086), ('Altziegel','a65c43','73392b',.086)):
    city_bond(surface(name, tone, .63, texture=(shade, (5.,6.,7.), .016)), course=course)
city_paving(material('Pflaster'),.24,.15)
city_paving(material('Platten'),.42,.3,radians(-38.))
surface('Gold','ffc648',.28,.52,glow=.42)
surface('Bronze','4d6156',.44,.46,('2a3a36',(9.,9.,12.),.012))

for kind, tones in (('Lime',('2f4a26','3b5c2c','4a7033','5b843b','709847','8bab57','a8bf6b')),
                    ('Chestnut',('2a4327','35532c','426632','52793a','668c42','7f9f50','9bb263')),
                    ('Kirsche',('c57d8b','db97a3','e9adb7','f3c0c8','f9d1d6','fde1e3','fff0ef')),
                    ('Birch',('46602f','587438','6b8843','80994e','97ab5c','afbd6e','c5cd84'))):
    for i, tone in enumerate(tones):
        foliage('%s leaf %d'%(kind,i),tone)
surface('Oak','5a4436',.9,texture=('3a2b24',(14.,14.,5.),.01))

# Behind the leaded glass a few rooms are lit at any hour, most of them after sunset.
fenster = []
for i, (base, shade, tint, gain) in enumerate((
        ('46596a','1b2634','96653f',.03), ('5a4e4a','262129','c78747',.08), ('3c505e','212633','ffb85c',.42),
        ('39474d','18181f','ffb260',1.25), ('54423a','261e24','ef8b35',.95), ('625a59','272432','ffc67e',1.7),
        ('5a4e4a','2d2120','ffb36c',.2), ('4a4350','221b28','ffa24a',.7))):
    fenster.append('Fenster %d'%i)
    bs = surface(fenster[-1], base, .25, .22, (shade,(13.,14.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame, phase in moments:
        light = {'dawn':.5,'day':.02,'evening':.42,'dusk':.9,'night':1.1}[phase]
        key(bs.inputs['Emission Strength'], 'default_value', light*gain, frame)


def pane(rng, warm=False):
    return fenster[rng.choice((1,2,2,3,3,4,5,6) if warm else (0,0,0,1,1,2,2,3,4,5,6,6))]


def level(py, d):
    """Height of a point at depth d that lands py metres above the centre of the reference plane."""
    return eye[1]-(d+eye[0])*tan(angle-atan(py/focus))


def spread(u, d, z):
    """Camera x of a column drawn u metres off centre on the reference plane."""
    return u*((d+eye[0])*cos(angle)+(eye[1]-z)*sin(angle))/focus


def between(t, points):
    if t<=points[0][0]:
        return points[0][1]
    for (a,u),(b,v) in zip(points,points[1:]):
        if t<=b:
            return u+(v-u)*(t-a)/(b-a)
    return points[-1][1]


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def strahler(f, name, at, to, watts, size=.4, tone='ffc07a'):
    """Floodlight that only comes up after sunset."""
    ob = lamp(name,f.p(*at),watts,size,tone,f.p(*to))
    for frame, phase in moments:
        key(ob.data,'energy',watts*{'dawn':.2,'day':0.,'evening':.22,'dusk':.85,'night':1.}[phase],frame)


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def radial(r, a, z=0.):
    return r*sin(a), -r*cos(a), z


def spoke(f, r, a, z=0.):
    """A façade looking outwards, r from the axis of a round or square tower."""
    return f.child(*radial(r,a,z),turn=a*180./pi)


def profile(f, rows, mat, n=16, phase=0., closed=False):
    vs = [radial(r,phase+i*2*pi/n,z) for z,r in rows for i in range(n)]
    fs = [(j*n+i,j*n+(i+1)%n,j*n+(i+1)%n+n,j*n+i+n) for j in range(len(rows)-1) for i in range(n)]
    if closed:
        fs += [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    f.shape(vs,fs,mat)


def hip(f, w, depth, rise, mat, inset=None):
    a, b = w*.5, depth*.5
    u = a-min(a*.86,b*.8) if inset is None else a-inset
    f.shape([(-a,-b,0.),(a,-b,0.),(a,b,0.),(-a,b,0.),(-u,0.,rise),(u,0.,rise)],
            [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],mat)


def gable(f, w, depth, rise, mat, wall, eaves=.05):
    """Ridge along x, closed by a masonry triangle at either end."""
    a, b = w*.5, depth*.5
    k = rise*eaves/b
    ends = [(s*(a+eaves*.6),t*(b+eaves),-k) for s in (-1,1) for t in (-1,1)]+[(s*(a+eaves*.6),0.,rise) for s in (-1,1)]
    f.shape(ends,[(0,2,5,4),(3,1,4,5)],mat)
    f.shape([(x,d,z-.035) for x,d,z in ends],[(4,5,2,0),(5,4,1,3)],mat)
    for s in (-1,1):
        f.shape([(s*a,-b,0.),(s*a,b,0.),(s*a,0.,rise-.03)],[(0,1,2) if s>0 else (2,1,0)],wall)


def arch(f, w, h, trim, mat, glass=None, n=8, deep=False):
    """Round arch springing at h over a sill at zero, with a splayed stone reveal."""
    r = w*.5
    line = [(-r,0.)]+[(-r*cos(pi*i/n),h+r*sin(pi*i/n)) for i in range(n+1)]+[(r,0.)]
    if glass:
        f.face([(x,-.012,z) for x,z in reversed(line)],glass)
    if not trim:
        return
    section = ((0.,0.),(0.,.95),(.4,1.35),(1.,.75),(1.,0.)) if deep else ((0.,0.),(0.,.95),(1.,.6),(1.,0.))
    m = len(section)
    vs, fs = [], []
    for i,(x,z) in enumerate(line):
        # Outwards from the opening, horizontal along the jambs.
        t = pi*max(0,min(n,i-1))/n
        nx, nz = (-1.,0.) if i==0 else (1.,0.) if i==n+2 else (-cos(t),sin(t))
        vs.extend((x+nx*trim*e,-.004-trim*q,z+nz*trim*e) for e,q in section)
        if i:
            fs.extend(((i-1)*m+j,i*m+j,i*m+j+1,(i-1)*m+j+1) for j in range(m-1))
    f.shape(vs,fs,mat)


def colonnette(f, x, d, z, h, r, mat='Tuffband'):
    f.tube((x,d,z),(x,d,z+h),r,mat,n=6)
    for k,q in ((0.,1.7),(h,1.9)):
        f.box(x,d,z+k,2*r*q,2*r*q,r*1.5,mat)


def arcade(f, w, h, n, glass, mat='Tuffband', out=.045):
    """A run of n openings on slender columns, as in a belfry or a dwarf gallery."""
    step = w/n
    for i in range(n):
        arch(f.child((i-(n-1)*.5)*step),step*.76,h-step*.38,step*.12,mat,glass,n=6)
    for i in range(n+1):
        colonnette(f,(i-n*.5)*step,-out,0.,h-step*.42,step*.085,mat)


def frieze(f, w, n, mat='Tuffband', drop=.075):
    """Corbel table of small round arches below a string course, seated at z=0."""
    f.box(0.,-.02,.018,w,.085,.045,mat)
    step = w/n
    for i in range(n+1):
        f.box((i-n*.5)*step,-.012,-drop*.5,step*.24,.05,drop,mat)
    for i in range(n):
        f.box((i+.5-n*.5)*step,-.008,-.016,step*.8,.036,.032,mat)


WASSER = -5.


def ground(u, py, z=WASSER):
    """Where the line of sight through (u, py) on the reference plane meets height z."""
    d = (eye[1]-z)/tan(angle-atan(py/focus))-eye[0]
    return spread(u,d,z), d


def rounded(points, times=2):
    for _ in range(times):
        line = [points[0]]
        for (a,b),(c,e) in zip(points,points[1:]):
            line += [(.75*a+.25*c,.75*b+.25*e),(.25*a+.75*c,.25*b+.75*e)]
        points = line+[points[-1]]
    return points


# Both banks as they appear in the frame. The river comes round the Drachenfels,
# swings out towards the Rheinaue and then crosses the whole view.
bonn_seite = rounded([ground(*p) for p in ((-38.,-2.4),(-26.,-1.5),(-12.,-.5),(-4.,.4),(0.,1.2),(3.,2.15),(5.,2.95),
                                           (6.3,3.5),(6.75,3.82),(6.5,4.06),(5.95,4.2),(5.3,4.33))])
beueler_seite = rounded([ground(*p) for p in ((4.5,4.33),(5.,4.18),(5.35,4.02),(5.3,3.87),(4.7,3.75),(3.,3.62),
                                              (0.,3.5),(-4.,3.42),(-12.,3.34),(-26.,3.2),(-38.,3.1))])
strom = bonn_seite+beueler_seite


def shore(x, d):
    """Distance to the waterline, negative on the river."""
    if d<24. or d>76.:
        return 20.
    best, inside = 1e9, False
    for (a,b),(c,e) in zip(strom,strom[1:]+strom[:1]):
        u,v = c-a,e-b
        t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
        best = min(best,(x-a-t*u)**2+(d-b-t*v)**2)
        if (b>d)!=(e>d) and x<a+(d-b)/v*u:
            inside = not inside
    return -sqrt(best) if inside else sqrt(best)


def skyline(x, d):
    """Where the plain ends on the reference plane, lower beneath the Venusberg."""
    u = x*focus/(d+eye[0]+13.)
    return 4.25-.6*smooth((u-9.)/12.)


def see(x, d, rim=0.):
    """Inside the lake of the Rheinaue, rim metres beyond its shore."""
    u, v = x-19.-1.2*sin(d*.5), d-60.6
    return hypot(u/(6.4+rim),v/(1.7+rim))<1.+.17*sin(3.*atan2(v,u)+.7)


kai = [(-60.,30.),(-16.,37.5),(-6.,43.),(0.,48.),(6.,56.),(10.,62.),(60.,63.)]


def boden(x, d, near=None):
    """The old town stands on a terrace. Hofgarten and Südstadt slope down to the plain."""
    t = (d-7.)/(between(x,kai)-7.)
    z = (WASSER+.55)*(.5*smooth(t)+.5*min(1.,max(0.,t)))
    if d>56.:
        z = min(z,level(skyline(x,d),d),WASSER+.52 if see(x,d) else 0.)
    s = shore(x,d) if near is None else near
    return min(z,WASSER+max(-1.,min(.55,.75*s))) if s<.75 else z


def gelaende():
    """One grid for both banks, cut into paving and grass along the field edges."""
    rows = [-82.+4.*i for i in range(22)]+[4.+1.05*i for i in range(20)]+[25.+.45*i for i in range(106)]+[73.+3.*i for i in range(12)]
    cols = [(i-116)*.62 for i in range(233)]
    vs, wet = [], []
    for d in rows:
        for x in cols:
            s = shore(x,d)
            wet.append(s)
            vs.append(xyz(x,d,boden(x,d,s)))
    n = len(cols)
    parts = {'Road bed':[], 'Field':[], 'Bank':[]}
    for j,d in enumerate(rows[:-1]):
        for i,x in enumerate(cols[:-1]):
            k = j*n+i
            if max(wet[k],wet[k+1],wet[k+n],wet[k+n+1])<-1.7:
                continue
            name = 'Bank' if wet[k]<.7 else 'Field' if wiese(x+.31,d) else 'Road bed'
            parts[name].append((k,k+1,k+n+1,k+n))
    for name,mat in (('Road bed','Pflaster'),('Field','Wiese'),('Bank','Ufer')):
        used = sorted({k for q in parts[name] for k in q})
        at = {k:i for i,k in enumerate(used)}
        mesh(name,[vs[k] for k in used],[tuple(at[k] for k in q) for q in parts[name]],mat,True)


def wiese(x, d):
    """Rheinaue and the fields across the river. Everything else is paved."""
    if d<46.:
        return False
    return x<between(d,[(46.,-60.),(58.,7.),(70.,9.)]) or x>4. and d>between(x,[(4.,50.),(10.,47.),(16.,47.),(24.,53.),(60.,60.)])


def rhein():
    nx, nd, dx, dd = 330, 150, .27, .235
    vs, fs, at = [], [], {}
    for j in range(nd+1):
        d = 31.5+j*dd
        for i in range(nx+1):
            x = -58.+i*dx
            if shore(x,d)>.62:
                continue
            swell = .7*sin(.61*x+.43*d)+.6*cos(.83*x-.57*d)
            at[i,j] = len(vs)
            vs.append(xyz(x,d,WASSER+.010*sin(.9*x+2.7*d+swell)+.006*cos(.8*x-4.4*d+swell)))
    for i,j in at:
        q = (i,j),(i+1,j),(i+1,j+1),(i,j+1)
        if all(p in at for p in q):
            fs.append(tuple(at[p] for p in q))
    mesh('Rhein',vs,fs,'Fjord',True)


def top(py):
    return .5-py/(44.7*1.08)


def gebirge():
    """Five planes of hills, traced from the view off the Alter Zoll and the tower."""
    bd.hills('Westerwald',[(-33,.9),(-24,1.3),(-17,1.),(-11,1.35),(-6,1.1),(-1.5,.85),(3,1.1),(7,.75),(12,.95),(18,.7),(33,.9)],
             158.,top(4.2),haze=.78,sky=.3,seed=3,mist=.1,detail=.7)
    hinten = bd.mountains('Ölberg und Löwenburg',
             [(-33,.8),(-22,.9),(-17.5,1.4),(-15.2,2.5),(-13.6,3.6),(-13.1,3.78),(-12.4,3.45),(-11.2,2.55),(-10.2,2.3),
              (-9.4,2.6),(-8.6,2.4),(-7.4,1.8),(-6.,2.),(-5.1,2.65),(-4.6,2.92),(-4.1,2.6),(-3.2,1.75),(-2.2,1.05),
              (-1.,.85),(1.,.95),(4.,.6),(8.,.3),(33,.2)],132.,top(4.18),haze=.6,sky=.16,rugged=.32,treeline=1.7,
             canopy=.07,cover=('3d5a55','5d7a5c'),seed=8,mist=.16,detail=.75)
    vorn = bd.mountains('Siebengebirge',
             [(-33,.2),(-13.,.35),(-10.6,.8),(-9.3,1.5),(-8.2,2.5),(-7.6,2.84),(-6.4,2.88),(-5.8,2.5),(-5.2,2.15),(-4.6,2.1),
              (-3.8,1.6),(-2.8,1.05),(-1.6,.95),(-.6,1.2),(.2,1.85),(.8,2.3),(1.6,2.38),(2.1,1.85),(2.5,1.75),(2.95,2.25),
              (3.3,2.74),(3.62,2.78),(3.95,2.3),(4.4,1.45),(4.85,.7),(5.3,.2),(6.2,.02),(33,.02)],
             110.,top(4.13),haze=.42,sky=.06,rugged=.42,treeline=1.6,canopy=.08,cover=('355347','5c7a45'),
             rock=('b59a86','8a7a78'),seed=21,mist=.2,detail=.95)
    bd.hills('Rodderberg und Kottenforst',
             [(-33,-.1),(5.,-.1),(5.7,.3),(6.6,.85),(7.8,1.15),(9.,1.),(10.6,.75),(12.6,1.05),(15.,1.7),(18.,2.),(21.,2.5),
              (24,2.6),(33,2.9)],104.,top(3.95),haze=.36,sky=.04,seed=5,woods=('3b5c40','6d8348'),detail=.75)
    burg = bd.hills('Godesberg',[(-33,-.1),(8.3,-.1),(9.3,.42),(10.1,.98),(10.8,1.),(11.7,.42),(13.,-.1),(33,-.1)],
             98.,top(3.9),haze=.27,sky=.02,seed=9,woods=('3f6241','728b48'),detail=.6)
    bd.hills('Ennert',
             [(-33,2.6),(-24.,2.3),(-20.,1.9),(-17.,1.55),(-14.5,1.2),(-12.2,.7),(-10.5,.25),(-9.,-.1),(33,-.1)],
             98.,top(3.95),haze=.32,sky=.03,seed=13,woods=('385a3e','6f8747'),detail=.75)
    return hinten, vorn, burg


def hoehen(hinten, vorn, burg):
    """Hotel, castle and ruins on the summits, each a small group of pale stone."""
    k = 1./bd.Lens().scale(100.)
    def stehen(b, name, where, haze, flood, scale=1.):
        bd.put(b,name,*where,haze=haze,flood=flood,paint=True,scale=scale)
    # Grandhotel Petersberg along the flat summit.
    b = city_parts()
    for x,w,h,r in ((0.,1.5,.25,.13),(-.62,.3,.33,.17),(.62,.3,.33,.17),(0.,.26,.35,.17)):
        b.block(x*k,0.,h*.5*k,w*k,.34*k,h*k,'white')
        for s in (-1,1):
            b.add([((x+i*w*.52)*k,-.2*k,h*k) for i in (-1,1)]+[((x+i*w*.44)*k,0.,(h+r)*k) for i in (1,-1)],[(0,1,2,3)],'slate')
        b.block(x*k,.05*k,(h+r*.45)*k,w*.94*k,.2*k,r*.9*k,'slate')
        n = max(2,round(w/.115))
        for i in range(n):
            for j in range(2):
                u = x+(i-(n-1)*.5)*.115
                b.add([((u+a*.026)*k,-.175*k,(.07+.115*j+e*.036)*k) for a,e in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],
                      ('smoke','honey','smoke','amber','cool')[(i*3+j*2)%5])
    for i in range(19):
        x, r = (i-9)*.1, .06+.02*sin(i*2.3)
        for lo,hi,p,q in ((-.12,.03,.7,1.),(.03,.05+r,1.,.2)):
            b.vertical(x*k,-.3*k,lo*k,hi*k,r*p*k,('3f5c3a','55733f','6a8445')[i*5%3],r*q*k,n=7)
    x,d,z = vorn.crest(-7.)
    stehen(b,'Petersberg',(x,d-.4,z-.03*k),.26,.75,.84)
    # What is left of the keep on the Drachenfels.
    b = city_parts()
    b.add([(x*k,y*k,z*k) for y in (-.07,.07) for x,z in ((-.1,-.1),(.1,-.1),(.1,.2),(.06,.26),(.045,.2),(-.02,.31),(-.045,.44),(-.1,.4))],
          [tuple(range(8)),tuple(range(15,7,-1))]+[(i,i+8,(i+1)%8+8,(i+1)%8) for i in range(8)],'sandstone')
    for x,h,w in ((-.27,.13,.16),(.2,.1,.12),(-.17,.07,.1)):
        b.block(x*k,0.,h*.5*k-.05*k,w*k,.08*k,(h+.1)*k,'stone')
    b.add([((x-.02)*k,-.072*k,(z+.13)*k) for x,z in ((-.022,0.),(.022,0.),(.022,.07),(-.022,.07))],[(0,1,2,3)],'reveal')
    x,d,z = vorn.crest(3.5)
    stehen(b,'Drachenfels',(x,d-.3,z-.04*k),.22,.7)
    # Schloss Drachenburg on its terrace halfway up.
    b = city_parts()
    for x,w,h,t in ((0.,.3,.2,.16),(-.2,.16,.24,.14),(.19,.15,.17,.13)):
        b.block(x*k,0.,h*.5*k-.05*k,w*k,.18*k,(h+.1)*k,'sandstone')
        b.add([((x+i*w*.54)*k,y*k,h*k) for y in (-.1,.1) for i in (-1,1)]+[((x+i*w*.4)*k,0.,(h+t)*k) for i in (-1,1)],
              [(0,1,5,4),(3,2,4,5),(1,3,5),(2,0,4)],'slate')
    for x,r,h,t in ((.1,.045,.42,.2),(-.29,.034,.28,.15),(.27,.03,.22,.14)):
        b.vertical(x*k,-.06*k,-.05*k,h*k,r*k,'cream',n=8)
        b.vertical(x*k,-.06*k,h*k,(h+t)*k,r*1.35*k,'slate',.004*k,n=8)
    for x in (-.24,-.16,-.06,.03,.17,.22):
        b.add([((x+a*.018)*k,-.095*k,(.09+e*.035)*k) for a,e in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'honey')
    b.block(0.,-.02*k,-.09*k,.86*k,.3*k,.14*k,'stone')
    x,d,z = vorn.slope(2.75,.47)
    stehen(b,'Drachenburg',(x,d-.6,z+.02*k),.18,.8)
    # Löwenburg, Ölberg and the round keep of the Godesburg.
    for kamm,u,where,parts,haze in ((hinten,-4.6,'Löwenburg',((0.,.05,.2,'stone'),(.12,.09,.07,'stone')),.5),
                                    (hinten,-13.1,'Ölberg',((0.,.09,.09,'white'),(.05,.012,.3,'iron')),.5)):
        b = city_parts()
        for x,w,h,m in parts:
            b.block(x*k,0.,h*.5*k-.03*k,w*k,w*k,h*k+.06*k,m)
        x,d,z = kamm.crest(u)
        stehen(b,where,(x,d-.3,z),haze,.3)
    b = city_parts()
    b.vertical(0.,0.,-.1*k,.52*k,.105*k,'stone',.1*k,n=14)
    b.vertical(0.,0.,.5*k,.56*k,.118*k,'sandstone',n=14)
    for x,w,h in ((-.3,.36,.12),(.24,.26,.15),(.42,.16,.1)):
        b.block(x*k,0.,h*.5*k-.08*k,w*k,.12*k,(h+.16)*k,'sandstone')
    b.block(.24*k,-.02*k,.13*k,.2*k,.1*k,.1*k,'slate')
    for z in (.18,.34):
        b.block(0.,-.1*k,z*k,.02*k,.02*k,.05*k,'reveal')
    x,d,z = burg.crest(10.45)
    stehen(b,'Godesburg',(x,d-.4,z),.16,.8)


def rib(f, x, outline, width, mat):
    """Extrude a clockwise (d, z) section along the wall, for buttresses and lean-to roofs."""
    n = len(outline)
    f.shape([(x+s*width*.5,d,z) for s in (-1,1) for d,z in outline],
            [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],mat)


def finial(f, h, r=.05, cross=True):
    """Ball, shaft and cross or weathercock on the tip of a spire."""
    f.lump(0.,0.,r,r,r,r,'Gold',n=8,bands=4)
    f.tube((0.,0.,r),(0.,0.,h),r*.26,'Gold',n=5)
    if cross:
        f.box(0.,0.,h*.72,h*.44,r*.4,r*.4,'Gold')
        for s in (-1,1):
            f.box(s*h*.22,0.,h*.72,r*.4,r*.4,r*1.1,'Gold')
    else:
        f.prism([(-h*.2,h*.86),(h*.02,h*.8),(h*.22,h*.95),(h*.12,h*1.08),(-h*.02,h*.96),(-h*.16,h*1.1)],-.01,.02,'Gold')


def helm(f, r, h, n=8, phase=0., flare=.12, seams=True, mat='Schiefer'):
    """Steep faceted slate spire with a flared foot and lead hips. r is the apothem."""
    k = 1./cos(pi/n)
    rows = [(0.,(r+flare)*k),(flare*.95,(r+flare*.38)*k),(flare*2.6,r*.93*k),(h*.55,r*.44*k),(h,.018)]
    profile(f,rows,mat,n,phase+pi/n)
    profile(f,[(-.045,(r+flare)*k*.99),(0.,(r+flare)*k)],'Blei',n,phase+pi/n)
    if seams:
        for i in range(n):
            a = phase+(2*i+1)*pi/n
            for (z,p),(w,q) in zip(rows,rows[1:]):
                f.tube(radial(p,a,z),radial(q,a,w),.014,'Blei',n=4)


def gaube(f, w, h, depth, mat='Schiefer'):
    """Little gabled dormer on a spire or a church roof, facing outwards."""
    f.box(0.,depth*.5,h*.35,w,depth,h*.7,'Trachyt')
    panel(f,0.,-.006,h*.36,w*.56,h*.46,'Schatten')
    f.prism([(-w*.62,h*.68),(w*.62,h*.68),(0.,h*1.25)],-.03,depth+.03,mat)


def geschoss(f, w, h, n, glass=None, rows=1, lisene=.075, band='Tuffband'):
    """One tower storey: corner pilaster strips, n round openings and an arched corbel table."""
    for s in (-1,1):
        f.box(s*(w*.5-lisene*.5),-.018,h*.5,lisene,.036,h,band)
    frieze(f.child(z=h-.09),w-lisene*1.6,max(3,round(w/.15)))
    f.box(0.,-.028,h-.012,w+.07,.075,.036,'Trachyt')
    inner = w-lisene*2.4
    for j in range(rows):
        z = .09+j*(h-.26)/rows
        arcade(f.child(z=z),inner,(h-.26)/rows-.05,n,glass,band)


def faecher(f, r, glass):
    """Fan window of the aisles, a foiled half rose above a short sill."""
    def outline(k):
        rim = []
        for i in range(5):
            a = pi-i*pi/4
            x,z = r*.66*cos(a),r*.66*sin(a)
            for t in (.9,.3,-.3,-.9):
                rim.append((x+k*r*.42*cos(a+t),max(-.12*r,z+k*r*.42*sin(a+t))))
        return [(r*.62*k,-.62*r*k)]+[(x,z) for x,z in reversed(rim)]+[(-r*.62*k,-.62*r*k)]
    f.face([(x,-.012,z) for x,z in outline(1.32)],'Tuffband')
    f.face([(x,-.02,z) for x,z in outline(1.)],glass)


def vierungsturm(f):
    """Octagon above the crossing: a blind storey, a tall belfry and the great spire."""
    r, w = 1.02, 2*1.02*tan(pi/8)
    n, k = 8, 1./cos(pi/8)
    profile(f,[(2.9,r*k),(8.02,r*k)],'Tuff',n,pi/8)
    for i in (-1,0,1,2,3):
        s = spoke(f,r,i*pi/4)
        s.box(0.,-.02,4.24,w+.03,.05,.05,'Trachyt')
        for a in (-1,1):
            s.box(a*(w*.5-.045),-.02,6.05,.1,.045,3.85,'Tuffband')
        # The lower storey shows a blind arcade with one small light in the middle.
        for j in (-1,0,1):
            arch(s.child(j*.225,0.,4.6),.15,.62,.026,'Tuffband',fenster[1] if not j else 'Trachyt',n=6)
        for j in (-1.5,-.5,.5,1.5):
            colonnette(s,j*.225,-.035,4.6,.56,.018)
        frieze(s.child(z=5.62),w-.17,5)
        s.box(0.,-.032,5.7,w+.05,.085,.05,'Trachyt')
        # Coupled belfry openings under a wide relieving arch.
        arch(s.child(0.,0.,5.92),.62,1.06,.045,'Tuffband','Tuff',n=10,deep=True)
        for j in (-1,1):
            t = s.child(j*.15,-.014,5.95)
            arch(t,.22,.86,.03,'Trachyt','Schatten',n=8)
            for q in range(7):
                t.box(0.,-.02,.09+q*.115,.2,.03,.022,'Eiche')
        colonnette(s,0.,-.05,5.95,.84,.026,'Kalkweiß')
        s.child(0.,-.02,7.2).lump(0.,0.,0.,.05,.02,.05,'Schatten',n=8,bands=3)
        frieze(s.child(z=7.84),w-.17,5)
        s.box(0.,-.045,7.96,w+.09,.12,.075,'Tuffband')
    h = f.child(z=8.02)
    helm(h,1.03,4.2,8,flare=.15)
    for i in range(8):
        a = i*pi/4
        gaube(spoke(h,.86,a,.58),.2,.27,.2)
        if i%2:
            gaube(spoke(h,.6,a,1.72),.13,.19,.14)
    finial(h.child(z=4.18),.42,.062)


def ostturm(f, tall):
    """Square choir tower. Each storey opens wider than the one below."""
    a, w = .64, 1.28
    f.box(0.,0.,3.1,w,w,6.2,'Tuff')
    f.box(0.,0.,.1,w+.1,w+.1,.2,'Trachyt')
    for i in ((0,1,3) if tall else (0,1)):
        s = spoke(f,a,i*pi/2)
        for z,h,n,glass in ((.3,.95,2,'Trachyt'),(1.3,.95,3,'Trachyt'),(2.3,.86,3,fenster[0]),(3.2,.92,3,'Schatten'),
                            (4.16,.95,3,'Schatten'),(5.15,1.03,2,'Schatten')):
            geschoss(s.child(z=z),w,h,n,glass)
    h = f.child(z=6.2)
    for i in range(4):
        # Four gables turn the square into the octagon of the spire.
        s = spoke(h,a+.02,i*pi/2)
        s.prism([(-.56,0.),(.56,0.),(0.,.74)],-.01,.5,'Tuff')
        s.shape([(-.64,-.05,-.03),(0.,-.05,.82),(.64,-.05,-.03),(-.64,.62,-.03),(0.,.62,.82),(.64,.62,-.03)],
                [(0,1,4,3),(1,2,5,4)],'Schiefer')
        arch(s.child(0.,-.012,.12),.17,.2,.025,'Tuffband','Schatten',n=6)
    helm(h.child(z=.06),.6,3.05,8,flare=.05)
    finial(h.child(z=3.08),.3,.045,cross=False)


def westturm(f):
    """Slender octagonal stair turret beside the west front."""
    r, w = .335, 2*.335*tan(pi/8)
    k = 1./cos(pi/8)
    profile(f,[(0.,r*k),(4.92,r*k)],'Tuff',8,pi/8)
    profile(f,[(0.,(r+.05)*k),(.16,(r+.05)*k),(.2,r*k)],'Trachyt',8,pi/8)
    for i in range(-2,5):
        s = spoke(f,r,i*pi/4)
        for z,h in ((.2,1.05),(1.25,1.),(2.25,.95),(3.2,.82)):
            s.box(0.,-.014,z+h,w+.035,.05,.036,'Tuffband')
            frieze(s.child(z=z+h-.05),w-.03,3,drop=.05)
        if i in (0,1,2):
            panel(s,0.,-.012,(.75,1.75,2.7)[i],.05,.2,'Schatten')
        arch(s.child(z=4.16),w*.5,.4,.022,'Tuffband','Schatten',n=6)
        s.box(0.,-.02,4.9,w+.06,.07,.05,'Tuffband')
    helm(f.child(z=4.92),r,1.62,8,flare=.07)
    finial(f.child(z=6.52),.22,.034,cross=False)


def langhaus(f, rng):
    """Nave and north aisle, with some of the oldest flying buttresses in Germany."""
    f.box(2.75,0.,1.55,3.76,1.72,3.1,'Tuff')
    gable(f.child(2.75,0.,3.1),3.76,1.72,1.02,'Schiefer','Tuff',.07)
    f.box(2.75,0.,4.13,3.8,.06,.05,'Blei')
    f.box(2.72,-1.29,.68,3.7,.88,1.36,'Tuff')
    f.box(2.72,-1.3,.08,3.8,1.02,.16,'Trachyt')
    rib(f,2.72,[(-1.8,1.33),(-.85,1.98),(-.85,1.9),(-1.8,1.25)],3.76,'Schiefer')
    f.box(2.72,-1.8,1.29,3.8,.05,.05,'Blei')
    for j in range(5):
        x = 1.27+j*.735
        c = f.child(x,-.86)
        # Stepped clerestory: the arcade rises towards the middle of the bay.
        for i,h in ((-2,.2),(-1,.33),(0,.45),(1,.33),(2,.2)):
            arch(c.child(i*.122,0.,2.18),.085,h,.02,'Tuffband',pane(rng,True) if abs(i)<2 else 'Trachyt',n=6)
        for i in (-1.5,-.5,.5,1.5):
            colonnette(c,i*.122,-.03,2.18,.3+.1*(abs(i)<1),.012)
        c.box(0.,-.02,2.13,.68,.05,.035,'Tuffband')
        frieze(c.child(z=2.98),.66,5)
        a = f.child(x,-1.73)
        if j<4:
            faecher(a.child(z=.78),.185,pane(rng,True))
        frieze(a.child(z=1.22),.64,5)
        for s in ((-1,1) if j==4 else (-1,)):
            p = f.child(x+s*.3675)
            p.box(0.,-1.79,.8,.13,.2,1.6,'Tuff')
            p.box(0.,-1.8,.55,.155,.24,.05,'Tuffband')
            rib(p,0.,[(-1.93,1.58),(-1.66,1.86),(-1.66,1.58)],.17,'Trachyt')
            p.box(0.,-.89,2.5,.09,.08,1.,'Tuffband')
            arc = [(-1.74+.84*(1-cos(t)),1.52+.92*sin(t)) for t in (i*pi/12 for i in range(7))]
            rib(p,0.,arc+[(-.86,2.7),(-1.74,1.78)],.085,'Tuff')
            rib(p,0.,[(-1.76,1.78),(-.86,2.72),(-.86,2.68),(-1.76,1.72)],.12,'Trachyt')
    f.box(2.75,-.9,3.08,3.8,.09,.05,'Tuffband')


def nordportal(f):
    """The main door from the square, stepped round arches under a low gable."""
    p = f.child(4.21,-1.74)
    p.box(0.,-.1,.62,.7,.3,1.24,'Tuff')
    p.prism([(-.4,1.22),(.4,1.22),(0.,1.62)],-.27,.4,'Tuff')
    p.shape([(-.46,-.3,1.17),(0.,-.3,1.68),(.46,-.3,1.17),(-.46,.3,1.17),(0.,.3,1.68),(.46,.3,1.17)],[(0,1,4,3),(1,2,5,4)],'Schiefer')
    q = p.child(0.,-.25)
    for k,(w,h) in enumerate(((.5,.62),(.4,.6),(.3,.58))):
        arch(q.child(0.,-.004*k),w,h,.045,('Trachyt','Tuffband','Kalkweiß')[k],n=8,deep=True)
        for s in (-1,1):
            colonnette(q,s*(w*.5-.012),-.03,.1,h-.12,.016,('Basalt','Trachyt','Basalt')[k])
    arch(q.child(0.,-.016),.29,.56,0.,'Eiche','Eiche',n=8)
    for s in (-1,1):
        panel(q,s*.068,-.034,.34,.115,.48,'Schatten')
    for i in range(3):
        q.box(0.,-.1-.09*i,.09-.03*i,.8+.12*i,.2,.06,'Granit')


def querhaus(f, rng):
    """The north arm closes in five sides of a decagon."""
    f.box(0.,-1.35,1.55,1.9,1.9,3.1,'Tuff')
    f.box(0.,-1.35,.08,2.,2.,.16,'Trachyt')
    t = f.child(0.,-1.3,3.1,90.)
    gable(t,2.,1.9,1.04,'Schiefer','Tuff',.07)
    c = f.child(0.,-2.3)
    r, k = .95, 1./cos(pi/10)
    half = [radial(r*k,-pi/2+i*pi/5,0.) for i in range(6)]
    n = len(half)
    c.shape([(x,d,z) for z in (0.,2.86) for x,d,_ in half],[(i,i+1,n+i+1,n+i) for i in range(n-1)],'Tuff')
    e = 1.08
    c.shape([(x*e,d*e,2.84) for x,d,_ in half]+[(0.,.02,3.98)],[(i,i+1,n) for i in range(n-1)],'Schiefer')
    for i in range(1,n-1):
        x,d,_ = half[i]
        c.tube((x*e,d*e,2.85),(0.,.02,3.99),.014,'Blei',n=4)
    for i in range(5):
        s = spoke(c,r,(i-2)*pi/5)
        w = 2*r*tan(pi/10)
        s.box(0.,-.025,.08,w+.05,.07,.16,'Trachyt')
        for a in (-1,1):
            s.box(a*(w*.5-.03),-.014,1.5,.07,.04,2.7,'Tuffband')
        arch(s.child(z=.42),.24,.42,.03,'Tuffband',pane(rng,True),n=8)
        s.box(0.,-.026,1.2,w+.03,.065,.045,'Tuffband')
        arch(s.child(z=1.42),.27,.62,.036,'Tuffband',pane(rng,True),n=8,deep=True)
        for a in (-1,1):
            colonnette(s,a*.19,-.04,1.42,.6,.017)
        frieze(s.child(z=2.66),w-.08,4)
        s.box(0.,-.035,2.82,w+.07,.1,.06,'Tuffband')
    # Gable over the conch, with three stepped niches.
    g = f.child(0.,-2.31)
    for i,(z,h) in enumerate(((3.35,.12),(3.42,.24),(3.35,.12))):
        arch(g.child((i-1)*.2,0.,z),.12,h,.024,'Tuffband','Schatten',n=6)


def chor(f, rng):
    """Long choir and the rounded apse with its dwarf gallery."""
    f.box(-2.9,0.,1.55,4.1,1.72,3.1,'Tuff')
    gable(f.child(-2.9,0.,3.1),4.1,1.72,1.02,'Schiefer','Tuff',.07)
    f.box(-2.9,0.,4.13,4.1,.06,.05,'Blei')
    for x in (-1.35,-2.15):
        c = f.child(x,-.86)
        arch(c.child(z=.55),.24,.55,.03,'Tuffband',pane(rng,True),n=8)
        arch(c.child(z=1.75),.28,.65,.036,'Tuffband',pane(rng,True),n=8)
        frieze(c.child(z=2.98),.74,6)
    a = f.child(-4.95,0.)
    r = .98
    rows = [(0.,r+.07),(.24,r+.07),(.28,r),(2.3,r),(2.3,r-.13),(2.8,r-.13),(2.8,r+.08),(2.88,r+.1)]
    profile(a,rows,'Tuff',28)
    profile(a,[(2.86,r+.11),(3.78,.05)],'Schiefer',28)
    for z in (1.24,2.28):
        profile(a,[(z-.03,r+.005),(z-.02,r+.05),(z+.025,r+.05),(z+.035,r+.005)],'Tuffband',28)
    for i in range(-6,2):
        s = spoke(a,r,(i+.5)*pi/9)
        arch(s.child(z=.42),.24,.52,.026,'Tuffband','Trachyt',n=6)
        arch(s.child(z=1.36),.2,.58,.03,'Tuffband',pane(rng,True) if i%2 else 'Trachyt',n=6)
        for z,h in ((.42,.5),(1.36,.56)):
            colonnette(spoke(a,r+.03,i*pi/9),0.,0.,z,h,.02)
    for i in range(-12,4):
        t = (i+.5)*pi/18
        arch(spoke(a,r+.012,t,2.36),.115,.24,.024,'Tuffband',n=5)
        colonnette(spoke(a,r,i*pi/18),0.,0.,2.34,.25,.013,'Kalkweiß')


def westwerk(f, rng):
    """West block with a tall window between the stair turrets."""
    f.box(5.08,0.,1.62,1.02,2.12,3.24,'Tuff')
    f.box(5.08,0.,.09,1.14,2.24,.18,'Trachyt')
    gable(f.child(5.1,0.,3.24),1.02,2.12,1.18,'Schiefer','Tuff',.07)
    w = f.child(5.59,0.,turn=90.)
    arch(w.child(z=1.12),.62,1.16,.075,'Tuffband',fenster[5],n=12,deep=True)
    for x in (-.105,.105):
        w.tube((x,-.03,1.12),(x,-.03,2.42),.02,'Tuffband',n=5)
    for x in (-.155,.155):
        w.lump(x,-.02,2.36,.062,.02,.062,'Tuffband',n=8,bands=3)
    w.box(0.,-.03,1.05,1.3,.07,.05,'Tuffband')
    arch(w.child(z=.08),.36,.42,.05,'Trachyt','Eiche',n=8,deep=True)
    frieze(w.child(z=3.02),1.34,9)
    w.box(0.,-.035,3.16,1.4,.09,.06,'Tuffband')
    for i,h in ((-1,.16),(0,.3),(1,.16)):
        arch(w.child(i*.21,0.,3.42),.12,h,.024,'Tuffband','Schatten',n=6)
    for s in (-1,1):
        westturm(f.child(5.22,1.1*s))


def muenster():
    """Local x runs west along the nave. The north side faces the square and the evening sun."""
    f, rng = Frame('Bonner Münster',-2.4,1.2,0.,-38.), Random(11)
    langhaus(f,rng)
    nordportal(f)
    querhaus(f,rng)
    chor(f,rng)
    westwerk(f,rng)
    vierungsturm(f)
    ostturm(f.child(-3.3,-1.42),True)
    ostturm(f.child(-3.3,1.42),False)
    for x in (1.6,2.6,3.6):
        gaube(f.child(x,-.62,3.4),.16,.22,.3)
    for x,d,z in ((1.6,-1.95,.62),(3.2,-1.95,.62),(4.05,-2.12,.95),(-.62,-3.35,.6)):
        # Lanterns beside the doors and the stations of the cross.
        f.box(x,d+.02,z,.05,.05,.1,fenster[5])
    for at,to,watts,size in (((1.8,-5.4,.8),(2.2,-.9,2.2),42.,.5),((-1.9,-6.,.8),(-.6,-1.,4.4),58.,.5),
                             ((-5.8,-4.6,.8),(-3.4,-1.4,4.),52.,.5),((8.6,-1.9,.8),(5.4,0.,2.6),42.,.5),
                             ((2.7,-1.7,2.1),(.3,0.,6.4),30.,.25),((-1.3,-3.2,3.6),(0.,0.,7.),26.,.25),
                             ((2.3,.3,4.5),(0.,0.,8.8),22.,.25),((-1.9,-.9,4.6),(-3.3,-1.4,5.6),9.,.2),
                             ((-4.3,-3.2,.7),(-4.95,0.,2.),14.,.3)):
        strahler(f,'Münster • Strahler',at,to,watts,size)


def sash(f, x, z, w, h, glass, trim=.035, hood=0., cross=1, mat='Kalkweiß'):
    """Framed casement on a wall plane, with a sill and an optional moulded head."""
    panel(f,x,-.006,z,w+2*trim,h+2*trim,mat)
    panel(f,x,-.014,z,w,h,glass)
    panel(f,x,-.02,z,.016,h,mat)
    for j in range(cross):
        panel(f,x,-.021,z+h*((j+1)/(cross+1)-.5+.12*(cross==1)),w,.014,mat)
    f.box(x,-.025,z-h*.5-trim,w+2.6*trim,.05,.026,mat)
    if hood:
        f.box(x,-.03,z+h*.5+trim+.02,w+3.*trim,.06,hood,mat)


def mansarde(f, w, depth, low, high, inset, mat, trim='Kalkweiß'):
    """French roof on a w by depth block, eaves at z=0."""
    a, b, c = w*.5+.05, depth*.5+.05, .06
    ring = lambda k,z: [(s*(a-k),t*(b-k),z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    f.shape(ring(0.,0.)+ring(inset,low),[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],mat)
    e = f.child(z=low)
    f.box(0.,0.,low,2*(a-inset)+.05,2*(b-inset)+.05,.045,'Blei')
    hip(e.child(z=.02),2*(a-inset)+.02,2*(b-inset)+.02,high-low,mat)
    f.box(0.,0.,-.03,2*a+.05,2*b+.05,.075,trim)


def lukarne(f, w, h, glass, depth=.4, mat='Dachschiefer', wall='Kalkweiß', bow=True):
    """Dormer window with a segmental or straight lead roof."""
    f.box(0.,depth*.5,h*.5,w,depth,h,wall)
    panel(f,0.,-.008,h*.48,w*.64,h*.68,glass)
    panel(f,0.,-.014,h*.48,.014,h*.68,wall)
    top = [(w*.62*cos(t),h*.96+w*(.3 if bow else .02)*sin(t)) for t in (i*pi/6 for i in range(7))]
    f.prism(top,-.05,depth+.05,mat)


def esse(f, h, w=.17, mat='Altziegel'):
    """Chimney stack with a stone cap and two pots."""
    f.box(0.,0.,h*.5,w,w*1.25,h,mat)
    f.box(0.,0.,h,w*1.3,w*1.5,.045,'Trachyt')
    for s in (-1,1):
        f.tube((0.,s*w*.32,h),(0.,s*w*.32,h+.12),w*.2,'Altziegel',n=6)


def postamt():
    """The Fürstenberg palace of 1715, now the post office behind Beethoven."""
    f, rng = Frame('Fürstenbergisches Palais',6.95,-1.9,0.,-34.), Random(3)
    L, D, H, n = 6.3, 2.5, 2.3, 13
    f.box(0.,D*.5,H*.5,L,D,H,'Postgelb')
    f.box(0.,D*.5,.05,L+.08,D+.08,.1,'Granit')
    f.box(0.,-.02,H*.5,1.56,.24,H,'Postgelb')
    for z,h,w in ((.885,.05,.05),(1.665,.035,.035),(H-.05,.1,.11)):
        f.box(0.,D*.5,z,L+w,D+w,h,'Kalkweiß')
        f.box(0.,-.02,z,1.56+w,.24+w,h+.004,'Kalkweiß')
    side = f.child(L*.5,D*.5,turn=90.)
    for s,wide,count,out in ((f,L,n,0.),(side,D,5,0.)):
        for q in (-1,1):
            s.box(q*(wide*.5-.05),-.012,H*.5,.13,.04,H,'Kalkweiß')
        for i in range(count):
            x = (i-(count-1)*.5)*.46
            v = s.child(0.,-.14) if s is f and abs(i-6)<2 else s
            if s is f and i==6:
                continue
            sash(v,x,.5,.2,.42,pane(rng,True),hood=.03)
            sash(v,x,1.27,.21,.5,pane(rng,True),hood=.045)
            sash(v,x,1.94,.19,.3,pane(rng,True),trim=.028)
    v = f.child(0.,-.14)
    for q in (-1.5,-.5,.5,1.5):
        v.box(q*.485,-.02,1.57,.085,.05,1.36,'Kalkweiß')
        v.box(q*.485,-.03,2.2,.12,.07,.05,'Kalkweiß')
    arch(v.child(z=.1),.3,.44,.05,'Kalkweiß','Eiche',n=8,deep=True)
    sash(v,0.,1.27,.22,.56,fenster[5],hood=.05)
    sash(v,0.,1.94,.19,.3,fenster[3],trim=.028)
    v.box(0.,-.17,.93,1.1,.36,.06,'Kalkweiß')
    for q in (-1,1):
        colonnette(v,q*.42,-.27,.0,.9,.04,'Kalkweiß')
    for q in range(-7,8):
        v.box(q*.075,-.33,1.05,.014,.014,.2,'Gusseisen')
    v.box(0.,-.33,1.155,1.1,.03,.02,'Gusseisen')
    v.prism([(-.88,2.32),(.88,2.32),(0.,2.84)],-.06,1.2,'Kalkweiß')
    v.prism([(-.66,2.37),(.66,2.37),(0.,2.76)],-.075,.02,'Postgelb')
    v.shape([(-.95,-.1,2.31),(0.,-.1,2.9),(.95,-.1,2.31),(-.95,1.3,2.31),(0.,1.3,2.9),(.95,1.3,2.31)],
            [(0,1,4,3),(1,2,5,4)],'Dachschiefer')
    v.lump(0.,-.09,2.52,.13,.03,.13,'Gold',n=8,bands=4)
    for q in (-1,1):
        v.lump(q*.2,-.085,2.48,.1,.03,.07,'Kalkweiß',n=7,bands=3)
    r = f.child(0.,D*.5,H+.02)
    mansarde(r,L,D,.56,.86,.24,'Dachschiefer')
    for i in range(n-1):
        if abs(i-5.5)>1.6 and i%2==(i>5):
            lukarne(r.child((i-5.5)*.46,-D*.5+.02,.07),.27,.36,pane(rng,True))
    for i in (-1,0,1):
        lukarne(r.child(L*.5-.02,i*.7,.07,90.),.25,.34,pane(rng,True))
    for x,d in ((-2.4,.25),(-1.,.3),(1.1,.3),(2.35,.25)):
        esse(r.child(x,d,.5),.56)
    for q in (-1,1):
        # Post horns glow above the ground floor windows.
        f.box(q*2.06,-.035,.96,.5,.03,.07,fenster[5])
    for x in (-1.75,1.75):
        strahler(f,'Palais • Strahler',(x,-2.4,.15),(x*.8,0.,1.5),30.,.4,'ffca86')


def beethoven():
    """Hähnel's bronze of 1845 on its tall granite pedestal."""
    f = Frame('Beethoven',4.75,-4.7,0.,-24.)
    for w,z in ((1.3,.045),(1.06,.12),(.84,.19)):
        f.box(0.,0.,z,w,w,.09,'Granit')
    f.box(0.,0.,.33,.56,.56,.2,'Trachyt')
    f.box(0.,0.,.68,.43,.43,.56,'Granit')
    for z,w in ((.43,.53),(.97,.52),(1.02,.46)):
        f.box(0.,0.,z,w,w,.05,'Trachyt')
    for i in range(4):
        s = spoke(f,.216,i*pi/2)
        panel(s,0.,-.006,.7,.27,.36,'Bronze')
        s.lump(-.03,-.012,.7,.05,.014,.12,'Bronze',n=6,bands=3)
    b = f.child(z=1.045,turn=-8.)
    for s in (-1,1):
        b.tube((s*.05+.01*s,-.02*s,0.),(s*.045,0.,.3),.034,'Bronze',.045,n=6)
        b.box(s*.06,-.045,.015,.06,.12,.035,'Bronze')
    profile(b.child(0.,.04),[(.1,.13),(.3,.125),(.5,.13),(.62,.105),(.67,.05)],'Bronze',9)
    b.tube((0.,-.02,.3),(0.,-.02,.62),.085,'Bronze',.095,n=8)
    b.line([(-.12,-.01,.6),(-.15,-.08,.44),(-.06,-.15,.42)],.031,'Bronze')
    b.line([(.12,-.01,.6),(.17,-.03,.42),(.12,-.12,.33)],.031,'Bronze')
    b.box(-.03,-.17,.42,.1,.02,.13,'Bronze')
    b.lump(0.,-.03,.76,.062,.066,.08,'Bronze',n=8,bands=4)
    b.lump(0.,.01,.78,.08,.075,.075,'Bronze',Random(5),n=8,bands=4)
    for i in range(4):
        s = spoke(f,.92,i*pi/2)
        for x in range(-6,7):
            s.tube((x*.15,0.,0.),(x*.15,0.,.21),.009,'Gusseisen',n=4)
        s.box(0.,0.,.2,1.84,.016,.016,'Gusseisen')
        s.box(0.,0.,.07,1.84,.016,.016,'Gusseisen')
        colonnette(s,.92,0.,0.,.26,.025,'Gusseisen')
    strahler(f,'Beethoven • Strahler',(-1.2,-1.5,.4),(0.,0.,1.3),9.,.2,'ffd09a')


for name, tone in (('Tuch rot','c4473d'),('Tuch grün','3f7365'),('Tuch gelb','efc163'),('Tuch creme','fbeed2'),('Tuch blau','4c7396')):
    surface(name,tone,.82)
surface('Glühlampen','ffc873',.4,glow=3.2)


def sonnenschirm(f, r, cloth, n=8):
    f.tube((0.,0.,0.),(0.,0.,.5),.012,'Gusseisen',n=5)
    rim = [radial(r,(i+.5)*2*pi/n,.4) for i in range(n)]
    f.shape(rim+[(0.,0.,.54)],[(i,(i+1)%n,n) for i in range(n)]+[((i+1)%n,i,n) for i in range(n)],cloth)
    f.shape(rim+[(x,d,z-.045) for x,d,z in rim],[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)],cloth)


def cafe(f, nx, nd, cloth, rng, light=True):
    """Tables, chairs and parasols on a small terrace."""
    for j in range(nd):
        for i in range(nx):
            t = f.child((i-(nx-1)*.5)*.86+rng.uniform(-.08,.08),j*.8+rng.uniform(-.06,.06),0.,rng.uniform(-30,30))
            t.tube((0.,0.,0.),(0.,0.,.125),.012,'Gusseisen',n=5)
            t.tube((0.,0.,.122),(0.,0.,.135),.1,'Kalkweiß',n=8)
            for k in range(rng.choice((2,3,4))):
                c = spoke(t,.19,k*pi/2+.4)
                c.box(0.,0.,.075,.08,.08,.014,'Eiche')
                c.box(0.,-.038,.13,.08,.012,.1,'Eiche')
                for q in (-1,1):
                    c.box(q*.033,0.,.037,.01,.07,.075,'Gusseisen')
                if rng.random()<.55:
                    sitz(c,rng)
            if (i+j)%2==0 or rng.random()<.4:
                sonnenschirm(t,.4,cloth)
    if light:
        f.light('Café',(0.,(nd-1)*.4,.42),1.1+.5*nx,.3,'ffb45e')


kleidung = ('a5483f','355a78','d9b46a','ece2cf','536b4d','7b4f63','2f3645','c77d4d','8fa7b4')
for tone in kleidung:
    surface('Stoff '+tone,tone,.85)
for i,tone in enumerate(('e3b08c','c98f68','8a5a40')):
    surface('Haut %d'%i,tone,.7)
for i,tone in enumerate(('3b2a22','6b4a2f','c9a067','8d8a86')):
    surface('Haar %d'%i,tone,.8)


def sitz(f, rng):
    """A guest on a café chair, facing the table."""
    coat = 'Stoff '+rng.choice(kleidung)
    f.box(0.,-.004,.15,.075,.05,.12,coat)
    f.box(0.,.045,.095,.07,.1,.035,'Stoff 2f3645')
    f.lump(0.,0.,.238,.028,.03,.034,'Haut %d'%rng.randrange(3),n=6,bands=3)
    f.lump(0.,-.006,.25,.031,.032,.028,'Haar %d'%rng.randrange(4),n=6,bands=3)


def mensch(f, rng, h=.28):
    """A walking figure, facing local -d."""
    coat, k = 'Stoff '+rng.choice(kleidung), h/.28
    step = rng.uniform(.015,.045)*k
    for s in (-1,1):
        f.tube((s*.018*k,s*step,0.),(s*.016*k,0.,.13*k),.014*k,'Stoff 2f3645' if rng.random()<.7 else 'Eiche',.018*k,n=4)
    f.tube((0.,0.,.11*k),(0.,0.,.232*k),.036*k,coat,.03*k,n=6)
    for s in (-1,1):
        f.tube((s*.036*k,0.,.222*k),(s*.043*k,-s*step*.9,.12*k),.011*k,coat,n=3)
    f.lump(0.,-.002,.258*k,.02*k,.022*k,.028*k,'Haut %d'%rng.randrange(3),n=6,bands=2)
    f.lump(0.,.005,.268*k,.024*k,.023*k,.022*k,'Haar %d'%rng.randrange(4),n=6,bands=2)


def rad(f, tone, rider=None):
    """City bicycle along local x, leaning on nothing but its stand."""
    for x in (-.085,.085):
        rim = [(x+.058*cos(t),0.,.058+.058*sin(t)) for t in (i*pi/4 for i in range(9))]
        f.line(rim,.0055,'Gusseisen',n=3)
    for a,b in (((-.085,0.,.058),(-.03,0.,.14)),((-.03,0.,.14),(.06,0.,.145)),((-.012,0.,.062),(.06,0.,.145)),
                ((-.012,0.,.062),(-.035,0.,.16)),((-.085,0.,.058),(-.012,0.,.062)),((.085,0.,.058),(.055,0.,.175))):
        f.tube(a,b,.0065,tone,n=3)
    f.box(-.036,0.,.165,.05,.024,.012,'Eiche')
    f.box(.052,0.,.177,.012,.085,.01,'Gusseisen')
    if rider:
        r = f.child(-.02,0.,.165)
        coat = 'Stoff '+rider.choice(kleidung)
        r.tube((-.01,0.,0.),(.03,0.,.115),.032,coat,.028,n=6)
        r.lump(.042,0.,.145,.021,.021,.026,'Haut 0',n=6,bands=3)
        r.lump(.036,0.,.155,.024,.024,.021,'Haar %d'%rider.randrange(4),n=6,bands=3)
        for s in (-1,1):
            r.line([(0.,s*.02,0.),(.045,s*.024,-.045),(.01,s*.022,-.11-.02*s)],.013,'Stoff 2f3645',n=4)
            r.tube((.025,s*.03,.1),(.075,s*.036,.02),.009,coat,n=4)


def stand(f, cloth, rng, w=.95):
    """Market stall under a striped awning, crates of fruit and flowers in front."""
    for x in (-1,1):
        for d,h in ((-.3,.44),(.28,.46)):
            f.tube((x*w*.48,d,0.),(x*w*.48,d,h),.012,'Eiche',n=4)
    n = 8
    for i in range(n):
        x0,x1 = (i/n-.5)*w*1.06,((i+1)/n-.5)*w*1.06
        mat = cloth if i%2 else 'Tuch creme'
        f.shape([(x0,-.38,.4),(x1,-.38,.4),(x1,0.,.64),(x0,0.,.64),(x1,.34,.42),(x0,.34,.42),
                 (x0,-.38,.35),(x1,-.38,.35),(x0,.34,.37),(x1,.34,.37)],
                [(0,1,2,3),(3,2,4,5),(6,7,1,0),(5,4,9,8)],mat)
    f.box(0.,-.1,.15,w*.92,.3,.03,'Eiche')
    f.box(0.,-.1,.08,w*.88,.25,.13,cloth)
    for i in range(6):
        x = (i-2.5)*w*.15
        f.box(x,-.13,.18,w*.13,.22,.045,'Eiche')
        fruit = rng.choice(('b7413a','e08b2f','7f9a3d','efc163','8d4a68','d8d2c0'))
        for k in range(3):
            f.lump(x+rng.uniform(-.02,.02),-.19+k*.06,.21,w*.055,.045,.026,fruit,n=5,bands=2)
    mensch(f.child(rng.uniform(-.2,.2),.12),rng)
    f.lump(0.,-.05,.4,.03,.03,.035,'Glühlampen',n=6,bands=3)


def fensterreihen(f, w, rows, n, rng, size=(.17,.34), trim=.028, skip=(), mat='Kalkweiß'):
    """Rows of simple framed windows for buildings in the second line. rows lists (centre, height)."""
    for z,h in rows:
        for i in range(n):
            if i in skip:
                continue
            x = ((i+.5)/n-.5)*w
            panel(f,x,-.006,z,size[0]+2*trim,h+2*trim,mat)
            panel(f,x,-.013,z,size[0],h,pane(rng))
            panel(f,x,-.018,z,.013,h,mat)
            panel(f,x,-.019,z+h*.16,size[0],.012,mat)


def laterne_haube(f, w, h, mat='Schiefer'):
    """Curved helm and open lantern of the palace towers. w is the width of the tower."""
    a = w*.5
    q = lambda r,z: (z,r*sqrt(2.))
    profile(f,[q(a+.09,-.03),q(a+.09,.02),q(a*.9,.09*h),q(a*.66,.24*h),q(a*.5,.4*h),q(a*.44,.52*h),q(a*.44,.55*h)],mat,4,pi/4)
    r = a*.36
    f.box(0.,0.,.56*h,2.4*r,2.4*r,.05,'Kalkweiß')
    for i in range(8):
        x,d,_ = radial(r,i*pi/4)
        f.tube((x,d,.56*h),(x,d,.76*h),.022,'Kalkweiß',n=5)
    f.lump(0.,0.,.65*h,r*.4,r*.4,.05*h,'Glühlampen',n=6,bands=3)
    profile(f,[(.75*h,r*1.35),(.77*h,r*1.4),(.8*h,r*1.2),(.85*h,r*.95),(.9*h,r*.35),(.93*h,r*.16),(h,.012)],mat,8)
    f.lump(0.,0.,h,.035,.035,.045,'Gold',n=6,bands=3)
    f.tube((0.,0.,h),(0.,0.,h+.2),.009,'Gold',n=4)


def schlossturm(f, h, rng, w=1.95):
    f.box(0.,0.,h*.5,w,w,h,'Schlossgelb')
    f.box(0.,0.,.12,w+.08,w+.08,.24,'Trachyt')
    for z in (.98,1.75,h-.72,h-.03):
        f.box(0.,0.,z,w+.07,w+.07,.05+.05*(z>h-.1),'Kalkweiß')
    for i in (0,1,3):
        s = spoke(f,w*.5,i*pi/2)
        for q in (-1,1):
            s.box(q*(w*.5-.07),-.012,h*.5,.14,.03,h,'Kalkweiß')
        fensterreihen(s,w*.8,((.6,.42),(1.38,.42),(2.16,.42),(h-.36,.36)),3,rng,(.18,.34))
    laterne_haube(f.child(z=h),w,2.05)


def fluegel(f, L, h, rows, n, rng, depth=1.9, dormers=0, rise=.72):
    """A plain palace wing. Its slate roof carries pedimented dormers."""
    f.box(0.,depth*.5,h*.5,L,depth,h,'Schlossgelb')
    f.box(0.,depth*.5,.12,L+.04,depth+.06,.24,'Trachyt')
    f.box(0.,depth*.5,h-.03,L+.05,depth+.14,.09,'Kalkweiß')
    f.box(0.,depth*.5,.96,L+.03,depth+.05,.04,'Kalkweiß')
    fensterreihen(f,L-.3,rows,n,rng)
    r = f.child(0.,depth*.5,h+.015)
    gable(r,L,depth,rise,'Schiefer','Schlossgelb',.06)
    for i in range(dormers):
        lukarne(r.child(((i+.5)/dormers-.5)*(L-.6),-depth*.36,.13),.2,.27,pane(rng),bow=False)
    m = max(2,round(L/3.))
    for i in range(m):
        esse(r.child(((i+.5)/m-.5)*(L-1.),.12,.42),.5,.14,'Kalkweiß')


def schloss():
    """Electoral palace, now the university. Two of its four towers look out either side of the Münster."""
    rng = Random(27)
    z = boden(-2.,18.)-.3
    u = Frame('Kurfürstliches Schloss',-2.75,19.6,z,-3.)
    fluegel(u,11.6,2.62,((.6,.4),(1.38,.42),(2.12,.36)),26,rng,dormers=9)
    for s in (-1,1):
        schlossturm(u.child(s*6.65,.75),3.62,rng)
        schlossturm(u.child(s*6.3,6.6,-.7),3.62,rng)
    fluegel(u.child(0.,5.7,-.7),10.6,2.62,((2.12,.36),),24,rng,dormers=0)
    # The gallery runs down to the Rhine and ends in the Koblenzer Tor.
    g = u.child(-14.1,1.3,-.35,3.)
    fluegel(g,12.6,1.95,((.58,.4),(1.38,.42)),27,rng,1.5,dormers=8,rise=.6)
    t = u.child(-21.6,1.1,-.55,3.)
    t.box(0.,.8,1.5,2.7,1.8,3.,'Schlossgelb')
    for q in (-1,0,1):
        arch(t.child(q*.8,-.11,.02),.56,.85,.06,'Kalkweiß','Schatten',n=8,deep=True)
    fensterreihen(t.child(0.,-.105),2.3,((1.9,.44),(2.55,.3)),5,rng)
    for w,h in ((2.8,1.42),(2.8,2.98)):
        t.box(0.,.8,h,w,1.94,.09,'Kalkweiß')
    for q in (-1,1):
        t.box(q*1.28,-.12,1.5,.16,.06,3.,'Kalkweiß')
    t.prism([(-.75,3.02),(.75,3.02),(0.,3.5)],-.16,.5,'Kalkweiß')
    mansarde(t.child(0.,.8,3.02),2.7,1.8,.5,.72,.22,'Dachschiefer')
    b = t.child(0.,-.1,3.5)
    b.tube((0.,0.,0.),(0.,0.,.16),.07,'Gold',.05,n=7)
    b.tube((0.,0.,.14),(0.,0.,.42),.06,'Gold',.04,n=7)
    b.lump(0.,0.,.47,.045,.045,.05,'Gold',n=7,bands=4)
    for s in (-1,1):
        b.shape([(0.,.02,.36),(s*.2,.06,.5),(s*.16,.06,.24)],[(0,1,2),(2,1,0)],'Gold')
    for x,p in ((-7.6,34.),(-4.6,24.),(4.4,24.),(7.8,34.),(-14.,24.),(-21.,26.)):
        strahler(u,'Schloss • Strahler',(x,-2.8,.2),(x*.98,0.,1.7),p,.4,'ffd08c')


def decke(name, x0, x1, d0, d1, mat, lift=.03, step=.7, inside=None, flat=None):
    """Lay a continuous surface on the terrain, or at one height."""
    nx, nd = max(1,round((x1-x0)/step)), max(1,round((d1-d0)/step))
    vs = [(x0+(x1-x0)*i/nx,d0+(d1-d0)*j/nd) for j in range(nd+1) for i in range(nx+1)]
    fs = [(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nd) for i in range(nx)]
    if inside:
        fs = [q for q in fs if all(inside(*vs[k]) for k in q)]
    used = sorted({k for q in fs for k in q})
    at = {k:i for i,k in enumerate(used)}
    return mesh(name,[xyz(*vs[k],boden(*vs[k])+lift if flat is None else flat) for k in used],[tuple(at[k] for k in q) for q in fs],mat,True)


def weg(name, points, width, mat, lift=.05, step=.7):
    """A path of constant width draped over the terrain."""
    line = [points[0]]
    for a,b in zip(points,points[1:]):
        n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/step))
        line += [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n+1)]
    vs = []
    for i,(x,d) in enumerate(line):
        a,b = line[max(0,i-1)],line[min(len(line)-1,i+1)]
        l = hypot(b[0]-a[0],b[1]-a[1])
        u,v = (b[1]-a[1])/l*width*.5,-(b[0]-a[0])/l*width*.5
        for s in (-1,0,1):
            vs.append(xyz(x+s*u,d+s*v,boden(x+s*u,d+s*v)+lift))
    mesh(name,vs,[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(len(line)-1) for j in (0,1)],mat,True)


def museum(x, d):
    """Akademisches Kunstmuseum, a white temple front with the old anatomy theatre behind."""
    rng = Random(4)
    f = Frame('Akademisches Kunstmuseum',x,d,boden(x,d-1.)-.15,-12.)
    f.box(0.,.9,.75,3.6,1.7,1.5,'Kalkweiß')
    f.box(0.,.9,1.52,3.75,1.85,.09,'Trachyt')
    hip(f.child(0.,.9,1.56),3.7,1.8,.42,'Dachschiefer')
    fensterreihen(f,3.4,((.78,.5),),9,rng,(.16,.4),skip=(3,4,5))
    f.box(0.,-.1,.75,1.15,.5,1.5,'Kalkweiß')
    for i in range(4):
        colonnette(f,(i-1.5)*.3,-.42,.12,1.2,.045,'Kalkweiß')
    f.box(0.,-.3,1.42,1.2,.4,.14,'Kalkweiß')
    f.prism([(-.64,1.5),(.64,1.5),(0.,1.8)],-.5,.8,'Kalkweiß')
    f.box(0.,-.45,.07,1.4,.4,.14,'Trachyt')
    r = f.child(-1.2,2.6)
    profile(r,[(0.,.85),(1.75,.85),(1.75,.93),(1.84,.93)],'Kalkweiß',18)
    profile(r,[(1.84,.9),(2.05,.75),(2.2,.45),(2.27,0.05)],'Dachschiefer',18)


def poppelsdorf(x, d):
    """Poppelsdorfer Schloss at the end of its chestnut avenue."""
    rng = Random(14)
    f = Frame('Poppelsdorfer Schloss',x,d,boden(x,d-1.)-.2,-20.)
    f.box(0.,1.,1.,6.4,1.8,2.,'Schlossgelb')
    f.box(0.,1.,2.,6.5,1.95,.09,'Kalkweiß')
    fensterreihen(f,6.,((.6,.42),(1.45,.4)),13,rng,skip=(6,))
    mansarde(f.child(0.,1.,2.03),6.4,1.8,.42,.62,.2,'Dachschiefer')
    for q,w,h in ((0.,1.3,2.75),(-2.8,.95,2.35),(2.8,.95,2.35)):
        p = f.child(q,-.18)
        p.box(0.,1.1,h*.5,w,2.2,h,'Schlossgelb')
        p.box(0.,1.1,h,w+.12,2.3,.09,'Kalkweiß')
        fensterreihen(p,w-.2,((.62,.44),(1.45,.42)),3 if w>1. else 2,rng)
        profile(p.child(0.,1.1,h),[(0.,w*.78),(.2,w*.62),(.5,w*.48),(.72,w*.25),(.8,.06),(1.1,.012)],'Dachschiefer',4,pi/4)
        p.lump(0.,1.1,h+1.12,.04,.04,.05,'Gold',n=6,bands=3)
    strahler(f,'Poppelsdorf • Strahler',(0.,-3.2,.3),(0.,0.,1.4),42.,.4,'ffd08c')


def kreuzkirche(x, d):
    """Neo-Gothic brick church on Kaiserplatz with a slim slate spire."""
    rng = Random(8)
    f = Frame('Kreuzkirche',x,d,boden(x,d-1.)-.2,-28.)
    f.box(0.,2.6,1.15,1.7,4.2,2.3,'Backstein')
    c = f.child(0.,2.6,2.3,90.)
    gable(c,4.2,1.7,1.25,'Schiefer','Backstein',.06)
    for i in range(5):
        for s in (-1,1):
            f.box(s*.88,.9+i*.85,.95,.14,.12,1.9,'Backstein')
        if i<4:
            arch(f.child(.85,1.32+i*.85,.62,90.),.26,.84,.04,'Trachyt',pane(rng),n=6)
    f.box(0.,0.,2.1,1.12,1.12,4.2,'Backstein')
    for z in (1.35,2.6,4.18):
        f.box(0.,0.,z,1.2,1.2,.06,'Trachyt')
    for i in (0,1,3):
        s = spoke(f,.56,i*pi/2)
        for q in (-1,1):
            s.box(q*.5,-.05,1.6,.16,.14,3.2,'Backstein')
        arch(s.child(z=2.9),.34,.72,.045,'Trachyt','Schatten',n=7)
        arch(s.child(z=1.55),.22,.5,.035,'Trachyt',pane(rng),n=7)
        s.prism([(-.5,4.2),(.5,4.2),(0.,4.95)],-.03,.3,'Backstein')
    for i in range(4):
        p = f.child(*radial(.72,pi/4+i*pi/2,4.2))
        helm(p,.09,.62,6,flare=.02,seams=False)
    helm(f.child(z=4.35),.5,3.7,8,flare=.04)
    finial(f.child(z=8.03),.3,.045)
    arch(f.child(0.,-.56,.05),.4,.55,.05,'Trachyt','Eiche',n=7,deep=True)
    strahler(f,'Kreuzkirche • Strahler',(-1.8,-3.2,.4),(0.,0.,3.2),34.,.4,'ffc98a')


city_bond(surface('Backstein','c98a6c',.75,texture=('9c6048',(5.,6.,7.),.012)),course=.05)


surface('Turmglas','7ea9c9',.17,.55,texture=('4f7795',(2.,2.,3.),.002))
city_bond(material('Turmglas'),course=.15)
surface('Mullions','c9d5dd',.4,.3)
bs = material('Turmglas').node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('4f86ff')
for frame, phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',{'dawn':.05,'day':0.,'evening':.02,'dusk':.13,'night':.22}[phase],frame)
surface('Turmlicht','ffcf3f',.4,glow=2.4)


def post_tower():
    """Two glass shells slipped past one another, 41 storeys over the Rheinaue."""
    x,d = ground(7.85,2.15,WASSER+.55)
    f, rng = Frame('Post Tower',x,d,WASSER+.45,-10.), Random(41)
    a, b, h, n = .84, .44, 6.35, 14
    for s in (-1,1):
        shell = [(s*.16-a*cos(pi*i/n),-s*.07-s*b*sin(pi*i/n)) for i in range(n+1)]
        ring = shell if s>0 else shell[::-1]
        m = len(ring)
        f.shape([(u,v,z) for z in (0.,h+.16*(s>0)) for u,v in ring],
                [(i,(i+1)%m,(i+1)%m+m,i+m) for i in range(m)]+[tuple(range(m,2*m))],'Turmglas')
        for k in range(1,5):
            z = k*h/5
            f.shape([(s*.16+(u-s*.16)*1.015,v*1.02,z+e) for e in (-.03,.03) for u,v in ring],
                    [(i,(i+1)%m,(i+1)%m+m,i+m) for i in range(m)],'Mullions')
        for i in range(120):
            t,k = rng.randrange(1,n-1),rng.randrange(40)
            u0,v0 = ring[t]; u1,v1 = ring[t+1]
            z = .1+k*.155
            f.face([(u*1.01-s*.0016,v*1.015,w) for u,v,w in ((u0,v0,z),(u1,v1,z),(u1,v1,z+.09),(u0,v0,z+.09))],fenster[rng.choice((3,5,7))])
    for q in (-.74,.74):
        f.box(q,0.,h*.5,.05,.1,h,'Turmlicht')
    f.box(.1,-.9,.18,2.4,.8,.36,'Mullions')
    f.box(.1,-.9,.2,2.3,.84,.2,fenster[3])


def langer_eugen():
    """Eiermann's members' tower, now the United Nations, behind its white sun galleries."""
    x,d = ground(6.45,2.3,WASSER+.55)
    f, rng = Frame('Langer Eugen',x,d,WASSER+.45,-16.), Random(29)
    w, t, h, n = 1.12, .9, 4.5, 28
    f.box(0.,0.,h*.5,w,t,h,'Schatten')
    for i in range(n+1):
        z = .22+i*(h-.32)/n
        f.box(0.,0.,z,w+.13,t+.13,.03,'Eiermann')
        for side,wide in ((spoke(f,t*.5,0.),w),(spoke(f,w*.5,pi/2),t)):
            for q in range(6):
                if rng.random()<.42:
                    panel(side,((q+.5)/6-.5)*wide,-.008,z+.075,wide/6.6,.07,fenster[rng.choice((2,3,5,7))])
    for s,wide in ((spoke(f,t*.5+.055,0.),w),(spoke(f,w*.5+.055,pi/2),t)):
        for q in range(7):
            s.box((q/6-.5)*(wide+.1),0.,h*.5,.022,.022,h,'Eiermann')
    f.box(0.,0.,h+.1,w*.8,t*.8,.3,'Eiermann')
    s = f.child(0.,-t*.5-.08,h+.05)
    s.lump(0.,0.,.03,.1,.02,.1,'Tuch blau',n=10,bands=3)


def campus():
    """Low glass blocks of the UN and the congress centre between the towers and the river."""
    rng = Random(6)
    for u,py,w,t,h,turn in ((5.15,2.32,1.9,.8,.62,-24.),(7.1,1.86,1.7,.8,.75,-8.),(9.4,2.35,2.4,.9,.6,8.),(10.9,2.05,1.7,1.,.85,-12.),
                            (5.65,1.72,1.4,.8,.7,-20.),(12.6,2.5,2.2,.8,.5,14.),(8.95,1.7,1.5,.9,.9,4.)):
        x,d = ground(u,py,WASSER+.55)
        if shore(x,d)<1.:
            continue
        f = Frame('UN Campus',x,d,boden(x,d)-.1,turn)
        f.box(0.,0.,h*.5,w,t,h,'Eiermann')
        for z in (.2,.42,.64):
            if z<h-.08:
                f.box(0.,0.,z,w+.02,t+.02,.12,fenster[rng.choice((0,2,3,7))])
        f.box(w*.12,0.,h+.05,w*.4,t*.5,.14,'Platten')
        f.box(0.,0.,h+.01,w+.05,t+.05,.03,'Kalkweiß')


def schiff(f, L, decks=2):
    """White excursion boat of the Rhine fleet. The bow points along local +x."""
    b = L*.085
    def hull(k, z0, z1, mat, flare=1.):
        out = [(-.5,-.72),(-.46,-1.),(.22,-1.),(.4,-.62),(.5,0.),(.4,.62),(.22,1.),(-.46,1.),(-.5,.72)]
        ring = lambda z,g: [(x*L*g,y*b*g*k,z) for x,y in out]
        n = len(out)
        f.shape(ring(z0,.965)+ring(z1,flare),[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n))],mat)
    hull(1.,-.06,.05,'Tuch blau')
    hull(1.,.05,L*.042,'Kalkweiß',1.015)
    z = L*.042
    for j in range(decks):
        l = L*(.74-.13*j)
        x = -L*(.05+.02*j)
        f.box(x,0.,z+L*.02,l,b*(1.75-.1*j),L*.04,'Kalkweiß')
        for s in (-1,1):
            f.box(x,s*b*(.88-.05*j),z+L*.022,l*.95,.012,L*.019,fenster[3+2*(j%2)])
        z += L*.04
        f.box(x,0.,z,l*1.05,b*1.95,L*.006,'Kalkweiß')
    f.box(L*.2,0.,z+L*.018,L*.07,b*.9,L*.036,'Kalkweiß')
    f.box(L*.237,0.,z+L*.022,.012,b*.8,L*.018,fenster[2])
    f.tube((-L*.14,0.,z),(-L*.15,0.,z+L*.06),L*.013,'Tuch blau',n=6)
    f.tube((L*.18,0.,z+L*.03),(L*.18,0.,z+L*.1),.006,'Gusseisen',n=4)
    for i in range(10):
        f.lump(L*(-.42+.085*i),0.,z+L*.012,.012,.012,.02,'Stoff '+kleidung[i%9],n=5,bands=2)
    wake(f,L)


def kahn(f, L, cargo='Kohle'):
    """Motor barge, deep in the water, with the wheelhouse aft."""
    b = L*.05
    out = [(-.5,-.7),(-.47,-1.),(.42,-1.),(.48,-.55),(.5,0.),(.48,.55),(.42,1.),(-.47,1.),(-.5,.7)]
    n = len(out)
    ring = lambda z,g: [(x*L,y*b*g,z) for x,y in out]
    f.shape(ring(-.05,.95)+ring(.085,1.),[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n))],'Tuch rot' if cargo!='Kohle' else 'Basalt')
    f.box(-.01*L,0.,.1,.72*L,b*1.6,.05,'Basalt')
    if cargo=='Kohle':
        for i in range(5):
            f.lump(L*(-.3+.145*i),0.,.105,L*.085,b*.66,.085,'Schatten',Random(i),n=8,bands=3)
    else:
        for i in range(9):
            for j in range(2):
                f.box(L*(-.33+.08*i),(j-.5)*b*.8,.165,L*.072,b*.72,.13,
                      ('Tuch blau','Tuch rot','Tuch gelb','Kalkweiß','Ziegel')[(i*2+j*3)%5])
    f.box(-L*.43,0.,.15,L*.09,b*1.5,.15,'Kalkweiß')
    f.box(-L*.42,0.,.26,L*.05,b*1.1,.1,'Kalkweiß')
    f.box(-L*.42,0.,.265,L*.052,b*1.12,.045,fenster[2])
    f.lump(L*.44,0.,.2,.014,.014,.02,'Glühlampen',n=5,bands=2)
    wake(f,L)


surface('Gischt','a8c4d2',.5)


def wake(f, L):
    """Two shallow bow waves and a broken line of foam astern."""
    for s in (-1,1):
        f.shape([(L*.5,s*L*.02,.014),(L*.46,s*L*.045,.014),(-L*.35,s*L*.21,.014),(-L*.36,s*L*.195,.014)],[(0,1,2,3),(3,2,1,0)],'Gischt')
        f.shape([(-L*.5,s*L*.03,.012),(-L*.52,s*L*.05,.012),(-L*1.15,s*L*.085,.012),(-L*1.12,s*L*.068,.012)],[(0,1,2,3),(3,2,1,0)],'Gischt')
    f.shape([(-L*.5,-L*.02,.013),(-L*.5,L*.02,.013),(-L*.86,L*.012,.013),(-L*.95,-L*.01,.013)],[(0,1,2,3),(3,2,1,0)],'Gischt')


def flotte():
    for kind,u,py,L,turn in ((schiff,-6.95,1.6,3.6,8.),(kahn,-1.6,2.62,3.4,186.),(schiff,1.25,2.35,2.3,204.),(kahn,-11.5,1.9,5.2,4.),
                             (schiff,-16.2,.95,4.2,3.),(kahn,4.75,3.32,1.5,28.),(schiff,-19.6,2.1,3.4,184.),(kahn,-7.7,2.62,3.5,182.),
                             (schiff,3.35,2.95,1.5,24.)):
        x,d = ground(u,py)
        f = Frame('Rheinschifffahrt',x,d,WASSER+.02,turn)
        if kind is kahn:
            kahn(f,L,'Kohle' if u<-8. else 'Container')
        else:
            schiff(f,L,2)


for name, tone, shade in (('Rosé','e3a893','c4816c'), ('Salbei','bcc4a2','929d7d'), ('Taubenblau','adc0cb','8199a8'),
                          ('Ocker','dfab5e','b9813c'), ('Creme','f8e8c8','dbc59d'), ('Lachs','ecbd97','cb9168'),
                          ('Solar','2a3a55','1b2539'), ('Fensterladen','4f6b5c','36493f')):
    surface(name,tone,.72,texture=(shade,(5.,5.,7.),.01))
WAND = ('Creme','Kalkweiß','Putz','Rosé','Salbei','Taubenblau','Ocker','Lachs','Creme','Kalkweiß','Schlossgelb')


def fenster_in(v, x, z, w, h, glass, trim, kind):
    """House window. kind 1 adds shutters, 2 a moulded head, 3 a flower box."""
    panel(v,x,-.006,z,w*1.32,h*1.16,trim)
    panel(v,x,-.013,z,w,h,glass)
    panel(v,x,-.018,z,w*.09,h,trim)
    panel(v,x,-.019,z+h*.17,w,w*.08,trim)
    v.box(x,-.025,z-h*.6,w*1.45,.055,w*.13,trim)
    if kind==1:
        for s in (-1,1):
            v.box(x+s*w*.95,-.014,z,w*.48,.022,h*1.08,'Fensterladen')
    elif kind==2:
        v.box(x,-.03,z+h*.66,w*1.6,.07,w*.2,trim)
    elif kind==3:
        v.box(x,-.065,z-h*.46,w*1.1,.07,w*.22,'Altziegel')
        for i in (-1,0,1):
            v.lump(x+i*w*.34,-.07,z-h*.3,w*.24,.045,w*.2,('Blüte rot','Blüte rosa','Blüte weiß')[(i+round(z*10))%3],n=5,bands=2)


for name,tone in (('Blüte rot','cf4238'),('Blüte rosa','ec8fa8'),('Blüte weiß','fbf2ea')):
    surface(name,tone,.7)


def laden(v, w, e, rng, k):
    """Shop front with a lit window, sign band and an awning over the pavement."""
    n = max(1,round(w/(.8*k)))
    for i in range(n):
        x = ((i+.5)/n-.5)*(w-.12*k)
        panel(v,x,-.012,e*.43,w/n*.8,e*.62,fenster[rng.choice((2,3,5,7))])
        for s in (-1,1):
            panel(v,x+s*w/n*.42,-.02,e*.43,.03*k,e*.7,'Eiche')
    sign = rng.choice(('Eiche','Fensterladen','Tuch blau','Kalkweiß','Tuch rot'))
    v.box(0.,-.03,e*.86,w*.92,.05,e*.16,sign)
    if rng.random()<.62:
        cloth = rng.choice(('Tuch rot','Tuch grün','Tuch gelb','Tuch creme','Tuch blau'))
        m = 6
        for i in range(m):
            x0,x1 = (i/m-.5)*w*.9,((i+1)/m-.5)*w*.9
            v.shape([(x0,-.42*k,e*.6),(x1,-.42*k,e*.6),(x1,-.04,e*.8),(x0,-.04,e*.8),(x0,-.42*k,e*.52),(x1,-.42*k,e*.52)],
                    [(0,1,2,3),(4,5,1,0)],cloth if i%2 else 'Tuch creme')


def dachfenster(f, t, rise, x, s, w, h, mat):
    """Panel lying on the front roof slope, s from the eaves to the ridge."""
    l = hypot(t*.5,rise)
    a, b = t*.5/l, rise/l
    pts = []
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        q = s*l+j*h*.5
        pts.append((x+i*w*.5,-t*.5+q*a-.028*b,q*b+.028*a))
    f.face(pts,mat)


def haus(f, w, t, floors, wall, style, tile, rng, k=1., shown=9, shop=False, rear=False, solar=False):
    """Town house on a w by t plot, its street front towards local -d. shown limits the upper floors with windows."""
    e = .6*k
    h = floors*e+.06*k
    trim = 'Kalkweiß' if wall!='Kalkweiß' else 'Trachyt'
    f.box(0.,0.,(h-.5)*.5,w,t,h+.5,wall)
    f.box(0.,0.,h-.015*k,w+.05*k,t+.1*k,.07*k,trim)
    v = f.child(0.,-t*.5)
    bays = max(2,round(w/(.47*k)))
    kind = 0 if rear else rng.choice((0,1,2,2,3))
    for j in range(max(0,floors-shown),floors):
        if j==0 and shop:
            laden(v,w,e,rng,k)
            f.box(0.,-.01,e,w+.03*k,t+.04*k,.04*k,trim)
            continue
        for i in range(bays):
            x = ((i+.5)/bays-.5)*(w-.1*k)
            if rear and j and i==bays//2 and rng.random()<.6:
                v.box(x,-.16*k,j*e+.03,.56*k,.32*k,.035*k,'Trachyt')
                for q in range(5):
                    v.box(x+(q-2)*.13*k,-.31*k,j*e+.14*k,.012,.012,.2*k,'Gusseisen')
                v.box(x,-.31*k,j*e+.24*k,.56*k,.016,.016,'Gusseisen')
            fenster_in(v,x,(j+.55)*e,.19*k,.33*k,pane(rng),trim,kind if (kind!=3 or (i+j)%2==0) else 0)
    r = f.child(z=h+.01)
    span = t+.08*k
    if style=='giebel':
        a, rise = w*.5, min(.62*w,1.3*k)
        r.shape([(s*(a+.05*k),d,-.04*k) for s in (-1,1) for d in (-t*.5+.05,t*.5+.05)]+[(0.,d,rise*.9) for d in (-t*.5+.05,t*.5+.05)],
                [(0,4,5,1),(2,3,5,4)],tile)
        r.shape([(-a,t*.5,0.),(a,t*.5,0.),(0.,t*.5,rise*.88)],[(1,0,2)],wall)
        if rng.random()<.55:
            q = [(1.,0.),(1.,.1),(.8,.24),(.74,.46),(.5,.56),(.45,.8),(.2,.9),(.16,1.08)]
        else:
            q = [(1.,0.),(1.,.18),(.76,.18),(.76,.42),(.5,.42),(.5,.67),(.26,.67),(.26,.98)]
        o = r.child(0.,-t*.5)
        line = [(x*a,z*rise) for x,z in q]
        o.prism(line+[(-x,z) for x,z in reversed(line)],-.03,.14*k,wall)
        for (x,z),(y,g) in zip(line,line[1:]):
            for s in (-1,1):
                if abs(g-z)<.13*rise:
                    o.box(s*(x+y)*.5,.02,max(z,g)+.012,abs(x-y)+.05*k,.24*k,.03*k,trim)
        fenster_in(o,0.,.3*rise,.2*k,.3*k,pane(rng),trim,0)
        o.lump(0.,-.03,.76*rise,.06*k,.02,.08*k,'Schatten',n=8,bands=3)
        esse(r.child(.24*w,.2*t,.3*rise),.75*rise,.15*k)
        return
    if style=='flach':
        r.box(0.,0.,.03*k,w-.12*k,t-.12*k,.06*k,'Kies')
        for s in (-1,1):
            r.box(s*(w*.5-.03*k),0.,.07*k,.06*k,t,.16*k,trim)
            r.box(0.,s*(t*.5-.03*k),.07*k,w,.06*k,.16*k,trim)
        p = r.child(-w*.18,t*.12,.05*k)
        p.box(0.,0.,.22*k,w*.5,t*.55,.44*k,wall)
        p.box(0.,0.,.45*k,w*.56,t*.62,.04*k,'Schiefer')
        panel(p,0.,-t*.275-.01,.22*k,w*.36,.3*k,pane(rng,True))
        for i in range(3):
            r.box(w*(.16+.1*i),-t*.36,.12*k,.16*k,.12*k,.12*k,'Altziegel')
            r.lump(w*(.16+.1*i),-t*.36,.25*k,.1*k,.09*k,.11*k,'Lime leaf %d'%rng.randrange(1,4),rng,n=6,bands=3)
        return
    n = max(1,round(w/(.85*k)))
    if style=='mansard':
        low, high, inset = .5*k, .8*k, .24*k
        mansarde(r,w,t,low,high,inset,tile,trim)
        for i in range(n):
            lukarne(r.child(((i+.5)/n-.5)*(w-.3*k),-t*.5+.04*k,.07*k),.25*k,.33*k,pane(rng),.36*k)
        for s in ((-1,1) if w>2.3*k else (rng.choice((-1,1)),)):
            esse(r.child(s*(w*.5-.16*k),.08*t,.2*k),.95*k,.15*k,rng.choice(('Altziegel','Kalkweiß')))
        return
    rise = rng.uniform(.36,.44)*t
    if style=='walm':
        hip(r,w+.08*k,span,rise,tile)
    else:
        gable(r,w,t,rise,tile,wall,.05*k)
        r.box(0.,0.,rise+.005,w+.04*k,.05*k,.035*k,'Altziegel' if tile!='Schiefer' and tile!='Dachschiefer' else 'Blei')
    pick = rng.random()
    if solar:
        m = max(2,int((w-.3*k)/(.27*k)))
        for i in range(m):
            for j in (0,1):
                dachfenster(r,t,rise,(i-(m-1)*.5)*.27*k,.36+.31*j,.25*k,.4*k,'Solar')
    elif pick<.62:
        m = max(1,n-(style=='walm'))
        for i in range(m):
            g = r.child(((i+.5)/m-.5)*(w*(.62 if style=='walm' else .92)),-t*.36,rise*.24)
            lukarne(g,.26*k,.32*k,pane(rng),.5*k,tile,trim,bow=False)
            g.prism([(-.17*k,.31*k),(.17*k,.31*k),(0.,.47*k)],-.05*k,.62*k,tile)
    else:
        m = max(1,n-1)
        for i in range(m):
            dachfenster(r,t,rise,((i+.5)/m-.5)*w*.7,.5,.17*k,.26*k,pane(rng))
    for s in ((-1,1) if rng.random()<.35 else (rng.choice((-1,1)),)):
        esse(r.child(s*w*rng.uniform(.26,.42),.05*t,rise*.55),rise*.5+.3*k,.15*k,rng.choice(('Altziegel','Altziegel','Kalkweiß')))


bauten = []


def offen(x, d, w, t, a):
    """Longest free view on to a front, taken from its middle and near both corners."""
    near = [(p[0],p[1],p[2]*.5+.05,p[3]*.5+.05,cos(p[4]),sin(p[4])) for p in bauten if hypot(p[0]-x,p[1]-d)<11.]
    def frei_bis(o):
        for s in (.7,1.4,2.2,3.2,4.4,5.8,7.4):
            u, v = x+o*cos(a)+(t*.5+s)*sin(a), d+o*sin(a)-(t*.5+s)*cos(a)
            if any(abs((u-px)*c+(v-pd)*q)<hw and abs((v-pd)*c-(u-px)*q)<ht for px,pd,hw,ht,c,q in near):
                return s
        return 9.
    return max(frei_bis(o*w) for o in (-.38,0.,.38))


def bauen():
    rng = Random(1770)
    for x,d,w,t,a,k,floors,wall,style,tile,rear,solar in bauten:
        if not floors:
            continue
        s = offen(x,d,w,t,a)
        f = Frame('Altstadt • Häuser %d'%(int((d+90.)/22.)),x,d,min(boden(x,d-t*.5),boden(x,d)),a*180./pi)
        haus(f,w,t,floors,wall,style,tile,rng,k,2 if s<4.2 else 3 if s<5.6 else 9,
             shop=s>7. and k>.8 and rng.random()<.75,rear=rear and s<7.,solar=solar)


gasse = [(-84.,9.7),(-73.,9.3),(-63.,7.7),(-53.,4.6),(-44.,2.),(-36.,.7),(-28.,.6),(-18.,.9)]
plots = Plots()


def gassenbreite(d):
    return 1.5+2.2*smooth((d+31.)/9.)+4.5*smooth((d+22.)/7.)


def reserviert():
    """Keep the streets, squares and monuments clear before the houses go in."""
    fixed = lambda *a: plots.reserve(*a,fixed=True)
    for i in range(140):
        d = -84.+i*.5
        fixed(between(d,gasse),d,2*gassenbreite(d),.7)
    a = radians(-38.)
    fixed(-2.4,1.2,13.5,6.4,a)
    fixed(-13.55,-29.45,3.3,7.4,radians(32.))
    fixed(11.2,-40.,9.9,9.7)
    for x,d,w,t in ((1.,-9.,18.5,13.),(1.6,-1.,17.6,9.),(2.6,6.,17.,8.5),
                    (-16.8,-9.5,9.4,10.),(-17.4,-3.4,8.4,5.),(17.6,-19.,7.6,7.6),(17.6,-13.,5.,4.),
                    (-2.75,22.4,16.,9.4),(-19.5,21.5,18.,4.6),(11.4,20.3,12.6,19.6),(16.6,26.,4.2,7.4),(25.5,31.,9.,6.6)):
        fixed(x,d,w,t)
    fixed(7.25+1.3*sin(radians(34.)),-.9,8.2,3.6,radians(-34.))


def warp(x, d):
    """Nothing in the old town runs dead straight."""
    return .9*sin(.115*x+.06*d+.8)+.38*sin(.34*x-.11*d)


def reihe(x, d, w, t, rng, k=1., rear=False, floors=None, stil=None, turn=None):
    e = .02
    a = atan(warp(x+.5,d)-warp(x-.5,d)) if turn is None else turn
    dd = d+(warp(x,d) if turn is None else 0.)
    if not plots.fits(x,dd,w+2*e,t+.1,a):
        return False
    plots.reserve(x,dd,w,t,a)
    slate = rng.random()<(stil or .5)
    style = rng.choice(('sattel','sattel','sattel','walm','mansard','giebel') if w<2.35*k else
                       ('sattel','sattel','walm','mansard','mansard','flach'))
    if rear and style=='giebel':
        style = 'sattel'
    tile = rng.choice(('Schiefer','Dachschiefer')) if slate or style=='mansard' else rng.choice(('Ziegel','Altziegel','Altziegel'))
    bauten.append((x,dd,w,t,a,k,floors or rng.choice((3,3,4,4,3)),rng.choice(WAND),style,tile,rear,not slate and rng.random()<.16))
    return True


def altstadt():
    rng = Random(2026)
    lens = bd.Lens()
    # Fronts along the curved street. The right hand side catches the evening sun.
    for side in (1,-1):
        s, ecke = -82.+.7*(side<0), True
        while s<-21.5:
            w, t = rng.uniform(1.75,2.5), rng.uniform(2.3,2.7)
            m = s+w*.5
            slope = between(m+.6,gasse)-between(m-.6,gasse)
            a = atan2(slope,1.2)
            off = gassenbreite(m)+t*.5+.06
            x, d = between(m,gasse)+side*off*cos(a), m-side*off*sin(a)
            turn = atan2(-side*cos(a),-side*sin(a))
            if plots.fits(x,d,w-.08,t,turn):
                plots.reserve(x,d,w,t,turn)
                bauten.append((x,d,w,t,turn,1.,0,'','','',False,False))
                slate = rng.random()<.5
                style = rng.choice(('sattel','sattel','mansard','walm'))
                f = Frame('Altstadt • Gasse',x,d,0.,turn*180./pi)
                floors = rng.choice((3,4,4)) if d<-30. else 3
                haus(f,w,t,floors,rng.choice(WAND),style,
                     rng.choice(('Schiefer','Dachschiefer')) if slate or style=='mansard' else rng.choice(('Ziegel','Altziegel')),
                     rng,1.,9 if side>0 else 1,side>0)
                if side<0:
                    # The camera sees the backs of the left hand side.
                    r, m = f.child(0.,t*.5,turn=180.), max(2,round(w/.55))
                    for j in range(3):
                        for i in range(m):
                            fenster_in(r,((i+.5)/m-.5)*(w-.16),(j+.55)*.6,.19,.33,pane(rng),'Kalkweiß',0)
                if ecke:
                    # The end wall faces the viewer across a side street.
                    r = f.child(side*w*.5,0.,turn=90.*side)
                    for j in range(floors):
                        for u in (-.26,.2):
                            fenster_in(r,u*t,(j+.55)*.6,.17,.3,pane(rng),'Kalkweiß',0)
                ecke = False
            else:
                ecke = True
            s += w*(cos(a)+.02)+.02
    # Closed blocks fill the rest, a street front and a garden front around each courtyard.
    d, j = -81.5, 0
    while d<13.:
        rear = j%2==1
        x = -lens.reach(d)-2.+rng.uniform(0.,1.2)
        while x<lens.reach(d)+2.:
            k = 1.-.12*smooth((d+4.)/22.)
            w, t = rng.uniform(1.65,2.95)*k, (2.35 if rear else 2.55)*k
            near = abs(x-1.)<13. and d>-24.
            if reihe(x+w*.5,d,w,t,rng,k,rear=rear,floors=rng.choice((2,3,3)) if near else None):
                x += w+.015
            else:
                x += .35
        d += (4.55 if rear else 4.7)-.6*smooth((d+4.)/20.)
        j += 1


def rathaus():
    """The rococo town hall of 1737 with its gilded double staircase."""
    f, rng = Frame('Altes Rathaus',-17.2,-3.9,0.,-9.), Random(17)
    L, D, H = 5.5, 2.3, 2.25
    f.box(0.,D*.5,H*.5,L,D,H,'Rosé')
    f.box(0.,D*.5,.28,L+.06,D+.06,.56,'Trachyt')
    f.box(0.,-.03,H*.5,1.7,.2,H,'Rosé')
    for z,h,w in ((.58,.05,.07),(H-.02,.12,.14)):
        f.box(0.,D*.5,z,L+w,D+w,h,'Kalkweiß')
        f.box(0.,-.03,z,1.7+w,.2+w,h+.004,'Kalkweiß')
    for i in range(7):
        x = (i-3)*.74
        v = f.child(0.,-.13) if abs(i-3)<2 else f
        if i!=3:
            sash(v,x,1.0,.28,.58,pane(rng,True),hood=.05)
        sash(v,x,1.8,.27,.5,pane(rng,True),hood=.04)
        v.lump(x,-.03,1.43,.11,.02,.045,'Gold',n=6,bands=2)
    for q in (-2.7,-1.86,1.86,2.7):
        f.box(q,-.02,1.4,.13,.06,1.62,'Kalkweiß')
    for q in (-.8,-.38,.38,.8):
        f.box(q,-.15,1.4,.1,.05,1.62,'Kalkweiß')
    v = f.child(0.,-.13)
    arch(v.child(z=.62),.34,.5,.05,'Kalkweiß','Eiche',n=8,deep=True)
    v.prism([(-.95,H+.04),(.95,H+.04),(.72,H+.34),(.3,H+.62),(0.,H+.7),(-.3,H+.62),(-.72,H+.34)],-.03,.5,'Kalkweiß')
    v.lump(0.,-.05,H+.32,.17,.02,.17,'Kalkweiß',n=12,bands=3)
    v.lump(0.,-.065,H+.32,.13,.02,.13,'Gold',n=12,bands=3)
    for s in (-1,1):
        v.lump(s*.42,-.05,H+.2,.16,.04,.13,'Gold',n=7,bands=3)
    mansarde(f.child(0.,D*.5,H+.05),L,D,.62,.92,.26,'Dachschiefer')
    for x in (-2.2,-1.45,1.45,2.2):
        lukarne(f.child(x,.04,H+.13),.3,.4,pane(rng,True))
    for x in (-1.6,1.6):
        esse(f.child(x,D*.55,H+.6),.55,.17,'Kalkweiß')
    # Two flights meet in front of the door.
    f.box(0.,-.42,.29,1.1,.5,.58,'Trachyt')
    for s in (-1,1):
        for i in range(7):
            f.box(s*(.62+.14*i),-.46,.27-.038*i,.14,.42,.54-.076*i,'Granit')
        rail = [(s*(.55+.14*i),-.68,.84-.076*i) for i in range(8)]
        f.line([(0.,-.68,.84)]+rail,.018,'Gold',n=5)
        for x,d,z in rail:
            f.tube((x,d,z-.26),(x,d,z),.01,'Gusseisen',n=4)
        for q in (.12,.3):
            f.tube((s*q,-.68,.58),(s*q,-.68,.84),.01,'Gusseisen',n=4)
        f.lump(s*1.55,-.68,.42,.05,.05,.06,'Glühlampen',n=6,bands=3)
    for x in (-1.9,1.9):
        strahler(f,'Rathaus • Strahler',(x,-2.7,.2),(x*.7,0.,1.5),30.,.4,'ffd3a0')


def obelisk():
    """Market fountain of 1777."""
    f = Frame('Marktbrunnen',-16.2,-8.7,0.,-12.)
    profile(f,[(0.,.78),(.1,.78),(.12,.66),(.3,.66),(.3,.58),(.2,.58)],'Trachyt',8,closed=False)
    profile(f,[(.22,0.),(.22,.6)][::-1],'Turmglas',8)
    f.box(0.,0.,.3,.46,.46,.6,'Granit')
    f.box(0.,0.,.62,.54,.54,.06,'Trachyt')
    profile(f,[(.65,.2),(1.95,.11),(2.06,.01)],'Granit',4,pi/4)
    f.lump(0.,0.,2.1,.05,.05,.05,'Gold',n=7,bands=3)
    for i in range(4):
        spoke(f,.24,i*pi/2).lump(0.,-.02,.36,.05,.04,.06,'Bronze',n=6,bands=3)


def sterntor():
    """What the nineteenth century kept of the northern city gate."""
    f, rng = Frame('Sterntor',17.6,-13.2,0.,-14.), Random(9)
    f.box(0.,.4,.95,1.5,.95,1.9,'Basalt')
    arch(f.child(0.,-.08,.0),.62,.62,.08,'Tuffband','Schatten',n=10,deep=True)
    for x in (-.32,.32):
        arch(f.child(x,-.08,1.32),.13,.22,.03,'Tuffband','Schatten',n=6)
    f.box(0.,.4,1.92,1.62,1.06,.08,'Tuffband')
    gable(f.child(0.,.4,1.95),1.55,1.,.7,'Schiefer','Basalt',.05)
    for x,h in ((-.92,2.15),(.95,1.75)):
        t = f.child(x,.2)
        profile(t,[(0.,.38),(.12,.36),(h,.34),(h,.4),(h+.07,.4)],'Basalt',14)
        profile(t,[(h+.07,.44),(h+.3,.33),(h+1.12,.012)],'Schiefer',14)
        finial(t.child(z=h+1.1),.2,.03,cross=False)
        for i in (-1,1):
            panel(spoke(t,.35,i*.6),0.,-.012,h*.62,.05,.2,'Schatten')
    strahler(f,'Sterntor • Strahler',(-1.1,-2.2,.2),(0.,0.,1.2),18.,.25,'ffc98a')


def spitz(f, w, h, glass, trim='Trachyt'):
    """Pointed window with a stone surround and one mullion."""
    for k,y,z,mat in ((1.34,-.006,-.05,trim),(1.,-.014,0.,glass)):
        a = w*.5*k
        f.face([(-a,y,z),(a,y,z),(a,y,h),(a*.64,y,h+a*.95),(0.,y,h+a*1.6),(-a*.64,y,h+a*.95),(-a,y,h)],mat)
    panel(f,0.,-.02,h*.5+w*.3,.022,h+w*.6,trim)


def jesuitenkirche():
    """Namen-Jesu-Kirche on Bonngasse, a late Gothic nave behind two towers with baroque helms."""
    f, rng = Frame('Namen-Jesu-Kirche',-12.6,-31.,0.,32.), Random(1717)
    f.box(0.,2.9,1.05,2.5,4.4,2.1,'Creme')
    f.box(0.,2.9,.1,2.6,4.5,.2,'Trachyt')
    gable(f.child(0.,2.9,2.1,90.),4.4,2.5,1.75,'Schiefer','Creme',.06)
    side = f.child(-1.25,2.9,turn=-90.)
    for i in range(4):
        spitz(side.child((i-1.5)*.98,0.,.5),.4,.95,pane(rng,True))
    for i in range(5):
        side.box((i-2)*.98,-.1,.8,.16,.24,1.6,'Trachyt')
    for s in (-1,1):
        t = f.child(s*.84,.35)
        t.box(0.,0.,3.05,.84,.84,6.1,'Creme')
        t.box(0.,0.,.12,.92,.92,.24,'Trachyt')
        for z in (1.55,2.95,4.3,6.1):
            t.box(0.,0.,z,.93,.93,.07,'Trachyt')
        for i in (0,3):
            w = spoke(t,.42,i*pi/2)
            for q in (-1,1):
                w.box(q*.37,-.012,3.05,.1,.035,6.1,'Trachyt')
                for z in (1.85,3.25):
                    arch(w.child(q*.12,0.,z),.17,.62,.022,'Trachyt','Schatten',n=6)
                arch(w.child(q*.14,0.,4.62),.2,.9,.03,'Trachyt','Schatten',n=6)
        h = t.child(z=6.13)
        h.box(0.,0.,.02,.9,.9,.05,'Schiefer')
        profile(h,[(.03,.5),(.08,.53),(.24,.52),(.44,.43),(.58,.29),(.66,.21),(.72,.2)],'Schiefer',8,pi/8)
        profile(h,[(.7,.17),(1.02,.17)],'Kalkweiß',8,pi/8)
        for i in range(-3,2):
            panel(spoke(h,.158,i*pi/4),0.,-.004,.86,.07,.22,'Schatten')
        profile(h,[(1.02,.22),(1.07,.24),(1.17,.21),(1.27,.11),(1.36,.045),(1.62,.01)],'Schiefer',8,pi/8)
        finial(h.child(z=1.6),.36,.04)
    c = f.child(0.,-.15)
    c.box(0.,.35,1.9,.9,.7,3.8,'Creme')
    c.box(0.,-.16,.05,1.1,.36,.1,'Granit')
    arch(c.child(z=.1),.42,.6,.07,'Trachyt','Eiche',n=8,deep=True)
    c.prism([(-.44,1.02),(.44,1.02),(0.,1.3)],-.09,.12,'Trachyt')
    spitz(c.child(z=1.55),.46,.9,fenster[5])
    spitz(c.child(z=3.),.26,.3,fenster[3])
    c.box(0.,-.02,3.74,.92,.08,.07,'Trachyt')
    c.prism([(-.44,3.76),(.44,3.76),(.4,3.98),(.24,4.12),(.18,4.4),(0.,4.6),(-.18,4.4),(-.24,4.12),(-.4,3.98)],0.,.3,'Creme')
    strahler(f,'Namen-Jesu • Strahler',(-.9,-3.2,3.4),(0.,0.,3.7),34.,.4,'ffd0a0')
    strahler(f,'Namen-Jesu • Strahler',(-4.2,1.6,3.2),(-1.25,2.2,2.4),16.,.4,'ffc98a')


def koepfe():
    """Cassius and Florentius, two fallen granite heads beside the Münster, and the pillory."""
    for x,d,turn,roll in ((-6.5,-1.3,16.,.5),(-7.45,-.3,-24.,.85)):
        f = Frame('Cassius und Florentius',x,d,.19,turn)
        # Crown to chin runs along x, the face looks towards the viewer and up.
        at = lambda along,out,side: (along,side*sin(roll)-out*cos(roll),out*sin(roll)+side*cos(roll))
        f.lump(0.,0.,0.,.27,.19,.19,'Granit',n=16,bands=9)
        f.lump(-.06,0.,.004,.235,.2,.2,'Trachyt',n=16,bands=9)
        f.tube(at(.17,-.03,0.),at(.34,-.05,0.),.125,'Granit',.14,n=12)
        f.shape([at(*p) for p in ((.02,.18,-.02),(.02,.18,.02),(.125,.255,0.),(.13,.165,-.045),(.13,.165,.045))],
                [(0,3,2),(1,2,4),(0,2,1),(3,4,2)],'Granit')
        f.line([at(.015,.17,-.12),at(0.,.2,0.),at(.015,.17,.12)],.016,'Granit')
        for p,r in (((.045,.165,-.075),(.022,.03,.04)),((.045,.165,.075),(.022,.03,.04)),((.03,0.,.185),(.045,.035,.02)),
                    ((.165,.15,0.),(.014,.03,.045)),((.195,.138,0.),(.014,.03,.04)),((.235,.105,0.),(.04,.05,.055))):
            f.lump(*at(*p),*r,'Granit',n=8,bands=4)
    p = Frame('Pranger',4.05,-.4,0.,0.)
    for i,w in enumerate((.42,.32,.24)):
        p.box(0.,0.,.03+.06*i,w,w,.06,'Granit')
    p.tube((0.,0.,.18),(0.,0.,.85),.05,'Trachyt',n=8)
    p.lump(0.,0.,.92,.085,.085,.085,'Trachyt',n=8,bands=4)


def pflaster():
    """Pale flags on the square, set out from the axes of the church."""
    a = radians(-38.)
    rows = []
    for i in range(210):
        d = -84.+i*.44
        # The street opens into the oval of the square.
        reach = 11.2*sqrt(max(0.,1.-((d+5.2)/12.8)**2))
        mid, half = (1.2,reach) if d>-14. else (between(d,gasse),gassenbreite(d)*.6)
        lo, hi = mid-half, mid+half
        if reach:
            lo, hi = min(lo,1.2-reach), max(hi,1.2+reach)
        if hi-lo<.3:
            break
        rows.append([xyz(lo+(hi-lo)*k/24,d,boden(1.2,d)+.014) for k in range(25)])
    mesh('Hand-laid limestone paving',[p for r in rows for p in r],
         [(j*25+k,j*25+k+1,j*25+k+26,j*25+k+25) for j in range(len(rows)-1) for k in range(24)],'Platten',True)
    f = Frame('Marble tiles • Münsterplatz',-2.4,1.2,.021,-38.)
    def strip(p, q, w=.13):
        n = max(1,int(hypot(q[0]-p[0],q[1]-p[1])/.5))
        u,v = (q[0]-p[0])/n,(q[1]-p[1])/n
        l = hypot(u,v)
        nx,nd = -v/l*w*.5,u/l*w*.5
        for i in range(n):
            x,d = p[0]+u*(i+.5),p[1]+v*(i+.5)
            wx,wd = -2.4+x*cos(a)-d*sin(a),1.2+x*sin(a)+d*cos(a)
            if hypot((wx-1.2)/10.8,(wd+5.2)/12.4)<1. and wd<6.6:
                f.face([(x+s*u*.49+t*nx,d+s*v*.49+t*nd,0.) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],'Bänderung')
    for i in range(-7,9):
        strip((i*2.2,-16.),(i*2.2,8.))
        for j in range(-8,5):
            strip((i*2.2+.065,j*2.2-.6),(i*2.2+2.135,j*2.2-.6))


def fahnen():
    """Flags over the town hall and the post office, blowing away from the evening sun."""
    f = Frame('Fahnenmasten',0.,0.,0.)
    for x,d,z,h,w,palette in ((-17.02,-2.76,3.1,1.25,.62,('2b2728','c23a35','f0be45')),
                              (7.12,-1.65,2.8,1.25,.56,('2b2728','c23a35','f0be45'))):
        f.tube((x,d,z),(x,d,z+h),.017,'Kalkweiß',.011,n=6)
        f.lump(x,d,z+h,.028,.028,.028,'Gold',n=6,bands=3)
        tricolour('Fahne • Schwarz-Rot-Gold',x+.012,d,z+h-.04,w,palette,.24)


def muensterplatz():
    """Cafés, market stalls and bicycles around the open middle of the square."""
    rng = Random(77)
    f = Frame('Münsterplatz • Leben',0.,0.,0.)
    for x,d,turn,nx,nd,cloth in ((7.2,-6.6,-34.,4,2,'Tuch creme'),(-6.7,-9.2,20.,3,2,'Tuch rot'),(9.7,-10.6,-60.,3,2,'Tuch gelb'),
                                 (-3.9,-14.6,4.,3,1,'Tuch grün')):
        cafe(f.child(x,d,0.,turn),nx,nd,cloth,rng)
    for i,(x,d,turn) in enumerate(((.2,-10.6,-34.),(1.35,-11.4,-34.),(2.5,-12.2,-34.),(-.5,-12.7,146.),(.65,-13.5,146.),(1.8,-14.3,146.),
                                   (-14.2,-10.9,-18.),(-13.6,-9.,-72.),(-18.6,-10.2,20.),(-19.4,-8.4,66.),(-15.6,-12.,-8.),(-17.,-12.1,4.))):
        stand(f.child(x,d,0.,turn),('Tuch rot','Tuch grün','Tuch gelb','Tuch blau')[i%4],rng)
    for x,d,turn,n in ((3.3,-2.4,52.,7),(-5.6,-5.4,-38.,6),(8.7,-13.4,12.,6),(-2.9,-17.4,-6.,5),(-12.9,-6.9,20.,5)):
        r = f.child(x,d,0.,turn)
        for i in range(n):
            rad(r.child(0.,(i-(n-1)*.5)*.1,0.,rng.uniform(-5.,5.)),rng.choice(('Tuch rot','Tuch blau','Gusseisen','Tuch grün','Kalkweiß')))
    for _ in range(112):
        x, d = rng.uniform(-8.5,10.5), rng.uniform(-17.,-1.)
        if hypot((x-1.2)/10.2,(d+6.4)/11.)>1. or not frei(x,d):
            continue
        t = rng.uniform(0,360)
        for i in range(rng.choice((1,1,2,2,3))):
            mensch(f.child(x+.1*i*cos(t),d+.1*i*sin(t),.02,t+rng.uniform(-20.,20.)),rng,rng.uniform(.25,.3))
    for i in range(46):
        d = rng.uniform(-80.,-19.)
        x = between(d,gasse)+rng.uniform(-.8,.8)*gassenbreite(d)
        mensch(f.child(x,d,.02,rng.choice((0.,180.))+rng.uniform(-30.,30.)),rng,rng.uniform(.25,.3))
        if i%6==0:
            rad(f.child(between(d+3.,gasse)+.3,d+3.,.02,rng.choice((80.,-100.))),'Tuch rot',rng)
    for _ in range(34):
        mensch(f.child(rng.uniform(-20.5,-13.),rng.uniform(-14.,-5.8),.02,rng.uniform(0,360)),rng,rng.uniform(.25,.3))
    for _ in range(18):
        mensch(f.child(rng.uniform(14.4,20.8),rng.uniform(-22.,-15.2),.02,rng.uniform(0,360)),rng,rng.uniform(.25,.3))


def frei(x, d):
    """Clear of the monuments and the café terraces."""
    a = radians(-38.)
    u,v = (x+2.4)*cos(a)+(d-1.2)*sin(a),-(x+2.4)*sin(a)+(d-1.2)*cos(a)
    if -6.4<u<6.3 and -3.7<v<3.:
        return False
    b = radians(-34.)
    u,v = (x-6.95)*cos(b)+(d+1.9)*sin(b),-(x-6.95)*sin(b)+(d+1.9)*cos(b)
    if -3.6<u<3.6 and -.7<v<3.:
        return False
    return hypot(x-4.75,d+4.7)>1.4 and hypot(x+7.,d+.8)>1.2 and not (-1.5<x<3.4 and -15.<d<-9.8)


def suedstadt():
    """White stucco terraces between the Hofgarten and the Rheinaue, smaller with every row."""
    rng = Random(1890)
    lens = bd.Lens()
    d = 32.4
    while d<54.:
        k = 1.-.40*smooth((d-20.)/36.)
        x = 4.6
        while x<lens.reach(d)+2.:
            w, t = rng.uniform(1.5,2.4)*k, 2.4*k
            m = x+w*.5
            if shore(m,d)<3.2*k or wiese(m,d-1.) or d>31. and wiese(m,d+1.4):
                x += .5
                continue
            if reihe(m,d,w,t,rng,k,floors=rng.choice((3,3,4)),stil=.82,turn=.07*sin(.3*x+d)):
                x += w+.012
            else:
                x += .4
        d += 3.9*k
    # A few more by the palace gardens, running down to the river.
    for d in (33.,35.6):
        for i in range(5):
            x = -4.6+i*1.62+rng.uniform(-.1,.1)+(d-33.)*.7
            if shore(x,d)>3.4:
                reihe(x,d,1.5,1.7,rng,.74,floors=2,stil=.7,turn=.05)


def promenade():
    """Quay wall, towpath, landing stages and the bastion of the Alter Zoll."""
    line = bonn_seite[:next(i for i,p in enumerate(bonn_seite) if p[0]>8.6)]
    vs, n = [], len(line)
    for i,(x,d) in enumerate(line):
        a,b = line[max(0,i-1)],line[min(n-1,i+1)]
        l = hypot(b[0]-a[0],b[1]-a[1])
        u,v = (b[1]-a[1])/l,-(b[0]-a[0])/l
        for off,z in ((-.12,-5.2),(.02,-4.72),(.3,-4.72),(.3,-4.76),(1.5,-4.73)):
            vs.append(xyz(x+u*off,d+v*off,z+.24))
    mesh('Quay coping',vs,[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(n-1) for j in range(4)],'Platten')
    f = Frame('Alter Zoll',-25.8,27.6,boden(-25.8,27.6)-.6,10.)
    outline = [(-3.,-2.),(3.,-2.),(3.4,2.4),(.0,4.6),(-3.4,2.4)]
    f.shape([(x*g,d*g,z) for z,g in ((-2.2,1.05),(1.5,1.),(1.5,.94),(1.35,.94)) for x,d in outline],
            [(k*5+i,k*5+(i+1)%5,k*5+(i+1)%5+5,k*5+i+5) for k in range(3) for i in range(5)]+[tuple(range(15,20))],'Trachyt')
    for u,py,L in ((-3.1,.78,1.5),(-9.4,-.12,1.9),(-14.6,-.62,2.1)):
        x,d = ground(u,py)
        s = Frame('Anleger',x,d,WASSER,12.)
        s.box(0.,.42,.1,L,.42,.14,'Kalkweiß')
        s.box(0.,.42,.32,L*.6,.3,.03,'Tuch blau')
        for q in (-1,1):
            s.tube((q*L*.27,.42,.1),(q*L*.27,.42,.32),.02,'Kalkweiß',n=4)
            s.beam((q*L*.3,.2,.16),(q*L*.42,-.5,.34),.1,.03,'Gusseisen')


def winzig(f, w, t, h, wall, tile, rng):
    """House of the far bank. A lit pane or two is all that carries across the river."""
    f.box(0.,0.,(h-.3)*.5,w,t,h+.3,wall)
    gable(f.child(z=h),w,t,t*.42,tile,wall,.03)
    n = max(2,round(w/.2))
    for j in range(max(1,int(h/.2))):
        for i in range(n):
            panel(f,((i+.5)/n-.5)*w*.94,-t*.5-.008,.12+j*.2,.07,.1,pane(rng) if rng.random()<.72 else 'Schatten')


def beuel():
    """Beuel, Oberkassel and Königswinter strung along the right bank below the hills."""
    rng = Random(53225)
    f = Frame('Beuel',0.,0.,0.)
    placed = []
    def frei_hier(x, d, r):
        if any(hypot(x-a,(d-b)*1.4)<r+q for a,b,q in placed):
            return False
        placed.append((x,d,r))
        return True
    kirchen = ((-16.9,3.93,1.,'Dachschiefer'),(-8.5,3.99,.84,'Schiefer'),(-.4,4.08,.62,'Schiefer'),(3.2,4.14,.46,'Schiefer'),
               (-24.6,3.87,1.1,'Schiefer'))
    for u,py,k,tile in kirchen:
        x,d = ground(u,py,WASSER+.55)
        frei_hier(x,d,.8*k)
        c = f.child(x,d,boden(x,d)-.05,rng.uniform(-30.,30.))
        c.box(.5*k,.1,.35*k,1.1*k,.5*k,.8*k,'Creme')
        gable(c.child(.5*k,.1,.74*k),1.1*k,.5*k,.34*k,tile,'Creme',.03)
        c.box(-.2*k,.1,.6*k,.36*k,.36*k,1.3*k,'Tuff')
        helm(c.child(-.2*k,.1,1.24*k),.18*k,.95*k,6,flare=.03,seams=False,mat=tile)
    # A closed front of villas and inns along the water, then looser towards the vineyards.
    along = 0.
    for (a,b),(c,e) in zip(beueler_seite[::-1],beueler_seite[-2::-1]):
        l = hypot(c-a,e-b)
        while along<l:
            x, d = a+(c-a)*along/l, b+(e-b)*along/l
            k = .8*(1.-.35*smooth((x+2.)/10.))
            w = rng.uniform(.55,1.)*k
            along += w+.03+(rng.uniform(.5,1.6) if rng.random()<.24 else 0.)
            d += rng.uniform(1.25,1.45)
            if -52.<x<6. and shore(x,d)>.95 and rng.random()<.86 and frei_hier(x,d,.34*k):
                g = f.child(x,d,boden(x,d)-.02,rng.uniform(-7.,7.))
                winzig(g,w,.5*k,rng.choice((.42,.6,.6,.62))*k,rng.choice(('Creme','Kalkweiß','Putz','Rosé','Lachs','Kalkweiß','Schlossgelb')),
                       rng.choice(('Schiefer','Dachschiefer','Dachschiefer','Ziegel','Altziegel')),rng)
        along -= l
    for _ in range(1500):
        u = rng.uniform(-29.,4.6)
        t = rng.random()**1.6
        hell = .5+.5*sin(u*.62+1.1)
        if rng.random()>.35+.65*hell-.35*t:
            continue
        lo = between(u,[(-29.,3.2),(-12.,3.36),(-4.,3.44),(0.,3.52),(3.,3.64),(4.6,3.77)])
        py = lo+.05+t*(4.2-lo)*.82
        x,d = ground(u,py,WASSER+.55)
        k = 1.-.32*t-.2*smooth((u-0.)/4.)
        if shore(x,d)<2.1 or not frei_hier(x,d,.33*k):
            continue
        g = f.child(x,d,boden(x,d)-.02,rng.uniform(-28.,28.))
        winzig(g,rng.uniform(.5,.95)*k,.46*k,rng.choice((.28,.4,.42,.6))*k,rng.choice(('Creme','Kalkweiß','Putz','Rosé','Lachs','Kalkweiß')),
               rng.choice(('Schiefer','Dachschiefer','Ziegel','Altziegel','Altziegel')),rng)
    b = Frame('Crown clusters • Beuel',0.,0.,0.)
    for i in range(520):
        u = rng.uniform(-30.,5.)
        lo = between(u,[(-29.,3.2),(-12.,3.36),(-4.,3.44),(0.,3.52),(3.,3.64),(4.6,3.77)])
        py = lo+.045 if i<170 else lo+.06+rng.random()*(4.22-lo)
        x,d = ground(u,py,WASSER+.55)
        r = rng.uniform(.16,.34)*(1.-.25*smooth(u/4.))
        if shore(x,d)<.5 or not frei_hier(x,d,r*.7):
            continue
        fernbaum(b.child(x,d,boden(x,d)),r,rng)


for name,tone,shade in (('Laub','55753c','3a5530'),('Laub hell','7f9a4e','566f38'),('Laub dunkel','3d5a35','2a4029')):
    surface(name,tone,.9,texture=(shade,(7.,7.,7.),.03))


def fernbaum(f, r, rng):
    """Tree of the far meadows, two rounded masses with the lighter one towards the sky."""
    first, i = len(f.parts.faces), rng.choice((0,0,1,1,2))
    h = rng.uniform(.95,1.3)
    f.lump(0.,0.,r*h*.95,r,r,r*h,('Laub','Laub dunkel','Laub hell')[i],rng,n=7,bands=4)
    f.lump(r*rng.uniform(-.45,.45),-.15*r,r*h*1.5,r*.66,r*.66,r*.6*h,('Laub hell','Laub','Laub hell')[i],rng,n=6,bands=4)
    f.finish_crown(first)


def rheinaue():
    """The park on the old flood meadows, its lake and the paths to the river."""
    rng = Random(1979)
    decke('Auensee',9.,29.,57.,64.2,'Fjord',step=.22,inside=lambda x,d: see(x,d,.35),flat=WASSER+.58)
    weg('Gravel',[(8.6,55.6),(11.,57.),(15.,57.9),(20.,57.6),(25.,58.4),(31.,60.)],.3,'Kies',.04,.5)
    weg('Gravel',[(11.4,63.2),(14.,63.6),(19.5,64.),(26.,63.4),(32.,63.)],.26,'Kies',.04,.5)
    b = Frame('Crown clusters • Rheinaue',0.,0.,0.)
    for _ in range(760):
        x, d = rng.uniform(5.5,46.), rng.uniform(47.,66.)
        if shore(x,d)<.6 or not wiese(x,d) or see(x,d) or rng.random()>.3+.7*max(0.,sin(.8*x+.5*d)*sin(.55*x-.9*d+1.)):
            continue
        u = x*focus/(d+eye[0]+13.)
        if any(abs(u-q)<w and d<e for q,w,e in ((6.45,.75,56.),(7.85,.85,55.))):
            continue
        r = rng.uniform(.24,.46)*(1.-.25*smooth((d-50.)/14.))
        fernbaum(b.child(x,d,boden(x,d)),r,rng)


def suedbruecke():
    """Konrad-Adenauer-Brücke, two single pylons and a fan of stays on the centre line."""
    (xa,da),(xb,db) = ground(5.0,2.86),ground(-.7,3.6)
    l = hypot(xb-xa,db-da)
    z = WASSER+.72
    f = Frame('Südbrücke',xa,da,z,atan2(db-da,xb-xa)*180./pi)
    f.box(l*.5,0.,0.,l+5.6,.34,.06,'Eiermann')
    for s in (-1,1):
        f.box(l*.5,s*.17,.055,l+5.6,.014,.05,'Mullions')
    for t in (-.12,.03,.3,.7,.97,1.12):
        f.box(l*t,0.,-.5,.12 if .2<t<.8 else .09,.3,.94,'Platten')
    for t in (.3,.7):
        f.box(l*t,0.,.62,.075,.06,1.24,'Kalkweiß')
        for i in range(4):
            for s in (-1,1):
                f.tube((l*t,0.,1.2-.2*i),(l*t+s*(.27-.055*i)*l*.74,0.,.04),.011,'Kalkweiß',n=4)
    for i in range(12):
        x = l*(-.12+1.24*i/11.)
        f.tube((x,.1,.03),(x,.1,.2),.007,'Gusseisen',n=4)
        f.lump(x,.1,.21,.026,.026,.03,'Glühlampen',n=5,bands=2)
    for i in range(9):
        x = l*(.02+.115*i)
        f.box(x,-.07+.14*(i%2),.06,.13,.055,.045,('Tuch rot','Kalkweiß','Tuch blau','Gusseisen')[i%4])
    for t in (.2,.55,.85):
        ob = lamp('Südbrücke',f.p(l*t,0.,.3),2.2,.12,'ffc27a')
        for frame, phase in moments:
            key(ob.data,'energy',3.4*{'dawn':.3,'day':0.,'evening':.3,'dusk':.8,'night':1.}[phase],frame)


def baum(f, h, r, rng, kind='Lime', n=9, name='Linden', bark='Oak'):
    """Street tree with a shaded core and sprays of leaves around it."""
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    shades = [kind+' leaf %d'%i for i in range(7)]
    lean = rng.uniform(-.06,.06)*h,rng.uniform(-.06,.06)*h
    fork = lean[0]*.6,lean[1]*.6,h*.38
    f.tube((0.,0.,-.1),fork,h*.03,bark,h*.02,n=6)
    start, summer = rng.uniform(0.,2*pi), rng.choice((0,1,1,2))
    for i in range(n):
        t = (i+.5)/n
        a = start+i*2.39996
        q = r*rng.uniform(.5,.82)*(1.-.62*t)
        x, d, z = lean[0]+q*cos(a), lean[1]+q*sin(a), h*(.5+.4*t)
        size = r*rng.uniform(.46,.7)*(1.-.24*t)
        if t<.6:
            crown.tube(fork,(x,d,z),.015*h,bark,.007*h,n=4)
        crown.spray(x,d,z,size,.9*size,1.02*size,shades[min(6,summer+int(3.*t)+rng.randint(0,1))],rng,shades=shades)
    crown.finish_crown(first)


def pflanzung():
    rng = Random(404)
    f = Frame('Baumscheiben',0.,0.,0.)
    def setzen(x, d, h, r, kind='Lime', n=8, name='Linden', grate=True):
        t = f.child(x,d,boden(x,d))
        baum(t,h,r,rng,kind,n,name)
        if grate:
            t.box(0.,0.,.012,.3,.3,.016,'Bänderung')
    # Cherry blossom along the curved street, the week that Bonn turns pink.
    d, side = -80., -1
    while d<-24.:
        w = gassenbreite(d)
        x = between(d,gasse)+side*(w-.74)
        setzen(x,d,rng.uniform(1.35,1.7),rng.uniform(.44,.56),'Kirsche',8,'Kirschblüte')
        d += rng.uniform(2.2,2.9) if side>0 else rng.uniform(1.5,2.1)
        side = -1 if side>0 or rng.random()<.45 else 1
    # Chestnuts at the edges of the Münsterplatz.
    for x,d in ((-7.9,-12.3),(-8.6,-9.6),(-8.9,-6.7),(-8.4,-3.9),(-5.7,-12.6),(10.2,-12.),(10.9,-9.3),(9.2,-14.7),(-6.2,-15.2),(5.6,-15.6)):
        setzen(x+rng.uniform(-.2,.2),d,rng.uniform(1.75,2.15),rng.uniform(.68,.84),'Chestnut',10,'Kastanien')
    for x,d in ((-20.9,-13.3),(-12.6,-13.),(-21.3,-6.3),(-12.9,-4.7),(14.5,-21.8),(15.3,-15.6),(20.6,-21.4),(20.9,-17.2),(20.4,-13.8),(17.2,-22.3)):
        setzen(x,d,rng.uniform(1.5,1.9),rng.uniform(.56,.7),'Lime',8)
    # Double avenue around the Hofgarten.
    for x0,d0,x1,d1,n in ((6.3,12.4,6.3,28.6,9),(7.7,12.,7.7,28.2,8),(16.9,12.2,16.9,28.8,9),(15.6,12.4,15.6,28.4,8),
                          (8.4,28.6,14.8,28.6,5),(9.2,12.,14.6,12.,4)):
        for i in range(n):
            t = i/(n-1)
            x, d = x0+(x1-x0)*t+rng.uniform(-.1,.1), d0+(d1-d0)*t+rng.uniform(-.12,.12)
            setzen(x,d,rng.uniform(1.4,1.75),rng.uniform(.52,.64),'Lime',6,grate=False)
    # Planes on the river front.
    along = 0.
    for (a,b),(c,e) in zip(bonn_seite,bonn_seite[1:]):
        l = hypot(c-a,e-b)
        while along<l and a<8.5:
            t = along/l
            x, d = a+(c-a)*t, b+(e-b)*t
            if -44.<x<7.8:
                nx, nd = (e-b)/l, -(c-a)/l
                setzen(x+nx*1.25,d+nd*1.25,rng.uniform(1.0,1.3),rng.uniform(.42,.54),rng.choice(('Lime','Birch')),4,'Platanen',False)
            along += rng.uniform(1.15,1.6)
        along -= l
    # Stadtgarten between the palace and the promenade.
    for _ in range(150):
        x = rng.uniform(-34.,4.)
        near = between(x,kai)
        d = rng.uniform(26.,near-3.)
        if d<24. or shore(x,d)<2.6 or not plots.fits(x,d,.9,.9):
            continue
        plots.reserve(x,d,.9,.9)
        setzen(x,d,rng.uniform(1.15,1.6),rng.uniform(.5,.66),rng.choice(('Lime','Lime','Chestnut','Birch')),4,'Stadtgarten',False)
    # Courtyards of the old town.
    lens = bd.Lens()
    for _ in range(2600):
        d = rng.uniform(-80.,13.)
        x = rng.uniform(-1.,1.)*lens.reach(d)
        if not plots.fits(x,d,1.55,1.55):
            continue
        plots.reserve(x,d,1.6,1.6)
        kind = rng.choice(('Lime','Lime','Chestnut','Birch','Birch','Kirsche'))
        setzen(x,d,rng.uniform(1.5,2.3),rng.uniform(.48,.64),kind,7,'Kirschblüte' if kind=='Kirsche' else 'Hofbäume',False)
    # Chestnut avenue and garden of the Poppelsdorf palace.
    decke('Continuous park',19.6,35.,24.,40.,'Rasen',.03,.32,
          lambda x,d: abs(x-25.5-.36*(d-31.))<5.6 and not (abs(x-20.6-.47*(d-22.))<.8 and d<29.))
    for i in range(8):
        for s in (-1,1):
            x, d = 22.6-.55*i+s*.75, 28.2-1.75*i-s*.25
            if plots.fits(x,d,.5,.5) or d>24.:
                setzen(x,d,rng.uniform(1.3,1.6),rng.uniform(.5,.62),'Chestnut',5,'Kastanien',False)
    for _ in range(60):
        x, d = rng.uniform(20.,34.), rng.uniform(33.,38.)
        if plots.fits(x,d,.8,.8):
            plots.reserve(x,d,.8,.8)
            setzen(x,d,rng.uniform(1.1,1.6),rng.uniform(.44,.6),rng.choice(('Lime','Birch','Chestnut')),4,'Botanischer Garten',False)


def friedhof(x=11.2, d=-40.):
    """Alter Friedhof, the walled cemetery where Schumann lies, with its Romanesque chapel under old trees."""
    rng = Random(1856)
    decke('Continuous park',x-4.7,x+4.7,d-4.5,d+4.5,'Rasen',.02,.9)
    weg('Gravel',[(x-4.6,d+.2),(x-1.,d-.3),(x+4.6,d+.3)],.4,'Kies',.035,.6)
    weg('Gravel',[(x+.2,d-4.4),(x-.1,d),(x+.2,d+4.4)],.4,'Kies',.041,.6)
    f = Frame('Alter Friedhof',x,d,0.)
    for q in (-1,1):
        # Gates where the path passes.
        for u,w in ((-2.48,4.64),(2.68,4.24)):
            f.box(u,q*4.6,.17,w,.12,.34,'Trachyt')
            f.box(u,q*4.6,.355,w+.05,.18,.04,'Granit')
        f.box(q*4.75,0.,.17,.12,9.3,.34,'Trachyt')
        f.box(q*4.75,0.,.355,.18,9.4,.04,'Granit')
    c = f.child(-2.4,2.5,0.,-24.)
    c.box(0.,.9,.55,1.15,2.,1.1,'Kalkweiß')
    gable(c.child(0.,.9,1.1,90.),2.,1.15,.62,'Dachschiefer','Kalkweiß',.05)
    profile(c.child(0.,1.9),[(0.,.44),(.85,.44)],'Kalkweiß',14)
    profile(c.child(0.,1.9),[(.84,.5),(1.3,.02)],'Dachschiefer',14)
    arch(c.child(0.,-.1,.03),.24,.36,.04,'Trachyt','Eiche',n=7)
    arch(c.child(0.,-.1,.78),.13,.14,.025,'Trachyt','Schatten',n=6)
    for i in range(3):
        arch(c.child(-.575,.4+i*.55,.42,-90.),.14,.3,.025,'Trachyt','Schatten',n=6)
    c.box(0.,.25,1.78,.2,.2,.36,'Kalkweiß')
    helm(c.child(0.,.25,1.95),.1,.4,4,flare=.03,seams=False)
    for _ in range(52):
        u, v = rng.uniform(-4.4,4.4), rng.uniform(-4.2,4.2)
        if abs(v)<.4 or abs(u)<.4 or abs(u+2.4)<1.2 and .8<v<4.4:
            continue
        g, h = f.child(u,v,.02,rng.uniform(-12.,12.)), rng.uniform(.13,.24)
        stone = rng.choice(('Granit','Trachyt','Kalkweiß','Basalt'))
        g.box(0.,0.,h*.5,.12,.04,h,stone)
        if rng.random()<.3:
            g.box(0.,0.,h+.06,.025,.025,.14,stone)
            g.box(0.,0.,h+.08,.09,.025,.025,stone)
    for u,v in ((-3.9,-3.3),(-2.3,-2.2),(-1.1,-3.7),(1.3,-2.9),(3.,-3.6),(4.,-1.5),(2.2,-1.2),(-4.1,-1.),(-4.1,1.4),(1.2,1.3),
                (3.3,1.1),(2.2,3.),(4.1,3.4),(-.8,3.9),(-4.1,3.8)):
        t = f.child(u+rng.uniform(-.2,.2),v+rng.uniform(-.2,.2))
        baum(t,rng.uniform(2.2,2.9),rng.uniform(.74,.96),rng,rng.choice(('Lime','Chestnut','Chestnut','Birch')),11,'Alter Friedhof')
    for u,v in ((.55,.5),(-.45,-2.6),(3.,.75)):
        laterne(f.child(u,v),.66,1.7)


def hofgarten():
    decke('Continuous park',5.6,17.5,11.,30.,'Rasen')
    for i,line in enumerate((((7.,11.2),(7.,29.4)),((16.25,11.2),(16.25,29.4)),((5.8,29.1),(17.4,29.1)),
                             ((5.8,11.5),(17.4,11.5)),((7.,12.6),(16.2,27.4)),((16.2,13.),(7.,27.)))):
        weg('Gravel',line,.42,'Kies',.05+.004*i,.5)
    rng = Random(18)
    f = Frame('Hofgarten • Leben',0.,0.,0.)
    for _ in range(46):
        x, d = rng.uniform(8.4,15.), rng.uniform(13.4,27.)
        z = boden(x,d)+.04
        if rng.random()<.45:
            mensch(f.child(x,d,z,rng.uniform(0,360)),rng,rng.uniform(.24,.29))
        else:
            # Students on blankets.
            f.child(x,d,z,rng.uniform(0,90)).box(0.,0.,.012,.4,.3,.012,rng.choice(('Tuch rot','Tuch blau','Tuch creme','Tuch gelb')))
            for i in range(rng.choice((2,3))):
                sitz(f.child(x+.12*(i-1),d+rng.uniform(-.08,.08),z-.08,rng.uniform(0,360)),rng)


def laterne(f, h=.72, watts=0.):
    """Cast-iron lamp with a glazed head."""
    f.tube((0.,0.,0.),(0.,0.,.12),.03,'Gusseisen',.018,n=6)
    f.tube((0.,0.,.1),(0.,0.,h*.8),.011,'Gusseisen',n=5)
    profile(f,[(h*.8,.03),(h*.95,.055)],'Glühlampen',6)
    profile(f,[(h*.95,.066),(h*1.03,.03),(h*1.07,.004)],'Gusseisen',6)
    if watts:
        ob = lamp('Laterne',f.p(0.,0.,h*.88),watts,.1,'ffb868')
        for frame, phase in moments:
            key(ob.data,'energy',watts*{'dawn':.5,'day':.1,'evening':.62,'dusk':1.8,'night':2.7}[phase],frame)


def lampen():
    f, rng = Frame('Laternen',0.,0.,0.), Random(12)
    d, i = -79., 0
    while d<-20.:
        s = 1 if i%2 else -1
        w = gassenbreite(d)
        laterne(f.child(between(d,gasse)+s*(w-.3),d),.74,1.7 if i%2 else 0.)
        d += 3.1
        i += 1
    for x,d,p in ((-6.9,-6.7,3.),(-4.4,-9.4,0.),(-1.7,-8.2,2.6),(3.5,-9.,2.6),(6.8,-9.3,0.),(9.3,-7.9,2.8),(3.2,-15.4,2.4),(-2.7,-13.2,2.4),
                  (7.9,-12.2,2.4),(3.35,.6,2.2),(3.9,3.6,0.),(4.6,7.6,2.2),(-7.7,2.6,2.4),(-9.4,5.6,0.),
                  (-14.4,-6.8,2.4),(-19.2,-11.6,2.4),(-13.4,-11.8,0.),(-18.9,-6.4,2.2),(15.6,-18.4,2.4),(19.6,-19.6,2.2),(19.2,-15.,0.)):
        laterne(f.child(x,d,boden(x,d)),.78,1.6*p)
    for i in range(9):
        for x in (7.02,16.25):
            d = 12.6+i*2.
            laterne(f.child(x+.28,d,boden(x+.28,d)),.62,1.5 if i%3==1 else 0.)
    acc = 0.
    k = 0
    for (a,b),(c,e) in zip(bonn_seite,bonn_seite[1:]):
        l = hypot(c-a,e-b)
        while acc<l and a<8.4:
            x, d = a+(c-a)*acc/l+.42*(e-b)/l, b+(e-b)*acc/l-.42*(c-a)/l
            if x>-46.:
                laterne(f.child(x,d,-4.49),.5,1.4 if k%4==0 and -30.<x<8. else 0.)
                k += 1
            acc += 1.9
        acc -= l
    # The far bank only needs the lamps themselves and a few pools of light.
    b = Frame('Beuel • Lichter',0.,0.,0.)
    acc, k = 0., 0
    for (a,b0),(c,e) in zip(beueler_seite,beueler_seite[1:]):
        l = hypot(c-a,e-b0)
        while acc<l:
            x, d = a+(c-a)*acc/l, b0+(e-b0)*acc/l
            if -45.<x<5.5 and shore(x,d+.75)>.3 and boden(x,d+.75)>-4.6:
                b.tube((x,d+.75,-4.5),(x,d+.75,-4.2),.01,'Gusseisen',n=4)
                b.lump(x,d+.75,-4.17,.032,.032,.04,'Glühlampen',n=5,bands=2)
                if k%7==0 and -26.<x<5.:
                    b.light('Beuel • Ufer',(x,d+.7,-4.12),1.6,.15,'ffb868')
                k += 1
            acc += 1.35
        acc -= l
    for u,py,h,p in ((7.85,2.15,3.2,16.),(6.45,2.3,2.4,9.)):
        x,d = ground(u,py,WASSER+.55)
        strahler(f,'Rheinaue • Strahler',(x-1.9,d-2.6,-4.),(x,d,-4.4+h),p,.4,'bcd2ff')


def dunst(begin=9., far=72., strength=.36):
    """Cool air over everything behind the square, one step per block."""
    done = {'Fjord'}
    for ob in sc.objects:
        if ob.type!='MESH' or ob.name.startswith(('Valley','Sky','Afterglow')):
            continue
        for mat in ob.data.materials:
            if mat is None or mat.name in done or mat.name.startswith(('Range','Distance')):
                continue
            done.add(mat.name)
            nt = mat.node_tree
            out = nt.nodes['Material Output'].inputs['Surface']
            if not out.links:
                continue
            depth = nt.nodes.new('ShaderNodeVectorMath')
            depth.operation = 'DOT_PRODUCT'
            depth.inputs[1].default_value = xyz(0,1,0)
            nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],depth.inputs[0])
            fade = nt.nodes.new('ShaderNodeMapRange')
            for k,v in (('From Min',begin),('From Max',far),('To Max',strength)):
                fade.inputs[k].default_value = v
            nt.links.new(depth.outputs['Value'],fade.inputs[0])
            air, mix = nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeMixShader')
            for frame,phase in moments:
                key(air.inputs[0],'default_value',color(bd.AIR[phase]),frame)
            nt.links.new(fade.outputs[0],mix.inputs[0])
            nt.links.new(out.links[0].from_socket,mix.inputs[1])
            nt.links.new(air.outputs[0],mix.inputs[2])
            nt.links.new(mix.outputs[0],out)


group('10  •  Rhein und Siebengebirge')
gelaende()
rhein()
hoehen(*gebirge())
beuel()
group('20  •  Münsterplatz')
pflaster()
muenster()
postamt()
beethoven()
koepfe()
muensterplatz()
group('30  •  Markt, Bonngasse und Sterntor')
rathaus()
obelisk()
sterntor()
jesuitenkirche()
fahnen()
group('40  •  Hofgarten und Rheinaue')
schloss()
hofgarten()
museum(11.2,30.5)
kreuzkirche(16.6,24.)
poppelsdorf(25.5,30.)
rheinaue()
post_tower()
langer_eugen()
campus()
promenade()
suedbruecke()
flotte()
group('50  •  Altstadt und Südstadt')
reserviert()
altstadt()
suedstadt()
bauen()
group('60  •  Grün und Licht')
pflanzung()
friedhof()
lampen()
finish()
dunst()

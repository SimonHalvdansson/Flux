"""Geneva. The Jet d'Eau from above the Pâquis, looking south-east across the harbour (bearing about 140 degrees).

The jetty of the Bains des Pâquis leaves the right bank below the viewer, the fountain stands off the left bank behind it,
in line with the gap between the Petit and the Grand Salève, as it does on the map. Left of the gap follow Mont Blanc (127
degrees), the Môle (116) and, moved in from 80 degrees, the Voirons. The right half is folded in: the old town (187 degrees)
and the Mont-Blanc bridge (185 to 200) stand closer to the fountain than they do, and the quay of the right bank bends away
to meet the bridge. The evening sun is on the right. The bise blows from the left and carries the spray to the right.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import bpy
import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from country_homes import Frame, finish
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 12., 2.6
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
lac, skyline = -.5, .441                # the quays are at zero


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Crépi blanc','f3eee3','d8d0c1'), ('Crépi crème','eddfc3','d0bd98'), ('Crépi sable','dfcba8','bda680'), ('Crépi rosé','e3c3a8','c09c80'), ('Crépi gris','cfccc3','aaa69c'),
        ('Molasse','b9b79f','918f78'), ('Calcaire','ddd4c3','b9ae9a'), ('Calcaire gris','aaa79f','827f78'), ('Ardoise','6f7886','505864'), ('Zinc','9aa5ae','7a858f'),
        ('Cuivre vert','8cc0a8','649a85'), ('Béton blanc','f4f1e9','d8d3c8'), ('Béton','c2bdb2','98938a'), ('Enrochement','989187','6b655d'), ('Dalles','d2c9b9','b0a692'),
        ('Trottoir','b9b2a6','989085'), ('Asphalte','6d6f77','52545c'), ('Pelouse','7d9f52','587a3b'), ('Gravier','dccaa4','baa680'), ('Bois','a5764e','7a5336'),
        ('Ponton','bda78b','917d62'), ('Écorce','7a6a55','52443a'), ('Toit plat','8f8b87','6d6a68')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Blanc','fbf8f0'), ('Rouge','d0342c'), ('Jaune','f4c23a'), ('Marine','223a63'), ('Bleu','2f6fae'), ('Azur','78b4d2'), ('Vert','2f8a62'), ('Orange','ee7a30'), ('Noir','27282d'),
        ('Crème','f3e7cc'), ('Voile','f6efe0'), ('Peau','dda27b'), ('Peau brune','a36c49'), ('Cheveux','3b2b23'), ('Blond','b8955f'), ('Gomme','2c2c31'), ('Rose','de7290'), ('Turquoise','42b2ad'),
        ('Acajou','7c4a31'), ('Violet','8a68b8'), ('Carène','7c3a30'), ('Cordage','5a4a3e'), ('Porte','5a4436')):
    surface(name,tone,.55)
surface('Gravillon','a98f70',.95,texture=('8f7658',(4.,4.,4.),.006))
surface('Haie','4d7038',.9,texture=('35532a',(7.,7.,7.),.03))
surface('Fer','2f3438',.42,.4)
surface('Acier','b3bcbf',.4,.3)
surface('Laiton','e4b445',.3,.7)
surface('Verre','2d4657',.18,.3)
surface('Lanterne','ffd796',.32,glow=6.)
surface('Lumière','fff1cc',.3,glow=8.)
surface('Feu rouge','ff3b2d',.32,glow=6.)
city_pantiles('Tuile','b5654a','8d4836')
city_pantiles('Tuile brune','98604a','714234')
city_paving(material('Dalles'),.8,.8,radians(8.))
for name,tone,shade in (('Ardoises','66707f','525b69'),('Ardoises claires','8b96a3','737e8b')):       # the roofs near the viewer
    city_bond(surface(name,tone,.62,.05,(shade,(1.6,1.6,2.2),.01)),course=.1)


def lueur(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


vitres = []
for i,(base,shade,tint,gain) in enumerate((
        ('4d6b7f','2c4153','986549',.02), ('5d7280','313c4b','c78747',.05), ('466072','28323f','ffc065',.6),
        ('4c4d53','242429','ffbe73',1.6), ('594d47','2b2428','f0984a',1.25), ('655f5e','2c2b33','ffd292',2.))):
    vitres.append('Vitre %d'%i)
    surface(vitres[-1],base,.22,.2,(shade,(6.,6.,2.),.001))
    lueur(vitres[-1],tint,gain,(.4,.02,.2,.95,1.05))

surface('Fanal','f6eccf',.25)
lueur('Fanal','fff0c4',7.,(.35,.03,.16,.9,1.))

for family,tones in (
        ('Platane',('33502d','456434','5b7f3e','729447','8baa55','a6c062','c2d179')),
        ('Tilleul',('294529','375831','4a6e39','618542','7a9a50','95ae5e','b1c273'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def vitre(rng, lit=.3):
    return vitres[rng.choice((2,3,3,4,5)) if rng.random() < lit else rng.choice((0,0,1))]


# --- Plan geometry ---------------------------------------------------------------------------

def across(line, x):
    for (a,p),(b,q) in zip(line,line[1:]):
        if x <= b:
            return p+(q-p)*(x-a)/(b-a) if x > a else p
    return line[-1][1]


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(points[-1])
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


# The right bank from the Quai Wilson to the bridge, with the land on its right, and the left bank from left to right.
droite = [(-12.6,-76.),(-9.8,-65.),(-6.2,-55.6),(-1.8,-47.4),(2.6,-42.2),(7.,-38.6),(10.4,-33.6),(12.4,-27.),(13.9,-19.6),(15.8,-12.4),(18.6,-7.),(23.,-3.),(32.,.6)]
gauche = [(-46.,27.),(-32.,24.),(-22.,22.),(-14.,20.6),(-7.4,18.8),(-3.4,17.),(-.2,15.),(2.8,13.),(5.2,11.5),(7.4,10.8),(9.8,11.4),(13.,13.2),(18.,15.8),(27.,19.),(46.,22.4)]
quai = curve(droite,.5)
rive = curve(gauche,.5)
bord = [(p[0],p[1]) for p in rive]
_a = np.array([p[:2] for p in quai[:-1]])
_b = np.array([p[:2] for p in quai[1:]])


def terre(x, d):
    """Distance from the edge of the right bank, positive on land."""
    v, w = _b-_a, np.array((x,d))-_a
    t = np.clip((v*w).sum(1)/(v*v).sum(1),0.,1.)
    away = np.hypot(*(w-t[:,None]*v).T)
    i = int(np.argmin(away))
    return float(away[i])*(1. if v[i,1]*w[i,0]-v[i,0]*w[i,1] > 0 else -1.)


jet = 1.3, -7.                          # the nozzle, and the stone jetty that leads to it from the left bank
mole = [(1.1,-6.3),(-1.,1.),(-3.6,9.6),(-6.4,18.8)]
bains = [(3.,-42.8),(.2,-33.),(-3.2,-22.4),(-6.2,-14.4)]     # the jetty of the baths, with the lighthouse at its end
pont = (18.7,-7.2), (7.4,11.2)          # the axis of the Mont-Blanc bridge
cite = 9.8, 21.5                       # the old town on its hill

fronts = [(-46.,30.),(-32.,27.),(-22.,25.2),(-14.,24.),(-9.,22.6),(-5.,20.8),(-1.,18.9),(3.,17.),(6.4,15.2),(9.,14.5),(13.,15.8),(19.,18.9),(27.,22.),(46.,25.4)]      # the first row of houses

ville = bd.City('Rive gauche',31,near=14.,far=100.,top=skyline,level=.02,turn=.24,shrink=.4,cell=(6.4,5.2),storey=.29,pitch=.25,street=.44,warp=.14,haze=(.0,.34),start=12.)
ville.hill(*cite,6.2,2.15,5.2)
ville.hill(-19.,46.,13.,2.9,16.)        # Cologny
vieille = bd.City('Vieille-Ville',17,near=14.,far=100.,top=skyline,level=.02,turn=-.42,shrink=.4,cell=(2.9,2.5),storey=.215,pitch=.19,street=.2,warp=.2,haze=(.0,.34),start=14.)
vieille.ground = ville.ground


def en_ville(x, d):
    """Inside the old walls."""
    return hypot((x-cite[0])/6.,(d-cite[1]-.4)/5.) < 1. and d > across(fronts,x)+2.1


# --- Building blocks -------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def bande(name, line, t0, t1, z0, z1, mat, ends=(0,None)):
    """A strip along a bank, t metres inland on the right-hand side, with its heights at both edges."""
    part = line[ends[0]:ends[1]]
    f = Frame(name)
    for p,q in zip(part,part[1:]):
        a, b, c, e = beside(p,t0), beside(p,t1), beside(q,t1), beside(q,t0)
        f.face([(*a,z0),(*b,z1),(*c,z1),(*e,z0)],mat)


def visible(g):
    """Whether a wall that looks towards -d in this frame can be seen."""
    return -g.d.dot(xyz(0.,1.,0.)) < .2


def fenetres(g, w, n, h, travee, rng, *, z=0., rdc=None, cadre='Blanc', lit=.3, detail=1, saut=0):
    """Framed windows on a wall that looks towards -d. rdc is the colour of the awnings over the shops."""
    k = max(1,round(w/travee))
    a, b = .46*w/k, .6*h
    for j in range(saut,n):
        for i in range(k):
            x, y = ((i+.5)/k-.5)*w*.97, z+(j+.48)*h
            if j == 0 and rdc:
                panel(g,x,-.008,y-.02*h,.78*w/k,.72*h,vitre(rng,.8))
                if detail > 1:
                    g.face([(x-.4*w/k,-.02,y+.42*h),(x-.4*w/k,-.26,y+.2*h),(x+.4*w/k,-.26,y+.2*h),(x+.4*w/k,-.02,y+.42*h)],rdc)
                continue
            if detail > 1:
                g.box(x,-.012,y,a+.06,.036,b+.08,cadre)
                panel(g,x,-.033,y,a,b,vitre(rng,lit))
                panel(g,x,-.036,y,.014,b,cadre)
                panel(g,x,-.036,y+.14*h,a,.014,cadre)
                g.box(x,-.03,y-.5*b-.03,a+.1,.07,.025,'Calcaire')
            else:
                panel(g,x,-.004,y,a+.035,b+.045,cadre)
                panel(g,x,-.008,y,a,b,vitre(rng,lit))


def comble(f, w, l, z, h, mat, rng, *, travee=.4, detail=1, plat=.9):
    """A mansard: steep slopes with dormers below a low upper roof, and chimneys."""
    a, b, i = w/2+.05, l/2+.05, .4*h
    rings = [(a,b,z),(a-i,b-i,z+h),(max(.04,a-i-plat),max(.04,b-i-plat),z+1.28*h)]
    pts = [(s*p,t*q,e) for p,q,e in rings for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    f.shape(pts,[(4*j+k,4*j+(k+1)%4,4*j+4+(k+1)%4,4*j+4+k) for j in (0,1) for k in range(4)]+[(8,9,10,11)],mat)
    for k,(size,out) in enumerate(((w,l),(l,w),(w,l),(l,w))):
        g = f.child(0.,0.,0.,90.*k)
        if visible(g):
            m = max(1,round(size/travee/1.3))
            for j in range(m):
                x, y = ((j+.5)/m-.5)*size*.9, -out/2+.12*h
                g.box(x,y+.17*h,z+.42*h,.4*size/m,.44*h,.5*h,'Calcaire' if detail > 1 else mat)
                panel(g,x,y-.055*h,z+.42*h,.26*size/m,.38*h,vitre(rng,.35))
                if detail > 1:
                    g.box(x,y+.17*h,z+.69*h,.5*size/m,.52*h,.06*h,mat)
    m = max(1,round(w/1.7))
    for j in range(m):
        g = f.child(.76*w*((j+rng.uniform(.24,.76))/m-.5),rng.choice((-.2,.2))*l,z+1.05*h)
        k = .8*h if detail > 1 else 1.1*h
        g.box(0.,0.,.4*k,.62*k,.26*k,.9*k,'Calcaire gris')
        g.box(0.,0.,.86*k,.7*k,.33*k,.08*k,'Calcaire')
        for o in (-.2,0.,.2) if detail > 1 else ():
            g.tube((o*k,0.,.9*k),(o*k,0.,1.12*k),.07*k,'Tuile brune',.055*k,n=7)


def immeuble(f, w, l, n, h, mur, toit, rng, *, travee=.27, attique=.5, rdc='Marine', lit=.3, detail=1, cadre='Blanc'):
    """A stone house of the 19th century with shops, string courses, a cornice and a mansard or a flat roof. The front looks towards -d."""
    c, top = f.child(0.,l/2,0.), n*h
    c.box(0.,0.,top/2-.2,w,l,top+.4,mur)
    for k,(size,out) in enumerate(((w,l),(l,w),(w,l),(l,w))):
        g = c.child(0.,0.,0.,90.*k).child(0.,-out/2,0.)
        if visible(g):
            fenetres(g,size,n,h,travee,rng,rdc=rdc if k == 0 or detail > 1 else None,cadre=cadre,lit=lit,detail=detail)
    c.box(0.,0.,1.02*h,w+.05,l+.05,.05*h+.012,'Calcaire')
    if n > 3:
        c.box(0.,0.,(n-1)*h,w+.04,l+.04,.04*h+.01,'Calcaire')
    c.box(0.,0.,top,w+.13,l+.13,.09*h+.02,'Calcaire')
    if attique:
        comble(c,w,l,top+.04*h,attique,toit,rng,travee=travee,detail=detail)
    else:
        c.box(0.,0.,top+.09*h,w+.02,l+.02,.16*h,mur)
        c.box(0.,0.,top+.1*h,w-.1,l-.1,.16*h,toit)
        c.box(rng.uniform(-.2,.2)*w,.1*l,top+.3*h,.3*w,.34*l,.5*h,'Crépi gris')


def lampadaire(f, h=1.2, watts=0.):
    """A lamp post, with a real light if watts is given."""
    f.tube((0.,0.,0.),(0.,0.,h),.016*h,'Fer',.01*h,n=5)
    f.lump(0.,0.,1.03*h,.055*h,.055*h,.05*h,'Lanterne',n=7)
    if watts:
        f.light('Lampadaire',(0.,-.06,.94*h),watts,.12,'ffc27c')


def passant(f, rng, h=.3):
    h *= rng.uniform(.88,1.08)
    cloth = rng.choice(('Blanc','Blanc','Bleu','Rouge','Jaune','Azur','Vert','Rose','Marine','Orange','Turquoise'))
    legs, skin = rng.choice(('Marine','Marine','Crépi crème','Porte','Calcaire gris')), rng.choice(('Peau','Peau','Peau','Peau brune'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,h),.076*h,rng.choice(('Cheveux','Blond','Bois','Blanc')),.045*h,n=6)


def foule(name, spots, rng, h=.3):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.6*h
            passant(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def voiture(f, l, lack, fourgon=False):
    """A small car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lack)
    top = .42*k if fourgon else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if fourgon else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],lack if fourgon and i != 1 else 'Verre')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,lack)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Gomme',n=7)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Lumière')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Feu rouge')


def bus(f, l, rng, lack='Blanc', bande_='Bleu'):
    """An articulated trolleybus."""
    for a,b in ((-.5,-.03),(.03,.5)):
        m, n = (a+b)/2*l, (b-a)*l
        f.box(m,0.,.105*l,n,.15*l,.15*l,lack)
        f.box(m,0.,.125*l,n+.004,.153*l,.06*l,'Verre')
        f.box(m,0.,.05*l,n+.004,.153*l,.02*l,bande_)
        for s in (-1,1):
            f.tube((m+.12*n,s*.05*l,.03*l),(m+.12*n,s*.078*l,.03*l),.03*l,'Gomme',n=7)
    f.box(0.,0.,.1*l,.07*l,.13*l,.13*l,'Noir')
    for s in (-1,1):
        f.box(.502*l,s*.05*l,.05*l,.004*l,.025*l,.015*l,'Lumière')


def arbre(f, family, h, r, rng, count=13, name='Crown clusters • Quais', close=False):
    """A broadleaf tree: a short trunk below a full crown of sprays, paler towards the top."""
    f.tube((0.,0.,-.02),(.02*h,0.,h*.44),.042*h**.7,'Écorce',.028*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        c = 1.-2.*(i+.5)/count
        a, q = 2.39996*i+rng.uniform(-.3,.3), .56*r*sqrt(max(0.,1.-.86*c*c))
        q *= rng.uniform(.85,1.12)
        k = r*rng.uniform(.4,.5)
        crown.spray(q*cos(a),q*sin(a),h*(.6+.265*c+rng.uniform(-.02,.02)),k,k,.155*h*rng.uniform(.9,1.1),
                    '%s %d'%(family,max(1,min(5,round(3.1+1.3*c+rng.uniform(-.6,.6))))),rng,n=6,close=close)
    crown.finish_crown(first)


def lokal(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


bise = 6.                               # where the wind blows to. All cloth follows it, and moves in the app


def suisse(u, v):
    return 'Blanc' if min(abs(u-.5),abs(v-.5)) < .1 and max(abs(u-.5),abs(v-.5)) < .3 else 'Rouge'


ecu = ('..........','...##..oo.','.#.##..ooo','.####..o..','#####..oo.','.####..o..','#.###..o..','..###.ooo.','.#..#.ooo.','..........')


def geneve(u, v):
    """Half an eagle on gold, and a golden key on red."""
    c = ecu[min(9,int(10*v))][min(9,int(10*u))]
    return 'Noir' if c == '#' else 'Jaune' if c == 'o' or u < .5 else 'Rouge'


def drapeau(f, h, l, motif, o=0., hampe='Blanc', n=10):
    """A square flag on its pole. motif gives the colour of a cell from the hoist outwards and from the top down."""
    f.tube((0.,0.,0.),(0.,0.,h),.009+.006*h,hampe,.008,n=5)
    b, points = city_parts(), []
    for i in range(n+1):
        u = i/n
        for j in range(n+1):
            v = j/n
            curl = sin(u*7.4+.7*v+o)+.26*sin(u*14.-1.3*v)
            points.append((l*(.95+.02*curl)*u,.12*l*u*curl,-l*(v*.96+u*(.1+.07*curl))))
    cells = {}
    for i in range(n):
        for j in range(n):
            t = i*(n+1)+j
            cells.setdefault(motif((i+.5)/n,(j+.5)/n),[]).append((t,t+1,t+n+2,t+n+1))
    for tone,faces in cells.items():
        used = sorted({v for quad in faces for v in quad})
        slot = {v:i for i,v in enumerate(used)}
        b.add([points[i] for i in used],[tuple(slot[k] for k in quad) for quad in faces],tone)
    b.draw('Drapeaux',*lokal(f.p(0.,0.,.985*h)),radians(bise+4.*sin(3.*o)))['breeze'] = 1.


def fleurs(f, w, l, rng, tones=('Rose','Rouge','Blanc','Jaune')):
    """A bed of low flowers."""
    f.box(0.,0.,.02,w,l,.06,'Pelouse')
    for i in range(round(58*w*l)):
        f.lump(rng.uniform(-.47,.47)*w,rng.uniform(-.42,.42)*l,.07,.06,.06,.055,rng.choice(tones),rng,n=5,bands=2)


def parasol(f, r, tuch, h=.62):
    f.tube((0.,0.,0.),(0.,0.,h),.012,'Blanc',n=4)
    lathe(f,[(.78*h,r),(.8*h,.97*r),(1.05*h,.02)],tuch,8)


# --- The fountain ----------------------------------------------------------------------------

def lisse(a):
    a = np.clip(a,0.,1.)
    return a*a*(3.-2.*a)


def jet_d_eau(x, d, z, h, seed=11):
    """The column, the crown where it breaks up and the veil that the bise carries off, on one upright sheet.

    Every drop of the veil left the column at some share p of its height and has fallen along a slanting path since.
    """
    X, Z = np.meshgrid(np.linspace(-.1*h,.52*h,171),np.linspace(-.014*h,1.08*h,281),indexing='ij')
    t = Z/h
    def grain(a, b, k, octaves=4):
        return bd._fractal(a,b,seed+k,octaves,.56)
    mid = h*(.008*t+.05*np.clip(t,0,2)**3)
    half = h*(.0105+.036*np.clip(t,0,2)**1.3)
    billow = grain(X*2.9,Z*1.15,1)
    s = (X-mid)/(half*(1.+.62*billow*np.clip(t*2.,0,1)))
    core = lisse((1.2-np.abs(s))/.45)*lisse((1.+.055*grain(X*2.2,Z*.6,2)-t)/.06)
    q = (X-mid)/h
    lee = np.clip(q,0,None)
    p = t+(lee/.345)**(1/.7)
    fall = np.clip(p-t,0,None)
    warp = .35*grain(X*.9,Z*.7,8,3)
    streak = np.clip(.5+1.05*grain(p*13.+warp,fall*4.6+.8*warp,3,5),0,1.3)*(.8+.5*grain(X*.8,Z*.6,9,3))
    veil = (q > 0)*lisse((1.+.06*grain(p*3.,t*3.,4)-p)/.17)*lisse((p-.14)/.5)*np.exp(-.8*fall)*(.27+1.02*streak)
    # Break up the long strands as they fall. Leave room between them for
    # the houses and the light on the lake to show through.
    drift = grain(17*X+3.*Z,1.8*Z+2.*warp,13,3)
    veil *= np.clip(.99-.38*fall+.33*drift+.097*grain(31*X,8*Z,10,2),.42,1.12)
    lift = np.clip(-q,0,None)
    left = t+(lift/.05)**(1/.8)
    drops = (q <= 0)*lisse((.97-left)/.2)*lisse((left-.3)/.4)*lisse((t-.22)/.4)*(.1+.8*np.clip(.5+1.2*grain(X*4.,Z*.8,6),0,1))*.6
    mist = .85*np.exp(-np.clip(t,0,None)/(.022+.018*np.clip(grain(X*1.4,Z*.5,7)+.6,0,2)))*lisse((q+.055)/.05)*lisse((.36-q)/.3)
    mist = np.maximum(mist,.42*lisse((q+.023)/.12)*lisse((.398-q)/.25)
                      *lisse((.117+.094*grain(2.6*X,2.4*Z,15,3)-t)/.108))
    veil = np.clip(np.maximum(veil,drops),0,1)*.9
    cover = np.clip(1.-(1.-.985*core)*(1.-veil)*(1.-mist),0,1)*lisse((Z+.014*h)/(.012*h))
    # The veil lets light through. The column has a lit and a shaded side.
    round_ = np.clip(s,-1,1)
    dense = np.clip(core*1.2,0,1)
    evening = dense*(.5+.42*round_+.35*billow)+(1-dense)*(.62+.42*(streak-.5))
    dawn = dense*(.5-.42*round_+.35*billow)+(1-dense)*(.45+.42*(streak-.5))
    day = dense*(.72+.2*round_+.4*billow)+(1-dense)*(.7+.42*(streak-.5))
    mat = surface('Jet d’Eau • steam','eef2f6',.9)
    mat.cycles.emission_sampling = 'NONE'
    g = bd._Graph(mat)
    def read(label, out='Fac'):
        a = g.node('Attribute')
        a.attribute_name = label
        return a.outputs[out]
    sun = g.node('VectorMath',read('Éclat','Color'),(0,0,0),operation='DOT_PRODUCT')
    dark, bright = g.node('RGB').outputs[0], g.node('RGB').outputs[0]
    glow = g.node('Emission',g.blend(sun.outputs['Value'],dark,bright))
    night = {}
    for frame,phase in moments:
        use, low, k, high, m, lamps = dict(
            evening=((1,0,0),'aeb4d8',.95,'ffe6c8',2.9,.0), day=((0,0,1),'b9d0ec',1.15,'ffffff',2.7,0.), dawn=((0,1,0),'a7abd8',.72,'ffd9c4',1.55,.35),
            dusk=((1,0,0),'8f96cc',.6,'f2ecff',1.35,.9), night=((1,0,0),'8fa2d4',.62,'f3f6ff',1.75,1.))[phase]
        key(sun.inputs[1],'default_value',use,frame)
        key(dark,'default_value',color(low,k),frame)
        key(bright,'default_value',color(high,m),frame)
        night[phase] = lamps
    # The floodlights stand at the foot. Their light thins out on the way up.
    lit = g.math('MULTIPLY_ADD',g.math('SUBTRACT',read('Feu'),1.),g.daily(night),1.)
    g.set(glow.inputs[1],lit)
    end = g.nt.nodes['Material Output'].inputs['Surface']
    g.set(end,g.node('MixShader',read('Voile'),g.node('BsdfTransparent').outputs[0],glow.outputs[0]).outputs[0])
    X, Z = X+x, Z+z
    points = np.stack((C*X+S*d,-S*X+C*d,Z),-1).reshape(-1,3)
    nu, nv = X.shape
    i, j = np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij')
    k = (i*nv+j).ravel()
    faces = np.stack((k,k+nv,k+nv+1,k+1),1)
    # Leave out the empty air around the spray.
    faces = faces[cover.reshape(-1)[faces].max(1) > .004]
    used, faces = np.unique(faces,return_inverse=True)
    ob = mesh('Jet d’Eau • steam',points[used].tolist(),faces.reshape(-1,4).tolist(),mat,True)
    def save(label, kind, slot, data):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ones = np.ones(X.shape)
    save('Éclat','FLOAT_COLOR','color',np.stack([np.clip(v,0,1) for v in (evening,dawn,day)]+[ones],-1).reshape(-1,4)[used])
    save('Voile','FLOAT','value',cover.reshape(-1)[used])
    save('Feu','FLOAT','value',(1.45-.75*np.clip(t,0,1)-.35*(1-dense)).reshape(-1)[used])
    ob.visible_shadow = ob.visible_diffuse = False
    return ob


# --- Boats -----------------------------------------------------------------------------------

def coque(f, l, beam, tone, stripe, sheer=1., transom=False, deck='Bois'):
    """Swept hull along x with a sheer stripe and a gunwale."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(.05,1.,.76),(.27,.8,.86),(.42,.42,1.06),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.95,.3*top),(1.02,.85*top),(1.05,top))
        flanks = [[((u*.98 if j < 1 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,paint in enumerate((tone,tone,stripe)):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,paint)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],tone)
        last = flanks


def voile(f, a, b, c, belly, mat, n=4, stripe=None):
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
            f.face([low[i],low[i+1],up[i+1],up[i]],stripe if stripe and j in (1,2) else mat)


def voilier(f, l, stripe, wind=1., sails=True):
    """A sailing yacht, under sail or with a covered boom at her berth."""
    coque(f,l,.29*l,'Blanc',stripe,.85,True)
    f.box(-.02*l,0.,.13*l,.36*l,.17*l,.06*l,'Blanc')
    f.box(0.,0.,.135*l,.27*l,.176*l,.026*l,'Verre')
    m = 1.32*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.011*l,'Acier',.007*l,n=4)
    if not sails:
        f.tube((.06*l,0.,.25*l),(-.36*l,.03*l*wind,.265*l),.026*l,stripe,n=5)
        for x in (.5,-.48):
            f.tube((.08*l,0.,.98*m),(x*l,0.,.13*l),.0036*l,'Cordage',n=3)
        return
    f.tube((.08*l,0.,.23*l),(-.4*l,.06*l*wind,.25*l),.012*l,'Acier',n=4)
    voile(f,(.06*l,0.,.27*l),(-.39*l,.07*l*wind,.28*l),(.07*l,0.,.99*m),(0.,.09*l*wind,0.),'Voile',4,stripe)
    voile(f,(.5*l,0.,.17*l),(.02*l,.13*l*wind,.24*l),(.1*l,0.,.9*m),(0.,.08*l*wind,0.),'Voile',4)


def neptune(f, l):
    """The Neptune of 1904, the last stone barque of Geneva: a broad dark hull below two lateen sails."""
    coque(f,l,.31*l,'Acajou','Vert',.95,True)
    f.box(-.3*l,0.,.15*l,.16*l,.17*l,.07*l,'Bois')
    for x,k in ((.2*l,1.),(-.14*l,.94)):
        f.tube((x,0.,0.),(x+.02*l,0.,.72*l*k),.013*l,'Bois',.009*l,n=5)
        a, b = (x+.3*l*k,.02*l,.16*l), (x-.26*l*k,.02*l,1.02*l*k)
        f.tube(a,b,.011*l,'Bois',.005*l,n=5)
        voile(f,a,(x-.25*l*k,.13*l,.17*l),b,(0.,.09*l,0.),'Voile',5)
    for i in range(5):
        passant(f.child((.34-.16*i)*l,(-1)**i*.05*l,.115*l,60.*i),Random(i),.11*l)


def mouette(f, l, rng):
    """One of the small yellow and red ferries that cross the harbour."""
    coque(f,l,.31*l,'Jaune','Rouge',1.,True)
    f.box(-.04*l,0.,.19*l,.62*l,.2*l,.12*l,'Blanc')
    f.box(-.04*l,0.,.215*l,.6*l,.206*l,.07*l,vitres[3])
    f.box(-.04*l,0.,.27*l,.7*l,.26*l,.025*l,'Jaune')
    f.tube((-.4*l,0.,.13*l),(-.46*l,0.,.42*l),.008*l,'Bois',n=4)
    drapeau(f.child(-.44*l,0.,.13*l),.3*l,.2*l,suisse,1.,n=5)


def vapeur(f, l, rng):
    """A paddle steamer of the Belle Époque with x towards her straight bow."""
    k = l/75.                           # model metres for one metre of the ship
    def bloc(x, y, z, w, d, h, mat):
        f.box(k*x,k*y,k*(z+h/2),k*w,k*d,k*h,mat)
    rows, last = ((-37.4,.9,3.4),(-35.6,2.4,3.),(-30.,3.6,2.7),(-20.,4.2,2.5),(-2.,4.3,2.4),(14.,4.1,2.5),(25.,3.,2.8),(32.,1.6,3.2),(37.,.12,3.7)), None
    for x,b,h in rows:
        ring = [[(k*(x-(.6 if x > 30. and z < .5 else 0.)),s*k*b*w,k*z) for w,z in ((.82,-1.5),(.96,.5),(1.,.52),(1.,h-.5),(1.03,h-.48),(1.03,h))] for s in (-1,1)]
        if last:
            for i in (0,1):
                for j,tone in enumerate(('Carène','Blanc','Blanc','Laiton','Blanc')):
                    quad = [last[i][j],ring[i][j],ring[i][j+1],last[i][j+1]]
                    f.face(quad[::-1] if i else quad,tone)
            f.face([last[0][-1],ring[0][-1],ring[1][-1],last[1][-1]],'Bois')
        else:
            f.face(ring[0]+ring[1][::-1],'Blanc')
        last = ring
    # Main deck saloon on the sponsons, the promenade deck above it, and the first-class saloon aft.
    bloc(-3.,0.,2.4,54.,8.8,2.7,'Blanc')
    for s in (-1,1):
        g = f.child(k*-3.,s*k*4.4,0.,90.+90.*s)
        for i in range(24):
            panel(g,k*(i-11.5)*2.2,-.004,k*4.,k*1.5,k*1.2,vitre(rng,.8))
    bloc(-3.,0.,5.1,62.,10.2,.3,'Blanc')
    bloc(-19.,0.,5.4,20.,6.4,2.5,'Acajou')
    for s in (-1,1):
        g = f.child(k*-19.,s*k*3.2,0.,90.+90.*s)
        for i in range(9):
            panel(g,k*(i-4.)*2.1,-.004,k*6.9,k*1.5,k*1.2,vitre(rng,.85))
    bloc(-19.5,0.,8.3,27.,9.6,.2,'Voile')
    bloc(17.,0.,8.,17.,8.6,.2,'Voile')
    for x in (-32.,-25.,-18.,-11.,-7.,9.,17.,25.):
        for s in (-1,1):
            f.tube((k*x,s*k*4.4,k*5.4),(k*x,s*k*4.4,k*8.3),.12*k,'Blanc',n=4)
    for s in (-1,1):
        for z in (5.9,6.4):
            f.tube((-34.*k,s*k*5.,k*z),(28.*k,s*k*5.,k*z),.07*k,'Blanc',n=3)
        for i in range(32):
            f.tube(((-34.+2.*i)*k,s*k*5.,k*5.4),((-34.+2.*i)*k,s*k*5.,k*6.4),.06*k,'Blanc',n=3)
    # Paddle boxes with a golden fan.
    for s in (-1,1):
        n, r, x0, z0 = 12, 5.1, 1., 1.1
        arc = [(x0+r*cos(pi*i/n),z0+r*sin(pi*i/n)) for i in range(n+1)]
        for (a,b),(c,e) in zip(arc,arc[1:]):
            f.face([(k*a,s*k*4.2,k*b),(k*c,s*k*4.2,k*e),(k*c,s*k*7.7,k*e),(k*a,s*k*7.7,k*b)][::s],'Blanc')
        f.face([(k*a,s*k*7.7,k*b) for a,b in arc][::s],'Blanc')
        for i in range(1,n):
            a = pi*i/n
            f.tube((k*(x0+1.5*cos(a)),s*k*7.76,k*(z0+1.5*sin(a))),(k*(x0+4.3*cos(a)),s*k*7.76,k*(z0+4.3*sin(a))),.17*k,'Laiton',n=4)
        f.line([(k*(x0+4.9*cos(pi*i/n)),s*k*7.76,k*(z0+4.9*sin(pi*i/n))) for i in range(n+1)],.14*k,'Laiton',n=4)
    bloc(5.4,0.,5.4,5.,15.,.25,'Bois')
    bloc(6.,0.,5.6,3.6,4.6,2.6,'Acajou')
    bloc(6.,0.,6.8,3.7,4.7,1.1,'Verre')
    bloc(6.,0.,8.2,4.6,5.6,.25,'Blanc')
    f.tube((k*-1.,0.,k*5.),(k*-1.9,0.,k*14.4),1.15*k,'Crème',1.1*k,n=12)
    f.tube((k*-1.9,0.,k*14.4),(k*-2.1,0.,k*16.6),1.16*k,'Noir',1.16*k,n=12)
    for x in (-24.,24.):
        f.tube((k*x,0.,k*5.),(k*(x-.8),0.,k*20.),.16*k,'Bois',.1*k,n=4)
    for a,b in (((36.,0.,4.),(23.2,0.,19.8)),((23.2,0.,19.8),(-24.8,0.,19.8)),((-24.8,0.,19.8),(-37.,0.,5.))):
        n = round(abs(a[0]-b[0])/2.4)
        for i in range(n+1):
            t = i/n
            x, z = a[0]+(b[0]-a[0])*t, a[2]+(b[2]-a[2])*t-3.*t*(1.-t)*(abs(a[0]-b[0]) > 30.)
            if 0 < i < n:
                f.face([(k*(x-.7),0.,k*z),(k*(x+.7),0.,k*z),(k*x,k*.3,k*(z-1.7))],('Rouge','Blanc','Jaune','Rouge','Blanc','Azur')[i%6])
    drapeau(f.child(k*-37.,0.,k*3.),6.4*k,4.6*k,suisse,.6)
    drapeau(f.child(k*23.2,0.,k*18.),3.4*k,3.2*k,geneve,1.4,n=8)
    for x,s in ((-28.,1),(-28.,-1),(14.,1),(14.,-1)):
        coque(f.child(k*x,s*k*4.6,k*8.7),5.4*k,1.9*k,'Blanc','Bois',.8)
    for i in range(46):
        x, y = rng.uniform(-32.,28.), rng.choice((-1,1))*rng.uniform(3.5,4.7)
        p = f.child(k*x,k*y,k*5.4,rng.uniform(0.,360.))
        p.tube((0.,0.,0.),(0.,0.,1.35*k),.34*k,rng.choice(('Marine','Rouge','Blanc','Azur','Jaune','Rose')),.26*k,n=5)
        p.lump(0.,0.,1.6*k,.22*k,.22*k,.26*k,'Peau',n=5,bands=2)


# --- Water -----------------------------------------------------------------------------------

bateaux = [(5.9,-12.4,187.,5.7,1.),(2.6,-20.5,72.,1.7,.7),(-11.,-7.,20.,1.6,.6),(-14.6,-27.,200.,1.8,.6),(9.6,-24.,120.,1.6,.7)]     # x, d, heading, length, wake


def eau():
    """The lake: wind lanes, wakes, the foam below the fountain and the light of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0d4a66')
    ramp.color_ramp.elements[1].color = color('2b7f94')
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
    link(field('Risée'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('86bccb')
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
    for label,share in (('Couchant',dict(evening=1.2,dusk=.14)),('Levant',dict(dawn=.75))):
        node = math('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sun = math('ADD',*parts).outputs[0]
    link(math('MULTIPLY',sun,grain((2.4,2.4,1.),.5,.67)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(math('MULTIPLY',field('Écume'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fields = {'Écume':[],'Risée':[],'Couchant':[],'Levant':[]}
    def swell(i, j):
        d = -80.+110.*(j/250.)**.92
        half = 27.+.16*max(0.,d)
        x = -half+2.*half*i/170.
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        froth = 0.
        for a,b,yaw,l,power in bateaux:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                froth = max(froth,power*(rim+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        # Falling spray whips the lake up to the lee of the fountain.
        u, v = x-jet[0], d-jet[1]
        froth = max(froth,1.1*exp(-(u/.7)**2-(v/.7)**2),.8*exp(-((u-1.6)/2.2)**2-(v/.75)**2)*(.6+.4*sin(3.1*u+2.*sin(2.3*v))))
        fields['Écume'].append(min(1.,froth))
        away = min(1.,max(0.,(d+10.)/40.))
        fields['Risée'].append(max(0.,min(.6,(.1+.34*away)*(.5+.5*sin(.52*d+.9*sin(.11*x+.4)+.07*x)*cos(.27*d-.05*x+1.))+.1*away)))
        u = x*lens.scale(d)
        for label,place in (('Couchant',sunset),('Levant',sunrise)):
            fields[label].append(exp(-((u-place)/(1.1+.034*max(0.,16.-d)))**2)*min(1.,max(0.,(d+58.)/30.)))
        z = .013*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll)+.02*fields['Écume'][-1]
        if d > across(bord,x)+1.4 or terre(x,d) > 1.6:
            z -= 2.5                        # below the streets
        return xyz(x,d,lac+z)
    ob = grid_mesh('Le Léman',170,250,swell,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


# --- Banks -----------------------------------------------------------------------------------

def rives():
    """The walls and pavements of both banks."""
    for name,line,s in (('Quai • mur droit',quai,1.),('Quai • mur gauche',rive,-1.)):
        f = Frame(name)
        for p,q in zip(line,line[1:]):
            a, b, c, e = beside(p,0.), beside(q,0.), beside(q,s*.34), beside(p,s*.34)
            for quad in ([(*a,lac-.6),(*b,lac-.6),(*b,.1),(*a,.1)],[(*a,.1),(*b,.1),(*c,.1),(*e,.1)],[(*e,.1),(*c,.1),(*c,-.05),(*e,-.05)]):
                f.face(quad[::-1 if s > 0 else 1],'Calcaire')
    bande('Worn stone',quai,.34,2.5,.02,.02,'Dalles')
    f = Frame('Road bed')
    for i in range(-14,34):
        for j in range(-82,4):
            if terre(i+.5,j+.5) > 1.5:
                f.face([(i,j,-.02),(i+1,j,-.02),(i+1,j+1,-.02),(i,j+1,-.02)],'Trottoir')
    f, g = Frame('Quay coping'), Frame('Northern shore')
    xs = [-46.+.5*i for i in range(185)]
    for a,b in zip(xs,xs[1:]):
        f.face([(a,across(bord,a)+.2,.02),(b,across(bord,b)+.2,.02),(b,across(fronts,b)+.4,.02),(a,across(fronts,a)+.4,.02)],'Dalles')
        # The shopfronts sit lower than the quay at the bend behind the
        # flower clock. Return the stone facing down to the street there.
        if 5.5 <= a < 9.:
            y, z = across(fronts,a)+.4, across(fronts,b)+.4
            f.face([(a,y,.02),(b,z,.02),(b,z,-.48),(a,y,-.48)],'Calcaire')
            f.face([(a,y,-.015),(b,z,-.015),(b,z+1.1,-.16),(a,y+1.1,-.16)],'Dalles')
        for r0,r1 in ((.3,2.),(2.,5.),(5.,10.),(10.,20.)):
            g.face([(x,across(fronts,x)+r,ville.ground(x,across(fronts,x)+r)-.12) for x,r in ((a,r0),(b,r0),(b,r1),(a,r1))],bd._matter('9a9488',(14.,.0,100.,.34)).name)


def digue(name, points, w, top, mat, cap):
    """A causeway through (x, d) points, with walls down to the lake bed."""
    f, line = Frame(name), curve(points,.6)
    for p,q in zip(line,line[1:]):
        a, b, c, e = beside(p,-w/2), beside(p,w/2), beside(q,w/2), beside(q,-w/2)
        f.face([(*a,top),(*b,top),(*c,top),(*e,top)],cap)
        f.face([(*e,lac-.4),(*a,lac-.4),(*a,top),(*e,top)][::-1],mat)
        f.face([(*b,lac-.4),(*c,lac-.4),(*c,top),(*b,top)][::-1],mat)
    for p,s in ((line[0],1),(line[-1],-1)):
        a, b = beside(p,-w/2), beside(p,w/2)
        f.face([(*a,lac-.4),(*b,lac-.4),(*b,top),(*a,top)][::s],mat)
    return line


# --- Landmarks -------------------------------------------------------------------------------

def phare(f, h):
    """The white lighthouse of the Pâquis: an eight-sided tower, a gallery and a green lantern."""
    lathe(f,[(0.,.26*h),(.05*h,.26*h),(.05*h,.2*h),(.1*h,.19*h),(.66*h,.125*h)],'Béton blanc',8)
    lathe(f,[(.64*h,.13*h),(.68*h,.2*h),(.71*h,.2*h)],'Béton blanc',8)
    for i in range(8):
        a = pi/8+i*pi/4
        f.tube((.19*h*cos(a),.19*h*sin(a),.71*h),(.19*h*cos(a),.19*h*sin(a),.79*h),.006*h,'Blanc',n=4)
        b = a+pi/4
        f.tube((.19*h*cos(a),.19*h*sin(a),.79*h),(.19*h*cos(b),.19*h*sin(b),.79*h),.006*h,'Blanc',n=4)
    lathe(f,[(.71*h,.09*h),(.86*h,.09*h)],'Fanal',8)
    for i in range(8):
        a = pi/8+i*pi/4
        f.tube((.092*h*cos(a),.092*h*sin(a),.7*h),(.092*h*cos(a),.092*h*sin(a),.86*h),.008*h,'Cuivre vert',n=4)
    for i in range(8):
        g = f.child(0.,0.,0.,45.*i)
        if visible(g):
            for z,r in ((.26,.158),(.47,.14)):
                panel(g,0.,-(r*h*cos(pi/8)+.012),z*h,.05*h,.085*h,'Blanc')
                panel(g,0.,-(r*h*cos(pi/8)+.016),z*h,.03*h,.06*h,vitres[3])
    panel(f,0.,-.2*h*cos(pi/8)-.01,.115*h,.1*h,.13*h,'Porte')
    lathe(f,[(.85*h,.13*h),(.88*h,.12*h),(.94*h,.07*h),(.97*h,.015*h),(1.02*h,.012*h)],'Cuivre vert',8)


def lancette(g, x, z, w, h, mat, o=0.):
    """A pointed opening on a wall that looks towards -d."""
    g.face([(x+a*w,-o,z+b*w+c*h) for a,b,c in ((-.5,0.,0.),(.5,0.,0.),(.5,-.9,1.),(.34,-.4,1.),(0.,0.,1.),(-.34,-.4,1.),(-.5,-.9,1.))],mat)


def cathedrale(f, k, rng):
    """Saint-Pierre, with x from the porch in the west to the choir. The north side looks towards -d. k: metres of the model for one real metre."""
    def bloc(x, d, z, w, l, h, mat='Molasse'):
        f.box(k*x,k*d,k*(z+h/2),k*w,k*l,k*h,mat)
    def toit(x0, x1, w, z, h, mat='Tuile brune', along=True):
        """A gabled roof along x, or across it."""
        pts = [(x0,-w/2,z),(x1,-w/2,z),(x1,w/2,z),(x0,w/2,z),(x0,0.,z+h),(x1,0.,z+h)] if along else [
            (x0,-w/2,z),(x1,-w/2,z),(x1,w/2,z),(x0,w/2,z),((x0+x1)/2,-w/2,z+h),((x0+x1)/2,w/2,z+h)]
        faces = [(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)] if along else [(0,4,5,3),(1,2,5,4),(0,1,4),(2,3,5)]
        f.shape([tuple(k*c for c in p) for p in pts],faces,mat)
    def baie(g, x, z, w, h, lit=.4):
        lancette(g,k*x,k*(z-.4),k*(w+.9),k*(h+1.),'Calcaire',.004)
        lancette(g,k*x,k*z,k*w,k*h,vitre(rng,lit),.009)
    def contrefort(g, x, h, out=1.5, w=1.3):
        g.box(k*x,-k*out/2,k*(h/2-3.),k*w,k*out,k*(h+6.),'Molasse')
        g.shape([(k*(x+a*w/2),k*b,k*c) for a in (-1,1) for b,c in ((-out-.1,h),(0.,h),(0.,h+1.6))],[(0,2,1),(3,4,5),(0,3,5,2)],'Calcaire')
    bloc(-13.,0.,-6.,35.,22.,16.)                   # aisles
    bloc(-13.,0.,10.,35.,11.,9.)                    # nave
    bloc(-13.,0.,18.6,35.2,11.6,.6,'Calcaire')
    toit(-30.8,5.,12.6,19.2,7.6)
    for s in (-1,1):                                # lean-to roofs of the aisles
        f.face([(k*a,s*k*b,k*c) for a,b,c in ((-30.6,11.4,10.),(4.6,11.4,10.),(4.6,5.5,13.),(-30.6,5.5,13.))][::-s],'Tuile brune')
        g = f.child(0.,s*k*11.,0.,0. if s < 0 else 180.)
        if visible(g):
            for i in range(6):
                x = -s*(-27.4+5.7*i)
                baie(g,x,3.,1.9,5.2)
                contrefort(g,x+2.85,8.8)
            e = f.child(0.,s*k*5.5,0.,0. if s < 0 else 180.)
            for i in range(6):
                for o in (-1.1,0.,1.1):
                    baie(e,-s*(-27.4+5.7*i)+o,13.9,.75,3.2+.7*(o == 0.))
    bloc(22.,0.,-6.,16.,11.,25.)                    # choir
    bloc(20.,0.,-6.,12.,19.,15.)
    toit(12.,30.,12.6,19.2,7.6)
    apse = f.child(k*30.,0.,0.)
    lathe(apse,[(-6.*k,5.8*k),(18.6*k,5.8*k),(18.6*k,6.3*k),(19.2*k,6.3*k),(26.8*k,.2*k)],'Molasse',10)
    lathe(apse,[(19.25*k,6.5*k),(26.9*k,.25*k)],'Tuile brune',10)
    for i in range(10):
        g = apse.child(0.,0.,0.,36.*i)
        if visible(g) and i in (0,1,2,3,4,5):
            e = g.child(0.,-k*5.8*cos(pi/10),0.)
            baie(e,0.,5.,1.7,11.)
            contrefort(apse.child(0.,0.,0.,36.*i+18.).child(0.,-k*5.7,0.),0.,14.,1.3,1.)
    bloc(9.,0.,-6.,10.,36.,25.)                     # transept
    toit(3.6,14.4,37.,19.2,7.,'Tuile brune',False)
    for s,h in ((-1,39.),(1,37.)):
        w, t = 9.4, f.child(k*9.,s*k*15.,0.)
        t.box(0.,0.,k*(h-6.)/2,k*w,k*w,k*(h+6.),'Molasse')
        for z in (19.6,27.6,h-.2):
            t.box(0.,0.,k*z,k*(w+.9),k*(w+.9),k*.7,'Calcaire')
        for i in range(4):
            g = t.child(0.,0.,0.,90.*i).child(0.,-k*w/2,0.)
            t.box(k*4.4*(1 if i in (0,1) else -1),k*4.4*(1 if i in (1,2) else -1),k*(h-6.)/2,k*1.7,k*1.7,k*(h+6.),'Molasse')
            if visible(g):
                for x in (-2.,2.):
                    baie(g,x,29.4,1.9,h-32.,.0)
                    lancette(g,k*x,k*21.4,k*2.2,k*5.,'Calcaire',.004)
                    lancette(g,k*x,k*21.8,k*1.5,k*4.2,'Calcaire gris',.008)
                baie(g,0.,6.,4.2,10.)
                g.box(0.,-.4*k,k*(h+.9),k*(w+.8),k*.7,k*1.5,'Calcaire')
                for j in range(5):
                    g.box(k*(j-2.)*2.3,-.4*k,k*(h+2.1),k*1.1,k*.7,k*1.,'Calcaire')
        lathe(t,[(h*k,6.*k),((h+5.6)*k,.25*k)],'Ardoise',4)
        t.tube((0.,0.,k*(h+5.)),(0.,0.,k*(h+8.4)),.2*k,'Laiton',n=4)
    drum = f.child(k*9.,0.,0.)                      # the needle of 1898 over the crossing
    lathe(drum,[(20.*k,3.3*k),(27.*k,3.1*k),(27.*k,3.7*k),(27.8*k,3.7*k),(28.*k,2.9*k),(31.6*k,2.7*k),(31.6*k,3.4*k),(32.4*k,3.4*k)],'Cuivre vert',8)
    lathe(drum,[(32.4*k,2.9*k),(37.*k,1.9*k),(51.*k,.14*k)],'Cuivre vert',8)
    for i in range(8):
        g = drum.child(0.,0.,0.,45.*i)
        if visible(g):
            lancette(g,0.,k*28.2,k*1.3,k*3.2,'Noir',k*2.9*cos(pi/8)+.004)
            g.shape([(k*a,-k*b,k*c) for a,b,c in ((-1.1,3.,32.4),(1.1,3.,32.4),(0.,3.,36.),(0.,1.4,36.))],[(0,1,2),(1,3,2),(3,0,2)],'Cuivre vert')
    drum.tube((0.,0.,k*50.6),(0.,0.,k*54.),.18*k,'Laiton',n=4)
    bloc(-33.4,0.,-6.,6.,21.,20.9,'Calcaire')      # the porch of 1756
    for i in range(6):
        y = (i-2.5)*3.5
        lathe(f.child(k*-39.4,k*y,0.),[(-6.*k,1.*k),(0.,.95*k),(11.6*k,.8*k),(12.4*k,1.15*k),(13.*k,1.15*k)],'Calcaire',10)
    bloc(-38.,0.,13.,5.2,20.4,1.8,'Calcaire')
    toit(-40.9,-30.4,21.6,14.8,5.,'Calcaire')
    bloc(-40.,0.,-6.,5.,22.,6.2,'Calcaire')


def eglise_russe(f, h):
    """The Russian church: a white cube below golden onions."""
    f.box(0.,0.,.18*h,.5*h,.5*h,.44*h,'Crépi blanc')
    f.box(0.,0.,.4*h,.54*h,.54*h,.03*h,'Calcaire')
    for k in range(4):
        g = f.child(0.,0.,0.,90.*k)
        g.box(0.,-.25*h,.2*h,.22*h,.1*h,.36*h,'Crépi blanc')
        lancette(g,0.,.1*h,.09*h,.2*h,vitres[4],.304*h)
    for x,y,r,t in ((0.,0.,.1,.62),(-.17,-.17,.055,.5),(.17,-.17,.055,.5),(-.17,.17,.055,.5),(.17,.17,.055,.5)):
        g = f.child(x*h,y*h,0.)
        lathe(g,[(.4*h,.8*r*h),(t*h,.8*r*h)],'Crépi blanc',10)
        lathe(g,[(t*h,.85*r*h),((t+.5*r)*h,1.2*r*h),((t+1.1*r)*h,1.15*r*h),((t+1.9*r)*h,.4*r*h),((t+2.8*r)*h,.04*r*h),((t+3.6*r)*h,.03*r*h)],'Laiton',12)


def pont_du_mont_blanc(rng):
    """Low arches from bank to bank, with parapets, lamps, trolleybuses and the flags of Switzerland and Geneva."""
    (a,b), (p,q) = pont
    n, w = hypot(p-a,q-b), 2.1
    f = Frame('Pont du Mont-Blanc',(a+p)/2,(b+q)/2,0.,degrees(atan2(q-b,p-a))-180.)
    f.box(0.,0.,.1,n,w,.12,'Calcaire gris')
    f.box(0.,0.,.17,n,w-.56,.03,'Asphalte')
    for i in range(12):
        x = (i-5.5)*n/12
        f.box(x+n/24,0.,-.4,.16,w+.2,.9,'Calcaire')
        for s in (-1,1):
            pts = [(x+n/24*.9*cos(pi*j/8),s*w/2,-.42+.42*sin(pi*j/8)) for j in range(9)]
            for (u,y,z),(v,_,e) in zip(pts,pts[1:]):
                f.face([(u,y,.04),(v,y,.04),(v,y,e),(u,y,z)][::-s],'Zinc')
    for s in (-1,1):
        f.box(0.,s*(w/2-.03),.24,n,.05,.16,'Calcaire gris')
        f.box(0.,s*(w/2-.03),.335,n,.07,.03,'Calcaire')
        f.box(0.,s*(w/2-.2),.2,n,.32,.04,'Trottoir')
        for i in range(11):
            x = (i-5.)*n/12+n/24*(s > 0)
            drapeau(f.child(x+n/24,s*(w/2-.12),.3),1.5,.62,(suisse,geneve)[(i+(s > 0))%2],1.7*i+s)
        for i in range(6):
            lampadaire(f.child((i-2.5)*n/6,s*(w/2-.1),.3),.95,16. if (i+(s > 0))%2 else 0.)
    f.box(0.,0.,.19,n,.03,.005,'Blanc')
    for i,(x,lane) in enumerate(((-8.6,1),(-5.8,-1),(-3.4,1),(-1.,1),(1.4,-1),(3.6,-1),(5.2,1),(8.4,-1),(9.6,1))):
        voiture(f.child(x,lane*.36,.185,0. if lane > 0 else 180.),.56,('Rouge','Blanc','Noir','Azur','Acier','Marine','Blanc','Jaune','Acier')[i])
    bus(f.child(-7.,-.36,.185,180.),1.75,rng)
    bus(f.child(6.8,.36,.185),1.75,rng)
    foule('Pont • Passants',[(*lokal(f.p(rng.uniform(-9.6,9.6),s*(w/2-.24),0.))[:2],.22,rng.choice((1,1,2,3))) for s in (-1,1) for _ in range(15)],rng,.2)


def ile_rousseau(rng):
    """The poplar island behind the bridge."""
    f = Frame('Île Rousseau',16.4,2.2,0.,-54.)
    loop = [(1.7*cos(2*pi*i/22),.95*sin(2*pi*i/22)) for i in range(22)]
    prism(f,loop,lac-.4,.05,'Calcaire','Gravier')
    f.box(0.,-1.6,.02,.34,1.7,.08,'Calcaire gris')
    f.box(-.5,.1,.35,.7,.5,.6,'Crépi crème')
    f.box(-.5,.1,.7,.86,.66,.1,'Ardoise')
    for i in range(9):
        a = 2*pi*i/9+.2
        g = f.child(1.35*cos(a),.66*sin(a),.05)
        arbre(g,'Tilleul',rng.uniform(1.9,2.5),.42,rng,7,'Crown clusters • Rousseau')


# --- The baths and the jetties ---------------------------------------------------------------

surface('Buvette • opaline','fff1d4',.42)
lueur('Buvette • opaline','ffb04f',3.4,(.63,.08,.84,1.,1.))
surface('Bouée','ff4c1c',.29)


def terrasse(f):
    """The summer buvette and swimming pontoon at the Bains des Pâquis."""
    rng = Random(1932)
    g = f.child(15.6,.5,.02)
    # A ring of fabric sunshades, with a short scalloped skirt.
    for i in range(32):
        a,b = i*pi/16,(i+1)*pi/16
        def at(t,r,h):
            return r*cos(t),r*sin(t),h
        tone = 'Rouge' if i%2 else 'Blanc'
        g.face([at(a,1.29,.478),at(b,1.29,.478),at(b,1.067,.633),at(a,1.067,.633)],tone)
        g.face([at(a,1.29,.41),at((a+b)/2,1.29,.382),at(b,1.29,.41),
                at(b,1.29,.478),at(a,1.29,.478)],tone)
        if i%2:
            g.lump(*at(a,1.17,.332),.038,.038,.048,'Buvette • opaline',n=6,bands=2)
        g.tube(at(a,1.053,.694),at(b,1.053,.694),.014,'Laiton',n=4)
    # Strings above the courtyard and the front row of cabins.
    for v,z in ((2.88,.85),(-1.274,.036)):
        for i in range(5):
            g = f.child(11.16+2*i,v,z)
            g.tube((0,0,0),(0,0,.744),.018,'Fer',n=5)
            if i==4: break
            def cable(t):
                return 2*t,0.,.744-.205*4*t*(1-t)
            for j in range(8):
                p,q = cable(j/8),cable((j+1)/8)
                g.tube(p,q,.008,'Fer',n=3)
                if j%2:
                    g.lump(p[0],0,p[2]-.066,.057,.057,.076,
                           'Buvette • opaline' if j!=3 else 'Rouge',n=7)
    # Slatted floating dock, ladder, striped towels, ropes and life rings.
    g = f.child(14.4,4.7,lac+.17)
    for i in range(38):
        g.box((i-18.5)*.157,0,.009,.149,.89,.018,'Ponton' if i%3 else 'Bois')
    for i,tone in enumerate(('Azur','Rouge','Jaune','Turquoise','Orange')):
        h = g.child(-2.12+i*.975,.04,.021,rng.uniform(-8,12))
        h.box(0,0,.007,.42,.65,.014,tone)
        for s in (-1,1):
            h.box(0,s*.242,.017,.424,.05,.007,'Blanc')
        if i in (0,2,3):
            parasol(h.child(-.1,-.217,.023),.348,tone,.548)
            passant(h.child(.28,.117,.02,40.),rng,.302)
    for s in (-1,1):
        h = g.child(s*2.86,0,0)
        for side in (-1,1):
            h.tube((side*.091,.16,0),(side*.091,.16,.195),.014,'Acier',n=5)
            h.tube((side*.091,.16,.195),(side*.091,.53,.195),.014,'Acier',n=5)
            h.tube((side*.091,.53,.195),(side*.091,.53,-.28),.014,'Acier',n=5)
            h.tube((side*.128,-.4,-.24),(side*.128,-.4,.464),.017,'Blanc',n=5)
        for j in range(3):
            h.tube((-.09,.53,.064-j*.113),(.09,.53,.064-j*.113),.012,'Acier',n=5)
        def ring(a):
            return .166*cos(a),-.352,.271+.166*sin(a)
        for j in range(16):
            h.tube(ring(j*pi/8),ring((j+1)*pi/8),.048,'Bouée' if j%4 else 'Blanc',n=5)
    for u in (11.52,17.41):
        g = f.child(u,3.97,lac+.38)
        g.tube((0,0,-.42),(0,0,.69),.025,'Fer',n=5)
        g.lump(0,0,.69,.081,.081,.11,'Buvette • opaline',n=6)
        lamp('Bains • ponton',g.p(0,.32,.59),5.8,.19,'ffb35d').visible_glossy=False
    for i in range(23):
        u,v = 11.+.3*i,6.45+.12*sin(i*.52)
        f.lump(u,v,lac+.029,.063,.063,.067,'Bouée' if i%4 else 'Blanc',n=6,bands=2)


def bains_des_paquis(rng):
    """The white concrete baths of 1932 on their jetty: cabins round a court, the rotunda, a beach and the diving tower."""
    (a,b), (p,q) = bains[0], bains[-1]
    turn = degrees(atan2(q-b,p-a))
    f = Frame('Bains des Pâquis',a,b,0.,turn)
    f.box(15.,1.1,-.45,11.6,5.6,.9,'Béton')
    f.box(15.,1.1,.012,11.4,5.4,.024,'Dalles')
    def aile(x, y, w, l, h, k, portes='Turquoise'):
        """A wing of cabins under a thin flat roof, with doors on the long side towards -d."""
        g = f.child(x,y,.02,k)
        g.box(0.,0.,h/2,w,l,h,'Béton blanc')
        g.box(0.,0.,h+.03,w+.22,l+.26,.06,'Blanc')
        g.box(0.,0.,h+.07,w+.1,l+.14,.02,'Toit plat')
        n = max(2,round(w/.42))
        for e,o in ((g.child(0.,-l/2,0.),True),(g.child(0.,l/2,0.,180.),False)):
            for i in range(n):
                u = ((i+.5)/n-.5)*w*.96
                if o:
                    panel(e,u,-.008,.3*h,.6*w/n,.6*h,portes if i%4 else 'Blanc')
                panel(e,u,-.008,.78*h,.66*w/n,.2*h,vitre(rng,.6))
        for s in (-1,1):
            e = g.child(s*w/2,0.,0.,90.*s)
            panel(e,0.,-.008,.56*h,.62*l,.36*h,vitre(rng,.8))
    aile(10.1,.6,3.9,.95,.78,90.+180.)
    aile(15.2,3.25,8.6,.95,.72,0.)
    aile(20.1,.7,3.6,.9,.78,90.+180.)
    # The rotunda with its sun terrace.
    g = f.child(15.6,.5,.02)
    lathe(g,[(0.,1.02),(.1,1.02)],'Béton blanc',20)
    lathe(g,[(.1,.98),(.56,.98)],'Verre',20)
    for i in range(20):
        t = 2*pi*i/20
        g.box(.99*cos(t),.99*sin(t),.33,.05,.05,.48,'Blanc')
    lathe(g,[(.56,1.16),(.68,1.16)],'Blanc',20)
    lathe(g,[(.681,1.04),(.685,1.04)],'Dalles',20)
    for i,tone in enumerate(('Jaune','Voile','Rouge','Voile','Jaune')):
        parasol(g.child(.62*cos(1.25*i),.62*sin(1.25*i),.68),.27,tone,.42)
    g.light('Bains',(-1.6,-.3,.9),16.,.2,'ffd9a0')
    g.light('Bains',(2.2,1.2,.9),16.,.2,'ffd9a0')
    # The diving tower on the lake side, and a floating deck.
    g = f.child(20.6,3.5,0.)
    for x in (-.2,.2):
        g.box(x,0.,.8,.09,.5,2.6,'Béton blanc')
    for z,r in ((.62,1.),(1.2,1.2),(2.06,1.5)):
        g.box(0.,.3+.2*r,z,.46,.7*r,.05,'Blanc')
        g.tube((-.22,.3+.52*r,z+.2),(-.22,-.2,z+.2),.012,'Acier',n=4)
        g.tube((.22,.3+.52*r,z+.2),(.22,-.2,z+.2),.012,'Acier',n=4)
    f.box(14.4,4.7,lac+.1,6.,.9,.14,'Ponton')
    f.box(23.2,1.6,lac+.1,3.,.8,.14,'Ponton')
    terrasse(f)
    # The beach to the lee of the jetty.
    strand = Frame('Fine shingle',a,b,0.,turn)
    n = 14
    for i in range(n):
        x0, x1 = 2.4+6.6*i/n, 2.4+6.6*(i+1)/n
        o0, o1 = (.9+1.9*sin(pi*min(1.,max(0.,t/n)))**.6 for t in (i,i+1))
        strand.face([(x0,-.7,-.03),(x0,-o0,lac-.12),(x1,-o1,lac-.12),(x1,-.7,-.03)],'Gravier')
    spots, tones = [], ('Rouge','Jaune','Azur','Rose','Blanc','Turquoise','Orange')
    for i in range(34):
        x, y = rng.uniform(10.8,19.4), rng.choice((rng.uniform(-1.5,-.7),rng.uniform(1.6,2.5)))
        g = f.child(x,y,.03,rng.uniform(-30.,30.))
        g.box(0.,0.,.01,.16,.36,.012,rng.choice(tones))
        if i%2:
            g.box(0.,-.02,.035,.07,.26,.04,'Peau')
            g.lump(0.,.14,.04,.035,.035,.035,'Cheveux',n=5,bands=2)
    for i in range(30):
        x, y = rng.uniform(9.6,20.6), rng.choice((-1.35,1.9,2.2,.9))
        spots.append((*lokal(f.p(x,y,0.))[:2],.03,rng.choice((1,1,2,2,3))))
    for i in range(16):
        x, y = rng.uniform(3.2,8.4), rng.uniform(-1.7,-.8)
        spots.append((*lokal(f.p(x,y,0.))[:2],-.12,rng.choice((1,1,2))))
    for i in range(26):
        x = rng.uniform(.6,29.)
        if not 9. < x < 21.:
            spots.append((*lokal(f.p(x,rng.uniform(-.55,.55),0.))[:2],-.05,rng.choice((1,2,2,3))))
    foule('Bains • Baigneurs',spots,rng,.24)
    # Heads of swimmers between the jetty and the yachts.
    g = Frame('Bains • Nageurs',a,b,lac,turn)
    for i in range(18):
        x, y = rng.uniform(4.,22.), rng.choice((rng.uniform(-5.,-2.9),rng.uniform(5.4,7.4)))
        if y>0 and 11.<x<17.8:
            y = 5.43+.38*(y-5.4)
        g.lump(x,y,.03,.05,.05,.055,rng.choice(('Cheveux','Blond','Rouge','Blanc','Peau')),n=6,bands=2)
        g.box(x-.12,y,.01,.2,.12,.02,'Peau')
    for i in range(9):
        x = 1.2+3.4*i
        if not 9. < x < 21.:
            lampadaire(f.child(x,.62,-.06),.95,9. if i%3 != 1 else 0.)
    for i,m in enumerate((suisse,geneve,suisse)):
        drapeau(f.child(9.,-.6+.9*i,.02),1.5,.5,m,.9*i,n=8)


def port_des_paquis(rng):
    """Pontoons and yachts between the jetty and the Quai Wilson."""
    f, g = Frame('Port des Pâquis • Pontons'), Frame('Port des Pâquis • Voiliers')
    for x,d,l,turn in ((-4.9,-51.2,7.2,157.),(-8.2,-58.4,6.8,157.)):
        h = f.child(x,d,lac+.14,turn)
        h.box(l/2,0.,0.,l,.4,.1,'Ponton')
        k = g.child(x,d,lac+.02,turn)
        for i in range(int((l-1.5)/.72)):
            for s in (-1,1):
                if rng.random() < .93:
                    w = rng.uniform(1.35,1.75)
                    voilier(k.child(1.5+.72*i,s*(.26+.5*w),0.,-90.*s),w,rng.choice(('Marine','Bleu','Rouge','Vert','Marine','Noir')),1.,False)
        for u in (.5,l-.3):
            lampadaire(h.child(u,.1,.05),.85,7. if u > 1. else 0.)


def jetee_des_eaux_vives(rng):
    """The stone jetty with the pumps of the fountain at its head."""
    line = digue('Jetée des Eaux-Vives',mole,.9,-.12,'Enrochement','Dalles')
    f = Frame('Jetée • Tête',line[0][0],line[0][1],-.12)
    lathe(f,[(lac-.3,.95),(.035,.85)],'Enrochement',12)
    f.box(.12,.1,.12,.5,.4,.24,'Béton blanc')
    f.box(.12,.1,.26,.56,.46,.04,'Calcaire gris')
    lathe(f.child(jet[0]-line[0][0],jet[1]-line[0][1],0.),[(-.5,.12),(.0,.07),(.1,.05)],'Acier',10)
    spots = []
    for i,q in enumerate(line[3::4]):
        if i%2:
            lampadaire(Frame('Jetée • Lampes',*beside(q,.32),-.12),.7,6. if i%4 == 1 else 0.)
        spots.append((*beside(q,rng.uniform(-.3,.2)),-.12,rng.choice((1,2,2,3))))
    foule('Jetée • Passants',spots,rng,.19)
    # Enrockment on the weather side.
    g = Frame('Jetée • Blocs')
    for q in line[2:]:
        for o in (.55,.72):
            x, d = beside(q,o+rng.uniform(-.05,.05))
            g.lump(x,d,lac+.12-(o-.55)*.7,.17,.15,.13,'Enrochement',rng,n=5)
    for x,d,r in ((4.7,7.9,.42),(5.5,8.9,.3)):       # the Pierres du Niton
        g.lump(x,d,lac+.08,1.2*r,r,.95*r,'Calcaire gris',rng,n=9,bands=4)
    # Yachts moored to the lee.
    h = Frame('Jetée • Voiliers')
    for i,q in enumerate(line[5::1]):
        if i%7 == 6:
            continue
        x, d = beside(q,-.98)
        voilier(h.child(x,d,lac+.02,degrees(q[2])+90.+rng.uniform(-4.,4.)),rng.uniform(.82,1.),rng.choice(('Marine','Bleu','Rouge','Vert','Marine')),1.,False)


def port_des_eaux_vives(rng):
    """The pontoons of the Société Nautique, a forest of masts below the parks."""
    f, g = Frame('Port • Pontons'), Frame('Port • Voiliers')
    for x,d0,d1 in ((-9.4,9.6,18.6),(-12.8,8.4,19.6),(-16.4,8.8,20.2),(-20.4,9.6,20.8)):
        f.box(x,(d0+d1)/2,lac+.12,.34,d1-d0,.1,'Ponton')
        n = int((d1-d0-.6)/.52)
        for i in range(n):
            for s in (-1,1):
                if rng.random() < .88:
                    l = rng.uniform(.85,1.3)
                    voilier(g.child(x+s*(.22+.5*l),d0+.3+.52*i,lac+.02,0. if s < 0 else 180.),l,rng.choice(('Marine','Bleu','Rouge','Vert','Marine','Noir')),1.,False)
        lampadaire(f.child(x,d0+.2,lac+.16),.6,7.)
    f.box(-15.,21.6,.3,3.2,.9,.6,'Crépi blanc')      # the clubhouse
    f.box(-15.,21.5,.63,3.6,1.3,.06,'Marine')
    for i in range(7):
        panel(f,-16.3+.43*i,21.14,.32,.32,.34,vitre(rng,.8))


# --- The left bank ---------------------------------------------------------------------------

def horloge_fleurie(f, r, rng):
    """The flower clock on its sloping bed, enlarged. It shows ten past ten."""
    tilt = radians(36.)
    def p(q, a, o=0.):
        """A point at radius q, a clockwise from twelve, o above the bed."""
        u, v = q*sin(a), q*cos(a)
        return u, v*cos(tilt)-o*sin(tilt), v*sin(tilt)+o*cos(tilt)+r*sin(tilt)
    n = 48
    for q0,q1,o,tones in ((0.,.34*r,.05,('Jaune','Orange')),(.34*r,.62*r,.04,('Rouge','Rouge','Blanc')),(.62*r,.9*r,.03,('Rose','Violet')),(.9*r,1.08*r,.06,('Pelouse',))):
        for i in range(n):
            a, b = 2*pi*i/n, 2*pi*(i+1)/n
            loop = [p(q0,a,o),p(q0,b,o),p(q1,b,o),p(q1,a,o)]
            f.face(loop if q0 else loop[1:],'Pelouse')
            for k in range(3 if q1 > .3*r else 2):
                q, t = sqrt(rng.uniform(q0*q0,q1*q1)), rng.uniform(a,b)
                f.lump(*p(q,t,o+.02),.05,.05,.045,tones[int(i/n*len(tones)*(6 if len(tones) > 1 else 1))%len(tones)],rng,n=5,bands=2)
    for i in range(12):
        a = pi*i/6
        for k in range(3 if i%3 else 6):
            f.lump(*p((.8-.05*(k%3))*r,a+(.05 if k > 2 else 0.),.08),.05,.05,.05,'Blanc',n=5,bands=2)
    for a,l,w,e in ((radians(304.),.52*r,.084*r,.176),(radians(62.),.84*r,.061*r,.21)):
        c = a+pi/2
        for k,mat in ((1.38,'Fer'),(1.,'Buvette • opaline')):
            f.face([p(k*w,c,e),p(l,a,e),p(k*w,c+pi,e),p(.14*r,a+pi,e)],mat)
            e += .017
    f.lump(*p(0,0,.245),.093,.083,.079,'Laiton',n=8)
    f.shape([p(1.09*r,2*pi*i/n,-.02) for i in range(n)]+[(p(1.09*r,2*pi*i/n)[0],p(1.09*r,2*pi*i/n)[1],-.05) for i in range(n)],
            [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'Pelouse')


def kiosque(f, r):
    """The bandstand of the Jardin Anglais."""
    lathe(f,[(0.,1.1*r),(.16,1.1*r)],'Calcaire',10)
    for i in range(10):
        a = pi/10+i*pi/5
        f.tube((r*cos(a),r*sin(a),.16),(r*cos(a),r*sin(a),1.3*r),.03*r,'Cuivre vert',n=5)
    lathe(f,[(1.28*r,1.14*r),(1.38*r,1.16*r),(1.62*r,.6*r),(1.78*r,.34*r),(2.1*r,.03*r)],'Zinc',10)
    f.light('Kiosque',(0.,-.2*r,1.05*r),10.,.15,'ffd49a')


def jardin_anglais(rng):
    """The garden between the bridge and the quay façades: lawns, old trees, the flower clock and the bandstand."""
    f = Frame('Continuous park')
    xs = [-6.6+.4*i for i in range(33)]
    def rim(x):
        return across(bord,x)+1.5
    def back(x):
        return across(fronts,x)-1.75
    for a,b in zip(xs,xs[1:]):
        if back(a) > rim(a)+.2 and back(b) > rim(b)+.2 and b < 6.6:
            f.face([(a,rim(a),.045),(b,rim(b),.045),(b,back(b),.045),(a,back(a),.045)],'Pelouse')
    g = Frame('Jardin Anglais')
    horloge_fleurie(g.child(5.25,12.75,.03,4.),.8,rng)
    kiosque(g.child(-1.6,17.2,.05),.62)
    for x,d,h,r in ((-6.1,19.6,2.,.8),(-5.,18.7,2.3,.9),(-3.9,18.2,2.1,.8),(-2.9,18.6,2.3,.9),(-.5,17.4,2.2,.85),(.4,16.1,2.,.75),(1.1,16.6,2.3,.9),(1.9,15.3,2.1,.8),(2.4,15.9,1.9,.7),(3.5,14.7,2.,.75),(6.5,13.6,1.5,.55)):
        arbre(g.child(x,d,.03,rng.uniform(0.,360.)),rng.choice(('Platane','Tilleul')),h,r,rng,11,'Crown clusters • Jardin Anglais')
    spots = []
    for i in range(34):
        x = rng.uniform(-6.,4.6)
        spots.append((x,across(bord,x)+rng.uniform(.5,1.3),.03,rng.choice((1,1,2,2,3))))
    for i in range(10):
        spots.append((rng.uniform(4.3,6.4),across(bord,5.4)+.75+rng.uniform(-.15,.15),.05,2))
    foule('Jardin Anglais • Passants',spots,rng,.19)


def rive_gauche(rng):
    """The quays of the left bank with their first row of stone houses, shops and trees."""
    f = Frame('Road bed')
    xs = [-46.+1.*i for i in range(93)]
    for a,b in zip(xs,xs[1:]):
        p, q = across(fronts,a), across(fronts,b)
        f.face([(a,p-1.55,.034),(b,q-1.55,.034),(b,q-.5,.034),(a,p-.5,.034)],'Asphalte')
    f = Frame('Quais • Façades')
    walls, x = ('Crépi crème','Calcaire','Crépi blanc','Crépi sable','Molasse','Calcaire','Crépi blanc','Crépi rosé'), -8.4
    i = 0
    while x < 27.:
        w = rng.uniform(1.7,2.7)
        if x < 7. < x+w:                    # the street from the bridge up to the old town
            w = 6.3-x
            if w < 1.1:
                x = 7.4
                continue
        c = x+w/2
        turn = atan2(across(fronts,x+w)-across(fronts,x),w)
        n = rng.choice((5,5,6)) if x < 5.4 else rng.choice((4,4,5))
        immeuble(f.child(c,across(fronts,c),0.,degrees(turn)),w/cos(turn)-.03,1.9,n,.25,walls[i%8],('Ardoise','Zinc','Ardoise','Tuile brune')[i%4],rng,
                 attique=.42 if x < 5.4 else .34,rdc=('Marine','Rouge','Vert','Porte')[i%4],lit=.34)
        ville.reserve(c,across(fronts,c)+1.,w,2.2,turn)
        x, i = x+w, i+1
    g = Frame('Quais • Arbres')
    for k,q in enumerate(rive[1::3]):
        if -7. < q[0] < 8.4 or q[0] > 27. or q[0] < -28. or q[0] > 8. and k%2:
            continue
        x, d = beside(q,-1.3 if q[0] > 0. else -1.9)
        arbre(g.child(x,d,.02,rng.uniform(0.,360.)),rng.choice(('Platane','Platane','Tilleul')),rng.uniform(1.4,1.8)*(1. if q[0] > 0. else 1.15),rng.uniform(.5,.64)*(1. if q[0] > 0. else 1.2),rng,7)
    for k,q in enumerate(rive[2::7]):
        if -30. < q[0] < 27. and not 4.4 < q[0] < 6.2:
            lampadaire(g.child(*beside(q,-.62),.02),.8,(11.,0.,7.)[k%3])
    spots = []
    for i in range(70):
        q = rng.choice(rive)
        if -24. < q[0] < 24.:
            spots.append((*beside(q,-rng.uniform(.45,1.1)),.03,rng.choice((1,1,2,2,3))))
    foule('Quais • Passants',spots,rng,.19)
    h = Frame('Quais • Voitures')
    for i in range(26):
        x = -24.+2.*i+rng.uniform(-.5,.5)
        d, turn = across(fronts,x), degrees(atan2(across(fronts,x+.5)-across(fronts,x-.5),1.))
        s = 1. if i%2 else -1.
        voiture(h.child(x,d-1.02+.25*s,.036,turn+(0. if s > 0 else 180.)),.5,rng.choice(('Blanc','Noir','Acier','Rouge','Marine','Azur','Acier')))


# --- The right bank --------------------------------------------------------------------------

def brunswick(f, h):
    """The Brunswick Monument of 1879: a Gothic canopy in three tiers over the duke's tomb, with corner tabernacles."""
    n = 6
    lathe(f,[(0.,.36*h),(.04*h,.36*h),(.04*h,.32*h),(.08*h,.32*h),(.08*h,.27*h),(.15*h,.26*h)],'Calcaire',n)
    f.box(0.,0.,.2*h,.1*h,.24*h,.09*h,'Crépi rosé')
    def dais(g, z, r, b, pillar):
        """Six pillars, pointed gables between them and a steep little spire on each corner."""
        for i in range(n):
            a, c = pi/n+2*pi*i/n, pi/n+2*pi*(i+1)/n
            p, q = (r*cos(a),r*sin(a)), (r*cos(c),r*sin(c))
            g.tube((*p,z),(*p,z+b),pillar,'Crépi rosé' if i%2 else 'Blanc',n=6)
            lathe(g.child(*p,0.),[(z+b,1.7*pillar),(z+b+.05*h,1.5*pillar),(z+b+.15*h,.1*pillar)],'Calcaire',6)
            steps, rise = 4, .42*b
            def wand(t):
                """The arch and the gable above it at a share t of the bay."""
                e = abs(2.*t-1.)
                return z+b-rise+rise*sqrt(max(0.,1.-min(1.,e/.86)**1.7)) if e < .86 else z+.3*b, z+b+.1*h*(1.-e)
            for j in range(2*steps):
                t0, t1 = j/(2*steps), (j+1)/(2*steps)
                (l0,u0), (l1,u1) = wand(t0), wand(t1)
                e0, e1 = [(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t) for t in (t0,t1)]
                for s in (1,-1):
                    g.face([(*e0,l0),(*e1,l1),(*e1,u1),(*e0,u0)][::s],'Calcaire')
            m = (p[0]+q[0])/2, (p[1]+q[1])/2
            lathe(g.child(*m,0.),[(z+b+.085*h,.4*pillar),(z+b+.105*h,1.1*pillar),(z+b+.125*h,.3*pillar)],'Calcaire',5)
        lathe(g,[(z+b,1.04*r),(z+b+.02*h,1.04*r)],'Calcaire',n)
    dais(f,.15*h,.235*h,.22*h,.017*h)
    lathe(f,[(.39*h,.2*h),(.5*h,.13*h)],'Calcaire',n)
    dais(f,.5*h,.115*h,.13*h,.011*h)
    lathe(f,[(.65*h,.1*h),(.72*h,.065*h)],'Calcaire',n)
    dais(f,.72*h,.055*h,.07*h,.006*h)
    lathe(f,[(.8*h,.055*h),(.97*h,.008*h),(1.*h,.004*h)],'Calcaire',n)
    for i in range(n):
        a = 2*pi*i/n
        g = f.child(.42*h*cos(a),.42*h*sin(a),0.)
        lathe(g,[(0.,.05*h),(.1*h,.045*h)],'Calcaire',4)
        lathe(g,[(.1*h,.016*h),(.19*h,.02*h),(.2*h,.012*h)],'Crépi rosé',6)
        lathe(g,[(.2*h,.05*h),(.24*h,.04*h),(.36*h,.003*h)],'Calcaire',6)


def rive_droite(rng):
    """The Quai du Mont-Blanc: a promenade under plane trees, the road, the garden of the Brunswick Monument and the grand hotels."""
    bande('Service lane',quai,2.5,4.4,.012,.012,'Asphalte')
    bande('Towpath',quai,4.4,5.2,.03,.03,'Dalles')
    f = Frame('Quai • Marquage')
    for q in quai[::2]:
        x, d = beside(q,3.45)
        f.child(x,d,.018,degrees(q[2])).box(0.,0.,0.,.42,.035,.004,'Blanc')
    for at in (-43.2,-56.2,-31.):
        q = min(quai,key=lambda q: abs(q[1]-at))
        g = f.child(*beside(q,3.45),.018,degrees(q[2]))
        for i in range(7):
            g.box(0.,(i-3.)*.27,0.,.72,.13,.006,'Jaune')
    bus(Frame('Quai • Car postal',*beside(min(quai,key=lambda q: abs(q[1]+49.)),3.93),.014,degrees(min(quai,key=lambda q: abs(q[1]+49.))[2])+180.),2.7,rng,'Jaune','Rouge')
    g, h = Frame('Quai • Arbres'), Frame('Quai • Mobilier')
    for k,q in enumerate(quai[3::5]):
        if .2 < q[0] < 5.2 and q[1] < -36.:              # keep the jetty open to view
            continue
        x, d = beside(q,2.05)
        arbre(g.child(x,d,.01,rng.uniform(0.,360.)),'Platane',rng.uniform(2.,2.5),rng.uniform(.74,.94),rng,13,close=d < -48.)
        fleurs(h.child(*beside(quai[min(len(quai)-1,5+5*k)],2.05),.02,degrees(q[2])),1.2,.42,rng)
    for k,q in enumerate(quai[1::6]):
        lampadaire(h.child(*beside(q,.56),.02),1.2,(20.,0.,14.)[k%3])
        b = h.child(*beside(q,1.2),.02,degrees(q[2])+180.)
        b.box(.9,0.,.13,.62,.18,.035,'Bois')
        b.box(.9,.1,.24,.62,.025,.11,'Bois')
    spots = []
    for i in range(86):
        q = rng.choice(quai)
        if q[1] > -70.:
            spots.append((*beside(q,rng.uniform(.5,1.7)),.03,rng.choice((1,1,2,2,3))))
    foule('Quai • Passants',spots,rng,.3)
    c = Frame('Quai • Voitures')
    for i in range(30):
        q = quai[(5+5*i+rng.randrange(3))%len(quai)]
        s = 1. if i%2 else -1.
        if s > 0 and -51.6 < q[1] < -46.4:              # the post bus stands there
            continue
        voiture(c.child(*beside(q,3.45+.44*s),.014,degrees(q[2])+(180. if s > 0 else 0.)),.86,rng.choice(('Blanc','Noir','Acier','Rouge','Marine','Azur','Acier','Blanc')),i%7 == 3)


def hotels(rng):
    """The palace hotels behind the road, blocks of the Pâquis, and their mansards at the foot of the picture."""
    f = Frame('Grands hôtels')
    for k,(d,w,l,n,mur,toit) in enumerate(((-39.2,5.6,3.4,6,'Calcaire','Ardoises'),(-33.6,5.8,3.4,6,'Crépi crème','Ardoises claires'),(-27.4,5.8,3.4,5,'Crépi blanc','Ardoises'),(-21.2,5.8,3.4,6,'Crépi sable','Ardoises'),(-15.,5.8,3.4,5,'Calcaire','Ardoises claires'))):
        q = min(quai,key=lambda q: abs(q[1]-d))
        g = f.child(*beside(q,5.3),0.,degrees(q[2])+180.)
        immeuble(g,w,l,n,.5,mur,toit,rng,travee=.46,attique=.8,rdc='Marine',lit=.36,detail=2)
        drapeau(g.child(0.,l/2,n*.5+1.1),1.1,.62,(suisse,geneve)[k%2],k)
    f = Frame('Les Pâquis')
    for x,d,w,l,n,mur,toit,turn in ((10.6,-51.,5.2,3.4,5,'Crépi sable','Ardoises',4.),(16.6,-49.6,5.6,3.4,5,'Crépi blanc','Ardoises claires',4.),(10.4,-57.6,5.2,3.4,5,'Crépi crème','Tuile',4.),(16.4,-56.4,5.6,3.4,6,'Calcaire','Ardoises',4.),
                                    (10.4,-64.2,5.2,3.4,5,'Calcaire','Ardoises claires',4.),(16.4,-63.,5.6,3.4,5,'Crépi rosé','Ardoises',4.),(-6.3,-71.4,4.2,3.,4,'Crépi rosé','Ardoises',64.),(-1.,-71.4,4.4,3.2,4,'Crépi blanc','Tuile',0.),
                                    (3.8,-71.8,4.8,3.2,4,'Crépi crème','Ardoises',0.),(9.,-71.8,5.,3.2,5,'Calcaire','Ardoises claires',0.),(14.4,-71.6,5.,3.2,4,'Crépi sable','Ardoises',0.)):
        immeuble(f.child(x,d,0.,turn),w,l,n,.5,mur,toit,rng,travee=.46,attique=.8,lit=.36,detail=2)
    for x,d,w,l,n,mur,toit in ((22.4,-63.4,5.6,3.4,5,'Crépi blanc','Ardoises claires'),(22.5,-56.8,5.4,3.4,5,'Crépi crème','Ardoises'),(22.5,-50.,5.4,3.4,5,'Calcaire','Tuile'),(22.4,-43.2,5.6,3.4,5,'Crépi rosé','Ardoises'),(23.4,-36.4,5.6,3.6,6,'Crépi crème','Ardoises claires')):      # seen from the last tab only
        immeuble(f.child(x,d,0.,4.),w,l,n,.5,mur,toit,rng,travee=.62,attique=.8,lit=.36)


def jardin_des_alpes(rng):
    """The garden round the monument."""
    f = Frame('Gravel • Alpes')
    prism(f,[(-1.6,-62.),(6.4,-62.6),(6.8,-50.4),(2.4,-48.6),(-1.6,-53.6)],-.1,.035,'Gravillon')
    g = Frame('Jardin des Alpes')
    for x,d,w,l in ((.4,-59.2,2.4,3.2),(5.1,-59.4,2.,3.2),(.7,-52.9,2.4,2.6),(5.1,-52.9,2.2,2.8)):
        g.box(x,d,.05,w,l,.06,'Pelouse')
        fleurs(g.child(x,d,.08),w*.72,.5,rng)
    brunswick(g.child(2.8,-56.,.035,8.),3.5)
    for i in range(12):
        if i%3 != 2:                                # with gaps on four sides
            a = radians(30.*i+15.)+pi/4
            g.child(2.8+1.98*cos(a),-56.+1.98*sin(a),.035,degrees(a)+90.).box(0.,0.,.12,1.04,.2,.24,'Haie')
    for x,w in ((1.2,64.),(4.6,50.)):
        g.light('Brunswick',(x,-58.7,.7),w,.2,'ffe2b8',(2.8,-56.,2.6))
    for x,d,h,r in ((-.6,-60.6,2.6,1.),(6.1,-60.8,2.5,.95),(-.2,-51.6,2.2,.86),(6.2,-51.6,2.4,.9),(7.1,-46.6,2.3,.86),(4.4,-46.2,2.2,.84)):
        arbre(g.child(x,d,.03,rng.uniform(0.,360.)),'Tilleul',h,r,rng,13,'Crown clusters • Alpes',True)
    foule('Jardin des Alpes • Passants',[(rng.uniform(1.4,4.2),rng.uniform(-60.6,-58.4),.04,rng.choice((1,2,2))) for _ in range(8)]
          +[(rng.uniform(1.8,3.8),rng.uniform(-53.6,-50.),.04,rng.choice((1,2))) for _ in range(9)],rng,.3)


# -------------------------------------------------------------------------------------------------

rng = Random(1891)
group('09  •  Le lac')
eau()


def flotte(rng):
    """The boats that are under way, and the birds."""
    f = Frame('Bateaux')
    at = [f.child(x,d,lac+.02,yaw) for x,d,yaw,_,_ in bateaux]
    vapeur(at[0],bateaux[0][3],rng)
    mouette(at[1],bateaux[1][3],rng)
    voilier(at[2],bateaux[2][3],'Marine',1.)
    voilier(at[3],bateaux[3][3],'Rouge',-1.)
    mouette(at[4],bateaux[4][3],rng)
    neptune(f.child(-5.4,1.2,lac+.02,164.),3.)
    # Pass outside the buoyed swimming area in front of the baths.
    for x,d,yaw,l in ((-19.6,1.,24.,1.3),(-17.2,-17.,150.,1.5),(-21.,-9.,30.,1.5),(-9.,3.6,160.,1.2),(-11.8,-43.,24.,1.8),(-15.8,-6.,155.,1.3),(-10.71,-31.6,30.,1.5)):
        voilier(f.child(x,d,lac+.02,yaw),l,'Bleu',1. if yaw < 90. else -1.)
    g = Frame('Cygnes')
    for x,d in ((1.6,-39.6),(2.2,-38.9),(-3.2,-46.2),(-3.9,-45.3),(-7.4,-53.6),(6.4,-36.6),(-8.6,-56.4),(9.8,-32.4)):
        c = g.child(x,d,lac+.02,rng.uniform(0.,360.))
        c.lump(0.,0.,.05,.15,.08,.075,'Blanc',n=7)
        c.line([(.11,0.,.08),(.16,0.,.17),(.13,0.,.25),(.18,0.,.26)],.016,'Blanc',n=4)
        c.tube((.18,0.,.26),(.225,0.,.245),.013,'Orange',.006,n=4)
    m = Frame('Mouettes')
    for i in range(24):
        x, d, z = ((rng.uniform(-8.,2.),rng.uniform(-34.,-14.),rng.uniform(.9,3.4)) if i < 10 else (rng.uniform(3.,10.),rng.uniform(-18.,-8.),rng.uniform(1.4,4.)) if i < 17
                   else (rng.uniform(-14.,-6.),rng.uniform(-54.,-44.),rng.uniform(.8,2.6)))
        g, lift, k = m.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.08), .85
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Blanc',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Blanc')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Calcaire gris')


flotte(rng)
group('10  •  Jet d’Eau')
fontaine = jet_d_eau(jet[0],jet[1],lac,10.6)
jetee_des_eaux_vives(rng)
pied = Frame('Jet d’Eau',jet[0],jet[1],0.)
for u,v,w in ((-1.4,-1.6,22.),(2.2,-1.8,40.)):
    lamp('Jet d’Eau',pied.p(u,v,.2),w,.3,'eaf0ff').visible_glossy = False
group('11  •  Bains des Pâquis')
digue('Jetée des Pâquis',bains,1.6,-.06,'Béton','Dalles')
bains_des_paquis(rng)
tour = Frame('Phare des Pâquis',*bains[-1],-.06)
lathe(tour,[(-.9,1.2),(0.,1.1),(.12,1.1)],'Béton',10)
phare(tour.child(0.,0.,.12),3.05)
tour.light('Phare',(0.,-1.4,2.6),14.,.2,'fff0cf')
port_des_eaux_vives(rng)
port_des_paquis(rng)
group('12  •  Rives')
rives()
pont_du_mont_blanc(rng)
ile_rousseau(rng)
rive_droite(rng)
hotels(rng)
jardin_des_alpes(rng)
group('13  •  Vieille-Ville')
jardin_anglais(rng)
rive_gauche(rng)
axe = atan2(-.53,-.848)
parvis = 8.4, 19.4
eglise = Frame('Cathédrale Saint-Pierre',*parvis,ville.ground(*parvis)+.12,degrees(axe))
cathedrale(eglise,.062,rng)
vieille.reserve(*parvis,4.7,2.7,axe)
ville.reserve(*parvis,4.7,2.7,axe)
for u,v,z,w,at in ((-1.1,-2.1,1.5,34.,(-.9,-.5,.9)),(.6,-2.5,1.4,44.,(.56,-1.2,2.)),(2.9,-1.5,1.3,30.,(1.9,-.3,.9)),(1.9,-1.,2.4,20.,(.56,.8,2.2))):
    eglise.light('Saint-Pierre',(u,v,z),w,.2,'ffdfae',at)
eglise_russe(Frame('Église russe',*ville.spot(5.3,.4625),ville.ground(*ville.spot(5.3,.4625)),24.),1.75)
ville.reserve(*ville.spot(5.3,.4625),1.4,1.4,.4)
ville.put(bd.church(2.7,head='spire',wall='stone',roof='slate',cap='slate'),*ville.spot(-1.75,.4655),.5,name='Saint-Joseph',flood=.25)
vieille.fill(lambda x,d: 'old',walls=('eadfca','dccbab','d0c5b0','f1e9da','c9bda2'),roofs=('8a5c48','7a5242','966650','6c5044'),old=('gable','hip','gable'),floors=(3,3,4),pane=(.42,.56),
             where=en_ville,lamps=2,lit=.34,leafy=.5,trees=('44623f','547347'),rise=.5,drape=True,squares=0.,parks=0.)
vieille.stats()


def quartier(x, d):
    if x < -7.+.12*(d-20.) and d < 34.:
        return 'park'
    if x < -5.+.05*d:
        return 'villas' if sin(.5*x+.3*d) > -.4 else 'copse'
    if d > 80.:
        return 'copse' if sin(.6*x) > .2 else 'villas'
    return 'estate' if 46. < d < 80. and x > 6. and sin(.31*x+.2*d) > .1 else 'quarter'


ville.fill(quartier,walls=('f1e8d6','e8dabd','dfd0b4','f5f1e6','d8d2c4','e6cdb0'),roofs=('8a6456','a0614c','757a84','6c7280','94705e'),roof=('mansard','hip','gable','flat'),
           floors=(4,5,5,6),pane=(.5,.6),where=lambda x,d: d > across(fronts,x)+(2.3 if x > -8.6 else .3) and not en_ville(x,d),lamps=4,lit=.32,leafy=.9,slabs=(5,7,9),
           trees=('44623f','547347','6b8650','3a5540'),fit=True)
ville.stats()
group('14  •  Montagnes')


def strates(crest, foot, bands):
    """Paint the flat limestone strata of the Salève on its front: pale walls that swell and thin out, with woods on the ledges.

    bands  (low, high, tone, left, right) with the edges as shares of the height at each place.
    """
    ob, n = bpy.data.objects['Valley • Salève'], crest.rows+2
    at = crest.points
    a, b = at[...,1]-lens.d, at[...,2]-lens.z
    top = .5-(a*lens.s+b*lens.c)*focus/(a*lens.c-b*lens.s)/lens.rise
    tall = np.maximum(.05,(foot-np.minimum.accumulate(top,1)[:,-1:])*lens.rise)
    share = (foot-top)*lens.rise/tall
    u = np.repeat(crest.us[:,None],n,1)
    data = np.empty(at.shape[0]*n*4,np.float32)
    ob.data.attributes['Tint'].data.foreach_get('color',data)
    tint = data.reshape(at.shape[0],n,4)
    fine = bd._fractal(u*2.3,share*9.,65,4)
    for k,(low,high,tone,left,right) in enumerate(bands):
        # The woods climb into the wall from below, in tongues. The upper edge is nearly level.
        low = low+.055*bd._fractal(u*.8,u*0+7.*k,61+k,4,.62)+.05*np.maximum(0,bd._fractal(u*2.7,u*0+3.*k,71+k,4,.6))+.03*fine
        high = high+.022*bd._fractal(u*.45,u*0+5.*k,81+k,3)+.012*fine
        wall = np.clip((share-low)/.016,0,1)*np.clip((high-share)/.01,0,1)*np.clip((u-left)/1.4,0,1)*np.clip((right-u)/3.,0,1)
        # Beds of rock, and gullies in which the shade stays.
        beds = .93+.16*bd._fractal(u*.5,share*34.,91+k,3)-.3*np.clip(bd._fractal(u*3.4+share*1.5,share*.8,95+k,3)-.22,0,.6)
        tint[...,:3] = tint[...,:3]*(1-wall[...,None])+np.array(color(tone)[:3])*beds[...,None]*wall[...,None]
    ob.data.attributes['Tint'].data.foreach_set('color',tint.astype(np.float32).ravel())


def horizon():
    """From the left: the Voirons, the Môle, Mont Blanc, the gap of Monnetier and the long wall of the Salève."""
    bd.mountains('Mont Blanc',[(-31.,1.),(-22.,1.2),(-14.,1.3),(-10.4,1.45),(-8.8,1.75),(-7.6,2.15),(-6.4,2.45),(-5.5,2.85),(-4.6,2.75),(-3.9,2.35),(-3.,2.2),(-2.1,1.8),(-.8,1.6),(1.6,1.3),(4.,1.),(31.,.6)],
                 205.,skyline-.002,haze=.33,sky=.16,rugged=1.15,snow=1.05,treeline=.1,rock=('7f7d8c','565568'),seed=4)
    bd.mountains('Môle',[(-31.,.4),(-17.,.8),(-13.8,1.2),(-11.8,1.8),(-10.3,2.35),(-9.5,2.4),(-8.4,1.95),(-7.,1.3),(-5.,.95),(-1.,.7),(3.,.5),(31.,.3)],
                 180.,skyline-.0015,haze=.33,sky=.1,rugged=.7,treeline=.9,cover=('3f5f58','5d7d5f'),seed=6)
    bd.hills('Voirons',[(-31.,2.1),(-26.,2.4),(-21.,2.55),(-17.,2.5),(-14.2,2.1),(-12.2,1.5),(-10.,1.),(-6.,.6),(0.,.4),(31.,.2)],
             160.,skyline-.001,haze=.24,woods=('375a4c','66865a'),seed=9)
    foot = skyline-.0005
    wall = bd.mountains('Salève',[(-31.,.1),(-6.,.3),(-4.6,.8),(-3.4,1.25),(-2.2,1.4),(-.9,1.2),(.2,.8),(1.1,.7),(1.9,1.25),(2.8,2.05),(3.9,2.4),(6.,2.5),(8.4,2.6),(11.,2.75),(14.,2.9),(17.,2.95),(21.,2.7),(26.,2.1),(31.,1.7)],
                        142.,foot,haze=.16,sky=.06,rugged=.42,treeline=1.3,rock=('d9cdb9','b3a794'),cover=('3f6245','66854f'),seed=3)
    telepherique(wall)
    strates(wall,foot,((.74,.955,'e9dcc6',1.5,31.),(.55,.7,'dccfb8',2.2,27.),(.44,.505,'cdbfa6',4.,20.),(.58,.86,'ddd0ba',-4.8,-.2)))


def telepherique(wall):
    """The cable car of the Salève, from the woods at the foot of the wall to the station on its rim."""
    f, top = Frame('Valley • Téléphérique'), wall.crest(5.75)
    k = 1./lens.scale(top[1])
    foot = (lens.at(4.75,.4345,130.5)[0],130.5,lens.at(4.75,.4345,130.5)[1])
    grey, dark, steel, red = (bd._matter(t,.12).name for t in ('d8d2c6','4d5057','9a9c98','c9352c'))
    f.box(top[0]+.03*k,top[1]-.4,top[2]-.01*k,.17*k,.4,.12*k,grey)
    f.box(top[0]+.02*k,top[1]-.4,top[2]+.06*k,.23*k,.44,.025*k,dark)
    f.box(*foot,.3*k,.3,.16*k,grey)
    def rope(t, o):
        """A point on the cable, clear of the wall and hanging a little."""
        x, d, z = (a+(b-a)*t for a,b in zip(foot,top))
        return x+o*k, d-.6-2.8*t*(1.-t), z-.3*k*t*(1.-t)
    for o in (-.022,.022):
        f.line([rope(t/6.,o) for t in range(7)],.006*k,steel,n=4)
    for t,o in ((.4,-.022),(.72,.022)):
        x, d, z = rope(t,o)
        f.box(x,d-.1,z-.085*k,.115*k,.2,.095*k,red)
        f.box(x,d-.1,z-.02*k,.018*k,.05,.05*k,dark)


horizon()
finish()

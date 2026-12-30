"""Villeurbanne. The two towers and the avenue of the Gratte-Ciel quarter (1934), looking south-south-west (bearing 205 degrees).

The viewer stands north-north-east of the quarter, so the evening sun is on the right, in the west. It lights the left-hand side of the avenue and
grazes the fronts on the crossing. The quarter is drawn in real metres on a plan that shrinks with the distance, like the scenery of a stage: see plan().
Drawn nearer or moved: Lyon's towers and Fourvière (30 degrees to the left), Mont Pilat and the Vercors. The market square, the workshop and the
roof gardens in the lower half stand for the streets north of the crossing.
"""
from math import atan2, cos, degrees, floor, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import lathe, tricolour
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, material, mesh, moments, surface

pitch, target = 15., 4.6
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
town = bd.City('Villeurbanne',6910,near=26.,far=88.,top=.42,start=12.4,turn=.17,shrink=.42,cell=(6.4,5.4),storey=.27,pitch=.21,street=.46,haze=(.04,.46),sky=.1)


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Enrobé','7d7976','65615f',.9,.012), ('Piste','b98d63','9b7350',.9,.01), ('Trottoir','c8beb0','a99f90',.88,.012), ('Trottoir clair','dbd2c4','bdb3a4',.86,.01), ('Dalles','cbbda7','aa9b85',.88,.012), ('Stabilisé','dbc195','bc9e6f',.93,.014), ('Bordure','b5aea4','928b82',.86,.01),
        ('Gazon','83a148','597a35',.95,.022), ('Gazon clair','9db457','708f3e',.95,.022), ('Terre','7c583b','553a27',.95,.022), ('Gravillon','bab3a7','989084',.93,.016), ('Sol souple','c96a43','a9522f',.92,.01),
        ('Blanc','e6dfd1','cec5b5',.8,.01), ('Blanc doux','dfd6c6','c4b9a7',.82,.01), ('Blanc froid','dddddb','c2c3c2',.8,.01), ('Blanc creux','ccc3b4','aca292',.84,.01), ('Crème','eadcbd','cebc99',.82,.01), ('Pierre claire','dfcfb0','bea989',.84,.012),
        ('Crépi ocre','dcae70','ba8b50',.86,.014), ('Crépi rose','d9a288','b57f67',.86,.014), ('Crépi sable','e2cba2','bfa67c',.86,.014), ('Crépi gris','c6c0b4','a29c90',.86,.014), ('Crépi vert','b6bf9e','929c7c',.86,.014), ('Crépi clair','e6dcc6','c8bba0',.86,.014),
        ('Bardage','b98a58','8d6238',.74,.012), ('Bois','a4734a','70472b',.72,.012), ('Écorce','a99b82','7f7059',.9,.03), ('Écorce brune','70553f','4b3627',.92,.03)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone,shade in (('Brique','ab583c','843e2a'), ('Brique claire','c57f5a','a1613f'), ('Brique foncée','84402d','602c20')):
    city_bond(surface(name,tone,.84,texture=(shade,(2.4,2.6,3.),.012)))
city_paving(material('Trottoir'),.3,.3,radians(1.))
city_paving(material('Trottoir clair'),.42,.42,radians(1.))
city_paving(material('Dalles'),.24,.24,0.)
city_pantiles('Tuile','c27049','964c31',rib=.11,course=.06)
city_pantiles('Tuile vieille','ad6244','7d412e',rib=.11,course=.06)
for name,tone in (
        ('Toile rouge','c4432f'), ('Toile orange','e08a3c'), ('Toile verte','4d8a5c'), ('Toile bleue','3f78a8'), ('Toile jaune','e9b945'), ('Toile crème','f1e6cf'), ('Toile lie','8f3144'), ('Toile turquoise','4fa5a2'),
        ('Peinture','ece7dc'), ('Rouge','c5382c'), ('Bleu','2f69a8'), ('Bleu clair','7fb2d4'), ('Marine','28374e'), ('Vert','3f7f55'), ('Jaune','efc143'), ('Orange','e37c30'), ('Rose','dc7f97'), ('Lilas','9c8cc4'), ('Gris','b5b3ae'),
        ('Gris foncé','5e6066'), ('Beige','d8c7a6'), ('Peau','dca37d'), ('Peau foncée','a26a47'), ('Cheveux','3a2b22'), ('Cheveux clairs','a67f50'), ('Gomme','29292d'), ('Persienne','6f8a6d'), ('Volet gris','98a1a4'), ('Porte','6a4530'), ('Noir','2c2b30')):
    surface(name,tone,.62)
surface('Acier','4b525a',.42,.35)
surface('Acier blanc','e6e4dd',.5,.1)
surface('Zinc','a9b1b6',.36,.45)
surface('Panneau solaire','2a3a5c',.2,.35)
surface('Garde-corps','a8c3c6',.16,.3)
surface('Serre','b9d6d0',.14,.25)
surface('Bassin','6fa9b6',.1,.2,('4f8898',(1.5,1.7,1.),.003))
surface('Lanterne','ffd693',.32,glow=6.)
surface('Feu arrière','ff4030',.32,glow=3.)
surface('Balise','ff3b2d',.32,glow=8.)
heures = 'dawn','day','evening','dusk','night'


def lueur(name, tint, gain, tones=(.4,.02,.27,.95,1.05)):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[heures.index(phase)],frame)


vitres, vitrines, sheds = [], [], []
for names,name,rough,metal,scale,panes in (
        (vitres,'Vitre',.22,.2,(6.,6.,2.),(('5b7488','35485a','986549',.02), ('66747e','37404d','c78747',.05), ('4e6274','2d3445','ffc065',.6), ('4c4b4e','232329','ffbe73',1.5), ('5a4c43','2c2428','f0a258',1.), ('67605c','2d2b32','ffd291',2.))),
        (vitrines,'Vitrine',.2,.2,(5.,5.,3.),(('54483e','2b2828','ffb566',1.05), ('5f6a68','34353a','ffcf8c',1.35), ('6f543c','33292a','ffa954',1.15), ('46565f','262d35','ffd9a0',.95))),
        (sheds,'Shed',.16,.3,(2.4,2.4,1.4),(('9fbac4','7f9caa','ffb765',.26), ('b3c9cf','90a9b3','ffc078',.38), ('8aa7b4','6d8997','ffa850',.14)))):
    for i,(tone,shade,tint,gain) in enumerate(panes):
        names.append(f'{name} {i}')
        surface(names[-1],tone,rough,metal,(shade,scale,.001))
        lueur(names[-1],tint,gain)
surface('Escalier','75868f',.2,.25,('4d5b66',(6.,6.,2.),.001))
lueur('Escalier','ffdca8',1.3)
surface('Cadran','f4edda',.4)
lueur('Cadran','ffe6bc',1.,(.5,.0,.3,1.6,1.9))
surface('Jet','e4f0f2',.3)
lueur('Jet','cfe6ff',1.,(.1,.0,.05,.35,.4))

for family,tones in (
        ('Platane',('35532c','486a32','5d803a','759545','8fa954','a9bd64','c2ce7e')),
        ('Tilleul',('2c4c2d','3b6235','4f7a3c','679046','82a653','9eba66','bccc84')),
        ('Buis',('26402b','33522f','456a37','5b8142','749752','90ac68','aebf86')),
        ('Cerisier',('8a4a5c','a7606f','c27c88','d698a0','e5b3b6','f0cbca','f8e2dd'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3344a','ee7f94','f6c2c4','f7efe0','f2b84a','e2572f','b8406f','8b7cc0')):
    foliage('Fleur %d'%i,tone,(tone,(9.,9.,9.),.02))
stores = 'Toile orange','Toile crème','Toile jaune','Toile crème','Toile turquoise','Toile rouge'
toiles = 'Toile rouge','Toile verte','Toile orange','Toile bleue','Toile jaune','Toile lie','Toile crème','Toile turquoise'


def vitre(rng, chaud=False):
    return vitres[rng.choice((2,3,3,4,4,5) if chaud else (0,0,0,1,1,2,2,3,4,5))]


def store(rng, chance=.2):
    """Now and then a blind that is partly down: its cloth and its share of the window."""
    return (rng.choice(stores),rng.choice((.35,.5,.65))) if rng.random() < chance else None


# --- Plan ------------------------------------------------------------------------------------

biais, axe, metre = radians(1.5), -1.3, .18       # slant of the avenue, its place in the picture, size of a metre at the towers
coupes = 0., 282., 300., 318., 336., 354.           # where long plots are cut, because the plan bends or the ground falls


def butte(v):
    """The square in front of the town hall rises towards it by nine metres, so that it can be seen from the crossing."""
    t = min(1.,max(0.,(v-274.)/72.))
    return 9.*t*t*(3.-2.*t)


def plan(u, v, w=0.):
    """x, d, z and the size of a metre for a point u metres right of the middle of the avenue, v beyond the fronts of the towers and w above the street."""
    x, y = float(u*cos(biais)-v*sin(biais)), float(u*sin(biais)+v*cos(biais))
    k = 1./(1.+y/(210. if y > 0. else 396.6))
    d = .2143*y*k
    return axe+metre*k*x, d, town.base(d)+metre*k*(w+butte(v)), metre*k


def releve(x, d):
    """The way back: metres on the plan for a point of the scene that is not too far away."""
    y = d/(.2143-d/(210. if d > 0. else 396.6))
    x = (x-axe)*(1.+y/(210. if d > 0. else 396.6))/metre
    return x*cos(biais)+y*sin(biais), y*cos(biais)-x*sin(biais)


class Relief(city_parts):
    """A batch in the real metres of the plan. A building with a level floor on the rising square gives the point v where it stands."""
    def __init__(self, pied=None):
        super().__init__()
        self.pied = pied

    def add(self, vs, fs, m):
        lift = [0. if self.pied is None else butte(self.pied)-butte(p[1]) for p in vs]
        super().add([plan(u,v,w+h)[:3] for (u,v,w),h in zip(vs,lift)],fs,m)


class Piece(city_parts):
    """Local axes inside a larger batch: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0.):
        super().__init__()
        self.into, self.at, self.c, self.s = into, (x,d,z), cos(turn), sin(turn)

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+w) for u,v,w in vs],fs,m)


def pose(name, u, v, turn=0., w=0.):
    """An even frame at a point of the plan, and the size of a metre there. turn is measured on the plan."""
    x, d, z, k = plan(u,v,w)
    a, b, *_ = plan(u+.5*cos(radians(turn)),v+.5*sin(radians(turn)))
    return Frame(name,x,d,z,degrees(atan2(b-d,a-x))), k


def parcelle(name, u0, u1, v0, v1, w=0.):
    """An even frame on a plot, at the middle of its front: the frame, its width, its depth and the size of a metre."""
    (a,d,z,k), b, e = plan(u0,v0,w), plan(u1,v0)[0], plan(.5*(u0+u1),v1)[1]
    return Frame(name,.5*(a+b),d,z), b-a, e-d, k


def tranche(loop, low, high):
    """The part of a convex plot between two depths."""
    for s,limit in ((1.,low),(-1.,-high)):
        out = []
        for p,q in zip(loop,loop[1:]+loop[:1]):
            a, b = s*p[1]-limit, s*q[1]-limit
            if a >= 0.:
                out.append(p)
            if (a > 0.) != (b > 0.) and a != b and a*b < 0.:
                t = a/(a-b)
                out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
        loop = out
        if len(loop) < 3:
            return []
    return loop


def carre(u0, u1, v0, v1):
    return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]


def couche(name, mat, loops, z=.15, bord='Bordure', creux=.2):
    """Level ground over convex plots, counterclockwise from above, with an upright kerb."""
    b = Relief()
    for loop in loops:
        for low,high in zip((-1e4,*coupes),(*coupes,1e4)):
            part = tranche(loop,low,high)
            if part:
                b.face([(u,v,z) for u,v in part],mat)
        for (a,c),(e,g) in zip(loop,loop[1:]+loop[:1]) if bord else ():
            ts = sorted({0.,1.,*((t-c)/(g-c) for t in coupes if min(c,g) < t < max(c,g))})
            for s,t in zip(ts,ts[1:]):
                p, q = (a+s*(e-a),c+s*(g-c)), (a+t*(e-a),c+t*(g-c))
                b.face([(*p,z-creux),(*q,z-creux),(*q,z),(*p,z)],bord)
    b.draw(name,0.,0.,0.)


# --- Drawing in a wall and on the ground -----------------------------------------------------

def pan(f, u, y, z, w, h, m):
    """A flat rectangle in the wall v = y, standing on z."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def corps(f, u0, u1, v0, v1, z0, z1, m, toit=None):
    """A volume without its back and its underside, which nobody sees."""
    f.face([(u0,v0,z0),(u1,v0,z0),(u1,v0,z1),(u0,v0,z1)],m)
    f.face([(u1,v0,z0),(u1,v1,z0),(u1,v1,z1),(u1,v0,z1)],m)
    f.face([(u0,v1,z0),(u0,v0,z0),(u0,v0,z1),(u0,v1,z1)],m)
    f.face([(u0,v0,z1),(u1,v0,z1),(u1,v1,z1),(u0,v1,z1)],toit or m)


def croisee(f, u, y, z, w, h, verre, cadre='Blanc creux', rideau=None, appui=True, e=.045):
    """A window in the wall v = y: surround, pane, glazing bar, sill and sometimes a blind."""
    pan(f,u,y-e,z-.1,w+.34,h+.26,cadre)
    pan(f,u,y-1.9*e,z,w,h,verre)
    pan(f,u+.06*w,y-2.9*e,z,.1,h,cadre)
    if rideau:
        pan(f,u,y-3.7*e,z+h*(1.-rideau[1]),w,h*rideau[1]+.02,rideau[0])
    if appui:
        f.block(u,y-.14,z-.14,w+.44,.28,.12,'Blanc')


def banne(f, u, y, z, w, l, drop, toile, n=1, frange=.32):
    """A cloth awning out of the wall v = y, plain or in n stripes, with a valance and cheeks."""
    for i in range(n):
        a, b = u-.5*w+w*i/n, u-.5*w+w*(i+1)/n
        t = toile if i%2 == 0 else 'Toile crème' if toile != 'Toile crème' else 'Toile rouge'
        f.face([(a,y-l,z-drop),(b,y-l,z-drop),(b,y,z),(a,y,z)],t)
        f.face([(a,y-l,z-drop-frange),(b,y-l,z-drop-frange),(b,y-l,z-drop),(a,y-l,z-drop)],t)
    for s in (-1,1):
        joue = [(u+s*.5*w,y-l,z-drop-frange),(u+s*.5*w,y,z-drop-frange),(u+s*.5*w,y,z),(u+s*.5*w,y-l,z-drop)]
        f.face(joue[::s],toile)


def boule(p, u, v, z, r, h, m, rng, n=6):
    """An irregular round shrub."""
    a0, vs = rng.random(), []
    for s,t in ((.72,.0),(1.,.42),(.66,.82)):
        for i in range(n):
            a, k = a0+2.*pi*i/n, r*s*rng.uniform(.86,1.14)
            vs.append((u+k*cos(a),v+k*sin(a),z+h*t))
    vs.append((u,v,z+h))
    fs = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)]
    p.add(vs,fs+[(2*n+i,2*n+(i+1)%n,3*n) for i in range(n)],m)


# --- The towers and the six groups -----------------------------------------------------------

def haut(n):
    """Level of the floor of storey n above the shops."""
    return 4.6+3.05*n


def tour(name, cote, rng):
    """One of the two towers of 61 m: nineteen storeys that step back four times, around a ribbed shaft with the stairs."""
    p, vert = Relief(), Relief()
    q, g = Piece(p,cote*23.25), Piece(vert,cote*23.25)
    corps(q,-9.25,9.25,1.2,18.,0.,haut(0),'Blanc creux','Dalles')
    for i in range(5):
        pan(q,3.6*(i-2),1.14,.35,3.05,3.3,vitrines[(i+(cote > 0))%4])
        pan(q,3.6*(i-2)+.2,1.08,.35,.12,3.3,'Acier')
    for i in range(6):
        q.block(3.6*(i-2.5),.7,2.1,.5,.5,4.4,'Blanc')
    q.block(0.,-.6,4.4,19.7,3.9,.36,'Blanc')
    for i in range(3):
        banne(q,6.3*(i-1),-2.56,4.2,5.7,2.,.8,'Toile rouge' if cote < 0 else 'Toile bleue',7)
    marches = (9.25,7.4,1.2,0,10), (7.4,5.6,1.9,10,13), (5.6,3.9,2.7,13,15), (3.9,2.3,3.6,15,17), (2.3,0.,4.6,17,18)
    for i,(a,b,y,n0,n1) in enumerate(marches):          # half widths of the corners and of the middle, front, storeys
        z0, z1, fond, coeur = haut(n0), haut(n1), 18.-1.1*i, b or a
        corps(q,-coeur,coeur,y,fond,z0,z1 if b else 60.,'Blanc','Dalles')
        for s in (-1,1) if b else ():
            corps(q,min(s*a,s*b),max(s*a,s*b),y+2.,fond-.6,z0,z1,'Blanc doux','Dalles')
            q.block(s*(a+b)/2,y+2.04,z1+.4,a-b+.16,.24,.96,'Blanc')
            q.block(s*(a-.04),(y+fond+1.4)/2,z1+.4,.24,fond-y-2.6,.96,'Blanc')
            for j in range(n0,n1):                       # open corners with a balcony on every storey
                z = haut(j)
                croisee(q,s*(a+b)/2,y+2.,z+.1,1.2,2.3,vitre(rng),rideau=store(rng,.25),appui=False)
                if j > n0 or i == 0:
                    q.block(s*((a+b)/2+.1),y+1.05,z-.06,a-b+.3,1.9,.2,'Blanc')
                    q.block(s*((a+b)/2+.1),y+.16,z+.5,a-b+.3,.14,.92,'Blanc')
                    q.block(s*(a+.18),y+1.1,z+.5,.14,1.75,.92,'Blanc')
                    if rng.random() < .22:
                        boule(g,s*(a+b)/2+rng.uniform(-.4,.4),y+.5,z+.75,.42,.75,'Buis %d'%rng.randint(2,5),rng)
            for k in range(3):                           # planters on the terraces
                boule(g,s*(b+(a-b)*(k+.5)/3),y+2.4,z1+.6,.42,.9,'Buis %d'%rng.randint(2,5),rng)
        if b:
            q.block(0.,y+.04,z1+.4,2.*b+.16,.24,.96,'Blanc')
        for j in range(n0,n1):
            z = haut(j)
            for s in (-1,1) if b else ():
                if b > 5.:
                    croisee(q,s*(3.+b)/2,y,z+.9,min(2.2,b-3.9),1.7,vitre(rng),rideau=store(rng))
                elif b < 3.:
                    croisee(q,s*1.15,y,z+.9,1.2,1.7,vitre(rng),rideau=store(rng))
            if not b:
                croisee(q,0.,y,z+.9,2.,1.9,vitre(rng,True))
            for s in (-1,1):
                f, n = Piece(q,s*a,(y+2.+fond-.6)/2 if b else (y+fond)/2,0.,s*pi/2), 4 if i == 0 else 3 if i < 3 else 2
                for c in range(n):
                    croisee(f,(c-(n-1)/2)*(3.4 if i < 3 else 3.),0.,z+.9,1.25,1.65,vitre(rng),rideau=store(rng))
    sommet = haut(15)+.5
    corps(q,-3.,3.,0.,6.,haut(0),sommet,'Blanc froid','Dalles')
    q.block(0.,.7,sommet+.45,4.5,1.7,.9,'Blanc')
    for u in (-2.86,-.98,.98,2.86):
        q.block(u,-.16,(haut(0)+sommet+1.1)/2,.36,.38,sommet+1.1-haut(0),'Blanc')
    for j in range(15):
        z = haut(j)
        pan(q,0.,-.05,z+.45,1.5,2.35,'Escalier')
        pan(q,.09,-.1,z+.45,.1,2.35,'Blanc creux')
        for s in (-1,1):
            croisee(q,s*1.92,0.,z+.85,1.2,1.75,vitre(rng),rideau=store(rng))
    q.block(0.,9.,60.22,5.,9.4,.5,'Blanc')
    corps(q,-1.3,1.3,6.4,9.6,60.4,62.3,'Blanc doux')
    q.vertical(0.,8.,62.3,69.,.1,'Acier',.05,n=5)
    q.block(0.,8.,69.1,.34,.34,.34,'Balise')
    p.draw(name,0.,0.,0.)
    vert.draw('Terrace flowers • '+name,0.,0.,0.)


def aile(p, vert, cote, a, b, v, l, n, rng, depuis=0, fin=True):
    """A wing of flats across the avenue, from a to b metres off its middle, with n storeys above the ground floor.

    Bays and balconies take turns on the front, and the last three storeys step back on every side.
    depuis is the first storey that shows above the wing in front of it.
    """
    w, bas = b-a, n-3
    q, g = Piece(p,cote*(a+b)/2,v), Piece(vert,cote*(a+b)/2,v)
    corps(q,-w/2,w/2,0.,l,0.,haut(bas),'Blanc','Dalles')
    m = max(1,round(w/15.5))
    pas = w/m
    for i in range(m):                                     # projecting bays, one storey higher than the terrace
        c = (i+.5-m/2)*pas
        corps(q,c-3.1,c+3.1,-1.2,1.75,haut(max(0,depuis-1)),haut(bas+1),'Blanc doux','Dalles')
        q.block(c,.24,haut(bas+1)+.32,6.5,3.2,.7,'Blanc')
        for j in range(depuis,bas+1):
            for s in (-1,1):
                croisee(q,c+s*1.5,-1.2,haut(j)+.9,1.45,1.7,vitre(rng),rideau=store(rng),appui=fin)
    for i in range(m+1):
        c = (i-m/2)*pas
        for s in (-1,1):
            u = c+s*2.4
            for j in range(depuis,bas) if abs(u) < w/2-1. else ():
                z = haut(j)
                croisee(q,u,0.,z+.1,1.7,2.3,vitre(rng),rideau=store(rng,.3),appui=False)
                q.block(u,-.62,z-.02,3.8,1.24,.18,'Blanc')
                q.block(u,-1.18,z+.5,3.8,.13,.92,'Blanc froid')
                if fin and rng.random() < .16:
                    boule(g,u+rng.uniform(-1.3,1.3),-.9,z+.7,.42,.85,'Buis %d'%rng.randint(2,5),rng)
        if abs(c) < w/2-1.:
            pan(q,c,-.06,haut(depuis)+.3,.75,haut(bas)-haut(depuis)-.9,'Escalier')
            for j in range(depuis,bas):
                pan(q,c,-.11,haut(j)-.25,.85,.6,'Blanc')
    for k in range(3):
        bord, moitie = w/2-4.*k, w/2-4.*(k+1)
        y, z, arriere = 1.7*(k+1), haut(bas+k), l-1.1*(k+1)
        corps(q,-moitie,moitie,y,arriere,z,z+3.05,'Blanc' if k%2 else 'Blanc doux','Dalles')
        q.block(0.,y-1.66,z+.38,2.*bord+.16,.22,.96,'Blanc')
        for s in (-1,1):
            q.block(s*(bord-.03),(y-1.55+l-1.1*k)/2,z+.38,.22,l-1.1*k-y+1.5,.96,'Blanc')
        portes = max(2,round(2.*moitie/3.6))
        for i in range(portes):
            u = (i+.5-portes/2)*2.*moitie/portes
            croisee(q,u,y,z+.1,1.9,2.3,vitre(rng),appui=False)
            if rng.random() < .3:
                banne(q,u,y-.05,z+2.75,3.,1.35,.55,rng.choice(stores),1,.2)
        for i in range(round(bord/1.6)):
            if rng.random() < .62:
                boule(g,rng.uniform(-.96,.96)*bord,y-1.3,z+.55,rng.uniform(.4,.62),rng.uniform(.6,1.25),'Buis %d'%rng.randint(2,5),rng)
    z, a1 = haut(n), w/2-12.
    q.block(0.,5.14,z+.3,2.*a1+.16,.22,.8,'Blanc')
    q.block(rng.uniform(-.3,.3)*a1,8.6,z+1.4,4.6,3.6,2.8,'Blanc doux')
    for s in (-1,1):
        q.block(s*rng.uniform(.62,.85)*a1,7.6,z+1.1,1.7,.8,2.2,'Blanc creux')
        for i in range(3):
            q.vertical(s*.73*a1+.5*(i-1),7.6,z+2.2,z+2.9,.17,'Tuile vieille',n=5)
    f = Piece(q,-cote*w/2,l/2,0.,-cote*pi/2)               # the end on the avenue
    for j in range(bas):
        z = haut(j)
        for u in (-5.2,5.2):
            croisee(f,u,0.,z+.9,1.5,1.7,vitre(rng),rideau=store(rng))
        croisee(f,0.,0.,z+.1,1.8,2.3,vitre(rng),rideau=store(rng,.4),appui=False)
        f.block(0.,-.62,z-.02,4.6,1.24,.18,'Blanc')
        f.block(0.,-1.18,z+.5,4.6,.13,.92,'Blanc froid')


def boutiques(f, u0, u1, pas, rng, l=2.5, raies=1, y=0.):
    """A row of shops in the wall v = y: panes, painted fascias and awnings in many colours."""
    n = max(1,round((u1-u0)/pas))
    pas = (u1-u0)/n
    first = rng.randrange(8)
    for i in range(n):
        u, toile = u0+(i+.5)*pas, toiles[(first+3*i)%8]
        pan(f,u,y-.06,.3,.86*pas,3.,rng.choice(vitrines))
        pan(f,u+.09*pas,y-.11,.3,.12,3.,'Acier')
        pan(f,u,y-.08,3.45,.94*pas,.75,rng.choice(('Marine','Porte','Toile lie','Gris foncé','Vert','Crème')))
        if rng.random() < .86:
            banne(f,u,y-.1,3.75,.9*pas,l,1.,toile,raies if i%2 == 0 else 1)


def groupe(name, cote, v0, v1, etages, rng, premier=False):
    """One of the six residential groups: stepped wings across a lower spine, and shops along the avenue."""
    p, vert = Relief(), Relief()
    l = 16. if premier else 14.
    for i,n in enumerate(etages):
        v, devant = v0+(v1-v0-l)*i/(len(etages)-1), premier and i == 0
        aile(p,vert,cote,32.7 if devant else 14.,77.-2.5*(i%2),v,l,n,rng,0 if devant else n-6,devant or i == 1)
        if devant:
            q = Piece(p,cote*54.85,v)
            corps(q,-22.15,22.15,-1.3,.1,0.,haut(0),'Blanc creux','Dalles')
            boutiques(q,-22.,22.,5.5,rng,2.3,7,-1.3)
    a = v0+(l if premier else .4)
    corps(p,min(cote*18.,cote*32.),max(cote*18.,cote*32.),a,v1-1.,0.,haut(6),'Blanc doux','Dalles')
    corps(p,min(cote*14.,cote*18.2),max(cote*14.,cote*18.2),a,v1-.1,0.,haut(0),'Blanc creux','Dalles')
    f = Piece(p,cote*18.,0.,0.,-cote*pi/2)
    for i in range(round((v1-a-2.)/3.6)):
        for j in range(6):
            croisee(f,-cote*(a+2.6+3.6*i),0.,haut(j)+.9,1.5,1.7,vitre(rng),rideau=store(rng),appui=False)
    f = Piece(p,cote*14.,0.,0.,-cote*pi/2)
    boutiques(f,*sorted((-cote*(a+.4),-cote*(v1-.3))),6.,rng)
    if premier:
        f = Piece(p,cote*14.,0.,0.,-cote*pi/2)
        boutiques(f,*sorted((-cote*3.4,-cote*17.6)),4.7,rng,2.5,1,-.05)
    p.draw(name,0.,0.,0.)
    vert.draw('Terrace flowers • '+name,0.,0.,0.)


# --- The far end of the avenue ---------------------------------------------------------------

def disque(f, u, y, z, r, m, n=16):
    f.face([(u+r*cos(2.*pi*i/n),y,z+r*sin(2.*pi*i/n)) for i in range(n)],m)


def mairie():
    """The town hall: tall pilasters below a plain cornice, and a slim square belfry with a clock."""
    p = Relief(350.)
    q = Piece(p,-7.,350.)
    for i in range(3):
        q.block(0.,-1.2-1.1*(2-i),.3+.35*i,30.+2.2*(2-i),5.,.7,'Dalles')
    corps(q,-20.,20.,0.,18.,0.,20.,'Pierre claire','Zinc')
    for s in (-1,1):
        corps(q,min(s*20.,s*27.),max(s*20.,s*27.),2.,16.,0.,14.,'Pierre claire','Zinc')
        for z in (3.,8.6):
            pan(q,s*23.5,1.85,z,3.,3.6,'Vitre 3')
    for i in range(9):
        u = 3.9*(i-4)
        pan(q,u,-.25,2.,2.3,12.6,'Vitre %d'%(3,2,5,3,3,2,5,3,2)[i])
        for z in (6.,10.4):
            pan(q,u,-.4,z,2.3,.9,'Pierre claire')
        pan(q,u,-.25,16.7,1.9,1.5,'Vitre 1')
    for i in range(10):
        q.block(3.9*(i-4.5),-.55,8.3,1.25,1.1,13.4,'Crème')
    q.block(0.,-.35,15.6,40.8,1.6,1.1,'Crème')
    q.block(0.,-.1,20.1,41.2,1.4,1.,'Crème')
    t = Piece(q,1.,7.)                                      # the belfry
    corps(t,-4.1,4.1,0.,8.2,20.,50.,'Pierre claire')
    for u in (-3.6,-1.25,1.25,3.6):
        t.block(u,-.2,36.,.85,.5,31.,'Crème')
        t.block(4.3,4.1+u,36.,.5,.85,31.,'Crème')
    for u in (-2.4,0.,2.4):
        pan(t,u,-.12,24.,.8,22.,'Vitre 2')
    t.block(0.,4.1,51.,9.8,9.8,1.4,'Crème')
    corps(t,-3.9,3.9,.2,8.,51.6,58.6,'Pierre claire')
    disque(t,0.,-.1,55.2,2.9,'Crème')
    disque(t,0.,-.3,55.2,2.5,'Cadran')
    for a,r,e in ((.95,1.5,.26),(2.5,2.1,.18)):
        c, s = cos(a), sin(a)
        t.face([(-.3*c+e*s,-.45,55.2-.3*s-e*c),(r*c+.5*e*s,-.45,55.2+r*s-.5*e*c),(r*c-.5*e*s,-.45,55.2+r*s+.5*e*c),(-.3*c-e*s,-.45,55.2-.3*s+e*c)],'Noir')
    for i in range(12):
        disque(t,2.1*cos(pi*i/6),-.4,55.2+2.1*sin(pi*i/6),.17,'Noir',6)
    t.block(0.,4.1,59.,9.2,9.2,.9,'Crème')
    corps(t,-2.7,2.7,1.4,6.8,59.4,62.6,'Pierre claire')
    t.block(0.,4.1,62.9,6.2,6.2,.7,'Crème')
    t.vertical(0.,4.1,63.2,68.,.16,'Acier',n=5)
    p.draw('Hôtel de ville',0.,0.,0.)
    for i,u in enumerate((-19.,-7.,5.)):                   # flags on short staffs in front
        f, k = pose('Mâts',u,344.)
        f.tube((0.,0.,0.),(0.,0.,12.5*k),.12*k,'Acier blanc',.08*k,5)
        x, d, z, _ = plan(u,344.)
        tricolour('Drapeau %d'%(i+1),x,d,z+12.3*k,5.2*k,('Bleu','Peinture','Rouge'),.35,vertical=True)


def theatre():
    """A plain theatre on the right of the square. Its corner is round and its foyer glazed."""
    p = Relief(296.)
    n, r = 10, 8.
    q = Piece(p,8.,290.)
    bord = [(r-r*sin(.5*pi*i/n),r-r*cos(.5*pi*i/n)) for i in range(n+1)]                # from the front round to the side on the square
    for m,z0,z1 in (('Vitrine 1',.3,4.2),('Blanc froid',4.2,17.)):
        for (a,b),(c,e) in zip(bord,bord[1:]):
            p2 = [(c,e,z0),(a,b,z0),(a,b,z1),(c,e,z1)]
            q.face(p2,m)
        q.face([(r,0.,z0),(40.,0.,z0),(40.,0.,z1),(r,0.,z1)],m)
        q.face([(0.,34.,z0),(0.,r,z0),(0.,r,z1),(0.,34.,z1)],m)
    q.face([*((a,b,17.) for a,b in bord[::-1]),(40.,0.,17.),(40.,34.,17.),(0.,34.,17.)],'Zinc')
    for z,h in ((4.2,.7),(16.6,1.)):                       # canopy and cornice
        out = [(a-.9*sin(.5*pi*i/n)*(1. if z < 9. else .35),b-.9*cos(.5*pi*i/n)*(1. if z < 9. else .35)) for i,(a,b) in enumerate(bord)]
        for (a,b),(c,e) in zip(out,out[1:]):
            q.face([(c,e,z),(a,b,z),(a,b,z+h),(c,e,z+h)],'Blanc')
            q.face([(c,e,z+h),(a,b,z+h),(r,r,z+h+.02)],'Blanc')
        q.block((r+40.)/2,-.2,z+h/2,40.-r,1.4 if z < 9. else .6,h,'Blanc')
    for i in range(6):
        pan(q,11.+4.6*i,-.3,7.,1.1,8.2,'Vitre %d'%(2,3,2,5,2,3)[i])
        pan(q,13.3+4.6*i,-.3,6.4,1.5,8.8,('Toile lie','Toile orange','Toile turquoise')[i%3])
    corps(q,12.,34.,14.,30.,17.,25.,'Blanc doux','Zinc')
    p.draw('Théâtre',0.,0.,0.)


def fontaine():
    """The basin in front of the town hall."""
    f, k = pose('Fontaine',0.,312.)
    for r,z,m in ((8.4,.5,'Dalles'),(7.6,.9,'Crème')):
        f.tube((0.,0.,0.),(0.,0.,z*k),r*k,m,r*k,24)
    f.tube((0.,0.,.7*k),(0.,0.,.96*k),7.*k,'Bassin',7.*k,24)
    f.tube((0.,0.,.9*k),(0.,0.,2.2*k),.9*k,'Crème',.7*k,10)
    f.tube((0.,0.,2.2*k),(0.,0.,2.7*k),1.1*k,'Crème',2.9*k,14)
    f.tube((0.,0.,2.6*k),(0.,0.,4.6*k),.8*k,'Jet',.25*k,8)
    for i in range(8):
        a = pi*i/4.
        f.tube((4.8*k*cos(a),4.8*k*sin(a),.9*k),(4.4*k*cos(a),4.4*k*sin(a),2.6*k),.26*k,'Jet',.14*k,5)
    f.light('Fontaine',(0.,-5.*k,2.*k),14.,.2,'ffd9a8')


# --- Planting --------------------------------------------------------------------------------

def touffe(f, x, d, z, rx, rz, family, tone, rng, fans=9):
    """A tuft of a crown: a shaded core inside loose leaves, the palest on top."""
    f.lump(x,d,z,.82*rx,.82*rx,.8*rz,'%s %d'%(family,max(0,tone-1)),rng,n=6)
    start = rng.uniform(0.,2.*pi)
    for i in range(fans):
        a, v, r = start+2.39996*i, 1.8*(i+rng.uniform(.1,.9))/fans-.8, rng.uniform(.66,.92)
        u, hue = r*sqrt(max(0.,1.-v*v)), tone+round(1.5*v)+rng.choice((-1,0,0,1))
        for j in (-1,1):
            leaf(f,(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v*r),rx*rng.uniform(.4,.62),.27*rx,a+.62*j,rz*(.3*v+rng.uniform(-.24,.2)),'%s %d'%(family,max(0,min(6,hue+(j > 0)))))


def arbre(f, h, r, rng, family='Platane', count=9, name='Crown clusters • platanes', bas=.36, plein=True):
    """A plane tree or another broadleaf: a pale trunk, three limbs and a full crown, dark below and light on top."""
    bark = 'Écorce' if family == 'Platane' else 'Écorce brune'
    f.tube((0.,0.,-.04*h),(0.,0.,(bas+.08)*h),.03*h,bark,.02*h,6)
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube((0.,0.,bas*h),(.5*r*cos(a),.5*r*sin(a),.68*h),.016*h,bark,.007*h,4)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        t = (i+.5)/count
        a = 2.39996*i+.7*rng.random()
        q = .72*r*sqrt(max(.03,1.-(2.*t-.85)**2))*rng.uniform(.82,1.1)
        size = r*rng.uniform(.46,.58)*(1.-.16*t)*(10./count)**.28
        at = q*cos(a), q*sin(a), h*(bas+.1+(.82-bas)*t)
        tone = min(5,max(1,1+round(2.6*t)+rng.randint(0,1)))
        if plein:
            crown.spray(*at,size,size,.86*size,'%s %d'%(family,tone),rng,n=6,close=True)
        else:
            touffe(crown,*at,size*1.05,.92*size,family,tone,rng)
    crown.finish_crown(first)


def buisson(f, r, rng, family='Buis', fleur=None, count=2):
    """A shrub, some of them in flower."""
    crown = f.child(name='Crown clusters • buissons')
    first = len(crown.parts.faces)
    for i in range(count):
        a = 2.1*i+rng.random()
        touffe(crown,.4*r*cos(a),.4*r*sin(a),.6*r,.72*r,.64*r,family,rng.choice((2,3,3)),rng,7)
    if fleur is not None:
        for i in range(12):
            a, z = 2.39996*i, rng.uniform(.25,1.)
            q = r*1.02*sqrt(max(.05,1.-(1.35*z-.5)**2))
            leaf(crown,(q*cos(a),q*sin(a),1.15*r*z+.1*r),.36*r,.24*r,a+rng.uniform(-1.,1.),.12*r,'Fleur %d'%fleur)
    crown.finish_crown(first)


def haie(f, p, q, h, w, rng, family='Buis'):
    """A clipped hedge between two points of a frame."""
    g = f.child(name='Clipped hedges • haies')
    l = hypot(q[0]-p[0],q[1]-p[1])
    n = max(1,round(l/(1.5*w)))
    for i in range(n):
        t = (i+.5)/n
        g.lump(p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),.5*h,.62*l/n+.02,.62*w+.02,.62*h,'%s %d'%(family,rng.choice((2,3,3,4))),rng,n=6)


def massif(f, u, v, w, l, k, rng, tons, vert='Tilleul'):
    """A drift of flowers over a bed of w x l metres."""
    g = f.child(name='Terrace flowers • massifs')
    for _ in range(max(3,round(1.9*w*l))):
        x, d, r = u*k+rng.uniform(-.47,.47)*w*k, v*k+rng.uniform(-.44,.44)*l*k, rng.uniform(.26,.36)*k
        g.lump(x,d,.12*k+.5*r,r,r,.9*r,'%s %d'%(vert,rng.choice((2,3,4))),rng,n=5,bands=2)
        g.lump(x+.04*k,d-.05*k,.2*k+1.25*r,.72*r,.72*r,.52*r,'Fleur %d'%rng.choice(tons),rng,n=5,bands=2)


# --- People, traffic and street furniture ----------------------------------------------------

habits = 'Peinture','Peinture','Bleu','Rouge','Jaune','Vert','Bleu clair','Rose','Lilas','Marine','Orange','Beige','Gris'
laques = 'Peinture','Peinture','Gris','Gris','Gris foncé','Rouge','Bleu','Marine','Beige','Bleu clair'


def passant(f, rng, h, assis=False):
    """Someone on foot, or on a chair whose seat is at the height of the knees."""
    h *= rng.uniform(.9,1.08)
    veste, jambes, peau = rng.choice(habits), rng.choice(('Marine','Marine','Gris foncé','Beige','Noir','Bleu')), rng.choice(('Peau','Peau','Peau foncée'))
    pas, low = rng.uniform(.02,.1)*h, -.2*h if assis else 0.
    if not assis and rng.random() < .22:
        f.tube((0.,0.,.2*h),(0.,0.,.5*h),.15*h,veste,.08*h,n=6)
        jambes = peau
    for s in (-1,1):
        if assis:
            f.line([(s*.055*h,0.,.27*h),(s*.06*h,-.2*h,.27*h),(s*.06*h,-.22*h,.02*h)],.045*h,jambes,n=4)
        else:
            f.tube((s*.05*h,s*pas,0.),(s*.045*h,0.,.46*h),.045*h,jambes,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h+low),(s*.15*h,-s*pas-.02*h,.44*h+low),.032*h,peau,n=3)
    f.tube((0.,0.,.42*h+low),(0.,0.,.8*h+low),.1*h,veste,.12*h,n=6)
    f.lump(0.,0.,.9*h+low,.065*h,.07*h,.085*h,peau,n=6)
    f.lump(0.,.018*h,.935*h+low,.072*h,.072*h,.07*h,rng.choice(('Cheveux','Cheveux','Cheveux','Cheveux clairs','Gris','Beige')),n=6)


def gens(spots, rng, w=.16):
    """Couples and small groups around (u, v, how many) on the plan."""
    for u,v,count in spots:
        f, k = pose('Passants',u,v,rng.uniform(0.,360.),w)
        for i in range(count):
            r = (i-(count-1)*.5)*.85*k
            passant(f.child(r+rng.uniform(-.1,.1)*k,rng.uniform(-.2,.2)*k,0.,rng.uniform(0.,360.)),rng,(1.78 if i < 2 or rng.random() < .5 else 1.25)*k)


def voiture(f, l, laque, haute=False):
    """A small car, nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,laque)
    top = .42*l if haute else .35*l
    a, b, c, e = (-.48,.32,-.46,.2) if haute else (-.42,.28,-.3,.1)
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],laque if haute and i != 1 else 'Vitre 1')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,laque)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Gomme',n=8)
    for s in (-1,1):
        for u,mat in ((.504,'Lanterne'),(-.504,'Feu arrière')):
            f.face([(u*l,s*.14*l-.04*l,.155*l),(u*l,s*.14*l+.04*l,.155*l),(u*l,s*.14*l+.04*l,.2*l),(u*l,s*.14*l-.04*l,.2*l)][::1 if u > 0. else -1],mat)


def autobus(f, l):
    """A white and red town bus without lettering, nose towards +x."""
    f.box(0.,0.,.13*l,l,.215*l,.13*l,'Peinture')
    f.box(0.,0.,.2*l,l*1.004,.222*l,.09*l,'Vitre 3')
    for i in range(8):
        f.box((i/7-.5)*.97*l,0.,.2*l,.012*l,.227*l,.092*l,'Peinture')
    f.box(0.,0.,.082*l,l*1.003,.219*l,.03*l,'Rouge')
    f.box(0.,0.,.258*l,.99*l,.21*l,.03*l,'Peinture')
    f.box(-.1*l,0.,.28*l,.4*l,.14*l,.026*l,'Gris')
    for u in (-.3,.32):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.042*l),(u*l,s*.113*l,.042*l),.042*l,'Gomme',n=9)
    for s in (-1,1):
        f.box(.502*l,s*.075*l,.1*l,.01*l,.03*l,.02*l,'Lanterne')
        f.box(-.502*l,s*.08*l,.1*l,.01*l,.02*l,.03*l,'Feu arrière')


def velo(f, k, rng, rider=True):
    """A bicycle towards +x, with or without its rider. k is the size of a metre."""
    laque = rng.choice(('Rouge','Bleu','Vert','Noir','Jaune'))
    for x in (-.52,.52):
        f.tube((x*k,-.02*k,.34*k),(x*k,.02*k,.34*k),.34*k,'Gomme',n=12)
        f.tube((x*k,-.026*k,.34*k),(x*k,.026*k,.34*k),.27*k,'Zinc',n=12)
    f.line([(-.52*k,0.,.34*k),(-.1*k,0.,.9*k),(.44*k,0.,.92*k),(.52*k,0.,.34*k)],.035*k,laque,n=4)
    f.line([(-.1*k,0.,.9*k),(.02*k,0.,.32*k),(.44*k,0.,.86*k)],.03*k,laque,n=4)
    f.tube((.42*k,-.24*k,1.04*k),(.42*k,.24*k,1.04*k),.025*k,'Acier',n=4)
    if rider:
        for s in (-1,1):
            f.line([(-.14*k,s*.09*k,1.05*k),(.18*k,s*.1*k,.8*k),(.04*k,s*.1*k,(.4-.14*s)*k)],.075*k,'Marine',n=4)
            f.tube((.12*k,s*.16*k,1.58*k),(.42*k,s*.18*k,1.08*k),.05*k,'Peau',n=3)
        f.tube((-.14*k,0.,1.*k),(.1*k,0.,1.68*k),.17*k,rng.choice(habits),.2*k,n=6)
        f.lump(.16*k,0.,1.86*k,.11*k,.11*k,.14*k,'Peau',n=6)
        f.lump(.14*k,0.,1.94*k,.14*k,.13*k,.11*k,rng.choice(('Peinture','Rouge','Cheveux','Jaune')),n=6)


def banc(f, k):
    """A slatted bench, seen from its front."""
    for i in range(3):
        f.box(0.,(-.16+.16*i)*k,.44*k,1.9*k,.12*k,.06*k,'Bois')
    f.box(0.,.28*k,.74*k,1.9*k,.06*k,.26*k,'Bois')
    for s in (-1,1):
        f.box(s*.7*k,.06*k,.21*k,.08*k,.46*k,.42*k,'Acier')
        f.tube((s*.7*k,.26*k,.4*k),(s*.7*k,.3*k,.86*k),.03*k,'Acier',n=3)


def lampadaire(f, k, watts=0., h=5.4, bras=(-1,1)):
    """A lamp post with globes on short arms, as in the thirties. Only some carry a real light."""
    f.tube((0.,0.,0.),(0.,0.,.9*k),.13*k,'Acier',.09*k,7)
    f.tube((0.,0.,.9*k),(0.,0.,h*k),.065*k,'Acier',.05*k,6)
    for s in bras:
        f.line([(0.,0.,(h-.5)*k),(s*.5*k,0.,(h-.35)*k),(s*.72*k,0.,(h-.1)*k)],.035*k,'Acier',n=4)
        f.lump(s*.72*k,0.,(h+.22)*k,.27*k,.27*k,.29*k,'Lanterne',n=8)
    if not bras:
        f.lump(0.,0.,(h+.26)*k,.3*k,.3*k,.32*k,'Lanterne',n=8)
    if watts:
        f.light('Lampadaire',(0.,0.,(h-.7)*k),watts,.12,'ffc583')


def tablee(f, k, toile, rng, parasol=True):
    """A café table with chairs and guests, most of them below a parasol."""
    if parasol:
        r, h = 1.35*k, 2.2*k
        f.tube((0.,0.,0.),(0.,0.,h+.35*k),.035*k,'Acier blanc',n=4)
        rim = [(r*cos(pi*i/4),r*sin(pi*i/4)) for i in range(8)]
        for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
            f.face([(*p,h),(*q,h),(0.,0.,h+.45*k)],toile if i%2 else 'Toile crème')
            f.face([(*p,h-.16*k),(*q,h-.16*k),(*q,h),(*p,h)],toile)
    f.tube((0.,0.,.68*k),(0.,0.,.74*k),.44*k,'Peinture',n=8)
    f.tube((0.,0.,0.),(0.,0.,.68*k),.04*k,'Acier',n=4)
    for a in (20.,140.,260.):
        g = f.child(0.,0.,0.,a+rng.uniform(-20.,20.)).child(0.,.82*k)
        g.box(0.,0.,.44*k,.42*k,.42*k,.05*k,'Bois')
        g.box(0.,.2*k,.7*k,.42*k,.05*k,.46*k,'Bois')
        for s in (-1,1):
            g.tube((s*.16*k,.16*k,0.),(s*.16*k,.16*k,.44*k),.025*k,'Acier',n=3)
        if rng.random() < .8:
            passant(g.child(0.,0.,.02*k),rng,1.7*k,True)


def etal(f, k, toile, rng, l=3.4):
    """A market stall: striped canvas over crates of fruit, vegetables and flowers."""
    for u in (-.47*l,.47*l):
        for v,h in ((-1.,2.05),(1.,2.3)):
            f.tube((u*k,v*k,0.),(u*k,v*k,h*k),.04*k,'Acier blanc',n=4)
    n = 7
    for i in range(n):
        a, b = (i/n-.5)*1.06*l*k, ((i+1)/n-.5)*1.06*l*k
        c = toile if i%2 == 0 else 'Toile crème'
        for v0,h0,v1,h1 in ((-1.45,2.,-.1,2.75),(-.1,2.75,1.25,2.25)):
            f.face([(a,v0*k,h0*k),(b,v0*k,h0*k),(b,v1*k,h1*k),(a,v1*k,h1*k)],c)
        f.face([(a,-1.45*k,1.74*k),(b,-1.45*k,1.74*k),(b,-1.45*k,2.*k),(a,-1.45*k,2.*k)],c)
    f.box(0.,-.5*k,.8*k,.94*l*k,1.5*k,.08*k,'Bois')
    f.face([(-.47*l*k,-1.26*k,.05*k),(.47*l*k,-1.26*k,.05*k),(.47*l*k,-1.26*k,.78*k),(-.47*l*k,-1.26*k,.78*k)],'Toile crème')
    for i in range(6):
        for j in range(2):
            f.box((i-2.5)*.155*l*k,(-.86+.68*j)*k,(.93+.03*((i+j)%2))*k,.135*l*k,.56*k,.2*k,rng.choice(('Rouge','Orange','Jaune','Vert','Lilas','Rose','Toile verte','Beige')))


def feu(f, k):
    """Traffic lights."""
    f.tube((0.,0.,0.),(0.,0.,3.2*k),.06*k,'Acier',n=5)
    f.box(0.,-.12*k,2.7*k,.32*k,.2*k,.95*k,'Noir')
    for z,mat in ((3.,'Rouge'),(2.7,'Orange'),(2.4,'Vert')):
        f.tube((0.,-.22*k,z*k),(0.,-.26*k,z*k),.1*k,mat,n=7)


def zebre(b, u, v, w, l, along=False, z=.05):
    """A zebra crossing of w x l metres. Its bars lie along the traffic, which runs down the avenue or across it."""
    n = max(3,round((l if along else w)/1.05))
    for i in range(n):
        c = (i+.5)/n-.5
        x, y, a, e = (u,v+c*l,w,.5) if along else (u+c*w,v,.5,l)
        b.face([(x-a/2,y-e/2,z),(x+a/2,y-e/2,z),(x+a/2,y+e/2,z),(x-a/2,y+e/2,z)],'Peinture')


# --- Houses around the quarter ---------------------------------------------------------------

crepis = ('Crépi ocre','Pierre claire'), ('Crépi rose','Pierre claire'), ('Crépi sable','Blanc'), ('Crépi gris','Blanc'), ('Crépi clair','Crépi gris'), ('Crépi vert','Blanc'), ('Crépi sable','Crème')


def toiture(f, w, l, z, rise, mat, mur):
    """A low roof of clay tiles with its ridge along the front, eaves and chimneys."""
    e, a = .09*l, .52*w
    drop = rise*e/(.5*l)
    for s in (-1,1):
        y = l/2+s*(l/2+e)
        pts = [(-a,y,z-drop),(a,y,z-drop),(a,l/2,z+rise),(-a,l/2,z+rise)]
        f.face(pts if s < 0 else pts[::-1],mat)
        f.face([(s*w/2,0.,z),(s*w/2,l,z),(s*w/2,l/2,z+rise-.01)][::s],mur)
    f.box(0.,-e,z-drop-.02,2.*a,.05,.05,'Zinc')
    f.tube((-a,l/2,z+rise),(a,l/2,z+rise),.04,'Tuile vieille',n=5)
    for s,c in ((-1,.34),(1,.27)):
        x, h = s*c*w, .16*l
        f.box(x,.62*l,z+.76*rise+h/2,.09*l,.17*l,h+.3*rise,mur)
        f.box(x,.62*l,z+.76*rise+h+.18*rise,.12*l,.2*l,.03,'Pierre claire')
        for j in (-1,1):
            f.tube((x,.62*l+.05*l*j,z+.76*rise+h+.18*rise),(x,.62*l+.05*l*j,z+.76*rise+h+.18*rise+.05*l),.022*l,'Tuile',n=6)


def maison(f, w, l, n, k, rng, ton=None, tuiles=True, boutique=False):
    """A plastered house of n storeys with shutters, front at -d. w and l are in the units of the scene, k is the size of a metre."""
    mur, cadre = ton or rng.choice(crepis)
    s, rez = 3.*k, (3.6 if boutique else 3.2)*k
    h = rez+s*(n-1)+.4*k
    f.box(0.,l/2,h/2-.1,w,l,h+.2,mur)
    f.box(0.,-.02,h-.1*k,w+.06,.12,.24*k,cadre)
    f.box(0.,-.008,rez-.05*k,w+.01,.05,.18*k,cadre)
    volets = rng.choice(('Persienne','Volet gris','Peinture','Porte'))
    b = max(2,round(w/(3.1*k)))
    for i in range(b):
        x = w*((i+.5)/b-.5)
        for j in range(n):
            z = .8*k if j == 0 else rez+s*(j-1)+.7*k
            if j == 0 and boutique:
                f.face([(x-1.2*k,-.02,.3*k),(x+1.2*k,-.02,.3*k),(x+1.2*k,-.02,2.8*k),(x-1.2*k,-.02,2.8*k)],rng.choice(vitrines))
                continue
            if j == 0 and i == b//2:
                f.face([(x-.6*k,-.02,.0),(x+.6*k,-.02,.0),(x+.6*k,-.02,2.4*k),(x-.6*k,-.02,2.4*k)],'Porte')
                continue
            f.face([(x-.62*k,-.012,z-.12*k),(x+.62*k,-.012,z-.12*k),(x+.62*k,-.012,z+1.72*k),(x-.62*k,-.012,z+1.72*k)],cadre)
            f.face([(x-.46*k,-.022,z),(x+.46*k,-.022,z),(x+.46*k,-.022,z+1.55*k),(x-.46*k,-.022,z+1.55*k)],vitre(rng))
            f.face([(x+.01*k,-.03,z),(x+.08*k,-.03,z),(x+.08*k,-.03,z+1.55*k),(x+.01*k,-.03,z+1.55*k)],cadre)
            for t in (-1,1):
                a, c = sorted((x+t*.62*k,x+t*1.05*k))
                f.face([(a,-.026,z-.04*k),(c,-.026,z-.04*k),(c,-.026,z+1.6*k),(a,-.026,z+1.6*k)],volets)
    for t in (-1,1):
        g = f.child(t*w/2,l/2,0.,90.*t)
        for j in range(n):
            for c in (-.24*l,.22*l):
                z = 1.*k if j == 0 else rez+s*(j-1)+.8*k
                if rng.random() < .8:
                    g.face([(c-.5*k,-.014,z-.1*k),(c+.5*k,-.014,z-.1*k),(c+.5*k,-.014,z+1.5*k),(c-.5*k,-.014,z+1.5*k)],cadre)
                    g.face([(c-.38*k,-.024,z),(c+.38*k,-.024,z),(c+.38*k,-.024,z+1.4*k),(c-.38*k,-.024,z+1.4*k)],vitre(rng))
    if tuiles:
        toiture(f,w,l,h,.2*l,rng.choice(('Tuile','Tuile','Tuile vieille')),mur)
    else:
        f.box(0.,l/2,h+.012,w-.1,l-.1,.03,'Gravillon')
        for u,v,a,c in ((0.,.05,w+.04,.12),(0.,l-.05,w+.04,.12),(-w/2+.04,l/2,.12,l-.12),(w/2-.04,l/2,.12,l-.12)):
            f.box(u,v,h+.3*k,a,c,.6*k,cadre)
        f.box(.18*w,.6*l,h+1.2*k,3.2*k,3.*k,2.4*k,mur)
        for u in (-.3,-.1):
            f.box(u*w,.45*l,h+.55*k,1.6*k,1.2*k,1.1*k,'Zinc')
    return h


def rangee(name, u0, u1, v, l, etages, rng, tuiles=.75, boutique=False):
    """Houses side by side on the plan, fronts towards the viewer at v, l metres deep."""
    u, i = u0, rng.randrange(7)
    while u < u1-6.:
        w = min(rng.uniform(11.,16.),u1-u)
        w = u1-u if u1-u-w < 7. else w
        f, a, b, k = parcelle('Maisons • '+name,u,u+w,v,v+l)
        n = etages[i%len(etages)]
        maison(f,a+.004,min(b,l*k*1.25),n,k,rng,crepis[i%7],n < 5 and rng.random() < tuiles,boutique)
        u, i = u+w, i+1


# --- The old workshop ------------------------------------------------------------------------

def arcade(f, u, y, z, w, h, cadre, verre, m=5):
    """A window below a flat arch, with steel bars."""
    def outline(a, low, top):
        return [(u-a,y,low),(u+a,y,low),*((u+a*cos(pi*i/m),y,top+.34*a*sin(pi*i/m)) for i in range(m+1))]
    f.face(outline(.5*w+.05,z-.05,z+h+.03),cadre)
    f.face([(a,b-.012,c) for a,b,c in outline(.5*w,z,z+h)],verre)
    for t in (-.21,.13):
        pan(f,u+t*w,y-.02,z,.022,h+.02,'Acier blanc')
    for t in (.36,.71):
        pan(f,u,y-.022,z+t*h,w,.02,'Acier blanc')


soierie_at = -7.75, -22.6, -22.


def soierie(rng):
    """A silk workshop, now studios: brick walls, five saw-teeth glazed towards the north and a tall chimney."""
    x, d, turn = soierie_at
    f = Frame('Soierie',x,d,.03,turn)
    w, n, pas, h, g = 6.6, 5, 1.72, 1.12, .4
    a, b = w/2, n*pas/2
    f.box(0.,0.,h/2-.1,w,2.*b,h+.2,'Brique')
    f.box(0.,0.,.06,w+.08,2.*b+.08,.16,'Pierre claire')
    for i in range(n):
        v = -b+i*pas
        for s in (-1,1):
            f.face([(s*a,v,h),(s*a,v+pas,h),(s*a,v+.1,h+g)][::s],'Brique')
            f.tube((s*(a+.01),v+.1,h+g+.02),(s*(a+.01),v+pas,h+.03),.045,'Pierre claire',n=4)
            f.tube((s*(a+.01),v,h+.02),(s*(a+.01),v+.1,h+g+.02),.045,'Pierre claire',n=4)
        f.face([(-a,v+.1,h+g),(a,v+.1,h+g),(a,v+pas,h+.02),(-a,v+pas,h+.02)],'Tuile' if i%2 else 'Tuile vieille')
        f.tube((-a,v+.1,h+g+.01),(a,v+.1,h+g+.01),.035,'Zinc',n=5)
        m = 14
        for j in range(m):
            p, q = -a+w*j/m, -a+w*(j+1)/m
            f.face([(p,v-.004,h+.05),(q,v-.004,h+.05),(q,v+.09,h+g),(p,v+.09,h+g)],sheds[(3*j+5*i+j*j)%3])
            f.tube((p,v-.016,h+.03),(p,v+.08,h+g),.013,'Acier blanc',n=3)
        f.tube((-a,v+.035,h+.05+.42*(g-.05)),(a,v+.035,h+.05+.42*(g-.05)),.012,'Acier blanc',n=3)
        f.box(0.,v-.03,h+.02,w,.09,.05,'Zinc')
    face = f.child(0.,-b)                                   # the front on the yard
    for i in range(7):
        u = w*((i+.5)/7-.5)
        if i == 3:
            pan(face,u,-.012,.02,.84,.84,'Porte')
            for t in (-.27,-.02,.24):
                pan(face,u+t,-.024,.44,.18,.34,'Shed 1')
        else:
            arcade(face,u,-.012,.2,.62,.56,'Pierre claire','Vitre %d'%rng.choice((2,3,4,5)))
        face.box(w*(i/7-.5),-.035,h/2,.14,.07,h,'Brique claire')
    face.box(a-.07,-.035,h/2,.14,.07,h,'Brique claire')
    face.box(0.,-.03,h-.06,w+.02,.09,.1,'Brique claire')
    side = f.child(a,0.,0.,90.)                             # the gable wall towards the avenue
    for i in range(n):
        v = -b+(i+.5)*pas
        arcade(side,v-.02,-.012,.24,.74,.6,'Pierre claire','Vitre %d'%rng.choice((2,3,4,5)))
        side.box(v-pas/2+.05,-.035,h/2,.14,.07,h-.01,'Brique claire')
        side.tube((v-.42,-.02,h+.13),(v-.42,-.03,h+.13),.075,'Pierre claire',n=10)
    side.box(0.,-.028,h-.1,2.*b,.08,.08,'Brique claire')
    c = f.child(-2.5,b+.75,name='Cheminée')
    cheminee(c,5.4,.3)
    f.box(-1.3,b+.6,.45,1.7,1.1,.95,'Brique foncée')
    f.box(-1.3,b+.6,.95,1.84,1.24,.07,'Zinc')


def cheminee(f, h, r):
    """A round brick stack on a square foot, with iron rings and a corbelled head."""
    f.box(0.,0.,.08*h,3.*r,3.*r,.2*h,'Brique')
    f.box(0.,0.,.185*h,3.3*r,3.3*r,.025*h,'Pierre claire')
    f.tube((0.,0.,.19*h),(0.,0.,.94*h),1.16*r,'Brique',.74*r,16)
    for i in range(5):
        z = h*(.3+.13*i)
        q = r*(1.16-.42*(z/h-.19)/.75)+.012
        f.tube((0.,0.,z),(0.,0.,z+.035),q,'Acier',q,16)
    for a,b,p,q,mat in ((.92,.945,.8,1.,'Brique claire'),(.945,.975,1.,1.,'Brique claire'),(.975,1.,.86,.82,'Brique foncée')):
        f.tube((0.,0.,a*h),(0.,0.,b*h),p*r,mat,q*r,16)


# --- New blocks with gardens on their roofs --------------------------------------------------

def bac(f, u, v, w, l, k, rng, kind):
    """A raised bed: vegetables in rows, or flowers."""
    f.box(u*k,v*k,.28*k,w*k,l*k,.56*k,'Bois')
    f.box(u*k,v*k,.57*k,(w-.2)*k,(l-.2)*k,.04*k,'Terre')
    g = f.child(name='Terrace flowers • potagers')
    long = l > w
    n, m = max(2,round((l if long else w)/.75)), 2 if min(w,l) > 1. else 1
    ton = rng.choice((2,3,4,5))
    for i in range(n):
        for j in range(m):
            s, t = ((i+.5)/n-.5)*.9, ((j+.5)/m-.5)*.8
            x, y, r = u+(t*w if long else s*w), v+(s*l if long else t*l), rng.uniform(.3,.4)
            z = (.75 if kind != 'tuteurs' else .95)*k
            g.lump(x*k,y*k,z,r*k,r*k,(r if kind != 'tuteurs' else .62)*k,'%s %d'%(rng.choice(('Tilleul','Buis')),ton),rng,n=5,bands=2)
            if kind == 'fleurs' or (kind == 'tuteurs' and rng.random() < .7):
                g.lump(x*k,(y-.1)*k,z+(.36 if kind == 'fleurs' else .3)*k,.24*k,.24*k,.18*k,'Fleur %d'%rng.choice((0,4,5) if kind == 'tuteurs' else (1,2,3,4,6,7)),rng,n=5,bands=2)


def pergola(f, u, v, w, l, k, rng, vigne=True):
    """A timber pergola, half covered by a climber."""
    for x in (-w/2,0.,w/2):
        for y in (-l/2,l/2):
            f.box((u+x)*k,(v+y)*k,1.25*k,.16*k,.16*k,2.5*k,'Bardage')
    for y in (-l/2,l/2):
        f.box(u*k,(v+y)*k,2.56*k,(w+.7)*k,.14*k,.2*k,'Bardage')
    n = max(4,round(w/.62))
    for i in range(n):
        f.box((u+w*((i+.5)/n-.5))*k,v*k,2.74*k,.1*k,(l+.8)*k,.14*k,'Bardage')
    g = f.child(name='Terrace flowers • pergolas')
    for i in range(round(.8*w*l) if vigne else 0):
        g.lump((u+w*rng.uniform(-.5,.12))*k,(v+l*rng.uniform(-.55,.55))*k,2.86*k,.5*k,.5*k,.22*k,'Tilleul %d'%rng.randint(2,5),rng,n=6,bands=2)
        if i%2:
            g.lump((u+w*rng.uniform(-.5,.1))*k,(v-l*.52)*k,rng.uniform(1.9,2.6)*k,.24*k,.2*k,.34*k,'Fleur %d'%rng.choice((6,7,1)),rng,n=5,bands=2)


def serre(f, u, v, w, l, k):
    """A small greenhouse with white glazing bars."""
    h, g = 1.9*k, .95*k
    a, b, x, y = .5*w*k, .5*l*k, u*k, v*k
    f.box(x,y,.2*k,(w+.2)*k,(l+.2)*k,.4*k,'Dalles')
    for z0,s in ((0.,-1),(0.,1)):
        f.face([(x+s*a,y-b,.4*k),(x+s*a,y+b,.4*k),(x+s*a,y+b,h),(x+s*a,y-b,h)][::s],'Serre')
        f.face([(x-a,y+s*b,h),(x+a,y+s*b,h),(x+a,y,h+g),(x-a,y,h+g)][::-s],'Serre')
    f.face([(x-a,y-b,.4*k),(x+a,y-b,.4*k),(x+a,y-b,h),(x-a,y-b,h)],'Serre')
    for s in (-1,1):
        f.face([(x+s*a,y-b,h),(x+s*a,y+b,h),(x+s*a,y,h+g)][::s],'Serre')
    n = max(3,round(w/.9))
    for i in range(n+1):
        t = x-a+2.*a*i/n
        f.tube((t,y-b-.01,.4*k),(t,y-b-.01,h),.035*k,'Acier blanc',n=4)
        f.tube((t,y-b-.01,h),(t,y,h+g+.01),.035*k,'Acier blanc',n=4)
    for p,q in (((-a,-b,h),(a,-b,h)),((-a,0.,h+g),(a,0.,h+g)),((a,-b,h),(a,b,h)),((a,-b,h),(a,0.,h+g)),((a,b,h),(a,0.,h+g))):
        f.tube((x+p[0],y+p[1],p[2]),(x+q[0],y+q[1],q[2]),.045*k,'Acier blanc',n=4)


def solaires(f, u, v, n, k):
    """A row of solar panels, tilted towards the south, away from the viewer, and a second one the other way."""
    for i in range(n):
        x = (u+1.15*i)*k
        f.shape([(x-.52*k,(v-.7)*k,.72*k),(x+.52*k,(v-.7)*k,.72*k),(x+.52*k,(v+.7)*k,.22*k),(x-.52*k,(v+.7)*k,.22*k)],[(0,1,2,3)],'Panneau solaire')
        f.shape([(x-.52*k,(v-2.1)*k,.22*k),(x+.52*k,(v-2.1)*k,.22*k),(x+.52*k,(v-.74)*k,.72*k),(x-.52*k,(v-.74)*k,.72*k)],[(0,1,2,3)],'Panneau solaire')
    f.box((u+.575*(n-1))*k,(v-1.42)*k,.14*k,(1.15*n+.1)*k,1.5*k,.1*k,'Zinc')


def devanture(f, x, w, k, rng, toile=None):
    """A shop front: a plinth, two panes with goods behind them, a door, a painted fascia and perhaps an awning."""
    ton, verre = rng.choice(('Marine','Porte','Toile lie','Gris foncé','Vert','Bleu')), rng.choice(vitrines)
    f.box(x,-.02,1.6*k,w,.05,3.2*k,ton)
    for u,l,low in ((-.31,.32,.55),(.045,.27,.08),(.36,.22,.55)):
        pan(f,x+u*w,-.05,low*k,l*w,(2.75-low)*k,verre)
        pan(f,x+u*w,-.055,(low+.72*(2.75-low))*k,l*w,.07*k,ton)
    for u in (-.42,-.34,-.27,-.19,.29,.36,.43):
        pan(f,x+u*w,-.058,.56*k,.055*w,rng.uniform(.3,.85)*k,rng.choice(('Rouge','Orange','Jaune','Rose','Lilas','Bleu clair','Peinture','Toile verte','Beige')))
    f.box(x,-.035,3.02*k,w+.02,.1,.52*k,ton)
    if toile:
        banne(f,x,-.09,2.95*k,w,1.75*k,.62*k,toile,7,.2*k)


def immeuble_neuf(f, w, l, n, k, rng, mur, bois, boutique):
    """A block of flats of our days: tall windows, deep balconies, and a parapet around the roof."""
    s, rez = 3.*k, 3.7*k
    h = rez+s*(n-1)+.25*k
    f.box(0.,l/2,h/2-.1,w,l,h+.2,mur)
    b = max(3,round(w/(4.3*k)))
    for i in range(b):
        x = w*((i+.5)/b-.5)
        if boutique:
            devanture(f,x,3.7*k,k,rng,(None,'Toile rouge','Toile verte',None,'Toile bleue','Toile orange')[i%6])
        for j in range(1,n):
            z = rez+s*(j-1)
            if (i+j)%2:
                f.box(x,-.02,z+1.45*k,3.5*k,.05,2.6*k,bois)
            f.face([(x-1.35*k,-.055,z+.15*k),(x+1.35*k,-.055,z+.15*k),(x+1.35*k,-.055,z+2.45*k),(x-1.35*k,-.055,z+2.45*k)],vitre(rng))
            for t in (-.42,.55):
                f.box(x+t*k,-.065,z+1.3*k,.09*k,.02,2.3*k,'Acier blanc')
            f.box(x,-.72*k,z+.02*k,3.6*k,1.44*k,.18*k,'Blanc')
            f.box(x,-1.38*k,z+.62*k,3.6*k,.05*k,.94*k,'Garde-corps')
            f.box(x,-1.4*k,z+1.12*k,3.64*k,.08*k,.07*k,'Acier blanc')
            if rng.random() < .4:
                f.box(x+rng.uniform(-1.,1.)*k,-1.05*k,z+.45*k,.8*k,.36*k,.5*k,'Tuile vieille')
                f.child(name='Terrace flowers • balcons').lump(x+rng.uniform(-1.,1.)*k,-1.05*k,z+.95*k,.5*k,.32*k,.4*k,rng.choice(('Fleur 0','Fleur 1','Buis 4','Tilleul 3','Fleur 6')),rng,n=6)
            if rng.random() < .35:
                banne(f,x,-.05,z+2.72*k,3.2*k,1.3*k,.45*k,rng.choice(stores),1,.16*k)
    for t in (-1,1):
        g = f.child(t*w/2,l/2,0.,90.*t)
        for j in range(n):
            z = rez+s*(j-1) if j else .3*k
            for c in range(5):
                u = l*((c+.5)/5-.5)
                pan(g,u,-.014,z+.6*k,1.7*k,1.9*k,'Blanc creux')
                pan(g,u,-.026,z+.7*k,1.4*k,1.7*k,vitre(rng))
    f.box(0.,l/2,h+.01,w-.1,l-.1,.03,'Gravillon')
    for u,v,a,c in ((0.,.13*k,w+.1*k,.34*k),(0.,l-.13*k,w+.1*k,.34*k),(-w/2+.13*k,l/2,.34*k,l-.6*k),(w/2-.13*k,l/2,.34*k,l-.6*k)):
        f.box(u,v,h+.38*k,a,c,.86*k,'Blanc')
    return h


def sur_le_toit(f, spots, k, rng):
    for u,v,n in spots:
        for i in range(n):
            passant(f.child((u+.8*i)*k,(v+rng.uniform(-.4,.4))*k,0.,rng.uniform(0.,360.)),rng,1.75*k)


def jardins_est(rng):
    """Right of the avenue: flats over shops. Their roof has a timber deck, a kitchen garden, a greenhouse and a lawn."""
    f, w, l, k = parcelle('Immeuble des jardins',11.,46.,-130.,-106.,.15)
    h = immeuble_neuf(f,w,l,3,k,rng,'Blanc doux','Bardage',True)
    r, a, b = f.child(0.,0.,h+.026), w/k/2, l/k
    r.box(0.,.27*b*k,.06*k,(2.*a-3.)*k,.3*b*k,.12*k,'Bardage')
    pergola(r,-.52*a,.27*b,9.,5.4,k,rng)
    for u,v,toile in ((-.62*a,.27*b,'Toile rouge'),(-.38*a,.3*b,'Toile rouge'),(.12*a,.2*b,'Toile jaune'),(.3*a,.33*b,'Toile turquoise'),(.52*a,.21*b,'Toile orange'),(.78*a,.32*b,'Toile bleue')):
        tablee(r.child(u*k,v*k,.12*k),k,toile,rng,u > -.2*a)
    for i in range(6):
        for j in range(3):
            bac(r,-.8*a+4.1*i,.52*b+3.5*j,3.1,1.3,k,rng,('fleurs','salades','tuteurs')[(i+2*j)%3])
    serre(r,.76*a,.58*b,6.,4.2,k)
    r.box(-.36*a*k,.9*b*k,1.45*k,7.*k,3.8*k,2.9*k,'Blanc')
    r.box(-.36*a*k,.9*b*k,2.96*k,7.5*k,4.3*k,.16*k,'Zinc')
    pan(r,-.36*a*k-1.8*k,(.9*b-1.92)*k,0.,1.2*k,2.2*k,'Porte')
    pan(r,-.36*a*k+1.4*k,(.9*b-1.92)*k,.9*k,2.2*k,1.2*k,'Vitre 3')
    solaires(r,.22*a,.9*b,11,k)
    for u,v in ((-.9*a,.9*b),(-.76*a,.9*b),(-.06*a,.86*b),(.08*a,.86*b)):          # roof lights and ventilators
        r.box(u*k,v*k,.3*k,1.7*k,1.7*k,.6*k,'Blanc')
        r.box(u*k,v*k,.66*k,1.45*k,1.45*k,.14*k,'Serre')
    for u in (.5*a,.94*a):
        r.tube((u*k,.76*b*k,0.),(u*k,.76*b*k,1.3*k),.32*k,'Zinc',n=9)
        r.tube((u*k,.76*b*k,1.3*k),(u*k,.76*b*k,1.7*k),.5*k,'Zinc',.12*k,9)
    for u in (-.1*a,.24*a):
        banc(r.child(u*k,.44*b*k,.0),k)
    for u,v in ((-.9*a,.1*b),(-.1*a,.09*b),(.36*a,.09*b),(.9*a,.1*b),(.92*a,.44*b),(-.94*a,.45*b)):
        r.box(u*k,v*k,.35*k,1.3*k,1.3*k,.7*k,'Tuile vieille')
        arbre(r.child(u*k,v*k,.6*k),2.9*k,1.15*k,rng,rng.choice(('Tilleul','Cerisier','Buis')),5,'Crown clusters • toits',.3,False)
    for u,v,n in ((-.75*a,.09*b,1),(-.3*a,.1*b,2),(.62*a,.1*b,3),(.02*a,.34*b,2),(-.02*a,.68*b,1),(.44*a,.6*b,2),(-.86*a,.72*b,1)):
        sur_le_toit(r,((u,v,n),),k,rng)
    for x,watt in ((-.55*a,16.),(.4*a,16.)):
        r.light('Terrasse',(x*k,.24*b*k,2.3*k),watt,.12,'ffc27c')


def jardins_ouest(rng):
    """Left of the avenue: lower flats under a meadow with fruit trees, beehives and an arbour."""
    f, w, l, k = parcelle('Immeuble des ruches',-51.,-11.,-152.,-128.,.15)
    h = immeuble_neuf(f,w,l,3,k,rng,'Crépi clair','Brique claire',True)
    r, a, b = f.child(0.,0.,h+.026), w/k/2, l/k
    t = r.child(0.,0.,.24*k)
    for u0,u1,v0,v1,m in ((-.93*a,-.4*a,.07*b,.4*b,'Gazon clair'),(-.3*a,.3*a,.07*b,.3*b,'Gazon'),(.4*a,.93*a,.07*b,.4*b,'Gazon clair'),(-.93*a,-.4*a,.5*b,.95*b,'Gazon'),(.4*a,.93*a,.5*b,.95*b,'Gazon'),(-.3*a,.3*a,.72*b,.95*b,'Gazon clair')):
        r.box(.5*(u0+u1)*k,.5*(v0+v1)*k,.1*k,(u1-u0+.4)*k,(v1-v0+.4)*k,.2*k,'Bordure')
        r.box(.5*(u0+u1)*k,.5*(v0+v1)*k,.12*k,(u1-u0)*k,(v1-v0)*k,.24*k,m)
    r.box(0.,.51*b*k,.05*k,.62*a*k,.36*b*k,.1*k,'Bardage')
    pergola(r.child(0.,0.,.1*k),0.,.55*b,.44*a,.2*b,k,rng)
    for u,v,toile in ((-.1*a,.52*b,'Toile orange'),(.1*a,.56*b,'Toile orange'),(-.2*a,.39*b,'Toile bleue'),(.2*a,.4*b,'Toile orange')):
        tablee(r.child(u*k,v*k,.1*k),k,toile,rng,v < .45*b)
    for i in range(5):                                     # beehives in bright colours
        x = (-.86*a+1.8*i)*k
        r.box(x,.9*b*k,.72*k,.8*k,.7*k,.96*k,('Toile jaune','Bleu clair','Toile crème','Toile verte','Toile orange')[i])
        r.box(x,.9*b*k,1.24*k,.95*k,.85*k,.12*k,'Zinc')
    for i in range(3):
        for j in range(3):
            bac(t,-.84*a+3.8*i,.13*b+3.5*j,3.,1.3,k,rng,('tuteurs','fleurs','salades')[(i+j)%3])
    for i in range(4):
        bac(t,.48*a+(.39*a)*(i%2),.14*b+4.4*(i//2),4.4,1.4,k,rng,('fleurs','salades')[(i+i//2)%2])
    serre(t,.67*a,.83*b,6.4,4.4,k)
    solaires(r,-.17*a,.99*b,9,k)
    for u,v,kind in ((-.8*a,.6*b,'Cerisier'),(-.55*a,.58*b,'Tilleul'),(-.66*a,.76*b,'Cerisier'),(-.46*a,.84*b,'Tilleul'),(.5*a,.6*b,'Cerisier'),(.74*a,.6*b,'Tilleul'),(.9*a,.7*b,'Cerisier'),(-.24*a,.14*b,'Buis'),(.24*a,.14*b,'Buis'),(-.22*a,.86*b,'Tilleul'),(.22*a,.86*b,'Cerisier'),(-.9*a,.36*b,'Tilleul'),(.9*a,.36*b,'Buis')):
        arbre(t.child(u*k,v*k),3.3*k,1.35*k,rng,kind,6,'Crown clusters • toits',.3,False)
    for u,v,tons in ((0.,.13*b,(3,4,5)),(0.,.24*b,(1,2,3)),(-.14*a,.19*b,(7,6)),(.14*a,.19*b,(4,5)),(-.67*a,.53*b,(0,1)),(.6*a,.53*b,(6,7)),(0.,.8*b,(1,3))):
        massif(r.child(0.,0.,.2*k),u,v,4.2,1.9,k,rng,tons)
    for i,u in enumerate((-.12*a,.0,.12*a)):               # deck chairs on the lawn
        g = t.child(u*k,.88*b*k,.02*k,-12.)
        g.shape([(-.35*k,-.9*k,.3*k),(.35*k,-.9*k,.3*k),(.35*k,.2*k,.34*k),(-.35*k,.2*k,.34*k),(.35*k,.8*k,.95*k),(-.35*k,.8*k,.95*k)],[(0,1,2,3),(3,2,4,5)],('Toile turquoise','Toile jaune','Toile rouge')[i])
        for q in (-1,1):
            g.tube((q*.35*k,-.85*k,0.),(q*.35*k,-.85*k,.3*k),.03*k,'Bois',n=3)
            g.tube((q*.35*k,.2*k,0.),(q*.35*k,.2*k,.34*k),.03*k,'Bois',n=3)
    sur_le_toit(r,((-.35*a,.3*b,2),(.35*a,.22*b,1),(.34*a,.62*b,2),(-.35*a,.72*b,1),(-.02*a,.335*b,3),(.36*a,.46*b,1),(-.6*a,.45*b,2),(.64*a,.45*b,2)),k,rng)
    r.light('Tonnelle',(0.,.5*b*k,2.4*k),16.,.12,'ffc27c')


# --- The crossing, the market and the square -------------------------------------------------

def sols():
    """Roads, pavements and the ground of the square."""
    fond = plan(0.,88.)[1]
    mesh('Road bed',[tuple(xyz(x,d,-.012)) for x,d in ((-44.,-66.),(44.,-66.),(44.,fond+.4),(-44.,fond+.4))],[(0,1,2,3)],[material('Enrobé')])
    couche('Road bed','Enrobé',[carre(-104.,104.,86.,376.)],-.03,None)
    trottoirs = []
    for s in (-1,1):
        def bande(a, b, v0, v1):
            trottoirs.append(carre(*sorted((s*a,s*b)),v0,v1))
        bande(5.5,84.,-8.,103.)
        bande(5.5,84.,107.,193.)
        bande(5.5,84.,197.,275.)
        bande(92.,230.,-8.,60.)
        bande(62.,150.,-68.,-30.)
        bande(62.,130.,-109.,-76.)
        bande(62.,100.,-141.,-117.)
        bande(62.,84.,-180.,-149.)
    trottoirs += [carre(5.5,54.,-86.,-30.), carre(5.5,54.,-138.,-98.), carre(-54.,-5.5,-117.,-30.), carre(-54.,-5.5,-180.,-125.), carre(5.5,54.,-180.,-146.5)]
    couche('Hand-laid limestone paving','Trottoir',trottoirs)
    couche('Hand-laid limestone paving','Trottoir clair',[carre(-70.,70.,281.,372.)],.16)
    b = Relief()
    for v,l in ((-5.6,3.2),(-32.4,3.2)):
        zebre(b,0.,v,9.6,l)
    for s in (-1,1):
        zebre(b,s*8.6,-15.,3.4,13.,True)
    for v in (105.,195.):
        zebre(b,0.,v-3.4,9.,2.6)
    zebre(b,0.,-95.8,9.4,3.)
    zebre(b,0.,-119.6,9.4,3.)
    zebre(b,8.,-92.,3.,10.4,True)
    zebre(b,8.,-142.2,3.,7.4,True)
    for u0,u1 in ((-210.,-13.),(13.,210.)):                # a cycle lane on the near side of the cross street
        b.face([(u0,-21.9,.04),(u1,-21.9,.04),(u1,-20.3,.04),(u0,-20.3,.04)],'Piste')
    for i in range(9):
        u = -11.4+2.8*i
        b.face([(u,-21.9,.02),(u+1.4,-21.9,.02),(u+1.4,-20.3,.02),(u,-20.3,.02)],'Piste')
    for s in (-1,1):
        for v in np.arange(-170.,-36.,4.4):                # edges of the carriageway
            if not (-99. < v+2. < -85. or -124. < v+2. < -115. or -148. < v+2. < -136.):
                b.face([(s*4.1-.05,v,.05),(s*4.1+.05,v,.05),(s*4.1+.05,v+2.6,.05),(s*4.1-.05,v+2.6,.05)],'Peinture')
        for v in np.arange(-170.,-30.,6.):
            b.face([(s*58.-.07,v,.05),(s*58.+.07,v,.05),(s*58.+.07,v+3.,.05),(s*58.-.07,v+3.,.05)],'Peinture')
    for u in np.arange(-210.,210.,7.):                      # broken line in the middle of the cross street
        if abs(u) > 14.:
            b.face([(u,-15.08,.05),(u+3.4,-15.08,.05),(u+3.4,-14.92,.05),(u,-14.92,.05)],'Peinture')
    for v in (*np.arange(-160.,-40.,7.),*np.arange(4.,276.,7.)):
        if any(abs(v+1.6-t) < 3.6 for t in (-119.6,-95.8,-32.4,-5.6,101.6,191.6)):
            continue                                       # no line below a zebra crossing
        b.face([(-.08,v,.05),(.08,v,.05),(.08,v+3.2,.05),(-.08,v+3.2,.05)],'Peinture')
    b.draw('Marquages',0.,0.,0.)


def nappe(name, f, loop, z, mat):
    """Level ground over an outline of a frame."""
    mesh(name,[tuple(f.p(x,d,z)) for x,d in loop],[tuple(range(len(loop)))],[material(mat)])


def square(rng):
    """The planted square: four lawns around a round basin, flower beds, benches and a corner for children."""
    f, w, l, k = parcelle('Square',12.,52.,-84.5,-47.,.15)
    c = f.child(0.,l/2)
    a, b, r = w/k/2-.6, l/k/2-.6, 5.2
    nappe('Gravel',c,[(-a*k,-b*k),(a*k,-b*k),(a*k,b*k),(-a*k,b*k)],.012,'Stabilisé')
    for s in (-1,1):
        for t in (-1,1):
            n, g = 9, 1.6
            arc = [(s*((r+2.)*cos(e)),t*((r+2.)*sin(e))) for e in np.linspace(.24,pi/2-.24,n)]
            loop = [(s*(a-1.4),t*g),(s*(a-1.4),t*(b-1.4)),(s*g,t*(b-1.4)),*arc[::-1]]
            loop = [(x*k,y*k) for x,y in (loop if s*t > 0 else loop[::-1])]
            nappe('Continuous park',c,loop,.05,'Gazon' if s*t > 0 else 'Gazon clair')
            for p,q in zip(loop,loop[1:]+loop[:1]):
                c.face([(*p,-.01),(*q,-.01),(*q,.052),(*p,.052)],'Bordure')
    f = c
    for q,z,m in ((r,.42,'Pierre claire'),(r-.5,.5,'Crème')):
        f.tube((0.,0.,0.),(0.,0.,z*k),q*k,m,q*k,28)
    f.tube((0.,0.,.4*k),(0.,0.,.54*k),(r-.9)*k,'Bassin',(r-.9)*k,28)
    f.tube((0.,0.,.4*k),(0.,0.,1.3*k),.5*k,'Pierre claire',.34*k,10)
    f.tube((0.,0.,1.3*k),(0.,0.,1.62*k),.5*k,'Pierre claire',1.7*k,16)
    f.tube((0.,0.,1.6*k),(0.,0.,1.68*k),1.5*k,'Bassin',1.5*k,16)
    f.tube((0.,0.,1.62*k),(0.,0.,2.7*k),.34*k,'Jet',.1*k,8)
    for i in range(10):
        e = 2.*pi*i/10
        f.tube((1.6*k*cos(e),1.6*k*sin(e),1.6*k),(2.*k*cos(e),2.*k*sin(e),.56*k),.07*k,'Jet',.13*k,4)
    for e,tons in ((45.,(0,1)),(135.,(4,3)),(225.,(6,1)),(315.,(4,5))):              # beds along the inner edge of the lawns
        for t in (-26.,0.,26.):
            g = radians(e+t)
            massif(f.child(0.,0.,.05),(r+3.4)*cos(g),(r+3.4)*sin(g),2.3,1.7,k,rng,tons)
    for e in (20.,70.,110.,160.,200.,250.,290.,340.):
        g = radians(e)
        banc(f.child((r+1.35)*k*cos(g),(r+1.35)*k*sin(g),.014,e-90.),k)
    for s in (-1,1):
        haie(f,(s*(a-.5)*k,-(b-.5)*k),(s*(a-.5)*k,(b-.5)*k),.8*k,.8*k,rng)
        for p,q in ((-a+.8,-2.6),(2.6,a-.8)):
            haie(f,(p*k,s*(b-.5)*k),(q*k,s*(b-.5)*k),.7*k,.8*k,rng)
    for u,v,h,kind in ((-.76*a,-.72*b,7.4,'Platane'),(.74*a,-.74*b,7.6,'Platane'),(.82*a,.5*b,7.8,'Platane'),(.6*a,.84*b,6.,'Tilleul'),(-.8*a,.5*b,4.6,'Cerisier'),(-.5*a,-.5*b,4.4,'Cerisier'),(.44*a,-.42*b,4.6,'Cerisier'),(.86*a,.06*b+2.,6.6,'Tilleul')):
        arbre(f.child(u*k,v*k,.04),h*k,.36*h*k,rng,kind,10,'Crown clusters • square',.34)
    for u,v,m in ((-.36*a,-.84*b,1),(.3*a,-.84*b,6),(.9*a,-.3*b,3),(-.9*a,-.16*b,0),(-.9*a,.86*b,2)):
        buisson(f.child(u*k,v*k,.05),1.*k,rng,'Buis',m)
    g = f.child(-.5*a*k,.56*b*k,.054)                        # slide and climbing frame
    g.box(0.,0.,.02*k,8.6*k,6.6*k,.06*k,'Sol souple')
    for u in (-.55,.55):
        for v in (-.5,.5):
            g.tube((u*k-1.4*k,v*k,0.),(u*k-1.4*k,v*k,2.5*k),.06*k,'Bleu',n=5)
    g.box(-1.4*k,0.,1.35*k,1.25*k,1.15*k,.1*k,'Jaune')
    g.face([(-2.15*k,-.65*k,2.5*k),(-.65*k,-.65*k,2.5*k),(-1.4*k,0.,3.2*k)],'Rouge')
    g.face([(-.65*k,-.65*k,2.5*k),(-.65*k,.65*k,2.5*k),(-1.4*k,0.,3.2*k)],'Rouge')
    g.shape([(-.8*k,-.35*k,1.38*k),(-.8*k,.35*k,1.38*k),(1.5*k,.35*k,.25*k),(1.5*k,-.35*k,.25*k)],[(0,3,2,1)],'Jaune')
    for v in (-.35,.35):
        g.tube((-.8*k,v*k,1.5*k),(1.5*k,v*k,.37*k),.06*k,'Orange',n=4)
    for u in (1.7,3.6):
        for v in (-1.1,1.1):
            g.tube((u*k,1.6*k,2.2*k),(u*k,(1.6+v)*k,0.),.05*k,'Rouge',n=4)
    g.tube((1.7*k,1.6*k,2.2*k),(3.6*k,1.6*k,2.2*k),.05*k,'Rouge',n=4)
    for u in (2.25,3.05):
        g.box(u*k,1.6*k,.55*k,.42*k,.2*k,.05*k,'Noir')
        for t in (-.18,.18):
            g.tube(((u+t)*k,1.6*k,.55*k),((u+t)*k,1.6*k,2.2*k),.014*k,'Acier',n=3)
    for u,v,n in ((-.2*a,-.1*b,2),(.06*a,-.62*b,2),(.02*a,.72*b,3),(.62*a,.0,2),(-.62*a,-.02*b,1),(-.3*a,.62*b,2),(-.66*a,.42*b,1),(.5*a,.44*b,2),(.36*a,-.66*b,1),(.14*a,.36*b,1)):
        for i in range(n):
            passant(f.child((u+.8*i)*k,(v+rng.uniform(-.3,.3))*k,.05,rng.uniform(0.,360.)),rng,(1.76 if i < 2 else 1.2)*k)


def marche(rng):
    """Two rows of stalls on the pavement between the square and the crossing."""
    for j,v in enumerate((-44.4,-37.2)):
        for i in range(9):
            u = 13.6+4.4*i+(1.4 if j else 0.)
            if (i+3*j)%7 == 5 or u > 51.:
                continue
            f, k = pose('Marché',u,v,0.,.16)
            etal(f,k,('Toile rouge','Toile verte','Toile orange','Toile bleue','Toile jaune')[(i+2*j)%5],rng)
            if rng.random() < .85:
                passant(f.child(rng.uniform(-1.,1.)*k,1.5*k,0.,rng.uniform(150.,210.)),rng,1.74*k)
            for t in range(rng.choice((1,1,2,3))):
                passant(f.child(rng.uniform(-1.6,1.6)*k,-rng.uniform(1.9,2.7)*k,0.,rng.uniform(-40.,40.)),rng,1.74*k)


def cafe(rng):
    """The café on the left: a glazed pavilion, and tables under the plane trees."""
    f, w, l, k = parcelle('Café',-47.,-31.,-55.,-44.,.15)
    f.box(0.,l/2,1.8*k,w,l,3.6*k,'Blanc creux')
    n = 7
    for i in range(n):
        u = w*((i+.5)/n-.5)
        pan(f,u,-.012,.25*k,.88*w/n,2.9*k,vitrines[i%4])
        f.box(w*(i/n-.5),-.03,1.8*k,.18*k,.08,3.6*k,'Blanc')
    f.box(w/2,-.03,1.8*k,.18*k,.08,3.6*k,'Blanc')
    g = f.child(w/2,l/2,0.,90.)
    for i in range(4):
        pan(g,l*((i+.5)/4-.5),-.012,.25*k,.22*l,2.9*k,vitrines[(i+1)%4])
    f.box(0.,l/2,3.72*k,w+1.6*k,l+1.6*k,.34*k,'Blanc')
    f.box(0.,l/2,3.92*k,w+.6*k,l+.6*k,.1*k,'Gazon clair')
    banne(f,0.,-.8*k,3.6*k,w+.8*k,2.4*k,.8*k,'Toile verte',15,.3*k)
    f.box(.3*w,.7*l,4.5*k,1.8*k,1.4*k,1.2*k,'Zinc')
    for i,(u,v) in enumerate(((-28.,-55.),(-23.4,-53.),(-19.,-55.6),(-14.6,-53.2),(-27.2,-48.6),(-22.4,-47.),(-17.8,-49.),(-13.2,-46.8),(-28.6,-42.),(-23.,-41.),(-18.2,-42.8),(-13.8,-40.2),(-43.,-60.4),(-37.6,-60.8),(-33.,-60.2))):
        g, k = pose('Terrasse',u,v,rng.uniform(0.,90.),.16)
        tablee(g,k,('Toile verte','Toile orange')[i%2],rng,i%5 != 3)


def cour(rng):
    """The yard of the workshop: a gravelled forecourt under plane trees, tables of the canteen, flower beds and a van."""
    x, d, turn = soierie_at
    f, k = Frame('Cour',x,d,.0275,turn), .235
    nappe('Gravel',f,[(-3.4,-7.6),(3.5,-7.6),(3.5,-4.42),(-3.4,-4.42)],.008,'Stabilisé')
    nappe('Continuous park',f,[(-4.2,-6.4),(-3.55,-6.4),(-3.55,3.4),(-5.9,3.4)],.02,'Gazon')
    nappe('Continuous park',f,[(3.5,-3.7),(4.1,-3.7),(4.1,.9),(3.5,.9)],.02,'Gazon clair')
    for u,v,toile in ((-2.9,-6.7,'Toile jaune'),(-1.6,-7.,'Toile rouge'),(-2.3,-5.5,'Toile rouge'),(1.4,-7.,'Toile jaune'),(2.6,-6.6,'Toile rouge'),(1.9,-5.6,'Toile jaune')):
        tablee(f.child(u,v,.01),k,toile,rng,rng.random() < .8)
    for u,v,w,l,tons in ((3.8,-3.1,.5,1.,(0,1)),(3.8,-1.7,.5,1.,(4,5)),(3.8,-.3,.5,1.,(6,7)),(-4.,-4.6,.6,1.2,(1,3)),(-4.3,-2.6,.7,1.2,(4,0)),(-4.6,-.2,.7,1.2,(7,2)),(-5.1,2.4,.8,1.2,(5,4))):
        massif(f.child(0.,0.,.02),u/k,v/k,w/k,l/k,k,rng,tons)
    for u,v,h,kind in ((-3.95,-5.7,6.4,'Tilleul'),(-4.1,-3.6,6.8,'Platane'),(-4.5,-1.4,6.4,'Tilleul'),(-4.9,1.1,6.6,'Platane'),(-.4,-7.2,6.,'Platane')):
        arbre(f.child(u,v),h*k,.36*h*k,rng,kind,9,'Crown clusters • cour',.34)
    voiture(f.child(.2,-5.2,.008,8.),4.7*k,'Bleu clair',True)
    for u,v,n in ((-.7,-5.,2),(1.1,-4.9,1),(2.9,-4.9,2),(3.9,-4.6,2),(4.5,-2.4,1),(-3.1,-4.9,1)):
        for i in range(n):
            passant(f.child(u+.22*i,v+rng.uniform(-.08,.08),.008,rng.uniform(0.,360.)),rng,1.75*k)
    for i in range(6):
        velo(f.child(3.2,-7.2+.24*i,.008,4.),k,rng,False)


def terrasses(rng):
    """Café tables along the shops of the near blocks and at the feet of the towers."""
    for i,(u,v) in enumerate(((9.9,-127.),(9.9,-122.6),(9.9,-118.),(9.9,-113.4),(15.,-132.6),(19.4,-133.2),(28.,-132.8),(32.4,-133.2),(-9.6,-146.),(-9.6,-140.),(-9.6,-134.),
                              (-16.,-4.6),(-20.4,-5.2),(-25.,-4.6),(-29.6,-5.2),(16.6,-4.8),(21.,-5.3),(26.,-4.7),(30.4,-5.3))):
        f, k = pose('Terrasse',u,v,rng.uniform(0.,90.),.16)
        tablee(f,k,('Toile rouge','Toile crème','Toile bleue','Toile jaune')[(i//3)%4],rng,v < -20.)


def metro():
    """A stair down to the metro, with a plain lit cube as its sign."""
    f, k = pose('Métro',22.,-26.4,0.,.15)
    f.box(0.,0.,.01*k,6.4*k,2.4*k,.02*k,'Noir')
    for i in range(6):
        f.box((-2.6+.9*i)*k,0.,.03*k,.42*k,2.*k,.03*k,('Dalles','Gris','Gris foncé')[min(2,i//2)])
    for s in (-1,1):
        f.box(0.,s*1.26*k,.55*k,6.6*k,.12*k,1.1*k,'Garde-corps')
        f.box(0.,s*1.26*k,1.13*k,6.7*k,.16*k,.08*k,'Acier')
    f.box(3.3*k,0.,.55*k,.12*k,2.5*k,1.1*k,'Garde-corps')
    f.tube((-3.6*k,-1.3*k,0.),(-3.6*k,-1.3*k,3.6*k),.08*k,'Acier',n=6)
    f.box(-3.6*k,-1.3*k,3.95*k,.75*k,.75*k,.75*k,'Cadran')


def circulation(rng):
    """Cars, a bus and bicycles. They keep to the right: away from the viewer on the right of the avenue."""
    def auto(u, v, turn, haute=None):
        f, k = pose('Voitures',u,v,turn,.05)
        voiture(f,rng.uniform(4.,4.5)*k,rng.choice(laques),rng.random() < .22 if haute is None else haute)
    for u in (-104.,-88.,-63.,-39.,-17.5,14.4,42.,58.,83.,101.):
        auto(u,-18.6,0.)
    for u in (-96.,-72.,-50.,-29.,19.,31.,54.,77.,95.,112.):
        auto(u,-11.4,180.)
    f, k = pose('Autobus',-70.,-18.4,0.,.05)
    autobus(f,11.4*k)
    f, k = pose('Autobus',40.,-11.4,180.,.05)
    autobus(f,11.4*k)
    for v in (-150.,-109.,-88.,-52.,16.,47.,78.,125.,160.,214.,246.):
        auto(2.4,v+rng.uniform(-3.,3.),90.)
    for v in (-138.,-104.,-73.,-41.,9.,33.,62.,96.,142.,181.,229.,262.):
        auto(-2.4,v+rng.uniform(-3.,3.),270.)
    for u,v,turn in ((4.5,-129.,90.),(4.6,-66.,90.),(-4.5,-84.,270.),(-4.6,-56.,270.),(4.4,24.,90.),(-4.4,-120.,270.),(-24.,-21.5,0.),(30.,-21.4,0.),(-46.,-21.4,0.),(4.4,56.,90.),(-4.4,20.,270.),(12.,-8.9,180.),(66.,-21.4,0.)):
        f, k = pose('Vélos',u,v,turn,.05)
        velo(f,k,rng)
    for u,v,n,turn in ((10.6,-99.8,6,90.),(-10.8,-64.,5,0.),(-26.,-117.6+3.4,6,90.),(33.,-32.4,6,90.)):              # parked in a row
        for i in range(n):
            f, k = pose('Vélos',u+(.75*i if turn == 90. else 0.),v+(.75*i if turn == 0. else 0.),turn,.16)
            velo(f,k,rng,False)
    for s in (-1,1):                                       # parked and driving along the side streets
        for v in (-133.,-127.,-111.,-105.,-81.,-75.,-69.,-60.,-54.,-48.,-42.):
            if rng.random() < .8:
                auto(s*55.4,v,90.)
        for v in (-128.,-93.,-58.):
            auto(s*60.2,v+rng.uniform(-4.,4.),90. if s > 0 else 270.)
        for v in (12.,18.,30.,36.,49.,61.,73.):
            if rng.random() < .75:
                auto(s*85.4,v,90.)
    for u in (16.,22.,28.,40.,46.):
        auto(u,-139.4,180.)
    for u,v,turn in ((31.,-144.4,0.),(-22.,-121.,0.),(24.,-91.,180.),(41.,-89.6,180.)):
        auto(u,v,turn)


def eclairage():
    """Lamp posts. Every other one near the viewer is a real light."""
    for i,v in enumerate((-146.,-128.,-110.,-88.,-70.,-52.,-35.)):
        for s in (-1,1):
            f, k = pose('Lampadaires',s*6.3,v,0.,.15)
            lampadaire(f,k,46. if (i+(s > 0))%2 else 0.)
    for i in range(13):
        for s in (-1,1):
            v = 8.+20.6*i
            f, k = pose('Lampadaires',s*6.3,v,0.,.15)
            lampadaire(f,k,34.*(k/metre)**1.4 if (i+(s > 0))%2 and i < 9 else 0.)
    for i,u in enumerate((14.,30.,46.,64.,82.,104.)):
        for s in (-1,1):
            f, k = pose('Lampadaires',s*u,-6.8,0.,.15)
            lampadaire(f,k,40. if (i+(s > 0))%2 else 0.)
            f, k = pose('Lampadaires',s*(u+6.),-27.4,0.,.15)
            lampadaire(f,k,40. if (i+(s < 0))%2 and i < 5 else 0.)
    for u,v,watt in ((14.,-49.,0.),(50.,-49.,30.),(50.,-82.,30.),(14.,-82.,30.),(-13.,-58.,24.),(-30.,-39.,24.),(-13.,-112.,30.),(-40.,-112.,30.),(60.,-100.,40.),(-60.,-100.,40.),(60.,-60.,40.),(-60.,-60.,40.),(-60.,-140.,40.),(60.,-140.,40.)):
        f, k = pose('Lampadaires',u,v,0.,.15)
        lampadaire(f,k,watt,4.4,())
    for u,v,turn in ((-8.2,-7.2,0.),(8.2,-7.2,0.),(-8.2,-30.8,180.),(8.2,-30.8,180.)):
        f, k = pose('Feux',u,v,turn,.15)
        feu(f,k)


def plantations(rng):
    """Plane trees along the avenue, the cross street and the side streets."""
    def planter(u, v, h, r, count, plein, family='Platane', name='Crown clusters • avenue'):
        f, k = pose('Troncs',u,v,rng.uniform(0.,360.),.12)
        h *= rng.uniform(.92,1.08)
        f.box(0.,0.,.03*k,1.5*k,1.5*k,.06*k,'Terre')
        arbre(f,h*k,r*k,rng,family,count,name,.36,plein)
    for v in (-157.,-146.,-134.,-122.,-104.5,-92.5,-81.,-69.5,-58.,-46.5):
        for s in (-1,1):
            planter(s*8.4,v,8.2,2.9,11,True)
    for v in np.arange(6.,276.,11.3):
        if not (99. < v < 110. or 190. < v < 200.):
            for s in (-1,1):
                near = v < 60.
                planter(s*8.2,v,7.4,2.5,9 if near else 7 if v < 140. else 5,near,name='Crown clusters • avenue %s'%('sud' if near else 'loin'))
    for u in (38.,50.,62.,74.,96.,108.,120.,134.):
        for s in (-1,1):
            planter(s*u,-5.4,6.4,2.2,8,u < 80.,'Tilleul','Crown clusters • cours')
    for u in (62.,74.,86.,98.,110.,122.):
        for s in (-1,1):
            planter(s*u,-28.,7.,2.5,7,False,'Tilleul','Crown clusters • cours')
    for u,v,h in ((-30.6,-57.6,7.6),(-24.6,-51.,7.2),(-11.8,-59.4,7.),(-33.6,-37.4,6.8),(-49.4,-41.,7.6),(-50.,-58.,7.8),(-50.4,-70.,7.4),(-50.,-104.,7.),(-44.,-112.,6.6),(-20.,-113.,6.4),(-51.,-86.,7.2)):
        planter(u,v,h,.36*h,10,True,'Platane','Crown clusters • café')
    for s in (-1,1):
        for u,v in ((64.4,-134.),(64.4,-122.),(64.4,-104.),(64.4,-93.),(64.4,-82.),(64.4,-62.),(64.4,-50.),(76.,-76.),(90.,-76.),(80.,-70.),(94.,-34.),(70.,-114.),(80.,-40.)):
            planter(s*u,v,7.,2.5,7,False,'Tilleul','Crown clusters • rues')
        for v in (14.,28.,42.,56.,70.,84.):
            planter(s*80.6,v,7.,2.5,6,False,'Tilleul','Crown clusters • cours')
        for u in (14.,23.,32.,41.,50.):                    # along the lower edge of the picture
            if s > 0:
                planter(u,-150.4,7.8,2.9,11,True,'Platane','Crown clusters • premier plan')
        for v in (-134.,-124.,-114.,-103.):
            if s > 0:
                planter(51.6,v,7.,2.6,8,True,'Tilleul','Crown clusters • rues')
        planter(s*68.,-152.,8.,3.,11,True,'Platane','Crown clusters • premier plan')
    for u,v in ((-26.,292.),(-20.,304.),(-26.,318.),(-15.,334.),(6.,334.),(-21.,284.)):
        planter(u,v,7.,2.6,5,False,'Tilleul','Crown clusters • mairie')
    for s in (-1,1):                                       # tubs with flowers at the feet of the towers
        for u in (12.6,16.4,20.2,24.,27.8,31.6):
            f, k = pose('Bacs',s*u,-6.9,0.,.15)
            f.box(0.,0.,.3*k,1.9*k,.8*k,.6*k,'Blanc creux')
            massif(f.child(0.,0.,.5*k),0.,0.,1.7,.7,k,rng,(0,1,4) if s < 0 else (4,3,7))


def promeneurs(rng):
    """People on the pavements, the crossings and around the shops."""
    spots = [(-1.6,-5.6,2),(2.8,-5.2,1),(.8,-32.6,3),(-3.,-32.,1),(-8.6,-13.,1),(-8.8,-17.6,2),(8.7,-11.,2),(8.6,-19.,1),(-1.4,-95.6,2),(2.4,-119.4,2)]
    for v in (-151.,-141.,-133.,-126.,-113.,-103.,-94.,-86.,-76.,-66.,-56.,-49.,-38.):
        for s in (-1,1):
            spots.append((s*rng.uniform(6.8,10.4),v+rng.uniform(-3.,3.),rng.choice((1,1,2,2,3))))
    for v in np.arange(-3.,270.,9.):
        for s in (-1,1):
            spots.append((s*rng.uniform(7.,11.),v+rng.uniform(-3.,3.),rng.choice((1,2,2))))
    for u in (12.,17.,22.6,28.,34.,41.,47.,55.,63.,71.,79.):
        for s in (-1,1):
            spots.append((s*u+rng.uniform(-1.5,1.5),rng.uniform(-6.4,-2.6),rng.choice((1,2,2,3))))
    spots += [(-14.,-28.,2),(-20.,-29.,1),(-27.,-27.4,2),(-37.,-29.,2),(-46.,-27.,1),(14.,-29.,2),(27.4,-29.4,2),(36.,-28.,1),(45.,-29.4,3),(16.,-41.,2),(24.4,-40.6,2),(33.,-41.,3),(41.,-40.4,2),(48.,-41.4,1),
              (-16.,-108.,2),(-26.,-112.4,2),(-34.,-109.,1),(-44.,-106.,2),(20.,-102.,2),(31.,-101.,1),(41.,-102.6,2),(-11.,313.,2),(5.,306.,2),(-4.,298.,3),(7.,322.,2),(-14.,325.,2),(0.,330.,2),(15.,-133.6,2),(24.,-134.4,1),(35.,-133.8,2),(44.,-134.6,1)]
    gens(spots,rng)


def projecteurs():
    """Soft light on the steps of the towers and on the belfry."""
    def viser(name, a, b, watts, size=.3, tint='ffd2a0'):
        lamp(name,xyz(*plan(*a)[:3]),watts,size,tint,xyz(*plan(*b)[:3]))
    for s in (-1,1):
        viser('Projecteur • tour',(s*18.,-13.,5.),(s*22.,1.,26.),150.)
        viser('Projecteur • tour',(s*29.,-13.,5.),(s*24.5,1.,42.),190.)
        viser('Projecteur • couronne',(s*20.4,.4,51.5),(s*23.2,4.,58.),14.,.15)
    viser('Projecteur • hôtel de ville',(-16.,334.,1.),(-8.,350.,12.),18.)
    viser('Projecteur • beffroi',(-1.,342.,20.),(-6.,357.,50.),16.,.2)


# --- The city, Lyon and the mountains ---------------------------------------------------------

def tournee(b, x, y, profile, mat, n=16):
    """A turned shape from (height, radius) pairs."""
    lathe(b,x,y,profile,mat,n)


def crayon():
    """The round tower at Part-Dieu under its pyramid, one unit high."""
    b = city_parts()
    skin = bd.facade('c98f73',.052,.034,pane=(.62,.62),frame='c98f73',glass=('4a4048','a88a80'),lit=.3)
    n, r = 28, .128
    ring = [(r*cos(2.*pi*i/n),r*sin(2.*pi*i/n)) for i in range(n)]
    for p,q in zip(ring,ring[1:]+ring[:1]):
        b.face([(*p,0.),(*q,0.),(*q,.84),(*p,.84)],skin)
    tournee(b,0.,0.,[(.84,.13),(.865,.13)],'a8745c',n)
    lathe(b,0.,0.,[(.865,.15),(1.,.004)],'8f5f4e',4,pi/4+.3)
    return b


def lame():
    """A slim glass tower beside it. Its top is cut at a slant."""
    b = city_parts()
    skin = bd.facade('8fb0c0',.05,.034,pane=(.8,.66),frame='b9ccd4',glass=('4f7488','a9c8d6'),lit=.3)
    a, c, h, g = .1, .075, .84, .16
    base = (-a,-c), (a,-c), (a,c), (-a,c)
    top = h, h+g, h+g, h
    for i in range(4):
        j = (i+1)%4
        b.face([(*base[i],0.),(*base[j],0.),(*base[j],top[j]),(*base[i],top[i])],skin)
    b.face([(*p,z) for p,z in zip(base,top)],'dfe9ec')
    return b


def basilique():
    """Fourvière: a white church like a castle, with four octagonal towers. One unit high."""
    b, m = city_parts(), 'efe9dc'
    b.block(0.,0.,.3,.62,1.3,.6,m)
    b.face([(-.33,-.66,.6),(.33,-.66,.6),(0.,-.66,.8)],m)
    for s in (-1,1):
        b.face([(s*.35,-.68,.58),(s*.35,.68,.58),(0.,.68,.8),(0.,-.68,.8)][::s],'9aa6ae')
        for y in (-.6,.6):
            lathe(b,s*.4,y,[(0.,.15),(.78,.13),(.8,.165),(.9,.165),(.92,.12),(1.,.02)],m,8,pi/8)
    for i in range(3):
        b.face([(.17*(i-1)-.05,-.668,.12),(.17*(i-1)+.05,-.668,.12),(.17*(i-1)+.05,-.668,.44),(.17*(i-1)-.05,-.668,.44)],'5c5a63')
    return b


def ville():
    """The rest of Villeurbanne and Lyon, with its two landmarks at Part-Dieu."""
    t = town
    def stand(parts, u, d, size, name, turn=0., flood=.3, haze=None):
        """A landmark that is size frame metres high and appears at u."""
        k = 1./lens.scale(d,t.base(d))
        t.put(parts,u*k,d,turn,name=name,scale=size*k,flood=flood,haze=haze,clear=.1)
    stand(crayon(),6.1,78.,2.3,'Tour Part-Dieu',0.,.4,.5)
    stand(lame(),7.,80.,2.7,'Tour Incity',.25,.0,.52)
    for u,d,h,w,style,tone in ((5.2,76.,1.,.42,'slab','ded8cc'),(7.9,78.,1.25,.36,'glass','8b9dab'),(8.6,74.,.95,.44,'ribbon','e0d9cb'),(5.6,82.,1.3,.32,'fins','cfcac2'),(-9.4,58.,1.2,.46,'slab','e2d8c6'),(-12.6,64.,1.1,.5,'ribbon','d9d3c8'),(-16.,60.,1.3,.44,'slab','dcd0bd'),(14.6,62.,1.2,.5,'slab','e4dccb'),(17.4,70.,1.,.46,'ribbon','d6d0c4')):
        k = 1./lens.scale(d,t.base(d))
        t.put(bd.skyscraper(h*k,w*k,style=style,crown='flat',tone=tone,pitch=.13,storey=.15,podium=False),u*k,d,.3,name='Tours d’habitation',clear=.1)
    for x,d,h in ((13.4,24.,3.),(-15.6,30.,2.7),(-20.,46.,2.4)):
        t.put(bd.chimney(h,r=.045*h,tone='a9583e',bands=None,lights=False),x,d,name='Cheminées d’usine',clear=.25)
    t.put(bd.church(2.6,wall='cream',head='spire'),12.6,34.,.6,name='Église',flood=.4,clear=.2)
    t.put(bd.church(2.3,wall='stone',head='tent'),-14.6,40.,.4,name='Église de Cusset',flood=.4,clear=.2)
    def dehors(x, d):
        if d > 31.:
            return True
        u, v = releve(x,d)
        return abs(u) > 100. or v > 380.
    def quartier(x, d):
        n = float(bd._noise(np.array([.16*x]),np.array([.17*d]),47)[0])
        if d > 64.:                                        # the last streets thin out into gardens
            return 'copse' if n > .36 else 'villas' if n > -.3 else 'park'
        return 'industry' if n > .42 else 'estate' if n > .3 and d < 52. else 'park' if t.rng.random() < .07 else 'villas' if n < -.42 else 'quarter'
    t.fill(quartier,walls=('f0e2c6','e9d1a6','dcb58a','f1ebdf','d0a184','d9cbb0','c9c2b4'),roofs=('b9674a','c57a55','a9583e','c98a64','b0694c'),roof=('hip','gable','hip','flat'),rise=.2,floors=(3,4,4,5),slabs=(5,6,8),
           trees=('4d6638','688045','3c5736','7f8f4d'),paving='a39a90',lit=.32,lamps=4,leafy=1.,cypress=.1,apron=.5,fit=True,where=dehors)
    t.stats()


def horizon():
    """The plain with its poplars, Fourvière, Mont Pilat and, far on the left, the Vercors."""
    pied = .4206
    bd.mountains('Vercors',[(-31.,1.2),(-26.,1.5),(-22.4,1.95),(-19.6,1.8),(-17.,2.05),(-14.6,1.7),(-12.6,1.8),(-10.6,1.25),(-8.6,.7),(-6.5,.1),(-4.6,-.6),(31.,-.9)],236.,pied,haze=.66,sky=.2,rugged=.55,rock=('ddd3cb','a9a0a4'),cover=('8a9088','a3a596'),treeline=.3,seed=5,detail=.7)
    bd.hills('Monts du Lyonnais',[(-31.,-.9),(4.,-.9),(6.,.3),(9.,.85),(12.,1.05),(16.,.9),(20.,1.15),(25.,.9),(31.,1.)],214.,pied,haze=.6,sky=.16,seed=4,detail=.6)
    bd.hills('Mont Pilat',[(-31.,-.9),(-14.,-.4),(-11.4,.3),(-9.,.95),(-7.,1.45),(-5.,1.85),(-3.,2.25),(-1.2,2.5),(.6,2.62),(2.2,2.5),(4.,2.1),(6.,1.6),(8.4,1.1),(11.,.6),(13.4,.1),(16.,-.6),(31.,-.9)],192.,pied,haze=.42,woods=('3b5350','5f7468'),seed=9,detail=.8)
    plaine = bd.plain('Plaine de l’Est',31,near=89.,far=136.,level=town.base(88.)-.1,top=.4115,turn=.3,shrink=.5,cell=(13.,6.),haze=(.4,.6),woods=.1,villages=.07,cypress=.45,leafy=1.3)
    for u,d,h in ((-9.65,122.,1.5),(-10.5,126.,1.2),(-19.6,118.,1.3),(14.2,124.,1.2)):
        k = 1./lens.scale(d,-6.)
        bd.put(bd.chimney(h*k,r=.03*h*k,tone='c9bdb0',bands='b8604a',lights=False,steam=.6 if u == -9.65 else 0.),'Cheminées lointaines',u*k,d,plaine.ground(u*k,d)-.06,haze=.5,paint=True)
    colline = bd.hills('Fourvière',[(-31.,-.9),(5.4,-.9),(6.6,.2),(7.6,.95),(8.6,1.5),(9.6,1.75),(10.8,1.68),(12.4,1.5),(14.4,1.55),(17.,1.1),(20.,.5),(23.,-.5),(31.,-.9)],128.,pied-.001,haze=.3,canopy=.09,seed=12,detail=.85,lights=(110,6.8,19.))
    def dalt(parts, range_, u, d, size, name, haze, flood=0., turn=0., sink=.06):
        k = 1./lens.scale(d,-6.)
        x, e, z = range_.crest(u)
        bd.put(parts,name,x,e-.5,z-sink,turn,haze=haze,flood=flood,paint=True,scale=size*k)
    dalt(basilique(),colline,9.4,128.,.8,'Basilique de Fourvière',.1,.6,-.5)
    dalt(bd.tv_tower(1.,lattice=True,pods=0,tone='8d8f98',mast='a9a5a8'),colline,10.5,128.,1.35,'Tour métallique',.12)
    return plaine


# ---------------------------------------------------------------------------------------------

rng = Random(1934)
group('09  •  Pilat et Fourvière')
horizon()
group('10  •  Les deux tours')
tour('Tour ouest',1,Random(19))
tour('Tour est',-1,Random(34))
group('11  •  Les six groupes')
for cote,side in ((-1,'est'),(1,'ouest')):
    groupe(f'Groupe 1 {side}',cote,6.,98.,(10,8,10,9) if cote > 0 else (9,10,8,10),Random(40+cote),True)
    groupe(f'Groupe 2 {side}',cote,110.,188.,(9,10,8,10) if cote > 0 else (10,8,10,9),Random(50+cote))
    groupe(f'Groupe 3 {side}',cote,200.,270.,(10,8,10),Random(60+cote))
group('12  •  Hôtel de ville')
mairie()
theatre()
fontaine()
group('13  •  Rues et places')
sols()
square(Random(5))
marche(Random(6))
cafe(Random(7))
cour(Random(17))
terrasses(Random(18))
metro()
group('14  •  Soierie et immeubles')
soierie(Random(8))
jardins_est(Random(9))
jardins_ouest(Random(10))
for s,side in ((-1,'est'),(1,'ouest')):
    r = Random(70+s)
    rangee(f'cours {side}',*sorted((s*92.,s*200.)),2.,15.,(5,6,5,4,6),r,.5,True)
    rangee(f'arrière {side}',*sorted((s*92.,s*214.)),34.,14.,(5,4,6,5),r,.5)
    rangee(f'fond {side}',*sorted((s*92.,s*214.)),62.,14.,(4,6,5,5),r,.5)
    rangee(f'sud {side}',*sorted((s*66.,s*134.)),-60.,13.,(3,4,3,2),r)
    rangee(f'jardins {side}',*sorted((s*66.,s*112.)),-104.,13.,(3,2,4),r)
    rangee(f'bas {side}',*sorted((s*66.,s*96.)),-139.,13.,(2,3),r)
group('15  •  Arbres, passants et trafic')
plantations(Random(11))
circulation(Random(12))
eclairage()
promeneurs(Random(13))
projecteurs()
group('16  •  Villeurbanne et Lyon')
ville()
finish()

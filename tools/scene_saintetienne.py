"""Saint-Étienne. The Couriot colliery and its two spoil heaps from above the Crêt de Roc, looking west-south-west (245 degrees).

In front the Place Jean Jaurès runs away from the viewer to the cathedral of Saint-Charles. Its choir points due west, so its front looks at
the square and at us. The town hall stands on the south side of the square, on the left, the prefecture on the north side, and the trams of
the long main street cross between them. Behind the weavers' houses of Beaubrun follow the railway with the small Clapier station, the park
of the mining museum, the pit yard on its terrace with the headframe of 1914 (35 m), and the two heaps of more than 100 m.

The great steps of the town hall lead south, away from the picture. Only their flank with one of the two statues shows, at the left edge.
Closer together than they stand: the heaps, which are three times as high as the headframe, Firminy at the end of the Ondaine valley on the
left, the castle of Roche-la-Molière and the crest of the Forez with Pierre-sur-Haute on the right (it belongs about 25 degrees farther out).
"""
from math import acos, atan2, cos, hypot, pi, radians, sin, sqrt, tan
from random import Random

from hillside import TreeSpan, aim_camera, color, focus, foliage

pitch, but = 12.6, 3.4
penche = radians(pitch)
aim_camera(xyz(0.,-focus*cos(penche),but+focus*sin(penche)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,but))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, rings, strollers, tricolour

de, lens = Random(1948), bd.Lens()
carreaux = ('cool','smoke','cool','cool','curtain','smoke','cool','honey','cool','amber','cool')

# --- Materials -------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Crépi ocre','e8c088','c99c5e'), ('Crépi sable','f2dfbb','d5bc90'), ('Crépi rose','e6b49c','c68c73'), ('Crépi gris','dcd6c9','b8b1a2'),
        ('Crépi blanc','f7f0e1','dfd3bc'), ('Crépi bleu','bccbd3','95aab6'), ('Crépi vert','c6ceaf','a2ae88'), ('Crépi brique','cb866a','a9624b'),
        ('Crépi jaune','f2d596','d5ae66'), ('Crépi vieux','cbbca1','a69375'),
        ('Asphalte','7b7874','62605e'), ('Pavé','bfb19d','998b77'), ('Gravier','d8c8aa','b6a485'), ('Pelouse','84a24f','607f3b'), ('Prairie','9aac5e','758c41'),
        ('Terre','7d6a52','594a38'), ('Haie','4a6d37','355329'), ('Ballast','90887f','6b645c'), ('Cour','bbae99','988a74')):
    surface(name,tone,.82,texture=(shade,(2.3,2.5,1.7),.013))
for name,tone,shade in (('Grès','cdb890','a48f69'), ('Granit','d0ccc2','aaa59a'), ('Pierre claire','ede4d1','cfc3aa'), ('Mur houiller','a08d72','76664f')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.016)),True)
for name,tone,shade in (('Brique','ad5a41','813e2c'), ('Brique claire','c47e5c','9a583e')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.4,2.6,3.),.012)))
for name,tone,shade in (('Ardoise','5b6675','424b59'), ('Ardoise claire','707c8b','525d6b')):
    city_bond(surface(name,tone,.52,texture=(shade,(2.1,2.3,3.4),.012)),course=.075)
for name,tone,shade in (('Tuile','b9623f','87452d'), ('Tuile vieille','97634d','6a4335'), ('Tuile brune','7d5a4a','573d33'), ('Tuile claire','cc8c64','9a6040'), ('Tuile moussue','8d7259','61503c')):
    city_pantiles(name,tone,shade,rib=.115)
city_paving(surface('Dalles','cfc3af',.78,texture=('ada08a',(1.7,1.9,1.),.01)),.44,.3,radians(-20))
city_paving(surface('Pavé tram','a79f95',.8,texture=('878078',(1.9,2.1,1.),.01)),.2,.12,radians(-20))
for name,tone,metal in (('Acier noir','3a4047',.25), ('Acier','4a5159',.25), ('Câble','24272b',.3), ('Fonte','2b3034',.3), ('Zinc','a7b1b8',.35), ('Rail','8b8782',.5), ('Rouille','7d4c37',.1)):
    surface(name,tone,.5,metal)
surface('Bronze doré','e6b04a',.3,.75)
surface('Bronze noir','43463f',.42,.4)
surface('Bois','8d5f3e',.66,texture=('62402a',(4.,4.,.8),.012))
surface('Bois gris','9a8c78',.7,texture=('766a59',(4.,4.,.8),.012))
surface('Houille','2b2a2c',.45,texture=('17171a',(6.,6.,6.),.03))
surface('Bassin','7fa5b2',.14,.3,texture=('54808f',(1.4,1.6,1.),.002))
surface('Verrière','b7cdd6',.2,.25,texture=('8fabb8',(1.6,1.6,1.1),.001))
surface('Salle','ffd08a',.35,glow=1.6)
surface('Vitrail','c98a5e',.35,glow=1.2)
surface('Lampe','ffe2ad',.3,glow=5.2)
surface('Feu rouge','ff5a3c',.3,glow=6.)
for name,tone in (('Vert tram','3f9a5f'), ('Blanc tram','f6f5ef'), ('Bleu train','3b5f8f'), ('Gris train','d9dcdd'), ('Toile crème','f3e8d0'), ('Toile rouge','bf4b3c'), ('Toile verte','5f8f63'),
                  ('Toile jaune','e8b850'), ('Toile bleue','5480a4'), ('Volet gris','9aa3a6'), ('Volet vert','6d8a70'), ('Volet brun','7b553f'), ('Volet bleu','6f8fa3'), ('Porte','66442f'),
                  ('Devanture','5a4a40'), ('Marque','f3f0e7'), ('Locomotive','d8a02c'), ('Bleu de travail','4c617c'), ('Écorce de bouleau','eeeae0')):
    surface(name,tone,.66)
crepis = ('Crépi ocre','Crépi sable','Crépi rose','Crépi gris','Crépi blanc','Crépi bleu','Crépi vert','Crépi brique','Crépi jaune','Crépi vieux','Crépi sable','Crépi ocre')
tuiles = ('Tuile','Tuile vieille','Tuile brune','Tuile claire','Tuile moussue','Tuile','Tuile claire','Tuile vieille')


# --- Geometry --------------------------------------------------------------------------------------------------------
class Piece(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Piece) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def lisse(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def ligne(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]


def pan(f, u, y, z, w, h, m):
    """A flat rectangle in the wall v = y."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def dalle(b, low, m, t=.05):
    """A sloping board over four corners: left and right of the near edge, then of the far edge."""
    b.add([*low,*((u,v,w+t) for u,v,w in low)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


def aplat(p, points, z, m, h=.1):
    """A flat slab over a polygon, counterclockwise from above. z is its top."""
    n = len(points)
    p.add([(*q,k) for k in (z-h,z) for q in points],[tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)


def cotes(q, w, l, coins=(), bord=-.07):
    """The walls of a block of w x l that a tab can see: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        if k in coins:
            continue
        f, half = Piece(q,0,0,0,k*pi/2), (w if k%2 else l)/2
        a, b = f.point(0,-half), f.point(0,-half-1)
        n, v = (b[0]-a[0],b[1]-a[1]), (lens.x-a[0],lens.d-a[1])
        if n[0]*v[0]+n[1]*v[1] > bord*hypot(*n)*hypot(*v):
            yield k, f, (l if k%2 else w), -half


def croisee(f, u, y, z, w, h, cadre='Grès', *, detail=2, verre=None, volets=None, traverses=(.58,), lambrequin=None):
    """A window in the wall v = y: surround, pane, glazing bars, sill, open shutters and the cut-out valance of the town."""
    verre = verre or de.choice(carreaux)
    pan(f,u,y-.012,z-.035,w+.09,h+.085,cadre)
    pan(f,u,y-.022,z,w,h,verre)
    if detail > 1:
        pan(f,u+.006,y-.03,z,.019,h,'joinery')
        for t in traverses:
            pan(f,u,y-.031,z+t*h,w,.016,'joinery')
        f.block(u,y-.035,z-.045,w+.15,.07,.034,cadre)
    if lambrequin:
        pan(f,u,y-.037,z+h-.078,w-.012,.078,lambrequin)
    for o in (-1,1) if volets else ():
        pan(f,u+o*(.64*w+.042),y-.018,z-.01,.31*w,h+.02,volets)


def deux_pans(q, w, l, z, rise, m, pignon=None, o=.11, faite='Tuile brune', coins=()):
    """A gabled roof with its ridge along u. It ends flush where a neighbour touches."""
    a, b, drop = w/2, l/2, rise*o/(l/2)
    g, d = -a-(0. if 3 in coins else .06), a+(0. if 1 in coins else .06)
    dalle(q,[(g,-b-o,z-drop),(d,-b-o,z-drop),(g,0.,z+rise),(d,0.,z+rise)],m)
    dalle(q,[(g,0.,z+rise),(d,0.,z+rise),(g,b+o,z-drop),(d,b+o,z-drop)],m)
    for k in (-1,1) if pignon else ():
        tri = [(k*a,-b,z),(k*a,b,z),(k*a,0.,z+rise)]
        q.face(tri if k > 0 else tri[::-1],pignon)
    q.tube((g,0.,z+rise+.045),(d,0.,z+rise+.045),.036,faite,n=5)


def croupe(q, w, l, z, rise, m, o=.1, faite='Tuile brune', raide=.8):
    """A hipped roof."""
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-raide*b),.02) if w >= l else (.02,max(.03,b-raide*a))
    base, top = [(-a,-b),(a,-b),(a,b),(-a,b)], [(-e,-g),(e,-g),(e,g),(-e,g)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(s,t) in zip(base,top):
        q.tube((u,v,z+.01),(s,t,z+rise),.026,faite,n=4)
    if max(e,g) > .05:
        q.tube((-e,-g,z+rise),(e,g,z+rise),.034,faite,n=5)


def mansarde(q, w, l, z, low, high, m='Ardoise', ein=.26, faite='Zinc'):
    """A steep lower slope and a flat hipped one above it."""
    a, b, c, k = w/2+.088, l/2+.088, w/2-ein, l/2-ein
    e, g = (max(.03,c-.8*k),.02) if w >= l else (.02,max(.03,k-.8*c))
    rows = [[(-u,-v,h),(u,-v,h),(u,v,h),(-u,v,h)] for u,v,h in ((a,b,z-.06),(a,b,z),(c,k,z+low),(e,g,z+low+high))]
    rings(q,rows[:3],m,False)
    rings(q,rows[2:],m)
    for r,s in zip(rows[1:],rows[2:]):
        for i in range(4):
            q.tube(r[i],s[i],.024,faite,n=4)
    for i in range(4):
        q.tube(rows[2][i],rows[2][(i+1)%4],.026,faite,n=4)
    q.tube((-e,-g,z+low+high+.004),(e,g,z+low+high+.004),.03,faite,n=5)


def lucarne(q, u, y, z, w=.3, h=.34, mur='Crépi blanc', toit='Ardoise', creux=.5, detail=1):
    """A dormer whose window stands in the plane v = y."""
    q.block(u,y+creux/2,z+h/2,w,creux,h,mur)
    croisee(q,u,y,z+.05,.66*w,h-.11,'Pierre claire',detail=detail)
    for k in (-1,1):
        low = [(u+k*.62*w,y-.06,z+h),(u,y-.06,z+h+.28*w),(u+k*.62*w,y+creux,z+h),(u,y+creux,z+h+.28*w)]
        dalle(q,low if k < 0 else [low[1],low[0],low[3],low[2]],toit,.025)
    q.face([(u-.5*w,y,z+h),(u+.5*w,y,z+h),(u,y,z+h+.26*w)],mur)


def souche(q, u, v, z0, z1, n=3, m=None):
    """A chimney stack on a party wall, with a row of clay pots."""
    l = .11*n+.08
    q.block(u,v,(z0+z1)/2,.15,l,z1-z0,m or de.choice(('Brique','Brique claire','Crépi vieux','Brique')))
    q.block(u,v,z1+.018,.2,l+.05,.04,'Grès')
    for i in range(n):
        q.vertical(u,v+(i-(n-1)/2)*.11,z1+.03,z1+.03+(.13 if i%2 else .1),.034,'Tuile claire',n=6)


# Storey heights: weavers' rooms are half as high again as other floors, for the looms and the daylight.
ETAGE = dict(tisseur=(.62,.84), immeuble=(.66,.57), basse=(.54,.52))


def maison(p, x, d, z, w, l, n, turn=0., *, genre='immeuble', crepi='Crépi ocre', toit='Tuile', cadre='Grès', volets=None, tente=None, detail=2, coins=(), souches=1, pente=.17, lambrequin=None, comble=False):
    """A house of w x l on n storeys, centred on (x, d), its front towards -v. coins are the sides that touch a neighbour."""
    q, (bas, s) = Piece(p,x,d,z,turn), ETAGE[genre]
    h = bas+(n-1)*s+.1
    q.block(0,0,(h-1.)/2,w,l,h+1.,crepi)
    for k,f,span,y in cotes(q,w,l,coins):
        m = max(1,round((span-.12)/(.5 if genre == 'tisseur' else .58)))
        pas = (span-.16)/m
        for i in range(m):
            u = (i+.5-m/2)*pas
            if k == 0 and tente:
                pan(f,u,y-.012,0.,.9*pas,.84*bas,'Devanture')
                pan(f,u,y-.022,.06,.76*pas,.64*bas,de.choice(('honey','amber','honey','smoke')))
            elif (i*5+n+k+round(9*w))%4 == 1:
                pan(f,u,y-.012,0.,.31,.8*bas,cadre)
                pan(f,u,y-.022,0.,.22,.72*bas,de.choice(('Porte','Volet vert','Porte','Volet bleu')))
            else:
                croisee(f,u,y,.24*bas,.21,.54*bas,cadre,detail=min(detail,1))
            for j in range(1,n):
                b = bas+(j-1)*s
                if genre == 'tisseur' and (j < n-1 or n < 4):
                    croisee(f,u,y,b+.1*s,.27,.77*s,cadre,detail=detail,traverses=(.17,.36,.56,.78))
                else:
                    croisee(f,u,y,b+.19*s,.21,min(.36,.62*s),cadre,detail=detail,volets=volets if detail > 1 or k == 0 else None,lambrequin=lambrequin)
        if detail > 1:
            pan(f,0,y-.006,0.,span,.13,'Grès')
            for e in (-1,1):
                pan(f,e*(span/2-.045),y-.007,.13,.09,h-.2,cadre)
        f.block(0,y,bas+.01,span+.012,.045,.045,cadre)
        f.block(0,y-.02,h-.045,span+.05,.1,.07,cadre)
        if tente and k == 0:
            dalle(f,[(-.46*span,y-.42,.62*bas),(.46*span,y-.42,.62*bas),(-.46*span,y-.03,.92*bas),(.46*span,y-.03,.92*bas)],tente,.02)
            pan(f,0,y-.422,.62*bas-.07,.92*span,.08,'Toile crème' if tente != 'Toile crème' else 'Toile rouge')
    rise = pente*l
    if comble:
        rise = .62
        mansarde(q,w-.02,l,h,.46,.16,ein=.24)
        for k,f,span,y in cotes(q,w,l,coins):
            m = max(1,round((span-.3)/.62))
            for i in range(m):
                lucarne(f,(i+.5-m/2)*(span-.3)/m,y-.02,h+.02,.27,.3,cadre,creux=.36,detail=detail-1)
    elif not coins and w < 1.35*l:
        croupe(q,w,l,h,rise,toit)
    else:
        deux_pans(q,w,l,h,rise,toit,crepi,coins=coins)
    for i in range(souches):
        u = (.5*w-.12)*(1 if i%2 else -1)
        v = l*(.17 if i < 2 else -.2)*de.uniform(.5,1.1)
        souche(q,u,v,h,h+rise+de.uniform(.12,.3),de.choice((2,3,3,4)))
    if detail > 1 and not comble and de.random() < .4:
        u, v = de.uniform(-.25,.25)*w, -.27*l
        zv = h+rise*(1-abs(v)/(l/2))
        dalle(q,[(u-.13,v-.12,zv-.12*2*pente+.052),(u+.13,v-.12,zv-.12*2*pente+.052),(u-.13,v+.12,zv+.12*2*pente+.052),(u+.13,v+.12,zv+.12*2*pente+.052)],'Zinc',.02)
        dalle(q,[(u-.1,v-.09,zv-.09*2*pente+.07),(u+.1,v-.09,zv-.09*2*pente+.07),(u-.1,v+.09,zv+.09*2*pente+.07),(u+.1,v+.09,zv+.09*2*pente+.07)],'cool',.008)
    return q


plots = Plots()


def rangee(name, seed, points, *, w=(1.9,2.7), l=(2.3,2.8), n=(3,4,4), genres=('immeuble',), detail=2, magasins=0., vides=0., murs=crepis, toits=tuiles, where=None, recul=.06, z=0., souches=(1,1,2), combles=.2):
    """Houses side by side. Their fronts follow the points, which run from left to right as seen from the street."""
    r, p = Random(seed), city_parts()
    run = [0.]
    for (x,d),(u,v) in zip(points,points[1:]):
        run.append(run[-1]+hypot(u-x,v-d))
    xs, ds = list(zip(run,(q[0] for q in points))), list(zip(run,(q[1] for q in points)))
    at, dernier, rang = 0., (None,None), []
    k, m = r.uniform(*w), r.uniform(*l)
    while at+k < run[-1]+.35:
        a, b, c, e = ligne(xs,at), ligne(ds,at), ligne(xs,at+k), ligne(ds,at+k)
        t = atan2(e-b,c-a)
        o = m/2+r.uniform(-recul,recul)
        x, d = (a+c)/2-o*sin(t), (b+e)/2+o*cos(t)
        if abs(x) > lens.reach(d)+3.4 or not plots.fits(x,d,.94*k,.9*m,t) or (where and not where(x,d)):
            at += .25
            continue
        plots.reserve(x,d,k,m,t,fixed=True)
        rang.append((at,at+k,x,d,k,m,t))
        at += k+(r.uniform(.6,1.3) if r.random() < vides else 0.)
        k, m = r.uniform(*w), r.uniform(*l)
    for i,(start,stop,x,d,k,m,t) in enumerate(rang):
        jardin = Piece(p,x,d,z,t)
        jardin.face([(-k/2,m/2+.1,.017),(k/2,m/2+.1,.017),(k/2,m/2+1.05,.017),(-k/2,m/2+1.05,.017)],r.choice(('Pelouse','Pelouse','Gravier','Terre')))
        dernier = r.choice([q for q in murs if q != dernier[0]]), r.choice([q for q in toits if q != dernier[1]])
        coins = tuple(side for side,near in ((3,i > 0 and start-rang[i-1][1] < .1),(1,i < len(rang)-1 and rang[i+1][0]-stop < .1)) if near)
        genre = r.choice(genres)
        maison(p,x,d,z,k+.006,m,r.choice(n)-(genre == 'tisseur'),t,genre=genre,crepi=dernier[0],toit=dernier[1],cadre=r.choice(('Grès','Pierre claire','Grès','Granit')),
               volets=r.choice((None,'Volet gris','Volet vert','Volet brun','Volet bleu')),tente=r.choice(('Toile crème','Toile rouge','Toile verte','Toile jaune','Toile bleue')) if r.random() < magasins else None,
               detail=detail,coins=coins,souches=r.choice(souches),pente=r.uniform(.15,.2),lambrequin=r.choice((None,'joinery','Volet gris')) if detail > 1 else None,comble=genre == 'immeuble' and r.random() < combles)
    p.draw(name,0,0,0)
    return rang


# --- Ground plan -----------------------------------------------------------------------------------------------------
NIVEAU, COUR, PUITS = .45, 1.35, (-2.1,9.2,radians(9))


def place(s, t):
    """The grid of the main street: s runs north along it, to the right, and t west, away from the viewer."""
    return .3+.94*s+.342*t, -31.-.342*s+.94*t


def repere(x, d):
    return .94*(x-.3)-.342*(d+31.), .342*(x-.3)+.94*(d+31.)


def voie(x):
    """The middle of the railway. It comes in from the right and straightens behind the station."""
    return -2.4-.018*max(0.,x+2.)**2


def cours(x):
    """The middle of the boulevard between the town and the railway."""
    return voie(x)-6.5+1.6*lisse(x/8)


def fosse(u, v):
    """A point of the pit yard, u metres right of the headframe and v behind it."""
    x, d, a = PUITS
    return x+u*cos(a)-v*sin(a), d+u*sin(a)+v*cos(a)


def carreau(x, d):
    x, d, a = x-PUITS[0], d-PUITS[1], PUITS[2]
    return x*cos(a)+d*sin(a), d*cos(a)-x*sin(a)


# The heaps: summit in the frame, depth, radius.
TERRILS = [(*lens.at(u,t,d),d,r) for u,t,d,r in ((-5.6,.3765,29.,6.9),(2.7,.3712,31.,7.4))]
ville = bd.City('Montferré',245,near=20.,far=106.,top=.424,level=NIVEAU,turn=.27,shrink=.4,cell=(8.6,7.),storey=.47,pitch=.38,street=.46,haze=(.05,.5),paint=62.,start=6.)
ville.hill(-29.,60.,13.,2.9,12.).hill(29.,64.,12.,1.9,12.)


def sol(x, d):
    if d > 15.:
        return ville.ground(x,d)
    return NIVEAU*lisse((d-voie(x)-1.4)/5.)


def ruban(p, points, a, b, z, m):
    """A flat ribbon from a to b metres left of a line. z is a height or a function of (x, d)."""
    cap = [atan2(v-d,u-x) for (x,d),(u,v) in zip(points,points[1:])]

    def bord(i, o):
        e, f = cap[max(0,i-1)], cap[min(i,len(cap)-1)]
        r = o/cos((e-f)/2)
        x, d = points[i][0]-r*sin((e+f)/2), points[i][1]+r*cos((e+f)/2)
        return x, d, z(x,d) if callable(z) else z
    for i in range(len(points)-1):
        p.face([bord(i,a),bord(i+1,a),bord(i+1,b),bord(i,b)],m)


def pas(a, b, n):
    """n + 1 points on the way from a to b."""
    return [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]


group('08  •  Sol')


def terrain(i, j):
    d = -79.+1.15*j
    x = lens.reach(d)*1.2*(i/32-1)
    return xyz(x,d,sol(x,d)-.12*lisse((d-10.4)/1.4))


ob = grid_mesh('Road bed',64,87,terrain,'Pavé')
ob.data.materials.append(material('Prairie'))
for face in ob.data.polygons:
    i, j = divmod(face.index,87)
    d = -79.+1.15*(j+.5)
    if d > voie(lens.reach(d)*1.2*((i+.5)/32-1))+1.4:
        face.material_index = 1

# --- The rows of houses ------------------------------------------------------------------------------------------------
# Front lines from left to right. Behind each row follow its gardens and the next street.
CRET = [[(-24.,-46.1),(-9.,-48.),(-1.45,-49.)],[(1.35,-49.2),(9.,-49.4),(24.,-48.3)],[(-23.,-53.),(-9.,-54.9),(-1.45,-55.8)],[(1.35,-56.),(9.,-56.2),(23.,-55.2)],
        [(-22.,-59.9),(-8.,-61.8),(-1.45,-62.5)],[(1.35,-62.7),(9.,-62.9),(22.,-61.9)],[(-21.,-67.1),(-1.45,-69.3)],[(1.35,-69.5),(21.,-68.9)]]
GRILLE = [(-36.,-15.,2.7),(7.2,36.,2.7),(-36.,-15.,8.7),(7.2,36.,8.7),(-36.,-5.7,14.),(4.4,34.,14.7),(-36.,-5.7,20.2),(6.,32.,20.7),(-28.,-2.2,-13.2),(15.8,34.,-7.4)]
rues = CRET+[[place(a,t),place(b,t)] for a,b,t in GRILLE]


def devant(x, d):
    """In front of the boulevard along the railway."""
    return d < cours(x)-1.9


group('09  •  Rues')
p = city_parts()
for k,line in enumerate(rues):
    line = pas(line[0],line[-1],8) if len(line) == 2 else line
    line = [q for q in line if k < 8 or devant(q[0],q[1]+3.4)]
    if len(line) > 1:
        ruban(p,line,-2.,-.62,.014,'Asphalte')
# The street from the Crêt de Roc down to the square, and the boulevard along the railway.
ruban(p,[(-.05,-79.),(-.05,-62.),(-.05,-46.),(-.75,-42.4),(-1.2,-41.4)],-.5,.5,.022,'Asphalte')
boulevard = [(x,cours(x)) for x in range(-27,29,2)]
ruban(p,boulevard,-.95,.95,.02,'Asphalte')
ruban(p,boulevard,1.25,1.95,.018,'Pelouse')
for i in range(len(boulevard)-1):
    a, b = boulevard[i], boulevard[i+1]
    ruban(p,pas(a,b,4)[1:3],-.02,.02,.026,'Marque')
ruban(p,[place(-4.6,t) for t in (11.6,15.,19.,23.4)],-.55,.55,.022,'Asphalte')
ruban(p,[place(-15.,-9.9),place(1.,-9.9),place(16.,-9.9)],-.75,.75,.018,'Asphalte')
for i in range(6):
    x, d = place(1.15+.19*i,-9.85)
    ruban(p,[(x-.13,d-.36),(x+.13,d+.36)],-.055,.055,.03,'Marque')
# The main street with two tracks in stone setts.
RUE = [place(s,.25) for s in (-34.,-20.,-8.,0.,8.,20.,34.)]
ruban(p,RUE,-1.35,1.35,.018,'Dalles')
ruban(p,RUE,-.78,.78,.026,'Pavé tram')
for o in (-.42,.42):
    for k in (-1,1):
        ruban(p,RUE,o+.1*k-.014,o+.1*k+.014,.034,'Rail')
p.draw('Rues',0,0,0)

group('10  •  Place Jean-Jaurès')
# The French garden: gravel, four lawns with box hedges round an oval basin.
JARDIN, BASSIN = (-3.6,5.6,-8.7,-2.), (1.,-5.35)
p = city_parts()


def terre(s0, s1, t0, t1):
    return [place(s0,t0),place(s1,t0),place(s1,t1),place(s0,t1)]


a, b, c, e = JARDIN
aplat(p,terre(a,b,c,e),.03,'Gravier')
aplat(p,terre(-4.1,6.2,2.3,11.1),.03,'Gravier')
aplat(p,terre(-2.9,3.6,11.12,12.6),.034,'Dalles')


def quart(ks, kt, s0, s1, t0, t1):
    """One lawn beside the basin, its inner corner cut to an arc."""
    s, t = BASSIN
    arc = [(s+ks*(1.62*cos(w)),t+kt*(1.18*sin(w))) for w in (i*pi/12 for i in range(7))]
    return [place(*q) for q in [(s+ks*s1,t+kt*t0),(s+ks*s1,t+kt*t1),(s+ks*s0,t+kt*t1),*arc[::-1]]][::1 if ks*kt > 0 else -1]


def haie(p, points, h=.17, w=.1):
    """A clipped hedge along a closed line, just inside its edge."""
    n = len(points)
    for i in range(n):
        q, r = points[i], points[(i+1)%n]
        l, k = hypot(r[0]-q[0],r[1]-q[1]), atan2(r[1]-q[1],r[0]-q[0])
        Piece(p,(q[0]+r[0])/2,(q[1]+r[1])/2,.004*(i%3),k).block(0,w*.62,h/2,max(.05,l-w),w,h,'Haie')


for ks in (-1,1):
    for kt in (-1,1):
        lot = quart(ks,kt,.32,4.1,.3,2.95)
        aplat(p,lot,.075,'Pelouse')
        haie(p,lot)
s, t = BASSIN
q = Piece(p,*place(s,t),0,radians(-20))
lathe(q,0,0,[(.0,1.2),(.12,1.2),(.16,1.24),(.2,1.22),(.2,1.1),(.1,1.08)],'Pierre claire',28,stretch=.68,caps=False)
q.add([(1.1*cos(k*pi/14),.748*sin(k*pi/14),.13) for k in range(28)],[tuple(range(28))],'Bassin')
lathe(q,0,0,[(.1,.16),(.3,.1),(.36,.3),(.4,.32),(.42,.06),(.58,.05),(.62,.17),(.65,.18),(.67,.02)],'Granit',12)
# Its curled iron railing.
for k in range(28):
    w, r = k*pi/14, 1.42
    x, y = r*cos(w), .72*r*sin(w)
    q.vertical(x,y,.03,.36,.011,'Fonte',n=4)
    x1, y1 = r*cos(w+pi/14), .72*r*sin(w+pi/14)
    for z in (.1,.34):
        q.tube((x,y,z),(x1,y1,z),.009,'Fonte',n=3)
    q.tube((x,y,.1),((x+x1)/2,(y+y1)/2,.27),.007,'Fonte',n=3)
    q.tube(((x+x1)/2,(y+y1)/2,.27),(x1,y1,.1),.007,'Fonte',n=3)


def daphne(q):
    """The gilded Daphne of 2022: a figure whose arms turn into branches."""
    lathe(q,0,0,[(0,.26),(.1,.26),(.12,.2),(.42,.17),(.46,.2),(.5,.2)],'Granit',8)
    lathe(q,0,0,[(.5,.15),(.56,.09),(.68,.075),(.84,.088),(.95,.055),(1.07,.085),(1.13,.07),(1.17,.03)],'Bronze doré',9)
    lathe(q,0,0,[(1.16,.03),(1.23,.052),(1.3,.024)],'Bronze doré',8)
    for a in (.35,pi-.35):
        coude, poing = (.17*cos(a),-.03,1.22), (.13*cos(a),-.02,1.5)
        q.tube((.07*cos(a),0,1.1),coude,.03,'Bronze doré',.024,n=6)
        q.tube(coude,poing,.024,'Bronze doré',.014,n=6)
        # The hands turn into twigs with leaves.
        for j in range(9):
            w, h = a+2.4*j, .1+.035*(j%4)
            e = (poing[0]+.09*cos(w),poing[1]+.09*sin(w),poing[2]+h)
            q.tube(poing,e,.008,'Bronze doré',.004,n=3)
            q.tube(e,(e[0]+.05*cos(w),e[1]+.05*sin(w),e[2]+.05),.028,'Bronze doré',.003,n=4)


daphne(Piece(p,*place(-2.6,-1.5),.02,.2,1.12))
# The English garden: lawns between winding paths.
PELOUSES = ([(-3.7,2.8),(-.6,2.8),(-1.3,4.3),(-1.9,5.6),(-3.7,6.1)],[(.3,2.8),(2.,2.8),(1.5,3.6),(.6,4.5),(-.4,4.6)],[(4.2,2.8),(5.8,2.8),(5.8,6.),(4.9,5.8),(4.5,4.4)],
            [(5.8,6.8),(5.8,8.6),(3.4,8.5),(3.1,7.2),(4.4,6.6)],[(-.9,5.6),(.4,5.4),(1.5,6.2),(1.9,7.4),(.9,8.3),(-.9,8.1),(-1.6,6.8)])
for lot in PELOUSES:
    points = [place(*q) for q in lot]
    n = len(points)
    # Rounded corners.
    rond = [q for i in range(n) for q in ((.72*points[i][0]+.28*points[i-1][0],.72*points[i][1]+.28*points[i-1][1]),
                                         (.9*points[i][0]+.05*points[i-1][0]+.05*points[(i+1)%n][0],.9*points[i][1]+.05*points[i-1][1]+.05*points[(i+1)%n][1]),
                                         (.72*points[i][0]+.28*points[(i+1)%n][0],.72*points[i][1]+.28*points[(i+1)%n][1]))]
    aplat(p,rond,.075,'Pelouse')


def kiosque(q):
    """The bandstand: eight slender columns, a curved zinc roof and a railing."""
    lathe(q,0,0,[(0,1.),(.28,1.),(.3,1.05),(.34,1.05)],'Granit',8,pi/8)
    q.add([(1.02*cos((k+.5)*pi/4),1.02*sin((k+.5)*pi/4),.345) for k in range(8)],[tuple(range(8))],'Bois')
    for k in range(8):
        a, b = (k+.5)*pi/4, (k+1.5)*pi/4
        x, y, u, v = .92*cos(a), .92*sin(a), .92*cos(b), .92*sin(b)
        lathe(q,x,y,[(.34,.045),(.4,.03),(1.22,.024),(1.28,.045)],'Vert tram',7)
        q.tube((x,y,1.27),(u,v,1.27),.034,'Vert tram',n=4)
        if k != 5:
            for z in (.42,.62):
                q.tube((x,y,z),(u,v,z),.011,'Vert tram',n=4)
            for i in range(1,6):
                q.vertical(x+(u-x)*i/6,y+(v-y)*i/6,.42,.62,.007,'Vert tram',n=3)
        # Pierced brackets under the eaves.
        for e in (.2,.8):
            q.tube((x+(u-x)*e,y+(v-y)*e,1.26),(x if e < .5 else u,y if e < .5 else v,1.08),.01,'Vert tram',n=3)
    lathe(q,0,0,[(1.29,1.1),(1.34,1.12),(1.4,.98),(1.55,.6),(1.68,.36),(1.8,.24),(1.86,.27),(1.98,.2),(2.08,.06),(2.3,.015)],'Zinc',16,pi/16)
    for i in range(4):
        q.block(-.42+.28*i,-.35+.1*(i%2),.46,.13,.13,.22,'Bois')
    q.vertical(0,0,1.02,1.28,.02,'Lampe',.05,n=6)


KIOSQUE = place(2.9,5.4)
kiosque(Piece(p,*KIOSQUE,.02,radians(-20),1.05))
p.draw('Place Jean-Jaurès',0,0,0)
plots.reserve(*KIOSQUE,2.5,2.5,0,fixed=True)
plots.reserve(*place(-2.6,-1.5),.9,.9,0,fixed=True)
plots.reserve(*place(*BASSIN),3.2,2.4,radians(-20),fixed=True)


# --- Monuments on the square -----------------------------------------------------------------------------------------
def montre(f, y):
    """Whether the wall v = y of a frame looks towards the viewer."""
    a, b = f.point(0,y), f.point(0,y-1)
    n, v = (b[0]-a[0],b[1]-a[1]), (lens.x-a[0],lens.d-a[1])
    return n[0]*v[0]+n[1]*v[1] > -.07*hypot(*n)*hypot(*v)


def lancette(u, z, w, h, n=5):
    """The outline of a pointed opening, counterclockwise as seen from outside."""
    c = h-.866*w
    arc = [(u-w/2+w*cos(i*pi/3/n),z+c+w*sin(i*pi/3/n)) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z),*arc,*((2*u-a,b) for a,b in arc[-2::-1])]


def ogive(f, u, y, z, w, h, cadre='Granit', verre='Vitrail', *, meneaux=1, n=5):
    """A pointed window with its surround and tracery."""
    f.face([(a,y-.01,b) for a,b in lancette(u,z-.03,w+.11,h+.1,n)],cadre)
    f.face([(a,y-.02,b) for a,b in lancette(u,z,w,h,n)],verre)
    for i in range(meneaux):
        x = u+w*((i+1)/(meneaux+1)-.5)+.004
        pan(f,x,y-.03,z,.022,h-.62*w-.3*abs(x-u),cadre)
    if meneaux:
        f.face([(u+.15*w*cos(a),y-.031,z+h-.5*w+.15*w*sin(a)) for a in (k*pi/4 for k in range(8))],cadre)


def voussure(f, u, y, z, w, h, b, e, m, n=5):
    """A moulding of width b that stands e metres in front of the wall round a pointed opening."""
    a, c = lancette(u,z,w,h,n)[1:]+[(u-w/2,z)], lancette(u,z,w+2*b,h+1.35*b,n)[1:]+[(u-w/2-b,z)]
    for (p,q),(r,s) in zip(zip(a,a[1:]),zip(c,c[1:])):
        f.face([(p[0],y-e,p[1]),(r[0],y-e,r[1]),(s[0],y-e,s[1]),(q[0],y-e,q[1])],m)
        f.face([(r[0],y-e,r[1]),(r[0],y,r[1]),(s[0],y,s[1]),(s[0],y-e,s[1])],m)
        f.face([(p[0],y,p[1]),(p[0],y-e,p[1]),(q[0],y-e,q[1]),(q[0],y,q[1])],m)


def contrefort(f, u, y, h, w=.17, e=.3, m='Granit'):
    """A buttress in two steps with sloping tops."""
    for a,b,z0,z1 in ((e,w,0.,.62*h),(.62*e,.86*w,.62*h,h)):
        f.block(u,y-a/2,(z0+z1)/2,b,a,z1-z0,m)
        f.add([(u-b/2-.012,y-a-.02,z1),(u+b/2+.012,y-a-.02,z1),(u+b/2+.012,y,z1+.75*a),(u-b/2-.012,y,z1+.75*a),(u-b/2-.012,y,z1),(u+b/2+.012,y,z1)],
              [(0,1,2,3),(0,3,4),(1,5,2)],'Ardoise claire')


def tour(q, u0, v0, r=.7, h=5.):
    """One of the two eight-sided towers of the front."""
    apo = r*cos(pi/8)
    lathe(q,u0,v0,[(-.5,r+.08),(.24,r+.08),(.32,r),(1.62,r),(1.62,r+.05),(1.7,r+.05),(1.74,r-.015),(3.,r-.015),(3.,r+.045),(3.09,r+.045),(3.13,r-.03),(h-.32,r-.03),(h-.28,r+.07),
            (h-.16,r+.07),(h-.16,r+.03),(h,r+.03),(h,r-.06),(h-.12,r-.06)],'Granit',8,pi/8,caps=False)
    lathe(q,u0,v0,[(h-.12,r-.05),(h+.62,.03)],'Ardoise',8,pi/8)
    lathe(q,u0,v0,[(h+.6,.035),(h+.72,.05),(h+.76,.012)],'Zinc',6)
    q.vertical(u0,v0,h+.72,h+1.08,.012,'Fonte',n=4)
    q.block(u0,v0,h+.97,.15,.018,.018,'Fonte')
    for k in range(8):
        f = Piece(q,u0,v0,0,k*pi/4)
        if montre(f,-apo):
            ogive(f,0,-apo,.7,.15,.66,'Grès','smoke',meneaux=0)
            ogive(f,0,-apo+.014,2.02,.17,.74,'Grès','smoke',meneaux=0)
            # Louvres in the belfry.
            for o in (-.118,.118):
                y = -apo+.026
                f.face([(a,y-.008,b) for a,b in lancette(o,3.28,.2,1.18,4)],'Grès')
                f.face([(a,y-.016,b) for a,b in lancette(o,3.31,.15,1.1,4)],'Ardoise')
                for j in range(6):
                    f.block(o,y-.03,3.42+.135*j,.15,.03,.03,'Ardoise claire')
        a = (k+.5)*pi/4
        x, y = u0+(r+.01)*cos(a), v0+(r+.01)*sin(a)
        q.vertical(x,y,3.1,h+.06,.052,'Granit',n=6)
        lathe(q,x,y,[(h+.05,.075),(h+.12,.075),(h+.38,.008)],'Granit',6)


def cathedrale(q):
    """Saint-Charles, 1912 to 1923: a sober front of three bays between two towers, a high nave and low aisles."""
    haut, faite, bas = 2.95, 3.95, 1.7
    # Aisles, nave, transept, choir.
    q.block(0,2.6,(bas-.5)/2,3.7,5.2,bas+.5,'Granit')
    q.block(0,3.5,(haut-.5)/2,1.96,7.,haut+.5,'Granit')
    q.block(0,5.55,(haut-.52)/2,4.6,1.5,haut+.48,'Granit')
    nef = Piece(q,0,3.52,0,pi/2)
    deux_pans(nef,7.,1.96,haut,faite-haut,'Ardoise',None,.1,'Zinc',(1,3))
    deux_pans(Piece(q,0,5.55,0,0),4.6,1.5,haut-.02,.86,'Ardoise','Granit',.08,'Zinc')
    for k in (-1,1):
        low = [(k*2.,0.05,bas-.06),(k*2.,4.8,bas-.06),(k*.98,.05,bas+.5),(k*.98,4.8,bas+.5)]
        dalle(q,low if k > 0 else [low[1],low[0],low[3],low[2]],'Ardoise',.05)
    chevet = [[(1.02*cos(a),7.+1.02*sin(a),z) for a in (i*pi/6 for i in range(7))]+[(-.9,6.9,z),(.9,6.9,z)] for z in (-.5,haut-.3)]
    rings(q,chevet,'Granit')
    rings(q,[[(x*1.06,7.+(y-7.)*1.06,haut-.32) for x,y,_ in chevet[1]],[(x*.04,6.96+(y-7.)*.04,faite-.12) for x,y,_ in chevet[1]]],'Ardoise')
    f = Piece(q,0,0,0,pi/2)
    for i in range(4):
        u = .72+1.08*i
        ogive(f,u,-1.85,.5,.4,.92)
        ogive(f,u,-.98,2.06,.42,.74)
        contrefort(f,u+.54,-1.85,bas-.12)
        contrefort(f,u+.54,-.98,haut-.2,.13,.18)
    ogive(f,5.55,-2.3,.72,.72,1.86,meneaux=2)
    voussure(f,5.55,-2.3,.72,.8,1.98,.07,.06,'Grès')
    for u in (4.86,6.24):
        contrefort(f,u,-2.3,haut-.3,.18,.24)
    q.block(0,2.6,bas-.06,3.78,5.2,.07,'Grès')
    q.block(0,3.4,haut-.03,2.06,6.8,.07,'Grès')
    # The front.
    front = [(-1.5,-.14,-.5),(1.5,-.14,-.5),(1.5,-.14,3.),(0.,-.14,4.18),(-1.5,-.14,3.)]
    q.add(front+[(a,.3,c) for a,_,c in front],[(0,1,2,3,4),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0),(5,9,8,7,6)],'Granit')
    f = Piece(q,0,0,0,0)
    for k in (-1,1):
        dalle(q,[(-1.58,-.22,2.95),(0.,-.22,4.2),(-1.58,.34,2.95),(0.,.34,4.2)] if k < 0 else [(0.,-.22,4.2),(1.58,-.22,2.95),(0.,.34,4.2),(1.58,.34,2.95)],'Grès',.05)
    q.vertical(0,.05,4.2,4.62,.022,'Granit',n=5)
    q.block(0,.05,4.5,.2,.03,.035,'Granit')
    for u,w,h in ((-1.,.42,1.02),(0.,.62,1.36),(1.,.42,1.02)):
        f.face([(a,-.15,b) for a,b in lancette(u,.1,w,h)],'Porte')
        f.face([(a,-.158,b) for a,b in lancette(u,.1+.56*h,w,.44*h)],'Grès')
        pan(f,u+.004,-.162,.1,.02,.56*h,'Bois')
        for j,(b,e) in enumerate(((.05,.1),(.055,.2),(.06,.3))):
            o = sum((.05,.055)[:j])
            voussure(f,u,-.14,.1,w+2*o,h+1.35*o,b,e-.012*j,('Grès','Granit','Pierre claire')[j])
        # The gablet above.
        g = .5*w+.19
        f.face([(u-g,-.4,.1+h-.02),(u+g,-.4,.1+h-.02),(u,-.4,.1+h+.95*g)],'Granit')
        for k in (-1,1):
            f.tube((u+k*g,-.4,.1+h-.04),(u,-.4,.1+h+.98*g),.028,'Pierre claire',n=4)
        f.face([(u+.4*g*cos(a),-.41,.13+h+.22*g+.18*g*sin(a)) for a in (i*pi/6 for i in range(12))],'Grès')
    rose = 2.6
    f.face([(.58*cos(a),-.15,rose+.58*sin(a)) for a in (i*pi/16 for i in range(32))],'Vitrail')
    archivolt(f,0,-.2,rose,.58,.58,.11,.1,'Grès',24,0,2*pi)
    for i in range(12):
        a = i*pi/6
        f.tube((.17*cos(a),-.17,rose+.17*sin(a)),(.42*cos(a),-.17,rose+.42*sin(a)),.017,'Grès',n=4)
        f.tube((.42*cos(a),-.172,rose+.42*sin(a)),(.59*cos(a+pi/12),-.172,rose+.59*sin(a+pi/12)),.016,'Grès',n=4)
        f.tube((.42*cos(a),-.172,rose+.42*sin(a)),(.59*cos(a-pi/12),-.172,rose+.59*sin(a-pi/12)),.016,'Grès',n=4)
    archivolt(f,0,-.17,rose,.15,.15,.04,.03,'Grès',12,0,2*pi)
    for u in (-1.12,1.12):
        ogive(f,u,-.14,1.95,.2,.86,'Grès','Vitrail',meneaux=0)
    for i in range(5):
        ogive(f,(i-2)*.235,-.14,3.42,.1,.34-.07*abs(i-2),'Grès','smoke',meneaux=0,n=3)
    f.block(0,-.17,1.74,2.9,.08,.07,'Grès')
    f.block(0,-.17,3.3,2.5,.06,.05,'Grès')
    for u in (-.56,.56):
        contrefort(f,u,-.14,2.05,.15,.24)
    for i in range(3):
        q.block(0,-.58-.12*i,.05-.018*i,3.2+.3*i,.5,.1-.036*i,'Granit')
    for k in (-1,1):
        tour(q,k*2.06,.16)


CATHEDRALE = (*place(.45,12.15),0.,radians(-21))
p = city_parts()
cathedrale(Piece(p,*CATHEDRALE))
p.draw('Cathédrale Saint-Charles',0,0,0)
nef = Piece(p,*CATHEDRALE)
plots.reserve(*nef.point(0,3.7)[:2],5.,9.6,CATHEDRALE[3],fixed=True)
plots.reserve(*nef.point(0,-.4)[:2],6.,2.,CATHEDRALE[3],fixed=True)


def palais(q, w, l, baies, *, m='Pierre claire', cadre='Grès', h=2.42, coins=(), arcades=True):
    """A public building of the nineteenth century: arches, a noble storey, an attic and a heavy cornice."""
    q.block(0,0,(h-1.)/2,w,l,h+1.,m)
    for k,f,span,y in cotes(q,w,l,coins):
        n = baies[k%2]
        e = (span-.3)/n
        for i in range(n):
            u = (i+.5-n/2)*e
            verre = de.choice(('cool','smoke','honey','cool','amber'))
            if arcades:
                arch(f,u,y-.012,.1,.4,.66,.2,cadre,8)
                arch(f,u,y-.022,.1,.3,.58,.15,verre,8)
                pan(f,u+.005,y-.03,.1,.02,.66,'joinery')
                pan(f,u,y-.031,.52,.3,.018,'joinery')
            else:
                croisee(f,u,y,.24,.26,.5,cadre)
            croisee(f,u,y,1.12,.27,.62,cadre,traverses=(.68,))
            f.block(u,y-.045,1.12+.7,.44,.09,.03,cadre)
            if i%2:
                f.face([(u-.22,y-.06,1.84),(u+.22,y-.06,1.84),(u,y-.06,1.95)],cadre)
                for s in (-1,1):
                    f.tube((u+s*.23,y-.06,1.84),(u,y-.06,1.955),.014,cadre,n=4)
            croisee(f,u,y,2.12,.24,.17,cadre,detail=1)
        for i in range(n+1):
            u = min(span/2-.06,max(.06-span/2,(i-n/2)*e))
            f.block(u,y-.028,1.52,.09,.056,.96,m)
            f.block(u,y-.034,1.98,.12,.075,.05,cadre)
            f.block(u,y-.034,1.05,.12,.075,.05,cadre)
        for z,t,o in ((.05,.1,.05),(.96,.06,.07),(2.03,.05,.09),(h,.07,.16)):
            o -= .006*(k%2)
            f.block(0,y,z+.005*(k%2),span+2*o,2*o,t,cadre)
        for i in range(round(span/.13)):
            f.block((i+.5)*.13-span/2,y-.07,h-.055,.05,.1,.04,cadre)


def perron(q, u, v, w, n=8, dn=.12, dh=.055, m='Granit'):
    """Steps that climb towards +v."""
    for i in range(n):
        q.block(u,v+dn*(n+i)/2,dh*(i+.5)-.002,w,dn*(n-i),dh,m)


def statue(q, u, v, z, m='Bronze noir', h=1.):
    q.block(u,v,z+.24*h,.4*h,.4*h,.48*h,'Granit')
    q.block(u,v,z+.5*h,.47*h,.47*h,.05*h,'Granit')
    lathe(q,u,v,[(z+.52*h,.15*h),(z+.7*h,.12*h),(z+.95*h,.13*h),(z+1.06*h,.08*h),(z+1.2*h,.11*h),(z+1.32*h,.04*h),(z+1.38*h,.055*h),(z+1.47*h,.02*h)],m,8)
    q.tube((u,v,z+1.24*h),(u+.22*h,v-.06*h,z+1.05*h),.03*h,m,.02*h,n=5)


# The town hall: its north front looks at the square, the grand steps lead south.
MAIRIE = (*place(-9.35,-5.1),0.,radians(70))
p = city_parts()
q = Piece(p,*MAIRIE)
palais(q,7.4,8.2,(9,10))
croupe(q,7.4,8.2,2.45,.62,'Tuile vieille',.05,raide=.62)
q.block(0,-4.2,1.21,3.5,.42,2.44,'Pierre claire')
f = Piece(q,0,0,0,0)
for i in range(5):
    u = (i-2)*.68
    arch(f,u,-4.422,.12,.48,.72,.24,'Grès',10)
    arch(f,u,-4.434,.12,.38,.64,.19,('honey','amber','honey','amber','honey')[i],10)
    pan(f,u+.006,-4.442,.12,.024,.8,'joinery')
    croisee(f,u,-4.41,1.12,.29,.68,'Grès',traverses=(.7,))
    croisee(f,u,-4.41,2.1,.26,.18,'Grès',detail=1)
for i in range(6):
    lathe(f,(i-2.5)*.68,-4.5,[(1.,.075),(1.06,.05),(1.88,.042),(1.92,.07),(1.98,.075)],'Pierre claire',8)
f.block(0,-4.48,.97,3.7,.26,.06,'Grès')
f.block(0,-4.48,2.02,3.7,.26,.08,'Grès')
f.block(0,-4.46,2.46,3.74,.32,.08,'Grès')
f.add([(-1.86,-4.6,2.5),(1.86,-4.6,2.5),(0.,-4.6,3.14),(-1.86,-3.6,2.5),(1.86,-3.6,2.5),(0.,-3.6,3.14)],[(0,1,2),(4,3,5)],'Pierre claire')
dalle(f,[(-1.98,-4.68,2.48),(0.,-4.68,3.15),(-1.98,-3.1,2.48),(0.,-3.1,3.15)],'Tuile vieille',.05)
dalle(f,[(0.,-4.68,3.15),(1.98,-4.68,2.48),(0.,-3.1,3.15),(1.98,-3.1,2.48)],'Tuile vieille',.05)
f.face([(.17*cos(a),-4.612,2.75+.17*sin(a)) for a in (i*pi/10 for i in range(20))],'joinery')
archivolt(f,0,-4.62,2.75,.17,.17,.04,.02,'Grès',14,0,2*pi)
f.tube((0,-4.622,2.75),(0,-4.622,2.87),.009,'Fonte',n=3)
f.tube((0,-4.622,2.75),(.07,-4.622,2.71),.01,'Fonte',n=3)
perron(f,0,-5.2,3.4,5)
# The flank of the great steps on the south side, with the two bronze statues.
s = Piece(q,0,4.1,0,pi)
perron(s,0,-2.35,5.2,12,.18,.075)
for u in (-2.9,2.9):
    s.block(u,-1.2,.3,.5,2.4,.62,'Granit')
    statue(s,u,-2.05,.6,h=1.15)
for u,v in ((-2.9,-2.6),(2.7,-2.4),(-2.6,2.2),(2.8,2.6)):
    souche(q,u,v,2.5,3.08,4,'Brique claire')
p.draw('Hôtel de Ville',0,0,0)
plots.reserve(*MAIRIE[:2],8.4,10.6,MAIRIE[3],fixed=True)
plots.reserve(*q.point(0,6.2)[:2],7.,3.,MAIRIE[3],fixed=True)
drapeaux = [(*q.point(u,-4.66,1.1),radians(-20)) for u in (-1.02,.34,1.02)]

# The prefecture on the north side, heavy as a fortress. The picture shows its back.
PREFECTURE = (*place(10.4,-5.2),0.,radians(70))
p = city_parts()
q = Piece(p,*PREFECTURE)
palais(q,6.2,6.6,(7,8),m='Grès',cadre='Pierre claire',h=2.42,arcades=False)
mansarde(q,6.2,6.6,2.48,.52,.26)
for u in (-2.75,2.75):
    for v in (-2.95,2.95):
        r = Piece(q,u,v,0,0)
        r.block(0,0,.99,1.22,1.22,3.02,'Grès')
        r.block(0,0,2.46,1.42,1.42,.09,'Pierre claire')
        mansarde(r,1.22,1.22,2.52,.74,.14,ein=.32)
        for k,f,span,y in cotes(r,1.22,1.22):
            for z,h in ((.24,.5),(1.12,.62)):
                croisee(f,0,y,z,.3,h,'Pierre claire',traverses=(.68,))
            for e in (-.56,.56):
                for j in range(8):
                    f.block(e,y-.012,.14+.29*j,.13 if j%2 else .18,.035,.2,'Pierre claire')
            lucarne(f,0,y,2.56,.36,.4,'Pierre claire',creux=.4)
for k,f,span,y in cotes(q,6.2,6.6):
    for i in range(5):
        u = (i-2)*.74
        lucarne(f,u,y-.015,2.52,.28,.32,'Pierre claire',creux=.42)
for u,v in ((-1.2,-1.4),(1.4,-1.2),(-1.5,1.5),(1.2,1.7)):
    souche(q,u,v,2.8,3.65,4,'Brique claire')
p.draw('Préfecture',0,0,0)
plots.reserve(*PREFECTURE[:2],7.4,7.8,PREFECTURE[3],fixed=True)


group('13  •  Quartiers')
# Weavers' houses (maisons de passementiers) on the Crêt de Roc and in Beaubrun, ordinary blocks between them.
plots.reserve(-.05,-60.,1.9,40.,0,fixed=True)
plots.reserve(*place(1.,-5.5),9.6,7.4,radians(-20),fixed=True)
plots.reserve(*place(1.,6.8),10.6,9.,radians(-20),fixed=True)
plots.reserve(*place(-4.6,18.),1.5,16.,radians(-20),fixed=True)
for s in range(-32,34,4):
    plots.reserve(*place(s,.25),4.1,2.9,radians(-20),fixed=True)
for k,line in enumerate(CRET):
    rangee(f'Crêt de Roc • rang {k+1}',130+k,line,n=(3,4,4) if k < 2 else (4,4,3,5),genres=('tisseur','tisseur','immeuble'))
for k,(a,b,t) in enumerate(GRILLE):
    beaubrun = t == 14.
    rangee(f'Grand’Rue • rang {k+1}',150+k,[place(a,t),place(b,t)],n=(3,) if beaubrun else (3,3,4) if t < 12 else (2,3,3),
           genres=('tisseur',) if beaubrun else ('immeuble','immeuble','tisseur'),detail=2 if t < 12 or beaubrun else 1,magasins=.8 if t < 4 or beaubrun else .25,
           where=lambda x,d: devant(x,d+1.5),l=(2.2,2.6))
# Beyond the railway: Montaud on the right, La Cotonne on the left.
for k,(line,n) in enumerate((([(-27.,1.4),(-19.,1.6),(-12.4,1.7)],(2,3,3)),([(-28.,6.9),(-12.8,7.2)],(3,3,2)),([(x,voie(x)+3.6) for x in (9.8,13.,16.,19.,22.,26.)],(2,3,3)),
        ([(x,voie(x)+9.4) for x in (10.8,14.,17.,20.,23.,28.)],(3,2,3)))):
    q = city_parts()
    ruban(q,line,-2.,-.62,lambda x,d,o=.02+.012*k: sol(x,d)+o,'Asphalte')
    q.draw(f'Derrière la voie • rue {k+1}',0,0,0)
    r = Random(170+k)
    rangee(f'Derrière la voie • rang {k+1}',170+k,line,n=n,detail=1,l=(2.1,2.5),z=.1+.32*(k%2),magasins=.1,vides=.3,where=lambda x,d: d < 14.)


def atelier(q, w, l, h, n, m='Brique', toit='Verrière'):
    """A low workshop under a row of saw-tooth roofs, glazed towards the north."""
    q.block(0,0,(h-1.)/2,w,l,h+1.,m)
    e = w/n
    for k,f,span,y in cotes(q,w,l):
        b = max(2,round(span/.62))
        for i in range(b):
            u = (i+.5-b/2)*span/b
            arch(f,u,y-.012,.16*h,.4,.62*h,.09,'Grès',6)
            arch(f,u,y-.022,.18*h,.32,.56*h,.07,de.choice(('smoke','honey','cool','amber')),6)
            for t in (-.27,.29):
                pan(f,u+t*.32,y-.03,.18*h,.014,.5*h,'Acier')
            pan(f,u,y-.031,.43*h,.32,.014,'Acier')
        f.block(0,y,h-.03+.004*(k%2),span+.05,.07,.07,'Grès')
    for i in range(n):
        a, b = -w/2+i*e, -w/2+(i+1)*e
        q.face([(a,-l/2,h),(b,-l/2,h),(b-.12,-l/2,h+.46)],m)
        dalle(q,[(a-.03,-l/2-.05,h-.01),(b-.12,-l/2-.05,h+.45),(a-.03,l/2+.05,h-.01),(b-.12,l/2+.05,h+.45)],'Tuile brune',.04)
        q.face([(b,-l/2,h),(b,l/2,h),(b-.12,l/2,h+.46),(b-.12,-l/2,h+.46)],toit)
        for j in range(5):
            v = (j-2)*l/5
            q.tube((b+.012,v,h),(b-.108,v,h+.46),.011,'Acier',n=3)

p = city_parts()
for s,t,w,n,m in ((-9.2,20.7,3.6,4,'Brique'),(-13.6,20.9,3.2,3,'Brique claire'),(-18.6,21.2,4.,4,'Brique')):
    x, d = place(s,t)
    if plots.fits(x,d,w,2.5,radians(-20)):
        plots.reserve(x,d,w+.3,2.8,radians(-20),fixed=True)
        atelier(Piece(p,x,d,0,radians(-20)),w,2.4,1.02,n,m)
p.draw('Ateliers',0,0,0)


group('14  •  Tramways')


def tram(q, n=5):
    """A low-floor tram: short modules, dark window bands, a pantograph. It has no lettering."""
    l, w = 1.04, .4
    lon = n*(l+.06)
    for i in range(n):
        u = (i-(n-1)/2)*(l+.06)
        nez = -1 if i == 0 else 1 if i == n-1 else 0

        def coupe(z, o=0., e=0.):
            a, b = l/2-o, w/2-o
            pts = [(-a,-b),(a,-b),(a,b),(-a,b)] if not nez else [(-a,-b),(a-.2,-b),(a-.02-e,-b+.13),(a-.02-e,b-.13),(a-.2,b),(-a,b)]
            return [(u+(x if nez >= 0 else -x),y,z) for x,y in (pts if nez >= 0 else pts[::-1])]
        rings(q,[coupe(.045,.02),coupe(.075),coupe(.2)],'Vert tram')
        rings(q,[coupe(.2),coupe(.255)],'Blanc tram',False)
        rings(q,[coupe(.255,.004),coupe(.455,.012,.05)],'smoke',False)
        rings(q,[coupe(.455,.0,.05),coupe(.52,.0,.07),coupe(.56,.05,.1)],'Blanc tram')
        q.block(u,0,.585,.62*l,.6*w,.06,'Acier' if i%2 else 'Volet gris')
        if i < n-1:
            q.block(u+l/2+.03,0,.29,.08,.86*w,.44,'Fonte')
        for k in (-1,1):
            f = Piece(q,u,0,0,0 if k < 0 else pi)
            for j in range(3):
                x = (j-1)*.29+.005
                if i%2 and j == 1:
                    pan(f,x,-w/2-.008,.075,.25,.39,'Vert tram')
                    for o in (-.058,.058):
                        pan(f,x+o,-w/2-.016,.11,.095,.33,'honey')
                else:
                    pan(f,x,-w/2-.006,.27,.25,.165,'honey' if (i+j)%3 else 'amber')
            pan(f,0,-w/2-.004,.205,l-.24,.02,'Vert tram')
        if nez:
            f = Piece(q,u+nez*(l/2-.02),0,0,nez*pi/2)
            for o in (-.1,.1):
                pan(f,o,-.012,.13,.05,.035,'Lampe' if nez > 0 else 'Feu rouge')
    # Pantograph up to the wire.
    for a,b in (((.0,.62),(.17,.8)),((.17,.8),(-.02,1.005))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.012,'Acier',n=4)
    q.tube((-.02,-.13,1.01),(-.02,.13,1.01),.011,'Acier',n=4)
    return lon


FIL = 1.055
p = city_parts()
for s,o,a in ((-1.6,-.42,0.),(13.6,.42,pi),(-24.,.42,pi)):
    x, d = place(s,.25+o)
    tram(Piece(p,x,d,.028,radians(-20)+a))
for o in (-.42,.42):
    p.tube((*place(-34.,.25+o),FIL),(*place(34.,.25+o),FIL),.006,'Câble',n=3)
poteaux = [s for s in range(-31,34,5)]
for s in poteaux:
    for t in (-1.2,1.7):
        x, d = place(s,t)
        p.vertical(x,d,0,1.36,.028,'Fonte',.018,n=6)
        lathe(p,x,d,[(1.35,.02),(1.39,.036),(1.43,.01)],'Fonte',6)
    p.tube((*place(s,-1.2),1.27),(*place(s,1.7),1.27),.007,'Câble',n=3)
    for o in (-.42,.42):
        p.tube((*place(s,.25+o),1.27),(*place(s,.25+o),FIL),.005,'Câble',n=3)


def abri(q, l=1.7):
    """A tram stop: a glass wall and a flat roof."""
    q.block(0,0,.035,l+.5,.56,.07,'Granit')
    for u in (-.5*l,0.,.5*l):
        q.vertical(u,.16,.05,.66,.016,'Acier',n=5)
        q.tube((u,.16,.65),(u,-.16,.7),.013,'Acier',n=4)
    dalle(q,[(-.56*l,-.22,.7),(.56*l,-.22,.7),(-.56*l,.24,.66),(.56*l,.24,.66)],'Vert tram',.025)
    for u in (-.25*l,.25*l):
        pan(q,u,.15,.14,.44*l,.42,'Verrière')
    q.block(0,.06,.17,.7*l,.12,.03,'Bois')
    for u in (-.3*l,.3*l):
        q.block(u,.06,.11,.03,.09,.1,'Acier')


abri(Piece(p,*place(.9,1.42),.016,radians(-20)))
abri(Piece(p,*place(-.4,-1.02),.016,radians(160)))
p.draw('Tramways',0,0,0)


group('15  •  Marché et cafés')


def parasol(p, x, d, z, r, m, turn):
    """A parasol over a table with four chairs."""
    q = Piece(p,x,d,z,turn)
    q.vertical(0,0,0,.56,.012,'joinery',n=5)
    bord, haut = [(r*cos(k*pi/4),r*sin(k*pi/4),.45) for k in range(8)], (0.,0.,.62)
    for k in range(8):
        a, b = bord[k], bord[(k+1)%8]
        q.face([a,b,haut],m)
        q.face([b,a,(0.,0.,.6)],m)
        q.face([(*a[:2],.415),(*b[:2],.415),b,a],m)
    lathe(q,0,0,[(.15,.1),(.165,.1)],'joinery',8)
    for k in range(4):
        a = (k+.5)*pi/2
        x, y = .19*cos(a), .19*sin(a)
        q.block(x,y,.085,.07,.07,.014,'Bois')
        for u,v in ((-.028,-.028),(.028,-.028),(-.028,.028),(.028,.028)):
            q.vertical(x+u,y+v,0,.08,.006,'Acier',n=3)
        q.block(x+.036*cos(a),y+.036*sin(a),.135,.02+.05*abs(sin(a)),.02+.05*abs(cos(a)),.07,'Bois')


def etal(p, x, d, z, turn, m, l=1.15):
    """A market stall: striped canvas over crates of fruit, vegetables and flowers."""
    q = Piece(p,x,d,z,turn)
    for u in (-.48*l,.48*l):
        for v,h in ((-.3,.52),(.3,.6)):
            q.vertical(u,v,0,h,.012,'Bois',n=4)
    n = 7
    for i in range(n):
        a, b = (i/n-.5)*1.06*l, ((i+1)/n-.5)*1.06*l
        c = m if i%2 == 0 else 'Toile crème'
        for v0,h0,v1,h1 in ((-.42,.5,-.02,.7),(-.02,.7,.36,.58)):
            dalle(q,[(a,v0,h0),(b,v0,h0),(a,v1,h1),(b,v1,h1)],c,.012)
        q.face([(a,-.424,.43),(b,-.424,.43),(b,-.424,.508),(a,-.424,.508)],c)
    q.block(0,-.12,.13,.94*l,.38,.02,'Bois')
    q.face([(-.47*l,-.312,.0),(.47*l,-.312,.0),(.47*l,-.312,.122),(-.47*l,-.312,.122)],'Toile crème')
    for i in range(6):
        for j in range(2):
            u, v = (i-2.5)*.155*l, -.21+.17*j
            q.block(u,v,.165,.13*l,.14,.05,'Bois gris')
            q.block(u,v,.196+.004*((i+j)%2),.11*l,.12,.03,de.choice(('d9502f','e8a32e','7fa044','b8344a','e9d060','6b8f3d','f0e3c8','c97b3a','8b3a5c')))


p = city_parts()
toiles = ('Toile rouge','Toile verte','Toile jaune','Toile bleue')
marche = []
for i in range(5):
    for t,a in ((9.15,-20.),(10.75,-20.)):
        s = -3.55+1.42*i
        if t > 10. and s > -2.6:
            continue
        marche.append((s,t))
        etal(p,*place(s,t),.03,radians(a)+de.uniform(-.05,.05),toiles[(i+(t > 10))%4])
for i in range(3):
    marche.append((-6.6,6.6+1.5*i))
    etal(p,*place(-6.2,6.8+1.5*i),.02,radians(20),toiles[(i+2)%4])
p.draw('Marché',0,0,0)
terrasses = []
p = city_parts()
for x,d in ((-1.05,-47.6),(1.,-48.3),(-1.05,-50.4),(1.02,-51.7),(-1.02,-54.2),(1.02,-55.),(1.,-58.6),(-1.,-60.6)):
    parasol(p,x,d,.02,.3,de.choice(toiles+('Toile crème',)),de.uniform(0,1.5))
    terrasses.append((x,d))
for s0,s1,t in ((-12.,-6.2,13.1),(-10.6,-6.6,11.7),(7.6,14.,1.95),(4.6,8.4,11.5)):
    s = s0
    while s < s1:
        x, d = place(s,t+de.uniform(-.1,.1))
        if plots.fits(x,d,.6,.6):
            parasol(p,x,d,.02,.33,de.choice(toiles+('Toile crème','Toile crème')),de.uniform(0,1.5))
            terrasses.append((x,d))
        s += de.uniform(.78,.95)
p.draw('Terrasses',0,0,0)


# --- Railway and park --------------------------------------------------------------------------------------------------
group('16  •  Gare du Clapier')
VOIES = (-.36,.36)
ligne_fer = [(x,voie(x)) for x in [-29.+1.5*i for i in range(40)]]
p = city_parts()
ruban(p,ligne_fer,-.95,.95,.03,'Ballast')
for o in VOIES:
    for k in (-1,1):
        ruban(p,ligne_fer,o+.095*k-.013,o+.095*k+.013,.072,'Rail')
for i in range(250):
    x = -29.+.232*i
    if abs(x) < lens.reach(voie(x)):
        a = atan2(voie(x+.1)-voie(x-.1),.2)
        for o in VOIES:
            Piece(p,x-o*sin(a),voie(x)+o*cos(a),0,a).block(0,0,.045,.075,.34,.03,'Bois gris')
p.draw('Voie ferrée',0,0,0)


def quai(x0, x1, a, b):
    """A platform along the track between two offsets."""
    return [(x0+(x1-x0)*i/6,voie(x0+(x1-x0)*i/6)) for i in range(7)], a, b


p = city_parts()
for x0,x1,a,b in ((-10.5,-.6,-1.95,-.66),(-9.5,-1.2,.66,1.35)):
    line, a, b = quai(x0,x1,a,b)
    ruban(p,line,a,b,.17,'Dalles')
    ruban(p,line,(b-.09) if b < 0 else a+.02,(b-.02) if b < 0 else a+.09,.176,'Marque')
    for (x,d),(u,v) in zip(line,line[1:]):
        for o in (a,b):
            p.face([(x,d+o,-.05),(u,v+o,-.05),(u,v+o,.17),(x,d+o,.17)],'Granit')


def gare(q):
    """The small station: a middle part with a gable clock and two low wings, clay tiles on broad eaves."""
    q.block(0,0,.4,3.3,1.05,1.8,'Crépi sable')
    q.block(0,-.04,.62,1.3,1.25,2.24,'Crépi sable')
    croupe(q,3.3,1.05,1.3,.34,'Tuile',.12)
    deux_pans(Piece(q,0,-.04,0,pi/2),1.25,1.3,1.74,.42,'Tuile','Crépi sable',.12)
    f = Piece(q,0,0,0,0)
    for i,u in enumerate((-1.36,-.92,.92,1.36)):
        arch(f,u,-.537,.0,.29,.86,.12,'Brique',8)
        arch(f,u,-.547,.0 if i in (1,2) else .24,.21,.8 if i in (1,2) else .56,.09,('honey','Porte','Porte','amber')[i],8)
    for u in (-.42,0.,.42):
        arch(f,u,-.677,.0,.33,.92,.15,'Brique',8)
        arch(f,u,-.687,.0,.25,.86,.115,('honey','amber','honey')[round(u/.42)+1],8)
        croisee(f,u,-.665,1.14,.2,.4,'Brique')
    f.face([(.15*cos(a),-.79,1.92+.15*sin(a)) for a in (i*pi/9 for i in range(18))],'opal')
    archivolt(f,0,-.8,1.92,.15,.15,.03,.02,'Fonte',14,0,2*pi)
    f.tube((0,-.802,1.92),(0,-.802,2.03),.009,'Fonte',n=3)
    f.tube((0,-.802,1.92),(.08,-.802,1.95),.01,'Fonte',n=3)
    f.block(0,-.55,.05,3.36,.06,.12,'Granit')
    f.block(0,-.55,1.22,3.36,.05,.05,'Brique')
    r = Piece(q,0,0,0,pi/2)
    for u in (-.25,.25):
        croisee(r,u,-1.65,.3,.2,.5,'Brique')
    for u in (-1.1,1.15):
        souche(q,u,.2,1.4,1.95,2,'Brique')


GARE = -5.6, -5.05
gare(Piece(p,*GARE,0,.02,1.04))
# A glass roof on iron columns beside each track.
for x0,x1,o in ((-4.9,-1.3,-1.25),(-8.4,-3.2,1.02)):
    n = 5
    for i in range(n+1):
        x = x0+(x1-x0)*i/n
        p.vertical(x,voie(x)+o,.16,.92,.024,'Fonte',.018,n=6)
        for k in (-1,1):
            p.tube((x,voie(x)+o,.78),(x,voie(x)+o+k*.3,.95),.012,'Fonte',n=4)
    d = voie(x0)+o
    dalle(p,[(x0-.2,d-.42,1.01),(x1+.2,d-.42,1.01),(x0-.2,d,.93),(x1+.2,d,.93)],'Zinc',.02)
    dalle(p,[(x0-.2,d,.93),(x1+.2,d,.93),(x0-.2,d+.42,1.01),(x1+.2,d+.42,1.01)],'Zinc',.02)
plots.reserve(*GARE,3.8,1.8,0,fixed=True)
# Masts and contact wires.
for i,x in enumerate((-24.5,-18.5,-12.5,-.1,5.4,10.6,15.6,20.4)):
    a = atan2(voie(x+.1)-voie(x-.1),.2)
    q = Piece(p,x,voie(x),0,a)
    for k in (-1,1):
        q.vertical(0,k*.92,0,1.5,.03,'Volet gris',.022,n=5)
        q.tube((0,k*.92,1.32),(0,k*.3,1.28),.012,'Volet gris',n=4)
        q.tube((0,k*.92,1.48),(0,k*.36,1.3),.009,'Volet gris',n=3)
        q.tube((0,k*.36,1.28),(0,k*.36,1.12),.008,'Volet gris',n=3)
for o in VOIES:
    for h,r in ((1.12,.006),(1.27,.007)):
        for (x,d),(u,v) in zip(ligne_fer[::2],ligne_fer[2::2]):
            p.tube((x,d+o,h),(u,v+o,h),r,'Câble',n=3)


def automotrice(p, x, o, sens, n=3, z=.07):
    """A regional train on the curved track. Its colours belong to no company."""
    l, w = 2.05, .42
    for i in range(n):
        u = x+sens*i*(l+.07)
        a = atan2(voie(u+.4)-voie(u-.4),.8)
        q = Piece(p,u-o*sin(a),voie(u)+o*cos(a),z,a)
        nez = -sens if i == 0 else sens if i == n-1 else 0

        def coupe(h, e=0., o=0.):
            a, b = l/2, w/2-o
            if not nez:
                return [(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)]
            pts = [(-a,-b),(a-.34,-b),(a-e,-b+.1),(a-e,b-.1),(a-.34,b),(-a,b)]
            return [(k if nez > 0 else -k,v,h) for k,v in (pts if nez > 0 else pts[::-1])]
        rings(q,[coupe(.05),coupe(.2,.0)],'Bleu train')
        rings(q,[coupe(.2,.0),coupe(.31,.02)],'Gris train',False)
        rings(q,[coupe(.31,.02),coupe(.47,.16)],'smoke',False)
        rings(q,[coupe(.47,.16),coupe(.56,.24),coupe(.61,.34,.05)],'Gris train')
        for k in (-1,1):
            f = Piece(q,0,0,0,0 if k < 0 else pi)
            for j in range(6):
                pan(f,(j-2.5)*.25,-w/2-.008,.325,.21,.13,'honey' if (i*2+j)%3 else 'amber')
            for e in (-.42,.42):
                pan(f,e,-w/2-.013,.08,.2,.39,'Vert tram' if j%2 else 'Bleu train')
                pan(f,e,-w/2-.02,.27,.13,.17,'honey')
        if nez:
            f = Piece(q,nez*(l/2+.004),0,0,nez*pi/2)
            for e in (-.09,.09):
                pan(f,e,-.006,.13,.045,.035,'Lampe' if nez == sens else 'Feu rouge')
        q.block(0,0,.64,.9,.24,.06,'Volet gris')
    return q


automotrice(p,1.2,VOIES[1],1)
p.draw('Gare du Clapier',0,0,0)


group('17  •  Parc du musée')
PARC = -13.2, 9.6


def mur(x):
    """Depth of the retaining wall in front of the pit yard."""
    return PUITS[1]-3.95/cos(PUITS[2])+(x-PUITS[0])*tan(PUITS[2])


def gazon(i, j):
    x = PARC[0]+(PARC[1]-PARC[0])*i/46
    a, b = voie(x)+1.62, mur(x)+.3
    d = a+(b-a)*j/12
    return xyz(x,d,sol(x,d)+.02)


grid_mesh('Road bed',46,12,gazon,'Pelouse')
p = city_parts()


def allee(points, w=.3, m='Gravier', z=.045):
    ruban(p,points,-w/2,w/2,lambda x,d: sol(x,d)+z,m)


def courbe(*points, n=5):
    """A smooth path through the points."""
    out = []
    for i in range(len(points)-1):
        a, b, c, e = points[max(0,i-1)], points[i], points[i+1], points[min(len(points)-1,i+2)]
        for t in (k/n for k in range(n)):
            out.append(tuple(.5*(2*q+(r-o)*t+(2*o-5*q+4*r-s)*t*t+(3*q-o-3*r+s)*t**3) for o,q,r,s in zip(a,b,c,e)))
    return out+[points[-1]]


allee(courbe((-13.,1.2),(-10.,.6),(-7.4,1.5),(-4.6,.9),(-1.6,1.6),(1.6,1.1),(4.6,1.9),(8.6,1.4)),.34)
allee(courbe((-1.6,1.6),(-1.3,2.6),(-.8,3.4),(-.7,4.)),.5,'Dalles',.052)
allee(courbe((-7.4,1.5),(-7.,3.),(-4.6,3.5),(-.9,3.2)),.26,z=.048)
allee(courbe((4.6,1.9),(4.,3.4),(1.6,3.7),(-.8,3.3)),.26,z=.049)
allee(courbe((-1.6,1.6),(-1.4,.4),(-1.3,-.6)),.42,'Dalles',.054)
# The settling basin of the mine is a pond now.
q = Piece(p,-9.6,3.,sol(-9.6,3.),.1)
lathe(q,0,0,[(-.1,1.5),(.07,1.5),(.075,1.36),(.03,1.33)],'Granit',28,stretch=.52,caps=False)
q.add([(1.36*cos(k*pi/14),.707*sin(k*pi/14),.045) for k in range(28)],[tuple(range(28))],'Bassin')


def memorial(q):
    """The memorial to the miners: a figure with pick and lamp before a stone slab."""
    q.block(0,0,.05,1.5,.8,.12,'Granit')
    q.block(0,.12,.62,.92,.16,1.1,'Pierre claire')
    q.block(0,.12,1.19,1.02,.2,.05,'Granit')
    q.block(0,-.12,.2,.34,.3,.24,'Granit')
    lathe(q,0,-.12,[(.32,.07),(.5,.06),(.68,.085),(.78,.05),(.8,.045),(.84,.06),(.91,.045),(.93,.065),(.96,.04)],'Bronze noir',8)
    q.tube((.07,-.14,.74),(.17,-.2,.56),.022,'Bronze noir',n=5)
    q.tube((-.07,-.14,.74),(-.15,-.22,.62),.022,'Bronze noir',n=5)
    q.tube((-.15,-.23,.36),(-.15,-.21,.86),.011,'Bronze noir',n=4)
    q.tube((-.24,-.22,.84),(-.06,-.22,.86),.013,'Bronze noir',.004,n=4)
    lathe(q,.17,-.2,[(.46,.024),(.54,.024),(.57,.008)],'Lampe',6)


MEMORIAL = 2.6, 2.5
memorial(Piece(p,*MEMORIAL,sol(*MEMORIAL),.1))
for x,d,a in ((-6.2,2.1,.2),(-3.2,2.2,-.1),(.4,2.2,.2),(6.4,2.6,0.),(-11.4,1.6,.1),(-4.2,.3,3.2),(3.2,.6,3.)):
    q = Piece(p,x,d,sol(x,d)+.02,a)
    q.block(0,0,.1,.42,.12,.022,'Bois')
    q.block(0,.065,.18,.42,.02,.09,'Bois')
    for u in (-.16,.16):
        q.block(u,0,.05,.025,.1,.1,'Fonte')
p.draw('Parc Couriot',0,0,0)
plots.reserve(-9.6,3.,3.3,1.9,.1,fixed=True)
plots.reserve(*MEMORIAL,1.8,1.2,.1,fixed=True)


# --- The Couriot colliery ------------------------------------------------------------------------------------------------
group('18  •  Puits Couriot')
CARREAU = [(-9.4,-3.95),(10.9,-3.95),(10.9,8.7),(-9.4,8.7)]
p = city_parts()
aplat(p,[fosse(u,v+.05*(v < 0)) for u,v in CARREAU],COUR,'Cour',.3)
q = Piece(p,*fosse(.75,-3.95),0,PUITS[2])
q.block(0,.13,(COUR-.4)/2,20.34,.26,COUR+.4,'Mur houiller')
q.block(0,.11,COUR+.035,20.4,.36,.09,'Granit')
for i in range(14):
    u = -9.6+1.48*i
    if not -1.7 < u < .9 and abs(u-3.) > .8:
        q.block(u,-.05,(COUR-.4)/2,.2,.12,COUR+.3,'Mur houiller')
        q.block(u,-.05,COUR-.07,.24,.16,.06,'Granit')
# The steps from the park, and the mouth of the visitors' gallery.
perron(Piece(q,0,0,.4),-.45,-1.46,1.5,9,.162,.105)
for u in (-1.28,.38):
    for a,b,m in ((.07,0.,'Mur houiller'),(.1,.06,'Granit')):
        dalle(q,[(u-a,-1.52,-.1 if not b else .66),(u+a,-1.52,-.1 if not b else .66),(u-a,.02,-.1 if not b else 1.62),(u+a,.02,-.1 if not b else 1.62)],m,.06) if b else q.add(
            [(u+i*a,v,z) for v,z in ((-1.5,-.1),(-1.5,.67),(0.,1.63),(0.,-.1)) for i in (-1,1)],[(0,1,3,2),(2,3,5,4),(0,2,4,6),(1,7,5,3)],m)
arch(q,3.,-.012,.3,1.02,.86,.5,'Granit',12)
arch(q,3.,-.024,.3,.78,.72,.38,'Fonte',12)
archivolt(q,3.,-.12,.65,.42,.42,.12,.12,'Granit',12)
for u in (2.52,3.48):
    q.block(u,-.05,.44,.12,.1,.5,'Granit')
q.block(3.,-.028,.94,.12,.012,.1,'Lampe')


def garde_corps(q, a, b, z, h=.3, m='Acier noir', n=None):
    """A railing between two points of the same height."""
    n = n or max(1,round(hypot(b[0]-a[0],b[1]-a[1])/.34))
    for i in range(n+1):
        q.vertical(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,z,z+h,.012,m,n=4)
    for k,r in ((.52,.007),(1.,.0105)):
        q.tube((*a,z+k*h),(*b,z+k*h),r,m,n=4)


garde_corps(q,(-10.1,.12),(-1.3,.12),COUR+.08)
garde_corps(q,(.4,.12),(10.1,.12),COUR+.08)
p.draw('Carreau',0,0,0)


def poutrelle(q, a, b, r, m='Acier noir'):
    """A rolled section, drawn as a square bar."""
    q.tube(a,b,r,m,n=4)


def molette(q, u, v, z, r):
    """One of the two big wheels: a grooved rim, twelve pairs of spokes, a hub in its bearings."""
    n = 32
    for a,b,y0,y1 in ((r-.075,r,-.045,.045),):
        for i in range(n):
            s, t = 2*pi*i/n, 2*pi*(i+1)/n
            p0, p1, p2, p3 = ((k*cos(w),k*sin(w)) for w,k in ((s,a),(s,b),(t,b),(t,a)))
            q.face([(u+p0[0],v+y0,z+p0[1]),(u+p1[0],v+y0,z+p1[1]),(u+p2[0],v+y0,z+p2[1]),(u+p3[0],v+y0,z+p3[1])],'Acier noir')
            q.face([(u+p3[0],v+y1,z+p3[1]),(u+p2[0],v+y1,z+p2[1]),(u+p1[0],v+y1,z+p1[1]),(u+p0[0],v+y1,z+p0[1])],'Acier noir')
            q.face([(u+p1[0],v+y0,z+p1[1]),(u+p1[0],v+y1,z+p1[1]),(u+p2[0],v+y1,z+p2[1]),(u+p2[0],v+y0,z+p2[1])],'Fonte')
            q.face([(u+p0[0],v+y1,z+p0[1]),(u+p0[0],v+y0,z+p0[1]),(u+p3[0],v+y0,z+p3[1]),(u+p3[0],v+y1,z+p3[1])],'Fonte')
    for i in range(12):
        a = i*pi/6+.13
        k = -1 if i%2 else 1
        q.tube((u+.07*cos(a),v+.06*k,z+.07*sin(a)),(u+(r-.06)*cos(a),v+.012*k,z+(r-.06)*sin(a)),.0135,'Acier noir',n=4)
    q.tube((u,v-.12,z),(u,v+.12,z),.1,'Acier',n=12)
    q.tube((u,v-.24,z),(u,v+.24,z),.045,'Fonte',n=8)


PLATE, FAITE = 4.8, 6.52
ROUES = ((.3,-.26,5.64,.72),(1.05,.26,5.64,.72))
TREUIL = 6.15


def chevalement(q):
    """The headframe of 1914: a lattice tower over the shaft, two wheels, a raking strut towards the winding engine."""
    def pied(su, sv, z):
        k = z/PLATE
        return su*(.66-.15*k), sv*(.54-.1*k), z
    etages = [PLATE*i/8 for i in range(9)]
    for su in (-1,1):
        for sv in (-1,1):
            u, v, _ = pied(su,sv,0.)
            q.block(u,v,.06,.26,.26,.14,'Granit')
            poutrelle(q,pied(su,sv,.1),pied(su,sv,PLATE),.064)
    # Horizontals and crossed diagonals on all four sides. The second diagonal of each pair lies farther in.
    for (a,b),(c,e) in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
        for i,(z0,z1) in enumerate(zip(etages,etages[1:])):
            if i:
                poutrelle(q,pied(a,b,z0),pied(c,e,z0),.036)
            if i == 0 and b == e:
                continue   # the tubs come out here
            poutrelle(q,pied(a,b,z0+.02),pied(c,e,z1-.02),.0215,'Acier')
            f, g = pied(c,e,z0+.02), pied(a,b,z1-.02)
            q.tube((.95*f[0],.95*f[1],f[2]),(.95*g[0],.95*g[1],g[2]),.0185,'Acier',n=5)
    # The stairs climb beside the tower in short flights, from the deck at the shaft to the wheels.
    vols, z0 = 7, 1.32
    dz = (PLATE+.12-z0)/vols
    for i in range(vols):
        a, b, v = (-1.26,-.8,-.15) if i%2 == 0 else (-.8,-1.26,.09)
        z = z0+dz*i
        for o in (-.095,.095):
            q.tube((a,v+o,z),(b,v+o,z+dz),.014,'Acier noir',n=4)
            q.tube((a,v+o,z+.2),(b,v+o,z+dz+.2),.0085,'Acier noir',n=3)
        for j in range(7):
            t = (j+.5)/7
            q.block(a+(b-a)*t,v,z+dz*t+.012,.062,.18,.012,'Acier')
        if i < vols-1:
            k = 1 if b > a else -1
            q.block(b+k*.09,-.03,z+dz,.2,.46,.024,'Acier noir')
            garde_corps(q,(b+k*.18,-.25),(b+k*.18,.19),z+dz,.22,n=2)
            if k < 0:
                poutrelle(q,(-1.42,-.03,z+dz),(-.6,-.03,z+dz-.1),.018,'Acier')
    for v in (-.26,.2):
        poutrelle(q,(-1.44,v,0),(-1.44,v,PLATE-.45),.026)
    # The platform of the wheels, longer towards the winding engine.
    for v in (-.46,.46):
        q.block(.55,v,PLATE+.05,2.5,.07,.13,'Acier noir')
        poutrelle(q,(-.5,v*.96,PLATE-.6),(-.66,v,PLATE),.022)
        poutrelle(q,(.52,v*.96,PLATE-.85),(1.72,v,PLATE),.028)
    for u in (-.66,-.1,.62,1.24,1.76):
        q.block(u,0,PLATE+.045,.07,.92,.1,'Acier noir')
    q.block(.55,-.62,PLATE+.115,2.62,.3,.02,'Acier')
    q.block(.55,.62,PLATE+.115,2.62,.3,.02,'Acier')
    for u in (-.7,1.8):
        q.block(u,0,PLATE+.112,.22,.94,.02,'Acier')
    c = PLATE+.125
    for a,b in (((-.79,-.75),(1.89,-.75)),((1.89,-.75),(1.89,.75)),((1.89,.75),(-.79,.75)),((-.79,.75),(-.79,-.75))):
        garde_corps(q,a,b,c,.27)
    for u,v,z,r in ROUES:
        molette(q,u,v,z,r)
        for k in (-1,1):
            for s in (-1,1):
                poutrelle(q,(u+s*.27,v+k*.187,PLATE+.12),(u+s*.05,v+k*.187,z-.03),.03)
            q.block(u,v+k*.187,(PLATE+z)/2+.06,.24,.035,.05,'Acier noir')
            q.block(u,v+k*.185,z+.02,.19,.075,.13,'Acier')
    # An open gantry for lifting the wheels.
    haut = FAITE
    for u in (-.6,.65,1.72):
        for v in (-.5,.5):
            poutrelle(q,(u,v,PLATE+.1),(u,.86*v,haut),.027)
        poutrelle(q,(u,-.43,haut),(u,.43,haut),.031)
    for v in (-.43,.43):
        poutrelle(q,(-.72,v,haut+.04),(1.84,v,haut+.04),.036)
        for a,b in ((-.6,.65),(.65,1.72)):
            m = (a+b)/2
            poutrelle(q,(a,1.03*v,haut-.42),(m-.14,v,haut+.02),.017,'Acier')
            poutrelle(q,(b,1.03*v,haut-.42),(m+.14,v,haut+.02),.017,'Acier')
    q.block(.55,0,haut+.02,2.62,.08,.1,'Acier')
    # The raking strut: two lattice legs that spread towards the ground.
    def bras(sv, t, bord):
        u, z = 1.66+(4.02-1.66)*t, PLATE*(1-t)
        n = (.905,.425)
        return u+bord*.15*n[0], sv*(.44+.42*t), z+bord*.15*n[1]
    for sv in (-1,1):
        for bord in (-1,1):
            poutrelle(q,bras(sv,0.,bord),bras(sv,1.,bord),.046)
        for i in range(12):
            a, b = i/12, (i+1)/12
            k = 1 if i%2 else -1
            poutrelle(q,bras(sv,a,k),bras(sv,b,-k),.017,'Acier')
            if i:
                poutrelle(q,bras(sv,a,-.94),bras(sv,a,.94),.0145,'Acier')
        u, v, _ = bras(sv,1.,0)
        q.block(u,v,.07,.56,.3,.18,'Granit')
    for i in range(1,8):
        a, b = bras(-1,i/8,-.98), bras(1,i/8,-.98)
        poutrelle(q,a,b,.027)
        c, e = bras(-1,(i-1)/8+.01,-.9), bras(1,(i-1)/8+.01,-.9)
        poutrelle(q,c,b,.0165,'Acier')
        q.tube((e[0]-.03,e[1],e[2]),(a[0]-.03,a[1],a[2]),.0145,'Acier',n=5)
    # Ropes: down the shaft, and over the wheels to the winding engine.
    for k,(u,v,z,r) in enumerate(ROUES):
        q.tube((u-r,v,.3),(u-r,v,z),.0125,'Câble',n=5)
        fin = (TREUIL,1.62+.26*k)
        w = atan2(fin[1]-z,fin[0]-u)+acos(r/hypot(fin[0]-u,fin[1]-z))
        q.tube((u+r*cos(w),v,z+r*sin(w)),(fin[0]+.2,v,fin[1]-.1),.0125,'Câble',n=5)
        cage = 1.62 if k else .34
        q.block(u-r,v,cage+.32,.3,.34,.64,'Acier')
        pan(q,u-r+.004,v-.176,cage+.07,.22,.46,'Fonte')
        q.tube((u-r,v,cage+.62),(u-r,v,cage+.86),.03,'Acier noir',.01,n=5)
    # Headgear lamps and a lightning rod.
    q.vertical(1.72,0,haut+.05,haut+.36,.012,'Fonte',.004,n=4)
    for u in (-.6,1.72):
        q.block(u,-.44,haut-.07,.07,.07,.06,'Lampe')


p = city_parts()
q = Piece(p,*PUITS[:2],COUR,PUITS[2])
chevalement(q)
p.draw('Chevalement',0,0,0)


def verriere(f, u, y, z, w, h, *, cadre='Crépi sable', verre=None, vetements=False):
    """A tall arched window with thin steel bars. Behind some the clothes of the miners hang from the ceiling."""
    arch(f,u,y-.012,z-.04,w+.12,h+.1,.3*w+.04,cadre,8)
    arch(f,u,y-.022,z,w,h,.3*w,verre or de.choice(('smoke','cool','Verrière','honey','cool')),8)
    if vetements:
        for i in range(4):
            x, t = u+(i-1.5)*.23*w, z+h*(.44+.14*((i*7+round(10*u))%3))
            q0, m = .085*w+.012, de.choice(('Bleu de travail','443b3a','6b5a48','3f4a55','8a7a66'))
            f.face([(x-q0,y-.0265,t),(x+q0,y-.0265,t),(x+.8*q0,y-.0265,t+.17*h),(x+1.5*q0,y-.0265,t+.12*h),(x+.4*q0,y-.0265,t+.25*h),(x-.4*q0,y-.0265,t+.25*h),(x-1.5*q0,y-.0265,t+.12*h),(x-.8*q0,y-.0265,t+.17*h)],m)
            pan(f,x,y-.0262,t+.25*h,.009,max(.02,h*.93-(t-z)-.25*h),'Fonte')
    for t in (-.19,.17):
        pan(f,u+t*w,y-.031,z,.014,h-.05*w,'Acier noir')
    for t in (.29,.56,.8):
        pan(f,u,y-.032,z+t*h*.96,w,.013,'Acier noir')


def halle(q, w, l, h, rise, *, m='Brique', cadre='Crépi sable', toit='Tuile vieille', bas=.3, trame=.66, lanterne=0., verre=None, vetements=False, portes=(), coins=()):
    """A brick hall with tall arched windows between pilasters. Its gables rise a little above the roof."""
    q.block(0,0,(h-.4)/2,w,l,h+.4,m)
    for k,f,span,y in cotes(q,w,l,coins):
        n = max(1,round((span-.2)/trame))
        e = (span-.22)/n
        for i in range(n):
            u = (i+.5-n/2)*e
            if (k,i) in portes:
                arch(f,u,y-.012,0.,.66*e+.1,.5*h+.08,.2,cadre,8)
                arch(f,u,y-.022,0.,.66*e,.5*h,.17,'Porte',8)
                pan(f,u+.006,y-.03,0.,.014,.46*h,'Bois')
            else:
                verriere(f,u,y,bas,.6*e,h-bas-.26,cadre=cadre,verre=verre,vetements=vetements)
        for i in range(n+1):
            f.block((i-n/2)*e,y-.03,h/2-.02,.13,.06,h-.06,m)
        f.block(0,y-.01,.07,span+.05,.08,.14,'Granit')
        f.block(0,y-.03,h-.05,span+.1,.12,.08,cadre)
        if k%2:
            f.add([(-l/2-.1,y-.045,h-.02),(l/2+.1,y-.045,h-.02),(0.,y-.045,h+rise+.12),(-l/2-.1,y+.09,h-.02),(l/2+.1,y+.09,h-.02),(0.,y+.09,h+rise+.12)],[(0,1,2),(5,4,3),(1,4,5,2),(3,0,2,5)],m)
            for s in (-1,1):
                dalle(f,[(-l/2-.15,y-.09,h-.04),(0.,y-.09,h+rise+.12),(-l/2-.15,y+.13,h-.04),(0.,y+.13,h+rise+.12)] if s < 0 else [(0.,y-.09,h+rise+.12),(l/2+.15,y-.09,h-.04),
                        (0.,y+.13,h+rise+.12),(l/2+.15,y+.13,h-.04)],'Granit',.045)
            f.face([(.17*cos(a),y-.053,h+.36*rise+.17*sin(a)) for a in (i*pi/8 for i in range(16))],cadre)
            f.face([(.12*cos(a),y-.06,h+.36*rise+.12*sin(a)) for a in (i*pi/8 for i in range(16))],'smoke')
    deux_pans(q,w,l,h,rise,toit,m if coins else None,.12,'Zinc',(1,3))
    if lanterne:
        b, zb = .2*l, h+rise*.62
        q.block(0,0,zb+.12,lanterne*w,2*b,.34+.2*rise,'Acier')
        for k,f,span,y in cotes(q,lanterne*w,2*b):
            n = max(2,round(span/.3))
            for i in range(n):
                pan(f,(i+.5-n/2)*span/n,y-.01,zb+.1,span/n-.05,.15+.1*rise,('honey','cool','Verrière')[i%3])
        deux_pans(q,lanterne*w,2*b,zb+.29+.1*rise,.16,'Zinc','Acier',.07,'Zinc')


def treuil(q):
    """The hall of the winding engine. The ropes enter through two hooded slots high in its gable."""
    halle(q,3.3,2.3,1.62,.5,lanterne=.42,portes=((0,2),),cadre='Pierre claire')
    f = Piece(q,0,0,0,-pi/2)
    for k in range(2):
        v = (.26,-.26)[k]
        f.block(v,-1.65-.09,1.5+.26*k,.2,.2,.24,'Acier')
        pan(f,v,-1.65-.195,1.42+.26*k,.13,.15,'Fonte')
    q.block(-.4,-1.25-.24,.05,1.2,.4,.1,'Granit')


def lavabo(q):
    """The great washhouse of 1913. The clothes of the shift hang on chains below its ceiling."""
    halle(q,4.6,2.5,1.9,.46,m='Brique claire',cadre='Pierre claire',bas=.3,trame=.62,lanterne=.7,verre='Salle',vetements=True,toit='Tuile')
    q.block(1.5,-1.25-.3,.5,.9,.6,1.,'Brique claire')
    q.block(1.5,-1.25-.3,1.03,1.02,.72,.08,'Pierre claire')
    arch(q,1.5,-1.862,.0,.5,.8,.22,'Pierre claire',8)
    arch(q,1.5,-1.872,.0,.38,.72,.17,'Porte',8)


def passerelle(q, u0, u1, v, z, w=.5):
    """The covered steel gallery through which the miners walked from the washhouse to the shaft."""
    l, m = u1-u0, (u0+u1)/2
    q.block(m,v,z,l,w,.07,'Acier noir')
    q.block(m,v,z+.62,l+.06,w+.12,.05,'Zinc')
    q.block(m,v,z+.12,l,w-.02,.2,'Volet gris')
    q.block(m,v,z+.41,l,w-.05,.38,'smoke')
    n = max(2,round(l/.32))
    for i in range(n+1):
        u = u0+l*i/n
        for k in (-1,1):
            q.block(u,v+k*w/2,z+.31,.035,.04,.6,'Acier noir')
        if i < n:
            pan(q,u+l/n/2,v-w/2+.013,z+.25,l/n-.09,.3,('honey','cool','amber')[i%3])
            q.tube((u+.02,v-w/2-.012,z+.03),(u+l/n-.02,v-w/2-.012,z+.22),.011,'Acier noir',n=4)
    for i in range(1,max(2,round(l/1.4))):
        u = u0+l*i/max(2,round(l/1.4))
        for k in (-1,1):
            poutrelle(q,(u+.14*k,v-.16,0),(u+.05*k,v-.16,z),.03)
            poutrelle(q,(u+.14*k,v+.16,0),(u+.05*k,v+.16,z),.03)
        poutrelle(q,(u-.12,v-.165,.3),(u+.08,v-.165,z-.1),.016,'Acier')


def recette(q):
    """The upper landing at the shaft: tubs leave the cage on this deck and run to the sorting hall behind."""
    q.block(-.35,-.02,1.28,3.1,2.,.08,'Acier')
    for u in (-1.8,-.95,1.12):
        for v in (-.95,.92):
            poutrelle(q,(u,v,0),(u,v,1.25),.042)
        poutrelle(q,(u,-.95,.55),(u,.92,1.22),.018,'Acier')
    for a,b in ((-1.8,-.95),(-.95,1.12)):
        poutrelle(q,(a,-.955,1.14),((a+b)/2,-.955,.82),.017,'Acier')
        poutrelle(q,(b,-.955,1.14),((a+b)/2,-.955,.82),.017,'Acier')
    garde_corps(q,(-1.88,-1.),(1.18,-1.),1.32,.3)
    garde_corps(q,(1.18,-1.),(1.18,.96),1.32,.3)
    for u in (-1.62,-1.2):
        berline(q,u,-.72,1.33,0.)
    # A flight from the yard to the deck.
    for v in (.24,.62):
        q.tube((2.35,v,0),(1.2,v,1.3),.024,'Acier noir',n=4)
        q.tube((2.35,v,.3),(1.2,v,1.6),.0105,'Acier noir',n=4)
    for i in range(12):
        t = (i+.5)/12
        q.block(2.35-1.15*t,.43,1.3*t+.02,.09,.37,.014,'Acier')


def berline(q, u, v, z, turn, m='Acier', charge='Houille', k=1.):
    """A coal tub."""
    r = Piece(q,u,v,z,turn,k)
    rings(r,[[(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)] for a,b,h in ((.12,.075,.06),(.165,.105,.13),(.17,.11,.25))],m)
    rings(r,[[(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)] for a,b,h in ((.155,.095,.245),(.09,.05,.3),(.02,.015,.315))],charge,False)
    for a in (-.09,.09):
        for b in (-.085,.085):
            r.tube((a,b-.012,.045),(a,b+.012,.045),.042,'Fonte',n=8)
    r.block(0,0,.055,.36,.05,.025,'Fonte')


def wagon(q, u, v, z, turn):
    """A two-axle coal wagon of the main line."""
    r = Piece(q,u,v,z,turn)
    r.block(0,0,.3,1.06,.42,.36,'Rouille')
    for a in (-.53,-.27,0.,.27,.53):
        r.block(a,0,.3,.035,.46,.4,'Fonte')
    r.block(0,0,.485,.98,.36,.02,'Houille')
    rings(r,[[(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)] for a,b,h in ((.47,.17,.49),(.3,.09,.56),(.1,.02,.58))],'Houille',False)
    r.block(0,0,.1,1.16,.3,.05,'Fonte')
    for a in (-.34,.34):
        for b in (-.13,.13):
            r.tube((a,b-.015,.08),(a,b+.015,.08),.075,'Fonte',n=10)
    for a in (-.6,.6):
        for b in (-.11,.11):
            r.block(a,b,.12,.07,.05,.05,'Fonte')


def locomotive(q, u, v, z, turn):
    """A battery locomotive for the galleries."""
    r = Piece(q,u,v,z,turn)
    r.block(0,0,.17,.74,.26,.2,'Locomotive')
    r.block(-.06,0,.3,.42,.24,.08,'Acier')
    r.block(.25,0,.36,.2,.25,.2,'Locomotive')
    r.block(.25,0,.475,.25,.3,.025,'Acier noir')
    pan(r,.25,-.131,.31,.13,.11,'smoke')
    r.block(0,0,.07,.8,.2,.04,'Fonte')
    for a in (-.24,.24):
        for b in (-.11,.11):
            r.tube((a,b-.015,.06),(a,b+.015,.06),.058,'Fonte',n=9)
    for a in (-.376,.376):
        r.block(a,0,.2,.014,.07,.05,'Lampe')


p = city_parts()
q = Piece(p,*PUITS[:2],COUR,PUITS[2])
recette(q)
passerelle(q,-3.1,-1.9,-.3,1.32)
r = Piece(q,-5.45,-.35,0,0)
lavabo(r)
r = Piece(q,8.05,-.2,0,0)
treuil(r)
# The sorting hall behind the shaft, the power station, the lamp room and the offices.
halle(Piece(q,-.9,2.9,0,0),3.6,2.3,1.2,.42,toit='Tuile brune',bas=.3)
halle(Piece(q,-6.6,3.6,0,.04),3.9,2.4,1.5,.46,cadre='Pierre claire',toit='Ardoise claire')
halle(Piece(q,4.5,3.3,0,-.05),3.1,2.,1.15,.4,m='Brique claire',cadre='Pierre claire',toit='Tuile claire',bas=.36)
halle(Piece(q,8.9,3.8,0,.06),2.7,2.3,1.5,.46,cadre='Crépi sable',toit='Tuile vieille')
p.draw('Bâtiments du puits',0,0,0)
p = city_parts()
q = Piece(p,*PUITS[:2],COUR,PUITS[2])
# Tracks across the yard with a train of tubs, pit props, and coal wagons as in 1973.
for v in (-2.42,-3.):
    for k in (-1,1):
        q.block(.6,v+.075*k,.018,19.2,.022,.036,'Rail')
    for i in range(80):
        q.block(-8.9+.24*i,v,.008,.07,.26,.016,'Bois gris')
locomotive(q,5.3,-2.42,.03,0.)
for i in range(7):
    berline(q,4.66-.42*i,-2.42,.03,0.,k=1.12)
for i in range(3):
    berline(q,-4.3-.43*i,-3.,.03,0.,m='Rouille',charge=('Houille','Bois','Houille')[i],k=1.12)
for u,v in ((-3.9,1.7),(-5.15,1.7),(6.4,1.75)):
    wagon(q,u,v,.03,0.)
for k in (-1,1):
    q.block(.9,1.7+.09*k,.018,18.6,.022,.036,'Rail')
for u0,u1,v0,v1 in ((-9.1,-8.1,-1.7,5.6),(2.9,4.6,-1.,.9),(10.,10.7,-1.7,7.6)):
    aplat(q,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],.035,'Pelouse',.08)
for u,v,n in ((3.15,-1.62,5),(-1.6,-1.75,4)):
    for j in range(n):
        for i in range(n+2-j):
            y, z = v-.3+.085*i+.042*j, .045+.075*j
            q.tube((u-.42,y,z),(u+.42+.05*((i+j)%3),y,z),.041,'Bois' if (i+j)%3 else 'Bois gris',n=7)
for u,h in ((5.1,-.7),(5.1,.5)):
    q.block(u,h,.07,.3,.3,.14,'Granit')
for u in (-1.9,1.6,2.7):
    q.vertical(u,-3.62,0,1.02,.02,'Fonte',n=5)
    q.block(u,-3.6,1.06,.16,.1,.1,'Acier noir')
# Big tubs planted with flowers beside the steps.
for u in (-2.3,1.35):
    berline(q,u,-3.52,.0,.1,m='Rouille',charge='Terre',k=1.35)
p.draw('Berlines et voies du carreau',0,0,0)


# --- The two heaps ------------------------------------------------------------------------------------------------------
group('19  •  Crassiers')
import numpy as np


def teinter(name, haze, bump=.05):
    """Rough ground whose colour comes from the mesh, seen through the same air as the town around it."""
    mat = surface(name,'5a5048',.95,texture=('3a3234',(3.1,3.1,3.1),bump))
    nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    grain = bs.inputs['Base Color'].links[0].from_socket
    teinte, mix = nt.nodes.new('ShaderNodeAttribute'), nt.nodes.new('ShaderNodeMix')
    teinte.attribute_name = 'Teinte'
    mix.data_type, mix.blend_type = 'RGBA', 'OVERLAY'
    mix.inputs[0].default_value = .34
    nt.links.new(teinte.outputs['Color'],mix.inputs[6])
    nt.links.new(grain,mix.inputs[7])
    nt.links.new(mix.outputs[2],bs.inputs['Base Color'])
    return bd._fade(mat,haze,.1)


SCHISTE = teinter('Schiste',ville.haze)
flancs = []


def terril(name, k, seed, vert):
    """A cone of shale: gullies that widen downhill, red burnt patches, grass creeping up from below."""
    x, z, d, r = TERRILS[k]
    base = ville.ground(x,d)-.25
    h, nr, na = z-base, 64, 220
    A, R = np.meshgrid(np.linspace(0,2*pi,na,endpoint=False),np.linspace(0,1.16,nr+1),indexing='ij')
    U, V = R*np.cos(A), R*np.sin(A)
    # The gullies run straight down, so their noise hardly depends on the height.
    W = A+.16*bd._fractal(2.6*U+seed,2.6*V,seed+5,3,.5)
    ravin = bd._fractal(3.4*np.cos(W)+seed,3.4*np.sin(W)+.8*R,seed,4,.55)+.6*bd._fractal(9.5*np.cos(W),9.5*np.sin(W)+1.4*R,seed+3,3,.5)
    bosse = bd._fractal(3.1*U+7.,3.1*V,seed+7,4,.5)
    pente = 1.04-np.sqrt(R*R+.0016)
    H = base+h*(.5*(pente+np.sqrt(pente*pente+.003))+(.052*ravin*np.clip(2.2*R,0,1)+.022*bosse)*np.clip(1.12-R,0,1))
    n = nr+1
    ob = mesh('Worked earth • '+name,[xyz(x+r*u,d+r*v,w) for u,v,w in zip(U.ravel(),V.ravel(),H.ravel())],
              [(i*n+j,i*n+j+1,(i+1)%na*n+j+1,(i+1)%na*n+j) for i in range(na) for j in range(nr)],SCHISTE,True)
    sombre, clair, rouge, herbe, mousse = (np.array(color(t)[:3]) for t in ('4d4747','7b7167','855b4b','6b7a3e','8b9854'))
    a = np.clip(.5+1.5*ravin+.5*bosse,0,1)[...,None]
    b = np.clip(3.*bd._fractal(2.4*U+3.,2.4*V+seed,seed+11,4,.6)-.5,0,.55)[...,None]
    f = np.clip(.5+1.6*bd._fractal(9.*U,9.*V,seed+23,3,.6),0,1)[...,None]
    a = .72*a+.28*f
    g = np.clip((R-vert+.42*bd._fractal(4.2*U,4.2*V+2.,seed+17,4,.6)+.22*ravin)*3.4,0,1)[...,None]
    teinte = (sombre*(1-a)+clair*a)*(1-b)+rouge*b
    teinte = teinte*(1-g)+(herbe*(1-a)+mousse*a)*g
    ob.data.attributes.new('Teinte','FLOAT_COLOR','POINT').data.foreach_set('color',np.concatenate((teinte,np.ones(R.shape+(1,))),-1).astype(np.float32).ravel())
    flancs.append((x,d,r,R,A,H,g[...,0]))
    return ob


terril('Crassier • gauche',0,5,.5)
terril('Crassier • droite',1,12,.64)
# The right one still smoulders. A little steam rises from its upper flank.
for i,(a,t,h) in enumerate(((2.6,.16,1.7),(3.5,.36,1.3))):
    x, d, r, R, A, H, _ = flancs[1]
    j, k = round(a/(2*pi)*len(A)), round(t/1.16*(R.shape[1]-1))
    bd.plume(f'Crassier {i+1}',x+r*t*cos(a),d+r*t*sin(a)-.15,H[j,k]-.05,h,mouth=.16,lean=.75,wide=.3,haze=.3,seed=4+i,paint=False)


# --- Behind the pit ------------------------------------------------------------------------------------------------------
group('20  •  Montferré, La Cotonne, Côte-Chaude')


def sous_bois(i, j):
    d = 14.+47.*j/40
    x = lens.reach(d)*1.05*(i/32-1)
    return xyz(x,d,ville.ground(x,d)-.05)


grid_mesh('Plain',64,40,sous_bois,bd._matter('8c8d66',ville.haze,ville.sky))


def libre(x, d):
    """Where the far town may stand: behind my own rows, clear of the yard and of the heaps."""
    u, v = carreau(x,d)
    if -10.4 < u < 11.8 and v < 9.6 or d < max(10.6,voie(x)+13.4) or -13. < x < 9. and d < 36.:
        return False
    return all(hypot(x-a,d-b) > .93*r for a,_,b,r in TERRILS)


def genre(x, d):
    hang = ville.ground(x,d)-ville.base(d)
    if hang > 1.:
        return ville.rng.choices(('estate','copse','villas'),(4,5,3))[0]
    if d < 30.:
        return ville.rng.choices(('quarter','old','villas','copse'),(4,2,3,1))[0]
    if d > 74.:
        return ville.rng.choices(('villas','copse','field'),(4,5,2))[0]
    return ville.rng.choices(('quarter','villas','old','copse','industry'),(4,3,2,2,1))[0]


ennemond = bd.church(5.6,1,wall='sandstone',trim='stone',roof='slate',cap='slate',head='spire')
ville.put(ennemond,*ville.spot(-15.2,.458),.6,flood=.25,haze=.08,name='Saint-Ennemond')
roche = bd.castle(3.4,3.6,wall='sandstone',roof='redtile',towers=3,keep=True)
ville.put(roche,*ville.spot(13.2,.4335),.3,flood=.3,haze=.24,name='Château de Roche-la-Molière')
for u,t,h,w,a in ((-19.4,.437,2.4,1.1,.5),(-16.4,.4395,2.9,1.,.2),(17.6,.4385,2.6,1.1,.3),(20.6,.4365,3.,1.,.9)):
    ville.put(bd.skyscraper(h,w,1.,style='slab'),*ville.spot(u,t),a,name=f'Barre {u:.0f}')
ville.fill(kinds=genre,where=libre,fit=True,walls=('efe2c8','e2c79c','d9b08c','e8e4da','d6a486','cbbfa8','c9ccca'),roofs=('a65a41','8c4c3a','b87355','8a5a48','9a6a50'),roof=('gable','hip','gable'),
           floors=(3,4,3,4),rise=.2,lit=.3,lamps=0,leafy=1.,lawn='76874e',trees=('4d6638','6b8245','3c5736','7f8f4d'),slabs=(4,5,6),drape=True)
ville.stats()

group('21  •  Gorges de la Loire et monts du Forez')
forez = bd.mountains('Monts du Forez',[(-31,.9),(-20,1.15),(-12,1.4),(-5,1.62),(1,1.75),(5,2.),(9,2.35),(12,2.6),(15,3.),(18.2,3.7),(20.5,3.3),(24,2.9),(31,2.3)],206.,.4265,
                     haze=.42,sky=.12,rugged=.34,snow=2.2,rock=('8a8a92','6d6f7c'),cover=('4c6156','6b7a62'),treeline=.68,soft=True,seed=8,detail=.72)
bd.hills('Gorges de la Loire',[(-31,.5),(-16,.62),(-8,.5),(0,.62),(5,.72),(8,.55),(11,.8),(16,.95),(22,.8),(31,1.)],172.,.4262,haze=.32,sky=.08,seed=21,lights=(18,4.,16.))
bd.hills('Bois de Saint-Victor',[(-31,1.2),(-24,1.),(-18,.7),(-12,.5),(-6,.36),(2,.34),(6,.36),(9,.5),(13,.34),(18,.62),(24,.9),(31,1.1)],140.,.4262,haze=.22,sky=.05,seed=34,lights=30)
pilat = bd.hills('Épaule du Pilat',[(-31,3.),(-26,2.75),(-21.5,2.3),(-18,1.55),(-14.5,.75),(-11,.2),(-8,.0),(31,.0)],152.,.4262,haze=.26,sky=.06,seed=55,woods=('38524a','5f7350'),lights=(16,-24.,-12.),detail=.6)


def radome(p):
    """The two white domes of the radar station on Pierre-sur-Haute."""
    for u,r in ((-.2,.16),(.17,.12)):
        lathe(p,u,0,[(0,.55*r),(.1,.6*r),(.1+.4*r,r),(.1+r,1.05*r),(.1+1.6*r,.8*r),(.1+1.95*r,.3*r),(.1+2.02*r,.02)],'f4f2ee',10)
    p.block(0,0,.05,.6,.2,.1,'c8c4bc')


p = city_parts()
radome(p)
bd.put(p,'Pierre-sur-Haute • radar',*forez.crest(18.2),haze=.36,paint=True,scale=1.35)


def firminy(p):
    """Le Corbusier's group at Firminy: the leaning cone of the church, the long housing block above it."""
    base = [(-.55,-.5),(.55,-.5),(.55,.5),(-.55,.5)]
    n = 16
    cercle = [(.2+.2*cos(a),.05+.2*sin(a)) for a in (-3*pi/4+2*pi*i/n for i in range(n))]
    carre = []
    for i in range(n):
        k, t = divmod(i,4)
        (a,b), (c,e) = base[k], base[(k+1)%4]
        carre.append((a+(c-a)*t/4,b+(e-b)*t/4))
    rings(p,[[(*q,0.) for q in carre],[(*q,.34) for q in carre],[(.35*a+.65*c,.35*b+.65*e,1.) for (a,b),(c,e) in zip(carre,cercle)],[(*q,1.42) for q in cercle]],'cfcac0')
    p.block(-2.4,1.2,1.,3.6,.5,1.3,'e2ddd2')
    for i in range(16):
        for j in range(6):
            pan(p,-4.09+.226*i,.94-.012*(i%2),.43+.19*j,.17,.13,('8d8a86','c0523c','8d8a86','9a9791','d9a441','8d8a86','5480a4')[(3*i+5*j+i*j)%7])
    for i in range(7):
        p.block(-3.9+.5*i,1.2,.17,.09,.4,.36,'b8b2a6')


p = city_parts()
firminy(p)
x, z = lens.at(-10.6,.4245,118.)
bd.put(p,'Firminy',x,118.,z,.25,haze=.3,paint=True,scale=1.5,flood=.15)


# --- Trees, flowers, people, light -----------------------------------------------------------------------------------------
group('22  •  Arbres')
crowns = Batch([foliage('Laub '+h,h) for h in ('2f4a2b','42642f','587d38','77963f','97aa4d','24382b','33502f','3d5a3a','a9b456')])
twigs, bois = city_parts(), Random(45)
platane, tilleul, marronnier, bouleau, taillis = (0,1,2,3,4), (6,1,2,3,3), (5,0,1,2,2), (1,2,3,4,8), (5,0,1,2)


def touffe(p, r, h, shade, n, leaf=1.):
    """A tuft of leaves round the end of a branch."""
    for j in range(n):
        a, u = 2.4*j+bois.uniform(-.4,.4), bois.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*bois.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],bois.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,bois.uniform(.35,1.05))
            e = q+(out*.3+side*bois.choice((-.42,.42))+up*bois.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*bois.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],bois.choice(shade[1:] if u > -.1 else shade[:2]))


def arbre(x, d, z, h, spread=1., shade=platane, sprigs=22, n=8, tronc='Bark'):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.42*h),.027*h,tronc,.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bois.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,tronc,.004*h,3)
        k = h*bois.uniform(.16,.2)*(18/sprigs)**.36
        touffe(xyz(*c),k*spread,k,shade,n)
    span.finish()


def baliveau(x, d, z, h):
    """A birch: a white stem to the top and a light, narrow crown with hanging tips."""
    span = TreeSpan(x,d,z,crowns,twigs)
    lean = bois.uniform(-.05,.05)*h
    twigs.tube((x,d,z-.1),(x+lean,d,z+.92*h),.019*h,'Écorce de bouleau',.004*h,5)
    for j in range(22):
        t, a = (j+.5)/22, 2.4*j
        w = h*.2*sin(pi*(.16+.8*t))
        c = x+lean*t+w*cos(a), d+w*sin(a), z+h*(.3+.66*t)
        k = h*bois.uniform(.1,.13)
        touffe(xyz(*c),k,1.35*k,bouleau,8,.55)
    span.finish()


# Plane trees round both gardens, clipped limes beside the basin.
for s,t,h in ((-3.3,3.4,2.3),(-3.2,5.4,2.45),(-1.,3.4,2.2),(1.2,3.2,2.2),(5.2,3.6,2.35),(5.3,5.4,2.5),(5.4,8.,2.4),(-1.7,6.2,2.3),(-1.9,8.,2.25)):
    x, d = place(s,t)
    arbre(x,d,.05,h,1.18,platane,30,9)
for ks in (-1,1):
    for s,t in ((3.8,-2.6),(3.8,-.9),(3.8,1.),(3.8,2.6),(1.7,-2.75),(1.7,2.75)):
        x, d = place(BASSIN[0]+ks*s,BASSIN[1]+t)
        arbre(x,d,.05,1.62 if s > 2 else 1.4,.95,tilleul,20,8)
for s in range(-30,33,3):
    for t in (-9.05,):
        x, d = place(s+.5,t-.35)
        if plots.fits(x,d,.4,.4) and not -16. < s < 16.:
            arbre(x,d,0,bois.uniform(1.5,1.9),1.1,tilleul,20,8)
for i in range(30):
    x = -26.+1.8*i
    d = cours(x)+1.6
    if plots.fits(x,d,.5,.5) and abs(x-GARE[0]) > 2.1 and abs(x) < lens.reach(d):
        arbre(x,d,0,bois.uniform(1.35,1.7),1.08,tilleul,18,8)
# Birches on the lawns of the park and on the green flanks of the heaps.
for x,d,h in ((-12.4,2.4,2.2),(-11.7,4.2,2.),(-12.6,.6,1.9),(-8.2,.1,1.8),(-5.9,.2,1.9),(-5.3,2.7,2.1),(-7.7,2.7,2.3),(-3.9,1.9,1.9),(.2,.3,1.7),(1.3,2.6,1.9),(3.9,2.5,2.2),(4.8,.6,1.8),
        (5.7,3.9,2.1),(6.9,1.9,2.3),(7.7,3.4,2.),(8.9,2.6,2.1),(7.9,.2,1.8),(-10.6,1.,1.7)):
    x += bois.uniform(-.15,.15)
    if plots.fits(x,d,.3,.3):
        baliveau(x,d,sol(x,d),h*bois.uniform(.92,1.08))
for u,v,h in ((-8.9,-2.,1.9),(-8.8,.6,2.1),(-8.9,3.4,2.2),(3.1,.7,1.5),(6.6,2.7,1.6),(10.4,-2.4,1.8),(10.5,1.6,2.1),(2.2,5.8,2.2),(-3.1,6.1,2.3),(-9.,6.4,2.4),(6.6,6.6,2.3)):
    baliveau(*fosse(u,v),COUR,h)
for k,(x,d,r,R,A,H,vert) in enumerate(flancs):
    n = 0
    for _ in range(9000):
        i, j = bois.randrange(R.shape[0]), bois.randrange(12,R.shape[1]-4)
        a, t = A[i,j], R[i,j]
        if bois.random() > t or vert[i,j] < .3 or sin(a) > .25 or n > 260:
            continue
        n += 1
        u, v, z = x+r*t*cos(a), d+r*t*sin(a), H[i,j]
        h = bois.uniform(.17,.32)*(1.4 if t > .8 else 1.)
        if n%6 == 0 and t > .62:
            span = TreeSpan(u,v,z,crowns,twigs)
            twigs.tube((u,v,z-.05),(u,v,z+1.7*h),.012,'Écorce de bouleau',.005,3)
            for o in (.8,1.25,1.7):
                touffe(xyz(u,v,z+o*h),.42*h,.42*h,bouleau,5)
            span.finish()
        else:
            span = TreeSpan(u,v,z,crowns)
            touffe(xyz(u,v,z+.1*h),.85*h,.75*h,bois.choice((taillis,taillis,platane)),10,.8)
            span.finish()
# Courtyards and streets, wherever a tree finds room.
planted = 0
for _ in range(1400):
    d = bois.uniform(-66.,-8.)
    x = bois.uniform(-1,1)*lens.reach(d)
    s, t = repere(x,d)
    if planted < 74 and d < voie(x)-3.2 and abs(d-cours(x)) > 1.2 and not (-4.8 < s < 6.6 and -10.8 < t < 12.4) and abs(t-.25) > 1.7 and plots.fits(x,d,1.05,1.05):
        plots.reserve(x,d,1.7,1.7,fixed=True)
        arbre(x,d,0.,bois.uniform(1.2,2.),1.06,bois.choice((tilleul,platane,marronnier)),19,8)
        planted += 1
for _ in range(900):
    x = bois.uniform(-1,1)*24.
    d = voie(x)+bois.uniform(2.,17.)
    if planted < 128 and not PARC[0]-.6 < x < PARC[1]+.6 and plots.fits(x,d,.9,.9):
        plots.reserve(x,d,1.4,1.4,fixed=True)
        arbre(x,d,sol(x,d),bois.uniform(1.1,1.7),1.06,bois.choice((tilleul,bouleau,marronnier)),16,8)
        planted += 1
twigs.draw('Crown clusters • branches',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .3

fleurs, main = Batch([foliage('Fleur '+h,h) for h in ('c8344a','e2657c','f3e6ea','dd8a34','4f7a3a','62883f','8a5aa6','f0c93c')]), Random(4)


def fleurir(x, d, z, r, n, tones):
    for j in range(n):
        a, o = 2.4*j+main.uniform(-.5,.5), r*sqrt((j+.5)/n)
        c = xyz(x+o*cos(a),d+o*sin(a),z+main.uniform(.01,.05))
        k = main.uniform(.04,.066)
        e, f = xyz(cos(a),sin(a),.35)*k, xyz(-sin(a),cos(a),.1)*k
        fleurs.face([c-e,c-f*.8,c+e,c+f*.8],main.choice(tones) if j%3 else main.choice((4,5)))


teintes = ((0,1),(7,3),(2,6),(1,2))
for k in range(36):
    a = 2*pi*k/36
    if min(abs(cos(a)),abs(sin(a))) > .2:
        fleurir(*place(BASSIN[0]+1.93*cos(a),BASSIN[1]+1.42*sin(a)),.1,.17,18,teintes[k//3%4])
for ks in (-1,1):
    for kt in (-1,1):
        # A bed with a curved border in every lawn, and a row of roses along the hedge.
        for i in range(26):
            a, o = 2.4*i, .62*sqrt((i+.5)/26)
            fleurir(*place(BASSIN[0]+ks*(2.75+1.25*o*cos(a)),BASSIN[1]+kt*(1.75+.8*o*sin(a))),.1,.13,13,teintes[(0 if o < .3 else 1 if o < .47 else 2)+(ks*kt > 0)*(o < .47)])
        for i in range(8):
            fleurir(*place(BASSIN[0]+ks*(1.2+.36*i),BASSIN[1]+kt*.62),.1,.12,12,teintes[i%4])
for u in (-2.3,1.35):
    x, d = fosse(u,-3.52)
    for o in (-.12,.0,.12):
        fleurir(x+o,d,COUR+.42,.1,10,(0,1,2))
x, d = MEMORIAL
for o in (-.5,-.25,.25,.5):
    fleurir(x+o,d-.3,sol(x,d)+.12,.1,9,(0,7))
fleurs.flush('Parterres • geraniums')


group('23  •  Passants')
habits = ['c65d4c','3f5f86','efe7d8','4f8a5a','d9a441','7a4d6b','2f3d4c','a9c0cf','b98a63','3f7a4c']
foule, groupes = Random(77), []


def groupe(x, d, z, n, loin=.8):
    if all(hypot(x-a,d-b) > loin for a,b,*_ in groupes):
        groupes.append((x,d,z,n))


def libre_a_pied(s, t):
    """Paths and paving of both gardens, away from hedges, trunks, stalls and the tram."""
    if t < -1.9:
        u, v = abs(s-BASSIN[0]), abs(t-BASSIN[1])
        return u < .26 and v > 1.4 or v < .24 and u > 1.9 or u > 4.25 or v > 3.1
    x, d = place(s,t)
    return (t < -.8 or t > 1.5) and hypot(x-KIOSQUE[0],d-KIOSQUE[1]) > 1.45 and all(hypot(s-a,t-b) > .75 for a,b in marche)


for _ in range(900):
    s, t = foule.uniform(-4.4,6.3), foule.uniform(-8.9,11.9)
    if len(groupes) < 58 and libre_a_pied(s,t):
        groupe(*place(s,t),.04 if t > -1.9 else .034,foule.choice((1,2,2,3,4)),1.05)
for s,t in marche:
    groupe(*place(s+foule.uniform(-.5,.5),t-.8),.034,foule.choice((2,2,3)),.5)
for s in (-13.,-10.4,-7.6,8.4,11.,13.8,17.):
    groupe(*place(s,1.95 if s > 0 else 11.),.02,foule.choice((1,2,3)),.5)
for d in (-46.4,-50.6,-53.6,-57.4,-60.):
    groupe(foule.uniform(-.8,.7),d,.022,foule.choice((1,2,2)))
for x in (-9.6,-8.8,-7.2,-3.4,-2.6,-1.6):
    groupe(x,voie(x)-foule.uniform(.95,1.5),.17,foule.choice((1,1,2)),.4)
for x in (-8.6,-6.6,-4.4):
    groupe(x,voie(x)+1.,.17,1,.4)
for x,d,n in ((-1.5,.9,2),(-1.2,2.4,3),(-.7,3.5,2),(1.9,1.4,2),(5.2,1.8,2),(-4.9,1.2,2),(-7.9,1.6,3),(2.4,1.7,4),(-10.4,1.,2)):
    groupe(x,d,sol(x,d)+.05,n,.4)
for u,v,n in ((-.4,-3.4,3),(-1.5,-1.4,2),(1.9,-1.9,2),(5.5,-1.15,2),(6.6,-1.95,2),(-3.4,-2.,3),(-7.,-2.6,2),(8.6,-2.6,2),(2.6,1.6,1)):
    groupe(*fosse(u,v),COUR,n,.4)
strollers('Passants',12,groupes,habits,.33)
for i,(x,d,z,a) in enumerate(drapeaux):
    p = city_parts()
    p.tube((x,d,z),(x+.12,d-.3,z+.62),.012,'joinery',n=5)
    p.draw(f'Hôtel de Ville • hampe {i+1}',0,0,0)
    tricolour(f'Hôtel de Ville • drapeau {i+1}',x+.12,d-.3,z+.62,.42,('2f4a8f','f4f2ec','c5322f'),.15,vertical=True)


def voiture(p, x, d, z, turn, m, longue=False):
    q = Piece(p,x,d,z,turn)
    q.block(0,0,.105,.76,.3,.12,m)
    rings(q,[[(u*a+o,v*b,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,a,b,o in ((.165,.31 if longue else .25,.135,-.03),(.245,.25 if longue else .17,.115,-.04))],'smoke')
    q.block(-.04,0,.25,.5 if longue else .34,.225,.014,m)
    for v in (-.1,.1):
        q.block(.384,v,.115,.012,.06,.035,'Lampe')
        q.block(-.384,v,.12,.012,.06,.03,'Feu rouge')
    for u in (-.24,.24):
        for v in (-.145,.145):
            q.tube((u,v-.02,.055),(u,v+.02,.055),.055,'2b2d30',n=8)


trafic, p = Random(1973), city_parts()
laques = ('f0eee8','b9bdc2','3a4048','8d2f2a','2f4a6b','d9d6cd','5b6b57','c9a24a')
for o,a in ((-.45,0.),(.45,pi)):
    x = -26.+trafic.uniform(0,2.)
    while x < 26.:
        w = atan2(cours(x+.2)-cours(x-.2),.4)
        voiture(p,x-o*sin(w),cours(x)+o*cos(w),.02,w+a,trafic.choice(laques),trafic.random() < .3)
        x += trafic.uniform(1.7,4.6)
for k,line in enumerate(rues):
    line = pas(line[0],line[-1],22)
    for (x,d),(u,v) in zip(line,line[1:]):
        w = atan2(v-d,u-x)
        x, d = x+.95*sin(w), d-.95*cos(w)
        if trafic.random() < .5 and (k < 8 or devant(x,d+1.6)) and abs(x) < lens.reach(d) and abs(x+.05) > 1.4 and plots.fits(x,d,.8,.4,w):
            voiture(p,x,d,.014,w+(pi if trafic.random() < .3 else 0.),trafic.choice(laques),trafic.random() < .3)
for i in range(6):
    x, d = place(-13.+2.6*i,-9.9)
    voiture(p,x,d-.2,.018,radians(-20)+(pi if i%2 else 0.),trafic.choice(laques))
p.draw('Voitures',0,0,0)


group('24  •  Lumières')


def lanterne(p, x, d, z, h=.92, watt=0., tint='ffc27a'):
    """A cast-iron lantern. Only some of them carry a real light."""
    q = Piece(p,x,d,z,0.,h)
    lathe(q,0,0,[(0,.05),(.05,.045),(.07,.022),(.72,.014),(.74,.03)],'Fonte',6)
    lathe(q,0,0,[(.75,.045),(.92,.075)],'Lampe',6)
    lathe(q,0,0,[(.92,.09),(.98,.03),(1.03,.008)],'Fonte',6)
    if watt:
        lamp(f'Lanterne {x:.1f} {d:.1f}',xyz(x,d,z+1.12*h),watt,.1,tint)


def projecteur(name, a, b, watt, size=.3, tint='ffcf92'):
    lamp(name,xyz(*a),watt,size,tint,xyz(*b))


p = city_parts()
for s,t,w in ((-3.2,-8.4,26.),(5.2,-8.4,24.),(-3.2,-2.4,22.),(5.2,-2.4,0.),(-.9,-5.4,0.),(2.9,-5.4,16.),(-2.6,2.5,24.),(2.6,2.5,0.),(6.1,6.4,24.),(-3.9,8.,22.),(2.2,9.2,24.),(-.8,10.9,0.),
        (-5.4,10.,22.),(-8.6,11.4,22.),(.1,4.9,20.)):
    x, d = place(s,t)
    if plots.fits(x,d,.15,.15) or -4.8 < s < 6.6:
        lanterne(p,x,d,.03,1.,w)
for s,w in ((-26.,24.),(-18.,24.),(9.6,24.),(17.6,24.),(25.6,0.)):
    lanterne(p,*place(s,2.05),.02,1.,w)
for d,w in ((-44.2,22.),(-51.,24.),(-57.4,22.),(-64.,0.)):
    for k in (-1,1):
        lanterne(p,.0+k*.86,d,.02,.95,w if k > 0 else 0.)
for x,w in ((-13.2,16.),(-8.9,18.),(-2.2,18.),(3.6,16.),(9.4,0.),(14.6,16.)):
    lanterne(p,x,cours(x)+1.3,.02,.9,w)
for x,d,w in ((-1.9,1.9,14.),(-.2,3.6,0.),(-5.2,1.6,12.),(4.4,2.1,12.),(-8.2,2.2,0.),(8.2,1.6,0.),(-11.3,1.2,10.)):
    lanterne(p,x,d,sol(x,d),.72,w)
p.draw('Lanternes',0,0,0)
q = Piece(city_parts(),*PUITS[:2],COUR,PUITS[2])
# The floodlights stand on short masts and shine over the tubs.
for u,v,z,visee,w in ((-1.9,-3.55,1.1,(-.1,0,3.8),130.),(2.7,-3.55,1.1,(.3,0,4.2),190.),(1.6,-3.55,1.1,(.6,0,5.7),230.),(4.7,-1.3,.15,(2.6,0,2.6),40.)):
    projecteur('Chevalement • projecteur',q.point(u,v,z),q.point(*visee),w,.25,'ffd9a6')
for u in (-.5,1.8):
    projecteur('Molettes • projecteur',q.point(u,-1.5,4.9),q.point(.68,0,5.95),34.,.2,'ffd9a6')
for u,v,visee,w in ((-6.9,-2.2,(-6.7,-1.6,1.3),8.),(-5.3,-2.2,(-5.3,-1.6,1.3),8.),(7.4,-2.05,(7.5,-1.4,1.1),9.),(9.3,-2.05,(9.1,-1.4,1.1),8.),(-7.4,2.2,(-6.8,3.,2.),12.),(4.6,1.4,(4.6,2.4,1.2),12.)):
    projecteur('Halles • projecteur',q.point(u,v,.12),q.point(*visee),w,.3,'ffc27a')
q = Piece(city_parts(),*CATHEDRALE)
for u,v,visee,w in ((-2.1,-1.9,(-2.05,0.,3.),32.),(2.1,-1.9,(2.05,0.,3.),32.),(0.,-2.,(0.,0.,2.4),26.),(3.7,.6,(2.6,.8,3.),22.),(4.2,3.,(1.,3.,2.),24.)):
    projecteur('Cathédrale • projecteur',q.point(u,v,.15),q.point(*visee),w)
q = Piece(city_parts(),*MAIRIE)
for u,visee in ((-2.8,-2.6),(0.,0.),(2.8,2.6)):
    projecteur('Hôtel de Ville • projecteur',q.point(u,-5.9,.15),q.point(visee,-4.2,1.5),24.)
projecteur('Hôtel de Ville • projecteur',q.point(-5.,-1.6,.15),q.point(-3.8,-1.2,1.5),22.)
projecteur('Hôtel de Ville • projecteur',q.point(-5.,1.8,.15),q.point(-3.8,1.6,1.5),22.)
q = Piece(city_parts(),*PREFECTURE)
for v in (-2.,2.):
    projecteur('Préfecture • projecteur',q.point(-4.3,v,.15),q.point(-3.1,.8*v,1.6),22.)
lamp('Kiosque',xyz(KIOSQUE[0],KIOSQUE[1],1.18),9.,.12,'ffc27a')
lamp('Clapier • quai',xyz(-3.,voie(-3.)-1.3,.86),12.,.3,'ffcf92')
lamp('Clapier • quai',xyz(-7.6,voie(-7.6)-1.4,1.1),14.,.2,'ffc27a')
for s,t in marche[::3]:
    lamp('Marché',xyz(*place(s,t-.3),.5),5.,.12,'ffb56a')
for x,d in terrasses[2::6]:
    lamp('Café',xyz(x,d,.42),5.,.12,'ffb56a')
for s,t in ((-20.,7.4),(-26.,12.6),(-12.,18.9),(12.,7.4),(20.,13.4),(10.,19.4),(-14.,-14.4)):
    x, d = place(s,t)
    lamp('Quartier • lanterne',xyz(x,d,1.1),26.,.15,'ffbb6e')
for x,d in ((-9.,-51.),(8.,-52.),(-7.,-58.2),(7.6,-59.)):
    lamp('Crêt de Roc • lanterne',xyz(x,d,1.1),24.,.15,'ffbb6e')
for x in (-19.,-14.6,13.6,19.):
    d = (4.4 if x < 0 else voie(x)+6.4)
    lamp('Derrière la voie • lanterne',xyz(x,d,sol(x,d)+1.1),20.,.15,'ffbb6e')

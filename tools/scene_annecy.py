"""Annecy. From above the quays of the Thiou, looking south-east (145 degrees) up the canal to the lake.

A panorama of some 80 degrees is pressed into one picture, in its true order from the left: Dents de Lanfon (112 degrees),
Lovers' Bridge (113), La Tournette (124), the castle of Duingt on its spit (144), the Palais de l'Isle (151), the castle of
Annecy (168), the basilica of the Visitation (176) and the Semnoz (189). The Thiou leaves the lake and flows towards us. The
Palais splits it like the bow of a ship, and the two weirs beside the bow draw its wave. The evening sun stands on the right.
"""
from bisect import bisect_right
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, lighting, moments

pente, mire = radians(13.5), 2.9
aim_camera(xyz(0.,-focus*cos(pente),mire+focus*sin(pente)),13.5,480)
import backdrop as bd
from civic import lathe, rings, tricolour

AVAL, AMONT = -1.25, -.75            # the water below the weirs, and above them up to the lake
RIVAGE = .44                         # where the far shore lies in the frame


def lisse(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def tourne(x, y, a, u, v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def courbe(points, n=5):
    """A smooth curve through the points, n steps for each of them."""
    out, p = [], [points[0],*points,points[-1]]
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        for t in (i/n for i in range(n)):
            out.append(tuple(.5*(2*w+(y-v)*t+(2*v-5*w+4*y-z)*t*t+(3*w-v-3*y+z)*t**3) for v,w,y,z in zip(a,b,c,e)))
    return out+[tuple(points[-1])]


# The left quay runs from our feet to the tip of the Jardins de l'Europe, round the mouth of the Canal du Vassé and on along
# the lake. The right one passes the market and the old town and ends at the lake as well.
GAUCHE = courbe([(-5.4,-90),(-4.9,-74),(-4.5,-62),(-4.6,-52),(-5.1,-43),(-5.4,-34),(-4.9,-25.5),(-4.2,-19),(-3.9,-13.6),(-4.5,-8.4),(-5.5,-3.6),(-6.1,.6),(-6.2,4.4),
                 (-5.9,8.4),(-5.9,11.6),(-6.5,12.9),(-7.3,12.7),(-8.,10.6),(-9.4,7.2),(-11.6,4.2),(-14.4,2.),(-17.2,.7),(-18.9,1.4),(-18.,3.4),(-14.8,5.6),(-12.6,8.6),
                 (-11.7,11.6),(-11.7,13.8),(-13.2,15.4),(-17.6,16.8),(-23.,17.8),(-30.,19),(-40.,20.6)])
DROITE = courbe([(5.6,-90),(5.2,-74),(4.7,-62),(4.,-52),(3.4,-42),(3.4,-33),(4.,-25),(4.9,-18),(5.6,-12),(6.1,-6),(6.2,-.6),(5.9,4.),(4.9,7.8),(3.3,10.8),
                 (1.8,13.4),(1.7,16.),(3.2,20.),(5.6,27.),(8.8,37.),(13.,49.),(18.6,62.),(26.,76.),(32.,86.)])


class Ecart:
    """Signed distance from a line, kept in a table. Positive on the left of somebody who follows it."""
    x0, d0, h, n, m = -46., -94., .4, 231, 441

    def __init__(self, line):
        X, D = np.meshgrid(self.x0+self.h*np.arange(self.n),self.d0+self.h*np.arange(self.m),indexing='ij')
        self.t = np.full(X.shape,1e9)
        for (a,b),(p,q) in zip(line,line[1:]):
            u, v = p-a, q-b
            t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
            e, f = X-a-t*u, D-b-t*v
            r = np.hypot(e,f)
            self.t = np.where(r < np.abs(self.t),np.copysign(r,u*f-v*e),self.t)

    def __call__(self, x, d):
        a, b = (np.clip((np.asarray(v,float)-o)/self.h,0,n-1.001) for v,o,n in ((x,self.x0,self.n),(d,self.d0,self.m)))
        i, j = a.astype(int), b.astype(int)
        a, b, t = a-i, b-j, self.t
        out = (t[i,j]*(1-a)+t[i+1,j]*a)*(1-b)+(t[i,j+1]*(1-a)+t[i+1,j+1]*a)*b
        return out if np.ndim(out) else float(out)


jardin = Ecart(GAUCHE)                                          # metres inland from the left quay
ville = (lambda table: lambda x, d: -table(x,d))(Ecart(DROITE)) # and from the right one


class Quai:
    """A quay as a walk: s metres upstream from the place next to (x0, d0), o metres inland. Returns the bearing too."""
    def __init__(self, line, x0, d0, land):
        self.line, self.land, self.l = line, land, [0.]
        for (a,b),(p,q) in zip(line,line[1:]):
            self.l.append(self.l[-1]+hypot(p-a,q-b))
        self.zero = min((hypot(x-x0,d-d0),l) for (x,d),l in zip(line,self.l))[1]

    def __call__(self, s, o=0.):
        s += self.zero
        i = min(len(self.line)-2,max(0,bisect_right(self.l,s)-1))
        (x,d), (u,v) = self.line[i], self.line[i+1]
        t, a = (s-self.l[i])/(self.l[i+1]-self.l[i]), atan2(v-d,u-x)
        return *tourne(x+(u-x)*t,d+(v-d)*t,a,0,self.land*o), a


quai_g, quai_d = Quai(GAUCHE,-3.9,-13.6,1), Quai(DROITE,5.6,-12.,-1)


def le_long(line, X, D):
    """Metres along the line to the place next to each point."""
    best, far, s = np.full(X.shape,1e9), np.zeros(X.shape), 0.
    for (a,b),(p,q) in zip(line,line[1:]):
        l = hypot(p-a,q-b)
        t = np.clip(((X-a)*(p-a)+(D-b)*(q-b))/(l*l),0.,1.)
        r = np.hypot(X-a-t*(p-a),D-b-t*(q-b))
        best, far = np.where(r < best,r,best), np.where(r < best,s+t*l,far)
        s += l
    return far


lens = bd.Lens()
nappe = lens.recede(20.,AMONT,78.,RIVAGE)                       # the lake falls away behind the town


def au_large(u, top):
    """Place and scale of a boat on the lake that appears at u and top in the frame."""
    d = 12.
    while lens.see(0.,d,nappe(d))[1] > top:
        d += .05
    z = nappe(d)
    return u/lens.scale(d,z), d, z


# --- Materials ---------------------------------------------------------------------------

for name,tones in {'Pierre grise':'aca598 756f66','Pierre taillée':'cdc4b1 a2988a','Pierre du quai':'b3ab9d 7e776c','Pierre pâle':'d9d1c0 b2a998','Mousse':'7d8069 515844',
                   'Bois':'97683f 65402a','Bois sombre':'62432e 40291b','Bois gris':'ab9d87 7d7061','Zinc':'8f999c 697276'}.items():
    tone, shade = tones.split()
    surface(name,tone,.8,texture=(shade,(3.1,3.3,3.9),.012))
city_bond(material('Pierre grise'),True,course=.19)
city_bond(material('Pierre du quai'),True,course=.17)
ENDUITS = {name:tones.split() for name,tones in dict(
    rose='e79f90 cb8073',ocre='e6b660 c99845',abricot='f1bd8b d99f6c',vert='b7cc9f 98ae81',crème='f1e5c8 d9c9a6',saumon='e39a7d c97d61',jaune='f0d88c d7bb6b',blanc='f4eddd dccfb9',
    pêche='f3cdab dbb08b',terre='cd8162 ad6549',gris='d5d2c5 b5b1a4',tilleul='d3d79c b5b97d').items()}
for name,(tone,shade) in ENDUITS.items():
    surface('Enduit '+name,tone,.84,texture=(shade,(1.3,1.4,2.3),.008))
TUILE = [city_pantiles(f'Tuile {i}',tone,shade,rib=.085,course=.07) for i,(tone,shade) in enumerate(
    (('8d6049','5f4031'),('7c5644','523a2d'),('9a6a4e','6a4734'),('70534a','4b3830'),('a57558','73513d')))]
for name,tone,rough in (('Ombre','2f2c28',.95),('Porte','5a3c29',.7),('Porte verte','43604a',.6),('Cadre','f0e9da',.65),('Volet brun','845a3a',.7),('Volet vert','5f7f5b',.6),
                        ('Volet bleu','7197a8',.6),('Volet rouge','9c4a3a',.6),('Volet gris','a3a596',.6),('Laque blanche','f6f4ee',.35),('Laque rouge','bf2f28',.4),
                        ('Laque bleue','2f5f92',.4),('Toile crème','f5ecd6',.85),('Toile rouge','c43a30',.8),('Toile verte','4e8560',.8),('Toile bleue','4c7fae',.8),
                        ('Toile jaune','eec255',.8),('Laque jaune','eec04a',.4),('Toile lavande','9b86c4',.8),('Écume','f6fbf7',.5),('Écume fine','cfeee6',.45),('Cuir','6a4a33',.7)):
    surface(name,tone,rough)
surface('Fer','2f3337',.45,.5)
surface('Laiton','e2ad4c',.3,.75)
surface('Écorce','76685a',.85,texture=('4a4037',(5.,5.,2.),.01))
for i,tone in enumerate(('2f4b23','466a2c','5f8638','7ca045','9cb655','bccb6c')):
    foliage(f'Feuille {i}',tone)
for name,tone in dict(géranium='d3232b',géranium_rose='ef6f93',pétunia='c7358c',pétunia_blanc='fbf3ee',glycine='9c84d6',glycine_pâle='c6b5ec',lavande='7a62bd',souci='f6a821',bleuet='4f6fd0',
                      rose='f7c0cc').items():
    foliage('Fleur '+name,tone)
vitres = 'cool','cool','smoke','smoke','curtain','amber','honey'
veille = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01)     # floodlights and lamps from dusk to dawn
for label,tone,tint,power in (('Lampion ivoire','f7dfbc','ffc484',4.),('Lampion rubis','c83a36','ff4132',2.1)):
    bulb = surface(label,tone,.52).node_tree.nodes['Principled BSDF']
    bulb.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bulb.inputs['Emission Strength'],'default_value',power*veille[phase],frame)


# --- Walls, roofs and houses -------------------------------------------------------------

class Repere(city_parts):
    """Local axes inside a shared batch: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.o, self.turn, self.k = into, (x,d,z), turn, scale
        self.c, self.s = cos(turn)*scale, sin(turn)*scale

    def point(self, u, v, w=0.):
        x, d, z = self.o
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Repere) else p

    def add(self, vs, fs, m):
        x, d, z = self.o
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Mur:
    """A wall seen from outside. u runs along it, z up and out towards the viewer."""
    def __init__(self, b, x=0., y=0., a=0., out=0.):
        self.b, self.a, self.c, self.s = b, a, cos(a), sin(a)
        self.x, self.y = x+out*self.s, y-out*self.c

    @classmethod
    def entre(cls, b, p, q):
        """The wall over a line in the plan from p to q, and its length. It looks to the right of that walk."""
        return cls(b,(p[0]+q[0])/2,(p[1]+q[1])/2,atan2(q[1]-p[1],q[0]-p[0])), hypot(q[0]-p[0],q[1]-p[1])

    def at(self, u, z, out=0.):
        return self.x+u*self.c+out*self.s, self.y+u*self.s-out*self.c, z

    def plat(self, contour, out, m):
        self.b.add([self.at(u,z,out) for u,z in contour],[tuple(range(len(contour)))],m)

    def relief(self, contour, out, m, back=0.):
        n = len(contour)
        self.b.add([self.at(u,z,o) for o in (back,out) for u,z in contour],
                   [tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)

    def barre(self, u, z, w, h, out, m, back=0.):
        self.relief(carre(u,z,w,h),out,m,back)

    def anneau(self, outer, inner, out, m, back=0.):
        """Moulding between two open paths with the same number of points."""
        n = len(outer)
        self.b.add([self.at(u,z,o) for o in (back,out) for path in (outer,inner) for u,z in path],
                   [q for i in range(n-1) for q in ((i+2*n,i+2*n+1,i+3*n+1,i+3*n),(i,i+1,i+2*n+1,i+2*n),(i+n+1,i+n,i+3*n,i+3*n+1))],m)


def carre(u, z, w, h):
    return [(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)]


def cintre(u, z, w, h, n=6):
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]


def rond(u, z, r, n=12):
    return [(u+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)]


def coffre(b, x, d, a, w, q, z0, z1, m, top=False):
    vs = [(*tourne(x,d,a,s*w/2,t*q/2),z) for z in (z0,z1) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.add(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]+[(4,5,6,7)]*top,m)


def fenetre(f, u, z, w, h, r, k=1., cadre='Cadre', volet=None, linteau=False, fleurs=False, place=9.):
    e = .03*k
    f.relief(carre(u,z-e,w+2*e,h+2*e),.02*k,cadre)
    f.plat(carre(u,z,w,h),.025*k,r.choice(vitres))
    f.plat(carre(u+.04*w,z,.022*k,h),.03*k,'Cadre')
    f.plat(carre(u,z+.62*h,w,.022*k),.034*k,'Cadre')
    f.barre(u,z-e-.028*k,w+3.2*e,.028*k,.05*k,cadre)
    if linteau:
        f.barre(u,z+h+e,w+3.4*e,.034*k,.05*k,cadre)
    if volet:
        l = min(.48*w,(place-w-2*e)/2-.008*k)             # neighbours share the pier between two windows
        for s in (-1,1):
            f.barre(u+s*(w/2+e+l/2+.002*k),z-.6*e,l,h+1.2*e,.028*k,volet)
            f.plat(carre(u+s*(w/2+e+l/2+.002*k),z+.42*h,.86*l,.03*k),.033*k,volet)
    if fleurs:
        m = r.choice(('Fleur géranium','Fleur géranium','Fleur géranium_rose','Fleur pétunia'))
        f.barre(u,z-e-.06*k,w+1.8*e,.06*k,.11*k,'Feuille 1',.052*k)
        for i in range(6):
            f.barre(u+(i/5-.5)*w*.96,z-e+r.uniform(-.05,.01)*k,.07*k,.075*k,r.uniform(.1,.135)*k,m if i%3 else 'Feuille 2',.045*k)


def toit(b, x, d, z, a, w, span, k, slope, m, *, croupe=0., saillie=.12, pignon=None, coyau=.16):
    """Tiled roof with a kick at the eaves. The ridge runs along the front. Returns its height."""
    eave, knee = span+coyau*k, .72*span
    zr = z+.894*span*slope+.02*k
    zk, ze = zr-knee*slope, zr-knee*slope-(eave-knee)*.62*slope
    o = w/2+saillie*k
    if croupe >= 1:
        # Hipped on all four sides. A narrow house keeps a stump of ridge.
        e0, e1 = w/2+coyau*k, max(.03,w/2-.82*span)
        rows = [(e0,eave,ze),(e1+(e0-e1)*.72*span/eave,knee,zk),(e1,.012,zr)]
        coins = (-1,-1),(1,-1),(1,1),(-1,1)
        for (p,q,h),(u,v,g) in zip(rows,rows[1:]):
            lo, hi = [[(*tourne(x,d,a,s*i,t*j),l) for s,t in coins] for i,j,l in ((p,q,h),(u,v,g))]
            for i in range(4):
                b.face([lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]],m)
        for i,(s,t) in enumerate(coins):
            u, v = coins[(i+1)%4]
            b.face([(*tourne(x,d,a,s*e0,t*eave),ze-.06*k),(*tourne(x,d,a,u*e0,v*eave),ze-.06*k),
                    (*tourne(x,d,a,u*e0,v*eave),ze),(*tourne(x,d,a,s*e0,t*eave),ze)],'Bois sombre')
        return zr
    cut = croupe*span*slope
    zh, vh, back = zr-cut, cut/slope, .62*cut/slope
    for s in (1,-1):
        def at(u, v, h):
            return *tourne(x,d,a,s*u,s*v), h
        b.face([at(-o,-eave,ze),at(o,-eave,ze),at(o,-knee,zk),at(-o,-knee,zk)],m)
        b.face([at(-o,-eave,ze-.06*k),at(o,-eave,ze-.06*k),at(o,-eave,ze),at(-o,-eave,ze)],'Bois sombre')
        first = [at(o,-vh,zh),at(o-back,0,zr),at(back-o,0,zr),at(-o,-vh,zh)] if croupe else [at(o,0,zr),at(-o,0,zr)]
        b.face([at(-o,-knee,zk),at(o,-knee,zk)]+first,m)
        if croupe:
            b.face([at(o,-vh,zh),at(o,vh,zh),at(o-back,0,zr)],m)
        f = Mur(b,x,d,a+s*pi/2,w/2)
        if pignon:
            f.plat([(-span,z),(span,z)]+([(vh,zh-.05*k),(-vh,zh-.05*k)] if croupe else [(0,zr-.05*k)]),0,pignon)
        rive = [(-eave,ze),(-knee,zk)]+([(-vh,zh),(vh,zh)] if croupe else [(0,zr)])+[(knee,zk),(eave,ze)]
        for (p,q),(u,v) in zip(rive,rive[1:]):
            b.face([f.at(p,q-.09*k,saillie*k),f.at(u,v-.09*k,saillie*k),f.at(u,v,saillie*k),f.at(p,q,saillie*k)],'Bois sombre')
    return zr


def lucarnes(f, zr, slope, w, p, n, k, r, m, mur):
    """A row of n small gabled dormers. f passes through the ridge, zr is its height."""
    s, h, z = .36*k, .34*k, zr-p*slope
    q = p-h/max(.2,slope-.42)
    for i in range(n):
        u = (w-.5*k)*((i+.5)/n-.5)
        f.plat([(u-s/2,z-.03*k),(u+s/2,z-.03*k),(u+s/2,z+h),(u-s/2,z+h)],p,mur)
        for t,out,mat in ((.33,.02,r.choice(vitres)),(.03,.03,'Cadre')):
            f.plat([(u-t*s,z+.07*k),(u+t*s,z+.07*k),(u+t*s,z+.84*h),(u-t*s,z+.84*h)],p+out*k,mat)
        e = .7*s
        f.b.face([f.at(u-e,z+h-.03*k,p+.08*k),f.at(u+e,z+h-.03*k,p+.08*k),f.at(u+e,zr-q*slope+.02*k,q),f.at(u-e,zr-q*slope+.02*k,q)],m)
        f.b.face([f.at(u-e,z+h-.08*k,p+.08*k),f.at(u+e,z+h-.08*k,p+.08*k),f.at(u+e,z+h-.03*k,p+.08*k),f.at(u-e,z+h-.03*k,p+.08*k)],'Bois sombre')
        for o in (-1,1):
            f.b.face([f.at(u+o*s/2,z,p),f.at(u+o*s/2,zr-q*slope,q),f.at(u+o*s/2,z+h,p)][::o],mur)


def souche(b, x, d, z, h, k, r, m='Pierre taillée'):
    """A chimney stack under a small tiled lid or with clay pots."""
    b.block(x,d,z+h/2,.24*k,.2*k,h,m)
    b.block(x,d,z+h+.02*k,.3*k,.26*k,.05*k,'Pierre taillée')
    if r.random() < .5:
        for s in (-1,1):
            b.vertical(x+s*.06*k,d,z+h+.04*k,z+h+.16*k,.038*k,'Tuile 4',n=6)
    else:
        for s in (-1,1):
            b.block(x+s*.1*k,d,z+h+.09*k,.04*k,.2*k,.1*k,m)
        b.block(x,d,z+h+.16*k,.32*k,.28*k,.045*k,'Tuile 1')


def balcon(f, u, z, w, r, k, fleurs=True):
    """A narrow iron balcony, or a timber one with geraniums over its rail."""
    p = .26*k
    f.barre(u,z-.05*k,w,.05*k,p,'Bois sombre')
    for i in range(round(w/(.09*k))+1):
        t = u-w/2+i*w/round(w/(.09*k))
        f.b.tube(f.at(t,z,p-.02*k),f.at(t,z+.32*k,p-.02*k),.008*k,'Fer',n=3)
    f.b.tube(f.at(u-w/2,z+.33*k,p-.02*k),f.at(u+w/2,z+.33*k,p-.02*k),.014*k,'Fer',n=4)
    if fleurs:
        n = max(3,round(w/(.1*k)))
        m = r.choice(('Fleur géranium','Fleur géranium_rose','Fleur pétunia'))
        f.barre(u,z+.17*k,.94*w,.1*k,p+.07*k,'Feuille 1',p)
        for i in range(n):
            f.barre(u+((i+.5)/n-.5)*.94*w,z+r.uniform(.12,.22)*k,.085*k,.09*k,p+r.uniform(.07,.11)*k,(m,m,'Feuille 2')[i%3],p+.01*k)


def maison(b, x, d, a, w, q, h, r, *, mur, tuile=None, etages=4, baies=3, haut='long', bas='arcade', volet='Volet brun', fleurs=.3, balcons=(), k=1., fond=.4,
           pente_=1.05, store=None, cotes=(), pierre='Pierre taillée'):
    """A house of the old town. (x, d) is the middle of its front, h the height of the eaves, haut the shape of the roof:
    long (ridge along the street), pignon (gable towards it) or croupe (hipped). cotes lists the side walls with windows."""
    mur, tuile = 'Enduit '+mur if mur in ENDUITS else mur, tuile or r.choice(TUILE[:4])
    s = h/(etages+.14)
    rez = 1.14*s
    coffre(b,*tourne(x,d,a,0,q/2),a,w,q,-fond,h,mur)
    f = Mur(b,x,d,a)
    f.barre(0,-fond,w-.006,fond+.12*k,.026*k,pierre)
    if bas == 'arcade':
        n = max(1,round(w/(.95*k)))
        f.relief(carre(0,.12*k,w-.008,rez-.12*k),.018*k,pierre)
        for i in range(n):
            u, e = ((i+.5)/n-.5)*w*.97, .7*w/n
            f.plat(cintre(u,0.,e,.84*rez,7),.022*k,'Ombre')
            f.plat(cintre(u,.02*k,.82*e,.74*rez,7),.027*k,r.choice(('honey','amber','honey','smoke')))
            p, c = cintre(u,0.,e+.12*k,.84*rez+.06*k,7), cintre(u,0.,e,.84*rez,7)
            f.anneau(p[1:]+p[:1],c[1:]+c[:1],.045*k,'Pierre pâle')
    elif bas == 'boutique':
        t = r.choice((-1,1))
        f.relief(cintre(t*.33*w,0.,.2*w,.8*rez),.02*k,pierre)
        f.plat(cintre(t*.33*w,.02*k,.16*w,.74*rez),.026*k,r.choice(('Porte','Porte verte')))
        f.relief(carre(-t*.13*w,.1*k,.6*w,.68*rez),.03*k,r.choice(('Bois sombre','Volet vert','Volet rouge','Volet bleu')))
        for i in (-1,0,1):
            f.plat(carre(-t*.13*w+i*.19*w,.16*k,.17*w,.54*rez),.036*k,r.choice(('honey','amber','cool','honey')))
    else:
        f.relief(cintre(0,0.,.3*w,.86*rez),.03*k,pierre)
        f.plat(cintre(0,.02*k,.23*w,.79*rez),.036*k,r.choice(('Porte','Porte verte')))
        for t in (-1,1):
            fenetre(f,t*.34*w,.36*rez,.15*w,.36*rez,r,k,pierre)
    if store:
        z, n = .9*rez, 2*round(w/(.4*k))+1
        for i in range(n):
            p, e = ((i/n)-.5)*.94*w, ((i+1)/n-.5)*.94*w
            m = store if i%2 else 'Toile crème'
            b.face([f.at(p,z-.2*k,.42*k),f.at(e,z-.2*k,.42*k),f.at(e,z+.02*k,.05*k),f.at(p,z+.02*k,.05*k)],m)
            b.face([f.at(p,z-.27*k,.42*k),f.at(e,z-.27*k,.42*k),f.at(e,z-.2*k,.42*k),f.at(p,z-.2*k,.42*k)],m)
    f.barre(0,rez-.03*k,w-.004,.04*k,.034*k,pierre)
    larg = min(.27*k,.46*w/baies)
    for i in range(1,etages):
        z = rez+(i-1)*s
        petit = .72 if i == etages-1 and etages > 3 else 1.
        for j in range(baies):
            u = (j+.5-baies/2)*.92*w/baies
            fenetre(f,u,z+.23*s,larg,.56*s*petit,r,k,pierre if i == 1 else 'Cadre',volet,linteau=i == 1,fleurs=i not in balcons and r.random() < fleurs,place=.92*w/baies)
        if i in balcons:
            balcon(f,0,z+.2*s,.9*w,r,k)
    for t in cotes:
        g = Mur(b,*tourne(x,d,a,t*w/2,q/2),a+t*pi/2)
        n = max(1,round(q/(.8*k)))
        g.barre(0,-fond,q-.01,fond+.12*k,.026*k,pierre)
        for i in range(1,etages):
            for j in range(n):
                fenetre(g,(j+.5-n/2)*.92*q/n,rez+(i-1)*s+.23*s,larg,.54*s,r,k,'Cadre',volet,place=.92*q/n)
    c = tourne(x,d,a,0,q/2)
    if haut == 'pignon':
        zr = toit(b,*c,h,a+pi/2,q+.02*k,w/2,k,pente_,tuile,croupe=.34,saillie=.22,pignon=mur)
        fenetre(f,0,h+.12*k,.2*k,.3*k,r,k,'Cadre',volet,place=.6*k)
    elif haut == 'croupe':
        zr = toit(b,*c,h,a,w,q/2,k,pente_,tuile,croupe=1.)
    else:
        zr = toit(b,*c,h,a,w,q/2,k,pente_,tuile,saillie=.01,pignon=mur)
        lucarnes(Mur(b,*c,a),zr,pente_,w,.62*q/2,max(1,round(w/(1.05*k))),k,r,tuile,mur)
    for i in range(r.choice((2,2,3))):
        u, v = (-1)**i*w*r.uniform(.22,.4), q*r.uniform(.3,.72)
        o = abs(v-q/2) if haut != 'pignon' else abs(u)
        souche(b,*tourne(x,d,a,u,v),zr-o*pente_-.16*k,.55*k,k,r,r.choice(('Pierre taillée',mur,'Tuile 2')))
    return zr



# --- Plants, people and street furniture -------------------------------------------------

feuillage, fleurs, troncs, lanternes = {}, {}, city_parts(), city_parts()
VERTS = dict(platane=(1,3,4,5),tilleul=(1,2,3,4),saule=(2,3,4,5),sapin=(0,0,1,1))
HABITS = 'c8503c','f0e6d2','3f6d8f','d9a23c','6f8f5a','8d6b94','35455c','e3a08c','eeeae0','4a6f9c','d8708a'
PEAU, CHEVEUX, BAS = ('ebad87','d99a72','c1845a','9c6440'), ('49342a','322a23','c9a279','8a6a4c','d9d4cc'), ('293445','443b3a','4a595f','c9b79a')


def touffe(c, p, w, r, tones, n, size=.13, plat=.86):
    """A dark heart of foliage under a skin of loose leaves."""
    rows = []
    for i,(z,k) in enumerate(((-.78,.44),(-.24,.84),(.42,.78),(.84,.34))):
        ring = []
        for j in range(6):
            t, q = tau*(j+.31*i)/6, .9*w*k*r.uniform(.84,1.04)
            ring.append(p+Vector((cos(t)*q,sin(t)*q,plat*w*z)))
        rows.append(ring)
    rings(c,rows,f'Feuille {tones[0]}')
    for j in range(n):
        t, z = 2.4*j+r.uniform(-.4,.4), r.uniform(-.8,1.)
        q = sqrt(1-z*z)
        ray = Vector((q*cos(t),q*sin(t),z))
        at = p+Vector((ray.x,ray.y,plat*z))*w*r.uniform(.84,1.14)
        u = ray.orthogonal().normalized()
        v, s = ray.cross(u), r.uniform(0,tau)
        long = (u*cos(s)+v*sin(s))*w*size*r.uniform(1.2,1.9)
        flat = (v*cos(s)-u*sin(s)+ray*r.uniform(-.8,.8))*w*size
        c.face([at-long,at-flat,at+long,at+flat],f'Feuille {tones[r.choice((1,2,2,3,3) if z > .1 else (0,1,1,2))]}')


def arbre(x, d, h, espece='platane', n=12, leaves=116, z=0., groupe='Plane trees', size=.105, large=1.):
    c, r = feuillage.setdefault(groupe,city_parts()), Random(round(x*317)+round(d*1291))
    span = TreeSpan(x,d,z,c)
    fork = Vector((x+.03*h,d,z+.34*h))
    troncs.tube((x,d,z-.05),fork,.034*h,'Écorce',.022*h,n=6)
    for i in range(n):
        a, t = 2.4*i+r.uniform(-.2,.2), i/max(1,n-1)
        out = large*h*.27*sqrt(max(0.,1-(1.7*t-.62)**2))*r.uniform(.8,1.12) if t < .93 else 0.
        p, w = Vector((x+out*cos(a),d+out*sin(a),z+h*(.46+.4*t))), h*r.uniform(.14,.19)
        if i < 7:
            troncs.tube(fork,p,.013*h,'Écorce',.004*h,n=3)
        touffe(c,p,w,r,VERTS[espece],leaves,size)
    span.finish()


def buisson(x, d, w, espece='tilleul', leaves=26, z=0., groupe='Bank scrub'):
    c, r = feuillage.setdefault(groupe,city_parts()), Random(round(x*213)+round(d*911))
    span, a = TreeSpan(x,d,z,c), r.uniform(0,tau)
    for i,(o,k) in enumerate(((.1,.78),(.62,.56),(.7,.48))[:1 if w < .25 else 3]):
        touffe(c,Vector((x+o*w*cos(a+2.3*i),d+o*w*sin(a+2.3*i),z+.62*k*w)),k*w,r,VERTS[espece],leaves,.2)
    span.finish()


def petale(c, p, k, r, m):
    """A blossom or a leaf that looks up and towards us."""
    n = Vector((r.uniform(-.7,.7),r.uniform(-1.,-.25),r.uniform(.1,.9))).normalized()
    t, u = r.uniform(0,tau), n.orthogonal().normalized()
    u = u*cos(t)+n.cross(u)*sin(t)
    v = n.cross(u)*k
    u = u*k
    c.face([p+u,p+v,p-u,p-v],m)


def fleurir(groupe, points, tones, r, k=.05, vert=.42, racine=None):
    """Blossoms and leaves at the points. racine is the place of the box or bed they grow in."""
    c = fleurs.setdefault(groupe,city_parts())
    span = TreeSpan(*(racine or points[0]),c)
    for p in points:
        if r.random() < vert:
            petale(c,Vector(p),1.25*k*r.uniform(.8,1.3),r,f'Feuille {r.choice((1,2,2,3))}')
        else:
            petale(c,Vector(p),k*r.uniform(.8,1.25),r,'Fleur '+r.choice(tones))
    span.finish()


def massif_fleuri(x, d, w, q, tones, r, n=70, h=.22, a=0., z=.1, groupe='Terrace flowers', k=.05):
    """A bed or a crate full of flowers, w wide and q deep."""
    points = []
    for i in range(n):
        u, v = r.uniform(-.5,.5), r.uniform(-.5,.5)
        points.append((*tourne(x,d,a,u*w,v*q),z+h*(1-1.6*max(abs(u),abs(v))**2)*r.uniform(.55,1.)))
    fleurir(groupe,points,tones,r,k,racine=(x,d,z))


def personne(b, x, d, z, h, r, a=None, habit=None, chapeau=None, robe=.42):
    """Somebody on foot, h tall, who looks along (sin a, -cos a)."""
    q = Repere(b,x,d,z,r.uniform(0,tau) if a is None else a,h)
    peau, habit = r.choice(PEAU), habit or r.choice(HABITS)
    if r.random() < robe:
        q.tube((0,0,.2),(0,0,.56),.155,habit,.085,7)
        for s in (-1,1):
            q.tube((s*.045,0,0),(s*.045,0,.22),.03,peau,n=4)
    else:
        bas = r.choice(BAS)
        for s in (-1,1):
            q.tube((s*.055,0,0),(s*.045,0,.47),.043,bas,.052,4)
    q.tube((0,0,.45),(0,0,.8),.095,habit,.13,6)
    q.tube((0,0,.79),(0,-.01,.95),.055,peau,.08,6)
    q.tube((0,.012,.91),(0,.01,1.),.092,r.choice(CHEVEUX),.06,6)
    if h > .5:
        for s in (-1,1):
            e = (s*.18,-.05*r.random(),.58)
            q.tube((s*.125,0,.77),e,.035,habit,.028,4)
            q.tube(e,(s*.17,-.1*r.random(),.44),.026,peau,.022,4)
    if chapeau:
        lathe(q,0,0,[(.95,.17),(.965,.17)],chapeau,9)
        lathe(q,0,0,[(.967,.1),(1.05,.075)],chapeau,8)
    return q


def groupe_de(b, x, d, z, n, h, r):
    a = r.uniform(0,tau)
    for j in range(n):
        o = (j-(n-1)/2)*.42*h
        personne(b,x+o*cos(a),d+o*sin(a),z,h*r.uniform(.92,1.08)*(r.uniform(.62,1.) if j > 1 else 1.),r,chapeau='f0dcae' if r.random() < .14 else None)


def assis(b, x, d, z, a, k, r, habit=None):
    """Somebody who sits and looks along (sin a, -cos a)."""
    q = Repere(b,x,d,z,a,k)
    peau, habit, bas = r.choice(PEAU), habit or r.choice(HABITS), r.choice(BAS)
    q.tube((0,0,.02),(0,.04,.34),.09,habit,.11,6)
    for s in (-1,1):
        q.tube((s*.06,0,.07),(s*.09,-.24,.1),.05,bas,.04,5)
        q.tube((s*.09,-.24,.1),(s*.09,-.31,-.12),.038,bas,.028,4)
        q.tube((s*.11,.03,.31),(s*.14,-.13,.14),.028,habit,n=4)
    q.tube((0,.04,.34),(0,.03,.47),.055,peau,.075,6)
    q.tube((0,.05,.43),(0,.04,.53),.084,r.choice(CHEVEUX),.05,6)


def parasol(b, x, d, h, w, m, z=0.):
    b.vertical(x,d,z,z+h,.016*h,'Bois',n=5)
    lathe(b,x,d,[(z+.76*h,w),(z+.8*h,1.01*w)],'Laque blanche',8,pi/8)
    lathe(b,x,d,[(z+.803*h,1.02*w),(z+.92*h,.52*w),(z+1.02*h,.05*w)],m,8,pi/8)


def table(b, x, d, k, r, n=3, m='Toile crème', h=1.5, w=.9, pied=True):
    """A round café table with its guests, under a parasol of its own."""
    b.vertical(x,d,0.,.42*k,.03*k,'Fer',n=5)
    lathe(b,x,d,[(.42*k,.28*k),(.45*k,.28*k)],'Laque blanche',9)
    for i in range(2):
        b.vertical(x+(i-.4)*.2*k,d-.06*k,.451*k,.55*k,.028*k,('honey','Laque rouge')[i],n=5)
    for i in range(n):
        a = tau*(i+r.uniform(-.2,.2))/n+.4
        u, v = x+.5*k*cos(a), d+.5*k*sin(a)
        b.block(u,v,.12*k,.2*k,.2*k,.24*k,'Bois')
        assis(b,u,v,.24*k,a-pi/2,k,r)
    if m:
        parasol(b,x+.1,d+.12,h,w,m)
        if pied:
            b.vertical(x+.1,d+.12,.002,.06,.15,'Pierre taillée',n=8)


def banc(b, x, d, a, r, n=0):
    """A park bench that looks along (sin a, -cos a)."""
    q = Repere(b,x,d,0.,a,.72)
    for u in (-.5,.5):
        q.block(u,.02,.15,.05,.36,.3,'Fer')
        q.tube((u,.18,.28),(u,.26,.66),.02,'Fer',n=4)
    for v in (-.13,0.,.13):
        q.block(0,v,.318,1.3,.11,.035,'Bois')
    for z in (.45,.6):
        q.block(0,.215,z,1.3,.035,.1,'Bois')
    for i in range(n):
        assis(b,*q.point((i-(n-1)/2)*.5+r.uniform(-.06,.06),.02,.33),a+r.uniform(-.2,.2),.7,r)


def lanterne(x, d, z=0., h=1.7, puissance=0., paniers=False):
    """A cast-iron lamp post with a four-sided lantern. All share one mesh, and only some carry a real light."""
    b = lanternes
    lathe(b,x,d,[(z,.05*h),(z+.08*h,.034*h),(z+.18*h,.017*h),(z+.79*h,.012*h),(z+.81*h,.035*h)],'Fer',6)
    lathe(b,x,d,[(z+.812*h,.034*h),(z+.92*h,.062*h)],'opal',4,pi/4)
    lathe(b,x,d,[(z+.922*h,.076*h),(z+.98*h,.02*h),(z+1.01*h,.006*h)],'Fer',4,pi/4)
    if paniers:
        b.tube((x-.24,d,z+.66*h),(x+.24,d,z+.66*h),.011,'Fer',n=4)
        r = Random(round(x*97)+round(d*31))
        for s in (-1,1):
            lathe(b,x+s*.24,d,[(z+.5*h,.05),(z+.56*h,.1)],'Bois sombre',7)
            points = [(x+s*.24+.13*cos(2.4*i)*sqrt(i/26),d+.13*sin(2.4*i)*sqrt(i/26),z+.58*h+.1*(1-i/26)-.14*(i/26)**2*r.random()) for i in range(26)]
            fleurir('Trailing flowers',points,('géranium','géranium_rose','pétunia') if s > 0 else ('pétunia_blanc','géranium'),r,.045,racine=(x,d,z))
    if puissance:
        ob = lamp('Lanterne',xyz(x,d,z+.87*h),puissance,.1*h,'ffc27c')
        for frame,phase in moments:
            key(ob.data,'energy',puissance*veille[phase],frame)


def projecteur(name, p, q, puissance, taille, tint='ffc887'):
    """A floodlight from p towards q."""
    ob = lamp(name,xyz(*p),puissance,taille,tint,xyz(*q))
    ob.visible_glossy = False                                   # no bright spot on the canal
    for frame,phase in moments:
        key(ob.data,'energy',puissance*veille[phase],frame)


def fuseau(b, stations, m, n=8):
    """A round body along u. Every station is (u, height of its centre, half width, half height)."""
    k = len(stations)
    b.add([(u,w*cos(tau*i/n),z+h*sin(tau*i/n)) for u,z,w,h in stations for i in range(n)],
          [(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for j in range(k-1) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(k*n-n,k*n))],m)


def coque(b, l, w, h, m, dedans='Bois gris', releve=.3, bout=.34, n=12, fond=-.16, liston='Bois sombre', bande_=None):
    """An open boat with a flat bottom along u, its water line at 0. Returns the height of its floor."""
    st = []
    for i in range(n+1):
        t = 2*i/n-1
        e = abs(t)
        p, g = w/2*(bout+(1-bout)*(1-e**2.6)**.7), h+releve*e**2.4
        f = fond+.6*(g-fond)*max(0.,(e-.55)/.45)**2
        st.append((l/2*t,p,g,f))
    sol_ = lambda f: max(.05,f+.05)
    vs = [v for u,p,g,f in st for v in ((u,-.8*p,f),(u,.8*p,f),(u,p,g),(u,p-.05,g),(u,.76*p,sol_(f)),(u,-.76*p,sol_(f)),(u,.05-p,g),(u,-p,g))]
    for tones,mat in (((0,1,7),m),((2,6),liston),((3,4,5),dedans)):
        b.add(vs,[(8*j+i,8*j+(i+1)%8,8*j+8+(i+1)%8,8*j+8+i) for j in range(n) for i in tones],mat)
    for j,s in ((0,-1),(n,1)):                                  # both ends are decked over
        u, p, g, f = st[j]
        b.face([(u,-.8*p,f),(u,.8*p,f),(u,p,g),(u,-p,g)][::s],m)
        i = j-s
        a, c = st[i], st[j]
        b.face([(a[0],-a[1]+.05,a[2]-.012),(c[0],-c[1]+.02,c[2]-.012),(c[0],c[1]-.02,c[2]-.012),(a[0],a[1]-.05,a[2]-.012)][::s],'Bois')
    if bande_:
        for s in (-1,1):
            for a,c in zip(st,st[1:]):
                b.face([(a[0],s*(a[1]+.008),a[2]-.11),(c[0],s*(c[1]+.008),c[2]-.11),(c[0],s*(c[1]+.012),c[2]-.015),(a[0],s*(a[1]+.012),a[2]-.015)][::-s],bande_)
    return .05


def cygne(b, x, d, z, a, k, blanc=True):
    """A swan that swims along (cos a, sin a), or one of its grey young."""
    q, m = Repere(b,x,d,z,a,k), 'Laque blanche' if blanc else 'b9ada0'
    fuseau(q,((-.56,.26,.03,.03),(-.4,.16,.15,.1),(-.1,.13,.2,.17),(.2,.1,.16,.14),(.36,.1,.06,.06)),m)
    for s in (-1,1):                                            # wings a little raised
        q.add([(-.52,s*.05,.3),(-.3,s*.19,.2),(.12,s*.2,.18),(.1,s*.08,.31),(-.24,s*.06,.37)],[(0,1,2,3,4)[::-s]],m)
    cou = (.28,0.,.14),(.4,0.,.3),(.37,0.,.5),(.43,0.,.62)
    for p,o,e in zip(cou,cou[1:],(.07,.05,.045)):
        q.tube(p,o,e,m,.8*e,6)
    q.tube((.41,0.,.62),(.54,0.,.585),.06,m,.035,6)
    q.tube((.54,0.,.585),(.63,0.,.55),.03,'Fleur souci' if blanc else 'Ombre',.012,4)


def canard(b, x, d, z, a, k, r):
    q = Repere(b,x,d,z,a,k)
    m, t = (('b9aa94','2f6b4f') if r.random() < .5 else ('8a6f52','8a6f52'))
    fuseau(q,((-.5,.24,.03,.03),(-.3,.12,.16,.12),(.1,.1,.17,.14),(.34,.1,.05,.06)),m,7)
    q.tube((.24,0.,.16),(.3,0.,.36),.065,t,.09,6)
    q.tube((.32,0.,.34),(.52,0.,.31),.045,'Fleur souci',.03,4)


def ecume(b, x, y, a, l, w, z, fine=False):
    """A sliver of foam, 2l long and 2w wide."""
    c, s = cos(a), sin(a)
    b.face([(x-l*c,y-l*s,z),(x+w*s,y-w*c,z),(x+l*c,y+l*s,z),(x-w*s,y+w*c,z)],'Écume fine' if fine else 'Écume')


def sillage(q, l, w, r, n=40, long=3., ouvert=.3):
    """The wake of a boat that points along u, l long and w wide."""
    for i in range(n):
        t = r.random()**1.3
        s = r.choice((-1,1))
        v = s*(.42*w+ouvert*l*t*long/3)+r.uniform(-.06,.06)*l*(.3+t)
        ecume(q,l*(.36-1.*t*long/2),v,-s*.24+r.uniform(-.1,.1),l*r.uniform(.03,.08)*(1.25-t),l*.008*(1.4-t),.03+.0006*(i%9),i%3 > 0)
    for i in range(n//2):
        t = r.random()
        ecume(q,-l*(.5+.5*t*long/2),r.uniform(-.3,.3)*w,r.uniform(-.3,.3),l*r.uniform(.02,.06),l*.008,.036+.0006*(i%7),i%2 > 0)


# --- Water, quays and weirs --------------------------------------------------------------

def nappage(name, X, D, Z, keep, mat, lage=None, doux=True):
    """A grid of ground or water. keep marks its cells, lage adds three values to every corner."""
    n = X.shape[1]
    i, j = np.nonzero(keep)
    used, quads = np.unique(np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1),return_inverse=True)
    x, d, z = (np.broadcast_to(v,X.shape).ravel()[used].tolist() for v in (X,D,Z))
    ob = mesh(name,[xyz(*p) for p in zip(x,d,z)],quads.reshape(-1,4).tolist(),mat,doux)
    if lage:
        ob.data.attributes.new('Lage','FLOAT_VECTOR','POINT').data.foreach_set(
            'vector',np.stack([np.broadcast_to(v,X.shape).ravel()[used] for v in lage],1).astype(np.float32).ravel())
    return ob


def bande(b, paths, m):
    """Faces between neighbouring paths, laid from the left of the line to its right."""
    for p,q in zip(paths,paths[1:]):
        for i in range(len(p)-1):
            b.face([p[i],q[i],q[i+1],p[i+1]],m)


def coupes(line, profil):
    """Paths along a line. profil lists (metres to the right, height)."""
    rows = []
    for (x,d),(p,q),(u,v) in zip(line,[line[0],*line],[*line[1:],line[-1]]):
        l = hypot(u-p,v-q)
        rows.append([(x+o*(v-q)/l,d-o*(u-p)/l,z) for o,z in profil])
    return [list(p) for p in zip(*rows)]


TURN = -.13                                                     # the Palais shows us its sunny side
ILE = (.6,.7)
ile = lambda u, v: tourne(*ILE,TURN,u,v)
# The island from its blunt bow round to the stern, anticlockwise.
PROUE = [(.34,-7.5),(1.9,-4.9),(3.35,-2.3),(3.6,2.4),(3.3,7.4),(-2.7,7.6),(-3.05,1.6),(-2.85,-2.3),(-1.55,-5.),(-.34,-7.5)]
NEZ_G, NEZ_D = ile(-.5,-7.1), ile(.5,-7.1)
SEUIL_G, SEUIL_D = quai_g(8.6,-.06)[:2], quai_d(8.4,-.06)[:2]    # where the weirs meet the quays
SEUIL = [SEUIL_G,NEZ_G,NEZ_D,SEUIL_D]
seuil = lambda x: np.interp(x,[p[0] for p in SEUIL],[p[1] for p in SEUIL])

group('10  •  Le Thiou et le lac')


def eaux():
    """Clear water over pale gravel: turquoise in the canal, deep blue-green out on the lake."""
    g = bd._Graph(material('Fjord'))
    lage = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Lage').outputs['Vector']).outputs
    rive, large, fil = lage
    P = g.node('NewGeometry').outputs['Position']
    def tache(scale, detail, low, high, stretch=(1.,1.,1.)):
        at = g.node('VectorMath',P,stretch,operation='MULTIPLY').outputs[0]
        return g.node('MapRange',g.node('TexNoise',at,None,scale,detail,.6).outputs[0],low,high,0.,1.).outputs[0]
    ton = g.blend(tache(.34,4.,.32,.7),color('229f9b'),color('49c0b1'))
    ton = g.blend(g.math('MULTIPLY',tache(1.9,5.,.54,.68,(1.6,.7,1.)),.4),ton,color('237f6a'))                 # weeds that wave in the current
    ton = g.blend(g.math('MULTIPLY',rive,.6),ton,color('b9e4cd'))
    lac = g.blend(tache(.16,4.,.35,.66,(.5,1.8,1.)),color('0f7488'),color('2ba6ac'))
    lac = g.blend(g.math('MULTIPLY',rive,.45),lac,color('6fcdbf'))
    lac = g.blend(fil,lac,color('2f86a6'))
    g.set(g.bs.inputs['Base Color'],g.blend(large,ton,lac))
    g.bs.inputs['Metallic'].default_value = 0.
    g.bs.inputs['Roughness'].default_value = .16
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .016
    rides = lambda X, D: .0035*np.sin(1.3*X+1.9*D+.7*np.sin(.8*X+.9*D))+.0035*np.sin(2.3*X+4.4*D+.7*np.cos(1.9*D))
    coins = lambda v: np.stack((v[:-1,:-1],v[1:,:-1],v[:-1,1:],v[1:,1:]))
    # Below the weirs. The sheet ends under their apron.
    X, D = np.meshgrid(np.arange(-7.2,8.41,.4),np.arange(-86.,-2.,.4),indexing='ij')
    l, r, w = -jardin(X,D), -ville(X,D), seuil(X)-.2
    D2 = np.minimum(D,w)
    keep = coins((l > -.5)&(r > -.5)).any(0)&coins(D < w+.4).any(0)
    bord = np.minimum(np.maximum(l,0),np.maximum(r,0))
    nappage('Inlet',X,D2,AVAL+rides(X,D2),keep,'Fjord',(np.exp(-bord/.55),0*X,0*X))
    # Above them, both arms and the lake.
    xs = np.concatenate((np.arange(-46.,-21.,1.),np.arange(-21.,12.,.4),np.arange(12.,47.,1.)))
    ds = np.concatenate((np.arange(-8.,20.,.4),20.+58.*np.linspace(0.,1.,70)**1.2))
    X, D = np.meshgrid(xs,ds,indexing='ij')
    w = seuil(X)
    D2 = np.maximum(D,w)
    l, r = -jardin(X,D2), -ville(X,D2)
    keep = coins((l > -.6)&(r > -.6)).any(0)&coins(D > w-.4).any(0)
    Z = np.array([nappe(float(d)) for d in ds])[None,:]+rides(X,D2)*np.clip(1.3-D2/40.,.2,1.)
    bord = np.minimum(np.maximum(l,0),np.maximum(r,0))
    nappage('Lac',X,D2,Z,keep,'Fjord',(np.exp(-bord/.7),lisse((D2-9.)/9.),.8*lisse((D2-26.)/50.)))


eaux()

group('11  •  Quais')


def pave(name, tons, herbe=True, sable=False):
    """Paving set out along the quay: pale flags at the edge, setts behind them. Lawns lie in the same sheet."""
    g = bd._Graph(surface(name,tons[1],.86,texture=('8c8478',(2.6,2.8,3.3),.005)))
    s, o, q = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Lage').outputs['Vector']).outputs
    mal = lambda a, b: g.math('MULTIPLY',a,b)
    P = g.node('NewGeometry').outputs['Position']
    def dalle(at, w, h, mortier, ton='ffffff', autre='e3dace'):
        t = g.node('TexBrick',at)
        for k,v in {'Color1':color(ton),'Color2':color(autre),'Mortar':color(mortier),'Scale':1.,'Mortar Size':.008,'Brick Width':w,'Row Height':h}.items():
            t.inputs[k].default_value = v
        return t.outputs['Color']
    bord = g.math('LESS_THAN',o,.62)
    ton = g.blend(bord,color(tons[1]),color(tons[0]))
    ton = g.blend(g.node('MapRange',g.noise(.42,3.),.4,.62,0.,.6).outputs[0],ton,color(tons[2]))
    ton = g.blend(bord,ton,color(tons[0]))
    ton = g.blend(g.math('LESS_THAN',g.math('FRACT',g.math('DIVIDE',s,3.6)),.085),ton,color(tons[0]))
    along = g.node('CombineXYZ',s,o,0.).outputs[0]
    flach = g.node('VectorRotate',P,rotation_type='Z_AXIS')
    flach.inputs['Angle'].default_value = .5
    joints = g.blend(bord,dalle(flach.outputs[0],.3,.17,'9d9284'),dalle(along,.72,.31,'a2978a'))
    ton = g.blend(.8,ton,joints,'MULTIPLY')
    if sable:
        gravier = g.blend(g.noise(7.,4.),color('cfae78'),color('e6cc98'))
        ton = g.blend(g.math('GREATER_THAN',q,-.16),ton,color('cfc6b4'))
        ton = g.blend(g.math('GREATER_THAN',q,0.),ton,gravier)
    if herbe:
        # q is the distance to the edge of the nearest lawn, positive on the grass.
        gras = g.blend(g.noise(.9,4.),color('5f8a3a'),color('a3ba5a'))
        gras = g.blend(g.node('MapRange',g.noise(6.,3.),.4,.7,0.,.35).outputs[0],gras,color('4c7433'))
        ton = g.blend(g.math('GREATER_THAN',q,-.07),ton,color('d3cab8'))
        ton = g.blend(g.math('GREATER_THAN',q,0.),ton,gras)
    g.set(g.bs.inputs['Base Color'],g.blend(1.,ton,g.node('MapRange',g.noise(1.1,4.),.3,.7,.86,1.05).outputs[0],'MULTIPLY'))
    return name


def sol(line, champ, xs, ds, mat, ou, gazon=None):
    """Level ground behind a quay. The corners that would hang over the water are drawn back to its edge."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    t, e = champ(X,D), .1
    gx, gd = champ(X+e,D)-champ(X-e,D), champ(X,D+e)-champ(X,D-e)
    l, pull = np.maximum(np.hypot(gx,gd),1e-6), np.maximum(0.,-t)
    P, Q = X+gx/l*pull, D+gd/l*pull
    terre, libre = t > 0, ou(X,D)|(t <= 0)
    coins = lambda v: np.stack((v[:-1,:-1],v[1:,:-1],v[:-1,1:],v[1:,1:]))
    keep = coins(terre).any(0)&coins(libre).all(0)
    q = gazon(P,Q) if gazon else 0*P-9.
    return nappage('Road bed',P,Q,0*P,keep,mat,(le_long(line,P,Q),np.maximum(t,0.),q),False)


def pelouses(X, D):
    """The lawns of the Jardins de l'Europe between their paths, and the Pâquier behind the Canal du Vassé."""
    q = np.minimum(np.minimum(jardin(X,D)-.9,D+8.2),30.-X)
    for (a,b),(u,v),w in (((-6.6,-8),(-10.5,-1.5),.55),((-10.5,-1.5),(-7.6,6.),.5),((-7.6,6.),(-7.,11.6),.45),((-10.5,-1.5),(-17.,-3.),.55),((-7.6,6.),(-6.4,1.5),.45),
                          ((-21.,-8),(-20.,6.),.6),((-20.,6.),(-12.4,12.3),.5),((-20.,6.),(-34.,9.),.6)):
        t = np.clip(((X-a)*(u-a)+(D-b)*(v-b))/((u-a)**2+(v-b)**2),0.,1.)
        q = np.minimum(q,np.hypot(X-a-t*(u-a),D-b-t*(v-b))-w)
    return q


PLACE = 16.8, -29.4, 3.9, 9., .14                              # the gravel court of the market square: middle, half sizes, bearing


def gravier(X, D):
    x, d, w, l, a = PLACE
    u, v = (X-x)*cos(a)+(D-d)*sin(a), (D-d)*cos(a)-(X-x)*sin(a)
    return 1.2-np.hypot(np.maximum(np.abs(u)-w+1.2,0.),np.maximum(np.abs(v)-l+1.2,0.))+np.minimum(np.maximum(np.abs(u)-w+1.2,np.abs(v)-l+1.2),0.)*-1.


sol(GAUCHE,jardin,np.arange(-36.,-3.,.5),np.arange(-86.,21.,.5),pave('Pavés du jardin',('d9d0be','ad9f8b','bfb19d')),lambda x, d: x > -36.,pelouses)
# Carry the quay behind Rue Perrière to the next row of houses. At full
# tilt one could see the painted town through this corner of the pavement.
sol(DROITE,ville,np.arange(.4,36.,.5),np.arange(-86.,21.,.5),pave('Pavés du marché',('d9d0be','ad9d88','c1b29c'),False,True),
    lambda x, d: (d < 9.6)|((x < 7.4)&(d < 19.6)),gravier)


def murs_de_quai():
    b = city_parts()
    for line,s in ((GAUCHE,1),([p for p in DROITE if p[1] < 22],-1)):
        bande(b,coupes(line,[(o*s,z) for o,z in ((0.,.012),(.1,-1.9))][::s]),'Pierre du quai')
        bande(b,coupes(line,[(o*s,z) for o,z in ((-.2,-.05),(-.2,.07),(.07,.07),(.07,-.06),(.0,-.07))][::s]),'Pierre taillée')
        bande(b,coupes([p for p in line if p[1] < -3.],[(o*s,z) for o,z in ((.064,-1.02),(.082,-1.34))][::s]),'Mousse')
    b.draw('Murs du Thiou',0,0,0)


murs_de_quai()


def deversoirs():
    """Two low weirs run back from the bow to the quays. A thin band of white water falls over each."""
    b, r = city_parts(), Random(5)
    for (p,q),n in (((SEUIL_G,NEZ_G),15),((NEZ_D,SEUIL_D),20)):
        a, l = atan2(q[1]-p[1],q[0]-p[0]), hypot(q[0]-p[0],q[1]-p[1])
        f = Repere(b,*p,0.,a)
        f.add([(-.4,-.02,AMONT+.012),(l+.4,-.02,AMONT+.012),(l+.4,-.12,AMONT-.012),(-.4,-.12,AMONT-.012),(l+.4,-.62,AVAL+.02),(-.4,-.62,AVAL+.02)],
              [(3,2,1,0),(5,4,2,3)],'Nappe')
        f.add([(-.4,.05,AMONT-.6),(l+.4,.05,AMONT-.6),(l+.4,-.02,AMONT+.012),(-.4,-.02,AMONT+.012)],[(3,2,1,0)],'Pierre du quai')
        z = lambda v: AMONT-.012+(AVAL+.02-AMONT+.012)*(v-.12)/.5
        for j in range(5):                                      # streaks in five layers, so that none share a plane
            u = -.12+.03*j
            while u < l+.1:
                w, v0 = r.uniform(.01,.034), r.uniform(.12,.2 if j > 2 else .42)
                v1 = v0+r.uniform(.1,.42 if j > 2 else .22)
                f.face([(u-w,-v0,z(v0)+.008+.005*j),(u-.6*w,-v1,z(v1)+.008+.005*j),(u+.6*w,-v1,z(v1)+.008+.005*j),(u+w,-v0,z(v0)+.008+.005*j)],'Écume' if j%2 else 'Écume fine')
                u += w*2+r.uniform(.01,.09)
        for j in range(6):                                      # the roll of foam at the foot
            v, u = .63+.07*j, -.1+.04*j
            while u < l+.1:
                w, e = r.uniform(.07,.2)*(1.25-.09*j), r.uniform(.02,.045)
                f.face([(u-w,-v,AVAL+.02+.005*j),(u,-v-e,AVAL+.02+.005*j),(u+w,-v,AVAL+.02+.005*j),(u,-v+e,AVAL+.02+.005*j)],'Écume' if j < 4 else 'Écume fine')
                u += 2*w+r.uniform(0.,.05+.09*j)
    b.draw('Seuils du Thiou',0,0,0)


surface('Nappe','bfe8e0',.2,texture=('5cb8b4',(9.,2.2,2.),.01))
deversoirs()

group('12  •  Palais de l’Isle')


def elargir(poly, e):
    """Move every side of an anticlockwise polygon outwards by e."""
    out, n = [], len(poly)
    for i in range(n):
        (a,b), (p,q), (u,v) = poly[i-1], poly[i], poly[(i+1)%n]
        k, l = hypot(p-a,q-b), hypot(u-p,v-q)
        n1, n2 = ((q-b)/k,(a-p)/k), ((v-q)/l,(p-u)/l)
        c = 1+n1[0]*n2[0]+n1[1]*n2[1]
        out.append((p+e*(n1[0]+n2[0])/c,q+e*(n1[1]+n2[1])/c))
    return out


def grille(f, u, z, w, h, r, m='Pierre pâle', vitre=None):
    """A small window in a stone frame behind iron bars."""
    f.relief(carre(u,z-.07,w+.16,h+.14),.03,m)
    f.barre(u,z-.12,w+.26,.05,.06,m)
    f.plat(carre(u,z,w,h),.036,vitre or r.choice(('Ombre','cool','smoke','honey','cool','amber')))
    n = max(1,round(w/.13)-1)
    for i in range(n):
        f.b.tube(f.at(u+((i+1)/(n+1)-.5)*w+.004,z,.055),f.at(u+((i+1)/(n+1)-.5)*w+.004,z+h,.055),.012,'Fer',n=3)
    for t in (.36,.71):
        f.b.tube(f.at(u-w/2,z+t*h,.068),f.at(u+w/2,z+t*h,.068),.01,'Fer',n=3)


def chaine(b, x, y, a, z0, z1, m='Pierre taillée', pas=.21):
    """Dressed corner stones, long and short by turns. a is the bearing of the first of the two walls."""
    q, n = Repere(b,x,y,0.,a), round((z1-z0)/pas)
    h = (z1-z0)/n
    for i in range(n):
        l, w = (.36,.2) if i%2 else (.2,.36)
        q.block(-l/2+.014,w/2-.014,z0+(i+.5)*h,l,w,h-.022,m)


def palais():
    """A strong house of the 12th century on its island: a low bow, the main house, a square tower and a round stair."""
    b, r = city_parts(), Random(1132)
    q = Repere(b,*ILE,0.,TURN)
    mur, taille = 'Pierre grise', 'Pierre taillée'
    rings(q,[[(u,v,z) for u,v in elargir(PROUE,e)] for e,z in ((.42,-2.),(.3,-1.05),(.24,-.62),(.12,-.5),(.02,-.46))],mur)
    rings(q,[[(u,v,z) for u,v in elargir(PROUE,e)] for e,z in ((.33,-1.32),(.335,-1.12),(.27,-.72),(.262,-.7))],'Mousse',caps=False)
    # The bow, with a hipped roof that runs down to its point.
    proue = [(.34,-7.4),(1.86,-4.9),(3.2,-2.5),(-2.72,-2.5),(-1.5,-5.),(-.34,-7.4)]
    ha = 2.05
    rings(q,[[(u,v,z) for u,v in proue] for z in (-.5,ha)],mur,caps=False)
    e = [(u,v,ha-.07) for u,v in elargir(proue,.2)]
    A, B = (0.,-5.7,ha+1.02), (.22,-2.5,ha+1.62)
    n_d, m_d, r_d, r_g, m_g, n_g = e
    r_d, r_g = (r_d[0],-2.5,r_d[2]), (r_g[0],-2.5,r_g[2])
    for f in ((n_g,n_d,A),(n_d,m_d,A),(m_d,r_d,B,A),(r_g,m_g,A,B),(m_g,n_g,A)):
        q.face(f,TUILE[0])
    for p,s in ((n_g,n_d),(n_d,m_d),(m_d,r_d),(r_g,m_g),(m_g,n_g)):
        q.face([(*p[:2],p[2]-.07),(*s[:2],s[2]-.07),s,p],'Bois sombre')
    for p,s in ((n_d,A),(n_g,A),(A,B)):
        q.tube((*p[:2],p[2]+.01),(*s[:2],s[2]+.01),.05,TUILE[3],n=5)
    f, l = Mur.entre(q,proue[5],proue[0])
    grille(f,0,.72,.24,.5,r,vitre='amber')
    f, l = Mur.entre(q,proue[0],proue[1])
    for u in (-.62,.55):
        grille(f,u,.95,.34,.46,r,vitre='honey' if u > 0 else 'cool')
        grille(f,u,-.05,.26,.32,r,vitre='Ombre')
    f, l = Mur.entre(q,proue[1],proue[2])
    # The water gate.
    f.relief(cintre(-.12,-.5,1.5,1.72,9),.05,taille)
    f.plat(cintre(-.12,-.44,1.16,1.5,9),.056,'Ombre')
    f.plat(cintre(-.12,-.44,.9,1.16,9),.062,'amber')
    for i in range(6):
        u = -.12+(i-2.5)*.19
        q.tube(f.at(u,-.44,.08),f.at(u,-.44+sqrt(max(0.,.58**2-(u+.12)**2))+.9,.08),.014,'Fer',n=3)
    for t in (0.,.42,.84):
        q.tube(f.at(-.69,-.3+t,.088),f.at(.45,-.3+t,.088),.013,'Fer',n=3)
    for i in range(3):
        f.barre(-.12,-.62-.17*i,1.5+.16*i,.17,.2+.2*i,taille)
    grille(f,.98,.95,.3,.46,r)
    f, l = Mur.entre(q,proue[3],proue[4])
    for u in (-.66,.5):
        grille(f,u,.95,.32,.46,r)
        grille(f,u,-.05,.24,.32,r,vitre='Ombre')
    f, l = Mur.entre(q,proue[4],proue[5])
    for u in (-.6,.6):
        grille(f,u,.95,.32,.46,r)
    # The main house behind it, under a steep roof with half hips.
    w, l, c, h = 6.2, 4.95, (.26,-.02), 4.85
    coffre(q,*c,0.,w,l,-.5,h,mur)
    zr = toit(q,*c,h,0.,w,l/2,1.,1.24,TUILE[1],croupe=.34,saillie=.1,pignon=mur,coyau=.2)
    f = Mur(q,c[0],c[1],0.,l/2)
    f.barre(.9,3.5,3.9,.07,.05,taille)
    for i,u in enumerate((-.24,.62,1.48)):                    # mullioned windows of the hall
        f.relief(carre(u,3.68,.6,.86),.035,'Pierre pâle')
        for s in (-1,1):
            for z,k in ((3.73,.44),(4.22,.26)):
                f.plat(carre(u+s*.135,z,.215,k),.042,'honey' if (i+s)%3 else 'cool')
        f.barre(u,3.6,.74,.07,.07,'Pierre pâle')
    lucarnes(Mur(q,c[0]+1.1,c[1],0.),zr,1.24,3.,1.62,2,1.25,r,TUILE[1],mur)
    for t in (-1,1):
        g = Mur(q,c[0],c[1],t*pi/2,w/2)
        for i,z in enumerate((.9,2.3,3.7)):
            for u in (-1.5,-.1,1.35):
                if not (i == 0 and u == -.1):
                    grille(g,u,z,.36,.5,r)
        grille(g,0.,h+.35,.3,.5,r,vitre='smoke')
        g.relief(cintre(-.1,-.5,1.3,2.15,9),.05,taille)         # doors to both bridges
        g.plat(cintre(-.1,-.02,.94,1.5,9),.056,'Ombre')
        g.plat(cintre(-.1,-.02,.7,1.2,9),.062,'amber')
    # The square tower on the shaded side.
    tw, tc, th = 2.45, (-1.78,-1.5), 7.15
    coffre(q,*tc,0.,tw,tw,-.5,th,mur)
    toit(q,*tc,th,0.,tw,tw/2,1.,1.95,TUILE[2],croupe=1.,coyau=.2)
    for a,vues in ((0.,((-.45,3.1,.3,.52),(.42,4.55,.32,.56),(-.35,5.95,.34,.56),(.42,5.95,.34,.56))),(-pi/2,((.1,1.,.3,.5),(-.3,3.,.3,.5),(.3,4.7,.3,.5),(0.,5.95,.34,.56))),
                   (pi/2,((-.4,5.95,.34,.56),(.36,5.95,.34,.56)))):
        f = Mur(q,*tc,a,tw/2)
        for u,z,o,p in vues:
            grille(f,u,z,o,p,r)
        f.barre(0,5.55,tw+.02,.08,.05,taille)
        f.barre(0,th-.1,tw+.02,.1,.07,taille)
    q.vertical(*tc,9.25,9.95,.022,'Fer',n=4)
    q.block(tc[0]+.16,tc[1],9.82,.34,.02,.16,'Laiton')
    # The round stair with its slits.
    x, y = 2.42, -2.72
    lathe(q,x,y,[(-.6,.78),(.5,.72),(6.1,.7)],mur,18)
    for z in (2.6,4.4,6.0):
        lathe(q,x,y,[(z,.735),(z+.08,.735)],taille,18)
    lathe(q,x,y,[(5.98,.9),(6.02,.92),(6.5,.62),(7.9,.03)],TUILE[4],18)
    q.vertical(x,y,7.85,8.35,.018,'Laiton',.005,5)
    for i,(a,z) in enumerate(((-.5,.7),(.3,1.75),(-.35,2.95),(.35,3.75),(-.15,4.75),(.5,5.3))):
        grille(Mur(q,x,y,a,.7),0,z,.17,.42,r,vitre=('honey','cool','amber')[i%3])
    # The lower wing towards the lake.
    coffre(q,.3,4.95,0.,5.7,5.,-.5,3.7,mur)
    toit(q,.3,4.95,3.7,pi/2,5.,2.85,1.,1.,TUILE[3],pignon=mur,croupe=.3)
    for t in (-1,1):
        g = Mur(q,.3,4.95,t*pi/2,2.85)
        for u in (-1.7,-.55,.6,1.75):
            fenetre(g,u,2.1,.36,.7,r,1.,'Pierre pâle','Volet brun',place=1.1)
            grille(g,u,.5,.32,.5,r)
    for x,y,z,h in ((1.95,1.1,6.4,1.5),(-1.1,.9,6.6,1.3),(.9,4.4,5.2,1.3),(2.6,-.5,6.,1.3)):
        souche(q,x,y,z,h,1.35,r)
    for (x,y),a,z0,z1 in ((proue[0],1.03,-.45,ha-.06),(proue[5],0.,-.45,ha-.06),((tc[0]-tw/2,tc[1]-tw/2),-pi/2,ha,th-.12),((tc[0]+tw/2,tc[1]-tw/2),0.,3.4,th-.12),
                          ((c[0]+w/2,c[1]-l/2),0.,-.45,h-.1),((c[0]+w/2,c[1]+l/2),pi/2,-.45,h-.1)):
        chaine(q,x,y,a,z0,z1)
    b.draw('Palais de l’Isle',0,0,0)


palais()

group('13  •  Vieille ville')


def rangee(nom, x, d, a, liste, seed, k=1.):
    """Houses shoulder to shoulder. (x, d) is the left end of the row, a its bearing."""
    for i,(w,h,mur,haut,options) in enumerate(liste):
        b = city_parts()
        m = tourne(x,d,a,w/2,0.)
        maison(b,*m,a,w-.01,2.5*k,h,Random(seed+i),mur=mur,haut=haut,k=k,**options)
        b.draw(f'{nom} • {i}',0,0,0)
        x, d = tourne(x,d,a,w,0.)


def rive_gauche():
    rangee('Quai de l’Isle',-13.9,-16.4,.2,(
        (2.05,4.2,'crème','long',dict(baies=2,volet='Volet vert',bas='boutique',store='Toile verte')),
        (1.95,4.6,'abricot','pignon',dict(baies=2,volet='Volet brun',balcons=(2,))),
        (2.2,4.1,'rose','long',dict(baies=3,volet='Volet gris',fleurs=.6)),
        (2.1,4.5,'ocre','pignon',dict(baies=2,volet='Volet vert',balcons=(1,),cotes=(1,)))),100)
    rangee('Rue Grenette',-24.4,-13.4,.05,(
        (2.3,4.3,'vert','long',dict(baies=3,volet='Volet brun')),
        (2.1,4.7,'saumon','pignon',dict(baies=2,volet='Volet vert')),
        (2.4,4.2,'jaune','long',dict(baies=3,volet='Volet bleu')),
        (2.2,4.5,'pêche','croupe',dict(baies=2,volet='Volet brun',cotes=(1,)))),120)
    rangee('Place Saint-François',-17.8,-47.4,.14,(
        (2.6,4.3,'ocre','long',dict(baies=3,volet='Volet brun')),
        (2.3,4.8,'vert','pignon',dict(baies=2,volet='Volet vert',balcons=(2,))),
        (2.6,4.4,'abricot','long',dict(baies=3,volet='Volet gris',fleurs=.6)),
        (2.4,4.7,'rose','pignon',dict(baies=2,volet='Volet brun',balcons=(1,2),cotes=(1,)))),140)


def rive_droite():
    rangee('Rue Perrière',6.9,4.2,.02,(
        (1.75,3.1,'saumon','pignon',dict(baies=2,volet='Volet vert',cotes=(-1,),balcons=(1,))),
        (1.9,3.4,'vert','long',dict(baies=3,volet='Volet brun')),
        (1.8,3.05,'ocre','long',dict(baies=2,volet='Volet vert',fleurs=.6)),
        (1.7,3.4,'crème','pignon',dict(baies=2,volet='Volet brun',balcons=(2,))),
        (2.1,3.1,'rose','long',dict(baies=3,volet='Volet gris')),
        (1.8,3.5,'jaune','croupe',dict(baies=2,volet='Volet vert')),
        (2.,3.1,'abricot','long',dict(baies=3,volet='Volet brun')),
        (2.2,3.3,'blanc','pignon',dict(baies=2,volet='Volet bleu'))),160,.84)


rive_gauche()
rive_droite()

bourg = bd.City('Annecy',745,near=9.,far=76.,top=RIVAGE+.004,turn=-.22,shrink=.36,cell=(6.6,5.4),storey=.5,pitch=.36,street=.42,haze=(.03,.4),start=6.)
bourg.hill(9.6,23.,8.4,3.3,8.).hill(21.,40.,9.,3.1,13.)


def chateau():
    """The castle of the counts of Geneva: massive grey towers, long tiled roofs and pale residential wings."""
    b, r = city_parts(), Random(1219)
    for x,y,w,h,s in ((-3.3,-.3,2.3,4.3,1.),(.75,.2,1.65,3.75,1.25),(4.3,-.1,1.5,3.1,1.2)):
        coffre(b,x,y,0.,w,w,-1.8,h,'Pierre grise')
        zr = toit(b,x,y,h,0.,w,w/2,1.,s,TUILE[1],croupe=1.,coyau=.16)
        for z in (1.75,h-.12):
            coffre(b,x,y,0.,w+.07,w+.07,z,z+.07,'Pierre taillée',True)
        for a in (0.,-pi/2,pi/2):
            f = Mur(b,x,y,a,w/2)
            for z in (.75,2.15,h-.75)[:2 if h < 3.4 else 3]:
                for u in ((-.28,.28) if w > 1.8 else (0.,)):
                    f.plat(carre(u*w,z-.04,.24,.44),.012,'Pierre pâle')
                    f.plat(carre(u*w,z,.16,.35),.02,r.choice(('Ombre','honey','cool')))
        b.vertical(x,y,zr-.05,zr+(.56 if w > 1.8 else .4),.015,'Fer',n=4)
    for x,y,w,l,h,m,n in ((-1.25,.4,2.5,1.6,2.5,'Enduit crème',5),(2.55,.5,2.2,1.5,2.15,'Enduit blanc',4),(6.5,.4,3.2,1.6,2.1,'Enduit crème',6)):
        coffre(b,x,y,0.,w,l,-1.8,h,m)
        zr = toit(b,x,y,h,0.,w,l/2,1.,1.3,TUILE[0],pignon=m,saillie=.03)
        lucarnes(Mur(b,x,y,0.),zr,1.3,w,.5*l/2,max(2,n//2),.95,r,TUILE[0],m)
        f = Mur(b,x,y,0.,l/2)
        for z in (.35,1.05,1.7):
            for i in range(n):
                u = (i+.5-n/2)*.92*w/n
                f.plat(carre(u,z-.03,.23,.4),.012,'Pierre pâle')
                f.plat(carre(u,z,.16,.33),.02,r.choice(('cool','smoke','honey')))
        for u in (-.32,.3):
            souche(b,x+u*w,y+.2,zr-.35,.7,1.,r)
    return b


def visitation():
    """The basilica of the Visitation above the town: pale stone, a dark roof and a tall slender bell tower."""
    b, m = city_parts(), 'Pierre pâle'
    coffre(b,1.,1.5,0.,1.6,3.6,-1.4,1.55,m)
    toit(b,1.,1.5,1.55,pi/2,3.6,.8,1.,1.,'Zinc',pignon=m,saillie=.03)
    for s in (-1,1):
        coffre(b,1.+s*1.15,1.6,0.,.72,3.2,-1.4,.8,m)
        b.face([(1.+s*1.56,-.05,.76),(1.+s*1.56,3.25,.76),(1.+s*.79,3.25,1.2),(1.+s*.79,-.05,1.2)][::s],'Zinc')
        for i in range(5):
            Mur(b,1.+s*.8,.5+.55*i,s*pi/2).plat(cintre(0,1.25,.17,.24),.012,'honey')
    f = Mur(b,1.,-.3,0.)
    f.plat(cintre(0,-.1,.42,.75),.012,'amber')
    f.plat(rond(0,1.35,.3),.012,'honey')
    x, y, w, h = -.42, .15, .86, 4.4
    coffre(b,x,y,0.,w,w,-1.4,h,m)
    for z in (1.6,2.9,h-.1):
        coffre(b,x,y,0.,w+.08,w+.08,z,z+.08,'Pierre taillée',True)
    for a in (0.,-pi/2,pi/2):
        f = Mur(b,x,y,a,w/2)
        for u in (-.2,.2):
            f.plat(cintre(u,3.15,.22,.95),.012,'honey')
            f.plat(cintre(u,1.85,.13,.5),.012,'Ombre')
    lathe(b,x,y,[(h,.64),(h+.1,.58),(h+1.9,.02)],'Zinc',4,pi/4)
    for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)):
        lathe(b,x+s*.37,y+t*.37,[(h+.05,.1),(h+.55,.01)],m,4,pi/4)
    b.vertical(x,y,h+1.8,h+2.4,.02,'Laiton',n=4)
    b.block(x,y,h+2.2,.2,.03,.03,'Laiton')
    return b


donjon = bourg.put(chateau(),9.4,22.,-.06,name='Château d’Annecy',haze=.08,scale=.95,flood=.3)
x, d = tourne(9.4,22.,-.06,-3.3*.95,-.3*.95)
tricolour('Drapeau du château',x+.02,d,donjon.location.z+.95*(4.3+1.03+.52),.56,('3a5fa0','f6f3ec','c8362e'),-.1,vertical=True)
bourg.put(visitation(),19.8,38.,-.1,name='Basilique de la Visitation',haze=.18,flood=.3)
bourg.fill(('old','old','quarter','villas'),where=lambda x, d: ville(x,d) > 1.2 and d > 8.6 and x > 4.4,fit=True,drape=True,lamps=0,leafy=.8,
           walls=('f0dcb8','e9c9a4','e7b9a0','f1ead9','d9d3bd','e4d6b0'),roofs=('8a5c47','795241','96694f','6d5144','84695a'),trees=('48683a','6f8f45','3a5a34','8f9f52'))
bourg.stats()

group('14  •  Montagnes')
TON = {k:np.array(color(v)[:3]) for k,v in dict(roche='b4ab9e',ombre='6b6d79',chaud='b89c7a',éboulis='cbc3b4',neige='fdfcfd',alpage='9aae5c',buisson='5d7347',
                                                sapin='2a4a31',épicéa='3c6340',hêtre='6f9443',clair='90ab50').items()}


def forêt(mat):
    """Draw trees where the third value of the attribute Lage says so, and thin beds in the bare limestone above them."""
    g = bd._Graph(mat)
    u, haut, bois = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Lage').outputs['Vector']).outputs
    mal = lambda a, b: g.math('MULTIPLY',a,b)
    ort = g.node('CombineXYZ',mal(u,18.),mal(haut,10.)).outputs[0]
    arbre = g.node('TexVoronoi',ort,None,1.,voronoi_dimensions='2D')
    travers = g.node('SeparateXYZ',g.node('VectorMath',ort,arbre.outputs['Position'],operation='SUBTRACT').outputs[0]).outputs
    clair = g.node('MapRange',travers[1],-.5,.55,.64,1.3).outputs[0]
    clair = mal(clair,g.node('MapRange',g.node('SeparateXYZ',arbre.outputs['Color']).outputs[0],0.,1.,.75,1.22).outputs[0])
    lits = g.node('TexNoise',g.node('CombineXYZ',mal(u,4.),g.math('ADD',mal(haut,9.),mal(u,1.4))).outputs[0],None,1.,4.,.62).outputs[0]
    nu = g.node('MapRange',lits,.34,.66,.84,1.14).outputs[0]
    facteur = g.math('ADD',mal(bois,clair),mal(g.math('SUBTRACT',1.,bois),nu))
    for n in list(g.nt.nodes):
        if n.type == 'VECT_MATH' and n.operation == 'SCALE' and n.inputs['Scale'].is_linked and n.inputs['Scale'].links[0].from_node.type == 'MAP_RANGE':
            g.set(n.inputs['Scale'],mal(n.inputs['Scale'].links[0].from_socket,facteur))
    return mat


def massif(name, profil, cotes, d, *, seed, haze, sky, foret, alpage, neige=(), fauteuil=None, u0=-31., u1=31., long=6.2, nw=86, dents=0., pas=.058):
    """A limestone massif over alps and woods, painted on the sky like backdrop.mountains(), whose light it shares.

    profil lists (u, height above the lake) in frame metres, cotes the ribs that lead down from it. foret and alpage are the
    upper limits of the woods and of the grass, neige the gullies that keep their snow as (u, lean, top, foot, width),
    fauteuil a cirque below the crest as (u, half its width, height of the seat)."""
    rng = Random(seed)
    px, ph = (np.array(v,float) for v in zip(*sorted(profil)))
    nu = round((u1-u0)/pas)
    us, ws = np.linspace(u0,u1,nu+1), long*np.linspace(0,1,nw+1)**1.05
    net = lambda v: np.clip(v,0.,1.)
    fond_ = net(np.interp(us,px,ph)/1.2)
    crete = np.interp(us,px,ph)+fond_*(.09*bd._fractal(us*1.3,us*0+3.1,seed,3)-(.16+dents)*np.abs(bd._fractal(us*3.1,us*0+9.4,seed+5,4,.62))+.05)
    U, W = np.meshgrid(us,ws,indexing='ij')
    t, nah = W/long, np.minimum(1.,W/1.4)
    H = np.interp(U+.5*bd._noise(U*.25,W*.3,seed+2)*nah,us,crete)
    pied = (.62*lisse(t/.62))*net(H/1.6)-1.*net((t-.94)/.06)
    doux = H*np.clip(1-t/.92,0,1)**1.4+pied
    forme = H*np.clip(1-t/.88,0,1)**1.5+pied
    for u in cotes:
        # Scree collects in the bowls between the ribs.
        h = float(np.interp(u,px,ph))
        for lean, reach, wo in ((rng.uniform(-.3,.3),1.,0.),(rng.choice((-1,1))*rng.uniform(.5,.75),rng.uniform(.6,.8),rng.uniform(.6,1.4))):
            quer = np.abs(U-u-lean*np.maximum(0,W-wo)-.8*bd._noise(W*.5,W*0+u+wo,seed+7)*nah)
            cote = h*np.clip(1-t/.88/reach,0,1)**rng.uniform(.8,.95)+pied-rng.uniform(.7,1.)*quer-.1*wo
            forme = np.maximum(forme,np.minimum(cote,H+.02))
    if fauteuil:
        # The seat of the armchair: a steep back, a level alp in front of it, two arms.
        a, b, siege = fauteuil
        masque = np.exp(-np.abs((U-a)/b)**4)
        dossier = H-(H-siege)*lisse(W/.75)-.16*np.maximum(0,W-.75)
        masque = masque*(1-lisse((W-1.7)/1.3))
        forme = forme+(np.minimum(dossier,H)-forme)*masque
    forme = forme+.18*bd._fractal(U*.8,W*.8,seed+11,4)*np.sin(pi*np.minimum(1.,t*1.12))**.7*net(H)
    bas = lisse((t-.3)/.3)
    forme = forme+(doux+.13*bd._fractal(U*.7,W*.7,seed+12,3)*net(H)-forme)*.8*bas
    step_u, step_w = us[1]-us[0], long/nw
    carve, cu, cw = (np.zeros_like(forme) for _ in range(3))
    gu, gw = np.gradient(forme,us,ws)
    creux = .46
    for k, tile in enumerate((.62,1.27,2.6,5.3)):
        h, a, b = bd._gullies(U*tile+3.7*k,W*tile,-1.35*gu-cu,-1.35*gw-cw,seed+17*k)
        carve = carve+creux*(h-.55)/tile*.6
        cu, cw, creux = cu+a*creux*1.2, cw+b*creux*1.2, creux*.54
    relief = forme+carve*np.clip(t*8,.12,1)*(1-.75*bas)*net(H*.8)
    if fauteuil:
        relief = relief-carve*.6*masque*lisse((W-.6)/.3)
    fleck = lambda f, g, k, n=4: bd._fractal(U*f,relief*g,seed+k,n)
    def misch(a, b, share):
        return a*(1-share[...,None])+b*share[...,None]
    hohl, mulde = (bd._blur(relief,max(2,round(w/step_u)))-relief for w in (.24,.8))
    fein, grob = (v/v[(t < .5)].std() for v in (hohl,mulde))
    grenze = foret+.45*fleck(.5,.4,23)+.42*fleck(3.3,2.6,24)-.1*grob
    bois = net((grenze-relief)/.14)
    lichtung = net((fleck(.85,1.9,51)-.24)/.06)*net((1.9-relief)/.4)                              # hamlets lie among meadows
    bois = bois*(1-.95*lichtung)
    relief = relief+.03*bois*(.4+1.1*bd._noise(U*8.1,W*7.3,seed+31)+.9*bd._noise(U*14.1,W*13.,seed+33))
    gu, gw = np.gradient(relief,us,ws)
    norm = np.sqrt(gu*gu+gw*gw+1)
    sonne = []
    for phase in ('evening','dawn','day'):
        x, w, z = bd._suns()[phase]
        sonne.append(net((-gu*x-gw*w+z)/norm)*bd._shadow(relief,step_u,step_w,(x,w,z)))
    offen = np.clip(1-.2*fein-.05*grob,.36,1.3)*(.7+.3/norm)
    fels = misch(TON['ombre'],TON['roche'],net(.68+1.1*bd._fractal(U*1.9+.5*relief,W*1.1+2.8*relief,seed+41,4)))
    fels = misch(fels,TON['chaud'],.5*net(1.5*fleck(.8,1.1,45)))
    fels = misch(fels,TON['éboulis'],net((alpage+.7+.5*fleck(1.3,.6,46)-relief)/.35)*net(.2+.5*grob))
    alm = misch(TON['alpage'],TON['buisson'],net(.3+3.4*fleck(4.2,5.,61)))
    flach = net((1.62-norm)/.3)
    ton = misch(fels,alm,net((alpage+.4*fleck(.6,.5,63)+.5*fleck(4.1,3.2,64,3)-.15*grob-relief)/.5)*(.35+.65*flach))
    gruen = misch(TON['sapin'],TON['épicéa'],net(.5+1.5*fleck(1.6,1.9,43)))
    gruen = misch(gruen,TON['hêtre'],.9*net((.62*foret-relief)/.5+1.2*fleck(1.4,1.7,73)))
    gruen = misch(gruen,TON['clair'],.6*net(4.*fleck(4.6,6.,71,3)-.9))
    ton = misch(ton,gruen,bois)
    schnee = np.zeros_like(relief)
    for k,(u,lehn,hoch,tief,breit) in enumerate(neige):
        lauf = net((hoch-relief)/(hoch-tief))
        rand = breit*(.4+1.*lauf**.7*(1-.5*lauf))*(1+.8*(bd._noise(relief*2.6+k,U*1.5,seed+91)-.5))
        weg = np.abs(U-u-lehn*(hoch-relief)-.35*(bd._noise(relief*1.1+3.*k,0*W+k,seed+77)-.5))
        schnee = np.maximum(schnee,net((rand-weg)/.05)*net((relief-tief)/.12)*net((hoch+.25-relief)/.3))
    if neige:
        schnee = np.maximum(schnee,net((fein+.8*grob+1.4*fleck(.9,.5,47)-2.1+.5*(relief-alpage-.6))/.35)*net((relief-alpage-.2)/.4))
    ton = misch(ton,TON['neige'],schnee)
    points = np.empty((nu+1,nw+2,3))
    grund = (.5-RIVAGE)*lens.rise
    for j in range(nw+1):
        depth = d-ws[j]/lens.scale(d)*.9
        v, a = grund+relief[:,j], depth-lens.d
        b = a*(v*lens.c-focus*lens.s)/(focus*lens.c+v*lens.s)
        points[:,j] = np.stack((lens.x+us*(a*lens.c-b*lens.s)/focus,0*us+depth,lens.z+b),1)
    points[:,-1] = points[:,-2]-(0,0,.6/lens.scale(d))
    luft = np.clip(haze+.16*net(1-relief/2.4)**1.3*(1-haze)*1.6,0,.97)
    voll = np.ones((nu+1,nw+1,1))
    daten = [np.concatenate((v,v[:,-1:]),1) for v in (np.concatenate((np.stack(sonne,-1),voll),-1),np.concatenate((ton,voll),-1),offen,luft,np.stack((U,relief,bois),-1))]
    welt = np.stack((C*points[...,0]+S*points[...,1],-S*points[...,0]+C*points[...,1],points[...,2]),-1)
    n = nw+2
    i, j = np.meshgrid(np.arange(nu),np.arange(nw+1),indexing='ij')
    k = (i*n+j).ravel()
    ob = mesh('Valley • '+name,welt.reshape(-1,3).tolist(),np.stack((k,k+1,k+n+1,k+n),1).tolist(),forêt(bd._painted(name,haze,sky,(9.,.13),'8f8f88')),True)
    for label, kind, slot, v in zip(('Sunlight','Tint','Openness','Mist','Lage'),('FLOAT_COLOR','FLOAT_COLOR','FLOAT','FLOAT','FLOAT_VECTOR'),('color','color','value','value','vector'),daten):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,v.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = False
    return bd.Range(lens,us,crete,nw,points)


bd.mountains('Alpes',[(-31,1.6),(-5,1.6),(-3.2,2.1),(-1.8,2.5),(-.6,2.3),(.6,2.75),(1.8,2.4),(3.,2.7),(4.2,2.45),(5.4,2.75),(6.8,2.3),(9,2.),(12,1.6),(31,1.4)],d=230.,foot=RIVAGE,haze=.46,sky=.25,snow=1.25,seed=9,detail=.66)
bd.mountains('Bauges',[(-31,.8),(-6,1.),(-4,1.6),(-2.6,1.95),(-1.,1.6),(.6,1.95),(2.4,1.7),(4.4,2.05),(6.6,1.8),(9.,2.),(12,1.5),(31,1.)],d=212.,foot=RIVAGE,haze=.36,sky=.18,seed=12,rugged=.8,detail=.66)
tournette = massif('La Tournette',[(-20,1.4),(-14.6,1.9),(-13.,2.4),(-11.8,3.),(-10.8,3.45),(-10.1,3.3),(-9.3,3.7),(-8.6,4.),(-7.9,4.12),(-7.2,4.02),(-6.62,4.12),(-6.55,4.42),(-6.1,4.45),(-6.02,4.05),
                                     (-5.4,3.85),(-4.8,3.5),(-4.4,2.95),(-3.7,2.65),(-3.,2.1),(-2.,1.6),(-1.,1.15),(.4,.7),(2.,.3),(4.,0.)],
                   (-13.,-10.8,-9.2,-6.3,-4.9,-3.4),186.,seed=21,haze=.13,sky=.09,foret=1.75,alpage=2.7,fauteuil=(-7.75,1.15,2.95),u0=-20.,u1=4.,
                   neige=((-10.3,.2,3.4,2.6,.16),(-9.5,-.2,3.6,2.9,.12),(-8.9,.25,3.7,2.7,.2),(-8.1,-.2,3.9,2.85,.26),(-7.4,.2,3.9,2.8,.28),(-6.8,-.15,4.,2.9,.2),(-5.6,.3,3.8,2.5,.2),(-4.9,-.2,3.3,2.4,.14)))
lanfon = massif('Dents de Lanfon',[(-31,2.),(-25,2.5),(-21.6,2.9),(-20.2,2.8),(-19.2,3.3),(-18.6,3.1),(-17.7,3.9),(-17.45,3.95),(-17.,3.1),(-16.3,3.5),(-15.85,4.25),(-15.6,4.25),(-15.2,3.2),(-14.5,3.6),
                                    (-14.15,4.1),(-13.9,4.05),(-13.5,3.1),(-12.8,3.35),(-12.4,3.3),(-11.9,2.5),(-10.9,2.),(-9.8,1.35),(-8.6,.8),(-7.4,.35),(-6.4,0.)],
                 (-24.,-20.,-17.5,-15.7,-14.,-12.6,-10.6),160.,seed=34,haze=.075,sky=.06,foret=2.1,alpage=2.55,u0=-31.,u1=-6.4,dents=.16)
bd.hills('Semnoz',[(-31,0.),(3,.1),(5.6,.9),(8.4,2.),(11,3.),(13.6,3.75),(16.4,4.2),(20,4.55),(23,4.7),(27,4.7),(31,4.6)],d=150.,foot=RIVAGE,haze=.24,sky=.08,seed=7,woods=('37583f','668448'),detail=.8)
bd.hills('Roc de Chère',[(-31,.35),(-20,.45),(-14,.5),(-11,.62),(-9,.9),(-7.8,.95),(-7.,.7),(-6.3,.3),(-5.8,.04),(-5.4,0.),(31,0.)],d=120.,foot=RIVAGE+.002,haze=.1,seed=15,skirt=0,detail=.8,lights=(44,-30.,-6.6))
bd.hills('Duingt',[(-31,0.),(-4.4,0.),(-4.,.06),(-3.3,.3),(-2.4,.42),(-1.4,.8),(0.,1.1),(2.,1.3),(6.,1.2),(31,1.)],d=112.,foot=RIVAGE+.003,haze=.12,seed=18,skirt=0,detail=.8)

group('15  •  Ponts')


def garde_corps(b, points, h=.4, m='Fer', pas=.16):
    """An iron railing over the points (x, d, z)."""
    for p,q in zip(points,points[1:]):
        p, q = Vector(p), Vector(q)
        n = max(1,round((q-p).length/pas))
        for z,e in ((h,.017),(.12*h,.01)):
            b.tube(p+up*z,q+up*z,e,m,n=4)
        for i in range(1,n):
            o = p.lerp(q,i/n)
            b.tube(o+up*.12*h,o+up*h,.007,m,n=3)
        b.tube(p,p+up*(h+.05),.02,m,n=5)
        b.tube(p+up*(h+.05),p+up*(h+.09),.028,m,.012,5)


def pont_de_pierre(name, p, q, w, bosse, seed, pierre='Pierre grise', gens=4, haut=.26):
    """A humped bridge of one stone arch between two banks, given as (x, d, z), with flowers along its parapets."""
    b, r = city_parts(), Random(seed)
    a, l = atan2(q[1]-p[1],q[0]-p[0]), hypot(q[0]-p[0],q[1]-p[1])
    f = Repere(b,p[0],p[1],0.,a)
    e, n, naissance, cle = .3, 18, AMONT-.02, min(p[2],q[2])+bosse-.24
    us = [e*i/2 for i in range(2)]+[e+(l-2*e)*i/n for i in range(n+1)]+[l-e+e*i/2 for i in range(1,3)]
    pave_ = lambda u: p[2]+(q[2]-p[2])*u/l+bosse*(1-(2*u/l-1)**2)
    voute = lambda u: naissance+(cle-naissance)*sqrt(max(0.,1-((u-l/2)/(l/2-e))**2))
    for s in (-1,1):
        for u,v in zip(us,us[1:]):
            plein = u < e-1e-6 or v > l-e+1e-6
            lo, hi = (-1.9,-1.9) if plein else (voute(u),voute(v))
            f.face([(u,s*w/2,lo),(v,s*w/2,hi),(v,s*w/2,pave_(v)+haut),(u,s*w/2,pave_(u)+haut)][::-s],pierre)
            f.face([(u,s*(w/2-.13),pave_(u)),(v,s*(w/2-.13),pave_(v)),(v,s*(w/2-.13),pave_(v)+haut),(u,s*(w/2-.13),pave_(u)+haut)][::s],pierre)
            c = [(u,s*(w/2+.035),pave_(u)+haut),(v,s*(w/2+.035),pave_(v)+haut),(v,s*(w/2-.165),pave_(v)+haut),(u,s*(w/2-.165),pave_(u)+haut)]
            f.add(c+[(x,y,z+.06) for x,y,z in c],[(4,5,6,7)[::-s],(0,1,5,4)[::-s],(3,2,6,7)[::s]],'Pierre taillée')
            if not plein:                                       # the ring of voussoirs
                k = .17
                out = lambda t: (l/2+(t-l/2)*(1+k/(l/2-e)),voute(t)+k)
                (x0,z0), (x1,z1) = out(u), out(v)
                f.face([(u,s*(w/2+.022),lo),(v,s*(w/2+.022),hi),(x1,s*(w/2+.022),z1),(x0,s*(w/2+.022),z0)][::-s],'Pierre pâle')
        for u in (0.,l):
            f.block(u,s*(w/2-.065),p[2]+haut/2+.02,.3,.3,haut+.16,'Pierre taillée')
            f.block(u,s*(w/2-.065),p[2]+haut+.125,.38,.38,.05,'Pierre pâle')
    for u,v in zip(us,us[1:]):
        f.face([(u,-w/2+.13,pave_(u)),(v,-w/2+.13,pave_(v)),(v,w/2-.13,pave_(v)),(u,w/2-.13,pave_(u))],'Pierre pâle')
        if u > e-1e-6 and v < l-e+1e-6:
            f.face([(u,w/2,voute(u)),(v,w/2,voute(v)),(v,-w/2,voute(v)),(u,-w/2,voute(u))],pierre)
    for s in (-1,1):
        for i in range(max(2,round(l/.62))):
            u = l*(i+.5)/max(2,round(l/.62))
            z = pave_(u)+haut
            f.block(u,s*(w/2+.1),z-.02,.5,.13,.11,'Bois sombre')
            pts = [f.point(u+r.uniform(-.28,.28),s*(w/2+.1+r.uniform(-.06,.12)),z+.1-.3*r.random()**2) for _ in range(34)]
            fleurir('Quayside planting',pts,(('géranium','géranium_rose'),('géranium','pétunia'),('pétunia_blanc','géranium_rose'))[i%3],r,.05,racine=f.point(u,0.,z))
    for i in range(gens):
        u = l*(.2+.6*(i+.5)/gens)
        personne(b,*f.point(u,r.uniform(-.2,.2),pave_(u)),.68*r.uniform(.94,1.06),r)
    b.draw(name,0,0,0)


ENTREE_G, ENTREE_D = ile(-2.93,-.1), ile(3.42,.08)              # the side doors of the Palais
PONT_G = min(((x,d) for x,d in GAUCHE if -4 < d < 5),key=lambda p: hypot(p[0]-ENTREE_G[0],p[1]-ENTREE_G[1]-.15))
PONT_D = min(((x,d) for x,d in DROITE if -4 < d < 5),key=lambda p: hypot(p[0]-ENTREE_D[0],p[1]-ENTREE_D[1]+.2))
pont_de_pierre('Pont du Palais',(PONT_G[0]-.12,PONT_G[1],.005),(ENTREE_G[0],ENTREE_G[1],-.005),1.35,.46,61)
pont_de_pierre('Passage de l’Isle',(ENTREE_D[0],ENTREE_D[1],-.005),(PONT_D[0]+.12,PONT_D[1],.005),1.15,.3,62,gens=1)


def pont_des_amours(p, q):
    """The Lovers' Bridge over the mouth of the Canal du Vassé: one light iron arch between stone piers."""
    b, r = city_parts(), Random(1907)
    a, l = atan2(q[1]-p[1],q[0]-p[0]), hypot(q[0]-p[0],q[1]-p[1])
    f, w, n = Repere(b,*p,0.,a), .8, 16
    pont = lambda u: .02+.62*(1-(2*u/l-1)**2)
    arc = lambda u: -.62+1.06*(1-(2*u/l-1)**2)
    us = [l*i/n for i in range(n+1)]
    for u,v in zip(us,us[1:]):
        f.add([(x,y,z+o) for o in (-.05,0.) for x,z in ((u,pont(u)),(v,pont(v))) for y in (-w/2,w/2)],[(4,6,7,5),(0,1,3,2),(0,2,6,4),(1,5,7,3)],'Bois gris')
    for s in (-1,1):
        y = s*(w/2-.03)
        for u,v in zip(us,us[1:]):
            f.tube((u,y,arc(u)),(v,y,arc(v)),.04,'Laque verte',n=5)
            f.tube((u,y,pont(u)-.07),(v,y,pont(v)-.07),.03,'Laque verte',n=4)
        for u in us[1:-1]:
            if pont(u)-arc(u) > .16:
                f.tube((u,y,arc(u)),(u,y,pont(u)-.07),.018,'Laque verte',n=4)
        garde_corps(f,[(u,y,pont(u)) for u in us[::2]],.36,'Laque verte',.1)
        for u in (0.,l):
            f.block(u-.1+.2*(u > 0),s*(w/2+.06),-.55,.62,.36,2.,'Pierre taillée')
            f.block(u-.1+.2*(u > 0),s*(w/2+.06),.48,.7,.44,.07,'Pierre pâle')
    for u,h in ((.3,.42),(.44,.44),(.5,.42),(.74,.4)):
        personne(b,*f.point(u*l,r.uniform(-.12,.12),pont(u*l)),h,r)
    b.draw('Pont des Amours',0,0,0)
    for u in (0.,l):
        for s in (-1,1):
            x, d, z = f.point(u-.1+.2*(u > 0),s*(w/2+.06),.51)
            lanterne(x,d,z,1.,38. if s < 0 else 0.)


surface('Laque verte','41614f',.45)
AMOURS = (-7.75,12.5), (-11.6,12.2)
pont_des_amours(*AMOURS)

group('16  •  Quais fleuris')
PALETTES = ('géranium','géranium','géranium_rose'), ('pétunia','pétunia_blanc','pétunia'), ('géranium','pétunia_blanc'), ('géranium_rose','pétunia','glycine_pâle'), ('géranium','souci','géranium')


def balustrade(quai, s0, s1, seed, trous=()):
    """The railing of a quay, with boxes of geraniums and petunias that hang down over the wall."""
    b, r, n = city_parts(), Random(seed), round((s1-s0)/1.1)
    ss = [s0+(s1-s0)*i/n for i in range(n+1)]
    for i,(s,t) in enumerate(zip(ss,ss[1:])):
        if any(u-.4 < (s+t)/2 < v+.4 for u,v in trous):
            continue
        p, q = quai(s,.09), quai(t,.09)
        garde_corps(b,[(p[0],p[1],.07),(q[0],q[1],.07)],.42)
        x, d, a = quai((s+t)/2,-.03)
        loin = d > -4
        coffre(b,x,d,a,.96,.15,.27,.4,'Bois sombre',True)
        tons, points = PALETTES[(i//3+seed)%5], []
        for _ in range(round((66 if d < -24 else 52 if not loin else 30)*r.uniform(.8,1.2))):
            u = r.uniform(-.52,.52)
            f = r.random()
            x, d, _ = quai((s+t)/2+u,.05-.2*f-.02)
            points.append((x,d,.5+.1*r.random()-.62*f**1.6*r.uniform(.6,1.25)))
        fleurir('Quayside planting',points,tons,r,.055 if d < -10 else .05,racine=(x,d,.3))
    b.draw('Garde-corps du quai',0,0,0)


balustrade(quai_g,-56.,-.9,3,((-39.4,-36.4),))
balustrade(quai_g,.2,13.2,4)
balustrade(quai_d,-56.,11.4,1,((-27.6,-24.2),))


def escalier(quai, s, sens, seed):
    """Stone steps along the quay wall down to the water."""
    b = city_parts()
    for i in range(7):
        x, d, a = quai(s+sens*(i+.5)*.36,-.34)
        coffre(b,x,d,a,.37,.6,-1.9,-.02-.17*i,'Pierre taillée',True)
    x, d, a = quai(s+sens*3.05,-.36)
    coffre(b,x,d,a,1.1,.66,-1.9,-1.1,'Pierre taillée',True)
    b.draw('Escalier du quai',0,0,0)


escalier(quai_g,-39.2,1,5)
escalier(quai_d,-24.4,-1,6)

group('17  •  Bateaux')


def masque(f, s, tissu, revers):
    """A guest of the Venetian carnival. Fluted skirt, ruff, white mask, a crown of feathers and an open fan."""
    def pli(i,h,r):
        a = tau*i/18
        return r*cos(a),r*sin(a),h
    for i in range(18):
        r,t = (.362,.301) if i%2 else (.301,.362)
        f.face([pli(i,0.,r),pli(i+1,0.,t),pli(i+1,.063,t),pli(i,.063,r)],'Laiton')
        f.face([pli(i,.063,r),pli(i+1,.063,t),pli(i+1,.59,.122),pli(i,.59,.122)],tissu if i%3 else revers)
    lathe(f,0.,0.,[(.56,.122),(.61,.105),(.825,.197),(.88,.088)],revers,10)
    lathe(f,0.,0.,[(.816,.112),(.905,.223),(.931,.166)],'Toile crème',12)
    lathe(f,0.,0.,[(.895,.038),(.976,.107),(1.105,.126),(1.14,.061)],'Laque blanche',9)
    lathe(f,0.,0.,[(1.079,.21),(1.122,.218),(1.126,.124),(1.244,.089)],tissu,12)
    for j in (-1,1):
        f.block(.047*j,-.11,1.036,.055,.02,.03,'Ombre')
        f.tube((j*.161,0.,.802),(j*.235,-.058,.625),.068,tissu,.051,n=7)
        f.tube((j*.235,-.058,.625),(j*.196,-.232,.795),.05,revers,.035,n=6)
    for j in range(-3,4):
        u = .096*j
        f.tube((.052*s,0.,1.16),(.121*s+u,.065,1.512-.057*abs(j)),.054,
               ('Toile crème',revers,tissu,'Laiton')[abs(j)],.012,n=6)
    def arc(i):
        return .2*s+.208*cos(pi*i/8),-.242,.794+.208*sin(pi*i/8)
    for i in range(8):
        f.face([(.2*s,-.242,.794),arc(i),arc(i+1)],revers if i%2 else 'Toile jaune')


def barque_fleurie(x, d, a):
    """The flower seller's long flat boat, with her crates from bow to stern and a boatman at the pole."""
    b, r = city_parts(), Random(1860)
    q = Repere(b,x,d,AVAL,a)
    l, w = 7.8, 1.9
    z = coque(q,l,w,.36,'Bois',releve=.36,bande_='Volet vert')
    tons = ('géranium','géranium'), ('pétunia_blanc','rose'), ('souci','souci'), ('pétunia','géranium_rose'), ('lavande','glycine'), ('géranium','géranium_rose'), ('bleuet','pétunia_blanc'), ('souci','géranium')
    for i in range(8):
        u = -2.3+.62*i
        for j,v in enumerate((-.52,0.,.52)):
            if i in (3,4) and j:
                continue
            t, h = tons[(i+3*j)%8], (.26,.5,.4)[j]+.07*((i+j)%3)
            q.block(u,v,z+.18,.57,.49,.32,'Bois')
            points = []
            for _ in range(62):
                e, f = r.uniform(-.5,.5), r.uniform(-.5,.5)
                points.append(q.point(u+e*.64,v+f*.56,z+.34+h*(1.05-1.5*max(abs(e),abs(f))**2)*r.uniform(.5,1.)))
            fleurir('Terrace flowers',points,t,r,.066,.26,racine=q.point(u,v,z))
    q.block(-.13,.227,z+.217,1.22,1.02,.425,'Bois')
    masque(Repere(q,-.422,.184,z+.429,-.228),-1,'Laque bleue','Toile lavande')
    masque(Repere(q,.189,.326,z+.429,-.56),1,'Laque rouge','Toile rouge')
    # Lanterns around the gunwale, low enough to leave the flowers visible.
    cord = []
    for i in range(16):
        u = -2.796+i*.372
        h = .251+.346*abs(u/3.9)**2.4
        v = -.966+.193*abs(u/2.8)**2.7
        lathe(q,u,v,[(h-.078,.027),(h,.081),(h+.081,.031)],'Lampion ivoire' if i%3 else 'Lampion rubis',8)
        q.vertical(u,v,h+.078,h+.161,.022,'Laiton',n=5)
        cord.append((u,v,h+.157))
    for start,end in zip(cord,cord[1:]):
        q.tube(start,end,.015,'Laiton',n=4)
    q.block(-3.05,0,.42,.95,1.24,.05,'Bois gris')
    q.block(3.02,0,.42,.9,1.2,.05,'Bois gris')
    m = personne(b,*q.point(-3.05,.05,.445),.92,r,a-pi/2-.5,'f2ede0','f0dcae',0.)
    m.tube((.17,-.12,1.42),(.4,-.02,-.62),.016,'Bois sombre',n=5)
    lathe(m,0,0,[(.965,.103),(.99,.1)],'Laque rouge',8)
    e = q.point(3.05,0.,.445)
    assis(b,*e,a+.5,.92,r,'d8708a')
    lathe(b,e[0],e[1],[(e[2]+.47,.21),(e[2]+.49,.21)],'f0dcae',10)
    lathe(b,e[0],e[1],[(e[2]+.492,.12),(e[2]+.56,.09)],'f0dcae',9)
    parasol(b,*q.point(2.34,.1)[:2],1.62,.86,'Toile crème',AVAL+.1)
    q.vertical(-2.62,.5,.42,1.5,.018,'Bois sombre',n=5)
    lathe(q,-2.62,.5,[(1.5,.03),(1.56,.075),(1.7,.085),(1.78,.03)],'honey',8)
    sillage(q,l,w,r,30,1.1,.1)
    b.draw('Barque aux fleurs',0,0,0)
    ob = lamp('Barque • Lanterne',xyz(*q.point(-2.3,.3,1.75)),26.,.12,'ffc27c')
    ob.visible_glossy = False
    for frame,phase in moments:
        key(ob.data,'energy',26.*veille[phase],frame)
    for s in (-1,1):
        projecteur('Carnaval',q.point(s*1.437,-1.64,2.18),q.point(0.,.1,.947),37.,.24,'ffd297')


def tonneau(b, u, v, z, r, h, debout=True):
    if debout:
        lathe(b,u,v,[(z,.8*r),(z+.28*h,.97*r),(z+.5*h,r),(z+.72*h,.97*r),(z+h,.8*r)],'Bois',11)
        for t,e in ((.1,.89),(.32,1.),(.68,1.),(.9,.89)):
            lathe(b,u,v,[(z+(t-.03)*h,e*r+.006),(z+(t+.03)*h,e*r+.006)],'Fer',11)
    else:
        for (s,e),m,o in ((((-.5,.8),(-.22,.97)),'Bois',0.),):
            fuseau(b,[(u+t*h,z+r,e*r,e*r) for t,e in ((-.5,.8),(-.22,.97),(0,1.),(.22,.97),(.5,.8))],m,11)
        for t,e in ((-.4,.89),(-.18,1.),(.18,1.),(.4,.89)):
            b.tube((u+(t-.03)*h,v,z+r),(u+(t+.03)*h,v,z+r),e*r+.006,'Fer',n=11)


def barque_aux_tonneaux(x, d, a):
    """The wine merchant's boat, moored under the steps."""
    b, r = city_parts(), Random(1794)
    q = Repere(b,x,d,AVAL,a)
    z = coque(q,5.6,1.45,.32,'Laque bleue',releve=.32,bout=.2,bande_='Laque blanche')
    for i,(u,v) in enumerate(((-1.25,-.27),(-1.2,.3),(-.62,-.3),(-.6,.28),(.02,.02),(.6,-.28))):
        tonneau(q,u,v,z,.27,.62)
    tonneau(Repere(q,1.28,.05,0.,.15),0,0,z,.27,.66,False)
    assis(b,*q.point(1.95,0.,.24),a+pi/2+.4,.84,r,'35455c')
    m = personne(b,*q.point(-1.95,.02,z),.84,r,a+.3,'c8503c','2f3a4a',0.)
    q.tube((-2.2,-.3,.4),(2.3,.4,.42),.022,'Bois gris',n=5)
    q.vertical(-2.5,0.,.4,1.25,.018,'Bois sombre',n=5)
    lathe(q,-2.5,0.,[(1.25,.03),(1.31,.07),(1.44,.08),(1.52,.03)],'honey',8)
    b.draw('Barque aux tonneaux',0,0,0)


def barques_amarrees():
    """Small rowing boats at the foot of the quays."""
    for i,(quai,s,o,l,m,c) in enumerate(((quai_g,-20.5,-.62,2.7,'Volet vert','Laque blanche'),(quai_g,-29.,-.66,2.9,'Laque rouge','Laque blanche'),(quai_d,-13.4,-.64,2.6,'Laque blanche','Laque bleue'),
                                      (quai_g,-48.6,-.6,2.6,'Laque bleue','Laque blanche'),(quai_d,-47.,-.68,2.9,'Volet bleu','Laque blanche'))):
        b, r = city_parts(), Random(70+i)
        x, d, a = quai(s,o)
        eau = AVAL if d < -7 else AMONT
        q = Repere(b,x,d,eau,a+r.uniform(-.06,.06))
        coque(q,l,.88,.24,m,releve=.2,bout=.16,n=9,fond=-.1,bande_=c)
        for u in (-.24*l,.06*l):
            q.block(u,0,.2,.2,.72,.04,'Bois')
        for t in (-1,1):
            q.tube((-.3*l,t*.12,.22),(.32*l,t*.2,.27),.016,'Bois',n=4)
        if i == 1:
            massif_fleuri(*q.point(.24*l,0.)[:2],.6,.5,('géranium','pétunia_blanc'),r,60,.24,a,eau+.16)
        p, e = quai(s+.56*l,.02), q.point(.47*l,0.,.38)
        b.tube(e,(p[0],p[1],.0),.011,'Bois gris',n=4)
        b.draw('Barque amarrée',0,0,0)


barque_fleurie(-.35,-18.,.4)
barque_aux_tonneaux(*quai_d(-31.6,-1.35)[:2],quai_d(-31.6)[2]+.02)
barques_amarrees()


def oiseaux():
    b, r = city_parts(), Random(12)
    for x,d,a,k,blanc in ((-2.6,-27.6,.5,.92,True),(-1.5,-29.2,.75,.88,True),(-2.7,-29.7,.6,.46,False),(-3.2,-30.3,.45,.44,False),(-2.1,-30.7,.8,.46,False),(-2.9,-31.4,.55,.45,False),
                          (1.6,-47.4,2.5,.9,True),(-3.,-11.2,.2,.74,True),(3.7,-9.6,2.9,.74,True),(-4.4,6.4,1.1,.62,True),(-3.4,19.,.4,.52,True),(-7.4,17.6,2.6,.52,True)):
        cygne(b,x,d,(AVAL if d < -7 else nappe(d))-.03,a,k,blanc)
    for x,d,a in ((1.4,-25.4,2.2),(1.9,-26.1,2.4),(1.,-26.6,2.),(-1.6,-41.4,.7),(-2.1,-42.3,.9),(-1.2,-42.6,.6),(2.6,-38.2,2.7),(2.9,-13.4,.8),(3.4,-14.,1.),(-3.6,-21.8,1.4),(.2,-49.6,1.9),(-.5,-50.4,1.7)):
        canard(b,x,d,AVAL-.02,a,.36,r)
    for x,d,a,l in ((-2.6,-27.6,.5,.92),(-1.5,-29.2,.75,.88),(1.6,-47.4,2.5,.9),(-3.,-11.2,.2,.74),(3.7,-9.6,2.9,.74)):
        q = Repere(b,x,d,AVAL+.002,a)
        for s in (-1,1):
            for i in range(5):
                ecume(q,-.35*l-.16*l*i,s*(.12+.07*i)*l,-s*.3,.07*l,.008,.022,i > 1)
    b.draw('Cygnes et canards',0,0,0)


oiseaux()

group('18  •  Marché')
for name,tone in dict(framboise='c4576a',abricot='eba765',sauge='8dae86',ciel='82a8c4',moutarde='d9ae4a',terre='c77650').items():
    surface('Toile '+name,tone,.85)


def bille(b, x, y, z, r, m):
    """The upper half of a fruit."""
    vs = [(x+r*cos(tau*i/5),y+r*sin(tau*i/5),z) for i in range(5)]+[(x+.55*r*cos(tau*i/5),y+.55*r*sin(tau*i/5),z+.75*r) for i in range(5)]
    b.add(vs,[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)]+[(5,6,7,8,9)],m)


def denrees(q, sorte, w, r):
    """The goods on a counter w wide. Its front row stands a step lower than the back one."""
    if sorte == 'fromages':
        for i in range(5):                                      # whole wheels of tomme behind, small reblochons in front
            u = (i-2)*w/5.2
            lathe(q,u,-.02,[(.555,.17),(.66,.17)],('d8b06a','c9b79a','e6c98a','bfa988','dcae5c')[i],11)
            lathe(q,u+.03,-.03,[(.662,.15),(.75,.15)],('e9cf8e','d6b878','c4b196','e6c07a','d0bd9c')[i],11)
        for i in range(14):
            u, v = (i%7-3)*w/7.4, -.32-.165*(i//7)
            lathe(q,u,v,[(.424,.082),(.485,.082)],('f3e3b4','eec98a','f6ecd2')[i%3],8)
    elif sorte == 'charcuterie':
        q.tube((-w/2+.06,-.12,1.12),(w/2-.06,-.12,1.12),.012,'Fer',n=4)
        for i in range(13):
            q.tube(((i-6)*w/14,-.12,1.11),((i-6)*w/14,-.12,.86+.05*(i%3)),.032,('9c3f30','b5573f','7f3328','c9a08a')[i%4],.026,5)
        for i in range(14):
            q.block((i%7-3)*w/7.4,-.33-.15*(i//7),.452,.15,.11,.06,('b8584a','d38b78','8f3b2c')[i%3])
        for i in range(4):
            q.tube(((i-1.5)*w/4.4-.13,0.,.62),((i-1.5)*w/4.4+.13,.02,.64),.075,('b5573f','c98a6a')[i%2],.055,7)
    elif sorte in ('lavande','fleurs'):
        for i in range(12):
            u, v, z = (i%6-2.5)*w/6.3, -.06-.34*(i//6), .56-.13*(i//6)
            q.vertical(u,v,z-.02,z+.16,.075,('Zinc','Bois','Volet vert')[i%3],.095,7)
            if sorte == 'lavande':
                pts = [q.point(u+.12*cos(2.4*j)*sqrt(j/22),v+.1*sin(2.4*j)*sqrt(j/22),z+.4-.09*(j/22)+.05*r.random()) for j in range(22)]
                fleurir('Terrace flowers',pts,('lavande','lavande','glycine'),r,.045,.16,q.point(u,v,z))
            else:
                t = (('géranium',),('souci',),('rose','pétunia_blanc'),('pétunia',),('bleuet',),('pétunia_blanc','souci'))[(i*5+i//6)%6]
                pts = [q.point(u+.13*cos(2.4*j)*sqrt(j/20),v+.11*sin(2.4*j)*sqrt(j/20),z+.35-.1*(j/20)+.05*r.random()) for j in range(20)]
                fleurir('Terrace flowers',pts,t,r,.05,.24,q.point(u,v,z))
    elif sorte == 'pain':
        for i in range(5):
            u = (i-2)*w/5.2
            q.block(u,-.02,.6,.9*w/5.2,.3,.1,'c9a36a')
            for j in range(4):
                q.tube((u-.11+.07*j,-.14,.7+.02*(j%2)),(u-.1+.07*j,.12,.74),.036,('c98a4a','b87436','d9a55e')[(i+j)%3],.03,5)
        for i in range(10):
            bille(q,(i%5-2)*w/5.4,-.33-.16*(i//5),.424,.1,('b87436','c98a4a','a8682f')[i%3])
    elif sorte == 'miel':
        for i in range(36):
            u, v, z = (i%9-4)*w/9.6, (.08,-.12,-.32,-.48)[i//9], (.554,.554,.424,.424)[i//9]
            q.vertical(u,v,z,z+.13,.05,('honey','e0a030','c97a24','b0561f')[(i+i//9)%4],n=6)
            q.vertical(u,v,z+.131,z+.16,.052,'Laque blanche',n=6)
    else:                                                       # crates of fruit and vegetables
        tons = ('eda45a','e8743c','c8344a','9dbb52','f0c95a') if sorte == 'fruits' else ('d2432f','6f9a3f','f0dfae','e07b30','7a4a72')
        for i in range(10):
            u, v, z = (i%5-2)*w/5.15, -.04-.35*(i//5), .56-.13*(i//5)
            q.block(u,v,z,.92*w/5.15,.32,.1,'c9a36a')
            m = tons[(i*2+i//5)%5]
            for j in range(15):
                bille(q,u+(j%5-2)*.165*w/5.15+r.uniform(-.01,.01),v+(j//5-1)*.095,z+.045+.03*r.random(),.052,m)


def etal(x, d, a, w, toile, sorte, seed, clients=2, carre_=False):
    """A market stall: an awning over a counter in two steps that opens towards the viewer."""
    b, r = city_parts(), Random(seed)
    q = Repere(b,x,d,0.,a)
    if carre_:                                                  # a plain square parasol instead of the awning
        q.vertical(0,.1,.0,1.75,.03,'Bois',n=6)
        e = w/2+.12
        for (z0,k0),(z1,k1),m in (((1.36,1.),(1.46,1.),'Toile crème'),((1.463,1.01),(1.92,.03),toile)):
            rings(q,[[(s*e*k,.1+t*.95*k,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in ((z0,k0),(z1,k1))],m)
    else:
        for i in (-1,1):
            q.vertical(i*w/2,-.62,0,1.3,.022,'Bois',n=5)
            q.vertical(i*w/2,.5,0,1.5,.022,'Bois',n=5)
        n = 2*round(w/.3)+1
        for i in range(n):
            u, v = (i/n-.5)*(w+.26), ((i+1)/n-.5)*(w+.26)
            m = toile if i%2 else 'Toile crème'
            q.face([(u,-.82,1.27),(v,-.82,1.27),(v,.16,1.66),(u,.16,1.66)],m)
            q.face([(u,.16,1.66),(v,.16,1.66),(v,.72,1.44),(u,.72,1.44)],m)
            q.face([(u,-.822,1.12),(.5*(u+v),-.822,1.07),(v,-.822,1.12),(v,-.822,1.27),(u,-.822,1.27)],m)
        for i in (-1,1):
            s = i*(w+.26)/2
            q.face([(s,-.82,1.27),(s,.72,1.3),(s,.72,1.44),(s,.16,1.66)][::i],toile)
    q.block(0,-.02,.275,w,.44,.55,'Toile crème' if seed%2 else 'Bois')
    q.block(0,-.4,.21,w-.01,.32,.42,'Bois')
    denrees(q,sorte,w,r)
    personne(b,*q.point(r.uniform(-.25,.25)*w,.42),.72,r,a,habit='f6f2e6')
    for i in range(clients):
        u, v = (i+.5)/clients-.5+r.uniform(-.1,.1), -1.05-.4*r.random()
        personne(b,*q.point(u*w,v),.7*r.uniform(.94,1.06),r,a+pi+r.uniform(-.5,.5),chapeau='f0dcae' if r.random() < .2 else None)
    q.block(0,.3,1.26,.05,.05,.07,'opal')
    b.draw(f'Étal • {sorte}',0,0,0)


def charrette(x, d, a, seed, toile='Toile crème'):
    """A flower cart: buckets on three steps between two big wheels, under a round parasol."""
    b, r = city_parts(), Random(seed)
    q = Repere(b,x,d,0.,a)
    for i,(v,z,l) in enumerate(((.34,.86,1.7),(0.,.62,2.),(-.36,.36,2.2))):
        q.block(0,v,z-.03,l,.36,.05,'Volet vert')
        q.block(0,v+.16,z/2-.03,l-.1,.03,z-.06,'Volet vert')
        n = 5+i
        for j in range(n):
            u = (j+.5-n/2)*l/n
            q.vertical(u,v,z-.004,z+.17,.095,('Zinc','Bois')[(i+j)%2],.12,8)
            t = (('géranium',),('souci',),('rose','pétunia_blanc'),('pétunia','géranium_rose'),('bleuet','lavande'),('pétunia_blanc','souci'),('géranium_rose',))[(j*3+i*2+seed)%7]
            pts = [q.point(u+.17*cos(2.4*k)*sqrt(k/30),v+.15*sin(2.4*k)*sqrt(k/30),z+.42-.15*(k/30)+.06*r.random()) for k in range(30)]
            fleurir('Terrace flowers',pts,t,r,.06,.24,q.point(u,v,z))
    for t in (-1,1):
        q.tube((t*1.13,.1,.42),(t*1.18,.1,.42),.4,'Bois sombre',n=14)
        q.tube((t*1.182,.1,.42),(t*1.19,.1,.42),.31,'Volet rouge',n=14)
        q.tube((t*.8,.5,.55),(t*.8,1.15,.62),.03,'Bois',n=5)
    parasol(b,*q.point(.05,.6)[:2],2.05,1.25,toile)
    personne(b,*q.point(-.9,.85),.74,r,a+.3,habit='d8708a',chapeau='f0dcae')
    for i in range(3):
        personne(b,*q.point(-.8+.8*i,-1.15-.3*r.random()),.72*r.uniform(.94,1.06),r,a+pi+r.uniform(-.5,.5))
    b.draw('Charrette de fleurs',0,0,0)


def marche():
    i = 0
    for quai,s,o,a,w,toile,sorte,carre_ in (
            (quai_d,-35.6,2.6,-.5,2.5,'framboise','fromages',0),(quai_d,-31.,3.5,-.2,2.,'crème','légumes',1),(quai_d,-26.6,2.8,-.55,2.6,'moutarde','fruits',0),(quai_d,-18.6,2.9,-.45,1.9,'terre','charcuterie',1),
            (quai_d,-14.8,3.4,-.2,2.4,'sauge','lavande',0),(quai_d,-10.8,2.7,-.5,1.8,'crème','pain',1),(quai_d,-6.8,3.3,-.25,2.1,'framboise','miel',0),(quai_d,.3,3.5,-.3,1.8,'moutarde','légumes',1),
            (quai_d,-33.2,7.9,.2,2.,'terre','pain',1),(quai_d,-28.9,7.2,-.1,2.3,'ciel','miel',0),(quai_d,-24.3,8.2,.25,2.,'sauge','fruits',1),(quai_d,-19.8,7.3,-.15,2.3,'framboise','lavande',0),
            (quai_d,-11.,7.2,-.2,1.9,'crème','fromages',1),
            (quai_g,-9.8,3.1,.42,1.9,'crème','pain',1),(quai_g,-19.4,3.4,.38,2.2,'framboise','fruits',0),(quai_g,-25.,3.5,.4,1.9,'terre','fromages',1),(quai_g,-27.9,3.1,.4,2.2,'sauge','miel',0)):
        etal(*quai(s,o)[:2],a,w,'Toile '+toile,sorte,200+i,2+i%2,bool(carre_))
        i += 1
    for i,(quai,s,o,a,toile) in enumerate(((quai_d,-22.4,3.4,-.35,'crème'),(quai_d,-2.8,3.,-.3,'crème'),(quai_d,-15.2,7.9,.1,'sauge'),(quai_g,-14.8,3.4,.35,'crème'))):
        charrette(*quai(s,o)[:2],a,300+i,'Toile '+toile)


marche()


def terrasses():
    """Café tables in front of the houses, on both sides of the canal."""
    r = Random(77)
    b = city_parts()
    for i,(x,d) in enumerate(((-12.7,-18.7),(-10.9,-18.2),(-9.2,-17.9),(-7.4,-17.5),(-11.9,-20.6),(-10.,-20.2),(-14.6,-19.2))):
        table(b,x+r.uniform(-.15,.15),d+r.uniform(-.15,.15),.78,r,3,'Toile crème',1.45,.84)
    b.draw('Terrasse du quai de l’Isle',0,0,0)
    b = city_parts()
    for i in range(9):
        x, d = 7.9+1.62*(i%5)+.7*(i//5), 2.5-1.9*(i//5)
        table(b,x+r.uniform(-.12,.12),d+r.uniform(-.12,.12),.66,r,3,('Toile crème','Toile crème','Toile terre')[i%3],1.25,.72)
    b.draw('Terrasse de la rue Perrière',0,0,0)
    b = city_parts()
    for i,(x,d) in enumerate(((-15.6,-50.4),(-13.6,-50.),(-11.6,-49.8),(-9.6,-49.4),(-7.7,-49.),(-14.4,-53.),(-12.2,-52.8),(-9.9,-52.2),(-7.6,-52.),(-11.,-55.6),(-8.6,-55.2),(-6.9,-57.6))):
        table(b,x+r.uniform(-.15,.15),d+r.uniform(-.15,.15),.8,r,3+i%2,('Toile crème','Toile crème','Toile sauge')[i%3],1.5,.9)
    for i,(x,d) in enumerate(((14.7,-58.9),(12.7,-60.4),(16.6,-60.9),(10.7,-61.9))):
        table(b,x+r.uniform(-.15,.15),d+r.uniform(-.15,.15),.8,r,3+i%2,('Toile crème','Toile terre')[i%2],1.5,.9)
    b.draw('Terrasse de la place',0,0,0)


terrasses()


def peintre(x, d, a):
    """A painter in front of the most painted house of Savoy."""
    b, r = city_parts(), Random(1885)
    q = Repere(b,x,d,0.,a)
    personne(b,x,d,0.,.74,r,a,'5f7fae','35455c',0.)
    for u,v in ((-.2,-.5),(.2,-.5),(0.,-.86)):
        q.tube((u,v,0.),(.3*u,-.62,1.02),.014,'Bois',n=4)
    q.tube((0.,-.54,.5),(0.,-.6,1.),.014,'Bois',n=4)
    toile = lambda u, h: (u,-.5-.09*h,.5+.42*h)
    for u0,u1,h0,h1,m in ((-.3,.3,0.,1.,'Laque blanche'),(-.27,.27,.04,.4,'3f9aa0'),(-.27,.27,.4,.6,'7a9a68'),(-.27,.27,.6,.95,'9cc4dc'),(-.06,.1,.22,.74,'9a8f80'),(-.1,.14,.74,.84,'7c5644')):
        o = .006*('Laque blanche','3f9aa0','7a9a68','9cc4dc','9a8f80','7c5644').index(m)
        q.face([(u,v+o,h) for u,v,h in (toile(u1,h0),toile(u0,h0),toile(u0,h1),toile(u1,h1))],m)
    b.draw('Peintre',0,0,0)


peintre(*quai_d(2.6,1.3)[:2],pi+.9)

group('19  •  Jardins de l’Europe et lac')


def jardins():
    """Plane trees, beds and people in the gardens on the left, and the alley along the lake behind them."""
    r = Random(1860)
    for x,d,h,e in ((-8.7,.6,2.2,'platane'),(-10.9,-1.6,2.7,'platane'),(-12.7,1.2,2.3,'tilleul'),(-14.4,-2.4,3.,'platane'),(-16.8,-4.6,3.2,'platane'),(-19.4,-3.,3.,'tilleul'),(-22.6,-5.6,3.3,'platane'),
                    (-7.7,3.9,1.8,'tilleul'),(-6.7,8.2,1.4,'saule'),(-9.4,-5.2,2.5,'tilleul'),(-13.6,-6.6,2.8,'tilleul'),(-25.,-1.,3.,'platane')):
        arbre(x,d,h,e,11,76,groupe='Plane trees',size=.12)
    for i,(x,d) in enumerate(((-13.9,10.2),(-15.6,12.4),(-18.2,13.2),(-20.8,14.2),(-23.6,14.8),(-26.6,15.6),(-29.8,16.4),(-16.6,8.6),(-21.4,9.8),(-24.8,9.),(-28.6,10.6),(-32.6,13.))):
        arbre(x,d,1.75+.35*(i%3)/2,('platane','tilleul')[i%4 == 1],9,56,groupe='Avenue of plane trees',size=.14)
    for x,d,w in ((-12.9,-4.4,.5),(-8.5,-3.2,.4),(-11.6,3.,.35),(-9.2,8.,.3),(-18.4,7.6,.45),(-15.4,5.9,.35),(-20.6,-6.8,.6),(-12.4,6.4,.3),(-22.6,6.8,.5)):
        buisson(x,d,w,('tilleul','saule')[r.random() < .4],24)
    for i,(x,d,w,q,a) in enumerate(((-9.1,-1.1,1.7,.7,.4),(-12.2,-3.1,1.9,.7,-.1),(-8.5,5.2,1.1,.5,1.1),(-15.9,-.7,2.,.8,-.1),(-18.8,2.4,1.8,.7,.1),(-7.1,9.9,.8,.4,1.2),(-21.6,3.6,1.6,.7,0.))):
        massif_fleuri(x,d,w,q,PALETTES[i%5],r,110,.2,a,.02,'Terrace flowers',.05)
    b = city_parts()
    for x,d,a,n in ((-9.7,2.2,.7,2),(-7.9,7.1,1.2,1),(-13.6,-.7,.1,2),(-17.4,-1.6,-.2,1),(-6.9,4.9,1.4,2),(-19.2,7.2,.2,0)):
        banc(b,x,d,a,r,n)
    for x,d,n,h in ((-7.6,-1.8,2,.55),(-6.9,1.9,3,.5),(-9.9,-2.9,2,.56),(-7.,6.6,2,.46),(-6.7,10.8,3,.42),(-12.2,-1.2,2,.54),(-15.2,-3.4,3,.57),(-10.4,4.,2,.48),(-13.4,2.4,1,.5),(-18.,-3.8,2,.57),
                    (-20.3,1.,2,.52),(-13.2,12.6,2,.4),(-19.6,8.4,2,.42),(-22.4,11.,3,.4),(-26.8,12.4,2,.4),(-24.,5.6,2,.46)):
        groupe_de(b,x,d,0.,n,h,r)
    b.draw('Promeneurs • Jardins',0,0,0)
    for x,d,p in ((-7.4,1.,60.),(-10.6,-4.,0.),(-8.3,8.9,45.),(-15.2,-.3,60.),(-19.9,-1.2,0.),(-14.7,13.6,45.),(-22.,13.2,0.),(-27.6,14.4,0.)):
        lanterne(x,d,0.,1.25,p)


jardins()


def ponton():
    """The landing stage of the lake steamers at the tip of the garden."""
    b, r = city_parts(), Random(4)
    q = Repere(b,-6.3,12.5,0.,.5)
    q.block(1.7,0,-.06,3.7,.66,.09,'Bois gris')
    for u in (.8,1.9,3.,3.45):
        for v in (-.28,.28):
            q.vertical(u,v,-1.6,.16,.045,'Bois sombre',n=6)
    garde_corps(q,[(.3,.3,-.015),(3.5,.3,-.015)],.3,pas=.12)
    for u,v in ((.7,.05),(1.3,-.1),(2.1,.1),(2.4,-.1),(3.1,0.)):
        personne(b,*q.point(u,v,-.015),.44,r)
    b.draw('Ponton du lac',0,0,0)


def vapeur(x, d, a, l=3.5):
    """A white lake steamer with two decks, an awning and a black-topped funnel."""
    b, r = city_parts(), Random(1909)
    q, w = Repere(b,x,d,nappe(d),a), .2*l
    plan = (-.5,-.3),(-.4,-.44),(.2,-.5),(.4,-.3),(.5,0.),(.4,.3),(.2,.5),(-.4,.44),(-.5,.3)
    for (z0,k0),(z1,k1),m in (((-.12,.9),(.05,.95),'Laque rouge'),((.05,.952),(.3,1.),'Laque blanche')):
        rings(q,[[(u*l*k,v*w*k,z) for u,v in plan] for z,k in ((z0,k0),(z1,k1))],m)
    q.block(-.06*l,0,.43,.62*l,.8*w,.26,'Laque blanche')
    q.block(-.1*l,0,.575,.78*l,.98*w,.03,'Bois')
    for s in (-1,1):
        for i in range(11):
            q.block(-.33*l+i*.054*l,s*.402*w,.45,.036*l,.006,.12,'honey' if i%4 else 'cool')
        garde_corps(q,[(u*l,s*.46*w,.59) for u in (-.48,-.2,.08,.28)],.17,'Laque blanche',.09)
    q.block(.12*l,0,.72,.15*l,.5*w,.27,'Laque blanche')
    q.block(.12*l,0,.875,.19*l,.62*w,.03,'Bois')
    for s in (-1,1):
        q.block(.12*l,s*.255*w,.76,.13*l,.006,.11,'cool')
    q.block(.197*l,0,.76,.006,.42*w,.11,'cool')
    q.block(-.26*l,0,.93,.36*l,.9*w,.02,'Toile crème')
    for u in (-.42,-.26,-.1):
        for s in (-1,1):
            q.vertical(u*l,s*.4*w,.59,.925,.009,'Laque blanche',n=4)
    q.vertical(-.02*l,0,.59,1.24,.075,'Toile moutarde',.07,9)
    q.vertical(-.02*l,0,1.241,1.36,.074,'Fer',.07,9)
    for i in range(9):
        personne(b,*q.point(-.42*l+.04*l*i,(-1)**i*.22*w,.59),.27,r)
    q.vertical(.42*l,0,.3,.95,.01,'Laque blanche',n=4)
    q.vertical(-.48*l,0,.59,.98,.008,'Laque blanche',n=4)
    b.draw('Vapeur du lac',0,0,0)
    ob = lamp('Vapeur • Lumière',xyz(x,d,nappe(d)+.8),22.,.2,'ffc887')
    ob.visible_glossy = False
    for frame,phase in moments:
        key(ob.data,'energy',22.*veille[phase],frame)


vapeur(-4.35,12.5,pi+.12)


def huit(x, d, z, a, k):
    """A rowing eight on its evening outing."""
    b, r = city_parts(), Random(8)
    q = Repere(b,x,d,z,a,k)
    fuseau(q,((-2.6,.03,.01,.01),(-2.,.02,.07,.05),(0.,.02,.1,.06),(2.,.02,.07,.05),(2.6,.03,.01,.01)),'Laque jaune',6)
    for i in range(9):
        u, s = -1.5+.38*i, (-1)**i
        q.tube((u,0,.06),(u-.06,0,.36),.07,'Laque rouge' if i < 8 else 'Laque bleue',.09,5)
        q.tube((u-.06,0,.36),(u-.05,0,.52),.06,'d99a72',.05,5)
        if i < 8:
            q.tube((u+.05,s*.06,.22),(u-.1,s*1.15,.05),.012,'Laque blanche',n=3)
            q.block(u-.11,s*1.2,.045,.09,.2,.015,'Laque rouge')
    sillage(q,4.6,.24,r,16,1.4,.05)
    b.draw('Huit de pointe',0,0,0)


def canot(x, d, z, a, k):
    """A varnished motor boat with its wake."""
    b, r = city_parts(), Random(9)
    q = Repere(b,x,d,z,a,k)
    coque(q,2.3,.66,.2,'Bois',dedans='Toile crème',releve=.1,bout=.12,n=9,liston='Laque blanche')
    q.block(.62,0,.235,.8,.46,.02,'Bois sombre')
    q.add([(.2,-.24,.24),(.2,.24,.24),(.08,.22,.42),(.08,-.22,.42)],[(0,1,2,3),(3,2,1,0)],'cool')
    for u,v in ((-.12,-.13),(-.12,.14),(-.62,0.)):
        assis(b,*q.point(u,v,.16),a+pi/2,.62*k,r)
    sillage(q,2.3,.66,r,60,6.,.22)
    b.draw('Canot à moteur',0,0,0)


def pedalos():
    """Pedal boats and small sailing dinghies that wait along the garden."""
    for i,(x,d,a) in enumerate(((-13.9,16.4,.5),(-14.9,17.,.7),(-16.1,17.4,.5),(-8.6,16.8,2.4),(-10.4,18.4,.9))):
        b, r = city_parts(), Random(30+i)
        q = Repere(b,x,d,nappe(d),a,.72)
        for s in (-1,1):
            q.tube((-.62,s*.3,.05),(.62,s*.3,.05),.12,('Laque rouge','Laque bleue','Laque jaune')[i%3],n=6)
        q.block(0,0,.16,.9,.72,.05,'Laque blanche')
        q.block(-.22,0,.27,.24,.6,.18,'Laque blanche')
        if i > 2:
            for s in (-1,1):
                assis(b,*q.point(-.16,s*.16,.36),a+pi/2,.42,r)
        b.draw('Pédalo',0,0,0)


def lac():
    r = Random(1921)
    for i,(u,v,l) in enumerate(((-15.8,.4585,1.15),(-13.4,.4495,.8),(-11.7,.4615,1.3),(-9.6,.451,.86),(-8.7,.4465,.62),(-7.3,.4565,1.05),(-6.2,.4485,.72),(-5.4,.4445,.5),(-3.6,.4605,1.1),
                                (-18.4,.4515,.9),(-20.4,.447,.6),(-3.3,.448,.6))):
        x, d, z = au_large(u,v)
        bd.put(bd.ship(l*1.15,'sail',tone=('f7f4ec','f7f4ec','c9d8e2')[i%3]),f'Voilier {i}',x,d,z-.02,(.3,-.5,.6,-.25,.45)[i%5],haze=.05+.0035*d)
    x, d, z = au_large(-8.4,.4715)
    huit(x,d,z,.12,.62)
    x, d, z = au_large(-13.6,.4705)
    canot(x,d,z,pi+.12,.74)
    pedalos()


lac()


def chateau_de_duingt():
    """The small white castle on its wooded spit, seen across the lake."""
    b = city_parts()
    m = 'f1ead9'
    b.block(0,0,.32,1.5,.7,.9,m)
    toit(b,0,0,.77,0.,1.5,.35,.6,1.3,'6b5a55',croupe=1.)
    lathe(b,-.86,-.1,[(-.2,.27),(1.25,.27)],m,10)
    lathe(b,-.86,-.1,[(1.25,.33),(1.95,.02)],'5f5552',10)
    lathe(b,.84,.05,[(-.2,.2),(.95,.2)],m,8)
    lathe(b,.84,.05,[(.95,.25),(1.45,.02)],'5f5552',8)
    f = Mur(b,0,0,0.,.36)
    for i in range(5):
        for z in (.12,.44):
            f.plat(carre((i-2)*.28,z,.1,.18),.012,'honey' if (i+round(z*10))%3 else 'smoke')
    b.block(-.86,-.375,.85,.09,.02,.18,'honey')
    return b


def rives():
    """Hamlets, reeds and trees on the far shore, and the castle of Duingt in front of its hill."""
    d = 84.
    bd.put(chateau_de_duingt(),'Château de Duingt',-3.62/lens.scale(d,nappe(78.)),d-6.5,nappe(d-6.5)-.02,.12,haze=.2,flood=.5,scale=.92)


rives()

group('20  •  Places')


def fontaine(x, d, k=1.):
    """A round stone fountain with a flower bowl on its column."""
    b, r = city_parts(), Random(3)
    lathe(b,x,d,[(-.05,1.32*k),(.12,1.32*k)],'Pierre taillée',20)
    lathe(b,x,d,[(.121,1.1*k),(.5*k,1.12*k),(.52*k,1.2*k),(.58*k,1.2*k),(.58*k,1.02*k),(.44*k,1.02*k)],'Pierre pâle',20,caps=False)
    lathe(b,x,d,[(.42*k,1.03*k),(.47*k,1.03*k)],'Nappe',20)
    lathe(b,x,d,[(.3*k,.2*k),(.95*k,.13*k),(1.,.2*k),(1.08*k,.56*k),(1.13*k,.58*k)],'Pierre taillée',14)
    lathe(b,x,d,[(1.,.12*k),(1.5*k,.09*k),(1.55*k,.26*k),(1.62*k,.3*k)],'Pierre taillée',12)
    for i in range(4):
        a = tau*(i+.5)/4
        b.tube((x+.12*k*cos(a),d+.12*k*sin(a),.86*k),(x+.36*k*cos(a),d+.36*k*sin(a),.84*k),.02,'Laiton',n=5)
    b.draw('Fontaine',0,0,0)
    pts = [(x+.3*k*cos(2.4*i)*sqrt(i/60),d+.3*k*sin(2.4*i)*sqrt(i/60),1.68*k+.16*(1-i/60)-.16*(i/60)**2*r.random()) for i in range(60)]
    fleurir('Terrace flowers',pts,('géranium','géranium_rose','pétunia_blanc'),r,.05,racine=(x,d,1.))


def pergola(x, d, a, l=6.4, q=2.6):
    """A garden restaurant under wisteria on a timber pergola."""
    b, r = city_parts(), Random(1850)
    f, h, n = Repere(b,x,d,0.,a), 2., 5
    for i in range(n):
        u = (i/(n-1)-.5)*l
        for v in (-q/2,q/2):
            f.block(u,v,h/2,.13,.13,h,'Enduit crème')
            f.block(u,v,.11,.22,.22,.22,'Pierre taillée')
        f.block(u,0,h+.18,.08,q+.7,.13,'Bois')
    for v in (-q/2,q/2):
        f.block(0,v,h+.06,l+.6,.1,.12,'Bois sombre')
    for i in range(19):
        f.block((i/18-.5)*(l+.4)+.03,0,h+.27,.05,q+.6,.05,'Bois')
    c = feuillage.setdefault('Courtyard trees',city_parts())
    for i in range(33):
        u, v = (i%11-5+r.uniform(-.3,.3))*l/10.4, (i//11-1+r.uniform(-.3,.3))*.42*q
        p = f.point(u,v,h+.3+r.uniform(-.03,.05))
        span = TreeSpan(p[0],p[1],0.,c)
        touffe(c,Vector(p),r.uniform(.4,.56),r,VERTS['saule' if i%3 else 'tilleul'],78,.12,.34)
        span.finish()
    for i in range(104):                                        # the long blossoms hang down, thickest along the front
        u, v = r.uniform(-.54,.54)*l, (-.56*q-.16*r.random() if i%4 else r.uniform(-.5,.4)*q)
        t = r.uniform(.34,.58)
        pts = []
        for j in range(12):
            k, e = j/11, r.uniform(0,tau)
            pts.append(f.point(u+.1*(1-k)*cos(e),v+.1*(1-k)*sin(e),h+.2-t*k))
        fleurir('Trailing flowers',pts,('glycine','glycine','glycine_pâle'),r,.048,.08,racine=f.point(u,v,0.))
    b.draw('Pergola',0,0,0)
    b = city_parts()
    for i in range(8):
        p = f.point((i%4-1.5)*1.55+r.uniform(-.1,.1),(-.52,.6)[i//4])
        table(b,p[0],p[1],.78,r,3+i%2,None)
    b.draw('Tables sous la glycine',0,0,0)
    b = city_parts()
    for i in range(4):
        for j in range(2):
            p = f.point((i-1.5)*1.55,(-.5,.6)[j],h-.28)
            lathe(b,p[0],p[1],[(p[2]-.12,.05),(p[2],.1),(p[2]+.08,.05)],'opal',8)
    b.draw('Lampions',0,0,0)


def rue_sainte_claire():
    rangee('Rue Sainte-Claire',15.3,-14.6,-.06,(
        (2.,3.2,'pêche','pignon',dict(baies=2,volet='Volet vert',cotes=(-1,),balcons=(1,))),
        (2.3,3.7,'vert','long',dict(baies=3,volet='Volet brun',fleurs=.5)),
        (2.1,3.4,'rose','pignon',dict(baies=2,volet='Volet gris',balcons=(2,))),
        (2.3,3.9,'ocre','long',dict(baies=3,volet='Volet vert',fleurs=.5))),180,.95)


def petanque():
    """A game of pétanque on the gravel, with onlookers on the benches."""
    x, d, w, l, a = PLACE
    b, r = city_parts(), Random(1907)
    q = Repere(b,x,d,0.,a)
    joueurs = (-1.3,-5.2,.3), (-.6,-5.6,0.), (.4,-5.4,-.2), (1.2,-4.9,-.4), (-1.7,-1.6,2.6), (1.5,-1.3,3.6), (.9,-.6,3.3)
    for u,v,t in joueurs:
        personne(b,*q.point(u,v),.76,r,a+pi+t,chapeau='f0ede2' if r.random() < .5 else None,robe=.15)
    for u,v in ((.1,-2.),(.32,-2.2),(-.2,-1.8),(.45,-1.7),(-.4,-2.4),(.05,-2.7)):
        lathe(q,u,v,[(0.,.03),(.045,.06),(.09,.035)],'Zinc',7)
    lathe(q,.12,-1.75,[(0.,.02),(.03,.035),(.06,.02)],'Laque jaune',6)
    for u,v,t,n in ((-3.3,-4.6,pi/2,2),(-3.3,-.8,pi/2,1),(3.2,-3.,-pi/2,2),(-3.3,5.2,pi/2,2),(3.2,3.6,-pi/2,1),(-1.6,7.4,0.,2),(1.4,7.5,0.,1)):
        banc(b,*q.point(u,v)[:2],a+t,r,n)
    for u,v,n in ((-1.7,2.6,3),(-.9,1.2,2),(.7,1.2,3),(2.5,2.1,2),(2.5,5.6,2),(-2.6,5.4,2),(2.4,-6.8,2)):
        groupe_de(b,*q.point(u,v),n,.72,r)
    b.draw('Pétanque',0,0,0)


def kiosque(x, d, w=1.55):
    """A bandstand of slender iron with a zinc roof, and a small band in the evening."""
    b, r = city_parts(), Random(1892)
    lathe(b,x,d,[(-.03,w+.12),(.1,w+.12),(.1,w),(.46,w)],'Pierre taillée',8,pi/8)
    lathe(b,x,d,[(.461,w+.06),(.52,w+.06)],'Pierre pâle',8,pi/8)
    h = 2.25
    coin = lambda i, e=w-.1: (x+e*cos(pi/8+tau*i/8),d+e*sin(pi/8+tau*i/8))
    for i in range(8):
        b.vertical(*coin(i),.52,h,.03,'Laque verte',.024,6)
        if i != 5:                                              # the steps lead up on our side
            garde_corps(b,[(*coin(i),.52),(*coin(i+1),.52)],.36,'Laque verte',.12)
        p, q = coin(i,w+.02), coin(i+1,w+.02)
        for j in range(5):
            u, v = (Vector((*p,0)).lerp(Vector((*q,0)),t/5) for t in (j,j+1))
            m = (u+v)/2
            b.face([(u.x,u.y,h-.02),(u.x,u.y,h-.1),(m.x,m.y,h-.19),(v.x,v.y,h-.1),(v.x,v.y,h-.02)],'Laque blanche')
            lathe(b,m.x*.985+x*.015,m.y*.985+d*.015,[(h-.27,.012),(h-.24,.03),(h-.2,.012)],'honey',6)
    lathe(b,x,d,[(h-.02,w+.14),(h+.03,w+.16),(h+.2,.93*w),(h+.5,.42*w),(h+.62,.36*w),(h+.86,.34*w)],'Zinc',8,pi/8)
    lathe(b,x,d,[(h+.861,.42*w),(h+.9,.44*w),(h+1.1,.2*w),(h+1.4,.02)],'Zinc',8,pi/8)
    b.vertical(x,d,h+1.36,h+1.75,.016,'Laiton',.006,5)
    a = pi/8+tau*5.5/8
    for i in range(3):
        coffre(b,x+(w+.14+.17*(2-i))*cos(a),d+(w+.14+.17*(2-i))*sin(a),a-pi/2+pi,1.,.2+.02*i,-.03,.13*(i+1),'Pierre taillée',True)
    for i in range(5):
        t = pi*(.05+.9*i/4)
        q = personne(b,x+.85*cos(t),d+.6*sin(t),.52,.7,r,(.6-.3*i),'35455c' if i%2 else 'c8503c','2f3a4a',0.)
        if i in (0,4):
            q.tube((.05,-.16,.5),(-.02,-.2,.95),.05,'Laiton',.1,8)
        elif i == 2:
            q.tube((-.12,-.24,.42),(.12,-.24,.42),.17,'Laque blanche',n=12)
        else:
            q.tube((0,-.1,.87),(0,-.42,.8),.016,'Laiton',.06,7)
    b.draw('Kiosque à musique',0,0,0)
    ob = lamp('Kiosque • Lumière',xyz(x,d,1.95),60.,.3,'ffc887')
    ob.visible_glossy = False
    for frame,phase in moments:
        key(ob.data,'energy',60.*veille[phase],frame)


def parterres(x, d):
    """Four curved beds of lavender and roses around the fountain."""
    r = Random(17)
    b = city_parts()
    for i in range(4):
        a0, n = tau*i/4+.3, 7
        ts = [a0+(tau/4-.6)*j/n for j in range(n+1)]
        for (r0,r1,z) in ((1.95,2.75,.13),):
            lo = [(x+r0*cos(t),d+r0*sin(t)) for t in ts]
            hi = [(x+r1*cos(t),d+r1*sin(t)) for t in ts]
            for j in range(n):
                b.add([(*p,h) for h in (-.02,z) for p in (lo[j],lo[j+1],hi[j+1],hi[j])],[(7,6,5,4),(0,1,5,4),(2,3,7,6)],'Pierre pâle')
            for p,q in ((lo[0],hi[0]),(hi[-1],lo[-1])):
                b.face([(*p,-.02),(*q,-.02),(*q,z),(*p,z)][::-1],'Pierre pâle')
        for j in range(n):
            t = (ts[j]+ts[j+1])/2
            massif_fleuri(x+2.35*cos(t),d+2.35*sin(t),.62,.4,('lavande','glycine') if i%2 else ('rose','géranium_rose','pétunia_blanc'),r,26,.26,t+pi/2,.13,'Terrace flowers',.055)
    b.draw('Parterres de la fontaine',0,0,0)


rue_sainte_claire()
fontaine(11.7,-9.2)
parterres(11.7,-9.2)
petanque()
kiosque(*tourne(*PLACE[:2],PLACE[4],.1,4.3))
pergola(12.2,-51.6,-.12)


def glycine(x, d, a, w, h, seed):
    """Wisteria on a house wall. (x, d) is the foot of its stem, w its reach to both sides, h its height."""
    b, r = city_parts(), Random(seed)
    f = Repere(b,x,d,0.,a)
    c = feuillage.setdefault('Courtyard trees',city_parts())
    bras = [(-w*.95,h*.98),(-w*.45,h*.86),(0.,h),(w*.4,h*.9),(w*.75,h*.62)]
    for u,z in bras:
        f.tube((0.,-.07,0.),(.35*u,-.09,.5*z),.03,'Écorce',.022,5)
        f.tube((.35*u,-.09,.5*z),(u,-.1,z),.022,'Écorce',.01,4)
    for i in range(15):
        u, z = r.choice(bras)
        t = r.uniform(.62,1.05)
        p = f.point(u*t+r.uniform(-.15,.15),-.14,z*(.5+.5*t)+r.uniform(-.08,.08))
        span = TreeSpan(p[0],p[1],0.,c)
        touffe(c,Vector(p),r.uniform(.17,.27),r,VERTS['saule'],36,.17,.8)
        span.finish()
    for i in range(46):
        u, z = r.choice(bras)
        t, l = r.uniform(.5,1.1), r.uniform(.22,.36)
        u, z = u*t+r.uniform(-.2,.2), z*(.5+.5*t)+r.uniform(-.12,.05)
        pts = [f.point(u+.07*(1-j/9)*cos(2.4*j),-.3-.05*(1-j/9)*sin(2.4*j),z-l*j/9) for j in range(10)]
        fleurir('Trailing flowers',pts,('glycine','glycine','glycine_pâle'),r,.042,.06,racine=f.point(u,-.2,0.))
    b.draw('Glycine • tiges',0,0,0)


def pique_nique():
    """Rugs with people on the lawn beside the lake."""
    b, r = city_parts(), Random(23)
    for i,(x,d) in enumerate(((-16.8,10.9),(-20.4,12.),(-23.2,12.6),(-19.4,10.4),(-25.6,13.4),(-23.8,3.2),(-17.6,6.6))):
        coffre(b,x,d,r.uniform(-.5,.5),.8,.56,.002,.02,('Toile rouge','Toile bleue','Toile jaune','Toile crème')[i%4],True)
        for j in range(2+i%2):
            a = tau*j/(2+i%2)+i
            assis(b,x+.2*cos(a),d+.14*sin(a),.04,a+pi/2,.46,r)
    b.draw('Pique-nique',0,0,0)


def verdure():
    """Trees, tubs and beds of the squares on both sides."""
    r = Random(5)
    for x,d,h,e in ((9.4,-3.4,1.9,'tilleul'),(13.2,-3.6,2.,'tilleul'),(16.6,-5.2,2.2,'tilleul'),(20.4,-6.6,2.4,'platane'),(6.35,8.6,1.35,'saule'),(7.3,8.3,1.5,'tilleul'),(5.5,9.5,1.2,'tilleul'),
                    (12.9,-15.4,2.3,'tilleul'),(15.1,-21.6,2.7,'platane'),(19.4,-22.2,2.8,'platane'),(14.1,-27.2,2.7,'platane'),(19.9,-28.4,2.9,'platane'),(13.6,-33.4,2.8,'platane'),(19.3,-34.8,3.,'platane'),
                    (15.7,-39.4,3.,'platane'),(8.7,-58.6,2.4,'saule'),(16.8,-46.4,3.1,'tilleul'),(17.4,-56.,3.1,'platane')):
        arbre(x,d,h,e,groupe='Lime trees')
    for x,d,h,e in ((-15.6,-22.4,2.9,'platane'),(-18.4,-20.4,3.,'tilleul'),(-12.8,-25.8,2.8,'platane'),(-17.2,-28.6,3.1,'platane'),(-21.4,-24.6,3.1,'platane'),(-10.6,-32.,2.7,'tilleul'),
                    (-16.6,-58.4,3.,'platane'),(-13.4,-60.8,2.8,'tilleul'),(-20.4,-18.4,2.6,'tilleul')):
        arbre(x,d,h,e,groupe='Lime trees')
    for i,(x,d,w,q,a) in enumerate(((9.2,-47.,2.6,.8,-.2),(14.4,-47.6,2.4,.8,-.1),(8.2,-55.2,1.6,.9,.3),(12.4,-57.,3.2,.9,-.1),(-9.4,-59.4,2.6,.9,.1),(-13.2,-57.4,2.,.8,.1),(11.3,-37.6,2.2,.8,-.15))):
        b = city_parts()
        coffre(b,x,d,a,w+.2,q+.2,-.02,.16,'Pierre pâle')
        b.add([(*tourne(x,d,a,s*(w+.2)/2,t*(q+.2)/2),.16) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'8a6f55')
        b.draw('Bordure',0,0,0)
        massif_fleuri(x,d,w,q,PALETTES[i%5],r,round(95*w*q),.26,a,.17,'Terrace flowers',.055)


verdure()
glycine(-6.79,-14.98,.2,1.,1.75,1)
pique_nique()


def passants():
    b, r = city_parts(), Random(1762)
    for quai,s,o,n in ((quai_g,-53.,.8,2),(quai_g,-48.4,1.,3),(quai_g,-44.6,.8,2),(quai_g,-41.,1.1,1),(quai_g,-34.4,.9,2),(quai_g,-30.6,1.2,3),(quai_g,-27.4,.8,2),(quai_g,-22.2,.9,2),(quai_g,-17.,.9,3),(quai_g,-12.4,.8,2),
                       (quai_g,-6.6,.8,2),(quai_g,-3.2,.8,2),(quai_g,1.,.9,2),(quai_g,5.2,1.1,3),(quai_g,9.4,.9,2),(quai_g,12.2,1.,2),
                       (quai_d,-54.,.9,2),(quai_d,-49.6,1.1,3),(quai_d,-45.4,.9,2),(quai_d,-41.6,1.,2),(quai_d,-37.6,1.2,3),(quai_d,-31.4,.8,2),(quai_d,-22.8,1.,2),(quai_d,-18.4,.8,2),(quai_d,-10.4,.8,3),(quai_d,-6.2,.8,2),
                       (quai_d,.4,1.,2),(quai_d,5.2,1.1,3),(quai_d,7.6,2.4,2),(quai_d,9.8,.9,2),(quai_d,11.8,1.7,3),(quai_d,15.,.8,2)):
        x, d, a = quai(s,o)
        groupe_de(b,x,d,0.,n,.74 if d < -20 else .66 if d < -8 else .58,r)
    b.draw('Promeneurs • Quais',0,0,0)
    b = city_parts()
    for x,d,n in ((9.7,-40.2,2),(9.3,-36.4,3),(9.6,-31.6,2),(9.3,-26.8,2),(10.2,-22.8,3),(9.6,-18.2,2),(13.3,-36.4,2),(13.4,-22.6,3),(12.4,-18.6,2),(12.6,-43.8,3),(8.4,-44.8,2),(17.4,-17.6,2),(19.4,-18.2,3),(11.9,-30.6,2),
                  (7.6,-49.4,2),(11.4,-48.2,2),(13.2,-54.6,2),(6.8,-57.4,3),(15.4,-52.2,2),(9.6,-61.,3),(18.,-40.6,2)):
        groupe_de(b,x,d,0.,n,.74,r)
    for x,d,n in ((8.2,-6.6,2),(10.9,-12.9,3),(10.4,-5.2,2),(14.9,-7.8,3),(14.9,-11.4,2),(17.4,-9.6,2),(19.2,-6.6,2),(7.6,-4.6,2),(11.4,-3.6,2),(14.8,-2.2,3),(17.8,-2.,2),(11.2,-1.4,2),(20.2,1.8,2),(16.4,2.4,2),(7.4,-1.4,2)):
        groupe_de(b,x,d,0.,n,.62,r)
    for x,d,n in ((-8.6,-20.4,2),(-13.8,-21.6,3),(-10.9,-23.2,2),(-14.6,-25.4,2),(-7.9,-26.6,2),(-11.8,-29.,3),(-19.6,-22.6,2),(-15.4,-31.2,2),(-7.6,-38.4,2),(-9.4,-41.6,3),(-7.,-45.,2),(-6.7,-54.4,2),(-13.8,-48.4,2),(-9.6,-61.4,3)):
        groupe_de(b,x,d,0.,n,.74,r)
    b.draw('Promeneurs • Places',0,0,0)
    b = city_parts()
    for x,d,a,n in ((-6.7,-32.1,.9,2),(-6.5,-36.6,.8,1),(6.7,-51.4,-.8,2),(6.6,-53.,-.8,1),(7.7,-7.6,-.6,2),(15.6,-9.4,-1.3,1),(-6.3,-15.8,1.3,0)):
        banc(b,x,d,a,r,n)
    b.draw('Bancs',0,0,0)


passants()

group('21  •  Lumières')


def guirlandes():
    """Strings of bulbs over the market and the café terraces."""
    b = city_parts()
    mats = [(*quai_d(s,o)[:2],h) for s,o,h in ((-36.4,5.2,2.3),(-29.,5.1,2.3),(-21.6,5.,2.3),(-14.4,5.,2.2),(-7.2,4.9,2.1),(-32.6,9.6,2.3),(-24.6,9.6,2.3),(-16.8,9.2,2.2))]+[
        (-13.9,-21.6,2.1),(-8.4,-19.6,2.1),(-13.7,-17.6,2.1),(-7.,-16.9,2.1)]
    for x,d,h in mats:
        b.vertical(x,d,0.,h,.022,'Bois sombre',n=5)
    for i,j in ((0,1),(1,2),(2,3),(3,4),(5,6),(6,7),(0,5),(5,1),(1,6),(6,2),(2,7),(7,3),(8,9),(10,11),(8,10),(9,11),(8,11)):
        p, q = Vector(mats[i]), Vector(mats[j])
        n = max(6,round((q-p).length/.62))
        way = [p.lerp(q,t/n)-up*(.5*4*(t/n)*(1-t/n)+.03) for t in range(n+1)]
        for u,v in zip(way,way[1:]):
            b.tube(u,v,.006,'Fer',n=3)
        for u in way[1:-1]:
            lathe(b,u.x,u.y,[(u.z-.1,.02),(u.z-.06,.042),(u.z-.012,.016)],'honey',6)
    b.draw('Guirlandes',0,0,0)


guirlandes()


def lumieres():
    for i,(quai,s) in enumerate([(quai_g,s) for s in (-51.,-43.6,-35.6,-28.4,-19.6,-11.2,-3.8,4.,11.4)]+[(quai_d,s) for s in (-51.6,-43.,-34.,-28.6,-20.6,-13.4,-5.4,2.4,9.6,16.4)]):
        x, d, _ = quai(s,.52)
        k = 1.75 if d < -12 else 1.5
        lanterne(x,d,0.,k,(135. if d < -12 else 85.) if i%2 == 0 or d > -30 else 0.,True)
    for x,d,p in ((13.3,-24.4,130.),(14.6,-18.,0.),(9.,-46.2,130.),(17.4,-37.4,110.),(20.4,-24.2,110.),(15.2,-32.2,110.),(-17.4,-23.8,110.),(-20.,-31.4,0.),(15.2,-6.4,80.),(9.8,-.6,0.),(19.4,-11.6,80.),(-9.6,-24.4,130.),(-15.4,-19.4,0.),(-12.6,-51.4,130.),(-7.4,-55.6,0.),(15.4,1.9,60.),(18.,.2,0.)):
        lanterne(x,d,0.,1.7 if d < -12 else 1.45,p)
    # The Palais in warm light from the bow, from both quays and on its tower.
    px, py = ile(.2,-7.9)
    projecteur('Palais • Proue',(px,py-1.7,AVAL+.4),(*ile(0.,-4.),1.2),62.,.4)
    projecteur('Palais • Couchant',(5.7,-3.4,.5),(*ile(2.2,-1.5),2.8),92.,.5)
    projecteur('Palais • Levant',(-5.4,-3.2,.5),(*ile(-2.6,-1.5),3.6),92.,.5)
    projecteur('Palais • Tour',(*ile(-1.2,-4.6),3.2),(*ile(-1.7,-2.7),6.6),52.,.3)
    projecteur('Palais • Logis',(*ile(1.2,-4.6),3.4),(*ile(1.1,-2.4),5.2),40.,.3)
    for i,x in enumerate((8.6,12.4,16.4,20.2)):
        projecteur(f'Rue Perrière • {i}',(x-.4,1.2,.4),(x,4.2,2.2),26.,1.,'ffc98c')
    for i,(x,d) in enumerate(((-11.4,-18.9),(-7.2,-18.1))):
        projecteur(f'Quai de l’Isle • {i}',(x,d,.4),(x-.3,d+2.6,2.6),34.,1.,'ffc98c')
    for i,x in enumerate((-22.4,-18.2)):
        projecteur(f'Rue Grenette • {i}',(x,-15.6,.4),(x,-13.2,2.6),30.,1.,'ffc98c')
    for i,x in enumerate((17.2,21.4)):
        projecteur(f'Rue Sainte-Claire • {i}',(x,-17.2,.4),(x,-14.8,2.2),30.,1.,'ffc98c')
    halle = [(*quai_d(s,o)[:2],105.) for s,o in ((-33.,5.6),(-25.,5.8),(-17.,5.6),(-9.,5.))]
    for i,(x,d,p) in enumerate([(11.,-51.4,60.),(13.4,-51.7,60.),(-10.2,-50.8,90.)]+halle):
        ob = lamp(f'Terrasse • Lumière {i}',xyz(x,d,1.7),p,.3,'ffc27c')
        ob.visible_glossy = False
        for frame,phase in moments:
            key(ob.data,'energy',p*veille[phase],frame)


lumieres()
sc['orbit_target'] = tuple(xyz(0,-4,2.))

for name,c in feuillage.items():
    c.draw(name,0,0,0)['breeze'] = .36
for name,c in fleurs.items():
    c.draw(name,0,0,0)
troncs.draw('Troncs',0,0,0)
lanternes.draw('Lanternes',0,0,0)

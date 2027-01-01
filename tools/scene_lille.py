"""Lille. The Vieille Bourse on the Grand'Place, seen north-east (bearing 42 degrees) from above Place Rihour.

The Bourse turns its corner to us: the front on the square looks west-south-west into the evening sun, the side on
Rue des Manneliers lies in shade. Behind it the belfry of the Chamber of Commerce and the Opera flank Boulevard Carnot,
which leaves for Roubaix. Euralille stands to the right and the plain of Flanders closes the view.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 17., 232., 3.
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,440.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, foliage

plots = Plots()    # houses and everything else that stands
vides = Plots()    # streets and squares, closed to houses only
paint = Random(1653)

for name,tone,shade in (
        ('Enduit crème','f0dfbf','d3be96'), ('Enduit ocre','e3b878','c09352'), ('Enduit rose','dcae98','bb8871'),
        ('Enduit gris','d3cabd','aea394'), ('Enduit blanc','f4ecde','d9ccb8'),
        ('Pierre blanche','f0e6d4','d3c4aa'), ('Calcaire','eaddc4','cbb999'), ('Marbre rosé','efdfd6','d8c0b6'),
        ('Grès','b99d76','8f7550'), ('Pierre bleue','8e949b','6d737b'), ('Granit','b0a59b','8c8178'),
        ('Granit clair','d2c8bb','b4a899'), ('Pavés','9b8d85','796d67'), ('Pavés rosés','ab9489','8a756c'),
        ('Pavés sombres','877b76','685e5b'), ('Menuiserie','f3eee2','dad2c2'),
        ('Bourse rouge','b03a27','87291a'), ('Bourse ocre','d9a656','b07f3a'), ('Bourse crème','f1dba8','d6b57c')):
    surface(name,tone,.74,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Brique','a45a47','7b4032'), ('Brique claire','b9775f','935848'), ('Brique sombre','84483b','603128'),
                        ('Brique rosée','b67f6d','8f5e50')):
    city_bond(surface(name,tone,.78,texture=(shade,(2.2,2.4,2.8),.014)))
for name,tone,shade in (('Panne','b75e41','87412e'), ('Panne vieille','9b5e4a','6e4438'), ('Panne orange','b96b4a','8b4c37'),
                        ('Ardoise','62676e','43484f'), ('Ardoise claire','787d83','5d6369'), ('Zinc patiné','8d99a1','6c7880')):
    city_bond(surface(name,tone,.7,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
surface('Bronze','5d6f5c',.42,.45,('36453a',(3.,3.,2.),.012))
surface('Bronze vert','86a893',.45,.35,('56755f',(3.,3.,2.),.012))
surface('Dorure','f2c45c',.28,.7)
surface('Plomb','8a929a',.42,.3)
surface('Fonte','2e3634',.45,.35)
surface('Bois','7a4f35',.6,texture=('513322',(4.,4.,.6),.012))
surface('Bois rouge','7b2d24',.6)
surface('Toile','fbf2de',.7)
surface('Toile rouge','b3392c',.7)
surface('Toile verte','2f6a50',.7)
surface('Globe','ffe6b0',.3,glow=5.4)
surface('Cadran','fff4d8',.35,glow=1.2)
tuiles = ('Panne','Panne vieille','Panne orange','Ardoise','Panne','Ardoise claire')
murs = ('Brique','Brique claire','Enduit crème','Brique rosée','Brique','Enduit blanc','Brique sombre','Enduit ocre','Enduit rose','Enduit gris')
panes = ('cool','honey','smoke','cool','curtain','smoke','cool','honey','cool','amber')
corner = ((-1,-1),(1,-1),(1,1),(-1,1))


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


def sides(q, w, l, turn, least=.08):
    """The faces of a w x l block that the camera sees: (axes of the face, its span, distance from the middle, index)."""
    for k,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing >= least:
            yield Plot(q,0,0,0,k*pi/2), l if k%2 else w, w/2 if k%2 else l/2, k


def quad(q, u, y, z, w, h, m):
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


bd.air(day='a3bfe0',evening='ab9fc0')
town = bd.City('Lille',1668,near=9.,far=104.,start=9.,top=.387,level=0.,turn=.32,shrink=.42,cell=(9.2,7.8),storey=.62,pitch=.46,
               haze=(.02,.46),paint=62.)


def rue(d):
    """Middle of Rue Rihour, which leads from Place Rihour up to the square."""
    return -6.2+.1*(-31.-d)


group('10  •  Maisons')


def fenetre(f, u, y, z, w, h, trim='Pierre blanche', detail=1, glass=None, bars='Menuiserie'):
    """A tall window in the wall v = y, with a stone sill and lintel."""
    quad(f,u,y-.012,z-.034,w+.07,h+.07,trim)
    quad(f,u,y-.022,z,w,h,glass or paint.choice(panes))
    if detail > 1:
        f.block(u,y-.035,z-.05,w+.14,.07,.045,trim)
        f.block(u,y-.035,z+h+.055,w+.16,.07,.075,trim)
        f.block(u,y-.028,z+h/2,.022,.014,h,bars)
        f.block(u,y-.028,z+.66*h,w,.014,.022,bars)


def toit(q, w, l, h, rise, m, wall, over=.1, verge=.05, trim='Pierre blanche'):
    """A gabled roof with its ridge along u. h is the wall plate."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,-s*B,e-.06),(s*A,-s*B,e-.06),(s*A,-s*B,e),(-s*A,-s*B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.06),(s*A,0,top-.06),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)
    q.block(0,0,top+.01,2*A,.07,.05,'Plomb' if m.startswith('Ardoise') else m)


def lucarne(q, u, b, h, k, t, w, f, wall, roof, trim='Pierre blanche'):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.42*w
    back, end = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    quad(q,u,v-.012,z+.1*f,.7*w,.84*f,trim)
    quad(q,u,v-.02,z+.16*f,.54*w,.72*f,paint.choice(panes))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.045, z+f-.035
    q.face([(u+e,v-.05,o),(u+e,back,o),(u,end,z+crest+.02),(u,v-.05,z+crest+.02)],roof)
    q.face([(u,v-.05,z+crest+.02),(u,end,z+crest+.02),(u-e,back,o),(u-e,v-.05,o)],roof)


def cheminee(q, u, v, z0, z1, w=.2):
    q.block(u,v,(z0+z1)/2,w,w*1.7,z1-z0,paint.choice(('Brique','Brique sombre','Brique claire')))
    q.block(u,v,z1,w*1.3,w*2.,.05,'Granit clair')
    for s in (-1,0,1):
        q.block(u,v+s*.105,z1+.08,.07,.07,.12,'Panne orange')


def redents(q, w, y, h, rise, wall, trim, n=5, t=.17):
    """A stepped gable in the plane v = y with a stone cap on every step."""
    r = rise/n
    for i in range(n):
        span = w*(1-i/n)
        q.block(0,y,h+(i+.5)*r,span,t,r+.004,wall)
        cap = w/n/2+.03
        for s in (-1,1) if i < n-1 else (0,):
            q.block(s*(span/2-cap/2+.02),y,h+(i+1)*r+.02,cap if s else span+.05,t+.06,.05,trim)


def volutes(q, w, y, h, rise, wall, trim, t=.17):
    """A baroque gable: two scrolls carry a small pediment."""
    rows = [(0.,1.),(.1,1.),(.16,.9),(.26,.76),(.4,.66),(.54,.62),(.56,.7),(.62,.7),(.64,.5),(.72,.42),(.84,.4),(.86,.48),(.9,.48),(1.08,.02)]
    for (z0,a0),(z1,a1) in zip(rows,rows[1:]):
        z0, z1, a0, a1 = h+z0*rise, h+z1*rise, a0*w/2, a1*w/2
        for s in (-1,1):
            q.face([(-s*a0,y+s*t/2,z0),(s*a0,y+s*t/2,z0),(s*a1,y+s*t/2,z1),(-s*a1,y+s*t/2,z1)][::-1],wall)
            o = t/2+.035
            q.face([(s*a0,y-s*o,z0),(s*a0,y+s*o,z0),(s*a1,y+s*o,z1),(s*a1,y-s*o,z1)],trim)
            for g in (-1,1):
                v = [(s*(a0-.09),y+g*o,z0),(s*a0,y+g*o,z0),(s*a1,y+g*o,z1),(s*max(0.,a1-.09),y+g*o,z1)]
                q.face(v if s*g < 0 else v[::-1],trim)
    lathe(q,0,y,[(h+1.07*rise,.04),(h+1.12*rise,.09),(h+1.18*rise,.09),(h+1.23*rise,.02)],trim,6)


def maison(p, x, d, z, w, l, h, floors, wall, roof, turn=0., style='gable', rise=None, *, bays=None,
           shop=False, dormers=0, stacks=1, detail=1, trim='Pierre blanche', store=None, end=False):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v."""
    q = Plot(p,x,d,z,turn)
    s, a, b = h/floors, w/2, l/2
    bays = bays or max(2,round(w/(.78*s)))
    q.block(0,0,h/2-.1,w,l,h+.2,wall)
    brick = wall.startswith('Brique')
    for f,span,out,side in sides(q,w,l,turn):
        n = max(1,round(span*bays/w)) if side%2 else bays
        t, fine = span/n, detail if side == 0 else min(detail,1)
        f.block(0,-out,.07*s,span+.02,.05,.14*s,'Grès')
        for j in range(floors):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and shop and side == 0:
                    k = .42*t
                    quad(f,u,-out-.012,.02,2*k+.05,.8*s,paint.choice(('Bois','Toile verte','Fonte','Menuiserie','Bois rouge')))
                    quad(f,u,-out-.022,.1*s,2*k-.05,.62*s,paint.choice(('honey','amber','cool','honey','smoke')))
                else:
                    fenetre(f,u,-out,(j+.22)*s,min(.46*t,.4*s),.58*s,trim,fine)
            if j and (brick or j == 1):
                f.block(0,-out,j*s,span+.03,.07,.06,trim)
        if fine > 1 and brick:
            for u in (-1,1):
                for i in range(2*floors):
                    m = .15 if i%2 else .1
                    f.block(u*(span/2-m/2+.01),-out-.004,(i+.5)*s/2,m,.04,.24*s,trim)
        if store and side == 0:
            f.face([(-.46*span,-out-.42,.72*s),(.46*span,-out-.42,.72*s),(.46*span,-out-.02,.92*s),(-.46*span,-out-.02,.92*s)],store)
            quad(f,0,-out-.42,.64*s,.92*span,.08*s,store)
    q.block(0,0,h-.04,w+.09,l+.09,.09,trim)
    rise = rise or min(.5*l,1.5*s)
    top, k = h+rise, 0.
    if style in ('front','step','volute'):
        inset = 0. if style == 'front' else .2
        toit(Plot(q,0,0,0,pi/2),l-inset,w,h,rise-inset,roof,wall,trim=trim)
        for y,facing in ((-b,cos(turn)),(b,-cos(turn))):
            f = Plot(q,0,0,0,0. if y < 0 else pi)
            if inset:
                (redents if style == 'step' else volutes)(f,w,-b+.08,h,rise,wall,trim)
            if facing > .1:
                fenetre(f,0,-b-(.01 if inset else 0.),h+.16*rise,.3*s,.5*s,trim,detail)
    elif style == 'mansard':
        knee = h+.7*rise
        rings(q,[[(u*(a+m),v*(b+m),t) for u,v in corner] for t,m in ((h-.03,.1),(h+.02,.08),(knee,-.28))]
                +[[(u*max(.05,a-.8*b),v*.02,top) for u,v in corner]],roof)
        for f,span,out,side in sides(q,w,l,turn,.3):
            n = max(1,round(span*bays/w)) if side%2 else bays
            for i in range(n):
                lucarne(f,((i+.5)/n-.5)*.94*span,out,h,.7*rise/.36,.05,.34*s,.5*s,trim,roof)
    elif style == 'hip':
        o, k = .1, 2*rise/l
        e = max(.02,a-.9*b)
        base = [(u*(a+o),v*(b+o)) for u,v in corner]
        rings(q,[[(u,v,h-.05) for u,v in base],[(u,v,h) for u,v in base],[(u*e,v*.01,top) for u,v in corner]],roof)
    else:
        k = 2*rise/l
        toit(q,w,l,h,rise,roof,wall,trim=trim)
        if end:
            fenetre(Plot(q,0,0,0,-pi/2),0,-a,h+.14*rise,.34*s,.5*s,trim,detail)
    for i in range(dormers if k else 0):
        width = min(.5*s,.6*w/dormers)
        room = 2*a-1.5*b if style == 'hip' else w*.9
        for g,facing in ((q,cos(turn)),(Plot(q,0,0,0,pi),-cos(turn))):
            if facing > .2:
                lucarne(g,((i+.5)/dormers-.5)*room,b,h,k,.2,width,.46*s,wall,roof,trim)
    across, flip = style in ('front','step','volute'), paint.choice((-1,1))
    for i in range(stacks):
        # The Grande Garde has four stacks along its ridge.
        u = (2*i/max(1,stacks-1)-1)*(.3*w*flip if across else w/2-.22)
        v = paint.uniform(-.1,.35)*l if across else paint.uniform(-.05,.12)*l
        cheminee(q,u,v,h,top+paint.uniform(.1,.36)*s,.2 if s < .9 else .24)


def rangee(name, seed, a, b, w=(2.1,3.2), l=(3.,3.7), h=(2.9,3.7), *, detail=1, shop=False, gaps=0., storey=.84,
           styles=('gable','gable','mansard','gable','front','step','gable','volute'), steep=.55, floors=None,
           walls=murs, roofs=tuiles, trim='Pierre blanche', dormers=(0,1,1,2), end=False):
    """Houses side by side, their fronts on the line from a to b and turned to its right-hand side."""
    r, p = Random(seed), city_parts()
    L, t = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    s, last, first = 0., (None,None), end
    while s < L-.8:
        k, m, e = r.uniform(*w), r.uniform(*l), r.uniform(*h)
        k = min(k,L-s) if L-s-k > min(1.4,w[0]) else L-s
        u, v = s+k/2, m/2+r.uniform(-.04,.1)
        x, d = a[0]+u*cos(t)-v*sin(t), a[1]+u*sin(t)+v*cos(t)
        s += k+(r.uniform(.8,1.5) if r.random() < gaps else 0.)
        if not (plots.fits(x,d,.94*k,.94*m,t) and vides.fits(x,d,.94*k,.94*m,t)):
            continue
        plots.reserve(x,d,k,m,t,fixed=True)
        style = r.choice(styles)
        last = r.choice([q for q in walls if q != last[0]]), r.choice([q for q in roofs if q != last[1]])
        roof = r.choice(('Ardoise','Ardoise claire','Ardoise')) if style == 'mansard' else last[1]
        rise = 1.35*storey if style == 'mansard' else steep*min(k*1.1,m) if style in ('front','step','volute') else steep*m
        maison(p,x,d,town.ground(x,d-.4*m) if d > 8 else 0.,k,m,e,floors or max(2,round(e/storey)),last[0],roof,t,style,
               rise*r.uniform(.92,1.12),shop=shop,detail=detail,dormers=r.choice(dormers) if style == 'gable' else 0,
               stacks=r.choice((1,1,2)),trim=trim,store=r.choice((None,'Toile rouge','Toile','Toile verte')) if shop else None,
               end=first)
        first = False
    p.draw(name,0,0,0)


group('11  •  Vieille Bourse')
bourse = 1.2, .2, 0., -.489
L, W, wing = 11.8, 10.2, 3.1
eaves, crest = 3.88, 5.95
slope = (crest-eaves)/(wing/2+.2)


def terme(f, u, y, z0, z1):
    """A pilaster whose shaft turns into a caryatid and carries the next cornice."""
    h = z1-z0
    f.block(u,y-.015,z0+.47*h,.15,.07,.94*h,'Bourse ocre')
    f.block(u,y-.045,z0+.05,.18,.13,.1,'Bourse ocre')
    lathe(f,u,y-.08,[(z0+.1,.03),(z0+.48*h,.06),(z0+.56*h,.045),(z0+.7*h,.076),(z0+.77*h,.066),(z0+.79*h,.028),
                     (z0+.85*h,.046),(z0+.92*h,.034)],'Bourse crème',6,pi/6)
    f.block(u,y-.05,z1-.04,.2,.15,.08,'Bourse ocre')


def facade_bourse(f, span, out, n, e=0.):
    """One side with n bays. e draws its bands in a little, so that they never share a plane with those round the corner."""
    t = span/n
    for i in range(n+1):
        u = i*t-span/2
        for j in range(5):
            f.block(u,-out-.03,.02+.25*(j+.5),.27 if j%2 else .22,.1,.235,'Grès')
        terme(f,u,-out,1.5,2.52)
        terme(f,u,-out,2.72,3.46)
    for i in range(n):
        u = (i+.5)*t-span/2
        if i == n//2:
            arch(f,u,-out-.03,.02,.56*t,1.14,.28*t,'reveal',10)
            archivolt(f,u,-out-.11,1.16-.28*t,.28*t,.28*t,.09,.1,'Bourse crème',10)
            quad(f,u,-out-.04,.02,.4*t,.72,'Bois rouge')
            fenetre(f,u,-out,1.74,.38,.62,'Bourse crème',2,'honey')
            polygon(f,[(u+.17*cos(k*pi/6),1.36+.17*sin(k*pi/6)) for k in range(12)],-out-.22,.08,'Dorure')
        else:
            quad(f,u,-out-.012,.02,.66*t,1.2,paint.choice(('Bois','Bois rouge','Bois','Fonte')))
            quad(f,u,-out-.024,.2,.58*t,.6,paint.choice(('honey','amber','honey','curtain')))
            quad(f,u,-out-.024,.88,.58*t,.24,paint.choice(('cool','smoke','honey')))
            for s in (-.1,.1):
                f.block(u+s*t,-out-.03,.66,.03,.02,.92,'Bois')
            f.block(u,-out-.035,.84,.62*t,.03,.05,'Bois')
            fenetre(f,u,-out,1.74,.36,.58,'Bourse ocre',2,bars='Bois rouge')
        top = [(u-.27,2.4),(u+.27,2.4),(u,2.52)] if i%2 else [(u+.27*cos(k*pi/6),2.4+.11*sin(k*pi/6)) for k in range(7)]
        polygon(f,top,-out-.09,.08,'Bourse ocre')
        archivolt(f,u,-out-.05,1.68,.17,.09,.045,.05,'Bourse crème' if i%3 == 1 else 'Bourse ocre',5,pi,2*pi)
        fenetre(f,u,-out,2.86,.34,.42,'Bourse ocre',2,bars='Bois rouge')
        polygon(f,[(u+.13*cos(k*pi/4),3.41+.085*sin(k*pi/4)) for k in range(8)],-out-.09,.06,'Dorure' if i%2 else 'Bourse ocre')
    for z,h,o,m in ((1.29,.07,.08,'Bourse rouge'),(1.37,.08,.15,'Bourse ocre'),(1.455,.09,.08,'Bourse rouge'),
                    (2.56,.06,.08,'Bourse rouge'),(2.63,.07,.16,'Bourse ocre'),(2.69,.05,.07,'Bourse rouge'),
                    (3.52,.07,.07,'Bourse ocre'),(3.62,.12,.06,'Bourse rouge'),(3.79,.1,.27,'Bourse ocre')):
        f.block(0,-out,z,span+2*o-2*e,2*o-2*e,h-e,m)
    for i in range(3*n+1):
        f.block(i*t/3-span/2,-out-.12,3.7,.07,.2,.08,'Bourse crème')


def lucarne_bourse(q, u, b, t, w, f):
    v = -b*(1-t)
    z = eaves+slope*(v+b)
    lucarne(q,u,b,eaves,slope,t,w,f,'Bourse rouge','Ardoise','Bourse ocre')
    for s in (-1,1):
        q.block(u+s*(w/2-.02),v-.02,z+f/2,.08,.08,f,'Bourse ocre')
    q.block(u,v-.04,z+f,w+.14,.11,.05,'Bourse ocre')
    polygon(q,[(u-w/2-.06,z+f+.03),(u+w/2+.06,z+f+.03),(u,z+f+.03+.5*w)],v-.09,.07,'Bourse ocre')
    lathe(q,u,v-.05,[(z+f+.5*w,.03),(z+f+.5*w+.06,.055),(z+f+.5*w+.13,.01)],'Dorure',6)


p = city_parts()
b = Plot(p,*bourse)
for u,v,w,l in ((0,-(W-wing)/2,L,wing),(0,(W-wing)/2,L,wing),(-(L-wing)/2,0,wing,W-2*wing+.02),((L-wing)/2,0,wing,W-2*wing+.02)):
    b.block(u,v,eaves/2,w,l,eaves,'Bourse rouge')
facade_bourse(b,L,W/2,13)
facade_bourse(Plot(b,0,0,0,pi/2),W,L/2,11,.007)
outlines = ((L/2+.2,W/2+.2,eaves-.06),(L/2+.2,W/2+.2,eaves),(L/2-wing/2,W/2-wing/2,crest),(L/2-wing+.1,W/2-wing+.1,eaves+.1))
hip = [[(s*u,t*v,z) for s,t in corner] for u,v,z in outlines]
for low,high in zip(hip,hip[1:]):
    for k in range(4):
        b.face([low[k],low[(k+1)%4],high[(k+1)%4],high[k]],'Ardoise')
for k in range(4):
    (u,v,z), (u1,v1,_) = hip[2][k], hip[2][(k+1)%4]
    b.tube((u,v,z+.02),(u1,v1,z+.02),.055,'Plomb',n=6)
    lathe(b,u,v,[(z,.09),(z+.12,.05),(z+.3,.03),(z+.38,.08),(z+.46,.08),(z+.62,.01)],'Dorure',6)
for q,span,out,n in ((b,L,W/2+.2,6),(Plot(b,0,0,0,pi/2),W,L/2+.2,5)):
    for i in range(n):
        lucarne_bourse(q,((i+.5)/n-.5)*(span-1.5),out,.03,.56,.6)
    for i in range(n-1):
        lucarne(q,((i+1)/n-.5)*(span-1.5),out,eaves,slope,.175,.3,.28,'Bourse ocre','Ardoise','Bourse crème')
inner = (crest-eaves-.1)/(wing/2-.1)
for i in range(4):
    lucarne(b,(i-1.5)*1.25,-(W/2-wing+.1),eaves+.1,inner,-.09,.42,.4,'Bourse rouge','Ardoise','Bourse ocre')
for u,v in ((-L/2+wing/2,.4),(L/2-wing/2,-1.2),(L/2-wing/2,1.6),(-2.6,W/2-wing/2),(1.6,W/2-wing/2),(2.9,-W/2+wing/2)):
    cheminee(b,u,v,crest-.35,crest+.48,.16)
c = Plot(b,0.,-(W-wing)/2,crest-.62,0.,1.16)
c.block(0,0,.6,1.02,1.02,1.2,'Bourse rouge')
for s,t in corner:
    c.block(s*.48,t*.48,.6,.16,.16,1.2,'Bourse ocre')
for f,_,out,_ in sides(c,1.02,1.02,bourse[3]):
    arch(f,0,-out-.02,.42,.52,.72,.26,'Bourse ocre',8)
    arch(f,0,-out-.035,.48,.36,.6,.18,'honey',8)
    f.block(0,-out-.05,.76,.03,.03,.56,'Bois rouge')
c.block(0,0,1.25,1.3,1.3,.1,'Bourse crème')
c.block(0,0,1.34,1.16,1.16,.08,'Bourse ocre')
for z,h,r,m,o in ((1.38,.84,.44,.05,.3),(2.7,.62,.25,.034,.16)):
    lathe(c,0,0,[(z,o),(z+h,o)],'honey',8,pi/8)
    for k in range(8):
        a = (k+.5)*pi/4
        c.vertical(r*cos(a),r*sin(a),z,z+h,m,'Bourse crème',n=6)
        q = Plot(c,0,0,0,k*pi/4)
        archivolt(q,0.,-r*.95,z+.72*h,.26*r,.26*r,.12*r,.05,'Bourse ocre',5)
    lathe(c,0,0,[(z+h,1.12*r),(z+h+.03,1.3*r),(z+h+.09,1.3*r),(z+h+.1,1.14*r)],'Bourse ocre',8,pi/8)
lathe(c,0,0,[(2.31,.52),(2.4,.47),(2.54,.34),(2.7,.29)],'Ardoise',8,pi/8)
lathe(c,0,0,[(3.41,.31),(3.52,.31),(3.68,.23),(3.82,.1),(3.9,.05)],'Ardoise',8,pi/8)
lathe(c,0,0,[(3.88,.03),(3.94,.085),(4.01,.085),(4.06,.03),(4.2,.04),(4.36,.075),(4.46,.07),(4.49,.03),(4.55,.055),(4.62,.05),(4.66,.02)],'Dorure',7)
c.tube((.05,0,4.44),(.17,-.02,4.7),.024,'Dorure',.014,n=5)
c.tube((-.05,0,4.42),(-.2,.02,4.3),.024,'Dorure',.016,n=5)
c.tube((-.01,.02,4.2),(-.16,.05,4.1),.03,'Dorure',.016,n=5)
p.draw('Vieille Bourse',0,0,0)
plots.reserve(bourse[0],bourse[1],L+.7,W+.7,bourse[3],fixed=True)
for u in (-4.4,-1.5,1.5,4.4):
    x, d, z = b.point(u,-W/2-2.,.25)
    lamp('Bourse • façade',xyz(x,d,z),46.,.7,'ffc88a',xyz(*b.point(u,-W/2,2.6)))
for v in (-3.,0.,3.):
    x, d, z = b.point(L/2+2.,v,.25)
    lamp('Bourse • façade',xyz(x,d,z),46.,.7,'ffc88a',xyz(*b.point(L/2,v,2.6)))
lamp('Bourse • campanile',xyz(*b.point(0,-W/2-.5,4.6)),16.,.3,'ffc88a',xyz(*c.point(0,0,1.9)))
lamp('Bourse • cour',xyz(*b.point(0,0,3.)),26.,.6,'ffc07a')


group('12  •  Colonne de la Déesse')
deesse = -7.6, -8.2
p = city_parts()
q = Plot(p,*deesse,0.,bourse[3])
lathe(q,0,0,[(0,2.35),(.12,2.35),(.12,2.2),(.4,2.2),(.42,2.28),(.5,2.28),(.5,2.02),(.3,2.02)],'Pierre bleue',40,caps=False)
for k in range(24):
    a = (k+.5)*pi/12
    g = Plot(q,0,0,0,a)
    g.block(0,-2.21,.27,.1,.05,.2,'Granit clair')
for k in range(3):
    q.block(0,0,.14+.17*k,1.8-.32*k,1.8-.32*k,.28,'Granit clair')
q.block(0,0,1.12,.84,.84,1.1,'Granit clair')
q.block(0,0,1.7,1.02,1.02,.1,'Granit clair')
q.block(0,0,1.78,.86,.86,.08,'Granit clair')
for f,_,out,_ in sides(q,.84,.84,bourse[3]):
    quad(f,0,-out-.012,.78,.56,.62,'Bronze')
    f.block(0,-out-.03,1.5,.6,.05,.05,'Dorure')
for s,t in corner:
    q.vertical(s*.62,t*.62,.42,.98,.07,'Bronze',.05,n=6)
    lathe(q,s*.62,t*.62,[(.96,.05),(1.02,.1),(1.1,.03)],'Bronze',6)
lathe(q,0,0,[(1.8,.3),(1.88,.3),(1.94,.24),(2.,.22),(3.56,.17),(3.6,.21),(3.66,.2),(3.74,.27),(3.82,.27)],'Granit',16)
q.block(0,0,3.86,.58,.58,.08,'Granit clair')
lathe(q,0,0,[(3.9,.2),(3.98,.2),(4.3,.14),(4.5,.12),(4.62,.15),(4.72,.14),(4.79,.05),(4.86,.078),(4.94,.075),(4.97,.1),(5.05,.1),(5.06,.05)],'Bronze vert',9)
q.tube((.12,-.02,4.66),(.3,-.14,4.36),.04,'Bronze vert',.03,n=5)
q.tube((.3,-.14,4.62),(.32,-.16,3.96),.018,'Bronze',n=4)
q.tube((-.12,-.02,4.66),(-.24,-.12,4.42),.04,'Bronze vert',.03,n=5)
p.draw('Colonne de la Déesse',0,0,0)


def bassin(i, j):
    r, a = .72+1.32*i/2, 2*pi*j/36
    return xyz(deesse[0]+r*cos(a),deesse[1]+r*sin(a),.4)


grid_mesh('Bassin de la Déesse',2,36,bassin,'Fjord')
plots.reserve(*deesse,5.4,5.4,fixed=True)
for s,t in ((-1.7,-2.4),(2.4,-1.7)):
    lamp('Déesse • projecteur',xyz(deesse[0]+s,deesse[1]+t,.6),64.,.4,'ffd6a0',xyz(*deesse,4.))


group('13  •  Sols')


def sol(i, j):
    x, d = -60.+120.*i/12, (-100.,-66.,-42.,-20.,0.,8.6,10.6,12.6,15.,18.,21.,24.,27.,31.)[j]
    return xyz(x,d,0. if d < 9 else town.ground(x,d)-.03)


grid_mesh('Road bed',12,13,sol,'Pavés')
p = city_parts()


def anneau(r, R, m, n=48, z=.008, part=lambda k: True):
    for k in range(n):
        if part(k):
            a, b = 2*pi*k/n, 2*pi*(k+1)/n
            p.face([(deesse[0]+g*cos(t),deesse[1]+g*sin(t),z) for g,t in ((r,a),(R,a),(R,b),(r,b))],m)


anneau(2.36,3.,'Granit')
anneau(3.,3.8,'Pavés sombres')
anneau(3.8,3.96,'Granit')
for r,R in ((3.96,5.4),(5.56,7.)):
    anneau(r,R,'Pavés rosés',part=lambda k: k%6 > 0)
    anneau(r,R,'Granit',part=lambda k: k%6 == 0)
    anneau(R,R+.16,'Granit')


def bande(a, b, w, m='Pavés rosés', z=.005):
    L = hypot(b[0]-a[0],b[1]-a[1])
    q = Plot(p,a[0],a[1],z,atan2(b[1]-a[1],b[0]-a[0]))
    q.face([(0,-w/2,0),(L,-w/2,0),(L,w/2,0),(0,w/2,0)],m)


for o,w in ((1.1,.3),(2.6,.16)):     # a frame of pale stone round the Bourse
    ring = [b.point(s*(L/2+o),t*(W/2+o)) for s,t in corner]
    for i in (0,1):
        bande(ring[i],ring[i+1],w,z=.011+.003*i)
for k in range(9):                   # stripes that lead from Rue Rihour to the Bourse
    x0 = -13.6+2.*k
    bande((x0,-29.6+.35*k),(x0+.6,-16.6+.2*k),.2,z=.003)
for z in (0,1,2):
    bande((-16.4,-28.8+5.*z),(5.4,-27.4+5.*z),.2)
p.draw('Plain',0,0,0)


group('14  •  Autour de la Grand’Place')
vides.reserve(-6.,-24.,24.,17.)
vieux = dict(roofs=('Panne','Panne vieille','Ardoise','Panne orange','Ardoise claire','Panne'),steep=.6,storey=.78)
rangee('Grand’Place • rang nord',11,(-20.6,1.),(-8.9,.2),(1.8,2.5),(3.4,3.9),(3.5,4.2),detail=2,shop=True,
       styles=('volute','step','front','mansard','step','volute'),steep=.8,walls=('Brique','Enduit ocre','Brique rosée','Calcaire','Brique claire'))
rangee('Grand’Place • rang ouest',12,(-23.8,-26.),(-19.6,-1.),(2.4,3.4),(3.4,3.9),(3.2,3.9),shop=True,detail=2)
rangee('Vieux-Lille • rue Esquermoise',30,(-30.,6.6),(-8.6,5.6),(1.9,2.8),(2.9,3.4),(2.8,3.4),**vieux)
rangee('Vieux-Lille • rue de la Clef',31,(-32.,11.2),(-8.2,9.9),(1.9,2.8),(2.9,3.4),(2.7,3.2),**vieux)
rangee('Rang du Beauregard',40,(-5.7,9.6),(-3.9,18.2),(1.14,1.18),(2.7,2.7),(3.,3.),styles=('gable',),floors=4,detail=2,
       walls=('Brique','Brique claire'),roofs=('Ardoise','Ardoise claire'),dormers=(1,),end=True)
haussmann = dict(styles=('mansard',),walls=('Calcaire','Pierre blanche','Enduit gris','Calcaire'),storey=.74)
rangee('Rue Faidherbe • nord',41,(12.6,9.2),(35.,22.2),(2.6,3.8),(3.2,3.6),(2.9,3.4),detail=2,shop=True,**haussmann)
rangee('Rue Faidherbe • sud',42,(12.6,-3.4),(36.,10.2),(2.4,3.4),(3.4,3.8),(3.,3.6),styles=('mansard','gable','gable','step'))
rangee('Rue de Paris',43,(15.4,-10.6),(37.,2.),(2.4,3.2),(3.4,3.8),(3.,3.6),detail=2,shop=True)
for k in range(2):
    rangee(f'Rue du Sec-Arembault {k}',44+k,(20.2+.8*k,-20.4-5.6*k),(44.,-7.-5.6*k),(2.3,3.2),(3.4,3.9),(2.8,3.5))


def chambre(p):
    """The Chamber of Commerce: brick and stone in the Flemish manner, its belfry on the corner of the boulevard."""
    x, d = -14.6, 20.6
    q = Plot(p,x,d,town.ground(x,d-3.),.02)
    w, l, h = 9.4, 5.4, 3.8
    q.block(0,0,h/2-.2,w,l,h+.4,'Brique')
    for f,span,out,side in sides(q,w,l,.02,.01):
        n = round(span/.85)
        for i in range(n):
            u = ((i+.5)/n-.5)*span
            arch(f,u,-out-.015,.12,.56,1.,.28,'Pierre blanche',8)
            arch(f,u,-out-.03,.12,.42,.9,.21,'honey',8)
            for z in (1.42,2.6):
                fenetre(f,u,-out,z,.42,.76)
            f.block(u-.5*span/n,-out-.03,h/2,.11,.09,h,'Pierre blanche')
        for z in (1.2,2.38,3.5):
            f.block(0,-out,z,span+.06,.12,.09,'Pierre blanche')
    toit(q,w,l,h,2.2,'Ardoise','Brique')
    slope = 2*2.2/l
    for i in range(3):
        g = Plot(q,(i-1.)*3.,-l/2+.06)
        redents(g,1.9,0,h,1.7,'Brique','Pierre blanche',5,.16)
        g.face([(0,0,h+1.5),(0,1.5/slope,h+1.5),(-.86,0,h)],'Ardoise')
        g.face([(0,1.5/slope,h+1.5),(0,0,h+1.5),(.86,0,h)],'Ardoise')
        fenetre(g,0,-.09,h+.12,.44,.62,detail=2)
        lucarne(q,(i-1.)*3.+1.5,l/2,h,slope,.34,.46,.4,'Brique','Ardoise')
    for u in (-4.2,-1.4,1.5):
        cheminee(q,u,.4,h+1.2,h+2.8,.24)
    t = Plot(q,5.5,-1.9)
    t.block(0,0,3.3,1.5,1.5,6.8,'Brique')
    for s,r in corner:
        t.block(s*.68,r*.68,3.3,.26,.26,6.84,'Pierre blanche')
    for f,_,out,_ in sides(t,1.5,1.5,.02,-.03):
        for k in range(5):
            f.block(0,-out-.01,.9+k,1.4,.05,.07,'Pierre blanche')
            if k < 4:
                for s in (-.22,.22):
                    fenetre(f,s,-out,1.1+k,.2,.62)
        arch(f,0,-out-.02,5.05,.96,1.5,.48,'Pierre blanche',10)
        polygon(f,[(.42*cos(k*pi/10),5.95+.42*sin(k*pi/10)) for k in range(20)],-out-.07,.06,'Dorure')
        polygon(f,[(.36*cos(k*pi/10),5.95+.36*sin(k*pi/10)) for k in range(20)],-out-.09,.06,'Cadran')
        f.block(.0,-out-.1,6.04,.03,.02,.24,'Fonte')
        f.block(.08,-out-.1,5.94,.2,.02,.03,'Fonte')
    for z,w1,h1 in ((6.74,1.72,.1),(6.84,1.96,.12)):
        t.block(0,0,z,w1,w1,h1,'Pierre blanche')
    for s,r in corner:
        t.block(s*.84,r*.84,7.1,.2,.2,.42,'Pierre blanche')
        lathe(t,s*.84,r*.84,[(7.3,.13),(7.62,.01)],'Ardoise',4,pi/4)
        for k in range(5):
            t.block(s*.84 if r > 0 else (k-2)*.27,(k-2)*.27 if r > 0 else s*.84,7.02,.05,.05,.24,'Pierre blanche')
        t.block(0 if r > 0 else s*.84,s*.84 if r > 0 else 0,7.16,1.6 if r > 0 else .08,.08 if r > 0 else 1.6,.05,'Pierre blanche')
    lathe(t,0,0,[(6.9,.42),(8.4,.42)],'honey',8,pi/8)
    for k in range(8):
        a = (k+.5)*pi/4
        t.vertical(.6*cos(a),.6*sin(a),6.9,8.42,.085,'Pierre blanche',n=6)
        archivolt(Plot(t,0,0,0,k*pi/4),0.,-.6,8.02,.17,.17,.12,.08,'Pierre blanche',5)
    lathe(t,0,0,[(8.36,.6),(8.4,.74),(8.52,.76),(8.54,.62)],'Pierre blanche',8,pi/8)
    lathe(t,0,0,[(8.54,.66),(8.68,.6),(8.9,.54),(9.14,.44),(9.3,.3),(9.44,.2)],'Ardoise',8,pi/8)
    lathe(t,0,0,[(9.4,.17),(9.86,.17)],'Pierre blanche',8,pi/8)
    lathe(t,0,0,[(9.86,.25),(9.94,.23),(10.1,.13),(10.8,.025)],'Ardoise',8,pi/8)
    lathe(t,0,0,[(10.76,.02),(10.86,.07),(10.94,.05),(11.1,.02),(11.4,.005)],'Dorure',6)
    x, d, z = t.point(1.3,-2.2,3.2)
    lamp('Beffroi • projecteur',xyz(x,d,z),90.,.5,'ffd0a0',xyz(*t.point(0,0,6.8)))


def opera(p):
    """Cordonnier's Opera: three great arches between Ionic columns under a carved pediment."""
    x, d = 4.9, 25.6
    q = Plot(p,x,d,town.ground(x,d-5.),0.,.9)
    w, l, h = 9.4, 10.8, 4.2
    q.block(0,.15,h/2-.3,w,l-.3,h+.6,'Calcaire')
    f = Plot(q,0,-l/2+.3)
    f.block(0,-.25,h/2-.3,6.3,.7,h+.6,'Calcaire')
    f.block(0,-1.2,.0,7.4,1.6,.5,'Granit clair')
    f.block(0,-1.35,-.16,8.,2.,.5,'Granit clair')
    for z,o,m in ((1.55,.07,'Pierre blanche'),(4.02,.08,'Pierre blanche'),(4.14,.16,'Pierre blanche')):
        f.block(0,-.28,z,6.3+2*o,.78+2*o,.1,m)
        q.block(0,.15,z,w+2*o,l-.3+2*o,.1,m)
    for i in range(5):
        arch(f,(i-2)*1.12,-.615,.28,.62,1.12,.31,'Pierre blanche',8)
        arch(f,(i-2)*1.12,-.63,.28,.48,1.02,.24,'honey',8)
    for i in range(3):
        u = (i-1)*1.86
        arch(f,u,-.615,1.72,1.18,2.14,.59,'Pierre blanche',12)
        arch(f,u,-.63,1.8,.96,1.94,.48,'honey',12)
        archivolt(f,u,-.72,3.26,.48,.48,.13,.12,'Pierre blanche',10)
        for s in (-.2,0.,.2):
            f.block(u+s,-.65,2.7,.035,.04,1.72,'Bois')
        for z in (2.3,2.8,3.26):
            f.block(u,-.65,z,.94,.04,.035,'Bois')
    for u in (-2.96,-2.62,-1.1,-.76,.76,1.1,2.62,2.96):
        f.vertical(u,-.8,1.6,3.9,.095,'Pierre blanche',.08,n=8)
        f.block(u,-.8,3.92,.26,.2,.09,'Pierre blanche')
        f.block(u,-.8,1.66,.26,.26,.12,'Pierre blanche')
    f.block(0,-.76,4.03,6.4,.5,.16,'Pierre blanche')
    f.block(0,-.76,4.15,6.64,.66,.08,'Pierre blanche')
    polygon(f,[(-3.1,4.18),(3.1,4.18),(0,5.3)],-.86,1.2,'Calcaire')
    for s in (-1,1):
        polygon(f,[(s*3.32,4.18),(s*3.32,4.32),(0,5.52),(0,5.36)][::s],-1.04,.9,'Pierre blanche')
        f.face([(s*3.34,-1.04,4.33),(s*3.34,1.6,4.33),(0,1.6,5.53),(0,-1.04,5.53)][::s],'Zinc patiné')
        u = s*3.92                       # wings with their own windows and reliefs
        for z,k in ((.36,.9),(1.84,1.3)):
            fenetre(f,u,0.,z,.5,k,detail=2)
        lathe(f,u,-.06,[(3.3,.2),(3.42,.26),(3.6,.2),(3.76,.24),(3.9,.12),(3.98,.05)],'Pierre blanche',7,stretch=.5)
        lathe(f,s*3.3,-.7,[(4.3,.14),(4.6,.12),(4.86,.16),(5.,.06),(5.1,.09),(5.18,.03)],'Bronze',7)
    for k,(u,z) in enumerate(((-1.7,.34),(-1.25,.5),(-.8,.64),(-.36,.8),(0,.96),(.36,.8),(.8,.64),(1.25,.5),(1.7,.34))):
        lathe(f,u,-.88,[(4.22,.12),(4.24+.55*z,.1),(4.24+.75*z,.05),(4.24+.86*z,.075),(4.24+z,.03)],'Pierre blanche',6)
    lathe(f,0,-.6,[(5.46,.2),(5.6,.18),(5.86,.12),(6.02,.15),(6.1,.05),(6.18,.08),(6.27,.03)],'Dorure',7)
    for g,span,out,side in sides(q,w,l,0.,-.1):
        if side%2:
            for i in range(9):
                u = ((i+.5)/9-.5)*(span-.6)
                fenetre(g,u,-out,1.9,.5,1.2)
                fenetre(g,u,-out,.4,.42,.74)
    base = [(u*(w/2+.12),.15+v*(l/2-.03)) for u,v in corner]
    rings(q,[[(u,v,z) for u,v in base] for z in (4.19,4.24)]
            +[[(u*3.8,.3+v*4.3,5.2) for u,v in corner],[(u*3.5,.3+v*4.,5.3) for u,v in corner]],'Ardoise')
    for u in (-3.05,3.05):
        lucarne(q,u,l/2-.18,4.24,.787,.06,.56,.46,'Pierre blanche','Zinc patiné')
    for u in (-3.5,3.5):
        lathe(q,u,-3.85,[(5.25,.1),(5.5,.05),(5.6,.1),(5.75,.02)],'Plomb',6)
    q.block(0,1.9,5.1,5.4,5.,2.2,'Calcaire')
    q.block(0,1.9,6.1,5.6,5.2,.12,'Pierre blanche')
    rings(q,[[(u*2.86,1.9+v*2.66,z) for u,v in corner] for z in (6.16,6.2)]+[[(u*1.5,1.9+v*1.3,6.86) for u,v in corner]],'Zinc patiné')
    for u in (-1.8,-.6,.6,1.8):
        quad(q,u,-.62,5.42,.5,.46,'smoke')
    for u in (-2.6,2.6):
        x, d, z = f.point(u,-3.4,.3)
        lamp('Opéra • façade',xyz(x,d,z),110.,.7,'ffce98',xyz(*f.point(.5*u,-.6,3.4)))


p = city_parts()
chambre(p)
opera(p)
p.draw('Place du Théâtre',0,0,0)


group('15  •  Autour de la place Rihour')
for d in range(-70,-30):
    vides.reserve(rue(d),d+.5,3.,1.1,fixed=True)
place = -8.4, -52.6


def ogive(f, u, y, z, w, h, m, n=6):
    """A flat pointed arch, h to its tip."""
    k = z+h-.866*w
    pts = [(u-w/2,z),(u+w/2,z)]+[(u-w/2+w*cos(i*pi/3/n),k+w*sin(i*pi/3/n)) for i in range(n+1)]
    pts += [(u+w/2-w*cos(i*pi/3/n),k+w*sin(i*pi/3/n)) for i in range(n-1,-1,-1)]
    f.face([(a,y,b) for a,b in pts],m)


def rihour(p, x, d, turn):
    """What is left of the palace of the dukes of Burgundy: the chapel, its stair turret and the war memorial."""
    q = Plot(p,x,d,0.,turn)
    w, l, h = 7.8, 3.4, 3.7
    q.block(0,0,h/2,w,l,h,'Brique rosée')
    toit(q,w,l,h,2.9,'Ardoise','Brique rosée',over=.16)
    q.block(0,0,h-.02,w+.2,l+.2,.12,'Pierre blanche')
    for f,span,out,side in sides(q,w,l,turn):
        n = 2 if side%2 else 5
        f.block(0,-out,.16,span+.1,.16,.32,'Grès')
        f.block(0,-out,1.12,span+.06,.1,.08,'Pierre blanche')
        for i in range(n+1):
            u = i*(span-.3)/n-(span-.3)/2
            for z0,z1,o in ((0.,1.9,.46),(1.9,3.,.34),(3.,3.7,.2)):
                f.block(u,-out-o/2,(z0+z1)/2,.3,o,z1-z0,'Brique rosée')
                f.block(u,-out-o/2-.02,z1,.34,o+.05,.07,'Pierre blanche')
            f.vertical(u,-out-.12,3.7,4.2,.1,'Pierre blanche',.01,n=4)
        for i in range(n):
            u = (i+.5)*(span-.3)/n-(span-.3)/2
            ogive(f,u,-out-.015,1.2,.92,2.28,'Pierre blanche')
            ogive(f,u,-out-.03,1.28,.76,2.1,'curtain' if i%2 else 'honey')
            for s in (-.13,.13):
                f.block(u+s,-out-.045,1.95,.035,.03,1.36,'Pierre blanche')
            for s in (-.19,0.,.19):
                archivolt(f,u+s,-out-.06,2.6,.09,.12,.03,.04,'Pierre blanche',5)
            archivolt(f,u,-out-.06,2.86,.12,.12,.03,.04,'Pierre blanche',8,0,2*pi)
            for s in (-.24,.24):
                fenetre(f,u+s,-out,.42,.26,.52)
    k = 2*2.9/l
    for i in range(4):
        lucarne(q,(i-1.5)*1.7,l/2,h,k,.26,.42,.42,'Brique rosée','Ardoise')
    t = Plot(q,4.5,-1.25)
    lathe(t,0,0,[(0,.92),(.3,.92),(.34,.84),(5.6,.84)],'Brique',8,pi/8)
    for z in (1.12,2.3,3.5,4.6,5.5):
        lathe(t,0,0,[(z,.88),(z+.09,.88)],'Pierre blanche',8,pi/8)
    for i in range(8):
        f = Plot(t,0,0,0,i*pi/4)
        fenetre(f,0,-.777,.5+.62*i if i < 7 else 1.5,.22,.5)
        fenetre(f,0,-.777,4.82,.3,.5,glass='honey')
    lathe(t,0,0,[(5.58,1.02),(5.68,1.),(6.4,.62),(7.4,.18),(7.9,.03)],'Ardoise',8,pi/8)
    lathe(t,0,0,[(7.86,.03),(7.96,.08),(8.04,.03),(8.3,.01)],'Dorure',6)
    m = Plot(q,1.6,-3.1)                 # Edgar Boutry's memorial of 1927
    for i in range(3):
        m.block(0,-.2+.12*i,.06+.12*i,4.4-.4*i,1.9-.3*i,.12,'Granit clair')
    m.block(0,.1,1.3,3.4,.6,1.9,'Pierre blanche')
    m.block(0,.1,2.3,3.6,.74,.12,'Pierre blanche')
    m.block(0,.1,2.62,1.7,.6,.56,'Pierre blanche')
    for i in range(9):
        lathe(m,(i-4)*.36,-.28,[(.4,.12),(.8,.11),(1.1,.13),(1.2,.05),(1.26,.075),(1.38,.03)],'Calcaire',6)
    lathe(m,0,.1,[(2.88,.24),(3.3,.2),(3.62,.24),(3.72,.08),(3.8,.11),(3.94,.04)],'Pierre blanche',8)


p = city_parts()
rihour(p,-12.6,-43.6,-.1)
plots.reserve(-12.4,-43.8,10.4,6.,-.1,fixed=True)
vides.reserve(place[0]-2.,place[1]+.6,12.4,10.6,.02,fixed=True)
garde = -.489+pi
maison(p,7.4,-26.4,0.,9.,4.,2.9,2,'Pierre blanche','Ardoise',garde,'mansard',1.7,bays=9,detail=2,stacks=4)
q = Plot(p,7.4,-26.4,0.,garde)
polygon(q,[(-2.3,2.98),(2.3,2.98),(0,4.3)],-2.1,.4,'Pierre blanche')
polygon(q,[(.4*cos(k*pi/8),3.45+.4*sin(k*pi/8)) for k in range(16)],-2.16,.06,'Dorure')
hall = Plot(q,0,5.5)
hall.block(0,0,1.35,7.2,6.8,2.7,'Enduit gris')
for f,span,out,side in sides(hall,7.2,6.8,garde):
    f.block(0,-out,.5,span+.06,.1,1.,'Brique sombre')
    for i in range(7):
        u = (i-3)*span/7.2
        f.block(u-.5*span/7.2,-out-.03,1.85,.1,.08,1.7,'Pierre blanche')
        fenetre(f,u,-out,1.5,.5,.8,detail=1)
toit(Plot(hall,0,0,0,pi/2),6.8,7.2,2.7,.95,'Zinc patiné','Enduit gris')
for i in range(3):
    for s in (-1,1):
        g = Plot(hall,s*1.8,(i-1)*2.,2.7+.95*.5,0.)
        g.block(0,0,.1,1.,1.1,.36,'Plomb')
        g.block(0,0,.3,.86,.96,.05,'honey')
plots.reserve(*q.point(0,3.2)[:2],9.6,11.4,garde,fixed=True)
maison(p,15.6,-30.8,0.,6.6,5.2,5.2,5,'Brique claire','Ardoise',garde,'step',3.1,bays=6,detail=2,stacks=2)
q = Plot(p,15.6,-30.8,0.,garde+pi)
for u in (-1.5,1.5):
    fenetre(q,u,-2.61,5.5,.42,.66,detail=2)
fenetre(q,0.,-2.61,7.,.3,.5,detail=2)
q = Plot(p,15.6,-30.8,0.,garde)
q.block(0,-2.5,8.46,1.5,.5,.3,'Pierre blanche')
for u,z in ((-.42,8.6),(0.,8.72),(.42,8.6)):
    lathe(q,u,-2.5,[(z,.2),(z+.3,.16),(z+.62,.13),(z+.84,.17),(z+.96,.06),(z+1.03,.09),(z+1.14,.03)],'Dorure',8)
plots.reserve(*q.point(0,0)[:2],7.,5.6,garde,fixed=True)
p.draw('Grande Garde, Voix du Nord et palais Rihour',0,0,0)
rangs = -34.4, -40., -48.8, -54.4, -63.2, -68.8
for k,d in enumerate(rangs):
    rangee(f'Rue Neuve {k}',60+k,(rue(d)+1.8,d),(40.,d-8.8),(2.2,3.4),(3.4,4.1),(2.8,3.6),detail=2,gaps=.06,shop=k == 0)
    rangee(f'Rue Nationale {k}',80+k,(-42.,d-3.),(rue(d)-1.8,d),(2.2,3.4),(3.4,4.1),(2.8,3.6),detail=2,gaps=.06)


group('16  •  Lille, Euralille')


def treille():
    """Notre-Dame de la Treille: neo-Gothic choir and transept behind the marble arch of 1999."""
    b = city_parts()
    b.block(0,.8,1.1,2.1,5.6,2.2,'stone')
    toit(Plot(b,0,.8,0,pi/2),5.6,1.3,3.1,1.1,'Ardoise claire','stone')
    b.block(0,.8,2.6,1.2,5.6,1.1,'stone')
    b.block(0,2.6,1.4,3.8,1.3,2.8,'stone')
    toit(Plot(b,0,2.6),3.8,1.3,2.8,1.1,'Ardoise claire','stone')
    lathe(b,0,4.4,[(0,1.05),(2.2,1.05),(2.3,.62),(3.,.62),(4.,.03)],'stone',8,pi/8)
    for i in range(6):
        for s in (-1,1):
            b.block(s*1.14,-1.6+1.05*i,1.2,.2,.2,2.4,'stone')
            b.vertical(s*1.14,-1.6+1.05*i,2.4,2.95,.12,'stone',.01,n=4)
            quad(Plot(b,0,0,0,s*pi/2),(-1.6+1.05*i+.52)*s,-1.07,.7,.34,1.1,'curtain')
    f = Plot(b,0,-2.05)
    f.block(0,.1,1.2,2.6,.3,2.4,'stone')
    ogive(f,0,-.06,0.,2.3,3.7,'Marbre rosé',10)
    f.add([(u,v,w) for v in (-.05,.24) for u,w in ((-1.2,2.),(1.2,2.),(0,3.8))],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'stone')
    ogive(f,0,-.09,.1,.62,1.3,'reveal',5)
    polygon(f,[(.42*cos(k*pi/10),2.3+.42*sin(k*pi/10)) for k in range(20)],-.12,.05,'honey')
    for s in (-1,1):
        f.block(s*1.2,0,1.5,.32,.4,3.,'stone')
        f.vertical(s*1.2,0,3.,3.7,.2,'stone',.02,n=4)
    return b


def tour_de_lille():
    """Portzamparc's tower stands on the station like a ski boot."""
    b = city_parts()
    skin = bd.facade('cfd0d2',.3,.32,pane=(.56,.62),frame='e6e4df',lit=.46,haze=.2)
    polygon(b,[(-1.,1.),(3.3,1.),(3.3,2.7),(.5,3.1),(.8,7.8),(-1.12,8.5)],-.66,1.32,skin)
    b.block(1.1,0,.5,4.,1.,1.,'smoke')
    return b


def beffroi():
    """The concrete and brick belfry of the town hall, 104 m, narrow at the top like a Flemish gable."""
    b = city_parts()
    b.block(0,0,3.1,1.1,1.1,6.2,'Brique')
    b.block(1.9,.9,.8,4.4,2.6,1.6,'Brique')
    toit(Plot(b,1.9,.9),4.4,2.6,1.6,1.,'Ardoise','Brique')
    for f,_,out,_ in sides(b,1.1,1.1,0.,-2.):
        for u in (-.5,-.17,.17,.5):
            f.block(u,-out-.03,3.2,.1 if abs(u) < .4 else .14,.1,6.4,'Pierre blanche')
        for k in range(11):
            for u in (-.335,0.,.335):
                quad(f,u,-out-.012,.7+.48*k,.15,.3,('smoke','smoke','honey','cool')[(k+int(9*u))%4])
        polygon(f,[(.3*cos(k*pi/8),5.86+.3*sin(k*pi/8)) for k in range(16)],-out-.12,.05,'Cadran')
    for z,w,h in ((6.3,1.4,.16),(6.46,1.26,.16)):
        b.block(0,0,z,w,w,h,'Pierre blanche')
    b.block(0,0,7.,.8,.8,1.,'Brique')
    for s,t in corner:
        b.block(s*.4,t*.4,6.9,.16,.16,1.1,'Pierre blanche')
        b.vertical(s*.6,t*.6,6.5,7.2,.09,'Pierre blanche',.01,n=4)
    b.block(0,0,7.54,1.,1.,.12,'Pierre blanche')
    b.block(0,0,8.,.52,.52,.84,'Brique')
    for s,t in corner:
        b.block(s*.26,t*.26,7.96,.12,.12,.9,'Pierre blanche')
    b.block(0,0,8.46,.68,.68,.1,'Pierre blanche')
    lathe(b,0,0,[(8.5,.2),(8.9,.2)],'Globe',8)
    lathe(b,0,0,[(8.9,.27),(9.02,.2),(9.5,.02)],'copper',8)
    return b


town.reserve(-13.6,20.6,12.6,7.4).reserve(4.9,25.6,10.,11.6).reserve(-4.2,14.,3.6,10.6)
town.avenue([(-3.9,20.),(-4.6,36.),(-4.8,60.),(-4.2,82.),(-3.,104.)],2.2)
town.put(treille(),*town.spot(-16.4,.421),-.84,name='Notre-Dame de la Treille',haze=.14,flood=.3,scale=1.45)
town.put(bd.domed(4.4,wall='brick',cap='slate'),*town.spot(-19.7,.416),name='Sainte-Marie-Madeleine',haze=.2,scale=1.1)
town.put(tour_de_lille(),*town.spot(7.4,.408),.12,name='Tour de Lille',haze=.18)
town.put(bd.skyscraper(7.6,1.8,.9,style='glass',crown='slope',podium=False),*town.spot(11.2,.418),-.4,name='Tour Lilleurope',haze=.24)
for i,h in enumerate((3.4,4.2,3.6,4.)):
    town.put(bd.skyscraper(h,1.1,.9,style=('ribbon','glass')[i%2],podium=False),*town.spot(14.2+.9*i,.408-.003*(i%2)),.3,haze=.2)
town.put(bd.hall(5.4,9.,2.9),*town.spot(13.2,.426),-.62,name='Gare Lille-Flandres',haze=.12)
town.put(bd.church(5.8,1,wall='stone',roof='slate',cap='stone'),*town.spot(16.,.436),-.84,name='Saint-Maurice',haze=.1,scale=1.15)
town.put(beffroi(),*town.spot(18.4,.452),.32,name='Beffroi de l’hôtel de ville',haze=.12,flood=.35,scale=1.02)


def libre(x, d):
    """The town starts behind the houses drawn by hand."""
    return d > (27. if -18.6 < x < 12.4 else 14.6 if x < 0 else 13.8+.58*(x-12.4))


def quartier(x, d):
    r, u = town.rng.random(), x*town.lens.scale(d)
    if d < 34:
        return 'old' if u < 4 else 'quarter'
    if 1.5 < u < 8 and 48 < d < 66:
        return 'park' if r < .7 else 'quarter'
    if d < 70:
        return 'quarter' if r < .7 else 'old' if r < .86 else 'park'
    if -7 < u < 7:                       # nothing tall below the sun and beside the Opera
        return 'villas' if r < .5 else 'quarter'
    return 'villas' if r < .55 else 'quarter' if r < .7 else 'estate' if r < .8 else 'industry' if r < .9 else 'park'


town.fill(quartier,walls=('b87662','c99379','e6d6bd','a96a56','dcc29b','d3cabd','b98068'),
          roofs=('a4604a','8a5344','6b7480','5e6875','b06d50'),roof=('gable','mansard','gable','hip'),old=('gable','gabled','gable'),
          lamps=5,glow=1.2,lit=.34,apron=.5,where=libre)
flandre = bd.plain('Flandre',77,near=104.,far=170.,level=town.base(104.)-.05,top=.3745,haze=(.14,.4),paint=62.,cell=(11.,7.),
                   woods=.08,villages=.1,leafy=.7)
for u,top,h in ((-18.6,.3815,1.5),(-9.2,.3775,1.7),(-3.1,.3785,1.4),(3.6,.3765,1.9),(6.9,.3795,1.5),(16.6,.378,1.6)):
    flandre.put(bd.church(h,1,wall='brick',roof='slate',head=('spire','needle')[int(10*h)%2],cap='slate'),*flandre.spot(u,top),.5,haze=.3)
for u,top,h in ((4.6,.3775,1.6),(5.3,.379,1.9),(6.1,.3772,1.7),(-6.2,.379,1.5),(11.,.3785,1.7)):
    flandre.put(bd.chimney(h,tone='a8705a',bands=None,lights=False),*flandre.spot(u,top),haze=.3)
bd.hills('Monts de Flandre',[(-40,.1),(-20,.16),(-8,.1),(1,.12),(7,.22),(10.4,.42),(12.6,.36),(15.2,.74),(17.,1.),(19.,.78),(22.5,.5),(27,.42),(40,.2)],
         d=186.,foot=.3752,haze=.42,seed=5,detail=.7)


group('17  •  Terrasses et kiosques')


def parasol(p, x, y, r=.5, h=.86, m='Toile', z=0.):
    p.vertical(x,y,z,z+h,.018,'Fonte',n=4)
    lathe(p,x,y,[(z+h-.2,r),(z+h-.15,r),(z+h,.03)],m,8,pi/8,caps=False)


def table(p, x, y, a, z=0.):
    q = Plot(p,x,y,z,a)
    q.vertical(0,0,0,.17,.02,'Fonte',n=4)
    q.vertical(0,0,.16,.18,.13,'Pierre blanche',n=8)
    for s in (-1,1):
        q.block(s*.24,0,.1,.12,.12,.02,'Bois')
        q.block(s*.29,0,.17,.02,.12,.14,'Bois')


def fleuriste(p, x, y, a, m):
    """A flower stall under a striped awning."""
    q = Plot(p,x,y,0.,a)
    q.block(0,0,.12,1.,.5,.24,'Bois')
    for i in range(7):
        for j in range(3):
            q.block((i-3)*.14,(j-1)*.15,.29,.12,.13,.1,paint.choice(('d9486b','f0b43c','f3e9dc','c93b34','8f5aa8','6f9a3f','ee8a5a')))
    for u in (-.5,.5):
        for v in (-.3,.3):
            q.block(u,v,.38,.025,.025,.76,'Menuiserie')
    frieze(q,0,0,[(.7,1.16,.78),(.75,1.16,.78),(.94,1.16,.02)],m)
    plots.reserve(x,y,1.3,1.,a,fixed=True)


p, r = city_parts(), Random(61)
cafes = []


def terrasse(x, d, turn, n, m, awnings, step=1.06):
    q = Plot(p,x,d,0.,turn)
    for i in range(n):
        for j in range(m):
            u, v = (i-(n-1)/2)*step+r.uniform(-.06,.06), -j*step
            x1, d1, _ = q.point(u,v)
            if not plots.fits(x1,d1,.7,.7,turn):
                continue
            parasol(p,x1,d1,.5,.86,r.choice(awnings))
            table(p,x1-.03,d1-.08,turn+r.uniform(-.4,.4))
            table(p,x1+r.choice((-.54,.54)),d1+r.uniform(-.16,.16),turn+1.2)
            cafes.append((x1,d1))


for a in (dict(x=-15.6,d=-1.,turn=-.06,n=8,m=2,awnings=('Toile rouge','Toile rouge','Toile')),
          dict(x=-17.7,d=-9.,turn=1.4,n=7,m=2,awnings=('Toile','Toile','Toile verte')),
          dict(x=-19.,d=-19.4,turn=1.4,n=7,m=2,awnings=('Toile rouge','Toile')),
          dict(x=9.4,d=-6.6,turn=1.08,n=5,m=2,awnings=('Toile','Toile','Toile rouge')),
          dict(x=12.7,d=-12.6,turn=.5,n=4,m=2,awnings=('Toile verte','Toile')),
          dict(x=-1.2,d=-31.6,turn=-.3,n=4,m=1,awnings=('Toile',)),
          dict(x=place[0]-1.8,d=place[1]-2.6,turn=.02,n=8,m=2,awnings=('Toile','Toile rouge','Toile')),
          dict(x=-14.8,d=-26.2,turn=.05,n=5,m=2,awnings=('Toile','Toile','Toile verte')),
          dict(x=10.6,d=14.6,turn=.1,n=4,m=1,awnings=('Toile',))):
    terrasse(**a)
for x,d,a,m in ((-2.6,-14.4,-.3,'Toile rouge'),(-1.2,-15.,-.3,'Toile verte'),(.2,-15.6,-.3,'Toile'),(-12.4,-15.4,.5,'Toile verte'),(-13.2,-14.,.9,'Toile rouge')):
    fleuriste(p,x,d,a,m)
p.draw('Terrasses',0,0,0)

surface('Parquet','da9856',.53,texture=('994c2a',(2.,15.,1.),.026))
surface('Marqueterie','79422f',.57,texture=('461e15',(3.,12.,2.),.022))
surface('Ruban','a71f39',.54,texture=('771933',(3.,7.,6.),.008))
surface('Bouquiniste','14716d',.68,texture=('125152',(6.,3.,2.),.018))


def couple(p,x,y,a,cloth):
    """Two dancers in a turn, one long step and a gathered skirt."""
    q=Plot(p,x,y,.082,a,1.182)
    dark, skin, hair = '252737','d08b66','48251f'
    for s,shirt in ((-1,dark),(1,cloth)):
        for t in (-1,1):
            shoe=(s*.108+t*.104,t*.061,.017)
            knee=(s*.072+t*.052,t*.035,.105)
            q.tube(shoe,knee,.016,dark if s<0 else skin,.022,n=5)
            q.tube(knee,(s*.086,t*.02,.195),.024,shirt,.032,n=5)
            q.tube(shoe,(shoe[0]-.046*s,t*.062,.014),.019,hair,n=5)
        q.tube((.082*s,0,.176),(.061*s,0,.326),.039,shirt,.062,n=7)
        q.vertical(.053*s,0,.314,.356,.021,skin,n=6)
        q.vertical(.052*s,0,.34,.414,.041,skin,.036,7)
        q.vertical(.062*s,0,.388,.439,.046,hair,.026,7)
        q.tube((s*.063,-.04,.308),(s*.092,-.105,.281),.019,shirt,n=5)
        q.tube((s*.092,-.105,.281),(0.,-.154,.333),.017,skin,n=5)
        q.tube((s*.072,.041,.304),(-s*.068,.055,.271+.03*s),.019,shirt,n=5)
    for i in range(12):
        def fold(k,low):
            angle=k*pi/6
            radius=(.136+.019*(k%2)) if low else .044
            return ((.146 if low else .082)+radius*cos(angle),radius*sin(angle),
                    .125+.042*cos(angle) if low else .202)
        q.face([fold(i,True),fold(i+1,True),fold(i+1,False),fold(i,False)],cloth)
    q.vertical(.096,0,.394,.436,.038,hair,.029,6)


def milonga(x,d):
    """Open-air version of the summer dancing in the Vieille Bourse courtyard."""
    p=city_parts()
    q=Plot(p,x,d,.007,-.17)
    lathe(q,0,0,[(-.028,2.798),(.051,2.798),(.073,2.748)],'Marqueterie',48)
    for i in range(48):
        a,b=i*pi/24,(i+1)*pi/24
        for inner,outer,wood in ((.0,.465,'Marqueterie'),(.465,2.483,'Parquet'),(2.557,2.647,'Bourse crème')):
            pts=[(r*cos(t),r*sin(t),.081) for r,t in ((inner,a),(outer,a),(outer,b),(inner,b))]
            q.face(pts if inner else pts[:3],wood)
        if i%2:
            q.face([(r*cos(t),r*sin(t),.087) for r,t in ((.414,a-.131),(.755,a),(.414,b))],'Dorure')
    # Vary the steps, keeping each pair legible from the starting camera.
    for i,turn in enumerate((.28,.91,2.61,3.53,5.89,6.38,8.82,9.8)):
        angle=i*pi/4+.061
        couple(q,1.69*cos(angle),1.69*sin(angle),turn,('Ruban','Toile','Bouquiniste','e99543')[i%4])
    couple(q,.097,-.16,-.532,'Ruban')
    # Keep the near edge of the floor open. Bulbs run round the back,
    # hanging from narrow striped standards by the audience.
    for i in range(7):
        a = (i-3)*.596
        u,v=2.73*sin(a),2.73*cos(a)
        q.vertical(u,v,.06,1.656,.028,'Fonte',n=6)
        q.vertical(u,v,.07,.25,.068,'Dorure',.034,7)
        q.vertical(u,v,1.615,1.76,.082,'Globe',.064,7)
        if i%2:
            lamp('Bal • guirlande',xyz(*q.point(.814*u,.814*v,1.318)),19.,.439,'ffbc75')
        if i:
            for j in range(1,9):
                t=j/8
                point=(U+(u-U)*t,V+(v-V)*t,1.612-.262*sin(pi*t))
                q.tube(last,point,.011,'Fonte',n=4)
                if j%2:
                    q.vertical(*point[:2],point[2]-.114,point[2]-.008,.054,'Globe',.032,n=6)
                last=point
        U,V,last=u,v,(u,v,1.612)
    for u in (-1.,1.):
        lamp('Bal • piste',xyz(*q.point(u,-1.051,1.938)),43.,.689,'ffcf99')
    plots.reserve(x,d,5.571,5.57,-.17,fixed=True)
    p.draw('Tango sur la Grand’Place',0,0,0)


def livres(p,x,d,turn,tint):
    q=Plot(p,x,d,.012,turn)
    q.block(0.,0.,.134,1.557,.541,.268,'Bouquiniste')
    q.block(0.,0.,.304,1.664,.596,.081,'Bois')
    q.block(0.,.28,.466,1.603,.044,.411,'Bouquiniste')
    for j in range(5):
        for k in range(2):
            for i in range(7):
                u=(j-2)*.307+(i-3)*.039
                v=(k-.5)*.215
                h=livres_rng.uniform(.096,.171)
                q.block(u,v,.34+h*.5,.035,.119,h,livres_rng.choice(('Bourse crème','Ruban','225980','d59841','Toile verte','Brique','Toile')))
    for s in (-1,1):
        q.vertical(.791*s,.217,0.,1.029,.024,'Bois',n=5)
    for k in range(9):
        m=tint if k%2==0 else 'Toile'
        a,b=(k-4.5)*.201,(k-3.5)*.201
        q.face([(a,-.337,.914),(b,-.337,.914),(b,.397,1.083),(a,.397,1.083)],m)
        q.face([(a,-.337,.914),(a,-.337,.842),((a+b)/2,-.337,.791),(b,-.337,.842),(b,-.337,.914)],m)
    lamp('Bouquinistes',xyz(*q.point(0.,-.042,.761)),2.9,.211,'ffc382')
    plots.reserve(x,d,1.87,.749,turn,fixed=True)


milonga(.236,-9.763)
livres_rng=Random(1908)
p=city_parts()
for i in range(4):
    livres(p,-9.148+1.904*i,-16.22-.371*i,-.192,('Bouquiniste','Toile rouge')[i%2])
p.draw('Bouquinistes',0,0,0)


group('18  •  Tilleuls et platanes')
crowns = Batch([foliage('Feuillage '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','345a3c','587f3f','7f8f3e','a9a24a')])
twigs, wood = city_parts(), Random(5150)
lime, plane, copper = (0,1,2,3), (5,6,3,4), (1,7,8,4)


def rameau(p, r, h, shade, n, leaf=1.):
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


def arbre(x, d, z, h, spread=1., shade=lime, sprigs=18, n=9, leaf=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        rameau(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def feuiller():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


p = city_parts()


def bac(x, d, h=1.7):
    """A small tree in a square planter, as on the terraces of the Grand'Place."""
    p.block(x,d,.2,.46,.46,.4,'Bois')
    p.block(x,d,.41,.5,.5,.04,'Fonte')
    arbre(x,d,.38,h,.95,lime,14,8)


for x,d in ((1.6,19.),(4.6,18.4),(-1.6,18.8),(9.6,18.2),(11.6,17.2)):
    arbre(x,d,town.ground(x,d),wood.uniform(1.8,2.3),1.,lime,16)
for x,d,h in ((-23.2,3.2,3.),(-25.4,2.4,3.4),(-27.8,3.4,3.1),(-24.6,4.6,2.8),(-30.,2.6,3.3)):
    arbre(x,d,0.,h,1.,lime,26,13,.78)
for x,d in ((-10.6,-2.6),(-20.2,-3.2),(-17.6,-14.4),(-18.8,-25.2),(10.6,-9.6),(8.4,-10.8),(12.4,-1.2)):
    bac(x,d)
feuiller()
for x,d in ((-16.4,-30.2),(-13.6,-30.8),(-10.8,-31.4),(1.2,-30.2),(3.,-31.2)):
    arbre(x,d,0.,wood.uniform(2.5,3.),1.,plane,22,11,.86)
feuiller()
for i in range(5):
    for s in (0,1):
        x, d = place[0]-5.6+2.5*i, place[1]-3.2+7.*s
        if abs(x-rue(d)) > 1.5 and (s == 0 or i in (0,4)):
            arbre(x,d,0.,wood.uniform(2.8,3.4),1.,lime,30,14,.74)
feuiller()
yards = []
for d,e in zip(rangs,(*rangs[1:],-77.6)):     # gardens and lanes between the rows
    garden = d-e > 8.
    for x0,x1,s in ((rue(d)+3.,25.,-8.8/(40.-rue(d)-1.8)),(-25.,rue(d)-3.,3./(40.2+rue(d)))):
        x = x0+wood.uniform(0.,2.)
        while x < x1:
            y = d+s*(x-rue(d))-(2.5+wood.uniform(-.9,.7) if garden else 1.)
            w = 2. if garden else 1.2
            if plots.fits(x,y,w,.8*w,s) and vides.fits(x,y,w,.8*w,s):
                yards.append((x,y,wood.uniform(4.2,5.4) if garden else wood.uniform(2.2,3.)))
                plots.reserve(x,y,w,.8*w,s,fixed=True)
            x += wood.uniform(1.6,3.) if garden else wood.uniform(4.,9.)
for x,y,h in yards:
    arbre(x,y,0.,h,.92,wood.choice((lime,plane,lime,copper)),32,17,.66)
feuiller()
p.draw('Bacs des terrasses',0,0,0)


group('19  •  Lillois, taxis et lanternes')
r = Random(404)
coats = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','2f3a4a']
walks = []
while len(walks) < 124:
    x, d = r.uniform(-18.,9.), r.uniform(-30.,-1.6)
    if hypot(x-deesse[0],d-deesse[1]) > 2.9 and x > -19.+.12*(d+30.) and plots.fits(x,d,.5,.5,0.):
        walks.append((x,d,.015,r.choice((1,2,2,3))))
walks = walks+[(x+r.uniform(-.5,.5),d+r.uniform(-.4,.4),.01,2) for x,d in cafes[::2]]
for _ in range(60):
    x, d = r.uniform(4.,14.), r.uniform(-15.,.5)
    if plots.fits(x,d,.6,.6,.5):
        walks.append((x,d,.01,r.choice((1,2,2,3))))
walks += [(rue(d)+r.uniform(-.8,.8),d,.01,r.choice((1,2,2,3))) for d in (r.uniform(-68.,-31.) for _ in range(30))]
for _ in range(40):
    x, d = place[0]+r.uniform(-7.4,5.), place[1]+r.uniform(-4.,5.6)
    if plots.fits(x,d,.6,.6):
        walks.append((x,d,.01,r.choice((1,2,2,3))))
for _ in range(34):
    x, d = r.uniform(-2.8,12.4), r.uniform(9.,19.6)
    walks.append((x,d,town.ground(x,d)+.01,r.choice((1,2,2))))
for i in range(32):
    a=2*pi*i/32
    walks.append((.236+3.182*cos(a),-9.763+3.182*sin(a),.019,1+i%2))
for i in range(12):
    walks.append((-9.614+.635*i,-16.855-.124*i,.012,1+i%2))
strollers('Lillois',9,walks,coats,.37)
for i,(x,d,turn,tone) in enumerate(((13.4,3.9,.53,'e9e4da'),(15.7,5.6,.53,'39506a'),(18.4,6.4,.53+pi,'b3392c'),(21.6,9.2,.53,'d9d5cc'),
                                    (24.6,10.,.53+pi,'4a5a50'),(4.2,15.4,.1,'2f3a4a'),(9.,16.4,.25,'c9c4ba'))):
    saloon(f'Voiture {i}',x,d,town.ground(x,d)+.01,1.25,turn,tone)


def lanterne(p, x, y, z, h=1.3, heads=1):
    """A cast-iron post with square lanterns."""
    lathe(p,x,y,[(z,.085),(z+.08,.08),(z+.14,.036),(z+h-.1,.022)],'Fonte',6)
    for k in range(heads):
        u = (k-(heads-1)/2)*.36
        if heads > 1:
            p.block(x+u/2,y,z+h-.1,abs(u)+.03,.03,.03,'Fonte')
        lathe(p,x+u,y,[(z+h-.1,.045),(z+h+.06,.085)],'Globe',4,pi/4)
        lathe(p,x+u,y,[(z+h+.06,.105),(z+h+.14,.02)],'Fonte',4,pi/4)


p = city_parts()
posts = [(x,d,1.3,3,1.) for x,d in ((-3.6,-11.6),(-12.6,-6.6),(-10.6,-17.),(-3.6,-18.6),(-15.,-22.),(3.4,-16.4),(-8.,-25.4),(-1.,-25.6))]
posts += [(x,d,1.1,1,.8) for x,d in ((-15.8,-2.8),(-12.4,-2.6),(-18.,-11.8),(-19.6,-21.),(7.8,-12.),(10.8,-7.2),(12.6,-3.),(14.6,-13.2))]
posts += [(rue(d)+s*1.1,d,1.2,1,1.1) for d,s in ((-33.,1),(-37.4,-1),(-42.,1),(-46.6,-1),(-51.,1),(-55.6,1),(-60.2,-1),(-65.,1))]
posts += [(place[0]+u,place[1]+v,1.4,1,1.3) for u,v in ((-4.4,-.6),(-1.4,1.4),(-4.,3.6))]
for i,(x,d,h,heads,power) in enumerate(posts):
    lanterne(p,x,d,0.,h,heads)
    lamp('Grand’Place • lanterne',xyz(x,d,h+.02),(110. if heads > 1 else 60.)*power,.1,'ffc47c')
for x,d in ((-1.8,10.8),(1.4,12.6),(4.4,10.4),(8.6,11.6),(11.4,8.),(1.8,17.),(8.4,17.4),(-1.6,16.6)):
    z = town.ground(x,d)
    lanterne(p,x,d,z,1.2,1)
    if x > 0:
        lamp('Théâtre • lanterne',xyz(x,d,z+1.22),40.,.1,'ffc47c')
for x,d in ((-16.6,-1.6),(-13.2,-1.6),(-10.4,-1.8),(-17.6,-7.),(-18.2,-11.),(-19.2,-18.),(-19.4,-22.),(9.2,-6.),(11.,-4.4),(12.4,-12.4),(14.6,-11.6)):
    lamp('Terrasse • lampions',xyz(x,d,.8),20.,.3,'ffb766')
for x,y,h in yards[::11]:
    lamp('Cour • lumière',xyz(x+.8,y-.3,1.2),18.,.2,'ffbe78')
for x,d in ((13.,1.6),(17.4,4.6),(22.4,7.6),(27.,10.4)):
    z = town.ground(x,d)
    lanterne(p,x,d,z,1.4,2)
    lamp('Rue Faidherbe • lanterne',xyz(x,d,z+1.4),50.,.1,'ffc47c')
p.draw('Lanternes',0,0,0)

france = '2d4a8c','f3efe6','c23a35'
mast = city_parts()
x, d, z = 4.9, 20.4, town.ground(4.9,20.6)
for s in (-1,1):
    mast.tube((x+s*3.06,d,z+3.8),(x+s*3.06,d,z+6.1),.025,'Menuiserie',.015,n=5)
    tricolour('Opéra • drapeau',x+s*3.06,d,z+6.1,.95,france,-.15,vertical=True)
mast.draw('Mâts',0,0,0)

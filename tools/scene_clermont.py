"""Clermont-Ferrand. The black cathedral on its hill, the old quarter of the Port around the Romanesque basilica, and the chain of
sleeping volcanoes behind them.

The camera looks west (260 degrees) from above the gardens east of the town, so the evening sun stands on the right and both churches
turn their choirs towards us. From left to right as on the map: Laschamps (250 degrees), Place de Jaude (249), the cathedral (255),
the Puy de Dôme (265) with Notre-Dame-du-Port (265) far in front of it, the Petit Puy de Dôme (269), Pariou (280), Saint-Eutrope (283).

Drawn together to fit the frame: Pariou stands closer to its big neighbour and the Sancy, in truth 40 degrees to the left, has moved in at
the edge. Place de Jaude lies on the ring road behind the hill, a little left of its true bearing, so that the horseman stands free of the
cathedral. The fountain, the market and the garden terraces come from other corners of the town. Houses, gardens and villages are types,
not portraits. One unit is about 10 m on the cathedral and 5 m in the streets before it.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import Batch, TreeSpan, aim_camera, color, focus, foliage, key, moments

pente = radians(13.5)
aim_camera(xyz(0.,-focus*cos(pente),4.95+focus*sin(pente)),13.5,480.)
sc['orbit_target'] = tuple(xyz(-1.,0.,4.2))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import frieze, lathe, polygon, rings, saloon, strollers

plots, sort, lens = Plots(), Random(1248), bd.Lens()      # the year in which the choir was begun
BUTTE = -3.4,4.2                                          # middle of the cathedral hill
VILLE = .509                                              # where the town meets the slopes, from the top of the frame


def P(r, a):
    """The town runs in rings round its hill: r metres from the middle, a radians to the right of the line towards us."""
    return BUTTE[0]+r*sin(a), BUTTE[1]-r*cos(a)


def polaire(x, d):
    return hypot(x-BUTTE[0],d-BUTTE[1]), atan2(x-BUTTE[0],BUTTE[1]-d)


# --- Materials ---------------------------------------------------------------------------
for name,tone,shade,course in (
        ('Volvic','53565f','343741',.16), ('Volvic clair','757982','50545e',.16), ('Volvic sombre','41444d','292c34',.16), ('Lave des murs','6d6e76','474850',.21),
        ('Arkose','ead09a','c59f62',.17), ('Arkose claire','f3e2b8','d9bd84',.17), ('Arkose rose','dcb088','b98560',.17), ('Lauze','a59a8d','7c7268',.12)):
    city_bond(surface(name,tone,.84,texture=(shade,(1.7,1.9,2.3),.014)),True,course=course)
for name,tone,shade in (
        ('Crépi crème','f2dfb9','d7b98a'), ('Crépi blanc','f4ecdb','d6c8ae'), ('Crépi sable','e6c595','c19a66'), ('Crépi rose','e2ab8c','bf8163'),
        ('Crépi ocre','dfae66','b58244'), ('Crépi gris','cbc4b8','a29a8e'), ('Crépi brique','cf8663','a65f43'),
        ('Pavés','a79c90','857a70'), ('Trottoir','b9ab98','978a78'), ('Dalles','cdbfa8','a99a83'), ('Granit','ddd2c0','bfb29e'), ('Enrobé','6d6b6e','56545a'), ('Gravillon','dcc7a2','bba27b'),
        ('Pelouse','86a350','5f7f3a'), ('Terre','8a6a4c','644a35'), ('Basalte','3d3c42','29282d'), ('Scorie','a4513a','7b3a2a'), ('Pierre blanche','f4ead2','dccba8'), ('Buis','4a7038','32522b'), ('Cour','a59a78','7f7a58')):
    surface(name,tone,.82,texture=(shade,(2.3,2.5,2.9),.012))
for i,(tone,shade) in enumerate((('b8674a','7e4131'), ('a4573f','6f392c'), ('c27a55','8a4d38'), ('8f5140','5f3329'), ('ad6f52','774838'), ('7d4a3c','533029'))):
    city_pantiles(f'Tuile {i}',tone,shade,rib=.115,course=.08)
for name,tone,rough,metal in (('Fer','2c2f35',.45,.4), ('Fonte','3a4247',.45,.3), ('Zinc','98a4ae',.42,.4), ('Bronze','4f6f60',.5,.3), ('Or','e6b553',.3,.65),
                              ('Toile','f7eeda',.75,0.), ('Bois','8a5f40',.7,0.), ('Bois sombre','5d4130',.7,0.), ('Jaune','f2bd2c',.35,.05), ('Ombre','26242a',.9,0.)):
    surface(name,tone,rough,metal)
surface('Cuivre','97a496',.6,.05,texture=('73857b',(1.6,1.6,2.4),.01))
surface('Cuivre clair','adb8a9',.6,.05)
shader = surface('Vitrail','3f4d66',.62,.0,glow=.3).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffb25e')
for frame,phase in moments:                               # church windows, dark by day
    key(shader.inputs['Emission Strength'],'default_value',dict(night=.85,dusk=.5,evening=.03,dawn=.05).get(phase,0.),frame)
tuiles = tuple(f'Tuile {i}' for i in range(6))


# --- Geometry ----------------------------------------------------------------------------
class Repere(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*k, sin(turn)*k, k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Repere) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def plat(f, u, y, z, w, h, m):
    """A flat upright panel from the height z, on the plane y of a wall that looks to -v."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def nappe(p, rs, angles, z, m):
    """Ground in rings and sectors. z(r) is its height, m(r, a) names the material of a cell, None leaves it open."""
    for r0,r1 in zip(rs,rs[1:]):
        for a0,a1 in zip(angles,angles[1:]):
            k = m((r0+r1)/2,(a0+a1)/2)
            if k:
                p.face([(*P(r1,a0),z(r1)),(*P(r1,a1),z(r1)),(*P(r0,a1),z(r0)),(*P(r0,a0),z(r0))],k)


# --- Volcanoes ---------------------------------------------------------------------------
group('08  •  Chaîne des Puys')
bd.air(day='aecbe6',evening='b4a6bd')
# Height above the plain at a share of the radius: a lava dome, a cone, a cone with a crater.
FORMES = dict(dome=((0,1.),(.14,.985),(.28,.92),(.41,.78),(.55,.55),(.7,.31),(.85,.13),(1.,.04),(1.25,0)),
              cone=((0,1.),(.09,.98),(.22,.86),(.4,.61),(.6,.34),(.8,.13),(1.,.03),(1.25,0)),
              cratere=((0,.66),(.1,.69),(.2,.86),(.27,.98),(.32,1.),(.4,.87),(.55,.58),(.75,.25),(.9,.09),(1.05,.02),(1.25,0)))
PENCHE, DEVANT, DERRIERE = .15, 5., 3.4                   # slope of the plain in the frame, and how far it reaches from the line of summits


class Chaine:
    """A row of cones in the painted sky. sur(u, w) finds a point of the surface, w is positive towards us."""
    def __init__(self, name, cones, d, foot, *, haze, sky=.08, seed=1, base=.25, bois=('2f4d2c','4b6e3c'), pre=('86a94f','a3b75f'), roche='9a8f86',
                 lisiere=.5, brume=.14, pas=.085):
        self.d, self.foot = d, foot
        nu, nw = round(62/pas), round((DEVANT+DERRIERE)/.1)
        us, ws = np.linspace(-31,31,nu+1), np.linspace(-DERRIERE,DEVANT,nw+1)
        self.us, self.ws = us, ws
        U, W = np.meshgrid(us,ws,indexing='ij')
        plain = base*(.62+.5*bd._fractal(U*.33,W*.3,seed,3))
        total, part, scorie = np.zeros_like(U), np.zeros_like(U), np.zeros_like(U)
        for u,w,r,h,forme,*rest in cones:
            wobble = 1+.07*bd._noise(np.arctan2(W-w,U-u)*1.9+seed,U*0+h,seed+3)
            t = np.hypot(U-u,(W-w)*1.05)/r/wobble
            q = h*np.interp(t,*zip(*FORMES[forme]))
            part = np.where(q > total,np.interp(t,*zip(*FORMES[forme])),part)
            if rest:                                      # red scoria round the crater
                scorie = np.maximum(scorie,np.clip(1.5-3.4*t,0,1))
            total = (total**5+q**5)**.2
        relief = plain+total
        gu, gw = np.gradient(relief,us,ws)
        ravin, _, _ = bd._gullies(U*1.5,W*1.5,-1.4*gu,-1.4*gw,seed+9)
        raide = np.clip(np.hypot(gu,gw)-.25,0,1)
        relief = relief+.07*raide*np.clip(part*4-.4,0,1)*(ravin-.5)
        self.surface = relief.copy()
        patches = bd._fractal(U*.9,W*1.3,seed+23,4)
        share = np.clip((lisiere+.42*patches-part)/.1+.5,0,1)
        cimes = np.clip(.5+.9*bd._noise(U*8.3,W*9.1,seed+31)+.6*bd._noise(U*16.1,W*18.,seed+33),0,1.6)
        relief = relief+.045*share*cimes
        gu, gw = np.gradient(relief,us,ws)
        norm = np.sqrt(gu*gu+gw*gw+1)
        suns, sun = bd._suns(), []
        for phase in ('evening','dawn','day'):
            x, w, z = suns[phase]
            sun.append(np.clip((-gu*x-gw*w+z)/norm,0,1)*bd._shadow(relief,us[1]-us[0],ws[1]-ws[0],suns[phase]))
        hollow = bd._blur(relief,4)-relief
        openness = np.clip(1-hollow/.1*.3,.6,1.25)*(.74+.26/norm)*(1-.16*share*(1.2-cimes))
        def tones(pair, spots):
            return np.array(color(pair[0])[:3])*(1-spots[...,None])+np.array(color(pair[1])[:3])*spots[...,None]
        spots = np.clip(.5+1.2*bd._noise(U*.7,W*1.1,seed+43),0,1)
        tint = tones(pre,spots)*(1-share[...,None])+tones(bois,spots)*share[...,None]
        rocky = (np.clip((raide-.62)*2.2,0,1)*np.clip(.4+1.9*bd._fractal(U*2.3,W*2.9,seed+47,3),0,1)*.75)[...,None]
        tint = tint*(1-rocky)+np.array(color(roche)[:3])*rocky
        scorie = (scorie*np.clip(.65+.9*patches,0,1))[...,None]
        tint = tint*(1-scorie)+np.array(color('a8624a')[:3])*scorie
        points = np.empty((nu+1,nw+2,3))
        for j,w in enumerate(ws):
            points[:,j] = self._place(us,w,relief[:,j])
        points[:,-1] = points[:,-2]                       # the foot goes on below the picture, for the last tab
        points[:,-1,2] -= 2.6/lens.scale(d)
        mist = np.clip(haze+brume*(1-np.clip(relief/(.5*max(c[3] for c in cones)),0,1))**1.5*(1-haze),0,.97)
        def wide(v):
            return np.concatenate((v,v[:,-1:]),1)
        world = np.stack((C*points[...,0]+S*points[...,1],-S*points[...,0]+C*points[...,1],points[...,2]),-1)
        n = nw+2
        i, j = np.meshgrid(np.arange(nu),np.arange(nw+1),indexing='ij')
        k = (i*n+j).ravel()
        tone = '%02x%02x%02x'%tuple(round(255*float(v)**(1/2.2)) for v in tint.reshape(-1,3).mean(0))
        ob = mesh('Valley • '+name,world.reshape(-1,3).tolist(),np.stack((k,k+1,k+n+1,k+n),1).tolist(),bd._painted(name,haze,sky,(9.,.15),tone),True)
        def attribute(label, kind, slot, data):
            ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
        rgba = np.ones((nu+1,n,4))
        rgba[...,:3] = np.stack([wide(v) for v in sun],-1)
        attribute('Sunlight','FLOAT_COLOR','color',rgba)
        rgba = rgba.copy()
        rgba[...,:3] = np.concatenate((tint,tint[:,-1:]),1)
        attribute('Tint','FLOAT_COLOR','color',rgba)
        attribute('Openness','FLOAT','value',wide(openness))
        attribute('Mist','FLOAT','value',wide(mist))
        ob.visible_shadow = ob.visible_diffuse = False

    def _place(self, u, w, h, lift=0.):
        """From the frame (u, distance before the summits, height) to camera-local metres, lift towards the eye."""
        a = self.d-w/lens.scale(self.d)*.9-lens.d
        v = (.5-self.foot)*lens.rise+PENCHE*(DEVANT-w)+h
        b = a*(v*lens.c-focus*lens.s)/(focus*lens.c+v*lens.s)
        x, d, z = lens.x+u*(a*lens.c-b*lens.s)/focus, u*0+a+lens.d, lens.z+b
        return np.stack((x+(lens.x-x)*lift,d+(lens.d-d)*lift,z+(lens.z-z)*lift),-1)

    def sur(self, u, w, lift=.0015):
        i, j = np.interp(u,self.us,np.arange(len(self.us))), np.interp(w,self.ws,np.arange(len(self.ws)))
        i0, j0 = min(int(i),len(self.us)-2), min(int(j),len(self.ws)-2)
        e, f, s = i-i0, j-j0, self.surface
        h = (s[i0,j0]*(1-e)+s[i0+1,j0]*e)*(1-f)+(s[i0,j0+1]*(1-e)+s[i0+1,j0+1]*e)*f
        return tuple(float(v) for v in self._place(np.float64(u),w,h,lift))


DOME = 3.9,.2,7.2,3.7                                     # u, w, radius and height of the Puy de Dôme
bd.mountains('Sancy',[(-31,.4),(-26,1.),(-23.4,1.7),(-22.,1.5),(-20.2,2.5),(-18.9,2.),(-17.4,2.9),(-16.1,2.2),(-14.6,1.9),(-12.6,1.1),(-9.,.55),(-4.,.3),(31,.2)],
             d=222.,foot=.438,haze=.42,sky=.12,snow=.75,seed=6,rugged=.95,cover=('6f7f78','7f8a80'))
Chaine('Puys lointains',[(-13.2,0.,4.2,1.25,'cone'),(-6.2,-.4,3.6,1.1,'cone'),(-1.6,0.,3.2,.95,'cratere'),(9.7,.2,4.4,1.45,'cone'),(16.8,-.2,4.6,1.55,'cratere'),
                         (22.6,0.,4.2,1.2,'cone'),(28.,0.,4.,1.3,'cone'),(-20.6,0.,4.,1.05,'cone'),(-27.,.2,4.,1.2,'cone')],206.,.4485,haze=.5,sky=.12,seed=21,pas=.12)
chaine = Chaine('Chaîne des Puys',[(*DOME,'dome'),(9.1,.5,4.4,2.05,'dome'),(-8.6,.1,5.1,2.05,'cone'),(-3.7,1.1,3.1,1.05,'cratere'),(13.7,.4,4.5,1.75,'cratere'),
                                   (19.3,.3,4.6,1.5,'cone'),(-15.4,.3,4.5,1.8,'cone'),(-21.4,.2,4.6,1.7,'cratere',1),(25.4,.4,4.6,1.55,'cratere'),(-28.,.2,4.6,1.4,'cone')],
                176.,.4625,haze=.22,sky=.07,seed=12)
bd.hills('Faille de la Limagne',[(-31,1.6),(-25,1.4),(-20,1.1),(-15.5,.82),(-13.2,.4),(-11.4,.92),(-7.,.8),(-3.,.68),(1.,.84),(5.,.95),(9.,.78),(12.4,1.05),(15.4,.62),(18.,1.15),
                                 (23,1.5),(31,1.75)],d=146.,foot=.4685,haze=.17,seed=5,canopy=.1,woods=('35532f','587a3e'),rugged=.32)


def ruban(b, points, e, m):
    """A narrow road or railway that lies on a slope and faces the viewer."""
    for (x,d,z),(x1,d1,z1) in zip(points,points[1:]):
        b.face([(x,d,z-e),(x1,d1,z1-e),(x1,d1,z1+e),(x,d,z+e)][::1 if x1 > x else -1],m)


def sommet():
    """The Puy de Dôme: rack railway, mast, observatory and the ruined temple."""
    u0, w0, r, h = DOME
    t, g = (v[::-1] for v in zip(*FORMES['dome']))
    k = 1/lens.scale(chaine.d)
    b, lignes, train = city_parts(), [], None
    for i in range(261):                                  # one and a half turns to the top
        s_ = i/260
        a, q = .95-s_*3.3*pi, .1+.86*s_
        rho = r*float(np.interp(q,g,t))
        if cos(a) < -.12:
            lignes.append([])
            continue
        if not lignes:
            lignes.append([])
        lignes[-1].append(chaine.sur(u0+rho*sin(a),w0+rho*cos(a)/1.05,.003))
    for ligne in lignes:
        if len(ligne) > 1:
            ruban(b,ligne,.026*k,'Voie')
    long = max(lignes,key=len)
    x, d, z = long[len(long)*3//5]
    b.block(x,d-.4,z+.05*k,.42*k,.1*k,.085*k,'Pierre blanche')
    b.block(x,d-.45,z+.03*k,.42*k,.1*k,.03*k,'c4392f')
    bd.veil(b,.16)
    b.draw('Valley • Panoramique',0,0,0).visible_shadow = False
    b = city_parts()
    x, d, z = chaine.sur(u0+.22,w0,0.)
    b.block(x,d,z+.04*k,1.*k,.5*k,.16*k,'Pierre blanche')
    b.block(x-.2*k,d,z+.13*k,.42*k,.4*k,.12*k,'Pierre blanche')
    for i in range(6):                                    # the mast in red and white
        b.tube((x+.12*k,d,z+(.12+.11*i)*k),(x+.12*k,d,z+(.23+.11*i)*k),(.036-.004*i)*k,'c4392f' if i%2 else 'Pierre blanche',n=5)
    x, d, z = chaine.sur(u0-.95,w0+.1,0.)
    for i,(w,l) in enumerate(((.62,.13),(.46,.1),(.2,.12))):
        b.block(x+(.0,-.05,.1)[i]*k,d,z+(.02+.1*i)*k,w*k,.4*k,l*k,'Volvic clair')
    bd.veil(b,.14)
    b.draw('Valley • Temple et antenne',0,0,0).visible_shadow = False


surface('Voie','ecdfc4',.9)
sommet()


def parapente(u, top, ton, k=1., d=150.):
    """A paraglider under its curved wing."""
    e = k/lens.scale(d)
    x, z = lens.at(u,top,d)
    b = city_parts()
    arc_ = [(.24*sin(t),.1*cos(t)) for t in (-1.25,-.8,-.4,0.,.4,.8,1.25)]
    for (a,h),(c,h1) in zip(arc_,arc_[1:]):
        b.face([(x+a*e,d,z+h*e),(x+c*e,d,z+h1*e),(x+.98*c*e,d,z+(h1+.052)*e),(x+.98*a*e,d,z+(h+.052)*e)],ton)
    for a in (-.2,-.07,.07,.2):
        b.tube((x+a*e,d,z+.07*e),(x,d,z-.2*e),.0035*e,'Ombre',n=3)
    b.block(x,d,z-.235*e,.034*e,.034*e,.085*e,'Ombre')
    b.draw('Valley • Parapentes',0,0,0).visible_shadow = False


for u,top,ton,k in ((1.05,.3775,'e2483a',1.15),(-.75,.3905,'f0b52e',.9),(6.9,.3865,'3f7fbf',.85),(9.9,.392,'f4f0e6',.75),(-7.1,.386,'d9572f',.7)):
    parapente(u,top,ton,k)


# --- Slopes with vines -------------------------------------------------------------------
group('09  •  Coteaux')
coteaux = bd.hills('Coteaux',[(-31,3.3),(-25,3.),(-19,2.5),(-15,2.2),(-11.4,2.4),(-7.5,2.15),(-3,2.05),(0,2.15),(4,2.4),(7.4,2.15),(11,2.5),(15,2.65),(19,3.05),(23,3.35),(31,3.6)],
                   d=124.,foot=.5105,haze=.1,seed=9,canopy=0.,woods=('8a9d53','a2a962'),mist=.05,rugged=.12)
VERTS, vigneron = ('5f8a35','729c42','548030','84a24a','6b9340'), Random(1532)


def pli(r, u, t, k=0.):
    """A point on the front of a range, moved a little towards the eye. t runs from the crest to the foot."""
    i, j = (u-r.us[0])/(r.us[1]-r.us[0]), min(max(t,0.),1.)*r.rows
    i0, j0 = min(max(int(i),0),len(r.us)-2), min(int(j),r.rows-1)
    e, f = i-i0, j-j0
    q = (r.points[i0,j0]*(1-e)+r.points[i0+1,j0]*e)*(1-f)+(r.points[i0,j0+1]*(1-e)+r.points[i0+1,j0+1]*e)*f
    return tuple(float(a+(b-a)*k) for a,b in zip(q,(lens.x,lens.d,lens.z)))


def vigne(b, r, u0, u1, t0, t1, tone, sol_, biais):
    """One plot of vines behind its wall of dark stones, the rows run down the slope."""
    n, m = max(2,round((t1-t0)*8)), max(3,round((u1-u0)/.14))

    def at(e, f, k):
        t = t0+(t1-t0)*f
        return pli(r,u0+(u1-u0)*e+biais*(t-t0),t,k)
    for i in range(n):
        a, c = i/n, (i+1)/n
        b.face([at(0,c,.0012),at(1,c,.0012),at(1,a,.0012),at(0,a,.0012)],sol_)
        for j in range(m):
            e0, e1 = (j+.16)/m, (j+.76)/m
            b.face([at(e0,c,.0024),at(e1,c,.0024),at(e1,a,.0024),at(e0,a,.0024)],tone)
    for j in range(6):
        x, d, z = at(j/6,1.,.003)
        x1, d1, z1 = at((j+1)/6,1.,.003)
        b.face([(x,d,z-.02),(x1,d1,z1-.02),(x1,d1,z1+.1),(x,d,z+.1)],'Lave des murs')


def verger(b, r, u, t, n, large=.9):
    """Cherry trees in flower."""
    k = 1/lens.scale(r.points[0,0,1])
    for _ in range(n):
        x, d, z = pli(r,u+vigneron.gauss(0,large),min(.99,max(.05,t+vigneron.gauss(0,.07))),.004)
        e = vigneron.uniform(.055,.095)*k
        lathe(b,x,d,[(z-.2*e,.5*e),(z+.5*e,e),(z+1.2*e,.8*e),(z+1.7*e,.15*e)],vigneron.choice(('fbf1ee','f4dfe0','f7e9e2','7f9f50')),6,vigneron.random())


def village(b, r, u, t, n, large=.7):
    """Pale and dark houses under red roofs, close together."""
    k = 1/lens.scale(r.points[0,0,1])
    for _ in range(n):
        x, d, z = pli(r,u+vigneron.gauss(0,large),min(.99,t+vigneron.gauss(0,.045)),.004)
        w, l, h = vigneron.uniform(.15,.27)*k, .15*k, vigneron.uniform(.1,.17)*k
        q = Repere(b,x,d,z-.05*k,vigneron.uniform(-.5,.5))
        q.block(0,0,h/2,w,l,h,vigneron.choice(('Crépi crème','Crépi blanc','Crépi sable','Volvic clair','Crépi rose')))
        for s_ in (-1,1):
            q.face([(-s_*w*.55,-s_*l*.58,h),(s_*w*.55,-s_*l*.58,h),(s_*w*.55,0,h+.07*k),(-s_*w*.55,0,h+.07*k)],vigneron.choice(tuiles[:3]))
        if vigneron.random() < .5:
            plat(q,0,-l/2-.02,.3*h,.3*w,.4*h,'honey')


p = city_parts()
for t0,t1 in ((.16,.31),(.33,.49),(.51,.68),(.7,.9)):
    u = -30.4+vigneron.uniform(0.,.8)
    while u < 28.6:
        w = vigneron.uniform(.9,2.1)
        if vigneron.random() < .8:
            vigne(p,coteaux,u,u+w,t0+vigneron.uniform(-.015,.015),t1+vigneron.uniform(-.015,.01),vigneron.choice(VERTS),vigneron.choice(('cdb98a','bfa67a','a88e68')),vigneron.uniform(-1.2,1.2))
        else:
            verger(p,coteaux,u+w/2,(t0+t1)/2,12,.4)
        u += w+.08
for u,t,n in ((-19.,.5,16),(-9.6,.32,18),(-.6,.36,16),(6.2,.3,18),(8.6,.55,14),(12.6,.4,20),(20.,.3,18)):
    verger(p,coteaux,u,t,n,.8)
HAMEAUX = (-13.6,.52,46,.95),(-6.4,.62,34,.8),(1.7,.5,30,.7),(9.4,.42,34,.8),(16.6,.56,34,.9),(-20.6,.36,26,.8),(22.6,.5,26,.8),(-27.4,.5,22,.8)
for h in HAMEAUX:
    village(p,coteaux,*h)
bd.veil(p,.1)
p.draw('Valley • Vignes et villages',0,0,0).visible_shadow = False
for (u,t,*_),h,head,mur in zip(HAMEAUX,(1.05,.8,.85,.95,.9,.75,.8,.8),('merlons','needle','pyramid','needle','pyramid','needle','pyramid','needle'),('Volvic clair','Crépi crème')*4):
    x, d, z = pli(coteaux,u,t,.006)
    k = 1/lens.scale(d)
    b = bd.tower(1.*h*k,.3*h*k,wall=mur,trim=mur,head='merlons',clock=False,storeys=2) if head == 'merlons' else bd.church(h*k,1,wall=mur,roof='Tuile 1',cap='Tuile 3',head=head,nave=.8,clock=False,storeys=2)
    bd.put(b,'Clochers',x,d,z-.05*k,.6,haze=.1,flood=.25,paint=True)


# --- The far town ------------------------------------------------------------------------
group('10  •  Ville')


def dehors(x, d):
    """Outside the rings of the old town."""
    return d > 17. and polaire(x,d)[0] > 21.5


ville = bd.City('Clermont',63,near=24.,far=100.,top=VILLE,level=-2.93,turn=.36,shrink=.42,cell=(9.4,8.),storey=.62,pitch=.45,haze=(.05,.34),paint=62.,start=15.)


def cheval(q, robe='Bronze'):
    """Vercingetorix on his galloping horse, a fallen soldier under it. The nose points to +u."""
    def corps(rows, n=8):
        rings(q,[[(u,r*cos(i*tau/n),z+h*sin(i*tau/n)) for i in range(n)] for u,z,r,h in rows],robe)
    corps([(-.62,1.02,.05,.06),(-.52,1.05,.2,.24),(-.2,1.06,.21,.25),(.15,1.12,.19,.24),(.42,1.24,.2,.27),(.6,1.34,.08,.12)])
    for a,b,r,e in (((.42,0,1.3),(.78,0,1.78),.17,.11),((.74,0,1.8),(1.06,0,1.58),.11,.06),((-.58,0,1.12),(-1.02,0,1.02),.05,.1),((-1.,0,1.03),(-1.2,0,.74),.1,.02)):
        q.tube(a,b,r,robe,e,6)
    for v,points in ((-.12,((.42,1.12),(.78,1.02),(.96,.72))),(.12,((.4,1.12),(.86,1.2),(1.02,.9))),(-.13,((-.42,.98),(-.62,.6),(-.98,.4))),(.13,((-.4,.98),(-.42,.56),(-.76,.3)))):
        for (a,b),(c,e),r in zip(points,points[1:],(.09,.055)):
            q.tube((a,v,b),(c,v,e),r,robe,.62*r,5)
    lathe(q,-.02,0,[(1.24,.15),(1.5,.13),(1.72,.17),(1.8,.06),(1.86,.08),(1.98,.09),(2.06,.03)],robe,8)
    for v in (-.2,.2):
        q.tube((-.02,.6*v,1.3),(.2,1.1*v,.92),.07,robe,.05,5)
        q.face([(-.03,.35*v,1.98),(.06,.35*v,1.98),(-.04,.8*v,2.26)],robe)
        q.face([(-.04,.8*v,2.26),(.06,.35*v,1.98),(-.03,.35*v,1.98)],robe)
    q.tube((0,-.15,1.7),(.32,-.28,2.),.055,robe,.045,5)
    q.tube((.3,-.27,1.98),(.86,-.36,2.5),.03,robe,.012,4)
    q.tube((0,.15,1.7),(.3,.2,1.5),.055,robe,.04,5)
    for t in (0.,.5):
        q.face([(-.1,-.14,1.72),(-.1,.14,1.72),(-.8-.1*t,.2,1.42-.1*t),(-.8-.1*t,-.2,1.42-.1*t)][::1 if t else -1],robe)
    corps([(-1.12,.1,.1,.06),(-.84,.14,.3,.15),(0,.16,.36,.17),(.56,.14,.28,.12),(.76,.1,.06,.05)],8)
    corps([(-.55,.3,.06,.05),(-.2,.38,.15,.11),(.2,.36,.15,.1),(.55,.28,.05,.05)],6)
    q.tube((.0,0,.3),(.02,0,.95),.1,robe,.13,5)


def vercingetorix(p, x, d, z, turn, k):
    """Bartholdi's horseman on his stand of short columns."""
    f = Repere(p,x,d,z,turn,k)
    for w,l_,z0,z1 in ((2.3,1.7,-.3,.14),(1.95,1.35,.13,.3)):
        f.block(0,0,(z0+z1)/2,w,l_,z1-z0,'Volvic clair')
    f.block(0,0,.86,.92,.5,1.16,'Pierre blanche')
    for u in (-.6,0.,.6):
        for v in (-.36,.36):
            f.vertical(u,v,.3,1.36,.09,'Pierre blanche',.075,8)
    f.block(0,0,1.44,1.62,1.02,.14,'Pierre blanche')
    f.block(0,0,1.56,1.42,.84,.1,'Volvic clair')
    cheval(Repere(f,0,0,1.6,0))


ville.reserve(-12.7,31.,16.6,10.4,.1)                      # Place de Jaude lies on the ring behind the hill, see below
ville.reserve(-12.1,22.6,15.,6.6,.1)
ville.put(bd.domed(4.3,2.7,wall='Volvic clair',cap='slate',wings=1.25,drum=.17,gold='Fer'),*ville.spot(-10.6,.5125),.12,name='Saint-Pierre-les-Minimes',haze=.1,flood=.3)
ville.put(bd.church(6.6,1,wall='Volvic clair',trim='Volvic',roof='slate',cap='Volvic clair',head='needle',nave=.75,clock=False),*ville.spot(15.6,.527),.5,name='Saint-Eutrope',haze=.08,flood=.3)
ville.put(bd.church(3.6,1,wall='cream',roof='tile',cap='tile',head='pyramid',nave=.9,clock=False),*ville.spot(5.6,.521),-.5,name='Église du faubourg',haze=.13,flood=.2)
for u,top,h,style in ((8.6,.5135,2.,'slab'),(-15.4,.5135,2.1,'slab'),(-17.6,.5125,1.7,'ribbon'),(1.4,.5125,1.5,'slab'),(19.4,.5135,1.9,'slab')):
    ville.put(bd.skyscraper(h,1.7,.8,style=style,pitch=.24,storey=.3,podium=False),*ville.spot(u,top),.36,haze=.26)
ville.fill(lambda x,d: 'old' if d < 44. else ville.rng.choices(('quarter','villas','estate','park'),(5,3,.5,1.7))[0],
           walls=('efdcb9','e0c7a2','f1e8d6','d6b699','8a878d','cdbda6','74737c'),roofs=('9a5640','80463a','a9684d','6e4439','8d5b49','6d4a40'),
           rise=.24,old=('gable','gable','hip'),roof=('gable','hip'),lit=.3,lamps=0,where=dehors,slabs=(4,5,6),apron=.5,leafy=1.25)
ville.stats()


# --- The hill ----------------------------------------------------------------------------
group('11  •  Butte')
PROFIL = (0.,0.),(7.6,0.),(10.7,-1.),(11.9,-1.12),(15.1,-2.1),(16.3,-2.25),(19.4,-2.85),(20.6,-2.9),(60.,-2.9)
RUELLES = -2.35,-1.52,-.86,-.34,.2,.92,1.6,2.4            # lanes down the hill, as bearings
BOULEVARD = 25.6,29.4
JAUDE = -2.3                                              # bearing from which the ring road opens into Place de Jaude
PARVIS = -.8,.52                                          # the open terrace before the choir, held by a wall at 10.5 m


def niveau(r):
    return float(np.interp(r,*zip(*PROFIL)))


def ruelle(a):
    return min(abs(a-b) for b in RUELLES) < .05


rayons = [0.,3.8,7.6,9.,10.7,11.9,13.5,15.1,16.3,17.8,19.4,20.6,23.,24.6,BOULEVARD[0],BOULEVARD[1],30.2]
angles = sorted({round(-pi+tau*i/96,4) for i in range(97)}|{round(b+s,4) for b in RUELLES for s in (-.05,.05)}|set(PARVIS))


def sol(r, a):
    if 7.6 < r < 10.7 and PARVIS[0] < a < PARVIS[1]:
        return None
    if polaire(*P(r,a))[0] < 7.6 or 10.7 < r < 11.9 or 15.1 < r < 16.3 or r < 24.6 and ruelle(a):
        return 'Pavés'
    if r > 24.6 and a < JAUDE:
        return 'Granit'
    if BOULEVARD[0] < r < BOULEVARD[1]:
        return 'Enrobé'
    if r > 16.3 and -.62 < a < .15:
        return 'Dalles'
    if BOULEVARD[1] < r or 24.6 < r < BOULEVARD[0]:
        return 'Trottoir'
    return 'Pelouse' if a < -2.35 or a > 2.4 and r > 12. else 'Cour'


p = city_parts()
nappe(p,rayons,angles,niveau,sol)
nappe(p,[7.6,8.5,9.7,10.6],sorted({PARVIS[0]+(PARVIS[1]-PARVIS[0])*i/24 for i in range(25)}),lambda r: 0.,
      lambda r,a: 'Pelouse' if 8.5 < r < 9.7 and int((a+3.)/.055)%5 else 'Gravillon' if r > 7.6 else 'Pavés')
p.draw('Road bed',0,0,0)
p = city_parts()
vercingetorix(p,-8.9,29.4,-2.9,.12,1.)
p.draw('Vercingétorix',0,0,0)


def mur(p, r, a0, a1, z0, z1, *, e=.34, parapet=0., pas=.05, m='Lave des murs', pilastres=0.):
    """A retaining wall of lava along an arc, from z0 up to the ground at z1, with its coping and a parapet."""
    n = max(1,round((a1-a0)/pas))
    top = z1+parapet
    for i in range(n):
        a, b = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        def au(t, k, z):
            return (*P(k,t),z)
        p.face([au(a,r,z0-.4),au(b,r,z0-.4),au(b,r,top),au(a,r,top)],m)
        if parapet:
            p.face([au(b,r-e,z1-.2),au(a,r-e,z1-.2),au(a,r-e,top),au(b,r-e,top)],m)
        for (k,z),(k1,z_) in (((r+.05,top-.02),(r+.05,top+.08)),((r+.05,top+.08),(r-e-.05,top+.08)),((r-e-.05,top+.08),(r-e-.05,top-.02))):
            p.face([au(a,k,z),au(b,k,z),au(b,k1,z_),au(a,k1,z_)],'Volvic clair')
    for i in range(int((a1-a0)*r/pilastres) if pilastres else 0):
        a = a0+(i+.5)*pilastres/r
        q = Repere(p,*P(r,a),0.,a)
        q.block(0,-.08,(z0+z1)/2-.15,.42,.24,z1-z0+.3,'Volvic')


p = city_parts()
mur(p,10.6,*PARVIS,-1.02,0.,parapet=.22,pilastres=1.9)
p.draw('Terrasse de la cathédrale',0,0,0)


# --- The cathedral -----------------------------------------------------------------------
group('12  •  Notre-Dame-de-l’Assomption')


def ogive(f, u, y, z, w, h, m, n=5):
    """A pointed pane, h to its tip."""
    r = min(.95*w,.5*h)
    k = (r*r+w*w/4)/w
    t = atan2(r,k-w/2)
    side = [(u+w/2-k+k*cos(t*i/n),z+h-r+k*sin(t*i/n)) for i in range(n+1)]
    f.face([(a,y,b) for a,b in [(u-w/2,z),(u+w/2,z)]+side+[(2*u-a,b) for a,b in side[-2::-1]]],m)


def cintre(f, u, y, z, w, h, m, n=7):
    """A pane under a round arch, h to its crown."""
    f.face([(u-w/2,y,z),(u+w/2,y,z)]+[(u+w/2*cos(pi*i/n),y,z+h-w/2+w/2*sin(pi*i/n)) for i in range(n+1)],m)


def voile(f, haut, bas, e, m):
    """A thin upright slab in the plane u = 0 between two lines of (v, z), each running away from us."""
    for (a,b),(c,d_) in zip(zip(haut,bas),zip(haut[1:],bas[1:])):
        f.face([(-e/2,*a),(-e/2,*b),(-e/2,*d_),(-e/2,*c)],m)
        f.face([(e/2,*b),(e/2,*a),(e/2,*c),(e/2,*d_)],m)
        f.face([(-e/2,*a),(-e/2,*c),(e/2,*c),(e/2,*a)],m)
        f.face([(-e/2,*b),(e/2,*b),(e/2,*d_),(-e/2,*d_)],m)


def arc_boutant(f, y0, y1, z0, z1, e=.1, m='Volvic', n=7):
    """From the pier at y0 up to the wall at y1, straight on top and a quarter arch below."""
    ts = [i/n for i in range(n+1)]
    voile(f,[(y0+(y1-y0)*t,z0+(z1-z0)*t) for t in ts],
          [(y0+(y1-y0)*t,z0-.62+(z1-.2-z0+.62)*sqrt(max(0.,1-(1-t)**2))) for t in ts],e,m)


def pinacle(q, u, v, z, w, h, m='Volvic', turn=pi/4):
    lathe(q,u,v,[(z,.707*w),(z+.38*h,.707*w)],m,4,turn)
    lathe(q,u,v,[(z+.38*h,.92*w),(z+.43*h,.92*w),(z+h,.02*w)],'Volvic clair',4,turn)


def baie(f, y, z, w, h, gable=0.):
    """A tall traceried window, with a gable over it."""
    ogive(f,0,y-.008,z-.05,w+.1,h+.11,'Volvic clair')
    ogive(f,0,y-.016,z,w,h,'Vitrail')
    for u in (-.17*w,.19*w):
        plat(f,u,y-.024,z,.026,.68*h,'Volvic')
    plat(f,0,y-.026,z+.68*h,w,.028,'Volvic')
    if gable:
        r = .66*w
        polygon(f,[(-r,z+h-.12),(-r+.05,z+h-.12),(0,z+h+gable-.1),(r-.05,z+h-.12),(r,z+h-.12),(0,z+h+gable)],y-.05,.05,'Volvic clair')


def fleche(q, u, v, L=1.5, bas=5.25, tambour=5.9, pointe=9.12):
    """One of the two towers in the west, with its octagonal spire."""
    q.block(u,v,bas/2,L,L,bas,'Volvic')
    for z in (3.3,bas):
        q.block(u,v,z,L+.12,L+.12,.1,'Volvic clair')
    for k in range(4):
        f = Repere(q,u,v,0,k*pi/2)
        for s in (-1,1):
            for z,h in ((3.45,1.66),(1.7,1.3)):
                ogive(f,s*.3,-L/2-.008,z,.4,h,'Volvic clair')
                ogive(f,s*.3,-L/2-.016,z+.05,.3,h-.1,'Ombre')
            for i in range(5):
                plat(f,s*.3,-L/2-.022,3.6+.24*i,.29,.07,'Volvic')
        x, y = (1 if k in (1,2) else -1)*(L/2-.06), (1 if k > 1 else -1)*(L/2-.06)
        q.block(u+x,v+y,bas/2+.1,.27,.27,bas+.2,'Volvic')
        pinacle(q,u+x,v+y,bas+.2,.2,1.05)
        polygon(f,[(-.27,tambour-.62),(.27,tambour-.62),(0,tambour+.62)],-.66,.24,'Volvic')
        ogive(f,0,-.668,tambour-.52,.2,.62,'Ombre')
    lathe(q,u,v,[(bas,.68),(tambour,.66)],'Volvic',8,pi/8)
    lathe(q,u,v,[(tambour,.71),(tambour+.07,.71)],'Volvic clair',8,pi/8)
    r = lambda z: .02+.6*(pointe-z)/(pointe-tambour)
    lathe(q,u,v,[(tambour+.07,r(tambour)),(pointe,.02)],'Volvic',8,pi/8)
    for i in range(8):
        a = pi/8+i*pi/4
        c, s = cos(a), sin(a)
        q.tube((u+r(tambour)*c,v+r(tambour)*s,tambour+.05),(u+.03*c,v+.03*s,pointe),.026,'Volvic clair',.012,4)
        for j in range(10):
            z = tambour+.3+.27*j
            q.block(u+(r(z)+.03)*c,v+(r(z)+.03)*s,z,.055,.055,.07,'Volvic clair')
    for z in (6.75,7.6,8.4):
        lathe(q,u,v,[(z,r(z)+.025),(z+.05,r(z)+.02)],'Volvic clair',8,pi/8)
    q.tube((u,v,pointe-.1),(u,v,pointe+.3),.022,'Fer',n=4)
    q.block(u,v,pointe+.17,.16,.03,.03,'Fer')


def cathedrale(q):
    """The choir looks at us: chapels and flat stone terraces, flying buttresses, the tall windows and the copper roof."""
    R, A, T0, T1, FIN = 1.12, 2.04, 3.3, 4.75, 7.9        # clerestory, ambulatory, transept from and to, end of the nave
    coins = -90,-54,-18,18,54,90

    def chevet(r, v1, z0, z1, m):
        pts = [(r*sin(radians(a)),-r*cos(radians(a))) for a in coins]+[(r,v1),(-r,v1)]
        rings(q,[[(u,v,z) for u,v in pts] for z in (z0,z1)],m)
    chevet(A+.07,T0,-.6,.2,'Volvic clair')
    chevet(A,T0,.2,1.46,'Volvic')
    chevet(A+.03,T0,1.46,1.54,'Volvic clair')
    q.block(0,T0/2+.05,.4,4.8,T0-.1,2.,'Volvic')
    q.block(0,T0/2+.05,1.44,4.88,T0-.02,.09,'Volvic clair')
    y0 = -A*cos(pi/10)
    for a in (-72,-36,0,36,72):                           # five chapels round the choir
        f = Repere(q,0,0,0,radians(a))
        plan = (-.5,.1),(-.5,-.3),(-.24,-.66),(.24,-.66),(.5,-.3),(.5,.1)
        for z0,z1,o,m in ((-.6,.2,.06,'Volvic clair'),(.2,1.3,0.,'Volvic'),(1.3,1.39,.05,'Volvic clair')):
            rings(f,[[(u*(1+2*o),y0+v*(1+o),z) for u,v in plan] for z in (z0,z1)],m)
        for u,v,t,w in ((0,-.66,0,.28),(-.37,-.48,-.946,.23),(.37,-.48,.946,.23)):
            g = Repere(f,u,y0+v,0,t)
            ogive(g,0,-.008,.34,w+.07,.88,'Volvic clair')
            ogive(g,0,-.016,.39,w,.78,'Vitrail')
            plat(g,.012,-.022,.39,.024,.56,'Volvic')
        for u,v in ((-.5,-.31),(-.245,-.68),(.245,-.68),(.5,-.31)):
            pinacle(f,u,y0+v,.0,.1,1.78)
    piles = [(0.,0.,radians(a)) for a in coins[1:-1]]+[(0.,v,s*pi/2) for v in (.03,1.1,2.2) for s in (-1,1)]+[(0.,v,s*pi/2) for v in (5.7,6.75) for s in (-1,1)]
    for u,v,t in piles:                                   # piers and flying buttresses
        f = Repere(q,u,v,0,t)
        f.block(0,-2.3,.95,.21,.6,3.1,'Volvic')
        frieze(f,0,-2.3,[(2.5,.27,.66),(2.56,.27,.66),(2.76,.02,.62)],'Volvic clair')
        pinacle(f,0,-2.46,2.5,.17,.95)
        arc_boutant(f,-2.1,-R+.04,2.4,3.02)
        pinacle(f,0,-R-.03,2.6,.12,1.25)
    chevet(R,T0,1.3,3.3,'Volvic')
    chevet(R+.05,T0,3.28,3.4,'Volvic clair')
    for a in (-72,-36,0,36,72):
        baie(Repere(q,0,0,0,radians(a)),-R*cos(pi/10),1.66,.42,1.44,.52)
    for s in (-1,1):
        for v in (.55,1.65,2.75,5.2,6.22,7.25):
            baie(Repere(q,0,v,0,s*pi/2),-R,1.66,.56,1.44,.5)
        for v in (.55,1.65,2.75,5.2,6.22,7.25):
            g = Repere(q,0,v,0,s*pi/2)
            ogive(g,0,-2.4-.012,.3,.62,.96,'Volvic clair')
            ogive(g,0,-2.4-.02,.35,.52,.86,'Vitrail')
    # Nave and transept.
    q.block(0,(T1+FIN)/2,1.35,2*R,FIN-T1,3.9,'Volvic')
    q.block(0,(T1+FIN)/2,3.34,2*R+.1,FIN-T1,.12,'Volvic clair')
    q.block(0,(T1+FIN)/2,.45,4.8,FIN-T1,2.1,'Volvic')
    q.block(0,(T1+FIN)/2,1.54,4.88,FIN-T1-.02,.09,'Volvic clair')
    q.block(0,(T0+T1)/2,1.35,4.9,T1-T0,3.9,'Volvic')
    m = (T0+T1)/2
    for s in (-1,1):
        f = Repere(q,0,m,0,s*pi/2)
        polygon(f,[(-.74,3.28),(.74,3.28),(0,4.66)],-2.5,.14,'Volvic')
        lathe(Repere(f,0,-2.46,0),0,0,[(4.62,.05),(4.95,.01)],'Volvic clair',6)
        rose = [(.46*cos(i*pi/10),2.45+.46*sin(i*pi/10)) for i in range(20)]
        f.face([(u*1.14,-2.458,2.45+(z-2.45)*1.14) for u,z in rose],'Volvic clair')
        f.face([(u,-2.466,z) for u,z in rose],'Vitrail')
        for i in range(6):
            a = i*pi/6+.13
            b = Repere(f,0,-2.474,0)
            b.face([(.44*cos(a)-.014*sin(a),0,2.45+.44*sin(a)+.014*cos(a)),(-.44*cos(a)-.014*sin(a),0,2.45-.44*sin(a)+.014*cos(a)),
                    (-.44*cos(a)+.014*sin(a),0,2.45-.44*sin(a)-.014*cos(a)),(.44*cos(a)+.014*sin(a),0,2.45+.44*sin(a)-.014*cos(a))],'Volvic')
        g = Repere(q,s*1.72,0,0,0)
        baie(g,T0,1.72,.52,1.3)
    # Copper roofs with their seams.
    e, z0, z1 = R+.03, 3.41, 4.66
    bord = [(e*sin(radians(a)),-e*cos(radians(a))) for a in coins]
    for (a,b),(c,d_) in zip(bord,bord[1:]):
        q.face([(a,b,z0),(c,d_,z0),(0,0,z1)],'Cuivre')
        for t in (0.,.34,.67):
            u, v = a+(c-a)*t, b+(d_-b)*t
            q.tube((u,v,z0+.01),(0,0,z1),.016,'Cuivre clair',.012,3)
    for s in (-1,1):
        q.face([(s*e,0,z0),(s*e,FIN,z0),(0,FIN,z1),(0,0,z1)][::s],'Cuivre')
        for i in range(24):
            v = .16+.33*i
            if not T0-.1 < v < T1+.1:
                q.tube((s*e,v,z0+.01),(0,v,z1),.016,'Cuivre clair',n=3)
        q.face([(2.5,m+s*.78,z0),(-2.5,m+s*.78,z0),(-2.5,m,z1-.12),(2.5,m,z1-.12)][::s],'Cuivre')
        for i in range(5):
            for t in (-1,1):
                q.tube((t*(1.2+.29*i),m+s*.78,z0+.01),(t*(1.2+.29*i),m,z1-.12),.016,'Cuivre clair',n=3)
    q.block(0,FIN/2,z1+.02,.06,FIN,.09,'Cuivre clair')
    q.block(0,m,z1-.1,4.9,.06,.09,'Cuivre clair')
    q.tube((0,0,z1),(0,0,z1+.55),.022,'Or',n=4)
    q.block(0,0,z1+.4,.2,.03,.03,'Or')
    # The four towers of the transept stayed low, only the Tour de la Bayette in the north-east was finished.
    for u,v,h in ((-2.42,T0+.12,3.75),(-2.42,T1-.1,3.75),(2.42,T1-.1,3.75),(2.45,T0+.08,5.02)):
        L = .86 if h > 4 else .74
        q.block(u,v,h/2-.3,L,L,h+.6,'Volvic')
        for z in (3.3,h):
            q.block(u,v,z,L+.1,L+.1,.09,'Volvic clair')
        for k in range(4):
            f = Repere(q,u,v,0,k*pi/2)
            for z in (1.9,h-1.15):
                ogive(f,0,-L/2-.008,z,.32,.9,'Volvic clair')
                ogive(f,0,-L/2-.016,z+.04,.24,.8,'Ombre')
            if h > 4:
                x, y = (1 if k in (1,2) else -1)*L/2, (1 if k > 1 else -1)*L/2
                pinacle(q,u+x,v+y,h-.1,.13,.62)
                q.tube((u+.52*x,v+.52*y,h),(u+.4*x,v+.4*y,h+.86),.022,'Fer',n=4)
        if h < 4:
            lathe(q,u,v,[(h+.04,.52),(h+.42,.03)],'Cuivre',4,pi/4)
        else:                                             # an open iron cage for the bell
            lathe(q,u,v,[(h+.84,.3),(h+.9,.3),(h+1.2,.05),(h+1.5,.012)],'Fer',8)
            lathe(q,u,v,[(h+.34,.17),(h+.42,.14),(h+.6,.1),(h+.68,.03)],'Bronze',8)
    for u in (-1.44,1.44):
        fleche(q,u,8.4)
    q.block(0,8.4,2.,1.5,1.3,4.,'Volvic')
    polygon(q,[(-.7,4.),(.7,4.),(0,4.95)],7.75,1.,'Volvic')


p = city_parts()
CATHEDRALE = Repere(p,-4.55,1.25,0.,-.2)
cathedrale(CATHEDRALE)
p.draw('Cathédrale',0,0,0)


# --- Notre-Dame-du-Port ------------------------------------------------------------------
group('13  •  Notre-Dame-du-Port')


def losanges(f, u0, u1, y, z, h, n, tons=('Basalte','Scorie')):
    """A band of inlay: dark and red lozenges in pale stone."""
    plat(f,(u0+u1)/2,y,z,u1-u0,h,'Pierre blanche')
    a = (u1-u0)/n
    for i in range(n):
        u, r = u0+a*(i+.5), .46*a
        f.face([(u-r,y-.006,z+h/2),(u,y-.006,z+.06*h),(u+r,y-.006,z+h/2),(u,y-.006,z+.94*h)],tons[i%len(tons)])


def claveaux(f, u, y, z, w, n=9, e=.075, tons=('Basalte','Pierre blanche')):
    """Voussoirs in two colours over an arch that springs at z."""
    for i in range(n):
        a, b = pi*i/n, pi*(i+1)/n
        f.face([(u+r*cos(t),y,z+r*sin(t)) for r,t in ((w/2,a),(w/2+e,a),(w/2+e,b),(w/2,b))],tons[i%2])


def fenetre_romane(f, u, y, z, w, h, verre='Vitrail', cotes=True):
    cintre(f,u,y-.006,z-.03,w+.07,h+.05,'Arkose claire')
    cintre(f,u,y-.012,z,w,h,verre)
    claveaux(f,u,y-.018,z+h-w/2,w+.02)
    if cotes:
        for s in (-1,1):
            f.tube((u+s*(w/2+.06),y-.02,z),(u+s*(w/2+.06),y-.02,z+h-w/2),.028,'Arkose claire',n=5)


def corniche(q, x, y, r, z, m='Arkose claire', n=32, arcs=(-1.75,1.75), pas=.17, h=.1):
    """A round cornice on small corbels."""
    lathe(q,x,y,[(z-.02,r),(z+.03,r+.1),(z+h,r+.1)],m,n,-pi/2-pi/n)
    k = max(3,round((arcs[1]-arcs[0])*r/pas))
    for i in range(k):
        f = Repere(q,x,y,0,arcs[0]+(arcs[1]-arcs[0])*(i+.5)/k)
        f.block(0,-r-.035,z-.06,.055,.09,.1,m)


def notre_dame_du_port(q):
    """The stepped choir of the Auvergne: chapels, ambulatory, apse, the raised block of the crossing and the octagon."""
    a, c, t = 'Arkose','Arkose claire','Lauze'

    def rond(x, y, rows, m, n):
        lathe(q,x,y,rows,m,n,-pi/2-pi/n)
    for k in (-1.08,-.36,.36,1.08):                       # four chapels, none on the axis
        f = Repere(q,0,0,0,k)
        x, y = 1.98*sin(k), -1.98*cos(k)
        rond(x,y,[(-.6,.68),(.2,.68),(.24,.6)],c,16)
        rond(x,y,[(.2,.6),(1.24,.6)],a,16)
        corniche(q,x,y,.6,1.22,n=16,arcs=(k-1.7,k+1.7))
        rond(x,y,[(1.32,.74),(1.36,.74),(1.72,.1)],t,16)
        for s in (-1,0,1):
            fenetre_romane(Repere(f,0,-1.98,0,s*pi/4),0,-.6*cos(pi/16),.5,.17,.52)
    rond(0,0,[(-.6,2.06),(.22,2.06),(.27,1.98)],c,32)
    rond(0,0,[(.2,1.98),(1.76,1.98)],a,32)
    corniche(q,0,0,1.98,1.76)
    rond(0,0,[(1.86,2.14),(1.9,2.14),(2.34,1.04)],t,32)
    for k in (-1.44,-.72,0.,.72,1.44):
        fenetre_romane(Repere(q,0,0,0,k),0,-1.98*cos(pi/32),.66,.25,.74)
    rond(0,0,[(2.1,1.06),(3.3,1.06)],a,20)
    lozange = 2*1.06*sin(pi/20)
    for i in range(-5,6):
        f, y = Repere(q,0,0,0,i*pi/10), -1.06*cos(pi/20)
        losanges(f,-lozange/2,lozange/2,y-.008,3.06,.17,3)
        if i%2 == 0:
            fenetre_romane(f,0,y,2.42,.2,.54)
        else:
            for u in (-.09,0.,.09):
                cintre(f,u,y-.008,2.62,.066,.34,'Ombre',4)
    corniche(q,0,0,1.06,3.28,n=20,pas=.15)
    rond(0,0,[(3.38,1.22),(3.42,1.22),(4.04,.06)],t,20)
    # The straight bay of the choir with its inlaid gable.
    q.block(0,.68,1.45,2.24,1.16,4.1,a)
    polygon(q,[(-1.24,3.42),(1.24,3.42),(0,4.62)],.1,.16,c)
    for i,(n,z) in enumerate(((7,3.62),(4,3.86),(2,4.08))):
        losanges(q,-.125*n,.125*n,.092,z,.17,n)
    q.block(0,.18,4.72,.05,.05,.3,c)
    q.block(0,.18,4.76,.2,.05,.05,c)
    for s in (-1,1):
        q.face([(s*1.2,.2,3.42),(s*1.2,1.3,3.42),(0,1.3,4.5),(0,.2,4.5)][::s],t)
    # Transept with a small chapel on each arm.
    q.block(0,2.,1.3,6.3,1.64,3.8,a)
    q.block(0,2.,3.2,6.42,1.76,.1,c)
    for s in (-1,1):
        q.face([(3.24,2+s*.95,3.25),(-3.24,2+s*.95,3.25),(-3.24,2.,3.92),(3.24,2.,3.92)][::s],t)
        f = Repere(q,0,2.,0,s*pi/2)
        polygon(f,[(-.9,3.22),(.9,3.22),(0,4.)],-3.19,.12,c)
        for u in (-.42,.42):
            fenetre_romane(f,u,-3.15,1.7,.34,.95)
        losanges(f,-.7,.7,-3.158,2.86,.2,6)
        rond(s*2.42,1.2,[(-.6,.56),(.2,.56),(.24,.5),(1.16,.5)],a,14)
        corniche(q,s*2.42,1.2,.5,1.14,n=14)
        rond(s*2.42,1.2,[(1.24,.64),(1.28,.64),(1.62,.08)],t,14)
        fenetre_romane(Repere(q,s*2.42,1.2,0,0),0,-.5*cos(pi/14),.46,.17,.5)
        fenetre_romane(q,s*2.42,1.18,1.92,.3,.8)
        # The shoulders that lean on the crossing.
        rampe = [(s*2.46,3.2),(s*2.46,3.98),(s*1.7,4.62),(s*1.7,3.2)]
        polygon(q,rampe[::-s],1.3,1.4,a)
        q.face([(s*2.54,1.24,3.96),(s*2.54,2.76,3.96),(s*1.68,2.76,4.69),(s*1.68,1.24,4.69)][::s],t)
        fenetre_romane(q,s*2.04,1.3,3.42,.2,.56,'Ombre',False)
    q.block(0,2.,4.2,3.46,1.56,2.2,a)
    for u in (-1.32,-.66,0.,.66,1.32):
        cintre(q,u,1.212,4.36,.5,.84,c)
        cintre(q,u,1.204,4.4,.38,.74,'Ombre' if abs(u) in (0.,.66) else 'Arkose')
        claveaux(q,u,1.198,4.95,.4,7,.06)
    losanges(q,-1.7,1.7,1.21,5.2,.1,17)
    q.block(0,2.,5.36,3.62,1.72,.11,c)
    frieze(q,0,2.,[(5.41,3.7,1.8),(5.45,3.7,1.8),(5.72,2.3,1.62)],t)
    # The octagon.
    def huit(rows, m):
        lathe(q,0,2.,rows,m,8,pi/8)
    huit([(5.4,1.02),(5.82,1.02),(5.86,.94)],c)
    huit([(5.8,.94),(6.56,.94)],a)
    huit([(6.54,1.),(6.62,1.)],c)
    huit([(6.6,.92),(7.3,.92)],a)
    huit([(7.27,.95),(7.31,1.03),(7.39,1.03)],c)
    huit([(7.39,1.08),(7.43,1.08),(8.15,.05)],t)
    for k in range(8):
        f = Repere(q,0,2.,0,k*pi/4)
        for z,h,r in ((5.94,.54,.94),(6.7,.5,.92)):
            y = -r*cos(pi/8)
            for s in (-1,1):
                cintre(f,s*.165,y-.008,z,.24,h,c)
                cintre(f,s*.165,y-.016,z,.18,h-.03,'Ombre')
                claveaux(f,s*.165,y-.022,z+h-.12,.19,5,.05)
            g = Repere(q,0,2.,0,k*pi/4+pi/8)
            g.tube((0,-r,z-.06),(0,-r,z+h+.04),.045,c,n=6)
    lathe(q,0,2.,[(8.1,.05),(8.2,.09),(8.3,.03)],c,6)
    q.block(0,2.,8.44,.03,.03,.34,'Fer')
    q.block(0,2.,8.48,.18,.03,.03,'Fer')
    # Nave and the tower in the west.
    q.block(0,5.1,1.2,3.7,4.6,3.6,a)
    q.block(0,5.1,3.02,3.84,4.6,.1,c)
    for s in (-1,1):
        f = Repere(q,0,5.1,0,s*pi/2)
        for i in range(4):
            u = 1.12*(i-1.5)
            cintre(f,u,-1.858,.0,.9,2.3,c)
            cintre(f,u,-1.866,.0,.78,2.22,a)
            fenetre_romane(f,u,-1.872,.96,.3,.8)
            f.block(u+.56,-1.9,1.1,.16,.18,3.4,a)
        q.face([(s*1.98,2.8,3.06),(s*1.98,7.4,3.06),(0,7.4,4.),(0,2.8,4.)][::s],'Tuile 2')
    q.block(0,7.9,1.9,1.9,1.3,5.,a)
    q.block(0,7.9,4.42,2.04,1.44,.1,c)
    frieze(q,0,7.9,[(4.46,2.1,1.5),(5.,.05,.05)],t)
    for k in range(4):
        f = Repere(q,0,7.9,0,k*pi/2)
        for s in (-1,1):
            cintre(f,s*.3,(-.95 if k%2 else -.65)-.01,3.5,.32,.72,'Ombre')


p = city_parts()
PORT = Repere(p,4.55,-16.5,-2.9,-.22)
notre_dame_du_port(PORT)
p.draw('Notre-Dame-du-Port',0,0,0)


# --- The old quarter ---------------------------------------------------------------------
group('14  •  Vieux quartier')
surface('Boiserie','eee6d6',.7)
vitres = 'cool','cool','smoke','curtain','cool','honey','smoke','amber','cool','cool'
CREPIS = 'Crépi crème','Volvic','Crépi blanc','Crépi sable','Crépi rose','Volvic clair','Crépi ocre','Crépi crème','Volvic sombre','Crépi gris','Crépi brique'
VOLETS = '7d8f96','8a5a3c','5f7a68','b9b2a2','6c4a3a','93a7ad','4f6478'
STORES = 'a83a2c','d9a441','3f6b57','e8dcc0','7c2f3a','c8693a'


def fenetre(f, u, y, z, w, h, cadre, soin=1, volet=None):
    """A casement in its surround of dark lava."""
    plat(f,u,y-.008,z-.05,w+.11,h+.11,cadre)
    plat(f,u,y-.016,z,w,h,sort.choice(vitres))
    plat(f,u+.006,y-.023,z,.024,h,'Boiserie')
    plat(f,u,y-.024,z+.63*h,w,.022,'Boiserie')
    if volet:
        for s_ in (-1,1):
            plat(f,u+s_*(.77*w+.03),y-.02,z-.01,.46*w,h+.02,volet)
    if soin > 1:
        f.block(u,y-.03,z-.065,w+.16,.075,.035,cadre)


def chaine_d_angle(f, large, y, h, cadre):
    """Dressed corner stones, long and short in turn."""
    for s_ in (-1,1):
        for j in range(int(h/.21)):
            w = .19 if j%2 else .12
            plat(f,s_*(large/2-w/2),y-.007,.21*j,w,.2,cadre)


def toiture(q, w, l, h, rise, m, mur, forme='long', o=.17):
    """A low roof of hollow tiles over a body w x l: long (ridge along the street), pignon (gable to the street) or croupe (hipped)."""
    if forme == 'pignon':
        q, w, l = Repere(q,0,0,0,pi/2), l, w
    a, b, top = w/2+(o if forme == 'croupe' else .06), l/2+o, h+rise
    e = h-.02
    r = max(.03,a-.8*b) if forme == 'croupe' else a
    for s_ in (-1,1):
        q.face([(-s_*a,-s_*b,e),(s_*a,-s_*b,e),(s_*r,0,top),(-s_*r,0,top)],m)
        q.face([(-s_*a,-s_*b,e-.055),(s_*a,-s_*b,e-.055),(s_*a,-s_*b,e),(-s_*a,-s_*b,e)],'Bois sombre')
        if forme == 'croupe':
            q.face([(s_*a,-s_*b,e),(s_*a,s_*b,e),(s_*r,0,top)],m)
            q.face([(s_*a,-s_*b,e-.055),(s_*a,s_*b,e-.055),(s_*a,s_*b,e),(s_*a,-s_*b,e)],'Bois sombre')
        else:
            q.face([(s_*(w/2),-s_*l/2,h),(s_*(w/2),s_*l/2,h),(s_*(w/2),0,top-.05)],mur)
            for t in (-1,1):
                k = [(s_*a,-t*s_*b,e-.055),(s_*a,0,top-.055),(s_*a,0,top),(s_*a,-t*s_*b,e)]
                q.face(k if t > 0 else k[::-1],'Bois sombre')
    q.tube((-r,0,top),(r,0,top),.045,m,n=5)


def souche(q, u, v, z0, z1, l=.4):
    """A chimney stack with its pots."""
    q.block(u,v,(z0+z1)/2,.21,l,z1-z0,sort.choice(('Volvic','Crépi crème','brick','Volvic clair')))
    q.block(u,v,z1,.28,l+.07,.045,'Volvic clair')
    for i in (-1,1):
        q.vertical(u,v+i*.24*l,z1,z1+.12,.045,'b5694a',.034,5)


def boutique(f, u, y, w, h, ton, store=True):
    """A shop behind an arch of lava, with its awning."""
    cintre(f,u,y-.008,0.,w+.17,h+.08,'Volvic clair',8)
    cintre(f,u,y-.016,.0,w,h,ton,8)
    plat(f,u,y-.024,.16,.8*w,.5*h,sort.choice(('honey','amber','honey','cool')))
    plat(f,u+.02,y-.03,.16,.03,.5*h,ton)
    if store:
        f.face([(u-.5*w,y-.46,.62*h),(u+.5*w,y-.46,.62*h),(u+.5*w,y-.035,.86*h),(u-.5*w,y-.035,.86*h)],ton)
        f.face([(u-.5*w,y-.46,.53*h),(u+.5*w,y-.46,.53*h),(u+.5*w,y-.46,.62*h),(u-.5*w,y-.46,.62*h)],'Toile')


def tourelle(q, u, v, h, mur='Volvic clair', toit='Tuile 1', r=.44):
    """A stair turret, as in the courtyards of the old town houses."""
    lathe(q,u,v,[(-.6,r),(h,r)],mur,8,pi/8)
    lathe(q,u,v,[(h-.03,r+.06),(h+.05,r+.06)],'Volvic',8,pi/8)
    lathe(q,u,v,[(h+.05,r+.12),(h+.95,.02)],toit,8,pi/8)
    for i in range(int(h/.55)):
        f = Repere(q,u,v,0,(-.785,0.,.785)[i%3])
        fenetre(f,0,-r*cos(pi/8),.35+.55*i,.15,.27,'Volvic')


def maison(p, x, d, z, turn, w, l, n, *, mur='Crépi crème', toit='Tuile 0', cadre='Volvic clair', s=.74, volet=None, forme='long', pente_=.36,
           rdc=None, soin=1, loge=False, souches=1, tour=0, cave=False):
    """A tall narrow town house with n storeys of s, z is the street before its front, which looks to -v."""
    q = Repere(p,x,d,z,turn)
    h = n*s+(.42 if loge else 0.)
    q.block(0,0,h/2-.7,w,l,h+1.4,mur)
    for k in range(4):
        if cos(turn+k*pi/2) < .1:
            continue
        f = Repere(q,0,0,0,k*pi/2)
        large, y = (l,-w/2) if k%2 else (w,-l/2)
        cotes_ = max(1 if k%2 else 2,round(large/(1.05 if k%2 else .76)))
        pas, bas = large/cotes_, 0.
        if k%2 == 0 or soin > 1:
            chaine_d_angle(f,large,y,h-.05,cadre)
        if k == 0:
            plat(f,0,y-.012,s-.04,large,.065,cadre)
        if k == 2 and cave:                               # the garden floor, below the street
            plat(f,0,y-.012,-.02,large,.065,cadre)
            for i in range(cotes_):
                u = (i+.5)*pas-large/2
                if i == cotes_//2:
                    cintre(f,u,y-.008,-1.2,.5,.92,cadre)
                    cintre(f,u,y-.016,-1.2,.38,.84,sort.choice(VOLETS))
                else:
                    fenetre(f,u,y,-.82,.26,.42,cadre)
        for j in range(n):
            for i in range(cotes_):
                u = (i+.5)*pas-large/2
                if k == 0 and j == 0:
                    if rdc:
                        boutique(f,u,y,min(.78*pas,.72),.84*s,rdc,sort.random() < .7)
                    elif i == cotes_//2:
                        cintre(f,u,y-.008,0.,.42,.68*s,cadre)
                        cintre(f,u,y-.016,0.,.31,.6*s,sort.choice(VOLETS))
                    else:
                        fenetre(f,u,y,.3*s,.26,.36*s,cadre)
                    continue
                if k%2 and sort.random() < .3:
                    continue
                petit = j == n-1 and n > 3 and not loge
                fenetre(f,u,y,(j+(.3 if petit else .2))*s,min(.42*pas,.32),(.36 if petit else .6)*s,cadre,soin if k == 0 else 1,volet if k == 0 and not petit else None)
        if loge and k == 0:                               # an open gallery under the eaves
            plat(f,0,y-.01,n*s+.03,.9*large,.36,'Ombre')
            for i in range(cotes_*2+1):
                f.block((i/(cotes_*2)-.5)*.88*large,y-.03,n*s+.2,.05,.05,.38,'Bois')
            f.block(0,y-.035,n*s+.13,.9*large,.03,.035,'Bois')
    q.block(0,0,h-.05,w+.06,l+.1,.07,cadre)
    rise = pente_*(l if forme != 'pignon' else w)*(.8 if forme == 'croupe' else 1.)
    toiture(q,w,l,h,rise,toit,mur,forme)
    for i in range(souches):
        t = (-1,1)[i%2]
        if forme == 'pignon':
            souche(q,sort.choice((-.3,.3))*w,sort.uniform(-.1,.3)*l,h+.2*rise,h+rise+sort.uniform(.05,.2))
        else:
            souche(q,t*(w/2-.16)*(.6 if forme == 'croupe' else 1.),sort.uniform(-.1,.26)*l,h+.3*rise,h+rise+sort.uniform(.12,.3))
    if tour:
        tourelle(q,tour*(w/2-.06),-l/2+.05,h+.35)
    return q


def libre(x, d, w, l, turn):
    return plots.fits(x,d,.86*w,.86*l,turn)


def couronne(p, seed, r0, r1, a0, a1, *, etages=(2,3,3,4,4), large=(1.45,2.2), dedans=False, z=None, murs=None, **look):
    """Houses side by side along an arc, their fronts towards the outer lane, or the inner one with dedans."""
    r, rangee = Random(seed), []
    a, avant, dessus = a0+.004, None, None
    while a < a1-.6*large[0]/r1:
        w, l = min(r.uniform(*large),(a1-a)*r1), r1-r0-r.uniform(0.,.3)
        b = a+w/r1/2
        a += w/r1
        rm = r1-l/2 if not dedans else r0+l/2
        x, d = P(rm,b)
        if abs(x) > 24.6+.125*(d+20.) or w < 1.:
            continue
        turn = b+(pi if dedans else 0.)
        if not libre(x,d,w,l,turn):
            continue
        rangee.append((x,d,w,l,turn))
        avant = r.choice([m for m in murs or CREPIS if m != avant])
        dessus = r.choice([m for m in tuiles if m != dessus])
        n = r.choice(etages)
        sol_ = niveau(r1 if not dedans else r0) if z is None else z
        style = dict(cadre='Volvic clair' if avant.startswith('Volvic') and avant != 'Volvic clair' else 'Volvic',volet=r.choice(VOLETS) if r.random() < .5 else None,
                     forme=r.choice(('long','long','long','croupe','pignon')),pente_=r.uniform(.3,.42),s=r.uniform(.7,.78),loge=r.random() < .13,souches=r.choice((1,1,2)),
                     rdc=r.choice(STORES) if r.random() < .3 else None)
        style.update(look)
        maison(p,x,d,sol_,turn,w-.02,l,n,mur=avant,toit=dessus,**style)
    for x,d,w,l,turn in rangee:
        plots.reserve(x,d,w,l,turn,fixed=True)


# The two churches, the square and the lanes keep their ground.
plots.reserve(-3.7,4.6,5.8,13.6,-.2,fixed=True)
plots.reserve(4.9,-14.9,6.8,9.4,-.22,fixed=True)
plots.reserve(6.,-10.,4.6,4.,-.22,fixed=True)
SECTEURS = [(a+.055,b-.055) for a,b in zip(RUELLES,RUELLES[1:])]
for name,seed,r0,r1,choix,look in (
        ('Rue haute',310,8.1,10.6,(1,5,6),{}), ('Rue du milieu',320,12.2,15.,(0,1,2,3,4,5,6),dict(soin=2)), ('Rue basse',330,16.6,19.4,(0,1,4,5,6),dict(soin=2)),
        ('Faubourg',340,20.9,24.,(0,1,4,5,6),dict(soin=2))):
    for i in choix:
        a0, a1 = SECTEURS[i]
        p = city_parts()
        couronne(p,seed+i,r0,r1,max(a0,-1.75) if r0 < 9. else a0,min(a1,2.12) if r0 < 9. else a1,**look,**(dict(etages=(2,3,3)) if i in (0,6) else dict(murs=CREPIS[:1]+CREPIS[2:5]+CREPIS[6:7]) if i == 3 else {}))
        p.draw(f'{name} {i}',0,0,0)
p = city_parts()
couronne(p,351,16.6,19.4,-.8,-.655,soin=2)
couronne(p,352,20.9,24.,-.8,-.655,soin=2)
couronne(p,353,30.5,33.4,.6,1.12,dedans=True,z=-2.9,etages=(2,2,3,3),soin=2,cave=True)
couronne(p,354,30.5,33.4,-.74,-.47,dedans=True,z=-2.9,etages=(2,3,3),soin=2,cave=True)
p.draw('Maisons du boulevard',0,0,0)


# --- The boulevard with the tram-bus -----------------------------------------------------
group('15  •  Boulevard')
surface('Marquage','efe9dc',.8)
surface('Phare','fff1cf',.3,glow=3.2)
surface('Feu arrière','c8322a',.4,glow=1.2)


def bande(p, r, a0, a1, e, z, m):
    """A painted line along the road."""
    n = max(1,round((a1-a0)/.05))
    nappe(p,[r-e/2,r+e/2],[a0+(a1-a0)*i/n for i in range(n+1)],lambda _: z,lambda *_: m)


p = city_parts()
i = -.98
while i < 1.95:                                           # a dashed line between the lanes
    if not any(b-.055 < i < b+.02 for b in (.1,-.37,.52)):
        bande(p,27.5,i,i+.034,.07,niveau(27.)+.014,'Marquage')
    i += .066
for a in (.1,-.37,.52):                                   # crossings
    for k in range(9):
        r0 = BOULEVARD[0]+.25+.385*k
        nappe(p,[r0,r0+.2],[a-.021,a+.021],lambda _: niveau(27.)+.016,lambda *_: 'Marquage')
for r in BOULEVARD:                                       # kerbs
    n = 84
    for k in range(n):
        a, b = -1.15+3.2*k/n, -1.15+3.2*(k+1)/n
        z = -2.9
        for (q0,z0),(q1,z1) in (((r+.05,z-.02),(r+.05,z+.05)),((r+.05,z+.05),(r-.05,z+.05)),((r-.05,z+.05),(r-.05,z-.02))):
            p.face([(*P(q0,a),z0),(*P(q0,b),z0),(*P(q1,b),z1),(*P(q1,a),z1)],'Granit')
p.draw('Marquages',0,0,0)


def trambus(p, r, a, sens=1):
    """A yellow tram-bus in three cars that follows the bend."""
    L, h, w = 1.24, .66, .54
    for i in (-1,0,1):
        q = Repere(p,*P(r,a+i*(L+.1)/r),-2.9,a+i*(L+.1)/r+(0. if sens > 0 else pi))
        i *= sens
        nez = .16 if i else 0.
        plan = [(-L/2,-w/2),(L/2-(nez if i > 0 else 0.),-w/2),(L/2,-w/2+(.1 if i > 0 else 0.)),(L/2,w/2-(.1 if i > 0 else 0.)),(L/2-(nez if i > 0 else 0.),w/2),(-L/2,w/2)]
        if i < 0:
            plan = [(-u,-v) for u,v in [(-L/2,-w/2),(L/2-nez,-w/2),(L/2,-w/2+.1),(L/2,w/2-.1),(L/2-nez,w/2),(-L/2,w/2)]]
        for z0,z1,o,m in ((.07,.27,1.,'Jaune'),(.27,.53,.985,'cool'),(.53,h,1.,'Jaune'),(h,h+.05,.93,'Pierre blanche')):
            rings(q,[[(u*o,v*o,z) for u,v in plan] for z in (z0,z1)],m)
        for s_ in (-1,1):
            f = Repere(q,0,0,0,0. if s_ < 0 else pi)
            for u in (-.36,.13,.44):
                plat(f,u*L,-w/2-.004,.25,.035,.3,'Jaune')
            plat(f,-.12*L,-w/2-.006,.1,.3,.43,'cool')
            plat(f,-.115*L,-w/2-.012,.1,.018,.43,'Pierre blanche')
            for u in (-.3,.3):
                q.tube((u*L,s_*(w/2-.03),.1),(u*L,s_*(w/2+.008),.1),.1,'Fer',n=9)
        if i:
            for v in (-.17,.17):
                q.block(i*(L/2+.004),v,.19,.02,.1,.05,'Phare' if i > 0 else 'Feu arrière')
        q.block(0,0,h+.09,.5,.34,.08,'Volvic clair')
        if i < 1:
            q.block((L/2+.05),0,.36,.13,.44,.52,'Ombre')


p = city_parts()
trambus(p,26.62,-.082)
p.draw('Tram-bus',0,0,0)
for k,(r,a,ton,sens) in enumerate(((28.4,.02,'b3392e',-1),(28.4,-.32,'3f6a8f',-1),(26.6,.3,'e9e4d8',1),(28.4,.36,'5c6a58',-1),(26.6,-.3,'5b7f9a',1),(26.6,.66,'8d9aa3',1),(28.4,.72,'b0523a',-1),(28.4,-.5,'efe9dc',-1),(28.4,1.27,'c98b3a',-1),(26.6,1.44,'4f6f8c',1),(28.4,1.7,'e9e4d8',-1))):
    saloon(f'Voiture {k}',*P(r,a),-2.9,.86,a+(0. if sens > 0 else pi),ton)


# --- The square --------------------------------------------------------------------------
group('16  •  Place du marché')
surface('Eau','6f9fae',.12)
surface('Fromage','d8b36a',.7,texture=('b08a48',(5.,5.,5.),.01))
surface('Croûte','a58a62',.8,texture=('7f6847',(6.,6.,6.),.01))
surface('Pâte','f4df9a',.6)
SOL = -2.9


def fontaine(p, x, d, z, k=1.):
    """The Renaissance fountain of the bishop Jacques d'Amboise, all in black lava, with its little figure on top."""
    q = Repere(p,x,d,z,.1,k)
    lathe(q,0,0,[(-.1,1.42),(.07,1.42)],'Volvic clair',8,pi/8)
    lathe(q,0,0,[(.05,1.16),(.12,1.16),(.16,1.08),(.46,1.08),(.5,1.17),(.57,1.17),(.57,.98),(.4,.98)],'Volvic',8,pi/8,caps=False)
    lathe(q,0,0,[(.44,.98),(.45,.98)],'Eau',8,pi/8)
    for i in range(8):
        f = Repere(q,0,0,0,i*pi/4)
        losange = [(-.2,.31),(0.,.2),(.2,.31),(0.,.42)]
        f.face([(u,-1.08*cos(pi/8)-.012,w) for u,w in losange],'Volvic clair')
        pinacle(q,1.13*sin(i*pi/4+pi/8),-1.13*cos(i*pi/4+pi/8),.0,.13,.86)
    lathe(q,0,0,[(.3,.34),(.7,.3),(.78,.22),(1.1,.2),(1.18,.3)],'Volvic',8,pi/8)
    lathe(q,0,0,[(1.12,.24),(1.24,.58),(1.36,.64),(1.42,.64),(1.42,.54),(1.34,.5)],'Volvic',14,caps=False)
    lathe(q,0,0,[(1.36,.54),(1.37,.54)],'Eau',14)
    for i in range(6):                                    # thin jets from the lions' mouths
        a = i*pi/3+.2
        c, e = cos(a), sin(a)
        q.block(.64*c,.64*e,1.31,.1,.1,.12,'Volvic clair')
        for t0,t1 in ((0.,.34),(.34,.67),(.67,1.)):
            q.tube((( .68+.2*t0)*c,(.68+.2*t0)*e,1.3-.86*t0*t0),((.68+.2*t1)*c,(.68+.2*t1)*e,1.3-.86*t1*t1),.018,'Marquage',n=4)
    lathe(q,0,0,[(1.34,.2),(1.5,.17),(2.05,.16),(2.1,.25),(2.18,.25)],'Volvic',8,pi/8)
    for i in range(4):
        f = Repere(q,0,0,0,i*pi/2)
        cintre(f,0,-.165,1.56,.13,.4,'Ombre',5)
        pinacle(q,.24*cos(i*pi/2+pi/4),.24*sin(i*pi/2+pi/4),1.4,.08,1.1)
    lathe(q,0,0,[(2.18,.2),(2.3,.17),(2.42,.07),(2.46,.1)],'Volvic clair',8,pi/8)
    for u in (-.045,.045):
        q.tube((u,0,2.46),(u,0,2.66),.034,'Volvic',n=5)
    lathe(q,0,0,[(2.62,.08),(2.76,.075),(2.88,.1),(2.94,.035),(2.98,.055),(3.06,.05),(3.1,.01)],'Volvic',7)
    q.tube((.09,0,2.86),(.2,-.04,2.68),.03,'Volvic',n=4)
    q.block(-.13,-.06,2.7,.13,.04,.2,'Volvic clair')
    q.tube((.2,-.04,2.5),(.2,-.04,2.98),.018,'Volvic',n=4)


def etal(p, x, d, turn, toile, w=1.5, z=SOL):
    """A cheese stall: wheels of cantal and saint-nectaire on a wooden counter under a plain canvas."""
    q = Repere(p,x,d,z,turn)
    for u in (-1,1):
        for v,h in ((-.36,.92),(.36,1.12)):
            q.tube((u*w/2,v,0),(u*w/2,v,h),.02,'Bois sombre',n=4)
    a, b = w/2+.07, .5
    q.face([(-a,-b,.9),(a,-b,.9),(a,b,1.16),(-a,b,1.16)],toile)
    q.face([(-a,b,1.145),(a,b,1.145),(a,-b,.885),(-a,-b,.885)],toile)
    q.face([(-a,-b,.78),(a,-b,.78),(a,-b,.9),(-a,-b,.9)],toile)
    for u in (-1,1):
        k = [(u*a,-b*u,.9 if u > 0 else 1.16),(u*a,b*u,1.16 if u > 0 else .9),(u*a,b*u,1.04 if u > 0 else .78),(u*a,-b*u,.78 if u > 0 else 1.04)]
        q.face(k[::-1],toile)
    q.block(0,-.12,.2,w-.1,.44,.4,'Bois')
    q.block(0,-.12,.41,w,.52,.035,'Bois sombre')
    n = round(w/.28)
    for i in range(n):
        u = ((i+.5)/n-.5)*(w-.12)
        if i%3 == 1:                                      # one wheel is cut open
            lathe(q,u,-.2,[(.43,.115),(.56,.115)],'Croûte',10)
            q.block(u+.06,-.27,.5,.1,.1,.125,'Pâte')
        else:
            for j in range(sort.choice((1,2,2))):
                lathe(q,u,-.16,[(.43+.11*j,.115-.008*j),(.53+.11*j,.115-.008*j)],('Fromage','Croûte','Pâte')[(i+j)%3],10)


def parasol(q, u, v, ton, r=.62, h=1.05):
    lathe(q,u,v,[(0.,.1),(.04,.1),(.05,.018),(h,.018)],'Bois',5)
    for i in range(8):
        a, b = i*pi/4, (i+1)*pi/4
        q.face([(u+r*cos(a),v+r*sin(a),h-.16),(u+r*cos(b),v+r*sin(b),h-.16),(u,v,h+.08)],ton if i%2 else 'Toile')
        q.face([(u+r*cos(b),v+r*sin(b),h-.165),(u+r*cos(a),v+r*sin(a),h-.165),(u,v,h+.07)],ton)


def table(q, u, v, n=4):
    q.vertical(u,v,.0,.24,.02,'Fer',n=4)
    q.vertical(u,v,.24,.265,.15,'Boiserie',n=8)
    for i in range(n):
        a = i*tau/n+.5
        q.block(u+.25*cos(a),v+.25*sin(a),.1,.1,.1,.2,'Bois')
        q.block(u+.3*cos(a),v+.3*sin(a),.24,.03 if abs(cos(a)) > .7 else .1,.1 if abs(cos(a)) > .7 else .03,.16,'Bois')


FONTAINE = P(20.6,.0)
p = city_parts()
fontaine(p,*FONTAINE,SOL,1.02)
p.draw('Fontaine d’Amboise',0,0,0)
plots.reserve(*FONTAINE,2.8,2.8,fixed=True)

p = city_parts()
for r,a,ton in ((23.3,-.485,'f3ead6'),(23.3,-.4,'c9553c'),(23.5,-.262,'f3ead6'),(23.5,-.186,'e0b45c'),(23.7,-.106,'c9553c'),(21.2,-.5,'e0b45c'),(21.2,-.41,'f3ead6'),(21.2,-.24,'c9553c'),(19.2,-.52,'c9553c'),(19.2,-.42,'e0b45c')):
    x, d = P(r,a)
    etal(p,x,d,a,ton)
    plots.reserve(x,d,1.7,1.1,a,fixed=True)
for r,a,n in ((24.35,-.147,3),(24.4,-.127,2),(24.45,-.222,3),(24.5,-.24,1),(24.3,-.443,3)):   # large wheels stacked in front
    x, d = P(r,a)
    p.vertical(x,d,SOL,SOL+.12,.3,'Bois',n=10)
    for j in range(n):
        z = SOL+.13+.17*j
        lathe(p,x+.03*(j%2),d,[(z,.235),(z+.03,.25),(z+.13,.25),(z+.16,.235)],('Croûte','Fromage','Croûte')[j],14)
p.draw('Marché aux fromages',0,0,0)
p = city_parts()                                          # a café under the trees
for r,a,ton in ((17.3,-.21,'8c2f33'),(17.2,-.13,'8c2f33'),(18.4,-.17,'8c2f33'),(17.1,-.05,'8c2f33'),(18.3,-.09,'8c2f33')):
    q = Repere(p,*P(r,a),-2.62 if r < 17. else niveau(r),a)
    parasol(q,0,0,ton)
    for u,v in ((-.42,.26),(.4,-.3)):
        table(q,u,v)
for r,a,ton in ((28.9,-2.47,'8c2f33'),(28.7,-2.52,'d9a441'),(28.9,-2.57,'8c2f33'),(28.6,-2.63,'d9a441')):
    parasol(Repere(p,*P(r,a),SOL,a),0,0,ton)
q = Repere(p,*P(15.2,-.09),niveau(15.2),-.09)
q.face([(-1.9,-.95,.68),(1.9,-.95,.68),(1.9,-.05,.98),(-1.9,-.05,.98)],'8c2f33')
q.face([(-1.9,-.95,.57),(1.9,-.95,.57),(1.9,-.95,.68),(-1.9,-.95,.68)],'Toile')
p.draw('Café',0,0,0)


# --- Terraced gardens --------------------------------------------------------------------
group('17  •  Jardins en terrasses')
AXE = .1                                                  # the stairs lie one below the other on this bearing
TERRASSES = (30.4,36.2,-2.9,-4.1),(36.2,42.,-4.1,-5.3),(42.,47.6,-5.3,-6.5),(47.6,60.,-6.5,-7.7)
LITS = [(33.45,35.6,AXE+s_*(.107+.125*k),.053) for s_ in (-1,1) for k in range(4)]
semence = Random(1513)
jardin = Batch([foliage('Plante '+h,h) for h in ('3f6b35','5c8a40','86ab4e','a9c266','5f8f7c','7a3f58','d8392f','f3c53a','f28a9b','fbf3e4','8a5fb0','c65f96','f08a35','b99be0')])
VERT, BLEUTE, POURPRE, ROUGE, JAUNE, ROSE, BLANC, VIOLET, MAGENTA, ORANGE, GLYCINE = (0,1,2,3), 4, 5, 6, 7, 8, 9, 10, 11, 12, 13


def sol_a(r, a):
    if any(r0 < r < r1 and abs(a-m) < h for r0,r1,m,h in LITS):
        return 'Terre'
    return 'Gravillon' if 32.4 < r < 33.45 or abs(a-AXE) < .054 or r > 33. and -.46 < a < .66 else 'Pelouse'


def sol_b(r, a):
    if 38.4 < r < 39.2 or abs(a-AXE) < .03 or r < 38.4 and (abs(a-.2) < .045 or abs(a+.08) < .035):
        return 'Gravillon'
    return 'Terre' if -.2 < a < .28 and (36.6 < r < 38.4 and not .07 < a < .245 or 39.5 < r < 41.5) else 'Pelouse'


p = city_parts()
bords = sorted({round(-1.+.04*i,4) for i in range(60)}|{round(m+s_*h,4) for *_,m,h in LITS for s_ in (-1,1)}
               |{AXE-.054,AXE+.054,AXE-.03,AXE+.03,.155,.245,-.115,-.045})
nappe(p,[30.4,31.4,32.4,33.45,34.5,35.6,36.2],bords,lambda _: -4.1,sol_a)
nappe(p,[36.2,36.6,37.5,38.4,39.2,39.5,40.5,41.5,42.],bords,lambda _: -5.3,sol_b)
nappe(p,[42.,43.4,44.4,45.1,46.4,47.6],bords,lambda _: -6.5,lambda r,a: 'Gravillon' if 44.4 < r < 45.1 or abs(a-AXE) < .03 else 'Pelouse')
nappe(p,[47.6,49.4,51.4,54.,60.],bords,lambda _: -7.7,lambda r,a: 'Pelouse')
p.draw('Gravel',0,0,0)

p = city_parts()
for (r,_,z1,z0),trous,parapet in zip(TERRASSES,(((-1.,-.7),(-.51,AXE-.022),(AXE+.022,.64),(1.08,1.36)),((-1.,AXE-.021),(AXE+.021,1.36)),((-1.,AXE-.018),(AXE+.018,1.36)),((-1.,1.36),)),(.3,.12,.12,.12)):
    for a0,a1 in trous:
        mur(p,r,a0,a1,z0,z1,parapet=parapet,pilastres=2.7)
p.draw('Murs des jardins',0,0,0)


def vase(q, u, v, z, k=1.):
    lathe(q,u,v,[(z,.1*k),(z+.04*k,.05*k),(z+.09*k,.05*k),(z+.16*k,.13*k),(z+.25*k,.16*k),(z+.28*k,.17*k)],'Volvic clair',8)


def escalier_double(p, r, a, z0, z1, n=8, pas=.21):
    """Two flights down from a landing, with a wall fountain between them."""
    q, h = Repere(p,*P(r,a),z0,a), z1-z0
    m, y = .66, -1.12
    fin = m+pas*(n-1)
    q.block(0,y/2+.13,h/2-.09,2*m,-y+.26,h+.2,'Granit')
    for s_ in (-1,1):
        for i in range(n-1):
            zz = h*(1-(i+1)/n)
            q.block(s_*(m+pas*(i+.5)),y/2,zz/2-.06,pas,-y,zz+.12,'Granit')
    contour = [(-fin-.1,-.1),(fin+.1,-.1),(fin+.1,.3),(fin,.3),(m,h+.28),(-m,h+.28),(-fin,.3),(-fin-.1,.3)]
    polygon(q,contour,y-.14,.14,'Lave des murs')
    for (u0,z_),(u1,zz) in zip(contour[3:6],contour[4:7]):
        k, l = atan2(zz-z_,u1-u0), hypot(u1-u0,zz-z_)
        c, e = (u0+u1)/2, (z_+zz)/2
        d_ = [(-l/2-.03,-.035),(l/2+.03,-.035),(l/2+.03,.035),(-l/2-.03,.035)]
        o = [(c+x*cos(k)-w*sin(k),e+x*sin(k)+w*cos(k)) for x,w in d_]
        polygon(q,o,y-.19,.24,'Volvic clair')
    for s_ in (-1,1):                                     # piers with urns at the foot and the head of the flights
        for u,z in ((s_*(fin+.12),.42),(s_*m,h+.34)):
            q.block(u,y-.07,z/2-.05,.24,.26,z+.1,'Volvic clair')
            vase(q,u,y-.07,z)
    f = Repere(q,0,y-.14,0)
    cintre(f,0,-.01,.1,.86,1.02,'Volvic clair',9)
    cintre(f,0,-.02,.14,.64,.87,'Ombre',9)
    lathe(f,0,-.02,[(.6,.02),(.64,.11),(.76,.12),(.84,.04)],'Volvic clair',8)
    lathe(f,0,-.02,[(-.05,.72),(.3,.72),(.3,.6),(.2,.6)],'Volvic',12,caps=False)
    lathe(f,0,-.02,[(.26,.61),(.265,.61)],'Eau',12)
    for t0,t1 in ((0.,.5),(.5,1.)):
        f.tube((0,-.13-.2*t0,.68-.42*t0*t0),(0,-.13-.2*t1,.68-.42*t1*t1),.022,'Marquage',n=4)


def escalier(p, r, a, z0, z1, large=1.36, n=8, pas=.21):
    """One straight flight out from a terrace wall."""
    q, h = Repere(p,*P(r,a),z0,a), z1-z0
    for i in range(n):
        zz = h*(1-i/n)
        q.block(0,.3-pas*(i+.5)-(0. if i else -.1),zz/2-.06+.004,large,pas+(.0 if i else .2),zz+.12,'Granit')
    for s_ in (-1,1):
        f = Repere(q,s_*(large/2+.09),0,0,pi/2)
        v = .3-pas*n
        polygon(f,[(v-.12,-.1),(.06,-.1),(.06,h+.12),(-.1,h+.12),(v-.12,.2)],-.09,.18,'Lave des murs')
        k = atan2(h-.08,-.1-v+.12)
        polygon(f,[(v-.16,.17),(-.08,h+.1),(.08,h+.1),(.08,h+.18),(-.12,h+.18),(v-.16,.25)],-.12,.24,'Volvic clair')
        vase(q,s_*(large/2+.09),.0,h+.18,.9)


p = city_parts()
escalier_double(p,30.4,AXE,-4.1,-2.9)
escalier(p,36.2,AXE,-5.3,-4.1)
escalier(p,42.,AXE,-6.5,-5.3)
p.draw('Escaliers',0,0,0)


def haie(p, points, w=.17, h=.2, z=0.):
    """Clipped box along a line of (r, a)."""
    for i,(u,v) in enumerate(zip(points,points[1:])):
        (x0,d0),(x1,d1) = P(*u), P(*v)
        q = Repere(p,(x0+x1)/2,(d0+d1)/2,z,atan2(d1-d0,x1-x0))
        q.block(0,0,h/2-.02+.007*(i%4),hypot(x1-x0,d1-d0)+w,w,h+.04,'Buis')


def petale(b, x, d, z, a, l, lift, w, i):
    """One leaf from a foot, l long and rising at the angle lift."""
    o, t = xyz(x,d,z), xyz(cos(a),sin(a),0)
    tip = o+t*l*cos(lift)+up*l*sin(lift)
    side = xyz(-sin(a),cos(a),0)*w
    mid = o.lerp(tip,.55)+up*.13*l
    b.face([o,mid-side,tip,mid+side],i)


def bouton(b, x, d, z, h, r, i):
    """A bud, four sides up and four down."""
    k = [xyz(x+r*cos(t*pi/2+.4),d+r*sin(t*pi/2+.4),z+.5*h) for t in range(4)]
    lo, hi = xyz(x,d,z), xyz(x,d,z+h)
    for u,v in zip(k,k[1:]+k[:1]):
        b.face([lo,v,u],i)
        b.face([u,v,hi],i)


def tulipe(b, x, d, z, ton, h=.27):
    t = semence.uniform(0,tau)
    for k in range(3):
        petale(b,x,d,z,t+2.1*k,.8*h,1.15,.026,semence.choice(VERT))
    bouton(b,x,d,z+.55*h,.5*h,.052,ton)


def rosette(b, x, d, z, r, tons, n=7, lift=.6):
    t = semence.uniform(0,tau)
    for k in range(n):
        petale(b,x,d,z,t+k*tau/n,r*(1. if k%2 else .75),lift+.5*(k%2 == 0),.3*r,semence.choice(tons))


def rosier(b, x, d, z, ton, h=.34):
    rosette(b,x,d,z,.8*h,VERT[:3],8,.95)
    for k in range(5):
        t = 1.3*k+x
        bouton(b,x+.12*cos(t),d+.12*sin(t),z+h*(.62+.09*k),.11,.058,ton)


# The parterre on the upper terrace, diamonds of box filled with tulips.
p = city_parts()
TONS = (ROUGE,BLANC),(JAUNE,VIOLET),(ROSE,MAGENTA),(BLANC,ORANGE)
for n,(r0,r1,m,h) in enumerate(LITS):
    dedans_, dehors_ = TONS[n%4]
    rm, z = (r0+r1)/2, -4.1
    cadre_ = [(r0,m-h),(r0,m),(r0,m+h),(r1,m+h),(r1,m),(r1,m-h),(r0,m-h)]
    haie(p,cadre_,z=z)
    haie(p,[(r0,m),(rm,m+h),(r1,m),(rm,m-h),(r0,m)],.13,.17,z)
    x, d = P(rm,m)
    lathe(p,x,d,[(z,.2),(z+.16,.25),(z+.62,.05),(z+.66,.01)],'Buis',8)
    for r_,a_ in ((r0,m-h),(r0,m+h),(r1,m-h),(r1,m+h)):
        lathe(p,*P(r_,a_),[(z+.12,.08),(z+.24,.15),(z+.36,.13),(z+.42,.03)],'Buis',8)
    phone_ = -.2 < m < .4
    for _ in range(330 if phone_ else 190):
        u, v = semence.uniform(-.9,.9), semence.uniform(-.86,.86)
        k = abs(u)+abs(v)
        if abs(k-1.) < .13 or hypot(u*h*34.5,v*(r1-r0)/2) < .3:
            continue
        tulipe(jardin,*P(rm+v*(r1-r0)/2,m+u*h),z,dedans_ if k < 1. else dehors_,semence.uniform(.23,.3))
p.draw('Jardins • buis',0,0,0)


def grappe(b, x, d, z, l, r=.07):
    """A hanging cluster of wisteria."""
    k = [xyz(x+r*cos(t*pi/2),d+r*sin(t*pi/2),z-.25*l) for t in range(4)]
    lo, hi = xyz(x,d,z-l), xyz(x,d,z)
    i = semence.choice((GLYCINE,GLYCINE,VIOLET))
    for u,v in zip(k,k[1:]+k[:1]):
        b.face([lo,v,u],i)
        b.face([u,v,hi],i)


def pergola(p, b, r, a0, a1, z, h=1.34, e=1.3):
    """Posts of lava before a wall, beams of oak and wisteria all over."""
    n = round((a1-a0)*r/1.15)
    for i in range(n+1):
        a = a0+(a1-a0)*i/n
        q = Repere(p,*P(r,a),z,a)
        q.block(0,-e,.06,.24,.24,.12,'Volvic')
        q.block(0,-e,h/2,.13,.13,h,'Volvic clair')
        q.block(0,-e/2-.08,h+.075,.06,e+.4,.07,'Bois')
        if i < n:
            for v in (0.,.45,.8):
                p.tube((*P(r+e*(1-v),a),z+h+.02+.09*(v > 0)),(*P(r+e*(1-v),a+(a1-a0)/n),z+h+.02+.09*(v > 0)),.035,'Bois',n=4)
    for _ in range(n*105):
        a, v = semence.uniform(a0-.01,a1+.01), semence.uniform(-.2,e-.1)
        petale(b,*P(r+e-v,a),z+h+.1+semence.uniform(0.,.12),semence.uniform(0,tau),.26,semence.uniform(-.3,.5),.075,semence.choice(VERT))
    for _ in range(n*26):
        a, v = semence.uniform(a0,a1), semence.choice((-.08,0.,.05,.5))
        grappe(b,*P(r+e-v,a),z+h+.05,semence.uniform(.3,.56),.085)


def espalier(p, b, r, a, z):
    """A pear tree trained flat on the wall, in blossom."""
    q = Repere(p,*P(r,a),z,a)
    q.tube((0,-.08,-.03),(0,-.08,1.),.035,'Bark',.02,5)
    for k,w in ((.36,.95),(.66,.85),(.96,.7)):
        for s_ in (-1,1):
            q.tube((0,-.08,k-.06),(s_*w,-.09,k+.03),.02,'Bark',.01,4)
            for j in range(16):
                u = s_*w*(j+.6)/16
                x, d, zz = q.point(u,-.13-.04*(j%3),k+.02+semence.uniform(-.09,.11))
                if j%3:
                    bouton(b,x,d,zz-.03,.09,.05,semence.choice((BLANC,BLANC,ROSE)))
                petale(b,x,d,zz,semence.uniform(0,tau),.13,.5,.045,semence.choice(VERT[1:]))


def lierre(b, r, a0, a1, z, chute, n):
    """Ivy over the edge of a wall."""
    for _ in range(n):
        a, t = semence.uniform(a0,a1), semence.random()**1.7
        k = .55+.45*sin(23.*a)*sin(9.*a+1.)
        x, d = P(r+.07+.05*semence.random(),a)
        w, zz = semence.uniform(.05,.085), z-t*chute*k
        o, c = xyz(x,d,zz), xyz(cos(a),sin(a),0)
        b.face([o-up*w*1.5,o+c*w+up*.02,o+up*w,o-c*w+up*.02],semence.choice(VERT[:3]))


p = city_parts()
pergola(p,jardin,30.46,-.2,.0,-4.1)
pergola(p,jardin,30.46,.4,.56,-4.1)
for a in (.225,.29,.355,-.25,-.315,-.38):
    espalier(p,jardin,30.46,a,-4.1)
p.draw('Pergola et espaliers',0,0,0)
for r,z,plan in ((30.4,-2.58,((-.44,-.4,.7,150),(.36,.41,.8,170),(.57,.6,.7,90),(-.98,-.75,.9,200),(1.13,1.34,.9,160))),
                 (36.2,-3.96,((-.95,-.62,.8,260),(-.5,-.36,.9,220),(-.2,-.11,.8,200),(.0,.06,.6,120),(.24,.35,.9,260),(.46,.7,.8,300),(.9,1.3,.8,240))),
                 (42.,-5.16,((-.9,-.4,.8,300),(-.16,.02,.8,220),(.2,.4,.9,260),(.6,1.1,.8,260))), (10.6,.24,((-.66,-.5,.7,60),(.3,.46,.7,60),(-.16,-.06,.5,50)))):
    for a0,a1,chute,n in plan:
        lierre(jardin,r,a0,a1,z,chute,n)
jardin.flush('Terrace flowers • parterre et glycine')

# The kitchen garden on the second terrace.
CULTURES = dict(salade=(.3,lambda b,x,d,z: rosette(b,x,d,z,.15,(2,3,3),8)), rouge=(.3,lambda b,x,d,z: rosette(b,x,d,z,.15,(POURPRE,POURPRE,1),8)),
                chou=(.42,lambda b,x,d,z: rosette(b,x,d,z,.23,(BLEUTE,BLEUTE,1),10)), poireau=(.17,lambda b,x,d,z: rosette(b,x,d,z,.26,(BLEUTE,0,1),4,1.2)),
                rose=(.44,lambda b,x,d,z: rosier(b,x,d,z,semence.choice((ROSE,MAGENTA,ROUGE,BLANC)))), souci=(.2,lambda b,x,d,z: tulipe(b,x,d,z,semence.choice((ORANGE,JAUNE)),.2)),
                fraise=(.26,lambda b,x,d,z: (rosette(b,x,d,z,.13,(1,2),6),bouton(b,x+.05,d-.08,z+.01,.06,.035,ROUGE))))


def rang(r, a0, a1, quoi, z=-5.3):
    pas, plante = CULTURES[quoi]
    n = round((a1-a0)*r/pas)
    for i in range(n+1):
        plante(jardin,*P(r+semence.uniform(-.03,.03),a0+(a1-a0)*i/n),z)


for r,quoi in ((36.85,'poireau'),(37.2,'souci'),(37.6,'chou'),(38.1,'salade')):
    rang(r,-.035,.06,quoi)
    rang(r,-.19,-.122,quoi)
    rang(r,.25,.275,quoi)
for r,quoi in ((39.7,'souci'),(40.05,'rouge'),(40.4,'salade'),(40.85,'chou'),(41.25,'fraise')):
    rang(r,.14,.275,quoi)
for r,quoi in ((39.7,'fraise'),(40.05,'salade'),(40.45,'chou'),(40.9,'poireau'),(41.25,'souci')):
    rang(r,-.19,.06,quoi)
for a0,a1 in ((-.45,-.23),(.32,.6),(.64,.9)):
    rang(36.75,a0,a1,'rose')
jardin.flush('Terrace flowers • potager')


def serre(p, x, d, z, turn, w=2.3, l=1.2, h=.66, rise=.5):
    """A small greenhouse on a base of lava."""
    q = Repere(p,x,d,z,turn)
    q.block(0,0,.08,w+.06,l+.06,.28,'Volvic clair')
    for k in range(4):
        f = Repere(q,0,0,0,k*pi/2)
        large, y = (l,-w/2) if k%2 else (w,-l/2)
        n = 4 if k%2 else 8
        for i in range(n):
            u = ((i+.5)/n-.5)*large
            plat(f,u,y,.2,large/n,h-.2,('honey','cool','cool','amber','cool')[(3*i+k)%5])
        for i in range(n+1):
            f.block((i/n-.5)*large,y-.008,(h+.2)/2,.035,.03,h-.2,'Boiserie')
        for zz in (.22,h):
            f.block(0,y-.01,zz,large+.03,.035,.04,'Boiserie')
        if k%2:
            f.face([(-l/2,y,h),(l/2,y,h),(0,y,h+rise)],'cool')
            f.block(0,y-.008,h+rise/2,.03,.03,rise,'Boiserie')
        else:
            f.face([(-w/2,y-.03,h),(w/2,y-.03,h),(w/2,0,h+rise),(-w/2,0,h+rise)],'cool')
            for i in range(n+1):
                f.tube(((i/n-.5)*w,y-.03,h+.012),((i/n-.5)*w,0,h+rise+.012),.016,'Boiserie',n=4)
    q.tube((-w/2-.03,0,h+rise),(w/2+.03,0,h+rise),.03,'Boiserie',n=4)


def cabane(p, x, d, z, turn):
    """The gardener's shed."""
    q = Repere(p,x,d,z,turn)
    q.block(0,0,.5,1.5,1.1,1.2,'Crépi sable')
    toiture(q,1.5,1.1,1.1,.42,'Tuile 2','Crépi sable','long',.14)
    f = Repere(q,0,0,0)
    plat(f,-.32,-.558,0.,.5,.86,'Volvic clair')
    plat(f,-.32,-.566,0.,.4,.8,'4f7f8a')
    plat(f,-.32,-.572,.0,.02,.8,'Ombre')
    fenetre(f,.36,-.55,.42,.32,.34,'Volvic clair',2,'4f7f8a')
    souche(q,.5,.2,1.2,1.72,.24)
    lathe(q,.95,-.42,[(0.,.15),(.2,.18),(.42,.15)],'Bois',9)
    for i,u in enumerate((-.86,-.95,-1.04)):              # tools against the wall
        q.tube((u+.04,-.5,.0),(u+.1,-.2,.86),.014,'Bois',n=4)
        q.block(u+.1,-.2,.88,(.14,.1,.18)[i],.02,.07,'Fer')


def ruche(p, x, d, z, turn, ton):
    q = Repere(p,x,d,z,turn)
    q.block(0,0,.06,.26,.26,.12,'Bois sombre')
    q.block(0,0,.24,.3,.3,.24,ton)
    q.block(0,0,.42,.28,.28,.12,ton)
    q.block(0,0,.5,.36,.36,.05,'Zinc')
    plat(Repere(q,0,0,0),0,-.152,.15,.16,.03,'Ombre')


def lessive(p, u, v, z, h=1.12, seed=1, poteaux=True, l=.5):
    """Washing on a line between two points."""
    r = Random(seed)
    (x0,d0),(x1,d1) = u, v
    long_ = hypot(x1-x0,d1-d0)
    q = Repere(p,x0,d0,z,atan2(d1-d0,x1-x0))
    fil = lambda t: h-.22*t*(1-t)
    for i in range(6):
        q.tube((long_*i/6,0,fil(i/6)),(long_*(i+1)/6,0,fil((i+1)/6)),.009,'Toile',n=3)
    if poteaux:
        for t in (0.,long_):
            q.vertical(t,0,-.03,h+.05,.03,'Bois',n=5)
    t = .12
    while t < long_-.3:
        w, c = r.uniform(.2,.44), r.choice(('f7f1e4','f7f1e4','d9564a','5b8fb9','f0c35a','e7a7b0','8fb79a','dfe7ec'))
        b, a, e = r.uniform(.55,1.)*l, fil((t+w/2)/long_), .035*r.choice((-1,1))
        q.face([(t,-.004+e,a-b),(t+w,-.004+e,a-b),(t+w,-.004,a),(t,-.004,a)],c)
        q.face([(t+w,.004+e,a-b),(t,.004+e,a-b),(t,.004,a),(t+w,.004,a)],c)
        t += w+r.uniform(.04,.13)


def chat(p, x, d, z, turn, ton, k=1.3):
    """A cat sitting on a wall."""
    q = Repere(p,x,d,z,turn,k)
    lathe(q,0,0,[(-.02,.07),(.05,.088),(.15,.055),(.2,.03)],ton,7)
    lathe(q,0,-.03,[(.165,.02),(.2,.055),(.25,.055),(.285,.02)],ton,7)
    for s_ in (-1,1):
        lathe(q,s_*.035,-.03,[(.25,.024),(.325,.003)],ton,4)
    q.tube((.04,.05,.01),(.17,-.02,.02),.018,ton,n=4)
    q.tube((.17,-.02,.02),(.2,-.03,-.14),.017,ton,n=4)


p = city_parts()
serre(p,*P(37.5,.2),-5.3,.2)
cabane(p,*P(37.5,-.08),-5.3,-.08)
q = Repere(p,*P(38.95,AXE),-5.3,AXE)                       # a well where the paths meet
lathe(q,0,0,[(-.05,.44),(.34,.44),(.34,.5),(.4,.5),(.4,.36),(.2,.36)],'Volvic clair',12,caps=False)
lathe(q,0,0,[(.27,.37),(.275,.37)],'Eau',12)
for s_ in (-1,1):
    q.tube((s_*.43,0,.38),(s_*.34,0,.95),.022,'Fer',n=5)
    q.tube((s_*.34,0,.95),(0,0,1.12),.022,'Fer',n=5)
q.tube((0,0,1.1),(0,0,.62),.012,'Fer',n=4)
lathe(q,0,0,[(.5,.06),(.62,.085)],'Zinc',8)
lessive(p,P(40.6,-.055),P(40.6,.058),-5.3,1.2,3)
lessive(p,P(37.4,.33),P(37.4,.44),-5.3,1.2,8)
for i,(r,a) in enumerate(((43.3,.2),(43.4,.215),(43.3,.232),(43.4,.25),(43.3,.268))):
    ruche(p,*P(r,a),-6.5,a,('e7c15a','8fb0c4','efe6d2','d98a6a','9dbb8c')[i])
for r,a,z,ton in ((30.4,.2,-2.5,'2b2a2e'),(30.4,-.05,-2.5,'d58a45'),(36.2,.012,-3.9,'f1e9dc'),(36.2,.262,-3.9,'2b2a2e'),(10.6,-.3,.3,'d58a45'),(42.,.16,-5.1,'8b8580')):
    chat(p,*P(r-.1,a),z,a+.3,ton)
p.draw('Potager',0,0,0)


# --- Small things on the hill and the square ---------------------------------------------
group('18  •  Parvis')


def banc(p, r, a, z, turn=0.):
    q = Repere(p,*P(r,a),z,a+turn)
    for k in range(3):
        q.block(0,-.09+.075*k,.15,.72,.058,.022,'Bois')
    for k in range(2):
        q.block(0,.115,.23+.075*k,.72,.022,.055,'Bois')
    for s_ in (-1,1):
        q.block(s_*.28,.01,.07,.035,.24,.14,'Fonte')


def monument(p, x, d, z, turn):
    """The fountain of Pope Urban on the square beside the cathedral."""
    q = Repere(p,x,d,z,turn)
    lathe(q,0,0,[(-.05,1.12),(.05,1.12)],'Volvic clair',8,pi/8)
    lathe(q,0,0,[(.03,.95),(.34,.95),(.34,1.02),(.42,1.02),(.42,.84),(.26,.84)],'Volvic clair',8,pi/8,caps=False)
    lathe(q,0,0,[(.33,.85),(.335,.85)],'Eau',8,pi/8)
    lathe(q,0,0,[(.1,.42),(.7,.42),(.76,.5),(.84,.5),(.84,.32),(1.5,.28),(1.56,.38),(1.64,.38)],'Volvic clair',4,pi/4)
    for i in range(4):
        cintre(Repere(q,0,0,0,i*pi/2),0,-.235,.92,.26,.44,'Volvic',5)
    lathe(q,0,0,[(1.64,.17),(1.8,.15),(2.05,.11),(2.2,.12),(2.3,.045)],'Pierre blanche',8)
    lathe(q,0,0,[(2.28,.04),(2.33,.07),(2.4,.07),(2.44,.06),(2.56,.04),(2.6,.005)],'Pierre blanche',7)
    q.tube((.1,-.02,2.18),(.26,-.16,2.42),.032,'Pierre blanche',n=5)
    q.tube((-.1,-.02,2.16),(-.17,-.1,1.96),.032,'Pierre blanche',n=5)


def abri(p, r, a, z):
    """A plain shelter at the stop."""
    q = Repere(p,*P(r,a),z,a)
    q.block(0,0,.98,1.7,.56,.05,'Crépi blanc')
    for u in (-.78,0.,.78):
        q.block(u,.2,.49,.035,.035,.96,'Fer')
    for u in (-.39,.39):
        q.block(u,.2,.56,.7,.014,.66,'cool')
    q.block(0,.08,.2,1.3,.16,.03,'Bois')


p = city_parts()
monument(p,*P(8.1,-.75),0.,-.3)
abri(p,25.1,-.315,-2.9)
for r,a,z,turn in ((8.15,-.42,0.,0.),(8.15,-.27,0.,0.),(8.15,-.1,0.,0.),(8.15,.07,0.,0.),(8.15,.24,0.,0.),(32.55,.18,-4.1,0.),(32.55,.262,-4.1,0.),(32.55,.38,-4.1,0.),(32.55,-.09,-4.1,0.),
                   (32.55,-.23,-4.1,0.),(38.3,.14,-5.3,0.),(38.3,.06,-5.3,0.),(24.85,.075,-2.9,0.),(24.85,.13,-2.9,0.),(20.4,.125,-2.89,.6),(18.9,.09,-2.76,.6)):
    banc(p,r,a,z,turn)
for r,a,h in ((13.5,.2,1.75),(13.8,-.34,1.75),(17.9,-.86,1.8)):          # washing across the lanes
    lessive(p,P(r,a-.062),P(r,a+.062),niveau(r),h,round(100*r),False,.46)
for i,(r,a) in enumerate(((9.1,-.33),(9.1,-.2),(9.1,-.07),(9.1,.06),(9.1,.19))):
    lathe(p,*P(r,a),[(0.,.13),(.1,.2),(.24,.24),(.38,.18),(.46,.04)],'Buis',9)
p.draw('Parvis • mobilier',0,0,0)
for a0,a1 in ((-.31,-.22),(-.18,-.09),(-.05,.04),(.08,.17)):
    for i in range(46):
        tulipe(jardin,*P(9.1+semence.uniform(-.34,.34),semence.uniform(a0,a1)),0.,semence.choice((ROUGE,BLANC,JAUNE)),.2)
for i in range(420):                                      # daisies in the grass
    r, a = semence.choice((semence.uniform(39.6,41.8),semence.uniform(43.,47.4),semence.uniform(30.9,32.2))), semence.uniform(-.9,1.2)
    z = niveau(0.)-(4.1 if r < 36. else 5.3 if r < 42. else 6.5)
    if r < 36. or -.21 < a < .29 and r < 42.:
        continue
    bouton(jardin,*P(r,a),z+.02,.07,.05,semence.choice((BLANC,BLANC,JAUNE)))
jardin.flush('Terrace flowers • parvis')


# --- Trees -------------------------------------------------------------------------------
group('19  •  Arbres')
feuilles = Batch([foliage('Feuille '+h,h) for h in ('35522a','4a7134','638d3f','86ab4a','a9c25a','4f7443','8fae57','bccb72','fdf5f1','f7dfe5','efc4d2')])
branches, vert = city_parts(), Random(1095)
platane, tilleul, fleuri, rosé = (5,1,2,6,7), (0,1,2,3,4), (2,9,8,8,9), (2,10,9,10,9)


def rameau(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+vert.uniform(-.4,.4), vert.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*vert.uniform(.22,.36)
        feuilles.face([base,mid-t,tip,mid+t],vert.choice(shade[2:] if u > .15 else shade[:3]))
        for _ in range(2):
            q = p.lerp(tip,vert.uniform(.35,1.05))
            e = q+(out*.3+side*vert.choice((-.42,.42))+up*vert.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*vert.uniform(.12,.2)
            m = q.lerp(e,.6)+up*.05*r*leaf
            feuilles.face([q,m-w,e,m+w],vert.choice(shade[2:] if u > -.1 else shade[:3]))


def arbre(x, d, z, h, large=1., shade=platane, sprigs=30, n=12, leaf=.9):
    span = TreeSpan(x,d,z,feuilles,branches)
    branches.tube((x,d,z-.05),(x,d,z+.42*h),.03*h,'Bark',.017*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+vert.uniform(-.2,.2)
        w = large*h*.31*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.33+.53*t)
        if j%2 == 0:
            branches.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*vert.uniform(.16,.2)*(18/sprigs)**.36
        rameau(xyz(*c),k*large,k,shade,n,leaf)
    span.finish()


def bosquet(nom, breeze=.34):
    global branches
    branches.draw(nom+' • branches',0,0,0)
    branches = city_parts()
    ob = feuilles.flush(nom)
    if ob:
        ob['breeze'] = breeze


for r,a,h in ((17.4,-.585,2.8),(19.7,-.59,2.9),(22.,-.592,2.8),(24.3,-.592,2.7),(16.75,-.285,2.5),(18.4,.158,2.6),(20.9,.168,2.7),(23.5,.172,2.5)):
    arbre(*P(r,a),niveau(r),h)
bosquet('Plane trees')
for r,a,h in ((24.3,.565,2.2),(24.7,.69,2.3),(24.7,.8,2.3),(24.7,.91,2.3),(24.7,1.02,2.3),(29.85,-.455,2.3),(29.85,-.41,2.2),(29.85,.44,2.2),(29.85,.52,2.3),(29.85,1.24,2.3),(29.85,1.36,2.4),(29.85,1.48,2.3),(29.85,1.61,2.4),(29.85,1.74,2.3)):
    arbre(*P(r,a),-2.9,h,1.,tilleul,26,11)
for x,d,h in ((-10.6,.6,1.9),(-10.9,2.9,1.9),(.6,8.8,2.2),(1.7,6.8,2.1),(2.6,4.6,2.1),(3.1,2.2,2.),(3.3,-.2,1.9)):
    if plots.fits(x,d,.6,.6,0.):
        arbre(x,d,0.,h,.95,tilleul,24,11)
for r,a,h in ((9.1,-.7,1.6),(9.1,-.58,1.7),(9.1,-.46,1.6),(9.1,.3,1.6),(9.1,.41,1.7)):
    arbre(*P(r,a),0.,h,.95,tilleul,22,11)
for i in range(9):                                        # Place de Jaude, far below on the other side
    if i < 7:
        arbre(*P(24.2,-2.34-.066*i),-2.9,vert.uniform(1.6,1.9),1.,tilleul,14,8)
    arbre(*P(29.9,-2.32-.062*i),-2.9,vert.uniform(1.6,1.9),1.,tilleul,14,8)
    arbre(*P(20.4+1.6*(i%2),-2.42-.075*i),-2.88,vert.uniform(1.5,2.),1.05,tilleul,14,8)
bosquet('Lime trees')
for r in (11.3,15.7,20.1):                                 # green between the roofs
    for i in range(26):
        a = -1.7+.14*i+vert.uniform(-.04,.04)
        x, d = P(r,a)
        if -.62 < a < .24 or .24 < a < .56 and r > 12. or abs(x) > 23.+.12*(d+20.) or vert.random() < .35 or not plots.fits(x,d,.5,.5,0.):
            continue
        arbre(x,d,niveau(r),vert.uniform(2.3,3.2),.8,tilleul,20,10)
bosquet('Courtyard trees')
for r,a,h,ton in ((40.7,.312,2.3,fleuri),(40.5,.5,2.4,rosé),(40.8,.63,2.3,fleuri),(40.5,.79,2.4,rosé),(40.6,.95,2.4,fleuri),(40.6,-.255,2.3,rosé),(40.7,-.36,2.4,fleuri),(40.5,-.47,2.4,rosé),(40.6,-.6,2.4,fleuri),
                  (31.6,-.44,1.9,fleuri),(31.4,.655,1.9,rosé),(34.4,.72,2.1,fleuri),(34.4,.86,2.1,rosé),(34.4,-.56,2.1,rosé),(34.5,1.02,2.1,fleuri)):
    arbre(*P(r,a),-4.1 if r < 36. else -5.3,h,1.05,ton,28,11,.8)
bosquet('Orchard canopies',.24)
for r,a,h,ton in ((43.6,-.52,2.5,fleuri),(46.2,-.42,2.6,rosé),(43.7,-.33,2.4,fleuri),(46.3,-.22,2.6,fleuri),(43.6,-.13,2.1,rosé),(46.4,-.02,2.4,fleuri),(46.3,.24,2.4,rosé),(43.7,.34,2.3,fleuri),(46.3,.41,2.6,rosé),
                  (43.6,.52,2.5,fleuri),(46.3,.62,2.6,fleuri),(43.6,.74,2.5,rosé),(46.2,.86,2.6,fleuri)):
    arbre(*P(r,a),-6.5,h,1.05,ton,28,11,.8)
bosquet('Orchards',.24)


# --- People and light --------------------------------------------------------------------
group('20  •  Passants et lumières')
r_ = Random(1831)
habits = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
pas_ = []
for n,r0,r1,a0,a1,z in ((74,16.8,24.4,-.56,.15,None),(16,5.9,8.,-.72,.46,0.),(20,24.85,25.4,-.6,1.,-2.9),(16,29.55,29.95,-.55,.55,-2.9),(14,11.,11.6,-1.2,1.3,None),(14,15.4,16.,-1.2,1.3,None),
                        (14,32.7,33.2,-.4,.6,-4.1),(8,38.6,39.05,-.3,.5,-5.3),(5,44.5,45.,-.3,.4,-6.5),(4,37.,41.,.06,.075,-5.3),(3,30.75,31.2,.08,.12,-2.88)):
    for _ in range(n):
        r, a = r_.uniform(r0,r1), r_.uniform(a0,a1)
        x, d = P(r,a)
        if not plots.fits(x,d,.6,.6,0.) or r > 38. and abs(r-38.95) < .9 and abs(a-AXE) < .025:
            continue
        pas_.append((x,d,niveau(r) if z is None else z,r_.choice((1,2,2,3))))
for x,d in ((.8,7.4),(1.6,5.4),(1.2,3.2),(2.2,1.2),(.6,-.6),(-9.9,3.8),(-9.6,1.4),(-10.4,-.9)):
    if plots.fits(x,d,.5,.5,0.):
        pas_.append((x,d,0.,r_.choice((2,2,3))))
for _ in range(16):
    x, d = P(r_.uniform(25.2,29.2),r_.uniform(-2.93,-2.36))
    if hypot(x+8.9,d-29.4) > 1.9:
        pas_.append((x,d,-2.9,r_.choice((2,2,3))))
strollers('Clermontois',9,[(x,d,z+.01,n) for x,d,z,n in pas_],habits,.39,ground=lambda x,d,z: niveau(polaire(x,d)[0])+.01 if z > -2.95 else z)


def lanterne(p, x, d, z, h=1.2):
    """A cast-iron post with a glazed lantern."""
    lathe(p,x,d,[(z,.075),(z+.08,.07),(z+.14,.035),(z+h-.22,.024)],'Fonte',6)
    lathe(p,x,d,[(z+h-.22,.05),(z+h-.2,.055),(z+h,.095)],'Verre de lanterne',6)
    lathe(p,x,d,[(z+h,.115),(z+h+.03,.11),(z+h+.12,.03),(z+h+.18,.01)],'Fonte',6)


shader = surface('Verre de lanterne','f5e2bd',.35).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffc06a')
for frame,phase in moments:
    key(shader.inputs['Emission Strength'],'default_value',dict(night=5.,dusk=3.4,evening=1.,dawn=.8).get(phase,0.),frame)
p, feux = city_parts(), []
for r,angles_ in ((29.82,[-.53+.115*i for i in range(10) if i != 5]), (25.05,(-.56,-.43,.18,.3,.44,.62,.75,.87)), (22.4,(.1,)), (19.6,(-.33,)), (17.2,(.05,)), (24.5,(-.1,)), (22.2,(-.56,)),
                  (15.7,(-1.12,-.72,-.1,.3,.86,1.2)), (11.3,(-.98,-.55,-.05,.42,.9,1.3)), (8.,(-.6,-.18,.14,.42)), (33.3,(-.32,-.07,.27,.5)), (29.85,(1.18,1.3,1.42,1.55)), (39.1,(-.24,.0,.2,.42))):
    for a in angles_:
        feux.append((*P(r,a),-4.1 if 30.4 < r < 36.2 else -5.3 if r > 36.2 else niveau(r)))
feux += [(-9.6,6.,0.),(1.2,8.,0.),(2.,3.4,0.)]
for x,d,z in feux:
    lanterne(p,x,d,z)
p.draw('Lanternes',0,0,0)
for x,d,z in feux:
    lamp('Rue • lanterne',xyz(x,d,z+1.24),30. if z > -2.95 else 46.,.1,'ffc47c')
for r,a,z,watts in ((22.6,-.44,-1.9,26.),(22.6,-.2,-1.9,26.),(20.5,-.45,-1.9,22.),(17.9,-.13,-1.75,30.),(15.9,-.09,-1.55,20.)):
    lamp('Marché • guirlande',xyz(*P(r,a),z),watts,.35,'ffce8c')
lamp('Jardin • niche',xyz(*P(31.95,AXE),-3.2),14.,.12,'ffd09a')
for a in (-.15,-.05):
    lamp('Jardin • pergola',xyz(*P(31.9,a),-3.2),26.,.2,'ffd09a')
q = Repere(city_parts(),-4.55,1.25,0.,-.2)
for a in (-.365,.21):
    lamp('Cathédrale • projecteur',xyz(*P(8.4,a),1.3),185.,.6,'ffd9a8',xyz(*q.point(.4 if a > 0 else -.4,-1.2,3.4)))
for u,v,z,watts,cible in ((-5.4,2.6,1.2,170.,(-1.6,5.,4.4)),(5.,3.4,1.2,170.,(1.6,6.,4.4)),(-3.8,2.4,4.6,170.,(-1.6,8.4,7.4)),(4.4,2.4,4.6,170.,(1.6,8.4,7.4))):
    lamp('Cathédrale • projecteur',xyz(*q.point(u,v,z)),watts,.6,'ffd9a8',xyz(*q.point(*cible)))
q = Repere(city_parts(),4.55,-16.5,-2.9,-.22)
for u,v,z,watts,cible in ((-3.4,-5.4,1.3,70.,(-.4,-1.6,1.6)),(3.6,-5.2,1.3,70.,(.6,-1.6,1.6)),(-1.6,-1.2,3.,60.,(-.1,1.6,5.4)),(1.6,-1.2,3.,60.,(.1,1.6,5.4))):
    lamp('Notre-Dame-du-Port • projecteur',xyz(*q.point(u,v,z)),watts,.5,'ffe0b0',xyz(*q.point(*cible)))
for a in (-2.86,-2.68):
    lamp('Jaude • lanternes',xyz(*P(26.4,a),-1.5),70.,.5,'ffcf96')
lamp('Vercingétorix • projecteur',xyz(-10.8,25.6,-.9),150.,.4,'ffd9a8',xyz(-8.8,29.4,.9))

"""Brest. The castle above the harbour during the great festival of old sailing ships in July.

The camera hangs over the commercial port and looks west, bearing 265 degrees, so the evening sun stands on the right. From left to right in their
true order: Pointe des Espagnols on the Crozon peninsula (225), the narrows with the open Atlantic behind them and the lighthouse of Petit Minou on
their right shore (245), the naval harbour behind its breakwaters (268), the castle (278), the Tanguy tower (287) and the lift bridge of Recouvrance
(295). The full frame stands for some 75 degrees and distances shrink towards the horizon. Petit Minou is drawn nearer, Saint-Mathieu with its abbey
and its lighthouse is moved in, and the monument on the Cours Dajot (299) stands a little farther left than it should.

From this side the river Penfeld runs behind the castle and comes out on its left, so only a bend of it shows on the right, below the bridge. The
castle is turned some 30 degrees towards the sun, so that both its harbour front and its gate front show. Drawn from memory, without photographs:
towers, cliffs and roofs keep the known order, their heights are about 2.5:1. The ships, their colours, the quay in front and its fair are invented.
"""
from math import atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

import country_homes
from civic import tricolour
from city_kit import city_paving, city_parts
from country_homes import Frame
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pente, cible = 13., 2.3
aim_camera(xyz(0.,-focus*cos(radians(pente)),cible+focus*sin(radians(pente))),pente,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cible))

import backdrop as bd  # reads the camera

lens = bd.Lens()
ligne, bout, offing = .418, 134., 60.           # the line of the open sea in the frame and its depth. Beyond the offing the water is painted
quai, rempart = .5, 2.                          # height of all paving by the water, and of the castle's court
_mer = lens.recede(12.,0.,bout,ligne)
_niveaux = [_mer(.5*i) for i in range(400)]


def mer(d):
    """The surface of the sea: level in the harbour, then falling away towards the horizon."""
    if d <= 12.:
        return 0.
    i = min(398,int(2*d))
    return _niveaux[i]+(_niveaux[i+1]-_niveaux[i])*(2*d-i)


def petit(d):
    """How much smaller things are drawn beyond the castle."""
    return float(np.interp(d,(14.,40.,64.,130.),(1.,.74,.56,.36)))


def place(u, haut):
    """The place on the sea that shows at u and at this height in the frame."""
    lo, hi = -80., bout
    for _ in range(40):
        d = .5*(lo+hi)
        lo, hi = (d,hi) if lens.see(0.,d,mer(d))[1] > haut else (lo,d)
    return u/lens.scale(d,mer(d)), d


def ease(t):
    return np.clip(t,0.,1.)**2*(3.-2.*np.clip(t,0.,1.))


# --- Materials -------------------------------------------------------------------------------------

def appareil(name, clair, sombre, joint, h, long=2.1, part=.62, rude=.86, lichen=0., taches=.2):
    """Coursed stone or slate that turns with the wall, round towers and cones included."""
    g = bd._Graph(surface(name,clair,rude,texture=(sombre,(1.5,1.5,2.),.014)))
    geo = g.node('NewGeometry')
    here, n = geo.outputs['Position'], g.node('SeparateXYZ',geo.outputs['True Normal'])
    side = g.node('VectorMath',g.node('CombineXYZ',g.math('MULTIPLY',n.outputs[1],-1.),n.outputs[0]).outputs[0],operation='NORMALIZE').outputs[0]
    along = g.node('VectorMath',here,side,operation='DOT_PRODUCT').outputs['Value']
    z = g.node('SeparateXYZ',here).outputs[2]
    bond = g.node('TexBrick',g.node('CombineXYZ',along,z).outputs[0],color(clair),color(sombre),color(joint),1.,.05*h,.6,0.,long*h,h)
    base = g.bs.inputs['Base Color']
    out = g.blend(part,base.links[0].from_socket,bond.outputs[0])
    if lichen:
        # Golden lichen in patches, and dark streaks where the rain runs down.
        patch = g.node('MapRange',g.noise(.9,5.),.53,.68,0.,lichen).outputs[0]
        out = g.blend(patch,out,color('c99b46'))
    streak = g.node('MapRange',g.noise(1.,4.,(1.9,1.9,.32)),.34,.62,1.-taches,1.06).outputs[0]
    out = g.blend(1.,out,g.node('CombineXYZ',streak,streak,streak).outputs[0],'MULTIPLY')
    g.set(base,out)
    return name


appareil('Granit doré','d3bb8f','a38c69','73644e',.1,lichen=.5)
appareil('Granit gris','c2b9a8','98907f','6e675c',.09,lichen=.25)
appareil('Mur de quai','b3a78f','877d6b','5d564b',.17,1.9,.6,taches=.3)
appareil('Granit rose','e2c0a8','cfa78f','b48d78',.16,1.7,.4,taches=.1)
appareil('Ardoise','6f7c90','556176','374153',.075,1.5,.7,.52,taches=.12)
for name,tone,shade in (
        ('Granit taillé','e0cfaa','bda880'), ('Granit sombre','8b8171','645b4f'), ('Dalles','d6c9b3','b6a78f'), ('Pavés','b5a998','938676'), ('Gravier','dccaa3','c1ab81'), ('Enrobé','75767c','5a5b62'),
        ('Roche claire','bfa67d','96805e'), ('Roche','94836a','6c5e4b'), ('Roche sombre','6c6153','4b4239'), ('Roche mouillée','4a443d','2f2b28'), ('Enrochement','a1968a','726a61'),
        ('Lande','87a04b','647c35'), ('Gazon','83ab4e','618a38'), ('Béton','d5d0c6','b2ada3'), ('Béton gris','b2afa8','8c8a85'), ('Zinc','929ca6','707a85'), ('Bitume','85878b','66686d'),
        ('Pont','cba070','a87d50'), ('Bois','9c6b43','6f4a2d'), ('Ponton','c3ab8c','98836a'), ('Écorce','6d5a48','463a2e'), ('Vergue','dfa95a','b98139'), ('Mât clair','ecd9b2','cdb588'),
        ('Enduit blanc','f5f0e5','dbd3c4'), ('Enduit crème','f0e1c3','d6c098'), ('Enduit sable','e2cca6','c1a67b'), ('Enduit gris','cdcbc4','aaa7a0'), ('Enduit rose','e6bba2','c99579'), ('Enduit bleu','a9c4d2','85a5b6'), ('Enduit jaune','f0cd7f','d4aa57'),
        ('Paille','d9b964','b18f41'), ('Osier','b98a52','87602f')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Blanc','fbf8f0'), ('Crème','f3e6cb'), ('Noir','24262c'), ('Rouge','cf3431'), ('Brique','a8442f'), ('Bleu','2468ae'), ('Bleu clair','72b3d8'), ('Marine','20365f'), ('Jaune','f6c33c'), ('Ocre','e3a13c'), ('Orange','f0762a'),
        ('Vert','2c8559'), ('Turquoise','39aca6'), ('Rose','e2799a'), ('Violet','7f6bb5'), ('Peau','dca37c'), ('Peau brune','a36e4b'), ('Peau claire','efc09d'), ('Cheveux','3a2a22'), ('Blond','b5905c'), ('Caoutchouc','2b2b2f'),
        ('Carène','8d3b2e'), ('Ombre','3c342d'), ('Filet','2f6f74'), ('Cidre','c98a2e')):
    surface(name,tone,.55)
surface('Coque blanche','fbf7ec',.36,.05,('ece6d8',(1.1,1.1,3.),.004))
surface('Coque noire','23252c',.36,.05,('16181d',(1.1,1.1,3.),.004))
surface('Coque bleue','1f3f78',.36,.05,('16305f',(1.1,1.1,3.),.004))
surface('Coque verte','1f5f50',.36,.05,('164a3e',(1.1,1.1,3.),.004))
surface('Coque rouge','b43a2e',.38,.05,('8f2c23',(1.1,1.1,3.),.004))
surface('Gréement','4b3d34',.6)
surface('Fer','31363a',.42,.4)
surface('Acier','c9cfd1',.28,.6)
surface('Gris marine','a4b1b8',.5,.15,('8c9aa2',(2.2,2.2,2.6),.006))
surface('Gris pont','737f87',.55,.15,('5f6b73',(2.2,2.2,2.6),.006))
surface('Laiton','e2b04c',.3,.7)
surface('Verre','2c4454',.18,.3)
surface('Fanal','ffd79a',.32,glow=6.)
surface('Feu rouge','ff3b2d',.32,glow=6.)
surface('Feu vert','37e89b',.32,glow=6.)
surface('Lanterne de phare','ffe6ae',.3,glow=9.)
city_paving(material('Dalles'),.92,.62,radians(15.-36.))
city_paving(material('Pavés'),.4,.3,radians(15.-36.))
# Canvas lets some of the light through.
for name,tone,shade in (('Toile','faf4e6','ebe1cb'), ('Toile écrue','f1e2c2','dcc99f'), ('Toile ocre','dd9135','bf7424'), ('Toile rouge','c2412f','9f3022'), ('Toile brique','a94a2c','8a3920'), ('Toile bleue','2f7cbc','2263a0'), ('Toile jaune','efbd4a','d9a031')):
    foliage(name,tone,(shade,(.7,.7,3.2),.006))
for family,tones in (
        ('Tilleul',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Pin',('1f3a2a','2b4d32','3a6239','4e7841','668e49','84a653','a3bc64'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def lueur(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


vitres = []
for i,(base,shade,tint,gain) in enumerate((
        ('566f80','32485a','986549',.02), ('62747d','35404e','c78747',.05), ('4b6273','2b3442','ffc065',.6),
        ('4a4c54','23252c','ffbe73',1.6), ('57504c','2b2529','f0984a',1.25), ('615d5e','2b2c34','ffd292',2.))):
    vitres.append('Vitre %d'%i)
    surface(vitres[-1],base,.22,.2,(shade,(6.,6.,2.),.001))
    lueur(vitres[-1],tint,gain,(.4,.02,.2,.95,1.05))
for name,tone,shade in (('Vélum rouge','d4463d','b8362f'), ('Vélum bleu','3f86c4','2f6da8'), ('Vélum blanc','fbf5e6','eadfc8'), ('Vélum jaune','f3c24e','dba636'), ('Vélum vert','3f9b74','2f7d5c')):
    surface(name,tone,.8,texture=(shade,(2.,2.,2.),.006))
    lueur(name,{'Vélum rouge':'ff5a38','Vélum bleu':'5f9be0','Vélum blanc':'ffd9a0','Vélum jaune':'ffb640','Vélum vert':'58b487'}[name],.42 if name != 'Vélum bleu' else .3,(.12,.0,.05,.6,.8))


def vitre(rng, chaud=False):
    return vitres[rng.choice((0,1,2,3,3,4,5) if chaud else (0,0,0,1,1,1,2,3,4,5))]


# --- Building blocks -------------------------------------------------------------------------------

def panneau(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisme(f, loop, z0, z1, mat, dessus=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],dessus or mat)


def rond(f, niveaux, mat, n=8, phase=None, dessus=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in niveaux for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(niveaux)-1) for i in range(n)]
            +([tuple(range(n*len(niveaux)-n,n*len(niveaux)))] if dessus else []),mat)


def couronne(f, r0, r1, z0, z1, mat, n=24, x=0., d=0.):
    """A ring wall: outer face, inner face and top."""
    ring = [(cos(pi/n+2*pi*i/n),sin(pi/n+2*pi*i/n)) for i in range(n)]
    for (a,b),(p,q) in zip(ring,ring[1:]+ring[:1]):
        at = lambda r, u, v, z: (x+r*u,d+r*v,z)
        f.face([at(r1,a,b,z0),at(r1,p,q,z0),at(r1,p,q,z1),at(r1,a,b,z1)],mat)
        f.face([at(r0,p,q,z0),at(r0,a,b,z0),at(r0,a,b,z1),at(r0,p,q,z1)],mat)
        f.face([at(r1,a,b,z1),at(r1,p,q,z1),at(r0,p,q,z1),at(r0,a,b,z1)],mat)


def secteur(f, r0, r1, a0, a1, z0, z1, mat, k=2, x=0., d=0., sous=False):
    """A block cut from such a ring."""
    p = [(cos(a0+(a1-a0)*i/k),sin(a0+(a1-a0)*i/k)) for i in range(k+1)]
    loop = [(x+r1*u,d+r1*v) for u,v in p]+[(x+r0*u,d+r0*v) for u,v in p[::-1]]
    prisme(f,loop,z0,z1,mat)
    if sous:
        f.face([(*q,z0) for q in loop[::-1]],mat)


def tendu(a, b, t, creux=0.):
    """A point on a line that sags a little."""
    return tuple(p+(q-p)*t-(4.*creux*t*(1.-t) if i == 2 else 0.) for i,(p,q) in enumerate(zip(a,b)))


def toile(f, at, m, k, mat):
    """A sail given by at(u, t), u from the luff to the leech and t from the foot to the head. mat may depend on the strip."""
    points = [at(i/k,j/m) for j in range(m+1) for i in range(k+1)]
    for j in range(m):
        f.shape([points[j*(k+1)+i] for i in range(2*k+2)],[(i,i+1,k+2+i,k+1+i) for i in range(k)],mat(j,m) if callable(mat) else mat)


def lisses(*names):
    """Hand the objects with these names over with smooth shading, their points welded."""
    for name in names:
        part = country_homes._parts.pop(name,None)
        if not part or not part.faces:
            continue
        seen, where, points = {}, [], []
        for p in part.points:
            k = tuple(round(c,4) for c in p)
            if k not in seen:
                seen[k] = len(points)
                points.append(p)
            where.append(seen[k])
        mesh(name,points,[tuple(where[i] for i in face) for face in part.faces],list(part.materials),True,part.slots)


def drapeau(f, h, l, bandes=('Bleu','Blanc','Rouge'), droit=True, cap=-32., mat='Blanc'):
    """A flag on its pole. cap is the way the wind blows."""
    f.tube((0.,0.,0.),(0.,0.,h),.011+.006*h,mat,.008,n=5)
    q = f.p(0.,0.,.985*h)
    x, d = q.x*C-q.y*S, q.x*S+q.y*C
    if droit is None:
        gwenn_ha_du(x,d,q.z,l,radians(cap))
    else:
        tricolour('Drapeaux',x,d,q.z,l,bandes,radians(cap),vertical=droit)


def gwenn_ha_du(x, d, z, l, cap):
    """The Breton flag: nine stripes of black and white and a canton with ermine spots."""
    b, n, m = city_parts(), 14, 9
    def at(u, v):
        bat = .055*l*sin(7.*u+.6*v)*u
        return l*u*.97, bat, -.66*l*v-.09*l*u*u
    for j in range(m):
        for i in range(n):
            canton = j < 5 and i < 6
            b.add([at(i/n,(j+1)/m),at((i+1)/n,(j+1)/m),at((i+1)/n,j/m),at(i/n,j/m)],[(0,1,2,3)],'Blanc' if canton or j%2 else 'Noir')
    for r,c in ((0,3),(1,3),(2,3)):
        for i in range(c):
            u, v = .07+.13*i, .1+.155*r
            p = [at(u+a,v+e) for a,e in ((-.018,.045),(.018,.045),(.0,-.045))]
            b.add([(q[0],q[1]-.006,q[2]) for q in p],[(0,1,2)],'Noir')
    b.draw('Drapeaux',x,d,z,cap)['breeze'] = 1.


signaux = ('Rouge','Jaune','Bleu','Blanc','Rouge','Blanc','Jaune','Noir','Bleu','Jaune')


def pavois(f, points, rng, pas=.24, taille=.13, creux=.0):
    """Signal flags on a line through these points."""
    for a,b in zip(points,points[1:]):
        l = sqrt(sum((p-q)**2 for p,q in zip(a,b)))
        n = max(2,round(l/pas))
        f.line([tendu(a,b,i/6.,creux) for i in range(7)] if creux else [a,b],.0045,'Gréement',n=3)
        for i in range(n):
            t, w = (i+.5)/n, .5*taille/l
            p, q = tendu(a,b,t-w,creux), tendu(a,b,t+w,creux)
            s, e, kind = .8*taille, rng.uniform(-.04,.04), rng.randrange(4)
            one, two = rng.sample(signaux,2)
            low = [(c[0]+.02,c[1]+e,c[2]-s) for c in (p,q)]
            if kind == 0:
                f.face([low[0],low[1],q,p],one)
            elif kind == 1:
                mid = [tuple((g+h)*.5 for g,h in zip(*c)) for c in ((low[0],p),(low[1],q))]
                f.face([low[0],low[1],mid[1],mid[0]],one)
                f.face([mid[0],mid[1],q,p],two)
            else:
                mid = [tuple((g+h)*.5 for g,h in zip(*c)) for c in ((low[0],low[1]),(p,q))]
                f.face([low[0],mid[0],mid[1],p],one)
                f.face([mid[0],low[1],q,mid[1]],two)


# --- The castle ------------------------------------------------------------------------------------

# The outline of the walls as seen from outside, left to right: the bastion, the harbour front, the gate front and the river front.
bastion = [(-2.5,8.6),(-3.05,6.5),(-2.15,4.75),(-.8,4.95),(-.2,6.)]
madeleine, francaise, cesar, de_brest = (5.05,5.5), (7.55,12.2), (4.15,14.3), (.7,13.6)
portes = [(madeleine[0]+(francaise[0]-madeleine[0])*t+.22,madeleine[1]+(francaise[1]-madeleine[1])*t-.08) for t in (.33,.57)]


def meurtriere(f, x, d, r, a, z, h=.2, w=.045):
    """An arrow slit in a round tower, a being the way it looks."""
    g = f.child(x+r*cos(a),d+r*sin(a),0.,degrees(a)+90.)
    panneau(g,0.,-.004,z,w+.05,h+.06,'Granit taillé')
    panneau(g,0.,-.009,z,w,h,'Ombre')


def fenetre(f, x, z, w, h, rng, chaud=False, cadre='Granit taillé', d=0.):
    """A window in a wall that looks towards negative depth."""
    panneau(f,x,d-.004,z,w+.055,h+.06,cadre)
    panneau(f,x,d-.009,z,w,h,vitre(rng,chaud))
    f.box(x,d-.013,z,.012,.01,h,'Blanc')


def tour(f, x, d, r, z0, z1, *, fruit=.12, cordon=None, toit=None, fentes=(), n=26, mat='Granit doré'):
    """A round tower: battered foot, corbels under a parapet with merlons, and perhaps a low cone of slates behind it."""
    rond(f,[(z0-.4,r*(1.+1.3*fruit)),(z0+.45*(z1-z0),r),(z1-.18,r)],mat,n,dessus=False,x=x,d=d)
    if cordon:
        rond(f,[(cordon-.035,r-.01),(cordon-.025,r+.04),(cordon+.025,r+.04),(cordon+.035,r-.01)],'Granit taillé',n,dessus=False,x=x,d=d)
    m = round(2.*pi*r/.19)
    for i in range(m):
        a = 2.*pi*i/m
        secteur(f,r-.03,r+.1,a-1.05/m,a+1.05/m,z1-.2,z1,'Granit taillé',1,x,d,True)
    couronne(f,r-.02,r+.13,z1,z1+.15,'Granit gris',n,x,d)
    rond(f,[(z1-.01,r+.02),(z1+.03,r-.015)],'Gravier',n,x=x,d=d)
    k = round(2.*pi*r/.42)
    for i in range(k):
        a = 2.*pi*(i+.5)/k
        secteur(f,r-.02,r+.13,a-1.75/k,a+1.75/k,z1+.15,z1+.31,'Granit gris',2,x,d)
    if toit:
        rond(f,[(z1+.02,r-.2),(z1+.24,r-.2)],'Granit gris',n,dessus=False,x=x,d=d)
        rond(f,[(z1+.22,r-.24),(z1+.21,r-.1),(z1+.3,r-.15),(toit,.02)],'Ardoise',n,dessus=False,x=x,d=d)
        f.tube((x,d,toit-.06),(x,d,toit+.26),.016,'Zinc',.006,n=5)
        f.lump(x,d,toit+.04,.036,.036,.036,'Laiton',n=6)
    for a,z in fentes:
        meurtriere(f,x,d,r+.004,radians(a),z)


def courtine(f, a, b, z0, z1, *, ep=.46, fruit=.13, sol=rempart, pas=.42, plein=.24, canons=(), fentes=(), mat='Granit doré', cordon=.4):
    """A curtain wall from a to b, seen from outside from left to right."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child(a[0],a[1],0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    zc = z1-cordon
    n = max(1,round(l/1.6))
    for i in range(n):
        p, q = l*i/n, l*(i+1)/n
        g.face([(p,-fruit,z0-.4),(q,-fruit,z0-.4),(q,0.,zc),(p,0.,zc)],mat)
        g.face([(p,0.,zc),(q,0.,zc),(q,0.,z1),(p,0.,z1)],mat)
        g.face([(p,.13,z1),(q,.13,z1),(q,ep,z1),(p,ep,z1)],'Gravier')
        g.face([(q,ep,sol-.1),(p,ep,sol-.1),(p,ep,z1),(q,ep,z1)],mat)
    g.box(l*.5,-.012,zc,l,.09,.07,'Granit taillé')
    g.box(l*.5,.065,z1+.055,l,.13,.12,'Granit gris')
    m = max(2,round(l/pas))
    for i in range(m):
        g.box((i+.5)*l/m,.065,z1+.19,l/m*plein/.42,.13,.16,'Granit gris')
    for x,z in fentes:
        panneau(g,x,-.004,z,.095,.26,'Granit taillé')
        panneau(g,x,-.009,z,.045,.2,'Ombre')
    for x in canons:                               # square embrasures below the cordon, in the battered face
        z = zc-.24
        y = -fruit*(zc-z)/(zc-z0+.4)
        panneau(g,x,y-.02,z,.3,.24,'Granit taillé')
        panneau(g,x,y-.026,z,.2,.15,'Ombre')
    return g, l


def reechantillonne(points, pas):
    """Even points along a line, with the outward normals of a wall seen from left to right."""
    p = np.array(points,float)
    s = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(p,axis=0).T))))
    n = max(2,round(s[-1]/pas))
    t = np.linspace(0.,s[-1],n+1)
    q = np.stack([np.interp(t,s,p[:,i]) for i in (0,1)],1)
    for _ in range(3):                             # round the corners off
        q[1:-1] = .25*q[:-2]+.5*q[1:-1]+.25*q[2:]
    g = np.gradient(q,axis=0)
    g /= np.hypot(*g.T)[:,None]
    return t, q, np.stack((g[:,1],-g[:,0]),1)


def rocher(name, points, haut, bas, sortie, seed, *, rangs=11, pas=.17, herbe=.72, brume=None):
    """A cliff below a line: broken rock with ledges of turf, dark where the tide wets it.

    haut and bas are the heights of its top and foot, sortie the way it comes forward, all functions of the way along the line.
    """
    t, q, n = reechantillonne(points,pas)
    v = np.linspace(0.,1.,rangs+1)
    T, V = np.meshgrid(t,v,indexing='ij')
    top, low, out = (np.array([fn(a) for a in t]) if callable(fn) else np.full(len(t),float(fn)) for fn in (haut,bas,sortie))
    profil = np.interp(V,(0.,.1,.26,.38,.58,.7,.9,1.),(-.08,.03,.3,.36,.66,.72,1.,1.12))
    rough = bd._fractal(1.1*T,2.1*V,seed,4)*.55+bd._fractal(2.9*T,4.7*V,seed+3,3)*.3
    fend = np.abs(bd._noise(1.35*T+.6*V,.7*V,seed+5))
    O = out[:,None]*(profil+(rough-.34*np.exp(-(fend/.13)**2))*np.sin(pi*np.clip(V*1.02,0.,1.))**.6)
    Z = top[:,None]+(low-top)[:,None]*np.clip(V+.05*bd._fractal(1.9*T,3.1*V,seed+9,3)*np.sin(pi*V),0.,1.)
    X, D = q[:,0:1]+n[:,0:1]*O, q[:,1:2]+n[:,1:2]*O
    points, m = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),Z.ravel()),1).tolist()], rangs+1
    noms = ['Roche claire','Roche','Roche sombre','Roche mouillée','Lande']
    if brume:
        noms = [bd._matter(tone,brume,shade=.72,grain=2.4).name for tone in ('b9a17c','938468','6f6656','4c4740','87a04b')]
    grain = bd._fractal(1.6*T+1.5*V,3.*V,seed+15,4)
    faces, ids = [], []
    for i in range(len(t)-1):
        for j in range(rangs):
            a, b, c, e = (points[k] for k in (i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j))
            nz = (c-a).cross(e-b).normalized().z
            z = min(p.z for p in (a,b,c,e))
            g = grain[i,j]
            faces.append((i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j))
            ids.append(3 if z < mer(D[i,j])+.12+.1*g else 4 if nz > herbe+.3*g and j < rangs-2 else 0 if g > .12 else 2 if g < -.2 else 1)
    return mesh(name,points,faces,noms,False,ids)


def toit_en_croupe(f, w, l, z, h, mat='Ardoise', x=0., d=0., debord=.07):
    """A hipped roof over a w by l house, its eaves at z and its ridge h above them."""
    a, b = w*.5+debord, l*.5+debord
    r = max(.03,a-.85*b)
    v = [(x-a,d-b,z),(x+a,d-b,z),(x+a,d+b,z),(x-a,d+b,z),(x-r,d,z+h),(x+r,d,z+h)]
    f.shape(v,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],mat)
    f.shape(v[:4],[(3,2,1,0)],'Granit taillé')


def prefecture(f, w, l, etages, rng, *, mur='Enduit crème', haut=.46, z=0., lucarnes=6):
    """A long house in the court: pale walls, regular windows, slate roof with dormers and chimneys."""
    h = etages*haut+.12
    f.box(0.,0.,z+.5*h-.1,w,l,h+.2,mur)
    f.box(0.,0.,z+h-.02,w+.1,l+.1,.07,'Granit taillé')
    n = max(2,round(w/.42))
    for s in (-1,1):
        for e in range(etages):
            for i in range(n):
                fenetre(f.child(0.,-s*l*.5,0.,90.-90.*s),((i+.5)/n-.5)*w*.96,z+(e+.56)*haut,.15,.26,rng)
    for s in (-1,1):
        g = f.child(s*w*.5,0.,0.,90.*s)
        for e in range(etages):
            for i in (-.27,.27):
                fenetre(g,i*l,z+(e+.56)*haut,.15,.26,rng)
    t = .62*l
    toit_en_croupe(f,w,l,z+h,t)
    for i in range(lucarnes):
        x = ((i+.5)/lucarnes-.5)*(w-1.1*l)
        y, zz = -.31*l, z+h+.36*t
        f.box(x,y-.03,zz+.02,.17,.16,.24,mur)
        panneau(f,x,y-.114,zz+.02,.1,.15,vitre(rng,True))
        f.shape([(x-.12,y-.15,zz+.13),(x+.12,y-.15,zz+.13),(x+.12,y+.2,zz+.2),(x-.12,y+.2,zz+.2),(x,y-.15,zz+.24),(x,y+.24,zz+.26)],[(0,1,4),(1,2,5,4),(3,0,4,5)],'Ardoise')
    for x in (-.31,.02,.33):
        f.box(x*w,.05*l,z+h+t*.95,.24,.15,.5,'Granit gris')
        for i in (-1,1):
            f.tube((x*w+.06*i,.05*l,z+h+t*.95+.24),(x*w+.06*i,.05*l,z+h+t*.95+.36),.03,'Brique',n=6)


def chateau(rng):
    """The castle: bastion and keep above the sea on the left, the big round Madeleine at the near corner, the twin towers of the gate on the right."""
    f = Frame('Château')
    # Curtains first, the towers stand over their ends.
    courtine(f,bastion[0],bastion[1],1.,2.5,canons=(.7,1.5),pas=.6,plein=.3)
    courtine(f,bastion[1],bastion[2],.95,2.5,canons=(.6,1.4),pas=.6,plein=.3)
    courtine(f,bastion[2],bastion[3],.95,2.5,canons=(.7,),pas=.6,plein=.3)
    courtine(f,bastion[3],bastion[4],.95,2.5,pas=.6,plein=.3)
    for x,d in bastion[1:4]:                       # rounded quoins close the corners of the sloping walls
        rond(f,[(.8,.15),(2.1,.022)],'Granit taillé',14,x=x,d=d,dessus=False)
    prisme(f,[(-2.3,8.5),(-2.75,6.6),(-2.05,5.15),(-1.,5.3),(-.4,6.4),(-.1,8.)],2.,2.46,'Granit doré','Lande')
    g, l = courtine(f,bastion[4],madeleine,1.,3.05,fentes=[(.75+.62*i,2.25) for i in range(6)],canons=(1.2,2.6,3.9),ep=.55)
    for x in (.55,2.,3.35):                        # flat buttresses climb the harbour front
        g.shape([(x+o,y,z) for o in (-.13,.13) for y,z in ((-.32,.6),(-.045,2.42),(.05,2.5),(.05,.6))],[(0,4,5,1),(1,5,6,2),(3,0,1,2),(4,7,6,5)],'Granit gris')
    courtine(f,madeleine,portes[0],.4,2.95,fentes=[(1.,2.15),(1.5,2.15)])
    courtine(f,portes[1],francaise,.4,2.95,fentes=[(1.1,2.15),(1.8,2.15),(2.4,2.15)])
    courtine(f,francaise,cesar,.4,2.9)
    courtine(f,cesar,de_brest,1.,2.9)
    courtine(f,de_brest,(-1.9,11.2),1.,2.9)
    courtine(f,(-1.9,11.2),bastion[0],1.,2.7)
    # The gate between its twin towers.
    (a,b), (c,e) = portes
    way = degrees(atan2(e-b,c-a))
    g = f.child((a+c)*.5,(b+e)*.5,0.,way)
    g.box(0.,.2,2.2,1.2,.5,2.2,'Granit doré')
    g.box(0.,-.06,2.52,.86,.07,.09,'Granit taillé')
    arc = [(.21*cos(pi*i/8),1.62+.21*sin(pi*i/8)) for i in range(9)]
    g.face([(-.21,-.056,.95),(.21,-.056,.95)]+[(x,-.056,z) for x,z in arc],'Ombre')
    for (x,z),(p,q) in zip(arc,arc[1:]):
        g.face([(p,-.06,q),(1.28*p,-.06,1.62+1.28*(q-1.62)),(1.28*x,-.06,1.62+1.28*(z-1.62)),(x,-.06,z)],'Granit taillé')
    panneau(g,0.,-.056,2.14,.3,.26,'Granit taillé')
    panneau(g,0.,-.061,2.14,.22,.18,'Bleu')
    g.box(0.,.1,3.36,1.25,.13,.12,'Granit gris')
    for x in (-.4,0.,.4):
        g.box(x,.1,3.5,.2,.13,.16,'Granit gris')
    for x,d in portes:
        tour(f,x,d,.62,.4,3.42,toit=4.45,cordon=2.36,fentes=[(k,1.9) for k in (-150.,-95.,-45.)]+[(k,2.86) for k in (-125.,-70.,-15.)])
    tour(f,*madeleine,.98,.95,3.5,cordon=2.4,n=32,fentes=[(k,2.9) for k in (-165.,-128.,-92.,-55.,-18.)]+[(k,1.95) for k in (-146.,-110.,-73.,-36.)])
    tour(f,*francaise,.72,.4,3.45,cordon=2.3,fentes=[(k,2.75) for k in (-130.,-80.,-30.)])
    tour(f,*cesar,.8,1.,4.05,toit=5.3,cordon=2.9,fentes=[(k,3.4) for k in (-140.,-90.,-40.)])
    tour(f,*de_brest,.62,1.,3.75,cordon=2.8,fentes=[(k,3.2) for k in (-120.,-60.)])
    # The keep: three towers round a tall block.
    donjon = [(-1.85,8.1),(.55,7.65),(1.05,9.7),(-.1,11.1),(-1.85,10.4)]
    prisme(f,donjon,1.4,4.35,'Granit doré','Gravier')
    for a,b in zip(donjon,donjon[1:]+donjon[:1]):
        l = hypot(b[0]-a[0],b[1]-a[1])
        g = f.child(a[0],a[1],0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        g.box(l*.5,-.05,4.31,l,.14,.13,'Granit taillé')
        m = round(l/.4)
        for i in range(m):
            g.box((i+.5)*l/m,-.05,4.46,.22,.13,.18,'Granit gris')
        if l > 1.9:
            for x in (.38,.62):
                fenetre(g,x*l,3.5,.13,.26,rng,True)
                fenetre(g,x*l,2.75,.13,.26,rng)
    tour(f,-1.8,8.9,.8,1.1,4.95,cordon=3.4,fentes=[(k,4.2) for k in (-165.,-115.,-65.)]+[(k,3.) for k in (-140.,-90.)])
    tour(f,.55,8.35,.98,1.2,4.75,toit=6.,cordon=3.3,n=32,fentes=[(k,4.05) for k in (-150.,-110.,-70.,-30.)]+[(k,2.8) for k in (-130.,-90.,-50.)])
    tour(f,-.55,10.75,.86,1.5,5.95,cordon=4.4,n=30,fentes=[(k,5.2) for k in (-140.,-90.,-40.)])
    # The harbour watch on the highest tower: a glazed lookout and a signal mast.
    rond(f,[(5.95,.36),(6.2,.36)],'Enduit blanc',10,x=-.55,d=10.75)
    rond(f,[(6.2,.33),(6.42,.37)],'Verre',10,x=-.55,d=10.75)
    rond(f,[(6.42,.43),(6.48,.43)],'Blanc',10,x=-.55,d=10.75)
    f.tube((-.55,10.75,6.48),(-.55,10.75,7.25),.022,'Blanc',.01,n=5)
    f.tube((-.8,10.75,6.98),(-.3,10.75,6.98),.009,'Blanc',n=4)
    f.lump(-.55,10.75,7.27,.03,.03,.03,'Feu rouge',n=6)
    # A stone sentry box on the point of the bastion.
    x, d = bastion[2]
    rond(f,[(2.02,.02),(2.3,.15),(2.36,.19),(2.85,.19)],'Granit taillé',10,x=x-.02,d=d-.02)
    rond(f,[(2.85,.23),(2.93,.21),(3.04,.12),(3.1,.02)],'Granit gris',10,x=x-.02,d=d-.02)
    meurtriere(f,x-.02,d-.02,.195,radians(-80.),2.62,.12,.035)
    # The court with its houses.
    k = Frame('Open forum')
    k.face([(*p,rempart) for p in ((-.1,6.3),(4.9,5.8),(7.3,12.),(4.1,14.),(.8,13.4),(-1.7,11.),(-2.2,8.6))],'Gravier')
    maison = Frame('Préfecture maritime',3.,10.6,rempart,7.)
    prefecture(maison,4.3,1.05,4,rng)
    aile = Frame('Préfecture maritime',5.95,11.2,rempart,72.)
    prefecture(aile,1.9,.86,3,rng,mur='Enduit gris',lucarnes=2)
    corps = Frame('Préfecture maritime',2.95,6.75,rempart,1.)
    prefecture(corps,2.5,.7,2,rng,mur='Enduit blanc',haut=.4,lucarnes=3)
    v = Frame('Château • gazons')
    for loop in ([(1.7,7.6),(4.5,7.4),(4.7,8.6),(1.85,8.9)],):
        v.face([(*p,rempart+.012) for p in loop],'Gazon')
    mat = Frame('Château • mâts',4.1,8.1,rempart)
    drapeau(mat,2.9,1.05)
    for x,d,z,l,bandes in ((madeleine[0],madeleine[1],3.5,.72,None),(-1.8,8.9,4.95,.72,True)):
        drapeau(Frame('Château • mâts',x,d,z),1.15,l,droit=bandes)
    for x,d,h in ((2.1,8.2,.95),(4.5,8.05,.85),(2.7,8.7,.8),(5.4,9.4,.9),(5.1,8.6,.75),(1.6,12.2,.8),(6.4,10.6,.7)):
        arbre(Frame('Écorce',x,d,rempart),h,.46*h,rng,7,name='Crown clusters • Château')
    gens('Château • visiteurs',[(rng.uniform(1.5,5.2),rng.uniform(7.3,9.3),rempart,rng.choice((1,2,2))) for _ in range(9)]
         +[(x+.02,d,z+.03,1) for x,d,z in ((4.8,5.2,3.5),(5.4,5.6,3.5),(-.2,8.2,4.75),(2.2,5.95,3.05),(3.4,5.85,3.05),(-1.5,5.6,2.46),(-1.2,6.2,2.46),(-2.,6.4,2.46))],rng,.27)
    # Floodlights from the foot of the rock.
    for x,d,z,u,v,w,watts in ((-3.6,3.1,.8,-2.,6.,2.3,16.),(.2,2.7,.8,.4,8.2,3.6,36.),(3.,2.9,.8,3.,6.,2.6,22.),(5.9,2.9,.8,5.2,5.4,3.,24.),(8.9,7.8,1.2,6.6,8.8,2.8,24.),(1.9,6.6,3.3,.7,8.4,4.6,18.),(-1.,6.4,2.7,-1.4,8.9,4.2,16.),(-.75,8.75,4.75,-.55,10.7,5.6,9.)):
        f.light('Château • projecteurs',(x,d,z),watts,.18,'ffd9a2',(u,v,w))


def falaise(rng):
    """The rock under the castle, from the river round the bastion to the slope before the gate."""
    foot = [(-1.6,11.6),(-2.55,9.),(-3.1,6.5),(-2.2,4.65),(-.8,4.85),(-.1,5.8),(1.,5.86),(4.1,5.58),(4.6,4.62),(5.5,4.52),(6.1,5.3),(6.5,6.6)]
    whole = float(reechantillonne(foot,.17)[0][-1])
    rocher('Rocher du château',foot,lambda t: 1.62 if t < whole-3.2 else 1.62-.72*(t-whole+3.2)/3.2,lambda t: -.35 if t < 4.6 else -.35+.8*ease((t-4.6)/1.6),
           lambda t: float(np.interp(t,(0.,3.,6.5,9.,12.5,14.,15.5,whole),(1.,1.1,1.1,1.05,.95,.9,.9,.6))),21,rangs=15,pas=.13,herbe=.86)
    mata = Frame('Château • lande')
    for i in range(34):                            # broom and heather at the foot of the walls
        x, d, z = rng.choice(((rng.uniform(-3.2,-1.),rng.uniform(4.1,4.5),1.5),(rng.uniform(-.4,3.8),rng.uniform(5.3,5.6),1.52),(rng.uniform(-3.6,-3.2),rng.uniform(6.,8.4),1.45)))
        r = rng.uniform(.07,.13)
        mata.lump(x,d,z-.1,r,r,.7*r,rng.choice(('Lande','Lande','Gazon','Jaune' if i%6 == 0 else 'Lande')),rng,n=6)


# --- People, trees and street furniture ------------------------------------------------------------

habits = ('Rouge','Bleu','Marine','Blanc','Jaune','Turquoise','Bleu clair','Orange','Crème','Blanc','Marine','Rose','Vert')


def personne(f, rng, h=.5, assis=False, habit=None, jambes=None):
    """Somebody standing, walking or sitting, about 60 faces."""
    h *= rng.uniform(.9,1.08)
    tissu, bas = habit or rng.choice(habits), jambes or rng.choice(('Marine','Marine','Crème','Noir','Bleu','Osier'))
    peau, pas = rng.choice(('Peau','Peau','Peau claire','Peau brune')), rng.uniform(.02,.1)*h
    low = 0.
    if assis:
        low = -.2*h
        for s in (-1,1):
            f.line([(s*.055*h,0.,.27*h),(s*.06*h,-.21*h,.27*h),(s*.06*h,-.24*h,.03*h)],.045*h,bas,n=4)
    else:
        for s in (-1,1):
            f.tube((s*.05*h,s*pas,0.),(s*.045*h,0.,.46*h),.042*h,bas,.055*h,n=4)
    for s in (-1,1):
        f.tube((s*.11*h,0.,.77*h+low),(s*.15*h,-s*pas-.04*h,.48*h+low),.03*h,tissu if rng.random() < .5 else peau,n=3)
    f.tube((0.,0.,.42*h+low),(0.,0.,.81*h+low),.1*h,tissu,.12*h,n=6)
    f.lump(0.,0.,.91*h+low,.066*h,.07*h,.085*h,peau,n=6,bands=2)
    f.tube((0.,.01*h,.93*h+low),(0.,.01*h,1.01*h+low),.076*h,rng.choice(('Cheveux','Cheveux','Blond','Paille','Blanc','Osier')),.045*h,n=6)


def gens(name, spots, rng, h=.5):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2.*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.62*h
            personne(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def arbre(f, h, r, rng, count=9, family='Tilleul', name='Crown clusters • Tilleuls'):
    """A full broadleaf crown, dark below and pale at the top, on a short trunk."""
    f.tube((0.,0.,-.05),(.02*h,0.,h*.6),.045*h**.7,'Écorce',.026*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        t = (i+.5)/count
        a = 2.39996*i+.7*rng.random()
        q = .74*r*sqrt(max(.03,1.-(2.*t-.9)**2))*rng.uniform(.82,1.1)
        s = r*rng.uniform(.46,.6)*(1.-.2*t)*(11./count)**.24
        crown.spray(q*cos(a),q*sin(a),h*(.36+.5*t),s,s,.86*s,'%s %d'%(family,min(6,max(2,2+round(2.8*t)+rng.randint(0,1)))),rng,n=6)
    crown.finish_crown(first)


def pin(f, h, rng, name='Crown clusters • Pins'):
    """A sea pine: a leaning trunk below flat tufts."""
    lean = rng.uniform(.06,.16)*h
    f.line([(0.,0.,-.05),(.3*lean,0.,.4*h),(lean,0.,.8*h)],.03*h,'Écorce',n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(6):
        a = 2.4*i+rng.random()
        q, s = .2*h*sqrt((i+.2)/6), h*rng.uniform(.18,.25)
        crown.spray(lean+q*cos(a),q*sin(a),h*(.98-.05*i),s,s,.45*s,'Pin %d'%rng.randint(2,4),rng,n=6)
    crown.finish_crown(first)


def lampadaire(f, h=1.7, watts=0.):
    """A lamp of the quays: a slim mast with two globes."""
    f.tube((0.,0.,0.),(0.,0.,.12*h),.05*h**.5,'Fer',.034*h**.5,n=8)
    f.tube((0.,0.,.1*h),(0.,0.,.94*h),.022*h**.5,'Fer',.016*h**.5,n=6)
    f.tube((-.17*h,0.,.94*h),(.17*h,0.,.94*h),.012*h**.5,'Fer',n=4)
    for s in (-1,1):
        f.lump(s*.17*h,0.,h,.05*h**.7,.05*h**.7,.055*h**.7,'Fanal',n=8,bands=4)
    if watts:
        f.light('Lampadaires',(0.,-.08,.92*h),watts,.12,'ffc987')


def banc(f, w=.8):
    f.box(0.,0.,.17,w,.2,.035,'Bois')
    f.box(0.,.12,.31,w,.03,.13,'Bois')
    for s in (-1,1):
        f.box(s*w*.38,.02,.08,.04,.2,.15,'Fer')


def voiture(f, l, teinte):
    """A small car along the x axis."""
    b = .44*l
    prisme(f,[(-.5*l,-.45*b),(.44*l,-.45*b),(.5*l,-.3*b),(.5*l,.3*b),(.44*l,.45*b),(-.5*l,.45*b)],.1*l,.22*l,teinte)
    low, up = [(-.42*l,-.42*b),(.22*l,-.42*b),(.22*l,.42*b),(-.42*l,.42*b)], [(-.34*l,-.34*b),(.05*l,-.34*b),(.05*l,.34*b),(-.34*l,.34*b)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],.36*l),(*up[i],.36*l)],'Verre')
    f.face([(*p,.36*l) for p in up],teinte)
    for x in (-.3,.3):
        for s in (-1,1):
            f.tube((x*l,s*.39*b,.085*l),(x*l,s*.47*b,.085*l),.085*l,'Caoutchouc',n=8)


# --- Quays -----------------------------------------------------------------------------------------

pres_du_bord = [(-27.,-59.5),(-2.8,-53.),(-2.3,-49.6),(9.8,-46.4),(10.4,-44.2),(30.,-39.)]            # the edge of the quay in front, left to right
pied_du_chateau = [(-4.3,4.6),(-4.3,2.5),(9.6,2.5),(9.6,-7.6),(30.,-10.4)]                              # the quay below the castle and the one of the commercial port


def bord_de_quai(line, z=quai, bas=-.7, bouees=True):
    """The wall of a quay whose water lies on the right of the way, with a coping, fenders and ladders."""
    f, k = Frame('Murs de quai'), Frame('Quay coping')
    land = [((b-e)/hypot(c-a,e-b),(c-a)/hypot(c-a,e-b)) for (a,b),(c,e) in zip(line,line[1:])]
    onglet = []                                    # the coping is mitred where two stretches meet
    for (p,q),(u,v) in zip(land[:1]+land,land+land[-1:]):
        r = .26/max(.4,1.+p*u+q*v)
        onglet.append((r*(p+u),r*(q+v)))
    for (a,b),(c,e),(p,q),(u,v) in zip(line,line[1:],onglet,onglet[1:]):
        n = hypot(c-a,e-b)
        s, t = (e-b)/n, (a-c)/n                    # towards the water
        f.face([(a,b,bas),(c,e,bas),(c,e,z-.1),(a,b,z-.1)],'Mur de quai')
        k.face([(a,b,z-.1),(c,e,z-.1),(c,e,z+.035),(a,b,z+.035)],'Granit taillé')
        k.face([(a,b,z+.035),(c,e,z+.035),(c+u,e+v,z+.035),(a+p,b+q,z+.035)],'Granit taillé')
        if bouees:
            for i in range(int(n/1.5)):
                x, d = a+(c-a)*(i+.5)*1.5/n, b+(e-b)*(i+.5)*1.5/n
                g = f.child(x,d,0.,degrees(atan2(e-b,c-a)))
                if i%5 == 2:
                    for o in (-.07,.07):
                        g.tube((o,-.03,-.3),(o,-.03,z-.1),.012,'Fer',n=4)
                    for j in range(5):
                        g.tube((-.07,-.03,-.1+.11*j),(.07,-.03,-.1+.11*j),.009,'Fer',n=3)
                else:
                    g.box(0.,-.05,.12,.11,.1,.5,'Caoutchouc')


def bitte(f, x, d, z=quai+.03, k=1.):
    rond(f,[(z,.075*k),(z+.11*k,.05*k),(z+.12*k,.085*k),(z+.17*k,.07*k)],'Fer',8,x=x,d=d)


def sols():
    """All paving that lies at the height of the quays."""
    f = Frame('Open forum')
    near = [(-30.,-78.),(33.,-78.),(33.,-38.2)]+pres_du_bord[::-1][1:]+[(-30.,-60.3)]
    f.face([(*p,quai) for p in near],'Dalles')
    port = [(-4.3,2.5),(9.6,2.5),(9.6,-7.6),(33.,-10.8),(33.,5.2),(12.4,5.2),(12.5,8.4),(8.9,9.8),(8.2,13.2),(7.2,13.),(7.,9.),(5.,4.7),(.2,5.6),(-1.,4.8),(-2.4,4.6),(-3.1,5.2),(-4.3,4.6)]
    f.face([(*p,quai) for p in port],'Pavés')
    bord_de_quai(pres_du_bord[::-1])
    bord_de_quai(pied_du_chateau)
    bord_de_quai([(12.5,8.4),(8.9,9.8),(8.2,13.2)],bouees=False)


def quai_du_chateau(rng):
    """The quay at the foot of the rock: a road, cars, terraces and lamps."""
    f = Frame('Road bed')
    f.face([(x,d,quai+.012) for x,d in ((-3.,3.55),(6.4,3.55),(6.4,4.15),(-3.,4.15))],'Enrobé')
    cars = Frame('Quai • voitures')
    for i,x in enumerate((-2.3,-.7,1.6,2.3,4.6,5.9)):
        voiture(cars.child(x,3.72+.27*(i%2),quai+.015,180.*(i%2)),.52,rng.choice(('Rouge','Blanc','Bleu','Marine','Jaune','Crème')))
    lamps = Frame('Quai • lampadaires')
    for i in range(8):
        x = -3.7+1.72*i
        lampadaire(lamps.child(x,2.86,quai),1.15,5. if i%2 else 0.)
    b = Frame('Quai • terrasses')
    for i,x in enumerate((-1.9,-1.2,.6,1.3,2.,3.9,4.6,7.2,7.9,8.6)):
        y = 3.14+.1*(i%3)
        b.tube((x,y,quai),(x,y,quai+.42),.012,'Blanc',n=4)
        rond(b.child(x,y,quai),[(.36,.27),(.37,.265),(.5,.02)],('Vélum rouge','Vélum blanc','Vélum bleu','Vélum jaune')[i%4],8)
        b.tube((x,y,quai+.17),(x,y,quai+.19),.12,'Bois',n=8)
    gens('Quai • promeneurs',[(rng.uniform(-3.9,9.2),rng.uniform(2.75,3.3),quai+.01,rng.choice((1,2,2,3))) for _ in range(26)],rng,.3)


# --- Hulls and sails -------------------------------------------------------------------------------

vent = radians(-52.)                            # the wind comes over the land from the west and blows towards the viewer's right


class Coque:
    """The lines of a hull: l long, b wide, h the height of the rail amidships. x points to the bow, v runs from stern to stem."""
    def __init__(self, l, b, h, *, avant=.55, arriere=.3, elan=.07, voute=.05, tableau=0., proue=1.9, poupe=2.4, creux=.35):
        self.l, self.b, self.h = l, b, h
        self.avant, self.arriere, self.elan, self.voute, self.tableau, self.proue, self.poupe, self.creux = avant, arriere, elan, voute, tableau, proue, poupe, creux

    def bord(self, v):
        """The sheer of the rail."""
        return self.h*(1.+self.avant*max(0.,(v-.45)/.55)**2+self.arriere*max(0.,(.45-v)/.45)**2)

    def flanc(self, v, z):
        """A point on the planks, z above the water."""
        h = min(1.,max(0.,z/self.bord(v)))
        aft, stem = -self.l*(.5+self.voute*h**.7), self.l*(.5+self.elan*h**1.4)
        if v < .45:
            t = (.45-v)/.45
            s = 1.-(1.-self.tableau*h**.5)*t**(self.poupe+1.4*h)
        else:
            t = max(0.,(v-.52)/.48)
            s = max(0.,1.-t**(self.proue+.9*h))**(1./(.95+.3*h))
        s = max(0.,s)
        return aft+(stem-aft)*v, .5*self.b*(.9+.1*h)*s*(1.+.35*min(0.,z)/self.creux), z

    def draw(self, f, bandes, *, n=22, pont='Pont', pavoi=.0, dedans='Crème', lisse=None, poli=False):
        """Strakes in bands of (upper edge as a share of the freeboard, colour), the deck and the inside of the bulwark."""
        parts = [0.]+[p for p,_ in bandes]
        def niveau(v, j):
            return -self.creux if j == 0 else self.bord(v)*parts[j-1]
        fond = bandes[0][1]
        teintes = [fond]+[t for _,t in bandes]
        planks = f.child(name='Coques • bordés') if poli else f
        for s in (-1,1):
            rows = [[(lambda q: (q[0],s*(q[1]+.0004),q[2]))(self.flanc(i/n,niveau(i/n,j))) for j in range(len(parts)+1)] for i in range(n+1)]
            for a,b in zip(rows,rows[1:]):
                for j in range(len(parts)):
                    quad = [a[j],b[j],b[j+1],a[j+1]]
                    planks.face(quad if s < 0 else quad[::-1],teintes[j])
        if self.tableau:
            left = [self.flanc(0.,niveau(0.,j)) for j in range(len(parts)+1)]
            f.face([(x,y,z) for x,y,z in left]+[(x,-y,z) for x,y,z in left[::-1]],bandes[-2 if len(bandes) > 1 else -1][1])
        creux = pavoi*self.h
        rail = [self.flanc(i/n,self.bord(i/n)) for i in range(n+1)]
        for i in range(n):
            (x,y,z), (p,q,r) = rail[i], rail[i+1]
            y2, q2 = max(0.,y-.03*self.b), max(0.,q-.03*self.b)
            if pavoi:
                a, b = self.flanc(i/n,z-creux), self.flanc((i+1)/n,r-creux)
                ya, yb = max(0.,a[1]-.03*self.b), max(0.,b[1]-.03*self.b)
                f.face([(a[0],-ya,z-creux),(b[0],-yb,r-creux),(b[0],yb,r-creux),(a[0],ya,z-creux)],pont)
                for s in (-1,1):
                    f.face([(a[0],s*ya,z-creux),(b[0],s*yb,r-creux),(p,s*q2,r),(x,s*y2,z)][::-s],dedans)
                    f.face([(x,s*y,z),(p,s*q,r),(p,s*q2,r),(x,s*y2,z)][::-s],lisse or bandes[-1][1])
            else:
                f.face([(x,-y,z-.01),(p,-q,r-.01),(p,q,r-.01),(x,y,z-.01)],pont)


def carree(f, haut, bas, normale, creux, mat, m=7, k=8):
    """A square sail between two yards given as (left end, right end). normale is the way it fills."""
    (a,b), (c,e) = haut, bas
    def at(u, t):
        low, up = [p+(q-p)*u for p,q in zip(c,e)], [p+(q-p)*u for p,q in zip(a,b)]
        w = sin(pi*t**.8)*(.55+.45*sin(pi*u))+.12*sin(pi*u)*(1.-t)
        rise = .1*(low[2]-up[2])*-1.*sin(pi*u)*(1.-t)**2
        return tuple(low[i]+(up[i]-low[i])*t+creux*w*normale[i] for i in range(2))+(low[2]+(up[2]-low[2])*t+rise,)
    toile(f,at,m,k,mat)


def triangle(f, amure, ecoute, tete, creux, mat, m=8, k=5, rond_=.03):
    """A jib or staysail: tack, clew and head, creux is the vector of its belly."""
    def at(u, t):
        q = sin(pi*u**.85)*(1.-t)**.7*(.4+.6*min(1.,2.6*t+.25))
        p = [amure[i]+(ecoute[i]-amure[i])*u*(1.-t)+(tete[i]-amure[i])*t for i in range(3)]
        return p[0]+creux[0]*q,p[1]+creux[1]*q,p[2]+creux[2]*q-rond_*abs(ecoute[0]-amure[0])*sin(pi*u)*(1.-t)
    toile(f,at,m,k,mat)


def aurique(f, amure, ecoute, pic, gorge, creux, mat, m=8, k=6):
    """A sail with four corners between boom and gaff: tack, clew, peak and throat."""
    def at(u, t):
        q = sin(pi*u**.8)*(.35+.65*sin(pi*(.12+.8*t)))
        p = [(amure[i]*(1.-u)+ecoute[i]*u)*(1.-t)+(gorge[i]*(1.-u)+pic[i]*u)*t for i in range(3)]
        return tuple(p[i]+creux[i]*q for i in range(3))
    toile(f,at,m,k,mat)


def haubans(f, k, pied, tete, n, pas, r, mat='Gréement', echelons=8):
    """Shrouds from the rail to a mast top, with ratlines."""
    low = [tuple(p+(-i*pas if c == 0 else 0.) for c,p in enumerate(pied)) for i in range(n)]
    for q in low:
        f.tube(q,tete,r,mat,n=3)
    for i in range(1,echelons+1):
        t = i/(echelons+1.4)
        f.tube(*[tuple(q[c]+(tete[c]-q[c])*t for c in range(3)) for q in (low[0],low[-1])],.55*r,mat,n=3)


def trois_mats_barque(f, k, rng, *, bandes, ecusson='Laiton', voiles='Toile', dehors=True, detail=True, brasse=42., cote=-1.):
    """A three-masted barque, bow towards +x: square sails on two masts, fore-and-aft sails on the third.

    Measures in metres of the ship, k scales them. brasse is the turn of the yards in degrees, cote the side to which the sails fill, 1 to port.
    """
    def p(*v):
        return tuple(k*c for c in v)
    def bout_(a, b, r, mat='Gréement', end=None, n=3):
        f.tube(p(*a),p(*b),k*r,mat,None if end is None else k*end,n)
    lignes = Coque(46.*k,8.6*k,3.3*k,avant=.75,arriere=.42,elan=.075,voute=.085,tableau=.0,proue=2.3,poupe=2.9,creux=1.3*k)
    lignes.draw(f,bandes,n=34 if detail else 20,pavoi=.32,dedans='Crème',lisse='Vergue',poli=True)
    def pont(x):
        return lignes.bord(min(1.,max(0.,(x+25.)/51.)))/k-.32*3.3
    def rail(x):
        return lignes.bord(min(1.,max(0.,(x+25.)/51.)))/k
    # Deckhouses, boats, hatches, the wheel.
    for x,w,l,h in ((9.4,3.,4.4,2.1),(-4.6,3.4,6.6,2.2),(-15.6,3.,4.4,1.9)):
        z = pont(x)
        f.box(*p(x,0.,z+h*.5),*p(l,w,h),'Vergue')
        f.box(*p(x,0.,z+h+.08),*p(l+.5,w+.5,.18),'Blanc')
        for s in (-1,1):
            g = f.child(k*x,s*k*w*.5,0.,90.+90.*s)
            n = round(l/1.4)
            for i in range(n):
                panneau(g,k*((i+.5)/n-.5)*l*.92,-.004,k*(z+.62*h),k*.62,k*.6,vitre(rng,True))
    if detail:
        for x,y in ((-4.6,2.7),(9.4,2.5)):
            for s in (-1,1):
                Coque(4.6*k,1.5*k,.8*k,avant=.4,arriere=.4,creux=.5*k).draw(f.child(*p(x,s*y,pont(x)+2.3)),[(1.,'Vergue')],n=8,pont='Bois')
        f.box(*p(3.,0.,pont(3.)+.4),*p(3.2,2.4,.8),'Bois')
        roue = [p(-20.,.95*cos(i*pi/5),pont(-20.)+1.2+.95*sin(i*pi/5)) for i in range(10)]
        f.line(roue+roue[:1],k*.08,'Bois',n=4)
    # Bowsprit.
    a, tip = (23.5,0.,rail(24.)-.5), (34.5,0.,rail(24.)+3.1)
    bout_(a,tip,.34,'Vergue',.14,8)
    def beaupre(t):
        return tuple(a[i]+(tip[i]-a[i])*t for i in range(3))
    q = beaupre(.52)
    martingale = q[0]-.3,0.,q[2]-2.6
    bout_(q,martingale,.09,'Blanc',n=4)
    for t in (.52,.98):
        bout_(beaupre(t),martingale,.05)
    bout_(martingale,(23.6,0.,1.4),.05)
    f.lump(*p(24.4,0.,rail(24.)-.9),k*.75,k*.34,k*.5,ecusson,n=6)
    # Masts with a slimmer topgallant, tops and crosstrees. A little rake.
    mats, vergues = ((13.,34.,.02,True),(-2.,36.,.035,True),(-15.4,30.,.05,False)), ((11.6,17.4,.3),(16.6,16.,.27),(20.2,14.8,.24),(25.,12.,.2),(29.4,9.2,.16))
    n = cos(radians(brasse)), cote*sin(radians(brasse)), 0.                 # the way the square sails fill, towards the lee side
    tetes = []
    toile_ = f.child(name=f'{nom_de(f)} • voiles')
    for m,(x0,top,lean,phare) in enumerate(mats):
        g = top/36.
        def at(z, x0=x0, lean=lean):
            return x0-lean*z
        hune, barres = 14.*g, 23.6*g
        bout_((at(2.),0.,2.),(at(hune),0.,hune),.38,'Vergue',.32,9)
        bout_((at(hune),0.,hune),(at(barres),0.,barres),.3,'Vergue',.22,8)
        bout_((at(barres)+.3,0.,barres-1.4),(at(top)+.3,0.,top),.18,'Vergue',.07,7)
        f.lump(*p(at(top)+.3,0.,top+.1),k*.22,k*.22,k*.16,'Laiton',n=6,bands=2)
        f.box(*p(at(hune)+.4,0.,hune),*p(2.1,3.2,.2),'Blanc')
        f.box(*p(at(barres)+.2,0.,barres),*p(1.1,2.,.14),'Blanc')
        tetes.append((at(top)+.3,0.,top))
        if phare:
            bras = []
            for z,l,r in vergues:
                z, l, x = z*g, l*g, at(z*g)+.75
                ends = [(x-s*.5*l*n[1],s*.5*l*n[0],z) for s in (-1,1)]
                bras.append(ends)
                for e in ends:
                    bout_((x,0.,z),e,r,'Vergue',.5*r,6)
                    bout_(tendu(e,(x,0.,z),.05),(at(min(top-.6,z+.27*l))+.1,0.,min(top-.6,z+.27*l)),.035)
            for i in range(1,5):                   # course clewed up below its yard, topsails and topgallant set, royal furled
                carre = i in ((1,2,3) if dehors else (1,2))
                (e0,e1), (b0,b1) = bras[i], bras[i-1]
                if carre:
                    inset = lambda a, b, s: (tendu(a,b,s),tendu(b,a,s))
                    carree(toile_,[p(q[0]+.1,q[1],q[2]-.25) for q in inset(e0,e1,.05)],[p(q[0]+.1,q[1],q[2]+.45) for q in inset(b0,b1,.05)],n,k*(1.5 if i == 1 else 1.25)*g,voiles)
                else:
                    bout_(*[(q[0],q[1],q[2]+.3) for q in (tendu(e0,e1,.08),tendu(e0,e1,.92))],.24,voiles,n=5)
            (e0,e1), low = bras[0], 6.6*g
            def cargue(u, t):                      # the course hangs in two swags
                q = tendu(e0,e1,.04+.92*u)
                fall = (.9+2.7*abs(sin(2.*pi*u))**.8)*g
                return p(q[0]+n[0]*.75*sin(pi*t),q[1]+n[1]*.75*sin(pi*t),q[2]-.2-fall*(1.-t))
            toile(toile_,cargue,4,16,voiles)
        for s in (-1,1):
            x = at(4.)-.6
            haubans(f,k,p(x,s*4.05,rail(x)),p(at(hune)+.1,s*.7,hune-.3),5 if detail else 3,1.05*k,.05*k)
            haubans(f,k,p(at(hune)+.3,s*1.55,hune+.1),p(at(barres),s*.25,barres-.2),3,.75*k,.04*k,echelons=6)
            for z,back in ((barres,6.4),(.94*top,8.2)):
                x = max(-24.4,at(4.)-back)
                y = lignes.flanc((x+25.)/51.,k*rail(x))[1]/k
                bout_((x,s*max(.3,y-.1),rail(x)),(at(z),s*.08,z),.04)
    # Stays, with jibs before the foremast and a staysail between the masts.
    for (x0,top,lean,_),(x1,top1,lean1,_) in zip(mats,mats[1:]):
        for z,low in ((13.6,4.2),(23.,14.4),(.95*top1,.64*top)):
            bout_((x1-lean1*z,0.,z),(x0-lean*low-.4,0.,low),.045)
    x0, top, lean, _ = mats[0]
    etais = [((x0-lean*z,0.,z),beaupre(t)) for z,t in ((13.8,.02),(23.,.44),(27.6,.72),(32.6,.98))]
    for a_,b_ in etais:
        bout_(a_,b_,.05)
    for (h,b_),clew in zip(etais[1:],((17.2,2.7*cote,6.4),(20.2,3.4*cote,6.8),(24.2,3.6*cote,7.6))):
        triangle(toile_,p(*tendu(b_,h,.06)),p(*clew),p(*tendu(b_,h,.86)),p(.5,1.7*cote,0.),voiles)
    x1, top1, lean1, _ = mats[1]
    h, b_ = (x1-lean1*22.6,0.,22.6), (x0-lean*14.4-.4,0.,14.4)
    triangle(toile_,p(*tendu(b_,h,.08)),p(2.4,1.8*cote,9.4),p(*tendu(b_,h,.84)),p(.3,1.2*cote,0.),voiles)
    # The mizzen: spanker with gaff and boom, and a gaff topsail.
    x0, top, lean, _ = mats[2]
    s, c = cote*sin(radians(17.)), cos(radians(17.))
    bome, corne = (x0-.7-10.6*c,10.6*s,7.4), (x0-1.4-7.2*c,7.2*s*1.15,20.6)
    bout_((x0-.6,0.,6.6),bome,.2,'Vergue',.12,6)
    bout_((x0-.9,0.,16.2),corne,.17,'Vergue',.1,6)
    aurique(toile_,p(x0-.9,0.,7.),p(*tendu((x0-.7,0.,6.9),bome,.95)),p(*tendu((x0-.9,0.,16.),corne,.95)),p(x0-1.2,0.,15.8),p(-.2,1.3*cote,0.),voiles)
    triangle(toile_,p(x0-1.4,0.,17.2),p(*tendu((x0-.9,0.,16.8),corne,.93)),p(x0-lean*27.6-.1,0.,27.6),p(-.1,.8*cote,0.),voiles,rond_=0.)
    bout_(corne,(x0-lean*27.,0.,27.),.035)
    return p, tetes, tip, corne


def nom_de(f):
    """The name of the object that a frame draws into."""
    return next(name for name,part in country_homes._parts.items() if part is f.parts)


def equipage(f, coque, spots, rng, h, habit=None):
    """Crew on the deck at (v, y as a share of the half beam, depth below the rail)."""
    for v,y,creux in spots:
        x, b, z = coque.flanc(v,coque.bord(v))
        personne(f.child(x,y*b,z-creux,rng.uniform(0.,360.)),rng,h,habit=habit)


def guirlande(f, points, pas, r=.022, creux=.0):
    """A string of small lamps."""
    for a,b in zip(points,points[1:]):
        n = max(2,round(sqrt(sum((p-q)**2 for p,q in zip(a,b)))/pas))
        for i in range(n):
            f.lump(*tendu(a,b,(i+.5)/n,creux),r,r,r,'Fanal',n=5,bands=2)


def belle_barque(rng):
    """The great white ship of the festival, part of her sails set and dressed with flags."""
    x, d, cap, k = barque
    f = Frame('Trois-mâts',x,d,mer(d),cap)
    p, tetes, tip, corne = trois_mats_barque(f,k,rng,bandes=[(.1,'Carène'),(.78,'Coque blanche'),(.85,'Coque bleue'),(.95,'Coque blanche'),(1.,'Laiton')])
    fly = Frame('Trois-mâts • pavois',x,d,mer(d),cap)
    pavois(fly,[p(*tip),p(*tetes[0]),p(*tetes[1]),p(*tetes[2]),p(-24.6,0.,7.)],rng,.21,.125,.12)
    drapeau(f.child(*p(-25.4,0.,4.)),k*6.4,k*4.6,cap=degrees(vent)+18.)
    guirlande(f,[p(*tip),p(*tetes[0]),p(*tetes[1]),p(*tetes[2]),p(-24.6,0.,7.4)],.4,.026,.1)
    q = f.child(*p(*tetes[1]))
    drapeau(q,.3,k*4.4,droit=None,cap=degrees(vent)+18.)
    for i in range(18):
        u = rng.choice((-22.,-19.,-12.,-10.,-8.5,1.,4.,6.,12.5,14.,17.,19.,21.))+rng.uniform(-.6,.6)
        y = rng.uniform(-2.8,2.8)
        personne(f.child(*p(u,y,3.3*(1.+.42*max(0.,(-2.-u)/23.)**2+.75*max(0.,(u+2.)/28.)**2)-1.06),rng.uniform(0.,360.)),rng,.31,habit=rng.choice(('Blanc','Marine','Blanc')))
    for u,y,z,w in ((12.,-7.,4.,14.),(-3.,-7.,4.,14.),(-15.,-6.,4.,9.)):
        f.light('Trois-mâts • feux',p(u,y,z),w,.2,'ffe2b6',p(u-1.,0.,18.))


def goelette(rng):
    """The black topsail schooner of the city's own kind: two raked masts, big gaff sails and square topsails before the foremast."""
    x, d, cap, k = schooner
    f = Frame('Goélette',x,d,mer(d),cap)
    sails = Frame('Goélette • voiles',x,d,mer(d),cap)
    def p(*v):
        return tuple(k*c for c in v)
    def bout_(a, b, r, mat='Gréement', end=None, n=3):
        f.tube(p(*a),p(*b),k*r,mat,None if end is None else k*end,n)
    lignes = Coque(24.*k,6.5*k,2.5*k,avant=.5,arriere=.3,elan=.09,voute=.05,tableau=.5,proue=2.1,poupe=2.2,creux=.9*k)
    lignes.draw(f,[(.12,'Brique'),(.5,'Coque noire'),(.72,'Ocre'),(.93,'Coque noire'),(1.,'Ocre')],n=26,pavoi=.42,dedans='Brique',lisse='Vergue',poli=True)
    for i in range(8):                             # painted gun ports in the ochre band
        for s in (-1,1):
            v = .2+.075*i
            a, b = lignes.flanc(v,lignes.bord(v)*.61), lignes.flanc(v+.01,lignes.bord(v)*.61)
            panneau(f.child(a[0],s*(a[1]+.004),a[2],degrees(atan2(s*(b[1]-a[1]),b[0]-a[0]))+(180. if s > 0 else 0.)),0.,-.004,0.,k*.62,k*.42,'Coque noire')
    for u,w,l,h in ((-7.,2.4,2.6,1.2),(.6,2.,2.4,1.),(7.2,1.8,1.8,1.)):
        f.box(*p(u,0.,1.5+.5*h),*p(l,w,h),'Vergue')
        f.box(*p(u,0.,1.56+h),*p(l+.3,w+.3,.12),'Bois')
    s = 1.                                         # the sails stand out over the side that looks towards the viewer
    a, tip = (12.4,0.,3.6), (22.5,0.,6.4)
    bout_(a,tip,.24,'Vergue',.1,8)
    def beaupre(t):
        return tuple(a[i]+(tip[i]-a[i])*t for i in range(3))
    bout_(beaupre(.5),(16.8,0.,2.6),.07,'Blanc',n=4)
    bout_(beaupre(.98),(16.8,0.,2.6),.04)
    bout_((16.8,0.,2.6),(12.7,0.,1.),.04)
    mats = ((4.6,23.4,.14),(-4.6,25.2,.16))
    fly = [tip]
    for m,(x0,top,lean) in enumerate(mats):
        def at(z, x0=x0, lean=lean):
            return x0-lean*z
        cap_ = 16.4 if m == 0 else 17.6
        bout_((at(1.),0.,1.),(at(cap_),0.,cap_),.27,'Vergue',.2,9)
        bout_((at(cap_)+.24,0.,cap_-1.6),(at(top)+.24,0.,top),.14,'Vergue',.05,7)
        f.box(*p(at(cap_-1.2)+.2,0.,cap_-1.2),*p(1.1,1.7,.14),'Blanc')
        f.lump(*p(at(top)+.24,0.,top),k*.16,k*.16,k*.13,'Laiton',n=6,bands=2)
        fly.append((at(top)+.24,0.,top))
        for side in (-1,1):
            u = at(2.6)-.3
            haubans(f,k,p(u,side*3.,2.7),p(at(cap_-1.4),side*.3,cap_-1.5),4,.85*k,.042*k,echelons=9)
            bout_((u-3.4,side*2.7,2.8),(at(.92*top),side*.06,.92*top),.032)
    # Foresail and mainsail between boom and gaff.
    for (x0,top,lean),(b,h0,g,h1,ang) in zip(mats,((8.2,4.,6.4,20.2,16.),(12.6,3.9,8.2,22.4,13.))):
        c, e = cos(radians(ang)), s*sin(radians(ang))
        gui, corne = (x0-.7-b*c,b*e,h0+.5), (x0-lean*14.-g*c*.94,g*e*1.2,h1)
        bout_((x0-.6,0.,h0),gui,.16,'Vergue',.1,6)
        bout_((x0-lean*14.4-.2,0.,14.4),corne,.13,'Vergue',.08,6)
        aurique(sails,p(x0-lean*4.2-.4,0.,h0+.35),p(*tendu((x0-.6,0.,h0+.2),gui,.96)),p(*tendu((x0-lean*14.4-.2,0.,14.3),corne,.95)),p(x0-lean*14.-.4,0.,14.1),p(-.2,s*1.1,0.),'Toile écrue',9,7)
        triangle(sails,p(x0-lean*15.4-.3,0.,15.4),p(*tendu((x0-lean*14.4-.2,0.,14.9),corne,.9)),p(x0-lean*(top-2.)+.1,0.,top-2.),p(0.,s*.5,0.),'Toile écrue',5,4,0.)
        bout_(corne,(x0-lean*22.,0.,22.),.03)
    # Square topsail and topgallant on the foremast.
    x0, top, lean = mats[0]
    beta = radians(24.)
    n = cos(beta),s*sin(beta),0.
    ends = []
    for z,l,r in ((13.2,12.4,.17),(18.2,9.4,.14),(21.6,6.6,.11)):
        u = x0-lean*z+.6
        e = [(u-q*.5*l*n[1],q*.5*l*n[0],z) for q in (-1,1)]
        ends.append(e)
        for q in e:
            bout_((u,0.,z),q,r,'Vergue',.5*r,6)
            bout_(q,(x0-lean*(z+2.6)+.2,0.,min(top-.4,z+2.6)),.03)
    for i in (1,2):
        carree(sails,[p(q[0]+.08,q[1],q[2]-.18) for q in ends[i]],[p(q[0]+.08,q[1],q[2]+.3) for q in ends[i-1]],n,k*1.1,'Toile écrue',7,8)
    for z,t,clew in ((15.6,.32,(8.2,s*2.1,4.6)),(19.8,.66,(11.2,s*2.5,5.2)),(22.4,.97,(14.6,s*2.7,6.2))):
        h, b = (x0-lean*z,0.,z), beaupre(t)
        bout_(h,b,.036)
        triangle(sails,p(*tendu(b,h,.05)),p(*clew),p(*tendu(b,h,.9)),p(.3,s*1.1,0.),'Toile écrue')
    drapeau(f.child(*p(*corne)),k*1.7,k*3.6,cap=degrees(vent)+10.)
    guirlande(f,[p(*q) for q in fly]+[p(*corne)],.38,.024,.1)
    equipage(f,lignes,[(v,y,.95*k) for v,y in ((.08,.2),(.1,-.4),(.16,.1),(.3,.5),(.42,-.3),(.46,.4),(.58,.2),(.66,-.3),(.74,.3),(.84,0.))],rng,.3)
    f.light('Goélette • feux',p(-1.,-6.,4.),8.,.18,'ffe0ae',p(-1.,0.,12.))


def chaloupe(f, l, coque, toiles, rng, *, mats=2, sous=1., monde=3):
    """A Breton open boat with dipping lugs, bow towards +x. sous is the side to which the sails stand."""
    lignes = Coque(l,.3*l,.105*l,avant=.75,arriere=.3,elan=.03,voute=.02,tableau=.55,proue=2.2,poupe=2.3,creux=.06*l)
    lignes.draw(f,[(.16,'Carène'),(.8,coque),(1.,rng.choice(('Blanc','Jaune','Bleu clair')))],n=14,pavoi=.55,dedans='Bois',poli=True)
    s = sous
    places = ((.33,.92,.02,.42,.4),(-.03,1.12,.05,.56,.5)) if mats == 2 else ((.2,1.12,.05,.62,.6),)
    for i,(u,h,lean,w,_) in enumerate(places):
        x, top = u*l, h*l
        f.tube((x,0.,.02*l),(x-lean*h*l,0.,top),.014*l,'Vergue',.007*l,n=6)
        # The yard crosses the mast. Its peak stands high aft.
        a, b = (x+.15*l,s*.02*l,.6*h*l+.05*l), (x-.32*w/.5*l,s*.1*l,1.02*h*l)
        f.tube(a,b,.009*l,'Vergue',.006*l,n=5)
        tack, clew = (x+.2*l,-s*.02*l,.17*l), (x-w*l*.92,s*.15*l,.2*l)
        aurique(f.child(name=nom_de(f)+' • voiles'),tack,clew,b,a,(0.,s*.075*l,0.),toiles[i%len(toiles)],7,6)
        f.line([clew,(clew[0]+.05*l,0.,.12*l)],.003*l,'Toile',n=3)
        for q in (-1,1):
            f.tube((x-.04*l,q*.12*l,.11*l),(x-lean*.9*h*l,0.,.9*top),.0025*l,'Gréement',n=3)
    f.lump(-.5*l,0.,.24*l,.02*l,.02*l,.026*l,'Fanal',n=6,bands=3)
    f.tube((-.5*l,0.,.1*l),(-.5*l,0.,.22*l),.006*l,'Vergue',n=4)
    if mats == 2:
        f.tube((.5*l,0.,.17*l),(.72*l,0.,.2*l),.009*l,'Vergue',.005*l,n=5)
        triangle(f.child(name=nom_de(f)+' • voiles'),(.7*l,0.,.2*l),(.36*l,s*.07*l,.22*l),(.33*l,0.,.82*l),(0.,s*.05*l,0.),toiles[-1],6,4)
    for i in range(monde):
        v = .16+.5*i/max(1,monde-1)
        y = -s*.4+.25*(i%2)
        q, b, z = lignes.flanc(v,lignes.bord(v))
        personne(f.child(q,y*b,z-.052*l,rng.uniform(0.,360.)),rng,.15*l*(1. if l > 2.4 else .9)*.86,True)


def cotre(f, l, coque, toiles, rng, *, sous=1.):
    """A gaff cutter of the oyster fleet: one mast, mainsail with topsail, two jibs on a long bowsprit."""
    lignes = Coque(l,.32*l,.12*l,avant=.6,arriere=.25,elan=.03,voute=.05,tableau=.6,proue=2.1,poupe=2.2,creux=.07*l)
    lignes.draw(f,[(.14,'Carène'),(.76,coque),(.86,'Blanc'),(1.,coque)],n=14,pavoi=.4,dedans='Bois',lisse='Vergue',poli=True)
    s, v = sous, f.child(name=nom_de(f)+' • voiles')
    f.box(-.02*l,0.,.13*l,.26*l,.15*l,.07*l,'Bois')
    f.tube((.09*l,0.,.04*l),(.05*l,0.,1.14*l),.017*l,'Vergue',.007*l,n=7)
    f.tube((.46*l,0.,.19*l),(.78*l,0.,.23*l),.011*l,'Vergue',.006*l,n=6)
    gui, corne = (-.52*l,s*.13*l,.23*l), (-.3*l,s*.13*l,1.02*l)
    f.tube((.08*l,0.,.21*l),gui,.011*l,'Vergue',.008*l,n=5)
    f.tube((.06*l,0.,.73*l),corne,.009*l,'Vergue',.006*l,n=5)
    aurique(v,(.07*l,0.,.23*l),tendu((.08*l,0.,.22*l),gui,.96),tendu((.06*l,0.,.72*l),corne,.95),(.05*l,0.,.71*l),(0.,s*.07*l,0.),toiles[0],8,6)
    triangle(v,(.05*l,0.,.79*l),tendu((.06*l,0.,.76*l),corne,.9),(.05*l,0.,1.12*l),(0.,s*.03*l,0.),toiles[-1],4,3,0.)
    for b,h,c in ((.47,.76,(.13,.07,.25)),(.77,.98,(.3,.12,.27))):
        triangle(v,(b*l,0.,.21*l),(c[0]*l,s*c[1]*l,c[2]*l),(.07*l,0.,h*l),(0.,s*.05*l,0.),toiles[-1],6,4)
        f.tube((b*l,0.,.2*l),(.06*l,0.,(h+.05)*l),.0026*l,'Gréement',n=3)
    for q in (-1,1):
        for o in (0.,-.06):
            f.tube(((.06+o)*l,q*.15*l,.13*l),(.055*l,0.,.8*l),.0026*l,'Gréement',n=3)
    for i,(x,y) in enumerate(((-.34,.05),(-.28,-.06),(-.16,.08))):
        personne(f.child(x*l,y*l,.085*l,rng.uniform(0.,360.)),rng,.13*l,i == 1)


def yole(f, l, teinte, rng, rameurs=5):
    """A rowing gig: long, light, with a pair of oars to each bench and a cox."""
    Coque(l,.17*l,.055*l,avant=.7,arriere=.5,elan=.03,voute=.02,tableau=.3,proue=1.9,poupe=2.1,creux=.03*l).draw(f,[(.7,teinte),(1.,'Blanc')],n=14,pavoi=.55,dedans='Bois')
    for i in range(rameurs):
        x = (.26-.13*i)*l
        f.box(x,0.,.036*l,.03*l,.14*l,.008*l,'Vergue')
        personne(f.child(x,0.,.02*l,90.),rng,.13*l,True,habit='Blanc' if teinte != 'Rouge' else 'Jaune')
        for s in (-1,1):
            f.tube((x-.05*l,s*.02*l,.085*l),(x-.02*l,s*.33*l,.008*l),.0042*l,'Vergue',n=4)
            f.box(x-.018*l,s*.345*l,.004*l,.014*l,.05*l,.004*l,teinte)
    personne(f.child(-.42*l,0.,.03*l,-90.),rng,.135*l,True,habit='Rouge')
    f.tube((-.47*l,0.,.05*l),(-.47*l,0.,.2*l),.003*l,'Blanc',n=4)


def canot_de_sauvetage(f, l, rng):
    """The lifeboat: a deep blue hull, orange wheelhouse, white fenders."""
    lignes = Coque(l,.32*l,.12*l,avant=.75,arriere=.06,elan=.05,voute=.02,tableau=.82,proue=2.2,poupe=2.6,creux=.07*l)
    lignes.draw(f,[(.1,'Rouge'),(.72,'Coque bleue'),(.86,'Blanc'),(1.,'Orange')],n=16,pont='Gris pont',poli=True)
    z = .12*l
    prisme(f,[(-.2*l,-.105*l),(.16*l,-.105*l),(.25*l,-.05*l),(.25*l,.05*l),(.16*l,.105*l),(-.2*l,.105*l)],z,z+.075*l,'Orange')
    prisme(f,[(-.13*l,-.09*l),(.12*l,-.09*l),(.18*l,-.04*l),(.18*l,.04*l),(.12*l,.09*l),(-.13*l,.09*l)],z+.075*l,z+.135*l,'Verre')
    prisme(f,[(-.16*l,-.1*l),(.13*l,-.1*l),(.2*l,-.045*l),(.2*l,.045*l),(.13*l,.1*l),(-.16*l,.1*l)],z+.135*l,z+.16*l,'Orange')
    f.box(-.06*l,0.,z+.19*l,.1*l,.1*l,.06*l,'Blanc')
    f.tube((-.06*l,0.,z+.2*l),(-.08*l,0.,z+.42*l),.008*l,'Blanc',.004*l,n=5)
    f.box(-.075*l,0.,z+.31*l,.012*l,.11*l,.012*l,'Blanc')
    f.lump(-.08*l,0.,z+.43*l,.013*l,.013*l,.013*l,'Feu rouge',n=6)
    for s in (-1,1):
        m = 9
        pts = [lignes.flanc(.1+.85*i/m,lignes.bord(.1+.85*i/m)) for i in range(m+1)]
        f.line([(x,s*(y-.02*l),q+.07*l) for x,y,q in pts],.0045*l,'Blanc',n=4)
        for x,y,q in pts:
            f.tube((x,s*(y-.02*l),q),(x,s*(y-.02*l),q+.07*l),.004*l,'Blanc',n=3)
        panneau(f.child(-.02*l,s*.105*l,0.,90.+90.*s),0.,-.004,z+.04*l,.2*l,.03*l,'Blanc')
    for x,y in ((-.3,.05),(-.36,-.06),(.33,.0)):
        personne(f.child(x*l,y*l,lignes.bord(.5+x)-.01,rng.uniform(0.,360.)),rng,.13*l,habit='Orange',jambes='Marine')


def remorqueur(f, l, rng):
    """An ocean-going tug: high bow, a tall white bridge well forward, two funnels and a long, low working deck."""
    lignes = Coque(l,.23*l,.068*l,avant=1.5,arriere=.0,elan=.05,voute=.02,tableau=.9,proue=2.2,poupe=4.,creux=.05*l)
    lignes.draw(f,[(.12,'Carène'),(.72,'Coque bleue'),(.82,'Blanc'),(1.,'Coque bleue')],n=26,pavoi=.22,pont='Gris pont',dedans='Blanc',poli=True)
    z = .068*l
    def etage(x0, x1, w, z0, z1, mat='Blanc', nez=.03, dessus=None):
        prisme(f,[(x0*l,-w*l),((x1-nez)*l,-w*l),(x1*l,-.55*w*l),(x1*l,.55*w*l),((x1-nez)*l,w*l),(x0*l,w*l)],z0,z1,mat,dessus)
    etage(-.02,.36,.1,z-.01,z+.075*l,dessus='Gris pont')
    etage(.02,.33,.088,z+.075*l,z+.115*l,dessus='Gris pont')
    etage(.08,.3,.08,z+.115*l,z+.15*l,dessus='Gris pont')
    etage(.13,.29,.092,z+.15*l,z+.166*l)
    etage(.135,.285,.086,z+.166*l,z+.19*l,'Verre')
    etage(.12,.3,.096,z+.19*l,z+.2*l)
    for s in (-1,1):
        g = f.child(0.,s*.1*l,0.,90.+90.*s)
        for i in range(9):
            panneau(g,-s*(.02+.036*i)*l,-.004,z+.045*l,.014*l,.016*l,vitre(rng,True))
        g = f.child(0.,s*.088*l,0.,90.+90.*s)
        for i in range(7):
            panneau(g,-s*(.05+.036*i)*l,-.004,z+.095*l,.014*l,.014*l,vitre(rng,True))
        f.box(.05*l,s*.055*l,z+.16*l,.06*l,.035*l,.09*l,'Ocre')
        f.box(.05*l,s*.055*l,z+.208*l,.062*l,.037*l,.014*l,'Noir')
        Coque(.09*l,.032*l,.016*l,avant=.4,arriere=.3,creux=.01*l).draw(f.child(-.0*l,s*.115*l,z+.09*l),[(1.,'Orange')],n=8,pont='Orange')
    f.tube((.2*l,0.,z+.2*l),(.19*l,0.,z+.38*l),.008*l,'Blanc',.004*l,n=6)
    for h,w in ((.25,.07),(.31,.045)):
        f.box(.196*l,0.,z+h*l,.008*l,w*l,.006*l,'Blanc')
    f.lump(.19*l,0.,z+.385*l,.006*l,.006*l,.006*l,'Feu rouge',n=6)
    f.lump(.24*l,0.,z+.215*l,.013*l,.013*l,.013*l,'Blanc',n=8)
    # Towing winch, the arch over the after deck and a crane.
    f.tube((-.09*l,-.05*l,z-.01),(-.09*l,.05*l,z-.01),.026*l,'Orange',n=10)
    f.line([(-.33*l,-.095*l,.05*l),(-.33*l,-.09*l,.1*l),(-.33*l,.09*l,.1*l),(-.33*l,.095*l,.05*l)],.006*l,'Orange',n=5)
    f.tube((-.16*l,.07*l,.05*l),(-.16*l,.07*l,.13*l),.01*l,'Orange',n=6)
    f.tube((-.16*l,.07*l,.13*l),(-.28*l,.05*l,.16*l),.007*l,'Orange',n=5)
    for i in range(24):
        s, u = (-1 if i%2 else 1), .05+.04*(i//2)
        q = lignes.flanc(u,lignes.bord(u)*.8)
        f.box(q[0],s*(q[1]+.004*l),q[2],.016*l,.012*l,.03*l,'Caoutchouc')
    for x,y in ((-.22,.02),(-.26,-.04),(-.05,-.06)):
        personne(f.child(x*l,y*l,.052*l,rng.uniform(0.,360.)),rng,.05*l,habit='Orange')
    f.light('Remorqueur • feux',(-.16*l,0.,.24*l),7.,.15,'ffe9c4',(-.24*l,0.,.05*l))


def fregate(f, l, rng, *, mat='Gris marine'):
    """A grey frigate: sloping sides, gun, bridge, two masts, hangar and flight deck."""
    g, p = mat, 'Gris pont'
    lignes = Coque(l,.13*l,.052*l,avant=.42,arriere=.0,elan=.05,voute=.0,tableau=.86,proue=1.7,poupe=4.,creux=.03*l)
    lignes.draw(f,[(.12,'Noir'),(1.,g)],n=18,pont=p)
    z = .05*l
    def bloc(x0, x1, w0, w1, z0, z1, recul=.012, dessus=p):
        low = [(x0*l,-w0*l),(x1*l,-w0*l),(x1*l,w0*l),(x0*l,w0*l)]
        up = [((x0+recul*.5)*l,-w1*l),((x1-recul)*l,-w1*l),((x1-recul)*l,w1*l),((x0+recul*.5)*l,w1*l)]
        for i in range(4):
            j = (i+1)%4
            f.face([(*low[i],z0*l),(*low[j],z0*l),(*up[j],z1*l),(*up[i],z1*l)],g)
        f.face([(*q,z1*l) for q in up],dessus)
    bloc(-.28,.2,.062,.055,.048,.09)
    bloc(.03,.185,.053,.043,.09,.13)
    bloc(-.27,-.1,.052,.047,.09,.108)
    bloc(.08,.135,.028,.012,.13,.215,.02)
    f.lump(.107*l,0.,.232*l,.02*l,.02*l,.021*l,'Blanc',n=10,bands=5)
    f.tube((.107*l,0.,.25*l),(.107*l,0.,.3*l),.003*l,g,n=4)
    f.lump(.107*l,0.,.303*l,.006*l,.006*l,.006*l,'Feu rouge',n=5,bands=2)
    bloc(-.085,-.02,.032,.02,.09,.155,.016,'Noir')
    f.tube((-.055*l,0.,.155*l),(-.055*l,0.,.21*l),.005*l,g,.003*l,n=5)
    f.box(-.055*l,0.,.18*l,.006*l,.06*l,.004*l,g)
    f.box(.107*l,0.,.19*l,.006*l,.08*l,.005*l,g)
    k = f.child(.179*l,0.,0.,90.)
    for i in range(5):
        panneau(k,(i-2.)*.016*l,.0,.114*l,.012*l,.011*l,vitre(rng))
    for s in (-1,1):
        k = f.child(0.,s*.0505*l,0.,90.+90.*s)
        for i in range(6):
            panneau(k,-s*(.05+.02*i)*l,-.002*l,.114*l,.011*l,.009*l,vitre(rng))
    rond(f,[(.056*l,.02*l),(.074*l,.016*l),(.08*l,.006*l)],g,8,x=.3*l)
    f.tube((.312*l,0.,.069*l),(.37*l,0.,.078*l),.0034*l,p,n=5)
    ring = [(-.39*l+.032*l*cos(2*pi*i/14),.032*l*sin(2*pi*i/14)) for i in range(14)]
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        f.beam((a,b,.0545*l),(c,e,.0545*l),.004*l,.004,'Blanc')


def voilier(f, l, teinte, rng, *, sous=0., voiles='Toile', robe='Blanc'):
    """A yacht, under sail or at her berth with the boom covered."""
    Coque(l,.29*l,.11*l,avant=.3,arriere=.0,elan=.03,voute=.02,tableau=.75,proue=1.7,poupe=2.6,creux=.05*l).draw(f,[(.2,teinte),(.85,robe),(1.,teinte)],n=8,pont='Ponton' if sous else 'Crème')
    prisme(f,[(-.13*l,-.075*l),(.16*l,-.06*l),(.25*l,0.),(.16*l,.06*l),(-.13*l,.075*l)],.1*l,.155*l,'Blanc')
    for s in (-1,1):
        panneau(f.child(.0*l,s*.0745*l,0.,90.+90.*s),0.,-.003*l,.134*l,.2*l,.018*l,'Verre')
    m = 1.3*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.011*l,'Acier',.007*l,n=4)
    if not sous:
        f.tube((.06*l,0.,.24*l),(-.36*l,0.,.25*l),.024*l,teinte,n=5)
        f.box(.08*l,0.,.8*l,.004*l,.17*l,.005*l,'Acier')
        for x in (.49,-.47):
            f.tube((.08*l,0.,.98*m),(x*l,0.,.12*l),.003*l,'Acier',n=3)
        return
    v = f.child(name=nom_de(f)+' • voiles')
    f.tube((.08*l,0.,.22*l),(-.38*l,.12*sous*l,.23*l),.01*l,'Acier',n=4)
    aurique(v,(.065*l,0.,.24*l),(-.37*l,.115*sous*l,.25*l),(.03*l,.01*sous*l,.985*m),(.07*l,0.,.99*m),(0.,.06*sous*l,0.),voiles,7,4)
    triangle(v,(.49*l,0.,.14*l),(.0*l,.13*sous*l,.2*l),(.1*l,0.,.94*m),(0.,.06*sous*l,0.),'Toile',6,4)


def bac(f, l, rng):
    """The passenger boat to the peninsula: two decks of windows, white with a blue band."""
    Coque(l,.24*l,.09*l,avant=.5,arriere=.0,elan=.05,tableau=.85,proue=2.,poupe=3.,creux=.05*l).draw(f,[(.12,'Carène'),(.7,'Blanc'),(1.,'Bleu')],n=14,pont='Gris pont')
    f.box(-.08*l,0.,.125*l,.62*l,.19*l,.075*l,'Blanc')
    f.box(-.12*l,0.,.195*l,.44*l,.17*l,.065*l,'Blanc')
    f.box(.12*l,0.,.255*l,.1*l,.15*l,.055*l,'Blanc')
    for s in (-1,1):
        for z,w,x0,n,dx in ((.13,.095,-.36,11,.054),(.198,.085,-.31,8,.05)):
            g = f.child(0.,s*w*l,0.,90.+90.*s)
            for i in range(n):
                panneau(g,-s*(x0+dx*i)*l,-.003,z*l,.036*l,.034*l,vitre(rng,True))
    panneau(f.child(.17*l,0.,0.,90.),0.,-.003,.26*l,.13*l,.026*l,'Verre')
    f.tube((.02*l,0.,.23*l),(.01*l,0.,.4*l),.006*l,'Blanc',n=5)
    f.box(-.22*l,0.,.25*l,.06*l,.06*l,.05*l,'Bleu')


# --- The festival on the water ---------------------------------------------------------------------

barque = -3.9,-19.5,-27.,.225                   # x, d, heading and scale of the two great ships
schooner = 4.5,-33.6,195.,.272
second = -16.8,.4,187.,.165                    # another tall ship, on her way out
# Breton boats: x, d, heading, length, hull, sails, number of masts or 0 for a gaff cutter.
flottille = (
    (-6.1,-31.4,-13.,3.1,'Coque bleue',('Toile ocre','Toile ocre'),2), (-3.4,-38.4,187.,3.3,'Coque noire',('Toile rouge','Toile rouge'),2), (-.9,-45.,10.,2.9,'Coque verte',('Toile bleue','Toile bleue'),2),
    (-13.4,-27.,-10.,3.2,'Coque noire',('Toile ocre','Toile jaune'),2), (-15.8,-36.6,190.,3.5,'Coque verte',('Toile écrue','Toile écrue'),0), (-20.4,-28.,-16.,3.2,'Coque bleue',('Toile rouge','Toile brique'),2),
    (-12.8,-46.6,183.,2.9,'Coque rouge',('Toile bleue','Toile bleue'),2), (-23.2,-43.,-6.,3.,'Coque noire',('Toile brique','Toile brique'),1), (11.2,-23.6,188.,3.1,'Coque bleue',('Toile rouge','Toile rouge'),2),
    (15.9,-30.4,184.,3.6,'Coque noire',('Toile ocre','Toile écrue'),0), (12.9,-38.4,193.,2.9,'Coque verte',('Toile jaune','Toile jaune'),1), (21.4,-25.,186.,3.2,'Coque rouge',('Toile bleue','Toile écrue'),2),
    (24.6,-34.6,190.,3.1,'Coque noire',('Toile brique','Toile ocre'),2), (-25.6,-18.,-12.,3.1,'Coque noire',('Toile ocre','Toile ocre'),1), (-10.9,-11.6,188.,2.7,'Coque rouge',('Toile brique','Toile brique'),2))
canot = 3.9,-39.8,-4.,2.9                       # the lifeboat
yoles = ((4.6,-44.,185.,3.3,'Bleu'), (7.9,-41.9,190.,3.2,'Rouge'), (-8.7,-25.6,-15.,3.,'Vert'), (18.4,-36.8,187.,3.2,'Turquoise'), (-18.6,-41.6,-9.,3.2,'Jaune'))
remorque = 15.4,-10.9,186.,7.6                  # the ocean tug at the quay of the commercial port
vedettes = ((-22.4,-8.6,-8.,2.6), (24.2,-17.4,187.,2.4))                    # launches under way
# White sails on the roadstead as (u, row in the frame, heading).
regates = [(-15.4,.4485,-10.),(-17.3,.4575,184.),(-18.9,.4465,188.),(-20.6,.4555,-9.),(-22.4,.4475,186.),(-24.6,.4545,184.),(-14.3,.4395,-8.),(-12.4,.4455,-8.),(-13.7,.4575,188.),(-10.9,.4535,184.),
           (-11.6,.4385,186.),(-9.7,.4455,186.),(-16.4,.4405,184.),(-19.6,.4385,-7.),(-21.8,.4395,187.),(-8.5,.4515,-12.),(-8.9,.4385,184.),(-7.35,.4405,182.),(-25.8,.4425,-8.)]
bac_ = -14.6,31.,184.,3.2                       # the boat to the peninsula
rumos_ = [(x,d,c,l,.42) for x,d,c,l,*_ in flottille]+[(*canot,1.),(*bac_,.7),(schooner[0],schooner[1],schooner[2],6.7,.5)]+[(x,d,c,l,.3) for x,d,c,l,_ in yoles]+[(x,d,c,l,1.) for x,d,c,l in vedettes]


def sous_le_vent(cap):
    """The side of a boat to which her sails stand: 1 to port, -1 to starboard."""
    return 1. if sin(vent-radians(cap)) > 0. else -1.


def flotte(rng):
    for i,(x,d,cap,l,coque,toiles,mats) in enumerate(flottille):
        f = Frame('Voiles bretonnes %d'%(i+1),x,d,mer(d),cap)
        s = sous_le_vent(cap)
        if mats:
            chaloupe(f,l,coque,toiles,rng,mats=mats,sous=s,monde=4 if d < -30. else 3)
        else:
            cotre(f,l,coque,toiles,rng,sous=s)
    for i,(x,d,cap,l,teinte) in enumerate(yoles):
        yole(Frame('Yoles',x,d,mer(d)+.02,cap),l,teinte,rng)
    x, d, cap, l = canot
    canot_de_sauvetage(Frame('Canot de sauvetage',x,d,mer(d)+.02,cap),l,rng)
    x, d, cap, l = remorque
    remorqueur(Frame('Remorqueur',x,d,mer(d),cap),l,rng)
    for i,(x,d,cap,l) in enumerate(vedettes):
        bac(Frame('Vedettes',x,d,mer(d),cap),l,rng)
    x, d, cap, k = second
    f = Frame('Second trois-mâts',x,d,mer(d),cap)
    trois_mats_barque(f,k,rng,bandes=[(.12,'Carène'),(.8,'Coque verte'),(.9,'Blanc'),(1.,'Coque verte')],voiles='Toile écrue',detail=False,brasse=54.,cote=sous_le_vent(cap))
    f.light('Second trois-mâts',(0.,-1.,.8),8.,.2,'ffe2b6',(0.,0.,3.))
    x, d, cap, l = bac_
    bac(Frame('Bac',x,d,mer(d),cap),l,rng)
    petites = Frame('Voiles au large')
    for u,row,cap in regates:
        x, d = place(u,row)
        q = petit(d)
        voilier(petites.child(x,d,mer(d),cap+rng.uniform(-5.,5.)),1.62*q*rng.uniform(.85,1.2),rng.choice(('Bleu','Rouge','Marine','Vert')),rng,sous=sous_le_vent(cap),
                voiles=rng.choice(('Toile','Toile','Toile écrue','Toile ocre','Toile rouge','Toile')))


def amarre(f, l, coque, voile, rng):
    """An old working boat at her berth, her sail lashed to the boom."""
    Coque(l,.32*l,.12*l,avant=.65,arriere=.3,elan=.03,voute=.02,tableau=.6,proue=2.1,poupe=2.2,creux=.06*l).draw(f,[(.16,'Carène'),(.8,coque),(1.,rng.choice(('Blanc','Jaune','Ocre','Bleu clair')))],n=12,pavoi=.45,dedans='Bois')
    f.box(.2*l,0.,.115*l,.17*l,.15*l,.05*l,rng.choice(('Vergue','Bois')))
    f.box(.2*l,0.,.144*l,.19*l,.17*l,.012*l,'Bois')
    f.box(-.14*l,0.,.1*l,.16*l,.12*l,.03*l,'Bois')
    couronne(f,.022*l,.042*l,.1*l,.118*l,'Osier',9,x=-.3*l,d=.04*l)
    m = rng.uniform(1.,1.18)*l
    f.tube((.1*l,0.,.05*l),(.07*l,0.,m),.016*l,'Vergue',.007*l,n=6)
    f.tube((.08*l,0.,.25*l),(-.47*l,0.,.27*l),.01*l,'Vergue',n=4)
    f.tube((.06*l,0.,.285*l),(-.42*l,0.,.3*l),.028*l,voile,.018*l,n=6)
    f.tube((.45*l,0.,.18*l),(.68*l,0.,.22*l),.009*l,'Vergue',n=4)
    for a,b in (((.66*l,0.,.215*l),(.07*l,0.,.94*m)),((.02*l,.15*l,.12*l),(.075*l,0.,.8*m)),((.02*l,-.15*l,.12*l),(.075*l,0.,.8*m)),((-.47*l,0.,.27*l),(.07*l,0.,.96*m))):
        f.tube(a,b,.003*l,'Gréement',n=3)
    for s in (-1,1):                               # fenders
        for x in (-.2,.05,.25):
            f.lump(x*l,s*.158*l,.06*l,.02*l,.02*l,.045*l,'Blanc',n=6,bands=2)


def ponton(a, b, w, rng, foule, bateaux=(), passerelle=None):
    """A floating stage with its crowd. bateaux are (share of the length, side, length, hull, sail)."""
    f = Frame('Pontons')
    l, way = hypot(b[0]-a[0],b[1]-a[1]), degrees(atan2(b[1]-a[1],b[0]-a[0]))
    g = f.child(a[0],a[1],0.,way)
    n = max(1,round(l/1.6))
    for i in range(n):
        x = (i+.5)*l/n
        g.box(x,0.,.22,l/n-.03,w,.1,'Ponton')
        g.box(x,0.,.06,.6*l/n,.8*w,.24,'Béton gris')
        for s in (-1,1):
            g.box(x,s*(.5*w+.02),.24,l/n-.03,.05,.13,'Blanc')
    for i in range(0,n+1,2):
        for s in (-1,1):
            g.tube((min(l-.1,i*l/n+.05),s*(.5*w-.07),.27),(min(l-.1,i*l/n+.05),s*(.5*w-.07),.42),.03,'Fer',n=6)
    if passerelle:
        f.beam((*passerelle,quai+.03),(a[0]+.4*cos(radians(way)),a[1]+.4*sin(radians(way)),.3),.5,.04,'Ponton')
    c, s = cos(radians(way)), sin(radians(way))
    spots = []
    for _ in range(foule):
        x, y = rng.uniform(.3,l-.2), rng.uniform(-.36,.36)*w
        spots.append((a[0]+x*c-y*s,a[1]+x*s+y*c,.27,rng.choice((1,2,2,3))))
    gens('Pontons • visiteurs',spots,rng,.45)
    boats = f.child(name='Bateaux à quai')
    for t,side,q,coque,voile in bateaux:
        o = side*(.5*w+.19*q+.06)
        amarre(boats.child(a[0]+t*l*c-o*s,a[1]+t*l*s+o*c,0.,way+(180. if side > 0 else 0.)),q,coque,voile,rng)


def pontons(rng):
    ponton((-4.7,-53.),(-8.,-40.6),1.,rng,17,((.3,1,3.,'Coque rouge','Toile rouge'),(.72,1,3.1,'Coque noire','Toile ocre'),(.26,-1,2.8,'Coque bleue','Toile bleue'),(.62,-1,3.,'Coque verte','Toile brique'),(.9,-1,2.3,'Coque noire','Toile écrue')),passerelle=(-4.4,-53.9))
    ponton((10.9,-43.6),(9.6,-35.),1.,rng,12,((.3,-1,3.,'Coque noire','Toile brique'),(.76,-1,2.8,'Coque bleue','Toile ocre')),passerelle=(11.,-44.4))
    ponton((-17.6,-56.8),(-20.4,-46.4),1.,rng,12,((.35,1,3.,'Coque bleue','Toile ocre'),(.75,1,2.7,'Coque rouge','Toile écrue'),(.5,-1,3.1,'Coque noire','Toile rouge')),passerelle=(-17.4,-57.5))
    ponton((20.4,-41.4),(18.8,-41.9),.9,rng,3)


def marina(rng):
    """The yacht harbour below the castle: a long pontoon with fingers."""
    f, boats = Frame('Port du château'), Frame('Port du château • voiliers')
    teintes = ('Bleu','Marine','Rouge','Vert','Jaune','Bleu clair','Marine')
    for x,a,b in ((-6.4,4.3,-4.4),(-3.,2.3,-5.),(.4,2.3,-5.2),(3.8,2.3,-5.),(7.2,2.3,-4.6)):
        f.box(x,.5*(a+b),.11,.34,a-b,.08,'Ponton')
        for i in range(6):
            f.tube((x+.13,a-.6-i*(a-b)/6.4,.1),(x+.13,a-.6-i*(a-b)/6.4,.5),.02,'Blanc',n=4)
        n = int((a-b-.5)/.66)
        for i in range(n):
            for s in (-1,1):
                if rng.random() < .13:
                    continue
                l = rng.uniform(1.15,1.6)
                voilier(boats.child(x+s*(.2+.5*l),b+.35+.66*i,.01,90.+90.*s+rng.uniform(-2.,2.)),l,rng.choice(teintes),rng,robe=rng.choice(('Blanc','Blanc','Blanc','Crème','Marine')))
    f.box(-9.,4.3,.11,9.6,.34,.08,'Ponton')
    for i in range(13):
        for s in (-1,1):
            if rng.random() < .86 and not (s < 0 and i > 8):
                l = rng.uniform(1.2,1.6)
                voilier(boats.child(-13.4+.66*i,4.3+s*(.2+.5*l),.01,90.*s+rng.uniform(-2.,2.)),l,rng.choice(teintes),rng)


def mouettes(rng):
    """Gulls around the masts and over the quay."""
    f = Frame('Mouettes')
    for i in range(30):
        x, d, z = ((rng.uniform(-6.,6.),rng.uniform(-50.,-40.),rng.uniform(1.6,4.4)) if i < 9 else (rng.uniform(-9.,9.),rng.uniform(-34.,-16.),rng.uniform(4.,8.6)) if i < 20
                   else (rng.uniform(-22.,20.),rng.uniform(-30.,0.),rng.uniform(2.4,7.)))
        g, lift, k = f.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.09), .95
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Blanc',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Blanc')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Zinc')


# --- The fair on the quay --------------------------------------------------------------------------

def uni(points):
    """A face without its repeated points."""
    out = []
    for p in points:
        if not out or max(abs(a-b) for a,b in zip(p,out[-1])) > 1e-5:
            out.append(p)
    return out[:-1] if len(out) > 1 and max(abs(a-b) for a,b in zip(out[0],out[-1])) < 1e-5 else out


def stand(f, w, l, h, teintes, quoi, rng, watts=0.):
    """A striped tent, open towards -d, with a counter of crêpes or oysters."""
    for x in (-.5,.5):
        for y in (-.5,.5):
            f.tube((x*w,y*l,0.),(x*w,y*l,h),.028,'Blanc',n=5)
    o, r, r0 = .1, .4*l, max(.05,.5*(w-.85*l))
    n = 2*max(3,round(w/.44))+1
    a, b = .5*w+o, .5*l+o
    def faite(x):
        return max(-r0,min(r0,x*r0/a*1.25)),0.,h+r
    xs = [-a+2.*a*i/n for i in range(n+1)]
    for i,(p,q) in enumerate(zip(xs,xs[1:])):
        c = teintes[i%2]
        f.face(uni([(p,-b,h),(q,-b,h),faite(q),faite(p)]),c)
        f.face(uni([(q,b,h),(p,b,h),faite(p),faite(q)]),c)
        for y,e in ((-b,1),(b,-1)):                # the scalloped edge
            f.face([(p,y,h),(p,y,h-.09),(.5*(p+q),y,h-.17),(q,y,h-.09),(q,y,h)][::e],c)
    m = 2*max(2,round(l/.44))+1
    ys = [-b+2.*b*i/m for i in range(m+1)]
    for i,(p,q) in enumerate(zip(ys,ys[1:])):
        c = teintes[i%2]
        f.face([(a,p,h),(a,q,h),(r0,0.,h+r)],c)
        f.face([(-a,q,h),(-a,p,h),(-r0,0.,h+r)],c)
        f.face([(a,p,h-.12),(a,q,h-.12),(a,q,h),(a,p,h)],c)
        f.face([(-a,q,h-.12),(-a,p,h-.12),(-a,p,h),(-a,q,h)],c)
    f.box(0.,.5*l-.02,.5*h,w-.06,.03,h-.02,teintes[0])
    for s in (-1,1):
        f.box(s*(.5*w-.02),.2*l,.5*h,.03,.56*l,h-.02,teintes[1])
    y = -.5*l+.16
    f.box(0.,y,.2,.92*w,.3,.4,'Vélum blanc')
    f.box(0.,y,.415,.96*w,.36,.03,'Bois')
    k = int(.9*w/.3)
    for i in range(k):
        x = ((i+.5)/k-.5)*.88*w
        if quoi == 'crêpes':
            f.tube((x,y,.43),(x,y,.46),.11,'Fer',n=12)
            f.tube((x,y,.46),(x,y,.468),.1,'Paille',n=12)
        else:
            f.box(x,y,.46,.24,.26,.07,'Osier')
            for _ in range(5):
                f.lump(x+rng.uniform(-.08,.08),y+rng.uniform(-.09,.09),.505,.04,.032,.018,rng.choice(('Zinc','Granit gris','Blanc')),n=6,bands=2)
            f.lump(x+.06,y-.08,.53,.022,.022,.022,'Jaune',n=5,bands=2)
    if quoi == 'crêpes':
        for i in range(4):
            f.tube((-.36*w+.09*i,y+.11,.43),(-.36*w+.09*i,y+.11,.6),.022,'Cidre',.012,n=6)
    for i in range(2):
        personne(f.child((i-.5)*.45*w,.04*l,0.,rng.uniform(-14.,14.)),rng,.5,habit='Blanc' if quoi == 'crêpes' else 'Bleu')
    if watts:
        f.light('Stands',(0.,-.1*l,.82*h),watts,.16,'ffc27c',(0.,-.55*l,.2))


def manege(f, r, h, rng):
    """The carousel, all gold, white and red, with horses in two rings."""
    rond(f,[(0.,1.06*r),(.1,1.06*r)],'Brique',28)
    rond(f,[(.1,1.02*r),(.15,1.02*r)],'Bois',28)
    low, haut = .15, .66*h
    n = 12
    for i in range(n):                             # the drum with its mirrors
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        p, q = (.28*r*cos(a),.28*r*sin(a)), (.28*r*cos(b),.28*r*sin(b))
        f.face([(*p,low),(*q,low),(*q,haut),(*p,haut)],('Jaune','Vélum blanc','Rouge','Vélum blanc')[i%4])
    n = 24
    e, g, top = 1.12*r, .3*r, (0.,0.,h)
    for i in range(n):
        a, b, m = 2*pi*i/n, 2*pi*(i+1)/n, 2*pi*(i+.5)/n
        p, q, o = ((cos(v),sin(v)) for v in (a,b,m))
        c = ('Vélum rouge','Vélum blanc')[i%2]
        zc, zg = haut+.09*h, haut+.24*h
        f.face([(e*p[0],e*p[1],zc),(e*q[0],e*q[1],zc),(g*q[0],g*q[1],zg),(g*p[0],g*p[1],zg)],c)
        f.face([(g*p[0],g*p[1],zg),(g*q[0],g*q[1],zg),(0.,0.,.97*h)],c)
        f.face([(e*p[0],e*p[1],haut-.015*h),(e*o[0],e*o[1],haut-.06*h),(e*q[0],e*q[1],haut-.015*h),(e*q[0],e*q[1],zc),(e*p[0],e*p[1],zc)],('Jaune','Blanc')[i%2])
        if i%2:
            f.lump(e*p[0]*1.01,e*p[1]*1.01,haut+.035*h,.045,.045,.045,'Fanal',n=6,bands=3)
        f.face([(.28*r*q[0],.28*r*q[1],haut),(.28*r*p[0],.28*r*p[1],haut),(e*p[0],e*p[1],haut-.01),(e*q[0],e*q[1],haut-.01)][::-1],'Vélum jaune')
    f.lump(0.,0.,.985*h,.05,.05,.06,'Laiton',n=8)
    for i in range(16):
        ring, k = (.86,1.) if i%2 else (.58,.9)
        a = 2*pi*i/16+.1
        x, y, z = ring*r*cos(a), ring*r*sin(a), low+.2+.1*sin(2.3*i)
        f.tube((x,y,low),(x,y,haut),.014,'Laiton',n=4)
        c = f.child(x,y,z,degrees(a)+90.)          # the horse looks along +x of its frame
        tone = ('Blanc','Noir','Blanc','Ocre')[i%4]
        c.lump(0.,0.,.1*k,.17*k,.065*k,.075*k,tone,n=8,bands=4)
        c.tube((.12*k,0.,.13*k),(.21*k,0.,.27*k),.05*k,tone,.032*k,n=6)
        c.lump(.25*k,0.,.28*k,.07*k,.032*k,.036*k,tone,n=6,bands=3)
        for u in (-.11,.11):
            for s in (-1,1):
                c.tube((u*k,s*.03*k,.06*k),((u+(.07 if u > 0 else -.06))*k,s*.03*k,-.1*k),.02*k,tone,.012*k,n=4)
        c.tube((-.16*k,0.,.13*k),(-.24*k,0.,.02*k),.024*k,'Osier',.008*k,n=4)
        c.box(0.,0.,.172*k,.1*k,.1*k,.02*k,('Rouge','Bleu','Vert')[i%3])
        if i%3:
            personne(c.child(0.,0.,.09*k,90.),rng,.3,True)
    f.light('Manège',(0.,-.62*r,.6*h),16.,.3,'ffcf8f',(0.,-1.3*r,.1))
    f.light('Manège • toit',(-.5*r,-1.7*r,h),14.,.25,'ffcf8f',(0.,0.,.7*h))


def casier(f, l=.34):
    """A lobster pot: hoops and slats with a dark net over them."""
    w, h, n = .7*l, .62*l, 5
    arc = [(.5*w*cos(pi*i/n),h*sin(pi*i/n)) for i in range(n+1)]
    for (a,b),(c,e) in zip(arc,arc[1:]):
        f.face([(.5*l,a,b),(.5*l,c,e),(-.5*l,c,e),(-.5*l,a,b)],'Filet')
    for s in (-1,1):
        f.face([(s*.5*l,a,b) for a,b in (arc if s > 0 else arc[::-1])],'Filet')
    for x in (-.5,0.,.5):
        f.line([(x*l,1.04*a,1.04*b) for a,b in arc],.016*l/.34,'Osier',n=3)
    for a,b in (arc[1],arc[2],arc[3],arc[4]):
        f.tube((-.52*l,1.05*a,1.05*b),(.52*l,1.05*a,1.05*b),.012*l/.34,'Osier',n=3)


def tas_de_casiers(f, n, m, k, rng):
    for z in range(k):
        for i in range(n-(z+1)//2):
            for j in range(m):
                casier(f.child((i-.5*(n-1)+.25*(z%2))*.38,(j-.5*(m-1))*.28,.06+.2*z,rng.uniform(-6.,6.)))
    f.box(0.,0.,.03,n*.4,m*.31,.06,'Bois')


def sonneur(f, rng, quoi):
    """One of the pipers, all black and white, with a round hat."""
    h = .52
    personne(f,rng,h,habit='Noir',jambes='Noir')
    f.tube((0.,.01*h,.955*h),(0.,.01*h,1.02*h),.085*h,'Noir',.075*h,n=8)
    f.box(0.,-.115*h,.62*h,.09*h,.02*h,.24*h,'Blanc')
    for s in (-1,1):
        f.tube((s*.05*h,0.,.01),(s*.05*h,0.,.13*h),.058*h,'Blanc',n=5)
    if quoi == 'biniou':
        f.lump(.13*h,-.1*h,.6*h,.12*h,.08*h,.1*h,rng.choice(('Bleu','Rouge','Bleu')),n=7,bands=4)
        for o in (-.05,.02,.09):
            f.tube((.12*h,-.03*h,.68*h),((.16+.6*o)*h,.12*h,(1.1+.9*o)*h),.012*h,'Noir',.016*h,n=4)
        f.tube((.04*h,-.16*h,.6*h),(-.02*h,-.18*h,.42*h),.012*h,'Bois',n=4)
    elif quoi == 'bombarde':
        f.tube((0.,-.08*h,.86*h),(0.,-.36*h,.7*h),.014*h,'Noir',.03*h,n=5)
    elif quoi == 'caisse':
        f.tube((0.,-.17*h,.36*h),(0.,-.17*h,.54*h),.13*h,'Blanc',n=12)
        f.tube((0.,-.17*h,.54*h),(0.,-.17*h,.55*h),.135*h,'Rouge',n=12)
    else:
        f.tube((-.09*h,-.24*h,.5*h),(.09*h,-.24*h,.5*h),.22*h,'Blanc',n=14)


def ancre(f, h):
    """An old anchor as a monument on the quay."""
    f.box(0.,0.,.06,1.1*h,.5*h,.12,'Granit taillé')
    f.tube((0.,0.,.16),(0.,.12*h,h),.04*h,'Fer',.03*h,n=8)
    arc = [(.44*h*sin(a),0.,.62*h-.46*h*cos(a)) for a in np.linspace(-1.2,1.2,11)]
    f.line(arc,.038*h,'Fer',n=6)
    for s in (-1,1):
        x, _, z = arc[-1 if s > 0 else 0]
        f.shape([(x+s*.05*h,-.09*h,z+.1*h),(x+s*.05*h,.09*h,z+.1*h),(x-s*.13*h,-.05*h,z-.02*h),(x-s*.13*h,.05*h,z-.02*h),(x-s*.02*h,0.,z-.09*h)],[(0,1,3,2)[::-s],(0,2,4)[::-s],(1,4,3)[::-s],(0,4,1)[::-s]],'Fer')
    f.tube((-.42*h,.1*h,.86*h),(.42*h,.1*h,.86*h),.036*h,'Bois',n=8)
    ring = [(.1*h*cos(2*pi*i/12),.13*h,1.06*h+.1*h*sin(2*pi*i/12)) for i in range(13)]
    f.line(ring,.018*h,'Fer',n=5)


def tablee(f, rng, monde=6):
    """A long table with benches, where people eat."""
    f.box(0.,0.,.27,1.3,.34,.035,'Vergue')
    for s in (-1,1):
        f.box(s*.5,0.,.13,.05,.3,.25,'Bois')
        f.box(0.,s*.32,.15,1.3,.14,.03,'Vergue')
        for x in (-.5,.5):
            f.box(x,s*.32,.07,.05,.12,.14,'Bois')
    for i in range(monde):
        s = -1 if i%2 else 1
        personne(f.child(-.48+.32*(i//2)+rng.uniform(-.04,.04),s*.32,.05,0. if s > 0 else 180.),rng,.48,True)
    for i in range(5):
        x, y = rng.uniform(-.55,.55), rng.uniform(-.1,.1)
        if i%2:
            f.tube((x,y,.29),(x,y,.4),.018,'Cidre',.01,n=5)
        else:
            f.tube((x,y,.288),(x,y,.3),.055,'Blanc',n=8)


def tonneaux(f, rng):
    """Barrels, coiled rope and a heap of nets."""
    for i,(x,y) in enumerate(((0.,0.),(.3,.05),(.13,.27))):
        rond(f,[(0.,.11),(.17,.14),(.34,.11)],'Bois',10,x=x,d=y)
        for z in (.06,.27):
            couronne(f,.1,.137,z,z+.025,'Fer',10,x=x,d=y)
    for i in range(3):
        couronne(f,.1,.2-.02*i,.05*i,.05*i+.05,'Osier',12,x=-.42,d=.05)
    for i in range(6):
        f.lump(.75+rng.uniform(-.2,.2),rng.uniform(-.12,.2),.07,.17,.15,.1,rng.choice(('Filet','Filet','Turquoise')),rng,n=6)
    for i in range(4):
        f.lump(.72+rng.uniform(-.2,.2),rng.uniform(-.12,.16),.17,.035,.035,.035,'Orange',n=6)


def bord(x):
    """The edge of the near quay at x."""
    return float(np.interp(x,[p[0] for p in pres_du_bord],[p[1] for p in pres_du_bord]))


def fete(rng):
    """Everything on the near quay."""
    f = Frame('Fête • stands',0.,0.,quai)
    rouge, bleu, jaune, vert = (('Vélum rouge','Vélum blanc'),('Vélum bleu','Vélum blanc'),('Vélum jaune','Vélum blanc'),('Vélum vert','Vélum blanc'))
    for x,d,turn,w,teintes,quoi,watts in (
            (-3.9,-59.4,14.,2.5,rouge,'crêpes',9.), (-7.1,-60.6,14.,2.3,bleu,'huîtres',7.), (-10.5,-61.4,12.,2.5,jaune,'crêpes',7.), (-14.,-62.4,14.,2.3,rouge,'huîtres',6.), (-17.6,-63.2,12.,2.5,vert,'crêpes',6.), (-21.4,-64.,12.,2.4,bleu,'crêpes',0.),
            (9.3,-53.4,-12.,2.4,bleu,'huîtres',7.), (12.8,-52.6,-14.,2.4,rouge,'crêpes',7.), (16.4,-51.4,-12.,2.4,jaune,'huîtres',6.), (20.,-50.6,-14.,2.5,vert,'crêpes',6.), (23.8,-49.4,-12.,2.4,rouge,'crêpes',0.),
            (3.6,-65.4,-8.,2.6,bleu,'crêpes',8.), (.3,-66.,3.,2.4,jaune,'huîtres',0.), (7.2,-64.4,-10.,2.4,rouge,'crêpes',0.), (-3.4,-67.,8.,2.4,vert,'crêpes',0.), (11.,-62.8,-12.,2.4,vert,'huîtres',0.), (-12.,-69.4,10.,2.5,bleu,'crêpes',0.), (15.,-61.4,-12.,2.4,jaune,'crêpes',0.)):
        stand(f.child(x,d,0.,turn),w,1.5,1.12,teintes,quoi,rng,watts)
    manege(Frame('Manège',4.9,-56.2,quai),1.5,2.7,rng)
    pots = Frame('Casiers',0.,0.,quai+.005)
    for x,o,turn,n,m,k in ((-1.4,1.,12.,5,2,3),(.7,.9,16.,3,2,2),(-9.6,1.1,14.,5,2,3),(-23.,1.1,14.,4,2,2),(15.6,1.1,16.,5,2,3),(17.9,1.,16.,3,2,2)):
        tas_de_casiers(pots.child(x,bord(x)-o,0.,turn),n,m,k,rng)
    ancre(Frame('Ancre',-6.3,-56.,quai,24.),1.5)
    bagad = Frame('Bagad',.7,-57.4,quai,-26.)
    for j,line in enumerate((('bombarde',)*4,('biniou',)*4,('biniou',)*4,('caisse','caisse','grosse','caisse'))):
        for i,quoi in enumerate(line):
            sonneur(bagad.child((i-1.5)*.42+rng.uniform(-.02,.02),.56*j,0.,rng.uniform(-6.,6.)),rng,quoi)
    q = bagad.child(-.1,-.8,0.)
    sonneur(q,rng,'bombarde')
    drapeau(bagad.child(.6,-.7,0.),2.1,.95,droit=None,cap=degrees(vent)+20.)
    # Masts along the edge with flags of the country and the region, and strings of signal flags between them.
    poles = Frame('Mâts de la fête')
    tops = []
    for i,x in enumerate((-25.,-21.4,-17.8,-14.2,-10.8,-7.6,-3.7,-1.6,2.,5.5,9.2,12.6,16.2,19.8,23.4,27.)):
        d = bord(x)-(.55 if x != -3.7 else .9)
        h = 2.9
        poles.tube((x,d,quai),(x,d,quai+h),.034,'Blanc',.022,n=6)
        tops.append((x,d,quai+.9*h))
        if i%2:
            drapeau(poles.child(x,d,quai),h+.75,.95,droit=None,cap=degrees(vent)+15.)
        else:
            drapeau(poles.child(x,d,quai),h+.75,.95,cap=degrees(vent)+15.)
    pavois(Frame('Pavois'),tops,rng,.3,.19,.5)
    bits = Frame('Bittes d’amarrage')
    for i in range(27):
        x = -26.+2.05*i
        if abs(x+2.5) > .5 and abs(x-10.1) > .5:
            bitte(bits,x,bord(x)-.24)
    lamps = Frame('Lampadaires • Fête')
    for x,o in ((-24.,2.4),(-19.4,2.4),(-12.3,2.3),(-5.4,3.),(2.6,2.4),(7.6,2.6),(14.4,2.4),(19.2,2.4),(26.,2.4)):
        lampadaire(lamps.child(x,bord(x)-o,quai,20.),2.,9. if abs(x) < 20. else 0.)
    seats = Frame('Bancs')
    for x,o,turn in ((-13.,1.,194.),(-4.9,1.5,200.),(3.6,1.,195.),(6.6,.95,195.),(12.,1.,195.),(21.4,1.,195.),(-20.,1.,195.)):
        g = seats.child(x,bord(x)-o,quai,turn)
        banc(g)
        for s in (-.2,.18):
            if rng.random() < .8:
                personne(g.child(s,-.02,.0),rng,.5,True)
    tables = Frame('Fête • tables')
    places = ((-2.2,-62.,16.),(-.4,-62.9,10.),(2.6,-61.6,-12.),(-6.3,-63.6,14.),(6.6,-60.6,-14.),(8.6,-57.6,-10.),(11.6,-56.6,-14.),(-9.2,-65.,12.),(-13.2,-66.2,12.),(15.4,-55.8,-10.),(19.,-55.,-12.),(-18.4,-67.,14.),(-4.6,-64.6,8.),(4.5,-68.4,-8.))
    for x,d,turn in places:
        tablee(tables.child(x,d,quai,turn),rng,rng.choice((5,6,7)))
    casks = Frame('Fête • tonneaux')
    for x,o,turn in ((-3.4,3.6,20.),(8.4,1.5,30.),(-15.4,1.3,10.),(13.4,1.4,-20.),(22.4,1.3,0.)):
        tonneaux(casks.child(x,bord(x)-o,quai,turn),rng)
    # A ring of listeners round the pipers, and families at the carousel.
    ring = Frame('Fête • public')
    for i in range(44):
        a, r = rng.uniform(-35.,215.), rng.uniform(1.75,2.5)
        x, d = .5+r*cos(radians(a)), -56.7+.86*r*sin(radians(a))
        if d < bord(x)-.5 and hypot(x-4.9,d+56.2) > 1.95:
            personne(ring.child(x,d,quai,a+270.+rng.uniform(-20.,20.)),rng,.5)
    for i in range(22):
        a, r = rng.uniform(150.,390.), rng.uniform(1.95,2.5)
        x, d = 4.9+r*cos(radians(a)), -56.2+r*sin(radians(a))
        personne(ring.child(x,d,quai,a+270.+rng.uniform(-25.,25.)),rng,rng.choice((.5,.5,.36)))
    spots = []
    for _ in range(58):                            # people at the edge, looking at the ships
        x = rng.uniform(-25.,26.) if _ < 34 else rng.uniform(-7.5,9.)
        if all(abs(x-a) > w for a,w in ((-1.4,1.25),(.7,.85),(-9.6,1.25),(-23.,1.05),(15.6,1.25),(17.9,.85),(-2.5,.4))):     # not among the lobster pots
            spots.append((x,bord(x)-rng.uniform(.45,.8),quai,1))
    away = Frame('Fête • badauds')
    for x,d,z,_ in spots:
        personne(away.child(x,d,z,180.+rng.uniform(-40.,40.)),rng,.5)
    crowd = []
    while len(crowd) < 128:
        x, d = rng.uniform(-24.,26.) if len(crowd) < 80 else rng.uniform(-7.,8.), rng.uniform(-70.,-45.)
        if d > bord(x)-.95 or hypot(x-4.9,d+56.2) < 2. or hypot(x-.7,d+56.6) < 1.8 or hypot(x+6.3,d+56.) < 1.1:
            continue
        if any(abs(x-a) < 1.6 and -.9 < d-b < 1.1 for a,b in tentes) or any(hypot(x-a,d-b) < 1.05 for a,b,_ in places):
            continue
        crowd.append((x,d,quai,rng.choice((1,2,2,3,3))))
    gens('Fête • visiteurs',crowd,rng)


tentes = ((-3.9,-59.4),(-7.1,-60.6),(-10.5,-61.4),(-14.,-62.4),(-17.6,-63.2),(-21.4,-64.),(9.3,-53.4),(12.8,-52.6),(16.4,-51.4),(20.,-50.6),(23.8,-49.4),(3.6,-65.4),(.3,-66.),(7.2,-64.4),(-3.4,-67.),(11.,-62.8),(-12.,-69.4),(15.,-61.4))


# --- The shores ------------------------------------------------------------------------------------

def rive(x):
    """The west bank: from the cliff at the narrows past the naval yard and the Tanguy tower up the river."""
    return np.interp(x,(-5.9,-5.3,-4.6,-3.6,-2.,-1.,1.,3.,5.,7.,9.,11.,12.2,13.4,15.,17.,19.5,23.,30.,48.),(60.,48.,44.,40.5,36.,34.,32.,30.,28.6,27.4,26.4,26.2,27.,30.,34.,38.5,44.,51.,60.,64.))


mur = [(12.4,5.2),(12.6,9.4),(13.4,14.),(15.5,19.4),(17.2,23.4),(18.9,28.),(21.,33.),(24.4,41.),(30.,50.)]      # the wall of the city centre above the river


def rempart_est(d):
    """Where that wall runs at this depth."""
    return np.interp(d,[q for _,q in mur],[x for x,_ in mur])


def plateau(x, d):
    """Height of the west bank above the water. It falls towards the cliff at the narrows, and with the distance to the line of the horizon."""
    return np.minimum(np.interp(x,(-5.9,-5.,-4.2,-3.,0.),(.8,1.25,1.5,1.9,2.6)),np.interp(d,(24.,32.,45.,64.,96.),(2.4,2.2,1.9,1.6,1.25)))


def terre(x, d):
    """Height of the ground on both banks, for houses."""
    if d < 50. and x > rempart_est(d):
        return mer(d)+2.3
    inland = d-float(rive(x))
    return mer(d)+float(np.interp(inland,(-.2,.0,.9,2.2,3.6),(-.4,.12,.16,.75,1.)))*(float(plateau(x,d)) if inland > .9 else 1.)


def rivage():
    """The land on both banks: cliffs and heath at the narrows, quays by the naval yard, slopes along the river."""
    noms = ['Roche claire','Roche','Lande','Gazon','Béton gris']
    for name in noms[:4]:
        bd._fade(material(name),(14.,0.,70.,.3),.05)
    def nappe(name, X, D, Z, choix):
        n, m = X.shape
        points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),Z.ravel()),1).tolist()]
        i, j = (a.ravel() for a in np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij'))
        ob = mesh(name,points,np.stack((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1),1).tolist(),noms,True)
        ob.data.polygons.foreach_set('material_index',choix(X,D,Z)[:-1,:-1].astype(np.int32).ravel())
    # West bank, from the foot of the slope inland.
    x = np.concatenate((np.arange(-5.85,-2.,.07),np.arange(-2.,13.,.2),np.arange(13.,46.,.5)))
    s = np.concatenate((np.arange(-.4,3.6,.16),np.arange(3.6,12.,.7),np.arange(12.,31.,3.)))
    X, W = np.meshgrid(x,s,indexing='ij')
    edge = rive(x)[:,None]+.35*bd._fractal(1.1*X,0.*X+4.,61,3)*(X < -3.)
    D = np.minimum(edge+W,63.4+.002*W)              # beyond this line the city is painted
    rock = ease((-2.6-X)/1.)                       # the cliffs give way to the yard
    rough = bd._fractal(1.7*X,1.5*W,62,4)
    cliff = np.interp(W+.35*rough,(-.4,-.05,.5,1.1,1.9,3.2),(-.4,.02,.42,.74,.95,1.))*plateau(X,D)
    yard = np.interp(W,(-.4,-.02,.0,.9,2.2,3.6),(-.5,-.4,.14,.16,.75,1.))
    yard = np.where(W > .9,.16+(yard-.16)/.84*(plateau(X,D)-.16),yard)
    level = np.vectorize(mer)(D)
    Z = level+cliff*rock+yard*(1.-rock)+.05*rough*rock
    def ouest(X, D, Z):
        steep = np.gradient(Z-level,axis=1)/np.maximum(.05,np.gradient(D,axis=1))
        out = np.where(steep > .85-.5*rough,np.where(rough > .1,1,0),2)
        out = np.where(rock < .5,np.where(W < .85,4,3),out)
        return np.where((rock >= .5) & (Z-level < .14),1,out)
    nappe('Bank',X,D,Z,ouest)
    # The ground of the city centre, and its wall along the river.
    d = np.arange(5.2,50.1,.8)
    t = np.linspace(0.,1.,15)**1.6
    D, T = np.meshgrid(d,t)
    X = rempart_est(D)+(48.-rempart_est(D))*T
    nappe('Bank',X,D,np.vectorize(mer)(D)+2.3,lambda X,D,Z: 3+0*X)
    f = Frame('Rempart est')
    line = [(x,d) for x,d in zip(rempart_est(np.arange(5.2,42.,1.2)).tolist(),np.arange(5.2,42.,1.2).tolist())]
    for (a,b),(c,e) in zip(line,line[1:]):
        f.face([(c,e,mer(e)-.3),(a,b,mer(b)-.3),(a,b,mer(b)+2.36),(c,e,mer(e)+2.36)],'Granit gris')
        f.beam((a,b,mer(b)+2.4),(c,e,mer(e)+2.4),.24,.1,'Granit taillé')


def tour_tanguy(rng):
    """The round tower on the far bank: granite, a low battlement and a tall slate cone."""
    x, d = 9.75,27.5
    z = mer(d)
    f = Frame('Tour Tanguy',x,d,z,8.)
    rond(f,[(-.4,1.12),(.3,1.02),(.75,.94)],'Roche',16,dessus=True)
    rond(f,[(.6,.84),(1.,.78),(2.35,.76)],'Granit doré',26,dessus=False)
    rond(f,[(2.35,.76),(2.42,.86),(2.66,.86)],'Granit taillé',26)
    k = 20
    for i in range(k):
        a = 2*pi*(i+.5)/k
        g = f.child(.8*cos(a),.8*sin(a),0.,degrees(a)+90.)
        g.box(0.,0.,2.74,.15,.1,.16,'Granit taillé')
    rond(f,[(2.6,.66),(2.9,.66)],'Granit doré',22,dessus=False)
    rond(f,[(2.88,.74),(3.4,.42),(4.1,.02)],'Ardoise',22,dessus=False)
    f.tube((0.,0.,4.06),(0.,0.,4.4),.012,'Fer',n=4)
    for a,z_,w,h in ((-94.,1.5,.1,.2),(-60.,1.86,.1,.18),(-124.,1.9,.1,.18),(-80.,2.1,.09,.16)):
        r = radians(a)
        fenetre(f.child(.775*cos(r),.775*sin(r),0.,a+90.),0.,z_,w,h,rng,True)
    a = Frame('Tour Tanguy • logis',x+1.3,d+.1,z,6.)
    a.box(0.,0.,.62,1.1,.8,1.4,'Enduit crème')
    for i in (-.3,.08,.38):
        for j in (.55,.98):
            fenetre(a.child(0.,-.4,0.),i,j,.11,.17,rng)
    toit_en_croupe(a,1.1,.8,1.32,.42)
    f.light('Tour Tanguy',(-.6,-2.1,.5),16.,.2,'ffd79c',(0.,0.,2.))


def pont_levant():
    """The lift bridge: two pairs of tall concrete pylons with a steel span between them that rises like a lift."""
    a, b = (12.35,27.7), (17.3,24.7)
    way = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    f = Frame('Pont de Recouvrance',a[0],a[1],0.,way)
    l = hypot(b[0]-a[0],b[1]-a[1])
    z0, dz = mer(27.7), (mer(24.7)-mer(27.7))
    tab = z0+2.42
    haut = z0+5.5
    pale, trim = bd._matter('ddd8cc',.08,.04,shade=.88,grain=1.).name, bd._matter('b9b4a8',.08,.04).name
    steel, dark = bd._matter('6f8f9a',.08,.04).name, bd._matter('4a5a62',.08,.04).name
    for i,x in enumerate((0.,l)):
        zb = z0+dz*i-.4
        for s in (-1,1):
            g = f.child(x,s*.62,0.)
            low, up = .23, .17                     # the pylons taper a little
            for k in range(6):
                p, q = zb+(haut-zb)*k/6, zb+(haut-zb)*(k+1)/6
                r, t = low+(up-low)*k/6, low+(up-low)*(k+1)/6
                g.shape([(u*r,v*1.05*r,p) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(u*t,v*1.05*t,q) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],pale)
            g.box(0.,0.,haut+.02,2.3*up,2.4*up,.06,trim)
            g.box((.16 if i == 0 else -.16),0.,.5*(tab+haut),.05,.09,haut-tab-.2,dark)      # the rails of the lift
        f.box(x,0.,haut-.18,.3,1.24,.36,pale)
        f.box(x,0.,tab+1.2,.2,1.1,.16,pale)
        f.box(x+(-.5 if i == 0 else .5),0.,tab-.5,1.2,1.5,1.1,trim)
    f.box(.5*l,0.,tab-.02,l+2.6,1.2,.07,'Béton gris')
    for s in (-1,1):                               # the span is a box with ribs
        f.box(.5*l,s*.5,tab-.15,l-.3,.09,.24,steel)
        f.tube((-.6,s*.6,tab+.2),(l+.6,s*.6,tab+.2),.016,steel,n=4)
        for i in range(19):
            x = -.5+(l+1.)*i/18
            f.tube((x,s*.6,tab),(x,s*.6,tab+.2),.012,steel,n=4)
    for x in (.8,2.,3.2,4.4):
        f.tube((x,.5,tab),(x,.5,tab+.62),.014,dark,n=4)
        f.lump(x,.42,tab+.62,.035,.035,.03,'Fanal',n=6)
    t = f.child(.5*l+.5,-.12,tab+.015)             # the tram
    for i in range(3):
        t.box((i-1)*.56,0.,.19,.53,.24,.3,'Blanc')
        for s in (-1,1):
            panneau(t.child((i-1)*.56,s*.12,0.,90.+90.*s),0.,-.004,.23,.46,.13,vitres[3])
        t.box((i-1)*.56,0.,.355,.5,.2,.03,'Vert')
    f.light('Pont de Recouvrance',(.35*l,-1.6,tab+.6),12.,.2,'e4ecff',(0.,0.,haut-.6))
    f.light('Pont de Recouvrance',(.7*l,-1.8,tab+.6),12.,.2,'e4ecff',(l,0.,haut-.6))


def phare_du_petit_minou(rng):
    """The lighthouse at the end of its causeway of stone with two arches, moved nearer."""
    x, d = -7.5, 49.2
    z = mer(d)
    pierre = bd._matter('d9cbae',.12,.05,shade=.84,grain=1.6).name
    sombre = bd._matter('8d8470',.12,.05,shade=.8).name
    rouge = bd._matter('c8392c',.1,.04).name
    clair = bd._matter('efe6d2',.1,.04,shade=.9).name
    creme = bd._matter('e6dac0',.1,.04,shade=.88).name
    tons = [bd._matter(t,.14,.05,shade=.7,grain=2.4).name for t in ('b19c78','8d7c61','6a5c4b','4e443a')]
    f = Frame('Phare du Petit Minou',x,d,z)
    rocks = Frame('Phare du Petit Minou • rochers')
    for i in range(34):                            # the rocks it stands on
        a, r = rng.uniform(0.,2*pi), rng.uniform(.1,1.05)
        s = rng.uniform(.24,.46)
        rocks.lump(x+1.12*r*cos(a),d+.8*r*sin(a),z+.24*(1.-.8*r),s,s*.8,s*rng.uniform(.6,.95),tons[min(3,int(rng.uniform(0.,2.2)+1.4*r))],rng,n=7,bands=4)
    n = 16                                         # the round platform with its wall
    rond(f,[(.05,.62),(.5,.58)],pierre,n)
    couronne(f,.52,.6,.5,.66,clair,n)
    r0, r1, h = .31, .2, 2.75
    m = 7
    for i in range(m):
        a, b = i/m, (i+1)/m
        rond(f,[(.5+a*h,r0+(r1-r0)*a),(.5+b*h,r0+(r1-r0)*b)],clair if i%2 else creme,18,dessus=False)
    top = .5+h
    rond(f,[(top,r1),(top+.09,r1+.11),(top+.14,r1+.11)],sombre,18)
    couronne(f,r1+.075,r1+.1,top+.14,top+.27,rouge,18)
    rond(f,[(top+.14,.15),(top+.3,.15)],rouge,14)
    rond(f,[(top+.3,.13),(top+.54,.13)],'Lanterne de phare',12)
    rond(f,[(top+.54,.185),(top+.68,.11),(top+.78,.02)],rouge,14)
    f.tube((0.,0.,top+.74),(0.,0.,top+.98),.014,rouge,n=4)
    for a,t in ((-100.,.18),(-100.,.45),(-100.,.72)):
        r = radians(a)
        q = r0+(r1-r0)*t
        panneau(f.child((q+.006)*cos(r),(q+.006)*sin(r),0.,a+90.),0.,0.,.5+t*h,.07,.13,sombre)
    f.box(.36,.16,.78,.42,.4,.56,clair)            # the keeper's annexe
    f.shape([(.13,-.06,1.06),(.59,-.06,1.06),(.59,.38,1.06),(.13,.38,1.06),(.13,.16,1.26),(.59,.16,1.26)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],sombre)
    # The causeway to the cliff.
    a, b = (x+.5,d+.02), (-5.06,d+.3)
    l = hypot(b[0]-a[0],b[1]-a[1])
    g = Frame('Phare du Petit Minou • digue',a[0],a[1],z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    lo, hi, w = -.2, .56, .24
    arches = ((.3*l,.23),(.68*l,.23))
    xs = sorted({0.,l}|{c+r*cos(pi*i/8) for c,r in arches for i in range(9)})
    def sous(u):
        return max([lo]+[.1+sqrt(max(0.,r*r-(u-c)**2)) for c,r in arches if abs(u-c) < r+1e-6 and r*r-(u-c)**2 >= -1e-6])
    for p,q in zip(xs,xs[1:]):
        o = .5*(p+q)
        inside = any(abs(o-c) < r for c,r in arches)
        zp, zq = (sous(p),sous(q)) if inside else (lo,lo)
        for s in (-1,1):
            g.face([(p,s*w,zp),(q,s*w,zq),(q,s*w,hi),(p,s*w,hi)][::-s],pierre)
        if inside:
            g.face([(p,-w,zp),(p,w,zp),(q,w,zq),(q,-w,zq)],sombre)
    g.face([(0.,-w,hi),(l,-w,hi),(l,w,hi),(0.,w,hi)],pierre)
    for s in (-1,1):
        g.box(.5*l,s*(w-.03),hi+.06,l,.05,.13,clair)
    f.light('Phare du Petit Minou',(-.7,-1.5,.8),9.,.15,'ffe0ae',(0.,0.,2.))


def digue(name, points, rng, feu=None, w=.9):
    """A breakwater: rubble slopes below a walkway of concrete, a light on its head."""
    line = []
    for (a,b),(c,e) in zip(points,points[1:]):
        n = max(1,round(hypot(c-a,e-b)/.62))
        line += [(a+(c-a)*i/n,b+(e-b)*i/n,atan2(e-b,c-a)) for i in range(n)]
    line.append((*points[-1],line[-1][2]))
    f, k = Frame(name), Frame(name+' • enrochement')
    def cote(p, o, z):
        return p[0]+o*sin(p[2]),p[1]-o*cos(p[2]),mer(p[1])+z
    h = .27
    for a,b in zip(line,line[1:]):
        for s in (-1,1):
            quad = [cote(a,s*1.05*w,-.3),cote(b,s*1.05*w,-.3),cote(b,s*.42*w,h-.06),cote(a,s*.42*w,h-.06)]
            f.face(quad if s > 0 else quad[::-1],'Enrochement')
        f.face([cote(a,.46*w,h),cote(b,.46*w,h),cote(b,-.46*w,h),cote(a,-.46*w,h)],'Béton')
        for s in (-1,1):
            quad = [cote(a,s*.46*w,h-.16),cote(b,s*.46*w,h-.16),cote(b,s*.46*w,h),cote(a,s*.46*w,h)]
            f.face(quad if s > 0 else quad[::-1],'Béton gris')
        quad = [cote(a,-.46*w,h),cote(b,-.46*w,h),cote(b,-.46*w,h+.1),cote(a,-.46*w,h+.1)]
        f.face(quad,'Béton')                       # a low wall against the bay
        f.face([cote(a,-.46*w,h+.1),cote(b,-.46*w,h+.1),cote(b,-.62*w,h+.1),cote(a,-.62*w,h+.1)],'Béton')
        for s,n in ((1,7),(-1,2)):
            for _ in range(n):
                t, o = rng.random(), rng.uniform(.5,1.12)*w
                x, d, z = cote((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]),s*o,h-.03-.44*(o-.42*w))
                r = rng.uniform(.12,.22)
                k.lump(x,d,z,r,r*rng.uniform(.8,1.1),r*.75,rng.choice(('Enrochement','Enrochement','Roche claire','Béton gris')),rng,n=5,bands=3)
    if feu:
        x, d, _ = line[-1]
        g = f.child(x,d,mer(d))
        rond(g,[(-.4,1.05*w),(h+.02,.8*w)],'Béton',16)
        tone, k = 'Rouge' if feu == 'Feu rouge' else 'Vert', .76
        rond(g,[(h,.24*k),(h+.62*k,.19*k)],'Blanc',14)
        rond(g,[(h+.62*k,.19*k),(h+1.14*k,.16*k)],tone,14)
        rond(g,[(h+1.14*k,.25*k),(h+1.18*k,.25*k)],'Blanc',14)
        rond(g,[(h+1.18*k,.1*k),(h+1.36*k,.1*k)],feu,10)
        rond(g,[(h+1.36*k,.15*k),(h+1.5*k,.02*k)],tone,10)
        g.light(name,(0.,-.6,h+1.1),4.,.12,'ff5a48' if feu == 'Feu rouge' else '5af0b0')


def base_navale(rng):
    """The naval harbour: frigates behind the breakwaters, cranes, sheds and a plain bunker on the far shore."""
    bd._fade(material('Gris marine'),(16.,.02,60.,.34),.05)
    bd._fade(material('Gris pont'),(16.,.02,60.,.34),.05)
    for i,(x,d,cap,l) in enumerate(((-7.9,17.4,4.,5.4),(-14.4,19.6,183.,5.6),(-4.9,22.8,2.,4.8),(-10.6,25.4,183.,4.8),(-21.4,17.6,5.,5.4))):
        fregate(Frame('Frégate %d'%(i+1),x,d,mer(d),cap),l,rng)
    f = Frame('Port militaire')
    hangar, roof = bd._matter('d8d3c6',.14,.05,shade=.9).name, bd._matter('8b979e',.14,.05).name
    dur, trou = bd._matter('b7b2a6',.16,.05,shade=.84,grain=1.2).name, bd._matter('4c5154',.16,.05).name
    x, d = -2.35, 38.6                              # the bunker, a long box with dark bays towards the water
    z = mer(d)
    g = f.child(x,d+.9,z,-34.)
    g.box(0.,0.,.3,3.,1.5,.8,dur)
    g.box(0.,-.02,.72,3.1,1.6,.08,dur)
    for i in range(7):
        panneau(g,-1.26+.42*i,-.756,.3,.28,.46,trou)
    for x,w,h in ((-.6,1.5,.7),(1.4,1.9,.85),(3.7,1.6,.72),(6.1,1.7,.8)):
        d = float(rive(x))+1.
        z = mer(d)+.1
        g = f.child(x,d,z,-20.)
        g.box(0.,0.,.5*h,w,.9,h,hangar)
        g.shape([(-.52*w,-.5,h),(.52*w,-.5,h),(.52*w,.5,h),(-.52*w,.5,h),(-.52*w,0.,h+.24),(.52*w,0.,h+.24)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],roof)
        for i in range(4):
            panneau(g,((i+.5)/4-.5)*.9*w,-.455,.36*h,.17*w,.6*h,trou)
    for i,(u,h,turn,tone) in enumerate(((-3.72,1.9,2.8,'5a7f95'),(-3.05,2.3,2.7,'c9a648'),(-2.3,2.,.5,'5a7f95'))):
        x = u/.826
        d = float(rive(x))+.35
        bd.put(bd.crane(h,'slewing',tone=tone),'Port militaire • grue %d'%(i+1),x,d,mer(d)+.12,turn,haze=.12)


# --- City ------------------------------------------------------------------------------------------

def maison(f, w, l, etages, mur, rng, *, haut=.42, store=None, chaud=False):
    """A town house of the port with shutters, a shop below and a slate roof."""
    h = etages*haut+.16
    f.box(0.,0.,.5*h,w,l,h,mur)
    f.box(0.,0.,.5*haut+.05,w+.02,l+.02,.05,'Granit taillé')
    f.box(0.,0.,h-.02,w+.08,l+.08,.06,'Granit taillé')
    n = max(2,round(w/.4))
    g = f.child(0.,-.5*l,0.)
    for i in range(n):
        x = ((i+.5)/n-.5)*.94*w
        for e in range(1,etages):
            fenetre(g,x,(e+.58)*haut,.14,.24,rng,chaud)
        panneau(g,x,-.012,.23,.24,.34,vitre(rng,True))
    for s in (-1,1):
        q = f.child(s*.5*w,0.,0.,90.*s)
        for e in range(1,etages):
            for i in (-.24,.24):
                fenetre(q,i*l,(e+.58)*haut,.13,.23,rng)
    if store:
        g.face([(-.48*w,-.26,.4),(.48*w,-.26,.4),(.48*w,-.01,.52),(-.48*w,-.01,.52)],store)
        g.face([(-.48*w,-.26,.34),(.48*w,-.26,.34),(.48*w,-.26,.4),(-.48*w,-.26,.4)],store)
    a, b, r = .5*w+.002, .5*l+.06, .42*l
    f.shape([(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h),(-a,-.45*b,h+r),(a,-.45*b,h+r),(a,.45*b,h+r),(-a,.45*b,h+r)],[(0,1,5,4),(4,5,6,7),(2,3,7,6)],'Ardoise')
    for s in (-1,1):
        f.face([(s*(a-.03),-b,h),(s*(a-.03),b,h),(s*(a-.03),.45*b,h+r),(s*(a-.03),-.45*b,h+r)][::s],mur)
        f.box(s*(.5*w-.1),.05,h+r+.08,.2,.34,.34,'Granit gris')
        for i in (-.1,.0,.1):
            f.tube((s*(.5*w-.1),.05+i,h+r+.24),(s*(.5*w-.1),.05+i,h+r+.35),.032,'Brique',n=6)
    for i in range(max(1,n//2)):                   # dormers
        x = ((i+.5)/max(1,n//2)-.5)*.8*w
        f.box(x,-.36*l,h+.13,.17,.2,.24,mur)
        panneau(f,x,-.36*l-.104,h+.13,.1,.15,vitre(rng,True))
        f.box(x,-.34*l,h+.27,.23,.27,.04,'Ardoise')


def port_de_commerce(rng):
    """The quay of the commercial port with its coloured houses, terraces and moored boats, below the wall of the Cours Dajot."""
    f = Frame('Port de commerce • façades')
    x = 13.1
    tones = ('Enduit rose','Enduit blanc','Enduit jaune','Enduit bleu','Enduit crème','Enduit sable','Enduit blanc','Enduit gris')
    i = 0
    while x < 32.:
        w = rng.uniform(1.25,1.9)
        if abs(x+.5*w-19.4) > 1.1:                 # an opening for the stairs up to the promenade
            maison(f.child(x+.5*w,2.2,quai,0.),w-.02,1.35,rng.choice((3,3,4)),tones[i%8],rng,store=rng.choice(('Vélum rouge','Vélum bleu','Vélum vert',None,'Vélum jaune')),chaud=i%2 == 0)
            i += 1
        x += w
    r = Frame('Road bed')
    r.face([(10.6,-1.9,quai+.012),(33.,-1.9,quai+.012),(33.,-1.1,quai+.012),(10.6,-1.1,quai+.012)],'Enrobé')
    cars = Frame('Quai • voitures')
    for i in range(10):
        voiture(cars.child(11.4+2.1*i+rng.uniform(-.4,.4),-1.72+.42*(i%2),quai+.015,180.*(i%2)),.56,rng.choice(('Rouge','Blanc','Bleu','Marine','Jaune','Crème')))
    b = Frame('Quai • terrasses')
    for i in range(20):
        x, y = 12.4+.95*i+rng.uniform(-.15,.15), .55+rng.uniform(-.3,.3)
        b.tube((x,y,quai),(x,y,quai+.42),.012,'Blanc',n=4)
        rond(b.child(x,y,quai),[(.36,.27),(.37,.265),(.5,.02)],('Vélum rouge','Vélum blanc','Vélum bleu','Vélum jaune','Vélum vert')[i%5],8)
        b.tube((x,y,quai+.17),(x,y,quai+.19),.12,'Bois',n=8)
    lamps = Frame('Quai • lampadaires')
    for i in range(7):
        lampadaire(lamps.child(11.2+3.*i,-2.7,quai),1.3,6. if i < 5 else 0.)
    bits = Frame('Bittes d’amarrage')
    for i in range(10):
        x = 10.4+2.1*i
        bitte(bits,x,-7.6-(x-9.6)*.137+.4,k=.9)
    s = Frame('Fête • stands',0.,0.,quai)
    for x,d,teintes,quoi in ((13.6,-4.2,('Vélum bleu','Vélum blanc'),'crêpes'),(17.4,-4.6,('Vélum rouge','Vélum blanc'),'huîtres'),(21.6,-5.2,('Vélum jaune','Vélum blanc'),'crêpes'),(25.6,-5.7,('Vélum vert','Vélum blanc'),'huîtres')):
        stand(s.child(x,d,0.,-6.),1.9,1.1,.85,teintes,quoi,rng,5. if x < 20. else 0.)
    gens('Quai • promeneurs',[(rng.uniform(10.4,29.),rng.uniform(-6.6,.4)-.1,quai+.01,rng.choice((1,2,2,3))) for _ in range(40)],rng,.34)
    for i,(x,d,turn,h,tone) in enumerate(((21.4,-7.4,2.6,3.6,'d9b04a'),(25.8,-7.8,.5,3.9,'5a7f95'))):
        bd.put(bd.crane(h,'slewing',tone=tone),'Port de commerce • grue %d'%(i+1),x,d,quai,turn)


def cours_dajot(rng):
    """The promenade on its high granite wall: stairs, a balustrade, lines of lime trees and the monument of rose granite."""
    f = Frame('Cours Dajot')
    d, top = 5.2, 2.34
    f.face([(12.4,d,.4),(34.,d,.4),(34.,d,top),(12.4,d,top)],'Granit gris')
    f.box(23.2,d+.06,top+.05,21.6,.24,.1,'Granit taillé')
    f.box(23.2,d+.06,top+.34,21.6,.12,.05,'Granit taillé')
    for i in range(126):
        f.box(12.5+.17*i,d+.06,top+.2,.05,.06,.24,'Granit taillé')
    for i in range(9):                             # buttresses
        f.box(12.6+2.66*i,d-.07,1.32,.34,.2,1.9,'Granit gris')
    g = Frame('Cours Dajot • escalier',19.4,d,quai)
    n, up = 14, (top-quai)/14
    for s in (-1,1):                               # two flights that meet at the top
        steps = [(s*(2.1-1.75*i/n),(i+1)*up) for i in range(n)]
        outline = [(s*2.1,0.)]
        for i,(x,z) in enumerate(steps):
            e = s*(2.1-1.75*(i+1)/n)
            outline += [(x,z),(e,z)]
            g.face([(x,-.62,z),(e,-.62,z),(e,-.02,z),(x,-.02,z)][::-s],'Granit taillé')
            g.box(.5*(x+e),-.63,z-.02,abs(e-x)+.01,.03,.04,'Granit taillé')
        g.face([(x,-.62,z) for x,z in outline+[(s*.35,0.)]][::-s],'Granit gris')
        g.beam((s*2.12,-.6,.3),(s*.34,-.6,top-quai+.28),.06,.07,'Granit taillé')
    g.box(0.,-.32,.5*(top-quai),.72,.62,top-quai,'Granit gris')
    m = Frame('Monument américain',17.1,8.4,terre(17.1,8.4)-.05,-6.)
    m.box(0.,0.,.18,1.7,1.5,.4,'Granit taillé')
    m.box(0.,0.,.62,1.34,1.14,.6,'Granit rose')
    pts = [(.9,.52),(3.9,.43),(4.02,.47),(4.16,.47),(4.18,.36),(4.62,.33)]
    for (z,r),(y,q) in zip(pts,pts[1:]):
        m.shape([(u*r,v*r,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(u*q,v*q,y) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Granit rose')
    m.box(0.,0.,4.66,.7,.7,.08,'Granit taillé')
    for z,r in ((1.02,.545),(3.3,.475)):
        m.box(0.,0.,z,2.*r,2.*r,.1,'Granit taillé')
    m.lump(0.,-.5,2.55,.15,.05,.17,'Laiton',n=8)
    m.light('Monument américain',(-.5,-2.2,.4),16.,.2,'ffd9a8',(0.,0.,3.))
    trees = Frame('Cours Dajot • tilleuls')
    for row,(y,n) in enumerate(((6.35,15),(7.55,14))):
        for i in range(n):
            x = 12.7+1.42*i+.7*row+rng.uniform(-.1,.1)
            if hypot(x-17.1,y-8.4) < 1.2 or y > 7. and 16. < x < 18.2:
                continue
            arbre(trees.child(x,y,terre(x,y)),rng.uniform(1.2,1.45),.72,rng,10)
    lamps = Frame('Cours Dajot • lampadaires')
    for i in range(6):
        x = 13.4+3.1*i
        lampadaire(lamps.child(x,5.75,terre(x,5.75)),1.,5. if i < 4 else 0.)
    gens('Cours Dajot • promeneurs',[(rng.uniform(12.6,31.),rng.uniform(5.55,5.95),2.34,rng.choice((1,2,2))) for _ in range(20)],rng,.3)


def ville():
    """Recouvrance on the far bank and the rebuilt centre above the port: pale blocks under slate."""
    rec = bd.City('Recouvrance',29,near=29.,far=96.,top=.4005,level=mer(29.)+2.4,turn=.42,shrink=.42,cell=(3.5,2.9),storey=.21,pitch=.19,street=.28,haze=(.06,.44),paint=63.,start=26.)
    rec.ground = lambda x,d: terre(x,d)+.03
    def au_loin(city, d0):                         # nearer lamps stand on posts
        spark = city.spark
        city.spark = lambda x,d,*rest: spark(x,d,*rest) if d > d0 else None
    au_loin(rec,40.)
    rec.reserve(9.75,27.5,3.2,3.4)
    rec.reserve(12.35,27.7,3.4,3.4,-.54)
    def ouest(x, d):
        return x > -2.9 and d > rive(x)+(3.1 if x < 8. else 1.9) and (x < 12. or d > rive(x)+1.6)
    rec.put(bd.church(2.5,1,wall='e4dac4',trim='cbbfa6',roof='5b6772',cap='5b6772'),*rec.spot(9.9,.4365),.5,name='Recouvrance • Saint-Sauveur',haze=.12)
    rec.fill(lambda x,d: 'villas' if d < 33. else 'estate' if sin(.33*x+.21*d) > .8 and d > 46. else 'quarter' if d < 76. else 'copse',
             walls=('f6f1e6','efe6d2','e9e2d4','dfe3e2','f3e3c6','d9d2c4'),roofs=('66727e','5b6772','74808a','8a8f92'),roof=('hip','gable','hip','flat'),floors=(3,4,4,5),slabs=(6,7,8),rise=.34,
             where=ouest,fit=True,drape=True,lamps=5,lit=.4,leafy=.8,trees=('4a6a3e','5d8048','779a55','3c5a36'),lawn='86a65a',paving='b7b0a6')
    rec.stats()
    cen = bd.City('Centre',44,near=9.,far=60.,top=.4005,level=2.3,turn=-.5,shrink=.5,cell=(4.4,3.6),storey=.31,pitch=.26,street=.4,haze=(.02,.36),paint=63.,start=9.)
    cen.ground = lambda x,d: mer(d)+2.33
    au_loin(cen,34.)
    cen.reserve(17.1,8.4,2.6,2.6)
    x, d = cen.spot(21.4,.4235)                    # Saint-Louis: a plain slab of a tower between ribs of concrete, with a low nave
    cen.reserve(x+1.1,d,4.6,2.6,.3)
    g = Frame('Centre • Saint-Louis',x,d,terre(x,d),18.)
    ocre, clair, vide = bd._matter('d8bd8d',.1,.05,shade=.86,grain=1.4).name, bd._matter('efe9dc',.1,.05,shade=.9).name, bd._matter('565b60',.1,.05).name
    g.box(0.,0.,1.5,.72,.5,3.2,ocre)
    for u in (-.39,-.13,.13,.39):
        g.box(u,-.02,1.62,.07,.62,3.5,clair)
    for u in (-.26,0.,.26):
        for i in range(4):
            panneau(g,u,-.262,2.14+.25*i,.14,.17,vide)
    g.box(1.75,.1,.62,2.7,1.5,1.4,ocre)
    toit_ = bd._matter('66727e',.1,.05).name
    g.shape([(.36,-.72,1.3),(3.16,-.72,1.3),(3.16,.92,1.3),(.36,.92,1.3),(.36,.1,1.86),(3.16,.1,1.86)],[(0,1,5,4),(2,3,4,5),(1,2,5)],toit_)
    for i in range(8):
        g.box(.55+.34*i,-.68,.66,.07,.1,1.3,clair)
    cen.fill(lambda x,d: 'park' if x*lens.scale(d) < 16.2 and d > 10.6 else 'quarter',walls=('fbf7ee','f4eee0','ece5d6','e6e6e0','f6ead2'),roofs=('74808a','66727e','8f9698','9b9a94'),roof=('flat','hip','hip','flat'),floors=(4,5,5,6),
             where=lambda x,d: 8.7 < d < 48. and x > rempart_est(d)+.8,fit=True,drape=True,lamps=4,lit=.42,leafy=.8,trees=('4a6a3e','5d8048','779a55','3c5a36'),lawn='86a65a',paving='bfb8ac')
    cen.stats()


def horizon(rng):
    """Painted: the Crozon peninsula with its forts, Saint-Mathieu with abbey and lighthouse, the islands, and the hills behind the city."""
    def crest(*points, pied):
        return [(u,(pied-top)*lens.rise) for u,top in points]
    foot = .4338
    espagnols = bd.hills('Pointe des Espagnols',crest((-31.,.392),(-27.,.3885),(-23.,.3905),(-19.6,.3955),(-16.,.3985),(-13.,.404),(-11.,.4075),(-9.6,.4105),(-8.7,.4125),(-8.25,.4175),(-8.02,.4275),(-7.94,.436),(-7.8,.5),(31.,.5),pied=foot),
             71.,foot,haze=.16,woods=('4b7049','7f9d5c'),seed=11,soft=False,rugged=.4,canopy=.08,skirt=0.)
    foot = .4275
    bd.hills('Presqu’île de Crozon',crest((-31.,.381),(-26.,.3845),(-21.,.3835),(-17.,.3885),(-14.,.3925),(-11.,.3985),(-9.,.4045),(-8.2,.4085),(-7.72,.4115),(-7.5,.4155),(-7.36,.4225),(-7.3,.43),(-7.2,.5),(31.,.5),pied=foot),
             88.,foot,haze=.4,woods=('58735c','83976b'),seed=17,soft=False,rugged=.25,canopy=.04,skirt=0.)
    foot = .4262
    mathieu = bd.hills('Pointe Saint-Mathieu',crest((-31.,.5),(-5.42,.5),(-5.32,.434),(-5.22,.4235),(-5.06,.4145),(-4.6,.4105),(-4.,.409),(-3.,.4075),(-1.,.4055),(4.,.404),(12.,.4005),(31.,.398),pied=foot),
             92.,foot,haze=.32,woods=('6b8a58','9db26e'),seed=23,soft=False,rugged=.2,canopy=.02,skirt=0.)
    def falaises(name, u0, u1, foot, d, haze, h, seed):
        """The rock at the foot of a headland, in uneven steps above the tide."""
        f = Frame('Valley • '+name)
        tones = [bd._matter(t,haze,.06,shade=.8,grain=1.4).name for t in ('66594a','a08562','c3a67e')]
        k, n = 1./lens.scale(d), round((u1-u0)/.09)
        us = np.linspace(u0,u1,n+1)
        tall = h*np.clip(.55+.75*bd._fractal(.9*us,0.*us+2.,seed,4)+.25*bd._fractal(5.1*us,0.*us+6.,seed+1,3),.16,1.5)*np.clip((u1-us)/.12,0.,1.)
        net = []
        for u,a in zip(us.tolist(),tall.tolist()):
            x, z = lens.at(u,foot+.0004,d)
            net.append([(x,d+.12*sin(3.1*u+2.*t),z+k*a*t) for t in (0.,.2,.62,1.)])
        for a,b in zip(net,net[1:]):
            for j,tone in enumerate(tones):
                f.face([a[j],b[j],b[j+1],a[j+1]],tone)
    falaises('Côte de Roscanvel',-31.,-7.93,.4346,63.8,.16,.38,81)
    falaises('Côte de Camaret',-8.6,-7.32,.4275,79.5,.38,.42,83)
    falaises('Côte de Plougonvelin',-5.34,-2.4,.4262,84.,.3,.36,85)
    hameaux = Frame('Valley • Hameaux')
    mur_, toit_ = [bd._matter(t,.15,.05,shade=.92).name for t in ('f8f2e6','efe6d6','f3ead2')], [bd._matter(t,.15,.05).name for t in ('66727e','5b6772')]
    k = 1./lens.scale(61.6)
    for c,row,n in ((-28.4,.416,7),(-24.8,.4205,5),(-21.2,.413,6),(-18.6,.4215,6),(-16.4,.4165,4),(-12.7,.4205,6),(-10.6,.4225,4)):
        for i in range(n):
            u, top = c+rng.uniform(-.62,.62), row+rng.uniform(-.0035,.0035)
            x, z = lens.at(u,top,61.6)
            w, h = rng.uniform(.17,.27)*k, rng.uniform(.1,.13)*k
            g = hameaux.child(x,61.6+30.*(row-top),z,rng.uniform(-25.,25.))
            g.box(0.,0.,.4*h,w,.62*w,1.2*h,rng.choice(mur_))
            g.shape([(a*w*.54,b*w*.36,h) for b in (-1,1) for a in (-1,1)]+[(-w*.54,0.,1.65*h),(w*.54,0.,1.65*h)],[(0,1,5,4),(3,2,4,5),(1,3,5),(2,0,4)],rng.choice(toit_))
            for a in (-.27,.0,.27):
                if rng.random() < .75:
                    panneau(g,a*w,-.31*w-.012,.52*h,.13*w,.42*h,rng.choice(vitres[1:]))
    # Low islands on the line of the open sea.
    f = Frame('Valley • Îles')
    ile = bd._matter('7d8698',.36,.2).name
    for u,w,h in ((-7.06,.34,.1),(-6.42,.16,.07),(-5.66,.26,.09),(-5.1,.12,.06)):
        d, n = 131., 12
        low = [lens.at(u+w*(2.*i/n-1.),.4188,d) for i in range(n+1)]
        k = 1./lens.scale(d)
        up = [(x,z+k*h*(.03+sin(pi*i/n)**.5*(.84+.16*sin(1.3*i+9.*u)))) for i,(x,z) in enumerate(low)]
        for i in range(n):
            f.face([(low[i][0],d,low[i][1]),(low[i+1][0],d,low[i+1][1]),(up[i+1][0],d,up[i+1][1]),(up[i][0],d,up[i][1])],ile)
    # The red and white lighthouse of Saint-Mathieu and the arches of the abbey.
    def sur(terre_, u, w=0.):
        """The crest of a headland at u, or its lowest point over a width of w."""
        x, d, _ = terre_.crest(u)
        z = min(terre_.crest(u+o*w)[2] for o in (-.5,0.,.5))
        return x, d, z-.04, 1./lens.scale(d,z)
    x, d, z, k = sur(mathieu,-4.12)
    g = Frame('Valley • Phare Saint-Mathieu',x,d,z)
    blanc, rouge = bd._matter('fbf6ea',.16,.06,shade=.9).name, bd._matter('cc3a2d',.16,.06).name
    h = 1.22*k
    for i in range(5):
        a, b = i/5, (i+1)/5
        rond(g,[(.84*h*a,h*(.105-.04*a)),(.84*h*b,h*(.105-.04*b))],rouge if i in (1,3,4) else blanc,12,dessus=False)
    rond(g,[(.84*h,.1*h),(.87*h,.1*h)],blanc,12)
    rond(g,[(.87*h,.055*h),(.95*h,.055*h)],'Lanterne de phare',10)
    rond(g,[(.95*h,.075*h),(1.03*h,.01*h)],rouge,10)
    pierre = bd._matter('b7a78c',.26,.06,shade=.84,grain=1.2).name
    x, d, z, k = sur(mathieu,-3.72,.8)
    g = Frame('Valley • Abbaye Saint-Mathieu',x,d,z)
    for i in range(6):                             # a row of pointed openings against the sky
        w, h = .135*k, .3*k
        o = (i-2.5)*w
        g.box(o-.4*w,0.,.5*h,.2*w,.1*k,h,pierre)
        arc = [(o+.4*w*t,h*(.62+.28*(1.-abs(t))**.7)) for t in (-1.,-.6,-.25,0.,.25,.6,1.)]
        for (a,b),(c,e) in zip(arc,arc[1:]):
            g.face([(a-.1*w,-.05*k,b),(c-.1*w,-.05*k,e),(c-.1*w,-.05*k,1.02*h),(a-.1*w,-.05*k,1.02*h)],pierre)
    g.box(-.52*k,0.,.24*k,.17*k,.17*k,.5*k,pierre)
    g.box(.5*k,0.,.13*k,.24*k,.2*k,.26*k,pierre)
    # The old fort of the Pointe des Espagnols: a wall with embrasures above the cliff, and a square redoubt.
    pierre = bd._matter('c2b08d',.14,.06,shade=.84,grain=1.2).name
    toit = bd._matter('5f6b78',.14,.06).name
    for u,w,h in ((-9.15,.95,.2),(-14.2,.7,.26)):
        x, d, z, k = sur(espagnols,u,w)
        g = Frame('Valley • Forts',x,d,z)
        g.box(0.,0.,.5*h*k-.1*k,w*k,.4*k,(h+.2)*k,pierre)
        for i in range(5):
            g.box(((i+.5)/5-.5)*w*k,-.16*k,h*k+.03*k,.1*w*k,.1*k,.07*k,pierre)
        g.box(.2*w*k,.1*k,h*k+.08*k,.3*w*k,.3*k,.2*k,pierre)
        g.box(.2*w*k,.1*k,h*k+.2*k,.34*w*k,.34*k,.05*k,toit)
    # Behind the city the land rises once more.
    foot = .4186
    bd.hills('Plateau de Bohars',crest((-31.,.5),(-3.,.5),(-2.4,.4188),(-2.,.409),(2.,.404),(8.,.3995),(13.,.3965),(18.,.3935),(24.,.3955),(31.,.392),pied=foot),
             124.,foot,haze=.5,woods=('5b7a64','8aa07a'),seed=31,soft=True,rugged=.2,canopy=.02,lights=(30,6.,28.),skirt=lambda u: 0. if u < -2.4 else 2.6)


# --- The sea ---------------------------------------------------------------------------------------

def matiere_mer():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.12),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0a4364')
    ramp.color_ramp.elements[1].color = color('1b7096')
    out = ramp.outputs[0]
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def product(a, b):
        node = add('ShaderNodeMath')
        node.operation = 'MULTIPLY'
        link(a,node.inputs[0])
        link(b,node.inputs[1])
        return node.outputs[0]
    # The sheet falls towards the horizon but mirrors the sky as level water does.
    fall, back, level = add('ShaderNodeAttribute'), add('ShaderNodeVectorMath'), add('ShaderNodeVectorMath')
    fall.attribute_name = 'Pente'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Fond','3aa3a6'),('Risée','69a9c6')):
        mix = add('ShaderNodeMixRGB')
        link(field(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.8
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The path of light lies below the setting sun, and at dawn below the rising one.
    path = add('ShaderNodeMixRGB')
    link(field('Couchant'),path.inputs[1])
    link(field('Levant'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase == 'dawn'),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.3,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f4fbfa')
    lace = add('ShaderNodeMath')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    link(product(field('Écume'),grain((3.4,3.4,1.),.2,.5)),lace.inputs[0])
    link(product(field('Écume'),grain((8.5,8.5,1.),.24,.44)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    bd._fade(material('Fjord'),(26.,0.,64.,.34),.4)            # towards the painted sea it takes on the same air


def sillages(X, D):
    """White water behind the boats under way."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rumos_:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        reach = 1. if power < .6 else 1.6
        arms = np.exp(-((np.abs(v)-.13*l-.22*(back+.3*l))/(.12+.025*back))**2)*np.exp(-back/(reach*l))*(s < .44*l)
        trail = np.exp(-(v/(.07+.09*l+.05*back))**2)*np.exp(-back/(1.2*reach*l))*(s < -.36*l)
        out = np.maximum(out,power*np.maximum(.8*arms,trail))
    return out


def rade():
    """The water from the near quay out to the narrows."""
    matiere_mer()
    def pas(*steps):
        return np.unique(np.concatenate([np.linspace(a,b,max(2,round((b-a)/s)+1)) for a,b,s in steps]).round(4))
    rows = pas((-76.,-54.,2.),(-54.,-14.,.27),(-14.,12.,.4),(12.,32.,.5),(32.,offing,.8),(offing,offing+3.,1.5))
    reach = np.array([lens.reach(d)+3. for d in rows])
    m = 176
    X, D = reach*np.linspace(-1.,1.,m)[:,None], np.broadcast_to(rows,(m,rows.size))
    level = np.array([mer(d) for d in rows])
    calm = np.interp(D,(-50.,10.,30.,60.),(1.,.8,.5,.2))
    phase = 1.7*(.62*X-.79*D)+.7*np.sin(.23*X+.31*D)
    Z = calm*(.016*np.sin(phase)+.011*np.sin(2.7*X+3.1*D+.8*np.sin(.7*X-.5*D))+.008*np.cos(1.1*X-4.9*D))
    # Small waves break at the foot of the cliffs around the narrows.
    side = np.where(D > 44.,np.exp(-np.abs(X+6.1-.1*(D-49.))/1.3)*np.exp(-((D-48.4)/2.6)**2),0.)
    surf = np.clip(side*(.55+.6*bd._fractal(1.3*X,1.1*D,71,3)),0.,1.)
    gusts = bd._fractal(.19*X+.1*D,.42*D,72,3)
    streaks = ease((bd._fractal(.5*X+.3*D,1.5*D-.2*X,73,3)-.3)/.2)*ease((gusts+.15)/.3)
    scale = np.array([lens.scale(d,z) for d,z in zip(rows,level)])
    u = X*scale
    away = np.clip((D-8.)/46.,0.,1.)
    fields = {
        'Écume': np.clip(1.25*np.maximum.reduce((sillages(X,D),surf,.11*streaks*(D < 14.))),0.,1.),
        'Fond': np.clip(.4*ease((bd._fractal(.14*X+.05*D,.17*D,74,3)+.02)/.4)*(D < 20.)+.6*np.exp(-((D-47.)/5.)**2)*np.exp(-((X+7.)/3.4)**2),0.,.9),
        'Risée': np.clip(.1+.3*away+.34*ease((gusts+.1)/.5)*(.5+.5*away),0.,.66),
        'Couchant': np.exp(-((u-sunset)/(.55+.019*np.maximum(0.,offing-D)))**2)*np.interp(D,(-54.,-30.,30.),(.2,.55,1.)),
        'Levant': np.exp(-((u-sunrise)/(.55+.019*np.maximum(0.,offing-D)))**2)*np.interp(D,(-54.,-30.,30.),(.2,.55,1.))}
    points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(level+Z).ravel()),1).tolist()]
    n = rows.size
    quay = np.interp(X,[p[0] for p in pres_du_bord],[p[1] for p in pres_du_bord])
    hidden = (D < quay-1.6) & (rows > -75.) | (np.abs(X-1.8) < 2.6) & (np.abs(D-9.) < 2.2) | (X > 13.) & (D > -5.) & (D < 14.)
    keep = ~(hidden[:-1,:-1] & hidden[1:,:-1] & hidden[1:,1:] & hidden[:-1,1:])
    i, j = np.nonzero(keep)
    ob = mesh('Rade de Brest',points,np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel())
    slope = np.array([(mer(d+.2)-mer(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(m,n,3))
    ob.data.attributes.new('Pente','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


# ---------------------------------------------------------------------------------------------------

rng = Random(1992)
group('01  •  Rade')
bd.water('Mer d’Iroise',near=58.,far=bout,level=mer(58.)-.03,top=ligne+.0004,deep='2a7fae',haze=(.06,.4))
rade()
digue('Digue sud',[(-31.,8.2),(-20.,10.2),(-11.4,11.8),(-6.6,12.4)],rng,'Feu vert')
digue('Digue ouest',[(-1.6,17.4),(-2.4,15.4),(-4.1,14.2)],rng,'Feu rouge')
group('02  •  Château de Brest')
sols()
falaise(rng)
chateau(rng)
quai_du_chateau(rng)
marina(rng)
group('03  •  Fête maritime')
belle_barque(rng)
goelette(rng)
flotte(rng)
pontons(rng)
mouettes(rng)
group('04  •  Quai')
fete(rng)
group('05  •  Port militaire')
rivage()
base_navale(rng)
phare_du_petit_minou(rng)
group('06  •  Penfeld')
tour_tanguy(rng)
pont_levant()
port_de_commerce(rng)
cours_dajot(rng)
ville()
group('07  •  Presqu’île de Crozon et mer d’Iroise')
horizon(rng)
lisses(*[name for name in country_homes._parts if name.endswith(('• voiles','• bordés'))])
country_homes.finish()

"""Dijon. The tower of Philip the Good over the ducal palace, seen from above the roofs north of it.

The camera looks south-south-west (205 degrees), so the evening sun stands on the right. One unit is about four metres. Palace, churches
and streets lie on one grid, turned 15 degrees against the picture: we see the north side of the palace and of the tower.
From left to right as on the map: Saint-Michel (161 degrees), the tower (205), Notre-Dame (213, in front of it), Saint-Bénigne (243).
Saint-Michel and the cathedral have moved in from beyond the edges. The churches show their choir and north side, their fronts look west.
The square with the carousel and the tram street come from other corners of the old town. Behind it the Côte steps down towards the plain.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

from hillside import Batch, TreeSpan, aim_camera, color, focus, foliage, key, moments

pitch, cible = 15., 6.4
pente = radians(pitch)
aim_camera(xyz(0.,-focus*cos(pente),cible+focus*sin(pente)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cible))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour

plots, sort = Plots(), Random(2105)
T = .26                                                  # the streets against the picture
FOIRE = 0.,-31.                                          # middle of the market square


def g(a, b, o=FOIRE):
    """From the street grid (a along it to the right, b away from us) to the picture."""
    return o[0]+a*cos(T)-b*sin(T), o[1]+a*sin(T)+b*cos(T)


def grille(x, d, o=FOIRE):
    return (x-o[0])*cos(T)+(d-o[1])*sin(T), (d-o[1])*cos(T)-(x-o[0])*sin(T)


# --- Materials ---------------------------------------------------------------------------
for name,tone,shade in (
        ('Enduit crème','f1e2c3','d6bd93'), ('Enduit blanc','f5eedf','d9cdb8'), ('Enduit sable','e8cfa3','c6a675'),
        ('Enduit rose','e3bda5','c08f78'), ('Enduit gris','d9d2c4','b3aa9b'), ('Enduit ocre','dfb679','b88c51'),
        ('Pavé clair','d3c6b0','aea08a'), ('Pavé rose','c4a692','9c8070'),
        ('Herbe','8ba456','617d3d'), ('Buis','4d7236','34532a'), ('Gravier','dccaa8','bba67f')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade,course in (('Pierre','ecdfc5','cfba96',.17), ('Pierre dorée','e2c797','bf9f6b',.17), ('Pierre rose','e5cbb1','c2a083',.17),
                               ('Pierre grise','cdc4b4','a39885',.17), ('Pierre de la tour','eddab4','cbab7d',.14), ('Moellon','bfae95','8f8069',.15)):
    city_bond(surface(name,tone,.8,texture=(shade,(1.7,1.9,2.3),.014)),True,course=course)
for i,(tone,shade) in enumerate((('8d6a54','5e4537'), ('775848','4d392f'), ('a07b60','6b4f3d'), ('6c5347','463630'), ('9a8167','675443'), ('83604c','563f33'))):
    city_bond(surface(f'Tuile {i}',tone,.78,texture=(shade,(1.3,1.5,2.2),.02)),course=.11)
for name,tone,shade in (('Ardoise','5b687b','3c4758'), ('Ardoise bleue','677890','465467'), ('Ardoise sombre','4c576a','343e4e')):
    city_bond(surface(name,tone,.55,texture=(shade,(1.4,1.6,2.3),.013)),course=.09)
for name,tone,shade in (('Torchis crème','f3e4c4','d8c094'), ('Torchis blanc','f6efe0','dccfb6'), ('Torchis jaune','eccb88','cb9b58'), ('Torchis rose','dfb096','b98068'),
                        ('Bois rouge','8b3a2b','60251b'), ('Bois brun','65452f','43291c'), ('Bois gris','76828a','545f67'), ('Bois vert','4f7360','36523f'),
                        ('Bois ocre','a06b3a','6f4624'), ('Bois','8d6140','5b3b26')):
    surface(name,tone,.7,texture=(shade,(3.1,3.3,2.2),.008))
for name,tone,rough,metal in (('Zinc','9ba8b3',.42,.4), ('Fonte','3b4a48',.45,.3), ('Fer','2b2e33',.45,.4), ('Acier','c3cacf',.4,.35), ('Or','e6b553',.3,.65),
                              ('Toile','fbf4e2',.75,0.), ('Bronze','5f7d68',.5,.3), ('Cassis','8f1f5c',.35,.1), ('Cassis clair','c2457f',.35,.1),
                              ('Vert halles','7f9a8c',.5,.2)):
    surface(name,tone,rough,metal)
surface('Ombre','2b2723',.85)
surface('Bassin','6fa7b2',.12)
surface('Verre de lanterne','ffd795',.3,glow=2.4)
surface('Ampoule','ffe2a6',.3,glow=5.)
shader = surface('Vitrail','4b5a70',.22,.2,glow=.3).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffb464')
for frame,phase in moments:                              # church windows, dark by day
    key(shader.inputs['Emission Strength'],'default_value',dict(night=.8,dusk=.5,evening=.1,dawn=.08).get(phase,.02),frame)
tuiles = tuple(f'Tuile {i}' for i in range(6))
enduits = 'Pierre','Enduit crème','Pierre dorée','Enduit blanc','Pierre','Enduit sable','Pierre rose','Enduit rose','Enduit gris','Enduit ocre'
colombes = (('Bois brun','Torchis crème'), ('Bois rouge','Torchis crème'), ('Bois gris','Torchis blanc'), ('Bois ocre','Torchis blanc'),
            ('Bois vert','Torchis crème'), ('Bois brun','Torchis jaune'), ('Bois rouge','Torchis blanc'), ('Bois brun','Torchis rose'))


for name,tone,shade,w,l in (('Dalles','d3c6b0','b0a28b',1.1,.55), ('Pavés de rue','b3a698','8f8378',.5,.28)):
    city_paving(surface(name,tone,.8,texture=(shade,(2.2,2.4,2.9),.01)),w,l,T)


def vernisse(name, motif, a, b, tones, z0=0., o=0.):
    """Glazed Burgundian tiles. The pattern follows the eaves of any roof, whatever its bearing.

    A figure is a wide and b high, counted from the height z0 and from o along the eaves.
    """
    mat = surface(name,tones[0],.56)
    mat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .16
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    def m(op, *values):
        n = nodes.new('ShaderNodeMath')
        n.operation = op
        for socket,v in zip(n.inputs,values):
            if isinstance(v,(int,float)):
                socket.default_value = v
            else:
                link(v,socket)
        return n.outputs[0]
    place = nodes.new('ShaderNodeNewGeometry')
    at, face = (nodes.new('ShaderNodeSeparateXYZ') for _ in range(2))
    link(place.outputs['Position'],at.inputs[0])
    link(place.outputs['True Normal'],face.inputs[0])
    nx, ny = face.outputs[0], face.outputs[1]
    flat = m('ADD',m('SQRT',m('ADD',m('MULTIPLY',nx,nx),m('MULTIPLY',ny,ny))),1e-4)
    along = m('DIVIDE',m('SUBTRACT',m('MULTIPLY',at.outputs[1],nx),m('MULTIPLY',at.outputs[0],ny)),flat)
    u, w = m('DIVIDE',m('SUBTRACT',along,o),a), m('DIVIDE',m('SUBTRACT',at.outputs[2],z0),b)
    def ramp(t, stops):
        n = nodes.new('ShaderNodeValToRGB')
        n.color_ramp.interpolation = 'CONSTANT'
        row = n.color_ramp.elements
        row[0].color, row[1].position, row[1].color = color(tones[stops[0][1]]), stops[1][0], color(tones[stops[1][1]])
        for spot,k in stops[2:]:
            row.new(spot).color = color(tones[k])
        link(t,n.inputs[0])
        return n.outputs[0]
    if motif == 'losange':
        p, q = m('ADD',u,w), m('SUBTRACT',u,w)
        far = m('MAXIMUM',*(m('ABSOLUTE',m('SUBTRACT',m('FRACT',t),.5)) for t in (p,q)))
        odd = m('MULTIPLY',m('FRACT',m('MULTIPLY',m('ADD',m('FLOOR',p),m('FLOOR',q)),.5)),2.)
        both = nodes.new('ShaderNodeMixRGB')
        link(odd,both.inputs[0])
        for k,fill in ((1,1),(2,2)):
            link(ramp(far,((0.,4),(.085,fill),(.225,3),(.29,0),(.405,3),(.435,4))),both.inputs[k])
        tint = both.outputs[0]
    else:                                                # chevrons
        t = m('FRACT',m('ADD',w,m('MULTIPLY',m('ABSOLUTE',m('SUBTRACT',m('FRACT',u),.5)),1.5)))
        tint = ramp(t,((0.,3),(.4,4),(.58,3),(.72,1),(.86,3)))
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.1
    link(place.outputs['Position'],noise.inputs[0])
    cell, chance = nodes.new('ShaderNodeCombineXYZ'), nodes.new('ShaderNodeTexWhiteNoise')
    link(m('FLOOR',m('DIVIDE',along,.1)),cell.inputs[0])
    link(m('FLOOR',m('DIVIDE',at.outputs[2],.09)),cell.inputs[1])
    link(cell.outputs[0],chance.inputs[0])
    wear = m('MULTIPLY',m('MULTIPLY_ADD',noise.outputs[0],.36,.8),m('MULTIPLY_ADD',chance.outputs[0],.22,.88))
    course = m('MULTIPLY_ADD',m('LESS_THAN',m('FRACT',m('DIVIDE',at.outputs[2],.09)),.2),-.18,1.)
    mix = nodes.new('ShaderNodeVectorMath')
    mix.operation = 'SCALE'
    link(tint,mix.inputs[0])
    link(m('MULTIPLY',wear,course),mix.inputs['Scale'])
    link(mix.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
    return name


#        field     figure 1  figure 2  dark      gold
VERNIS = 'a04a2c','3f7d4e','b8392b','2d2523','e9b949'
vernisse('Vernis Vogüé','losange',1.36,1.5,VERNIS)
vernisse('Vernis losange','losange',1.1,1.2,('8a4630','4a8a57','c9a23f','2d2523','ecc25a'))
vernisse('Vernis chevron','chevron',1.,.9,VERNIS)
vernisse('Vernis Notre-Dame','losange',1.7,1.9,('7b5b48','66694a','8b5a42','5d463a','a98a58'))
vernisse('Vernis Saint-Bénigne','losange',.8,.8,VERNIS)


# --- Geometry ----------------------------------------------------------------------------
class Cadre(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. lean tips it over, as old houses do."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1., lean=(0.,0.)):
        super().__init__()
        self.into, self.at, self.lean = into, (x,d,z), lean
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        u, v = u+self.lean[0]*w, v+self.lean[1]*w
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Cadre) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        a, b = self.lean
        self.into.add([(x+self.c*(u+a*w)-self.s*(v+b*w),d+self.s*(u+a*w)+self.c*(v+b*w),z+self.k*w) for u,v,w in vs],fs,m)


def plat(f, u, y, z, w, h, m):
    """A flat upright panel from the height z, on the plane y of a wall that looks to -v."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def trait(f, y, a, b, e, m):
    """A flat bar on the wall, from a to b in (u, z)."""
    k = .5*e/hypot(b[0]-a[0],b[1]-a[1])
    n = -(b[1]-a[1])*k, (b[0]-a[0])*k
    f.face([(a[0]-n[0],y,a[1]-n[1]),(b[0]-n[0],y,b[1]-n[1]),(b[0]+n[0],y,b[1]+n[1]),(a[0]+n[0],y,a[1]+n[1])],m)


def ogive(f, u, y, z, w, h, m, n=5):
    """A pointed pane, h to its tip."""
    r = min(.95*w,.5*h)
    k = (r*r+w*w/4)/w
    t = atan2(r,k-w/2)
    side = [(u+w/2-k+k*cos(t*i/n),z+h-r+k*sin(t*i/n)) for i in range(n+1)]
    pts = [(u-w/2,z),(u+w/2,z)]+side+[(2*u-a,b) for a,b in side[-2::-1]]
    f.face([(a,y,b) for a,b in pts],m)


vitres = 'cool','cool','smoke','curtain','cool','honey','smoke','amber','cool','cool'
peintures = '6d8a92','8b4c3b','71816a','cfc8b8','a5b0a6','9a7149','7f8f98'
stores = 'b8402f','2f6b52','d3963a','34608a','8c2f3c','c8693a','5b7f4b','e2d5b4'


def croisee(f, u, y, z, w, h, cadre, soin=1, volet=None):
    """A casement with mullion and transom. soin 2 adds the sill."""
    plat(f,u,y-.01,z-.03,w+.07,h+.07,cadre)
    plat(f,u,y-.018,z,w,h,sort.choice(vitres))
    if volet:
        for s in (-1,1):
            plat(f,u+s*(.75*w+.03),y-.024,z,.5*w,h,volet)
    plat(f,u+.006,y-.026,z,.022,h,'Enduit blanc')
    plat(f,u,y-.027,z+.66*h,w,.022,'Enduit blanc')
    if soin > 1:
        f.block(u,y-.03,z-.04,w+.13,.06,.035,cadre)


def colombage(f, w, y, z, h, n, bois, motif):
    """A storey of timber framing: windows over a row of crosses, lozenges or struts."""
    for t,e in ((.05,.05),(.4,.035),(.955,.05)):
        f.block(0,y-.008,z+t*h,w,.026,e,bois)
    pas = w/n
    for i in range(n+1):
        plat(f,(i/n-.5)*(w-.05),y-.012,z,.05,h,bois)
    for i in range(n):
        u, a, b, c = (i+.5)*pas-w/2, .5*pas-.04, z+.06*h, z+.38*h
        croisee(f,u,y-.004,z+.45*h,.56*pas,.44*h,bois)
        if motif == 'croix':
            for s in (-1,1):
                trait(f,y-.01-.002*s,(u-s*a,b),(u+s*a,c),.036,bois)
        elif motif == 'losange':
            m = (b+c)/2
            for e,r in (((u-a,m),(u,b)),((u,b),(u+a,m)),((u+a,m),(u,c)),((u,c),(u-a,m))):
                trait(f,y-.01,e,r,.034,bois)
        else:
            s = 1 if i < n/2 else -1
            trait(f,y-.01,(u-s*a,b),(u+s*a,c),.04,bois)


def batiere(q, w, l, h, rise, m, mur, over=.12, rive=.04, trim='Bois', dick=.05, coyau=.12):
    """A gabled roof over a body w x l, its ridge along u and its wall plate at h. The slope eases at the eaves."""
    a, b = w/2, l/2
    A, B, e, top = a+rive, b+over, h-.02, h+rise
    knee, inset = h+coyau*rise, b-.8*coyau*l/2*1.15
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,-s*inset,knee),(-s*A,-s*inset,knee)],m)
        q.face([(-s*A,-s*inset,knee),(s*A,-s*inset,knee),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,-s*B,e-dick),(s*A,-s*B,e-dick),(s*A,-s*B,e),(-s*A,-s*B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,s*inset,knee),(s*a,0,top),(s*a,-s*inset,knee)],mur)
        for t in (-1,1):
            for (v,z),(v1,z1) in (((B,e),(inset,knee)),((inset,knee),(0.,top))):
                r = [(s*A,-t*s*v,z-dick),(s*A,-t*s*v1,z1-dick),(s*A,-t*s*v1,z1),(s*A,-t*s*v,z)]
                q.face(r if t > 0 else r[::-1],trim)


def coque(q, w, l, rows, m):
    """A hipped roof from (height, inset) courses, on both sides alike."""
    rings(q,[[(u*max(.03,w/2-r),v*max(.012,l/2-r),z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in rows],m)


def lucarne(q, u, b, h, k, t, w, f, mur, toit, cadre='Pierre'):
    """A gabled dormer on the slope above v = -b, t of the way up."""
    v = -b*(1-t)-.01
    z, first = h+k*(v+b), f+.55*w
    dos, fond, e, o = v+f/k, v+first/k, w/2+.04, z+f-.03
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+first),(u-w/2,v,z+f)],mur)
    q.face([(u+w/2,v,z),(u+w/2,dos,z+f),(u+w/2,v,z+f)],mur)
    q.face([(u-w/2,v,z+f),(u-w/2,dos,z+f),(u-w/2,v,z)],mur)
    q.face([(u+e,v-.05,o),(u+e,dos,o),(u,fond,z+first+.02),(u,v-.05,z+first+.02)],toit)
    q.face([(u,v-.05,z+first+.02),(u,fond,z+first+.02),(u-e,dos,o),(u-e,v-.05,o)],toit)
    plat(q,u,v-.01,z+.08*f,.74*w,.88*f,cadre)
    plat(q,u,v-.018,z+.14*f,.56*w,.76*f,sort.choice(vitres))


def souche(q, u, v, z0, z1, w=.2, l=.42, m=None):
    """A broad chimney stack with its pots."""
    q.block(u,v,(z0+z1)/2,w,l,z1-z0,m or sort.choice(('Pierre','Moellon','brick','Enduit crème')))
    q.block(u,v,z1,w+.07,l+.07,.045,'Pierre grise')
    for i in (-1,1):
        q.vertical(u,v+i*.24*l,z1,z1+.13,.045,'b5694a',.034,5)


def vitrine(f, u, y, w, h, tone, store=True):
    """A shopfront with its awning."""
    plat(f,u,y-.012,.03,w,.92*h,tone)
    plat(f,u,y-.02,.12,.86*w,.6*h,sort.choice(('honey','amber','honey','cool')))
    f.block(u,y-.04,.86*h,w,.08,.11*h,tone)
    if store:
        f.face([(u-.48*w,y-.42,.56*h),(u+.48*w,y-.42,.56*h),(u+.48*w,y-.05,.8*h),(u-.48*w,y-.05,.8*h)],tone)
        f.face([(u-.48*w,y-.42,.49*h),(u+.48*w,y-.42,.49*h),(u+.48*w,y-.42,.56*h),(u-.48*w,y-.42,.56*h)],'Toile')


def maison(p, x, d, w, l, n, turn=0., *, bois=None, mur='Pierre', toit='Tuile 0', forme='batiere', raide=.62, lucarnes=0,
           boutique=False, souches=1, motif='croix', soin=1, volet=None, z=0., s=.76, lean=(0.,0.), cadre='Pierre', flancs=True):
    """A town house, w wide and l deep, with n storeys of s. Its front looks to -v. bois paints a timber front."""
    q = Cadre(p,x,d,z,turn,1.,lean)
    a, b, h, jut = w/2, l/2, n*s, .07 if bois else 0.
    q.block(0,0,h/2,w,l,h,mur)
    for k in range(4):
        if cos(turn+k*pi/2) < .08 or k%2 and not flancs:
            continue
        f = Cadre(q,0,0,0,k*pi/2)
        span, out = (l,a) if k%2 else (w,b)
        baies = max(1 if k%2 else 2,round(span/(1.05 if k%2 else .72)))
        pas = span/baies
        plat(f,0,-out-.006,0.,span,.14,'Moellon')
        for j in range(n):
            front, y = k%2 == 0, -out-(jut*j if k == 0 else 0.)
            if front and j == 0 and boutique and k == 0:
                m = max(1,round(w/1.1))
                tone = sort.choice(stores)
                for i in range(m):
                    vitrine(f,(i+.5)*w/m-w/2,-out,.9*w/m,s,tone,sort.random() < .75)
            elif bois and front and j:
                if jut and k == 0:
                    f.block(0,-out-jut*j/2,(j+.5)*s,w,jut*j,s,mur)
                colombage(f,w,y,j*s,s,baies,bois,motif)
            else:
                for i in range(baies):
                    if k%2 and sort.random() < .35:
                        continue
                    croisee(f,(i+.5)*pas-span/2,y,(j+.24)*s,min(.4*pas,.34),.56*s,cadre,soin if front else 1,volet if j and front else None)
        if soin > 1 and not k%2 and not bois:
            for j in range(1,n):
                f.block(0,-out,j*s,w+.02,.06,.05,cadre)
    q.block(0,-jut*(n-1)/2,h-.04,w+.04,l+.1+jut*(n-1),.09,cadre if not bois else bois)
    q, l = Cadre(q,0,-jut*(n-1)/2), l+jut*(n-1)           # the roof covers the jetties too
    b = l/2
    if forme == 'pignon':                                 # the gable faces the street
        rise = raide*w*1.25
        batiere(Cadre(q,0,0,0,pi/2),l,w,h,rise,toit,mur,.08,.07,bois or 'Bois')
        for t in (0,pi):
            if cos(turn+t) > .08:
                f, y = Cadre(q,0,0,0,t), -b-.012
                for u,o in ((-.2,.12),(.2,.12),(0.,.46)):
                    croisee(f,u*w,y+.008,h+o*rise,.17*w if o < .4 else .14*w,.22*rise,bois or cadre)
                if bois:
                    plat(f,0,y-.006,h+.39*rise,.6*w,.05,bois)
                    trait(f,y-.0145,(-.45*w,h+.04),(0.,h+.95*rise),.06,bois)
                    trait(f,y-.019,(0.,h+.95*rise),(.45*w,h+.04),.06,bois)
        if souches:
            souche(q,sort.choice((-.27,.27))*w,sort.uniform(-.2,.3)*l,h+.2*rise,h+.92*rise)
        return q
    k = 0.
    rise = raide*l
    if forme == 'croupe':
        k = rise/b if w > l+.3 else 0.
        r = b if w > l+.3 else a
        coque(q,w,l,[(h-.07,-.12),(h-.02,-.12),(h+.12*rise,.11*r),(h+rise*min(1.,w/l),r-.02)],toit)
    else:
        batiere(q,w,l,h,rise,toit,mur)
        k = 2*rise/l
        if flancs:
            for t in (1,3):
                if cos(turn+t*pi/2) > .2:
                    croisee(Cadre(q,0,0,0,t*pi/2),0,-a,h+.2*rise,.12*l,.24*rise,cadre)
    if k and lucarnes:
        reste = w-(1.2*b if forme != 'batiere' else .3)
        m = max(1,min(lucarnes,int(reste/.62))) if reste > .5 else 0
        for i in range(m):
            for f,facing in ((q,cos(turn)),(Cadre(q,0,0,0,pi),-cos(turn))):
                if facing > .15:
                    lucarne(f,((i+.5)/m-.5)*reste,b,h,k,.17,.42,.46,cadre if not bois else mur,toit,bois or cadre)
    for i in range(souches):
        t = (-1,1)[i%2]
        souche(q,t*(a-.14) if forme == 'batiere' else t*.4*a,sort.uniform(-.12,.25)*l,h+.35*rise,h+rise+sort.uniform(.12,.3))
    return q


cours = []                                                # yards still to be planted
faience = {(420,4):'Vernis losange', (460,6):'Vernis chevron', (602,4):'Vernis losange', (720,8):'Vernis chevron', (640,1):'Vernis chevron'}


def rang(p, seed, a, b, large=(1.9,2.8), fond=(2.7,3.3), etages=(2,3,3,3), *, marge=(0.,0.), bois=.0, boutique=.0, soin=1,
         formes=('batiere','batiere','batiere','croupe','pignon'), vide=0., murs=None, s=(.72,.8), toits=None):
    """Houses side by side from a to b, with their fronts on the right-hand side of that line."""
    r = Random(seed)
    L, t = hypot(b[0]-a[0],b[1]-a[1])-sum(marge), atan2(b[1]-a[1],b[0]-a[0])
    if L < 1.1:
        return
    ligne = Cadre(p,*a,0.,t)
    parts = [r.uniform(*large)]
    while sum(parts) < L-.5*large[0]:
        parts.append(r.uniform(*large))
    k, u, avant, dessus = L/sum(parts), marge[0], None, None
    for i,w in enumerate(parts):
        w *= k
        l, n = r.uniform(*fond), r.choice(etages)
        x, d, _ = ligne.point(u+w/2,l/2+r.uniform(0.,.1))
        u += w
        if abs(x) > 25.5+.13*(d+20.) or r.random() < vide or not plots.fits(x,d,.84*w,.84*l,t):
            continue
        plots.reserve(x,d,w,l,t,fixed=True)
        dessus = r.choice([m for m in toits or tuiles+('Ardoise','Ardoise sombre') if m != dessus] or [dessus])
        look = dict(toit=dessus,forme=r.choice(formes),raide=r.uniform(.56,.7),lucarnes=r.choice((0,0,1,2,2)),souches=r.choice((1,1,2)),
                    boutique=r.random() < boutique,soin=soin,s=r.uniform(*s),flancs=i in (0,len(parts)-1))
        verni = faience.get((seed,i))
        if verni:
            look.update(toit=verni,forme='croupe' if w > l+.3 else 'batiere',raide=.72)
        if r.random() < bois and not verni:
            tone, mur = r.choice([c for c in colombes if c[0] != avant])
            avant = tone
            maison(p,x,d,w-.02,l,n,t,bois=tone,mur=mur,motif=r.choice(('croix','losange','echarpe','croix')),
                   lean=(r.uniform(-.015,.015),0.),**dict(look,s=.74,forme=r.choice(('pignon','batiere','pignon'))))
        else:
            avant = r.choice([m for m in murs or enduits if m != avant])
            maison(p,x,d,w-.02,l,n,t,mur=avant,volet=r.choice(peintures) if r.random() < .5 else None,
                   cadre=r.choice(('Pierre','Pierre','Enduit blanc')),**look)


def ilot(name, seed, a0, a1, b0, b1, coin=3., planter=True, brume=0., **options):
    """A block of houses around its yard, between two lines each way on the street grid."""
    coins = [g(a0,b0),g(a1,b0),g(a1,b1),g(a0,b1)]
    p = city_parts()
    for k,(a,b) in enumerate(zip(coins,coins[1:]+coins[:1])):
        rang(p,seed+k,a,b,marge=(coin,coin) if k%2 else (0.,0.),**options)
    if brume:
        bd.veil(p,brume)
    p.draw(name,0,0,0)
    if planter:
        cours.append((a0,a1,b0,b1))


# --- Ground ------------------------------------------------------------------------------
group('09  •  Sol')


def dallage(p, a0, a1, b0, b1, m, z=0., pas=6.):
    """A rectangle of the street grid."""
    na, nb = max(1,round((a1-a0)/pas)), max(1,round((b1-b0)/pas))
    for i in range(na):
        for j in range(nb):
            p.face([(*g(a0+(a1-a0)*u/na,b0+(b1-b0)*v/nb),z) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))],m)


p = city_parts()
dallage(p,-46.,46.,-34.,44.,'Pavés de rue',0.,4.)
p.draw('Road bed',0,0,0)


# --- The tower ---------------------------------------------------------------------------
group('10  •  Tour Philippe le Bon')
TOUR, W = 11.7, 2.75                                     # the terrace and the width of the tower


def tableau(f, u, y, z, w, h, cadre='Pierre', pane=None):
    """A mullioned window of the ducal palace: stone frame, cross and sill."""
    f.block(u,y-.02,z+h/2,w+.14,.07,h+.14,cadre)
    plat(f,u,y-.06,z,w,h,pane or sort.choice(('cool','honey','cool','curtain','smoke')))
    f.block(u,y-.06,z+h/2,.045,.05,h,cadre)
    f.block(u,y-.064,z+.62*h,w,.05,.045,cadre)
    f.block(u,y-.05,z-.09,w+.22,.12,.05,cadre)


def accolade(f, u, y, z, w, h, m='Pierre'):
    """An ogee hood over a window, drawn out to a finial."""
    side = [(.5*w,0.),(.47*w,.22*h),(.3*w,.4*h),(.12*w,.55*h),(.03*w,.8*h)]
    for s in (-1,1):
        for k,((a,b),(c,d)) in enumerate(zip(side,side[1:])):
            trait(f,y-.05-.003*(k%2)-.0015*(s > 0),(u+s*a,z+b),(u+s*c,z+d),.07,m)
    f.block(u,y-.05,z+.9*h,.07,.08,.22*h,m)
    f.block(u,y-.052,z+.98*h,.15,.09,.05,m)


def gargouille(p, a, b, z, dx, dy, l=.55, m='Pierre grise'):
    """A waterspout that leans out from the wall."""
    p.tube((a,b,z),(a+.62*l*dx,b+.62*l*dy,z+.06),.085,m,.06,5)
    p.tube((a+.6*l*dx,b+.6*l*dy,z+.06),(a+l*dx,b+l*dy,z+.02),.075,m,.045,5)


def tour_philippe(p):
    q = Cadre(p,0.,0.,0.,T)
    h, M = W/2, 'Pierre de la tour'
    q.block(0,0,TOUR/2,W,W,TOUR,M)
    Z1, Z2, Z3 = 5.1, 7., 9.1
    stages = ((0.,Z1,.36),(Z1,Z2,.29),(Z2,Z3,.22),(Z3,10.55,.15))
    for k in range(4):
        f = Cadre(q,0,0,0,k*pi/2)
        front = cos(T+k*pi/2) > .05 or k == 3
        for s in (-1,1):                                 # angle buttresses that step back
            for z0,z1,o in stages:
                f.block(s*(h-.165),-h-o/2,(z0+z1)/2,.35,o,z1-z0,M)
                f.add([(s*(h-.165)+i*.19,-h-j,z) for i,j,z in ((-1,o+.03,z1-.02),(1,o+.03,z1-.02),(1,o+.03,z1+.03),(-1,o+.03,z1+.03),(1,.01,z1+.17),(-1,.01,z1+.17))],
                      [(0,1,2,3),(3,2,4,5)],'Pierre')
        if not front:
            continue
        for z in (Z1,Z2,Z3):
            f.block(0,-h,z,W-.66,.13,.1,'Pierre')
            f.block(0,-h,z-.1,W-.66,.07,.07,'Pierre')
        tableau(f,0.,-h,Z1+.42,.56,1.)
        accolade(f,0.,-h,Z1+1.44,.74,.36)
        for u in (-.49,.49):
            tableau(f,u,-h,Z2+.3,.54,1.12)
            accolade(f,u,-h,Z2+1.44,.74,.5)
            tableau(f,u,-h,Z3+.26,.54,1.06)
            accolade(f,u,-h,Z3+1.34,.74,.4)
        for i in range(9):                               # blind arcade below the cornice
            u = (i-4)*.265
            f.block(u,-h-.03,TOUR-.62,.06,.09,.22,'Pierre')
        gargouille(f,0.,-h,TOUR-.28,0.,-1.,.46)
    for z,o,t in ((TOUR-.44,.08,.12),(TOUR-.27,.16,.14),(TOUR-.05,.24,.14)):
        q.block(0,0,z,W+2*o,W+2*o,t,'Pierre')
    q.block(0,0,TOUR+.03,W,W,.1,'Pavé clair')
    e, foot, top = h+.17, TOUR+.06, TOUR+.62
    for k in range(4):                                   # the pierced balustrade round the flat top
        f = Cadre(q,0,0,0,k*pi/2)
        f.block(0,-e,foot+.03,2*e-.14,.1,.07,'Pierre')
        f.block(0,-e,top-.03,2*e-.14,.13,.07,'Pierre')
        n = 7
        for i in range(n):
            u = ((i+.5)/n-.5)*(2*e-.2)
            archivolt(f,u,-e-.03,(foot+top)/2,.11,.13,.055,.06,'Pierre',8,0.,2*pi)
            if i:
                f.block(u-(2*e-.2)/n/2,-e,(foot+top)/2,.05,.08,top-foot-.1,'Pierre')
    for a in (-1,1):
        for b in (-1,1):
            q.block(a*e,b*e,(foot+top)/2+.03,.2,.2,top-foot+.12,'Pierre')
            frieze(q,a*e,b*e,[(top+.09,.26,.26),(top+.14,.26,.26),(top+.42,.03,.03)],'Pierre')
            gargouille(q,a*h,b*h,TOUR-.2,a*.72,b*.72,.95)
    # The stairs climb in a slim turret on the corner and end in a low cap on the terrace.
    lathe(q,-h-.04,-h+.62,[(0.,.44),(TOUR+.72,.44)],M,8,pi/8)
    for z in (Z1,Z2,Z3,TOUR-.05):
        lathe(q,-h-.04,-h+.62,[(z-.05,.49),(z+.05,.49)],'Pierre',8,pi/8)
    lathe(q,-h-.04,-h+.62,[(TOUR+.68,.5),(TOUR+.76,.5),(TOUR+1.12,.1),(TOUR+1.2,.06)],'Pierre grise',8,pi/8)
    for i,z in enumerate((5.6,6.4,7.4,8.3,9.5,10.4)):
        f = Cadre(q,-h-.04,-h+.62,0.,(-pi/4,0.)[i%2])
        plat(f,0.,-.415,z,.11,.36,'Ombre')
    q.vertical(.35,.3,TOUR,TOUR+1.95,.035,'Acier',.02,6)


p = city_parts()
tour_philippe(p)
p.draw('Tour Philippe le Bon',0,0,0)
x, d = g(.35,.3,(0.,0.))
tricolour('Drapeau',x+.03,d,TOUR+1.92,1.25,('2f4f8f','f4efe4','c23b34'),.12,vertical=True)
plots.reserve(0.,0.,3.4,3.4,T,fixed=True)


# --- The palace --------------------------------------------------------------------------
group('11  •  Palais des ducs')


def pignon_flamboyant(f, u, y, z, w, h, toit):
    """A tall stone dormer with a crocketed gable, flush with the wall below it."""
    f.block(u,y+.2,z+h/2,w,.4,h,'Pierre')
    tableau(f,u,y,z+.16*h,.56*w,.66*h)
    b = z+h
    polygon(f,[(u-.56*w,b),(u+.56*w,b),(u,b+.95*w)],y-.03,.12,'Pierre')
    for s in (-1,1):
        f.block(u+s*.53*w,y-.01,b+.1,.1,.12,.9*h,'Pierre')
        frieze(f,u+s*.53*w,y-.01,[(b+.1+.45*h,.13,.13),(b+.1+.45*h+.3,.02,.02)],'Pierre')
    f.block(u,y+.03,b+1.02*w,.06,.06,.3,'Pierre')
    f.face([(u-.5*w,y+.09,b),(u,y+.09,b+.9*w),(u,y+1.5,b+.9*w),(u-.5*w,y+.9,b)][::-1],toit)
    f.face([(u+.5*w,y+.09,b),(u,y+.09,b+.9*w),(u,y+1.5,b+.9*w),(u+.5*w,y+.9,b)],toit)


def oeil(q, u, v, z, r, m='Pierre'):
    """A round dormer in a lead or stone frame."""
    lathe_ = [(r*cos(a*pi/5),r*sin(a*pi/5)) for a in range(10)]
    q.block(u,v+.2,z-.4*r,2.3*r,.4,1.2*r,m)
    archivolt(q,u,v-.05,z,r,r,.4*r,.3,m,8,0.,2*pi)
    q.face([(u+a,v-.02,z+b) for a,b in lathe_],'cool')


def aile(q, u, v, w, l, h, rise, toit, etages=2, pas=.95, cotes=(0,), mansarde=True):
    """A classical wing with tall windows under a slate roof."""
    c = Cadre(q,u,v)
    c.block(0,0,h/2,w,l,h,'Pierre')
    c.block(0,0,h-.05,w+.16,l+.16,.12,'Pierre')
    s = h/etages
    for k in cotes:
        f = Cadre(c,0,0,0,k*pi/2)
        span, out = (l,w/2) if k%2 else (w,l/2)
        n = max(1,round(span/pas))
        for i in range(n):
            x = ((i+.5)/n-.5)*span
            for j in range(etages):
                croisee(f,x,-out,(j+.2)*s,.36,.62*s,'Enduit blanc',2 if j else 1)
        for j in range(1,etages):
            f.block(0,-out,j*s,span+.02,.08,.07,'Pierre')
        if mansarde:
            for i in range(n):
                if i%2 == 0:
                    oeil(f,((i+.5)/n-.5)*span,-out+.12,h+.4*rise,.17)
    rows = [(h-.02,-.12),(h+.03,-.12),(h+.62*rise,.24),(h+.66*rise,.2),(h+rise,min(w,l)/2-.03)] if mansarde else [(h-.02,-.12),(h+.03,-.12),(h+rise,min(w,l)/2-.03)]
    coque(c,w,l,rows,toit)
    return c


def palais(p):
    q = Cadre(p,0.,0.,0.,T)
    # The lodgings of the dukes, with the great hall on the first floor.
    u0, u1, v0, l, h, rise = -8.6, 2.5, -5., 3.4, 3.1, 2.25
    w, u, v = u1-u0, (u0+u1)/2, v0+l/2
    c = Cadre(q,u,v)
    c.block(0,0,h/2,w,l,h,'Pierre dorée')
    f, n = Cadre(c), 9
    for i in range(n):
        x = ((i+.5)/n-.5)*w
        tableau(f,x,-l/2,.42,.42,.72)
        tableau(f,x,-l/2,1.72,.5,1.02)
        accolade(f,x,-l/2,2.76,.66,.3)
        if i%2 == 0:
            pignon_flamboyant(f,x,-l/2-.02,h,.82,1.02,'Ardoise')
        if i:
            f.block(x-w/n/2,-l/2-.09,1.35,.2,.22,2.7,'Pierre')
            frieze(f,x-w/n/2,-l/2-.09,[(2.7,.2,.22),(2.95,.12,.02)],'Pierre')
    for z,o in ((.16,.07),(1.45,.05),(h-.06,.1)):
        c.block(0,0,z,w+2*o,l+2*o,.12 if z > 1 else .32,'Pierre')
    coque(c,w,l,[(h-.01,-.13),(h+.04,-.13),(h+.3,.12),(h+rise,l/2-.02)],'Ardoise')
    c.block(0,0,h+rise+.02,w-l+.1,.07,.07,'Zinc')
    for x in (-3.3,-.4,2.6):
        souche(c,x,.55,h+1.1,h+rise+.55,.3,.62,'Pierre dorée')
    # A square corner pavilion, the older tower of Bar.
    c = Cadre(q,u0-.9,v0+1.75)
    c.block(0,0,2.35,2.5,2.9,4.7,'Pierre dorée')
    for k in (0,3):
        f, out = Cadre(c,0,0,0,k*pi/2), 1.45 if k == 0 else 1.25
        for z in (.4,1.9,3.4):
            for x in (-.5,.5):
                tableau(f,x,-out,z,.36,.78)
        for z in (1.55,3.1):
            f.block(0,-out,z,(2.5 if k == 0 else 2.9)+.04,.1,.08,'Pierre')
    c.block(0,0,4.68,2.7,3.1,.14,'Pierre')
    coque(c,2.5,2.9,[(4.72,-.16),(4.77,-.16),(4.98,.1),(6.5,1.21)],'Tuile 1')
    lathe(c,0,0,[(6.45,.05),(6.6,.08),(6.95,.01)],'Zinc',6)
    # Classical wings: the states of Burgundy on the right, the state court behind the tower.
    aile(q,7.1,-2.9,9.,3.,3.5,1.55,'Ardoise bleue',3)
    aile(q,-3.6,2.7,4.4,2.3,3.,1.45,'Ardoise bleue',2,cotes=())
    aile(q,3.4,2.7,3.6,2.3,3.,1.45,'Ardoise bleue',2,cotes=())
    aile(q,-6.6,5.6,2.3,7.4,2.4,1.25,'Ardoise',2,cotes=(3,))
    aile(q,4.2,5.6,2.3,7.4,2.4,1.25,'Ardoise',2,cotes=(3,))
    for x,y,z0,z1 in ((4.4,-2.4,4.3,5.75),(7.4,-2.4,4.3,5.75),(10.2,-2.4,4.3,5.75),(-5.2,2.9,3.7,5.1),(-6.5,6.,3.1,4.2),(4.3,6.,3.1,4.2)):
        souche(q,x,y,z0,z1,.26,.56,'Pierre')


p = city_parts()
palais(p)
p.draw('Palais des ducs',0,0,0)
q = Cadre(p,0.,0.,0.,T)
for u,v,w,l in ((-4.,-3.3,13.6,3.8),(7.1,-2.9,9.4,3.4),(-1.2,5.,13.4,9.)):
    plots.reserve(*q.point(u,v)[:2],w,l,T,fixed=True)


# --- Place de la Libération --------------------------------------------------------------
group('12  •  Place de la Libération')
LIBERATION, RAYON = (-1.4,12.4), 6.2


def hemicycle(p):
    """Mansart's half circle of arcades with a balustrade, open towards the palace. Town houses look over it."""
    q = Cadre(p,*LIBERATION,0.,T)
    n = 15
    for i in range(n):
        a = pi*(i+.5)/n
        if i == n//2:                                    # Rue Vauban leaves in the axis
            continue
        f = Cadre(q,RAYON*cos(a),RAYON*sin(a),0.,a-pi/2)
        w = pi*RAYON/n
        f.block(0,.5,.85,w+.24,1.,1.7,'Pierre')
        arch(f,0,-.012,.05,.68,1.12,.34,sort.choice(('honey','amber','cool','honey')),7)
        archivolt(f,0,-.05,.83,.34,.34,.08,.05,'Pierre dorée',7)
        for s in (-1,1):
            f.block(s*w/2,-.04,.8,.16,.12,1.6,'Pierre dorée')
        f.block(0,.02,1.7,w+.05,.3,.1,'Pierre dorée')
        f.block(0,-.03,2.08,w+.05,.1,.06,'Pierre dorée')
        for k in range(7):
            f.block(((k+.5)/7-.5)*w,-.03,1.9,.07,.07,.32,'Pierre dorée')
        k = i%3
        maison(p,*q.point((RAYON+2.35)*cos(a),(RAYON+2.35)*sin(a))[:2],1.32*w,2.3,3 if k else 4,T+a-pi/2,mur=('Pierre','Enduit crème','Pierre rose')[k],
               toit=('Ardoise','Tuile 1','Tuile 3')[(i*2)%3],forme='batiere',raide=.5,lucarnes=2,souches=1,flancs=i in (0,n-1),s=.78)


p = city_parts()
hemicycle(p)
bd.veil(p,.04)
p.draw('Place de la Libération',0,0,0)
plots.reserve(*LIBERATION,2*RAYON+6.,2*RAYON+6.,T,fixed=True)


# --- Notre-Dame --------------------------------------------------------------------------
group('13  •  Notre-Dame')
NOTRE, MUR = (7.7,-13.4), 'Pierre grise'


def lancettes(f, u, y, z, w, h, n=2, pane='Vitrail'):
    """A group of slender pointed windows in one frame."""
    f.block(u,y-.01,z-.04,w+.12,.08,.06,'Pierre')
    for i in range(n):
        x = u+((i+.5)/n-.5)*w
        ogive(f,x,y-.012,z,.96*w/n,h+.05,'Pierre',4)
        ogive(f,x,y-.022,z+.02,.66*w/n,h-.03,pane,4)


def pinacle(p, u, v, z, w, h, m='Pierre'):
    p.block(u,v,z+.2*h,w,w,.4*h,m)
    frieze(p,u,v,[(z+.4*h,1.3*w,1.3*w),(z+.46*h,1.3*w,1.3*w),(z+h,.02,.02)],m)


def notre_dame(p):
    q = Cadre(p,*NOTRE,0.,T)
    toit, h, r = 'Vernis Notre-Dame', 4.3, 1.75
    q.block(1.,0,h/2,8.4,2.6,h,MUR)                      # nave
    n = Cadre(q,1.,0)
    batiere(n,8.4,2.6,h,r,toit,MUR,.1,.02,'Pierre',coyau=.08)
    q.block(-4.37,0,h/2,2.26,2.6,h,MUR)                  # choir and its many-sided end
    batiere(Cadre(q,-4.37,0),2.26,2.6,h,r,toit,MUR,.1,.0,'Pierre',coyau=.08)
    lathe(q,-5.5,0,[(0.,1.3),(h,1.3)],MUR,10,pi/10)
    lathe(q,-5.5,0,[(h-.03,1.41),(h+.03,1.41),(h+.14*r,1.2),(h+r,.03)],toit,10,pi/10)
    for k in range(5):                                   # windows and buttresses round the choir
        a = -pi/2-k*pi/5
        f = Cadre(q,-5.5,0,0,a+pi/2)
        lancettes(f,0.,-1.24,.9,.5,1.,2)
        lancettes(f,0.,-1.24,2.6,.5,1.2,2)
        b = a-pi/10
        f = Cadre(q,-5.5,0,0,b+pi/2)
        f.block(0,-1.42,1.95,.2,.36,3.9,'Pierre')
        frieze(f,0,-1.42,[(3.9,.2,.36),(4.25,.12,.04)],'Pierre')
    for s in (-1,1):                                     # side chapels, aisles, clerestory
        lathe(q,-4.1,s*1.75,[(0.,.95),(2.2,.95)],MUR,10,pi/10)
        lathe(q,-4.1,s*1.75,[(2.17,1.04),(2.22,1.04),(3.1,.03)],toit,10,pi/10)
        q.block(1.9,s*1.9,1.1,6.6,1.3,2.2,MUR)
        o = [(-1.4,s*2.66,2.18),(5.2,s*2.66,2.18),(5.2,s*1.28,3.05),(-1.4,s*1.28,3.05)]
        q.face(o if s < 0 else o[::-1],toit)
        o = [(-1.4,s*2.66,2.08),(5.2,s*2.66,2.08),(5.2,s*2.66,2.18),(-1.4,s*2.66,2.18)]
        q.face(o if s < 0 else o[::-1],'Pierre')
    f = Cadre(q)
    for i in range(3):
        a = -4.55+.62*i-.35
        f_ = Cadre(q,-4.1,-1.75,0.,(-.6,0.,.6)[i])
        lancettes(f_,0.,-.91,.75,.36,1.05,1)
    for i in range(5):
        u = -.72+1.32*i
        lancettes(f,u,-2.55,.62,.62,1.15,2)
        lancettes(f,u,-1.3,3.15,.66,.92,3)
        if i:                                            # flying buttresses
            x = u-.66
            q.block(x,-2.72,1.55,.24,.42,3.1,'Pierre')
            pinacle(q,x,-2.78,3.1,.24,.8)
            q.add([(x+a,b,z) for a in (-.07,.07) for b,z in ((-2.6,2.85),(-1.28,3.75),(-1.28,3.95),(-2.6,3.1))],
                  [(0,3,2,1),(4,5,6,7),(3,7,6,2),(0,1,5,4)],'Pierre')
    # The transept shows its rose to the north.
    q.block(-2.1,0,h/2,2.3,6.4,h,MUR)
    batiere(Cadre(q,-2.1,0,0,pi/2),6.4,2.3,h,r,toit,MUR,.08,.02,'Pierre',coyau=.08)
    f = Cadre(q,-2.1,0)
    y = -3.2
    archivolt(f,0,y-.06,3.2,.56,.56,.1,.06,'Pierre',14,0.,2*pi)
    f.face([(.56*cos(a*pi/8),y-.012,3.2+.56*sin(a*pi/8)) for a in range(16)],'Vitrail')
    for a in range(6):
        trait(f,y-.024-.002*a,(.1*cos(a*pi/3),3.2+.1*sin(a*pi/3)),(.55*cos(a*pi/3),3.2+.55*sin(a*pi/3)),.045,'Pierre')
    archivolt(f,0,y-.05,3.2,.1,.1,.07,.03,'Pierre',8,0.,2*pi)
    lancettes(f,0.,y,1.35,1.2,.98,5)
    ogive(f,0.,y-.015,0.,.8,1.1,'Pierre dorée',5)
    ogive(f,0.,y-.03,0.,.5,.86,'Bois',5)
    f.block(0,y-.03,2.5,2.1,.1,.07,'Pierre')
    ogive(f,0.,y-.012,4.75,.28,.55,'Ombre',4)
    for s in (-1,1):
        lathe(f,s*1.06,y+.08,[(0.,.27),(5.,.27)],MUR,8,pi/8)
        for z in (2.5,4.3,5.):
            lathe(f,s*1.06,y+.08,[(z-.04,.32),(z+.04,.32)],'Pierre',8,pi/8)
        lathe(f,s*1.06,y+.08,[(5.02,.33),(6.05,.02)],'Pierre',8,pi/8)
        for z in (3.,4.5):
            plat(f,s*1.06,y-.175,z,.1,.5,'Ombre')
    # The lantern tower over the crossing, with four round turrets.
    t = Cadre(q,-2.1,0)
    t.block(0,0,6.05,2.,2.,3.1,MUR)
    for z in (5.5,7.57):
        t.block(0,0,z,2.14,2.14,.1,'Pierre')
    for k in range(4):
        f = Cadre(t,0,0,0,k*pi/2)
        for u in (-.38,.38):
            lancettes(f,u,-1.,6.15,.5,1.2,2,'Ombre')
    for a in (-1,1):
        for b in (-1,1):
            lathe(t,a*.98,b*.98,[(4.6,.25),(7.85,.25)],MUR,8,pi/8)
            lathe(t,a*.98,b*.98,[(7.82,.31),(7.9,.31),(8.7,.02)],'Pierre',8,pi/8)
    lathe(t,0,0,[(7.6,1.),(7.72,1.),(8.5,.62),(9.7,.03)],'Ardoise sombre',8,pi/8)
    lathe(t,0,0,[(9.62,.03),(9.72,.08),(9.82,.02),(10.15,.012)],'Or',6)
    # The west front is a screen, seen from its side: gargoyles in three rows, Jacquemart on the far corner.
    c = Cadre(q,5.8,0)
    c.block(0,0,2.85,1.2,5.4,5.7,MUR)
    for z in (2.3,3.55,4.75,5.7):
        c.block(0,0,z,1.34,5.54,.12,'Pierre')
    for t in (-1,1):                                     # a parapet with little gables round the platform
        c.block(0,t*2.68,5.88,1.3,.08,.26,'Pierre')
        c.block(t*.61,0,5.88,.08,5.26,.26,'Pierre')
        for v in (-2.62,-1.3,0.,1.3,2.62):
            pinacle(c,t*.61,v,5.98,.13,.42)
    f = Cadre(c)
    for z in (2.45,3.7):
        for i in range(5):
            f.vertical((i-2)*.25,-2.76,z,z+.95,.035,'Pierre',n=5)
        for i in range(4):
            ogive(f,(i-1.5)*.25,-2.712,z,.19,.98,'Ombre',3)
    f = Cadre(c,0,0,0,pi/2)
    for z in (2.4,3.65,4.85):
        for i in range(9):
            gargouille(f,(i-4)*.62,-.6,z,0.,-1.,.46,'Pierre')
    for z in (2.45,3.7):
        for i in range(19):
            f.vertical((i-9)*.285,-.66,z,z+.95,.035,'Pierre',n=5)
        f.block(0,-.606,z+.5,5.2,.01,1.,'Ombre')
    q.block(6.9,0,1.15,1.,5.,2.3,MUR)
    coque(Cadre(q,6.9,0),1.,5.,[(2.3,-.06),(2.36,-.06),(2.75,.42)],'Tuile 1')
    j = Cadre(q,5.8,1.5)
    for a in (-.34,.34):
        for b in (-.34,.34):
            j.tube((a,b,5.72),(.5*a,.5*b,7.),.035,'Fer',.03,5)
    lathe(j,0,0,[(6.35,.27),(6.45,.24),(6.75,.15),(6.85,.05)],'Bronze',9)
    j.block(0,0,6.98,.5,.5,.05,'Fer')
    lathe(j,0,0,[(7.,.14),(7.12,.12),(7.3,.02)],'Fer',6)
    for a,tone in ((-.42,'8d2f2a'),(.42,'35587f')):       # Jacquemart and Jacqueline beside their bell
        lathe(j,a,-.2,[(5.75,.09),(6.1,.12),(6.4,.1),(6.5,.05)],tone,6)
        lathe(j,a,-.2,[(6.48,.05),(6.56,.08),(6.68,.06)],'e2b088',6)


p = city_parts()
notre_dame(p)
p.draw('Notre-Dame',0,0,0)
plots.reserve(*NOTRE,14.8,6.8,T,fixed=True)


# --- Hôtel de Vogüé ----------------------------------------------------------------------
group('14  •  Hôtel de Vogüé')
VOGUE = -1.8,13.7


def vogue(p):
    """A town palace of about 1610: carved windows, two wings and the best known glazed roof of the town."""
    q = Cadre(p,*g(*VOGUE),0.,T)
    w, l, h = 8.4, 3.3, 2.5
    q.block(0,0,h/2,w,l,h,'Pierre')
    for z,o,t in ((.14,.05,.28),(1.28,.06,.12),(h-.06,.13,.16)):
        q.block(0,0,z,w+2*o,l+2*o,t,'Pierre dorée')
    for k in (0,3):
        f, out, n, span = Cadre(q,0,0,0,k*pi/2), l/2 if k == 0 else w/2, 8 if k == 0 else 3, w if k == 0 else l
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.2)
            if k or i not in (3,4):
                tableau(f,u,-out,.42,.38,.66)
            tableau(f,u,-out,1.5,.4,.72)
            if i%2 == 0:
                polygon(f,[(u-.32,2.29),(u+.32,2.29),(u,2.46)],-out-.07,.08,'Pierre dorée')
        for i in range(n+1):
            f.block((i/n-.5)*(span-.2),-out-.03,1.9,.09,.1,1.05,'Pierre dorée')
    f = Cadre(q)
    f.block(0,-l/2-.1,.6,1.5,.3,1.2,'Pierre dorée')
    arch(f,0,-l/2-.262,.03,.62,1.,.31,'Bois',8)
    archivolt(f,0,-l/2-.3,.72,.31,.31,.1,.05,'Pierre',8)
    polygon(f,[(-.8,1.24),(.8,1.24),(0,1.6)],-l/2-.24,.2,'Pierre dorée')
    coque(q,w,l,[(h-.02,-.17),(h+.03,-.17),(h+.32,.12),(h+3.05,l/2-.02)],'Vernis Vogüé')
    q.block(0,0,h+3.07,w-l+.12,.09,.09,'Zinc')
    for s in (-1,1):
        lathe(q,s*(w-l)/2,0,[(h+3.05,.06),(h+3.2,.1),(h+3.55,.01)],'Zinc',6)
        souche(q,s*1.55,.62,h+1.6,h+3.5,.32,.66,'Pierre dorée')
    for u in (-2.75,0.,2.75):                            # stone dormers with curved gables
        v = -l/2-.02
        q.block(u,v+.42,h+.55,.86,.84,1.05,'Pierre')
        tableau(q,u,v,h+.22,.4,.66)
        b = h+1.08
        polygon(q,[(u-.52,b),(u+.52,b),(u+.4,b+.2),(u+.16,b+.42),(u,b+.5),(u-.16,b+.42),(u-.4,b+.2)],v-.05,.14,'Pierre dorée')
        for s in (-1,1):
            o = [(u+s*.5,v+.09,b),(u,v+.09,b+.36),(u,v+1.5,b+.36),(u+s*.5,v+1.1,b)]
            q.face(o if s > 0 else o[::-1],'Ardoise')
    for s in (-1,1):                                     # wings towards the street behind
        c = Cadre(q,s*3.05,3.2)
        c.block(0,0,1.15,2.1,3.4,2.3,'Pierre')
        batiere(Cadre(c,0,0,0,pi/2),3.4,2.1,2.3,1.5,'Tuile 1','Pierre')


p = city_parts()
vogue(p)
p.draw('Hôtel de Vogüé',0,0,0)
plots.reserve(*g(*VOGUE),9.,3.9,T,fixed=True)
plots.reserve(*g(VOGUE[0],VOGUE[1]+3.2),8.6,3.6,T,fixed=True)


# --- Saint-Michel ------------------------------------------------------------------------
group('15  •  Saint-Michel')
MICHEL = -8.5,9.6


def saint_michel(p):
    """Gothic nave, Renaissance front: two square towers in four orders under octagons with round domes."""
    q = Cadre(p,*MICHEL,0.,.78)
    m = 'Pierre dorée'
    for s in (-1,1):
        t = Cadre(q,0.,s*1.22)
        t.block(0,0,3.05,1.5,1.5,6.1,m)
        for z in (1.6,3.1,4.6,6.05):
            t.block(0,0,z,1.7,1.7,.12,'Pierre')
        for k in range(4):
            f = Cadre(t,0,0,0,k*pi/2)
            for z in (1.72,3.22,4.72):
                for u in (-.62,-.2,.2,.62):
                    f.vertical(u,-.8,z,z+1.24,.05,'Pierre',n=6)
                arch(f,0,-.762,z+.12,.3,.92,.15,'Ombre' if z > 4 else 'cool',5)
        lathe(t,0,0,[(6.1,.66),(7.05,.66)],m,8,pi/8)
        for k in range(8):
            arch(Cadre(t,0,0,0,k*pi/4),0,-.618,6.28,.24,.6,.12,'Ombre',5)
        lathe(t,0,0,[(7.05,.76),(7.13,.76)],'Pierre',8,pi/8)
        lathe(t,0,0,[(7.13,.64)]+[(7.13+.66*sin(a),.62*cos(a)) for a in (.3,.6,.9,1.2,1.42)],'Zinc',12)
        lathe(t,0,0,[(7.76,.05),(7.86,.13),(7.99,.13),(8.09,.03)],'Or',7)
    q.block(-.1,0,2.4,1.2,1.2,4.8,m)
    q.block(-4.6,0,2.1,8.,2.5,4.2,'Pierre')
    batiere(Cadre(q,-4.6,0),8.,2.5,4.2,1.6,'Tuile 3','Pierre')
    q.block(-3.6,0,1.2,6.,4.6,2.4,'Pierre')
    coque(Cadre(q,-3.6,0),6.,4.6,[(2.4,-.08),(3.15,1.)],'Tuile 1')
    q.block(-5.2,0,2.1,2.1,5.4,4.2,'Pierre')
    batiere(Cadre(q,-5.2,0,0,pi/2),5.4,2.1,4.2,1.5,'Tuile 3','Pierre')
    lathe(q,-8.6,0,[(0.,1.25),(4.2,1.25)],'Pierre',10)
    lathe(q,-8.6,0,[(4.18,1.34),(4.24,1.34),(5.75,.03)],'Tuile 3',10)
    f = Cadre(q)
    for i in range(6):
        if i != 3:
            lancettes(f,-7.6+1.1*i,-1.25,2.75,.52,1.15,2)
        if i > 1:
            lancettes(f,-7.15+1.1*i,-2.3,.9,.5,1.1,2)
            f.block(-6.6+1.1*i,-2.42,1.2,.2,.3,2.4,'Pierre dorée')
    for u,y in ((-5.2,-2.7),):
        lancettes(f,u,y,1.3,.95,2.3,3)
        archivolt(f,u,y-.05,4.4,.26,.26,.07,.05,'Pierre dorée',10,0.,2*pi)
        for s in (-1,1):
            f.block(u+s*.98,y-.1,2.2,.24,.3,4.4,'Pierre dorée')
            pinacle(f,u+s*.98,y-.1,4.4,.24,.9)
    for k in range(6):
        a = -.35*pi-k*pi/5
        c = Cadre(q,-8.6,0,0,a+pi/2)
        lancettes(c,0.,-1.2,1.3,.46,2.3,2)
        c = Cadre(q,-8.6,0,0,a-pi/10+pi/2)
        c.block(0,-1.36,1.95,.18,.32,3.9,'Pierre dorée')
        frieze(c,0,-1.36,[(3.9,.18,.32),(4.2,.1,.04)],'Pierre dorée')


p = city_parts()
saint_michel(p)
bd.veil(p,.04)
p.draw('Saint-Michel',0,0,0)
EGLISE = Cadre(p,*MICHEL,0.,.78).point(-4.3,0.)[:2]
plots.reserve(*EGLISE,11.6,5.8,.78,fixed=True)


# --- The town ----------------------------------------------------------------------------
group('16  •  Maisons')
vieux = dict(bois=.34,boutique=.4,soin=2)
for k,(b0,b1,a1) in enumerate(((-5.2,1.2,-10.6),(2.9,10.4,-10.6),(12.2,19.8,-7.8),(21.6,29.2,-5.6),(31.,38.6,-8.))):
    ilot(f'Rue Verrerie {k}',400+20*k,-22.4,a1,b0,b1,**vieux)
    ilot(f'Rue Chaudronnerie {k}',410+20*k,-36.,-24.2,b0,b1,**vieux)
for k,(b0,b1) in enumerate(((9.,16.6),(18.4,26.),(27.8,35.4))):
    ilot(f'Rue Musette {k}',600+20*k,22.,34.,b0,b1,**vieux)
p = city_parts()
rang(p,700,g(5.4,7.4),g(20.,7.4),(1.9,2.4),(2.1,2.4),(2,2,3),bois=.8,boutique=.7,soin=2)
p.draw('Rue de la Chouette',0,0,0)
p = city_parts()
rang(p,720,g(30.,-16.4),g(6.4,-16.4),(2.2,2.9),(3.,3.3),(2,2,3),bois=.2,soin=2)
p.draw('Rue Devosge',0,0,0)


# --- The far city ------------------------------------------------------------------------
group('17  •  Au-delà')
HORIZON = .456
ville = bd.City('Dijon',910,near=22.,far=100.,top=HORIZON,level=-.03,turn=T,shrink=.4,cell=(9.6,8.2),storey=.64,pitch=.46,haze=(.04,.44),paint=60.,start=4.)


def bati(x, d):
    a, b = grille(x,d)
    return b > 42. or (b > 38. and not -8. < a < 20.)


def saint_benigne(h):
    """The cathedral: a Burgundian roof of glazed tiles under a needle of a spire, two towers with coloured caps in the west."""
    b = city_parts()
    m, k = 'stone', h/9.
    q = Cadre(b,0.,0.,0.,0.,k)
    q.block(0,0,.8,5.6,1.3,1.6,m)
    batiere(q,5.6,1.3,1.6,1.05,'Vernis Saint-Bénigne',m,.06,.02,'stone')
    q.block(0,0,.45,5.,2.5,.9,m)
    coque(q,5.,2.5,[(.9,-.05),(1.3,.6)],'slate')
    q.block(-.9,0,.8,1.2,3.2,1.6,m)
    batiere(Cadre(q,-.9,0,0,pi/2),3.2,1.2,1.6,1.,'Vernis Saint-Bénigne',m,.06,.02,'stone')
    lathe(q,-2.8,0,[(0.,.65),(1.6,.65),(2.6,.02)],m,8)
    f = Cadre(q)
    for i in range(5):
        ogive(f,-.0+.55*i,-.67,1.,.22,.52,'Vitrail',3)
    ogive(f,-.9,-1.62,.5,.6,1.1,'Vitrail',4)
    for s in (-1,1):
        q.block(2.75,s*.8,1.2,.85,.85,2.4,m)
        lathe(q,2.75,s*.8,[(2.4,.44),(3.1,.44)],m,8,pi/8)
        lathe(q,2.75,s*.8,[(3.08,.52),(3.14,.52),(4.,.02)],'Vernis Saint-Bénigne',8,pi/8)
    lathe(q,-.9,0,[(2.3,.36),(3.5,.34)],'slate',8,pi/8)
    for i in range(4):
        a = pi/4+i*pi/2
        lathe(q,-.9+.42*cos(a),.42*sin(a),[(2.4,.09),(3.5,.09),(4.3,.01)],'slate',6)
    lathe(q,-.9,0,[(3.5,.38),(3.6,.3),(8.8,.02)],'slate',8,pi/8)
    q.vertical(-.9,0,8.7,9.2,.02,'Or',n=4)
    return b


ville.reserve(*LIBERATION,2*RAYON+7.,2*RAYON+7.,T)
ville.reserve(*EGLISE,12.,6.4,.78)
BENIGNE = ville.spot(7.8,.494)
ville.put(saint_benigne(8.2),*BENIGNE,T,name='Saint-Bénigne',haze=.07,flood=.3)
parvis = BENIGNE[0]+3.4*sin(T), BENIGNE[1]-3.4*cos(T)
for i in range(9):
    u, v = .92*(i-4), (.5,-.7)[i%2]
    ville.tree(parvis[0]+u*cos(T)-v*sin(T),parvis[1]+u*sin(T)+v*cos(T),.5)
ville.reserve(BENIGNE[0]+6.*sin(T),BENIGNE[1]-6.*cos(T),9.6,9.,T)
ville.put(bd.church(4.6,1,wall='cream',roof='tile',cap='stone',head='needle',nave=.9,clock=False),*ville.spot(12.4,.488),.7,name='Saint-Philibert',haze=.14,flood=.2)
ville.put(bd.church(4.2,2,wall='cream',roof='tile',cap='slate',head='spire',nave=.9),*ville.spot(4.4,.484),-.5,name='Saint-Jean',haze=.14,flood=.2)
ville.put(bd.church(4.,1,wall='cream',roof='tile',cap='slate',head='needle',nave=.8,clock=False),*ville.spot(-14.6,.477),.6,name='Saint-Pierre',haze=.2,flood=.2)
for u,top,h,style in ((3.3,.4635,1.5,'slab'),(5.9,.4625,1.7,'slab'),(-5.2,.4645,1.4,'slab'),(13.8,.463,1.6,'slab'),(-17.4,.4635,1.5,'ribbon')):
    ville.put(bd.skyscraper(h,1.6,.8,style=style,pitch=.24,storey=.3,podium=False),*ville.spot(u,top),T,haze=.36)
ville.fill(lambda x,d: 'old' if d < 46. else ville.rng.choices(('quarter','villas','estate','park'),(5,3,.4,1.6))[0],
           walls=('f0e2c6','e6cfa6','f3ead8','dcc6a4','e4c4aa','d6ccbb'),roofs=('7d5f52','6e554b','8f6f5e','64524a','5d6676','75614f'),lit=.3,lamps=0,where=bati,slabs=(4,5))
ville.stats()


# --- The Côte ----------------------------------------------------------------------------
group('18  •  La Côte')
bd.air(day='abc6e2',evening='b3a5bd')
VERTS = '557f2e','6b9238','4a7230','7d9a3c','5d8536','bd9a3a','98963c'
lens, coteaux = bd.Lens(), Random(1455)


def pli(r, u, t, k=0.):
    """A point on the front of a range, moved a little towards the eye. t runs from the crest to the foot."""
    i = (u-r.us[0])/(r.us[1]-r.us[0])
    j = min(max(t,0.),1.)*r.rows
    i0, j0 = min(max(int(i),0),len(r.us)-2), min(int(j),r.rows-1)
    e, f = i-i0, j-j0
    P = (r.points[i0,j0]*(1-e)+r.points[i0+1,j0]*e)*(1-f)+(r.points[i0,j0+1]*(1-e)+r.points[i0+1,j0+1]*e)*f
    return tuple(float(a+(b-a)*k) for a,b in zip(P,(lens.x,lens.d,lens.z)))


def vigne(b, r, u0, u1, t0, t1, tone, biais, rang, sol, long=False):
    """One plot of vines. Its rows run down the slope with a slant, or along it."""
    n = max(3,round((t1-t0)*9))
    def at(e, f, k):
        t = t0+(t1-t0)*f
        return pli(r,u0+(u1-u0)*e+biais*(t-t0),t,k)
    for i in range(n):
        b.face([at(0,(i+1)/n,.0012),at(1,(i+1)/n,.0012),at(1,i/n,.0012),at(0,i/n,.0012)],sol)
    if long:
        m = max(3,round((t1-t0)*r.tall/rang))
        for j in range(m):
            f0, f1 = (j+.14)/m, (j+.72)/m
            for i in range(8):
                b.face([at(i/8,f1,.0024),at((i+1)/8,f1,.0024),at((i+1)/8,f0,.0024),at(i/8,f0,.0024)],tone)
        return
    m = max(3,round((u1-u0)/rang))
    for j in range(m):
        e0, e1 = (j+.14)/m, (j+.7)/m
        for i in range(n):
            b.face([at(e0,(i+1)/n,.0024),at(e1,(i+1)/n,.0024),at(e1,i/n,.0024),at(e0,i/n,.0024)],tone)


def vignoble(name, r, u0, u1, rangs, haze, rang=.17, sols=('d9c898','cdbb8c','c2b47c')):
    """The climats: plots side by side in terraces along the slope, with tracks and a few walls between them."""
    b = city_parts()
    for t0,t1 in rangs:
        u = u0+coteaux.uniform(0.,.5)
        while u < u1:
            w = coteaux.uniform(.9,2.1)
            a, c = t0+coteaux.uniform(-.02,.02), t1+coteaux.uniform(-.02,.02)
            vigne(b,r,u,u+w,a,c,coteaux.choices(VERTS,(5,5,4,4,4,1.2,1.6))[0],coteaux.uniform(-2.2,-1.),rang*coteaux.uniform(.9,1.15),
                  coteaux.choice(sols),coteaux.random() < .2)
            u += w+.07
    bd.veil(b,haze)
    b.draw('Valley • '+name,0,0,0).visible_shadow = False


def village(name, r, u, t, n, haze, clocher=1.):
    """A wine village at the foot of its slope: brown roofs round a pointed church tower."""
    b, k = city_parts(), 1/lens.scale(r.points[0,0,1])
    for _ in range(n):
        x, d, z = pli(r,u+coteaux.gauss(0,.55),min(.98,t+coteaux.gauss(0,.035)),.004)
        w, l, h = coteaux.uniform(.16,.3)*k, .16*k, coteaux.uniform(.09,.15)*k
        q = Cadre(b,x,d,z-.05*k,coteaux.uniform(-.5,.5))
        q.block(0,0,h/2,w,l,h,coteaux.choice(('cream','white','sandstone')))
        for s in (-1,1):
            q.face([(-s*w*.54,-s*l*.56,h),(s*w*.54,-s*l*.56,h),(s*w*.54,0,h+.09*k),(-s*w*.54,0,h+.09*k)],coteaux.choice(('Tuile 1','Tuile 0','Tuile 3')))
        if coteaux.random() < .5:
            plat(q,0,-l/2-.02,.3*h,.3*w,.4*h,'honey')
    bd.veil(b,haze)
    b.draw('Valley • '+name,0,0,0).visible_shadow = False
    x, d, z = pli(r,u,t,.006)
    bd.put(bd.church(clocher*k,1,wall='cream',roof='tile',cap='slate',head='needle',nave=.8,clock=False,storeys=2),name+' • clocher',x,d,z-.03*k,.7,haze=haze,flood=.25,paint=True)


def cote(name, profile, d, foot, haze, seed, bois=.3, **look):
    """One spur of the Côte: a smooth slope for the vines with a wood along its crest."""
    r = bd.hills(name,profile,d=d,foot=foot,haze=haze,seed=seed,canopy=0.,woods=('8a9a58','a0a562'),mist=.06,rugged=.16,**look)
    r.tall = max(h for _,h in profile)
    bd.hills(name+' • bois',[(u,h*1.05+.1) for u,h in profile],d=d+3.,foot=foot,haze=haze+.02,seed=seed+40,canopy=.13,woods=('35523a','557244'),mist=.05,rugged=.2,**look)
    return r


plaine = bd.plain('Plaine de la Saône',51,near=98.,far=172.,level=ville.base(98.)-.05,top=.4285,turn=.4,shrink=.34,cell=(11.,6.6),haze=(.3,.5),paint=60.,
                  crops=('8fa055','b9ae68','7a9450','cbb878','a3a65c'),woods=.2,villages=.05,leafy=.9)
bd.hills('Forêt de Cîteaux',[(-40,.5),(-30,.62),(-24,.44),(-19,.6),(-14,.42),(-9,.56),(-4,.4),(2,.5),(40,.5)],d=206.,foot=.4282,haze=.56,sky=.12,seed=4,detail=.5)
beaune = cote('Côte de Beaune',[(-40,.02),(-19.,.05),(-16.4,.36),(-13.4,.95),(-10.5,1.35),(-7.,1.5),(0.,1.7),(40,2.)],196.,.4283,.44,11,sky=.1,detail=.5)
nuits = cote('Côte de Nuits',[(-40,-.1),(-11.6,-.02),(-9.2,.4),(-6.6,1.15),(-4.2,1.75),(-1.,2.05),(4.,2.3),(9.,2.6),(40,3.)],172.,.4292,.29,8,sky=.07,detail=.6)
marsannay = cote('Côte de Marsannay',[(-40,-.2),(-2.6,-.05),(.4,.3),(3.,.95),(5.6,1.75),(8.4,2.45),(11.6,3.05),(15.,3.4),(18.4,3.75),(20.6,3.95),(23.4,3.9),(28.,3.5),(40,3.)],146.,.4338,.13,5,sky=.04,detail=.7)
vignoble('Marsannay • vignes',marsannay,1.6,27.,((.24,.42),(.44,.62),(.64,.81),(.83,.98)),.13,.2)
vignoble('Nuits • vignes',nuits,-9.2,9.,((.28,.5),(.53,.74),(.77,.97)),.29,.2)
vignoble('Beaune • vignes',beaune,-15.6,-4.,((.32,.62),(.66,.95)),.44,.21)
village('Marsannay-la-Côte',marsannay,6.1,.92,34,.18,1.15)
village('Couchey',marsannay,13.6,.8,26,.18,1.1)
village('Fixin',marsannay,19.4,.9,26,.18,1.05)
village('Gevrey-Chambertin',nuits,-4.6,.88,30,.33,1.)
village('Nuits-Saint-Georges',beaune,-12.2,.9,24,.46,.85)


# --- The market square -------------------------------------------------------------------
group('19  •  Place du marché')
foire = Random(1784)
p = city_parts()
dallage(p,-8.7,10.4,-5.3,6.9,'Dalles',.02,3.2)
dallage(p,2.9,5.1,6.9,20.2,'Dalles',.02,3.2)
dallage(p,-8.4,12.,20.2,24.8,'Gravier',.02,3.2)
p.draw('Hand-laid limestone paving',0,0,0)
p = city_parts()
for i in range(7):
    a = -8.7+3.18*i
    dallage(p,a-.09,a+.09,-5.3,6.9,'Pavé rose',.028,3.)
for i in range(1,4):
    b = -5.3+3.05*i
    for k in range(6):
        dallage(p,-8.61+3.18*k,-8.61+3.18*k+3.,b-.09,b+.09,'Pavé rose',.028,3.)
p.draw('Place • calepinage',0,0,0)


def cheval(q, robe, selle, k=1.):
    """A galloping wooden horse on its brass pole, nose to +u."""
    h = Cadre(q,0,0,0,0,k)
    h.tube((-.24,0,.36),(.2,0,.38),.105,robe,.1,7)
    h.tube((.17,0,.4),(.33,0,.62),.075,robe,.055,6)
    h.tube((.3,0,.63),(.46,0,.53),.06,robe,.035,6)
    h.tube((.12,0,.5),(.29,0,.68),.03,selle,.02,4)
    h.tube((-.3,0,.4),(-.42,0,.2),.035,selle,.012,4)
    for s in (-1,1):
        h.tube((.17,s*.06,.32),(.32,s*.06,.16),.032,robe,.02,4)
        h.tube((-.24,s*.06,.32),(-.36,s*.06,.12),.032,robe,.02,4)
    h.block(-.03,0,.485,.2,.17,.05,selle)
    h.tube((-.03,0,.0),(-.03,0,1.32),.014,'Or',n=5)


def manege(p, a, b, R=2.15):
    """The merry-go-round: a striped canopy with a row of bulbs, sixteen horses and a coach."""
    q = Cadre(p,*g(a,b),0.,T)
    lathe(q,0,0,[(0.,R+.3),(.09,R+.3),(.1,R+.02)],'Pierre grise',24)
    lathe(q,0,0,[(.1,R),(.2,R),(.21,R-.05)],'b8402f',24)
    q.face([((R-.05)*cos(i*pi/12),(R-.05)*sin(i*pi/12),.214) for i in range(24)],'Bois')
    lathe(q,0,0,[(.21,.62),(.3,.56),(1.62,.56),(1.72,.7)],'Enduit crème',12)
    for i in range(12):
        f = Cadre(q,0,0,0,i*pi/6+pi/12)
        plat(f,0,-.556,.42,.2,.86,('cool','Or')[i%2])
    n = 20
    def cercle(r, z, i):
        return r*cos(2*pi*i/n), r*sin(2*pi*i/n), z
    for i in range(n):
        m = ('c23b34','Toile')[i%2]
        for (r0,z0),(r1,z1) in (((R+.12,1.72),(.62*R,2.12)),((.62*R,2.12),(.16*R,2.78))):
            q.face([cercle(r0,z0,i),cercle(r0,z0,i+1),cercle(r1,z1,i+1),cercle(r1,z1,i)],m)
        q.face([cercle(R+.12,1.72,i),cercle(R+.12,1.72,i+1),cercle(R-.3,1.66,i+1),cercle(R-.3,1.66,i)][::-1],'Enduit crème')
        o = [cercle(R+.13,1.46,i),cercle(R+.13,1.4,i+.5),cercle(R+.13,1.46,i+1),cercle(R+.13,1.75,i+1),cercle(R+.13,1.75,i)]
        q.face(o,('e9c56a','2f5f7f')[i%2])
        q.face(o[::-1],'Enduit crème')
        for j in (0.,.5):
            x, y, z = cercle(R+.16,1.76,i+j)
            q.block(x,y,z,.06,.06,.06,'Ampoule')
    lathe(q,0,0,[(2.74,.16*R),(2.82,.4),(2.98,.36),(3.12,.12),(3.2,.05)],'Or',12)
    lathe(q,0,0,[(3.2,.04),(3.28,.1),(3.38,.1),(3.48,.02)],'c23b34',8)
    for ring,r,count in ((0,.8*R,11),(1,.52*R,6)):
        for i in range(count):
            t = 2*pi*(i+.35*ring)/count
            if ring == 0 and i == 3:
                continue
            c = Cadre(q,r*cos(t),r*sin(t),.21+.1*foire.random(),t+pi/2)
            cheval(c,foire.choice(('f4ead6','f4ead6','6d4a35','d9b98c','c9c3bb')),foire.choice(('b8402f','2f6b52','34608a','d3963a')),.92-.1*ring)
    t = 2*pi*3/11
    c = Cadre(q,.8*R*cos(t),.8*R*sin(t),.21,t+pi/2)
    rings(c,[[(.42*u,.22*v,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z in (.05,.3)],'2f6b52')
    c.block(-.4,0,.42,.08,.44,.36,'e9c56a')
    c.block(.4,0,.36,.08,.44,.26,'e9c56a')


def etal(p, a, b, toile, fruits, turn=0., w=1.42):
    """A market stall under a striped canopy."""
    q = Cadre(p,*g(a,b),0.,T+turn)
    q.block(0,-.06,.17,w-.16,.52,.3,'Bois')
    n = 7
    for i in range(n):
        q.block(((i+.5)/n-.5)*(w-.2),-.08,.36,(w-.2)/n-.03,.46,.09,foire.choice(fruits))
    for u in (-w/2+.05,w/2-.05):
        for v in (-.4,.4):
            q.block(u,v,.45,.03,.03,.9,'Acier')
    n = 6
    for i in range(n):
        u0, u1, m = (i/n-.5)*w*1.06, ((i+1)/n-.5)*w*1.06, (toile,'Toile')[i%2]
        q.face([(u0,-.56,.84),(u1,-.56,.84),(u1,.02,1.12),(u0,.02,1.12)],m)
        q.face([(u1,.5,.88),(u0,.5,.88),(u0,.02,1.12),(u1,.02,1.12)],m)
        q.face([(u0,-.56,.74),(u1,-.56,.74),(u1,-.56,.84),(u0,-.56,.84)],m)


def parasol(q, u, v, ton='Toile', r=.62, h=1.02, z=0.):
    q.vertical(u,v,z,z+h,.022,'Fonte',n=4)
    n = 8
    pts = [(u+r*cos(2*pi*i/n),v+r*sin(2*pi*i/n),z+h-.2) for i in range(n)]
    for i in range(n):
        q.face([pts[i],pts[(i+1)%n],(u,v,z+h+.02)],ton)


def table(q, u, v, z=0., n=4):
    q.vertical(u,v,z,z+.2,.025,'Fonte',n=4)
    q.vertical(u,v,z+.19,z+.215,.15,'Enduit blanc',n=8)
    o = foire.uniform(0,1.5)
    for i in range(n):
        c = Cadre(q,u+.3*cos(o+2*pi*i/n),v+.3*sin(o+2*pi*i/n),z,o+2*pi*i/n)
        c.block(0,0,.11,.13,.13,.02,'Bois')
        c.block(.065,0,.18,.02,.13,.13,'Bois')


def bareuzai(p, a, b):
    """The fountain with the little vintner who treads his grapes."""
    q = Cadre(p,*g(a,b),0.,T)
    lathe(q,0,0,[(0.,1.12),(.1,1.12),(.11,1.02),(.36,1.02),(.4,1.08),(.44,1.08),(.45,.9),(.3,.88)],'Pierre',16,caps=False)
    q.face([(.89*cos(i*pi/8),.89*sin(i*pi/8),.35) for i in range(16)],'Bassin')
    lathe(q,0,0,[(.2,.36),(.62,.3),(.68,.38),(.76,.38),(.8,.26),(1.3,.2),(1.36,.3),(1.44,.3)],'Pierre',9)
    lathe(q,0,0,[(1.44,.24),(1.66,.27),(1.7,.24)],'Bois',10)
    for s in (-1,1):
        q.tube((s*.07,0,1.66),(s*.05,0,1.95),.05,'Bronze',.06,6)
    lathe(q,0,0,[(1.92,.11),(2.1,.13),(2.26,.12),(2.32,.05)],'Bronze',8)
    lathe(q,0,-.01,[(2.3,.05),(2.37,.08),(2.46,.08),(2.52,.03)],'Bronze',8)
    q.tube((-.12,0,2.24),(-.24,-.1,2.02),.035,'Bronze',.03,5)
    q.tube((.12,0,2.24),(.26,-.06,2.4),.035,'Bronze',.03,5)


p = city_parts()
manege(p,-3.9,-.9)
bareuzai(p,.35,3.7)
p.draw('Manège et Bareuzai',0,0,0)
legumes, fleurs, epices = ('c8452f','e4a23a','6f9a3f','f1d9a0','8a3f5c','e06f3a'), ('e88fae','f4e3ea','c23b6a','f2c14e','8f6fc0','6f9a3f'), ('efe0b8','d9b06a','f3ead2','b88a4a','e6c98c')
p = city_parts()
toiles = '2f6b52','b8402f','34608a','d3963a','8c2f3c','c8693a'
for i,a in enumerate((2.7,4.3,6.6,8.2)):
    for j,b in enumerate((-4.2,-2.5,-.8,.9,2.6,4.3)):
        if (i,j) in ((0,5),(1,5)):
            continue
        etal(p,a+foire.uniform(-.04,.04),b+foire.uniform(-.06,.06),toiles[(i*2+j*3+(i*j)%2)%6],(legumes,legumes,fleurs,epices)[(i+2*j)%4])
p.draw('Marché • étals',0,0,0)
p = city_parts()
q = Cadre(p,*FOIRE,0.,T)
for b in (-5.02,-1.65,1.75,5.08):
    for a in (1.8,9.15):
        q.vertical(a,b,0.,2.02,.034,'Fonte',.026,6)
    rang_ = [(1.8+7.35*i/20,b,1.98-.36*sin(pi*i/20)) for i in range(21)]
    for u,v in zip(rang_,rang_[1:]):
        q.tube(u,v,.011,'Fer',n=3)
    for u,v,z in rang_[1:-1]:
        lathe(q,u,v,[(z-.09,.012),(z-.055,.04),(z-.015,.012)],'Ampoule',5)
p.draw('Marché • guirlandes',0,0,0)
p = city_parts()
q = Cadre(p,*FOIRE,0.,T)
for a,b,ton in ([(-9.6+.05*(k%2),-5.4+1.5*k,('Toile','b8402f')[k%2]) for k in range(8)]+[(5.9+1.55*k,6.35,('8c2f3c','Toile','8c2f3c')[k%3]) for k in range(4)]
                +[(-5.4+1.6*k,6.05,('Toile','2f6b52')[k%2]) for k in range(3)]):
    parasol(q,a,b,ton)
    table(q,a+.05,b-.05)
    table(q,a+foire.choice((-.72,.72)),b+foire.uniform(-.3,.3),n=3)
p.draw('Marché • terrasses',0,0,0)


# --- The market hall ---------------------------------------------------------------------
group('20  •  Les Halles')


def halles(p, a, b, w=8., l=10.6):
    """Iron, glass and a raised lantern, after the plans of the 1870s."""
    q = Cadre(p,*g(a,b),0.,T)
    m = 'Vert halles'
    q.block(0,0,.2,w+.3,l+.3,.4,'Pierre grise')
    q.block(0,0,1.15,w,l,1.5,'cool')
    for k in (0,3):
        f = Cadre(q,0,0,0,k*pi/2)
        span, out = (w,l/2) if k == 0 else (l,w/2)
        n = 7 if k == 0 else 9
        for i in range(n+1):
            f.block((i/n-.5)*span,-out-.03,1.2,.13,.14,1.6,m)
        for i in range(n):
            u = ((i+.5)/n-.5)*span
            plat(f,u,-out-.008,.4,span/n-.13,.62,'b5674c')
            plat(f,u,-out-.014,1.12,span/n-.24,.5,('honey','cool','amber','cool')[i%4])
            archivolt(f,u,-out-.03,1.46,span/n/2-.08,.3,.06,.06,m,6)
            for t in (-.25,.25):
                f.block(u+t*span/n,-out-.02,1.35,.03,.05,.6,m)
        f.block(0,-out-.02,1.92,span+.16,.12,.14,m)
    for s in (-1,1):                                     # lean-to roofs over the aisles
        o = [(s*(w/2+.14),-l/2-.14,1.98),(s*(w/2+.14),l/2+.14,1.98),(s*2.,l/2+.14,2.6),(s*2.,-l/2-.14,2.6)]
        q.face(o if s > 0 else o[::-1],'Zinc')
        for t in (-1,1):
            e = [(s*w/2,t*(l/2+.006),1.9),(s*2.004,t*(l/2+.006),1.9),(s*2.004,t*(l/2+.006),2.58),(s*w/2,t*(l/2+.006),1.99)]
            q.face(e if s*t > 0 else e[::-1],'Pierre')
        for i in range(8):
            v = ((i+.5)/8-.5)*l
            k = [(s*(3.55),v-.36,2.115),(s*3.55,v+.36,2.115),(s*2.5,v+.36,2.445),(s*2.5,v-.36,2.445)]
            k = [(x,y,z+.03) for x,y,z in k]
            q.face(k if s > 0 else k[::-1],'cool')
    q.block(0,0,2.75,4.,l,1.6,'cool')
    for k in (0,2):
        f = Cadre(q,0,0,0,k*pi/2)
        if k:
            continue
        f.block(0,-l/2-.02,2.1,4.1,.12,.12,m)
        archivolt(f,0,-l/2-.06,2.25,1.45,1.2,.14,.12,m,14)
        plat(f,0,-l/2-.006,1.96,3.98,1.56,'Pierre')
        arch(f,0,-l/2-.012,2.16,2.9,1.3,1.2,'honey',14)
        for i in range(1,8):
            t = pi*i/8
            trait(f,-l/2-.03-.001*i,(.45*cos(t),2.25+.4*sin(t)),(1.44*cos(t),2.25+1.18*sin(t)),.05,m)
        archivolt(f,0,-l/2-.05,2.25,.45,.4,.06,.05,m,8)
        polygon(f,[(-2.1,3.52),(2.1,3.52),(0,4.52)],-l/2-.05,.1,m)
        polygon(f,[(-1.6,3.64),(1.6,3.64),(0,4.38)],-l/2-.08,.05,'Pierre')
    f = Cadre(q,0,0,0,-pi/2)
    for i in range(13):
        f.block((i/12-.5)*l,-2.02,2.9,.08,.08,1.2,m)
    batiere(Cadre(q,0,0,0,pi/2),l,4.,3.5,1.05,'Ardoise bleue','Pierre',.16,.1,m,coyau=.05)
    q.block(0,0,4.58,.9,l-1.6,.34,'cool')
    batiere(Cadre(q,0,0,0,pi/2),l-1.4,.9,4.74,.34,'Zinc','Pierre',.12,.06,m,coyau=.05)
    for v in range(9):
        q.block(0,(v/8-.5)*(l-1.6),4.6,.94,.06,.32,m)


p = city_parts()
halles(p,16.2,.6)
p.draw('Les Halles',0,0,0)


# --- Tram and gardens --------------------------------------------------------------------
group('21  •  Tram et jardins')
VOIES = -6.95,-8.5
p = city_parts()
passages = (-14.2,-12.), (-3.2,-1.2), (5.4,7.4), (18.6,20.8)
bornes = [-46.]+[v for a in passages for v in a]+[46.]
for i,(a,b) in enumerate(zip(bornes,bornes[1:])):
    m = 'Herbe' if i%2 == 0 else 'Dalles'
    for v in VOIES:
        dallage(p,a,b,v-.58,v-.2,m,.02,4.)
        dallage(p,a,b,v-.16,v+.16,m,.02,4.)
        dallage(p,a,b,v+.2,v+.58,m,.02,4.)
    dallage(p,a,b,VOIES[1]+.58,VOIES[0]-.58,m,.02,4.)
p.draw('Gravel',0,0,0)
p = city_parts()
for v in VOIES:
    for s in (-1,1):
        x0, x1 = -46., 46.
        for k in range(12):
            a, b = x0+(x1-x0)*k/12, x0+(x1-x0)*(k+1)/12
            dallage(p,a,b,v+s*.18-.022,v+s*.18+.022,'Fer',.034,9.)
for b in (VOIES[0]+.66,VOIES[1]-.66):
    for i in range(23):
        q = Cadre(p,*g(-44.+4.*i,b),0.,T)
        q.block(0,0,.03,3.98,.14,.09,'Pierre grise')
p.draw('Tram • voies',0,0,0)


def rame(p, a, voie, sens=1):
    """A low-floor tram of five modules in blackcurrant, without any lettering."""
    lens_ = (1.9,1.1,2.1,1.1,1.9)
    u = -sum(lens_)/2-.12
    for i,l in enumerate(lens_):
        q = Cadre(p,*g(a+sens*(u+l/2),VOIES[voie]),.035,T+(0. if sens > 0 else pi))
        nez = {0:-1,4:1}.get(i,0)
        def coupe(z, r):
            k = [(-l/2,-.31),(l/2,-.31),(l/2,.31),(-l/2,.31)]
            if nez:
                k = [(x if x*nez < 0 else x-nez*r,y*(1. if x*nez < 0 else .8)) for x,y in k]
            return [(x,y,z) for x,y in k]
        rings(q,[coupe(.05,.1),coupe(.3,.0),coupe(.36,.02)],'Cassis')
        rings(q,[coupe(.36,.03),coupe(.68,.2)],'cool')
        rings(q,[coupe(.68,.2),coupe(.76,.24),coupe(.8,.34)],'Cassis')
        for s in (-1,1):
            n = max(1,round(l/.62))
            f = Cadre(q,0,0,0,0. if s < 0 else pi)
            for j in range(n):
                x = ((j+.5)/n-.5)*(l-.24)
                plat(f,x,-.318,.4,.42 if i%2 == 0 else .34,.26,sort.choice(('honey','cool','honey','smoke')))
            if i%2 == 0:
                plat(f,0,-.322,.12,.34,.56,'Cassis clair')
                plat(f,0,-.328,.36,.28,.28,'honey')
        q.block(0,0,.83,.6*l,.4,.08,'Zinc')
        if i < 4:
            q.block((l/2+.05),0,.42,.12,.5,.66,'Fer')
        if nez:
            for s in (-1,1):
                q.block(nez*(l/2-.02),s*.17,.2,.05,.1,.06,'opal')
        u += l+.1
    q = Cadre(p,*g(a,VOIES[voie]),.035,T)
    q.tube((-.3,0,.88),(.05,0,1.12),.015,'Fer',n=4)
    q.tube((.05,0,1.12),(-.2,0,1.42),.015,'Fer',n=4)
    q.block(-.2,0,1.43,.06,.36,.03,'Fer')


p = city_parts()
rame(p,-2.1,0)
rame(p,20.5,1,-1)
rame(p,-27.,1)
for i in range(8):
    a = -31.+9.*i
    q = Cadre(p,*g(a,(VOIES[0]+VOIES[1])/2),0.,T)
    q.vertical(0,0,0.,1.95,.045,'Fonte',.03,6)
    for s in (-1,1):
        q.tube((0,0,1.72),(0,s*.95,1.72),.02,'Fonte',n=4)
        q.tube((0,0,1.92),(0,s*.6,1.74),.012,'Fonte',n=4)
for v in VOIES:
    for k in range(9):
        a = -40.+9.*k
        p.tube((*g(a,v),1.5),(*g(a+9.,v),1.5),.008,'Fer',n=3)
p.draw('Tram',0,0,0)


def massif(q, w, l, tons, n):
    """A flower bed, planted in bands."""
    for i in range(n):
        u, v = foire.uniform(-.5,.5), foire.uniform(-.5,.5)
        k = foire.uniform(.8,1.2)
        lathe(q,u*w,v*l,[(.02,.04*k),(.1*k,.075*k),(.16*k,.055*k),(.19*k,.01)],tons[int((u*w/.8+v)%len(tons))],5)


def haie(p, a0, a1, b0, b1, w=.2, h=.24, m='Buis', o=FOIRE):
    """Clipped box round a bed."""
    q = Cadre(p,*o,0.,T)
    for (a,b),(c,d) in (((a0,b0),(a1,b0)),((a0,b1),(a1,b1))):
        q.block((a+c)/2,(b+d)/2,h/2,abs(c-a)+w,w,h,m)
    for a in (a0,a1):
        q.block(a,(b0+b1)/2,h/2-.004,w-.008,abs(b1-b0)-w,h-.008,m)


# The garden of the Hôtel de Vogüé, behind a wall on the square.
p = city_parts()
dallage(p,-6.,2.4,7.7,11.85,'Gravier',.02,3.)
for a0,a1 in ((-5.7,-2.4),(-1.2,2.1)):
    for b0,b1 in ((8.1,9.5),(10.,11.4)):
        dallage(p,a0,a1,b0,b1,'Herbe',.034,3.)
p.draw('Gravel',0,0,0)
p = city_parts()
for a0,a1 in ((-5.7,-2.4),(-1.2,2.1)):
    for b0,b1 in ((8.1,9.5),(10.,11.4)):
        haie(p,a0,a1,b0,b1)
        q = Cadre(p,*g((a0+a1)/2,(b0+b1)/2),0.,T)
        for k in range(4):
            lathe(q,(-1.2,1.2)[k%2],(-.4,.4)[k//2],[(0.,.17),(.1,.2),(.62,.03)],'Buis',7)
        massif(q,1.9,.8,fleurs[:4],34)
p.draw('Jardin de Vogüé • buis',0,0,0)
p = city_parts()
q = Cadre(p,*FOIRE,0.,T)
for a0,a1 in ((-6.2,-2.6),(-1.,2.5)):
    q.block((a0+a1)/2,7.35,.36,a1-a0,.2,.72,'Moellon')
    q.block((a0+a1)/2,7.35,.75,a1-a0+.06,.3,.08,'Pierre')
for a in (-6.2,-2.6,-1.,2.5):
    q.block(a,7.35,.56,.34,.34,1.12,'Pierre')
    q.block(a,7.35,1.15,.44,.44,.1,'Pierre dorée')
    lathe(q,a,7.35,[(1.2,.1),(1.3,.16),(1.42,.12),(1.5,.02)],'Pierre',8)
for i in range(9):
    q.vertical(-2.36+.14*i,7.35,.06,.86+.1*sin(i*pi/8),.012,'Fer',n=4)
q.block(-1.8,7.35,.72,1.26,.03,.03,'Fer')
p.draw('Jardin de Vogüé • mur',0,0,0)

# The promenade on our side of the tram.
p = city_parts()
for a0,a1 in ((-40.,-14.8),(-11.6,-3.8),(-.8,4.8),(8.,18.2),(21.2,40.)):
    dallage(p,a0,a1,-12.7,-10.3,'Herbe',.02,3.)
p.draw('Gravel',0,0,0)
p = city_parts()
for a0,a1 in ((-11.2,-7.9),(-7.5,-4.2),(-.4,4.4),(8.4,12.6)):
    haie(p,a0,a1,-12.3,-10.7,.18,.2)
    q = Cadre(p,*g((a0+a1)/2,-11.5),0.,T)
    massif(q,a1-a0-.5,1.2,fleurs[:4],round(34*(a1-a0)))
p.draw('Promenade • parterres',0,0,0)


def banc(p, a, b, turn=0.):
    q = Cadre(p,*g(a,b),0.,T+turn)
    for k in range(3):
        q.block(0,-.09+.075*k,.15,.68,.058,.022,'Bois')
    for k in range(2):
        q.block(0,.115,.23+.075*k,.68,.022,.055,'Bois')
    for s in (-1,1):
        q.block(s*.27,.01,.07,.035,.24,.14,'Fonte')


def velo(p, a, b, turn, tone):
    q = Cadre(p,*g(a,b),.02,T+turn)
    for u in (-.14,.14):
        archivolt(q,u,0,.09,.075,.075,.014,.012,'Fer',9,0.,2*pi)
    for e,o in (((-.14,.09),(-.05,.22)),((-.05,.22),(.1,.23)),((.1,.23),(-.01,.09)),((-.01,.09),(-.05,.22)),((.14,.09),(.095,.27))):
        q.tube((e[0],0,e[1]),(o[0],0,o[1]),.011,tone,n=4)
    q.block(-.055,0,.245,.075,.035,.018,'Fer')
    q.block(.095,0,.275,.02,.12,.014,'Fer')


def colonne(p, a, b):
    """An advertising pillar with plain sheets of colour."""
    q = Cadre(p,*g(a,b),0.,T)
    lathe(q,0,0,[(0.,.27),(.12,.27),(.13,.22),(1.26,.22),(1.28,.3),(1.37,.3),(1.5,.21),(1.62,.07),(1.74,.01)],'Bois vert',12)
    for k in range(6):
        plat(Cadre(q,0,0,0,k*pi/3),0,-.224,.24,.16,.86,foire.choice(('e9c56a','c9503f','f1e6d2','3f6a8f','8c2f3c','d9b98c')))


def kiosque(p, a, b):
    """The florist's kiosk: eight sides under a zinc cap."""
    q = Cadre(p,*g(a,b),0.,T)
    lathe(q,0,0,[(0.,.66),(.09,.66),(.1,.6),(1.08,.6)],'Bois vert',8,pi/8)
    lathe(q,0,0,[(1.06,.92),(1.13,.94),(1.3,.6),(1.52,.2),(1.56,.2),(1.7,.12),(1.8,.01)],'Zinc',8,pi/8)
    lathe(q,0,0,[(1.,.86),(1.07,.93)],'Bois vert',8,pi/8,caps=False)
    for k in range(8):
        f = Cadre(q,0,0,0,k*pi/4)
        plat(f,0,-.56,.46,.36,.5,('honey','amber')[k%2])
        plat(f,.006,-.566,.46,.02,.5,'Bois vert')
        if k%2 == 0:
            f.block(0,-.78,.13,.44,.24,.24,'Bois')
            for j in range(9):
                lathe(f,foire.uniform(-.17,.17),-.78+foire.uniform(-.08,.08),[(.25,.03),(.32,.06),(.38,.045),(.41,.01)],foire.choice(fleurs),5)


def abri(p, a, b, turn=0.):
    """A shelter at the tram stop."""
    q = Cadre(p,*g(a,b),0.,T+turn)
    q.block(0,0,.98,2.,.66,.05,'Enduit blanc')
    for u in (-.92,0.,.92):
        q.block(u,.26,.49,.035,.035,.96,'Fer')
    for u in (-.46,.46):
        q.block(u,.26,.56,.84,.014,.7,'cool')
    q.block(0,.12,.2,1.5,.16,.03,'Bois')


# The garden at our feet, under limes that stand below the edge of the picture.
p = city_parts()
dallage(p,-18.,5.6,-19.4,-12.9,'Gravier',.02,3.)
p.draw('Gravel',0,0,0)
p = city_parts()
kiosque(p,3.2,-14.5)
colonne(p,-7.5,-4.7)
colonne(p,9.5,5.9)
for a,b,turn in ((-10.2,-13.1,0.),(-8.6,-13.1,0.),(-6.6,-13.1,0.),(-5.,-13.1,0.),(.4,-13.1,0.),(2.,-13.1,0.),(-3.4,-14.3,pi/2),(-.7,-14.7,pi/2),
                 (-1.2,.9,pi/2),(-1.2,-1.4,pi/2),(1.6,5.6,0.),(-7.1,-3.4,-pi/2),(-7.1,1.8,-pi/2),(9.7,-.4,pi/2)):
    banc(p,a,b,turn)
for i in range(7):
    velo(p,4.4+.02*i,-5.05+.17*i,.06*(-1)**i,('b8402f','34608a','e2d5b4','2f6b52')[i%4])
    velo(p,-5.6+.24*i,-13.75,pi/2+.08*(-1)**i,('34608a','d3963a','8c2f3c','c3cacf')[i%4])
for a in (10.6,13.2):
    abri(p,a,-5.75)
for i in range(16):
    a = -8.4+1.2*i
    if not 5.2 < a < 7.6:
        lathe(p,*g(a,-5.72),[(0.,.055),(.26,.05),(.29,.065),(.35,.05),(.38,.01)],'Fonte',6)
p.draw('Jardin • kiosque et bancs',0,0,0)


# --- Trees -------------------------------------------------------------------------------
group('22  •  Platanes')
feuilles = Batch([foliage('Feuille '+h,h) for h in ('2f4a28','3f6330','567f38','749a42','98b250','4a6c3f','7f9c4e','b0bd66')])
branches, vert = city_parts(), Random(1360)
platane, tilleul = (5,1,2,6,7), (0,1,2,3,4)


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


def arbre(x, d, h, large=1., shade=platane, sprigs=30, n=12, leaf=.9, z=0.):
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


def bosquet():
    global branches
    branches.draw('Plane trees • branches',0,0,0)
    branches = city_parts()
    ob = feuilles.flush('Plane trees')
    if ob:
        ob['breeze'] = .34


for a in (-8.05,):
    for b in (-4.4,-1.9,.6,3.1,5.6):
        arbre(*g(a,b),vert.uniform(2.7,3.1))
for a,b in ((-5.3,5.),(-2.6,5.2),(2.55,5.3)):
    arbre(*g(a,b),vert.uniform(2.3,2.6),.95)
for b in (-4.6,-1.7,1.2,4.1):
    arbre(*g(10.9,b),vert.uniform(2.6,3.))
bosquet()
for a in (-32.,-28.6,-25.,-21.4,-18.,-15.6,13.6,16.8,22.6,26.):
    arbre(*g(a,-11.5),vert.uniform(2.7,3.2))
bosquet()
for a,b in ((-9.6,-16.2),(-7.2,-16.6),(-4.7,-16.9),(-2.2,-17.2),(.4,-17.4),(3.,-17.6),(5.2,-17.4)):
    arbre(*g(a,b),vert.uniform(2.5,2.9),1.05,tilleul)
bosquet()
for a,b,h in ((-6.9,22.,2.8),(-5.,23.2,2.5),(10.6,21.6,2.6),(13.2,21.4,2.8),(16.,21.8,2.7),(-6.9,10.,2.5),(20.6,13.4,2.8),(20.4,9.6,2.6)):
    arbre(*g(a,b),h)
bosquet()
for a0,a1,b0,b1 in cours:                                # a tree or two in every yard
    for k in range(2 if a1-a0 < 13. else 3):
        a, b = a0+(a1-a0)*(k+vert.uniform(.35,.65))/(2 if a1-a0 < 13. else 3), (b0+b1)/2+vert.uniform(-.3,.3)
        x, d = g(a,b)
        if abs(x) < 22.+.12*(d+20.) and plots.fits(x,d,.9,.9,T):
            arbre(x,d,vert.uniform(2.9,3.7),.85,tilleul,24,10)
bosquet()


# --- People and light --------------------------------------------------------------------
group('23  •  Passants et lumières')
r = Random(1455)
habits = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
pas_ = []
for n,a0,a1,b0,b1 in ((34,-8.,2.,-5.2,6.4),(26,2.,9.8,-5.2,5.8),(12,3.1,4.9,7.,20.),(10,5.4,18.,6.,7.1),(16,-30.,-9.,-6.1,-5.5),(12,-12.,18.,-10.1,-9.5),(8,-5.,12.,20.6,24.2),(8,11.4,12.,-6.,6.),(16,-10.,2.4,-15.2,-13.6),(9,9.4,14.4,-5.7,-5.3)):
    for _ in range(n):
        a, b = r.uniform(a0,a1), r.uniform(b0,b1)
        if hypot(a+3.9,b+.9) < 2.7 or hypot(a-.35,b-3.7) < 1.3 or b < -6.2 and b > -9.2:
            continue
        pas_.append((*g(a,b),.02,r.choice((1,2,2,3))))
strollers('Dijonnais',9,pas_,habits,.4)


def lanterne(p, x, d, z=0., h=1.25):
    """A cast-iron post with a glazed lantern."""
    lathe(p,x,d,[(z,.075),(z+.08,.07),(z+.14,.035),(z+h-.22,.024)],'Fonte',6)
    lathe(p,x,d,[(z+h-.22,.05),(z+h-.2,.055),(z+h,.095)],'Verre de lanterne',6)
    lathe(p,x,d,[(z+h,.115),(z+h+.03,.11),(z+h+.12,.03),(z+h+.18,.01)],'Fonte',6)


p, feux = city_parts(), []
for a,b,k in ([(-8.4+4.2*i,-5.5,1.) for i in range(5)]+[(-8.55,-4.,1.),(-8.55,4.1,1.),(1.1,-2.6,1.),(1.1,1.4,0.),(9.6,-3.5,1.),(9.6,2.6,1.),(-1.2,6.3,1.),
               (3.1,9.2,1.),(4.9,12.6,0.),(3.1,16.,1.),(4.9,19.4,1.),(-3.,20.8,1.),(-7.4,20.6,1.),(9.,20.6,1.),(14.6,20.8,1.),(19.6,8.,1.),(19.6,13.,0.),(12.,6.2,1.)]
              +[(-31.+5.2*i,-5.8,1.) for i in range(5)]+[(-29.+5.2*i,-9.9,(1.,0.)[i%2]) for i in range(10)]
              +[(-9.6,1.9,1.),(-15.,1.9,1.),(-20.,1.9,0.),(-9.,11.3,1.),(-14.,11.3,1.),(-19.,11.3,0.),(-7.,20.7,1.),(-13.,20.7,1.),(-18.5,20.7,0.),(-10.,30.1,1.),(-16.,30.1,1.),
                (24.,17.5,1.),(24.,26.9,1.),(20.8,20.,1.)]):
    x, d = g(a,b)
    lanterne(p,x,d)
    if k:
        feux.append((x,d,1.3))
p.draw('Lanternes',0,0,0)
for x,d,z in feux:
    lamp('Rue • lanterne',xyz(x,d,z),30.,.1,'ffc47c')
for k in range(3):
    t = -pi/2+.35+k*tau/3
    lamp('Manège • ampoules',xyz(*g(-3.9+1.25*cos(t),-.9+1.25*sin(t)),1.5),30.,.35,'ffcf86')
for a,b,z,watts in ((5.45,-3.35,1.5,34.),(5.45,.05,1.5,34.),(5.45,3.45,1.5,34.),(3.5,-5.45,.95,20.),(7.4,-5.45,.95,20.)):
    lamp('Marché • guirlande',xyz(*g(a,b),z),watts,.35,'ffce8c')
for u,v,z,watts,cible_ in ((-1.9,-4.9,6.2,230.,(0.,-1.4,10.4)),(2.1,-4.9,6.2,230.,(0.,-1.4,10.4)),(-4.4,-1.2,6.6,150.,(-1.4,0.,10.4))):
    q = Cadre(p,0.,0.,0.,T)
    lamp('Tour • projecteur',xyz(*q.point(u,v,z)),watts,.5,'ffd9a8',xyz(*q.point(*cible_)))
q = Cadre(p,*NOTRE,0.,T)
lamp('Notre-Dame • projecteur',xyz(*q.point(-3.4,-4.6,.4)),60.,.5,'ffd9a8',xyz(*q.point(-2.,-1.,4.6)))
lamp('Vogüé • projecteur',xyz(*g(-1.8,8.),.4),55.,.6,'ffd2a0',xyz(*g(-1.8,13.),2.8))
x, d = LIBERATION
lamp('Libération • lanternes',xyz(x-.4,d+1.6,2.4),110.,.8,'ffcf96')

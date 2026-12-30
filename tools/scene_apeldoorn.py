"""Apeldoorn. The gardens of Het Loo from the air over their north end, down the axis to the palace and the town.

The view looks to about 172 degrees, exactly along the axis, so that the garden lies in the picture as a symmetrical pattern.
From the viewer to the palace: the two curved colonnades and the King's Fountain in the upper garden, the cross walk, the
sunken lower garden with its eight parterres, Venus in the middle, the globes to both sides of her and a cascade at either
end of the cross axis, the wall with the orange trees. The palace turns its garden front to the viewer, which faces north.
Behind it the forecourt with the glass floor of the new museum and the blue and gold railing, the avenue of beeches, the
royal stables to the right (south-west).

The town lies to the left of the axis (south-east), as on the map: Loolaan with the Grote Kerk, town hall, office towers, the
steam railway to Dieren. A paper mill of Ugchelen stands to the right of the axis. On the horizon the flat valley of the
IJssel in the left half, with Zutphen (123 degrees) moved in from outside the frame to the left of the town, and the woods
and heath of the Veluwe in the right half. Deventer lies due east of the palace (82 degrees) and stays out of the picture.

One metre here is about 5 m at the palace, 7 m across the garden. The oaks of the cross walk only stand at its ends.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_material
from civic import lathe, strollers, tricolour
from country_homes import Frame, finish
from hillside import TreeSpan, aim_camera, color, foliage, key, moments, sunset as sky_side

pitch, richt = 17.5, 1.9
helling = radians(pitch)
aim_camera(xyz(0.,-focus*cos(helling),richt+focus*sin(helling)),pitch,480)
import backdrop as bd

lens = bd.Lens()

# --- The plan: x right (west), d away (south), the palace front stands at d = 0 -------------------------------------
DIEP = -.55                       # level of the lower garden
MUUR, TALUD = -2.7, -25.8         # the wall below the palace, the foot of the northern slope
VOET, KRUIN, WAL = 8.05, 8.85, 10.4   # foot and crest of the side slopes, outer edge of the raised walks
VENUS, KONING = -14.5, -36.4      # the two fountains on the axis
BOOG, HART = 8.4, -37.4           # radius and centre of the colonnades
ZUID = 15.                        # from here on the ground belongs to the town
RONDEN = (17.1,-23.),(17.4,-37.)  # round lawns with statues in the woods, the same on both sides


def glatt(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def bodem(x, d):
    s = abs(x)
    if s < KRUIN and TALUD-.8 < d < MUUR+.08:
        return DIEP*(1-min(1.,max(0.,(s-VOET)/(KRUIN-VOET),(TALUD-d)/.8,(d-MUUR+.08)/.16)))
    # The woods and the lawns in front roll a little.
    w = max(glatt((s-14.2)/3.),glatt((-48.5-d)/4.)*glatt((s-1.6)/3.))*glatt((13.-d)/3.)
    for a,b in RONDEN:
        w *= glatt((hypot(s-a,d-b)-1.5)/1.8)
    w *= glatt(max((s-17.7)/2.,(-11.4-d)/1.8,(d-.6)/1.8))     # the gardens beside the palace are level
    return w*(.13*sin(.31*x+.4)*sin(.27*d)+.1*sin(.23*x-.33*d))


# --- Materials --------------------------------------------------------------------------------------------------------
group('09  •  Baksteen, leien, buxus en grind')
surface('Baksteen','905c4b',.84,texture=('6e4436',(3.4,3.4,11.),.004))
surface('Baksteen donker','704234',.85,texture=('573228',(4.,4.,12.),.004))
surface('Rollaag','b9745a',.8,texture=('9a5b45',(9.,9.,3.),.003))
surface('Zandsteen','e5dbc8',.72,texture=('c3b498',(5.,5.,6.),.005))
surface('Lijstwerk','f5f1e6',.58,texture=('e2dccd',(4.,4.,4.),.002))
surface('Kozijn','f7f4ec',.55)
surface('Leien','66707d',.52,.12,('4d5664',(2.2,2.2,9.),.006))
surface('Lood','9aa1a8',.5,.4,('7f868e',(4.,4.,4.),.003))
surface('Marmer','f5f2ec',.4,texture=('dad5cc',(7.,7.,7.),.003))
surface('Grind','d8c298',.94,texture=('bea578',(5.,5.,5.),.004))
surface('Grind wit','f1e9d6',.92,texture=('ddd0b5',(8.,8.,8.),.003))
surface('Grind rood','bb5f45',.92,texture=('9a4632',(8.,8.,8.),.003))
surface('Gazon','79a743',.95,texture=('5f8d36',(1.7,1.7,1.7),.01))
surface('Buxus','4d7a36',.95,texture=('2c4f1f',(11.,11.,11.),.02))
surface('Taxus','3d6636',.95,texture=('20411f',(12.,12.,12.),.03))
surface('Haagbeuk','6b9440',.95,texture=('426a29',(8.,8.,8.),.05))
surface('Oranjeblad','4f7d36',.9,texture=('2c5220',(14.,14.,14.),.03))
surface('Sinaasappel','f08a24',.6)
surface('Kuip','a9764a',.75,texture=('7d5232',(12.,12.,2.),.006))
surface('Kuipband','3b3d42',.5,.5)
surface('Goud','eab841',.3,.75,('bb872b',(8.,8.,8.),.003))
surface('Hekblauw','2f63b0',.5,.2)
surface('Watersteen','d3c7ae',.6,texture=('aa9c80',(4.,4.,4.),.004))
surface('Schors','7a6d5e',.9,texture=('4f443a',(8.,8.,3.),.01))
surface('Aarde','4a3a2c',.95)
surface('IJzer','34373c',.5,.5)
surface('Bankwit','f3efe5',.6)
surface('Schuim','eff6f6',.5,texture=('aacad0',(7.,7.,7.),.02))


def ruit(naam, tone, shade, glans=0., licht='ffb35a'):
    """Window glass. With glans it is plain by day and lit from dusk to dawn."""
    mat = surface(naam,tone,.18,.38,(shade,(3.,3.,3.),.001),1. if glans else 0)
    if glans:
        bs = mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = color(licht)
        for frame,phase in moments:
            key(bs.inputs['Emission Strength'],'default_value',glans*dict(night=1.,dusk=.75,evening=.12,dawn=.4,day=0.)[phase],frame)
    return mat


ruit('Glas','55656f','37454f')
ruit('Glas verlicht','62717a','45535d',1.25,'ffa94e')
ruit('Hofglas','b4ccd2','93b1ba',.45,'fff0d2')     # the panes in the forecourt, over the museum below
ruit('Lantaarnglas','f4ead0','e2d2aa',9.,'ffc77c')


def bloemen(naam, tones, grid=9.):
    """A bed in flower: small spots of colour among green leaves."""
    mat = surface(naam,tones[0],.9)
    g = bd._Graph(mat)
    at = g.node('NewGeometry').outputs['Position']
    cells = g.node('TexVoronoi',at,None,grid)
    ramp = g.node('ValToRGB',g.node('SeparateColor',cells.outputs['Color']).outputs[0])
    ramp.color_ramp.interpolation = 'CONSTANT'
    stops = ramp.color_ramp.elements
    while len(stops) < len(tones):
        stops.new(.5)
    for i,(stop,tone) in enumerate(zip(stops,tones)):
        stop.position, stop.color = i/len(tones), color(tone)
    spot = g.node('MapRange',cells.outputs['Distance'],.2,.5,1.,.35).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(spot,color('4d6c30'),ramp.outputs[0]))
    return mat


# Orange and Nassau blue, with white, yellow and rose between them.
bloemen('Border oranje',('f2872a','fbf0dc','f2b23a','e9602c','fbf0dc'))
bloemen('Border blauw',('5a68cc','fbf4ea','8a86de','4a58b8','e9dff2'))
bloemen('Border bont',('ef8a2e','6470d0','fbf4ea','e56a9c','f3c93e','7d78d6'))

# Lawn, forest floor and gravel of the ground follow the mesh.
surface('Parkgrond','7ba645',.95,texture=('628f39',(1.4,1.4,1.4),.02))
_g = bd._Graph(material('Parkgrond'))
_gras = _g.bs.inputs['Base Color'].links[0].from_socket
_gras = _g.blend(_g.node('MapRange',_g.noise(.3,2.),.45,.64,0.,.35).outputs[0],_gras,color('a9b75c'))
_bos = _g.blend(_g.noise(1.2,4.),color('3f5428'),color('63803a'))
_grond = _g.blend(_g.node('Attribute',attribute_name='Bos').outputs['Fac'],_gras,_bos)
_grind = _g.blend(_g.noise(4.,3.),color('ccb489'),color('e0cba2'))
_g.set(_g.bs.inputs['Base Color'],_g.blend(_g.node('Attribute',attribute_name='Grind').outputs['Fac'],_grond,_grind))
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .012
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .08
_ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
_ramp.elements[0].color, _ramp.elements[1].color = color('2f6a78'),color('64a6ac')


# --- Shapes -------------------------------------------------------------------------------------------------------------
def linksom(ring):
    """The outline counterclockwise from above."""
    return ring if sum(a*q-p*b for (a,b),(p,q) in zip(ring,ring[1:]+ring[:1])) > 0 else ring[::-1]


def zug(f, line, profil, mat, *, ring=False, kappen=True):
    """Sweep a profile of (outwards, up) points along a line of (x, d) or (x, d, z). Seen from outside the line runs from
    left to right, a ring counterclockwise from above. The profile starts at the outer foot."""
    n, m, vs = len(line), len(profil), []
    for i,p in enumerate(line):
        out = []
        for a,b in ((line[i-1],p),(p,line[(i+1)%n])):
            lang = hypot(b[0]-a[0],b[1]-a[1])
            if (ring or 0 < i or a is p) and (ring or i < n-1 or b is p) and lang > 1e-6:
                out.append(((b[1]-a[1])/lang,(a[0]-b[0])/lang))
        (a,b), (c,e) = out[0], out[-1]
        k = 1/max(.35,1+a*c+b*e)
        z = p[2] if len(p) > 2 else 0.
        vs += [(p[0]+(a+c)*k*o,p[1]+(b+e)*k*o,z+h) for o,h in profil]
    fs = [(i*m+j,(i+1)%n*m+j,(i+1)%n*m+j+1,i*m+j+1) for i in range(n if ring else n-1) for j in range(m-1)]
    if kappen and not ring and m > 2:
        fs += [tuple(range(m)),tuple(range(n*m-1,n*m-m-1,-1))]
    f.shape(vs,fs,mat)


def inzet(ring, o):
    """The same outline, o metres further in."""
    out = []
    for i,p in enumerate(ring):
        a, b = ring[i-1], ring[(i+1)%len(ring)]
        u, v = hypot(p[0]-a[0],p[1]-a[1]), hypot(b[0]-p[0],b[1]-p[1])
        q, r = ((p[1]-a[1])/u,(a[0]-p[0])/u), ((b[1]-p[1])/v,(p[0]-b[0])/v)
        k = o/max(.35,1+q[0]*r[0]+q[1]*r[1])
        out.append((p[0]-(q[0]+r[0])*k,p[1]-(q[1]+r[1])*k))
    return out


def vlak(f, ring, z, mat, rand=.05):
    """A level plot with a low edge."""
    f.shape([(x,d,z) for x,d in ring],[tuple(range(len(ring)))],mat)
    if rand:
        zug(f,ring,[(0,z-rand),(0,z)],mat,ring=True)


def haag(f, line, w, h, mat='Buxus', *, z=0., ring=False):
    """A clipped hedge with slightly battered sides."""
    zug(f,line,[(w/2,z-.03),(w/2-.01,z+h),(-w/2+.01,z+h),(-w/2,z-.03)],mat,ring=ring)


def ranke(f, line, w0, w1, h, z, mat='Buxus'):
    """A scroll of box that tapers from w0 to w1."""
    n, vs = len(line), []
    for i,(x,d) in enumerate(line):
        a, b = line[max(0,i-1)], line[min(n-1,i+1)]
        lang = hypot(b[0]-a[0],b[1]-a[1])
        p, q = (b[1]-a[1])/lang, (a[0]-b[0])/lang
        w = .5*(w0+(w1-w0)*i/(n-1))
        vs += [(x+p*w*k,d+q*w*k,z+t) for k,t in ((1,-.01),(.92,h),(-.92,h),(-1,-.01))]
    f.shape(vs,[(i*4+j,i*4+4+j,i*4+5+j,i*4+1+j) for i in range(n-1) for j in range(3)]+[(0,1,2,3),(n*4-1,n*4-2,n*4-3,n*4-4)],mat)


def dreh(f, x, d, rows, mat, n=8, stretch=1.):
    """A turned shape through (height, radius) rows."""
    ring = [(cos(2*pi*(j+.5)/n),stretch*sin(2*pi*(j+.5)/n)) for j in range(n)]
    f.shape([(x+u*r,d+v*r,z) for z,r in rows for u,v in ring],
            [(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(len(rows)-1) for j in range(n)]
            +[tuple(range((len(rows)-1)*n,len(rows)*n))],mat)


def ovaal(x, d, a, b, n=32, turn=0.):
    return [(x+a*cos(2*pi*j/n+turn),d+b*sin(2*pi*j/n+turn)) for j in range(n)]


def cirkel(x, d, r, a0, a1, n):
    """Points on a circle, angles in degrees counterclockwise from the right."""
    return [(x+r*cos(radians(a0+(a1-a0)*i/n)),d+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def vaas(f, x, d, z, h, mat='Zandsteen', n=7):
    f.box(x,d,z+.07*h,.34*h,.34*h,.14*h,mat)
    dreh(f,x,d,[(z+.14*h,.1*h),(z+.24*h,.07*h),(z+.36*h,.2*h),(z+.62*h,.27*h),(z+.72*h,.17*h),(z+.8*h,.24*h)],mat,n)


def figuur(f, x, d, z, h, mat, look, *, n=6, arme=2):
    """A draped figure on its own feet, weight on one leg."""
    lean, turn = look.uniform(-.05,.05)*h, look.uniform(0,2*pi)
    c, s = cos(turn), sin(turn)
    rows = ((0.,.13,0.),(.18,.12,.2),(.42,.12,.6),(.5,.135,.9),(.58,.105,1.),(.74,.135,.8),(.81,.09,.6),(.845,.045,.5))
    vs = [(x+lean*q+w*h*cos(2*pi*j/n),d+.72*w*h*sin(2*pi*j/n),z+v*h) for v,w,q in rows for j in range(n)]
    f.shape(vs,[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(len(rows)-1) for j in range(n)]+[tuple(range((len(rows)-1)*n,len(rows)*n))],mat)
    f.lump(x+.5*lean,d,z+.915*h,.058*h,.062*h,.078*h,mat,n=6)
    for q in (-1,1)[:arme]:
        hoch = look.random()
        a = (x+.7*lean+q*.12*h,d,z+.775*h)
        b = (a[0]+q*.09*h,d-.03*h*s,z+(.62+.24*hoch)*h)
        f.tube(a,b,.036*h,mat,.03*h,n=5)
        f.tube(b,(b[0]-q*(.1-.16*hoch)*h,d-.13*h*abs(c),z+(.54+.5*hoch)*h),.03*h,mat,.02*h,n=5)


def kegel(f, x, d, z, h, r, n=7):
    """A clipped cone of yew."""
    dreh(f,x,d,[(z-.02,.8*r),(z+.12*h,r),(z+.55*h,.55*r),(z+h,.06*r)],'Taxus',n)


def oranjeboom(f, x, d, z, h, look):
    """An orange tree in its wooden tub."""
    f.box(x,d,z+.14*h,.3*h,.3*h,.28*h,'Kuip')
    f.box(x,d,z+.2*h,.312*h,.312*h,.025*h,'Kuipband')
    f.tube((x,d,z+.26*h),(x,d,z+.62*h),.022*h,'Schors',.018*h,n=4)
    f.lump(x,d,z+.78*h,.225*h,.225*h,.23*h,'Oranjeblad',look,n=6)
    for i in range(5):
        a, e = look.uniform(pi,2*pi), look.uniform(-.5,.9)
        f.lump(x+.21*h*cos(a)*cos(e),d+.21*h*sin(a)*cos(e),z+(.78+.21*sin(e))*h,.036*h,.036*h,.036*h,'Sinaasappel',n=4,bands=2)


def spiegel(naam, f, ring, z, midden=None):
    """A sheet of water with a finer middle, so that its ripples have room."""
    x, d = midden or (sum(p[0] for p in ring)/len(ring),sum(p[1] for p in ring)/len(ring))
    n, vs, fs = len(ring), [tuple(f.p(x,d,z))], []
    for i,q in enumerate((.25,.5,.75,1.)):
        vs += [tuple(f.p(x+(a-x)*q,d+(b-d)*q,z)) for a,b in ring]
        for j in range(n):
            k = (j+1)%n
            fs.append((0,1+j,1+k) if not i else (1+(i-1)*n+j,1+i*n+j,1+i*n+k,1+(i-1)*n+k))
    return mesh(naam,vs,fs,'Fjord',True)


def straal(f, a, b, top, r=.014, n=9, mat='Schuim'):
    """A thin arc of water from a to b that rises `top` metres."""
    p = [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t+4*top*t*(1-t)) for t in [i/n for i in range(n+1)]]
    for i,(u,v) in enumerate(zip(p,p[1:])):
        f.tube(u,v,r*(1+.7*i/n),mat,r*(1+.7*(i+1)/n),n=4)


def fontein(naam, x, d, z, h, zaad=31):
    """A tall jet on an upright sheet: a white shaft that frays towards the top and a veil of drops that fall back beside it."""
    X, U = np.meshgrid(np.linspace(-.125*h,.125*h,45),np.linspace(-.012*h,1.05*h,141),indexing='ij')
    t = U/h
    korn = lambda a, b, k, octaven=4: bd._fractal(a,b,zaad+k,octaven,.56)
    zacht = lambda a: (lambda q: q*q*(3-2*q))(np.clip(a,0,1))
    midden = h*(.004*np.sin(5*t)+.012*np.clip(t,0,2)**3)
    wolk = korn(X*8.4,U*2.8,1)
    s = (X-midden)/(h*(.011+.027*np.clip(t,0,2)**1.5)*(1.+.6*wolk*np.clip(t*2,0,1)))
    kern = zacht((1.25-np.abs(s))/.55)*zacht((1.+.05*korn(X*7,U*1.4,2)-t)/.07)
    # Drops leave the shaft on both sides and fall back beside it.
    q = np.abs(X-midden)/h
    p = t+(q/.092)**(1/.62)*.8
    draden = np.clip(.5+1.1*korn(X*12.5,U*1.4,3,5),0,1.25)
    sluier = zacht((1.02-p)/.2)*zacht((p-.2)/.4)*np.exp(-1.5*np.clip(p-t,0,2))*(.2+.85*draden)*.82
    schuim = .95*np.exp(-np.clip(t,0,None)/(.02+.014*np.clip(korn(X*4.4,U*.8,7)+.5,0,2)))*zacht((.105-q)/.05)
    dekking = np.clip(1-(1-.985*kern)*(1-sluier)*(1-schuim),0,1)*zacht((U+.012*h)/(.01*h))
    rond, dicht, kant = np.clip(s,-1,1), np.clip(kern*1.2,0,1), 1 if sky_side > 0 else -1
    helder = dict(evening=dicht*(.55+.4*kant*rond+.3*wolk)+(1-dicht)*(.62+.4*(draden-.5)),
                  dawn=dicht*(.52-.4*kant*rond+.3*wolk)+(1-dicht)*(.46+.4*(draden-.5)),
                  day=dicht*(.74+.18*rond+.35*wolk)+(1-dicht)*(.7+.4*(draden-.5)))
    mat = surface(naam,'eef2f6',.9)
    mat.cycles.emission_sampling = 'NONE'
    g = bd._Graph(mat)

    def lees(label, uit='Fac'):
        a = g.node('Attribute')
        a.attribute_name = label
        return a.outputs[uit]

    zon = g.node('VectorMath',lees('Glans','Color'),(0,0,0),operation='DOT_PRODUCT')
    donker, licht = g.node('RGB').outputs[0], g.node('RGB').outputs[0]
    gloed = g.node('Emission',g.blend(zon.outputs['Value'],donker,licht))
    nacht = {}
    for frame,phase in moments:
        welk, laag, k, hoog, m, lampen = dict(
            evening=((1,0,0),'a4aed2',.9,'ffe9cf',2.7,0.), day=((0,0,1),'a9c4e4',1.05,'ffffff',2.6,0.), dawn=((0,1,0),'a4acd8',.72,'ffdcc8',1.6,.3),
            dusk=((1,0,0),'939ad0',.66,'f2ecff',1.35,.8), night=((1,0,0),'8fa2d4',.72,'f6f7ff',1.9,1.))[phase]
        key(zon.inputs[1],'default_value',welk,frame)
        key(donker,'default_value',color(laag,k),frame)
        key(licht,'default_value',color(hoog,m),frame)
        nacht[phase] = lampen
    # The lamps stand in the basin, their light fades on the way up.
    g.set(gloed.inputs[1],g.math('MULTIPLY_ADD',g.math('SUBTRACT',lees('Schijn'),1.),g.daily(nacht),1.))
    g.set(g.nt.nodes['Material Output'].inputs['Surface'],g.node('MixShader',lees('Sluier'),g.node('BsdfTransparent').outputs[0],gloed.outputs[0]).outputs[0])
    nu, nv = X.shape
    X, U = X+x, U+z
    punten = np.stack((C*X+S*d,-S*X+C*d,U),-1).reshape(-1,3)
    i, j = np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij')
    k = (i*nv+j).ravel()
    vlakken = np.stack((k,k+nv,k+nv+1,k+1),1)
    vlakken = vlakken[dekking.reshape(-1)[vlakken].max(1) > .006]
    used, vlakken = np.unique(vlakken,return_inverse=True)
    ob = mesh(naam,punten[used].tolist(),vlakken.reshape(-1,4).tolist(),mat,True)

    def merk(label, soort, slot, data):
        ob.data.attributes.new(label,soort,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())

    merk('Glans','FLOAT_COLOR','color',np.stack([np.clip(helder[v],0,1) for v in ('evening','dawn','day')]+[np.ones(X.shape)],-1).reshape(-1,4)[used])
    merk('Sluier','FLOAT','value',dekking.reshape(-1)[used])
    merk('Schijn','FLOAT','value',np.clip(1.25*np.exp(-1.1*np.clip(t,0,1)),.35,1.25).reshape(-1)[used])
    ob.visible_shadow = False
    return ob


# --- Ground ----------------------------------------------------------------------------------------------------------------
group('10  •  Tuinen en park')


def open_(x, d):
    """1 in the open, 0 under trees."""
    s = abs(x)
    if d > .9:
        return 1-glatt((s-8.9)/.6)
    if d > -45.5:
        vrij = 1-glatt((s-14.25)/.35)
        if d > -11.4:
            vrij = max(vrij,1-glatt((s-17.7)/.4))
        return max(vrij,1-glatt((hypot((s-17.1)/2.6,(d+23.)/4.6)-.86)/.2),1-glatt((hypot((s-17.4)/2.4,(d+37.)/4.4)-.86)/.2))
    return max(1-glatt((s-2.8)/.7),1-glatt((hypot(x/11.2,(d+47.5)/9.6)-.9)/.16))


def paar(*waarden):
    return [q+e for v in waarden for q in (v,-v) for e in (-.012,.012)]


xs = np.unique(np.round(np.concatenate([np.arange(-31,31.1,.62),paar(VOET,KRUIN,WAL,7.02)]),3))
ds = np.unique(np.round(np.concatenate([np.arange(-69,ZUID+.6,.62),[v+e for v in (TALUD,TALUD-.8,HART,0.,3.4) for e in (-.012,.012)],[MUUR-.08,MUUR+.08,ZUID+.3]]),3))
ds = ds[ds <= ZUID+.3]
vs, grind, bos = [], [], []
for x in xs.tolist():
    for d in ds.tolist():
        z, s = bodem(x,d), abs(x)
        vs.append(xyz(x,d,z))
        talud = (VOET < s < KRUIN and TALUD-.8 < d < MUUR) or (s < KRUIN and TALUD-.8 < d < TALUD)
        grind.append(1. if (s < WAL and HART < d < 0. and not talud) or (s < 7.02 and d > 3.4) else 0.)
        bos.append(1-open_(x,d))
n = len(ds)
ob = mesh('Castle hill',vs,[(i*n+j,i*n+j+n,i*n+j+n+1,i*n+j+1) for i in range(len(xs)-1) for j in range(n-1)],'Parkgrond',True)
for naam,data in (('Grind',grind),('Bos',bos)):
    ob.data.attributes.new(naam,'FLOAT','POINT').data.foreach_set('value',data)

tuin, bed, steen, water_ = Frame('Open forum'), Frame('Tuin • buxus en bloemen'), Frame('Tuin • steenwerk'), Frame('Tuin • fonteinen')
beeld, kegels = Frame('Tuin • beelden'), Frame('Tuin • taxus en oranjebomen')
rng = Random(1686)

# --- The lower garden ----------------------------------------------------------------------------------------------------------
group('20  •  Benedentuin')
Z = DIEP
PAD, BINNEN, BUITEN, RIJ = 1.15, (1.15,4.75), (5.3,7.5), 9.     # half the main walk, the parterres across and along
KRUIS = 1.3                       # half the cross walk
AARDE = 6.4                       # the globes stand here, left and right of Venus


def hap(ring_x, y0, y1, mx, r, s, v):
    """A parterre between two x values and two distances from the cross axis, with a round bite towards (mx, 0)."""
    a, b = ring_x
    if a <= mx <= b:
        h = sqrt(r*r-y0*y0)
        rand = [(a,y0),*[(mx-h*cos(pi*i/10),sqrt(max(y0*y0,r*r-(h*cos(pi*i/10))**2))) for i in range(11)],(b,y0),(b,y1),(a,y1)]
    else:
        a0, a1 = degrees(atan2(y0,sqrt(r*r-y0*y0))), degrees(atan2(sqrt(r*r-a*a),a))
        rand = [(b,y0),(b,y1),(a,y1),*cirkel(0,0,r,a1,a0,9)]
    return linksom([(s*x,VENUS+v*y) for x,y in rand])


def krul(mx, my, r0, r1, a0, a1, n):
    """A volute that winds inwards."""
    return [(mx+(r0+(r1-r0)*i/n)*cos(radians(a0+(a1-a0)*i/n)),my+(r0+(r1-r0)*i/n)*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


# The scrolls of a quarter of the field, drawn as they look from the air and stretched along the garden: (line, widths, height).
REK = 3.0
KRULLEN = ((krul(.665,.60,.52,.09,172,640,42),.135,.06,.13),(krul(.27,1.10,.19,.045,-32,330,20),.085,.045,.122),
           (krul(1.09,.13,.165,.045,120,470,20),.08,.045,.118),([(.0,.33),(.06,.42),(.12,.52),(.145,.60)],.05,.11,.114),
           ([(1.17,.70),(1.21,.84),(1.17,.98),(1.08,1.07)],.10,.03,.11),([(.30,.20),(.42,.10),(.56,.07),(.70,.10)],.03,.09,.106))


def rand_bed(ring, z, bloem, breed=.27):
    """The frame of a parterre: box, a bed of flowers, box again."""
    zug(bed,ring,[(-.01,z-.02),(-.015,z+.12),(-.085,z+.12),(-.09,z-.02)],'Buxus',ring=True)
    zug(bed,ring,[(-.085,z),(-.095,z+.085),(-.08-breed,z+.085),(-.09-breed,z)],bloem,ring=True)
    zug(bed,ring,[(-.075-breed,z-.02),(-.08-breed,z+.115),(-.145-breed,z+.115),(-.15-breed,z-.02)],'Buxus',ring=True)


def kegelrij(punten, z, h=.46, r=.105):
    for x,d in punten:
        kegel(kegels,x,d,z+.06,h,r)


for s in (-1,1):
    for v in (-1,1):
        # Broderie: turf round a field of pale gravel, red rounds under the scrolls.
        ring = hap(BINNEN,KRUIS,KRUIS+RIJ,0.,2.3,s,v)
        vlak(tuin,ring,Z+.03,'Gazon',.06)
        rand_bed(ring,Z+.03,'Border bont')
        veld = inzet(ring,.56)
        vlak(tuin,veld,Z+.036,'Grind wit',0)
        mx, my = s*(BINNEN[0]+BINNEN[1])/2, VENUS+v*(KRUIS+RIJ/2)
        for a in (-1,1):
            for b in (-1,1):
                ronde = ovaal(mx+a*.665,my+b*.60*REK,.40,.38*REK,28)
                vlak(tuin,linksom(ronde),Z+.041,'Grind rood',0)
                for lijn,w0,w1,h in KRULLEN:
                    ranke(bed,[(mx+a*x,my+b*y*REK) for x,y in lijn],w0,w1,h+(.0+.002*(a+1)+.001*(b+1)),Z+.036)
                dreh(bed,mx+a*.655,my+b*.60*REK,[(Z+.03,.10),(Z+.19,.09),(Z+.22,.05)],'Buxus',8)
        # The middle of the field: a statue on its pedestal in an oval of flowers.
        zug(bed,ovaal(mx,my,.24,.5,22),[(.0,Z+.03),(-.02,Z+.12),(-.13,Z+.12),(-.14,Z+.03)],'Border oranje',ring=True)
        steen.box(mx,my,Z+.2,.2,.2,.34,'Zandsteen')
        steen.box(mx,my,Z+.385,.25,.25,.04,'Zandsteen')
        figuur(beeld,mx,my,Z+.4,.56,'Marmer',rng,n=7)
        for q in (-1,1):
            kegelrij([(s*(BINNEN[0]+.225 if q < 0 else BINNEN[1]-.225),VENUS+v*(KRUIS+t)) for t in ((1.95,3.35,4.75,6.15,7.55,8.76) if q < 0 else (.24,1.65,3.07,4.49,5.91,7.33,8.76))],Z+.03)
        kegelrij([(s*x,VENUS+v*(KRUIS+RIJ-.24)) for x in (2.42,3.48)]+[(s*x,VENUS+v*(KRUIS+.24)) for x in (2.6,3.56)],Z+.03)
        # Gazon coupé: ribbons of gravel cut into the turf.
        ring = hap(BUITEN,KRUIS,KRUIS+RIJ,AARDE,1.62,s,v)
        vlak(tuin,ring,Z+.03,'Gazon',.06)
        rand_bed(ring,Z+.03,'Border blauw',.2)
        mx, my = s*AARDE, VENUS+v*(KRUIS+RIJ/2+.1)
        for k,(a,b,oy) in enumerate(((.52,1.5,0.),(.36,.92,2.55),(.36,.92,-2.55))):
            zug(tuin,ovaal(mx,my+oy,a,b,28),[(.06,Z+.03),(.055,Z+.037+.004*k),(-.055,Z+.037+.004*k),(-.06,Z+.03)],'Grind wit',ring=True)
            zug(bed,ovaal(mx,my+oy,a*.62,b*.62,20),[(.0,Z+.03),(-.01,Z+.105),(-.1,Z+.105),(-.11,Z+.03)],'Border oranje' if not k else 'Border bont',ring=True)
            if k:
                kegel(kegels,mx,my+oy,Z+.03,.62,.15,8)
        vaas(steen,mx,my,Z+.03,.66,'Marmer',9)
        for q in (-1,1):
            kegelrij([(s*(BUITEN[0]+.19 if q < 0 else BUITEN[1]-.19),VENUS+v*(KRUIS+t)) for t in (.2,1.64,3.07,4.5,5.93,7.36,8.8)],Z+.03,.42,.095)
        kegelrij([(s*AARDE,VENUS+v*(KRUIS+RIJ-.2))],Z+.03,.42,.095)


def goot(naam, a, b, z, w=.26):
    """A narrow water channel between two kerbs."""
    lang = hypot(b[0]-a[0],b[1]-a[1])
    f = steen.child((a[0]+b[0])/2,(a[1]+b[1])/2,z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    for q in (-1,1):
        f.box(0,q*(w/2+.028),.012,lang+.11,.056,.07,'Watersteen')
        f.box(q*(lang/2+.028),0,.012,.056,w,.07,'Watersteen')
    n, m = max(2,round(lang/.3)), 2
    vs = [tuple(f.p((i/n-.5)*lang,(j/m-.5)*w,.026)) for i in range(n+1) for j in range(m+1)]
    mesh(naam,vs,[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)],'Fjord',True)


for s in (-1,1):
    goot('Waterloop • hoofdas',(s*.76,MUUR-1.75),(s*.76,VENUS+2.15),Z)
    goot('Waterloop • hoofdas',(s*.76,VENUS-2.15),(s*.76,TALUD+1.1),Z)
    for v in (-1,1):
        goot('Waterloop • dwarsas',(s*2.35,VENUS+v*.8),(s*4.9,VENUS+v*.8),Z)


def bol(naam, x, d, z, r, mat, n=20, m=11):
    vs = [xyz(x+r*sin(pi*i/m)*cos(2*pi*j/n),d+r*sin(pi*i/m)*sin(2*pi*j/n),z-r*cos(pi*i/m)) for i in range(m+1) for j in range(n)]
    return mesh(naam,vs,[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(m) for j in range(n)],mat,True)


def bekken(naam, x, d, z, r, n, hoog=.17, breed=.17, turn=None):
    """A stone basin with n sides."""
    ring = ovaal(x,d,r,r,n,pi/n if turn is None else turn)
    if n < 12:
        ring = [(a[0]+(b[0]-a[0])*i/5,a[1]+(b[1]-a[1])*i/5) for a,b in zip(ring,ring[1:]+ring[:1]) for i in range(5)]
    zug(steen,ring,[(breed,z-.04),(breed,z+hoog-.03),(breed-.03,z+hoog),(.03,z+hoog),(0.,z+hoog-.03),(0.,z-.04)],'Watersteen',ring=True)
    spiegel(naam,steen,inzet(ring,-.015),z+hoog-.075,(x,d))
    return z+hoog-.075


# Venus with her gilded tritons, where the two walks cross.
peil = bekken('Venusfontein • bekken',0.,VENUS,Z,1.36,8)
dreh(steen,0,VENUS,[(peil-.05,.42),(peil+.1,.4),(peil+.16,.2),(peil+.42,.16),(peil+.5,.3),(peil+.58,.33)],'Marmer',12)
figuur(beeld,0,VENUS,peil+.58,.86,'Marmer',rng,n=9)
for k in range(4):
    a = radians(45+90*k)
    x, d = .56*cos(a), VENUS+.56*sin(a)
    dreh(steen,x,d,[(peil-.05,.15),(peil+.08,.12)],'Watersteen',7)
    figuur(beeld,x,d,peil+.08,.42,'Goud',rng,n=6)
    straal(water_,(x*1.16,VENUS+(d-VENUS)*1.16,peil+.4),(1.12*cos(a),VENUS+1.12*sin(a),peil),.2)
for k in range(8):
    a = radians(22.5+45*k)
    straal(water_,(1.22*cos(a),VENUS+1.22*sin(a),peil+.06),(.66*cos(a+.05),VENUS+.66*sin(a+.05),peil),.34,.012)

# The globe of the earth and the globe of the heavens, water springs from both.
_m = surface('Aardbol','3f78a8',.4)
_g = bd._Graph(_m)
_land = _g.node('MapRange',_g.noise(4.6,3.),.5,.54,0.,1.).outputs[0]
_g.set(_g.bs.inputs['Base Color'],_g.blend(_land,color('3f78a8'),_g.blend(_g.noise(9.,2.),color('d9b45c'),color('6f9a4a'))))
_m = surface('Hemelbol','27427e',.35,.2)
_g = bd._Graph(_m)
_cel = _g.node('TexVoronoi',_g.node('NewGeometry').outputs['Position'],None,11.)
_g.set(_g.bs.inputs['Base Color'],_g.blend(_g.node('MapRange',_cel.outputs['Distance'],.14,.24,1.,0.).outputs[0],color('27427e'),color('f4c552')))
for s,naam in ((-1,'Hemelbol'),(1,'Aardbol')):
    x = s*AARDE
    peil = bekken(f'Globefontein • {naam}',x,VENUS,Z,.8,12,.15,.13)
    dreh(steen,x,VENUS,[(peil-.05,.3),(peil+.06,.28),(peil+.12,.13),(peil+.32,.1),(peil+.4,.2)],'Marmer',10)
    bol(naam,x,VENUS,peil+.74,.37,naam)
    dreh(steen,x,VENUS,[(peil+.715,.385),(peil+.735,.4),(peil+.755,.385)],'Goud',20)
    dreh(steen,x,VENUS,[(peil+1.09,.04),(peil+1.14,.055),(peil+1.24,.008)],'Goud',7)
    for k in range(9):
        a = 2*pi*k/9+.2
        straal(water_,(x+.3*cos(a),VENUS+.3*sin(a),peil+.98),(x+.68*cos(a),VENUS+.68*sin(a),peil),.16,.011)

# A cascade in the slope at either end of the cross axis: shell steps between two scrolls, a white figure in the niche.
for s in (-1,1):
    f = steen.child(s*VOET,VENUS,Z,-90*s)                # x of this frame runs along the slope, y up the slope
    peil = .1
    zug(f,[(-1.05,.02),(-1.05,-.3),(-.85,-.5),(.85,-.5),(1.05,-.3),(1.05,.02)],[(0,-.04),(0,.13),(-.03,.15),(-.11,.15),(-.13,.13),(-.13,-.04)],'Watersteen')
    vs = [tuple(f.p(-.93+1.86*i/6,-.38+.42*j/3,peil)) for i in range(7) for j in range(4)]
    mesh('Cascade • bekken',vs,[(i*4+j,(i+1)*4+j,(i+1)*4+j+1,i*4+j+1) for i in range(6) for j in range(3)],'Fjord',True)
    for k in range(4):
        y, top = .02+.21*k, .24+.15*k
        f.box(0,y+.13,top/2-.02,1.5-.1*k,.26,top+.04,'Watersteen')
        f.box(0,y+.1,top+.005,1.36-.1*k,.2,.014,'Schuim')
        f.box(0,y-.006,top-.07,1.3-.1*k,.014,.13,'Schuim')
    f.box(0,1.02,.52,1.9,.22,1.02,'Zandsteen')
    f.box(0,1.02,1.06,2.02,.3,.06,'Lijstwerk')
    f.box(0,.9,.9,.5,.03,.26,'Watersteen')
    figuur(f,0,.84,.7,.44,'Marmer',rng)
    for q in (-1,1):
        f.box(q*.9,.44,.36,.16,1.,.74,'Zandsteen')
        f.box(q*.9,.44,.75,.22,1.06,.05,'Lijstwerk')
        vaas(f,q*.9,0.0,.775,.36,'Marmer')
        vaas(f,q*.8,1.02,1.09,.34,'Marmer')


def trap(f, w, treden, hoog, tritt, mat='Zandsteen'):
    """Stairs that come down from the origin towards the viewer, w wide, between two cheeks with vases."""
    h = hoog/treden
    lijn = [(.3,.004)]+[(-j*tritt,-(j+q)*h if j+q else .004) for j in range(treden) for q in (0,1)]
    f.shape([(x,y,z) for y,z in lijn for x in (-w/2,w/2)],[(i*2+2,i*2+3,i*2+1,i*2) for i in range(len(lijn)-1)],mat)
    lang = treden*tritt
    for s in (-1,1):
        a, b = sorted((s*w/2,s*(w/2+.17)))
        wang = [(.1,-hoog-.05),(-lang-.02,-hoog-.05),(-lang-.02,-hoog+.14),(-lang+.12,-hoog+.14),(0.,.1),(.1,.1)]
        m = len(wang)
        f.shape([(x,y,z) for x in (a,b) for y,z in wang],[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(m+i,m+(i+1)%m,(i+1)%m,i) for i in range(m)],mat)
        f.box((a+b)/2,-lang-.13,-hoog+.13,.26,.26,.36,mat)
        vaas(f,(a+b)/2,-lang-.13,-hoog+.31,.42,'Marmer')


# --- Between the palace and the garden ----------------------------------------------------------------------------------------------
group('22  •  Terras')
trap(steen.child(0,MUUR-.1,0),2.7,7,-DIEP,.16)
for s in (-1,1):
    a, b = 1.52, KRUIN+.06
    steen.box(s*(a+b)/2,MUUR,(DIEP-.06)/2,b-a,.2,-DIEP+.04,'Baksteen')
    steen.box(s*(a+b)/2,MUUR-.012,DIEP+.05,b-a-.01,.22,.12,'Zandsteen')
    steen.box(s*(a+b)/2,MUUR,.02,b-a+.02,.3,.07,'Lijstwerk')
    for k in range(6):
        x = s*(a+.13+(b-a-.26)*k/5)
        steen.box(x,MUUR-.015,(DIEP-.03)/2,.26,.24,-DIEP,'Baksteen')
        steen.box(x,MUUR,.08,.32,.34,.07,'Lijstwerk')
        vaas(steen,x,MUUR,.115,.44,'Marmer',9)
    # Roses and lavender at the foot of the wall, orange trees above it.
    for k in range(5):
        p, q = a+.3+(b-a-.26)*k/5, a-.04+(b-a-.26)*(k+1)/5
        zug(bed,[(s*x,MUUR-.13) for x in ((p,q) if s > 0 else (q,p))],[(.26,Z-.02),(.24,Z+.1),(.1,Z+.17),(.0,Z+.17)],'Border bont')
        oranjeboom(kegels,s*(p+q)/2,MUUR+.5,0.,.74,rng)
        if k%2:
            oranjeboom(kegels,s*((p+q)/2+.45),MUUR+1.0,0.,.6,rng)
    # Lawn with an edge of flowers in front of the pavilions.
    ring = linksom([(s*1.6,-.42),(s*8.1,-.42),(s*8.1,-1.32),(s*1.6,-1.32)])
    vlak(tuin,ring,.04,'Gazon',.06)
    zug(bed,ring,[(-.03,.035),(-.04,.12),(-.2,.12),(-.21,.035)],'Border oranje',ring=True)
    for x in (2.1,3.4,4.7,6.,7.3):
        kegel(kegels,s*(x+.2),-.87,.04,.56,.13)

# The raised walks on both sides: yews and white vases by turns above the slope, a hedge on the outer edge.
for s in (-1,1):
    for k in range(15):
        d = -4.1-1.52*k
        if abs(d-VENUS) < 1.3:
            continue
        if k%2:
            steen.box(s*(KRUIN+.3),d,.1,.26,.26,.2,'Zandsteen')
            vaas(steen,s*(KRUIN+.3),d,.2,.42,'Marmer',8)
        else:
            kegel(kegels,s*(KRUIN+.3),d,0.,.72,.16)
    for a,b in ((-.6,VENUS+.9),(VENUS-.9,HART+.2)):
        haag(bed,[(s*(WAL+.16),q) for q in ((a,b) if s < 0 else (b,a))],.24,.36)
    for q in (-2.1,2.1):
        trap(steen.child(s*(KRUIN-.2),VENUS+q,0,-90*s),1.1,5,-DIEP,.16)
trap(steen.child(0,TALUD-.6,0,180),2.4,5,-DIEP,.16)

# --- The upper garden ------------------------------------------------------------------------------------------------------------------
group('24  •  Boventuin')
rand = [(WAL,-26.66),(-WAL,-26.66)]+[(-WAL*cos(radians(a)),HART-WAL*sin(radians(a))) for a in [180*i/56 for i in range(57)]]
mesh('Gravel',[xyz(x,d,.018) for x,d in rand],[tuple(range(len(rand)))],'Grind')
for a0,a1 in ((180.,264.6),(275.4,360.)):
    zug(steen,cirkel(0,HART,WAL,a0,a1,28),[(.05,-.05),(.05,.045),(-.03,.045),(-.03,.0)],'Watersteen')
KRING = 4.35                      # radius of the walk round the King's Fountain
G = .05


def boven(s, noord):
    """A lawn of the upper garden beside the round walk, towards the palace or towards the colonnades."""
    a, b, y0 = 1., 8.1, 1.05
    if not noord:
        y1 = -28.9-KONING
        i0, i1 = degrees(atan2(y0,sqrt(KRING**2-y0**2))), degrees(atan2(sqrt(KRING**2-a*a),a))
        rand = [(b,y0),(b,y1),(a,y1),*cirkel(0,0,KRING,i1,i0,14)]
        return linksom([(s*x,KONING+y) for x,y in rand])
    # Towards the viewer the outer edge follows the colonnade.
    r, y0 = 6.75, HART-KONING-.05
    i0, i1 = degrees(atan2(-y0,sqrt(KRING**2-y0**2))), degrees(atan2(sqrt(KRING**2-a*a),a))
    o1 = degrees(atan2(sqrt(r*r-a*a),a))
    buiten = [(x,-y+HART-KONING) for x,y in cirkel(0,0,r,.5,o1,16)]
    rand = buiten+[(x,-y) for x,y in cirkel(0,0,KRING,i1,i0,14)]
    return linksom([(s*x,KONING+y) for x,y in rand])


for s in (-1,1):
    ring = boven(s,False)
    vlak(tuin,ring,G,'Gazon',.06)
    rand_bed(ring,G,'Border oranje')
    # A small basin with a jet in the middle of the lawn, scrolls of box towards the corners.
    x, d = s*5.75, KONING+4.7
    vlak(tuin,ovaal(x,d,1.3,1.75,32),G+.006,'Grind wit',0)
    peil = bekken('Boventuin • klein bekken',x,d,G,.68,16,.13,.12)
    dreh(steen,x,d,[(peil-.05,.12),(peil+.12,.06)],'Watersteen',7)
    water_.tube((x,d,peil+.1),(x,d,peil+1.2),.03,'Schuim',.012,n=6)
    for k in range(7):
        a = 2*pi*k/7
        straal(water_,(x,d,peil+.9),(x+.45*cos(a),d+.45*sin(a),peil),.14,.01)
    for a in (-1,1):
        for b in (-1,1):
            ranke(bed,[(x+a*q,d+b*t*2.2) for q,t in krul(1.42,.38,.26,.06,-150,250,20)],.09,.05,.12+.002*a,G)
    ring = boven(s,True)
    vlak(tuin,ring,G,'Gazon',.06)
    rand_bed(ring,G,'Border blauw')
    for noord in (False,True):
        r = inzet(boven(s,noord),.235)
        lang = [0.]
        for p,q in zip(r,r[1:]+r[:1]):
            lang.append(lang[-1]+hypot(q[0]-p[0],q[1]-p[1]))
        m = round(lang[-1]/1.5)
        for k in range(m):
            t = (k+.5)/m*lang[-1]
            i = max(j for j in range(len(r)) if lang[j] <= t)
            p, q, w = r[i], r[(i+1)%len(r)], (t-lang[i])/max(1e-6,lang[i+1]-lang[i])
            kegel(kegels,p[0]+(q[0]-p[0])*w,p[1]+(q[1]-p[1])*w,G+.06,.46,.105)

# The King's Fountain: a wide octagon with one high jet between eight small ones.
STRAAL = 3.5
peil = bekken('Koningsfontein • bekken',0.,KONING,0.,3.25,8,.2,.24)
fontein('Koningsfontein • steam',0.,KONING,peil,STRAAL)
dreh(steen,0,KONING,[(peil-.05,.5),(peil+.05,.46),(peil+.13,.2),(peil+.2,.12)],'Watersteen',10)
for k in range(8):
    a = radians(22.5+45*k)
    x, d = 1.85*cos(a), KONING+1.85*sin(a)
    dreh(steen,x,d,[(peil-.05,.13),(peil+.07,.1)],'Watersteen',7)
    # Gilded swans blow the small jets.
    beeld.lump(x,d,peil+.13,.13,.13,.08,'Goud',n=7)
    beeld.tube((x+.08*cos(a),d+.08*sin(a),peil+.16),(x+.13*cos(a),d+.13*sin(a),peil+.36),.03,'Goud',.022,n=5)
    beeld.lump(x+.15*cos(a),d+.15*sin(a),peil+.37,.045,.045,.035,'Goud',n=5)
    straal(water_,(x+.17*cos(a),d+.17*sin(a),peil+.38),(3.0*cos(a),KONING+3.0*sin(a),peil),.28,.014)
    water_.tube((1.05*cos(a+.39),KONING+1.05*sin(a+.39),peil-.02),(1.05*cos(a+.39),KONING+1.05*sin(a+.39),peil+.95),.03,'Schuim',.012,n=6)

# --- The colonnades ---------------------------------------------------------------------------------------------------------------------
group('26  •  Zuilengalerijen')
zuilen = Frame('Zuilengalerij')
PHI0, PHI1, VAKKEN = 17., 69., 12


def galerij(phi, r, s=1):
    """A place in the colonnade: phi degrees from the axis, r metres from its centre."""
    return s*r*sin(radians(phi)), HART-r*cos(radians(phi))


for s in (-1,1):
    n = 24
    boog = [galerij(PHI0-3.4+(PHI1-PHI0+6.8)*i/n,BOOG,s) for i in range(n+1)]
    boog = boog if s > 0 else boog[::-1]
    # Two steps, the floor, the beam on the columns, the roof terrace with its parapet.
    zug(zuilen,boog,[(.86,-.04),(.86,.085),(.74,.085),(.74,.16),(-.74,.16),(-.74,.085),(-.86,.085),(-.86,-.04)],'Zandsteen')
    zug(zuilen,boog,[(.53,1.10),(.53,1.22),(.56,1.225),(.56,1.31),(.66,1.35),(.66,1.40),(-.66,1.40),(-.66,1.35),(-.56,1.31),(-.56,1.225),(-.53,1.22),(-.53,1.10),(-.31,1.10),(-.31,1.2),(.31,1.2),(.31,1.10),(.53,1.10)],'Lijstwerk',kappen=False)
    zug(zuilen,boog,[(.5,1.404),(-.5,1.404)],'Grind wit',kappen=False)
    for o in (-.56,.56):
        lijn = [galerij(PHI0-3.+(PHI1-PHI0+6.)*i/n,BOOG+o,s) for i in range(n+1)]
        lijn = lijn if s > 0 else lijn[::-1]
        zug(zuilen,lijn,[(.045,1.62),(.045,1.665),(-.045,1.665),(-.045,1.62),(.045,1.62)],'Lijstwerk',kappen=False)
        zug(zuilen,lijn,[(.04,1.40),(.04,1.43),(-.04,1.43),(-.04,1.40)],'Lijstwerk')
        for k in range(VAKKEN):
            for j in range(4):
                phi = PHI0+(PHI1-PHI0)*(k+(j+1)/5)/VAKKEN
                x, d = galerij(phi,BOOG+o,s)
                zuilen.child(x,d,0,s*(phi)).box(0,0,1.525,.045,.045,.2,'Lijstwerk')
    for k in range(VAKKEN+1):
        phi = PHI0+(PHI1-PHI0)*k/VAKKEN
        for o in (-.42,.42):
            x, d = galerij(phi,BOOG+o,s)
            f = zuilen.child(x,d,0,s*phi)
            f.box(0,0,.18,.17,.17,.04,'Lijstwerk')
            dreh(f,0,0,[(.2,.078),(.225,.078),(.24,.06),(.5,.059),(1.0,.049),(1.02,.056),(1.035,.056)],'Lijstwerk',9)
            f.box(0,0,1.067,.19,.13,.05,'Lijstwerk')
        for o in (-.56,.56):
            x, d = galerij(phi,BOOG+o,s)
            f = zuilen.child(x,d,0,s*phi)
            f.box(0,0,1.54,.13,.115,.275,'Lijstwerk')
            if k%3 == 0:
                vaas(f,0,0,1.675,.32,'Marmer')
    # A pier with a niche closes each end.
    for phi in (PHI0-2.6,PHI1+2.6):
        x, d = galerij(phi,BOOG,s)
        f = zuilen.child(x,d,0,s*phi)
        f.box(0,0,.63,.3,1.02,.94,'Zandsteen')
        f.box(0,-.512,.62,.16,.012,.5,'Watersteen')
        f.box(0,0,1.54,.3,1.16,.27,'Lijstwerk')

# The walk that leaves between the colonnades into the park, with two sphinxes on the piers of an open gate.
hekken = Frame('Hekwerk')


def spijlen(f, x0, x1, z, h, n, mat='Hekblauw', punt='Goud'):
    """A run of railings with gilded points between two places on the x axis."""
    for q in (.12,.86):
        f.box((x0+x1)/2,0,z+q*h,abs(x1-x0),.022,.026,mat)
    for i in range(n):
        x = x0+(x1-x0)*(i+.5)/n
        f.tube((x,0,z),(x,0,z+h),.0095,mat,n=4)
        f.tube((x,0,z+h-.012),(x,0,z+h+.075),.017,punt,.003,n=4)


for s in (-1,1):
    x, d = s*1.42, HART-BOOG-.5
    steen.box(x,d,.36,.36,.36,.76,'Zandsteen')
    steen.box(x,d,.755,.44,.44,.07,'Lijstwerk')
    f = beeld.child(x,d,.79,-s*8)
    f.box(0,.0,.03,.3,.52,.06,'Marmer')
    f.lump(0,.06,.15,.1,.23,.1,'Marmer',n=8)
    f.lump(0,-.13,.22,.08,.08,.13,'Marmer',n=8)
    f.lump(0,-.16,.38,.06,.065,.075,'Marmer',n=7)
    for q in (-1,1):
        f.tube((q*.06,-.1,.1),(q*.06,-.25,.085),.028,'Marmer',n=5)
    spijlen(hekken.child(0,d,0),s*1.6,s*2.2,.05,.62,7)


def kromme(points, step=.5):
    """A smooth way through (x, d) points."""
    p = [points[0],*points,points[-1]]
    out = []
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        n = max(2,int(hypot(c[0]-b[0],c[1]-b[1])/step))
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    return out+[points[-1]]


wegen = []


def pad(points, breed, lift=.045):
    """A gravel path over the ground. The woods keep clear of it."""
    lijn = kromme(points)
    vs, n = [], 4
    for i,(x,d) in enumerate(lijn):
        a, b = lijn[max(0,i-1)], lijn[min(len(lijn)-1,i+1)]
        lang = hypot(b[0]-a[0],b[1]-a[1]) or 1.
        p, q = (b[1]-a[1])/lang, -(b[0]-a[0])/lang
        for j in range(n+1):
            s = (j/n-.5)*breed
            vs.append(xyz(x+p*s,d+q*s,bodem(x+p*s,d+q*s)+lift*(1. if 0 < j < n else -.6)))
    wegen.append((lijn,breed/2))
    return mesh('Gravel',vs,[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(len(lijn)-1) for j in range(n)],'Grind',True)


def naast_pad(x, d):
    """Distance to the edge of the nearest path."""
    return min((min(hypot(x-a,d-b) for a,b in lijn)-half for lijn,half in wegen),default=99.)


pad([(0.,HART-WAL+.3),(0.,-52.),(0.,-58.),(0.,-69.)],1.9)
for s in (-1,1):
    pad([(s*13.65,.4),(s*13.65,-12.),(s*13.65,-30.),(s*13.65,-39.),(s*12.2,-46.2),(s*8.2,-50.4),(s*3.4,-52.1),(s*.7,-52.3)],1.)
    pad([(s*14.,-23.),(s*17.,-23.),(s*22.,-23.6),(s*31.,-25.)],.9)
    pad([(s*14.,-37.),(s*17.5,-37.),(s*23.,-38.2),(s*31.,-40.)],.9)
    pad([(s*10.5,VENUS),(s*12.,VENUS),(s*13.4,VENUS)],1.,.03)


# --- The palace -----------------------------------------------------------------------------------------------------------------------------
group('30  •  Paleis Het Loo')
paleis = Frame('Paleis Het Loo')
sier = Frame('Paleis Het Loo • lijstwerk')
rng = Random(1684)


def venster(f, m, z, w, h, soort, diep=.05):
    """A sash window. The bars stand at thirds and fifths of the pane, never at its middle or quarters."""
    l, r, t = m-w/2, m+w/2, z+h
    f.face([(l,0,z),(l,diep,z),(l,diep,t),(l,0,t)],'Baksteen donker')
    f.face([(r,0,z),(r,0,t),(r,diep,t),(r,diep,z)],'Baksteen donker')
    f.face([(l,0,t),(l,diep,t),(r,diep,t),(r,0,t)],'Baksteen donker')
    f.face([(l,0,z),(r,0,z),(r,diep,z),(l,diep,z)],'Zandsteen')
    f.face([(l,diep,z),(r,diep,z),(r,diep,t),(l,diep,t)],'Glas verlicht' if rng.random() < .52 else 'Glas')
    y, k = diep-.014, .026
    for a,b,c,e in ((l,l+k,z,t),(r-k,r,z,t),(l+k,r-k,z,z+k),(l+k,r-k,t-k,t)):
        f.face([(a,y,c),(b,y,c),(b,y,e),(a,y,e)],'Kozijn')
    y -= .005
    if soort != 'kelder':
        for q in (1/3,2/3):
            f.face([(l+q*w-.007,y,z+k),(l+q*w+.007,y,z+k),(l+q*w+.007,y,t-k),(l+q*w-.007,y,t-k)],'Kozijn')
    for q,b in dict(hoog=((.19,.007),(.36,.007),(.53,.014),(.695,.007),(.86,.007)),laag=((.29,.007),(.54,.013),(.79,.007)),kelder=((.46,.008),))[soort]:
        f.face([(l+k,y-.003,z+q*h-b),(r-k,y-.003,z+q*h-b),(r-k,y-.003,z+q*h+b),(l+k,y-.003,z+q*h+b)],'Kozijn')
    f.box(m,-.012,z-.02,w+.07,.05,.032,'Zandsteen')
    if soort != 'kelder':
        o = .075
        f.face([(l-.01,-.006,t),(r+.01,-.006,t),(r+.045,-.006,t+o),(l-.045,-.006,t+o)],'Rollaag')
        f.face([(m-.022,-.012,t-.004),(m+.022,-.012,t-.004),(m+.034,-.012,t+o+.012),(m-.034,-.012,t+o+.012)],'Zandsteen')


def gevel(f, b, z0, z1, ramen=(), mat='Baksteen'):
    """A wall b wide around windows (x, sill, width, height, kind) that stand in columns."""
    rijen = {}
    for r in ramen:
        rijen.setdefault((r[0],r[2]),[]).append(r)
    x = -b/2
    for (m,w),rij in sorted(rijen.items()):
        l, r, z = m-w/2, m+w/2, z0
        f.face([(x,0,z0),(l,0,z0),(l,0,z1),(x,0,z1)],mat)
        for _,onder,_,h,soort in sorted(rij,key=lambda q: q[1]):
            f.face([(l,0,z),(r,0,z),(r,0,onder),(l,0,onder)],mat)
            venster(f,m,onder,w,h,soort)
            z = onder+h
        f.face([(l,0,z),(r,0,z),(r,0,z1),(l,0,z1)],mat)
        x = r
    f.face([(x,0,z0),(b/2,0,z0),(b/2,0,z1),(x,0,z1)],mat)


def schilddak(f, b, l, z, h, plat=None, mat='Leien', over=.1):
    """A hipped roof over b x l metres, on request with a flat platform. The front wall stands at y = 0."""
    a, c, y = b/2+over, l/2+over, l/2
    voet = [(-a,y-c,z),(a,y-c,z),(a,y+c,z),(-a,y+c,z)]
    if plat:
        p, q = plat[0]/2, plat[1]/2
        top = [(-p,y-q,z+h),(p,y-q,z+h),(p,y+q,z+h),(-p,y+q,z+h)]
        f.shape(voet+top,[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],mat)
        f.shape(top,[(0,1,2,3)],'Lood')
        for u,v in zip(voet,top):
            f.tube(u,v,.017,'Lood',n=5)
        for u,v in zip(top,top[1:]+top[:1]):
            f.tube(u,v,.02,'Lood',n=5)
        return
    if b >= l:
        r = max(.03,a-.8*c)
        top = [(-r,y,z+h),(r,y,z+h)]
        f.shape(voet+top,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],mat)
        graten = ((0,4),(3,4),(1,5),(2,5),(4,5))
    else:
        r = max(.03,c-.8*a)
        top = [(0,y-r,z+h),(0,y+r,z+h)]
        f.shape(voet+top,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],mat)
        graten = ((0,4),(1,4),(2,5),(3,5),(4,5))
    for i,j in graten:
        f.tube((voet+top)[i],(voet+top)[j],.015,'Lood',n=5)


def kroonlijst(ring, z, hoog, over=.12, f=None):
    """A white entablature that runs round a block, with a row of small brackets."""
    f = f or sier
    zug(f,ring,[(.012,z),(.03,z+.03),(.03,z+.3*hoog),(.02,z+.31*hoog),(.02,z+.62*hoog),(over-.03,z+.7*hoog),(over,z+.86*hoog),(over+.015,z+hoog),(-.2,z+hoog+.008)],'Lijstwerk',ring=True)


def klossen(f, x0, x1, z, over=.1, stap=.15):
    """The brackets under a cornice."""
    n = max(1,round((x1-x0)/stap))
    for i in range(n):
        f.box(x0+(x1-x0)*(i+.5)/n,-.02-over/2,z,.05,over,.045,'Lijstwerk')


def dakkapel(f, x, y, z, w=.3, h=.3):
    f.box(x,y+.17,z+h/2,w,.36,h,'Kozijn')
    f.face([(x-w/2+.045,y-.018,z+.05),(x+w/2-.045,y-.018,z+.05),(x+w/2-.045,y-.018,z+h-.05),(x-w/2+.045,y-.018,z+h-.05)],'Glas verlicht')
    f.box(x-w/6.4,y-.024,z+h/2,.012,.008,h-.1,'Kozijn')
    f.box(x+w/6.4,y-.024,z+h/2,.012,.008,h-.1,'Kozijn')
    a = w/2+.045
    f.shape([(x-a,y-.06,z+h),(x+a,y-.06,z+h),(x+a,y+.42,z+h),(x-a,y+.42,z+h),(x,y+.1,z+h+.13),(x,y+.42,z+h+.13)],[(0,1,4),(1,2,5,4),(3,0,4,5)],'Lood')


def schoorsteen(f, x, y, z0, z1, w=.3, l=.42):
    f.box(x,y,(z0+z1)/2,w,l,z1-z0,'Baksteen')
    f.box(x,y,z1-.1,w+.045,l+.045,.035,'Zandsteen')
    f.box(x,y,z1+.02,w+.08,l+.08,.045,'Zandsteen')
    for q in (-.11,.11):
        dreh(f,x,y+q,[(z1+.04,.055),(z1+.15,.045)],'Rollaag',7)


# The main block: seven bays, the middle three step forward under a pediment, the central one in pale stone.
HOOG, DAK = 2.62, 2.95
B, L, R, VOOR = 2.7, 4.2, 1.1, .1
KOLOM = ((.17,.2,'kelder'),(.56,.86,'hoog'),(1.72,.64,'laag'))


def kolommen(xs, w, rijen=KOLOM):
    return [(x,z,w,h,soort) for x in xs for z,h,soort in rijen]


for s in (-1,1):
    gevel(paleis.child(s*(B+R)/2,0),B-R,-.1,HOOG,kolommen((-.37,.37),.36))
    a, b = sorted((s*.33,s*R))
    gevel(paleis.child((a+b)/2,-VOOR),b-a,-.1,HOOG,kolommen((0.,),.36))
    paleis.child(s*R,-VOOR/2,0,s*90).face([(-VOOR/2,0,-.1),(VOOR/2,0,-.1),(VOOR/2,0,HOOG),(-VOOR/2,0,HOOG)],'Baksteen')
    gevel(paleis.child(s*B,L/2,0,s*90),L,-.1,HOOG,[(-s*1.45,1.72,.36,.64,'laag')])
paleis.child(0,L,0,180).face([(-B,0,-.1),(B,0,-.1),(B,0,HOOG),(-B,0,HOOG)],'Baksteen')
# The central bay: a glazed door above the steps, a tall window over it, festoons between them.
f = paleis.child(0,-VOOR-.035)
gevel(f,.66,-.1,HOOG,[(0.,.5,.4,.98,'hoog'),(0.,1.74,.4,.62,'laag')],'Zandsteen')
for s in (-1,1):
    paleis.child(s*.33,-VOOR-.017,0,s*90).face([(-.018,0,-.1),(.018,0,-.1),(.018,0,HOOG),(-.018,0,HOOG)],'Zandsteen')
    sier.box(s*.275,-VOOR-.052,1.32,.075,.035,1.9,'Lijstwerk')
    sier.box(s*.275,-VOOR-.06,2.32,.1,.05,.07,'Lijstwerk')
    sier.lump(s*.12,-VOOR-.05,1.6,.085,.02,.04,'Goud',n=6)
sier.lump(0,-VOOR-.055,1.625,.06,.03,.06,'Goud',n=7)
buitenring = [(-B,0),(-R,0),(-R,-VOOR),(R,-VOOR),(R,0),(B,0),(B,L),(-B,L)]
zug(sier,buitenring,[(.004,.40),(.035,.41),(.035,.46),(.004,.475)],'Zandsteen',ring=True)
zug(sier,buitenring,[(.004,-.05),(.03,-.05),(.03,.07),(.004,.085)],'Zandsteen',ring=True)
zug(sier,buitenring,[(.004,1.575),(.018,1.58),(.018,1.62),(.004,1.625)],'Zandsteen',ring=True)
kroonlijst(buitenring,HOOG,DAK-HOOG,.14)
klossen(sier,-B,-R,HOOG+.19); klossen(sier,R,B,HOOG+.19)
klossen(sier.child(0,-VOOR),-R,R,HOOG+.19)
for s in (-1,1):
    klossen(sier.child(s*B,L/2,0,s*90),-L/2,L/2,HOOG+.19)
PLAT = 3.86
schilddak(paleis,2*B,L,DAK,PLAT-DAK,(2.9,1.75),over=.13)
# Pediment with the royal arms, gilded, and trophies of the hunt.
u, z = R+.14, DAK+.012
top = z+.52
y0, y1 = -VOOR-.1, .72
paleis.shape([(-u,y0,z),(u,y0,z),(0,y0,top)],[(0,1,2)],'Zandsteen')
paleis.shape([(-u-.05,y0-.06,z+.0),(0,y0-.06,top+.055),(u+.05,y0-.06,z+.0),(-u-.05,y1,z+.0),(0,y1,top+.055),(u+.05,y1,z+.0)],[(0,1,4,3),(1,2,5,4)],'Leien')
for s in (-1,1):
    sier.beam((s*(u+.05),y0-.045,z+.012),(0,y0-.045,top+.018),.075,.12,'Lijstwerk')
sier.lump(0,y0-.02,z+.2,.11,.035,.13,'Goud',n=8)
sier.lump(0,y0-.03,z+.36,.075,.03,.045,'Goud',n=7)
for s in (-1,1):
    for k in range(4):
        sier.lump(s*(.2+.15*k),y0-.012,z+.15-.02*k,.075,.025,.1-.018*k,'Marmer',rng,n=6)
# Balustrade round the platform and four chimneys.
p, q = 1.45, .875
hoeken = [(-p,L/2-q),(p,L/2-q),(p,L/2+q),(-p,L/2+q)]
zug(sier,hoeken,[(.02,PLAT+.02),(.02,PLAT+.055),(-.05,PLAT+.055),(-.05,PLAT+.02)],'Lijstwerk',ring=True)
zug(sier,hoeken,[(.03,PLAT+.225),(.03,PLAT+.265),(-.06,PLAT+.265),(-.06,PLAT+.225),(.03,PLAT+.225)],'Lijstwerk',ring=True)
for (a,b),(c,e) in zip(hoeken,hoeken[1:]+hoeken[:1]):
    lang = hypot(c-a,e-b)
    m = round(lang/.115)
    for i in range(m):
        t = (i+.5)/m
        sier.box(a+(c-a)*t-.015*(a > 0)*(c > 0)+.015*(a < 0)*(c < 0),b+(e-b)*t+.015*(b < L/2)*(e < L/2)-.015*(b > L/2)*(e > L/2),PLAT+.14,.034,.034,.172,'Lijstwerk')
    sier.box(a-.015*(1 if a > 0 else -1),b+.015*(1 if b < L/2 else -1),PLAT+.15,.12,.12,.3,'Lijstwerk')
    sier.lump(a-.015*(1 if a > 0 else -1),b+.015*(1 if b < L/2 else -1),PLAT+.35,.05,.05,.055,'Goud',n=7)
for s in (-1,1):
    for y in (1.05,3.15):
        schoorsteen(paleis,s*1.95,y,3.0,4.42)
    dakkapel(paleis,s*1.62,.12,3.05,.3,.29)
    dakkapel(paleis,s*2.3,.12,3.05,.28,.27)

# The flag over the platform.
sier.tube((0,L/2,PLAT-.05),(0,L/2,PLAT+1.5),.026,'Lijstwerk',.014,n=7)
sier.lump(0,L/2,PLAT+1.52,.035,.035,.035,'Goud',n=6)
tricolour('Vlag',.02,L/2,PLAT+1.46,.92,('b32636','f6f2ea','25479b'),.16)

# The pavilions step down on both sides, the long low wings run back to the forecourt.
for s in (-1,1):
    f, g = paleis.child(s*(B+1.125),.35), sier.child(s*(B+1.125),.35)
    b, l, h = 2.25, 3.3, 2.06
    gevel(f,b,-.1,h,kolommen((-.68,0.,.68),.3,((.17,.18,'kelder'),(.56,.74,'hoog'),(1.5,.42,'laag'))))
    zij = f.child(s*b/2,l/2,0,s*90)
    gevel(zij,l,-.1,h,[(-s*1.25,1.5,.3,.42,'laag')])
    f.child(0,l,0,180).face([(-b/2,0,-.1),(b/2,0,-.1),(b/2,0,h),(-b/2,0,h)],'Baksteen')
    ring = [(-b/2,0),(b/2,0),(b/2,l),(-b/2,l)]
    zug(g,ring,[(.004,.40),(.032,.41),(.032,.455),(.004,.47)],'Zandsteen',ring=True)
    zug(g,ring,[(.004,-.05),(.028,-.05),(.028,.065),(.004,.08)],'Zandsteen',ring=True)
    kroonlijst(ring,h,.27,.12,g)
    klossen(g,-b/2,b/2,h+.155,.085)
    schilddak(f,b,l,h+.27,.74,over=.12)
    schoorsteen(f,0,l/2,h+.7,h+1.36,.36,.28)
    for x in (-.5,.5):
        dakkapel(f,x,.12,h+.33,.26,.24)
    f, g = paleis.child(s*(B+2.25+1.),.7), sier.child(s*(B+2.25+1.),.7)
    b, l, h = 2., 2.8, 1.68
    gevel(f,b,-.1,h,kolommen((-.6,0.,.6),.28,((.17,.17,'kelder'),(.56,.64,'hoog'))))
    gevel(f.child(s*b/2,l/2,0,s*90),l,-.1,h)
    f.child(0,l,0,180).face([(-b/2,0,-.1),(b/2,0,-.1),(b/2,0,h),(-b/2,0,h)],'Baksteen')
    ring = [(-b/2,0),(b/2,0),(b/2,l),(-b/2,l)]
    zug(g,ring,[(.004,.40),(.03,.41),(.03,.45),(.004,.465)],'Zandsteen',ring=True)
    zug(g,ring,[(.004,-.05),(.026,-.05),(.026,.06),(.004,.075)],'Zandsteen',ring=True)
    kroonlijst(ring,h,.23,.11,g)
    klossen(g,-b/2,b/2,h+.13,.075)
    schilddak(f,b,l,h+.23,.62,over=.11)
    schoorsteen(f,s*.35,l/2,h+.55,h+1.12,.28,.26)
    dakkapel(f,0,.1,h+.28,.24,.22)
    # The wing: its gable end towards the garden, windows and dormers along both sides.
    f, g = paleis.child(s*(B+4.25+.675),1.15), sier.child(s*(B+4.25+.675),1.15)
    b, l, h = 1.35, 12.2, 1.22
    gevel(f,b,-.1,h,kolommen((-.32,.32),.27,((.46,.54,'hoog'),)))
    for q in (-1,1):
        gevel(f.child(q*b/2,l/2,0,q*90),l,-.1,h,[((i-7)*.8,.46,.26,.5,'laag') for i in range(15) if q == s or q*(i-7)*.8 > -3.6])
    f.child(0,l,0,180).face([(-b/2,0,-.1),(b/2,0,-.1),(b/2,0,h),(-b/2,0,h)],'Baksteen')
    ring = [(-b/2,0),(b/2,0),(b/2,l),(-b/2,l)]
    zug(g,ring,[(.004,.3),(.026,.31),(.026,.35),(.004,.36)],'Zandsteen',ring=True)
    kroonlijst(ring,h,.19,.1,g)
    schilddak(f,b,l,h+.19,.56,over=.1)
    for y in (2.2,5.8,9.6):
        schoorsteen(f,0,y,h+.6,h+1.02,.22,.34)
    for y in (1.2,3.4,4.6,7.,8.2,10.8):
        for q in (-1,1):
            k = f.child(q*(b/2-.02),y,0,q*90)
            dakkapel(k,0,.0,h+.22,.22,.2)

# Steps from the garden door to the terrace, with a blue and gold railing.
f = steen.child(0,-VOOR-.035)
f.box(0,-.21,.235,1.24,.42,.47,'Zandsteen')
for i in range(5):
    f.box(0,-.42-.13*(i+.5),.47*(5-i)/12,1.02,.13,.47*(5-i)/6,'Zandsteen')
for s in (-1,1):
    f.box(s*.565,-.74,.12,.11,.66,.24,'Zandsteen')
    f.box(s*.565,-1.1,.17,.16,.16,.36,'Zandsteen')
    vaas(f,s*.565,-1.1,.35,.36,'Marmer')
    h = hekken.child(s*.59,-VOOR-.035-.21,0,s*90)
    spijlen(h,-.2,.2,.47,.24,5)

# --- The forecourt behind the palace, closed by the blue and gold railing ---------------------------------------------------------------------
group('32  •  Voorhof en hek')
for s in (-1,1):
    vlak(tuin,linksom([(s*1.3,5.4),(s*6.1,5.4),(s*6.1,12.6),(s*1.3,12.6)]),.04,'Hofglas',.05)
HEK = 14.3
f = hekken.child(0,HEK,0)
steen.box(0,HEK,.07,14.,.16,.16,'Zandsteen')
pijlers = (1.05,2.75,4.75,6.95)
for s in (-1,1):
    for x in pijlers:
        steen.box(s*x,HEK,.5,.26,.26,1.,'Zandsteen')
        steen.box(s*x,HEK,1.02,.34,.34,.07,'Lijstwerk')
        if x == 1.05:
            vaas(steen,s*x,HEK,1.05,.5,'Goud',9)
        else:
            beeld.lump(s*x,HEK,1.17,.12,.12,.12,'Goud',n=8)
    for a,b in zip(pijlers,pijlers[1:]):
        spijlen(f,s*(a+.14),s*(b-.14),.15,.78,round((b-a)/.13))
    # The gates swing open into the avenue.
    spijlen(hekken.child(s*.92,HEK+.03,0,90-s*62),0.,.8,.1,.84,6)

# --- The gardens beside the palace ----------------------------------------------------------------------------------------------------------------
group('34  •  Koningstuin en Koninginnetuin')
ZIJ = 14.                         # their middle
loof = Frame('Loofgangen')
surface('Loofgang','6f9f3e',.95,texture=('3f6a28',(7.,7.,7.),.05))
surface('Latwerk','5d9a7c',.6)
surface('Schaduw','22301c',.95)


def loofgang(f, a, b, w=.6, h=.8):
    """A tunnel of hornbeam trained over a lattice, with arched windows in both sides."""
    lang = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child((a[0]+b[0])/2,(a[1]+b[1])/2,.02,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    n = max(2,round(lang/.34))
    boog = [(-w/2,-.03),(-w/2,h-w/2)]+[(-w/2*cos(pi*i/6),h-w/2+w/2*sin(pi*i/6)) for i in range(1,6)]+[(w/2,h-w/2),(w/2,-.03)]
    m = len(boog)
    vs = []
    for i in range(n+1):
        k = 1.+.045*(i%2)
        vs += [((i/n-.5)*lang,y*k,z*(1.+.03*(i%2)) if z > 0 else z) for y,z in boog]
    g.shape(vs,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n) for j in range(m-1)],'Loofgang')
    for q in (-1,1):
        g.child(q*(lang/2+.012),0,0,q*90).shape([(y*.72,0,max(0.,z*.86)) for y,z in boog],[tuple(range(m))[::-1]],'Schaduw')
        g.child(q*(lang/2+.012),0,0,q*90).line([(y*.86,-.01,max(0.,z*.93)) for y,z in boog],.022,'Latwerk',n=4)
        for i in range(max(1,int(lang/.7))):
            x = (i+.5)/max(1,int(lang/.7))*lang-lang/2
            r = .13
            g.child(x,q*(w/2*1.045+.012),0,0 if q < 0 else 180).shape(
                [(-r,0,.18),(r,0,.18)]+[(r*cos(pi*j/6),0,.42+r*sin(pi*j/6)) for j in range(7)],[tuple(range(9))],'Schaduw')


def zijtuin(s):
    """Gravel with a low hedge round it."""
    a, b = ZIJ-3.05, ZIJ+3.05
    ring = linksom([(s*a,-.35),(s*b,-.35),(s*b,-10.3),(s*a,-10.3)])
    mesh('Gravel',[xyz(x,d,.02) for x,d in ring],[(0,1,2,3)],'Grind')
    zug(steen,ring,[(.05,-.05),(.05,.05),(-.03,.05),(-.03,0.)],'Watersteen',ring=True)


for s in (-1,1):
    zijtuin(s)
# Left (east) the green tunnels round a small fountain.
M, D = -ZIJ, -5.3
for x in (-2.35,0.,2.35):
    loofgang(loof,(M+x,D-4.3),(M+x,D+4.3) if x else (M+x,D-1.35))
loofgang(loof,(M,D+1.35),(M,D+4.3))
for y in (-4.25,4.25):
    loofgang(loof,(M-2.62,D+y),(M+2.62,D+y),.6,.83)
for q in (-1,1):
    loofgang(loof,(M+q*2.3,D),(M+q*1.15,D),.56,.77)
    for y in (-1,1):
        dreh(loof,M+q*2.35,D+y*4.25,[(.0,.4),(.6,.42),(.8,.38),(.98,.26),(1.08,.1)],'Loofgang',10)
        dreh(loof,M+q*2.35,D+y*4.25,[(1.06,.06),(1.13,.075),(1.25,.01)],'Goud',7)
        ring = ovaal(M+q*1.17,D+y*2.35,.55,1.35,20)
        vlak(tuin,ring,.05,'Gazon',.06)
        zug(bed,ring,[(-.02,.045),(-.03,.14),(-.12,.14),(-.13,.045)],'Buxus',ring=True)
        zug(bed,inzet(ring,.2),[(.0,.045),(-.02,.12),(-.16,.12),(-.17,.045)],'Border blauw',ring=True)
        kegel(kegels,M+q*1.17,D+y*2.35,.05,.6,.13)
peil = bekken('Koninginnetuin • bekken',M,D,.02,.72,16,.14,.13)
dreh(steen,M,D,[(peil-.05,.2),(peil+.1,.16),(peil+.16,.08),(peil+.3,.07),(peil+.35,.22),(peil+.4,.24)],'Marmer',10)
figuur(beeld,M,D,peil+.4,.44,'Goud',rng)
for k in range(6):
    a = 2*pi*k/6
    straal(water_,(M+.2*cos(a),D+.2*sin(a),peil+.42),(M+.55*cos(a),D+.55*sin(a),peil),.16,.011)
# Right (west) the bowling green between beds of orange and blue.
M = ZIJ
ring = linksom([(M-2.6,-3.4),(M+2.6,-3.4),(M+2.6,-9.8),(M-2.6,-9.8)])
vlak(tuin,ring,.05,'Gazon',.06)
rand_bed(ring,.05,'Border oranje',.3)
kegelrij([(M+x,d) for x in (-2.36,2.36) for d in (-3.64,-4.85,-6.05,-7.2,-8.35,-9.56)]+[(M+x,d) for x in (-1.2,0.,1.2) for d in (-3.64,-9.56)],.05)
for q in (-1,1):
    ring = linksom([(M+q*.95,-.75),(M+q*2.6,-.75),(M+q*2.6,-2.85),(M+q*.95,-2.85)])
    vlak(tuin,ring,.05,'Gazon',.06)
    rand_bed(ring,.05,'Border blauw',.22)
    vaas(steen,M+q*1.77,-1.8,.05,.6,'Marmer')
peil = bekken('Koningstuin • bekken',M,-1.8,.02,.62,16,.14,.12)
dreh(steen,M,-1.8,[(peil-.05,.2),(peil+.14,.12)],'Watersteen',8)
figuur(beeld,M,-1.8,peil+.14,.5,'Goud',rng)
straal(water_,(M,-1.8,peil+.55),(M-.4,-2.05,peil),.3,.012)
straal(water_,(M,-1.8,peil+.55),(M+.4,-1.55,peil),.3,.012)

# Round lawns with a statue in the woods.
for s in (-1,1):
    for x,d in RONDEN:
        ring = ovaal(s*x,d,.9,1.3,24)
        vlak(tuin,ring,.07,'Gazon',.12)
        zug(bed,ring,[(-.02,.05),(-.03,.17),(-.14,.17),(-.15,.05)],'Buxus',ring=True)
        steen.box(s*x,d,.28,.3,.3,.44,'Zandsteen')
        figuur(beeld,s*x,d,.5,.66,'Marmer',rng,n=7)

# --- Visitors, gardeners, peacocks ---------------------------------------------------------------------------------------------------------------------
group('50  •  Bezoekers en hoveniers')
rng = Random(1702)
gasten = [(x,d,Z+.004,n) for x,d,n in (
    (-.3,-4.9,3),(.25,-7.6,2),(-.2,-10.4,2),(.3,-12.3,1),(-1.9,-13.4,2),(1.8,-15.7,3),(-3.4,VENUS,2),(3.3,-14.7,2),(-4.9,-14.2,1),(4.9,-14.4,2),
    (-.25,-17.4,2),(.3,-20.3,3),(-.2,-23.2,2),(5.02,-8.,2),(-5.02,-19.6,2),(-5.02,-10.2,1),(5.02,-22.3,2),(-3.,-25.3,2),(3.6,-25.4,3),(6.4,-25.3,1))]
gasten += [(x,d,.022,n) for x,d,n in (
    (-.75,-1.95,2),(1.1,-2.1,2),(-3.1,-1.85,3),(4.,-1.8,2),(6.6,-1.9,2),(-6.9,-1.8,1),(9.6,-3.4,2),(-9.6,-6.2,2),(9.7,-9.4,3),(-9.7,-12.,2),(9.65,-17.6,2),(-9.6,-20.2,3),(9.7,-23.4,2),
    (-9.4,-27.4,2),(-5.6,-27.7,2),(-2.2,-27.5,3),(1.3,-27.9,2),(4.9,-27.5,2),(8.4,-27.8,2),(.35,-30.7,2),(-.3,-31.9,1),
    (3.86,-35.2,2),(-3.84,-37.3,3),(3.1,-38.9,2),(-2.6,-33.6,2),(2.7,-33.5,2),(-3.2,-39.,1),(.3,-41.3,3),(-.3,-43.4,2),(-9.3,-36.4,2),(9.35,-33.2,2),
    (-4.1,12.95,3),(3.6,13.1,2),(5.6,12.95,2),(-1.8,13.3,2))]
gasten += [(x,d,bodem(x,d)+.05,n) for x,d,n in (
    (.2,-49.4,3),(-.35,-53.4,2),(.3,-56.8,2),(4.6,-51.8,2),(-6.6,-51.1,2),(13.6,-6.3,2),(-13.7,-15.8,2),(13.6,-20.4,3),(-13.6,-26.6,2),(13.7,-35.,2),(-13.5,-41.6,3),
    (17.9,-23.1,2),(-17.6,-37.1,2),(-19.8,-23.2,2),(11.4,-47.4,2))]
gasten += [(M_+x,d,.055,n) for M_,x,d,n in ((-ZIJ,1.3,-.55,2),(-ZIJ,-1.,-2.3,2),(ZIJ,0.,-3.12,3),(ZIJ,-2.85,-5.3,1),(ZIJ,2.85,-7.9,2))]
# On the roof of the colonnades one looks down on the fountain.
for phi,s,n in ((26.,-1,2),(41.,-1,2),(59.,-1,1),(33.,1,1),(48.,1,3),(62.,1,2)):
    gasten.append((*galerij(phi,BOOG,s),1.406,n))
strollers('Bezoekers',1702,gasten,['f4efe4','c8402f','3d6b9a','e8b23c','5b8c6a','d9738a','f0f0ee','7a5a8c','2f3f5a','ee8a35','9fc3d6'],.3)

mensen, dieren = Frame('Hoveniers'), Frame('Pauwen')
surface('Hoveniersbroek','43603f',.9)
surface('Strohoed','e6cd86',.85)
surface('Huid','d59d78',.7)
surface('Hemd','f2ede2',.85)
surface('Karrenhout','a9743f',.8)
surface('Pauwblauw','2158b8',.45,.15)
surface('Pauwgroen','3f8a5c',.55,.15,('2a6446',(30.,30.,30.),.002))
surface('Pauwbruin','8a7048',.8)


def hovenier(x, y, z, kijk, grip=None, h=.31):
    """A gardener with a straw hat and a green apron. The hands go where the work is."""
    f = mensen.child(x,y,z,kijk)
    for s in (-1,1):
        f.tube((s*.05*h,s*.06*h,0),(s*.06*h,0,.47*h),.055*h,'Hoveniersbroek',n=5)
    dreh(f,0,0,[(.44*h,.1*h),(.62*h,.12*h),(.8*h,.13*h),(.84*h,.05*h)],'Hemd',7)
    f.shape([(-.1*h,-.115*h,.4*h),(.1*h,-.115*h,.4*h),(.085*h,-.13*h,.74*h),(-.085*h,-.13*h,.74*h)],[(0,1,2,3)],'Hoveniersbroek')
    f.lump(0,-.01*h,.91*h,.062*h,.066*h,.075*h,'Huid',n=6)
    dreh(f,0,0,[(.935*h,.16*h),(.95*h,.15*h),(.96*h,.08*h),(1.03*h,.06*h)],'Strohoed',8)
    for s in (-1,1):
        doel = grip[0 if s < 0 else 1] if grip else (s*.2*h,-.08*h,.42*h)
        f.tube((s*.12*h,0,.76*h),doel,.036*h,'Hemd',.03*h,n=5)


def kar(x, y, z, draai, bomen_=2):
    """A two-wheeled cart that carries orange trees in their tubs."""
    f = mensen.child(x,y,z,draai)
    f.box(0,0,.17,.86,.4,.04,'Karrenhout')
    for s in (-1,1):
        f.box(0,s*.19,.22,.86,.03,.08,'Karrenhout')
        rad = [(.13*cos(2*pi*j/12),.13*sin(2*pi*j/12)) for j in range(12)]
        for (a,b),(c,e) in zip(rad,rad[1:]+rad[:1]):
            f.tube((a,s*.235,.135+b),(c,s*.235,.135+e),.014,'IJzer',n=4)
        for j in range(3):
            f.tube((rad[2*j][0],s*.235,.135+rad[2*j][1]),(rad[2*j+6][0],s*.235,.135+rad[2*j+6][1]),.009,'Karrenhout',n=4)
        f.tube((.42,s*.12,.19),(.86,s*.1,.2),.013,'Karrenhout',n=4)
    f.tube((.86,-.12,.2),(.86,.12,.2),.013,'Karrenhout',n=4)
    for i in range(bomen_):
        oranjeboom(f,-.22+.42*i,0,.19,.58,rng)


def pauw(x, d, kijk, *, waaier=False, wit=False, z=None):
    """A peacock that looks towards -y, its train on the grass or spread into a fan."""
    f = dieren.child(x,d,bodem(x,d) if z is None else z,kijk)
    romp, staart = ('Marmer','Lijstwerk') if wit else ('Pauwblauw','Pauwgroen')
    for s in (-1,1):
        f.tube((s*.028,0,0),(s*.03,.012,.11),.008,'Pauwbruin',n=4)
    f.lump(0,.03,.16,.055,.1,.06,romp,n=8)
    f.tube((0,-.04,.18),(0,-.085,.315),.03,romp,.018,n=6)
    f.lump(0,-.098,.33,.024,.034,.026,romp,n=6)
    f.tube((0,-.12,.33),(0,-.155,.322),.009,'Pauwbruin',.002,n=4)
    f.tube((0,-.09,.35),(0,-.08,.395),.005,romp,.013,n=4)
    if not waaier:
        f.shape([(-.05,.08,.18),(.05,.08,.18),(-.075,.3,.085),(.075,.3,.085),(-.06,.56,.018),(.06,.56,.018),(0,.08,.21),(0,.3,.125),(0,.58,.03)],
                [(0,2,7,6),(2,4,8,7),(6,7,3,1),(7,8,5,3)],staart)
        return
    n = 16
    hoek_ = [radians(-6+192*i/n) for i in range(n+1)]
    for r0,r1,mat in ((.02,.24,staart),(.24,.29,romp),(.29,.36,staart)):
        f.shape([(r*cos(a),.09+.25*r,.17+r*sin(a)) for a in hoek_ for r in (r0,r1+(.012 if r1 > .3 else 0.))],[(2*i+2,2*i+3,2*i+1,2*i) for i in range(n)],mat)
    if not wit:
        for r,m in ((.33,15),(.2,9)):
            for i in range(m):
                a = radians(4+172*i/(m-1))
                f.lump(r*cos(a),.082+.25*r,.17+r*sin(a),.015,.006,.015,'Goud',n=5,bands=2)


# A cart with orange trees below the palace, two men with a tub between them, others at the hedges and on the lawns.
kar(3.3,-2.05,.02,180.)
hovenier(2.24,-2.05,.02,90.,((-.1,-.2,.2),(.1,-.2,.2)))
for x,y,z in ((-4.9,-2.,.02),(5.9,-28.2,.02)):
    oranjeboom(mensen,x,y,z+.07,.56,rng)
    mensen.tube((x-.36,y-.1,z+.17),(x+.36,y-.1,z+.17),.012,'Karrenhout',n=4)
    hovenier(x-.4,y,z,90.,((-.1,-.05,.17),(.1,-.05,.17)))
    hovenier(x+.4,y,z,-90.,((-.1,-.05,.17),(.1,-.05,.17)))
kar(-7.4,-27.75,.02,0.)
hovenier(-6.34,-27.75,.02,-90.,((-.1,-.2,.2),(.1,-.2,.2)))
hovenier(1.62,-29.55,G,-40.,((-.05,-.2,.2),(.07,-.2,.22)))
hovenier(-8.0,-34.5,.02,-100.,((-.05,-.2,.26),(.07,-.2,.28)))
hovenier(10.75,-29.6,.0,90.,((-.05,-.2,.26),(.07,-.2,.28)))
hovenier(2.4,-7.35,Z+.05,25.)
hovenier(-3.7,-21.4,Z+.05,-35.)
pauw(-3.3,-30.7,-12.,waaier=True,z=G)
pauw(-2.6,-29.7,70.,z=G)
pauw(3.5,-30.4,-60.,z=G)
pauw(12.05,-33.6,15.,waaier=True)
pauw(11.75,-36.4,110.,wit=True)
pauw(-11.8,-34.,-70.)
pauw(-12.1,-31.8,40.,wit=True)
pauw(-3.9,-49.9,-25.,waaier=True)
pauw(-5.1,-49.3,120.)
pauw(4.3,-49.7,60.)
pauw(-11.7,-18.6,20.)

# White benches along the walks.
banken = Frame('Banken')
for x,d,z,draai in ([(s*10.12,d,0.,90.*s) for s in (-1,1) for d in (-7.2,-11.6,-18.6,-22.8)]+[(s*(9.95*cos(radians(a))),HART-9.95*sin(radians(a)),.018,s*(90.-a)) for s in (-1,1) for a in (4.,10.)]
                    +[(-1.35,-50.6,bodem(-1.35,-50.6),90.),(1.35,-54.9,bodem(1.35,-54.9),-90.),(12.85,-10.4,0.,-90.),(-12.85,-20.2,0.,90.),(-12.85,-32.8,0.,90.),(12.85,-26.,0.,-90.)]):
    f = banken.child(x,d,z,draai)
    f.box(0,0,.12,.62,.17,.03,'Bankwit')
    f.box(0,.09,.24,.62,.025,.14,'Bankwit')
    for q in (-1,1):
        f.box(q*.25,0,.06,.035,.15,.12,'IJzer')

# --- The town -----------------------------------------------------------------------------------------------------------------------------------------
group('60  •  Apeldoorn')
VER, KIM = 104., .403
stad = bd.City('Apeldoorn',1793,near=ZUID,far=VER,top=KIM,level=-.03,turn=.36,shrink=.42,cell=(8.4,7.),storey=.38,pitch=.31,street=.5,start=ZUID,haze=(.03,.4))


def op(u, d):
    """The place at depth d that appears at u in the frame."""
    return u/lens.scale(d,stad.base(d)), d


# From the gate the avenue of beeches runs south, Loolaan leaves it for the town at the needle.
NAALD = op(-1.25,23.6)
stad.avenue([(0.,ZUID),(0.,24.),(0.,38.),(.3,58.)],1.75,trees=True,lamps=False)
stad.avenue([(-.5,24.),op(-2.6,29.),op(-4.6,35.),op(-6.2,44.)],1.,trees=True,lamps=True)

STEEN, BAKSTEEN, LEI = 'efe5d2', 'a9553f', '606a76'


def raam(b, x, y, z, w, h, licht='cool', out=.008):
    b.face([(x-w/2,y-out,z),(x+w/2,y-out,z),(x+w/2,y-out,z+h),(x-w/2,y-out,z+h)],licht)


def dakje(b, x, y, z, w, l, h, mat=LEI, as_x=True, over=.05):
    """A gabled roof with its ridge along x or along y, gables left open for the wall."""
    a, c = w/2+over, l/2+over
    if as_x:
        b.add([(x-a,y-c,z),(x+a,y-c,z),(x+a,y+c,z),(x-a,y+c,z),(x-a,y,z+h),(x+a,y,z+h)],[(0,1,5,4),(2,3,4,5)],mat)
    else:
        b.add([(x-a,y-c,z),(x+a,y-c,z),(x+a,y+c,z),(x-a,y+c,z),(x,y-c,z+h),(x,y+c,z+h)],[(1,2,5,4),(3,0,4,5)],mat)


def trapgevel(b, x, y, z, w, h, mat, trim=STEEN, dik=.07, treden=4):
    """A stepped gable that looks towards the viewer."""
    for i in range(treden):
        q = 1-i/treden
        b.block(x,y,z+h*(i+.5)/treden,w*q,dik,h/treden+.002*i,mat)
        for s in (-1,1):
            b.block(x+s*(w*q/2-w/treden/4),y,z+h*(i+1)/treden+.012,w/treden/2+.03,dik+.03,.024,trim)


# The royal stables: red brick with white bands, two small clock towers over the gate wing.
b = city_parts()
W, H = 4.3, .62
b.block(0,0,H/2,W,.95,H,BAKSTEEN)
for z in (.1,.36,.6):
    b.block(0,0,z,W+.02,.97,.028,STEEN)
dakje(b,0,0,H,W,.95,.44)
for s in (-1,1):
    b.block(s*(W/2+.36),-.55,H*.55,.86,2.5,H*1.1,BAKSTEEN)
    b.block(s*(W/2+.36),-.55,.36,.88,2.52,.028,STEEN)
    dakje(b,s*(W/2+.36),-.55,H*1.1,.86,2.5,.42,as_x=False)
    trapgevel(b,s*(W/2+.36),-1.83,H*1.1,.92,.5,BAKSTEEN)
    for u in (-.24,0.,.24):
        raam(b,s*(W/2+.36)+u,-1.8,.14,.12,.34,'honey' if u else 'cool',.012)
    for i in range(6):
        raam(b,s*(.62+.27*i),-.475,.13,.13,.3,'honey' if i%3 == 1 else 'cool',.02)
    # Clock tower with a little copper lantern.
    x = s*1.12
    b.block(x,-.12,.72,.46,.46,1.44,BAKSTEEN)
    for z in (.62,.86,1.44):
        b.block(x,-.12,z,.52,.52,.045,STEEN)
    b.face([(x+.15*cos(2*pi*j/12),-.36,1.14+.15*sin(2*pi*j/12)) for j in range(12)],'f6efdc')
    b.tube((x,-.366,1.14),(x,-.366,1.25),.012,'34373c',n=4)
    b.tube((x,-.366,1.14),(x+.08,-.366,1.12),.012,'34373c',n=4)
    lathe(b,x,-.12,[(1.46,.4),(1.6,.24),(1.68,.2)],LEI,8,pi/8)
    lathe(b,x,-.12,[(1.68,.17),(1.9,.17)],STEEN,8,pi/8)
    lathe(b,x,-.12,[(1.9,.24),(1.99,.17),(2.08,.06),(2.3,.01)],'5f9a86',8,pi/8)
b.block(0,-.3,.55,1.1,.5,1.1,BAKSTEEN)
trapgevel(b,0,-.55,1.1,1.16,.5,BAKSTEEN)
b.face([(.24*cos(pi*j/8),-.565,.42+.24*sin(pi*j/8)) for j in range(9)]+[(-.24,-.565,.0),(.24,-.565,.0)],'3a2c26')
raam(b,0,-.55,.82,.5,.22,'honey',.02)
STAL = op(5.15,18.8)
stad.put(b,*STAL,.05,name='Koninklijke Stallen',haze=.02,flood=.24,scale=.86)

# De Naald, the needle of 1901, on its round lawn.
b = city_parts()
b.block(0,0,.06,.5,.5,.12,STEEN)
b.block(0,0,.2,.3,.3,.2,STEEN)
lathe(b,0,0,[(.3,.13),(1.34,.075),(1.5,.01)],STEEN,4,pi/4)
b.vertical(0,0,1.44,1.56,.05,'eab841',.07,6)
stad.put(b,*NAALD,.1,name='De Naald',haze=.03,flood=.5)

# The Grote Kerk on Loolaan: a church in the form of a cross, stepped gables, a tall tower with a slender slate spire.
b = city_parts()
KERK = 'a4543f'
for w,l in ((2.,.82),(.82,2.)):
    b.block(0,0,.42,w,l,.84,KERK)
    for z in (.2,.5,.8):
        b.block(0,0,z,w+.02,l+.02,.03,STEEN)
dakje(b,0,0,.84,1.9,.82,.62)
dakje(b,0,0,.843,.82,1.9,.62,as_x=False)
trapgevel(b,0,-1.,.84,.86,.72,KERK,treden=5)
trapgevel(b,0,1.,.84,.86,.72,KERK,treden=5)
for s in (-1,1):
    b.face([(s*1.0,-s*.41,.84),(s*1.0,s*.41,.84),(s*1.0,0,1.44)],KERK)
bd._pane(b,0,-1.,0,.018,0,.24,.34,.72,'honey',True)
for x in (-.26,.26):
    bd._pane(b,x,-1.,0,.018,0,.24,.11,.42,'honey',True)
for s in (-1,1):
    for u in (.54,.8):
        bd._pane(b,s*u,0,0,.425,0,.16,.12,.5,'honey',True)
lathe(b,0,0,[(1.3,.14),(1.62,.13),(1.95,.01)],LEI,8)
x, y = -.86,-.74
bd._square(b,x,y,[(0,.54),(1.86,.52)],KERK)
for z in (.5,.9,1.3,1.42,1.84):
    b.block(x,y,z,.6,.6,.035,STEEN)
for a in (0,pi/2,-pi/2):
    for u in (-.11,.11):
        bd._pane(b,x,y,a,.27,u,1.46,.11,.32,'smoke',True)
    bd._pane(b,x,y,a,.278,0,.58,.1,.26,'cool',True)
    c = [bd._turned(x,y,a,.15*cos(2*pi*i/12),.275) for i in range(12)]
    b.face([(*p,1.1+.15*sin(2*pi*i/12)) for i,p in enumerate(c)],'f4ecd8')
for i in (-1,1):
    for j in (-1,1):
        lathe(b,x+i*.24,y+j*.24,[(1.86,.06),(2.0,.05),(2.16,.005)],STEEN,4,pi/4)
lathe(b,x,y,[(1.86,.3),(2.0,.21)],LEI,8,pi/8)
lathe(b,x,y,[(2.0,.19),(2.3,.18)],STEEN,8,pi/8)
for k in range(8):
    bd._pane(b,x,y,k*pi/4,.178,0,2.04,.07,.2,'smoke')
lathe(b,x,y,[(2.3,.25),(2.38,.18),(3.25,.012)],LEI,8,pi/8)
b.vertical(x,y,3.2,3.46,.014,'eab841',.006,4)
b.block(x,y,3.36,.12,.02,.02,'eab841')
stad.put(b,*op(-4.9,33.),.22,name='Grote Kerk',haze=.05,flood=.4,scale=1.2)

# Town hall: two pale blocks with a glass hall between them.
b = city_parts()
for s in (-1,1):
    b.block(s*.62,0,.36,.92,.9,.72,'e9e3d6')
    for i in range(5):
        for j in range(3):
            raam(b,s*.62+(i-2)*.17,-.45,.1+.21*j,.1,.13,'honey' if (i*3+j)%4 == 0 else 'smoke')
b.block(0,.05,.42,.34,.8,.84,'86a9bd')
b.block(0,.05,.86,.4,.86,.04,'f2efe8')
stad.put(b,*op(-2.6,41.),.3,name='Stadhuis',haze=.1,flood=.3)
for u,d,h,w in ((-8.15,66.,1.95,.62),(-7.35,72.,1.6,.6),(-6.75,63.,1.35,.7),(-10.9,76.,1.5,.7),(-13.4,58.,1.1,.9)):
    stad.put(bd.skyscraper(h,w,w*.8,style='ribbon' if u < -8 else 'stone',tone='b98468' if u > -9 else 'd9d2c6',pitch=.16,storey=.17,podium=False),*op(u,d),.25,name=f'Kantoor • {u}')

# The paper mill on its brook: whitewashed ground floor, tarred drying loft with open shutters, a wheel, a stack with a wisp of steam.
b = city_parts()
b.block(0,0,.2,2.1,.8,.4,'f1ebdd')
b.block(0,0,.56,2.14,.84,.34,'4b3d35')
dakje(b,0,0,.73,2.14,.84,.5,'a5553f')
for s in (-1,1):
    b.face([(s*1.07,-s*.42,.73),(s*1.07,s*.42,.73),(s*1.07,0,1.23)],'4b3d35')
for i in range(8):
    raam(b,-.9+.257*i,-.42,.45,.15,.2,'honey' if i%3 == 0 else 'd9c9a8',.006)
    raam(b,-.9+.257*i,-.4,.12,.1,.17,'cool')
for j in range(10):
    a, c = 2*pi*j/10, 2*pi*(j+1)/10
    b.tube((1.2,-.1+.3*cos(a),.28+.3*sin(a)),(1.2,-.1+.3*cos(c),.28+.3*sin(c)),.022,'5d4632',n=4)
    b.tube((1.2,-.1,.28),(1.2,-.1+.3*cos(a),.28+.3*sin(a)),.016,'5d4632',n=4)
b.vertical(-.75,.62,0,1.75,.09,BAKSTEEN,.065,8)
b.plumes = [(1.75,.05,1.1)]
MOLEN = op(1.95,28.)
stad.put(b,*MOLEN,.12,name='Papiermolen',haze=.04,flood=.25)

# The steam train on its way to Dieren, on a low bank through the meadows.
b = city_parts()
GROEN, ZWART, ROOD = '2f5a3c', '26282c', 'b5392c'
b.tube((-.42,0,.17),(.34,0,.17),.085,ZWART,n=10)
b.block(.02,0,.075,.98,.2,.035,ROOD)
b.block(-.5,0,.18,.24,.22,.26,GROEN)
b.block(-.5,0,.32,.28,.25,.025,ZWART)
b.vertical(.24,0,.24,.36,.03,ZWART,.038,8)
b.vertical(.02,0,.24,.3,.032,'d2a53e',.02,8)
b.block(.42,0,.09,.05,.22,.05,ROOD)
for i in range(4):
    for s in (-1,1):
        b.tube((-.3+.2*i,s*.09,.055),(-.3+.2*i,s*.11,.055),.055,ROOD if i < 3 else ZWART,n=9)
b.block(-.83,0,.14,.34,.2,.16,ZWART)
for i,kleur in enumerate(('6d2f2a',GROEN,'6d2f2a','e6dcc4')):
    x = -1.42-.92*i
    b.block(x,0,.17,.86,.21,.2,kleur)
    b.block(x,0,.285,.88,.2,.035,'8a8f92')
    b.block(x,0,.05,.7,.16,.04,ZWART)
    for j in range(6):
        raam(b,x-.34+.136*j,-.105,.17,.08,.075,'honey',.004)
b.plumes = [(.37,.028,1.15)]
SPOOR = op(-7.6,29.5)
hoek = .16
stad.put(b,SPOOR[0]+1.1*cos(hoek),SPOOR[1]+1.1*sin(hoek),hoek,name='Stoomtrein',haze=.03,scale=1.5)
rail = city_parts()
for i in range(26):
    a = -13.+1.*i
    x, d = SPOOR[0]+a*cos(hoek), SPOOR[1]+a*sin(hoek)
    p, q = (x-.52*cos(hoek),d-.52*sin(hoek)), (x+.52*cos(hoek),d+.52*sin(hoek))
    z0, z1 = stad.ground(*p), stad.ground(*q)
    nx, nd = -sin(hoek), cos(hoek)
    rail.add([(p[0]-nx*.3,p[1]-nd*.3,z0-.08),(q[0]-nx*.3,q[1]-nd*.3,z1-.08),(q[0]-nx*.16,q[1]-nd*.16,z1+.012),(p[0]-nx*.16,p[1]-nd*.16,z0+.012),
              (q[0]+nx*.16,q[1]+nd*.16,z1+.012),(p[0]+nx*.16,p[1]+nd*.16,z0+.012)],[(0,1,2,3),(3,2,4,5)],'9b8f80')
bd.veil(rail,.05).draw('Spoordijk',0,0,0)
stad.reserve(SPOOR[0]+.4,SPOOR[1]-6.4,5.6,14.5,.1)
stad.reserve(*op(-2.6,31.),2.,5.)
stad.reserve(STAL[0],STAL[1]-2.2,5.6,4.6)
stad.reserve(MOLEN[0],MOLEN[1]-2.,3.2,5.)
stad.reserve(0.,20.,3.6,11.)


def wijk(x, d):
    """What stands where: the centre in the south-east, villas in gardens round it, the woods of the crown estate in the west."""
    u, q = x*lens.scale(d,stad.base(d)), lot.random()
    if d < 23:
        return 'villas' if q < .62 else 'park' if abs(u) < 9.5 else 'copse'
    if u < -10.5 and d < 44:
        return 'field' if q < .4 else 'villas' if q < .75 else 'copse'
    if u < .5 and 30 < d < 74:
        return 'quarter' if q < .42 and -9 < u < -2 else 'villas' if q < .88 else 'park'
    if u < .5:
        return 'villas' if q < .5 else 'copse' if q < .75 else 'field'
    if d < 42:
        return 'villas' if q < .55 else 'copse' if q < .85 else 'park'
    return 'copse' if q < .72 else 'villas' if q < .9 else 'field'


_tree = stad.tree


def boompje(x, d, r, z=None):
    # No tree of the town may stand on the forecourt, its lawns or in front of the needle.
    if d > ZUID+.5 and not (NAALD[0]-.7 < x < NAALD[0]+.7 and d < NAALD[1]+.8):
        _tree(x,d,r,z)


stad.tree = boompje
lot = Random(1901)
stad.fill(kinds=wijk,walls=('ab5f48','c98f6d','8f5442','ede3d1','dcc19a','b9775c'),roofs=('a4553e','83463a','5c6570','94593f','6f5a52'),trees=('3b5c30','567d3a','6f8f49','47683f','2f5038'),
          old=('gable','gable','gabled'),floors=(2,3,3),roof=('gable','hip','gable'),lit=.32,lamps=0,rise=.5,leafy=.8,lawn='7f9f50',paving='b3a591')
stad.stats()

group('70  •  IJsseldal en Veluwe')
z0 = lens.at(0.,KIM+.0012,VER+.3)[1]
# Left the low green valley of the IJssel, right the woods and heaths of the Veluwe that rise towards the west.
bd.water('IJssel',near=VER+.3,far=132.,level=z0,top=.3963,deep='5f8fae',haze=(.12,.36),glitter=.6,right=-2.)
bd.hills('Uiterwaarden',[(-31,.2),(-20,.22),(-15,.12),(-12.5,.02),(-9.5,.03),(-7.2,.16),(-4.,.24),(0.,.2),(31,.2)],d=108.,foot=KIM+.0008,haze=.2,seed=4,detail=.6,canopy=.07,woods=('6f8f55','9fae66'))
dal = bd.hills('IJsseldal',[(-31,.24),(-20,.28),(-12,.22),(-6,.26),(0,.3),(31,.3)],d=136.,foot=.3963,haze=.34,seed=6,detail=.6,canopy=.05,woods=('5e7d56','8ea068'),lights=(36,-30.,-3.))
bd.hills('Achterhoek',[(-31,.42),(-22,.5),(-14,.42),(-8,.52),(-3,.46),(4,.5),(31,.5)],d=182.,foot=.3963,haze=.58,seed=9,detail=.5,canopy=.03)
bd.hills('Veluwezoom',[(-31,-.3),(-6.5,-.3),(-3.5,.1),(0,.42),(4,.66),(9,.86),(15,1.),(22,1.12),(31,1.05)],d=168.,foot=.3973,haze=.44,seed=5,detail=.55,canopy=.04)
bd.hills('Hoenderloose heide',[(-31,-.4),(-1.5,-.4),(1.,.05),(3.6,.42),(7.,.6),(11,.72),(15.5,.86),(21,.98),(31,.9)],d=140.,foot=.398,haze=.27,seed=15,detail=.6,woods=('86608c','a07a92'),canopy=.015)
kam = bd.hills('Ugchelse Bos',[(-31,-.4),(-.5,-.4),(1.6,.02),(4.,.16),(6.4,.3),(8.6,.46),(12.,.52),(16.,.66),(21.,.8),(31,.8)],d=114.,foot=KIM+.0006,haze=.15,seed=21,detail=.7,woods=('2f4d38','4f6d42'),canopy=.12,lights=(18,2.,24.))

# Zutphen on the IJssel, the great church and the wine house tower between low roofs.
b = city_parts()
for x,w,h in ((-.62,.26,.07),(-.36,.3,.09),(.3,.34,.08),(.62,.3,.07),(.92,.24,.06)):
    b.block(x,0,h/2,w,.2,h,'a86a55')
    dakje(b,x,0,h,w,.2,.07,'7d5a50')
b.block(-.05,.05,.12,.44,.24,.24,'b98468')
dakje(b,-.05,.05,.24,.44,.24,.16,'5f6873')
bd._square(b,-.3,0,[(0,.15),(.4,.14)],'b98468')
lathe(b,-.3,0,[(.4,.1),(.5,.05),(.86,.004)],'566270',8,pi/8)
bd._square(b,.42,0,[(0,.1),(.36,.09)],'c9a58c')
lathe(b,.42,0,[(.36,.075),(.42,.05),(.48,.055),(.54,.03),(.68,.004)],'5f8c80',8,pi/8)
x, d, z = dal.crest(-9.5)
bd.put(b,'Zutphen',x,d,z-.05,.1,haze=.3,paint=True,scale=1.25)
# A slim lookout tower over the woods of the Veluwe.
b = city_parts()
for z0_,z1_,r0_,r1_ in ((0,.34,.13,.095),(.34,.66,.095,.065),(.66,.94,.065,.045)):
    q = [((-1)**(k in (0,3)),(-1)**(k < 2)) for k in range(4)]
    for (a,c),(e,g) in zip(q,q[1:]+q[:1]):
        b.tube((a*r0_,c*r0_,z0_),(a*r1_,c*r1_,z1_),.011,'5a4636',n=4)
        b.tube((a*r0_,c*r0_,z0_),(e*r1_,g*r1_,z1_),.006,'5a4636',n=4)
        b.tube((a*r1_,c*r1_,z1_),(e*r1_,g*r1_,z1_),.008,'5a4636',n=4)
b.block(0,0,.955,.2,.2,.03,'5a4636')
b.block(0,0,1.03,.2,.2,.012,'5a4636')
for a in (-1,1):
    for c in (-1,1):
        b.vertical(a*.085,c*.085,.96,1.14,.009,'5a4636',.009,4)
lathe(b,0,0,[(1.14,.17),(1.26,.01)],'6d5a4a',4,pi/4)
x, d, z = kam.crest(3.2)
bd.put(b,'Uitkijktoren',x,d,z-.12,.3,haze=.16,paint=True,scale=1.15)

# --- Woods of the park ----------------------------------------------------------------------------------------------------------------------------------------
group('80  •  Bomen')
# Beech, oak and lime in several greens, copper beeches, and the pines and firs of the Veluwe.
loofkleur = [foliage('Loof '+h,h) for h in ('33502c','49702f','5f8839','7ba345','98b554','b7c763','28482f','396140','4f7a50','562f33','733f46')]
loofkleur += [foliage('Loofkern '+h,h,(donker,(7.,7.,7.),.09)) for h,donker in (('486b2d','223818'),('5d8638','2d4821'),('759a46','3c5b2b'),('613840','382023'))]
KERN = 11
stam, blad = city_parts(), Batch(loofkleur)


def knoest(x, d, z, r, h, tint, look, n=6):
    """One dark lobe inside a crown."""
    rows = []
    for q,w in ((-.5,.8),(.42,.84)):
        turn = look.uniform(0,1.)
        rows.append([xyz(x+r*w*u*cos(turn+2*pi*j/n),d+r*w*u*sin(turn+2*pi*j/n),z+h*q) for j in range(n) for u in (look.uniform(.84,1.16),)])
    voet, top = xyz(x,d,z-h*.95), xyz(x+.1*r*look.uniform(-1,1),d,z+h)
    for j in range(n):
        k = (j+1)%n
        for face,step in (([voet,rows[0][k],rows[0][j]],0),([rows[0][j],rows[0][k],rows[1][k],rows[1][j]],1),([rows[1][j],rows[1][k],top],2)):
            blad.face(face,KERN+3 if tint > 8 else KERN+min(2,step+(tint if step else 0)))


def loofboom(x, d, z, h, r, n, tinten, *, kern=1, vrij=.24, look=None, lobben=7):
    """A broadleaf tree: dark lobes, each closed in by small leaves that grow paler towards the top."""
    look = look or Random(round(x*971)+round(d*389))
    span = TreeSpan(x,d,z,blad)
    if h > .8:
        stam.vertical(x,d,z-.2,z+.5*h,.026*h+.008,'Schors',.016*h,5)
    midden, hoog = h*(1+vrij)/2, h*(1-vrij)/2
    eerst, rondom = look.uniform(0,2*pi), max(2,lobben-2)
    vorm = [(look.uniform(-.1,.1),look.uniform(-.1,.1),.36,.62)]
    if lobben > 5:
        vorm.append((look.uniform(-.2,.2),look.uniform(-.2,.2),-.2,.66))
    vorm += [(.5*cos(eerst+j*2*pi/rondom),.5*sin(eerst+j*2*pi/rondom),look.uniform(-.4,.14),look.uniform(.48,.63)) for j in range(rondom)]
    totaal = sum(q*q for *_,q in vorm)
    maat = min(.21,2.3/sqrt(n))
    m0, m1 = min(tinten), max(tinten)
    for a,b,c,q in vorm:
        cx, cd, cz = x+a*r, d+b*r, z+midden+c*hoog
        knoest(cx,cd,cz,q*r*.9,q*hoog*.92,kern,look,6 if lobben > 5 else 5)
        m, turn = max(4,round(n*q*q/totaal)), look.uniform(0,2*pi)
        for j in range(m):
            s = 1-1.5*(j+.5)/m
            e, t = sqrt(1-s*s), turn+2.39996*j
            o = Vector((e*cos(t),e*sin(t),s))
            f = q*look.uniform(.86,1.06)
            p = Vector((cx+o.x*f*r,cd+o.y*f*r,cz+o.z*f*hoog))
            langs = Vector((-sin(t),cos(t),0))
            langs = langs.lerp(o.cross(langs),look.random())
            langs = (langs+o*look.uniform(-.4,.4)).normalized()
            dwars = (o.cross(langs)+o*look.uniform(-.3,.3)).normalized()
            l = r*maat*look.uniform(.7,1.1)
            i = look.choice(tinten)
            if s < .0 and look.random() < .55:
                i = m0
            elif s > .6 and c > -.1 and look.random() < .4:
                i = m1
            blad.face([xyz(*w) for w in (p-langs*l,p+dwars*l*.6,p+langs*l,p-dwars*l*.6)],i)
    span.finish()


def den(x, d, z, h, r, n, *, look=None):
    """A fir: whorls of drooping boughs round a dark cone."""
    look = look or Random(round(x*773)+round(d*521))
    span = TreeSpan(x,d,z,blad)
    stam.vertical(x,d,z-.2,z+.3*h,.022*h,'Schors',.018*h,5)
    m = max(6,round(sqrt(n*1.15)))
    k = max(5,round(n/m))
    for i in range(m):
        q = (i+.4)/m
        at, reach = h*(.13+.86*q), r*(1-q)**.86+.02*h
        turn = look.uniform(0,2*pi)
        for j in range(k if q < .72 else max(4,k-2)):
            a = turn+2*pi*j/k
            l, w = reach*look.uniform(.82,1.14), reach*look.uniform(.32,.46)+.012*h
            drop = h*(.075+.05*(1-q))*look.uniform(.7,1.2)
            c, s = cos(a), sin(a)
            blad.face([xyz(x+.12*l*c,d+.12*l*s,z+at+.05*h),xyz(x+.62*l*c+w*s,d+.62*l*s-w*c,z+at-.42*drop),
                       xyz(x+l*c,d+l*s,z+at-drop),xyz(x+.62*l*c-w*s,d+.62*l*s+w*c,z+at-.42*drop)],look.choice((6,7,7,8) if q < .7 else (7,8,8)))
    ring = [(cos(j*pi/3),sin(j*pi/3)) for j in range(6)]
    for j in range(6):
        (a,b), (c,e) = ring[j], ring[(j+1)%6]
        blad.face([xyz(x+.66*r*a,d+.66*r*b,z+.1*h),xyz(x+.66*r*c,d+.66*r*e,z+.1*h),xyz(x,d,z+.97*h)],6)
    span.finish()


# Outlines in the frame that the woods must not cover: the lawns round the colonnades, the gardens beside the palace, the round lawns.
zicht = [(r,[lens.see(x,r,0.) for x in (a,b)]) for a,b,r in ((-12.6,12.6,-45.2),(-17.2,-10.8,-10.6),(10.8,17.2,-10.6),(-18.2,-13.2,-24.6),(13.2,18.2,-24.6),(-18.4,-13.2,-38.6),(13.2,18.4,-38.6))]


def kruin(x, d, r):
    """The greatest height above sea level for a crown at this place."""
    best, s = 99., abs(x)
    k = lens.scale(d,bodem(x,d))
    u0, u1 = (x-r)*k, (x+r)*k
    for diep_,((a,p),(b,q)) in zicht:
        if d < diep_-.2 and u1 > a and u0 < b:
            best = min(best,lens.at((u0+u1)/2,max(p,q),d)[1])
    if d > 1.:
        # Beside the palace the crowns stay below the town.
        best = min(best,lens.at(x*k,.4455+.006*sin(1.3*x+d),d)[1])
    elif d > -47.:
        # The low sun must reach the parterres over the trees.
        best = min(best,.3+.36*(s-r-8.8))
    return best


rng = Random(1713)
bomen = 0
d = -66.
while d < ZUID-.3:
    stap = 2.1
    half = lens.reach(d)+1.
    x = -half+rng.uniform(0,stap)
    while x < half:
        a, b = x+rng.uniform(-.34,.34)*stap, d+rng.uniform(-.34,.34)*stap
        x += stap
        vrij, weg = open_(a,b), naast_pad(a,b)
        if vrij > .4 or weg < .5:
            continue
        z = bodem(a,b)
        naald = rng.random() < (.6 if sin(.21*a+1.3)*sin(.19*b+.4) > .5 else .08)
        h = 2.9*rng.uniform(.8,1.2)*(1.12 if naald else 1.)
        if weg < 1.2 or vrij > .1:
            h *= .8
        breed = (.25 if naald else .46)*h*rng.uniform(.9,1.12)
        h = min(h,kruin(a,b,breed)-z)
        if h < .45:
            continue
        breed = min(breed,.58*h)
        vol = min(1.,h/2.2)
        n, lobben = (460,7) if b < -36 else (340,7) if b < -6 else (250,7)
        if abs(a)*lens.scale(b,z) > 23.:
            n, lobben = n//2, 5
        if naald:
            den(a,b,z-.05,h,breed,max(30,round((190 if b < -36 else 130 if b < -6 else 110)*vol)))
        else:
            q = rng.random()
            tinten, kern = (((9,9,10,10),9) if q < .05 else ((1,2,2,3,3,4),1) if q < .42 else ((1,1,2,2,3),0) if q < .74 else ((2,3,3,4,5),1))
            loofboom(a,b,z-.05,h,breed,max(18,round(n*vol)),tinten,kern=kern,lobben=lobben)
        bomen += 1
    d += stap*.88
# The oaks at both ends of the cross walk, clipped limes along the outer path.
for s in (-1,1):
    for x,d in ((11.5,-27.),(12.7,-27.2),(11.5,-29.5),(12.7,-29.7)):
        loofboom(s*x,d,0.,1.15+.3*(x-11.5),.6,190,(2,3,3,4),kern=1)
print('Trees',bomen,'leaves',len(blad.fs))
stam.draw('Stammen',0,0,0)
ob = blad.flush('Crown clusters • Het Loo')
ob['breeze'] = .36

# --- Lights --------------------------------------------------------------------------------------------------------------------------------------------
group('90  •  Licht')
palen = Frame('Tuinlantaarns')


def lantaarn(x, d, z, h=.78, kracht=7., *, licht=True, tint='ffbd74', r=.045):
    """A garden lantern on a post."""
    palen.tube((x,d,z-.05),(x,d,z+h),.017,'IJzer',.012,n=5)
    palen.lump(x,d,z+h+r*.7,r,r,r*1.15,'Lantaarnglas',n=6)
    if licht:
        lamp('Lantaarn',xyz(x,d,z+h+.14),kracht,.09,tint)


# The palace in warm light from the terrace.
for t,w in ((1.95,31.),(3.85,29.),(5.95,26.),(7.75,20.)):
    for s in (-1,1):
        paleis.light('Paleis',(s*t,-2.25,.1),w,.35,'ffc27e',(s*t,0.,1.05))
paleis.light('Middendeel',(0.,-2.5,.1),22.,.3,'ffd09a',(0.,-.3,2.6))
# Colonnades from within.
for s in (-1,1):
    for phi in (22.,33.,43.,53.,64.):
        x, d = galerij(phi,BOOG,s)
        lamp('Zuilen',xyz(x,d,.92),6.5,.1,'ffca86')
# The fountains from their basins.
for k in range(4):
    a = radians(45+90*k)
    lamp('Koningsfontein',xyz(.75*cos(a),KONING+.75*sin(a),.2),8.,.16,'e6f0ff',xyz(0,KONING,2.2))
for s in (-1,1):
    lamp('Venusfontein',xyz(s*1.0,VENUS-.7,Z+.2),9.,.2,'fff0d8',xyz(0,VENUS,Z+.8))
    lamp('Globefontein',xyz(s*AARDE-.5,VENUS-1.0,Z+.12),8.,.2,'fff0d8',xyz(s*AARDE,VENUS,Z+.75))
    lamp('Klein bekken',xyz(s*5.75,KONING+4.7-.5,.24),5.,.14,'e6f0ff',xyz(s*5.75,KONING+4.7,.9))
    lamp('Cascade',xyz(s*(VOET-.75),VENUS-.2,Z+.35),6.,.2,'fff0d8',xyz(s*(VOET+.6),VENUS,Z+.6))
# Lanterns in the garden, on the raised walks, in the park.
for s in (-1,1):
    for d in (-4.,-12.1,-16.9,-24.9):
        lantaarn(s*5.02,d,Z,.7,17.)
    for d in (-4.9,-10.4,-19.2,-24.4):
        lantaarn(s*9.98,d,0.,.78,11.)
    for x,d in ((.84,-29.7),(.84,-43.7),(4.4,-26.95),(8.7,-26.95)):
        lantaarn(s*x,d,.018,.78,13.)
    for d in (-5.,-16.2,-32.,-41.4):
        lantaarn(s*13.05,d,0.,.86,10.)
    lantaarn(s*1.25,-51.2,bodem(s*1.25,-51.2),.86,9.)
    lantaarn(s*7.1,-50.3,bodem(s*7.1,-50.3),.86,9.)
    lamp('Zijtuin',xyz(s*ZIJ,-3.05,1.),12.,.2,'ffc98c')
    lantaarn(s*5.1,13.6,0.,.8,9.)
# The town: stables, needle, church, mill.
for x,d,w,oben_ in ((STAL[0]-1.1,STAL[1],9.,.9),(STAL[0]+1.1,STAL[1],9.,.9),(*NAALD,5.,.8)):
    z = stad.ground(x,d)
    lamp('Stad',xyz(x,d-1.7,z+.25),w,.3,'ffc27e',xyz(x,d,z+oben_))
# None of these lamps may show as a bright disc in the water or in a window.
for ob in bpy.data.objects:
    if ob.type == 'LIGHT' and ob.name.split('.')[0] in ('Paleis','Middendeel','Zuilen','Koningsfontein','Venusfontein','Globefontein','Klein bekken','Cascade','Lantaarn','Zijtuin','Stad'):
        ob.visible_glossy = False
finish()

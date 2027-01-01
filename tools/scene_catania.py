"""Catania. Porta Uzeda, the elephant and Via Etnea stand in one line with the volcano."""
from math import atan2, cos, degrees, hypot, pi, radians, sin
from random import Random

import bpy
import numpy as np
from mathutils import noise

import backdrop as bd
from city_plots import Plots
from civic import saloon, strollers, tricolour, tyre_offset
from country_homes import Frame, finish
from hillside import aim_camera, color, focus, foliage, key, moments


pitch, distance, target = 11.5, 216., 4.2
angle = radians(pitch)
aim_camera(xyz(0.,-distance*cos(angle),target+distance*sin(angle)),pitch,505.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))
lens = bd.Lens()
bd.air(evening='a996b8',day='9dbbe0')


def velo(names, begin, end, strength, tints=('d8b2b6','b3cdec','cfabb6','77628f','26355f')):
    """Scatter light into the streets in proportion to their distance."""
    for name in names:
        tree = material(name).node_tree
        add, link = tree.nodes.new, tree.links.new
        depth = add('ShaderNodeVectorMath')
        depth.operation = 'DOT_PRODUCT'
        depth.inputs[1].default_value = xyz(0.,1.,0.)
        link(add('ShaderNodeNewGeometry').outputs['Position'],depth.inputs[0])
        fade = add('ShaderNodeMapRange')
        fade.inputs['From Min'].default_value = begin
        fade.inputs['From Max'].default_value = end
        fade.inputs['To Max'].default_value = strength
        link(depth.outputs['Value'],fade.inputs[0])
        air = add('ShaderNodeEmission')
        for frame,phase in moments:
            tone = dict(zip(('dawn','day','evening','dusk','night'),tints))[phase]
            key(air.inputs[0],'default_value',color(tone),frame)
        mix = add('ShaderNodeMixShader')
        out = tree.nodes['Material Output'].inputs['Surface']
        link(fade.outputs[0],mix.inputs[0])
        link(out.links[0].from_socket,mix.inputs[1])
        link(air.outputs[0],mix.inputs[2])
        link(mix.outputs[0],out)


for name,tone,shade in (
        ('Calcare','f3e6cf','cdb596'), ('Marmo','fbf5ea','d8cbb9'), ('Granito','6d6665','443f44'), ('Obelisco','c0a596','97806f'),
        ('Basalto','4a4549','2f2b31'), ('Conci','6b6467','4b454a'), ('Basolato','8b8380','676061'), ('Basolato chiaro','b3a9a1','958b85'), ('Piombo','b9b1ad','8f8885'),
        ('Lava','625d62','48434a'), ('Cenere','8c8481','6a6462'), ('Fumo','756d6d','565053'),
        ('Ocra','dba35f','b67d42'), ('Paglia','edcd95','cda46a'), ('Crema','f4e0ba','d5b68a'),
        ('Cipria','dfa189','bb7c64'), ('Pompeiano','b36048','8a4231'), ('Avorio','f1e5d0','cfbd9f'),
        ('Coppo 0','c28f66','946545'), ('Coppo 1','b67a56','87543a'), ('Coppo 2','cf9f74','a37551'),
        ('Coppo 3','a86e50','7c4c37'), ('Coppo 4','d9ae84','ae805b'), ('Coppo 5','bd8463','8f5c44'),
        ('Lastrico','bfa58d','967d6a'), ('Cotto','b57a5f','8b5745'), ('Prato','77893f','51632b'),
        ('Persiana','42604f','2c4238'), ('Legno','6f4a35','4a2f22'), ('Ghiaia','b59f86','8e7a66'),
        ('Rosso 0','d0281f','a01a17'), ('Rosso 1','b8211d','8b1716'), ('Rosso 2','df4a33','ad2c20'),
        ('Tela','f5e9d3','d8cbb3'), ('Tela blu','3f6d93','2c4e6e'), ('Tela verde','4c7a5e','345844'),
        ('Tela gialla','e3b04b','b98630'), ('Corteccia','715b4b','4b3a30')):
    surface(name,tone,.74,texture=(shade,(5.,5.,7.),.012))
surface('Ghisa','2f2d30',.42,.45)
surface('Velo d’acqua','b9d3d6',.12)
surface('Lume','ffce7c',.3,glow=5.4)
surface('Legno dorato','f1ad42',.35,.34)
surface('Incarnato','cd936c',.74)
surface('Cerino','ffe8b1',.3,glow=3.1)
surface('Bronzo','6c6748',.4,.5)
for family,tones in dict(
        Ficus=('1f3420','2b4526','37552b','486733','5d7a3b','748c47','8fa056'),
        Agrume=('26401f','355326','466a2c','5b8036','729241','8ba350','a7b565')).items():
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(12.,13.,15.),.02))
for i,tone in enumerate(('3b5429','4a6530','5a7537','6b8440','7d934a','8f9f55')):
    foliage('Palma %d'%i,tone)

for name,tone,shade in (('Casa 0','f0e2cc','d6c0a4'), ('Casa 1','e4c49c','c49d74'), ('Casa 2','dcae96','bb8770'), ('Tegole','b0745a','8a5542')):
    surface(name,tone,.8,texture=(shade,(9.,9.,9.),.004))
panes = []
for i,(base,shade,tint,gain) in enumerate((
        ('44525f','1c2531','986549',.03), ('4c4643','25212a','c78747',.07), ('3d4a55','20262f','ffc065',.5),
        ('3b3c40','1b1b21','ffb055',1.6), ('544239','281f1e','ef8b35',1.3), ('5f5953','2b2731','ffc06f',2.))):
    panes.append('Vetro %d'%i)
    mat = surface(panes[-1],base,.25,.2,(shade,(12.,12.,2.),.001))
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        light = {'dawn':.4,'day':.01,'evening':.3,'dusk':.86,'night':1.04}[phase]
        key(bs.inputs['Emission Strength'],'default_value',light*gain,frame)
walls = ('Lava','Lava','Cenere','Fumo','Ocra','Ocra','Paglia','Paglia','Crema','Cipria','Avorio','Pompeiano')
coppi = tuple('Coppo %d'%i for i in range(6))
velo((set(walls)-{'Lava'})|set(coppi)|set(panes)|{'Lava','Calcare','Lastrico','Cotto','Conci','Persiana','Basolato','Ghisa','Lume'},14.,58.,.5)
velo(('Casa 0','Casa 1','Casa 2','Tegole'),40.,80.,.27)


# --- Plan ---

plots = Plots()


def shrink(d):
    """Squeeze the city beyond the square, as in a stage perspective."""
    return 1.-.0125*max(0.,d-12.)


def via(d):
    """Centre line of Via Etnea, which the gate and the fountain share."""
    return -4.-.04*(d-12.)


def quota(d):
    """The streets sink away so that the volcano stands clear of the roofs."""
    return -.0026*max(0.,d-18.)**2


def coast(d):
    return float(np.interp(d,(-90.,-62.,-46.,-32.,-18.,-4.,10.,24.,36.,46.,60.),
                           (5.,9.5,13.2,16.2,18.2,19.,19.2,20.4,22.6,25.5,31.)))


# --- Shapes ---

def radial(r, a, z=0.):
    return r*sin(a), -r*cos(a), z


def spoke(f, r, a, z=0.):
    return f.child(*radial(r,a,z),turn=degrees(a))


def turned(f, levels, mat, n=16, *, phase=0., wide=1., closed=False):
    """Stack horizontal rings given as (height, radius)."""
    vs = [(wide*r*sin(phase+i*2*pi/n),-r*cos(phase+i*2*pi/n),z) for z,r in levels for i in range(n)]
    fs = [(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for i in range(n) for j in range(len(levels)-1)]
    if closed:
        fs += [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    f.shape(vs,fs,mat)


def panel(f, x, z, w, h, mat, d=0.):
    """Upright pane standing on height z."""
    f.face([(x-w*.5,d,z),(x+w*.5,d,z),(x+w*.5,d,z+h),(x-w*.5,d,z+h)],mat)


def head(x, z, w, rise, n=8):
    return [(x+.5*w*cos(i*pi/n),z+rise*sin(i*pi/n)) for i in range(n+1)]


def arco(f, x, z, w, h, mat, d=0., n=8):
    """Upright pane with a round head."""
    f.face([(x-w*.5,d,z),(x+w*.5,d,z)]+[(u,d,v) for u,v in head(x,z+h-.5*w,w,.5*w,n)],mat)


def ghiera(f, x, z, w, r, mat, d, n=10):
    """Moulding along the head of an arch whose springing is at z."""
    f.line([(u,d,v) for u,v in head(x,z,w,.5*w,n)],r,mat,n=4)


def varco(f, x, z, w, top, d, depth, mat, n=8, rise=None):
    """The masonry over a round opening, from the springing at z up to top."""
    pts = head(x,z,w,rise or .5*w,n)
    for (a,p),(b,q) in zip(pts,pts[1:]):
        f.prism([(b,q),(a,p),(a,top),(b,top)],d,depth,mat)


def colonna(f, x, d, z, h, r, shaft='Granito', cap='Marmo'):
    f.box(x,d,z+.03*h,2.8*r,2.8*r,.06*h,cap)
    f.tube((x,d,z+.06*h),(x,d,z+.89*h),r,shaft,.86*r,n=9)
    f.tube((x,d,z+.88*h),(x,d,z+.97*h),.9*r,cap,1.5*r,n=8)
    f.box(x,d,z+.98*h,3.1*r,3.1*r,.045*h,cap)


def bugnato(f, x, z, h, w, mat='Calcare', course=.17, d=0.):
    """Rusticated pilaster of alternating long and short blocks."""
    n = max(3,round(h/course))
    for k in range(n):
        f.box(x,d-.035,z+(k+.5)*h/n,w*(1. if k%2 else .68),.09,.8*h/n,mat)


def balcone(f, x, z, w, out=.24, bars=7):
    f.box(x,-.5*out,z,w,out,.045,'Calcare')
    for s in (-1,1):
        f.box(x+.34*s*w,-.3*out,z-.06,.05,.6*out,.1,'Calcare')
        f.box(x+.49*s*w,-.5*out,z+.23,.014,out,.014,'Ghisa')
    f.box(x,-.97*out,z+.23,w,.016,.018,'Ghisa')
    for i in range(bars):
        f.box(x+(i/(bars-1.)-.5)*.97*w,-.97*out,z+.12,.011,.011,.22,'Ghisa')


def finestra(f, x, z, w, h, rng, *, trim='Calcare', crown=None, balcony=False, shutters=False, lit=None):
    e = .15*w
    f.box(x,-.02,z+.5*h,w+2*e,.05,h+2*e,trim)
    panel(f,x,z,w,h,lit or rng.choice(panes),-.049)
    f.box(x,-.052,z+.5*h,.014,.012,h,'Avorio')
    f.box(x,-.052,z+.68*h,w,.012,.014,'Avorio')
    y = z+h+e
    if crown=='timpano':
        f.prism([(x-.5*w-2*e,y),(x+.5*w+2*e,y),(x,y+.3*w)],-.09,.1,trim)
    elif crown=='arco':
        f.prism([(x-.5*w-2*e,y)]+[(a,b) for a,b in reversed(head(x,y,w+3.4*e,.26*w,6))],-.09,.1,trim)
    elif crown:
        f.box(x,-.05,y+.02,w+4*e,.12,.045,trim)
    if shutters:
        for s in (-1,1):
            f.box(x+s*(.5*w+e+.2*w),-.035,z+.5*h,.38*w,.03,h,'Persiana')
    if balcony:
        balcone(f,x,z-.03,w+5*e,bars=max(5,round(w/.055)))


def bottega(f, x, w, h, rng, *, trim='Calcare', cloth=None):
    """Arched shop front with a lit interior, sometimes under a striped awning."""
    r = .62*w
    f.box(x,-.02,.45*h,r+.12,.1,.9*h,trim)
    arco(f,x,.03,r,.8*h,rng.choice(panes[2:]),-.078)
    if cloth:
        a = [(-.5*w,0.),(.5*w,0.)]
        for i in range(6):
            p,q = x+w*(i/6.-.5),x+w*((i+1)/6.-.5)
            t = cloth if i%2 else 'Tela'
            f.face([(p,-.03,.74*h),(p,-.42,.52*h),(q,-.42,.52*h),(q,-.03,.74*h)],t)
            f.face([(p,-.42,.52*h),(p,-.42,.45*h),(q,-.42,.45*h),(q,-.42,.52*h)],t)


def facciata(f, w, levels, n, rng, *, trim='Calcare', door=None, shops=False, shutters=False, balconies=(1,)):
    """Windows, balconies and string courses on the front plane of a frame."""
    step,z = w/n,0.
    cloth = rng.choice(('Rosso 1','Tela blu','Tela verde','Tela gialla'))
    for j,h in enumerate(levels):
        ww,hh = min(.5*step,.42*h),.6*h
        for i in range(n):
            x = (i+.5)*step-.5*w
            if not j and i==door:
                f.box(x,-.025,.44*h,.66*step+.14,.1,.88*h,trim)
                arco(f,x,0.,.6*step,.76*h,'Legno',-.085)
                f.prism([(x-.5*step,.88*h),(x+.5*step,.88*h),(x,.88*h+.18*step)],-.12,.14,trim)
            elif not j and shops:
                bottega(f,x,step,h,rng,trim=trim,cloth=cloth if rng.random()<.55 else None)
            else:
                small = h<.75*levels[0]
                finestra(f,x,z+(.24 if small else .19)*h,ww,(.5*h if small else hh),rng,trim=trim,
                         crown=None if small or not j else rng.choice(('timpano','arco')) if j==1 else True,
                         balcony=j in balconies and not small,shutters=shutters and bool(j))
        z += h
        if j<len(levels)-1:
            f.box(0.,-.02,z,w+.04,.09,.07,trim)
    return z


def falda(f, a, e, run, rise, rng, tones, step=.13):
    """One tiled slope. The eave is 2a wide at depth -run, the ridge 2e wide at depth 0."""
    f.face([(-a,-run,0.),(a,-run,0.)]+([(e,0.,rise),(-e,0.,rise)] if e>.01 else [(0.,0.,rise)]),tones[0])
    n = max(3,round(2.*a/step))
    s = 2.*a/n
    for i in range(n):
        x = -a+(i+.5)*s
        t = 1. if abs(x)<=e else (a-abs(x))/(a-e)
        u,z,k = -run*(1.-t),rise*t,.36*s
        f.shape([(x-k,-run-.02,0.),(x,-run-.02,k),(x+k,-run-.02,0.),(x-k,u,z),(x,u,z+k),(x+k,u,z)],
                [(0,1,4,3),(1,2,5,4),(0,2,1)][:3 if step<.14 else 2],rng.choice(tones))


def tetto(f, w, b, rise, rng, *, hipped=True, over=.09, step=.13, gable='Crema'):
    """Pale, sun-bleached Sicilian tiles over a rectangle centred on the frame."""
    if w<b:
        return tetto(f.child(turn=90.),b,w,rise,rng,hipped=hipped,over=over,step=step,gable=gable)
    a,c = .5*w+over,.5*b+over
    e = max(.03*a,a-.95*c) if hipped else a
    k = rng.randrange(6)
    tones = ('Coppo %d'%k,'Coppo %d'%k,'Coppo %d'%((k+1)%6),'Coppo %d'%((k+5)%6))
    for turn in (0.,180.):
        falda(f.child(turn=turn),a,e,c,rise,rng,tones,step)
        if hipped:
            falda(f.child(e if turn else -e,turn=90. if turn else -90.),c,0.,a-e,rise,rng,tones,step)
        else:
            s = 1 if turn else -1
            f.face([(s*(a-over),-c,0.),(s*(a-over),c,0.),(s*(a-over),0.,rise)],gable)
    f.tube((-e,0.,rise+.015),(e,0.,rise+.015),.045,tones[2],n=5)


def cupola(f, r, drum, rng, *, skin='Cenere', stone='Calcare', n=24, windows=8, rise=1.08, lantern=.7, wide=1.,
           columns=True):
    """Drum, ribbed shell and lantern, standing on the origin of the frame."""
    top = drum+.13*r
    turned(f,((0.,1.06*r),(.1*drum,1.06*r),(.1*drum,r),(drum,r),(drum+.02*r,1.1*r),(top,1.13*r),(top,.99*r)),
           stone,n,wide=wide)
    for i in range(windows):
        a = (i+.5)*2*pi/windows
        g = f.child(wide*1.004*r*sin(a),-1.004*r*cos(a),0.,degrees(atan2(sin(a)/wide,cos(a))))
        arco(g,0.,.22*drum,.4*r,.62*drum,rng.choice(panes[2:]),-.03*r)
        ghiera(g,0.,.84*drum-.2*r,.46*r,.03*r,stone,-.03*r,8)
        if columns:
            for s in (-1,1):
                g.tube((.33*s*r,-.03*r,.1*drum),(.33*s*r,-.03*r,.97*drum),.05*r,stone,n=6)
    shell = [(top+rise*r*sin(i*.5*pi/9.),.98*r*cos(i*.5*pi/9.)) for i in range(9)]
    turned(f,shell,skin,n,wide=wide)
    for i in range(windows):
        a = i*2*pi/windows
        f.line([(wide*(q+.012)*sin(a),-(q+.012)*cos(a),z) for z,q in shell],.035*r,stone,n=4)
    z,q = shell[-1]
    h = lantern*r
    turned(f,((z-.06*r,1.5*q),(z+.05*h,1.5*q),(z+.05*h,1.05*q),(z+.8*h,1.*q),(z+.85*h,1.4*q),(z+.95*h,1.4*q),
              (z+1.2*h,.7*q),(z+1.42*h,.1*q),(z+1.8*h,.03*q)),stone,10)
    for i in range(6):
        panel(spoke(f,1.05*q,(i+.5)*pi/3),0.,z+.14*h,.5*q,.6*h,'Vetro 5',-.02*r)
    f.lump(0.,0.,z+1.5*h,.13*q+.012,.13*q+.012,.13*q+.012,'Bronzo',n=6)
    return z+1.8*h


def statua(f, x, d, z, h, mat='Marmo'):
    f.tube((x,d,z),(x,d,z+.6*h),.17*h,mat,.11*h,n=6)
    f.tube((x,d,z+.58*h),(x,d,z+.82*h),.15*h,mat,.06*h,n=6)
    f.lump(x,d,z+.91*h,.07*h,.07*h,.09*h,mat,n=6)
    f.tube((x+.1*h,d,z+.74*h),(x+.21*h,d-.12*h,z+.62*h),.04*h,mat,n=4)


# --- Landmarks ---

duomo = 2.75,1.2,-32.


def cattedrale():
    group('02  •  Cattedrale di Sant’Agata')
    rng = Random(251)
    f = Frame('Sant’Agata',duomo[0],duomo[1],0.,duomo[2])
    m,cross = 'Marmo',7.4
    for i in range(4):
        f.box(0.,-.35,.045+.09*i,8.9-.34*i,2.9-.34*i,.09,m)
    # First order: six Roman columns, two saints beside the door.
    f.box(0.,.25,1.66,7.3,.5,2.6,m)
    f.box(0.,-.04,1.66,4.1,.3,2.6,m)
    for x,d in ((-3.3,-.24),(-1.8,-.42),(-.92,-.42),(.92,-.42),(1.8,-.42),(3.3,-.24)):
        f.box(x,d,.56,.4,.4,.4,m)
        colonna(f,x,d,.76,1.8,.125)
        f.box(x,d,2.72,.42,.42,.34,m)
    for x in (-1.36,1.36):
        arco(f,x,.66,.5,1.3,'Cenere',-.2)
        f.box(x,-.33,.6,.34,.3,.5,m)
        statua(f,x,-.34,.85,.9)
        f.box(x,-.36,2.94,1.5,.56,.1,m)
    arco(f,0.,.36,.94,1.78,'Legno',-.2)
    arco(f,0.,.36,.6,1.2,'Vetro 5',-.215)
    ghiera(f,0.,1.67,1.02,.05,m,-.22)
    f.prism([(-.7,2.24),(.7,2.24),(0.,2.52)],-.34,.2,m)
    for x in (-2.55,2.55):
        f.box(x,-.03,1.05,.86,.12,1.36,'Calcare')
        panel(f,x,.36,.6,1.18,'Legno',-.095)
        f.prism([(x-.52,1.74),(x+.52,1.74),(x,1.98)],-.14,.18,m)
    f.box(0.,-.02,2.72,7.44,.66,.3,m)
    f.box(0.,-.05,2.93,7.7,.84,.085,m)
    # Second order with the great window and two ovals.
    f.box(0.,.3,3.98,5.7,.5,2.06,m)
    f.box(0.,.02,3.1,5.8,.6,.26,m)
    f.box(0.,.03,3.98,3.7,.3,2.06,m)
    for x in (-2.58,-1.74,-.9,.9,1.74,2.58):
        out = -.03 if abs(x)>2. else -.2
        colonna(f,x,out,3.22,1.42,.095)
        f.box(x,out,4.78,.32,.34,.28,m)
    for x in (-1.32,1.32):
        f.face([(x+.21*sin(i*pi/8),-.13,3.98+.33*cos(i*pi/8)) for i in range(16)],'Vetro 4')
        f.line([(x+.24*sin(i*pi/8),-.14,3.98+.36*cos(i*pi/8)) for i in range(17)],.035,'Calcare',n=4)
    arco(f,0.,3.34,.72,1.02,'Vetro 3',-.13)
    for s in (-1,1):
        colonna(f,s*.5,-.2,3.24,.86,.055)
    f.prism([(-.66,4.42)]+[(a,b) for a,b in reversed(head(0.,4.42,1.32,.27))],-.3,.2,m)
    f.box(0.,.02,4.79,5.8,.6,.24,m)
    f.box(0.,-.01,4.97,6.05,.78,.08,m)
    for s in (-1,1):
        curl = [(2.8,2.97),(3.6,2.97),(3.6,3.22),(3.36,3.34),(3.12,3.62),(2.96,4.02),(2.9,4.46),(2.8,4.56)]
        f.prism([(s*x,z) for x,z in curl][::s],.1,.32,m)
        f.box(s*3.45,-.02,3.1,.36,.36,.26,m)
        statua(f,s*3.45,-.02,3.22,.78)
    # White attic, tympanum and the saint between her angels.
    f.box(0.,.2,5.62,3.4,.46,1.22,m)
    for x in (-1.5,-.72,.72,1.5):
        f.box(x,-.06,5.62,.2,.12,1.22,m)
        f.box(x,-.08,6.2,.3,.18,.09,m)
    arco(f,0.,5.1,.62,.98,'Cenere',-.045)
    ghiera(f,0.,5.77,.7,.04,m,-.06)
    statua(f,0.,-.1,5.12,.78)
    f.box(0.,.16,6.3,3.6,.64,.13,m)
    f.prism([(-1.86,6.36),(1.86,6.36),(0.,6.98)],-.14,.56,m)
    f.prism([(-1.3,6.44),(1.3,6.44),(0.,6.86)],-.16,.03,'Calcare')
    for s in (-1,1):
        curl = [(1.7,5.01),(2.62,5.01),(2.6,5.22),(2.3,5.3),(2.02,5.55),(1.84,5.98),(1.7,6.1)]
        f.prism([(s*x,z) for x,z in curl][::s],.02,.3,m)
        turned(f.child(s*2.62,.1,5.01),((0.,.1),(.12,.07),(.2,.15),(.36,.16),(.42,.06),(.6,.01)),m,8)
        statua(f,s*.98,.1,6.62,.44)
    f.box(0.,.12,7.2,.05,.05,.52,'Bronzo')
    f.box(0.,.12,7.3,.26,.05,.05,'Bronzo')
    for s in (-1,1):
        for x,d in ((4.62,-1.62),(4.62,.2),(3.1,-2.02)):
            f.box(s*x,d,.3,.34,.34,.62,m)
            statua(f,s*x,d,.6,.74)
        f.box(s*4.62,-.7,.2,.09,1.6,.3,m)
        f.box(s*3.86,-1.84,.2,1.3,.09,.3,m)
        for i in range(8):
            f.box(s*4.62,-1.4+.18*i,.48,.018,.018,.3,'Ghisa')
            f.box(s*(3.3+.14*i),-1.84,.48,.018,.018,.3,'Ghisa')
        f.box(s*4.62,-.7,.64,.03,1.6,.025,'Ghisa')
        f.box(s*3.86,-1.84,.64,1.3,.03,.025,'Ghisa')
    # Nave and aisles.
    g = f.child(name='Sant’Agata • navate')
    g.box(0.,3.1,1.45,6.9,5.3,2.9,'Avorio')
    g.box(0.,3.1,2.35,3.4,5.3,4.7,'Avorio')
    for s in (-1,1):
        wall = g.child(s*3.45,3.1,0.,90.*s)
        for i in range(4):
            x = (i-1.5)*1.28
            finestra(wall,x,1.5,.42,.78,rng,crown='timpano')
            wall.box(x-.64,-.05,1.4,.24,.14,2.8,'Calcare')
        wall.box(0.,-.04,2.86,5.4,.16,.12,'Calcare')
        wall.box(0.,-.03,.2,5.4,.1,.4,'Conci')
        falda(g.child(s*1.7,3.1,2.94,90.*s),2.7,2.7,1.86,.66,rng,coppi[:3])
        upper = g.child(s*1.7,3.1,0.,90.*s)
        for i in range(4):
            finestra(upper,(i-1.5)*1.28,3.82,.4,.55,rng)
        upper.box(0.,-.04,4.68,5.4,.16,.1,'Calcare')
        falda(g.child(0.,3.1,4.74,90.*s),2.7,2.7,1.84,.72,rng,coppi[:3])
    # Norman transept in lava blocks.
    t = f.child(name='Sant’Agata • transetto')
    t.box(0.,cross,2.35,7.3,3.4,4.7,'Conci')
    for s in (-1,1):
        end = t.child(s*3.65,cross,0.,90.*s)
        for x in (-1.2,-.4,.4,1.2):
            arco(end,x,2.9,.5,1.3,'Lava',-.02)
            ghiera(end,x,3.95,.56,.035,'Calcare',-.03,8)
        arco(end,0.,1.2,.55,1.1,'Vetro 4',-.02)
        end.box(0.,-.05,4.66,3.5,.16,.12,'Calcare')
        end.face([(-1.8,0.,4.72),(1.8,0.,4.72),(0.,0.,5.42)],'Conci')
        front = t.child(s*2.8,cross-1.7)
        for x in (-.55,.05,.65) if s>0 else (-.65,-.05,.55):
            arco(front,x,3.2,.42,1.05,'Lava',-.02)
            ghiera(front,x,4.04,.48,.03,'Calcare',-.03,8)
        front.box(0.,-.05,4.654,1.9,.16,.12,'Calcare')
    for turn in (0.,180.):
        falda(t.child(0.,cross,4.74,turn),3.75,3.75,1.84,.7,rng,coppi[:3])
    # Campanile, set back beside the front.
    b = f.child(-3.45,2.75,name='Sant’Agata • campanile')
    b.box(0.,0.,2.6,1.86,1.86,5.2,'Avorio')
    b.box(0.,0.,5.98,1.66,1.66,1.6,'Avorio')
    for z,w in ((3.3,1.96),(5.2,2.08),(6.82,1.98)):
        b.box(0.,0.,z,w,w,.12,'Calcare')
    for turn in (0.,90.,-90.):
        q = b.child(0.,0.,0.,turn).child(0.,-.93)
        for s in (-1,1):
            q.box(.8*s,-.03,4.25,.2,.1,1.8,'Calcare')
            q.box(.7*s,.09,6.,.22,.12,1.52,'Calcare')
        q.box(0.,-.02,4.3,.98,.08,.98,'Calcare')
        q.face([(.4*sin(i*pi/8),-.07,4.3+.4*cos(i*pi/8)) for i in range(16)],'Marmo')
        q.line([(.42*sin(i*pi/8),-.075,4.3+.42*cos(i*pi/8)) for i in range(17)],.03,'Bronzo',n=4)
        for a,r in ((.6,.3),(-1.9,.22)):
            q.line([(0.,-.085,4.3),(r*sin(a),-.085,4.3+r*cos(a))],.016,'Ghisa',n=4)
        arco(q,0.,5.4,.66,1.2,'Vetro 3',.085)
        ghiera(q,0.,6.27,.74,.04,'Calcare',.07)
    turned(b,((6.88,.72),(7.5,.7),(7.56,.84),(7.66,.84)),'Calcare',8,phase=pi/8)
    for i in range(8):
        arco(spoke(b,.665,i*pi/4),0.,6.96,.28,.46,'Vetro 2',-.01,6)
    turned(b,[(7.66+.62*sin(i*pi/12),.72*cos(i*pi/12)) for i in range(6)]+[(8.3,.1),(8.42,.12),(8.62,.02)],'Cenere',16)
    b.box(0.,0.,8.86,.035,.035,.5,'Bronzo')
    b.box(0.,0.,8.94,.2,.035,.035,'Bronzo')
    # Crossing.
    c = f.child(0.,cross,name='Sant’Agata • cupola')
    c.box(0.,0.,5.1,3.8,3.8,1.2,'Avorio')
    c.box(0.,0.,5.7,3.98,3.98,.12,'Calcare')
    top = cupola(c.child(z=5.74),1.6,1.55,rng,skin='Piombo',stone='Marmo',n=32,windows=8,rise=1.14,lantern=.74)
    c.box(0.,0.,5.74+top+.12,.045,.045,.5,'Bronzo')
    c.box(0.,0.,5.74+top+.2,.26,.045,.045,'Bronzo')


def fontana():
    group('03  •  Fontana dell’Elefante')
    f = Frame('Fontana dell’Elefante',via(-1.5),-1.5,0.,12.)
    for i,r in enumerate((1.62,1.48,1.34)):
        turned(f,((.07*i,r),(.07*i+.07,r),(.07*i+.07,.2)),'Calcare',8,phase=pi/8)
    turned(f,((.2,1.16),(.5,1.2),(.53,1.24),(.58,1.24),(.58,1.08),(.36,1.06)),'Marmo',24)
    # The Ionian coast is outside the upright frame. Give the basin its
    # own water mesh so the elephant also casts a moving reflection.
    bowl = f.child(name='Acqua • Fontana')
    for i in range(24):
        a,b = i*pi/12,(i+1)*pi/12
        bowl.face([radial(.45,a,.536),radial(1.11,a,.536),radial(1.11,b,.536),
                   radial(.45,b,.536)],'Fjord')
    m = 'Marmo'
    f.box(0.,0.,.62,1.36,1.0,.9,m)
    f.box(0.,0.,1.1,1.48,1.12,.09,m)
    f.box(0.,0.,1.42,1.2,.84,.62,m)
    f.box(0.,0.,1.76,1.42,.96,.09,m)
    for s in (-1,1):
        f.prism([(s*x,z) for x,z in ((.58,1.12),(.92,1.12),(.9,1.24),(.7,1.34),(.62,1.62),(.58,1.7))][::s],-.3,.6,m)
        # The rivers Simeto and Amenano recline above the basin.
        f.lump(.62*s,-.5,.74,.3,.17,.17,m,n=7)
        f.tube((.42*s,-.52,.78),(.36*s,-.53,1.08),.11,m,.08,n=6)
        f.lump(.35*s,-.54,1.17,.07,.07,.09,m,n=6)
        f.tube((.86*s,-.52,.72),(1.02*s,-.6,.56),.06,m,n=5)
        f.line([(.62*s,-.645,.769),(.643*s,-.761,.719),(.65*s,-.793,.532)],.017,'Velo d’acqua',n=5)
        f.box(0.,.43*s,1.42,.62,.06,.36,'Calcare')
    e = f.child(z=1.8,name='Elefante')
    e.x,e.d,e.z = e.x*1.22,e.d*1.22,e.z*1.2
    k = 'Basalto'
    e.lump(.04,0.,.68,.6,.34,.37,k,n=14,bands=7)
    for x in (-.32,.4):
        for s in (-1,1):
            e.tube((x,.17*s,0.),(x,.17*s,.62),.125,k,.15,n=8)
    e.lump(-.62,0.,.86,.27,.24,.29,k,n=12,bands=6)
    for s in (-1,1):
        e.face([(-.58,.2*s,1.08),(-.34,.36*s,1.02),(-.28,.38*s,.76),(-.42,.33*s,.58),(-.56,.22*s,.72)],k)
        e.line([(-.8,.12*s,.72),(-.95,.14*s,.66),(-1.08,.13*s,.72)],.032,m,n=6)
    trunk = ((-.8,0.,.86),(-.95,0.,.72),(-1.05,0.,.6),(-1.16,0.,.66),(-1.2,0.,.82),(-1.16,0.,.96))
    for i,(p,q) in enumerate(zip(trunk,trunk[1:])):
        e.tube(p,q,.115-.015*i,k,.1-.015*i,n=8)
    e.line([(.62,0.,.78),(.72,0.,.6),(.7,0.,.4)],.03,k,n=5)
    # Saddle cloth, obelisk and the emblem of the saint.
    e.box(.06,0.,.74,.44,.72,.4,'Calcare')
    e.box(.06,0.,1.06,.5,.46,.12,m)
    e.box(.06,0.,1.16,.34,.34,.12,m)
    e.shape([(.06+s*r,t*r,z) for z,r in ((1.2,.13),(2.62,.082),(2.76,.004)) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],
            [(i+4*j,(i+1)%4+4*j,(i+1)%4+4*j+4,i+4*j+4) for j in (0,1) for i in range(4)],'Obelisco')
    e.lump(.06,0.,2.84,.08,.08,.08,'Bronzo',n=8)
    e.line([(.06+.13*sin(i*pi/6),0.,3.05+.13*cos(i*pi/6)) for i in range(13)],.02,'Bronzo',n=4)
    e.box(.06,0.,3.3,.03,.03,.24,'Bronzo')
    e.box(.06,0.,3.32,.15,.03,.03,'Bronzo')
    f.light('Fontana',(-1.1,-1.5,.25),9.,.2,'ffd9a0',(-.1,0.,1.9))
    f.light('Fontana',(1.2,-1.4,.25),6.,.2,'ffd9a0',(0.,0.,2.4))
    f.light('Obelisco',(-1.2,-2.2,3.2),34.,.15,'ffe6c4',(.1,0.,4.5))


def corpo(f, w, b, levels, wall, *, z=0.):
    """Walls, plinth and crowning cornice of a palace. Returns the eaves height."""
    h = sum(levels)
    f.box(0.,.5*b,.5*h-.2,w,b,h+.4,wall)
    f.box(0.,.5*b,.1,w+.07,b+.07,.24,'Conci')
    f.box(0.,.5*b,h-.03,w+.16,b+.16,.1,'Calcare')
    f.box(0.,.5*b,h+.05,w+.3,b+.3,.07,'Calcare')
    return h+.08


def palazzo_elefanti():
    rng = Random(1732)
    f = Frame('Palazzo degli Elefanti',1.42,12.6)
    w,levels = 7.8,(1.42,1.3,.62)
    h = corpo(f,w,4.6,levels,'Lava')
    facciata(f,w,levels,9,rng,door=4,balconies=(1,))
    for x in (-3.78,-2.6,-1.3,1.3,2.6,3.78):
        bugnato(f,x,.2,h-.35,.3 if abs(x)>3. else .22)
    for s in (-1,1):
        for x in (.42,.66):
            colonna(f,s*x,-.34,.1,1.22,.07)
    f.box(0.,-.24,1.4,1.7,.44,.12,'Marmo')
    balcone(f,0.,1.5,1.7,.46,13)
    f.prism([(-.62,h),(.62,h),(.5,h+.5),(0.,h+.72),(-.5,h+.5)],-.05,.2,'Calcare')
    f.box(0.,-.08,h+.32,.34,.06,.36,'Marmo')
    west = f.child(-.5*w,2.3,0.,-90.)
    facciata(west,4.6,levels,5,rng,shops=True)
    for x in (-2.1,2.1):
        bugnato(west,x,.2,h-.35,.3)
    # Four wings around the arcaded court.
    for x,d,u,v in ((0.,.95,w,1.9),(0.,3.75,w,1.7)):
        tetto(f.child(x,d,h),u,v,.5,rng,hipped=True)
    for s in (-1,1):
        falda(f.child(s*2.95,2.35,h+.42,180. if s<0 else 0.).child(turn=90.),.9,.9,.95,-.4,rng,coppi[2:5])
    for i,tones in enumerate((('2f8f4e','f3efe6','c8322d'),('2b4a9a',),('c8322d','2b4a9a'))):
        x = (i-1)*.42
        f.tube((x,-.44,1.9),(x,-.98,2.62),.014,'Ghisa',n=4)
        tricolour('Bandiera • %d'%i,1.42+x,12.6-.98,2.6,.5,tones,-.35,vertical=i==0)


def porta_uzeda():
    group('04  •  Porta Uzeda e palazzi')
    rng = Random(1695)
    x0,d0 = via(-25.),-25.4
    f = Frame('Porta Uzeda',x0,d0)
    b,m = 4.2,'Calcare'
    for s in (-1,1):
        f.box(1.08*s,.5*b,1.1,.74,b,2.2,m)
        bugnato(f,1.1*s,.1,2.05,.5,'Marmo',.2)
        f.box(1.4675*s,.5*b,1.1,.035,b,2.2,'Lava')
    varco(f,0.,1.28,1.42,2.24,0.,b,m,10)
    ghiera(f,0.,1.28,1.6,.07,'Marmo',-.05,12)
    f.box(0.,-.04,1.98,.3,.16,.42,'Marmo')
    f.box(0.,.5*b,2.28,3.16,b+.16,.12,m)
    f.box(0.,.5*b,2.88,2.9,b,1.12,'Lava')
    for x in (-1.24,-.62,.62,1.24):
        bugnato(f,x,2.36,1.04,.24)
    finestra(f,0.,2.5,.5,.72,rng,crown='arco',balcony=True,lit='Vetro 3')
    for x in (-.93,.93):
        finestra(f,x,2.6,.24,.5,rng,crown=True)
    f.box(0.,.5*b,3.48,3.2,b+.24,.12,m)
    f.prism([(-1.2,3.54),(1.2,3.54),(1.06,3.78),(.7,3.9),(.52,4.18),(0.,4.36),(-.52,4.18),(-.7,3.9),(-1.06,3.78)],.04,.3,m)
    arco(f,0.,3.62,.36,.56,'Lava',.03)
    statua(f,0.,-.02,3.62,.46)
    for s in (-1,1):
        turned(f.child(1.36*s,.16,3.54),((0.,.1),(.16,.07),(.24,.14),(.4,.13),(.5,.02)),'Marmo',8)
    f.box(0.,.5*b+.2,3.56,2.7,b-.5,.06,'Cotto')
    # Matching wings: the Palazzo dei Chierici and the seminary beside it.
    levels = (1.3,1.12,.5)
    for name,x,w,n,door in (('Palazzo dei Chierici',-1.46-1.9,3.8,5,2),('Seminario',1.46+3.7,7.4,9,4)):
        p = f.child(x,.25,name=name)
        h = corpo(p,w,3.9,levels,'Lava')
        facciata(p,w,levels,n,rng,door=door,balconies=(1,))
        step = w/n
        for i in range(n+1):
            if i in (0,n) or i%2==(n+1)//2%2:
                bugnato(p,(i*step-.5*w)*(1.-.24/w),.2,h-.35,.24)
        for s in (-1,1):
            side = p.child(.5*w*s,1.95,0.,90.*s)
            facciata(side,3.9,levels,4,rng,balconies=(1,))
            for u in (-1.8,1.8):
                bugnato(side,u,.2,h-.35,.24)
        if n==5:
            tetto(p.child(0.,1.95,h),w,3.9,.62,rng)
        else:
            # Terrace of the diocesan museum, looking at the cathedral.
            tetto(p.child(-2.1,1.95,h),3.2,3.9,.62,rng)
            terrazza(p.child(1.65,1.95,h),4.1,3.9,rng,awning='Tela',tables=5)


def terrazza(f, w, b, rng, *, awning=None, tables=0, tank=False, wall='Avorio', stair=False):
    """Flat roof with a parapet, and life on it."""
    f.box(0.,0.,.03,w-.1,b-.1,.05,rng.choice(('Lastrico','Cotto')))
    for s in (-1,1):
        f.box(s*(.5*w-.05),0.,.16,.1,b-.2,.32,wall)
        f.box(0.,s*(.5*b-.05),.16,w,.1,.32,wall)
        f.box(s*(.5*w-.05),0.,.34,.14,b-.24,.04,'Calcare')
        f.box(0.,s*(.5*b-.05),.34,w+.04,.14,.04,'Calcare')
    if stair:
        x = (.5*w-.55)*(1 if awning else rng.choice((-1,1)))
        f.box(x,.5*b-.5,.36,.9,.8,.72,wall)
        f.box(x,.5*b-.5,.74,1.,.9,.05,'Calcare')
        panel(f,x,.05,.26,.52,'Legno',.5*b-.915)
    if awning:
        u,v = min(1.7,.62*w),min(1.1,.5*b)
        x,y = -.5*w+.3+.5*u,.5*b-.25-.5*v
        for a in (-.5,.5):
            for c in (-.5,.5):
                f.tube((x+a*u,y+c*v,.05),(x+a*u,y+c*v,.72 if c<0 else .86),.016,'Ghisa',n=4)
        n = 8
        for i in range(n):
            p,q = x+u*(i/n-.5),x+u*((i+1)/n-.5)
            f.face([(p,y-.56*v,.7),(q,y-.56*v,.7),(q,y+.52*v,.87),(p,y+.52*v,.87)],awning if i%2 else 'Tela')
    for i in range(tables):
        x,y = ((i+rng.uniform(.3,.7))/tables-.5)*.8*w,rng.uniform(-.36,.1)*b
        f.tube((x,y,.05),(x,y,.2),.02,'Ghisa',n=4)
        f.tube((x,y,.2),(x,y,.22),.12,'Tela',n=8)
        for a in (0.,2.1,4.2):
            f.box(x+.2*cos(a),y+.2*sin(a),.12,.08,.08,.13,'Legno')
    if not awning and not tables and rng.random()<.6:
        x,y = rng.uniform(-.2,.05)*w,rng.uniform(-.25,.1)*b
        for k in (-.5,.5):
            f.tube((x+k*.5*w,y,.05),(x+k*.5*w,y,.62),.014,'Ghisa',n=4)
        f.tube((x-.25*w,y,.6),(x+.25*w,y,.6),.006,'Ghisa',n=3)
        for i in range(5):
            u = x+(i-2)*.095*w
            drop = (.24,.33,.2,.3,.26)[i]
            panel(f,u,.6-drop,.07*w,drop,rng.choice(('Tela','Marmo','Tela blu','Tela gialla','Cipria')),y)
    if rng.random()<.5:
        x = rng.choice((-1,1))*(.5*w-.3)
        f.tube((x,.5*b-.1,.3),(x,.5*b-.1,1.05),.012,'Ghisa',n=4)
        f.box(x,.5*b-.1,1.02,.3,.012,.012,'Ghisa')
        f.box(x,.5*b-.1,.94,.2,.012,.012,'Ghisa')
    if tank:
        x,y = rng.choice((-1,1))*(.5*w-.4),.5*b-.4
        f.tube((x,y,.1),(x,y,.52),.17,'Lastrico',n=10)
        f.tube((x,y,.52),(x,y,.57),.18,'Tela blu',.03,n=10)
    for i in range(rng.randint(2,5)):
        x,y = rng.choice((-1,1))*(.5*w-.22),rng.uniform(-.4,.4)*b
        f.tube((x,y,.05),(x,y,.17),.055,'Cotto',.075,n=6)
        g = f.child(x,y,.27,name='Crown clusters • vasi')
        first = len(g.parts.faces)
        g.lump(0.,0.,0.,.1,.1,.13,'Agrume %d'%rng.randint(2,5),rng,n=6)
        g.finish_crown(first)


# --- City ---

def casa(f, w, b, floors, s, wall, rng, *, detail=1, flat=None):
    """House of the streets beyond the square. detail 0 is a few pixels wide."""
    h = floors*s
    f.box(0.,0.,.5*h-.5,w,b,h+1.,wall)
    f.box(0.,0.,h-.03*s,w+.12*s,b+.12*s,.1*s,'Calcare')
    for turn,u,v in ((0.,w,b),(90. if f.x.dot(xyz(0.,1.,0.))<0. else -90.,b,w))[:1+(detail>0)]:
        g = f.child(turn=turn)
        n = max(2,round(u/(.86*s)))
        for j in range(floors):
            for i in range(n):
                x = ((i+.5)/n-.5)*u
                if detail:
                    panel(g,x,(j+.18)*s,.52*s,.72*s,'Calcare',-.5*v-.012*s)
                panel(g,x,(j+.24)*s,.36*s,(.6 if j else .7)*s,rng.choice(panes),-.5*v-.024*s)
                if detail>1 and j and not turn and (i+2*j)%3==n%3:
                    balcone(g.child(0.,-.5*v),x,(j+.2)*s,.74*s,.17,5)
    flat = rng.random()<.3 if flat is None else flat
    if flat and detail>1:
        terrazza(f.child(z=h+.02),w,b,rng,wall=wall,tank=rng.random()<.45,tables=rng.choice((0,0,2,3)),
                 awning=rng.choice((None,None,None,None,None,'Tela verde','Tela gialla','Tela')),stair=rng.random()<.6)
    elif flat:
        f.box(0.,0.,h+.04*s,w-.02,b-.02,.06*s,rng.choice(('Lastrico','Cotto')))
        for k in (-1,1):
            f.box(k*(w*.5-.05*s),0.,h+.13*s,.1*s,b-.2*s,.3*s,wall)
            f.box(0.,k*(b*.5-.05*s),h+.13*s,w,.1*s,.3*s,wall)
        if rng.random()<.6:
            f.box(rng.uniform(-.25,.25)*w,.2*b,h+.3*s,.8*s,.7*s,.6*s,wall)
    else:
        rise = rng.uniform(.2,.27)*min(w,b)
        g = f.child(z=h+.02*s)
        if detail>1:
            tetto(g,w,b,rise,rng,hipped=rng.random()<.7,over=.08*s,step=.17,gable=wall)
        else:
            hip(g,w,b,rise,rng.choice(coppi),over=.08*s)
        if rng.random()<.5:
            x = rng.uniform(-.3,.3)*w
            f.box(x,.1*b,h+rise,.16*s,.16*s,.7*s,wall)


def hip(f, w, b, rise, mat, *, over=.05):
    a,c = w*.5+over,b*.5+over
    if a<c:
        return hip(f.child(turn=90.),b,w,rise,mat,over=over)
    e = a-min(.92*c,.96*a)
    f.shape([(-a,-c,0.),(a,-c,0.),(a,c,0.),(-a,c,0.),(-e,0.,rise),(e,0.,rise)],
            [(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],mat)


def chiesa(f, w, rng, wall, *, dome=True, towers=0, skin='Cenere'):
    """Baroque parish church. Its front of width w looks towards the viewer."""
    c = 'Calcare'
    f.box(0.,.95*w,.5*w,.84*w,1.9*w,1.3*w,wall)
    tetto(f.child(0.,.95*w,1.15*w),.84*w,1.9*w,.24*w,rng,hipped=False,over=.04*w,step=.08*w,gable=wall)
    f.box(0.,0.,.52*w,w,.18*w,1.36*w,wall)
    f.box(0.,-.02*w,.72*w,1.05*w,.24*w,.06*w,c)
    for x in (-.45,-.2,.2,.45):
        f.box(x*w,-.09*w,.27*w,.08*w,.06*w,.86*w,c)
        if abs(x)<.4:
            f.box(x*w,-.09*w,.97*w,.07*w,.06*w,.46*w,c)
    f.box(0.,-.02*w,1.2*w,.72*w,.22*w,.05*w,c)
    f.prism([(-.36*w,1.22*w),(.36*w,1.22*w),(0.,1.44*w)],-.1*w,.18*w,c)
    arco(f,0.,0.,.2*w,.46*w,'Legno',-.1*w,6)
    arco(f,0.,.82*w,.17*w,.3*w,'Vetro 4',-.1*w,6)
    for s in ((-1,1) if towers>1 else (1,))[:towers]:
        t = f.child(s*.62*w,.16*w)
        t.box(0.,0.,.85*w,.3*w,.3*w,2.1*w,wall)
        for z in (1.38,1.9):
            t.box(0.,0.,z*w,.36*w,.36*w,.05*w,c)
        for turn in (0.,90.,-90.):
            arco(t.child(turn=turn),0.,1.46*w,.14*w,.34*w,'Vetro 1',-.153*w,6)
        turned(t,((1.92*w,.17*w),(2.06*w,.15*w),(2.18*w,.09*w),(2.34*w,.012*w)),skin,8,phase=pi/8)
    if dome:
        f.box(0.,1.42*w,1.2*w,.84*w,.84*w,.5*w,wall)
        cupola(f.child(0.,1.42*w,1.44*w),.36*w,.3*w,rng,skin=skin,n=16,windows=8,columns=False)


def monumenti():
    """Domes and stages that hold the eye on its way up to the mountain."""
    group('09  •  Cupole della città')
    rng = Random(1702)
    def at(name, x, d, turn=0., size=1.):
        f = Frame(name,x,d,quota(d),turn)
        f.x,f.d,f.z = f.x*size,f.d*size,f.z*size
        return f
    # Oval dome of the Badia, by Vaccarini.
    f = at('Badia di Sant’Agata',-1.05,20.6,2.)
    f.box(0.,1.2,1.7,3.6,2.9,3.8,'Avorio')
    f.box(0.,1.2,3.6,3.8,3.1,.12,'Calcare')
    f.box(0.,1.2,3.8,3.2,2.6,.4,'Avorio')
    cupola(f.child(0.,1.2,3.96),1.08,.72,rng,skin='Lastrico',n=28,windows=10,rise=.98,lantern=.72,wide=1.3)
    # San Nicolò l'Arena, with the giant columns of the front it never got.
    f = at('San Nicolò l’Arena',-7.9,30.2,30.,.8)
    f.box(0.,3.1,1.3,2.5,6.,3.6,'Avorio')
    f.box(0.,3.1,.7,4.2,5.6,2.4,'Paglia')
    tetto(f.child(0.,3.1,3.1),2.5,6.,.6,rng,hipped=False,gable='Avorio')
    for s in (-1,1):
        falda(f.child(1.25*s,3.1,1.92,90.*s),2.8,2.8,.9,.5,rng,coppi[:3])
    f.box(0.,0.,.4,4.6,.6,1.6,'Fumo')
    f.box(0.,.1,1.7,3.,.5,2.6,'Avorio')
    for i,x in enumerate((-1.95,-1.5,-.95,-.6,.6,.95,1.5,1.95)):
        h = (1.55,1.7,1.95,1.9,1.98,1.84,1.72,1.5)[i]
        f.box(x,-.42,.7,.42,.42,1.,'Calcare')
        f.tube((x,-.42,1.2),(x,-.42,1.2+h),.135,'Calcare',.125,n=9)
    arco(f,0.,.2,.6,1.4,'Vetro 4',-.32)
    f.box(0.,4.5,3.3,2.7,2.7,1.1,'Avorio')
    cupola(f.child(0.,4.5,3.84),1.12,.86,rng,skin='Avorio',n=24,windows=8,rise=1.06)
    f.box(-3.4,3.8,.55,2.4,6.6,2.3,'Paglia')
    tetto(f.child(-3.4,3.8,1.72),2.4,6.6,.42,rng,step=.18)
    for name,x,d,w,wall,options in (
            ('San Giuliano',-7.4,21.6,1.75,'Paglia',dict(skin='Cenere')),
            ('San Benedetto',-11.2,19.8,1.55,'Avorio',dict(dome=False,towers=2)),
            ('Collegiata',.2,28.6,1.5,'Crema',dict(dome=False,towers=1)),
            ('San Placido',9.6,19.4,1.6,'Ocra',dict(towers=1)),
            ('Santa Maria dell’Itria',-15.4,-15.6,2.,'Paglia',dict(towers=1)),
            ('San Francesco di Paola',1.7,-66.,2.,'Crema',dict(towers=1,skin='Coppo 5')),
            ('Santa Teresa',5.4,27.6,1.35,'Cipria',dict(towers=1,skin='Coppo 5')),
            ('San Biagio',-2.3,38.4,1.15,'Avorio',dict(dome=False,towers=2)),
            ('Santissimo Sacramento',9.4,38.,1.25,'Paglia',dict(skin='Coppo 5',towers=1)),
            ('San Domenico',-15.4,36.8,1.3,'Fumo',dict(towers=1)),
            ('Santa Maria di Gesù',-10.2,46.4,1.1,'Crema',dict(towers=1,skin='Coppo 1')),
            ('Santuario del Carmine',3.2,46.4,1.05,'Avorio',dict(towers=1))):
        chiesa(at(name,x,d,degrees(atan2(.04+.0125*(x-via(d))/shrink(d),1.))),w,rng,wall,**options)
        plots.reserve(x,d+.95*w,1.7*w,2.5*w,fixed=True)
    # Teatro Massimo Bellini.
    f = at('Teatro Massimo Bellini',14.1,24.4,14.)
    f.box(0.,2.2,1.3,4.4,4.2,3.6,'Crema')
    f.box(0.,.2,1.1,3.2,.9,3.2,'Calcare')
    for j in range(2):
        for i in range(5):
            arco(f,(i-2)*.6,.18+1.18*j,.36,.86,'Vetro 3',-.27)
        for i in range(6):
            f.tube(((i-2.5)*.6,-.32,.05+1.2*j),((i-2.5)*.6,-.32,1.12+1.2*j),.055,'Calcare',n=6)
        f.box(0.,.1,1.2*(j+1),3.44,1.,.1,'Calcare')
    f.prism([(-1.,2.75),(1.,2.75),(.7,3.2),(0.,3.42),(-.7,3.2)],-.2,.4,'Calcare')
    tetto(f.child(0.,2.6,3.12),4.4,3.6,.95,rng)
    f.box(0.,3.2,3.7,2.6,1.6,1.3,'Avorio')
    tetto(f.child(0.,3.2,4.36),2.6,1.6,.4,rng)
    # Sulphur chimneys of Le Ciminiere beside the harbour railway.
    f = at('Le Ciminiere',17.2,33.,17.)
    for i in range(4):
        f.box((i-1.5)*1.25,1.2,.75,1.16,3.4,2.4,'Fumo' if i%2 else 'Pompeiano')
        tetto(f.child((i-1.5)*1.25,1.2,1.96),1.16,3.4,.4,rng,hipped=False,step=.2,gable='Calcare')
        arco(f,(i-1.5)*1.25,.3,.5,1.1,'Vetro 3',-.53)
    for x,d,h in ((-2.2,3.6,4.1),(-.9,3.9,4.7),(.5,3.4,3.7),(1.8,3.8,4.4),(3.1,1.,3.2)):
        turned(f.child(x,d),((-.4,.3),(.7,.27),(h-.3,.15),(h-.28,.2),(h-.1,.2),(h,.16)),'Pompeiano',8)
    for x,d,w,b in ((-1.05,22.,4.4,4.),(-9.,33.,7.4,8.),(14.5,26.6,5.4,5.6),(17.4,35.,6.4,6.)):
        plots.reserve(x,d,w,b,fixed=True)


def citta():
    group('11  •  Città')
    rng = Random(1693)
    lines = (-60.,-53.,-46.,-39.5,-33.,-26.5,-20.,-14.,-7.6,0.,7.6,14.,20.,26.5,33.,39.5,46.,53.,60.)
    d,row = 18.8,0
    while d<58.:
        s = shrink(d)
        f = Frame('Città • %d'%(row//5))
        for a,b in zip(lines,lines[1:]):
            street = (1.15 if a==0. else .42)*s,(1.15 if b==0. else .42)*s
            lo,hi = via(d)+a*s+street[0],via(d)+b*s-street[1]
            n = max(1,round((hi-lo)/(2.5*s)))
            cuts = [lo]+[lo+(hi-lo)*(i+rng.uniform(-.2,.2))/n for i in range(1,n)]+[hi]
            for p,q in zip(cuts,cuts[1:]):
                w,x = q-p-.03*s,.5*(p+q)
                if x>coast(d)-4.2*s or abs(x)>lens.reach(d)+1.:
                    continue
                b = rng.uniform(2.,2.5)*s
                v = d+rng.uniform(-.1,.1)*s
                turn = atan2(.04+.0125*(x-via(d))/s,1.)
                if not plots.fits(x,v,w,b,turn):
                    continue
                floors = rng.choice((2,3,3,3,4,4,5)) if d<42. else rng.choice((3,3,4,5,6,7))
                casa(f.child(x,v,quota(v),degrees(turn)),w,b,floors,rng.uniform(.56,.68)*s,rng.choice(walls),rng,
                     detail=2 if d<24. else 1 if d<40. else 0,flat=d>42. and rng.random()<.75 or None)
        row += 1
        d += (2.6 if row%2 else 3.5)*s


def quai(points, step):
    """Round the corners of a line and divide it into equal steps."""
    p = np.array(points,float)
    for _ in range(3):
        cut = np.empty((2*len(p)-2,2))
        cut[::2],cut[1::2] = .75*p[:-1]+.25*p[1:],.25*p[:-1]+.75*p[1:]
        p = np.vstack((p[:1],cut,p[-1:]))
    run = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(p,axis=0).T))))
    t = np.linspace(0.,run[-1],max(2,round(run[-1]/step))+1)
    return list(zip(np.interp(t,run,p[:,0]).tolist(),np.interp(t,run,p[:,1]).tolist()))


def tratti(f, points, rise=0.):
    """A frame and a length for every section of a line. Its deck lies at the given rise."""
    for (a,b),(c,d) in zip(points,points[1:]):
        g,l = f.child(.5*(a+c),.5*(b+d),quota(.5*(b+d)),degrees(atan2(d-b,c-a))),hypot(c-a,d-b)
        k = shrink(.5*(b+d))
        g.x = g.x+f.z*((quota(d)-quota(b)+rise*(shrink(d)-shrink(b)))/l)
        g.z,g.d = g.z*k,g.d*k
        yield g,l


binario = quai(((-34.,-52.),(-22.,-50.4),(-10.,-48.4),(0.,-45.6),(8.,-41.4),(13.,-35.),(15.,-26.),(15.8,-13.),
                (16.2,1.),(16.9,15.),(18.4,27.),(20.8,39.),(24.2,49.),(29.,58.)),1.42)


def ground():
    group('01  •  Piazza del Duomo')
    grid_mesh('Road bed',90,150,lambda i,j:(lambda d:xyz(-54.+(54.+coast(d))*i/90.,d,quota(d)))(-88.+j),'Basolato')
    grid_mesh('Ionio',64,150,lambda i,j:(lambda d:xyz(coast(d)-.3+.6*i,d,quota(d)-.5))(-88.+j),'Fjord')
    f = Frame('Molo • banchina')
    # Keep the vertical quay between the paving and the water all the way to
    # the back of the grid, where the two surfaces are still half a unit apart.
    shore = [(coast(d),d) for d in range(-86,63,4)]
    for i,(g,l) in enumerate(tratti(f,quai(shore,2.))):
        e = .006*(i%2)
        g.box(0.,-.12,-.72,l+.03,.3+e,1.53,'Conci')
        g.box(0.,-.02,.05+e,l+.04,.44+2.*e,.09,'Calcare')
    f = Frame('Marble tiles • piazza')
    x,d = via(-1.5),-1.5
    def strip(a, b, w, mat='Calcare', z=.014):
        """Pale limestone band laid flush between two points of the plan."""
        l = hypot(b[0]-a[0],b[1]-a[1])
        u,v = (a[1]-b[1])/l*w*.5,(b[0]-a[0])/l*w*.5
        f.face([(p+s*u,q+s*v,quota(q)+z) for (p,q),s in ((a,1),(a,-1),(b,-1),(b,1))],mat)
    n = 20
    for r,w in ((1.95,.16),(3.6,.1),(5.3,.16)):
        for i in range(n):
            f.face([(x+q*sin(a*2*pi/n),d-q*cos(a*2*pi/n),.014) for a,q in ((i,r-.5*w),(i,r+.5*w),(i+1,r+.5*w),(i+1,r-.5*w))],'Calcare')
    for i in range(n):
        a = i*2*pi/n
        for r,q in ((1.95,3.6),(3.6,5.3))[i%2:]:
            strip((x+r*sin(a),d-r*cos(a)),(x+q*sin(a),d-q*cos(a)),.09,z=.017)
    for i in range(-2,3):
        u = x+2.4*i
        for a,b in ((-20.,d-5.4),(d+5.4,12.4)):
            strip((u-.04*(a-d),a),(u-.04*(b-d),b),.09,z=.01)
    # Paler slabs before the street set off the black elephant.
    for i in range(-2,2):
        for a,b in ((4.1,8.55),(8.65,12.3)):
            f.face([(x+2.4*(i+k)-.04*(q-d)+(.07 if not k else -.07),q,.008) for k,q in ((0,a),(1,a),(1,b),(0,b))],'Basolato chiaro')
    for v in (-19.,-15.,-11.,8.6):
        strip((-9.,v),(5.5,v),.09,z=.012)
    for x in np.arange(-8.4,13.,1.3).tolist():
        strip((x,-30.05),(x+.62,-30.05),.07)
    for (a,b),(c,d) in zip(binario[2::2],binario[3::2]):
        l = hypot(c-a,d-b)
        u,v,k = (d-b)/l,(a-c)/l,2.05*shrink(b) if b>-46. else 3.
        if a>-22.:
            strip((a+k*u,b+k*v),(.5*(a+c)+k*u,.5*(b+d)+k*v),.07)
    # Pale pavements lead the eye along Via Etnea.
    cuts = [12.6+1.5*i for i in range(31)]
    for a,b in zip(cuts,cuts[1:]):
        for s in (-1,1):
            f.face([(via(q)+s*r*shrink(q),q,quota(q)+.02) for q,r in ((a,.74),(a,1.14),(b,1.14),(b,.74))],'Lastrico')


def smooth(a, b, x):
    t = min(1.,max(0.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)


def paese(y):
    """The road to Nicolosi, in line with Via Etnea."""
    return -4.16-.05*(3.-y)+.05*sin(4.1*y)


def pigments(name, found, foot):
    """Vertices of a painted range as (u, height over the foot), with their colours."""
    p = found.points.reshape(-1,3)
    a,b = p[:,1]-lens.d,p[:,2]-lens.z
    k = focus/(a*lens.c-b*lens.s)
    paint = bpy.data.objects['Valley • '+name].data.attributes['Tint'].data
    rgba = np.empty(4*len(p),np.float32)
    paint.foreach_get('color',rgba)
    return (p[:,0]*k).tolist(),((a*lens.s+b*lens.c)*k-(.5-foot)*lens.rise).tolist(),paint,rgba.reshape(-1,4)


def etna():
    """The cone, its lower slopes and the plume. All of it belongs to the painted sky."""
    group('15  •  Etna')
    foot = .4585
    crest = ((-34.,1.7),(-26.,2.3),(-20.,2.95),(-15.5,3.55),(-12.,4.1),(-9.6,4.62),(-7.9,5.06),(-6.7,5.42),(-5.95,5.72),
             (-5.5,5.88),(-5.1,5.76),(-4.75,5.7),(-4.4,5.92),(-4.05,6.2),(-3.8,6.16),(-3.45,5.8),(-2.9,5.5),
             (-2.3,5.32),(-1.6,5.34),(-1.,5.2),(.4,4.92),(2.4,4.68),(4.6,4.46),(6.8,4.22),(8.6,3.86),(11.,3.2),
             (13.5,2.46),(16.,1.8),(19.,1.1),(23.,.6),(30.,.3))
    cone = bd.mountains('Etna',crest,110.,foot,haze=.25,sky=.03,rugged=.3,spread=8.5,rock=('5a4e52','3b3338'),
                        cover=('3d5942','5d7148'),treeline=.6,mist=.2,seed=7)
    us,ys,paint,rgba = pigments('Etna',cone,foot)
    white,ash = (np.array(color(c)[:3]) for c in ('fbf9fb','382f36'))
    # Lava since the last snowfall: angle at the summit, start, end and width.
    flows = ((.42,.2,2.9,.1),(1.02,.4,4.,.1),(-.36,.6,2.6,.07),(-.98,.8,3.3,.085),(1.3,1.2,5.,.1),(.06,1.4,2.9,.075))
    for i,(u,y) in enumerate(zip(us,ys)):
        x,h = u+3.95,6.14-y
        grain = noise.fractal((u*2.3,y*3.3,8.3),.8,2.2,4)
        bare = smooth(2.72,3.22,y+.35*grain)
        body = rgba[i,:3]*(1.-bare)+ash*bare*(1.+.5*grain)
        if h<3.6 and abs(x)<14.:
            r,q = hypot(.5*x,h),atan2(.5*x,h+.2)
            ribs = noise.fractal((q*5.2,r*.42,2.2),.8,2.1,5)
            line = 3.5+.62*ribs+.16*grain+.02*abs(x)
            snow = smooth(line-.05,line+.13,y)*(1.-.92*smooth(.32,.54,ribs+.35*grain)*smooth(.5,1.6,r))
            for n,(t,start,end,w) in enumerate(flows):
                bend = t+.17*noise.noise((r*1.1,n*3.7,.5))+.06*noise.noise((r*3.7,n*1.9,2.5))
                edge = w*(.55+.9*(r-start)/(end-start))
                if start<r<end+.5:
                    snow *= 1.-(1.-smooth(.5*edge,edge,abs(q-bend)*r))*smooth(end+.4,end-.3,r)
            snow *= smooth(.09,.2,hypot(x,1.3*(y-6.14)))*smooth(.08,.17,hypot(x+1.12,1.3*(y-5.7)))
            body = body*(1.-snow)+white*snow
        rgba[i,:3] = body
    paint.foreach_set('color',rgba.ravel())
    slopes = bd.hills('Pendici',((-34.,2.2),(-24.,2.75),(-17.,2.9),(-12.5,3.05),(-10.2,3.1),(-9.3,3.5),(-8.85,3.46),(-8.3,3.62),
                        (-7.5,3.16),(-5.2,3.12),(-3.,3.02),(-.4,3.06),(1.2,3.08),(1.85,3.34),(2.5,3.1),(5.,3.),
                        (8.,2.84),(10.6,2.74),(11.2,2.95),(11.9,2.68),(14.5,2.2),(17.,1.6),(20.,.7),(23.,.1),(34.,.0)),
             92.,.47,haze=.3,woods=('46633f','96a25f'),canopy=.05,mist=.12,seed=1669)
    # Vineyards, groves, the dark flow of 1669 and the straight road that Via Etnea becomes.
    us,ys,paint,rgba = pigments('Pendici',slopes,.47)
    grove,straw,flow,road = (np.array(color(c)[:3]) for c in ('38552f','b3a165','463d41','d9cbbb'))
    for i,(u,y) in enumerate(zip(us,ys)):
        a = noise.cell((1.15*u+.5*y,3.6*y,.5))
        body = rgba[i,:3]
        body = body*(1.-.55*abs(a))+(grove if a<.15 else straw)*.55*abs(a)
        k = .8*smooth(.0,.12,.16+.42*(3.5-y)+.3*noise.noise((u*2.1,y*2.3,6.))-abs(u+9.3+.55*(3.5-y)))
        body = body*(1.-k)+flow*k
        k = smooth(.085,.03,abs(u-paese(y)))
        rgba[i,:3] = body*(1.-k)+road*k
    paint.foreach_set('color',rgba.ravel())
    rng = Random(1669)
    towns = Frame('Valley • paesi')
    def cottage(u, t):
        x,d,z = slopes.slope(u,t)
        w,h = rng.uniform(.12,.26),rng.uniform(.1,.17)
        towns.box(x,d-.05,z+.5*h-.08,w,.2,h+.16,rng.choice(('Casa 0','Casa 1','Casa 2')))
        towns.shape([(x-.58*w,d-.18,z+h),(x+.58*w,d-.18,z+h),(x+.4*w,d+.05,z+h+.06),(x-.4*w,d+.05,z+h+.06)],[(0,1,2,3)],'Tegole')
        if rng.random()<.55:
            panel(towns,x+rng.uniform(-.25,.25)*w,z+.25*h,.045,.06,'Vetro 5',d-.155)
    for u,count in ((-16.,20),(-12.4,24),(-10.6,16),(-6.6,34),(-1.6,30),(.5,18),(3.9,34),(6.7,26),(9.4,24),(12.9,18)):
        for _ in range(count):
            cottage(u+rng.gauss(0.,.5),min(.4,abs(rng.gauss(.09,.07))))
    for i in range(44):
        t = .03+.012*i
        y = 3.05-3.9*t
        cottage(paese(y)+(.17+.1*rng.random())*(1 if i%2 else -1),t)
    bd.mountains('Aspromonte',((-34.,.0),(15.,.0),(17.,.5),(19.,.95),(21.,1.5),(22.6,1.62),(25.,1.3),(28.,.9),(34.,.5)),
                 150.,.446,haze=.74,sky=.3,rugged=.5,treeline=2.,mist=.1,seed=4)
    pennacchio(foot)


def pennacchio(foot):
    """Plume of the summit craters, drifting out over the Ionian Sea in billows with a lit and a shaded side."""
    nx,ny,depth = 260,48,116.
    s,t = np.meshgrid(np.linspace(0.,1.,nx+1)**1.8,np.linspace(-1.,1.,ny+1),indexing='ij')
    w = .1+2.5*s**.74
    cx,cy = -4.+21.*s**1.25,6.02+2.7*(1.-(1.-s)**4)+1.6*s
    u,y = cx-.35*w*t,cy+w*t
    along = np.cumsum(np.hypot(np.gradient(cx,axis=0),np.gradient(cy,axis=0))/w,axis=0)
    bend = .3*np.sin(1.7*along+2.*t)+.2*np.sin(3.1*along-1.3*t+1.)
    def billows(f, seed, warp=.25):
        """Domes in cells of 1/f half widths, so that they swell with the plume."""
        p,q = f*(along+warp*bend),f*(t+warp*bend)
        return 1.-np.array([noise.voronoi((a,b,seed))[0][0]**2 for a,b in zip(p.flat,q.flat)]).reshape(s.shape)
    puff = (billows(.95,4.35)+.42*billows(2.2,5.6)+.16*billows(5.,8.4))/1.58
    (us,ut),(ys,yt),(hs,ht) = (np.gradient(v) for v in (u,y,w*(.62*np.sqrt(1.-t*t)+.72*puff)))
    det = us*yt-ut*ys
    gu,gy = (hs*yt-ht*ys)/det,(ht*us-hs*ut)/det
    def lit(x, z, front):
        v = (front-gu*x-gy*z)/np.sqrt((1.+gu*gu+gy*gy)*(x*x+z*z+front*front))
        v = np.clip((v-.1)/.85,0.,1.)
        return (1.-.35*s)*v*v*(3.-2.*v)+.21*s
    body = np.clip((1.25*(1.-np.abs(t)**1.7)+1.15*(billows(.62,9.2,.4)-.86)+1.1*(puff-.78))/(.16+.75*s**.8),0.,1.)
    layers = dict(Density=body*body*(3.-2.*body)*np.clip(s/.01,0.,1.)*(1.-s**1.3)**1.4*.97,
                  Low=lit(-.8,-.35,.45),High=lit(-.35,.85,.5),Heat=np.exp(-30.*s))
    mat = surface('Pennacchio','d9cbd0',.9)
    nt = mat.node_tree
    new,link = nt.nodes.new,nt.links.new
    def attribute(label):
        node = new('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    side,tone,red,glow,clear,mix = (new('ShaderNode'+k) for k in ('MixRGB','MixRGB','MixRGB','Emission','BsdfTransparent','MixShader'))
    red.blend_type = 'ADD'
    for frame,phase in moments:
        shade,sun,ember,power = dict(dawn=('7d7196','ffcdb4','2a0c04',1.5),day=('7e8fac','ffffff','000000',2.3),
                                     evening=('8c7798','ffe3c4','000000',1.95),dusk=('51486f','d8948c','6a2410',1.15),
                                     night=('1d2747','54567c','b03a1a',1.06))[phase]
        key(side.inputs[0],'default_value',float(phase=='day'),frame)
        for slot,shown in ((tone.inputs[1],shade),(tone.inputs[2],sun),(red.inputs[2],ember)):
            key(slot,'default_value',color(shown),frame)
        key(glow.inputs[1],'default_value',power,frame)
    link(attribute('Low'),side.inputs[1])
    link(attribute('High'),side.inputs[2])
    link(side.outputs[0],tone.inputs[0])
    link(attribute('Heat'),red.inputs[0])
    link(tone.outputs[0],red.inputs[1])
    link(red.outputs[0],glow.inputs[0])
    link(attribute('Density'),mix.inputs[0])
    link(clear.outputs[0],mix.inputs[1])
    link(glow.outputs[0],mix.inputs[2])
    link(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    x,z = lens.at(u,foot-y/lens.rise,depth)
    n = ny+1
    ob = mesh('Valley • pennacchio',[xyz(a,depth,b) for a,b in zip(x.ravel().tolist(),z.ravel().tolist())],
              [(i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1) for i in range(nx) for j in range(ny)],mat,True)
    for label,values in layers.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',values.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    # The vents only show once the light is gone.
    ember = surface('Braci','6d5964',.8)
    bs = ember.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color('ff3a10')
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',dict(night=2.6,dusk=1.3,evening=0.,dawn=.4,day=0.)[phase],frame)
    b = Frame('Valley • braci')
    def lens_point(u, y):
        x,z = lens.at(u,foot-y/lens.rise,100.)
        return x,100.,z
    for run in (((-4.12,6.13),(-3.98,6.08),(-3.84,6.11)),((-3.92,6.06),(-3.82,5.84),(-3.76,5.6),(-3.63,5.4)),
                ((-5.12,5.7),(-5.02,5.67))):
        for i,((p,q),(r,t)) in enumerate(zip(run,run[1:])):
            w = .035-.005*i
            b.face([lens_point(p-w,q-.4*w),lens_point(r-w,t-.4*w),lens_point(r+w,t+.4*w),lens_point(p+w,q+.4*w)],'Braci')


# --- Quarters around the square ---

def lane(d):
    """The fish market starts in the corner of the square and runs down to the Marina."""
    return float(np.interp(d,(-44.,-30.,-16.,-9.,-5.),(-11.6,-10.4,-9.7,-8.3,-7.2)))


def ombrellone(f, r, h, mat):
    f.tube((0.,0.,0.),(0.,0.,h),.02,'Legno',n=4)
    turned(f,((h-.36*r,r),(h-.27*r,.97*r),(h,.03)),mat,8,phase=pi/8)


def banco(f, w, rng):
    """Market stall: crates of fish on ice, or fruit."""
    f.box(0.,0.,.14,w,.4,.28,rng.choice(('Tela','Legno','Tela blu')))
    f.box(0.,-.03,.3,w+.05,.48,.05,'Calcare' if rng.random()<.6 else 'Legno')
    n = max(2,round(w/.2))
    for i in range(n):
        for y in (-.13,.09):
            f.box((i+.5)*w/n-.5*w,y,.35,.82*w/n,.17,.06,
                  rng.choice(('Marmo','Marmo','Cenere','Tela gialla','Rosso 2','Tela verde','Coppo 2')))


def pescheria():
    group('05  •  Pescheria')
    rng = Random(1615)
    stalls,cloth = Frame('Pescheria • banchi'),Frame('Pescheria • ombrelloni')
    d = -6.3
    while d>-33.:
        for s in (-1,1) if d<-10.5 else (-2.2,-1,1,2.2):
            if rng.random()<.1:
                continue
            x,y,a = lane(d)+.82*s+rng.uniform(-.1,.1),d+rng.uniform(-.2,.2),rng.uniform(-8.,8.)
            banco(stalls.child(x,y,0.,90.*(1 if s<0 else -1)+a),rng.uniform(.7,.95),rng)
            ombrellone(cloth.child(x,y),rng.uniform(.52,.66),rng.uniform(.86,1.04),
                       'Tela' if rng.random()<.1 else 'Rosso %d'%rng.randrange(3))
            if rng.random()<.45:
                stalls.lump(x-.3*s/abs(s),y,.72,.035,.035,.045,'Lume',n=6)
        d -= rng.uniform(1.12,1.36)
    for d in (-8.4,-14.5,-21.,-27.5):
        stalls.light('Pescheria',(lane(d),d,1.12),70.,.12,'ffb466')
    # Marble Amenano pours a sheet of water at the head of the market.
    f = Frame('Fontana dell’Amenano',-5.1,-7.6,0.,24.)
    m = 'Marmo'
    f.box(0.,0.,.1,1.5,.9,.24,'Calcare')
    f.box(0.,.08,.42,1.1,.56,.5,m)
    f.lump(0.,-.12,.68,.52,.32,.1,m,n=12)
    for (d,z),(q,y) in zip(((-.3,.74),(-.42,.7),(-.47,.5)),((-.42,.7),(-.47,.5),(-.48,.2))):
        f.face([(-.38,q,y),(.38,q,y),(.38,d,z),(-.38,d,z)],'Velo d’acqua')
    f.box(0.,.12,.82,.4,.3,.34,m)
    statua(f,0.,.1,.96,.8)
    f.tube((.12,.1,1.5),(.34,.02,1.72),.05,m,.1,n=6)
    # Cafe tables along the sunny edge of the square.
    tables = Frame('Caffè della piazza')
    for x,d in ((-7.5,-.9),(-6.5,.4),(-5.9,1.9),(-7.1,2.3),(-8.5,8.6),(-7.4,10.),(-6.2,9.2),(-9.5,10.2)):
        ombrellone(tables.child(x,d),.56,.82,'Tela' if d>0. else 'Tela gialla')
        for i in range(4):
            u,v = x+.34*cos(i*1.57+.4),d+.34*sin(i*1.57+.4)
            tables.box(u,v,.08,.1,.1,.16,'Legno')
        tables.tube((x,d,.02),(x,d,.24),.16,'Tela',n=8)


def ponente():
    """Palaces on the west side. Via Garibaldi parts them, so the low sun reaches the elephant."""
    rng = Random(1768)
    for name,x,d,turn,w,b,levels,n,wall,door,shops in (
            ('Palazzo Sammartino',-7.8,12.4,2.,4.3,4.2,(1.34,1.16,.56),5,'Ocra',2,False),
            ('Casa Asmundo',-12.2,12.8,2.,4.1,4.,(1.2,1.05),4,'Cipria',None,True),
            ('Palazzo Marletta',-9.4,1.6,58.,5.8,4.2,(1.22,1.08,.5),6,'Fumo',None,True)):
        f = Frame(name,x,d,0.,turn)
        h = corpo(f,w,b,levels,wall)
        facciata(f,w,levels,n,rng,door=door,shops=shops,shutters=wall=='Cipria')
        side = f.child(-.5*w if turn>9. else .5*w,.5*b,0.,-90. if turn>9. else 90.)
        facciata(side,b,levels,4,rng,shops=shops,balconies=())
        for s in (-1,1):
            bugnato(f,s*(.5*w-.14),.2,h-.33,.26)
        tetto(f.child(0.,.5*b,h),w,b,.68,rng)
        plots.reserve(x-.5*b*sin(radians(turn)),d+.5*b*cos(radians(turn)),w+.3,b+.3,radians(turn),fixed=True)


def palazzo_biscari():
    """The richest private palace of the city, with its terrace towards the sea."""
    rng = Random(1763)
    f = Frame('Palazzo Biscari',12.5,10.6,0.,-8.)
    h = corpo(f,4.2,5.6,(.95,1.3),'Lava')
    f.box(.31,2.5,.36,4.82,6.22,1.12,'Lava')
    f.box(.31,2.5,.94,4.96,6.36,.08,'Calcare')
    for g,w,n in ((f.child(.31,-.61),4.82,6),(f.child(2.72,2.5,0.,90.),6.22,8)):
        facciata(g,w,(.92,),n,rng,door=n//2,balconies=())
        for i in range(2*n):
            g.box(((i+.5)/n/2.-.5)*w,.05,1.07,.05,.05,.2,'Marmo')
        g.box(0.,.05,1.18,w,.08,.04,'Marmo')
    for g,w,n in ((f.child(z=.96),4.2,5),(f.child(2.1,2.8,.96,90.),5.6,7)):
        facciata(g,w,(1.3,),n,rng,balconies=())
        for i in range(n+1):
            bugnato(g,(i/n-.5)*(w-.16),.04,1.16,.16,'Marmo',.14)
    tetto(f.child(0.,2.8,h),4.2,5.6,.72,rng)
    plots.reserve(12.9,13.4,5.2,6.4,radians(-8.),fixed=True)


def rione(name, seed, origin, turn, span, rows, keep, *, flat=.28, detail=2):
    """Rows of town houses on a turned grid. keep(x, d) bounds the quarter."""
    rng = Random(seed)
    f = Frame(name)
    c,s = cos(radians(turn)),sin(radians(turn))
    for v in rows:
        u = span[0]+rng.uniform(0.,1.)
        while u<span[1]:
            w,b = rng.uniform(1.8,3.1),rng.uniform(2.,2.5)
            x,d = origin[0]+(u+.5*w)*c-v*s,origin[1]+(u+.5*w)*s+v*c
            if keep(x,d) and plots.reserve(x,d,w,b,radians(turn)):
                casa(f.child(x,d,quota(d),turn),w,b,rng.choice((2,2,3,3,3,4) if not -65.<d<-35. else (1,2,2,2)),rng.uniform(.6,.74),rng.choice(walls),rng,
                     detail=detail,flat=rng.random()<flat)
            u += w+.03+(.95 if rng.random()<.24 else 0.)


def rioni():
    group('10  •  Rioni')
    plots.reserve(-2.,-6.,16.6,34.,fixed=True)
    plots.reserve(8.,-2.,5.,9.,fixed=True)
    plots.reserve(0.,-36.5,19.,17.,fixed=True)
    for d in range(-44,-4,2):
        plots.reserve(lane(d),d,3.1,2.4,fixed=True)
    for (a,b),(c,d) in zip(binario,binario[1:]):
        plots.reserve(.5*(a+c),.5*(b+d),2.8,2.8,fixed=True)
    plots.reserve(-18.6,-30.6,9.8,11.6,fixed=True)
    rione('Rione • Garibaldi',1768,(-9.6,-4.1),22.8,(-31.,4.),
          [3.05+2.55*i+.95*(i//2) for i in range(9)]+[-3.05-2.55*i-.95*(i//2) for i in range(16)],
          lambda x,d:-lens.reach(d)-1.<x<-8. and -46.<d<17.)
    rione('Rione • Civita',1693,(9.2,-6.),-6.,(-2.,9.),[-24.5+2.55*i+.95*(i//2) for i in range(14)],
          lambda x,d:8.<x<coast(d)-4. and -33.<d<17.2)
    rione('Tetti • Marina',1861,(-12.,-61.),4.,(-22.,28.),[2.6-2.5*i-.85*(i//2) for i in range(8)],
          lambda x,d:-lens.reach(d)-1.<x<coast(d)-3.4 and d>-82.,flat=.45)


def archi():
    """Railway viaduct of the Marina, in lava stone, with the evening train."""
    group('07  •  Archi della Marina')
    top = 1.66
    f,wire = Frame('Archi della Marina'),Frame('Archi della Marina • linea')
    for i,(g,l) in enumerate(tratti(f,binario,top)):
        g.box(-.5*l,0.,.5*top-.2,.4,1.52,top+.4,'Conci')
        varco(g,0.,.74,l-.38,top,-.7,1.4,'Conci',6,rise=.5)
        if binario[i][1]<8.:
            g.line([(x,-.715,z) for x,z in head(0.,.74,l-.36,.52,6)],.04,'Calcare',n=4)
        # Every other section is a hair larger, or the overlaps at the joints would share a plane.
        e = .006*(i%2)
        g.box(0.,0.,top+.03+.5*e,l+.04,1.66+e,.1,'Calcare')
        g.box(0.,0.,top+.1+e,l+.04,1.3,.06,'Ghiaia')
        for s in (-1,1):
            g.box(0.,.76*s,top+.2,l+.04,.1+e,.26,'Conci')
            g.box(0.,.76*s,top+.345+e,l+.05,.15+2.*e,.035,'Calcare')
            g.box(0.,.15*s,top+.155+.5*e,l+.02,.025+e,.05,'Ghisa')
        for k in range(3 if binario[i][1]<20. else 0):
            g.box((k-1)*l/3.,0.,top+.135,.09,.5,.03,'Legno')
        if not i%4:
            g.tube((0.,.62,top+.1),(0.,.62,top+1.25),.026,'Ghisa',n=5)
            g.tube((0.,.62,top+1.2),(0.,-.05,top+1.2),.014,'Ghisa',n=4)
    for z in (1.02,1.19):
        wire.line([(x,d,quota(d)+(top+z)*shrink(d)) for x,d in binario[2::4]],.007,'Ghisa',n=3)
    train = Frame('Archi della Marina • treno')
    cars = 4
    for c in range(cars):
        a,b = binario[29+2*c],binario[31+2*c]
        l = hypot(b[0]-a[0],b[1]-a[1])
        g = train.child(.5*(a[0]+b[0]),.5*(a[1]+b[1]),top+.16,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        g.box(0.,0.,.09,l-.3,.44,.1,'Ghisa')
        g.prism([(x-.5*l+.06,z) for x,z in ((0.,.13),(l-.12,.13),(l-.12,.5),(l-.2,.62),(.08,.62),(0.,.5))],-.27,.54,'Avorio')
        g.box(0.,0.,.19,l-.1,.555,.1,'Tela blu')
        g.box(0.,0.,.64,l-.7,.4,.05,'Cenere')
        for s in (-1,1):
            for i in range(7):
                panel(g,(i-3)*(l-.3)/7.,.31,.26,.19,'Vetro 5' if i%3 else 'Vetro 3',s*.277)
        if c in (0,cars-1):
            s = 1 if c else -1
            g.box(s*(.5*l-.06),0.,.42,.05,.42,.2,'Vetro 0')
            g.box(s*(.5*l-.045),0.,.24,.05,.3,.06,'Lume')


def castello():
    """Castello Ursino, the lava keep of Frederick II."""
    group('08  •  Castello Ursino')
    rng = Random(1239)
    f = Frame('Castello Ursino',-18.6,-29.5,0.,14.)
    turned(f.child(turn=45.),((.0,6.),(.05,6.)),'Prato',4,closed=True)
    w,h = 5.4,2.35
    for turn in (0.,90.,180.,270.):
        g = f.child(turn=turn)
        g.box(0.,-.5*w+.55,.5*h-.2,w-1.2,1.1,h+.4,'Conci')
        falda(g.child(0.,-.5*w+1.,h+.02),.5*w-.05,.5*w-1.,.95,.22,rng,coppi[1:4],.16)
        g.box(0.,-.5*w-.02,h,w-1.2,.08,.07,'Calcare')
        g.box(0.,-.5*w+1.06,.5*h+.1,w-(2.1 if turn%180. else 2.3),.1,h+.3,'Conci')
        for x in (-1.5,-.75,.75,1.5):
            finestra(g.child(0.,-.5*w),x,1.35,.24,.42,rng,crown=None)
        if turn in (0.,270.):
            turned(g.child(0.,-.5*w),((-.3,.62),(h+.35,.58),(h+.35,.05)),'Conci',12)
        t = g.child(-.5*w,-.5*w)
        turned(t,((-.3,1.12),(h+.78,1.04),(h+.8,1.12),(h+.92,1.12),(h+.92,.92),(h+.8,.92),(h+.8,.02)),'Conci',18)
        for a in (-.9,.2):
            arco(spoke(t,1.06,a),0.,1.4,.14,.34,'Vetro 1',-.03,5)
    arco(f.child(.0,-.5*w),0.,.0,.6,1.05,'Legno',-.64)
    f.light('Castello',(-2.4,-6.3,1.3),80.,.3,'ffc07a',(-1.,-2.7,2.1))
    f.light('Castello',(3.,-6.,1.3),70.,.3,'ffc07a',(1.8,-2.7,2.))


def villa_pacini():
    group('06  •  Villa Pacini')
    f = Frame('Villa Pacini')
    for x0,x1,d0,d1 in ((-8.6,-3.7,-43.,-37.9),(-8.6,-3.7,-37.,-32.8),(-.5,3.7,-41.6,-37.6),(-.5,3.7,-36.7,-32.8),
                        (4.6,9.4,-38.8,-36.),(4.6,10.6,-35.1,-32.8)):
        x,d,w,b = .5*(x0+x1),.5*(d0+d1),x1-x0,d1-d0
        f.box(x,d,.03,w+.16,b+.16,.1,'Calcare')
        f.box(x,d,.055,w,b,.12,'Prato')
    f.tube((1.6,-37.15,0.),(1.6,-37.15,.12),.8,'Calcare',n=16)
    f.box(1.6,-37.15,.4,.44,.44,.6,'Marmo')
    statua(f,1.6,-37.15,.7,.72)
    # Kiosk of the Marina.
    k = f.child(-6.2,-37.45)
    turned(k,((0.,.74),(.12,.74),(.12,.6),(.66,.6),(.68,.9),(.74,.9),(.92,.52),(1.12,.1),(1.26,.02)),'Persiana',8)
    for i in range(8):
        panel(spoke(k,.6,i*pi/4+pi/8),0.,.26,.34,.32,'Vetro 5',.03)


def gozzo(f, l, paint, rng, *, sail=False):
    """Open fishing boat with the high painted prow of the Ionian coast."""
    sections = []
    for t,w,keel,rim in ((-.5,.12,.06,.21),(-.38,.17,.0,.16),(-.1,.2,-.02,.13),(.2,.17,-.01,.16),(.4,.08,.04,.24),(.5,.012,.12,.33)):
        sections.append([(t*l,y*w*l,z*l) for y,z in ((-1.,rim),(-.8,.5*(rim+keel)),(0.,keel),(.8,.5*(rim+keel)),(1.,rim))])
    vs = [p for s in sections for p in s]
    for k,mat in ((0,'Tela'),(1,paint),(2,paint),(3,'Tela')):
        f.shape(vs,[(5*i+k,5*i+5+k,5*i+6+k,5*i+1+k) for i in range(5)],mat)
    f.face([sections[0][k] for k in range(5)],paint)
    f.shape([(x,.86*y,z-.03*l) for s in sections for x,y,z in (s[0],s[4])],
            [(2*i,2*i+2,2*i+3,2*i+1) for i in range(5)],rng.choice(('Legno','Legno','Tela blu','Tela verde','Coppo 2')))
    if sail:
        f.tube((.05*l,0.,.1*l),(.05*l,0.,1.5*l),.012,'Legno',n=4)
        f.face([(.03*l,.0,.22*l),(-.42*l,.05*l,.24*l),(.03*l,0.,1.42*l)],'Tela')
        f.face([(.08*l,.0,.24*l),(.46*l,-.03*l,.3*l),(.07*l,0.,1.25*l)],'Tela')
    elif rng.random()<.6:
        f.box(-.12*l,0.,.24*l,.24*l,.2*l,.2*l,'Avorio')
        f.box(-.12*l,0.,.355*l,.29*l,.25*l,.03*l,paint)
        f.tube((-.02*l,0.,.3*l),(-.02*l,0.,.75*l),.01,'Ghisa',n=4)


def porto():
    """Fishing harbour, ferry and mole along the strip of sea."""
    group('12  •  Porto')
    rng = Random(1601)
    f = Frame('Porto • barche')
    paints = ('Tela blu','Tela blu','Rosso 1','Tela verde','Tela gialla','Avorio')
    for d in np.arange(-79.,-14.,1.42).tolist():
        if rng.random()<.8:
            x = coast(d)+rng.uniform(.8,1.1)
            gozzo(f.child(x,d,quota(d)-.52,rng.uniform(-22.,22.)),rng.uniform(1.05,1.9),rng.choice(paints),rng)
    for x,d,turn in ((17.4,-54.,120.),(20.4,-37.,70.),(16.6,-66.,40.),(23.6,22.,150.),(26.3,33.,30.),(29.5,42.,160.)):
        gozzo(f.child(x,d,quota(d)-.52,turn),1.6,rng.choice(paints[:4]),rng,sail=d>-40.)
    g = Frame('Porto • molo')
    g.box(21.25,-9.6,-.4,4.7,1.1,.8,'Conci')
    g.box(21.25,-9.6,.03,4.8,1.2,.07,'Calcare')
    g.box(21.3,-10.06,.17,4.6,.16,.24,'Conci')
    g.box(21.3,-10.06,.31,4.66,.24,.05,'Calcare')
    for i in range(34):
        x = 19.3+4.6*(i%26)/25.+rng.uniform(-.1,.1) if i<26 else 23.85+rng.uniform(-.1,.2)
        d = -10.35-rng.uniform(0.,.3) if i<26 else -10.2+1.2*(i-26)/7.
        g.lump(x,d,-.5+rng.uniform(-.04,.12),rng.uniform(.15,.25),rng.uniform(.14,.22),rng.uniform(.13,.2),'Lava',rng,n=5,bands=3)
    for x in (19.9,21.2,22.2):
        turned(g.child(x,-9.3,.06),((0.,.05),(.1,.05),(.1,.08),(.15,.08)),'Ghisa',7,closed=True)
    t = g.child(23.05,-9.6,.06)
    turned(t,((0.,.5),(.3,.5),(.3,.34),(1.9,.22),(1.92,.36),(2.02,.36),(2.02,.2)),'Avorio',12)
    turned(t,((.8,.302),(1.2,.27)),'Rosso 1',12)
    turned(t,((2.02,.17),(2.3,.17)),'Lume',8)
    turned(t,((2.3,.25),(2.42,.14),(2.52,.02)),'Rosso 1',10)
    # Overnight ferry to Naples, stern to the mole.
    s = g.child(21.2,4.4,-.55,80.)
    hull = [(-3.3,.8,0.),(-3.3,.88,.95),(1.8,.88,.95),(2.8,.56,1.02),(3.7,.02,1.14),(3.2,.02,0.),(1.8,.74,0.)]
    s.shape([(x,k*y,z) for k in (-1,1) for x,y,z in hull],[(0,6,2,1),(6,5,4,3,2),(8,9,13,7),(9,10,11,12,13),(0,1,8,7)],'Tela blu')
    s.shape([(x,k*y*1.01,z) for k in (-1,1) for x,y,z in ((-3.31,.88,.82),(1.8,.88,.82),(1.8,.88,.97),(-3.31,.88,.97))],
            [(0,1,2,3),(4,7,6,5),(0,3,7,4)],'Marmo')
    s.shape([(x,k*y,.96) for k in (-1,1) for x,y,z in hull[1:5]],[(0,1,5,4),(1,2,6,5),(2,3,7,6)],'Lastrico')
    panel(s.child(-3.32,0.,0.,-90.),0.,.2,1.1,.56,'Cenere')
    for x,z,l,w in ((-.5,1.15,5.,1.6),(-.45,1.47,4.4,1.46),(-.1,1.79,3.3,1.3)):
        s.box(x,0.,z,l,w,.3,'Marmo')
        s.box(x,0.,z+.16,l+.24,w+.14,.03,'Avorio')
        for k in (-1,1):
            for i in range(int(l/.26)):
                panel(s.child(x,k*(.5*w+.006),0.,0. if k<0 else 180.),(i+.5)*.26-.5*l,z-.07,.15,.12,'Vetro 5' if i%4 else 'Vetro 3')
        for i in range(5):
            panel(s.child(x-.5*l-.006,0.,0.,-90.),(i-2)*.26,z-.07,.15,.12,'Vetro 5')
    for k in (-1,1):
        for i in range(3):
            s.lump(-1.5+1.1*i,k*.76,1.78,.3,.1,.1,'Tela gialla',n=8)
    s.box(1.5,0.,2.08,.5,1.4,.28,'Marmo')
    s.box(1.76,0.,2.1,.03,1.2,.13,'Vetro 0')
    s.prism([(-1.7,1.96),(-.9,1.96),(-1.04,2.56),(-1.6,2.56)],-.22,.44,'Rosso 1')
    s.box(-1.3,0.,2.6,.6,.46,.09,'Ghisa')
    s.tube((1.1,0.,1.95),(1.1,0.,2.9),.025,'Marmo',n=5)


# --- Planting, people and light ---

def palma(x, d, h, rng, *, row='giardino', z=None):
    f = Frame('Palme • fusti',x,d,quota(d) if z is None else z,rng.uniform(0.,360.))
    lean = rng.uniform(-.1,.1)*h
    f.tube((0.,0.,-.05),(.4*lean,0.,.5*h),.046*h,'Corteccia',.032*h,n=7)
    f.tube((.4*lean,0.,.5*h),(lean,0.,h),.032*h,'Corteccia',.028*h,n=7)
    f.lump(lean,0.,h,.06*h,.06*h,.08*h,'Corteccia',rng,n=6)
    crown = f.child(lean,0.,h,name='Crown clusters • palme '+row)
    first = len(crown.parts.faces)
    for i in range(17):
        a,v = i*2.39996,i/16.
        reach = h*rng.uniform(.36,.47)*(1.-.28*v)
        mat = 'Palma %d'%min(5,int(3.4*v)+rng.randint(0,2))
        prev = None
        for j in range(6):
            t = j/5.
            r,z = reach*t*(1.-.12*t),reach*((.55+.75*v)*t-(1.25-.62*v)*t*t)
            w = reach*(.02+.17*sin(pi*min(1.,.1+.93*t)))
            strip = [(r*cos(a)-s*w*sin(a),r*sin(a)+s*w*cos(a),z-.32*abs(s)*w) for s in (-1,0,1)]
            if prev:
                for k in (0,1):
                    crown.face([prev[k],strip[k],strip[k+1],prev[k+1]],mat)
            prev = strip
    crown.finish_crown(first)


def albero(x, d, h, r, rng, family='Agrume', *, row='piazza', sprays=5):
    """Broad evergreen crown on a short trunk. Skipped where a wall is in the way."""
    if any(True for _ in plots.walls(x,d,.62*r)):
        return
    z = quota(d)
    f = Frame('Alberi • tronchi',x,d,z)
    f.tube((0.,0.,-.05),(0.,0.,h-.7*r),.055*h,'Corteccia',.036*h,n=6)
    g = f.child(name='Crown clusters • '+row)
    first = len(g.parts.faces)
    for i in range(sprays):
        a = i*2.39996+x
        q = 0. if not i else .5*r
        if sprays>6:
            q = .74*r*(i/sprays)**.5
            g.spray(q*cos(a),q*sin(a),h-.05*r-.72*q*q/r+rng.uniform(-.12,.12)*r,.42*r,.42*r,.36*r,
                    '%s %d'%(family,rng.randint(2,4)),rng)
        else:
            g.spray(q*cos(a),q*sin(a),h-(.45 if i else .1)*r+rng.uniform(-.1,.1)*r,.62*r,.62*r,.5*r,
                    '%s %d'%(family,rng.randint(2,4)),rng)
        if i<7:
            f.tube((0.,0.,h-.95*r),(q*cos(a),q*sin(a),h-.5*r),.026*h,'Corteccia',.012*h,n=4)
    g.finish_crown(first)


def verde():
    group('13  •  Verde')
    rng = Random(1865)
    for x,d,h in ((-4.6,-34.2,2.5),(.1,-34.2,2.4),(-4.9,-39.4,2.6),(.3,-39.2,2.5),(-7.9,-34.,2.2),(3.3,-33.6,2.3),
                  (5.4,-37.6,2.4),(8.9,-34.1,2.2),(-8.1,-41.8,2.3),(3.2,-40.8,2.2)):
        palma(x,d,h,rng,z=.1)
    for x,d,h,r in ((-6.3,-35.,2.2,1.35),(-6.1,-40.6,2.3,1.4),(1.9,-35.1,2.,1.15),
                    (6.8,-34.,2.1,1.25),(7.9,-37.1,2.,1.2),(1.6,-39.6,1.7,1.)):
        albero(x,d,h,r,rng,'Ficus',row='Villa Pacini',sprays=20)
    for x in (-7.2,-5.4,1.,2.9,4.8,6.7,8.4):
        albero(x,-28.1+rng.uniform(-.1,.1),1.15,.52,rng,row='via Dusmet',sprays=4)
    # Garden of the cathedral and the square behind its apses.
    for x,d,h in ((8.5,-1.4,2.),(9.6,.4,2.2),(-1.2,5.6,1.7),(-.2,7.2,1.9)):
        palma(x,d,h,rng,row='duomo')
    for x,d in ((10.4,-2.6),(11.4,-.5),(12.,1.8),(12.6,4.),(13.2,6.2),(9.4,-4.4),(7.7,-6.6)):
        albero(x,d,1.35,.66,rng,row='duomo')
    for d in range(-74,14,7):
        if abs(d+9)>4:
            palma(coast(d)-.95,float(d),rng.uniform(1.7,2.1),rng,row='molo')
    for a in range(0,360,45):
        if a not in (45,90):
            palma(-18.6+4.9*cos(radians(a)),-29.5+4.4*sin(radians(a)),rng.uniform(1.5,1.9),rng,row='castello')
    # Trees in the courtyards and along the streets, wherever the houses leave room.
    n = 0
    for _ in range(5200):
        d = rng.uniform(-78.,55.)
        x = rng.uniform(-1.,1.)*lens.reach(d)
        s = shrink(d)
        if x>coast(d)-1.5*s or abs(x-via(d))<1.7*s or -31.<d<12. and -11.<x<9. or -57.<d<-31. or n>150:
            continue
        r = rng.uniform(.36,.62)*s
        if plots.fits(x,d,1.5*r,1.5*r):
            plots.reserve(x,d,1.5*r,1.5*r)
            if rng.random()<.2:
                palma(x,d,rng.uniform(1.8,2.4)*s,rng,row='cortili %d'%int((d+80.)//22.))
            else:
                albero(x,d,2.3*r,r,rng,rng.choice(('Agrume','Agrume','Ficus')),row='cortili %d'%int((d+80.)//22.),
                       sprays=3 if d>16. else 4)
            n += 1
    # Villa Bellini rises beside Via Etnea with its bandstand.
    for i in range(22):
        a,q = i*2.39996,.66*(i+.5)**.5
        x,d = -9.4+.74*q*cos(a),41.4+.9*q*sin(a)
        if i%5==2:
            palma(x,d,1.5,rng,row='Villa Bellini',z=quota(d)+.35)
        elif i:
            albero(x,d,1.15+.1*(i%3),.5,rng,'Ficus' if i%2 else 'Agrume',row='Villa Bellini',sprays=4)


def lampione(f, h, *, arms=2, watts=0.):
    """Cast-iron street lamp. Most only glow, a few light the ground."""
    turned(f,((0.,.075*h),(.09*h,.07*h),(.12*h,.035*h),(.3*h,.026*h),(.31*h,.036*h),(.33*h,.022*h),(.9*h,.015*h)),'Ghisa',7)
    for i in range(arms):
        x = 0. if arms==1 else .15*h*cos(i*2*pi/arms)
        y = 0. if arms==1 else .15*h*sin(i*2*pi/arms)
        if arms>1:
            f.line([(0.,0.,.74*h),(.7*x,.7*y,.79*h),(x,y,.87*h)],.011*h,'Ghisa',n=4)
        g = f.child(x,y,.88*h)
        turned(g,((0.,.03*h),(.11*h,.052*h)),'Lume',6)
        turned(g,((.11*h,.066*h),(.15*h,.022*h),(.18*h,.004*h)),'Ghisa',6)
    if watts:
        f.light('Lampione',(0.,0.,1.02*h),watts,.12*h,'ffb866')


def luci():
    group('14  •  Luci e gente')
    f = Frame('Lampioni')
    for x,d,w in ((-6.2,-3.6,180.),(-.9,-5.6,180.),(-6.4,6.4,150.),(-.3,9.6,150.),
                  (3.8,-6.8,165.),(8.3,-6.8,135.),(-5.9,-11.8,0.),(2.6,-12.4,120.)):
        lampione(f.child(x,d),1.5,arms=4,watts=w)
    d,i = 18.2,1
    while d<56.:
        s = shrink(d)
        for k in (-1,1):
            lampione(f.child(via(d)+.94*k*s,d,quota(d)),1.05*s,arms=1,watts=80.*s*s if i<8 and (i+k)%4 in (1,2) else 0.)
        d += 3.3*s
        i += 1
    for i,x in enumerate((-10.,-6.6,-3.7,-1.2,2.,5.,8.,11.)):
        lampione(f.child(x,-31.6),1.4,watts=140. if i%2 else 0.)
    for i,d in enumerate(range(-76,18,6)):
        lampione(f.child(coast(d)-.6,float(d)),1.35,arms=1,watts=120. if i%2 else 0.)
    for i,(x,d) in enumerate(((-13.,-7.4),(-17.,-9.1),(-12.6,-1.6),(-12.4,-50.8),(-4.6,-53.),
                              (3.4,-51.6),(-1.2,-57.4),(-9.8,-63.),(4.4,-65.4),(-6.,-70.6))):
        lampione(f.child(x,d),1.3,arms=1,watts=110.)
    # Floodlights on the white front, the dome and the gate.
    c = Frame('Sant’Agata',duomo[0],duomo[1],0.,duomo[2])
    for x,z,w in ((-2.9,3.2,30.),(0.,4.4,42.),(2.9,3.2,30.)):
        c.light('Facciata',(x,-3.4,.3),w,.35,'ffe1b4',(.8*x,0.,z))
    for x in (-3.4,3.4):
        c.light('Cupola',(x,4.6,4.9),26.,.3,'ffdcab',(.2*x,7.4,7.6))
    c.light('Campanile',(-5.4,1.2,2.2),12.,.25,'ffdcab',(-3.45,2.75,5.8))
    c.light('Fianco',(6.6,2.4,.3),14.,.3,'ffd19a',(3.4,4.,2.4))
    p = Frame('Porta Uzeda',via(-25.),-25.4)
    for x in (-2.4,2.4):
        p.light('Porta Uzeda',(x,-2.4,.2),13.,.25,'ffd9a4',(.3*x,0.,2.6))
    p.light('Fornice',(0.,2.2,1.6),5.,.15,'ffbf78')
    e = Frame('Palazzo degli Elefanti',1.42,12.6)
    for x in (-3.,.4):
        e.light('Palazzo degli Elefanti',(x,-1.9,.2),11.,.25,'ffd9a4',(x+.4,0.,2.2))
    for x,d,z,tx,td,tz,w in ((-2.2,18.8,3.9,-1.1,21.4,5.2,7.),(-6.4,27.4,.6,-7.9,30.4,2.6,14.),(-7.6,30.6,3.1,-9.6,33.4,4.2,8.),
                             (13.,22.2,.2,14.,24.4,2.2,12.)):
        f.light('Cupole',(x,d,z+quota(d)),w,.25,'ffd9a4',(tx,td,tz+quota(td)))


def candelora(f, cloth, flowers, order):
    """A guild's gilded wooden tower, borne on two poles through Piazza del Duomo."""
    oro = 'Legno dorato'
    for s in (-1,1):
        f.tube((s*.254,-.69,.361),(s*.254,.69,.361),.031,'Legno',n=5)
        for j in (-1,0,1):
            g = f.child(.365*s,.482*j)
            for t in (-1,1):
                g.tube((.044*t,.057*t*s,.017),(.043*t,0.,.2),.027,'Basalto',n=4)
                g.tube((.07*t,0.,.323),(.087*t,.073,.274),.024,cloth,n=4)
            g.tube((0.,0.,.177),(0.,0.,.358),.074,cloth,.092,n=6)
            g.lump(0.,0.,.41,.055,.052,.071,'Incarnato',n=5,bands=2)
            g.tube((0.,0.,.43),(0.,.01,.471),.061,'Tela',.04,n=6)
    f.box(0.,0.,.438,.639,.661,.126,oro)
    f.box(0.,0.,.54,.53,.56,.117,cloth)
    turned(f,((.573,.24),(.614,.35),(.653,.367),(.677,.292)),oro,8,phase=pi/8)
    # A tiny figure in each niche, framed by carved columns and a scalloped crown.
    turned(f,((.649,.189),(1.103,.181)),cloth,6,closed=True)
    for i in range(6):
        g = f.child(turn=i*60.)
        g.tube((0.,-.286,.656),(0.,-.268,1.095),.03,oro,.024,n=5)
        g.tube((0.,-.268,.968),(0.,-.268,1.092),.027,oro,.061,n=5)
        h = f.child(turn=i*60.+30.)
        h.tube((0.,-.214,.69),(0.,-.211,.912),.062,'Marmo',.034,n=5)
        h.lump(0.,-.209,.946,.036,.038,.044,oro,n=5,bands=2)
        g.tube((0.,-.289,1.156),(0.,-.4,1.35),.024,oro,.015,n=4)
        g.tube((0.,-.4,1.329),(0.,-.4,1.448),.033,'Cerino',.021,n=5)
        g.lump(0.,-.4,1.471,.026,.026,.051,'Lume',n=5,bands=2)
    turned(f,((1.053,.252),(1.091,.341),(1.183,.315),(1.25,.175),(1.364,.097)),oro,8)
    h = 1.53+order*.106
    turned(f,((1.29,.108),(h,.093),(h+.097,.162)),cloth,8)
    turned(f,((h,.119),(h+.086,.202),(h+.122,.204),(h+.179,.06)),oro,8)
    for i in range(10):
        a = i*pi/5
        f.lump(*radial(.204,a,h+.116+.052*sin(a*3)),.083,.072,.092,
               flowers if i%3 else 'Tela',n=5,bands=2)
    f.tube((0.,0.,h+.12),(0.,0.,h+.327),.059,'Tela',.046,n=6)
    f.lump(0.,0.,h+.372,.055,.055,.11,'Lume',n=6,bands=3)
    f.light('Candelora',(0.,-.531,1.316),7.,.13,'ffb769')


def festa():
    group('15  •  Festa di Sant’Agata')
    for i,(x,d,c,m) in enumerate(corteo):
        candelora(Frame('Candelore',x,d,.021,19.+5.*i),c,m,(1,2,0)[i])
    # Small rosettes and two sweeps of light recede down Via Etnea.
    arches = Frame('Luminarie')
    for d in (14.7,19.4,23.8,28.,32.,35.8,39.4,42.8):
        g = arches.child(via(d),d,quota(d),2.29)
        k = shrink(d)
        g.x,g.d,g.z = g.x*k,g.d*k,g.z*k
        for s in (-1,1):
            g.tube((s*1.043,0.,.01),(s*1.043,0.,2.365),.017,'Ghisa',n=4)
            for j in range(8):
                u = (j+.48)/8
                g.lump(s*(.196+.853*u),0.,2.297-.282*sin(u*pi),.024,.029,.034,'Lume',n=4,bands=2)
            g.line([(s*(.192+.854*j/8),0.,2.315-.28*sin(j*pi/8)) for j in range(9)],.011,'Tela gialla',n=3)
        for i in range(8):
            a = i*pi/4
            g.tube((.054*sin(a),0.,2.29+.054*cos(a)),(.211*sin(a),0.,2.29+.211*cos(a)),
                   .033,'Cerino' if i%2 else 'Lume',.019,n=4)
        g.lump(0.,0.,2.29,.074,.06,.074,'Rosso 0',n=6,bands=2)


corteo = ((-1.91,2.31,'Tela blu','Rosso 2'),(-.437,-1.87,'Rosso 1','Tela gialla'),
          (1.63,-5.06,'Tela verde','Rosso 0'))


def gente():
    rng = Random(208)
    palette = ('b84a3a','e2d4bb','3d5670','c89a4b','6b7f5a','8a4a5c','f0ece2','2f3f55','a9b7c4','d6795a')
    def crowd(label, n, place, scale, big=3):
        groups = []
        while len(groups)<n:
            x,d = place()
            if x is not None:
                groups.append((x,d,quota(d)+.01,rng.randint(1,big)))
        strollers(label,rng.randint(1,999),groups,palette,scale,ground=lambda x,d,z:quota(d)+.01)
    def square():
        x,d = rng.uniform(-6.6,4.),rng.uniform(-13.,10.5)
        clear = hypot(x-via(-1.5),d+1.5)>1.95 and (x-duomo[0])*.53+(d-duomo[1])*.848<-2.1 or d>6.5 and x<-.6
        clear = clear and all(hypot(x-u,d-v)>1.1 for u,v,_,_ in corteo)
        return (x,d) if clear else (None,None)
    crowd('Gente • piazza',34,square,.4)
    crowd('Gente • sagrato',7,lambda:(lambda u:(duomo[0]+u*.848-1.05,duomo[1]-u*.53-1.72))(rng.uniform(-3.6,3.6)),.4,2)
    crowd('Gente • pescheria',26,lambda:(lambda d:(lane(d)+rng.uniform(-.32,.32),d))(rng.uniform(-34.,-5.)),.4,2)
    for i,(a,b) in enumerate(((12.8,20.),(20.,29.),(29.,41.))):
        crowd('Gente • via Etnea %d'%i,(16,15,12)[i],
              lambda:(lambda d:(via(d)+rng.uniform(-.95,.95)*shrink(d),d))(rng.uniform(a,b)),.4*shrink(.5*(a+b)))
    crowd('Gente • Marina',16,lambda:(rng.uniform(-9.,10.),rng.choice((-31.7,-27.6,-44.4))+rng.uniform(-.3,.3)),.4)
    crowd('Gente • molo',12,lambda:(lambda d:(coast(d)-rng.uniform(1.,2.),d))(rng.uniform(-70.,12.)),.4,2)


def traffico():
    for i,(x,d,turn,paint,taxi) in enumerate((
            (-6.8,-29.6,0.,'b7342c',False),(-3.9,-30.5,pi,'e9e4d8',True),(.6,-29.6,0.,'2f4a63',False),(4.4,-30.5,pi,'c9ccd0',False),
            (7.4,-29.6,0.,'e0b04a',False),(12.6,-28.4,.5,'3e5c4a',False),(-2.,-52.6,.15,'f0ece4',True),(6.9,-49.6,.5,'8c2f2a',False),
            (12.4,-43.,1.05,'41618a',False),(16.6,-24.,1.5,'ddd8cc',False),(-13.6,-36.6,.35,'cfd3d6',False),(-13.8,-38.3,.35,'8c2f2a',False),
            (-11.7,-36.5,.35,'35506b',False),(-11.8,-38.2,.35,'e0b04a',False),(17.6,-4.4,1.57,'b7342c',False),(17.8,9.4,1.55,'2e3b46',False))):
        saloon('Auto • %d'%i,x,d,.01-tyre_offset(.92),.92,turn,paint,taxi=taxi)


plots.reserve(5.1,5.,9.2,11.2,radians(-32.),fixed=True)
plots.reserve(1.42,15.,8.4,5.4,fixed=True)
plots.reserve(-9.4,41.4,5.6,6.6,fixed=True)
ground()
cattedrale()
fontana()
porta_uzeda()
palazzo_elefanti()
palazzo_biscari()
ponente()
pescheria()
villa_pacini()
archi()
castello()
monumenti()
rioni()
citta()
porto()
verde()
luci()
festa()
gente()
traffico()
etna()
finish()

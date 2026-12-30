"""Fuenlabrada. The fountain of the stairs on its roundabout, looking east (bearing 95 degrees).

The evening sun stands on the right. The lens covers 13 degrees and the picture about 80, so the town is squeezed. From left to right
in their true order: the arts centre Tomás y Valiente (52 degrees, 1.3 km), the Cerro de los Ángeles with its monument (76, 10.6 km),
the fairground (90, 2.5 km), San Esteban (107, 1.2 km) and the railway station (118, 460 m).
The fountain follows a short description: three stepped forms of unequal size on two triangular concrete beams and rectangular piers,
people on them, a pebble path between lawns and sheets of water. San Esteban shows its west front, as the choir lies in the east.
Free are the height, turn, steps, tones, flower beds and lights of the fountain, the shape of the arts centre, the station and the wheel,
the side on which the church tower stands, the avenue, the market, the court, the park with its almond trees and the gypsum hills.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles, city_parts, city_paving
from civic import lathe
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, material, mesh, moments, sunrise, sunset, surface

pitch, target = 13.5, 2.9
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
horizonte = .412                                   # where the plain ends in the frame
horas = 'dawn','day','evening','dusk','night'


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Hormigón','e9dfcd','cfc3ae',.82,.008), ('Hormigón claro','f4eddf','ddd2c0',.8,.006), ('Hormigón bajo','a89e90','837a6e',.9,.01), ('Peldaño','ab8062','8d644a',.86,.006), ('Contrahuella','ece1ce','d5c8b2',.84,.006),
        ('Guijarro','dccba6','a08c6a',.92,.02), ('Asfalto','69676e','544f58',.9,.01), ('Acera','cabeae','aa9d8c',.88,.01), ('Losa','dfd3c0','c4b6a0',.86,.008),
        ('Tierra','8a6445','60432e',.95,.02), ('Albero','e3c793','c5a470',.94,.012), ('Balasto','a2988c','776e63',.95,.03), ('Revoco','ebdcbe','d1be99',.86,.012), ('Revoco blanco','f2ebde','dacfbd',.86,.01), ('Revoco ocre','e0b678','c19354',.86,.012),
        ('Ladrillo','b9643f','95492e',.86,.014), ('Ladrillo claro','cd8a63','aa6745',.86,.014), ('Ladrillo oscuro','9a5037','723827',.86,.014), ('Ladrillo naranja','c97645','a55731',.86,.014), ('Imposta','ebe1ce','cfc1a8',.84,.008),
        ('Terraza','bf7553','98563c',.86,.012), ('Grava','bbb4a8','988f83',.92,.014), ('Corteza','5c4940','3d302a',.92,.03), ('Corteza clara','a8987c','7c6c56',.92,.03), ('Madera','a5744c','6f452b',.72,.01), ('Caucho','d9693f','b94e2c',.9,.006),
        ('Caucho azul','4a86ae','356a90',.9,.006), ('Pista','3d7fae','2e668f',.8,.004), ('Cobre','b5714a','8d5236',.5,.006), ('Vela','fbf7ee','e4dccd',.7,.004)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone in (
        ('Blanco','f7f3ea'), ('Rojo','c8332b'), ('Azul','2f69a8'), ('Celeste','7db4d4'), ('Marino','28384f'), ('Verde','3c7d52'), ('Toldo','2c6a47'), ('Toldo naranja','d9803c'), ('Amarillo','f0c040'), ('Naranja','e67b2e'), ('Rosa','dd8098'),
        ('Lila','9c8cc4'), ('Gris','b6b4ae'), ('Gris oscuro','5f6166'), ('Beige','d9c8a6'), ('Piel','d9a07a'), ('Piel oscura','a56d49'), ('Pelo','392a22'), ('Pelo claro','a67f50'), ('Goma','29292d'), ('Negro','2b2b30'),
        ('Persiana','dcd2c0'), ('Persiana verde','6f8a6d'), ('Sombra','3a302a'), ('Tren blanco','f1efea'), ('Tren rojo','cf2e2c')):
    surface(name,tone,.6)
city_paving(material('Losa'),.5,.5,radians(20.))
city_paving(material('Acera'),.3,.3,radians(8.))
city_pantiles('Teja','c9764e','96502f',rib=.11,course=.06)
city_pantiles('Teja vieja','b5694a','82442e',rib=.11,course=.06)
surface('Hierro','30353a',.42,.4)
surface('Acero','c9ced1',.3,.5)
surface('Aluminio','d8dbda',.34,.3)
surface('Zinc','aeb2b4',.35,.5)
surface('Placa solar','2a3a5a',.2,.35)
surface('Tren interior','33404c',.2,.2)
surface('Farol','ffd693',.32,glow=6.)
surface('Piloto','ff4030',.32,glow=3.)


def luz(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[horas.index(phase)],frame)


vidrios, cristaleras = [], []
for names,name,rough,metal,scale,tones,panes in (
        (vidrios,'Vidrio',.24,.2,(6.,6.,2.),(.4,.02,.27,.95,1.05),
         (('5b7488','35485a','986549',.02), ('66747e','37404d','c78747',.05), ('4e6274','2d3445','ffc065',.6), ('4c4b4e','232329','ffbe73',1.6), ('5a4c43','2c2428','f0a258',1.), ('67605c','2d2b32','ffd291',2.1))),
        (cristaleras,'Cristalera',.14,.3,(1.9,1.9,1.4),(.35,.0,.22,1.,1.15),
         (('7fa3b4','5f8496','ffd49a',.5), ('93b3c0','6d93a3','ffcb88',1.), ('6b8fa2','4c7084','ffd9a6',1.5)))):
    for i,(tone,shade,tint,gain) in enumerate(panes):
        names.append(f'{name} {i}')
        surface(names[-1],tone,rough,metal,(shade,scale,.001))
        luz(names[-1],tint,gain,tones)
surface('Bombilla','fff0d2',.3)
luz('Bombilla','ffc878',1.,(1.2,.0,.9,4.,4.6))

for family,tones in (
        ('Almendro',('8f6474','bd8c9c','dcaebd','efcdd6','f7e0e3','fcefee','fffbf8')),
        ('Plátano',('33512c','456632','587c39','6f9144','88a653','a3bb62','bdcc78')),
        ('Encina',('22382a','2e4a30','3d5d38','4f7142','64864e','7d9b5e','9bb277')),
        ('Pino',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a'))):
    for i,tone in enumerate(tones):
        foliage(f'{family} {i}',tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d42f3f','ef7f9a','f7c9cd','f9f3e6','f4bf45','e2572f','8a5bb0')):
    foliage(f'Flor {i}',tone,(tone,(9.,9.,9.),.02))


def césped():
    """Lawns, with fallen petals below the almond trees."""
    surface('Césped','8aa64c',.95,texture=('607f39',(2.6,2.8,3.2),.02))
    g = bd._Graph(material('Césped'))
    lying = g.node('Attribute',attribute_name='Pétalos').outputs['Fac']
    speck = g.node('MapRange',g.noise(7.,2.),.44,.6).outputs[0]
    turf = g.bs.inputs['Base Color'].links[0].from_socket
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',lying,speck),turf,color('f6e3e5')))


def agua_mansa():
    """The sheets of water: turquoise, with foam below the stairs, lamps under water and the path of the low sun."""
    g = bd._Graph(material('Fjord'))
    bs = g.bs
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .012
    bs.inputs['Specular IOR Level'].default_value = .42
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('1c7484'), color('4fafba')
    def campo(label):
        return g.node('Attribute',attribute_name=label).outputs['Fac']
    froth = g.math('MULTIPLY',campo('Espuma'),g.node('MapRange',g.noise(6.,2.6),.3,.6).outputs[0])
    g.set(bs.inputs['Base Color'],g.blend(froth,ramp.outputs[0],color('f4fbfb')))
    g.set(bs.inputs['Roughness'],g.math('MULTIPLY_ADD',froth,.5,.1))
    g.set(bs.inputs['Metallic'],g.math('MULTIPLY_ADD',froth,-.22,.22))
    glint = g.node('MapRange',g.noise(2.6,2.6),.5,.66).outputs[0]
    parts = [g.node('VectorMath',color(tint)[:3],None,g.math('MULTIPLY',g.math('MULTIPLY',campo(label),share),g.daily({p: day.get(p,0.) for p in horas})),operation='SCALE')
             for label,tint,share,day in (('Luz','31cfdc',1.,dict(night=1.1,dusk=.9,dawn=.22,evening=.05)),('Tarde','ffc98a',glint,dict(evening=1.3,dusk=.16)),('Mañana','ffc9a0',glint,dict(dawn=.9)))]
    for n in parts:
        n.inputs['Scale'].default_value = 1.
    for n,(label,tint,share,day) in zip(parts,(('Luz','31cfdc',1.,dict(night=1.1,dusk=.9,dawn=.22,evening=.05)),('Tarde','ffc98a',glint,dict(evening=1.3,dusk=.16)),('Mañana','ffc9a0',glint,dict(dawn=.9)))):
        g.set(n.inputs['Scale'],g.math('MULTIPLY',g.math('MULTIPLY',campo(label),share),g.daily({p: day.get(p,0.) for p in horas})))
    total = g.node('VectorMath',parts[0].outputs[0],parts[1].outputs[0],operation='ADD')
    total = g.node('VectorMath',total.outputs[0],parts[2].outputs[0],operation='ADD')
    g.set(bs.inputs['Emission Color'],total.outputs[0])
    bs.inputs['Emission Strength'].default_value = 1.


def agua_viva():
    """Water running down the stairs. It breaks into white where the mesh says so, in streaks along its way."""
    g = bd._Graph(surface('Whitewater','6fb4c2',.12))
    way, share = g.node('Attribute',attribute_name='Camino').outputs['Vector'], g.node('Attribute',attribute_name='Espuma').outputs['Fac']
    def streaks(scale, detail):
        n = g.node('TexNoise',g.node('VectorMath',way,scale,operation='MULTIPLY').outputs[0])
        for k,v in (('Scale',1.),('Detail',detail),('Roughness',.6)):
            n.inputs[k].default_value = v
        return n.outputs[0]
    field = streaks((11.,1.7,1.),3.)
    foam = g.node('MapRange',field,g.math('MULTIPLY_ADD',share,-.6,.72),g.math('MULTIPLY_ADD',share,-.5,.86),interpolation_type='SMOOTHSTEP').outputs[0]
    deep = g.blend(streaks((3.,1.3,1.),2.),color('2f8598'),color('7cc6d0'))
    g.set(g.bs.inputs['Base Color'],g.blend(foam,deep,color('fbffff')))
    g.set(g.bs.inputs['Roughness'],g.math('MULTIPLY_ADD',foam,.45,.12))
    g.set(g.bs.inputs['Emission Color'],g.blend(foam,color('23c3d6'),color('c9fbff')))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',g.math('MULTIPLY_ADD',foam,.6,.4),g.daily(dict(night=.62,dusk=.5,dawn=.1,evening=0.,day=0.))))


césped()
agua_mansa()
agua_viva()


def vidrio(rng, warm=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan ------------------------------------------------------------------------------------

def curva(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    n, fine = len(points), []
    for i in range(n-1):
        p = [points[max(0,min(n-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t+(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[-1][:2]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while walked < l:
            t = walked/l
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= l
    return out+[(*fine[-1],out[-1][2])]


def al_lado(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def lejos(line, x, d):
    """Distance from (x, d) to a line of points."""
    best = np.full(np.shape(x),1e9)
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((x-p[0])*u+(d-p[1])*v)/(u*u+v*v+1e-12),0.,1.)
        best = np.minimum(best,np.hypot(x-p[0]-t*u,d-p[1]-t*v))
    return best


def redondo(a, b, r=1.1):
    """The smaller of two distances, with a rounded corner."""
    h = np.maximum(r-np.abs(a-b),0.)/r
    return np.minimum(a,b)-h*h*r*.25


isla, anillo = 7.45, 9.5                          # radius of the island and of the ring road around it
cota, agua_z = .5, .43                            # level of the island and of its water
sendero = 6.62                                    # outer edge of the pebble path
fondo = 11.6                                      # the scene's own ground ends here, the town begins

avenida = curva([(.1,-8.),(.2,-14.),(.9,-25.),(2.3,-38.),(4.3,-52.),(7.4,-70.)],.6)
norte = curva([(-7.6,3.2),(-13.,4.9),(-22.,7.4),(-34.,10.4),(-48.,13.6)],.6)
sur = curva([(8.2,-1.9),(14.,-3.5),(24.,-5.7),(34.,-7.6),(48.,-10.)],.6)
este = curva([(1.,8.),(1.35,11.6),(1.5,13.)],.6)
baja = curva([(-32.,-43.),(-14.,-44.2),(2.,-45.),(18.,-45.6),(34.,-45.8)],.6)
ultima = curva([(-32.,-50.6),(-14.,-51.6),(4.,-52.4),(20.,-52.8),(34.,-53.)],.6)
primera = curva([(-32.,-62.),(-14.,-62.3),(4.,-62.6),(20.,-62.8),(34.,-63.)],.6)
calles = [(avenida,1.95),(norte,1.1),(sur,1.1),(este,.95),(baja,.85),(ultima,.75),(primera,.85)]
vía = curva([(3.6,16.),(6.4,15.),(9.4,13.8),(14.,11.8),(20.,9.4),(27.,6.9),(38.,3.4)],.3)

town = bd.City('Fuenlabrada',646,near=fondo,far=86.,top=horizonte+.028,level=-.03,turn=.2,shrink=.36,cell=(8.,6.6),storey=.44,pitch=.33,street=.5,haze=(.02,.38),sky=.1,start=fondo)

solares = []                                      # plots with a building: x, d, width, length, turn


def solar(x, d, u, v, w, l, turn):
    c, n = cos(radians(turn)), sin(radians(turn))
    solares.append((x+u*c-v*n,d+u*n+v*c,w,l,turn))


def fuera(x, d):
    """Metres to the nearest plot with a building, negative inside."""
    s = np.full(np.shape(x),99.)
    for a,b,w,l,turn in solares:
        c, n = cos(radians(turn)), sin(radians(turn))
        u, v = np.abs((x-a)*c+(d-b)*n)-w/2, np.abs((d-b)*c-(x-a)*n)-l/2
        s = np.minimum(s,np.hypot(np.maximum(u,0.),np.maximum(v,0.))+np.minimum(np.maximum(u,v),0.))
    return s


def bordillo(x, d):
    """Metres from the nearest kerb, positive on the pavements outside the roundabout."""
    out = np.hypot(x,d)-anillo
    for line,half in calles:
        out = redondo(out,lejos(line,x,d)-half)
    return out


def lado(x, d):
    """Metres to the right of the avenue."""
    return x-np.interp(d,[p[1] for p in avenida[::-1]],[p[0] for p in avenida[::-1]])


def nivel(x, d):
    """Height of the ground at one point."""
    r = hypot(x,d)
    if r < isla:
        return float(np.interp(r,(sendero,isla),(cota,.12)))
    if d > fondo:
        return town.base(d)+.03
    return 0. if float(bordillo(x,d)) < 0. else .1 if float(verde(x,d)) > 0. else .06


def zona(name, campo, area, paso, z, mat, canto=None, baja_=.1, fundir=True, datos=None):
    """A floor wherever campo(x, d) is positive, cut out along smooth curves, with an upright edge in another finish."""
    x0, d0, x1, d1 = area
    X, D = np.meshgrid(np.arange(x0,x1+paso,paso),np.arange(d0,d1+paso*.5,paso),indexing='ij')
    S = campo(X,D)
    points, plan, faces, slots, index = [], [], [], [], {}
    def vertex(k, x, d, h=z):
        if k not in index:
            index[k] = len(points)
            points.append(tuple(xyz(float(x),float(d),h)))
            plan.append((float(x),float(d)))
        return index[k]
    on = S > 0.
    full = on[:-1,:-1]&on[1:,:-1]&on[1:,1:]&on[:-1,1:]
    some = on[:-1,:-1]|on[1:,:-1]|on[1:,1:]|on[:-1,1:]
    for i in range(full.shape[0]):
        j = 0
        while j < full.shape[1]:
            if full[i,j]:
                k = j
                while fundir and k+1 < full.shape[1] and full[i,k+1]:
                    k += 1
                faces.append(tuple(vertex(p,X[p],D[p]) for p in ((i,j),(i+1,j),(i+1,k+1),(i,k+1))))
                slots.append(0)
                j = k+1
                continue
            if some[i,j]:
                c = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                loop, out, back = [], None, None
                for k in range(4):
                    p, q = c[k], c[(k+1)%4]
                    a, b = S[p], S[q]
                    if a > 0.:
                        loop.append(vertex(p,X[p],D[p]))
                    if (a > 0.) != (b > 0.):
                        t = a/(a-b)
                        e = (min(p,q),max(p,q)), X[p]+t*(X[q]-X[p]), D[p]+t*(D[q]-D[p])
                        loop.append(vertex(*e))
                        out, back = (e,back) if a > 0. else (out,e)
                if len(loop) > 2:
                    faces.append(tuple(loop))
                    slots.append(0)
                if canto and out and back:
                    faces.append((vertex(('k',*out[0]),*out[1:],z-baja_),vertex(('k',*back[0]),*back[1:],z-baja_),vertex(*back),vertex(*out)))
                    slots.append(1)
            j += 1
    ob = mesh(name,points,faces,[mat]+([canto] if canto else []),False,slots)
    if datos:
        px, pd = np.array(plan).T
        for label,field in datos.items():
            ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.asarray(field(px,pd),np.float32))
    return ob


def franja(f, line, a, b, z, mat):
    """The strip between two offsets to the right of a sampled line. z is a height or a function of (x, d)."""
    h = z if callable(z) else lambda x,d: z
    for p,q in zip(line,line[1:]):
        c = al_lado(p,b), al_lado(q,b), al_lado(q,a), al_lado(p,a)
        f.face([(*e,h(*e)) for e in c],mat)


def rayas(f, line, off, dash, gap, width=.045, z=.02):
    """Broken lines of paint on the road."""
    step = hypot(line[1][0]-line[0][0],line[1][1]-line[0][1])
    n, k = max(1,round(dash/step)), max(2,round((dash+gap)/step))
    for i in range(0,len(line)-n,k):
        franja(f,line[i:i+n+1],off-width/2,off+width/2,z,'Blanco')


def cebra(f, x, d, turn, width, length, z=.02):
    """A zebra crossing: bars of the given length, side by side over the width."""
    g, n = f.child(x,d,z,turn), max(3,round(width/.26))
    for i in range(n):
        u = width*((i+.5)/n-.5)
        g.face([(u-.065,-length/2,0.),(u+.065,-length/2,0.),(u+.065,length/2,0.),(u-.065,length/2,0.)],'Blanco')


def placa(f, x, d, z, w, h, mat):
    """An upright pane facing the front."""
    f.face([(x-w/2,d,z-h/2),(x+w/2,d,z-h/2),(x+w/2,d,z+h/2),(x-w/2,d,z+h/2)],mat)


def losa(f, loop, z, mat, canto=None, baja_=.1):
    """A flat slab with an upright edge."""
    area = sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(loop,loop[1:]+loop[:1]))
    loop = loop if area > 0 else loop[::-1]
    f.face([(x,d,z) for x,d in loop],mat)
    for (x,d),(u,v) in zip(loop,loop[1:]+loop[:1]):
        f.face([(x,d,z-baja_),(u,v,z-baja_),(u,v,z),(x,d,z)],canto or mat)


# --- Planting --------------------------------------------------------------------------------

def mechón(f, x, d, z, rx, rz, family, tone, rng, fans=9, fine=1.):
    """A tuft of a crown: a shaded core inside loose leaves, the palest on top. fine is the size of the leaves."""
    core = .8 if fine > .8 else .72
    f.lump(x,d,z,core*rx,core*rx,core*rz,f'{family} {max(0,tone-1)}',rng,n=6)
    start = rng.uniform(0.,2.*pi)
    for i in range(fans):
        a, v, r = start+2.39996*i, 1.8*(i+rng.uniform(.1,.9))/fans-.8, rng.uniform(.66,.94)
        u, hue = r*sqrt(max(0.,1.-v*v)), tone+round(1.5*v)+rng.choice((-1,0,0,1))
        for j in (-1,1):
            leaf(f,(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v*r),fine*rx*rng.uniform(.38,.6),fine*.26*rx,a+.62*j,rz*(.3*v+rng.uniform(-.24,.2)),f'{family} {max(0,min(6,hue+(j > 0)))}')


def árbol(f, h, r, rng, family='Plátano', count=6, name='Crown clusters • árboles', flat=.85, bark='Corteza clara', fans=9, tone=(2,2,3,3,4), fine=1.):
    """A broadleaf tree: a forked trunk under a crown of tufts."""
    lean = rng.uniform(-.04,.04)*h
    fork = (lean,0.,.36*h)
    f.tube((0.,0.,-.03),fork,.03*h+.006,bark,.02*h,n=5)
    middle = h-r*flat*.9
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube(fork,(lean+.46*r*cos(a),.46*r*sin(a),middle),.015*h,bark,.006*h,n=3)
    crown = f.child(lean,0.,0.,name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.64*sqrt((i+.15)/count)
        s = r*rng.uniform(.44,.57)
        mechón(crown,q*cos(a),q*sin(a),middle+(.36*r-.74*q)*flat+rng.uniform(-.07,.07)*r,s,s*flat*1.05,family,rng.choice(tone),rng,fans,fine)
    crown.finish_crown(first)


def almendro(f, h, rng, near=True):
    """An almond tree in blossom: a short dark trunk and an open, rounded crown."""
    árbol(f,h,.48*h,rng,'Almendro',12 if near else 7,'Crown clusters • almendros',.86,'Corteza',23 if near else 12,(3,3,4,4,5),.62)


def pino(f, h, r, rng, count=8):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    lean = rng.uniform(.02,.1)*h
    fork = (lean*.5,0.,.58*h)
    f.tube((0.,0.,-.03),fork,.034*h,'Corteza clara',.024*h,n=6)
    for i in range(4):
        a = 1.6*i+rng.random()
        f.tube(fork,(lean+.56*r*cos(a),.56*r*sin(a),.82*h),.018*h,'Corteza clara',.008*h,n=4)
    crown = f.child(lean,0.,0.,name='Pinus pinea • parque')
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.72*sqrt((i+.2)/count)
        s = r*rng.uniform(.42,.52)
        mechón(crown,q*cos(a),q*sin(a),h*(.91-.07*(q/r)**2)+rng.uniform(-.02,.02)*h,s,.54*s,'Pino',rng.choice((2,3,3,4)),rng,11)
    crown.finish_crown(first)


def mata(f, r, rng, family='Encina', bloom=None, count=2):
    """A shrub, some of them in flower."""
    crown = f.child(name='Crown clusters • matas')
    first = len(crown.parts.faces)
    for i in range(count):
        a = 2.1*i+rng.random()
        mechón(crown,.4*r*cos(a),.4*r*sin(a),.6*r,.72*r,.64*r,family,rng.choice((2,3,3)),rng,7)
    if bloom is not None:
        for i in range(14):
            a, z = 2.39996*i, rng.uniform(.25,1.)
            q = r*1.02*sqrt(max(.05,1.-(1.35*z-.5)**2))
            leaf(crown,(q*cos(a),q*sin(a),1.15*r*z+.1*r),.36*r,.24*r,a+rng.uniform(-1.,1.),.12*r,f'Flor {bloom}')
    crown.finish_crown(first)


def flores(f, x, d, z, rng, tone, k=1.):
    """One clump of bedding plants: leaves below, blossom on top."""
    f.lump(x,d,z+.045*k,.085*k,.085*k,.06*k,f'Plátano {rng.choice((2,3,4))}',rng,n=5,bands=2)
    for _ in range(2):
        f.lump(x+rng.gauss(0.,.035)*k,d+rng.gauss(0.,.035)*k,z+(.1+.02*rng.random())*k,.062*k,.062*k,.042*k,f'Flor {tone}',rng,n=5,bands=2)


# --- People, traffic and street furniture ----------------------------------------------------

telas = 'Blanco','Blanco','Azul','Rojo','Amarillo','Verde','Celeste','Rosa','Lila','Marino','Naranja','Beige','Gris'
pintura = 'Blanco','Blanco','Gris','Gris','Gris oscuro','Rojo','Azul','Marino','Beige','Celeste'


def persona(f, rng, h=.36):
    h *= rng.uniform(.88,1.1)
    coat = rng.choice(telas)
    legs, skin = rng.choice(('Marino','Marino','Gris oscuro','Beige','Sombra','Azul')), rng.choice(('Piel','Piel','Piel oscura'))
    step = rng.uniform(.02,.1)*h
    if rng.random() < .22:
        f.tube((0.,0.,.2*h),(0.,0.,.5*h),.15*h,coat,.08*h,n=6)
        legs = skin
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.032*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,coat,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6)
    f.lump(0.,.018*h,.935*h,.072*h,.072*h,.07*h,rng.choice(('Pelo','Pelo','Pelo','Pelo claro','Gris','Beige')),n=6)


def sentado(f, rng, h=.36):
    """Somebody sitting on the grass or on a step, with the legs to the front."""
    h *= rng.uniform(.88,1.08)
    coat, legs, skin = rng.choice(telas), rng.choice(('Marino','Gris oscuro','Beige','Azul')), rng.choice(('Piel','Piel','Piel oscura'))
    for s in (-1,1):
        f.tube((s*.05*h,0.,.05*h),(s*.07*h,-.24*h,.16*h),.045*h,legs,n=4)
        f.tube((s*.07*h,-.24*h,.16*h),(s*.06*h,-.42*h,.02*h),.036*h,skin,n=3)
    f.tube((0.,0.,.02*h),(0.,.03*h,.4*h),.11*h,coat,.11*h,n=6)
    f.lump(0.,.02*h,.5*h,.065*h,.07*h,.085*h,skin,n=6)
    f.lump(0.,.04*h,.535*h,.072*h,.072*h,.07*h,rng.choice(('Pelo','Pelo','Pelo claro','Gris')),n=6)


def gente(spots, rng, name='Gente', h=.36):
    """Couples and small groups around (x, d, how many)."""
    f = Frame(name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.2
            u, v = x+r*cos(a)+rng.uniform(-.04,.04), d+r*sin(a)+rng.uniform(-.04,.04)
            persona(f.child(u,v,nivel(u,v)+.012,rng.uniform(0.,360.)),rng,h if i < 2 or rng.random() < .5 else .7*h)


def coche(f, l, tono, furgón=False, taxi=False):
    """A small car, nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,tono)
    top = .42*l if furgón else .35*l
    a, b, c, e = (-.48,.32,-.46,.2) if furgón else (-.42,.28,-.3,.1)
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],tono if furgón and i != 1 else 'Vidrio 1')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,tono)
    if taxi:                                               # white, with a red stripe across the door
        f.box(-.1*l,0.,top+.05*l,.06*l,.16*l,.05*l,'Verde')
        for s in (-1,1):
            f.face([(-.12*l,s*.214*l,.1*l),(-.02*l,s*.214*l,.1*l),(.1*l,s*.214*l,.215*l),(.0*l,s*.214*l,.215*l)][::-s],'Rojo')
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Goma',n=7)
    for s in (-1,1):
        for u,mat in ((.504,'Farol'),(-.504,'Piloto')):
            f.face([(u*l,s*.14*l-.04*l,.155*l),(u*l,s*.14*l+.04*l,.155*l),(u*l,s*.14*l+.04*l,.2*l),(u*l,s*.14*l-.04*l,.2*l)][::1 if u > 0. else -1],mat)


def autobús(f, l=2.3, tono='Azul'):
    """A white town bus with a coloured skirt, nose towards +x."""
    f.box(0.,0.,.09*l,l,.215*l,.06*l,tono)
    f.box(0.,0.,.176*l,l,.215*l,.11*l,'Blanco')
    f.box(0.,0.,.205*l,l*1.004,.222*l,.085*l,'Vidrio 3')
    for i in range(8):
        f.box((i/7-.5)*.97*l,0.,.205*l,.014*l,.226*l,.087*l,'Blanco')
    f.box(0.,0.,.262*l,.99*l,.21*l,.03*l,'Blanco')
    f.box(-.1*l,0.,.285*l,.4*l,.14*l,.03*l,'Gris')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.045*l),(u*l,s*.112*l,.045*l),.045*l,'Goma',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.075*l,.11*l,.01*l,.03*l,.02*l,'Farol')
        f.box(-.5*l,s*.08*l,.11*l,.01*l,.02*l,.03*l,'Piloto')


def banco(f):
    """A slatted bench, seen from its front."""
    for i in range(3):
        f.box(0.,-.05+.05*i,.13,.6,.038,.02,'Madera')
    f.box(0.,.09,.23,.6,.018,.08,'Madera')
    for s in (-1,1):
        f.box(s*.22,.018,.06,.027,.15,.12,'Hierro')
        f.tube((s*.22,.082,.12),(s*.22,.098,.26),.01,'Hierro',n=3)


def farola(f, h=1.25, arms=(1,), watts=0., tone='ffc583'):
    """A slim lamp post with flat heads over the road. Only some carry a real lamp, under the first head."""
    f.tube((0.,0.,0.),(0.,0.,h),.024,'Hierro',.014,5)
    for s in arms:
        f.tube((0.,0.,h-.03),(s*.26,0.,h+.03),.01,'Hierro',n=3)
        f.box(s*.31,0.,h+.042,.2,.08,.024,'Hierro')
        f.box(s*.31,0.,h+.02,.16,.06,.018,'Farol')
    if watts:
        f.light('Farola',(arms[0]*.31,0.,h-.06),watts,.1,tone)


def sombrilla(f, tela, r=.42, h=.64):
    """A parasol over a small table and chairs."""
    f.tube((0.,0.,0.),(0.,0.,h+.1),.012,'Blanco',n=4)
    rim = [(r*cos(pi*i/4),r*sin(pi*i/4)) for i in range(8)]
    for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
        f.face([(*p,h),(*q,h),(0.,0.,h+.13)],tela if i%2 else 'Blanco')
        f.face([(*p,h-.035),(*q,h-.035),(*q,h),(*p,h)],tela)
    f.tube((0.,0.,.2),(0.,0.,.218),.14,'Blanco',n=8)
    for a in (.5,2.6,4.4):
        u, v = .28*cos(a), .28*sin(a)
        f.box(u,v,.11,.11,.11,.02,'Madera')
        f.box(u*1.2,v*1.2,.17,.03,.11,.14,'Madera')


def toldo(f, x, d, z, w, l, drop, tela, n=1):
    """A sun blind of w x l that hangs out of the wall at (x, d, z), in one colour or in n stripes."""
    for i in range(n):
        a, b = x-.5*w+w*i/n, x-.5*w+w*(i+1)/n
        f.shape([(a,d,z),(b,d,z),(b,d-l,z-drop),(a,d-l,z-drop),(b,d-l,z-drop-.045),(a,d-l,z-drop-.045)],[(3,2,1,0),(5,4,2,3)],tela if i%2 == 0 else 'Blanco')


# --- The fountain ----------------------------------------------------------------------------

centro = -.35, .6, 22.                            # where it stands, and its turn: the stairs face the evening sun
formas = dict(                                    # left, right | foot, top, top, foot at the back | height | dry stairs, flower trough
    mayor=(-2.55,1.05,-5.2,.7,1.75,4.6,8.4,.8,.24), mediana=(1.95,4.55,-4.1,-.1,1.,3.3,4.9,.62,.2), menor=(-5.2,-3.5,-2.9,-.9,.9,2.1,2.95,.43,.16))
isletas = (5.05,1.95,.62), (-5.15,-2.1,.0)
surtidores = (-2.15,-4.55,.9), (-1.6,-3.75,.6), (-2.75,-4.0,.55), (3.35,-3.75,.85), (4.3,-3.1,.6), (2.75,-3.05,.5), (-4.9,-2.3,.6), (4.45,.9,.7), (-3.7,2.6,.7)


def peldaños(name):
    """How many steps a form has."""
    return round((formas[name][6]-cota)/.18)


def en_fuente(x, d):
    """World to the axes of the fountain."""
    c, s = cos(radians(centro[2])), sin(radians(centro[2]))
    x, d = x-centro[0], d-centro[1]
    return x*c+d*s, d*c-x*s


def orilla(x, d):
    """Metres to the edge of the pool, positive over the water."""
    a = np.arctan2(d,x)
    s = 5.95+.16*np.cos(3*a+.9)+.1*np.cos(5*a)-np.hypot(x,d)
    for a,b,r in isletas:
        if r:
            s = np.minimum(s,np.hypot(x-a,d-b)-r)
    return s


def pasarela(x, d):
    """The slabs that lead over the water to the dry stairs."""
    u, v = en_fuente(x,d)
    s = np.full(np.shape(x),-9.)
    for a,b,foot,_,_,back,_,dry,_ in formas.values():
        for q in (a+dry/2,b-dry/2):
            s = np.maximum(s,np.minimum(dry/2+.03-np.abs(u-q),np.maximum(foot+.1-v,v-back+.1)))
    return s


def cascada(f, name, rng):
    """The water in the middle of a form. It drops from basin to basin and breaks into white below every lip."""
    a, b, v0, v1, v2, _, top, dry, bed = formas[name]
    l, r = a+dry+bed, b-dry-bed
    m = round((top-cota)/.41)
    h, run, across = (top-cota)/m, (v1-v0)/m, max(5,round((r-l)/.13))
    rows = [(v2-.14,top+.2,.5),(v1+.12,top+.2,.12),(v1+.03,top+.17,.4)]
    for k in range(m):
        z, back = top-(k+.6)*h, v1-k*run
        rows += [(back-.02,z+.035,1.),(back-.34*run,z+.012,.8),(back-.66*run,z,.34),(back-.93*run,z,.14),(back-1.01*run,z-.035,.55)]
    rows.append((v0-.06,agua_z+.03,1.))
    points, way, share, along = [], [], [], 0.
    for j,(v,z,foam) in enumerate(rows):
        along += hypot(v-rows[j-1][0],z-rows[j-1][1]) if j else 0.
        for i in range(across+1):
            points.append(tuple(f.p(l+(r-l)*i/across,v+rng.uniform(-.02,.02)*(foam > .3),z+rng.uniform(0.,.02)*foam)))
            way += [(r-l)*i/across+7.*l,along,0.]
            share.append(max(0.,min(1.,foam+rng.uniform(-.16,.16))))
    n = across+1
    faces = [((j+1)*n+i,(j+1)*n+i+1,j*n+i+1,j*n+i) for j in range(len(rows)-1) for i in range(across)]
    ob = mesh(f'Escalera de agua {name}',points,faces,['Whitewater'],True)
    ob.data.attributes.new('Camino','FLOAT_VECTOR','POINT').data.foreach_set('vector',way)
    ob.data.attributes.new('Espuma','FLOAT','POINT').data.foreach_set('value',share)
    for u in (l,r):                                        # the spring on the landing
        f.box(u,(v1+v2)/2,top+.12,.07,v2-v1-.1,.28,'Hormigón claro')
    f.box((l+r)/2,v2-.08,top+.12,r-l,.1,.28,'Hormigón claro')


def forma(f, name, rng):
    """One stepped form: dry stairs on both sides of the water, troughs with flowers between, a landing and a flight down at the back."""
    a, b, v0, v1, v2, v3, top, dry, bed = formas[name]
    n, t = peldaños(name), .3+.055*(top-cota)
    rise = (top-cota)/n
    for foot,crest,s in ((v0,v1,1),(v3,v2,-1)):
        run = (crest-foot)/n
        for i in range(n):
            p, q, low, high = foot+i*run, foot+(i+1)*run, cota+i*rise, cota+(i+1)*rise
            for l,r in ((a,a+dry),(b-dry,b)) if s > 0 else ((a,b),):
                f.face([(l,p,low),(r,p,low),(r,p,high),(l,p,high)][::s],'Contrahuella')
                f.face([(l,p,high),(r,p,high),(r,q,high),(l,q,high)][::s],'Peldaño')
            under = [max(agua_z-.12,cota+(top-cota)*(v-foot)/(crest-foot)-t) for v in (p,q)]
            for u,e in ((a,1),(b,-1)):
                f.face([(u,q,under[1]),(u,p,under[0]),(u,p,high),(u,q,high)][::s*e],'Hormigón claro')
        k = (agua_z-.12-cota+t)/(top-cota)
        f.face([(a,foot+k*(crest-foot),agua_z-.12),(a,crest,top-t),(b,crest,top-t),(b,foot+k*(crest-foot),agua_z-.12)][::s],'Hormigón bajo')
        for u in (a+.035,b-.035):                          # handrails
            f.tube((u,foot+.05*s,cota+rise+.27),(u,crest,top+.27),.014,'Acero',n=4)
            for i in range(0,n+1,4):
                w, z = foot+i*run, cota+i*rise
                f.tube((u,w,z),(u,w,z+.3),.009,'Acero',n=3)
    f.box((a+b)/2,(v1+v2)/2,top-t/2,b-a,v2-v1,t,'Hormigón claro')
    f.box((a+b)/2,(v1+v2)/2,top+.006,b-a-.04,v2-v1,.012,'Peldaño')
    for u in (a+.035,b-.035):
        f.tube((u,v1,top+.27),(u,v2,top+.27),.014,'Acero',n=4)
    bloom = f.child(name='Terrace flowers • escaleras')
    h, tones = rise+.16, dict(mayor=(0,5,4,1),mediana=(1,2,6,0),menor=(4,5,0,3))[name]
    for l,r in ((a+dry,a+dry+bed),(b-dry-bed,b-dry)):
        f.face([(l,v0,cota+h),(r,v0,cota+h),(r,v1,top+h),(l,v1,top+h)],'Tierra')
        f.face([(l,v1,top-.5),(l,v0,cota-.12),(l,v0,cota+h),(l,v1,top+h)],'Hormigón claro')
        f.face([(r,v0,cota-.12),(r,v1,top-.5),(r,v1,top+h),(r,v0,cota+h)],'Hormigón claro')
        f.face([(l,v0,cota-.12),(r,v0,cota-.12),(r,v0,cota+h),(l,v0,cota+h)],'Hormigón claro')
        f.face([(r,v1,top),(l,v1,top),(l,v1,top+h),(r,v1,top+h)],'Hormigón claro')
        count = round(hypot(v1-v0,top-cota)/.17)
        for i in range(count):
            q = (i+.5)/count
            flores(bloom,(l+r)/2+rng.uniform(-.03,.03),v0+q*(v1-v0),cota+h+q*(top-cota)-.02,rng,tones[int(4.99*q)%4] if rng.random() < .86 else 3,1.05)
    cascada(f,name,rng)


def viga(f, v, u0, u1, ua, ends, apex, low, piers):
    """A triangular beam that carries the stairs, on rectangular piers."""
    f.prism([(u0,low),(u1,low),(u1,ends),(ua,apex),(u0,ends)],v-.23,.46,'Hormigón')
    f.prism([(u0+.35,low+.12),(u1-.35,low+.12),(ua,apex-.24)],v-.245,.015,'Hormigón bajo')
    for u in piers:
        f.box(u,v,(low+agua_z-.2)/2,.62,.62,low-agua_z+.2,'Hormigón')
        f.box(u,v,agua_z+.05,.76,.76,.1,'Hormigón claro')
    for a,b,v0,v1,v2,v3,top,*_ in formas.values():         # short posts up to the stairs
        slope = (v-v0)/(v1-v0) if v < v1 else (v3-v)/(v3-v2) if v > v2 else 1.
        under = cota+(top-cota)*slope-.3-.055*(top-cota)
        for u in (a+.3,b-.3):
            z = ends+(apex-ends)*((u-u0)/(ua-u0) if u < ua else (u1-u)/(u1-ua))
            if u0 < u < u1 and under-z > .04:
                f.box(u,v,(under+z)/2,.24,.3,under-z+.1,'Hormigón')


def surtidor(jets, rng):
    """Low jets that open into a plume and fall back. They share the moving water of the stairs."""
    points, faces, way, share = [], [], [], []
    def hilo(line, radii, n, foam):
        """A thread of water through the points of a line."""
        first, along = len(points), 0.
        for j,(p,r) in enumerate(zip(line,radii)):
            along += sqrt(sum((a-b)**2 for a,b in zip(p,line[j-1]))) if j else 0.
            for i in range(n):
                a = 2*pi*i/n
                points.append(tuple(xyz(p[0]+r*cos(a),p[1]+r*sin(a),p[2])))
                way.extend((.12*i+3.*p[0],along,0.))
                share.append(foam)
        for j in range(len(line)-1):
            for i in range(n):
                k = first+j*n
                faces.append((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) if line[j+1][2] > line[j][2] else (k+(i+1)%n,k+i,k+n+i,k+n+(i+1)%n))
    for x,d,h in jets:
        z = agua_z
        hilo([(x,d,z-.02),(x,d,z+.5*h),(x,d,z+h)],(.04,.034,.05),6,.8)
        for i in range(9):
            a, q = 2.39996*i+rng.random(), rng.uniform(.2,.34)*h
            top, end = h*rng.uniform(.9,1.06), h*rng.uniform(.0,.3)
            hilo([(x+q*t*cos(a),d+q*t*sin(a),z+top-(top-end)*t*t) for t in (0.,.35,.62,.84,1.)],(.034,.034,.03,.024,.01),4,1.)
    ob = mesh('Surtidores',points,faces,['Whitewater'],True)
    ob.data.attributes.new('Camino','FLOAT_VECTOR','POINT').data.foreach_set('vector',way)
    ob.data.attributes.new('Espuma','FLOAT','POINT').data.foreach_set('value',share)


def fuente(rng):
    f = Frame('Fuente de las Escaleras',*centro[:2],0.,centro[2])
    for name in formas:
        forma(f,name,rng)
    viga(f,-1.,-5.7,5.1,-.75,1.16,3.6,.95,(-5.3,-2.9,1.5,4.75))
    viga(f,1.72,-3.2,5.2,1.5,1.12,3.1,.95,(-2.9,1.5,4.85))
    surtidor(surtidores,rng)
    focos = [(u,v) for a,b,v0,v1,v2,v3,top,*_ in formas.values() for u,v in (((a+b)/2,v0-.5),(a-.35,v0+.9),(a-.35,v2+.4))]+[(1.5,-3.2),(1.5,1.2),(-3.,-2.4),(5.25,-.4),(5.1,1.6)]

    def cerca(points, width):
        def field(x, d):
            u, v = en_fuente(x,d)
            return np.clip(sum(np.exp(-((u-a)**2+(v-b)**2)/width**2) for a,b in points),0.,1.)
        return field
    def espuma(x, d):
        u, v = en_fuente(x,d)
        s = np.zeros(np.shape(x))
        for a,b,v0,*_ in formas.values():                  # where the stairs of water meet the pool
            w = .5*(b-a)-formas['menor'][7]
            s = np.maximum(s,np.exp(-np.maximum(np.abs(u-(a+b)/2)-w*.7,0.)**2/.05-np.maximum(np.abs(v-v0+.12)-.1,0.)**2/.09))
        for a,b,h in surtidores:
            s = np.maximum(s,np.exp(-((x-a)**2+(d-b)**2)/(.16*h+.04)))
        return s
    def brillo(sun):
        """The path of the low sun over the water."""
        return lambda x,d: np.exp(-((x*lens.scale(0.)-sun)/3.2)**2)
    zona('Láminas de agua',lambda x,d: np.minimum(orilla(x,d)+.05,-pasarela(x,d)),(-6.6,-6.6,6.6,6.6),.22,agua_z,'Fjord',fundir=False,
              datos=dict(Espuma=espuma,Luz=cerca(focos,1.15),Tarde=brillo(sunset),Mañana=brillo(sunrise)))
    zona('Senda de guijarros',lambda x,d: np.minimum(-orilla(x,d),sendero-np.hypot(x,d)),(-6.8,-6.8,6.8,6.8),.22,cota,'Guijarro','Hormigón claro',.14)
    zona('Pasarelas',lambda x,d: np.minimum(orilla(x,d),pasarela(x,d)),(-6.6,-6.6,6.6,6.6),.11,cota,'Losa','Hormigón claro',.14)
    for u,v in focos[:9]:
        f.light('Luz de agua',(u,v,agua_z+.25),13.,.14,'8fe9f4')
    for name in ('mayor','mediana'):                       # floods on the stairs and below them
        a,b,v0,v1,v2,v3,top,*_ = formas[name]
        f.light('Foco escalera',((a+b)/2+1.4,v0-1.1,.75),70. if name == 'mayor' else 34.,.2,'ffe0b4',((a+b)/2,v0+2.6,.55*top))
        f.light('Luz bajo la escalera',((a+b)/2,.4,1.1),22.,.2,'6fdcec')


def isla_verde(rng):
    """The bank around the pool: lawn, arcs of flowers and a kerb."""
    f = Frame('Isleta')
    n = 120
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        def at(r, a, z):
            return r*cos(a), r*sin(a), z
        f.face([at(isla-.13,a,.12),at(isla-.13,b,.12),at(sendero,b,cota),at(sendero,a,cota)],'Césped')
        f.face([at(isla,a,.13),at(isla,b,.13),at(isla-.13,b,.13),at(isla-.13,a,.13)],'Hormigón claro')
        f.face([at(isla,a,-.02),at(isla,b,-.02),at(isla,b,.13),at(isla,a,.13)],'Hormigón claro' if i%2 else 'Hormigón')
    g = Frame('Terrace flowers • rotonda')
    r = sendero+.08
    while r < isla-.17:
        count = round(2*pi*r/.155)
        for i in range(count):
            a = 2*pi*(i+.5*rng.random())/count
            if sin(a) > .62 or cos(6*a+.5) < -.52:         # the far side cannot be seen; lawn between the arcs
                continue
            wave = (r-sendero)/(isla-sendero)+.16*sin(9.*a)
            tone = ((0,3,1),(4,5,0),(6,2,3),(1,3,4),(5,4,3),(0,2,6))[int((a+.09)/(pi/3))%6][max(0,min(2,int(3.*wave)))]
            flores(g,r*cos(a),r*sin(a),float(np.interp(r,(sendero,isla),(cota,.12)))-.02,rng,tone if rng.random() < .93 else 3,1.12)
        r += .145
    for x,d,_ in isletas[:1]:
        almendro(Frame('Troncos',x,d,cota,40.),2.3,rng)
    for a,h in ((58.,2.1),(118.,1.9),(146.,2.2),(36.,1.8)):
        r = 6.95
        almendro(Frame('Troncos',r*cos(radians(a)),r*sin(radians(a)),.3,a),h,rng)


def en_escaleras(rng):
    """People on the steps: most climb, some sit, a few stand on the landings."""
    f = Frame('Gente en la fuente',*centro[:2],0.,centro[2])
    for name,count in (('mayor',19),('mediana',11),('menor',5)):
        a, b, v0, v1, v2, _, top, dry, bed = formas[name]
        n = peldaños(name)
        rise, run = (top-cota)/n, (v1-v0)/n
        for k in range(count):
            i = int(n*(k+rng.random())/count)
            u = rng.choice((a+dry*rng.uniform(.3,.72),b-dry*rng.uniform(.28,.7)))
            persona(f.child(u,v0+(i+.5)*run,cota+(i+1)*rise,rng.choice((0.,0.,8.,180.,170.))),rng,.4)
        for k in range(3 if name == 'mayor' else 2):
            u = (a+dry*.5,b-dry*.5,a+dry*.3)[k]
            persona(f.child(u,(v1+v2)/2+rng.uniform(-.2,.2),top+.012,rng.uniform(0.,360.)),rng,.4)
    walk = Frame('Gente en la fuente')
    for a in (200.,214.,236.,238.5,262.,284.,287.,304.,327.,341.,344.,8.,20.,172.):
        r = rng.uniform(6.2,6.5)
        persona(walk.child(r*cos(radians(a)),r*sin(radians(a)),cota+.01,a+rng.choice((0.,180.))),rng,.38)


# --- Ground ----------------------------------------------------------------------------------

sendas = [(curva([(-3.2,-13.4),(-6.2,-16.8),(-9.2,-22.6),(-12.6,-30.4),(-16.4,-36.),(-24.,-39.6)],.6),.42), (curva([(-1.3,-33.4),(-6.,-32.6),(-11.4,-28.),(-17.,-22.4),(-25.,-18.6)],.6),.4),
          (curva([(-9.6,-9.4),(-11.6,-14.),(-14.6,-20.4),(-17.8,-29.),(-18.8,-42.8)],.6),.38), (curva([(-4.6,-42.4),(-7.4,-37.),(-8.6,-31.),(-9.4,-23.)],.6),.36)]
juegos = -5.5,-26.4,2.1                           # the playground
claro = -7.6,-25.4,6.2,8.6                        # the clearing: middle and radii
pista = 13.6,-36.7,11.2,8.2,3.                    # the sports court: x, d, width, length, turn
ferial = -28.4,-11.2                              # the market lies between these depths, right of the avenue


def rectángulo(x, d, box):
    """Metres outside a turned rectangle, negative inside."""
    a, b, w, l, turn = box
    c, s = cos(radians(turn)), sin(radians(turn))
    return np.maximum(np.abs((x-a)*c+(d-b)*s)-w/2,np.abs((d-b)*c-(x-a)*s)-l/2)


def verde(x, d):
    """Lawns: the park on the left, the strips round the court and between the blocks."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s = np.minimum(np.minimum(bordillo(x,d)-1.05,np.hypot(x,d)-11.3),np.minimum(fuera(x,d)-.35,d+43.1))
    for line,half in sendas:
        s = np.minimum(s,lejos(line[::2],x,d)-half)
    s = np.minimum(s,np.hypot(x-juegos[0],d-juegos[1])-juegos[2]-.12)
    s = np.minimum(s,rectángulo(x,d,pista)-.55)
    right = np.maximum(ferial[0]-1.2-d,x-16.4)
    s = np.maximum(s,2.1*(1.-np.hypot((x-12.6)/3.2,(d-3.2)/2.)))          # the garden in front of the station
    return np.where(lado(x,d) > 0.,np.minimum(s,np.where(d > -9.,np.where(d > 8.,-9.,np.maximum(x-16.9,2.1*(1.-np.hypot((x-12.6)/3.2,(d-3.2)/2.)))),right)),np.minimum(s,np.where(d > 0.,-11.6-x,99.)))


def pétalos(x, d):
    s = np.zeros(np.shape(x))
    for a,b,h in almendros:
        s = np.maximum(s,np.exp(-((x-a)**2+(d-b)**2)/(.5*h)**2))
    return s


def mediana(x, d):
    return np.minimum(np.minimum(.42-lejos(avenida,x,d),-12.6-d),np.minimum(lejos(baja,x,d)-1.5,lejos(ultima,x,d)-1.4))


def frontera(x):
    """Where the kit's town takes over from the houses drawn here."""
    return 15.9 if x < -12.4 else 17.8 if 2.4 < x < 8. else 21.8


def suelo():
    area = -26.,-68.,26.,fondo
    zona('Road bed',lambda x,d: 0.*x+1.,(-26.,-68.,26.,fondo),7.96,0.,'Asfalto')
    zona('Open forum',lambda x,d: np.where(np.hypot(x,d) < anillo,-1.,bordillo(x,d)),area,.4,.06,'Acera','Hormigón claro',.08)
    zona('Continuous park',verde,area,.4,.1,'Césped','Hormigón claro',.06,datos=dict(Pétalos=pétalos))
    zona('Mediana',mediana,(-2.,-68.,9.,-12.),.21,.12,'Césped','Hormigón claro',.12,datos=dict(Pétalos=lambda x,d: 0.*x))
    f = Frame('Sendas del parque')
    for i,(line,half) in enumerate(sendas):                # each a little higher than the last, for the crossings
        part = [p for p in line if float(bordillo(p[0],p[1])) > .9 and p[1] > -43.]
        franja(f,part,-half-.02,half+.02,.076+.006*i,'Albero')
    a, b, r = juegos
    ring = [(a+r*cos(2*pi*i/28),b+r*sin(2*pi*i/28)) for i in range(28)]
    losa(f,ring,.1,'Caucho','Hormigón claro')
    losa(f,[(a+.55+.9*cos(2*pi*i/18),b-.3+.7*sin(2*pi*i/18)) for i in range(18)],.112,'Caucho azul',None,.01)
    g = Frame('Suelo • barrio')                            # from the end of the scene's ground to the first streets of the town
    for i in range(22):
        p, q = fondo+.5*i, fondo+.5*(i+1)
        for l,r in ((-34.,-12.4),(-12.4,2.4),(2.4,8.),(8.,38.)):
            if p < frontera((l+r)/2):
                g.face([(l,p,town.base(p)+.03),(r,p,town.base(p)+.03),(r,q,town.base(q)+.03),(l,q,town.base(q)+.03)],'Acera')
    way = curva([(1.42,fondo-.1),(1.5,13.),(1.9,17.),(2.5,22.4)],.5)
    franja(g,way,-.95,.95,lambda x,d: town.base(d)+.05,'Asfalto')


def marcas():
    """Paint on the roads."""
    f = Frame('Road bed • marcas')
    ring = [(8.48*cos(radians(a)),8.48*sin(radians(a)),radians(a+90.)) for a in range(0,361,3)]
    rayas(f,ring,0.,.45,.7)
    for off in (-1.2,1.2):
        rayas(f,[p for p in avenida if p[1] < -13.],off,.6,1.1)
    for line in (norte,sur):
        rayas(f,line[3:],0.,.6,.6)
    for line in (baja,ultima,primera):
        rayas(f,line,0.,.6,.6)
    for line,i,half in ((avenida,5,1.95),(norte,5,1.1),(sur,5,1.1),(avenida,34,1.95),(avenida,56,1.95)):
        p = line[i]
        cebra(f,p[0],p[1],degrees(p[2])-90.,2*half-.15,.55)
    for line,i,half in ((avenida,3,1.95),(norte,3,1.1),(sur,3,1.1)):       # give way
        p = line[i]
        for k in range(5):
            x, d = al_lado(p,-half*(k+.7)/5.6)
            g = f.child(x,d,.02,degrees(p[2])-90.)
            g.face([(-.09,-.1,0.),(.09,-.1,0.),(0.,.12,0.)],'Blanco')


# --- Blocks of flats -------------------------------------------------------------------------

def azotea(f, w, l, z, rng, tono, k=1.):
    """A flat roof in use: tiles, parapet, stair heads, washing, sun blinds, tanks, panels and plants."""
    f.box(0.,l/2,z+.006,w-.04,l-.04,.02,rng.choice(('Terraza','Terraza','Grava')))
    for x,d,a,b in ((0.,.03,w,.06),(0.,l-.03,w,.06),(-w/2+.03,l/2,.06,l-.12),(w/2-.03,l/2,.06,l-.12)):
        f.box(x,d,z+.08*k,a,b,.16*k,tono)
        f.box(x,d,z+.17*k,a+.02,b+.02,.022,'Imposta')
    parts = max(1,round(w/1.7))
    for i in range(parts):
        c, p, s = w*((i+.5)/parts-.5), w/parts, rng.choice((-1,1))
        x, d = c+.22*p*s, l*rng.uniform(.62,.74)
        if i%2 == 0:
            f.box(x,d,z+.22*k,.46*k,.5*k,.44*k,tono)
            f.box(x,d,z+.45*k,.53*k,.57*k,.03,'Imposta')
            placa(f,x-.04,d-.252*k,z+.18*k,.15*k,.3*k,'Persiana verde')
            f.tube((x,d,z+.4*k),(x,d,z+.96*k),.008,'Aluminio',n=3)
            for j in range(4):
                f.tube((x-.11,d,z+(.78+.05*j)*k),(x+.11,d,z+(.78+.05*j)*k),.005,'Aluminio',n=3)
        kind = rng.random()
        if kind < .32:                                     # washing
            y = l*.32
            for q in (-1,1):
                f.tube((c+q*p*.36,y,z),(c+q*p*.36,y,z+.32*k),.008,'Hierro',n=3)
            for j in range(5):
                h = (.17-.03*(j%3))*k
                placa(f,c+p*(-.27+.135*j),y-.004,z+.31*k-h/2,p*.11,h,rng.choice(('Blanco','Blanco','Celeste','Rojo','Amarillo','Rosa')))
        elif kind < .54:                                   # a blind over a table
            y = l*.5
            for q in (-1,1):
                f.tube((c+q*p*.36,y-.5*k,z),(c+q*p*.36,y-.5*k,z+.32*k),.008,'Blanco',n=3)
            toldo(f,c,y,z+.42*k,p*.78,.52*k,.1*k,rng.choice(('Toldo','Naranja','Beige','Azul','Rojo')),rng.choice((1,1,6)))
            f.box(c,y-.26*k,z+.1*k,.24*k,.16*k,.016,'Blanco')
        elif kind < .74:                                   # tanks
            for j in range(2):
                f.tube((c+p*(-.2+.34*j),l*.34,z),(c+p*(-.2+.34*j),l*.34,z+.3*k),.12*k,rng.choice(('Gris','Blanco','Celeste')),.12*k,8)
        else:                                              # solar panels
            for j in range(3):
                a = c+p*(-.27+.27*j)
                f.shape([(a-.14*k,l*.26,z+.04),(a+.14*k,l*.26,z+.04),(a+.14*k,l*.26+.24*k,z+.2*k),(a-.14*k,l*.26+.24*k,z+.2*k)],[(0,1,2,3)],'Placa solar')
        f.box(c-.2*p*s,l*.86,z+.09*k,.2*k,.13*k,.15*k,'Blanco')
        if rng.random() < .55:
            g = f.child(name='Terrace flowers • azoteas')
            for j in range(rng.randint(2,4)):
                u, y = c+p*rng.uniform(-.4,.4), rng.choice((.17,l-.17))
                f.tube((u,y,z+.01),(u,y,z+.1*k),.04*k,'Cobre',.052*k,6)
                g.lump(u,y,z+.17*k,.085*k,.08*k,.1*k,f'Encina {rng.choice((2,3,4))}',rng,n=5)


def tejado(f, w, l, z, rise, tono, tile, over=.12):
    """Four slopes of clay tiles."""
    a, b = w/2+over, l/2+over
    r = max(.03,a-.95*b)
    f.box(0.,l/2,z+.02,2*a-.04,2*b-.04,.05,'Imposta')
    e = [(-a,l/2-b),(a,l/2-b),(a,l/2+b),(-a,l/2+b)]
    p, q = (-r,l/2,z+rise), (r,l/2,z+rise)
    f.face([(*e[0],z+.05),(*e[1],z+.05),q,p],tile)
    f.face([(*e[2],z+.05),(*e[3],z+.05),p,q],tile)
    f.face([(*e[1],z+.05),(*e[2],z+.05),q],tile)
    f.face([(*e[3],z+.05),(*e[0],z+.05),p],tile)
    f.tube(p,q,.03,'Teja vieja',n=5)
    for i in range(max(1,round(w/2.6))):
        x = w*((i+.5)/max(1,round(w/2.6))-.5)*.72
        f.box(x,.66*l,z+.3+.4*rise,.17,.15,.44,tono)
        f.box(x,.66*l,z+.53+.4*rise,.22,.2,.03,'Imposta')


def arcos(f, w, h, bays, mat, d=0., deep=.12):
    """An arcade: round arches on pillars along the front."""
    p = w/bays
    r = .37*p
    spring = h-r-.09
    for i in range(bays+1):
        x = w*(i/bays-.5)
        f.box(max(-w/2+.065*p,min(w/2-.065*p,x)),d+deep/2,h/2,.26*p if 0 < i < bays else .13*p,deep,h,mat)
    for i in range(bays):
        x = w*((i+.5)/bays-.5)
        for s in (-1,1):
            arc = [(x+s*r*cos(k*pi/8),spring+r*sin(k*pi/8)) for k in range(5)]
            f.face([(a,d,b) for a,b in [(x+s*r,h)]+arc[::-1]][::-s],mat)
        f.face([(x-.5*p,d+.001,h-.02),(x+.5*p,d+.001,h-.02),(x+.5*p,d+.001,h),(x-.5*p,d+.001,h)],'Imposta')


def balcón(f, x, z, p, s, tono, rng, tela, abierto=False):
    """One terrace: open below a blind, or glazed in by its owners."""
    f.box(x,-.17*s,z+.05*s,.98*p,.36*s,.08*s,'Imposta')
    placa(f,x,-.008,z+.5*s,.84*p,.82*s,vidrio(rng))
    kind = rng.random()
    if kind < .24 and not abierto:
        f.box(x,-.17*s,z+.24*s,.96*p,.34*s,.32*s,tono)
        f.box(x,-.17*s,z+.66*s,.95*p,.33*s,.54*s,rng.choice(vidrios[:3]+['Cristalera 0']))
        for i in range(4):
            f.box(x+.95*p*(i/3-.5),-.34*s,z+.66*s,.04*s,.03*s,.54*s,'Blanco')
        f.box(x,-.17*s,z+.955*s,.98*p,.37*s,.06*s,'Blanco')
        return
    f.box(x,-.33*s,z+.22*s,.98*p,.045*s,.3*s,tono if not abierto else 'Hierro')
    f.box(x,-.33*s,z+.4*s,.98*p,.03*s,.03*s,'Aluminio')
    if kind < .84:
        toldo(f,x,-.02,z+.99*s,.96*p,rng.choice((.46,.5,.36))*s,rng.choice((.2,.3,.36))*s,tela if rng.random() < .88 else rng.choice(('Beige','Azul','Naranja','Blanco')),rng.choice((1,1,1,5)))
    elif kind < .93:                                       # washing
        for i in range(4):
            placa(f,x+p*(-.3+.2*i),-.36*s,z+(.62-.03*(i%2))*s,.14*p,.26*s,rng.choice(('Blanco','Blanco','Celeste','Rojo','Amarillo','Rosa')))


def bloque(f, w, l, n, rng, s=.5, tono='Ladrillo', bajos='tiendas', techo='azotea', tela='Toldo', fine=True):
    """A block of flats, its front at -d: shops or an arcade, terraces with blinds, a tiled or a lived-in roof."""
    low = 1.08*s if bajos else .3*s
    top = low+n*s
    back = .62 if bajos == 'arcos' else 0.
    f.box(0.,l/2,(top+low)/2,w,l,top-low,tono)
    f.box(0.,(l+back)/2,low/2-.2,w,l-back,low+.4,tono)
    m = max(3,3*round(w/(3.6*s)))
    p = w/m
    for i in range(m if bajos else 0):
        x = w*((i+.5)/m-.5)
        if i%6 == 4:
            placa(f,x,back-.012,.45*s,.62*p,.88*s,'Imposta')
            placa(f,x,back-.02,.42*s,.4*p,.8*s,vidrios[3])
            continue
        placa(f,x,back-.012,.42*s,.86*p,.7*s,vidrio(rng,True))
        if bajos == 'tiendas':
            f.box(x,-.03,.86*s,.9*p,.06,.17*s,rng.choice(('Rojo','Azul','Verde','Blanco','Amarillo','Gris oscuro','Naranja')))
            if fine and rng.random() < .5:
                toldo(f,x,-.06,.8*s,.88*p,.5*s,.18*s,rng.choice(('Rojo','Verde','Beige','Azul','Toldo')),rng.choice((1,5)))
    if bajos == 'arcos':
        arcos(f,w,low,m,'Imposta' if tono != 'Revoco blanco' else 'Ladrillo claro')
    for j in range(n):
        z = low+j*s
        f.box(0.,l/2,z,w+.03,l+.03,.08*s,'Imposta')
        for i in range(m):
            x = w*((i+.5)/m-.5)
            if i%3 == 1:
                balcón(f,x,z,p,s,tono,rng,tela)
                continue
            placa(f,x,-.02,z+.53*s,.56*p,.62*s,'Imposta')
            placa(f,x,-.026,z+.53*s,.46*p,.52*s,vidrio(rng))
            shut = rng.choice((0.,0.,.2,.3,.52))*s
            if shut:
                placa(f,x,-.032,z+.79*s-shut/2,.46*p,shut,'Persiana')
            if fine and rng.random() < .14:
                f.box(x+.1*p,-.08*s,z+.13*s,.3*p,.14*s,.17*s,'Blanco')
    for q in (-1,1):                                       # the ends, with one or two lines of windows
        g = f.child(q*w/2,l/2,0.,90.*q)
        for j in range(n):
            for x in (-.24*l,.22*l):
                placa(g,x,-.02,low+(j+.55)*s,.3*s,.46*s,'Imposta')
                placa(g,x,-.026,low+(j+.55)*s,.22*s,.38*s,vidrio(rng))
    if techo == 'teja':
        tejado(f,w,l,top,.2*l,tono,rng.choice(('Teja','Teja vieja')))
    else:
        azotea(f,w,l,top,rng,tono,s/.5)
    return top


def torre(f, w, n, rng, tono, franjas, s=.5):
    """A coloured point block of the newer quarters: four fronts with corner terraces and bands of colour."""
    low = 1.1*s
    top = low+n*s
    f.box(0.,0.,top/2-.2,w,w,top+.4,tono)
    f.box(0.,0.,low-.02,w+.16,w+.16,.07,'Hormigón')
    for q in range(4):                                     # the back cannot be seen
        g = f.child(w/2*sin(q*pi/2),-w/2*cos(q*pi/2),0.,90.*q)
        for i in range(4):
            placa(g,w*((i+.5)/4-.5),-.012,.46*s,.2*w,.76*s,vidrio(rng,True) if i%2 else rng.choice(cristaleras))
        if q == 2:
            continue
        for j in range(n):
            z = low+j*s
            g.box(0.,-.012,z,w+.03,.03,.07*s,'Blanco')
            placa(g,0.,-.006,z+.5*s,.16*w,.98*s,franjas[(j//2+q)%len(franjas)])
            for u in (-.17,.17):
                placa(g,u*w,-.016,z+.54*s,.13*w,.56*s,vidrio(rng))
            for u in (-.37,.37):
                placa(g,u*w,-.01,z+.5*s,.2*w,.8*s,vidrio(rng))
                g.box(u*w,-.13*s,z+.04*s,.24*w,.28*s,.07*s,'Blanco')
                g.box(u*w,-.255*s,z+.22*s,.24*w,.035,.32*s,franjas[(j+q)%len(franjas)] if (j+q)%3 else 'Blanco')
                if rng.random() < .3:
                    toldo(g,u*w,-.02,z+.98*s,.22*w,.42*s,.24*s,rng.choice(('Beige','Naranja','Toldo','Blanco')))
    for x,d,a,b in ((0.,-w/2+.03,w,.06),(0.,w/2-.03,w,.06),(-w/2+.03,0.,.06,w-.12),(w/2-.03,0.,.06,w-.12)):
        f.box(x,d,top+.12,a,b,.26,franjas[0])
    f.box(0.,0.,top+.01,w-.06,w-.06,.03,'Grava')
    f.box(.1*w,.1*w,top+.3,.42*w,.42*w,.6,tono)
    f.box(.1*w,.1*w,top+.62,.47*w,.47*w,.05,'Blanco')
    for i in range(3):
        f.shape([(-.36*w+.26*w*i,-.36*w,top+.06),(-.14*w+.26*w*i,-.36*w,top+.06),(-.14*w+.26*w*i,-.14*w,top+.24),(-.36*w+.26*w*i,-.14*w,top+.24)],[(0,1,2,3)],'Placa solar')
    return top


# Every block: name, x, d of the middle of the front, turn, width, depth, storeys, storey height, wall, ground floor, roof, blinds.
casas = [
    ('Fila baja A',-13.4,-49.6,2.,9.6,2.6,5,.5,'Ladrillo claro','tiendas','azotea','Toldo'), ('Fila baja B',-3.55,-49.9,3.,8.4,2.6,4,.5,'Revoco ocre','arcos','teja','Naranja'),
    ('Fila baja C',10.9,-50.,-1.,7.6,2.6,5,.5,'Ladrillo','arcos','azotea','Toldo'), ('Fila baja D',19.4,-49.7,-2.,8.6,2.6,4,.5,'Revoco blanco','tiendas','teja','Azul'), ('Fila baja E',-23.4,-49.4,2.,9.,2.6,4,.5,'Ladrillo oscuro','tiendas','teja','Toldo'),
    ('Fila última A',-10.6,-57.4,2.,8.6,2.7,4,.5,'Ladrillo naranja','tiendas','teja','Toldo'), ('Fila última B',-1.3,-57.4,1.,8.6,2.7,5,.5,'Ladrillo','tiendas','azotea','Toldo naranja'),
    ('Fila última C',14.3,-57.4,-1.,9.,2.7,4,.5,'Ladrillo claro','tiendas','azotea','Toldo'), ('Fila última D',-19.8,-57.,2.,8.4,2.7,5,.5,'Revoco','tiendas','azotea','Toldo'),
    ('Bloque norte',-17.6,-5.4,14.,9.4,2.4,7,.5,'Ladrillo claro','arcos','azotea','Toldo'), ('Bloque alto',-19.6,10.9,16.,10.4,2.4,6,.5,'Ladrillo oscuro','arcos','teja','Toldo'),
    ('Bloque sur',22.4,1.1,8.,9.4,2.4,6,.5,'Ladrillo naranja','arcos','azotea','Toldo naranja'),
    ('Casas centro A',-2.35,18.4,3.,5.2,2.2,3,.46,'Revoco','tiendas','teja','Toldo'),
    ('Casas teatro',-14.4,17.4,8.,5.4,2.,4,.44,'Ladrillo claro','tiendas','azotea','Toldo'),
    ('Casas estación A',12.6,20.6,-6.,6.2,2.,3,.45,'Ladrillo naranja','tiendas','azotea','Toldo'), ('Casas estación B',18.6,18.7,-9.,6.8,2.,5,.45,'Ladrillo','tiendas','teja','Toldo'), ('Casas estación C',26.,17.,-12.,7.,2.,5,.45,'Revoco ocre','tiendas','azotea','Azul')]
for _,x,d,turn,w,l,*_ in casas:
    solar(x,d,0.,l/2,w,l,turn)


torres = (-18.2,23.6,2.5,10,'Revoco',('Naranja','Amarillo')), (-14.3,27.,2.3,8,'Revoco blanco',('Rojo','Naranja')), (17.4,26.6,2.4,8,'Revoco',('Verde','Celeste')), (22.4,24.2,2.5,10,'Revoco blanco',('Azul','Celeste')), (12.6,28.6,2.1,7,'Revoco',('Rojo','Naranja'))
for i,(x,d,w,*_) in enumerate(torres):
    solar(x,d,0.,0.,w,w,14.*(-1)**i)


def manzanas(rng):
    for i,(x,d,w,n,tono,franjas) in enumerate(torres):
        torre(Frame('Torres de colores',x,d,town.base(d),14.*(-1)**i),w,n,rng,tono,franjas,.44)
    for name,x,d,turn,w,l,n,s,tono,bajos,techo,tela in casas:
        bloque(Frame(f'Bloques • {name}',x,d,nivel(x,d),turn),w,l,n,rng,s,tono,bajos,techo,tela,d > -56.)


# --- Tomás y Valiente ------------------------------------------------------------------------

teatro = -9.3,13.6,10.                            # x and d of the front, turn


def vela(f, u, v, h, wide, mat='Vela'):
    """A sail on a leaning mast, filled by the wind."""
    foot, tip = (u,v,0.), (u-.16*wide,v+.1,h)
    f.tube(foot,tip,.05,'Aluminio',.022,6)
    n, m = 9, 6
    def at(p, q):
        """p up the mast, q out along the boom."""
        long = wide*(1.-p)**.8
        return u-.16*wide*(.12+.86*p)+long*q, v+.1*p-.42*wide*sin(pi*q*.86)*(1.-.8*p)*.55, .34+(h-.42)*p+.06*q
    f.shape([at(j/n,k/m) for j in range(n+1) for k in range(m+1)],[(j*(m+1)+k,j*(m+1)+k+1,(j+1)*(m+1)+k+1,(j+1)*(m+1)+k) for j in range(n) for k in range(m)],mat)
    for p,q in ((0.,1.),(.5,1.)):
        f.tube(at(p,0.),at(p,q),.014,'Aluminio',n=3)
    f.tube(tip,(u+1.1*wide,v-.1,0.),.008,'Hierro',n=3)


def centro_de_arte():
    """The arts centre: a white hall, a glazed foyer, a fly tower and a row of sails before the entrance."""
    x, d, turn = teatro
    f = Frame('Centro Tomás y Valiente',x,d,nivel(x,d),turn)
    f.box(0.,2.6,.8,6.6,4.2,2.,'Revoco blanco')
    f.box(0.,2.6,1.83,6.72,4.32,.09,'Imposta')
    f.box(-1.5,3.,2.1,2.5,2.6,2.3,'Revoco ocre')
    f.box(-1.5,3.,3.27,2.6,2.7,.08,'Imposta')
    f.box(1.5,3.4,2.05,2.2,2.2,.5,'Ladrillo')
    f.box(1.5,3.4,2.33,2.3,2.3,.06,'Imposta')
    for i in range(4):
        f.box(.8+.5*i,3.,2.42,.3,.5,.2,'Zinc')
    f.box(0.,.34,.62,6.2,.56,1.3,'Imposta')
    for i in range(10):                                    # the foyer
        u = -2.7+.6*i
        placa(f,u,.04,.62,.54,1.14,cristaleras[i%3])
        f.box(u-.3,.03,.62,.045,.05,1.24,'Aluminio')
    f.box(0.,.02,1.27,6.4,.8,.07,'Blanco')
    for i in range(10):
        placa(f,-2.7+.6*i,.49,1.58,.4,.26,cristaleras[(i+1)%3])
    for i,mat in enumerate(('Rojo','Amarillo','Azul','Verde')):       # posters
        placa(f,-2.6+.5*i,1.69,2.4,.34,.8,mat)
    for i,(h,wide) in enumerate(((2.5,1.15),(3.1,1.4),(3.7,1.66))):   # the sails, the highest beside the roundabout
        vela(f,-2.3+1.75*i,-1.1-.25*i,h,wide)
    for i in range(3):
        f.box(0.,-.12-.16*i,.09-.03*i,6.3+.3*i,.2,.2-.06*i,'Losa')
    for u in (-2.,1.8):
        f.light('Vestíbulo',(u,-.55,.9),16.,.2,'ffd9a4')
    f.light('Velas',(.6,-2.9,.4),46.,.2,'fff0dc',(.8,-1.2,1.8))


solar(teatro[0],teatro[1],0.,2.3,7.,5.,teatro[2])


# --- The station -----------------------------------------------------------------------------

def vagón(f, l, cabina=0, k=.86):
    """A car of the white and red suburban train, along x. cabina=1 rounds off the end at +x, -1 the other."""
    def corte(x, wide, h):
        return [(x,y*wide*k,(.16+(z-.16)*h)*k) for y,z in ((-.46,.16),(.46,.16),(.5,.4),(.5,.96),(.4,1.14),(.16,1.2),(-.16,1.2),(-.4,1.14),(-.5,.96),(-.5,.4))]
    a, b = -l/2, l/2
    rows = [corte(a,1.,1.),corte(b,1.,1.)]
    if cabina > 0:
        rows = [corte(a,1.,1.),corte(b-.5,1.,1.),corte(b-.12,.94,.8),corte(b,.86,.46)]
    elif cabina < 0:
        rows = [corte(a,.86,.46),corte(a+.12,.94,.8),corte(a+.5,1.,1.),corte(b,1.,1.)]
    n = len(rows[0])
    for r,(p,q) in enumerate(zip(rows,rows[1:])):
        nose = cabina and (r > 0 if cabina > 0 else r < 2)
        for i in range(n):
            j = (i+1)%n
            mat = 'Tren rojo' if i in (1,9) else 'Tren blanco'
            if nose:
                mat = 'Tren interior' if 2 <= i <= 8 and r == 1 else 'Tren rojo'
            f.face([p[i],q[i],q[j],p[j]],mat)
    f.face(rows[0][::-1],'Tren rojo' if cabina < 0 else 'Gris oscuro')
    f.face(rows[-1],'Tren rojo' if cabina > 0 else 'Gris oscuro')
    lo, hi = a+(.6 if cabina < 0 else .12), b-(.6 if cabina > 0 else .12)
    for s in (-1,1):
        g = f.child(0.,s*.5*k,0.,0. if s < 0 else 180.)
        for i in range(7):
            x = -s*(lo+(hi-lo)*(i+.5)/7)
            if i in (1,5):
                placa(g,x,-.012,.62*k,.44,.86*k,'Tren rojo')
                placa(g,x,-.02,.74*k,.3,.42*k,'Tren interior')
            else:
                placa(g,x,-.012,.74*k,.56,.34*k,'Vidrio 4')
    for x in (a+.75,b-.75):
        f.box(x,0.,.1*k,.9,.8*k,.16*k,'Gris oscuro')
    f.box(0.,0.,1.22*k,.5*l,.5*k,.07*k,'Gris')


def estación(rng):
    """The Cercanías line crosses the picture on the right, with a train at the platform."""
    f = Frame('Vía')
    z = lambda x,d: nivel(x,d) if d < fondo else town.base(d)+.03
    franja(f,vía,-1.,1.,lambda x,d: z(x,d)+.05,'Balasto')
    for i,p in enumerate(vía):
        if i%2 == 0:
            f.child(p[0],p[1],z(p[0],p[1])+.07,degrees(p[2])).box(0.,0.,0.,.13,1.2,.05,'Hormigón')
    for r in (-.36,.36):
        franja(f,vía,r-.028,r+.028,lambda x,d: z(x,d)+.12,'Zinc')
    long = 4.4
    step = long+.12
    walked, place = 0., []
    for p,q in zip(vía,vía[1:]):
        walked += hypot(q[0]-p[0],q[1]-p[1])
        place.append((walked,p))
    for k,(at,end) in enumerate(((5.4,-1),(5.4+step,0),(5.4+2*step,0),(5.4+3*step,1))):
        near = [min(place,key=lambda e: abs(e[0]-at-o))[1] for o in (-1.6,1.6)]
        (a,b,_), (c,e,_) = near
        m, y = (a+c)/2, (b+e)/2
        vagón(Frame('Cercanías',m,y,z(m,y)+.09,degrees(atan2(e-b,c-a))),long,end)
    for i in range(2,len(vía)-4,13):                       # masts and wires
        p = vía[i]
        g = Frame('Catenaria',p[0],p[1],z(p[0],p[1]),degrees(p[2]))
        g.tube((0.,-.98,0.),(0.,-.98,1.86),.032,'Zinc',n=5)
        g.tube((0.,-.98,1.68),(0.,.1,1.68),.016,'Zinc',n=4)
        g.tube((0.,-.98,1.36),(0.,-.2,1.66),.011,'Zinc',n=3)
    w = Frame('Catenaria')
    for p,q in zip(vía[2::6],vía[8::6]):
        for h in (1.46,1.66):
            w.tube((p[0],p[1],z(*p[:2])+h),(q[0],q[1],z(*q[:2])+h),.008,'Hierro',n=3)
    a = Frame('Andén')                                     # the platform on the far side, below its canopy
    part = [p for p in vía if 7.6 < p[0] < 22.]
    franja(a,part,-1.95,-.66,lambda x,d: z(x,d)+.33,'Losa')
    franja(a,part,-.78,-.66,lambda x,d: z(x,d)+.34,'Amarillo')
    for p,q in zip(part,part[1:]):
        (x0,d0), (x1,d1) = al_lado(p,-.66), al_lado(q,-.66)
        a.face([(x0,d0,z(x0,d0)),(x1,d1,z(x1,d1)),(x1,d1,z(x1,d1)+.33),(x0,d0,z(x0,d0)+.33)],'Hormigón')
        (x2,d2), (x3,d3) = al_lado(p,-.72), al_lado(q,-.72)
        a.face([(x2,d2,z(x2,d2)+1.62),(x3,d3,z(x3,d3)+1.62),(x3,d3,z(x3,d3)+1.8),(x2,d2,z(x2,d2)+1.8)],'Tren rojo')
    franja(a,part,-2.05,-.7,lambda x,d: z(x,d)+1.79,'Blanco')
    for p in part[3::8]:
        g = Frame('Andén',p[0],p[1],z(p[0],p[1])+.33,degrees(p[2]))
        g.tube((0.,1.5,0.),(0.,1.5,1.42),.04,'Tren rojo',n=6)
        g.beam((0.,1.5,1.2),(0.,.78,1.44),.04,.04,'Tren rojo')
        g.box(.5,1.55,.12,.5,.14,.03,'Madera')
    for i in (6,18,30):
        x, d = al_lado(part[min(i,len(part)-1)],-1.4)
        a.light('Luz del andén',(x,d,z(x,d)+1.5),9.,.12,'fff0d6')
    x, d = 10.7, 16.4                                      # the station building behind it
    g = Frame('Estación',x,d,nivel(x,d),-20.)
    g.box(0.,1.,.8,6.,2.,2.,'Ladrillo claro')
    g.box(0.,1.,1.84,6.2,2.2,.1,'Blanco')
    g.box(0.,1.05,2.2,2.2,1.6,.7,'Tren rojo')
    g.box(0.,1.05,2.58,2.4,1.8,.07,'Blanco')
    for i in range(9):
        placa(g,-2.64+.66*i,-.012,1.02,.5,1.1,cristaleras[i%3])
    g.face([(.24*cos(k*pi/7),.24,2.22+.24*sin(k*pi/7)) for k in range(14)],'Blanco')
    for a,l in ((1.2,.19),(2.5,.13)):
        g.beam((0.,.23,2.22),(l*cos(a),.23,2.22+l*sin(a)),.03,.01,'Negro')


solar(10.7,16.4,0.,1.,6.4,2.4,-20.)


# --- Park, market and court ------------------------------------------------------------------

almendros = []


def parque(rng):
    """The park on the left: almond trees in blossom, a playground, benches, a kiosk and people on the lawns."""
    x, d, r = juegos
    f = Frame('Juegos',x,d,.11)
    for u,v,h in ((-.9,.5,.9),(-.2,.7,.7)):                # a small castle with slides
        for a in (-.22,.22):
            for b in (-.22,.22):
                f.tube((u+a,v+b,0.),(u+a,v+b,h+.5),.025,'Amarillo',n=5)
        f.box(u,v,h-.18,.5,.5,.05,'Azul')
        f.shape([(u-.32,v-.32,h+.46),(u+.32,v-.32,h+.46),(u+.32,v+.32,h+.46),(u-.32,v+.32,h+.46),(u,v,h+.84)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Rojo')
        for s in (-1,1):
            f.beam((u+s*.24,v,h),(u+s*.24,v,h-.18),.44,.03,'Naranja')
    f.shape([(-1.1,.26,.72),(-.74,.26,.72),(-.74,-.7,.06),(-1.1,-.7,.06),(-1.12,.26,.84),(-1.12,-.7,.18),(-.72,.26,.84),(-.72,-.7,.18)],[(3,2,1,0),(4,5,3,0),(1,2,7,6)],'Celeste')
    for a in (-.55,.55):                                   # swings
        for b in (-.2,.2):
            f.tube((.7+a,-.55+b,0.),(.7+a,-.55,.85),.022,'Rojo',n=4)
    f.tube((.15,-.55,.85),(1.25,-.55,.85),.022,'Rojo',n=4)
    for a in (.42,.98):
        for b in (-.08,.08):
            f.tube((a+b,-.55,.85),(a+b,-.55,.24),.005,'Hierro',n=3)
        f.box(a,-.55,.23,.2,.1,.02,'Goma')
    for i in range(6):                                     # a climbing net
        a = i*pi/3
        f.tube((1.1+.42*cos(a),.75+.42*sin(a),0.),(1.1,.75,1.05),.012,'Azul',n=4)
        for h in (.3,.6):
            k = 1.-h/1.05
            f.tube((1.1+.42*k*cos(a),.75+.42*k*sin(a),h),(1.1+.42*k*cos(a+pi/3),.75+.42*k*sin(a+pi/3),h),.008,'Azul',n=3)
    k = Frame('Quiosco',-10.6,-34.4,.1,-24.)               # a bar with parasols
    for q in range(6):
        g = k.child(.74*sin(q*pi/3),-.74*cos(q*pi/3),0.,60.*q)
        placa(g,0.,0.,.2,.86,.4,'Verde')
        placa(g,0.,0.,.66,.82,.52,'Farol' if q in (0,1,5) else 'Beige')
        g.face([(-.62,-.32,.94),(.62,-.32,.94),(0.,.74,1.34)],'Toldo' if q%2 else 'Blanco')
    for u,v in ((-1.6,-.9),(-.3,-1.7),(1.3,-1.4),(-2.1,.4)):
        sombrilla(k.child(u,v),rng.choice(('Rojo','Naranja','Toldo')))
    m = Frame('Meriendas')                                 # families on rugs
    for u,v,tela in ((-9.6,-24.4,'Rojo'),(-8.,-20.6,'Azul'),(-3.4,-22.4,'Amarillo'),(-3.2,-29.8,'Celeste'),(-11.2,-22.8,'Lila'),(-7.6,-30.4,'Naranja'),(-6.,-17.6,'Verde')):
        g = m.child(u,v,.1,rng.uniform(-40.,40.))
        for i in range(4):
            g.box(-.33+.22*i,0.,.008,.22,.6,.016,'Blanco' if i%2 else tela)
        for a in (.4,2.,3.6,5.2)[:rng.choice((3,4))]:
            sentado(g.child(.46*cos(a),.4*sin(a),.01,degrees(a)-90.),rng)
        g.box(.06,.05,.06,.14,.1,.1,'Madera')
    b = Frame('Bancos')
    for line,_ in sendas:
        for i in range(4,len(line)-3,7):
            p = line[i]
            s = 1 if i%2 else -1
            x, d = al_lado(p,s*.62)
            if float(verde(x,d)) > .05:
                banco(b.child(x,d,.1,degrees(p[2])+(180. if s < 0 else 0.)))


def plantar(rng):
    """Almond trees in loose rows, plane trees along the streets, pines and shrubs between."""
    f = Frame('Troncos')
    draw, near = Random(311), []
    for _ in range(9000):
        x, d = draw.uniform(-25.,23.), draw.uniform(-42.6,-8.)
        h = draw.uniform(1.8,2.5) if d > -34. else draw.uniform(1.7,2.1)
        if abs(x) > lens.reach(d)+1.2 or -2.9 < lado(x,d) < 8. or float(verde(x,d)) < .3 or hypot(x,d) < 13.2:
            continue
        if ((x-claro[0])/claro[2])**2+((d-claro[1])/claro[3])**2 < 1. or min(hypot(x-7.7,d+32.4),hypot(x-19.1,d+31.8)) < 2.3 or any(hypot(x-a,d-b) < .47*(h+c) for a,b,c in near):
            continue
        near.append((x,d,h))
    near += [(-9.3,-21.2,2.3),(-5.1,-19.4,2.1),(-11.9,-26.6,2.2)]                    # a few stand alone on the grass
    for x,d,h in near:
        kind = draw.random()
        g = f.child(x,d,.1,draw.uniform(0.,360.))
        if abs(x) > 17. and kind < .4:
            pino(g,h*1.12,.46*h,rng)
        elif kind < .84:
            almendros.append((x,d,h))
            almendro(g,h,rng)
        else:
            árbol(g,h*1.05,.46*h,rng,'Plátano' if kind < .94 else 'Encina',10,fans=16,fine=.72)
    def fila(line, off, step, kind, start=2, h=1.9, end=0):
        for i in range(start,len(line)-end,step):
            x, d = al_lado(line[i],off)
            if abs(x) > lens.reach(d)+1.5 or hypot(x,d) < anillo+.9 or float(bordillo(x,d)) < .3 or float(fuera(x,d)) < .75 or d > frontera(x)-.4:
                continue
            g = f.child(x,d,nivel(x,d),rng.uniform(0.,360.))
            if kind == 'Almendro':
                almendros.append((x,d,h))
                almendro(g,h*rng.uniform(.9,1.1),rng)
            else:
                árbol(g,h*rng.uniform(.9,1.12),.42*h,rng,kind,9,fans=15,fine=.72)
    fila(avenida,-2.5,4,'Almendro',9,1.95)
    fila(avenida,2.5,5,'Plátano',9,1.6)
    fila(norte,-1.6,3,'Plátano',5)
    fila(norte,1.6,3,'Plátano',6)
    fila(sur,1.6,3,'Plátano',5,1.8)
    fila(sur,-1.6,3,'Almendro',7,1.9)
    fila(baja,1.4,3,'Plátano',1,1.7)
    fila(ultima,1.2,3,'Plátano',1,1.7)
    fila(primera,-1.35,4,'Plátano',1,1.5)
    fila(primera,1.35,4,'Almendro',3,1.6)
    for a,h in ((168.,1.9),(190.,1.7),(203.,1.7),(-36.,1.6),(-48.,1.6),(12.,1.8),(28.,1.9),(42.,1.8),(142.,1.8),(128.,1.9)):      # round the roundabout
        x, d = 10.6*cos(radians(a)), 10.6*sin(radians(a))
        if float(bordillo(x,d)) > .5:
            almendros.append((x,d,h))
            almendro(f.child(x,d,.06),h,rng)
    for x,d,h,kind in ((-2.6,14.4,1.9,'Plátano'),(-3.9,15.6,2.,'Plátano'),(-1.3,16.,1.8,'Plátano'),(3.6,18.2,1.6,'Plátano'),(-12.6,9.4,2.,'Encina'),(-4.4,10.8,1.8,'Almendro'),(-10.4,10.4,1.9,'Almendro'),(-6.6,10.2,1.7,'Almendro'),
                       (10.2,3.2,1.9,'Plátano'),(12.6,5.6,2.,'Plátano'),(15.2,3.4,1.9,'Plátano'),(9.6,8.6,1.8,'Almendro'),(12.6,1.2,1.8,'Almendro'),(14.4,2.6,1.9,'Almendro'),(17.2,5.6,2.,'Plátano'),(4.6,-12.6,1.8,'Plátano'),(7.2,-11.6,1.9,'Plátano'),(9.9,-10.6,1.8,'Plátano'),(12.8,-9.9,1.9,'Plátano'),(15.4,-9.2,1.9,'Plátano'),(-14.6,1.2,2.1,'Pino'),(-17.2,2.4,2.3,'Pino'),(-21.,1.2,2.4,'Pino'),(-12.,-1.2,1.9,'Almendro'),(-11.4,-8.2,1.9,'Almendro')):
        g = f.child(x,d,nivel(x,d),rng.uniform(0.,360.))
        if kind == 'Pino':
            pino(g,h,.44*h,rng)
        elif kind == 'Almendro':
            almendros.append((x,d,h))
            almendro(g,h,rng)
        else:
            árbol(g,h,.42*h,rng,kind,9,fans=15,fine=.72)
    X, D = np.random.default_rng(5).uniform((-25.,-43.),(25.,10.),(3400,2)).T
    room, small = verde(X,D), []
    for x,d,r in zip(X.tolist(),D.tolist(),room.tolist()):
        if r > .16 and abs(x) < lens.reach(d)+1. and all(hypot(x-a,d-b) > .4*c for a,b,c in near) and all(hypot(x-a,d-b) > .95 for a,b in small):
            small.append((x,d))
            if len(small)%3:
                mata(f.child(x,d,.1),rng.uniform(.17,.27),rng,rng.choice(('Encina','Plátano')),rng.choice((None,None,0,1,2,4,6)))
            else:
                g = Frame('Terrace flowers • parque')
                tone = rng.choice((0,1,2,3,4,5,6))
                for _ in range(9):
                    flores(g,x+rng.gauss(0.,.17),d+rng.gauss(0.,.13),.1,rng,tone,1.1)
    g = Frame('Terrace flowers • mediana')                 # the median of the avenue
    line = [p for p in avenida if -43. < p[1] < -13.2]
    for i,p in enumerate(line):
        for j in range(4):
            x, d = al_lado(p,rng.uniform(-.26,.26))
            if float(mediana(x,d)) > .1:
                flores(g,x,d+rng.uniform(-.28,.28),.12,rng,(0,4,1,3,5,6)[(i//4)%6],1.15)
        if i%4 == 1 and float(mediana(p[0],p[1])) > .3:
            árbol(f.child(p[0],p[1],.12),1.35,.36,rng,'Encina',6,fans=9)


def mercadillo(rng):
    """The street market beside the avenue: rows of stalls under striped canopies."""
    f = Frame('Mercadillo')
    k, spots = 0, []
    for row in range(6):
        d = ferial[0]+1.5+2.72*row
        for i in range(9):
            x = float(np.interp(d,[p[1] for p in avenida[::-1]],[p[0] for p in avenida[::-1]]))+4.2+1.5*i+.35*(row%2)
            k += 1
            if x > 14.7 or float(bordillo(x,d)) < 1.2 or k%11 == 5:
                continue
            g = f.child(x,d,.06,rng.uniform(-3.,3.))
            tone = ('Rojo','Toldo','Naranja','Azul','Verde','Amarillo','Lila')[(i+2*row)%7]
            for u in (-.58,.58):
                for v in (-.3,.3):
                    g.tube((u,v,0.),(u,v,.62),.014,'Aluminio',n=3)
            for side in (-1,1):
                for j in range(6):
                    a, b = -.64+1.28*j/6, -.64+1.28*(j+1)/6
                    mat = tone if j%2 else 'Blanco'
                    g.face([(a,0.,.84),(b,0.,.84),(b,side*.46,.62),(a,side*.46,.62)][::-side],mat)
                    g.face([(a,side*.46,.55),(b,side*.46,.55),(b,side*.46,.62),(a,side*.46,.62)][::-side],mat)
            g.box(0.,-.12,.14,1.12,.4,.28,rng.choice(('Madera','Beige','Blanco')))
            goods = rng.choice((('Rojo','Naranja','Amarillo','Verde','Verde','Lila'),('Blanco','Azul','Rosa','Rojo','Marino','Celeste'),('Cobre','Beige','Cobre','Madera','Amarillo','Naranja')))
            for j in range(6):
                g.box(-.46+.184*j,-.14,.3+.02*(j%2),.16,.32,.07,rng.choice(goods))
            persona(g.child(rng.uniform(-.3,.3),.2,0.,180.),rng)
            for u in (-.36,.36):
                g.box(u,-.43,.52,.05,.05,.05,'Bombilla')
            for _ in range(rng.choice((0,1,1,2))):
                spots.append((x+rng.uniform(-.6,.6),d-rng.uniform(.62,1.1)))
    for i in range(56):
        spots.append((rng.uniform(5.,15.),ferial[0]+1.5+2.72*rng.randrange(6)-rng.uniform(.85,1.5)))
    for x,d in spots:
        if float(bordillo(x,d)) > .4:
            persona(f.child(x,d,.07,rng.uniform(0.,360.)),rng)
    for i in range(9):                                     # the vans of the traders
        coche(f.child(16.1,-26.2+1.72*i,.08,rng.uniform(-5.,5.)),1.2,rng.choice(('Blanco','Blanco','Beige','Celeste')),True)
    g = Frame('Terraza',8.5,-10.4,.06,14.)                 # a bar with its tables
    g.box(0.,.5,.42,1.9,.9,.84,'Verde')
    g.box(0.,.5,.88,2.2,1.2,.06,'Blanco')
    placa(g,0.,.04,.5,1.6,.44,'Farol')
    toldo(g,0.,.03,.84,2.,.5,.16,'Rojo',8)
    for u,v in ((-3.4,-.2),(-2.2,-.9),(-1.9,.4),(-.9,-1.3),(.5,-1.4),(1.9,-.8),(2.2,.4),(3.4,-.3),(4.6,.2),(-4.5,.5)):
        sombrilla(g.child(u,v),('Rojo','Toldo','Naranja')[int(abs(u))%3],.46,.68)
        for a in (.3,2.5):
            persona(g.child(u+.3*cos(a),v+.3*sin(a),0.,degrees(a)+90.),rng,.32)


def polideportivo(rng):
    """The court in the quarter, with goals, a fence and a few rows of seats."""
    x, d, w, l, turn = pista
    f = Frame('Pista',x,d,.1,turn)
    losa(f,[(-w/2-.4,-l/2-.4),(w/2+.4,-l/2-.4),(w/2+.4,l/2+.4),(-w/2-.4,l/2+.4)],.01,'Caucho','Hormigón claro')
    losa(f,[(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)],.022,'Pista')
    def line(a, b, c, e, t=.028):
        s = hypot(c-a,e-b)
        u, v = (e-b)/s*t, -(c-a)/s*t
        f.face([(a-u,b-v,.03),(a+u,b+v,.03),(c+u,e+v,.03),(c-u,e-v,.03)][::-1],'Blanco')
    a, b = w/2-.3, l/2-.3
    for p,q in (((-a,-b),(a,-b)),((a,-b),(a,b)),((a,b),(-a,b)),((-a,b),(-a,-b)),((0.,-b),(0.,b))):
        line(*p,*q)
    for s,c in ((0.,1.),(-1,1.9),(1,1.9)):
        arc = [(s*a+c*cos(t*pi/12+(pi/2 if s > 0 else -pi/2)),c*sin(t*pi/12+(pi/2 if s > 0 else -pi/2))) for t in range(13 if s else 25)]
        for p,q in zip(arc,arc[1:]):
            line(*p,*q)
    for s in (-1,1):                                       # goals
        for v in (-.55,.55):
            f.tube((s*a,v,0.),(s*a,v,.66),.022,'Blanco',n=5)
            f.tube((s*(a+.3),v,0.),(s*a,v,.66),.012,'Gris',n=3)
        f.tube((s*a,-.55,.66),(s*a,.55,.66),.022,'Blanco',n=5)
    for i in range(23):                                    # the fence at the back and on the left
        u = -w/2-.4+(w+.8)*i/22
        f.tube((u,l/2+.4,0.),(u,l/2+.4,1.05),.016,'Verde',n=3)
    for i in range(16):
        v = -l/2-.4+(l+.8)*i/15
        f.tube((-w/2-.4,v,0.),(-w/2-.4,v,1.05),.016,'Verde',n=3)
    for h in (.35,.7,1.05):
        f.tube((-w/2-.4,l/2+.4,h),(w/2+.4,l/2+.4,h),.008,'Verde',n=3)
        f.tube((-w/2-.4,-l/2-.4,h),(-w/2-.4,l/2+.4,h),.008,'Verde',n=3)
    for j in range(3):                                     # seats
        f.box(w/2+.9+.32*j,0.,.12+.14*j,.32,l*.8,.24+.28*j,'Hormigón')
        for i in range(14):
            if rng.random() < .45:
                persona(f.child(w/2+.86+.32*j,l*.8*((i+.5)/14-.5),.24+.28*j,90.),rng,.32)
    for u,v,turn in ((-3.4,-1.,20.),(-1.4,1.2,60.),(1.2,-1.6,200.),(2.6,.8,240.),(-4.9,.1,-90.),(4.9,-.1,90.),(.4,2.4,180.),(-2.2,-2.6,10.),(3.4,-2.2,220.)):
        persona(f.child(u,v,.03,turn),rng,.38)
    for u,v,s in ((-w/2-.5,l/2+.5,-45.),(w/2+.5,l/2+.5,-135.)):       # floodlights
        g = f.child(u,v,0.,s)
        g.tube((0.,0.,0.),(0.,0.,3.),.045,'Zinc',.028,6)
        g.box(0.,-.06,3.05,.5,.1,.24,'Gris oscuro')
        g.box(0.,-.12,3.05,.42,.02,.17,'Farol')
        g.light('Foco de la pista',(0.,-.3,2.95),90.,.2,'eef2ff',(0.,-3.6,0.))


# --- Traffic, lamps and people ----------------------------------------------------------------

def tráfico(rng):
    """Cars keep to the right and go round the fountain against the clock."""
    f = Frame('Tráfico')
    for a,r,kind in ((-112.,8.98,''),(-96.,7.98,'taxi'),(-83.,8.98,'bus'),(-58.,7.98,''),(-44.,8.98,'van'),(-22.,7.98,''),(8.,8.98,''),(30.,7.98,'taxi'),(62.,8.98,''),(104.,7.98,'van'),(133.,8.98,''),(158.,7.98,''),(178.,8.98,''),(204.,7.98,''),(222.,8.98,'taxi'),(236.,7.98,'')):
        g = f.child(r*cos(radians(a)),r*sin(radians(a)),.02,a+90.)
        if kind == 'bus':
            autobús(g,2.3,'Azul')
        else:
            coche(g,rng.uniform(.98,1.08),'Blanco' if kind == 'taxi' else rng.choice(pintura),kind == 'van',kind == 'taxi')
    taken = []
    def calle(line, off, places, van=.18):
        for t in places:
            p = line[max(0,min(len(line)-1,round(t*(len(line)-1))))]
            x, d = al_lado(p,off)
            if any(hypot(x-a,d-b) < c for a,b,c in taken):
                continue
            taken.append((x,d,1.25))
            coche(f.child(x,d,.02,degrees(p[2])+(180. if off < 0 else 0.)),rng.uniform(.98,1.08),rng.choice(pintura),rng.random() < van,rng.random() < .1)
    p = avenida[round(.52*len(avenida))]
    autobús(f.child(*al_lado(p,1.5),.02,degrees(p[2])),2.3,'Rojo')
    taken.append((*al_lado(p,1.5),2.1))
    calle(avenida,-.8,(.13,.24,.37,.49,.66,.82))           # the line runs towards the viewer: its right-hand side is on our left
    calle(avenida,-1.55,(.18,.3,.43,.58,.74))
    calle(avenida,.8,(.1,.2,.33,.45,.6,.78))
    calle(avenida,1.55,(.15,.27,.4,.54,.7,.86))
    calle(norte,.55,(.2,.34,.52))
    calle(norte,-.55,(.26,.44,.6))
    calle(sur,.55,(.18,.36,.55))
    calle(sur,-.55,(.12,.28,.47,.62))
    calle(baja,.42,(.2,.33,.56,.72))
    calle(baja,-.42,(.26,.42,.63,.8))
    calle(ultima,.38,(.24,.36,.47,.7))
    calle(ultima,-.38,(.3,.42,.64,.77))
    calle(primera,.42,(.24,.4,.63,.78))
    calle(primera,-.42,(.3,.47,.7))
    for i in range(6):                                     # taxis in front of the station
        coche(f.child(9.4+1.25*i,12.1-.52*i,nivel(9.4,11.)+.02,-22.),1.02,'Blanco',taxi=True)
    for i in range(5):                                     # parked beside the station and the arts centre
        coche(f.child(16.1-.1*i,3.2+1.05*i,nivel(16.,3.2+1.05*i)+.01,172.),1.02,rng.choice(pintura),rng.random() < .2)
    for i in range(4):
        coche(f.child(-13.4+1.15*i,8.9-.36*i,nivel(-13.,8.9)+.01,72.),1.02,rng.choice(pintura),rng.random() < .15)
    s = Frame('Tráfico')
    way = curva([(1.42,11.5),(1.5,13.),(1.9,17.),(2.5,22.4)],.5)
    for i,off in ((3,.45),(9,-.45),(15,.45)):
        x, d = al_lado(way[i],off)
        coche(s.child(x,d,town.base(d)+.07 if d > fondo else .02,degrees(way[i][2])+(0. if off > 0 else 180.)),.98,rng.choice(pintura))


def farolas(rng):
    """Street lamps. About every other one is a real light."""
    f = Frame('Farolas')
    for i,a in enumerate((-124.,-104.,-66.,-46.,-28.,14.,38.,62.,122.,146.,170.,196.,216.)):
        x, d = 10.05*cos(radians(a)), 10.05*sin(radians(a))
        if float(bordillo(x,d)) > .1:
            farola(f.child(x,d,.06,a+180.),1.7,(1,),58. if i%2 == 0 else 0.)
    for i,p in enumerate(avenida[14:-6:7]):
        if float(mediana(p[0],p[1])) > .2:
            farola(f.child(p[0],p[1],.12,degrees(p[2])+90.),1.6,(-1,1),52. if i%2 == 0 else 0.)
    for line,sides in ((norte,(1,-1)),(sur,(1,-1)),(baja,(1,-1)),(ultima,(1,))):
        for i,p in enumerate(line[7::8]):
            s = sides[i%len(sides)]
            x, d = al_lado(p,s*(1.35 if line in (norte,sur) else 1.1))
            if abs(x) < lens.reach(d)+1. and float(bordillo(x,d)) > .1 and float(fuera(x,d)) > .2:
                farola(f.child(x,d,.06,degrees(p[2])+90.*s),1.5,(1,),44. if i%2 == 0 else 0.)
    for line,_ in sendas:
        for i,p in enumerate(line[6::9]):
            x, d = al_lado(p,.56)
            if float(verde(x,d)) > .04 and abs(x) < lens.reach(d)+.5:
                farola(f.child(x,d,.1,degrees(p[2])+90.),1.05,(1,),30. if i%2 == 0 else 0.)
    for x,d,w in ((6.2,-26.4,1),(11.4,-26.4,1),(6.,-18.,1),(11.,-18.,1),(16.,-22.,1),(9.4,-12.2,0),(14.4,-13.,1),(10.4,4.6,1),(14.2,6.4,1),(-5.4,11.,1),(-10.6,9.2,0),(-1.6,15.,1),(3.4,15.6,1)):
        farola(f.child(x,d,nivel(x,d),20.),1.5,(-1,1),46. if w else 0.)


def paseantes(rng):
    spots = [(-10.7,-3.2,2),(-10.4,2.2,2),(-10.6,-5.4,3),(-9.4,-10.6,2),(-3.4,-11.6,2),(3.6,-11.4,3),(6.4,-10.8,2),(10.4,-6.4,2),(11.6,-7.6,2),(10.9,.4,2),(12.,2.8,3),(14.2,4.8,2),(10.6,6.,2),(13.6,8.4,3),(11.2,9.4,2),(8.8,7.4,1),(9.2,2.2,2),(8.9,4.4,2),(11.2,7.6,3),(12.8,7.,2),(14.4,8.4,1),(7.4,9.6,2),(6.4,10.6,2),(9.9,10.4,2),(15.,6.8,2),
             (-6.,11.6,3),(-8.2,10.8,2),(-10.,11.4,2),(-7.4,12.1,2),(-4.6,12.4,2),(-2.4,13.2,2),(-1.2,14.6,2),(3.4,13.2,1),(4.2,17.4,2),(-3.4,-16.4,2),(-5.2,-15.6,1),(-7.8,-19.8,2),(-9.8,-24.6,2),(-12.2,-29.6,2),(-4.,-32.9,2),(-9.2,-29.8,1),
             (-14.4,-33.8,2),(-6.4,-40.,2),(-15.6,-23.8,2),(-13.4,-18.2,2),(-6.2,-27.2,3),(-4.6,-25.6,2),(-4.2,-27.4,2),(-6.9,-24.6,2),(-10.2,-36.2,3),(-12.,-35.4,2),(-2.4,-24.,1),(-1.,-29.6,2),(3.6,-19.2,2),(4.,-24.6,2),(4.9,-30.,2),(5.8,-34.6,1),
             (-15.,-46.7,2),(-9.6,-46.8,2),(-4.,-47.,2),(9.4,-47.2,2),(14.6,-47.2,2),(-12.,-50.5,2),(-3.2,-50.8,3),(10.,-51.,2),(16.,-51.,2)]
    gente([e for e in spots if float(bordillo(*e[:2])) > .05 and float(fuera(*e[:2])) > .12 or e[1] > fondo],rng)


# --- The town and what lies behind ------------------------------------------------------------

def san_esteban(h):
    """San Esteban seen from the west: a brick church with a slate spire."""
    b = city_parts()
    w, l, e = .36*h, .86*h, .3*h
    b.block(0.,l/2,e/2,w,l,e,'brick')
    b.add([(-.56*w,-.01*h,e),(.56*w,-.01*h,e),(0.,-.01*h,e+.16*h),(-.56*w,l,e),(.56*w,l,e),(0.,l,e+.16*h)],[(0,3,5,2),(4,1,2,5)],'redtile')
    b.face([(-.5*w,-.002*h,e),(.5*w,-.002*h,e),(0.,-.002*h,e+.15*h)],'brick')
    b.block(0.,-.012*h,.12*h,.14*h,.03*h,.24*h,'stone')
    bd._pane(b,0.,0.,0,.03*h,0.,0.,.08*h,.18*h,'smoke')
    bd._pane(b,0.,0.,0,.012*h,0.,.29*h,.07*h,.09*h,'honey')
    for s in (-1,1):                                       # aisles and buttresses
        b.block(s*.66*w,.54*l,.1*h,.34*w,.8*l,.2*h,'brick')
        b.add([(s*.5*w,.13*l,.27*h),(s*.86*w,.13*l,.19*h),(s*.86*w,.95*l,.19*h),(s*.5*w,.95*l,.27*h)],[(0,1,2,3)[::s]],'redtile')
        for i in range(4):
            b.block(s*.84*w,(.2+.22*i)*l,.1*h,.03*h,.03*h,.2*h,'stone')
    x, y, t = -.5*w-.075*h, .06*h, .17*h
    bd._shaft(b,x,y,0.,.62*h,t,'brick','stone',3,'cool',clock=True)
    bd._head(b,x,y,.62*h,t,.38*h,'needle','slate','brick')
    return b


def noria(h):
    """The big wheel of the fair, with coloured cabins and bulbs."""
    b, n = city_parts(), 20
    r, z = .45*h, .52*h
    bulbs = [bd._spark(t,8.) for t in ('ff5a4a','ffc04a','5ad0ff','ff6ad0','8aff7a')]
    cabins = 'd9443a','efb83c','2f7fb8','d9669a','4a9a5a'
    for y in (-.045*h,.045*h):
        for q,t in ((1.,.0075),(.62,.004)):
            ring = [(q*r*cos(k*pi/n),y,z+q*r*sin(k*pi/n)) for k in range(2*n)]
            for p,e in zip(ring,ring[1:]+ring[:1]):
                b.tube(p,e,1.25*t*h,'c93a32' if q == 1. else 'f4f0e8',n=4)
        for k in range(n):
            a = 2*pi*k/n
            b.tube((0.,y,z),(r*cos(a),y,z+r*sin(a)),.0036*h,'f4f0e8',n=3)
        for s in (-1,1):
            b.tube((s*.24*h,1.9*y,0.),(0.,y,z),.016*h,'2f69a8',n=5)
    for k in range(n):
        a = 2*pi*(k+.5)/n
        x, v = (r+.012*h)*cos(a), z+(r+.012*h)*sin(a)
        b.block(x,0.,v-.022*h,.042*h,.06*h,.044*h,cabins[k%5])
        b.block(x,0.,v+.006*h,.05*h,.068*h,.012*h,'f4f0e8')
    for k in range(3*n):
        a = 2*pi*k/(3*n)
        b.block(r*cos(a),-.06*h,z+r*sin(a),*([.016*h]*3),bulbs[(k//3)%5])
        if k%3 == 0:
            for q in (.3,.62,.82):
                b.block(q*r*cos(a),-.055*h,z+q*r*sin(a),*([.012*h]*3),bulbs[(k//3+1)%5])
    b.tube((0.,-.08*h,z),(0.,.08*h,z),.03*h,'efb83c',n=8)
    return b


def feria(h, seed=4):
    """Tents, a carousel, a drop tower, a swing ride and strings of bulbs around the wheel."""
    b, r = city_parts(), Random(seed)
    tones = 'd9443a','efb83c','2f7fb8','d9669a','4a9a5a','e07a35'
    def tent(x, y, w, k, tone):
        lathe(b,x,y,[(0.,.5*w),(.34*k,.5*w)],'f3ece0',10)
        for i in range(10):
            a, c = 2*pi*i/10, 2*pi*(i+1)/10
            b.face([(x+.56*w*cos(a),y+.56*w*sin(a),.33*k),(x+.56*w*cos(c),y+.56*w*sin(c),.33*k),(x,y,k)],tone if i%2 else 'f7f1e6')
        for i in range(10):
            a = 2*pi*i/10
            b.block(x+.57*w*cos(a),y+.57*w*sin(a),.33*k,*([.03*h]*3),bd._spark(r.choice(('ffc04a','ff6a5a','7ad8ff')),6.))
    for x,y,w,k,tone in ((-1.5,-.5,.62,.5,0),(-.86,-.95,.5,.42,1),(1.42,-.62,.66,.54,2),(.72,-1.05,.46,.4,3),(2.2,-.2,.5,.42,4),(-2.2,.1,.5,.44,5),(.05,-1.25,.4,.34,2),(-1.9,-1.1,.4,.34,3),(2.8,.3,.44,.38,0),(1.95,-1.05,.38,.34,1)):
        tent(x*h/2,y*h/2,w*h/2,k*h/2,tones[tone])
    x = 1.05*h
    b.block(x,.1*h,.38*h,.05*h,.05*h,.76*h,'e07a35')        # the drop tower
    for i in range(9):
        b.block(x,.1*h-.03*h,(.06+.08*i)*h,.016*h,.012*h,.03*h,bd._spark('ff6ad0' if i%2 else '7ad8ff',8.))
    lathe(b,x,.1*h,[(.5*h,.07*h),(.56*h,.07*h)],'2f7fb8',8)
    lathe(b,x,.1*h,[(.76*h,.05*h),(.82*h,.004*h)],'d9443a',6)
    x = -1.02*h                                            # the chair ride
    b.tube((x,.1*h,0.),(x,.1*h,.36*h),.02*h,'efb83c',n=6)
    lathe(b,x,.1*h,[(.34*h,.2*h),(.38*h,.21*h),(.45*h,.02*h)],'d9443a',12)
    for i in range(12):
        a = 2*pi*i/12
        b.tube((x+.19*h*cos(a),.1*h+.19*h*sin(a),.35*h),(x+.28*h*cos(a),.1*h+.28*h*sin(a),.13*h),.0024*h,'f4f0e8',n=3)
        b.block(x+.2*h*cos(a),.1*h+.2*h*sin(a),.36*h,*([.014*h]*3),bd._spark('ffc04a',8.))
    for i in range(26):
        b.block((-1.6+3.2*i/25)*h,-.82*h+.02*h*sin(3.*i),.17*h,*([.013*h]*3),bd._spark(('ffc04a','ff6a5a','7ad8ff','8aff7a')[i%4],7.))
    return b


def nave(w, l, h, tone, stripe, teeth=0):
    """An industrial hall of pale sheet metal: a band of colour, loading doors and a low gable or a saw-tooth roof."""
    b, n = city_parts(), max(3,round(w/(1.5*h)))
    b.block(0.,0.,h/2,w,l,h,tone)
    b.block(0.,-l/2-.01*h,.84*h,w*1.004,.05*h,.2*h,stripe)
    for i in range(n):
        x, a = w*((i+.5)/n-.5), .27*w/n
        b.face([(x-a,-l/2-.03*h,0.),(x+a,-l/2-.03*h,0.),(x+a,-l/2-.03*h,.56*h),(x-a,-l/2-.03*h,.56*h)],'honey' if i%3 == 1 else '5d6874')
    for i in range(teeth):
        y, z = l*(i/teeth-.5), l*((i+1)/teeth-.5)
        b.face([(-w/2,y,h),(w/2,y,h),(w/2,y,1.42*h),(-w/2,y,1.42*h)],'93a9b6')
        b.face([(-w/2,y,1.42*h),(w/2,y,1.42*h),(w/2,z,h),(-w/2,z,h)],'c3c8c8')
        for s in (-1,1):
            b.face([(s*w/2,y,h),(s*w/2,z,h),(s*w/2,y,1.42*h)][::s],tone)
    if not teeth:
        e = .52*l
        b.add([(-.505*w,-e,h),(.505*w,-e,h),(.505*w,e,h),(-.505*w,e,h),(-.505*w,0.,1.3*h),(.505*w,0.,1.3*h)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],'dfe2de')
    return b


def silos(h, count=4):
    b = city_parts()
    for i in range(count):
        lathe(b,.36*h*i,0.,[(0.,.17*h),(.86*h,.17*h),(h,.03*h)],'dcdfda',10)
    b.block(.18*h*(count-1),0.,1.02*h,.36*h*count,.08*h,.05*h,'8d959b')
    return b


def ciudad():
    """The old centre with San Esteban right of the middle, the fair behind it and industrial halls at the edge of the plain."""
    t = town
    t.avenue([(2.5,22.4),(3.3,29.),(4.9,38.),(6.4,45.)],1.9)
    hitos = []
    def stand(parts, u, d, size, name, turn=0., flood=.3, half=1., haze=None, clear=.12):
        """A landmark that is size frame metres high and appears at u."""
        k = 1./lens.scale(d,t.base(d))
        t.put(parts,u*k,d,turn,name=name,scale=size*k,flood=flood,haze=haze,clear=clear)
        hitos.append((u,d,half))
    stand(san_esteban(1.),6.5,45.,3.1,'San Esteban',.3,.45,1.4,.06)
    stand(noria(1.),3.6,66.,3.3,'Noria',.42,0.,1.6,.06)
    stand(feria(1.),3.5,62.6,2.5,'Recinto ferial',.1,.4,2.6,.06,.02)
    for x,d,w,*_ in torres:
        t.reserve(x,d,w+1.2,w+1.2,0.)
    for u,d,h,w,tone in ((-14.4,46.,2.1,.72,'d98a4a'),(-12.6,52.,1.9,.66,'c9604a'),(-17.6,42.,2.2,.7,'7a9aa6'),(-8.4,56.,1.6,.58,'d0764a'),(-7.3,60.,1.35,.52,'e0b45a'),(9.6,54.,1.7,.6,'e0b45a'),(11.2,60.,1.5,.54,'c9604a'),(14.6,46.,2.1,.7,'d98a4a'),(18.4,50.,1.8,.66,'c9604a')):
        k = 1./lens.scale(d,t.base(d))
        t.put(bd.skyscraper(h*k,w*k,style='slab',crown='flat',tone=tone,pitch=.3*t.size(d)+.04,storey=.42*t.size(d)+.05,podium=False),u*k,d,.3,name='Torres nuevas',clear=.2)

    def barrio(x, d):
        r, u = t.rng.random(), x*lens.scale(d)
        for v,far,half in hitos[:2]:                       # low ground before the landmarks
            if abs(u-v) < half and far-18. < d < far:
                return 'old' if v > 5. and d < far-4. else 'square' if d > far-6. else 'villas' if r < .5 else 'park'
        if hypot(u-6.2,.13*(d-38.)) < 3.2:
            return 'old' if r < .93 else 'square'
        if d > 57.:                                        # low houses, so that the land behind them shows
            return 'villas' if r < .4 else 'old' if r < .74 else 'park' if r < .86 else 'quarter'
        if d < 32.:
            return 'quarter' if r < .58 else 'estate' if r < .74 and abs(u) > 8. else 'park' if r < .86 else 'quarter'
        return 'quarter' if r < .44 else 'estate' if r < .72 else 'villas' if r < .8 else 'park' if r < .92 else 'square'
    t.fill(barrio,walls=('c9754a','b8643f','d9b48c','a85a3e','e6dcc8','cf8a5e','e0b678'),roofs=('b5653f','a3573a','c27c55','a9a39a','b5653f'),roof=('hip','flat','flat','gable'),old=('gable','gabled','hip'),
           rise=.17,floors=(3,4,4,5),slabs=(5,6,7,8),trees=('4d6638','6b8245','3c5736','7f8f4d','d9b0bc'),paving='b0a294',crops=('cdb86c','d8c27a','b8ab5c'),lit=.36,lamps=5,leafy=.85,pines=.24,apron=.5,
           where=lambda x,d: d > frontera(x),fit=True)
    t.stats()


def cerro_monumento(h):
    """The Sacred Heart on its shaft, with the convent beside it."""
    b, wall = city_parts(), 'f3ead8'
    b.block(0.,0.,.06*h,.5*h,.3*h,.12*h,wall)
    b.block(0.,0.,.18*h,.3*h,.2*h,.14*h,wall)
    b.block(0.,0.,.5*h,.13*h,.12*h,.56*h,wall)
    b.block(0.,0.,.8*h,.17*h,.15*h,.04*h,wall)
    lathe(b,0.,0.,[(.82*h,.05*h),(.92*h,.04*h),(.96*h,.028*h),(h,.006*h)],wall,8)
    b.tube((-.1*h,0.,.91*h),(.1*h,0.,.91*h),.017*h,wall,n=5)
    b.block(-.78*h,.1*h,.12*h,.6*h,.3*h,.24*h,'d9a878')
    b.add([(-1.12*h,-.07*h,.24*h),(-.44*h,-.07*h,.24*h),(-.44*h,.27*h,.24*h),(-1.12*h,.27*h,.24*h),(-1.0*h,.1*h,.33*h),(-.56*h,.1*h,.33*h)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],'redtile')
    b.block(-.5*h,.02*h,.2*h,.1*h,.1*h,.4*h,'d9a878')
    return b


def horizonte_seco():
    """Behind the town: wheat and dotted olive groves, the Cerro de los Ángeles and the pale gypsum hills along the Jarama."""
    land = bd.plain('Llano',9,near=85.,far=130.,level=town.base(85.)-.03,top=horizonte+.0005,turn=.24,shrink=.4,cell=(11.,7.),haze=(.12,.3),fill=False,woods=0.,villages=0.)
    land.fill(kinds=lambda x,d: 'field',paving='a99b72',lamps=0,leafy=.1,glow=.06,crops=('e6c05c','d9b04e','edd07c','c9a24a','a3a052','cf9a4c'))
    draw = Random(506)                                     # the industrial estate. Nearer than this the flats would hide it
    tones, stripes = ('f6f3ec','eceeec','e6ebee','f3ecdc'), ('2f69a8','c93a32','3f8a56','e07a35','56626e','efb83c')
    for k,d in enumerate((91.4,95.2)):
        x = -lens.reach(d)-1.+1.9*k
        while x < lens.reach(d)+1.:
            w, y = draw.uniform(2.6,4.6), d+draw.uniform(-.5,.5)
            u = (x+.5*w)*lens.scale(y,land.base(y))
            if not 5.6-.35*w < u < 7.5+.35*w:              # the spire of San Esteban stands clear
                bd.put(nave(w,draw.uniform(1.5,2.1),draw.uniform(.52,.7),draw.choice(tones),stripes[draw.randrange(6)],draw.choice((0,0,3,4))),'Naves industriales',x+.5*w,y,land.base(y)-.02,.12,haze=.14,paint=True)
            x += w+draw.uniform(.6,1.5)
    for x,d,h,count in ((-22.4,93.2,1.25,4),(-8.4,93.4,1.1,3),(14.6,93.2,1.4,5)):
        bd.put(silos(h,count),'Silos',x,d,land.base(d)-.02,.12,haze=.14,paint=True)
    r = Random(77)
    b = city_parts()
    for u0,d0,w,rows,turn in ((-19.,99.5,10.,4,.12),(-10.2,99.,8.,3,.06),(-7.6,109.,9.,3,.14),(1.2,99.5,7.,3,.1),(2.2,110.,8.,3,.1),(7.6,93.,6.,6,.12),(9.4,111.,9.,3,.1),(14.6,99.5,9.,3,.1),(19.6,108.,10.,4,.12),(-16.,113.,10.,3,.1),(24.,99.,8.,4,.1),(-24.6,109.,8.,4,.1)):
        x0 = u0/lens.scale(d0,land.base(d0))
        for i in range(round(w/.72)):
            for j in range(rows):                          # wide rows, or they would run together in this flat view
                u, v = .72*i-.5*w, 3.6*j
                x, d = x0+u*cos(turn)-v*sin(turn)+r.gauss(0.,.07), d0+u*sin(turn)+v*cos(turn)+r.gauss(0.,.2)
                if d > 128.:
                    continue
                s, z = .165*r.uniform(.8,1.2), land.base(d)
                lathe(b,x,d,[(z-.02,.5*s),(z+.5*s,s),(z+1.2*s,.7*s),(z+1.5*s,.1*s)],r.choice(('5a6b40','6a7d4c','4f6138','788858')),5,r.random())
    bd.put(b,'Olivares',0.,0.,0.,haze=.16,paint=True)
    pie = horizonte
    cerro = bd.hills('Cerro de los Ángeles',[(-31.,.12),(-20.,.2),(-12.6,.26),(-9.4,.34),(-7.6,.6),(-6.2,1.0),(-5.2,1.3),(-4.5,1.36),(-3.8,1.26),(-2.6,.8),(-1.2,.36),(1.6,.16),(6.,.14),(14.,.24),(22.,.2),(31.,.16)],
                     134.,pie+.0008,haze=.26,woods=('4f6a45','96935c'),canopy=.05,seed=6,detail=.7,lights=(40,-30.,30.))
    x, e, z = cerro.crest(-4.7)
    k = 1./lens.scale(134.,-6.)
    bd.put(cerro_monumento(1.),'Monumento',x,e-.3,z-.03,.2,haze=.12,flood=.7,paint=True,scale=1.05*k)
    bd.mountains('Cerros de yeso',[(-31.,.4),(-24.,.5),(-19.,.36),(-15.,.5),(-12.4,.36),(-9.,.46),(-6.6,.4),(-4.,.5),(-1.4,.62),(.6,.48),(2.6,.6),(4.8,.44),(7.2,.62),(9.6,.76),(11.8,.6),(14.,.8),(17.,.62),(21.,.8),(31.,.5)],
                 156.,pie-.0004,haze=.3,sky=.08,rugged=.5,rock=('e9ddc8','c7b394'),cover=('cdbb94','b3a87c'),treeline=.2,mist=.3,seed=15,detail=.8)
    bd.hills('Páramo de la Alcarria',[(-31.,.74),(-22.,.8),(-14.,.7),(-8.,.78),(-2.,.88),(4.,.8),(9.,.94),(14.,1.06),(19.,1.),(31.,.9)],204.,pie-.001,haze=.52,sky=.14,woods=('6d7a78','9a9a86'),seed=21,detail=.6)


# ---------------------------------------------------------------------------------------------

rng = Random(1979)
group('09  •  La fuente')
fuente(rng)
isla_verde(rng)
en_escaleras(rng)
group('10  •  Parque, mercado y calles')
plantar(rng)
suelo()
marcas()
parque(rng)
mercadillo(rng)
polideportivo(rng)
group('11  •  Bloques')
manzanas(rng)
group('12  •  Centro Tomás y Valiente')
centro_de_arte()
group('13  •  Estación')
estación(rng)
group('14  •  Tráfico y gente')
tráfico(rng)
farolas(rng)
paseantes(rng)
group('15  •  Fuenlabrada')
ciudad()
group('16  •  Llano y horizonte')
bd.air(day='c9d8ea')
horizonte_seco()
finish()

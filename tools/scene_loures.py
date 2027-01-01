"""Loures. The Vasco da Gama Bridge over the Tagus, from above the salt marsh at the mouth of the Trancão towards the south-east (bearing about 140 degrees).

Laid out in real metres and drawn as an eye 100 m up would see it, see minis(). The evening light comes from the right, the west.
In front the marsh with its creeks, the walkway of Loures and the sheds of the fishermen, then the cable-stayed span and the viaduct
that runs away to Samouco, on the right Parque Tejo and the Parque das Nações, behind the estuary the low shore of Montijo and Alcochete
with the Arrábida. Drawn nearer the middle than they are: the Parque das Nações by 23 to 32 degrees, the Arrábida by 22, Palmela by 10
and Alcochete by 8. The marsh lies a kilometre nearer to the bridge than it does, the viaducts bend more than the real ones.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 12., 3.6
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
olho, foco = 100., 52.3                             # height of the eye in real metres, and the size in the frame of a metre seen from one metre away
horizonte, outra_margem = .425, 9400.               # the true horizon in the frame, the distance of the far shore
costa = horizonte+foco*olho/outra_margem/lens.rise  # where the water ends in the frame
mar = lens.recede(6.,0.,98.,costa)


# --- Real metres to the model ----------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


_d = np.linspace(-78.,98.,1000)
_real = np.array([foco*olho/((lens.see(0.,d,mar(d))[1]-horizonte)*lens.rise) for d in _d.tolist()])


def longe(D):
    """Depth in the model of a real distance."""
    return np.interp(D,_real,_d)


def minis(X, D, Z=0.):
    """The points of the model that show real points where the eye would see them. The water is level in the real place
    and falls away in the model, so that the flat estuary climbs to the horizon."""
    d = longe(D)
    x, z = lens.at(foco*X/D,horizonte-foco*(Z-olho)/D/lens.rise,d)
    return x, d, z


def mini(x, d, z=0.):
    """One such point, as plain numbers."""
    return tuple(map(float,minis(x,d,z)))


def escala(D):
    """Metres of the model for one real metre at a distance."""
    d = float(longe(D))
    return foco/D/lens.scale(d,mar(d))


CUBE = ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6))


class Real(Frame):
    """A frame laid out in metres of the real place. grow draws its contents larger than life."""
    def __init__(self, name, x, d, z=0., turn=0., grow=1.):
        super().__init__(name,*mini(x,d,z),turn)
        self.name, self.at, self.turn, self.grow, self.unit = name, (x,d,z), turn, grow, escala(d)*grow

    def there(self, x, d, z):
        a, g = radians(self.turn), self.grow
        return self.at[0]+g*(x*cos(a)-d*sin(a)), self.at[1]+g*(x*sin(a)+d*cos(a)), self.at[2]+g*z

    def p(self, x, d, z):
        return xyz(*mini(*self.there(x,d,z)))

    def child(self, x=0., d=0., z=0., turn=0., name=None):
        return Real(name or self.name,*self.there(x,d,z),self.turn+turn,self.grow)

    def tube(self, a, b, radius, mat, end=None, n=7):
        super().tube(a,b,radius*self.unit,mat,None if end is None else end*self.unit,n)

    def box(self, x, d, z, w, length, h, mat):
        self.shape([(x+i*w*.5,d+j*length*.5,z+k*h*.5) for k in (-1,1) for j in (-1,1) for i in (-1,1)],CUBE,mat)


def small(name, x, d, z=0., turn=0.):
    """A plain frame for people, birds and boats at a real point, and the metres of the model for one real metre there."""
    return Frame(name,*mini(x,d,z),turn), escala(d)


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Betão da ponte','e9e1d0','c9bda7'), ('Betão do tabuleiro','ddd6c8','b9ae9c'), ('Betão sombra','a39a8e','7d756b'), ('Betão','cdc6b8','a0988a'),
        ('Asfalto','75747a','5b5a61'), ('Tábua clara','cdb791','a8916c'), ('Tábua','b7a07c','917a59'), ('Tábua escura','94805f','6d5b43'), ('Estaca','74644e','504234'),
        ('Casca','75604a','4d3d2e'), ('Cal','f6f1e6','dbd3c3'), ('Creme','efdfbe','d1ba90'), ('Tijolo','b96f4f','8f4f38'), ('Telha','c06a45','964a2f'), ('Pedra','d8cdb8','b3a78f'), ('Canas','cdb27e','a68a58')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.01))
for name,tone in (
        ('Branco','fbf8f0'), ('Encarnado','c8352b'), ('Azul','2467a8'), ('Azul claro','69aed2'), ('Azul escuro','22395a'), ('Verde','2f7d55'), ('Amarelo','f3c33e'), ('Laranja','ea772c'), ('Rosa forte','dd6b8c'), ('Lilás','9e8fc6'),
        ('Turquesa','3ab1ab'), ('Cinza','b9b7b0'), ('Preto','26262b'), ('Pele','dba078'), ('Pele morena','ae7450'), ('Pele clara','edbb98'), ('Cabelo','3a2a22'), ('Cabelo claro','a8804e'), ('Borracha','2b2b2f'), ('Sombra','40372f'),
        ('Flamingo','f4b0aa'), ('Flamingo vivo','e96f6d'), ('Pena branca','fbf7ef'), ('Pena preta','2c2a2e'),
        ('Asa escarlate','f1545d'), ('Pena rosa','ffd8cb')):
    surface(name,tone,.6)
surface('Tirante','fdfbf5',.5)
surface('Ferro','4a5054',.42,.4)
surface('Inox','ccd1d2',.3,.5)
surface('Vidro escuro','2b3a48',.16,.35)
surface('Vidro de torre','6f94ad',.14,.35,('4d6f8c',(1.2,1.2,2.4),.001))
surface('Vela','f6ead0',.72)
surface('Vela ocre','c9793f',.74,texture=('a95c2e',(2.,2.,2.),.004))
surface('Luz de popa','ffe7b2',.32,glow=7.)
surface('Luz vermelha','ff3a2c',.32,glow=6.)
surface('Luz verde','36e79a',.32,glow=5.)

vidros = []
for i,(base,shade,tint,gain) in enumerate((
        ('5b7a90','35485c','986549',.02), ('697a86','37404f','c78747',.05), ('4e657a','2d3445','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.6), ('5a4d45','2c2428','ef9340',1.2), ('676260','2d2b34','ffd291',2.1))):
    vidros.append('Vidro %d'%i)
    bs = surface(vidros[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)
for name,tone,shade,tint,hours in (
        ('Candeeiro','f2ead6','cfc4aa','ffd9a0',dict(dawn=2.,day=.1,evening=1.6,dusk=6.,night=8.)),
        ('Coroa','bcd0d8','8fa9b6','ffe9c2',dict(dawn=.5,day=.04,evening=.7,dusk=1.6,night=2.4))):
    bs = surface(name,tone,.2,.1,(shade,(5.,5.,3.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',hours[phase],frame)

for family,tones in (
        ('Caniço',('4d5a30','65743a','83903f','a3a44c','bfae5c','d2bb74','e6d29a')),
        ('Sapal',('4b5636','5f6b3c','788245','929250','aa9c58','bfa868','d3bd86')),
        ('Salicórnia',('54432f','6c4b3a','834f42','985d48','a9704f','bd8f62','d2b283')),
        ('Pinheiro',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Choupo',('31502f','446836','5a803d','739647','8fab55','abbf68','c6d083'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


PANES = ('Vidro de torre',)*11+(vidros[0],)*4+(vidros[1],)*3+(vidros[2],vidros[3],vidros[5])


def glow(at, watts, radius, tone, name, toward=None, **share):
    """A lamp at a real point that follows its own hours, given as share of its power by phase."""
    ob = lamp(name,xyz(*mini(*at)),watts,radius,tone,xyz(*mini(*toward)) if toward else None)
    ob.visible_glossy = False                       # the pools would mirror a bright disc
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.2,dusk=.8,night=1.)|share)[phase],frame)


# --- Plan geometry, all in real metres --------------------------------------------------------

def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[-1][:2]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def to_line(X, D, line, wide=None):
    """Distance from a polyline, less its half width at that place, and on which side of it: positive to its right."""
    best, side = np.full(np.shape(X),1e9), np.zeros(np.shape(X))
    for i,((a,b,*_),(c,e,*_)) in enumerate(zip(line,line[1:])):
        u, v = c-a, e-b
        t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v+1e-9),0.,1.)
        r = np.hypot(X-a-t*u,D-b-t*v)-(0. if wide is None else wide[0]+(wide[1]-wide[0])*(i+t)/(len(line)-1))
        side = np.where(r < best,(X-a)*v-(D-b)*u,side)
        best = np.minimum(best,r)
    return best, side


def inland(X, D, line):
    """Signed distance from a shore, positive on its right."""
    r, side = to_line(X,D,line)
    return np.where(side > 0.,r,-r)


beira = curve([(-560,640),(-420,628),(-330,652),(-240,690),(-170,704),(-110,676),(-60,694),(-12,664),(30,618),(52,566),(68,512),(98,456),(158,404),(240,366),(400,318),(560,280)],12.)
parque = curve([(620,320),(520,344),(420,374),(285,424),(205,456),(154,496),(126,552),(120,622),(130,722),(158,880),(192,1080),(212,1300),(220,1500),(224,1660),(250,1740),(312,1880),(372,2120),(420,2500),(540,3300),(1120,5200),(2500,9300)],24.)
esteiros = [(curve(points,9.),wide) for points,wide in (
    ([(-30,712),(-45,640),(-75,590),(-62,540),(-85,490),(-72,440),(-20,405),(-8,350),(-50,320),(-60,280),(-20,262),(-24,234),(26,222),(58,202),(80,176)],(9.5,2.7)),
    ([(66,570),(40,520),(50,470),(20,440),(38,395),(70,370),(62,325),(95,300),(88,262),(62,240),(84,205),(118,180)],(6.5,1.7)),
    ([(-190,722),(-170,640),(-205,580),(-180,520),(-150,480),(-165,420),(-130,385),(-100,360),(-118,310),(-88,270),(-96,235),(-70,205),(-84,176)],(8.5,2.2)),
    ([(-330,664),(-300,590),(-262,560),(-270,500),(-232,450),(-240,400),(-190,360),(-186,300),(-150,268),(-154,220)],(6.,1.3)),
    ([(-150,480),(-120,500),(-108,540),(-124,580)],(3.4,1.)), ([(20,440),(-8,452),(-20,490),(-6,520)],(2.8,.9)), ([(95,300),(130,322),(150,360),(196,364)],(3.2,1.)), ([(-58,280),(-78,300),(-76,330)],(2.2,.8)),
    ([(-20,262),(4,276),(2,300),(22,312)],(1.8,.7)), ([(62,240),(38,250),(40,268)],(1.6,.6)), ([(26,222),(16,204),(-6,196)],(1.7,.7)), ([(-8,350),(16,356),(28,342)],(2.,.7)), ([(-96,235),(-116,226),(-124,204)],(1.8,.7)))]
passadico = curve([(-31,184),(-14,214),(13,245),(29,285),(17,330),(-15,372),(-42,420),(-45,478),(-20,534),(16,556),(46,528),(72,474),(92,436),(148,478),(180,503),(204,526)],1.3)
mirante = curve([(-20,534),(-38,574),(-34,622),(-56,650)],1.3)


def inland_edge(X):
    """Distance of the edge of the marsh along the river."""
    line = np.array(sorted(p[:2] for p in beira if p[0] < 30.))
    return np.interp(X,line[:,0],line[:,1])


def from_path(X, D):
    return np.minimum(to_line(X,D,passadico[::9])[0],to_line(X,D,mirante[::9])[0])


def relevo(X, D):
    """The marsh: height over the water in metres, distance inside its shore, distance from the nearest creek, and what grows there."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    wild = bd._fractal(X/31.,D/40.,3,4)
    dentro = inland(X,D,beira)+13.*wild
    creek = np.full(X.shape,1e9)
    for line,wide in esteiros:
        creek = np.minimum(creek,to_line(X,D,line,wide)[0])
    creek = creek+2.6*bd._fractal(X/9.,D/11.,5,3)
    # Threads of water that drain the marsh at ebb tide, and pools that the spring tide leaves behind.
    thread = np.abs(bd._fractal(X/27.,D/38.,9,3))
    runnel = np.where(creek < 32.,ease((.045-thread)/.03),0.)*np.clip((540.-D)/160.,0.,1.)
    pool = ease((bd._fractal(X/21.,D/27.,51,3)-.37)/.07)*(creek > 9.)*(dentro > 16.)
    plateau = 1.35+.4*bd._fractal(X/19.,D/23.,11,3)-.8*runnel-2.1*pool
    flats = .2+.6*bd._fractal(X/24.+.3*D/40.,D/46.,13,4)-.011*np.maximum(0.,-dentro)
    Z = flats+(plateau-flats)*ease((dentro+2.)/8.)
    bed = np.minimum(Z,-.9+.05*np.minimum(0.,creek))
    Z = bed+(Z-bed)*ease((creek+.6)/4.)
    shelf = 1.4+2.6*ease((bd._fractal(X/16.,D/20.,15,2)+.1)/.4)
    bare = np.maximum(np.maximum(1.-ease((creek-shelf)/1.8),1.-ease((dentro-5.)/6.)),ease((pool-.02)/.2))
    tone = bd._fractal(X/12.,D/15.,24,3)
    red = ease((bd._fractal(X/40.,D/52.,21,4)+.25*tone+.16*np.exp(-((creek-7.)/5.)**2)-.12)/.3)
    straw = ease((bd._fractal(X/52.,D/64.,22,4)+.2*tone-.1)/.26)
    reeds = canavial(X,D)*(creek > 3.)*(dentro > 10.)*(1.-pool)
    return Z, dentro, creek, dict(Grao=np.full(X.shape,.6),Vasa=np.maximum(bare,.8*runnel),Salicornia=.85*red*(1.-reeds),Palha=.8*straw*(1.-red),Canico=reeds)


def canavial(X, D):
    """Where the reed beds stand: in the wetter hollows, along the edge of the river and in the corners next to the viewer."""
    n = bd._fractal(X/50.,D/58.,31,3)
    corner = .34*ease((236.-D)/40.)*ease((np.abs(X+6.)-34.)/22.)
    return ease((n-.02+corner-.14*(D > 430.)+.2*np.exp(-((D-inland_edge(X)+26.)/16.)**2)*(X < -60.))/.12)


def relevo_do_parque(X, D):
    """Parque Tejo and the city behind it: height, distance from the shore."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    dentro = inland(X,D,parque)
    mound = np.exp(-((X-265.)/90.)**2-((D-640.)/120.)**2)*11.+np.exp(-((X-300.)/110.)**2-((D-1000.)/210.)**2)*13.
    Z = -1.5+4.7*ease((dentro+3.)/9.)+(mound+1.2*bd._fractal(X/60.,D/90.,41,3))*ease((dentro-16.)/60.)
    return Z+.03*np.maximum(0.,dentro-260.)*(D > 1700.), dentro


# --- Ground ----------------------------------------------------------------------------------

def shaded(tree, out, label, scale, low, high, span=(.34,.66), detail=4.):
    """Blend a mottled tone over a colour where a field of the mesh says so."""
    add, link = tree.nodes.new, tree.links.new
    share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
    share.attribute_name = label
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., detail
    for e,(at,tone) in zip(shade.color_ramp.elements,((span[0],low),(span[1],high))):
        e.position, e.color = at, color(tone)
    link(noise.outputs['Fac'],shade.inputs[0])
    link(share.outputs['Fac'],mix.inputs[0])
    link(out,mix.inputs[1])
    link(shade.outputs[0],mix.inputs[2])
    return mix.outputs[0]


def ground_material(name, base, shade, looks, wet=None):
    tree = surface(name,base,.92,texture=(shade,(1.6,1.6,1.6),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in looks:
        out = shaded(tree,out,*look)
    tree.links.new(out,bs.inputs['Base Color'])
    if wet:
        share, rough = tree.nodes.new('ShaderNodeAttribute'), tree.nodes.new('ShaderNodeMapRange')
        share.attribute_name = wet
        rough.inputs['To Min'].default_value, rough.inputs['To Max'].default_value = .92,.36
        tree.links.new(share.outputs['Fac'],rough.inputs[0])
        tree.links.new(rough.outputs[0],bs.inputs['Roughness'])


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round(abs(b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def rows_at(tops):
    """Real distances of the ground that appears at these heights in the frame."""
    return foco*olho/((tops-horizonte)*lens.rise)


def sheet(name, X, D, Z, use, mat, fields, smooth=True):
    """A mesh over a grid of real points, with fields for its material."""
    n = X.shape[1]
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    x, d, z = (np.ravel(q)[used] for q in np.broadcast_arrays(*minis(X,D,Z)))
    ob = mesh(name,[xyz(*p) for p in np.stack((x,d,z),1).tolist()],back.reshape(-1,4).tolist(),mat,smooth)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).astype(np.float32).ravel()[used])
    return ob


def corners(mask, how=np.logical_or):
    """Whether any (or all) corners of the cells of a grid are marked."""
    return how(how(mask[:-1,:-1],mask[1:,:-1]),how(mask[1:,1:],mask[:-1,1:]))


def frame_grid(us, Ds):
    """Columns that stay even in the frame, widened towards the edges for the tabs."""
    U, D = np.meshgrid(us,Ds,indexing='ij')
    return U*D/foco, D


def lands():
    ground_material('Sapal solo','8b8f50','6b7440',(
        ('Grao',(7.5,7.5,7.5),'5a6635','aaa25d',(.4,.62)), ('Palha',(2.2,2.2,2.2),'a9934f','cdb877'), ('Salicornia',(2.6,2.6,2.6),'7c5140','b07e52'), ('Canico',(3.,3.,3.),'4f5c33','7b8344'), ('Vasa',(1.7,1.7,1.7),'51483c','83775f')),'Vasa')
    X, D = frame_grid(np.linspace(-25.4,31.,412),rows_at(spaced((1.07,.74,.0038),(.74,.62,.0028),(.62,.556,.0017))))
    Z, dentro, creek, looks = relevo(X,D)
    dry = corners(Z > -.35)
    marsh = corners(dentro > -4.)
    sheet('Sedge meadow',X,D,Z,dry & marsh,'Sapal solo',looks)
    sheet('Shore',X,D,Z,dry & ~marsh,'Sapal solo',looks)
    ground_material('Relvado','7f9d4e','5f7f3c',(('Seco',(1.8,1.8,1.8),'a59a55','c4b06c'), ('Cidade',(1.4,1.4,1.4),'b3a893','d2c7b0'), ('Margem',(4.,4.,4.),'8c7f6b','b8ab93'), ('Caminho',(3.,3.,3.),'cdbb99','e6d8ba')))
    X, D = frame_grid(np.linspace(6.,27.,170),rows_at(spaced((.76,.6,.0036),(.6,.5,.0022),(.5,.4366,.0014))))
    Z, dentro = relevo_do_parque(X,D)
    dry = ease((bd._fractal(X/70.,D/95.,43,3)+.02)/.25)*.8
    paths = np.maximum(1.-ease((to_line(X,D,passeio)[0]-3.4)/2.4),.9*(1.-ease((to_line(X,D,trilho)[0]-3.)/3.)))
    sheet('Bank',X,D,Z,corners(dentro > -4.),'Relvado',dict(Seco=dry,Cidade=ease((D-1420.)/160.),Margem=1.-ease((dentro-5.)/3.),Caminho=paths))


# --- The Tagus -------------------------------------------------------------------------------

def sea_material():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .012
    for slot,value in (('Roughness',.12),('Metallic',.25),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('24607f')
    ramp.color_ramp.elements[1].color = color('3f86a0')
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
    fall.attribute_name = 'Queda'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Baixio','7d9187'),('Vento','8fb8c6')):
        mix = add('ShaderNodeMixRGB')
        link(field(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        if label == 'Vento':
            # The ruffled water shows more of the low sky.
            for frame,phase in moments:
                key(mix.inputs[2],'default_value',color(dict(dawn='e3b9bc',day='a9cbd6',evening='e6b99c',dusk='8a7da6',night='33456f')[phase]),frame)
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
    link(field('Sol'),path.inputs[1])
    link(field('Alba'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.3,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f4fbfa')
    link(product(field('Espuma'),grain((5.,5.,1.),.2,.5)),surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


# Boats under way as (x, d, heading in the model, length), all in real metres. They leave a wake.
rumos = []


def river():
    """The estuary and the creeks in one sheet, from the foot of the picture to the far shore."""
    sea_material()
    rows = spaced((-69.,-24.,.42),(-24.,6.,.26),(6.,40.,.3),(40.,98.,.75))
    D = foco*olho/((np.array([lens.see(0.,d,mar(d))[1] for d in rows.tolist()])-horizonte)*lens.rise)
    scale = np.array([lens.scale(d,mar(d)) for d in rows.tolist()])
    reach = np.array([lens.reach(d)+2. for d in rows.tolist()])*scale
    t = np.linspace(0.,1.,206)[:,None]
    U = -reach+(reach+np.maximum(reach,31.))*t
    X, D = U*D/foco, np.broadcast_to(D,U.shape)
    d = np.broadcast_to(rows,U.shape)
    land, dentro, creek, _ = relevo(X,D)
    bank = relevo_do_parque(X,D)[1]
    x = U/scale
    ripple = np.interp(d,(-60.,0.,60.),(.007,.006,.002))*(np.sin(1.1*x+3.7*d+.7*np.sin(.7*x+.6*d))+.7*np.cos(1.3*x-5.1*d+.6*np.cos(1.4*x-.8*d)))
    ripple *= np.clip(np.minimum(np.maximum(-dentro,0.)/60.,1.),.25,1.)
    edge = np.minimum(np.maximum(0.,-dentro),np.maximum(0.,-bank))
    foam = np.zeros(X.shape)
    for bx,bd_,turn,l in rumos:
        px, pd, _ = mini(bx,bd_)
        k = escala(bd_)*l
        a = radians(turn)
        s, v = (x-px)*cos(a)+(d-pd)*sin(a), (d-pd)*cos(a)-(x-px)*sin(a)
        behind = np.maximum(0.,-s-.3*k)
        arms = np.exp(-((np.abs(v)-.12*k-.2*(behind+.3*k))/(.05*k+.05*behind+.05))**2)*np.exp(-behind/(1.7*k))*(s < .42*k)
        trail = np.exp(-(v/(.05+.1*k+.07*behind))**2)*np.exp(-behind/(3.*k))*(s < -.36*k)
        foam = np.maximum(foam,np.maximum(.7*arms,trail))
    streak = bd._fractal(U/7.+.02*d,d/2.6,47,4)
    fields = dict(
        Espuma=foam,
        Baixio=np.clip(.5*np.exp(-edge/60.)+.3*np.exp(-edge/240.),0.,1.)*np.where(D > 2500.,.3,1.),
        Vento=np.clip(ease((streak+.05)/.3)*np.interp(d,(-10.,20.),(.12,.5)),0.,.6),
        **{label: np.exp(-((U-at)/(.55+.02*np.maximum(0.,98.-d)))**2)*np.interp(d,(-50.,-30.,30.),(.2,.6,1.)) for label,at in (('Sol',sunset),('Alba',sunrise))})
    hidden = corners((land > .3)&(dentro > 2.),np.logical_and)|corners(bank > 8.,np.logical_and)
    n = X.shape[1]
    level = np.array([mar(q) for q in rows.tolist()])
    i, j = np.nonzero(~hidden)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = np.stack((x.ravel(),d.ravel(),(level+ripple).ravel()),1)[used]
    ob = mesh('Tejo',[xyz(*p) for p in points.tolist()],back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).astype(np.float32).ravel()[used])
    slope = np.array([(mar(q+.2)-mar(q-.2))/.4 for q in rows.tolist()])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3)).reshape(-1,3)[used]
    ob.data.attributes.new('Queda','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


# --- Marsh plants ------------------------------------------------------------------------------

def scatter(seed, count, top, foot, left=-24.4, right=29.):
    """Random real points, even over the picture between two heights in the frame. The last tab looks further to the right."""
    draw = np.random.default_rng(seed)
    D = rows_at(draw.uniform(top,foot,count))
    return draw.uniform(left,right,count)*D/foco, D


def blade(f, a, b, bend, wide, mat, tip=True):
    """A leaf from a to b that sags by bend, broad side to the viewer."""
    mid = tuple(.5*(p+q) for p,q in zip(a,b))
    mid = mid[0]-bend*.4*(b[0]-a[0]), mid[1]-bend*.4*(b[1]-a[1]), mid[2]+bend*(b[2]-a[2])
    f.face([(a[0]-.6*wide,a[1],a[2]),(a[0]+.6*wide,a[1],a[2]),(mid[0]+wide,mid[1],mid[2]),(mid[0]-wide,mid[1],mid[2])],mat)
    f.face([(mid[0]-wide,mid[1],mid[2]),(mid[0]+wide,mid[1],mid[2]),b],mat)


def reed(f, h, rng, tall=True):
    """A clump of common reed with its plumes."""
    for _ in range(9 if tall else 6):
        a, r = rng.uniform(0.,2*pi), .17*h*sqrt(rng.random())
        foot = r*cos(a), r*sin(a), -.05*h
        out, up_ = rng.uniform(.04,.34)*h, rng.uniform(.6,1.05)*h
        blade(f,foot,(foot[0]+out*cos(a)+.05*h,foot[1]+out*sin(a),up_),rng.uniform(.02,.16),.017*h*rng.uniform(.8,1.3),'Caniço %d'%rng.choice((0,1,1,2,2,3,3,4)))
    for _ in range(3 if tall else 1):
        a, r = rng.uniform(0.,2*pi), .16*h*sqrt(rng.random())
        x, d, z = r*cos(a), r*sin(a), rng.uniform(.98,1.18)*h
        f.face([(x-.006*h,d,0.),(x+.006*h,d,0.),(x+.03*h+.005*h,d,z-.1*h),(x+.03*h-.005*h,d,z-.1*h)],'Caniço 4')
        f.face([(x+.03*h,d,z-.13*h),(x+.062*h,d,z-.04*h),(x+.075*h,d,z+.05*h),(x+.022*h,d,z-.03*h)],'Caniço %d'%rng.choice((4,5,5,6)))


def cushion(f, s, family, rng, tones=(2,3,3,4), leaves=2):
    """A low cushion of glasswort, sea purslane or cord grass."""
    for i in range(6):
        a = 2.39996*i+rng.random()
        r = .55*s*sqrt((i+.3)/6.)
        x, d = r*cos(a), r*sin(a)
        for _ in range(leaves):
            b, out = a+rng.uniform(-1.,1.), rng.uniform(.25,.75)*s
            blade(f,(x,d,-.06*s),(x+out*cos(b),d+out*sin(b),rng.uniform(.45,1.)*s),.1,.085*s,'%s %d'%(family,rng.choice(tones)))


def planting(rng):
    """Reed beds and cushions of salt plants, thinned out along the walkway and the creeks."""
    X, D = scatter(5,19000,.578,1.03)
    Z, dentro, creek, looks = relevo(X,D)
    way = from_path(X,D)
    for x,d,z,w,bed,mud in zip(*(q.tolist() for q in (X,D,Z,way,looks['Canico'],looks['Vasa']))):
        if bed < .4 or mud > .5 or z < .5 or w < 5. or rng.random() > np.interp(d,(250.,420.),(1.,.4)):
            continue
        # Those just in front of the walkway would hide it.
        if w < 13. and float(from_path(np.array([x]),np.array([d+8.]))[0]) < w:
            continue
        f, k = small('Crown clusters • caniço',x,d,z)
        first = len(f.parts.faces)
        reed(f,rng.uniform(2.6,3.9)*k,rng,d < 300.)
        f.finish_crown(first)
    X, D = scatter(6,16000,.575,1.03)
    Z, dentro, creek, looks = relevo(X,D)
    way = from_path(X,D)
    count = 0
    for i in range(X.size):
        if Z[i] < .55 or looks['Vasa'][i] > .45 or looks['Canico'][i] > .4 or way[i] < 3.4 or dentro[i] < 5. or count > 5200:
            continue
        x, d = float(X[i]), float(D[i])
        family = 'Salicórnia' if looks['Salicornia'][i] > rng.uniform(.25,.6) else 'Sapal'
        f, k = small('Crown clusters • '+('salicórnia' if family == 'Salicórnia' else 'sapal'),x,d,float(Z[i]))
        first = len(f.parts.faces)
        s = rng.uniform(.75,1.5)*k*(1.25 if looks['Palha'][i] > .4 else 1.)
        cushion(f,s,family,rng,(4,5,5,6) if looks['Palha'][i] > .4 and family == 'Sapal' else (1,2,3,3,4),2 if d < 420. else 1)
        f.finish_crown(first)
        count += 1


# --- The walkway -------------------------------------------------------------------------------

largo, estrado = 2.6, 2.7                           # half width and height of the boards, wider than the real 3.5 m


def boards(line, estrado=estrado):
    """The deck of planks on its piles, with posts and two rails."""
    f, stakes = Frame('Passadiço'), Frame('Estacas')
    tones = ('Tábua clara','Tábua','Tábua','Tábua escura')
    cut = Random(612)
    for i,(p,q) in enumerate(zip(line,line[1:])):
        a, b, c, e = beside(p,-largo), beside(q,-largo), beside(q,largo), beside(p,largo)
        f.face([mini(*v,estrado) for v in (e,c,b,a)],cut.choice(tones))
        for u,v in ((e,c),(b,a)):
            f.face([mini(*u,estrado-.55),mini(*v,estrado-.55),mini(*v,estrado),mini(*u,estrado)],'Tábua escura')
        if i%4:
            continue
        k = escala(p[1])
        for side in (-1,1):
            x, d = beside(p,side*(largo-.1))
            stakes.tube(mini(x,d,-.6),mini(x,d,estrado+1.45),.17*k,'Estaca',.13*k,n=5)
    for side in (-1,1):
        for z,r in ((1.38,.1),(.75,.055)):
            points = [mini(*beside(p,side*(largo-.1)),estrado+z) for p in line[::4]+[line[-1]]]
            for a,b,p in zip(points,points[1:],line[::4]):
                f.tube(a,b,r*escala(p[1]),'Tábua clara',n=4)


def shade(line, first, last):
    """A tunnel of timber frames with a roof of reed mats over part of the walkway."""
    f = Frame('Túnel de sombra')
    for i in range(first,last,3):
        p, q = line[i], line[min(i+3,len(line)-1)]
        k = escala(p[1])
        rib = lambda s: [mini(*beside(s,u*largo),estrado+z) for u,z in ((-1.05,.3),(-1.05,2.8),(-.55,3.9),(.55,3.9),(1.05,2.8),(1.05,.3))]
        a, b = rib(p), rib(q)
        f.line(a,.12*k,'Tábua escura',n=4)
        if (i-first)//3%2 == 0:
            for j in (1,2,3):
                f.face([a[j],b[j],b[j+1],a[j+1]],'Canas')


def platform(x, d, turn):
    """The viewpoint at the end of the spur: a deck with benches, a hide with slots for the bird watchers and an awning."""
    f = Real('Miradouro',x,d,0.,turn,1.)
    f.box(0.,0.,estrado-.2,17.,12.,.5,'Tábua')
    for i in range(-4,5):
        f.box(i*2.,0.,estrado+.07,.12,12.,.06,'Tábua escura')
    for i in (-8.2,-4.,0.,4.,8.2):
        for j in (-5.7,5.7):
            f.tube((i,j,-.8),(i,j,estrado+1.5),.18,'Estaca',n=5)
    for j in (-5.7,5.7):
        f.tube((-8.2,j,estrado+1.45),(8.2,j,estrado+1.45),.11,'Tábua clara',n=4)
    f.tube((-8.2,-5.7,estrado+1.45),(-8.2,5.7,estrado+1.45),.11,'Tábua clara',n=4)
    f.box(3.8,3.2,estrado+1.7,7.,3.6,3.4,'Tábua')
    f.box(3.8,1.36,estrado+2.1,5.6,.1,.6,'Sombra')
    f.face([(-.4,.4,estrado+3.7),(8.,.4,estrado+3.7),(8.,5.8,estrado+4.5),(-.4,5.8,estrado+4.5)],'Canas')
    for u in (-6.,-2.8):
        f.box(u,-1.,estrado+.5,2.4,.7,.2,'Tábua clara')
        f.box(u,-1.,estrado+.2,1.8,.4,.4,'Tábua escura')


def solar_lamp(x, d, z, h=5.2):
    """One of the lamps of the walkway, with its panel on top."""
    f, k = small('Candeeiros do passadiço',x,d,z)
    f.tube((0.,0.,0.),(0.,0.,h*k),.075*k,'Ferro',.06*k,n=4)
    f.lump(0.,-.1*k,(h-.5)*k,.3*k,.3*k,.24*k,'Candeeiro',n=6,bands=2)
    f.face([(-.55*k,-.4*k,h*k),(.55*k,-.4*k,h*k),(.55*k,.4*k,(h+.5)*k),(-.55*k,.4*k,(h+.5)*k)],'Vidro escuro')


# --- People and birds ----------------------------------------------------------------------------

def person(f, rng, h=.55):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Branco','Branco','Encarnado','Azul','Azul claro','Verde','Amarelo','Laranja','Rosa forte','Turquesa','Lilás','Azul escuro'))
    legs, skin = rng.choice(('Azul escuro','Azul escuro','Cal','Azul','Pele')), rng.choice(('Pele','Pele','Pele clara','Pele morena'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Cabelo','Cabelo','Cabelo claro','Cal')),.045*h,n=6)


def cyclist(f, l, cloth):
    for x in (-.32,.32):
        ring = [(x*l+.2*l*cos(pi*k/5),0.,.2*l+.2*l*sin(pi*k/5)) for k in range(11)]
        f.line(ring,.016*l,'Borracha',n=3)
    f.line([(-.32*l,0.,.2*l),(-.08*l,0.,.5*l),(.24*l,0.,.52*l),(.32*l,0.,.2*l)],.018*l,cloth,n=3)
    f.tube((-.12*l,0.,.6*l),(.1*l,0.,.92*l),.075*l,cloth,.085*l,n=5)
    f.tube((-.1*l,.04*l,.6*l),(.02*l,.05*l,.24*l),.05*l,'Azul escuro',n=4)
    f.tube((.1*l,0.,.88*l),(.26*l,0.,.6*l),.03*l,'Pele',n=3)
    f.lump(.15*l,0.,1.03*l,.07*l,.065*l,.08*l,'Branco',n=6,bands=2)


def strollers(rng):
    """Walkers, runners and cyclists on the boards."""
    i = 6
    while i < len(passadico)-6:
        p = passadico[i]
        x, d = beside(p,rng.uniform(-1.5,1.5))
        f, k = small('Passeantes',x,d,estrado,rng.uniform(0.,360.))
        if rng.random() < .24:
            a, b = mini(*p[:2]), mini(*passadico[i+3][:2])
            g = Frame('Ciclistas',*mini(x,d,estrado),degrees(atan2(b[1]-a[1],b[0]-a[0]))+rng.choice((0.,180.)))
            cyclist(g,2.4*k,rng.choice(('Encarnado','Amarelo','Azul','Branco','Laranja')))
        else:
            person(f,rng,2.5*k)
            if rng.random() < .6:
                x, d = beside(p,rng.uniform(-1.6,1.6))
                person(small('Passeantes',x+1.1,d+.4,estrado,rng.uniform(0.,360.))[0],rng,2.5*k)
        i += rng.randint(9,30)
    for i in range(14,len(mirante)-4,17):
        x, d = beside(mirante[i],rng.uniform(-1.4,1.4))
        f, k = small('Passeantes',x,d,estrado,rng.uniform(0.,360.))
        person(f,rng,2.6*k)
    x, d = mirante[-1][:2]
    for u,v in ((-6.4,-2.6),(-5.2,-2.8),(-1.6,-3.8),(-7.2,3.6),(-3.2,4.4),(1.6,-4.2),(5.,-2.2)):
        f, k = small('Passeantes',x+u,d+v,estrado,rng.uniform(0.,360.))
        person(f,rng,2.6*k)


def flamingo(f, h, rng, feeding=False):
    f.lump(0.,0.,.6*h,.19*h,.085*h,.1*h,'Flamingo',n=7,bands=4)
    f.lump(-.09*h,0.,.6*h,.15*h,.09*h,.07*h,'Flamingo vivo',n=6,bands=3)
    for s in (-1,1):
        f.tube((.01*h,s*.03*h,.54*h),(.03*h+s*.03*h,s*.035*h,-.04*h),.014*h,'Flamingo vivo',n=3)
    neck = [(.15*h,0.,.62*h),(.26*h,0.,.55*h),(.3*h,0.,.34*h),(.27*h,0.,.14*h),(.33*h,0.,.06*h)] if feeding else [
        (.14*h,0.,.63*h),(.25*h,0.,.68*h),(.21*h,0.,.82*h),(.21*h,0.,.96*h),(.28*h,0.,1.02*h)]
    f.line(neck,.027*h,'Flamingo',n=4)
    x, _, z = neck[-1]
    f.lump(x,0.,z,.05*h,.035*h,.035*h,'Flamingo',n=5,bands=2)
    f.tube((x+.03*h,0.,z-.005*h),(x+.1*h,0.,z-.05*h),.022*h,'Pena preta',.008*h,n=4)


def wader(f, h, rng, avocet=True):
    """An avocet with its black bars and upturned bill, or a little egret."""
    f.lump(0.,0.,.55*h,.24*h,.1*h,.12*h,'Pena branca',n=6,bands=3)
    if avocet:
        for s in (-1,1):
            f.lump(-.05*h,s*.07*h,.59*h,.2*h,.05*h,.045*h,'Pena preta',n=5,bands=2)
    for s in (-1,1):
        f.tube((0.,s*.03*h,.46*h),(.03*h,s*.04*h,-.04*h),.016*h,'Azul claro' if avocet else 'Pena preta',n=3)
    f.line([(.18*h,0.,.6*h),(.27*h,0.,.78*h),(.31*h,0.,.94*h)],.035*h,'Pena branca',n=4)
    f.lump(.33*h,0.,.97*h,.06*h,.05*h,.05*h,'Pena preta' if avocet else 'Pena branca',n=5,bands=2)
    f.line([(.37*h,0.,.96*h),(.5*h,0.,.93*h),(.6*h,0.,.99*h)],.012*h,'Pena preta',n=3)


def gull(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Pena branca',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4)],'Cinza')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Pena branca',n=5,bands=2)


def flying_flamingo(f, length, lift, bank):
    """The long neck is straight in flight. Black primaries unfold behind a scarlet leading edge."""
    f.x *= length
    f.d *= length
    f.z *= length
    f.lump(0,0,0,.154,.066,.061,'Pena rosa',n=9,bands=4)
    f.tube((.091,0,.004),(.354,0,.045),.029,'Flamingo',.016,n=7)
    f.lump(.364,0,.045,.04,.027,.028,'Pena rosa',n=7,bands=3)
    f.tube((.39,0,.048),(.428,0,.033),.019,'Flamingo vivo',.014,n=5)
    f.tube((.428,0,.033),(.444,0,.002),.015,'Pena preta',.006,n=5)
    for s in (-1,1):
        f.tube((-.08,s*.026,-.021),(-.523,s*.016,-.035),.009,'Flamingo vivo',.006,n=4)
        f.tube((-.52,s*.016,-.035),(-.56,s*.018,-.041),.011,'Pena preta',.005,n=4)
        # Front, bend at the wrist, outer wing and swept tips, in spanwise sections.
        a = lift + s*bank
        prev = None
        for y,h,x,w in ((.023,.02,.106,.209),(.20,.41*a+.06,.061,.19),(.363,.76*a+.054,.092,.192),
                        (.49,.95*a+.023,.027,.173),(.6,a,-.058,.103),(.64,a-.022,-.127,.025)):
            row = [(x-t*w,s*y,h+dz) for t,dz in ((0.,0.),(.30,.019),(.57,.011),(1.,-.023))]
            if prev:
                for k,m in enumerate(('Flamingo','Asa escarlate','Pena preta')):
                    f.face([prev[k],row[k],row[k+1],prev[k+1]][::s],m)
            prev = row


# Flocks as (x, d, spread to the side, spread in depth, number, kind).
bandos = (-120.,712.,34.,16.,46,'flamingo'), (-38.,706.,22.,12.,30,'flamingo'), (-7.,668.,12.,10.,14,'flamingo'), (-250.,706.,40.,16.,34,'flamingo'), (-52.,300.,9.,16.,9,'flamingo'), (52.,236.,10.,9.,7,'flamingo'), \
         (-92.,252.,6.,14.,8,'flamingo'), (-4.,226.,14.,6.,5,'flamingo'), (24.,640.,16.,14.,20,'avocet'), (-76.,424.,8.,20.,9,'avocet'), (40.,478.,8.,18.,10,'avocet'), (96.,292.,8.,14.,7,'avocet'), (-30.,412.,16.,8.,6,'egret'), (70.,344.,9.,12.,5,'egret')


def birds(rng):
    """Flamingos, avocets and egrets where they can stand, in the shallows and on the mud."""
    for x,d,a,b,n,kind in bandos:
        done, facing = 0, rng.uniform(0.,360.)
        for _ in range(60*n):
            if done == n:
                break
            u, v = x+rng.gauss(0.,.6*a), d+rng.gauss(0.,.6*b)
            z = float(relevo(np.array([u]),np.array([v]))[0][0])
            if not -.75 < z < .42:
                continue
            done += 1
            f, k = small({'flamingo':'Flamingos','avocet':'Alfaiates','egret':'Garças'}[kind],u,v,max(z,-.1),facing+rng.uniform(-70.,70.)+180.*(rng.random() < .3))
            grow = 1.6 if d < 400. else 2.2
            if kind == 'flamingo':
                flamingo(f,1.45*grow*k*rng.uniform(.88,1.1),rng,rng.random() < .55)
            else:
                wader(f,(.62 if kind == 'avocet' else .78)*1.3*grow*k,rng,kind == 'avocet')
    f = Frame('Gaivotas')
    for x,d,z in ((-64.,560.,42.),(-58.,566.,46.),(-71.,556.,38.),(20.,470.,34.),(26.,474.,37.),(-30.,300.,20.),(74.,330.,24.),(130.,640.,60.),(138.,646.,56.),(-160.,520.,40.),(-150.,528.,44.),(-20.,690.,30.)):
        gull(f.child(*mini(x,d,z),rng.uniform(0.,360.)),3.4*escala(d),rng.uniform(-.12,.12))
    # A small group crosses above the nearest creek. Exaggerate their size as for the birds at the waterline.
    for x,d,z,a,lift,bank in ((16,245,76,27,.34,-.08),(14,237,69,34,-.22,-.1),(7,227,70,27,.11,.07),
                              (-1,222,68,32,.32,.06),(-6,245,71,24,-.09,-.11),(-12,215,71,30,-.17,.04)):
        bird,k = small('Flamingos em voo',x,d,z,a)
        flying_flamingo(bird,5.*k,lift,bank)


# --- The bridge ------------------------------------------------------------------------------

vao, lateral = 420., 203.                           # main span and side spans
_s = np.arange(-620.,11401.,10.)
_a = np.radians(18.-3.5*ease((_s-900.)/3500.)+69.*ease((-215.-_s)/420.))
_m = .5*(_a[1:]+_a[:-1])
_X = np.concatenate(([0.],np.cumsum(-10.*np.sin(_m))))
_D = np.concatenate(([0.],np.cumsum(10.*np.cos(_m))))
_X, _D = _X-_X[62]+50., _D-_D[62]+800.              # the near pylon stands at 0
fim = float(np.interp(outra_margem-30.,_D[62:],_s[62:]))   # where the viaduct reaches the far shore


def rasante(s):
    """Height of the road: 48 m under the pylons, 15 m on the long viaduct, with two humps over the channels."""
    t = ease((abs(s-.5*vao)-.5*vao-lateral)/1300.)
    z = 48.+4.*(1.-min(1.,abs((s-.5*vao)/(.5*vao+lateral)))**2)-33.*t
    return float(z+sum(11.*np.exp(-((s-c)/420.)**2) for c in (3600.,5600.)))


def via(s, off=0., z=0.):
    """The real point that lies s metres past the near pylon, off metres to the right and z metres over the road."""
    x, d, a = (float(np.interp(s,_s,q)) for q in (_X,_D,_a))
    return x+off*cos(a), d+off*sin(a), rasante(s)+z


def rumo(s):
    """Heading of the bridge in the real plan, in degrees from the right of the picture."""
    return degrees(float(np.interp(s,_s,_a)))


def loft(f, stations, section, mats):
    """Sweep an open or closed outline of (off, z) along the bridge. mats has one material for every side."""
    rows = [[mini(*via(s,off,z)) for off,z in section(s)] for s in stations]
    for a,b in zip(rows,rows[1:]):
        for i,mat in enumerate(mats):
            f.face([a[i],b[i],b[i+1],a[i+1]],mat)


def deck():
    f = Frame('Tabuleiro')
    near = list(np.arange(-480.,900.,12.))+list(np.arange(900.,3000.,30.))+list(np.arange(3000.,fim,75.))+[fim]
    def girder(s):
        deep = float(np.interp(s,(-260.,-203.,623.,700.),(4.2,2.7,2.7,4.2)))
        return [(-15.6,1.2),(-15.6,-1.5),(-9.,-deep),(9.,-deep),(15.6,-1.5),(15.6,1.2)]
    loft(f,near,girder,['Betão do tabuleiro','Betão sombra','Betão sombra','Betão sombra','Betão do tabuleiro'])
    def road(s):
        return [(-15.6,1.2),(-15.1,1.2),(-15.,.0),(-13.6,.02),(13.6,.02),(15.,.0),(15.1,1.2),(15.6,1.2)]
    loft(f,near,lambda s: road(s)[::-1],['Betão do tabuleiro','Betão do tabuleiro','Betão','Asfalto','Betão','Betão do tabuleiro','Betão do tabuleiro'])
    for off,w in ((-13.3,.32),(13.3,.32),(-1.9,.32),(1.9,.32)):
        loft(f,[s for s in near if s < 2400.],lambda s: [(off+w,.14),(off-w,.14)],['Branco'])
    loft(f,[s for s in near if s < 4000.],lambda s: [(.4,.1),(.3,1.1),(-.3,1.1),(-.4,.1)],['Betão']*3)
    for s in np.arange(-460.,1100.,18.):
        for off in (-9.5,-5.7,5.7,9.5):
            f.face([mini(*via(s+a,off+b,.14)) for a,b in ((0.,-.22),(0.,.22),(7.,.22),(7.,-.22))],'Branco')


def chamfered(x, w, l, cut):
    """An octagon round (x, 0) from a rectangle with its corners cut off."""
    a, b = .5*w, .5*l
    return [(x+u,v) for u,v in ((-a+cut,-b),(a-cut,-b),(a,-b+cut),(a,b-cut),(a-cut,b),(-a+cut,b),(-a,b-cut),(-a,-b+cut))]


def stack(f, rings, mat, lid=True):
    """Join outlines of equal length at rising heights, given as (z, outline)."""
    n = len(rings[0][1])
    f.shape([(*p,z) for z,loop in rings for p in loop],[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rings)-1) for i in range(n)]
            +([tuple(range(n*len(rings)-n,n*len(rings)))] if lid else []),mat)


def oval(a, b, n=20, flat=.0):
    """A loop with half axes a and b, square between the ends if flat is above zero."""
    return [(a*np.sign(cos(q))*abs(cos(q))**(1.-flat),b*np.sign(sin(q))*abs(sin(q))**(1.-flat)) for q in (2*pi*(i+.5)/n for i in range(n))]


def pylon(s):
    """An H of concrete. The legs lean in from the river to the tie beam and stand upright above it, where the stays are anchored."""
    x, d, _ = via(s)
    f = Real('Pilares da ponte',x,d,0.,rumo(s))
    stack(f,[(-3.,oval(41.,14.,24,.25)),(4.2,oval(41.,14.,24,.25)),(5.4,oval(39.6,12.8,24,.25))],'Betão')
    for i in (-1,1):
        stack(f,[(z,chamfered(i*c,w,l,1.)) for z,c,w,l in (
            (5.,27.4,10.4,14.),(12.,26.4,8.4,12.),(50.,21.2,7.2,10.4),(82.,17.4,6.6,9.2),(94.,16.6,6.4,8.8),(146.,16.6,5.8,7.6),(149.5,16.6,4.2,6.))],'Betão da ponte')
        # The recess in which the stays end.
        for k in (-1,1):
            f.face([(i*16.6+j*1.1,k*q,z) for j,z,q in ((-k,96.,4.5),(k,96.,4.5),(k,145.,3.95),(-k,145.,3.95))],'Betão sombra')
        f.box(i*16.6,0.,151.2,1.2,1.2,3.4,'Inox')
        f.lump(i*16.6,0.,153.4,1.5,1.5,1.5,'Luz vermelha',n=6)
    stack(f.child(0.,0.,0.),[(82.,[(-14.5,-3.4),(14.5,-3.4),(14.5,3.4),(-14.5,3.4)]),(84.5,[(-13.6,-3.6),(13.6,-3.6),(13.6,3.6),(-13.6,3.6)]),(90.5,[(-13.6,-3.6),(13.6,-3.6),(13.6,3.6),(-13.6,3.6)])],'Betão da ponte')


def stays():
    """Two planes of stays in half fans, thicker than life so that they show."""
    f = Frame('Tirantes')
    n = 22
    for s in (0.,vao):
        r = .0165 if s == 0. else .0135
        for way in (-1,1):
            for i in range(n):
                t = i/(n-1.)
                out = 14.+t*(lateral-16. if s+way*200. < 0. or s+way*200. > vao else .5*vao-18.)
                for side in (-1,1):
                    x, d, _ = via(s,side*16.6)
                    f.tube(mini(x,d,97.+47.*t),mini(*via(s+way*out,side*15.2,.6)),r,'Tirante',n=4)


def piers():
    """Twin columns under the viaducts, on caps over their piles."""
    def support(s, wide=1., cap=True):
        x, d, z = via(s)
        foot = 0.
        if inland(np.array([x]),np.array([d]),parque)[0] > 0.:
            foot, cap = float(relevo_do_parque(np.array([x]),np.array([d]))[0][0]), False
        f = Real('Pilares dos viadutos',x,d,0.,rumo(s))
        deep = float(np.interp(s,(-260.,-203.,623.,700.),(4.2,2.7,2.7,4.2)))
        if cap:
            f.box(0.,0.,.9,27.,11.,3.8,'Betão')
        for i in (-1,1):
            f.box(i*7.4,0.,.5*(foot-1.+z-deep),4.4*wide,3.4*wide,z-deep-foot+1.,'Betão do tabuleiro')
        f.box(0.,0.,z-deep-.8,21.,4.6,1.8,'Betão do tabuleiro')
    for s in np.arange(-515.,-250.,52.):
        support(s)
    for s in (-203.,-136.,-70.,490.,556.,623.):
        support(s)
    for i in range(122):
        s = 701.+78.*i
        if s < fim-60. and (s < 6000. or i%2 == 0):
            support(s,1. if s < 3000. else 1.25)


def car(f, l, paint, van=False, lit=True):
    f.box(0.,0.,.155*l,l,.42*l,.13*l,paint)
    top = .42*l if van else .36*l
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],paint if van and i != 1 else 'Vidro escuro')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,paint)
    for s in (-1,1):
        f.box(.5*l,s*.14*l,.17*l,.014*l,.09*l,.05*l,'Luz de popa' if lit else 'Inox')
        f.box(-.5*l,s*.15*l,.18*l,.014*l,.08*l,.05*l,'Luz vermelha' if lit else 'Encarnado')


def rng_tone(paint):
    return {'Encarnado':'Branco','Azul':'Cinza','Branco':'Azul claro','Verde':'Branco'}.get(paint,'Creme')


def lorry(f, l, paint):
    f.box(.4*l,0.,.16*l,.17*l,.17*l,.24*l,paint)
    f.box(.487*l,0.,.2*l,.01*l,.15*l,.08*l,'Vidro escuro')
    f.box(-.1*l,0.,.17*l,.78*l,.18*l,.25*l,rng_tone(paint))
    f.box(-.06*l,0.,.03*l,.84*l,.15*l,.05*l,'Borracha')
    for s in (-1,1):
        f.box(.488*l,s*.06*l,.075*l,.012*l,.035*l,.025*l,'Luz de popa')
        f.box(-.495*l,s*.07*l,.07*l,.012*l,.035*l,.025*l,'Luz vermelha')


def traffic(rng):
    paints = ('Branco','Branco','Inox','Inox','Encarnado','Azul','Azul escuro','Cinza','Amarelo','Azul claro')
    for way in (-1,1):
        for lane in (3.9,7.6,11.3):
            s = -470.+rng.uniform(0.,30.)
            while s < 3000.:
                (x,d,z), (p,q,_) = via(s,way*lane,.15), via(s+way*8.,way*lane,.15)
                a, b = mini(x,d,z), mini(p,q,z)
                f, k = small('Trânsito',x,d,z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
                if lane > 11. and rng.random() < .22:
                    lorry(f,15.*k,rng.choice(('Encarnado','Azul','Branco','Verde','Laranja')))
                else:
                    car(f,4.6*1.4*k,rng.choice(paints),rng.random() < .2)
                s += rng.uniform(24.,95.)*(1. if s < 1200. else 1.8)


def deck_lamps():
    """Posts on both edges that lean in over the road."""
    f = Frame('Candeeiros da ponte')
    for s in np.arange(-460.,5200.,44.):
        near = s < 1500.
        if s > 2600. and round(s/44.)%2:
            continue
        for side in (-1,1):
            k = escala(via(s)[1])
            a, b, c = mini(*via(s,side*15.3,1.)), mini(*via(s,side*14.6,9.5)), mini(*via(s,side*11.6,12.2))
            f.tube(a,b,max(.0085,.2*k),'Inox',n=4)
            if near:
                f.tube(b,c,max(.007,.16*k),'Inox',n=4)
            e = mini(*via(s,side*11.2,12.))
            f.lump(*e,1.*k,1.*k,.5*k,'Candeeiro',n=5,bands=2)


# --- Parque Tejo and the Parque das Nações -------------------------------------------------------

passeio = [(*beside(p,12.),p[2]) for p in parque if p[1] < 1660. and p[0] < 440.]
trilho = curve([(196,520),(238,596),(212,688),(262,772),(238,880),(292,980),(262,1100),(300,1220),(276,1350),(262,1490)],12.)


def from_bridge(X, D):
    return to_line(X,D,list(zip(_X[::4].tolist(),_D[::4].tolist())))[0]


def raster_of(field, us, ds):
    """Quick look-up in a table over (u in the frame, depth in the model)."""
    def at(x, d):
        u = (x*lens.scale(d,mar(d))-us[0])/(us[1]-us[0])
        v = (d-ds[0])/(ds[1]-ds[0])
        u, v = min(len(us)-1.001,max(0.,u)), min(len(ds)-1.001,max(0.,v))
        i, j = int(u), int(v)
        u, v = u-i, v-j
        return (1.-u)*((1.-v)*field[i][j]+v*field[i][j+1])+u*((1.-v)*field[i+1][j]+v*field[i+1][j+1])
    return at


_us, _ds = np.linspace(3.,31.,141), np.linspace(18.,98.,161)
_U, _dd = np.meshgrid(_us,_ds,indexing='ij')
_DD = np.interp(_dd,_d,_real)
_Z, _off = relevo_do_parque(_U*_DD/foco,_DD)
chao = raster_of(minis(_U*_DD/foco,_DD,_Z)[2].tolist(),_us,_ds)          # the ground of the city in the model
em_terra = raster_of(_off.tolist(),_us,_ds)                              # real metres from the river


def pine(x, d, h, rng, name='Pinus pinea • Parque Tejo'):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    f, k = small('Troncos dos pinheiros',x,d,float(relevo_do_parque(np.array([x]),np.array([d]))[0][0])-.2,rng.uniform(0.,360.))
    h *= k
    r, lean = h*rng.uniform(.42,.52), rng.uniform(.02,.12)*h
    fork = (lean*.5,0.,.56*h)
    f.tube((0.,0.,0.),fork,.03*h,'Casca',.02*h,n=5)
    for i in range(3):
        a = 2.09*i+rng.random()
        f.tube(fork,(lean+.5*r*cos(a),.5*r*sin(a),.8*h),.016*h,'Casca',.008*h,n=4)
    crown = f.child(lean,0.,0.,name=name)
    first = len(crown.parts.faces)
    count = 5 if d < 800. else 3
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.6*sqrt((i+.2)/count)
        s = r*rng.uniform(.5,.62)
        crown.spray(q*cos(a),q*sin(a),h*(.88-.06*(q/r)**2),s,s,s*.44,'Pinheiro %d'%rng.choice((2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


def poplar(x, d, h, rng):
    f, k = small('Troncos dos choupos',x,d,float(relevo_do_parque(np.array([x]),np.array([d]))[0][0])-.2)
    h *= k
    f.tube((0.,0.,0.),(0.,0.,.4*h),.022*h,'Casca',.014*h,n=5)
    crown = f.child(name='Crown clusters • choupos')
    first = len(crown.parts.faces)
    count = 4 if d < 800. else 3
    for i in range(count):
        t = (i+.5)/count
        s = h*(.17+.1*sin(pi*t))
        crown.spray(.04*h*sin(2.4*i),.03*h*cos(3.1*i),h*(.28+.62*t),s,s,h*.62/count,'Choupo %d'%rng.choice((2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


def park(rng):
    """Umbrella pines and poplars on the lawns that were laid over the old landfill, with walkers along the river."""
    for i in range(2,len(passeio)-2,2 if len(passeio) < 40 else 3):
        x, d = beside(passeio[i],7.+rng.uniform(-1.,1.))
        if from_bridge(np.array([x]),np.array([d]))[0] > 24.:
            poplar(x,d,rng.uniform(9.,13.),rng)
    draw = np.random.default_rng(17)
    D = rows_at(draw.uniform(.492,.69,2600))
    X = draw.uniform(7.,24.6,D.size)*D/foco
    dentro = relevo_do_parque(X,D)[1]
    grove = bd._fractal(X/58.,D/100.,63,3)
    free = (dentro > 26.)&(grove > .02)&(from_bridge(X,D) > 30.)&(to_line(X,D,trilho)[0] > 7.)
    placed = []
    for x,d in zip(X[free].tolist(),D[free].tolist()):
        if len(placed) < 190 and all(hypot(x-a,(d-b)*.6) > 6.5+.003*d for a,b in placed):
            placed.append((x,d))
            (pine if rng.random() < .72 else poplar)(x,d,rng.uniform(9.,14.),rng)
    for line,gap in ((passeio,2),(trilho,3)):
        for p in line[1:-1:gap]:
            if p[1] < 1150. and rng.random() < .8:
                x, d = beside(p,rng.uniform(-1.6,1.6))
                f, k = small('Passeantes',x,d,float(relevo_do_parque(np.array([x]),np.array([d]))[0][0])+.1,rng.uniform(0.,360.))
                person(f,rng,2.7*k)


def torre(rng):
    """The Vasco da Gama tower: a concrete mast with the crow's nest and a sail of steel tubes, and the Myriad hotel under it by the river."""
    f = Real('Torre Vasco da Gama',250.,1700.,1.,-6.,1.1)
    stack(f,[(-3.,oval(33.,17.,18,.2)),(3.,oval(33.,17.,18,.2)),(3.4,oval(25.,13.,18,.2)),(11.,oval(22.,12.,18,.2))],'Betão da ponte')
    f.tube((0.,0.,0.),(0.,0.,126.),4.8,'Betão da ponte',3.2,n=8)
    f.tube((0.,0.,126.),(0.,0.,147.),1.7,'Branco',.7,n=6)
    f.lump(0.,0.,148.,1.6,1.6,1.6,'Luz vermelha',n=6)
    sail = [(-5.,8.),(-15.,20.),(-23.,38.),(-27.5,58.),(-26.5,78.),(-21.,97.),(-12.,113.),(-2.5,124.)]
    for e in (-7.,7.):
        f.line([(x,e*(1.-z/200.),z) for x,z in sail],1.5,'Branco',n=5)
    zs = np.arange(20.,118.,8.)
    out = np.interp(zs,[z for _,z in sail],[x for x,_ in sail])
    for j,(z,x) in enumerate(zip(zs.tolist(),out.tolist())):
        for e in (-6.,6.):
            f.tube((x,e,z),(-3.,e*.4,z),.62,'Branco',n=4)
        f.tube((x,-6.,z),(x,6.,z),.62,'Branco',n=3)
        if j:
            f.tube((x,-6.,z),(-3.,-2.4,z-8.),.4,'Branco',n=3)
    stack(f,[(107.,oval(4.,4.,12)),(112.,oval(11.,7.6,12)),(113.,oval(11.6,8.,12))],'Branco')
    stack(f,[(113.,oval(11.2,7.6,12)),(117.,oval(11.2,7.6,12))],vidros[2])
    stack(f,[(117.,oval(11.8,8.2,12)),(118.6,oval(11.2,7.6,12)),(121.,oval(5.,4.,12))],'Branco')
    # The hotel, with a rounded edge towards the water.
    n = 19
    for i in range(n):
        t = i/n
        a, z = 11.5-2.6*t*t, 4.+3.45*i
        g = f.child(-38.+3.*t*t,9.,0.)
        loop = oval(a,8.,16,.15)
        for (x,d),(u,v) in zip(loop,loop[1:]+loop[:1]):
            g.face([(x,d,z),(u,v,z),(u,v,z+2.5),(x,d,z+2.5)],rng.choice(PANES))
        stack(g,[(z+2.5,oval(a+.5,8.5,16,.15)),(z+3.45,oval(a+.5,8.5,16,.15))],'Branco')
    stack(f.child(-38.,9.,0.),[(-3.,oval(17.,13.,16,.2)),(4.,oval(17.,13.,16,.2))],'Betão')


def twin(name, x, d, turn, way, rng):
    """São Gabriel and São Rafael: 25 floors on an oval plan, with a crown of glass that rises to one side."""
    f = Real(name,x,d,float(relevo_do_parque(np.array([x]),np.array([d]))[0][0]),turn,1.1)
    n, m = 25, 22
    loop = oval(19.,11.,m)
    for i in range(n):
        z = 3.7*i
        for j in range(m):
            (a,b), (c,e) = loop[j], loop[(j+1)%m]
            f.face([(a,b,z),(c,e,z),(c,e,z+2.7),(a,b,z+2.7)],rng.choice(PANES))
        stack(f,[(z+2.7,oval(19.4,11.4,m)),(z+3.7,oval(19.4,11.4,m))],'Branco')
    top = 3.7*n
    lift = [top+9.+7.*way*a/19. for a,_ in loop]
    for j in range(m):
        (a,b), (c,e) = loop[j], loop[(j+1)%m]
        f.face([(a,b,top),(c,e,top),(c,e,lift[(j+1)%m]),(a,b,lift[j])],'Coroa')
        f.tube((a,b,top),(a,b,lift[j]+.6),.36,'Branco',n=3)


def halls():
    """The shell of the MEO Arena, like the hull of an upturned ship, and the four white halls of the FIL in front of it."""
    at = lambda x,d: float(relevo_do_parque(np.array([x]),np.array([d]))[0][0])
    x, d = 474.,2230.
    f = Real('MEO Arena',x,d,at(x,d)+2.,20.,.92)
    stack(f,[(-6.,oval(92.,60.,28)),(10.,oval(97.,64.,28))],vidros[4],False)
    stack(f,[(10.,oval(103.,69.,28)),(13.,oval(104.,70.,28)),(22.,oval(98.,64.,28)),(31.,oval(82.,51.,28)),(38.,oval(56.,33.,28)),(42.,oval(20.,11.,28))],'Cinza')
    for i in range(-5,6):
        a = i*15.
        q = [(a,s*62.*sqrt(max(0.,1.-(a/104.)**2))*w,z) for s,w,z in ((-1,1.08,14.),(-1,.96,23.),(-1,.74,32.),(-1,.4,39.),(1,0.,42.))]
        f.line([(x_,y_,z_*(1.-.3*(a/104.)**2)+.6) for x_,y_,z_ in q],.8,'Branco',n=3)
    for i in range(4):
        x, d = 392.+58.*i,1810.+30.*i
        g = Real('Pavilhões da FIL',x,d,at(x,d),18.)
        g.box(0.,0.,5.,50.,96.,12.,'Cal')
        for j in range(6):
            q = [(-25.+50.*(j+k)/6.,11.+4.2*sin(pi*(j+k)/6.)) for k in (0,1)]
            g.face([(q[0][0],-50.,q[0][1]),(q[1][0],-50.,q[1][1]),(q[1][0],50.,q[1][1]),(q[0][0],50.,q[0][1])],'Branco')
            g.face([(q[0][0],-48.2,10.),(q[1][0],-48.2,10.),(q[1][0],-48.2,q[1][1]),(q[0][0],-48.2,q[0][1])],vidros[0])
        g.box(0.,-48.3,4.,42.,.4,5.,vidros[2])


def station():
    """The white steel trees over the platforms of Oriente."""
    f = Real('Gare do Oriente',800.,2520.,6.,24.)
    for i in range(8):
        for j in range(3):
            g = f.child(i*17.,j*17.,0.)
            g.tube((0.,0.,8.),(0.,0.,17.),.6,'Branco',n=4)
            for a,b in (((-8.,-8.),(8.,-8.)),((8.,-8.),(8.,8.)),((8.,8.),(-8.,8.)),((-8.,8.),(-8.,-8.))):
                g.face([(0.,0.,17.),(*a,20.),(.5*(a[0]+b[0]),.5*(a[1]+b[1]),25.)],'Branco')
                g.face([(0.,0.,17.),(.5*(a[0]+b[0]),.5*(a[1]+b[1]),25.),(*b,20.)],'Branco')
    f.box(60.,17.,4.,150.,60.,8.,'Betão')


def cable_cars():
    """The cabins that glide along the river from the tower to the oceanarium, on six white masts."""
    f = Frame('Telecabine')
    line = [(262.,1745.),(318.,1880.),(356.,2010.),(392.,2160.),(424.,2330.),(452.,2520.),(484.,2740.)]
    for i,(x,d) in enumerate(line):
        k = escala(d)
        if 0 < i:
            f.tube(mini(x,d,0.),mini(x,d,31.),1.1*k,'Branco',.7*k,n=4)
            f.tube(mini(x-5.,d,31.),mini(x+5.,d,31.),.6*k,'Branco',n=3)
        if i:
            a, b = line[i-1]
            for side in (-3.4,3.4):
                f.tube(mini(a+side,b,31. if i > 1 else 14.),mini(x+side,d,31.),max(.004,.12*k),'Inox',n=3)
                for t in (.2,.5,.8):
                    u, v = a+(x-a)*t+side, b+(d-b)*t
                    z = 31.-(17.*(1.-t) if i == 1 else 0.)
                    g = f.child(*mini(u,v,z))
                    g.tube((0.,0.,0.),(0.,0.,-3.2*k),.18*k,'Inox',n=3)
                    g.lump(0.,0.,-5.4*k,2.4*k,2.4*k,2.6*k,'Branco',n=7,bands=4)
                    g.lump(0.,0.,-5.1*k,2.5*k,2.5*k,1.2*k,'Vidro escuro',n=7,bands=2)


def town(rng):
    near, far = float(longe(1480.)), float(longe(5400.))
    t = bd.City('Parque das Nações',1998,near=near,far=far,top=horizonte+foco*olho/5400./lens.rise,level=mar(near),turn=.42,shrink=escala(5400.)/escala(1480.),
                cell=(3.3,2.7),storey=.15,pitch=.118,street=.17,haze=(.12,.46),start=near-.2)
    t.ground = lambda x,d: chao(x,d)+.012
    for x,d,w,l in ((232.,1705.,100.,60.),(520.,2560.,80.,70.),(628.,2620.,80.,70.),(474.,2230.,230.,170.),(860.,2540.,170.,110.),(480.,1855.,260.,190.)):
        a, b, _ = mini(x,d)
        k = escala(d)
        t.reserve(a,b,w*k,l*k,0.)
    def kinds(x, d):
        inner, u = em_terra(x,d), x*lens.scale(d,mar(d))
        if inner < 70. or u < 13.4 and d < 38. or u < 15. and d < 31.:
            return 'park'
        n = float(bd._noise(np.array([.5*x]),np.array([.5*d]),77)[0])
        return 'estate' if n > .52 or inner < 230. else 'park' if n < .2 else 'quarter'
    t.fill(kinds,walls=('f4efe5','ebe3d4','f8f5ee','dccfb9','cf9a78','e2e4e3','c3ccd0','f0dcb9'),roofs=('b9a894','a99683','c4b8a8'),roof='flat',
           floors=(5,6,7,8),slabs=(8,9,11,13),where=lambda x,d: em_terra(x,d) > 16. and d > near-.2,fit=True,lamps=3,lit=.4,leafy=.42,pines=.2,trees=('3f5f3c','4f7347','688b50','365239'),lawn='82995a',paving='c4b8a4')
    t.stats()


# --- Boats ---------------------------------------------------------------------------------------

def hull(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Tábua'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,part in enumerate(flanks):
                for j,tone in enumerate(('Tijolo',paint,paint,stripe,stripe,'Tábua')):
                    quad = [last[k][j],part[j],part[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def cloth(f, corners_, belly, mat, n=5, stripe=None):
    """A bellied sail between tack, clew, peak and throat."""
    a, b, c, e = (np.array(q) for q in corners_)
    rows = []
    for j in range(n+1):
        t = j/n
        low, high = a+(e-a)*t, b+(c-b)*t
        rows.append([tuple((low+(high-low)*u+np.array(belly)*sin(pi*u)*(.35+.65*sin(pi*min(1.,.2+.7*t)))).tolist()) for u in (i/n for i in range(n+1))])
    for j,(p,q) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            f.face([p[i],p[i+1],q[i+1],q[i]],stripe if stripe and j == n-1 else mat)


def varino(f, l, paint, band, sail, wind=1.):
    """A varino, the flat-bottomed barge of the Tagus, with its painted bow and a tall gaff sail."""
    hull(f,l,.27*l,paint,band,1.25)
    f.tube((.5*l,0.,.18*l),(.545*l,0.,.32*l),.022*l,paint,.012*l,n=5)
    for s in (-1,1):
        f.lump(.42*l,s*.058*l,.125*l,.045*l,.012*l,.03*l,'Amarelo',n=6,bands=2)
    f.box(-.3*l,0.,.13*l,.17*l,.15*l,.06*l,'Azul claro')
    f.lump(-.5*l,0.,.18*l,.02*l,.02*l,.018*l,'Candeeiro',n=6,bands=3)
    for side,tone in ((1,'Luz vermelha'),(-1,'Luz verde')):
        f.lump(.36*l,.095*l*side,.143*l,.02*l,.018*l,.016*l,tone,n=6,bands=3)
        f.box(-.3*l,side*.077*l,.128*l,.105*l,.009*l,.027*l,'Candeeiro')
    f.tube((.1*l,0.,.06*l),(.04*l,0.,1.02*l),.016*l,'Tábua',.009*l,n=5)
    f.tube((.04*l,0.,1.02*l),(.04*l,0.,1.1*l),.005*l,'Ferro',n=4)
    f.face([(.04*l,0.,1.095*l),(-.115*l,.02*l*wind,1.054*l),(.04*l,0.,1.032*l)],band)
    f.tube((.08*l,.02*l*wind,.17*l),(-.44*l,.12*l*wind,.21*l),.011*l,'Tábua',n=4)
    f.tube((.06*l,.02*l*wind,.63*l),(-.3*l,.11*l*wind,.99*l),.01*l,'Tábua',n=4)
    cloth(f,((.07*l,.02*l*wind,.19*l),(-.43*l,.12*l*wind,.23*l),(-.29*l,.11*l*wind,.97*l),(.055*l,.02*l*wind,.62*l)),(0.,.08*l*wind,0.),sail)
    cloth(f,((.53*l,0.,.27*l),(.12*l,.09*l*wind,.23*l),(.07*l,.02*l*wind,.8*l),(.075*l,.015*l*wind,.81*l)),(0.,.05*l*wind,0.),sail,4)
    for x,y in ((-.4,.03),(-.17,-.05),(.22,.04)):
        f.tube((x*l,y*l,.1*l),(x*l,y*l,.18*l),.02*l,'Azul escuro',.024*l,n=5)
        f.lump(x*l,y*l,.2*l,.016*l,.016*l,.02*l,'Pele',n=5,bands=2)


def skiff(f, l, paint, stripe, rng, crew=1):
    """A bateira of the fishermen with its outboard and nets."""
    hull(f,l,.3*l,paint,stripe,1.15,True,'Azul claro' if rng.random() < .4 else 'Tábua')
    for u in (-.22,.06):
        f.box(u*l,0.,.12*l,.07*l,.24*l,.022*l,'Tábua clara')
    f.box(-.53*l,0.,.14*l,.06*l,.07*l,.12*l,'Preto')
    f.lump(-.05*l,0.,.13*l,.1*l,.08*l,.05*l,rng.choice(('Turquesa','Laranja')),rng,n=6,bands=2)
    for i in range(crew):
        x, y = -.34*l+.44*l*i, .03*l
        f.tube((x,y,.06*l),(x,y,.3*l),.045*l,rng.choice(('Amarelo','Laranja','Azul escuro')),.055*l,n=5)
        f.lump(x,y,.35*l,.038*l,.038*l,.048*l,'Pele',n=5,bands=2)


def catamaran(f, l):
    """The ferry between Montijo and Lisbon."""
    for s in (-1,1):
        f.shape([(-.5*l,s*.09*l,-.02*l),(.4*l,s*.09*l,-.02*l),(.5*l,s*.105*l,.07*l),(-.5*l,s*.14*l,.07*l),(-.5*l,s*.05*l,.07*l)],[(0,1,2,3),(0,4,2,1),(0,3,4)],'Branco')
    f.box(-.03*l,0.,.085*l,.92*l,.28*l,.035*l,'Azul')
    f.box(-.06*l,0.,.125*l,.8*l,.26*l,.05*l,'Branco')
    f.box(-.06*l,0.,.13*l,.74*l,.266*l,.026*l,vidros[4])
    f.box(.02*l,0.,.175*l,.56*l,.2*l,.05*l,'Branco')
    f.box(.03*l,0.,.18*l,.52*l,.206*l,.024*l,vidros[4])
    f.box(.2*l,0.,.215*l,.16*l,.15*l,.04*l,'Branco')
    f.box(.22*l,0.,.22*l,.15*l,.156*l,.018*l,'Vidro escuro')
    f.tube((.12*l,0.,.23*l),(.1*l,0.,.31*l),.007*l,'Inox',n=4)


# Under way: varinos, the ferry and fishing boats as (x, d, heading in the model, length in real metres, larger than life).
varinos = (-108.,892.,12.,31.,'Preto','Encarnado','Vela'), (-14.,1040.,196.,28.,'Azul escuro','Amarelo','Vela ocre'), (-330.,1180.,8.,30.,'Verde','Encarnado','Vela'), (-560.,1650.,172.,34.,'Preto','Azul','Vela ocre')
bateiras = (-196.,880.,150.,11.,'Azul','Branco'), (20.,905.,168.,11.,'Verde','Amarelo'), (-400.,905.,28.,12.,'Encarnado','Branco')
ferry = (-210.,1960.,176.,64.)
rumos.extend([(x,d,turn,l) for x,d,turn,l,*_ in varinos+bateiras]+[ferry])


def boats(rng):
    """Varinos under sail, fishermen, the ferry from Montijo and ships at anchor in the Mar da Palha."""
    for i,(x,d,turn,l,paint,band,sail) in enumerate(varinos):
        f, k = small('Varinos',x,d,.1,turn)
        varino(f,l*k,paint,band,sail,(-1.,1.)[i%2])
    for x,d,turn,l,paint,band in bateiras:
        f, k = small('Bateiras',x,d,.05,turn)
        skiff(f,l*k,paint,band,rng,2)
    x, d, turn, l = ferry
    f, k = small('Barco do Montijo',x,d,0.,turn)
    catamaran(f,l*k)
    for x,d,turn in ((-168.,748.,24.),(-152.,762.,40.),(-292.,742.,12.),(60.,700.,60.),(82.,680.,72.),(98.,652.,58.),(-318.,735.,-8.),(104.,560.,64.)):
        f, k = small('Bateiras',x,d,.05,turn)
        skiff(f,rng.uniform(9.,11.)*k,rng.choice(('Azul','Encarnado','Verde','Branco','Azul claro','Amarelo')),rng.choice(('Branco','Amarelo','Encarnado')),rng,0)
    for x,d,l,kind,tone in ((30.,4700.,190.,'container','2f5f86'),(-1300.,5300.,170.,'cargo','7a2f2a'),(-820.,6300.,200.,'cargo','35506b')):
        k = escala(d)
        bd.put(bd.ship(l*k,kind,hull=tone),'Navio na Cala',*mini(x,d),rng.uniform(-.2,.2)+(pi if x > 0 else 0.),haze=.34)
    for x,d in ((-90.,3000.),(-150.,3150.),(-40.,3300.),(-110.,3500.),(10.,2750.),(-700.,2700.),(-820.,2900.),(-610.,3050.)):
        bd.put(bd.ship(26.*escala(d),'sail'),'Regata',*mini(x,d),rng.uniform(-.5,.5)+pi*(rng.random() < .5),haze=.2)
    # Buoys of the shipping channel under the main span.
    for x,d,tone in ((-26.,930.,'Luz vermelha'),(18.,960.,'Luz verde'),(-120.,1330.,'Luz vermelha'),(-52.,1330.,'Luz verde')):
        f, k = small('Balizas',x,d,0.)
        f.tube((0.,0.,-.5*k),(0.,0.,1.6*k),2.2*k,'Encarnado' if 'verm' in tone else 'Verde',1.8*k,n=8)
        f.tube((0.,0.,1.6*k),(0.,0.,6.4*k),1.*k,'Encarnado' if 'verm' in tone else 'Verde',.4*k,n=5)
        f.lump(0.,0.,6.9*k,.8*k,.8*k,.8*k,tone,n=5,bands=2)


def fishermen(rng):
    """The painted sheds of the fishermen on stilts beside the mouth of the Trancão, with their landing stage and boats."""
    f = Real('Praia dos Pescadores',122.,436.,0.,-32.)
    for i,(tone,trim) in enumerate((('Azul','Branco'),('Branco','Encarnado'),('Verde','Branco'),('Amarelo','Azul'),('Tijolo','Branco'),('Azul claro','Encarnado'))):
        g = f.child(-17.+8.2*i,-9.+rng.uniform(-1.4,1.4),2.2,rng.uniform(-5.,5.))
        w, l, h = 5.6, 7., 3.9
        for u in (-.42,.42):
            for v in (-.42,.42):
                g.tube((u*w,v*l,-3.),(u*w,v*l,0.),.2,'Estaca',n=4)
        g.box(0.,0.,.5*h,w,l,h,tone)
        for j in range(5):
            g.box((j/4.-.5)*w,-.5*l-.03,.5*h,.16,.1,h,trim)
        g.face([(-.5*w,-.5*l,h),(.5*w,-.5*l,h),(0.,-.5*l,h+1.7)],tone)
        for s in (-1,1):
            g.face([(s*.58*w,-.57*l,h-.25),(s*.58*w,.57*l,h-.25),(0.,.57*l,h+1.85),(0.,-.57*l,h+1.85)],'Telha' if i%3 else 'Cinza')
        g.box(.1*w,-.5*l-.08,1.5,1.5,.1,3.,'Tábua escura')
        g.box(-.28*w,-.5*l-.08,2.2,1.1,.1,1.1,vidros[(i*5+2)%6])
    f.box(3.5,-16.,1.7,56.,4.6,.4,'Tábua')
    for i in range(12):
        f.tube((-23.+4.8*i,-18.,-1.),(-23.+4.8*i,-18.,2.8),.2,'Estaca',n=4)
    for i in range(3):
        f.box(-14.+17.*i,2.,1.4,2.6,34.,.3,'Tábua')


def clam_diggers(rng):
    """Men who dig for clams on the flats at ebb tide, with their buckets."""
    n = 0
    for _ in range(900):
        x, d = rng.choice(((-205.,716.),(-66.,712.),(22.,652.)))
        x, d = x+rng.gauss(0.,22.), d+rng.gauss(0.,10.)
        z = float(relevo(np.array([x]),np.array([d]))[0][0])
        if not .05 < z < .5 or n > 11:
            continue
        n += 1
        f, k = small('Mariscadores',x,d,z,rng.uniform(0.,360.))
        h = 2.8*k
        cloth_ = rng.choice(('Azul escuro','Verde','Laranja','Amarelo'))
        for s in (-1,1):
            f.tube((0.,s*.07*h,-.05*h),(0.,s*.05*h,.45*h),.06*h,'Azul escuro',n=4)
        f.tube((0.,0.,.42*h),(.26*h,0.,.62*h),.1*h,cloth_,.12*h,n=5)
        f.lump(.34*h,0.,.66*h,.07*h,.07*h,.08*h,'Pele morena',n=5,bands=2)
        f.tube((.24*h,.08*h,.56*h),(.32*h,.08*h,.1*h),.03*h,'Pele morena',n=3)
        f.tube((-.3*h,.3*h,0.),(-.3*h,.3*h,.16*h),.09*h,rng.choice(('Encarnado','Azul claro','Amarelo')),.11*h,n=6)


# --- Lights --------------------------------------------------------------------------------------

def lights():
    """Projectors on the pylons, pools of light on the road and the lamps of the walkway."""
    dim = dict(dawn=.16,evening=.05,dusk=.7)
    for x,d,turn,l,*_ in varinos[:2]:
        glow((x,d-.21*l,.21*l),6.*(escala(d)/.06)**2,.13,'ffca7c','Lanterna do varino',
             (x,d,.56*l),**dim)
    for s,watts in ((0.,330.),(vao,130.)):
        x, d, a = (float(np.interp(s,_s,q)) for q in (_X,_D,_a))
        for side in (-1,1):
            u, v = x+side*21.*cos(a), d+side*21.*sin(a)
            glow((u-side*4.-8.,v-64.,6.),watts,1.2,'fff0dc','Projector dos pilares',(u-side*3.,v,86.),**dim)
            glow((u+side*22.,v-30.,54.),watts*.5,.8,'ffe9cf','Projector dos pilares',(u-side*4.,v,122.),**dim)
    for i,s in enumerate(np.arange(-440.,640.,72.).tolist()):
        glow(via(s,(-6.,6.)[i%2],9.),9.*(escala(via(s)[1])/.066)**2,.2,'ffd9a4','Luz do tabuleiro',**dim)
    for i in range(6,len(passadico)-10,20):
        p = passadico[i]
        x, d = beside(p,largo+.5)
        solar_lamp(x,d,estrado-.4)
        if i%40 == 6 or d < 330.:
            glow((x,d-.6,estrado+3.8),39.*(escala(d)/.15)**2,.1,'ffd6a0','Candeeiro do passadiço',**dim)
    x, d = mirante[-1][:2]
    glow((x+3.,d-5.,estrado+4.6),9.,.15,'ffd6a0','Candeeiro do miradouro',**dim)
    for at,to,watts,tone in (((214.,1640.,6.),(236.,1700.,70.),46.,'dfeaff'),((262.,1650.,20.),(250.,1700.,118.),40.,'ffe9cf'),((470.,2090.,8.),(474.,2230.,30.),26.,'ffdcb0'),((500.,2470.,10.),(520.,2560.,70.),20.,'fff0dc'),((610.,2530.,10.),(628.,2620.,70.),18.,'fff0dc')):
        glow(at,watts,.4,tone,'Projector do Parque das Nações',to,**dim)
    for i in range(3,24,4):
        p = passeio[i]
        x, d = beside(p,2.6)
        z = float(relevo_do_parque(np.array([x]),np.array([d]))[0][0])
        solar_lamp(x,d,z,7.)
        glow((x-3.,d-2.,z+6.),5.*(escala(d)/.08)**2,.12,'ffd6a0','Candeeiro do passeio',**dim)


# --- Horizon ---------------------------------------------------------------------------------

def painted(parts, name, x, d, z, haze_, flood=0., scale=1.):
    bd.put(parts,name,x,d,z,.1,haze=haze_,flood=flood,paint=True,scale=scale/lens.scale(d))


def fort():
    """The castle of Palmela on its hill, in frame metres."""
    from city_kit import city_parts
    b = city_parts()
    b.block(0.,0.,.03,.62,.2,.14,'cbb393')
    for u,w,h in ((-.26,.09,.2),(-.08,.1,.25),(.06,.15,.36),(.25,.09,.21)):
        b.block(u,0.,h*.5-.02,w,.2,h,'d8c1a0')
    return b


def village(seed, n, wide, church=True):
    """White houses with tiled roofs along the far shore, in frame metres."""
    from city_kit import city_parts
    b, r = city_parts(), Random(seed)
    for i in range(n):
        x, h, w = wide*(i/(n-1.)-.5)+r.uniform(-.05,.05), r.uniform(.07,.13), r.uniform(.1,.2)
        b.block(x,-.3*r.random(),h*.5,w,.1,h,r.choice(('f4eee2','f4eee2','eadfca','e6c3a0')))
        b.block(x,-.3*r.random(),h+.02,w*1.06,.11,.045,r.choice(('b9674a','a9573d','c47a58')))
    if church:
        b.block(.1*wide,.05,.13,.22,.1,.26,'f7f2e8')
        b.block(.1*wide+.14,.05,.19,.085,.1,.38,'f7f2e8')
        b.block(.1*wide+.14,.05,.4,.05,.08,.07,'b9674a')
    return b


def estate(r):
    """One of the housing blocks on the heights, in frame metres."""
    from city_kit import city_parts
    b = city_parts()
    w, h = r.choice((.16,.2,.42,.55)), r.uniform(.26,.5)
    b.block(0.,0.,.5*h,w,.2,h,r.choice(('f0e9dc','e6dccb','dcb8a0','f4f0e6')))
    for i in range(int(h/.075)-1):
        b.block(0.,-.1,.09+.075*i,w*.9,.012,.03,'8b98a4')
    return b


def end_range(name, left):
    """Let a painted range stop at its foot instead of running on along the horizon."""
    import bmesh, bpy
    for ob in [o for o in bpy.data.objects if o.name.startswith('Valley • '+name)]:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        gone = []
        for v in bm.verts:
            q = ob.matrix_basis @ v.co
            if lens.see(C*q.x-S*q.y,S*q.x+C*q.y,q.z)[0] < left:
                gone.append(v)
        bmesh.ops.delete(bm,geom=gone,context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()


def horizon_lines():
    """The low far shore with Alcochete and Montijo, behind it the castle hill of Palmela, São Luís and the ridge of the Arrábida,
    on the right the heights of Olivais and Chelas behind the Parque das Nações."""
    serra = bd.mountains('Serra da Arrábida',[(-31.,.3),(-7.,.34),(-5.,.5),(-3.8,.74),(-2.8,1.06),(-2.,1.42),(-1.55,1.52),(-1.1,1.36),(-.6,1.16),(-.1,1.22),(.5,1.56),(1.1,1.84),(1.6,1.8),(2.1,1.86),(2.8,2.2),(3.5,2.42),(4.3,2.34),(5.3,2.04),(6.4,1.74),(7.6,1.5),(9.,1.36),(11.,1.22),(14.,1.06),(18.,.9),(31.,.7)],
                         152.,costa,haze=.46,sky=.14,rugged=.5,rock=('a39a9e','6b6776'),cover=('55695f','7a8468'),treeline=1.3,canopy=.02,mist=.24,seed=12,detail=.75)
    bd.hills('Pinhal Novo',[(-31.,.66),(-24.,.58),(-18.,.64),(-12.,.56),(-7.,.62),(-3.,.52),(0.,.58),(6.,.62),(12.,.58),(20.,.66),(31.,.7)],136.,costa,haze=.38,woods=('5d7263','8a9168'),canopy=.04,detail=.55,seed=5,lights=(40,-20.,14.))
    far = bd.hills('Margem sul',[(-31.,.36),(-22.,.4),(-15.,.34),(-9.,.4),(-4.,.32),(1.,.38),(7.,.34),(13.,.4),(20.,.38),(31.,.42)],122.,costa,haze=.24,woods=('4a6444','8f8f57'),canopy=.08,detail=.75,seed=8,lights=(60,-19.,16.))
    lisboa = bd.hills('Olivais',[(-31.,-.2),(11.,-.2),(12.6,.1),(14.4,.42),(16.6,.66),(18.6,.92),(20.6,1.08),(23.,1.02),(26.,1.2),(31.,1.1)],108.,.4462,haze=.22,woods=('586b4c','96906a'),canopy=.05,detail=.9,seed=15,lights=(170,13.,27.),skirt=lambda u: 0. if u < 12. else 2.4)
    end_range('Olivais',11.6)
    blocks = Random(77)
    for i in range(34):
        u = 13.6+.4*i+blocks.uniform(-.2,.2)
        x, d, z = lisboa.slope(u,blocks.uniform(.0,.3))
        painted(estate(blocks),'Torres de Chelas',x,d-.4,z-.05,.24,.1)
    x, d, z = serra.crest(-1.55)
    painted(fort(),'Castelo de Palmela',x,d-.6,z-.06,.3,.5)
    for u,seed,n,wide,church,name in ((-16.4,3,26,4.4,True,'Alcochete'),(-6.9,5,15,2.6,False,'Samouco'),(-1.4,7,16,2.4,True,'Montijo'),(5.8,9,14,2.2,False,'Moita')):
        k = 1./lens.scale(119.)
        x, z = lens.at(u,costa-.0012,119.)
        painted(village(seed,n,wide,church),name,x,119.,z,.26,.25)
    # Salt pans of Samouco: bright strips along the water, with heaps of salt.
    f = Frame('Valley • Salinas do Samouco')
    pans = Random(41)
    for i in range(26):
        u, t = -13.6+.27*i+pans.uniform(-.1,.1), costa-.0006-.0022*pans.random()
        w = pans.uniform(.12,.3)
        (a,p), (b,q) = lens.at(u-w,t,118.5), lens.at(u+w,t-.0006,118.5)
        f.face([(a,118.5,p),(b,118.5,p),(b,118.5,q),(a,118.5,q)],pans.choice(('Cal','Pedra','Azul claro')))
    return serra


# ---------------------------------------------------------------------------------------------

rng = Random(1998)
group('09  •  Tejo')
serra = horizon_lines()
river()
group('10  •  Sapal de Loures')
lands()
boards(passadico)
boards(mirante,estrado-.09)
shade(passadico,150,196)
platform(*mirante[-1][:2],8.)
planting(rng)
strollers(rng)
birds(rng)
group('11  •  Ponte Vasco da Gama')
deck()
for s in (0.,vao):
    pylon(s)
stays()
piers()
deck_lamps()
traffic(rng)
group('12  •  Parque das Nações')
park(rng)
torre(rng)
twin('Torre São Gabriel',520.,2560.,24.,1.,rng)
twin('Torre São Rafael',628.,2620.,24.,-1.,rng)
halls()
station()
cable_cars()
town(rng)
group('13  •  Barcos do Tejo')
boats(rng)
clam_diggers(rng)
fishermen(rng)
lights()
haze(['Betão da ponte','Betão do tabuleiro','Betão sombra','Betão','Asfalto','Branco','Tirante','Inox'],14.,100.,.5)
finish()

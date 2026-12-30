"""Shared European streets and roofscapes. Coordinates and angles are camera-relative.

(x, d, z) is the centre of the footprint at ground height. The principal facade
looks towards -d. A positive rotation in radians carries the local x axis towards
+d. All pieces stay in the caller's collection. House heights are to the eaves.
"""
from math import atan2, cos, hypot, pi, sin
from random import Random
from mathutils import Vector
from city_plots import prune
from hillside import Batch, TreeSpan, ball, box, color, lamp, leaves, material, mesh, surface, up, xyz, yaw


# Created on demand. Each alias has a private name so that a city's landmark can
# have its own materials without changing houses built earlier or later.
_finishes = {
    'brick':      ('804432','532d25'),
    'redbrick':   ('b94d35','883325'),
    'ochre':      ('efb451','cf8537'),
    'cream':      ('f5deb4','d2b88e'),
    'rose':       ('d78c75','bd6652'),
    'sage':       ('9cab8a','6d8978'),
    'blue':       ('92bacc','638aa4'),
    'white':      ('f9f2e1','e0d5c3'),
    'stone':      ('c3b7a6','92877b'),
    'sandstone':  ('c8a782','997557'),
    'terracotta': ('d77b4e','b95338'),
    'timber':     ('aa7241','704225'),
    'tile':       ('bd5b36','853e29'),
    'redtile':    ('d86639','a34029'),
    'slate':      ('465468','253042'),
    'copper':     ('619e8c','396f65'),
    'zinc':       ('738296','485465'),
    'iron':       ('333338','191a20'),
    'bronze':     ('996642','543a29'),
    'joinery':    ('ece5d4','cabda4'),
    'linen':      ('cbb9a5','826952'),
    'bottle':     ('3c6055','1b3835'),
    'earth':      ('523c29','30241e'),
    'reveal':     ('413832','292527'),
}
_glass = {
    'cool':('394859','18232d',0),
    'smoke':('625450','292832',.05),
    'curtain':('91604a','51352f',.42),
    'amber':('ffa335','9d4822',2.74),
    'honey':('ffbf65','b7582e',1.65),
    'opal':('ffcf76','ffb567',4.7),
}
_cache = {}


def _bond(m,stone,course=None,paving=None):
    nt=m.node_tree
    n,link=nt.nodes.new,nt.links.new
    bs=nt.nodes['Principled BSDF']
    coords=nt.nodes['Texture Coordinate'].outputs['Object']
    if paving is not None:
        # Set the paving out along the walk, even on a sloped approach.
        width,depth,turn=paving
        uv=n('ShaderNodeVectorRotate')
        uv.rotation_type='Z_AXIS'
        uv.inputs['Angle'].default_value=-turn
        link(coords,uv.inputs['Vector'])
    else:
        # Project x+y onto the horizontal coordinate so the bond turns
        # corners without a stretched side.
        split=n('ShaderNodeSeparateXYZ')
        link(coords,split.inputs[0])
        along=n('ShaderNodeMath')
        along.operation='ADD'
        link(split.outputs['X'],along.inputs[0])
        link(split.outputs['Y'],along.inputs[1])
        uv=n('ShaderNodeCombineXYZ')
        link(along.outputs[0],uv.inputs[0])
        link(split.outputs['Z'],uv.inputs[1])
    brick=n('ShaderNodeTexBrick')
    link(uv.outputs[0],brick.inputs['Vector'])
    brick.inputs['Scale'].default_value=1
    brick.inputs['Brick Width'].default_value=.636 if stone else .32
    brick.inputs['Row Height'].default_value=.31 if stone else .143
    brick.inputs['Mortar Size'].default_value=.0065 if stone else .0045
    brick.inputs['Mortar Smooth'].default_value=.74
    brick.inputs['Color1'].default_value=color('fffdf5')
    brick.inputs['Color2'].default_value=color('d8d0c6' if stone else 'e4cdc4')
    brick.inputs['Mortar'].default_value=color('a49b93' if stone else 'f4dcd0')
    if paving is not None:
        brick.inputs['Brick Width'].default_value=width
        brick.inputs['Row Height'].default_value=depth
        brick.inputs['Mortar Size'].default_value=.021*min(width,depth)
        brick.inputs['Mortar'].default_value=color('817971')
    if course:
        # Slate and pantile courses follow the elevation on all four
        # planes of a hip. A dark overlap replaces the pale pointing.
        brick.inputs['Brick Width'].default_value=2.41*course
        brick.inputs['Row Height'].default_value=course
        brick.inputs['Mortar Size'].default_value=.056*course
        brick.inputs['Color2'].default_value=color('e6ded5')
        brick.inputs['Mortar'].default_value=color('91847e')
    mix=n('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.64
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(brick.outputs['Color'],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    mortar=n('ShaderNodeBump')
    mortar.invert=True
    mortar.inputs['Distance'].default_value=.086*course if course else .012
    mortar.inputs['Strength'].default_value=.44
    link(brick.outputs['Fac'],mortar.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,mortar.inputs['Normal'])
    link(mortar.outputs[0],bs.inputs['Normal'])


def city_bond(m,stone=False,*,course=None):
    """Add courses of brick, cut stone or roofing tile to a textured surface."""
    _bond(m,stone,course)
    return m


def city_paving(m,width,depth,turn=0):
    """Run stone joints across a continuous floor without thin coplanar faces."""
    _bond(m,True,paving=(width,depth,turn))
    return m


def city_pantiles(name,tone,shade,*,rib=.15,course=.07):
    """Curved clay tiles, drawn by the shader. The ribs run down the slope of any roof, whatever its bearing."""
    nt=city_bond(surface(name,tone,.8,texture=(shade,(1.1,1.3,2.1),.02)),course=course).node_tree
    add,link=nt.nodes.new,nt.links.new
    def maths(op,a,b=0.):
        n=add('ShaderNodeMath')
        n.operation=op
        for socket,v in zip(n.inputs,(a,b)):
            if isinstance(v,(int,float)):
                socket.default_value=v
            else:
                link(v,socket)
        return n.outputs[0]
    place,split,side=add('ShaderNodeNewGeometry'),add('ShaderNodeSeparateXYZ'),add('ShaderNodeCombineXYZ')
    unit,dot,mix,bump=add('ShaderNodeVectorMath'),add('ShaderNodeVectorMath'),add('ShaderNodeMixRGB'),add('ShaderNodeBump')
    link(place.outputs['True Normal'],split.inputs[0])
    link(maths('MULTIPLY',split.outputs[1],-1.),side.inputs[0])
    link(split.outputs[0],side.inputs[1])
    unit.operation,dot.operation='NORMALIZE','DOT_PRODUCT'
    link(side.outputs[0],unit.inputs[0])
    link(place.outputs['Position'],dot.inputs[0])
    link(unit.outputs[0],dot.inputs[1])
    wave=maths('SINE',maths('MULTIPLY',dot.outputs['Value'],2*pi/rib))
    shader=nt.nodes['Principled BSDF']
    mix.blend_type,mix.inputs[0].default_value='MULTIPLY',.7
    link(shader.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(maths('ADD',maths('MULTIPLY',wave,.2),.8),mix.inputs[2])
    link(mix.outputs[0],shader.inputs['Base Color'])
    bump.inputs['Distance'].default_value,bump.inputs['Strength'].default_value=.03,.6
    link(wave,bump.inputs['Height'])
    link(shader.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],shader.inputs['Normal'])
    return name


def city_material(mat):
    """Resolve a kit colour, six-digit hex, existing material name or material."""
    if not isinstance(mat,str): return mat
    if mat in _cache: return _cache[mat]
    if mat in _finishes:
        light,dark=_finishes[mat]
        metal=mat in ('iron','copper','zinc','bronze')
        scale=(8,8,.72) if mat=='timber' else (2.1,2.3,2.6)
        m=surface('Town • '+mat,light,.37 if metal else .68,.57 if metal else 0,
                  (dark,scale,.007 if metal else .014))
        if mat in ('brick','redbrick','stone','sandstone'):
            _bond(m,mat in ('stone','sandstone'))
    elif mat in _glass:
        light,dark,glow=_glass[mat]
        m=surface('Town • '+mat,light,.21,.41,(dark,(4.81,4.81,1.16),.001),glow)
        if glow and mat!='opal':
            nt=m.node_tree
            bs=nt.nodes['Principled BSDF']
            nt.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
    else:
        return material(mat.lstrip('#'))
    _cache[mat]=m
    return m


_box_faces=((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6))


class _Parts:
    """Join repeated small parts in local metres before handing them to Blender."""
    def __init__(self):
        self.vs,self.fs,self.ids,self.slots=[],[],[],{}
        self.crown_faces = []

    def add(self,vs,fs,m):
        k=len(self.vs)
        self.vs.extend(vs)
        self.fs.extend(tuple(k+i for i in f) for f in fs)
        self.ids.extend([self.slots.setdefault(m,len(self.slots))]*len(fs))

    def face(self,points,m):
        self.add(points,[tuple(range(len(points)))],m)

    def block(self,x,y,z,w,d,h,m):
        a,b,c=w/2,d/2,h/2
        self.add([(i,j,k) for k in (z-c,z+c) for j in (y-b,y+b) for i in (x-a,x+a)],_box_faces,m)

    def tube(self,a,b,r,m,tip=None,n=8):
        p,q=Vector(a),Vector(b)
        axis=(q-p).normalized()
        side=axis.orthogonal().normalized()
        other=axis.cross(side)
        disc=[side*cos(i*2*pi/n)+other*sin(i*2*pi/n) for i in range(n)]
        vs=[p+u*r for u in disc]+[q+u*(r if tip is None else tip) for u in disc]
        fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.add(vs,fs+[tuple(reversed(range(n))),tuple(range(n,2*n))],m)

    def limb(self,points,r,s):
        # Transport one bark ring around the bend to keep the silhouette continuous.
        end=len(points)-1
        count=11 if r>.11 else 7
        vs,fs=[],[]
        side=Vector((0,1,0))
        for j,p in enumerate(points):
            tangent=(points[min(j+1,end)]-points[max(j-1,0)]).normalized()
            other=tangent.cross(side).normalized()
            side=other.cross(tangent)
            radius=s+(r-s)*(1-j/end)**1.14
            for k in range(count):
                angle=k*2*pi/count
                vs.append(p+(side*cos(angle)+other*sin(angle))*radius)
                if j:
                    lo=(j-1)*count
                    u,v=lo+k,lo+(k+1)%count
                    fs.append((u,v,v+count,u+count))
        fs.extend([tuple(reversed(range(count))),tuple(range(len(vs)-count,len(vs)))])
        self.add(vs,fs,'Bark')

    def vertical(self,x,y,z0,z1,r,m,tip=None,n=12):
        self.tube((x,y,z0),(x,y,z1),r,m,tip,n)

    def draw(self,name,x,d,z,rot=0,edge=0):
        if not self.vs: return
        ob=mesh(name,self.vs,self.fs,[city_material(m) for m in self.slots],indices=self.ids)
        ob.location=xyz(x,d,z)
        ob.rotation_euler.z=rot-yaw
        TreeSpan.save(ob, self.crown_faces)
        if edge:
            mod=ob.modifiers.new('Edge highlights','BEVEL')
            mod.width=edge
            mod.segments=1
            mod.harden_normals=True
        return ob


class _Front:
    """A facade measured along the wall and out towards the street."""
    def __init__(self,b,face,w,d):
        self.b=b
        self.u,self.v=((1,0),(0,1),(-1,0),(0,-1))[face]
        self.distance=(w if self.v else d)/2
        self.width=d if self.v else w

    def at(self,x,y,z):
        return self.u*x+self.v*(self.distance+y),self.v*x-self.u*(self.distance+y),z

    def block(self,x,y,z,w,d,h,m):
        self.b.block(*self.at(x,y,z),*( (d,w) if self.v else (w,d) ),h,m)

    def tube(self,a,b,r,m,n=6):
        self.b.tube(self.at(*a),self.at(*b),r,m,n=n)

    def panel(self,outline,y,thick,m):
        # Outline is anticlockwise in the elevation. Front faces point outwards.
        n=len(outline)
        vs=[self.at(u,t,h) for t in (y,y-thick) for u,h in outline]
        fs=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
        fs.extend((i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n))
        self.b.add(vs,fs,m)


# Public for city-specific arcade, dome, boat and landmark details.
city_parts = _Parts


def _window(f,u,z,w,h,frame,glass,detail,out=0,shutters=False,sash=None):
    s=min(w,h*.73)
    sash=sash or frame
    def part(dx,dy,dz,width,depth,height,m):
        f.block(u+dx*s,out+dy*s,z+dz*s,width,depth*s,height,m)
    if detail==0:
        part(0,.017,0,w,.039,h,glass)
        return
    part(0,.021,0,w*1.162,.046,h+.14*s,frame)
    part(0,.047,0,w,.016,h,'reveal')
    part(0,.059,0,w-.094*s,.014,h-.11*s,glass)
    part(0,.083,0,.039*s,.042,h-.041*s,sash)
    part(0,.086,h/s*.16,w-.04*s,.042,.042*s,sash)
    part(0,.088,-h/s*.5-.053,w+.245*s,.202,.095*s,frame)
    if detail<2: return
    for sign in (-1,1):
        part(sign*(w/s*.5+.032),.082,0,.088*s,.107,h+.057*s,frame)
        part(0,.074,sign*h/s*.476,w,.058,.043*s,frame)
        if glass in ('amber','honey','curtain'):
            part(sign*(w/s*.5-.115),.07,0,.091*s,.008,h-.111*s,'linen')
    part(0,.071,-h/s*.164,w-.029*s,.027,.022*s,sash)
    part(0,.06,h/s*.5+.067,w+.213*s,.146,.072*s,frame)
    if shutters:
        m='bottle' if shutters is True else shutters
        for sign in (-1,1):
            a=sign*(w/s*.5+.231)
            part(a,.047,0,.284*s,.091,h+.085*s,m)
            for offset in (-.33,.33):
                part(a,.096,offset*h/s,.293*s,.027,.054*s,m)
            for i in (-2,-1,0,1,2):
                part(a,.096,i*h/s*.114,.245*s,.024,.022*s,m)


def _balcony(f,u,z,w,h,detail):
    depth=h*.244
    f.block(u,depth*.5,z,w,depth,h*.039,'joinery')
    f.block(u,depth*.97,z+h*.303,w,.026*h,h*.029,'iron')
    f.block(u,depth*.97,z+h*.081,w,.018*h,h*.017,'iron')
    n=max(3,round(w/(h*(.099 if detail<2 else .069))))
    for i in range(n+1):
        a=u+w*(i/n-.5)
        f.block(a,depth*.97,z+h*.163,h*.014,h*.014,h*.291,'iron')
    for s in (-1,1):
        a=u+s*w*.5
        f.block(a,depth*.5,z+h*.303,h*.022,depth,h*.026,'iron')
        f.block(a,depth*.143,z-h*.075,h*.058,depth*.293,h*.133,'stone')


def _facade(f,h,floors,bays,frame,detail,shutters,balconies,door,rng,style=''):
    story=h/floors
    pitch=f.width/(bays+.21)
    width=min(pitch*(.473 if shutters else .59),story*.413)
    height=min(story*.624,width*2.04)
    entrance=bays//2 if door and bays%2 else 0
    classical=style in ('hip','mansard')
    sash='iron' if classical else frame
    if detail==2:
        f.block(0,.064*story,h-.071*story,f.width,.076*story,.022*story,'iron')
        for side in [-1,1]:
            a=side*(f.width*.5-.034*story)
            f.tube((a,.041*story,.046*story),(a,.041*story,h-.071*story),.018*story,'iron')
            for i in range(floors):
                f.tube((a,.041*story,(i+.153)*story),(a,.041*story,(i+.189)*story),.027*story,'bronze')
    for level in range(floors):
        bottom=level*story
        balcony=balconies and detail and level in (1,floors-1)
        if balcony: _balcony(f,0,bottom+.112*story,f.width*.928,story,detail)
        for i in range(bays):
            a=(i-(bays-1)*.5)*pitch
            glass=rng.choice(['cool','cool','smoke','smoke','curtain','amber','honey'])
            if level==0 and door and i==entrance:
                w=width*1.15
                f.block(a,.022*w,.407*story,w*1.2,.05*w,.814*story,frame)
                f.block(a,.058*w,.38*story,w,.055*w,.76*story,'bottle')
                if detail:
                    f.block(a,.091*w,.651*story,w*.868,.027*w,.151*story,glass)
                    f.block(a,.113*w,.647*story,.044*w,.027*w,.166*story,frame)
                    for side in (-1,1):
                        f.block(a+side*w*.219,.097*w,.31*story,.361*w,.031*w,.419*story,'reveal')
                    f.block(a,.102*w,.821*story,w*1.35,.244*w,.087*w,frame)
                    f.block(a,.114*w,.018*story,w*1.26,.418*w,.04*story,'stone')
                if detail==2:
                    for side in (-1,1):
                        f.block(a+side*.539*w,.089*w,.416*story,w*.097,.14*w,.763*story,frame)
                        for v in (.183,.414):
                            f.block(a+side*.212*w,.117*w,v*story,w*.315,.029*w,.181*story,'bottle')
                    f.block(a-.071*w,.147*w,.38*story,.039*w,.042*w,.127*story,'bronze')
                    f.block(a,.158*w,.837*story,w*1.417,.227*w,.041*w,frame)
                    if classical:
                        f.panel([(a-w*.696,story*.845),(a+w*.696,story*.845),(a,story*.966)],
                                .176*w,.169*w,frame)
            else:
                wh=.686*story if balcony else height
                center=bottom+story*(.48 if balcony else .518)
                _window(f,a,center,width,wh,frame,glass,detail,shutters=shutters,sash=sash)
                if detail==2 and classical:
                    f.block(a,width*.113,center+wh*.5+width*.104,
                            width*.174,.089*width,width*.145,frame)


def _tiles(b,corners,s,mat,detail):
    """Folded seams on sheet metal, rounded pantile ribs and overlapping tile rows."""
    if not detail: return
    a,c,d,e=map(Vector,corners)
    if (a-c).length<.16*s: return
    tile=mat in ('tile','redtile')
    zinc=mat in ('zinc','copper','slate')
    if not (tile or zinc): return
    ribs=round((a-c).length/((.108 if tile else .258)*s))
    ribs=min(48 if detail==2 else 24,max(2,ribs))
    height=min((a-e).length,(c-d).length)
    if height<.08*s: return
    for i in range(1,ribs):
        pos=i/ribs
        w=(.237 if tile else .061)/ribs
        def relief(u,t):
            z=s*(.011 if tile else .009)*t
            return a.lerp(c,u)+up*z,e.lerp(d,u)+up*z
        p,q=relief(pos-w,-.061)
        r,t=relief(pos+w,-.061)
        u,v=relief(pos,1)
        b.add((p,u,r,t,v,q),[(0,1,4,5),(1,2,3,4)],mat)
    if tile and detail==2:
        count=min(17,max(4,round(height/(.122*s))))
        for i in range(1,count):
            u=i/count
            p,q=a.lerp(e,u),c.lerp(d,u)
            lip=up*s*.009
            b.add((p,q,q+lip,p+lip,c.lerp(d,u+.344/count),a.lerp(e,u+.344/count)),
                  [(0,1,2,3),(3,2,4,5)],mat)


def roof_trim(b,rows,s,cap,*,metal=False):
    """Dress a rectangular roof loft. Each course is (height, width, depth).

    Unlike a gable, a hip cuts the outer standing seams short. Terminate
    each at the sloping arris and keep the same spacing across a mansard.
    """
    pitch = .464*s
    for (z,w,d),(top,W,D) in zip(rows,rows[1:]):
        for i in (-1,1):
            for j in (-1,1):
                b.tube((i*w*.5,j*d*.5,z),(i*W*.5,j*D*.5,top),.033*s,cap,n=5)
        if not metal:
            continue
        for end in (False,True):
            a,c,u,v = (d,w,D,W) if end else (w,d,W,D)
            if c<=v:
                continue
            for j in range(round(a/(2*pitch))):
                x = (j+.5)*pitch
                t = 1. if 2*x<=u else (a-2*x)/(a-u)
                for sign in (-1,1):
                    for side in (-1,1):
                        seam = []
                        for k in (0.,t):
                            y = side*(c+k*(v-c))*.5
                            for m in (-1,0,1):
                                q = sign*x+m*.018*s
                                h = z+k*(top-z)+(.026 if m==0 else -.002)*s
                                seam.append((y,q,h) if end else (q,y,h))
                        faces = [(0,1,4,3),(1,2,5,4)]
                        if (side>0) != end:
                            faces = [f[::-1] for f in faces]
                        b.add(seam,faces,cap)
    z,w,d = rows[-1]
    if d<.28*s:
        b.block(0,0,z,w+.041*s,max(d,.086*s),.051*s,cap)
    else:
        for sign in (-1,1):
            b.block(0,sign*d*.5,z,w,.071*s,.049*s,cap)
            b.block(sign*w*.5,0,z,.071*s,d,.049*s,cap)


def roof_light(b,x,eave,ridge,s,trim='zinc',glass='cool',*,front=False):
    """A two-pane skylight. Turn the roof axes for a street-facing gable."""
    y,z = eave
    dy,dz = ridge[0]-y,ridge[1]-z
    span = hypot(dy,dz)
    y,z = y+.46*dy,z+.46*dz
    c,t = abs(dy)/span,(dz if dy>0 else -dz)/span
    a,h = .173*s,min(.278*s,.31*span)
    # Each sash and flashing shares the same orthonormal roof axes.
    def frame(u,v,w,d,top,mat):
        vs = [(x+u+i,y+c*(v+j)-t*k,z+t*(v+j)+c*k)
              for k in (-.014*s,top*s) for j in (-d,d) for i in (-w,w)]
        if front:
            vs = [(-v,u,h) for u,v,h in vs]
        b.add(vs,_box_faces,mat)
    for sign in (-1,1):
        frame(sign*(a+.021*s),0,.021*s,h+.042*s,.048,trim)
        frame(0,sign*(h+.021*s),a,.021*s,.048,trim)
    frame(0,0,a,.016*s,.051,trim)
    frame(0,0,a,h,.031,glass)


def _roof_panels(b,w,d,h,r,roof,mat,frame,s,wall,detail,skylights):
    """Form closed roof volumes, including the triangular ends behind the fascia."""
    a=w*.5+s*.049
    c=d*.5+s*.059
    if roof=='flat':
        b.block(0,0,h+r*.5,a*2,c*2,r,mat)
        b.block(0,0,h+r,2*a+.032*s,2*c+.032*s,s*.04,frame)
        return
    if roof in ('hip','mansard'):
        def band(lo,hi):
            vs=[(u*x,v*y,z) for x,y,z in (lo,hi) for v in (-1,1) for u in (-1,1)]
            b.add(vs,_box_faces,mat)
            for face in _box_faces[2:]:
                _tiles(b,[vs[i] for i in face],s,mat,detail)
                if detail:
                    b.tube(vs[face[0]],vs[face[3]],.019*s,mat)
        base=(a,c,h)
        if roof=='mansard':
            knee=(a*.86,c*.777,h+r*.786)
            band(base,knee)
            b.block(0,0,knee[2],knee[0]*2+.038*s,knee[1]*2+.038*s,.035*s,mat)
            base=knee
        band(base,(max(.046*a,a-.684*c),.032*c,h+r))
        return
    front=roof!='gable'
    decorative=roof in ('dutch','step')
    rise=min(.76*r,max(.42*r,r-.195*d)) if decorative else r
    span,length=(a,c) if front else (c,a)
    def point(t,u,z):
        return (-u,t,z) if front else (t,u,z)
    vs=[point(t,u,z) for t in (-length,length) for u,z in ((-span,h),(span,h),(0,h+rise))]
    b.add(vs,[(0,3,5,2),(1,2,5,4),(0,1,4,3)],mat)
    b.add(vs,[(0,2,1),(3,4,5)],wall)
    for face in [(0,3,5,2),(4,1,2,5)]:
        _tiles(b,[vs[i] for i in face],s,mat,detail)
    for sign in (-1,1):
        for u in [-span,span]:
            b.tube(point(sign*length,u,h),point(sign*length,0,h+rise),s*.026,mat if decorative else frame)
    b.tube(point(-length,0,h+rise),point(length,0,h+rise),s*.037,mat)
    if skylights and front and d>2.65*s:
        # Leave the back quarter of the roof clear for chimney pots.
        for side in (-span,span):
            for x in (-.252*d,0):
                roof_light(b,x,(side,h),(0,h+rise),s,glass='smoke',front=True)


def _attic(f,h,r,roof,wall,frame,detail,s):
    w=f.width
    if roof=='step':
        for j in range(5):
            span=(1-.199*j)*w
            f.block(0,.058*s,h+r*(j+.5)/5,span,.144*s,r*.201,wall)
            cap=span if j==4 else .0995*w
            for sign in [0] if j==4 else [-1,1]:
                f.block(sign*(span-cap)*.5,.067*s,h+r*(j+1)/5,cap+.034*s,.188*s,.039*s,frame)
    if roof=='dutch':
        # Bell gable with a rounded stone head and a swept shoulder.
        side=[(w*.503,h),(w*.503,h+r*.095)]
        for i in range(1,10):
            a=pi*.5*i/9
            side.append((w*(.5-.311*sin(a)),h+r*(.095+.553*(1-cos(a)))))
        side.extend([(w*.189,h+r*.783),(w*.223,h+r*.787),(w*.223,h+r*.823)])
        for j in range(1,11):
            t=j*pi/20
            side.append((w*.223*cos(t),h+r*(.823+.177*sin(t))))
        points=side+[(-x,z) for x,z in reversed(side[:-1])]
        f.panel(points,.13*s,.158*s,wall)
        for p,q in zip(points,points[1:]):
            f.tube((p[0],.14*s,p[1]),(q[0],.14*s,q[1]),.033*s,frame,8)
        f.block(0,.14*s,h+r*.811,w*.474,.131*s,.041*s,frame)
        if detail:
            for sign in (-1,1):
                def point(t):
                    a=t*pi*1.86
                    radius=.061*w*(1-.88*t)
                    return (sign*(.427*w+radius*sin(a)),.159*s,h+.159*r-radius*cos(a))
                for j in range(12):
                    f.tube(point(j/12),point((j+1)/12),.016*s,frame)
            f.block(0,.19*s,h+.68*r,w*.056,s*.31,s*.041,'iron')
    if r>.32*s:
        out=s*(.139 if roof in ('step','dutch') else .071)
        _window(f,0,h+r*.324,min(w*.204,r*.309),r*.374,frame,'smoke',detail,out)


def _dormers(f,h,r,n,s,roof,mat,frame,detail,rng):
    if n<=0 or r<.26*s: return
    span=f.width/(n+.43)
    w=min(r*.48,span*.607,s*.487)
    height=min(.512*r,.657*s)
    inset=f.distance*(.032 if roof=='mansard' else .111)
    depth=f.distance*(.193 if roof=='mansard' else .629)
    for i in range(n):
        a=(i-(n-1)*.5)*span
        z=h+.165*r
        f.block(a,-inset-depth*.5,z+height*.5,w,depth,height,mat)
        _window(f,a,z+.487*height,w*.693,height*.81,frame,
                rng.choice(['cool','smoke','amber','curtain']),min(1,detail),-inset)
        f.block(a,-inset-depth*.5,z+height,w*1.128,depth+.054*s,.047*s,mat)
        if detail:
            f.panel([(a-w*.555,z+height),(a+w*.555,z+height),(a,z+height+w*.26)],
                    -inset+.031*s,depth+.021*s,mat)
            for sign in (-1,1):
                f.tube((a+w*.545*sign,-inset+.046*s,z+height),
                       (a,-inset+.046*s,z+height+w*.26),s*.017,frame)


def _slate_dormers(f,h,r,n,s,roof,mat,frame,detail,rng):
    """Gabled dormers with valleys terminating on the host roof plane."""
    if n<=0 or r<.26*s: return
    half=f.width*.5+.049*s
    eave=f.distance+.059*s
    run=eave*(.968 if roof=='hip' else 1.)
    retreat=min(.954*half,.684*eave) if roof=='hip' else 0
    # Leave the hipped ends clear at the level of the dormer eaves.
    span=2*(half-.66*retreat)
    n=min(n,max(1,int(span/(.594*s))))
    pitch=span/(n+.25)
    w=min(r*.485,pitch*.68,s*.476)
    sill=h+.151*r
    top=h+.639*r
    ridge=top+.281*w
    def at(z):
        return .059*s-run*(z-h)/r
    front=at(sill)
    for i in range(n):
        x=(i-(n-1)*.5)*pitch
        f.panel([(x-w/2,sill-.022*s),(x+w/2,sill-.022*s),
                 (x+w/2,top-.009*s),(x,ridge-.009*s),(x-w/2,top-.009*s)],
                front,front-at(ridge),frame)
        _window(f,x,sill+.521*(top-sill),w*.681,(top-sill)*.768,frame,
                rng.choice(['cool','smoke','amber','curtain']),min(1,detail),front)
        for side in (-1,1):
            u=x+side*.574*w
            z=top-.074*w*.562
            vs=[f.at(x,front+.037*s,ridge),f.at(u,front+.037*s,z),
                f.at(u,at(z),z),f.at(x,at(ridge),ridge)]
            f.b.add(vs,[(0,1,2,3) if side>0 else (3,2,1,0)],mat)
            if detail:
                f.b.tube(vs[0],vs[1],.017*s,mat,n=5)


def city_house(x,d,z,w,depth,h,wall='ochre',roof='gable',rot=0,*,floors=None,bays=None,
               roof_mat=None,roof_h=None,trim_mat=None,shutters=False,balconies=False,
               dormers=None,chimney=True,door=True,detail=None,seed=None,slate_dormers=False,
               skylights=False):
    """Historic house with a centre footprint and h measured to its eaves.

    Roof options are gable (ridge along x), front, dutch, step, mansard, hip and
    flat. Detail 0 is for the distant skyline, 1 for streets, 2 for close facades.
    """
    rng=Random(seed if seed is not None else round(x*1073)+round(d*5191)+round(h*79))
    detail=(0 if h<2.4 else 1 if h<4.9 else 2) if detail is None else detail
    floors=max(1,int(floors or min(6,max(2,round(h/2.31)))))
    s=h/floors
    bays=max(1,int(bays or min(10,max(2,round(w/(s*.68))))))
    frame=trim_mat or 'joinery'
    mat=roof_mat or ('zinc' if roof=='mansard' else 'slate' if roof in ('dutch','step','flat') else 'tile')
    front=roof in ('front','dutch','step')
    r=roof_h if roof_h is not None else (
        s*.104 if roof=='flat' else min(w*.573,s*1.215) if front else min(depth*.375,s*.92))
    shell=box(xyz(x,d,z+h*.5),(w,depth,h),city_material(wall),s*.006 if detail else 0,rot-yaw)
    b=_Parts()
    b.block(0,0,s*.041,w+.032*s,depth+.032*s,s*.082,'stone')
    b.block(0,0,h-.029*s,w+.084*s,depth+.088*s,.062*s,frame)
    if detail:
        b.block(0,0,h-.081*s,w+.028*s,depth+.028*s,.05*s,frame)
        for j in range(1,floors):
            if j==1 or roof=='mansard':
                b.block(0,0,j*s,w+.051*s,depth+.046*s,.043*s,frame)
    f=_Front(b,0,w,depth)
    _facade(f,h,floors,bays,frame,detail,shutters,balconies,door,rng,roof)
    if abs(sin(rot))>.071 or detail==2:
        face=3 if sin(rot)>0 else 1
        n=max(1,min(9,round(depth*bays/w)))
        _facade(_Front(b,face,w,depth),h,floors,n,frame,max(0,detail-1),False,False,False,rng)
    if cos(rot)<0:
        _facade(_Front(b,2,w,depth),h,floors,bays,frame,max(0,detail-1),False,False,False,rng)
    _roof_panels(b,w,depth,h,r,roof,mat,frame,s,wall,detail,skylights)
    if front:
        _attic(f,h,r,roof,wall,frame,detail,s)
    elif roof!='flat' and (dormers or (dormers is None and detail)):
        n=max(1,round(bays*.68)) if dormers is None or isinstance(dormers,bool) else int(dormers)
        dormer=_slate_dormers if slate_dormers and roof in ('gable','hip') else _dormers
        dormer(f,h,r,n,s,roof,mat,frame,detail,rng)
    if chimney:
        count=1 if chimney is True else int(chimney)
        for i in range(count):
            a=w*((i+.5)/count-.5) if count>1 else w*rng.choice([-.326,.326])
            y=depth*(.25 if front else .115)
            top=h+r*(.74 if front else .917)+.267*s
            b.block(a,y,(h+top)*.5,s*.194,s*.234,top-h,'brick')
            b.block(a,y,top,s*.235,s*.262,s*.046,'stone')
            if detail:
                for sign in [-1,1]:
                    b.vertical(a+s*.05*sign,y,top,top+s*.105,s*.037,'terracotta')
    b.draw('Town • '+roof,x,d,z,rot)
    return shell


def city_lamp(x,d,z,h=3,style='classic',power=None,rot=0):
    """Cast-iron street light. power=0 keeps the luminous panes only."""
    b=_Parts()
    def lathe(x,profile,m='iron',n=12):
        for (a,r),(c,t) in zip(profile,profile[1:]):
            b.vertical(h*x,0,a*h,c*h,h*r,m,h*t,n)
    modern=style=='modern'
    lathe(0,[(0,.055),(.052,.054),(.067,.041),(.19,.032),(.222,.021),(.776,.014)])
    if not modern:
        for t,r in [(.069,.046),(.193,.036),(.223,.026),(.72,.024),(.741,.022)]:
            lathe(0,[(t,r),(t+.012,r*.924)])
    if style=='double':
        for a in (-1,1):
            b.tube((0,0,h*.768),(a*.182*h,0,h*.768),.012*h,'iron')
            b.tube((0,0,h*.633),(a*.155*h,0,h*.768),.008*h,'iron')
        lathe(0,[(.77,.022),(.813,.009),(.842,.003)],'bronze')
    for t in (-.182,.182) if style=='double' else (0,):
        lathe(t,[(.766,.021),(.787,.052),(.796,.052)])
        if style=='globe':
            p=xyz(x+t*h*cos(rot),d+t*h*sin(rot),z+h*.895)
            ball(p,(h*.096,h*.096,h*.104),city_material('opal'))
        elif modern:
            lathe(t,[(.792,.042),(.92,.063)],'opal',18)
            lathe(t,[(.92,.078),(.947,.078),(.967,.025)])
        else:
            lathe(t,[(.79,.047),(.921,.077)],'opal',6)
            for i in range(6):
                a=i*pi/3
                b.tube(((t+.049*cos(a))*h,.049*sin(a)*h,.788*h),
                       ((t+.079*cos(a))*h,.079*sin(a)*h,.922*h),.0043*h,'iron',n=5)
            lathe(t,[(.918,.088),(.93,.088),(.971,.026)],'iron',6)
            lathe(t,[(.97,.015),(.989,.017),(1,.005)],'bronze')
        watts=power if power is not None else 4.65*h*h
        if watts>0:
            p=xyz(x+t*h*cos(rot),d+t*h*sin(rot),z+.824*h)
            lamp('Promenade lamp',p,watts*(.65 if t else 1),h*.123,'ffc57f')
    return b.draw('Town • street light',x,d,z,rot)


def city_rail(x1,d1,x2,d2,z,h=.9,mat='iron',style='iron'):
    """Handrail from (x1,d1) to (x2,d2), z is the bottom height."""
    L=hypot(x2-x1,d2-d1)
    if L<.001 or h<=0: return
    b=_Parts()
    count=max(1,round(L/(h*2.31)))
    for i in range(count+1):
        x=i*L/count
        b.block(x,0,h*.084,.148*h,.148*h,.168*h,mat)
        b.vertical(x,0,.123*h,.942*h,h*.052,mat,h*.039,8)
        for t,r in ((.19,.066),(.844,.069),(.935,.061)):
            b.vertical(x,0,t*h,(t+.048)*h,r*h,mat,n=8)
        b.vertical(x,0,.974*h,1.038*h,.055*h,mat,.077*h,n=8)
        b.vertical(x,0,1.038*h,1.098*h,.077*h,mat,.031*h,n=8)
    for t,r in ((.94,.035),(.434,.022)):
        b.tube((0,0,h*t),(L,0,h*t),r*h,mat)
    if style in ('picket','ornate','balcony'):
        n=max(2,round(L/(.186*h)))
        b.tube((0,0,h*.115),(L,0,h*.115),.016*h,mat)
        for j in range(1,n):
            b.block(j*L/n,0,h*.535,.024*h,.024*h,.828*h,mat)
    return b.draw('Town • quay railing',x1,d1,z,atan2(d2-d1,x2-x1))


def city_quay(x1,d1,x2,d2,z,h=1.2,depth=.5,mat='stone',rail=False,*,solid_wall=False):
    """Dressed masonry along the wall centre. z is the top of the coping."""
    L=hypot(x2-x1,d2-d1)
    if L<.001 or h<=0 or depth<=0: return
    b=_Parts()
    cap=min(.17*h,.27*depth,.184)
    pitch=max(.245,min(1.02,1.61*depth))
    n=max(1,round(L/pitch))
    if solid_wall:
        # Both stone finishes carry a staggered bond. At a shallow
        # viewing angle, bake that bond on one face so the narrow joints
        # cannot expose slivers of the dark backing between courses.
        b.block(L/2,0,-(h+cap)/2,L+.012,depth,h-cap+.016,mat)
    else:
        b.block(L/2,0,-.511*h,L,.926*depth,.96*h,'reveal')
        rows=max(1,round((h-cap)/(.479*pitch)))
        height=(h-cap)/rows
        for j in range(rows):
            for i in range(n+j%2):
                a=max(0,(i-.5*(j%2))*L/n)
                c=min(L,(i+1-.5*(j%2))*L/n)
                b.block((a+c)/2,0,-cap-(j+.5)*height,(c-a)*.988,depth,height*.972,mat)
    for i in range(n):
        b.block((i+.5)*L/n,0,-cap*.5,L/n*.989,depth*1.119,cap,'joinery')
    if rail:
        city_rail(x1,d1,x2,d2,z,style=rail if isinstance(rail,str) else 'iron',
                  h=rail if type(rail) in (float,int) else .9)
    return b.draw('Town • embankment',x1,d1,z,atan2(d2-d1,x2-x1),cap*.069)


def city_tree(x,d,z,h=4,spread=1,well=False,*,twigs=True,blocks=None):
    """Street linden. Omit subpixel twigs in distant stands, preserving leaf placement."""
    span = TreeSpan(x, d, z, leaves)
    first = len(leaves.vs)
    rng=Random(round(x*371)+round(d*1531)+round(h*79))
    b=_Parts()
    if well:
        r=h*.139
        b.vertical(0,0,0,h*.032,r,'stone',n=24)
        b.vertical(0,0,h*.03,h*.034,r*.898,'earth',n=24)
    p=xyz(x,d,z)
    fork=Vector((rng.uniform(-.028,.028)*h,0,h*.406))
    b.tube((0,0,0),fork,.025*h,'Bark',.014*h,9 if twigs else 5)
    for i in range(9):
        a=2.4*i+rng.uniform(-.19,.19)
        v=Vector((cos(a),sin(a),0))
        out=(.137 if i<5 else .079 if i<8 else .016)*spread*h
        end=fork+v*out+up*(h*(.146+i*.041))
        b.tube(fork,end,.012*h,'Bark',.004*h,6 if twigs else 3)
        for j in range(5):
            t=a+j*2.4
            vec=Vector((cos(t),sin(t),0))
            joint=fork.lerp(end,rng.uniform(.62,.97))
            twig=end+vec*rng.uniform(.028,.084)*h*spread+up*rng.uniform(.013,.09)*h
            if twigs:
                b.tube(joint,twig,h*.004,'Bark',h*.001,5)
            bud=p+xyz(*twig)
            # Broad, shaded leaves in the crown interior keep the branchwork
            # readable without gaps of bright sky between every small leaf.
            core=p+xyz(*joint.lerp(twig,.71))
            for k in range(8):
                angle=t+2.399*k
                v=Vector((cos(angle)*spread,sin(angle)*spread,.44*sin(angle*2)))
                leaves.leaf(core,bud+v*h*.063,h*.029,angle+1.57,(0,2,4,1)[k%4],h*.028)

            # Grow leaves in pairs on fine shoots. The lower sprays droop
            # and carry fewer of the light-coloured leaves.
            for k in range(5 if h<2 else 9):
                angle=t+2.399*k+rng.uniform(-.56,.56)
                slope=rng.uniform(-1.24,1.32)
                v=Vector((cos(angle),sin(angle),slope)).normalized()
                axis=Vector((v.x*spread,v.y*spread,v.z))
                tangent=Vector((-sin(angle),cos(angle),0))
                length=h*rng.uniform(.048,.089)
                shoot=axis*length
                stem=tangent*(.0021*h)
                leaves.face([bud-stem,bud+stem,bud+shoot],4)
                shade=2 if slope<-.38 else rng.choice([0,1,2,3,4])
                for m in range(4 if h<2 else 5):
                    q=bud+shoot*((m+1)*.2)
                    tip=q+(axis+tangent*((-1)**m)*rng.uniform(.59,1.32)-up*.391)*h*rng.uniform(.022,.036)
                    rib=q.lerp(tip,.57)+up*h*.01
                    side=(tip-q).cross(up).normalized()*h*rng.uniform(.009,.016)
                    leaves.face([q,rib-side,tip,rib+side],shade if m<2 else rng.choice([shade,0,1,2,4]))
    if blocks is not None:
        walls = list(blocks.walls(x,d,h*(.235*spread+.18)))
        if walls:
            # Branches are in the tree's local frame. Leaf sprays have
            # already been rotated and planted by the shared world batch.
            prune(b.vs,0,0.,0.,walls)
            world = [(*xyz(u,v,0)[:2],r) for u,v,r in walls]
            prune(leaves.vs,first,p.x,p.y,world)
    span.finish()
    return b.draw('Town • street tree',x,d,z)


def city_planter(x,d,z,w=1.6,depth=.68,h=.43,mat='stone',rot=0):
    """Deep-edged trough with rose and cream hydrangeas."""
    b=_Parts()
    r=min(depth,w*.81)
    b.block(0,0,.48*h,w*.96,depth*.95,.96*h,mat)
    b.block(0,0,.917*h,w,depth,.166*h,mat)
    b.block(0,0,.132*h,w*.985,depth*.976,.156*h,mat)
    b.block(0,0,.996*h,w-.089*r,depth-.089*r,.037*h,'earth')
    along=xyz(cos(rot),sin(rot),0)
    across=xyz(-sin(rot),cos(rot),0)
    rng=Random(round(x*2451+d*719))
    flowers=Batch(['c84b61','e5828b','f1b7af','f9dec4'])
    for i in range(max(4,round(4*w/r))):
        p=xyz(x,d,z+h)+along*rng.uniform(-.424,.424)*w+across*rng.uniform(-.277,.277)*depth
        for k in range(31):
            a=k*2.399
            v=Vector((cos(a),sin(a),rng.uniform(.11,1.38)))
            leaves.leaf(p,p+v*r*rng.uniform(.13,.41),r*.064,a+1.571,rng.choice([0,1,2,4]),r*.162)
        center=p+up*r*rng.uniform(.364,.598)
        shade=rng.choice([0,0,1,2])
        for j in range(33):
            a=j*2.4
            v=Vector((cos(a),sin(a),rng.uniform(-.74,1))).normalized()
            q=center+v*r*rng.uniform(.069,.159)
            flowers.leaf(q,q+up*r*.063,r*.052,a,shade+rng.randrange(2),.013*r)
    flowers.flush('Town • hydrangeas')
    return b.draw('Town • planter',x,d,z,rot,h*.033)


def city_bough(label,seed,branches,tones,size,density=1.):
    """A near bank tree. Lay out limbs on the camera plane in (x, height, depth)."""
    from hillside import foliage, pitch

    rand=Random(seed)
    bark=_Parts()
    crown=Batch([foliage(label+' • '+h,h) for h in tones])
    def leaf(p,angle,k):
        # Shallow folded blades. Vary the roll about the midrib so that the
        # sunset catches a few undersides even on the shadow side of the tree.
        axis=Vector((cos(angle),rand.uniform(-.91,.63),sin(angle))).normalized()
        cross=Vector((-sin(angle),0,cos(angle)))
        roll=rand.uniform(-1.27,1.88)
        side=cross*cos(roll)+axis.cross(cross)*sin(roll)
        normal=axis.cross(side)
        shade=rand.randrange(len(tones))
        p0=p+axis*(k*.148)
        bark.tube(p,p0,k*.013,'Bark',k*.006,4)
        tip=p0+axis*k-up*(k*rand.uniform(.08,.394))
        prev=[xyz(*p0)]*3
        curl=rand.uniform(-.147,.097)
        for u,w in ((.117,.168),(.32,.28),(.451,.256),(.49,.271),
                    (.74,.153),(.78,.16),(1.,0)):
            mid=p0.lerp(tip,u)+(normal*.139+side*curl+up*.042)*k*sin(pi*u)
            now=[xyz(*(mid+(side*t-normal*(.33*abs(t)))*k*w)) for t in (-1,0,1)]
            for j in (0,1):
                a,b=prev[j:j+2]
                c,d=now[j:j+2]
                crown.face((a,d,c) if u==.117 else (a,b,d) if not w else (a,b,d,c),shade)
            prev=now

    def shoot(p,angle,k):
        reach=Vector((cos(angle),rand.uniform(-1.04,.87),sin(angle)))*k
        joint=p+reach*.48+up*(k*.13)
        end=p+reach-up*(k*.218)
        bark.limb([p,joint,end],.027,.007)
        for j in range(8):
            q=joint.lerp(p if j<3 else end,(3-j)/4 if j<3 else (j-3)/4)
            leaf(q,angle+(-1)**j*rand.uniform(.63,1.37),size*rand.uniform(.68,1.16))

    for radius,path in branches:
        points=[Vector((x,d,3.76+(h-d*sin(pitch))/cos(pitch))) for x,h,d in path]
        # Curve through each fork without pulling the shorter twigs past a bend.
        n=len(points)-1
        axis=[(points[min(j+1,n)]-points[max(j-1,0)]).normalized() for j in range(n+1)]
        stem=[points[0]]
        for j,(a,b) in enumerate(zip(points,points[1:])):
            span=(b-a).length
            for t in (.2,.4,.6,.8,1.):
                smooth=t*t*(3-2*t)
                tangent=axis[j]*(1-t)-axis[j+1]*t
                stem.append(a.lerp(b,smooth)+tangent*(span*t*(1-t)*.79))
        bark.limb(stem,radius,.012)
        for j,(a,b) in enumerate(zip(points,points[1:])):
            if .012+(radius-.012)*(1-j/n)**1.14>.31:
                continue
            count=max(1,round((b-a).length*1.82*density))
            for i in range(count):
                t=(i+rand.uniform(.1,.996))/count*5
                k=5*j+int(t)
                p=stem[k].lerp(stem[k+1],t-int(t))
                shoot(p,rand.uniform(-1.92,1.86),rand.uniform(.48,1.24))
    bark.draw(label+' • limbs',0,0,0)
    crown.flush(label+' • leaves')['breeze']=.43

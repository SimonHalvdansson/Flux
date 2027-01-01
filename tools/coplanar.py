"""Find faces that lie on top of each other in one plane and look the same way.

Such pairs keep the light from each other: they render as black specks in the bake and flicker on the phone.
Run it with
    python tools/preview_scene.py bonn --overlaps
Each line gives the pixels of the finished painting (3456 x 3657) that may turn black. Lift one of the two faces
by 4 mm or cut it away. Pairs of dark materials and everything the camera cannot see are left out.
"""
from collections import defaultdict

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

GAP = .0004      # metres between planes that still shade each other
HEIGHT = 3657.   # pixels of the painting from top to bottom
WORTH = 250      # pixels from which a pair of materials is reported as not ok


def shade(mat):
    """Brightness of a material's own colour, 1 where it cannot be told."""
    if mat is None:
        return 1.
    for node in (mat.node_tree.nodes if mat.node_tree else ()):
        if node.type == 'BSDF_PRINCIPLED' and not node.inputs['Base Color'].is_linked:
            r,g,b = node.inputs['Base Color'].default_value[:3]
            return .2*r+.7*g+.1*b
    return 1.


def report(sc, C, S, limit=40, brief=False):
    faces, dim = [], {}
    for ob in sc.objects:
        if ob.type != 'MESH' or ob.hide_render or ob.name.startswith(('Sky','Afterglow','Valley','Crown')) or 'canop' in ob.name.lower():
            continue
        me = ob.data
        M = np.array(ob.matrix_world)
        v = np.empty(len(me.vertices)*3)
        me.vertices.foreach_get('co',v)
        v = v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        mats = [m.name if m else '-' for m in me.materials] or ['-']
        for m in me.materials:
            if m and m.name not in dim:
                dim[m.name] = shade(m)
        for p in me.polygons:
            q = v[list(p.vertices)]
            n = np.cross(q[1]-q[0],q[2]-q[0])
            if len(q) > 3:
                n = n+np.cross(q[2]-q[0],q[3]-q[0])
            a = np.linalg.norm(n)
            if a < 2e-4:
                continue
            n = n/a
            faces.append((ob.name,mats[min(p.material_index,len(mats)-1)],q,n,float(n@q.mean(0)),a/2))

    # Bucket by direction, offset and place. Large faces meet the small ones in a coarser grid.
    buckets,large = defaultdict(list),set()
    # A vertical sheet (notably the spray in Geneva) can put hundreds of
    # faces at different heights in one horizontal cell. Compute the bounds
    # once per face and reject disjoint pairs before keeping them in seen.
    bounds = [(q.min(0).tolist(), q.max(0).tolist()) for _,_,q,_,_,_ in faces]
    def places(i, cell):
        name,mat,q,n,o,a = faces[i]
        lo,hi = np.floor(np.asarray(bounds[i])/cell).astype(int)
        k = tuple(np.round(n*40).astype(int))
        for z in range(int(np.floor((o-GAP)/.004)),int(np.floor((o+GAP)/.004))+1):
            for x in range(lo[0],hi[0]+1):
                for y in range(lo[1],hi[1]+1):
                    yield cell,k,z,x,y
    for i,(name,mat,q,n,o,a) in enumerate(faces):
        lo,hi = np.floor(np.asarray(bounds[i])/.5)
        if (hi[0]-lo[0]+1)*(hi[1]-lo[1]+1) > 200:
            large.add(i)
            for key in places(i,8.):
                buckets[key].append(i)
        else:
            for key in places(i,.5):
                buckets[key].append(i)
    meet = {key[1:3] for key in buckets if key[0] == 8.}
    for i,f in enumerate(faces):
        if i not in large:
            for key in places(i,8.):
                if key in buckets and key[1:3] in meet:
                    buckets[key].append(i)

    def shared(p, q, n):
        """The outline common to two convex faces of one plane, and its area."""
        u = np.cross(n,(0,0,1.)) if abs(n[2]) < .9 else np.cross(n,(1.,0,0))
        u /= np.linalg.norm(u)
        w = np.cross(n,u)
        a = [(float(r@u),float(r@w)) for r in p]
        b = [(float(r@u),float(r@w)) for r in q]
        def area(s):
            return .5*sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(s,s[1:]+s[:1]))
        if area(a) < 0: a.reverse()
        if area(b) < 0: b.reverse()
        out = a
        for (x0,y0),(x1,y1) in zip(b,b[1:]+b[:1]):
            side = lambda r: (x1-x0)*(r[1]-y0)-(y1-y0)*(r[0]-x0)
            src,out = out,[]
            for r,s in zip(src,src[1:]+src[:1]):
                fr,fs = side(r),side(s)
                if fr >= 0: out.append(r)
                if (fr >= 0) != (fs >= 0):
                    t = fr/(fr-fs)
                    out.append((r[0]+t*(s[0]-r[0]),r[1]+t*(s[1]-r[1])))
            if len(out) < 3:
                return 0.,None
        return area(out),[u*x+w*y+n*float(n@p[0]) for x,y in out]

    dg = bpy.context.evaluated_depsgraph_get()
    cam = sc.camera
    eye = np.array(cam.matrix_world.translation)
    wide = sc.render.resolution_x/sc.render.resolution_y
    def pixels(line):
        """Size of an outline in the painting, 0 outside of it."""
        s = [world_to_camera_view(sc,cam,Vector(p)) for p in line]
        s = [((p.x-.5)*HEIGHT*wide,(p.y-.5)*HEIGHT) for p in s]
        if all(abs(x) > 1728 or abs(y) > HEIGHT/2 for x,y in s):
            return 0.
        return abs(.5*sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(s,s[1:]+s[:1])))
    def visible(line, n, size):
        """The share of an outline that the camera sees. Often it is only a rim around what stands on the face."""
        step = max(5.,size**.5/45.)
        good = total = 0
        for b,c in zip(line[1:],line[2:]):
            a = line[0]
            part = pixels([a,b,c])
            m = max(1,min(60,int(round((2.*part)**.5/step))))
            for u in range(m):
                for v in range(m-u):
                    at = a+(b-a)*((u+1/3)/m)+(c-a)*((v+1/3)/m)
                    ray = at+n*.003-eye
                    total += 1
                    hit,where,*_ = sc.ray_cast(dg,Vector(eye),Vector(ray/np.linalg.norm(ray)))
                    where = np.array(where)
                    good += hit and abs((where-at)@n) < .0014 and np.linalg.norm(where-at) < .03
        return good/max(1,total)

    seen,found = set(),defaultdict(list)
    for key,ids in buckets.items():
        for m,i in enumerate(ids):
            if key[0] == 8. and i not in large:
                break
            (x0,y0,z0),(x1,y1,z1) = bounds[i]
            for j in ids[m+1:]:
                (u0,v0,w0),(u1,v1,w1) = bounds[j]
                if (z0-1e-4 > w1 or w0-1e-4 > z1 or x0-1e-4 > u1 or u0-1e-4 > x1
                        or y0-1e-4 > v1 or v0-1e-4 > y1):
                    continue
                if (i,j) in seen:
                    continue
                seen.add((i,j))
                a,b = faces[i],faces[j]
                if a[3]@b[3] < .9998 or np.abs((b[2]-a[2][0])@a[3]).max() > GAP or (a[2][0]-eye)@a[3] >= 0:
                    continue
                if max(dim.get(a[1],1.),dim.get(b[1],1.)) < .05:
                    continue
                s,line = shared(a[2],b[2],a[3])
                if s < 1e-4:
                    continue
                size = pixels(line)
                if size < 4:
                    continue
                share = visible(line,a[3],size)
                if share:
                    at = np.mean(line,0)
                    pair = tuple(sorted(f[0].split('.')[0]+' / '+f[1] for f in (a,b)))
                    found[pair].append((size*share,C*at[0]-S*at[1],S*at[0]+C*at[1],at[2]))
    total = {k:sum(t[0] for t in v) for k,v in found.items()}
    bad = [k for k in total if total[k] >= WORTH]
    print('SPECKS up to',round(sum(total.values())),'px may turn black in',sum(map(len,found.values())),'places',
          'ok' if not bad else 'NOT ok: %d pairs of %d px or more'%(len(bad),WORTH),flush=True)
    for k in sorted(total,key=lambda k: -total[k])[:limit]:
        if brief and total[k] < WORTH:
            break
        n,x,d,z = max(found[k])
        print('SPECKS %6d px in %4d | %s | %s | largest %d at x %.2f d %.2f z %.2f'%(total[k],len(found[k]),*k,n,x,d,z),flush=True)

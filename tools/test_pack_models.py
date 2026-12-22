"""CPU-only regression tests for the Android model packer."""
import contextlib
import io
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
import zlib

import numpy as np
from PIL import Image

import model_layers as layers
from pack_landscapes import split_canopy
from pack_models import GROUND_BANDS, MAX_HEIGHT, WIDTH, Pack, Patch, soften_noise
from surface_samples import (HEADER, LIGHTS, align_charts, covered_surrounds, exposed,
                             match, preserves_shade, raster, recover, recover_reveals)


class SampleTests(unittest.TestCase):
    def test_alignment_preserves_gutters_triangles_and_animated_uv(self):
        scale = np.array([2048,3568]) / 65535.
        xy = np.array([[2.5,4.5],[30.5,4.5],[30.5,10.5],[2.5,10.5],
                       [34.5,4.5],[58.5,4.5],[47.17,12.5],
                       [78.5,9.5],[117.5,9.5],[92.5,22.5],[17.,15.]])
        vertices = np.zeros((6,len(xy)), '<u2')
        vertices[3:5] = np.rint(xy/scale).T
        vertices[5,7:10] = 269
        faces = np.array([[2,3,0],[4,5,6],[7,8,9],[0,1,2],[10,10,10]])
        before = vertices.copy()
        self.assertEqual(align_charts(vertices,faces,2048,3568),2)
        expected = [[2.094,4.094],[30.906,4.094],[30.906,10.906],[2.094,10.906],
                    [34.25,4.25],[58.75,4.25],[47.17,12.75]]
        np.testing.assert_allclose(vertices[3:5,:7].T*scale,expected,atol=.028)
        np.testing.assert_array_equal(vertices[:,7:],before[:,7:])
        self.assertEqual(align_charts(vertices,faces,2048,3568),0)

    def test_adjacent_triangles_cover_clipped_pixels_once(self):
        # A horizontal edge, reversed winding, a diagonal through pixel
        # centres and one completely flat triangle.
        points = np.array([[-1,-1,.2], [4,-1,.2], [4,4,.2], [-1,4,.2]])
        faces = np.array([[0,1,2], [0,3,2], [0,1,1]])
        pixels = np.concatenate([p for _,p,_ in raster(points, faces, 3, 3)])
        np.testing.assert_array_equal(np.sort(pixels), np.arange(9))

    def test_hidden_and_moving_samples_are_excluded(self):
        points = np.array([[0,0,.1], [6,0,.1], [0,6,.1],
                           [0,0,.2], [4,0,.2], [0,4,.2]])
        # The second triangle is an occluder with the sentinel tile.
        faces = np.array([[0,1,2], [3,4,5]])
        tiles = np.array([0,1])
        args = (points, faces, tiles, np.array([True,False]), 6, 6)
        ids, pixels, behind = exposed(*args, np.array([False,False]))
        expected = [y*6+x for y in range(6) for x in range(6) if 3 <= x+y < 5]
        np.testing.assert_array_equal(pixels, expected)
        self.assertTrue((ids == 0).all())
        self.assertFalse(behind.any())
        # A tree occludes the same pixels as a wall, but gaps in its canopy
        # can expose the surface below when the camera or branches move.
        ids, pixels, behind = exposed(*args, np.array([False,True]))
        np.testing.assert_array_equal(pixels[~behind], expected)
        self.assertEqual(behind.sum(), 6)

    def test_sunlit_roof_tip_does_not_brighten_the_shaded_section(self):
        palette = np.array([40.,150.])[:,None,None].repeat(3,axis=2)
        ids = np.zeros(210,int)
        colors = np.full((210,3),40.)
        colors[:60] = 150
        self.assertFalse(preserves_shade(ids,colors,palette,[0],[1])[0])
        colors[:180] = 150
        self.assertTrue(preserves_shade(ids,colors,palette,[0],[1])[0])

    def test_night_lights_cannot_substitute_for_masonry(self):
        target = np.full((1,5,3), 115.)
        target[:,2] = 19
        palette = np.repeat(target, 2, axis=0).astype(np.float32)
        palette[0,2] += 18
        palette[1,0] -= 6
        nearest, good = match(palette, target)
        self.assertEqual(nearest[0], 1)
        self.assertTrue(good[0])
        self.assertFalse(match(palette[:1], target)[1][0])

    def test_partial_coverage_excludes_thin_rails_and_unobstructed_panes(self):
        # The railing, open window and covered window have equal exposed area.
        points = np.array([[x,y,.1] for w,h in ((1,48),(4,6),(12,16))
                           for x,y in ((0,0),(w,0),(w,h),(0,h))])
        faces = np.array([[0,1,2],[0,2,3]])
        faces = np.concatenate([faces+offset for offset in (0,4,8)])
        visible = covered_surrounds(points,faces,np.repeat(np.arange(3),2),
                                    np.arange(3),np.full(3,24))
        np.testing.assert_array_equal(visible,[False,False,True])

    def test_lit_glass_sample_on_surround_is_replaced_without_changing_pane(self):
        # Three quads. The first is a frame largely hidden by a closer
        # glass panel. The last supplies a warm stone sample in all lights.
        vertices = np.zeros((6,12),'<u2')
        vertices[0] = [8192,57343,57343,8192,16384,49151,49151,16384,0,4096,4096,0]
        vertices[1] = [65535]*4 + [0]*4 + [65535]*4
        vertices[2] = [8192,8192,57343,57343,16384,16384,49151,49151,8192,8192,57343,57343]
        vertices[3:5] = 8192
        vertices[3,8:] = 24576
        vertices[5,4:8] = layers.GLASS
        pair = np.array([[0,1,2],[0,2,3]])
        faces = np.concatenate([pair,pair+4,pair+8])
        with TemporaryDirectory() as folder:
            path = Path(folder)
            live = path/'live'
            live.mkdir()
            camera = struct.pack('<4sHH8f',b'FLX4',2,2,16,16,8,0,-8,0,1,0)
            (path/'villa.mesh').write_bytes(camera)
            for name,pane,stone in zip(LIGHTS,(14,159,153,132,147),(191,126,37,96,59)):
                frame = Image.new('RGB',(16,16),(stone,)*3)
                frame.paste((pane,)*3,(4,4,12,12))
                frame.save(path/(name+'.avif'),format='PNG')
                atlas = Image.new('RGB',(8,8))
                atlas.paste((pane,)*3,(0,0,2,2))
                atlas.paste((round(.89*stone+.11*pane),)*3,(2,0,4,2))
                atlas.save(live/(name+'.avif'),format='PNG')
            before = vertices.copy()
            args = (live,path,False,vertices,faces,faces.size,8,8,[-8,-1,-8,16,1,16])
            self.assertEqual(recover_reveals(*args),1)
            before[3,:4] = 24576
            np.testing.assert_array_equal(vertices,before)
            self.assertEqual(recover_reveals(*args),0)

    def test_existing_model_repairs_only_static_uv_and_repeating_is_safe(self):
        # Two static triangles with the first in deep shade, and a glass
        # triangle at the same UV as the first. Keep its reflection intact.
        header = HEADER.pack(b'FLM3',9,9,9,8,8,6,-6,0,-4,12,1,8,8,*([0]*10),9)
        vertices = np.zeros((6,9),'<u2')
        vertices[0] = [0,0,22000,27000,27000,49152,55000,55000,65535]
        vertices[2] = [65535,0,65535]*3
        vertices[3:5] = 8192
        vertices[3,3:6] = 24576
        vertices[5,6:] = 256
        tail = np.array([0]+[1]*8,'<u4').tobytes() + bytes(range(16))
        deltas = vertices.copy()
        deltas[:,1:] -= vertices[:,:-1]
        with TemporaryDirectory() as folder:
            path = Path(folder)
            live = path/'live'
            live.mkdir()
            mesh = live/'mesh.bin'
            mesh.write_bytes(header+zlib.compress(deltas.tobytes()+tail))
            camera = struct.pack('<4sHH8f',b'FLX4',2,2,16,16,8,0,-8,0,1,0)
            (path/'villa.mesh').write_bytes(camera)
            for name,value in zip(LIGHTS,(120,94,12,70,61)):
                # Lossless fixtures avoid a dependency on the AVIF encoder.
                frame = Image.new('RGB',(16,16),(value,)*3)
                frame.save(path/(name+'.avif'),format='PNG')
                atlas = Image.new('RGB',(8,8))
                atlas.paste((round(.86*value),)*3,(2,0,4,2))
                atlas.save(live/(name+'.avif'),format='PNG')
            fixed,count = recover(live,path,False,legacy=True)
            self.assertEqual(count,1)
            self.assertEqual(fixed[:HEADER.size],header)
            raw = zlib.decompress(fixed[HEADER.size:])
            self.assertEqual(raw[vertices.nbytes:],tail)
            restored = np.frombuffer(raw,'<u2',vertices.size).reshape(6,9).cumsum(axis=1,dtype='<u2')
            vertices[3,:3] = 24576
            np.testing.assert_array_equal(restored,vertices)
            mesh.write_bytes(fixed)
            self.assertEqual(recover(live,path,False,legacy=True),(fixed,0))

    def test_only_unlit_foliage_over_a_bright_reference_is_cleared(self):
        # Two adjoining cards cover the bottom half of the 16 px frame.
        # Each texel maps to the same pixel in the original camera.
        header = HEADER.pack(b'FLM3',0,12,8,16,16,8,-8,0,-8,16,1,16,8,*([0]*10),0)
        vertices = np.zeros((6,8),'<u2')
        vertices[0] = vertices[3] = [0,32768,32768,0,32768,65535,65535,32768]
        vertices[2] = [32768,32768,0,0]*2
        vertices[4] = [32768,32768,65535,65535]*2
        vertices[5,:4],vertices[5,4:] = layers.FOLIAGE, layers.STEAM
        vertices[:,1:] -= vertices[:,:-1]
        indices = np.array([0,1,2,2,3,0,4,5,6,6,7,4],'<u4')
        indices[1:] -= indices[:-1]
        geometry = vertices.tobytes()+indices.tobytes()
        alpha = np.full((8,16),255,np.uint8)
        alpha[4,3] = 28
        with TemporaryDirectory() as folder:
            path = Path(folder)
            live = path/'live'
            live.mkdir()
            mesh = live/'mesh.bin'
            mesh.write_bytes(header+zlib.compress(geometry+alpha.tobytes()))
            camera = struct.pack('<4sHH8f',b'FLX4',2,2,16,16,8,0,-8,0,1,0)
            (path/'villa.mesh').write_bytes(camera)
            Image.new('RGB',(16,16),'white').save(path/'day.avif',format='PNG')
            plants = Image.new('RGBA',(16,12),(0,0,0,0))
            plants.paste((0,0,0,255),(0,0,2,12))
            mask,rgb = split_canopy(plants,90)
            (path/'canopy.alpha').write_bytes(mask)
            (path/'wind_day.webp').write_bytes(rgb)
            for name in ('day','evening'):
                atlas = Image.new('RGB',(16,16))
                if name=='evening':
                    atlas.paste((125,90,8),(6,8,8,16))
                atlas.save(live/(name+'.avif'),format='PNG')
            repaired,count = recover(live,path,False,foliage=True)
            self.assertEqual(count,31)
            alpha[:,2:6] = 0
            alpha[4,3] = 28
            self.assertEqual(repaired[:HEADER.size],header)
            self.assertEqual(zlib.decompress(repaired[HEADER.size:]),geometry+alpha.tobytes())
            mesh.write_bytes(repaired)
            self.assertEqual(recover(live,path,False,foliage=True),(repaired,0))


class AtlasTests(unittest.TestCase):
    def test_near_ridges_keep_the_slope_and_trees_in_separate_layers(self):
        face = SimpleNamespace(vertices=(0, 1, 2, 3))
        ridge = SimpleNamespace(name='Wooded ridge • Kaskisaari',
                                data=SimpleNamespace(materials=[], polygons=[face]), get={}.get)
        self.assertEqual(layers.layer('espoo', ridge), 'land')
        ridge.name += '.001'
        face.vertices = (0, 1, 2)
        self.assertEqual(layers.layer('espoo', ridge), 'leaves')
        ridge.name = 'Wooded ridge • Munkkiniemi.001'
        self.assertEqual(layers.layer('espoo', ridge), 'sky')

    def test_row_cuts_keep_each_tree_together_and_ignore_unmarked_plants(self):
        depth = np.array([-3.5, -4., -2., 1., -1.2, -.4, .4, 2.])
        # A quarter turn and a translation after the trees were planted.
        forward = [-1.,0.,0.,2.]
        layers.group_crowns(depth, [1.,4.,2.25,8.,1.,5.,8.,1.7,-8.,1.], forward)
        self.assertEqual(depth[0], -3.5)
        self.assertEqual(depth[4], -1.2)
        np.testing.assert_array_equal(np.searchsorted([0.], depth), [0,0,0,0,0,1,1,1])
        before = depth.copy()
        layers.group_crowns(depth, (), forward)
        np.testing.assert_array_equal(depth, before)
        for invalid in ([2,9,0,0,0], [2,2,0,0,0], [-1,1,0,0,0], [1,4,0,0,0,3,7,0,0,0], [5]):
            with self.assertRaises(ValueError):
                layers.group_crowns(depth.copy(), invalid, forward)

    def test_pitched_heraldic_tiles_share_one_continuous_surface(self):
        roof = SimpleNamespace(name='Grbovi • višebojni crijep',data=SimpleNamespace(materials=[]),
                               get={}.get)
        name = layers.layer('zagreb',roof)
        self.assertEqual(name,'paving')
        # Preserve the pitch of the glazed face as the individual
        # overlapping tiles collapse to a single support plane.
        model = Pack.__new__(Pack)
        model.view = dict(site='zagreb',resolution=44,focal=165.,pivot=230.)
        model.center = np.array([1276.,1276.])
        model.eye = np.array([0.,-221.,67.])
        model.focal,model.res = 165.,44
        model.c,model.s = np.cos(.275),np.sin(.275)
        model.alpha,model.solid = [],[]
        faces = []
        for i in range(-60,60):
            for j in range(44):
                points = np.array([(x,-t,8-1.18*t+lip,0.)
                                   for x in (.1*i,.1*i+.098)
                                   for t,lip in ((.073*j,0.),(.073*(j+1.054),.026))])
                faces.extend(points[[0,1,3,0,3,2]])
        patch = Patch(model.view,name,(0,0,2552,2552))
        patch.width,patch.height = 1024,1024
        with TemporaryDirectory() as folder:
            model.source = Path(folder)
            np.save(model.source/(name+'.npy'),faces)
            model.attach(patch)
        self.assertFalse(model.solid)
        mesh, = model.alpha
        self.assertEqual(len(mesh),6)
        self.assertTrue((mesh[:,3]==layers.PAVING).all())
        np.testing.assert_allclose(mesh[:,2]-1.18*mesh[:,1],8.026,atol=.004)
        np.testing.assert_allclose(mesh[:,4:6],model.point(mesh[:,:3])*1024/2552)

    def test_daylight_filter_preserves_edges_and_thin_joinery(self):
        source = np.full((8,WIDTH,3),146,np.uint8)
        source[:,10:11] = (45,62,54)
        source[:,15:] = (232,227,220)
        source[4,5] = 155
        self.assertIs(soften_noise(source,'day'),source)
        filtered = soften_noise(source,'day',city=True)
        self.assertLess(filtered[4,5,0],source[4,5,0])
        np.testing.assert_array_equal(filtered[:,8:],source[:,8:])

    def test_paving_tiles_share_the_same_ground_at_every_cut(self):
        for site,(_,upper,lower) in GROUND_BANDS.items():
            with self.subTest(site=site):
                for cuts,densities,sharp in (upper,lower):
                    self.assertEqual(len(densities),len(cuts)+1)
                    self.assertTrue(all(d>0 for d in densities))
                    if sharp is not None:
                        self.assertIn(sharp,range(len(densities)))
                self.check_tiles(site,len(upper[1])+len(lower[1]))

    def check_tiles(self,site,count):
        model = Pack.__new__(Pack)
        model.view = dict(site=site,resolution=44,focal=154.,pivot=365.)
        model.center = np.array([1276.,1276.])
        model.eye = np.array([0.,-351.,100.])
        model.focal, model.res = 154.,44
        model.c, model.s = np.cos(.281),np.sin(.281)
        px = np.array([[0,0],[2552,0],[2552,2552],[0,2552]])
        pos = model.plane(px,np.array([400.,400.,303.,303.]))
        mesh = np.column_stack((pos,[268]*4))[[0,1,2,0,2,3]]
        patches = model.ground_regions((0,0,2552,2552))
        self.assertEqual(len(patches),count)
        self.assertEqual(sum(p.sharpen for p in patches),
                         sum(b[2] is not None for b in GROUND_BANDS[site][1:]))
        area = 0.
        for patch in patches:
            points = model.trim(mesh,patch.clip)
            self.assertTrue((points[:,3]==268).all())
            pixels = model.point(points[:,:3])
            x,y,r,b = patch.clip
            np.testing.assert_allclose(pixels.min(axis=0),[x,y],atol=1.e-6)
            np.testing.assert_allclose(pixels.max(axis=0),[r,b],atol=1.e-6)
            a,b,c = pixels.reshape(-1,3,2).transpose(1,0,2)
            area += abs(np.linalg.det(np.stack([b-a,c-a],axis=1))).sum()/2
        self.assertAlmostEqual(area,2552**2,places=5)

    def check_layout(self, site, offset, boxes, ocean=False):
        # Use the same dimensions, density and expansion as production.
        model = Pack.__new__(Pack)
        model.view = dict(site=site, resolution=44, focal=90., pivot=110.,extent=58,rise=58)
        model.offset = offset
        model.patches = [Patch(model.view, layer, (0,0,w,h), mask=layer=='leaves', distance=d)
                         for layer,w,h,d in boxes]
        with contextlib.redirect_stdout(io.StringIO()):
            model.arrange()
        self.assertLessEqual(model.height, MAX_HEIGHT)
        self.assertEqual(model.height%16, 0)
        occupied = np.zeros((model.height,WIDTH), bool)
        occupied[:offset] = True
        if ocean:
            occupied[-752:,-608:] = True
        for p in model.patches:
            x,y = p.left-4,p.top-4
            w,h = p.width+8,p.height+8
            self.assertGreaterEqual(x,0)
            self.assertGreaterEqual(y,offset)
            self.assertGreaterEqual(min(w,h),16)
            region = occupied[y:y+h,x:x+w]
            self.assertEqual(region.shape, (h,w))
            self.assertFalse(region.any(), p.layer)
            region[:] = True
        return model

    def test_rows_of_canopies_with_gutters(self):
        boxes = [('land',2200,920,110), ('sky',2350,1270,225)]
        boxes += [('leaves',121+i*59,53+(i*137)%595,24+6*i) for i in range(26)]
        self.check_layout('sintra', 1734, boxes)

    def test_palm_detail_preserves_opacity_and_budget(self):
        view = dict(site='valencia', resolution=44, focal=154., pivot=185.,extent=58,rise=58)
        patch = Patch(view,'leaves_2',(1060,1460,1192,1548),distance=126.)
        distant = Patch(view,'leaves_8',patch.box,distance=224.)
        edge = Patch(view,'leaves_2',(0,0,132,88),distance=126.)
        self.assertGreater(patch.density,distant.density)
        self.assertGreater(distant.density,edge.density)
        # A tree and a normal patch share the same mask through resampling.
        patch.box = (0,0,132,88)
        patch.left = patch.top = 4
        patch.size(.56)
        patch.mask = Image.new('L',(132,88),255)
        source = np.random.default_rng(42).integers(0,256,(88,132,4),dtype=np.uint8)
        atlas = np.zeros((patch.height+8,patch.width+8,3),np.uint8)
        alpha = np.zeros(atlas.shape[:2],np.uint8)
        image = Image.fromarray(source)
        patch.paste(atlas,alpha,image)
        expected = image.resize((patch.width,patch.height),Image.Resampling.LANCZOS)
        np.testing.assert_array_equal(alpha[4:-4,4:-4],np.asarray(expected)[:,:,3])
        self.assertFalse(alpha[:4].any())

    def test_reflection_strip_stays_clear(self):
        boxes = [('sky',2552,1490,440), ('water',2552,1600,88),
                 ('land',1372,197,173), ('leaves',340,232,140)]
        self.check_layout('offshore', 806, boxes, ocean=True)

    def test_limmat_reflection_follows_open_water_and_stays_at_the_quays(self):
        model = Pack.__new__(Pack)
        model.view = dict(site='zurich',pivot=265.52)
        model.eye = np.array([.82,-261.96,47.12])
        model.c, model.s = .9857,.1685
        # Vertices spanning the gunwale, steps, opposite wall and central pier.
        mesh = np.array([[-8.2,-44.2,0.,0.],[-5.7,-40.2,0.,0.],[-9.5,-42.9,0.,0.],
                         [-11.4,-44.5,0.,0.],[20.,-40.8,0.,0.],[4.3,-32.3,0.,0.],
                         [1.,-48.,0.,0.],[1.,-61.,0.,0.]])
        model.water(mesh)
        np.testing.assert_array_equal(mesh[:6,3],512)
        self.assertGreater(mesh[6,3],512)
        self.assertGreater(mesh[7,3],mesh[6,3])

    def test_maschteich_reflection_reaches_the_bank_and_birds_without_sliding(self):
        model = Pack.__new__(Pack)
        model.view = dict(site='hanover',pivot=253.687)
        model.eye = np.array([0.,-251.7,36.076])
        model.c, model.s = .9922,.1249
        mesh = np.array([[-3.621,-32.07,0.,0.],[-1.813,-36.288,0.,0.],[5.123,-78.24,0.,0.],
                         [11.2,-26.48,0.,0.],[0.,-6.,0.,0.],[0.,-16.,0.,0.],
                         [-7.3,-16.,0.,0.],[7.3,-16.,0.,0.]])
        model.water(mesh)
        np.testing.assert_array_equal(mesh[:5,3],512)
        self.assertGreater(mesh[5,3],mesh[6,3])
        self.assertGreater(mesh[6,3],512)
        self.assertEqual(mesh[6,3],mesh[7,3])

    def test_expanded_shelves_do_not_overlap_at_different_scales(self):
        rng = np.random.default_rng(3584)
        for i in range(24):
            ocean = i%4 == 0
            site = 'oil' if ocean else 'krakow'
            boxes = [('sky',2552,1290,260), ('land',2420,851,110)]
            if ocean:
                boxes.append(('water',2512,1630,80))
            for _ in range(7+i):
                w,h,d = rng.integers([60,60,45],[1041,630,178])
                boxes.append(('leaves',int(w),int(h),int(d)))
            with self.subTest(case=i):
                model = self.check_layout(site,709+41*i,boxes,ocean)
                self.assertEqual(model.alpha_top, min(p.top-4 for p in model.patches if p.mask))


if __name__ == '__main__':
    unittest.main()

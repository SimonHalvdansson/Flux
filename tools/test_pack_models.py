"""CPU-only regression tests for the Android model packer."""
import contextlib
import io
import json
import math
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
import zlib

import numpy as np
from PIL import Image

import model_layers as layers
import sightlines
from compact_models import compact
from model_streams import BLOCK, decoded, encode
from match_painting import Match
from pack_landscapes import PHASES, canopy_matte, canopy_quality, split_canopy
from pack_models import (GROUND_BANDS, MAX_HEIGHT, WIDTH, Pack, Patch, carry_down, clean_canopy, nearest_leaves,
                         draw_order, passes_fit, shaded_ground_under, skyline_rows, soften_noise, uncover)
from surface_samples import (HEADER, LIGHTS, align_charts, covered_surrounds, exposed,
                             match, preserves_shade, raster, recover, recover_reveals)


class CompressionTests(unittest.TestCase):
    def test_signed_byte_stream_preserves_boundaries_coverage_and_full_width_jumps(self):
        n = BLOCK + 2
        taps = np.array([-32768, -129, -128, -127, -1, 0, 1, 127, 128, 129, 32767], '<i2')
        values = np.resize(taps, (6,n))
        indices = np.resize(np.array([1,1,-1,-128,128,440002,-440002,0],'<i4'), n+2)
        coverage = bytes(range(256))
        header = HEADER.pack(b'FLM3', 3, len(indices), n, 16, 16, 0, *([0.] * 17), 3)
        raw = values.tobytes()+indices.tobytes()+coverage
        for mode in (True, False):
            data = encode(header, raw, zlib.compress, compact=mode)
            self.assertEqual(data[:4], b'FLM4' if mode else b'FLM3')
            self.assertEqual(data[4:HEADER.size],header[4:])
            self.assertEqual(decoded(data),raw)

    def test_malformed_byte_streams_and_empty_escape_tables(self):
        header = HEADER.pack(b'FLM4', 3, 3, 3, 8, 8, 8, *([0.] * 17), 3)
        base = (b'\x00\x00'+bytes([127,129,0]))*7
        self.assertEqual(len(decoded(header + zlib.compress(base))),48)
        for corrupted in (base[:-1],base+b'x',b'\x04\x00'+base[2:], b'\0\0\x80'+base[3:],
                          base[:-5]+b'\x01\x00\x80\0\0'):
            with self.assertRaises(ValueError):
                decoded(header + zlib.compress(corrupted))

    def test_compaction_can_read_and_reencode_both_layouts(self):
        header = HEADER.pack(b'FLM3', 3, 3, 3, 8, 8, 8, *([0.] * 17), 3)
        raw = bytes(48)
        plain = header+zlib.compress(raw,0)
        def compressor(data, **kw):
            return zlib.compress(data,9)
        result = compact(plain,compressor,narrow=True)
        self.assertEqual(result[:4],b'FLM4')
        self.assertEqual(raw,decoded(result))
        self.assertEqual(raw,decoded(compact(result,compressor)))

    def test_compact_model_preserves_header_and_all_decoded_streams(self):
        header = HEADER.pack(b'FLM3', 3, 3, 3, 8, 8, 6, *([0.] * 17), 3)
        raw = bytes(3*12 + 3*4 + 8*2)
        model = header + zlib.compress(raw, 0)
        encoded = compact(model, lambda data, **kw: zlib.compress(data, 9))
        self.assertLess(len(encoded), len(model))
        self.assertEqual(header, encoded[:HEADER.size])
        self.assertEqual(raw, zlib.decompress(encoded[HEADER.size:]))
        self.assertEqual(encoded, compact(encoded, lambda data, **kw: zlib.compress(data, 0)))
        with self.assertRaises(ValueError):
            compact(model, lambda data, **kw: zlib.compress(data[:-1]))
        with self.assertRaises(ValueError):
            compact(header + zlib.compress(raw[:-1]), None)


class DrawOrderTests(unittest.TestCase):
    def test_ground_under_flowers_and_trees(self):
        triangles = np.zeros((5, 3, 6), np.float32)
        triangles[:,:,0] = np.arange(5)[:,None]
        triangles[:,:,1] = np.array([12, 2, 13, 6, 12])[:,None]
        triangles[:,:,3] = np.array([layers.FOLIAGE, layers.PAVING, layers.GLASS,
                                     layers.PAVING, layers.FOLIAGE])[:,None]
        vertices = triangles.reshape(-1,6)
        np.testing.assert_array_equal(draw_order(vertices, False, ground_paving=True),
                                      triangles[[3,1,2,0,4]].reshape(-1,6))
        # Pitched roof inlay still follows ordinary back-to-front order.
        np.testing.assert_array_equal(draw_order(vertices, False),
                                      triangles[[2,0,4,3,1]].reshape(-1,6))
        np.testing.assert_array_equal(draw_order(vertices, True, ground_paving=True),
                                      draw_order(vertices, True))


class CanopyTests(unittest.TestCase):
    def test_shared_matte_preserves_thin_shapes_across_every_light(self):
        source = bytes(range(256))
        alpha = Image.frombytes('L',(16,16),source)
        reduced = canopy_matte(alpha)
        self.assertEqual(reduced.tobytes(),canopy_matte(reduced).tobytes())
        for a,b in zip(source,reduced.tobytes()):
            self.assertLessEqual(abs(a-b),4)
            self.assertEqual(a == 0,b == 0)
            self.assertEqual(a == 255,b == 255)
        for wide in (False,True):
            frames = []
            for i,phase in enumerate(PHASES):
                frame = Image.new('RGBA',alpha.size,(45*i,20,50))
                frame.putalpha(reduced)
                frames.append(split_canopy(frame,canopy_quality(wide,phase)))
            shared = frames[0][0]
            for header,rgb in frames:
                self.assertEqual(shared,header)
                size = struct.pack('<I',len(rgb)+len(shared)-8)
                with Image.open(io.BytesIO(b'RIFF'+size+b'WEBP'+shared+rgb[12:])) as restored:
                    self.assertEqual(restored.getchannel('A').tobytes(),reduced.tobytes())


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
    def test_wurzburg_filters_vine_colour_only(self):
        view = dict(site='wurzburg', resolution=44, focal=164., pivot=190.)
        for layer in ('leaves_0', 'leaves_6', 'water', 'land', 'flowers'):
            self.assertEqual(Patch(view,layer,(0,0,32,32)).park_tree, layer.startswith('leaves_'))

    def test_sky_effects_do_not_extend_the_painted_skyline(self):
        for name in ('Sky', 'Afterglow', 'Valley • Wolkenbank 3', 'Sky • northern lights',
                     'Valley • Vuurwerk • Drie October', 'Valley • steam', 'Valley • pennacchio'):
            self.assertFalse(layers.forms_skyline(name), name)
        for name in ('Valley • horizon', 'Valley • Kagerplassen', 'Low woods'):
            self.assertTrue(layers.forms_skyline(name), name)

    def test_barcelona_moves_the_sea_and_glints_but_keeps_the_sails_independent(self):
        for name, mat, kind in (('Mediterranean', 'Mediterranean', 'water'),
                                ('Sea glints.001', 'Sea foam', 'water'),
                                ('Barceloneta beach', 'Beach', 'land'),
                                ('Port • white sails', 'White hull', 'architecture')):
            mesh = SimpleNamespace(name=name, get={}.get, data=SimpleNamespace(
                materials=[SimpleNamespace(name=mat)]))
            self.assertEqual(layers.layer('barcelona', mesh), kind, name)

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

    def test_smoke_stands_with_its_stack_unless_both_are_painted(self):
        smoke = SimpleNamespace(name='Heizkraftwerk • steam.001', get={}.get, data=SimpleNamespace(
            materials=[SimpleNamespace(name='Range • Heizkraftwerk • steam')]))
        self.assertEqual(layers.layer('berlin', smoke), 'steam')
        smoke.name = 'Valley • Neurath • steam'
        self.assertEqual(layers.layer('cologne', smoke), 'sky')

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

    def test_hidden_texels_borrow_from_their_own_chart(self):
        cover = np.full((20,40),255,np.uint8)
        black = np.zeros(cover.shape,bool)
        model = np.zeros((*cover.shape,3),np.uint8)
        origins, span = np.array([[2,2],[18,2],[30,2]]), np.array([[12,10],[8,10],[6,6]])
        for i,((x,y),(w,h)) in enumerate(zip(origins,span)):
            model[y:y+h,x:x+w] = 60*(i+1)
        # A pane hides most of the first chart, a cornice a row of the
        # second, and the third stands inside a wall.
        cover[3:11,4:12] = 9
        black[6,18:26] = True
        black[2:8,30:36] = True
        model[3:11,4:12] = model[6,18:26] = 1
        hidden, source = uncover(cover,black,origins,span)
        self.assertFalse(np.isin(source,hidden).any())
        filled = model.copy()
        filled.reshape(-1,3)[hidden] = filled.reshape(-1,3)[source]
        self.assertTrue((filled[:14,:16] == 60).all())
        self.assertTrue((filled[:14,16:28] == 120).all())
        np.testing.assert_array_equal(filled[:,28:],model[:,28:])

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

    def test_palm_fronds_keep_their_opacity(self):
        view = dict(site='valencia', resolution=44, focal=154., pivot=185.,extent=58,rise=58)
        patch = Patch(view,'leaves_2',(1060,1460,1192,1548),distance=126.)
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

    def test_limmat_reflection_stays_at_the_quays_and_under_the_boats(self):
        model = Pack.__new__(Pack)
        model.view = dict(site='zurich',pivot=265.52)
        model.eye = np.array([.82,-261.96,47.12])
        model.c, model.s = .9857,.1685
        # Vertices spanning the gunwale, steps, opposite wall and central pier, then two boats on the open water.
        mesh = np.array([[-8.2,-44.2,0.,0.],[-5.7,-40.2,0.,0.],[-9.5,-42.9,0.,0.],
                         [-11.4,-44.5,0.,0.],[20.,-40.8,0.,0.],[4.3,-32.3,0.,0.],
                         [1.,-48.,0.,0.],[1.,-61.,0.,0.]])
        model.water(mesh)
        np.testing.assert_array_equal(mesh[:,3],512)

    def test_coal_reflection_starts_at_the_fenders(self):
        model = Pack.__new__(Pack)
        model.view = dict(site='coal',pivot=200.)
        model.eye = np.array([0.,-190.,40.])
        model.c, model.s = .98,.199
        mesh = np.array([[0.,-4.,0.,0.],[0.,-20.,0.,0.],[9.,-60.,0.,0.]])
        model.water(mesh)
        self.assertEqual(mesh[0,3],512)
        self.assertAlmostEqual((mesh[1,3]-512)/255,(20-5.073)/(190-5.073),delta=.003)
        self.assertGreater(mesh[2,3],mesh[1,3])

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

    def test_tower_in_the_pond_keeps_its_image_and_leaves_the_jetty_alone(self):
        model = Pack.__new__(Pack)
        model.view = dict(site='enschede',pivot=190.)
        model.eye = np.array([0.,-185.13,47.24])
        model.c, model.s = .97437,.22495
        # The foot, the end of the jetty, water far to the right, then the image from the cornice to the tip.
        mesh = np.array([[0.,-1.5,-.34,0.],[-2.4,-20.75,-.34,0.],[8.,-20.,-.34,0.],
                         [0.,-14.,-.34,0.],[0.,-24.,-.34,0.],[0.,-34.,-.34,0.]])
        model.water(mesh)
        np.testing.assert_array_equal(mesh[:3,3],512)
        self.assertTrue((np.diff(mesh[3:,3]) > 0).all())
        # A plumb line stays one: as far to the side as the eye moves, times the share of the way.
        depth = (mesh[5,1]-model.eye[1])*model.c-(mesh[5,2]-model.eye[2])*model.s
        self.assertAlmostEqual((mesh[5,3]-512)/255, 1-depth/((-2.45-model.eye[1])*model.c+47.58*model.s), delta=.003)

    def test_water_keeps_the_shade_under_a_deck_but_not_the_inside_of_a_rock(self):
        view = dict(site='enschede', resolution=44, focal=190., pivot=190., extent=58, rise=58)
        patch = Patch(view,'water',(0,0,120,80))
        patch.width, patch.height = 120, 80
        color = np.full((80,120,3), 120, np.uint8)
        # Two dark strips. The painting shows the left one, with light between the boards, and a rock over the right one.
        color[30:44,:] = 6
        color[30:44,0:60:6] = 34
        painted = color.copy()
        painted[30:44,60:] = 180
        patch.painted = Image.fromarray(painted)
        patch.shoreline(color, np.full((80,120), 255, np.uint8))
        self.assertLess(color[33:41,10:50].mean(), 20)
        self.assertGreater(color[33:41,75:].min(), 100)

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


class SkyCardTest(unittest.TestCase):
    def card(self):
        # Sky, a hill from row 20 to 29, bare sky under it and nothing below row 50.
        color = np.zeros((60,80,3), np.uint8)
        color[:20], color[20:30], color[30:50] = (90,120,200), (40,70,50), (240,210,220)
        valid = np.arange(60)[:,None]+np.zeros(80, int) < 50
        return color, valid

    def test_overscan_repeats_the_lowest_colour_without_marks(self):
        color, valid = self.card()
        filled = carry_down(color, valid)
        np.testing.assert_array_equal(filled[:50], color[:50])
        self.assertTrue((filled[50:] == (240,210,220)).all())

    def test_hidden_bare_sky_takes_the_colour_of_the_hill_above_it(self):
        color, valid = self.card()
        hidden = np.zeros(valid.shape, bool)
        hidden[30:50,:40] = True
        filled = carry_down(color, valid, hidden)
        self.assertTrue((filled[25:,:25] == (40,70,50)).all())
        # The sky above the hill and the bare sky that the picture shows stay as they are.
        np.testing.assert_array_equal(filled[:20], color[:20])
        np.testing.assert_array_equal(filled[20:50,41:], color[20:50,41:])


class SightTests(unittest.TestCase):
    """What the orbiting camera sees, and the space it gets in the atlas."""

    VIEW = dict(focal=190., pivot=190., cosine=math.cos(.18), sine=math.sin(.18),
                eye=[0., -190.*math.cos(.18), 190.*math.sin(.18)])

    @staticmethod
    def wall(x0, x1, d, z0, z1):
        a,b,c,e = ([x,d,z] for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1)))
        return np.array([[a,b,c],[a,c,e]], np.float32)

    def test_wall_hides_a_house_but_a_lattice_does_not(self):
        behind = np.array([[0.,12.,1.],[7.,12.,1.]])
        wall = sightlines.Sightlines(self.VIEW, self.wall(-4,4,4,-1,8))
        np.testing.assert_array_equal(wall.seen(behind), [False,True])
        bars = np.concatenate([self.wall(x,x+.12,4,-1,8) for x in np.arange(-4,4,.24)])
        np.testing.assert_array_equal(sightlines.Sightlines(self.VIEW, bars).seen(behind), [True,True])

    def test_window_reaches_both_tips_of_a_sliver(self):
        empty = sightlines.Sightlines(self.VIEW, self.wall(40,41,0,0,1))
        # A strip of ground, 12 m long and seen almost edge on.
        sliver = np.array([[[-6.,0.,0.],[6.,0.,0.],[-6.,0.,.05]]], np.float32)
        uv = np.array([[[0.,0.],[480.,0.],[0.,4.]]], np.float32)
        low, high = sightlines.seen_boxes(empty, sliver, uv, np.zeros(1,int), 1)
        self.assertLess(low[0,0], 4)
        self.assertGreater(high[0,0], 476)

    def test_only_the_two_frames_of_a_screen_count(self):
        empty = sightlines.Sightlines(self.VIEW, self.wall(40,41,0,0,1))
        def at(x, y):
            # A point on the plane through the pivot, x to the right and y up in projected metres.
            return [x, -y*math.sin(.18), y*math.cos(.18)]
        points = np.array([at(0,0), at(20,0), at(0,22), at(20,22), at(30,0)])
        np.testing.assert_array_equal(empty.seen(points), [True,True,True,False,False])

    def test_windows_leave_every_whole_chart_inside_the_atlas(self):
        rng = np.random.default_rng(4)
        span = rng.integers(8,160,(400,2))
        origin = np.zeros_like(span)+[4,4]
        end = origin+span
        low = origin+(span*rng.uniform(0,.45,span.shape)).astype(int)
        high = end-(span*rng.uniform(0,.45,span.shape)).astype(int)
        a,b,at,rows = sightlines.windows(low, high, origin, end, 512, 2048)
        self.assertTrue((a <= low).all() and (b >= high).all() and (a >= origin).all() and (b <= end).all())
        self.assertTrue((at-(a-origin) >= 0).all())
        self.assertTrue((at+(end-a) <= [512,max(2048,rows)]).all())
        used = np.zeros((rows,512),int)
        for (x,y),(w,h) in zip(at,b-a):
            used[y-2:y+h+2,x-2:x+w+2] += 1
        self.assertEqual(used.max(),1)
        self.assertLess(rows*512, 1.35*(span+4).prod(axis=1).sum())

    def test_tiles_cover_the_capture_once_with_enough_texels(self):
        want = np.zeros((40,40))
        want[4:12,6:30] = 30
        want[20:33,3:9] = 45
        found = sightlines.tiles(want, 22, 880, 44)
        area = np.zeros((880,880),int)
        dense = np.zeros((880,880))
        for (x,y,u,v),density in found:
            area[y:v,x:u] += 1
            dense[y:v,x:u] = density
        self.assertTrue((area == 1).all())
        self.assertTrue((dense >= np.kron(want,np.ones((22,22)))).all())
        self.assertLess(sum((u-x)*(v-y)*(d/44)**2 for (x,y,u,v),d in found), .5*880**2)

    def test_places_every_rectangle_apart_or_reports_no_room(self):
        rng = np.random.default_rng(6)
        sizes = rng.integers(4,60,(150,2))*2
        rows = int(1.12*sizes.prod(axis=1).sum()/512)
        order = np.argsort(-sizes[:,1])
        at = sightlines.fit(sizes, 512, rows, order, 0)
        used = np.zeros((rows,512),int)
        for (x,y),(w,h) in zip(at,sizes):
            self.assertTrue(x+w <= 512 and y+h <= rows)
            used[y:y+h,x:x+w] += 1
        self.assertEqual(used.max(),1)
        self.assertIsNone(sightlines.fit(sizes, 512, rows//2, order, 1))

    def test_pieces_follow_a_diagonal_avenue(self):
        used = np.zeros((40,60),bool)
        for i in range(36):
            used[i:i+4,i:i+6] = True
        found = sightlines.pieces(used, (20,20), 12)
        cover = np.zeros_like(used,int)
        for a,b,c,d in found:
            cover[b:d,a:c] += 1
        self.assertTrue((cover[used] == 1).all())
        self.assertEqual(cover.max(),1)
        self.assertGreater(len(found),3)
        self.assertLess(cover.sum(),.45*used.size)

    def test_cut_crowns_share_their_corners_and_drop_hidden_trees(self):
        view = dict(resolution=44,extent=58,rise=58,pivot=190.,focal=190.,site='vigo',layers=['leaves_0'])
        mask = np.zeros((300,900),np.uint8)
        mask[40:260,:260] = mask[40:260,640:] = 255
        patch = Patch(view,'leaves_0',(100,200,1000,500),Image.fromarray(mask),180.)
        rng = np.random.default_rng(5)
        pos = rng.uniform((100,240),(1000,460),(4000,2))
        pos = pos[(pos[:,0] < 355) | (pos[:,0] > 745)]
        patch.bend(pos, 180.+.02*pos[:,0]+rng.uniform(-3,3,len(pos)))
        whole = patch.pieces(pos)
        left = patch.pieces(pos[pos[:,0] < 400])
        cells = [set(map(tuple,p.crown[2].reshape(-1,3))) for p in whole]
        self.assertEqual(sum(map(len,cells)),len(set().union(*cells)))
        for p in whole:
            np.testing.assert_array_equal(p.crown[0],patch.crown[0])
            x,y,u,v = p.box
            self.assertEqual(p.mask.size,(u-x,v-y))
            corner = p.crown[0][p.crown[2]]
            self.assertTrue((corner >= [x,y]).all() and (corner <= [u,v]).all())
        self.assertLess(sum((p.box[2]-p.box[0])*(p.box[3]-p.box[1]) for p in whole), .8*900*300)
        self.assertLess(max(p.box[2] for p in left),500)

    @staticmethod
    def tree_row(size, trees):
        """A patch 200 pixels high over a row of trees: left, right, distance and, if not all of it, the top of each."""
        view = dict(resolution=44,extent=58,rise=58,pivot=190.,focal=190.,site='vigo',layers=['leaves_0'])
        rng = np.random.default_rng(7)
        leaf = np.zeros((200,size),np.float32)
        pos, depth = [], []
        for left,right,far,*top in trees:
            top, = top or [10]
            leaf[top:190,left:right] = far
            pos.append(np.column_stack((rng.uniform(left,right,1500),rng.uniform(top,190,1500)))+[100,200])
            depth.append(far+rng.uniform(-1,1,1500))
        mask = Image.fromarray((leaf > 0).astype(np.uint8)*255)
        patch = Patch(view,'leaves_0',(100,200,100+size,400),mask,180.)
        patch.bend(np.concatenate(pos), np.concatenate(depth))
        return patch, leaf

    @staticmethod
    def card(patch, x, y):
        """Distance of the two triangles of the card at a pixel of its box."""
        nx,ny = patch.cells
        left,top,right,bottom = patch.box
        s,t = x*nx/(right-left), y*ny/(bottom-top)
        i,j = int(s),int(t)
        s,t = s-i,t-j
        a,b,c,d = patch.crown[1][np.array([0,1,nx+1,nx+2])+j*(nx+1)+i]
        return a+s*(b-a)+t*(d-b) if s > t else a+t*(c-a)+s*(d-c)

    def test_crown_stands_in_front_of_the_roof_and_hidden_leaves_are_cleared(self):
        # A tree in front of a house at 185 m, and next to it one behind the same house.
        patch, leaf = self.tree_row(380, [(10,160,182.),(190,370,192.)])
        house = lambda p: np.array([np.full(len(p),185.),np.full(len(p),185.),np.zeros(len(p))])
        patch.stand(leaf, house)
        mask = np.asarray(patch.mask)
        self.assertTrue(mask[12:188,12:158].all())
        for x in range(15,156,20):
            self.assertLess(self.card(patch,x+.5,100.5), 185)
        # The card turns from one tree to the other on two triangles in each cell.
        for y,x in zip(*np.nonzero(mask[10:190:2,190:370:2])):
            self.assertGreater(self.card(patch,2*x+190.5,2*y+10.5), 185)
        self.assertGreater((mask[12:188,250:360] > 0).mean(), .9)

    def test_leaves_behind_a_roof_do_not_come_forward_with_the_tree_before_it(self):
        # The nearer tree reaches up into the corner of the other one, the roof climbs away from both.
        patch, leaf = self.tree_row(380, [(10,240,195.),(150,370,178.,100)])
        far = lambda y: 190.-.05*(y-200)
        roof = lambda p: np.array([far(p[:,1]),far(p[:,1]),np.full(len(p),.05)])
        patch.stand(leaf, roof)
        mask = np.asarray(patch.mask)
        self.assertTrue(mask[110:188,160:368].all())
        hidden = (mask > 0) & (leaf > 190)
        self.assertGreater(hidden.sum(), 8000)
        for y,x in zip(*np.nonzero(hidden)):
            if (x+y)%3 == 0:
                self.assertGreater(self.card(patch,x+.5,y+.5), far(y+200.5))

    def test_card_between_trees_far_apart_does_not_fold_when_the_camera_turns(self):
        # They touch in the picture, one in front of a house at 185 m and one behind it.
        house = lambda p: np.array([np.full(len(p),185.),np.full(len(p),185.),np.zeros(len(p))])
        pack = Pack.__new__(Pack)
        pack.c, pack.s, pack.eye = self.VIEW['cosine'], self.VIEW['sine'], np.array(self.VIEW['eye'])
        pack.focal, pack.res, pack.center = 190., 44, np.array([58,58])*22.
        pack.sight = sightlines.Sightlines(self.VIEW, self.wall(40,41,0,0,1))

        def shares(patch):
            px,distance,tri = patch.crown
            size = []
            for point in pack.both_ends(px,distance):
                (ax,ay),(bx,by),(cx,cy) = point[tri.reshape(-1,3)].transpose(1,2,0)
                size.append((bx-ax)*(cy-ay)-(by-ay)*(cx-ax))
            return np.array(size[1:])/size[0]

        # The card stretches with the nearer tree on the left and folds with it on the right.
        for near,far,first in (((10,185),(186,370),0), ((190,370),(10,189),1)):
            trees = sorted([(*near,172.),(*far,194.)])
            patch, leaf = self.tree_row(380, trees)
            patch.stand(leaf, house)
            self.assertTrue(shares(patch).max() > 1.6 if first == 0 else shares(patch).min() < .5)
            patch, leaf = self.tree_row(380, trees)
            patch.stand(leaf, house, pack.both_ends)
            self.assertGreater(shares(patch).min(), .5)
            self.assertLess(shares(patch).max(), 1.6)
            mask = np.asarray(patch.mask)
            self.assertTrue(mask[12:188,near[0]+2:near[1]-2].all())
            for x in range(near[0]+5,near[1]-2,20):
                self.assertLess(self.card(patch,x+.5,100.5), 185)
            # What the house hides stays hidden, and most of the tree behind it keeps its leaves for the other tabs.
            for y,x in zip(*np.nonzero(mask[10:190:3,far[0]+3:far[1]-3:3])):
                self.assertGreater(self.card(patch,3*x+far[0]+3.5,3*y+10.5), 185)
            away = mask[12:188,300:368] if first == 0 else mask[12:188,12:80]
            self.assertGreater((away > 0).mean(), .9)

    def test_crown_covers_its_own_limbs(self):
        # The card runs through the middle of the crown, its limbs come out in front.
        patch, leaf = self.tree_row(200, [(10,190,182.)])
        leaf[leaf > 0] = 180.5
        bars = lambda p: np.array([np.where(p[:,0]%20 < 2,181.,190.),np.full(len(p),190.),np.zeros(len(p))])
        self.assertGreater(self.card(patch,100.5,100.5), 181)
        patch.stand(leaf, bars)
        self.assertLess(self.card(patch,100.5,100.5), 181)
        self.assertTrue((np.asarray(patch.mask)[12:188,12:188] > 0).all())

    def test_trunk_on_a_lawn_keeps_its_foot(self):
        patch, leaf = self.tree_row(200, [(10,190,182.)])
        # The lawn before the foot is nearer, but it is the same surface all the way.
        lawn = lambda p: np.array([np.where(p[:,1] > 340,181.8,np.inf)]*2+[np.full(len(p),.25)])
        patch.stand(leaf, lawn)
        self.assertTrue((np.asarray(patch.mask)[12:188,12:188] > 0).all())

    def test_painting_tells_walls_from_the_bars_before_them(self):
        wall, bar = self.wall(-4,4,4,-3,8), self.wall(0,.1,1,-3,8)
        ground = np.array([[[-9.,-20.,-3.],[9.,-20.,-3.],[9.,4.,-3.]],[[-9.,-20.,-3.],[9.,4.,-3.],[-9.,4.,-3.]]],np.float32)
        sight = sightlines.Sightlines(self.VIEW, wall)
        first, walls, slope = sight.painting(np.concatenate((wall,bar,ground)), 44)
        def at(x, up):
            return int((sight.half[1]-up)*44), int((sight.half[0]+x)*44)
        away = 190.+4*math.cos(.18)
        self.assertLess(abs(walls[at(.05,1.)]-away), .3)
        self.assertLess(first[at(.05,1.)], away-2.6)
        self.assertEqual(first[at(2.,1.)], walls[at(2.,1.)])
        self.assertTrue(np.isinf(first[at(12.,9.)]))
        # The ground runs away faster than a wall does.
        self.assertLess(slope[at(2.,1.)], .02)
        self.assertGreater(slope[at(2.,-5.)], .08)

    def test_surfaces_a_millimetre_apart_stay_in_order_after_rounding(self):
        turn = np.array([[math.cos(.4),-math.sin(.4)],[math.sin(.4),math.cos(.4)]])
        def pane(d, half, tilt=0.):
            # A quad on a front that looks a little to the side, d metres behind it.
            face = np.array([[x*half,d+tilt*x,z*half] for x,z in ((-1,-1),(1,-1),(1,1),(-1,1))])
            face[:,:2] = face[:,:2]@turn.T
            return face
        wall, shadow, lining, sash = pane(0,2), pane(.0015,.8), pane(.003,.7), pane(-.02,.5)
        same, crossing, far = pane(0,.6), pane(.0004,1.,.001), pane(.3,.6)
        face = np.array([wall,shadow,lining,sash,same,crossing,far])
        view = {**self.VIEW, 'eye':np.array(self.VIEW['eye'])}
        none = np.zeros((0,3,3))
        push = sightlines.stacked(face, np.ones(7,bool), view, np.ones(7,bool), none)
        np.testing.assert_array_equal(push[[0,3,4,5,6]] > 0, False)
        self.assertGreater(push[2], push[1])
        self.assertLess(push.max(), .02)
        # Only what stands still takes part.
        alone = sightlines.stacked(face, np.ones(7,bool), view, np.isin(np.arange(7),(1,2,6)), none)
        np.testing.assert_array_equal(np.flatnonzero(alone), [2])
        away = face-view['eye']
        moved = view['eye']+away*(1+push[:,None]/(away@[0.,view['cosine'],-view['sine']]))[...,None]
        rng = np.random.default_rng(3)
        normal = np.append(turn@[0.,1.],0)
        def behind(faces):
            # The shadow and its lining against the wall, at the corners and between them.
            weight = rng.dirichlet(np.ones(4),40)
            depth = [(weight@f-wall[0])@normal for f in faces[:3]]
            return min((depth[1]-depth[0]).min(), (depth[2]-depth[1]).min())
        step = np.array([.0034,.0047,.003])
        rounded = lambda f, shift: np.rint((f-shift)/step)*step+shift
        shifts = rng.uniform(0,1,(60,3))*step
        self.assertLess(min(behind(rounded(face,s)) for s in shifts), 0)
        for s in shifts:
            self.assertGreater(behind(rounded(moved,s)), 0)

    def test_a_slab_does_not_sink_into_the_ground(self):
        def level(z, half):
            return np.array([[x*half,d*half,z] for x,d in ((-1,-1),(1,-1),(1,1),(-1,1))])
        view = {**self.VIEW, 'eye':np.array(self.VIEW['eye'])}
        face = np.array([level(.02,2),level(.0212,1.5)])
        both = np.ones(2,bool)
        def sinks(z):
            # The ground rises a little to one side.
            soil = level(z,6)[[0,1,2,0,2,3]].reshape(2,3,3)+[0,0,1]*np.array([[[0.],[.01],[.01]],[[0.],[.01],[0.]]])
            return sightlines.stacked(face, both, view, both, soil)[0]
        self.assertGreater(sinks(-.1), .004)
        self.assertEqual(sinks(.0125), 0)

    def test_nearest_leaves_and_the_soft_rim(self):
        leaf = np.zeros((10,13),np.uint16)
        leaf[3,4], leaf[3,5], leaf[9,12] = 18000, 17500, 19000
        spot, far = nearest_leaves(leaf*.01, 4)
        np.testing.assert_allclose(spot, [[6,2],[12,9]])
        np.testing.assert_allclose(far, [175,190])
        pack = Pack.__new__(Pack)
        pack.view = dict(site='vigo')
        with TemporaryDirectory() as folder:
            pack.source = Path(folder)
            np.savez_compressed(pack.source/'leaves_1_depth.npz', leaf)
            wide = pack.front_leaves('leaves_1')
            self.assertRaises(ValueError, pack.front_leaves, 'leaves_2')
        np.testing.assert_allclose(wide[1:6,2:8] > 0, True)
        self.assertEqual((wide > 0).sum(), 5*6+3*3)
        np.testing.assert_allclose(wide[3,[2,4,5,7]], [180,180,175,175])

    def test_the_shade_in_a_crown_stays_and_leaves_inside_a_house_go(self):
        day = np.zeros((2,8,4), np.uint8)
        day[:,:,3], day[:,6:,:3] = 255, 90
        leaf = np.full((2,8), 20., np.float32)
        leaf[:,2:4], leaf[:,4] = 24., 0
        pack = Pack.__new__(Pack)
        pack.first_house = lambda at: (np.full(len(at), 19.), np.full(len(at), 22.), np.zeros(len(at)))
        matte = Image.fromarray(day[:,:,3])
        kept = np.asarray(clean_canopy(matte, day, lambda y,x: pack.indoors(leaf, y, x)))
        np.testing.assert_array_equal(kept, [[255,255,0,0,0,255,255,255]]*2)
        # Older passes hold no distances. All that is black goes.
        np.testing.assert_array_equal(np.asarray(clean_canopy(matte, day)), [[0,0,0,0,0,0,255,255]]*2)

    def test_passes_serve_again_with_the_same_rows_and_all_distances(self):
        with TemporaryDirectory() as folder:
            work = Path(folder)
            self.assertFalse(passes_fit('vigo', work))
            def write(rows):
                (work/'view.json').write_text(json.dumps(dict(rows=rows,layers=['sky','land','leaves_0','flowers'])))
            rows = list(layers.TREE_ROWS.get('vigo',()))
            write(rows)
            (work/'land_day.png').touch()
            (work/'leaves_0_depth.npz').touch()
            self.assertFalse(passes_fit('vigo', work))
            (work/'flowers_depth.npz').touch()
            self.assertTrue(passes_fit('vigo', work))
            write([*rows,999.])
            self.assertFalse(passes_fit('vigo', work))

    def test_tight_atlas_keeps_every_gutter(self):
        view = dict(resolution=44,extent=58,rise=58,pivot=190.,focal=190.,site='vigo',layers=['land'])
        rng = np.random.default_rng(3)
        pack = Pack.__new__(Pack)
        pack.view, pack.offset = view, 1203
        pack.patches = [Patch(view,'land',(0,0,1300,900)), Patch(view,'water',(0,900,1500,1900))]
        for w,h in rng.integers(40,700,(60,2)):
            pack.patches.append(Patch(view,'leaves_3',(0,0,int(w),int(h)),Image.new('L',(int(w),int(h)),255),180.))
        with contextlib.redirect_stdout(io.StringIO()):
            pack.arrange_tight()
        used = np.zeros((pack.height,WIDTH),int)
        for p in pack.patches:
            used[p.top-p.rim:p.top+p.height+p.rim,p.left-p.rim:p.left+p.width+p.rim] += 1
            if p.mask:
                self.assertGreaterEqual(p.top-p.rim,pack.alpha_top)
        self.assertEqual(used.max(),1)
        self.assertFalse(used[:1203].any())
        self.assertLessEqual(pack.height,MAX_HEIGHT)
        self.assertGreater(used[1208:].mean(),.9)

    def test_detail_keeps_its_texels_and_a_lawn_does_not(self):
        rng = np.random.default_rng(2)
        rgb = np.full((176,176,4), (90,120,60,255), np.uint8)
        rgb[:,88:,:3] = rng.integers(0,2,(176,88,1))*110+60
        blocks = np.ones((8,8),bool)
        blocks[0] = False
        want = sightlines.needed([Image.fromarray(rgb)], blocks, 22, 44, (12,20,30), 45)
        self.assertTrue((want[0] == 0).all())
        self.assertTrue((want[1:,:3] == 12).all())
        self.assertTrue((want[1:,5:] == 45).all())

    def test_moved_chart_keeps_its_texels(self):
        pack = Pack.__new__(Pack)
        pack.start = 200
        origin = np.array([[2,2],[302,2]])
        end = np.array([[202,102],[402,152]])
        low, high = np.array([[60,40],[302,2]]), np.array([[120,80],[402,152]])
        with contextlib.redirect_stdout(io.StringIO()):
            rows = pack.move_charts(low, high, origin, end)
        old = np.arange(200*WIDTH).reshape(200,WIDTH)
        new = np.full((rows,WIDTH),-1)
        new.reshape(-1)[pack.copy[1]] = old.reshape(-1)[pack.copy[0]]
        for i in range(2):
            for x,y in ((low[i,0],low[i,1]), (high[i,0]-1,high[i,1]-1)):
                u,v = pack.moved[i]+[x,y]
                self.assertEqual(new[v,u], old[y,x])


class MatchTests(unittest.TestCase):
    """A wall with a cornice, a person before it and a tree, ten pixels to the metre."""
    VIEW = dict(focal=100., eye=[0.,-100.,0.], cosine=1., sine=0.)
    PAINTING = (482,456)

    def setUp(self):
        self.atlas = np.zeros((512,256,3), np.uint8)
        self.coverage = np.zeros((128,256), np.uint8)
        self.corners = []
        y, x = np.mgrid[:self.PAINTING[0],:self.PAINTING[1]]+.5
        self.x, self.z = (x-228)/10*1.00042, (241-y)/10*1.00042
        self.painting = np.full((*self.PAINTING,3), 128, np.uint8)
        # Eight texels to the metre. The bake is darker, and black behind the cornice and half a texel beside it.
        v, u = np.mgrid[:160,:160]+.5
        wx, wz = u/8-10, 10-v/8
        baked = self.pattern(wx, wz)*.8
        self.behind = (wz > 1.9) & (wz < 4.1)
        baked[self.behind] = 0
        self.atlas[4:164,4:164] = np.rint(baked)
        self.add(0, (-10,10), (-10,10), (4,4), 8)
        self.paint((-10,10), (-10,10), self.pattern(self.x, self.z))
        self.atlas[170:188,2:166] = 200, 180, 160
        self.add(-.3, (-10,10), (2,4), (4,171), 8)
        self.paint((-10,10), (2,4), (200,180,160))
        self.atlas[190:210,2:12] = 200, 30, 30
        self.add(-3, (-2,-1), (-6,-4), (3,191), 8)
        self.paint((-2/.97,-1/.97), (-6/.97,-4/.97), (200,30,30))

    @staticmethod
    def pattern(x, z):
        return np.stack((150+40*np.sin(x), 140+30*np.cos(z), 120+20*np.sin(x+z)), axis=-1)

    def add(self, d, xs, zs, at, density, tag=0):
        a, b = np.array(at), np.array(at)+[(xs[1]-xs[0])*density, (zs[1]-zs[0])*density]
        corner = [(xs[0],d,zs[1],a[0],a[1]), (xs[1],d,zs[1],b[0],a[1]), (xs[1],d,zs[0],b[0],b[1]), (xs[0],d,zs[0],a[0],b[1])]
        self.corners.append(np.array([(*corner[i],tag) for i in (0,1,2,0,2,3)]))

    def paint(self, xs, zs, color):
        inside = (self.x > xs[0]) & (self.x < xs[1]) & (self.z > zs[0]) & (self.z < zs[1])
        self.painting[inside] = np.rint(color[inside] if np.ndim(color) == 3 else color)

    def match(self, solid=3, sky=False):
        c = np.concatenate(self.corners)
        # A render blurs its edges a little.
        wide = np.pad(self.painting.astype(float), ((1,1),(1,1),(0,0)), mode='edge')
        soft = sum(np.roll(wide, (i,j), (0,1)) for i in (-1,0,1) for j in (-1,0,1))[1:-1,1:-1]/9
        painting = np.rint(soft).astype(np.uint8)
        return Match(c[:,:3], c[:,3:5], c[:,5].astype(int), solid*6, self.coverage, self.VIEW, self.atlas,
                     painting, sky)(self.atlas, painting)

    def wall(self, atlas, x, z):
        return atlas[4+int((10-z)*8), 4+int((x+10)*8)].astype(int)

    def test_a_wall_takes_the_light_of_the_painting(self):
        out = self.match()
        for x,z in ((-5.,-3.), (4.,6.), (7.,-8.)):
            np.testing.assert_allclose(self.wall(out,x,z), self.pattern(x,z), atol=3)

    def test_dense_texel_lookup_matches_sorting_four_neighbours(self):
        c = np.concatenate(self.corners)
        match = Match(c[:,:3], c[:,3:5], c[:,5].astype(int), len(c), self.coverage,
                      self.VIEW, self.atlas, self.painting, False)
        firm = match.parts[0]
        y, x = np.divmod(firm['pixel'], match.picture[0])
        # Straight per-pixel barycentric interpolation, independent of plane().
        tri = match.tri[match.face[y,x]]
        base = tri[:,0,:2]
        delta = np.stack((tri[:,1,:2]-base, tri[:,2,:2]-base), axis=2)
        pos = np.column_stack((x+.5, y+.5))-base
        weights = np.linalg.solve(delta, pos[...,None])[...,0]
        weights = np.column_stack((1-weights.sum(1), weights))
        q,u,v = np.einsum('nk,nkc->nc', weights, tri[:,:,3:6]).T
        cells, _ = match.around(u/q, v/q)
        used, inverse = np.unique(cells, return_inverse=True)
        self.assertGreater(len(used), 1000)
        np.testing.assert_array_equal(firm['used'], used)
        np.testing.assert_array_equal(firm['cell'], inverse.reshape(-1, 4))
        self.assertEqual(match.parts[1]['cell'].shape, (0, 4))

    def test_the_joint_beside_a_cornice_is_not_black(self):
        out = self.match()
        # Just below it the wall shows, further up the cornice covers it a little, and then for good.
        self.assertGreater(self.wall(out,5.,1.93).min(), 90)
        self.assertGreater(self.wall(out,5.,2.2).min(), 90)
        self.assertEqual(self.wall(out,5.,3.).max(), 0)

    def test_a_strip_between_two_bars_is_not_black(self):
        self.atlas[4:164,4:164] = 0
        self.add(-.3, (-10,10), (1.6,1.85), (4,171), 8)
        self.paint((-10,10), (1.6,1.85), (200,180,160))
        self.assertGreater(self.wall(self.match(4),5.,1.93).min(), 80)

    def test_nobody_leaves_a_shadow_of_colour_on_the_wall(self):
        out = self.match()
        # The wall right beside the person, and behind.
        for x in (-2.13,-.97,-1.5):
            red, green, _ = self.wall(out,x,-5.)
            self.assertLess(red, green)

    def test_black_faults_of_the_painting_stay_out(self):
        self.paint((5,6), (-5,-4), (3,2,2))
        out = self.match()
        np.testing.assert_allclose(self.wall(out,5.5,-4.5), self.pattern(5.5,-4.5)*.8, atol=2)
        self.assertGreater((self.wall(out,4.95,-4.5)/self.pattern(4.95,-4.5)).min(), .77)
        # A wall that is dark in both can be black.
        self.atlas[4:164,4:164] = 20
        self.assertLess(self.wall(self.match(),5.5,-4.5).max(), 12)

    def test_the_sky_behind_a_gap_in_the_wall_keeps_its_colour(self):
        self.corners = []
        for xs,zs in (((-10,5),(-10,10)), ((8,10),(-10,10)), ((5,8),(-10,-9)), ((5,8),(-6,10))):
            self.add(0, xs, zs, (4+(xs[0]+10)*8, 4+(10-zs[1])*8), 8)
        self.atlas[218:320,2:104] = 100
        self.add(5, (-24,24), (-24,24), (4,220), 2, layers.SKY)
        out = self.match(5, sky=True)
        np.testing.assert_allclose(out[268,84], 128, atol=2)
        np.testing.assert_array_equal(out[281:286,62:69], 100)

    def test_a_bright_veil_gets_the_opacity_of_the_painting(self):
        model = Pack.__new__(Pack)
        model.view = {'site': 'geneva'}
        spray = Image.fromarray(np.dstack((np.full((1, 3, 3), 230, np.uint8), np.array([[0, 76, 255]], np.uint8))))
        shown = np.asarray(model.veil('steam', spray))
        self.assertEqual(shown[0, :, 3].tolist(), [0, 167, 255])
        self.assertEqual(shown[0, :, 0].tolist(), [230]*3)
        self.assertEqual(np.asarray(model.veil('steam', spray.getchannel('A')))[0].tolist(), [0, 167, 255])
        self.assertIs(model.veil('water', spray), spray)
        model.view = {'site': 'linz'}
        self.assertIs(model.veil('steam', spray), spray)

    def test_leaves_take_it_inside_their_rim(self):
        self.atlas[400:440,40:80] = 60, 90, 30
        self.coverage[16:56,40:80] = 255
        self.coverage[16:56,40:44] = 120
        self.add(-5, (2,7), (-9,-4), (40,400), 8, layers.FOLIAGE)
        self.paint((2/.95,7/.95), (-9/.95,-4/.95), (40,120,20))
        out = self.match()
        np.testing.assert_allclose(out[420,60], (40,120,20), atol=3)
        np.testing.assert_array_equal(out[420,41], (60,90,30))


class SkylineTests(unittest.TestCase):
    def test_painted_ground_in_the_shade_of_the_city_is_found(self):
        day = np.zeros((400,300,3), np.uint8)
        day[:200], day[200:300], day[300:] = (214,212,208), (200,170,90), (60,64,58)
        # On the right a line of woods stands right under the grey sky.
        day[200:300,220:] = (214,212,208)
        walls = np.zeros((400,300), bool)
        # Roofs hide the dark ground, on the left they leave a strip of it free. A trunk is no ground.
        walls[310:,:100], walls[290:,100:200], walls[310:,200:] = True, True, True
        day[320:,150:153] = (70,60,50)
        found = shaded_ground_under(Image.fromarray(day), walls, 44)
        self.assertTrue(found[304:396,4:196].all())
        self.assertFalse(found[:294].any())
        self.assertFalse(found[300:306,226:].any())
        light = day.copy()
        light[300:] = (170,150,90)
        self.assertFalse(shaded_ground_under(Image.fromarray(light), walls, 44).any())

    def test_skyline_strip_holds_the_detail_only(self):
        rng = np.random.default_rng(1)
        side = 58*44
        sky = np.zeros((side,side,4), np.uint8)
        sky[...,3] = 255
        sky[...,:3] = np.linspace(120,200,side)[:,None,None]
        top, foot = side//2-300, side//2-120
        sky[top:foot,:,:3] = rng.integers(0,2,(foot-top,side,1))*70+90
        first, last = skyline_rows([Image.fromarray(sky)], None, 20, 44)
        self.assertLess(abs(first-top), 30)
        self.assertLess(abs(last-foot), 30)


if __name__ == '__main__':
    unittest.main()

"""Visibility checks for the model baker. Run with Blender in background mode."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

import numpy as np

try:
    import bpy
except ModuleNotFoundError:
    bpy = None
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from mathutils import Matrix
    import bake_models
    import surface_charts


def project(points):
    x, depth, z = points.T
    return np.column_stack((x*12/(depth+12), z*12/(depth+12), depth+12))


@unittest.skipIf(bpy is None, 'Requires Blender')
class VisibilityTests(unittest.TestCase):
    def setUp(self):
        self.view = SimpleNamespace(eye=np.array([0., -12., 0.]), pivot=12., focal=12.,
                                    rotation=Matrix.Identity(4), project=project, city=True, near=2.,
                                    site='beacon', proof=False, extent=58, rise=58, resolution=44)
        self.stone = bpy.data.materials.new('Marble')
        self.addCleanup(bpy.data.materials.remove, self.stone)

    def panel(self, points):
        mesh = bpy.data.meshes.new('Panel')
        self.addCleanup(bpy.data.meshes.remove, mesh)
        mesh.from_pydata(points, [], [(0, 1, 2, 3)])
        mesh.materials.append(self.stone)
        panel = bpy.data.objects.new('Panel', mesh)
        self.addCleanup(bpy.data.objects.remove, panel)
        return panel

    def test_both_diagonals_of_warped_roof_are_visible(self):
        for depth in (-1., 1.):
            with self.subTest(depth=depth):
                roof = self.panel([(-2., depth, -2.), (2., -depth, -2.),
                                   (2., depth, 2.), (-2., -depth, 2.)])
                faces = surface_charts.visible([roof], self.view)[0]
                self.assertEqual(len(faces), 1)

    def test_folded_and_dented_roofs_keep_the_shape_that_blender_draws(self):
        folded = [(-2., 0., -1.), (2., 0., -1.), (-.5, 0., 1.), (.5, 0., 1.)]
        dented = [(-2., 0., -1.), (0., 0., -.2), (2., 0., -1.), (0., 0., 1.)]
        # Twisted so far that Blender splits it along the second diagonal.
        twisted = [(-2., 1., -1.), (2., -1., -1.), (2., 1., 1.), (-2., -1., 1.)]
        flat = [(-2., 0., -1.), (2., 0., -1.), (2., 0., 1.), (-2., 0., 1.)]
        for name, points, count in (('folded', folded, 2), ('dented', dented, 2), ('twisted', twisted, 2), ('flat', flat, 1)):
            with self.subTest(name):
                roof = self.panel(points)
                faces, normal = surface_charts.visible([roof], self.view)[:2]
                drawn = {frozenset(t.vertices) for t in roof.data.loop_triangles}
                if count == 2:
                    corner = np.array([v.co for v in roof.data.vertices])
                    taken = {frozenset(int(np.abs(corner-p).sum(1).argmin()) for p in face) for face in faces}
                    self.assertEqual(taken, drawn)
                self.assertEqual(len(faces), count)
                # Every part shows its lit side to the eye.
                self.assertTrue((normal[:, 1] < 0).all())

    def test_solid_wall_still_hides_warped_roof(self):
        roof = self.panel([(-2., 1., -1.), (2., -1., -1.), (2., 1., 1.), (-2., -1., 1.)])
        wall = self.panel([(-4., -3., -4.), (4., -3., -4.), (4., -3., 4.), (-4., -3., 4.)])
        faces = surface_charts.visible([roof, wall], self.view)[0]
        self.assertEqual(len(faces), 1)
        np.testing.assert_array_equal(faces[0, :, 1], -3.)

    def test_strip_of_wall_between_plinth_and_windows_is_kept(self):
        # Two percent of the wall is left to see, 120 by 25 centimetres.
        wall = self.panel([(-2., 0., -2.), (2., 0., -2.), (2., 0., 2.), (-2., 0., 2.)])
        front = [self.panel([(x0, -.1, z0), (x1, -.1, z0), (x1, -.1, z1), (x0, -.1, z1)])
                 for x0, x1, z0, z1 in ((-2.2, 2.2, -1.5, 2.2), (-2.2, 2.2, -2.2, -1.75),
                                        (-2.2, -.6, -1.8, -1.45), (.6, 2.2, -1.8, -1.45))]
        faces = surface_charts.visible([wall, *front], self.view)[0]
        self.assertEqual(len(faces), 5)
        # Nothing remains of it once the strip is covered as well.
        front.append(self.panel([(-.7, -.11, -1.8), (.7, -.11, -1.8), (.7, -.11, -1.45), (-.7, -.11, -1.45)]))
        faces = surface_charts.visible([wall, *front], self.view)[0]
        self.assertTrue((faces[:, :, 1] < -.05).all())

    def test_glass_between_bars_at_every_quarter_is_kept(self):
        # The bars stand on all regular samples of a small pane, as on Bilbao's Torre Iberdrola.
        def upright(x, w, depth):
            return self.panel([(x-w/2, depth, -.18), (x+w/2, depth, -.18), (x+w/2, depth, .18), (x-w/2, depth, .18)])
        bars = [upright(-.2+.1*k, .024, -.02) for k in range(5)]
        faces = surface_charts.visible([upright(0., .4, 0.), *bars], self.view)[0]
        self.assertEqual(np.isclose(faces[:, 0, 1], 0.).sum(), 1)
        # A shutter in front of all of it still hides the glass.
        faces = surface_charts.visible([upright(0., .4, 0.), upright(0., .5, -.03), *bars], self.view)[0]
        self.assertFalse(np.isclose(faces[:, 0, 1], 0.).any())

    def test_window_surround_takes_its_colour_from_the_rim(self):
        def pane(w, h, depth, turn):
            points = [(-w/2, depth, -h/2), (w/2, depth, -h/2), (w/2, depth, h/2), (-w/2, depth, h/2)]
            return self.panel(points[::turn])
        for turn in (1, -1):
            with self.subTest(turn=turn):
                faces, *_, spots = surface_charts.visible([pane(.22, .49, 0., turn), pane(.15, .42, -.01, 1)], self.view)
                surround = np.flatnonzero(np.isclose(faces[:, 0, 1], 0.))
                glass = np.flatnonzero(np.isclose(faces[:, 0, 1], -.01))
                self.assertEqual((len(surround), len(glass)), (1, 1))
                self.assertFalse(spots[glass].any())
                corner = surface_charts.patches(faces[surround], spots[surround])
                points = np.einsum('nqcj,njk->nqck', corner, faces[surround]).reshape(-1, 3)
                self.assertTrue(((abs(points[:, 0]) > .075) | (abs(points[:, 2]) > .21)).all())
                self.assertTrue(((abs(points[:, 0]) <= .1101) & (abs(points[:, 2]) <= .2451)).all())

    def test_only_the_path_of_the_app_counts_in_a_city(self):
        # The app looks past the right edge of the wall on its last tab. Only the probes go as far to the left.
        house = self.panel([(-2., 0., -2.), (2., 0., -2.), (2., 0., 2.), (-2., 0., 2.)])
        def behind(x0, x1):
            return self.panel([(x0, 20., -.5), (x1, 20., -.5), (x1, 20., .5), (x0, 20., .5)])
        middle, right, left = behind(1.5, 2.6), behind(3.8, 4.8), behind(-4.2, -3.)
        with TemporaryDirectory() as folder:
            self.view.out = Path(folder)
            self.view.metadata = lambda: dict(focal=12., pivot=12., cosine=1., sine=0., eye=[0., -12., 0.])
            corners = [np.array([v.co for v in p.data.vertices]) for p in (house, middle, right, left)]
            hidden = surface_charts.never_seen(np.array(corners, np.float32), np.ones(4, bool), self.view)
            np.testing.assert_array_equal(hidden, [False, True, False, True])
            # A bank in front of everything, from the pass of the ground.
            bank = np.array([(-9, -2, -9, 0), (9, -2, -9, 0), (9, -2, 9, 0), (-9, -2, 9, 0)], np.float32)
            np.save(self.view.out/'land.npy', bank[[0, 1, 2, 0, 2, 3]])
            hidden = surface_charts.never_seen(np.array(corners, np.float32), np.ones(4, bool), self.view)
            np.testing.assert_array_equal(hidden, True)

    def test_distance_of_the_nearest_leaf_in_each_pixel(self):
        leaves = [self.panel([(-1., d, -1.), (1., d, -1.), (1., d, 1.), (-1., d, 1.)]) for d in (6., 3.)]
        twig = self.panel([(2., 0., 0.), (2.01, 0., 0.), (2.01, 0., 3.), (2., 0., 3.)])
        near = bake_models.front_leaves(self.view, [*leaves, twig])
        self.assertEqual(near.shape, (58*44, 58*44))
        self.assertEqual(near[29*44, 29*44], 1500)
        # The nearer leaf reaches .8 projected metres to each side and hides the other one.
        self.assertLess((near == 1800).sum(), 25)
        self.assertAlmostEqual((near == 1500).sum()/44**2, 1.6**2, delta=.1)
        # A twig of half a pixel leaves no gaps.
        self.assertTrue((near[27*44:29*44-1, 29*44+88] == 1200).all())

    def test_thinned_ground_keeps_the_foot_of_a_bank(self):
        # Every third column alone would lift the ground over the pavement at the foot.
        nx, ny = 181, 100
        x, d = np.meshgrid(np.arange(nx)*.5, np.arange(ny)*.5, indexing='ij')
        z = np.where(x < 40.4, 1., np.where(x < 40.9, .4, 0.))
        xyz, seen = np.stack((x, d, z), axis=2).reshape(-1,3), np.ones(nx*ny, bool)
        columns, rows = bake_models.needed_lines(xyz, seen, nx, ny, 3, 1)
        kept = np.unique(bake_models.grid_indices(nx, ny, 3, 1, keep_x=columns, keep_y=rows)//ny)
        np.testing.assert_allclose(np.interp(x[:,0], x[kept,0], z[kept,0]), z[:,0], atol=.05)
        self.assertLess(len(kept), 66)
        self.assertEqual(rows, ())
        # Nobody sees it, or the ground is level: nothing to add.
        self.assertEqual(bake_models.needed_lines(xyz, ~seen, nx, ny, 3, 1), ((), ()))
        self.assertEqual(bake_models.needed_lines(xyz*[1,1,0], seen, nx, ny, 3, 1), ((), ()))
        # A sheet of steps everywhere stays within its triangles.
        rough = xyz.copy(); rough[:,2] = np.random.default_rng(1).random(len(rough))
        columns, rows = bake_models.needed_lines(rough, seen, nx, ny, 3, 1, most=20_000)
        self.assertLessEqual(len(bake_models.grid_indices(nx, ny, 3, 1, keep_x=columns, keep_y=rows)), 20_000)


if __name__ == '__main__':
    result = unittest.main(argv=[__file__], exit=False).result
    if not result.wasSuccessful():
        raise RuntimeError('Model geometry checks failed')

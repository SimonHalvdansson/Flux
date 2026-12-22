"""Visibility checks for the model baker. Run with Blender in background mode."""
from pathlib import Path
import sys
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
    import surface_charts


def project(points):
    x, depth, z = points.T
    return np.column_stack((x*12/(depth+12), z*12/(depth+12), depth+12))


@unittest.skipIf(bpy is None, 'Requires Blender')
class VisibilityTests(unittest.TestCase):
    def setUp(self):
        self.view = SimpleNamespace(eye=np.array([0., -12., 0.]), pivot=12., focal=12.,
                                    rotation=Matrix.Identity(4), project=project, city=True, near=2.)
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
                roof = self.panel([(-2., depth, -1.), (2., -depth, -1.),
                                   (2., depth, 1.), (-2., -depth, 1.)])
                faces = surface_charts.visible([roof], self.view)[0]
                self.assertEqual(len(faces), 1)

    def test_solid_wall_still_hides_warped_roof(self):
        roof = self.panel([(-2., 1., -1.), (2., -1., -1.), (2., 1., 1.), (-2., -1., 1.)])
        wall = self.panel([(-4., -3., -4.), (4., -3., -4.), (4., -3., 4.), (-4., -3., 4.)])
        faces = surface_charts.visible([roof, wall], self.view)[0]
        self.assertEqual(len(faces), 1)
        np.testing.assert_array_equal(faces[0, :, 1], -3.)


if __name__ == '__main__':
    result = unittest.main(argv=[__file__], exit=False).result
    if not result.wasSuccessful():
        raise RuntimeError('Model geometry checks failed')

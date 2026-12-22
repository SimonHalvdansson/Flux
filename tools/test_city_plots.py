"""Geometry checks for the procedural city blocks. No Blender required."""
from math import cos, hypot, sin, pi
import unittest
from unittest.mock import Mock

from city_plots import Plots, fit_plot, prune, tramway


class StreetTests(unittest.TestCase):
    def test_nearest_wall_includes_rotated_corners(self):
        a = .48
        c,s = cos(a),sin(a)
        plots = Plots()
        plots.reserve(3*c,3*s,4,2,a)
        self.assertEqual(list(plots.walls(0,0,.98)), [])
        nx,ny,limit = next(plots.walls(0,0,1.1))
        self.assertAlmostEqual(nx,c)
        self.assertAlmostEqual(ny,s)
        self.assertAlmostEqual(limit,1)
        nx,ny,limit = next(plots.walls(2*s,-2*c,2))
        self.assertAlmostEqual(nx,(c-s)/hypot(1,1))
        self.assertAlmostEqual(ny,(s+c)/hypot(1,1))
        self.assertAlmostEqual(limit,hypot(1,1))

    def test_wall_side_is_pruned_without_moving_roots_or_previous_tree(self):
        points = [(9.,9.,8.), (1.,-3.,0.), (2.,-3.,1.), (-3.,-4.,2.),
                  (3.,-3.,3.), (6.,-3.,4.), (8.,9.,5.)]
        before = points.copy()
        prune(points,1,1.,-3.,[(1.,0.,2.),(0.,1.,1.)])
        self.assertEqual(points[:4],before[:4])
        self.assertLess(points[4][0],points[5][0])
        for i,(x,y,z) in enumerate(points[4:],4):
            self.assertLess(x,3.)
            self.assertLess(y,-2.)
            self.assertEqual(z,before[i][2])

    def test_eaves_fit_the_lot_in_both_directions(self):
        for turn in (-.37, 0, .37):
            w,d = fit_plot(3.2, 4.1, turn, overhang=.08)
            c,s = cos(turn),abs(sin(turn))
            self.assertAlmostEqual(w*c+d*s, 3.04)
            self.assertAlmostEqual(w*s+d*c, 3.94)

    def test_invalid_bearings_and_narrow_lots(self):
        for turn in (.33, 1.2):
            with self.assertRaises(ValueError):
                fit_plot(.5, 3., turn)

    def test_a_clearance_check_does_not_reserve_the_lot(self):
        lots = Plots()
        self.assertTrue(lots.fits(0,0,10,2))
        self.assertTrue(lots.reserve(0,0,10,2))
        self.assertFalse(lots.fits(4,0,1,1))
        self.assertTrue(lots.fits(6,0,1,1))

    def test_crossed_streets_and_clear_corners(self):
        lots = Plots()
        self.assertTrue(lots.reserve(0,0,10,1,pi/4))
        self.assertFalse(lots.reserve(0,0,10,1,-pi/4))
        self.assertTrue(lots.reserve(-2,2,2,2))
        self.assertFalse(lots.reserve(2,2,.1,.1))

    def test_neighbourhood_can_be_laid_out_in_either_order(self):
        a = (0,0,4,6,-.3)
        b = (3.5,2.,5,.8,.82)
        for first,second in ((a,b),(b,a)):
            lots = Plots()
            self.assertTrue(lots.reserve(*first))
            self.assertFalse(lots.reserve(*second))

    def test_overlapping_landmark_wings_exclude_trees(self):
        lots = Plots()
        self.assertTrue(lots.reserve(0,0,10,2,fixed=True))
        self.assertTrue(lots.reserve(0,0,2,10,fixed=True))
        self.assertFalse(lots.reserve(0,-4,1,1))
        self.assertFalse(lots.reserve(4,0,1,1))
        self.assertTrue(lots.reserve(4,-4,1,1))

    def test_tram_rails_and_wire_share_the_same_turns(self):
        road, wire = Mock(), Mock()
        path = [(0,0), (12,0), (18,5), (24,4)]
        bands = [(t,.044,.089,'rail') for t in (-.7175,.7175)]
        offset = tramway(road,wire,path,bands,[0],5.294)
        rails = [c.args[0] for c in road.face.call_args_list]
        self.assertEqual(len(rails), 6)
        for i, ((x,d),(X,D)) in enumerate(zip(path,path[1:])):
            a,b = X-x,D-d
            for t, corners in enumerate(rails[2*i:2*i+2]):
                for j,(u,v,_) in enumerate(corners):
                    # Measure perpendicular to this run, even at a mitre.
                    lateral = (a*(v-d)-b*(u-x))/hypot(a,b)
                    edge = -.5 if j<2 else .5
                    self.assertAlmostEqual(lateral, bands[t][0]+edge*.089)
                if i:
                    prior = rails[2*i+t-2]
                    self.assertEqual((prior[1],prior[2]), (corners[0],corners[3]))
            start,end = wire.tube.call_args_list[i].args[:2]
            self.assertEqual(start, (x,d,5.294))
            self.assertEqual(end, offset(i+1,0,5.294))

    def test_two_contact_wires_follow_their_own_track(self):
        wire = Mock()
        path = [(12,0), (5,1), (0,-1)]
        centres = [-1.799,1.799]
        offset = tramway(Mock(),wire,path,[],centres,5.294,wire_radius=.024)
        for i,t in enumerate(centres):
            contact = offset(1,t,5.294)
            self.assertEqual(wire.tube.call_args_list[i].args[1],contact)
            self.assertEqual(wire.tube.call_args_list[i+2].args[0],contact)
            self.assertEqual(wire.tube.call_args_list[i].args[2],.024)
        # This bend straddles the angle discontinuity between +π and −π.
        self.assertGreater(offset(1,-1.799,0)[1],offset(1,1.799,0)[1])


if __name__ == '__main__':
    unittest.main()

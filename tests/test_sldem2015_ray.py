import math
import unittest

from lunar_terrain_core.sldem2015 import SLDEM2015_512
from lunar_terrain_core.sldem2015_ray import intersect_sldem2015_ray


class Sldem2015RayIntersectionTests(unittest.TestCase):
    def test_central_ray_hits_reference_sphere(self):
        hit = intersect_sldem2015_ray(
            (10000.0, 0.0, 0.0), (-1.0, 0.0, 0.0), lambda line, sample: 0.0,
            grid=SLDEM2015_512, minimum_radius_km=1737.0,
            maximum_radius_km=1738.0, latitude_type="planetocentric",
        )
        self.assertIsNotNone(hit)
        self.assertAlmostEqual(hit.radius_km, 1737.4, places=3)
        self.assertAlmostEqual(hit.point_body_fixed_km[0], 1737.4, places=3)
        self.assertAlmostEqual(hit.latitude_deg, 0.0, places=10)
        self.assertAlmostEqual(hit.longitude_deg_east, 0.0, places=10)

    def test_raw_sample_relief_moves_intersection_radially(self):
        hit = intersect_sldem2015_ray(
            (10000.0, 0.0, 0.0), (-1.0, 0.0, 0.0), lambda line, sample: 10.0,
            grid=SLDEM2015_512, minimum_radius_km=1737.0,
            maximum_radius_km=1738.0, latitude_type="planetocentric",
        )
        self.assertAlmostEqual(hit.radius_km, 1737.405, places=3)

    def test_grazing_ray_can_hit_relief_without_intersecting_minimum_sphere(self):
        impact = 1737.5
        origin_radius = 10000.0
        direction = (-math.sqrt(1.0 - (impact / origin_radius) ** 2), impact / origin_radius, 0.0)
        hit = intersect_sldem2015_ray(
            (origin_radius, 0.0, 0.0), direction, lambda line, sample: 1000.0,
            grid=SLDEM2015_512, minimum_radius_km=1737.0,
            maximum_radius_km=1738.0, latitude_type="planetographic",
        )
        self.assertIsNotNone(hit)
        self.assertAlmostEqual(hit.radius_km, 1737.9, places=3)
        self.assertGreater(hit.longitude_deg_east, 0.0)

    def test_ray_miss_returns_none(self):
        hit = intersect_sldem2015_ray(
            (10000.0, 0.0, 0.0), (1.0, 0.0, 0.0), lambda line, sample: 0.0,
            grid=SLDEM2015_512, minimum_radius_km=1737.0,
            maximum_radius_km=1738.0, latitude_type="planetocentric",
        )
        self.assertIsNone(hit)

    def test_no_data_on_candidate_ray_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "no-data"):
            intersect_sldem2015_ray(
                (10000.0, 0.0, 0.0), (-1.0, 0.0, 0.0), lambda line, sample: None,
                grid=SLDEM2015_512, minimum_radius_km=1737.0,
                maximum_radius_km=1738.0, latitude_type="planetocentric",
            )

    def test_invalid_bounds_and_latitude_type_fail(self):
        args = dict(
            camera_origin_body_fixed_km=(10000.0, 0.0, 0.0),
            ray_direction_body_fixed=(-1.0, 0.0, 0.0),
            raw_sample_at=lambda line, sample: 0.0,
            grid=SLDEM2015_512,
        )
        with self.assertRaises(ValueError):
            intersect_sldem2015_ray(**args, minimum_radius_km=1738.0, maximum_radius_km=1737.0, latitude_type="planetocentric")
        with self.assertRaises(ValueError):
            intersect_sldem2015_ray(**args, minimum_radius_km=1737.0, maximum_radius_km=1738.0, latitude_type="unknown")

    def test_ray_requires_camera_outside_surface_envelope(self):
        with self.assertRaises(ValueError):
            intersect_sldem2015_ray(
                (1700.0, 0.0, 0.0), (1.0, 0.0, 0.0), lambda line, sample: 0.0,
                grid=SLDEM2015_512, minimum_radius_km=1737.0,
                maximum_radius_km=1738.0, latitude_type="planetocentric",
            )


    def test_distant_observer_intersection_is_numerically_stable(self):
        hit = intersect_sldem2015_ray(
            (1.0e12, 0.0, 0.0), (-1.0, 0.0, 0.0), lambda line, sample: 0.0,
            grid=SLDEM2015_512, minimum_radius_km=1737.0,
            maximum_radius_km=1738.0, latitude_type="planetocentric",
        )
        self.assertIsNotNone(hit)
        self.assertAlmostEqual(hit.radius_km, 1737.4, places=3)
        self.assertAlmostEqual(hit.point_body_fixed_km[0], 1737.4, places=3)

if __name__ == "__main__":
    unittest.main()

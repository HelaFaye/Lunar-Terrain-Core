import math
import unittest

from lunar_terrain_core.sldem2015 import SLDEM2015_512, Sldem2015GridSpec


class Sldem2015GridTests(unittest.TestCase):
    def setUp(self):
        self.grid = SLDEM2015_512

    def test_product_label_constants(self):
        self.assertEqual(self.grid.line_count, 61440)
        self.assertEqual(self.grid.sample_count, 184320)
        self.assertEqual(self.grid.coordinate_system_name, "MEAN EARTH/POLAR AXIS OF DE421")
        self.assertEqual(self.grid.spice_frame_alias, "MOON_ME")
        self.assertEqual(self.grid.reference_radius_m, 1737400.0)
        self.assertEqual(self.grid.scaling_factor_m, 0.5)
        self.assertEqual(self.grid.no_data_value, -32768.0)

    def test_first_and_last_pixel_centres_are_half_pixel_inside_bounds(self):
        first = self.grid.pixel_to_selenographic(1, 1)
        last = self.grid.pixel_to_selenographic(61440, 184320)
        self.assertAlmostEqual(first.latitude_deg, 59.9990234375)
        self.assertAlmostEqual(first.longitude_deg_east, -179.9990234375)
        self.assertAlmostEqual(last.latitude_deg, -59.9990234375)
        self.assertAlmostEqual(last.longitude_deg_east, 179.9990234375)

    def test_inverse_projection_round_trip_for_fractional_control_points(self):
        for latitude, longitude in [
            (59.5, -179.5),
            (0.0, 0.0),
            (-22.125, 135.75),
            (59.999, 179.999),
        ]:
            line, sample = self.grid.selenographic_to_pixel(latitude, longitude)
            recovered = self.grid.pixel_to_selenographic(line, sample)
            self.assertAlmostEqual(recovered.latitude_deg, latitude, places=10)
            self.assertAlmostEqual(recovered.longitude_deg_east, longitude, places=10)

    def test_equator_and_prime_meridian_fall_between_pixel_centres(self):
        line, sample = self.grid.selenographic_to_pixel(0.0, 0.0)
        self.assertAlmostEqual(line, 30720.5)
        self.assertAlmostEqual(sample, 92160.5)

    def test_raw_sample_scaling_and_reference_radius(self):
        self.assertAlmostEqual(self.grid.raw_sample_to_radius_m(0), 1737400.0)
        self.assertAlmostEqual(self.grid.raw_sample_to_radius_m(10), 1737405.0)
        self.assertAlmostEqual(self.grid.raw_sample_to_radius_m(-10), 1737395.0)
        self.assertAlmostEqual(self.grid.raw_sample_to_elevation_m(10), 5.0)
        self.assertAlmostEqual(self.grid.raw_sample_to_elevation_m(-10), -5.0)

    def test_pds_no_data_sentinel_is_rejected_before_radius_conversion(self):
        with self.assertRaisesRegex(ValueError, "no-data sentinel"):
            self.grid.raw_sample_to_radius_m(-32768)

    def test_pixel_to_xyz_uses_explicit_latitude_type(self):
        with self.assertRaises(ValueError):
            self.grid.pixel_to_body_fixed_xyz_km(30720.5, 92160.5, 0, latitude_type="unspecified")
        xyz = self.grid.pixel_to_body_fixed_xyz_km(
            30720.5, 92160.5, 0, latitude_type="planetocentric"
        )
        self.assertAlmostEqual(xyz[0], 1737.4, places=5)
        self.assertAlmostEqual(xyz[1], 0.0, places=5)
        self.assertAlmostEqual(xyz[2], 0.0, places=5)

    def test_spherical_latitude_conventions_have_same_xyz(self):
        pc = self.grid.pixel_to_body_fixed_xyz_km(
            10000.25, 120000.75, 125, latitude_type="planetocentric"
        )
        pg = self.grid.pixel_to_body_fixed_xyz_km(
            10000.25, 120000.75, 125, latitude_type="planetographic"
        )
        for a, b in zip(pc, pg):
            self.assertAlmostEqual(a, b, places=12)

    def test_out_of_bounds_pixels_and_coordinates_fail(self):
        for line, sample in [(0.5, 1), (61440.5, 1), (1, 0.5), (1, 184320.5)]:
            with self.assertRaises(ValueError):
                self.grid.pixel_to_selenographic(line, sample)
        for lat, lon in [(60.01, 0), (-60.01, 0), (0, 180.01), (0, -180.01)]:
            with self.assertRaises(ValueError):
                self.grid.selenographic_to_pixel(lat, lon)

    def test_nonfinite_and_invalid_radius_samples_fail(self):
        with self.assertRaises(ValueError):
            self.grid.raw_sample_to_radius_m(float("nan"))
        with self.assertRaises(ValueError):
            Sldem2015GridSpec(reference_radius_m=1.0, scaling_factor_m=0.5).raw_sample_to_radius_m(-3.0)


if __name__ == "__main__":
    unittest.main()

import math
import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest

from lunar_terrain_core.spice_geometry import (
    ObserverSite,
    compute_topocentric_lunar_geometry,
)


class FakeSpice:
    def __init__(self):
        self.loaded = []
        self.unloaded = []
        self.fail_on = None

    def furnsh(self, path):
        self.loaded.append(path)

    def unload(self, path):
        self.unloaded.append(path)

    def str2et(self, text):
        self.time_text = text
        if self.fail_on == "str2et":
            raise RuntimeError("synthetic SPICE time failure")
        return 123456.0

    def bodvrd(self, body, item, count):
        if body == "EARTH":
            return 3, (6378.137, 6378.137, 6356.752314)
        return 3, (1737.4, 1737.4, 1735.97)

    def georec(self, lon, lat, alt, re, flattening):
        self.site_georec = (lon, lat, alt, re, flattening)
        return (re + alt, 0.0, 0.0)

    def pxform(self, source, target, et):
        return ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

    def spkezr(self, target, et, frame, correction, observer):
        if target == "EARTH":
            return ((-384400.0, 0.0, 0.0, 0.0, 0.0, 0.0), 1.0)
        return ((-149597870.7, 0.0, 0.0, 0.0, 0.0, 0.0), 1.0)

    def recgeo(self, xyz, re, flattening):
        return (math.pi, 0.0, abs(xyz[0]) - re)

    def tkvrsn(self, item):
        return "CSPICE_SYNTHETIC"


class ObserverSiteTests(unittest.TestCase):
    def test_rejects_invalid_coordinates(self):
        for site in (
            (91.0, 0.0, 0.0),
            (0.0, 181.0, 0.0),
            (0.0, 0.0, float("nan")),
        ):
            with self.assertRaises(ValueError):
                ObserverSite(*site)

    def test_rejects_naive_datetime(self):
        with tempfile.TemporaryDirectory() as directory:
            kernel = Path(directory) / "minimal.tls"
            kernel.write_text("synthetic kernel placeholder", encoding="utf-8")
            with self.assertRaises(ValueError):
                compute_topocentric_lunar_geometry(
                    datetime(2017, 3, 12, 18, 6),
                    ObserverSite(0.0, 0.0),
                    [kernel],
                    spice_module=FakeSpice(),
                )


class TopocentricGeometryTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.kernel = Path(self.tempdir.name) / "synthetic-kernel.tls"
        self.kernel.write_bytes(b"synthetic fixture; not a real SPICE kernel")
        self.spice = FakeSpice()

    def tearDown(self):
        self.tempdir.cleanup()

    def test_computes_and_records_topocentric_geometry(self):
        epoch = datetime(2017, 3, 12, 18, 6, tzinfo=timezone(timedelta(hours=1)))
        result = compute_topocentric_lunar_geometry(
            epoch, ObserverSite(0.0, 0.0, 120.0), [self.kernel],
            spice_module=self.spice,
        )
        self.assertEqual(result.utc_epoch, "2017-03-12T17:06:00.000000Z")
        self.assertEqual(result.et_seconds_j2000, 123456.0)
        self.assertEqual(result.observer_frame, "ITRF93")
        self.assertEqual(result.body_fixed_frame, "MOON_ME")
        self.assertEqual(result.longitude_convention, "east-minus180-180")
        self.assertAlmostEqual(result.sub_observer_longitude_deg, -180.0)
        self.assertAlmostEqual(result.topocentric_altitude_deg, 90.0)
        self.assertAlmostEqual(result.topocentric_azimuth_deg, 0.0)
        self.assertAlmostEqual(result.phase_angle_deg, 0.0)
        self.assertAlmostEqual(result.illuminated_fraction, 1.0)
        self.assertEqual(len(result.kernel_manifest_sha256), 64)
        self.assertEqual(self.spice.loaded, [str(self.kernel)])
        self.assertEqual(self.spice.unloaded, [str(self.kernel)])
        self.assertEqual(self.spice.time_text, "2017-03-12T17:06:00.000000 UTC")
        self.assertAlmostEqual(self.spice.site_georec[3], 6378.137)
        self.assertAlmostEqual(self.spice.site_georec[4], 1.0 / 298.257223563)

    def test_unloads_already_loaded_kernels_after_spice_error(self):
        second = Path(self.tempdir.name) / "second.tls"
        second.write_bytes(b"second synthetic fixture")
        self.spice.fail_on = "str2et"
        with self.assertRaisesRegex(RuntimeError, "synthetic SPICE time failure"):
            compute_topocentric_lunar_geometry(
                datetime(2018, 7, 27, 20, 0, tzinfo=timezone.utc),
                ObserverSite(36.0, 15.0),
                [self.kernel, second],
                spice_module=self.spice,
            )
        self.assertEqual(self.spice.unloaded, [str(second), str(self.kernel)])

    def test_requires_existing_explicit_kernel_files(self):
        with self.assertRaises(FileNotFoundError):
            compute_topocentric_lunar_geometry(
                datetime(2017, 3, 12, tzinfo=timezone.utc),
                ObserverSite(0.0, 0.0),
                [self.kernel.parent / "missing.tls"],
                spice_module=self.spice,
            )

    def test_rejects_triaxial_reference_radii(self):
        class TriaxialFake(FakeSpice):
            def bodvrd(self, body, item, count):
                if body == "MOON":
                    return 3, (1737.4, 1737.3, 1735.9)
                return super().bodvrd(body, item, count)
        with self.assertRaisesRegex(ValueError, "triaxial"):
            compute_topocentric_lunar_geometry(
                datetime(2017, 3, 12, tzinfo=timezone.utc),
                ObserverSite(0.0, 0.0),
                [self.kernel],
                spice_module=TriaxialFake(),
            )


class SpiceyPyRuntimeContractTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("spiceypy"), "optional SpiceyPy dependency not installed")
    def test_real_spiceypy_georec_recgeo_round_trip(self):
        import spiceypy

        longitude = math.radians(15.0)
        latitude = math.radians(36.65)
        height_km = 0.125
        equatorial_radius_km = 6378.137
        flattening = 1.0 / 298.257223563
        rectan = spiceypy.georec(
            longitude, latitude, height_km, equatorial_radius_km, flattening
        )
        recovered_lon, recovered_lat, recovered_height = spiceypy.recgeo(
            rectan, equatorial_radius_km, flattening
        )
        self.assertAlmostEqual(recovered_lon, longitude, places=12)
        self.assertAlmostEqual(recovered_lat, latitude, places=12)
        self.assertAlmostEqual(recovered_height, height_km, places=9)


if __name__ == "__main__":
    unittest.main()

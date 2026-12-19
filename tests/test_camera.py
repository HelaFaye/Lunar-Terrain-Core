import math
import unittest

from lunar_terrain_core.camera import (
    CameraIntrinsics, CameraPose, project_surface_point, ray_sphere_intersection,
)


class CameraProjectionTests(unittest.TestCase):
    def setUp(self):
        self.pose = CameraPose(
            camera_center_body_m=(0.0, 0.0, -10.0),
            body_to_camera=((1.0, 0.0, 0.0),
                            (0.0, 1.0, 0.0),
                            (0.0, 0.0, 1.0)),
        )
        self.intrinsics = CameraIntrinsics(100.0, 100.0, 50.0, 50.0)

    def test_central_pixel_intersects_near_sphere_surface(self):
        point = ray_sphere_intersection(
            (50.0, 50.0), self.pose, self.intrinsics, sphere_radius_m=1.0
        )
        self.assertAlmostEqual(point[0], 0.0)
        self.assertAlmostEqual(point[1], 0.0)
        self.assertAlmostEqual(point[2], -1.0)

    def test_project_then_intersect_round_trip(self):
        z = -math.sqrt(1.0 - 0.1 ** 2)
        point = (0.1, 0.0, z)
        pixel = project_surface_point(
            point, self.pose, self.intrinsics, surface_normal_body=point
        )
        recovered = ray_sphere_intersection(
            pixel, self.pose, self.intrinsics, sphere_radius_m=1.0
        )
        for actual, expected in zip(recovered, point):
            self.assertAlmostEqual(actual, expected, places=7)

    def test_projection_rejects_backface_and_behind_camera(self):
        with self.assertRaises(ValueError):
            project_surface_point((0.0, 0.0, 1.0), self.pose, self.intrinsics,
                                  surface_normal_body=(0.0, 0.0, 1.0))
        with self.assertRaises(ValueError):
            project_surface_point((0.0, 0.0, -11.0), self.pose, self.intrinsics)

    def test_invalid_intrinsics_and_rotation_fail(self):
        with self.assertRaises(ValueError):
            CameraIntrinsics(0.0, 100.0, 50.0, 50.0)
        with self.assertRaises(ValueError):
            CameraPose((0.0, 0.0, -10.0),
                       ((2.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)))

    def test_ray_miss_and_invalid_radius_fail(self):
        with self.assertRaises(ValueError):
            ray_sphere_intersection((1000.0, 1000.0), self.pose, self.intrinsics,
                                    sphere_radius_m=1.0)
        with self.assertRaises(ValueError):
            ray_sphere_intersection((50.0, 50.0), self.pose, self.intrinsics,
                                    sphere_radius_m=0.0)


    def test_distant_camera_ray_intersection_is_numerically_stable(self):
        distant_pose = CameraPose(
            camera_center_body_m=(1.0e12, 0.0, 0.0),
            body_to_camera=((0.0, -1.0, 0.0),
                            (0.0, 0.0, 1.0),
                            (-1.0, 0.0, 0.0)),
        )
        point = ray_sphere_intersection(
            (50.0, 50.0), distant_pose, self.intrinsics, sphere_radius_m=1737.4
        )
        self.assertAlmostEqual(point[0], 1737.4, places=3)
        self.assertAlmostEqual(point[1], 0.0, places=3)
        self.assertAlmostEqual(point[2], 0.0, places=3)

if __name__ == "__main__":
    unittest.main()

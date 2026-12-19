"""Camera projection primitives in a caller-supplied body-fixed frame."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

@dataclass(frozen=True)
class CameraIntrinsics:
    """Pinhole camera intrinsics in pixels; distortion is handled separately."""

    fx_px: float
    fy_px: float
    cx_px: float
    cy_px: float

    def __post_init__(self) -> None:
        values = (self.fx_px, self.fy_px, self.cx_px, self.cy_px)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("camera intrinsics must be finite")
        if self.fx_px <= 0 or self.fy_px <= 0:
            raise ValueError("focal lengths in pixels must be > 0")


@dataclass(frozen=True)
class CameraPose:
    """Camera pose expressed in one lunar body-fixed frame.

    camera_center_body_m is the camera position in body-fixed metres.
    body_to_camera is a proper rotation matrix mapping body-frame vectors
    into camera coordinates (x right, y down, z forward). Its provenance
    should be a SPICE/frame solution or a fitted pose, not an arbitrary guess.
    """

    camera_center_body_m: tuple[float, float, float]
    body_to_camera: tuple[tuple[float, float, float],
                          tuple[float, float, float],
                          tuple[float, float, float]]

    def __post_init__(self) -> None:
        _finite_vector(self.camera_center_body_m, 3, "camera centre")
        _validate_rotation(self.body_to_camera)


def project_surface_point(
    point_body_m: tuple[float, float, float],
    pose: CameraPose,
    intrinsics: CameraIntrinsics,
    *,
    surface_normal_body: tuple[float, float, float] | None = None,
) -> tuple[float, float]:
    """Project a body-fixed 3-D point into pixels using a pinhole camera.

    All 3-D positions use metres in the same body-fixed frame. The supplied
    pose must already include the observer/site geometry and camera attitude.
    This function does not compute ephemerides, lens distortion, refraction,
    terrain visibility or a DEM intersection.
    """
    _finite_vector(point_body_m, 3, "surface point")
    relative = tuple(point_body_m[i] - pose.camera_center_body_m[i] for i in range(3))
    camera_xyz = _mat_vec(pose.body_to_camera, relative)
    x_cam, y_cam, z_cam = camera_xyz
    if z_cam <= 0:
        raise ValueError("surface point is behind the camera")
    if surface_normal_body is not None:
        _finite_vector(surface_normal_body, 3, "surface normal")
        to_camera = tuple(pose.camera_center_body_m[i] - point_body_m[i] for i in range(3))
        if _dot(surface_normal_body, to_camera) <= 0:
            raise ValueError("surface point is not front-facing")
    return (
        intrinsics.fx_px * x_cam / z_cam + intrinsics.cx_px,
        intrinsics.fy_px * y_cam / z_cam + intrinsics.cy_px,
    )


def ray_sphere_intersection(
    pixel_xy: tuple[float, float],
    pose: CameraPose,
    intrinsics: CameraIntrinsics,
    *,
    sphere_radius_m: float,
    sphere_center_body_m: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> tuple[float, float, float]:
    """Intersect a pinhole pixel ray with a synthetic sphere.

    Returns the nearest positive intersection in the lunar body-fixed frame.
    This is an analytic test primitive, not a substitute for ray/DEM
    intersection against SLDEM2015, LOLA or a local stereo DTM.
    """
    _finite_vector(pixel_xy, 2, "pixel")
    _finite_vector(sphere_center_body_m, 3, "sphere centre")
    if not math.isfinite(sphere_radius_m) or sphere_radius_m <= 0:
        raise ValueError("sphere_radius_m must be finite and > 0")

    ray_camera = (
        (pixel_xy[0] - intrinsics.cx_px) / intrinsics.fx_px,
        (pixel_xy[1] - intrinsics.cy_px) / intrinsics.fy_px,
        1.0,
    )
    camera_to_body = _transpose(pose.body_to_camera)
    direction = _normalize(_mat_vec(camera_to_body, ray_camera))
    origin = pose.camera_center_body_m
    offset = tuple(origin[i] - sphere_center_body_m[i] for i in range(3))
    # Use closest approach and the cross-product impact parameter rather
    # than the expanded quadratic discriminant. The latter subtracts nearly
    # equal, very large values for distant observers and can erase the lunar
    # radius entirely through floating-point cancellation.
    closest_t = -_dot(offset, direction)
    impact_vector = _cross(offset, direction)
    half_chord_squared = sphere_radius_m * sphere_radius_m - _dot(impact_vector, impact_vector)
    if half_chord_squared < 0:
        raise ValueError("pixel ray does not intersect the sphere")
    half_chord = math.sqrt(max(0.0, half_chord_squared))
    distances = [t for t in (closest_t - half_chord, closest_t + half_chord) if t > 0]
    if not distances:
        raise ValueError("sphere intersections are behind the camera")
    distance = min(distances)
    return tuple(origin[i] + distance * direction[i] for i in range(3))


def _finite_vector(values: Sequence[float], length: int, label: str) -> None:
    if len(values) != length or not all(math.isfinite(value) for value in values):
        raise ValueError(f"{label} must contain {length} finite values")


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(a[i] * b[i] for i in range(len(a)))


def _cross(a: Sequence[float], b: Sequence[float]) -> tuple[float, float, float]:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _normalize(vector: Sequence[float]) -> tuple[float, ...]:
    magnitude = math.sqrt(_dot(vector, vector))
    if magnitude <= 0 or not math.isfinite(magnitude):
        raise ValueError("cannot normalize a zero or invalid vector")
    return tuple(value / magnitude for value in vector)


def _mat_vec(matrix: Sequence[Sequence[float]], vector: Sequence[float]) -> tuple[float, float, float]:
    return tuple(sum(matrix[row][col] * vector[col] for col in range(3)) for row in range(3))


def _transpose(matrix: Sequence[Sequence[float]]) -> tuple[tuple[float, float, float], ...]:
    return tuple(tuple(matrix[row][col] for row in range(3)) for col in range(3))


def _validate_rotation(matrix: Sequence[Sequence[float]]) -> None:
    if len(matrix) != 3 or any(len(row) != 3 for row in matrix):
        raise ValueError("body_to_camera must be a 3x3 matrix")
    if not all(math.isfinite(value) for row in matrix for value in row):
        raise ValueError("rotation matrix must be finite")
    for i in range(3):
        for j in range(3):
            dot = sum(matrix[i][k] * matrix[j][k] for k in range(3))
            expected = 1.0 if i == j else 0.0
            if abs(dot - expected) > 1e-6:
                raise ValueError("body_to_camera must be orthonormal")
    a, b, c = matrix
    determinant = (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )
    if abs(determinant - 1.0) > 1e-6:
        raise ValueError("body_to_camera must be a proper rotation (determinant +1)")

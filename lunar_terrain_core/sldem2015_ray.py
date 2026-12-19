"""Sparse ray intersection against a SLDEM2015 radial surface."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable, Sequence

from .sldem2015 import Sldem2015GridSpec

RawSampleAt = Callable[[float, float], float | None]


@dataclass(frozen=True)
class Sldem2015RayIntersection:
    distance_from_camera_km: float
    point_body_fixed_km: tuple[float, float, float]
    latitude_deg: float
    longitude_deg_east: float
    radius_km: float
    line_1based: float
    sample_1based: float
    radial_residual_km: float
    iterations: int
    latitude_type: str
    body_fixed_frame: str = "DE421_ME (NAIF MOON_ME aligned alias)"


def intersect_sldem2015_ray(
    camera_origin_body_fixed_km: Sequence[float],
    ray_direction_body_fixed: Sequence[float],
    raw_sample_at: RawSampleAt,
    *,
    grid: Sldem2015GridSpec,
    minimum_radius_km: float,
    maximum_radius_km: float,
    latitude_type: str,
    max_iterations: int = 64,
    radial_tolerance_km: float = 0.001,
    max_step_km: float = 25.0,
) -> Sldem2015RayIntersection | None:
    """Find the first near-side crossing of a sparse ray with radial DEM data.

    The sampler accepts fractional PDS line/sample coordinates and returns an
    interpolated raw stored value, or None for masked/no-data. It must not
    apply PDS scaling/offset. This routine applies the grid spec's scale once.

    The ray enters the maximum-radius sphere, advances toward closest approach
    with no more than a quarter pixel of central-angle motion per step, keeping longitude increments below half a pixel over the product's ±60° latitude coverage, then uses
    bisection on the first positive-to-nonpositive radial residual. Valid
    minimum/maximum radii must bound every valid DEM sample.

    This reference marcher is intended for sparse landmark/control rays. A
    production full-frame renderer should use a mesh/BVH or hierarchical DEM
    traversal instead.
    """
    origin = _finite_vector(camera_origin_body_fixed_km, 3, "camera origin")
    direction = _normalize(_finite_vector(ray_direction_body_fixed, 3, "ray direction"))
    if not callable(raw_sample_at):
        raise ValueError("raw_sample_at must be callable")
    if not all(math.isfinite(v) for v in (minimum_radius_km, maximum_radius_km)):
        raise ValueError("radius bounds must be finite")
    if minimum_radius_km <= 0 or maximum_radius_km <= minimum_radius_km:
        raise ValueError("radius bounds must satisfy 0 < minimum < maximum")
    if latitude_type not in {"planetocentric", "planetographic"}:
        raise ValueError("latitude_type must be explicitly planetocentric or planetographic")
    if not isinstance(max_iterations, int) or max_iterations <= 0:
        raise ValueError("max_iterations must be a positive integer")
    if not math.isfinite(radial_tolerance_km) or radial_tolerance_km <= 0:
        raise ValueError("radial_tolerance_km must be finite and positive")
    if not math.isfinite(max_step_km) or max_step_km <= 0:
        raise ValueError("max_step_km must be finite and positive")
    if _norm(origin) <= maximum_radius_km:
        raise ValueError("camera origin must be outside the maximum DEM radius")

    outer_entry = _near_sphere_intersection(origin, direction, maximum_radius_km)
    if outer_entry is None:
        return None
    closest_t = -_dot(origin, direction)
    if closest_t <= outer_entry:
        return None

    def evaluate(distance: float):
        point = tuple(origin[i] + distance * direction[i] for i in range(3))
        radius = _norm(point)
        latitude = math.degrees(math.atan2(point[2], math.hypot(point[0], point[1])))
        longitude = math.degrees(math.atan2(point[1], point[0]))
        line, sample = grid.selenographic_to_pixel(latitude, longitude)
        raw = raw_sample_at(line, sample)
        if raw is None:
            raise ValueError("DEM sampler returned no-data on the candidate ray")
        surface_radius = grid.raw_sample_to_radius_m(raw) / 1000.0
        return radius - surface_radius, point, radius, latitude, longitude, line, sample

    low_t = outer_entry
    low = evaluate(low_t)
    if low[0] < -radial_tolerance_km:
        raise ValueError("maximum_radius_km does not bound the sampled DEM surface")
    if abs(low[0]) <= radial_tolerance_km:
        return _make_result(low_t, low, 0, latitude_type)

    current_t, current = low_t, low
    impact_parameter = _norm(_cross(origin, direction))
    quarter_pixel_angle = math.radians(0.25 / grid.map_resolution_px_per_degree)

    while current_t < closest_t:
        if impact_parameter <= 1e-12:
            step = max_step_km
        else:
            angular_rate = impact_parameter / (current[2] * current[2])
            step = min(max_step_km, quarter_pixel_angle / angular_rate)
        next_t = min(closest_t, current_t + max(step, 1e-6))
        next_value = evaluate(next_t)

        if next_value[0] <= 0.0:
            high_t = next_t
            for iteration in range(1, max_iterations + 1):
                mid_t = (low_t + high_t) / 2.0
                mid = evaluate(mid_t)
                if abs(mid[0]) <= radial_tolerance_km or high_t - low_t <= radial_tolerance_km:
                    return _make_result(mid_t, mid, iteration, latitude_type)
                if mid[0] > 0:
                    low_t = mid_t
                else:
                    high_t = mid_t
            final_t = (low_t + high_t) / 2.0
            return _make_result(final_t, evaluate(final_t), max_iterations, latitude_type)

        low_t = next_t
        current_t, current = next_t, next_value

    if current[2] <= minimum_radius_km + radial_tolerance_km:
        raise ValueError("ray passed inside minimum_radius_km without finding a surface crossing; check DEM bounds/sampler")
    return None


def _make_result(distance: float, value: tuple, iterations: int, latitude_type: str) -> Sldem2015RayIntersection:
    residual, point, radius, latitude, longitude, line, sample = value
    return Sldem2015RayIntersection(
        distance_from_camera_km=distance,
        point_body_fixed_km=point,
        latitude_deg=latitude,
        longitude_deg_east=longitude,
        radius_km=radius,
        line_1based=line,
        sample_1based=sample,
        radial_residual_km=residual,
        iterations=iterations,
        latitude_type=latitude_type,
    )


def _near_sphere_intersection(origin: Sequence[float], direction: Sequence[float], radius: float) -> float | None:
    # The closest-approach form avoids cancellation in b*b - 4*c for
    # observer distances many orders of magnitude larger than lunar radius.
    closest_t = -_dot(origin, direction)
    impact_vector = _cross(origin, direction)
    half_chord_squared = radius * radius - _dot(impact_vector, impact_vector)
    if half_chord_squared < 0:
        return None
    half_chord = math.sqrt(max(0.0, half_chord_squared))
    roots = [value for value in (closest_t - half_chord, closest_t + half_chord) if value > 0]
    return min(roots) if roots else None


def _finite_vector(values: Sequence[float], length: int, label: str) -> tuple[float, ...]:
    if len(values) != length:
        raise ValueError(f"{label} must contain {length} values")
    result = tuple(float(value) for value in values)
    if not all(math.isfinite(value) for value in result):
        raise ValueError(f"{label} must contain finite values")
    return result


def _normalize(vector: Sequence[float]) -> tuple[float, ...]:
    magnitude = _norm(vector)
    if magnitude <= 0:
        raise ValueError("cannot normalize a zero vector")
    return tuple(value / magnitude for value in vector)


def _dot(first: Sequence[float], second: Sequence[float]) -> float:
    return sum(first[i] * second[i] for i in range(3))


def _cross(first: Sequence[float], second: Sequence[float]) -> tuple[float, float, float]:
    return (
        first[1] * second[2] - first[2] * second[1],
        first[2] * second[0] - first[0] * second[2],
        first[0] * second[1] - first[1] * second[0],
    )


def _norm(vector: Sequence[float]) -> float:
    return math.sqrt(_dot(vector, vector))

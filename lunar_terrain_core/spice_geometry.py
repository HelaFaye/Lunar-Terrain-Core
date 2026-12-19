"""Reproducible topocentric observer geometry using NAIF SPICE.

This module computes the observer site position in a selected lunar
body-fixed frame. It deliberately does not estimate camera attitude,
register image landmarks, model atmospheric refraction, or ray-cast a DEM.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Sequence


_WGS84_EQUATORIAL_RADIUS_KM = 6378.137
_WGS84_FLATTENING = 1.0 / 298.257223563


@dataclass(frozen=True)
class ObserverSite:
    """WGS84 geodetic observer site; longitude is east-positive degrees."""

    latitude_deg: float
    longitude_deg: float
    ellipsoidal_height_m: float = 0.0

    def __post_init__(self) -> None:
        if not math.isfinite(self.latitude_deg) or not -90.0 <= self.latitude_deg <= 90.0:
            raise ValueError("latitude_deg must be finite and within [-90, 90]")
        if not math.isfinite(self.longitude_deg) or not -180.0 <= self.longitude_deg <= 180.0:
            raise ValueError("longitude_deg must be finite and within [-180, 180]")
        if not math.isfinite(self.ellipsoidal_height_m):
            raise ValueError("ellipsoidal_height_m must be finite")


@dataclass(frozen=True)
class TopocentricLunarGeometry:
    """Computed geometric quantities with explicit frame and kernel provenance."""

    utc_epoch: str
    et_seconds_j2000: float
    observer_frame: str
    body_fixed_frame: str
    latitude_convention: str
    longitude_convention: str
    observer_moon_fixed_km: tuple[float, float, float]
    sub_observer_latitude_deg: float
    sub_observer_longitude_deg: float
    sub_observer_altitude_km: float
    topocentric_altitude_deg: float
    topocentric_azimuth_deg: float
    observer_moon_range_km: float
    phase_angle_deg: float
    illuminated_fraction: float
    spice_toolkit_version: str
    kernel_files: tuple[str, ...]
    kernel_sha256: tuple[str, ...]
    kernel_manifest_sha256: str


def compute_topocentric_lunar_geometry(
    epoch: datetime,
    site: ObserverSite,
    kernel_paths: Sequence[str | Path],
    *,
    earth_fixed_frame: str = "ITRF93",
    moon_fixed_frame: str = "MOON_ME",
    spice_module: Any | None = None,
) -> TopocentricLunarGeometry:
    """Compute a terrestrial site's geometric view of the Moon at one epoch.

    The supplied kernels must include a leap-seconds kernel, an Earth/Moon/Sun
    ephemeris SPK covering the epoch, and a PCK defining Earth/Moon radii and
    the requested body-fixed frames. Kernel order is preserved because SPICE
    gives later-loaded competing kernels priority.

    Distances are km inside SPICE and in the returned observer vector.
    Site height is accepted in metres and converted to km. The returned
    sub-observer coordinates are planetographic (ellipsoid-based), east-positive
    longitude in [-180, 180). Altitude/azimuth are geometric (no refraction).

    spice_module is an injection seam for deterministic tests. Production use
    lazily imports SpiceyPy. Existing SPICE kernel-pool contents are not cleared;
    only kernels loaded by this function are unloaded in reverse order.
    """
    if not isinstance(epoch, datetime) or epoch.tzinfo is None or epoch.utcoffset() is None:
        raise ValueError("epoch must be a timezone-aware datetime")
    if not earth_fixed_frame.strip() or not moon_fixed_frame.strip():
        raise ValueError("frame names must be non-empty")
    paths = tuple(Path(item).expanduser() for item in kernel_paths)
    if not paths:
        raise ValueError("at least one explicit SPICE kernel file is required")
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(f"SPICE kernel does not exist: {path}")

    if spice_module is None:
        try:
            import spiceypy as spice_module  # type: ignore[no-redef]
        except ImportError as exc:
            raise RuntimeError(
                "SpiceyPy is required for SPICE geometry; install the optional spice dependency"
            ) from exc

    utc = epoch.astimezone(timezone.utc)
    utc_text = utc.strftime("%Y-%m-%dT%H:%M:%S.%f UTC")
    hashes = tuple(_sha256_file(path) for path in paths)
    manifest = [
        {"load_order": index, "file": path.name, "sha256": digest}
        for index, (path, digest) in enumerate(zip(paths, hashes))
    ]
    manifest_sha = hashlib.sha256(
        json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    loaded: list[str] = []
    try:
        for path in paths:
            spice_module.furnsh(str(path))
            loaded.append(str(path))

        et = float(spice_module.str2et(utc_text))
        moon_radii = _body_radii(spice_module, "MOON")
        moon_re, moon_flattening = _spheroid(moon_radii, "Moon")

        site_earth_km = _vector(
            spice_module.georec(
                math.radians(site.longitude_deg),
                math.radians(site.latitude_deg),
                site.ellipsoidal_height_m / 1000.0,
                _WGS84_EQUATORIAL_RADIUS_KM,
                _WGS84_FLATTENING,
            ),
            3,
            "Earth-fixed site vector",
        )
        earth_to_j2000 = spice_module.pxform(earth_fixed_frame, "J2000", et)
        site_j2000_km = _mat_vec(earth_to_j2000, site_earth_km)

        earth_state, _ = spice_module.spkezr("EARTH", et, "J2000", "NONE", "MOON")
        earth_from_moon_j2000_km = _vector(earth_state[:3], 3, "Earth relative to Moon")
        observer_from_moon_j2000_km = tuple(
            earth_from_moon_j2000_km[i] + site_j2000_km[i] for i in range(3)
        )

        j2000_to_moon = spice_module.pxform("J2000", moon_fixed_frame, et)
        observer_moon_fixed_km = _mat_vec(j2000_to_moon, observer_from_moon_j2000_km)
        sub_lon, sub_lat, sub_alt = spice_module.recgeo(
            observer_moon_fixed_km, moon_re, moon_flattening
        )
        sub_lon_deg = (math.degrees(float(sub_lon)) + 180.0) % 360.0 - 180.0
        sub_lat_deg = math.degrees(float(sub_lat))
        sub_alt_km = float(sub_alt)

        observer_to_moon_j2000_km = tuple(-value for value in observer_from_moon_j2000_km)
        j2000_to_earth = spice_module.pxform("J2000", earth_fixed_frame, et)
        observer_to_moon_earth_km = _mat_vec(j2000_to_earth, observer_to_moon_j2000_km)
        altitude_deg, azimuth_deg = _alt_az(
            observer_to_moon_earth_km,
            math.radians(site.latitude_deg),
            math.radians(site.longitude_deg),
        )

        sun_state, _ = spice_module.spkezr("SUN", et, "J2000", "NONE", "MOON")
        moon_to_sun_km = _vector(sun_state[:3], 3, "Sun relative to Moon")
        phase_deg = _angle_degrees(observer_from_moon_j2000_km, moon_to_sun_km)
        illuminated = (1.0 + math.cos(math.radians(phase_deg))) / 2.0

        return TopocentricLunarGeometry(
            utc_epoch=utc.isoformat(timespec="microseconds").replace("+00:00", "Z"),
            et_seconds_j2000=et,
            observer_frame=earth_fixed_frame,
            body_fixed_frame=moon_fixed_frame,
            latitude_convention="planetographic",
            longitude_convention="east-minus180-180",
            observer_moon_fixed_km=observer_moon_fixed_km,
            sub_observer_latitude_deg=sub_lat_deg,
            sub_observer_longitude_deg=sub_lon_deg,
            sub_observer_altitude_km=sub_alt_km,
            topocentric_altitude_deg=altitude_deg,
            topocentric_azimuth_deg=azimuth_deg,
            observer_moon_range_km=_norm(observer_from_moon_j2000_km),
            phase_angle_deg=phase_deg,
            illuminated_fraction=illuminated,
            spice_toolkit_version=str(spice_module.tkvrsn("TOOLKIT")),
            kernel_files=tuple(path.name for path in paths),
            kernel_sha256=hashes,
            kernel_manifest_sha256=manifest_sha,
        )
    finally:
        for loaded_path in reversed(loaded):
            spice_module.unload(loaded_path)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _body_radii(spice: Any, body: str) -> tuple[float, float, float]:
    _, radii = spice.bodvrd(body, "RADII", 3)
    return _vector(radii, 3, f"{body} radii")


def _spheroid(radii: Sequence[float], body: str) -> tuple[float, float]:
    a, b, c = radii
    if not math.isclose(a, b, rel_tol=0.0, abs_tol=1e-8):
        raise ValueError(f"{body} reference radii are triaxial; geodetic spheroid conversion is invalid")
    if a <= 0 or c <= 0 or c > a:
        raise ValueError(f"{body} reference radii are invalid")
    return a, (a - c) / a


def _vector(values: Sequence[float], length: int, label: str) -> tuple[float, ...]:
    if len(values) != length:
        raise ValueError(f"{label} must contain {length} values")
    result = tuple(float(value) for value in values)
    if not all(math.isfinite(value) for value in result):
        raise ValueError(f"{label} must contain finite values")
    return result


def _mat_vec(matrix: Sequence[Sequence[float]], vector: Sequence[float]) -> tuple[float, float, float]:
    return tuple(
        sum(float(matrix[row][col]) * vector[col] for col in range(3))
        for row in range(3)
    )


def _dot(first: Sequence[float], second: Sequence[float]) -> float:
    return sum(first[index] * second[index] for index in range(3))


def _norm(vector: Sequence[float]) -> float:
    return math.sqrt(_dot(vector, vector))


def _angle_degrees(first: Sequence[float], second: Sequence[float]) -> float:
    denominator = _norm(first) * _norm(second)
    if denominator <= 0:
        raise ValueError("cannot compute angle for a zero vector")
    cosine = max(-1.0, min(1.0, _dot(first, second) / denominator))
    return math.degrees(math.acos(cosine))


def _alt_az(
    direction_ecef: Sequence[float],
    latitude_rad: float,
    longitude_rad: float,
) -> tuple[float, float]:
    """Geometric altitude and north-through-east azimuth from local ENU."""
    east = (-math.sin(longitude_rad), math.cos(longitude_rad), 0.0)
    north = (
        -math.sin(latitude_rad) * math.cos(longitude_rad),
        -math.sin(latitude_rad) * math.sin(longitude_rad),
        math.cos(latitude_rad),
    )
    up = (
        math.cos(latitude_rad) * math.cos(longitude_rad),
        math.cos(latitude_rad) * math.sin(longitude_rad),
        math.sin(latitude_rad),
    )
    e, n, u = _dot(direction_ecef, east), _dot(direction_ecef, north), _dot(direction_ecef, up)
    altitude = math.degrees(math.atan2(u, math.hypot(e, n)))
    azimuth = math.degrees(math.atan2(e, n)) % 360.0
    return altitude, azimuth

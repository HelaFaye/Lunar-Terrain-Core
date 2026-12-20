"""PDS-label-driven grid and radius mapping for SLDEM2015 128/512 ppd products.

No raster file is opened here. Constants are transcribed from the respective
official 128- and 512-ppd PDS3 product labels.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class SelenographicCoordinate:
    """A pixel-centre coordinate in the product's declared DE421 ME frame.

    The inspected PDS3 label does not state whether latitude is
    planetocentric or planetographic. Keep that convention unresolved in this
    record rather than silently assigning one.
    """

    line_1based: float
    sample_1based: float
    latitude_deg: float
    longitude_deg_east: float
    latitude_type: str = "unspecified-by-product-label"
    body_fixed_frame: str = "DE421_ME"


@dataclass(frozen=True)
class Sldem2015GridSpec:
    """Map/radius constants from the SLDEM2015 512 ppd global PDS3 label."""

    line_count: int = 61440
    sample_count: int = 184320
    line_first_pixel: int = 1
    sample_first_pixel: int = 1
    line_projection_offset: float = 30719.5
    sample_projection_offset: float = 92159.5
    map_resolution_px_per_degree: float = 512.0
    minimum_latitude_deg: float = -60.0
    maximum_latitude_deg: float = 60.0
    westernmost_longitude_deg: float = -180.0
    easternmost_longitude_deg: float = 180.0
    reference_radius_m: float = 1_737_400.0
    scaling_factor_m: float = 0.5
    no_data_value: float = -32768.0
    coordinate_system_name: str = "MEAN EARTH/POLAR AXIS OF DE421"
    spice_frame_alias: str = "MOON_ME"

    def __post_init__(self) -> None:
        if self.line_count <= 0 or self.sample_count <= 0:
            raise ValueError("grid dimensions must be positive")
        if self.map_resolution_px_per_degree <= 0 or not math.isfinite(self.map_resolution_px_per_degree):
            raise ValueError("map resolution must be finite and positive")
        if not math.isfinite(self.reference_radius_m) or self.reference_radius_m <= 0:
            raise ValueError("reference radius must be finite and positive")
        if not math.isfinite(self.scaling_factor_m) or self.scaling_factor_m <= 0:
            raise ValueError("scaling factor must be finite and positive")
        if not math.isfinite(self.no_data_value):
            raise ValueError("no-data value must be finite")

    def pixel_to_selenographic(
        self,
        line_1based: float,
        sample_1based: float,
    ) -> SelenographicCoordinate:
        """Convert PDS 1-based pixel-centre line/sample to lat/lon.

        The first/last pixel centres lie half a pixel inside the product's
        geographic bounds. Fractional line/sample values are accepted for
        sub-pixel image-control points.
        """
        _finite(line_1based, "line")
        _finite(sample_1based, "sample")
        if not self.line_first_pixel <= line_1based <= self.line_first_pixel + self.line_count - 1:
            raise ValueError("line is outside the SLDEM2015 product")
        if not self.sample_first_pixel <= sample_1based <= self.sample_first_pixel + self.sample_count - 1:
            raise ValueError("sample is outside the SLDEM2015 product")

        latitude = (
            self.line_projection_offset
            - (line_1based - self.line_first_pixel)
        ) / self.map_resolution_px_per_degree
        longitude = (
            sample_1based
            - self.sample_first_pixel
            - self.sample_projection_offset
        ) / self.map_resolution_px_per_degree
        return SelenographicCoordinate(
            line_1based=float(line_1based),
            sample_1based=float(sample_1based),
            latitude_deg=latitude,
            longitude_deg_east=longitude,
        )

    def selenographic_to_pixel(
        self,
        latitude_deg: float,
        longitude_deg_east: float,
    ) -> tuple[float, float]:
        """Convert east-positive lat/lon to fractional PDS 1-based line/sample.

        Geographic bounds map to half-pixel product edges (0.5 and N+0.5);
        pixel-centre bounds map to 1..N.
        """
        _finite(latitude_deg, "latitude")
        _finite(longitude_deg_east, "longitude")
        if not self.minimum_latitude_deg <= latitude_deg <= self.maximum_latitude_deg:
            raise ValueError("latitude is outside SLDEM2015 coverage")
        if not self.westernmost_longitude_deg <= longitude_deg_east <= self.easternmost_longitude_deg:
            raise ValueError("longitude is outside SLDEM2015 coverage")

        line = (
            self.line_first_pixel
            + self.line_projection_offset
            - latitude_deg * self.map_resolution_px_per_degree
        )
        sample = (
            self.sample_first_pixel
            + self.sample_projection_offset
            + longitude_deg_east * self.map_resolution_px_per_degree
        )
        return line, sample

    def pixel_block_in_finer_grid(
        self,
        line_1based: int,
        sample_1based: int,
        finer: "Sldem2015GridSpec",
    ) -> tuple[int, int, int, int]:
        """Return the inclusive finer-grid block covering one coarse pixel.

        The grids must share geographic bounds and have an integer
        resolution ratio with matching dimensions. The result is
        (first_line, last_line, first_sample, last_sample), in 1-based
        PDS coordinates. This establishes footprint registration only; it
        does not assert that source elevations are block averages.
        """
        if not isinstance(line_1based, int) or not isinstance(sample_1based, int):
            raise ValueError("coarse pixel indices must be integers")
        if not self.line_first_pixel <= line_1based <= self.line_first_pixel + self.line_count - 1:
            raise ValueError("line is outside the coarse SLDEM2015 product")
        if not self.sample_first_pixel <= sample_1based <= self.sample_first_pixel + self.sample_count - 1:
            raise ValueError("sample is outside the coarse SLDEM2015 product")
        if (
            self.minimum_latitude_deg != finer.minimum_latitude_deg
            or self.maximum_latitude_deg != finer.maximum_latitude_deg
            or self.westernmost_longitude_deg != finer.westernmost_longitude_deg
            or self.easternmost_longitude_deg != finer.easternmost_longitude_deg
        ):
            raise ValueError("coarse and fine grids must have identical geographic bounds")
        ratio = finer.map_resolution_px_per_degree / self.map_resolution_px_per_degree
        if not math.isfinite(ratio) or ratio < 1 or not ratio.is_integer():
            raise ValueError("fine-grid resolution must be an integer multiple of coarse resolution")
        ratio = int(ratio)
        if finer.line_count != self.line_count * ratio or finer.sample_count != self.sample_count * ratio:
            raise ValueError("grid dimensions do not match the declared resolution ratio")

        first_line = finer.line_first_pixel + (line_1based - self.line_first_pixel) * ratio
        first_sample = finer.sample_first_pixel + (sample_1based - self.sample_first_pixel) * ratio
        return first_line, first_line + ratio - 1, first_sample, first_sample + ratio - 1

    def raw_sample_to_radius_m(self, raw_sample: float) -> float:
        """Apply PDS3 raw*scale+offset; caller must mask no-data/invalid codes first."""
        _finite(raw_sample, "raw sample")
        if raw_sample == self.no_data_value:
            raise ValueError("raw sample is the SLDEM2015 no-data sentinel")
        radius = self.reference_radius_m + raw_sample * self.scaling_factor_m
        if radius <= 0:
            raise ValueError("scaled lunar radius must be positive")
        return radius

    def raw_sample_to_elevation_m(self, raw_sample: float) -> float:
        """Return radial height relative to the label's 1737.4 km sphere."""
        return self.raw_sample_to_radius_m(raw_sample) - self.reference_radius_m

    def pixel_to_body_fixed_xyz_km(
        self,
        line_1based: float,
        sample_1based: float,
        raw_sample: float,
        *,
        latitude_type: str,
    ) -> tuple[float, float, float]:
        """Convert one raw radius sample to spherical XYZ in the DE421 ME frame.

        latitude_type is mandatory provenance. The product label does not
        specify it. Since this product's reference radii are spherical
        (a=b=c=1737.4 km), planetocentric and planetographic angles yield the
        same XYZ for this spherical conversion; the caller must still record
        which convention the product documentation ultimately establishes.
        """
        if latitude_type not in {"planetocentric", "planetographic"}:
            raise ValueError("latitude_type must be explicitly planetocentric or planetographic")
        coordinate = self.pixel_to_selenographic(line_1based, sample_1based)
        radius_km = self.raw_sample_to_radius_m(raw_sample) / 1000.0
        latitude = math.radians(coordinate.latitude_deg)
        longitude = math.radians(coordinate.longitude_deg_east)
        cos_latitude = math.cos(latitude)
        return (
            radius_km * cos_latitude * math.cos(longitude),
            radius_km * cos_latitude * math.sin(longitude),
            radius_km * math.sin(latitude),
        )


SLDEM2015_128 = Sldem2015GridSpec(
    line_count=15360,
    sample_count=46080,
    line_projection_offset=7679.5,
    sample_projection_offset=23039.5,
    map_resolution_px_per_degree=128.0,
)

SLDEM2015_512 = Sldem2015GridSpec()


def _finite(value: float, label: str) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{label} must be finite")

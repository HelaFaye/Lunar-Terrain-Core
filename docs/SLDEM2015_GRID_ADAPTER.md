# SLDEM2015 512 ppd grid adapter

**Status:** PDS-label-driven coordinate/radius adapter; no raster downloaded or decoded.

Source: [SLDEM2015 512 ppd PDS3 label](https://imbrium.mit.edu/DATA/SLDEM2015/GLOBAL/JP2/SLDEM2015_512_60S_60N_000_360_JP2.LBL).

The inspected label declares 61,440 lines × 184,320 samples; simple cylindrical projection at 512 pixels/degree; line/sample offsets 30,719.5 / 92,159.5; 1-based pixels; east-positive longitude −180° to +180°; latitude coverage ±60°; frame `MEAN EARTH/POLAR AXIS OF DE421`; spherical 1,737.4 km reference radii; and `physical_m = raw_sample * 0.5 + 1,737,400`.

The label does **not** identify latitude as planetocentric or planetographic. This remains unresolved and must not be silently inferred. Because the reference surface is spherical, either convention produces identical spherical XYZ here, but provenance must retain the ambiguity.

## Pixel-centre equations

```text
latitude_deg = (30719.5 - (line_1based - 1)) / 512
longitude_deg_east = (sample_1based - 1 - 92159.5) / 512
line_1based = 1 + 30719.5 - latitude_deg * 512
sample_1based = 1 + 92159.5 + longitude_deg_east * 512
```

The first/last pixel centres are half a pixel inside the geographic bounds. Equator and prime meridian lie between pixel centres at line 30,720.5 and sample 92,160.5.

## Radius and decoder contract

The inspected auxiliary XML declares `-32768` as the elevation band no-data value. The adapter rejects that exact raw sentinel before applying the scale/offset; a raster reader must also mask any additional PDS special values before interpolation. Never interpolate across invalid samples or pass a no-data sentinel to the radial ray marcher.

```text
radius_m = raw_sample * 0.5 + 1,737,400
radial_height_m = raw_sample * 0.5
```

Do not apply scaling twice. The raster reader must mask PDS core-null, invalid, saturated, and other special values before conversion. No decoder, interpolation, or quality mask is included or validated.

Nine synthetic known-answer tests cover constants, pixel geometry, inverse mapping, scale/offset, and spherical XYZ only.

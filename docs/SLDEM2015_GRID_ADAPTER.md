# SLDEM2015 128/512 ppd grid adapter

**Status:** PDS-label-driven coordinate/radius adapter for the inspected official 128- and 512-ppd products. Both source bundles passed integrity checks and bounded 8×8 decoding in their manual workflows; no full-raster decode or terrain-accuracy qualification has been performed.

Sources: [SLDEM2015 128 ppd PDS3 label](https://imbrium.mit.edu/DATA/SLDEM2015/GLOBAL/JP2/SLDEM2015_128_60S_60N_000_360_JP2.LBL) and [512 ppd PDS3 label](https://imbrium.mit.edu/DATA/SLDEM2015/GLOBAL/JP2/SLDEM2015_512_60S_60N_000_360_JP2.LBL).

Both inspected labels declare simple cylindrical projection, 1-based pixel centres, east-positive longitude −180° to +180°, latitude coverage ±60°, frame `MEAN EARTH/POLAR AXIS OF DE421`, spherical 1,737.4 km reference radii, scale 0.5 m, and radius offset 1,737,400 m. The 128-ppd raster is 15,360 × 46,080 with line/sample offsets 7,679.5 / 23,039.5; the 512-ppd raster is 61,440 × 184,320 with offsets 30,719.5 / 92,159.5. Both use `radius_m = raw_sample * 0.5 + 1,737,400` and the inspected AUX XML declares `-32768` no-data.

The label does **not** identify latitude as planetocentric or planetographic. This remains unresolved and must not be silently inferred. Because the reference surface is spherical, either convention produces identical spherical XYZ here, but provenance must retain the ambiguity.

## Pixel-centre equations

```text
latitude_deg = (30719.5 - (line_1based - 1)) / 512
longitude_deg_east = (sample_1based - 1 - 92159.5) / 512
line_1based = 1 + 30719.5 - latitude_deg * 512
sample_1based = 1 + 92159.5 + longitude_deg_east * 512
```

The first/last pixel centres are half a pixel inside the geographic bounds. Equator and prime meridian lie between pixel centres at line 30,720.5 and sample 92,160.5.

## Cross-resolution pixel registration

The 128-ppd and 512-ppd grids have identical geographic bounds and an exact 4:1 linear resolution ratio. Each 128-ppd pixel footprint therefore corresponds to a 4 × 4 block of 512-ppd pixel footprints. `Sldem2015GridSpec.pixel_block_in_finer_grid()` returns that inclusive 1-based block after checking bounds, integer resolution ratio, and dimensions. Unit tests verify corner, interior, and opposite-edge mappings by comparing the coarse pixel centre with the mean of the four fine-block corner-centre coordinates.

This is a **grid-footprint registration test**, not an elevation-equivalence test. It does not establish that a 128-ppd source sample is the arithmetic mean of the corresponding 16 512-ppd source samples; the two source products may use different resampling or production procedures. Actual source-value differences and their spatial distribution remain to be measured using bounded windows from both cached rasters.

## Radius and decoder contract

The inspected auxiliary XML declares `-32768` as the elevation band no-data value. The adapter rejects that exact raw sentinel before applying the scale/offset; a raster reader must also mask any additional PDS special values before interpolation. Never interpolate across invalid samples or pass a no-data sentinel to the radial ray marcher.

```text
radius_m = raw_sample * 0.5 + 1,737,400
radial_height_m = raw_sample * 0.5
```

Do not apply scaling twice. The raster reader must mask PDS core-null, invalid, saturated, and other special values before conversion. No decoder, interpolation, or quality mask is included or validated.

Synthetic known-answer tests cover both resolutions, pixel geometry, inverse mapping, scale/offset, cross-resolution footprint mapping, and spherical XYZ. They do not qualify real terrain elevations or intersections.

# Lunar Terrain Core

Reusable, data-only geometry primitives for lunar observer, camera, and terrain-coordinate work.

**Status:** early engineering toolkit. Tests are synthetic. No lunar photograph has been registered, no terrain raster has been decoded, and no real SPICE kernel set has been exercised.

## Included

- Validated pinhole-camera intrinsics and body-fixed camera pose.
- 3-D point projection and analytic ray/sphere intersection for synthetic fixtures.
- Optional NAIF SPICE topocentric observer geometry using explicit local kernels.
- Label-driven adapter for the SLDEM2015 512 pixels/degree grid and radial sample scale.
- Sparse ray marcher for a caller-supplied SLDEM2015 raw-sample interpolator.

## Excluded

No photographs, EXIF, image registration, feature matching, camera pose estimation, lens calibration, DEM/JP2 downloads, raster decoder, PDS masks, product workflows, manufacturing geometry, or private research records are included.

## Quick start

Python 3.10+; core tests use the standard library:

```sh
python -m unittest discover -s tests -v
```

Optional SPICE runtime (SpiceyPy 8.4.0):

```sh
python -m pip install -r requirements-spice.txt
```

No binary kernels are distributed. See [SPICE kernel setup](docs/SPICE_KERNELS.md).

## Units and frames

- Camera pose/projection and synthetic sphere: metres, caller-supplied common body-fixed frame.
- SPICE observer output: kilometres, selected lunar body-fixed frame (default `MOON_ME`).
- SLDEM2015 ray intersection: kilometres, DE421 Mean Earth / Polar Axis realization; `MOON_ME` is an aligned alias with an approximately 1 m documented frame term.
- SLDEM2015 sample conversion: metres, radial distance from the 1,737,400 m reference sphere.

Never mix frames or units implicitly.

## Primary references

- [SLDEM2015 512 ppd PDS3 label](https://imbrium.mit.edu/DATA/SLDEM2015/GLOBAL/JP2/SLDEM2015_512_60S_60N_000_360_JP2.LBL)
- [NAIF generic kernels](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/)
- [NAIF SPICE documentation](https://naif.jpl.nasa.gov/naif/documentation.html)
- [SpiceyPy](https://github.com/AndrewAnnex/SpiceyPy)

The inspected PDS label does not state latitude type; the adapter preserves this uncertainty. A real raster reader must verify raw-versus-physical scaling and apply product no-data/quality masks before using the adapter.

## License

Copyright 2026 HelaFaye. Licensed under the [Apache License 2.0](LICENSE). SpiceyPy is an optional separate dependency and retains its own license. No third-party source implementation is vendored.

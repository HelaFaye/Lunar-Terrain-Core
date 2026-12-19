# SLDEM2015 sparse camera-ray intersection

**Status:** sparse reference algorithm; synthetic tests only. No real raster or camera image is connected.

The routine intersects one body-fixed camera ray with a radial SLDEM2015 surface using a caller-supplied raw-sample interpolator. It is for sparse landmarks/control points, not full-frame rendering.

Inputs: camera origin and direction in DE421 ME body-fixed kilometres; grid specification; `raw_sample_at(line, sample)` callback; valid minimum/maximum radii from decoded DEM; explicit latitude convention.

The callback must mask PDS null/invalid/saturated samples and return unscaled raw values or `None`. The adapter applies `raw * 0.5 + 1,737,400 m` exactly once.

## Algorithm

1. Enter the caller-supplied maximum-radius sphere.
2. March toward closest approach with angular motion capped at one quarter DEM pixel per step and a 25 km maximum step.
3. Convert each ray point to spherical latitude/longitude and fractional PDS line/sample.
4. Evaluate radial residual between ray distance from the lunar centre and sampled DEM radius.
5. Find the first positive-to-nonpositive crossing and refine by bisection.

Misses outside the maximum-radius envelope return `None`; no-data/out-of-coverage samples raise errors.

## Limitations

- Valid global radius bounds must come from the decoded raster.
- The caller implements interpolation and PDS no-data/quality masking.
- Full-frame work needs mesh/BVH or hierarchical traversal.
- No refraction, distortion, uncertainty propagation, pose fitting, or real DEM validation.
- Latitude type remains unresolved in the source label.
- Ray and grid must use the same aligned frame; carry the approximately 1 m `MOON_ME` / DE421 ME alignment term.

Seven synthetic tests cover sphere hit, radial relief, grazing hit, miss, no-data, invalid arguments, and camera-inside-envelope behavior.

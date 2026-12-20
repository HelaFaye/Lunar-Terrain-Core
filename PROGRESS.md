# Progress

## 2026-12-19 — Public seed

- Confirmed the repository is public and was empty before seeding.
- Added the canonical Apache License 2.0 text.
- Added standalone camera, SPICE observer, SLDEM2015 grid, and sparse ray-intersection modules.
- Added 28 synthetic/contract test methods across camera, fake-SPICE, grid, and sparse-ray behavior.
- Excluded pan/manufacturing geometry, product-specific layer semantics, observation records, source photographs, handoffs, and private research notes.
- Added generic scientific documentation, provenance, contributor guidance, plan, and repository instructions.
- CI uses least-privilege read-only permissions, full-SHA-pinned actions, bounded jobs, and a Python 3.10–3.13 matrix.

## CI evidence

- Initial run [50555853260](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50555853260) found one incorrect fixture assertion: an equatorial ray was expected to have positive latitude. The geometry returned zero latitude and positive east longitude, as expected; the assertion was corrected.
- Corrected seed run [50555919821](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50555919821) passed all five jobs: Python 3.10, 3.11, 3.12, 3.13, and the SpiceyPy-enabled Python 3.12 job.
- The SpiceyPy job installed pinned SpiceyPy 8.4.0 and passed the real-library `georec`/`recgeo` round-trip.
- Fake-SPICE tests use synthetic placeholder kernels. No real SPICE kernel geometry is qualified.

## Numerical robustness increment — merged

- Replaced expanded sphere-intersection quadratic arithmetic with a stable closest-approach / impact-parameter formulation in camera and SLDEM ray paths.
- Added two synthetic regression tests using a distant observer at 1e12 coordinate units.
- Pull request #1 passed the Python 3.10–3.13 matrix and optional SpiceyPy contract, then merged to `main` as `fba36fd7b6809b21ce7f7e5bb2a7a8973559ef2e`.
- These tests establish numerical behavior only; they do not qualify real SPICE kernels or terrain rasters.

## SLDEM2015 global acquisition pipeline — acquisition and cache save verified

- Pull request #2 merged to `main` as `4c7dd2ce0936cbb48f53028d4f0f81ed5fea7e00`.
- Manual acquisition run [50556954115](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50556954115) completed successfully on `main` at `59cfbc1cee30874db4c9c298681323a83c954650`.
- All six downloaded source products matched the archive's expected byte counts. SHA-256 verification passed for all six products; the generated manifest parsed successfully.
- The cache action reported `Cache saved with key: sldem2015-global-512ppd-v1`. Cache packaging completed successfully.
- Global elevation JP2 SHA-256: `1ee8581276c8554b636874c0b9f8b3fe2e2971ce75a85bdd5d8f62b89c5219fb`.
- The run downloaded the 5,463,941,625-byte elevation JP2 in approximately 2 minutes 38 seconds at a logged average of about 32.9 MB/s. Cache packaging then completed.
- The first run did not decode the raster or inspect its PDS metadata. The successful result establishes acquisition and cache integrity only, not geospatial or scientific correctness.
- A follow-up workflow change is proposed to restore the existing cache, print the PDS labels/AUX XML, inspect both JP2 headers with GDAL, and decode only an 8x8 elevation window. This avoids a second dataset download and does not publish the raster as an artifact.

## SLDEM2015 metadata inspection — bounded qualification only

- Follow-up run [50557636608](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50557636608) restored the existing `sldem2015-global-512ppd-v1` cache; it did not download the 5.46 GB elevation product again.
- All six cached products passed byte-count and SHA-256 checks. GDAL 3.12.2 opened both JP2 products with `JP2OpenJPEG`.
- Elevation JP2: 184,320 samples × 61,440 lines, Int16, lossless JPEG2000, geotransform `[-180, 1/512, 0, 60, 0, -1/512]`. PDS label declares 512 ppd, simple cylindrical projection, DE421 Mean Earth / Polar Axis frame, east-positive longitude, ±60° latitude, 1-based pixel centres, spherical 1,737,400 m reference radius, scale 0.5 m, offset 1,737,400 m.
- Elevation AUX XML declares no-data `-32768`, scale `0.5`, offset `0`. Use the PDS radius conversion `radius_m = raw * 0.5 + 1,737,400`; GDAL does not expose the PDS radius offset in its reported band metadata. The first decoded 8×8 corner window succeeded; first raw sample is 2744 at (−179.9990234375°, +59.9990234375°).
- Quality JP2: 360 × 120 Byte, 1 ppd, with GDAL geotransform `[-180, 1, 0, 60, 0, -1]`. Its PDS label describes RMS vertical residual and higher values as lower quality, but declares a −360° to 0° longitude range while GDAL reports −180° to +180°. Treat quality-map longitude registration/alignment as unresolved; do not use it as a pixel-aligned DEM mask.
- The workflow established cache integrity, header interpretation, and bounded decoding only. No full-raster decode, independent control-point validation, quality-map registration, or real terrain intersection has been performed.
- PR #4 added deterministic metadata/sample assertions and rejects the inspected elevation no-data sentinel before radial conversion. All five CI jobs passed in run [50558077105](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50558077105); PR #4 merged to `main` as `d379f82ded70065d6dad1f74c428a2bea0642691`.
- The new metadata assertions have not yet run against the cached dataset. The manual workflow must be started on `main`; its previous successful run predates these assertions.

## Preliminary reduced-cache assessment

- The official archive index lists a global 128-ppd JP2 at 495,358,026 bytes and its label and auxiliary XML; the global 256-ppd JP2 is 1,664,615,694 bytes. The global 512-ppd JP2 is 5,463,941,625 bytes.
- The 128-ppd product is about 9.1% of the 512-ppd file size and is a publisher-provided product, avoiding an unqualified locally resampled derivative.
- Candidate: use 128 ppd for routine real-raster integration; make the quality raster optional for mask-specific jobs; retain global 512 ppd for explicit high-resolution qualification; consider one official 512-ppd tile for a regional high-resolution test.
- This is a documented candidate only. No reduced cache key or workflow exists yet; verify labels, dimensions, scaling, and quality-raster semantics before implementation.

## Evidence boundaries

- No real SPICE kernel set has been downloaded, hashed, or executed.
- SLDEM2015 source files are now cached and have passed size/hash checks, but no raster has yet been decoded and no real terrain geometry is qualified.
- No JP2 decoder integration, PDS no-data/quality mask, or raster interpolation implementation is included.
- No source photograph, EXIF, image registration, camera pose fit, or real-data ray intersection has been performed.
- Passing CI validates synthetic fixtures and one SpiceyPy coordinate-conversion contract only; it is not scientific registration or real-terrain qualification.

## Remaining gates

1. Independently review the public tree's provenance, licensing, and privacy boundary before creating a release/tag.
2. Restore the existing full dataset cache and inspect PDS/JP2 metadata and a bounded decoded sample.
3. Inspect the official 128-ppd product labels and determine the minimum reduced cache set for routine CI.
4. Verify decoder scaling behavior and invalid/no-data masks.
5. Execute against a verified local SPICE kernel set and record hashes/coverage.
6. Validate frame transforms and camera pose against independent reference cases.
7. Implement uncertainty propagation and a production full-frame traversal only when justified.

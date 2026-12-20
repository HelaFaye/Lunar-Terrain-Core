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

## SLDEM2015 global acquisition pipeline — merged, not yet executed

- Pull request #2 merged to `main` as `4c7dd2ce0936cbb48f53028d4f0f81ed5fea7e00`.
- Added a manually dispatched workflow for the official global 512-ppd JP2, its PDS3 label and auxiliary XML, and the global data-quality raster with its metadata.
- Acquisition is isolated from ordinary tests and is not triggered by pushes or pull requests.
- The workflow checks upstream byte counts, records SHA-256 hashes and source URLs, and stores a manifest with the dataset in a versioned cache.
- The cache key is `sldem2015-global-512ppd-v1`; future workflows can restore the same key.
- The workflow has not been dispatched. The connected GitHub toolset provides read access to Actions but no workflow-dispatch write operation; no metered browser automation or paid service was invoked. The owner can start it manually from the workflow page on `main`.
- No raster has been downloaded or decoded.

## Preliminary reduced-cache assessment

- The official archive index lists a global 128-ppd JP2 at 495,358,026 bytes and its label and auxiliary XML; the global 256-ppd JP2 is 1,664,615,694 bytes. The global 512-ppd JP2 is 5,463,941,625 bytes.
- The 128-ppd product is about 9.1% of the 512-ppd file size and is a publisher-provided product, avoiding an unqualified locally resampled derivative.
- Candidate: use 128 ppd for routine real-raster integration; make the quality raster optional for mask-specific jobs; retain global 512 ppd for explicit high-resolution qualification; consider one official 512-ppd tile for a regional high-resolution test.
- This is a documented candidate only. No reduced cache key or workflow exists yet; verify labels, dimensions, scaling, and quality-raster semantics before implementation.

## Evidence boundaries

- No real SPICE kernel set has been downloaded, hashed, or executed.
- No SLDEM2015 raster has been downloaded or decoded.
- No JP2 decoder, PDS no-data/quality mask, or raster interpolation implementation is included.
- No source photograph, EXIF, image registration, camera pose fit, or real-data ray intersection has been performed.
- Passing CI validates synthetic fixtures and one SpiceyPy coordinate-conversion contract only; it is not scientific registration or real-terrain qualification.

## Remaining gates

1. Independently review the public tree's provenance, licensing, and privacy boundary before creating a release/tag.
2. Dispatch the full dataset acquisition workflow on `main`, then verify the acquired products and inspect PDS/JP2 metadata.
3. Inspect the official 128-ppd product labels and determine the minimum reduced cache set for routine CI.
4. Verify decoder scaling behavior and invalid/no-data masks.
5. Execute against a verified local SPICE kernel set and record hashes/coverage.
6. Validate frame transforms and camera pose against independent reference cases.
7. Implement uncertainty propagation and a production full-frame traversal only when justified.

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
- Corrected run [50555919821](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50555919821) passed all five jobs: Python 3.10, 3.11, 3.12, 3.13, and the SpiceyPy-enabled Python 3.12 job.
- The SpiceyPy job installed pinned SpiceyPy 8.4.0 and passed the real-library `georec`/`recgeo` round-trip.
- Fake-SPICE tests use synthetic placeholder kernels. No real SPICE kernel geometry is qualified.

## Evidence boundaries

- No real SPICE kernel set has been downloaded, hashed, or executed.
- No SLDEM2015 raster has been downloaded or decoded.
- No JP2 decoder, PDS no-data/quality mask, or raster interpolation implementation is included.
- No source photograph, EXIF, image registration, camera pose fit, or real-data ray intersection has been performed.
- Passing CI validates the code against synthetic fixtures and one SpiceyPy coordinate-conversion contract only; it is not scientific registration or real-terrain qualification.

## Remaining gates

1. Independently review the public tree's provenance, licensing, and privacy boundary before creating a release/tag.
2. Verify the actual SLDEM2015 raster decoder, scaling behavior, and invalid/no-data masks.
3. Execute against a verified local SPICE kernel set and record hashes/coverage.
4. Validate frame transforms and camera pose against independent reference cases.
5. Implement uncertainty propagation and a production full-frame traversal only when justified.


## SLDEM2015 global acquisition pipeline — implementation added

- Added a manually dispatched workflow for the official global 512-ppd JP2, its PDS3 label and auxiliary XML, and the global data-quality raster with its metadata.
- Acquisition is isolated from ordinary tests and is not triggered by pushes or pull requests.
- The workflow checks upstream byte counts, records SHA-256 hashes and source URLs, and stores a manifest with the dataset in a versioned cache.
- The cache key is `sldem2015-global-512ppd-v1`; future workflows can restore the same key.
- The workflow has not yet been run. No raster has been downloaded or decoded by this change.
- GitHub Actions cache is reusable but evictable (default seven-day inactivity retention and 10-GB repository allowance); it is not permanent archival storage. The 5,463,941,625-byte JP2 fits below the default cache allowance by itself, but total repository cache usage must be monitored.

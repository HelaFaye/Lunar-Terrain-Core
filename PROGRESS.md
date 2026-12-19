# Progress

## 2026-12-19 — Initial public seed

- Confirmed repository was public and empty before seeding.
- Added standard Apache License 2.0.
- Reviewed candidate increments for camera geometry, SPICE observer geometry, SLDEM2015 grid mapping, and sparse ray intersection.
- Excluded pan/manufacturing geometry, product-specific layer semantics, observation records, handoffs, and private research notes.
- Exported standalone modules and synthetic tests under a new package name.
- Added generic documentation, scope/provenance boundaries, plan, and contributor guidance.
- CI actions are pinned to verified full commit SHAs.

## Validation status

- Test inventory: camera 5; fake-SPICE 6; optional SpiceyPy runtime 1; SLDEM grid 9; sparse ray 7 (28 total).
- Workflow run [50555919821](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50555919821) passed all five jobs: core suite on Python 3.10, 3.11, 3.12, and 3.13, plus the SpiceyPy-enabled Python 3.12 suite.
- The SpiceyPy-enabled run exercised the real library's georec/recgeo round-trip. Other SPICE adapter tests use a fake module and placeholder kernel files.
- No real SPICE kernel set, SLDEM raster, raster decoder, image, or camera pose has been processed.
- The published seed has been checked for scope and obvious private/product-specific material; a release/tag remains blocked on a separate provenance and privacy review.

## Next

1. Run the new repository's complete synthetic suite and inspect failures.
2. Inspect the committed tree and CI results.
3. Re-audit provenance, licensing, and private-data exclusion.
4. Keep real-data qualification as a separate gate.


## CI correction — 2026-12-19

- First full Actions run: [50555853260](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50555853260).
- All 28 test methods were discovered. The one failing assertion expected positive latitude for a synthetic ray lying in the equatorial plane; the implementation correctly returned latitude 0 and positive east longitude. Corrected the test to assert the positive longitude.
- The optional SpiceyPy installation and real-library georec/recgeo round-trip passed. The SPICE adapter tests still use a fake SPICE module and placeholder kernels; no real kernel geometry is qualified.
- Corrected run [50555919821](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50555919821) completed successfully on all five jobs.

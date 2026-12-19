# Plan

## Objective

Maintain a small, reusable lunar observer/camera/terrain geometry core, independent of downstream products and private research.

## Completed foundation

- Public standalone repository seeded.
- Apache-2.0 license, provenance record, contributor guidance, and repository instructions added.
- Camera projection, SPICE observer geometry, SLDEM2015 grid/radius mapping, and sparse ray reference implementation added.
- Synthetic tests and least-privilege, SHA-pinned CI added; all five jobs in the corrected CI run passed.
- Stable closest-approach / impact-parameter sphere intersections implemented in camera and SLDEM ray paths, with distant-observer regression tests.
- Isolated, manual SLDEM2015 global 512-ppd acquisition workflow merged; acquisition has not yet been run.

## Qualification backlog

1. Independently review provenance, licensing, and privacy before a release/tag.
2. Dispatch the SLDEM2015 acquisition workflow on `main`; verify the products and retain the versioned cache.
3. Inspect the downloaded PDS raster and verify decoder scaling behavior.
4. Implement and test PDS no-data/quality masks and raster interpolation.
5. Execute a verified SPICE kernel set and record file hashes and frame/time coverage.
6. Validate frame transformations and camera pose against independent reference cases.
7. Develop uncertainty propagation and full-frame acceleration only when justified.

## Publication boundary

Only reusable code, synthetic tests, generic scientific documentation, and primary-source references belong here. No photographs, image-derived data, observation ledgers, commercial plans, or private project history.

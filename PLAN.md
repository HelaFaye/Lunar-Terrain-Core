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

## Reduced-data CI candidate

The official archive also publishes a global 128-ppd JP2 product (495,358,026 bytes), compared with 5,463,941,625 bytes for the global 512-ppd JP2. The 128-ppd file is about 9.1% of the 512-ppd file size. The 256-ppd global product is 1,664,615,694 bytes.

Candidate approach, pending inspection of the acquired PDS labels and actual cache behavior:

- Use the official 128-ppd product as the default real-raster integration fixture for grid mapping, PDS/JP2 decoding, and coarse terrain-ray tests.
- Make the quality raster and its label/auxiliary metadata an optional companion cache for tests that exercise quality/no-data handling.
- Reserve full global 512-ppd data for explicitly selected high-resolution qualification.
- If a high-resolution regional case is needed, evaluate one official 512-ppd tile and its metadata rather than restoring the global mosaic.
- Keep each profile under a distinct immutable cache key; do not create resampled derivatives until their scientific semantics and reproducibility are tested.

The 128-ppd candidate is an official lower-resolution product, not a downsampled substitute for 512-ppd validation. No reduced cache or workflow has been created yet.

## Publication boundary

Only reusable code, synthetic tests, generic scientific documentation, and primary-source references belong here. No photographs, image-derived data, observation ledgers, commercial plans, or private project history.

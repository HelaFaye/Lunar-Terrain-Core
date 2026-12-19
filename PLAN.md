# Plan

## Objective

Maintain a small, reusable lunar observer/camera/terrain geometry core, independent of downstream products and private research.

## Completed foundation

- Public standalone repository seeded.
- Apache-2.0 license, provenance record, contributor guidance, and repository instructions added.
- Camera projection, SPICE observer geometry, SLDEM2015 grid/radius mapping, and sparse ray reference implementation added.
- Synthetic tests and least-privilege, SHA-pinned CI added; all five jobs in the corrected CI run passed.

## Qualification backlog

1. Independently review provenance, licensing, and privacy before a release/tag.
2. Inspect the actual PDS raster and verify decoder scaling behavior.
3. Implement and test PDS no-data/quality masks and raster interpolation.
4. Execute a verified SPICE kernel set and record file hashes and frame/time coverage.
5. Validate frame transformations and camera pose against independent reference cases.
6. Develop uncertainty propagation and full-frame acceleration only when justified.

## Publication boundary

Only reusable code, synthetic tests, generic scientific documentation, and primary-source references belong here. No photographs, image-derived data, observation ledgers, commercial plans, or private project history.

## Numerical robustness increment

- Replace expanded sphere-intersection quadratic arithmetic with a closest-approach / impact-parameter formulation in both camera and SLDEM ray paths.
- Add distant-observer regression cases at 1e12 coordinate units to expose cancellation that can erase a small body's radius in the quadratic discriminant.
- Keep this a numerical implementation improvement only; it does not change real-data qualification status.

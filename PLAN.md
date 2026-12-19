# Plan

## Objective

Publish a small, reusable, scientifically defensible lunar observer/camera/terrain geometry core, independent of downstream products and private research.

## Workstreams

1. Foundation: Apache-2.0 licensing, standalone scope, provenance and contributor guidance.
2. Core: camera projection, SPICE observer geometry, SLDEM2015 grid/radius adapter, sparse ray intersection.
3. Validation: synthetic known-answer tests, optional SpiceyPy runtime contract, least-privilege SHA-pinned CI.
4. Qualification: inspect real PDS raster/decoder behavior; implement no-data/quality masks and interpolation; run a verified SPICE kernel set; validate frame transformations and camera pose independently; develop uncertainty propagation and full-frame acceleration only when justified.

## Publication boundary

Only reusable code, synthetic tests, generic scientific documentation, and primary-source references belong here. No photographs, image-derived data, observation ledgers, commercial plans, or private history.

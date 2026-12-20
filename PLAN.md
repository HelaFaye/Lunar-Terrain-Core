# Plan

## Objective

Maintain a small, reusable lunar observer/camera/terrain geometry core, independent of downstream products and private research.

## Completed foundation

- Public standalone repository seeded.
- Apache-2.0 license, provenance record, contributor guidance, and repository instructions added.
- Camera projection, SPICE observer geometry, SLDEM2015 grid/radius mapping, and sparse ray reference implementation added.
- Synthetic tests and least-privilege, SHA-pinned CI added; all five jobs in the corrected CI run passed.
- Stable closest-approach / impact-parameter sphere intersections implemented in camera and SLDEM ray paths, with distant-observer regression tests.
- Isolated, manual SLDEM2015 global 512-ppd acquisition completed; all six source products passed byte-count and SHA-256 checks, and the cache was saved.
- The merged 512-ppd metadata/sample gate passed against the restored cache: PDS/GDAL assertions, checksum checks, and an 8x8 decode all succeeded.
- PR #5 merged the separate manual 128-ppd reduced-data workflow; its five-job Python/SpiceyPy CI passed.

## Qualification backlog

1. Manually dispatch the hardened 128-ppd reduced-data workflow on `main`; inspect the official label/AUX metadata, verify JP2 headers, and decode a bounded sample.
2. Compare 128-ppd PDS scaling and no-data declarations with the 512-ppd product before using the reduced raster in shared geometry fixtures.
3. Implement and test raster no-data/quality masks and interpolation without mixing invalid samples. Quality-map longitude registration remains unresolved.
4. Execute a verified SPICE kernel set and record file hashes and frame/time coverage.
5. Validate frame transformations and camera pose against independent reference cases.
6. Develop uncertainty propagation and full-frame acceleration only when justified.
7. Independently review provenance, licensing, and privacy before a release/tag.

## Reduced-data CI profile

The official archive publishes a global 128-ppd JP2 (495,358,026 bytes), its PDS label (5,035 bytes), and auxiliary XML (2,713 bytes). The 128-ppd raster is about 9.1% of the 512-ppd raster's compressed size; the official 256-ppd raster is 1,664,615,694 bytes.

The merged manual workflow, `.github/workflows/sldem2015-reduced.yml`, defines an isolated 128-ppd cache:

- Cache path: `data/sldem2015-global-128ppd/`.
- Current immutable key: `sldem2015-global-128ppd-v2` (v1 is retained for provenance of the initial attempt; v2 avoids racing an in-flight v1 cache writer).
- Only the official 128-ppd elevation JP2, its PDS label, and AUX XML are included; the unresolved quality raster is excluded.
- Cache miss downloads are size-checked, SHA-256 hashed, and recorded in a manifest. Cache restores recheck sizes and hashes.
- GDAL checks the expected JP2 driver, raster dimensions, Int16 band, and global 128-ppd geotransform, then decodes only an 8x8 window.
- The workflow is manual and main-only; it does not run during pull requests or routine pushes. Downloads use a 20-second connection timeout, 120-second per-attempt transfer timeout, a 64 KiB/s low-speed cutoff over 30 seconds, two bounded retries, visible per-file progress, temporary `.part` files, and an atomic rename only after expected byte count validation. The cache key is v2; the prior v1 run remains isolated from the revised cache writer.

PR #5 merged as `3a3fa02368bc7db722ecea57b69ac57a5c7055f7` after all five CI jobs passed. Initial manual run [50558812604](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50558812604) remained on the 128-ppd download step beyond seven minutes; GitHub's job-log endpoint returned `BlobNotFound`, so transfer progress and retry state could not be diagnosed. This run is not yet verified as successful or failed. The revised workflow hardening merged in PR #6 as `6948caecf1e3991e5365f0853fecd40af4e8d7eb` after all five CI jobs passed in run [50559626191](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50559626191); its metadata and decode assertions remain an initial inspection gate, not proof of PDS scaling correctness or terrain-intersection accuracy. The 128-ppd product is an official lower-resolution source product, not a locally resampled substitute for 512-ppd qualification.

Keep full global 512-ppd data for explicitly selected high-resolution qualification. If a high-resolution regional case is needed, evaluate an official 512-ppd tile and its metadata. Do not create resampled derivatives until their scientific semantics and reproducibility are tested. Keep distinct immutable cache keys for distinct source bundles.

## Publication boundary

Only reusable code, synthetic tests, generic scientific documentation, and primary-source references belong here. No photographs, image-derived data, observation ledgers, commercial plans, or private project history.

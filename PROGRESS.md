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
- The cache action reported `Cache saved with key: sldem2015-global-512ppd-v1`. The global elevation JP2 SHA-256 is `1ee8581276c8554b636874c0b9f8b3fe2e2971ce75a85bdd5d8f62b89c5219fb`.
- The first acquisition downloaded the 5,463,941,625-byte elevation JP2. Later validation runs restored the cache rather than downloading it again.

## SLDEM2015 metadata inspection and merged deterministic gate

- Follow-up run [50557636608](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50557636608) restored the existing `sldem2015-global-512ppd-v1` cache and inspected PDS metadata, GDAL headers, and an 8x8 elevation window.
- Elevation JP2: 184,320 samples × 61,440 lines, Int16, lossless JPEG2000, geotransform `[-180, 1/512, 0, 60, 0, -1/512]`. PDS label declares 512 ppd, simple cylindrical projection, DE421 Mean Earth / Polar Axis frame, east-positive longitude, ±60° latitude, 1-based pixel centres, spherical 1,737,400 m reference radius, scale 0.5 m, offset 1,737,400 m.
- Elevation AUX XML declares no-data `-32768`, scale `0.5`, offset `0`. Use the PDS radius conversion `radius_m = raw * 0.5 + 1,737,400`; GDAL does not expose the PDS radius offset in its reported band metadata. The first decoded 8x8 corner window's first raw sample is 2744 at (−179.9990234375°, +59.9990234375°).
- Quality JP2: 360 × 120 Byte, 1 ppd. Its PDS label describes RMS vertical residual and higher values as lower quality, but declares a −360° to 0° longitude range while GDAL reports −180° to +180°. Treat quality-map longitude registration/alignment as unresolved; do not use it as a pixel-aligned DEM mask.
- PR #4 added deterministic metadata/sample assertions and rejects the inspected elevation no-data sentinel before radial conversion. All five Python/SpiceyPy CI jobs passed in run [50558077105](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50558077105); PR #4 merged to `main` as `d379f82ded70065d6dad1f74c428a2bea0642691`.
- The merged manual validation workflow was then executed on `main` at `80e600559665af374da5fba9122949266ad26c83`. Run [50558246807](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50558246807) completed successfully.
- The run restored the 512-ppd cache; acquisition was skipped. All six byte-count and SHA-256 checks passed. GDAL 3.12.2 opened both JP2 products. DEM driver/dimensions/type/geotransform, quality driver/dimensions/type/geotransform, PDS declarations, AUX no-data declaration, and the 64-record 8x8 sample assertions all passed.
- This establishes cache integrity, metadata assertions, and a bounded decode only. No full-raster decode, independent control-point validation, quality-map registration, or real terrain intersection has been performed.

## Reduced 128-ppd cache workflow — acquired, inspected, and cached

- PR #5, [Add isolated reduced 128-ppd SLDEM2015 cache](https://github.com/HelaFaye/Lunar-Terrain-Core/pull/5), merged to `main` as `3a3fa02368bc7db722ecea57b69ac57a5c7055f7`.
- The PR test run [50558631346](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50558631346) passed all five jobs: Python 3.10, 3.11, 3.12, 3.13, and optional SpiceyPy.
- The workflow `.github/workflows/sldem2015-reduced.yml` uses only the official 128-ppd elevation JP2, PDS label, and AUX XML; it excludes the quality raster because its longitude registration remains unresolved.
- Initial immutable cache key: `sldem2015-global-128ppd-v1`; revised key proposed as `sldem2015-global-128ppd-v2` to avoid racing the initial in-flight run. Cache path: `data/sldem2015-global-128ppd/`. Cache miss acquisition checks expected sizes, computes SHA-256 values, and records a manifest. Cache restores recheck sizes and hashes.
- Bounded inspection checks the expected 46,080 × 15,360 Int16 JP2 and 128-ppd geotransform, prints the PDS/AUX metadata, and decodes only an 8x8 sample.
- Initial manual run [50558812604](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50558812604) was ultimately cancelled while still downloading; it did not reach integrity or inspection gates.
- PR #6, [Bound reduced SLDEM2015 download retries and timeouts](https://github.com/HelaFaye/Lunar-Terrain-Core/pull/6), merged to `main` as `6948caecf1e3991e5365f0853fecd40af4e8d7eb`. Its five CI jobs all passed in run [50559626191](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50559626191): Python 3.10, 3.11, 3.12, 3.13, and optional SpiceyPy.
- The merged download implementation applies a 20-second connection timeout, 120-second per-attempt transfer timeout, low-speed abort below 64 KiB/s for 30 seconds, two retries with a bounded retry window, visible per-file progress, `.part` staging, expected-size verification, and atomic rename. The cache key is now `sldem2015-global-128ppd-v2`. These controls bound stalls and prevent an incomplete transfer from being mistaken for a completed product.
- The workflow's assertions do not establish PDS scaling/no-data correctness or qualify terrain intersections. Compare the 128-ppd label/AUX semantics with the inspected 512-ppd product before using it in geometry fixtures.

## Evidence boundaries

- No real SPICE kernel set has been downloaded, hashed, or executed.
- SLDEM2015 512- and 128-ppd source bundles have passed byte-size/hash checks, metadata assertions, and bounded sample decodes. No full-raster decode, independent control-point validation, quality-mask registration, or real terrain intersection has been performed.
- No full-raster decode, independent control-point validation, quality-mask registration, raster interpolation, or real terrain intersection has been performed.
- Passing synthetic CI validates synthetic fixtures and one SpiceyPy coordinate-conversion contract only; it is not scientific registration or real-terrain qualification.
- No source photograph, EXIF, image registration, camera pose fit, or real-data ray intersection has been performed.

## Remaining gates

1. Complete representative overview-level source-value comparisons using bounded windows from both cached rasters; native 512-ppd window reads need a separate decoder/tiling investigation.
2. Verify decoder scaling behavior and invalid/no-data masks.
4. Execute against a verified local SPICE kernel set and record hashes/coverage.
5. Validate frame transforms and camera pose against independent reference cases.
6. Implement uncertainty propagation and a production full-frame traversal only when justified.
7. Independently review the public tree's provenance, licensing, and privacy boundary before creating a release/tag.


## Cross-resolution registration implementation — merged

- Added the inspected 128-ppd grid specification alongside the existing 512-ppd specification, using the PDS-declared dimensions and projection offsets.
- Added `pixel_block_in_finer_grid()`, which validates shared geographic bounds, integer resolution ratio, and dimensions before mapping one coarse pixel to its inclusive fine-grid block.
- Added synthetic tests for the 4×4 footprint mapping at corners and an interior point, matching pixel-centre geometry, shared physical radius encoding, and incompatible grid rejection.
- Hardened the 128-ppd manual workflow to assert the PDS scale, radius offset, no-data sentinel, projection offsets, dimensions, and DE421 ME frame. These assertions supplement the already successful acquisition run; they will execute on the next manual dispatch.
- PR #7 passed all five CI jobs in run [50560928066](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50560928066) after correcting a negative-test fixture, then squash-merged to main as `cfe22e4027cb3d74aff5792625599c8c7810e7df`.
- The implementation does not assert that a coarse source elevation equals the mean of its 16 fine source elevations. A separate bounded comparison workflow is now prepared.

## Cross-resolution source-value comparison — workflow prepared, manual run pending

- Added `.github/workflows/sldem2015-cross-resolution.yml` on branch `test/sldem2015-cross-resolution-values`.
- The workflow restores the existing 128-ppd v2 and 512-ppd v1 caches using the dedicated `actions/cache/restore` action; it fails on a cache miss and restores files without any cache-save/post action.
- It rechecks exact source file sizes, SHA-256SUMS, and manifest JSON before installing GDAL.
- It compares five geographically distributed 16×16 windows from the 128-ppd raster against the exact corresponding 64×64 windows from the 512-ppd raster. Each coarse cell maps to its 4×4 fine footprint.
- It reports coarse-minus-fine-block-mean bias, MAE, RMSE, P95/max absolute difference, comparison against the fine-block median, and within-block fine-grid relief. Raw Int16 values are used; the shared 0.5 m PDS scale is applied to differences; -32768 no-data samples are excluded.
- This is a bounded source-value characterization, not a full-raster comparison, proof of 4×4 averaging semantics, independent terrain validation, or a terrain-intersection qualification.
- First manual dispatch [50561247781](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50561247781) found both cache keys but failed because `lookup-only: true` deliberately skipped file restoration; the subsequent verification step therefore could not find the dataset directory. This was a workflow implementation defect, not cache loss or checksum failure.
- Corrective PR #9 merged as `09563d84537125076658b4784ce3ff199b79ec3c`; the subsequent run restored both caches and passed all source size/hash checks. Its first native-resolution window read exceeded the 30-minute job timeout. PR #10 now changes the comparison to the shared 128-ppd internal overview and requires a fresh manual dispatch after merge.


## Cross-resolution workflow diagnosis — native JP2 window reads

- The corrected cache-restore run [50561429218](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50561429218) restored both immutable caches, verified all six source-file sizes and SHA-256 checks, and installed GDAL successfully.
- Its comparison step was cancelled at the 30-minute job timeout. Job logs show the Python process remained inside its first gdal_translate call; the operation was terminated, so no source-value metrics were produced.
- Inspection of the GDAL header output shows the 512-ppd JP2OpenJPEG base band advertises 30,720 × 30,720 blocks. The 512-ppd dataset also contains internal overviews at 256 ppd and 128 ppd.
- This is a decoder/block-layout performance issue, not a cache-integrity issue. The native 512-ppd window workflow is not considered validated.
- Revised approach: open each JP2 once using GDAL Python bindings, compare the 128-ppd source with the 128-ppd internal overview of the 512-ppd JP2 on their common grid, and emit per-window progress. This intentionally changes the measurement: it no longer claims to compare native 512-ppd samples or 4×4 fine-pixel means.
- The revised workflow is a manual diagnostic. It still requires a successful main-branch dispatch before any comparison results can be reported.


## 2026-12-19 — PR #10 merged and multi-engine plan drafted

- PR #10, “Compare SLDEM2015 sources through shared 128ppd overview”, passed all five CI jobs on head commit `e0471c3e95a5631faf63c590c9e3063ff82b4dc2` (run [50568489849](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50568489849)).
- PR #10 was squash-merged to `main` as `188e926cb19726fb2d8487ac225a95247864be3d`.
- The manual main-only comparison still requires a user dispatch. Its intended comparison is the official 128-ppd source against the 128-ppd internal overview in the 512-ppd JP2; it is not a native 512-ppd comparison or terrain-accuracy validation.
- Added `docs/MULTI_ENGINE_RECONSTRUCTION.md` on branch `docs/multi-engine-reconstruction-plan`. It defines a neutral geometry/manifest contract, resumability and atomic tile checkpoints, and staged Blender, Unreal Engine, Unity, and Godot adapter plans.
- The plan distinguishes measured DEM geometry from procedural detail, astronomical illumination from terrestrial atmospheric transmission, and render pixel count from terrain resolution/accuracy.
- The 48-image composition is colour-ordered rather than chronological and is not a calibrated photometric dataset. Image-specific source records, photographs, EXIF, and fitted conditions are explicitly excluded from this public core; those belong in a separately controlled reconstruction ledger.
- No resumable processor, mesh generator, engine adapter, atmospheric solver, or image reconstruction has been implemented or qualified yet.

## 2026-12-19 — resumable overview comparison implementation in review

- Created branch `feat/resumable-sldem-overview-windows` from `main` at `be2b0428cfeb2c4150a1112017b74db3562bb72d`; no existing branch or working tree was reset.
- Added `scripts/sldem2015_overview_compare.py`: deterministic per-window reads, atomic JSON checkpoint writes, source/algorithm/grid fingerprinting, and strict aggregate validation.
- Added standard-library tests for fingerprint changes, exact five-window aggregation, missing/duplicate windows, and mixed source fingerprints.
- Corrected the workflow wiring after review found the original workflow had not been changed by the initial PR: the workflow now restores both large source caches once, verifies their sizes/hashes/manifests, computes five windows, and uploads each completed JSON checkpoint as a distinct 14-day artifact.
- On a same-run retry, the workflow downloads existing window artifacts and skips completed windows; it recomputes only missing windows. This avoids five independent 5.9-GB cache restores. A fresh dispatch is a new run and does not reuse prior result artifacts.
- The aggregate validates exact five-window coverage, schema/algorithm version, common source fingerprint, finite metrics, and positive sample counts before publishing the summary.
- CI and manual workflow behaviour remain pending. No new comparison metrics or scientific qualification are claimed by this implementation yet.


## 2026-12-20 — resumable overview comparison verified; restoration queue specified

- Main-branch manual run [50569922555](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50569922555) completed successfully on commit `ad941fbd5dce3c1c5e47944215f5b0381aefe76f`.
- Both cached source bundles restored and passed size, SHA-256, and manifest verification. All five 16×16 comparison windows completed; each checkpoint artifact uploaded; aggregate validation confirmed exact coverage and one common source fingerprint.
- 1,280 paired samples were valid. Metrics remain an overview-level comparison of the official 128-ppd raster against the 128-ppd internal overview of the 512-ppd JP2, not native 512-ppd, 4×4 footprint, registration, or terrain-accuracy qualification.
- Added a downstream priority-aware restoration scheduling contract to `docs/MULTI_ENGINE_RECONSTRUCTION.md` and recorded the milestone in `PLAN.md`.
- The design preserves immutable canonical sequence independently from run priority; defines deterministic selection/tie-breaking, dependency-aware preview and render stages, per-engine targets, fairness, failure isolation, fingerprinted atomic checkpoints, durable-storage boundaries, resource controls, and acceptance tests.
- Repository boundary remains explicit: no 48-image inventory, source photos, EXIF, observation ledger, private priorities, scheduler implementation, or engine worker is added to this public geometry core. The scheduler and image-specific workflows belong in a separately controlled reconstruction project.
- Documentation change is proposed for review; CI and merge status are pending.


## 2026-12-20 — isolated synthetic contract runner proposed

- Added `.github/workflows/synthetic-contract-validation.yml` on branch `ci/synthetic-downstream-validation`.
- The workflow is manual-only, runs on this public repository's `ubuntu-latest` hosted runners, and defines Python 3.10–3.13 test jobs plus the synthetic scheduler dry run.
- It requires a repository-scoped, read-only source token and a full commit SHA. Checkout is depth 1 and sparse-limited to three implementation modules, three synthetic unit-test files, and one synthetic JSON fixture; checkout credentials are not persisted.
- Added `docs/SYNTHETIC_VALIDATION.md` describing the required repository secrets, dispatch contract, and evidence/security boundaries.
- No private source, repository history, image assets, ledgers, or test artifacts have been added to this repository. No downstream validation run has occurred yet; the workflow requires the two repository secrets and a manual dispatch after the workflow is merged to the default branch.
- The existing core CI is expected to validate the public repository change on its pull request; that result will not be represented as a downstream scheduler test.


## 2026-12-20 — synthetic contract harness extended

- Extended the manual-only, read-only sparse-checkout validation harness by two explicit paths for a transactional coordination module and its synthetic tests.
- No downstream source code, fixture data, artwork, image inventory, or repository history was copied into this public repository.
- Validation still requires an owner-dispatched run against a pinned full source SHA; public core CI is not a substitute for that downstream run.


## 2026-12-20 — isolated artifact publication validation surface extended

- Extended the existing manual-only sparse-checkout allowlist with `moonhues_artifacts.py` and `tests/test_moonhues_artifacts.py` on the existing PR #15 branch.
- The workflow still checks out only explicitly named paths from a pinned private-source SHA with the read-only token; no private docs, artwork, inventory, or history are included.
- No downstream artifact-publication run has yet been dispatched. The workflow-host PR must first be merged to the public default branch; then the owner can dispatch against the exact source SHA.
- This validates only synthetic local artifact and SQLite publication contracts, not production durability, multi-host behavior, renderers, or source rights.


## 2026-12-20 — downstream artifact publication matrix

- Public validation-host PR #15 was merged to `main` at `dcabe24fa98748b6d8622e6a5e10ac5c6419e7fb`.
- Dispatched the manual workflow against MoonHues source SHA `73143069c7276a1ae2ad0e1e98e1d57135d87bee`: [run #8](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50582746777).
- All four Python versions (3.10, 3.11, 3.12, 3.13) passed all 56 unit tests and the synthetic scheduler dry run.
- The test matrix covers only the allowlisted Python modules, synthetic tests, and synthetic manifest from the private source repository, checked out at the exact pinned SHA using the read-only source token.
- This is synthetic contract evidence for the SQLite/local-filesystem prototype only. It does not qualify multi-host coordination, network filesystems, object storage, power-loss durability across filesystems, renderer output, source-art rights, or production readiness.


## 2026-12-20 — MoonHues synthetic pan-geometry validation surface

- Extended the manual-only `synthetic-contract-validation` sparse allowlist with `moonhues_terrain/__init__.py`, `moonhues_terrain/geometry.py`, and `tests/test_geometry.py` from the private MoonHues source.
- The public repository stores only workflow configuration and validation notes; the downstream code is fetched transiently at a pinned SHA with the existing read-only token. No manufacturing docs, observation ledger, source image, DEM, or other private data are checked out.
- The existing Python 3.10–3.13 matrix and restoration-queue dry run remain intact. Public validation-host PR #17 merged at `a7c2dd84989d95c4d1c88a1fad699ec520e7c8c6`; manual dispatch against each exact private source SHA is still required.
- This is synthetic software-contract evidence only; it does not validate lunar registration, manufacturing, physical compatibility, cosmetic safety, or source-art rights.

- For private MoonHues PR #17, dispatch with its current exact source SHA to validate the queue failure-boundary tests.
- For private MoonHues PR #5, dispatch with its current exact source SHA to validate the queue plus synthetic pan-geometry tests.
- The workflow remains manual-only; this public repository stores workflow configuration and validation notes, while private source is fetched transiently through the read-only token.


## 2026-12-20 — Expanded synthetic geometry validation surface

- Extended the pinned-source sparse allowlist to include the private MoonHues SPICE observer adapter, SLDEM2015 grid adapter, sparse ray-intersection module, and their standard-library/fake-SPICE tests.
- The optional real-SpiceyPy smoke test remains skipped unless SpiceyPy is already present; the public workflow does not download kernels or install optional runtime packages. Fake-SPICE tests exercise only the deterministic adapter contract.
- The workflow still checks out only explicit source files at the caller-supplied full SHA through the existing read-only token. No source imagery, SPICE kernels, DEM raster, observation ledger, manufacturing docs, or private research notes are checked out.
- Python 3.10–3.13 matrix and restoration-queue dry run remain intact. Manual dispatch is required for each source SHA; no run is claimed for the newly added test surface yet.


## 2026-12-20 — Full synthetic geometry validation surface merged

- Public workflow-host PR #18 merged at `7351ea9e64cfd4c801cfd0c05a41c87fe9ac3083`.
- The pinned-source allowlist now covers the private queue modules/tests, pan geometry, SPICE observer adapter, SLDEM2015 grid adapter, and sparse ray-intersection module/tests.
- Only workflow configuration and validation notes are stored here. Source code is fetched transiently from the private repository at the caller-supplied SHA with the existing read-only token; no source imagery, SPICE kernels, DEM rasters, observation ledger, or manufacturing documentation is included.
- The matrix remains Python 3.10–3.13 and retains the synthetic queue dry run. Manual dispatch remains pending; no test result is claimed for the expanded source surface.

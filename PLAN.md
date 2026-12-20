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
- The manual 128-ppd workflow completed successfully on `main` in run [50560039255](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50560039255): all three files passed size/hash checks, PDS/GDAL metadata was inspected, an 8x8 window decoded, and the v2 cache was saved.
- The inspected 128- and 512-ppd PDS labels agree on 0.5 m scale, 1,737,400 m radius offset, `-32768` no-data, DE421 Mean Earth frame, and common ±60° / ±180° coverage.

## Qualification backlog

1. Complete the revised bounded comparison of the 128-ppd source against the 128-ppd internal overview in the 512-ppd JP2. Native 512-ppd window reads are currently impractical with the JP2OpenJPEG block layout; keep that as a separate decoder/tiling investigation.
2. Implement and test raster no-data masks and interpolation without mixing invalid samples. Quality-map longitude registration remains unresolved.
3. Execute a verified SPICE kernel set and record file hashes and frame/time coverage.
4. Validate frame transformations and camera pose against independent reference cases.
5. Develop uncertainty propagation and full-frame acceleration only when justified.
6. Independently review provenance, licensing, and privacy before a release/tag.

## Reduced-data CI profile

The official archive publishes a global 128-ppd JP2 (495,358,026 bytes), its PDS label (5,035 bytes), and auxiliary XML (2,713 bytes). The 128-ppd raster is about 9.1% of the 512-ppd raster's compressed size; the official 256-ppd raster is 1,664,615,694 bytes.

The merged manual workflow, `.github/workflows/sldem2015-reduced.yml`, defines an isolated 128-ppd cache:

- Cache path: `data/sldem2015-global-128ppd/`.
- Current immutable key: `sldem2015-global-128ppd-v2` (v1 is retained for provenance of the initial attempt; v2 avoids racing an in-flight v1 cache writer).
- Only the official 128-ppd elevation JP2, its PDS label, and AUX XML are included; the unresolved quality raster is excluded.
- Cache miss downloads are size-checked, SHA-256 hashed, and recorded in a manifest. Cache restores recheck sizes and hashes.
- GDAL checks the expected JP2 driver, raster dimensions, Int16 band, and global 128-ppd geotransform, then decodes only an 8x8 window.
- The workflow is manual and main-only; it does not run during pull requests or routine pushes. Downloads use a 20-second connection timeout, 120-second per-attempt transfer timeout, a 64 KiB/s low-speed cutoff over 30 seconds, two bounded retries, visible per-file progress, temporary `.part` files, and an atomic rename only after expected byte count validation. The cache key is v2; the prior v1 run remains isolated from the revised cache writer. The workflow also asserts PDS scale, radius offset, no-data, dimensions, projection offsets, and frame declarations.

PR #5 merged as `3a3fa02368bc7db722ecea57b69ac57a5c7055f7`; PR #6 download hardening merged as `6948caecf1e3991e5365f0853fecd40af4e8d7eb`. The first manual attempt [50558812604](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50558812604) was later cancelled. The hardened run [50560039255](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50560039255) completed successfully: three products passed size/SHA checks, GDAL 3.12.2 opened the 46,080 × 15,360 Int16 JP2, the 8x8 decode passed, and cache `sldem2015-global-128ppd-v2` was saved. Its PDS label confirms scale 0.5 m, offset 1,737,400 m, 128 ppd, offsets 7,679.5 / 23,039.5, DE421 ME frame; AUX XML declares `-32768` no-data. The workflow inspected and decoded bounded data only; it does not establish terrain accuracy. The 128-ppd product is an official lower-resolution source product, not a locally resampled substitute for 512-ppd qualification.

Keep full global 512-ppd data for explicitly selected high-resolution qualification. If a high-resolution regional case is needed, evaluate an official 512-ppd tile and its metadata. Do not create resampled derivatives until their scientific semantics and reproducibility are tested. Keep distinct immutable cache keys for distinct source bundles.

## Publication boundary

Only reusable code, synthetic tests, generic scientific documentation, and primary-source references belong here. No photographs, image-derived data, observation ledgers, commercial plans, or private project history.

## Cross-resolution source-value comparison workflow

The manual workflow `.github/workflows/sldem2015-cross-resolution.yml` uses the dedicated `actions/cache/restore` action for the existing 128-ppd v2 and 512-ppd v1 caches; it restores files but has no cache-save/post action, so it does not overwrite or save either dataset. It verifies published file sizes and cached SHA-256 manifests, then compares five geographically distributed 16×16 windows on a common 128-ppd grid: the official 128-ppd source raster against the 128-ppd internal overview embedded in the 512-ppd JP2. The workflow opens each JP2 once with GDAL Python bindings and reads the overview directly, avoiding repeated gdal_translate invocations against very large JPEG2000 blocks. It masks the PDS no-data sentinel (−32768), applies the shared 0.5 m scale to differences, and reports bias, MAE, RMSE, P95/max absolute difference. This is an overview-level source comparison, not a native 512-ppd 4×4 footprint statistic, registration residual, or terrain-accuracy qualification.


The first manual dispatch, [50561247781](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50561247781), found both cache keys but failed because `lookup-only: true` checked availability without restoring files. PR #9 corrected this with `actions/cache/restore`; both bundles then restored and passed integrity checks in run [50561429218](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50561429218). That run timed out during its first native-resolution `gdal_translate` read. GDAL metadata showed a 30,720×30,720 block on the 512-ppd base band, making a tiny window read expensive with this JP2OpenJPEG layout. The current PR revises the comparison to use the 512-ppd codestream's internal 128-ppd overview, which shares dimensions with the official 128-ppd product.


## Resumable processing and multi-engine reconstruction

- Added [docs/MULTI_ENGINE_RECONSTRUCTION.md](docs/MULTI_ENGINE_RECONSTRUCTION.md) as an architecture plan for deterministic resumable raster processing, neutral DEM-to-mesh geometry, and optional Blender, Unreal Engine, Unity, and Godot adapters.
- The plan treats the 48-image colour sequence as non-chronological and non-calibrated. Image-specific evidence and fitted parameters must remain in a separate controlled ledger, not this public core repository.
- Engine adapters share neutral geometry and a versioned scientific manifest. Double-precision body-fixed coordinates remain authoritative; adapters convert explicitly to local engine coordinates.
- Implementation order: resumable raster windows/tiles; validated small-region mesh; Blender reference adapter; Unity/Godot/Unreal adapters; shared LOD; independently tested atmospheric/colour model; evidence-backed image reconstruction.
- This is planning documentation only. No engine adapter, atmospheric simulation, 48-image reconstruction, or resumable tile processor is implemented by this documentation change.

## Resumable bounded overview comparison

The manual workflow `.github/workflows/sldem2015-cross-resolution.yml` restores both immutable source caches once per run, verifies the complete source bundle sizes, SHA-256 manifests, and JSON manifests, then computes five geographically distributed windows sequentially. Each window is written as an atomic JSON checkpoint and immediately uploaded as a uniquely named Actions artifact. At the start of a rerun, the workflow downloads artifacts already created by that same workflow run and skips those completed windows; missing windows are recomputed and uploaded. This avoids restoring the 5.9-GB source bundle independently on five runners while retaining per-window retry behaviour.

The comparison implementation lives in `scripts/sldem2015_overview_compare.py`. Each checkpoint fingerprint includes both JP2 SHA-256 values, the comparison algorithm version, grid/overview identity, window size, scale, and no-data sentinel. The aggregate refuses missing/duplicate windows, mixed fingerprints, unsupported schemas, or non-finite metrics. Artifacts are retained for 14 days. This is same-run retry/resumption, not a durable cross-run checkpoint database; a new dispatch starts a new comparison. Actions cache remains source-data storage only and is not used as the result checkpoint store. Use GitHub's **Re-run failed jobs** on the same run to resume; successful per-window artifacts are retained while missing windows are recomputed.

The aggregate still compares the official 128-ppd source to the 128-ppd internal overview in the 512-ppd JP2. It does not qualify native 512-ppd samples, 4x4 footprint statistics, registration, or terrain accuracy.


## Priority-aware restoration queue (downstream project)

- Define the scheduling contract in `docs/MULTI_ENGINE_RECONSTRUCTION.md`: immutable canonical image sequence, independent per-run priority, deterministic tie-breaking, dependency-aware preview/geometry/model/render stages, per-engine targets, fairness, and failure isolation.
- Implement the scheduler, private 48-image manifest, image evidence ledger, and renderer workflows in a separately controlled reconstruction project. They do not belong in this public geometry core.
- Require fingerprinted, atomic stage checkpoints and durable downstream storage. Actions artifacts are short-lived run handoff; Actions cache is not authoritative result storage.
- Start with synthetic fixtures and dry-run scheduling, then preview-only/resume tests, then Blender reference rendering and separately gated Unity/Godot/Unreal adapters.
- No queue implementation, image inventory, renderer worker, or image-specific data is included in this repository by this plan.


## Isolated synthetic contract runner

- Add a manual-only Actions workflow hosted by this public repository, using standard GitHub-hosted runners and a Python 3.10–3.13 matrix.
- The workflow accepts an immutable source commit SHA and uses a narrowly scoped, read-only repository secret to fetch a depth-1 sparse snapshot of only the allowlisted synthetic implementation, test files, and fixture.
- Keep source history, documentation, images, ledgers, photographs, and unrelated project files out of the runner checkout. No source or test artifacts are uploaded or cached.
- This is an execution host for synthetic software checks only; it does not move downstream implementation into this repository or establish real-data/rendering qualification.


## Synthetic downstream contract harness

- The manual validation harness now supports an explicitly allowlisted transactional-coordination contract suite in addition to the existing scheduler/state/checkpoint tests.
- Private source is checked out only by full commit SHA with a read-only token and sparse paths; this public repository stores no downstream source, assets, records, or history.
- Keep the harness manual-only and bounded. A successful synthetic run is software-contract evidence, not geometry, image, renderer, or product qualification.


## Downstream artifact publication contract validation — completed 2026-12-20

- Added `moonhues_artifacts.py` and `tests/test_moonhues_artifacts.py` to the explicit sparse-checkout allowlist through PR #15, merged at `dcabe24fa98748b6d8622e6a5e10ac5c6419e7fb`.
- All fixtures remained synthetic. The public host received no source artwork, image inventory, EXIF, private documentation, or repository history.
- Completed [manual run #8](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50582746777) against pinned private source SHA `73143069c7276a1ae2ad0e1e98e1d57135d87bee`: Python 3.10–3.13 each passed 56 tests and the synthetic scheduler dry run.
- This establishes synthetic software-contract evidence only. It does not qualify filesystem durability on every platform, network filesystems, multi-host coordination, object storage, renderer output, source-art rights, or product readiness.
- Keep the workflow manual-only, pinned-SHA, read-only-token, and sparse-checkout-only.

## Downstream orphan reconciliation contract validation — completed 2026-12-20

- The existing manual-only sparse-checkout workflow validated MoonHues' grace-aged orphan reconciliation implementation and its synthetic tests in [run #9](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50583251926).
- Exact pinned MoonHues source SHA: `99dde22d88f46c2a931e78050fdacb026a1601f6`.
- Python 3.10, 3.11, 3.12, and 3.13 each passed all 62 standard-library tests and the synthetic scheduler dry run.
- The run checked out only the explicitly allowlisted modules, tests, and synthetic fixture from the private source repository using the configured read-only credentials. No private documentation, source artwork, image inventory, EXIF, or repository history was copied into this host.
- This is synthetic software-contract evidence for the single-host SQLite/local-filesystem prototype. It does not qualify hostile-local-user security, multi-host coordination, network filesystems, universal power-loss durability, object storage, renderer output, artwork rights, cosmetic safety, regulatory compliance, or production readiness.
- The tested source SHA remains the implementation/test baseline. The current MoonHues PR #15 head is seven commits ahead, and GitHub comparison confirms those intervening commits are documentation-only.
- Keep the workflow manual-only, pinned-SHA, read-only-token, and sparse-checkout-only. Re-run when any allowlisted implementation, test, or fixture changes.

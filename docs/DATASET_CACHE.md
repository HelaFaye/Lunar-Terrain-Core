# Scientific dataset cache

## SLDEM2015 global 512-ppd product

The workflow `.github/workflows/sldem2015-dataset.yml` acquires the global JPEG2000 product, its PDS3 label and auxiliary XML, plus the global data-quality raster and its metadata from the upstream archive:

- [SLDEM2015 global JP2 archive](https://imbrium.mit.edu/DATA/SLDEM2015/GLOBAL/JP2/)
- [Product description and citation](https://pgda.gsfc.nasa.gov/products/54)

Products:

- `SLDEM2015_512_60S_60N_000_360.JP2` — 5,463,941,625 bytes.
- `SLDEM2015_512_60S_60N_000_360_JP2.LBL` — 5,038 bytes.
- `SLDEM2015_512_60S_60N_000_360_AUX.XML` — 3,035 bytes.
- `SLDEM2015_DATA_QUALITY.JP2` — 13,049 bytes.
- `SLDEM2015_DATA_QUALITY_JP2.LBL` — 4,604 bytes.
- `SLDEM2015_DATA_QUALITY_AUX.XML` — 1,292 bytes.

## Acquisition and verification

Run the **SLDEM2015 dataset acquisition** workflow manually on the `main` branch. It is intentionally not triggered by pushes or pull requests. The job downloads products only when its exact cache key is absent, validates published archive byte counts, computes SHA-256 hashes, and writes `manifest.json` and `SHA256SUMS`.

The first acquisition completed successfully in run [50556954115](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50556954115). All six byte-count checks and SHA-256 checks passed, the manifest parsed, and the cache action saved the dataset under `sldem2015-global-512ppd-v1`. The global elevation JP2 SHA-256 is `1ee8581276c8554b636874c0b9f8b3fe2e2971ce75a85bdd5d8f62b89c5219fb`.

The merged metadata/sample gate completed successfully in run [50558246807](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50558246807). It restored the cache, verified all six files, inspected the PDS labels and GDAL headers, asserted the expected DEM/quality raster metadata, and decoded an 8x8 DEM window. It did not download the 5.46 GB raster again.

Cache key: `sldem2015-global-512ppd-v1`

Dataset directory: `data/sldem2015-global-512ppd/`, git-ignored so raster data is never committed to source control.

## Reduced 128-ppd cache

The official [archive index](https://imbrium.mit.edu/DATA/SLDEM2015/GLOBAL/JP2/) publishes a global 128-ppd elevation product:

- `SLDEM2015_128_60S_60N_000_360.JP2` — 495,358,026 bytes.
- `SLDEM2015_128_60S_60N_000_360_JP2.LBL` — 5,035 bytes.
- `SLDEM2015_128_60S_60N_000_360_AUX.XML` — 2,713 bytes.

The raster is about 9.1% of the 512-ppd elevation JP2's compressed size. The official 256-ppd global raster is 1,664,615,694 bytes. The 128-ppd product is a publisher-provided resolution, not a locally resampled derivative.

A separate manual-only workflow, `.github/workflows/sldem2015-reduced.yml`, is proposed on branch `ci/sldem2015-128ppd-cache`. It uses:

- Cache path: `data/sldem2015-global-128ppd/`.
- Immutable key: `sldem2015-global-128ppd-v1`.
- The 128-ppd JP2, PDS label, and AUX XML only; no quality raster.
- Byte-count checks and locally computed SHA-256 manifest on cache miss; repeat size/hash verification on cache restore.
- GDAL header assertions for JP2OpenJPEG, 46,080 × 15,360 Int16 dimensions, and the expected 128-ppd global geotransform.
- A bounded 8x8 sample decode; no full-raster decode or artifact upload.

The workflow is main-only and must be manually run after the change is merged. It has not yet acquired or inspected the product. Its first run will download approximately 495 MB plus metadata, then save the reduced cache. Review the printed PDS label/AUX output before promoting assumptions about scale or no-data into tests.

## Quality raster registration caveat

The 512-ppd quality product is 360 × 120 Byte and describes RMS vertical residual, with higher values representing lower quality. Its PDS label declares longitude bounds −360° to 0°, while GDAL reports −180° to +180°. Do not treat it as pixel-aligned with the DEM until the longitude convention and registration are independently reconciled. It is excluded from the reduced cache profile.

## Integrity and retention limitations

The upstream directory listing publishes file sizes but not publisher-signed SHA-256 checksums. The workflow records hashes from the first successful HTTPS acquisition and verifies those same hashes on later cache restores. This detects cache corruption, but does not independently authenticate the first download against a publisher-provided digest.

GitHub Actions cache is a convenience for reuse, not archival storage. Its default inactivity retention is seven days and its default repository-wide allowance is 10 GB. The global 512-ppd elevation JP2 is approximately 5.46 GB; the 128-ppd elevation JP2 is approximately 0.50 GB. Cache eviction or expiry may require another manual acquisition run. No paid storage expansion is configured or assumed.

For durable long-term archival, a separately approved storage destination and budget decision would be required.

## Scientific boundary

Successful acquisition and checksum verification do not establish that JP2 decoding, PDS scaling, no-data handling, quality-mask interpretation, interpolation, or terrain intersection is correct. The 512-ppd metadata/sample gate is bounded; the 128-ppd product remains pending its first run and label review.

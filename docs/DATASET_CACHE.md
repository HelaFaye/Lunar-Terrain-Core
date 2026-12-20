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

Run the **SLDEM2015 dataset acquisition** workflow manually on the `main` branch. It is intentionally not triggered by pushes or pull requests. The job downloads the products only when its exact cache key is absent, validates published archive byte counts, computes SHA-256 hashes, and writes `manifest.json` and `SHA256SUMS`.

The first acquisition completed successfully in run [50556954115](https://github.com/HelaFaye/Lunar-Terrain-Core/actions/runs/50556954115). All six byte-count checks and SHA-256 checks passed, the manifest parsed, and the cache action saved the dataset under the key below. The global elevation JP2 SHA-256 is `1ee8581276c8554b636874c0b9f8b3fe2e2971ce75a85bdd5d8f62b89c5219fb`.

Cache key:

`sldem2015-global-512ppd-v1`

A follow-up manual run restores this same key and path. The dataset directory is `data/sldem2015-global-512ppd/` and is git-ignored so the raster is never committed to source control. The follow-up inspection step uses GDAL to read JP2 headers and decode only a bounded 8x8 elevation window; it does not materialize the full raster in memory or upload the dataset as a workflow artifact.

## Reduced-cache candidate for routine CI

The official [same archive index](https://imbrium.mit.edu/DATA/SLDEM2015/GLOBAL/JP2/) publishes a lower-resolution global 128-ppd product alongside the 512-ppd product:

- `SLDEM2015_128_60S_60N_000_360.JP2` — 495,358,026 bytes.
- `SLDEM2015_128_60S_60N_000_360_JP2.LBL` — 5,035 bytes.
- `SLDEM2015_128_60S_60N_000_360_AUX.XML` — 2,713 bytes.

The 128-ppd raster is about 9.1% of the 512-ppd raster's compressed file size. The official global 256-ppd product is 1,664,615,694 bytes, a possible intermediate tier. NASA's [product description](https://pgda.gsfc.nasa.gov/products/54) identifies 128, 256, and 512 ppd as available global JPEG2000 resolutions.

Preliminary profile design:

1. **Routine geometry/decode CI:** official 128-ppd JP2 plus its own PDS label and auxiliary XML. This is the preferred reduced baseline because it is a source-published product, not a locally resampled derivative.
2. **Quality-mask CI:** add the global data-quality raster and its metadata only when a job tests those semantics. Verify its label and spatial correspondence before treating it as a mask.
3. **High-resolution CI:** retain the full global 512-ppd product for explicit qualification. For a geographically bounded test, evaluate one official 512-ppd tile and its corresponding label/XML rather than restoring the global mosaic.

The reduced profiles are candidates only. No reduced cache has been created, and no routine CI job currently consumes one. Before implementation, inspect the acquired PDS labels, verify dimensions/projection/scaling, and decide which tests actually require the quality product. Use distinct immutable cache keys for distinct source bundles; avoid generating downsampled files until their scientific semantics and reproducibility are tested.

## Integrity and retention limitations

The upstream directory listing publishes file sizes but not publisher-signed SHA-256 checksums. Therefore, the workflow records hashes from the first successful HTTPS acquisition and verifies those same hashes on later cache restores. This detects cache corruption, but does not independently authenticate the first download against a publisher-provided digest.

GitHub Actions cache is a convenience for reuse, not archival storage. Its default inactivity retention is seven days and its default repository-wide allowance is 10 GB. The JP2 alone is approximately 5.46 GB. Cache eviction or expiry may require another manual acquisition run. No paid storage expansion is configured or assumed.

GitHub Free artifact storage is smaller than this dataset, so the workflow does not attempt to upload the full raster as a run artifact. For durable long-term archival, a separately approved storage destination and budget decision would be required.

## Scientific boundary

Successful acquisition and checksum verification do not establish that the JP2 decoder, PDS scaling, no-data handling, quality-mask interpretation, interpolation, or terrain intersection is correct. Those remain separate qualification tasks.

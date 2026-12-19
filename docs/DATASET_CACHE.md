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

## Acquisition

Run the **SLDEM2015 dataset acquisition** workflow manually on the `main` branch. It is intentionally not triggered by pushes or pull requests. The job downloads the products only when its exact cache key is absent, validates published archive byte counts, computes SHA-256 hashes, and writes `manifest.json` and `SHA256SUMS`.

Cache key:

`sldem2015-global-512ppd-v1`

A future workflow can restore the same cache key and path using the pinned `actions/cache` action. The dataset directory is `data/sldem2015-global-512ppd/` and is git-ignored so the raster is never committed to source control.

## Integrity and retention limitations

The upstream directory listing publishes file sizes but not publisher-signed SHA-256 checksums. Therefore, the workflow records hashes from the first successful HTTPS acquisition and verifies those same hashes on later cache restores. This detects cache corruption, but does not independently authenticate the first download against a publisher-provided digest.

GitHub Actions cache is a convenience for reuse, not archival storage. Its default inactivity retention is seven days and its default repository-wide allowance is 10 GB. The JP2 alone is approximately 5.46 GB. Cache eviction or expiry may require another manual acquisition run. No paid storage expansion is configured or assumed.

GitHub Free artifact storage is smaller than this dataset, so the workflow does not attempt to upload the full raster as a run artifact. For durable long-term archival, a separately approved storage destination and budget decision would be required.

## Scientific boundary

Successful acquisition and checksum verification do not establish that the JP2 decoder, PDS scaling, no-data handling, quality-mask interpretation, interpolation, or terrain intersection is correct. Those remain separate qualification tasks.

# Contributing

- Read `AGENTS.md` before changing files.
- Keep this repository independent of downstream products, private datasets, and private research workflows.
- Do not add photographs, observation ledgers, raw terrain rasters, binary SPICE kernels, or credentials.
- Cite primary sources for scientific constants and preserve unresolved metadata as unresolved.
- Preserve explicit frame, unit, time-scale, and coordinate-convention contracts.
- Add deterministic synthetic tests for numerical behavior and label their evidence boundaries.
- Do not claim real-kernel, raster-decoder, photogrammetry, or other real-data validation without recorded evidence.
- Keep dependencies optional and pinned where practical. Do not vendor third-party code without license/provenance review.
- Use least-privilege CI, pin actions to verified full commit SHAs, and do not expose secrets to untrusted pull-request code.

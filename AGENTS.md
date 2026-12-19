# Repository guidance

## Scope

Lunar Terrain Core is a standalone scientific geometry library. Keep it limited to reusable observer, camera, coordinate-grid, and sparse terrain-intersection primitives.

Never add downstream product content, private correspondence, private research notes, image collections, observation ledgers, source-photo derivatives, commercial plans, or manufacturing-specific code. Do not copy private project history or metadata into this repository.

## Engineering rules

- Preserve explicit units, frames, time scales, coordinate conventions, and provenance.
- Do not infer a latitude convention when source metadata leaves it unresolved.
- Do not silently mix DE421 ME, `MOON_ME`, `IAU_MOON`, or `MOON_PA`.
- Keep raster decoding, no-data masks, and interpolation responsibilities explicit.
- Synthetic tests establish only synthetic behavior; never report them as real-data validation.
- Read upstream labels/documentation before changing scientific constants.
- Keep third-party source code out unless license and notices are separately reviewed.
- Do not add AI authorship or collaborator attribution to project records.
- Do not merge or release unreviewed changes.

## Tool economy and cost control

- Prefer direct repository APIs, local checks, cached artifacts, and public primary sources.
- Avoid redundant polling, repeated downloads, and unnecessary matrix expansion.
- Do not incur charges, purchase credits, enable paid services, or start paid compute without explicit approval.
- If an operation has material or uncertain cost, stop and explain before proceeding.
- Never reduce provenance, security, or validation requirements merely to save cost.

## Documentation

Keep `PLAN.md` and `PROGRESS.md` current. Record commands, outcomes, and limitations. Separate completed work from proposed work.

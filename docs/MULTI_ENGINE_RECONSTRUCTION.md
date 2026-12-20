# Multi-engine lunar reconstruction and rendering plan

## Purpose and repository boundary

Define a reproducible, engine-neutral route from measured lunar terrain and observer geometry to high-resolution render integrations. This document is an architecture plan, not a claim that image reconstruction, real terrain intersections, atmospheric fitting, or any engine integration has been completed.

The core library remains a small scientific geometry package. Engine adapters are optional downstream consumers; no Blender, Unreal Engine, Unity, or Godot SDK becomes a mandatory dependency. Image-specific observation records, source photographs, EXIF, private research, and per-image fitted parameters belong in a separately controlled reconstruction project, not this public reusable core.

## Scientific decomposition

Keep these layers separate and versioned:

1. **Measured shape** — source DEM/stereo product, grid definition, datum/frame, units, scale/offset, no-data policy, source hashes, and known uncertainty.
2. **Derived geometry** — mesh/heightfield tiles, triangulation, normals, simplification, stitching, and any interpolation. Every derivative records its source and algorithm version.
3. **Synthetic geometry** — procedural craters, boulders, ejecta, or other detail, stored separately from measured terrain and explicitly labelled as synthetic.
4. **Observer and camera** — body-fixed position/orientation, camera intrinsics, projection, lens distortion if known, and coordinate/time conversion provenance.
5. **Illumination and environment** — Sun direction, lunar shadowing, Earthshine where justified, and the terrestrial atmospheric path between Moon and camera.
6. **Rendering** — engine/version, renderer, material model, color management, sampling, output dimensions, and deterministic seed/configuration.

A higher pixel count is not evidence of higher geometric accuracy. Preserve native source resolution and uncertainty; use supersampling only as a documented rendering choice. Do not use procedural detail or AI/super-resolution output as measured terrain.

## Reconstruction of the 48-image colour sequence

The 48-image artwork is ordered by colour gradation, not chronology. The photographs were made from different locations in Italy over roughly a decade, with different cameras/settings and subsequent Photoshop processing. They are therefore not a calibrated photometric dataset.

The simulation must explain plausible contributing conditions without treating the displayed colours as ground-truth spectra. Candidate terrestrial effects include lunar altitude and airmass, wavelength-dependent Rayleigh/Mie scattering, aerosol/dust/volcanic material, humidity, thin cloud, pollution, horizon extinction, twilight/sunset background, and atmospheric refraction near the horizon. The lunar-eclipse case requires a distinct Earth-atmosphere transmission and umbral illumination model; it must not be approximated by ordinary low-altitude lunar reddening.

Maintain an external, evidence-backed per-image observation ledger. For each image, capture only what is verified: source identity, date/time and time standard, location/coordinates and elevation, camera/lens/sensor, exposure/ISO/aperture/focal length, crop/processing history, Moon altitude/azimuth/phase/libration, Sun altitude/azimuth, weather/aerosol/cloud evidence, and uncertainty. Preserve unknowns as unknown; never infer exposure time from a moonrise/sunset alignment. Record both original capture conditions and any later image processing separately.

Use a layered calibration strategy:
- First reproduce geometry and apparent disc orientation/scale.
- Then solve astronomical illumination and phase/eclipsing geometry.
- Then test atmospheric transmission against independent meteorological/aerosol evidence.
- Finally reproduce camera response, white balance, exposure, tone mapping, and known post-processing.
- Compare simulated output with source images using documented metrics and colour-managed viewing conditions; do not tune only by visual impression.

## Engine integration strategy

### Shared contract

The core should export engine-neutral data and metadata: double-precision body-fixed vertices/coordinates, indexed triangles or heightfield tiles, normals when valid, bounds, source/uncertainty identifiers, camera pose/intrinsics, Sun vectors, and a versioned scene manifest. Prefer a documented interchange boundary (glTF 2.0 for meshes/material basics plus a JSON sidecar for scientific frames, units, provenance, and camera/illumination metadata). Evaluate USD as an optional high-end interchange path, not the only contract.

Keep authoritative coordinates in double precision. Convert to camera-relative/local coordinates before handing geometry to GPU engines. The adapter must explicitly transform from the source lunar frame and units; never silently assume engine world axes, handedness, or metres.

All engines must consume the same canonical scene fixture and render configuration. Record engine build, renderer, GPU/driver, asset hashes, seed, colour space/OCIO configuration, exposure, tone mapper, sample count, and output dimensions. Cross-engine pixel equality is not expected because renderers differ; compare geometry/camera invariants first, then photometric outputs within stated tolerances.

### Blender

**Role:** reference authoring, inspection, scientific scene assembly, and offline reference rendering.

- Implement a Python add-on/importer that reads the neutral mesh/tile format and metadata sidecar.
- Use Blender's Python API for scene creation, camera intrinsics, transforms, lights, render settings, and reproducible batch jobs.
- Use Geometry Nodes for optional procedural detail and LOD experiments, but keep generated geometry tagged and separate from measured DEM meshes.
- Support Cycles as the physically based reference renderer and Eevee for fast iteration; record version and render-engine settings.
- Validate coordinate transforms, camera calibration, mesh normals, shadows, and colour-management settings against small deterministic fixtures.
- Do not treat a Blender project file as the scientific source of truth; regenerate it from the manifest.

### Unreal Engine

**Role:** high-throughput, real-time cinematic scenes and large-scale streamed terrain.

- Build an optional C++ plugin with editor import and runtime components; keep a Blueprint-facing API thin and data-oriented.
- Start with explicit mesh/tile ingestion and camera/Sun state import. Evaluate Procedural Mesh Component or a custom runtime mesh path before committing to engine-specific terrain systems.
- Evaluate Nanite for suitable static high-detail mesh patches, but test planetary scale, dynamic LOD, displacement, and material limitations rather than assuming it solves terrain streaming.
- Use World Partition or a purpose-built tile streamer only after the engine-neutral tile/LOD contract is stable.
- Separate physically meaningful solar direction and atmospheric transmission parameters from Unreal's artistic sky/atmosphere controls. Validate colour and exposure against a controlled reference scene.
- Pin engine minor version and plugin/API compatibility in CI or documented manual validation.

### Unity

**Role:** portable interactive viewer, repeatable runtime experiments, and a second real-time implementation.

- Package a UPM module with C# runtime/editor assemblies and a versioned import format.
- Use Mesh/MeshData and explicit tile objects initially; evaluate TerrainData only where its heightfield assumptions preserve the source grid and metadata.
- Provide URP and HDRP integration layers rather than embedding pipeline-specific shaders in the core package.
- Keep large-world precision in the adapter using camera-relative rendering/local origins; test floating-origin transitions and deterministic tile seams.
- Use ScriptableObjects only as editor conveniences; retain a plain-text/JSON manifest as the canonical reproducibility record.
- Validate camera projection, colour space, exposure, shadowing, and renderer-specific differences using shared fixtures.

### Godot

**Role:** open, lightweight, scriptable reference viewer and accessible integration target.

- Begin with a GDScript importer and ArrayMesh/SurfaceTool path for small fixtures; use MultiMesh for repeated synthetic rocks where appropriate.
- Consider a GDExtension only if profiling shows the pure engine API is insufficient for tile decoding, mesh generation, or streaming.
- Keep RenderingDevice/shader code optional and version-gated; avoid binding the scientific core to a specific Godot renderer.
- Implement camera-relative coordinates and explicit conversion to Godot's world-axis/handedness conventions.
- Record Godot version, renderer (Forward+/Mobile/Compatibility), shader settings, and colour-management configuration in the render manifest.

## Recommended staged implementation

1. **Resumable raster work:** split processing into deterministic geographic windows/tiles. Derive tile IDs from source hashes, grid, window coordinates, algorithm/version, and parameters. Write to temporary outputs; validate dimensions, metadata, and checksums; atomically promote completed tiles. On resume, skip only outputs whose manifest and checksum validate. Aggregate only verified tiles. GitHub Actions artifacts may carry short-lived CI outputs; do not use Actions cache as the sole durable checkpoint store.
2. **Neutral geometry prototype:** read a small, explicitly selected DEM window with no-data-aware sampling and convert it into a double-precision mesh. Preserve source pixel centres, radial conversion, frame, and bounds.
3. **Geometry validation:** test vertex-to-source sample correspondence, grid edges, no-data boundaries, normals, winding, and coordinate transforms. Compare mesh-derived ray intersections with the existing analytic/sparse reference where applicable.
4. **Blender reference adapter:** import the neutral fixture, recreate camera and illumination, and produce deterministic baseline renders.
5. **Real-time adapters:** implement Unity and Godot small-fixture importers, then Unreal plugin ingestion. Reuse the same neutral asset/manifest and validation fixtures.
6. **Tiled LOD:** add quadtree/geographic tile selection, screen-space error, seam stitching, and memory budgets in the neutral layer; benchmark engine adapters separately.
7. **Atmospheric and colour model:** implement an engine-independent parameter model and reference calculations first. Add renderer-specific material/volume adapters only after model behaviour is tested.
8. **48-image reconstruction:** populate the separate evidence ledger, fit each image's geometry and environmental parameters with uncertainty, and render controlled comparisons. Do not imply that one atmospheric model explains all 48 without per-image evidence.

## Acceptance gates

- No engine adapter silently changes units, frames, handedness, camera intrinsics, or time scales.
- Every generated asset can be traced to source hashes and algorithm/configuration versions.
- Measured and synthetic geometry remain distinguishable.
- Resume mode is idempotent: interrupted runs neither corrupt completed tiles nor accept partial outputs.
- Shared geometry fixtures pass in every adapter before renderer-specific tuning.
- Atmospheric parameters are independently represented from engine art controls.
- Higher-resolution output is labelled as rendering resolution, not terrain resolution or measurement accuracy.
- Real-data claims require independent source/metadata checks and documented validation; synthetic CI alone is insufficient.


## Priority-aware restoration scheduling (downstream CI)

The restoration queue is a downstream reconstruction-project concern, not a new responsibility for this public geometry core. Keep the 48-image source inventory, image identifiers, photographs, EXIF, observation ledger, user-specific priorities, and fitted reconstruction parameters outside this repository. This document defines only the engine-neutral scheduling contract and integration requirements.

### Ordering model

Maintain two independent orderings:

- **Canonical sequence:** immutable artist/source sequence identifier. It is provenance, not execution order.
- **Run priority:** a per-run scheduling value supplied by an explicit selection or a downstream queue manifest. It must never rewrite canonical sequence or evidence records.

Recommended deterministic sort key:

1. Explicitly selected image IDs, in the order supplied by the user.
2. Remaining eligible work by descending numeric priority.
3. Within equal priority, stable canonical sequence and then stable image ID.

Aging/fairness may promote repeatedly deferred work, but must be deterministic and recorded in the run manifest. A priority update affects pending work only; it must not invalidate or reorder already completed outputs.

### Job stages and dependencies

Represent each image as a dependency graph rather than one opaque render job:

1. **Source validation** — verify source identity, content hash, required metadata, and permitted access.
2. **Preview** — produce a bounded, low-cost diagnostic output from currently verified inputs.
3. **Geometry preparation** — generate or retrieve neutral geometry with source and algorithm fingerprints.
4. **Condition/model preparation** — load only verified observation parameters; unknown conditions remain unknown.
5. **Engine render** — run Blender, Unreal Engine, Unity, or Godot as independent targets.
6. **Validation/publication** — validate output dimensions, metadata, checksums, and provenance before marking a stage ready.

A preview may run before full geometry only when its declared input contract permits it. A high-resolution render must wait for all required dependencies. Engine outputs are separate targets: a successful Blender render must not be blocked by an unavailable Unity or Unreal toolchain.

### Queue record and state model

The downstream project should own a versioned JSON queue manifest. Each record should contain only the downstream image key, immutable canonical sequence key, requested priority, requested targets, dependency fingerprints, attempt count, and stage states. The public core must not define or store the 48 actual records.

Suggested states are `pending`, `ready`, `running`, `succeeded`, `failed`, and `blocked`. Record a concise failure class and retryability separately from state. A retry must not convert an invalid or provenance-mismatched artifact into a success.

### Checkpoint and resume contract

- Derive a stage fingerprint from source content hashes, stage/algorithm version, configuration, dependency fingerprints, and target engine/version where applicable.
- Write outputs to a temporary path; validate them; atomically promote only complete outputs.
- A checkpoint is reusable only when its manifest schema, fingerprint, file existence, and checksum all validate.
- Resume from the first incomplete or invalid stage. Preserve valid earlier stages and isolate failures to the affected image/engine target.
- Persist durable checkpoints in the downstream project's chosen artifact/object store. GitHub Actions artifacts are suitable for short-lived run handoff; their retention is not a durable project database. Actions cache is for reproducible source/dependency caches, not authoritative result state.
- Use a run-scoped concurrency group or equivalent lock for queue-state updates. Avoid concurrent writers overwriting each other's status snapshots.

### Workflow inputs and resource controls

The downstream workflow should accept:
- an explicit ordered list of image keys (optional);
- priority mode (`selected-first`, `priority`, or `canonical`);
- output level (`preview` or `full`);
- requested engine targets;
- bounded worker count and optional per-engine resource limits;
- resume policy and a queue-manifest revision.

Validate all inputs against the downstream manifest before scheduling. Default to preview and conservative concurrency. Do not assume that four engine builds can safely run in parallel on one runner; measure memory, disk, GPU, and licence/tool availability first. Do not silently start paid or hosted engine services.

### Acceptance tests before enabling the queue

Use synthetic fixture IDs, never the real 48-image inventory, in this public repository or its CI. The downstream implementation should test:

- explicit selection order and deterministic tie-breaking;
- canonical order remains unchanged after priority edits;
- pending-only reprioritization;
- dependency blocking and independent engine targets;
- fair promotion without starvation;
- successful checkpoint reuse and invalid-checkpoint rejection;
- interruption between temporary write and atomic promotion;
- one-image/one-engine failure isolation and bounded retry;
- concurrent queue-state update protection;
- summary counts that reconcile exactly with all scheduled records.

### Rollout

1. Implement and unit-test the scheduler in the separate reconstruction project using synthetic fixture records.
2. Add a dry-run mode that prints the resolved queue without launching renderers.
3. Add preview-only jobs and validate artifact/checkpoint resumption.
4. Integrate Blender as the first reference target; add Unity and Godot, then Unreal, as separately gated targets.
5. Enable bounded parallelism only after resource measurements and deterministic replay tests.
6. Connect the private 48-image inventory only in its controlled project, after source identity and evidence-ledger policy are established.

This is a design contract only. No priority scheduler, image inventory, restoration worker, or engine integration is implemented in Lunar-Terrain-Core.

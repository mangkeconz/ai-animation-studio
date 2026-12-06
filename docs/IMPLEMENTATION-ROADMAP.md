# Implementation Roadmap

## Current status

- **Phase 1 — Audit and architecture:** complete. Repository and toolchain were inspected read-only.
- **Phase 2A — Documentation finalization:** approved scope; completion is recorded in [DEVELOPMENT-LOG.md](DEVELOPMENT-LOG.md).
- **Phase 2B onward:** not started. No application source, package manifest, runtime configuration, or tests have been created.

## Phase 2B — Application foundation

1. Agree on exact files and candidate package versions. Before installing, verify React/R3F major compatibility, inspect peer dependencies for React, R3F, Drei, and Three.js, and audit licenses for the direct and transitive dependency tree. Record the selected version set and start a third-party notices inventory; stop if compatibility or licensing is unresolved.
2. Create the minimal React + TypeScript + Vite application and local Node.js API.
3. Keep the backend on `127.0.0.1`; add origin/CSRF controls, request limits, health/status, and explicit toolchain diagnostics.
4. Add type-check, lint/test, and build commands. Do not add AI providers, Remotion, FFmpeg, or database dependencies.
5. Verify the UI and backend work with Blender unavailable; verify configured Blender status without running asset-generation jobs.

**Exit criteria:** repeatable install/build/test instructions, successful type-check/build/tests, local API boundary tests, and documented approval before asset-writing features.

## Phase 3 — Project and asset manager

- Create/open/save the versioned `project.json` contract in [DATA-CONTRACTS.md](DATA-CONTRACTS.md) under a configurable user-data location outside the application bundle and source repository. Do not select a fixed external location or default without user approval.
- Store project manifests, user assets, and render outputs within each external project folder; keep project asset paths relative and validate references and containment. Repository-managed application/example assets are separate from user project assets.
- Add safe import, asset metadata, missing-asset reporting, and project relocation checks.
- Define atomic writes, backup behavior, and explicit schema migration before modifying existing projects.

**Exit criteria:** round-trip project tests, invalid-manifest/path tests, relocation test, and no loss/overwrite of user data.

## Phase 4 — Read-only 3D workspace

- Add a Three.js viewport through React Three Fiber and Drei.
- Load and inspect a test GLB, with camera controls and clear unsupported/missing-asset errors.
- Keep the current Mang Kecon reference and any future mesh as draft until the user approves the design.

**Exit criteria:** stable GLB preview and viewport tests; no Blender automation required yet.

## Phase 5 — Blender integration

- Resolve Blender only through explicit configuration such as `BLENDER_PATH`; verify `--version`.
- Implement only repository-owned, allowlisted operations with `shell: false`, structured JSON input, unique job directories, timeouts, bounded logs, and validated outputs.
- Save new `.blend` versions as editable sources and GLB as preview artifacts; never silently overwrite approved files.
- Test against the configured Blender 5.3.0 installation. Its `bpy` and basic glTF operators were checked on the host, but no project pipeline has been tested.

**Exit criteria:** operation allowlist, path/process security tests, `.blend`/GLB output validation, and explicit user review/approval.

## Later phases

6. Environment and scene builder.
7. Animation, audio, and timeline.
8. AI provider adapters (optional, after provider terms, privacy, output-rights, licensing, cost, and secret-storage review).
9. Video composition, rendering, and encoding decision gate:
   - Compare Blender, Remotion, FFmpeg, and split-pipeline options; select none until compatibility, license, and user review are complete.
   - If considering Remotion, verify current license and eligibility for individual/company status, team size/seats, commercial use, automated rendering product/service, render volume, and deployment/distribution.
   - Evaluate FFmpeg only as a candidate; inspect the exact Windows build, provenance, configuration/codecs, applicable LGPL/GPL obligations, codec patent/licensing questions, and redistribution permissions.
   - Benchmark representative target workloads on Windows hardware: CPU/GPU, peak RAM/VRAM, disk capacity/throughput, estimated and measured render duration, and output/intermediate storage.
   - Define preview-quality tiers and required progress, cancellation, failure reporting, and resource limits.
   - **Review gate:** document test hardware/workloads, benchmark and license evidence, distribution implications, and obtain user approval before selecting or integrating a renderer/encoder.
10. Release readiness: choose and review Windows packaging only after the app runtime and renderer are known; verify binary provenance and redistribution terms; complete third-party notices, backup/restore, performance QA, and release review.

## Deferred decision review gates

- **Dependency versions and licenses — Phase 2B, before install:** peer compatibility and full direct/transitive license review must be recorded before dependency installation. Re-audit when the resolved dependency tree changes and before distribution.
- **AI providers — Phase 8, before adapter implementation:** review cost, terms, privacy/retention, output rights, licensing, and credential storage; keep the feature optional.
- **Renderer, Remotion, FFmpeg, and performance — Phase 9, before selection:** complete the evaluations and user review listed above. No renderer, FFmpeg build, or Remotion usage is selected by this roadmap.
- **Windows packaging — Phase 10, before packaging/release:** assess runtime format, binary provenance, redistribution, licensing notices, and supported Windows environment; get approval before packaging.
- **SQLite — only after the JSON/filesystem foundation is tested:** state the unmet query/transaction/scale need and obtain approval before adding a database or migration.

Each phase ends with focused tests, an updated development log/checkpoint, and user approval before risky operations. No install, migration, asset generation, or runtime feature is authorized by this roadmap alone.

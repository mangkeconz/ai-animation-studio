# Development Log

## 2026-12-06 — Phase 2A final documentation consistency fix

- Clarified that the source repository may contain application-managed assets/examples, while user projects, manifests, render outputs, and user assets belong in an externally configurable location outside the repository and application bundle. No specific location or default path was selected.
- Aligned the architecture, roadmap, data contract, design supplement, and asset-pipeline documentation on that separation.
- Phase 2B and later phases remain not started. Documentation only; no application source, dependency, runtime configuration, database, or Blender asset was changed.

## 2026-12-05 — Phase 2A documentation remediation

- Restored explicit pre-install React/R3F/Drei peer-compatibility and direct/transitive dependency-license review gates.
- Added deferred Remotion eligibility/licensing, Windows rendering performance/resource, FFmpeg binary/licensing/redistribution, and Windows packaging evaluation criteria.
- Mapped deferred choices to Phase 2B, 8, 9, or 10 review gates without selecting dependencies, providers, renderer, FFmpeg build, database, or packaging.
- Removed the duplicate top-level heading from the implementation roadmap.
- Documentation only; no source, runtime configuration, dependency, package manifest, asset, or database was changed or created.

## 2026-12-05 — Phase 2A documentation finalization

- Finalized the approved baseline: React + TypeScript + Vite; Three.js through React Three Fiber and Drei; local Node.js backend on loopback; versioned JSON manifest plus filesystem assets; explicit Blender executable configuration.
- Confirmed `.blend` as editable source and `.glb` as preview/delivery format. AI provider integrations, Remotion, FFmpeg, and SQLite remain deferred/not required for the foundation.
- Consolidated the initial project contract in `DATA-CONTRACTS.md` with integer `schemaVersion: 1`; legacy underscore-named docs now direct readers to the canonical hybrid documents.
- Clarified that Mang Kecon is the official name while the reference design and character profile remain draft pending user approval.
- Recorded the host checks: Node.js 26.13.1, npm 11.20.0, Git 2.56.0.windows.4, system Python 3.12.10, Blender 5.3.0 at the configured path. Blender's embedded Python imported `bpy`; basic glTF operators were present. This does not validate a project pipeline.
- No application code, package manifest, runtime config, dependency, or Blender asset-generation script was created or run. No assets were changed.

## 2026-12-05 — Initial architecture proposal

- Established the 3D Voxel / Pixel Art direction and hybrid production approach.
- Proposed the web editor and Blender automation boundaries.
- Implementation remained pending approval and toolchain verification.

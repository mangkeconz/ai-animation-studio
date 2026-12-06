# Phase 1 Design Supplement — Finalized Decisions

This supplement records the approved architecture decisions for documentation consistency. It does not create an application or authorize dependency installation.

## Approved foundation

- Frontend: React + TypeScript + Vite.
- 3D viewport: Three.js through React Three Fiber and Drei.
- Backend: local Node.js service bound to `127.0.0.1` by default.
- Persistence: one versioned JSON project manifest plus binary assets in the project filesystem. SQLite is not needed for the foundation.
- Blender: invoked only by the backend with an explicitly configured executable, `shell: false`, and allowlisted repository-owned operations.
- `.blend` remains the editable source; `.glb` is the preview/delivery format.
- AI provider integrations, Remotion, and FFmpeg are deferred.

See [ARCHITECTURE-HYBRID.md](ARCHITECTURE-HYBRID.md), [DATA-CONTRACTS.md](DATA-CONTRACTS.md), and [SECURITY-AND-SAFETY.md](SECURITY-AND-SAFETY.md) for the canonical detail.

## Planned project data layout

Repository-managed application assets and examples are distinct from user project data. Each user project, including its manifest, user assets, and render outputs, belongs outside the application bundle and source repository in an externally configurable location. No specific external location or default path has been selected.

```text
<configured-user-data-location>/
└── <project-folder>/
    ├── project.json
    ├── assets/
    │   ├── characters/
    │   ├── environments/
    │   ├── animations/
    │   └── other/
    └── renders/
```

This is a target layout, not a folder structure that currently exists. Project files remain external user data and must not be stored in the repository's application/example asset directories.

## Host verification record

On 2026-12-05, the development host reported Node.js 26.13.1, npm 11.20.0, Git 2.56.0.windows.4, system Python 3.12.10, and Blender 5.3.0 at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. Blender's embedded Python 3.13.13 imported `bpy`, and basic glTF import/export operators were available. `BLENDER_PATH` was not set at audit time.

These checks do not prove dependency compatibility, project integration, or a successful Blender export. No project scripts were run.

## Deferred choices and decision gates

- **React/R3F/Drei version set — Phase 2B, before installing dependencies.** Select candidate React, React DOM, React Three Fiber, Drei, Three.js, and TypeScript versions as a compatible set. React Three Fiber major versions are tied to React major versions; prior guidance paired R3F v8 with React 18 and R3F v9 with React 19, but this is a version-specific snapshot, not a permanent guarantee. At selection time, verify the current official R3F compatibility guidance and inspect the declared `peerDependencies` for every candidate package, especially Drei against React, R3F, and Three.js. Stop before installation if peer ranges conflict or are ambiguous; record the chosen versions and evidence in the implementation decision.
- **Third-party dependency license audit — Phase 2B before installation, then on dependency changes and before release.** Review the license and redistribution terms for every direct and transitive dependency in the proposed resolved dependency tree. Verify package metadata against the actual license text and notices; identify copyleft, attribution, source-disclosure, trademark, patent, and redistribution obligations where applicable. Maintain a third-party notices inventory with package name, version, license, source, and required notice/attribution. Recheck it whenever dependency resolution changes and include required notices in the eventual distribution. Do not install a candidate set until this review has no unresolved blockers.
- **Remotion license and eligibility — Phase 9, before choosing or integrating a renderer.** Remotion is not selected. If it is considered, verify its current official license/pricing terms at that time, including individual/company eligibility, team size and seats, commercial use, use inside an automated rendering product or service, render volume, and distribution/deployment model. Record the applicable terms and obtain user approval before adoption; do not rely on historical pricing or eligibility summaries.
- **Rendering performance/resources — Phase 9, before committing to a render architecture.** Define representative Windows 11 hardware and workload profiles. Measure CPU/GPU use, peak RAM and VRAM where relevant, disk space and throughput, and render duration for target resolution, frame rate, and clip lengths. Estimate output/intermediate storage. Evaluate preview-quality tiers, progress reporting, and cancellation behavior. Review benchmark results and limits before selecting Blender, Remotion, FFmpeg, or a split pipeline.
- **Windows packaging and FFmpeg distribution — Phase 9 evaluation; Phase 10 release gate.** Do not select or bundle FFmpeg now. Before video export, compare user-provided versus bundled binaries; identify the exact Windows build/source and provenance; inspect its configuration and included codecs; review applicable FFmpeg LGPL/GPL obligations, codec patent/licensing concerns, and redistribution permissions. Decide Windows packaging only after the app runtime and renderer are known. Before release, approve the packaging/distribution model and include all required third-party notices; unresolved legal or provenance questions block distribution.
- **AI provider integration — Phase 8, before implementing an adapter.** Evaluate provider terms, privacy/data retention, output rights, licensing, cost, and OS-backed secret storage. Keep provider support optional and require user review before generated content is accepted.
- **Database adoption — only after the JSON/filesystem foundation is evaluated.** JSON manifests and project-relative files remain the approved initial choice. Reconsider SQLite only if measured query, transaction, or scale requirements cannot be met reasonably; document the need and obtain approval before adding a database or migration.
- **Runtime packaging — Phase 10, after the local web application foundation is verified.** Compare local web app and desktop packaging options against Windows support, update, filesystem, security, and distribution requirements; record the choice and review it before packaging work.
- Keep the Mang Kecon name official but the visual reference/design in draft until separate user approval.

These gates preserve the approved architecture and defer implementation choices; they do not authorize dependency installation, renderer selection, database adoption, or packaging. Follow phase order and review criteria in [IMPLEMENTATION-ROADMAP.md](IMPLEMENTATION-ROADMAP.md).

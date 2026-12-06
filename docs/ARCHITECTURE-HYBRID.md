# AI Animation Studio — Hybrid Architecture

**Status:** Approved architecture baseline — Phase 2A documentation finalized
**Project root:** `C:\Users\Lenovo\Projects\ai-animation-studio`
**Development:** Windows + VS Code + GitHub Copilot
**Visual direction:** 3D Voxel / Pixel Art
**Primary character:** Mang Kecon
**Production model:** Hybrid — browser-based editor + Blender automation

## 1. Product vision

A local-first studio for creating short animated stories with reusable voxel characters, environments, scenes, and audio. The browser UI is the control center; a local Node.js backend owns project filesystem access and starts Blender only for approved operations. The application is not implemented yet.

## 2. Architectural decisions

| Area | Proposed choice | Responsibility |
|---|---|---|
| UI | React + TypeScript + Vite | Local studio interface |
| 3D viewport | Three.js + React Three Fiber + Drei | Interactive preview, camera, lights, object selection |
| Project data | Versioned JSON manifest + TypeScript contracts | Project and entity metadata; binary assets stay in files |
| 3D authoring | Blender + Python scripts | Meshes, materials, rigging, animation, export |
| Blender bridge | Node.js child process, allowlisted repository scripts | Run Blender in background; capture status/logs |
| Project storage | Local filesystem | Projects, assets, metadata, renders |
| Tests | To be selected with the implementation toolchain | Unit and integration tests |
| AI providers, video composition, encoding | Deferred | No provider, Remotion, or FFmpeg integration in the foundation |

React, TypeScript, Vite, Three.js, React Three Fiber, Drei, Node.js, and Blender are approved architectural choices. Package versions and licenses must still be checked before dependency installation. No project dependencies are installed.

Before any frontend dependency installation, choose React/R3F/Drei/Three.js versions as a set, confirm the React and R3F major pairing against current official guidance, and inspect peer dependency ranges (including Drei). Audit direct and transitive package licenses and required notices before installation; maintain and refresh a third-party notices inventory when the resolved dependency tree changes and before release. Detailed review gates are in [PHASE_1_DESIGN_SUPPLEMENT.md](PHASE_1_DESIGN_SUPPLEMENT.md) and [IMPLEMENTATION-ROADMAP.md](IMPLEMENTATION-ROADMAP.md).

The host toolchain was inspected on 2026-12-05: Node.js 26.13.1, npm 11.20.0, Git 2.56.0.windows.4, system Python 3.12.10, and Blender 5.3.0. The configured Blender executable is `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. Set `BLENDER_PATH` explicitly in the eventual runtime environment; it was not set during the audit. Blender's embedded Python 3.13.13 imported `bpy`, and basic glTF import/export operators were present. This is an environment check, not a project pipeline test.

## 3. System boundaries

### React / Three.js layer
- Dashboard and project navigation.
- Character library and asset browser.
- Interactive preview viewport.
- Scene and timeline editing UI.
- Sends validated jobs to the local backend.
- Does not store API secrets in browser code.

### Local Node.js backend
- Owns filesystem access and project operations.
- Binds to `127.0.0.1` by default; do not expose it to a LAN without an approved security review.
- Validates every request and file path.
- Runs only approved Blender scripts and approved command arguments.
- Tracks job state, logs, output files, and errors.
- Keeps provider credentials on the server side or in OS-supported secret storage.

### Blender worker
- Runs in background mode for scripted tasks.
- Reads versioned input JSON.
- Creates a new versioned `.blend` source and exports GLB for browser preview where appropriate.
- Writes structured result metadata and logs.
- Does not accept arbitrary shell commands from the UI.

### AI provider adapters
- Common interface for prompt/image/audio/video providers.
- Provider-specific credentials remain server-side.
- AI outputs are treated as drafts until reviewed and approved.

## 4. Data flow

1. User opens a local project in the React UI.
2. UI loads project and asset metadata from the local backend.
3. User edits Mang Kecon configuration or creates a scene.
4. UI sends a validated operation request to the backend.
5. Backend validates project scope, operation type, and paths.
6. For a 3D operation, backend launches Blender in background mode with a known Python script and a JSON input file.
7. Blender saves `.blend` and/or exports GLB plus a result manifest.
8. Backend records job completion and output paths.
9. UI refreshes asset metadata and previews the exported result.
10. Later, scene/timeline data is composed and rendered to MP4.

## 5. Planned repository and project data layout

This is a target layout, not a report of files that currently exist. The source repository contains application code, documentation, Blender scripts, and application-managed assets or examples. User project data—including project manifests, render outputs, and user-owned assets—must be stored outside the application bundle and source repository in an externally configurable data location. No specific external location or default path is selected.

```text
ai-animation-studio/
├── .github/
│   └── copilot-instructions.md
├── docs/
│   ├── ARCHITECTURE-HYBRID.md
│   ├── DATA-CONTRACTS.md
│   ├── ASSET-PIPELINE-HYBRID.md
│   ├── AI-PROVIDER-GUIDE-HYBRID.md
│   ├── SECURITY-AND-SAFETY.md
│   ├── IMPLEMENTATION-ROADMAP.md
│   └── DEVELOPMENT-LOG.md
├── prompts/
│   └── PHASE-1-REVIEW-AND-PHASE-2-PLAN.md
├── src/
│   ├── app/
│   ├── features/
│   ├── components/
│   ├── three/
│   ├── services/
│   └── types/
├── server/
│   ├── routes/
│   ├── services/
│   ├── workers/
│   └── security/
├── blender/
│   ├── scripts/
│   ├── templates/
│   └── schemas/
├── assets/
│   ├── application/
│   └── examples/
├── tests/
└── package.json
```

The repository's `assets/` directory is for assets managed as part of the application or its examples; it is not a storage location for user projects. A user project is planned as a self-contained folder under the externally configurable user-data location:

```text
<configured-user-data-location>/
└── <project-folder>/
    ├── project.json
    ├── assets/
    └── renders/
```

The placeholder does not establish a final location or default path. Each project's manifest, user assets, and render outputs stay within its project folder and outside the source repository and application bundle. The initial storage decision is JSON plus filesystem; SQLite is not required for the foundation. The manifest contract is defined in [DATA-CONTRACTS.md](DATA-CONTRACTS.md).

## 6. Blender integration contract

- Resolve Blender executable only from explicit configuration such as `BLENDER_PATH`; do not guess arbitrary executable paths.
- Verify executable existence and run `blender --version` before enabling Blender features.
- Backend must invoke Blender with `shell: false`.
- Only allow known script identifiers mapped to repository-owned `.py` files.
- Pass input via a JSON file in a controlled job directory; do not concatenate user text into Python source or shell commands.
- Use per-job output directories and unique IDs.
- Capture stdout/stderr with size limits and timeout.
- Mark a job successful only when exit code is zero and expected output files exist.
- Never delete or overwrite a user's `.blend` file automatically.
- Keep Blender optional for app startup; the rest of the dashboard should work if Blender is unavailable.

## 7. Character asset truth

Mang Kecon is the approved character name; the visual design and reference sheet remain drafts pending user approval. No production model or rig is included in this repository. A generated 2D image is not a rigged 3D model. See [CHARACTER_IDENTITY_DECISION.md](CHARACTER_IDENTITY_DECISION.md) and [CHARACTER_BIBLE.md](CHARACTER_BIBLE.md).

## 8. Deferred decisions

- **Package versions and dependency licenses — Phase 2B, pre-install gate:** verify current React/R3F major compatibility, all relevant peer dependencies, and direct/transitive licenses before installing. Re-audit dependency changes and release notices.
- **AI provider selection — Phase 8, pre-integration gate:** evaluate terms, privacy/retention, cost, output rights, licensing, and secret storage; no provider is selected now.
- **Renderer, Remotion, FFmpeg, and performance — Phase 9, pre-selection gate:** evaluate compatibility/licensing and Remotion eligibility; audit a candidate FFmpeg Windows build and distribution terms; benchmark representative CPU/GPU, RAM/VRAM, disk, render-duration, preview-quality, progress, and cancellation requirements. No renderer or encoder is selected now.
- **Windows packaging — Phase 10, pre-release gate:** evaluate runtime format, binary provenance, redistribution/license obligations, and required notices after the runtime and renderer are known.
- **Database — after the JSON/filesystem foundation is evaluated:** reconsider SQLite only if documented query, transaction, or scale needs require it; user review is required before adoption or migration.

Blender 5.3.0 and the configured executable path were verified on the development host; runtime configuration remains explicit. Resolve other deferred decisions through tests and user approval, not assumptions. The approved implementation sequence is in [IMPLEMENTATION-ROADMAP.md](IMPLEMENTATION-ROADMAP.md).

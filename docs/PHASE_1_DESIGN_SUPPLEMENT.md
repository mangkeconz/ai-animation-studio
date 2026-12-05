# Phase 1 Design Supplement

This addendum fills gaps in the existing starter documents without replacing them. It is a design proposal only: no dependencies are installed and no application features are implemented.

## Proposed source and project layout

```text
ai-animation-studio/
├── docs/
├── prompts/
├── public/                     # App-bundled static resources only
├── src/
│   ├── app/                    # App shell, routing, composition
│   ├── domain/                 # Project, scene, timeline, asset contracts
│   ├── features/
│   │   ├── assets/
│   │   ├── characters/
│   │   ├── environments/
│   │   ├── story/
│   │   ├── timeline/
│   │   └── export/
│   ├── infrastructure/
│   │   ├── ai-providers/       # Provider-neutral interfaces and adapters
│   │   ├── persistence/        # Project and asset IO
│   │   └── rendering/          # Remotion/Three.js integration
│   ├── shared/                 # Shared UI and utilities
│   └── main.tsx
├── tests/
├── projects/                   # User data; exclude from source control
└── package.json
```

Each user project should be self-contained:

```text
<project>/
├── project.json                # Versioned manifest and entity records
├── assets/
│   ├── characters/
│   ├── environments/
│   ├── animations/
│   ├── audio/
│   └── other/
└── renders/
```

Keep generated/user data outside `public/` and the application bundle. The eventual persistence boundary must support safe path handling, missing-asset reporting, and project relocation.

## Story-to-MP4 data flow

```text
User story / brief
        |
        v
AI provider adapter (optional) ---> Draft text / concepts / voice
        |                                  |
        +---------- user review <----------+
                       |
                       v
            Story + storyboard records
                       |
                       v
             Asset Manager <---- manual import / Blender
                       |
                       v
       Scene Builder (characters + environment + camera)
                       |
                       v
    Timeline (scene, animation, audio, subtitles, frames)
                       |
             validate references/paths
                       |
                       v
          Three.js interactive preview
                       |
             user approves render
                       |
                       v
         Remotion composition / render queue
                       |
                       v
         FFmpeg encode (MP4, H.264, 1080x1920, 30 FPS)
                       |
                       v
         Output file + render metadata / QA
```

AI providers are optional and replaceable. Import, edit, preview, and export of locally available assets should remain possible when no provider is configured.

## Planned dependencies and compatibility

No versions are selected. Pin compatible versions together during the implementation milestone and confirm package peer dependencies against the chosen React version before installation.

| Component | Purpose | Compatibility / license assessment |
|---|---|---|
| React | UI and component model | Pairs naturally with Vite and React Three Fiber. MIT. |
| TypeScript | Static typing for UI and domain contracts | Works with the proposed stack. Apache-2.0. |
| Vite | Local development server and frontend build | Standard React/TypeScript tooling. MIT. |
| Three.js | 3D scene, materials, camera, and rendering primitives | Core 3D runtime. MIT. |
| React Three Fiber (`@react-three/fiber`) | React renderer for Three.js | Must pair its major version with React: current R3F docs say v8 with React 18 and v9 with React 19. MIT. |
| Drei (`@react-three/drei`) | Reusable helpers for React Three Fiber | Pin a release compatible with the selected React/R3F majors; verify its peer dependencies. MIT. |
| Remotion (`remotion`, `@remotion/*`) | Frame-based video composition and rendering | React-based and suitable for deterministic compositions, but confirm exact package/React compatibility and licensing category before adoption. Its official licensing page describes a free license for individuals and companies of up to 3 people; larger organizations and automated rendering products may require a paid license. |
| Vitest | Unit and integration test runner | Fits Vite's configuration model. MIT. |
| Blender | Authoring and exporting 3D assets | External desktop tool, not an app runtime dependency. Blender software is GPL-licensed; review distribution implications if bundling it. Exported assets have their own rights and must be tracked separately. |
| FFmpeg | Encoding final MP4 output | External executable or separately packaged tool. Build configuration determines LGPL/GPL terms; codec patent and redistribution obligations may also apply. Select and audit a specific Windows build before shipping. |

License labels above are a starting point, not legal advice. At implementation time, check the exact version's package metadata and license file, transitive dependency notices, provider terms, and the planned distribution model. Keep a third-party notices inventory. Remotion sources: [license and terms](https://www.remotion.dev/docs/license), [pricing and eligibility](https://www.remotion.dev/docs/license/pricing). R3F source: [introduction and React pairing](https://r3f.docs.pmnd.rs/getting-started/introduction).

## Risks and decisions to resolve

| Risk / open decision | Impact | Phase 1 mitigation or decision gate |
|---|---|---|
| Local browser app cannot freely read/write arbitrary folders or safely hold provider secrets | Breaks local-first projects and secure provider access | Before persistence or AI integration, choose a local host/bridge (or explicitly limit browser-only behavior); use OS secret storage and never expose keys to renderer code. |
| React, R3F, Drei, and Remotion release compatibility | Install/build failures or runtime issues | Select compatible stable versions as a set; inspect peer dependencies and build a minimal integration spike before feature work. |
| Remotion license category depends on team size and usage | Unexpected operating cost or restrictions | Determine creator seats, automated render volume, and commercial distribution; confirm eligibility with Remotion before shipping. |
| AI-generated images do not constitute rigged 3D models | Character cannot be animated as expected | Treat generated images as concepts; define GLB/glTF import, rigging, and manual fallback workflows. |
| Asset/provider rights and provenance are incomplete | Takedown or commercial-use risk | Record source, license, attribution, and provider terms for each imported/generated asset. |
| Rendering 1080 × 1920 at 30 FPS is CPU/GPU and disk intensive | Slow exports, memory pressure, and large files | Add render estimates, progress/cancel behavior, staged preview quality, and output validation in rendering milestones. |
| Windows executable packaging and FFmpeg build provenance | Installation, update, and redistribution problems | Select a supported packaging approach and audited FFmpeg build before distribution; document its notices and codecs. |
| Project schema evolves | Older projects may fail to reopen | Version the manifest and define migration behavior before storing user projects. |

## Suggested implementation sequence

1. **Foundation:** decide app hosting/persistence and supported Windows versions; pin the React/toolchain versions; establish lint, type-check, tests, and CI.
2. **Project and assets:** create/open/save versioned project manifests; import, validate, preview, and catalogue reusable assets.
3. **3D workspace:** render a sample GLB character and environment; implement camera controls and manual asset fallback.
4. **Story and scenes:** create scenes from user-authored storyboards; add and edit character/environment placements.
5. **Timeline and audio:** arrange scene/animation/audio clips in frames; support narration, music, sound effects, and subtitle timing.
6. **AI adapters:** add provider-neutral capabilities one at a time; secure credentials, surface errors, and require review before accepting generated content.
7. **Preview and export:** integrate Remotion composition and audited FFmpeg encoding; validate output dimensions, frame rate, duration, and playable MP4.
8. **Release readiness:** test project relocation/reopening, missing assets, provider-offline workflows, Windows packaging, licensing notices, and render performance.

Each stage should have a review checkpoint before moving to the next. Dependency installation and application implementation require approval after Phase 1.

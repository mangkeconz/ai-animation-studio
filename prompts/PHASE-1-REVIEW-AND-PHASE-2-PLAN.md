# GitHub Copilot Agent Prompt — Review Phase 1, Plan Phase 2

You are working in:
`C:\Users\Lenovo\Projects\ai-animation-studio`

The user uses VS Code + GitHub Copilot and selected the hybrid architecture:
- React + TypeScript + Vite.
- Three.js + React Three Fiber + Drei for interactive preview.
- Blender Python scripts invoked in background mode by a local backend.
- Local-first storage, provider-independent AI adapters.
- Primary character: Mang Kecon.
- Future video target: vertical 1080x1920, 30 FPS, MP4 H.264.

## Task
1. Perform a READ-ONLY repository inventory, including hidden files, Git status, package manifests, existing source files, and existing docs.
2. Read the existing `README.md`, `docs/PROJECT_PLAN.md`, and `prompts/PHASE-1-PLANNING.md`.
3. Read the new architecture docs in `docs/` and `.github/copilot-instructions.md`.
4. Compare current files with the proposed architecture. Identify conflicts, duplicates, missing information, and decisions that still need user input.
5. Check toolchain availability only: `node --version`, `npm --version`, `git --version`, Blender executable availability and `blender --version`. Do not install anything.
6. Produce a report and a Phase 2 implementation plan with exact files, dependencies, tests, and risks.

## Hard constraints
- Do not edit, create, delete, rename, or overwrite any project file.
- Do not install dependencies.
- Do not run formatters or generators.
- Do not change system settings.
- Do not launch long-running servers.
- Stop after the report and wait for user approval.

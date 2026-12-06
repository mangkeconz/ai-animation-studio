# GitHub Copilot Instructions — AI Animation Studio

## Project context
- Product: local-first AI Animation Studio for 3D Voxel / Pixel Art animation.
- Primary character: Mang Kecon.
- Target: Windows, VS Code, GitHub Copilot.
- Architecture: React + TypeScript + Vite + Three.js/R3F for UI/preview; Blender Python automation for 3D authoring and export.

## Mandatory working rules
1. Inspect the repository before editing. Never assume files or dependencies exist.
2. Preserve the starterpack and all user-created files.
3. Do not overwrite, delete, rename, or migrate existing files without explicit approval.
4. Work in small phases. Explain intended file changes before implementation.
5. Do not install dependencies, run migrations, or change system settings without approval.
6. Add tests for new behavior and run the relevant tests/build.
7. Keep API keys out of frontend code, source control, project JSON, and logs.
8. Use `shell: false`, allowlisted operations, path validation, timeouts, and bounded logs for child processes.
9. Blender must be optional at app startup. Resolve it only through explicit configuration such as `BLENDER_PATH`, then verify with `--version`.
10. Do not execute arbitrary Python or shell text received from the UI. Map operation IDs to repository-owned scripts.
11. Keep `.blend` as editable source and GLB as a preview/delivery artifact. Never silently overwrite approved versions.
12. Treat the current Mang Kecon mesh/rig as a blockout until reviewed and approved by the user.

## Workflow
- Start each task with a read-only inventory.
- Present a concise plan and exact files to be changed.
- Wait for approval before risky changes.
- Implement only the approved scope.
- Run tests and report exact results, including failures.
- Update `docs/DEVELOPMENT-LOG.md` and a checkpoint after approval.

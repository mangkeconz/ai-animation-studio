# Asset Pipeline — Hybrid

**Status:** Approved design baseline; no Blender asset-generation pipeline is implemented.

## Mang Kecon canonical asset flow

1. **Reference review:** user-approved character identity/reference and character bible. The current Mang Kecon sheet is still a draft.
2. **Blockout:** editable voxel parts with stable naming.
3. **Model refinement:** proportions, topology/part layout, material palette, accessories.
4. **Rig:** armature, parenting/weights, IK controls, facial controls as needed.
5. **Animation tests:** idle, wave, walk, point, sit/type.
6. **Export:** save a new native `.blend` version; export GLB for browser preview only after the configured Blender/exporter is validated.
7. **Preview:** load GLB into Three.js viewport.
8. **Approval:** mark asset revision approved only after user review.

## Source of truth
- `.blend` is the editable Blender source and must be retained for editable production work.
- GLB is a preview/delivery artifact, not the canonical editable source.
- PNG renders are visual previews, not editable 3D sources.
- The project JSON asset record stores stable ID, project-relative path, type, version, provenance/license notes, and approval status.
- Generated/user-owned binaries remain separate files under the project `assets/` directory in the externally configurable user-data location, outside the application bundle and source repository; never inline them in the project manifest. This is separate from application-managed assets or examples stored in the source repository.

## File naming
`mang-kecon_<asset-kind>_v<major>.<minor>.<extension>`

Examples:
- `mang-kecon_model_v001.blend`
- `mang-kecon_preview_v001.glb`
- `mang-kecon_turnaround_v001.png`

Never silently overwrite any existing or approved version; create a new version. Import/export failures must be surfaced, and an asset is not approved merely because export succeeded.

## Safety and version handling

- Blender is launched only by the local Node.js backend using an explicitly configured executable and an allowlisted repository-owned operation.
- Use a unique job/output directory and validate the expected outputs before registering them in the manifest.
- Keep user assets and prior revisions intact. Cleanup may remove only temporary files created by the current job.
- Apply project-root path validation and the process safeguards in [SECURITY-AND-SAFETY.md](SECURITY-AND-SAFETY.md).
- The configured development host has Blender 5.3.0 with basic glTF import/export operators available. No project script or end-to-end export has been tested; add a 5.3.0 integration smoke test before enabling exports.

The general categories and 2D/3D distinction are summarized in [ASSET_GUIDE.md](ASSET_GUIDE.md). This document is authoritative for the production pipeline.

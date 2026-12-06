# Data Contracts — Canonical v1

**Status:** Approved documentation baseline for the first application foundation.
**Scope:** Project metadata and local assets only. This is a documented contract, not implemented TypeScript or runtime validation.

## Persistence model

- Each project is a self-contained folder with one `project.json` manifest in an externally configurable user-data location, outside the application bundle and source repository. No specific external location or default path is selected.
- The manifest contains serializable project/entity metadata. Binary files (for example `.blend`, `.glb`, PNG, and audio) live under the project `assets/` directory and are referenced by project-relative paths.
- `schemaVersion` is an integer. The initial contract is version `1`; future incompatible changes require an explicit, backed-up migration.
- Use stable UUID strings for record IDs and ISO-8601 UTC timestamps.
- Do not store API credentials, absolute host paths, or generated binary content in the manifest.
- SQLite is not part of the initial persistence design.

## TypeScript contract sketch

```ts
export type Id = string;
export type Frame = number; // Non-negative integer.
export type Vec3 = readonly [x: number, y: number, z: number];

export interface Project {
  schemaVersion: 1;
  id: Id;
  name: string;
  createdAt: string;
  updatedAt: string;
  output: OutputSettings;
  assets: Asset[];
  characters: Character[];
  environments: Environment[];
  animations: Animation[];
  audio: Audio[];
  scenes: Scene[];
  timeline: Timeline;
}

export interface OutputSettings {
  width: number;
  height: number;
  fps: number;
}

export interface Character {
  id: Id;
  name: string;
  slug: string;
  role: string;
  personality: string[];
  visual: CharacterVisualSpec;
  assetIds: Id[];
  status: "draft" | "approved" | "archived";
}

export interface CharacterVisualSpec {
  style: "voxel" | "low-poly" | "other";
  palette: Record<string, string>;
  signatureFeatures: string[];
  referenceAssetIds: Id[];
  revision: number;
}

export interface Environment {
  id: Id;
  name: string;
  assetIds: Id[];
  lightingPreset?: string;
}

export interface Scene {
  id: Id;
  name: string;
  environmentId?: Id;
  characters: CharacterPlacement[];
  camera: CameraState;
  notes?: string;
}

export interface CharacterPlacement {
  characterId: Id;
  position: Vec3;
  rotation: Vec3;
  scale: Vec3;
}

export interface CameraState {
  position: Vec3;
  target: Vec3;
  fov: number;
}

export interface Timeline {
  durationFrames: Frame;
  tracks: TimelineTrack[];
}

export type TimelineTrack =
  | { id: Id; kind: "scene"; clips: SceneClip[] }
  | { id: Id; kind: "animation"; clips: AnimationClip[] }
  | { id: Id; kind: "audio"; clips: AudioClip[] }
  | { id: Id; kind: "subtitle"; clips: SubtitleClip[] };

export interface SceneClip {
  sceneId: Id;
  startFrame: Frame;
  durationFrames: Frame;
}

export interface AnimationClip {
  animationId: Id;
  startFrame: Frame;
  durationFrames: Frame;
  characterId?: Id;
}

export interface AudioClip {
  audioId: Id;
  startFrame: Frame;
  durationFrames: Frame;
  gain: number;
  loop: boolean;
}

export interface SubtitleClip {
  startFrame: Frame;
  durationFrames: Frame;
  text: string;
  language?: string;
}

export interface Animation {
  id: Id;
  name: string;
  characterId: Id;
  assetId: Id;
}

export interface Audio {
  id: Id;
  name: string;
  assetId: Id;
  kind: "voice" | "music" | "sfx" | "ambience";
  durationSeconds: number;
}

export interface Asset {
  id: Id;
  name: string;
  kind: "blend" | "model" | "image" | "audio" | "video" | "texture" | "other";
  relativePath: string;
  mimeType: string;
  version: number;
  status: "draft" | "approved" | "final";
  source: "manual" | "blender" | "ai" | "import";
  licenseNotes?: string;
  attribution?: string;
  createdAt: string;
  checksum?: string;
}
```

The project output settings describe intended dimensions and frame rate only. MP4/container/codec and final rendering contracts remain deferred until a renderer is selected.

## Validation invariants

- IDs are unique across the project; every reference resolves to a record of the expected kind.
- `schemaVersion` is supported. Reject unknown future versions with an actionable error; do not silently reset or downgrade a project.
- `Frame` values are finite non-negative integers; `fps`, dimensions, FOV, duration, and gain must be finite and within documented runtime limits.
- Every asset path is relative, normalized, and resolves inside the active project root. Reject absolute paths, traversal, and paths that escape through filesystem links.
- Validate the manifest at runtime on open and before write. Report invalid fields rather than silently accepting defaults.
- Persist binaries as files, not inline base64 in `project.json`.
- Never automatically delete, replace, or overwrite user assets or approved versions.
- Project writes should use a temporary file in the same project directory followed by an atomic replacement where supported; preserve a recoverable backup before schema migration.

## Deferred contracts

AI provider configuration and credentials are intentionally excluded until the AI integration phase. Do not add credentials to project records, browser state, or logs. Detailed Blender job input/result schemas are also deferred until an approved operation is implemented.

The older underscore-named draft is retained as a pointer to this canonical contract: [DATA_CONTRACTS.md](DATA_CONTRACTS.md).

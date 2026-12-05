# Draft TypeScript Data Contracts

These are domain-level contracts for the first implementation. They define serializable project data, not UI state or provider SDK request objects. Validate persisted JSON at runtime when loading it; the exact validation library is not selected in Phase 1.

```ts
export type Id = string;
export type Frame = number; // Non-negative integer.
export type Vec3 = readonly [x: number, y: number, z: number];

export interface Project {
  id: Id;
  schemaVersion: string;
  name: string;
  createdAt: string; // ISO 8601.
  updatedAt: string; // ISO 8601.
  output: OutputSettings;
  assetIds: Id[];
  characterIds: Id[];
  environmentIds: Id[];
  animationIds: Id[];
  audioIds: Id[];
  sceneIds: Id[];
  timelineId: Id;
}

export interface OutputSettings {
  width: number;
  height: number;
  fps: number;
  container: "mp4";
  videoCodec: "h264";
}

export interface Character {
  id: Id;
  name: string;
  modelAssetId: Id;
  animationIds: Id[];
  tags: string[];
  notes?: string;
}

export interface Environment {
  id: Id;
  name: string;
  modelAssetId: Id;
  tags: string[];
  notes?: string;
}

export interface Scene {
  id: Id;
  name: string;
  durationFrames: Frame;
  environmentId: Id;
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
  id: Id;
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
  target: { kind: "character" | "environment" | "camera"; entityId?: Id };
  source: { kind: "asset"; assetId: Id } | { kind: "keyframes"; keyframes: Keyframe[] };
}

export interface Keyframe {
  frame: Frame;
  property: string;
  value: number | Vec3;
  interpolation: "step" | "linear" | "cubic";
}

export interface Audio {
  id: Id;
  name: string;
  assetId: Id;
  kind: "voice" | "music" | "sound-effect" | "ambience";
  language?: string;
  transcript?: string;
}

export interface Asset {
  id: Id;
  name: string;
  kind: "model" | "image" | "audio" | "video" | "texture" | "font" | "other";
  relativePath: string;
  mimeType: string;
  source: { kind: "user" | "ai" | "bundled"; name?: string; url?: string };
  license: string;
  attribution?: string;
  createdAt: string;
  checksum?: string;
}

export interface AIProvider {
  id: string;
  displayName: string;
  capabilities: Array<"text" | "image" | "voice" | "video">;
  connectionStatus: "not-configured" | "ready" | "unavailable";
  credentialStorage: "none" | "os-secret-store";
}
```

## Contract invariants

- IDs are unique within the project; every reference resolves to an entity or asset.
- Frame counts are non-negative integers. Time is stored in frames; seconds are derived using the project FPS.
- A scene's environment and each character placement must exist in the project's entity catalog.
- Referenced files use project-relative paths and are checked for existence when opening a project.
- Persist project data as versioned JSON. Keep generated binaries in asset files, not inline JSON.
- Provider credentials never belong in `Project`, `Asset`, logs, or browser-visible configuration. `AIProvider` describes an integration only; credentials belong in an OS-backed secret store.
- Treat provider-generated material as a draft until a user reviews and accepts it into the project.

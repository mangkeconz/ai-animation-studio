import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export interface SrtCue {
  start: number;
  end: number;
  text: string;
}

export interface BabakInfo {
  start: number;
  end: number;
  title: string;
}

export interface StoryProps {
  judulUtama: string;
  cues: SrtCue[];
  babakList: BabakInfo[];
  hasAudio: boolean;
  isPreviewMode?: boolean;
}

const WALK_SPRITES = [
  "assets/elements/main-characters/02_sprites_transparent/poses_walk_run/mang_kecon_poses_walk_run_001.png",
  "assets/elements/main-characters/02_sprites_transparent/poses_walk_run/mang_kecon_poses_walk_run_002.png",
  "assets/elements/main-characters/02_sprites_transparent/poses_walk_run/mang_kecon_poses_walk_run_004.png",
  "assets/elements/main-characters/02_sprites_transparent/poses_walk_run/mang_kecon_poses_walk_run_007.png",
  "assets/elements/main-characters/02_sprites_transparent/poses_walk_run/mang_kecon_poses_walk_run_008.png",
  "assets/elements/main-characters/02_sprites_transparent/poses_walk_run/mang_kecon_poses_walk_run_009.png",
  "assets/elements/main-characters/02_sprites_transparent/poses_walk_run/mang_kecon_poses_walk_run_011.png",
  "assets/elements/main-characters/02_sprites_transparent/poses_walk_run/mang_kecon_poses_walk_run_012.png",
];

const STAND_FRONT =
  "assets/elements/main-characters/02_sprites_transparent/turnaround/mang_kecon_turnaround_001.png";
const STAND_ANGLE =
  "assets/elements/main-characters/02_sprites_transparent/turnaround/mang_kecon_turnaround_002.png";
const EXPLAIN_POSE_A =
  "assets/elements/main-characters/02_sprites_transparent/poses_action_sit/mang_kecon_poses_action_sit_004.png";
const EXPLAIN_POSE_B =
  "assets/elements/main-characters/02_sprites_transparent/poses_action_sit/mang_kecon_poses_action_sit_003.png";
const CLOSING_WAVE_POSE =
  "assets/elements/main-characters/02_sprites_transparent/poses_action_sit/mang_kecon_poses_action_sit_005.png";

const LIP_SYNC_FRAMES = [
  "assets/elements/main-characters/02_sprites_transparent/expressions/mang_kecon_expressions_001.png",
  "assets/elements/main-characters/02_sprites_transparent/expressions/mang_kecon_expressions_002.png",
  "assets/elements/main-characters/02_sprites_transparent/expressions/mang_kecon_expressions_003.png",
  "assets/elements/main-characters/02_sprites_transparent/expressions/mang_kecon_expressions_004.png",
  "assets/elements/main-characters/02_sprites_transparent/expressions/mang_kecon_expressions_006.png",
  "assets/elements/main-characters/02_sprites_transparent/expressions/mang_kecon_expressions_002.png",
];
const LIP_CLOSED_SMILE =
  "assets/elements/main-characters/02_sprites_transparent/expressions/mang_kecon_expressions_001.png";

function summarizePhrase(text: string, maxLen = 36): string {
  const clean = text.replace(/[.,!?":;]+$/g, "").trim();
  if (clean.length <= maxLen) return clean;
  const words = clean.split(/\s+/);
  const out: string[] = [];
  for (const w of words) {
    if ([...out, w].join(" ").length <= maxLen) {
      out.push(w);
    } else {
      break;
    }
  }
  return out.join(" ");
}

export const MangKeconStory: React.FC<StoryProps> = ({
  judulUtama,
  cues,
  babakList,
  hasAudio,
  isPreviewMode = false,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const totalSec = durationInFrames / fps;

  // 1. Deteksi segmen voice-over aktif
  let activeCue: SrtCue | null = null;
  let segIdx = 0;
  for (let i = 0; i < cues.length; i++) {
    if (t >= cues[i].start && t <= cues[i].end) {
      activeCue = cues[i];
      segIdx = i;
      break;
    }
    if (t > cues[i].end) {
      segIdx = i;
    }
  }

  // 2. Deteksi topik / babak aktif
  const metaMax =
    babakList.length > 0
      ? Math.max(...babakList.map((b) => b.end || 60))
      : totalSec;
  const timeScale = metaMax > 0 ? totalSec / metaMax : 1;
  const scaledT = t / timeScale;

  let babakIdx = 0;
  for (let i = 0; i < babakList.length; i++) {
    if (scaledT >= babakList[i].start) {
      babakIdx = i;
    }
  }
  const currentBabak = babakList[babakIdx] || {
    start: 0,
    end: totalSec,
    title: "STUDIO MANG KECON",
  };

  // 3. Animasi karakter utama Mang Kecon (patuh 5 aturan VS Code)
  const WALK_FRAMES = 75;
  const isWalking = frame < WALK_FRAMES;
  const isClosingWave = !isPreviewMode && t >= Math.max(0, totalSec - 5.0);

  const walkProgress = interpolate(frame, [0, WALK_FRAMES], [0, 1], {
    easing: Easing.inOut(Easing.ease),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const isVoiceActive = isPreviewMode
    ? !isWalking && t <= 5.6
    : activeCue !== null && !isWalking;

  const previewText =
    "Halo teman-teman! Warna lantai sekarang sama rata di seluruh ruangan.";
  const currentText = isPreviewMode
    ? previewText
    : activeCue
    ? activeCue.text
    : cues[segIdx]?.text || judulUtama;

  const cueProgress = isPreviewMode
    ? Math.min(1, Math.max(0, (t - 2.5) / 3.1))
    : activeCue
    ? Math.min(
        1,
        Math.max(
          0,
          (t - activeCue.start) / Math.max(0.1, activeCue.end - activeCue.start)
        )
      )
    : 1;

  const subWords = currentText.split(/\s+/);
  const activeWordIdx = Math.min(
    subWords.length - 1,
    Math.floor(cueProgress * subWords.length)
  );
  const currentSpokenWord = subWords[activeWordIdx] || "";

  const syllableFrames = Math.max(5, Math.min(7, currentSpokenWord.length));
  const lipFrameIdx =
    Math.floor(frame / syllableFrames) % LIP_SYNC_FRAMES.length;
  const activeMouthOverlay = isVoiceActive
    ? LIP_SYNC_FRAMES[lipFrameIdx]
    : LIP_CLOSED_SMILE;

  const breathY = Math.sin(t * 1.8) * 1.8;
  const talkNodY = isVoiceActive ? Math.sin(t * 6.0) * 1.4 : 0;
  const gentleSwayDeg = isClosingWave
    ? Math.sin(t * 4.2) * 2.0
    : isVoiceActive
    ? Math.sin(t * 2.0) * 0.6
    : 0;

  // Posisi Mang Kecon di area lantai kiri-depan
  const CHAR_HEIGHT = 485;
  const charCenterX = isWalking
    ? interpolate(walkProgress, [0, 1], [170, 315])
    : 315;
  const walkBob = isWalking ? Math.abs(Math.sin(frame * 0.2)) * 4 : 0;
  const charBottom = isWalking ? 445 + walkBob : 445 - breathY;

  let activeBodySrc = STAND_FRONT;
  let useLipSyncOverlay = false;

  if (isWalking) {
    activeBodySrc = WALK_SPRITES[Math.floor(frame / 8) % WALK_SPRITES.length];
  } else if (isClosingWave) {
    activeBodySrc = CLOSING_WAVE_POSE;
  } else if (babakIdx === 0) {
    activeBodySrc = STAND_FRONT;
    useLipSyncOverlay = true;
  } else if (babakIdx === 1) {
    activeBodySrc = STAND_ANGLE;
    useLipSyncOverlay = true;
  } else if (babakIdx === 2) {
    if (segIdx % 2 === 0) {
      activeBodySrc = EXPLAIN_POSE_A;
    } else {
      activeBodySrc = STAND_ANGLE;
      useLipSyncOverlay = true;
    }
  } else {
    if (segIdx % 2 === 0) {
      activeBodySrc = EXPLAIN_POSE_B;
    } else {
      activeBodySrc = STAND_FRONT;
      useLipSyncOverlay = true;
    }
  }

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#DFBE92",
        fontFamily: "Segoe UI, Roboto, Arial, sans-serif",
        overflow: "hidden",
      }}
    >
      {hasAudio && !isPreviewMode && (
        <Audio src={staticFile("audio/narasi.mp3")} />
      )}

      {/* =================================================================== */}
      {/* LAYER 1: LANTAI LAYER BAWAH SERAGAM KE SELURUH RUANGAN (STATIS)      */}
      {/* =================================================================== */}
      <div style={{ position: "absolute", inset: 0 }}>
        {/* Satu layer lantai papan kayu penuh dari sudut dinding (top: 840) sampai bawah (1920) */}
        <div
          style={{
            position: "absolute",
            top: 840,
            left: 0,
            width: 1080,
            height: 1080,
            backgroundImage:
              "repeating-linear-gradient(22deg, #DFBE92 0px, #DFBE92 31px, #B98A56 31px, #B98A56 35px)",
          }}
        />

        {/* Dinding atas menyatu dengan langit-langit studio */}
        <div
          style={{
            position: "absolute",
            top: 0,
            left: 0,
            width: 1080,
            height: 455,
            background: "linear-gradient(180deg, #F3E9DA 0%, #EADAC5 100%)",
          }}
        />

        {/* Dinding & jendela studio dipotong tepat di garis list lantai (polygon) agar seluruh lantai memakai 1 warna seragam */}
        <Img
          src={staticFile(
            "assets/elements/office-background/backgrounds/office_room_empty.png"
          )}
          style={{
            position: "absolute",
            top: 410,
            left: -130,
            width: 1340,
            height: 1040,
            objectFit: "cover",
            clipPath: "polygon(0% 0%, 100% 0%, 100% 58%, 49% 46%, 0% 65%)",
          }}
        />

        {/* 1. SISI KIRI: Tanaman Monstera di bawah jendela */}
        <Img
          src={staticFile(
            "assets/elements/office-background/sprites/tanaman_monstera.png"
          )}
          style={{ position: "absolute", top: 965, left: 24, width: 175 }}
        />

        {/* 2. DINDING BELAKANG KANAN: Lukisan kecil, Pohon pojok, & Rak buku */}
        <Img
          src={staticFile(
            "assets/elements/office-background/sprites/lukisan_dinding.png"
          )}
          style={{ position: "absolute", top: 625, left: 535, width: 92 }}
        />
        <Img
          src={staticFile(
            "assets/elements/office-background/sprites/tanaman_pohon_pojok.png"
          )}
          style={{ position: "absolute", top: 750, left: 540, width: 195 }}
        />
        <Img
          src={staticFile(
            "assets/elements/office-background/sprites/rak_buku.png"
          )}
          style={{ position: "absolute", top: 745, left: 825, width: 225 }}
        />

        {/* 3. AREA KERJA RAPAT KE LEMARI BUKU: Kursi, Meja Kerja, Tempat Pensil, Laptop, & Mug */}
        <Img
          src={staticFile(
            "assets/elements/office-background/sprites/kursi_kantor.png"
          )}
          style={{
            position: "absolute",
            bottom: 545,
            left: 725,
            width: 185,
          }}
        />
        <Img
          src={staticFile(
            "assets/elements/office-background/sprites/meja_kerja.png"
          )}
          style={{
            position: "absolute",
            bottom: 460,
            left: 535,
            width: 415,
          }}
        />
        <Img
          src={staticFile(
            "assets/elements/office-background/sprites/tempat_pensil.png"
          )}
          style={{
            position: "absolute",
            bottom: 670,
            left: 605,
            width: 58,
          }}
        />
        <Img
          src={staticFile(
            "assets/elements/office-background/sprites/laptop.png"
          )}
          style={{
            position: "absolute",
            bottom: 660,
            left: 675,
            width: 155,
          }}
        />
        <Img
          src={staticFile(
            "assets/elements/office-background/sprites/mug.png"
          )}
          style={{
            position: "absolute",
            bottom: 630,
            left: 835,
            width: 58,
          }}
        />
      </div>

      {/* =================================================================== */}
      {/* LAYER 2: KARAKTER UTAMA "MANG KECON" (BERPIJAK RAPI DI KIRI-DEPAN)  */}
      {/* =================================================================== */}
      <div
        style={{
          position: "absolute",
          bottom: 438,
          left: charCenterX - 105,
          width: 210,
          height: 26,
          borderRadius: "50%",
          backgroundColor: "rgba(42, 26, 12, 0.28)",
          filter: "blur(8px)",
        }}
      />

      {useLipSyncOverlay ? (
        <div
          style={{
            position: "absolute",
            bottom: charBottom,
            left: charCenterX - 156,
            width: 312,
            height: CHAR_HEIGHT,
            transform: `rotate(${gentleSwayDeg}deg)`,
            transformOrigin: "50% 100%",
          }}
        >
          <Img
            src={staticFile(activeBodySrc)}
            style={{
              position: "absolute",
              bottom: 0,
              left: "50%",
              height: CHAR_HEIGHT,
              width: "auto",
              transform: "translateX(-50%)",
              filter: "drop-shadow(0 8px 14px rgba(35, 22, 10, 0.20))",
            }}
          />
          <Img
            src={staticFile(activeMouthOverlay)}
            style={{
              position: "absolute",
              top: 3 + talkNodY,
              left: 59,
              width: 194,
              height: "auto",
            }}
          />
        </div>
      ) : (
        <Img
          src={staticFile(activeBodySrc)}
          style={{
            position: "absolute",
            bottom: charBottom,
            left: charCenterX,
            height: CHAR_HEIGHT,
            width: "auto",
            transform: `translateX(-50%) rotate(${gentleSwayDeg}deg)`,
            transformOrigin: "50% 100%",
            filter: "drop-shadow(0 8px 14px rgba(35, 22, 10, 0.20))",
          }}
        />
      )}

      {/* Vignette Hangat Studio */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          pointerEvents: "none",
          background:
            "radial-gradient(circle at 50% 50%, rgba(255,244,225,0.05) 55%, rgba(45,28,12,0.15) 100%)",
        }}
      />

      {/* BADGE TOPIK MINIMALIS */}
      <div
        style={{
          position: "absolute",
          top: 85,
          left: 65,
          padding: "12px 28px",
          borderRadius: 24,
          backgroundColor: "rgba(42, 30, 20, 0.82)",
          backdropFilter: "blur(8px)",
          border: "1.5px solid rgba(255, 238, 215, 0.35)",
          color: "#FFF8EE",
          fontSize: 22,
          fontWeight: 700,
          letterSpacing: 0.8,
        }}
      >
        {isPreviewMode
          ? "PREVIEW: WARNA LANTAI SERAGAM FULL"
          : summarizePhrase(currentBabak.title, 34).toUpperCase()}
      </div>

      {/* SUBTITLE KARAOKE BAWAH */}
      <div
        style={{
          position: "absolute",
          bottom: 115,
          left: 70,
          width: 940,
          minHeight: 96,
          borderRadius: 24,
          backgroundColor: "rgba(255, 252, 247, 0.92)",
          border: "2px solid rgba(220, 202, 180, 0.9)",
          boxShadow: "0 10px 24px rgba(35, 22, 12, 0.14)",
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "center",
          padding: "14px 26px",
          gap: "6px 9px",
          boxSizing: "border-box",
        }}
      >
        {subWords.map((word, wIdx) => {
          const isHighlight = wIdx === activeWordIdx;
          return (
            <span
              key={wIdx}
              style={{
                fontSize: 30,
                fontWeight: 800,
                color: "#221810",
                backgroundColor: isHighlight ? "#FFE05C" : "transparent",
                padding: "3px 9px",
                borderRadius: 10,
              }}
            >
              {word}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
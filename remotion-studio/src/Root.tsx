import React from "react";
import { Composition } from "remotion";
import { MangKeconStory } from "./MangKeconStory";
import storyData from "./storyData.json";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="ElementPreview"
        component={MangKeconStory}
        durationInFrames={180}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          judulUtama: "PREVIEW REMOTION SOFT VOXEL",
          cues: [],
          babakList: [{ start: 0, end: 6, title: "UJI GERAKAN" }],
          hasAudio: false,
          isPreviewMode: true,
        }}
      />
      <Composition
        id="MangKeconStory"
        component={MangKeconStory}
        durationInFrames={storyData.durationInFrames || 1800}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          judulUtama: storyData.judulUtama,
          cues: storyData.cues,
          babakList: storyData.babakList,
          hasAudio: storyData.hasAudio,
          isPreviewMode: false,
        }}
      />
    </>
  );
};

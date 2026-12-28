import React from "react";
import {Composition} from "remotion";
import {BitFlip, DURATION} from "./BitFlip";

export const Root: React.FC = () => (
  <Composition id="BitFlip" component={BitFlip} durationInFrames={DURATION} fps={30} width={1920} height={1080} />
);

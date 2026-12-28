import React from "react";
import {Composition} from "remotion";
import {BitFlip, DURATION, SIZE} from "./BitFlip";

export const Root: React.FC = () => (
  <Composition id="BitFlip" component={BitFlip} durationInFrames={DURATION} fps={30} width={SIZE} height={SIZE} />
);

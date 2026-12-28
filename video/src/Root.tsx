import React from "react";
import {Composition} from "remotion";
import {BitFlip, DURATION, SCENES, SIZE} from "./BitFlip";
import {InsertChart, InsertCold, InsertEnd, InsertFlip} from "./Inserts";

export const Root: React.FC = () => (
  <>
    <Composition id="BitFlip" component={BitFlip} durationInFrames={DURATION} fps={30} width={SIZE} height={SIZE} />
    <Composition id="InsertCold" component={InsertCold} durationInFrames={SCENES.cold} fps={30} width={1920} height={1080} />
    <Composition id="InsertFlip" component={InsertFlip} durationInFrames={SCENES.flip} fps={30} width={1920} height={1080} />
    <Composition id="InsertChart" component={InsertChart} durationInFrames={SCENES.chart} fps={30} width={1920} height={1080} />
    <Composition id="InsertEnd" component={InsertEnd} durationInFrames={SCENES.end} fps={30} width={1920} height={1080} />
    <Composition id="VCold" component={InsertCold} durationInFrames={SCENES.cold} fps={30} width={1080} height={1920} />
    <Composition id="VFlip" component={InsertFlip} durationInFrames={SCENES.flip} fps={30} width={1080} height={1920} />
    <Composition id="VChart" component={InsertChart} durationInFrames={SCENES.chart} fps={30} width={1080} height={1920} />
    <Composition id="VEnd" component={InsertEnd} durationInFrames={SCENES.end} fps={30} width={1080} height={1920} />
    <Composition id="SCold" component={InsertCold} durationInFrames={SCENES.cold} fps={30} width={1080} height={1080} />
    <Composition id="SFlip" component={InsertFlip} durationInFrames={SCENES.flip} fps={30} width={1080} height={1080} />
    <Composition id="SChart" component={InsertChart} durationInFrames={SCENES.chart} fps={30} width={1080} height={1080} />
    <Composition id="SEnd" component={InsertEnd} durationInFrames={SCENES.end} fps={30} width={1080} height={1080} />
  </>
);

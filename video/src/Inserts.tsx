import React from "react";
import {AbsoluteFill} from "remotion";
import {Chart, Cold, End, Flip, Fonts} from "./BitFlip";

// Animated inserts cut between the real terminal recording. Same background as the terminal (Windows Terminal black).
const TERM_BG = "#0c0c0c";
const wrap = (Scene: React.FC) => () => (
  <AbsoluteFill style={{background: TERM_BG}}>
    <Fonts />
    <Scene />
  </AbsoluteFill>
);
export const InsertCold = wrap(Cold);
export const InsertFlip = wrap(Flip);
export const InsertChart = wrap(Chart);
export const InsertEnd = wrap(End);

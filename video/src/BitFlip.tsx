import React from "react";
import {AbsoluteFill, Audio, Easing, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import demo from "./data/demo.json";
import summary from "./data/summary.json";
import ocean from "./data/demo_ocean.json";
import song from "./data/demo_song.json";

const BG = "#05070d";
const INK = "#f2f4f8";
const DIM = "#8a93a6";
const FAINT = "#262c3a";
const BLUE = "#4c8dff";
const AMBER = "#ffb020";
const SANS = "Inter, sans-serif";
const MONO = "'JetBrains Mono', monospace";

// 30 fps. The flip lands at 4.0 s (cold 90 frames + 30 into the flip scene), on the music's drop.
export const SCENES = {cold: 90, flip: 150, ocean: 150, song: 180, chart: 225, end: 90};
export const DURATION = Object.values(SCENES).reduce((a, b) => a + b, 0);
export const SIZE = 1080;

const fmt = (n: number) => n.toLocaleString("en-US");
const ease = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic)});

export const Fonts = () => (
  <style>{`
    @font-face{font-family:Inter;font-weight:500;src:url(${staticFile("fonts/inter-500-normal.woff2")})}
    @font-face{font-family:Inter;font-weight:700;src:url(${staticFile("fonts/inter-700-normal.woff2")})}
    @font-face{font-family:Inter;font-weight:800;src:url(${staticFile("fonts/inter-tight-latin-800-normal.woff2")})}
    @font-face{font-family:'JetBrains Mono';font-weight:500;src:url(${staticFile("fonts/jetbrains-mono-latin-500-normal.woff2")})}
  `}</style>
);

const Rise: React.FC<{at: number; children: React.ReactNode; style?: React.CSSProperties}> = ({at, children, style}) => {
  const f = useCurrentFrame();
  const t = ease(f, at, at + 12);
  return <div style={{opacity: t, transform: `translateY(${(1 - t) * 22}px)`, ...style}}>{children}</div>;
};

/** RGB-split jitter for a few frames after `at`: the "something just broke" beat. */
const Glitch: React.FC<{at: number; len?: number; children: React.ReactNode}> = ({at, len = 10, children}) => {
  const f = useCurrentFrame();
  const k = f >= at && f < at + len ? 1 - (f - at) / len : 0;
  const j = (s: number) => Math.round(((Math.sin((f + s) * 12.9898) * 43758.5453) % 1) * 18 * k);
  return (
    <div style={{transform: `translate(${j(1)}px, ${j(2) / 2}px)`,
                 filter: k ? `drop-shadow(${6 * k}px 0 0 rgba(255,40,80,.8)) drop-shadow(${-6 * k}px 0 0 rgba(40,200,255,.8))` : "none"}}>
      {children}
    </div>
  );
};

function sci(v: number) {
  if (Math.abs(v) >= 0.001 && Math.abs(v) < 1000) return <>{v.toPrecision(3)}</>;
  const e = Math.floor(Math.log10(Math.abs(v)));
  const m = v / 10 ** e;
  return <>{m.toFixed(1)}×10<sup style={{fontSize: "0.5em", verticalAlign: "0.9em", marginLeft: 4}}>{e}</sup></>;
}

const Pane: React.FC<{title: string; color: string; tokens: string[]; start: number; perFrame?: number; height: number;
                      badFrom?: number; fontSize?: number}> =
  ({title, color, tokens, start, perFrame = 0.5, height, badFrom, fontSize = 44}) => {
  const f = useCurrentFrame();
  const n = Math.max(0, Math.min(tokens.length, Math.floor((f - start) * perFrame)));
  const caret = n < tokens.length && Math.floor(f / 8) % 2 === 0;
  const tidy = (s: string) => s.replace(/ +\n/g, "\n").replace(/\n +/g, "\n");
  const good = tokens.slice(0, Math.min(n, badFrom ?? n)).join("");
  const bad = badFrom !== undefined && n > badFrom ? tokens.slice(badFrom, n).join("") : "";
  return (
    <div style={{width: 940, height, border: `2px solid ${color === AMBER ? "rgba(255,176,32,.45)" : FAINT}`, borderRadius: 26,
                 padding: "26px 34px", boxSizing: "border-box", background: "rgba(255,255,255,.02)"}}>
      <div style={{display: "flex", alignItems: "center", gap: 14, fontFamily: SANS, fontWeight: 700, fontSize: 30, color: DIM, marginBottom: 14}}>
        <div style={{width: 16, height: 16, borderRadius: 8, background: color}} />
        {title}
      </div>
      <div style={{fontFamily: SANS, fontWeight: 500, fontSize, lineHeight: 1.35, color: INK, whiteSpace: "pre-wrap",
                   overflowWrap: "anywhere", overflow: "hidden", maxHeight: height - 100}}>
        {tidy(good).replace(/^ +/, "")}
        <span style={{color: AMBER}}>{tidy(bad).replace(good ? /^$/ : /^ +/, "")}</span>
        <span style={{opacity: caret ? 1 : 0, color}}>▍</span>
      </div>
    </div>
  );
};

/** 0-3 s: the payoff first. Broken output floods in while the claim lands. */
export const Cold = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 13}});
  const bangs = "!".repeat(Math.min(400, f * 6));
  return (
    <AbsoluteFill style={{alignItems: "center", justifyContent: "center"}}>
      <Glitch at={0} len={8}>
        <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 104, color: INK, textAlign: "center", lineHeight: 1.05,
                     transform: `scale(${0.92 + 0.08 * s})`}}>
          I flipped <span style={{color: AMBER}}>1 bit</span><br />in an AI model.
        </div>
      </Glitch>
      <div style={{marginTop: 50, width: 940, border: `2px solid ${FAINT}`, borderRadius: 26, padding: "26px 34px", boxSizing: "border-box"}}>
        <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 30, color: DIM, marginBottom: 14}}>“{demo.question}”</div>
        <div style={{fontFamily: MONO, fontSize: 44, lineHeight: 1.2, color: AMBER, overflowWrap: "anywhere", height: 370, overflow: "hidden"}}>{bangs}</div>
      </div>
      <Rise at={40} style={{fontFamily: SANS, fontWeight: 500, fontSize: 36, color: DIM, marginTop: 34}}>
        This is all it can say now.
      </Rise>
    </AbsoluteFill>
  );
};

export const Flip = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const FLIP = 30;
  const flipped = f >= FLIP;
  const pop = spring({frame: f - FLIP, fps, config: {damping: 9, stiffness: 180}});
  const roll = ease(f, FLIP, FLIP + 22);
  const e0 = Math.log10(Math.abs(demo.old)), e1 = Math.log10(Math.abs(demo.new));
  const shown = f < FLIP ? demo.old : Math.sign(demo.new) * 10 ** (e0 + (e1 - e0) * roll);
  const bitsNow = (flipped ? demo.new_bits : demo.old_bits).split("");
  const CELL = 54, GAP = 6;
  const cellX = (i: number) => i * (CELL + GAP) + (i >= 1 ? 14 : 0) + (i >= 9 ? 14 : 0);
  const target = 15 - demo.bit;
  const groups: [string, number, number][] = [["sign", 0, 0], ["exponent", 1, 8], ["mantissa", 9, 15]];
  const width = cellX(15) + CELL;
  const arrow = ease(f, 6, 18);
  return (
    <AbsoluteFill style={{alignItems: "center", justifyContent: "center"}}>
      <Rise at={0} style={{fontFamily: SANS, fontWeight: 700, fontSize: 64, color: INK}}>Here's the bit.</Rise>
      <Rise at={4} style={{fontFamily: MONO, fontSize: 28, color: DIM, marginTop: 18}}>
        one weight in layer 3 · 1 of {fmt(demo.total_weights)}
      </Rise>
      <Glitch at={FLIP} len={12}>
        <div style={{fontFamily: MONO, fontWeight: 500, fontSize: 130, color: flipped ? AMBER : INK, margin: "40px 0 70px", textAlign: "center",
                     transform: `scale(${flipped ? 1 + 0.08 * (1 - roll) : 1})`}}>
          {sci(shown)}
        </div>
      </Glitch>
      <div style={{position: "relative", width, height: CELL + 70}}>
        {bitsNow.map((b, i) => {
          const isT = i === target;
          const color = i >= 1 && i <= 8 ? BLUE : DIM;
          return (
            <div key={i} style={{position: "absolute", left: cellX(i), top: 0, width: CELL, height: CELL, borderRadius: 10,
                                 border: `3px solid ${isT && flipped ? AMBER : color}`, background: isT && flipped ? "rgba(255,176,32,.18)" : "transparent",
                                 display: "flex", alignItems: "center", justifyContent: "center", fontFamily: MONO, fontSize: 32,
                                 color: isT && flipped ? AMBER : INK, transform: `scale(${isT && flipped ? 1 + 0.3 * (1 - pop) : 1})`}}>
              {b}
            </div>
          );
        })}
        {groups.map(([label, a, b]) => (
          <div key={label} style={{position: "absolute", top: CELL + 16, left: cellX(a) - 4, width: cellX(b) + CELL - cellX(a) + 8,
                                   textAlign: "center", fontFamily: SANS, fontSize: 24, color: DIM, borderTop: `2px solid ${FAINT}`, paddingTop: 8}}>
            {label}
          </div>
        ))}
        <div style={{position: "absolute", left: cellX(target) + CELL / 2 - 14, top: -54 - (1 - arrow) * 24, opacity: arrow,
                     fontSize: 38, color: AMBER, fontFamily: SANS}}>▼</div>
      </div>
      <Rise at={62} style={{fontFamily: SANS, fontWeight: 700, fontSize: 46, color: INK, marginTop: 56, textAlign: "center", lineHeight: 1.3}}>
        The top exponent bit.<br /><span style={{color: AMBER}}>The weight just got 2<sup style={{fontSize: "0.55em"}}>128</sup>× bigger.</span>
      </Rise>
    </AbsoluteFill>
  );
};

const Ocean = () => (
  <AbsoluteFill style={{alignItems: "center", justifyContent: "center"}}>
    <Rise at={0} style={{fontFamily: SANS, fontWeight: 700, fontSize: 54, color: INK, textAlign: "center"}}>
      Flip a bit in the word <span style={{color: AMBER}}>“ocean”</span>
    </Rise>
    <div style={{display: "flex", flexDirection: "column", gap: 26, marginTop: 40}}>
      <Pane title="Original" color={BLUE} tokens={ocean.clean} start={12} height={290} fontSize={40} />
      <Pane title="1 bit flipped" color={AMBER} tokens={ocean.flipped.slice(0, 30)} start={12} height={330} badFrom={0} fontSize={40} />
    </div>
    <Rise at={95} style={{fontFamily: SANS, fontWeight: 500, fontSize: 34, color: DIM, marginTop: 30, textAlign: "center", maxWidth: 900, lineHeight: 1.35}}>
      Input and output share one table, so “ocean” now wins every prediction.
    </Rise>
  </AbsoluteFill>
);

const Song = () => {
  // tokens before the first difference are identical to the original haiku
  const same = song.flipped.findIndex((t: string, i: number) => t !== song.clean[i]);
  return (
    <AbsoluteFill style={{alignItems: "center", justifyContent: "center"}}>
      <Rise at={0} style={{fontFamily: SANS, fontWeight: 700, fontSize: 54, color: INK, textAlign: "center"}}>
        Or in the word <span style={{color: AMBER}}>“song”</span>
      </Rise>
      <div style={{marginTop: 50}}>
        <Pane title="1 bit flipped" color={AMBER} tokens={song.flipped.slice(0, 26)} start={14} perFrame={0.32} height={520} badFrom={same} fontSize={50} />
      </div>
      <Rise at={100} style={{fontFamily: SANS, fontWeight: 700, fontSize: 46, color: INK, marginTop: 44, textAlign: "center"}}>
        Perfect, until it needs that word.
      </Rise>
    </AbsoluteFill>
  );
};

type Bit = {bit: number; role: string; n: number; "no change": number; "different, fluent": number; broken: number};

export const Chart = () => {
  const f = useCurrentFrame();
  const bits = summary.bits as Bit[];
  const grow = ease(f, 12, 44);
  const W = 880, H = 380, BW = 38;
  const step = W / bits.length;
  const b14 = bits.find((b) => b.bit === 14)!;
  const pct14 = Math.round((100 * b14.broken) / b14.n);
  const killBits = Math.round((demo.total_weights * b14.broken) / b14.n);
  return (
    <AbsoluteFill style={{alignItems: "center", paddingTop: 70}}>
      <Rise at={0} style={{fontFamily: SANS, fontWeight: 700, fontSize: 52, color: INK, textAlign: "center", lineHeight: 1.2}}>
        I tried all 16 bits of<br />{fmt(summary.weights)} random weights
      </Rise>
      <div style={{position: "relative", width: W, height: H + 110, marginTop: 60, marginLeft: 60}}>
        {[0, 50, 100].map((y) => (
          <div key={y} style={{position: "absolute", left: 0, right: 0, top: H - (H * y) / 100, borderTop: `1px solid ${FAINT}`}}>
            <span style={{position: "absolute", left: -74, top: -16, fontFamily: MONO, fontSize: 22, color: DIM}}>{y}%</span>
          </div>
        ))}
        {bits.map((b, i) => {
          const broken = ((H * b.broken) / b.n) * grow;
          const x = i * step + (step - BW) / 2;
          return (
            <React.Fragment key={b.bit}>
              {broken > 0.5 && <div style={{position: "absolute", left: x, width: BW, top: H - broken, height: broken, background: AMBER, borderRadius: "4px 4px 0 0"}} />}
              <div style={{position: "absolute", left: x - 6, width: BW + 12, top: H + 12, textAlign: "center", fontFamily: MONO, fontSize: 22, color: b.bit === 14 ? AMBER : DIM}}>{b.bit}</div>
            </React.Fragment>
          );
        })}
        {([["sign", 0, 0], ["exponent", 1, 8], ["mantissa", 9, 15]] as [string, number, number][]).map(([l, a, z]) => (
          <div key={l} style={{position: "absolute", top: H + 50, left: a * step + 4, width: (z - a + 1) * step - 8, textAlign: "center",
                               borderTop: `2px solid ${FAINT}`, paddingTop: 6, fontFamily: SANS, fontSize: 22, color: DIM}}>{l}</div>
        ))}
        <div style={{position: "absolute", left: 2 * step + 4, top: 2, opacity: ease(f, 46, 58), fontFamily: SANS, fontWeight: 700, fontSize: 32, color: AMBER}}>
          ← broke it {pct14}% of the time
        </div>
        <div style={{position: "absolute", left: 6 * step, top: H - 60, opacity: ease(f, 62, 74), fontFamily: SANS, fontWeight: 500, fontSize: 28, color: DIM}}>
          the other 15 bits: never
        </div>
      </div>
      <Rise at={100} style={{fontFamily: SANS, fontWeight: 700, fontSize: 48, color: INK, marginTop: 24, textAlign: "center", lineHeight: 1.3}}>
        ~<span style={{color: AMBER}}>{(killBits / 1e9).toFixed(1)} billion</span> bits<br />can each break it alone.
      </Rise>
    </AbsoluteFill>
  );
};

export const End = () => (
  <AbsoluteFill style={{justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 30}}>
    <Rise at={0} style={{fontFamily: SANS, fontWeight: 800, fontSize: 60, color: INK, textAlign: "center", lineHeight: 1.18, maxWidth: 960}}>
      Data-center GPUs have<br />error-correcting memory<br />for exactly this reason.
    </Rise>
    <Rise at={10} style={{fontFamily: SANS, fontWeight: 800, fontSize: 60, color: AMBER, textAlign: "center"}}>Gaming GPUs don't.</Rise>
    <Rise at={22} style={{fontFamily: SANS, fontWeight: 500, fontSize: 36, color: DIM, textAlign: "center", marginTop: 20}}>Code and all 4,800 flips:</Rise>
    <Rise at={30} style={{fontFamily: MONO, fontSize: 44, color: BLUE}}>github.com/suryacks/bitflip</Rise>
  </AbsoluteFill>
);

const Progress = () => {
  const f = useCurrentFrame();
  return <div style={{position: "absolute", left: 0, top: 0, height: 6, width: `${(100 * f) / DURATION}%`, background: AMBER, opacity: 0.85}} />;
};

const STARTS = (() => {
  let t = 0;
  return Object.fromEntries(Object.entries(SCENES).map(([k, v]) => { const s = t; t += v; return [k, s]; })) as Record<keyof typeof SCENES, number>;
})();

export const BitFlip: React.FC = () => (
  <AbsoluteFill style={{background: BG}}>
    <Fonts />
    <Audio src={staticFile("music.wav")} />
    <Sequence from={STARTS.cold} durationInFrames={SCENES.cold}><Cold /></Sequence>
    <Sequence from={STARTS.flip} durationInFrames={SCENES.flip}><Flip /></Sequence>
    <Sequence from={STARTS.ocean} durationInFrames={SCENES.ocean}><Ocean /></Sequence>
    <Sequence from={STARTS.song} durationInFrames={SCENES.song}><Song /></Sequence>
    <Sequence from={STARTS.chart} durationInFrames={SCENES.chart}><Chart /></Sequence>
    <Sequence from={STARTS.end} durationInFrames={SCENES.end}><End /></Sequence>
    <Progress />
  </AbsoluteFill>
);

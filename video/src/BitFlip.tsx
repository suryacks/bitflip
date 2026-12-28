import React from "react";
import {AbsoluteFill, Easing, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import demo from "./data/demo.json";
import summary from "./data/summary.json";
import ocean from "./data/demo_ocean.json";

const BG = "#05070d";
const INK = "#f2f4f8";
const DIM = "#8a93a6";
const FAINT = "#262c3a";
const BLUE = "#4c8dff";
const AMBER = "#ffb020";
const SANS = "Inter, sans-serif";
const MONO = "'JetBrains Mono', monospace";

export const SCENES = {hook: 75, weight: 180, chat: 200, ocean: 250, chart: 285, end: 135};
export const DURATION = Object.values(SCENES).reduce((a, b) => a + b, 0);

const fmt = (n: number) => n.toLocaleString("en-US");
const ease = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic)});

const Fonts = () => (
  <style>{`
    @font-face{font-family:Inter;font-weight:500;src:url(${staticFile("fonts/inter-500-normal.woff2")})}
    @font-face{font-family:Inter;font-weight:700;src:url(${staticFile("fonts/inter-700-normal.woff2")})}
    @font-face{font-family:Inter;font-weight:800;src:url(${staticFile("fonts/inter-tight-latin-800-normal.woff2")})}
    @font-face{font-family:'JetBrains Mono';font-weight:500;src:url(${staticFile("fonts/jetbrains-mono-latin-500-normal.woff2")})}
  `}</style>
);

const Rise: React.FC<{at: number; children: React.ReactNode; style?: React.CSSProperties}> = ({at, children, style}) => {
  const f = useCurrentFrame();
  const t = ease(f, at, at + 14);
  return <div style={{opacity: t, transform: `translateY(${(1 - t) * 24}px)`, ...style}}>{children}</div>;
};

function sci(v: number) {
  if (Math.abs(v) >= 0.001 && Math.abs(v) < 1000) return <>{v.toPrecision(3)}</>;
  const e = Math.floor(Math.log10(Math.abs(v)));
  const m = v / 10 ** e;
  return <>{m.toFixed(2)}×10<sup style={{fontSize: "0.5em", verticalAlign: "0.9em", marginLeft: 6}}>{e}</sup></>;
}

const Hook = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 14}});
  return (
    <AbsoluteFill style={{justifyContent: "center", alignItems: "center", flexDirection: "column"}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 150, color: INK, transform: `scale(${0.9 + 0.1 * s})`, opacity: s}}>
        I flipped <span style={{color: AMBER}}>1 bit</span>.
      </div>
      <Rise at={26} style={{fontFamily: SANS, fontWeight: 500, fontSize: 50, color: DIM, marginTop: 30}}>
        in a 1.7B-parameter language model ({demo.model.split("/")[1]})
      </Rise>
    </AbsoluteFill>
  );
};

const Weight = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const FLIP = 62;
  const flipped = f >= FLIP;
  const pop = spring({frame: f - FLIP, fps, config: {damping: 9, stiffness: 180}});
  const roll = ease(f, FLIP, FLIP + 26);
  const e0 = Math.log10(Math.abs(demo.old)), e1 = Math.log10(Math.abs(demo.new));
  const shown = f < FLIP ? demo.old : Math.sign(demo.new) * 10 ** (e0 + (e1 - e0) * roll);
  const bitsNow = (flipped ? demo.new_bits : demo.old_bits).split("");
  const CELL = 86, GAP = 10;
  const cellX = (i: number) => i * (CELL + GAP) + (i >= 1 ? 22 : 0) + (i >= 9 ? 22 : 0);
  const target = 15 - demo.bit;
  const groups: [string, number, number][] = [["sign", 0, 0], ["exponent", 1, 8], ["mantissa", 9, 15]];
  const width = cellX(15) + CELL;
  const arrow = ease(f, 34, 48);
  return (
    <AbsoluteFill style={{justifyContent: "center", alignItems: "center", flexDirection: "column"}}>
      <Rise at={0} style={{fontFamily: MONO, fontSize: 34, color: DIM}}>
        {demo.name.replace(".weight", "")}[{demo.row}, {demo.col}]
      </Rise>
      <div style={{fontFamily: MONO, fontWeight: 500, fontSize: 132, color: flipped ? AMBER : INK, margin: "26px 0 56px",
                   transform: `scale(${flipped ? 1 + 0.06 * (1 - roll) : 1})`}}>
        {sci(shown)}
      </div>
      <div style={{position: "relative", width, height: CELL + 90}}>
        {bitsNow.map((b, i) => {
          const isT = i === target;
          const color = i === 0 ? DIM : i <= 8 ? BLUE : DIM;
          return (
            <div key={i} style={{position: "absolute", left: cellX(i), top: 0, width: CELL, height: CELL, borderRadius: 14,
                                 border: `3px solid ${isT && flipped ? AMBER : color}`, background: isT && flipped ? "rgba(255,176,32,.16)" : "transparent",
                                 display: "flex", alignItems: "center", justifyContent: "center", fontFamily: MONO, fontSize: 50,
                                 color: isT && flipped ? AMBER : INK, transform: `scale(${isT && flipped ? 1 + 0.25 * (1 - pop) + 0.0 : 1})`}}>
              {b}
            </div>
          );
        })}
        {groups.map(([label, a, b]) => (
          <div key={label} style={{position: "absolute", top: CELL + 22, left: cellX(a), width: cellX(b) + CELL - cellX(a),
                                   textAlign: "center", fontFamily: SANS, fontSize: 30, color: DIM, borderTop: `2px solid ${FAINT}`, paddingTop: 12}}>
            {label}
          </div>
        ))}
        <div style={{position: "absolute", left: cellX(target) + CELL / 2 - 18, top: -70 - (1 - arrow) * 30, opacity: arrow,
                     fontSize: 50, color: AMBER, fontFamily: SANS}}>▼</div>
      </div>
      <Rise at={100} style={{fontFamily: SANS, fontWeight: 500, fontSize: 44, color: INK, marginTop: 40}}>
        one bit out of <span style={{fontFamily: MONO, color: AMBER}}>{fmt(demo.total_bits)}</span>
      </Rise>
    </AbsoluteFill>
  );
};

const Pane: React.FC<{title: string; color: string; tokens: string[]; start: number}> = ({title, color, tokens, start}) => {
  const f = useCurrentFrame();
  const n = Math.max(0, Math.min(tokens.length, Math.floor((f - start) / 2)));
  const text = tokens.slice(0, n).join("").replace(/^ +/gm, "");
  const caret = n < tokens.length && Math.floor(f / 8) % 2 === 0;
  return (
    <div style={{width: 820, height: 600, border: `2px solid ${FAINT}`, borderRadius: 24, padding: "34px 40px", boxSizing: "border-box"}}>
      <div style={{display: "flex", alignItems: "center", gap: 16, fontFamily: SANS, fontWeight: 700, fontSize: 34, color: INK, marginBottom: 26}}>
        <div style={{width: 18, height: 18, borderRadius: 9, background: color}} />
        {title}
      </div>
      <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 40, lineHeight: 1.45, color: INK, whiteSpace: "pre-wrap", overflowWrap: "anywhere", overflow: "hidden", maxHeight: 480}}>
        {text}
        <span style={{opacity: caret ? 1 : 0, color}}>▍</span>
      </div>
    </div>
  );
};

const Chat: React.FC<{d: typeof demo; title: React.ReactNode; right: string; note?: string}> = ({d, title, right, note}) => (
  <AbsoluteFill style={{alignItems: "center", paddingTop: 60}}>
    <Rise at={0} style={{fontFamily: SANS, fontWeight: 700, fontSize: 50, color: INK}}>{title}</Rise>
    <div style={{display: "flex", gap: 60, marginTop: 56}}>
      <Pane title="Original" color={BLUE} tokens={d.clean} start={24} />
      <Pane title={right} color={AMBER} tokens={d.flipped.slice(0, 40)} start={24} />
    </div>
    {note && <Rise at={140} style={{fontFamily: SANS, fontWeight: 500, fontSize: 36, color: DIM, marginTop: 34}}>{note}</Rise>}
  </AbsoluteFill>
);

type Bit = {bit: number; role: string; n: number; "no change": number; "different, fluent": number; broken: number};

const Chart = () => {
  const f = useCurrentFrame();
  const bits = summary.bits as Bit[];
  const grow = ease(f, 14, 50);
  const W = 1500, H = 430, BW = 62;
  const step = W / bits.length;
  const b14 = bits.find((b) => b.bit === 14)!;
  const pct14 = Math.round((100 * b14.broken) / b14.n);
  const killBits = Math.round((demo.total_weights * b14.broken) / b14.n);
  const fluentTotal = bits.reduce((a, b) => a + b["different, fluent"], 0);
  return (
    <AbsoluteFill style={{alignItems: "center", paddingTop: 60}}>
      <Rise at={0} style={{fontFamily: SANS, fontWeight: 700, fontSize: 54, color: INK}}>Which bit you flip matters</Rise>
      <Rise at={4} style={{fontFamily: SANS, fontWeight: 500, fontSize: 32, color: DIM, marginTop: 12}}>
        Qwen3-1.7B: {fmt(summary.weights)} random weights × 16 bits each, flipped one at a time
      </Rise>
      <div style={{position: "relative", width: W, height: H + 120, marginTop: 50}}>
        {[0, 50, 100].map((y) => (
          <div key={y} style={{position: "absolute", left: 0, right: 0, top: H - (H * y) / 100, borderTop: `1px solid ${FAINT}`}}>
            <span style={{position: "absolute", left: -78, top: -18, fontFamily: MONO, fontSize: 24, color: DIM}}>{y}%</span>
          </div>
        ))}
        {bits.map((b, i) => {
          const broken = (H * b.broken) / b.n * grow;
          const fluent = (H * b["different, fluent"]) / b.n * grow;
          const x = i * step + (step - BW) / 2;
          return (
            <React.Fragment key={b.bit}>
              {fluent > 0.5 && <div style={{position: "absolute", left: x, width: BW, top: H - broken - fluent - (broken > 0 ? 2 : 0), height: fluent, background: BLUE, borderRadius: broken > 0 ? 0 : "4px 4px 0 0"}} />}
              {broken > 0.5 && <div style={{position: "absolute", left: x, width: BW, top: H - broken, height: broken, background: AMBER, borderRadius: fluent > 0.5 ? 0 : "4px 4px 0 0"}} />}
              <div style={{position: "absolute", left: x, width: BW, top: H + 14, textAlign: "center", fontFamily: MONO, fontSize: 24, color: b.bit === 14 ? AMBER : DIM}}>{b.bit}</div>
            </React.Fragment>
          );
        })}
        {([["sign", 0, 0], ["exponent", 1, 8], ["mantissa", 9, 15]] as [string, number, number][]).map(([l, a, z]) => (
          <div key={l} style={{position: "absolute", top: H + 58, left: a * step + 6, width: (z - a + 1) * step - 12, textAlign: "center",
                               borderTop: `2px solid ${FAINT}`, paddingTop: 8, fontFamily: SANS, fontSize: 26, color: DIM}}>{l}</div>
        ))}
        <div style={{position: "absolute", left: 2 * step + 6, top: -6, opacity: ease(f, 54, 66), fontFamily: SANS, fontWeight: 700, fontSize: 30, color: AMBER}}>
          ← broke the model in {pct14}% of weights
        </div>
        <div style={{position: "absolute", right: 0, top: 40, display: "flex", gap: 30, fontFamily: SANS, fontSize: 26, color: DIM}}>
          <span><span style={{display: "inline-block", width: 18, height: 18, background: AMBER, borderRadius: 4, marginRight: 10}} />broken</span>
          {fluentTotal > 0 && <span><span style={{display: "inline-block", width: 18, height: 18, background: BLUE, borderRadius: 4, marginRight: 10}} />fluent, different answer</span>}
        </div>
      </div>
      <Rise at={110} style={{fontFamily: SANS, fontWeight: 700, fontSize: 46, color: INK, marginTop: 10}}>
        That's about <span style={{color: AMBER}}>{(killBits / 1e9).toFixed(1)} billion</span> bits that can each break it alone.
      </Rise>
      <Rise at={175} style={{fontFamily: SANS, fontWeight: 500, fontSize: 36, color: DIM, marginTop: 22}}>
        Survivors: attention query and key weights. QK-norm squashes the huge value back down.
      </Rise>
    </AbsoluteFill>
  );
};

const End = () => (
  <AbsoluteFill style={{justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 34}}>
    <Rise at={0} style={{fontFamily: SANS, fontWeight: 700, fontSize: 58, color: INK}}>My {demo.gpu.replace("NVIDIA GeForce ", "")} has no ECC memory.</Rise>
    <Rise at={22} style={{fontFamily: SANS, fontWeight: 500, fontSize: 40, color: DIM, maxWidth: 1400, textAlign: "center", lineHeight: 1.4}}>
      Rowhammer attacks have flipped single bits in GPU memory (GPUHammer, USENIX Security 2025).
    </Rise>
    <Rise at={50} style={{fontFamily: MONO, fontSize: 46, color: BLUE, marginTop: 30}}>github.com/suryacks/bitflip</Rise>
  </AbsoluteFill>
);

export const BitFlip: React.FC = () => {
  let t = 0;
  const at = (n: number) => { const s = t; t += n; return s; };
  return (
    <AbsoluteFill style={{background: BG}}>
      <Fonts />
      <Sequence from={at(SCENES.hook)} durationInFrames={SCENES.hook}><Hook /></Sequence>
      <Sequence from={at(SCENES.weight)} durationInFrames={SCENES.weight}><Weight /></Sequence>
      <Sequence from={at(SCENES.chat)} durationInFrames={SCENES.chat}><Chat d={demo} title={<>“{demo.question}”</>} right="1 bit flipped" /></Sequence>
      <Sequence from={at(SCENES.ocean)} durationInFrames={SCENES.ocean}>
        <Chat d={ocean} title={<>Now flip one bit in the word <span style={{color: AMBER}}>“ocean”</span></>} right="1 bit flipped in “ocean”"
              note="Input and output share that table, so “ocean” now wins every prediction." />
      </Sequence>
      <Sequence from={at(SCENES.chart)} durationInFrames={SCENES.chart}><Chart /></Sequence>
      <Sequence from={at(SCENES.end)} durationInFrames={SCENES.end}><End /></Sequence>
    </AbsoluteFill>
  );
};

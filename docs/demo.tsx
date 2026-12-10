import React from "react";
import {
  AbsoluteFill,
  Composition,
  Easing,
  interpolate,
  registerRoot,
  useCurrentFrame,
} from "remotion";

type Outcome = "passed" | "failed" | "skipped";
type Track = {
  state: string;
  counts: Record<Outcome, number>;
};
type Result = {
  subject: string;
  recommendation: string;
  tracks: { conventional: Track; "ai-agent": Track };
};
type Props = { result: Result };

const ink = "#101a26";
const panel = "#152331";
const line = "#2a3e50";
const text = "#f1f6f7";
const secondary = "#b4c5d0";
const mint = "#9eeed9";
const amber = "#ffcb9d";
const mono = '"SFMono-Regular", Consolas, "Liberation Mono", monospace';

const ease = (frame: number, start: number, end: number) =>
  interpolate(frame, [start, end], [0, 1], {
    easing: Easing.out(Easing.cubic),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

function Mark() {
  return (
    <div style={{ width: 30, height: 30, position: "relative" }}>
      <div style={{ position: "absolute", inset: "0 8px 8px 0", border: `2px solid ${mint}`, borderRadius: 5 }} />
      <div style={{ position: "absolute", inset: "8px 0 0 8px", border: `2px solid ${mint}`, borderRadius: 5, background: ink }} />
      <div style={{ position: "absolute", inset: "15px 7px 7px 15px", borderRadius: 2, background: mint }} />
    </div>
  );
}

function TrackCard({name, format, track, activity}: {
  name: string;
  format: string;
  track: Track;
  activity: number;
}) {
  const accent = track.state === "passed" ? mint : amber;
  return (
    <div style={{
      flex: 1, minWidth: 0, height: 80, boxSizing: "border-box", position: "relative",
      background: panel, border: `1px solid ${line}`, borderRadius: 12,
      padding: "13px 16px", overflow: "hidden",
    }}>
      <div style={{fontSize: 23, fontWeight: 650}}>{name}</div>
      <div style={{position: "absolute", top: 45, fontSize: 19, color: secondary, opacity: 1 - activity}}>
        {format}
      </div>
      <div style={{
        position: "absolute", top: 45, fontSize: 19, color: secondary,
        opacity: activity, transform: `translateY(${(1 - activity) * 6}px)`,
      }}>
        {track.counts.passed} passed · {track.counts.failed} failed · {track.counts.skipped} skipped
      </div>
      <div style={{
        position: "absolute", top: 15, right: 15, opacity: activity,
        color: accent, fontFamily: mono, fontSize: 16, fontWeight: 700,
        letterSpacing: 0.6, textTransform: "uppercase",
      }}>
        {track.state}
      </div>
    </div>
  );
}

function Demo({result}: Props) {
  const frame = useCurrentFrame();
  const first = ease(frame, 11, 18);
  const second = ease(frame, 17, 25);
  const decision = ease(frame, 24, 31);
  const verdictColor = result.recommendation === "proceed" ? mint : amber;

  return (
    <AbsoluteFill style={{
      backgroundColor: ink, color: text, fontFamily: "system-ui, sans-serif", boxSizing: "border-box",
      border: "1px solid #293a4b", borderRadius: 22, padding: "26px 31px", overflow: "hidden",
    }}>
      <div style={{display: "flex", width: "100%", justifyContent: "space-between", alignItems: "center"}}>
        <div style={{display: "flex", alignItems: "center", gap: 11, fontSize: 18, fontWeight: 700, letterSpacing: 1.5}}>
          <Mark /> AI QA HUB
        </div>
        <div style={{fontFamily: mono, fontSize: 16, color: secondary, letterSpacing: 0.6}}>SYNTHETIC RUN</div>
      </div>
      <div style={{padding: "20px 0 16px", fontSize: 48, lineHeight: 1, letterSpacing: -2.6, fontWeight: 700}}>
        From checks to a release decision
      </div>
      <div style={{
        position: "relative", border: `1px solid ${line}`, borderRadius: 12, background: "#0c1520",
        padding: "15px 18px 14px", fontFamily: mono, fontSize: 22, lineHeight: "29px", whiteSpace: "pre",
      }}>
        <div><span style={{color: mint}}>$</span>{" qa-hub assess --subject "}{result.subject}{" \\"}</div>
        <div>{"    --junit examples/tests.xml \\"}</div>
        <div>{"    --agent-eval examples/agent-eval.json"}</div>
        <div style={{
          width: `${(0.1 + 0.9 * ease(frame, 7, 23)) * 100}%`, height: 2, position: "absolute",
          left: 0, bottom: 0, borderRadius: 2, background: mint, opacity: 0.62 * ease(frame, 6, 13),
        }} />
      </div>
      <div style={{display: "flex", gap: 12, marginTop: 12}}>
        <TrackCard name="Conventional" format="JUnit XML" track={result.tracks.conventional} activity={first} />
        <TrackCard name="AI agent" format="Agent-evaluation JSON" track={result.tracks["ai-agent"]} activity={second} />
      </div>
      <div style={{
        marginTop: 12, height: 62, boxSizing: "border-box", display: "flex", alignItems: "center",
        justifyContent: "space-between", padding: "0 16px", border: `1px solid ${line}`, borderRadius: 12,
        background: "#1c2c38", fontSize: 23, fontWeight: 650,
      }}>
        Advisory recommendation
        <span style={{
          opacity: decision, transform: `translateX(${(1 - decision) * 10}px)`, color: "#251e19",
          background: verdictColor, padding: "5px 14px", borderRadius: 7, textTransform: "uppercase",
          fontFamily: mono, fontWeight: 800, fontSize: 21, letterSpacing: 0.8,
        }}>
          {result.recommendation}
        </span>
      </div>
    </AbsoluteFill>
  );
}

const defaults: Props = {
  result: {
    subject: "demo-v1",
    recommendation: "",
    tracks: {
      conventional: { state: "", counts: { passed: 0, failed: 0, skipped: 0 } },
      "ai-agent": { state: "", counts: { passed: 0, failed: 0, skipped: 0 } },
    },
  },
};

registerRoot(() => (
  <Composition
    id="ReadinessDemo"
    component={Demo}
    durationInFrames={72}
    fps={15}
    width={900}
    height={486}
    defaultProps={defaults}
  />
));

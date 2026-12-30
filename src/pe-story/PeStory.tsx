// Phillips English story Short (9:16): a newspaper-collage world painted in code (scripts/collage/pe_story_art.py),
// travelled by one camera (no slide fades: Bang Motion's anti-PPT rule). Words, colours and timings: config.json.
import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import cfg from "./config.json";
import man from "./layers.json";

type Layer = (typeof man.layers)[number];
const STEP = cfg.sectionStep;
const ease = Easing.bezier(0.65, 0, 0.25, 1);

// camera: quick whip down to each section, slow push while it holds
const cameraAt = (t: number) => {
  const secs = cfg.sections;
  let y = 0, scale = 1;
  for (let i = 0; i < secs.length; i++) {
    const s = secs[i];
    if (i > 0) {
      const m0 = s.t0 - cfg.camera.moveIn * 0.6, m1 = s.t0 + cfg.camera.moveIn * 0.4;
      const k = interpolate(t, [m0, m1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
      y += k * STEP;
    }
  }
  // which section are we holding in, and how far through it
  const cur = [...secs].reverse().find((s) => t >= s.t0) ?? secs[0];
  const p = interpolate(t, [cur.t0, cur.t1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const settle = interpolate(t, [cur.t0, cur.t0 + 0.5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  y += p * cfg.camera.drift;
  scale = 1 + cfg.camera.zoomHold * p * settle;
  return { y, scale };
};

const LayerImg: React.FC<{ l: Layer; t: number; fps: number; frame: number }> = ({ l, t, fps, frame }) => {
  const start = Math.round(l.t * fps);
  if (frame < start) return null;
  const f = frame - start;
  let tx = 0, ty = 0, sc = 1, rot = 0, op = 1, clip = "none", origin = "50% 50%", sx = 1;
  const sp = (damping = 13, stiffness = 140, mass = 0.8) => spring({ frame: f, fps, config: { damping, stiffness, mass } });
  switch (l.anim) {
    case "slide-l":
    case "slide-r": {
      const s = sp(16, 120, 0.9);
      tx = (1 - s) * (l.anim === "slide-l" ? -1 : 1) * 1150; rot = (1 - s) * (l.anim === "slide-l" ? -6 : 6);
      break;
    }
    case "drop": {
      const s = sp(11, 170, 0.6);
      ty = (1 - s) * -160; sc = 1 + (1 - s) * 0.35; rot = (1 - s) * 14;
      op = interpolate(f, [0, 3], [0, 1], { extrapolateRight: "clamp" });
      break;
    }
    case "pop": {
      const s = sp(10, 150, 0.7);
      sc = 0.55 + 0.45 * s; op = interpolate(f, [0, 3], [0, 1], { extrapolateRight: "clamp" });
      break;
    }
    case "stamp": {
      const s = sp(18, 380, 0.5);
      sc = 1 + (1 - s) * 0.6; op = interpolate(f, [0, 2], [0, 1], { extrapolateRight: "clamp" });
      break;
    }
    case "tape": {
      sx = interpolate(f, [0, 7], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }); origin = "0% 50%";
      break;
    }
    case "draw": {
      const k = interpolate(f, [0, 0.55 * fps], [0, 100], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
      clip = `inset(0 ${100 - k}% 0 0)`;
      break;
    }
  }
  return (
    <Img src={staticFile(l.file)} style={{
      position: "absolute", left: l.x, top: l.y, width: l.w, height: l.h, opacity: op, clipPath: clip,
      transform: `translate(${tx}px, ${ty}px) rotate(${rot}deg) scale(${sc * sx}, ${sc})`, transformOrigin: origin,
    }} />
  );
};

export const PeStory: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const cam = cameraAt(t);
  // only layers near the camera window are mounted
  const vis = man.layers.filter((l) => l.y + l.h > cam.y - 400 && l.y < cam.y + height + 400);
  return (
    <AbsoluteFill style={{ backgroundColor: "#b28a5b", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width, height: man.worldHeight,
        transform: `translateY(${-cam.y}px)`, }}>
        <div style={{ position: "absolute", inset: 0, transform: `scale(${cam.scale})`, transformOrigin: `${width / 2}px ${cam.y + height / 2}px` }}>
          <Img src={staticFile(man.board)} style={{ position: "absolute", left: 0, top: 0, width, height: man.worldHeight }} />
          {vis.map((l) => <LayerImg key={l.file} l={l} t={t} fps={fps} frame={frame} />)}
        </div>
      </div>
      {/* lens: soft vignette + paper grain */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 60% at 45% 40%, rgba(0,0,0,0) 55%, rgba(30,18,6,0.38) 100%)" }} />
      <AbsoluteFill style={{ opacity: 0.18, mixBlendMode: "overlay" }}>
        <svg width={width} height={height}>
          <filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={frame % 12} /></filter>
          <rect width={width} height={height} filter="url(#g)" />
        </svg>
      </AbsoluteFill>
      {cfg.audio ? <Audio src={staticFile(cfg.audio)} /> : null}
    </AbsoluteFill>
  );
};

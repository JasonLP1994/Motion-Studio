// Military title opener: Blender contour terrain (rendered video) + HUD drawn here. All words/timings in config.ts.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame, continueRender, delayRender } from "remotion";
import { militaryConfig as C } from "./config";
import targets from "./targets.json";

const W = C.output.width, H = C.output.height, K = C.colours;
const T = targets as unknown as { frames: Record<string, { id: string; label: string; x: number; y: number }[]> };
const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const rnd = (s: number) => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const mono = C.fonts.mono.family, slam = C.fonts.slam.family, head = C.fonts.head.family;
const fh = delayRender("fonts");
Promise.all(Object.values(C.fonts).map((f) => new FontFace(f.family, `url(${staticFile(f.file)})`, { weight: f.weight }).load().then((ff) => document.fonts.add(ff)))).then(() => continueRender(fh));

const typed = (text: string, f: number, at: number, cps = 1.5) => text.slice(0, Math.floor(clamp((f - at) * cps, 0, text.length)));

// glitch: RGB-split slices of the terrain for a few frames around each section cut
const Terrain: React.FC<{ f: number }> = ({ f }) => {
  const g = C.glitchAt.map((a) => Math.abs(f - a) < C.glitchFrames / 2 ? 1 - Math.abs(f - a) / (C.glitchFrames / 2) : 0).reduce((a, b) => Math.max(a, b), 0);
  const slamOn = C.slams.some((s) => f >= s.from && f < s.to);
  const base = <OffthreadVideo src={staticFile(C.terrain)} muted style={{ width: W, height: H }} />;
  const dim = slamOn ? 0.28 : f < C.uplink.static[1] ? interpolate(f, [8, C.uplink.static[1]], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  return (
    <AbsoluteFill style={{ opacity: dim * (f < C.uplink.static[1] && rnd(f) > 0.6 ? 0.25 : 1) }}>
      {g > 0 ? (
        <>
          {Array.from({ length: 6 }, (_, i) => (
            <AbsoluteFill key={i} style={{ clipPath: `inset(${i * 16.66}% 0 ${100 - (i + 1) * 16.66}% 0)`, transform: `translateX(${(rnd(f * 7 + i) - 0.5) * 160 * g}px)` }}>{base}</AbsoluteFill>
          ))}
          <AbsoluteFill style={{ mixBlendMode: "screen", opacity: 0.5 * g, transform: `translateX(${14 * g}px)`, filter: "sepia(1) saturate(6) hue-rotate(-50deg)" }}>{base}</AbsoluteFill>
        </>
      ) : base}
    </AbsoluteFill>
  );
};

const Static: React.FC<{ f: number }> = ({ f }) => {
  if (f > C.uplink.static[1]) return null;
  const a = interpolate(f, [0, C.uplink.static[1]], [0.55, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity: a, mixBlendMode: "screen" }}>
      <svg width={W} height={H}><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f} /><feColorMatrix type="saturate" values="0" /></filter>
        <rect width={W} height={H} filter="url(#n)" /></svg>
    </AbsoluteFill>
  );
};

// HUD chrome: sector + ticking coordinates (top left), timecode (top right), heading tape (bottom), altitude ladder (right)
const Chrome: React.FC<{ f: number }> = ({ f }) => {
  if (f < C.hudFrom || f > C.hudTo) return null;
  const a = clamp((f - C.hudFrom) / 12) * clamp((C.hudTo - f) / 12);
  const lat = (34.0521 + f * 0.00011).toFixed(4), lon = (118.2437 - f * 0.00017).toFixed(4);
  const s = Math.floor(f / 30), tc = `T+00:${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}:${String(f % 30).padStart(2, "0")}`;
  const heading = (f * 0.18 + 40) % 360, alt = Math.round(interpolate(f, [0, 420, 780, 1080, 1180], [3000, 2600, 950, 1100, 2400]));
  const txt: React.CSSProperties = { position: "absolute", fontFamily: mono, fontSize: 20, color: K.dim, letterSpacing: 3 };
  return (
    <AbsoluteFill style={{ opacity: a }}>
      <div style={{ ...txt, left: 64, top: 52, color: K.line }}>{C.sector}</div>
      <div style={{ ...txt, left: 64, top: 82 }}>{`${lat}° N  ${lon}° W`}</div>
      <div style={{ ...txt, right: 64, top: 52, color: K.line }}><span style={{ color: K.lime, opacity: Math.floor(f / 15) % 2 ? 1 : 0.25 }}>● </span>{tc}</div>
      {/* heading tape */}
      <div style={{ position: "absolute", left: W / 2 - 360, bottom: 58, width: 720, height: 40, overflow: "hidden" }}>
        {Array.from({ length: 41 }, (_, i) => {
          const deg = Math.floor(heading / 5) * 5 + (i - 20) * 5, x = 360 + (deg - heading) * 9;
          return <div key={i} style={{ position: "absolute", left: x, top: deg % 15 === 0 ? 0 : 10, width: 1, height: deg % 15 === 0 ? 16 : 8, background: K.dim }}>
            {deg % 45 === 0 && <span style={{ position: "absolute", top: 18, left: -14, fontFamily: mono, fontSize: 14, color: K.dim }}>{String(((deg % 360) + 360) % 360).padStart(3, "0")}</span>}</div>;
        })}
        <div style={{ position: "absolute", left: 359, top: 0, width: 2, height: 22, background: K.lime }} />
      </div>
      {/* altitude ladder */}
      <div style={{ position: "absolute", right: 64, top: H / 2 - 160, width: 90, height: 320, overflow: "hidden" }}>
        {Array.from({ length: 21 }, (_, i) => {
          const v = Math.floor(alt / 50) * 50 + (i - 10) * 50, y = 160 - (v - alt) * 0.64;
          return <div key={i} style={{ position: "absolute", right: 0, top: y, width: v % 250 === 0 ? 26 : 12, height: 1, background: K.faint }}>
            {v % 250 === 0 && <span style={{ position: "absolute", right: 32, top: -9, fontFamily: mono, fontSize: 14, color: K.dim }}>{v}</span>}</div>;
        })}
        <div style={{ position: "absolute", right: 30, top: 150, fontFamily: mono, fontSize: 18, color: K.lime }}>{alt}</div>
      </div>
    </AbsoluteFill>
  );
};

// lime target brackets that close onto tracked terrain points, with a typed label
const Targets: React.FC<{ f: number }> = ({ f }) => {
  const rows = T.frames[String(f)] || [];
  return (
    <AbsoluteFill>
      {rows.filter((r) => r.id !== "CTR").map((r) => {
        const first = Math.min(...Object.keys(T.frames).filter((k) => (T.frames[k] || []).some((q) => q.id === r.id)).map(Number));
        const age = f - first, close = interpolate(age, [0, 12], [90, 26], { extrapolateRight: "clamp", easing: Easing.out(Easing.exp) });
        const s = close, c = age >= 12 ? K.lime : K.line, L = 12;
        const corner = (dx: number, dy: number) => <div style={{ position: "absolute", left: r.x + dx * s - (dx < 0 ? 0 : L), top: r.y + dy * s - (dy < 0 ? 0 : L), width: L, height: L,
          borderLeft: dx < 0 ? `2px solid ${c}` : undefined, borderRight: dx > 0 ? `2px solid ${c}` : undefined, borderTop: dy < 0 ? `2px solid ${c}` : undefined, borderBottom: dy > 0 ? `2px solid ${c}` : undefined }} />;
        return (
          <React.Fragment key={r.id}>
            {corner(-1, -1)}{corner(1, -1)}{corner(-1, 1)}{corner(1, 1)}
            <div style={{ position: "absolute", left: r.x + 40, top: r.y - 52, fontFamily: mono, fontSize: 18, letterSpacing: 2, color: c }}>{typed(r.label, f, first + 8, 2)}</div>
            {age >= 12 && <div style={{ position: "absolute", left: r.x + 40, top: r.y - 28, fontFamily: mono, fontSize: 15, letterSpacing: 4, color: K.lime }}>LOCKED</div>}
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};

const SlamWord: React.FC<{ f: number }> = ({ f }) => {
  const s = C.slams.find((q) => f >= q.from && f < q.to);
  if (!s) return null;
  const t = f - s.from, punch = interpolate(t, [0, 3, 10], [1.25, 0.98, 1.0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const split = t < 6 ? (6 - t) * 3 : 0, out = clamp((s.to - f) / 4);
  const style: React.CSSProperties = { position: "absolute", width: W, top: H / 2 - 170, textAlign: "center", fontFamily: slam, fontSize: 300, letterSpacing: 18, lineHeight: "340px" };
  return (
    <AbsoluteFill style={{ opacity: out, transform: `scale(${punch})` }}>
      {split > 0 && <div style={{ ...style, color: "rgba(255,0,60,0.7)", transform: `translateX(${split}px)` }}>{s.word}</div>}
      {split > 0 && <div style={{ ...style, color: "rgba(0,255,255,0.7)", transform: `translateX(${-split}px)` }}>{s.word}</div>}
      <div style={{ ...style, color: K.line }}>{s.word}</div>
    </AbsoluteFill>
  );
};

const Credits: React.FC<{ f: number }> = ({ f }) => (
  <>
    {C.credits.filter((c) => f >= c.from && f <= c.to).map((c) => {
      const a = clamp((f - c.from) / 10) * clamp((c.to - f) / 10), y = interpolate(f - c.from, [0, 12], [14, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.exp) });
      return (
        <div key={c.role} style={{ position: "absolute", left: 120, bottom: 150, opacity: a, transform: `translateY(${y}px)` }}>
          <div style={{ fontFamily: mono, fontSize: 18, letterSpacing: 6, color: K.dim }}>{c.role}</div>
          <div style={{ fontFamily: head, fontSize: 40, letterSpacing: 6, color: K.line, marginTop: 6 }}>{c.name}</div>
        </div>
      );
    })}
  </>
);

const Scan: React.FC<{ f: number }> = ({ f }) => {
  if (f < C.scan.from || f > C.scan.to) return null;
  const y = interpolate(f, [C.scan.from, C.scan.to], [-40, H + 40]);
  return <AbsoluteFill><div style={{ position: "absolute", top: y, left: 0, width: W, height: 2, background: K.lime, boxShadow: `0 0 18px 4px rgba(199,249,68,0.45)` }} />
    <div style={{ position: "absolute", top: y + 8, left: 64, fontFamily: mono, fontSize: 16, letterSpacing: 4, color: K.lime }}>{`SCAN ${Math.round(interpolate(f, [C.scan.from, C.scan.to], [0, 100]))}%`}</div></AbsoluteFill>;
};

const Ending: React.FC<{ f: number }> = ({ f }) => {
  const E = C.ending; if (f < E.reticleFrom) return null;
  const ctr = (T.frames[String(Math.min(f, 1350))] || []).find((r) => r.id === "CTR") || { x: W / 2, y: H / 2 };
  const R = interpolate(f, [E.reticleFrom, E.lockAt], [520, 150], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const spin = interpolate(f, [E.reticleFrom, E.lockAt], [90, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const locked = f >= E.lockAt, logoK = clamp((f - E.logoAt) / 14), dimBg = clamp((f - E.lockAt) / 20) * 0.86;
  const s = 1.25, ox = W / 2 - (E.imgW * s) / 2, oy = H / 2 - (E.imgH * s) / 2;
  const piece = (p: { x0: number; y0: number; x1: number; y1: number }, st: React.CSSProperties) => (
    <div style={{ position: "absolute", left: ox + p.x0 * s, top: oy + p.y0 * s, width: (p.x1 - p.x0) * s, height: (p.y1 - p.y0) * s, overflow: "hidden", ...st }}>
      <Img src={staticFile(E.logo)} style={{ position: "absolute", left: -p.x0 * s, top: -p.y0 * s, width: E.imgW * s, height: E.imgH * s }} /></div>);
  const cx = interpolate(logoK, [0, 1], [ctr.x, ox + ((E.circle.x0 + E.circle.x1) / 2) * s]), cy = interpolate(logoK, [0, 1], [ctr.y, oy + ((E.circle.y0 + E.circle.y1) / 2) * s]);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: K.black, opacity: dimBg }} />
      {logoK < 1 && (
        <div style={{ position: "absolute", left: cx - R, top: cy - R, width: R * 2, height: R * 2, borderRadius: "50%", border: `2px solid ${locked ? K.lime : K.line}`, transform: `rotate(${spin}deg)`, opacity: 1 - logoK }}>
          {[0, 90, 180, 270].map((d) => <div key={d} style={{ position: "absolute", left: R - 1, top: -18, width: 2, height: 36, background: locked ? K.lime : K.line, transformOrigin: `1px ${R + 18}px`, transform: `rotate(${d}deg)` }} />)}
        </div>
      )}
      {logoK > 0 && piece(E.circle, { opacity: logoK, transform: `scale(${interpolate(logoK, [0, 1], [0.6, 1])})` })}
      {piece(E.words, { clipPath: `inset(0 ${100 - clamp((f - E.logoAt - 10) / 12) * 100}% 0 0)`, filter: "brightness(0) invert(1)" })}
      {locked && logoK < 1 && <div style={{ position: "absolute", left: cx + R + 24, top: cy - 12, fontFamily: mono, fontSize: 20, letterSpacing: 5, color: K.lime }}>TARGET LOCKED</div>}
    </AbsoluteFill>
  );
};

export const MilitaryTitle: React.FC = () => {
  const f = useCurrentFrame();
  const U = C.uplink, O = C.overview;
  return (
    <AbsoluteFill style={{ background: K.black }}>
      <Terrain f={f} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.5) 100%)" }} />
      <Static f={f} />
      <Chrome f={f} />
      <Targets f={f} />
      <Scan f={f} />
      {f >= U.typeAt && f < U.to && <div style={{ position: "absolute", left: 0, top: H / 2 - 50, width: 1100, height: 100, background: "linear-gradient(90deg, rgba(5,6,6,0.85) 60%, rgba(5,6,6,0))", opacity: clamp((U.to - f) / 8) }} />}
      {f >= U.typeAt && f < U.to && <div style={{ position: "absolute", left: 120, top: H / 2 - 20, fontFamily: mono, fontSize: 34, letterSpacing: 6, color: K.line, opacity: clamp((U.to - f) / 8) }}>
        {typed(U.text, f, U.typeAt)}<span style={{ opacity: Math.floor(f / 8) % 2, color: K.lime }}>█</span></div>}
      {f >= O.from && f < O.to && <div style={{ position: "absolute", left: 0, top: 122, width: 1000, height: 84, background: "linear-gradient(90deg, rgba(5,6,6,0.85) 60%, rgba(5,6,6,0))", opacity: clamp((O.to - f) / 8) }} />}
      {f >= O.from && f < O.to && <div style={{ position: "absolute", left: 120, top: 150, fontFamily: mono, fontSize: 26, letterSpacing: 6, color: K.line, opacity: clamp((O.to - f) / 8) }}>
        {typed(O.text, f, O.from)}<span style={{ opacity: Math.floor(f / 8) % 2, color: K.lime }}>█</span></div>}
      <Credits f={f} />
      <SlamWord f={f} />
      <Ending f={f} />
    </AbsoluteFill>
  );
};

// Military title opener: every word, colour, font and timing in one place (frames @ 30 fps, 1350 total).
export const militaryConfig = {
  output: { width: 1920, height: 1080, fps: 30, frames: 1350 },
  terrain: "military/terrain.mp4",
  colours: { line: "#EDEEEA", dim: "rgba(237,238,234,0.55)", faint: "rgba(237,238,234,0.25)", lime: "#C7F944", black: "#050606" },
  fonts: {
    slam: { family: "AntonX", file: "fonts/anton-latin-400-normal.woff2", weight: "400" },
    mono: { family: "MonoX", file: "fonts/LiberationMono-Bold.ttf", weight: "700" },
    head: { family: "InterX", file: "fonts/inter-latin-800-normal.woff2", weight: "800" },
  },
  uplink: { from: 0, to: 120, text: "UPLINK ESTABLISHED // SECTOR 07", typeAt: 18, static: [0, 40] },
  overview: { text: "TERRAIN OVERVIEW // INITIATING", from: 430, to: 540 },
  hudFrom: 110, hudTo: 1180,
  sector: "SECTOR 07 // GRID 34T",
  slams: [
    { word: "RECON", from: 360, to: 420 },
    { word: "PRECISION", from: 720, to: 780 },
    { word: "COMMAND", from: 1080, to: 1140 },
  ],
  credits: [
    { role: "MOTION DESIGN", name: "PHILLIPS DIGITAL", from: 180, to: 300 },
    { role: "3D", name: "PHILLIPS DIGITAL", from: 600, to: 700 },
    { role: "DIRECTION", name: "PHILLIPS DIGITAL", from: 930, to: 1030 },
  ],
  glitchAt: [120, 360, 420, 720, 780, 1080, 1140], glitchFrames: 6,
  scan: { from: 860, to: 960 },
  ending: { reticleFrom: 1180, lockAt: 1240, logoAt: 1262, logo: "logo/phillips-digital-logo-alpha.png", imgW: 992, imgH: 568,
            circle: { x0: 40, y0: 148, x1: 258, y1: 418 }, words: { x0: 312, y0: 86, x1: 775, y1: 490 } },
  sfx: {},
};

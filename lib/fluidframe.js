/**
 * FluidFrame Motion Studio — Runtime Core (v1.0.0)
 * Author: Shihab Miah (https://github.com/Shihab-Miah)
 * License: MIT
 *
 * Zero-dependency ES module for Canvas, SVG, DOM, Three.js, and Remotion animations.
 * Provides analytical frame-rate independent springs, Newton-Raphson cubic-bezier
 * curves, centripetal Catmull-Rom arc-length paths, multi-link kinematic chains,
 * lagged parallax camera rigs, tinted dual-pass shadow math, and subtle Web Audio cues.
 */

export const EASING = {
  arrival: [0.14, 1.0, 0.28, 1.0],
  departure: [0.68, 0.0, 0.86, 0.0],
  glide: [0.62, 0.0, 0.34, 1.0],
  snapSettle: [0.22, 1.32, 0.44, 1.0],
  heavyLand: [0.18, 0.92, 0.26, 1.0],
  gentleDrift: [0.42, 0.0, 0.58, 1.0],
};

export const SPRINGS = {
  silky: { stiffness: 155, damping: 25, mass: 1.0 },
  taut: { stiffness: 310, damping: 28, mass: 1.0 },
  buoyant: { stiffness: 220, damping: 16, mass: 1.0 },
  weighted: { stiffness: 135, damping: 22, mass: 1.6 },
  micro: { stiffness: 420, damping: 34, mass: 0.9 },
};

export const clamp = (v, lo = 0, hi = 1) => (v < lo ? lo : v > hi ? hi : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const invLerp = (a, b, v) => clamp((v - a) / Math.max(1e-6, b - a));

/** Build a cubic-bezier evaluator matching CSS cubic-bezier(p1x, p1y, p2x, p2y). */
export function makeBezier(p1x, p1y, p2x, p2y) {
  const cx = 3 * p1x;
  const bx = 3 * (p2x - p1x) - cx;
  const ax = 1 - cx - bx;
  const cy = 3 * p1y;
  const by = 3 * (p2y - p1y) - cy;
  const ay = 1 - cy - by;

  const sampleX = u => ((ax * u + bx) * u + cx) * u;
  const sampleY = u => ((ay * u + by) * u + cy) * u;
  const slopeX = u => (3 * ax * u + 2 * bx) * u + cx;

  return function ease(t) {
    if (t <= 0) return 0;
    if (t >= 1) return 1;
    let u = t;
    for (let i = 0; i < 8; i++) {
      const err = sampleX(u) - t;
      if (Math.abs(err) < 1e-7) return sampleY(u);
      const d = slopeX(u);
      if (Math.abs(d) < 1e-6) break;
      u -= err / d;
    }
    let lo = 0;
    let hi = 1;
    u = clamp(u);
    for (let i = 0; i < 16; i++) {
      const x = sampleX(u);
      if (Math.abs(x - t) < 1e-7) break;
      if (x < t) lo = u;
      else hi = u;
      u = 0.5 * (lo + hi);
    }
    return sampleY(u);
  };
}

/** Exact closed-form damped harmonic oscillator — identical trajectory at 24/30/60/120 fps. */
export function evalSpring(t, start = 0, target = 1, v0 = 0, preset = SPRINGS.silky) {
  if (t <= 0) return { value: start, velocity: v0 };
  const { stiffness: k, damping: c, mass: m } = preset;
  const w0 = Math.sqrt(k / m);
  const zeta = c / (2 * Math.sqrt(k * m));
  const x0 = start - target;
  let disp;
  let vel;

  if (zeta < 1 - 1e-6) {
    const wd = w0 * Math.sqrt(1 - zeta * zeta);
    const env = Math.exp(-zeta * w0 * t);
    const b = (v0 + zeta * w0 * x0) / wd;
    const ct = Math.cos(wd * t);
    const st = Math.sin(wd * t);
    disp = env * (x0 * ct + b * st);
    vel = env * ((-zeta * w0 * x0 + wd * b) * ct + (-zeta * w0 * b - wd * x0) * st);
  } else if (zeta > 1 + 1e-6) {
    const root = Math.sqrt(zeta * zeta - 1);
    const r1 = -w0 * (zeta - root);
    const r2 = -w0 * (zeta + root);
    const c1 = (v0 - r2 * x0) / (r1 - r2);
    const c2 = x0 - c1;
    const e1 = Math.exp(r1 * t);
    const e2 = Math.exp(r2 * t);
    disp = c1 * e1 + c2 * e2;
    vel = c1 * r1 * e1 + c2 * r2 * e2;
  } else {
    const env = Math.exp(-w0 * t);
    const c2 = v0 + w0 * x0;
    disp = env * (x0 + c2 * t);
    vel = env * (c2 - w0 * (x0 + c2 * t));
  }
  return { value: target + disp, velocity: vel };
}

/** Centripetal Catmull-Rom arc-length path sampler for smooth curved motion. */
export class ArcPath {
  constructor(points, samplesPerSegment = 24) {
    if (!Array.isArray(points) || points.length < 2) {
      throw new Error("ArcPath requires at least 2 control points.");
    }
    const p = points;
    const padStart = { x: 2 * p[0].x - p[1].x, y: 2 * p[0].y - p[1].y };
    const padEnd = {
      x: 2 * p[p.length - 1].x - p[p.length - 2].x,
      y: 2 * p[p.length - 1].y - p[p.length - 2].y,
    };
    const ext = [padStart, ...p, padEnd];
    this.table = [];
    let length = 0;
    let prev = null;

    for (let i = 0; i < p.length - 1; i++) {
      const [p0, p1, p2, p3] = [ext[i], ext[i + 1], ext[i + 2], ext[i + 3]];
      const startJ = i === 0 ? 0 : 1;
      for (let j = startJ; j <= samplesPerSegment; j++) {
        const pt = ArcPath._interp(p0, p1, p2, p3, j / samplesPerSegment);
        if (prev) length += Math.hypot(pt.x - prev.x, pt.y - prev.y);
        this.table.push({ s: length, x: pt.x, y: pt.y });
        prev = pt;
      }
    }
    this.totalLength = length;
  }

  static _interp(p0, p1, p2, p3, u, alpha = 0.5) {
    const step = (ti, a, b) => ti + Math.max(1e-5, Math.hypot(b.x - a.x, b.y - a.y) ** alpha);
    const t0 = 0;
    const t1 = step(t0, p0, p1);
    const t2 = step(t1, p1, p2);
    const t3 = step(t2, p2, p3);
    const tt = lerp(t1, t2, clamp(u));
    const mix = (a, b, ta, tb) => {
      const w = (tt - ta) / Math.max(1e-6, tb - ta);
      return { x: a.x + (b.x - a.x) * w, y: a.y + (b.y - a.y) * w };
    };
    const a1 = mix(p0, p1, t0, t1);
    const a2 = mix(p1, p2, t1, t2);
    const a3 = mix(p2, p3, t2, t3);
    const b1 = mix(a1, a2, t0, t2);
    const b2 = mix(a2, a3, t1, t3);
    return mix(b1, b2, t1, t2);
  }

  atDistance(s) {
    if (s <= 0) return { x: this.table[0].x, y: this.table[0].y };
    if (s >= this.totalLength) {
      const end = this.table[this.table.length - 1];
      return { x: end.x, y: end.y };
    }
    let lo = 0;
    let hi = this.table.length - 1;
    while (lo + 1 < hi) {
      const mid = (lo + hi) >> 1;
      if (this.table[mid].s <= s) lo = mid;
      else hi = mid;
    }
    const a = this.table[lo];
    const b = this.table[hi];
    const f = (s - a.s) / Math.max(1e-6, b.s - a.s);
    return { x: lerp(a.x, b.x, f), y: lerp(a.y, b.y, f) };
  }

  atProgress(t) {
    return this.atDistance(clamp(t) * this.totalLength);
  }
}

/**
 * Multi-link articulated spine solver (ribbons, banners, cables, swimmers, tails).
 * Records head history by arc distance and pulls trailing joints smoothly behind it
 * with optional velocity-coupled lateral undulation.
 */
export class KinematicChain {
  constructor(jointCount, spacing, waveAmp = 0, waveFreq = 5.4) {
    this.jointCount = jointCount;
    this.spacing = spacing;
    this.waveAmp = waveAmp;
    this.waveFreq = waveFreq;
    this.history = [];
    this.maxDist = jointCount * spacing * 2.2;
  }

  pushHead(x, y) {
    const prev = this.history[this.history.length - 1];
    if (prev && Math.hypot(x - prev.x, y - prev.y) < 0.25) return;
    const s = prev ? prev.s + Math.hypot(x - prev.x, y - prev.y) : 0;
    this.history.push({ x, y, s });
    const cutoff = s - this.maxDist;
    while (this.history.length > 2 && this.history[1].s < cutoff) {
      this.history.shift();
    }
  }

  solveJoints(phase = 0, effort = 1) {
    if (!this.history.length) return [];
    const head = this.history[this.history.length - 1];
    const joints = [];
    for (let i = 0; i < this.jointCount; i++) {
      const dist = i * this.spacing;
      const p = this._lookup(head.s - dist);
      const ahead = this._lookup(head.s - Math.max(0, dist - 2));
      const tx = ahead.x - p.x;
      const ty = ahead.y - p.y;
      const tLen = Math.hypot(tx, ty) || 1;
      const nx = -ty / tLen;
      const ny = tx / tLen;
      const ratio = i / Math.max(1, this.jointCount - 1);
      const sway = this.waveAmp * effort * (ratio * ratio) * Math.sin(phase - this.waveFreq * ratio);
      joints.push({
        x: p.x + nx * sway,
        y: p.y + ny * sway,
        angle: Math.atan2(ty, tx),
        ratio,
      });
    }
    return joints;
  }

  _lookup(targetS) {
    for (let i = this.history.length - 1; i > 0; i--) {
      const a = this.history[i - 1];
      const b = this.history[i];
      if (a.s <= targetS) {
        const f = (targetS - a.s) / Math.max(1e-6, b.s - a.s);
        return { x: lerp(a.x, b.x, f), y: lerp(a.y, b.y, f) };
      }
    }
    return this.history[0];
  }
}

/** Smooth damped camera rig supporting motivated push-in, drift, and parallax projection. */
export class CameraRig {
  constructor(width, height) {
    this.width = width;
    this.height = height;
    this.x = width * 0.5;
    this.y = height * 0.5;
    this.zoom = 1.0;
  }

  update(dt, targetX, targetY, targetZoom = 1.0, lagSeconds = 0.45) {
    const k = 1 - Math.exp(-Math.max(0, dt) / Math.max(0.05, lagSeconds));
    this.x += (targetX - this.x) * k;
    this.y += (targetY - this.y) * k;
    this.zoom += (targetZoom - this.zoom) * k;
  }

  project(worldX, worldY, depth = 1.0) {
    const z = 1 + (this.zoom - 1) * depth;
    const cx = this.width * 0.5 + (this.x - this.width * 0.5) * depth;
    const cy = this.height * 0.5 + (this.y - this.height * 0.5) * depth;
    return {
      x: (worldX - cx) * z + this.width * 0.5,
      y: (worldY - cy) * z + this.height * 0.5,
      scale: z,
    };
  }
}

/** Convert a key-light angle (degrees, 0 = right, 90 = bottom, 135 = bottom-right) to shadow offsets. */
export function shadowVector(lightAngleDeg, objectSize, elevation = 0.08) {
  const rad = ((lightAngleDeg + 180) * Math.PI) / 180;
  const dist = objectSize * elevation;
  return {
    dx: Math.cos(rad) * dist,
    dy: Math.sin(rad) * dist,
    contactBlur: Math.max(2, dist * 0.65),
    castBlur: Math.max(6, dist * 2.2),
  };
}

/** Minimal zero-asset Web Audio cue helpers (whoosh, soft UI tick, low impact thud). */
export function createAudioDeck() {
  const Ctx = globalThis.AudioContext || globalThis.webkitAudioContext;
  if (!Ctx) return null;
  const ac = new Ctx();

  return {
    ctx: ac,
    tick(at = ac.currentTime, freq = 920, gain = 0.11) {
      const osc = ac.createOscillator();
      const g = ac.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(freq, at);
      osc.frequency.exponentialRampToValueAtTime(freq * 0.48, at + 0.045);
      g.gain.setValueAtTime(0.0001, at);
      g.gain.linearRampToValueAtTime(gain, at + 0.004);
      g.gain.exponentialRampToValueAtTime(0.0001, at + 0.06);
      osc.connect(g).connect(ac.destination);
      osc.start(at);
      osc.stop(at + 0.065);
    },
    subThud(at = ac.currentTime, dur = 0.42, gain = 0.24) {
      const osc = ac.createOscillator();
      const g = ac.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(118, at);
      osc.frequency.exponentialRampToValueAtTime(41, at + dur);
      g.gain.setValueAtTime(0.0001, at);
      g.gain.linearRampToValueAtTime(gain, at + 0.014);
      g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      osc.connect(g).connect(ac.destination);
      osc.start(at);
      osc.stop(at + dur + 0.02);
    },
    airSweep(at = ac.currentTime, dur = 0.36, gain = 0.18) {
      const len = Math.floor(ac.sampleRate * dur);
      const buf = ac.createBuffer(1, len, ac.sampleRate);
      const data = buf.getChannelData(0);
      for (let i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
      const src = ac.createBufferSource();
      src.buffer = buf;
      const filt = ac.createBiquadFilter();
      filt.type = "bandpass";
      filt.Q.value = 1.1;
      filt.frequency.setValueAtTime(260, at);
      filt.frequency.exponentialRampToValueAtTime(2400, at + dur * 0.72);
      const g = ac.createGain();
      g.gain.setValueAtTime(0.0001, at);
      g.gain.linearRampToValueAtTime(gain, at + dur * 0.32);
      g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      src.connect(filt).connect(g).connect(ac.destination);
      src.start(at);
      src.stop(at + dur + 0.02);
    },
  };
}

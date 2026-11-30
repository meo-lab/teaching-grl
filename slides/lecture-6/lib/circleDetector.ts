// Hand-crafted "circle detector" CNN for the circle-detector game slide (CircleCnnDemo.vue):
// 4 oriented 3x3 line kernels (+ bias) → global max pooling → linear layer (+ sigmoid).
// No ReLU: with global max pooling it would be redundant, since max(ReLU(x)) = ReLU(max(x)); without it a
// kernel that finds nothing simply reports a negative pooled value.
// A circle contains strokes of all four orientations; a straight line only one.

export const N = 9 // smallest practical grid: a radius-3 circle (7 x 7) plus a 1-pixel margin

export const KERNELS = [
  { name: 'vertical', color: '#00457c', w: [-1, 2, -1, -1, 2, -1, -1, 2, -1] },
  { name: 'horizontal', color: '#ff7900', w: [-1, -1, -1, 2, 2, 2, -1, -1, -1] },
  { name: 'diagonal ↘', color: '#2ca02c', w: [2, -1, -1, -1, 2, -1, -1, -1, 2] },
  { name: 'diagonal ↗', color: '#9467bd', w: [-1, -1, 2, -1, 2, -1, 2, -1, -1] },
]
export const MAX_RESPONSE = 6 // a perfect 3-pixel stroke: 3 · 2
export const CONV_BIAS = -3 // weak / partial matches (≤ 3) end up ≤ 0
const FULL = MAX_RESPONSE + CONV_BIAS // 3: response of a perfect stroke after bias

// linear layer on the 4 pooled values (each 0..1)
export const LIN_W = [6, 6, 6, 6]
export const LIN_B = -18 // threshold at Σ f = 3: needs (almost) all four orientations

export interface DetectorOut {
  maps: (Float32Array | null)[] // conv + bias feature maps (can be negative), N x N each (zero padding); null for an empty slot
  pooled: number[] // global max / FULL (≤ 1, negative if nothing matches), per slot (0 for an empty slot)
  argmax: number[] // pixel index of the max per slot (-1 if none)
  z: number // linear score
  p: number // sigmoid(z)
}

export function detect(img: ArrayLike<number>, kernels: (number[] | null)[] = KERNELS.map(k => k.w)): DetectorOut {
  const maps: (Float32Array | null)[] = []
  const pooled: number[] = []
  const argmax: number[] = []
  for (const w of kernels) {
    if (!w) { maps.push(null); pooled.push(0); argmax.push(-1); continue }
    const m = new Float32Array(N * N)
    let best = -Infinity
    let bi = -1
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        let s = CONV_BIAS
        for (let j = 0; j < 9; j++) {
          const rr = r + Math.floor(j / 3) - 1
          const cc = c + (j % 3) - 1
          if (rr >= 0 && rr < N && cc >= 0 && cc < N) s += w[j] * img[rr * N + cc]
        }
        const v = s // no ReLU needed: global max pooling follows
        m[r * N + c] = v
        if (v > best) { best = v; bi = r * N + c }
      }
    }
    maps.push(m)
    pooled.push(Math.min(1, best / FULL))
    argmax.push(bi)
  }
  const z = pooled.reduce((a, f, i) => a + LIN_W[i] * f, LIN_B)
  return { maps, pooled, argmax, z, p: 1 / (1 + Math.exp(-z)) }
}

// ---- kernel bank for the game: the four line detectors + four distractors, shuffled, labelled A–H ----
export const BANK = [
  { id: 'A', name: 'sum (all ones)', w: [1, 1, 1, 1, 1, 1, 1, 1, 1], correct: false },
  { id: 'B', name: 'vertical line', w: KERNELS[0].w, correct: true },
  { id: 'C', name: 'Sobel Y (edge)', w: [-1, -2, -1, 0, 0, 0, 1, 2, 1], correct: false },
  { id: 'D', name: 'diagonal line ↗', w: KERNELS[3].w, correct: true },
  { id: 'E', name: 'identity', w: [0, 0, 0, 0, 1, 0, 0, 0, 0], correct: false },
  { id: 'F', name: 'Sobel X (edge)', w: [-1, 0, 1, -2, 0, 2, -1, 0, 1], correct: false },
  { id: 'G', name: 'horizontal line', w: KERNELS[1].w, correct: true },
  { id: 'H', name: 'diagonal line ↘', w: KERNELS[2].w, correct: true },
]

// ---- preset shapes (thin, 8-connected strokes) ----
function blank() { return new Uint8Array(N * N) }
function set(a: Uint8Array, r: number, c: number) { if (r >= 0 && r < N && c >= 0 && c < N) a[r * N + c] = 1 }
export function line(a: Uint8Array, r0: number, c0: number, r1: number, c1: number) {
  // Bresenham
  let dr = Math.abs(r1 - r0); let dc = Math.abs(c1 - c0)
  const sr = r0 < r1 ? 1 : -1; const sc = c0 < c1 ? 1 : -1
  let err = dc - dr
  for (;;) {
    set(a, r0, c0)
    if (r0 === r1 && c0 === c1) break
    const e2 = 2 * err
    if (e2 > -dr) { err -= dr; c0 += sc }
    if (e2 < dc) { err += dc; r0 += sr }
  }
}
export const SHAPES: { name: string, make: () => Uint8Array }[] = [
  { name: 'circle', make: () => {
    // midpoint circle algorithm: thin, 8-connected, clean diagonal steps at 45°
    const a = blank()
    const cy = 4; const cx = 4; const R = 3
    let x = R; let y = 0; let d = 1 - R
    while (x >= y) {
      for (const [dy, dx] of [[y, x], [x, y], [-y, x], [-x, y], [y, -x], [x, -y], [-y, -x], [-x, -y]]) set(a, cy + dy, cx + dx)
      y++
      if (d < 0) d += 2 * y + 1
      else { x--; d += 2 * (y - x) + 1 }
    }
    return a
  } },
  { name: 'line', make: () => { const a = blank(); line(a, 1, 4, 7, 4); return a } },
  { name: 'diagonal line', make: () => { const a = blank(); line(a, 7, 1, 1, 7); return a } },
  { name: 'diamond', make: () => {
    const a = blank()
    line(a, 1, 4, 4, 7); line(a, 4, 7, 7, 4); line(a, 7, 4, 4, 1); line(a, 4, 1, 1, 4)
    return a
  } },
  { name: 'square', make: () => {
    const a = blank()
    line(a, 1, 1, 1, 7); line(a, 1, 7, 7, 7); line(a, 7, 7, 7, 1); line(a, 7, 1, 1, 1)
    return a
  } },
]

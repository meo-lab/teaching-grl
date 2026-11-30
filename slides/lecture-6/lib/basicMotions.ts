// BasicMotions test recordings + forward passes of the tiny 1D CNN and RNN (BasicMotions*.vue).
// Data and weights: basicMotionsData.ts (scripts/train-basicmotions.py).
import * as D from './basicMotionsData'
import * as S from './basicMotionsSteps'

export const CLASSES = D.CLASSES // Badminton, Running, Standing, Walking
export const LABELS = D.LABELS
export const CH = 6
export const T = 100
export const CHANNELS = ['acc x', 'acc y', 'acc z', 'gyro x', 'gyro y', 'gyro z']

function bytes(s: string) {
  const bin = atob(s)
  const u = new Uint8Array(bin.length)
  for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i)
  return u
}
const f32 = (s: string) => new Float32Array(bytes(s).buffer)

const raw = new Int16Array(bytes(D.X).buffer)
/** recording i (0..39) as [6][100] standardised values */
export function recording(i: number): Float32Array {
  const out = new Float32Array(CH * T)
  for (let k = 0; k < CH * T; k++) out[k] = raw[i * CH * T + k] / 1000
  return out
}
export const N_REC = LABELS.length

/** shift a recording in time by d steps (zero = channel mean after standardisation) */
export function shiftTime(x: Float32Array, d: number): Float32Array {
  const out = new Float32Array(CH * T)
  for (let c = 0; c < CH; c++) {
    for (let t = 0; t < T; t++) {
      const s = t - d
      out[c * T + t] = s >= 0 && s < T ? x[c * T + s] : 0
    }
  }
  return out
}

function softmax(z: ArrayLike<number>) {
  const m = Math.max(...Array.from(z))
  const e = Array.from(z, v => Math.exp(v - m))
  const s = e.reduce((a, b) => a + b, 0)
  return e.map(v => v / s)
}

// ---- 1D CNN: conv1d (6 -> 3, k = 5, padding 2) + ReLU -> global max pool -> linear 3 -> 4 ----
export const K = 5
export const NK = 3
export const cnnW = f32(D.cnnW) // [3][6][5]
export const cnnB = f32(D.cnnB)
export const cnnFcW = f32(D.cnnFcW) // [4][3]
export const cnnFcB = f32(D.cnnFcB)

export interface Cnn1dOut { act: Float32Array, pooled: number[], argmax: number[], logits: number[], p: number[] }
export function cnn1d(x: Float32Array): Cnn1dOut {
  const act = new Float32Array(NK * T)
  const pooled: number[] = []
  const argmax: number[] = []
  for (let o = 0; o < NK; o++) {
    let best = -Infinity
    let bi = 0
    for (let t = 0; t < T; t++) {
      let s = cnnB[o]
      for (let c = 0; c < CH; c++) {
        for (let k = 0; k < K; k++) {
          const tt = t + k - 2
          if (tt >= 0 && tt < T) s += cnnW[(o * CH + c) * K + k] * x[c * T + tt]
        }
      }
      const v = Math.max(0, s)
      act[o * T + t] = v
      if (v > best) { best = v; bi = t }
    }
    pooled.push(best)
    argmax.push(bi)
  }
  const logits = Array.from({ length: 4 }, (_, k) => pooled.reduce((a, f, o) => a + cnnFcW[k * NK + o] * f, cnnFcB[k]))
  return { act, pooled, argmax, logits, p: softmax(logits) }
}

// ---- RNN: h_t = tanh(W x_t + U h_{t-1} + b), 4 hidden -> mean over time -> linear 4 -> 4 ----
export const H = 4
export const rnnW = f32(D.rnnW) // [4][6]
export const rnnU = f32(D.rnnU) // [4][4]
export const rnnB = f32(D.rnnB)
export const rnnFcW = f32(D.rnnFcW) // [4][4]
export const rnnFcB = f32(D.rnnFcB)

export interface RnnOut { h: Float32Array, pSoFar: number[][], logits: number[], p: number[] }
/** hidden states [4][100] and, for every t, the class probabilities from the mean of h_1..h_t */
export function rnn(x: Float32Array): RnnOut {
  const h = new Float32Array(H * T)
  const prev = new Float32Array(H)
  const sum = new Float32Array(H)
  const pSoFar: number[][] = []
  let logits: number[] = []
  for (let t = 0; t < T; t++) {
    const cur = new Float32Array(H)
    for (let j = 0; j < H; j++) {
      let s = rnnB[j]
      for (let c = 0; c < CH; c++) s += rnnW[j * CH + c] * x[c * T + t]
      for (let i = 0; i < H; i++) s += rnnU[j * H + i] * prev[i]
      cur[j] = Math.tanh(s)
    }
    for (let j = 0; j < H; j++) { prev[j] = cur[j]; h[j * T + t] = cur[j]; sum[j] += cur[j] }
    logits = Array.from({ length: 4 }, (_, k) => {
      let s = rnnFcB[k]
      for (let j = 0; j < H; j++) s += rnnFcW[k * H + j] * sum[j] / (t + 1)
      return s
    })
    pSoFar.push(softmax(logits))
  }
  return { h, pSoFar, logits, p: pSoFar[T - 1] }
}

// ---- picking a test recording: activity + number within that activity ----
export const BY_CLASS = CLASSES.map((_, c) => LABELS.map((l, i) => (l === c ? i : -1)).filter(i => i >= 0))

// ---- per-time-step models (RnnIntro.vue), weights from basicMotionsSteps.ts ----
// linear: y_t = softmax(W x_t + b)  |  RNN: h_t = tanh(W x_t + U h_{t-1} + b), y_t = softmax(V h_t + c)

export const stepLinW = f32(S.linW) // [4][6]
export const stepLinB = f32(S.linB)
export const stepRnnW = f32(S.rW) // [4][6]
export const stepRnnU = f32(S.rU) // [4][4]
export const stepRnnB = f32(S.rB)
export const stepRnnV = f32(S.rV) // [4][4]
export const stepRnnC = f32(S.rC)
export const ACC_LINEAR = S.ACC_LINEAR
export const ACC_RNN = S.ACC_RNN

/** class probabilities at every time step from x_t alone: p[t][4] */
export function linearSteps(x: Float32Array): number[][] {
  return Array.from({ length: T }, (_, t) => softmax(Array.from({ length: 4 }, (_, k) => {
    let s = stepLinB[k]
    for (let c = 0; c < CH; c++) s += stepLinW[k * CH + c] * x[c * T + t]
    return s
  })))
}

/** hidden states h[t][4] and class probabilities p[t][4] of the per-step RNN */
export function rnnSteps(x: Float32Array): { h: number[][], p: number[][] } {
  const h: number[][] = []
  const p: number[][] = []
  let prev = [0, 0, 0, 0]
  for (let t = 0; t < T; t++) {
    const cur = Array.from({ length: 4 }, (_, j) => {
      let s = stepRnnB[j]
      for (let c = 0; c < CH; c++) s += stepRnnW[j * CH + c] * x[c * T + t]
      for (let i = 0; i < 4; i++) s += stepRnnU[j * 4 + i] * prev[i]
      return Math.tanh(s)
    })
    h.push(cur)
    p.push(softmax(Array.from({ length: 4 }, (_, k) => cur.reduce((a, v, j) => a + stepRnnV[k * 4 + j] * v, stepRnnC[k]))))
    prev = cur
  }
  return { h, p }
}

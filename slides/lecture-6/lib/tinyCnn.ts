// Forward pass of the tiny MNIST CNN (MnistTinyCnnDemo.vue), weights from mnistTinyCnn.ts:
// conv 3x3 (1->6) ReLU -> max pool 2 -> conv 3x3 (6->8) ReLU -> max pool 2 -> conv 3x3 (8->10) ReLU
// -> global average pooling -> linear (10->10)
import * as Wt from './mnistTinyCnn'

export const C1 = 6
export const C2 = 8
export const C3 = 10
export const N = 28 // conv-1 maps
export const M = 14 // conv-2 maps
export const Q = 7 // conv-3 maps

const f32 = (s: string) => {
  const bin = atob(s)
  const u = new Uint8Array(bin.length)
  for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i)
  return new Float32Array(u.buffer)
}
export const c1W = f32(Wt.c1W) // [6][1][3][3]
export const c1B = f32(Wt.c1B)
export const c2W = f32(Wt.c2W) // [8][6][3][3]
export const c2B = f32(Wt.c2B)
export const c3W = f32(Wt.c3W) // [10][8][3][3]
export const c3B = f32(Wt.c3B)
export const fcW = f32(Wt.fcW) // [10][10]
export const fcB = f32(Wt.fcB)
export const SAMPLES = Wt.SAMPLES
export const SHIFT_CURVE = Wt.SHIFT_CURVE

function conv3relu(x: Float32Array, cin: number, cout: number, H: number, W: Float32Array, B: Float32Array) {
  const y = new Float32Array(cout * H * H)
  for (let o = 0; o < cout; o++) {
    for (let r = 0; r < H; r++) {
      for (let c = 0; c < H; c++) {
        let s = B[o]
        for (let i = 0; i < cin; i++) {
          for (let kr = 0; kr < 3; kr++) {
            const rr = r + kr - 1
            if (rr < 0 || rr >= H) continue
            for (let kc = 0; kc < 3; kc++) {
              const cc = c + kc - 1
              if (cc < 0 || cc >= H) continue
              s += W[((o * cin + i) * 3 + kr) * 3 + kc] * x[(i * H + rr) * H + cc]
            }
          }
        }
        y[(o * H + r) * H + c] = s > 0 ? s : 0
      }
    }
  }
  return y
}
function maxpool2(x: Float32Array, ch: number, H: number) {
  const h = H >> 1
  const y = new Float32Array(ch * h * h)
  for (let o = 0; o < ch; o++) {
    for (let r = 0; r < h; r++) {
      for (let c = 0; c < h; c++) {
        const b = (o * H + 2 * r) * H + 2 * c
        y[(o * h + r) * h + c] = Math.max(x[b], x[b + 1], x[b + H], x[b + H + 1])
      }
    }
  }
  return y
}

export interface TinyOut { a1: Float32Array, a2: Float32Array, a3: Float32Array, gap: Float32Array, logits: Float32Array, p: number[] }

export function tinyForward(img: ArrayLike<number>): TinyOut {
  const x = Float32Array.from(img)
  const a1 = conv3relu(x, 1, C1, N, c1W, c1B) // 6 x 28 x 28
  const a2 = conv3relu(maxpool2(a1, C1, N), C1, C2, M, c2W, c2B) // 8 x 14 x 14
  const a3 = conv3relu(maxpool2(a2, C2, M), C2, C3, Q, c3W, c3B) // 10 x 7 x 7
  const gap = new Float32Array(C3)
  for (let o = 0; o < C3; o++) {
    let s = 0
    for (let i = 0; i < Q * Q; i++) s += a3[o * Q * Q + i]
    gap[o] = s / (Q * Q)
  }
  const logits = new Float32Array(10)
  for (let k = 0; k < 10; k++) {
    let s = fcB[k]
    for (let o = 0; o < C3; o++) s += fcW[k * C3 + o] * gap[o]
    logits[k] = s
  }
  const m = Math.max(...logits)
  const e = Array.from(logits, v => Math.exp(v - m))
  const z = e.reduce((a, b) => a + b, 0)
  return { a1, a2, a3, gap, logits, p: e.map(v => v / z) }
}

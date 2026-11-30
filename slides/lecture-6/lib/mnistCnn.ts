// Forward passes for the MNIST MLP demo in lecture 6 (MnistMlpDemo.vue); the CNN part is the comparison model
// from scripts/train-mnist-cnn.py (no longer shown on a slide; the CNN demo uses tinyCnn.ts).
// Weights from mnistCnnWeights.ts (scripts/train-mnist-cnn.py). Both models trained without shift augmentation.
import * as Wt from './mnistCnnWeights'

const N = 28

function b64bytes(s: string): Uint8Array {
  const bin = atob(s)
  const out = new Uint8Array(bin.length)
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i)
  return out
}
const f32 = (s: string) => new Float32Array(b64bytes(s).buffer)

// ---- MLP: 784 -> 128 ReLU -> 10 ----------------------------------------
const mW1 = (() => {
  const q = new Int8Array(b64bytes(Wt.mlpW1q).buffer)
  const s = f32(Wt.mlpW1s)
  const out = new Float32Array(q.length)
  for (let r = 0; r < 128; r++) for (let c = 0; c < 784; c++) out[r * 784 + c] = q[r * 784 + c] * s[r]
  return out
})()
const mB1 = f32(Wt.mlpB1)
const mW2 = f32(Wt.mlpW2)
const mB2 = f32(Wt.mlpB2)

export function mlpLogits(x: ArrayLike<number>): Float32Array {
  return mlpForward(x).logits
}

export function mlpForward(x: ArrayLike<number>): { h: Float32Array, logits: Float32Array } {
  const on: number[] = []
  for (let i = 0; i < 784; i++) if (x[i]) on.push(i)
  const h = new Float32Array(128)
  for (let j = 0; j < 128; j++) {
    let s = mB1[j]
    for (const i of on) s += mW1[j * 784 + i]
    h[j] = s > 0 ? s : 0
  }
  const z = new Float32Array(10)
  for (let k = 0; k < 10; k++) {
    let s = mB2[k]
    for (let j = 0; j < 128; j++) s += mW2[k * 128 + j] * h[j]
    z[k] = s
  }
  return { h, logits: z }
}

// ---- CNN: conv(1->8) pool conv(8->16) pool conv(16->32) GAP fc(32->10) ----
const c1W = f32(Wt.c1W); const c1B = f32(Wt.c1B)
const c2W = f32(Wt.c2W); const c2B = f32(Wt.c2B)
const c3W = f32(Wt.c3W); const c3B = f32(Wt.c3B)
const fcW = f32(Wt.fcW); const fcB = f32(Wt.fcB)

// 3x3 convolution, padding 1, then ReLU. x: [cin][H][H] -> [cout][H][H]
function conv3relu(x: Float32Array, cin: number, cout: number, H: number, W: Float32Array, B: Float32Array) {
  const y = new Float32Array(cout * H * H)
  for (let o = 0; o < cout; o++) {
    for (let r = 0; r < H; r++) {
      for (let c = 0; c < H; c++) {
        let s = B[o]
        for (let i = 0; i < cin; i++) {
          const wb = ((o * cin + i) * 3) * 3
          const xb = i * H * H
          for (let kr = 0; kr < 3; kr++) {
            const rr = r + kr - 1
            if (rr < 0 || rr >= H) continue
            for (let kc = 0; kc < 3; kc++) {
              const cc = c + kc - 1
              if (cc < 0 || cc >= H) continue
              s += W[wb + kr * 3 + kc] * x[xb + rr * H + cc]
            }
          }
        }
        y[o * H * H + r * H + c] = s > 0 ? s : 0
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
        const b = o * H * H + 2 * r * H + 2 * c
        y[o * h * h + r * h + c] = Math.max(x[b], x[b + 1], x[b + H], x[b + H + 1])
      }
    }
  }
  return y
}

export interface CnnOut { logits: Float32Array, fmap1: Float32Array, fmap3: Float32Array, gap: Float32Array }

export function cnnForward(x: ArrayLike<number>): CnnOut {
  const x0 = Float32Array.from(x)
  const a1 = conv3relu(x0, 1, 8, 28, c1W, c1B) // 8 x 28 x 28
  const a2 = conv3relu(maxpool2(a1, 8, 28), 8, 16, 14, c2W, c2B) // 16 x 14 x 14
  const a3 = conv3relu(maxpool2(a2, 16, 14), 16, 32, 7, c3W, c3B) // 32 x 7 x 7
  const gap = new Float32Array(32)
  for (let o = 0; o < 32; o++) {
    let s = 0
    for (let i = 0; i < 49; i++) s += a3[o * 49 + i]
    gap[o] = s / 49
  }
  const logits = new Float32Array(10)
  for (let k = 0; k < 10; k++) {
    let s = fcB[k]
    for (let o = 0; o < 32; o++) s += fcW[k * 32 + o] * gap[o]
    logits[k] = s
  }
  return { logits, fmap1: a1, fmap3: a3, gap }
}

export function softmax(z: ArrayLike<number>): number[] {
  const m = Math.max(...Array.from(z))
  const e = Array.from(z, v => Math.exp(v - m))
  const s = e.reduce((a, b) => a + b, 0)
  return e.map(v => v / s)
}

/** conv-1 kernels, [8][1][3][3] flattened: kernel k is conv1Kernels.subarray(9k, 9k + 9) (row-major 3x3) */
export const conv1Kernels = c1W
export const conv1Bias = c1B
export const SHIFT_CURVE = Wt.SHIFT_CURVE
export { N }

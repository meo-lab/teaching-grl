<!--
Live MNIST autoencoder (TensorFlow.js, trained in the browser).
784 → 256 → 64 → z (3-D) → 64 → 256 → 784, ReLU, sigmoid output, binary cross-entropy, Adam.
3000 training digits (300 per class). The code z is 3-D and shown directly as a slowly
rotating point cloud (drag to rotate) – no t-SNE/PCA in between. A 3-D code separates the
digits clearly better than 2-D (5-NN label agreement after 40 epochs: 82 % vs. 74 %). Labels are only used to colour the points.
Weights start from a fixed random initialisation (Reset always gives the same start).
Left: one MNIST digit at a time ("next digit") or a drawing ("draw", or just draw on the digit).
Right: its reconstruction. A drawn digit is preprocessed like MNIST (fit into 20×20, centre of mass at
the centre of 28×28), encoded (star in the scatter) and reconstructed.
-->
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useIsSlideActive } from '@slidev/client'
import * as tf from '@tensorflow/tfjs'
import sprite from '../../assets/ssl/mnist/mnist-subset.png'
import { MNIST_COLS, MNIST_LABELS, MNIST_N } from '../../assets/ssl/mnist/mnist-subset'
// weights trained offline (scripts/mnist-subset/train.cjs), float16 – fallback for slow machines
import weightsUrl from '../../assets/ssl/mnist/mnist-ae-weights.bin?url'
import weightsMeta from '../../assets/ssl/mnist/mnist-ae-weights.json'

const active = useIsSlideActive()
const MAX_EPOCHS = 40
const BATCH = 64
const COLORS = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
const labels = Array.from(MNIST_LABELS, Number)
// one example per class for the reconstruction panel
// digits to cycle through on the left: 0, 1, …, 9, then the next example of each class, …
const CYCLE = Array.from({ length: 30 }, (_, n) => labels.reduce<number[]>((acc, l, i) => (l === n % 10 ? [...acc, i] : acc), [])[Math.floor(n / 10)])

const status = ref<'loading' | 'ready' | 'training' | 'paused' | 'done'>('loading')
const epoch = ref(0)
const losses = ref<number[]>([])
const source = ref<'data' | 'draw'>('data')
const cycleIdx = ref(0)

let xs: tf.Tensor2D | null = null
let Xdata: Float32Array | null = null
let enc: tf.Sequential | null = null
let dec: tf.Sequential | null = null
let ae: tf.Sequential | null = null
let inputX: Float32Array | null = null // current input on the left (MNIST digit or drawing)
let loop: Promise<void> | null = null
let stopRequested = false

// latent positions (3-D): target (from the network) and displayed (smoothly interpolated)
const D = 3
let target = new Float32Array(MNIST_N * D)
let shown = new Float32Array(MNIST_N * D)
let star: number[] | null = null
let starShown: number[] | null = null
// normalisation: per-axis centre, one common scale (keeps the shape of the cloud)
let norm = { c: [0, 0, 0], s: 1 }
let normShown = { c: [0, 0, 0], s: 1 }
// view: slow auto-rotation around the vertical axis, drag to rotate
let yaw = 0.6
let pitch = 0.35
let dragging = false
let dragLast: [number, number] | null = null

const scatterEl = ref<HTMLCanvasElement>()
const padEl = ref<HTMLCanvasElement>()
const reconEl = ref<HTMLCanvasElement>()

// ---------------------------------------------------------------- model
function build() {
  let seed = 7
  const init = () => tf.initializers.glorotUniform({ seed: seed++ })
  const dense = (cfg: any) => tf.layers.dense({ kernelInitializer: init(), ...cfg })
  enc = tf.sequential({ layers: [
    dense({ inputShape: [784], units: 256, activation: 'relu' }),
    dense({ units: 64, activation: 'relu' }),
    dense({ units: D }),
  ] })
  dec = tf.sequential({ layers: [
    dense({ inputShape: [D], units: 64, activation: 'relu' }),
    dense({ units: 256, activation: 'relu' }),
    dense({ units: 784, activation: 'sigmoid' }),
  ] })
  ae = tf.sequential({ layers: [enc, dec] })
  ae.compile({ optimizer: tf.train.adam(0.002), loss: 'binaryCrossentropy' })
}

function disposeModel() {
  ae?.dispose()
  enc = dec = ae = null
}

async function loadData() {
  const img = new Image()
  img.src = sprite
  await img.decode()
  const c = document.createElement('canvas')
  c.width = img.width
  c.height = img.height
  const ctx = c.getContext('2d', { willReadFrequently: true })!
  ctx.drawImage(img, 0, 0)
  const px = ctx.getImageData(0, 0, img.width, img.height).data
  const X = new Float32Array(MNIST_N * 784)
  for (let n = 0; n < MNIST_N; n++) {
    const gx = (n % MNIST_COLS) * 28
    const gy = Math.floor(n / MNIST_COLS) * 28
    for (let y = 0; y < 28; y++) {
      for (let x = 0; x < 28; x++) X[n * 784 + y * 28 + x] = px[((gy + y) * img.width + gx + x) * 4] / 255
    }
  }
  xs = tf.tensor2d(X, [MNIST_N, 784])
  Xdata = X
}

// ---------------------------------------------------------------- views
// white ink on black, scaled to the canvas (same look as the drawing pad)
function paintBig(canvas: HTMLCanvasElement | undefined, v: ArrayLike<number>) {
  if (!canvas) return
  const tmp = document.createElement('canvas')
  tmp.width = tmp.height = 28
  const t = tmp.getContext('2d')!
  const im = t.createImageData(28, 28)
  for (let i = 0; i < 784; i++) {
    im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = Math.round(255 * v[i])
    im.data[i * 4 + 3] = 255
  }
  t.putImageData(im, 0, 0)
  const ctx = canvas.getContext('2d')!
  ctx.imageSmoothingEnabled = true
  ctx.drawImage(tmp, 0, 0, canvas.width, canvas.height)
}

function robustNorm(z: Float32Array) {
  const q = (arr: number[], p: number) => arr[Math.floor(p * (arr.length - 1))]
  const c: number[] = []
  let half = 1e-6
  for (let d = 0; d < D; d++) {
    const v: number[] = []
    for (let i = 0; i < MNIST_N; i++) v.push(z[D * i + d])
    v.sort((x, y) => x - y)
    const lo = q(v, 0.01), hi = q(v, 0.99)
    c.push((lo + hi) / 2)
    half = Math.max(half, (hi - lo) / 2)
  }
  return { c, s: half }
}

async function updateViews() {
  if (!enc || !ae || !xs) return
  const z = tf.tidy(() => enc!.predict(xs!) as tf.Tensor)
  target = (await z.data()) as Float32Array
  z.dispose()
  norm = robustNorm(target)
  await encodeInput()
}

async function encodeInput() {
  if (!inputX || !enc || !dec) { star = null; return }
  const zt = tf.tidy(() => enc!.predict(tf.tensor2d(inputX!, [1, 784])) as tf.Tensor)
  const zv = await zt.data()
  const rt = tf.tidy(() => dec!.predict(zt) as tf.Tensor)
  const rv = await rt.data()
  zt.dispose()
  rt.dispose()
  star = Array.from(zv.slice(0, D))
  if (!starShown) starShown = [...star]
  paintBig(reconEl.value, rv)
}

// ---------------------------------------------------------------- scatter rendering (3-D)
let raf = 0
let order = Array.from({ length: MNIST_N }, (_, i) => i)
const CUBE = [[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]]
const EDGES = [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]]
function frame() {
  raf = requestAnimationFrame(frame)
  const c = scatterEl.value
  if (!c) return
  const a = 0.18
  for (let i = 0; i < shown.length; i++) shown[i] += a * (target[i] - shown[i])
  for (let d = 0; d < D; d++) normShown.c[d] += a * (norm.c[d] - normShown.c[d])
  normShown.s += a * (norm.s - normShown.s)
  if (star && starShown) for (let d = 0; d < D; d++) starShown[d] += a * (star[d] - starShown[d])
  if (!dragging) yaw += 0.0035

  const dpr = window.devicePixelRatio || 1
  const W = c.clientWidth, H = c.clientHeight
  if (c.width !== Math.round(W * dpr) || c.height !== Math.round(H * dpr)) { c.width = Math.round(W * dpr); c.height = Math.round(H * dpr) }
  const ctx = c.getContext('2d')!
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, W, H)

  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch)
  const R = Math.min(W, H) * 0.36, CAM = 4
  // unit-cube coordinates -> screen x, y and depth (positive = towards the viewer)
  const proj = (x: number, y: number, z: number) => {
    const x1 = cy * x + sy * z, z1 = -sy * x + cy * z
    const y2 = cp * y - sp * z1, z2 = sp * y + cp * z1
    const f = CAM / (CAM - z2)
    return [W / 2 + x1 * R * f, H / 2 - y2 * R * f, z2, f]
  }
  const toUnit = (v: ArrayLike<number>, o: number) => [0, 1, 2].map(d => (v[o + d] - normShown.c[d]) / normShown.s)

  // bounding cube for depth cues
  const P = CUBE.map(([x, y, z]) => proj(x, y, z))
  ctx.strokeStyle = '#c4ccd4'
  ctx.lineWidth = 1
  for (const [i, j] of EDGES) {
    ctx.globalAlpha = 0.35 + 0.25 * ((P[i][2] + P[j][2]) / 2 + 1) / 2
    ctx.beginPath()
    ctx.moveTo(P[i][0], P[i][1])
    ctx.lineTo(P[j][0], P[j][1])
    ctx.stroke()
  }

  const sx = new Float32Array(MNIST_N), syy = new Float32Array(MNIST_N), dz = new Float32Array(MNIST_N), fz = new Float32Array(MNIST_N)
  for (let i = 0; i < MNIST_N; i++) {
    const [x, y, z] = toUnit(shown, D * i)
    const p = proj(x, y, z)
    sx[i] = p[0]; syy[i] = p[1]; dz[i] = p[2]; fz[i] = p[3]
  }
  order.sort((i, j) => dz[i] - dz[j]) // far to near
  for (const i of order) {
    const t = Math.max(0, Math.min(1, (dz[i] + 1.4) / 2.8))
    ctx.globalAlpha = 0.3 + 0.6 * t
    ctx.fillStyle = COLORS[labels[i]]
    ctx.beginPath()
    ctx.arc(sx[i], syy[i], 1.5 + 1.4 * t, 0, 2 * Math.PI)
    ctx.fill()
  }
  ctx.globalAlpha = 1
  if (star && starShown) {
    const [x, y, z] = toUnit(starShown, 0)
    const p = proj(x, y, z)
    const X = Math.min(W - 10, Math.max(10, p[0]))
    const Y = Math.min(H - 10, Math.max(10, p[1]))
    ctx.beginPath()
    for (let k = 0; k < 10; k++) {
      const r = (k % 2 ? 5 : 12) * p[3]
      const ang = -Math.PI / 2 + (k * Math.PI) / 5
      ctx.lineTo(X + r * Math.cos(ang), Y + r * Math.sin(ang))
    }
    ctx.closePath()
    ctx.fillStyle = '#ffd400'
    ctx.strokeStyle = '#1f2328'
    ctx.lineWidth = 1.6
    ctx.fill()
    ctx.stroke()
  }
}
function rotDown(e: PointerEvent) {
  dragging = true
  dragLast = [e.clientX, e.clientY]
  scatterEl.value!.setPointerCapture(e.pointerId)
}
function rotMove(e: PointerEvent) {
  if (!dragging || !dragLast) return
  yaw += (e.clientX - dragLast[0]) * 0.01
  pitch = Math.max(-1.4, Math.min(1.4, pitch + (e.clientY - dragLast[1]) * 0.01))
  dragLast = [e.clientX, e.clientY]
}
function rotUp() { dragging = false; dragLast = null }
function startRender() { if (!raf) raf = requestAnimationFrame(frame) }
function stopRender() { cancelAnimationFrame(raf); raf = 0 }
watch(active, v => (v ? startRender() : (stopRender(), pause())))

// ---------------------------------------------------------------- training
async function trainLoop() {
  status.value = 'training'
  while (!stopRequested && epoch.value < MAX_EPOCHS) {
    const h = await ae!.fit(xs!, xs!, {
      epochs: 1,
      batchSize: BATCH,
      shuffle: true,
      verbose: 0,
      callbacks: {
        onBatchEnd: async (b: number) => {
          if (b % 12 === 11) { await updateViews(); await tf.nextFrame() }
        },
      },
    })
    epoch.value++
    losses.value = [...losses.value, h.history.loss[0] as number]
    await updateViews()
    await tf.nextFrame()
  }
  status.value = epoch.value >= MAX_EPOCHS ? 'done' : 'paused'
}

function train() {
  if (status.value === 'training' || status.value === 'loading' || status.value === 'done') return
  stopRequested = false
  loop = trainLoop().finally(() => { loop = null })
}
function pause() { stopRequested = true }

async function initialLoss() {
  const l = tf.tidy(() => ae!.evaluate(xs!, xs!, { batchSize: 500 }) as tf.Scalar)
  losses.value = [(await l.data())[0]]
  l.dispose()
}

function fromHalf(h: number) {
  const s = h & 0x8000 ? -1 : 1, e = (h >> 10) & 0x1f, m = h & 0x3ff
  if (e === 0) return s * 2 ** -14 * (m / 1024)
  if (e === 31) return m ? Number.NaN : s * Number.POSITIVE_INFINITY
  return s * 2 ** (e - 15) * (1 + m / 1024)
}

async function loadTrained() {
  stopRequested = true
  if (loop) await loop
  status.value = 'loading'
  const half = new Uint16Array(await (await fetch(weightsUrl)).arrayBuffer())
  let o = 0
  const ws = weightsMeta.shapes.map((shape: number[]) => {
    const n = shape.reduce((a, b) => a * b, 1)
    const v = new Float32Array(n)
    for (let i = 0; i < n; i++) v[i] = fromHalf(half[o + i])
    o += n
    return tf.tensor(v, shape)
  })
  ae!.setWeights(ws)
  ws.forEach(w => w.dispose())
  epoch.value = weightsMeta.epochs
  losses.value = weightsMeta.losses
  await updateViews()
  status.value = 'done'
}

async function reset() {
  stopRequested = true
  if (loop) await loop
  disposeModel()
  build()
  epoch.value = 0
  await initialLoss()
  await updateViews()
  status.value = 'ready'
}

// ---------------------------------------------------------------- drawing pad
let drawing = false
let last: [number, number] | null = null
function padPos(e: PointerEvent): [number, number] {
  const c = padEl.value!
  const r = c.getBoundingClientRect()
  return [((e.clientX - r.left) / r.width) * c.width, ((e.clientY - r.top) / r.height) * c.height]
}
function padDown(e: PointerEvent) {
  if (source.value === 'data') clearPad()
  drawing = true
  last = padPos(e)
  padEl.value!.setPointerCapture(e.pointerId)
  padMove(e)
}
function padMove(e: PointerEvent) {
  if (!drawing) return
  const p = padPos(e)
  const ctx = padEl.value!.getContext('2d')!
  ctx.strokeStyle = '#fff'
  ctx.lineWidth = 13
  ctx.lineCap = ctx.lineJoin = 'round'
  ctx.beginPath()
  ctx.moveTo(last![0], last![1])
  ctx.lineTo(p[0], p[1])
  ctx.stroke()
  last = p
}
async function padUp() {
  if (!drawing) return
  drawing = false
  inputX = preprocess()
  await encodeInput()
}
function clearPad() {
  const c = padEl.value!
  const ctx = c.getContext('2d')!
  ctx.fillStyle = '#000'
  ctx.fillRect(0, 0, c.width, c.height)
  inputX = null
  star = starShown = null
  source.value = 'draw'
  const r = reconEl.value
  if (r) { const rc = r.getContext('2d')!; rc.fillStyle = '#000'; rc.fillRect(0, 0, r.width, r.height) }
}
async function showDigit(step = 0) {
  if (!Xdata) return
  cycleIdx.value = (cycleIdx.value + step + CYCLE.length) % CYCLE.length
  const n = CYCLE[cycleIdx.value]
  inputX = Xdata.slice(n * 784, (n + 1) * 784)
  source.value = 'data'
  paintBig(padEl.value, inputX)
  await encodeInput()
}

// MNIST-style preprocessing: crop to the bounding box, scale the longer side to 20 px,
// place in 28×28 and shift so that the centre of mass is at the centre.
function preprocess(): Float32Array | null {
  const c = padEl.value!
  const S = c.width
  const px = c.getContext('2d', { willReadFrequently: true })!.getImageData(0, 0, S, S).data
  let minX = S, minY = S, maxX = -1, maxY = -1
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      if (px[(y * S + x) * 4] > 40) { minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y) }
    }
  }
  if (maxX < 0) return null
  const w = maxX - minX + 1, h = maxY - minY + 1
  const s = 20 / Math.max(w, h)
  const tmp = document.createElement('canvas')
  tmp.width = tmp.height = 28
  const t = tmp.getContext('2d', { willReadFrequently: true })!
  t.fillStyle = '#000'
  t.fillRect(0, 0, 28, 28)
  t.imageSmoothingQuality = 'high'
  t.drawImage(c, minX, minY, w, h, (28 - w * s) / 2, (28 - h * s) / 2, w * s, h * s)
  const d = t.getImageData(0, 0, 28, 28).data
  const v = new Float32Array(784)
  let m = 0, cx = 0, cy = 0
  for (let i = 0; i < 784; i++) { v[i] = d[i * 4] / 255; m += v[i]; cx += v[i] * (i % 28); cy += v[i] * Math.floor(i / 28) }
  const dx = Math.round(13.5 - cx / m), dy = Math.round(13.5 - cy / m)
  const out = new Float32Array(784)
  for (let y = 0; y < 28; y++) {
    for (let x = 0; x < 28; x++) {
      const X = x - dx, Y = y - dy
      if (X >= 0 && X < 28 && Y >= 0 && Y < 28) out[y * 28 + x] = v[Y * 28 + X]
    }
  }
  return out
}

// ---------------------------------------------------------------- loss curve
const LW = 160, LH = 34
const lossPath = computed(() => {
  const L = losses.value
  if (!L.length) return ''
  const hi = 0.3, lo = 0.15 // the initial loss (≈ 0.69) is clipped at the top
  return L.map((v, i) => `${i ? 'L' : 'M'}${(i / MAX_EPOCHS) * LW} ${LH - ((Math.min(v, hi) - lo) / (hi - lo)) * LH}`).join(' ')
})
const lastLoss = computed(() => losses.value.at(-1))

// ---------------------------------------------------------------- lifecycle
onMounted(async () => {
  await tf.ready()
  await loadData()
  build()
  await showDigit()
  await initialLoss()
  await updateViews()
  shown = target.slice()
  normShown = { c: [...norm.c], s: norm.s }
  status.value = 'ready'
  if (active.value) startRender()
})
onBeforeUnmount(() => {
  stopRequested = true
  stopRender()
  disposeModel()
  xs?.dispose()
})
</script>

<template>
  <div class="mnist-ae">
    <!-- input: MNIST digit or drawing -->
    <div class="col left">
      <div class="hd">Input x</div>
      <canvas ref="padEl" width="150" height="150" class="pad" @pointerdown.stop="padDown" @pointermove.stop="padMove" @pointerup.stop="padUp" @pointerleave="padUp" @click.stop />
      <div class="sm">{{ source === 'data' ? `MNIST digit (label ${labels[CYCLE[cycleIdx]]})` : 'your drawing' }}</div>
      <div class="pad-row">
        <button class="btn small" :disabled="status === 'loading'" @click.stop="showDigit(1)">next digit ›</button>
        <button class="btn small" :disabled="status === 'loading'" @click.stop="clearPad">✎ draw</button>
      </div>
    </div>

    <!-- code z -->
    <div class="col mid">
      <div class="hd">Code z ∈ ℝ³ <span class="sm">(colour = label, unused in training)</span></div>
      <div class="scatter-wrap">
        <canvas ref="scatterEl" class="scatter" title="drag to rotate" @pointerdown.stop="rotDown" @pointermove.stop="rotMove" @pointerup.stop="rotUp" @pointercancel="rotUp" @click.stop />
        <div v-if="status === 'loading'" class="overlay">loading MNIST…</div>
        <div class="legend">
          <span v-for="(c, k) in COLORS" :key="k"><i :style="{ background: c }" />{{ k }}</span>
        </div>
      </div>
      <div class="controls">
        <button class="btn" :disabled="status === 'loading' || status === 'training' || status === 'done'" @click.stop="train">▶ train</button>
        <button class="btn" :disabled="status !== 'training'" @click.stop="pause">❚❚ pause</button>
        <button class="btn" :disabled="status === 'loading'" @click.stop="reset">↺ random</button>
        <button class="btn" :disabled="status === 'loading'" title="load weights trained beforehand (for slow machines)" @click.stop="loadTrained">⏭ trained</button>
        <span class="sm">epoch <b>{{ epoch }}</b> / {{ MAX_EPOCHS }}</span>
      </div>
    </div>

    <!-- output: reconstruction + loss -->
    <div class="col right">
      <div class="hd">Output x̂ = g(f(x))</div>
      <canvas ref="reconEl" width="150" height="150" class="pad recon" />
      <div class="hd mt">Reconstruction loss <span class="sm">{{ lastLoss?.toFixed(3) }}</span></div>
      <svg :viewBox="`-2 -4 ${LW + 4} ${LH + 8}`" class="loss">
        <line x1="0" :y1="LH" :x2="LW" :y2="LH" class="axis" />
        <line x1="0" y1="0" x2="0" :y2="LH" class="axis" />
        <path :d="lossPath" class="curve" />
      </svg>
    </div>
  </div>
</template>

<style scoped>
.mnist-ae { display: grid; grid-template-columns: 160px minmax(0, 1fr) 170px; gap: 18px; align-items: start; }
.col { display: flex; flex-direction: column; gap: 6px; }
.hd { font-size: 14px; font-weight: 600; color: #1f2328; }
.hd.mt { margin-top: 4px; }
.sm { font-size: 11.5px; font-weight: 400; color: #4b5563; }
.pad { width: 150px; height: 150px; border-radius: 6px; cursor: crosshair; touch-action: none; background: #000; }
.pad-row { display: flex; align-items: center; gap: 8px; }
.digit { width: 30px; height: 30px; border: 1px solid #d0d7de; border-radius: 3px; }
.hidden { visibility: hidden; }
.scatter-wrap { position: relative; height: 218px; border: 1px solid #d0d7de; border-radius: 6px; background: #fbfcfd; }
.scatter { width: 100%; height: 100%; display: block; cursor: grab; touch-action: none; }
.overlay { position: absolute; inset: 0; display: grid; place-items: center; color: #4b5563; font-size: 13px; }
.legend { position: absolute; right: 6px; bottom: 4px; display: flex; gap: 6px; font-size: 10.5px; color: #1f2328; background: rgba(255, 255, 255, .8); padding: 1px 4px; border-radius: 4px; }
.legend i { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 2px; }
.controls { display: flex; align-items: center; gap: 6px; white-space: nowrap; }
.btn { white-space: nowrap; font-family: inherit; font-size: 12px; font-weight: 700; color: #00457c; background: #eaf3fb; border: 1.3px solid #3d7fb8; border-radius: 7px; padding: 3px 8px; cursor: pointer; }
.btn:disabled { opacity: .4; cursor: default; }
.btn.small { padding: 1px 7px; font-size: 11px; }
.loss { width: 160px; height: auto; }
.recon { cursor: default; }
.axis { stroke: #9aa6b2; stroke-width: 1; }
.curve { fill: none; stroke: #b0413e; stroke-width: 2; }
</style>

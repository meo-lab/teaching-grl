<!--
Live contrastive learning on Sentinel-2 tiles of Bonn (TensorFlow.js, trained in the browser).
The central 600×600 px (10 m) of the scene are cut into a 6×6 grid of 100×100 px tiles (1 km) – few
enough to see every tile. Every training step uses ALL 36 tiles (full batch), so the points move smoothly.
A small MLP encoder f (16×16×3 → 64 → 32 → 2, ReLU; a CNN would fit better but is too slow
without a GPU) maps every tile to a point in a 2-D plane;
the plane shows the tile thumbnails at f(tile). No labels anywhere.

Click 0 – Tile2Vec (Jean et al., AAAI 2019): triplets from geography.
  every tile is an anchor; all adjacent tiles are its positives, all tiles ≥ 3 tiles away its negatives
  (all such triplets in every step).
  ℒ = max(0, ‖z_a − z_p‖ − ‖z_a − z_n‖ + m), m = 1.
Click 1 – SimCLR (Chen et al., ICML 2020): positives from augmentation.
  two random views (crop 60–100 % of the tile, flips / 90° rotations) of the same tile are positives,
  all other views are negatives (NT-Xent over the 2 × 36 views of all tiles).
  Similarity in the 2-D plane: Cauchy kernel q = 1 / (1 + ‖z_i − z_j‖²), as in t-SimCNE
  (Böhm, Berens & Kobak, ICLR 2023), which makes contrastive learning work directly in 2-D.
Both modes start from the same random weights.
-->
<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useIsSlideActive, useSlideContext } from '@slidev/client'
import * as tf from '@tensorflow/tfjs'
import sceneUrl from '../../assets/ssl/tile2vec/bonn-s2.jpg'
import { LANDMARKS, SCENE } from '../../assets/ssl/tile2vec/bonn-scene'

const props = withDefaults(defineProps<{ mode?: 'auto' | 'triplet' | 'simclr' }>(), { mode: 'auto' })
const { $clicks } = useSlideContext()
const active = useIsSlideActive()
const mode = computed(() => (props.mode !== 'auto' ? props.mode : $clicks.value >= 1 ? 'simclr' : 'triplet'))

const G = 6 // grid size (tiles per side)
const T = 100 // tile size in px
const OFF = (640 - G * T) / 2 // the grid covers the central 600×600 px of the scene
const NT = G * G
const IN = 16 // encoder input resolution
const MARGIN = 1
const tileOf = (gx: number, gy: number) => gy * G + gx
const landmarkTiles = LANDMARKS.map(l => ({ ...l, x: l.x - OFF, y: l.y - OFF, tile: tileOf(Math.floor((l.x - OFF) / T), Math.floor((l.y - OFF) / T)) }))
const cheb = (a: number, b: number) => Math.max(Math.abs((a % G) - (b % G)), Math.abs(Math.floor(a / G) - Math.floor(b / G)))
const NEIGH = Array.from({ length: NT }, (_, a) => Array.from({ length: NT }, (_, b) => b).filter(b => cheb(a, b) === 1))
const FAR = Array.from({ length: NT }, (_, a) => Array.from({ length: NT }, (_, b) => b).filter(b => cheb(a, b) >= 3))
// all Tile2Vec triplets (anchor, adjacent tile, distant tile) – used together in every step
const TRIPLETS: [number, number, number][] = []
for (let a = 0; a < NT; a++) for (const p of NEIGH[a]) for (const n of FAR[a]) TRIPLETS.push([a, p, n])
const isLandmark = new Map(landmarkTiles.map(l => [l.tile, l.name]))

const status = ref<'loading' | 'ready' | 'training' | 'paused'>('loading')
const step = ref(0)
const lossShown = ref<number | null>(null)

let img: HTMLImageElement | null = null
let pixels: Float32Array | null = null // 640×640×3, normalised
let enc: tf.Sequential | null = null
let opt: tf.Optimizer | null = null
let allTiles: tf.Tensor2D | null = null
let running = false

// display state
let target = new Float32Array(NT * 2)
let shown = new Float32Array(NT * 2)
let norm = { cx: 0, cy: 0, sx: 1, sy: 1 }
let normShown = { ...norm }
// current example shown on the map and in the side panel
const example = ref<{ a: number, p: number[], n: number[], views?: Crop[] } | null>(null)
let exampleIdx = 0

const mapEl = ref<HTMLCanvasElement>()
const planeEl = ref<HTMLCanvasElement>()
const viewEls = ref<HTMLCanvasElement[]>([])

// ---------------------------------------------------------------- data
async function loadScene() {
  img = new Image()
  img.src = sceneUrl
  await img.decode()
  const c = document.createElement('canvas')
  c.width = c.height = SCENE.size
  const ctx = c.getContext('2d', { willReadFrequently: true })!
  ctx.drawImage(img, 0, 0)
  const d = ctx.getImageData(0, 0, SCENE.size, SCENE.size).data
  const n = SCENE.size * SCENE.size
  pixels = new Float32Array(n * 3)
  const mean = [0, 0, 0], sq = [0, 0, 0]
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { const v = d[i * 4 + k] / 255; pixels[i * 3 + k] = v; mean[k] += v; sq[k] += v * v }
  const std = mean.map((m, k) => Math.sqrt(sq[k] / n - (m / n) ** 2))
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) pixels[i * 3 + k] = (pixels[i * 3 + k] - mean[k] / n) / std[k]
  const X = new Float32Array(NT * IN * IN * 3)
  for (let t = 0; t < NT; t++) X.set(view(t, 0, 0, T, 0), t * IN * IN * 3)
  allTiles = tf.tensor2d(X, [NT, IN * IN * 3])
  const M = new Float32Array(MAT_VIEWS.length * IN * IN * 3)
  MAT_VIEWS.forEach((c, i) => M.set(cropView(c), i * IN * IN * 3))
  matViews = tf.tensor2d(M, [MAT_VIEWS.length, IN * IN * 3])
}

// A view of tile t: square crop (x0, y0, size) inside the tile, resampled to IN×IN
// (bilinear), then one of the 8 flips / 90° rotations (d = 0 … 7).
function view(t: number, x0: number, y0: number, size: number, d: number) {
  const ox = OFF + (t % G) * T + x0, oy = OFF + Math.floor(t / G) * T + y0
  const out = new Float32Array(IN * IN * 3)
  const S = SCENE.size
  for (let v = 0; v < IN; v++) {
    for (let u = 0; u < IN; u++) {
      let uu = u, vv = v
      if (d & 1) uu = IN - 1 - uu
      if (d & 2) vv = IN - 1 - vv
      if (d & 4) [uu, vv] = [vv, uu]
      const fx = ox + ((uu + 0.5) / IN) * size - 0.5, fy = oy + ((vv + 0.5) / IN) * size - 0.5
      const x1 = Math.max(0, Math.min(S - 2, Math.floor(fx))), y1 = Math.max(0, Math.min(S - 2, Math.floor(fy)))
      const ax = Math.min(1, Math.max(0, fx - x1)), ay = Math.min(1, Math.max(0, fy - y1))
      for (let k = 0; k < 3; k++) {
        const p = (yy: number, xx: number) => pixels![(yy * S + xx) * 3 + k]
        out[(v * IN + u) * 3 + k] = (1 - ay) * ((1 - ax) * p(y1, x1) + ax * p(y1, x1 + 1)) + ay * ((1 - ax) * p(y1 + 1, x1) + ax * p(y1 + 1, x1 + 1))
      }
    }
  }
  return out
}
interface Crop { t: number, x0: number, y0: number, size: number, d: number }
function randomCrop(t: number): Crop {
  const size = Math.round(T * (0.6 + 0.4 * Math.random())) // crop 60–100 % of the tile
  return { t, x0: Math.floor(Math.random() * (T - size + 1)), y0: Math.floor(Math.random() * (T - size + 1)), size, d: Math.floor(Math.random() * 8) }
}
const cropView = (c: Crop) => view(c.t, c.x0, c.y0, c.size, c.d)
const fullCrop = (t: number): Crop => ({ t, x0: 0, y0: 0, size: T, d: 0 })

// ---------------------------------------------------------------- model
function build() {
  enc?.dispose()
  opt?.dispose()
  let seed = 3
  const dense = (cfg: any) => tf.layers.dense({ kernelInitializer: tf.initializers.glorotUniform({ seed: seed++ }), ...cfg })
  enc = tf.sequential({ layers: [
    dense({ inputShape: [IN * IN * 3], units: 64, activation: 'relu' }),
    dense({ units: 32, activation: 'relu' }),
    dense({ units: 2 }),
  ] })
  opt = tf.train.adam(0.002)
}

function pickExample() {
  const a = (exampleIdx = (exampleIdx + 7) % NT)
  example.value = mode.value === 'triplet'
    ? { a, p: NEIGH[a], n: FAR[a] }
    : { a, p: [a], n: Array.from({ length: NT }, (_, i) => i).filter(i => i !== a), views: [randomCrop(a), randomCrop(a)] }
}
let tripletIdx: tf.Tensor1D[] | null = null
// SimCLR side panel: a fixed mini-batch of 3 tiles (forest, river, city) with two fixed views each
// = 6 views, in the same layout as the loss slide: rows = anchors, columns = candidates, the
// diagonal (a view with itself) is excluded, the partner (other view of the same tile) is green.
// Each row shows the softmax over the other 5 views; training makes the partner cells dominate.
const pick = (name: string) => landmarkTiles.find(l => l.name === name)!.tile
const MAT_TILES = [pick('Venusberg'), 16, pick('Minster')] // forest, the Rhine (tile 16), city centre
const MAT_COL = ['#2f8a4a', '#3d7fb8', '#b35500']
const K = MAT_TILES.length
const MAT_VIEWS: Crop[] = [
  ...MAT_TILES.map(t => ({ t, x0: 4, y0: 6, size: 84, d: 0 })),
  ...MAT_TILES.map(t => ({ t, x0: 22, y0: 18, size: 74, d: 5 })),
]
const matPartner = (i: number) => (i + K) % (2 * K)
let matViews: tf.Tensor2D | null = null
const matrix = ref<(number | null)[][]>(MAT_VIEWS.map((_, i) => MAT_VIEWS.map((_, j) => (i === j ? null : 1 / (2 * K - 1)))))
const rowEls = ref<HTMLCanvasElement[]>([])
const colEls = ref<HTMLCanvasElement[]>([])
function updateMatrix() {
  if (!enc || !matViews) return
  const z = tf.tidy(() => enc!.predict(matViews!) as tf.Tensor).dataSync()
  matrix.value = MAT_VIEWS.map((_, i) => {
    const q = MAT_VIEWS.map((_, j) => (i === j ? 0 : 1 / (1 + (z[2 * i] - z[2 * j]) ** 2 + (z[2 * i + 1] - z[2 * j + 1]) ** 2)))
    const sum = q.reduce((a, b) => a + b, 0)
    return q.map((v, j) => (i === j ? null : v / sum))
  })
}
// one neutral colour scale for all cells – nothing marks the partners, the pattern has to emerge from training
const cellStyle = (p: number | null) => ({ background: p == null ? '#e5e7eb' : `rgba(0,69,124,${0.05 + 0.95 * Math.min(1, p * 1.25)})` })
function trainStep(): number {
  // the highlighted example only changes what is drawn – every step trains on all tiles
  if (step.value % 40 === 0) pickExample()
  if (mode.value === 'triplet') {
    if (!tripletIdx) tripletIdx = [0, 1, 2].map(k => tf.tensor1d(TRIPLETS.map(t => t[k]), 'int32'))
    const loss = opt!.minimize(() => tf.tidy(() => {
      const z = enc!.apply(allTiles!) as tf.Tensor2D
      const [za, zp, zn] = tripletIdx!.map(i => tf.gather(z, i))
      const dp = za.sub(zp).square().sum(1).add(1e-6).sqrt()
      const dn = za.sub(zn).square().sum(1).add(1e-6).sqrt()
      return tf.relu(dp.sub(dn).add(MARGIN)).mean() as tf.Scalar
    }), true) as tf.Scalar
    const v = loss.dataSync()[0]
    loss.dispose()
    return v
  }
  // SimCLR: two random views of every tile, NT-Xent with a Cauchy kernel in 2-D
  const B = NT
  const V = new Float32Array(2 * B * IN * IN * 3)
  for (let t = 0; t < B; t++) {
    V.set(cropView(randomCrop(t)), t * IN * IN * 3)
    V.set(cropView(randomCrop(t)), (B + t) * IN * IN * 3)
  }
  const loss = opt!.minimize(() => tf.tidy(() => {
    const z = enc!.apply(tf.tensor2d(V, [2 * B, IN * IN * 3])) as tf.Tensor2D
    const sq = z.square().sum(1, true)
    const d2 = tf.relu(sq.add(sq.transpose()).sub(z.matMul(z, false, true).mul(2)))
    const q = tf.scalar(1).div(d2.add(1)).mul(tf.scalar(1).sub(tf.eye(2 * B)))
    const idx = tf.tensor1d(Array.from({ length: 2 * B }, (_, i) => (i + B) % (2 * B)), 'int32')
    const qPos = q.mul(tf.oneHot(idx, 2 * B)).sum(1)
    return qPos.log().sub(q.sum(1).log()).mean().neg() as tf.Scalar
  }), true) as tf.Scalar
  const v = loss.dataSync()[0]
  loss.dispose()
  return v
}

function updateEmbedding() {
  if (!enc || !allTiles) return
  if (mode.value === 'simclr') updateMatrix()
  const z = tf.tidy(() => enc!.predict(allTiles!) as tf.Tensor)
  target = z.dataSync() as Float32Array
  z.dispose()
  const xs = [], ys = []
  for (let i = 0; i < NT; i++) { xs.push(target[2 * i]); ys.push(target[2 * i + 1]) }
  xs.sort((a, b) => a - b)
  ys.sort((a, b) => a - b)
  const q = (a: number[], p: number) => a[Math.floor(p * (a.length - 1))]
  const x0 = q(xs, 0.01), x1 = q(xs, 0.99), y0 = q(ys, 0.01), y1 = q(ys, 0.99)
  norm = { cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, sx: Math.max(x1 - x0, 1e-6) / 2, sy: Math.max(y1 - y0, 1e-6) / 2 }
}

async function loop() {
  running = true
  status.value = 'training'
  while (running) {
    // as many steps as fit into ~30 ms, so the page stays responsive on slow machines
    const t0 = performance.now()
    for (let k = 0; k < 6 && running && (k === 0 || performance.now() - t0 < 30); k++) {
      const l = trainStep()
      lossShown.value = lossShown.value == null ? l : 0.9 * lossShown.value + 0.1 * l
      step.value++
    }
    updateEmbedding()
    await tf.nextFrame()
  }
  status.value = 'paused'
}
function train() { if (status.value === 'ready' || status.value === 'paused') loop() }
function pause() { running = false }
async function reset() {
  running = false
  await tf.nextFrame()
  build()
  step.value = 0
  lossShown.value = null
  pickExample()
  updateEmbedding()
  status.value = 'ready'
}
watch(mode, () => { if (status.value !== 'loading') reset() })
watch(active, v => (v ? startRender() : (stopRender(), pause())))

// ---------------------------------------------------------------- rendering
const COL = { a: '#1f6fd1', p: '#2f8a4a', n: '#d0342c' }
function drawTile(ctx: CanvasRenderingContext2D, t: number, x: number, y: number, s: number) {
  ctx.drawImage(img!, OFF + (t % G) * T, OFF + Math.floor(t / G) * T, T, T, x, y, s, s)
}
function drawMap() {
  const c = mapEl.value
  if (!c || !img) return
  const W = c.clientWidth, dpr = window.devicePixelRatio || 1
  if (c.width !== Math.round(W * dpr)) { c.width = c.height = Math.round(W * dpr) }
  const ctx = c.getContext('2d')!
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  const k = W / (G * T)
  ctx.drawImage(img, OFF, OFF, G * T, G * T, 0, 0, W, W)
  ctx.strokeStyle = 'rgba(255,255,255,.35)'
  ctx.lineWidth = 0.8
  for (let i = 1; i < G; i++) {
    ctx.beginPath(); ctx.moveTo(i * T * k, 0); ctx.lineTo(i * T * k, W); ctx.stroke()
    ctx.beginPath(); ctx.moveTo(0, i * T * k); ctx.lineTo(W, i * T * k); ctx.stroke()
  }
  const box = (t: number, col: string, lw: number) => {
    ctx.strokeStyle = col
    ctx.lineWidth = lw
    ctx.strokeRect((t % G) * T * k, Math.floor(t / G) * T * k, T * k, T * k)
  }
  const ex = mode.value === 'triplet' ? example.value : null
  if (ex) {
    ex.n.forEach(t => box(t, 'rgba(208,52,44,.8)', 1.2))
    ex.p.forEach(t => { if (t !== ex.a) box(t, COL.p, 2) })
    box(ex.a, COL.a, 2.4)
  }
}

let raf = 0
function frame() {
  raf = requestAnimationFrame(frame)
  drawMap()
  const c = planeEl.value
  if (!c || !img) return
  const a = 0.2
  for (let i = 0; i < shown.length; i++) shown[i] += a * (target[i] - shown[i])
  normShown.cx += a * (norm.cx - normShown.cx)
  normShown.cy += a * (norm.cy - normShown.cy)
  normShown.sx += a * (norm.sx - normShown.sx)
  normShown.sy += a * (norm.sy - normShown.sy)
  const dpr = window.devicePixelRatio || 1
  const W = c.clientWidth, H = c.clientHeight
  if (c.width !== Math.round(W * dpr) || c.height !== Math.round(H * dpr)) { c.width = Math.round(W * dpr); c.height = Math.round(H * dpr) }
  const ctx = c.getContext('2d')!
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, W, H)
  const S = 34
  // axes are scaled separately to fill the plane (the orientation of a 2-D embedding is arbitrary anyway)
  const RX = W / 2 - S, RY = H / 2 - S
  const X = (i: number) => W / 2 + ((shown[2 * i] - normShown.cx) / normShown.sx) * RX
  const Y = (i: number) => H / 2 - ((shown[2 * i + 1] - normShown.cy) / normShown.sy) * RY
  const ex = mode.value === 'triplet' ? example.value : null
  // lines from the anchor to its positive / negatives
  if (ex) {
    const ax = X(ex.a), ay = Y(ex.a)
    const line = (t: number, col: string, w: number) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(X(t), Y(t)); ctx.stroke() }
    ex.n.forEach(t => line(t, 'rgba(208,52,44,.3)', 1))
    ex.p.forEach(t => { if (t !== ex.a) line(t, COL.p, 2) })
  }
  for (let i = 0; i < NT; i++) drawTile(ctx, i, X(i) - S / 2, Y(i) - S / 2, S)
  if (ex) {
    const hl = (t: number, col: string) => { const x = X(t), y = Y(t); drawTile(ctx, t, x - 19, y - 19, 38); ctx.strokeStyle = col; ctx.lineWidth = 2.6; ctx.strokeRect(x - 19, y - 19, 38, 38) }
    ex.p.forEach(t => { if (t !== ex.a) hl(t, COL.p) })
    hl(ex.a, COL.a)
  }
}
function startRender() { if (!raf) raf = requestAnimationFrame(frame) }
function stopRender() { cancelAnimationFrame(raf); raf = 0 }

// side panel: the actual encoder inputs of the current example
// draws the crop with the same flips / transposition as view() (transpose first, then flips)
function paintView(el: HTMLCanvasElement | undefined, c: Crop) {
  if (!el || !img) return
  const ctx = el.getContext('2d')!
  const H = el.width / 2
  ctx.setTransform(1, 0, 0, 1, H, H)
  ctx.scale(c.d & 1 ? -1 : 1, c.d & 2 ? -1 : 1)
  if (c.d & 4) ctx.transform(0, 1, 1, 0, 0, 0)
  ctx.drawImage(img, OFF + (c.t % G) * T + c.x0, OFF + Math.floor(c.t / G) * T + c.y0, c.size, c.size, -H, -H, 2 * H, 2 * H)
  ctx.setTransform(1, 0, 0, 1, 0, 0)
}
watch(example, (ex) => {
  if (!ex || !pixels) return
  const vs = mode.value === 'triplet' ? [fullCrop(ex.a), fullCrop(ex.p[0]), fullCrop(ex.n[0])] : ex.views!
  vs.forEach((v, i) => paintView(viewEls.value[i], v))
})
const roles = computed(() => mode.value === 'triplet'
  ? [{ name: 'anchor', col: COL.a }, { name: 'neighbour (+)', col: COL.p }, { name: 'distant (−)', col: COL.n }]
  : [{ name: 'view 1', col: COL.a }, { name: 'view 2 (+)', col: COL.a }])

onMounted(async () => {
  await tf.ready()
  await loadScene()
  build()
  updateEmbedding()
  shown = target.slice()
  normShown = { ...norm }
  pickExample()
  status.value = 'ready'
  await nextTick()
  MAT_VIEWS.forEach((c, i) => { paintView(rowEls.value[i], c); paintView(colEls.value[i], c) })
  if (active.value) startRender()
})
onBeforeUnmount(() => {
  running = false
  stopRender()
  enc?.dispose()
  opt?.dispose()
  allTiles?.dispose()
  matViews?.dispose()
  tripletIdx?.forEach(t => t.dispose())
})
</script>

<template>
  <div class="t2v">
    <div class="col">
      <div class="hd">Bonn, Sentinel-2 · 6×6 tiles</div>
      <canvas ref="mapEl" class="map" />
      <div class="cap">Contains modified Copernicus Sentinel data ({{ SCENE.date }}).</div>
    </div>

    <div class="col">
      <div class="hd">Representation space z = f(tile) ∈ ℝ²</div>
      <div class="plane-wrap">
        <canvas ref="planeEl" class="plane" />
        <div v-if="status === 'loading'" class="overlay">loading Sentinel-2 scene…</div>
      </div>
      <div class="controls">
        <button class="btn" :disabled="status === 'loading' || status === 'training'" @click.stop="train">▶ train</button>
        <button class="btn" :disabled="status !== 'training'" @click.stop="pause">❚❚ pause</button>
        <button class="btn" :disabled="status === 'loading'" @click.stop="reset">↺ random</button>
        <span class="sm">step <b>{{ step }}</b></span>
      </div>
    </div>

    <div v-if="mode === 'simclr'" class="col side mat">
      <div class="hd">Batch: which view is my partner?</div>
      <div class="mgrid">
        <span />
        <canvas v-for="(c, j) in MAT_VIEWS" :key="`c${j}`" :ref="el => { if (el) colEls[j] = el as HTMLCanvasElement }" width="64" height="64" class="mthumb" :style="{ borderColor: MAT_COL[j % K] }" />
        <template v-for="(row, i) in matrix" :key="`r${i}`">
          <canvas :ref="el => { if (el) rowEls[i] = el as HTMLCanvasElement }" width="64" height="64" class="mthumb" :style="{ borderColor: MAT_COL[i % K] }" />
          <span v-for="(p, j) in row" :key="j" class="cell" :style="cellStyle(p)">{{ p == null ? '–' : '' }}</span>
        </template>
      </div>
    </div>
    <div v-else class="col side">
      <div class="hd">Tile2Vec, e.g.</div>
      <div class="views">
        <div v-for="(r, i) in roles" :key="`${mode}-${i}`" class="view">
          <canvas :ref="el => { if (el) viewEls[i] = el as HTMLCanvasElement }" width="92" height="92" :style="{ borderColor: r.col }" />
          <span :style="{ color: r.col }">{{ r.name }}</span>
        </div>
      </div>
      <p class="note">Positives: <b style="color: #2f8a4a">adjacent tiles</b>. Negatives: <b style="color: #d0342c">distant tiles</b>. All {{ NT }} tiles are anchors in every step.</p>
    </div>
  </div>
</template>

<style scoped>
.t2v { display: grid; grid-template-columns: 180px minmax(0, 1fr) auto; gap: 16px; align-items: start; font-family: 'Exo 2', Arial, sans-serif; }
.col { display: flex; flex-direction: column; gap: 5px; }
.hd { font-size: 13px; font-weight: 600; color: #1f2328; white-space: nowrap; }
.sm { font-size: 11.5px; color: #4b5563; white-space: nowrap; }
.map { width: 180px; height: 180px; border-radius: 6px; display: block; }
.cap { font-size: 9px; color: #6b7280; line-height: 1.25; }
.dot { display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #ffd400; border: 1px solid #a88d00; vertical-align: 0; margin-left: 2px; }
.plane-wrap { position: relative; height: 196px; border: 1px solid #d0d7de; border-radius: 6px; background: #fbfcfd; }
.plane { width: 100%; height: 100%; display: block; }
.overlay { position: absolute; inset: 0; display: grid; place-items: center; color: #4b5563; font-size: 13px; }
.controls { display: flex; align-items: center; gap: 6px; }
.btn { white-space: nowrap; font-family: inherit; font-size: 12px; font-weight: 700; color: #00457c; background: #eaf3fb; border: 1.3px solid #3d7fb8; border-radius: 7px; padding: 3px 8px; cursor: pointer; }
.btn:disabled { opacity: .4; cursor: default; }
.views { display: flex; flex-wrap: wrap; gap: 8px; }
.view { display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 10.5px; font-weight: 700; }
.view canvas { width: 46px; height: 46px; border: 2.5px solid; border-radius: 4px; image-rendering: auto; }
.side { width: 150px; }
.side.mat { width: 214px; }
.mgrid { display: grid; grid-template-columns: repeat(7, 28px); gap: 2px; }
.corner { font-size: 7.5px; color: #6b7280; line-height: 1.15; align-self: end; font-style: italic; }
.mthumb { width: 28px; height: 28px; border-radius: 4px; border: 2px solid; box-sizing: border-box; }
.cell { width: 28px; height: 28px; border-radius: 4px; transition: background 300ms linear; display: grid; place-items: center; font-size: 11px; color: #6b7280; }
.note { margin: 2px 0 0; font-size: 11px; line-height: 1.35; color: #42596d; }
</style>

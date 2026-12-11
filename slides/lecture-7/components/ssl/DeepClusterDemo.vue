<!--
DeepCluster on Sentinel-2 tiles of Bonn (TensorFlow.js, in the browser).
The central 600 × 600 px of the Bonn scene are cut into 8 × 8 tiles (750 m). A small, randomly
initialised CNN (16×16×3 → conv 8 → pool → conv 16 → global average pool → 16-D) embeds every tile.
Steps (one click each, or ▶ play):
  1. embed: features of all tiles; the plane shows their first two principal components (PCA)
  2. k-means: cluster the 16-D features into k groups = pseudo-labels (colours, also on the map)
  3. train: a fresh linear head on top of the CNN is trained with cross-entropy to predict the
     pseudo-labels (CNN weights are updated) → back to 1 with the new features
Even the random CNN shows structure (forest / water / city) – DeepCluster amplifies it.
Cluster colours are matched to the previous round so they stay stable.
Reference: Caron, Bojanowski, Joulin & Douze (2018), Deep Clustering for Unsupervised Learning of Visual Features, ECCV.

method="sela": SeLa (Asano, Rupprecht & Vedaldi 2020, Self-labelling via simultaneous clustering and
representation learning, ICLR). Same CNN and steps, but step 2 is a balanced assignment: the
predictions P of a persistent classifier head are turned into self-labels Q with Sinkhorn-Knopp
(Q ∝ P^λ, rows = one label per tile, columns = every cluster gets NT/k tiles); step 3 trains CNN
and head on these labels. The bars show the cluster sizes – unequal for k-means, equal for SeLa.
Cluster boxes: filled = current cluster size; SeLa: the dashed line is the target size (column marginal
of Sinkhorn) – drag it up or down (the others rescale to keep the sum); used at the next Sinkhorn step.
-->
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useIsSlideActive } from '@slidev/client'
import * as tf from '@tensorflow/tfjs'
import sceneUrl from '../../assets/ssl/tile2vec/bonn-s2.jpg'

const props = withDefaults(defineProps<{ method?: 'deepcluster' | 'sela' }>(), { method: 'deepcluster' })
const sela = props.method === 'sela'
const active = useIsSlideActive()
const G = 8, T = 75, OFF = 20, NT = G * G, IN = 16, D = 16
const COLORS = ['#e6194b', '#3cb44b', '#4363d8', '#f58231', '#911eb4', '#42d4f4']
const k = ref(4)
const phase = ref<'loading' | 'embed' | 'kmeans' | 'train'>('loading')
const round = ref(0)
const playing = ref(false)
const busy = ref(false)

let img: HTMLImageElement | null = null
let X: tf.Tensor4D | null = null
let cnn: tf.Sequential | null = null
let feats: Float32Array | null = null
let labels: number[] | null = null
const sizes = ref<number[]>([])
// SeLa: target cluster sizes (column marginal, sum = NT), set by dragging the target lines
const BIN_MAX = 40 // a cluster box shows 0 … 40 tiles
const targets = ref<number[]>(Array(4).fill(NT / 4))
const equalTargets = computed(() => targets.value.every(t => Math.abs(t - NT / targets.value.length) < 0.5))
function setTarget(j: number, v: number) {
  v = Math.max(2, Math.min(BIN_MAX, v))
  const others = targets.value.reduce((a, t, i) => (i === j ? a : a + t), 0)
  targets.value = targets.value.map((t, i) => (i === j ? v : (t * (NT - v)) / others))
}
const BW = 22, BHT = 58, BGAP = 6
const boxEl = ref<SVGSVGElement>()
let dragJ: number | null = null
function boxY(e: PointerEvent) { const pt = boxEl.value!.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY; return pt.matrixTransform(boxEl.value!.getScreenCTM()!.inverse()).y }
function boxDown(j: number, e: PointerEvent) { if (!sela) return; dragJ = j; boxEl.value!.setPointerCapture(e.pointerId); boxMove(e) }
function boxMove(e: PointerEvent) { if (dragJ == null) return; setTarget(dragJ, ((12 + BHT - boxY(e)) / BHT) * BIN_MAX) }
function boxUp() { dragJ = null }
let selaHead: tf.layers.Layer | null = null // SeLa: persistent classifier head

let target = new Float32Array(NT * 2)
let shown = new Float32Array(NT * 2)
let prevAxes: number[][] | null = null

const planeEl = ref<HTMLCanvasElement>()
const mapEl = ref<HTMLCanvasElement>()

// deterministic random numbers (k-means++ init)
let seed = 1
const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)

// ---------------------------------------------------------------- data + model
async function load() {
  img = new Image()
  img.src = sceneUrl
  await img.decode()
  const c = document.createElement('canvas')
  c.width = c.height = G * IN
  const ctx = c.getContext('2d', { willReadFrequently: true })!
  ctx.imageSmoothingQuality = 'high'
  ctx.drawImage(img, OFF, OFF, G * T, G * T, 0, 0, G * IN, G * IN) // every tile → 16 × 16 px
  const d = ctx.getImageData(0, 0, G * IN, G * IN).data
  const arr = new Float32Array(NT * IN * IN * 3)
  for (let t = 0; t < NT; t++) {
    const ox = (t % G) * IN, oy = Math.floor(t / G) * IN
    for (let y = 0; y < IN; y++) for (let x = 0; x < IN; x++) for (let ch = 0; ch < 3; ch++)
      arr[((t * IN + y) * IN + x) * 3 + ch] = d[((oy + y) * G * IN + ox + x) * 4 + ch] / 255 - 0.4
  }
  X = tf.tensor4d(arr, [NT, IN, IN, 3])
}
function buildCnn() {
  cnn?.dispose()
  selaHead?.dispose?.()
  selaHead = sela ? tf.layers.dense({ units: k.value, kernelInitializer: tf.initializers.glorotUniform({ seed: 77 }) }) : null
  let s = 11
  const init = () => tf.initializers.heNormal({ seed: s++ })
  cnn = tf.sequential({ layers: [
    tf.layers.conv2d({ inputShape: [IN, IN, 3], filters: 8, kernelSize: 3, padding: 'same', activation: 'relu', kernelInitializer: init() }),
    tf.layers.maxPooling2d({ poolSize: 2 }),
    tf.layers.conv2d({ filters: D, kernelSize: 3, padding: 'same', activation: 'relu', kernelInitializer: init() }),
    tf.layers.globalAveragePooling2d({}),
  ] })
}

// ---------------------------------------------------------------- the three steps
function embed() {
  const f = tf.tidy(() => {
    const z = cnn!.predict(X!) as tf.Tensor2D
    const m = z.mean(0)
    const sd = z.sub(m).square().mean(0).sqrt().add(1e-6)
    return z.sub(m).div(sd) // standardise features
  })
  feats = f.dataSync() as Float32Array
  f.dispose()
  pca()
}
function pca() {
  const f = feats!
  // covariance (features are already centred)
  const C = Array.from({ length: D }, () => new Float64Array(D))
  for (let i = 0; i < NT; i++) for (let a = 0; a < D; a++) for (let b = 0; b < D; b++) C[a][b] += f[i * D + a] * f[i * D + b]
  const axes: number[][] = []
  for (let c = 0; c < 2; c++) {
    let v = Array.from({ length: D }, (_, j) => Math.sin(j + 1 + c))
    for (let it = 0; it < 100; it++) {
      let w = v.map((_, a) => C[a].reduce((s, cab, b) => s + cab * v[b], 0))
      for (const u of axes) { const dot = w.reduce((s, x, j) => s + x * u[j], 0); w = w.map((x, j) => x - dot * u[j]) }
      const n = Math.hypot(...w) || 1
      v = w.map(x => x / n)
    }
    // keep the orientation of the previous round (avoid jumping mirror images)
    if (prevAxes && v.reduce((s, x, j) => s + x * prevAxes![c][j], 0) < 0) v = v.map(x => -x)
    axes.push(v)
  }
  prevAxes = axes
  for (let i = 0; i < NT; i++) for (let c = 0; c < 2; c++) target[2 * i + c] = axes[c].reduce((s, x, j) => s + x * f[i * D + j], 0)
}
function kmeans() {
  const f = feats!, K = k.value
  // k-means++ initialisation
  const i0 = Math.floor(rand() * NT)
  const cent: number[][] = [Array.from(f.slice(i0 * D, i0 * D + D))]
  const dist = (i: number, c: number[]) => { let s = 0; for (let j = 0; j < D; j++) s += (f[i * D + j] - c[j]) ** 2; return s }
  while (cent.length < K) {
    const d = Array.from({ length: NT }, (_, i) => Math.min(...cent.map(c => dist(i, c))))
    let r = rand() * d.reduce((a, b) => a + b, 0), i = 0
    while (r > d[i] && i < NT - 1) { r -= d[i]; i++ }
    cent.push(Array.from(f.slice(i * D, i * D + D)))
  }
  let lab = new Array(NT).fill(0)
  for (let it = 0; it < 30; it++) {
    lab = lab.map((_, i) => { let best = 0, bd = Infinity; cent.forEach((c, j) => { const dd = dist(i, c); if (dd < bd) { bd = dd; best = j } }); return best })
    for (let j = 0; j < K; j++) {
      const mem = lab.map((l, i) => (l === j ? i : -1)).filter(i => i >= 0)
      if (!mem.length) { const r = Math.floor(rand() * NT); cent[j] = Array.from(f.slice(r * D, r * D + D)); continue } // re-seed empty clusters
      cent[j] = cent[j].map((_, q) => mem.reduce((s, i) => s + f[i * D + q], 0) / mem.length)
    }
  }
  // match cluster ids to the previous round (greedy overlap) so colours stay stable
  if (labels && labels.length === NT) {
    const map = new Array(K).fill(-1), used = new Set<number>()
    const pairs: [number, number, number][] = []
    for (let a = 0; a < K; a++) for (let b = 0; b < K; b++) pairs.push([lab.filter((l, i) => l === a && labels![i] === b).length, a, b])
    pairs.sort((x, y) => y[0] - x[0])
    for (const [, a, b] of pairs) if (map[a] < 0 && !used.has(b)) { map[a] = b; used.add(b) }
    lab = lab.map(l => map[l])
  }
  labels = lab
  sizes.value = Array.from({ length: K }, (_, j) => lab.filter(l => l === j).length)
}
// SeLa: balanced self-labels with Sinkhorn-Knopp on the head's predictions
function sinkhorn() {
  const K = k.value, LAMBDA = 25
  const logits = tf.tidy(() => (selaHead!.apply(cnn!.apply(X!)) as tf.Tensor2D).dataSync())
  // Q ∝ P^λ = exp(λ · log softmax), computed stably row by row
  let Q = Array.from({ length: NT }, (_, i) => {
    const r = Array.from({ length: K }, (_, j) => logits[i * K + j])
    const m = Math.max(...r)
    const lse = m + Math.log(r.reduce((a, v) => a + Math.exp(v - m), 0))
    const lp = r.map(v => LAMBDA * (v - lse))
    const mm = Math.max(...lp)
    return lp.map(v => Math.exp(v - mm))
  })
  for (let it = 0; it < 100; it++) {
    const col = Array.from({ length: K }, (_, j) => Q.reduce((a, r) => a + r[j], 0) || 1e-12)
    Q = Q.map(r => r.map((v, j) => (v / col[j]) * (targets.value[j] / NT))) // every cluster gets its target share of the mass
    Q = Q.map((r) => { const z = r.reduce((a, b) => a + b, 0) || 1e-12; return r.map(v => v / z / NT) }) // every tile 1/NT
  }
  // hard labels with exactly the target cluster sizes (largest-remainder rounding): greedy by confidence
  const cap = targets.value.map(t => Math.floor(t))
  const rest = targets.value.map((t, j) => [t - Math.floor(t), j] as [number, number]).sort((a, b) => b[0] - a[0])
  const missing = NT - cap.reduce((a, b) => a + b, 0) // computed once (the caps grow in the loop)
  for (let r = 0; r < missing; r++) cap[rest[r % K][1]]++
  const order = Q.flatMap((r, i) => r.map((v, j) => [v, i, j] as [number, number, number])).sort((a, b) => b[0] - a[0])
  const lab = new Array(NT).fill(-1)
  for (const [, i, j] of order) if (lab[i] < 0 && cap[j] > 0) { lab[i] = j; cap[j]-- }
  // safety net: a tile left over (should not happen) gets its most likely cluster
  lab.forEach((l, i) => { if (l < 0) lab[i] = Q[i].indexOf(Math.max(...Q[i])) })
  labels = lab
  sizes.value = Array.from({ length: K }, (_, j) => lab.filter(l => l === j).length)
}
async function trainRound(steps = 25) {
  // fresh linear classifier on top of the CNN, trained to predict the pseudo-labels
  const K = k.value
  // DeepCluster: a fresh head every round (cluster ids change); SeLa: the persistent head
  const head = sela ? selaHead! : tf.layers.dense({ units: K, kernelInitializer: tf.initializers.glorotUniform({ seed: 100 + round.value }) })
  const opt = tf.train.adam(0.01)
  const y = tf.oneHot(tf.tensor1d(labels!, 'int32'), K)
  // class-balanced weights (DeepCluster samples uniformly over clusters)
  const counts = Array.from({ length: K }, (_, j) => labels!.filter(l => l === j).length || 1)
  const w = tf.tensor1d(labels!.map(l => (l >= 0 && l < K ? NT / (K * counts[l]) : 0)))
  for (let s = 0; s < steps; s++) {
    const l = opt.minimize(() => tf.tidy(() => {
      const logits = head.apply(cnn!.apply(X!)) as tf.Tensor2D
      return tf.losses.softmaxCrossEntropy(y, logits, w) as tf.Scalar
    }), true)
    l?.dispose()
    if (s % 5 === 4) { embed(); await tf.nextFrame() }
  }
  y.dispose(); w.dispose(); opt.dispose()
  if (!sela) head.dispose?.()
}

// ---------------------------------------------------------------- control
async function step() {
  if (busy.value || phase.value === 'loading') return
  busy.value = true
  if (phase.value === 'embed') { sela ? sinkhorn() : kmeans(); phase.value = 'kmeans' }
  else if (phase.value === 'kmeans') { phase.value = 'train'; await trainRound(); round.value++ }
  else { embed(); phase.value = 'embed' }
  busy.value = false
}
let timer = 0
async function playLoop() {
  while (playing.value && active.value) {
    await step()
    await new Promise(r => (timer = window.setTimeout(r, 1300)))
  }
  playing.value = false
}
function togglePlay() { playing.value = !playing.value; if (playing.value) playLoop() }
function reset() {
  playing.value = false
  seed = 1
  labels = null
  sizes.value = []
  prevAxes = null
  round.value = 0
  buildCnn()
  embed()
  phase.value = 'embed'
}
watch(k, (n) => { targets.value = Array(n).fill(NT / n); if (phase.value !== 'loading') reset() })
watch(active, v => { if (!v) playing.value = false; v ? startRender() : stopRender() })

// ---------------------------------------------------------------- rendering
let raf = 0
function frame() {
  raf = requestAnimationFrame(frame)
  drawMap()
  const c = planeEl.value
  if (!c || !img) return
  for (let i = 0; i < shown.length; i++) shown[i] += 0.15 * (target[i] - shown[i])
  const dpr = window.devicePixelRatio || 1
  const W = c.clientWidth, H = c.clientHeight
  if (c.width !== Math.round(W * dpr) || c.height !== Math.round(H * dpr)) { c.width = Math.round(W * dpr); c.height = Math.round(H * dpr) }
  const ctx = c.getContext('2d')!
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, W, H)
  // robust axis ranges (5–95 % quantiles, outliers clamped to the border)
  const q = (arr: number[], p: number) => arr[Math.floor(p * (arr.length - 1))]
  const xs = Array.from({ length: NT }, (_, i) => shown[2 * i]).sort((a, b) => a - b)
  const ys = Array.from({ length: NT }, (_, i) => shown[2 * i + 1]).sort((a, b) => a - b)
  const x0 = q(xs, 0.05), x1 = q(xs, 0.95), y0 = q(ys, 0.05), y1 = q(ys, 0.95)
  const S = 26, P = S / 2 + 6
  const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v))
  const X = (v: number) => clamp(P + 0.1 * (W - 2 * P) + ((v - x0) / (x1 - x0 || 1)) * 0.8 * (W - 2 * P), P, W - P)
  const Y = (v: number) => clamp(H - P - 0.1 * (H - 2 * P) - ((v - y0) / (y1 - y0 || 1)) * 0.8 * (H - 2 * P), P, H - P)
  const colored = phase.value !== 'embed' || round.value > 0
  for (let i = 0; i < NT; i++) {
    const px = X(shown[2 * i]) - S / 2, py = Y(shown[2 * i + 1]) - S / 2
    ctx.drawImage(img, OFF + (i % G) * T, OFF + Math.floor(i / G) * T, T, T, px, py, S, S)
    if (labels && colored) { ctx.strokeStyle = COLORS[labels[i]]; ctx.lineWidth = 3; ctx.strokeRect(px, py, S, S) }
  }
}
function drawMap() {
  const c = mapEl.value
  if (!c || !img) return
  const W = c.clientWidth, dpr = window.devicePixelRatio || 1
  if (c.width !== Math.round(W * dpr)) { c.width = c.height = Math.round(W * dpr) }
  const ctx = c.getContext('2d')!
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.drawImage(img, OFF, OFF, G * T, G * T, 0, 0, W, W)
  const s = W / G
  if (labels && (phase.value !== 'embed' || round.value > 0)) {
    ctx.globalAlpha = 0.45
    for (let i = 0; i < NT; i++) { ctx.fillStyle = COLORS[labels[i]]; ctx.fillRect((i % G) * s, Math.floor(i / G) * s, s, s) }
    ctx.globalAlpha = 1
  }
  ctx.strokeStyle = 'rgba(255,255,255,.35)'
  ctx.lineWidth = 0.8
  for (let i = 1; i < G; i++) {
    ctx.beginPath(); ctx.moveTo(i * s, 0); ctx.lineTo(i * s, W); ctx.stroke()
    ctx.beginPath(); ctx.moveTo(0, i * s); ctx.lineTo(W, i * s); ctx.stroke()
  }
}
function startRender() { if (!raf) raf = requestAnimationFrame(frame) }
function stopRender() { cancelAnimationFrame(raf); raf = 0 }

onMounted(async () => {
  await tf.ready()
  await load()
  buildCnn()
  embed()
  shown = target.slice()
  phase.value = 'embed'
  if (active.value) startRender()
})
onBeforeUnmount(() => {
  playing.value = false
  clearTimeout(timer)
  stopRender()
  cnn?.dispose()
  selaHead?.dispose?.()
  X?.dispose()
})
const STEPS = sela
  ? [
      { id: 'embed', text: 'Embed tiles with the CNN (random at first) → PCA' },
      { id: 'kmeans', text: 'Sinkhorn → self-labels with the target sizes' },
      { id: 'train', text: 'Train CNN + head on the self-labels' },
    ]
  : [
      { id: 'embed', text: 'Embed tiles with the CNN (random at first) → PCA' },
      { id: 'kmeans', text: 'k-means → pseudo-labels' },
      { id: 'train', text: 'Train the CNN on the pseudo-labels' },
    ]
</script>

<template>
  <div class="dcd">
    <div class="col">
      <div class="hd">Bonn, Sentinel-2 · 8×8 tiles</div>
      <canvas ref="mapEl" class="map" />
      <div class="cap">Contains modified Copernicus Sentinel data (2025)</div>
    </div>
    <div class="col">
      <div class="hd">CNN features → PCA (2 components)</div>
      <div class="plane-wrap">
        <canvas ref="planeEl" class="plane" />
        <div v-if="phase === 'loading'" class="overlay">loading…</div>
      </div>
    </div>
    <div class="col side">
      <div class="round">round <b>{{ round }}</b></div>
      <ol class="steps">
        <li v-for="(s, i) in STEPS" :key="s.id" :class="{ on: phase === s.id }"><span class="num">{{ i + 1 }}</span>{{ s.text }}</li>
      </ol>
      <div class="controls">
        <button class="btn" :disabled="busy || playing || phase === 'loading'" @click.stop="step">next ›</button>
        <button class="btn" :disabled="phase === 'loading'" @click.stop="togglePlay">{{ playing ? '❚❚ pause' : '▶ play' }}</button>
        <button class="btn" :disabled="busy || phase === 'loading'" @click.stop="reset">↺ random</button>
      </div>
      <div class="boxes">
        <span class="sz-l">cluster sizes<br><em v-if="sela">drag the target</em></span>
        <svg ref="boxEl" class="box-svg" :viewBox="`0 0 ${k * (BW + BGAP)} ${BHT + 26}`" :style="{ width: `${k * (BW + BGAP)}px` }" @pointermove="boxMove" @pointerup="boxUp" @pointercancel="boxUp" @click.stop>
          <g v-for="j in k" :key="j" :class="{ drag: sela }" @pointerdown.stop="boxDown(j - 1, $event)">
            <rect :x="(j - 1) * (BW + BGAP)" y="12" :width="BW" :height="BHT" rx="3" class="box" />
            <rect :x="(j - 1) * (BW + BGAP)" :y="12 + BHT - Math.min(sizes[j - 1] || 0, BIN_MAX) / BIN_MAX * BHT" :width="BW" :height="Math.min(sizes[j - 1] || 0, BIN_MAX) / BIN_MAX * BHT" rx="3" :style="{ fill: COLORS[j - 1], fillOpacity: 0.8 }" />
            <template v-if="sela">
              <line :x1="(j - 1) * (BW + BGAP) - 2" :x2="(j - 1) * (BW + BGAP) + BW + 2" :y1="12 + BHT - targets[j - 1] / BIN_MAX * BHT" :y2="12 + BHT - targets[j - 1] / BIN_MAX * BHT" class="tline" />
              <text :x="(j - 1) * (BW + BGAP) + BW / 2" y="9" text-anchor="middle" class="tnum">{{ Math.round(targets[j - 1]) }}</text>
            </template>
            <text :x="(j - 1) * (BW + BGAP) + BW / 2" :y="BHT + 24" text-anchor="middle" class="snum">{{ sizes[j - 1] ?? '' }}</text>
          </g>
        </svg>
        <button v-if="sela && !equalTargets" class="kbtn eq" title="equal sizes" @click.stop="targets = Array(k).fill(NT / k)">=</button>
      </div>
      <div class="kpick">
        <span>k =</span>
        <button v-for="n in [3, 4, 5, 6]" :key="n" class="kbtn" :class="{ on: k === n }" :disabled="busy" @click.stop="k = n">{{ n }}</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dcd { display: grid; grid-template-columns: 190px minmax(0, 1fr) 200px; gap: 16px; align-items: start; font-family: 'Exo 2', Arial, sans-serif; color: #1f2328; }
.col { display: flex; flex-direction: column; gap: 5px; }
.hd { font-size: 13px; font-weight: 600; white-space: nowrap; }
.map { width: 190px; height: 190px; border-radius: 6px; display: block; }
.cap { font-size: 9px; color: #6b7280; }
.plane-wrap { position: relative; height: 230px; border: 1px solid #d0d7de; border-radius: 6px; background: #fbfcfd; }
.plane { width: 100%; height: 100%; display: block; }
.overlay { position: absolute; inset: 0; display: grid; place-items: center; color: #4b5563; font-size: 13px; }
.side { gap: 7px; padding-top: 2px; }
.round { font-size: 13px; color: #42596d; }
.steps { margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 5px; }
.steps li { display: flex; gap: 7px; font-size: 11px; line-height: 1.3; color: #6b7280; padding: 3px 6px; border-radius: 6px; border: 1px solid transparent; }
.steps li.on { color: #123b65; background: #eaf3fb; border-color: #3d7fb8; font-weight: 600; }
.num { flex: 0 0 16px; height: 16px; border-radius: 50%; background: #d0d7de; color: #fff; font-size: 10px; font-weight: 700; display: grid; place-items: center; }
.steps li.on .num { background: #1f6fd1; }
.controls { display: flex; flex-wrap: nowrap; gap: 4px; }
.btn { white-space: nowrap; font-family: inherit; font-size: 11px; font-weight: 700; color: #00457c; background: #eaf3fb; border: 1.3px solid #3d7fb8; border-radius: 7px; padding: 3px 6px; cursor: pointer; }
.btn:disabled { opacity: .4; cursor: default; }
.boxes { display: flex; align-items: center; gap: 8px; }
.sz-l { font-size: 10px; color: #6b7280; width: 50px; line-height: 1.15; }
.sz-l em { font-style: normal; color: #9aa6b2; }
.box-svg { height: auto; display: block; touch-action: none; }
.box { fill: #f4f7fa; stroke: #9fb6cc; stroke-width: 1; }
.drag { cursor: ns-resize; }
.tline { stroke: #1f2328; stroke-width: 1.6; stroke-dasharray: 3 2; pointer-events: none; }
.tnum { font-size: 8.5px; font-weight: 700; fill: #1f2328; }
.snum { font-size: 9px; fill: #42596d; }
.kbtn.eq { width: 20px; height: 20px; font-size: 11px; }
.kpick { display: flex; align-items: center; gap: 4px; font-size: 12px; color: #42596d; }
.kbtn { width: 24px; height: 22px; font-family: inherit; font-size: 11.5px; font-weight: 700; color: #00457c; background: #fff; border: 1.3px solid #9fb6cc; border-radius: 5px; cursor: pointer; }
.kbtn.on { background: #1f6fd1; border-color: #1f6fd1; color: #fff; }
</style>

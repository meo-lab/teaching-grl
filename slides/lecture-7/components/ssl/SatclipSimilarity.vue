<script setup lang="ts">
// Interactive SatCLIP "mental map": click on land (globe or map) to colour every other land cell by its
// cosine similarity to that place. Data: microsoft/SatCLIP-ViT16-L40 location encoder evaluated on a
// 0.5° land grid, compressed to 48 dimensions (uncentred SVD of the unit-normalised embeddings, int8);
// see ../scripts/satclip/ for how the files are made. Oceans are masked with a 0.125° land mask.
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import meta from '../../assets/ssl/satclip/satclip-similarity.json'
import dataUrl from '../../assets/ssl/satclip/satclip-similarity.bin?url'

const W = meta.width, H = meta.height, N = meta.nLand, K = meta.dims, RES = meta.res
const FW = meta.fineWidth, FH = meta.fineHeight, FRES = meta.fineRes
const CLIP = 0.9 // colour scale saturates at ±0.9 cosine similarity

const canvas = ref<HTMLCanvasElement>()
const mode = ref<'globe' | 'map'>('globe')
const loading = ref(true)
const error = ref('')
const query = ref<{ lat: number, lon: number, idx: number, name?: string } | null>(null)
const hover = ref<{ x: number, y: number, lat: number, lon: number, sim: number | null } | null>(null)

let cellIdx: Int32Array // W*H -> land index or -1
let emb: Int8Array // N*K
let rgb: Uint8Array // N*3 (PCA colours)
let fine: Uint8Array // packed bits FW*FH
let sims: Float32Array | null = null
let colors: Uint8Array = new Uint8Array(0) // N*3 current colours

// globe view state
const S = 640 // canvas resolution (square, globe) – map uses 1280×640
let lam0 = 10 * Math.PI / 180
let phi0 = 18 * Math.PI / 180
let pre: { lat: Float32Array, dlon: Float32Array, inDisk: Uint8Array } | null = null
let auto = true
let raf = 0
let last = 0
let drag: { x: number, y: number, lam: number, phi: number, moved: boolean } | null = null

const PRESETS = [
  { name: 'Bonn', lat: 50.73, lon: 7.10 },
  { name: 'Sahara', lat: 23.0, lon: 10.0 },
  { name: 'Amazon', lat: -3.5, lon: -62.0 },
  { name: 'Himalaya', lat: 28.5, lon: 85.5 },
]

// diverging blue ↔ grey ↔ red
const STOPS: [number, number[]][] = [[-1, [16, 66, 129]], [-0.5, [85, 152, 231]], [0, [240, 239, 236]], [0.5, [236, 120, 108]], [1, [163, 33, 33]]]
function diverging(v: number) {
  const t = Math.max(-1, Math.min(1, v / CLIP))
  for (let i = 1; i < STOPS.length; i++) {
    if (t <= STOPS[i][0]) {
      const [a, ca] = STOPS[i - 1], [b, cb] = STOPS[i]; const f = (t - a) / (b - a)
      return [ca[0] + (cb[0] - ca[0]) * f, ca[1] + (cb[1] - ca[1]) * f, ca[2] + (cb[2] - ca[2]) * f]
    }
  }
  return STOPS[STOPS.length - 1][1]
}
const legendGradient = `linear-gradient(90deg, ${STOPS.map(([t, c]) => `rgb(${c.join(',')}) ${((t + 1) / 2) * 100}%`).join(', ')})`

function isFineLand(lat: number, lon: number) {
  let r = Math.floor((90 - lat) / FRES); let c = Math.floor((lon + 180) / FRES)
  if (r < 0) r = 0; if (r >= FH) r = FH - 1; c = ((c % FW) + FW) % FW
  const i = r * FW + c
  return (fine[i >> 3] >> (7 - (i & 7))) & 1
}
function cellAt(lat: number, lon: number) {
  let r = Math.floor((90 - lat) / RES); let c = Math.floor((lon + 180) / RES)
  if (r < 0) r = 0; if (r >= H) r = H - 1; c = ((c % W) + W) % W
  return cellIdx[r * W + c]
}
function nearestLand(lat: number, lon: number, radius = 3) {
  const r0 = Math.floor((90 - lat) / RES), c0 = Math.floor((lon + 180) / RES)
  let best = -1, bd = 1e9
  for (let dr = -radius; dr <= radius; dr++) for (let dc = -radius; dc <= radius; dc++) {
    const r = r0 + dr; if (r < 0 || r >= H) continue
    const c = (((c0 + dc) % W) + W) % W; const i = cellIdx[r * W + c]
    if (i >= 0 && dr * dr + dc * dc < bd) { bd = dr * dr + dc * dc; best = i }
  }
  return best
}

function setColors() {
  if (!sims) { colors = rgb; return }
  colors = new Uint8Array(N * 3)
  for (let i = 0; i < N; i++) { const c = diverging(sims[i]); colors[3 * i] = c[0]; colors[3 * i + 1] = c[1]; colors[3 * i + 2] = c[2] }
}

function computeSims(q: number) {
  const out = new Float32Array(N); const qo = q * K; const s = 1 / (127 * 127)
  for (let i = 0; i < N; i++) {
    let d = 0; const o = i * K
    for (let k = 0; k < K; k++) d += emb[o + k] * emb[qo + k]
    out[i] = d * s
  }
  return out
}

function select(lat: number, lon: number, name?: string) {
  let idx = cellAt(lat, lon)
  if (idx < 0) idx = nearestLand(lat, lon)
  if (idx < 0) return
  query.value = { lat, lon, idx, name }
  sims = computeSims(idx)
  setColors()
  auto = false
  if (mode.value === 'globe') { lam0 = lon * Math.PI / 180; phi0 = Math.max(-60, Math.min(60, lat)) * Math.PI / 180; pre = null }
  draw()
}
function reset() { query.value = null; sims = null; setColors(); auto = true; draw() }

// ---------- rendering ----------
function precompute() {
  const n = S * S, lat = new Float32Array(n), dlon = new Float32Array(n), inDisk = new Uint8Array(n)
  const sp = Math.sin(phi0), cp = Math.cos(phi0), R = 0.97
  for (let py = 0; py < S; py++) for (let px = 0; px < S; px++) {
    const x = ((px + 0.5) / S * 2 - 1) / R, y = (1 - (py + 0.5) / S * 2) / R, r2 = x * x + y * y, i = py * S + px
    if (r2 > 1) continue
    const z = Math.sqrt(1 - r2)
    inDisk[i] = 1
    lat[i] = Math.asin(z * sp + y * cp) * 180 / Math.PI
    dlon[i] = Math.atan2(x, z * cp - y * sp)
  }
  pre = { lat, dlon, inDisk }
}

function paintPixel(d: Uint8ClampedArray, o: number, lat: number, lon: number, landBuf: Uint8Array, i: number) {
  if (!isFineLand(lat, lon)) { d[o] = 255; d[o + 1] = 255; d[o + 2] = 255; d[o + 3] = 255; return }
  landBuf[i] = 1
  let idx = cellAt(lat, lon)
  if (idx < 0) idx = nearestLand(lat, lon, 1)
  if (idx < 0) { d[o] = 215; d[o + 1] = 215; d[o + 2] = 215 }
  else { d[o] = colors[3 * idx]; d[o + 1] = colors[3 * idx + 1]; d[o + 2] = colors[3 * idx + 2] }
  d[o + 3] = 255
}
function coastlines(d: Uint8ClampedArray, landBuf: Uint8Array, w: number, h: number) {
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) {
    const i = y * w + x
    if (landBuf[i] && (!landBuf[i - 1] || !landBuf[i + 1] || !landBuf[i - w] || !landBuf[i + w])) {
      const o = i * 4; d[o] = d[o] * 0.25 + 10; d[o + 1] = d[o + 1] * 0.25 + 10; d[o + 2] = d[o + 2] * 0.25 + 10
    }
  }
}

function draw() {
  const c = canvas.value; if (!c || loading.value) return
  const ctx = c.getContext('2d')!
  if (mode.value === 'globe') {
    if (c.width !== S) { c.width = S; c.height = S }
    if (!pre) precompute()
    const img = ctx.createImageData(S, S), d = img.data, landBuf = new Uint8Array(S * S)
    const deg = 180 / Math.PI
    for (let i = 0; i < S * S; i++) {
      if (!pre!.inDisk[i]) continue
      let lon = (lam0 + pre!.dlon[i]) * deg; lon = ((lon + 540) % 360) - 180
      paintPixel(d, i * 4, pre!.lat[i], lon, landBuf, i)
    }
    coastlines(d, landBuf, S, S)
    ctx.putImageData(img, 0, 0)
    ctx.beginPath(); ctx.arc(S / 2, S / 2, S / 2 * 0.97, 0, Math.PI * 2); ctx.lineWidth = 2; ctx.strokeStyle = '#222'; ctx.stroke()
    if (query.value) drawMarkerGlobe(ctx, query.value.lat, query.value.lon)
  }
  else {
    const MW = 1280, MH = 640
    if (c.width !== MW) { c.width = MW; c.height = MH }
    const img = ctx.createImageData(MW, MH), d = img.data, landBuf = new Uint8Array(MW * MH)
    for (let py = 0; py < MH; py++) {
      const lat = 90 - (py + 0.5) / MH * 180
      for (let px = 0; px < MW; px++) paintPixel(d, (py * MW + px) * 4, lat, (px + 0.5) / MW * 360 - 180, landBuf, py * MW + px)
    }
    coastlines(d, landBuf, MW, MH)
    ctx.putImageData(img, 0, 0)
    if (query.value) { const x = (query.value.lon + 180) / 360 * MW, y = (90 - query.value.lat) / 180 * MH; drawPin(ctx, x, y, 1.6) }
  }
}
function drawPin(ctx: CanvasRenderingContext2D, x: number, y: number, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(-9, -12, -9, -22, 0, -24); ctx.bezierCurveTo(9, -22, 9, -12, 0, 0)
  ctx.fillStyle = '#ff7900'; ctx.strokeStyle = '#fff'; ctx.lineWidth = 2.5; ctx.fill(); ctx.stroke()
  ctx.beginPath(); ctx.arc(0, -16, 3.5, 0, Math.PI * 2); ctx.fillStyle = '#fff'; ctx.fill(); ctx.restore()
}
function project(lat: number, lon: number) { // orthographic, returns canvas px or null if on far side
  const p = lat * Math.PI / 180, l = lon * Math.PI / 180 - lam0
  const cosc = Math.sin(phi0) * Math.sin(p) + Math.cos(phi0) * Math.cos(p) * Math.cos(l)
  if (cosc < 0) return null
  const x = Math.cos(p) * Math.sin(l), y = Math.cos(phi0) * Math.sin(p) - Math.sin(phi0) * Math.cos(p) * Math.cos(l)
  const R = S / 2 * 0.97
  return { x: S / 2 + x * R, y: S / 2 - y * R }
}
function drawMarkerGlobe(ctx: CanvasRenderingContext2D, lat: number, lon: number) { const p = project(lat, lon); if (p) drawPin(ctx, p.x, p.y, 1.4) }

function toLatLon(e: MouseEvent) {
  const c = canvas.value!; const r = c.getBoundingClientRect()
  const px = (e.clientX - r.left) / r.width * c.width, py = (e.clientY - r.top) / r.height * c.height
  if (mode.value === 'map') return { lat: 90 - py / c.height * 180, lon: px / c.width * 360 - 180 }
  const R = 0.97, x = (px / S * 2 - 1) / R, y = (1 - py / S * 2) / R, r2 = x * x + y * y
  if (r2 > 1) return null
  const z = Math.sqrt(1 - r2)
  const lat = Math.asin(z * Math.sin(phi0) + y * Math.cos(phi0)) * 180 / Math.PI
  let lon = (lam0 + Math.atan2(x, z * Math.cos(phi0) - y * Math.sin(phi0))) * 180 / Math.PI
  lon = ((lon + 540) % 360) - 180
  return { lat, lon }
}

function onDown(e: PointerEvent) {
  if (mode.value !== 'globe') return
  drag = { x: e.clientX, y: e.clientY, lam: lam0, phi: phi0, moved: false }
  ;(e.target as HTMLElement).setPointerCapture(e.pointerId)
}
function onMove(e: PointerEvent) {
  const ll = toLatLon(e)
  const r = canvas.value!.getBoundingClientRect()
  if (ll) {
    let sim: number | null = null
    if (isFineLand(ll.lat, ll.lon)) { let i = cellAt(ll.lat, ll.lon); if (i < 0) i = nearestLand(ll.lat, ll.lon, 1); if (sims && i >= 0) sim = sims[i]; if (i < 0) sim = null }
    hover.value = isFineLand(ll.lat, ll.lon) ? { x: e.clientX - r.left, y: e.clientY - r.top, lat: ll.lat, lon: ll.lon, sim } : null
  }
  else hover.value = null
  if (!drag) return
  const scale = Math.PI / r.width
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y
  if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true
  if (!drag.moved) return
  auto = false
  lam0 = drag.lam - dx * scale
  phi0 = Math.max(-1.2, Math.min(1.2, drag.phi + dy * scale))
  pre = null
  draw()
}
function onUp(e: PointerEvent) {
  const wasDrag = drag?.moved
  drag = null
  if (wasDrag) return
  const ll = toLatLon(e); if (!ll) return
  if (!isFineLand(ll.lat, ll.lon) && nearestLand(ll.lat, ll.lon, 1) < 0) return
  select(ll.lat, ll.lon)
}

function loop(t: number) {
  if (auto && mode.value === 'globe' && !loading.value && t - last > 50) {
    lam0 -= 0.35 * Math.PI / 180 // slow west → east rotation
    last = t
    draw()
  }
  raf = requestAnimationFrame(loop)
}

watch(mode, () => { pre = null; hover.value = null; requestAnimationFrame(draw) })

onMounted(async () => {
  try {
    const buf = new Uint8Array(await (await fetch(dataUrl)).arrayBuffer())
    let o = 0
    const coarse = buf.subarray(o, o + W * H); o += W * H
    emb = new Int8Array(buf.buffer, buf.byteOffset + o, N * K); o += N * K
    rgb = buf.slice(o, o + N * 3); o += N * 3
    fine = buf.subarray(o)
    cellIdx = new Int32Array(W * H).fill(-1)
    let n = 0
    for (let i = 0; i < W * H; i++) if (coarse[i]) cellIdx[i] = n++
    colors = rgb
    loading.value = false
    requestAnimationFrame(draw)
  }
  catch (e: any) { error.value = String(e?.message ?? e) }
  raf = requestAnimationFrame(loop)
})
onBeforeUnmount(() => cancelAnimationFrame(raf))

const fmt = (lat: number, lon: number) => `${Math.abs(lat).toFixed(1)}° ${lat >= 0 ? 'N' : 'S'}, ${Math.abs(lon).toFixed(1)}° ${lon >= 0 ? 'E' : 'W'}`
</script>

<template>
  <div class="scs">
    <div class="scs-view" :class="`is-${mode}`">
      <canvas ref="canvas" class="scs-canvas" @pointerdown="onDown" @pointermove="onMove" @pointerup="onUp" @pointerleave="hover = null" />
      <div v-if="loading" class="scs-loading">{{ error || 'Loading SatCLIP embeddings …' }}</div>
      <div v-if="hover" class="scs-tip" :style="{ left: `${hover.x + 12}px`, top: `${hover.y + 12}px` }">
        {{ fmt(hover.lat, hover.lon) }}<template v-if="hover.sim !== null"><br><strong>similarity {{ hover.sim.toFixed(2) }}</strong></template>
      </div>
    </div>
    <div class="scs-side">
      <div class="scs-toggle">
        <button :class="{ on: mode === 'globe' }" @click="mode = 'globe'">Globe</button>
        <button :class="{ on: mode === 'map' }" @click="mode = 'map'">Map</button>
      </div>
      <p class="scs-help">{{ query ? 'Similarity to the selected place:' : 'Click any land area – or pick a place:' }}</p>
      <div class="scs-presets">
        <button v-for="p in PRESETS" :key="p.name" :class="{ on: query?.name === p.name }" @click="select(p.lat, p.lon, p.name)">{{ p.name }}</button>
      </div>
      <template v-if="query">
        <div class="scs-sel">📍 {{ query.name ?? fmt(query.lat, query.lon) }}</div>
        <div class="scs-legend">
          <div class="scs-bar" :style="{ background: legendGradient }" />
          <div class="scs-ticks"><span>≤ −0.9</span><span>0</span><span>≥ 0.9</span></div>
          <div class="scs-ticks scs-words"><span>dissimilar</span><span>similar</span></div>
        </div>
        <button class="scs-reset" @click="reset">Show PCA colours</button>
      </template>
      <p v-else class="scs-note">Colours: the first three principal components of the embeddings – similar colours, similar places.</p>
      <p class="scs-note scs-hint">{{ mode === 'globe' ? 'Drag to rotate · hover for values' : 'Hover for values' }}</p>
    </div>
  </div>
</template>

<style scoped>
.scs { position: absolute; left: 50px; right: 40px; top: 130px; bottom: 66px; display: flex; gap: 24px; align-items: center; }
.scs-view { position: relative; flex: 1 1 auto; height: 100%; display: flex; align-items: center; justify-content: center; }
.scs-canvas { display: block; cursor: crosshair; touch-action: none; }
.is-globe .scs-canvas { height: 100%; max-height: 330px; aspect-ratio: 1; cursor: grab; }
.is-map .scs-canvas { width: 100%; max-height: 100%; aspect-ratio: 2; border: 1px solid #ddd; border-radius: 6px; }
.scs-loading { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; color: var(--bonn-muted, #666); font-size: .8rem; }
.scs-tip { position: absolute; z-index: 5; pointer-events: none; padding: 4px 8px; border-radius: 6px; background: rgba(0,0,0,.78); color: #fff; font-size: .58rem; line-height: 1.35; white-space: nowrap; }
.scs-side { flex: 0 0 220px; display: flex; flex-direction: column; gap: 10px; font-size: .72rem; color: var(--bonn-text, #333); }
.scs-toggle { display: flex; border: 1.5px solid var(--bonn-blue, #00457c); border-radius: 8px; overflow: hidden; }
.scs-toggle button { flex: 1; padding: 5px 0; background: #fff; color: var(--bonn-blue, #00457c); font-weight: 700; font-size: .72rem; border: 0; cursor: pointer; }
.scs-toggle button.on { background: var(--bonn-blue, #00457c); color: #fff; }
.scs-help { margin: 4px 0 0; font-weight: 700; }
.scs-presets { display: flex; flex-wrap: wrap; gap: 6px; }
.scs-presets button { padding: 3px 10px; border-radius: 12px; border: 1px solid #c8d3dd; background: #f3f6f9; color: var(--bonn-text, #333); font-size: .68rem; cursor: pointer; }
.scs-presets button.on, .scs-presets button:hover { background: #ff7900; border-color: #ff7900; color: #fff; }
.scs-sel { font-weight: 700; color: var(--bonn-blue, #00457c); font-size: .8rem; }
.scs-bar { height: 12px; border-radius: 3px; }
.scs-ticks { display: flex; justify-content: space-between; font-size: .58rem; color: var(--bonn-muted, #666); margin-top: 2px; font-variant-numeric: tabular-nums; }
.scs-words { font-weight: 700; color: var(--bonn-text, #333); }
.scs-reset { align-self: flex-start; padding: 3px 10px; border-radius: 6px; border: 1px solid #c8d3dd; background: #fff; font-size: .62rem; cursor: pointer; }
.scs-note { margin: 0; font-size: .62rem; line-height: 1.4; color: var(--bonn-muted, #666); }
.scs-hint { font-style: italic; }
</style>

<!--
A complete, fully drawn CNN for MNIST (1340 parameters): every kernel, every activation map and every linear weight.
  input 28x28 → conv 1 (6 kernels 3x3) + ReLU → max pool 2 → conv 2 (8 x 6 kernels) + ReLU → max pool 2
  → conv 3 (10 x 8 kernels) + ReLU → global average pool (10) → linear 10→10 (lines: orange +, blue −;
  width ∝ |w|, opacity ∝ contribution |w·f| for the current input) → softmax
In conv 2/3 each row is one output channel; its columns are the kernels applied to the numbered maps of the previous layer.
Probabilities are shown as colour intensity of the digit circles. Shift the digit (arrows / sweep): the activation maps
move along (equivariance), the pooled values and the prediction stay (invariance).
Model: lib/tinyCnn.ts (scripts/train-mnist-tiny-cnn.py, ~95 % test accuracy, trained without shift augmentation).
-->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { C1, C2, C3, c1W, c2W, c3W, fcW, M, N, Q, SAMPLES, tinyForward } from '../../lib/tinyCnn'
import { sampleBits, useShiftableDigit } from '../../lib/useShiftableDigit'

// ---- layout (SVG user units) ----
const CELL = 6
const GX = 0
const GY = 40
const GS = CELL * N // 168
const H = 336 // height of the network columns
const P1 = H / C1 // conv-1 row pitch (56)
const P2 = H / C2 // conv-2 row pitch (42)
const P3 = H / C3 // conv-3 row pitch (33.6)
const K1X = 192
const K1C = 8 // conv-1 kernel cell
const A1X = 224
const A1S = 44 // conv-1 activation map size
const KC = 3.2 // conv-2/3 kernel cell
const KP = 12 // conv-2/3 kernel column pitch
const K2X = 296
const A2X = K2X + C1 * KP + 4
const A2S = 28
const K3X = A2X + A2S + 28
const A3X = K3X + C2 * KP + 4
const A3S = 22
const GAPX = A3X + A3S + 8
const LX0 = GAPX + 44 // linear lines start
const DX = 772 // digit circles
const digitY = (k: number) => GY + (k + 0.5) * H / 10

// ---- state + model ----
const svg = ref<SVGSVGElement>()
const { dx, dy, img, empty, sweeping, move, center, clear, loadSample, sweep, down, pmove, up }
  = useShiftableDigit(svg, { x: GX, y: GY, cell: CELL }, SAMPLES)
const out = computed(() => tinyForward(img.value))
const pred = computed(() => out.value.p.indexOf(Math.max(...out.value.p)))

// fixed colour scales: per-channel maxima over the sample digits
const calib = (() => {
  const m1 = new Float32Array(C1)
  const m2 = new Float32Array(C2)
  const m3 = new Float32Array(C3)
  const mg = new Float32Array(C3)
  for (let k = 0; k < SAMPLES.length; k++) {
    const o = tinyForward(sampleBits(k, SAMPLES))
    for (let c = 0; c < C1; c++) for (let i = 0; i < N * N; i++) m1[c] = Math.max(m1[c], o.a1[c * N * N + i])
    for (let c = 0; c < C2; c++) for (let i = 0; i < M * M; i++) m2[c] = Math.max(m2[c], o.a2[c * M * M + i])
    for (let c = 0; c < C3; c++) {
      for (let i = 0; i < Q * Q; i++) m3[c] = Math.max(m3[c], o.a3[c * Q * Q + i])
      mg[c] = Math.max(mg[c], o.gap[c])
    }
  }
  return { m1, m2, m3, mg }
})()

function mapUrl(a: Float32Array, ch: number, size: number, max: number) {
  const cv = document.createElement('canvas')
  cv.width = size
  cv.height = size
  const ctx = cv.getContext('2d')!
  const im = ctx.createImageData(size, size)
  for (let i = 0; i < size * size; i++) {
    const t = Math.min(1, a[ch * size * size + i] / (max || 1))
    im.data.set([255, 255 - 134 * t, 255 - 255 * t, 255], i * 4)
  }
  ctx.putImageData(im, 0, 0)
  return cv.toDataURL()
}
const a1Urls = computed(() => Array.from({ length: C1 }, (_, c) => mapUrl(out.value.a1, c, N, calib.m1[c])))
const a2Urls = computed(() => Array.from({ length: C2 }, (_, c) => mapUrl(out.value.a2, c, M, calib.m2[c])))
const a3Urls = computed(() => Array.from({ length: C3 }, (_, c) => mapUrl(out.value.a3, c, Q, calib.m3[c])))

// diverging colours for weights: blue (−) / white / orange (+)
function wColor(w: number, max: number) {
  const t = Math.min(1, Math.abs(w) / max)
  const [r, g, b] = w >= 0 ? [255, 121, 0] : [0, 69, 124]
  const mix = (c: number) => Math.round(255 + (c - 255) * t)
  return `rgb(${mix(r)}, ${mix(g)}, ${mix(b)})`
}
// colour scale per layer: 95th percentile of |w| (a few large weights would otherwise wash out the rest)
const p95 = (a: Float32Array) => Array.from(a, Math.abs).sort((x, y) => x - y)[Math.floor(a.length * 0.95)]
const w1Max = p95(c1W)
const w2Max = p95(c2W)
const w3Max = p95(c3W)
const fcMax = Math.max(...Array.from(fcW, Math.abs))

// linear layer: 100 lines; width ∝ |w|, opacity ∝ |w·f| for the current input
const lines = computed(() => {
  const g = out.value.gap
  const contrib = Array.from({ length: 10 * C3 }, (_, i) => Math.abs(fcW[i] * g[i % C3]))
  const cMax = Math.max(1e-6, ...contrib)
  return Array.from({ length: 10 * C3 }, (_, i) => {
    const k = Math.floor(i / C3)
    const o = i % C3
    return {
      key: i,
      y1: GY + (o + 0.5) * P3,
      y2: digitY(k),
      color: fcW[i] >= 0 ? '#ff7900' : '#00457c',
      width: 0.3 + 2.4 * Math.abs(fcW[i]) / fcMax,
      opacity: empty.value ? 0.12 : 0.06 + 0.94 * contrib[i] / cMax,
    }
  })
})

// probability → colour intensity of the digit circle
function pFill(p: number) {
  const t = Math.min(1, p)
  return `rgb(${Math.round(255 + (44 - 255) * t)}, ${Math.round(255 + (160 - 255) * t)}, ${Math.round(255 + (44 - 255) * t)})`
}
const pct = (p: number) => (p >= 0.995 ? '>99%' : p < 0.005 ? '<1%' : `${Math.round(p * 100)}%`)

const buttons = computed(() => [
  { x: 0, y: GY + GS + 8, w: 38, label: '←', fn: () => move(-1, 0) },
  { x: 43, y: GY + GS + 8, w: 38, label: '→', fn: () => move(1, 0) },
  { x: 86, y: GY + GS + 8, w: 38, label: '↑', fn: () => move(0, -1) },
  { x: 129, y: GY + GS + 8, w: 39, label: '↓', fn: () => move(0, 1) },
  { x: 0, y: GY + GS + 34, w: 54, label: 'center', fn: center },
  { x: 59, y: GY + GS + 34, w: 54, label: sweeping.value ? '■ stop' : '▶ sweep', fn: sweep, accent: true },
  { x: 118, y: GY + GS + 34, w: 50, label: 'clear', fn: clear },
  { x: 0, y: GY + GS + 60, w: 168, label: 'MNIST sample', fn: loadSample },
])
</script>

<template>
  <svg ref="svg" class="tiny-cnn" viewBox="0 0 900 380" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="A complete small CNN: all kernels, activation maps and linear weights for a drawn digit">
    <!-- ===== headers ===== -->
    <text :x="GX" y="12" class="ttl">input</text>
    <text :x="GX + GS" y="12" class="sub" text-anchor="end">shift ({{ dx >= 0 ? '+' : '' }}{{ dx }}, {{ dy >= 0 ? '+' : '' }}{{ dy }})</text>
    <text :x="GX" y="26" class="sub">draw a digit · right-click erases</text>
    <text :x="K1X" y="12" class="ttl">conv 1</text>
    <text :x="K1X" y="26" class="sub">6 kernels, ReLU</text>
    <text :x="K2X" y="12" class="ttl">conv 2</text>
    <text :x="K2X" y="26" class="sub">8 × 6 kernels</text>
    <text :x="K3X" y="12" class="ttl">conv 3</text>
    <text :x="K3X" y="26" class="sub">10 × 8 kernels</text>
    <text :x="GAPX" y="12" class="ttl">avg</text>
    <text :x="GAPX" y="26" class="sub">global</text>
    <text :x="(LX0 + DX) / 2" y="12" class="ttl" text-anchor="middle">linear</text>
    <text :x="(LX0 + DX) / 2" y="26" class="sub" text-anchor="middle"><tspan fill="#b35500">+</tspan> / <tspan fill="#00457c">−</tspan> · bright = used</text>
    <text :x="DX + 22" y="12" class="ttl" text-anchor="middle">softmax</text>

    <!-- ===== input ===== -->
    <rect
      v-for="(v, i) in img" :key="i"
      :x="GX + (i % N) * CELL" :y="GY + Math.floor(i / N) * CELL" :width="CELL" :height="CELL"
      :fill="v ? '#111' : '#fff'" stroke="#eef0f2" stroke-width="0.3"
    />
    <rect
      :x="GX" :y="GY" :width="GS" :height="GS" fill="transparent" stroke="#9aa3ab" stroke-width="1"
      style="cursor:crosshair;touch-action:none"
      @pointerdown="down" @pointermove="pmove" @pointerup="up" @pointercancel="up" @contextmenu.prevent
    />
    <g v-for="b in buttons" :key="b.label" class="btn" :class="{ accent: b.accent }" @click="b.fn">
      <rect :x="b.x" :y="b.y" :width="b.w" height="21" rx="5" />
      <text :x="b.x + b.w / 2" :y="b.y + 14.5" text-anchor="middle">{{ b.label }}</text>
    </g>
    <path :d="`M${GX + GS + 3} ${GY + GS / 2} L${K1X - 13} ${GY + GS / 2}`" stroke="#a6a6a6" stroke-width="2" marker-end="url(#tc-arrow)" />

    <!-- ===== conv 1: 6 kernels + activation maps ===== -->
    <g v-for="c in C1" :key="`c1${c}`">
      <text :x="K1X - 4" :y="GY + (c - 0.5) * P1 + 3" class="idx" text-anchor="end">{{ c }}</text>
      <rect
        v-for="j in 9" :key="j"
        :x="K1X + ((j - 1) % 3) * K1C" :y="GY + (c - 0.5) * P1 - 1.5 * K1C + Math.floor((j - 1) / 3) * K1C" :width="K1C" :height="K1C"
        :fill="wColor(c1W[(c - 1) * 9 + j - 1], w1Max)" stroke="#9aa3ab" stroke-width="0.4"
      />
      <rect :x="K1X" :y="GY + (c - 0.5) * P1 - 1.5 * K1C" :width="3 * K1C" :height="3 * K1C" fill="none" stroke="#5f6368" stroke-width="0.8" />
      <image :href="a1Urls[c - 1]" :x="A1X" :y="GY + (c - 0.5) * P1 - A1S / 2" :width="A1S" :height="A1S" preserveAspectRatio="none" style="image-rendering: pixelated" />
      <rect :x="A1X" :y="GY + (c - 0.5) * P1 - A1S / 2" :width="A1S" :height="A1S" fill="none" stroke="#c9ced3" />
    </g>
    <path :d="`M${A1X + A1S + 4} ${GY + H / 2} L${K2X - 6} ${GY + H / 2}`" stroke="#a6a6a6" stroke-width="2" marker-end="url(#tc-arrow)" />
    <text :x="(A1X + A1S + K2X) / 2" :y="GY + H / 2 - 6" class="idx" text-anchor="middle">pool</text>

    <!-- ===== conv 2: 8 rows × 6 kernels + activation maps ===== -->
    <text v-for="c in C1" :key="`h2${c}`" :x="K2X + (c - 1) * KP + 1.5 * KC" :y="GY - 2" class="idx" text-anchor="middle">{{ c }}</text>
    <g v-for="o in C2" :key="`c2${o}`">
      <g v-for="c in C1" :key="`k2${o}-${c}`">
        <rect
          v-for="j in 9" :key="j"
          :x="K2X + (c - 1) * KP + ((j - 1) % 3) * KC" :y="GY + (o - 0.5) * P2 - 1.5 * KC + Math.floor((j - 1) / 3) * KC" :width="KC" :height="KC"
          :fill="wColor(c2W[((o - 1) * C1 + c - 1) * 9 + j - 1], w2Max)"
        />
      </g>
      <image :href="a2Urls[o - 1]" :x="A2X" :y="GY + (o - 0.5) * P2 - A2S / 2" :width="A2S" :height="A2S" preserveAspectRatio="none" style="image-rendering: pixelated" />
      <rect :x="A2X" :y="GY + (o - 0.5) * P2 - A2S / 2" :width="A2S" :height="A2S" fill="none" stroke="#c9ced3" stroke-width="0.6" />
      <text :x="A2X + A2S + 3" :y="GY + (o - 0.5) * P2 + 3" class="idx">{{ o }}</text>
    </g>
    <path :d="`M${A2X + A2S + 12} ${GY + H / 2} L${K3X - 4} ${GY + H / 2}`" stroke="#a6a6a6" stroke-width="2" marker-end="url(#tc-arrow)" />
    <text :x="(A2X + A2S + 12 + K3X) / 2" :y="GY + H / 2 - 6" class="idx" text-anchor="middle">pool</text>

    <!-- ===== conv 3: 10 rows × 8 kernels + activation maps + global average ===== -->
    <text v-for="c in C2" :key="`h3${c}`" :x="K3X + (c - 1) * KP + 1.5 * KC" :y="GY - 2" class="idx" text-anchor="middle">{{ c }}</text>
    <g v-for="o in C3" :key="`c3${o}`">
      <g v-for="c in C2" :key="`k3${o}-${c}`">
        <rect
          v-for="j in 9" :key="j"
          :x="K3X + (c - 1) * KP + ((j - 1) % 3) * KC" :y="GY + (o - 0.5) * P3 - 1.5 * KC + Math.floor((j - 1) / 3) * KC" :width="KC" :height="KC"
          :fill="wColor(c3W[((o - 1) * C2 + c - 1) * 9 + j - 1], w3Max)"
        />
      </g>
      <image :href="a3Urls[o - 1]" :x="A3X" :y="GY + (o - 0.5) * P3 - A3S / 2" :width="A3S" :height="A3S" preserveAspectRatio="none" style="image-rendering: pixelated" />
      <rect :x="A3X" :y="GY + (o - 0.5) * P3 - A3S / 2" :width="A3S" :height="A3S" fill="none" stroke="#c9ced3" stroke-width="0.6" />
      <rect
        :x="GAPX" :y="GY + (o - 0.5) * P3 - 7" width="14" height="14" stroke="#9aa3ab" stroke-width="0.6"
        :fill="`rgb(255, ${Math.round(255 - 134 * Math.min(1, out.gap[o - 1] / (calib.mg[o - 1] || 1)))}, ${Math.round(255 - 255 * Math.min(1, out.gap[o - 1] / (calib.mg[o - 1] || 1)))})`"
      />
      <text :x="GAPX + 17" :y="GY + (o - 0.5) * P3 + 3" class="num">{{ out.gap[o - 1].toFixed(2) }}</text>
    </g>

    <!-- ===== linear layer ===== -->
    <line
      v-for="l in lines" :key="l.key" :x1="LX0" :y1="l.y1" :x2="DX - 15" :y2="l.y2"
      :stroke="l.color" :stroke-width="l.width" :style="{ strokeOpacity: l.opacity }"
    />

    <!-- ===== softmax outputs: probability as colour intensity ===== -->
    <g v-for="k in 10" :key="`d${k}`">
      <circle
        :cx="DX" :cy="digitY(k - 1)" r="14" :fill="empty ? '#fff' : pFill(out.p[k - 1])"
        :stroke="!empty && k - 1 === pred ? '#1e7a1e' : '#9aa3ab'" :stroke-width="!empty && k - 1 === pred ? 2.5 : 1"
      />
      <text :x="DX" :y="digitY(k - 1) + 5" text-anchor="middle" class="digit" :fill="!empty && out.p[k - 1] > 0.5 ? '#fff' : '#1f2328'">{{ k - 1 }}</text>
      <text v-if="!empty" :x="DX + 20" :y="digitY(k - 1) + 4" class="pct" :font-weight="k - 1 === pred ? 700 : 400">{{ pct(out.p[k - 1]) }}</text>
    </g>

    <defs>
      <marker id="tc-arrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto">
        <path d="M0 0 L10 5 L0 10 Z" fill="#a6a6a6" />
      </marker>
    </defs>
  </svg>
</template>

<style scoped>
.tiny-cnn { width: 100%; height: auto; user-select: none; }
.ttl { font-size: 14px; font-weight: 700; fill: #00457c; }
.sub { font-size: 10.5px; font-weight: 400; fill: #5f6368; }
.idx { font-size: 9px; fill: #8a9096; }
.num { font-size: 8.5px; fill: #5f6368; font-family: ui-monospace, Menlo, monospace; }
.digit { font-size: 13px; font-weight: 700; }
.pct { font-size: 10.5px; fill: #1f2328; }
.btn { cursor: pointer; }
.btn rect { fill: #e8f0f8; stroke: #00457c; stroke-width: 1; }
.btn text { font-size: 11px; font-weight: 600; fill: #00457c; }
.btn:hover rect { fill: #d3e2f1; }
.btn.accent rect { fill: #fff1e5; stroke: #b35500; }
.btn.accent text { fill: #b35500; }
</style>

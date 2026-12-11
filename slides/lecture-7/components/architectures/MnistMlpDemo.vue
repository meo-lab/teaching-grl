<!--
Interactive MNIST MLP: draw a binary 28x28 digit, see it flattened into x ∈ {0,1}^784,
pass through a real pre-trained MLP (784 → 128 ReLU → 10 softmax), read the class probabilities.
Shift the digit (arrows / sweep): different entries of x light up and the prediction breaks after a few pixels.
Model: the MLP from lib/mnistCnn.ts (scripts/train-mnist-cnn.py), trained WITHOUT shift augmentation like the CNN demo.
Drawing/shifting: lib/useShiftableDigit.ts.
-->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { mlpForward, softmax } from '../../lib/mnistCnn'
import { useShiftableDigit } from '../../lib/useShiftableDigit'

const N = 28
const D = N * N
const C = 10

// ---- geometry (SVG user units) -----------------------------------------
const VB_W = 900
const VB_H = 372
const CELL = 9
const GX = 0
const GY = 46
const GS = CELL * N // 252

const VX = 318
const VW = 16
const VY = 14
const VH = 344
const vy = (i: number) => VY + (i / D) * VH
const VSTEP = VH / D

const HX = 500
const SHOWN = 12 // hidden units drawn (of 128)
const hiddenY = Array.from({ length: SHOWN }, (_, k) => {
  const top = 30
  const bot = 342
  const gap = 26 // room for the ⋮ in the middle
  const half = SHOWN / 2
  const span = (bot - top - gap) / (SHOWN - 1)
  return top + k * span + (k >= half ? gap : 0)
})
const OX = 660
const outY = Array.from({ length: C }, (_, k) => 36 + k * 33)
const BX = 690
const BW = 150

const hidMax = computed(() => Math.max(1e-6, ...out.value.h))
const vecTaps = Array.from({ length: 14 }, (_, k) => VY + 8 + k * ((VH - 16) / 13))

// ---- state + model -------------------------------------------------------
const svg = ref<SVGSVGElement>()
const { dx, dy, hover, img, empty, sweeping, move, center, clear, loadSample, sweep, down, pmove, up, leave }
  = useShiftableDigit(svg, { x: GX, y: GY, cell: CELL })
const out = computed(() => {
  const { h, logits } = mlpForward(img.value)
  return { h, p: softmax(logits) }
})
const pred = computed(() => out.value.p.indexOf(Math.max(...out.value.p)))

const buttons = computed(() => [
  { x: 0, y: GY + GS + 10, w: 36, label: '←', fn: () => move(-1, 0) },
  { x: 41, y: GY + GS + 10, w: 36, label: '→', fn: () => move(1, 0) },
  { x: 82, y: GY + GS + 10, w: 36, label: '↑', fn: () => move(0, -1) },
  { x: 123, y: GY + GS + 10, w: 36, label: '↓', fn: () => move(0, 1) },
  { x: 166, y: GY + GS + 10, w: 86, label: 'center', fn: center },
  { x: 0, y: GY + GS + 38, w: 86, label: sweeping.value ? '■ stop' : '▶ sweep', fn: sweep, accent: true },
  { x: 92, y: GY + GS + 38, w: 96, label: 'MNIST sample', fn: loadSample },
  { x: 194, y: GY + GS + 38, w: 58, label: 'clear', fn: clear },
])

const fmt = (p: number) => p >= 0.995 ? '>99%' : p < 0.005 ? '<1%' : `${Math.round(p * 100)}%`
const BLUE = '#00457c'
const ORANGE = '#ff7900'
const GREEN = '#2ca02c'
</script>

<template>
  <svg
    ref="svg" class="mnist-mlp" :viewBox="`0 0 ${VB_W} ${VB_H}`" xmlns="http://www.w3.org/2000/svg"
    role="img" aria-label="Interactive MNIST multilayer perceptron: draw a digit, see the flattened vector and class probabilities"
  >
    <!-- ===== 28x28 image ===== -->
    <text :x="GX" y="20" class="ttl">28 × 28 image</text>
    <text :x="GX + GS" y="20" class="sub" text-anchor="end">shift: ({{ dx >= 0 ? '+' : '' }}{{ dx }}, {{ dy >= 0 ? '+' : '' }}{{ dy }}) px</text>
    <text :x="GX" y="36" class="sub">draw a digit · right-click / shift erases</text>
    <g>
      <rect
        v-for="(v, i) in img" :key="i"
        :x="GX + (i % N) * CELL" :y="GY + Math.floor(i / N) * CELL" :width="CELL" :height="CELL"
        :fill="v ? '#111' : '#fff'" :stroke="i === hover ? ORANGE : '#e3e6e9'" :stroke-width="i === hover ? 1.5 : 0.5"
      />
      <rect :x="GX" :y="GY" :width="GS" :height="GS" fill="transparent" stroke="#9aa3ab" stroke-width="1"
        style="cursor:crosshair;touch-action:none"
        @pointerdown="down" @pointermove="pmove" @pointerup="up" @pointercancel="up" @pointerleave="leave"
        @contextmenu.prevent
      />
    </g>
    <g v-for="b in buttons" :key="b.label" class="btn" :class="{ accent: b.accent }" @click="b.fn">
      <rect :x="b.x" :y="b.y" :width="b.w" height="22" rx="5" />
      <text :x="b.x + b.w / 2" :y="b.y + 15" text-anchor="middle">{{ b.label }}</text>
    </g>

    <!-- flatten arrow -->
    <path :d="`M${GX + GS + 8} ${GY + GS / 2} L${VX - 12} ${GY + GS / 2}`" stroke="#a6a6a6" stroke-width="3" marker-end="url(#mm-arrow)" />
    <text :x="(GX + GS + VX) / 2" :y="GY + GS / 2 - 8" class="sub" text-anchor="middle">flatten</text>
    <defs>
      <marker id="mm-arrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto">
        <path d="M0 0 L10 5 L0 10 Z" fill="#a6a6a6" />
      </marker>
    </defs>

    <!-- ===== flattened vector ===== -->
    <text :x="VX + VW / 2" :y="VY - 2" class="ttl" text-anchor="middle" dominant-baseline="auto">x</text>
    <text :x="VX - 6" :y="VY + 6" class="tiny" text-anchor="end">0</text>
    <text :x="VX - 6" :y="VY + VH" class="tiny" text-anchor="end">783</text>
    <text :x="VX - 10" :y="VY + VH * 0.78" class="sub" text-anchor="middle" :transform="`rotate(-90 ${VX - 10} ${VY + VH * 0.78})`">784 values ∈ {0, 1}</text>
    <!-- one band per image row: x is the 28 rows laid end to end -->
    <rect v-for="r in N" :key="`b${r}`" :x="VX" :y="vy((r - 1) * N)" :width="VW" :height="N * VSTEP" :fill="r % 2 ? '#f1f3f5' : '#e4e8ec'" />
    <template v-for="(v, i) in img" :key="`v${i}`">
      <rect v-if="v" :x="VX" :y="vy(i)" :width="VW" :height="Math.max(VSTEP, 0.9)" fill="#111" />
    </template>
    <rect :x="VX" :y="VY" :width="VW" :height="VH" fill="none" stroke="#9aa3ab" stroke-width="1" />
    <g v-if="hover >= 0">
      <rect :x="VX - 3" :y="vy(hover) - 1" :width="VW + 6" :height="VSTEP + 2" fill="none" :stroke="ORANGE" stroke-width="1.5" />
      <text :x="VX + VW + 6" :y="vy(hover) + 3" class="tiny halo" :fill="ORANGE">x[{{ hover }}] = {{ img[hover] }}</text>
    </g>

    <!-- ===== MLP schematic ===== -->
    <g style="opacity: .35">
      <template v-for="(ty, a) in vecTaps" :key="`t${a}`">
        <line v-for="(hy, b) in hiddenY" :key="`t${a}-${b}`" :x1="VX + VW" :y1="ty" :x2="HX - 11" :y2="hy" stroke="#7d8a96" stroke-width="0.4" />
      </template>
      <template v-for="(hy, b) in hiddenY" :key="`o${b}`">
        <line v-for="(oy, k) in outY" :key="`o${b}-${k}`" :x1="HX + 11" :y1="hy" :x2="OX - 12" :y2="oy" stroke="#7d8a96" stroke-width="0.4" />
      </template>
    </g>
    <text :x="(VX + VW + HX) / 2" :y="VY + 2" class="ttl" text-anchor="middle">W₁</text>
    <text :x="(HX + OX) / 2" :y="VY + 2" class="ttl" text-anchor="middle">W₂</text>

    <!-- hidden layer: 12 of 128 real ReLU activations -->
    <text :x="HX" :y="VY + 2" class="ttl" text-anchor="middle" :fill="ORANGE">h</text>
    <circle
      v-for="(hy, b) in hiddenY" :key="`h${b}`" :cx="HX" :cy="hy" r="10"
      :fill="ORANGE" :style="{ fillOpacity: 0.06 + 0.94 * out.h[b] / hidMax }" stroke="#b35500" stroke-width="1.2"
    />
    <text :x="HX" :y="(hiddenY[SHOWN / 2 - 1] + hiddenY[SHOWN / 2]) / 2 + 6" class="ttl" text-anchor="middle" fill="#b35500">⋮</text>
    <text :x="HX" :y="VY + VH + 12" class="sub" text-anchor="middle">128 ReLU units</text>

    <!-- outputs + probability bars -->
    <text :x="OX" :y="VY + 2" class="ttl" text-anchor="middle" :fill="GREEN">p</text>
    <text :x="BX + BW / 2" :y="VY + 2" class="sub" text-anchor="middle">softmax probability</text>
    <g v-for="(oy, k) in outY" :key="`out${k}`" :style="{ opacity: empty ? 0.45 : 1 }">
      <circle :cx="OX" :cy="oy" r="12" :fill="k === pred && !empty ? GREEN : '#e9f5e9'" :stroke="GREEN" stroke-width="1.2" />
      <text :x="OX" :y="oy + 4.5" text-anchor="middle" class="digit" :fill="k === pred && !empty ? '#fff' : '#1e7a1e'">{{ k }}</text>
      <rect :x="BX" :y="oy - 8" :width="BW" height="16" rx="3" fill="#f1f3f5" />
      <rect :x="BX" :y="oy - 8" :width="Math.max(1, BW * out.p[k])" height="16" rx="3" :fill="k === pred && !empty ? BLUE : '#9db7cf'" class="bar" />
      <text :x="BX + BW + 6" :y="oy + 4.5" class="pct" :font-weight="k === pred && !empty ? 700 : 400">{{ fmt(out.p[k]) }}</text>
    </g>
    <text v-if="empty" :x="BX + BW / 2" :y="VY + VH + 12" class="sub" text-anchor="middle">← draw a digit</text>
    <text v-else :x="BX + BW / 2" :y="VY + VH + 12" class="sub" text-anchor="middle">prediction: <tspan font-weight="700" :fill="BLUE">{{ pred }}</tspan></text>
  </svg>
</template>

<style scoped>
.mnist-mlp { width: 100%; height: auto; user-select: none; font-family: inherit; }
.ttl { font-size: 15px; font-weight: 700; fill: #00457c; }
.sub { font-size: 11px; fill: #5f6368; }
.tiny { font-size: 9.5px; fill: #5f6368; }
.halo { paint-order: stroke; stroke: #fff; stroke-width: 3px; font-weight: 600; }
.digit { font-size: 13px; font-weight: 700; }
.pct { font-size: 11.5px; fill: #1f2328; }
.btn { cursor: pointer; }
.btn rect { fill: #e8f0f8; stroke: #00457c; stroke-width: 1; }
.btn text { font-size: 11.5px; font-weight: 600; fill: #00457c; }
.btn:hover rect { fill: #d3e2f1; }
.btn.accent rect { fill: #fff1e5; stroke: #b35500; }
.btn.accent text { fill: #b35500; }
.bar { transition: width .12s ease-out; }
</style>

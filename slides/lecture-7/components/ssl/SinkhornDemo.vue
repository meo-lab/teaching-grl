<!--
SeLa (Asano et al. 2020): self-labels as an optimal-transport problem, with 8 Sentinel-2 tiles of
Bonn (2 forest, 2 Rhine, 2 city, 2 fields) and 4 clusters.
Left: the assignment matrix (tiles × clusters); at step 0 it is the network's prediction P, which
collapses onto cluster c1. Middle: the same matrix as transport – every tile ships one unit of
"label mass" to the clusters (line width = mass); every cluster has a target number of tiles (bins).
The column targets are adjustable – drag the dashed target line in a cluster bin up or down (the other
targets rescale so that they still sum to N): optimal transport does not need uniform classes –
e.g. a prior that a region has more city than forest. Uniform: N/K = 2 tiles per cluster.
Sinkhorn-Knopp alternately rescales the columns of the matrix to the column marginal (each cluster = 2 tiles)
and the rows to the row marginal (each tile = one label); the sums are shown next to the matrix
(green = on target). Step through the half-steps with the button.
-->
<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import scene from '../../assets/ssl/tile2vec/bonn-s2.jpg'

const T = 100, OFF = 20, G = 6 // same 6 × 6 grid of 1 km tiles as the Tile2Vec demo
const TILES = [27, 33, 16, 10, 9, 15, 12, 6] // forest, forest, Rhine, Rhine, city, city, fields, fields
const TYPE = [0, 0, 1, 1, 2, 2, 3, 3]
const N = TILES.length
const K = 4
const COLORS = ['#2f8a4a', '#3d7fb8', '#b35500', '#c9a227']
let seed = 7
const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
// network logits: a strong bias towards cluster c1 (collapse) + a weaker hint of the true type + noise
const logits = TILES.map((_, i) => Array.from({ length: K }, (_, k) => (k === 0 ? 1.8 : 0) + (k === TYPE[i] ? 1.1 : 0) + 0.6 * rand()))
const softmax = (r: number[]) => { const m = Math.max(...r); const e = r.map(v => Math.exp(v - m)); const z = e.reduce((a, b) => a + b, 0); return e.map(v => v / z) }
const P = logits.map(softmax)
const LAMBDA = 3

// Sinkhorn-Knopp in half-steps: start from the raw P^λ;
// odd half-steps rescale the COLUMNS to the column marginal (each cluster sums to N/K = 2),
// even half-steps rescale the ROWS to the row marginal (each tile sums to 1).
// column marginal: target number of tiles per cluster (sum = N), set by dragging the target lines
const BIN_MAX = 5 // a bin shows 0 … 5 tiles
const colTarget = ref<number[]>(Array(K).fill(N / K))
const uniform = computed(() => colTarget.value.every(t => Math.abs(t - N / K) < 0.05))
function setTarget(k: number, v: number) {
  v = Math.max(0.3, Math.min(BIN_MAX, v))
  const others = colTarget.value.reduce((a, t, j) => (j === k ? a : a + t), 0)
  colTarget.value = colTarget.value.map((t, j) => (j === k ? v : (t * (N - v)) / others))
}
// start: P^λ as it comes – normalised neither along the rows nor along the columns
const Q0 = P.map(r => r.map(v => v ** LAMBDA))
function sinkhorn(half: number) {
  let Q = Q0.map(r => r.slice())
  for (let h = 1; h <= half; h++) {
    if (h % 2 === 1) {
      const col = Array.from({ length: K }, (_, k) => Q.reduce((a, r) => a + r[k], 0))
      Q = Q.map(r => r.map((v, k) => (v / col[k]) * colTarget.value[k]))
    }
    else {
      Q = Q.map((r) => { const s = r.reduce((a, b) => a + b, 0); return r.map(v => v / s) })
    }
  }
  return Q
}
const half = ref(0)
// new targets → start again from P^λ, so the effect is seen step by step
watch(colTarget, () => { half.value = 0 })
const Q = computed(() => sinkhorn(half.value))
const rowSum = computed(() => Q.value.map(r => r.reduce((a, b) => a + b, 0)))
const load = computed(() => Array.from({ length: K }, (_, k) => Q.value.reduce((a, r) => a + r[k], 0))) // column sums = tiles per cluster
const hard = computed(() => Q.value.map(r => r.indexOf(Math.max(...r))))
const ok = (v: number, t: number) => Math.abs(v - t) < 0.05
const nextKind = computed(() => (half.value % 2 === 0 ? 'columns' : 'rows'))
const lastKind = computed(() => (half.value === 0 ? null : half.value % 2 === 1 ? 'columns' : 'rows'))

// geometry
const C = 23 // matrix cell
const MX = 32, MY = 18
const TY = (i: number) => 18 + i * 27 // tile rows in the transport view
const BX = 210 // cluster bins
const BY = (k: number) => 14 + k * 54
const BH = 46 // bin height; the dashed line marks the cluster's target
const binMax = BIN_MAX
const lineY = (k: number) => BY(k) + BH - (colTarget.value[k] / binMax) * BH
// dragging the target lines
const otEl = ref<SVGSVGElement>()
let dragK: number | null = null
function svgY(e: PointerEvent) { const pt = otEl.value!.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY; return pt.matrixTransform(otEl.value!.getScreenCTM()!.inverse()).y }
function binDown(k: number, e: PointerEvent) { dragK = k; otEl.value!.setPointerCapture(e.pointerId); binMove(e) }
function binMove(e: PointerEvent) { if (dragK == null) return; setTarget(dragK, ((BY(dragK) + BH - svgY(e)) / BH) * binMax) }
function binUp() { dragK = null }
</script>

<template>
  <div class="sk">
    <!-- assignment matrix with its two marginals -->
    <div class="col">
      <div class="m-title">{{ half === 0 ? 'start: Q = P^λ (not normalised)' : `after ${half} half-step${half > 1 ? 's' : ''} (${lastKind} rescaled)` }}</div>
      <svg :viewBox="`0 0 ${MX + K * C + 44} ${MY + N * C + 40}`" class="mat">
        <text v-for="k in K" :key="`h${k}`" :x="MX + (k - 1) * C + C / 2" y="12" text-anchor="middle" class="ax" :style="{ fill: COLORS[k - 1] }">c{{ k }}</text>
        <text :x="MX + K * C + 20" y="12" text-anchor="middle" class="ax">Σ row</text>
        <rect v-if="lastKind === 'rows'" :x="MX + K * C + 3" :y="MY - 2" width="34" :height="N * C + 2" rx="4" class="hl" />
        <rect v-if="lastKind === 'columns'" :x="MX - 2" :y="MY + N * C + 3" :width="K * C + 2" height="20" rx="4" class="hl" />
        <g v-for="(row, i) in Q" :key="i">
          <svg x="4" :y="MY + i * C + 1" :width="C - 2" :height="C - 2" :viewBox="`${OFF + (TILES[i] % G) * T} ${OFF + Math.floor(TILES[i] / G) * T} ${T} ${T}`"><image :href="scene" width="640" height="640" /></svg>
          <g v-for="(v, k) in row" :key="k">
            <rect :x="MX + k * C" :y="MY + i * C" :width="C - 2" :height="C - 2" rx="3" :style="{ fill: COLORS[k], fillOpacity: 0.06 + 0.94 * Math.min(1, v) }" />
            <text :x="MX + k * C + C / 2 - 1" :y="MY + i * C + C / 2 + 3" text-anchor="middle" class="val" :class="{ light: v > 0.55 }">{{ v.toFixed(2).replace(/^0/, '') }}</text>
          </g>
          <text :x="MX + K * C + 20" :y="MY + i * C + C / 2 + 3" text-anchor="middle" class="sum" :class="ok(rowSum[i], 1) ? 'good' : 'bad'">{{ rowSum[i].toFixed(2) }}</text>
        </g>
        <text v-for="(l, k) in load" :key="`cs${k}`" :x="MX + k * C + C / 2 - 1" :y="MY + N * C + 17" text-anchor="middle" class="sum" :class="ok(l, colTarget[k]) ? 'good' : 'bad'">{{ l.toFixed(1) }}</text>
        <text x="4" :y="MY + N * C + 17" class="ax">Σ col</text>
        <text x="4" :y="MY + N * C + 34" class="tgt">targets: Σ row = 1 · Σ col = {{ colTarget.map(t => +t.toFixed(1)).join(' · ') }}</text>
      </svg>
    </div>

    <!-- transport view -->
    <div class="col">
      <div class="m-title">as transport: tiles → clusters</div>
      <svg ref="otEl" viewBox="0 0 280 232" class="ot" @pointermove="binMove" @pointerup="binUp" @pointercancel="binUp" @click.stop>
        <!-- flows -->
        <g v-for="(row, i) in Q" :key="`f${i}`">
          <path v-for="(v, k) in row" v-show="v > 0.04" :key="k" :d="`M40 ${TY(i) + 11} C 120 ${TY(i) + 11}, 130 ${BY(k) + BH / 2}, ${BX} ${BY(k) + BH / 2}`" class="flow" :style="{ stroke: COLORS[k], strokeWidth: 0.5 + 9 * v, strokeOpacity: 0.25 + 0.6 * v }" />
        </g>
        <!-- tiles (supply: 1 each) -->
        <g v-for="(t, i) in TILES" :key="`t${i}`">
          <svg x="14" :y="TY(i)" width="24" height="24" :viewBox="`${OFF + (t % G) * T} ${OFF + Math.floor(t / G) * T} ${T} ${T}`"><image :href="scene" width="640" height="640" /></svg>
          <rect x="14" :y="TY(i)" width="24" height="24" rx="2" class="tframe" :style="{ stroke: COLORS[hard[i]] }" />
        </g>
        <text x="26" y="12" text-anchor="middle" class="ax">1 each</text>
        <!-- cluster bins (demand: N/K = 2 each) -->
        <g v-for="k in K" :key="`b${k}`" class="bin-g" @pointerdown.stop="binDown(k - 1, $event)">
          <rect :x="BX" :y="BY(k - 1)" width="30" :height="BH" rx="4" class="bin" />
          <rect :x="BX" :y="BY(k - 1) + BH - Math.min(load[k - 1], binMax) / binMax * BH" width="30" :height="Math.min(load[k - 1], binMax) / binMax * BH" rx="4" :style="{ fill: COLORS[k - 1], fillOpacity: 0.75 }" />
          <line :x1="BX - 3" :x2="BX + 33" :y1="lineY(k - 1)" :y2="lineY(k - 1)" class="cap" />
          <path :d="`M${BX + 33} ${lineY(k - 1)} l6 -4 v8 Z`" class="grip" />
          <text :x="BX + 15" :y="BY(k - 1) + BH / 2 + 4" text-anchor="middle" class="bin-t">c{{ k }}</text>
          <text :x="BX + 42" :y="BY(k - 1) + BH / 2 + 4" class="load" :class="{ over: !ok(load[k - 1], colTarget[k - 1]) }">{{ load[k - 1].toFixed(1) }}</text>
        </g>
        <text :x="BX + 15" y="10" text-anchor="middle" class="ax">drag the target</text>
      </svg>
    </div>

    <!-- explanation -->
    <div class="side">
      <p class="note"><b>Optimal transport:</b> find a matrix Q close to the predictions P whose <b>rows</b> and <b>columns</b> follow two given distributions.</p>
      <p class="note"><b>Sinkhorn-Knopp</b> – repeat:</p>
      <ol class="algo">
        <li :class="{ on: nextKind === 'columns' }">rescale every <b>column</b> to its target</li>
        <li :class="{ on: nextKind === 'rows' }">rescale every <b>row</b> to sum to 1</li>
      </ol>
      <div class="buttons">
        <button @click.stop="half = Math.min(half + 1, 40)">rescale {{ nextKind }} ›</button>
        <button @click.stop="half = 0">reset</button>
        <button v-if="!uniform" @click.stop="colTarget = Array(K).fill(N / K)">uniform</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sk { display: grid; grid-template-columns: 200px 1fr 1fr; gap: 14px; align-items: start; font-family: 'Exo 2', Arial, sans-serif; }
.col { display: flex; flex-direction: column; align-items: center; gap: 4px; }
.m-title { font-size: 12px; font-weight: 700; color: #123b65; min-height: 30px; text-align: center; line-height: 1.2; }
.mat { width: 200px; height: auto; }
.val { font-size: 7.5px; fill: #263c4f; pointer-events: none; }
.val.light { fill: #fff; }
.sum { font-size: 8.5px; font-weight: 700; }
.sum.good { fill: #2f8a4a; }
.sum.bad { fill: #c93635; }
.tgt { font-size: 7.5px; fill: #52697d; font-style: italic; }
.hl { fill: rgba(31, 111, 209, .1); stroke: #1f6fd1; stroke-width: 1.2; }
.targets { display: flex; flex-direction: column; gap: 3px; margin-top: 2px; }
.t-l { font-size: 11px; font-weight: 700; color: #123b65; }
.t-l em { font-weight: 400; color: #6b7280; }
.t-row { display: grid; grid-template-columns: repeat(2, auto); gap: 3px 10px; justify-content: start; }
.t-item { display: flex; align-items: center; gap: 3px; font-size: 11px; }
.t-v { width: 24px; text-align: center; font-weight: 700; color: #263c4f; }
button.pm { padding: 0 6px; font-size: 11px; line-height: 16px; border-radius: 5px; }
button.pm.wide { align-self: flex-start; padding: 0 8px; }
.algo { margin: 0; padding-left: 18px; font-size: 12px; line-height: 1.35; color: #42596d; }
.algo li { padding: 2px 4px; border-radius: 5px; }
.algo li.on { background: #eaf3fb; color: #123b65; }
.ot { width: 100%; height: auto; max-height: 235px; }
.ax { fill: #52697d; font-size: 9px; font-weight: 700; }
.flow { fill: none; transition: stroke-width 400ms, stroke-opacity 400ms; }
.tframe { fill: none; stroke-width: 2.2; }
.bin { fill: #f4f7fa; stroke: #9fb6cc; stroke-width: 1.2; }
.cap { stroke: #1f2328; stroke-width: 1.6; stroke-dasharray: 3 2; pointer-events: none; }
.grip { fill: #1f2328; pointer-events: none; }
.bin-g { cursor: ns-resize; }
.bin-t { fill: #1f2328; font-size: 10px; font-weight: 700; }
.load { fill: #42596d; font-size: 10px; font-weight: 700; }
.load.over { fill: #c93635; }
.side { display: flex; flex-direction: column; gap: 6px; padding-top: 24px; }
.note { margin: 0; font-size: 12.5px; line-height: 1.35; color: #42596d; }
.buttons { display: flex; gap: 8px; margin-top: 4px; }
button { white-space: nowrap; font-family: inherit; font-size: 11.5px; font-weight: 700; color: #00457c; background: #eaf3fb; border: 1.3px solid #3d7fb8; border-radius: 7px; padding: 4px 8px; cursor: pointer; }
</style>

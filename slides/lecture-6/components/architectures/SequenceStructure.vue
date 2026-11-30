<!--
"Structure in data: sequences". A synthetic NDVI time series of a crop field (two seasons, one value every 5 days).
Hover to see a window of 8 consecutive values: neighbouring time steps are similar, the seasonal pattern is visible.
"Shuffle time steps" applies one fixed random permutation: the same values, but the order (and the season) is gone.
Counterpart of ImageStructure.vue (images: 2-D neighbourhood; sequences: 1-D order in time).
-->
<script setup lang="ts">
import { computed, ref } from 'vue'

const T = 146 // 2 years, every 5 days
const STEP = 5
const WIN = 8

// synthetic, deterministic NDVI curve: bare soil → green-up → peak → senescence → harvest, twice; plus noise
const values = (() => {
  let s = 7
  const rand = () => ((s = (s * 16807) % 2147483647) / 2147483647)
  return Array.from({ length: T }, (_, i) => {
    const day = (i * STEP) % 365
    const g = Math.exp(-(((day - 175) / 38) ** 2))
    const harvest = day > 225 && day < 260 ? -0.12 : 0
    return Math.max(0.05, Math.min(0.92, 0.18 + 0.66 * g + harvest + (rand() - 0.5) * 0.06))
  })
})()
const perm = (() => {
  const p = Array.from({ length: T }, (_, i) => i)
  let s = 99
  const rand = () => ((s = (s * 16807) % 2147483647) / 2147483647)
  for (let i = T - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [p[i], p[j]] = [p[j], p[i]]
  }
  return p
})()

const shuffled = ref(false)
const shown = computed(() => (shuffled.value ? perm.map(i => values[i]) : values))
const start = ref(28)

// chart geometry
const CW = 520
const CH = 118
const PX = 34
const PY = 10
const x = (i: number) => PX + i / (T - 1) * (CW - PX - 6)
const y = (v: number) => PY + (1 - v) * (CH - PY - 22)
const path = computed(() => shown.value.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join(' '))

const svg = ref<SVGSVGElement>()
function hover(e: MouseEvent) {
  const r = svg.value!.getBoundingClientRect()
  const ux = (e.clientX - r.left) / r.width * CW
  const i = Math.round((ux - PX) / (CW - PX - 6) * (T - 1) - WIN / 2)
  start.value = Math.max(0, Math.min(T - WIN, i))
}
const win = computed(() => shown.value.slice(start.value, start.value + WIN))
const neighbourDiff = computed(() => {
  const w = win.value
  let s = 0
  for (let i = 0; i < w.length - 1; i++) s += Math.abs(w[i + 1] - w[i])
  return (s / (w.length - 1)).toFixed(2)
})
const months = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D']
</script>

<template>
  <div class="sstruct">
    <svg ref="svg" :viewBox="`0 0 ${CW} ${CH}`" class="chart" @mousemove="hover">
      <!-- axes -->
      <line :x1="PX" :y1="y(0)" :x2="CW - 6" :y2="y(0)" stroke="#c9ced3" />
      <line :x1="PX" :y1="y(0)" :x2="PX" :y2="y(1)" stroke="#c9ced3" />
      <text v-for="v in [0, 0.5, 1]" :key="v" :x="PX - 4" :y="y(v) + 3" class="ax" text-anchor="end">{{ v }}</text>
      <text :x="8" :y="y(0.5)" class="ax" text-anchor="middle" :transform="`rotate(-90 8 ${y(0.5)})`">NDVI</text>
      <template v-if="!shuffled">
        <text v-for="m in 24" :key="m" :x="x(((m - 1) * 365 / 12 + 15) / STEP)" :y="CH - 8" class="ax" text-anchor="middle">{{ months[(m - 1) % 12] }}</text>
        <line :x1="x(73)" :y1="y(0)" :x2="x(73)" :y2="y(1)" stroke="#e3e6e9" stroke-dasharray="3 3" />
      </template>
      <text v-else :x="(PX + CW) / 2" :y="CH - 8" class="ax" text-anchor="middle">time steps in random order</text>
      <!-- window -->
      <rect :x="x(start) - 2" :y="y(1)" :width="x(start + WIN - 1) - x(start) + 4" :height="y(0) - y(1)" fill="#fff1e5" stroke="#ff7900" stroke-width="1.5" />
      <path :d="path" fill="none" stroke="#00457c" stroke-width="1.6" />
      <circle v-for="(v, i) in shown" :key="i" :cx="x(i)" :cy="y(v)" r="1.6" fill="#00457c" />
    </svg>
    <div class="row">
      <div class="seq">
        <span v-for="(v, i) in win" :key="i" :style="{ background: `rgb(${Math.round(255 - 211 * v)}, ${Math.round(255 - 95 * v)}, ${Math.round(255 - 211 * v)})`, color: v > 0.6 ? '#fff' : '#1f2328' }">{{ v.toFixed(2) }}</span>
      </div>
      <span class="cap">window of 8 time steps · neighbours differ by <b>{{ neighbourDiff }}</b> on average</span>
    </div>
    <div class="controls">
      <button class="btn" :class="{ on: shuffled }" @click="shuffled = !shuffled">{{ shuffled ? '↺ restore order' : '⤨ shuffle time steps' }}</button>
      <span class="hint">{{ shuffled ? 'same 146 values, random order: no season, no trend' : 'synthetic NDVI of a crop field, every 5 days for two years · hover to move the window' }}</span>
    </div>
  </div>
</template>

<style scoped>
.sstruct { display: flex; flex-direction: column; gap: 4px; font-size: 12px; color: #1f2328; user-select: none; }
.chart { width: 100%; height: auto; cursor: crosshair; }
.ax { font-size: 9px; fill: #8a9096; }
.row { display: flex; align-items: center; gap: 10px; }
.seq { display: flex; border: 2px solid #ff7900; }
.seq span { width: 30px; height: 20px; display: flex; align-items: center; justify-content: center; font: 600 9.5px ui-monospace, Menlo, monospace; box-shadow: inset 0 0 0 0.5px #e3e6e9; }
.cap { font-size: 10.5px; color: #5f6368; line-height: 1.2; }
.controls { display: flex; align-items: center; gap: 8px; }
.btn { white-space: nowrap; flex: none; font: 600 11.5px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c; border-radius: 6px; padding: 3px 10px; cursor: pointer; }
.btn.on { color: #b35500; background: #fff1e5; border-color: #b35500; }
.hint { font-size: 10.5px; color: #5f6368; }
</style>

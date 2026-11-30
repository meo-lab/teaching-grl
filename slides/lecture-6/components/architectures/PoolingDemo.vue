<!--
Pooling over a feature map: max / min / average pooling with window size 2, 3 or 4 (stride = size, no overlap),
or global pooling (the whole map → one value, e.g. global average pooling before a classifier).
Play / step through the windows, click an output cell to reveal just that cell, click input cells to raise their
value (0–9, wraps). The calculation for the current window is written out below. No learnable weights.
Same look and controls as ConvSlideDemo.vue. Used on the pooling slide.
-->
<script setup lang="ts">
import { onSlideLeave } from '@slidev/client'
import { computed, onBeforeUnmount, ref, watch } from 'vue'

const IN = 8
const input = ref<number[]>([
  1, 0, 2, 1, 0, 0, 1, 0,
  0, 3, 7, 2, 1, 0, 0, 1,
  1, 6, 9, 4, 0, 1, 2, 0,
  0, 2, 5, 1, 0, 3, 6, 2,
  0, 1, 0, 0, 2, 7, 9, 4,
  1, 0, 1, 2, 1, 4, 5, 1,
  0, 2, 0, 1, 0, 1, 2, 0,
  1, 0, 1, 0, 0, 0, 1, 3,
])

const MODES = [
  { name: 'max', what: 'keeps the strongest response' },
  { name: 'min', what: 'keeps the weakest response' },
  { name: 'avg', what: 'averages the window' },
] as const
const mode = ref<'max' | 'min' | 'avg'>('max')
const size = ref(2)
const OUT = computed(() => Math.floor(IN / size.value))

// input indices of the window for output cell o (stride = size)
function windowIdx(o: number) {
  const r0 = Math.floor(o / OUT.value) * size.value
  const c0 = (o % OUT.value) * size.value
  const idx: number[] = []
  for (let r = 0; r < size.value; r++) for (let c = 0; c < size.value; c++) idx.push((r0 + r) * IN + c0 + c)
  return idx
}
function pool(vals: number[]) {
  if (mode.value === 'max') return Math.max(...vals)
  if (mode.value === 'min') return Math.min(...vals)
  return vals.reduce((a, b) => a + b, 0) / vals.length
}
const output = computed(() => Array.from({ length: OUT.value ** 2 }, (_, o) => pool(windowIdx(o).map(i => input.value[i]))))
const fmt = (v: number) => String(Number(v.toFixed(2))) // up to 2 decimals: 2.75, 4.33, 3

// ---- sliding state (as in ConvSlideDemo) ----
const revealed = ref(-1)
const picked = ref(new Set<number>())
const selected = ref(-1)
const hoverOut = ref(-1)
const shown = (o: number) => o <= revealed.value || picked.value.has(o)
const pos = computed(() => (hoverOut.value >= 0 ? hoverOut.value : selected.value >= 0 ? selected.value : Math.max(0, revealed.value)))
const pr = computed(() => Math.floor(pos.value / OUT.value))
const pc = computed(() => pos.value % OUT.value)
const active = computed(() => revealed.value >= 0 || hoverOut.value >= 0 || selected.value >= 0)
const last = computed(() => OUT.value ** 2 - 1)
const win = computed(() => windowIdx(pos.value))
// the cell that "wins" for max / min pooling (first occurrence)
const winner = computed(() => {
  if (mode.value === 'avg') return -1
  const vals = win.value.map(i => input.value[i])
  return win.value[vals.indexOf(pool(vals))]
})

let timer: ReturnType<typeof setInterval> | undefined
const playing = ref(false)
function stop() {
  clearInterval(timer)
  playing.value = false
}
function step() {
  selected.value = -1
  if (revealed.value < last.value) revealed.value++
}
function play() {
  if (playing.value) return stop()
  if (revealed.value >= last.value) revealed.value = -1
  playing.value = true
  step()
  timer = setInterval(() => {
    step()
    if (revealed.value >= last.value) stop()
  }, 750)
}
function reset() {
  stop()
  revealed.value = -1
  hoverOut.value = -1
  selected.value = -1
  picked.value = new Set()
}
function clickOut(o: number) {
  stop()
  picked.value = new Set(picked.value).add(o)
  selected.value = o
}
function bump(i: number) {
  input.value[i] = (input.value[i] + 1) % 10
}
watch(size, reset)
onSlideLeave(stop)
onBeforeUnmount(stop)

// ---- layout ----
const IC = 30
const IX = 0
const IY = 40
const IS = IN * IC // 240
const MX = 262 // middle column
const OX = 470
const OW = 170
const OC = computed(() => Math.min(60, Math.floor(OW / OUT.value)))
const OY = computed(() => IY + (IS - 40 - OUT.value * OC.value) / 2)
const covered = (i: number) => Math.floor(i / IN) < OUT.value * size.value && i % IN < OUT.value * size.value

const ORANGE = '#ff7900'
// sequential white → orange → dark orange for values 0..9
function heat(v: number) {
  const t = Math.max(0, Math.min(1, v / 9))
  const [r, g, b] = t < 0.6
    ? [255, 255 - (255 - 196) * (t / 0.6), 255 - (255 - 140) * (t / 0.6)]
    : [255 - (255 - 230) * ((t - 0.6) / 0.4), 196 - (196 - 110) * ((t - 0.6) / 0.4), 140 - 140 * ((t - 0.6) / 0.4)]
  return `rgb(${r}, ${g}, ${b})`
}
const ink = (v: number) => (v >= 7 ? '#fff' : '#1f2328')

const buttons = computed(() => [
  { x: 0, w: 82, label: playing.value ? '■ pause' : '▶ play', fn: play, accent: true },
  { x: 88, w: 66, label: 'step ›', fn: () => { stop(); step() } },
  { x: 160, w: 66, label: 'reset', fn: reset },
])
const calcVals = computed(() => win.value.map(i => input.value[i]))
const SIZES = [{ v: 2, label: '2 × 2' }, { v: 3, label: '3 × 3' }, { v: 4, label: '4 × 4' }, { v: IN, label: 'global' }]
const isGlobal = computed(() => size.value === IN)
</script>

<template>
  <svg class="pool-slide" viewBox="0 0 640 424" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Max, min or average pooling over an 8 by 8 feature map">
    <!-- headers -->
    <text :x="IX" y="22" class="hd">feature map <tspan class="sub">8 × 8 · click to change values</tspan></text>
    <text :x="OX" y="22" class="hd">output <tspan class="sub">{{ OUT }} × {{ OUT }}</tspan></text>

    <!-- input -->
    <g v-for="(v, i) in input" :key="`i${i}`" style="cursor:pointer" @click="bump(i)">
      <rect
        :x="IX + (i % IN) * IC" :y="IY + Math.floor(i / IN) * IC" :width="IC" :height="IC"
        :fill="covered(i) ? heat(v) : '#eceef0'" stroke="#c9ced3"
      />
      <text
        :x="IX + (i % IN) * IC + IC / 2" :y="IY + Math.floor(i / IN) * IC + IC / 2 + 6" text-anchor="middle" class="val"
        :fill="covered(i) ? ink(v) : '#b4bac0'"
      >{{ v }}</text>
    </g>
    <!-- pooling grid: thin lines between windows -->
    <g style="pointer-events: none">
      <line v-for="k in OUT - 1" :key="`gv${k}`" :x1="IX + k * size * IC" :y1="IY" :x2="IX + k * size * IC" :y2="IY + OUT * size * IC" stroke="#5f6368" stroke-width="1.5" />
      <line v-for="k in OUT - 1" :key="`gh${k}`" :x1="IX" :y1="IY + k * size * IC" :x2="IX + OUT * size * IC" :y2="IY + k * size * IC" stroke="#5f6368" stroke-width="1.5" />
      <rect :x="IX" :y="IY" :width="OUT * size * IC" :height="OUT * size * IC" fill="none" stroke="#5f6368" stroke-width="1.5" />
    </g>
    <text v-if="OUT * size < IN" :x="IX + IS" :y="IY + IS + 16" class="note" text-anchor="end">grey: not covered ({{ IN }} is not divisible by {{ size }})</text>

    <!-- current window -->
    <template v-if="active">
      <rect
        v-if="winner >= 0" :x="IX + (winner % IN) * IC + 3" :y="IY + Math.floor(winner / IN) * IC + 3" :width="IC - 6" :height="IC - 6"
        fill="none" stroke="#00457c" stroke-width="2.5" rx="4" class="win"
      />
      <rect :x="IX + pc * size * IC" :y="IY + pr * size * IC" :width="size * IC" :height="size * IC" fill="none" :stroke="ORANGE" stroke-width="4" rx="3" class="win" />
      <line :x1="IX + (pc + 1) * size * IC" :y1="IY + pr * size * IC" :x2="OX + pc * OC" :y2="OY + pr * OC" :stroke="ORANGE" stroke-width="1.5" stroke-dasharray="4 3" class="win" />
      <line :x1="IX + (pc + 1) * size * IC" :y1="IY + (pr + 1) * size * IC" :x2="OX + pc * OC" :y2="OY + (pr + 1) * OC" :stroke="ORANGE" stroke-width="1.5" stroke-dasharray="4 3" class="win" />
    </template>

    <!-- middle: pooling choices -->
    <text :x="MX" :y="IY + 16" class="lbl">pooling</text>
    <g v-for="(m, k) in MODES" :key="m.name" class="chip" :class="{ on: mode === m.name }" @click="mode = m.name">
      <rect :x="MX + k * 50" :y="IY + 26" width="46" height="24" rx="12" />
      <text :x="MX + k * 50 + 23" :y="IY + 43" text-anchor="middle">{{ m.name }}</text>
    </g>
    <text :x="MX" :y="IY + 70" class="kname">{{ MODES.find(m => m.name === mode)!.what }}</text>
    <text :x="MX" :y="IY + 106" class="lbl">size</text>
    <g v-for="(s, k) in SIZES" :key="s.v" class="chip" :class="{ on: size === s.v }" @click="size = s.v">
      <rect :x="MX + k * 48" :y="IY + 116" :width="s.v === IN ? 54 : 44" height="24" rx="12" />
      <text :x="MX + k * 48 + (s.v === IN ? 27 : 22)" :y="IY + 133" text-anchor="middle">{{ s.label }}</text>
    </g>
    <template v-if="isGlobal">
      <text :x="MX" :y="IY + 162" class="note">whole map → <tspan font-weight="700">1 value</tspan></text>
      <text :x="MX" :y="IY + 180" class="note">per channel: C maps → vector of C</text>
      <text :x="MX" :y="IY + 198" class="note">position is forgotten completely</text>
    </template>
    <template v-else>
      <text :x="MX" :y="IY + 162" class="note">stride = size (no overlap)</text>
      <text :x="MX" :y="IY + 180" class="note">output: ⌊{{ IN }} / {{ size }}⌋ = <tspan font-weight="700">{{ OUT }}</tspan> per side</text>
    </template>
    <text :x="MX" :y="IY + 216" class="note">learnable weights: <tspan font-weight="700">0</tspan></text>

    <!-- output -->
    <g v-for="(v, o) in output" :key="`o${OUT}-${o}`" style="cursor:pointer" @mouseenter="hoverOut = o" @mouseleave="hoverOut = -1" @click="clickOut(o)">
      <rect
        :x="OX + (o % OUT) * OC" :y="OY + Math.floor(o / OUT) * OC" :width="OC" :height="OC"
        :fill="shown(o) ? heat(v) : '#f6f7f8'" stroke="#c9ced3"
      />
      <text
        v-if="shown(o)" :x="OX + (o % OUT) * OC + OC / 2" :y="OY + Math.floor(o / OUT) * OC + OC / 2 + 6"
        text-anchor="middle" class="val" :fill="ink(v)"
      >{{ fmt(v) }}</text>
    </g>
    <rect v-if="active" :x="OX + pc * OC" :y="OY + pr * OC" :width="OC" :height="OC" fill="none" :stroke="ORANGE" stroke-width="4" rx="2" class="win" />

    <!-- written-out calculation -->
    <template v-if="active">
      <text x="0" :y="IY + IS + 40" class="calc">
        <tspan class="sub">output[{{ pr }}, {{ pc }}] = </tspan>
        <tspan>{{ isGlobal ? 'global ' : '' }}{{ mode }}(</tspan><tspan>{{ calcVals.length > 16 ? `all ${calcVals.length} values` : calcVals.join(', ') }}</tspan><tspan>)</tspan>
        <tspan v-if="mode === 'avg'"> = {{ calcVals.reduce((a, b) => a + b, 0) }} / {{ calcVals.length }}</tspan>
        <tspan> = </tspan><tspan font-weight="700">{{ fmt(output[pos]) }}</tspan>
      </text>
    </template>
    <text v-else x="0" :y="IY + IS + 40" class="sub">press ▶ play: each window is reduced to a single number</text>

    <!-- controls -->
    <g v-for="b in buttons" :key="b.x" class="btn" :class="{ accent: b.accent }" @click="b.fn">
      <rect :x="b.x" :y="IY + IS + 62" :width="b.w" height="26" rx="6" />
      <text :x="b.x + b.w / 2" :y="IY + IS + 80" text-anchor="middle">{{ b.label }}</text>
    </g>
    <text x="238" :y="IY + IS + 80" class="note">click an output cell to compute just that one</text>
  </svg>
</template>

<style scoped>
.pool-slide { user-select: none; overflow: visible; }
.hd { font-size: 20px; font-weight: 700; fill: #005172; }
.sub { font-size: 15px; font-weight: 400; fill: #5f6368; }
.lbl { font-size: 15px; font-weight: 700; fill: #005172; }
.kname { font-size: 13px; font-weight: 600; fill: #b35500; }
.note { font-size: 13px; fill: #5f6368; }
.val { font-size: 15px; font-weight: 600; font-family: ui-monospace, Menlo, monospace; }
.calc { font-size: 15px; fill: #1f2328; }
.win { pointer-events: none; transition: x .25s ease, y .25s ease; }
.btn, .chip { cursor: pointer; }
.btn rect { fill: #e8f0f8; stroke: #00457c; stroke-width: 1; }
.btn text { font-size: 14px; font-weight: 600; fill: #00457c; }
.btn:hover rect { fill: #d3e2f1; }
.btn.accent rect { fill: #fff1e5; stroke: #b35500; }
.btn.accent text { fill: #b35500; }
.chip rect { fill: #fff; stroke: #c9ced3; }
.chip text { font-size: 13.5px; fill: #5f6368; }
.chip.on rect { fill: #e8f0f8; stroke: #00457c; }
.chip.on text { fill: #00457c; font-weight: 700; }
</style>

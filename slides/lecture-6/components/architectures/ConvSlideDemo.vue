<!--
Sliding-window convolution: a 3x3 kernel moves over a 9x9 input (no padding) and fills the output.
Stride (1 / 2): how far the window jumps per step → smaller output.
Dilation (1 / 2): gaps between the kernel taps → the same 9 weights cover a larger area (receptive field).
Play / step through the positions, hover or click an output cell to jump there, click input pixels to toggle them,
switch kernels. The calculation for the current window is written out below.
Used on the convolution slide (CnnConvolution.vue).
-->
<script setup lang="ts">
import { onSlideLeave } from '@slidev/client'
import { computed, onBeforeUnmount, ref, watch } from 'vue'

const IN = 9
const K = 3

const input = ref<number[]>([
  0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 1, 1, 1, 1, 1, 1, 0, 0,
  0, 1, 1, 1, 1, 1, 1, 0, 0,
  0, 0, 0, 1, 1, 0, 0, 0, 0,
  0, 0, 0, 1, 1, 0, 0, 0, 0,
  0, 0, 0, 1, 1, 0, 0, 0, 0,
  0, 0, 0, 1, 1, 0, 0, 0, 0,
  0, 0, 0, 1, 1, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0,
])

// names match the reference cards on the next slide (KernelPlayground.vue)
const KERNELS = [
  { name: 'sum', what: 'counts the 1-pixels', w: [1, 1, 1, 1, 1, 1, 1, 1, 1] },
  { name: 'Sobel X', what: 'vertical edges', w: [-1, 0, 1, -2, 0, 2, -1, 0, 1] },
  { name: 'Sobel Y', what: 'horizontal edges', w: [-1, -2, -1, 0, 0, 0, 1, 2, 1] },
  { name: 'Laplacian', what: 'outlines', w: [0, 1, 0, 1, -4, 1, 0, 1, 0] },
]
const kIdx = ref(0) // default: "sum" (all weights 1)
const kernel = computed(() => KERNELS[kIdx.value].w)

const stride = ref(1)
const dil = ref(1)
const span = computed(() => dil.value * (K - 1) + 1) // input area covered by the 3x3 kernel
const OUT = computed(() => Math.floor((IN - span.value) / stride.value) + 1)

// input index of tap j (0..8) for output cell o
function tap(o: number, j: number) {
  const r = Math.floor(o / OUT.value) * stride.value + Math.floor(j / K) * dil.value
  const c = (o % OUT.value) * stride.value + (j % K) * dil.value
  return r * IN + c
}
const output = computed(() => Array.from({ length: OUT.value ** 2 }, (_, o) => {
  let s = 0
  for (let j = 0; j < K * K; j++) s += kernel.value[j] * input.value[tap(o, j)]
  return s
}))
const outMax = computed(() => Math.max(1, ...output.value.map(Math.abs)))

// ---- sliding state ----
const revealed = ref(-1) // output cells computed so far by play / step (in order)
const picked = ref(new Set<number>()) // output cells revealed individually by clicking
const selected = ref(-1) // last clicked output cell: the window stays there
const hoverOut = ref(-1)
const shown = (o: number) => o <= revealed.value || picked.value.has(o)
const pos = computed(() => (hoverOut.value >= 0 ? hoverOut.value : selected.value >= 0 ? selected.value : Math.max(0, revealed.value)))
const pr = computed(() => Math.floor(pos.value / OUT.value))
const pc = computed(() => pos.value % OUT.value)
const r0 = computed(() => pr.value * stride.value) // window origin in the input
const c0 = computed(() => pc.value * stride.value)
const active = computed(() => revealed.value >= 0 || hoverOut.value >= 0 || selected.value >= 0)
const last = computed(() => OUT.value ** 2 - 1)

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
  }, 650)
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
  picked.value = new Set(picked.value).add(o) // reveal only this cell
  selected.value = o
}
function toggle(i: number) {
  input.value[i] = 1 - input.value[i]
}
watch([stride, dil], reset)
onSlideLeave(stop)
onBeforeUnmount(stop)

// window terms for the written-out sum
const terms = computed(() => Array.from({ length: K * K }, (_, j) => ({ x: input.value[tap(pos.value, j)], w: kernel.value[j] })))

// ---- layout ----
const IC = 31 // input cell
const IX = 0
const IY = 40
const IS = IN * IC // 279
const KC = 34
const KX = 312
const KY = 72
const OX = 452
const OW = 188 // width available for the output grid
const OC = computed(() => Math.min(38, Math.floor(OW / OUT.value)))
const OY = computed(() => IY + (IS - 34 - OUT.value * OC.value) / 2)
const tapX = (j: number) => IX + (c0.value + (j % K) * dil.value) * IC
const tapY = (j: number) => IY + (r0.value + Math.floor(j / K) * dil.value) * IC

const CHIPW = [52, 78, 78, 92]
const CHIPX = CHIPW.map((_, k) => 236 + CHIPW.slice(0, k).reduce((a, b) => a + b + 6, 0))

const BLUE = '#00457c'
const ORANGE = '#ff7900'
function diverging(v: number, max: number) {
  const t = Math.min(1, Math.abs(v) / max)
  const [r, g, b] = v >= 0 ? [255, 121, 0] : [0, 69, 124]
  const mix = (c: number) => Math.round(255 + (c - 255) * t)
  return `rgb(${mix(r)}, ${mix(g)}, ${mix(b)})`
}
const sgn = (v: number) => (v < 0 ? `(−${-v})` : `${v}`)
const wFill = (w: number) => (w < 0 ? BLUE : w > 0 ? '#b35500' : '#9aa3ab')

const buttons = computed(() => [
  { x: 0, w: 82, label: playing.value ? '■ pause' : '▶ play', fn: play, accent: true },
  { x: 88, w: 66, label: 'step ›', fn: () => { stop(); step() } },
  { x: 160, w: 66, label: 'reset', fn: reset },
])
const SEL = [
  { name: 'stride', y: KY + K * KC + 30, model: stride },
  { name: 'dilation', y: KY + K * KC + 62, model: dil },
]
</script>

<template>
  <svg class="conv-slide" viewBox="0 0 640 424" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="A 3 by 3 kernel slides over a 9 by 9 input; stride and dilation can be changed">
    <!-- headers -->
    <text :x="IX" y="22" class="hd">input <tspan class="sub">9 × 9 · click pixels to toggle</tspan></text>
    <text :x="KX + K * KC / 2" :y="KY - 30" class="hd" text-anchor="middle">kernel <tspan class="sub">3 × 3</tspan></text>
    <text :x="KX + K * KC / 2" :y="KY - 10" class="kname" text-anchor="middle">{{ KERNELS[kIdx].name }}: {{ KERNELS[kIdx].what }}</text>
    <text :x="OX" y="22" class="hd">output <tspan class="sub">{{ OUT }} × {{ OUT }}</tspan></text>

    <!-- input -->
    <g v-for="(v, i) in input" :key="`i${i}`" style="cursor:pointer" @click="toggle(i)">
      <rect :x="IX + (i % IN) * IC" :y="IY + Math.floor(i / IN) * IC" :width="IC" :height="IC" :fill="v ? '#5f6368' : '#fff'" stroke="#c9ced3" />
      <text :x="IX + (i % IN) * IC + IC / 2" :y="IY + Math.floor(i / IN) * IC + IC / 2 + 5" text-anchor="middle" class="val in" :fill="v ? '#fff' : '#b4bac0'">{{ v }}</text>
    </g>
    <!-- current window: the 9 taps (spread out when dilated) + the area they cover -->
    <template v-if="active">
      <rect
        :x="IX + c0 * IC" :y="IY + r0 * IC" :width="span * IC" :height="span * IC" fill="none" :stroke="ORANGE"
        :stroke-width="dil > 1 ? 2 : 4" :stroke-dasharray="dil > 1 ? '6 4' : 'none'" rx="3" class="win"
      />
      <template v-if="dil > 1">
        <rect v-for="j in K * K" :key="`tp${j}`" :x="tapX(j - 1) + 1.5" :y="tapY(j - 1) + 1.5" :width="IC - 3" :height="IC - 3" fill="none" :stroke="ORANGE" stroke-width="3" rx="2" class="win" />
      </template>
      <text
        v-for="(w, j) in kernel" :key="`kw${j}`" :x="tapX(j) + IC - 2" :y="tapY(j) + IC - 3"
        text-anchor="end" class="kw" :fill="wFill(w)"
      >×{{ w }}</text>
      <!-- connectors window → output cell -->
      <line :x1="IX + (c0 + span) * IC" :y1="IY + r0 * IC" :x2="OX + pc * OC" :y2="OY + pr * OC" :stroke="ORANGE" stroke-width="1.5" stroke-dasharray="4 3" class="win" />
      <line :x1="IX + (c0 + span) * IC" :y1="IY + (r0 + span) * IC" :x2="OX + pc * OC" :y2="OY + (pr + 1) * OC" :stroke="ORANGE" stroke-width="1.5" stroke-dasharray="4 3" class="win" />
    </template>

    <!-- kernel -->
    <text :x="KX - 18" :y="KY + K * KC / 2 + 8" text-anchor="middle" class="op">∗</text>
    <g v-for="(w, j) in kernel" :key="`k${j}`">
      <rect :x="KX + (j % K) * KC" :y="KY + Math.floor(j / K) * KC" :width="KC" :height="KC" :fill="diverging(w, 4)" stroke="#9aa3ab" />
      <text :x="KX + (j % K) * KC + KC / 2" :y="KY + Math.floor(j / K) * KC + KC / 2 + 6" text-anchor="middle" class="val" :fill="Math.abs(w) >= 3 ? '#fff' : '#1f2328'">{{ w }}</text>
    </g>
    <rect :x="KX" :y="KY" :width="K * KC" :height="K * KC" fill="none" stroke="#5f6368" stroke-width="1.5" />
    <text :x="OX - 20" :y="KY + K * KC / 2 + 8" text-anchor="middle" class="op">=</text>

    <!-- stride / dilation -->
    <g v-for="s in SEL" :key="s.name">
      <text :x="KX - 18" :y="s.y + 17" class="lbl">{{ s.name }}</text>
      <g v-for="v in [1, 2]" :key="v" class="chip" :class="{ on: s.model.value === v }" @click="s.model.value = v">
        <rect :x="KX + 48 + (v - 1) * 36" :y="s.y" width="32" height="24" rx="12" />
        <text :x="KX + 64 + (v - 1) * 36" :y="s.y + 17" text-anchor="middle">{{ v }}</text>
      </g>
    </g>
    <text :x="KX - 18" :y="KY + K * KC + 116" class="note">window covers <tspan font-weight="700">{{ span }} × {{ span }}</tspan> px</text>
    <text :x="KX - 18" :y="KY + K * KC + 134" class="note">moves <tspan font-weight="700">{{ stride }}</tspan> px per step</text>

    <!-- output -->
    <g v-for="(v, o) in output" :key="`o${OUT}-${o}`" style="cursor:pointer" @mouseenter="hoverOut = o" @mouseleave="hoverOut = -1" @click="clickOut(o)">
      <rect
        :x="OX + (o % OUT) * OC" :y="OY + Math.floor(o / OUT) * OC" :width="OC" :height="OC"
        :fill="shown(o) ? diverging(v, outMax) : '#f6f7f8'" stroke="#c9ced3"
      />
      <text
        v-if="shown(o)" :x="OX + (o % OUT) * OC + OC / 2" :y="OY + Math.floor(o / OUT) * OC + OC / 2 + (OC >= 34 ? 6 : 5)"
        text-anchor="middle" class="val" :style="{ fontSize: OC >= 34 ? '17px' : '14px' }" :fill="Math.abs(v) / outMax > 0.6 ? '#fff' : '#1f2328'"
      >{{ v }}</text>
    </g>
    <rect v-if="active" :x="OX + pc * OC" :y="OY + pr * OC" :width="OC" :height="OC" fill="none" :stroke="ORANGE" stroke-width="4" rx="2" class="win" />
    <!-- output size formula -->
    <text :x="OX" :y="IY + IS - 22" class="note">size = ⌊(n − d·(k−1) − 1) / s⌋ + 1</text>
    <text :x="OX" :y="IY + IS - 4" class="note">= ⌊(9 − {{ dil }}·2 − 1) / {{ stride }}⌋ + 1 = <tspan font-weight="700">{{ OUT }}</tspan></text>

    <!-- written-out sum -->
    <template v-if="active">
      <text x="0" :y="IY + IS + 30" class="calc"><tspan class="sub">output[{{ pr }}, {{ pc }}] = Σ (window ⊙ kernel)</tspan></text>
      <text x="0" :y="IY + IS + 54" class="calc">
        <tspan>= </tspan>
        <template v-for="(t, j) in terms" :key="`t${j}`">
          <tspan v-if="j > 0"> + </tspan><tspan :fill="t.x ? '#1f2328' : '#9aa3ab'">{{ t.x }}</tspan><tspan fill="#9aa3ab">·</tspan><tspan :fill="wFill(t.w)">{{ sgn(t.w) }}</tspan>
        </template>
        <tspan> = </tspan><tspan font-weight="700">{{ output[pos] }}</tspan>
      </text>
    </template>
    <text v-else x="0" :y="IY + IS + 42" class="sub">press ▶ play: the kernel slides over every position, multiplies and sums</text>

    <!-- controls -->
    <g v-for="b in buttons" :key="b.x" class="btn" :class="{ accent: b.accent }" @click="b.fn">
      <rect :x="b.x" :y="IY + IS + 72" :width="b.w" height="26" rx="6" />
      <text :x="b.x + b.w / 2" :y="IY + IS + 90" text-anchor="middle">{{ b.label }}</text>
    </g>
    <!-- kernel choice -->
    <g v-for="(kk, k) in KERNELS" :key="kk.name" class="chip" :class="{ on: k === kIdx }" @click="kIdx = k">
      <rect :x="CHIPX[k]" :y="IY + IS + 73" :width="CHIPW[k]" height="24" rx="12" />
      <text :x="CHIPX[k] + CHIPW[k] / 2" :y="IY + IS + 90" text-anchor="middle">{{ kk.name }}</text>
    </g>
  </svg>
</template>

<style scoped>
.conv-slide { user-select: none; overflow: visible; }
.hd { font-size: 20px; font-weight: 700; fill: #005172; }
.sub { font-size: 15px; font-weight: 400; fill: #5f6368; }
.kname { font-size: 13px; font-weight: 600; fill: #b35500; }
.lbl { font-size: 15px; font-weight: 700; fill: #005172; }
.note { font-size: 13.5px; fill: #5f6368; }
.val { font-size: 17px; font-weight: 600; font-family: ui-monospace, Menlo, monospace; }
.val.in { font-size: 14px; }
.kw { font-size: 10.5px; font-weight: 700; font-family: ui-monospace, Menlo, monospace; paint-order: stroke; stroke: #fff; stroke-width: 3px; }
.op { font-size: 30px; fill: #005172; }
.calc { font-size: 16.5px; fill: #1f2328; }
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

<!--
RNN on BasicMotions (68 parameters, 100 % test accuracy): h_t = tanh(W x_t + U h_{t-1} + b) with 4 hidden units,
read out from the mean of h_1..h_t → linear 4 → 4 → softmax. Play through the recording: the hidden state is updated
step by step with the SAME weights W, U, b (weight sharing over time); the prediction "so far" builds up evidence.
Right: the cell at the current step with the actual numbers (x_t, W, U, h_{t-1}, h_t).
Model: lib/basicMotions.ts (scripts/train-basicmotions.py).
-->
<script setup lang="ts">
import { onSlideLeave } from '@slidev/client'
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { BY_CLASS, CH, CHANNELS, CLASSES, H, recording, rnn, rnnU, rnnW, T } from '../../lib/basicMotions'
import RecordingPicker from './RecordingPicker.vue'

const rec = ref(BY_CLASS[1][0]) // start with running
const x = computed(() => recording(rec.value))
const out = computed(() => rnn(x.value))
const t = ref(T - 1)
const pNow = computed(() => out.value.pSoFar[t.value])
const pred = computed(() => pNow.value.indexOf(Math.max(...pNow.value)))

// ---- playback ----
let timer: ReturnType<typeof setInterval> | undefined
const playing = ref(false)
function stop() {
  clearInterval(timer)
  playing.value = false
}
function play() {
  if (playing.value) return stop()
  if (t.value >= T - 1) t.value = 0
  playing.value = true
  timer = setInterval(() => {
    if (t.value >= T - 1) return stop()
    t.value++
  }, 70)
}
function step() {
  stop()
  t.value = Math.min(T - 1, t.value + 1)
}
function reset() {
  stop()
  t.value = 0
}
watch(rec, () => { stop(); t.value = T - 1 })
onSlideLeave(stop)
onBeforeUnmount(stop)

// ---- layout ----
const LX = 46
const CW = 4 // px per time step
const tx = (s: number) => LX + s * CW
const IY = 16
const IRH = 10
const HY = IY + CH * IRH + 30
const HRH = 13
const PY = HY + H * HRH + 30
const PH = 58
const CLS_COL = ['#8e44ad', '#d62728', '#7f7f7f', '#17a34a']

function div(v: number, s: number) {
  const a = Math.max(-1, Math.min(1, v / s))
  const [r, g, b] = a >= 0 ? [255, 121, 0] : [0, 69, 124]
  const m = Math.abs(a)
  return `rgb(${Math.round(255 + (r - 255) * m)}, ${Math.round(255 + (g - 255) * m)}, ${Math.round(255 + (b - 255) * m)})`
}
const wMax = Math.max(...Array.from(rnnW, Math.abs))
const uMax = Math.max(...Array.from(rnnU, Math.abs))
const probPaths = computed(() => CLASSES.map((_, k) =>
  out.value.pSoFar.slice(0, t.value + 1).map((p, s) => `${s ? 'L' : 'M'}${tx(s + 0.5).toFixed(1)} ${(PY + PH - p[k] * PH).toFixed(1)}`).join(' ')))
const xt = computed(() => Array.from({ length: CH }, (_, c) => x.value[c * T + t.value]))
const ht = computed(() => Array.from({ length: H }, (_, j) => out.value.h[j * T + t.value]))
const hprev = computed(() => Array.from({ length: H }, (_, j) => (t.value > 0 ? out.value.h[j * T + t.value - 1] : 0)))

// cell diagram (right)
const RX = 500
const C = 13
function pFill(p: number) {
  return `rgb(${Math.round(255 - 211 * p)}, ${Math.round(255 - 95 * p)}, ${Math.round(255 - 211 * p)})`
}
</script>

<template>
  <div class="rnnd">
    <div class="top">
      <RecordingPicker v-model="rec" />
      <span class="ctl">
        <button class="btn accent" @click="play">{{ playing ? '■ pause' : '▶ play' }}</button>
        <button class="btn" @click="step">step ›</button>
        <button class="btn" @click="reset">reset</button>
        <input v-model.number="t" type="range" min="0" :max="T - 1" class="slider" @input="stop" @keydown.stop>
        <span>t = <b>{{ ((t + 1) / 10).toFixed(1) }} s</b></span>
      </span>
    </div>
    <svg viewBox="0 0 900 270" class="svg">
      <!-- input heatmap -->
      <text :x="LX" :y="IY - 5" class="hd">input xₜ <tspan class="sub">6 sensor channels, 100 steps</tspan></text>
      <g v-for="c in CH" :key="`i${c}`">
        <text :x="LX - 4" :y="IY + (c - 0.5) * IRH + 3" class="lbl" text-anchor="end">{{ CHANNELS[c - 1] }}</text>
        <rect v-for="s in T" :key="s" :x="tx(s - 1)" :y="IY + (c - 1) * IRH" :width="CW + 0.2" :height="IRH" :fill="div(x[(c - 1) * T + s - 1], 2.5)" />
      </g>
      <!-- hidden state -->
      <text :x="LX" :y="HY - 5" class="hd">hidden state hₜ <tspan class="sub">4 units, updated step by step</tspan></text>
      <g v-for="j in H" :key="`h${j}`">
        <text :x="LX - 4" :y="HY + (j - 0.5) * HRH + 3" class="lbl" text-anchor="end">h{{ j }}</text>
        <rect
          v-for="s in T" :key="s" :x="tx(s - 1)" :y="HY + (j - 1) * HRH" :width="CW + 0.2" :height="HRH"
          :fill="s - 1 <= t ? div(out.h[(j - 1) * T + s - 1], 1) : '#f1f3f5'"
        />
      </g>
      <!-- prediction so far -->
      <text :x="LX" :y="PY - 5" class="hd">prediction so far <tspan class="sub">from the mean of h₁ … hₜ</tspan></text>
      <rect :x="LX" :y="PY" :width="T * CW" :height="PH" fill="#fafbfc" stroke="#e3e6e9" />
      <path v-for="(c, k) in CLASSES" :key="c" :d="probPaths[k]" fill="none" :stroke="CLS_COL[k]" stroke-width="1.8" />
      <text :x="LX - 4" :y="PY + 4" class="ax" text-anchor="end">1</text>
      <text :x="LX - 4" :y="PY + PH" class="ax" text-anchor="end">0</text>
      <!-- time cursor -->
      <line :x1="tx(t + 0.5)" :x2="tx(t + 0.5)" :y1="IY - 2" :y2="PY + PH + 2" stroke="#ff7900" stroke-width="1.5" />

      <!-- ===== the RNN cell at step t ===== -->
      <text :x="RX" :y="IY - 5" class="hd">one step: hₜ = tanh(W xₜ + U hₜ₋₁ + b)</text>
      <!-- W x_t -->
      <text :x="RX + 3 * C" :y="IY + 14" class="sub" text-anchor="middle">W (4 × 6)</text>
      <rect
        v-for="i in H * CH" :key="`w${i}`" :x="RX + ((i - 1) % CH) * C" :y="IY + 20 + Math.floor((i - 1) / CH) * C" :width="C" :height="C"
        :fill="div(rnnW[i - 1], wMax)" stroke="#e3e6e9" stroke-width="0.4"
      />
      <text :x="RX + CH * C + 10" :y="IY + 20 + 2 * C + 4" class="op">·</text>
      <text :x="RX + CH * C + 26" :y="IY + 14" class="sub" text-anchor="middle">xₜ</text>
      <rect v-for="c in CH" :key="`x${c}`" :x="RX + CH * C + 20" :y="IY + 20 + (c - 1) * C * 0.67" :width="C" :height="C * 0.67" :fill="div(xt[c - 1], 2.5)" stroke="#e3e6e9" stroke-width="0.4" />
      <text :x="RX + CH * C + 44" :y="IY + 20 + 2 * C + 4" class="op">+</text>
      <!-- U h_{t-1} -->
      <text :x="RX + CH * C + 60 + 2 * C - 4" :y="IY + 14" class="sub" text-anchor="middle">U (4 × 4)</text>
      <rect
        v-for="i in H * H" :key="`u${i}`" :x="RX + CH * C + 60 + ((i - 1) % H) * C" :y="IY + 20 + Math.floor((i - 1) / H) * C" :width="C" :height="C"
        :fill="div(rnnU[i - 1], uMax)" stroke="#e3e6e9" stroke-width="0.4"
      />
      <text :x="RX + CH * C + 60 + H * C + 6" :y="IY + 20 + 2 * C + 4" class="op">·</text>
      <text :x="RX + CH * C + 60 + H * C + 22" :y="IY + 14" class="sub" text-anchor="middle">hₜ₋₁</text>
      <rect v-for="j in H" :key="`hp${j}`" :x="RX + CH * C + 60 + H * C + 16" :y="IY + 20 + (j - 1) * C" :width="C" :height="C" :fill="div(hprev[j - 1], 1)" stroke="#9aa3ab" stroke-width="0.6" />
      <!-- → h_t -->
      <text :x="RX + CH * C + 60 + H * C + 42" :y="IY + 20 + 2 * C + 4" class="sub">→ tanh →</text>
      <text :x="RX + CH * C + 60 + H * C + 104" :y="IY + 14" class="sub" text-anchor="middle">hₜ</text>
      <rect v-for="j in H" :key="`ht${j}`" :x="RX + CH * C + 60 + H * C + 98" :y="IY + 20 + (j - 1) * C" :width="C" :height="C" :fill="div(ht[j - 1], 1)" stroke="#1f2328" stroke-width="1" />
      <!-- recurrence arrow: h_t is fed back as h_{t-1} -->
      <path
        :d="`M${RX + CH * C + 60 + H * C + 104} ${IY + 20 + H * C + 2} C ${RX + CH * C + 60 + H * C + 104} ${IY + 20 + H * C + 26}, ${RX + CH * C + 60 + H * C + 22} ${IY + 20 + H * C + 26}, ${RX + CH * C + 60 + H * C + 22} ${IY + 20 + H * C + 4}`"
        fill="none" stroke="#ff7900" stroke-width="1.5" marker-end="url(#rn-arrow)"
      />
      <text :x="RX + CH * C + 60 + H * C + 63" :y="IY + 20 + H * C + 32" class="sub" text-anchor="middle" fill="#b35500">next step</text>
      <text :x="RX" :y="IY + 128" class="note">The same W, U, b at every time step: weight sharing over time.</text>

      <!-- output: mean of h → linear → softmax -->
      <text :x="RX" :y="PY - 5" class="hd">mean(h₁ … hₜ) → linear 4 → 4 → softmax</text>
      <g v-for="(c, k) in CLASSES" :key="`o${c}`">
        <circle :cx="RX + 26 + k * 96" :cy="PY + 22" r="16" :fill="pFill(pNow[k])" :stroke="k === pred ? '#1e7a1e' : CLS_COL[k]" :stroke-width="k === pred ? 2.5 : 1.2" />
        <text :x="RX + 26 + k * 96" :y="PY + 26" text-anchor="middle" class="pct">{{ Math.round(pNow[k] * 100) }}%</text>
        <text :x="RX + 26 + k * 96" :y="PY + 52" text-anchor="middle" class="cls" :fill="CLS_COL[k]" :font-weight="k === pred ? 700 : 400">{{ c }}</text>
      </g>

      <defs>
        <marker id="rn-arrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto">
          <path d="M0 0 L10 5 L0 10 Z" fill="#ff7900" />
        </marker>
      </defs>
    </svg>
  </div>
</template>

<style scoped>
.rnnd { display: flex; flex-direction: column; gap: 4px; user-select: none; }
.top { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; font-size: 11px; }
.ctl { display: inline-flex; align-items: center; gap: 4px; color: #5f6368; }
.btn { font: 600 10.5px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c; border-radius: 5px; padding: 1px 7px; cursor: pointer; }
.btn.accent { color: #b35500; background: #fff1e5; border-color: #b35500; }
.slider { width: 110px; accent-color: #ff7900; }
.svg { width: 100%; height: auto; }
.hd { font-size: 12px; font-weight: 700; fill: #00457c; }
.sub { font-size: 10px; font-weight: 400; fill: #5f6368; }
.lbl { font-size: 9px; fill: #5f6368; }
.ax { font-size: 9px; fill: #8a9096; }
.op { font-size: 16px; font-weight: 700; fill: #00457c; }
.note { font-size: 10.5px; fill: #5f6368; font-style: italic; }
.pct { font-size: 9.5px; font-weight: 700; fill: #1f2328; }
.cls { font-size: 11px; }
</style>

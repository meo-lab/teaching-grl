<!--
From a linear layer to an RNN, written out with numbers on a BasicMotions recording.
Top: 8 time steps of the recording as a 6 x 8 matrix (columns = time steps x_t); RNN mode adds the hidden states h_t (4 x 8).
Bottom: the computation for the current step t with the actual weights and values:
  linear: ŷ_t = softmax(W x_t + b)
  RNN:    h_t = tanh(W x_t + U h_{t-1} + b),  ŷ_t = softmax(V h_t + c)
x_t (orange) and h_{t-1} (blue) are outlined in the matrices and in the equation. Step / play / slider move t.
Models: lib/basicMotions.ts (linearSteps / rnnSteps), trained by scripts/train-basicmotions-steps.py.
-->
<script setup lang="ts">
import { onSlideLeave } from '@slidev/client'
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import {
  ACC_LINEAR, ACC_RNN, BY_CLASS, CH, CHANNELS, CLASSES, LABELS, linearSteps, recording, rnnSteps,
  stepLinB, stepLinW, stepRnnB, stepRnnU, stepRnnW, T,
} from '../../lib/basicMotions'
import RecordingPicker from './RecordingPicker.vue'

const mode = ref<'linear' | 'rnn'>('linear')
const rec = ref(BY_CLASS[1][0]) // running
const x = computed(() => recording(rec.value))
const lin = computed(() => linearSteps(x.value))
const rnn = computed(() => rnnSteps(x.value))
const probs = computed(() => (mode.value === 'linear' ? lin.value : rnn.value.p))
const t = ref(12)
const truth = computed(() => LABELS[rec.value])
const argmax = (p: number[]) => p.indexOf(Math.max(...p))
const acc = computed(() => {
  const a = mode.value === 'linear' ? ACC_LINEAR : ACC_RNN
  return Math.round(a.reduce((p, q) => p + q, 0) / a.length * 100)
})

// visible window: 8 steps, t is the 6th column where possible
const NV = 8
const t0 = computed(() => Math.max(0, Math.min(T - NV, t.value - 5)))
const cols = computed(() => Array.from({ length: NV }, (_, i) => t0.value + i))

// numbers for the equation
const xt = computed(() => Array.from({ length: CH }, (_, c) => x.value[c * T + t.value]))
const hPrev = computed(() => (t.value > 0 ? rnn.value.h[t.value - 1] : [0, 0, 0, 0]))
const hNow = computed(() => rnn.value.h[t.value])
const Wm = computed(() => (mode.value === 'linear' ? stepLinW : stepRnnW))
const bv = computed(() => Array.from(mode.value === 'linear' ? stepLinB : stepRnnB))
const preAct = computed(() => Array.from({ length: 4 }, (_, j) => {
  let s = bv.value[j]
  for (let c = 0; c < CH; c++) s += Wm.value[j * CH + c] * xt.value[c]
  if (mode.value === 'rnn') for (let i = 0; i < 4; i++) s += stepRnnU[j * 4 + i] * hPrev.value[i]
  return s
}))
const pNow = computed(() => probs.value[t.value])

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
  }, 450)
}
function stepBy(d: number) {
  stop()
  t.value = Math.max(0, Math.min(T - 1, t.value + d))
}
watch([rec, mode], () => stop())
onSlideLeave(stop)
onBeforeUnmount(stop)

// ---- layout ----
const MX = 70 // matrix left
const CW = 44 // column width
const RH = 14 // row height
const XY = 18 // X matrix top
const HY = XY + CH * RH + 12 // h matrix top
const PY = HY + 4 * RH + 8 // prediction row
const EY = 222 // equation top
const EC = 31 // equation cell width
const ER = 15 // equation row height
const CLS_COL = ['#8e44ad', '#d62728', '#7f7f7f', '#17a34a']
const f2 = (v: number) => (v >= 0 ? ' ' : '') + v.toFixed(2)
function div(v: number, s: number) {
  const a = Math.max(-1, Math.min(1, v / s))
  const [r, g, b] = a >= 0 ? [255, 121, 0] : [0, 69, 124]
  const m = Math.abs(a) * 0.75
  return `rgb(${Math.round(255 + (r - 255) * m)}, ${Math.round(255 + (g - 255) * m)}, ${Math.round(255 + (b - 255) * m)})`
}
const wS = computed(() => Math.max(...Array.from(Wm.value, Math.abs)))
const uS = Math.max(...Array.from(stepRnnU, Math.abs))

// equation x-positions (computed left to right)
const eq = computed(() => {
  const rnnMode = mode.value === 'rnn'
  let cx = 0
  const at = (w: number) => { const v = cx; cx += w; return v }
  const pos: Record<string, number> = {}
  pos.lhs = at(rnnMode ? 66 : 40) // "hₜ = tanh(" or "z = ("
  pos.W = at(6 * EC + 6)
  pos.dot1 = at(12)
  pos.x = at(EC + 14)
  if (rnnMode) {
    pos.plus1 = at(16)
    pos.U = at(4 * EC + 6)
    pos.dot2 = at(12)
    pos.h = at(EC + 14)
  }
  pos.plus2 = at(16)
  pos.b = at(EC + 10)
  pos.close = at(rnnMode ? 26 : 22) // ") ="
  pos.res = at(EC + 14)
  pos.arrow = at(rnnMode ? 104 : 72) // "→ softmax(V hₜ + c) →" / "→ softmax →"
  pos.y = at(110)
  pos.width = cx
  return pos
})
const EX = computed(() => Math.max(4, (900 - eq.value.width) / 2))
</script>

<template>
  <div class="rintro">
    <div class="top">
      <span class="modes">
        <button class="chip" :class="{ on: mode === 'linear' }" @click="mode = 'linear'">linear layer (no memory)</button>
        <button class="chip" :class="{ on: mode === 'rnn' }" @click="mode = 'rnn'">RNN (with memory)</button>
      </span>
      <RecordingPicker v-model="rec" />
    </div>
    <div class="top">
      <span class="ctl">
        <button class="btn" @click="stepBy(-1)">‹ t − 1</button>
        <button class="btn" @click="stepBy(1)">t + 1 ›</button>
        <button class="btn accent" @click="play">{{ playing ? '■ pause' : '▶ play' }}</button>
        <input v-model.number="t" type="range" min="0" :max="T - 1" class="slider" @input="stop" @keydown.stop>
        <span>t = <b>{{ t + 1 }}</b> ({{ ((t + 1) / 10).toFixed(1) }} s)</span>
      </span>
      <span class="score">true: <b :style="{ color: CLS_COL[truth] }">{{ CLASSES[truth] }}</b> · test accuracy over all steps: {{ acc }} %</span>
    </div>

    <svg viewBox="0 0 900 318" class="svg">
      <!-- ===== data window: X (6 x 8) ===== -->
      <text :x="MX - 8" :y="XY - 5" class="lbl" text-anchor="end">t =</text>
      <text v-for="(s, i) in cols" :key="`c${s}`" :x="MX + i * CW + CW / 2" :y="XY - 5" class="tcol" text-anchor="middle" :font-weight="s === t ? 700 : 400">{{ s + 1 }}</text>
      <g v-for="c in CH" :key="`x${c}`">
        <text :x="MX - 8" :y="XY + (c - 0.5) * RH + 3.5" class="lbl" text-anchor="end">{{ CHANNELS[c - 1] }}</text>
        <g v-for="(s, i) in cols" :key="s">
          <rect :x="MX + i * CW" :y="XY + (c - 1) * RH" :width="CW" :height="RH" :fill="div(x[(c - 1) * T + s], 2.5)" stroke="#fff" stroke-width="0.6" />
          <text :x="MX + i * CW + CW / 2" :y="XY + (c - 0.5) * RH + 3.5" class="num" text-anchor="middle">{{ f2(x[(c - 1) * T + s]) }}</text>
        </g>
      </g>
      <text :x="MX + NV * CW + 8" :y="XY + 3 * RH + 4" class="side">X: one column xₜ ∈ ℝ⁶ per time step</text>
      <text :x="MX - 30" :y="XY + 3 * RH + 4" class="dots" text-anchor="end">{{ t0 > 0 ? '…' : '' }}</text>
      <rect :x="MX + (t - t0) * CW" :y="XY - 1" :width="CW" :height="CH * RH + 2" fill="none" stroke="#ff7900" stroke-width="2.5" />

      <!-- ===== hidden states H (4 x 8), RNN only ===== -->
      <template v-if="mode === 'rnn'">
        <g v-for="j in 4" :key="`h${j}`">
          <text :x="MX - 8" :y="HY + (j - 0.5) * RH + 3.5" class="lbl" text-anchor="end">h{{ j }}</text>
          <g v-for="(s, i) in cols" :key="s">
            <rect :x="MX + i * CW" :y="HY + (j - 1) * RH" :width="CW" :height="RH" :fill="s <= t ? div(rnn.h[s][j - 1], 1) : '#f6f7f8'" stroke="#fff" stroke-width="0.6" />
            <text v-if="s <= t" :x="MX + i * CW + CW / 2" :y="HY + (j - 0.5) * RH + 3.5" class="num" text-anchor="middle">{{ f2(rnn.h[s][j - 1]) }}</text>
          </g>
        </g>
        <text :x="MX + NV * CW + 8" :y="HY + 2 * RH + 4" class="side">H: hidden state hₜ ∈ ℝ⁴, computed step by step</text>
        <rect v-if="t > 0 && t - 1 >= t0" :x="MX + (t - 1 - t0) * CW" :y="HY - 1" :width="CW" :height="4 * RH + 2" fill="none" stroke="#00457c" stroke-width="2.5" />
        <rect :x="MX + (t - t0) * CW" :y="HY - 1" :width="CW" :height="4 * RH + 2" fill="none" stroke="#1f2328" stroke-width="1.2" stroke-dasharray="3 2" />
      </template>
      <text v-else :x="MX + NV * CW / 2" :y="HY + 2 * RH + 4" class="hint" text-anchor="middle">no hidden state: every column is classified on its own</text>

      <!-- ===== predicted activity per step ===== -->
      <text :x="MX - 8" :y="PY + 11" class="lbl" text-anchor="end">ŷ</text>
      <g v-for="(s, i) in cols" :key="`p${s}`">
        <rect v-if="s <= t" :x="MX + i * CW + 1" :y="PY" :width="CW - 2" height="16" rx="3" :fill="CLS_COL[argmax(probs[s])]" :style="{ fillOpacity: 0.25 + 0.75 * Math.max(...probs[s]) }" />
        <text v-if="s <= t" :x="MX + i * CW + CW / 2" :y="PY + 11.5" class="pc" text-anchor="middle">{{ CLASSES[argmax(probs[s])].slice(0, 5) }}</text>
      </g>
      <text :x="MX + NV * CW + 8" :y="PY + 11" class="side">predicted activity at each step</text>

      <!-- ===== the computation at step t ===== -->
      <g :transform="`translate(${EX} ${EY})`">
        <text :x="eq.lhs" :y="2 * ER + 4" class="eqt" text-anchor="start">{{ mode === 'rnn' ? 'hₜ = tanh(' : 'z = (' }}</text>
        <!-- W -->
        <text :x="eq.W + 3 * EC + 3" y="-4" class="mlab" text-anchor="middle">W (4 × 6)</text>
        <g v-for="i in 4 * CH" :key="`w${i}`">
          <rect :x="eq.W + 3 + ((i - 1) % CH) * EC" :y="Math.floor((i - 1) / CH) * ER" :width="EC" :height="ER" :fill="div(Wm[i - 1], wS)" stroke="#fff" stroke-width="0.6" />
          <text :x="eq.W + 3 + ((i - 1) % CH) * EC + EC / 2" :y="Math.floor((i - 1) / CH) * ER + 10.5" class="num" text-anchor="middle">{{ f2(Wm[i - 1]) }}</text>
        </g>
        <text :x="eq.dot1 + 4" :y="2 * ER + 4" class="eqt">·</text>
        <!-- x_t -->
        <text :x="eq.x + EC / 2 + 4" y="-4" class="mlab" text-anchor="middle" fill="#b35500">xₜ</text>
        <g v-for="c in CH" :key="`xe${c}`">
          <rect :x="eq.x + 4" :y="(c - 1) * ER * 0.67 - ER" :width="EC" :height="ER * 0.67" :fill="div(xt[c - 1], 2.5)" stroke="#fff" stroke-width="0.6" />
          <text :x="eq.x + 4 + EC / 2" :y="(c - 1) * ER * 0.67 - ER + 7.5" class="num small" text-anchor="middle">{{ f2(xt[c - 1]) }}</text>
        </g>
        <rect :x="eq.x + 4" :y="-ER - 1" :width="EC" :height="CH * ER * 0.67 + 2" fill="none" stroke="#ff7900" stroke-width="2" />
        <template v-if="mode === 'rnn'">
          <text :x="eq.plus1 + 3" :y="2 * ER + 4" class="eqt">+</text>
          <!-- U -->
          <text :x="eq.U + 2 * EC + 3" y="-4" class="mlab" text-anchor="middle">U (4 × 4)</text>
          <g v-for="i in 16" :key="`u${i}`">
            <rect :x="eq.U + 3 + ((i - 1) % 4) * EC" :y="Math.floor((i - 1) / 4) * ER" :width="EC" :height="ER" :fill="div(stepRnnU[i - 1], uS)" stroke="#fff" stroke-width="0.6" />
            <text :x="eq.U + 3 + ((i - 1) % 4) * EC + EC / 2" :y="Math.floor((i - 1) / 4) * ER + 10.5" class="num" text-anchor="middle">{{ f2(stepRnnU[i - 1]) }}</text>
          </g>
          <text :x="eq.dot2 + 4" :y="2 * ER + 4" class="eqt">·</text>
          <!-- h_{t-1} -->
          <text :x="eq.h + EC / 2 + 4" y="-4" class="mlab" text-anchor="middle" fill="#00457c">hₜ₋₁</text>
          <g v-for="j in 4" :key="`hp${j}`">
            <rect :x="eq.h + 4" :y="(j - 1) * ER" :width="EC" :height="ER" :fill="div(hPrev[j - 1], 1)" stroke="#fff" stroke-width="0.6" />
            <text :x="eq.h + 4 + EC / 2" :y="(j - 1) * ER + 10.5" class="num" text-anchor="middle">{{ f2(hPrev[j - 1]) }}</text>
          </g>
          <rect :x="eq.h + 4" y="-1" :width="EC" :height="4 * ER + 2" fill="none" stroke="#00457c" stroke-width="2" />
        </template>
        <text :x="eq.plus2 + 3" :y="2 * ER + 4" class="eqt">+</text>
        <!-- b -->
        <text :x="eq.b + EC / 2" y="-4" class="mlab" text-anchor="middle">b</text>
        <g v-for="j in 4" :key="`b${j}`">
          <rect :x="eq.b" :y="(j - 1) * ER" :width="EC" :height="ER" :fill="div(bv[j - 1], wS)" stroke="#fff" stroke-width="0.6" />
          <text :x="eq.b + EC / 2" :y="(j - 1) * ER + 10.5" class="num" text-anchor="middle">{{ f2(bv[j - 1]) }}</text>
        </g>
        <text :x="eq.close + 2" :y="2 * ER + 4" class="eqt">) =</text>
        <!-- result: h_t (tanh) or z -->
        <text :x="eq.res + EC / 2 + 4" y="-4" class="mlab" text-anchor="middle">{{ mode === 'rnn' ? 'hₜ' : 'z' }}</text>
        <g v-for="j in 4" :key="`r${j}`">
          <rect :x="eq.res + 4" :y="(j - 1) * ER" :width="EC" :height="ER" :fill="div(mode === 'rnn' ? hNow[j - 1] : preAct[j - 1], mode === 'rnn' ? 1 : 3)" stroke="#fff" stroke-width="0.6" />
          <text :x="eq.res + 4 + EC / 2" :y="(j - 1) * ER + 10.5" class="num" text-anchor="middle">{{ f2(mode === 'rnn' ? hNow[j - 1] : preAct[j - 1]) }}</text>
        </g>
        <rect v-if="mode === 'rnn'" :x="eq.res + 4" y="-1" :width="EC" :height="4 * ER + 2" fill="none" stroke="#1f2328" stroke-width="1.2" stroke-dasharray="3 2" />
        <text :x="eq.arrow + 4" :y="2 * ER + 4" class="eqs">{{ mode === 'rnn' ? '→ softmax(V hₜ + c) →' : '→ softmax →' }}</text>
        <!-- ŷ_t -->
        <text :x="eq.y + 2" y="-4" class="mlab">ŷₜ</text>
        <g v-for="(c, k) in CLASSES" :key="`y${c}`">
          <rect :x="eq.y + 2" :y="k * ER" :width="34 * pNow[k] + 0.5" :height="ER - 2" :fill="CLS_COL[k]" />
          <text :x="eq.y + 40" :y="k * ER + 10" class="ycls" :font-weight="k === argmax(pNow) ? 700 : 400">{{ Math.round(pNow[k] * 100) }}% {{ c }}</text>
        </g>
      </g>
      <text x="450" :y="EY + 4 * ER + 26" class="foot" text-anchor="middle">{{ mode === 'rnn' ? 'The same W, U, b at every step. hₜ₋₁ carries everything seen so far.' : 'The same W, b at every step, but no connection between steps.' }}</text>
    </svg>
  </div>
</template>

<style scoped>
.rintro { display: flex; flex-direction: column; gap: 3px; user-select: none; }
.top { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; font-size: 11px; color: #5f6368; }
.modes { display: inline-flex; gap: 4px; }
.chip { font: 11px inherit; border: 1px solid #c9ced3; background: #fff; color: #5f6368; border-radius: 10px; padding: 1px 9px; cursor: pointer; }
.chip.on { background: #e8f0f8; border-color: #00457c; color: #00457c; font-weight: 700; }
.ctl { display: inline-flex; align-items: center; gap: 5px; }
.btn { font: 600 10.5px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c; border-radius: 5px; padding: 1px 7px; cursor: pointer; }
.btn.accent { color: #b35500; background: #fff1e5; border-color: #b35500; }
.slider { width: 110px; accent-color: #ff7900; }
.score { color: #1f2328; }
.svg { width: 100%; height: auto; }
.lbl { font-size: 9px; font-weight: 700; fill: #5f6368; }
.tcol { font-size: 9px; fill: #5f6368; }
.num { font-size: 8.5px; font-family: ui-monospace, Menlo, monospace; fill: #1f2328; white-space: pre; }
.num.small { font-size: 7px; }
.side { font-size: 10px; fill: #5f6368; }
.dots { font-size: 14px; fill: #9aa3ab; }
.hint { font-size: 10.5px; fill: #8a9096; font-style: italic; }
.pc { font-size: 8.5px; font-weight: 700; fill: #fff; }
.eqt { font-size: 15px; fill: #00457c; font-weight: 700; }
.eqs { font-size: 10.5px; fill: #5f6368; }
.mlab { font-size: 10px; font-weight: 700; fill: #5f6368; }
.ycls { font-size: 9.5px; fill: #1f2328; }
.foot { font-size: 10.5px; fill: #5f6368; font-style: italic; }
</style>

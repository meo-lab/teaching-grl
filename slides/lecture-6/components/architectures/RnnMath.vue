<!--
The math of a linear layer vs. an RNN on a tiny made-up sequence (4 time steps, x_t ∈ ℝ³, output / hidden state ∈ ℝ²).
  linear: y_t = W x_t + b                       (every step on its own)
  RNN:    h_t = tanh(W x_t + U h_{t-1} + b)     (h_{t-1} comes in from the side; h_0 = 0)
W = [[1, 0, −1], [0, 1, 1]], U = 0.5·I ("keep half of the previous state"), b = 0. Values are rounded to two decimals
at every step, so every displayed calculation can be checked by hand. Step through t = 1…4.
The real-data demo follows on the next slide (RnnDemo.vue).
-->
<script setup lang="ts">
import { computed, ref } from 'vue'
import MathMat from './MathMat.vue'

const X = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0]]
const W = [[1, 0, -1], [0, 1, 1]]
const U = [[0.5, 0], [0, 0.5]]
const B = [0, 0]
const r2 = (v: number) => Math.round(v * 100) / 100

const Wx = X.map(x => W.map(row => row.reduce((s, w, j) => s + w * x[j], 0)))
const Y = Wx.map(v => v.map((s, i) => s + B[i]))
// RNN, rounded to two decimals at every step
const H: number[][] = [[0, 0]] // H[0] = h_0
const UH: number[][] = []
const A: number[][] = []
for (let t = 0; t < 4; t++) {
  const uh = U.map(row => r2(row.reduce((s, u, j) => s + u * H[t][j], 0)))
  const a = Wx[t].map((v, i) => r2(v + uh[i] + B[i]))
  UH.push(uh)
  A.push(a)
  H.push(a.map(v => r2(Math.tanh(v))))
}

const mode = ref<'linear' | 'rnn'>('linear')
const t = ref(3) // 1..4
const rnnMode = computed(() => mode.value === 'rnn')
const col = (v: number[]) => v.map(e => [e])
const sub = (n: number) => '₀₁₂₃₄'[n]

// ---- layout ----
const XC = (k: number) => 210 + (k - 1) * 170 // centre of step k
const CW = 34
const RH = 18
const BOXW = 118
const BY = 104
const BH = 34
const OY = 166
const ORANGE = '#ff7900'
const BLUE = '#00457c'
</script>

<template>
  <div class="rmath">
    <div class="top">
      <span class="modes">
        <button class="chip" :class="{ on: mode === 'linear' }" @click="mode = 'linear'">linear layer: yₜ = W xₜ + b</button>
        <button class="chip" :class="{ on: mode === 'rnn' }" @click="mode = 'rnn'">RNN: hₜ = tanh(W xₜ + U hₜ₋₁ + b)</button>
      </span>
      <span class="steps">
        step
        <button v-for="k in 4" :key="k" class="chip" :class="{ on: t === k }" @click="t = k">t = {{ k }}</button>
      </span>
    </div>
    <svg viewBox="0 0 900 352" class="svg">
      <!-- ===== the sequence x_1 … x_4 ===== -->
      <g v-for="k in 4" :key="`x${k}`">
        <text :x="XC(k)" y="14" class="vlab" text-anchor="middle" :fill="k === t ? ORANGE : '#5f6368'">x{{ sub(k) }}</text>
        <MathMat :x="XC(k) - CW / 2" y="22" :rows="col(X[k - 1])" :cw="CW" :rh="RH" :box="k === t ? ORANGE : ''" />
        <path :d="`M${XC(k)} 80 L${XC(k)} ${BY - 4}`" :stroke="k === t ? ORANGE : '#a6a6a6'" stroke-width="2" marker-end="url(#rm-a)" />
        <!-- the layer -->
        <rect
          :x="XC(k) - BOXW / 2" :y="BY" :width="BOXW" :height="BH" rx="6"
          :fill="rnnMode ? '#fff1e5' : '#e8f0f8'" :stroke="rnnMode ? '#b35500' : BLUE" :stroke-width="k === t ? 2.5 : 1"
        />
        <text :x="XC(k)" :y="BY + 21" text-anchor="middle" class="boxt">{{ rnnMode ? 'tanh(W x + U h + b)' : 'W x + b' }}</text>
        <path :d="`M${XC(k)} ${BY + BH + 2} L${XC(k)} ${OY - 6}`" stroke="#a6a6a6" stroke-width="2" marker-end="url(#rm-a)" />
        <!-- output y_k / h_k -->
        <text :x="XC(k) - CW / 2 - 8" :y="OY + RH + 4" class="vlab" text-anchor="end">{{ rnnMode ? 'h' : 'y' }}{{ sub(k) }}</text>
        <MathMat v-if="k <= t" :x="XC(k) - CW / 2" :y="OY" :rows="col(rnnMode ? H[k] : Y[k - 1])" :cw="CW" :rh="RH" :box="k === t ? '#1f2328' : (rnnMode && k === t - 1 ? BLUE : '')" />
        <text v-else :x="XC(k)" :y="OY + RH + 4" class="q" text-anchor="middle">?</text>
      </g>
      <!-- RNN: the state comes in from the side -->
      <template v-if="rnnMode">
        <text :x="XC(1) - 150" :y="OY + RH + 4" class="vlab" text-anchor="end">h₀</text>
        <MathMat :x="XC(1) - 145" :y="BY - 1" :rows="col(H[0])" :cw="CW" :rh="RH" :box="t === 1 ? BLUE : ''" />
        <path :d="`M${XC(1) - 145 + CW + 4} ${BY + BH / 2} L${XC(1) - BOXW / 2 - 4} ${BY + BH / 2}`" :stroke="t === 1 ? BLUE : '#b35500'" stroke-width="2" marker-end="url(#rm-b)" />
        <g v-for="k in 3" :key="`s${k}`">
          <path
            :d="`M${XC(k) + CW / 2 + 4} ${OY + RH} C ${XC(k) + 70} ${OY + RH}, ${XC(k + 1) - BOXW / 2 - 40} ${BY + BH / 2}, ${XC(k + 1) - BOXW / 2 - 4} ${BY + BH / 2}`"
            fill="none" :stroke="k === t - 1 ? BLUE : '#b35500'" :stroke-width="k === t - 1 ? 2.5 : 1.5" marker-end="url(#rm-b)"
          />
          <text :x="XC(k) + 76" :y="BY + BH / 2 - 6" class="vlab" text-anchor="middle" :fill="k === t - 1 ? BLUE : '#b35500'">h{{ sub(k) }}</text>
        </g>
      </template>

      <!-- ===== the computation at step t ===== -->
      <line x1="40" x2="860" y1="222" y2="222" stroke="#e3e6e9" />
      <template v-if="!rnnMode">
        <g transform="translate(250 246)">
          <text x="0" y="22" class="eq">y{{ sub(t) }} =</text>
          <MathMat :x="48" :y="0" :rows="W" />
          <text x="156" y="22" class="eq">·</text>
          <MathMat :x="170" :y="-9" :rows="col(X[t - 1])" :box="ORANGE" />
          <text x="214" y="22" class="eq">+</text>
          <MathMat :x="232" :y="0" :rows="col(B)" />
          <text x="276" y="22" class="eq">=</text>
          <MathMat :x="294" :y="0" :rows="col(Y[t - 1])" box="#1f2328" />
        </g>
        <text x="450" y="336" class="note" text-anchor="middle">y{{ sub(t) }} depends only on x{{ sub(t) }}: every time step is computed on its own.</text>
      </template>
      <template v-else>
        <g transform="translate(110 238)">
          <text x="0" y="22" class="eq">h{{ sub(t) }} = tanh(</text>
          <MathMat :x="86" :y="0" :rows="W" />
          <text x="194" y="22" class="eq">·</text>
          <MathMat :x="208" :y="-9" :rows="col(X[t - 1])" :box="ORANGE" />
          <text x="252" y="22" class="eq">+</text>
          <MathMat :x="270" :y="0" :rows="U" />
          <text x="346" y="22" class="eq">·</text>
          <MathMat :x="360" :y="0" :rows="col(H[t - 1])" :box="BLUE" />
          <text x="404" y="22" class="eq">+</text>
          <MathMat :x="422" :y="0" :rows="col(B)" />
          <text x="462" y="22" class="eq">)</text>
          <text x="480" y="22" class="eq">= tanh(</text>
          <MathMat :x="540" :y="0" :rows="col(Wx[t - 1])" />
          <text x="584" y="22" class="eq">+</text>
          <MathMat :x="602" :y="0" :rows="col(UH[t - 1])" :box="BLUE" />
          <text x="644" y="22" class="eq">)</text>
          <text x="196" y="66" class="sub" text-anchor="middle">W x{{ sub(t) }}</text>
          <text x="354" y="66" class="sub" text-anchor="middle">U h{{ sub(t - 1) }}: half of the previous state</text>
        </g>
        <g transform="translate(370 316)">
          <text x="0" y="0" class="eq">= tanh(</text>
          <MathMat :x="60" :y="-22" :rows="col(A[t - 1])" />
          <text x="104" y="0" class="eq">) =</text>
          <MathMat :x="134" :y="-22" :rows="col(H[t])" box="#1f2328" />
        </g>
        <text x="40" y="346" class="note">h{{ sub(t) }} depends on x{{ sub(t) }} and on h{{ sub(t - 1) }}, and through h{{ sub(t - 1) }} on all earlier inputs.</text>
      </template>

      <defs>
        <marker id="rm-a" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto">
          <path d="M0 0 L10 5 L0 10 Z" fill="#a6a6a6" />
        </marker>
        <marker id="rm-b" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto">
          <path d="M0 0 L10 5 L0 10 Z" fill="#b35500" />
        </marker>
      </defs>
    </svg>
  </div>
</template>

<style scoped>
.rmath { display: flex; flex-direction: column; gap: 4px; user-select: none; }
.top { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; font-size: 11px; color: #5f6368; }
.modes, .steps { display: inline-flex; align-items: center; gap: 4px; }
.chip { font: 11px inherit; border: 1px solid #c9ced3; background: #fff; color: #5f6368; border-radius: 10px; padding: 1px 9px; cursor: pointer; }
.chip.on { background: #e8f0f8; border-color: #00457c; color: #00457c; font-weight: 700; }
.svg { width: 100%; height: auto; }
.vlab { font-size: 13px; font-weight: 700; }
.boxt { font-size: 11px; font-weight: 700; fill: #1f2328; }
.q { font-size: 16px; fill: #c9ced3; }
.eq { font-size: 15px; font-weight: 700; fill: #00457c; }
.sub { font-size: 10px; fill: #5f6368; }
.note { font-size: 11.5px; fill: #5f6368; font-style: italic; }
</style>

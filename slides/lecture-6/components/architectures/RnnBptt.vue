<script setup lang="ts">
import { computed, ref } from 'vue'
import SvgMath from './SvgMath.vue'

const steps = [1, 2, 3, 4, 5, 6]
const cx = (step: number) => 70 + (step - 1) * 110
const sub = (step: number) => '₀₁₂₃₄₅₆'[step]
const lambda = ref(0.65)
const regime = computed(() => lambda.value < 0.98 ? 'Vanishing' : lambda.value > 1.02 ? 'Exploding' : 'Preserved')

// The demo uses U = λI and a linear activation. A gradient crossing n recurrent
// steps has norm proportional to |λ|^n. Cap only the drawn width, not the math.
const gradientWidth = (step: number) => Math.max(0.2, Math.min(14, 5 * lambda.value ** (6 - step)))
const gradientHeadLength = (step: number) => Math.max(2, Math.min(18, 2 + 1.2 * gradientWidth(step)))
const gradientHeadHalf = (step: number) => Math.max(1, Math.min(12, 1 + 0.75 * gradientWidth(step)))
const leftHead = (step: number) => {
  const x = cx(step) + 22
  const length = gradientHeadLength(step)
  const half = gradientHeadHalf(step)
  return `M${x} 204 L${x + length} ${204 - half} V${204 + half} Z`
}
const upHead = (step: number) => {
  const x = cx(step) + 12
  const y = 157
  const length = gradientHeadLength(step)
  const half = gradientHeadHalf(step)
  return `M${x} ${y} L${x - half} ${y + length} H${x + half} Z`
}
const recurrentPath = (step: number) => {
  const x = cx(step)
  return `M${x + 20} 195 H${x + 42} Q${x + 50} 195 ${x + 50} 187 V135 Q${x + 50} 126 ${x + 59} 126 H${x + 69}`
}
const backwardPath = (step: number) => {
  const x = cx(step)
  return `M${x + 75} 139 H${x + 70} Q${x + 60} 139 ${x + 60} 149 V194 Q${x + 60} 204 ${x + 50} 204 H${x + 25}`
}
</script>

<template>
  <div class="bptt">
    <div class="controls">
      <label for="bptt-lambda">Eigenvalue magnitude <strong>|λ(U)| = {{ lambda.toFixed(2) }}</strong></label>
      <input id="bptt-lambda" v-model.number="lambda" type="range" min="0.3" max="1.7" step="0.05" @pointerdown.stop @click.stop @keydown.stop>
      <span class="range-end">0.3</span><span class="range-end">1.7</span>
    </div>

    <svg viewBox="0 0 900 278" role="img" :aria-label="`Six-step linear RNN with recurrent eigenvalue magnitude ${lambda.toFixed(2)}. Orange gradients become ${regime.toLowerCase()} as they travel backward.`">
      <defs>
        <marker id="bptt-forward" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto" markerUnits="strokeWidth"><path d="M1 1 L7 4 L1 7 Z" fill="#00457c" /></marker>
        <marker id="bptt-backward" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1 L8 4.5 L1 8 Z" fill="#e36a3a" /></marker>
      </defs>

      <g v-for="step in steps" :key="step">
        <text :x="cx(step)" y="25" class="time" text-anchor="middle">t = {{ step }}</text>
        <rect v-for="cell in 4" :key="`x-${step}-${cell}`" :x="cx(step) - 22 + (cell - 1) * 11" y="43" width="11" height="16" class="input-cell" />
        <text :x="cx(step) + 28" y="57" class="variable">x{{ sub(step) }}</text>
        <path :d="`M${cx(step)} 62 V94`" class="forward-arrow" marker-end="url(#bptt-forward)" />
        <text :x="cx(step) + 12" y="83" class="weight-label">W</text>

        <rect :x="cx(step) - 32" y="103" width="64" height="47" rx="15" class="cell-box" />
        <text :x="cx(step)" y="133" class="cell-text" text-anchor="middle">RNN</text>
        <path :d="`M${cx(step)} 153 V174`" class="forward-arrow" marker-end="url(#bptt-forward)" />
        <text :x="cx(step) - 40" y="203" class="variable state-label">h{{ sub(step) }}</text>
        <rect v-for="cell in 3" :key="`h-${step}-${cell}`" :x="cx(step) - 18 + (cell - 1) * 12" y="184" width="12" height="26" class="state-cell" />
      </g>

      <g v-for="step in 5" :key="`rec-${step}`">
        <path :d="recurrentPath(step)" class="forward-arrow" marker-end="url(#bptt-forward)" />
        <text :x="cx(step) + 38" y="166" class="weight-label">U</text>
        <path :d="`M${cx(step + 1) + 12} 181 V160`" class="gradient-vector" :stroke-width="gradientWidth(step + 1)" />
        <path :d="upHead(step + 1)" class="gradient-head" />
        <path :d="backwardPath(step)" class="gradient-vector" :stroke-width="gradientWidth(step)" />
        <path :d="leftHead(step)" class="gradient-head" />
      </g>

      <path d="M640 197 H720 Q730 197 730 187 V119 Q730 109 740 109 H776" class="forward-arrow" marker-end="url(#bptt-forward)" />
      <text x="681" y="185" class="head-label" text-anchor="middle">linear</text>
      <rect x="786" y="94" width="58" height="30" rx="7" class="output-box" />
      <text x="815" y="115" class="output-text" text-anchor="middle">ŷ₆</text>
      <path d="M815 128 V151" class="forward-arrow" marker-end="url(#bptt-forward)" />
      <rect x="780" y="160" width="70" height="35" rx="17" class="loss-box" />
      <text x="815" y="185" class="loss-text" text-anchor="middle">ℒ</text>
      <path d="M815 232 V204" class="forward-arrow" marker-end="url(#bptt-forward)" />
      <rect x="795" y="236" width="40" height="30" rx="7" class="truth-box" />
      <text x="815" y="257" class="truth-text" text-anchor="middle">y₆</text>

      <path d="M833 158 V133" class="head-gradient" marker-end="url(#bptt-backward)" />
      <path d="M784 113 H755 Q742 113 742 126 V188 Q742 204 726 204 H648" class="head-gradient" marker-end="url(#bptt-backward)" />
    </svg>

    <div class="equation">
      <SvgMath tex="U=\lambda I\quad\Longrightarrow\quad \lVert g_k\rVert=|\lambda|^{6-k}\lVert g_6\rVert" :size="17" color="#102c4b" />
      <div class="meaning"><strong :class="regime.toLowerCase()">{{ regime }}:</strong> |λ| &lt; 1 shrinks · |λ| = 1 preserves · |λ| &gt; 1 grows</div>
      <div class="caveat">Linear toy model; nonlinear RNNs also multiply by activation derivatives.</div>
    </div>
  </div>
</template>

<style scoped>
.bptt { display: flex; flex-direction: column; gap: 4px; width: 100%; max-width: 850px; margin: 0 auto; color: #102c4b; }
.controls { display: flex; align-items: center; gap: 8px; font-size: 12px; }
.controls label { white-space: nowrap; }
.controls strong { color: #b64c18; }
.controls input { flex: 1; min-width: 100px; accent-color: #e36a3a; }
.range-end { font-size: 10px; color: #6a7782; }
svg { display: block; width: 100%; height: auto; font-family: 'Exo 2', Arial, sans-serif; }
.time { font-size: 16px; font-weight: 600; fill: #17395c; }
.variable { font-size: 17px; font-family: Georgia, serif; font-style: italic; fill: #17395c; }
.state-label { font-size: 18px; }
.input-cell { fill: #e2f0ff; stroke: #4576a5; stroke-width: 1; }
.state-cell { fill: #eee9ff; stroke: #65558b; stroke-width: 1.2; }
.cell-box { fill: #fff0e3; stroke: #bc5a24; stroke-width: 1.7; }
.cell-text { font-size: 17px; font-weight: 700; fill: #813c15; }
.forward-arrow { fill: none; stroke: #00457c; stroke-width: 2.2; }
.weight-label { font-size: 12px; font-style: italic; font-weight: 700; fill: #00457c; }
.gradient-vector { fill: none; stroke: #e36a3a; stroke-linecap: round; stroke-linejoin: round; }
.gradient-head { fill: #e36a3a; }
.head-label { font-size: 12px; fill: #00457c; }
.output-box { fill: #e5f4ef; stroke: #4a9b82; stroke-width: 1.3; }
.output-text { font-size: 20px; font-family: Georgia, serif; font-style: italic; fill: #176c56; }
.loss-box { fill: #e2f0ff; stroke: #00457c; stroke-width: 1.4; }
.loss-text { font-size: 24px; font-family: Georgia, serif; font-style: italic; fill: #17395c; }
.truth-box { fill: #f4f4f4; stroke: #8f969d; stroke-width: 1.2; }
.truth-text { font-size: 20px; font-family: Georgia, serif; font-style: italic; fill: #3e4b56; }
.head-gradient { fill: none; stroke: #e36a3a; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; }
.equation { display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 5px 9px; border: 1px solid #a6c6e6; border-radius: 8px; background: #edf5fc; text-align: center; }
.meaning { font-size: 12px; }
.vanishing { color: #3169a5; }.exploding { color: #c35128; }.preserved { color: #176c56; }
.caveat { font-size: 10px; color: #5d6e7d; }
</style>

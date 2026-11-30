<script setup lang="ts">
import SvgMath from './SvgMath.vue'

const steps = [1, 2, 3]
const centers = [150, 450, 750]
const sub = (step: number) => '₀₁₂₃'[step]
</script>

<template>
  <div class="linear-to-rnn">
    <svg viewBox="0 0 900 330" role="img" aria-label="One shared layer is applied at three time steps; a click adds connections between successive hidden states">
      <defs>
        <marker id="ltr-dark" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto" markerUnits="strokeWidth"><path d="M1 1 L7 4 L1 7 Z" fill="#27313b" /></marker>
        <marker id="ltr-orange" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto" markerUnits="strokeWidth"><path d="M1 1 L7 4 L1 7 Z" fill="#d65f00" /></marker>
      </defs>

      <g v-for="(step, i) in steps" :key="step">
        <text :x="centers[i]" y="26" class="time" text-anchor="middle">t = {{ step }}</text>
        <rect v-for="cell in 6" :key="`x-${step}-${cell}`" :x="centers[i] - 66 + (cell - 1) * 22" y="52" width="22" height="28" class="input-cell" />
        <text :x="centers[i] + 78" y="73" class="vector-label">x{{ sub(step) }}</text>
        <path :d="`M${centers[i]} 82 V145`" class="feed-arrow" marker-end="url(#ltr-dark)" />

        <rect :x="centers[i] - 105" y="153" width="210" height="87" rx="15" class="linear-box" />
        <text :x="centers[i]" y="185" class="box-text linear-text" text-anchor="middle">Linear</text>
        <foreignObject :x="centers[i] - 102" y="193" width="204" height="38">
          <div xmlns="http://www.w3.org/1999/xhtml" class="formula-host"><SvgMath tex="\sigma(Wx_{t}+b)" :size="19" color="#084579" /></div>
        </foreignObject>
        <g v-click="1">
          <rect :x="centers[i] - 105" y="153" width="210" height="87" rx="15" class="rnn-box" />
          <text :x="centers[i]" y="185" class="box-text rnn-text" text-anchor="middle">RNN</text>
          <foreignObject :x="centers[i] - 102" y="193" width="204" height="38">
            <div xmlns="http://www.w3.org/1999/xhtml" class="formula-host"><SvgMath tex="\sigma(Wx_{t}+Uh_{t-1}+b)" :size="18" color="#a74300" /></div>
          </foreignObject>
        </g>

        <path :d="`M${centers[i]} 243 V266`" class="feed-arrow" marker-end="url(#ltr-dark)" />
        <rect v-for="cell in 3" :key="`h-${step}-${cell}`" :x="centers[i] - 36 + (cell - 1) * 24" y="275" width="24" height="30" class="state-cell" />
        <text :x="centers[i] - 83" y="297" class="vector-label">h{{ sub(step) }}</text>
      </g>

      <g v-click="1">
        <path d="M186 290 H292 Q303 290 303 279 V204 Q303 197 311 197 H335" class="recurrent-arrow" marker-end="url(#ltr-orange)" />
        <text x="275" y="268" class="recurrent-label">U</text>
        <path d="M486 290 H592 Q603 290 603 279 V204 Q603 197 611 197 H635" class="recurrent-arrow" marker-end="url(#ltr-orange)" />
        <text x="575" y="268" class="recurrent-label">U</text>
      </g>
    </svg>
  </div>
</template>

<style scoped>
.linear-to-rnn { width: 100%; }
svg { display: block; width: 100%; height: auto; overflow: visible; font-family: 'Exo 2', Arial, sans-serif; }
.time { font-size: 23px; font-weight: 600; fill: #1c2936; }
.input-cell { fill: #e4f0fc; stroke: #244668; stroke-width: 1.3; }
.state-cell { fill: #eee9ff; stroke: #514477; stroke-width: 1.3; }
.vector-label { font-size: 19px; font-style: italic; fill: #1c2936; }
.feed-arrow { fill: none; stroke: #27313b; stroke-width: 2.5; }
.linear-box { fill: #e1f0fc; stroke: #07508d; stroke-width: 2; }
.rnn-box { fill: #ffead7; stroke: #d65f00; stroke-width: 2; }
.box-text { font-size: 23px; font-weight: 700; }
.formula-host { display: flex; align-items: center; justify-content: center; width: 100%; height: 100%; }
.linear-text { fill: #084579; }
.rnn-text { fill: #a74300; }
.recurrent-arrow { fill: none; stroke: #d65f00; stroke-width: 4; stroke-linecap: round; }
.recurrent-label { font-family: Georgia, 'Times New Roman', serif; font-size: 22px; font-style: italic; fill: #b24b00; }
:deep(.slidev-vclick-target) { transition: opacity 450ms ease; }
</style>

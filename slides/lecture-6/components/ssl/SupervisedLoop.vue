<!--
Supervised training loop: input x → network f_θ → prediction ŷ → loss ℒ(ŷ, y) ← human label y; backpropagation back into the network.
With :label="false" the human label is replaced by a question mark and the loss / backpropagation are greyed out:
without y there is no learning signal. Used on "Recap: How do neural networks learn?" and "Can data supervise its own learning?".
-->
<script setup lang="ts">
withDefaults(defineProps<{ label?: boolean }>(), { label: true })

const L1 = [100, 130, 160, 190]
const L2 = [115, 145, 175]
const L3 = [115, 145, 175]
</script>

<template>
  <svg class="sup" viewBox="0 0 660 290" role="img" aria-label="Supervised training loop">
    <defs>
      <marker id="sup-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" style="fill:#80868b" /></marker>
      <marker id="sup-arr-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" style="fill:#b0413e" /></marker>
      <marker id="sup-arr-grey" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" style="fill:#c4c8cc" /></marker>
    </defs>

    <!-- input -->
    <text x="55" y="80" class="lbl" text-anchor="middle">Input <tspan class="it">x</tspan></text>
    <rect v-for="i in 4" :key="i" :x="17 + (i - 1) * 20" y="110" width="16" height="70" rx="2" style="fill:#8fb0d3" />
    <line x1="105" y1="145" x2="140" y2="145" class="ln" marker-end="url(#sup-arr)" />

    <!-- network -->
    <text x="230" y="80" class="lbl" text-anchor="middle">Network <tspan class="it">f</tspan><tspan class="sub" dy="4">θ</tspan></text>
    <g style="stroke:#b8bec4;stroke-width:1">
      <template v-for="a in L1"><line v-for="b in L2" :key="`${a}-${b}`" x1="170" :y1="a" x2="230" :y2="b" /></template>
      <template v-for="a in L2"><line v-for="b in L3" :key="`${a}-${b}`" x1="230" :y1="a" x2="290" :y2="b" /></template>
    </g>
    <circle v-for="yy in L1" :key="`a${yy}`" cx="170" :cy="yy" r="10" class="node" />
    <circle v-for="yy in L2" :key="`b${yy}`" cx="230" :cy="yy" r="10" class="node" />
    <circle v-for="yy in L3" :key="`c${yy}`" cx="290" :cy="yy" r="10" class="node" />
    <line x1="308" y1="145" x2="343" y2="145" class="ln" marker-end="url(#sup-arr)" />

    <!-- prediction -->
    <text x="393" y="80" class="lbl" text-anchor="middle">Prediction <tspan class="it">ŷ</tspan></text>
    <rect x="360" y="155" width="18" height="30" style="fill:#4f7cac" />
    <rect x="384" y="110" width="18" height="75" style="fill:#4f7cac" />
    <rect x="408" y="165" width="18" height="20" style="fill:#4f7cac" />
    <line x1="440" y1="145" x2="480" y2="145" class="ln" marker-end="url(#sup-arr)" />

    <!-- loss -->
    <rect x="485" y="118" width="135" height="54" rx="10" :class="label ? 'loss' : 'loss off'" />
    <text x="552" y="152" text-anchor="middle" :class="label ? 'lossTxt' : 'lossTxt offTxt'">Loss ℒ</text>

    <!-- label -->
    <template v-if="label">
      <text x="552" y="28" class="lbl" text-anchor="middle">Human label <tspan class="it">y</tspan></text>
      <rect x="522" y="79" width="16" height="6" style="fill:#5a9a6e" />
      <rect x="544" y="45" width="16" height="40" style="fill:#5a9a6e" />
      <rect x="566" y="79" width="16" height="6" style="fill:#5a9a6e" />
      <line x1="552" y1="92" x2="552" y2="114" class="ln" marker-end="url(#sup-arr)" />
    </template>
    <template v-else>
      <text x="552" y="28" class="lbl offTxt" text-anchor="middle">No label?</text>
      <rect x="527" y="42" width="50" height="45" rx="6" style="fill:none;stroke:#b0413e;stroke-width:2;stroke-dasharray:5 4" />
      <text x="552" y="76" class="q" text-anchor="middle">?</text>
    </template>

    <!-- backpropagation -->
    <path d="M552 172 V240 H230 V205" :class="label ? 'bp' : 'bp offBp'" :marker-end="label ? 'url(#sup-arr-red)' : 'url(#sup-arr-grey)'" />
    <text x="391" y="268" text-anchor="middle" :class="label ? 'bpTxt' : 'bpTxt offTxt'">{{ label ? 'Backpropagation' : 'No learning signal' }}</text>
  </svg>
</template>

<style scoped>
.sup { width: 100%; height: auto; font-family: inherit; }
.lbl { font-size: 17px; fill: #1f2328; font-weight: 600; }
.it { font-style: italic; }
.sub { font-size: 12px; font-style: italic; }
.ln { stroke: #80868b; stroke-width: 2; }
.node { fill: #a9c2de; stroke: #4f7cac; stroke-width: 1; }
.loss { fill: #f8e5e4; stroke: #b0413e; stroke-width: 2; }
.loss.off { fill: #f4f5f6; stroke: #c4c8cc; stroke-dasharray: 5 4; }
.lossTxt { font-size: 19px; fill: #8c2f2c; font-weight: 600; }
.offTxt { fill: #9aa0a6; }
.q { font-size: 30px; fill: #b0413e; font-weight: 700; }
.bp { fill: none; stroke: #b0413e; stroke-width: 2.5; stroke-dasharray: 8 5; }
.bp.offBp { stroke: #c4c8cc; }
.bpTxt { font-size: 16px; fill: #b0413e; font-weight: 600; }
</style>

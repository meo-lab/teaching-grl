<script setup lang="ts">
// MoCo (after He et al. 2020, Fig. 1), redrawn: a query encoder and a momentum
// (slowly updated) key encoder; past keys are kept in a queue as negatives.
const queue = ['k₀', 'k₁', 'k₂', 'k₃', 'k₄', 'k₅']
</script>

<template>
  <svg class="moco" viewBox="0 0 520 250" role="img" aria-label="MoCo: query encoder, momentum key encoder and a queue of past keys used as negatives in a contrastive loss">
    <defs>
      <marker id="mc-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#193b5b" /></marker>
    </defs>
    <!-- loss -->
    <rect x="150" y="10" width="220" height="34" rx="9" class="loss" />
    <text x="260" y="32" text-anchor="middle" class="loss-t">contrastive loss (InfoNCE)</text>
    <text x="260" y="62" text-anchor="middle" class="sim">similarity</text>
    <!-- query branch -->
    <path d="M110 214 V178" class="flow" marker-end="url(#mc-arrow)" />
    <path d="M80 175 L140 175 L128 120 L92 120 Z" class="enc" />
    <text x="110" y="153" text-anchor="middle" class="blk">encoder</text>
    <path d="M110 118 V98" class="flow" marker-end="url(#mc-arrow)" />
    <circle cx="110" cy="86" r="11" class="q" />
    <text x="110" y="90" text-anchor="middle" class="var w">q</text>
    <path d="M121 80 Q 180 70 205 46" class="flow" marker-end="url(#mc-arrow)" />
    <text x="110" y="232" text-anchor="middle" class="var">x<tspan class="sub" dy="3">query</tspan></text>
    <!-- key branch -->
    <path d="M300 214 V178" class="flow" marker-end="url(#mc-arrow)" />
    <path d="M262 175 L338 175 L324 120 L276 120 Z" class="enc momentum" />
    <text x="300" y="146" text-anchor="middle" class="blk">momentum</text>
    <text x="300" y="160" text-anchor="middle" class="blk">encoder</text>
    <path d="M300 118 V98" class="flow" marker-end="url(#mc-arrow)" />
    <text x="300" y="232" text-anchor="middle" class="var">x<tspan class="sub" dy="3">key</tspan></text>
    <!-- queue -->
    <rect x="270" y="74" width="232" height="24" rx="6" class="queue-box" />
    <g v-for="(k, i) in queue" :key="k">
      <circle :cx="288 + i * 38" cy="86" r="10" class="k" :class="{ newest: i === 0 }" />
      <text :x="288 + i * 38" cy="86" :y="90" text-anchor="middle" class="var w">{{ k }}</text>
    </g>
    <text x="502" y="114" text-anchor="end" class="hint">queue of past keys (negatives) → oldest leave</text>
    <path d="M300 74 Q 300 56 312 46" class="flow" marker-end="url(#mc-arrow)" />
    <!-- momentum update -->
    <path d="M142 150 C 190 196, 226 196, 260 152" class="mom" marker-end="url(#mc-arrow)" />
    <text x="200" y="206" text-anchor="middle" class="mom-t">θ<tspan class="sub" dy="3">k</tspan><tspan dy="-3"> ← m·θ</tspan><tspan class="sub" dy="3">k</tspan><tspan dy="-3"> + (1 − m)·θ</tspan><tspan class="sub" dy="3">q</tspan></text>
  </svg>
</template>

<style scoped>
.moco { display: block; width: 100%; height: auto; font-family: 'Exo 2', Arial, sans-serif; }
.flow { fill: none; stroke: #193b5b; stroke-width: 1.5; }
.loss { fill: #f1ecfa; stroke: #8f79b8; stroke-width: 1.5; }
.loss-t { fill: #4a3a78; font-size: 13px; font-weight: 700; }
.sim { fill: #52697d; font-size: 10px; font-style: italic; }
.enc { fill: #ffead8; stroke: #d16b25; stroke-width: 1.5; }
.enc.momentum { fill: #eaf3fb; stroke: #3d7fb8; }
.blk { fill: #263c4f; font-size: 11.5px; font-weight: 700; }
.q { fill: #d16b25; }
.k { fill: #7fa9cf; }
.k.newest { fill: #3d7fb8; }
.var { fill: #263c4f; font: italic 12px Georgia, serif; }
.var.w { fill: #fff; font-size: 10.5px; }
.sub { font-size: 8.5px; }
.queue-box { fill: #f8fbfe; stroke: #9aaaba; stroke-width: 1.2; stroke-dasharray: 4 3; }
.hint { fill: #52697d; font-size: 9.5px; font-style: italic; }
.mom { fill: none; stroke: #3d7fb8; stroke-width: 1.6; stroke-dasharray: 5 3; }
.mom-t { fill: #1f5c8f; font-size: 11px; font-weight: 600; }
</style>

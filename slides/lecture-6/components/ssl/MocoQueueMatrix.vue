<!--
Why MoCo needs a queue: more negatives give better representations, but in SimCLR the
similarity matrix is 2N × 2N – doubling the batch quadruples it (memory, compute).
MoCo compares the N queries of the current batch with N current keys plus K keys from a queue
of past batches: an N × (N + K) matrix that grows only linearly in K, and the queued keys need no
gradients. Schematic (cell counts are illustrative).
-->
<script setup lang="ts">
const C = 5 // cell size
const cells = (n: number, m: number) => Array.from({ length: n * m }, (_, i) => ({ r: Math.floor(i / m), c: i % m }))
</script>

<template>
  <svg class="mqm" viewBox="0 0 640 102" role="img" aria-label="SimCLR similarity matrices grow quadratically with the batch size; MoCo adds a queue of past keys so that the matrix grows only linearly">
    <!-- SimCLR, batch N -->
    <g transform="translate(10 18)">
      <text x="0" y="-6" class="hd">SimCLR, batch N</text>
      <rect v-for="(q, i) in cells(8, 8)" :key="i" :x="q.c * C" :y="q.r * C" :width="C - 0.8" :height="C - 0.8" class="cell" :class="{ pos: (q.c - q.r + 8) % 8 === 4, self: q.c === q.r }" />
      <text x="0" :y="8 * C + 12" class="sm">2N × 2N</text>
    </g>
    <!-- SimCLR, batch 2N: drawn at the same cell size -> visibly 4x larger -->
    <g transform="translate(108 18)">
      <text x="0" y="-6" class="hd">SimCLR, batch 2N</text>
      <rect v-for="(q, i) in cells(16, 16)" :key="i" :x="q.c * C" :y="q.r * C" :width="C - 0.8" :height="C - 0.8" class="cell" :class="{ pos: (q.c - q.r + 16) % 16 === 8, self: q.c === q.r }" />
    </g>
    <text x="210" y="60" class="sm warn">4N × 4N:</text>
    <text x="210" y="73" class="sm warn">4× the cells</text>
    <text x="210" y="86" class="sm warn">(grows with N²)</text>
    <!-- MoCo -->
    <g transform="translate(320 18)">
      <text x="0" y="-6" class="hd">MoCo: current keys + queue of past keys</text>
      <rect v-for="(q, i) in cells(4, 4)" :key="`c${i}`" :x="q.c * C" :y="q.r * C" :width="C - 0.8" :height="C - 0.8" class="cell" :class="{ pos: q.c === q.r }" />
      <rect v-for="(q, i) in cells(4, 44)" :key="`q${i}`" :x="4 * C + 4 + q.c * C" :y="q.r * C" :width="C - 0.8" :height="C - 0.8" class="cell queue" />
      <rect :x="4 * C + 2" y="-2" :width="44 * C + 4" :height="4 * C + 3" rx="3" class="qbox" />
      <text x="0" :y="4 * C + 16" class="sm">rows: N queries · columns: N keys + K queued keys (no gradient)</text>
      <text x="0" :y="4 * C + 30" class="sm good">N × (N + K): many negatives, grows only linearly in K</text>
    </g>
  </svg>
</template>

<style scoped>
.mqm { width: 100%; height: auto; display: block; font-family: 'Exo 2', Arial, sans-serif; }
.hd { font-size: 10.5px; font-weight: 700; fill: #123b65; }
.sm { font-size: 9.5px; fill: #52697d; }
.sm.warn { fill: #c93635; font-weight: 700; }
.sm.good { fill: #2f8a4a; font-weight: 700; }
.arrow-t { font-size: 10px; fill: #c93635; font-weight: 700; }
.cell { fill: #f1d4d3; }
.cell.self { fill: #e5e7eb; }
.cell.pos { fill: #2f8a4a; }
.cell.queue { fill: #cfe0f0; }
.qbox { fill: none; stroke: #3d7fb8; stroke-width: 1.2; stroke-dasharray: 3 2; }
</style>

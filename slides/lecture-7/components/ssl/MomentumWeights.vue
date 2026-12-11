<!--
Momentum update in weight space (MoCo, He et al. 2020): the query encoder θ_q takes noisy SGD steps
(orange path); the key encoder θ_k ← m·θ_k + (1 − m)·θ_q follows as an exponential moving average
(blue path) – a decaying average of all past θ_q, so it moves slowly and smoothly and the keys in the
queue, encoded at different times, stay consistent. Schematic 2-D weight space; m = 0.8 here for
visibility (MoCo uses m = 0.999).
-->
<script setup lang="ts">
const M = 0.8
const N = 16
let seed = 5
const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
// noisy SGD trajectory of θ_q (drifting to the right)
const q: [number, number][] = []
let x = 16, y = 82
for (let t = 0; t < N; t++) {
  q.push([x, y])
  x += 8 + 5 * (rand() - 0.3)
  y += 26 * (rand() - 0.5) - 0.6
}
// EMA θ_k
const k: [number, number][] = []
let kx = q[0][0], ky = q[0][1]
for (let t = 0; t < N; t++) {
  kx = M * kx + (1 - M) * q[t][0]
  ky = M * ky + (1 - M) * q[t][1]
  k.push([kx, ky])
}
const path = (p: [number, number][]) => p.map(([a, b], i) => `${i ? 'L' : 'M'}${a.toFixed(1)} ${b.toFixed(1)}`).join(' ')
// weight of past θ_q in the current θ_k: (1 − m) m^age
const w = q.map((_, t) => (1 - M) * M ** (N - 1 - t))
const wMax = Math.max(...w)
</script>

<template>
  <svg class="mw" viewBox="0 0 200 128" role="img" aria-label="In weight space, the query encoder takes noisy steps while the momentum encoder follows smoothly as an exponential moving average">
    <rect x="0.5" y="0.5" width="199" height="127" rx="6" class="bg" />
    <text x="8" y="13" class="hd">weight space</text>
    <path :d="path(q)" class="q-path" />
    <circle v-for="(p, t) in q" :key="`q${t}`" :cx="p[0]" :cy="p[1]" :r="1.6 + 3.2 * (w[t] / wMax)" class="q-dot" :style="{ opacity: 0.25 + 0.75 * (w[t] / wMax) }" />
    <path :d="path(k)" class="k-path" />
    <circle :cx="k[N - 1][0]" :cy="k[N - 1][1]" r="4" class="k-dot" />
    <circle :cx="q[N - 1][0]" :cy="q[N - 1][1]" r="4" class="q-now" />
    <text :x="q[N - 1][0] - 4" :y="q[N - 1][1] - 8" text-anchor="end" class="q-t">θ<tspan class="sub" dy="2">q</tspan></text>
    <text :x="k[N - 1][0] + 2" :y="k[N - 1][1] + 15" text-anchor="middle" class="k-t">θ<tspan class="sub" dy="2">k</tspan></text>
    <text x="8" y="110" class="leg"><tspan class="q-t">●</tspan> θ<tspan class="sub" dy="2">q</tspan><tspan dy="-2">: noisy SGD steps (size = weight in θ</tspan><tspan class="sub" dy="2">k</tspan><tspan dy="-2">)</tspan></text>
    <text x="8" y="123" class="leg"><tspan class="k-t">—</tspan> θ<tspan class="sub" dy="2">k</tspan><tspan dy="-2">: decaying average of past θ</tspan><tspan class="sub" dy="2">q</tspan></text>
  </svg>
</template>

<style scoped>
.mw { width: 100%; height: auto; display: block; font-family: 'Exo 2', Arial, sans-serif; }
.bg { fill: #fbfcfd; stroke: #d0d7de; }
.hd { font-size: 9px; font-style: italic; fill: #6b7280; }
.q-path { fill: none; stroke: #d16b25; stroke-width: 1; stroke-dasharray: 2 2; opacity: .7; }
.q-dot { fill: #d16b25; }
.q-now { fill: #d16b25; stroke: #fff; stroke-width: 1.2; }
.k-path { fill: none; stroke: #3d7fb8; stroke-width: 2.2; }
.k-dot { fill: #3d7fb8; stroke: #fff; stroke-width: 1.2; }
.q-t { fill: #d16b25; font-size: 10px; font-weight: 700; }
.k-t { fill: #3d7fb8; font-size: 10px; font-weight: 700; }
.sub { font-size: 7px; }
.leg { font-size: 8.5px; fill: #42596d; }
.leg .q-t, .leg .k-t { font-size: 8px; }
</style>

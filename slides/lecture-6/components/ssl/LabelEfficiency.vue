<!--
Conceptual label-efficiency plot (NOT experimental results): downstream performance vs. number of labeled
training samples (log scale), training from scratch vs. starting from a self-supervised pre-trained model.
The dashed lines mark the number of labels each model needs for the same performance.
Curves: pre-trained p(n) = 0.95 − 0.55·exp(−(log n − 1)/0.9); scratch: logistic in log n.
-->
<script setup lang="ts">
const X0 = 70, X1 = 570, Y0 = 290, Y1 = 30
const lx = (logn: number) => X0 + (logn - 1) / 4 * (X1 - X0)
const py = (p: number) => Y0 - p * (Y0 - Y1)
const pre = (l: number) => 0.95 - 0.55 * Math.exp(-(l - 1) / 0.9)
const scr = (l: number) => 0.08 + 0.82 / (1 + Math.exp(-(l - 3) * 1.6))
const path = (f: (l: number) => number) => Array.from({ length: 81 }, (_, i) => 1 + i / 20).map((l, i) => `${i ? 'L' : 'M'}${lx(l).toFixed(1)} ${py(f(l)).toFixed(1)}`).join(' ')

const lPre = Math.log10(80)
const target = pre(lPre)
const lScr = 3 + Math.log(0.82 / (target - 0.08) - 1) / -1.6
const ratio = Math.round(10 ** (lScr - lPre) / 10) * 10
const ticks = [['10', 1], ['100', 2], ['1k', 3], ['10k', 4], ['100k', 5]] as const
</script>

<template>
  <svg class="le" viewBox="0 0 600 360" role="img" aria-label="Conceptual label-efficiency plot">
    <line v-for="g in [0.2, 0.4, 0.6, 0.8]" :key="g" :x1="X0" :y1="py(g)" :x2="X1" :y2="py(g)" style="stroke:#eceef0;stroke-width:1" />
    <line :x1="X0" :y1="Y0" :x2="X1" :y2="Y0" class="ax" />
    <line :x1="X0" :y1="Y0" :x2="X0" :y2="Y1 - 10" class="ax" />
    <text v-for="t in ticks" :key="t[0]" :x="lx(t[1])" :y="Y0 + 22" class="tk" text-anchor="middle">{{ t[0] }}</text>
    <text :x="(X0 + X1) / 2" y="345" class="axl" text-anchor="middle">number of labeled training samples (log scale)</text>
    <text x="30" :y="(Y0 + Y1) / 2" class="axl" text-anchor="middle" :transform="`rotate(-90 30 ${(Y0 + Y1) / 2})`">downstream performance</text>

    <path :d="path(scr)" style="fill:none;stroke:#8a9096;stroke-width:4" />
    <path :d="path(pre)" style="fill:none;stroke:#2e7d4f;stroke-width:4" />

    <line :x1="lx(lPre)" :y1="py(target)" :x2="lx(lScr)" :y2="py(target)" class="dash" />
    <line :x1="lx(lPre)" :y1="py(target)" :x2="lx(lPre)" :y2="Y0" class="dash" />
    <line :x1="lx(lScr)" :y1="py(target)" :x2="lx(lScr)" :y2="Y0" class="dash" />
    <circle :cx="lx(lPre)" :cy="py(target)" r="7" style="fill:#2e7d4f" />
    <circle :cx="lx(lScr)" :cy="py(target)" r="7" style="fill:#8a9096" />

    <line :x1="lx(lPre) + 8" :y1="Y0 - 22" :x2="lx(lScr) - 8" :y2="Y0 - 22" style="stroke:#2e7d4f;stroke-width:2" marker-start="url(#le-a)" marker-end="url(#le-a)" />
    <defs><marker id="le-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10" style="fill:none;stroke:#2e7d4f;stroke-width:1.6" /></marker></defs>
    <text :x="(lx(lPre) + lx(lScr)) / 2" :y="Y0 - 32" class="gain" text-anchor="middle">≈ {{ ratio }}× fewer labels</text>

    <text :x="lx(3.6)" :y="py(pre(3.6)) - 14" class="cl" style="fill:#2e7d4f" text-anchor="middle">pre-trained (self-supervised)</text>
    <text :x="lx(4.55)" :y="py(scr(4.55)) + 34" class="cl" style="fill:#6f757b" text-anchor="middle">from scratch</text>
  </svg>
</template>

<style scoped>
.le { width: 100%; height: auto; font-family: inherit; }
.ax { stroke: #9aa0a6; stroke-width: 1.5; }
.tk { font-size: 14px; fill: #3c4043; }
.axl { font-size: 14px; fill: #1f2328; font-weight: 600; }
.dash { stroke: #9aa0a6; stroke-width: 1.5; stroke-dasharray: 6 5; }
.gain { font-size: 15px; fill: #2e7d4f; font-weight: 700; }
.cl { font-size: 15px; font-weight: 700; }
</style>

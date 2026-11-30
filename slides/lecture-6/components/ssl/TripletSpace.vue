<!--
Triplet loss in a 2-D representation space. Anchor (blue), positive (green), negative (red).
"Gradient step" moves the positive towards the anchor and the negative away; the panel shows
d(a,p), d(a,n) and ℒ = max(0, d(a,p) − d(a,n) + m) with margin m = 0.5. After a few steps the loss is 0.
Distances are in arbitrary units (pixels / 100).
-->
<script setup lang="ts">
import { computed, ref } from 'vue'

const A = { x: 230, y: 185 }
const P0 = { x: 100, y: 88 }
const P1 = { x: 180, y: 140 }
const N0 = { x: 365, y: 192 }
const N1 = { x: 455, y: 200 }
const M = 0.5
const STEPS = 3

const step = ref(0)
const t = computed(() => step.value / STEPS)
const lerp = (a: { x: number, y: number }, b: { x: number, y: number }) => ({ x: a.x + (b.x - a.x) * t.value, y: a.y + (b.y - a.y) * t.value })
const P = computed(() => lerp(P0, P1))
const N = computed(() => lerp(N0, N1))
const d = (p: { x: number, y: number }) => Math.hypot(p.x - A.x, p.y - A.y) / 100
const dp = computed(() => d(P.value))
const dn = computed(() => d(N.value))
const loss = computed(() => Math.max(0, dp.value - dn.value + M))

const posCloud = [[60, 120], [140, 55], [75, 175], [205, 85], [120, 215], [55, 70]]
const negCloud = [[420, 120], [475, 150], [400, 160], [480, 230], [420, 255], [500, 190]]
</script>

<template>
  <div class="trip">
    <svg viewBox="0 0 540 290" role="img" aria-label="Triplet loss in representation space">
      <rect x="10" y="10" width="520" height="270" rx="14" style="fill:#fafbfc;stroke:#d5d9dd;stroke-width:1.5" />
      <text x="270" y="268" class="space" text-anchor="middle">representation space</text>
      <circle v-for="(c, i) in posCloud" :key="`p${i}`" :cx="c[0]" :cy="c[1]" r="7" style="fill:#5a9a6e;fill-opacity:0.35" />
      <circle v-for="(c, i) in negCloud" :key="`n${i}`" :cx="c[0]" :cy="c[1]" r="7" style="fill:#c4605c;fill-opacity:0.35" />
      <line :x1="A.x" :y1="A.y" :x2="P.x" :y2="P.y" style="stroke:#2e7d4f;stroke-width:3" />
      <line :x1="A.x" :y1="A.y" :x2="N.x" :y2="N.y" style="stroke:#b0413e;stroke-width:3;stroke-dasharray:8 6" />
      <text :x="(A.x + P.x) / 2 - 12" :y="(A.y + P.y) / 2 - 4" class="pp" style="fill:#2e7d4f" text-anchor="end">pull</text>
      <text :x="(A.x + N.x) / 2" :y="(A.y + N.y) / 2 - 10" class="pp" style="fill:#b0413e" text-anchor="middle">push</text>
      <circle :cx="P.x" :cy="P.y" r="15" style="fill:#5a9a6e" />
      <circle :cx="N.x" :cy="N.y" r="15" style="fill:#c4605c" />
      <circle :cx="A.x" :cy="A.y" r="15" style="fill:#4f7cac" />
      <text :x="P.x" :y="P.y - 24" class="nm" style="fill:#2e7d4f" text-anchor="middle">positive</text>
      <text :x="N.x" :y="N.y - 24" class="nm" style="fill:#b0413e" text-anchor="middle">negative</text>
      <text :x="A.x" :y="A.y + 38" class="nm" style="fill:#00457c" text-anchor="middle">anchor</text>
    </svg>
    <div class="panel">
      <span><i>d</i>(a,p) = <b>{{ dp.toFixed(2) }}</b></span>
      <span><i>d</i>(a,n) = <b>{{ dn.toFixed(2) }}</b></span>
      <span><i>m</i> = {{ M }}</span>
      <span class="loss" :class="{ zero: loss === 0 }">ℒ = <b>{{ loss.toFixed(2) }}</b></span>
      <button class="btn" :disabled="step >= STEPS" @click="step++">gradient step</button>
      <button class="btn ghost" @click="step = 0">reset</button>
    </div>
  </div>
</template>

<style scoped>
.trip { display: flex; flex-direction: column; gap: 6px; font-size: 13px; color: #1f2328; user-select: none; }
svg { width: 100%; height: auto; font-family: inherit; }
.space { font-size: 15px; fill: #5f6368; font-weight: 600; }
.pp { font-size: 15px; font-weight: 600; }
.nm { font-size: 15px; font-weight: 700; }
.panel { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
.loss { padding: 1px 8px; border-radius: 6px; background: #f8e5e4; color: #8c2f2c; }
.loss.zero { background: #e3f1e8; color: #2e7d4f; }
.btn { font: 600 12px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c; border-radius: 6px; padding: 3px 10px; cursor: pointer; }
.btn:disabled { opacity: 0.4; cursor: default; }
.btn.ghost { background: transparent; }
</style>

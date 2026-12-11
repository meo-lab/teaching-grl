<!--
DeepCluster loop: unlabeled images → CNN → features → k-means → pseudo-labels → train the CNN with cross-entropy → repeat.
"Next iteration" tightens the feature clusters (illustrative, not a simulation): better features → better clusters →
better supervision → better features.
-->
<script setup lang="ts">
import { computed, ref } from 'vue'

const SPREAD = [1, 0.72, 0.52, 0.36]
const iter = ref(0)
const s = computed(() => SPREAD[iter.value])

const CENTERS = [[62, 48], [172, 42], [118, 104]]
const COLORS = ['#5a9a6e', '#4f7cac', '#d9a854']
const OFFS = [
  [[-30, -12], [12, -22], [-8, 24], [26, 14], [-36, 22]],
  [[-28, 18], [18, -20], [30, 22], [-10, -28], [6, 30]],
  [[-34, -6], [32, -12], [-8, 22], [20, 20], [-24, -24]],
]
const pts = computed(() => CENTERS.flatMap((c, k) => OFFS[k].map(o => ({ x: c[0] + o[0] * s.value, y: c[1] + o[1] * s.value, k }))))
const tile = (seed: number) => Array.from({ length: 16 }, (_, i) => ['#7fa07f', '#a9bb8b', '#7b9cc0', '#d6cda4', '#c4a77a'][(i * 7 + seed * 3 + (i >> 2) * seed) % 5])
</script>

<template>
  <div class="dc">
    <svg viewBox="0 0 620 405" role="img" aria-label="DeepCluster loop">
      <defs>
        <marker id="dc-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" style="fill:#80868b" /></marker>
        <marker id="dc-arr-p" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" style="fill:#8e6cbf" /></marker>
      </defs>

      <text x="95" y="30" class="lbl" text-anchor="middle">Unlabeled data</text>
      <g v-for="(p, n) in [[45, 50], [105, 50], [45, 110], [105, 110]]" :key="n" :transform="`translate(${p[0]} ${p[1]})`">
        <rect v-for="(col, i) in tile(n + 1)" :key="i" :x="(i % 4) * 12" :y="Math.floor(i / 4) * 12" width="12" height="12" :style="{ fill: col }" />
      </g>
      <line x1="165" y1="110" x2="202" y2="110" class="ln" marker-end="url(#dc-arr)" />

      <polygon points="210,50 320,80 320,140 210,170" class="trap" />
      <text x="262" y="117" class="cnn" text-anchor="middle">CNN</text>
      <line x1="325" y1="110" x2="362" y2="110" class="ln" marker-end="url(#dc-arr)" />

      <g transform="translate(367 40)">
        <rect width="230" height="145" rx="10" class="box" />
        <circle v-for="(p, i) in pts" :key="i" :cx="p.x + 0" :cy="p.y + 10" r="6" class="dot" style="fill:#9aa0a6" />
      </g>
      <text x="482" y="205" class="lbl" text-anchor="middle">Extract features</text>
      <line x1="482" y1="213" x2="482" y2="238" class="ln" marker-end="url(#dc-arr)" />

      <g transform="translate(367 243)">
        <rect width="230" height="145" rx="10" class="box" />
        <circle v-for="(p, i) in pts" :key="i" :cx="p.x" :cy="p.y + 10" r="6" class="dot" :style="{ fill: COLORS[p.k] }" />
      </g>
      <text x="482" y="402" class="lbl" text-anchor="middle">Cluster (k-means)</text>
      <line x1="362" y1="315" x2="330" y2="315" class="ln" marker-end="url(#dc-arr)" />

      <rect x="210" y="285" width="115" height="60" rx="10" style="fill:#eee6f6;stroke:#8e6cbf;stroke-width:2" />
      <text x="267" y="311" class="pl" text-anchor="middle">Pseudo-</text>
      <text x="267" y="331" class="pl" text-anchor="middle">labels</text>

      <path d="M210 315 H140 V215 H262 V163" style="fill:none;stroke:#8e6cbf;stroke-width:3" marker-end="url(#dc-arr-p)" />
      <text x="132" y="270" class="tr" text-anchor="end">Train</text>
      <text x="132" y="288" class="trs" text-anchor="end">cross-</text>
      <text x="132" y="302" class="trs" text-anchor="end">entropy</text>
    </svg>
    <div class="controls">
      <button class="btn" :disabled="iter >= SPREAD.length - 1" @click="iter++">next iteration</button>
      <button class="btn ghost" @click="iter = 0">reset</button>
      <span class="hint">iteration {{ iter }} · better features → better clusters → better supervision → better features</span>
    </div>
  </div>
</template>

<style scoped>
.dc { display: flex; flex-direction: column; gap: 4px; font-size: 12px; color: #1f2328; user-select: none; }
svg { width: 100%; height: auto; font-family: inherit; }
.lbl { font-size: 16px; fill: #1f2328; font-weight: 600; }
.ln { stroke: #80868b; stroke-width: 2; }
.trap { fill: #dbe8f4; stroke: #4f7cac; stroke-width: 2; }
.cnn { font-size: 20px; fill: #00457c; font-weight: 700; }
.box { fill: #fafbfc; stroke: #d5d9dd; stroke-width: 1.5; }
.dot { transition: cx .5s, cy .5s; }
.pl { font-size: 16px; fill: #6b4c9a; font-weight: 600; }
.tr { font-size: 16px; fill: #6b4c9a; font-weight: 700; }
.trs { font-size: 12px; fill: #6b4c9a; }
.controls { display: flex; align-items: center; gap: 8px; }
.btn { white-space: nowrap; font: 600 12px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c; border-radius: 6px; padding: 3px 10px; cursor: pointer; }
.btn:disabled { opacity: 0.4; cursor: default; }
.btn.ghost { background: transparent; }
.hint { font-size: 11px; color: #5f6368; }
</style>

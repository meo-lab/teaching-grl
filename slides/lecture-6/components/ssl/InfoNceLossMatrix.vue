<!--
InfoNCE (van den Oord et al. 2018; written as in MoCo, He et al. 2020, Eq. 1) as a classification,
in the same visual style as the NT-Xent slide (SimclrLossMatrix.vue).
Queries q (rows) and keys k (columns) are separate sets: every query has exactly one positive key
(another view of the same image, green); the other keys of the batch are negatives.
3 queries (forest, river, city) × 3 keys (their second views). Matrix only – shown next to NT-Xent.
Click a row to select it. Numbers are illustrative (q·k / τ of made-up embeddings, τ = 0.5).
-->
<script setup lang="ts">
import { computed, ref } from 'vue'
import scene from '../../assets/ssl/tile2vec/bonn-s2.jpg'

const TAU = 0.5
const images = [
  { name: 'forest', x: 290, y: 370, col: '#2f8a4a' },
  { name: 'river', x: 470, y: 250, col: '#3d7fb8' },
  { name: 'city', x: 320, y: 160, col: '#b35500' },
  { name: 'fields', x: 10, y: 200, col: '#8a8a8a' },
  { name: 'hospital', x: 330, y: 535, col: '#8a8a8a' },
  { name: 'Beuel', x: 505, y: 90, col: '#8a8a8a' },
]
// queries: first view of images 0–2; keys: second view of images 0–2 + one view of images 3–5
const NQ = 3, NK = 3
const queries = [0, 1, 2].map(i => ({ k: i, img: i, crop: { x: images[i].x, y: images[i].y, s: 88, flip: false } }))
const keys = Array.from({ length: NK }, (_, j) => ({ k: j, img: j, crop: j < 3 ? { x: images[j].x + 18, y: images[j].y + 10, s: 72, flip: true } : { x: images[j].x, y: images[j].y, s: 80, flip: false } }))
const partner = (i: number) => i
// same made-up similarities as the NT-Xent matrix (SimclrLossMatrix.vue): this 3 × 3 matrix is exactly
// its top-right quarter (rows = first views, columns = second views)
const base = [[1, 0.15, 0.05], [0.15, 1, 0.35], [0.05, 0.35, 1]]
const posSim = [0.88, 0.82, 0.79]
const S = [0, 1, 2].map(i => [0, 1, 2].map(j => (i === j ? posSim[i] : base[i][j]) + 0.03 * Math.sin(3 * i + 5 * (j + 3))))
const logits = S.map(r => r.map(v => v / TAU))
const probs = logits.map((row) => {
  const z = row.reduce((a, v) => a + Math.exp(v), 0)
  return row.map(v => Math.exp(v) / z)
})

const sel = ref(0)
const rowItems = computed(() => keys.map((v, k) => ({ ...v, target: k === partner(sel.value) })))

const C = 30 // cell size (same as the NT-Xent matrix)
const X0 = 46, Y0 = 46
const cellFill = (p: number, target: boolean) => (target ? `rgba(47,138,74,${0.15 + 0.85 * p})` : `rgba(201,54,53,${0.1 + 0.9 * p})`)
</script>

<template>
  <div class="slm">
    <svg :viewBox="`0 0 ${X0 + NK * C + 8} ${Y0 + NQ * C + 22}`" class="mat" role="img" aria-label="Similarity matrix of three queries and six keys; each row is a classification over the keys with the positive key as the correct class">
      <g v-for="v in keys" :key="`k${v.k}`">
        <svg :x="X0 + v.k * C + 2" y="14" width="26" height="26" :viewBox="`${v.crop.x} ${v.crop.y} ${v.crop.s} ${v.crop.s}`">
          <image :href="scene" width="640" height="640" :transform="v.crop.flip ? `translate(${2 * v.crop.x + v.crop.s} 0) scale(-1 1)` : ''" />
        </svg>
        <rect :x="X0 + v.k * C + 2" y="14" width="26" height="26" rx="2" class="ring" :style="{ stroke: images[v.img].col }" />
      </g>
      <g v-for="v in queries" :key="`q${v.k}`">
        <svg x="14" :y="Y0 + v.k * C + 2" width="26" height="26" :viewBox="`${v.crop.x} ${v.crop.y} ${v.crop.s} ${v.crop.s}`">
          <image :href="scene" width="640" height="640" />
        </svg>
        <rect x="14" :y="Y0 + v.k * C + 2" width="26" height="26" rx="2" class="ring" :style="{ stroke: images[v.img].col }" />
      </g>
      <text :x="X0 + 1.5 * C" y="9" text-anchor="middle" class="ax">keys k</text>
      <text x="5" :y="Y0 + 1.5 * C" text-anchor="middle" class="ax" :transform="`rotate(-90 5 ${Y0 + 1.5 * C})`">queries q</text>
      <g v-for="(row, i) in logits" :key="`r${i}`" class="row" @click.stop="sel = i">
        <rect v-if="i === sel" :x="X0 - 2" :y="Y0 + i * C - 2" :width="NK * C + 4" :height="C + 4" rx="5" class="sel" />
        <g v-for="(l, k) in row" :key="k">
          <rect :x="X0 + k * C + 1" :y="Y0 + i * C + 1" :width="C - 2" :height="C - 2" rx="3" :style="{ fill: cellFill(probs[i][k], k === partner(i)) }" :class="{ tgt: k === partner(i) }" />
          <text :x="X0 + k * C + C / 2" :y="Y0 + i * C + C / 2 + 3.5" text-anchor="middle" class="val" :class="{ light: probs[i][k] > 0.45 }">{{ l.toFixed(1) }}</text>
        </g>
      </g>
      <text :x="X0" :y="Y0 + NQ * C + 15" class="ax">q·k / τ · green = k⁺</text>
    </svg>

  </div>
</template>

<style scoped>
.slm { font-family: 'Exo 2', Arial, sans-serif; }
.mat { width: 154px; height: auto; display: block; }
.ring { fill: none; stroke-width: 2.2; }
.ax { fill: #52697d; font-size: 8.5px; font-style: italic; }
.sub { font-size: 6.5px; }
.row { cursor: pointer; }
.sel { fill: none; stroke: #1f6fd1; stroke-width: 1.8; }
.tgt { stroke: #2f8a4a; stroke-width: 1.6; }
.sep { stroke: #9aaaba; stroke-width: 1; stroke-dasharray: 3 2; }
.val { fill: #263c4f; font-size: 8.5px; font-weight: 600; pointer-events: none; }
.val.light { fill: #fff; }
.row-panel { display: flex; flex-direction: column; gap: 6px; }
.ask { display: flex; flex-direction: column; gap: 8px; }
.q { font-size: 13px; font-weight: 700; color: #123b65; }
.anchor { display: flex; align-items: center; gap: 12px; }
.big { width: 64px; height: 64px; border: 3px solid #1f6fd1; border-radius: 6px; }
.cands { display: flex; flex-direction: column; gap: 6px; }
.cand-row { display: flex; gap: 8px; }
.cand { display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 11px; font-weight: 700; color: #c93635; }
.cand .mid { width: 50px; height: 50px; border: 3px solid #e2a3a2; border-radius: 6px; }
.cand.ok { color: #2f8a4a; }
.cand.ok .mid { border-color: #2f8a4a; box-shadow: 0 0 0 2px rgba(47, 138, 74, .25); }
</style>

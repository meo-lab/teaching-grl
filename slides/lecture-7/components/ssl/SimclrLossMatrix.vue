<!--
The SimCLR loss (NT-Xent, Chen et al. 2020) as a classification over the batch.
A batch of N = 3 images (Sentinel-2 crops of Bonn: forest, river, city) gives 2N = 6 views.
Left: similarity matrix sim(z_i, z_k)/τ of all views (diagonal excluded). Each row is a
classification problem whose classes are the other 2N − 1 views; the correct class is the
other view of the same image (green). Right: the selected row as a question – given the anchor, which of the other views is its partner?
Click a row to select it. Numbers are illustrative (cosine similarities of made-up embeddings, τ = 0.5).
-->
<script setup lang="ts">
import { computed, ref } from 'vue'
import scene from '../../assets/ssl/tile2vec/bonn-s2.jpg'

const TAU = 0.5
const images = [
  { name: 'forest', x: 290, y: 370, col: '#2f8a4a' },
  { name: 'river', x: 470, y: 250, col: '#3d7fb8' },
  { name: 'city', x: 320, y: 160, col: '#b35500' },
]
// view k: image k % 3, view (k < 3 ? 1 : 2); two different crops / flips per image
const views = Array.from({ length: 6 }, (_, k) => {
  const im = images[k % 3]
  const second = k >= 3
  return { k, img: k % 3, label: `${im.name} ${second ? '2' : '1'}`, crop: second ? { x: im.x + 18, y: im.y + 10, s: 72, flip: true } : { x: im.x, y: im.y, s: 88, flip: false } }
})
const partner = (k: number) => (k + 3) % 6
// made-up cosine similarities: same image ≈ 0.8–0.9; river and city are more alike than forest and city
const base = [
  [1, 0.15, 0.05],
  [0.15, 1, 0.35],
  [0.05, 0.35, 1],
]
const posSim = [0.88, 0.82, 0.79]
const sim = (i: number, k: number) => (views[i].img === views[k].img ? posSim[views[i].img] : base[views[i].img][views[k].img]) + 0.03 * Math.sin(3 * i + 5 * k)
const logits = views.map((_, i) => views.map((_, k) => (i === k ? null : sim(i, k) / TAU)))
const probs = logits.map((row) => {
  const z = row.reduce((a, v) => a + (v == null ? 0 : Math.exp(v)), 0)
  return row.map(v => (v == null ? null : Math.exp(v) / z))
})

const props = defineProps<{ matrixOnly?: boolean, showInfoNce?: boolean }>()
const sel = ref(0)
const rowItems = computed(() => views.map((v, k) => ({ ...v, logit: logits[sel.value][k], p: probs[sel.value][k], target: k === partner(sel.value) })).filter(v => v.k !== sel.value))

const C = 30 // cell size
const X0 = 46, Y0 = 46 // matrix origin
const cellFill = (p: number | null, target: boolean) => (p == null ? '#e5e7eb' : target ? `rgba(47,138,74,${0.15 + 0.85 * p})` : `rgba(201,54,53,${0.1 + 0.9 * p})`)
</script>

<template>
  <div class="slm" :class="{ only: props.matrixOnly }">
    <svg :viewBox="`0 0 ${X0 + 6 * C + (props.showInfoNce ? 16 : 8)} ${Y0 + 6 * C + 22}`" class="mat" role="img" aria-label="Similarity matrix of six views; each row is a classification over the other views with the matching view of the same image as the correct class">
      <defs>
        <clipPath v-for="v in views" :id="`slm-c${v.k}`" :key="v.k"><rect width="26" height="26" rx="3" /></clipPath>
      </defs>
      <!-- column and row thumbnails -->
      <g v-for="v in views" :key="`t${v.k}`">
        <svg :x="X0 + v.k * C + 2" y="14" width="26" height="26" :viewBox="`${v.crop.x} ${v.crop.y} ${v.crop.s} ${v.crop.s}`">
          <image :href="scene" width="640" height="640" :transform="v.crop.flip ? `translate(${2 * v.crop.x + v.crop.s} 0) scale(-1 1)` : ''" />
        </svg>
        <rect :x="X0 + v.k * C + 2" y="14" width="26" height="26" rx="2" class="ring" :style="{ stroke: images[v.img].col }" />
        <svg x="14" :y="Y0 + v.k * C + 2" width="26" height="26" :viewBox="`${v.crop.x} ${v.crop.y} ${v.crop.s} ${v.crop.s}`">
          <image :href="scene" width="640" height="640" :transform="v.crop.flip ? `translate(${2 * v.crop.x + v.crop.s} 0) scale(-1 1)` : ''" />
        </svg>
        <rect x="14" :y="Y0 + v.k * C + 2" width="26" height="26" rx="2" class="ring" :style="{ stroke: images[v.img].col }" />
      </g>
      <text :x="X0 + 3 * C" y="9" text-anchor="middle" class="ax">candidates z<tspan class="sub" dy="2">k</tspan><tspan dy="-2"> = classes</tspan></text>
      <text x="7" :y="Y0 + 3 * C" text-anchor="middle" class="ax" :transform="`rotate(-90 7 ${Y0 + 3 * C})`">anchor z<tspan class="sub" dy="2">i</tspan></text>
      <!-- cells -->
      <g v-for="(row, i) in logits" :key="`r${i}`" class="row" @click.stop="sel = i">
        <rect v-if="i === sel" :x="X0 - 2" :y="Y0 + i * C - 2" :width="6 * C + 4" :height="C + 4" rx="5" class="sel" />
        <g v-for="(l, k) in row" :key="k">
          <rect :x="X0 + k * C + 1" :y="Y0 + i * C + 1" :width="C - 2" :height="C - 2" rx="3" :style="{ fill: cellFill(probs[i][k], k === partner(i)) }" :class="{ tgt: k === partner(i) }" />
          <text :x="X0 + k * C + C / 2" :y="Y0 + i * C + C / 2 + 3.5" text-anchor="middle" class="val" :class="{ light: (probs[i][k] ?? 0) > 0.45 }">{{ l == null ? '–' : l.toFixed(1) }}</text>
        </g>
      </g>
      <!-- InfoNCE = the top-right quarter: first views (rows) vs. second views (columns) -->
      <g v-if="props.showInfoNce">
        <rect :x="X0 + 3 * C - 1.5" :y="Y0 - 1.5" :width="3 * C + 3" :height="3 * C + 3" rx="5" class="quad" />
        <text :x="X0 + 6 * C + 4" :y="Y0 + 1.5 * C" class="quad-t" :transform="`rotate(90 ${X0 + 6 * C + 4} ${Y0 + 1.5 * C})`" text-anchor="middle">= InfoNCE</text>
      </g>
      <text :x="X0" :y="Y0 + 6 * C + 15" class="ax">sim(z<tspan class="sub" dy="2">i</tspan><tspan dy="-2">, z</tspan><tspan class="sub" dy="2">k</tspan><tspan dy="-2">) / τ · green = correct class · click a row</tspan></text>
    </svg>

    <div v-if="!props.matrixOnly" class="row-panel">
      <slot />
      <div class="ask">
        <div class="anchor">
          <span class="q">Given anchor</span>
          <svg class="big" viewBox="0 0 26 26"><svg width="26" height="26" :viewBox="`${views[sel].crop.x} ${views[sel].crop.y} ${views[sel].crop.s} ${views[sel].crop.s}`"><image :href="scene" width="640" height="640" :transform="views[sel].crop.flip ? `translate(${2 * views[sel].crop.x + views[sel].crop.s} 0) scale(-1 1)` : ''" /></svg></svg>
        </div>
        <div class="cands">
          <span class="q">Which image is my partner?</span>
          <div class="cand-row">
            <div v-for="v in rowItems" :key="v.k" class="cand" :class="{ ok: v.target }">
              <svg class="mid" viewBox="0 0 26 26"><svg width="26" height="26" :viewBox="`${v.crop.x} ${v.crop.y} ${v.crop.s} ${v.crop.s}`"><image :href="scene" width="640" height="640" :transform="v.crop.flip ? `translate(${2 * v.crop.x + v.crop.s} 0) scale(-1 1)` : ''" /></svg></svg>
              <span>{{ v.target ? '✓ partner' : '✗' }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.slm { display: grid; grid-template-columns: 320px minmax(0, 1fr); gap: 30px; align-items: center; font-family: 'Exo 2', Arial, sans-serif; }
.mat { width: 320px; height: auto; display: block; }
.slm.only { display: block; }
.slm.only .mat { width: 250px; }
.ring { fill: none; stroke-width: 2.2; }
.ax { fill: #52697d; font-size: 8.5px; font-style: italic; }
.sub { font-size: 6.5px; }
.row { cursor: pointer; }
.sel { fill: none; stroke: #1f6fd1; stroke-width: 1.8; }
.quad { fill: none; stroke: #7a4fc4; stroke-width: 2; stroke-dasharray: 5 3; pointer-events: none; }
.quad-t { fill: #7a4fc4; font-size: 9px; font-weight: 700; }
.tgt { stroke: #2f8a4a; stroke-width: 1.6; }
.val { fill: #263c4f; font-size: 8.5px; font-weight: 600; pointer-events: none; }
.val.light { fill: #fff; }
.row-panel { display: flex; flex-direction: column; gap: 6px; }
.ask { display: flex; flex-direction: column; gap: 8px; }
.q { font-size: 13px; font-weight: 700; color: #123b65; }
.anchor { display: flex; align-items: center; gap: 12px; }
.big { width: 78px; height: 78px; border: 3px solid #1f6fd1; border-radius: 6px; }
.cands { display: flex; flex-direction: column; gap: 6px; }
.cand-row { display: flex; gap: 10px; }
.cand { display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 11px; font-weight: 700; color: #c93635; }
.cand .mid { width: 62px; height: 62px; border: 3px solid #e2a3a2; border-radius: 6px; }
.cand.ok { color: #2f8a4a; }
.cand.ok .mid { border-color: #2f8a4a; box-shadow: 0 0 0 2px rgba(47, 138, 74, .25); }
</style>

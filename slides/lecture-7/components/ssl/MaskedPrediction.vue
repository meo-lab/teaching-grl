<script setup lang="ts">
// Masked prediction is the same task in every modality: hide part of the input,
// predict it from the context. Language (BERT), image patches (MAE), time series.
import sentinel from '../../assets/architectures/image16.png'

// synthetic NDVI season (double logistic), 30 observations, a gap in the middle
const N = 30
const ndvi = Array.from({ length: N }, (_, i) => {
  const t = i / (N - 1)
  return 0.2 + 0.6 / (1 + Math.exp(-(t - 0.3) * 18)) - 0.6 / (1 + Math.exp(-(t - 0.72) * 18))
})
const masked = [13, 14, 15]
const W = 230, H = 120, L = 8, R = W - 8, T = 12, B = H - 14
const X = (i: number) => L + (i / (N - 1)) * (R - L)
const Y = (v: number) => B - v * (B - T)
const P = 389 / 4
const mask = { r: 1, c: 2 }
</script>

<template>
  <div class="masked">
    <div class="panel">
      <div class="head">Language <span>BERT</span></div>
      <div class="sentence"><span>The farmer harvested the <b class="mask">[MASK]</b> in autumn.</span></div>
      <div class="foot">predict the missing word</div>
    </div>
    <div class="panel">
      <div class="head">Image <span>MAE</span></div>
      <svg viewBox="0 0 120 120" class="img">
        <image :href="sentinel" width="120" height="120" />
        <line v-for="k in [1, 2, 3]" :key="`v${k}`" :x1="k * 30" :x2="k * 30" y1="0" y2="120" class="grid" />
        <line v-for="k in [1, 2, 3]" :key="`h${k}`" x1="0" x2="120" :y1="k * 30" :y2="k * 30" class="grid" />
        <rect :x="mask.c * 30" :y="mask.r * 30" width="30" height="30" class="mask-patch" />
        <text :x="mask.c * 30 + 15" :y="mask.r * 30 + 21" text-anchor="middle" class="q">?</text>
      </svg>
      <div class="foot">predict the missing patch</div>
    </div>
    <div class="panel">
      <div class="head">Time series <span>e.g. SITS</span></div>
      <svg :viewBox="`0 0 ${W} ${H}`" class="ts">
        <rect :x="X(masked[0]) - 5" :y="T - 4" :width="X(masked[2]) - X(masked[0]) + 10" :height="B - T + 8" rx="4" class="gap" />
        <polyline :points="ndvi.map((v, i) => `${X(i)},${Y(v)}`).join(' ')" class="curve ghost" />
        <circle v-for="(v, i) in ndvi" v-show="!masked.includes(i)" :key="i" :cx="X(i)" :cy="Y(v)" r="2.6" class="obs" />
        <text :x="(X(masked[0]) + X(masked[2])) / 2" :y="Y(0.5)" text-anchor="middle" class="q">?</text>
        <text :x="L" :y="H - 2" class="axis">NDVI over one season</text>
      </svg>
      <div class="foot">predict the missing observations</div>
    </div>
  </div>
</template>

<style scoped>
.masked { display: grid; grid-template-columns: 1.15fr 0.85fr 1fr; gap: 14px; font-family: 'Exo 2', Arial, sans-serif; }
.panel { border: 1.3px solid #c6d8e8; border-radius: 12px; background: #f8fbfe; padding: 10px 12px; display: flex; flex-direction: column; align-items: center; gap: 8px; }
.head { align-self: flex-start; font-size: 15px; font-weight: 700; color: #123b65; }
.head span { font-size: 11px; font-weight: 600; color: #8a9aaa; margin-left: 6px; }
.sentence { flex: 1; display: flex; align-items: center; font-size: 17px; color: #263c4f; text-align: center; line-height: 1.5; }
.mask { background: #00457c; color: #fff; padding: 1px 6px; border-radius: 4px; font-family: monospace; font-weight: 600; }
.img { width: 118px; height: 118px; }
.ts { width: 100%; height: auto; }
.grid { stroke: #fff; stroke-width: 1; opacity: .85; }
.mask-patch { fill: #00457c; }
.q { fill: #fff; font-size: 20px; font-weight: 800; }
.ts .q { fill: #00457c; }
.gap { fill: #dbe7f2; }
.curve.ghost { fill: none; stroke: #9cc79a; stroke-width: 1.5; stroke-dasharray: 3 3; }
.obs { fill: #2f8a4a; }
.axis { fill: #8a9aaa; font-size: 9px; font-style: italic; }
.foot { font-size: 12px; color: #52697d; font-style: italic; }
</style>

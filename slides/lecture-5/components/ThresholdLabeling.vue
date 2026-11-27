<script setup>
import { computed } from 'vue'

// One labeling of n points on a line, e.g. labels="+-+".
// Shows whether a 1D linear classifier h(x) = sign(w1 x + w0) (a single threshold,
// either orientation) can realize it, and if so where the threshold sits.
const props = defineProps({ labels: { type: String, required: true } })

const W = 130, H = 38, pad = 16
const pts = computed(() => [...props.labels].map((l, i, a) => ({
  label: l === '+' ? '+' : '−',
  pos: l === '+',
  x: a.length === 1 ? W / 2 : pad + 10 + i * (W - 2 * pad - 20) / (a.length - 1),
})))

// A threshold can realize the labeling iff the label changes at most once from left to right.
const solution = computed(() => {
  const p = pts.value
  const changes = p.slice(1).filter((q, i) => q.pos !== p[i].pos).length
  if (changes > 1) return null
  if (changes === 0) return { x: p[0].pos ? pad - 6 : W - pad + 6, plusRight: p[0].pos }
  const i = p.findIndex((q, j) => j > 0 && q.pos !== p[j - 1].pos)
  return { x: (p[i - 1].x + p[i].x) / 2, plusRight: p[i].pos }
})
</script>

<template>
  <div class="tl" :class="{ 'tl-bad': !solution }">
    <svg :viewBox="`0 0 ${W} ${H}`" class="tl-svg" role="img" :aria-label="`Labeling ${labels}: ${solution ? 'realizable' : 'not realizable'} by a threshold`">
      <!-- side of the threshold classified as + -->
      <rect v-if="solution" :x="solution.plusRight ? solution.x : 0" y="6" :width="solution.plusRight ? W - solution.x : solution.x" :height="H - 12" fill="#00457c" fill-opacity=".08" />
      <line x1="6" :y1="H / 2" :x2="W - 6" :y2="H / 2" stroke="#8b8f8d" stroke-width="1.2" />
      <g v-if="solution">
        <line :x1="solution.x" y1="6" :x2="solution.x" :y2="H - 6" stroke="#00457c" stroke-width="1.6" stroke-dasharray="3 2" />
      </g>
      <g v-for="(p, i) in pts" :key="i">
        <!-- Signs are drawn as strokes (not text) so they sit exactly in the circle's centre. -->
        <circle :cx="p.x" :cy="H / 2" r="10" :fill="p.pos ? '#00457c' : '#d97706'" stroke="#ffffff" stroke-width="1.5" />
        <line :x1="p.x - 4.5" :y1="H / 2" :x2="p.x + 4.5" :y2="H / 2" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" />
        <line v-if="p.pos" :x1="p.x" :y1="H / 2 - 4.5" :x2="p.x" :y2="H / 2 + 4.5" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" />
      </g>
    </svg>
    <div class="tl-mark">{{ solution ? '✓' : '✗' }}</div>
  </div>
</template>

<style scoped>
.tl { display: flex; align-items: center; gap: 4px; padding: 2px 6px; border: 1px solid #d7d9d8; border-radius: 6px; background: #fafbfc; }
.tl-bad { border-color: #c0392b; background: #fdf0ee; }
.tl-svg { width: 130px; height: 38px; display: block; }
.tl-mark { font-size: 15px; font-weight: 700; color: #159653; width: 14px; text-align: center; }
.tl-bad .tl-mark { color: #c0392b; }
</style>

<script setup lang="ts">
// ILSVRC classification: top-5 error of the winning entries, 2010-2015,
// with the human estimate of Russakovsky et al. (2015). 2012: AlexNet, the first CNN winner.
const data = [
  { year: 2010, err: 28.2, note: '' },
  { year: 2011, err: 25.8, note: '' },
  { year: 2012, err: 16.4, note: 'AlexNet' },
  { year: 2013, err: 11.7, note: '' },
  { year: 2014, err: 6.7, note: 'GoogLeNet' },
  { year: 2015, err: 3.6, note: 'ResNet' },
]
const human = 5.1
const W = 330, H = 210, L = 34, R = W - 8, T = 16, B = H - 34
const bw = (R - L) / data.length
const y = (v: number) => B - (v / 30) * (B - T)
</script>

<template>
  <svg class="inet" :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="ImageNet challenge top-5 error of the winning entries dropped from 28 percent in 2010 to 3.6 percent in 2015; AlexNet in 2012 was the first CNN winner">
    <line v-for="v in [0, 10, 20, 30]" :key="v" :x1="L" :x2="R" :y1="y(v)" :y2="y(v)" class="grid" />
    <text v-for="v in [0, 10, 20, 30]" :key="`t${v}`" :x="L - 5" :y="y(v) + 3.5" text-anchor="end" class="tick">{{ v }}%</text>
    <g v-for="(d, i) in data" :key="d.year">
      <rect :x="L + i * bw + 7" :y="y(d.err)" :width="bw - 14" :height="B - y(d.err)" rx="3" :class="d.year >= 2012 ? 'bar cnn' : 'bar'" />
      <text :x="L + i * bw + bw / 2" :y="y(d.err) - 4" text-anchor="middle" class="val">{{ d.err }}</text>
      <text :x="L + i * bw + bw / 2" :y="B + 13" text-anchor="middle" class="tick">{{ d.year }}</text>
      <text v-if="d.note" :x="L + i * bw + bw / 2" :y="B + 25" text-anchor="middle" class="note">{{ d.note }}</text>
    </g>
    <line :x1="L" :x2="R" :y1="y(human)" :y2="y(human)" class="human" />
    <text :x="L + 4" :y="y(human) - 4" class="human-t">human ≈ 5.1%</text>
    <text :x="L" :y="T - 4" class="title">ImageNet challenge: top-5 error of the winner</text>
  </svg>
</template>

<style scoped>
.inet { display: block; width: 100%; height: auto; font-family: 'Exo 2', Arial, sans-serif; }
.grid { stroke: #e3e8ed; stroke-width: 1; }
.tick { fill: #52697d; font-size: 9.5px; }
.bar { fill: #b9c6d2; }
.bar.cnn { fill: #00457c; }
.val { fill: #263c4f; font-size: 9.5px; font-weight: 700; }
.note { fill: #00457c; font-size: 9px; font-weight: 700; }
.human { stroke: #c93635; stroke-width: 1.5; stroke-dasharray: 4 3; }
.human-t { fill: #c93635; font-size: 9.5px; font-style: italic; }
.title { fill: #263c4f; font-size: 10.5px; font-weight: 700; }
</style>

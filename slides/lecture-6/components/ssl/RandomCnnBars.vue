<script setup lang="ts">
// DeepCluster (Caron et al. 2018), introduction: an MLP on the last conv layer of a
// randomly initialised AlexNet reaches 12 % accuracy on ImageNet; chance is 0.1 %.
const bars = [
  { label: 'chance (1,000 classes)', v: 0.1, cls: 'chance' },
  { label: 'MLP on a random, untrained AlexNet', v: 12, cls: 'random' },
]
const W = 300, L = 8, R = W - 50, max = 14
</script>

<template>
  <svg class="rand" :viewBox="`0 0 ${W} 112`" role="img" aria-label="An MLP on a random untrained AlexNet reaches 12 percent ImageNet accuracy, chance is 0.1 percent">
    <text :x="L" y="12" class="title">ImageNet accuracy</text>
    <g v-for="(b, i) in bars" :key="b.label">
      <text :x="L" :y="34 + i * 40" class="label">{{ b.label }}</text>
      <rect :x="L" :y="40 + i * 40" :width="Math.max(2, (b.v / max) * (R - L))" height="16" rx="3" :class="['bar', b.cls]" />
      <text :x="L + Math.max(2, (b.v / max) * (R - L)) + 6" :y="53 + i * 40" class="val">{{ b.v }} %</text>
    </g>
    <text :x="L" y="108" class="note">≈ 120 × chance, without any training</text>
  </svg>
</template>

<style scoped>
.rand { display: block; width: 100%; height: auto; font-family: 'Exo 2', Arial, sans-serif; }
.title { fill: #263c4f; font-size: 11px; font-weight: 700; }
.label { fill: #42596d; font-size: 10px; }
.bar.chance { fill: #b9c6d2; }
.bar.random { fill: #00457c; }
.val { fill: #263c4f; font-size: 11px; font-weight: 700; }
.note { fill: #00457c; font-size: 10px; font-style: italic; font-weight: 600; }
</style>

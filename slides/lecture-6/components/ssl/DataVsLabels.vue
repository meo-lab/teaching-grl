<script setup lang="ts">
// Data is abundant, labels are scarce: a wall of (unlabelled) Sentinel-2 patches,
// only a handful of which carry a label.
import imgA from '../../assets/architectures/image16.png'
import imgB from '../../assets/architectures/image17.png'
import imgC from '../../assets/architectures/image3.png'

const sources = [imgA, imgB, imgC]
const P = 389 / 4
const cols = 10
const rows = 5
const tiles = Array.from({ length: cols * rows }, (_, k) => {
  const s = k % 3
  const p = (k * 7 + Math.floor(k / 3)) % 16
  return { k, src: sources[s], r: Math.floor(p / 4), c: p % 4 }
})
const labelled: Record<number, string> = { 6: 'cropland', 23: 'settlement', 41: 'forest' }
const size = 46
const gap = 4
</script>

<template>
  <svg class="dvl" :viewBox="`0 0 ${cols * (size + gap)} ${rows * (size + gap) + 26}`" role="img" aria-label="Fifty satellite image patches, only three of them labelled">
    <g v-for="t in tiles" :key="t.k">
      <svg :x="(t.k % cols) * (size + gap)" :y="Math.floor(t.k / cols) * (size + gap)" :width="size" :height="size" :viewBox="`${t.c * P} ${t.r * P} ${P} ${P}`">
        <image :href="t.src" width="389" height="389" />
      </svg>
      <template v-if="labelled[t.k]">
        <rect :x="(t.k % cols) * (size + gap) - 1.5" :y="Math.floor(t.k / cols) * (size + gap) - 1.5" :width="size + 3" :height="size + 3" rx="3" class="lab-frame" />
        <rect :x="(t.k % cols) * (size + gap) - 1.5" :y="Math.floor(t.k / cols) * (size + gap) + size - 12" :width="size + 3" height="13.5" class="lab-tag" />
        <text :x="(t.k % cols) * (size + gap) + size / 2" :y="Math.floor(t.k / cols) * (size + gap) + size - 2" text-anchor="middle" class="lab-text">{{ labelled[t.k] }}</text>
      </template>
    </g>
    <text x="0" :y="rows * (size + gap) + 16" class="cap">50 observations, 3 labels</text>
  </svg>
</template>

<style scoped>
.dvl { display: block; width: 100%; height: auto; font-family: 'Exo 2', Arial, sans-serif; }
.lab-frame { fill: none; stroke: #c93635; stroke-width: 3; }
.lab-tag { fill: #c93635; }
.lab-text { fill: #fff; font-size: 8px; font-weight: 700; }
.cap { fill: #42596d; font-size: 12px; font-style: italic; }
</style>

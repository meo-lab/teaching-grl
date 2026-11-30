<!--
Illustrative CLIP similarity matrix for a batch of 4 satellite images and 4 captions (values are made up).
Training maximises the diagonal (matching pairs) relative to the off-diagonal entries.
"Softmax per row" turns each row into a probability distribution (τ = 0.2): each row is a 4-way classification
"which caption belongs to this image?" – the InfoNCE view of the triplet loss with many negatives.
-->
<script setup lang="ts">
import { computed, ref } from 'vue'

const classes = [
  { name: 'forest', color: '#2f5d3a' },
  { name: 'city', color: '#8a8f96' },
  { name: 'water', color: '#3f6f9e' },
  { name: 'field', color: '#c8c27a' },
]
const S = [
  [0.9, 0.2, 0.3, 0.1],
  [0.2, 0.9, 0.1, 0.2],
  [0.3, 0.1, 0.9, 0.3],
  [0.1, 0.2, 0.3, 0.9],
]
const TAU = 0.2
const soft = ref(false)
const hoverRow = ref(-1)
const M = computed(() => soft.value
  ? S.map((row) => {
      const e = row.map(v => Math.exp(v / TAU))
      const z = e.reduce((a, b) => a + b, 0)
      return e.map(v => v / z)
    })
  : S)
</script>

<template>
  <div class="clip">
    <table @mouseleave="hoverRow = -1">
      <thead>
        <tr>
          <th />
          <th v-for="c in classes" :key="c.name" class="txt">“a satellite image of {{ c.name === 'city' ? 'a city' : c.name === 'water' ? 'water' : `a ${c.name}` }}”</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(c, i) in classes" :key="c.name" :class="{ dim: hoverRow >= 0 && hoverRow !== i }" @mouseenter="hoverRow = i">
          <th><span class="img" :style="{ background: c.color }" /></th>
          <td v-for="(v, j) in M[i]" :key="j" :class="{ diag: i === j }" :style="{ background: i === j ? '#4f8a62' : `rgba(79,138,98,${0.08 + 0.5 * v})` }">{{ v.toFixed(2) }}</td>
        </tr>
      </tbody>
    </table>
    <div class="ax">rows: image embeddings · columns: text embeddings</div>
    <button class="btn" :class="{ on: soft }" @click="soft = !soft">{{ soft ? 'show cosine similarities' : 'softmax per row (τ = 0.2)' }}</button>
  </div>
</template>

<style scoped>
.clip { display: flex; flex-direction: column; align-items: center; gap: 3px; font-size: 13px; color: #1f2328; user-select: none; }
table { border-collapse: separate; border-spacing: 5px; }
th.txt { font-size: 10px; font-weight: 600; color: #00457c; width: 76px; line-height: 1.15; vertical-align: bottom; padding-bottom: 2px; }
.img { display: inline-block; width: 30px; height: 30px; border-radius: 6px; box-shadow: inset 0 0 0 1px rgba(0,0,0,.15); }
td { width: 76px; height: 32px; text-align: center; border-radius: 8px; font: 600 13.5px ui-monospace, Menlo, monospace; color: #2b4a35; transition: background .2s; }
td.diag { color: #fff; }
tr.dim td, tr.dim .img { opacity: 0.35; }
.ax { font-size: 11px; color: #5f6368; }
.btn { font: 600 12px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c; border-radius: 6px; padding: 3px 10px; cursor: pointer; }
.btn.on { color: #b35500; background: #fff1e5; border-color: #b35500; }
</style>

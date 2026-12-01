<script setup lang="ts">
// SeLa (Asano et al. 2020): pseudo-labels must use every cluster equally.
// Left: the network's predictions P (samples x clusters) collapse onto one cluster.
// Right: Sinkhorn-Knopp alternately normalizes rows and columns of P^lambda,
// giving balanced assignments Q. Step through the iterations.
import { computed, ref } from 'vue'

const N = 8
const K = 4
let seed = 11
const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
// logits with a strong bias towards cluster 0 (the collapse tendency)
const logits = Array.from({ length: N }, (_, i) => Array.from({ length: K }, (_, k) => (k === 0 ? 1.6 : 0) + 1.4 * rand() + (k === i % K ? 0.6 : 0)))
const softmax = (row: number[]) => { const m = Math.max(...row); const e = row.map(v => Math.exp(v - m)); const z = e.reduce((a, b) => a + b, 0); return e.map(v => v / z) }
const P = logits.map(softmax)
const lambda = 3

function sinkhorn(iters: number) {
  let Q = P.map(r => r.map(v => v ** lambda))
  for (let it = 0; it < iters; it++) {
    const col = Array.from({ length: K }, (_, k) => Q.reduce((a, r) => a + r[k], 0))
    Q = Q.map(r => r.map((v, k) => v / col[k] / K)) // each cluster gets 1/K of the mass
    Q = Q.map((r) => { const s = r.reduce((a, b) => a + b, 0); return r.map(v => v / s / N) }) // each sample 1/N
  }
  const s = Q.map(r => r.reduce((a, b) => a + b, 0))
  return Q.map((r, i) => r.map(v => v / s[i])) // rows sum to 1 for display
}
const iters = ref(0)
const Q = computed(() => (iters.value === 0 ? P : sinkhorn(iters.value)))
const hard = (M: number[][]) => M.map(r => r.indexOf(Math.max(...r)))
const counts = (M: number[][]) => { const c = Array(K).fill(0); hard(M).forEach(k => c[k]++); return c }
const colors = ['#00457c', '#f29400', '#2f8a4a', '#8f79b8']
const cell = 15
</script>

<template>
  <div class="sinkhorn">
    <div v-for="(M, mi) in [P, Q]" :key="mi" class="mat">
      <div class="m-title">{{ mi === 0 ? 'network predictions P' : iters === 0 ? 'pseudo-labels Q (before)' : `pseudo-labels Q after ${iters} Sinkhorn step${iters > 1 ? 's' : ''}` }}</div>
      <svg :viewBox="`0 0 ${K * cell + 70} ${N * cell + 76}`" class="grid">
        <text v-for="k in K" :key="`h${k}`" :x="40 + (k - 1) * cell + cell / 2" y="10" text-anchor="middle" class="ax">c{{ k }}</text>
        <g v-for="(row, i) in M" :key="i">
          <text x="32" :y="18 + i * cell + cell / 2 + 3" text-anchor="end" class="ax">x{{ i + 1 }}</text>
          <rect v-for="(v, k) in row" :key="k" :x="40 + k * cell" :y="16 + i * cell" :width="cell - 1.5" :height="cell - 1.5" rx="2"
            :style="{ fill: colors[k], fillOpacity: 0.08 + 0.9 * v }" />
          <circle :cx="40 + K * cell + 8" :cy="16 + i * cell + cell / 2" r="4" :style="{ fill: colors[hard(M)[i]] }" />
        </g>
        <!-- cluster sizes (hard assignment) -->
        <g v-for="(c, k) in counts(M)" :key="`c${k}`">
          <rect :x="40 + k * cell" :y="20 + N * cell + 34 - c * 3" :width="cell - 1.5" :height="c * 3" :style="{ fill: colors[k] }" />
          <text :x="40 + k * cell + cell / 2" :y="20 + N * cell + 46" text-anchor="middle" class="ax">{{ c }}</text>
        </g>
        <text x="32" :y="20 + N * cell + 32" text-anchor="end" class="ax">size</text>
      </svg>
    </div>
    <div class="side">
      <p class="note">Clusters predicted by the network collapse onto one cluster.</p>
      <p class="note">Sinkhorn alternately normalizes <b>rows</b> (each sample = one label) and <b>columns</b> (each cluster = N/K samples).</p>
      <div class="buttons">
        <button @click.stop="iters = Math.min(iters + 1, 20)">Sinkhorn step ›</button>
        <button @click.stop="iters = 0">reset</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sinkhorn { display: grid; grid-template-columns: 0.75fr 0.75fr 1.3fr; gap: 14px; align-items: start; font-family: 'Exo 2', Arial, sans-serif; }
.mat { display: flex; flex-direction: column; align-items: center; }
.m-title { font-size: 12.5px; font-weight: 700; color: #123b65; min-height: 32px; text-align: center; }
.grid { width: 100%; height: auto; max-height: 250px; }
.ax { fill: #52697d; font-size: 8.5px; }
.side { display: flex; flex-direction: column; gap: 8px; padding-top: 34px; }
.note { margin: 0; font-size: 13px; line-height: 1.35; color: #42596d; }
.buttons { display: flex; gap: 8px; margin-top: 6px; }
button { font-family: inherit; font-size: 12px; font-weight: 700; color: #00457c; background: #eaf3fb; border: 1.3px solid #3d7fb8; border-radius: 7px; padding: 4px 10px; cursor: pointer; }
</style>

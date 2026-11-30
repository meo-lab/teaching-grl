<script setup lang="ts">
// InfoNCE as classification: which of the K candidates is the positive of the anchor?
// Left: embeddings on the unit circle; right: softmax over cosine similarities / tau.
// The temperature slider shows how tau sharpens the distribution (hard negatives).
import { computed, ref } from 'vue'

const tau = ref(0.3)
// angles in degrees: anchor at 0, positive close, one hard negative, others spread
const cands = [
  { name: 'z⁺', ang: 22, pos: true },
  { name: 'z₁', ang: 50 },
  { name: 'z₂', ang: 110 },
  { name: 'z₃', ang: 160 },
  { name: 'z₄', ang: 205 },
  { name: 'z₅', ang: 260 },
  { name: 'z₆', ang: 310 },
]
const sims = cands.map(c => Math.cos((c.ang * Math.PI) / 180))
const probs = computed(() => {
  const e = sims.map(s => Math.exp(s / tau.value))
  const z = e.reduce((a, b) => a + b, 0)
  return e.map(v => v / z)
})
const loss = computed(() => -Math.log(probs.value[0]))
const R = 92, C = 110
const P = (ang: number) => ({ x: C + R * Math.cos((ang * Math.PI) / 180), y: C - R * Math.sin((ang * Math.PI) / 180) })
</script>

<template>
  <div class="infonce">
    <svg viewBox="0 0 220 220" class="circle" role="img" aria-label="Anchor and candidate embeddings on the unit circle">
      <circle :cx="C" :cy="C" :r="R" class="unit" />
      <line :x1="C" :y1="C" :x2="P(0).x" :y2="P(0).y" class="ray anchor" />
      <line v-for="c in cands" :key="`l${c.name}`" :x1="C" :y1="C" :x2="P(c.ang).x" :y2="P(c.ang).y" class="ray" :class="{ pos: c.pos }" />
      <circle :cx="P(0).x" :cy="P(0).y" r="7" class="pt anchor" />
      <text :x="P(0).x + 10" :y="P(0).y + 4" class="lab">z</text>
      <g v-for="c in cands" :key="c.name">
        <circle :cx="P(c.ang).x" :cy="P(c.ang).y" r="6" class="pt" :class="c.pos ? 'pos' : 'neg'" />
        <text :x="P(c.ang).x + 9 * Math.cos((c.ang * Math.PI) / 180) - 5" :y="P(c.ang).y - 9 * Math.sin((c.ang * Math.PI) / 180) + 4" class="lab">{{ c.name }}</text>
      </g>
    </svg>
    <div class="bars">
      <div class="title">softmax over similarities</div>
      <div v-for="(c, i) in cands" :key="`b${c.name}`" class="row">
        <span class="name" :class="{ pos: c.pos }">{{ c.name }}</span>
        <div class="track"><div class="fill" :class="{ pos: c.pos }" :style="{ width: `${probs[i] * 100}%` }" /></div>
        <span class="p">{{ (probs[i] * 100).toFixed(0) }}%</span>
      </div>
      <label class="slider">temperature τ = {{ tau.toFixed(2) }}
        <input v-model.number="tau" type="range" min="0.05" max="1" step="0.01" @click.stop @keydown.stop>
      </label>
      <div class="loss">loss = −log p(z⁺) = <b>{{ loss.toFixed(2) }}</b></div>
    </div>
  </div>
</template>

<style scoped>
.infonce { display: flex; align-items: center; gap: 22px; font-family: 'Exo 2', Arial, sans-serif; }
.circle { width: 38%; height: auto; }
.unit { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.4; }
.ray { stroke: #c9cfd6; stroke-width: 1; }
.ray.pos { stroke: #2f8a4a; stroke-width: 1.6; }
.ray.anchor { stroke: #00457c; stroke-width: 2; }
.pt.anchor { fill: #00457c; }
.pt.pos { fill: #2f8a4a; }
.pt.neg { fill: #c93635; }
.lab { fill: #263c4f; font-size: 11px; font-style: italic; }
.bars { flex: 1; display: flex; flex-direction: column; gap: 5px; color: #263c4f; }
.title { font-size: 13px; font-weight: 700; color: #123b65; margin-bottom: 2px; }
.row { display: grid; grid-template-columns: 28px 1fr 38px; align-items: center; gap: 8px; font-size: 13px; }
.name { font-style: italic; color: #c93635; }
.name.pos { color: #2f8a4a; font-weight: 700; }
.track { height: 12px; background: #eef2f6; border-radius: 6px; overflow: hidden; }
.fill { height: 100%; background: #e9a8a6; transition: width 200ms ease; }
.fill.pos { background: #2f8a4a; }
.p { text-align: right; font-variant-numeric: tabular-nums; }
.slider { margin-top: 6px; font-size: 13px; display: flex; align-items: center; gap: 10px; }
.slider input { flex: 1; accent-color: #00457c; }
.loss { font-size: 13px; color: #42596d; }
</style>

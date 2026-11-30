<script setup lang="ts">
// Multi-head attention, in the style of the preceding attention slides.
// Steps (slide clicks): 0 one head: Z^1 = SelfAttention_{W_Q^1,W_K^1,W_V^1}(X) ·
// 1 three heads with their own weights and attention patterns ·
// 2 the head outputs are concatenated · 3 output projection W_O gives Z.
// Head colours follow the self-attention time-series animation (orange, dark grey, blue).
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import SvgMath from './SvgMath.vue'

const { $clicks } = useSlideContext()
const step = computed(() => $clicks.value)

const T = 6
const d = 3
const range = (n: number) => Array.from({ length: n }, (_, i) => i)

// input tokens x_1..x_6 (top row)
const tokenX = (i: number) => 245 + i * 72

// heads: centre x, colour and a characteristic attention pattern (rows: queries, columns: keys)
const heads = [
  { n: 1, cx: 165, color: '#d9622b', light: '#fbe3d6', pattern: (q: number, k: number) => Math.exp(-((q - k) ** 2) / 0.8) }, // neighbours
  { n: 2, cx: 425, color: '#3a3f47', light: '#e3e5e8', pattern: (q: number, k: number) => (k === 1 ? 1 : k === 4 ? 0.7 : 0.08) + 0 * q }, // a few key tokens
  { n: 3, cx: 685, color: '#2b7bd6', light: '#dbe9fa', pattern: (q: number, k: number) => 0.35 + 0.3 * Math.cos((q + k) * 1.3) }, // broad context
]
const attn = heads.map(h => range(T).map((q) => {
  const row = range(T).map(k => h.pattern(q, k))
  const m = Math.max(...row)
  return row.map(v => v / m)
}))
// head output Z^h: T x d blocks (example shading)
const zShade = (h: number, i: number, c: number) => 0.3 + 0.6 * Math.abs(Math.sin(1.7 * h + 0.9 * i + 2.3 * c))

const cell = 11 // head output cells
const acell = 12.5 // attention pattern cells
const headTop = 86
const headH = 146
const zTop = 258 // head outputs (steps 0-1)
const catTop = 332 // concatenated outputs (step 2+)
const catX = 268 // left edge of the concatenated block
// where each head's output block sits: below its head (steps 0-1) or side by side in the concat (step 2+)
const blockPos = (h: number) => (step.value >= 2
  ? { x: catX + h * d * cell, y: catTop }
  : { x: heads[h].cx - (d * cell) / 2, y: zTop })
const woX = catX + 3 * d * cell + 40
const outX = woX + 66
</script>

<template>
  <div class="mha">
    <svg viewBox="0 0 850 435" role="img" aria-label="Multi-head attention: several self-attention heads with their own weights process the same tokens; their outputs are concatenated and mixed by an output projection">
      <defs>
        <marker id="mha-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#193b5b" /></marker>
      </defs>
      <rect x="4" y="4" width="842" height="427" rx="19" class="stage-bg" />

      <!-- input tokens X -->
      <g v-for="i in range(T)" :key="`x${i}`">
        <rect v-for="part in 5" :key="part" :x="tokenX(i) - 27 + (part - 1) * 11" y="24" width="11" height="11" class="input-part" />
      </g>
      <text x="200" y="35" text-anchor="end" class="mlabel input-t">X</text>

      <!-- arrows from X to the heads -->
      <path d="M425 38 V62" class="flow" />
      <path v-for="(h, k) in heads" :key="`a${h.n}`" :d="`M425 62 H${h.cx} V${headTop - 4}`" class="flow fade" :class="{ 'is-gone': k > 0 && step < 1 }" marker-end="url(#mha-arrow)" />

      <!-- heads -->
      <g v-for="(h, k) in heads" :key="`h${h.n}`" class="fade" :class="{ 'is-gone': k > 0 && step < 1 }">
        <rect :x="h.cx - 112" :y="headTop" width="224" :height="headH" rx="12" class="head-box" :style="{ fill: h.light, stroke: h.color }" />
        <text :x="h.cx" :y="headTop + 20" text-anchor="middle" class="head-title" :style="{ fill: h.color }">head {{ h.n }}</text>
        <foreignObject :x="h.cx - 110" :y="headTop + 26" width="220" height="30">
          <div xmlns="http://www.w3.org/1999/xhtml" class="center">
            <SvgMath :tex="`\\operatorname{SelfAttention}_{W_Q^{${h.n}},W_K^{${h.n}},W_V^{${h.n}}}`" :size="12" :color="h.color" />
          </div>
        </foreignObject>
        <!-- characteristic attention pattern of this head -->
        <g v-for="q in range(T)" :key="q">
          <rect v-for="kk in range(T)" :key="kk" :x="h.cx - 3 * acell + kk * acell" :y="headTop + 60 + q * acell" :width="acell - 1" :height="acell - 1"
            :style="{ fill: h.color, fillOpacity: 0.08 + 0.85 * attn[k][q][kk] }" />
        </g>
        <path :d="`M${h.cx} ${headTop + headH} V${zTop - 22}`" class="flow fade" :class="{ 'is-gone': step >= 2 }" marker-end="url(#mha-arrow)" />
      </g>

      <!-- head outputs Z^h: below the heads, then side by side (concatenation) -->
      <g v-for="(h, k) in heads" :key="`z${h.n}`" class="fade block" :class="{ 'is-gone': k > 0 && step < 1 }" :style="{ transform: `translate(${blockPos(k).x}px, ${blockPos(k).y}px)` }">
        <g v-for="i in range(T)" :key="i">
          <rect v-for="c in range(d)" :key="c" :x="c * cell" :y="i * cell" :width="cell - 1" :height="cell - 1"
            :style="{ fill: h.color, fillOpacity: zShade(k, i, c) }" />
        </g>
        <text :x="d * cell / 2" y="-5" text-anchor="middle" class="zlabel" :style="{ fill: h.color }">Z<tspan class="sup" dy="-5">{{ h.n }}</tspan></text>
      </g>

      <!-- step 2: concatenation bracket -->
      <g class="fade" :class="{ 'is-gone': step < 2 }">
        <path :d="`M${catX - 6} ${catTop + T * cell + 6} V${catTop + T * cell + 12} H${catX + 3 * d * cell + 6} V${catTop + T * cell + 6}`" class="bracket" />
        <text :x="catX + 3 * d * cell / 2" :y="catTop + T * cell + 28" text-anchor="middle" class="caption">concatenate · T × 3d</text>
      </g>

      <!-- step 3: output projection W_O and output Z -->
      <g class="fade" :class="{ 'is-gone': step < 3 }">
        <path :d="`M${catX + 3 * d * cell + 4} ${catTop + T * cell / 2} H${woX - 4}`" class="flow" marker-end="url(#mha-arrow)" />
        <rect :x="woX" :y="catTop + T * cell / 2 - 26" width="34" height="52" rx="6" class="wo-box" />
        <text :x="woX + 17" :y="catTop + T * cell / 2 + 4" text-anchor="middle" class="wo-label">W<tspan class="wo-sub" dy="5">O</tspan></text>
        <path :d="`M${woX + 36} ${catTop + T * cell / 2} H${outX - 4}`" class="flow" marker-end="url(#mha-arrow)" />
        <g v-for="i in range(T)" :key="`o${i}`">
          <rect v-for="c in range(d)" :key="c" :x="outX + c * (cell + 3)" :y="catTop + i * (cell)" :width="cell + 2" :height="cell - 1" class="out-part" />
        </g>
        <text :x="outX + 3 * (cell + 3) + 10" :y="catTop + T * cell / 2 + 6" class="mlabel out-t">Z</text>
      </g>

      <!-- step 0: hint where the other heads will appear -->
      <text x="555" y="160" class="caption fade" :class="{ 'is-gone': step >= 1 }">one set of weights → one attention pattern</text>
    </svg>

    <aside class="explain">
      <template v-if="step === 0">
        <h3>One head</h3>
        <SvgMath tex="Z^1=\operatorname{SelfAttention}_{W_Q^1,W_K^1,W_V^1}(X)" :size="10.5" color="#153b65" />
              </template>
      <template v-else-if="step === 1">
        <h3>Several heads</h3>
        <SvgMath tex="Z^h=\operatorname{SelfAttention}_{W_Q^h,W_K^h,W_V^h}(X)" :size="10.5" color="#153b65" />
        <p class="note">Own weights per head: e.g. neighbours, key tokens, broad context.</p>
      </template>
      <template v-else-if="step === 2">
        <h3>Concatenate</h3>
        <SvgMath tex="[\,Z^1\;Z^2\;Z^3\,]\in\mathbb{R}^{T\times 3d}" :size="12" color="#153b65" />
        <p class="note">Each token carries the outputs of all heads.</p>
      </template>
      <template v-else>
        <h3>Mix the heads</h3>
        <SvgMath tex="\operatorname{MultiHead}(X)=[\,Z^1\;\cdots\;Z^H\,]\,W_O" :size="11" color="#153b65" />
        <p class="note"><i>W<sub>O</sub></i> mixes the heads and maps back to the token size.</p>
      </template>
    </aside>
  </div>
</template>

<style scoped>
.mha { width: 100%; display: flex; align-items: flex-start; gap: 11px; }
svg { display: block; width: min(77%, 850px); min-width: 0; height: auto; flex: 1 1 auto; font-family: 'Exo 2', Arial, sans-serif; overflow: visible; }
.stage-bg { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.3; }
.input-part { fill: #d8e9f7; stroke: #739cbd; stroke-width: .8; }
.mlabel { font: italic 700 22px Georgia, serif; }
.input-t { fill: #1a4f80; }
.out-t { fill: #4a3a78; }
.flow { fill: none; stroke: #193b5b; stroke-width: 1.8; }
.head-box { stroke-width: 1.8; }
.head-title { font-size: 16px; font-weight: 700; }
.center { display: flex; justify-content: center; align-items: center; height: 100%; }
.block { transition: transform 900ms ease-in-out, opacity 600ms ease; }
.zlabel { font: italic 700 15px Georgia, serif; }
.zlabel .sup { font-size: 10px; }
.bracket { fill: none; stroke: #5d7183; stroke-width: 1.4; }
.caption { fill: #42596d; font-size: 13px; font-style: italic; }
.wo-box { fill: #e3daf7; stroke: #8f79b8; stroke-width: 1.5; }
.wo-label { fill: #12324f; font: italic 700 16px Georgia, serif; }
.wo-sub { font: 700 10px 'Exo 2', Arial, sans-serif; font-style: normal; }
.out-part { fill: #e3daf7; stroke: #8f79b8; stroke-width: 1; }
.fade { transition: opacity 600ms ease; }
.fade.is-gone { opacity: 0; pointer-events: none; }
.explain { flex: 0 0 218px; width: 218px; min-width: 0; box-sizing: border-box; min-height: 249px; padding: 12px 13px; border: 1.4px solid #e6ae8a; border-radius: 14px; background: #fffaf5; color: #263c4f; display: flex; flex-direction: column; gap: 8px; }
.explain h3 { margin: 0; color: #123b65; font-size: 18px; line-height: 1.15; }
.note { margin: 0; font-size: 13px; line-height: 1.38; color: #42596d; }
</style>

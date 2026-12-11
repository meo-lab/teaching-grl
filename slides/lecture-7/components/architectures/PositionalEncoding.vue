<script setup lang="ts">
// Positional encoding, follow-up to "Attention Is All You Need?".
// The index t = 1..6 is fixed; tokens x_t carry the content and can move.
// Steps (slide clicks): 0 tokens -> self-attention -> outputs ·
// 1 swap two tokens: outputs swap the same way (order is invisible) ·
// 2 add p_t = PE(t), which depends only on the index t · 3 sinusoidal encoding over t.
// (centre box: Z = SelfAttention_{W_Q,W_K,W_V}(X), with X + P from step 2)
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import SvgMath from './SvgMath.vue'

const { $clicks } = useSlideContext()
const step = computed(() => $clicks.value)

const times = [1, 2, 3, 4, 5, 6]
const centers = [85, 215, 345, 475, 605, 735]
const sub = (n: number) => '₀₁₂₃₄₅₆'[n]
// the two tokens that swap places on click 1
const swapA = 1
const swapB = 4
const shift = (i: number) => (step.value !== 1 ? 0 : i === swapA ? centers[swapB] - centers[swapA] : i === swapB ? centers[swapA] - centers[swapB] : 0)

// sinusoidal positional encoding (Vaswani et al. 2017), d = 16
const d = 16
const pe = (t: number, k: number) => {
  const i = Math.floor(k / 2)
  const angle = t / 10000 ** ((2 * i) / d)
  return k % 2 === 0 ? Math.sin(angle) : Math.cos(angle)
}
const rdbu = ['#053061', '#2064aa', '#4393c3', '#90c4dd', '#d1e5f0', '#f6f6f6', '#fddbc7', '#f3a380', '#d6604d', '#b0172a', '#67001f']
const color = (v: number) => rdbu[Math.round(((v + 1) / 2) * (rdbu.length - 1))]
// heatmap: positions 0..63 (x); rows grouped as sin dims (top) and cos dims (bottom)
const positions = Array.from({ length: 64 }, (_, t) => t)
const dims = [...Array.from({ length: d / 2 }, (_, i) => 2 * i), ...Array.from({ length: d / 2 }, (_, i) => 2 * i + 1)]
const hm = { x: 92, y: 296, w: 11.6, h: 6.2 }
// the six cells of p_t: the three fastest sin and the three fastest cos dimensions
const pDims = [0, 2, 4, 1, 3, 5]
</script>

<template>
  <div class="pos-enc">
    <svg viewBox="0 0 850 435" role="img" aria-label="Self-attention cannot tell the order of its inputs; adding a sinusoidal position vector to each input fixes this">
      <defs>
        <marker id="pe-arrow" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0 L9 4.5 L0 9 Z" fill="#193b5b" /></marker>
        <marker id="pe-swap-arrow" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0 L9 4.5 L0 9 Z" fill="#c93635" /></marker>
      </defs>
      <rect x="4" y="4" width="842" height="427" rx="19" class="stage-bg" />

      <!-- fixed positions: index t, position vector p_t = PE(t) (step 2+), arrow -->
      <g v-for="(time, i) in times" :key="`pos${time}`">
        <text :x="centers[i]" y="26" text-anchor="middle" class="time">t = {{ time }}</text>
        <g class="fade" :class="{ 'is-gone': step < 2 }">
          <text :x="centers[i]" y="72" text-anchor="middle" class="plus">+</text>
          <rect v-for="part in 6" :key="`p${part}`" :x="centers[i] - 33 + (part - 1) * 11" y="78" width="11" height="11" class="pos-part" :style="{ fill: color(pe(time, pDims[part - 1])) }" />
          <text :x="centers[i] + 38" y="88" class="pos-name">p{{ sub(time) }}</text>
        </g>
        <path :d="`M${centers[i]} ${step >= 2 ? 92 : 56} V132`" class="arrow" marker-end="url(#pe-arrow)" />
      </g>

      <!-- tokens x_t (content): x2 and x5 swap places on step 1 -->
      <g v-for="(time, i) in times" :key="`in${time}`" class="token" :style="{ transform: `translateX(${shift(i)}px)` }">
        <rect v-for="part in 6" :key="part" :x="centers[i] - 33 + (part - 1) * 11" y="40" width="11" height="11" class="input-part" />
        <text :x="centers[i] + 38" y="51" class="vector-name" :class="{ 'is-swapped': step === 1 && (i === swapA || i === swapB) }">x{{ sub(time) }}</text>
      </g>

      <!-- self-attention block -->
      <rect x="34" y="140" width="782" height="52" rx="12" class="attn-box" />
      <foreignObject x="34" y="140" width="782" height="52">
        <div xmlns="http://www.w3.org/1999/xhtml" class="attn-math">
          <SvgMath v-if="step < 2" tex="Z=\operatorname{SelfAttention}_{W_Q,W_K,W_V}(X)" :size="19" color="#9b4200" />
          <SvgMath v-else tex="Z=\operatorname{SelfAttention}_{W_Q,W_K,W_V}(X+P)" :size="19" color="#9b4200" />
        </div>
      </foreignObject>

      <!-- outputs z_t, swapping along with the inputs -->
      <g v-for="(time, i) in times" :key="`out${time}`" class="token" :style="{ transform: `translateX(${shift(i)}px)` }">
        <path :d="`M${centers[i]} 196 V232`" class="arrow" marker-end="url(#pe-arrow)" />
        <rect v-for="part in 3" :key="part" :x="centers[i] - 30 + (part - 1) * 20" y="240" width="20" height="20" class="out-part" />
        <text :x="centers[i] + 36" y="256" class="out-name" :class="{ 'is-swapped': step === 1 && (i === swapA || i === swapB) }">z{{ sub(time) }}</text>
      </g>

      <!-- step 1: swap arrows and message -->
      <g class="fade" :class="{ 'is-gone': step !== 1 }">
        <path :d="`M${centers[swapA] + 8} 60 C${centers[swapA] + 70} 82 ${centers[swapB] - 70} 82 ${centers[swapB] - 8} 60`" class="swap-arrow" marker-end="url(#pe-swap-arrow)" marker-start="url(#pe-swap-arrow)" />
        <rect x="120" y="300" width="610" height="80" rx="12" class="note-box" />
        <text x="425" y="330" text-anchor="middle" class="note-lead">Swap two tokens → their outputs swap the same way</text>
        <text x="425" y="358" text-anchor="middle" class="note-text">Self-attention treats the tokens as a set.</text>
      </g>

      <!-- step 2: message -->
      <g class="fade" :class="{ 'is-gone': step !== 2 }">
        <rect x="120" y="300" width="610" height="80" rx="12" class="note-box" />
        <text x="425" y="330" text-anchor="middle" class="note-lead">Add a vector p<tspan class="sub-t" dy="4">t</tspan><tspan dy="-4"> that encodes the index t</tspan></text>
        <text x="425" y="358" text-anchor="middle" class="note-text">p<tspan class="sub-t" dy="3">t</tspan><tspan dy="-3"> depends only on the position.</tspan></text>
      </g>

      <!-- step 3+: sinusoidal encoding heatmap -->
      <g class="fade" :class="{ 'is-gone': step < 3 }">
        <g v-for="t in positions" :key="`hm${t}`">
          <rect v-for="(k, r) in dims" :key="k" :x="hm.x + t * hm.w" :y="hm.y + r * hm.h" :width="hm.w + 0.3" :height="hm.h + 0.3" :style="{ fill: color(pe(t, k)) }" />
        </g>
        <rect :x="hm.x" :y="hm.y" :width="64 * hm.w" :height="d * hm.h" class="hm-frame" />
        <text :x="hm.x" :y="hm.y + d * hm.h + 14" class="hm-axis">0</text>
        <text :x="hm.x + 64 * hm.w" :y="hm.y + d * hm.h + 14" text-anchor="end" class="hm-axis">63</text>
        <text :x="hm.x + 32 * hm.w" :y="hm.y + d * hm.h + 14" text-anchor="middle" class="hm-axis">index t →</text>
        <text :x="hm.x - 8" :y="hm.y + d * hm.h / 4 + 4" text-anchor="end" class="hm-axis">sin</text>
        <text :x="hm.x - 8" :y="hm.y + 3 * d * hm.h / 4 + 4" text-anchor="end" class="hm-axis">cos</text>
        <line :x1="hm.x" :x2="hm.x + 64 * hm.w" :y1="hm.y + d * hm.h / 2" :y2="hm.y + d * hm.h / 2" class="hm-split" />
        <text :x="hm.x - 34" :y="hm.y + d * hm.h / 2 + 5" text-anchor="end" class="hm-axis-strong">p<tspan class="sub" dy="3">t</tspan></text>
        <!-- the six positions of the tokens above -->
        <rect v-for="t in times" :key="`mark${t}`" :x="hm.x + t * hm.w" :y="hm.y - 1" :width="hm.w" :height="d * hm.h + 2" class="hm-mark" />
        <text :x="hm.x + 3.5 * hm.w" :y="hm.y - 4" text-anchor="middle" class="hm-axis-mark">t = 1…6</text>
        <!-- colour bar -->
        <rect v-for="(c, k) in rdbu" :key="`cb${k}`" :x="hm.x + 64 * hm.w + 14" :y="hm.y + (rdbu.length - 1 - k) * (d * hm.h / rdbu.length)" width="8" :height="d * hm.h / rdbu.length + 0.3" :style="{ fill: c }" />
        <text :x="hm.x + 64 * hm.w + 26" :y="hm.y + 7" class="hm-axis">1</text>
        <text :x="hm.x + 64 * hm.w + 26" :y="hm.y + d * hm.h" class="hm-axis">-1</text>
      </g>
    </svg>

    <aside class="explain">
      <template v-if="step <= 1">
        <h3>Self-attention sees a set</h3>
        <p class="note">The weights depend on token contents, not on positions.</p>
        <template v-if="step === 1">
          <SvgMath tex="f(PX)=P\,f(X)" :size="15" color="#153b65" />
          <p class="small">Self-attention is <em>permutation equivariant</em>.</p>
        </template>
      </template>
      <template v-else-if="step === 2">
        <h3>Add the position</h3>
        <SvgMath tex="\tilde{x}_t=x_t+p_t" :size="16" color="#153b65" />
        <p class="note">One fixed vector per index <i>t</i>, same size as <i>x<sub>t</sub></i>.</p>
      </template>
      <template v-else>
        <h3>Sinusoidal encoding</h3>
        <div class="eqs">
          <SvgMath tex="p_{t,2i}=\sin\!\big(t/10000^{2i/d}\big)" :size="11.5" color="#153b65" />
          <SvgMath tex="p_{t,2i+1}=\cos\!\big(t/10000^{2i/d}\big)" :size="11.5" color="#153b65" />
        </div>
        <p class="small">Waves of different frequencies: fast ones separate neighbours, slow ones give the coarse position.</p>
      </template>
    </aside>
  </div>
</template>

<style scoped>
.pos-enc { width: 100%; display: flex; align-items: flex-start; gap: 11px; }
svg { display: block; width: min(77%, 850px); min-width: 0; height: auto; flex: 1 1 auto; font-family: 'Exo 2', Arial, sans-serif; overflow: visible; }
.stage-bg { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.3; }
.token { transition: transform 900ms ease-in-out; }
.time { fill: #1a3654; font-size: 17px; font-weight: 650; }
.vector-name { fill: #283a4b; font-size: 16px; font-style: italic; transition: fill 400ms ease; }
.vector-name.is-swapped, .out-name.is-swapped { fill: #c93635; }
.sub-t { font-size: 13px; }
.hm-mark { fill: none; stroke: #12324f; stroke-width: 1.4; }
.hm-axis-mark { fill: #12324f; font-size: 11px; font-weight: 700; }
.input-part { fill: #d8e9f7; stroke: #739cbd; stroke-width: .8; }
.pos-part { stroke: #8a8f99; stroke-width: .6; }
.plus { fill: #42596d; font-size: 16px; font-weight: 700; }
.pos-name { fill: #8a4b12; font: italic 15px Georgia, serif; }
.arrow { fill: none; stroke: #193b5b; stroke-width: 2.1; transition: d 400ms ease; }
.attn-box { fill: #ffead8; stroke: #d16b25; stroke-width: 1.7; }
.attn-math { display: flex; align-items: center; justify-content: center; height: 100%; }
.out-part { fill: #e3daf7; stroke: #8f79b8; stroke-width: 1; }
.out-name { fill: #17466f; font: italic 15px Georgia, serif; transition: fill 400ms ease; }
.swap-arrow { fill: none; stroke: #c93635; stroke-width: 2.2; }
.note-box { fill: #eaf3fb; stroke: #a9c6dd; stroke-width: 1; }
.note-lead { fill: #153b65; font-size: 19px; font-weight: 700; }
.note-text { fill: #42596d; font-size: 16px; }
.hm-frame { fill: none; stroke: #5d7183; stroke-width: .8; }
.hm-axis { fill: #42596d; font-size: 11px; }
.hm-axis-strong { fill: #8a4b12; font: italic 17px Georgia, serif; }
.hm-axis-strong .sub { font-size: 11px; }
.hm-split { stroke: #fff; stroke-width: 1.5; }
.fade { transition: opacity 600ms ease; }
.fade.is-gone { opacity: 0; pointer-events: none; }
.explain { flex: 0 0 218px; box-sizing: border-box; min-height: 249px; padding: 12px 13px; border: 1.4px solid #e6ae8a; border-radius: 14px; background: #fffaf5; color: #263c4f; display: flex; flex-direction: column; gap: 6px; }
.explain h3 { margin: 0 0 4px; color: #123b65; font-size: 18px; line-height: 1.15; }
.eqs { display: flex; flex-direction: column; align-items: flex-start; gap: 6px; }
.note { margin: 0; font-size: 13px; line-height: 1.35; color: #42596d; }
.small { margin: 0; font-size: 12px; line-height: 1.35; color: #52697d; }
.hint { margin-top: auto; padding: 8px 9px; border-radius: 9px; background: #eaf3fb; border: 1px solid #a9c6dd; font-size: 12px; line-height: 1.35; color: #153b65; }
</style>

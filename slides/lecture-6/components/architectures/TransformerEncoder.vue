<script setup lang="ts">
// The Transformer encoder block (original 2017 post-norm layout), built step by step.
// Steps (slide clicks): 0 tokens -> multi-head self-attention (token mixing) ·
// 1 residual + Add & Norm · 2 feed-forward MLP per token (feature mixing) ·
// 3 residual + Add & Norm -> contextualized tokens · 4 stack N blocks.
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import SvgMath from './SvgMath.vue'

const { $clicks } = useSlideContext()
const step = computed(() => $clicks.value)

const T = 6
const range = (n: number) => Array.from({ length: n }, (_, i) => i)
const cx = 330 // centre of the stack
const boxW = 380
const colX = (i: number) => cx + (i - (T - 1) / 2) * 58 // token columns
const L = cx - boxW / 2
const R = cx + boxW / 2

// vertical layout
const inY = 24 // input tokens
const mhsa = { y: 72, h: 68 }
const an1 = { y: 164, h: 36 }
const ffn = { y: 236, h: 68 }
const an2 = { y: 328, h: 36 }
const outY = 396 // output tokens
</script>

<template>
  <div class="encoder">
    <svg viewBox="0 0 850 435" role="img" aria-label="Transformer encoder block: multi-head self-attention and a per-token feed-forward network, each followed by a residual connection and layer normalization; N blocks are stacked">
      <defs>
        <marker id="enc-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#193b5b" /></marker>
        <marker id="enc-res-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#3d7fb8" /></marker>
      </defs>
      <rect x="4" y="4" width="842" height="427" rx="19" class="stage-bg" />

      <!-- input tokens X + P -->
      <g v-for="i in range(T)" :key="`in${i}`">
        <rect v-for="part in 4" :key="part" :x="colX(i) - 24 + (part - 1) * 12" :y="inY" width="12" height="12" class="input-part" />
      </g>
      <text :x="L - 12" :y="inY + 11" text-anchor="end" class="tok-label">X + P</text>

      <!-- ===== multi-head self-attention: token mixing ===== -->
      <path :d="`M${cx} ${inY + 14} V${mhsa.y - 3}`" class="flow" marker-end="url(#enc-arrow)" />
      <rect :x="L" :y="mhsa.y" :width="boxW" :height="mhsa.h" rx="12" class="box attn" />
      <text :x="cx" :y="mhsa.y + mhsa.h / 2 + 7" text-anchor="middle" class="box-label attn-t halo">Multi-head self-attention</text>
      <text :x="L - 14" :y="mhsa.y + 24" text-anchor="end" class="side-lead attn-t">Token mixing</text>
      <text :x="L - 14" :y="mhsa.y + 42" text-anchor="end" class="side-note">across positions</text>

      <!-- ===== Add & Norm 1 with residual ===== -->
      <g class="fade" :class="{ 'is-gone': step < 1 }">
        <path :d="`M${cx} ${mhsa.y + mhsa.h + 2} V${an1.y - 3}`" class="flow" marker-end="url(#enc-arrow)" />
        <rect :x="L" :y="an1.y" :width="boxW" :height="an1.h" rx="10" class="box norm" />
        <text :x="cx" :y="an1.y + an1.h / 2 + 6" text-anchor="middle" class="box-label norm-t">Add &amp; Norm</text>
        <path :d="`M${cx} ${inY + 30} H${R + 30} Q${R + 44} ${inY + 30} ${R + 44} ${inY + 44} V${an1.y + an1.h / 2 - 14} Q${R + 44} ${an1.y + an1.h / 2} ${R + 30} ${an1.y + an1.h / 2} H${R + 3}`" class="residual" marker-end="url(#enc-res-arrow)" />
        <text :x="R + 54" :y="an1.y - 6" class="res-label">residual</text>
      </g>
      <!-- step 0 only: the attention output goes straight to the tokens -->
      <path :d="`M${cx} ${mhsa.y + mhsa.h + 2} V${outY - 3}`" class="flow fade" :class="{ 'is-gone': step >= 1 }" marker-end="url(#enc-arrow)" />

      <!-- ===== feed-forward MLP: feature mixing ===== -->
      <g class="fade" :class="{ 'is-gone': step < 2 }">
        <path :d="`M${cx} ${an1.y + an1.h + 2} V${ffn.y - 3}`" class="flow" marker-end="url(#enc-arrow)" />
        <rect :x="L" :y="ffn.y" :width="boxW" :height="ffn.h" rx="12" class="box ffn" />
        <text :x="cx" :y="ffn.y + ffn.h / 2 + 7" text-anchor="middle" class="box-label ffn-t halo">Feed-forward network (MLP)</text>
        <text :x="L - 14" :y="ffn.y + 24" text-anchor="end" class="side-lead ffn-t">Feature mixing</text>
        <text :x="L - 14" :y="ffn.y + 42" text-anchor="end" class="side-note">within each token</text>
      </g>
      <path :d="`M${cx} ${an1.y + an1.h + 2} V${outY - 3}`" class="flow fade" :class="{ 'is-gone': step !== 1 }" marker-end="url(#enc-arrow)" />

      <!-- ===== Add & Norm 2 with residual ===== -->
      <g class="fade" :class="{ 'is-gone': step < 3 }">
        <path :d="`M${cx} ${ffn.y + ffn.h + 2} V${an2.y - 3}`" class="flow" marker-end="url(#enc-arrow)" />
        <rect :x="L" :y="an2.y" :width="boxW" :height="an2.h" rx="10" class="box norm" />
        <text :x="cx" :y="an2.y + an2.h / 2 + 6" text-anchor="middle" class="box-label norm-t">Add &amp; Norm</text>
        <path :d="`M${cx} ${an1.y + an1.h + 12} H${R + 30} Q${R + 44} ${an1.y + an1.h + 12} ${R + 44} ${an1.y + an1.h + 26} V${an2.y + an2.h / 2 - 14} Q${R + 44} ${an2.y + an2.h / 2} ${R + 30} ${an2.y + an2.h / 2} H${R + 3}`" class="residual" marker-end="url(#enc-res-arrow)" />
        <text :x="R + 54" :y="an2.y - 6" class="res-label">residual</text>
        <path :d="`M${cx} ${an2.y + an2.h + 2} V${outY - 3}`" class="flow" marker-end="url(#enc-arrow)" />
      </g>
      <path :d="`M${cx} ${ffn.y + ffn.h + 2} V${outY - 3}`" class="flow fade" :class="{ 'is-gone': step !== 2 }" marker-end="url(#enc-arrow)" />

      <!-- output tokens -->
      <g v-for="i in range(T)" :key="`out${i}`">
        <rect v-for="part in 4" :key="part" :x="colX(i) - 24 + (part - 1) * 12" :y="outY" width="12" height="12" class="out-part" />
      </g>
      <text :x="colX(T - 1) + 36" :y="outY + 11" class="tok-label out-t">{{ step >= 3 ? 'contextualized tokens' : 'tokens' }}</text>

      <!-- ===== step 4: stack N blocks ===== -->
      <g class="fade" :class="{ 'is-gone': step < 4 }">
        <rect :x="L - 8" :y="mhsa.y - 10" :width="boxW + 16" :height="an2.y + an2.h - mhsa.y + 20" rx="16" class="block-frame" />
        <path :d="`M${R + 110} ${mhsa.y - 10} h10 V${an2.y + an2.h + 10} h-10`" class="nbracket" />
        <text :x="R + 132" :y="(mhsa.y + an2.y + an2.h) / 2 + 2" class="n-label">× N</text>
        <text :x="R + 132" :y="(mhsa.y + an2.y + an2.h) / 2 + 24" class="caption">stack N blocks</text>
      </g>
    </svg>

    <aside class="explain">
      <template v-if="step === 0">
        <h3>Token mixing</h3>
        <SvgMath tex="Z=\operatorname{MultiHead}(X)" :size="14" color="#153b65" />
        <p class="note">Every token looks at all others.</p>
      </template>
      <template v-else-if="step === 1">
        <h3>Residual + norm</h3>
        <SvgMath tex="Z'=\operatorname{LayerNorm}\big(X+\operatorname{MultiHead}(X)\big)" :size="10" color="#153b65" />
        <p class="note">The layer learns a correction to its input, as in ResNets.</p>
      </template>
      <template v-else-if="step === 2">
        <h3>Feature mixing</h3>
        <SvgMath tex="\operatorname{FFN}(z)=W_2\,\operatorname{ReLU}(W_1 z)" :size="12" color="#1f6b3a" />
        <p class="note">The same MLP for <strong>every token separately</strong>.</p>
      </template>
      <template v-else-if="step === 3">
        <h3>One encoder block</h3>
        <SvgMath tex="Y=\operatorname{LayerNorm}\big(Z'+\operatorname{FFN}(Z')\big)" :size="10.5" color="#153b65" />
        <p class="note">Each output token depends on the whole sequence.</p>
      </template>
      <template v-else>
        <h3>Stack N blocks</h3>
        <SvgMath tex="\operatorname{Encoder}(X)=\operatorname{Block}_N\circ\cdots\circ\operatorname{Block}_1(X+P)" :size="9" color="#153b65" />
        <p class="note">Original Transformer: N = 6. The backbone of ViTs and many foundation models.</p>
      </template>
    </aside>
  </div>
</template>

<style scoped>
.encoder { width: 100%; display: flex; align-items: flex-start; gap: 11px; }
svg { display: block; width: min(77%, 850px); min-width: 0; height: auto; flex: 1 1 auto; font-family: 'Exo 2', Arial, sans-serif; overflow: visible; }
.stage-bg { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.3; }
.input-part { fill: #d8e9f7; stroke: #739cbd; stroke-width: .8; }
.out-part { fill: #e3daf7; stroke: #8f79b8; stroke-width: .8; }
.tok-label { fill: #1a4f80; font-size: 14px; font-style: italic; font-weight: 600; }
.tok-label.out-t { fill: #4a3a78; }
.flow { fill: none; stroke: #193b5b; stroke-width: 1.8; }
.box { stroke-width: 1.7; }
.box.attn { fill: #ffead8; stroke: #d16b25; }
.box.norm { fill: #eaf3fb; stroke: #3d7fb8; }
.box.ffn { fill: #e0f0e5; stroke: #47845c; }
.box-label { font-size: 21px; font-weight: 700; }
.halo { paint-order: stroke; stroke-width: 6px; stroke-linejoin: round; }
.attn-t { fill: #9b4200; }
.attn-t.halo { stroke: #ffead8; }
.norm-t { fill: #1f5c8f; font-size: 17px; }
.ffn-t { fill: #2f6b45; }
.ffn-t.halo { stroke: #e0f0e5; }
.side-lead { font-size: 16px; font-weight: 700; }
.side-note { fill: #52697d; font-size: 13px; }
.residual { fill: none; stroke: #3d7fb8; stroke-width: 2.2; stroke-linejoin: round; }
.res-label { fill: #3d7fb8; font-size: 13px; font-style: italic; }
.block-frame { fill: none; stroke: #5d7183; stroke-width: 1.4; stroke-dasharray: 6 4; }
.nbracket { fill: none; stroke: #12324f; stroke-width: 2; }
.n-label { fill: #12324f; font-size: 26px; font-weight: 800; }
.caption { fill: #42596d; font-size: 13px; font-style: italic; }
.fade { transition: opacity 600ms ease; }
.fade.is-gone { opacity: 0; pointer-events: none; }
.explain { flex: 0 0 218px; width: 218px; min-width: 0; box-sizing: border-box; min-height: 249px; padding: 12px 13px; border: 1.4px solid #e6ae8a; border-radius: 14px; background: #fffaf5; color: #263c4f; display: flex; flex-direction: column; gap: 8px; }
.explain h3 { margin: 0; color: #123b65; font-size: 18px; line-height: 1.15; }
.note { margin: 0; font-size: 13px; line-height: 1.38; color: #42596d; }
.note strong { color: #123b65; }
</style>

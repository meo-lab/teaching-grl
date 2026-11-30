<script setup lang="ts">
// The full Transformer encoder, zooming out from one encoder block.
// Step 0 reproduces the final view of "Transformer Encoder Block" (TransformerEncoder.vue,
// same geometry), so the slide change is seamless.
// Steps (slide clicks): 0 the encoder block as on the previous slide ·
// 1 zoom out: the block shrinks into a stack of N blocks ·
// 2 input side: inputs -> input embedding -> + positional encoding ·
// 3 output side: contextualized tokens -> task head.
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import SvgMath from './SvgMath.vue'

const { $clicks } = useSlideContext()
const step = computed(() => $clicks.value)

const T = 6
const range = (n: number) => Array.from({ length: n }, (_, i) => i)

// ---- geometry of the previous slide (TransformerEncoder.vue), unchanged ----
const cx = 330
const boxW = 380
const colX = (i: number) => cx + (i - (T - 1) / 2) * 58
const L = cx - boxW / 2
const R = cx + boxW / 2
const inY = 24
const mhsa = { y: 72, h: 68 }
const an1 = { y: 164, h: 36 }
const ffn = { y: 236, h: 68 }
const an2 = { y: 328, h: 36 }
const outY = 396
const frame = { x: L - 8, y: mhsa.y - 10, w: boxW + 16, h: an2.y + an2.h - mhsa.y + 20 }

// ---- zoom-out: the block shrinks to a card in the full encoder ----
const s = 0.58 // scale of the block in the zoomed-out view
const card = { x: 215, y: 134 } // top-left of the frame after zooming out
const tx = card.x - s * frame.x
const ty = card.y - s * frame.y
const cardW = frame.w * s
const cardH = frame.h * s
const cardCx = card.x + cardW / 2
const zoom = computed(() => (step.value >= 1 ? `translate(${tx}px, ${ty}px) scale(${s})` : 'translate(0px, 0px) scale(1)'))

// zoomed-out composition
const smallX = (i: number) => cardCx + (i - (T - 1) / 2) * 44
const rawY = 20
const embed = { y: 44, h: 30 }
const plusY = 100
const outSmallY = card.y + cardH + 34
const head = { y: outSmallY + 30, h: 32 }
</script>

<template>
  <div class="enc-full">
    <svg viewBox="0 0 850 435" role="img" aria-label="Zooming out from one Transformer encoder block to the full encoder: input embedding, positional encoding, a stack of N blocks, contextualized tokens and a task head">
      <defs>
        <marker id="ef-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#193b5b" /></marker>
        <marker id="ef-res" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#3d7fb8" /></marker>
      </defs>
      <rect x="4" y="4" width="842" height="427" rx="19" class="stage-bg" />

      <!-- ===== zoomed-out view: stacked cards behind the block (step 1+) ===== -->
      <g class="fade" :class="{ 'is-gone': step < 1 }">
        <rect v-for="k in [2, 1]" :key="`back${k}`" :x="card.x + 13 * k" :y="card.y + 10 * k" :width="cardW" :height="cardH" rx="10" class="card back" />
        <rect :x="card.x" :y="card.y" :width="cardW" :height="cardH" rx="10" class="card front" />
        <path :d="`M${card.x + cardW + 62} ${card.y} h10 V${card.y + cardH + 20} h-10`" class="nbracket" />
        <text :x="card.x + cardW + 84" :y="card.y + cardH / 2 + 12" class="n-label">× N</text>
        <text :x="card.x + cardW + 84" :y="card.y + cardH / 2 + 32" class="hint">encoder blocks</text>
      </g>

      <!-- ===== the encoder block itself: full size at step 0, shrinks into the stack ===== -->
      <g class="zoom" :style="{ transform: zoom }">
        <rect :x="frame.x" :y="frame.y" :width="frame.w" :height="frame.h" rx="16" class="block-frame" />
        <!-- multi-head self-attention -->
        <rect :x="L" :y="mhsa.y" :width="boxW" :height="mhsa.h" rx="12" class="box attn" />
        <text :x="cx" :y="mhsa.y + mhsa.h / 2 + 7" text-anchor="middle" class="box-label attn-t halo">Multi-head self-attention</text>
        <!-- add & norm 1 -->
        <path :d="`M${cx} ${mhsa.y + mhsa.h + 2} V${an1.y - 3}`" class="flow" marker-end="url(#ef-arrow)" />
        <rect :x="L" :y="an1.y" :width="boxW" :height="an1.h" rx="10" class="box norm" />
        <text :x="cx" :y="an1.y + an1.h / 2 + 6" text-anchor="middle" class="box-label norm-t">Add &amp; Norm</text>
        <path :d="`M${cx} ${inY + 30} H${R + 30} Q${R + 44} ${inY + 30} ${R + 44} ${inY + 44} V${an1.y + an1.h / 2 - 14} Q${R + 44} ${an1.y + an1.h / 2} ${R + 30} ${an1.y + an1.h / 2} H${R + 3}`" class="residual" marker-end="url(#ef-res)" />
        <!-- feed-forward -->
        <path :d="`M${cx} ${an1.y + an1.h + 2} V${ffn.y - 3}`" class="flow" marker-end="url(#ef-arrow)" />
        <rect :x="L" :y="ffn.y" :width="boxW" :height="ffn.h" rx="12" class="box ffn" />
        <text :x="cx" :y="ffn.y + ffn.h / 2 + 7" text-anchor="middle" class="box-label ffn-t halo">Feed-forward network (MLP)</text>
        <!-- add & norm 2 -->
        <path :d="`M${cx} ${ffn.y + ffn.h + 2} V${an2.y - 3}`" class="flow" marker-end="url(#ef-arrow)" />
        <rect :x="L" :y="an2.y" :width="boxW" :height="an2.h" rx="10" class="box norm" />
        <text :x="cx" :y="an2.y + an2.h / 2 + 6" text-anchor="middle" class="box-label norm-t">Add &amp; Norm</text>
        <path :d="`M${cx} ${an1.y + an1.h + 12} H${R + 30} Q${R + 44} ${an1.y + an1.h + 12} ${R + 44} ${an1.y + an1.h + 26} V${an2.y + an2.h / 2 - 14} Q${R + 44} ${an2.y + an2.h / 2} ${R + 30} ${an2.y + an2.h / 2} H${R + 3}`" class="residual" marker-end="url(#ef-res)" />
      </g>

      <!-- ===== context of the previous slide: fades out when zooming out ===== -->
      <g class="fade" :class="{ 'is-gone': step >= 1 }">
        <g v-for="i in range(T)" :key="`in${i}`">
          <rect v-for="part in 4" :key="part" :x="colX(i) - 24 + (part - 1) * 12" :y="inY" width="12" height="12" class="input-part" />
          <rect v-for="part in 4" :key="`o${part}`" :x="colX(i) - 24 + (part - 1) * 12" :y="outY" width="12" height="12" class="out-part" />
        </g>
        <text :x="L - 12" :y="inY + 11" text-anchor="end" class="tok-label">X + P</text>
        <text :x="colX(T - 1) + 36" :y="outY + 11" class="tok-label out-t">contextualized tokens</text>
        <path :d="`M${cx} ${inY + 14} V${mhsa.y - 3}`" class="flow" marker-end="url(#ef-arrow)" />
        <path :d="`M${cx} ${an2.y + an2.h + 2} V${outY - 3}`" class="flow" marker-end="url(#ef-arrow)" />
        <text :x="L - 14" :y="mhsa.y + 24" text-anchor="end" class="side-lead attn-t">Token mixing</text>
        <text :x="L - 14" :y="mhsa.y + 42" text-anchor="end" class="side-note">across positions</text>
        <text :x="L - 14" :y="ffn.y + 24" text-anchor="end" class="side-lead ffn-t">Feature mixing</text>
        <text :x="L - 14" :y="ffn.y + 42" text-anchor="end" class="side-note">within each token</text>
        <text :x="R + 54" :y="an1.y - 6" class="res-label">residual</text>
        <text :x="R + 54" :y="an2.y - 6" class="res-label">residual</text>
        <path :d="`M${R + 110} ${mhsa.y - 10} h10 V${an2.y + an2.h + 10} h-10`" class="nbracket" />
        <text :x="R + 132" :y="(mhsa.y + an2.y + an2.h) / 2 + 2" class="n-label">× N</text>
        <text :x="R + 132" :y="(mhsa.y + an2.y + an2.h) / 2 + 24" class="hint">stack N blocks</text>
      </g>

      <!-- ===== input side (step 2+) ===== -->
      <g class="fade" :class="{ 'is-gone': step < 2 }">
        <rect v-for="i in range(T)" :key="`raw${i}`" :x="smallX(i) - 13" :y="rawY" width="26" height="12" rx="3" class="raw-part" />
        <text :x="smallX(0) - 26" :y="rawY + 10" text-anchor="end" class="tok-label">inputs</text>
        <text :x="smallX(T - 1) + 26" :y="rawY + 10" class="hint">words · image patches · observations</text>
        <path :d="`M${cardCx} ${rawY + 14} V${embed.y - 3}`" class="flow" marker-end="url(#ef-arrow)" />
        <rect :x="cardCx - 140" :y="embed.y" width="280" :height="embed.h" rx="10" class="box embed" />
        <text :x="cardCx" :y="embed.y + embed.h / 2 + 6" text-anchor="middle" class="small-label embed-t">Input embedding</text>
        <path :d="`M${cardCx} ${embed.y + embed.h + 2} V${plusY - 12}`" class="flow" marker-end="url(#ef-arrow)" />
        <circle :cx="cardCx" :cy="plusY" r="10" class="plus-circle" />
        <text :x="cardCx" :y="plusY + 5" text-anchor="middle" class="plus">+</text>
        <path :d="`M${cardCx - 12} ${plusY} H${cardCx - 60}`" class="flow" />
        <path :d="`M${cardCx - 132} ${plusY} q8 -12 16 0 t16 0 t16 0 t16 0`" class="pe-wave" />
        <text :x="cardCx - 140" :y="plusY + 5" text-anchor="end" class="pe-label">positional encoding</text>
        <path :d="`M${cardCx} ${plusY + 10} V${card.y - 4}`" class="flow" marker-end="url(#ef-arrow)" />
      </g>

      <!-- ===== output side (step 3+) ===== -->
      <g class="fade" :class="{ 'is-gone': step < 3 }">
        <path :d="`M${cardCx} ${card.y + cardH + 22} V${outSmallY - 3}`" class="flow" marker-end="url(#ef-arrow)" />
        <g v-for="i in range(T)" :key="`os${i}`">
          <rect v-for="part in 3" :key="part" :x="smallX(i) - 15 + (part - 1) * 10" :y="outSmallY" width="10" height="10" class="out-part" />
        </g>
        <text :x="smallX(T - 1) + 26" :y="outSmallY + 10" class="tok-label out-t">contextualized tokens</text>
        <path :d="`M${cardCx} ${outSmallY + 13} V${head.y - 3}`" class="flow" marker-end="url(#ef-arrow)" />
        <rect :x="cardCx - 110" :y="head.y" width="220" :height="head.h" rx="10" class="box headbox" />
        <text :x="cardCx" :y="head.y + head.h / 2 + 6" text-anchor="middle" class="small-label head-t">Task head</text>
        <text :x="cardCx + 122" :y="head.y + head.h / 2 + 5" class="hint">e.g. classification, segmentation</text>
      </g>
    </svg>

    <aside class="explain">
      <template v-if="step === 0">
        <!-- identical to the last step of "Transformer Encoder Block" -->
        <h3>Stack N blocks</h3>
        <SvgMath tex="\operatorname{Encoder}(X)=\operatorname{Block}_N\circ\cdots\circ\operatorname{Block}_1(X+P)" :size="9" color="#153b65" />
        <p class="note">Original Transformer: N = 6. The backbone of ViTs and many foundation models.</p>
      </template>
      <template v-else-if="step === 1">
        <h3>Zoom out: N blocks</h3>
        <p class="note">Same structure, separate weights.</p>
        <p class="small">Original Transformer: N = 6 · ViT-Base: N = 12</p>
      </template>
      <template v-else-if="step === 2">
        <h3>Into the first block</h3>
        <SvgMath tex="X_0=\operatorname{Embed}(X)+P" :size="14" color="#153b65" />
        <p class="note">Embed the raw inputs as tokens; <i>P</i> adds their positions.</p>
      </template>
      <template v-else>
        <h3>Transformer encoder</h3>
        <SvgMath tex="\operatorname{Encoder}(X)=\operatorname{Block}_N\circ\cdots\circ\operatorname{Block}_1(X_0)" :size="9.5" color="#153b65" />
        <p class="note">One contextualized token per input: a learned <strong>representation</strong>. A task head turns it into predictions.</p>
      </template>
    </aside>
  </div>
</template>

<style scoped>
.enc-full { width: 100%; display: flex; align-items: flex-start; gap: 11px; }
svg { display: block; width: min(77%, 850px); min-width: 0; height: auto; flex: 1 1 auto; font-family: 'Exo 2', Arial, sans-serif; overflow: visible; }
.stage-bg { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.3; }
/* same styles as TransformerEncoder.vue */
.input-part { fill: #d8e9f7; stroke: #739cbd; stroke-width: .8; }
.out-part { fill: #e3daf7; stroke: #8f79b8; stroke-width: .8; }
.raw-part { fill: #eef1f4; stroke: #8a96a3; stroke-width: 1; }
.tok-label { fill: #1a4f80; font-size: 14px; font-style: italic; font-weight: 600; }
.tok-label.out-t { fill: #4a3a78; }
.flow { fill: none; stroke: #193b5b; stroke-width: 1.8; }
.box { stroke-width: 1.7; }
.box.attn { fill: #ffead8; stroke: #d16b25; }
.box.norm { fill: #eaf3fb; stroke: #3d7fb8; }
.box.ffn { fill: #e0f0e5; stroke: #47845c; }
.box.embed { fill: #d8e9f7; stroke: #3d7fb8; }
.box.headbox { fill: #f1ecfa; stroke: #8f79b8; }
.box-label { font-size: 21px; font-weight: 700; }
.small-label { font-size: 16px; font-weight: 700; }
.halo { paint-order: stroke; stroke-width: 6px; stroke-linejoin: round; }
.attn-t { fill: #9b4200; }
.attn-t.halo { stroke: #ffead8; }
.norm-t { fill: #1f5c8f; font-size: 17px; }
.ffn-t { fill: #2f6b45; }
.ffn-t.halo { stroke: #e0f0e5; }
.embed-t { fill: #1f5c8f; }
.head-t { fill: #4a3a78; }
.side-lead { font-size: 16px; font-weight: 700; }
.side-note { fill: #52697d; font-size: 13px; }
.residual { fill: none; stroke: #3d7fb8; stroke-width: 2.2; stroke-linejoin: round; }
.res-label { fill: #3d7fb8; font-size: 13px; font-style: italic; }
.block-frame { fill: none; stroke: #5d7183; stroke-width: 1.4; stroke-dasharray: 6 4; }
.nbracket { fill: none; stroke: #12324f; stroke-width: 2; }
.n-label { fill: #12324f; font-size: 26px; font-weight: 800; }
.hint { fill: #52697d; font-size: 12px; font-style: italic; }
.card { stroke-width: 1.4; }
.card.front { fill: #fbfdff; stroke: #5d7183; }
.card.back { fill: #eef3f8; stroke: #9aaaba; }
.plus-circle { fill: #fff; stroke: #193b5b; stroke-width: 1.6; }
.plus { fill: #193b5b; font-size: 17px; font-weight: 700; }
.pe-wave { fill: none; stroke: #b0172a; stroke-width: 2; }
.pe-label { fill: #8a4b12; font-size: 13px; font-style: italic; }
.zoom { transform-origin: 0 0; transition: transform 1100ms ease-in-out; }
.fade { transition: opacity 600ms ease; }
.fade.is-gone { opacity: 0; pointer-events: none; }
.explain { flex: 0 0 218px; width: 218px; min-width: 0; box-sizing: border-box; min-height: 249px; padding: 12px 13px; border: 1.4px solid #e6ae8a; border-radius: 14px; background: #fffaf5; color: #263c4f; display: flex; flex-direction: column; gap: 8px; }
.explain h3 { margin: 0; color: #123b65; font-size: 18px; line-height: 1.15; }
.note { margin: 0; font-size: 13px; line-height: 1.38; color: #42596d; }
.note strong { color: #123b65; }
.small { margin: 0; font-size: 12px; line-height: 1.35; color: #52697d; }
</style>

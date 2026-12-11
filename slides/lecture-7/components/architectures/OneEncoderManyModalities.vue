<script setup lang="ts">
// One Transformer encoder, three tasks: next-word prediction, image classification,
// image segmentation. Only the tokenization/embedding and the head change.
// Steps (slide clicks): 0 inputs and tokenization · 1 embeddings + the shared encoder ·
// 2 task heads and outputs (+ message).
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import sentinel from '../../assets/architectures/image16.png'
import SvgMath from './SvgMath.vue'

const { $clicks } = useSlideContext()
const step = computed(() => $clicks.value)

const range = (n: number) => Array.from({ length: n }, (_, i) => i)
const cols = [190, 540, 890] // column centres
const tokX = (c: number, i: number, n: number, gap = 46) => cols[c] + (i - (n - 1) / 2) * gap

// language
const words = ['The', 'farmer', 'harvests', 'the', 'golden']
// image patches: 4 x 4 grid of a 389 px image; token rows show the first patches
const P = 389 / 4
const patches = range(16).map(k => ({ r: Math.floor(k / 4), c: k % 4 }))
const shownPatches = patches.slice(0, 5)
// segmentation classes per patch (from the patch colours of the image)
const classes = [
  ['crop', 'crop', 'crop', 'urban'],
  ['crop', 'urban', 'urban', 'crop'],
  ['crop', 'urban', 'urban', 'crop'],
  ['crop', 'urban', 'water', 'crop'],
]
const classColor: Record<string, string> = { crop: '#9ccc65', urban: '#b0b7bf', water: '#4a90d9' }

// rows (y)
const y = { head: 26, input: 40, tok: 140, emb: 182, vec: 218, enc: 244, out: 312, task: 338, result: 382 }
const encH = 54
</script>

<template>
  <svg class="modalities" viewBox="0 0 1080 450" role="img" aria-label="The same Transformer encoder used for next-word prediction, image classification and image segmentation; only tokenization, embedding and output head differ">
    <defs>
      <marker id="om-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#193b5b" /></marker>
      <clipPath v-for="(p, k) in patches" :id="`om-patch-${k}`" :key="k"><rect :x="p.c * P" :y="p.r * P" :width="P" :height="P" /></clipPath>
    </defs>
    <rect x="4" y="4" width="1072" height="442" rx="19" class="stage-bg" />
    <line v-for="xx in [365, 715]" :key="xx" :x1="xx" :x2="xx" y1="18" :y2="y.enc - 8" class="divider" />
    <line v-for="xx in [365, 715]" :key="`b${xx}`" :x1="xx" :x2="xx" :y1="y.enc + encH + 8" y2="436" class="divider" />

    <!-- ===== column headers ===== -->
    <text :x="cols[0]" :y="y.head" text-anchor="middle" class="col-title">Next-word prediction</text>
    <text :x="cols[1]" :y="y.head" text-anchor="middle" class="col-title">Image classification</text>
    <text :x="cols[2]" :y="y.head" text-anchor="middle" class="col-title">Image segmentation</text>

    <!-- ===== inputs ===== -->
    <rect :x="cols[0] - 140" :y="y.input + 22" width="280" height="40" rx="8" class="sentence-box" />
    <text :x="cols[0]" :y="y.input + 48" text-anchor="middle" class="sentence">“The farmer harvests the golden …”</text>
    <image v-for="c in [1, 2]" :key="`img${c}`" :href="sentinel" :x="cols[c] - 42" :y="y.input" width="84" height="84" />
    <g v-for="c in [1, 2]" :key="`grid${c}`">
      <line v-for="k in [1, 2, 3]" :key="`v${k}`" :x1="cols[c] - 42 + k * 21" :x2="cols[c] - 42 + k * 21" :y1="y.input" :y2="y.input + 84" class="grid" />
      <line v-for="k in [1, 2, 3]" :key="`h${k}`" :x1="cols[c] - 42" :x2="cols[c] + 42" :y1="y.input + k * 21" :y2="y.input + k * 21" class="grid" />
    </g>

    <!-- ===== tokenization ===== -->
    <path v-for="c in [0, 1, 2]" :key="`ta${c}`" :d="`M${cols[c]} ${c === 0 ? y.input + 64 : y.input + 87} V${y.tok - 4}`" class="flow" marker-end="url(#om-arrow)" />
    <!-- word tokens -->
    <g v-for="(w, i) in words" :key="`w${i}`">
      <rect :x="tokX(0, i, 5, 58) - 27" :y="y.tok" width="54" height="22" rx="5" class="word-tok" />
      <text :x="tokX(0, i, 5, 58)" :y="y.tok + 15" text-anchor="middle" class="word">{{ w }}</text>
    </g>
    <!-- patch tokens: [CLS] + patches (classification), patches (segmentation) -->
    <rect :x="tokX(1, 0, 6) - 14" :y="y.tok" width="28" height="22" rx="5" class="cls-tok" />
    <text :x="tokX(1, 0, 6)" :y="y.tok + 15" text-anchor="middle" class="cls">CLS</text>
    <g v-for="(p, i) in shownPatches" :key="`pc${i}`">
      <svg :x="tokX(1, i + 1, 6) - 11" :y="y.tok" width="22" height="22" :viewBox="`${p.c * P} ${p.r * P} ${P} ${P}`"><image :href="sentinel" width="389" height="389" /></svg>
    </g>
    <text :x="tokX(1, 5, 6) + 24" :y="y.tok + 15" class="dots">…</text>
    <g v-for="(p, i) in shownPatches" :key="`ps${i}`">
      <svg :x="tokX(2, i, 5) - 11" :y="y.tok" width="22" height="22" :viewBox="`${p.c * P} ${p.r * P} ${P} ${P}`"><image :href="sentinel" width="389" height="389" /></svg>
    </g>
    <text :x="tokX(2, 4, 5) + 24" :y="y.tok + 15" class="dots">…</text>
    <text :x="cols[0]" :y="y.tok + 36" text-anchor="middle" class="caption">(sub)word tokens</text>
    <text :x="cols[1]" :y="y.tok + 36" text-anchor="middle" class="caption">16 × 16 px patches + class token</text>
    <text :x="cols[2]" :y="y.tok + 36" text-anchor="middle" class="caption">16 × 16 px patches</text>

    <!-- ===== embedding + shared encoder (step 1+) ===== -->
    <g class="fade" :class="{ 'is-gone': step < 1 }">
      <text :x="cols[0]" :y="y.emb + 16" text-anchor="middle" class="emb-label">word embedding (lookup) + position</text>
      <text :x="cols[1]" :y="y.emb + 16" text-anchor="middle" class="emb-label">patch embedding (linear) + position</text>
      <text :x="cols[2]" :y="y.emb + 16" text-anchor="middle" class="emb-label">patch embedding (linear) + position</text>
      <g v-for="c in [0, 1, 2]" :key="`vec${c}`">
        <g v-for="i in range(c === 0 ? 5 : c === 1 ? 6 : 5)" :key="i">
          <rect v-for="part in 3" :key="part" :x="tokX(c, i, c === 0 ? 5 : c === 1 ? 6 : 5, c === 0 ? 58 : 46) - 15 + (part - 1) * 10" :y="y.vec" width="10" height="10"
            class="vec-part" :class="{ 'cls-vec': c === 1 && i === 0 }" />
        </g>
        <path :d="`M${cols[c]} ${y.vec + 13} V${y.enc - 3}`" class="flow" marker-end="url(#om-arrow)" />
      </g>
      <!-- the shared encoder -->
      <rect x="30" :y="y.enc" width="1020" :height="encH" rx="14" class="encoder" />
      <text x="540" :y="y.enc + 21" text-anchor="middle" class="enc-title">Transformer Encoder</text>
      <foreignObject x="290" :y="y.enc + 25" width="500" height="28">
        <div xmlns="http://www.w3.org/1999/xhtml" class="enc-math">
          <SvgMath tex="Z=\operatorname{TransformerEncoder}(X),\quad X\in\mathbb{R}^{T\times D},\; Z\in\mathbb{R}^{T\times D}" :size="14" color="#9b4200" />
        </div>
      </foreignObject>
      <text :x="cols[0] - 128" :y="y.enc + 44" class="mask-tag">causal mask: only earlier words</text>
      <text :x="cols[2] + 128" :y="y.enc + 44" text-anchor="end" class="mask-tag">same weights for any T</text>
    </g>

    <!-- ===== heads and outputs (step 2+) ===== -->
    <g class="fade" :class="{ 'is-gone': step < 2 }">
      <g v-for="c in [0, 1, 2]" :key="`out${c}`">
        <g v-for="i in range(c === 0 ? 5 : c === 1 ? 6 : 5)" :key="i">
          <rect v-for="part in 3" :key="part" :x="tokX(c, i, c === 0 ? 5 : c === 1 ? 6 : 5, c === 0 ? 58 : 46) - 15 + (part - 1) * 10" :y="y.out" width="10" height="10"
            class="out-part" :class="{ used: (c === 0 && i === 4) || (c === 1 && i === 0) || c === 2 }" />
        </g>
      </g>
      <!-- language: last token -> softmax over vocabulary -> next word -->
      <path :d="`M${tokX(0, 4, 5, 58)} ${y.out + 13} V${y.task + 4} H${cols[0] + 46}`" class="flow" marker-end="url(#om-arrow)" />
      <rect :x="cols[0] - 94" :y="y.task - 8" width="138" height="26" rx="7" class="head-box" />
      <text :x="cols[0] - 25" :y="y.task + 9" text-anchor="middle" class="head-label">linear + softmax</text>
      <text :x="cols[0]" :y="y.result + 8" text-anchor="middle" class="result">→ “wheat”</text>
      <text :x="cols[0]" :y="y.result + 28" text-anchor="middle" class="caption">probabilities over the vocabulary</text>
      <!-- classification: CLS token -> MLP -> one class -->
      <path :d="`M${tokX(1, 0, 6)} ${y.out + 13} V${y.task + 4} H${cols[1] - 46}`" class="flow" marker-end="url(#om-arrow)" />
      <rect :x="cols[1] - 44" :y="y.task - 8" width="110" height="26" rx="7" class="head-box" />
      <text :x="cols[1] + 11" :y="y.task + 9" text-anchor="middle" class="head-label">MLP head</text>
      <text :x="cols[1]" :y="y.result + 8" text-anchor="middle" class="result">→ “settlement”</text>
      <text :x="cols[1]" :y="y.result + 28" text-anchor="middle" class="caption">one label for the whole image</text>
      <!-- segmentation: every patch token -> class per patch -> map -->
      <path :d="`M${cols[2]} ${y.out + 13} V${y.task - 10}`" class="flow" marker-end="url(#om-arrow)" />
      <text :x="cols[2] + 10" :y="y.task + 2" class="head-label">linear per token</text>
      <g>
        <rect v-for="(p, k) in patches" :key="`m${k}`" :x="cols[2] - 34 + p.c * 17" :y="y.task + 14 + p.r * 17" width="17" height="17"
          :style="{ fill: classColor[classes[p.r][p.c]] }" class="mask-cell" />
      </g>
      <g class="legend">
        <rect :x="cols[2] + 48" :y="y.task + 18" width="10" height="10" :style="{ fill: classColor.crop }" /><text :x="cols[2] + 62" :y="y.task + 27">cropland</text>
        <rect :x="cols[2] + 48" :y="y.task + 36" width="10" height="10" :style="{ fill: classColor.urban }" /><text :x="cols[2] + 62" :y="y.task + 45">settlement</text>
        <rect :x="cols[2] + 48" :y="y.task + 54" width="10" height="10" :style="{ fill: classColor.water }" /><text :x="cols[2] + 62" :y="y.task + 63">water</text>
      </g>
      <text :x="cols[2] - 110" :y="y.task + 52" text-anchor="middle" class="caption">a class for</text>
      <text :x="cols[2] - 110" :y="y.task + 66" text-anchor="middle" class="caption">every patch</text>
    </g>
  </svg>
</template>

<style scoped>
.modalities { display: block; width: calc(100% + 80px); margin: 0 -40px; height: auto; font-family: 'Exo 2', Arial, sans-serif; }
.stage-bg { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.3; }
.divider { stroke: #c6d8e8; stroke-width: 1.2; stroke-dasharray: 4 4; }
.col-title { fill: #123b65; font-size: 18px; font-weight: 700; }
.row-label { fill: #8a9aaa; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; }
.sentence-box { fill: #fff; stroke: #9aaaba; stroke-width: 1.2; }
.sentence { fill: #263c4f; font-size: 15px; font-style: italic; }
.grid { stroke: #fff; stroke-width: 1.2; opacity: .9; }
.flow { fill: none; stroke: #193b5b; stroke-width: 1.6; }
.word-tok { fill: #fff6e5; stroke: #d9a03b; stroke-width: 1.2; }
.word { fill: #6b4a10; font-size: 12px; font-weight: 600; }
.cls-tok { fill: #f1ecfa; stroke: #8f79b8; stroke-width: 1.2; }
.cls { fill: #4a3a78; font-size: 9px; font-weight: 700; }
.dots { fill: #52697d; font-size: 16px; }
.caption { fill: #52697d; font-size: 11.5px; font-style: italic; }
.emb-label { fill: #1f5c8f; font-size: 12.5px; font-weight: 600; }
.vec-part { fill: #d8e9f7; stroke: #739cbd; stroke-width: .8; }
.vec-part.cls-vec { fill: #e9e1f8; stroke: #8f79b8; }
.encoder { fill: #ffead8; stroke: #d16b25; stroke-width: 2; }
.enc-title { fill: #9b4200; font-size: 19px; font-weight: 800; }
.enc-math { display: flex; justify-content: center; align-items: center; height: 100%; }
.mask-tag { fill: #9b4200; font-size: 10.5px; font-style: italic; }
.out-part { fill: #ede8f7; stroke: #b9aad6; stroke-width: .8; }
.out-part.used { fill: #c9b8ec; stroke: #6a4fa3; stroke-width: 1.2; }
.head-box { fill: #f1ecfa; stroke: #8f79b8; stroke-width: 1.3; }
.head-label { fill: #4a3a78; font-size: 12.5px; font-weight: 700; }
.result { fill: #123b65; font-size: 18px; font-weight: 800; }
.mask-cell { stroke: #fff; stroke-width: 1; }
.legend text { fill: #42596d; font-size: 11px; }
.fade { transition: opacity 600ms ease; }
.fade.is-gone { opacity: 0; pointer-events: none; }
</style>

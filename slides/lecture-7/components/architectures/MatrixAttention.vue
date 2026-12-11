<script setup lang="ts">
// Self-attention in matrix form as a Falk scheme (after Marc's TikZ figure):
// a product's second factor sits above the result, the first factor to its left.
// Cells are squares whose fill strength shows the value.
// Steps (slide clicks), built backwards from the result:
// 0 one query: one row of A times one column of V = one output value ·
// 1 all queries: Z = A V · 2 where A comes from: Q (left) and K^T (above) ·
// 3 scaling by sqrt(d) · 4 the inputs X and the linear layers W_Q, W_K, W_V that produce Q, K, V ·
// 5 everything between X and Z becomes one function: Z = SelfAttention_{W_Q,W_K,W_V}(X).
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import SvgMath from './SvgMath.vue'

const { $clicks } = useSlideContext()
const step = computed(() => $clicks.value)

const T = 6 // tokens
const d = 3 // size of q, k, v
const range = (n: number) => Array.from({ length: n }, (_, i) => i)

// fixed pseudo-random example values (deterministic across reloads)
let seed = 7
const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
const Q = range(T).map(() => range(d).map(() => Math.round(rand() * 20) / 10))
const K = range(T).map(() => range(d).map(() => Math.round(rand() * 20) / 10))
const V = range(T).map(() => range(d).map(() => Math.round(0.1 + rand() * 8) / 10))
// A = softmax(Q K^T / sqrt(d)), rounded to two decimals so that each row sums to 1
const A = Q.map((q) => {
  const s = K.map(k => k.reduce((acc, kj, j) => acc + kj * q[j], 0) / Math.sqrt(d))
  const m = Math.max(...s)
  const e = s.map(v => Math.exp(v - m))
  const sum = e.reduce((a, b) => a + b, 0)
  const r = e.map(v => Math.round((v / sum) * 100) / 100)
  const fix = Math.round((1 - r.reduce((a, b) => a + b, 0)) * 100) / 100
  r[r.indexOf(Math.max(...r))] = Math.round((Math.max(...r) + fix) * 100) / 100
  return r
})
const Z = A.map(a => range(d).map(c => a.reduce((acc, aj, j) => acc + aj * V[j][c], 0)))

// layout (Falk scheme)
const s = 29 // cell spacing
const r = 12.5 // half the side of a square cell
const gap = 18
const ax = 331 // attention matrix A, top-left (scheme centred in the stage)
const ay = 222
const qx = ax - gap - d * s // Q to the left of A
const ky = ay - gap - d * s // K^T above A
const zx = ax + T * s + gap + 14 // Z to the right of A (gap leaves room for labels)
const vy = ay - gap - T * s // V above Z
// step 4: inputs X (T x D) and the linear layers W_Q, W_K, W_V
const D = 4
const X = range(T).map(() => range(D).map(() => Math.round(rand() * 10) / 10))
const xx = qx - 14 - 36 - 14 - D * s // X, left of the W_Q box
const trunkX = xx + (D * s) / 2 // arrow trunk rising from the top of X
const kMid = ky + (d * s) / 2 // height of the K^T rows
const vMid = vy + 40 // height where the W_V arrow enters V
// step 5: outline around everything between X and Z (V sits above Z, so the shape steps up)
const bb = computed(() => {
  const left = qx - 14 - 36 - 8
  const right = zx + d * s + 30
  const top = vy - 14
  const mid = ay - 10
  const vleft = zx - 8
  const bottom = ay + T * s + 36
  return { left, right, top, mid, vleft, bottom, path: `M${left} ${top} H${right} V${mid} H${vleft} V${bottom} H${left} Z` }
})
const boxW = 36
const boxH = 60
const linear = [
  { key: 'Q', x: qx - 14 - boxW, y: ay + (T * s) / 2 - boxH / 2, cls: 'wq' },
  { key: 'K', x: ax - 33 - boxW, y: kMid - boxH / 2, cls: 'wk' },
  { key: 'V', x: zx - 31 - boxW, y: vMid - boxH / 2, cls: 'wv' },
]
const last = T - 1 // the query row used in step 0
const col = 0 // the value column used in step 0
const kHi = 2 // key column highlighted in step 2

// fill strength from the value, per matrix
const strength = (v: number, lo: number, hi: number) => 0.12 + 0.78 * ((v - lo) / (hi - lo || 1))
const flat = (m: number[][]) => m.flat()
const span = (m: number[][]) => [Math.min(...flat(m)), Math.max(...flat(m))] as const
const sX = span(X); const sQ = span(Q); const sK = span(K); const sV = span(V); const sA = span(A); const sZ = span(Z)
const fmt = (v: number, n = 2) => v.toFixed(n).replace(/^0\./, '.')
const z61 = Z[last][col]
</script>

<template>
  <div class="matrix-attn">
    <svg viewBox="0 0 850 435" role="img" aria-label="Self-attention as matrix products: Q times K transposed gives the attention matrix A, A times V gives the outputs Z">
      <defs>
        <marker id="ma-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#193b5b" /></marker>
      </defs>
      <rect x="4" y="4" width="842" height="427" rx="19" class="stage-bg" />

      <!-- ===== V (above Z) ===== -->
      <g v-for="i in range(T)" :key="`v${i}`">
        <g v-for="c in range(d)" :key="c" class="fade" :class="{ 'is-gone': step === 0 && c !== col }">
          <rect :x="zx + c * s + s / 2 - r" :y="vy + i * s + s / 2 - r" :width="2 * r" :height="2 * r" rx="2.5" class="cell value" :style="{ fillOpacity: strength(V[i][c], ...sV) }"
            :class="{ hi: step <= 1 && c === col }" />
          <text v-if="step === 0 && c === col" :x="zx + c * s + s / 2" :y="vy + i * s + s / 2 + 3.5" class="num">{{ fmt(V[i][c], 1) }}</text>
        </g>
      </g>
      <text :x="zx + d * s + 10" :y="vy + T * s / 2 + 6" class="mlabel value-t">V</text>

      <!-- ===== A (centre): one row in step 0, all rows from step 1 ===== -->
      <g v-for="i in range(T)" :key="`a${i}`" class="fade" :class="{ 'is-gone': step === 0 && i !== last }">
        <g v-for="j in range(T)" :key="j">
          <rect :x="ax + j * s + s / 2 - r" :y="ay + i * s + s / 2 - r" :width="2 * r" :height="2 * r" rx="2.5" class="cell attn" :style="{ fillOpacity: strength(A[i][j], ...sA) }"
            :class="{ hi: (step <= 1 && i === last) || (step === 2 && i === last && j === kHi) }" />
          <text v-if="step === 0" :x="ax + j * s + s / 2" :y="ay + i * s + s / 2 + 3.5" class="num">{{ fmt(A[i][j]) }}</text>
        </g>
      </g>
      <text :x="ax + T * s / 2" :y="ay + T * s + 26" text-anchor="middle" class="mlabel attn-t fade" :class="{ 'is-gone': step >= 2 }">A</text>

      <!-- step 0: the row of A and the column of V meet at the output entry -->
      <g class="fade" :class="{ 'is-gone': step !== 0 }">
        <path :d="`M${ax + T * s + 2} ${ay + last * s + s / 2} H${zx + col * s + s / 2 - r - 2}`" class="guide" />
        <path :d="`M${zx + col * s + s / 2} ${vy + T * s + 2} V${ay + last * s + s / 2 - r - 2}`" class="guide" />
      </g>

      <!-- ===== Z (right of A) ===== -->
      <g v-for="i in range(T)" :key="`z${i}`">
        <g v-for="c in range(d)" :key="c" class="fade" :class="{ 'is-gone': step === 0 && !(i === last && c === col) }">
          <rect :x="zx + c * s + s / 2 - r" :y="ay + i * s + s / 2 - r" :width="2 * r" :height="2 * r" rx="2.5" class="cell out" :style="{ fillOpacity: strength(Z[i][c], ...sZ) }"
            :class="{ hi: step <= 1 && i === last }" />
          <text v-if="step === 0" :x="zx + c * s + s / 2" :y="ay + i * s + s / 2 + 3.5" class="num light">{{ fmt(Z[i][c]) }}</text>
        </g>
      </g>
      <text :x="zx + d * s + 10" :y="ay + T * s / 2 + 6" class="mlabel out-t">Z</text>

      <!-- ===== Q (left of A) and K^T (above A), from step 2 ===== -->
      <g class="fade" :class="{ 'is-gone': step < 2 }">
        <g v-for="i in range(T)" :key="`q${i}`">
          <rect v-for="c in range(d)" :key="c" :x="qx + c * s + s / 2 - r" :y="ay + i * s + s / 2 - r" :width="2 * r" :height="2 * r" rx="2.5" class="cell query"
            :style="{ fillOpacity: strength(Q[i][c], ...sQ) }" :class="{ hi: step === 2 && i === last }" />
        </g>
        <text :x="qx - 12" :y="ay + T * s / 2 + 6" text-anchor="end" class="mlabel query-t">Q</text>
        <g v-for="j in range(T)" :key="`k${j}`">
          <rect v-for="c in range(d)" :key="c" :x="ax + j * s + s / 2 - r" :y="ky + c * s + s / 2 - r" :width="2 * r" :height="2 * r" rx="2.5" class="cell key"
            :style="{ fillOpacity: strength(K[j][c], ...sK) }" :class="{ hi: step === 2 && j === kHi }" />
        </g>
        <text :x="ax" :y="ky - 8" class="mlabel key-t">K<tspan class="sup" dy="-8">⊤</tspan></text>
      </g>

      <!-- formula under A -->
      <g class="fade" :class="{ 'is-gone': step < 2 }">
        <foreignObject :x="ax - 60" :y="ay + T * s + 6" :width="T * s + 120" height="38">
          <div xmlns="http://www.w3.org/1999/xhtml" class="formula">
            <SvgMath v-if="step < 3" tex="A=\operatorname{softmax}(QK^\top)" :size="15" color="#b33f32" />
            <SvgMath v-else tex="A=\operatorname{softmax}\!\Big(\frac{QK^\top}{\sqrt{d}}\Big)" :size="15" color="#b33f32" />
          </div>
        </foreignObject>
      </g>

      <!-- step 4: Q, K, V come from the stacked inputs X through three linear layers -->
      <g class="fade" :class="{ 'is-gone': step < 4 }">
        <g v-for="i in range(T)" :key="`x${i}`">
          <rect v-for="c in range(D)" :key="c" :x="xx + c * s + s / 2 - r" :y="ay + i * s + s / 2 - r" :width="2 * r" :height="2 * r" rx="2.5"
            class="cell input" :style="{ fillOpacity: strength(X[i][c], ...sX) }" />
        </g>
        <text :x="xx - 10" :y="ay + T * s / 2 + 6" text-anchor="end" class="mlabel input-t">X</text>
        <text :x="xx + D * s / 2" :y="ay + T * s + 14" text-anchor="middle" class="dim">T × D</text>
        <!-- arrows: X -> W_Q -> Q, and a trunk from the top of X to W_K and W_V -->
        <path :d="`M${xx + D * s + 2} ${ay + T * s / 2} H${linear[0].x - 2}`" class="flow" marker-end="url(#ma-arrow)" />
        <path :d="`M${linear[0].x + boxW} ${ay + T * s / 2} H${qx - 3}`" class="flow" marker-end="url(#ma-arrow)" />
        <path :d="`M${trunkX} ${ay - 4} V${vMid}`" class="flow" />
        <path :d="`M${trunkX} ${kMid} H${linear[1].x - 2}`" class="flow" marker-end="url(#ma-arrow)" />
        <path :d="`M${linear[1].x + boxW} ${kMid} H${ax - 3}`" class="flow" marker-end="url(#ma-arrow)" />
        <path :d="`M${trunkX} ${vMid} H${linear[2].x - 2}`" class="flow" marker-end="url(#ma-arrow)" />
        <path :d="`M${linear[2].x + boxW} ${vMid} H${zx - 3}`" class="flow" marker-end="url(#ma-arrow)" />
        <circle :cx="trunkX" :cy="kMid" r="3" class="junction" />
        <!-- the linear layers -->
        <g v-for="l in linear" :key="l.key">
          <rect :x="l.x" :y="l.y" :width="boxW" :height="boxH" rx="6" class="linear-box" :class="l.cls" />
          <text :x="l.x + boxW / 2" :y="l.y + boxH / 2 + 2" text-anchor="middle" class="linear-label">W<tspan class="linear-sub" dy="5">{{ l.key }}</tspan></text>
        </g>
      </g>

      <!-- step 5: one function from X to Z -->
      <g class="fade" :class="{ 'is-gone': step < 5 }">
        <path :d="bb.path" class="blackbox" />
        <foreignObject :x="bb.left" :y="ay + T * s / 2 - 36" :width="bb.vleft - bb.left" height="72">
          <div xmlns="http://www.w3.org/1999/xhtml" class="bb-label">
            <SvgMath tex="\operatorname{SelfAttention}_{W_Q,W_K,W_V}" :size="24" color="#9b4200" />
          </div>
        </foreignObject>
      </g>

      <!-- dimension hints -->
      <text :x="qx + d * s / 2" :y="ay - 8" text-anchor="middle" class="dim fade" :class="{ 'is-gone': step < 2 || step >= 5 }">T × d</text>
      <text :x="ax + T * s + 6" :y="ky + d * s / 2 + 4" class="dim fade" :class="{ 'is-gone': step < 2 || step >= 5 }">d × T</text>
      <text :x="ax + T * s / 2" :y="ay - 8" text-anchor="middle" class="dim fade" :class="{ 'is-gone': step < 1 || step >= 2 }">T × T</text>
      <text :x="zx + d * s / 2" :y="vy - 8" text-anchor="middle" class="dim fade" :class="{ 'is-gone': step < 1 || step >= 5 }">T × d</text>
    </svg>

    <aside class="explain">
      <template v-if="step === 0">
        <h3>One query, one value</h3>
        <SvgMath :tex="`z_{6,1}=\\sum_j \\alpha_{6j}\\,v_{j1}=${fmt(z61)}`" :size="13" color="#153b65" />
        <p class="note">Attention row of token 6 × one column of <i>V</i> = one output entry.</p>
      </template>
      <template v-else-if="step === 1">
        <h3>All queries at once</h3>
        <SvgMath tex="Z=A\,V" :size="16" color="#153b65" />
        <p class="note">Row <i>t</i> of <i>A</i>: attention of token <i>t</i>. Row <i>t</i> of <i>Z</i>: its output.</p>
      </template>
      <template v-else-if="step === 2">
        <h3>Where A comes from</h3>
        <SvgMath tex="A=\operatorname{softmax}(QK^\top)" :size="14" color="#b33f32" />
        <p class="note"><i>a<sub>tj</sub></i> compares query <i>q<sub>t</sub></i> with key <i>k<sub>j</sub></i>; softmax per row.</p>
      </template>
      <template v-else-if="step === 3">
        <h3>Scaled dot-product attention</h3>
        <SvgMath tex="Z=\operatorname{softmax}\!\Big(\frac{QK^\top}{\sqrt{d}}\Big)V" :size="14" color="#153b65" />
        <p class="note">Large dot products saturate the softmax; dividing by √<i>d</i> keeps the scores at unit scale.</p>
      </template>
      <template v-else-if="step === 4">
        <h3>From the inputs</h3>
        <SvgMath tex="Q=XW_Q" :size="13" color="#1f7a1f" />
        <SvgMath tex="K=XW_K" :size="13" color="#1b6f99" />
        <SvgMath tex="V=XW_V" :size="13" color="#a35a14" />
        <p class="note">A few matrix products: all tokens in parallel.</p>
      </template>
      <template v-else>
        <h3>One function</h3>
        <SvgMath tex="Z=\operatorname{SelfAttention}_{W_Q,W_K,W_V}(X)" :size="11" color="#153b65" />
        <p class="note"><i>T</i> tokens in, <i>T</i> tokens out. Learned: <i>W<sub>Q</sub></i>, <i>W<sub>K</sub></i>, <i>W<sub>V</sub></i>.</p>
      </template>
    </aside>
  </div>
</template>

<style scoped>
.matrix-attn { width: 100%; display: flex; align-items: flex-start; gap: 11px; }
svg { display: block; width: min(77%, 850px); min-width: 0; height: auto; flex: 1 1 auto; font-family: 'Exo 2', Arial, sans-serif; overflow: visible; }
.stage-bg { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.3; }
.cell { stroke-width: 1.4; transition: stroke-width 400ms ease; }
.cell.hi { stroke-width: 3; }
.query { fill: #34b233; stroke: #34b233; }
.key { fill: #1b8fbf; stroke: #1b8fbf; }
.value { fill: #d9822b; stroke: #d9822b; }
.attn { fill: #c93635; stroke: #c93635; }
.out { fill: #6a4fa3; stroke: #6a4fa3; }
.num { fill: #1d2a36; font-size: 10px; font-weight: 600; text-anchor: middle; }
.num.light { fill: #1d2a36; }
.mlabel { font: italic 700 22px Georgia, serif; }
.mlabel .sup { font-size: 13px; }
.query-t { fill: #1f7a1f; }
.key-t { fill: #1b6f99; }
.value-t { fill: #a35a14; }
.attn-t { fill: #b33f32; }
.out-t { fill: #4a3a78; }
.dim { fill: #6b7c8c; font-size: 11px; font-style: italic; }
.guide { fill: none; stroke: #6b7c8c; stroke-width: 1.4; stroke-dasharray: 3 3; }
.formula { display: flex; justify-content: center; }
.input { fill: #3d7fb8; stroke: #3d7fb8; }
.input-t { fill: #1a4f80; }
.flow { fill: none; stroke: #193b5b; stroke-width: 1.8; }
.junction { fill: #193b5b; }
.blackbox { fill: #f8fbfe; fill-opacity: .86; stroke: #d16b25; stroke-width: 2; stroke-dasharray: 7 5; stroke-linejoin: round; }
.bb-label { display: flex; align-items: center; justify-content: center; height: 100%; }
.linear-box { stroke-width: 1.5; }
.linear-box.wq { fill: #a8e6a8; stroke: #34b233; }
.linear-box.wk { fill: #61d1ff; stroke: #1b8fbf; }
.linear-box.wv { fill: #ffc999; stroke: #d9822b; }
.linear-label { fill: #12324f; font: italic 700 17px Georgia, serif; }
.linear-sub { font: 700 11px 'Exo 2', Arial, sans-serif; font-style: normal; }
.fade { transition: opacity 600ms ease; }
.fade.is-gone { opacity: 0; pointer-events: none; }
.explain { flex: 0 0 218px; width: 218px; min-width: 0; box-sizing: border-box; min-height: 249px; padding: 12px 13px; border: 1.4px solid #e6ae8a; border-radius: 14px; background: #fffaf5; color: #263c4f; display: flex; flex-direction: column; gap: 8px; }
.explain h3 { margin: 0; color: #123b65; font-size: 18px; line-height: 1.15; }
.note { margin: 0; font-size: 13px; line-height: 1.38; color: #42596d; }
</style>

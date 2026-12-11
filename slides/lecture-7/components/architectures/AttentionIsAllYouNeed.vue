<script setup lang="ts">
// "Attention Is All You Need?" — continues the LstmAttentionBridge diagram.
// Steps (slide clicks): 0 RNN + attention (as before) · 1 RNN crossed out ·
// 2 RNN replaced by per-step linear layers W_Q, W_K, W_V · 3 one query (q6)
// attends to all values · 4 every token queries -> self-attention ·
// 5 hint: order is lost (positional encoding later).
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import SvgMath from './SvgMath.vue'

const { $clicks } = useSlideContext()
const step = computed(() => $clicks.value)

const times = [1, 2, 3, 4, 5, 6]
const centers = [85, 215, 345, 475, 605, 735]
const attentionWidths = [1.8, 3.1, 2.2, 3.8, 1.8, 2.7]
const sub = (n: number) => '₀₁₂₃₄₅₆'[n]

// linear layers per column: offsets of the three boxes from the column centre
const layers = [
  { key: 'q', label: 'Q', dx: -26, box: '#a8e6a8', stroke: '#34b233', cell: '#a8e6a8' },
  { key: 'k', label: 'K', dx: 0, box: '#61d1ff', stroke: '#1b8fbf', cell: '#b9d9ef' },
  { key: 'v', label: 'V', dx: 26, box: '#ffc999', stroke: '#d9822b', cell: '#ffc999' },
]
// output vectors q_t, k_t, v_t: three 3-cell vectors per column
const vecX = (center: number, j: number) => center - 56 + j * 38
const vCenter = (center: number) => vecX(center, 2) + 16.5
const zY = 386
</script>

<template>
  <div class="aiayn">
    <svg viewBox="0 0 850 435" role="img" aria-label="An LSTM with attention; the LSTM is crossed out and replaced by per-step linear layers for queries, keys and values, giving self-attention">
      <defs>
        <marker id="aiayn-arrow" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0 L9 4.5 L0 9 Z" fill="#193b5b" /></marker>
        <marker id="aiayn-state-arrow" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0 L9 4.5 L0 9 Z" fill="#d65f00" /></marker>
        <marker id="aiayn-attn-arrow" markerUnits="userSpaceOnUse" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="#c93635" /></marker>
      </defs>
      <rect x="4" y="4" width="842" height="427" rx="19" class="stage-bg" />

      <!-- inputs (unchanged throughout) -->
      <g v-for="(time, i) in times" :key="`in${time}`">
        <text :x="centers[i]" y="28" text-anchor="middle" class="time">t = {{ time }}</text>
        <rect v-for="part in 6" :key="part" :x="centers[i] - 33 + (part - 1) * 11" y="55" width="11" height="11" class="input-part" />
        <text :x="centers[i] + 38" y="66" class="vector-name">x{{ sub(time) }}</text>
      </g>

      <!-- ============ the RNN: visible at 0, greyed + crossed at 1, gone from 2 ============ -->
      <g class="fade rnn" :class="{ 'is-crossed': step === 1, 'is-gone': step >= 2 }">
        <g v-for="(time, i) in times" :key="`rnn${time}`">
          <path :d="`M${centers[i]} 68 V114`" class="input-arrow" marker-end="url(#aiayn-arrow)" />
          <rect :x="centers[i] - 37" y="122" width="74" height="60" rx="12" class="lstm-cell" />
          <text :x="centers[i]" y="159" text-anchor="middle" class="cell-label">LSTM</text>
          <path :d="`M${centers[i]} 184 V226`" class="hidden-arrow" marker-end="url(#aiayn-arrow)" />
          <rect v-for="part in 3" :key="part" :x="centers[i] - 27 + (part - 1) * 18" y="240" width="18" height="18" class="hidden-part" />
          <text :x="centers[i] - 32" y="255" text-anchor="end" class="state-name">h{{ sub(time) }}</text>
        </g>
        <g v-for="i in 5" :key="`chain${i}`">
          <path :d="`M${centers[i - 1] + 38} 143 H${centers[i - 1] + 48}`" class="state-arrow" />
          <rect v-for="part in 3" :key="part" :x="centers[i - 1] + 49 + (part - 1) * 11" y="137.5" width="11" height="11" class="cell-state-part" />
          <path :d="`M${centers[i - 1] + 82} 143 H${centers[i] - 39}`" class="state-arrow" marker-end="url(#aiayn-state-arrow)" />
          <text :x="centers[i - 1] + 65.5" y="130" text-anchor="middle" class="carry-label">c{{ sub(i) }}</text>
          <path :d="`M${centers[i - 1] + 28} 249 H${centers[i - 1] + 51} Q${centers[i - 1] + 62} 249 ${centers[i - 1] + 62} 238 V180 Q${centers[i - 1] + 62} 168 ${centers[i - 1] + 74} 168 H${centers[i] - 39}`" class="feedback-arrow" marker-end="url(#aiayn-state-arrow)" />
        </g>
        <path d="M773 143 H793" class="state-arrow" marker-end="url(#aiayn-state-arrow)" />
        <rect v-for="part in 3" :key="`c6${part}`" :x="795 + (part - 1) * 11" y="137.5" width="11" height="11" class="cell-state-part" />
        <text x="811.5" y="130" text-anchor="middle" class="carry-label">c₆</text>
      </g>

      <!-- the cross and the question mark (step 1 only) -->
      <g class="fade" :class="{ 'is-gone': step !== 1 }">
        <path d="M40 112 L815 270 M40 270 L815 112" class="cross" />
        <text x="425" y="214" text-anchor="middle" class="question">?</text>
      </g>

      <!-- original attention read-out from h_1..h_6 into one z (steps 0-1) -->
      <g class="fade" :class="{ 'is-gone': step >= 2 }">
        <g v-for="(time, i) in times" :key="`att${time}`">
          <path :d="`M${centers[i]} 266 V310 C${centers[i]} 345 ${360 + i * 20} 349 ${385 + i * 10} 378`" class="attention-curve" :stroke-width="attentionWidths[i]" marker-end="url(#aiayn-attn-arrow)" />
          <text :x="centers[i] + 9" y="302" class="weight-label">α{{ sub(time) }}</text>
        </g>
        <rect v-for="part in 3" :key="`z${part}`" :x="380 + (part - 1) * 20" y="392" width="20" height="20" class="context-part" />
        <text x="448" y="408" class="context-label">z</text>
      </g>

      <!-- ============ linear layers W_Q, W_K, W_V per step (from step 2) ============ -->
      <g class="fade" :class="{ 'is-gone': step < 2 }">
        <g v-for="(time, i) in times" :key="`lin${time}`">
          <path :d="`M${centers[i]} 68 V96`" class="input-arrow" />
          <path :d="`M${centers[i] - 26} 96 H${centers[i] + 26}`" class="input-arrow" />
          <path v-for="l in layers" :key="`a${l.key}`" :d="`M${centers[i] + l.dx} 96 V114`" class="input-arrow" marker-end="url(#aiayn-arrow)" />
          <g v-for="l in layers" :key="l.key">
            <rect :x="centers[i] + l.dx - 11" y="122" width="22" height="60" rx="5" :style="{ fill: l.box, stroke: l.stroke }" class="linear-box" />
            <text :x="centers[i] + l.dx" y="152" text-anchor="middle" class="linear-label">W</text>
            <text :x="centers[i] + l.dx" y="166" text-anchor="middle" class="linear-sub">{{ l.label }}</text>
          </g>
          <!-- outputs q_t, k_t, v_t -->
          <g v-for="(l, j) in layers" :key="`o${l.key}`">
            <path :d="`M${centers[i] + l.dx} 184 C${centers[i] + l.dx} 205 ${vecX(centers[i], j) + 16.5} 210 ${vecX(centers[i], j) + 16.5} 230`" class="hidden-arrow thin" marker-end="url(#aiayn-arrow)" />
            <rect v-for="part in 3" :key="part" :x="vecX(centers[i], j) + (part - 1) * 11" y="238" width="11" height="11" :style="{ fill: l.cell }"
              class="qkv-part" :class="{ 'is-query': l.key === 'q' && (step === 3 ? time === 6 : step >= 4), 'is-key': l.key === 'k' && step >= 3 }" />
            <text :x="vecX(centers[i], j) + 16.5" y="266" text-anchor="middle" class="qkv-name">{{ l.key }}{{ sub(time) }}</text>
          </g>
        </g>
      </g>
      <g class="fade" :class="{ 'is-gone': step !== 2 }">
        <rect x="205" y="318" width="440" height="50" rx="12" class="shared-box" />
        <text x="425" y="339" text-anchor="middle" class="shared-lead">Same weights at every step</text>
        <text x="425" y="358" text-anchor="middle" class="shared-note">no recurrence · all steps in parallel</text>
      </g>

      <!-- ============ step 3: one query (q6) reads all values into z6 ============ -->
      <g class="fade" :class="{ 'is-gone': step !== 3 }">
        <path v-for="(time, i) in times" :key="`q6${time}`"
          :d="`M${vCenter(centers[i])} 272 C${vCenter(centers[i])} 330 ${centers[5] - 20 + i * 8} 330 ${centers[5] - 20 + i * 8} ${zY - 6}`"
          class="attention-curve" :stroke-width="attentionWidths[i]" marker-end="url(#aiayn-attn-arrow)" />
      </g>

      <!-- ============ step 4+: every token queries -> z1..z6 ============ -->
      <g class="fade" :class="{ 'is-gone': step < 4 }">
        <g v-for="(src, i) in centers" :key="`all${i}`">
          <path v-for="(dst, j) in centers" :key="j"
            :d="`M${vCenter(src)} 272 C${vCenter(src)} 330 ${dst} 330 ${dst} ${zY - 6}`"
            class="all-curve" :class="{ 'is-self': i === j }" />
        </g>
      </g>

      <!-- outputs z: z6 from step 3, all z_t from step 4 -->
      <g v-for="(time, i) in times" :key="`zt${time}`" class="fade" :class="{ 'is-gone': step < 3 || (step === 3 && time !== 6) }">
        <rect v-for="part in 3" :key="part" :x="centers[i] - 30 + (part - 1) * 20" :y="zY" width="20" height="20" class="context-part" />
        <text :x="centers[i] + 36" :y="zY + 16" class="context-label small">z{{ sub(time) }}</text>
      </g>
    </svg>

    <aside class="explain">
      <h3>{{ step >= 4 ? 'Self-attention' : step === 3 ? 'One query looks back' : step === 2 ? 'Linear layers instead of an RNN' : 'RNN + attention' }}</h3>

      <!-- steps 0-1: the attention read-out of slide 24 -->
      <div v-if="step < 2" class="eqs">
        <div :class="{ struck: step === 1 }"><SvgMath tex="q=c_6^\top" :size="13" color="#9b4200" /></div>
        <div :class="{ struck: step === 1 }"><SvgMath tex="K=[h_1,\ldots,h_6],\; V=K^\top" :size="12" color="#4a3a78" /></div>
        <SvgMath tex="z=\operatorname{softmax}(qK)\,V" :size="14" color="#153b65" />
        <p v-if="step === 1" class="note">If attention does the work, do we still need the recurrence?</p>
      </div>

      <!-- step 2: projections -->
      <div v-else-if="step === 2" class="eqs">
        <SvgMath tex="q_t=W_Q\,x_t" :size="14" color="#1f7a1f" />
        <SvgMath tex="k_t=W_K\,x_t" :size="14" color="#1b6f99" />
        <SvgMath tex="v_t=W_V\,x_t" :size="14" color="#a35a14" />
        <p class="note">Applied to every input independently.</p>
      </div>

      <!-- step 3: one query -->
      <div v-else-if="step === 3" class="eqs">
        <SvgMath tex="\alpha=\operatorname{softmax}(q_6\,K^\top)" :size="13" color="#b33f32" />
        <SvgMath tex="z_6=\alpha\,V=\sum_{i}\alpha_i\,v_i" :size="14" color="#153b65" />
        <SvgMath tex="K=[k_1,\ldots,k_6],\; V=[v_1,\ldots,v_6]" :size="11" color="#516575" />
        <p class="note">The same look-back, without an RNN.</p>
      </div>

      <!-- step 4+: all queries -->
      <div v-else class="eqs">
        <SvgMath tex="Z=\operatorname{softmax}(Q\,K^\top)\,V" :size="15" color="#153b65" />
        <SvgMath tex="Q=XW_Q,\; K=XW_K,\; V=XW_V" :size="11" color="#516575" />
        <p class="note">Every token sends a query: one output per token.</p>
        <div v-if="step >= 5" class="hint">…but without recurrence, which token came first? <strong>→ positional encoding</strong></div>
      </div>
    </aside>
  </div>
</template>

<style scoped>
.aiayn { width: 100%; display: flex; align-items: flex-start; gap: 11px; }
svg { display: block; width: min(77%, 850px); min-width: 0; height: auto; flex: 1 1 auto; font-family: 'Exo 2', Arial, sans-serif; }
.stage-bg { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.3; }
.time { fill: #1a3654; font-size: 17px; font-weight: 650; }
.input-part { fill: #d8e9f7; stroke: #739cbd; stroke-width: .8; }
.hidden-part { fill: #e3daf7; stroke: #8f79b8; stroke-width: .8; }
.cell-state-part { fill: #ffdbba; stroke: #c65e19; stroke-width: .8; }
.vector-name, .state-name { fill: #283a4b; font-size: 16px; font-style: italic; }
.input-arrow, .hidden-arrow { fill: none; stroke: #193b5b; stroke-width: 2.1; }
.hidden-arrow.thin { stroke-width: 1.5; }
.lstm-cell { fill: #ffead8; stroke: #d16b25; stroke-width: 1.7; }
.cell-label { fill: #9b4200; font-size: 20px; font-weight: 700; }
.state-arrow { fill: none; stroke: #d65f00; stroke-width: 2.8; stroke-linecap: round; }
.feedback-arrow { fill: none; stroke: #d65f00; stroke-width: 2.3; stroke-linecap: round; stroke-linejoin: round; }
.carry-label { fill: #ac5014; font: italic 14px Georgia, serif; }
.weight-label { fill: #a93b31; font: italic 15px Georgia, serif; }
.attention-curve { fill: none; stroke: #c93635; stroke-linecap: round; }
.context-part { fill: #e3daf7; stroke: #8f79b8; stroke-width: 1; }
.context-label { fill: #17466f; font: italic 19px Georgia, serif; }
.context-label.small { font-size: 15px; }

/* RNN crossed out */
.rnn { transition: opacity 600ms ease, filter 600ms ease; }
.rnn.is-crossed { opacity: .35; filter: grayscale(1); }
.cross { stroke: #c93635; stroke-width: 7; stroke-linecap: round; opacity: .85; }
.question { fill: #c93635; font-size: 120px; font-weight: 800; paint-order: stroke; stroke: #f8fbfe; stroke-width: 10px; }

/* linear layers and q/k/v outputs */
.linear-box { stroke-width: 1.4; }
.linear-label { fill: #12324f; font: italic 700 14px Georgia, serif; }
.linear-sub { fill: #12324f; font: 700 11px 'Exo 2', Arial, sans-serif; }
.qkv-part { stroke: #5d7183; stroke-width: .7; transition: stroke 400ms ease, stroke-width 400ms ease; }
.qkv-part.is-query { stroke: #1f7a1f; stroke-width: 2; }
.qkv-part.is-key { stroke: #1b6f99; stroke-width: 1.3; }
.qkv-name { fill: #3e5266; font: italic 13px Georgia, serif; }
.shared-box { fill: #eaf3fb; stroke: #a9c6dd; stroke-width: 1; }
.shared-lead { fill: #153b65; font-size: 16px; font-weight: 700; }
.shared-note { fill: #42596d; font-size: 14px; }
.all-curve { fill: none; stroke: #c93635; stroke-width: 1; opacity: .28; }
.all-curve.is-self { opacity: .55; stroke-width: 1.6; }

/* cross-fades between steps */
.fade { transition: opacity 600ms ease; }
.fade.is-gone { opacity: 0; pointer-events: none; }

/* right panel */
.explain { flex: 0 0 218px; box-sizing: border-box; min-height: 249px; padding: 12px 13px; border: 1.4px solid #e6ae8a; border-radius: 14px; background: #fffaf5; color: #263c4f; display: flex; flex-direction: column; }
.explain h3 { margin: 0 0 10px; color: #123b65; font-size: 18px; line-height: 1.15; }
.eqs { display: flex; flex-direction: column; align-items: flex-start; gap: 7px; }
.note { margin: 6px 0 0; font-size: 13px; line-height: 1.35; color: #42596d; }
.struck { position: relative; opacity: .6; }
.struck::after { content: ''; position: absolute; left: -2px; right: -2px; top: 52%; border-top: 2px solid #c93635; }
.hint { margin-top: 10px; padding: 8px 9px; border-radius: 9px; background: #eaf3fb; border: 1px solid #a9c6dd; font-size: 13px; line-height: 1.35; color: #153b65; }
.hint strong { color: #123b65; }
</style>

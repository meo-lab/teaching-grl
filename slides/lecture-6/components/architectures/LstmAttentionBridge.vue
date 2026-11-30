<script setup lang="ts">
import SvgMath from './SvgMath.vue'

defineProps<{ mode: 'memory' | 'attention' }>()

const times = [1, 2, 3, 4, 5, 6]
const centers = [85, 215, 345, 475, 605, 735]
const attentionWidths = [1.8, 3.1, 2.2, 3.8, 1.8, 2.7]
const sub = (n: number) => '₀₁₂₃₄₅₆'[n]
</script>

<template>
  <div class="bridge">
    <svg viewBox="0 0 850 435" role="img" :aria-label="mode === 'memory' ? 'Six LSTM steps carry hidden and cell states to a final memory' : 'The final cell state queries six earlier hidden states; attention weights combine them into a context vector'">
      <defs>
        <marker :id="`bridge-arrow-${mode}`" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0 L9 4.5 L0 9 Z" fill="#193b5b" /></marker>
        <marker :id="`bridge-query-arrow-${mode}`" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0 L9 4.5 L0 9 Z" fill="#d65f00" /></marker>
        <marker :id="`bridge-attn-arrow-${mode}`" markerUnits="userSpaceOnUse" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="#c93635" /></marker>
      </defs>
      <rect x="4" y="4" width="842" height="427" rx="19" class="stage-bg" />

      <g v-for="(time, i) in times" :key="time">
        <text :x="centers[i]" y="28" text-anchor="middle" class="time">t = {{ time }}</text>
        <g v-for="part in 6" :key="`input-${time}-${part}`">
          <rect :x="centers[i] - 33 + (part - 1) * 11" y="55" width="11" height="11" class="input-part" />
        </g>
        <text :x="centers[i] + 38" y="66" class="vector-name">x{{ sub(time) }}</text>
        <path :d="`M${centers[i]} 68 V114`" class="input-arrow" :marker-end="`url(#bridge-arrow-${mode})`" />

        <rect :x="centers[i] - 37" y="122" width="74" height="60" rx="12" class="lstm-cell" />
        <text :x="centers[i]" y="159" text-anchor="middle" class="cell-label">LSTM</text>
        <path :d="`M${centers[i]} 184 V226`" class="hidden-arrow" :marker-end="`url(#bridge-arrow-${mode})`" />
        <g v-for="part in 3" :key="`hidden-${time}-${part}`">
          <rect :x="centers[i] - 27 + (part - 1) * 18" y="240" width="18" height="18" class="hidden-part" />
        </g>
        <text :x="centers[i] - 32" y="255" text-anchor="end" class="state-name">h{{ sub(time) }}</text>
      </g>

      <g v-for="i in 5" :key="`state-${i}`">
        <path :d="`M${centers[i - 1] + 38} 143 H${centers[i - 1] + 48}`" class="state-arrow" />
        <g v-for="part in 3" :key="`cell-state-${i}-${part}`">
          <rect :x="centers[i - 1] + 49 + (part - 1) * 11" y="137.5" width="11" height="11" class="cell-state-part" />
        </g>
        <path :d="`M${centers[i - 1] + 82} 143 H${centers[i] - 39}`" class="state-arrow" :marker-end="`url(#bridge-query-arrow-${mode})`" />
        <text :x="centers[i - 1] + 65.5" y="130" text-anchor="middle" class="carry-label">c{{ sub(i) }}</text>
        <path :d="`M${centers[i - 1] + 28} 249 H${centers[i - 1] + 51} Q${centers[i - 1] + 62} 249 ${centers[i - 1] + 62} 238 V180 Q${centers[i - 1] + 62} 168 ${centers[i - 1] + 74} 168 H${centers[i] - 39}`" class="feedback-arrow" :marker-end="`url(#bridge-query-arrow-${mode})`" />
      </g>
      <path d="M773 143 H793" class="state-arrow" :marker-end="`url(#bridge-query-arrow-${mode})`" />
      <g v-for="part in 3" :key="`final-cell-state-${part}`">
        <rect :x="795 + (part - 1) * 11" y="137.5" width="11" height="11" :class="mode === 'attention' ? 'cell-state-part query-state-part' : 'cell-state-part'" />
      </g>
      <text x="811.5" y="130" text-anchor="middle" class="carry-label">c₆</text>

      <template v-if="mode === 'memory'">
        <rect x="34" y="326" width="772" height="72" rx="12" class="memory-note" />
        <text x="57" y="356" class="note-lead">A compact final memory</text>
        <text x="57" y="382" class="note-text">Earlier information reaches the last step through repeated state updates.</text>
      </template>

      <g v-if="mode === 'attention'" v-click="1" class="attention-layer">
        <g v-for="(time, i) in times" :key="`attention-${time}`">
          <path :d="`M${centers[i]} 266 V310 C${centers[i]} 345 ${360 + i * 20} 349 ${385 + i * 10} 378`" class="attention-curve" :stroke-width="attentionWidths[i]" :marker-end="`url(#bridge-attn-arrow-${mode})`" />
          <text :x="centers[i] + 9" y="302" class="weight-label">α{{ sub(time) }}</text>
        </g>
        <g v-for="part in 3" :key="`context-${part}`">
          <rect :x="380 + (part - 1) * 20" y="392" width="20" height="20" class="context-part" />
        </g>
        <text x="448" y="408" class="context-label">z</text>
      </g>
    </svg>

    <aside v-if="mode === 'memory'" class="explain memory-explain">
      <h3>Final memory</h3>
      <div class="memory-state"><p><strong>c₆</strong> cell state</p><div class="cell-vector"><i v-for="part in 3" :key="`cell-memory-${part}`" /></div></div>
      <div class="memory-state"><p><strong>h₆</strong> hidden state</p><div class="hidden-vector"><i v-for="part in 3" :key="`hidden-memory-${part}`" /></div></div>
      <div class="question">Could we look back directly?</div>
    </aside>

    <aside v-else class="explain attention-explain">
      <h3>Attention weights</h3>
      <div v-click="1" class="attention-details">
        <div class="matmul-grid">
          <span class="matrix-caption keys-caption">K = [h₁ … h₆]</span>
          <div class="key-matrix"><i v-for="part in 18" :key="`key-cell-${part}`" /></div>
          <span class="matrix-caption query-caption"><SvgMath tex="q=c_6^\top" :size="10" color="#9b4200" /></span>
          <span class="matrix-caption weights-caption">α = softmax(qK)</span>
          <div class="query-vector" aria-label="Query vector from the final cell state"><i v-for="part in 3" :key="`query-cell-${part}`" /></div>
          <span class="multiply">×</span>
          <div class="attention-vector"><i v-for="time in times" :key="`weight-${time}`">α{{ sub(time) }}</i></div>
        </div>
        <SvgMath tex="z=\alpha V=\sum_{i=1}^{6}\alpha_i h_i" :size="13" color="#153b65" />
        <div class="mechanism-summary">
          <SvgMath tex="z=\operatorname{softmax}(qK)V" :size="13" color="#153b65" />
          <SvgMath tex="K=[h_1,\ldots,h_6],\quad V=K^\top" :size="10" color="#516575" />
          <SvgMath tex="q=c_6^\top" :size="10" color="#516575" />
        </div>
      </div>
    </aside>
  </div>
</template>

<style scoped>
.bridge { width: 100%; display: flex; align-items: flex-start; gap: 11px; }
svg { display: block; width: min(77%, 850px); min-width: 0; height: auto; flex: 1 1 auto; align-self: flex-start; font-family: 'Exo 2', Arial, sans-serif; }
.stage-bg { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.3; }
.time { fill: #1a3654; font-size: 17px; font-weight: 650; }
.input-part { fill: #d8e9f7; stroke: #739cbd; stroke-width: .8; }
.hidden-part { fill: #e3daf7; stroke: #8f79b8; stroke-width: .8; }
.cell-state-part { fill: #ffdbba; stroke: #c65e19; stroke-width: .8; }
.query-state-part { stroke-width: 1.5; }
.vector-name, .state-name { fill: #283a4b; font-size: 16px; font-style: italic; }
.input-arrow, .hidden-arrow { fill: none; stroke: #193b5b; stroke-width: 2.1; }
.lstm-cell { fill: #ffead8; stroke: #d16b25; stroke-width: 1.7; }
.cell-label { fill: #9b4200; font-size: 20px; font-weight: 700; }
.state-arrow { fill: none; stroke: #d65f00; stroke-width: 2.8; stroke-linecap: round; }
.feedback-arrow { fill: none; stroke: #d65f00; stroke-width: 2.3; stroke-linecap: round; stroke-linejoin: round; }
.carry-label { fill: #ac5014; font: italic 14px Georgia, serif; }
.memory-note { fill: #eaf3fb; stroke: #a9c6dd; stroke-width: 1; }
.note-lead { fill: #153b65; font-size: 20px; font-weight: 700; }
.note-text { fill: #42596d; font-size: 17px; }
.weight-label { fill: #a93b31; font: italic 15px Georgia, serif; }
.attention-curve { fill: none; stroke: #c93635; stroke-linecap: round; }
.context-part { fill: #e3daf7; stroke: #8f79b8; stroke-width: 1; }
.context-label { fill: #17466f; font: italic 19px Georgia, serif; }
.explain { flex: 0 0 218px; box-sizing: border-box; min-width: 0; min-height: 249px; padding: 17px 14px; border: 1.4px solid #b4cddd; border-radius: 14px; background: #f8fbfe; color: #263c4f; }
.explain h3 { margin: 0 0 14px; color: #123b65; font-size: 20px; line-height: 1.15; }
.explain p { margin: 0 0 12px; font-size: 15px; line-height: 1.35; }
.explain strong { color: #a8501b; font: italic 21px Georgia, serif; }
.explain-rule { border-top: 1px solid #c6d8e8; margin: 13px 0; }
.explain .small { font-size: 13px; line-height: 1.38; color: #52697d; }
.question { margin-top: 22px; color: #123b65; font-size: 16px; font-weight: 700; line-height: 1.3; }
.memory-explain { display: flex; flex-direction: column; padding: 13px 14px; }
.memory-state { margin-bottom: 8px; }
.memory-state p { margin: 0 0 4px; }
.cell-vector { display: flex; }
.cell-vector i { box-sizing: border-box; width: 19px; height: 19px; background: #ffdbba; border: 1px solid #dda36e; }
.hidden-vector { display: flex; flex-direction: column; }
.hidden-vector i { box-sizing: border-box; width: 19px; height: 19px; background: #e3daf7; border: 1px solid #9b86bd; }
.memory-explain .question { margin-top: auto; font-size: 14px; }
.attention-explain { display: flex; flex-direction: column; border-color: #e6ae8a; background: #fffaf5; padding: 11px 12px; }
.attention-explain h3 { font-size: 18px; margin-bottom: 7px; }
.attention-details { display: flex; flex-direction: column; flex: 1; gap: 3px; }
.mechanism-summary { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; margin-top: auto; padding-top: 8px; border-top: 1px solid #e6ae8a; }
.matmul-grid { display: grid; grid-template-columns: 60px 14px minmax(0, 1fr); grid-template-rows: 15px 51px 15px 17px; column-gap: 4px; row-gap: 2px; align-items: end; }
.matrix-caption { color: #516575; font-size: 10px; font-weight: 700; line-height: 1; white-space: nowrap; }
.keys-caption { grid-column: 3; grid-row: 1; }
.key-matrix { grid-column: 3; grid-row: 2; display: grid; grid-template-columns: repeat(6, 17px); grid-template-rows: repeat(3, 17px); }
.key-matrix i { box-sizing: border-box; background: #e9e1f8; border: .5px solid #9d88be; }
.query-caption { grid-column: 1; grid-row: 3; color: #9b4200; }
.weights-caption { grid-column: 3; grid-row: 3; color: #b33f32; }
.query-vector { grid-column: 1; grid-row: 4; display: grid; grid-template-columns: repeat(3, 17px); grid-template-rows: 17px; }
.query-vector i { box-sizing: border-box; background: #ffdbba; border: .7px solid #dd9b65; }
.multiply { grid-column: 2; grid-row: 4; justify-self: center; align-self: center; color: #5e6872; font-size: 14px; }
.attention-vector { grid-column: 3; grid-row: 4; display: grid; grid-template-columns: repeat(6, 17px); grid-template-rows: 17px; }
.attention-vector i { box-sizing: border-box; height: 17px; display: flex; align-items: center; justify-content: center; font: italic 9px Georgia, serif; background: #ffdfda; border: .5px solid #dd9c91; color: #a93b31; }
:deep(.slidev-vclick-target) { transition: opacity 550ms ease; }
</style>

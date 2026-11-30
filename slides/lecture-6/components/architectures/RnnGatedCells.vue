<script setup lang="ts">
import SvgMath from './SvgMath.vue'
</script>

<template>
  <div class="cell-comparison">
    <div class="cards">
      <section class="unit rnn">
        <header><strong>Plain RNN</strong><span>one state</span></header>
        <svg viewBox="0 0 300 198" role="img" aria-label="Plain RNN: input from above and previous hidden state from the left enter one nonlinear update">
          <defs><marker id="cell-rnn-tip" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="#00457c" /></marker></defs>
          <rect x="32" y="30" width="236" height="158" rx="27" class="blob blue-blob" />
          <text x="5" y="110" class="port">hₜ₋₁</text>
          <path d="M43 105 H129" class="wire blue-wire" marker-end="url(#cell-rnn-tip)" />
          <text x="87" y="96" class="weight-label blue-ink">U</text>
          <text x="143" y="18" class="port">xₜ</text>
          <path d="M150 24 V84" class="wire blue-wire" marker-end="url(#cell-rnn-tip)" />
          <text x="158" y="62" class="weight-label blue-ink">W</text>
          <circle cx="150" cy="105" r="21" class="operator blue-op" />
          <text x="150" y="112" class="op-label blue-ink" text-anchor="middle">σ</text>
          <path d="M171 105 H267" class="wire blue-wire" marker-end="url(#cell-rnn-tip)" />
          <text x="274" y="110" class="port">hₜ</text>
        </svg>
        <div class="formulas rnn-formulas"><SvgMath tex="h_t=\sigma(Wx_t+Uh_{t-1}+b)" :size="16" color="#073f70" /></div>
        <p>Each step transforms the previous state.</p>
      </section>

      <section class="unit lstm">
        <header><strong>LSTM</strong><span>cell state + hidden state</span></header>
        <svg viewBox="0 0 300 198" role="img" aria-label="LSTM: input enters from above, previous hidden and cell states enter from the left, and forget, input, and output gates control memory">
          <defs><marker id="cell-lstm-tip" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="#a64b13" /></marker></defs>
          <rect x="30" y="30" width="240" height="158" rx="27" class="blob orange-blob" />
          <text x="47" y="18" class="port">xₜ</text>
          <path d="M54 24 V50" class="wire input-bus" />
          <text x="3" y="55" class="port">hₜ₋₁</text>
          <path d="M38 50 H210 M85 50 V82 M130 50 V82 M175 50 V82 M210 50 V82" class="wire input-bus" />

          <g class="gate-block"><rect x="71" y="82" width="28" height="24" rx="5" /><text x="85" y="100" text-anchor="middle">σ</text></g>
          <text x="101" y="113" class="gate-index">f</text>
          <g class="gate-block"><rect x="116" y="82" width="28" height="24" rx="5" /><text x="130" y="100" text-anchor="middle">σ</text></g>
          <text x="146" y="113" class="gate-index">i</text>
          <g class="candidate-block"><rect x="161" y="82" width="28" height="24" rx="5" /><text x="175" y="99" text-anchor="middle">tanh</text></g>
          <text x="190" y="113" class="gate-index">g</text>
          <g class="gate-block"><rect x="196" y="82" width="28" height="24" rx="5" /><text x="210" y="100" text-anchor="middle">σ</text></g>
          <text x="226" y="113" class="gate-index">o</text>

          <text x="3" y="169" class="port">cₜ₋₁</text>
          <path d="M38 164 H71 M99 164 H161 M189 164 H266" class="wire memory-wire" marker-end="url(#cell-lstm-tip)" />
          <circle cx="85" cy="164" r="14" class="operator orange-op" /><text x="85" y="171" class="math-symbol" text-anchor="middle">×</text>
          <circle cx="175" cy="164" r="14" class="operator orange-op" /><text x="175" y="171" class="math-symbol" text-anchor="middle">+</text>
          <text x="273" y="169" class="port">cₜ</text>

          <path d="M85 106 V150 M130 106 V130 H161 M175 106 V116" class="wire orange-wire" />
          <circle cx="175" cy="130" r="14" class="operator orange-op" /><text x="175" y="137" class="math-symbol" text-anchor="middle">×</text>
          <path d="M175 144 V150" class="wire orange-wire" />

          <path d="M245 164 V132" class="wire orange-wire" />
          <rect x="225" y="108" width="40" height="24" rx="9" class="activation orange-activation" />
          <text x="245" y="124" class="activation-text" text-anchor="middle">tanh</text>
          <path d="M245 108 V66" class="wire orange-wire" />
          <circle cx="245" cy="52" r="14" class="operator orange-op" /><text x="245" y="59" class="math-symbol" text-anchor="middle">×</text>
          <path d="M224 94 H231 V52 M259 52 H267" class="wire orange-wire" marker-end="url(#cell-lstm-tip)" />
          <text x="274" y="57" class="port">hₜ</text>
        </svg>
        <div class="formulas">
          <SvgMath tex="g_t=\tanh(W_cx_t+U_ch_{t-1}+b_c)" :size="12.5" color="#874014" />
          <SvgMath tex="c_t=f_t\odot c_{t-1}+i_t\odot g_t" :size="15" color="#874014" />
          <SvgMath tex="h_t=o_t\odot\tanh(c_t)" :size="15" color="#874014" />
        </div>
        <p><b>f</b> keeps · <b>i</b> writes · <b>o</b> reveals</p>
      </section>

      <section class="unit gru">
        <header><strong>GRU</strong><span>one gated state</span></header>
        <svg viewBox="0 0 300 198" role="img" aria-label="GRU: input enters from above, previous hidden state enters from the left, reset controls the candidate, and update mixes the new and old states">
          <desc>Layout adapted and vertically flipped from Jeblad, Gated Recurrent Unit, base type (CC BY-SA 4.0); see the slide notes for the source and license links.</desc>
          <defs><marker id="cell-gru-tip" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="#19755c" /></marker></defs>
          <rect x="30" y="30" width="240" height="158" rx="27" class="blob teal-blob" />
          <text x="58" y="18" class="port">xₜ</text>
          <path d="M65 24 V52" class="wire input-bus teal-bus" />
          <path d="M50 52 H188 M85 52 V82 M140 52 V82 M188 52 V82" class="wire input-bus teal-bus" />

          <g class="teal-gate-block"><rect x="71" y="82" width="28" height="24" rx="5" /><text x="85" y="100" text-anchor="middle">σ</text></g>
          <text x="101" y="113" class="teal-index">z</text>
          <g class="teal-gate-block"><rect x="126" y="82" width="28" height="24" rx="5" /><text x="140" y="100" text-anchor="middle">σ</text></g>
          <text x="156" y="113" class="teal-index">r</text>
          <g class="teal-candidate-block"><rect x="170" y="82" width="36" height="24" rx="5" /><text x="188" y="99" text-anchor="middle">tanh</text></g>

          <text x="3" y="169" class="port">hₜ₋₁</text>
          <path d="M38 164 H71 M99 164 H211 M239 164 H266" class="wire teal-wire" marker-end="url(#cell-gru-tip)" />
          <circle cx="85" cy="164" r="14" class="operator teal-op" /><text x="85" y="171" class="math-symbol teal-ink" text-anchor="middle">×</text>
          <circle cx="225" cy="164" r="14" class="operator teal-op" /><text x="225" y="171" class="math-symbol teal-ink" text-anchor="middle">+</text>
          <text x="273" y="169" class="port">hₜ</text>
          <text x="91" y="145" class="small-label">1−z</text>

          <path d="M50 164 V52 M50 130 H126" class="wire teal-wire" />
          <path d="M85 106 V150 M140 106 V116" class="wire teal-wire" />
          <circle cx="140" cy="130" r="14" class="operator teal-op" /><text x="140" y="137" class="math-symbol teal-ink" text-anchor="middle">×</text>
          <path d="M154 130 H163 V94 H170" class="wire teal-wire" />
          <path d="M188 106 V116" class="wire teal-wire" />
          <circle cx="188" cy="130" r="14" class="operator teal-op" /><text x="188" y="137" class="math-symbol teal-ink" text-anchor="middle">×</text>
          <path d="M188 144 H225 V150" class="wire teal-wire" />
          <path d="M99 94 H108 V70 H246 V130 H202" class="wire teal-wire gate-branch" />
        </svg>
        <div class="formulas">
          <SvgMath tex="\tilde h_t=\tanh(W_hx_t+U_h(r_t\odot h_{t-1})+b_h)" :size="11.5" color="#176c56" />
          <SvgMath tex="h_t=(1-z_t)\odot h_{t-1}+z_t\odot\tilde h_t" :size="14" color="#176c56" />
        </div>
        <p><b>r</b> resets candidate · <b>z</b> updates state</p>
      </section>
    </div>

    <div class="gate-rule">
      <span>Each sigmoid gate q has learned weights:</span>
      <SvgMath tex="q_t=\sigma(W_qx_t+U_qh_{t-1}+b_q)" :size="17" color="#00457c" />
      <span>Gates can preserve information and gradient flow.</span>
    </div>
  </div>
</template>

<style scoped>
.cell-comparison { display: flex; flex-direction: column; gap: 7px; width: 100%; }
.cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 9px; }
.unit { display: flex; flex-direction: column; min-width: 0; padding: 8px 8px 7px; border: 1.5px solid; border-radius: 13px; }
.rnn { border-color: #8bb7de; background: #f6fbff; }.lstm { border-color: #eca26f; background: #fffaf5; }.gru { border-color: #7abda9; background: #f6fcf9; }
header { display: flex; justify-content: space-between; align-items: baseline; gap: 4px; padding: 0 3px; }
header strong { font-size: 19px; color: #102c4b; } header span { font-size: 10px; color: #5d6e7d; text-align: right; }
svg { display: block; width: 100%; height: auto; }
.blob { stroke-width: 1.6; }.blue-blob { fill: #eaf3fb; stroke: #3977ae; }.orange-blob { fill: #fff0e3; stroke: #cc7439; }.teal-blob { fill: #e7f5ee; stroke: #48a085; }
.port { font: italic 14px Georgia, serif; fill: #263746; }
.wire { fill: none; stroke-width: 2.1; stroke-linecap: round; stroke-linejoin: round; }
.blue-wire { stroke: #00457c; }.orange-wire, .memory-wire { stroke: #a64b13; }.memory-wire { stroke-width: 3; }.teal-wire { stroke: #19755c; }
.input-bus { stroke: #bb8058; stroke-width: 1.6; }.teal-bus { stroke: #75ae9c; }
.operator { fill: #fff; stroke-width: 1.5; }.blue-op { fill: #d5e8f8; stroke: #3977ae; }.orange-op { stroke: #b65b25; }.teal-op { stroke: #339576; }
.op-label { font: italic 27px Georgia, serif; }.blue-ink { fill: #00457c; }.teal-ink { fill: #176c56; }.math-symbol { font: 21px Georgia, serif; fill: #79390e; }
.weight-label { font: italic 15px Georgia, serif; }
.activation { stroke-width: 1.4; }.orange-activation { fill: #ffe2cc; stroke: #c2642c; }.teal-activation { fill: #d2f0e3; stroke: #339576; }.activation-text { font: 12px Georgia, serif; fill: #874014; }
.gate-block rect, .candidate-block rect { fill: #ffdabf; stroke: #c2642c; stroke-width: 1.4; }
.candidate-block rect { fill: #ffd0aa; }
.gate-block text { font: italic 17px Georgia, serif; fill: #874014; }
.candidate-block text { font: 10px Georgia, serif; fill: #874014; }
.gate-index { font: italic 10px Georgia, serif; fill: #874014; }
.teal-gate-block rect, .teal-candidate-block rect { fill: #d2f0e3; stroke: #339576; stroke-width: 1.4; }
.teal-candidate-block rect { fill: #bde8d6; }
.teal-gate-block text { font: italic 17px Georgia, serif; fill: #176c56; }
.teal-candidate-block text { font: 10px Georgia, serif; fill: #176c56; }
.teal-index { font: italic 10px Georgia, serif; fill: #176c56; }
.small-label { font: italic 12px Georgia, serif; fill: #176c56; }
.formulas { display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 2px; min-height: 72px; }
.rnn-formulas { min-height: 72px; }
p { margin: auto 0 0; padding-top: 5px; border-top: 1px solid #dbe2e8; text-align: center; font-size: 11px; color: #415365; }
.gate-rule { display: flex; align-items: center; justify-content: center; gap: 8px; padding: 5px 8px; border: 1px solid #b7cce0; border-radius: 8px; background: #edf5fc; font-size: 11px; }
</style>

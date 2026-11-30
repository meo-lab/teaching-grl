<script setup>
// BLEU score vs. sentence length, Bahdanau, Cho & Bengio (2015), Fig. 2.
// Values extracted from the vector figure in the paper's arXiv source
// (figures/bleu.pdf), sentence lengths 0..59. Click 1 adds the attention models (RNNsearch).
const bleu = {
  'RNNsearch-50': [12.6, 15.87, 18.28, 18.7, 20.23, 20.79, 22.24, 23.33, 23.83, 24.26, 24.65, 24.84, 25.19, 25.66, 26.09, 26.26, 26.35, 26.55, 26.46, 26.61, 26.94, 27.15, 27.08, 27.42, 27.62, 27.62, 27.58, 27.64, 27.72, 27.76, 27.48, 27.27, 26.99, 27.08, 26.96, 26.52, 26.61, 26.82, 26.94, 26.58, 26.78, 26.8, 26.44, 26.96, 27.06, 26.71, 26.89, 26.3, 26.09, 25.88, 26.18, 26.3, 26.8, 27.46, 26.41, 26.39, 26.58, 27.16, 26.24, 26.42],
  'RNNsearch-30': [17.17, 18.78, 20.5, 20.13, 21.69, 21.38, 23.06, 24.54, 24.77, 24.66, 25.23, 25.38, 25.58, 26.18, 26.61, 26.45, 26.73, 26.83, 26.65, 26.64, 26.99, 26.74, 26.5, 26.65, 26.28, 26.06, 25.46, 25.13, 24.56, 24.03, 23.35, 22.62, 21.95, 21.25, 20.15, 19.3, 18.6, 18.23, 17.26, 16.2, 15.44, 14.75, 13.87, 13.56, 13.15, 12.47, 11.54, 10.52, 10.25, 9.81, 9.66, 9.39, 9.47, 9.33, 8.48, 8.08, 7.84, 8.14, 7.74, 7.63],
  'RNNenc-50': [15.65, 17.25, 17.46, 18.03, 18.58, 18.59, 19.73, 20.6, 20.78, 20.53, 21.07, 21.09, 21.15, 21.81, 22.39, 22.42, 22.4, 22.41, 22.21, 22.19, 22.47, 22.17, 21.86, 21.91, 21.45, 20.9, 20.4, 20.3, 19.91, 19.55, 19.04, 18.56, 18.13, 17.92, 17.42, 16.8, 16.3, 16.03, 15.2, 14.37, 13.89, 13.36, 12.71, 12.43, 11.57, 10.39, 10.02, 9.48, 9.13, 8.86, 8.96, 8.22, 8.34, 7.89, 7.28, 7.52, 7.28, 6.66, 6.49, 6.48],
  'RNNenc-30': [13.5, 17.13, 17.29, 17.46, 18.81, 19.47, 20.57, 21.23, 21.37, 21.43, 21.37, 21.13, 21.21, 21.49, 21.9, 21.73, 21.58, 21.42, 21.05, 20.92, 20.67, 20.3, 19.96, 19.73, 19.07, 18.4, 17.52, 16.87, 16.02, 15.21, 14.31, 13.45, 12.74, 11.79, 10.68, 9.91, 9.05, 8.48, 7.55, 6.94, 6.49, 5.89, 5.6, 5.27, 5.1, 4.48, 4.02, 3.62, 3.61, 3.64, 3.27, 2.99, 2.76, 2.41, 2.07, 1.87, 1.81, 1.97, 1.99, 1.57],
}
const series = [
  { key: 'RNNenc-30', label: 'RNNenc-30', note: 'no attention', cls: 'bl-enc', dash: '6 3 1.5 3', click: 0 },
  { key: 'RNNenc-50', label: 'RNNenc-50', note: 'no attention', cls: 'bl-enc', dash: '6 4', click: 0 },
  { key: 'RNNsearch-30', label: 'RNNsearch-30', note: 'attention', cls: 'bl-att', dash: '1.5 3', click: 1 },
  { key: 'RNNsearch-50', label: 'RNNsearch-50', note: 'attention', cls: 'bl-att bl-strong', dash: '', click: 1 },
]
// plot area
const L = 62, R = 500, T = 14, B = 226
const sx = x => L + (x / 60) * (R - L)
const sy = y => B - (y / 30) * (B - T)
const path = vals => vals.map((v, i) => `${i ? 'L' : 'M'}${sx(i).toFixed(1)} ${sy(v).toFixed(1)}`).join(' ')
const xTicks = [0, 10, 20, 30, 40, 50, 60]
const yTicks = [0, 5, 10, 15, 20, 25, 30]
</script>

<template>
  <svg class="pptx-figure bleu-plot" viewBox="0 0 512 268" role="img" aria-label="BLEU score versus sentence length for RNN encoder-decoder models with and without attention">
    <!-- grid and axes -->
    <line v-for="x in xTicks" :key="`gx${x}`" :x1="sx(x)" :x2="sx(x)" :y1="T" :y2="B" class="bl-grid" />
    <line v-for="y in yTicks" :key="`gy${y}`" :x1="L" :x2="R" :y1="sy(y)" :y2="sy(y)" class="bl-grid" />
    <rect :x="L" :y="T" :width="R - L" :height="B - T" class="bl-frame" />
    <text v-for="x in xTicks" :key="`tx${x}`" :x="sx(x)" :y="B + 15" class="bl-tick" text-anchor="middle">{{ x }}</text>
    <text v-for="y in yTicks" :key="`ty${y}`" :x="L - 7" :y="sy(y) + 4" class="bl-tick" text-anchor="end">{{ y }}</text>
    <text :x="(L + R) / 2" :y="B + 36" class="bl-axis" text-anchor="middle">Sentence length (words)</text>
    <text :transform="`translate(20 ${(T + B) / 2}) rotate(-90)`" class="bl-axis" text-anchor="middle">BLEU score</text>

    <!-- encoder-decoder without attention (visible from the start) -->
    <g>
      <g v-for="s in series.filter(s => !s.click)" :key="s.key" :class="s.cls">
        <path :d="path(bleu[s.key])" class="bl-line" :style="{ strokeDasharray: s.dash }" />
        <line :x1="L + 14" :x2="L + 44" :y1="B - 78 + series.indexOf(s) * 18" :y2="B - 78 + series.indexOf(s) * 18" class="bl-line" :style="{ strokeDasharray: s.dash }" />
        <text :x="L + 52" :y="B - 74 + series.indexOf(s) * 18" class="bl-legend">{{ s.label }} <tspan class="bl-note">({{ s.note }})</tspan></text>
      </g>
    </g>
    <!-- attention models (click 1) -->
    <g v-click="1">
      <g v-for="s in series.filter(s => s.click)" :key="s.key" :class="s.cls">
        <path :d="path(bleu[s.key])" class="bl-line" :style="{ strokeDasharray: s.dash }" />
        <line :x1="L + 14" :x2="L + 44" :y1="B - 78 + series.indexOf(s) * 18" :y2="B - 78 + series.indexOf(s) * 18" class="bl-line" :style="{ strokeDasharray: s.dash }" />
        <text :x="L + 52" :y="B - 74 + series.indexOf(s) * 18" class="bl-legend">{{ s.label }} <tspan class="bl-note">({{ s.note }})</tspan></text>
      </g>
    </g>
  </svg>
</template>

<style>
.bleu-plot text { font-family: 'Exo 2', Arial, sans-serif; fill: #333; }
.bleu-plot .bl-tick { font-size: 11px; }
.bleu-plot .bl-axis { font-size: 13px; font-weight: 600; fill: #00457c; }
.bleu-plot .bl-legend { font-size: 11.5px; }
.bleu-plot .bl-note { fill: #777; font-size: 10.5px; }
.bleu-plot .bl-grid { stroke: #d6d6d6; stroke-width: 0.6; stroke-dasharray: 1.5 2.5; }
.bleu-plot .bl-frame { fill: none; stroke: #333; stroke-width: 1; }
.bleu-plot .bl-line { fill: none; stroke-width: 1.8; stroke-linecap: round; }
.bleu-plot .bl-enc .bl-line { stroke: #8c8c8c; }
.bleu-plot .bl-att .bl-line { stroke: #00457c; }
.bleu-plot .bl-strong .bl-line { stroke-width: 2.6; }
</style>

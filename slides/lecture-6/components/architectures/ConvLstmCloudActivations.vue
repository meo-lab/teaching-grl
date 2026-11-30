<script setup>
// Activations of one convolutional LSTM cell on a Sentinel-2 time series
// (Rußwurm & Körner 2018, arXiv:1811.02471, Fig. 2, CC BY 4.0), rebuilt from
// the paper's source: the 48x48 px tiles are the original images, labels,
// colour bars and highlights are vector graphics.
// Clicks: 1 input gate i, 2 modulation gate j, 3 cell state c, 4 cloudy steps.
const files = import.meta.glob('../../assets/architectures/convlstm/*.png', { eager: true, import: 'default' })
const tile = (row, t) => files[`../../assets/architectures/convlstm/${row}-t${String(t).padStart(2, '0')}.png`]

const steps = [1, 13, 14, 26, 27, 28, 29, 30, 31, 32, 33, 34]
const colX = [14.71, 68.23, 94.99, 148.51, 175.27, 202.03, 228.79, 255.55, 282.31, 309.07, 335.84, 362.6]
const size = 25.35
const rows = [
  { key: 'x', y: 21.56, click: 0 },
  { key: 'i', y: 51.14, click: 1, bar: 'inferno', ticks: ['1', '0'] },
  { key: 'j', y: 77.9, click: 2, bar: 'rdbu', ticks: ['1', '-1'] },
  { key: 'c', y: 104.66, click: 3, bar: 'rdbu', ticks: ['1', '-1'] },
]
// steps where the input gate closes on clouds (paper, Fig. 2 caption)
const cloudy = [13, 26, 31, 33]
// gaps in the sequence, drawn as ellipses
const gaps = [(colX[0] + size + colX[1]) / 2, (colX[2] + size + colX[3]) / 2]

const inferno = ['#000003', '#160b39', '#410967', '#6a176e', '#932567', '#ba3655', '#dc5039', '#f37719', '#fba40a', '#f5d745', '#fcfea4']
const rdbu = ['#053061', '#2064aa', '#4393c3', '#90c4dd', '#d1e5f0', '#f6f6f6', '#fddbc7', '#f3a380', '#d6604d', '#b0172a', '#67001f']
const barX = 391.44
</script>

<template>
  <svg class="pptx-figure convlstm-figure" viewBox="0 0 412 136" role="img" aria-label="Activations of one convolutional LSTM cell on a cloudy Sentinel-2 time series">
    <defs>
      <linearGradient v-for="(stops, name) in { inferno, rdbu }" :id="`convlstm-${name}`" :key="name" x1="0" y1="1" x2="0" y2="0">
        <stop v-for="(c, k) in stops" :key="k" :offset="k / (stops.length - 1)" :style="{ stopColor: c }" />
      </linearGradient>
    </defs>

    <!-- time step headers -->
    <text v-for="(t, k) in steps" :key="`h${t}`" :x="colX[k] + size / 2" y="15" class="cl-head">t<tspan class="cl-sub" dy="2">{{ t }}</tspan></text>
    <text v-for="g in gaps" :key="`hg${g}`" :x="g" y="13" class="cl-dots">⋯</text>

    <!-- input time series x (visible from the start) -->
    <g>
      <text x="5" :y="rows[0].y + size / 2 + 3.5" class="cl-row">x</text>
      <image v-for="(t, k) in steps" :key="t" :href="tile('x', t)" :x="colX[k]" :y="rows[0].y" :width="size" :height="size" class="cl-tile" />
      <text v-for="g in gaps" :key="g" :x="g" :y="rows[0].y + size / 2 + 2" class="cl-dots">⋯</text>
    </g>

    <!-- gates and cell state, one click each -->
    <g v-for="row in rows.slice(1)" :key="row.key" v-click="row.click">
      <text x="5" :y="row.y + size / 2 + 3.5" class="cl-row">{{ row.key }}</text>
      <image v-for="(t, k) in steps" :key="t" :href="tile(row.key, t)" :x="colX[k]" :y="row.y" :width="size" :height="size" class="cl-tile" />
      <text v-for="g in gaps" :key="g" :x="g" :y="row.y + size / 2 + 2" class="cl-dots">⋯</text>
      <rect :x="barX" :y="row.y" width="5.6" :height="size" :style="{ fill: `url(#convlstm-${row.bar})` }" />
      <text :x="barX + 8" :y="row.y + 4.5" class="cl-tick">{{ row.ticks[0] }}</text>
      <text :x="barX + 8" :y="row.y + size" class="cl-tick">{{ row.ticks[1] }}</text>
    </g>

    <!-- cloudy steps: the input gate closes -->
    <g v-click="4">
      <rect v-for="t in cloudy" :key="t" :x="colX[steps.indexOf(t)] - 1.2" y="19.6" :width="size + 2.4" height="58.2" rx="2" class="cl-highlight" />
    </g>
  </svg>
</template>

<style>
.convlstm-figure text { font-family: 'Exo 2', Arial, sans-serif; fill: #222; }
.convlstm-figure .cl-head { font-size: 8.5px; font-style: italic; text-anchor: middle; }
.convlstm-figure .cl-sub { font-size: 6px; }
.convlstm-figure .cl-row { font-size: 10px; font-weight: 700; font-style: italic; }
.convlstm-figure .cl-dots { font-size: 9px; text-anchor: middle; }
.convlstm-figure .cl-tick { font-size: 6px; }
.convlstm-figure .cl-tile { image-rendering: pixelated; }
.convlstm-figure .cl-highlight { fill: none; stroke: var(--bonn-yellow, #f2c300); stroke-width: 1.8; }
</style>

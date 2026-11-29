<script setup>
// Vector redraw of the 2x2 max-pooling example (formerly a PNG in CNN.pptx).
// Edit `image` to change the example; pooled blocks and maxima are derived.
const image = [
  [-19, 22, -20, -12, -17, 11],
  [16, -30, -1, 23, -7, -14],
  [-14, 24, 7, -2, 1, -7],
  [-15, -10, -1, -1, -15, 1],
  [-13, 13, -11, -5, 13, -7],
  [-18, 9, -18, 13, -3, 4],
]
// one colour per 2x2 pooling window (row-major)
const colors = [
  ['#fffccc', '#ffe5ca', '#fdd4d1'],
  ['#dfcce4', '#bdb0d7', '#8f93c7'],
  ['#adc5e7', '#bde5e7', '#e0efd4'],
]
const cw = 61.75
const ch = 54.5
const single = { x: 61.5, y: 109 }
const poolX = [555, 740, 925]
const poolY = [55, 218, 382]
const maxGrid = { x: 1172, y: 163.5 }

const windows = []
for (let r = 0; r < 3; r++) {
  for (let c = 0; c < 3; c++) {
    const vals = [[image[2 * r][2 * c], image[2 * r][2 * c + 1]], [image[2 * r + 1][2 * c], image[2 * r + 1][2 * c + 1]]]
    const max = Math.max(...vals.flat())
    windows.push({ r, c, vals, max, color: colors[r][c] })
  }
}
// pooled windows keep a solid edge where they touched the image border
function edges(r, c) {
  return { top: r === 0, left: c === 0, bottom: r === 2, right: c === 2 }
}
</script>

<template>
  <svg viewBox="0 0 1426 551" class="pooling-example">
    <rect width="1426" height="551" style="fill:#fff" />
    <!-- single channel image -->
    <text :x="single.x + 3 * cw" y="92" class="pe-title">Single Channel Image</text>
    <g v-for="w in windows" :key="`s${w.r}${w.c}`">
      <g v-for="(row, i) in w.vals" :key="i">
        <g v-for="(v, j) in row" :key="j">
          <rect :x="single.x + (2 * w.c + j) * cw" :y="single.y + (2 * w.r + i) * ch" :width="cw" :height="ch" :style="{ fill: w.color }" class="pe-cell" />
          <text :x="single.x + (2 * w.c + j + 0.5) * cw" :y="single.y + (2 * w.r + i + 0.5) * ch + 9" class="pe-num">{{ v }}</text>
        </g>
      </g>
    </g>
    <line v-for="k in [2, 4]" :key="`v${k}`" :x1="single.x + k * cw" :y1="single.y" :x2="single.x + k * cw" :y2="single.y + 6 * ch" class="pe-dash" />
    <line v-for="k in [2, 4]" :key="`h${k}`" :x1="single.x" :y1="single.y + k * ch" :x2="single.x + 6 * cw" :y2="single.y + k * ch" class="pe-dash" />
    <rect :x="single.x" :y="single.y" :width="6 * cw" :height="6 * ch" class="pe-border" />
    <text :x="single.x + 3 * cw" :y="single.y + 6 * ch + 37" class="pe-label">1 x 1 x 6 x 6</text>

    <!-- pooling windows -->
    <text x="802" y="37" class="pe-title">Pooling (2 x 2)</text>
    <g v-for="w in windows" :key="`p${w.r}${w.c}`">
      <g v-for="(row, i) in w.vals" :key="i">
        <g v-for="(v, j) in row" :key="j">
          <rect :x="poolX[w.c] + j * cw" :y="poolY[w.r] + i * ch" :width="cw" :height="ch" :style="{ fill: w.color }" class="pe-cell" />
          <text :x="poolX[w.c] + (j + 0.5) * cw" :y="poolY[w.r] + (i + 0.5) * ch + 9" class="pe-num" :class="{ 'pe-max': v === w.max }">{{ v }}</text>
        </g>
      </g>
      <line :x1="poolX[w.c]" :y1="poolY[w.r]" :x2="poolX[w.c] + 2 * cw" :y2="poolY[w.r]" :class="edges(w.r, w.c).top ? 'pe-solid' : 'pe-dash'" />
      <line :x1="poolX[w.c]" :y1="poolY[w.r] + 2 * ch" :x2="poolX[w.c] + 2 * cw" :y2="poolY[w.r] + 2 * ch" :class="edges(w.r, w.c).bottom ? 'pe-solid' : 'pe-dash'" />
      <line :x1="poolX[w.c]" :y1="poolY[w.r]" :x2="poolX[w.c]" :y2="poolY[w.r] + 2 * ch" :class="edges(w.r, w.c).left ? 'pe-solid' : 'pe-dash'" />
      <line :x1="poolX[w.c] + 2 * cw" :y1="poolY[w.r]" :x2="poolX[w.c] + 2 * cw" :y2="poolY[w.r] + 2 * ch" :class="edges(w.r, w.c).right ? 'pe-solid' : 'pe-dash'" />
    </g>

    <!-- max-pooled output -->
    <text :x="maxGrid.x + 1.5 * cw" y="146" class="pe-title">Max</text>
    <g v-for="w in windows" :key="`m${w.r}${w.c}`">
      <rect :x="maxGrid.x + w.c * cw" :y="maxGrid.y + w.r * ch" :width="cw" :height="ch" :style="{ fill: w.color }" class="pe-cell" />
      <text :x="maxGrid.x + (w.c + 0.5) * cw" :y="maxGrid.y + (w.r + 0.5) * ch + 9" class="pe-num">{{ w.max }}</text>
    </g>
    <rect :x="maxGrid.x" :y="maxGrid.y" :width="3 * cw" :height="3 * ch" class="pe-border" />
    <text :x="maxGrid.x + 1.5 * cw" :y="maxGrid.y + 3 * ch + 37" class="pe-label">1 x 1 x 3 x 3</text>
  </svg>
</template>

<style>
.pooling-example text { font-family: Arial, 'Liberation Sans', sans-serif; text-anchor: middle; fill: #222; }
.pooling-example .pe-title { font-size: 26px; font-weight: 700; }
.pooling-example .pe-label { font-size: 25px; font-weight: 700; font-style: italic; }
.pooling-example .pe-num { font-size: 25px; }
.pooling-example .pe-max { fill: #ed1c24; font-weight: 700; }
.pooling-example .pe-cell { stroke: #444; stroke-width: 1; }
.pooling-example .pe-border { fill: none; stroke: #000; stroke-width: 3.5; }
.pooling-example .pe-solid { stroke: #000; stroke-width: 3.5; }
.pooling-example .pe-dash { stroke: #000; stroke-width: 3.5; stroke-dasharray: 9 6; }
</style>

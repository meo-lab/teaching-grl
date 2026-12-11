<!--
nn.Flatten as an animation: the pixels of a small binary image fly, row by row, into a vertical vector x
that is then the input of an MLP. Plays when the slide is entered; click to replay.
-->
<script setup lang="ts">
import { onSlideEnter, onSlideLeave } from '@slidev/client'
import { onMounted, ref } from 'vue'

const W = 6
const D = W * W
const IMG = [
  0, 1, 1, 1, 1, 0,
  0, 0, 0, 0, 1, 0,
  0, 0, 0, 1, 0, 0,
  0, 0, 1, 0, 0, 0,
  0, 0, 1, 0, 0, 0,
  0, 0, 1, 0, 0, 0,
]

// geometry (SVG user units)
const CELL = 44
const IX = 40
const IY = 40
const VX = 470
const VW = 34
const VH = 9
const VY = 18

const flat = ref(false)
let timer: ReturnType<typeof setTimeout> | undefined
function play() {
  clearTimeout(timer)
  flat.value = false
  timer = setTimeout(() => (flat.value = true), 700)
}
onMounted(play)
onSlideEnter(play)
onSlideLeave(() => clearTimeout(timer))

function pixelStyle(i: number) {
  const r = Math.floor(i / W)
  const c = i % W
  const t = flat.value
    ? `translate(${VX}px, ${VY + i * VH}px) scale(${VW / CELL}, ${VH / CELL})`
    : `translate(${IX + c * CELL}px, ${IY + r * CELL}px) scale(1, 1)`
  return { transform: t, transitionDelay: flat.value ? `${i * 70}ms` : '0ms' }
}
</script>

<template>
  <svg class="flatten-anim" viewBox="0 0 760 350" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Pixels of a 6 by 6 image fly row by row into a vector of 36 values" @click="play">
    <!-- slots: image grid and vector -->
    <text :x="IX + W * CELL / 2" :y="IY - 14" text-anchor="middle" class="lbl">image, 6 × 6 pixels</text>
    <rect :x="IX" :y="IY" :width="W * CELL" :height="W * CELL" class="slot" />
    <rect :x="VX" :y="VY" :width="VW" :height="D * VH" class="slot" />
    <text :x="VX + VW / 2" :y="VY - 4" text-anchor="middle" class="x">x</text>
    <text :x="VX - 8" :y="VY + 8" text-anchor="end" class="tiny">x₁</text>
    <text :x="VX - 8" :y="VY + D * VH" text-anchor="end" class="tiny">x₃₆</text>

    <!-- arrow image → vector -->
    <path :d="`M${IX + W * CELL + 16} ${IY + W * CELL / 2} L${VX - 30} ${IY + W * CELL / 2}`" stroke="#a6a6a6" stroke-width="3" marker-end="url(#fa-arrow)" />
    <text :x="(IX + W * CELL + VX) / 2 - 6" :y="IY + W * CELL / 2 - 10" text-anchor="middle" class="lbl">flatten</text>

    <!-- arrow vector → MLP -->
    <path :d="`M${VX + VW + 14} ${VY + D * VH / 2} L${VX + VW + 90} ${VY + D * VH / 2}`" stroke="#a6a6a6" stroke-width="3" marker-end="url(#fa-arrow)" />
    <g :transform="`translate(${VX + VW + 100} ${VY + D * VH / 2 - 30})`">
      <rect width="110" height="60" rx="10" fill="#e8f0f8" stroke="#00457c" stroke-width="1.5" />
      <text x="55" y="36" text-anchor="middle" class="mlp">MLP</text>
    </g>

    <defs>
      <marker id="fa-arrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto">
        <path d="M0 0 L10 5 L0 10 Z" fill="#a6a6a6" />
      </marker>
    </defs>

    <!-- faded copy of the image stays behind for comparison -->
    <rect
      v-for="(v, i) in IMG" :key="`g${i}`" :x="IX + (i % W) * CELL" :y="IY + Math.floor(i / W) * CELL" :width="CELL" :height="CELL"
      :fill="v ? '#111' : '#fff'" stroke="#9aa3ab" stroke-width="1" style="opacity: .15"
    />

    <!-- the pixels themselves -->
    <rect
      v-for="(v, i) in IMG" :key="i" class="px" :width="CELL" :height="CELL"
      :fill="v ? '#111' : '#fff'" :style="pixelStyle(i)"
    />

    <text :x="IX + W * CELL / 2" :y="IY + W * CELL + 24" text-anchor="middle" class="tiny">click to replay</text>
  </svg>
</template>

<style scoped>
.flatten-anim { display: block; width: 100%; height: 290px; cursor: pointer; user-select: none; }
.px {
  stroke: #9aa3ab; stroke-width: 1; vector-effect: non-scaling-stroke;
  transform-box: view-box; transform-origin: 0 0;
  transition: transform .7s cubic-bezier(.45, 0, .25, 1);
}
.slot { fill: none; stroke: #d7d9d8; stroke-width: 1; stroke-dasharray: 3 3; }
.lbl { font-size: 13px; fill: #5f6368; }
.tiny { font-size: 11px; fill: #5f6368; }
.x { font-family: serif; font-style: italic; font-weight: 700; font-size: 18px; fill: #00457c; }
.mlp { font-size: 18px; font-weight: 700; fill: #00457c; }
</style>

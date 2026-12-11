<!--
Triplet loss with Sentinel-2 tiles of Bonn (same scene and 6×6 grid of 1 km tiles as the Tile2Vec demo).
Anchor = a city-centre tile, positive = the adjacent tile (very nearby), negative = a Venusberg forest
tile 3 km away. The map on the left shows where the three tiles are.
Students drag the three images in the 2-D representation space to make the loss zero.
ℒ = max(0, d(a,p) − d(a,n) + m). Around the anchor: dotted green circle of radius d(a,p),
dotted red circle of radius d(a,p) + m – the shaded ring is the margin. The loss is zero once the
negative lies outside the red circle. The margin m is adjustable. Distances in arbitrary units (70 px = 1).
-->
<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import katex from 'katex'
import scene from '../../assets/ssl/tile2vec/bonn-s2.jpg'

const G = 6, T = 100, OFF = 20 // same grid as Tile2VecSimclrDemo
const TILES = { a: 9, p: 15, n: 27 } // city centre, adjacent tile to the south, Venusberg forest (3 km)
const COL = { a: '#1f6fd1', p: '#2f8a4a', n: '#d0342c' }
const NAME = { a: 'anchor', p: 'positive', n: 'negative' }
const tx = (t: number) => OFF + (t % G) * T
const ty = (t: number) => OFF + Math.floor(t / G) * T

const W = 420, H = 250, S = 46 // plane size and thumbnail size
const U = 70 // pixels per distance unit
const START = { a: { x: 210, y: 125 }, p: { x: 275, y: 85 }, n: { x: 245, y: 172 } }
const pos = reactive({ a: { ...START.a }, p: { ...START.p }, n: { ...START.n } })
const m = ref(0.5)
const d = (k: 'p' | 'n') => Math.hypot(pos[k].x - pos.a.x, pos[k].y - pos.a.y) / U
const dp = computed(() => d('p'))
const dn = computed(() => d('n'))
const loss = computed(() => Math.max(0, dp.value - dn.value + m.value))
// the loss equation with the current values under / over braces
const eqHtml = computed(() => katex.renderToString(
  `\\underbrace{\\mathcal L}_{\\textcolor{${loss.value === 0 ? '#2e7d4f' : '#8c2f2c'}}{${loss.value.toFixed(2)}}} = \\max\\big(0,\\; `
  + `\\overbrace{d(\\mathbf z_a, \\mathbf z_p)}^{\\textcolor{${COL.p}}{${dp.value.toFixed(2)}}} - `
  + `\\underbrace{d(\\mathbf z_a, \\mathbf z_n)}_{\\textcolor{${COL.n}}{${dn.value.toFixed(2)}}} + `
  + `\\overbrace{m}^{\\textcolor{${COL.n}}{${m.value.toFixed(2)}}}\\big)`,
  { throwOnError: false, displayMode: true },
))
function reset() { (['a', 'p', 'n'] as const).forEach(k => Object.assign(pos[k], START[k])); m.value = 0.5 }

// dragging
const svgEl = ref<SVGSVGElement>()
let dragKey: 'a' | 'p' | 'n' | null = null
let grab = { x: 0, y: 0 }
function toSvg(e: PointerEvent) {
  const pt = svgEl.value!.createSVGPoint()
  pt.x = e.clientX
  pt.y = e.clientY
  return pt.matrixTransform(svgEl.value!.getScreenCTM()!.inverse())
}
function down(k: 'a' | 'p' | 'n', e: PointerEvent) {
  dragKey = k
  const p = toSvg(e)
  grab = { x: p.x - pos[k].x, y: p.y - pos[k].y }
  ;(e.target as Element).setPointerCapture(e.pointerId)
}
function move(e: PointerEvent) {
  if (!dragKey) return
  const p = toSvg(e)
  pos[dragKey].x = Math.max(S / 2, Math.min(W - S / 2, p.x - grab.x))
  pos[dragKey].y = Math.max(S / 2, Math.min(H - S / 2, p.y - grab.y))
}
function up() { dragKey = null }
const order = computed(() => (['n', 'p', 'a'] as const).filter(k => k !== dragKey).concat(dragKey ? [dragKey] : []))
</script>

<template>
  <div class="trip-wrap">
  <div class="eq" v-html="eqHtml" />
  <div class="trip">
    <!-- where the tiles are -->
    <div class="col">
      <div class="hd">Where the tiles are</div>
      <svg class="map" :viewBox="`${OFF} ${OFF} ${G * T} ${G * T}`">
        <image :href="scene" width="640" height="640" />
        <line v-for="i in G - 1" :key="`v${i}`" :x1="OFF + i * T" :y1="OFF" :x2="OFF + i * T" :y2="OFF + G * T" class="grid" />
        <line v-for="i in G - 1" :key="`h${i}`" :x1="OFF" :y1="OFF + i * T" :x2="OFF + G * T" :y2="OFF + i * T" class="grid" />
        <rect v-for="(t, k) in TILES" :key="k" :x="tx(t) + 3" :y="ty(t) + 3" :width="T - 6" :height="T - 6" class="box" :style="{ stroke: COL[k] }" />
        <text v-for="(t, k) in TILES" :key="`l${k}`" :x="tx(t) + 12" :y="ty(t) + 34" class="tag" :style="{ fill: COL[k] }">{{ k }}</text>
      </svg>
      <div class="cap"><b style="color: #2f8a4a">p</b>: adjacent tile (1 km) · <b style="color: #d0342c">n</b>: forest, 3 km away</div>
    </div>

    <!-- representation space with draggable images -->
    <div class="col">
      <div class="hd">Representation space – drag the images</div>
      <svg ref="svgEl" class="plane" :viewBox="`0 0 ${W} ${H}`" @pointermove="move" @pointerup="up" @pointercancel="up" @click.stop>
        <defs>
          <mask id="trip-ring">
            <rect :width="W" :height="H" fill="white" />
            <circle :cx="pos.a.x" :cy="pos.a.y" :r="dp * U" fill="black" />
          </mask>
        </defs>
        <rect :width="W" :height="H" rx="10" class="bg" />
        <!-- margin: ring between d(a,p) and d(a,p) + m -->
        <circle :cx="pos.a.x" :cy="pos.a.y" :r="(dp + m) * U" class="ring" mask="url(#trip-ring)" />
        <circle :cx="pos.a.x" :cy="pos.a.y" :r="dp * U" class="c-pos" />
        <circle :cx="pos.a.x" :cy="pos.a.y" :r="(dp + m) * U" class="c-marg" />
        <text :x="pos.a.x + (dp + m / 2) * U * Math.SQRT1_2" :y="pos.a.y - (dp + m / 2) * U * Math.SQRT1_2 + 4" text-anchor="middle" class="m-lbl">m</text>
        <!-- distances -->
        <line :x1="pos.a.x" :y1="pos.a.y" :x2="pos.p.x" :y2="pos.p.y" class="l-pos" />
        <line :x1="pos.a.x" :y1="pos.a.y" :x2="pos.n.x" :y2="pos.n.y" class="l-neg" />
        <!-- draggable thumbnails -->
        <g v-for="k in order" :key="k" :transform="`translate(${pos[k].x} ${pos[k].y})`" class="item" @pointerdown.stop="down(k, $event)">
          <svg :x="-S / 2" :y="-S / 2" :width="S" :height="S" :viewBox="`${tx(TILES[k])} ${ty(TILES[k])} ${T} ${T}`">
            <image :href="scene" width="640" height="640" />
          </svg>
          <rect :x="-S / 2" :y="-S / 2" :width="S" :height="S" rx="5" class="frame" :style="{ stroke: COL[k] }" />
          <text :y="S / 2 + 12" text-anchor="middle" class="nm" :style="{ fill: COL[k] }">{{ NAME[k] }}</text>
        </g>
      </svg>
    </div>

    <!-- loss read-out -->
    <div class="col panel">
      <div class="row"><span><i>d</i>(a, p)</span><b :style="{ color: COL.p }">{{ dp.toFixed(2) }}</b></div>
      <div class="row"><span><i>d</i>(a, n)</span><b :style="{ color: COL.n }">{{ dn.toFixed(2) }}</b></div>
      <div class="mctl">
        <span>margin <i>m</i> = <b>{{ m.toFixed(2) }}</b></span>
        <input v-model.number="m" type="range" min="0" max="1.5" step="0.05" @pointerdown.stop @click.stop>
      </div>
      <div class="loss" :class="{ zero: loss === 0 }">ℒ = <b>{{ loss.toFixed(2) }}</b></div>
      <div class="hint">{{ loss === 0 ? 'Loss 0: the negative is outside the margin.' : 'Pull the positive in or push the negative out.' }}</div>
      <button class="btn" @click.stop="reset">↺ reset</button>
    </div>
  </div>
  </div>
</template>

<style scoped>
.eq { font-size: .9rem; margin: -16px 0 2px; }
.eq :deep(.katex-display) { margin: 0; text-align: left; }
.eq :deep(.katex-display > .katex) { text-align: left; }
.trip { display: grid; grid-template-columns: 170px minmax(0, 1fr) 165px; gap: 16px; align-items: start; font-family: 'Exo 2', Arial, sans-serif; color: #1f2328; user-select: none; }
.col { display: flex; flex-direction: column; gap: 5px; }
.hd { font-size: 13px; font-weight: 600; white-space: nowrap; }
.map { width: 170px; height: 170px; border-radius: 6px; display: block; }
.grid { stroke: rgba(255, 255, 255, .35); stroke-width: 1.2; }
.box { fill: none; stroke-width: 7; }
.tag { font-size: 34px; font-weight: 800; paint-order: stroke; stroke: #fff; stroke-width: 6px; }
.cap { font-size: 9px; color: #6b7280; line-height: 1.3; }
.plane { width: 100%; height: auto; display: block; touch-action: none; }
.bg { fill: #fbfcfd; stroke: #d0d7de; stroke-width: 1; }
.ring { fill: rgba(208, 52, 44, .08); }
.c-pos { fill: none; stroke: #2f8a4a; stroke-width: 1.4; stroke-dasharray: 3 3; }
.c-marg { fill: none; stroke: #d0342c; stroke-width: 1.6; stroke-dasharray: 2 4; }
.m-lbl { font: italic 700 13px Georgia, serif; fill: #d0342c; paint-order: stroke; stroke: #fbfcfd; stroke-width: 3px; }
.l-pos { stroke: #2f8a4a; stroke-width: 2.2; }
.l-neg { stroke: #d0342c; stroke-width: 2.2; stroke-dasharray: 6 4; }
.item { cursor: grab; }
.item:active { cursor: grabbing; }
.frame { fill: none; stroke-width: 3; }
.nm { font-size: 11px; font-weight: 700; paint-order: stroke; stroke: #fbfcfd; stroke-width: 3px; }
.panel { gap: 8px; padding-top: 20px; font-size: 13px; }
.row { display: flex; justify-content: space-between; align-items: baseline; }
.mctl { display: flex; flex-direction: column; gap: 3px; }
.mctl input { width: 100%; height: 16px; display: block; -webkit-appearance: none; appearance: none; background: transparent; cursor: pointer; }
.mctl input::-webkit-slider-runnable-track { height: 4px; border-radius: 2px; background: #e8b9b7; }
.mctl input::-moz-range-track { height: 4px; border-radius: 2px; background: #e8b9b7; }
.mctl input::-webkit-slider-thumb { -webkit-appearance: none; width: 14px; height: 14px; margin-top: -5px; border-radius: 50%; background: #d0342c; border: 2px solid #fff; box-shadow: 0 0 0 1px #d0342c; }
.mctl input::-moz-range-thumb { width: 12px; height: 12px; border-radius: 50%; background: #d0342c; border: 2px solid #fff; }
.loss { padding: 3px 8px; border-radius: 6px; background: #f8e5e4; color: #8c2f2c; font-size: 15px; text-align: center; }
.loss.zero { background: #e3f1e8; color: #2e7d4f; }
.hint { font-size: 10.5px; color: #52697d; line-height: 1.3; min-height: 28px; }
.btn { align-self: flex-start; font: 700 12px 'Exo 2', Arial, sans-serif; color: #00457c; background: #eaf3fb; border: 1.3px solid #3d7fb8; border-radius: 7px; padding: 3px 10px; cursor: pointer; }
</style>

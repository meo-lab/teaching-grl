<script setup lang="ts">
// CNN vs. Vision Transformer: receptive fields, side by side.
// Replaces the two converted slides "One convolution sees only a local field of view"
// and "Attention allows contextual information in one layer".
// Steps (slide clicks): 0 CNN column · 1 transformer column · 2 takeaways.
// Measured effective receptive fields: SegFormer paper (Xie et al. 2021), Fig. (image15).
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import sentinel from '../../assets/architectures/image16.png'
import erf from '../../assets/architectures/image15.png'

const { $clicks } = useSlideContext()
const step = computed(() => $clicks.value)

const cols = [270, 810]
// schematic image
const img = { size: 168, y: 70 }
const imgX = (c: number) => cols[c] - 238
const imgC = (c: number) => ({ x: imgX(c) + img.size / 2, y: img.y + img.size / 2 })
// CNN: receptive field after layer 1, 2, 3 and deeper (nested squares around one output pixel)
const rings = [
  { s: 14, color: '#f2c300', label: 'layer 1: 3 × 3' },
  { s: 30, color: '#f29400', label: 'layer 2: 5 × 5' },
  { s: 54, color: '#e0582a', label: 'layer 3: 7 × 7' },
  { s: 92, color: '#b0172a', label: 'deeper layers' },
]
// transformer: 4 x 4 patches, one query patch attends to all
const n = 4
const ps = img.size / n
const query = { r: 1, c: 2 }
const patchC = (c: number, r: number, k: number) => ({ x: imgX(c) + (k + 0.5) * ps, y: img.y + (r + 0.5) * ps })

// measured effective receptive field tiles (stage 1..4) cropped from the SegFormer figure
const tileX = [79, 454, 824, 1198]
const tileRow = [123, 498] // CNN (DeepLabv3+), SegFormer
const tile = 343
const tileSize = 82
const tilesY = 268
const tileLeft = (c: number, k: number) => cols[c] - 2 * tileSize - 18 + k * (tileSize + 12)
</script>

<template>
  <svg class="cnn-vs-vit" viewBox="0 0 1080 450" role="img" aria-label="Receptive fields: a CNN sees a local neighbourhood that grows with depth; a vision transformer relates all patches from the first layer on">
    <rect x="4" y="4" width="1072" height="442" rx="19" class="stage-bg" />
    <line x1="540" x2="540" y1="20" y2="430" class="divider" />

    <!-- ===================== CNN ===================== -->
    <g>
      <text :x="cols[0]" y="32" text-anchor="middle" class="col-title">CNN</text>
      <text :x="cols[0]" y="52" text-anchor="middle" class="col-sub">local field of view that grows with depth</text>
      <image :href="sentinel" :x="imgX(0)" :y="img.y" :width="img.size" :height="img.size" />
      <rect v-for="(rg, k) in rings" :key="`ring${k}`" :x="imgC(0).x - rg.s / 2" :y="imgC(0).y - rg.s / 2" :width="rg.s" :height="rg.s" class="ring" :style="{ stroke: rg.color }" />
      <rect :x="imgC(0).x - 3" :y="imgC(0).y - 3" width="6" height="6" class="out-pixel" />
      <g v-for="(rg, k) in rings" :key="`leg${k}`">
        <rect :x="imgX(0) + img.size + 22" :y="img.y + 10 + k * 24" width="14" height="14" class="ring" :style="{ stroke: rg.color }" />
        <text :x="imgX(0) + img.size + 44" :y="img.y + 22 + k * 24" class="legend">{{ rg.label }}</text>
      </g>
      <text :x="imgX(0) + img.size + 22" :y="img.y + 146" class="point">Distant pixels meet</text>
      <text :x="imgX(0) + img.size + 22" :y="img.y + 164" class="point">only in deep layers.</text>
    </g>

    <!-- ===================== Vision Transformer ===================== -->
    <g class="fade" :class="{ 'is-gone': step < 1 }">
      <text :x="cols[1]" y="32" text-anchor="middle" class="col-title">Vision Transformer</text>
      <text :x="cols[1]" y="52" text-anchor="middle" class="col-sub">global field of view from the first layer</text>
      <image :href="sentinel" :x="imgX(1)" :y="img.y" :width="img.size" :height="img.size" />
      <line v-for="k in [1, 2, 3]" :key="`gv${k}`" :x1="imgX(1) + k * ps" :x2="imgX(1) + k * ps" :y1="img.y" :y2="img.y + img.size" class="grid" />
      <line v-for="k in [1, 2, 3]" :key="`gh${k}`" :x1="imgX(1)" :x2="imgX(1) + img.size" :y1="img.y + k * ps" :y2="img.y + k * ps" class="grid" />
      <g v-for="r in [0, 1, 2, 3]" :key="`ar${r}`">
        <line v-for="k in [0, 1, 2, 3]" :key="k" :x1="patchC(1, query.r, query.c).x" :y1="patchC(1, query.r, query.c).y" :x2="patchC(1, r, k).x" :y2="patchC(1, r, k).y" class="attn-line" />
      </g>
      <rect :x="imgX(1) + query.c * ps" :y="img.y + query.r * ps" :width="ps" :height="ps" class="query-patch" />
      <circle v-for="k in 16" :key="`pc${k}`" :cx="patchC(1, Math.floor((k - 1) / 4), (k - 1) % 4).x" :cy="patchC(1, Math.floor((k - 1) / 4), (k - 1) % 4).y" r="3" class="patch-dot" />
      <rect :x="imgX(1) + img.size + 22" :y="img.y + 10" width="14" height="14" class="query-patch" />
      <text :x="imgX(1) + img.size + 44" :y="img.y + 22" class="legend">query patch</text>
      <line :x1="imgX(1) + img.size + 22" :x2="imgX(1) + img.size + 36" :y1="img.y + 41" :y2="img.y + 41" class="attn-line strong" />
      <text :x="imgX(1) + img.size + 44" :y="img.y + 46" class="legend">attends to all patches</text>
      <text :x="imgX(1) + img.size + 22" :y="img.y + 146" class="point">All patches interact</text>
      <text :x="imgX(1) + img.size + 22" :y="img.y + 164" class="point">from layer 1 on.</text>
    </g>

    <!-- ===================== measured effective receptive fields ===================== -->
    <g v-for="c in [0, 1]" :key="`erf${c}`" class="fade" :class="{ 'is-gone': c === 1 && step < 1 }">
      <g v-for="k in [0, 1, 2, 3]" :key="k">
        <text :x="tileLeft(c, k) + tileSize / 2" :y="tilesY - 6" text-anchor="middle" class="stage">Stage {{ k + 1 }}</text>
        <svg :x="tileLeft(c, k)" :y="tilesY" :width="tileSize" :height="tileSize" :viewBox="`${tileX[k]} ${tileRow[c]} ${tile} ${tile}`" preserveAspectRatio="none">
          <image :href="erf" width="2312" height="866" />
        </svg>
      </g>
      <text :x="cols[c]" :y="tilesY + tileSize + 16" text-anchor="middle" class="caption">
        effective receptive field · {{ c === 0 ? 'DeepLabv3+' : 'SegFormer' }}
      </text>
    </g>

    <!-- ===================== takeaways ===================== -->
    <g class="fade" :class="{ 'is-gone': step < 2 }">
      <rect :x="cols[0] - 236" y="382" width="472" height="50" rx="11" class="take-box cnn" />
      <text :x="cols[0]" y="402" text-anchor="middle" class="take-lead">Built-in assumption: locality</text>
      <text :x="cols[0]" y="421" text-anchor="middle" class="take-text">data-efficient, but context grows slowly with depth</text>
      <rect :x="cols[1] - 236" y="382" width="472" height="50" rx="11" class="take-box vit" />
      <text :x="cols[1]" y="402" text-anchor="middle" class="take-lead">Few built-in assumptions: global context</text>
      <text :x="cols[1]" y="421" text-anchor="middle" class="take-text">flexible, but needs more data or pre-training</text>
    </g>
  </svg>
</template>

<style scoped>
.cnn-vs-vit { display: block; width: calc(100% + 80px); margin: 0 -40px; height: auto; font-family: 'Exo 2', Arial, sans-serif; }
.stage-bg { fill: #f8fbfe; stroke: #c6d8e8; stroke-width: 1.3; }
.divider { stroke: #c6d8e8; stroke-width: 1.2; stroke-dasharray: 4 4; }
.col-title { fill: #123b65; font-size: 20px; font-weight: 800; }
.col-sub { fill: #52697d; font-size: 13.5px; font-style: italic; }
.ring { fill: none; stroke-width: 2.4; }
.out-pixel { fill: #fff; stroke: #12324f; stroke-width: 1.5; }
.legend { fill: #263c4f; font-size: 13px; }
.point { fill: #263c4f; font-size: 13.5px; }
.grid { stroke: #fff; stroke-width: 1.4; opacity: .9; }
.attn-line { stroke: #d16b25; stroke-width: 1.6; opacity: .85; }
.attn-line.strong { stroke-width: 2.4; }
.query-patch { fill: #ffead8; fill-opacity: .35; stroke: #d16b25; stroke-width: 2.6; }
.patch-dot { fill: #fff; stroke: #d16b25; stroke-width: 1.4; }
.stage { fill: #42596d; font-size: 11.5px; font-weight: 700; }
.caption { fill: #52697d; font-size: 11.5px; font-style: italic; }
.take-box { stroke-width: 1.4; }
.take-box.cnn { fill: #fff6e0; stroke: #e0a400; }
.take-box.vit { fill: #ffead8; stroke: #d16b25; }
.take-lead { fill: #123b65; font-size: 15px; font-weight: 700; }
.take-text { fill: #42596d; font-size: 13px; }
.fade { transition: opacity 600ms ease; }
.fade.is-gone { opacity: 0; pointer-events: none; }
</style>

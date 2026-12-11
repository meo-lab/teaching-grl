<!--
Seasonal Contrast (SeCo), reconstructed after the diagram in Mañas et al. (2021) / github.com/ServiceNow/seasonal-contrast,
with Sentinel-2 images southwest of Bonn instead of the paper's images.
A reference image gives the query q and three keys:
  k0 = T0(x): other season + artificial augmentation
  k1 = T1(x): other season only
  k2 = T2(x): artificial augmentation only (same date)
One shared encoder f, three projection heads h0, h1, h2 → three embedding subspaces:
  Z0: invariant to everything        → positives q, k0, k1, k2
  Z1: invariant to season only       → positives q, k1;  k0, k2 are negatives (artificially changed)
  Z2: invariant to augmentation only → positives q, k2;  k0, k1 are negatives (other season)
Other places are negatives in all three. Downstream, the features of f are used.
Images: Copernicus Sentinel-2 L2A true colour, 2.8 km southwest of Bonn (50.664 N, 6.997 E), 2024-07-20 (q),
2024-11-04 (k0, colour-jittered), 2025-04-28 (k1); other places: crops of the Bonn scene and the course patch.
-->
<script setup lang="ts">
import summer from '../../assets/ssl/seco/s2-2024-07-20.jpg'
import autumn from '../../assets/ssl/seco/s2-2024-11-04.jpg'
import spring from '../../assets/ssl/seco/s2-2025-04-28.jpg'
import other from '../../assets/architectures/image16.png'
import bonn from '../../assets/ssl/tile2vec/bonn-s2.jpg'

// artificial augmentation: colour jitter + crop/flip (rendered with a CSS filter / transform)
const AUG = 'hue-rotate(-28deg) saturate(1.7) contrast(1.15)'
const views = {
  q: { img: summer, aug: false, label: 'q', sub: 'Jul' },
  k0: { img: autumn, aug: true, label: 'k₀', sub: 'Nov + aug.' },
  k1: { img: spring, aug: false, label: 'k₁', sub: 'Apr' },
  k2: { img: summer, aug: true, label: 'k₂', sub: 'Jul + aug.' },
} as const
type V = keyof typeof views
const ROWS: V[] = ['q', 'k0', 'k1', 'k2']
const T = { q: '', k0: 'T₀', k1: 'T₁', k2: 'T₂' }
const RY = (i: number) => 14 + i * 74 // view rows
// other places (negatives in every subspace): crops of the Bonn scene + the course patch
const others = [
  { kind: 'bonn', x: 330, y: 150, s: 100 }, // city centre
  { kind: 'bonn', x: 450, y: 230, s: 100 }, // Rhine
  { kind: 'bonn', x: 300, y: 520, s: 100 }, // hospital campus in the forest
  { kind: 'patch' },
]
const Z = [
  { name: 'Z₀', pos: ['q', 'k0', 'k1', 'k2'] as V[], neg: [] as V[], lines: ['invariant to season', 'and augmentation'], pn: 'positives: q, k₀, k₁, k₂' },
  { name: 'Z₁', pos: ['q', 'k1'] as V[], neg: ['k0', 'k2'] as V[], lines: ['invariant to season,', 'sensitive to augmentation'], pn: 'positives: q, k₁ · negatives: k₀, k₂' },
  { name: 'Z₂', pos: ['q', 'k2'] as V[], neg: ['k0', 'k1'] as V[], lines: ['invariant to augmentation,', 'sensitive to season'], pn: 'positives: q, k₂ · negatives: k₀, k₁' },
]
const ZY = (z: number) => 6 + z * 104 // subspace boxes
const HY = (z: number) => ZY(z) + 44 // head centre
const S = 26 // thumbnail size in the subspace boxes
</script>

<template>
  <svg viewBox="0 0 780 318" class="seco" role="img" aria-label="SeCo: a query and three keys (other season with and without augmentation, augmentation only) pass a shared encoder and three projection heads; each embedding subspace has different positives and negatives">
    <defs>
      <marker id="seco-ar" markerUnits="userSpaceOnUse" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" class="mk" /></marker>
      <clipPath id="seco-c"><rect width="1" height="1" /></clipPath>
    </defs>

    <!-- input -->
    <image :href="summer" x="0" y="118" width="64" height="64" />
    <rect x="0" y="118" width="64" height="64" class="frame" />
    <text x="32" y="196" text-anchor="middle" class="sm">x (Jul 2024)</text>
    <path d="M64 150 H80" class="ln" />
    <path :d="`M80 ${RY(0) + 24} V${RY(3) + 24}`" class="ln" />

    <!-- query and keys -->
    <g v-for="(r, i) in ROWS" :key="r">
      <path :d="`M80 ${RY(i) + 24} H${T[r] ? 92 : 126}`" class="ln" :marker-end="T[r] ? '' : 'url(#seco-ar)'" />
      <g v-if="T[r]">
        <circle cx="104" :cy="RY(i) + 24" r="11" class="tcirc" />
        <text x="104" :y="RY(i) + 28" text-anchor="middle" class="tlab">{{ T[r] }}</text>
        <path :d="`M115 ${RY(i) + 24} H126`" class="ln" marker-end="url(#seco-ar)" />
      </g>
      <image :href="views[r].img" x="130" :y="RY(i)" width="48" height="48" :style="views[r].aug ? { filter: AUG } : {}" :transform="views[r].aug ? `translate(${2 * 130 + 48} 0) scale(-1 1)` : ''" />
      <rect x="130" :y="RY(i)" width="48" height="48" class="frame" />
      <text x="154" :y="RY(i) + 60" text-anchor="middle" class="var">{{ views[r].label }} <tspan class="sm">{{ views[r].sub }}</tspan></text>
      <path :d="`M180 ${RY(i) + 24} H196`" class="ln" marker-end="url(#seco-ar)" />
      <path :d="`M198 ${RY(i) + 6} L238 ${RY(i) + 14} L238 ${RY(i) + 34} L198 ${RY(i) + 42} Z`" class="enc" />
      <text x="218" :y="RY(i) + 28" text-anchor="middle" class="flab">f</text>
    </g>
    <path v-for="i in 3" :key="`sw${i}`" :d="`M218 ${RY(i - 1) + 40} V${RY(i) + 8}`" class="shared" />

    <!-- encoder outputs → heads (every view goes to every head; the query is highlighted) -->
    <g v-for="(r, i) in ROWS" :key="`l${r}`">
      <path v-for="z in 3" :key="z" :d="`M238 ${RY(i) + 24} L376 ${HY(z - 1)}`" :class="r === 'q' ? 'ln q-ln' : 'ln grey'" :marker-end="r === 'q' ? 'url(#seco-ar)' : ''" />
    </g>

    <!-- heads and subspaces -->
    <g v-for="(z, zi) in Z" :key="z.name">
      <path :d="`M378 ${HY(zi) - 20} L404 ${HY(zi) - 12} L404 ${HY(zi) + 12} L378 ${HY(zi) + 20} Z`" class="head" />
      <text x="391" :y="HY(zi) + 4" text-anchor="middle" class="hlab">h<tspan class="sub" dy="2">{{ zi }}</tspan></text>
      <path :d="`M404 ${HY(zi)} H418`" class="ln" marker-end="url(#seco-ar)" />
      <rect x="420" :y="ZY(zi)" width="358" height="88" rx="10" class="zbox" />
      <text x="766" :y="ZY(zi) + 16" text-anchor="end" class="zname">{{ z.name }}</text>
      <text v-for="(l, li) in z.lines" :key="li" x="604" :y="ZY(zi) + 36 + li * 15" class="note-b">{{ l }}</text>
      <text x="604" :y="ZY(zi) + 72" class="note">{{ z.pn }}</text>
      <!-- positives -->
      <rect x="428" :y="ZY(zi) + 8" :width="z.pos.length > 2 ? 2 * (S + 4) + 8 : S + 12" :height="2 * (S + 4) + 6" rx="6" class="posbox" />
      <g v-for="(v, j) in z.pos" :key="`p${v}`">
        <image :href="views[v].img" :x="434 + (z.pos.length > 2 ? (j % 2) * (S + 4) : 0)" :y="ZY(zi) + 14 + (z.pos.length > 2 ? Math.floor(j / 2) : j) * (S + 4)" :width="S" :height="S" :style="views[v].aug ? { filter: AUG } : {}" />
      </g>
      <!-- negatives: changed views of the same place (Z1, Z2) + other places -->
      <rect :x="z.pos.length > 2 ? 506 : 476" :y="ZY(zi) + 8" :width="z.pos.length > 2 ? 2 * (S + 4) + 8 : 3 * (S + 4) + 8" :height="2 * (S + 4) + 6" rx="6" class="negbox" />
      <g v-for="(v, j) in z.neg" :key="`n${v}`">
        <image :href="views[v].img" x="482" :y="ZY(zi) + 14 + j * (S + 4)" :width="S" :height="S" :style="views[v].aug ? { filter: AUG } : {}" />
      </g>
      <g v-for="(o, j) in others" :key="`o${j}`">
        <svg v-if="o.kind === 'bonn'" :x="(z.pos.length > 2 ? 512 : 512) + (j % 2) * (S + 4)" :y="ZY(zi) + 14 + Math.floor(j / 2) * (S + 4)" :width="S" :height="S" :viewBox="`${o.x} ${o.y} ${o.s} ${o.s}`"><image :href="bonn" width="640" height="640" /></svg>
        <image v-else :href="other" :x="512 + (j % 2) * (S + 4)" :y="ZY(zi) + 14 + Math.floor(j / 2) * (S + 4)" :width="S" :height="S" preserveAspectRatio="xMidYMid slice" />
      </g>
    </g>

    <!-- legend -->
    <g transform="translate(0 262)">
      <line x1="0" x2="16" y1="6" y2="6" class="shared" /><text x="22" y="9" class="sm">shared weights</text>
      <line x1="0" x2="16" y1="22" y2="22" class="lg-pos" /><text x="22" y="25" class="sm">positives</text>
      <line x1="0" x2="16" y1="38" y2="38" class="lg-neg" /><text x="22" y="41" class="sm">negatives</text>
    </g>
  </svg>
</template>

<style scoped>
.seco { width: 100%; height: auto; display: block; font-family: 'Exo 2', Arial, sans-serif; }
.mk { fill: #1f2328; }
.ln { fill: none; stroke: #1f2328; stroke-width: 1.3; }
.ln.grey { stroke: #c8ccd0; stroke-width: 1; }
.ln.q-ln { stroke-width: 1.5; }
.frame { fill: none; stroke: #8a96a3; stroke-width: .8; }
.tcirc { fill: #f4f5f6; stroke: #5f6b77; stroke-width: 1.4; }
.tlab { font-size: 10px; fill: #1f2328; }
.var { font: italic 11px Georgia, serif; fill: #1f2328; }
.sm { font-size: 8.5px; fill: #52697d; font-style: normal; font-family: 'Exo 2', Arial, sans-serif; }
.enc { fill: #dce8f7; stroke: #6c8ebf; stroke-width: 1.4; }
.flab { font: 13px Georgia, serif; fill: #1f2328; }
.shared { stroke: #e8892b; stroke-width: 2; stroke-dasharray: 3 3; }
.head { fill: #e6dbf0; stroke: #8f79b8; stroke-width: 1.4; }
.hlab { font: 12px Georgia, serif; fill: #1f2328; }
.sub { font-size: 8px; }
.zbox { fill: #ececec; }
.zname { font: 13px Georgia, serif; fill: #1f2328; }
.note { font-size: 9.5px; fill: #42596d; }
.note-b { font-size: 12px; font-weight: 700; fill: #123b65; }
.posbox { fill: none; stroke: #8fcf6f; stroke-width: 2.2; }
.negbox { fill: none; stroke: #e39a9a; stroke-width: 2.2; }
.lg-pos { stroke: #8fcf6f; stroke-width: 3; }
.lg-neg { stroke: #d46a6a; stroke-width: 3; }
</style>

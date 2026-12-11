<script setup lang="ts">
// SimCLR framework (after Chen et al. 2020, Fig. 2), redrawn with a Sentinel-2 patch,
// and an augmentation gallery: which augmentations make sense for Earth observation?
import sentinel from '../../assets/architectures/image16.png'

const DX = 26 // horizontal shift of everything right of the input image
// other views in the batch (negatives) inside the embedding-space circle
const negs = [[462, 86], [538, 90], [546, 140], [470, 158], [516, 166]]

const views = [
  { y: 22, crop: '40 30 230 230', filter: 'saturate(1.6) hue-rotate(-12deg)', name: 'x̃ᵢ', z: 'zᵢ', h: 'hᵢ' },
  { y: 142, crop: '150 140 210 210', filter: 'grayscale(0.85) contrast(1.15)', name: 'x̃ⱼ', z: 'zⱼ', h: 'hⱼ' },
]
const gallery = [
  { name: 'original', style: {}, ok: true },
  { name: 'random crop', style: { transform: 'scale(1.9)', transformOrigin: '30% 70%' }, ok: true },
  { name: 'flip / rotate 90°', style: { transform: 'rotate(90deg) scaleX(-1)' }, ok: true },
  { name: 'colour jitter', style: { filter: 'hue-rotate(70deg) saturate(1.8)' }, ok: false, note: 'changes the spectral signal' },
  { name: 'grayscale', style: { filter: 'grayscale(1)' }, ok: false, note: 'drops spectral bands' },
  { name: 'blur', style: { filter: 'blur(2px)' }, ok: true },
]
</script>

<template>
  <div class="simclr">
    <svg viewBox="0 0 572 255" class="frame" role="img" aria-label="SimCLR: two augmented views of one image pass through a shared encoder and projection head; their embeddings are pulled together">
      <defs>
        <marker id="sc-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#193b5b" /></marker>
        <marker id="sc-arrow-r" markerUnits="userSpaceOnUse" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="#c93635" /></marker>
      </defs>
      <!-- input -->
      <image :href="sentinel" x="0" y="92" width="72" height="72" />
      <text x="36" y="182" text-anchor="middle" class="var">x</text>
      <g v-for="(v, i) in views" :key="i">
        <path :d="`M74 128 C 100 128, 96 ${v.y + 36}, 118 ${v.y + 36} H${108 + DX}`" class="flow" marker-end="url(#sc-arrow)" />
        <text x="104" :y="i === 0 ? 50 : 214" text-anchor="middle" class="t">{{ i === 0 ? 't ~ 𝒯' : "t′ ~ 𝒯" }}</text>
        <svg x="138" :y="v.y" width="72" height="72" :viewBox="v.crop"><image :href="sentinel" width="389" height="389" :style="{ filter: v.filter }" /></svg>
        <text x="174" :y="v.y + 88" text-anchor="middle" class="var">{{ v.name }}</text>
        <path :d="`M${188 + DX} ${v.y + 36} H${206 + DX}`" class="flow" marker-end="url(#sc-arrow)" />
        <path :d="`M${210 + DX} ${v.y + 10} L${250 + DX} ${v.y + 22} L${250 + DX} ${v.y + 50} L${210 + DX} ${v.y + 62} Z`" class="enc" />
        <text x="256" :y="v.y + 40" text-anchor="middle" class="blk">f(·)</text>
        <path :d="`M${252 + DX} ${v.y + 36} H${270 + DX}`" class="flow" marker-end="url(#sc-arrow)" />
        <text x="311" :y="v.y + 40" text-anchor="middle" class="var">{{ v.h }}</text>
        <path :d="`M${298 + DX} ${v.y + 36} H${316 + DX}`" class="flow" marker-end="url(#sc-arrow)" />
        <rect x="346" :y="v.y + 20" width="40" height="32" rx="6" class="proj" />
        <text x="366" :y="v.y + 41" text-anchor="middle" class="blk">g(·)</text>
        <path :d="`M${362 + DX} ${v.y + 36} H${380 + DX}`" class="flow" marker-end="url(#sc-arrow)" />
        <text x="420" :y="v.y + 40" text-anchor="middle" class="var">{{ v.z }}</text>
      </g>
      <!-- embedding space: the positive pair is pulled together, all other views in the batch are pushed away -->
      <circle cx="506" cy="122" r="58" class="space" />
      <path d="M430 60 L489 109" class="link" />
      <path d="M430 176 L503 125" class="link" />
      <ellipse cx="496" cy="117" rx="17" ry="13" class="pull" />
      <path v-for="(n, k) in negs" :key="`a${k}`" :d="`M${496 + 0.35 * (n[0] - 496)} ${117 + 0.35 * (n[1] - 117)} L${n[0] - 0.22 * (n[0] - 496)} ${n[1] - 0.22 * (n[1] - 117)}`" class="push" marker-end="url(#sc-arrow-r)" />
      <circle cx="490" cy="112" r="5.5" class="dot pos" />
      <circle cx="502" cy="122" r="5.5" class="dot pos" />
      <circle v-for="(n, k) in negs" :key="`n${k}`" :cx="n[0]" :cy="n[1]" r="5" class="dot neg" />
      <text x="506" y="56" text-anchor="middle" class="agree-t">maximize agreement</text>
      <text x="506" y="194" text-anchor="middle" class="push-t">minimize agreement</text>
      <text x="506" y="206" text-anchor="middle" class="push-s">with all 2N − 2 views of the</text>
      <text x="506" y="217" text-anchor="middle" class="push-s">other images in the batch</text>
      <text x="256" y="135" text-anchor="middle" class="shared">shared weights</text>
      <text x="256" y="250" text-anchor="middle" class="foot">encoder f gives the representation h · projection head g is only used for the loss</text>
    </svg>
    <div class="gallery">
      <div class="g-title">Augmentations define the invariances</div>
      <div class="g-grid">
        <div v-for="g in gallery" :key="g.name" class="g-item">
          <div class="g-img"><img :src="sentinel" :style="g.style" alt=""></div>
          <div class="g-name">{{ g.name }} <span :class="g.ok ? 'ok' : 'warn'">{{ g.ok ? '✓' : '?' }}</span></div>
          <div v-if="g.note" class="g-note">{{ g.note }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.simclr { display: grid; grid-template-columns: 1.75fr 1fr; gap: 14px; align-items: center; font-family: 'Exo 2', Arial, sans-serif; }
.frame { width: 100%; height: auto; }
.flow { fill: none; stroke: #193b5b; stroke-width: 1.5; }
.var { fill: #263c4f; font: italic 13px Georgia, serif; }
.t { fill: #52697d; font-size: 10px; font-style: italic; }
.enc { fill: #ffead8; stroke: #d16b25; stroke-width: 1.5; }
.proj { fill: #e3daf7; stroke: #8f79b8; stroke-width: 1.5; }
.blk { fill: #263c4f; font: italic 12px Georgia, serif; }
.agree-s, .push-s { fill: #52697d; font-size: 9px; font-style: italic; }
.agree-s .sub { font-size: 7px; }
.push-t { fill: #c93635; font-size: 11px; font-weight: 700; }
.space { fill: #f4f7fa; stroke: #9fb6cc; stroke-width: 1.2; }
.link { fill: none; stroke: #9fb6cc; stroke-width: 1; stroke-dasharray: 2 2; }
.pull { fill: rgba(47, 138, 74, 0.1); stroke: #2f8a4a; stroke-width: 1.4; stroke-dasharray: 3 2; }
.push { fill: none; stroke: #c93635; stroke-width: 1.3; stroke-dasharray: 3 2; }
.dot { stroke: #fff; stroke-width: 1.3; }
.dot.pos { fill: #2f8a4a; }
.dot.neg { fill: #c93635; }
.agree-t { fill: #2f8a4a; font-size: 11px; font-weight: 700; }
.shared { fill: #9b4200; font-size: 9.5px; font-style: italic; }
.foot { fill: #52697d; font-size: 9.5px; font-style: italic; }
.gallery { display: flex; flex-direction: column; gap: 6px; }
.g-title { font-size: 13px; font-weight: 700; color: #123b65; }
.g-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.g-item { display: flex; flex-direction: column; align-items: center; gap: 2px; }
.g-img { width: 70px; height: 70px; overflow: hidden; border-radius: 4px; }
.g-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
.g-name { font-size: 10.5px; color: #263c4f; text-align: center; }
.g-note { font-size: 9px; color: #b3302f; font-style: italic; text-align: center; line-height: 1.1; }
.ok { color: #2f8a4a; font-weight: 800; }
.warn { color: #c93635; font-weight: 800; }
</style>

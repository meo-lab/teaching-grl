<!--
PCA on Sentinel-2 as a linear autoencoder (per pixel): 13 bands → k principal components → 13 bands.
Encoder = principal component transform (PCT), z = Wᵀ(x − μ); decoder = inverse PCT, x̂ = W z + μ.
Clicks: 0 → k = 2 (93 %), 1 → k = 3 (96 %), 2 → k = 6 (99 % explained variance).
Images (true-colour composites of the original and reconstructed bands) from the earlier
"Principal components densify information" slides.
-->
<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import imgOrig from '../../assets/ssl/pca/s2-original.png'
import img2 from '../../assets/ssl/pca/s2-pca-2pc.png'
import img3 from '../../assets/ssl/pca/s2-pca-3pc.png'
import img6 from '../../assets/ssl/pca/s2-pca-6pc.png'

const { $clicks } = useSlideContext()
const STEPS = [
  { k: 2, ev: 93, img: img2 },
  { k: 3, ev: 96, img: img3 },
  { k: 6, ev: 99, img: img6 },
]
const s = computed(() => STEPS[Math.min($clicks.value, STEPS.length - 1)])

const BANDS = ['1', '2', '3', '4', '5', '6', '7', '8', '8A', '9', '10', '11', '12']
const BH = 17 // band chip pitch
const B0 = 50 // first band chip y
const MID = B0 + (BANDS.length * BH) / 2
const pcY = (i: number, k: number) => MID - (k * 22) / 2 + i * 22
</script>

<template>
  <svg class="pcae" viewBox="0 0 900 330" role="img"
    :aria-label="`PCA as a linear autoencoder: 13 Sentinel-2 bands compressed to ${s.k} principal components and reconstructed with ${s.ev} percent explained variance`">
    <!-- original image -->
    <image :href="imgOrig" x="0" y="45" width="225" height="225" />
    <text x="112" y="30" class="hd" text-anchor="middle">Original x</text>

    <!-- input bands -->
    <g v-for="(b, i) in BANDS" :key="`i${b}`">
      <rect x="240" :y="B0 + i * BH" width="26" height="14" rx="3" class="band" />
      <text x="253" :y="B0 + i * BH + 10.5" class="bt" text-anchor="middle">{{ b }}</text>
    </g>
    <text x="253" y="30" class="sm" text-anchor="middle">13 bands</text>

    <!-- encoder -->
    <polygon :points="`285,${MID - 85} 375,${MID - 40} 375,${MID + 40} 285,${MID + 85}`" class="trap" />
    <text x="330" :y="MID - 2" class="tt" text-anchor="middle">PCT</text>
    <text x="330" :y="MID + 18" class="sm" text-anchor="middle">Wᵀ(x − μ)</text>

    <!-- latent principal components -->
    <g v-for="i in s.k" :key="`pc${i}-${s.k}`">
      <rect x="390" :y="pcY(i - 1, s.k)" width="40" height="18" rx="4" class="pc" />
      <text x="410" :y="pcY(i - 1, s.k) + 13" class="pct" text-anchor="middle">PC{{ i }}</text>
    </g>
    <text x="410" y="30" class="hd bnc" text-anchor="middle">z</text>
    <text x="410" :y="MID + 120" class="bn" text-anchor="middle">k = {{ s.k }}</text>

    <!-- decoder -->
    <polygon :points="`445,${MID - 40} 535,${MID - 85} 535,${MID + 85} 445,${MID + 40}`" class="trap" />
    <text x="490" :y="MID - 16" class="tt" text-anchor="middle">inverse</text>
    <text x="490" :y="MID + 1" class="tt" text-anchor="middle">PCT</text>
    <text x="490" :y="MID + 21" class="sm" text-anchor="middle">W z + μ</text>

    <!-- output bands -->
    <g v-for="(b, i) in BANDS" :key="`o${b}`">
      <rect x="554" :y="B0 + i * BH" width="26" height="14" rx="3" class="band" />
      <text x="567" :y="B0 + i * BH + 10.5" class="bt" text-anchor="middle">{{ b }}</text>
    </g>
    <text x="567" y="30" class="sm" text-anchor="middle">13 bands</text>

    <!-- reconstruction -->
    <image :href="s.img" x="595" y="45" width="225" height="225" />
    <text x="707" y="30" class="hd" text-anchor="middle">Reconstruction x̂</text>

    <!-- explained variance bar -->
    <g transform="translate(240 300)">
      <rect x="0" y="0" width="340" height="14" rx="3" class="bar0" />
      <rect x="0" y="0" :width="3.4 * s.ev" height="14" rx="3" class="bar1" />
      <text x="350" y="12" class="ev">{{ s.ev }}% explained variance</text>
    </g>
  </svg>
</template>

<style scoped>
.pcae { width: 100%; height: auto; font-family: inherit; }
.band { fill: #6b7075; }
.bt { font-size: 9px; fill: #fff; font-weight: 600; }
.trap { fill: #dbe8f4; stroke: #4f7cac; stroke-width: 2; }
.tt { font-size: 14px; fill: #00457c; font-weight: 700; }
.sm { font-size: 11.5px; fill: #4b5563; }
.hd { font-size: 15px; fill: #1f2328; font-weight: 600; }
.pc { fill: #d9a854; transition: all .3s; }
.pct { font-size: 10px; fill: #3d2c08; font-weight: 700; }
.bn, .bnc { fill: #a87a22; font-weight: 700; }
.bn { font-size: 14px; }
.bar0 { fill: #e4e7ea; }
.bar1 { fill: #4f7cac; transition: width .4s; }
.ev { font-size: 14px; fill: #00457c; font-weight: 700; }
</style>

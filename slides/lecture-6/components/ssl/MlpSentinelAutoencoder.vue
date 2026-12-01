<!--
Same per-pixel setting as PcaSentinelAutoencoder, but PCT / inverse PCT are replaced by small MLPs:
13 bands → hidden (ReLU) → z (k = 3) → hidden (ReLU) → 13 bands.
The right image is the training target – the input itself; the loss compares the 13 output bands with it.
(No trained reconstruction is shown: the image is the original composite, used as target.)
-->
<script setup lang="ts">
import imgOrig from '../../assets/ssl/pca/s2-original.png'

const BANDS = ['1', '2', '3', '4', '5', '6', '7', '8', '8A', '9', '10', '11', '12']
const BH = 17
const B0 = 50
const MID = B0 + (BANDS.length * BH) / 2 - 1.5
const bandY = (i: number) => B0 + i * BH + 7
const H = 8 // hidden units drawn
const hidY = (i: number) => MID - ((H - 1) * 24) / 2 + i * 24
const K = 3
const zY = (i: number) => MID - (K * 24) / 2 + i * 24 + 9 // centre of chip i

// x positions
const XIN = 266, XH1 = 325, XZ0 = 390, XZ1 = 430, XH2 = 495, XOUT = 554
</script>

<template>
  <svg class="mlpae" viewBox="0 0 900 300" role="img"
    aria-label="Neural autoencoder: 13 Sentinel-2 bands pass through a nonlinear encoder network to a 3-dimensional code z and through a decoder network back to 13 bands; the target is the input itself">
    <!-- input image -->
    <image :href="imgOrig" x="0" y="45" width="225" height="225" />
    <text x="112" y="30" class="hd" text-anchor="middle">Input x</text>

    <!-- edges -->
    <g class="edge">
      <template v-for="i in BANDS.length" :key="`e1${i}`">
        <line v-for="j in H" :key="`e1${i}-${j}`" :x1="XIN" :y1="bandY(i - 1)" :x2="XH1" :y2="hidY(j - 1)" />
      </template>
      <template v-for="j in H" :key="`e2${j}`">
        <line v-for="k in K" :key="`e2${j}-${k}`" :x1="XH1" :y1="hidY(j - 1)" :x2="XZ0" :y2="zY(k - 1)" />
        <line v-for="k in K" :key="`e3${j}-${k}`" :x1="XZ1" :y1="zY(k - 1)" :x2="XH2" :y2="hidY(j - 1)" />
      </template>
      <template v-for="i in BANDS.length" :key="`e4${i}`">
        <line v-for="j in H" :key="`e4${i}-${j}`" :x1="XH2" :y1="hidY(j - 1)" :x2="XOUT" :y2="bandY(i - 1)" />
      </template>
    </g>

    <!-- input bands -->
    <g v-for="(b, i) in BANDS" :key="`i${b}`">
      <rect x="240" :y="B0 + i * BH" width="26" height="14" rx="3" class="band" />
      <text x="253" :y="B0 + i * BH + 10.5" class="bt" text-anchor="middle">{{ b }}</text>
    </g>
    <text x="253" y="30" class="sm" text-anchor="middle">13 bands</text>

    <!-- hidden layers (ReLU) -->
    <circle v-for="j in H" :key="`h1${j}`" :cx="XH1" :cy="hidY(j - 1)" r="7.5" class="node" />
    <circle v-for="j in H" :key="`h2${j}`" :cx="XH2" :cy="hidY(j - 1)" r="7.5" class="node" />

    <!-- code z -->
    <g v-for="k in K" :key="`z${k}`">
      <rect :x="XZ0" :y="zY(k - 1) - 9" width="40" height="18" rx="4" class="z" />
      <text x="410" :y="zY(k - 1) + 4" class="zt" text-anchor="middle">z{{ k }}</text>
    </g>
    <text x="410" y="30" class="hd bnc" text-anchor="middle">z</text>

    <!-- output bands -->
    <g v-for="(b, i) in BANDS" :key="`o${b}`">
      <rect :x="XOUT" :y="B0 + i * BH" width="26" height="14" rx="3" class="band out" />
      <text x="567" :y="B0 + i * BH + 10.5" class="bt" text-anchor="middle">{{ b }}</text>
    </g>
    <text x="567" y="30" class="sm" text-anchor="middle">x̂ (13 bands)</text>

    <!-- loss to target -->
    <text x="588" :y="MID + 5" class="loss" text-anchor="start">≈</text>
    <image :href="imgOrig" x="610" y="45" width="225" height="225" />
    <text x="722" y="30" class="hd" text-anchor="middle">Target: x itself</text>

    <!-- block labels -->
    <text x="295" y="292" class="lbl" text-anchor="middle">Encoder f<tspan class="sub" dy="4">θ</tspan></text>
    <text x="410" y="292" class="lbl bnc" text-anchor="middle">k = 3</text>
    <text x="525" y="292" class="lbl" text-anchor="middle">Decoder g<tspan class="sub" dy="4">φ</tspan></text>
    <text x="325" :y="hidY(H - 1) + 26" class="sm" text-anchor="middle">ReLU</text>
    <text x="495" :y="hidY(H - 1) + 26" class="sm" text-anchor="middle">ReLU</text>
  </svg>
</template>

<style scoped>
.mlpae { width: 100%; height: auto; font-family: inherit; }
.edge line { stroke: #4f7cac; stroke-opacity: .16; stroke-width: 1; }
.band { fill: #6b7075; }
.band.out { fill: #4f7cac; }
.bt { font-size: 9px; fill: #fff; font-weight: 600; }
.node { fill: #dbe8f4; stroke: #4f7cac; stroke-width: 1.8; }
.z { fill: #d9a854; }
.zt { font-size: 11px; fill: #3d2c08; font-weight: 700; }
.hd { font-size: 15px; fill: #1f2328; font-weight: 600; }
.sm { font-size: 11.5px; fill: #4b5563; }
.lbl { font-size: 15px; fill: #1f2328; font-weight: 600; }
.sub { font-size: 10px; }
.bnc { fill: #a87a22; font-weight: 700; }
.loss { font-size: 22px; fill: #b0413e; font-weight: 700; }
</style>

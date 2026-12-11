<script setup lang="ts">
// Schematic of the data-scaling result of Dosovitskiy et al. (2020, ViT paper, Fig. 3):
// with little pre-training data, CNNs (ResNets, strong inductive bias) are better;
// with very large pre-training data, Vision Transformers (weak inductive bias) overtake them.
// The curves are schematic (shape of the result), not the reported numbers.
const W = 300
const H = 150
const L = 40
const R = W - 12
const T = 14
const B = H - 30
const x = (i: number) => L + (i / 2) * (R - L) // 0: ImageNet-1k, 1: ImageNet-21k, 2: JFT-300M
const y = (v: number) => B - v * (B - T) // v in [0, 1]
const cnn = [0.52, 0.72, 0.8]
const vit = [0.36, 0.7, 0.92]
const path = (v: number[]) => v.map((val, i) => `${i ? 'L' : 'M'}${x(i)} ${y(val)}`).join(' ')
const ticks = ['1M', '14M', '300M']
</script>

<template>
  <svg class="data-bias" :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="Schematic: with little training data CNNs perform better than vision transformers; with much more data vision transformers overtake CNNs">
    <line :x1="L" :x2="L" :y1="T - 4" :y2="B" class="axis" />
    <line :x1="L" :x2="R" :y1="B" :y2="B" class="axis" />
    <text :x="L - 8" :y="(T + B) / 2" text-anchor="middle" class="axis-label" :transform="`rotate(-90 ${L - 8} ${(T + B) / 2})`">accuracy</text>
    <text v-for="(t, i) in ticks" :key="t" :x="x(i)" :y="B + 13" text-anchor="middle" class="tick">{{ t }}</text>
    <text :x="(L + R) / 2" :y="H - 3" text-anchor="middle" class="axis-label">pre-training images</text>
    <path :d="path(cnn)" class="line cnn" />
    <path :d="path(vit)" class="line vit" />
    <circle v-for="(v, i) in cnn" :key="`c${i}`" :cx="x(i)" :cy="y(v)" r="3.2" class="dot cnn" />
    <circle v-for="(v, i) in vit" :key="`v${i}`" :cx="x(i)" :cy="y(v)" r="3.2" class="dot vit" />
    <text :x="x(2) - 6" :y="y(cnn[2]) + 16" text-anchor="end" class="lab cnn-t">CNN (ResNet)</text>
    <text :x="x(2) - 8" :y="y(vit[2]) - 6" text-anchor="end" class="lab vit-t">Vision Transformer</text>
    <text :x="L + 6" :y="T + 2" class="note">schematic</text>
  </svg>
</template>

<style scoped>
.data-bias { display: block; width: 100%; height: auto; font-family: 'Exo 2', Arial, sans-serif; overflow: visible; }
.axis { stroke: #5d7183; stroke-width: 1.2; }
.axis-label { fill: #52697d; font-size: 10px; font-style: italic; }
.tick { fill: #52697d; font-size: 9.5px; }
.line { fill: none; stroke-width: 2.6; stroke-linecap: round; stroke-linejoin: round; }
.line.cnn, .dot.cnn { stroke: #e0a400; }
.line.vit, .dot.vit { stroke: #c93635; }
.dot { fill: #fff; stroke-width: 2; }
.lab { font-size: 10.5px; font-weight: 700; }
.cnn-t { fill: #a97800; }
.vit-t { fill: #b3302f; }
.note { fill: #8a9aaa; font-size: 9px; font-style: italic; }
</style>

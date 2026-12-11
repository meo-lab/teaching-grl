<!--
Autoencoder: input → encoder f_θ → latent z (bottleneck) → decoder g_φ → reconstruction.
:masked="true" draws the masked-autoencoder variant: most input cells are hidden (grey), the output is the full image,
and the reconstructed (previously masked) cells are outlined – the loss is computed on those cells.
The 6 × 6 "image" is a fixed, synthetic pattern of land-cover-like colours.
-->
<script setup lang="ts">
withDefaults(defineProps<{ masked?: boolean }>(), { masked: false })

const PAL = ['#7fa07f', '#a9bb8b', '#55776a', '#d6cda4']
// deterministic 6×6 pattern with some spatial coherence (2×1 blocks)
const cells = Array.from({ length: 36 }, (_, i) => {
  const r = Math.floor(i / 6)
  const c = i % 6
  return PAL[(Math.floor(c / 2) * 3 + r * 2 + ((r * c) % 3)) % 4]
})
// ~70 % masked, fixed
const visible = new Set([0, 5, 7, 10, 14, 15, 21, 25, 28, 30, 35])
const S = 18
</script>

<template>
  <svg class="ae" viewBox="0 0 640 215" role="img" :aria-label="masked ? 'Masked autoencoder' : 'Autoencoder'">
    <!-- input -->
    <g transform="translate(15 50)">
      <rect v-for="(col, i) in cells" :key="i" :x="(i % 6) * S" :y="Math.floor(i / 6) * S" :width="S" :height="S"
        :style="{ fill: masked && !visible.has(i) ? '#e4e7ea' : col, stroke: '#fff', strokeWidth: 1 }" />
    </g>
    <line x1="123" y1="104" x2="160" y2="104" class="ln" />

    <!-- encoder -->
    <polygon points="160,30 260,72 260,136 160,178" class="trap" />
    <line x1="260" y1="104" x2="290" y2="104" class="ln" />

    <!-- latent -->
    <text x="310" y="54" class="bn" text-anchor="middle">bottleneck</text>
    <rect v-for="k in 4" :key="k" x="290" :y="66 + (k - 1) * 19" width="40" height="14" rx="3" style="fill:#d9a854" />
    <line x1="330" y1="104" x2="360" y2="104" class="ln" />

    <!-- decoder -->
    <polygon points="360,72 460,30 460,178 360,136" class="trap" />
    <line x1="460" y1="104" x2="497" y2="104" class="ln" />

    <!-- output -->
    <g transform="translate(497 50)">
      <rect v-for="(col, i) in cells" :key="i" :x="(i % 6) * S" :y="Math.floor(i / 6) * S" :width="S" :height="S"
        :style="{ fill: col, stroke: '#fff', strokeWidth: 1 }" />
      <template v-if="masked">
        <rect v-for="i in [...Array(36).keys()].filter(j => !visible.has(j))" :key="`o${i}`" :x="(i % 6) * S + 1.5" :y="Math.floor(i / 6) * S + 1.5" :width="S - 3" :height="S - 3"
          style="fill:none;stroke:#b0413e;stroke-width:1.2" />
      </template>
    </g>

    <text x="69" y="205" class="lbl" text-anchor="middle">{{ masked ? 'Masked input' : 'Input x' }}</text>
    <text x="210" y="205" class="lbl" text-anchor="middle">Encoder f<tspan class="sub" dy="4">θ</tspan></text>
    <text x="310" y="205" class="lbl" text-anchor="middle">z</text>
    <text x="410" y="205" class="lbl" text-anchor="middle">Decoder g<tspan class="sub" dy="4">φ</tspan></text>
    <text x="551" y="205" class="lbl" text-anchor="middle">{{ masked ? 'Reconstruction' : 'Output x̂' }}</text>
  </svg>
</template>

<style scoped>
.ae { width: 100%; height: auto; font-family: inherit; }
.ln { stroke: #80868b; stroke-width: 3; }
.trap { fill: #dbe8f4; stroke: #4f7cac; stroke-width: 2; }
.bn { font-size: 13px; fill: #a87a22; font-weight: 600; }
.lbl { font-size: 16px; fill: #1f2328; font-weight: 600; }
.sub { font-size: 11px; }
</style>

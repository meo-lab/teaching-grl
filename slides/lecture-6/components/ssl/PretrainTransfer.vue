<!--
Two-stage paradigm. Stage 1: lots of unlabeled data → encoder → self-supervised objective.
Stage 2: few labeled samples → the pre-trained encoder → several geospatial downstream tasks.
Learn general structure once, reuse it for many specific tasks.
-->
<script setup lang="ts">
const PAL = ['#8fae8f', '#cfc29a', '#7b9cc0', '#b3c2b3']
const tasks = ['Crop mapping', 'Tree detection', 'Yield prediction']
</script>

<template>
  <svg class="pt" viewBox="0 0 640 390" role="img" aria-label="Self-supervised pre-training and downstream adaptation">
    <text x="10" y="22" class="stage">Stage 1 — learn representations</text>
    <g transform="translate(30 42)">
      <rect v-for="i in 24" :key="i" :x="((i - 1) % 6) * 28" :y="Math.floor((i - 1) / 6) * 28" width="22" height="22" rx="3" :style="{ fill: PAL[(i * 5 + Math.floor((i - 1) / 6)) % 4] }" />
    </g>
    <text x="110" y="172" class="lbl" text-anchor="middle">Lots of data, no labels</text>
    <line x1="200" y1="96" x2="240" y2="96" class="ln" />
    <polygon points="240,40 380,72 380,120 240,152" class="trap" />
    <text x="305" y="101" class="enc" text-anchor="middle">Encoder</text>
    <line x1="380" y1="96" x2="425" y2="96" class="ln" />
    <rect x="425" y="66" width="200" height="60" rx="12" style="fill:#eee6f6;stroke:#8e6cbf;stroke-width:2" />
    <text x="525" y="92" class="obj" text-anchor="middle">Self-supervised</text>
    <text x="525" y="114" class="obj" text-anchor="middle">objective</text>

    <line x1="10" y1="200" x2="630" y2="200" style="stroke:#d5d9dd;stroke-width:1.5" />

    <text x="10" y="228" class="stage">Stage 2 — adapt representations</text>
    <rect x="45" y="255" width="50" height="50" rx="5" style="fill:#8fae8f" />
    <rect x="72" y="282" width="50" height="50" rx="5" style="fill:#7b9cc0" />
    <text x="85" y="362" class="lbl" text-anchor="middle">Few labeled samples</text>
    <line x1="130" y1="300" x2="185" y2="300" class="ln" />
    <polygon points="185,245 335,272 335,328 185,355" class="trap" />
    <text x="258" y="296" class="enc2" text-anchor="middle">Pre-trained</text>
    <text x="258" y="316" class="enc2" text-anchor="middle">encoder</text>
    <line x1="335" y1="300" x2="385" y2="300" class="ln" />
    <path d="M385 255 V345" class="ln" />
    <g v-for="(t, i) in tasks" :key="t">
      <line x1="385" :y1="255 + i * 45" x2="410" :y2="255 + i * 45" class="ln" />
      <rect x="410" :y="237 + i * 45" width="210" height="36" rx="8" style="fill:#e3f1e8;stroke:#5a9a6e;stroke-width:2" />
      <text x="515" :y="261 + i * 45" class="task" text-anchor="middle">{{ t }}</text>
    </g>
  </svg>
</template>

<style scoped>
.pt { width: 100%; height: auto; font-family: inherit; }
.stage { font-size: 15px; fill: #1f2328; font-weight: 700; }
.lbl { font-size: 14px; fill: #1f2328; font-weight: 600; }
.ln { fill: none; stroke: #80868b; stroke-width: 2.5; }
.trap { fill: #dbe8f4; stroke: #4f7cac; stroke-width: 2; }
.enc { font-size: 19px; fill: #00457c; font-weight: 700; }
.enc2 { font-size: 16px; fill: #00457c; font-weight: 700; }
.obj { font-size: 17px; fill: #6b4c9a; font-weight: 600; }
.task { font-size: 16px; fill: #2e7d4f; font-weight: 600; }
</style>

<script setup lang="ts">
// ImageNet top-1 accuracy with 1 % and 10 % of the labels (Chen et al. 2020, SimCLR, Table 7):
// supervised ResNet-50 trained on the labelled subset vs. SimCLR pre-training + fine-tuning.
const groups = [
  { label: '1 % labels', vals: [25.4, 48.3, 63.0] },
  { label: '10 % labels', vals: [56.4, 65.6, 74.4] },
]
const series = [
  { name: 'supervised', cls: 'sup' },
  { name: 'SimCLR (ResNet-50)', cls: 'ssl' },
  { name: 'SimCLR (4× wider)', cls: 'ssl4' },
]
const full = 76.5 // supervised ResNet-50 with all labels (as quoted in the SimCLR paper)
const W = 330, H = 220, L = 34, R = W - 10, T = 30, B = H - 26
const gw = (R - L) / groups.length
const bw = 26
const y = (v: number) => B - (v / 80) * (B - T)
</script>

<template>
  <svg class="few" :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="With 1 percent of ImageNet labels, a supervised ResNet-50 reaches 25 percent top-1 accuracy, SimCLR pre-training reaches 48 to 63 percent">
    <line v-for="v in [0, 20, 40, 60, 80]" :key="v" :x1="L" :x2="R" :y1="y(v)" :y2="y(v)" class="grid" />
    <text v-for="v in [0, 20, 40, 60, 80]" :key="`t${v}`" :x="L - 5" :y="y(v) + 3.5" text-anchor="end" class="tick">{{ v }}%</text>
    <line :x1="L" :x2="R" :y1="y(full)" :y2="y(full)" class="full" />
    <text :x="L + 4" :y="y(full) - 4" class="full-t">supervised, 100 % labels: {{ full }}%</text>
    <g v-for="(g, gi) in groups" :key="g.label">
      <g v-for="(v, si) in g.vals" :key="si">
        <rect :x="L + gi * gw + gw / 2 - 1.5 * bw - 4 + si * (bw + 4)" :y="y(v)" :width="bw" :height="B - y(v)" rx="3" :class="['bar', series[si].cls]" />
        <text :x="L + gi * gw + gw / 2 - 1.5 * bw - 4 + si * (bw + 4) + bw / 2" :y="y(v) - 4" text-anchor="middle" class="val">{{ v.toFixed(1) }}</text>
      </g>
      <text :x="L + gi * gw + gw / 2" :y="B + 14" text-anchor="middle" class="group">{{ g.label }}</text>
    </g>
    <g v-for="(s, si) in series" :key="s.name">
      <rect :x="L + [0, 70, 175][si]" y="4" width="10" height="10" rx="2" :class="['bar', s.cls]" />
      <text :x="L + [0, 70, 175][si] + 14" y="13" class="legend">{{ s.name }}</text>
    </g>
  </svg>
</template>

<style scoped>
.few { display: block; width: 100%; height: auto; font-family: 'Exo 2', Arial, sans-serif; }
.grid { stroke: #e3e8ed; stroke-width: 1; }
.tick { fill: #52697d; font-size: 9.5px; }
.bar.sup { fill: #b9c6d2; }
.bar.ssl { fill: #f29400; }
.bar.ssl4 { fill: #b35500; }
.val { fill: #263c4f; font-size: 9.5px; font-weight: 700; }
.group { fill: #263c4f; font-size: 11px; font-weight: 700; }
.legend { fill: #42596d; font-size: 8.5px; }
.full { stroke: #00457c; stroke-width: 1.5; stroke-dasharray: 4 3; }
.full-t { fill: #00457c; font-size: 9px; font-style: italic; }
</style>

<!--
A matrix or column vector drawn with brackets and numbers inside an SVG (for RnnMath.vue).
Props: x, y (top-left), rows (number[][]), cw / rh (cell size), color (number colour), box (optional outline colour).
-->
<script setup lang="ts">
const props = withDefaults(defineProps<{ x: number, y: number, rows: number[][], cw?: number, rh?: number, color?: string, box?: string }>(), {
  cw: 34, rh: 18, color: '#1f2328', box: '',
})
const fmt = (v: number) => (Number.isInteger(v) ? String(v) : v.toFixed(2)).replace('-', '−')
const w = () => props.rows[0].length * props.cw
const h = () => props.rows.length * props.rh
</script>

<template>
  <g>
    <rect v-if="box" :x="x - 2" :y="y - 2" :width="w() + 4" :height="h() + 4" rx="3" :fill="box" style="fill-opacity: .12" :stroke="box" stroke-width="1.2" />
    <path :d="`M${x + 4} ${y - 1} L${x} ${y - 1} L${x} ${y + h() + 1} L${x + 4} ${y + h() + 1}`" fill="none" stroke="#1f2328" stroke-width="1.2" />
    <path :d="`M${x + w() - 4} ${y - 1} L${x + w()} ${y - 1} L${x + w()} ${y + h() + 1} L${x + w() - 4} ${y + h() + 1}`" fill="none" stroke="#1f2328" stroke-width="1.2" />
    <template v-for="(r, i) in rows" :key="i">
      <text
        v-for="(v, j) in r" :key="j" :x="x + (j + 0.5) * cw" :y="y + (i + 0.5) * rh + 4.5"
        text-anchor="middle" class="mm" :fill="color"
      >{{ fmt(v) }}</text>
    </template>
  </g>
</template>

<style scoped>
.mm { font-size: 13px; font-family: ui-monospace, Menlo, monospace; }
</style>

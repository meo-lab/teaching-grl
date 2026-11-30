<!--
BasicMotions example: the 6 sensor channels (3D accelerometer, 3D gyroscope; standardised) of one test recording,
10 s at 10 Hz. Pick the activity and the recording.
Data: UEA multivariate time series archive (timeseriesclassification.com), see lib/basicMotionsData.ts.
-->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { BY_CLASS, CH, CHANNELS, recording, T } from '../../lib/basicMotions'
import RecordingPicker from './RecordingPicker.vue'

const rec = ref(BY_CLASS[3][0]) // start with walking
const x = computed(() => recording(rec.value))

const W = 440
const RH = 40
const LX = 46
const COLORS = ['#00457c', '#2f6fa7', '#6b9bc8', '#b35500', '#ff7900', '#f4a460']
const px = (t: number) => LX + t / (T - 1) * (W - LX - 4)
const py = (c: number, v: number) => 6 + c * RH + RH / 2 - Math.max(-3, Math.min(3, v)) / 3 * (RH / 2 - 3)
const paths = computed(() => Array.from({ length: CH }, (_, c) =>
  Array.from({ length: T }, (_, t) => `${t ? 'L' : 'M'}${px(t).toFixed(1)} ${py(c, x.value[c * T + t]).toFixed(1)}`).join(' ')))
</script>

<template>
  <div class="bm">
    <RecordingPicker v-model="rec" />
    <svg :viewBox="`0 0 ${W} ${CH * RH + 26}`" class="plot">
      <g v-for="c in CH" :key="c">
        <rect :x="LX" :y="6 + (c - 1) * RH + 2" :width="W - LX - 4" :height="RH - 4" fill="#fafbfc" />
        <line :x1="LX" :x2="W - 4" :y1="py(c - 1, 0)" :y2="py(c - 1, 0)" stroke="#e3e6e9" />
        <text :x="LX - 5" :y="py(c - 1, 0) + 3" class="lbl" text-anchor="end" :fill="COLORS[c - 1]">{{ CHANNELS[c - 1] }}</text>
        <path :d="paths[c - 1]" fill="none" :stroke="COLORS[c - 1]" stroke-width="1.4" />
      </g>
      <text v-for="s in 11" :key="s" :x="px((s - 1) * 10)" :y="CH * RH + 18" class="ax" text-anchor="middle">{{ s === 11 ? '10 s' : s - 1 }}</text>
    </svg>
  </div>
</template>

<style scoped>
.bm { display: flex; flex-direction: column; gap: 4px; }
.plot { width: 100%; height: auto; }
.lbl { font-size: 10px; font-weight: 700; }
.ax { font-size: 9px; fill: #8a9096; }
</style>

<!--
1D CNN on BasicMotions (109 parameters, 100 % test accuracy): 3 kernels (6 channels x 5 time steps) slide over time
→ ReLU → global max pooling → linear 3 → 4 → softmax (probability = colour intensity of the activity circles).
The 5-step window where each kernel fires most is highlighted on the input in the kernel's colour.
Shift the recording in time (±10 steps = 1 s, sweep): the activations move along (equivariance in time), the max-pooled
values and the prediction stay (invariance). Model: lib/basicMotions.ts (scripts/train-basicmotions.py).
-->
<script setup lang="ts">
import { onSlideLeave } from '@slidev/client'
import { computed, onBeforeUnmount, ref } from 'vue'
import { BY_CLASS, CH, CHANNELS, CLASSES, cnn1d, cnnFcW, cnnW, K, NK, recording, shiftTime, T } from '../../lib/basicMotions'
import RecordingPicker from './RecordingPicker.vue'

const rec = ref(BY_CLASS[3][0])
const shift = ref(0)
const x = computed(() => shiftTime(recording(rec.value), shift.value))
const out = computed(() => cnn1d(x.value))
const pred = computed(() => out.value.p.indexOf(Math.max(...out.value.p)))

// ---- shift controls ----
let timer: ReturnType<typeof setInterval> | undefined
const sweeping = ref(false)
function stopSweep() {
  clearInterval(timer)
  sweeping.value = false
}
function move(d: number) {
  stopSweep()
  shift.value = Math.max(-40, Math.min(40, shift.value + d))
}
function sweep() {
  if (sweeping.value) return stopSweep()
  const seq = [...Array.from({ length: 9 }, (_, i) => i * 5), ...Array.from({ length: 17 }, (_, i) => 35 - i * 5), ...Array.from({ length: 9 }, (_, i) => -40 + i * 5)]
  let k = 0
  sweeping.value = true
  timer = setInterval(() => {
    shift.value = seq[k++]
    if (k >= seq.length) stopSweep()
  }, 180)
}
onSlideLeave(stopSweep)
onBeforeUnmount(stopSweep)

// ---- layout ----
const LX = 44
const IW = 300 // input plot width
const RH = 36
const px = (t: number) => LX + t / (T - 1) * (IW - LX)
const py = (c: number, v: number) => 8 + c * RH + RH / 2 - Math.max(-3, Math.min(3, v)) / 3 * (RH / 2 - 3)
const CHC = ['#00457c', '#2f6fa7', '#6b9bc8', '#b35500', '#ff7900', '#f4a460']
const KCOL = ['#d62728', '#17a34a', '#8e44ad']
const KX = 340
const KC = 9
const rowY = (o: number) => 14 + o * 76 // top of kernel o
const AX = 410
const AW = 230
const PX = 664
const OX = 800
const outY = (k: number) => 28 + k * 62

const paths = computed(() => Array.from({ length: CH }, (_, c) =>
  Array.from({ length: T }, (_, t) => `${t ? 'L' : 'M'}${px(t).toFixed(1)} ${py(c, x.value[c * T + t]).toFixed(1)}`).join(' ')))

const p95 = (a: Float32Array) => Array.from(a, Math.abs).sort((p, q) => p - q)[Math.floor(a.length * 0.95)]
const wMax = p95(cnnW)
function wColor(w: number) {
  const t = Math.min(1, Math.abs(w) / wMax)
  const [r, g, b] = w >= 0 ? [255, 121, 0] : [0, 69, 124]
  const mix = (c: number) => Math.round(255 + (c - 255) * t)
  return `rgb(${mix(r)}, ${mix(g)}, ${mix(b)})`
}
function rgb(hex: string) {
  const n = Number.parseInt(hex.slice(1), 16)
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255]
}
// fixed activation scale per kernel (max over all test recordings)
const actMax = (() => {
  const m = Array.from({ length: NK }, () => 1e-6)
  for (let i = 0; i < 40; i++) {
    const o = cnn1d(recording(i))
    for (let k = 0; k < NK; k++) m[k] = Math.max(m[k], o.pooled[k])
  }
  return m
})()
function actColor(k: number, v: number) {
  const t = Math.min(1, v / actMax[k])
  const [r, g, b] = rgb(KCOL[k])
  return `rgb(${Math.round(255 + (r - 255) * t)}, ${Math.round(255 + (g - 255) * t)}, ${Math.round(255 + (b - 255) * t)})`
}
const fcMax = Math.max(...Array.from(cnnFcW, Math.abs))
const lines = computed(() => {
  const f = out.value.pooled
  const contrib = Array.from({ length: 4 * NK }, (_, i) => Math.abs(cnnFcW[i] * f[i % NK]))
  const cMax = Math.max(1e-6, ...contrib)
  return Array.from({ length: 4 * NK }, (_, i) => ({
    key: i,
    y1: rowY(i % NK) + 3 * KC,
    y2: outY(Math.floor(i / NK)),
    color: cnnFcW[i] >= 0 ? '#ff7900' : '#00457c',
    width: 0.6 + 3 * Math.abs(cnnFcW[i]) / fcMax,
    opacity: 0.08 + 0.92 * contrib[i] / cMax,
  }))
})
function pFill(p: number) {
  return `rgb(${Math.round(255 - 211 * p)}, ${Math.round(255 - 95 * p)}, ${Math.round(255 - 211 * p)})`
}
</script>

<template>
  <div class="c1d">
    <div class="top">
      <RecordingPicker v-model="rec" />
      <span class="shift">
        shift <b>{{ shift >= 0 ? '+' : '' }}{{ shift / 10 }} s</b>
        <button class="btn" @click="move(-10)">← 1 s</button>
        <button class="btn" @click="move(10)">1 s →</button>
        <button class="btn" @click="move(-shift)">0</button>
        <button class="btn accent" @click="sweep">{{ sweeping ? '■ stop' : '▶ sweep' }}</button>
      </span>
    </div>
    <svg viewBox="0 0 900 262" class="svg">
      <!-- input: 6 channels + windows where each kernel fired most -->
      <template v-for="(t, k) in out.argmax" :key="`w${k}`">
      <rect
        v-if="out.pooled[k] > 0"
        :x="px(Math.max(0, t - 2)) - 1" y="6" :width="px(Math.min(T - 1, t + 2)) - px(Math.max(0, t - 2)) + 2" :height="CH * RH + 2"
        :fill="KCOL[k]" style="fill-opacity: .22" :stroke="KCOL[k]" stroke-width="1"
      />
      </template>
      <g v-for="c in CH" :key="c">
        <line :x1="LX" :x2="IW" :y1="py(c - 1, 0)" :y2="py(c - 1, 0)" stroke="#e3e6e9" />
        <text :x="LX - 4" :y="py(c - 1, 0) + 3" class="lbl" text-anchor="end" :fill="CHC[c - 1]">{{ CHANNELS[c - 1] }}</text>
        <path :d="paths[c - 1]" fill="none" :stroke="CHC[c - 1]" stroke-width="1.2" />
      </g>
      <text v-for="s in 11" :key="s" :x="px((s - 1) * 10)" :y="CH * RH + 20" class="ax" text-anchor="middle">{{ s - 1 }}</text>
      <text :x="IW" :y="CH * RH + 20" class="ax" text-anchor="end" dx="12">s</text>

      <!-- kernels (6 channels x 5 steps) + activation over time -->
      <text :x="KX" y="8" class="hd">kernels <tspan class="sub">6 × 5</tspan></text>
      <text :x="AX" y="8" class="hd">activation over time <tspan class="sub">(ReLU)</tspan></text>
      <g v-for="k in NK" :key="`k${k}`">
        <rect
          v-for="j in CH * K" :key="j"
          :x="KX + ((j - 1) % K) * KC" :y="rowY(k - 1) + Math.floor((j - 1) / K) * KC" :width="KC" :height="KC"
          :fill="wColor(cnnW[(k - 1) * CH * K + j - 1])" stroke="#e3e6e9" stroke-width="0.3"
        />
        <rect :x="KX" :y="rowY(k - 1)" :width="K * KC" :height="CH * KC" fill="none" :stroke="KCOL[k - 1]" stroke-width="2" />
        <text :x="KX + K * KC + 8" :y="rowY(k - 1) + 3 * KC + 4" class="sub">→</text>
        <rect
          v-for="t in T" :key="`a${t}`" :x="AX + (t - 1) * AW / T" :y="rowY(k - 1) + 3 * KC - 12" :width="AW / T + 0.3" height="24"
          :fill="actColor(k - 1, out.act[(k - 1) * T + t - 1])"
        />
        <rect :x="AX" :y="rowY(k - 1) + 3 * KC - 12" :width="AW" height="24" fill="none" stroke="#c9ced3" />
        <rect v-if="out.pooled[k - 1] > 0" :x="AX + out.argmax[k - 1] * AW / T - 1.5" :y="rowY(k - 1) + 3 * KC - 15" :width="AW / T + 3" height="30" fill="none" stroke="#1f2328" stroke-width="1.2" />
        <!-- global max pool -->
        <text :x="AX + AW + 6" :y="rowY(k - 1) + 3 * KC + 4" class="sub">max</text>
        <rect :x="PX" :y="rowY(k - 1) + 3 * KC - 11" width="40" height="22" rx="3" :fill="actColor(k - 1, out.pooled[k - 1])" :stroke="KCOL[k - 1]" stroke-width="1.5" />
        <text :x="PX + 20" :y="rowY(k - 1) + 3 * KC + 4" class="num" text-anchor="middle">{{ out.pooled[k - 1].toFixed(1) }}</text>
      </g>

      <!-- linear 3 → 4 + softmax -->
      <text :x="(PX + 40 + OX) / 2" y="8" class="hd" text-anchor="middle">linear</text>
      <line
        v-for="l in lines" :key="l.key" :x1="PX + 42" :y1="l.y1" :x2="OX - 16" :y2="l.y2"
        :stroke="l.color" :stroke-width="l.width" :style="{ strokeOpacity: l.opacity }"
      />
      <g v-for="(c, k) in CLASSES" :key="c">
        <circle :cx="OX" :cy="outY(k)" r="15" :fill="pFill(out.p[k])" :stroke="k === pred ? '#1e7a1e' : '#9aa3ab'" :stroke-width="k === pred ? 2.5 : 1" />
        <text :x="OX + 22" :y="outY(k) - 1" class="cls" :font-weight="k === pred ? 700 : 400">{{ c }}</text>
        <text :x="OX + 22" :y="outY(k) + 11" class="sub">{{ Math.round(out.p[k] * 100) }}%</text>
      </g>
    </svg>
  </div>
</template>

<style scoped>
.c1d { display: flex; flex-direction: column; gap: 4px; user-select: none; }
.top { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; font-size: 11px; }
.shift { display: inline-flex; align-items: center; gap: 4px; color: #5f6368; }
.btn { font: 600 10.5px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c; border-radius: 5px; padding: 1px 7px; cursor: pointer; }
.btn.accent { color: #b35500; background: #fff1e5; border-color: #b35500; }
.svg { width: 100%; height: auto; }
.lbl { font-size: 9.5px; font-weight: 700; }
.ax { font-size: 9px; fill: #8a9096; }
.hd { font-size: 12px; font-weight: 700; fill: #00457c; }
.sub { font-size: 10px; font-weight: 400; fill: #5f6368; }
.num { font-size: 10px; font-weight: 700; fill: #1f2328; font-family: ui-monospace, Menlo, monospace; }
.cls { font-size: 12px; fill: #1f2328; }
</style>

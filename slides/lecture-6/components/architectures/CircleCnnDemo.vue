<!--
Game: "Build a circle detector". Students drag kernels from a bank (A–H) into 4 conv slots.
Pipeline (fixed): conv (+ bias −3) → global max pooling → linear (6·Σf − 18) → σ. No ReLU: with global max
pooling it would be redundant (max(ReLU(x)) = ReLU(max(x))); a kernel that finds nothing reports a negative value.
A test bench scores five shapes; the detector works when the circle scores ≥ 90 % and all others ≤ 20 %.
Exactly one choice passes: the four oriented line kernels (vertical, horizontal, ↘, ↗); slot order doesn't matter.
Click also works (bank tile → next free slot, slot → back to the bank). Names are revealed on success.
Model: lib/circleDetector.ts.
-->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { BANK, detect, LIN_B, LIN_W, N, SHAPES } from '../../lib/circleDetector'

const slots = ref<(string | null)[]>([null, null, null, null])
const kernelOf = (id: string | null) => (id ? BANK.find(b => b.id === id)!.w : null)
const kernels = computed(() => slots.value.map(kernelOf))
const inBank = computed(() => BANK.filter(b => !slots.value.includes(b.id)))

const shapeIdx = ref(0)
const imgs = SHAPES.map(s => s.make())
const out = computed(() => detect(imgs[shapeIdx.value], kernels.value))
const tests = computed(() => SHAPES.map((s, i) => {
  const p = detect(imgs[i], kernels.value).p
  return { name: s.name, p, ok: i === 0 ? p >= 0.9 : p <= 0.2, want: i === 0 ? 'high' : 'low' }
}))
const solved = computed(() => tests.value.every(t => t.ok))

// ---- drag & drop (HTML5) + click fallback ----
let dragId: string | null = null
let dragFrom = -1 // slot index, or -1 when dragged from the bank
function dragStart(e: DragEvent, id: string, from: number) {
  dragId = id
  dragFrom = from
  e.dataTransfer?.setData('text/plain', id)
  if (e.dataTransfer) e.dataTransfer.effectAllowed = 'move'
}
function dropOnSlot(k: number) {
  if (!dragId) return
  const s = [...slots.value]
  const prev = s[k]
  if (dragFrom >= 0) s[dragFrom] = prev // swap when moving between slots
  s[k] = dragId
  slots.value = s
  dragId = null
}
function dropOnBank() {
  if (dragId && dragFrom >= 0) {
    const s = [...slots.value]
    s[dragFrom] = null
    slots.value = s
  }
  dragId = null
}
function clickBank(id: string) {
  const k = slots.value.indexOf(null)
  if (k < 0) return
  const s = [...slots.value]
  s[k] = id
  slots.value = s
}
function clickSlot(k: number) {
  const s = [...slots.value]
  s[k] = null
  slots.value = s
}
function resetGame() {
  slots.value = [null, null, null, null]
}

// ---- rendering helpers ----
function cellColor(w: number) {
  const t = Math.min(1, Math.abs(w) / 4)
  const [r, g, b] = w >= 0 ? [255, 121, 0] : [0, 69, 124]
  const mix = (c: number) => Math.round(255 + (c - 255) * t)
  return w === 0 ? '#fff' : `rgb(${mix(r)}, ${mix(g)}, ${mix(b)})`
}
const fmapUrls = computed(() => out.value.maps.map((m) => {
  if (!m) return ''
  const cv = document.createElement('canvas')
  cv.width = N
  cv.height = N
  const ctx = cv.getContext('2d')!
  const im = ctx.createImageData(N, N)
  for (let i = 0; i < N * N; i++) {
    // orange = positive (match), blue = negative (no match); no ReLU, so both are shown
    const v = m[i]
    const t = v >= 0 ? Math.min(1, v / 3) : Math.min(1, -v / 9)
    const [r, g, b] = v >= 0 ? [255, 121, 0] : [0, 69, 124]
    im.data.set([255 + (r - 255) * t, 255 + (g - 255) * t, 255 + (b - 255) * t, 255], i * 4)
  }
  ctx.putImageData(im, 0, 0)
  return cv.toDataURL()
}))
const pct = (p: number) => `${Math.round(p * 100)}%`

// one colour per slot (not per kernel, so the colours don't give the answer away):
// marks where global max pooling found the maximum, on the activation map and on the input
const SLOT_COLORS = ['#d62728', '#17a34a', '#8e44ad', '#0e9aa7']
const marks = computed(() => slots.value.map((id, k) => (id ? out.value.argmax[k] : -1)))
function pxStyle(i: number) {
  const rings = marks.value
    .map((a, k) => (a === i ? SLOT_COLORS[k] : null))
    .filter(Boolean)
    .map((c, n) => `inset 0 0 0 ${2 + 2 * n}px ${c}`)
  return rings.length ? { boxShadow: rings.join(', ') } : {}
}
function markStyle(k: number) {
  const a = marks.value[k]
  return { left: `${(a % N) / N * 100}%`, top: `${Math.floor(a / N) / N * 100}%`, width: `${100 / N}%`, height: `${100 / N}%`, borderColor: SLOT_COLORS[k] }
}

// lines from the pooled values to the Σ node (fixed geometry: 4 rows of 44 px)
const ROW = 42
const LW = 56
</script>

<template>
  <div class="game">
    <div class="pipe">
      <!-- input -->
      <div class="col-in">
        <div class="hd">input <span class="sub">{{ SHAPES[shapeIdx].name }}</span></div>
        <div class="grid9">
          <div v-for="(v, i) in imgs[shapeIdx]" :key="i" class="px" :class="{ on: v }" :style="pxStyle(i)" />
        </div>
        <div class="sub hint">pick a test shape in the test bench →</div>
      </div>

      <!-- 4 conv slots → feature maps → max pool -->
      <div class="col-rows">
        <div class="row row-hd">
          <span class="c-dot" /><span class="c-slot">conv</span><span class="c-arr" /><span class="c-map">activation<br>map</span><span class="c-arr" /><span class="c-pool">max pool</span>
        </div>
        <div v-for="(id, k) in slots" :key="k" class="row">
          <span class="c-dot" :style="{ background: SLOT_COLORS[k] }" />
          <div
            class="slot c-slot" :class="{ filled: id }" :draggable="!!id"
            @dragstart="id && dragStart($event, id, k)" @dragover.prevent @drop.prevent="dropOnSlot(k)" @click="id && clickSlot(k)"
          >
            <template v-if="id">
              <div class="k3 small">
                <span v-for="(w, j) in kernelOf(id)!" :key="j" :style="{ background: cellColor(w) }">{{ w }}</span>
              </div>
              <div class="kid">{{ id }}</div>
            </template>
            <span v-else class="empty">drop here</span>
          </div>
          <div class="arrow c-arr">→</div>
          <div class="fmap c-map">
            <img v-if="fmapUrls[k]" :src="fmapUrls[k]" alt="">
            <div v-if="marks[k] >= 0" class="mark" :style="markStyle(k)" />
          </div>
          <div class="arrow c-arr">→</div>
          <div class="pool c-pool">
            <div class="bar"><div class="fill" :style="{ width: `${Math.max(0, out.pooled[k]) * 100}%` }" /></div>
            <span class="num" :class="{ neg: out.pooled[k] < 0 }">{{ out.pooled[k].toFixed(2) }}</span>
          </div>
        </div>
        <div class="sub foot">conv bias −3: partial matches end up ≤ 0</div>
      </div>

      <!-- linear -->
      <svg class="lin" :width="LW + 52" :height="4 * ROW + 30" :viewBox="`0 -30 ${LW + 52} ${4 * ROW + 30}`">
        <text :x="(LW + 52) / 2" y="-6" text-anchor="middle" class="lhd">linear</text>
        <line
          v-for="k in 4" :key="k" x1="0" :y1="(k - 0.5) * ROW" :x2="LW" :y2="2 * ROW"
          stroke="#00457c" :stroke-width="1 + 3 * Math.max(0, out.pooled[k - 1])" style="stroke-opacity: .55"
        />
        <text v-for="k in 4" :key="`w${k}`" :x="LW / 2 - 4" :y="((k - 0.5) * ROW + 2 * ROW) / 2 - 3" class="w">×{{ LIN_W[k - 1] }}</text>
        <circle :cx="LW + 24" :cy="2 * ROW" r="20" fill="#e8f0f8" stroke="#00457c" stroke-width="1.5" />
        <text :x="LW + 24" :y="2 * ROW + 6" text-anchor="middle" class="sig">Σ</text>
        <text :x="LW + 24" :y="2 * ROW + 34" text-anchor="middle" class="w">bias {{ LIN_B }}</text>
      </svg>

      <!-- output + test bench + status -->
      <div class="res">
        <div class="hd">output <span class="sub">σ(z) · {{ SHAPES[shapeIdx].name }}</span></div>
        <div class="orow">
          <div class="obar"><div class="fill" :class="{ hi: out.p >= 0.5 }" :style="{ width: pct(out.p) }" /></div>
          <span class="opct">{{ pct(out.p) }}</span>
        </div>
        <div class="hd tb-hd">test bench</div>
        <div v-for="(t, i) in tests" :key="t.name" class="test" :class="{ cur: i === shapeIdx }" @click="shapeIdx = i">
          <span class="tn">{{ t.name }}</span>
          <span class="tw">{{ t.want }}</span>
          <span class="tp">{{ pct(t.p) }}</span>
          <span :class="t.ok ? 'ok' : 'no'">{{ t.ok ? '✓' : '✗' }}</span>
        </div>
        <div class="status" :class="{ win: solved }">
          <span v-if="solved">✓ Circle detector works!</span>
          <span v-else>circle ≥ 90 %, others ≤ 20 %</span>
          <button class="reset" @click="resetGame">reset</button>
        </div>
      </div>
    </div>

    <!-- kernel bank -->
    <div class="bank" @dragover.prevent @drop.prevent="dropOnBank">
      <div class="bank-hd">
        <div class="hd">kernel bank</div>
        <div class="sub">drag into the conv slots (or click)</div>
      </div>
      <div
        v-for="b in BANK" :key="b.id" class="tile" :class="{ used: !inBank.includes(b) }"
        :draggable="inBank.includes(b)" @dragstart="dragStart($event, b.id, -1)" @click="inBank.includes(b) && clickBank(b.id)"
      >
        <div class="k3">
          <span v-for="(w, j) in b.w" :key="j" :style="{ background: cellColor(w) }">{{ w }}</span>
        </div>
        <div class="kid">{{ b.id }}</div>
        <div v-if="solved" class="kname">{{ b.name }}</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.game { display: flex; flex-direction: column; gap: 8px; font-size: 12px; color: #1f2328; user-select: none; }
.hd { font-weight: 700; color: #00457c; font-size: 13px; line-height: 1.2; margin-bottom: 3px; }
.sub { font-weight: 400; color: #5f6368; font-size: 10.5px; }
.pipe { display: flex; gap: 12px; align-items: flex-start; }

.col-in { width: 138px; }
.grid9 { display: grid; grid-template-columns: repeat(9, 15px); grid-auto-rows: 15px; border: 1px solid #9aa3ab; width: max-content; }
.px { box-shadow: inset 0 0 0 0.5px #e3e6e9; background: #fff; }
.px.on { background: #111; }
.hint { margin-top: 4px; line-height: 1.2; }

.col-rows { display: flex; flex-direction: column; }
.row { display: flex; align-items: center; height: 42px; gap: 4px; }
.row-hd { height: 28px; font-weight: 700; color: #00457c; font-size: 12px; line-height: 1.1; align-items: flex-end; padding-bottom: 2px; }
.c-dot { width: 5px; height: 38px; border-radius: 3px; flex: none; }
.mark { position: absolute; box-sizing: border-box; border: 2px solid; }
.c-slot { width: 64px; flex: none; }
.c-arr { width: 14px; flex: none; }
.c-map { width: 38px; flex: none; }
.row-hd .c-map { white-space: nowrap; }
.c-pool { width: 84px; flex: none; }
.row-hd .c-map, .row-hd .c-slot { text-align: center; }
.slot {
  height: 40px; border: 2px dashed #9aa3ab; border-radius: 6px; display: flex; align-items: center; justify-content: center;
  gap: 3px; background: #fafbfc; cursor: pointer; box-sizing: border-box;
}
.slot.filled { border-style: solid; border-color: #00457c; background: #fff; }
.slot .empty { color: #9aa3ab; font-size: 10px; }
.k3 { display: grid; grid-template-columns: repeat(3, 15px); grid-auto-rows: 15px; border: 1px solid #5f6368; }
.k3 span { display: flex; align-items: center; justify-content: center; font: 700 9px ui-monospace, Menlo, monospace; box-shadow: inset 0 0 0 0.5px #c9ced3; }
.k3.small { grid-template-columns: repeat(3, 11px); grid-auto-rows: 11px; }
.k3.small span { font-size: 7.5px; }
.kid { font-weight: 700; color: #00457c; font-size: 11.5px; }
.arrow { color: #a6a6a6; font-size: 14px; text-align: center; }
.fmap { height: 38px; border: 1px solid #c9ced3; background: #fff; box-sizing: border-box; position: relative; }
.fmap img { width: 100%; height: 100%; image-rendering: pixelated; display: block; }
.pool { display: flex; align-items: center; gap: 4px; }
.bar { width: 44px; height: 12px; background: #f1f3f5; border: 1px solid #c9ced3; border-radius: 3px; overflow: hidden; }
.bar .fill, .obar .fill { height: 100%; background: #ff7900; transition: width .15s; }
.num { font: 600 10.5px ui-monospace, Menlo, monospace; }
.num.neg { color: #00457c; }
.foot { margin-top: 2px; }

.lin { flex: none; margin-top: 0; }
.lhd { font-size: 12px; font-weight: 700; fill: #00457c; }
.w { font-size: 9.5px; fill: #5f6368; }
.sig { font-size: 16px; font-weight: 700; fill: #00457c; }

.res { width: 196px; flex: none; }
.orow { display: flex; align-items: center; gap: 6px; margin-bottom: 6px; }
.obar { flex: 1; height: 16px; background: #f1f3f5; border: 1px solid #c9ced3; border-radius: 4px; overflow: hidden; }
.obar .fill { background: #9aa3ab; }
.obar .fill.hi { background: #2ca02c; }
.opct { font-size: 14px; font-weight: 700; width: 38px; text-align: right; }
.test { display: grid; grid-template-columns: 82px 32px 38px 14px; font-size: 11px; line-height: 17px; padding: 0 4px; border-radius: 4px; cursor: pointer; }
.test.cur { background: #e8f0f8; }
.test:hover { background: #f1f5f9; }
.tw { color: #8a9096; }
.tp { text-align: right; font-weight: 600; }
.ok { color: #1e7a1e; font-weight: 700; text-align: right; }
.no { color: #d62728; font-weight: 700; text-align: right; }
.status {
  margin-top: 6px; border: 1px solid #d7d9d8; border-radius: 6px; padding: 4px 6px; font-weight: 700; color: #00457c; font-size: 11.5px;
  display: flex; align-items: center; justify-content: space-between; gap: 4px; background: #fff;
}
.status.win { background: #e9f5e9; border-color: #2ca02c; color: #1e7a1e; }
.reset { font: 600 10.5px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c; border-radius: 5px; padding: 1px 7px; cursor: pointer; }

.bank { display: flex; align-items: center; gap: 8px; border: 1px solid #d7d9d8; border-radius: 8px; padding: 5px 8px; background: #fafbfc; }
.bank-hd { width: 128px; flex: none; }
.tile {
  display: flex; flex-direction: column; align-items: center; gap: 1px; padding: 3px 4px; border: 1px solid #c9ced3; border-radius: 6px;
  background: #fff; cursor: grab; min-width: 52px;
}
.tile.used { opacity: .25; cursor: default; }
.kname { font-size: 8.5px; color: #5f6368; text-align: center; max-width: 64px; line-height: 1.1; }
</style>

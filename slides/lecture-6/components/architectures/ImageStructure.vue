<!--
"Structure in data: images". The castle photo (grayscale, 320 x 180); hover to see an 8 x 8 patch of pixel values:
neighbouring pixels are similar. "Shuffle pixels" applies one fixed random permutation to all pixels: the image
(and the similarity of neighbours) is gone, but the same numbers are still there. An MLP would learn exactly as well
on shuffled images: it does not use the spatial structure.
Photo: "Poppelsdorfer Schloss" by Wolkenkratzer, CC BY-SA 3.0, Wikimedia Commons (cropped, downscaled).
-->
<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import photoUrl from '../../assets/architectures/poppelsdorf-castle-320.jpg'

const W = 320
const H = 180
const Z = 8 // zoom patch size
const canvas = ref<HTMLCanvasElement>()
const gray = ref<Uint8ClampedArray | null>(null)
const shuffled = ref(false)
const pos = ref<[number, number]>([150, 70]) // patch top-left (x, y) in image pixels

// one fixed permutation (seeded), so "shuffled" always looks the same
const perm = (() => {
  const p = Array.from({ length: W * H }, (_, i) => i)
  let s = 12345
  const rand = () => ((s = (s * 1103515245 + 12345) % 2147483648) / 2147483648)
  for (let i = p.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [p[i], p[j]] = [p[j], p[i]]
  }
  return p
})()

const shown = computed(() => {
  const g = gray.value
  if (!g) return null
  if (!shuffled.value) return g
  const out = new Uint8ClampedArray(W * H)
  for (let i = 0; i < W * H; i++) out[i] = g[perm[i]]
  return out
})

function draw() {
  const c = canvas.value
  const v = shown.value
  if (!c || !v) return
  const ctx = c.getContext('2d')!
  const im = ctx.createImageData(W, H)
  for (let i = 0; i < W * H; i++) im.data.set([v[i], v[i], v[i], 255], i * 4)
  ctx.putImageData(im, 0, 0)
}

onMounted(() => {
  const img = new Image()
  img.onload = () => {
    const c = canvas.value!
    c.width = W
    c.height = H
    const ctx = c.getContext('2d', { willReadFrequently: true })!
    ctx.drawImage(img, 0, 0, W, H)
    const d = ctx.getImageData(0, 0, W, H).data
    const g = new Uint8ClampedArray(W * H)
    for (let i = 0; i < W * H; i++) g[i] = Math.round(0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2])
    gray.value = g
  }
  img.src = photoUrl
})
watch(shown, draw)

function hover(e: MouseEvent) {
  const r = canvas.value!.getBoundingClientRect()
  const x = Math.floor((e.clientX - r.left) / r.width * W - Z / 2)
  const y = Math.floor((e.clientY - r.top) / r.height * H - Z / 2)
  pos.value = [Math.max(0, Math.min(W - Z, x)), Math.max(0, Math.min(H - Z, y))]
}
const patch = computed(() => {
  const v = shown.value
  if (!v) return []
  const [x0, y0] = pos.value
  return Array.from({ length: Z * Z }, (_, i) => v[(y0 + Math.floor(i / Z)) * W + x0 + (i % Z)])
})
// how similar are horizontal neighbours? mean |difference| inside the patch
const neighbourDiff = computed(() => {
  const p = patch.value
  if (!p.length) return 0
  let s = 0
  let n = 0
  for (let r = 0; r < Z; r++) for (let c = 0; c < Z - 1; c++) { s += Math.abs(p[r * Z + c] - p[r * Z + c + 1]); n++ }
  return Math.round(s / n)
})
const boxStyle = computed(() => ({
  left: `${pos.value[0] / W * 100}%`, top: `${pos.value[1] / H * 100}%`, width: `${Z / W * 100}%`, height: `${Z / H * 100}%`,
}))
</script>

<template>
  <div class="istruct">
    <div class="row">
      <div class="imgwrap">
        <canvas ref="canvas" @mousemove="hover" />
        <div class="box" :style="boxStyle" />
      </div>
      <div class="zoom">
        <div class="zgrid">
          <span v-for="(v, i) in patch" :key="i" :style="{ background: `rgb(${v},${v},${v})`, color: v > 140 ? '#1f2328' : '#fff' }">{{ v }}</span>
        </div>
        <div class="zcap">8 × 8 patch · neighbours differ by <b>{{ neighbourDiff }}</b> on average</div>
      </div>
    </div>
    <div class="controls">
      <button class="btn" :class="{ on: shuffled }" @click="shuffled = !shuffled">{{ shuffled ? '↺ restore image' : '⤨ shuffle pixels' }}</button>
      <span class="hint">{{ shuffled ? 'same 57,600 values, fixed random order: the structure is gone' : 'hover over the image to inspect pixel values' }}</span>
    </div>
    <div class="credit">Photo (cropped): Poppelsdorfer Schloss, Wolkenkratzer, CC BY-SA 3.0, Wikimedia Commons</div>
  </div>
</template>

<style scoped>
.istruct { display: flex; flex-direction: column; gap: 6px; font-size: 12px; color: #1f2328; user-select: none; }
.row { display: flex; gap: 10px; align-items: flex-start; }
.imgwrap { position: relative; width: 208px; height: 117px; flex: none; }
canvas { display: block; width: 208px; height: 117px; border: 1px solid #c9ced3; border-radius: 3px; cursor: crosshair; image-rendering: pixelated; }
.box { position: absolute; box-sizing: border-box; border: 2px solid #ff7900; pointer-events: none; }
.zoom { display: flex; flex-direction: column; gap: 3px; }
.zgrid { display: grid; grid-template-columns: repeat(8, 15px); grid-auto-rows: 15px; border: 2px solid #ff7900; width: max-content; }
.zgrid span { display: flex; align-items: center; justify-content: center; font: 600 6px ui-monospace, Menlo, monospace; }
.zcap { font-size: 9.5px; color: #5f6368; max-width: 124px; line-height: 1.2; }
.controls { display: flex; align-items: center; gap: 8px; }
.btn { white-space: nowrap; flex: none; font: 600 11.5px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c; border-radius: 6px; padding: 3px 10px; cursor: pointer; }
.btn.on { color: #b35500; background: #fff1e5; border-color: #b35500; }
.hint { font-size: 10.5px; color: #5f6368; }
.credit { font-size: 8px; color: #8a9096; white-space: nowrap; }
</style>

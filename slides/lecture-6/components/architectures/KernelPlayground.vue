<!--
Kernel playground: students type numbers into a 3x3 kernel and see it applied to an aerial photo of Poppelsdorf Castle.
Starts with the identity kernel [0 0 0; 0 1 0; 0 0 0] (reproduces the image). Reference cards show Sobel X/Y,
Laplacian and Gaussian with their 1-D profile curves (Gaussian, its 1st and 2nd derivative); they are NOT clickable
on purpose: students enter the numbers themselves. Fractions like 2/16 are accepted.
Like in CNNs, the kernel is applied as cross-correlation (not flipped); borders are replicated.
Photo: "Poppelsdorfer Schloss" by Wolkenkratzer, CC BY-SA 3.0, Wikimedia Commons (cropped to the castle, downscaled to 320 × 180).
-->
<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import photoUrl from '../../assets/architectures/poppelsdorf-castle-320.jpg'

const IDENTITY = ['0', '0', '0', '0', '1', '0', '0', '0', '0']
const cells = ref<string[]>([...IDENTITY])

function parse(s: string): number | null {
  const t = s.trim().replace('−', '-').replace(',', '.')
  if (t === '' || t === '-') return 0
  const m = t.match(/^(-?\d*\.?\d+)\s*\/\s*(\d*\.?\d+)$/)
  if (m) return Number(m[2]) ? Number(m[1]) / Number(m[2]) : null
  const v = Number(t)
  return Number.isFinite(v) ? v : null
}
const parsed = computed(() => cells.value.map(parse))
const kernel = computed(() => parsed.value.map(v => v ?? 0))
const sum = computed(() => kernel.value.reduce((a, b) => a + b, 0))
const signed = computed(() => Math.abs(sum.value) < 1e-9 && kernel.value.some(v => v !== 0))
const fmtSum = computed(() => {
  const s = sum.value
  return Math.abs(s - Math.round(s)) < 1e-9 ? String(Math.round(s)) : s.toFixed(3)
})
function resetKernel() {
  cells.value = [...IDENTITY]
}

// ---- image + convolution ----
const W = 320
const H = 180
let gray: Float32Array | null = null
const srcCanvas = ref<HTMLCanvasElement>()
const outCanvas = ref<HTMLCanvasElement>()

function render() {
  if (!gray || !outCanvas.value) return
  const k = kernel.value
  const out = new Float32Array(W * H)
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      let s = 0
      for (let j = 0; j < 9; j++) {
        const yy = Math.min(H - 1, Math.max(0, y + Math.floor(j / 3) - 1))
        const xx = Math.min(W - 1, Math.max(0, x + (j % 3) - 1))
        s += k[j] * gray[yy * W + xx]
      }
      out[y * W + x] = s
    }
  }
  const ctx = outCanvas.value.getContext('2d')!
  const im = ctx.createImageData(W, H)
  if (signed.value) {
    // zero-sum kernel (edge detector): blue = negative, white = 0, orange = positive
    const mags = Array.from(out, Math.abs).sort((a, b) => a - b)
    const scale = mags[Math.floor(mags.length * 0.99)] || 1
    for (let i = 0; i < W * H; i++) {
      const t = Math.max(-1, Math.min(1, out[i] / scale))
      const [r, g, b] = t >= 0 ? [255, 121, 0] : [0, 69, 124]
      const a = Math.abs(t)
      im.data.set([255 + (r - 255) * a, 255 + (g - 255) * a, 255 + (b - 255) * a, 255], i * 4)
    }
  }
  else {
    for (let i = 0; i < W * H; i++) {
      const v = Math.max(0, Math.min(255, out[i] * 255))
      im.data.set([v, v, v, 255], i * 4)
    }
  }
  ctx.putImageData(im, 0, 0)
}

onMounted(() => {
  const img = new Image()
  img.onload = () => {
    const c = srcCanvas.value!
    c.width = W
    c.height = H
    const ctx = c.getContext('2d', { willReadFrequently: true })!
    ctx.drawImage(img, 0, 0, W, H)
    const d = ctx.getImageData(0, 0, W, H).data
    gray = new Float32Array(W * H)
    for (let i = 0; i < W * H; i++) gray[i] = (0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2]) / 255
    const g = ctx.createImageData(W, H)
    for (let i = 0; i < W * H; i++) {
      const v = gray[i] * 255
      g.data.set([v, v, v, 255], i * 4)
    }
    ctx.putImageData(g, 0, 0)
    outCanvas.value!.width = W
    outCanvas.value!.height = H
    render()
  }
  img.src = photoUrl
})
watch(kernel, render)

// ---- reference cards: kernels + 1-D profile curves ----
const gauss = (x: number) => Math.exp(-x * x / 2)
const CARDS = [
  { name: 'Sobel X', k: ['−1', '0', '1', '−2', '0', '2', '−1', '0', '1'], f: (x: number) => x * gauss(x), row: [-2, 0, 2], vertical: false, what: 'derivative along x → vertical edges', curve: 'smoothed 1st derivative' },
  { name: 'Sobel Y', k: ['−1', '−2', '−1', '0', '0', '0', '1', '2', '1'], f: (x: number) => x * gauss(x), row: [-2, 0, 2], vertical: true, what: 'derivative along y → horizontal edges', curve: 'same curve, along y' },
  { name: 'Laplacian', k: ['0', '1', '0', '1', '−4', '1', '0', '1', '0'], f: (x: number) => (x * x - 1) * gauss(x), row: [1, -4, 1], vertical: false, what: '2nd derivative → edges & spots, all directions', curve: '2nd derivative' },
  { name: 'Gaussian', k: ['1/16', '2/16', '1/16', '2/16', '4/16', '2/16', '1/16', '2/16', '1/16'], f: gauss, row: [2, 4, 2], vertical: false, what: 'weighted average → blur (sum = 1)', curve: 'Gaussian bell' },
]
// curve path in a 100 x 56 box, x ∈ [-3, 3]; dots = middle row (or column) of the kernel at x = −1.2, 0, 1.2
const CW = 100
const CH = 56
function curvePath(f: (x: number) => number) {
  const ys = Array.from({ length: 61 }, (_, i) => f(-3 + i * 0.1))
  const m = Math.max(...ys.map(Math.abs))
  return ys.map((y, i) => `${i ? 'L' : 'M'}${(i / 60 * CW).toFixed(1)} ${(CH / 2 - y / m * (CH / 2 - 5)).toFixed(1)}`).join(' ')
}
function dots(row: number[]) {
  const m = Math.max(...row.map(Math.abs))
  return row.map((v, i) => ({ x: CW / 2 + (i - 1) * 1.2 / 6 * CW, y: CH / 2 - v / m * (CH / 2 - 5) }))
}
</script>

<template>
  <div class="kp">
    <div class="top">
      <!-- kernel editor -->
      <div class="editor">
        <div class="hd">kernel <span class="sub">3 × 3</span></div>
        <div class="grid">
          <input
            v-for="(c, i) in cells" :key="i" v-model="cells[i]" type="text" inputmode="decimal" spellcheck="false"
            :class="{ bad: parsed[i] === null, center: i === 4 }" :aria-label="`kernel weight ${Math.floor(i / 3) + 1},${(i % 3) + 1}`"
            @keydown.stop
          >
        </div>
        <div class="sum">sum = <b>{{ fmtSum }}</b></div>
        <div v-if="signed" class="hint">sum 0: shows changes only</div>
        <div v-else-if="Math.abs(sum - 1) > 1e-9 && sum !== 0" class="hint">sum ≠ 1: image gets {{ sum > 1 ? 'brighter' : 'darker' }}</div>
        <div v-else class="hint">&nbsp;</div>
        <button class="btn" @click="resetKernel">reset to identity</button>
      </div>
      <div class="op">∗</div>
      <!-- images -->
      <figure>
        <figcaption class="hd">input <span class="sub">grayscale, 320 × 180</span></figcaption>
        <canvas ref="srcCanvas" />
      </figure>
      <div class="op">→</div>
      <figure>
        <figcaption class="hd">output
          <span v-if="signed" class="sub"><span class="neg">■</span> negative · <span class="pos">■</span> positive</span>
          <span v-else class="sub">grayscale</span>
        </figcaption>
        <canvas ref="outCanvas" />
      </figure>
    </div>
    <div class="credit">Photo (cropped): Poppelsdorfer Schloss, Bonn, by Wolkenkratzer, CC BY-SA 3.0, via Wikimedia Commons</div>

    <!-- reference cards -->
    <div class="cards">
      <div v-for="c in CARDS" :key="c.name" class="card">
        <div class="cname">{{ c.name }}</div>
        <div class="cbody">
          <div class="mini">
            <span v-for="(v, i) in c.k" :key="i" :class="{ neg: v.startsWith('−'), pos: !v.startsWith('−') && v !== '0' }">{{ v }}</span>
          </div>
          <svg :viewBox="`0 0 ${CW} ${CH}`" class="curve" :class="{ vert: c.vertical }">
            <line x1="0" :y1="CH / 2" :x2="CW" :y2="CH / 2" stroke="#c9ced3" />
            <line :x1="CW / 2" y1="2" :x2="CW / 2" :y2="CH - 2" stroke="#e3e6e9" />
            <path :d="curvePath(c.f)" fill="none" stroke="#00457c" stroke-width="2" />
            <circle v-for="(d, i) in dots(c.row)" :key="i" :cx="d.x" :cy="d.y" r="3.2" fill="#ff7900" />
          </svg>
        </div>
        <div class="what">{{ c.what }}</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.kp { display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: #1f2328; }
.top { display: flex; align-items: flex-start; gap: 10px; justify-content: center; }
.hd { font-weight: 700; color: #005172; font-size: 14px; margin-bottom: 4px; }
.sub { font-weight: 400; color: #5f6368; font-size: 11.5px; }
.editor { width: 150px; }
.grid { display: grid; grid-template-columns: repeat(3, 46px); gap: 3px; }
.grid input {
  width: 46px; height: 30px; box-sizing: border-box; text-align: center; font: 600 14px ui-monospace, Menlo, monospace;
  border: 1.5px solid #9aa3ab; border-radius: 5px; background: #fff; color: #1f2328; padding: 0;
}
.grid input.center { background: #fff1e5; }
.grid input:focus { outline: none; border-color: #00457c; box-shadow: 0 0 0 2px rgba(0, 69, 124, .2); }
.grid input.bad { border-color: #d62728; background: #fdecec; }
.sum { margin-top: 6px; font-size: 13px; }
.hint { font-size: 11px; color: #b35500; min-height: 15px; }
.btn {
  margin-top: 4px; font: 600 11.5px inherit; color: #00457c; background: #e8f0f8; border: 1px solid #00457c;
  border-radius: 6px; padding: 3px 8px; cursor: pointer;
}
.btn:hover { background: #d3e2f1; }
figure { margin: 0; }
canvas { display: block; width: 280px; height: 158px; border: 1px solid #c9ced3; border-radius: 3px; }
.op { align-self: center; font-size: 26px; color: #005172; margin-top: 16px; }
.neg { color: #00457c; }
.pos { color: #b35500; }
.credit { text-align: right; font-size: 9.5px; color: #8a9096; margin-top: -2px; }
.cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
.card { border: 1px solid #d7d9d8; border-radius: 8px; padding: 6px 8px; background: #fafbfc; }
.cname { font-weight: 700; color: #005172; font-size: 13px; }
.cbody { display: flex; align-items: center; gap: 8px; }
.mini { display: grid; grid-template-columns: repeat(3, auto); gap: 1px 6px; font: 600 11px ui-monospace, Menlo, monospace; text-align: right; }
.mini span { color: #9aa3ab; }
.mini span.neg { color: #00457c; }
.mini span.pos { color: #b35500; }
.curve { width: 80px; height: 45px; flex: none; }
.curve.vert { transform: rotate(90deg); }
.what { font-size: 10.5px; color: #5f6368; line-height: 1.25; margin-top: 2px; }
</style>

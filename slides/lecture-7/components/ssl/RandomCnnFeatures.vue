<!--
Structure in data through a random CNN: the whole Sentinel-2 scene of Bonn (640 × 640 px at 10 m,
downsampled to 320 × 320 at 20 m) is passed through three randomly initialised convolutional layers
(5 × 5 kernels, 16 channels, ReLU, no pooling – every pixel keeps its own feature vector).
For each layer, the 16-D feature of every pixel is projected onto its first three principal components,
shown as RGB. No training: the structure (river, forest, dense city, fields) comes from the
inductive bias of convolutions (local, translation-equivariant filters) alone.
"new random weights" draws a new network – the colours change, the structure stays.
-->
<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import * as tf from '@tensorflow/tfjs'
import sceneUrl from '../../assets/ssl/tile2vec/bonn-s2.jpg'

const S = 320 // working resolution
const CH = 16
const KS = 5
const inEl = ref<HTMLCanvasElement>()
const outEls = ref<HTMLCanvasElement[]>([])
const busy = ref(true)
const seedNo = ref(1)
let input: tf.Tensor4D | null = null

async function loadInput() {
  const img = new Image()
  img.src = sceneUrl
  await img.decode()
  const c = inEl.value!
  c.width = c.height = S
  const ctx = c.getContext('2d', { willReadFrequently: true })!
  ctx.imageSmoothingQuality = 'high'
  ctx.drawImage(img, 0, 0, S, S)
  input = tf.tidy(() => tf.browser.fromPixels(c).toFloat().div(255).sub(0.4).expandDims(0) as tf.Tensor4D)
}

// first three principal components of a [n, C] matrix (power iteration on the C × C covariance)
function pcaRgb(feat: tf.Tensor2D): Uint8ClampedArray {
  const [n, C] = feat.shape
  const { centred, cov } = tf.tidy(() => {
    const centred = feat.sub(feat.mean(0)) as tf.Tensor2D
    return { centred: tf.keep(centred), cov: tf.keep(centred.transpose().matMul(centred).div(n) as tf.Tensor2D) }
  })
  const M = cov.arraySync() as number[][]
  cov.dispose()
  const axes: number[][] = []
  for (let k = 0; k < 3; k++) {
    let v = Array.from({ length: C }, (_, j) => Math.cos(j * (k + 1) + 0.3))
    for (let it = 0; it < 150; it++) {
      let w = v.map((_, a) => M[a].reduce((s, m, b) => s + m * v[b], 0))
      for (const u of axes) { const d = w.reduce((s, x, j) => s + x * u[j], 0); w = w.map((x, j) => x - d * u[j]) }
      const nn = Math.hypot(...w) || 1
      v = w.map(x => x / nn)
    }
    axes.push(v)
  }
  const proj = tf.tidy(() => centred.matMul(tf.tensor2d(axes).transpose()))
  centred.dispose()
  const p = proj.dataSync() as Float32Array
  proj.dispose()
  // robust per-component scaling to [0, 255] (2–98 % quantiles)
  const out = new Uint8ClampedArray(n * 4)
  for (let k = 0; k < 3; k++) {
    const col = Array.from({ length: n }, (_, i) => p[i * 3 + k]).sort((a, b) => a - b)
    const lo = col[Math.floor(0.02 * (n - 1))], hi = col[Math.floor(0.98 * (n - 1))]
    for (let i = 0; i < n; i++) out[i * 4 + k] = (255 * (p[i * 3 + k] - lo)) / (hi - lo || 1)
  }
  for (let i = 0; i < n; i++) out[i * 4 + 3] = 255
  return out
}

async function run() {
  if (!input) return
  busy.value = true
  await tf.nextFrame()
  let x: tf.Tensor4D = input
  let cin = 3
  for (let l = 0; l < 3; l++) {
    const w = tf.randomNormal([KS, KS, cin, CH], 0, Math.sqrt(2 / (KS * KS * cin)), 'float32', seedNo.value * 10 + l) as tf.Tensor4D
    const y = tf.tidy(() => tf.relu(tf.conv2d(x, w, 1, 'same')) as tf.Tensor4D)
    w.dispose()
    if (x !== input) x.dispose()
    x = y
    cin = CH
    const rgb = tf.tidy(() => x.reshape([S * S, CH]) as tf.Tensor2D)
    const px = pcaRgb(rgb)
    rgb.dispose()
    const c = outEls.value[l]
    if (c) {
      c.width = c.height = S
      c.getContext('2d')!.putImageData(new ImageData(px, S, S), 0, 0)
    }
    await tf.nextFrame()
  }
  if (x !== input) x.dispose()
  busy.value = false
}
function reseed() { seedNo.value++; run() }

onMounted(async () => {
  await tf.ready()
  await loadInput()
  await run()
})
onBeforeUnmount(() => input?.dispose())
</script>

<template>
  <div class="rcf">
    <div class="panel">
      <div class="hd">Sentinel-2 input</div>
      <canvas ref="inEl" class="img" />
    </div>
    <div v-for="l in 3" :key="l" class="panel">
      <div class="hd">after conv layer {{ l }}</div>
      <div class="wrap">
        <canvas :ref="el => { if (el) outEls[l - 1] = el as HTMLCanvasElement }" class="img" />
        <div v-if="busy" class="overlay">computing…</div>
      </div>
    </div>
  </div>
  <div class="foot">
    <span>Random 5×5 convolutions (16 channels, ReLU, no pooling) · colour = first 3 principal components per pixel</span>
    <button class="btn" :disabled="busy" @click.stop="reseed">↺ new random weights</button>
  </div>
</template>

<style scoped>
.rcf { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; font-family: 'Exo 2', Arial, sans-serif; }
.panel { display: flex; flex-direction: column; gap: 4px; }
.hd { font-size: 12.5px; font-weight: 700; color: #123b65; }
.wrap { position: relative; }
.img { width: 100%; aspect-ratio: 1; border-radius: 6px; display: block; background: #eef2f6; }
.overlay { position: absolute; inset: 0; display: grid; place-items: center; font-size: 12px; color: #42596d; background: rgba(255, 255, 255, .6); border-radius: 6px; }
.foot { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-top: 8px; font-family: 'Exo 2', Arial, sans-serif; font-size: 11px; color: #52697d; }
.btn { white-space: nowrap; font-family: inherit; font-size: 12px; font-weight: 700; color: #00457c; background: #eaf3fb; border: 1.3px solid #3d7fb8; border-radius: 7px; padding: 3px 10px; cursor: pointer; }
.btn:disabled { opacity: .4; cursor: default; }
</style>

// Train the lecture-6 MNIST autoencoder offline (same subset and architecture as
// components/ssl/MnistAutoencoderDemo.vue) and store the weights as float16 for the
// "trained weights" button of the demo.
// usage: node train.cjs train-images-idx3-ubyte.gz train-labels-idx1-ubyte.gz <outDir> [epochs] [dim]
const tf = require('@tensorflow/tfjs')
const fs = require('fs'), zlib = require('zlib'), path = require('path')
const [imgGz, lblGz, outDir, ep = '40', dim = '3'] = process.argv.slice(2)
const D = +dim // size of the code z
const img = zlib.gunzipSync(fs.readFileSync(imgGz)), lbl = zlib.gunzipSync(fs.readFileSync(lblGz))
// identical selection to make.cjs
const PER = 300
let seed = 42; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
const idx = Array.from({ length: 60000 }, (_, i) => i)
for (let i = idx.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]] }
const cnt = Array(10).fill(0), sel = []
for (const i of idx) { const c = lbl[8 + i]; if (cnt[c] < PER) { cnt[c]++; sel.push(i) } if (sel.length === PER * 10) break }
const X = new Float32Array(sel.length * 784)
sel.forEach((s, n) => { for (let p = 0; p < 784; p++) X[n * 784 + p] = img[16 + s * 784 + p] / 255 })
const xs = tf.tensor2d(X, [sel.length, 784])

let wseed = 7
const dense = cfg => tf.layers.dense({ kernelInitializer: tf.initializers.glorotUniform({ seed: wseed++ }), ...cfg })
const enc = tf.sequential({ layers: [dense({ inputShape: [784], units: 256, activation: 'relu' }), dense({ units: 64, activation: 'relu' }), dense({ units: D })] })
const dec = tf.sequential({ layers: [dense({ inputShape: [D], units: 64, activation: 'relu' }), dense({ units: 256, activation: 'relu' }), dense({ units: 784, activation: 'sigmoid' })] })
const ae = tf.sequential({ layers: [enc, dec] })
ae.compile({ optimizer: tf.train.adam(0.002), loss: 'binaryCrossentropy' })

function toHalf(f) { // float32 -> IEEE 754 binary16
  const b = new DataView(new ArrayBuffer(4)); b.setFloat32(0, f); const x = b.getUint32(0)
  const s = (x >>> 16) & 0x8000, e = ((x >>> 23) & 0xff) - 127 + 15, m = x & 0x7fffff
  if (e <= 0) return s | (e < -10 ? 0 : ((m | 0x800000) >> (1 - e + 13)))
  if (e >= 31) return s | 0x7c00
  return s | (e << 10) | (m >> 13)
}
const losses = []
;(async () => {
  losses.push((await ae.evaluate(xs, xs, { batchSize: 500 }).data())[0])
  for (let e = 1; e <= +ep; e++) {
    const h = await ae.fit(xs, xs, { epochs: 1, batchSize: 64, shuffle: true, verbose: 0 })
    losses.push(h.history.loss[0])
    console.log(e, h.history.loss[0].toFixed(4))
  }
  const ws = ae.getWeights()
  const shapes = ws.map(w => w.shape)
  const flat = ws.flatMap(w => Array.from(w.dataSync()))
  const half = new Uint16Array(flat.map(toHalf))
  fs.writeFileSync(path.join(outDir, 'mnist-ae-weights.bin'), Buffer.from(half.buffer))
  fs.writeFileSync(path.join(outDir, 'mnist-ae-weights.json'), JSON.stringify({ epochs: +ep, dim: D, shapes, losses: losses.map(l => +l.toFixed(4)) }))
  console.log('saved', half.length, 'weights')
})()

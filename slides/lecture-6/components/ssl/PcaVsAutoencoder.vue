<script setup lang="ts">
// 2-D data on a curved manifold (an arc). A linear autoencoder with squared loss
// recovers the PCA subspace: reconstructions lie on the first principal axis.
// A nonlinear autoencoder can follow the curve (idealized here: nearest point on the arc).
// Clicks: 0 data · 1 linear autoencoder = PCA · 2 nonlinear autoencoder.
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'

const { $clicks } = useSlideContext()
const step = computed(() => $clicks.value)

// deterministic noisy points on an arc
let seed = 3
const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
const N = 40
const pts = Array.from({ length: N }, (_, i) => {
  const t = 0.15 * Math.PI + (0.7 * Math.PI * i) / (N - 1)
  const r = 1 + (rand() - 0.5) * 0.12
  return { x: r * Math.cos(t), y: r * Math.sin(t) }
})
// PCA: mean and first principal axis
const mx = pts.reduce((a, p) => a + p.x, 0) / N
const my = pts.reduce((a, p) => a + p.y, 0) / N
let sxx = 0, syy = 0, sxy = 0
for (const p of pts) { sxx += (p.x - mx) ** 2; syy += (p.y - my) ** 2; sxy += (p.x - mx) * (p.y - my) }
const ang = 0.5 * Math.atan2(2 * sxy, sxx - syy)
const ux = Math.cos(ang), uy = Math.sin(ang)
const pca = pts.map((p) => { const s = (p.x - mx) * ux + (p.y - my) * uy; return { x: mx + s * ux, y: my + s * uy } })
// idealized nonlinear AE: nearest point on the unit arc
const arc = pts.map((p) => { const n = Math.hypot(p.x, p.y); return { x: p.x / n, y: p.y / n } })
const mse = (rec: { x: number, y: number }[]) => rec.reduce((a, r, i) => a + (r.x - pts[i].x) ** 2 + (r.y - pts[i].y) ** 2, 0) / N
const errPca = mse(pca)
const errArc = mse(arc)

// plot coordinates
const W = 420, H = 250
const X = (x: number) => W / 2 + x * 170
const Y = (y: number) => H - 20 - y * 190
const arcPath = Array.from({ length: 60 }, (_, i) => { const t = 0.12 * Math.PI + (0.76 * Math.PI * i) / 59; return `${i ? 'L' : 'M'}${X(Math.cos(t))} ${Y(Math.sin(t))}` }).join(' ')
</script>

<template>
  <div class="pca-ae">
    <svg :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="Points on a curve: a linear autoencoder projects them onto a straight line (PCA), a nonlinear autoencoder onto the curve">
      <!-- linear AE = PCA -->
      <g class="fade" :class="{ 'is-gone': step !== 1 }">
        <line :x1="X(mx - 1.25 * ux)" :y1="Y(my - 1.25 * uy)" :x2="X(mx + 1.25 * ux)" :y2="Y(my + 1.25 * uy)" class="pc-line" />
        <line v-for="(p, i) in pts" :key="`e${i}`" :x1="X(p.x)" :y1="Y(p.y)" :x2="X(pca[i].x)" :y2="Y(pca[i].y)" class="err" />
        <circle v-for="(p, i) in pca" :key="`r${i}`" :cx="X(p.x)" :cy="Y(p.y)" r="3" class="rec lin" />
      </g>
      <!-- nonlinear AE -->
      <g class="fade" :class="{ 'is-gone': step < 2 }">
        <path :d="arcPath" class="arc-line" />
        <line v-for="(p, i) in pts" :key="`e2${i}`" :x1="X(p.x)" :y1="Y(p.y)" :x2="X(arc[i].x)" :y2="Y(arc[i].y)" class="err" />
        <circle v-for="(p, i) in arc" :key="`a${i}`" :cx="X(p.x)" :cy="Y(p.y)" r="3" class="rec nonlin" />
      </g>
      <circle v-for="(p, i) in pts" :key="`p${i}`" :cx="X(p.x)" :cy="Y(p.y)" r="3.6" class="data" />
    </svg>
    <div class="legend">
      <div><span class="dot data" /> data</div>
      <div class="fade" :class="{ 'is-gone': step < 1 }"><span class="dot lin" /> linear AE = PCA · error {{ errPca.toFixed(3) }}</div>
      <div class="fade" :class="{ 'is-gone': step < 2 }"><span class="dot nonlin" /> nonlinear AE · error {{ errArc.toFixed(3) }}</div>
    </div>
  </div>
</template>

<style scoped>
.pca-ae { display: flex; align-items: center; gap: 18px; font-family: 'Exo 2', Arial, sans-serif; }
svg { width: 70%; height: auto; display: block; }
.data { fill: #00457c; }
.rec.lin { fill: #f29400; }
.rec.nonlin { fill: #2f8a4a; }
.pc-line { stroke: #f29400; stroke-width: 2; }
.arc-line { fill: none; stroke: #2f8a4a; stroke-width: 2; }
.err { stroke: #9aa6b2; stroke-width: 1; }
.legend { display: flex; flex-direction: column; gap: 10px; font-size: 14px; color: #263c4f; }
.dot { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
.dot.data { background: #00457c; }
.dot.lin { background: #f29400; }
.dot.nonlin { background: #2f8a4a; }
.fade { transition: opacity 600ms ease; }
.fade.is-gone { opacity: 0; }
</style>

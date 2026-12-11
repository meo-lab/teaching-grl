// Shared state for the MNIST demos (MnistMlpDemo.vue, MnistTinyCnnDemo.vue): a binary 28x28 drawing that can be
// shifted (arrow buttons, sweep) without losing pixels, drawing with the pointer, MNIST samples.
import type { Ref } from 'vue'
import { computed, onBeforeUnmount, ref, shallowRef, triggerRef } from 'vue'
import { SHIFT_SAMPLES } from './mnistShiftSamples'

export const N = 28
export const D = N * N
const MAXS = 10

export function sampleBits(k: number, samples: readonly string[] = SHIFT_SAMPLES) {
  const bits = BigInt(`0x${samples[k]}`).toString(2).padStart(D, '0')
  return Uint8Array.from(bits, ch => (ch === '1' ? 1 : 0))
}

export function useShiftableDigit(svg: Ref<SVGSVGElement | undefined>, grid: { x: number, y: number, cell: number }, samples: readonly string[] = SHIFT_SAMPLES) {
  const base = shallowRef(new Uint8Array(D))
  const dx = ref(0)
  const dy = ref(0)
  const hover = ref(-1) // displayed cell under the pointer

  const img = computed(() => {
    const b = base.value
    const y = new Uint8Array(D)
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        const rr = r + dy.value
        const cc = c + dx.value
        if (b[r * N + c] && rr >= 0 && rr < N && cc >= 0 && cc < N) y[rr * N + cc] = 1
      }
    }
    return y
  })
  const empty = computed(() => !img.value.some(v => v))

  // ---- actions ----
  let sweepTimer: ReturnType<typeof setInterval> | undefined
  const sweeping = ref(false)
  function stopSweep() {
    clearInterval(sweepTimer)
    sweeping.value = false
  }
  function move(ddx: number, ddy: number) {
    stopSweep()
    dx.value = Math.max(-MAXS, Math.min(MAXS, dx.value + ddx))
    dy.value = Math.max(-MAXS, Math.min(MAXS, dy.value + ddy))
  }
  function center() {
    stopSweep()
    dx.value = 0
    dy.value = 0
  }
  function clear() {
    stopSweep()
    base.value.fill(0)
    triggerRef(base)
    dx.value = 0
    dy.value = 0
  }
  let sampleIdx = -1
  function loadSample() {
    stopSweep()
    sampleIdx = (sampleIdx + 1) % samples.length
    base.value = sampleBits(sampleIdx, samples)
    dx.value = 0
    dy.value = 0
  }
  function sweep() {
    if (sweeping.value) return stopSweep()
    // 0 → +7 → −7 → 0 horizontally
    const seq = [...Array(8).keys(), ...Array.from({ length: 14 }, (_, i) => 6 - i), ...Array.from({ length: 7 }, (_, i) => -6 + i)]
    let k = 0
    dy.value = 0
    sweeping.value = true
    sweepTimer = setInterval(() => {
      dx.value = seq[k++]
      if (k >= seq.length) stopSweep()
    }, 220)
  }
  onBeforeUnmount(stopSweep)

  // ---- drawing ----
  let drawing = false
  let erase = false
  let last: [number, number] | null = null
  function toGrid(e: PointerEvent): [number, number] {
    const pt = svg.value!.createSVGPoint()
    pt.x = e.clientX
    pt.y = e.clientY
    const p = pt.matrixTransform(svg.value!.getScreenCTM()!.inverse())
    return [(p.x - grid.x) / grid.cell, (p.y - grid.y) / grid.cell]
  }
  function stamp(u: number, v: number) {
    // u, v in displayed coordinates; write into the unshifted base drawing
    const R = 1.05
    for (let r = Math.floor(v - R); r <= Math.ceil(v + R); r++) {
      for (let c = Math.floor(u - R); c <= Math.ceil(u + R); c++) {
        if ((c + 0.5 - u) ** 2 + (r + 0.5 - v) ** 2 > R * R) continue
        const br = r - dy.value
        const bc = c - dx.value
        if (r < 0 || c < 0 || r >= N || c >= N || br < 0 || bc < 0 || br >= N || bc >= N) continue
        base.value[br * N + bc] = erase ? 0 : 1
      }
    }
  }
  function paintTo(u: number, v: number) {
    const [u0, v0] = last ?? [u, v]
    const steps = Math.max(1, Math.ceil(Math.hypot(u - u0, v - v0) / 0.25))
    for (let s = 0; s <= steps; s++) stamp(u0 + (u - u0) * s / steps, v0 + (v - v0) * s / steps)
    last = [u, v]
    triggerRef(base)
  }
  function down(e: PointerEvent) {
    e.preventDefault()
    stopSweep()
    ;(e.target as Element).setPointerCapture(e.pointerId)
    drawing = true
    erase = e.button === 2 || e.shiftKey
    last = null
    paintTo(...toGrid(e))
  }
  function pmove(e: PointerEvent) {
    const [u, v] = toGrid(e)
    hover.value = u >= 0 && v >= 0 && u < N && v < N ? Math.floor(v) * N + Math.floor(u) : -1
    if (drawing) paintTo(u, v)
  }
  function up() {
    drawing = false
    last = null
  }
  function leave() {
    hover.value = -1
  }

  return { base, dx, dy, hover, img, empty, sweeping, move, center, clear, loadSample, sweep, stopSweep, down, pmove, up, leave }
}

<script setup>
// Inline KaTeX formula for use inside SVG <foreignObject> labels.
import { computed } from 'vue'
import katex from 'katex'
import 'katex/dist/katex.min.css'

const props = defineProps({
  tex: { type: String, required: true },
  size: { type: Number, default: 16 },
  color: { type: String, default: 'currentColor' },
  bold: { type: Boolean, default: false },
})
// MathML output on purpose: KaTeX's HTML output uses position:relative spans, which Safari/WebKit
// draws at the wrong place inside SVG <foreignObject> (formulas pile up in the figure's top-left corner).
// Native MathML has no positioned boxes and renders correctly in Safari, Chrome and Firefox.
// Chrome's MathML ignores mathvariant="double-struck" (\mathbb{R} would show as R), so
// replace such letters by their Unicode double-struck characters (ℝ, ℕ, ...).
const doubleStruck = { C: 'ℂ', H: 'ℍ', N: 'ℕ', P: 'ℙ', Q: 'ℚ', R: 'ℝ', Z: 'ℤ' }
const ds = c => doubleStruck[c] || String.fromCodePoint(0x1D538 + c.charCodeAt(0) - 65)
const html = computed(() => katex
  .renderToString(props.tex, { throwOnError: false, displayMode: false, output: 'mathml' })
  .replace(/<mi mathvariant="double-struck">([A-Z])<\/mi>/g, (_, c) => `<mi mathvariant="normal">${ds(c)}</mi>`))
</script>

<template>
  <span class="svg-math" :style="{ fontSize: `${size}px`, color, fontWeight: bold ? 700 : 400 }" v-html="html" />
</template>

<style>
.svg-math { display: inline-block; white-space: nowrap; }
.svg-math .katex { font-size: 1em; }
.svg-math math { font-family: 'KaTeX_Main', 'Latin Modern Math', 'STIX Two Math', 'Times New Roman', serif; font-size: 1.12em; }
</style>

<!--
CLIP overview, reconstructed after Radford et al. (2021), Learning Transferable Visual Models From
Natural Language Supervision, Fig. 1 (main-diagrams.pdf in the arXiv source): (1) contrastive
pre-training on image–text pairs, (2) a zero-shot classifier from label text, (3) zero-shot prediction.
Redrawn as editable SVG; the paper's dog photos are replaced by a photo of Poppelsdorf Palace (Bonn)
and the example texts adapted accordingly.
-->
<script setup lang="ts">
import photo from '../../assets/architectures/poppelsdorf-castle-320.jpg'

const N = ['1', '2', '3', '…', 'N']
const TX = [308, 343, 378, 413, 449] // left edges of the 5 matrix columns
const W = 35
const IY = [170, 205, 240, 275, 310] // top edges of the 5 image rows (panel 1)
const labels = ['plane', 'car', 'castle', '⋮', 'bird']
const LY = [37, 64, 90, 117, 143]
const TX2 = [793, 828, 863, 898, 934] // text-embedding row in panel 3
const tCx = (i: number) => TX[i] + W / 2
</script>

<template>
  <svg class="clip-ov" viewBox="0 0 1000 352" role="img" aria-label="CLIP: contrastive pre-training of an image and a text encoder on image–text pairs; a zero-shot classifier from label text; zero-shot prediction">
    <defs>
      <marker id="co-ar" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" class="mk" /></marker>
      <clipPath id="co-ph"><rect width="1" height="1" /></clipPath>
    </defs>

    <!-- ================= (1) contrastive pre-training ================= -->
    <text x="20" y="22" class="title">(1) Contrastive pre-training</text>
    <!-- text stack -->
    <rect v-for="o in [9, 6, 3]" :key="`ts${o}`" :x="25 + o" :y="70 + o" width="80" height="44" class="card" />
    <rect x="25" y="70" width="80" height="44" class="card" />
    <text x="65" y="88" text-anchor="middle" class="mono">Poppelsdorf</text>
    <text x="65" y="102" text-anchor="middle" class="mono">Palace, Bonn</text>
    <path d="M117 99 H148" class="ln" marker-end="url(#co-ar)" />
    <path d="M150 46 L220 64 L220 135 L150 152 Z" class="enc-t" />
    <text x="185" y="96" text-anchor="middle" class="enc-l">Text</text>
    <text x="185" y="110" text-anchor="middle" class="enc-l">Encoder</text>
    <path d="M220 99 H467" class="ln" />
    <path v-for="i in [0, 1, 2, 4]" :key="`ta${i}`" :d="`M${tCx(i)} 99 V123`" class="ln" marker-end="url(#co-ar)" />
    <text :x="tCx(3)" y="112" text-anchor="middle" class="sm">…</text>
    <g v-for="(n, i) in N" :key="`t${i}`">
      <rect :x="TX[i]" y="125" :width="W" height="35" class="emb-t" />
      <text :x="tCx(i)" y="147" text-anchor="middle" class="lbl">{{ n === '…' ? '…' : 'T' }}<tspan v-if="n !== '…'" class="sub" dy="3">{{ n }}</tspan></text>
    </g>
    <!-- image stack -->
    <image v-for="o in [8, 4]" :key="`is${o}`" :href="photo" :x="37 + o" :y="223 + o" width="66" height="66" preserveAspectRatio="xMidYMid slice" class="stack" />
    <image :href="photo" x="37" y="223" width="66" height="66" preserveAspectRatio="xMidYMid slice" />
    <rect x="37" y="223" width="66" height="66" class="photo-frame" />
    <path d="M115 257 H148" class="ln" marker-end="url(#co-ar)" />
    <path d="M150 205 L220 222 L220 293 L150 310 Z" class="enc-i" />
    <text x="185" y="254" text-anchor="middle" class="enc-l">Image</text>
    <text x="185" y="268" text-anchor="middle" class="enc-l">Encoder</text>
    <path d="M220 257 H243" class="ln" />
    <path d="M243 187 V327" class="ln" />
    <path v-for="i in [0, 1, 2, 4]" :key="`ia${i}`" :d="`M243 ${IY[i] + 17.5} H263`" class="ln" marker-end="url(#co-ar)" />
    <text x="252" y="296" text-anchor="middle" class="sm">⋮</text>
    <g v-for="(n, r) in N" :key="`i${r}`">
      <rect x="265" :y="IY[r]" :width="W" height="35" class="emb-i" />
      <text x="282.5" :y="IY[r] + 22" text-anchor="middle" class="lbl">{{ n === '…' ? '⋮' : 'I' }}<tspan v-if="n !== '…'" class="sub" dy="3">{{ n }}</tspan></text>
      <!-- matrix row -->
      <g v-for="(m, c) in N" :key="`c${c}`">
        <rect :x="TX[c]" :y="IY[r]" :width="W" height="35" class="cell" :class="{ diag: r === c }" />
        <text :x="tCx(c)" :y="IY[r] + 22" text-anchor="middle" class="cl">
          <template v-if="n === '…' || m === '…'">{{ n === '…' && m === '…' ? '⋱' : n === '…' ? '⋮' : '…' }}</template>
          <template v-else>I<tspan class="sub" dy="2.5">{{ n }}</tspan><tspan dy="-2.5">·T</tspan><tspan class="sub" dy="2.5">{{ m }}</tspan></template>
        </text>
      </g>
    </g>

    <!-- ================= (2) classifier from label text ================= -->
    <text x="504" y="22" class="title">(2) Create dataset classifier from label text</text>
    <g v-for="(l, i) in labels" :key="`l${i}`">
      <rect v-if="l !== '⋮'" x="511" :y="LY[i]" width="44" height="26" class="lab" />
      <text x="533" :y="LY[i] + 17" text-anchor="middle" :class="l === '⋮' ? 'sm' : 'mono pink'">{{ l }}</text>
      <path v-if="l !== '⋮'" :d="`M555 ${LY[i] + 13} H577`" class="ln" />
    </g>
    <text x="568" y="134" text-anchor="middle" class="sm">⋮</text>
    <path d="M577 50 V156" class="ln" />
    <path d="M577 103 H597" class="ln" marker-end="url(#co-ar)" />
    <rect x="599" y="86" width="88" height="35" class="prompt" />
    <text x="643" y="100" text-anchor="middle" class="mono">A photo of</text>
    <text x="643" y="114" text-anchor="middle" class="mono">a <tspan class="pink">{object}</tspan>.</text>
    <path d="M687 103 H711" class="ln" marker-end="url(#co-ar)" />
    <path d="M713 50 L783 67 L783 138 L713 156 Z" class="enc-t" />
    <text x="748" y="100" text-anchor="middle" class="enc-l">Text</text>
    <text x="748" y="114" text-anchor="middle" class="enc-l">Encoder</text>
    <path d="M783 103 H951" class="ln" />
    <path v-for="i in [0, 1, 2, 4]" :key="`ta2${i}`" :d="`M${TX2[i] + W / 2} 103 V202`" class="ln" marker-end="url(#co-ar)" />
    <text :x="TX2[3] + W / 2" y="128" text-anchor="middle" class="sm">…</text>
    <g v-for="(n, i) in N" :key="`t2${i}`">
      <rect :x="TX2[i]" y="204" :width="W" height="35" class="emb-t" />
      <text :x="TX2[i] + W / 2" y="226" text-anchor="middle" class="lbl">{{ n === '…' ? '…' : 'T' }}<tspan v-if="n !== '…'" class="sub" dy="3">{{ n }}</tspan></text>
    </g>

    <!-- ================= (3) zero-shot prediction ================= -->
    <text x="504" y="198" class="title">(3) Use for zero-shot prediction</text>
    <image :href="photo" x="572" y="239" width="53" height="53" preserveAspectRatio="xMidYMid slice" />
    <rect x="572" y="239" width="53" height="53" class="photo-frame" />
    <path d="M625 266 H650" class="ln" marker-end="url(#co-ar)" />
    <path d="M652 213 L722 230 L722 302 L652 319 Z" class="enc-i" />
    <text x="687" y="262" text-anchor="middle" class="enc-l">Image</text>
    <text x="687" y="276" text-anchor="middle" class="enc-l">Encoder</text>
    <path d="M722 266 H747" class="ln" marker-end="url(#co-ar)" />
    <rect x="749" y="249" :width="W" height="35" class="emb-i" />
    <text x="766.5" y="271" text-anchor="middle" class="lbl">I<tspan class="sub" dy="3">1</tspan></text>
    <g v-for="(m, c) in N" :key="`z${c}`">
      <rect :x="TX2[c]" y="249" :width="W" height="35" class="cell" :class="{ diag: c === 2 }" />
      <text :x="TX2[c] + W / 2" y="271" text-anchor="middle" class="cl">
        <template v-if="m === '…'">…</template>
        <template v-else>I<tspan class="sub" dy="2.5">1</tspan><tspan dy="-2.5">·T</tspan><tspan class="sub" dy="2.5">{{ m }}</tspan></template>
      </text>
    </g>
    <path :d="`M${TX2[2] + W / 2} 284 V308`" class="ln" marker-end="url(#co-ar)" />
    <rect x="837" y="310" width="88" height="35" class="prompt" />
    <text x="881" y="324" text-anchor="middle" class="mono">A photo of</text>
    <text x="881" y="338" text-anchor="middle" class="mono">a <tspan class="pink">castle</tspan>.</text>
  </svg>
</template>

<style scoped>
.clip-ov { width: 100%; height: auto; display: block; font-family: Arial, Helvetica, sans-serif; }
.title { font-size: 12.5px; fill: #111; }
.mk { fill: #333; }
.ln { fill: none; stroke: #333; stroke-width: 1; }
.card { fill: #fff; stroke: #999; stroke-width: 1; }
.mono { font-family: 'Courier New', Courier, monospace; font-size: 9.5px; fill: #222; }
.pink { fill: #c27ba0; }
.enc-t { fill: #e1d5e7; stroke: #9673a6; stroke-width: 1; }
.enc-i { fill: #d5e8d4; stroke: #82b366; stroke-width: 1; }
.enc-l { font-size: 10.5px; fill: #111; }
.emb-t { fill: #e1d5e7; stroke: #9673a6; stroke-width: 1; }
.emb-i { fill: #d5e8d4; stroke: #82b366; stroke-width: 1; }
.lbl { font-family: 'Times New Roman', Georgia, serif; font-size: 11px; fill: #111; }
.cl { font-family: 'Times New Roman', Georgia, serif; font-size: 9.5px; fill: #111; }
.sub { font-size: 7px; }
.sm { font-size: 10px; fill: #333; }
.cell { fill: #fff; stroke: #b3b3b3; stroke-width: 1; }
.cell.diag { fill: #dae8fc; }
.lab { fill: #fff; stroke: #999; stroke-width: 1; }
.prompt { fill: #fff; stroke: #222; stroke-width: 1.2; }
.photo-frame { fill: none; stroke: #444; stroke-width: .8; }
.stack { opacity: .85; }
</style>

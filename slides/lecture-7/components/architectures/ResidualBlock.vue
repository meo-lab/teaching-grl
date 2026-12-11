<!--
Residual block (He et al. 2016, Fig. 2), redrawn: the input x goes through two weight layers (F(x)) and
around them on an identity shortcut; the output is ReLU(F(x) + x). The block only has to learn the
residual F(x) = H(x) − x; if nothing needs to change, F(x) = 0 keeps the identity.
-->
<template>
  <svg class="rb" viewBox="0 0 220 300" role="img" aria-label="Residual block: two weight layers compute F(x); an identity shortcut adds x; output ReLU(F(x) + x)">
    <defs>
      <marker id="rb-ar" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" class="mk" /></marker>
      <marker id="rb-ar-o" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" class="mk-o" /></marker>
    </defs>
    <text x="80" y="14" text-anchor="middle" class="var">x</text>
    <path d="M80 20 V44" class="ln" marker-end="url(#rb-ar)" />
    <rect x="30" y="46" width="100" height="32" rx="6" class="layer" />
    <text x="80" y="66" text-anchor="middle" class="lt">weight layer</text>
    <path d="M80 78 V96" class="ln" marker-end="url(#rb-ar)" />
    <text x="92" y="92" class="relu">ReLU</text>
    <rect x="30" y="98" width="100" height="32" rx="6" class="layer" />
    <text x="80" y="118" text-anchor="middle" class="lt">weight layer</text>
    <path d="M80 130 V176" class="ln" marker-end="url(#rb-ar)" />
    <text x="20" y="96" text-anchor="middle" class="fx" transform="rotate(-90 20 96)">F(x)</text>
    <!-- shortcut -->
    <path d="M80 30 H176 V190 H96" class="sc" marker-end="url(#rb-ar-o)" />
    <text x="182" y="110" class="sct" transform="rotate(90 182 110)">identity x</text>
    <circle cx="80" cy="190" r="13" class="plus" />
    <text x="80" y="195" text-anchor="middle" class="pt">+</text>
    <path d="M80 203 V226" class="ln" marker-end="url(#rb-ar)" />
    <text x="92" y="222" class="relu">ReLU</text>
    <text x="80" y="244" text-anchor="middle" class="var">F(x) + x</text>
    <text x="110" y="278" text-anchor="middle" class="note">the block learns only the residual F(x)</text>
    <text x="110" y="292" text-anchor="middle" class="note">F(x) = 0 → identity: depth cannot hurt</text>
  </svg>
</template>

<style scoped>
.rb { width: 100%; height: auto; display: block; font-family: 'Exo 2', Arial, sans-serif; }
.mk { fill: #1f2328; }
.mk-o { fill: #e8892b; }
.ln { fill: none; stroke: #1f2328; stroke-width: 1.4; }
.layer { fill: #dce8f7; stroke: #6c8ebf; stroke-width: 1.4; }
.lt { font-size: 11px; fill: #1f2328; }
.relu { font-size: 9px; fill: #52697d; font-style: italic; }
.var { font: italic 13px Georgia, serif; fill: #1f2328; }
.fx { font: italic 12px Georgia, serif; fill: #6c8ebf; }
.sc { fill: none; stroke: #e8892b; stroke-width: 2.4; }
.sct { font-size: 10.5px; font-weight: 700; fill: #c0661a; }
.plus { fill: #fff; stroke: #1f2328; stroke-width: 1.4; }
.pt { font-size: 16px; font-weight: 700; fill: #1f2328; }
.note { font-size: 9.5px; fill: #42596d; font-style: italic; }
</style>

<!--
DINO: two crops of the same image; the student (local + global crops) and the teacher (global crops) output
probability distributions; the loss makes the student match the teacher. Only the student receives gradients;
the teacher follows the student as an exponential moving average (EMA). No human labels.
-->
<template>
  <svg class="dino" viewBox="0 0 640 360" role="img" aria-label="DINO student-teacher self-distillation">
    <defs>
      <marker id="dino-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" style="fill:#80868b" /></marker>
      <marker id="dino-arr-r" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" style="fill:#b0413e" /></marker>
      <marker id="dino-arr-p" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" style="fill:#8e6cbf" /></marker>
      <clipPath id="dino-v1"><rect x="150" y="60" width="62" height="62" rx="5" /></clipPath>
    </defs>

    <!-- image -->
    <rect x="18" y="140" width="92" height="92" rx="6" style="fill:#bccaa8" />
    <polygon points="18,232 18,200 64,148 110,196 110,232" style="fill:#7b9a85" />
    <text x="64" y="256" class="lbl" text-anchor="middle">Image</text>
    <path d="M110 186 H132 M132 91 V281" class="ln" />
    <line x1="132" y1="91" x2="146" y2="91" class="ln" marker-end="url(#dino-arr)" />
    <line x1="132" y1="281" x2="146" y2="281" class="ln" marker-end="url(#dino-arr)" />

    <!-- view 1: local crop (zoomed) -->
    <g clip-path="url(#dino-v1)">
      <rect x="150" y="60" width="62" height="62" style="fill:#bccaa8" />
      <polygon points="150,122 150,95 200,60 230,60 230,122" style="fill:#7b9a85" />
    </g>
    <text x="181" y="48" class="sm" text-anchor="middle">View 1 · local crop</text>
    <!-- view 2: global crop -->
    <rect x="150" y="250" width="62" height="62" rx="5" style="fill:#bccaa8" />
    <polygon points="150,312 150,290 181,254 212,287 212,312" style="fill:#7b9a85" />
    <text x="181" y="332" class="sm" text-anchor="middle">View 2 · global crop</text>
    <line x1="212" y1="91" x2="236" y2="91" class="ln" marker-end="url(#dino-arr)" />
    <line x1="212" y1="281" x2="236" y2="281" class="ln" marker-end="url(#dino-arr)" />

    <!-- student / teacher -->
    <rect x="240" y="56" width="140" height="70" rx="12" style="fill:#dbe8f4;stroke:#4f7cac;stroke-width:2" />
    <text x="310" y="86" class="nm" style="fill:#00457c" text-anchor="middle">Student</text>
    <text x="310" y="110" class="th" style="fill:#00457c" text-anchor="middle">θ<tspan class="sub" dy="4">s</tspan></text>
    <rect x="240" y="246" width="140" height="70" rx="12" style="fill:#eee6f6;stroke:#8e6cbf;stroke-width:2" />
    <text x="310" y="276" class="nm" style="fill:#6b4c9a" text-anchor="middle">Teacher</text>
    <text x="310" y="300" class="th" style="fill:#6b4c9a" text-anchor="middle">θ<tspan class="sub" dy="4">t</tspan></text>

    <!-- EMA -->
    <line x1="310" y1="130" x2="310" y2="240" style="stroke:#8e6cbf;stroke-width:2.5;stroke-dasharray:6 5" marker-end="url(#dino-arr-p)" />
    <text x="300" y="180" class="ema" text-anchor="end">EMA</text>
    <text x="300" y="198" class="ema" text-anchor="end">update</text>

    <!-- outputs -->
    <line x1="380" y1="91" x2="400" y2="91" class="ln" />
    <line x1="380" y1="281" x2="400" y2="281" class="ln" />
    <g v-for="(h, i) in [16, 44, 28, 8]" :key="`s${i}`"><rect :x="405 + i * 15" :y="114 - h" width="11" :height="h" style="fill:#4f7cac" /></g>
    <g v-for="(h, i) in [12, 50, 22, 4]" :key="`t${i}`"><rect :x="405 + i * 15" :y="304 - h" width="11" :height="h" style="fill:#8e6cbf" /></g>
    <text x="434" y="132" class="sm" text-anchor="middle">P<tspan class="sub" dy="3">s</tspan></text>
    <text x="434" y="244" class="sm" text-anchor="middle">P<tspan class="sub" dy="3">t</tspan></text>
    <path d="M470 91 H570 V156" class="ln" marker-end="url(#dino-arr)" />
    <path d="M470 281 H570 V210" class="ln" marker-end="url(#dino-arr)" />
    <text x="505" y="300" class="sg" text-anchor="middle">stop-gradient</text>

    <!-- loss -->
    <rect x="525" y="160" width="95" height="46" rx="10" style="fill:#f8e5e4;stroke:#b0413e;stroke-width:2" />
    <text x="572" y="189" class="nm" style="fill:#8c2f2c" text-anchor="middle">Loss</text>
    <path d="M600 160 V28 H330 V52" style="fill:none;stroke:#b0413e;stroke-width:2.5;stroke-dasharray:7 5" marker-end="url(#dino-arr-r)" />
    <text x="465" y="20" class="gr" text-anchor="middle">gradients only to the student</text>

    <text x="520" y="350" class="nl" text-anchor="middle">No human labels</text>
  </svg>
</template>

<style scoped>
.dino { width: 100%; height: auto; font-family: inherit; }
.ln { fill: none; stroke: #80868b; stroke-width: 2; }
.lbl { font-size: 15px; fill: #1f2328; font-weight: 600; }
.sm { font-size: 12.5px; fill: #3c4043; font-weight: 600; }
.nm { font-size: 18px; font-weight: 700; }
.th { font-size: 17px; font-style: italic; }
.sub { font-size: 11px; }
.ema { font-size: 14px; fill: #6b4c9a; font-weight: 600; }
.sg { font-size: 12px; fill: #6b4c9a; font-style: italic; }
.gr { font-size: 12.5px; fill: #b0413e; font-weight: 600; }
.nl { font-size: 16px; fill: #1f2328; font-weight: 700; }
</style>

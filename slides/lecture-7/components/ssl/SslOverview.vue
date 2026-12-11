<!--
Road map of the lecture: limitations of supervised learning → can data supervise its own learning? →
three families (Reconstruct / Relate / Discover, distinguished by where the learning signal comes from) →
general-purpose representations → transfer to downstream tasks.
The family cards and the transfer box link to the first slide of each block by slide number
(section slides Reconstruct 10, Relate 18, Discover 32; pre-trained models 45) – update them when slides move.
-->
<script setup lang="ts">
const families = [
  { to: 10, name: 'Reconstruct', what: 'Predict missing information', methods: ['Autoencoders', 'BERT', 'MAE'], c: '#00457c', bg: '#e3edf7' },
  { to: 18, name: 'Relate', what: 'Learn relationships between samples', methods: ['Triplet loss', 'SimCLR / MoCo', 'CLIP'], c: '#2e7d4f', bg: '#e3f1e8' },
  { to: 32, name: 'Discover', what: 'Bootstrap structure in representations', methods: ['DeepCluster', 'SeLa', 'DINO'], c: '#6b4c9a', bg: '#eee6f6' },
]
</script>

<template>
  <div class="ov">
    <div class="row">
      <div class="box"><b>Limitations of supervised learning</b><span>abundant data, scarce labels</span></div>
      <div class="arr">→</div>
      <div class="box"><b>Can data supervise its own learning?</b></div>
    </div>
    <div class="down">↓</div>
    <div class="fams">
      <Link v-for="f in families" :key="f.name" :to="f.to" class="!border-0 no-underline text-current">
        <div class="fam" :style="{ background: f.bg, borderColor: f.c }">
          <div class="fname" :style="{ color: f.c }">{{ f.name }}</div>
          <div class="fwhat">{{ f.what }}</div>
          <div class="fm">{{ f.methods.join(' · ') }}</div>
        </div>
      </Link>
    </div>
    <div class="down">↓</div>
    <div class="row">
      <div class="box"><b>General-purpose representations</b><span>pre-trained encoders</span></div>
      <div class="arr">→</div>
      <Link :to="45" class="!border-0 no-underline text-current grow">
        <div class="box"><b>Downstream tasks</b><span>few labels needed</span></div>
      </Link>
    </div>
  </div>
</template>

<style scoped>
.ov { display: flex; flex-direction: column; gap: 4px; color: #1f2328; }
.row { display: flex; align-items: stretch; gap: 10px; }
.row > .box, .row > a { flex: 1; }
.box { height: 100%; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 7px 12px; border: 1px solid #d5d9dd; border-radius: 10px; background: #f6f7f8; font-size: 15px; text-align: center; }
.box span { font-size: 12.5px; color: #5f6368; }
.arr { align-self: center; font-size: 20px; color: #9aa0a6; }
.down { text-align: center; font-size: 16px; line-height: 1; color: #9aa0a6; }
.fams { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.fam { height: 100%; border: 1.5px solid; border-radius: 12px; padding: 10px 14px; text-align: center; transition: filter .15s; }
.fam:hover { filter: brightness(0.96); }
.fname { font-size: 19px; font-weight: 700; }
.fwhat { font-size: 13px; color: #3c4043; margin-top: 2px; }
.fm { font-size: 14px; margin-top: 8px; font-weight: 600; }
</style>

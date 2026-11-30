<script setup lang="ts">
// How much of a pre-trained model do we adapt? Encoder blocks and the task head per strategy:
// colour = where the weights come from, orange outline = trained on the downstream task.
const rows = [
  { name: 'Training from scratch', enc: 'random', encTrained: true, head: 'random', headTrained: true },
  { name: 'Linear probing', enc: 'pre', encTrained: false, head: 'random', headTrained: true, headNote: 'linear' },
  { name: 'Fine-tuning', enc: 'pre', encTrained: true, head: 'random', headTrained: true },
  { name: 'Zero-shot (e.g. CLIP)', enc: 'pre', encTrained: false, head: 'none', headTrained: false, headNote: 'text prompts' },
]
const blocks = 4
</script>

<template>
  <div class="trainable">
    <div v-for="r in rows" :key="r.name" class="row">
      <div class="name">{{ r.name }}</div>
      <div class="model">
        <div v-for="b in blocks" :key="b" class="blk" :class="[r.enc, { trained: r.encTrained }]">
          <span v-if="!r.encTrained" class="lock">🔒</span>
        </div>
        <span class="arrow">→</span>
        <div v-if="r.head !== 'none'" class="blk head" :class="[r.head, { trained: r.headTrained }]">{{ r.headNote || 'head' }}</div>
        <div v-else class="prompt">{{ r.headNote }}</div>
      </div>
    </div>
    <div class="legend">
      <span><i class="sw pre" /> pre-trained weights</span>
      <span><i class="sw random" /> random initialization</span>
      <span><i class="sw trained" /> trained on the task</span>
      <span>🔒 frozen</span>
    </div>
  </div>
</template>

<style scoped>
.trainable { display: flex; flex-direction: column; gap: 10px; font-family: 'Exo 2', Arial, sans-serif; }
.row { display: grid; grid-template-columns: 190px 1fr; align-items: center; gap: 12px; }
.name { font-size: 15px; font-weight: 700; color: #123b65; }
.model { display: flex; align-items: center; gap: 6px; }
.blk { width: 46px; height: 34px; border-radius: 7px; border: 2px solid transparent; display: flex; align-items: center; justify-content: center; font-size: 12px; color: #263c4f; }
.blk.pre { background: #9dbfe0; }
.blk.random { background: #fff; border-color: #c4ccd4; border-style: dashed; }
.blk.trained { border: 2.6px solid #f29400; border-style: solid; }
.blk.head { width: 76px; font-weight: 700; }
.lock { font-size: 14px; }
.arrow { color: #8a9aaa; font-size: 16px; margin: 0 4px; }
.prompt { font-size: 12px; font-style: italic; color: #4a3a78; background: #f1ecfa; border: 1.3px solid #b9aad6; border-radius: 7px; padding: 6px 10px; }
.legend { display: flex; gap: 18px; font-size: 12px; color: #42596d; margin-top: 6px; }
.sw { display: inline-block; width: 14px; height: 12px; border-radius: 3px; vertical-align: -1px; margin-right: 4px; }
.sw.pre { background: #9dbfe0; }
.sw.random { background: #fff; border: 1.5px dashed #c4ccd4; }
.sw.trained { background: #fff; border: 2.4px solid #f29400; }
</style>

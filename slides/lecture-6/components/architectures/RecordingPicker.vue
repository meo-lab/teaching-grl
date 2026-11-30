<!--
Picks one BasicMotions test recording: activity chips + recording number (1..10). v-model = recording index (0..39).
Used by BasicMotionsData.vue, Cnn1dDemo.vue, RnnDemo.vue.
-->
<script setup lang="ts">
import { computed } from 'vue'
import { BY_CLASS, CLASSES, LABELS } from '../../lib/basicMotions'

const model = defineModel<number>({ required: true })
const cls = computed(() => LABELS[model.value])
const num = computed(() => BY_CLASS[cls.value].indexOf(model.value))
function pickClass(c: number) {
  model.value = BY_CLASS[c][Math.min(num.value, BY_CLASS[c].length - 1)]
}
function step(d: number) {
  const list = BY_CLASS[cls.value]
  model.value = list[(num.value + d + list.length) % list.length]
}
</script>

<template>
  <div class="picker">
    <button v-for="(c, i) in CLASSES" :key="c" class="chip" :class="{ on: i === cls }" @click="pickClass(i)">{{ c }}</button>
    <span class="rec">
      <button class="arr" @click="step(-1)">‹</button>
      recording {{ num + 1 }} / {{ BY_CLASS[cls].length }}
      <button class="arr" @click="step(1)">›</button>
    </span>
  </div>
</template>

<style scoped>
.picker { display: flex; align-items: center; gap: 4px; flex-wrap: wrap; font-size: 11px; user-select: none; }
.chip { font: 11px inherit; border: 1px solid #c9ced3; background: #fff; color: #5f6368; border-radius: 10px; padding: 1px 8px; cursor: pointer; }
.chip.on { background: #e8f0f8; border-color: #00457c; color: #00457c; font-weight: 700; }
.rec { margin-left: 6px; color: #5f6368; display: inline-flex; align-items: center; gap: 3px; }
.arr { font: 700 12px inherit; border: 1px solid #c9ced3; background: #fff; color: #00457c; border-radius: 4px; width: 18px; height: 18px; line-height: 14px; padding: 0; cursor: pointer; }
</style>

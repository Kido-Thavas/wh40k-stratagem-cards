<script setup>
import { ref } from 'vue'
import { useFit } from '../fit.js'
const props = defineProps({ card: Object })
const emit = defineEmits(['fit'])
const fit = ref(null), inner = ref(null)
useFit(fit, inner, (e, p) => emit('fit', p ?? e), { min: props.card.min ?? 0.82 })
</script>
<template>
  <div class="card" data-card :data-id="card.id" :class="card.tone" :style="{ '--accent': card.accent }">
    <header class="banner">
      <small v-if="card.kicker">{{ card.kicker }}</small>
      <h1>{{ card.title }}</h1>
    </header>
    <div v-if="card.intro" class="intro" v-html="card.intro"></div>
    <div class="fit" ref="fit"><div class="inner" ref="inner"><slot /></div></div>
    <footer><span>{{ card.footer }}</span><span>{{ card.tag }}</span></footer>
  </div>
</template>

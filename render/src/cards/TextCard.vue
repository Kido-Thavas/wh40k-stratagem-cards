<script setup>
import CardShell from './CardShell.vue'
defineProps({ card: Object }); defineEmits(['fit'])
</script>
<template>
  <CardShell :card="card" @fit="$emit('fit', $event)">
    <p v-if="card.legend" class="legend">{{ card.legend }}</p>
    <div class="rich" v-html="card.html"></div>
  </CardShell>
</template>

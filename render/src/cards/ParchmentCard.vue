<script setup>
import CardShell from './CardShell.vue'
defineProps({ card: Object }); defineEmits(['fit'])
</script>
<template>
  <CardShell :card="card" @fit="$emit('fit', $event)">
    <div class="parchment">
      <h2>{{ card.fav.title }}</h2>
      <p v-if="card.fav.legend" class="plegend">{{ card.fav.legend }}</p>
      <div v-html="card.fav.html"></div>
      <div v-if="card.fav.example" class="example" v-html="card.fav.example"></div>
    </div>
  </CardShell>
</template>

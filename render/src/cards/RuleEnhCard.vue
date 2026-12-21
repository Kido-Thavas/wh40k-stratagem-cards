<script setup>
import CardShell from './CardShell.vue'
defineProps({ card: Object }); defineEmits(['fit'])
</script>
<template>
  <CardShell :card="card" @fit="$emit('fit', $event)">
    <template v-if="card.rules.length">
      <h2 class="sec">{{ card.rules.length > 1 ? 'Detachment rules' : 'Detachment rule' }}</h2>
      <div v-for="(r, i) in card.rules" :key="'r' + i" class="rule">
        <div class="rname">{{ r.name }}</div>
        <p v-if="r.legend" class="legend">{{ r.legend }}</p>
        <div class="rich" v-html="r.html"></div>
      </div>
    </template>
    <template v-if="card.enhs.length">
      <h2 class="sec">{{ card.enhs.length > 1 ? 'Enhancements' : 'Enhancement' }}</h2>
      <div v-for="(e, i) in card.enhs" :key="'e' + i" class="enh">
        <div class="ehead"><span class="en">{{ e.name }}</span><span class="dots"></span><span class="pts">{{ e.cost }} PTS</span></div>
        <p v-if="e.legend" class="legend">{{ e.legend }}</p>
        <div class="rich" v-html="e.html"></div>
      </div>
    </template>
  </CardShell>
</template>

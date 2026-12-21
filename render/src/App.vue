<script setup>
import { ref, nextTick } from 'vue'
import { planCards, splitCard, finalize, newId } from './plan.js'
import TextCard from './cards/TextCard.vue'
import BoxCard from './cards/BoxOnlyCard.vue'
import ParchmentCard from './cards/ParchmentCard.vue'
import RuleEnhCard from './cards/RuleEnhCard.vue'

const KIND = { text: TextCard, box: BoxCard, parchment: ParchmentCard, rulenh: RuleEnhCard }
const cards = ref([]), done = new Set(), warnings = []
window.__ready = false

fetch('/data.json?' + Date.now()).then((r) => r.json()).then((d) => { cards.value = planCards(d) })

async function onFit(card, { overflow }) {
  if (overflow) {
    const parts = splitCard(card)
    if (parts) { cards.value = cards.value.flatMap((c) => (c.id === card.id ? parts : [c])); return }
    if (!card.retried) {            // last resort: allow smaller text than the readable minimum, once
      cards.value = cards.value.map((c) => (c.id === card.id ? { ...card, id: newId(), min: 0.5, retried: true } : c)); return
    }
    warnings.push(`${card.folder}/${card.file}: text does not fit even at the smallest size`)
  }
  done.add(card.id)
  await nextTick()
  if (cards.value.every((c) => done.has(c.id))) {
    const fin = finalize(cards.value)
    cards.value = fin; await nextTick()
    window.__cards = fin.map((c) => ({ id: c.id, folder: c.folder, file: c.file, title: c.nick }))
    window.__warnings = warnings
    window.__ready = true
  }
}
</script>
<template>
  <div class="sheet">
    <component :is="KIND[c.kind]" v-for="c in cards" :key="c.id" :card="c" @fit="onFit(c, $event)" />
  </div>
</template>

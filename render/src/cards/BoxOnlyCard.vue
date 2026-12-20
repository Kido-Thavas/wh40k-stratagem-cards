<script setup>
import { ref } from 'vue'
import { useFit } from '../fit.js'
const props = defineProps({ card: Object })
const emit = defineEmits(['fit'])
const fit = ref(null), inner = ref(null)
useFit(fit, inner, (e, p) => emit('fit', p ?? e), { min: 0.6, max: 1.9 })
</script>
<template>
  <div class="card boxonly" data-card :data-id="card.id" :class="card.tone" :style="{ '--accent': card.accent }">
    <header v-if="card.banner" class="topbar"><h1>{{ card.banner }}</h1><p v-if="card.intro">{{ card.intro }}</p></header>
    <div class="fit" ref="fit">
      <div class="inner stretch" ref="inner">
        <div class="box">
          <div class="box-head">{{ card.box.name }}<span v-if="card.box.number" class="num">{{ card.box.number }}</span></div>
          <div class="box-body">
            <div class="box-text">
              <div v-if="card.box.bar" class="bar" :class="card.tone" v-html="card.box.bar"></div>
              <div v-for="(r, i) in card.box.rows" :key="i" class="row"><div class="cell" v-html="r"></div></div>
            </div>
            <div class="strip" :class="card.box.icon">
              <svg v-if="card.box.icon" viewBox="0 0 60 80" class="ico">
                <template v-if="card.box.icon === 'move'"><path d="M8 34 L30 12 L52 34 L52 46 L30 24 L8 46 Z M8 58 L30 36 L52 58 L52 66 L30 44 L8 66Z"/><circle cx="30" cy="64" r="10" /></template>
                <template v-else><circle cx="30" cy="40" r="14"/></template>
              </svg>
            </div>
          </div>
        </div>
      </div>
    </div>
    <footer><span>{{ card.footer }}</span><span>{{ card.tag }}</span></footer>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { paperDetail } from '../api.js'
import { merkliste, umschalten } from '../merkliste.js'

const papers = ref([])
const laedt = ref(true)

async function laden() {
  laedt.value = true
  papers.value = (
    await Promise.all(merkliste.ids.map((id) => paperDetail(id).catch(() => null)))
  ).filter(Boolean)
  laedt.value = false
}
watch(() => merkliste.ids.length, laden, { immediate: true })
</script>

<template>
  <div>
    <h1 style="font-size: 24px; font-weight: 600;">Merkliste</h1>
    <p class="hinweis" v-if="laedt">Lade Merkliste …</p>
    <p class="hinweis" v-else-if="!papers.length">
      Die Merkliste ist leer. Papers über den Stern in der Detailansicht merken.
    </p>

    <article class="treffer" v-for="p in papers" :key="p.id">
      <div class="treffer-icon">
        <svg width="22" height="26" viewBox="0 0 22 26"><path d="M2 1h13l5 5v19H2V1zm12 1.5V7h4.5L14 2.5zM4 9h14v1.6H4V9zm0 4h14v1.6H4V13zm0 4h10v1.6H4V17z"/></svg>
      </div>
      <div>
        <RouterLink :to="`/paper/${p.id}`" class="treffer-titel">{{ p.titel }}</RouterLink>
        <div class="meta">{{ p.jahr }} · {{ p.journal }}</div>
        <div class="autoren">{{ p.autoren.join(', ') }}</div>
        <div><span class="badge">{{ p.kategorie }}</span></div>
      </div>
      <div class="treffer-rechts">
        <button class="btn-outline" style="padding: 5px 10px; font-size: 13px;" @click="umschalten(p.id)">Entfernen</button>
      </div>
    </article>
  </div>
</template>

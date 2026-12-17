<script setup>
import { computed, ref, watch } from 'vue'
import { paperDetail, pdfUrl } from '../api.js'
import { merkliste, umschalten, enthaelt } from '../merkliste.js'

const props = defineProps({ id: { type: String, required: true } })

const paper = ref(null)
const laedt = ref(true)
const fehler = ref('')

async function laden() {
  laedt.value = true
  fehler.value = ''
  paper.value = null
  try {
    paper.value = await paperDetail(props.id)
    if (!paper.value) fehler.value = 'Paper nicht gefunden.'
  } catch (e) {
    fehler.value = e.message
  } finally {
    laedt.value = false
  }
}
watch(() => props.id, laden, { immediate: true })

function herunterladen() {
  window.location.href = pdfUrl(props.id, true)
}
function anzeigen() {
  window.open(pdfUrl(props.id), '_blank')
}

const zitation = computed(() => {
  const p = paper.value
  if (!p) return ''
  const teile = [p.autoren.join(', '), `(${p.jahr ?? 'o. J.'})`, `${p.titel}.`]
  if (p.journal) teile.push(`In: ${p.journal}${p.band ? `, ${p.band}` : ''}${p.heft ? `(${p.heft})` : ''}${p.seiten ? `, S. ${p.seiten}` : ''}.`)
  if (p.doi) teile.push(`https://doi.org/${p.doi}`)
  return teile.join(' ')
})

const metaZeile = computed(() => {
  const p = paper.value
  if (!p) return ''
  const teile = []
  if (p.seiten_pdf) teile.push(`${p.seiten_pdf} Seiten`)
  else if (p.seiten) teile.push(`S. ${p.seiten}`)
  if (p.jahr) teile.push(String(p.jahr))
  if (p.journal) teile.push(p.journal)
  return teile.join(' · ')
})
</script>

<template>
  <div>
    <p class="hinweis" v-if="laedt">Lade Paper …</p>
    <p class="fehler" v-else-if="fehler">{{ fehler }} <RouterLink to="/">Zurück zur Suche</RouterLink></p>

    <template v-else-if="paper">
      <div class="aktionsleiste">
        <button class="btn-primaer" @click="herunterladen">⤓&nbsp; PDF herunterladen</button>
        <button class="btn-outline" @click="anzeigen">PDF im Browser öffnen</button>
        <button class="stern" :class="{ aktiv: enthaelt(paper.id) }" @click="umschalten(paper.id)">
          {{ enthaelt(paper.id) ? '★' : '☆' }}
          {{ enthaelt(paper.id) ? 'Auf der Merkliste' : 'Zur Merkliste hinzufügen' }}
        </button>
      </div>

      <div class="detailkarte">
        <h1>{{ paper.titel }}</h1>
        <div class="meta">{{ metaZeile }}</div>
        <div class="autoren">
          <span v-for="(a, i) in paper.autoren" :key="a">{{ a }}<span v-if="i < paper.autoren.length - 1">, </span></span>
        </div>
        <div class="affil">{{ paper.quelle }}</div>
        <div style="margin-top: 10px;">
          <span class="badge">{{ paper.kategorie }}</span>
          <span class="badge hell" v-if="paper.assetklassen">{{ paper.assetklassen }}</span>
          <span class="badge hell" v-if="paper.fassung">{{ paper.fassung }}</span>
        </div>

        <h2>Abstract</h2>
        <p class="abstract" v-if="paper.abstract">{{ paper.abstract }}</p>
        <p class="abstract" v-else>
          Kein Abstract verfügbar (Publikation vor der Abstract-Ära oder ohne
          frei zugängliche Kurzbeschreibung). Schlagworte und Kategorie unten
          geben den inhaltlichen Rahmen.
        </p>
        <p class="affil" v-if="paper.abstract_quelle">Abstract-Quelle: {{ paper.abstract_quelle }}</p>

        <template v-if="paper.schlagworte.length">
          <h2>Schlagworte</h2>
          <p class="abstract">{{ paper.schlagworte.join(', ') }}</p>
        </template>

        <h2>Zitiervorschlag</h2>
        <div class="zitatbox">{{ zitation }}</div>

        <p class="fussnote">
          DOI: <a v-if="paper.doi" :href="`https://doi.org/${paper.doi}`">{{ paper.doi }}</a>
          <span v-else>keine DOI erfasst</span>
          · SHA256: <code v-if="paper.sha256">{{ paper.sha256.slice(0, 12) }}…</code>
          <span v-else>nicht erfasst</span>
          · {{ paper.downloads }} Downloads über diese App
        </p>
      </div>
    </template>
  </div>
</template>

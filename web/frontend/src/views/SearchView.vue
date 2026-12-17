<script setup>
import { onMounted, ref, watch } from 'vue'
import { suchePapers, facetten, statistik } from '../api.js'
import { highlight } from '../highlight.js'

const q = ref('')
const scope = ref('titel_abstract')
const fuzzy = ref(true)
const autor = ref('')
const zeitraum = ref('alle')
const kategorie = ref('')
const sort = ref('relevanz')
const page = ref(1)

const ergebnis = ref(null)
const facets = ref(null)
const stats = ref(null)
const laedt = ref(false)
const fehler = ref('')

const ZEITRAEUME = {
  alle: [null, null],
  j2020: [2020, null],
  j2010: [2010, 2019],
  j2000: [2000, 2009],
  j1990: [1990, 1999],
  frueher: [null, 1989],
}

async function suchen(seite = 1) {
  laedt.value = true
  fehler.value = ''
  page.value = seite
  const [von, bis] = ZEITRAEUME[zeitraum.value] || [null, null]
  try {
    ergebnis.value = await suchePapers({
      q: q.value, scope: scope.value, fuzzy: fuzzy.value,
      autor: autor.value, kategorie: kategorie.value,
      jahr_von: von, jahr_bis: bis, sort: sort.value,
      page: seite, page_size: 50,
    })
  } catch (e) {
    fehler.value = e.message
    ergebnis.value = null
  } finally {
    laedt.value = false
  }
}

function beimAbsenden(ev) {
  ev.preventDefault()
  suchen(1)
}

watch([kategorie, sort, zeitraum], () => {
  if (ergebnis.value) suchen(1)
})

onMounted(async () => {
  facets.value = await facetten()
  stats.value = await statistik()
})

function seitenFenster() {
  if (!ergebnis.value) return []
  const gesamt = ergebnis.value.seiten
  const akt = ergebnis.value.seite
  const start = Math.max(1, Math.min(akt - 2, gesamt - 4))
  const ende = Math.min(gesamt, start + 4)
  const liste = []
  for (let i = start; i <= ende; i++) liste.push(i)
  return liste
}

function zeilenMeta(t) {
  const teile = []
  if (t.seiten_pdf) teile.push(`${t.seiten_pdf} Seiten`)
  else if (t.seiten) teile.push(`S. ${t.seiten}`)
  if (t.jahr) teile.push(String(t.jahr))
  if (t.journal) teile.push(t.journal)
  return teile.join(' · ')
}
</script>

<template>
  <div class="suchmaske">
    <h1>Erweiterte Suche</h1>
    <form @submit="beimAbsenden">
      <div class="zeile">
        <label for="q">Suchbegriff(e):</label>
        <div class="mitte">
          <div class="suchzeile">
            <input id="q" v-model="q" type="text" placeholder="z. B. term structure, momentum, ESG …" autofocus />
            <button class="btn-suche" type="submit" title="Suchen">⌕</button>
          </div>
          <div class="radios">
            <label><input type="radio" value="titel" v-model="scope" /> Nur Titel</label>
            <label><input type="radio" value="titel_abstract" v-model="scope" /> Titel, Abstract &amp; Schlagworte</label>
          </div>
        </div>
        <div class="radios">
          <label title="Sucht Wortanfaenge: ‘crash’ findet auch ‘crashes’">
            <input type="radio" :value="true" v-model="fuzzy" /> Fuzzy-Suche
          </label>
          <label title="AND / OR / NOT und Klammern, exakte Woerter">
            <input type="radio" :value="false" v-model="fuzzy" /> Boolesche Suche
          </label>
        </div>
      </div>

      <div class="zeile">
        <label for="autor">Autor:innen:</label>
        <div class="mitte">
          <input id="autor" v-model="autor" type="text" placeholder="z. B. Fama, Kacperczyk …" />
        </div>
        <span></span>
      </div>

      <div class="zeile">
        <label for="zeitraum">Zeitraum:</label>
        <div class="mitte">
          <select id="zeitraum" v-model="zeitraum">
            <option value="alle">Alle Jahre</option>
            <option value="j2020">2020 – heute</option>
            <option value="j2010">2010 – 2019</option>
            <option value="j2000">2000 – 2009</option>
            <option value="j1990">1990 – 1999</option>
            <option value="frueher">bis 1989</option>
          </select>
        </div>
        <span></span>
      </div>

      <div class="zeile">
        <label for="kategorie">Kategorie:</label>
        <div class="mitte">
          <select id="kategorie" v-model="kategorie">
            <option value="">Alle Kategorien</option>
            <option v-for="f in (facets?.kategorien || [])" :key="f.wert" :value="f.wert">
              {{ f.wert }} ({{ f.anzahl }})
            </option>
          </select>
        </div>
        <span></span>
      </div>
    </form>

    <hr class="trennlinie" />

    <div class="ergebniskopf">
      <div>
        <label for="sort" style="margin-right: 10px;">Sortierung:</label>
        <select id="sort" v-model="sort">
          <option value="relevanz">Relevanz</option>
          <option value="jahr">Jahr (neueste zuerst)</option>
          <option value="titel">Titel (A–Z)</option>
        </select>
      </div>
      <div class="pagination" v-if="ergebnis && ergebnis.seiten > 1">
        <button :disabled="ergebnis.seite <= 1" @click="suchen(ergebnis.seite - 1)">‹</button>
        <button v-for="s in seitenFenster()" :key="s" :class="{ aktiv: s === ergebnis.seite }" @click="suchen(s)">{{ s }}</button>
        <button :disabled="ergebnis.seite >= ergebnis.seiten" @click="suchen(ergebnis.seite + 1)">›</button>
      </div>
    </div>

    <p class="hinweis" v-if="laedt">Suche läuft …</p>
    <p class="fehler" v-else-if="fehler">{{ fehler }}</p>

    <template v-else-if="ergebnis">
      <p class="anzeig" style="margin: 14px 0 0;">
        Zeige Treffer {{ (ergebnis.seite - 1) * 50 + 1 }} bis
        {{ Math.min(ergebnis.seite * 50, ergebnis.total) }} von {{ ergebnis.total }}
      </p>
      <p class="hinweis" v-if="!ergebnis.total">Keine Treffer. Tipp: Fuzzy-Suche aktiviert lassen oder Suchbegriffe verkürzen.</p>

      <article class="treffer" v-for="t in ergebnis.treffer" :key="t.id">
        <div class="treffer-icon">
          <svg width="22" height="26" viewBox="0 0 22 26"><path d="M2 1h13l5 5v19H2V1zm12 1.5V7h4.5L14 2.5zM4 9h14v1.6H4V9zm0 4h14v1.6H4V13zm0 4h10v1.6H4V17z"/></svg>
        </div>
        <div>
          <RouterLink :to="`/paper/${t.id}`" class="treffer-titel" v-html="highlight(t.titel, ergebnis.suchbegriffe)"></RouterLink>
          <div class="meta">{{ zeilenMeta(t) }}</div>
          <div class="autoren">{{ t.autoren.join(', ') }}</div>
          <div>
            <span class="badge">{{ t.kategorie }}</span>
            <span class="badge hell" v-if="t.fassung">{{ t.fassung }}</span>
          </div>
          <blockquote class="auszug" v-if="t.auszug" v-html="highlight(t.auszug, ergebnis.suchbegriffe)"></blockquote>
          <div class="schlagworte" v-if="t.schlagworte.length">Schlagworte: {{ t.schlagworte.slice(0, 6).join(', ') }}</div>
        </div>
        <div class="treffer-rechts">
          <div class="dl-label">Downloads</div>
          <div class="dl-zahl">{{ t.downloads }}</div>
        </div>
      </article>
    </template>

    <template v-else>
      <p class="hinweis" v-if="stats">
        {{ stats.papers }} Papers aus {{ stats.kategorien }} Kategorien,
        {{ stats.jahr_von }}–{{ stats.jahr_bis }} ·
        {{ stats.mit_abstract }} mit Abstract.
        Kategorie wählen oder Suchbegriff eingeben, um zu starten.
      </p>
      <div class="chips" v-if="facets">
        <button v-for="f in facets.kategorien" :key="f.wert" @click="kategorie = f.wert; suchen(1)">
          {{ f.wert }} ({{ f.anzahl }})
        </button>
      </div>
    </template>
  </div>
</template>

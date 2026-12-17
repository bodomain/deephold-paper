// Lokale Merkliste ("Add Paper to My Library" aus dem SSRN-Vorbild),
// gespeichert in localStorage.

import { reactive } from 'vue'

const KEY = 'paper-archiv-merkliste'

function laden() {
  try {
    return JSON.parse(localStorage.getItem(KEY) || '[]')
  } catch {
    return []
  }
}

export const merkliste = reactive({ ids: laden() })

function sichern() {
  localStorage.setItem(KEY, JSON.stringify(merkliste.ids))
}

export function umschalten(id) {
  const i = merkliste.ids.indexOf(Number(id))
  if (i >= 0) merkliste.ids.splice(i, 1)
  else merkliste.ids.push(Number(id))
  sichern()
}

export function enthaelt(id) {
  return merkliste.ids.includes(Number(id))
}

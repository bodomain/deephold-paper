// Zugriff auf das FastAPI-Backend (/api wird im Dev-Modus von Vite
// proxyt, im Betrieb vom selben Host ausgeliefert).

function query(params) {
  const u = new URLSearchParams()
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== null && v !== '') u.set(k, String(v))
  }
  return u.toString()
}

export async function suchePapers(params) {
  const r = await fetch(`/api/papers?${query(params)}`)
  if (!r.ok) throw new Error(`Suche fehlgeschlagen (${r.status})`)
  return r.json()
}

export async function paperDetail(id) {
  const r = await fetch(`/api/papers/${id}`)
  if (r.status === 404) return null
  if (!r.ok) throw new Error(`Detailabruf fehlgeschlagen (${r.status})`)
  return r.json()
}

export async function facetten() {
  const r = await fetch('/api/facetten')
  if (!r.ok) throw new Error('Facettenabruf fehlgeschlagen')
  return r.json()
}

export async function statistik() {
  const r = await fetch('/api/stats')
  if (!r.ok) throw new Error('Statistikabruf fehlgeschlagen')
  return r.json()
}

export function pdfUrl(id, download = false) {
  return `/api/papers/${id}/pdf${download ? '?dl=1' : ''}`
}

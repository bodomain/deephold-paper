// XSS-sicheres Highlighting: erst escapen, dann Suchbegriffe markieren.

const SONDER = /[&<>"']/g
const ERSETZ = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }

export function escapeHtml(text) {
  return String(text ?? '').replace(SONDER, (c) => ERSETZ[c])
}

export function highlight(text, begriffe) {
  const sicher = escapeHtml(text)
  if (!begriffe || !begriffe.length) return sicher
  const teile = begriffe
    .filter((b) => b && b.length > 1)
    .map((b) => b.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
  if (!teile.length) return sicher
  return sicher.replace(new RegExp(`(${teile.join('|')})`, 'gi'), '<mark>$1</mark>')
}

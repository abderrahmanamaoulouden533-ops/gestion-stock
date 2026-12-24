export function formatMAD(value) {
  const n = Number(value ?? 0)
  return new Intl.NumberFormat('fr-MA', { style: 'currency', currency: 'MAD' }).format(n)
}

export function formatDate(iso) {
  if (!iso) return '-'
  return new Intl.DateTimeFormat('fr-MA', {
    dateStyle: 'short',
    timeStyle: 'short',
    timeZone: 'Africa/Casablanca',
  }).format(new Date(iso))
}

export function asItems(res) {
  if (!res) return []
  return Array.isArray(res) ? res : (res.items ?? [])
}
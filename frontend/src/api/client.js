const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api'

let unauthorizedHandler = null

export function setUnauthorizedHandler(fn) {
  unauthorizedHandler = fn
}

function authHeaders() {
  const token = localStorage.getItem('access_token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

async function request(method, path, body, { noAuth = false } = {}) {
  const headers = { 'Content-Type': 'application/json' }
  if (!noAuth) Object.assign(headers, authHeaders())

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })

  if (res.status === 401 && !noAuth) {
    if (unauthorizedHandler) unauthorizedHandler()
    throw new Error('Session expirée, veuillez vous reconnecter')
  }

  if (!res.ok) {
    let detail = `Erreur ${res.status}`
    try {
      const data = await res.json()
      if (data && data.detail) {
        detail = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail)
      }
    } catch {}
    throw new Error(detail)
  }

  if (res.status === 204) return null

  const ct = res.headers.get('content-type') || ''
  if (!ct.includes('application/json')) return null
  return res.json()
}

export const api = {
  get: (path, opts) => request('GET', path, undefined, opts),
  post: (path, body, opts) => request('POST', path, body, opts),
  put: (path, body, opts) => request('PUT', path, body, opts),
  del: (path, opts) => request('DELETE', path, undefined, opts),
}

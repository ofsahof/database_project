const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function getToken() {
  return localStorage.getItem('token')
}

export function setAuth(token, username, isAdmin) {
  if (token) localStorage.setItem('token', token)
  if (username) localStorage.setItem('username', username)
  localStorage.setItem('is_admin', isAdmin ? '1' : '0')
}

export function clearAuth() {
  localStorage.removeItem('token')
  localStorage.removeItem('username')
  localStorage.removeItem('is_admin')
}

export function currentUser() {
  const token = getToken()
  if (!token) return null
  return {
    token,
    username: localStorage.getItem('username'),
    isAdmin: localStorage.getItem('is_admin') === '1',
  }
}

async function request(path, { method = 'GET', body, auth = false } = {}) {
  const headers = { 'Content-Type': 'application/json' }
  if (auth) {
    const token = getToken()
    if (token) headers['Authorization'] = `Bearer ${token}`
  }
  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })
  if (!res.ok) {
    const text = await res.text()
    let msg = text
    try {
      const j = JSON.parse(text)
      msg = j.detail || text
    } catch {}
    throw new Error(`${res.status}: ${msg}`)
  }
  if (res.status === 204) return null
  return res.json()
}

export const api = {
  register: (data) => request('/auth/register', { method: 'POST', body: data }),
  login:    (data) => request('/auth/login',    { method: 'POST', body: data }),

  listAnime: (params) => {
    const qs = new URLSearchParams()
    Object.entries(params || {}).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') qs.append(k, v)
    })
    return request(`/anime?${qs.toString()}`)
  },
  getAnime: (id) => request(`/anime/${id}`),
  listGenres: () => request('/anime/meta/genres'),
  listStudios: () => request('/anime/meta/studios'),
  stats: () => request('/anime/meta/stats'),

  me: () => request('/me', { auth: true }),
  myStats: () => request('/me/stats', { auth: true }),
  myWatchlist: () => request('/me/watchlist', { auth: true }),
  addWatchlist: (body) => request('/me/watchlist', { method: 'POST', body, auth: true }),
  removeWatchlist: (id) => request(`/me/watchlist/${id}`, { method: 'DELETE', auth: true }),
  rate: (body) => request('/me/ratings', { method: 'POST', body, auth: true }),
  review: (body) => request('/me/reviews', { method: 'POST', body, auth: true }),

  adminCreateAnime: (body) => request('/admin/anime', { method: 'POST', body, auth: true }),
  adminUpdateAnime: (id, body) => request(`/admin/anime/${id}`, { method: 'PUT', body, auth: true }),
  adminDeleteAnime: (id, hard = false) => request(`/admin/anime/${id}?hard=${hard}`, { method: 'DELETE', auth: true }),
  adminRestoreAnime: (id) => request(`/admin/anime/${id}/restore`, { method: 'POST', auth: true }),
  adminCreateGenre: (body) => request('/admin/genres', { method: 'POST', body, auth: true }),
  adminDeleteGenre: (id) => request(`/admin/genres/${id}`, { method: 'DELETE', auth: true }),
  adminCreateStudio: (body) => request('/admin/studios', { method: 'POST', body, auth: true }),
  adminDeleteStudio: (id) => request(`/admin/studios/${id}`, { method: 'DELETE', auth: true }),
  adminAuditLogs: () => request('/admin/audit-logs', { auth: true }),
  adminRunIngest: (limit) => request(`/admin/ingest?limit=${limit}`, { method: 'POST', auth: true }),
  adminIngestRuns: () => request('/admin/ingest/runs', { auth: true }),
}

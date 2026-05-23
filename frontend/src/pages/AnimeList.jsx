import { useEffect, useState } from 'react'
import { api } from '../api.js'
import AnimeCard from '../components/AnimeCard.jsx'
import FilterPanel from '../components/FilterPanel.jsx'

const DEFAULT_FILTERS = { sort: 'popularity_asc', page: 1, page_size: 20 }

export default function AnimeList() {
  const [filters, setFilters] = useState(DEFAULT_FILTERS)
  const [data, setData] = useState({ items: [], total: 0 })
  const [genres, setGenres] = useState([])
  const [studios, setStudios] = useState([])
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.listGenres().then(setGenres).catch(() => {})
    api.listStudios().then(setStudios).catch(() => {})
    api.stats().then(setStats).catch(() => {})
  }, [])

  useEffect(() => {
    setLoading(true)
    api.listAnime(filters)
      .then(setData)
      .catch(() => setData({ items: [], total: 0 }))
      .finally(() => setLoading(false))
  }, [filters])

  const totalPages = Math.max(1, Math.ceil((data.total || 0) / (filters.page_size || 20)))

  return (
    <>
      {stats?.summary && (
        <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', marginBottom: 16 }}>
          <div className="stat"><div className="v">{stats.summary.total_anime}</div><div className="k">Toplam anime</div></div>
          <div className="stat"><div className="v">{stats.summary.active_anime}</div><div className="k">Aktif kayıt</div></div>
          <div className="stat"><div className="v">{stats.summary.avg_score}</div><div className="k">Ortalama puan</div></div>
        </div>
      )}

      <FilterPanel filters={filters} setFilters={setFilters} genres={genres} studios={studios}
        onReset={() => setFilters(DEFAULT_FILTERS)} />

      {loading && <p className="muted">Yükleniyor...</p>}
      {!loading && data.items.length === 0 && <p className="muted">Kayıt bulunamadı.</p>}
      <div className="grid cards">
        {data.items.map((a) => <AnimeCard key={a.id} anime={a} />)}
      </div>

      <div className="row" style={{ marginTop: 16, justifyContent: 'center' }}>
        <button className="btn ghost" disabled={filters.page <= 1}
          onClick={() => setFilters((f) => ({ ...f, page: f.page - 1 }))}>Önceki</button>
        <span className="muted">Sayfa {filters.page} / {totalPages}</span>
        <button className="btn ghost" disabled={filters.page >= totalPages}
          onClick={() => setFilters((f) => ({ ...f, page: f.page + 1 }))}>Sonraki</button>
      </div>
    </>
  )
}

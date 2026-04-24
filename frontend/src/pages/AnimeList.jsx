import { useEffect, useState } from 'react'
import { api } from '../api.js'
import AnimeCard from '../components/AnimeCard.jsx'
import FilterPanel from '../components/FilterPanel.jsx'

const DEFAULT_FILTERS = { sort: 'popularity_asc', page: 1, page_size: 20 }

export default function AnimeList() {
  const [filters, setFilters] = useState(DEFAULT_FILTERS)
  const [data, setData] = useState({ items: [], total: 0, page: 1, page_size: 20 })
  const [loading, setLoading] = useState(false)
  const [genres, setGenres] = useState([])
  const [studios, setStudios] = useState([])
  const [stats, setStats] = useState(null)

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
        <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', marginBottom: 16 }}>
          <div className="stat"><div className="v">{stats.summary.total_anime || 0}</div><div className="k">Toplam anime</div></div>
          <div className="stat"><div className="v">{stats.summary.active_anime || 0}</div><div className="k">Aktif</div></div>
          <div className="stat"><div className="v">{stats.summary.avg_score || 0}</div><div className="k">Ortalama puan</div></div>
          <div className="stat"><div className="v">{stats.summary.max_score || 0}</div><div className="k">En yuksek puan</div></div>
          <div className="stat"><div className="v">{(stats.summary.total_members || 0).toLocaleString()}</div><div className="k">Toplam uye</div></div>
        </div>
      )}

      <FilterPanel
        filters={filters}
        setFilters={setFilters}
        genres={genres}
        studios={studios}
        onReset={() => setFilters(DEFAULT_FILTERS)}
      />

      <div className="row" style={{ marginBottom: 12 }}>
        <div className="muted">{data.total} sonuc</div>
      </div>

      {loading ? (
        <div className="muted">Yukleniyor...</div>
      ) : data.items.length === 0 ? (
        <div className="muted">Hic sonuc bulunamadi.</div>
      ) : (
        <div className="grid cards">
          {data.items.map((a) => <AnimeCard key={a.id} anime={a} />)}
        </div>
      )}

      <div className="pagination">
        <button className="btn secondary" disabled={filters.page <= 1}
          onClick={() => setFilters({ ...filters, page: filters.page - 1 })}>
          Onceki
        </button>
        <span className="btn ghost">{filters.page} / {totalPages}</span>
        <button className="btn secondary" disabled={filters.page >= totalPages}
          onClick={() => setFilters({ ...filters, page: filters.page + 1 })}>
          Sonraki
        </button>
      </div>
    </>
  )
}

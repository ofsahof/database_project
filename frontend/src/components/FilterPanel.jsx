import { trTur } from '../labels.js'

export default function FilterPanel({ filters, setFilters, genres, studios, onReset }) {
  const update = (key, value) => setFilters((f) => ({ ...f, [key]: value, page: 1 }))

  return (
    <div className="filter-panel">
      <div className="full">
        <label>Arama</label>
        <input value={filters.search || ''} onChange={(e) => update('search', e.target.value)} placeholder="Başlık ara..." />
      </div>
      <div>
        <label>Tür</label>
        <select value={filters.genre_id || ''} onChange={(e) => update('genre_id', e.target.value)}>
          <option value="">Tümü</option>
          {genres.map((g) => <option key={g.id} value={g.id}>{trTur(g.name)}</option>)}
        </select>
      </div>
      <div>
        <label>Stüdyo</label>
        <select value={filters.studio_id || ''} onChange={(e) => update('studio_id', e.target.value)}>
          <option value="">Tümü</option>
          {studios.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
      </div>
      <div>
        <label>Sıralama</label>
        <select value={filters.sort || 'popularity_asc'} onChange={(e) => update('sort', e.target.value)}>
          <option value="popularity_asc">Popülerlik</option>
          <option value="score_desc">En yüksek puan</option>
          <option value="year_desc">En yeni yıl</option>
          <option value="reviews_desc">En çok yorum</option>
        </select>
      </div>
      <div className="full row">
        <button type="button" className="btn ghost" onClick={onReset}>Sıfırla</button>
      </div>
    </div>
  )
}

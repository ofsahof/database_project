export default function FilterPanel({ filters, setFilters, genres, studios, onReset }) {
  const update = (key, value) => {
    setFilters((f) => ({ ...f, [key]: value, page: 1 }))
  }

  return (
    <div className="filter-panel">
      <div className="full">
        <label>Arama</label>
        <input
          placeholder="Baslik ara..."
          value={filters.search || ''}
          onChange={(e) => update('search', e.target.value)}
        />
      </div>

      <div>
        <label>Tur</label>
        <select value={filters.genre_id || ''} onChange={(e) => update('genre_id', e.target.value)}>
          <option value="">Hepsi</option>
          {genres.map((g) => (
            <option key={g.id} value={g.id}>{g.name}</option>
          ))}
        </select>
      </div>

      <div>
        <label>Studyo</label>
        <select value={filters.studio_id || ''} onChange={(e) => update('studio_id', e.target.value)}>
          <option value="">Hepsi</option>
          {studios.map((s) => (
            <option key={s.id} value={s.id}>{s.name}</option>
          ))}
        </select>
      </div>

      <div>
        <label>Format</label>
        <select value={filters.type || ''} onChange={(e) => update('type', e.target.value)}>
          <option value="">Hepsi</option>
          <option>TV</option>
          <option>Movie</option>
          <option>OVA</option>
          <option>ONA</option>
          <option>Special</option>
        </select>
      </div>

      <div>
        <label>Durum</label>
        <select value={filters.status || ''} onChange={(e) => update('status', e.target.value)}>
          <option value="">Hepsi</option>
          <option>Finished Airing</option>
          <option>Currently Airing</option>
          <option>Not yet aired</option>
        </select>
      </div>

      <div>
        <label>Min Yil</label>
        <input type="number" value={filters.year_min || ''} onChange={(e) => update('year_min', e.target.value)} />
      </div>
      <div>
        <label>Max Yil</label>
        <input type="number" value={filters.year_max || ''} onChange={(e) => update('year_max', e.target.value)} />
      </div>

      <div>
        <label>Min Puan</label>
        <input type="number" step="0.1" min="0" max="10" value={filters.score_min || ''} onChange={(e) => update('score_min', e.target.value)} />
      </div>
      <div>
        <label>Max Puan</label>
        <input type="number" step="0.1" min="0" max="10" value={filters.score_max || ''} onChange={(e) => update('score_max', e.target.value)} />
      </div>

      <div>
        <label>Siralama</label>
        <select value={filters.sort || 'popularity_asc'} onChange={(e) => update('sort', e.target.value)}>
          <option value="popularity_asc">Populerlik</option>
          <option value="score_desc">Puan (yuksek)</option>
          <option value="score_asc">Puan (dusuk)</option>
          <option value="members_desc">Uye sayisi</option>
          <option value="year_desc">Yil (yeni)</option>
          <option value="year_asc">Yil (eski)</option>
          <option value="reviews_desc">En cok yorumlanan</option>
          <option value="newest">Yeni eklenen</option>
        </select>
      </div>

      <div>
        <label>Sayfa Boyutu</label>
        <select value={filters.page_size || 20} onChange={(e) => update('page_size', Number(e.target.value))}>
          <option>12</option>
          <option>20</option>
          <option>40</option>
          <option>60</option>
        </select>
      </div>

      <div className="full row">
        <button className="btn ghost" onClick={onReset}>Sifirla</button>
      </div>
    </div>
  )
}

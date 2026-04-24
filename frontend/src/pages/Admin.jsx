import { useEffect, useState } from 'react'
import { api, currentUser } from '../api.js'

const EMPTY_ANIME = {
  title: '', title_english: '', synopsis: '',
  type: 'TV', status: 'Finished Airing', source: 'Manga',
  year: 2023, episodes_count: 12, score: 0,
  popularity: 0, members: 0,
  genre_ids: [], studio_ids: [],
}

export default function Admin() {
  const user = currentUser()
  const [animeList, setAnimeList] = useState({ items: [], total: 0 })
  const [genres, setGenres] = useState([])
  const [studios, setStudios] = useState([])
  const [auditLogs, setAuditLogs] = useState([])
  const [ingestRuns, setIngestRuns] = useState([])
  const [form, setForm] = useState(EMPTY_ANIME)
  const [editingId, setEditingId] = useState(null)
  const [newGenre, setNewGenre] = useState('')
  const [newStudio, setNewStudio] = useState({ name: '', country: '' })
  const [ingestLimit, setIngestLimit] = useState(100)
  const [toast, setToast] = useState('')
  const [search, setSearch] = useState('')

  if (!user?.isAdmin) return <div className="muted">Bu alana sadece adminler erisebilir.</div>

  const reload = () => {
    api.listAnime({ search, page_size: 50, include_inactive: true, sort: 'newest' })
       .then(setAnimeList).catch(() => {})
    api.listGenres().then(setGenres).catch(() => {})
    api.listStudios().then(setStudios).catch(() => {})
    api.adminAuditLogs().then(setAuditLogs).catch(() => {})
    api.adminIngestRuns().then(setIngestRuns).catch(() => {})
  }

  useEffect(() => { reload() }, [])
  useEffect(() => {
    const t = setTimeout(() => {
      api.listAnime({ search, page_size: 50, include_inactive: true, sort: 'newest' })
         .then(setAnimeList).catch(() => {})
    }, 300)
    return () => clearTimeout(t)
  }, [search])

  const saveAnime = async (e) => {
    e.preventDefault()
    try {
      if (editingId) {
        await api.adminUpdateAnime(editingId, form)
        setToast('Anime guncellendi.')
      } else {
        await api.adminCreateAnime(form)
        setToast('Anime eklendi.')
      }
      setForm(EMPTY_ANIME)
      setEditingId(null)
      reload()
    } catch (e) { setToast(e.message) }
  }

  const startEdit = async (id) => {
    const a = await api.getAnime(id)
    setEditingId(id)
    setForm({
      title: a.title || '',
      title_english: a.title_english || '',
      synopsis: a.synopsis || '',
      type: a.type || 'TV',
      status: a.status || 'Finished Airing',
      source: a.source || 'Manga',
      year: a.year || 2023,
      episodes_count: a.episodes_count || 0,
      score: Number(a.score || 0),
      popularity: a.popularity || 0,
      members: a.members || 0,
      genre_ids: (a.genres || []).map(g => g.id),
      studio_ids: (a.studios || []).map(s => s.id),
      is_active: Boolean(a.is_active),
    })
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const softDelete = async (id) => {
    if (!confirm('Pasif yapilsin mi?')) return
    await api.adminDeleteAnime(id, false)
    reload()
  }
  const hardDelete = async (id) => {
    if (!confirm('KALICI olarak silinsin mi?')) return
    await api.adminDeleteAnime(id, true)
    reload()
  }
  const restore = async (id) => {
    await api.adminRestoreAnime(id)
    reload()
  }

  const addGenre = async () => {
    if (!newGenre.trim()) return
    await api.adminCreateGenre({ name: newGenre.trim() })
    setNewGenre('')
    reload()
  }
  const removeGenre = async (id) => {
    if (!confirm('Tur silinsin mi?')) return
    await api.adminDeleteGenre(id)
    reload()
  }

  const addStudio = async () => {
    if (!newStudio.name.trim()) return
    await api.adminCreateStudio(newStudio)
    setNewStudio({ name: '', country: '' })
    reload()
  }
  const removeStudio = async (id) => {
    if (!confirm('Studyo silinsin mi?')) return
    await api.adminDeleteStudio(id)
    reload()
  }

  const runIngest = async () => {
    setToast('Ingest basladi, lutfen bekle...')
    try {
      const r = await api.adminRunIngest(Number(ingestLimit))
      setToast(`Ingest bitti. Toplanan: ${r.collected || 0}`)
      reload()
    } catch (e) { setToast(e.message) }
  }

  return (
    <>
      <h1>Admin Panel</h1>

      <h2 className="section-title">Veri Cekme (Jikan API)</h2>
      <div className="card row">
        <div>
          <label>Limit</label>
          <input type="number" value={ingestLimit} onChange={(e) => setIngestLimit(e.target.value)} style={{ width: 120 }} />
        </div>
        <button className="btn" onClick={runIngest}>Ingest Calistir</button>
        <div className="muted">Son calismalar: {ingestRuns.slice(0, 3).map(r =>
          <span key={r.id} className="badge">#{r.id} {r.status} ({r.total_items})</span>)}
        </div>
      </div>

      <h2 className="section-title">{editingId ? 'Anime Duzenle' : 'Yeni Anime Ekle'}</h2>
      <form className="card" onSubmit={saveAnime}>
        <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))' }}>
          <div><label>Baslik</label><input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></div>
          <div><label>Ingilizce Baslik</label><input value={form.title_english || ''} onChange={(e) => setForm({ ...form, title_english: e.target.value })} /></div>
          <div><label>Format</label>
            <select value={form.type} onChange={(e) => setForm({ ...form, type: e.target.value })}>
              <option>TV</option><option>Movie</option><option>OVA</option><option>ONA</option><option>Special</option>
            </select>
          </div>
          <div><label>Durum</label>
            <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
              <option>Finished Airing</option><option>Currently Airing</option><option>Not yet aired</option>
            </select>
          </div>
          <div><label>Kaynak</label><input value={form.source || ''} onChange={(e) => setForm({ ...form, source: e.target.value })} /></div>
          <div><label>Yil</label><input type="number" value={form.year || ''} onChange={(e) => setForm({ ...form, year: Number(e.target.value) })} /></div>
          <div><label>Bolum</label><input type="number" value={form.episodes_count || 0} onChange={(e) => setForm({ ...form, episodes_count: Number(e.target.value) })} /></div>
          <div><label>Puan</label><input type="number" step="0.01" min="0" max="10" value={form.score || 0} onChange={(e) => setForm({ ...form, score: Number(e.target.value) })} /></div>
          <div><label>Populerlik</label><input type="number" value={form.popularity || 0} onChange={(e) => setForm({ ...form, popularity: Number(e.target.value) })} /></div>
          <div><label>Uye</label><input type="number" value={form.members || 0} onChange={(e) => setForm({ ...form, members: Number(e.target.value) })} /></div>
        </div>

        <div style={{ marginTop: 12 }}>
          <label>Ozet</label>
          <textarea rows="3" value={form.synopsis || ''} onChange={(e) => setForm({ ...form, synopsis: e.target.value })} />
        </div>

        <div className="grid" style={{ gridTemplateColumns: '1fr 1fr', marginTop: 12 }}>
          <div>
            <label>Turler (ctrl ile coklu)</label>
            <select multiple size="6" value={form.genre_ids}
              onChange={(e) => setForm({ ...form, genre_ids: Array.from(e.target.selectedOptions).map(o => Number(o.value)) })}>
              {genres.map((g) => <option key={g.id} value={g.id}>{g.name}</option>)}
            </select>
          </div>
          <div>
            <label>Studyolar</label>
            <select multiple size="6" value={form.studio_ids}
              onChange={(e) => setForm({ ...form, studio_ids: Array.from(e.target.selectedOptions).map(o => Number(o.value)) })}>
              {studios.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </div>
        </div>

        <div className="row" style={{ marginTop: 12 }}>
          <button type="submit" className="btn">{editingId ? 'Guncelle' : 'Ekle'}</button>
          {editingId && <button type="button" className="btn ghost" onClick={() => { setEditingId(null); setForm(EMPTY_ANIME) }}>Iptal</button>}
        </div>
      </form>

      <h2 className="section-title">Anime Listesi ({animeList.total})</h2>
      <div className="card" style={{ marginBottom: 12 }}>
        <input placeholder="Ara..." value={search} onChange={(e) => setSearch(e.target.value)} />
      </div>
      <table className="table">
        <thead><tr><th>#</th><th>Baslik</th><th>Yil</th><th>Puan</th><th>Durum</th><th>Islem</th></tr></thead>
        <tbody>
          {animeList.items.map((a) => (
            <tr key={a.id}>
              <td>{a.id}</td>
              <td>{a.title} {!a.is_active && <span className="badge">pasif</span>}</td>
              <td>{a.year || '-'}</td>
              <td>{Number(a.score).toFixed(2)}</td>
              <td>{a.status || '-'}</td>
              <td className="row">
                <button className="btn secondary" onClick={() => startEdit(a.id)}>Duzenle</button>
                {a.is_active
                  ? <button className="btn danger" onClick={() => softDelete(a.id)}>Pasif</button>
                  : <button className="btn" onClick={() => restore(a.id)}>Geri Al</button>}
                <button className="btn danger" onClick={() => hardDelete(a.id)}>Sil</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2 className="section-title">Turler</h2>
      <div className="card row">
        <input placeholder="Yeni tur adi" value={newGenre} onChange={(e) => setNewGenre(e.target.value)} />
        <button className="btn" onClick={addGenre}>Ekle</button>
      </div>
      <div className="row" style={{ marginTop: 10 }}>
        {genres.map(g => (
          <span key={g.id} className="badge" onClick={() => removeGenre(g.id)} style={{ cursor: 'pointer' }} title="Silmek icin tikla">
            {g.name} x
          </span>
        ))}
      </div>

      <h2 className="section-title">Studyolar</h2>
      <div className="card row">
        <input placeholder="Studyo adi" value={newStudio.name} onChange={(e) => setNewStudio({ ...newStudio, name: e.target.value })} />
        <input placeholder="Ulke" value={newStudio.country} onChange={(e) => setNewStudio({ ...newStudio, country: e.target.value })} />
        <button className="btn" onClick={addStudio}>Ekle</button>
      </div>
      <div className="row" style={{ marginTop: 10 }}>
        {studios.map(s => (
          <span key={s.id} className="badge" onClick={() => removeStudio(s.id)} style={{ cursor: 'pointer' }} title="Silmek icin tikla">
            {s.name} x
          </span>
        ))}
      </div>

      <h2 className="section-title">Audit Log</h2>
      <table className="table">
        <thead><tr><th>Zaman</th><th>Admin</th><th>Entity</th><th>ID</th><th>Aksiyon</th></tr></thead>
        <tbody>
          {auditLogs.map((l) => (
            <tr key={l.id}>
              <td>{new Date(l.created_at).toLocaleString()}</td>
              <td>{l.admin_username}</td>
              <td>{l.entity_name}</td>
              <td>{l.entity_id ?? '-'}</td>
              <td><span className="badge">{l.action_type}</span></td>
            </tr>
          ))}
        </tbody>
      </table>

      {toast && <div className="toast" onClick={() => setToast('')}>{toast}</div>}
    </>
  )
}

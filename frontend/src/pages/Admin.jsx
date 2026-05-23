import { useEffect, useState } from 'react'
import { api, currentUser } from '../api.js'
import { trIngest, trIslem, trTur, trVarlik } from '../labels.js'

const EMPTY = {
  title: '', title_english: '', synopsis: '', type: 'TV', status: 'Finished Airing',
  source: '', year: 2020, episodes_count: 12, score: 8, popularity: 1, members: 1000,
  genre_ids: [], studio_ids: [],
}

export default function Admin() {
  const user = currentUser()
  const [list, setList] = useState([])
  const [genres, setGenres] = useState([])
  const [studios, setStudios] = useState([])
  const [auditLogs, setAuditLogs] = useState([])
  const [ingestRuns, setIngestRuns] = useState([])
  const [form, setForm] = useState(EMPTY)
  const [editId, setEditId] = useState(null)
  const [newGenre, setNewGenre] = useState('')
  const [newStudio, setNewStudio] = useState({ name: '', country: '' })
  const [ingestLimit, setIngestLimit] = useState(50)
  const [msg, setMsg] = useState('')

  if (!user?.isAdmin) return <p className="muted">Bu sayfa için yönetici girişi gerekir.</p>

  const load = () => {
    api.listAnime({ page_size: 100, include_inactive: true, sort: 'newest' }).then((d) => setList(d.items || []))
    api.listGenres().then(setGenres)
    api.listStudios().then(setStudios)
    api.adminAuditLogs().then(setAuditLogs).catch(() => {})
    api.adminIngestRuns().then(setIngestRuns).catch(() => {})
  }

  useEffect(() => { load() }, [])

  const save = async (e) => {
    e.preventDefault()
    try {
      if (editId) {
        await api.adminUpdateAnime(editId, form)
        setMsg('Anime güncellendi.')
      } else {
        await api.adminCreateAnime(form)
        setMsg('Anime eklendi.')
      }
      setForm(EMPTY)
      setEditId(null)
      load()
    } catch (err) { setMsg(err.message) }
  }

  const edit = async (id) => {
    const a = await api.getAnime(id)
    setEditId(id)
    setForm({
      ...EMPTY,
      title: a.title, title_english: a.title_english || '', synopsis: a.synopsis || '',
      type: a.type || 'TV', status: a.status || '', source: a.source || '',
      year: a.year || 2020, episodes_count: a.episodes_count || 0,
      score: Number(a.score || 0), popularity: a.popularity || 0, members: a.members || 0,
      genre_ids: (a.genres || []).map((g) => g.id),
      studio_ids: (a.studios || []).map((s) => s.id),
      is_active: a.is_active !== 0,
    })
  }

  return (
    <>
      <h1>Yönetim paneli</h1>

      <h2 className="section-title">Veri çekme (Jikan API)</h2>
      <div className="card row">
        <label>Adet</label>
        <input type="number" value={ingestLimit} onChange={(e) => setIngestLimit(e.target.value)} style={{ width: 80 }} />
        <button className="btn" onClick={async () => {
          setMsg('Veriler çekiliyor, lütfen bekleyin...')
          try {
            const r = await api.adminRunIngest(Number(ingestLimit))
            setMsg(`Tamamlandı: ${r.collected || 0} kayıt işlendi.`)
            load()
          } catch (e) { setMsg(e.message) }
        }}>Çekmeyi başlat</button>
        {ingestRuns.slice(0, 3).map((r) => (
          <span key={r.id} className="badge">#{r.id} {trIngest(r.status)} ({r.total_items})</span>
        ))}
      </div>

      <h2 className="section-title">Anime ekle / düzenle</h2>
      <form className="card stack" onSubmit={save}>
        <input required placeholder="Başlık" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
        <input placeholder="İngilizce başlık" value={form.title_english || ''} onChange={(e) => setForm({ ...form, title_english: e.target.value })} />
        <textarea placeholder="Özet" value={form.synopsis || ''} onChange={(e) => setForm({ ...form, synopsis: e.target.value })} />
        <select multiple size={4} value={form.genre_ids.map(String)}
          onChange={(e) => setForm({ ...form, genre_ids: [...e.target.selectedOptions].map((o) => Number(o.value)) })}>
          {genres.map((g) => <option key={g.id} value={g.id}>{trTur(g.name)}</option>)}
        </select>
        <select multiple size={3} value={form.studio_ids.map(String)}
          onChange={(e) => setForm({ ...form, studio_ids: [...e.target.selectedOptions].map((o) => Number(o.value)) })}>
          {studios.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
        <button className="btn" type="submit">{editId ? 'Kaydet' : 'Ekle'}</button>
      </form>

      <h2 className="section-title">Kayıtlar</h2>
      <table className="table">
        <thead>
          <tr><th>Başlık</th><th>İşlem</th></tr>
        </thead>
        <tbody>
          {list.map((a) => (
            <tr key={a.id}>
              <td>{a.title} {!a.is_active && <span className="badge">pasif</span>}</td>
              <td className="row">
                <button className="btn secondary" onClick={() => edit(a.id)}>Düzenle</button>
                {a.is_active
                  ? <button className="btn danger" onClick={async () => { await api.adminDeleteAnime(a.id); load() }}>Pasif yap</button>
                  : <button className="btn" onClick={async () => { await api.adminRestoreAnime(a.id); load() }}>Geri al</button>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2 className="section-title">Tür ve stüdyo</h2>
      <div className="card row">
        <input value={newGenre} onChange={(e) => setNewGenre(e.target.value)} placeholder="Yeni tür adı" />
        <button className="btn" onClick={async () => { await api.adminCreateGenre({ name: newGenre }); setNewGenre(''); load() }}>Tür ekle</button>
        <input value={newStudio.name} onChange={(e) => setNewStudio({ ...newStudio, name: e.target.value })} placeholder="Stüdyo adı" />
        <input value={newStudio.country || ''} onChange={(e) => setNewStudio({ ...newStudio, country: e.target.value })} placeholder="Ülke" />
        <button className="btn" onClick={async () => { await api.adminCreateStudio(newStudio); setNewStudio({ name: '', country: '' }); load() }}>Stüdyo ekle</button>
      </div>

      <h2 className="section-title">İşlem kayıtları</h2>
      <table className="table">
        <thead>
          <tr><th>Yönetici</th><th>Varlık</th><th>İşlem</th><th>Tarih</th></tr>
        </thead>
        <tbody>
          {auditLogs.map((l) => (
            <tr key={l.id}>
              <td>{l.admin_username}</td>
              <td>{trVarlik(l.entity_name)}</td>
              <td>{trIslem(l.action_type)}</td>
              <td>{new Date(l.created_at).toLocaleString('tr-TR')}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {msg && <p className="toast">{msg}</p>}
    </>
  )
}

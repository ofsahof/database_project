import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { api, currentUser } from '../api.js'

export default function AnimeDetail() {
  const { id } = useParams()
  const [anime, setAnime] = useState(null)
  const [score, setScore] = useState(8)
  const [reviewText, setReviewText] = useState('')
  const [toast, setToast] = useState('')
  const user = currentUser()

  const load = () => api.getAnime(id).then(setAnime)

  useEffect(() => { load() }, [id])

  const rate = async () => {
    try {
      await api.rate({ anime_id: Number(id), score: Number(score) })
      setToast('Puanin kaydedildi.')
      load()
    } catch (e) { setToast(e.message) }
  }

  const addReview = async () => {
    try {
      await api.review({ anime_id: Number(id), review_text: reviewText })
      setReviewText('')
      setToast('Yorumun eklendi.')
      load()
    } catch (e) { setToast(e.message) }
  }

  const addToList = async (state) => {
    try {
      await api.addWatchlist({ anime_id: Number(id), state })
      setToast('Listene eklendi.')
    } catch (e) { setToast(e.message) }
  }

  if (!anime) return <div className="muted">Yukleniyor...</div>

  return (
    <>
      <h1 style={{ marginBottom: 4 }}>{anime.title}</h1>
      {anime.title_english && <div className="muted" style={{ marginBottom: 12 }}>{anime.title_english}</div>}

      <div className="row" style={{ marginBottom: 16 }}>
        {anime.year && <span className="badge">{anime.year}</span>}
        {anime.type && <span className="badge">{anime.type}</span>}
        {anime.status && <span className="badge">{anime.status}</span>}
        {anime.source && <span className="badge">{anime.source}</span>}
        <span className="badge score">{Number(anime.score).toFixed(2)}</span>
        <span className="badge">Kullanici ort: {Number(anime.avg_user_rating || 0).toFixed(2)}</span>
        <span className="badge">{(anime.members || 0).toLocaleString()} uye</span>
      </div>

      <div className="row" style={{ marginBottom: 16 }}>
        {anime.genres?.map((g) => <span key={g.id} className="badge">{g.name}</span>)}
        {anime.studios?.map((s) => <span key={s.id} className="badge">{s.name}</span>)}
      </div>

      {anime.synopsis && (
        <div className="card" style={{ marginBottom: 20 }}>
          <p className="synopsis">{anime.synopsis}</p>
        </div>
      )}

      {user && (
        <>
          <h2 className="section-title">Etkilesim</h2>
          <div className="card" style={{ marginBottom: 16 }}>
            <div className="row">
              <div>
                <label>Puan ver (1-10)</label>
                <input type="number" min="1" max="10" value={score} onChange={(e) => setScore(e.target.value)} style={{ width: 100 }} />
              </div>
              <button className="btn" onClick={rate}>Puanla</button>
              <button className="btn secondary" onClick={() => addToList('plan_to_watch')}>Plan to Watch</button>
              <button className="btn secondary" onClick={() => addToList('watching')}>Izliyorum</button>
              <button className="btn secondary" onClick={() => addToList('completed')}>Bitirdim</button>
            </div>
          </div>

          <div className="card" style={{ marginBottom: 16 }}>
            <label>Yorum ekle</label>
            <textarea rows="3" value={reviewText} onChange={(e) => setReviewText(e.target.value)} />
            <div style={{ marginTop: 8 }}>
              <button className="btn" onClick={addReview} disabled={!reviewText.trim()}>Yorumu gonder</button>
            </div>
          </div>
        </>
      )}

      <h2 className="section-title">Yorumlar</h2>
      {anime.reviews?.length ? anime.reviews.map((r) => (
        <div key={r.id} className="card" style={{ marginBottom: 10 }}>
          <div className="muted" style={{ fontSize: 12, marginBottom: 4 }}>
            <b>{r.username}</b> - {new Date(r.created_at).toLocaleString()}
          </div>
          <div>{r.review_text}</div>
        </div>
      )) : <div className="muted">Henuz yorum yok.</div>}

      {toast && <div className="toast" onClick={() => setToast('')}>{toast}</div>}
    </>
  )
}

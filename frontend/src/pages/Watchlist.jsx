import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, currentUser } from '../api.js'
import { trListeDurumu } from '../labels.js'

export default function Watchlist() {
  const [items, setItems] = useState([])
  const [stats, setStats] = useState(null)
  const user = currentUser()

  const load = () => {
    api.myWatchlist().then(setItems).catch(() => {})
    api.myStats().then(setStats).catch(() => {})
  }

  useEffect(() => { load() }, [])

  const remove = async (anime_id) => {
    await api.removeWatchlist(anime_id)
    load()
  }

  if (!user) return <div className="muted">Giriş yapmalısınız.</div>

  return (
    <>
      <h1>İzleme listem</h1>
      {stats && (
        <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', marginBottom: 16 }}>
          <div className="stat"><div className="v">{stats.rated_count || 0}</div><div className="k">Puanlanan</div></div>
          <div className="stat"><div className="v">{Number(stats.avg_given_score || 0).toFixed(2)}</div><div className="k">Ortalama puanım</div></div>
          <div className="stat"><div className="v">{stats.reviews_count || 0}</div><div className="k">Yorum</div></div>
          <div className="stat"><div className="v">{stats.watchlist_count || 0}</div><div className="k">Listedeki anime</div></div>
        </div>
      )}

      {items.length === 0 ? (
        <div className="muted">Listeniz boş.</div>
      ) : (
        <table className="table">
          <thead>
            <tr><th>Anime</th><th>Durum</th><th>Öncelik</th><th>Eklenme</th><th></th></tr>
          </thead>
          <tbody>
            {items.map((x) => (
              <tr key={x.id}>
                <td><Link to={`/anime/${x.anime_id}`}>{x.title}</Link></td>
                <td><span className="badge">{trListeDurumu(x.state)}</span></td>
                <td>{x.priority}</td>
                <td>{new Date(x.added_at).toLocaleString('tr-TR')}</td>
                <td><button className="btn danger" onClick={() => remove(x.anime_id)}>Kaldır</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  )
}

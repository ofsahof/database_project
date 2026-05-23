import { Link } from 'react-router-dom'
import { trAnimeDurumu, trAnimeFormat, trTur } from '../labels.js'

export default function AnimeCard({ anime }) {
  const genres = (anime.genres || '').split(',').map((s) => s.trim()).filter(Boolean).slice(0, 3)
  return (
    <Link to={`/anime/${anime.id}`} className="card" style={{ color: 'inherit', display: 'block' }}>
      <h3>{anime.title}</h3>
      <div className="meta">
        {anime.year && <span className="badge">{anime.year}</span>}
        {anime.type && <span className="badge">{trAnimeFormat(anime.type)}</span>}
        {anime.status && <span className="badge">{trAnimeDurumu(anime.status)}</span>}
        {anime.score ? <span className="badge score">{Number(anime.score).toFixed(2)}</span> : null}
      </div>
      <div className="meta">
        {genres.map((g) => <span key={g} className="badge">{trTur(g)}</span>)}
      </div>
      <div className="muted" style={{ fontSize: 12 }}>
        {(anime.members?.toLocaleString?.('tr-TR') || 0)} üye · {anime.reviews_count || 0} yorum
      </div>
    </Link>
  )
}

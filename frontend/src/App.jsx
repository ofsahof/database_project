import { NavLink, Route, Routes, useNavigate } from 'react-router-dom'
import AnimeList from './pages/AnimeList.jsx'
import AnimeDetail from './pages/AnimeDetail.jsx'
import Login from './pages/Login.jsx'
import Register from './pages/Register.jsx'
import Watchlist from './pages/Watchlist.jsx'
import Admin from './pages/Admin.jsx'
import { clearAuth, currentUser } from './api.js'

export default function App() {
  const user = currentUser()
  const nav = useNavigate()

  const logout = () => {
    clearAuth()
    nav('/')
    window.location.reload()
  }

  return (
    <>
      <nav className="navbar">
        <div className="brand">AnimeDB</div>
        <div className="links">
          <NavLink to="/" end>Keşfet</NavLink>
          {user && <NavLink to="/watchlist">İzleme listem</NavLink>}
          {user?.isAdmin && <NavLink to="/admin">Yönetim</NavLink>}
        </div>
        <div className="row">
          {user ? (
            <>
              <span className="muted">Merhaba, <b>{user.username}</b></span>
              <button className="btn ghost" onClick={logout}>Çıkış</button>
            </>
          ) : (
            <>
              <NavLink to="/login" className="btn ghost">Giriş</NavLink>
              <NavLink to="/register" className="btn">Kayıt ol</NavLink>
            </>
          )}
        </div>
      </nav>

      <div className="container">
        <Routes>
          <Route path="/" element={<AnimeList />} />
          <Route path="/anime/:id" element={<AnimeDetail />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/watchlist" element={<Watchlist />} />
          <Route path="/admin" element={<Admin />} />
        </Routes>
      </div>
    </>
  )
}

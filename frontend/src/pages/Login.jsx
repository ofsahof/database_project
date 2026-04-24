import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, setAuth } from '../api.js'

export default function Login() {
  const [form, setForm] = useState({ username: '', password: '' })
  const [err, setErr] = useState('')
  const nav = useNavigate()

  const submit = async (e) => {
    e.preventDefault()
    setErr('')
    try {
      const res = await api.login(form)
      setAuth(res.access_token, res.username, res.is_admin)
      nav('/')
      window.location.reload()
    } catch (e) { setErr(e.message) }
  }

  return (
    <div className="auth-card">
      <h1>Giris Yap</h1>
      <form onSubmit={submit} className="stack">
        <div>
          <label>Kullanici adi</label>
          <input value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} required />
        </div>
        <div>
          <label>Sifre</label>
          <input type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
        </div>
        {err && <div style={{ color: 'var(--danger)' }}>{err}</div>}
        <button className="btn" type="submit">Giris</button>
        <div className="muted" style={{ fontSize: 12 }}>
          Varsayilan admin: <b>admin / Admin123!</b>
        </div>
      </form>
    </div>
  )
}

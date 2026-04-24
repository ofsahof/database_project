import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, setAuth } from '../api.js'

export default function Register() {
  const [form, setForm] = useState({ username: '', email: '', password: '', country: 'TR' })
  const [err, setErr] = useState('')
  const nav = useNavigate()

  const submit = async (e) => {
    e.preventDefault()
    setErr('')
    try {
      const res = await api.register(form)
      setAuth(res.access_token, res.username, res.is_admin)
      nav('/')
      window.location.reload()
    } catch (e) { setErr(e.message) }
  }

  return (
    <div className="auth-card">
      <h1>Kayit Ol</h1>
      <form onSubmit={submit} className="stack">
        <div><label>Kullanici adi</label>
          <input value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} required /></div>
        <div><label>E-posta</label>
          <input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required /></div>
        <div><label>Sifre</label>
          <input type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required /></div>
        <div><label>Ulke</label>
          <input value={form.country} onChange={(e) => setForm({ ...form, country: e.target.value })} /></div>
        {err && <div style={{ color: 'var(--danger)' }}>{err}</div>}
        <button className="btn" type="submit">Kayit Ol</button>
      </form>
    </div>
  )
}

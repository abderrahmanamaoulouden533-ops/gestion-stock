import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../contexts/AuthContext'

export default function Register() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    email: '', mot_de_passe: '', nom: '', telephone: '', adresse: '',
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await register(form)
      navigate('/client/catalogue')
    } catch (err) {
      setError(err.message || 'Erreur')
    } finally {
      setLoading(false)
    }
  }

  const fields = [
    { name: 'email', label: 'Email', type: 'email', required: true },
    { name: 'mot_de_passe', label: 'Mot de passe (min 8)', type: 'password', required: true },
    { name: 'nom', label: 'Nom', type: 'text', required: true },
    { name: 'telephone', label: 'Téléphone', type: 'tel', required: false },
    { name: 'adresse', label: 'Adresse', type: 'text', required: false },
  ]

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 p-4">
      <form onSubmit={handleSubmit} className="bg-white p-8 rounded-lg shadow max-w-sm w-full space-y-4">
        <h1 className="text-2xl font-bold text-slate-900">Inscription client</h1>
        {error && <p className="text-sm text-red-600">{error}</p>}
        {fields.map((f) => (
          <div key={f.name}>
            <label className="block text-sm text-slate-700 mb-1">{f.label}</label>
            <input
              type={f.type}
              name={f.name}
              value={form[f.name]}
              onChange={handleChange}
              required={f.required}
              className="w-full px-3 py-2 border rounded"
            />
          </div>
        ))}
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-slate-900 text-white py-2 rounded hover:bg-slate-800 disabled:opacity-50"
        >
          {loading ? 'Inscription...' : "S'inscrire"}
        </button>
        <p className="text-sm text-slate-600 text-center">
          Déjà inscrit ? <Link to="/login" className="text-blue-600 underline">Se connecter</Link>
        </p>
      </form>
    </div>
  )
}

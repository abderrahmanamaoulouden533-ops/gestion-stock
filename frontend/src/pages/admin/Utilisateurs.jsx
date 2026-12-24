import { useEffect, useState } from 'react'
import { api } from '../../api/client'
import { asItems } from '../../utils/format'

const EMPTY = { email: '', mot_de_passe: '', nom: '', telephone: '', adresse: '', role: 'CLIENT' }

export default function AdminUtilisateurs() {
  const [users, setUsers] = useState([])
  const [form, setForm] = useState(EMPTY)
  const [error, setError] = useState('')

  const load = () => api.get('/utilisateurs')
    .then((r) => setUsers(asItems(r)))
    .catch((e) => setError(e.message))
  useEffect(() => { load() }, [])

  const submit = async (e) => {
    e.preventDefault(); setError('')
    try {
      await api.post('/utilisateurs', form)
      setForm(EMPTY); load()
    } catch (err) { setError(err.message) }
  }

  const toggleActif = async (u) => {
    try { await api.put(`/utilisateurs/${u.id}`, { actif: !u.actif }); load() }
    catch (e) { alert(e.message) }
  }

  const remove = async (u) => {
    if (!confirm(`Supprimer (logique) ${u.email} ?`)) return
    try { await api.del(`/utilisateurs/${u.id}`); load() }
    catch (e) { alert(e.message) }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Utilisateurs</h1>
      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}

      <form onSubmit={submit} className="bg-white rounded-lg shadow p-4 grid md:grid-cols-6 gap-3 items-end">
        <div className="md:col-span-2">
          <label className="block text-xs text-slate-600 mb-1">Email</label>
          <input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })}
            required className="w-full px-2 py-1.5 border rounded text-sm" />
        </div>
        <div>
          <label className="block text-xs text-slate-600 mb-1">Mot de passe</label>
          <input type="password" minLength={8} value={form.mot_de_passe}
            onChange={(e) => setForm({ ...form, mot_de_passe: e.target.value })}
            required className="w-full px-2 py-1.5 border rounded text-sm" />
        </div>
        <div>
          <label className="block text-xs text-slate-600 mb-1">Nom</label>
          <input value={form.nom} onChange={(e) => setForm({ ...form, nom: e.target.value })}
            required className="w-full px-2 py-1.5 border rounded text-sm" />
        </div>
        <div>
          <label className="block text-xs text-slate-600 mb-1">Rôle</label>
          <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}
            className="w-full px-2 py-1.5 border rounded text-sm bg-white">
            <option value="CLIENT">CLIENT</option>
            <option value="FOURNISSEUR">FOURNISSEUR</option>
            <option value="ADMIN">ADMIN</option>
          </select>
        </div>
        <div>
          <button className="w-full px-4 py-1.5 bg-slate-900 text-white rounded text-sm">Créer</button>
        </div>
      </form>

      <div className="bg-white rounded-lg shadow overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-slate-100 text-slate-700">
            <tr>
              <th className="text-left p-3">Email</th>
              <th className="text-left p-3">Nom</th>
              <th className="text-left p-3">Rôle</th>
              <th className="text-left p-3">Actif</th>
              <th className="p-3"></th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="border-t">
                <td className="p-3">{u.email}</td>
                <td className="p-3">{u.nom}</td>
                <td className="p-3">{u.role}</td>
                <td className="p-3">
                  <button onClick={() => toggleActif(u)}
                    className={`text-xs px-2 py-0.5 rounded ${u.actif ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-200 text-slate-700'}`}>
                    {u.actif ? 'Actif' : 'Inactif'}
                  </button>
                </td>
                <td className="p-3 text-right">
                  <button onClick={() => remove(u)} className="text-red-600 text-xs underline">Supprimer</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
import { useEffect, useState } from 'react'
import { api } from '../../api/client'

export default function AdminCategories() {
  const [cats, setCats] = useState([])
  const [nom, setNom] = useState('')
  const [editId, setEditId] = useState(null)
  const [editNom, setEditNom] = useState('')
  const [error, setError] = useState('')

  const load = () => api.get('/categories')
    .then((r) => setCats(Array.isArray(r) ? r : []))
    .catch((e) => setError(e.message))
  useEffect(() => { load() }, [])

  const create = async (e) => {
    e.preventDefault(); setError('')
    try { await api.post('/categories', { nom }); setNom(''); load() }
    catch (err) { setError(err.message) }
  }

  const saveEdit = async (id) => {
    setError('')
    try { await api.put(`/categories/${id}`, { nom: editNom }); setEditId(null); load() }
    catch (err) { setError(err.message) }
  }

  const remove = async (id) => {
    if (!confirm('Supprimer cette catégorie ?')) return
    try { await api.del(`/categories/${id}`); load() }
    catch (err) { alert(err.message) }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Catégories</h1>
      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}

      <form onSubmit={create} className="flex gap-2">
        <input value={nom} onChange={(e) => setNom(e.target.value)} placeholder="Nouvelle catégorie"
          required className="flex-1 px-3 py-2 border rounded bg-white" />
        <button className="px-4 py-2 bg-slate-900 text-white rounded">Ajouter</button>
      </form>

      <div className="bg-white rounded-lg shadow">
        <table className="w-full text-sm">
          <thead className="bg-slate-100 text-slate-700">
            <tr><th className="text-left p-3">Nom</th><th className="p-3"></th></tr>
          </thead>
          <tbody>
            {cats.map((c) => (
              <tr key={c.id} className="border-t">
                <td className="p-3">
                  {editId === c.id ? (
                    <input value={editNom} onChange={(e) => setEditNom(e.target.value)}
                      className="px-2 py-1 border rounded text-sm" />
                  ) : c.nom}
                </td>
                <td className="p-3 text-right space-x-2">
                  {editId === c.id ? (
                    <>
                      <button onClick={() => saveEdit(c.id)} className="text-emerald-700 text-xs underline">Enregistrer</button>
                      <button onClick={() => setEditId(null)} className="text-slate-600 text-xs underline">Annuler</button>
                    </>
                  ) : (
                    <>
                      <button onClick={() => { setEditId(c.id); setEditNom(c.nom) }} className="text-blue-600 text-xs underline">Renommer</button>
                      <button onClick={() => remove(c.id)} className="text-red-600 text-xs underline">Supprimer</button>
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
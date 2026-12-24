import { useEffect, useState } from 'react'
import { api } from '../../api/client'
import { formatMAD, asItems } from '../../utils/format'

const EMPTY = { reference: '', designation: '', categorie_id: '', prix_vente: '', seuil_min: 0 }

export default function AdminProduits() {
  const [produits, setProduits] = useState([])
  const [categories, setCategories] = useState([])
  const [form, setForm] = useState(EMPTY)
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState('')

  const load = () => {
    Promise.all([api.get('/produits'), api.get('/categories')])
      .then(([p, c]) => {
        setProduits(asItems(p))
        setCategories(Array.isArray(c) ? c : [])
      })
      .catch((e) => setError(e.message))
  }
  useEffect(() => { load() }, [])

  const reset = () => { setForm(EMPTY); setEditingId(null); setError('') }

  const submit = async (e) => {
    e.preventDefault(); setError('')
    try {
      const payload = {
        ...(editingId ? {} : { reference: form.reference }),
        designation: form.designation,
        categorie_id: Number(form.categorie_id),
        prix_vente: Number(form.prix_vente),
        seuil_min: Number(form.seuil_min || 0),
      }
      if (editingId) await api.put(`/produits/${editingId}`, payload)
      else await api.post('/produits', payload)
      reset(); load()
    } catch (err) { setError(err.message) }
  }

  const edit = (p) => {
    setEditingId(p.id)
    setForm({
      reference: p.reference,
      designation: p.designation,
      categorie_id: p.categorie_id,
      prix_vente: p.prix_vente,
      seuil_min: p.seuil_min,
    })
  }

  const remove = async (p) => {
    if (!confirm(`Supprimer (logique) le produit ${p.reference} ?`)) return
    try { await api.del(`/produits/${p.id}`); load() }
    catch (e) { alert(e.message) }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Produits</h1>
      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}

      <form onSubmit={submit} className="bg-white rounded-lg shadow p-4 grid md:grid-cols-6 gap-3 items-end">
        {!editingId && (
          <div>
            <label className="block text-xs text-slate-600 mb-1">Référence</label>
            <input value={form.reference} onChange={(e) => setForm({ ...form, reference: e.target.value })}
              required className="w-full px-2 py-1.5 border rounded text-sm" />
          </div>
        )}
        <div className="md:col-span-2">
          <label className="block text-xs text-slate-600 mb-1">Désignation</label>
          <input value={form.designation} onChange={(e) => setForm({ ...form, designation: e.target.value })}
            required className="w-full px-2 py-1.5 border rounded text-sm" />
        </div>
        <div>
          <label className="block text-xs text-slate-600 mb-1">Catégorie</label>
          <select value={form.categorie_id} onChange={(e) => setForm({ ...form, categorie_id: e.target.value })}
            required className="w-full px-2 py-1.5 border rounded text-sm bg-white">
            <option value="">--</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.nom}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-600 mb-1">Prix (MAD)</label>
          <input type="number" step="0.01" value={form.prix_vente}
            onChange={(e) => setForm({ ...form, prix_vente: e.target.value })}
            required className="w-full px-2 py-1.5 border rounded text-sm" />
        </div>
        <div>
          <label className="block text-xs text-slate-600 mb-1">Seuil min</label>
          <input type="number" value={form.seuil_min}
            onChange={(e) => setForm({ ...form, seuil_min: e.target.value })}
            className="w-full px-2 py-1.5 border rounded text-sm" />
        </div>
        <div className="md:col-span-6 flex gap-2">
          <button type="submit" className="px-4 py-1.5 bg-slate-900 text-white rounded text-sm">
            {editingId ? 'Enregistrer' : 'Créer'}
          </button>
          {editingId && (
            <button type="button" onClick={reset} className="px-4 py-1.5 border rounded text-sm">Annuler</button>
          )}
        </div>
      </form>

      <div className="bg-white rounded-lg shadow overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-slate-100 text-slate-700">
            <tr>
              <th className="text-left p-3">Réf.</th>
              <th className="text-left p-3">Désignation</th>
              <th className="text-left p-3">Catégorie</th>
              <th className="text-right p-3">Prix</th>
              <th className="text-right p-3">Stock</th>
              <th className="text-right p-3">Seuil</th>
              <th className="p-3"></th>
            </tr>
          </thead>
          <tbody>
            {produits.map((p) => (
              <tr key={p.id} className="border-t">
                <td className="p-3 font-mono">{p.reference}</td>
                <td className="p-3">{p.designation}</td>
                <td className="p-3">{p.categorie_nom || '-'}</td>
                <td className="p-3 text-right">{formatMAD(p.prix_vente)}</td>
                <td className={`p-3 text-right ${p.en_alerte ? 'text-red-600 font-bold' : ''}`}>{p.quantite_stock}</td>
                <td className="p-3 text-right">{p.seuil_min}</td>
                <td className="p-3 text-right space-x-2">
                  <button onClick={() => edit(p)} className="text-blue-600 text-xs underline">Modifier</button>
                  <button onClick={() => remove(p)} className="text-red-600 text-xs underline">Supprimer</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
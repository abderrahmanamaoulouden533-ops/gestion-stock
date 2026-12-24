import { useEffect, useState } from 'react'
import { api } from '../../api/client'
import { formatDate, asItems } from '../../utils/format'

const EMPTY = { produit_id: '', type: 'ENTREE', quantite: 1, motif: '', reference_doc: '' }

export default function AdminMouvements() {
  const [mouvements, setMouvements] = useState([])
  const [produits, setProduits] = useState([])
  const [form, setForm] = useState(EMPTY)
  const [error, setError] = useState('')
  const [ok, setOk] = useState('')

  const load = () => {
    Promise.all([api.get('/mouvements'), api.get('/produits')])
      .then(([m, p]) => {
        setMouvements(asItems(m))
        setProduits(asItems(p))
      })
      .catch((e) => setError(e.message))
  }
  useEffect(() => { load() }, [])

  const submit = async (e) => {
    e.preventDefault(); setError(''); setOk('')
    try {
      await api.post('/mouvements', {
        produit_id: Number(form.produit_id),
        type: form.type,
        quantite: Number(form.quantite),
        motif: form.motif || null,
        reference_doc: form.reference_doc || null,
      })
      setOk('Mouvement enregistré.')
      setForm({ ...EMPTY, produit_id: form.produit_id })
      load()
    } catch (err) { setError(err.message) }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Mouvements de stock</h1>
      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}
      {ok && <div className="p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded text-sm">{ok}</div>}

      <form onSubmit={submit} className="bg-white rounded-lg shadow p-4 grid md:grid-cols-6 gap-3 items-end">
        <div className="md:col-span-2">
          <label className="block text-xs text-slate-600 mb-1">Produit</label>
          <select value={form.produit_id} onChange={(e) => setForm({ ...form, produit_id: e.target.value })}
            required className="w-full px-2 py-1.5 border rounded text-sm bg-white">
            <option value="">--</option>
            {produits.map((p) => (
              <option key={p.id} value={p.id}>{p.reference} — {p.designation} (stock {p.quantite_stock})</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-600 mb-1">Type</label>
          <select value={form.type} onChange={(e) => setForm({ ...form, type: e.target.value })}
            className="w-full px-2 py-1.5 border rounded text-sm bg-white">
            <option value="ENTREE">ENTREE</option>
            <option value="SORTIE">SORTIE</option>
            <option value="AJUSTEMENT">AJUSTEMENT</option>
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-600 mb-1">Quantité</label>
          <input type="number" min="0" value={form.quantite}
            onChange={(e) => setForm({ ...form, quantite: e.target.value })}
            required className="w-full px-2 py-1.5 border rounded text-sm" />
        </div>
        <div className="md:col-span-2">
          <label className="block text-xs text-slate-600 mb-1">Motif</label>
          <input value={form.motif} onChange={(e) => setForm({ ...form, motif: e.target.value })}
            className="w-full px-2 py-1.5 border rounded text-sm" />
        </div>
        <div className="md:col-span-6">
          <button className="px-4 py-1.5 bg-slate-900 text-white rounded text-sm">Enregistrer le mouvement</button>
        </div>
      </form>

      <div className="bg-white rounded-lg shadow overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-slate-100 text-slate-700">
            <tr>
              <th className="text-left p-3">Date</th>
              <th className="text-left p-3">Produit</th>
              <th className="text-left p-3">Type</th>
              <th className="text-right p-3">Qté</th>
              <th className="text-right p-3">Delta</th>
              <th className="text-left p-3">Motif</th>
              <th className="text-left p-3">Par</th>
            </tr>
          </thead>
          <tbody>
            {mouvements.map((m) => (
              <tr key={m.id} className="border-t">
                <td className="p-3">{formatDate(m.cree_le)}</td>
                <td className="p-3">{m.produit_reference || `#${m.produit_id}`} — {m.produit_designation}</td>
                <td className="p-3">{m.type}</td>
                <td className="p-3 text-right">{m.quantite}</td>
                <td className={`p-3 text-right ${m.delta < 0 ? 'text-red-600' : 'text-emerald-700'}`}>{m.delta > 0 ? `+${m.delta}` : m.delta}</td>
                <td className="p-3">{m.motif || '-'}</td>
                <td className="p-3">{m.cree_par_nom || `#${m.cree_par}`}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
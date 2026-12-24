import { useEffect, useState } from 'react'
import { api } from '../../api/client'
import { formatDate, asItems } from '../../utils/format'

export default function AdminDemandesAppro() {
  const [demandes, setDemandes] = useState([])
  const [fournisseurs, setFournisseurs] = useState([])
  const [produits, setProduits] = useState([])
  const [form, setForm] = useState({ fournisseur_id: '', lignes: [{ produit_id: '', quantite: 1 }] })
  const [error, setError] = useState('')

  const load = () => {
    Promise.all([api.get('/demandes-appro'), api.get('/utilisateurs'), api.get('/produits')])
      .then(([d, u, p]) => {
        setDemandes(asItems(d))
        const users = asItems(u)
        setFournisseurs(users.filter((x) => x.role === 'FOURNISSEUR'))
        setProduits(asItems(p))
      })
      .catch((e) => setError(e.message))
  }
  useEffect(() => { load() }, [])

  const addLigne = () => setForm({ ...form, lignes: [...form.lignes, { produit_id: '', quantite: 1 }] })
  const updateLigne = (i, key, val) => {
    const lignes = [...form.lignes]
    lignes[i] = { ...lignes[i], [key]: val }
    setForm({ ...form, lignes })
  }
  const removeLigne = (i) => setForm({ ...form, lignes: form.lignes.filter((_, idx) => idx !== i) })

  const submit = async (e) => {
    e.preventDefault(); setError('')
    try {
      const lignes = form.lignes
        .filter((l) => l.produit_id && l.quantite > 0)
        .map((l) => ({ produit_id: Number(l.produit_id), quantite: Number(l.quantite) }))
      await api.post('/demandes-appro', { fournisseur_id: Number(form.fournisseur_id), lignes })
      setForm({ fournisseur_id: '', lignes: [{ produit_id: '', quantite: 1 }] })
      load()
    } catch (err) { setError(err.message) }
  }

  const recevoir = async (id) => {
    if (!confirm(`Confirmer la réception de la demande #${id} ? (mouvement ENTREE)`)) return
    try { await api.post(`/demandes-appro/${id}/recevoir`); load() }
    catch (e) { alert(e.message) }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Approvisionnement</h1>
      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}

      <form onSubmit={submit} className="bg-white rounded-lg shadow p-4 space-y-3">
        <div className="grid md:grid-cols-3 gap-3 items-end">
          <div>
            <label className="block text-xs text-slate-600 mb-1">Fournisseur</label>
            <select value={form.fournisseur_id} onChange={(e) => setForm({ ...form, fournisseur_id: e.target.value })}
              required className="w-full px-2 py-1.5 border rounded text-sm bg-white">
              <option value="">--</option>
              {fournisseurs.map((f) => <option key={f.id} value={f.id}>{f.nom} ({f.email})</option>)}
            </select>
          </div>
        </div>
        <div className="space-y-2">
          {form.lignes.map((l, i) => (
            <div key={i} className="flex gap-2 items-end">
              <div className="flex-1">
                <label className="block text-xs text-slate-600 mb-1">Produit</label>
                <select value={l.produit_id} onChange={(e) => updateLigne(i, 'produit_id', e.target.value)}
                  required className="w-full px-2 py-1.5 border rounded text-sm bg-white">
                  <option value="">--</option>
                  {produits.map((p) => <option key={p.id} value={p.id}>{p.reference} — {p.designation}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-xs text-slate-600 mb-1">Qté</label>
                <input type="number" min="1" value={l.quantite}
                  onChange={(e) => updateLigne(i, 'quantite', e.target.value)}
                  className="w-24 px-2 py-1.5 border rounded text-sm" />
              </div>
              {form.lignes.length > 1 && (
                <button type="button" onClick={() => removeLigne(i)} className="px-2 py-1.5 border rounded text-sm text-red-600">×</button>
              )}
            </div>
          ))}
        </div>
        <div className="flex gap-2">
          <button type="button" onClick={addLigne} className="px-3 py-1.5 border rounded text-sm">+ Ligne</button>
          <button className="px-4 py-1.5 bg-slate-900 text-white rounded text-sm">Créer la demande</button>
        </div>
      </form>

      <div className="space-y-3">
        {demandes.map((d) => (
          <div key={d.id} className="bg-white rounded-lg shadow p-4">
            <div className="flex flex-wrap justify-between gap-2">
              <div>
                <span className="font-mono font-bold">{d.numero}</span>
                <span className="ml-3 text-sm text-slate-600">Fournisseur : {d.fournisseur_nom || `#${d.fournisseur_id}`}</span>
                <span className="ml-3 text-xs text-slate-500">{formatDate(d.cree_le)}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="px-2 py-0.5 rounded text-xs bg-slate-100">{d.statut}</span>
                {d.statut === 'EXPEDIEE' && (
                  <button onClick={() => recevoir(d.id)} className="text-xs px-2 py-1 bg-emerald-600 text-white rounded">
                    Confirmer réception
                  </button>
                )}
              </div>
            </div>
            <div className="mt-2 text-sm text-slate-600">
              {d.delai_propose && <span>Délai : {d.delai_propose} — </span>}
              {d.prix_propose != null && <span>Prix : {d.prix_propose} MAD — </span>}
              {d.motif_refus && <span className="text-red-600">Motif refus : {d.motif_refus}</span>}
            </div>
            <table className="w-full text-sm mt-2">
              <tbody>
                {(d.lignes || []).map((l) => (
                  <tr key={l.id} className="border-t">
                    <td className="py-1">{l.produit_designation || `#${l.produit_id}`}</td>
                    <td className="py-1 text-right">x{l.quantite}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ))}
        {demandes.length === 0 && <div className="bg-white rounded-lg shadow p-6 text-center text-slate-500">Aucune demande.</div>}
      </div>
    </div>
  )
}
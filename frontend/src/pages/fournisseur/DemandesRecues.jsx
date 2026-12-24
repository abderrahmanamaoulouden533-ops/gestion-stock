import { useEffect, useState } from 'react'
import { api } from '../../api/client'
import { formatDate, asItems } from '../../utils/format'

export default function FournisseurDemandes() {
  const [demandes, setDemandes] = useState([])
  const [error, setError] = useState('')
  const [reponse, setReponse] = useState({})

  const load = () => api.get('/demandes-appro')
    .then((r) => setDemandes(asItems(r)))
    .catch((e) => setError(e.message))
  useEffect(() => { load() }, [])

  const setField = (id, key, val) => {
    setReponse((prev) => ({
      ...prev,
      [id]: { decision: 'ACCEPTEE', delai_propose: '', prix_propose: '', motif_refus: '', ...(prev[id] || {}), [key]: val },
    }))
  }

  const repondre = async (id) => {
    const r = reponse[id] || { decision: 'ACCEPTEE' }
    const payload = {
      decision: r.decision,
      delai_propose: r.delai_propose || null,
      prix_propose: r.prix_propose ? Number(r.prix_propose) : null,
      motif_refus: r.motif_refus || null,
    }
    try { await api.post(`/demandes-appro/${id}/repondre`, payload); load() }
    catch (e) { alert(e.message) }
  }

  const expedier = async (id) => {
    if (!confirm(`Déclarer l'expédition de la demande #${id} ?`)) return
    try { await api.post(`/demandes-appro/${id}/expedier`); load() }
    catch (e) { alert(e.message) }
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-slate-900">Demandes reçues</h1>
      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}

      {demandes.map((d) => {
        const r = reponse[d.id] || {}
        const decision = r.decision || 'ACCEPTEE'
        return (
          <div key={d.id} className="bg-white rounded-lg shadow p-4 space-y-3">
            <div className="flex flex-wrap justify-between gap-2">
              <div>
                <span className="font-mono font-bold">{d.numero}</span>
                <span className="ml-3 text-xs text-slate-500">{formatDate(d.cree_le)}</span>
              </div>
              <span className="px-2 py-0.5 rounded text-xs bg-slate-100">{d.statut}</span>
            </div>
            <table className="w-full text-sm">
              <tbody>
                {(d.lignes || []).map((l) => (
                  <tr key={l.id} className="border-t">
                    <td className="py-1">{l.produit_designation || `#${l.produit_id}`}</td>
                    <td className="py-1 text-right">x{l.quantite}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            {d.statut === 'ENVOYEE' && (
              <div className="grid md:grid-cols-5 gap-2 items-end border-t pt-3">
                <div>
                  <label className="block text-xs text-slate-600 mb-1">Décision</label>
                  <select value={decision} onChange={(e) => setField(d.id, 'decision', e.target.value)}
                    className="w-full px-2 py-1.5 border rounded text-sm bg-white">
                    <option value="ACCEPTEE">ACCEPTEE</option>
                    <option value="REFUSEE">REFUSEE</option>
                  </select>
                </div>
                {decision === 'ACCEPTEE' ? (
                  <>
                    <div>
                      <label className="block text-xs text-slate-600 mb-1">Délai</label>
                      <input value={r.delai_propose || ''} onChange={(e) => setField(d.id, 'delai_propose', e.target.value)}
                        placeholder="ex: 5 jours" className="w-full px-2 py-1.5 border rounded text-sm" />
                    </div>
                    <div>
                      <label className="block text-xs text-slate-600 mb-1">Prix (MAD)</label>
                      <input type="number" step="0.01" value={r.prix_propose || ''}
                        onChange={(e) => setField(d.id, 'prix_propose', e.target.value)}
                        className="w-full px-2 py-1.5 border rounded text-sm" />
                    </div>
                  </>
                ) : (
                  <div className="md:col-span-3">
                    <label className="block text-xs text-slate-600 mb-1">Motif de refus</label>
                    <input value={r.motif_refus || ''} onChange={(e) => setField(d.id, 'motif_refus', e.target.value)}
                      className="w-full px-2 py-1.5 border rounded text-sm" />
                  </div>
                )}
                <button onClick={() => repondre(d.id)} className="px-3 py-1.5 bg-slate-900 text-white rounded text-sm">
                  Répondre
                </button>
              </div>
            )}

            {d.statut === 'ACCEPTEE' && (
              <button onClick={() => expedier(d.id)} className="px-3 py-1.5 bg-blue-600 text-white rounded text-sm">
                Déclarer expédition
              </button>
            )}
          </div>
        )
      })}
      {demandes.length === 0 && <div className="bg-white rounded-lg shadow p-6 text-center text-slate-500">Aucune demande.</div>}
    </div>
  )
}
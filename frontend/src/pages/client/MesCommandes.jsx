import { useEffect, useState } from 'react'
import { api } from '../../api/client'
import { formatMAD, formatDate, asItems } from '../../utils/format'

const STATUT_COLORS = {
  EN_ATTENTE: 'bg-amber-100 text-amber-800',
  VALIDEE: 'bg-emerald-100 text-emerald-800',
  REFUSEE: 'bg-red-100 text-red-800',
  ANNULEE: 'bg-slate-200 text-slate-700',
}

export default function MesCommandes() {
  const [commandes, setCommandes] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = () => {
    setLoading(true)
    api.get('/commandes')
      .then((res) => setCommandes(asItems(res)))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }
  useEffect(() => { load() }, [])

  const annuler = async (id) => {
    if (!confirm(`Annuler la commande #${id} ?`)) return
    try { await api.post(`/commandes/${id}/annuler`); load() }
    catch (e) { alert(e.message) }
  }

  if (loading) return <div className="text-slate-500">Chargement...</div>

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-slate-900">Mes commandes</h1>
      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}

      <div className="space-y-3">
        {commandes.map((c) => (
          <div key={c.id} className="bg-white rounded-lg shadow p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <span className="font-mono font-bold">{c.numero}</span>
                <span className="text-slate-500 text-sm ml-3">{formatDate(c.cree_le)}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className={`px-2 py-0.5 rounded text-xs font-medium ${STATUT_COLORS[c.statut] || 'bg-slate-100'}`}>
                  {c.statut}
                </span>
                {c.statut === 'EN_ATTENTE' && (
                  <button onClick={() => annuler(c.id)} className="text-xs text-red-600 underline">
                    Annuler
                  </button>
                )}
              </div>
            </div>
            <table className="w-full text-sm mt-3">
              <thead className="text-slate-500">
                <tr>
                  <th className="text-left">Produit</th>
                  <th className="text-right">Qté</th>
                  <th className="text-right">PU</th>
                  <th className="text-right">Sous-total</th>
                </tr>
              </thead>
              <tbody>
                {(c.lignes || []).map((l) => (
                  <tr key={l.id} className="border-t">
                    <td className="py-1">{l.produit_designation || l.produit_reference || `#${l.produit_id}`}</td>
                    <td className="py-1 text-right">{l.quantite}</td>
                    <td className="py-1 text-right">{formatMAD(l.prix_unitaire)}</td>
                    <td className="py-1 text-right">{formatMAD(l.sous_total)}</td>
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr className="border-t font-bold">
                  <td colSpan={3} className="py-2 text-right">Total</td>
                  <td className="py-2 text-right">{formatMAD(c.total)}</td>
                </tr>
              </tfoot>
            </table>
          </div>
        ))}
        {commandes.length === 0 && (
          <div className="bg-white rounded-lg shadow p-6 text-center text-slate-500">Aucune commande.</div>
        )}
      </div>
    </div>
  )
}
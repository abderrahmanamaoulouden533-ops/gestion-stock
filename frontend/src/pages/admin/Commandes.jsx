import { useEffect, useState } from 'react'
import { api } from '../../api/client'
import { formatMAD, formatDate, asItems } from '../../utils/format'

const STATUT_COLORS = {
  EN_ATTENTE: 'bg-amber-100 text-amber-800',
  VALIDEE: 'bg-emerald-100 text-emerald-800',
  REFUSEE: 'bg-red-100 text-red-800',
  ANNULEE: 'bg-slate-200 text-slate-700',
}

export default function AdminCommandes() {
  const [commandes, setCommandes] = useState([])
  const [error, setError] = useState('')

  const load = () => api.get('/commandes')
    .then((r) => setCommandes(asItems(r)))
    .catch((e) => setError(e.message))
  useEffect(() => { load() }, [])

  const action = async (id, act) => {
    if (!confirm(`${act === 'valider' ? 'Valider' : 'Refuser'} la commande #${id} ?`)) return
    try { await api.post(`/commandes/${id}/${act}`); load() }
    catch (e) { alert(e.message) }
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-slate-900">Commandes clients</h1>
      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}

      <div className="space-y-3">
        {commandes.map((c) => (
          <div key={c.id} className="bg-white rounded-lg shadow p-4">
            <div className="flex flex-wrap justify-between gap-2">
              <div>
                <span className="font-mono font-bold">{c.numero}</span>
                <span className="ml-3 text-sm text-slate-600">Client : {c.client_nom || `#${c.client_id}`}</span>
                <span className="ml-3 text-xs text-slate-500">{formatDate(c.cree_le)}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className={`px-2 py-0.5 rounded text-xs ${STATUT_COLORS[c.statut] || ''}`}>{c.statut}</span>
                {c.statut === 'EN_ATTENTE' && (
                  <>
                    <button onClick={() => action(c.id, 'valider')} className="text-xs px-2 py-1 bg-emerald-600 text-white rounded">Valider</button>
                    <button onClick={() => action(c.id, 'refuser')} className="text-xs px-2 py-1 bg-red-600 text-white rounded">Refuser</button>
                  </>
                )}
              </div>
            </div>
            <table className="w-full text-sm mt-3">
              <tbody>
                {(c.lignes || []).map((l) => (
                  <tr key={l.id} className="border-t">
                    <td className="py-1">{l.produit_designation || `#${l.produit_id}`}</td>
                    <td className="py-1 text-right">x{l.quantite}</td>
                    <td className="py-1 text-right">{formatMAD(l.sous_total)}</td>
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr className="border-t font-bold">
                  <td className="py-2">Total</td>
                  <td colSpan={2} className="py-2 text-right">{formatMAD(c.total)}</td>
                </tr>
              </tfoot>
            </table>
          </div>
        ))}
        {commandes.length === 0 && <div className="bg-white rounded-lg shadow p-6 text-center text-slate-500">Aucune commande.</div>}
      </div>
    </div>
  )
}
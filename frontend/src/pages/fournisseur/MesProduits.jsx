import { useEffect, useState } from 'react'
import { api } from '../../api/client'
import { asItems } from '../../utils/format'

export default function FournisseurProduits() {
  const [mesProduits, setMesProduits] = useState([])
  const [catalogue, setCatalogue] = useState([])
  const [error, setError] = useState('')

  const load = () => {
    Promise.all([api.get('/fournisseur/produits'), api.get('/catalogue')])
      .then(([mp, cat]) => {
        setMesProduits(asItems(mp))
        setCatalogue(asItems(cat))
      })
      .catch((e) => setError(e.message))
  }
  useEffect(() => { load() }, [])

  const idsProposes = new Set(mesProduits.map((p) => p.id))

  const ajouter = async (produitId) => {
    try { await api.post(`/fournisseur/produits/${produitId}`); load() }
    catch (e) { alert(e.message) }
  }
  const retirer = async (produitId) => {
    if (!confirm('Retirer ce produit de votre catalogue ?')) return
    try { await api.del(`/fournisseur/produits/${produitId}`); load() }
    catch (e) { alert(e.message) }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Mes produits proposés</h1>
      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}

      <div className="bg-white rounded-lg shadow overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-slate-100 text-slate-700">
            <tr>
              <th className="text-left p-3">Référence</th>
              <th className="text-left p-3">Désignation</th>
              <th className="text-left p-3">Statut</th>
              <th className="p-3"></th>
            </tr>
          </thead>
          <tbody>
            {catalogue.map((p) => {
              const propose = idsProposes.has(p.id)
              return (
                <tr key={p.id} className="border-t">
                  <td className="p-3 font-mono">{p.reference}</td>
                  <td className="p-3">{p.designation}</td>
                  <td className="p-3">
                    {propose ? <span className="text-emerald-700">Proposé</span> : <span className="text-slate-500">Non proposé</span>}
                  </td>
                  <td className="p-3 text-right">
                    {propose ? (
                      <button onClick={() => retirer(p.id)} className="text-xs text-red-600 underline">Retirer</button>
                    ) : (
                      <button onClick={() => ajouter(p.id)} className="text-xs text-blue-600 underline">Proposer</button>
                    )}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
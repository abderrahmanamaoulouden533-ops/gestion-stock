import { useEffect, useMemo, useState } from 'react'
import { api } from '../../api/client'
import { formatMAD, asItems } from '../../utils/format'

export default function Catalogue() {
  const [produits, setProduits] = useState([])
  const [categories, setCategories] = useState([])
  const [search, setSearch] = useState('')
  const [catId, setCatId] = useState('')
  const [panier, setPanier] = useState({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    Promise.all([api.get('/catalogue'), api.get('/categories')])
      .then(([catRes, cats]) => {
        setProduits(asItems(catRes))
        setCategories(Array.isArray(cats) ? cats : [])
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  const filtered = useMemo(() => {
    return produits.filter((p) => {
      const matchSearch = !search ||
        p.designation.toLowerCase().includes(search.toLowerCase()) ||
        p.reference.toLowerCase().includes(search.toLowerCase())
      const matchCat = !catId || String(p.categorie_id) === String(catId)
      return matchSearch && matchCat
    })
  }, [produits, search, catId])

  const addToCart = (p) => setPanier((prev) => ({ ...prev, [p.id]: (prev[p.id] || 0) + 1 }))

  const changeQty = (id, q) => {
    setPanier((prev) => {
      const next = { ...prev }
      if (q <= 0) delete next[id]
      else next[id] = q
      return next
    })
  }

  const lignes = Object.entries(panier).map(([id, quantite]) => ({
    produit_id: Number(id),
    quantite,
  }))

  const totalPanier = lignes.reduce((sum, l) => {
    const p = produits.find((x) => x.id === l.produit_id)
    return sum + (p ? Number(p.prix_vente) * l.quantite : 0)
  }, 0)

  const submitCommande = async () => {
    if (lignes.length === 0) return
    setSubmitting(true); setError(''); setMessage('')
    try {
      const cmd = await api.post('/commandes', { lignes })
      setMessage(`Commande ${cmd.numero} créée (statut ${cmd.statut}). Aucun stock n'est décrémenté avant validation admin (H-02).`)
      setPanier({})
    } catch (e) { setError(e.message) }
    finally { setSubmitting(false) }
  }

  if (loading) return <div className="text-slate-500">Chargement du catalogue...</div>

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Catalogue</h1>
        <p className="text-slate-600 text-sm">Parcourez les produits et composez votre commande.</p>
      </div>

      {error && <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded text-sm">{error}</div>}
      {message && <div className="p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded text-sm">{message}</div>}

      <div className="grid md:grid-cols-3 gap-6">
        <div className="md:col-span-2 space-y-4">
          <div className="flex flex-wrap gap-3">
            <input type="text" placeholder="Rechercher..." value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="flex-1 min-w-[200px] px-3 py-2 border rounded bg-white" />
            <select value={catId} onChange={(e) => setCatId(e.target.value)}
              className="px-3 py-2 border rounded bg-white">
              <option value="">Toutes catégories</option>
              {categories.map((c) => <option key={c.id} value={c.id}>{c.nom}</option>)}
            </select>
          </div>

          <div className="bg-white rounded-lg shadow overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-slate-100 text-slate-700">
                <tr>
                  <th className="text-left p-3">Référence</th>
                  <th className="text-left p-3">Désignation</th>
                  <th className="text-left p-3">Catégorie</th>
                  <th className="text-right p-3">Prix</th>
                  <th className="text-center p-3">Dispo</th>
                  <th className="p-3"></th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((p) => (
                  <tr key={p.id} className="border-t">
                    <td className="p-3 font-mono">{p.reference}</td>
                    <td className="p-3">{p.designation}</td>
                    <td className="p-3">{p.categorie_nom || '-'}</td>
                    <td className="p-3 text-right">{formatMAD(p.prix_vente)}</td>
                    <td className="p-3 text-center">
                      {p.disponible
                        ? <span className="text-emerald-700 font-medium">Oui</span>
                        : <span className="text-red-600 font-medium">Rupture</span>}
                    </td>
                    <td className="p-3 text-right">
                      <button onClick={() => addToCart(p)} disabled={!p.disponible}
                        className="px-3 py-1 bg-slate-900 text-white rounded text-xs disabled:opacity-40">
                        Ajouter
                      </button>
                    </td>
                  </tr>
                ))}
                {filtered.length === 0 && (
                  <tr><td colSpan={6} className="p-6 text-center text-slate-500">Aucun produit.</td></tr>
                )}
              </tbody>
            </table>
          </div>
        </div>

        <aside className="bg-white rounded-lg shadow p-4 space-y-3 h-fit">
          <h2 className="font-bold text-slate-900">Panier</h2>
          {lignes.length === 0 ? (
            <p className="text-sm text-slate-500">Panier vide.</p>
          ) : (
            <ul className="space-y-2">
              {lignes.map((l) => {
                const p = produits.find((x) => x.id === l.produit_id)
                if (!p) return null
                return (
                  <li key={l.produit_id} className="flex items-center justify-between gap-2 text-sm">
                    <div className="flex-1">
                      <div className="font-medium">{p.designation}</div>
                      <div className="text-xs text-slate-500">{formatMAD(p.prix_vente)} x {l.quantite}</div>
                    </div>
                    <input type="number" min="1" value={l.quantite}
                      onChange={(e) => changeQty(l.produit_id, Number(e.target.value))}
                      className="w-16 px-2 py-1 border rounded text-right" />
                  </li>
                )
              })}
            </ul>
          )}
          <div className="border-t pt-3 flex justify-between text-sm font-bold">
            <span>Total</span><span>{formatMAD(totalPanier)}</span>
          </div>
          <div className="flex gap-2">
            <button onClick={submitCommande} disabled={lignes.length === 0 || submitting}
              className="flex-1 bg-slate-900 text-white py-2 rounded text-sm disabled:opacity-40">
              {submitting ? 'Envoi...' : 'Passer commande'}
            </button>
            <button onClick={() => setPanier({})} disabled={lignes.length === 0}
              className="px-3 py-2 border rounded text-sm disabled:opacity-40">
              Vider
            </button>
          </div>
          <p className="text-xs text-slate-500">
            Le stock n'est décrémenté qu'à la validation par l'administrateur.
          </p>
        </aside>
      </div>
    </div>
  )
}
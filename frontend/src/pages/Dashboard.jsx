import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { useAuth } from '../contexts/AuthContext'
import { formatMAD, formatDate, asItems } from '../utils/format'

function KpiCard({ label, value, tone = 'slate' }) {
  const tones = {
    slate: 'bg-white',
    red: 'bg-red-50 border-red-200',
    emerald: 'bg-emerald-50 border-emerald-200',
    amber: 'bg-amber-50 border-amber-200',
  }
  return (
    <div className={`rounded-lg shadow border p-4 ${tones[tone]}`}>
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className="text-2xl font-bold text-slate-900 mt-1">{value}</div>
    </div>
  )
}

function AdminDashboard() {
  const [produits, setProduits] = useState([])
  const [commandes, setCommandes] = useState([])
  const [demandes, setDemandes] = useState([])
  const [mouvements, setMouvements] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get('/produits'),
      api.get('/commandes'),
      api.get('/demandes-appro'),
      api.get('/mouvements'),
    ])
      .then(([p, c, d, m]) => {
        setProduits(asItems(p))
        setCommandes(asItems(c))
        setDemandes(asItems(d))
        setMouvements(asItems(m))
      })
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="text-slate-500">Chargement du tableau de bord...</div>

  const valeurStock = produits.reduce((s, p) => s + Number(p.prix_vente) * p.quantite_stock, 0)
  const ruptures = produits.filter((p) => p.en_alerte || p.quantite_stock <= p.seuil_min)
  const cmdAttente = commandes.filter((c) => c.statut === 'EN_ATTENTE')
  const approEnCours = demandes.filter((d) => ['ENVOYEE', 'ACCEPTEE', 'EXPEDIEE'].includes(d.statut))

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Tableau de bord — Administrateur</h1>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard label="Produits actifs" value={produits.length} />
        <KpiCard label="Valeur du stock" value={formatMAD(valeurStock)} tone="emerald" />
        <KpiCard label="Alertes de rupture" value={ruptures.length} tone={ruptures.length ? 'red' : 'slate'} />
        <KpiCard label="Commandes en attente" value={cmdAttente.length} tone={cmdAttente.length ? 'amber' : 'slate'} />
      </div>

      {ruptures.length > 0 && (
        <div className="bg-white rounded-lg shadow p-4">
          <h2 className="font-bold text-slate-900 mb-2">Produits en alerte de rupture</h2>
          <table className="w-full text-sm">
            <thead className="text-slate-500">
              <tr>
                <th className="text-left py-1">Référence</th>
                <th className="text-left py-1">Désignation</th>
                <th className="text-right py-1">Stock</th>
                <th className="text-right py-1">Seuil</th>
              </tr>
            </thead>
            <tbody>
              {ruptures.map((p) => (
                <tr key={p.id} className="border-t">
                  <td className="py-1 font-mono">{p.reference}</td>
                  <td className="py-1">{p.designation}</td>
                  <td className="py-1 text-right text-red-600 font-bold">{p.quantite_stock}</td>
                  <td className="py-1 text-right">{p.seuil_min}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="grid lg:grid-cols-2 gap-4">
        <div className="bg-white rounded-lg shadow p-4">
          <h2 className="font-bold text-slate-900 mb-2">Derniers mouvements</h2>
          <table className="w-full text-sm">
            <thead className="text-slate-500">
              <tr>
                <th className="text-left py-1">Date</th>
                <th className="text-left py-1">Produit</th>
                <th className="text-left py-1">Type</th>
                <th className="text-right py-1">Delta</th>
              </tr>
            </thead>
            <tbody>
              {mouvements.slice(0, 8).map((m) => (
                <tr key={m.id} className="border-t">
                  <td className="py-1">{formatDate(m.cree_le)}</td>
                  <td className="py-1">{m.produit_designation || `#${m.produit_id}`}</td>
                  <td className="py-1">{m.type}</td>
                  <td className={`py-1 text-right ${m.delta < 0 ? 'text-red-600' : 'text-emerald-700'}`}>
                    {m.delta > 0 ? `+${m.delta}` : m.delta}
                  </td>
                </tr>
              ))}
              {mouvements.length === 0 && (
                <tr><td colSpan={4} className="py-3 text-center text-slate-500">Aucun mouvement.</td></tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="bg-white rounded-lg shadow p-4">
          <h2 className="font-bold text-slate-900 mb-2">Approvisionnements en cours</h2>
          <table className="w-full text-sm">
            <thead className="text-slate-500">
              <tr>
                <th className="text-left py-1">Numéro</th>
                <th className="text-left py-1">Fournisseur</th>
                <th className="text-left py-1">Statut</th>
              </tr>
            </thead>
            <tbody>
              {approEnCours.slice(0, 8).map((d) => (
                <tr key={d.id} className="border-t">
                  <td className="py-1 font-mono">{d.numero}</td>
                  <td className="py-1">{d.fournisseur_nom || `#${d.fournisseur_id}`}</td>
                  <td className="py-1">{d.statut}</td>
                </tr>
              ))}
              {approEnCours.length === 0 && (
                <tr><td colSpan={3} className="py-3 text-center text-slate-500">Aucune demande en cours.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function ClientDashboard() {
  const [commandes, setCommandes] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/commandes')
      .then((r) => setCommandes(asItems(r)))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="text-slate-500">Chargement...</div>

  const enAttente = commandes.filter((c) => c.statut === 'EN_ATTENTE').length
  const validees = commandes.filter((c) => c.statut === 'VALIDEE').length

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Tableau de bord — Client</h1>

      <div className="grid sm:grid-cols-3 gap-4">
        <KpiCard label="Mes commandes" value={commandes.length} />
        <KpiCard label="En attente de validation" value={enAttente} tone={enAttente ? 'amber' : 'slate'} />
        <KpiCard label="Validées" value={validees} tone="emerald" />
      </div>

      <div className="bg-white rounded-lg shadow p-4">
        <h2 className="font-bold text-slate-900 mb-2">Commandes récentes</h2>
        <table className="w-full text-sm">
          <thead className="text-slate-500">
            <tr>
              <th className="text-left py-1">Numéro</th>
              <th className="text-left py-1">Date</th>
              <th className="text-left py-1">Statut</th>
              <th className="text-right py-1">Total</th>
            </tr>
          </thead>
          <tbody>
            {commandes.slice(0, 10).map((c) => (
              <tr key={c.id} className="border-t">
                <td className="py-1 font-mono">{c.numero}</td>
                <td className="py-1">{formatDate(c.cree_le)}</td>
                <td className="py-1">{c.statut}</td>
                <td className="py-1 text-right">{formatMAD(c.total)}</td>
              </tr>
            ))}
            {commandes.length === 0 && (
              <tr><td colSpan={4} className="py-3 text-center text-slate-500">Aucune commande.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function FournisseurDashboard() {
  const [demandes, setDemandes] = useState([])
  const [produits, setProduits] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([api.get('/demandes-appro'), api.get('/fournisseur/produits')])
      .then(([d, p]) => {
        setDemandes(asItems(d))
        setProduits(asItems(p))
      })
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="text-slate-500">Chargement...</div>

  const aRepondre = demandes.filter((d) => d.statut === 'ENVOYEE').length
  const aExpedier = demandes.filter((d) => d.statut === 'ACCEPTEE').length

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Tableau de bord — Fournisseur</h1>

      <div className="grid sm:grid-cols-3 gap-4">
        <KpiCard label="Demandes à répondre" value={aRepondre} tone={aRepondre ? 'amber' : 'slate'} />
        <KpiCard label="Demandes à expédier" value={aExpedier} tone={aExpedier ? 'amber' : 'slate'} />
        <KpiCard label="Produits proposés" value={produits.length} />
      </div>

      <div className="bg-white rounded-lg shadow p-4">
        <h2 className="font-bold text-slate-900 mb-2">Dernières demandes</h2>
        <table className="w-full text-sm">
          <thead className="text-slate-500">
            <tr>
              <th className="text-left py-1">Numéro</th>
              <th className="text-left py-1">Date</th>
              <th className="text-left py-1">Statut</th>
            </tr>
          </thead>
          <tbody>
            {demandes.slice(0, 10).map((d) => (
              <tr key={d.id} className="border-t">
                <td className="py-1 font-mono">{d.numero}</td>
                <td className="py-1">{formatDate(d.cree_le)}</td>
                <td className="py-1">{d.statut}</td>
              </tr>
            ))}
            {demandes.length === 0 && (
              <tr><td colSpan={3} className="py-3 text-center text-slate-500">Aucune demande.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default function Dashboard() {
  const { user } = useAuth()
  if (user?.role === 'ADMIN') return <AdminDashboard />
  if (user?.role === 'FOURNISSEUR') return <FournisseurDashboard />
  return <ClientDashboard />
}
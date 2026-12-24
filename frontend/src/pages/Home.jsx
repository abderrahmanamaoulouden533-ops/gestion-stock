import { Link } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export default function Home() {
  const { user, loading } = useAuth()
  if (loading) return <div className="p-8 text-center text-slate-500">Chargement...</div>

  const target = !user
    ? null
    : user.role === 'ADMIN'
      ? '/admin/produits'
      : user.role === 'FOURNISSEUR'
        ? '/fournisseur/demandes'
        : '/client/catalogue'

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 p-8">
      <div className="max-w-2xl w-full bg-white rounded-lg shadow p-8 text-center space-y-4">
        <h1 className="text-3xl font-bold text-slate-900">Gestion de Stock</h1>
        <p className="text-slate-600">Application web de gestion de stock avec chatbot IA</p>
        <p className="text-sm text-slate-500">Mohamed Hajjaj — EMSI Tangier 2026-2027</p>
        <div className="pt-4 flex justify-center gap-3">
          {user ? (
            <Link to={target} className="px-4 py-2 bg-slate-900 text-white rounded">Accéder à mon espace</Link>
          ) : (
            <>
              <Link to="/login" className="px-4 py-2 bg-slate-900 text-white rounded">Se connecter</Link>
              <Link to="/register" className="px-4 py-2 border rounded">S'inscrire</Link>
            </>
          )}
        </div>
      </div>
    </div>
  )
}

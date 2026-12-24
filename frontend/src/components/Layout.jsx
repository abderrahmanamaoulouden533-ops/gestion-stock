import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

const NAV_BY_ROLE = {
  CLIENT: [
    { to: '/dashboard', label: 'Tableau de bord' },
    { to: '/client/catalogue', label: 'Catalogue' },
    { to: '/client/commandes', label: 'Mes commandes' },
    { to: '/chatbot', label: 'Assistant' },
  ],
  ADMIN: [
    { to: '/dashboard', label: 'Tableau de bord' },
    { to: '/admin/produits', label: 'Produits' },
    { to: '/admin/categories', label: 'Catégories' },
    { to: '/admin/mouvements', label: 'Mouvements' },
    { to: '/admin/commandes', label: 'Commandes' },
    { to: '/admin/demandes-appro', label: 'Approvisionnement' },
    { to: '/admin/utilisateurs', label: 'Utilisateurs' },
    { to: '/chatbot', label: 'Assistant' },
  ],
  FOURNISSEUR: [
    { to: '/dashboard', label: 'Tableau de bord' },
    { to: '/fournisseur/demandes', label: 'Demandes reçues' },
    { to: '/fournisseur/produits', label: 'Mes produits' },
    { to: '/chatbot', label: 'Assistant' },
  ],
}

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const links = NAV_BY_ROLE[user?.role] || []

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-slate-50 flex">
      <aside className="w-60 bg-slate-900 text-slate-100 flex flex-col shrink-0">
        <div className="p-4 border-b border-slate-700">
          <h1 className="text-lg font-bold">Gestion Stock</h1>
          <p className="text-xs text-slate-400 mt-1">
            {user?.nom} — {user?.role}
          </p>
        </div>
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {links.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              className={({ isActive }) =>
                `block px-3 py-2 rounded text-sm ${isActive ? 'bg-slate-700 text-white' : 'text-slate-300 hover:bg-slate-800'}`
              }
            >
              {l.label}
            </NavLink>
          ))}
        </nav>
        <div className="p-3 border-t border-slate-700">
          <button
            onClick={handleLogout}
            className="w-full text-sm px-3 py-2 rounded bg-slate-800 hover:bg-slate-700 text-slate-200"
          >
            Déconnexion
          </button>
        </div>
      </aside>
      <main className="flex-1 p-6 overflow-auto">
        <Outlet />
      </main>
    </div>
  )
}
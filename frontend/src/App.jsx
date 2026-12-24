import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './contexts/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import Layout from './components/Layout'
import Home from './pages/Home'
import Login from './pages/auth/Login'
import Register from './pages/auth/Register'
import Forbidden from './pages/Forbidden'
import NotFound from './pages/NotFound'
import Chatbot from './pages/Chatbot'
import Dashboard from './pages/Dashboard'

import Catalogue from './pages/client/Catalogue'
import MesCommandes from './pages/client/MesCommandes'

import AdminProduits from './pages/admin/Produits'
import AdminCategories from './pages/admin/Categories'
import AdminMouvements from './pages/admin/Mouvements'
import AdminCommandes from './pages/admin/Commandes'
import AdminDemandesAppro from './pages/admin/DemandesAppro'
import AdminUtilisateurs from './pages/admin/Utilisateurs'

import FournisseurDemandes from './pages/fournisseur/DemandesRecues'
import FournisseurProduits from './pages/fournisseur/MesProduits'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/403" element={<Forbidden />} />

          <Route path="/dashboard" element={<ProtectedRoute><Layout /></ProtectedRoute>}>
            <Route index element={<Dashboard />} />
          </Route>

          <Route path="/client" element={<ProtectedRoute roles={['CLIENT']}><Layout /></ProtectedRoute>}>
            <Route index element={<Navigate to="/client/catalogue" replace />} />
            <Route path="catalogue" element={<Catalogue />} />
            <Route path="commandes" element={<MesCommandes />} />
          </Route>

          <Route path="/admin" element={<ProtectedRoute roles={['ADMIN']}><Layout /></ProtectedRoute>}>
            <Route index element={<Navigate to="/admin/produits" replace />} />
            <Route path="produits" element={<AdminProduits />} />
            <Route path="categories" element={<AdminCategories />} />
            <Route path="mouvements" element={<AdminMouvements />} />
            <Route path="commandes" element={<AdminCommandes />} />
            <Route path="demandes-appro" element={<AdminDemandesAppro />} />
            <Route path="utilisateurs" element={<AdminUtilisateurs />} />
          </Route>

          <Route path="/fournisseur" element={<ProtectedRoute roles={['FOURNISSEUR']}><Layout /></ProtectedRoute>}>
            <Route index element={<Navigate to="/fournisseur/demandes" replace />} />
            <Route path="demandes" element={<FournisseurDemandes />} />
            <Route path="produits" element={<FournisseurProduits />} />
          </Route>

          <Route path="/chatbot" element={<ProtectedRoute><Layout /></ProtectedRoute>}>
            <Route index element={<Chatbot />} />
          </Route>

          <Route path="*" element={<NotFound />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
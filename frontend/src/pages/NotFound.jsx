import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 p-8">
      <div className="text-center space-y-4">
        <h1 className="text-4xl font-bold text-slate-900">404</h1>
        <p className="text-slate-600">Page introuvable</p>
        <Link to="/" className="text-blue-600 underline">Retour à l'accueil</Link>
      </div>
    </div>
  )
}

import { useEffect, useState } from 'react'

function App() {
  const [apiStatus, setApiStatus] = useState('...')
  const apiUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

  useEffect(() => {
    fetch(`${apiUrl}/health`)
      .then((res) => res.json())
      .then((data) => setApiStatus(data.status))
      .catch(() => setApiStatus('error'))
  }, [apiUrl])

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-8">
      <div className="max-w-2xl w-full bg-white rounded-lg shadow p-8">
        <h1 className="text-3xl font-bold text-slate-900">
          Gestion de Stock
        </h1>
        <p className="text-slate-600 mt-2">
          Application web de gestion de stock avec chatbot IA
        </p>
        <p className="text-sm text-slate-500 mt-4">
          Mohamed Hajjaj - Encadre par Bazza Houssam - EMSI Tangier 2026-2027
        </p>
        <div className="mt-6 p-4 bg-emerald-50 border border-emerald-200 rounded">
          <p className="text-sm text-emerald-800">
            Statut API : <span className="font-mono font-bold">{apiStatus}</span>
          </p>
        </div>
      </div>
    </div>
  )
}

export default App

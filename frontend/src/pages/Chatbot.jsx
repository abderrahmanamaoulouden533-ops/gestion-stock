import { useState, useRef, useEffect } from 'react'
import { api } from '../api/client'
import { useAuth } from '../contexts/AuthContext'

const WELCOME_SUGGESTIONS = [
  {
    icon: 'alert',
    title: 'Alertes de rupture',
    prompt: 'Quelles sont les alertes de rupture ?',
  },
  {
    icon: 'box',
    title: 'État du stock',
    prompt: 'Stock de INFO-001',
  },
  {
    icon: 'chart',
    title: 'Valeur du stock',
    prompt: 'Valeur totale du stock',
  },
  {
    icon: 'order',
    title: 'Statut commande',
    prompt: 'Statut de la commande CMD-2026-00001',
  },
]

function Icon({ name, className = 'w-4 h-4' }) {
  const common = {
    className,
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: 1.8,
    strokeLinecap: 'round',
    strokeLinejoin: 'round',
    viewBox: '0 0 24 24',
  }
  if (name === 'alert')
    return (
      <svg {...common}>
        <path d="M12 9v4m0 4h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z" />
      </svg>
    )
  if (name === 'box')
    return (
      <svg {...common}>
        <path d="M21 8V6a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 6v12a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 18V8Z" />
        <path d="M3.3 7 12 12l8.7-5M12 22V12" />
      </svg>
    )
  if (name === 'chart')
    return (
      <svg {...common}>
        <path d="M3 3v18h18" />
        <path d="m19 9-5 5-4-4-3 3" />
      </svg>
    )
  if (name === 'order')
    return (
      <svg {...common}>
        <path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2" />
        <rect x="9" y="3" width="6" height="4" rx="1" />
        <path d="M9 12h6M9 16h4" />
      </svg>
    )
  if (name === 'send')
    return (
      <svg {...common}>
        <path d="m22 2-7 20-4-9-9-4Z" />
        <path d="M22 2 11 13" />
      </svg>
    )
  if (name === 'bot')
    return (
      <svg {...common}>
        <rect x="4" y="8" width="16" height="12" rx="3" />
        <path d="M12 8V4M8 4h8" />
        <circle cx="9" cy="14" r="1" fill="currentColor" stroke="none" />
        <circle cx="15" cy="14" r="1" fill="currentColor" stroke="none" />
        <path d="M9 17h6" />
      </svg>
    )
  if (name === 'trash')
    return (
      <svg {...common}>
        <path d="M3 6h18M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2m3 0v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6" />
        <path d="M10 11v6M14 11v6" />
      </svg>
    )
  if (name === 'lock')
    return (
      <svg {...common}>
        <rect x="4" y="11" width="16" height="10" rx="2" />
        <path d="M8 11V7a4 4 0 0 1 8 0v4" />
      </svg>
    )
  if (name === 'user')
    return (
      <svg {...common}>
        <circle cx="12" cy="8" r="4" />
        <path d="M4 21a8 8 0 0 1 16 0" />
      </svg>
    )
  return null
}

const TOOL_LABELS = {
  liste_alertes_rupture: 'Alertes de rupture',
  etat_stock: 'État du stock',
  valeur_totale_stock: 'Valeur du stock',
  statut_commande: 'Statut commande',
  liste_commandes: 'Liste commandes',
  liste_demandes_appro: 'Demandes appro',
  derniers_mouvements: 'Derniers mouvements',
  rechercher_produits: 'Recherche produits',
}

function nowTime() {
  return new Intl.DateTimeFormat('fr-MA', {
    hour: '2-digit',
    minute: '2-digit',
    timeZone: 'Africa/Casablanca',
  }).format(new Date())
}

export default function Chatbot() {
  const { user } = useAuth()
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        "Bonjour ! Je suis l'assistant IA de gestion de stock. Posez-moi une question sur les produits, le stock, les commandes ou les approvisionnements.",
      time: nowTime(),
      welcome: true,
    },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const endRef = useRef(null)

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const reset = () => {
    setMessages([
      {
        role: 'assistant',
        content:
          "Bonjour ! Je suis l'assistant IA de gestion de stock. Posez-moi une question sur les produits, le stock, les commandes ou les approvisionnements.",
        time: nowTime(),
        welcome: true,
      },
    ])
    setInput('')
  }

  const envoyer = async (texte) => {
    const msg = (texte ?? input).trim()
    if (!msg || loading) return
    setInput('')
    setMessages((prev) => [
      ...prev,
      { role: 'user', content: msg, time: nowTime() },
    ])
    setLoading(true)
    try {
      const res = await api.post('/chat', { message: msg })
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: res.reponse,
          time: nowTime(),
          outils: res.outils_utilises || [],
          mode: res.mode,
        },
      ])
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: `Impossible de joindre l'assistant : ${e.message}`,
          time: nowTime(),
          error: true,
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  const showWelcomeCards = messages.length === 1 && !loading

  return (
    <div className="max-w-5xl mx-auto flex flex-col h-[calc(100vh-3rem)] bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      {/* Header */}
      <header className="px-5 py-4 border-b border-slate-200 bg-gradient-to-r from-slate-900 to-slate-800 text-white flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-white/10 border border-white/20 flex items-center justify-center">
            <Icon name="bot" className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-base font-semibold leading-tight">Assistant Stock IA</h1>
            <div className="flex items-center gap-2 text-xs text-slate-300 mt-0.5">
              <span className="inline-flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                En ligne
              </span>
              <span className="text-slate-500">•</span>
              <span className="inline-flex items-center gap-1">
                <Icon name="lock" className="w-3 h-3" />
                Lecture seule (CDC 4.5)
              </span>
              {user?.role && (
                <>
                  <span className="text-slate-500">•</span>
                  <span className="px-1.5 py-0.5 rounded bg-white/10 text-[10px] uppercase tracking-wide">
                    {user.role}
                  </span>
                </>
              )}
            </div>
          </div>
        </div>
        <button
          onClick={reset}
          title="Nouvelle conversation"
          className="inline-flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-md bg-white/10 hover:bg-white/20 border border-white/15 transition"
        >
          <Icon name="trash" className="w-3.5 h-3.5" />
          Nouvelle conversation
        </button>
      </header>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-5 py-6 space-y-5 bg-slate-50/60">
        {messages.map((m, i) => (
          <div
            key={i}
            className={`flex gap-3 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            {m.role === 'assistant' && (
              <div className="w-8 h-8 shrink-0 rounded-full bg-slate-900 text-white flex items-center justify-center shadow-sm">
                <Icon name="bot" className="w-4 h-4" />
              </div>
            )}

            <div className={`max-w-[78%] flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}>
              <div
                className={`px-4 py-3 text-sm whitespace-pre-wrap leading-relaxed rounded-2xl shadow-sm ${
                  m.role === 'user'
                    ? 'bg-slate-900 text-white rounded-tr-sm'
                    : m.error
                      ? 'bg-red-50 text-red-800 border border-red-200 rounded-tl-sm'
                      : 'bg-white text-slate-800 border border-slate-200 rounded-tl-sm'
                }`}
              >
                {m.content}
              </div>

              <div className="flex items-center gap-2 mt-1.5 px-1">
                <span className="text-[10px] text-slate-400">{m.time}</span>
                {m.outils && m.outils.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {[...new Set(m.outils)].map((o) => (
                      <span
                        key={o}
                        className="text-[10px] px-1.5 py-0.5 rounded-full bg-slate-100 border border-slate-200 text-slate-600"
                      >
                        {TOOL_LABELS[o] || o}
                      </span>
                    ))}
                    {m.mode === 'fallback' && (
                      <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-amber-50 border border-amber-200 text-amber-700">
                        mode local
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>

            {m.role === 'user' && (
              <div className="w-8 h-8 shrink-0 rounded-full bg-slate-200 text-slate-700 flex items-center justify-center shadow-sm">
                <Icon name="user" className="w-4 h-4" />
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="flex gap-3 justify-start">
            <div className="w-8 h-8 shrink-0 rounded-full bg-slate-900 text-white flex items-center justify-center shadow-sm">
              <Icon name="bot" className="w-4 h-4" />
            </div>
            <div className="px-4 py-3 bg-white border border-slate-200 rounded-2xl rounded-tl-sm shadow-sm flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-slate-400 animate-bounce [animation-delay:-0.3s]" />
              <span className="w-1.5 h-1.5 rounded-full bg-slate-400 animate-bounce [animation-delay:-0.15s]" />
              <span className="w-1.5 h-1.5 rounded-full bg-slate-400 animate-bounce" />
            </div>
          </div>
        )}

        {/* Welcome suggestion cards */}
        {showWelcomeCards && (
          <div className="pt-2">
            <p className="text-xs uppercase tracking-wide text-slate-400 mb-2 px-1">
              Questions fréquentes
            </p>
            <div className="grid sm:grid-cols-2 gap-2.5">
              {WELCOME_SUGGESTIONS.map((s) => (
                <button
                  key={s.prompt}
                  onClick={() => envoyer(s.prompt)}
                  className="text-left p-3.5 rounded-xl bg-white border border-slate-200 hover:border-slate-900 hover:shadow-sm transition group"
                >
                  <div className="flex items-center gap-2 text-slate-900 font-medium text-sm">
                    <span className="w-7 h-7 rounded-lg bg-slate-100 group-hover:bg-slate-900 group-hover:text-white flex items-center justify-center transition">
                      <Icon name={s.icon} className="w-3.5 h-3.5" />
                    </span>
                    {s.title}
                  </div>
                  <p className="text-xs text-slate-500 mt-1.5 pl-9">{s.prompt}</p>
                </button>
              ))}
            </div>
          </div>
        )}

        <div ref={endRef} />
      </div>

      {/* Input */}
      <form
        onSubmit={(e) => {
          e.preventDefault()
          envoyer()
        }}
        className="px-5 py-4 border-t border-slate-200 bg-white flex items-center gap-2.5"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Posez une question (ex : alertes de rupture, stock de INFO-001...)"
          className="flex-1 px-4 py-2.5 text-sm bg-slate-50 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-slate-900 focus:border-transparent"
          disabled={loading}
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="inline-flex items-center gap-2 px-4 py-2.5 bg-slate-900 text-white text-sm font-medium rounded-lg hover:bg-slate-800 disabled:opacity-40 disabled:cursor-not-allowed transition"
        >
          <Icon name="send" className="w-4 h-4" />
          Envoyer
        </button>
      </form>
    </div>
  )
}
import json
import re
import urllib.error
import urllib.request
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app.config import settings
from app.enums import RoleUtilisateur, StatutCommande, StatutDemandeAppro
from app.models import (
    Commande,
    DemandeAppro,
    FournisseurProduit,
    Mouvement,
    Produit,
    Utilisateur,
)


def _to_float(v):
    if isinstance(v, Decimal):
        return float(v)
    return v


# ==============================================================================
# OUTILS LECTURE SEULE (SELECT uniquement - conformite CDC 4.5 / H-07)
# ==============================================================================

def tool_rechercher_produits(db: Session, user: Utilisateur, requete: str) -> dict:
    q = (requete or "").strip().lower()
    produits = (
        db.query(Produit)
        .filter(Produit.supprime == False)  # noqa: E712
        .order_by(Produit.reference)
        .all()
    )
    if q:
        produits = [
            p
            for p in produits
            if q in (p.reference or "").lower()
            or q in (p.designation or "").lower()
        ]
    items = []
    for p in produits[:15]:
        item = {
            "reference": p.reference,
            "designation": p.designation,
            "prix_vente_mad": float(p.prix_vente),
            "disponible": p.quantite_stock > 0,
        }
        if user.role in (RoleUtilisateur.ADMIN, RoleUtilisateur.FOURNISSEUR):
            item["quantite_stock"] = p.quantite_stock
            item["seuil_min"] = p.seuil_min
            item["en_alerte"] = p.quantite_stock <= p.seuil_min
        items.append(item)
    return {"count": len(produits), "produits": items}


def tool_etat_stock(db: Session, user: Utilisateur, reference: str) -> dict:
    ref = (reference or "").strip().lower()
    if not ref:
        return {"erreur": "Reference manquante"}
    produit = (
        db.query(Produit)
        .filter(Produit.supprime == False, Produit.reference.ilike(ref))  # noqa: E712
        .first()
    )
    if not produit:
        produit = (
            db.query(Produit)
            .filter(Produit.supprime == False, Produit.reference.ilike(f"%{ref}%"))  # noqa: E712
            .first()
        )
    if not produit:
        return {"erreur": f"Produit '{reference}' introuvable"}
    res = {
        "reference": produit.reference,
        "designation": produit.designation,
        "prix_vente_mad": float(produit.prix_vente),
        "disponible": produit.quantite_stock > 0,
    }
    if user.role == RoleUtilisateur.CLIENT:
        res["message"] = (
            "En stock" if produit.quantite_stock > 0 else "En rupture de stock"
        )
    else:
        res["quantite_stock"] = produit.quantite_stock
        res["seuil_min"] = produit.seuil_min
        res["en_alerte"] = produit.quantite_stock <= produit.seuil_min
    return res


def tool_liste_alertes_rupture(db: Session, user: Utilisateur) -> dict:
    if user.role == RoleUtilisateur.CLIENT:
        return {"erreur": "Acces non autorise pour le role CLIENT"}
    query = db.query(Produit).filter(Produit.supprime == False)  # noqa: E712
    if user.role == RoleUtilisateur.FOURNISSEUR:
        prod_ids = [
            fp.produit_id
            for fp in db.query(FournisseurProduit)
            .filter(FournisseurProduit.fournisseur_id == user.id)
            .all()
        ]
        if not prod_ids:
            return {"count": 0, "alertes": []}
        query = query.filter(Produit.id.in_(prod_ids))
    produits = query.all()
    alertes = [
        {
            "reference": p.reference,
            "designation": p.designation,
            "quantite_stock": p.quantite_stock,
            "seuil_min": p.seuil_min,
        }
        for p in produits
        if p.quantite_stock <= p.seuil_min
    ]
    return {"count": len(alertes), "alertes": alertes}


def tool_valeur_totale_stock(db: Session, user: Utilisateur) -> dict:
    if user.role != RoleUtilisateur.ADMIN:
        return {"erreur": "Reserve a l'administrateur"}
    produits = db.query(Produit).filter(Produit.supprime == False).all()  # noqa: E712
    total = sum(float(p.prix_vente) * p.quantite_stock for p in produits)
    return {
        "nombre_produits": len(produits),
        "valeur_totale_mad": round(total, 2),
    }


def tool_statut_commande(db: Session, user: Utilisateur, numero: str) -> dict:
    num = (numero or "").strip()
    if not num:
        return {"erreur": "Numero de commande manquant"}
    cmd = db.query(Commande).filter(Commande.numero.ilike(num)).first()
    if not cmd:
        cmd = db.query(Commande).filter(Commande.numero.ilike(f"%{num}%")).first()
    if not cmd:
        return {"erreur": f"Commande '{numero}' introuvable"}
    if user.role == RoleUtilisateur.CLIENT and cmd.client_id != user.id:
        return {"erreur": "Acces refuse a cette commande"}
    if user.role == RoleUtilisateur.FOURNISSEUR:
        return {"erreur": "Acces refuse pour un fournisseur"}
    return {
        "numero": cmd.numero,
        "statut": cmd.statut.value if hasattr(cmd.statut, "value") else str(cmd.statut),
        "total_mad": round(
            sum(
                float(l.prix_unitaire) * l.quantite
                for l in (cmd.lignes or [])
            ),
            2,
        ),
        "cree_le": cmd.cree_le.isoformat() if cmd.cree_le else None,
    }


def tool_liste_commandes(
    db: Session, user: Utilisateur, statut: str | None = None
) -> dict:
    if user.role == RoleUtilisateur.FOURNISSEUR:
        return {"erreur": "Acces refuse pour un fournisseur"}
    q = db.query(Commande)
    if user.role == RoleUtilisateur.CLIENT:
        q = q.filter(Commande.client_id == user.id)
    if statut:
        try:
            st = StatutCommande(statut.upper())
            q = q.filter(Commande.statut == st)
        except ValueError:
            return {"erreur": f"Statut invalide: {statut}"}
    commandes = q.order_by(Commande.cree_le.desc()).limit(15).all()
    return {
        "count": len(commandes),
        "commandes": [
            {
                "numero": c.numero,
                "statut": c.statut.value if hasattr(c.statut, "value") else str(c.statut),
                "total_mad": round(
                    sum(float(l.prix_unitaire) * l.quantite for l in (c.lignes or [])),
                    2,
                ),
            }
            for c in commandes
        ],
    }


def tool_liste_demandes_appro(
    db: Session, user: Utilisateur, statut: str | None = None
) -> dict:
    if user.role == RoleUtilisateur.CLIENT:
        return {"erreur": "Acces refuse pour un client"}
    q = db.query(DemandeAppro)
    if user.role == RoleUtilisateur.FOURNISSEUR:
        q = q.filter(DemandeAppro.fournisseur_id == user.id)
    if statut:
        try:
            st = StatutDemandeAppro(statut.upper())
            q = q.filter(DemandeAppro.statut == st)
        except ValueError:
            return {"erreur": f"Statut invalide: {statut}"}
    demandes = q.order_by(DemandeAppro.cree_le.desc()).limit(15).all()
    return {
        "count": len(demandes),
        "demandes": [
            {
                "numero": d.numero,
                "statut": d.statut.value if hasattr(d.statut, "value") else str(d.statut),
                "delai_propose": d.delai_propose,
                "prix_propose": _to_float(d.prix_propose),
            }
            for d in demandes
        ],
    }


def tool_derniers_mouvements(
    db: Session, user: Utilisateur, limit: int = 10
) -> dict:
    if user.role != RoleUtilisateur.ADMIN:
        return {"erreur": "Reserve a l'administrateur"}
    mvts = (
        db.query(Mouvement)
        .order_by(Mouvement.cree_le.desc())
        .limit(min(max(int(limit or 10), 1), 20))
        .all()
    )
    return {
        "count": len(mvts),
        "mouvements": [
            {
                "produit_id": m.produit_id,
                "type": m.type.value if hasattr(m.type, "value") else str(m.type),
                "quantite": m.quantite,
                "delta": m.delta,
                "motif": m.motif,
                "cree_le": m.cree_le.isoformat() if m.cree_le else None,
            }
            for m in mvts
        ],
    }


# ==============================================================================
# DEFINITIONS DES OUTILS POUR OPENAI (function calling)
# ==============================================================================

TOOLS_OPENAI = [
    {
        "type": "function",
        "function": {
            "name": "rechercher_produits",
            "description": "Rechercher des produits par reference ou designation dans le catalogue.",
            "parameters": {
                "type": "object",
                "properties": {
                    "requete": {
                        "type": "string",
                        "description": "Texte a chercher (reference ou designation)",
                    }
                },
                "required": ["requete"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "etat_stock",
            "description": "Consulter l'etat du stock d'un produit a partir de sa reference exacte.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reference": {"type": "string", "description": "Reference du produit (ex: INFO-001)"}
                },
                "required": ["reference"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "liste_alertes_rupture",
            "description": "Lister les produits en alerte de rupture (stock <= seuil_min).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "valeur_totale_stock",
            "description": "Calculer la valeur totale du stock en MAD. Reserve aux administrateurs.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "statut_commande",
            "description": "Consulter le statut d'une commande par son numero (ex: CMD-2026-00001).",
            "parameters": {
                "type": "object",
                "properties": {
                    "numero": {"type": "string", "description": "Numero de la commande"}
                },
                "required": ["numero"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "liste_commandes",
            "description": "Lister les commandes (filtrees par role : client = ses commandes, admin = toutes).",
            "parameters": {
                "type": "object",
                "properties": {
                    "statut": {
                        "type": "string",
                        "enum": ["EN_ATTENTE", "VALIDEE", "REFUSEE", "ANNULEE"],
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "liste_demandes_appro",
            "description": "Lister les demandes d'approvisionnement (fournisseur = les siennes, admin = toutes).",
            "parameters": {
                "type": "object",
                "properties": {
                    "statut": {
                        "type": "string",
                        "enum": ["ENVOYEE", "ACCEPTEE", "REFUSEE", "EXPEDIEE", "RECUE"],
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "derniers_mouvements",
            "description": "Lister les derniers mouvements de stock. Reserve aux administrateurs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "description": "Nombre max de mouvements (1-20)"}
                },
            },
        },
    },
]

DISPATCH = {
    "rechercher_produits": tool_rechercher_produits,
    "etat_stock": tool_etat_stock,
    "liste_alertes_rupture": tool_liste_alertes_rupture,
    "valeur_totale_stock": tool_valeur_totale_stock,
    "statut_commande": tool_statut_commande,
    "liste_commandes": tool_liste_commandes,
    "liste_demandes_appro": tool_liste_demandes_appro,
    "derniers_mouvements": tool_derniers_mouvements,
}


def execute_tool(db: Session, user: Utilisateur, name: str, args: dict) -> dict:
    fn = DISPATCH.get(name)
    if not fn:
        return {"erreur": f"Outil inconnu: {name}"}
    try:
        return fn(db, user, **(args or {}))
    except TypeError as e:
        return {"erreur": f"Arguments invalides pour {name}: {e}"}
    except Exception as e:
        return {"erreur": f"Erreur execution {name}: {e}"}


# ==============================================================================
# APPEL OPENAI (via urllib - aucune dependance externe requise)
# ==============================================================================

def _openai_chat(messages: list[dict], tools: list[dict]) -> dict:
    url = "https://api.openai.com/v1/chat/completions"
    payload = {
        "model": settings.llm_model,
        "messages": messages,
        "max_tokens": settings.llm_max_tokens,
    }
    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {settings.llm_api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


# ==============================================================================
# MODE DEGRADE (si LLM_API_KEY vide) : analyse d'intention en francais
# ==============================================================================

def _try_simple_math(message: str) -> str | None:
    m = message.lower().strip()
    # "calculer de 1 a 10" / "somme de 1 a 10"
    r = re.search(r"de\s+(\d+)\s+(?:a|à)\s+(\d+)", m)
    if r:
        a, b = int(r.group(1)), int(r.group(2))
        if a > b:
            a, b = b, a
        if b - a <= 1000:
            total = sum(range(a, b + 1))
            return f"La somme des entiers de {a} à {b} est : {total}."
    # expression simple: 1+2, 3*4, 10/2, 5-1
    if re.fullmatch(r"[\d\s\+\-\*/\.\(\),]+", m) and any(op in m for op in "+-*/"):
        try:
            val = eval(m, {"__builtins__": {}}, {})  # noqa: S307 (chiffres + operateurs uniquement)
            return f"Résultat : {val}"
        except Exception:
            return None
    return None


def _fallback_answer(db: Session, user: Utilisateur, message: str) -> tuple[str, list[str]]:
    m = message.lower().strip()
    outils = []

    # Calcul simple
    math_rep = _try_simple_math(message)
    if math_rep:
        return math_rep, outils

    ref_match = re.search(r"\b([a-z]{2,6}-\d{2,})\b", message, re.IGNORECASE)
    cmd_match = re.search(r"\b((?:cmd|commande)[-a-z0-9]*)\b", m, re.IGNORECASE)

    if "rupture" in m or "alerte" in m:
        outils.append("liste_alertes_rupture")
        res = tool_liste_alertes_rupture(db, user)
        if "erreur" in res:
            return res["erreur"], outils
        if res["count"] == 0:
            return "Aucune alerte de rupture actuellement.", outils
        lignes = [
            f"• {a['reference']} — {a['designation']} (stock {a['quantite_stock']} / seuil {a['seuil_min']})"
            for a in res["alertes"]
        ]
        return "Produits en alerte de rupture :\n" + "\n".join(lignes), outils

    if "valeur" in m and "stock" in m:
        outils.append("valeur_totale_stock")
        res = tool_valeur_totale_stock(db, user)
        if "erreur" in res:
            return res["erreur"], outils
        return (
            f"Valeur totale du stock : {res['valeur_totale_mad']:,.2f} MAD sur {res['nombre_produits']} produits actifs.".replace(",", " "),
            outils,
        )

    if "mouvement" in m:
        outils.append("derniers_mouvements")
        res = tool_derniers_mouvements(db, user, limit=10)
        if "erreur" in res:
            return res["erreur"], outils
        lignes = [
            f"• {x['type']} {x['delta']:+d} (produit #{x['produit_id']}) {x['motif'] or ''}".strip()
            for x in res["mouvements"]
        ]
        return "Derniers mouvements :\n" + "\n".join(lignes), outils

    if "commande" in m:
        if cmd_match:
            raw = cmd_match.group(1).upper()
            # extraire CMD-... si present dans le message
            full_match = re.search(r"(CMD[-A-Z0-9]+)", message, re.IGNORECASE)
            numero = full_match.group(1).upper() if full_match else raw
            outils.append("statut_commande")
            res = tool_statut_commande(db, user, numero)
            if "erreur" in res:
                return res["erreur"], outils
            return (
                f"Commande {res['numero']} — statut : {res['statut']}, total : {res['total_mad']:.2f} MAD.",
                outils,
            )
        outils.append("liste_commandes")
        res = tool_liste_commandes(db, user)
        if "erreur" in res:
            return res["erreur"], outils
        if res["count"] == 0:
            return "Aucune commande trouvée.", outils
        lignes = [f"• {c['numero']} — {c['statut']} — {c['total_mad']:.2f} MAD" for c in res["commandes"]]
        return "Commandes récentes :\n" + "\n".join(lignes), outils

    if "appro" in m or "fournisseur" in m:
        outils.append("liste_demandes_appro")
        res = tool_liste_demandes_appro(db, user)
        if "erreur" in res:
            return res["erreur"], outils
        if res["count"] == 0:
            return "Aucune demande d'approvisionnement.", outils
        lignes = [f"• {d['numero']} — {d['statut']}" for d in res["demandes"]]
        return "Demandes d'approvisionnement :\n" + "\n".join(lignes), outils

    if ref_match:
        ref = ref_match.group(1).upper()
        outils.append("etat_stock")
        res = tool_etat_stock(db, user, ref)
        if "erreur" in res:
            return res["erreur"], outils
        if "quantite_stock" in res:
            return (
                f"{res['reference']} — {res['designation']} : stock {res['quantite_stock']} "
                f"(seuil {res['seuil_min']}). Prix : {res['prix_vente_mad']:,.2f} MAD.".replace(",", " "),
                outils,
            )
        return f"{res['reference']} — {res['designation']} : {res['message']}. Prix : {res['prix_vente_mad']:,.2f} MAD.".replace(",", " "), outils

    if "produit" in m or "catalogue" in m or "stock" in m:
        outils.append("rechercher_produits")
        q = message
        res = tool_rechercher_produits(db, user, q)
        if res["count"] == 0:
            return "Aucun produit ne correspond à votre recherche.", outils
        lignes = [f"• {p['reference']} — {p['designation']} ({p['prix_vente_mad']:,.2f} MAD)".replace(",", " ") for p in res["produits"][:10]]
        return "Produits trouvés :\n" + "\n".join(lignes), outils

    return (
        "Je suis un assistant en LECTURE SEULE sur la base de stock. "
        "Je peux répondre sur : les alertes de rupture, l'état d'un produit (ex: INFO-001), "
        "la valeur totale du stock (admin), les commandes (CMD-...), les approvisionnements, "
        "et les derniers mouvements (admin).",
        outils,
    )


# ==============================================================================
# POINT D'ENTREE DU CHAT
# ==============================================================================

def repondre_chat(db: Session, user: Utilisateur, message: str) -> dict:
    if not settings.llm_api_key or not settings.llm_api_key.strip():
        rep, outils = _fallback_answer(db, user, message)
        return {"reponse": rep, "outils_utilises": outils, "mode": "fallback"}

    system_prompt = (
        "Tu es l'assistant IA de l'application de gestion de stock (EMSI Tangier). "
        "Tu reponds en francais, de maniere concise et factuelle. "
        f"L'utilisateur courant a le role {user.role.value}. "
        "Tu es STRICTEMENT en LECTURE SEULE : tu ne peux jamais modifier le stock, "
        "les commandes ou les utilisateurs. Utilise uniquement les outils fournis pour "
        "obtenir des donnees reelles. N'invente jamais de chiffre. Si un outil renvoie "
        "une erreur ou aucune donnee, dis-le clairement."
    )
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": message},
    ]
    outils_utilises: list[str] = []

    try:
        for _ in range(3):
            data = _openai_chat(messages, TOOLS_OPENAI)
            choice = data["choices"][0]["message"]
            tool_calls = choice.get("tool_calls") or []
            if not tool_calls:
                return {
                    "reponse": choice.get("content") or "Je n'ai pas de reponse.",
                    "outils_utilises": outils_utilises,
                    "mode": "llm",
                }
            messages.append(choice)
            for tc in tool_calls:
                name = tc["function"]["name"]
                try:
                    args = json.loads(tc["function"].get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                res = execute_tool(db, user, name, args)
                outils_utilises.append(name)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "name": name,
                        "content": json.dumps(res, ensure_ascii=False, default=str),
                    }
                )
        return {
            "reponse": "Je n'ai pas pu finaliser la reponse (trop d'appels d'outils).",
            "outils_utilises": outils_utilises,
            "mode": "llm",
        }
    except urllib.error.HTTPError as e:
        rep, outils = _fallback_answer(db, user, message)
        return {
            "reponse": f"[Mode degrade - erreur API LLM {e.code}] {rep}",
            "outils_utilises": outils,
            "mode": "fallback",
        }
    except Exception as e:
        rep, outils = _fallback_answer(db, user, message)
        return {
            "reponse": f"[Mode degrade - {type(e).__name__}] {rep}",
            "outils_utilises": outils,
            "mode": "fallback",
        }
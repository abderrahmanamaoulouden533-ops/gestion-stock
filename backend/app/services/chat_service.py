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

try:
    from app.models import LigneCommande
except Exception:
    try:
        from app.models.commande import LigneCommande
    except Exception:
        LigneCommande = None


HORS_CONTEXTE_MSG = (
    "Je suis un assistant dedie exclusivement a la gestion de stock "
    "(produits, stock, alertes de rupture, commandes, approvisionnements, mouvements). "
    "Je ne peux pas repondre a cette demande, car elle sort du perimetre de l'application. "
    "Essayez par exemple : « quelles sont les alertes de rupture ? », « stock de INFO-001 », "
    "« liste commandes », « valeur totale du stock » (admin), ou « liste demandes appro »."
)

AIDE_MSG = (
    "Je peux vous aider sur le perimetre de l'application de gestion de stock :\n"
    "• Alertes de rupture : « quelles sont les alertes de rupture ? »\n"
    "• Etat d'un produit : « stock de INFO-001 »\n"
    "• Recherche produit : « produits souris » ou « liste les produits »\n"
    "• Commandes : « liste commandes », « commandes en attente », « statut de la commande CMD-2026-00001 »\n"
    "• Approvisionnements : « liste demandes appro », « demandes appro expediees »\n"
    "• Valeur du stock (admin) : « valeur totale du stock »\n"
    "• Derniers mouvements (admin) : « derniers mouvements »\n"
    "Je suis en LECTURE SEULE : je ne modifie aucune donnee."
)


def _to_float(v):
    if isinstance(v, Decimal):
        return float(v)
    return v


def _commande_total_mad(db: Session, cmd: Commande) -> float:
    lignes = None
    for attr in ("lignes", "lignes_commande", "ligne_commande", "lignes_commandes"):
        if hasattr(cmd, attr):
            lignes = getattr(cmd, attr)
            break
    if lignes is None and LigneCommande is not None:
        try:
            lignes = (
                db.query(LigneCommande)
                .filter(LigneCommande.commande_id == cmd.id)
                .all()
            )
        except Exception:
            lignes = []
    total = 0.0
    for l in lignes or []:
        pu = getattr(l, "prix_unitaire", 0) or 0
        qte = getattr(l, "quantite", 0) or 0
        total += float(pu) * int(qte)
    return round(total, 2)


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
        "total_mad": _commande_total_mad(db, cmd),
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
                "total_mad": _commande_total_mad(db, c),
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
    try:
        lim = int(limit or 10)
    except Exception:
        lim = 10
    lim = min(max(lim, 1), 20)
    mvts = (
        db.query(Mouvement)
        .order_by(Mouvement.cree_le.desc())
        .limit(lim)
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

def _detect_statut_commande(m: str) -> str | None:
    if "attente" in m:
        return "EN_ATTENTE"
    if "valid" in m:
        return "VALIDEE"
    if "refus" in m:
        return "REFUSEE"
    if "annul" in m:
        return "ANNULEE"
    return None


def _detect_statut_appro(m: str) -> str | None:
    if "envoy" in m:
        return "ENVOYEE"
    if "accept" in m:
        return "ACCEPTEE"
    if "refus" in m:
        return "REFUSEE"
    if "expedi" in m:
        return "EXPEDIEE"
    if "recu" in m or "reçu" in m or "recue" in m or "reçue" in m:
        return "RECUE"
    return None


DOMAIN_KEYWORDS = (
    "produit", "produits", "catalogue", "stock", "stocks", "rupture", "alerte",
    "alertes", "seuil", "valeur", "commande", "commandes", "cmd", "appro",
    "approvisionnement", "approvisionnements", "fournisseur", "fournisseurs",
    "mouvement", "mouvements", "entree", "entrée", "sortie", "ajustement",
    "reference", "référence", "inventaire", "quantite", "quantité", "prix",
    "disponible", "disponibilite", "disponibilité", "livraison",
)

GREETINGS = ("bonjour", "salut", "hello", "bonsoir", "coucou", "hi")
HELP_WORDS = ("aide", "aidez", "help", "que peux", "que sais", "capacite", "capacités", "comment ca marche", "mode d'emploi")


def _is_greeting(m: str) -> bool:
    return any(m == g or m.startswith(g + " ") or m.startswith(g + ",") or m.startswith(g + "!") for g in GREETINGS)


def _is_help(m: str) -> bool:
    return any(w in m for w in HELP_WORDS)


def _in_domain(m: str, message: str) -> bool:
    if any(k in m for k in DOMAIN_KEYWORDS):
        return True
    if re.search(r"\b[a-z]{2,6}-\d{2,}\b", message, re.IGNORECASE):
        return True
    if re.search(r"\bcmd[-a-z0-9]*\d", message, re.IGNORECASE):
        return True
    if re.search(r"\bapp[-a-z0-9]*\d", message, re.IGNORECASE):
        return True
    return False


def _fallback_answer(db: Session, user: Utilisateur, message: str) -> tuple[str, list[str]]:
    m = message.lower().strip()
    outils = []

    # Salutations et aide (autorisees mais cadrees sur le projet)
    if _is_greeting(m) and len(m) <= 25:
        return (
            "Bonjour ! Je suis l'assistant IA de gestion de stock (lecture seule). "
            "Posez-moi une question sur les produits, le stock, les commandes ou les approvisionnements."
        ), outils
    if _is_help(m):
        return AIDE_MSG, outils

    # Garde-fou de perimetre : hors contexte projet -> refus explicite
    if not _in_domain(m, message):
        return HORS_CONTEXTE_MSG, outils

    ref_match = re.search(r"\b([a-z]{2,6}-\d{2,})\b", message, re.IGNORECASE)
    specific_cmd = re.search(r"\b(CMD[-A-Z0-9]*\d[-A-Z0-9]*)\b", message, re.IGNORECASE)
    if not specific_cmd:
        specific_cmd = re.search(r"\bcommande\s*#?\s*(\d+)\b", m, re.IGNORECASE)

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
        if res["count"] == 0:
            return "Aucun mouvement enregistre.", outils
        lignes = [
            f"• {x['type']} {x['delta']:+d} (produit #{x['produit_id']}) {x['motif'] or ''}".strip()
            for x in res["mouvements"]
        ]
        return "Derniers mouvements :\n" + "\n".join(lignes), outils

    if "commande" in m or re.search(r"\bcmd\b", m):
        if specific_cmd:
            numero = specific_cmd.group(1).upper()
            outils.append("statut_commande")
            res = tool_statut_commande(db, user, numero)
            if "erreur" in res:
                return res["erreur"], outils
            return (
                f"Commande {res['numero']} — statut : {res['statut']} — total : {res['total_mad']:.2f} MAD.".replace(",", " "),
                outils,
            )
        statut = _detect_statut_commande(m)
        outils.append("liste_commandes")
        res = tool_liste_commandes(db, user, statut=statut)
        if "erreur" in res:
            return res["erreur"], outils
        if res["count"] == 0:
            return "Aucune commande trouvee" + (f" avec le statut {statut}." if statut else "."), outils
        lignes = [
            f"• {c['numero']} — {c['statut']} — {c['total_mad']:.2f} MAD".replace(",", " ")
            for c in res["commandes"]
        ]
        titre = f"Commandes ({statut}) :" if statut else "Commandes recentes :"
        return titre + "\n" + "\n".join(lignes), outils

    if "appro" in m or "fournisseur" in m:
        statut = _detect_statut_appro(m)
        outils.append("liste_demandes_appro")
        res = tool_liste_demandes_appro(db, user, statut=statut)
        if "erreur" in res:
            return res["erreur"], outils
        if res["count"] == 0:
            return "Aucune demande d'approvisionnement" + (f" avec le statut {statut}." if statut else "."), outils
        lignes = [f"• {d['numero']} — {d['statut']}" for d in res["demandes"]]
        titre = f"Demandes d'approvisionnement ({statut}) :" if statut else "Demandes d'approvisionnement :"
        return titre + "\n" + "\n".join(lignes), outils

    if ref_match and not ("produit" in m or "liste" in m or "combien" in m):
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
        if "liste" in m or "tous" in m or "combien" in m:
            res = tool_rechercher_produits(db, user, "")
            if res["count"] == 0:
                return "Aucun produit actif.", outils
            lignes = [
                f"• {p['reference']} — {p['designation']} ({p['prix_vente_mad']:,.2f} MAD)".replace(",", " ")
                for p in res["produits"][:10]
            ]
            return f"{res['count']} produit(s) actif(s) (apercu) :\n" + "\n".join(lignes), outils
        q = re.sub(
            r"\b(stock|produit|produits|catalogue|de|du|des|le|la|les|pour|sur|combien)\b",
            " ",
            m,
        ).strip()
        res = tool_rechercher_produits(db, user, q or message)
        if res["count"] == 0:
            return "Aucun produit ne correspond a votre recherche.", outils
        lignes = [
            f"• {p['reference']} — {p['designation']} ({p['prix_vente_mad']:,.2f} MAD)".replace(",", " ")
            for p in res["produits"][:10]
        ]
        return "Produits trouves :\n" + "\n".join(lignes), outils

    return HORS_CONTEXTE_MSG, outils


# ==============================================================================
# POINT D'ENTREE DU CHAT
# ==============================================================================

def repondre_chat(db: Session, user: Utilisateur, message: str) -> dict:
    if not settings.llm_api_key or not settings.llm_api_key.strip():
        try:
            rep, outils = _fallback_answer(db, user, message)
        except Exception as e:
            rep, outils = (f"Erreur interne du mode local : {type(e).__name__} — {e}", [])
        return {"reponse": rep, "outils_utilises": outils, "mode": "fallback"}

    system_prompt = (
        "Tu es l'assistant IA de l'application de gestion de stock (EMSI Tangier). "
        "Tu reponds en francais, de maniere concise et factuelle. "
        f"L'utilisateur courant a le role {user.role.value}. "
        "PERIMETRE STRICT : tu reponds UNIQUEMENT aux questions liees a l'application de gestion de stock "
        "(produits, stock, alertes de rupture, commandes clients, approvisionnements, mouvements, valeur du stock). "
        "Si la demande sort de ce perimetre (mathematiques generales, culture generale, code, etc.), "
        "refuse poliment et rappelle que tu es dedie uniquement a la gestion de stock. "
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
                    "reponse": choice.get("content") or HORS_CONTEXTE_MSG,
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
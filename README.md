# 📦 Gestion de Stock — Application Web avec Chatbot IA

**Établissement** : EMSI Tangier — École Marocaine des Sciences de l'Ingénieur  
**Réalisé par** : Mohamed Hajjaj  
**Encadré par** : Bazza Houssam  
**Année universitaire** : 2026-2027  
**Version** : 1.0

> Application web complète de gestion de stock, multi-rôles (Administrateur, Client, Fournisseur), avec mouvements transactionnels, commandes clients, approvisionnement fournisseur, tableau de bord et **chatbot IA en lecture seule** (function calling OpenAI + mode local de secours).

---

## 🛠️ Stack technique

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-6-646CFF?style=flat-square&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind-3-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-13%20passed-0A9EDC?style=flat-square&logo=pytest&logoColor=white)

- **Backend** : FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic, python-jose (JWT), passlib/bcrypt
- **Frontend** : React 18, React Router 6, Tailwind CSS 3, Vite 6
- **Base de données** : PostgreSQL 16
- **Conteneurisation** : Docker & Docker Compose (3 services : `db`, `backend`, `frontend`)
- **Chatbot** : OpenAI API (function calling) + mode dégradé local (sans clé API)
- **Tests** : pytest + httpx + FastAPI TestClient

---

## ✨ Fonctionnalités clés

### 🔐 Authentification & rôles (RBAC)
- Inscription client publique (`POST /auth/register`)
- Connexion JWT (`access_token` 15 min, `refresh_token` 7 jours)
- 3 rôles : `ADMIN`, `CLIENT`, `FOURNISSEUR`
- Compte fournisseur créé par l'administrateur (hypothèse **H-04**)
- Suppression logique (conformité **loi 09-08 / CNDP**)

### 📚 Catalogue & stock
- CRUD Produits et Catégories (réservé `ADMIN`)
- Catalogue public avec recherche et filtre par catégorie
- Mouvements de stock transactionnels : `ENTREE`, `SORTIE`, `AJUSTEMENT`
- **RM-14** : le stock ne devient jamais négatif (`SELECT ... FOR UPDATE`)
- Alertes de rupture automatiques (`quantite_stock <= seuil_min`)

### 🛒 Commandes clients
- **H-02** : `POST /commandes` crée la commande en `EN_ATTENTE` **sans décrémenter le stock**
- Validation par l'admin → décrément du stock + mouvement `SORTIE`
- Refus / annulation / suivi par le client

### 🚚 Approvisionnement fournisseur
- Cycle complet : `ENVOYEE` → `ACCEPTEE` / `REFUSEE` → `EXPEDIEE` → `RECUE`
- **H-03** : la confirmation de réception (`recevoir`) incrémente le stock (mouvement `ENTREE`)
- Fournisseur gère ses produits proposés (`fournisseur_produit`)
- Livraisons partielles hors périmètre v1 (**H-05**)

### 📊 Pilotage & tableau de bord
- Dashboard adapté au rôle (KPI, alertes de rupture, derniers mouvements, appros en cours)
- Devise **MAD**, fuseau **Africa/Casablanca**, locale **fr-MA**

### 🤖 Chatbot IA — Lecture seule (CDC 4.5 / H-07)
- **Lecture seule stricte** : aucune écriture possible via le chatbot
- **Function calling** OpenAI (outils `SELECT` uniquement, filtrés par rôle JWT)
- **Mode dégradé local** si `LLM_API_KEY` vide (analyse d'intentions FR sans appel externe)
- **Refus hors périmètre** : toute question hors gestion de stock est rejetée poliment
- **Cloisonnement par rôle** : un `CLIENT` ne voit ni la valeur totale du stock ni les commandes tierces

---

## 🏗️ Architecture

```mermaid
flowchart TB
    subgraph Client["🖥️ Frontend React (localhost:5173)"]
        UI["SPA React + Tailwind + React Router"]
    end

    subgraph API["⚙️ Backend FastAPI (localhost:8000)"]
        Routers["Routers REST + JWT + RBAC"]
        Services["Services métier (stock, commande, appro, chat)"]
        LLM["Chatbot (function calling + fallback local)"]
    end

    subgraph DB["🗄️ PostgreSQL 16 (localhost:5432)"]
        Tables["9 tables métier + alembic_version"]
    end

    OpenAI["☁️ OpenAI API (optionnel)"]

    UI -->|"HTTPS / JSON + Bearer JWT"| Routers
    Routers --> Services
    Routers --> LLM
    Services -->|"SQL transactionnel + verrous"| Tables
    LLM -.->|"function calling"| OpenAI
```

---

## 🚀 Démarrage rapide

### Prérequis
- Docker Desktop 24+ (ou Docker Engine + Compose v2)
- Ports **5173**, **8000**, **5432** libres
- 2 Go de RAM disponibles

### Lancement en une commande

```powershell
docker compose up -d --build
```

### Initialisation de la base (migrations + seed)

```powershell
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.seed
```

> Le seed est idempotent : au second appel, il affiche `Seed deja applique - skip`.

### Vérification

```powershell
docker compose ps
docker compose logs --tail=20 backend
```

### URLs utiles

| Service | URL |
|---|---|
| Application web | http://localhost:5173 |
| Documentation API (Swagger) | http://localhost:8000/docs |
| Documentation alternative (ReDoc) | http://localhost:8000/redoc |
| Santé API | http://localhost:8000/health |
| Santé BDD | http://localhost:8000/health/db |

---

## 👤 Comptes de démonstration

Créés par `backend/app/seed.py` :

| Rôle | Email | Mot de passe |
|---|---|---|
| **Administrateur** | `admin@stock.ma` | `Admin@123` |
| **Client 1** | `client1@stock.ma` | `Client@123` |
| **Client 2** | `client2@stock.ma` | `Client@123` |
| **Fournisseur 1** | `fournisseur1@stock.ma` | `Fourn@123` |
| **Fournisseur 2** | `fournisseur2@stock.ma` | `Fourn@123` |

---

## 🧪 Tests

La suite de tests couvre les règles métier critiques, la sécurité RBAC et la garantie de lecture seule du chatbot :

```powershell
docker compose exec backend pytest -v
```

**Résultat attendu : `13 passed`**

| Fichier | Règle testée |
|---|---|
| `tests/test_stock.py` | **RM-14** : le stock ne devient jamais négatif |
| `tests/test_commandes.py` | **H-02** : pas de décrément avant validation admin |
| `tests/test_appro.py` | **H-03** : incrément du stock à la réception d'appro |
| `tests/test_rbac.py` | Sécurité : accès par rôle (401 anonyme, 403 client sur routes admin) |
| `tests/test_chatbot.py` | **CDC 4.5** : lecture seule, refus hors périmètre, cloisonnement par rôle |

Les tests utilisent une base dédiée `stock_db_test` créée automatiquement, sans impact sur la base de démonstration `stock_db`.

---

## 🔐 Sécurité & conformité

- **JWT** HS256 signé avec `SECRET_KEY` (variable d'environnement)
- Mots de passe hachés en **bcrypt** (coût 12)
- Contrôle d'accès par rôle (`require_role` FastAPI)
- Requêtes SQL 100 % paramétrées via SQLAlchemy ORM
- Suppression logique (`supprime`, `supprime_le`) — **loi 09-08 (Maroc) / CNDP**
- Traçabilité des mouvements (`mouvement.cree_par`, `cree_le`)
- Chatbot strictement **lecture seule** (aucun outil d'écriture exposé)
- CORS restreint aux origines de développement (`localhost:5173`)
- Secrets isolés dans `.env` (non versionné), modèle fourni dans `.env.example`

Détails complets : [`docs/05-securite/README.md`](docs/05-securite/README.md)

---

## 📏 Règles métier & hypothèses retenues

| Réf. | Décision / règle |
|---|---|
| **RM-14** | Le stock ne devient jamais négatif (transaction + verrou) |
| **H-02** | Décrément du stock uniquement à la validation de commande client |
| **H-03** | Incrément du stock à la confirmation de réception fournisseur |
| **H-04** | Compte fournisseur créé par l'administrateur |
| **H-05** | Livraisons partielles hors périmètre v1 |
| **H-06** | Volumétrie cible : 50 users simultanés, 5 000 produits, 50 000 mouvements |
| **H-07** | LLM compatible function calling |
| **CDC 4.5** | Chatbot **lecture seule** en v1 |
| **CDC 5.2** | Devise **MAD**, fuseau **Africa/Casablanca** |

---

## 📁 Structure du projet

```text
gestion-stock/
├── README.md
├── docker-compose.yml
├── .env.example
├── .gitignore
├── .gitattributes
├── docs/
│   ├── 01-cahier-des-charges/   # CDC PDF + synthèse
│   ├── 02-uml/                  # Cas d'usage, classes, séquences, états
│   ├── 03-architecture/         # Architecture technique
│   ├── 04-bdd/                  # Schéma, init.sql, dictionnaires
│   ├── 05-securite/             # Sécurité & conformité CNDP
│   └── 06-deploiement/          # Docker, production, diagnostic
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/                 # Migrations
│   ├── app/
│   │   ├── main.py              # Entrée FastAPI
│   │   ├── config.py            # Settings Pydantic
│   │   ├── database.py          # Engine + Session
│   │   ├── enums.py             # Rôles, statuts, types de mouvement
│   │   ├── security.py          # JWT + bcrypt
│   │   ├── dependencies.py      # get_current_user, require_role
│   │   ├── seed.py              # Données de démonstration
│   │   ├── models/              # 9 modèles SQLAlchemy
│   │   ├── schemas/             # Schémas Pydantic
│   │   ├── routers/             # auth, produits, catégories, mouvements,
│   │   │                        # commandes, demandes-appro, fournisseur, chat…
│   │   └── services/            # stock, commande, appro, chat
│   └── tests/                   # 13 tests pytest
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── src/
        ├── api/client.js
        ├── contexts/AuthContext.jsx
        ├── components/          # Layout, ProtectedRoute
        ├── utils/format.js
        └── pages/
            ├── Home.jsx, Dashboard.jsx, Chatbot.jsx
            ├── auth/            # Login, Register
            ├── client/          # Catalogue, MesCommandes
            ├── admin/           # Produits, Catégories, Mouvements,
            │                    # Commandes, DemandesAppro, Utilisateurs
            └── fournisseur/     # DemandesRecues, MesProduits
```

---

## 📚 Documentation détaillée

| Dossier | Contenu |
|---|---|
| [`docs/01-cahier-des-charges/`](docs/01-cahier-des-charges/) | Cahier des charges officiel EMSI 2026-2027 |
| [`docs/02-uml/`](docs/02-uml/) | Diagrammes UML (cas d'usage, classes, séquences, machines à états) |
| [`docs/03-architecture/`](docs/03-architecture/) | Architecture 3 tiers et choix technologiques |
| [`docs/04-bdd/`](docs/04-bdd/) | Modèle de données, schéma ER, `init.sql` |
| [`docs/05-securite/`](docs/05-securite/) | Sécurité, RBAC, conformité loi 09-08 / CNDP |
| [`docs/06-deploiement/`](docs/06-deploiement/) | Déploiement Docker, production, diagnostic |

---

## 🎬 Scénario de démonstration (soutenance)

1. **Landing** (`/`) → boutons Se connecter / S'inscrire
2. **Inscription client** (`/register`) → redirection vers `/client/catalogue`
3. **Passer une commande** → statut `EN_ATTENTE` (vérifier que le stock n'a **pas** bougé — H-02)
4. **Connexion Admin** (`admin@stock.ma`) → `/admin/produits`, créer/modifier un produit, constater les alertes de rupture
5. **Mouvements** (`/admin/mouvements`) → saisir une `ENTREE`, une `SORTIE`, un `AJUSTEMENT` + consulter l'historique
6. **Commandes** (`/admin/commandes`) → valider la commande du client → stock décrémenté + mouvement `SORTIE`
7. **Utilisateurs** (`/admin/utilisateurs`) → créer un compte `FOURNISSEUR` (H-04)
8. **Approvisionnement** (`/admin/demandes-appro`) → créer une demande vers le fournisseur
9. **Connexion Fournisseur** (`fournisseur1@stock.ma`) → accepter la demande (délai + prix), puis déclarer l'expédition
10. **Admin** → `Confirmer réception` → stock incrémenté (H-03)
11. **Dashboard** (`/dashboard`) → KPI à jour (valeur du stock, alertes, commandes en attente, appros en cours)
12. **Chatbot** (`/chatbot`) :
    - « Quelles sont les alertes de rupture ? »
    - « Stock de INFO-001 »
    - « Valeur totale du stock »
    - « Statut de la commande CMD-2026-00001 »
    - « calculer de 1 a 10 » → **refus hors périmètre**
    - Connecté en `CLIENT`, « Valeur totale du stock » → **refus RBAC**
13. **Tests** : `docker compose exec backend pytest -v` → **13 passed**

---

## 🗺️ Planning réalisé (12 semaines)

- [x] **Étape 1** — Cahier des charges
- [x] **Étape 2** — Conception UML et schéma BDD
- [x] **Étape 3** — Architecture et arborescence
- [x] **Étape 4** — BDD, modèles et données de test
- [x] **Étape 5** — Authentification et rôles
- [x] **Étape 6** — API CRUD et mouvements de stock
- [x] **Étape 7** — Commandes clients et approvisionnement
- [x] **Étape 8** — Interface frontend par rôle
- [x] **Étape 9** — Dashboard
- [x] **Étape 10** — Chatbot (lecture seule)
- [x] **Étape 11** — Tests et sécurité
- [x] **Étape 12** — Dockerisation, README et démo

---

## ⚠️ Limites connues (v1)

- **Chatbot** : fonctionne en mode dégradé local sans clé OpenAI. Pour activer le LLM réel, renseigner `LLM_API_KEY` dans `.env` puis `docker compose up -d backend`.
- **Exports CSV / PDF** : non implémentés dans la v1 (évolutions possibles).
- **Livraisons partielles** : hors périmètre (H-05).
- **Refresh token automatique** : l'endpoint `/auth/refresh` existe côté API ; le renouvellement silencieux côté client peut être ajouté selon les besoins.

---

## 👥 Auteur & encadrement

**Mohamed Hajjaj** — EMSI Tangier, 2026-2027  
Encadré par **Bazza Houssam**

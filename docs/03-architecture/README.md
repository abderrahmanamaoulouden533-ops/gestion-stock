# Architecture technique

## Vue d ensemble

Application web 3-tiers :

- Frontend : React 18 + Vite + Tailwind CSS (port 5173 en dev)
- Backend : FastAPI + Uvicorn + SQLAlchemy 2 + Alembic (port 8000)
- Base : PostgreSQL 16 (port 5432)
- Orchestration : Docker Compose

## Decisions

- Devise : MAD (CDC 5.2)
- Fuseau : Africa/Casablanca (CDC 5.2)
- Chatbot : LECTURE SEULE (CDC 4.5)
- Fichier .env centralise a la racine (copie depuis .env.example)
- Chaque service a son propre Dockerfile
- Mode dev : volume mount pour hot reload
- Mode prod (etape 12) : build multi-stage

## Conteneurs

Voir docker-compose.yml a la racine (full stack).
Voir docker-compose.db.yml (DB seule, pour dev DB isolee).

IMPORTANT : ne pas lancer les deux en meme temps (conflit port 5432).
Avant `docker compose up -d`, faire `docker compose -f docker-compose.db.yml down`.

## Communication

- Frontend -> Backend : HTTP JSON via fetch
- Backend -> DB : SQLAlchemy 2 + psycopg 3
- Backend -> LLM : a implementer a l etape 10

## Securite

- CORS restreint a http://localhost:5173 (dev)
- SECRET_KEY en variable d environnement
- Pas de secret dans le code

## A valider avec CDC section 12

Le CDC section 12 (Architecture technique) n est pas encore integre.
Les choix ci-dessus sont conformes a CDC 5.3.1 (FastAPI, PostgreSQL, React, Tailwind, Docker, Pytest).
Les sections 12.1 a 12.4 sont a confirmer.

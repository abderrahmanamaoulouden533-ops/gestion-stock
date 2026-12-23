# Arborescence du projet

Voir aussi docs/03-architecture/README.md

~~~text
gestion-stock/
├── .env                    (local, ignore)
├── .env.example
├── .gitattributes
├── .gitignore
├── README.md
├── docker-compose.yml      (full stack)
├── docker-compose.db.yml   (DB seule)
├── docs/
│   ├── 01-cahier-des-charges/
│   │   ├── README.md
│   │   └── cdc-emso-2026-2027.pdf
│   ├── 02-uml/
│   │   ├── cas-utilisation.md
│   │   ├── uc-diagram.md
│   │   ├── uc-descriptions.md
│   │   ├── class-diagram.md
│   │   ├── sequence-diagrams.md
│   │   └── state-machines.md
│   ├── 03-architecture/
│   │   ├── README.md
│   │   └── arborescence.md
│   ├── 04-bdd/
│   │   ├── init.sql
│   │   └── schema.md
│   ├── 05-securite/
│   └── 06-deploiement/
├── backend/
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── config.py
│       └── main.py
└── frontend/
    ├── .dockerignore
    ├── Dockerfile
    ├── index.html
    ├── package.json
    ├── postcss.config.js
    ├── tailwind.config.js
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── index.css
        └── main.jsx
~~~

## Evolution prevue (etapes 4-10)

- backend/app/models/ (etape 4)
- backend/app/schemas/ (etape 5+)
- backend/app/routers/ (etape 5+)
- backend/app/services/ (etape 6+)
- backend/alembic/ (etape 4)
- backend/tests/ (etape 11)
- frontend/src/pages/, components/ (etape 8)

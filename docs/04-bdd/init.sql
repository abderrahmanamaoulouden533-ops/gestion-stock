-- Schema initial PostgreSQL 16
-- Devise : MAD | Fuseau : Africa/Casablanca
-- Repris par Alembic a l etape 4

BEGIN;

CREATE TYPE role_utilisateur AS ENUM ('ADMIN', 'CLIENT', 'FOURNISSEUR');
CREATE TYPE type_mouvement AS ENUM ('ENTREE', 'SORTIE', 'AJUSTEMENT');
CREATE TYPE statut_commande AS ENUM ('EN_ATTENTE', 'VALIDEE', 'REFUSEE', 'ANNULEE');
CREATE TYPE statut_demande_appro AS ENUM ('ENVOYEE', 'ACCEPTEE', 'REFUSEE', 'EXPEDIEE', 'RECUE');

CREATE TABLE utilisateur (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    mot_de_passe_hash VARCHAR(255) NOT NULL,
    nom VARCHAR(255) NOT NULL,
    telephone VARCHAR(50),
    adresse TEXT,
    role role_utilisateur NOT NULL,
    actif BOOLEAN NOT NULL DEFAULT TRUE,
    supprime BOOLEAN NOT NULL DEFAULT FALSE,
    cree_le TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    supprime_le TIMESTAMPTZ
);
CREATE INDEX idx_utilisateur_email ON utilisateur(email);

CREATE TABLE categorie (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(255) NOT NULL UNIQUE,
    supprime BOOLEAN NOT NULL DEFAULT FALSE,
    supprime_le TIMESTAMPTZ
);

CREATE TABLE produit (
    id SERIAL PRIMARY KEY,
    reference VARCHAR(100) NOT NULL UNIQUE,
    designation VARCHAR(255) NOT NULL,
    categorie_id INTEGER NOT NULL REFERENCES categorie(id) ON DELETE RESTRICT,
    prix_vente NUMERIC(12,2) NOT NULL CHECK (prix_vente >= 0),
    quantite_stock INTEGER NOT NULL DEFAULT 0 CHECK (quantite_stock >= 0),
    seuil_min INTEGER NOT NULL DEFAULT 0 CHECK (seuil_min >= 0),
    supprime BOOLEAN NOT NULL DEFAULT FALSE,
    supprime_le TIMESTAMPTZ
);
CREATE INDEX idx_produit_categorie ON produit(categorie_id);
CREATE INDEX idx_produit_reference ON produit(reference);

CREATE TABLE mouvement (
    id SERIAL PRIMARY KEY,
    produit_id INTEGER NOT NULL REFERENCES produit(id) ON DELETE RESTRICT,
    type type_mouvement NOT NULL,
    quantite INTEGER NOT NULL,
    delta INTEGER NOT NULL,
    motif VARCHAR(500),
    reference_doc VARCHAR(100),
    cree_par INTEGER NOT NULL REFERENCES utilisateur(id) ON DELETE RESTRICT,
    cree_le TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (
        (type = 'ENTREE' AND quantite > 0 AND delta = quantite) OR
        (type = 'SORTIE' AND quantite > 0 AND delta = -quantite) OR
        (type = 'AJUSTEMENT' AND delta <> 0)
    )
);
CREATE INDEX idx_mouvement_produit_date ON mouvement(produit_id, cree_le DESC);

CREATE TABLE commande (
    id SERIAL PRIMARY KEY,
    numero VARCHAR(50) NOT NULL UNIQUE,
    client_id INTEGER NOT NULL REFERENCES utilisateur(id) ON DELETE RESTRICT,
    statut statut_commande NOT NULL DEFAULT 'EN_ATTENTE',
    cree_le TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    validee_le TIMESTAMPTZ
);
CREATE INDEX idx_commande_client ON commande(client_id);
CREATE INDEX idx_commande_statut ON commande(statut);

CREATE TABLE ligne_commande (
    id SERIAL PRIMARY KEY,
    commande_id INTEGER NOT NULL REFERENCES commande(id) ON DELETE CASCADE,
    produit_id INTEGER NOT NULL REFERENCES produit(id) ON DELETE RESTRICT,
    quantite INTEGER NOT NULL CHECK (quantite > 0),
    prix_unitaire NUMERIC(12,2) NOT NULL CHECK (prix_unitaire >= 0)
);
CREATE INDEX idx_ligne_commande_commande ON ligne_commande(commande_id);

CREATE TABLE demande_appro (
    id SERIAL PRIMARY KEY,
    numero VARCHAR(50) NOT NULL UNIQUE,
    fournisseur_id INTEGER NOT NULL REFERENCES utilisateur(id) ON DELETE RESTRICT,
    statut statut_demande_appro NOT NULL DEFAULT 'ENVOYEE',
    delai_propose VARCHAR(100),
    prix_propose NUMERIC(12,2),
    motif_refus VARCHAR(500),
    cree_le TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_demande_appro_fournisseur ON demande_appro(fournisseur_id);
CREATE INDEX idx_demande_appro_statut ON demande_appro(statut);

CREATE TABLE ligne_appro (
    id SERIAL PRIMARY KEY,
    demande_id INTEGER NOT NULL REFERENCES demande_appro(id) ON DELETE CASCADE,
    produit_id INTEGER NOT NULL REFERENCES produit(id) ON DELETE RESTRICT,
    quantite INTEGER NOT NULL CHECK (quantite > 0)
);

CREATE TABLE fournisseur_produit (
    fournisseur_id INTEGER NOT NULL REFERENCES utilisateur(id) ON DELETE CASCADE,
    produit_id INTEGER NOT NULL REFERENCES produit(id) ON DELETE CASCADE,
    PRIMARY KEY (fournisseur_id, produit_id)
);

COMMIT;

# Schema de base de donnees

## Diagramme ER

~~~mermaid
erDiagram
    UTILISATEUR ||--o{ COMMANDE : passe
    UTILISATEUR ||--o{ MOUVEMENT : enregistre
    UTILISATEUR ||--o{ DEMANDE_APPRO : recoit
    UTILISATEUR ||--o{ FOURNISSEUR_PRODUIT : propose
    CATEGORIE ||--o{ PRODUIT : contient
    PRODUIT ||--o{ MOUVEMENT : concerne
    PRODUIT ||--o{ LIGNE_COMMANDE : apparait
    PRODUIT ||--o{ LIGNE_APPRO : apparait
    PRODUIT ||--o{ FOURNISSEUR_PRODUIT : propose_par
    COMMANDE ||--o{ LIGNE_COMMANDE : contient
    DEMANDE_APPRO ||--o{ LIGNE_APPRO : contient

    UTILISATEUR {
        int id PK
        string email UK
        string mot_de_passe_hash
        string nom
        string telephone
        string adresse
        string role
        bool actif
        bool supprime
        datetime cree_le
        datetime supprime_le
    }
    CATEGORIE {
        int id PK
        string nom UK
        bool supprime
    }
    PRODUIT {
        int id PK
        string reference UK
        string designation
        int categorie_id FK
        decimal prix_vente
        int quantite_stock
        int seuil_min
        bool supprime
    }
    MOUVEMENT {
        int id PK
        int produit_id FK
        string type
        int quantite
        int delta
        string motif
        string reference_doc
        int cree_par FK
        datetime cree_le
    }
    COMMANDE {
        int id PK
        string numero UK
        int client_id FK
        string statut
        datetime cree_le
        datetime validee_le
    }
    LIGNE_COMMANDE {
        int id PK
        int commande_id FK
        int produit_id FK
        int quantite
        decimal prix_unitaire
    }
    DEMANDE_APPRO {
        int id PK
        string numero UK
        int fournisseur_id FK
        string statut
        string delai_propose
        decimal prix_propose
        string motif_refus
    }
    LIGNE_APPRO {
        int id PK
        int demande_id FK
        int produit_id FK
        int quantite
    }
    FOURNISSEUR_PRODUIT {
        int fournisseur_id PK,FK
        int produit_id PK,FK
    }
~~~

## Dictionnaire des entites

### Utilisateur
- role : ENUM ADMIN, CLIENT, FOURNISSEUR
- email unique, mot_de_passe_hash bcrypt
- supprime = soft delete
- H-04 : compte fournisseur cree par admin

### Categorie
- nom unique
- Suppression refusee si produits actifs (EF-06)

### Produit
- reference unique (SKU)
- quantite_stock >= 0 (CHECK)
- prix_vente >= 0, seuil_min >= 0
- quantite_stock derivee des mouvements

### Mouvement
- type : ENUM ENTREE, SORTIE, AJUSTEMENT
- quantite (> 0) + delta (signe)
- reference_doc : numero commande ou demande
- Append-only

### Commande
- statut : EN_ATTENTE, VALIDEE, REFUSEE, ANNULEE
- numero format CMD-YYYY-NNNNN
- H-02 : stock decremente a validation uniquement

### LigneCommande
- prix_unitaire fige (snapshot)
- EF-08 : modifier prix produit ne change pas commandes

### DemandeAppro
- statut : ENVOYEE, ACCEPTEE, REFUSEE, EXPEDIEE, RECUE
- delai_propose, prix_propose a l acceptation
- motif_refus au refus

### FournisseurProduit
- relation N-N fournisseur <-> produit

## Contraintes d integrite transverses

| ID | Contrainte | Reference |
|---|---|---|
| IC-01 | quantite_stock >= 0 | RM-14 |
| IC-02 | quantite > 0 sauf AJUSTEMENT delta signe | RM-14 |
| IC-03 | reference unique | EF-07 |
| IC-04 | categorie.nom unique | EF-06 |
| IC-05 | email unique | EF-01 |
| IC-06 | commande.numero unique | - |
| IC-07 | Suppression produit refusee si commandes en cours | EF-09 |
| IC-08 | Suppression categorie refusee si produits actifs | EF-06 |
| IC-09 | Mouvement en transaction avec SELECT FOR UPDATE | RM-15 |
| IC-10 | Prix fige dans LigneCommande | EF-08 |

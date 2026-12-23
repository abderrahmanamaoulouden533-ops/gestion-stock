# Diagramme de classes

~~~mermaid
classDiagram
    class Utilisateur {
        +int id
        +string email
        +string mot_de_passe_hash
        +string nom
        +string telephone
        +string adresse
        +string role
        +bool actif
        +bool supprime
        +datetime cree_le
        +datetime supprime_le
    }
    class Categorie {
        +int id
        +string nom
        +bool supprime
    }
    class Produit {
        +int id
        +string reference
        +string designation
        +int categorie_id
        +decimal prix_vente
        +int quantite_stock
        +int seuil_min
        +bool supprime
    }
    class Mouvement {
        +int id
        +int produit_id
        +string type
        +int quantite
        +int delta
        +string motif
        +string reference_doc
        +int cree_par
        +datetime cree_le
    }
    class Commande {
        +int id
        +string numero
        +int client_id
        +string statut
        +datetime cree_le
        +datetime validee_le
    }
    class LigneCommande {
        +int id
        +int commande_id
        +int produit_id
        +int quantite
        +decimal prix_unitaire
    }
    class DemandeAppro {
        +int id
        +string numero
        +int fournisseur_id
        +string statut
        +string delai_propose
        +decimal prix_propose
        +string motif_refus
    }
    class LigneAppro {
        +int id
        +int demande_id
        +int produit_id
        +int quantite
    }
    class FournisseurProduit {
        +int fournisseur_id
        +int produit_id
    }

    Utilisateur "1" --> "*" Commande : passe
    Utilisateur "1" --> "*" Mouvement : enregistre
    Utilisateur "1" --> "*" DemandeAppro : repond
    Utilisateur "1" --> "*" FournisseurProduit : propose
    Categorie "1" --> "*" Produit : contient
    Produit "1" --> "*" Mouvement : concerne
    Produit "1" --> "*" LigneCommande : apparait
    Produit "1" --> "*" LigneAppro : apparait
    Produit "1" --> "*" FournisseurProduit : propose_par
    Commande "1" --> "*" LigneCommande : contient
    DemandeAppro "1" --> "*" LigneAppro : contient
    Utilisateur "1" --> "*" DemandeAppro : recoit
~~~

## Notes

- Utilisateur.role : ADMIN | CLIENT | FOURNISSEUR
- Mouvement.type : ENTREE | SORTIE | AJUSTEMENT
- Commande.statut : EN_ATTENTE | VALIDEE | REFUSEE | ANNULEE
- DemandeAppro.statut : ENVOYEE | ACCEPTEE | REFUSEE | EXPEDIEE | RECUE
- Suppression logique sur Utilisateur, Categorie, Produit
- Produit.quantite_stock derivee des mouvements

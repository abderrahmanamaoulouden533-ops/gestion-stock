# Commandes clients et approvisionnement - Etape 7

## Commandes clients

### Cycle de vie

~~~mermaid
stateDiagram-v2
    [*] --> EN_ATTENTE : Client cree
    EN_ATTENTE --> VALIDEE : Admin valide (SORTIE stock)
    EN_ATTENTE --> REFUSEE : Admin refuse
    EN_ATTENTE --> ANNULEE : Client annule
    VALIDEE --> [*]
    REFUSEE --> [*]
    ANNULEE --> [*]
~~~

### Regles

- H-02 : **aucun decrement de stock a la creation**
- Validation = transaction : toutes les lignes verifiees avec FOR UPDATE, puis SORTIE pour chaque ligne. Si une echoue -> rollback complet, statut reste EN_ATTENTE.
- Annulation : uniquement par le proprietaire, uniquement si EN_ATTENTE.
- Isolation : un client ne voit que ses propres commandes (403 sinon).
- Reference commande : `CMD-YYYY-NNNNN`

### Endpoints

| Methode | Route | Auth | Description |
|---|---|---|---|
| GET | /commandes | auth | Liste (filtre par role) |
| GET | /commandes/{id} | auth | Detail (isolation) |
| POST | /commandes | CLIENT | Creer |
| POST | /commandes/{id}/annuler | CLIENT | Annuler (proprietaire, EN_ATTENTE) |
| POST | /commandes/{id}/valider | ADMIN | Valider (transaction) |
| POST | /commandes/{id}/refuser | ADMIN | Refuser |

## Demandes d approvisionnement

### Cycle de vie

~~~mermaid
stateDiagram-v2
    [*] --> ENVOYEE : Admin cree
    ENVOYEE --> ACCEPTEE : Fournisseur accepte (prix, delai)
    ENVOYEE --> REFUSEE : Fournisseur refuse (motif)
    ACCEPTEE --> EXPEDIEE : Fournisseur expedie
    EXPEDIEE --> RECUE : Admin receptionne (ENTREE stock)
    REFUSEE --> [*]
    RECUE --> [*]
~~~

### Regles

- H-03 : incrementation du stock a la confirmation de reception uniquement
- H-05 : pas de livraison partielle
- Reference appro : `APP-YYYY-NNNNN`
- Isolation : un fournisseur ne voit que ses propres demandes

### Endpoints

| Methode | Route | Auth | Description |
|---|---|---|---|
| GET | /demandes-appro | auth | Liste (filtre par role) |
| GET | /demandes-appro/{id} | auth | Detail (isolation) |
| POST | /demandes-appro | ADMIN | Creer |
| POST | /demandes-appro/{id}/repondre | FOURNISSEUR | Accepter (prix + delai) ou refuser (motif) |
| POST | /demandes-appro/{id}/expedier | FOURNISSEUR | Declarer expedition |
| POST | /demandes-appro/{id}/recevoir | ADMIN | Receptionner (mouvements ENTREE) |

## Produits proposes par fournisseur

| Methode | Route | Auth | Description |
|---|---|---|---|
| GET | /fournisseur/produits | FOURNISSEUR | Mes produits proposes |
| POST | /fournisseur/produits/{id} | FOURNISSEUR | Ajouter a ma liste |
| DELETE | /fournisseur/produits/{id} | FOURNISSEUR | Retirer de ma liste |

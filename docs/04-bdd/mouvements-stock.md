# Mouvements de stock - Etape 6

## Types

| Type | Quantite fournie | Delta calcule | Contrainte |
|---|---|---|---|
| ENTREE | > 0 (ajout) | +quantite | quantite > 0 |
| SORTIE | > 0 (retrait) | -quantite | quantite <= stock_actuel |
| AJUSTEMENT | >= 0 (nouvelle valeur) | new - old | motif obligatoire, delta != 0 |

## Regles metier

- RM-14 : stock jamais negatif (le stock ne descend jamais sous 0)
- RM-15 : SELECT FOR UPDATE dans une transaction (verrou pessimiste)
- RM-16 : sortie > stock -> 409
- RM-17 : ajustement -> motif obligatoire

## Transaction
BEGIN
SELECT * FROM produit WHERE id=? AND supprime=FALSE FOR UPDATE
(verifications)
INSERT INTO mouvement (...)
UPDATE produit SET quantite_stock = nouveau
COMMIT
Si erreur -> rollback automatique via session close.

## Concurrence

Deux SORTIE concurrentes sur le meme produit :
- La 1ere pose un verrou FOR UPDATE -> les autres attendent
- La 2eme voit le stock mis a jour apres commit de la 1ere
- Si stock insuffisant -> 409

## Alertes

Pas d entite "alerte" en base. L alerte est calculee a la lecture :
`en_alerte = (quantite_stock <= seuil_min)`

Exposee dans :
- ProduitOut.en_alerte (admin)
- ProduitCatalogueOut.en_alerte (admin uniquement)
- Filtre ?en_alerte=true dans GET /produits

## Endpoints

| Methode | Route | Auth | Description |
|---|---|---|---|
| GET | /categories | auth | Liste (tous) |
| POST | /categories | ADMIN | Creer |
| PUT | /categories/{id} | ADMIN | Modifier |
| DELETE | /categories/{id} | ADMIN | Soft delete (refuse si produits actifs) |
| GET | /produits | ADMIN | Liste + filtres + pagination |
| GET | /produits/{id} | ADMIN | Detail |
| POST | /produits | ADMIN | Creer (stock = 0) |
| PUT | /produits/{id} | ADMIN | Modifier (pas stock) |
| DELETE | /produits/{id} | ADMIN | Soft delete |
| GET | /catalogue | auth | Liste (adaptee au role) |
| GET | /catalogue/{id} | auth | Detail (adapte au role) |
| POST | /mouvements | ADMIN | Creer mouvement |
| GET | /mouvements | ADMIN | Historique + filtres |

## Pagination

- Defaut : 20 par page
- Max : 100
- Reponse : `{items, total, page, limit, pages}`

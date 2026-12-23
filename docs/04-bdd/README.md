# Base de donnees - Etape 4

## Source de verite

Le schema est defini par les **modeles SQLAlchemy** dans `backend/app/models/`.
La migration est generee par **Alembic** (`backend/alembic/versions/`).

Le fichier `docs/04-bdd/init.sql` (etape 2) est conserve comme **reference SQL**
mais n est PAS execute. Le vrai schema vient de la migration Alembic.

## Modeles SQLAlchemy

| Modele | Table | Reference CDC |
|---|---|---|
| Utilisateur | utilisateur | EF-01, EF-05 |
| Categorie | categorie | EF-06 |
| Produit | produit | EF-07, EF-08, EF-09 |
| Mouvement | mouvement | EF-12, EF-13, EF-14 |
| Commande | commande | section 7.4 (deduit) |
| LigneCommande | ligne_commande | section 7.4 (deduit) |
| DemandeAppro | demande_appro | section 7.5 (deduit) |
| LigneAppro | ligne_appro | section 7.5 (deduit) |
| FournisseurProduit | fournisseur_produit | section 7.5 (deduit) |

## Enums

Tous les enums sont stockes en **VARCHAR + CHECK** (native_enum=False), pas en
PG ENUM natif. Raison : compatibilite avec alembic autogenerate.

- role_utilisateur : ADMIN, CLIENT, FOURNISSEUR
- type_mouvement : ENTREE, SORTIE, AJUSTEMENT
- statut_commande : EN_ATTENTE, VALIDEE, REFUSEE, ANNULEE
- statut_demande_appro : ENVOYEE, ACCEPTEE, REFUSEE, EXPEDIEE, RECUE

## Commandes utiles

~~~bash
# Generer une nouvelle migration apres modification des modeles
docker compose exec backend alembic revision --autogenerate -m "description"

# Appliquer les migrations
docker compose exec backend alembic upgrade head

# Revenir a la migration precedente
docker compose exec backend alembic downgrade -1

# Voir l historique
docker compose exec backend alembic history

# Appliquer le seed
docker compose exec backend python -m app.seed
~~~

## Donnees de seed

- 1 admin + 2 clients + 2 fournisseurs
- 5 categories
- 16 produits (dont 1 en rupture : MOB-002)
- 17 mouvements
- 2 commandes EN_ATTENTE
- 1 demande d appro ENVOYEE

Mots de passe :
- admin@stock.ma / Admin@123
- client1@stock.ma / Client@123
- client2@stock.ma / Client@123
- fournisseur1@stock.ma / Fourn@123
- fournisseur2@stock.ma / Fourn@123

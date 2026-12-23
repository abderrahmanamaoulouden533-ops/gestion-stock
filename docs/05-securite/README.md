# Securite - Etape 5

## Authentification

- Mots de passe : **bcrypt** (cout par defaut, ~12)
- Jetons : **JWT HS256** signes avec SECRET_KEY
  - Access : 15 min
  - Refresh : 7 jours
- Payload JWT : `sub` (email), `role`, `type` (access/refresh), `iat`, `exp`

## Autorisation

Chaque route protegee passe par une dependance FastAPI :

- `Depends(get_current_user)` : au moins authentifie
- `Depends(require_admin)` : role ADMIN uniquement
- `Depends(require_role(...))` : role(s) specifique(s)

Controles verifies **cote serveur** uniquement. Jamais cote client.

## Endpoints

| Methode | Route | Auth | Description | CDC |
|---|---|---|---|---|
| POST | `/auth/register` | public | Inscription client | EF-01 |
| POST | `/auth/login` | public | Connexion | EF-02 |
| POST | `/auth/refresh` | refresh token | Renouveler l acces | EF-03 |
| GET | `/auth/me` | auth | Profil courant | EF-04 |
| PUT | `/auth/me` | auth | Modifier son profil | EF-04 |
| PUT | `/auth/me/password` | auth | Changer mot de passe | EF-04 |
| GET | `/utilisateurs` | ADMIN | Lister utilisateurs | EF-05 |
| POST | `/utilisateurs` | ADMIN | Creer (dont fournisseur) | EF-05, H-04 |
| GET | `/utilisateurs/{id}` | ADMIN | Detail | EF-05 |
| PUT | `/utilisateurs/{id}` | ADMIN | Modifier | EF-05 |
| DELETE | `/utilisateurs/{id}` | ADMIN | Suppression logique | EF-05 |

## Reponses erreur

- 401 : identifiants invalides (message generique, ne precise pas le champ)
- 401 : token invalide ou expire
- 403 : compte desactive / acces refuse
- 409 : email deja utilise
- 400 : ancien mot de passe incorrect

## Points a valider avec CDC 15

- Ajout d une blacklist de tokens (revocation) - hors v1
- Rate limiting sur /auth/login - hors v1
- Politique de mot de passe (complexite) - actuel : min 8 caracteres

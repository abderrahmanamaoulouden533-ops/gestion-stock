# Cas d'utilisation - Extraction du CDC

## Source
- **Document** : `docs/01-cahier-des-charges/cdc-emso-2026-2027.pdf`
- **Sections visibles** : 4 a 9 (EF-01 a EF-09 en detail)
- **Sections a confirmer** : 10 a 46 (EF-10+, RM completes, UC descriptions)

## Convention de statut
- **Confirme** : identifie explicitement dans le CDC visible (pages 1-9)
- **Deduit** : infere depuis un titre de section de la table des matieres
  (page 3) ; a confirmer avec les pages 10-46

---

## Acteurs

| Acteur | Role | Authentifie | Source CDC |
|---|---|---|---|
| Visiteur | Utilisateur non authentifie | Non | 6.1 |
| Utilisateur | Acteur abstrait (parent) | Oui | 6.1 |
| Client | Acheteur inscrit | Oui | 6.1 |
| Administrateur | Responsable du stock et de la plateforme | Oui | 6.1 |
| Fournisseur | Partenaire d'approvisionnement | Oui | 6.1 |
| Service de modele de langage | Systeme externe | - | 6.1 |

---

## Cas d'utilisation - par module

### Module 7.1 - Authentification et comptes

| UC | Cas | EF | Acteur | Statut |
|---|---|---|---|---|
| UC-01 | S'inscrire en tant que client | EF-01 | Visiteur | Confirme |
| UC-02 | Se connecter | EF-02 | Utilisateur | Confirme |
| UC-03 | Se deconnecter | EF-03 | Utilisateur | Confirme |
| UC-04 | Gerer son profil | EF-04 | Utilisateur | Confirme |
| UC-05 | Gerer les utilisateurs | EF-05 | Administrateur | Confirme |

### Module 7.2 - Catalogue

| UC | Cas | EF | Acteur | Statut |
|---|---|---|---|---|
| UC-06 | Gerer les categories | EF-06 | Administrateur | Confirme |
| UC-07 | Creer un produit | EF-07 | Administrateur | Confirme |
| UC-08 | Modifier un produit | EF-08 | Administrateur | Confirme |
| UC-09 | Supprimer un produit (logique) | EF-09 | Administrateur | Confirme |
| UC-10 | Consulter le catalogue | EF-XX | Client, Admin, Fournisseur | Deduit |

### Module 7.3 - Stock (a confirmer, pages 10+)

| UC | Cas | EF | Acteur | Statut |
|---|---|---|---|---|
| UC-11 | Enregistrer un mouvement d'entree | EF-XX | Administrateur | Deduit |
| UC-12 | Enregistrer un mouvement de sortie | EF-XX | Administrateur | Deduit |
| UC-13 | Enregistrer un ajustement de stock | EF-XX | Administrateur | Deduit |
| UC-14 | Consulter l'historique des mouvements | EF-XX | Administrateur | Deduit |

### Module 7.4 - Commandes clients (a confirmer, pages 11+)

| UC | Cas | EF | Acteur | Statut |
|---|---|---|---|---|
| UC-15 | Passer une commande | EF-XX | Client | Deduit |
| UC-16 | Suivre ses commandes | EF-XX | Client | Deduit |
| UC-17 | Annuler une commande (avant validation) | EF-XX | Client | Deduit |
| UC-18 | Valider une commande | EF-XX | Administrateur | Deduit |
| UC-19 | Refuser une commande | EF-XX | Administrateur | Deduit |

### Module 7.5 - Approvisionnement (a confirmer, pages 12+)

| UC | Cas | EF | Acteur | Statut |
|---|---|---|---|---|
| UC-20 | Creer une demande d'approvisionnement | EF-XX | Administrateur | Deduit |
| UC-21 | Repondre a une demande (accepter/refuser) | EF-XX | Fournisseur | Deduit |
| UC-22 | Declarer l'expedition | EF-XX | Fournisseur | Deduit |
| UC-23 | Confirmer la reception | EF-XX | Administrateur | Deduit |
| UC-24 | Gerer ses produits proposes | EF-XX | Fournisseur | Deduit |

### Module 7.6 - Pilotage et exports (a confirmer, pages 13+)

| UC | Cas | EF | Acteur | Statut |
|---|---|---|---|---|
| UC-25 | Consulter le tableau de bord | EF-XX | Tous (adapte au role) | Deduit |
| UC-26 | Consulter les alertes de rupture | EF-XX | Administrateur | Deduit |
| UC-27 | Exporter en CSV | EF-XX | Administrateur | Deduit |
| UC-28 | Exporter en PDF | EF-XX | Administrateur | Deduit |

### Module 7.7 - Chatbot (a confirmer, pages 15+)

| UC | Cas | EF | Acteur | Statut |
|---|---|---|---|---|
| UC-29 | Interroger le chatbot (lecture seule) | EF-XX | Tous | Confirme (CDC 4.5) |

---

## Zones a confirmer avec les pages 10-46

| Element | Source attendue | Impact |
|---|---|---|
| EF-10 a EF-XX | CDC 7.3 a 7.8 | Granularite des UC et des endpoints |
| RM-01 a RM-XX completes | CDC section 9 | Regles metier cote serveur |
| Matrice des droits | CDC section 10 | Autorisations par route |
| Diagrammes de sequence | CDC 8.4 | Ordre exact des appels |
| Cycles de vie (statuts) | CDC 8.5 | Enum des statuts commande/appro |
| Dictionnaire des entites | CDC 13.3 | Modele SQLAlchemy (etape 4) |
| Endpoints API | CDC 14.2 | Routes FastAPI (etapes 6-7) |

---

*Extraction realisee a l'etape 1 - sera completee des reception des pages 10-46.*

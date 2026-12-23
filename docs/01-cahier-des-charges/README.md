# Cahier des charges - Reference officielle

## Document source
- **Fichier** : `cdc-emso-2026-2027.pdf`
- **Etablissement** : EMSI Tangier
- **Realise par** : Mohamed Hajjaj
- **Encadre par** : Bazza Houssam
- **Annee universitaire** : 2026-2027
- **Version** : 1.0

## Statut de la presente etape

Le CDC PDF est la **source de verite unique** du projet. Aucune decision
technique, aucun identifiant (EF-XX, RM-XX, UC-XX) ne peut contredire ce
document.

## Sections integralement disponibles (pages 1-9)

- 4. Introduction
- 5. Presentation generale (devise MAD, fuseau Africa/Casablanca)
- 6. Acteurs et parties prenantes
- 7.1 Authentication et comptes -> EF-01 a EF-05
- 7.2 Catalogue -> EF-06 a EF-09

## Sections a completer (pages 10-46)

- 7.3 Stock (EF-10+)
- 7.4 Commandes clients
- 7.5 Approvisionnement
- 7.6 Pilotage et exports
- 7.7 Chatbot
- 7.8 Synthese des priorites
- 8. Cas d'utilisation (liste + diagrammes)
- 9. Regles metier (RM-01 a RM-XX completes)
- 10. Matrice des droits
- 11. Besoins non fonctionnels
- 12. Architecture technique
- 13. Modele de donnees
- 14. Interfaces externes
- 17. Planning et phasage

## Decisions techniques actees par le CDC

| Decision | Reference CDC |
|---|---|
| Devise MAD | 5.2 |
| Fuseau Africa/Casablanca | 5.2 |
| Duree 12 semaines | 5.3.3 |
| Chatbot **lecture seule** en v1 | 4.5 |
| Decrement stock a la validation commande client | H-02 |
| Increment stock a la confirmation de reception | H-03 |
| Compte fournisseur cree par l'admin | H-04 |
| Livraisons partielles hors perimetre | H-05 |
| Volumetrie : 50 users / 5000 produits / 50000 mouvements | H-06 |
| LLM doit supporter function calling | H-07 |
| Cadre legal : loi 09-08 (Maroc), CNDP | 5.3.2 |

## Convention de nommage

- **EF-XX** : exigence fonctionnelle (source : CDC section 7)
- **ENF-XX** : exigence non fonctionnelle (source : CDC section 11)
- **RM-XX** : regle metier (source : CDC section 9)
- **UC-XX** : cas d'utilisation (source : CDC section 8)
- **H-XX** : hypothese (source : CDC section 5.4)
- **OBJ-XX** : objectif (source : CDC section 4.3)

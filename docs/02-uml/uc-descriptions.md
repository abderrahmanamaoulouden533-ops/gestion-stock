# Descriptions detaillees des cas d utilisation critiques

## UC-12 / EF-12 - Entree de stock

- Acteur : Administrateur
- Preconditions : produit actif ; admin authentifie
- Scenario nominal :
  1. Admin saisit produit, quantite (> 0), motif
  2. Transaction + verrou ligne produit (SELECT FOR UPDATE)
  3. Creation mouvement ENTREE
  4. Increment quantite_stock
  5. Recalcul alerte de rupture (RM-15)
  6. Commit + 201
- Alternatif : quantite <= 0 -> 422
- Postcondition : mouvement trace, stock a jour

## UC-13 / EF-13 - Sortie de stock

- Acteur : Administrateur
- Scenario nominal :
  1. Admin saisit produit, quantite (> 0), motif
  2. Transaction + verrou ligne
  3. Controle RM-16 : quantite_stock >= quantite
  4. Creation mouvement SORTIE
  5. Decrement stock
  6. Recalcul alerte
  7. Commit
- Alternatif : quantite > stock -> 409
- Postcondition : stock jamais negatif (RM-14)

## UC-14 / EF-14 - Ajustement d inventaire

- Acteur : Administrateur
- Scenario nominal :
  1. Admin saisit quantite constatee + motif obligatoire
  2. Transaction + verrou ligne
  3. delta = quantite_constatee - stock_actuel
  4. Mouvement AJUSTEMENT avec delta
  5. Stock = quantite constatee
  6. Commit
- Alternatif : motif vide -> 422

## UC-16 / EF-XX - Passer une commande (deduit)

- Acteur : Client
- Scenario nominal (conforme H-02) :
  1. Client selectionne produits + quantites
  2. Creation commande statut EN_ATTENTE
  3. Lignes avec prix unitaire fige
  4. AUCUN decrement de stock
  5. 201 avec numero commande
- Alternatif : produit supprime ou quantite <= 0 -> 422

## UC-19 / EF-XX - Valider une commande (deduit)

- Acteur : Administrateur
- Scenario nominal :
  1. Transaction globale
  2. Pour chaque ligne : verifier stock >= quantite
  3. Creer mouvement SORTIE
  4. Decrement stock
  5. Statut = VALIDEE
  6. Commit
- Alternatif : une ligne echoue -> rollback complet, 409
- Postcondition : stock decremente

## UC-22 / EF-XX - Repondre a une demande appro (deduit)

- Acteur : Fournisseur destinataire
- Scenario nominal :
  1. Fournisseur saisit ACCEPTEE (delai + prix) ou REFUSEE (motif)
  2. Statut mis a jour
  3. Admin voit la reponse
- Alternatif : demande d un autre fournisseur -> 403

## UC-24 / EF-XX - Confirmer reception (deduit)

- Acteur : Administrateur
- Scenario nominal :
  1. Transaction globale
  2. Mouvement ENTREE pour chaque ligne
  3. Increment stock
  4. Statut = RECUE
  5. Commit

## UC-30 / EF-XX - Chatbot (confirme : CDC 4.5)

- Acteur : Utilisateur authentifie
- Preconditions : session valide ; identite et role issus du JWT
- Scenario nominal :
  1. Question en francais
  2. Serveur construit contexte + fonctions par role
  3. LLM choisit 0..N fonctions
  4. Serveur execute avec droits du role
  5. LLM formule la reponse
  6. LECTURE SEULE (CDC 4.5)
- Alternatif : aucune fonction -> je ne dispose pas de cette donnee

# Diagrammes de sequence

## SEQ-01 - Entree de stock (EF-12)

~~~mermaid
sequenceDiagram
    actor A as Administrateur
    participant API as FastAPI
    participant DB as PostgreSQL
    A->>API: POST /mouvements ENTREE
    API->>API: Auth + role ADMIN
    API->>DB: BEGIN + SELECT FOR UPDATE
    API->>DB: INSERT mouvement ENTREE
    API->>DB: UPDATE produits stock += quantite
    API->>DB: COMMIT
    API-->>A: 201
~~~

## SEQ-02 - Sortie de stock (EF-13)

~~~mermaid
sequenceDiagram
    actor A as Administrateur
    participant API as FastAPI
    participant DB as PostgreSQL
    A->>API: POST /mouvements SORTIE
    API->>DB: BEGIN + SELECT FOR UPDATE
    alt stock < quantite
        API-->>A: 409 Stock insuffisant
        API->>DB: ROLLBACK
    else stock suffisant
        API->>DB: INSERT mouvement SORTIE
        API->>DB: UPDATE produits stock -= quantite
        API->>DB: COMMIT
        API-->>A: 201
    end
~~~

## SEQ-03 - Passer commande (H-02)

~~~mermaid
sequenceDiagram
    actor C as Client
    participant API as FastAPI
    participant DB as PostgreSQL
    C->>API: POST /commandes
    API->>API: Auth + role CLIENT
    API->>DB: BEGIN
    API->>DB: INSERT commande EN_ATTENTE
    API->>DB: INSERT lignes prix fige
    Note over API,DB: AUCUN decrement H-02
    API->>DB: COMMIT
    API-->>C: 201
~~~

## SEQ-04 - Valider commande (H-02)

~~~mermaid
sequenceDiagram
    actor A as Administrateur
    participant API as FastAPI
    participant DB as PostgreSQL
    A->>API: POST /commandes/{id}/valider
    API->>DB: BEGIN
    loop chaque ligne
        API->>DB: SELECT produit FOR UPDATE
        alt stock < quantite
            API->>DB: ROLLBACK
            API-->>A: 409
        else
            API->>DB: INSERT mouvement SORTIE
            API->>DB: UPDATE produits stock -= quantite
        end
    end
    API->>DB: UPDATE commande VALIDEE
    API->>DB: COMMIT
    API-->>A: 200
~~~

## SEQ-05 - Demande appro (deduit)

~~~mermaid
sequenceDiagram
    actor A as Administrateur
    actor F as Fournisseur
    participant API as FastAPI
    participant DB as PostgreSQL
    A->>API: POST /demandes-appro
    API->>DB: INSERT demande ENVOYEE
    API-->>A: 201
    F->>API: POST /demandes-appro/{id}/repondre
    API->>DB: UPDATE statut ACCEPTEE ou REFUSEE
    API-->>F: 200
    F->>API: POST /demandes-appro/{id}/expedier
    API->>DB: UPDATE statut EXPEDIEE
    A->>API: POST /demandes-appro/{id}/recevoir
    API->>DB: BEGIN
    API->>DB: Mouvement ENTREE par ligne
    API->>DB: UPDATE stock += quantite
    API->>DB: UPDATE statut RECUE
    API->>DB: COMMIT
    API-->>A: 200
~~~

## SEQ-06 - Chatbot lecture seule (CDC 4.5)

~~~mermaid
sequenceDiagram
    actor U as Utilisateur
    participant API as FastAPI
    participant FN as Fonctions
    participant LLM as Fournisseur LLM
    participant DB as PostgreSQL
    U->>API: POST /chat
    API->>API: Identite + role depuis JWT
    API->>API: Fonctions autorisees par role
    API->>LLM: message + tools
    LLM-->>API: tool_call
    API->>FN: Executer avec role
    FN->>DB: SELECT lecture seule
    DB-->>FN: resultat
    FN-->>API: resultat
    API->>LLM: resultats
    LLM-->>API: reponse FR
    API-->>U: reponse
    Note over API,LLM: AUCUNE ecriture CDC 4.5
~~~

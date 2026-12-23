# Cycles de vie

## Commande client

~~~mermaid
stateDiagram-v2
    [*] --> EN_ATTENTE : Client passe commande
    EN_ATTENTE --> VALIDEE : Admin valide
    EN_ATTENTE --> REFUSEE : Admin refuse
    EN_ATTENTE --> ANNULEE : Client annule
    VALIDEE --> [*]
    REFUSEE --> [*]
    ANNULEE --> [*]
~~~

## Demande d approvisionnement

~~~mermaid
stateDiagram-v2
    [*] --> ENVOYEE : Admin cree
    ENVOYEE --> ACCEPTEE : Fournisseur accepte
    ENVOYEE --> REFUSEE : Fournisseur refuse
    ACCEPTEE --> EXPEDIEE : Fournisseur expedie
    EXPEDIEE --> RECUE : Admin receptionne
    REFUSEE --> [*]
    RECUE --> [*]
~~~

## Mouvement de stock

~~~mermaid
stateDiagram-v2
    [*] --> ENREGISTRE
    ENREGISTRE --> [*]
~~~

Append-only, jamais modifie ni supprime.

## Alerte de rupture (derivee)

~~~mermaid
stateDiagram-v2
    [*] --> NORMALE : stock > seuil_min
    NORMALE --> RUPTURE : stock <= seuil_min
    RUPTURE --> NORMALE : stock > seuil_min
~~~

Non stockee, calculee a la lecture.

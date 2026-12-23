# Diagramme de cas d'utilisation

Source : CDC pages 1-10 (confirme) + hypotheses H-01 a H-07 (deduit)

## Acteurs

- Visiteur (non authentifie)
- Utilisateur (abstrait : Administrateur | Client | Fournisseur)
- Service LLM (systeme externe)

## Diagramme

~~~mermaid
flowchart LR
    Visiteur([Visiteur])
    Utilisateur([Utilisateur])
    Admin([Administrateur])
    Client([Client])
    Fournisseur([Fournisseur])
    LLM([Service LLM])

    subgraph Auth["7.1 Auth"]
        UC01[EF-01 S inscrire]
        UC02[EF-02 Se connecter]
        UC03[EF-03 Se deconnecter]
        UC04[EF-04 Profil]
        UC05[EF-05 Gerer utilisateurs]
    end
    subgraph Cat["7.2 Catalogue"]
        UC06[EF-06 Categories]
        UC07[EF-07 Creer produit]
        UC08[EF-08 Modifier produit]
        UC09[EF-09 Supprimer produit]
        UC10[EF-10 Consulter catalogue]
        UC11[EF-11 Rechercher filtrer]
    end
    subgraph Stock["7.3 Stock"]
        UC12[EF-12 Entree]
        UC13[EF-13 Sortie]
        UC14[EF-14 Ajustement]
        UC15[EF-XX Historique]
    end
    subgraph Cmd["7.4 Commandes"]
        UC16[EF-XX Passer commande]
        UC17[EF-XX Suivre commandes]
        UC18[EF-XX Annuler]
        UC19[EF-XX Valider]
        UC20[EF-XX Refuser]
    end
    subgraph Appro["7.5 Approvisionnement"]
        UC21[EF-XX Creer demande]
        UC22[EF-XX Repondre]
        UC23[EF-XX Expedier]
        UC24[EF-XX Recevoir]
        UC25[EF-XX Produits proposes]
    end
    subgraph Pilot["7.6 Pilotage"]
        UC26[EF-XX Dashboard]
        UC27[EF-XX Alertes]
        UC28[EF-XX Export CSV]
        UC29[EF-XX Export PDF]
    end
    subgraph Chat["7.7 Chatbot"]
        UC30[EF-XX Chatbot LECTURE SEULE]
    end

    Visiteur --> UC01
    Visiteur --> UC02
    Utilisateur --> UC02
    Utilisateur --> UC03
    Utilisateur --> UC04
    Admin --> UC05
    Admin --> UC06
    Admin --> UC07
    Admin --> UC08
    Admin --> UC09
    Admin --> UC10
    Admin --> UC11
    Admin --> UC12
    Admin --> UC13
    Admin --> UC14
    Admin --> UC15
    Admin --> UC19
    Admin --> UC20
    Admin --> UC21
    Admin --> UC24
    Admin --> UC26
    Admin --> UC27
    Admin --> UC28
    Admin --> UC29
    Client --> UC10
    Client --> UC11
    Client --> UC16
    Client --> UC17
    Client --> UC18
    Client --> UC26
    Client --> UC30
    Fournisseur --> UC10
    Fournisseur --> UC11
    Fournisseur --> UC22
    Fournisseur --> UC23
    Fournisseur --> UC25
    Fournisseur --> UC26
    Fournisseur --> UC30
    Admin --> UC30
    UC30 -.-> LLM

    classDef confirmed fill:#d4edda,stroke:#155724
    classDef deduced fill:#fff3cd,stroke:#856404
    class UC01,UC02,UC03,UC04,UC05,UC06,UC07,UC08,UC09,UC10,UC11,UC12,UC13,UC14 confirmed
    class UC15,UC16,UC17,UC18,UC19,UC20,UC21,UC22,UC23,UC24,UC25,UC26,UC27,UC28,UC29,UC30 deduced
~~~

Legende : vert = confirme (pages 1-10), jaune = deduit (a valider).

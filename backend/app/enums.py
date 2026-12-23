from enum import Enum


class RoleUtilisateur(str, Enum):
    ADMIN = "ADMIN"
    CLIENT = "CLIENT"
    FOURNISSEUR = "FOURNISSEUR"


class TypeMouvement(str, Enum):
    ENTREE = "ENTREE"
    SORTIE = "SORTIE"
    AJUSTEMENT = "AJUSTEMENT"


class StatutCommande(str, Enum):
    EN_ATTENTE = "EN_ATTENTE"
    VALIDEE = "VALIDEE"
    REFUSEE = "REFUSEE"
    ANNULEE = "ANNULEE"


class StatutDemandeAppro(str, Enum):
    ENVOYEE = "ENVOYEE"
    ACCEPTEE = "ACCEPTEE"
    REFUSEE = "REFUSEE"
    EXPEDIEE = "EXPEDIEE"
    RECUE = "RECUE"

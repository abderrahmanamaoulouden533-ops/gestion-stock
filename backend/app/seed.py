from datetime import datetime, timezone
from decimal import Decimal

from app.database import SessionLocal
from app.enums import (
    RoleUtilisateur,
    TypeMouvement,
    StatutCommande,
    StatutDemandeAppro,
)
from app.models import (
    Utilisateur,
    Categorie,
    Produit,
    Mouvement,
    Commande,
    LigneCommande,
    DemandeAppro,
    LigneAppro,
    FournisseurProduit,
)
from app.security import hash_password


def seed():
    db = SessionLocal()
    try:
        if db.query(Utilisateur).filter_by(email="admin@stock.ma").first():
            print("Seed deja applique - skip")
            return

        print("Application du seed...")

        # --- Utilisateurs ---
        admin = Utilisateur(
            email="admin@stock.ma",
            mot_de_passe_hash=hash_password("Admin@123"),
            nom="Administrateur",
            telephone="+212600000001",
            adresse="Casablanca, Maroc",
            role=RoleUtilisateur.ADMIN,
        )
        db.add(admin)

        client1 = Utilisateur(
            email="client1@stock.ma",
            mot_de_passe_hash=hash_password("Client@123"),
            nom="Ahmed Bennani",
            telephone="+212600000002",
            adresse="Rabat, Maroc",
            role=RoleUtilisateur.CLIENT,
        )
        client2 = Utilisateur(
            email="client2@stock.ma",
            mot_de_passe_hash=hash_password("Client@123"),
            nom="Fatima Zahra El Idrissi",
            telephone="+212600000003",
            adresse="Tanger, Maroc",
            role=RoleUtilisateur.CLIENT,
        )
        db.add_all([client1, client2])

        fourn1 = Utilisateur(
            email="fournisseur1@stock.ma",
            mot_de_passe_hash=hash_password("Fourn@123"),
            nom="Tech Distribution SARL",
            telephone="+212600000004",
            adresse="Casablanca, Maroc",
            role=RoleUtilisateur.FOURNISSEUR,
        )
        fourn2 = Utilisateur(
            email="fournisseur2@stock.ma",
            mot_de_passe_hash=hash_password("Fourn@123"),
            nom="Bureau Plus SA",
            telephone="+212600000005",
            adresse="Marrakech, Maroc",
            role=RoleUtilisateur.FOURNISSEUR,
        )
        db.add_all([fourn1, fourn2])
        db.flush()

        # --- Categories ---
        cats = {
            "Informatique": Categorie(nom="Informatique"),
            "Bureautique": Categorie(nom="Bureautique"),
            "Mobilier": Categorie(nom="Mobilier"),
            "Papeterie": Categorie(nom="Papeterie"),
            "Accessoires": Categorie(nom="Accessoires"),
        }
        for c in cats.values():
            db.add(c)
        db.flush()

        # --- Produits ---
        produits_data = [
            ("INFO-001", "PC Portable Dell XPS 15", "Informatique", Decimal("18000.00"), 3),
            ("INFO-002", "Souris Logitech MX Master", "Informatique", Decimal("800.00"), 10),
            ("INFO-003", "Clavier mecanique Keychron K2", "Informatique", Decimal("1200.00"), 5),
            ("INFO-004", "Ecran 27 pouces LG UltraFine", "Informatique", Decimal("3500.00"), 4),
            ("BUREAU-001", "Imprimante HP LaserJet Pro", "Bureautique", Decimal("2800.00"), 3),
            ("BUREAU-002", "Scanner Canon DR-C230", "Bureautique", Decimal("4200.00"), 2),
            ("BUREAU-003", "Toner HP 26A", "Bureautique", Decimal("650.00"), 15),
            ("MOB-001", "Bureau ergonomique 140cm", "Mobilier", Decimal("2200.00"), 2),
            ("MOB-002", "Chaise Herman Miller Aeron", "Mobilier", Decimal("9500.00"), 2),
            ("MOB-003", "Armoire metallique 3 tiroirs", "Mobilier", Decimal("1800.00"), 3),
            ("PAP-001", "Cahier A4 200 pages", "Papeterie", Decimal("35.00"), 50),
            ("PAP-002", "Stylo bille bleu (x10)", "Papeterie", Decimal("20.00"), 100),
            ("PAP-003", "Classeur a levier A4", "Papeterie", Decimal("45.00"), 30),
            ("ACC-001", "Cable HDMI 2m", "Accessoires", Decimal("60.00"), 25),
            ("ACC-002", "Adaptateur USB-C multi-ports", "Accessoires", Decimal("350.00"), 10),
            ("ACC-003", "Sac a dos antivol 15 pouces", "Accessoires", Decimal("450.00"), 8),
        ]

        produits = {}
        for ref, des, cat_nom, prix, seuil in produits_data:
            p = Produit(
                reference=ref,
                designation=des,
                categorie_id=cats[cat_nom].id,
                prix_vente=prix,
                quantite_stock=0,  # demarre a 0, sera incremente par mouvements
                seuil_min=seuil,
            )
            db.add(p)
            produits[ref] = p
        db.flush()

        # --- Mouvements ENTREE initiaux ---
        for ref, prod in produits.items():
            qte_init = 50 if "PAP" in ref else 20
            db.add(Mouvement(
                produit_id=prod.id,
                type=TypeMouvement.ENTREE,
                quantite=qte_init,
                delta=qte_init,
                motif="Stock initial",
                cree_par=admin.id,
            ))
            prod.quantite_stock = qte_init

        # Un produit volontairement en rupture pour la demo
        db.add(Mouvement(
            produit_id=produits["MOB-002"].id,
            type=TypeMouvement.SORTIE,
            quantite=18,
            delta=-18,
            motif="Ventes de lancement",
            cree_par=admin.id,
        ))
        produits["MOB-002"].quantite_stock = 2  # 20 - 18 = 2 (seuil=2 -> en alerte)

        # --- FournisseurProduit ---
        for ref, prod in list(produits.items())[:8]:
            db.add(FournisseurProduit(fournisseur_id=fourn1.id, produit_id=prod.id))
        for ref, prod in list(produits.items())[8:]:
            db.add(FournisseurProduit(fournisseur_id=fourn2.id, produit_id=prod.id))

        # --- Commandes clients ---
        cmd1 = Commande(
            numero="CMD-2026-00001",
            client_id=client1.id,
            statut=StatutCommande.EN_ATTENTE,
        )
        db.add(cmd1)
        db.flush()
        db.add(LigneCommande(
            commande_id=cmd1.id,
            produit_id=produits["INFO-002"].id,
            quantite=3,
            prix_unitaire=produits["INFO-002"].prix_vente,
        ))
        db.add(LigneCommande(
            commande_id=cmd1.id,
            produit_id=produits["PAP-001"].id,
            quantite=10,
            prix_unitaire=produits["PAP-001"].prix_vente,
        ))

        cmd2 = Commande(
            numero="CMD-2026-00002",
            client_id=client2.id,
            statut=StatutCommande.EN_ATTENTE,
        )
        db.add(cmd2)
        db.flush()
        db.add(LigneCommande(
            commande_id=cmd2.id,
            produit_id=produits["ACC-002"].id,
            quantite=2,
            prix_unitaire=produits["ACC-002"].prix_vente,
        ))

        # --- Demande d appro ---
        dem1 = DemandeAppro(
            numero="APP-2026-00001",
            fournisseur_id=fourn1.id,
            statut=StatutDemandeAppro.ENVOYEE,
        )
        db.add(dem1)
        db.flush()
        db.add(LigneAppro(
            demande_id=dem1.id,
            produit_id=produits["INFO-001"].id,
            quantite=10,
        ))
        db.add(LigneAppro(
            demande_id=dem1.id,
            produit_id=produits["INFO-004"].id,
            quantite=5,
        ))

        db.commit()
        print("Seed applique avec succes")
        print("Comptes:")
        print("  admin@stock.ma / Admin@123")
        print("  client1@stock.ma / Client@123")
        print("  client2@stock.ma / Client@123")
        print("  fournisseur1@stock.ma / Fourn@123")
        print("  fournisseur2@stock.ma / Fourn@123")
    except Exception as e:
        db.rollback()
        print(f"Erreur: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()

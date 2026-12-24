def test_cycle_appro_incremente_stock(
    client, admin_headers, fournisseur_headers, sample_produit, db
):
    from app.models import Utilisateur

    fourn = db.query(Utilisateur).filter_by(email="fourn@test.ma").first()
    assert fourn is not None
    pid = sample_produit["id"]

    # Admin cree la demande
    r = client.post(
        "/demandes-appro",
        headers=admin_headers,
        json={
            "fournisseur_id": fourn.id,
            "lignes": [{"produit_id": pid, "quantite": 5}],
        },
    )
    assert r.status_code in (200, 201), r.text
    demande = r.json()

    # Fournisseur accepte
    r2 = client.post(
        f"/demandes-appro/{demande['id']}/repondre",
        headers=fournisseur_headers,
        json={"decision": "ACCEPTEE", "delai_propose": "3 jours", "prix_propose": 100},
    )
    assert r2.status_code in (200, 201), r2.text

    # Fournisseur expedie
    r3 = client.post(
        f"/demandes-appro/{demande['id']}/expedier", headers=fournisseur_headers
    )
    assert r3.status_code in (200, 201), r3.text

    # Admin confirme reception -> incremente le stock (H-03)
    r4 = client.post(
        f"/demandes-appro/{demande['id']}/recevoir", headers=admin_headers
    )
    assert r4.status_code in (200, 201), r4.text

    g = client.get(f"/produits/{pid}", headers=admin_headers)
    assert g.json()["quantite_stock"] == 15
def test_creation_commande_ne_decremente_pas(client, client_headers, admin_headers, sample_produit):
    pid = sample_produit["id"]
    r = client.post(
        "/commandes",
        headers=client_headers,
        json={"lignes": [{"produit_id": pid, "quantite": 3}]},
    )
    assert r.status_code in (200, 201), r.text
    cmd = r.json()

    # Stock inchange apres creation (H-02)
    g = client.get(f"/produits/{pid}", headers=admin_headers)
    assert g.json()["quantite_stock"] == 10

    # Validation par admin -> decrement
    v = client.post(f"/commandes/{cmd['id']}/valider", headers=admin_headers)
    assert v.status_code in (200, 201), v.text

    g2 = client.get(f"/produits/{pid}", headers=admin_headers)
    assert g2.json()["quantite_stock"] == 7


def test_validation_refusee_si_stock_insuffisant(client, client_headers, admin_headers, sample_produit):
    pid = sample_produit["id"]
    r = client.post(
        "/commandes",
        headers=client_headers,
        json={"lignes": [{"produit_id": pid, "quantite": 50}]},
    )
    assert r.status_code in (200, 201), r.text
    cmd = r.json()

    v = client.post(f"/commandes/{cmd['id']}/valider", headers=admin_headers)
    assert v.status_code in (400, 409, 422), v.text

    # Stock inchange (rollback complet)
    g = client.get(f"/produits/{pid}", headers=admin_headers)
    assert g.json()["quantite_stock"] == 10
def test_sortie_superieure_au_stock_refusee(client, admin_headers, sample_produit):
    pid = sample_produit["id"]
    r = client.post(
        "/mouvements",
        headers=admin_headers,
        json={"produit_id": pid, "type": "SORTIE", "quantite": 999, "motif": "test"},
    )
    assert r.status_code in (400, 409, 422), r.text

    # Stock inchange
    g = client.get(f"/produits/{pid}", headers=admin_headers)
    assert g.status_code == 200
    assert g.json()["quantite_stock"] == 10


def test_sortie_valide_decremente(client, admin_headers, sample_produit):
    pid = sample_produit["id"]
    r = client.post(
        "/mouvements",
        headers=admin_headers,
        json={"produit_id": pid, "type": "SORTIE", "quantite": 4, "motif": "test"},
    )
    assert r.status_code in (200, 201), r.text
    g = client.get(f"/produits/{pid}", headers=admin_headers)
    assert g.json()["quantite_stock"] == 6


def test_entree_incremente(client, admin_headers, sample_produit):
    pid = sample_produit["id"]
    r = client.post(
        "/mouvements",
        headers=admin_headers,
        json={"produit_id": pid, "type": "ENTREE", "quantite": 5, "motif": "reappro"},
    )
    assert r.status_code in (200, 201), r.text
    g = client.get(f"/produits/{pid}", headers=admin_headers)
    assert g.json()["quantite_stock"] == 15
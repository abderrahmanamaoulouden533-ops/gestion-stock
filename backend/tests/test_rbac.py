def test_anonyme_refuse_sur_route_protegee(client):
    r = client.get("/utilisateurs")
    assert r.status_code in (401, 403), r.text


def test_client_refuse_sur_route_admin(client, client_headers):
    r = client.get("/utilisateurs", headers=client_headers)
    assert r.status_code == 403, r.text

    r2 = client.post(
        "/produits",
        headers=client_headers,
        json={
            "reference": "HACK-001",
            "designation": "Hack",
            "categorie_id": 1,
            "prix_vente": 1,
        },
    )
    assert r2.status_code in (403, 422), r2.text


def test_client_refuse_sur_mouvements(client, client_headers):
    r = client.get("/mouvements", headers=client_headers)
    assert r.status_code == 403, r.text
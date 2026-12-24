def test_chat_ne_cree_aucun_mouvement(client, admin_headers):
    before = client.get("/mouvements", headers=admin_headers).json()
    before_count = before["total"] if isinstance(before, dict) and "total" in before else len(before)

    r = client.post(
        "/chat",
        headers=admin_headers,
        json={"message": "Quelles sont les alertes de rupture ?"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["reponse"]

    after = client.get("/mouvements", headers=admin_headers).json()
    after_count = after["total"] if isinstance(after, dict) and "total" in after else len(after)
    assert after_count == before_count


def test_chat_refuse_hors_perimetre(client, admin_headers):
    r = client.post(
        "/chat",
        headers=admin_headers,
        json={"message": "calculer de 1 a 10"},
    )
    assert r.status_code == 200
    rep = r.json()["reponse"].lower()
    assert "perimetre" in rep or "gestion de stock" in rep
    assert "55" not in rep


def test_chat_client_ne_voit_pas_valeur_stock(client, client_headers):
    r = client.post(
        "/chat",
        headers=client_headers,
        json={"message": "Valeur totale du stock"},
    )
    assert r.status_code == 200
    rep = r.json()["reponse"].lower()
    assert "administrateur" in rep or "refuse" in rep or "acces" in rep


def test_chat_anonyme_refuse(client):
    r = client.post("/chat", json={"message": "alertes de rupture"})
    assert r.status_code in (401, 403), r.text
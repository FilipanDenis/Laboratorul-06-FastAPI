"""Cele 11 cazuri din cerință, plus verificări pentru bonusuri și limite.

Rulare: python -m pytest -q
Fiecare test pornește cu DB goală, independent de celelalte teste.
"""

import pytest
from fastapi.testclient import TestClient

from api_iot_denis import DB, app, db_lock


BASE = {
    "dev": "senzor-1",
    "seq": 1,
    "ts": 1762096000,
    "temp": 21.5,
    "hum": 40,
}


@pytest.fixture
def client():
    with db_lock:
        DB.clear()
    with TestClient(app) as test_client:
        yield test_client
    with db_lock:
        DB.clear()


def save(client, **changes):
    payload = {**BASE, **changes}
    response = client.post("/readings", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def save_two(client):
    save(client)
    save(client, seq=2, hum=None)


def test_01_post_salvare_201(client):
    response = client.post("/readings", json=BASE)
    assert response.status_code == 201
    assert response.json() == BASE


def test_02_duplicat_409(client):
    save(client)
    response = client.post("/readings", json=BASE)
    assert response.status_code == 409
    assert "seq=1" in response.json()["detail"]
    assert len(client.get("/devices/senzor-1/readings").json()) == 1


def test_03_temperatura_invalida_422(client):
    response = client.post("/readings", json={**BASE, "seq": 2, "temp": 100})
    assert response.status_code == 422


def test_04_nume_dispozitiv_invalid_422(client):
    response = client.post("/readings", json={**BASE, "dev": "Senzor 1"})
    assert response.status_code == 422


def test_05_umiditate_omisa_201(client):
    payload = {key: value for key, value in BASE.items() if key != "hum"}
    payload["seq"] = 2
    response = client.post("/readings", json=payload)
    assert response.status_code == 201
    assert response.json() == {**payload, "hum": None}


def test_06_lista_ordonata_200(client):
    # Inserarea inversă verifică ordonarea cerută, nu doar ordinea inserării.
    save(client, seq=2, hum=None)
    save(client)
    response = client.get("/devices/senzor-1/readings")
    assert response.status_code == 200
    assert [reading["seq"] for reading in response.json()] == [1, 2]


def test_07_since_1_doar_seq_2(client):
    save_two(client)
    response = client.get("/devices/senzor-1/readings", params={"since": 1})
    assert response.status_code == 200
    assert response.json() == [{**BASE, "seq": 2, "hum": None}]


def test_08_limit_1(client):
    save_two(client)
    response = client.get("/devices/senzor-1/readings", params={"limit": 1})
    assert response.status_code == 200
    assert [reading["seq"] for reading in response.json()] == [1]


def test_09_limit_0_invalid(client):
    save_two(client)
    assert client.get("/devices/senzor-1/readings?limit=0").status_code == 422


def test_10_dispozitiv_necunoscut_404(client):
    save_two(client)
    assert client.get("/devices/necunoscut/readings").status_code == 404


def test_11_parametru_cale_invalid_422(client):
    assert client.get("/devices/ABC/readings").status_code == 422


def test_bonus_min_temp_inainte_de_limitare(client):
    save(client, seq=1, temp=20)
    save(client, seq=3, temp=25)
    save(client, seq=2, temp=23)
    response = client.get(
        "/devices/senzor-1/readings", params={"min_temp": 23, "limit": 1}
    )
    assert response.status_code == 200
    assert [reading["seq"] for reading in response.json()] == [2]


def test_bonus_lista_dispozitivelor(client):
    save_two(client)
    save(client, dev="senzor-2")
    response = client.get("/devices")
    assert response.status_code == 200
    assert response.json() == [
        {"dev": "senzor-1", "count": 2},
        {"dev": "senzor-2", "count": 1},
    ]


def test_acelasi_seq_permis_la_dispozitive_diferite(client):
    save(client)
    save(client, dev="senzor-2")
    assert client.get("/devices/senzor-2/readings").json()[0]["seq"] == 1


def test_seq_zero_salvat_dar_exclus_de_since_zero(client):
    save(client, seq=0)
    response = client.get("/devices/senzor-1/readings?since=0")
    assert response.status_code == 200
    assert response.json() == []

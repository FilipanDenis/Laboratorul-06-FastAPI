# Laboratorul 6 - REST API cu FastAPI

API HTTP pentru salvarea și consultarea citirilor de temperatură și umiditate
ale unor senzori IoT. Citirile sunt validate cu Pydantic și păstrate într-un
dicționar în memoria procesului.

## Fișiere

| Fișier sau director | Conținut |
|---|---|
| `api_iot_denis.py` | Aplicația FastAPI |
| `requirements.txt` | Pachetele Python necesare |
| `test_api_iot_denis.py` | Cele 11 cazuri din cerință și patru verificări suplimentare |
| [Laboratorul_06_FastAPI.pdf](Laboratorul_06_FastAPI.pdf) | PDF cu capturile rulării manuale |
| `capturi/` | Capturile originale din PDF |
| [TESTARE.md](TESTARE.md) | Rezultate și delimitarea verificărilor manuale de cele automate |

## Pornire

Din directorul proiectului, cu Python 3.10 sau mai nou:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn api_iot_denis:app --reload
```

Documentație interactivă: http://127.0.0.1:8000/docs

Verificarea serviciului: http://127.0.0.1:8000/health

Aplicația se numește `api_iot_denis.py`; de aceea comanda folosește
`api_iot_denis:app`. Dacă este solicitat exact numele `hello.py`, o copie
redenumită se pornește cu `python -m uvicorn hello:app --reload`.

## Funcționalități

| Endpoint | Rol |
|---|---|
| `GET /health` | Starea serviciului |
| `POST /readings` | Salvează o citire și răspunde cu 201 |
| `GET /devices/{dev_id}/readings` | Selectează citirile dispozitivului, le filtrează, ordonează și limitează |
| `GET /devices` | Bonus: dispozitivele și numărul citirilor lor |

Modelul `Reading` păstrează regulile din cerință:

- `dev`: 1-32 de caractere, numai a-z, 0-9 și cratimă;
- `seq`: întreg, cel puțin zero;
- `ts`: secunde Unix, strict mai mare decât 1600000000;
- `temp`: de la -40 la 85 °C, inclusiv;
- `hum`: opțional, null sau valoare de la 0 la 100%, inclusiv.

Parametrul `since` este un număr de ordine. Sunt selectate numai citirile
cu `seq > since`, în ordine crescătoare după `seq`. `limit` este între
1 și 100. Bonusul `min_temp` păstrează temperaturile de cel puțin valoarea
solicitată. Filtrarea și ordonarea precedă limitarea.

Același `seq` pentru același dispozitiv produce 409. Un dispozitiv fără
citiri produce 404. Datele sau parametrii invalizi produc 422 la server.
Un dispozitiv existent, fără rezultate după filtrare, primește 200 și `[]`.

Datele se pierd la repornire și la reîncărcarea aplicației. Pentru acest
dicționar în memorie se folosește un singur proces worker. Lock-ul
coordonează accesul firelor la dicționar.

## Captura solicitată pentru testul 7

Sunt salvate două citiri pentru `senzor-1`. Cererea:

```http
GET /devices/senzor-1/readings?since=1&limit=10
```

returnează codul 200 și numai citirea cu `seq: 2`:

```json
[
  {
    "dev": "senzor-1",
    "seq": 2,
    "ts": 1762096000,
    "temp": 21.5,
    "hum": null
  }
]
```

![Testul 7 - filtrare după numărul de ordine](capturi/07_filtrare_since_1_200.png)

## Verificări

Capturile documentează pornirea serverului și testele manuale 2-8.
Citirea cu `seq: 1` este vizibilă în răspunsurile GET, deși nu este inclusă
o captură separată cu primul POST și codul 201.

La testul 9, Swagger respinge `limit=0` înainte de a trimite cererea.
Captura respectivă arată validarea interfeței; nu este un răspuns HTTP 422
de la server. Testele 10 și 11 nu au capturi din rularea manuală.

Pachetul a fost verificat separat în mediul de pregătire: toate cele
15 teste automate au trecut și cele 11 cereri din fișă au fost executate
cu succes prin HTTP către un server Uvicorn nou pornit. Aceste verificări
sunt detaliate în [TESTARE.md](TESTARE.md).

Testele se pot rula cu:

```bash
python -m pytest -q
```

`TestClient` folosește aplicația în procesul de testare și nu modifică
datele unui server pornit separat în terminal.

## Bonusuri implementate

- Filtrul opțional `min_temp`.
- `GET /devices` cu numărul de citiri pentru fiecare dispozitiv.
- Teste cu `pytest` și `TestClient`.

## Cerința laboratorului

[Fișa oficială L06-FastAPI.pdf](https://cti.ubm.ro/tpi/2026/laboratoare/06-restapi/L06-FastAPI.pdf)

Fișa solicită fișierul aplicației și o captură din `/docs` cu răspunsul
la testul 7. Captura se găsește separat în `capturi/` și la pagina 7 a PDF-ului.

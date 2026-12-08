# Verificări

## Rularea manuală documentată în capturi

| Verificare | Rezultatul vizibil |
|---|---|
| Pornire | Server pornit, `/docs` și `/openapi.json` răspund cu 200 |
| Testul 1 | Citirea `seq: 1` apare în GET; nu este inclusă o captură separată cu POST 201 |
| Testul 2 | 409 pentru citire duplicată |
| Testul 3 | 422 pentru `temp: 100` |
| Testul 4 | 422 pentru `dev: "Senzor 1"` |
| Testul 5 | 201 pentru citirea `seq: 2` fără `hum`; răspunsul conține `hum: null` |
| Testul 6 | 200 cu `seq: 1` și `seq: 2` |
| Testul 7 | 200 cu numai `seq: 2`, folosind `since=1` |
| Testul 8 | 200 cu numai `seq: 1`, folosind `since=0` și `limit=1` |
| Testul 9 | Swagger blochează local `limit=0`; captura nu arată un răspuns HTTP 422 |
| Testele 10-11 | Fără capturi din rularea manuală |

## Verificarea automată a pachetului

Validare efectuată separat, în mediul de pregătire a codului.

- Python 3.12.16
- FastAPI 0.141.1
- Pydantic 2.13.4
- Uvicorn 0.52.1
- HTTPX 0.28.1
- pytest 9.2.0

Rezultat: **15 passed**.

Cele 11 cazuri din fișă sunt incluse în testele 01-11. Celelalte patru
verifică filtrarea `min_temp` înainte de limitare, lista dispozitivelor,
acceptarea aceluiași `seq` la dispozitive diferite și excluderea `seq=0`
prin condiția strictă `seq > since` când `since=0`.

Separat, cele 11 cereri au fost trimise în ordinea din fișă prin HTTP
către un server Uvicorn nou pornit. Codurile obținute au fost:

| Test | Cod |
|---|---|
| 1 | 201 |
| 2 | 409 |
| 3 | 422 |
| 4 | 422 |
| 5 | 201 |
| 6 | 200 |
| 7 | 200 |
| 8 | 200 |
| 9 | 422 |
| 10 | 404 |
| 11 | 422 |

Au fost verificate și conținuturile răspunsurilor pentru listare, filtrare
și limitare, plus `/health`, `/docs` și câmpurile modelului din OpenAPI.

"""Laboratorul 6 TPI - API pentru citiri de la senzori IoT.

Pornire: python -m uvicorn api_iot_denis:app --reload
Documentație interactivă: http://127.0.0.1:8000/docs
"""

from threading import Lock

from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, Field


app = FastAPI(title="TPI IoT API - Denis")
DEV_PATTERN = r"^[a-z0-9-]{1,32}$"


class Reading(BaseModel):
    # 1-32 de caractere: numai litere mici a-z, cifre și cratimă.
    dev: str = Field(pattern=DEV_PATTERN)
    # Număr de ordine întreg, cel puțin zero.
    seq: int = Field(ge=0)
    # Secunde Unix, strict peste prag; respinge multe ceasuri nesetate.
    ts: int = Field(gt=1_600_000_000)
    # Temperatură în grade Celsius, inclusiv capetele -40 și 85.
    temp: float = Field(ge=-40, le=85)
    # Umiditate opțională: null sau valoare între 0 și 100%, inclusiv.
    hum: float | None = Field(default=None, ge=0, le=100)


# Date în memoria acestui proces: dispozitiv -> număr de ordine -> citire.
# Datele se pierd la repornire. Pentru laborator se folosește un singur worker.
DB: dict[str, dict[int, Reading]] = {}
# Protejează operațiile asupra DB când cererile sunt procesate concurent.
db_lock = Lock()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/readings", status_code=201, response_model=Reading)
def create_reading(reading: Reading) -> Reading:
    """Primește JSON validat, respinge duplicatul și salvează citirea."""
    with db_lock:
        device_readings = DB.setdefault(reading.dev, {})
        if reading.seq in device_readings:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Dispozitivul '{reading.dev}' are deja o citire "
                    f"cu seq={reading.seq}."
                ),
            )
        device_readings[reading.seq] = reading
    return reading


@app.get("/devices/{dev_id}/readings", response_model=list[Reading])
def readings(
    dev_id: str = Path(pattern=DEV_PATTERN),
    since: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    min_temp: float | None = Query(default=None),
) -> list[Reading]:
    """Filtrează după seq, opțional după temperatură; sortează și limitează."""
    with db_lock:
        device_readings = DB.get(dev_id)
        if not device_readings:
            raise HTTPException(
                status_code=404,
                detail=f"Nu există citiri pentru dispozitivul '{dev_id}'.",
            )
        saved = list(device_readings.values())

    # since reprezintă un număr de ordine, nu un timestamp.
    filtered = [reading for reading in saved if reading.seq > since]
    # Bonus: elimină temperaturile mai mici decât pragul solicitat.
    if min_temp is not None:
        filtered = [reading for reading in filtered if reading.temp >= min_temp]
    filtered.sort(key=lambda reading: reading.seq)
    return filtered[:limit]


@app.get("/devices")
def devices() -> list[dict[str, str | int]]:
    """Bonus: listează dispozitivele și numărul citirilor pentru fiecare."""
    with db_lock:
        return [
            {"dev": dev_id, "count": len(DB[dev_id])}
            for dev_id in sorted(DB)
        ]

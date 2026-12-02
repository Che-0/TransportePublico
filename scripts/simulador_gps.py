import time
import requests

API_URL = "http://127.0.0.1:8000/api/telemetria/"

# Ajusta estas coordenadas al PuntoChequeo que creaste en el admin
LAT_PUNTO = 19.465979
LON_PUNTO = -99.225288

# Generamos 10 pasos que cruzan exactamente por el punto de chequeo
RECORRIDO = [
    (LAT_PUNTO - 0.0020 + i * 0.0004, LON_PUNTO - 0.0020 + i * 0.0004)
    for i in range(10)
]


def enviar_posicion(unidad: str, lat: float, lon: float, vel: float = 32.0):
    payload = {
        "numero_economico": unidad,
        "latitud": round(lat, 6),
        "longitud": round(lon, 6),
        "velocidad_kmh": vel,
    }
    resp = requests.post(API_URL, json=payload, timeout=5)
    data = resp.json()
    chequeo = data.get("chequeo_registrado")
    if chequeo:
        print(f"[CHEQUEO] {unidad} cruzó {chequeo['punto_chequeo']} -> {chequeo['estado']}")
    else:
        print(f"[GPS] {unidad} @ ({payload['latitud']}, {payload['longitud']})")


if __name__ == "__main__":
    print("Iniciando simulación de ECO-01 y ECO-02...")
    # ECO-02 sale 3 pasos detrás de ECO-01
    for paso in range(len(RECORRIDO) + 3):
        if paso < len(RECORRIDO):
            lat1, lon1 = RECORRIDO[paso]
            enviar_posicion("ECO-01", lat1, lon1)

        if paso >= 3:
            lat2, lon2 = RECORRIDO[paso - 3]
            enviar_posicion("ECO-02", lat2, lon2)

        time.sleep(2)
    print("Simulación terminada.")
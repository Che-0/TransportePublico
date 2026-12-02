import math
from datetime import timedelta
from django.utils import timezone
from monitoreo.models import PuntoChequeo, RegistroPaso, Ubicacion

RADIO_TIERRA_METROS = 6371000
COOLDOWN_SEGUNDOS = 300  # 5 minutos para evitar duplicados en semáforos/tráfico


def calcular_distancia_metros(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calcula la distancia en metros entre dos coordenadas usando la fórmula de Haversine."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return RADIO_TIERRA_METROS * c


def clasificar_intervalo(intervalo_segundos: int, objetivo_minutos: int) -> str:
    """Clasifica el estado de la unidad según el intervalo objetivo de la ruta."""
    objetivo_seg = objetivo_minutos * 60
    if intervalo_segundos < objetivo_seg * 0.6:
        return RegistroPaso.EstadoIntervalo.PEGADO
    if intervalo_segundos > objetivo_seg * 1.4:
        return RegistroPaso.EstadoIntervalo.ATRASADO
    return RegistroPaso.EstadoIntervalo.EN_TIEMPO


def evaluar_geocercas(ubicacion: Ubicacion) -> RegistroPaso | None:
    """
    Evalúa si una ubicación recién guardada cayó dentro de algún punto de chequeo
    de la ruta de la unidad. Si es así, registra el paso y calcula el intervalo.
    """
    unidad = ubicacion.unidad
    ruta = unidad.ruta
    ahora = ubicacion.timestamp or timezone.now()

    puntos = PuntoChequeo.objects.filter(ruta=ruta)

    for punto in puntos:
        distancia = calcular_distancia_metros(
            ubicacion.latitud, ubicacion.longitud,
            punto.latitud, punto.longitud
        )

        if distancia > punto.radio_metros:
            continue

        # 1. Anti-duplicados: verificar si esta misma unidad ya registró paso hace poco
        limite_cooldown = ahora - timedelta(seconds=COOLDOWN_SEGUNDOS)
        ya_registrado = RegistroPaso.objects.filter(
            unidad=unidad,
            punto_chequeo=punto,
            hora_paso__gte=limite_cooldown
        ).exists()

        if ya_registrado:
            return None

        # 2. Buscar el último paso de OTRA unidad en este mismo punto (últimas 3 horas)
        ventana_referencia = ahora - timedelta(hours=3)
        paso_anterior = (
            RegistroPaso.objects.filter(
                punto_chequeo=punto,
                hora_paso__gte=ventana_referencia
            )
            .exclude(unidad=unidad)
            .order_by('-hora_paso')
            .first()
        )

        intervalo_segundos = None
        estado = RegistroPaso.EstadoIntervalo.SIN_REFERENCIA

        if paso_anterior:
            diferencia = ahora - paso_anterior.hora_paso
            intervalo_segundos = int(diferencia.total_seconds())
            estado = clasificar_intervalo(intervalo_segundos, ruta.intervalo_objetivo_min)

        # 3. Guardar el registro del "checador virtual"
        return RegistroPaso.objects.create(
            unidad=unidad,
            punto_chequeo=punto,
            intervalo_segundos=intervalo_segundos,
            estado=estado
        )

    return None
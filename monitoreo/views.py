from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Ubicacion
from .serializers import TelemetriaInputSerializer, RegistroPasoSerializer
from .services.geofencing import evaluar_geocercas

from django.shortcuts import render
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Unidad, PuntoChequeo, Ubicacion, RegistroPaso
from .serializers import TelemetriaInputSerializer, RegistroPasoSerializer
from .services.geofencing import evaluar_geocercas

class TelemetriaAPIView(APIView):
    authentication_classes = []  # Evita que choque con la cookie de /admin/ (CSRF)
    permission_classes = []
    def post(self, request):
        serializer = TelemetriaInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        unidad = data['numero_economico']  # El validador ya devolvió la instancia de Unidad

        ubicacion = Ubicacion.objects.create(
            unidad=unidad,
            latitud=data['latitud'],
            longitud=data['longitud'],
            velocidad_kmh=data['velocidad_kmh'],
        )

        registro_paso = evaluar_geocercas(ubicacion)

        respuesta = {
            "status": "ok",
            "unidad": unidad.numero_economico,
            "ubicacion_id": ubicacion.id,
            "chequeo_registrado": RegistroPasoSerializer(registro_paso).data if registro_paso else None,
        }
        return Response(respuesta, status=status.HTTP_201_CREATED)
    



class EstadoMapaAPIView(APIView):
    """Devuelve geocercas, última ubicación por unidad y últimos pasos registrados."""
    def get(self, request):
        puntos = list(
            PuntoChequeo.objects.select_related('ruta').values(
                'id', 'nombre', 'orden', 'latitud', 'longitud', 'radio_metros', 'ruta__nombre'
            )
        )

        unidades_activas = Unidad.objects.filter(activa=True).select_related('ruta')
        unidades_data = []
        for u in unidades_activas:
            ultima = u.ubicaciones.first()  # Ya está ordenado por -timestamp en Meta
            if ultima:
                unidades_data.append({
                    'numero_economico': u.numero_economico,
                    'ruta': u.ruta.nombre,
                    'latitud': ultima.latitud,
                    'longitud': ultima.longitud,
                    'velocidad_kmh': ultima.velocidad_kmh,
                    'timestamp': ultima.timestamp.strftime('%H:%M:%S'),
                })

        ultimos_pasos = RegistroPaso.objects.select_related('unidad', 'punto_chequeo')[:15]

        return Response({
            'puntos_chequeo': puntos,
            'unidades': unidades_data,
            'registros_paso': RegistroPasoSerializer(ultimos_pasos, many=True).data,
        })


def dashboard_view(request):
    return render(request, 'monitoreo/dashboard.html')


def emisor_view(request):
    unidades = Unidad.objects.filter(activa=True).select_related('ruta')
    return render(request, 'monitoreo/emisor.html', {'unidades': unidades})
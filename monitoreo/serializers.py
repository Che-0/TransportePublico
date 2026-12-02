from rest_framework import serializers
from .models import Unidad, Ubicacion, RegistroPaso


class TelemetriaInputSerializer(serializers.Serializer):
    numero_economico = serializers.CharField(max_length=30)
    latitud = serializers.FloatField(min_value=-90.0, max_value=90.0)
    longitud = serializers.FloatField(min_value=-180.0, max_value=180.0)
    velocidad_kmh = serializers.FloatField(min_value=0.0, required=False, default=0.0)

    def validate_numero_economico(self, value):
        try:
            unidad = Unidad.objects.select_related('ruta').get(
                numero_economico=value,
                activa=True
            )
        except Unidad.DoesNotExist:
            raise serializers.ValidationError("Unidad no encontrada o inactiva.")
        return unidad


class RegistroPasoSerializer(serializers.ModelSerializer):
    unidad = serializers.CharField(source='unidad.numero_economico', read_only=True)
    punto_chequeo = serializers.CharField(source='punto_chequeo.nombre', read_only=True)

    class Meta:
        model = RegistroPaso
        fields = ['id', 'unidad', 'punto_chequeo', 'hora_paso', 'intervalo_segundos', 'estado']
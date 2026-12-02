from django.contrib import admin
from .models import Ruta, Unidad, PuntoChequeo, Ubicacion, RegistroPaso


@admin.register(Ruta)
class RutaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'intervalo_objetivo_min', 'activa')


@admin.register(Unidad)
class UnidadAdmin(admin.ModelAdmin):
    list_display = ('numero_economico', 'ruta', 'activa')
    list_filter = ('ruta', 'activa')


@admin.register(PuntoChequeo)
class PuntoChequeoAdmin(admin.ModelAdmin):
    list_display = ('orden', 'nombre', 'ruta', 'latitud', 'longitud', 'radio_metros')
    list_filter = ('ruta',)


@admin.register(Ubicacion)
class UbicacionAdmin(admin.ModelAdmin):
    list_display = ('unidad', 'latitud', 'longitud', 'velocidad_kmh', 'timestamp')
    list_filter = ('unidad',)


@admin.register(RegistroPaso)
class RegistroPasoAdmin(admin.ModelAdmin):
    list_display = ('unidad', 'punto_chequeo', 'hora_paso', 'intervalo_segundos', 'estado')
    list_filter = ('punto_chequeo', 'estado')
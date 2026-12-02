from django.db import models

class Ruta(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField(blank=True)
    intervalo_objetivo_min = models.PositiveIntegerField(
        default=8,
        help_text="Minutos ideales entre una unidad y otra"
    )
    activa = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} (objetivo: {self.intervalo_objetivo_min} min)"


class Unidad(models.Model):
    numero_economico = models.CharField(max_length=30, unique=True)
    ruta = models.ForeignKey(Ruta, on_delete=models.CASCADE, related_name='unidades')
    activa = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.numero_economico} - {self.ruta.nombre}"


class PuntoChequeo(models.Model):
    ruta = models.ForeignKey(Ruta, on_delete=models.CASCADE, related_name='puntos_chequeo')
    nombre = models.CharField(max_length=120)
    orden = models.PositiveIntegerField(help_text="Orden secuencial en el recorrido (1, 2, 3...)")
    latitud = models.FloatField()
    longitud = models.FloatField()
    radio_metros = models.PositiveIntegerField(default=40)

    class Meta:
        ordering = ['ruta', 'orden']
        unique_together = ('ruta', 'orden')

    def __str__(self):
        return f"[{self.orden}] {self.nombre} ({self.ruta.nombre})"


class Ubicacion(models.Model):
    unidad = models.ForeignKey(Unidad, on_delete=models.CASCADE, related_name='ubicaciones')
    latitud = models.FloatField()
    longitud = models.FloatField()
    velocidad_kmh = models.FloatField(default=0.0)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['unidad', '-timestamp']),
        ]

    def __str__(self):
        return f"{self.unidad.numero_economico} @ {self.timestamp:%H:%M:%S}"


class RegistroPaso(models.Model):
    class EstadoIntervalo(models.TextChoices):
        SIN_REFERENCIA = 'SIN_REFERENCIA', 'Primera unidad / Sin referencia'
        PEGADO = 'PEGADO', 'Muy pegado a la unidad anterior'
        EN_TIEMPO = 'EN_TIEMPO', 'En tiempo'
        ATRASADO = 'ATRASADO', 'Atrasado (colgado)'

    unidad = models.ForeignKey(Unidad, on_delete=models.CASCADE, related_name='registros_paso')
    punto_chequeo = models.ForeignKey(PuntoChequeo, on_delete=models.CASCADE, related_name='registros')
    hora_paso = models.DateTimeField(auto_now_add=True)
    intervalo_segundos = models.IntegerField(
        null=True,
        blank=True,
        help_text="Segundos transcurridos desde que pasó la unidad anterior"
    )
    estado = models.CharField(
        max_length=20,
        choices=EstadoIntervalo.choices,
        default=EstadoIntervalo.SIN_REFERENCIA
    )

    class Meta:
        ordering = ['-hora_paso']
        indexes = [
            models.Index(fields=['punto_chequeo', '-hora_paso']),
        ]

    def __str__(self):
        return f"{self.unidad.numero_economico} -> {self.punto_chequeo.nombre} ({self.estado})"
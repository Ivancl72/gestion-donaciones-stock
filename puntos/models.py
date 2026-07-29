from django.db import models
from django.utils import timezone


class TipoPunto(models.TextChoices):
    EMERGENCIA_TEMPORAL = 'emergencia_temporal', 'Emergencia Temporal'
    IGLESIA = 'iglesia', 'Iglesia'
    CONTENEDOR = 'contenedor', 'Contenedor'
    ONG = 'ong', 'ONG'
    PERRERA = 'perrera', 'Perrera/Refugio Animal'
    CENTRO_SALUD = 'centro_salud', 'Centro de Salud'
    ESCUELA = 'escuela', 'Escuela/Colegio'
    POLIDEPORTIVO = 'polideportivo', 'Polideportivo'
    BOMBEROS = 'bomberos', 'Parque de Bomberos'
    POLICIA = 'policia', 'Comisaría'
    AYUNTAMIENTO = 'ayuntamiento', 'Ayuntamiento'
    MERCADO = 'mercado', 'Mercado'
    SUPERMERCADO = 'supermercado', 'Supermercado'
    ALBERGUE = 'albergue', 'Albergue'


class EstadoPunto(models.TextChoices):
    ACTIVO = 'activo', 'Activo'
    SATURADO = 'saturado', 'Saturado'
    CERRADO = 'cerrado', 'Cerrado'


class PuntoRecogida(models.Model):
    nombre = models.CharField(max_length=200, verbose_name='Nombre del punto')
    direccion = models.TextField(verbose_name='Dirección')
    latitud = models.FloatField(verbose_name='Latitud')
    longitud = models.FloatField(verbose_name='Longitud')
    tipo = models.CharField(
        max_length=50,
        choices=TipoPunto.choices,
        verbose_name='Tipo de punto'
    )
    estado_punto = models.CharField(
        max_length=20,
        choices=EstadoPunto.choices,
        default=EstadoPunto.ACTIVO,
        verbose_name='Estado del punto'
    )
    necesidades_urgencia = models.JSONField(default=dict, verbose_name='Necesidades y urgencia', blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Última actualización')

    class Meta:
        verbose_name = 'Punto de Recogida'
        verbose_name_plural = 'Puntos de Recogida'
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['tipo']),
            models.Index(fields=['estado_punto']),
            models.Index(fields=['fecha_creacion']),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"

    @property
    def es_emergencia(self):
        return self.tipo == TipoPunto.EMERGENCIA_TEMPORAL


class PushSubscription(models.Model):
    punto = models.ForeignKey(PuntoRecogida, on_delete=models.CASCADE, related_name='suscripciones')
    subscription_json = models.JSONField(verbose_name='Datos de suscripción')
    user_agent = models.TextField(verbose_name='User Agent', blank=True)
    fecha_suscripcion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de suscripción')
    activa = models.BooleanField(default=True, verbose_name='Suscripción activa')

    class Meta:
        verbose_name = 'Suscripción Push'
        verbose_name_plural = 'Suscripciones Push'
        unique_together = ['punto', 'subscription_json']
        indexes = [
            models.Index(fields=['punto']),
            models.Index(fields=['activa']),
        ]

    def __str__(self):
        return f"Suscripción para {self.punto.nombre}"

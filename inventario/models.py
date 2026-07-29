from django.db import models
from django.utils import timezone
from puntos.models import PuntoRecogida


class EstadoSemaforo(models.TextChoices):
    ROJO = 'rojo', 'Rojo/Crítico - Falta urgente'
    AMARILLO = 'amarillo', 'Amarillo/Estable - Se acepta'
    VERDE = 'verde', 'Verde/Cubierto - No traer más'


class CategoriaNecesidad(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name='Nombre de la categoría')
    slug = models.SlugField(max_length=100, unique=True, verbose_name='Slug')
    icono = models.CharField(max_length=50, blank=True, verbose_name='Icono (emoji o clase CSS)')
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    ayuda = models.TextField(blank=True, verbose_name='Texto de ayuda para donantes')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creación')

    class Meta:
        verbose_name = 'Categoría de Necesidad'
        verbose_name_plural = 'Categorías de Necesidades'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class EstadoNecesidad(models.Model):
    punto = models.ForeignKey(
        PuntoRecogida,
        on_delete=models.CASCADE,
        related_name='estados_necesidad',
        verbose_name='Punto de Recogida'
    )
    categoria = models.ForeignKey(
        CategoriaNecesidad,
        on_delete=models.CASCADE,
        related_name='estados',
        verbose_name='Categoría de Necesidad'
    )
    estado_semaforo = models.CharField(
        max_length=20,
        choices=EstadoSemaforo.choices,
        verbose_name='Estado Semáforo'
    )
    ultima_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Última actualización')
    voluntario = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Voluntario que actualizó'
    )
    notas = models.TextField(blank=True, verbose_name='Notas adicionales')

    class Meta:
        verbose_name = 'Estado de Necesidad'
        verbose_name_plural = 'Estados de Necesidades'
        ordering = ['-ultima_actualizacion']
        unique_together = ['punto', 'categoria']
        indexes = [
            models.Index(fields=['punto', 'categoria']),
            models.Index(fields=['estado_semaforo']),
            models.Index(fields=['ultima_actualizacion']),
        ]

    def __str__(self):
        return f"{self.punto.nombre} - {self.categoria.nombre} ({self.get_estado_semaforo_display()})"

    def esta_critico(self):
        return self.estado_semaforo == EstadoSemaforo.ROJO

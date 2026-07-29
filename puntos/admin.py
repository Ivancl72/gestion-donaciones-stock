from django.contrib import admin
from .models import PuntoRecogida, ReportePunto


@admin.register(PuntoRecogida)
class PuntoRecogidaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'estado_punto', 'bajo_revision', 'contador_reportes', 'fecha_creacion', 'fecha_actualizacion']
    list_filter = ['tipo', 'estado_punto', 'bajo_revision', 'fecha_creacion']
    search_fields = ['nombre', 'direccion']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'direccion', 'tipo', 'estado_punto')
        }),
        ('Ubicación', {
            'fields': ('latitud', 'longitud')
        }),
        ('Confianza de la Información', {
            'fields': ('bajo_revision', 'contador_reportes')
        }),
        ('Información de Tiempo', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ReportePunto)
class ReportePuntoAdmin(admin.ModelAdmin):
    list_display = ['punto', 'ip_address', 'fecha_reporte']
    list_filter = ['fecha_reporte']
    search_fields = ['punto__nombre', 'razon', 'ip_address']
    readonly_fields = ['fecha_reporte']

from django.contrib import admin
from .models import CategoriaNecesidad, EstadoNecesidad


@admin.register(CategoriaNecesidad)
class CategoriaNecesidadAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'slug', 'icono', 'activo', 'fecha_creacion']
    list_filter = ['activo', 'fecha_creacion']
    search_fields = ['nombre', 'slug']
    prepopulated_fields = {'slug': ('nombre',)}
    readonly_fields = ['fecha_creacion']


@admin.register(EstadoNecesidad)
class EstadoNecesidadAdmin(admin.ModelAdmin):
    list_display = ['punto', 'categoria', 'estado_semaforo', 'ultima_actualizacion', 'voluntario']
    list_filter = ['estado_semaforo', 'categoria', 'ultima_actualizacion']
    search_fields = ['punto__nombre', 'categoria__nombre', 'voluntario']
    readonly_fields = ['ultima_actualizacion']
    date_hierarchy = 'ultima_actualizacion'

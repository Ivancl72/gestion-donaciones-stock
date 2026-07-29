from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_puntos, name='lista_puntos'),
    path('municipio/<str:municipio>/', views.lista_puntos_municipio, name='lista_puntos_municipio'),
    path('punto/<int:punto_id>/', views.detalle_punto, name='detalle_punto'),
    path('punto/<int:punto_id>/detalle-json/', views.api_detalle_punto, name='api_detalle_punto'),
    path('punto/<int:punto_id>/reportar/', views.reportar_punto, name='reportar_punto'),
    path('og/tarjeta/', views.generar_tarjeta_compartir, name='generar_tarjeta_compartir'),
    path('og/tarjeta/punto/<int:punto_id>/', views.generar_tarjeta_compartir, name='generar_tarjeta_compartir_punto'),
    path('og/tarjeta/municipio/<str:municipio>/', views.generar_tarjeta_compartir, name='generar_tarjeta_compartir_municipio'),
    path('api/geojson/', views.api_puntos_geojson, name='api_puntos_geojson'),
    path('punto/<int:punto_id>/actualizar-emergencia/', views.actualizar_estado_emergencia, name='actualizar_emergencia'),
    path('punto/<int:punto_id>/suscribir/', views.suscribir_punto, name='suscribir_punto'),
    path('punto/<int:punto_id>/desuscribir/', views.desuscribir_punto, name='desuscribir_punto'),
    path('crear-emergencia-modal/', views.crear_emergencia_modal, name='crear_emergencia_modal'),
    path('crear-emergencia/', views.crear_emergencia, name='crear_emergencia'),
]

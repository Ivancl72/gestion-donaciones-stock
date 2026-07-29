from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_categorias, name='lista_categorias'),
    path('categoria/<int:categoria_id>/', views.detalle_categoria, name='detalle_categoria'),
    path('punto/<int:punto_id>/', views.estados_punto, name='estados_punto'),
    path('api/punto/<int:punto_id>/', views.api_estados_punto, name='api_estados_punto'),
    path('guia-ropa/', views.guia_ropa, name='guia_ropa'),
]

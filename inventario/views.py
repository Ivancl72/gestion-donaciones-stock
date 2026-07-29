from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import CategoriaNecesidad, EstadoNecesidad
from puntos.models import PuntoRecogida


def guia_ropa(request):
    return render(request, 'inventario/guia_ropa.html')


def lista_categorias(request):
    categorias = CategoriaNecesidad.objects.filter(activo=True)
    return render(request, 'inventario/lista_categorias.html', {'categorias': categorias})


def detalle_categoria(request, categoria_id):
    categoria = get_object_or_404(CategoriaNecesidad, id=categoria_id)
    estados = EstadoNecesidad.objects.filter(categoria=categoria).select_related('punto')
    return render(request, 'inventario/detalle_categoria.html', {'categoria': categoria, 'estados': estados})


def estados_punto(request, punto_id):
    punto = get_object_or_404(PuntoRecogida, id=punto_id)
    estados = EstadoNecesidad.objects.filter(punto=punto).select_related('categoria')
    return render(request, 'inventario/estados_punto.html', {'punto': punto, 'estados': estados})


def api_estados_punto(request, punto_id):
    punto = get_object_or_404(PuntoRecogida, id=punto_id)
    estados = EstadoNecesidad.objects.filter(punto=punto).select_related('categoria')
    data = []
    for estado in estados:
        data.append({
            'categoria': estado.categoria.nombre,
            'categoria_slug': estado.categoria.slug,
            'icono': estado.categoria.icono,
            'ayuda': estado.categoria.ayuda,
            'estado_semaforo': estado.estado_semaforo,
            'ultima_actualizacion': estado.ultima_actualizacion.isoformat(),
            'voluntario': estado.voluntario,
        })
    return JsonResponse({'punto': punto.nombre, 'estados': data})

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.urls import reverse
from django.core.cache import cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Max
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import textwrap
import math
from inventario.models import EstadoNecesidad
from .models import PuntoRecogida, EstadoPunto, TipoPunto, PushSubscription, ReportePunto


def lista_puntos(request):
    municipio = (request.GET.get('municipio') or '').strip()
    puntos = PuntoRecogida.objects.filter(estado_punto=EstadoPunto.ACTIVO)
    if municipio:
        puntos = puntos.filter(direccion__icontains=municipio)

    contexto = {
        'puntos': puntos,
        'municipio': municipio,
        'og_title': f'Logística Donaciones - Necesidades en {municipio or "tu zona"}',
        'og_description': 'Consulta en tiempo real qué suministros faltan y cuáles están cubiertos.',
    }

    if municipio:
        og_rel = reverse('generar_tarjeta_compartir_municipio', kwargs={'municipio': municipio})
    else:
        og_rel = reverse('generar_tarjeta_compartir')
    contexto['og_image_url'] = request.build_absolute_uri(og_rel)

    return render(request, 'puntos/lista_puntos.html', contexto)


def lista_puntos_municipio(request, municipio):
    request.GET = request.GET.copy()
    request.GET['municipio'] = municipio
    return lista_puntos(request)


def detalle_punto(request, punto_id):
    punto = get_object_or_404(PuntoRecogida, id=punto_id)
    contexto = {
        'punto': punto,
        'municipio': '',
        'og_title': f'Logística Donaciones - Necesidades en {punto.nombre}',
        'og_description': 'Consulta en tiempo real qué suministros faltan y cuáles están cubiertos.',
        'og_image_url': request.build_absolute_uri(
            reverse('generar_tarjeta_compartir_punto', kwargs={'punto_id': punto.id})
        )
    }
    return render(request, 'puntos/detalle_punto.html', contexto)


def _normalizar_texto(texto, max_len=72):
    limpio = (texto or '').strip()
    if len(limpio) <= max_len:
        return limpio
    return f'{limpio[:max_len-3]}...'


def _estado_color(estado):
    if estado == 'rojo':
        return '#ef4444'
    if estado == 'amarillo':
        return '#eab308'
    return '#22c55e'


def _estado_label(estado):
    if estado == 'rojo':
        return 'Critico'
    if estado == 'amarillo':
        return 'Atencion'
    return 'Cubierto'


def _crear_fondo_base(ancho, alto):
    imagen = Image.new('RGB', (ancho, alto), '#0b1220')
    draw = ImageDraw.Draw(imagen)
    draw.rectangle((0, 0, ancho, int(alto * 0.42)), fill='#121f39')
    draw.ellipse((ancho - 340, -110, ancho + 160, 390), fill='#1f3b73')
    draw.ellipse((-180, alto - 250, 380, alto + 220), fill='#172b55')
    draw.rectangle((0, alto - 94, ancho, alto), fill='#0f172a')
    return imagen


def _lineas_necesidades(punto=None, municipio=None):
    if punto is not None:
        estados = list(
            EstadoNecesidad.objects.filter(punto=punto)
            .select_related('categoria')
            .order_by('categoria__nombre')
        )
        if not estados:
            return [('Sin actualizaciones de inventario', 'amarillo')]
        return [(estado.categoria.nombre, estado.estado_semaforo) for estado in estados[:7]]

    puntos_qs = PuntoRecogida.objects.filter(direccion__icontains=municipio)
    estados = list(
        EstadoNecesidad.objects.filter(punto__in=puntos_qs)
        .select_related('categoria')
        .order_by('-ultima_actualizacion')
    )
    if not estados:
        return [('Sin datos de inventario en esta zona', 'amarillo')]

    por_categoria = {}
    for estado in estados:
        categoria = estado.categoria.nombre
        if categoria not in por_categoria:
            por_categoria[categoria] = estado.estado_semaforo
        if len(por_categoria) >= 7:
            break

    return list(por_categoria.items())


def generar_tarjeta_compartir(request, punto_id=None, municipio=None):
    municipio_query = (request.GET.get('municipio') or '').strip()
    municipio = municipio or municipio_query

    punto = None
    if punto_id is not None:
        punto = get_object_or_404(PuntoRecogida, id=punto_id)
        municipio = ''

    cache_key_parts = ['og_card']
    if punto is not None:
        max_inventario = EstadoNecesidad.objects.filter(punto=punto).aggregate(mx=Max('ultima_actualizacion'))['mx']
        cache_key_parts.extend([
            'punto',
            str(punto.id),
            punto.fecha_actualizacion.isoformat(),
            max_inventario.isoformat() if max_inventario else 'sin_inv'
        ])
    else:
        municipio_norm = _normalizar_texto(municipio.lower(), max_len=60) if municipio else 'general'
        puntos_qs = PuntoRecogida.objects.filter(direccion__icontains=municipio) if municipio else PuntoRecogida.objects.none()
        max_punto = puntos_qs.aggregate(mx=Max('fecha_actualizacion'))['mx']
        max_inventario = EstadoNecesidad.objects.filter(punto__in=puntos_qs).aggregate(mx=Max('ultima_actualizacion'))['mx']
        cache_key_parts.extend([
            'municipio',
            municipio_norm,
            max_punto.isoformat() if max_punto else 'sin_puntos',
            max_inventario.isoformat() if max_inventario else 'sin_inv'
        ])

    cache_key = ':'.join(cache_key_parts)
    cached_png = cache.get(cache_key)
    if cached_png:
        response = HttpResponse(cached_png, content_type='image/png')
        response['Cache-Control'] = 'public, max-age=600'
        return response

    ancho, alto = 1200, 630
    image = _crear_fondo_base(ancho, alto)
    draw = ImageDraw.Draw(image)
    font_title = ImageFont.load_default()
    font_body = ImageFont.load_default()

    if punto is not None:
        nombre_lugar = _normalizar_texto(punto.nombre, max_len=54)
        subtitulo = _normalizar_texto(punto.direccion, max_len=78)
        lineas = _lineas_necesidades(punto=punto)
    else:
        nombre_lugar = _normalizar_texto(municipio or 'Tu municipio', max_len=54)
        subtitulo = 'Vista comunitaria de necesidades en tiempo real'
        lineas = _lineas_necesidades(municipio=municipio) if municipio else [('Comparte un enlace por municipio para ver datos zonales', 'amarillo')]

    fecha = timezone.localtime().strftime('%d/%m/%Y %H:%M')

    draw.text((62, 50), 'LOGISTICA DONACIONES', fill='#93c5fd', font=font_body)
    draw.text((62, 95), f'Necesidades en {nombre_lugar}', fill='white', font=font_title)

    for i, linea in enumerate(textwrap.wrap(subtitulo, width=66)[:2]):
        draw.text((62, 132 + i * 20), linea, fill='#cbd5e1', font=font_body)

    draw.rounded_rectangle((62, 190, 1138, 554), radius=22, fill='#0f172a', outline='#1e293b', width=2)
    draw.text((88, 216), 'Estado de necesidades', fill='white', font=font_title)

    y = 254
    for nombre, estado in lineas[:7]:
        color = _estado_color(estado)
        label = _estado_label(estado)
        draw.ellipse((88, y + 3, 104, y + 19), fill=color)
        draw.text((118, y), _normalizar_texto(nombre, max_len=48), fill='white', font=font_body)
        draw.text((760, y), label, fill=color, font=font_body)
        y += 38

    draw.text((62, 590), f'Actualizado: {fecha}', fill='#94a3b8', font=font_body)

    stream = BytesIO()
    image.save(stream, format='PNG', optimize=True)
    payload = stream.getvalue()

    cache.set(cache_key, payload, timeout=600)
    response = HttpResponse(payload, content_type='image/png')
    response['Cache-Control'] = 'public, max-age=600'
    return response


def api_puntos_geojson(request):
    filtro = request.GET.get('filtro', 'todos')
    puntos = PuntoRecogida.objects.all()
    
    if filtro == 'emergencias':
        puntos = puntos.filter(tipo=TipoPunto.EMERGENCIA_TEMPORAL)
    elif filtro == 'fijos':
        puntos = puntos.exclude(tipo=TipoPunto.EMERGENCIA_TEMPORAL)

    lat = request.GET.get('lat')
    lon = request.GET.get('lon')
    radius_km = request.GET.get('radius_km')
    if lat and lon and radius_km:
        try:
            centro_lat = float(lat)
            centro_lon = float(lon)
            radio_km = max(float(radius_km), 0)
            punto_ids = []
            for punto in puntos:
                distancia_km = calcular_distancia(centro_lat, centro_lon, punto.latitud, punto.longitud) / 1000
                if distancia_km <= radio_km:
                    punto_ids.append(punto.id)
            puntos = puntos.filter(id__in=punto_ids)
        except (TypeError, ValueError):
            pass
    
    features = []
    for punto in puntos:
        features.append({
            'type': 'Feature',
            'geometry': {
                'type': 'Point',
                'coordinates': [punto.longitud, punto.latitud]
            },
            'properties': {
                'id': punto.id,
                'nombre': punto.nombre,
                'direccion': punto.direccion,
                'tipo': punto.tipo,
                'tipo_display': punto.get_tipo_display(),
                'estado_punto': punto.estado_punto,
                'es_emergencia': punto.es_emergencia,
                'bajo_revision': punto.bajo_revision,
                'contador_reportes': punto.contador_reportes,
            }
        })
    return JsonResponse({'type': 'FeatureCollection', 'features': features})


def api_detalle_punto(request, punto_id):
    punto = get_object_or_404(PuntoRecogida, id=punto_id)
    cambios_recientes = EstadoNecesidad.objects.filter(punto=punto).select_related('categoria').order_by('-ultima_actualizacion')[:8]
    historial = [
        {
            'categoria': estado.categoria.nombre,
            'estado_semaforo': estado.estado_semaforo,
            'ultima_actualizacion': estado.ultima_actualizacion.isoformat(),
            'voluntario': estado.voluntario,
        }
        for estado in cambios_recientes
    ]

    return JsonResponse({
        'id': punto.id,
        'nombre': punto.nombre,
        'direccion': punto.direccion,
        'latitud': punto.latitud,
        'longitud': punto.longitud,
        'tipo_display': punto.get_tipo_display(),
        'estado_punto': punto.estado_punto,
        'estado_punto_display': punto.get_estado_punto_display(),
        'bajo_revision': punto.bajo_revision,
        'contador_reportes': punto.contador_reportes,
        'historial_inventario': historial,
    })


def _get_client_ip(request):
    forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if forwarded_for:
        return forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


@require_POST
def reportar_punto(request, punto_id):
    punto = get_object_or_404(PuntoRecogida, id=punto_id)
    ip_address = _get_client_ip(request)
    if not ip_address:
        return JsonResponse({'error': 'No se pudo identificar el origen del reporte'}, status=400)

    razon = (request.POST.get('razon') or '').strip() or 'Información posiblemente incorrecta'

    reporte, created = ReportePunto.objects.get_or_create(
        punto=punto,
        ip_address=ip_address,
        defaults={'razon': razon}
    )

    if not created:
        return JsonResponse({
            'success': True,
            'already_reported': True,
            'mensaje': 'Ya reportaste este punto. Gracias por ayudar a mantener la información confiable.',
            'contador_reportes': punto.contador_reportes,
            'bajo_revision': punto.bajo_revision,
        })

    # Si el mismo usuario reporta con más contexto por primera vez, conservamos su razón.
    if reporte.razon != razon and razon:
        reporte.razon = razon
        reporte.save(update_fields=['razon'])

    contador_reportes = ReportePunto.objects.filter(punto=punto).values('ip_address').distinct().count()
    punto.contador_reportes = contador_reportes
    if contador_reportes > 3:
        punto.bajo_revision = True
    punto.save(update_fields=['contador_reportes', 'bajo_revision'])

    return JsonResponse({
        'success': True,
        'mensaje': 'Reporte enviado. Revisaremos la información del punto.',
        'contador_reportes': punto.contador_reportes,
        'bajo_revision': punto.bajo_revision,
    })


def calcular_distancia(lat1, lon1, lat2, lon2):
    """Calcula la distancia en metros entre dos coordenadas usando la fórmula de Haversine"""
    R = 6371000  # Radio de la Tierra en metros
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


@csrf_exempt
@require_POST
def actualizar_estado_emergencia(request, punto_id):
    """Vista para actualizar estado de emergencia basado en geolocalización"""
    try:
        punto = PuntoRecogida.objects.get(id=punto_id, tipo=TipoPunto.EMERGENCIA_TEMPORAL)
    except PuntoRecogida.DoesNotExist:
        return JsonResponse({'error': 'Punto de emergencia no encontrado'}, status=404)
    
    # Obtener coordenadas del usuario desde el request
    user_lat = float(request.POST.get('latitud'))
    user_lon = float(request.POST.get('longitud'))
    
    # Calcular distancia entre usuario y punto
    distancia = calcular_distancia(user_lat, user_lon, punto.latitud, punto.longitud)
    
    # Validar que el usuario está dentro de 500 metros del punto
    if distancia > 500:
        return JsonResponse({
            'error': 'Fuera de rango',
            'mensaje': f'Distancia: {distancia:.0f}m. Debe estar dentro de 500m del punto.'
        }, status=403)
    
    # Obtener nuevo estado
    nuevo_estado = request.POST.get('estado')
    if nuevo_estado not in [EstadoPunto.ACTIVO, EstadoPunto.SATURADO, EstadoPunto.CERRADO]:
        return JsonResponse({'error': 'Estado inválido'}, status=400)
    
    # Actualizar estado
    punto.estado_punto = nuevo_estado
    punto.save()
    
    return JsonResponse({
        'success': True,
        'mensaje': f'Estado actualizado a {punto.get_estado_punto_display()}',
        'nuevo_estado': punto.estado_punto,
        'distancia': distancia
    })


@csrf_exempt
@require_POST
def suscribir_punto(request, punto_id):
    """Vista para gestionar suscripciones anónimas de push"""
    try:
        punto = PuntoRecogida.objects.get(id=punto_id)
    except PuntoRecogida.DoesNotExist:
        return JsonResponse({'error': 'Punto no encontrado'}, status=404)
    
    subscription_data = request.POST.get('subscription')
    if not subscription_data:
        return JsonResponse({'error': 'Datos de suscripción requeridos'}, status=400)
    
    import json
    try:
        subscription_json = json.loads(subscription_data)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Datos de suscripción inválidos'}, status=400)
    
    # Crear o actualizar suscripción
    subscription, created = PushSubscription.objects.get_or_create(
        punto=punto,
        subscription_json=subscription_json,
        defaults={
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
            'activa': True
        }
    )
    
    if not created:
        subscription.activa = True
        subscription.save()
    
    return JsonResponse({
        'success': True,
        'mensaje': 'Suscripción registrada correctamente',
        'created': created
    })


@csrf_exempt
@require_POST
def desuscribir_punto(request, punto_id):
    """Vista para cancelar suscripción de push"""
    try:
        punto = PuntoRecogida.objects.get(id=punto_id)
    except PuntoRecogida.DoesNotExist:
        return JsonResponse({'error': 'Punto no encontrado'}, status=404)
    
    subscription_data = request.POST.get('subscription')
    if not subscription_data:
        return JsonResponse({'error': 'Datos de suscripción requeridos'}, status=400)
    
    import json
    try:
        subscription_json = json.loads(subscription_data)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Datos de suscripción inválidos'}, status=400)
    
    # Desactivar suscripción
    try:
        subscription = PushSubscription.objects.get(
            punto=punto,
            subscription_json=subscription_json
        )
        subscription.activa = False
        subscription.save()
    except PushSubscription.DoesNotExist:
        return JsonResponse({'error': 'Suscripción no encontrada'}, status=404)
    
    return JsonResponse({
        'success': True,
        'mensaje': 'Suscripción cancelada correctamente'
    })


@csrf_exempt
def crear_emergencia_modal(request):
    """Vista para mostrar modal de creación de emergencia"""
    latitud = request.GET.get('latitud')
    longitud = request.GET.get('longitud')
    
    return render(request, 'puntos/modal_emergencia.html', {
        'latitud': latitud,
        'longitud': longitud
    })


@csrf_exempt
@require_POST
def crear_emergencia(request):
    """Vista para crear un nuevo punto de emergencia"""
    try:
        tipo = request.POST.get('tipo')
        direccion = request.POST.get('direccion')
        latitud_str = request.POST.get('latitud')
        longitud_str = request.POST.get('longitud')
        
        if not tipo:
            return JsonResponse({'error': 'Tipo de punto es requerido'}, status=400)
        
        if not direccion:
            return JsonResponse({'error': 'Dirección es requerida'}, status=400)
        
        if not latitud_str or not longitud_str:
            return JsonResponse({'error': 'Coordenadas son requeridas'}, status=400)
        
        try:
            latitud = float(latitud_str)
            longitud = float(longitud_str)
        except ValueError:
            return JsonResponse({'error': 'Coordenadas inválidas'}, status=400)
        
        # Procesar necesidades con urgencia
        necesidades_urgencia = {}
        for key in request.POST:
            if key.startswith('necesidades_urgencia_'):
                necesidad = key.replace('necesidades_urgencia_', '')
                urgencia = request.POST.get(key)
                if urgencia:
                    necesidades_urgencia[necesidad] = urgencia
        
        # Generar nombre basado en el tipo
        tipo_display = dict(TipoPunto.choices).get(tipo, tipo)
        nombre = f"{tipo_display} - {direccion[:50]}"
        
        # Crear nuevo punto
        punto = PuntoRecogida.objects.create(
            nombre=nombre,
            direccion=direccion,
            latitud=latitud,
            longitud=longitud,
            tipo=tipo,
            estado_punto=EstadoPunto.ACTIVO,
            necesidades_urgencia=necesidades_urgencia
        )
        
        return JsonResponse({
            'success': True,
            'mensaje': 'Punto creado correctamente',
            'punto_id': punto.id,
            'nombre': punto.nombre,
            'tipo': punto.get_tipo_display(),
            'necesidades_urgencia': necesidades_urgencia,
            'latitud': punto.latitud,
            'longitud': punto.longitud
        })
    except Exception as e:
        return JsonResponse({'error': f'Error al crear punto: {str(e)}'}, status=500)

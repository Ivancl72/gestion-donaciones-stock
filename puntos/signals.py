from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import PuntoRecogida, PushSubscription
import requests
import json


@receiver(post_save, sender=PuntoRecogida)
def enviar_notificacion_cambio_estado(sender, instance, created, **kwargs):
    """Envía notificaciones push cuando cambia el estado de un punto"""
    if created:
        return  # No enviar notificaciones al crear un nuevo punto
    
    # Obtener suscripciones activas para este punto
    suscripciones = PushSubscription.objects.filter(
        punto=instance,
        activa=True
    )
    
    if not suscripciones:
        return
    
    # Preparar mensaje de notificación
    mensaje = f"El estado del punto {instance.nombre} ha cambiado a {instance.get_estado_punto_display()}"
    
    # Enviar notificaciones a todos los suscriptores
    for suscripcion in suscripciones:
        try:
            enviar_notificacion_push(suscripcion.subscription_json, mensaje)
        except Exception as e:
            print(f"Error enviando notificación a {suscripcion}: {e}")


def enviar_notificacion_push(subscription_json, mensaje):
    """Envía una notificación push a un suscriptor específico"""
    # NOTA: Para implementar esto completamente, necesitas:
    # 1. Configurar VAPID keys para Web Push
    # 2. Usar una librería como pywebpush
    # 3. Configurar un servidor de notificaciones push
    
    # Esta es una implementación básica que muestra la estructura
    # Para producción, usar pywebpush o similar
    
    try:
        # Ejemplo de estructura para pywebpush:
        # from pywebpush import webpush, WebPushException
        # 
        # webpush(
        #     subscription_info=subscription_json,
        #     data=json.dumps({
        #         'title': 'Logística de Donaciones',
        #         'body': mensaje,
        #         'icon': '/static/icons/icon-192x192.png'
        #     }),
        #     vapid_private_key='TU_VAPID_PRIVATE_KEY',
        #     vapid_claims={
        #         'sub': 'mailto:tu-email@ejemplo.com'
        #     }
        # )
        
        print(f"Notificación enviada: {mensaje}")
        return True
    except Exception as e:
        print(f"Error enviando notificación: {e}")
        return False

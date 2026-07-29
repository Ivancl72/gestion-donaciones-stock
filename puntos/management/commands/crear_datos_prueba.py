from django.core.management.base import BaseCommand
from puntos.models import PuntoRecogida, TipoPunto, EstadoPunto


class Command(BaseCommand):
    help = 'Crea datos de prueba para el mapa'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creando datos de prueba...'))
        
        # Puntos cotidianos (iglesias y contenedores)
        puntos_cotidianos = [
            {
                'nombre': 'Iglesia de San Antonio',
                'direccion': 'Calle Mayor 15, Madrid',
                'latitud': 40.4168,
                'longitud': -3.7038,
                'tipo': TipoPunto.IGLESIA,
                'estado': EstadoPunto.ACTIVO
            },
            {
                'nombre': 'Iglesia de Santa María',
                'direccion': 'Plaza de la Villa 8, Madrid',
                'latitud': 40.4150,
                'longitud': -3.7100,
                'tipo': TipoPunto.IGLESIA,
                'estado': EstadoPunto.ACTIVO
            },
            {
                'nombre': 'Contenedor Centro',
                'direccion': 'Gran Vía 45, Madrid',
                'latitud': 40.4193,
                'longitud': -3.7058,
                'tipo': TipoPunto.CONTENEDOR,
                'estado': EstadoPunto.ACTIVO
            },
            {
                'nombre': 'Protectora Animales Madrid',
                'direccion': 'Calle de la Esperanza 23, Madrid',
                'latitud': 40.4200,
                'longitud': -3.6900,
                'tipo': TipoPunto.ONG,
                'estado': EstadoPunto.ACTIVO
            },
            {
                'nombre': 'Iglesia de San Pedro',
                'direccion': 'Calle Bailén 10, Madrid',
                'latitud': 40.4250,
                'longitud': -3.7150,
                'tipo': TipoPunto.IGLESIA,
                'estado': EstadoPunto.ACTIVO
            },
        ]
        
        # Puntos de emergencia
        puntos_emergencia = [
            {
                'nombre': 'Incendio Forestal - Sierra Norte',
                'direccion': 'Sierra de Guadarrama, Madrid',
                'latitud': 40.4800,
                'longitud': -3.8500,
                'tipo': TipoPunto.EMERGENCIA_TEMPORAL,
                'estado': EstadoPunto.ACTIVO
            },
            {
                'nombre': 'Inundación - Río Manzanares',
                'direccion': 'Parque Lineal Manzanares, Madrid',
                'latitud': 40.3950,
                'longitud': -3.7000,
                'tipo': TipoPunto.EMERGENCIA_TEMPORAL,
                'estado': EstadoPunto.SATURADO
            },
            {
                'nombre': 'Centro Evacuación - Emergencia',
                'direccion': 'Estadio Santiago Bernabéu, Madrid',
                'latitud': 40.4530,
                'longitud': -3.6880,
                'tipo': TipoPunto.EMERGENCIA_TEMPORAL,
                'estado': EstadoPunto.ACTIVO
            },
        ]
        
        # Crear puntos cotidianos
        for punto_data in puntos_cotidianos:
            punto, created = PuntoRecogida.objects.get_or_create(
                latitud=punto_data['latitud'],
                longitud=punto_data['longitud'],
                defaults={
                    'nombre': punto_data['nombre'],
                    'direccion': punto_data['direccion'],
                    'tipo': punto_data['tipo'],
                    'estado_punto': punto_data['estado'],
                }
            )
            if created:
                self.stdout.write(f'  ✓ Creado: {punto.nombre}')
            else:
                self.stdout.write(f'  - Ya existe: {punto.nombre}')
        
        # Crear puntos de emergencia
        for punto_data in puntos_emergencia:
            punto, created = PuntoRecogida.objects.get_or_create(
                latitud=punto_data['latitud'],
                longitud=punto_data['longitud'],
                defaults={
                    'nombre': punto_data['nombre'],
                    'direccion': punto_data['direccion'],
                    'tipo': punto_data['tipo'],
                    'estado_punto': punto_data['estado'],
                }
            )
            if created:
                self.stdout.write(f'  ⚠️  Creado: {punto.nombre}')
            else:
                self.stdout.write(f'  - Ya existe: {punto.nombre}')
        
        self.stdout.write(self.style.SUCCESS('\n✓ Datos de prueba creados correctamente'))

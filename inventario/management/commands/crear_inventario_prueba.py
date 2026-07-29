from django.core.management.base import BaseCommand
from inventario.models import CategoriaNecesidad, EstadoNecesidad, EstadoSemaforo
from puntos.models import PuntoRecogida


class Command(BaseCommand):
    help = 'Crea datos de prueba de inventario'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creando datos de prueba de inventario...'))
        
        # Crear categorías
        categorias_data = [
            {'nombre': 'Alimentos', 'slug': 'alimentos', 'icono': '🍎'},
            {'nombre': 'Ropa', 'slug': 'ropa', 'icono': '👕'},
            {'nombre': 'Medicinas', 'slug': 'medicinas', 'icono': '💊'},
            {'nombre': 'Agua', 'slug': 'agua', 'icono': '💧'},
            {'nombre': 'Mantas', 'slug': 'mantas', 'icono': '🛏️'},
        ]
        
        for cat_data in categorias_data:
            categoria, created = CategoriaNecesidad.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'nombre': cat_data['nombre'],
                    'icono': cat_data['icono'],
                }
            )
            if created:
                self.stdout.write(f'  ✓ Categoría creada: {categoria.nombre}')
        
        # Asignar estados de inventario a los puntos
        puntos = PuntoRecogida.objects.all()
        categorias = CategoriaNecesidad.objects.all()
        
        for punto in puntos:
            for categoria in categorias:
                # Determinar estado basado en si es emergencia o no
                if punto.es_emergencia:
                    # Emergencias tienen estados más críticos
                    import random
                    estado = random.choice([
                        EstadoSemaforo.ROJO,
                        EstadoSemaforo.ROJO,
                        EstadoSemaforo.AMARILLO
                    ])
                else:
                    # Puntos cotidianos tienen estados más variados
                    import random
                    estado = random.choice([
                        EstadoSemaforo.VERDE,
                        EstadoSemaforo.VERDE,
                        EstadoSemaforo.AMARILLO,
                        EstadoSemaforo.ROJO
                    ])
                
                estado_necesidad, created = EstadoNecesidad.objects.get_or_create(
                    punto=punto,
                    categoria=categoria,
                    defaults={
                        'estado_semaforo': estado,
                        'voluntario': 'Voluntario Test',
                    }
                )
                if created:
                    self.stdout.write(f'  ✓ Estado creado: {punto.nombre} - {categoria.nombre} ({estado})')
        
        self.stdout.write(self.style.SUCCESS('\n✓ Datos de inventario creados correctamente'))

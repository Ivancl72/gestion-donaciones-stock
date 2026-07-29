from django.core.management.base import BaseCommand
from inventario.models import CategoriaNecesidad


class Command(BaseCommand):
    help = 'Create complete inventory categories with help texts'

    def handle(self, *args, **kwargs):
        categories_data = [
            {
                'nombre': 'Alimentos',
                'slug': 'alimentos',
                'icono': '',
                'descripcion': 'Alimentos no perecederos y conservas',
                'ayuda': 'Priorizar alimentos no perecederos que no requieran cocinado (conservas, abrelatas fácil, barritas energéticas, leche en polvo). Evitar envases de cristal.'
            },
            {
                'nombre': 'Agua',
                'slug': 'agua',
                'icono': '',
                'descripcion': 'Agua potable y bebidas',
                'ayuda': 'Se necesitan principalmente botellas de agua mineral individuales y packs de agua. No traer bebidas azucaradas o alcohólicas.'
            },
            {
                'nombre': 'Medicinas',
                'slug': 'medicinas',
                'icono': '',
                'descripcion': 'Material de primeros auxilios y medicamentos',
                'ayuda': 'Solo material de primeros auxilios sin receta (gasas, vendas, antisépticos, analgésicos básicos). No se aceptan medicamentos caducados o cajas empezadas.'
            },
            {
                'nombre': 'Higiene y Bebés',
                'slug': 'higiene-bebes',
                'icono': '',
                'descripcion': 'Productos de higiene personal y para bebés',
                'ayuda': 'Pañales (todas las tallas), toallitas húmedas, compresas, gel desinfectante, pasta de dientes y leche de fórmula.'
            },
            {
                'nombre': 'Herramientas y Limpieza',
                'slug': 'herramientas-limpieza',
                'icono': '',
                'descripcion': 'Herramientas y suministros de limpieza',
                'ayuda': 'Palas, escobas resistentes, cubos, guantes de trabajo, bolsas de basura industriales y linternas con pilas.'
            },
            {
                'nombre': 'Ropa',
                'slug': 'ropa',
                'icono': '',
                'descripcion': 'Ropa y calzado',
                'ayuda': 'Ropa limpia y plegada, calzado apareado y atado por los cordones, en bolsas cerradas. Ver guía de donación responsable para más detalles.'
            },
            {
                'nombre': 'Mantas y Abrigo',
                'slug': 'mantas-abrigo',
                'icono': '',
                'descripcion': 'Mantas, abrigos y ropa de abrigo',
                'ayuda': 'Mantas limpias, abrigos de invierno, gorros, guantes y bufandas. Priorizar prendas de abrigo para temperaturas bajas.'
            }
        ]

        created_count = 0
        updated_count = 0

        for category_data in categories_data:
            slug = category_data['slug']
            categoria, created = CategoriaNecesidad.objects.get_or_create(
                slug=slug,
                defaults=category_data
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Creada categoría: {categoria.nombre}'))
                created_count += 1
            else:
                # Update existing category with new fields
                categoria.nombre = category_data['nombre']
                categoria.icono = category_data['icono']
                categoria.descripcion = category_data['descripcion']
                categoria.ayuda = category_data['ayuda']
                categoria.save()
                self.stdout.write(self.style.WARNING(f'Actualizada categoría: {categoria.nombre}'))
                updated_count += 1

        self.stdout.write(self.style.SUCCESS(f'\nResumen: {created_count} categorías creadas, {updated_count} actualizadas'))

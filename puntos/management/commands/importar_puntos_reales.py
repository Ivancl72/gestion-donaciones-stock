import requests
from django.core.management.base import BaseCommand
from puntos.models import PuntoRecogida, TipoPunto, EstadoPunto


class Command(BaseCommand):
    help = 'Importa puntos reales de iglesias y protectoras de animales desde OpenStreetMap (Overpass API)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Iniciando importación de puntos reales desde OpenStreetMap...'))
        
        # Coordenadas aproximadas de la Comunidad de Madrid para la consulta
        # Bounding box: lat_min, lon_min, lat_max, lon_max
        madrid_bbox = (40.0, -4.5, 40.6, -3.0)
        
        # Consulta Overpass para iglesias
        self.stdout.write(self.style.WARNING('Buscando iglesias en la Comunidad de Madrid...'))
        churches_query = f"""
            [out:json][timeout:60];
            (
                node["amenity"="place_of_worship"]["religion"="christian"]({madrid_bbox[0]},{madrid_bbox[1]},{madrid_bbox[2]},{madrid_bbox[3]});
                way["amenity"="place_of_worship"]["religion"="christian"]({madrid_bbox[0]},{madrid_bbox[1]},{madrid_bbox[2]},{madrid_bbox[3]});
                relation["amenity"="place_of_worship"]["religion"="christian"]({madrid_bbox[0]},{madrid_bbox[1]},{madrid_bbox[2]},{madrid_bbox[3]});
            );
            out center;
        """
        
        churches_data = self.fetch_overpass_data(churches_query)
        churches_imported = self.import_points(churches_data, TipoPunto.IGLESIA, 'Iglesias')
        
        # Consulta Overpass para protectoras de animales
        self.stdout.write(self.style.WARNING('Buscando protectoras de animales en la Comunidad de Madrid...'))
        shelters_query = f"""
            [out:json][timeout:60];
            (
                node["amenity"="animal_shelter"]({madrid_bbox[0]},{madrid_bbox[1]},{madrid_bbox[2]},{madrid_bbox[3]});
                way["amenity"="animal_shelter"]({madrid_bbox[0]},{madrid_bbox[1]},{madrid_bbox[2]},{madrid_bbox[3]});
                relation["amenity"="animal_shelter"]({madrid_bbox[0]},{madrid_bbox[1]},{madrid_bbox[2]},{madrid_bbox[3]});
            );
            out center;
        """
        
        shelters_data = self.fetch_overpass_data(shelters_query)
        shelters_imported = self.import_points(shelters_data, TipoPunto.ONG, 'Protectoras')
        
        # Resumen
        total_imported = churches_imported + shelters_imported
        self.stdout.write(self.style.SUCCESS(f'\n✓ Importación completada:'))
        self.stdout.write(f'  - Iglesias: {churches_imported} nuevos puntos')
        self.stdout.write(f'  - Protectoras: {shelters_imported} nuevos puntos')
        self.stdout.write(self.style.SUCCESS(f'  Total: {total_imported} puntos importados'))

    def fetch_overpass_data(self, query):
        """Realiza la petición a la API de Overpass"""
        url = 'https://overpass-api.de/api/interpreter'
        
        try:
            response = requests.post(
                url, 
                data=query,
                headers={
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'Accept': 'application/json',
                    'User-Agent': 'Mozilla/5.0 (compatible; LogisticaDonaciones/1.0)'
                },
                timeout=120
            )
            response.raise_for_status()
            data = response.json()
            return data.get('elements', [])
        except requests.exceptions.RequestException as e:
            self.stdout.write(self.style.ERROR(f'Error al consultar Overpass API: {e}'))
            return []
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error al procesar respuesta: {e}'))
            return []

    def import_points(self, elements, tipo, tipo_nombre):
        """Importa los puntos al modelo PuntoRecogida"""
        imported_count = 0
        
        for element in elements:
            try:
                # Obtener coordenadas
                if element['type'] == 'node':
                    lat = element['lat']
                    lon = element['lon']
                elif 'center' in element:
                    lat = element['center']['lat']
                    lon = element['center']['lon']
                else:
                    continue
                
                # Obtener nombre
                tags = element.get('tags', {})
                nombre = tags.get('name', f'{tipo_nombre} sin nombre')
                
                # Obtener dirección si existe
                direccion_parts = []
                if 'addr:street' in tags:
                    direccion_parts.append(tags['addr:street'])
                if 'addr:housenumber' in tags:
                    direccion_parts.append(tags['addr:housenumber'])
                if 'addr:city' in tags:
                    direccion_parts.append(tags['addr:city'])
                elif 'addr:postcode' in tags:
                    direccion_parts.append(tags['addr:postcode'])
                
                direccion = ', '.join(direccion_parts) if direccion_parts else 'Sin dirección disponible'
                
                # Usar get_or_create para evitar duplicados basado en coordenadas
                punto, created = PuntoRecogida.objects.get_or_create(
                    latitud=lat,
                    longitud=lon,
                    defaults={
                        'nombre': nombre,
                        'direccion': direccion,
                        'tipo': tipo,
                        'estado_punto': EstadoPunto.ACTIVO,
                    }
                )
                
                if created:
                    imported_count += 1
                    self.stdout.write(f'  ✓ Importado: {nombre} ({lat:.4f}, {lon:.4f})')
                else:
                    self.stdout.write(f'  - Ya existe: {nombre}')
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error importando elemento {element.get("id", "unknown")}: {e}'))
                continue
        
        return imported_count

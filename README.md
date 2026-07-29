# Plataforma Logística de Gestión de Donaciones

Plataforma web monolítica para la gestión de donaciones y puntos de recogida en tiempo real, optimizada para móviles y emergencias.

## Stack Técnico

- **Backend**: Django 4.2 (Python 3.11) con PostgreSQL + PostGIS
- **Frontend**: Django Templates + Tailwind CSS + HTMX + Leaflet.js
- **Despliegue**: Docker + Docker Compose + Nginx

## Estructura del Proyecto

```
.
├── logistica_donaciones/          # Configuración principal del proyecto
│   ├── settings/                 # Settings separados por entorno
│   │   ├── base.py              # Configuración base
│   │   ├── development.py       # Configuración desarrollo
│   │   └── production.py        # Configuración producción
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── puntos/                       # App de puntos de recogida
│   ├── models.py                # Modelo PuntoRecogida
│   ├── views.py
│   ├── urls.py
│   └── admin.py
├── inventario/                   # App de inventario
│   ├── models.py                # Modelos CategoriaNecesidad, EstadoNecesidad
│   ├── views.py
│   ├── urls.py
│   └── admin.py
├── templates/                    # Templates Django
├── static/                       # Archivos estáticos
├── media/                        # Archivos multimedia
├── Dockerfile                    # Imagen Docker para producción
├── docker-compose.yml            # Compose para producción
├── docker-compose.dev.yml        # Compose para desarrollo
├── nginx.conf                    # Configuración Nginx
├── requirements.txt              # Dependencias Python
├── .env.example                 # Variables de entorno ejemplo
└── manage.py                     # Script de gestión Django
```

## Modelos de Datos

### App 'puntos'

**PuntoRecogida**
- nombre: Nombre del punto
- direccion: Dirección física
- ubicacion: Coordenadas (Latitud/Longitud) - PostGIS PointField
- tipo: Emergencia Temporal, Iglesia, Contenedor, ONG
- estado_punto: Activo, Saturado, Cerrado
- fecha_creacion: Fecha de creación
- fecha_actualizacion: Última actualización

### App 'inventario'

**CategoriaNecesidad**
- nombre: Nombre de la categoría (Agua, Mantas, Ropa, etc.)
- slug: Slug para URLs
- icono: Icono/emoji
- descripcion: Descripción opcional
- activo: Estado activo/inactivo

**EstadoNecesidad** (Tabla intermedia)
- punto: FK a PuntoRecogida
- categoria: FK a CategoriaNecesidad
- estado_semaforo: Rojo/Crítico, Amarillo/Estable, Verde/Lleno
- ultima_actualizacion: Timestamp de última actualización
- voluntario: Nombre del voluntario que actualizó
- notas: Notas adicionales

## Instalación y Configuración

### Desarrollo Local

1. Clonar el repositorio y navegar al directorio
2. Copiar el archivo de entorno:
   ```bash
   cp .env.example .env
   ```
3. Iniciar los contenedores:
   ```bash
   docker-compose up --build
   ```
   O usando el archivo específico de desarrollo:
   ```bash
   docker-compose -f docker-compose.dev.yml up --build
   ```
4. Ejecutar migraciones:
   ```bash
   docker-compose exec web python manage.py migrate
   ```
5. Crear superusuario:
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```
6. Acceder a http://localhost:8000

**Nota:** El modo `--reload` está activado, por lo que los cambios en el código se detectan automáticamente sin necesidad de reconstruir la imagen.

### Producción (para VPS)

1. Configurar las variables de entorno en `.env`
2. Modificar `docker-compose.yml` para usar settings de producción
3. Construir y desplegar:
   ```bash
   docker-compose up --build -d
   ```
4. Ejecutar migraciones:
   ```bash
   docker-compose exec web python manage.py migrate
   ```
5. Recolectar archivos estáticos:
   ```bash
   docker-compose exec web python manage.py collectstatic --noinput
   ```

## Comandos Útiles

### Desarrollo
```bash
# Iniciar servidor de desarrollo
docker-compose up

# Ejecutar migraciones
docker-compose exec web python manage.py migrate

# Crear superusuario
docker-compose exec web python manage.py createsuperuser

# Entrar en el contenedor
docker-compose exec web bash

# Ejecutar tests
docker-compose exec web python manage.py test

# Ver logs
docker-compose logs -f web
```

### Producción (para VPS)
```bash
# Ver logs
docker-compose logs -f web

# Reiniciar servicios
docker-compose restart web

# Actualizar código y reconstruir
docker-compose up --build -d

# Backup de base de datos
docker-compose exec db pg_dump -U postgres logistica_donaciones > backup.sql
```

## Características Principales

- ✅ Gestión de puntos de recogida con geolocalización
- ✅ Sistema de inventario con semáforo de estados
- ✅ Interfaz optimizada para móviles
- ✅ Mapas interactivos con Leaflet.js
- ✅ Reactividad con HTMX sin SPA
- ✅ Diseño moderno con Tailwind CSS
- ✅ Separación de settings por entorno
- ✅ Configuración Docker lista para producción
- ✅ Base de datos PostgreSQL con PostGIS

## Próximos Pasos

- [ ] Implementar templates con Tailwind CSS
- [ ] Integrar Leaflet.js para mapas
- [ ] Implementar HTMX para reactividad
- [ ] Crear sistema de autenticación de voluntarios
- [ ] Implementar API REST con Django REST Framework
- [ ] Agregar sistema de notificaciones
- [ ] Implementar PWA para offline
- [ ] Agregar tests de integración
- [ ] Configurar CI/CD

## Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

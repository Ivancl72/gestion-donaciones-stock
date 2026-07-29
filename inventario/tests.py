from django.test import TestCase
from .models import CategoriaNecesidad, EstadoNecesidad
from puntos.models import PuntoRecogida


class CategoriaNecesidadModelTest(TestCase):
    def setUp(self):
        self.categoria = CategoriaNecesidad.objects.create(
            nombre='Agua',
            slug='agua',
            icono='💧',
            descripcion='Agua potable'
        )

    def test_creacion_categoria(self):
        self.assertEqual(self.categoria.nombre, 'Agua')
        self.assertEqual(self.categoria.slug, 'agua')
        self.assertEqual(self.categoria.icono, '💧')
        self.assertTrue(self.categoria.activo)

    def test_str_representation(self):
        self.assertEqual(str(self.categoria), 'Agua')


class EstadoNecesidadModelTest(TestCase):
    def setUp(self):
        self.punto = PuntoRecogida.objects.create(
            nombre='Punto de Prueba',
            direccion='Calle de prueba 123',
            ubicacion='POINT(-3.7038 40.4168)',
            tipo=PuntoRecogida.TipoPunto.IGLESIA,
            estado_punto=PuntoRecogida.EstadoPunto.ACTIVO
        )
        self.categoria = CategoriaNecesidad.objects.create(
            nombre='Mantas',
            slug='mantas',
            icono='🛏️'
        )
        self.estado = EstadoNecesidad.objects.create(
            punto=self.punto,
            categoria=self.categoria,
            estado_semaforo=EstadoNecesidad.EstadoSemaforo.ROJO,
            voluntario='Juan Pérez'
        )

    def test_creacion_estado(self):
        self.assertEqual(self.estado.punto, self.punto)
        self.assertEqual(self.estado.categoria, self.categoria)
        self.assertEqual(self.estado.estado_semaforo, EstadoNecesidad.EstadoSemaforo.ROJO)
        self.assertEqual(self.estado.voluntario, 'Juan Pérez')

    def test_unique_constraint(self):
        # Should not allow duplicate estado for same punto and categoria
        with self.assertRaises(Exception):
            EstadoNecesidad.objects.create(
                punto=self.punto,
                categoria=self.categoria,
                estado_semaforo=EstadoNecesidad.EstadoSemaforo.AMARILLO
            )

    def test_esta_critico(self):
        self.assertTrue(self.estado.esta_critico())
        self.estado.estado_semaforo = EstadoNecesidad.EstadoSemaforo.VERDE
        self.estado.save()
        self.assertFalse(self.estado.esta_critico())

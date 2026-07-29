from django.test import TestCase
from .models import PuntoRecogida


class PuntoRecogidaModelTest(TestCase):
    def setUp(self):
        self.punto = PuntoRecogida.objects.create(
            nombre='Punto de Prueba',
            direccion='Calle de prueba 123',
            ubicacion='POINT(-3.7038 40.4168)',  # Madrid coordinates
            tipo=PuntoRecogida.TipoPunto.IGLESIA,
            estado_punto=PuntoRecogida.EstadoPunto.ACTIVO
        )

    def test_creacion_punto(self):
        self.assertEqual(self.punto.nombre, 'Punto de Prueba')
        self.assertEqual(self.punto.tipo, PuntoRecogida.TipoPunto.IGLESIA)
        self.assertEqual(self.punto.estado_punto, PuntoRecogida.EstadoPunto.ACTIVO)

    def test_latitud_longitud_properties(self):
        self.assertAlmostEqual(self.punto.latitud, 40.4168, places=4)
        self.assertAlmostEqual(self.punto.longitud, -3.7038, places=4)

    def test_str_representation(self):
        self.assertEqual(str(self.punto), 'Punto de Prueba (Iglesia)')

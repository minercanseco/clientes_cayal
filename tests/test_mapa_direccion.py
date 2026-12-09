import unittest
from unittest.mock import Mock, patch

from mapa_direccion import MapaDireccion


class MapaDireccionTests(unittest.TestCase):
    def setUp(self):
        self.vista = MapaDireccion.__new__(MapaDireccion)
        self.vista.canvas = Mock()
        self.vista.frame = Mock()
        self.vista.canvas.winfo_ismapped.return_value = False
        self.vista.mapa = Mock()
        self.vista.coordenadas = None
        self.vista._mostradas = None

    def test_pestana_oculta_carga_al_seleccionarse(self):
        self.vista.actualizar({'Latitude': '19.85', 'Longitude': '-90.51'})
        self.vista.frame.grid.assert_called_once_with()
        self.vista.mapa.mostrar.assert_not_called()
        self.vista._mostrar()
        self.vista.mapa.mostrar.assert_called_once_with(19.85, -90.51)
        self.vista._mostrar()
        self.vista.mapa.mostrar.assert_called_once()

    def test_editar_y_eliminar_limpia_la_ubicacion_anterior(self):
        self.vista.canvas.winfo_ismapped.return_value = True
        self.vista.actualizar({'Latitude': 19, 'Longitude': -90})
        self.vista.actualizar({'Latitude': 20, 'Longitude': -89})
        self.vista.mapa.mostrar.assert_called_with(20, -89)
        self.vista.actualizar({})
        self.vista.frame.grid_remove.assert_called_once_with()
        self.vista.mapa.limpiar.assert_called_with('Sin ubicación asociada.')
        self.assertIsNone(self.vista.coordenadas)
        with patch('mapa_direccion.webbrowser.open') as abrir:
            self.vista._abrir()
            abrir.assert_not_called()

    def test_coordenadas_parciales_no_muestran_mapa(self):
        self.vista.actualizar({'Latitude': 19})
        self.vista._mostrar()
        self.vista.mapa.mostrar.assert_not_called()

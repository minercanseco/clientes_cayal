from io import BytesIO
from threading import Event
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from PIL import Image
from minimapa_entregas import cargar_mapa


class DescargaMapaTests(unittest.TestCase):
    def test_reintenta_y_utiliza_certificados_para_descargar(self):
        datos = BytesIO()
        Image.new('RGB', (256, 256)).save(datos, format='PNG')
        respuesta = Mock()
        respuesta.__enter__ = Mock(return_value=respuesta)
        respuesta.__exit__ = Mock(return_value=False)
        respuesta.read.return_value = datos.getvalue()
        with TemporaryDirectory() as carpeta, \
                patch('minimapa_entregas.tempfile.gettempdir', return_value=carpeta), \
                patch('minimapa_entregas.ssl.create_default_context') as contexto, \
                patch('minimapa_entregas.urlopen', side_effect=[OSError('conexión interrumpida'), respuesta]) as abrir:
            imagen = cargar_mapa(0, 0, Event(), ancho=1, alto=1)
        self.assertEqual((1, 1), imagen.size)
        self.assertEqual(2, abrir.call_count)
        contexto.return_value.load_verify_locations.assert_called_once()
        self.assertIs(abrir.call_args.kwargs['context'], contexto.return_value)

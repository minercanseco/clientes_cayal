import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock


def metodo(archivo, nombre):
    arbol = ast.parse(Path(archivo).read_text())
    clase = next(n for n in arbol.body if isinstance(n, ast.ClassDef))
    funcion = next(n for n in clase.body if isinstance(n, ast.FunctionDef) and n.name == nombre)
    funcion.decorator_list = []
    contexto = {}
    exec(compile(ast.Module(body=[funcion], type_ignores=[]), archivo, 'exec'), contexto)
    return contexto[nombre]


class RutaCifTests(unittest.TestCase):
    def test_limites_de_cp_y_valores_invalidos(self):
        validar = metodo('formulario_cliente_controlador.py', '_cp_fuera_rango_local')
        for cp in ('24000', '24099', '', None, 'ABCDE', '2400'):
            self.assertFalse(validar(cp))
        for cp in ('23999', '24100', '97000'):
            self.assertTrue(validar(cp))

    def test_excepcion_requiere_alta_cif_y_grupo_11(self):
        validar = metodo('formulario_cliente_controlador.py', '_es_caso_r63_por_cif')
        objeto = SimpleNamespace(
            _cif_consultado_exitosamente=True,
            _interfaz=SimpleNamespace(ventanas=SimpleNamespace(obtener_input_componente=lambda _: '97000')),
            _modelo=SimpleNamespace(cliente=SimpleNamespace(business_entity_id=0), user_group_id=11),
            _cp_fuera_rango_local=lambda cp: True)
        self.assertTrue(validar(objeto))
        objeto._cif_consultado_exitosamente = False
        self.assertFalse(validar(objeto))
        objeto._cif_consultado_exitosamente = True
        objeto._modelo.cliente.business_entity_id = 10
        self.assertFalse(validar(objeto))
        objeto._modelo.cliente.business_entity_id = 0
        objeto._modelo.user_group_id = 5
        self.assertFalse(validar(objeto))

    def test_catalogo_r63_exige_una_sola_coincidencia(self):
        obtener = metodo('formulario_cliente_modelo.py', 'obtener_ruta_mayoreo_minisuper')
        ruta = {'ZoneID': 1033, 'ZoneName': 'R63 Clientes de Mayoreo Mini Super'}
        objeto = SimpleNamespace(obtener_todas_las_rutas=Mock(return_value=[ruta]))
        self.assertEqual(ruta, obtener(objeto))
        for rutas in ([], [ruta, dict(ruta)]):
            objeto.obtener_todas_las_rutas.return_value = rutas
            with self.assertRaises(ValueError):
                obtener(objeto)

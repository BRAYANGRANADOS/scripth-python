import sys
import unittest
import os as _os

# Asegurar import desde esta carpeta aunque tenga espacio en el nombre
BASE_DIR = _os.path.dirname(__file__)
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

# Importar módulos de prueba
import test_contenido_reciente_autenticacion_web as t_auth
import test_contenido_reciente_estructura_web as t_estructura
import test_contenido_reciente_metricas_web as t_metricas
import test_contenido_reciente_campos_obligatorios_web as t_campos
import test_contenido_reciente_orden_reciente_web as t_orden
import test_contenido_reciente_distribucion_tipo_web as t_distrib
import test_contenido_reciente_formato_antiguedad_web as t_formato
import test_contenido_reciente_estados_web as t_estados


def build_suite() -> unittest.TestSuite:
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    # Orden lógico: autenticación -> estructura -> métricas -> lista
    suite.addTests(loader.loadTestsFromModule(t_auth))
    suite.addTests(loader.loadTestsFromModule(t_estructura))
    suite.addTests(loader.loadTestsFromModule(t_metricas))
    suite.addTests(loader.loadTestsFromModule(t_campos))
    suite.addTests(loader.loadTestsFromModule(t_orden))
    suite.addTests(loader.loadTestsFromModule(t_distrib))
    suite.addTests(loader.loadTestsFromModule(t_formato))
    suite.addTests(loader.loadTestsFromModule(t_estados))
    return suite


def main():
    suite = build_suite()
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    # Código de salida: 0 si OK/skip, 1 si falló
    ok = result.wasSuccessful()
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
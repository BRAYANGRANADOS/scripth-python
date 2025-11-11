import os
import sys
import unittest

# Asegurar import desde esta carpeta aunque tenga espacio en el nombre
sys.path.append(os.path.dirname(__file__))

# Importar los 8 módulos de pruebas
import test_prestamos_recientes_campos_obligatorios_web as t_campos
import test_prestamos_recientes_dias_restantes_web as t_dias
import test_prestamos_recientes_exclusion_fuera_rango_web as t_exclusion
import test_prestamos_recientes_filtrado_estado_web as t_estado
import test_prestamos_recientes_formato_fecha_web as t_formato
import test_prestamos_recientes_lista_vacia_web as t_vacia
import test_prestamos_recientes_metricas_web as t_metricas
import test_prestamos_recientes_orden_desc_web as t_orden


def load_suite() -> unittest.TestSuite:
    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite()
    for module in (
        t_campos,
        t_dias,
        t_exclusion,
        t_estado,
        t_formato,
        t_vacia,
        t_metricas,
        t_orden,
    ):
        suite.addTests(loader.loadTestsFromModule(module))
    return suite


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(load_suite())
    # Salida de proceso acorde al resultado
    sys.exit(0 if result.wasSuccessful() else 1)
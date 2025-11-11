#!/usr/bin/env python3
"""
Suite de Pruebas de Aceptación - Contenido Reciente
Cuadrante 2 - Pruebas de Negocio

Incluye:
- PA-CR-001: Presentación y datos en Contenido Reciente
- PA-CR-002: Orden cronológico y métricas en Contenido Reciente
"""

import sys
import os as _os
import unittest

# Rutas de búsqueda
sys.path.append(_os.path.dirname(__file__))

# Importar casos de prueba
from test_aceptacion_contenido_reciente_presentacion import (
    TestAceptacionContenidoRecientePresentacion,
)
from test_aceptacion_contenido_reciente_orden_metricas import (
    TestAceptacionContenidoRecienteOrdenMetricas,
)


def crear_suite_contenido_reciente():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestAceptacionContenidoRecientePresentacion))
    suite.addTests(loader.loadTestsFromTestCase(TestAceptacionContenidoRecienteOrdenMetricas))
    return suite


def ejecutar(verbosity=2):
    print("=" * 70)
    print("SUITE DE ACEPTACIÓN - CONTENIDO RECIENTE")
    print("=" * 70)
    print("Pruebas incluidas:")
    print("- PA-CR-001: Presentación y datos en Contenido Reciente")
    print("- PA-CR-002: Orden cronológico y métricas en Contenido Reciente")
    print("-" * 70)

    suite = crear_suite_contenido_reciente()
    runner = unittest.TextTestRunner(verbosity=verbosity)
    resultado = runner.run(suite)

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"Total de pruebas: {resultado.testsRun}")
    print(f"Fallos: {len(resultado.failures)}")
    print(f"Errores: {len(resultado.errors)}")
    print(f"Saltadas: {len(resultado.skipped) if hasattr(resultado, 'skipped') else 0}")
    print("=" * 70)

    return resultado


if __name__ == "__main__":
    r = ejecutar(verbosity=2)
    if r.failures or r.errors:
        sys.exit(1)
    sys.exit(0)
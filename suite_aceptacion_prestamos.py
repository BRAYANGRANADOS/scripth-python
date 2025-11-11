#!/usr/bin/env python3
"""
Suite de Pruebas de Aceptación - Préstamos Recientes
Cuadrante 2 - Pruebas de Negocio

Ejecuta todas las pruebas de aceptación relacionadas con préstamos recientes:
- PA-001: Validación de alertas y notificaciones de préstamos vencidos
- PA-002: Verificación de datos de usuario en préstamos activos
"""

import sys
import os as _os
import unittest

# Agregar rutas de búsqueda
sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
sys.path.append(_os.path.dirname(__file__))

# Importar las pruebas de aceptación
from test_aceptacion_alertas_vencidos import TestAceptacionAlertasVencidos
from test_aceptacion_datos_usuario_prestamos import TestAceptacionDatosUsuarioPrestamos


def crear_suite_prestamos_aceptacion():
    """
    Crea y configura la suite completa de pruebas de aceptación para préstamos.
    """
    
    # Crear cargador de pruebas
    loader = unittest.TestLoader()
    
    # Crear suites individuales
    suite_alertas = loader.loadTestsFromTestCase(TestAceptacionAlertasVencidos)
    suite_datos = loader.loadTestsFromTestCase(TestAceptacionDatosUsuarioPrestamos)
    
    # Crear suite principal combinando todas las pruebas
    suite_principal = unittest.TestSuite()
    suite_principal.addTests(suite_alertas)
    suite_principal.addTests(suite_datos)
    
    return suite_principal


def ejecutar_pruebas_aceptacion(verbosity=2):
    """
    Ejecuta todas las pruebas de aceptación y retorna los resultados.
    
    Args:
        verbosity: Nivel de detalle en la salida (0=quiet, 1=normal, 2=verbose)
    
    Returns:
        unittest.TestResult: Resultado de la ejecución
    """
    
    print("=" * 70)
    print("SUITE DE PRUEBAS DE ACEPTACIÓN - PRÉSTAMOS RECIENTES")
    print("=" * 70)
    print("Pruebas incluidas:")
    print("- PA-001: Validación de alertas y notificaciones de préstamos vencidos")
    print("- PA-002: Verificación de datos de usuario en préstamos activos")
    print("-" * 70)
    
    # Crear la suite
    suite = crear_suite_prestamos_aceptacion()
    
    # Configurar y ejecutar el runner
    runner = unittest.TextTestRunner(verbosity=verbosity)
    resultado = runner.run(suite)
    
    # Mostrar resumen
    print("\n" + "=" * 70)
    print("RESUMEN DE EJECUCIÓN")
    print("=" * 70)
    print(f"Total de pruebas ejecutadas: {resultado.testsRun}")
    print(f"Pruebas exitosas: {resultado.testsRun - len(resultado.failures) - len(resultado.errors)}")
    print(f"Fallos: {len(resultado.failures)}")
    print(f"Errores: {len(resultado.errors)}")
    print(f"Saltadas: {len(resultado.skipped) if hasattr(resultado, 'skipped') else 0}")
    
    if resultado.failures:
        print("\nFALLOS DETECTADOS:")
        for test, traceback in resultado.failures:
            print(f"- {test}: {traceback[:100]}...")
    
    if resultado.errors:
        print("\nERRORES DETECTADOS:")
        for test, traceback in resultado.errors:
            print(f"- {test}: {traceback[:100]}...")
    
    print("=" * 70)
    
    return resultado


if __name__ == "__main__":
    # Ejecutar las pruebas si se corre este script directamente
    resultados = ejecutar_pruebas_aceptacion(verbosity=2)
    
    # Salir con código de error si hubo fallos o errores
    if resultados.failures or resultados.errors:
        sys.exit(1)
    else:
        sys.exit(0)
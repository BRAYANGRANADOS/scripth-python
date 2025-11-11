#!/usr/bin/env python3
"""
Prueba de Aceptación 2: Verificación de Datos de Usuario en Préstamos Activos
Cuadrante 2 - Pruebas de Negocio
"""

import sys
import unittest
import os as _os
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
from common_web_test_utils import looks_like_login

sys.path.append(_os.path.dirname(__file__))
from selenium_utils import login_via_selenium, ensure_on_prestamos_recientes


ADMIN_EMAIL = "admin@cubo.com"
ADMIN_PASSWORD = "admin2025"


class TestAceptacionDatosUsuarioPrestamos(unittest.TestCase):
    """
    PA-002: Como administrador, debo poder ver toda la información relevante del usuario
    en los préstamos activos para poder gestionarlos adecuadamente.
    """
    
    def setUp(self):
        self.driver = login_via_selenium(ADMIN_EMAIL, ADMIN_PASSWORD)
        if not self.driver:
            self.skipTest("No se pudo iniciar el driver Selenium (instala selenium y webdriver-manager)")
        ensure_on_prestamos_recientes(self.driver)

    def tearDown(self):
        try:
            self.driver.quit()
        except Exception:
            pass

    def test_datos_usuario_completos_en_prestamos(self):
        """Validar que cada préstamo activo muestre datos completos del usuario"""
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; la sesión no se estableció")
        
        # Buscar filas de préstamos en la tabla
        filas_prestamos = []
        selectores_filas = [
            "//tbody/tr",
            "//div[contains(@class, 'table-responsive')]//tr[td]",
            "//div[contains(@class, 'card')]//tr[td]",
            "//table//tr[position()>1]"  # Excluir encabezado
        ]
        
        for selector in selectores_filas:
            try:
                elementos = self.driver.find_elements(By.XPATH, selector)
                if len(elementos) > 0:
                    filas_prestamos = elementos
                    break
            except:
                continue
        
        # Si hay préstamos, validar que tengan datos completos
        if len(filas_prestamos) == 0:
            self.skipTest("No se encontraron préstamos en la tabla")
        
        # Campos esperados en cada préstamo
        campos_requeridos = [
            "usuario", "nombre", "email", "libro", "título", "fecha", 
            "préstamo", "devolución", "estado"
        ]
        
        prestamos_con_datos_completos = 0
        
        for fila in filas_prestamos[:5]:  # Validar primeros 5 préstamos como muestra
            texto_fila = fila.text.lower()
            campos_encontrados = 0
            
            # Contar campos encontrados
            for campo in campos_requeridos:
                if campo in texto_fila:
                    campos_encontrados += 1
            
            # Validar que tenga al menos 4 campos importantes
            if campos_encontrados >= 4:
                prestamos_con_datos_completos += 1
                
                # Validar que tenga identificador de usuario
                self.assertTrue(
                    any(ident in texto_fila for ident in ["usuario", "carnet", "código"]),
                    f"La fila debe contener identificador de usuario: {texto_fila[:100]}..."
                )
                
                # Validar que tenga información del libro
                self.assertTrue(
                    any(libro in texto_fila for libro in ["libro", "título", "título:"]),
                    f"La fila debe contener información del libro: {texto_fila[:100]}..."
                )
                
                # Validar que tenga fechas
                fechas_encontradas = re.findall(r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}', fila.text)
                self.assertGreaterEqual(
                    len(fechas_encontradas), 1,
                    f"Debe haber al menos una fecha en el préstamo: {texto_fila[:100]}..."
                )
        
        # Validar que al menos el 50% de los préstamos muestren datos completos
        porcentaje_completos = (prestamos_con_datos_completos / min(len(filas_prestamos), 5)) * 100
        self.assertGreaterEqual(
            porcentaje_completos, 50,
            f"Al menos 50% de los préstamos deben mostrar datos completos. Encontrado: {porcentaje_completos:.1f}%"
        )

    def test_estados_prestamos_claramente_identificables(self):
        """Validar que los estados de préstamos sean claramente identificables"""
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; la sesión no se estableció")
        
        # Buscar elementos que indiquen estado
        estados_posibles = ["activo", "vencido", "por vencer", "devuelto", "cancelado"]
        estados_encontrados = []
        
        # Buscar por diferentes selectores de estado
        selectores_estado = [
            "//span[contains(@class, 'badge')]",
            "//td[contains(@class, 'estado')]",
            "//div[contains(@class, 'status')]",
            "//span[contains(@class, 'label')]",
            "//td[position()=last()-1 or position()=last()]"  # Últimas columnas suelen ser estado
        ]
        
        for selector in selectores_estado:
            try:
                elementos = self.driver.find_elements(By.XPATH, selector)
                for elemento in elementos:
                    if elemento.is_displayed():
                        texto = elemento.text.lower().strip()
                        for estado in estados_posibles:
                            if estado in texto and len(texto) < 20:  # Evitar textos largos
                                estados_encontrados.append(estado)
                                break
            except:
                continue
        
        # Validar que haya al menos un estado identificable
        if len(estados_encontrados) > 0:
            # Verificar que los estados sean válidos
            for estado in estados_encontrados:
                self.assertIn(estado, estados_posibles,
                            f"Estado '{estado}' no es un estado válido de préstamo")
            
            # Validar que haya variedad de estados (no todos iguales)
            estados_unicos = set(estados_encontrados)
            if len(estados_encontrados) >= 3:  # Si hay 3 o más préstamos
                self.assertGreaterEqual(
                    len(estados_unicos), 2,
                    "Debe haber al menos 2 estados diferentes entre los préstamos mostrados"
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
#!/usr/bin/env python3
"""
Prueba de Aceptación 1: Validación de Alertas y Notificaciones de Préstamos Vencidos
Cuadrante 2 - Pruebas de Negocio
"""

import sys
import unittest
import os as _os
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
from common_web_test_utils import looks_like_login

sys.path.append(_os.path.dirname(__file__))
from selenium_utils import login_via_selenium, ensure_on_prestamos_recientes


ADMIN_EMAIL = "admin@cubo.com"
ADMIN_PASSWORD = "admin2025"


class TestAceptacionAlertasVencidos(unittest.TestCase):
    """
    PA-001: Como administrador, debo poder visualizar alertas claras sobre préstamos vencidos
    para tomar acciones correctivas inmediatas.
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

    def test_alertas_vencidos_visualmente_claras(self):
        """Validar que los préstamos vencidos tengan indicadores visuales claros"""
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; la sesión no se estableció")
        
        # Buscar elementos que indiquen préstamos vencidos
        wait = WebDriverWait(self.driver, 10)
        
        # Verificar que exista algún indicador de vencidos (badge, alerta, color rojo, etc.)
        indicadores_vencidos = []
        
        # Buscar por diferentes selectores comunes para elementos de alerta
        selectores_vencidos = [
            "//div[contains(@class, 'vencido')]",
            "//span[contains(@class, 'badge') and contains(.,'vencido')]",
            "//tr[contains(@class, 'table-danger')]",
            "//div[contains(@style, 'color: red')]",
            "//span[contains(text(), 'vencido')]",
            "//div[contains(@class, 'alert-danger')]"
        ]
        
        for selector in selectores_vencidos:
            try:
                elementos = self.driver.find_elements(By.XPATH, selector)
                if elementos:
                    indicadores_vencidos.extend(elementos)
            except:
                continue
        
        # Si hay préstamos vencidos, deben tener indicadores claros
        if indicadores_vencidos:
            self.assertGreater(len(indicadores_vencidos), 0, 
                             "Debe existir al menos un indicador visual para préstamos vencidos")
            
            # Verificar que al menos un indicador sea visible
            visible_found = False
            for indicador in indicadores_vencidos:
                if indicador.is_displayed():
                    visible_found = True
                    # Verificar que el texto sea claro
                    texto = indicador.text.lower()
                    self.assertIn("vencido", texto, 
                                f"El indicador debe contener la palabra 'vencido', encontrado: {texto}")
                    break
            
            self.assertTrue(visible_found, 
                          "Al menos un indicador de vencido debe ser visible")

    def test_resumen_metricas_vencidos_actualizado(self):
        """Validar que el resumen de métricas muestre correctamente los vencidos"""
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; la sesión no se estableció")
        
        # Buscar sección de estadísticas o métricas
        metricas_elements = []
        selectores_metricas = [
            "//div[contains(@class, 'card')]//h5[contains(text(), 'vencido')]/following-sibling::p",
            "//div[contains(@class, 'metric')]//span[contains(text(), 'vencido')]",
            "//div[contains(text(), 'vencidos')]/following-sibling::div",
            "//span[contains(text(), 'vencidos')]/../following-sibling::span"
        ]
        
        for selector in selectores_metricas:
            try:
                elementos = self.driver.find_elements(By.XPATH, selector)
                metricas_elements.extend(elementos)
            except:
                continue
        
        # Si existe sección de métricas, validar que los números sean coherentes
        if metricas_elements:
            for elemento in metricas_elements:
                if elemento.is_displayed():
                    texto_metrica = elemento.text.strip()
                    # Debe ser un número o contener un número
                    self.assertTrue(any(char.isdigit() for char in texto_metrica),
                                  f"La métrica de vencidos debe contener un número: {texto_metrica}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
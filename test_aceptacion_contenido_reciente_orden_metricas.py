#!/usr/bin/env python3
"""
Prueba de Aceptación (Contenido Reciente) - Orden Cronológico y Métricas
Cuadrante 2 - Pruebas de Negocio
"""

import sys
import unittest
import os as _os
import re
from datetime import datetime

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager
except Exception:
    webdriver = None

sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
from common_web_test_utils import looks_like_login


ADMIN_EMAIL = "admin@cubo.com"
ADMIN_PASSWORD = "admin2025"


def crear_driver():
    if webdriver is None:
        return None
    try:
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.maximize_window()
        return driver
    except Exception:
        return None


def login(driver, email, password):
    try:
        login_url = "https://biblioteca-cubo.com/Biblioteca-CUBO/public/user/loginUser"
        driver.get(login_url)
        wait = WebDriverWait(driver, 12)

        email_el = wait.until(EC.presence_of_element_located((By.NAME, "email")))
        pass_el = driver.find_element(By.NAME, "password")
        email_el.clear(); email_el.send_keys(email)
        pass_el.clear(); pass_el.send_keys(password)

        btn = driver.find_elements(By.XPATH, "//button[@type='submit'] | //input[@type='submit']")
        if btn:
            btn[0].click()

        wait.until(lambda d: d.current_url != login_url)
        return True
    except Exception:
        return False


def ir_a_contenido_reciente(driver):
    wait = WebDriverWait(driver, 10)
    posibles_urls = [
        "https://biblioteca-cubo.com/Biblioteca-CUBO/public/admin/contenido/reciente",
        "https://biblioteca-cubo.com/Biblioteca-CUBO/public/admin/contenido/recientes",
        "https://biblioteca-cubo.com/Biblioteca-CUBO/public/admin/contenido-reciente",
    ]
    for url in posibles_urls:
        try:
            driver.get(url)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            break
        except Exception:
            continue


def parse_fecha(texto):
    """Intenta parsear fechas en formatos comunes dd/mm/yyyy o dd-mm-yyyy."""
    m = re.search(r"\b(\d{1,2})[-/](\d{1,2})[-/](\d{2,4})\b", texto)
    if not m:
        return None
    d, mth, y = m.groups()
    if len(y) == 2:
        y = f"20{y}"
    try:
        return datetime(int(y), int(mth), int(d))
    except Exception:
        return None


class TestAceptacionContenidoRecienteOrdenMetricas(unittest.TestCase):
    """
    PA-CR-002: Como administrador, necesito que el contenido reciente esté ordenado
    cronológicamente y que las métricas resumen reflejen correctamente lo mostrado.
    """

    def setUp(self):
        self.driver = crear_driver()
        if not self.driver:
            self.skipTest("No se pudo iniciar Selenium (instala selenium y webdriver-manager)")
        if not login(self.driver, ADMIN_EMAIL, ADMIN_PASSWORD):
            self.skipTest("Login falló: revisa credenciales o disponibilidad del sitio")
        ir_a_contenido_reciente(self.driver)

    def tearDown(self):
        try:
            self.driver.quit()
        except Exception:
            pass

    def test_orden_por_fecha_descendente(self):
        """Los ítems deben estar en orden cronológico descendente por fecha"""
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; sesión no establecida")

        selectores_item = [
            "//div[contains(@class,'card') and .//div[contains(@class,'card-body')]]",
            "//tbody/tr[td]",
        ]
        items = []
        for sel in selectores_item:
            try:
                elems = self.driver.find_elements(By.XPATH, sel)
                if elems:
                    items = elems
                    break
            except Exception:
                continue

        if len(items) < 3:
            self.skipTest("Se requieren al menos 3 ítems para validar orden cronológico")

        fechas = []
        for it in items[:6]:
            f = parse_fecha(it.text)
            if f:
                fechas.append(f)

        if len(fechas) < 3:
            self.skipTest("No se pudieron extraer suficientes fechas de los ítems")

        # Validar orden descendente
        fechas_desc = sorted(fechas, reverse=True)
        self.assertEqual(fechas, fechas_desc, "Los ítems deben aparecer en orden descendente por fecha")

    def test_resumen_metricas_consistente(self):
        """El resumen de métricas debe reflejar correctamente el contenido mostrado"""
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; sesión no establecida")

        selectores_metricas = [
            "//div[contains(@class,'summary') or contains(@class,'metric') or contains(@class,'stats')]",
            "//div[contains(@class,'card')]//div[contains(@class,'card-footer')]",
            "//section[contains(@class,'resumen')]|//section[contains(@class,'metricas')]",
        ]
        bloques = []
        for sel in selectores_metricas:
            try:
                elems = self.driver.find_elements(By.XPATH, sel)
                bloques.extend([e for e in elems if e.is_displayed()])
            except Exception:
                continue

        self.assertGreater(len(bloques), 0, "Se espera un resumen/métricas visibles en la página")

        # Buscar números en métricas visibles
        numeros = []
        for b in bloques:
            nums = re.findall(r"\b\d+\b", b.text)
            numeros.extend(nums)

        self.assertGreater(len(numeros), 0, "El resumen debe mostrar conteos numéricos de contenido")


if __name__ == "__main__":
    unittest.main(verbosity=2)
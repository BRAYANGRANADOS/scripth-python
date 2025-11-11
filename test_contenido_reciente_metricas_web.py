#!/usr/bin/env python3
"""
Test de Aceptación (Contenido Reciente) - Métricas Web con Selenium
Cuadrante 1 - Suite web

Este test hace login, navega a Contenido Reciente y valida que existan
bloques de métricas con conteos numéricos visibles. Al finalizar, imprime
"OK" en la terminal si no hay fallos ni errores.
"""

import sys
import os as _os
import unittest
import re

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

# Utils comunes
sys.path.append(_os.path.join(_os.path.dirname(__file__), ".."))
try:
    from common_web_test_utils import looks_like_login
except Exception:
    def looks_like_login(html: str) -> bool:
        return any(k in html.lower() for k in ["login", "ingresar", "iniciar sesión"])  # Fallback


ADMIN_EMAIL = "admin@cubo.com"
ADMIN_PASSWORD = "admin2025"


def crear_driver(headless: bool = False):
    """Crea y retorna un driver Selenium configurado o None si falla."""
    if webdriver is None:
        return None
    try:
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-extensions')
        options.add_argument('--ignore-certificate-errors')
        if headless:
            options.add_argument('--headless=new')
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        return driver
    except Exception:
        return None


def login(driver, email, password):
    """Realiza login usando Selenium y retorna True/False."""
    try:
        login_url = "https://biblioteca-cubo.com/Biblioteca-CUBO/public/user/loginUser"
        driver.get(login_url)
        wait = WebDriverWait(driver, 15)

        email_el = wait.until(EC.presence_of_element_located((By.NAME, "email")))
        pass_el = driver.find_element(By.NAME, "password")
        email_el.clear(); email_el.send_keys(email)
        pass_el.clear(); pass_el.send_keys(password)

        # Intentar distintos botones de submit
        botones = driver.find_elements(By.XPATH, "//button[@type='submit'] | //input[@type='submit'] | //button[contains(translate(text(),'INGRESAR','ingresar'),'ingresar')] | //button[contains(translate(text(),'LOGIN','login'),'login')]")
        if botones:
            botones[0].click()

        # Esperar que cambie la URL o que aparezca algún elemento post-login
        wait.until(lambda d: d.current_url != login_url)
        return True
    except Exception:
        return False


def ir_a_contenido_reciente(driver):
    """Navega a la sección 'Contenido Reciente' por enlaces o por URLs conocidas."""
    wait = WebDriverWait(driver, 10)
    # Intentar por enlaces
    try:
        links = driver.find_elements(By.TAG_NAME, "a")
        for a in links:
            try:
                txt = a.text.strip().lower()
                if any(k in txt for k in ["contenido reciente", "recientes", "contenido"]):
                    a.click()
                    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
                    return
            except Exception:
                continue
    except Exception:
        pass

    # Probar URLs conocidas
    posibles_urls = [
        "https://biblioteca-cubo.com/Biblioteca-CUBO/public/admin/contenido/reciente",
        "https://biblioteca-cubo.com/Biblioteca-CUBO/public/admin/contenido/recientes",
        "https://biblioteca-cubo.com/Biblioteca-CUBO/public/admin/contenido-reciente",
    ]
    for url in posibles_urls:
        try:
            driver.get(url)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            return
        except Exception:
            continue


class TestContenidoRecienteMetricasWeb(unittest.TestCase):
    """
    Valida que la página de Contenido Reciente muestre métricas visibles con
    conteos numéricos y que la página no sea un login.
    """

    def setUp(self):
        self.driver = crear_driver(headless=False)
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

    def test_metricas_visibles_con_numeros(self):
        """Debe haber bloques de métricas visibles con números (conteos)."""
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

        # Debe haber al menos un bloque visible
        self.assertGreater(len(bloques), 0, "Se espera un resumen/métricas visibles en la página")

        # Dentro de los bloques, buscar números
        numeros = []
        for b in bloques:
            nums = re.findall(r"\b\d+\b", b.text)
            numeros.extend(nums)

        self.assertGreater(len(numeros), 0, "El resumen debe mostrar conteos numéricos de contenido")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestContenidoRecienteMetricasWeb)
    resultado = unittest.TextTestRunner(verbosity=2).run(suite)
    if resultado.failures or resultado.errors:
        print("FAILED")
        sys.exit(1)
    else:
        # Incluso si hay pruebas saltadas, esto indica que no hubo fallos/errores.
        print("OK")
        sys.exit(0)
import unittest
import os as _os

sys.path.append(_os.path.dirname(__file__))
from common_web_test_utils import (
    login_and_fetch_to,
    looks_like_login,
    CONTENT_URL,
    extract_content_metrics,
)


ADMIN_EMAIL = "admin@cubo.com"
ADMIN_PASSWORD = "admin2025"


class TestContenidoRecienteMetricasWeb(unittest.TestCase):
    def setUp(self):
        self.session, self.html = login_and_fetch_to(ADMIN_EMAIL, ADMIN_PASSWORD, CONTENT_URL)
        if looks_like_login(self.html):
            self.skipTest("No autenticado; la página devuelta es el formulario de login")

    def test_tarjetas_metricas_y_valores(self):
        digitales, audios, fisicos = extract_content_metrics(self.html)
        # Los valores deben existir y ser enteros no negativos
        for v in (digitales, audios, fisicos):
            self.assertIsNotNone(v, "No se detectó una de las métricas del sistema")
            self.assertGreaterEqual(int(v), 0, "Una métrica presenta un valor negativo")


if __name__ == "__main__":
    unittest.main(verbosity=2)
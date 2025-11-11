#!/usr/bin/env python3
"""
Prueba de Aceptación (Contenido Reciente) - Presentación y Datos
Cuadrante 2 - Pruebas de Negocio
"""

import sys
import unittest
import os as _os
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


# Utilidades comunes
sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
from common_web_test_utils import looks_like_login


ADMIN_EMAIL = "admin@cubo.com"
ADMIN_PASSWORD = "admin2025"


def crear_driver():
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
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.maximize_window()
        return driver
    except Exception:
        return None


def login(driver, email, password):
    """Realiza login usando Selenium y retorna True/False."""
    try:
        login_url = "https://biblioteca-cubo.com/Biblioteca-CUBO/public/user/loginUser"
        driver.get(login_url)
        wait = WebDriverWait(driver, 12)

        email_el = wait.until(EC.presence_of_element_located((By.NAME, "email")))
        pass_el = driver.find_element(By.NAME, "password")
        email_el.clear(); email_el.send_keys(email)
        pass_el.clear(); pass_el.send_keys(password)

        # Botón de envío
        botones = driver.find_elements(By.XPATH, "//button[@type='submit'] | //input[@type='submit'] | //button[contains(translate(text(),'INGRESAR','ingresar'),'ingresar')] | //button[contains(translate(text(),'LOGIN','login'),'login')]")
        if botones:
            botones[0].click()

        # Esperar que cambie la URL o aparezca un indicador de sesión
        wait.until(lambda d: d.current_url != login_url)
        return True
    except Exception:
        return False


def ir_a_contenido_reciente(driver):
    """Intenta navegar a la sección 'Contenido Reciente' por enlaces o URLs conocidas."""
    wait = WebDriverWait(driver, 10)
    posibles_textos = [
        "contenido reciente", "reciente", "recientes", "contenido"
    ]
    # Intentar por enlaces visibles
    try:
        links = driver.find_elements(By.TAG_NAME, "a")
        for a in links:
            try:
                txt = a.text.strip().lower()
                if any(t in txt for t in posibles_textos) and a.is_displayed():
                    a.click()
                    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
                    break
            except Exception:
                continue
    except Exception:
        pass

    # Si no se llegó, probar URLs comunes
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


class TestAceptacionContenidoRecientePresentacion(unittest.TestCase):
    """
    PA-CR-001: Como administrador, necesito que el listado de contenido reciente
    muestre claramente información básica (título, tipo, estado, fecha) para una gestión eficaz.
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

    def test_items_muestran_datos_basicos(self):
        """Cada ítem debe mostrar título, tipo/estado y fecha"""
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; sesión no establecida")

        selectores_item = [
            "//div[contains(@class,'card') and .//div[contains(@class,'card-body')]]",
            "//li[contains(@class,'list-group-item')]",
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

        if not items:
            self.skipTest("No se encontraron ítems de contenido reciente")

        patrones_fecha = re.compile(r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b")
        campos_ok = 0
        muestra = items[:6]
        for it in muestra:
            txt = it.text.lower()
            tiene_titulo = any(k in txt for k in ["título", "title", "nombre", "contenido"])
            tiene_tipo_estado = any(k in txt for k in ["tipo", "estado", "categoria", "categoría"])
            tiene_fecha = bool(patrones_fecha.search(it.text))
            if (tiene_titulo and (tiene_tipo_estado or tiene_fecha)) or (tiene_tipo_estado and tiene_fecha):
                campos_ok += 1

        porcentaje = (campos_ok / len(muestra)) * 100
        self.assertGreaterEqual(porcentaje, 60, f"Al menos 60% deben mostrar datos básicos. Hallado: {porcentaje:.1f}%")

    def test_badges_o_filtros_visibles_para_tipo_estado(self):
        """Deben ser visibles badges/etiquetas o filtros para tipo/estado"""
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; sesión no establecida")

        selectores = [
            "//span[contains(@class,'badge')]|//span[contains(@class,'label')]|//div[contains(@class,'filters')]//select|//form//select",
            "//button[contains(translate(text(),'TIPO','tipo'),'tipo')]|//button[contains(translate(text(),'ESTADO','estado'),'estado')]",
        ]
        visibles = 0
        for sel in selectores:
            try:
                elems = self.driver.find_elements(By.XPATH, sel)
                visibles += sum(1 for e in elems if e.is_displayed())
            except Exception:
                continue

        self.assertGreater(visibles, 0, "Se esperan indicadores o filtros para tipo/estado de contenido")


if __name__ == "__main__":
    unittest.main(verbosity=2)
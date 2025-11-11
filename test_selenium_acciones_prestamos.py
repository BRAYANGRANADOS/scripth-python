import sys
import unittest
import os as _os

sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
from common_web_test_utils import looks_like_login

sys.path.append(_os.path.dirname(__file__))
from selenium_utils import login_via_selenium, ensure_on_prestamos_recientes
from selenium.webdriver.common.by import By


ADMIN_EMAIL = "admin2025@cubo.com"
ADMIN_PASSWORD = "admin2025"


class TestSeleniumAccionesPrestamos(unittest.TestCase):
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

    def test_botones_accion_presentes(self):
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; la sesión no se estableció")
        # Buscar botones y links con los textos esperados
        devolver = self.driver.find_elements(By.XPATH, "//button[contains(.,'Devolver')] | //a[contains(.,'Devolver')]")
        extender = self.driver.find_elements(By.XPATH, "//button[contains(.,'Extender')] | //a[contains(.,'Extender')]")
        cancelar = self.driver.find_elements(By.XPATH, "//button[contains(.,'Cancelar')] | //a[contains(.,'Cancelar')]")
        total = len(devolver) + len(extender) + len(cancelar)
        self.assertGreater(total, 0, "No se encontraron botones de acción (Devolver/Extender/Cancelar)")


if __name__ == "__main__":
    unittest.main(verbosity=2)
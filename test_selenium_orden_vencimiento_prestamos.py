import sys
import unittest
import os as _os

sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
from common_web_test_utils import looks_like_login, extract_loan_due_ages

sys.path.append(_os.path.dirname(__file__))
from selenium_utils import login_via_selenium, ensure_on_prestamos_recientes


ADMIN_EMAIL = "admin2025@cubo.com"
ADMIN_PASSWORD = "admin2025"


class TestSeleniumOrdenVencimientoPrestamos(unittest.TestCase):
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

    def test_lista_ordenada_por_proximo_vencimiento(self):
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; la sesión no se estableció")
        ages = extract_loan_due_ages(html)
        if not ages or len(ages) < 2:
            self.skipTest("No hay suficientes préstamos para validar el orden por vencimiento")
        self.assertEqual(ages, sorted(ages), "La lista no está ordenada por próximo vencimiento")


if __name__ == "__main__":
    unittest.main(verbosity=2)
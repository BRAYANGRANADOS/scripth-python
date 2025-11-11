import sys
import unittest
import os as _os

sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
from common_web_test_utils import (
    looks_like_login,
    extract_content_states_counts,
    extract_content_types_counts,
)

sys.path.append(_os.path.dirname(__file__))
from selenium_utils import login_via_selenium, ensure_on_contenido_reciente


ADMIN_EMAIL = "admin2025@cubo.com"
ADMIN_PASSWORD = "admin2025"


class TestSeleniumEstadosTiposContenidoReciente(unittest.TestCase):
    def setUp(self):
        self.driver = login_via_selenium(ADMIN_EMAIL, ADMIN_PASSWORD)
        if not self.driver:
            self.skipTest("No se pudo iniciar el driver Selenium (instala selenium y webdriver-manager)")
        ensure_on_contenido_reciente(self.driver)

    def tearDown(self):
        try:
            self.driver.quit()
        except Exception:
            pass

    def test_estados_y_tipos_presentes(self):
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; la sesión no se estableció")
        estados = extract_content_states_counts(html)
        tipos = extract_content_types_counts(html)
        self.assertIsNotNone(estados, "No se encontraron conteos de estados")
        self.assertIsNotNone(tipos, "No se encontraron conteos de tipos")
        for k, v in estados.items():
            self.assertIsInstance(v, int, f"Conteo de estado '{k}' no es entero")
            self.assertGreaterEqual(v, 0, f"Conteo de estado '{k}' es negativo")
        for k, v in tipos.items():
            self.assertIsInstance(v, int, f"Conteo de tipo '{k}' no es entero")
            self.assertGreaterEqual(v, 0, f"Conteo de tipo '{k}' es negativo")


if __name__ == "__main__":
    unittest.main(verbosity=2)
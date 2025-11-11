import sys
import unittest
import os as _os

sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
from common_web_test_utils import looks_like_login, extract_content_metrics

sys.path.append(_os.path.dirname(__file__))
from selenium_utils import login_via_selenium, ensure_on_contenido_reciente


ADMIN_EMAIL = "admin2025@cubo.com"
ADMIN_PASSWORD = "admin2025"


class TestSeleniumMetricasContenidoReciente(unittest.TestCase):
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

    def test_metricas_basicas_presentes(self):
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; la sesión no se estableció")
        metrics = extract_content_metrics(html)
        self.assertIsNotNone(metrics, "No se pudieron extraer métricas de contenido")
        # Verificar que existan métricas y sean números no negativos
        for k, v in metrics.items():
            self.assertIsInstance(v, (int, float), f"Métrica '{k}' no es numérica")
            self.assertGreaterEqual(v, 0, f"Métrica '{k}' es negativa")


if __name__ == "__main__":
    unittest.main(verbosity=2)
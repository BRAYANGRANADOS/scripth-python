import sys
import unittest
import os as _os

sys.path.append(_os.path.join(_os.path.dirname(__file__), "..", "cuadrante 1"))
from common_web_test_utils import looks_like_login, extract_metrics, extract_status_counts

sys.path.append(_os.path.dirname(__file__))
from selenium_utils import login_via_selenium, ensure_on_prestamos_recientes


ADMIN_EMAIL = "admin2025@cubo.com"
ADMIN_PASSWORD = "admin2025"


class TestSeleniumMetricasVsEstadosPrestamos(unittest.TestCase):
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

    def test_totales_metricas_vs_items(self):
        html = self.driver.page_source
        if looks_like_login(html):
            self.skipTest("La página parece login; la sesión no se estableció")
        activos_m, por_vencer_m, vencidos_m = extract_metrics(html)
        if any(v is None for v in (activos_m, por_vencer_m, vencidos_m)):
            self.skipTest("No se pudieron extraer las métricas del sistema (activos, por vencer, vencidos)")
        activos_i, por_vencer_i, vencidos_i = extract_status_counts(html)
        total_m = int(activos_m) + int(por_vencer_m) + int(vencidos_m)
        total_i = int(activos_i) + int(por_vencer_i) + int(vencidos_i)
        self.assertGreaterEqual(total_m, 0)
        self.assertGreater(total_i, 0, "La lista de préstamos visibles está vacía")
        self.assertGreaterEqual(total_m, total_i)


if __name__ == "__main__":
    unittest.main(verbosity=2)
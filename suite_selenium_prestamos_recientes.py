import unittest


def build_suite():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    modules = [
        "test_selenium_login_prestamos_recientes",
        "test_selenium_metricas_vs_estados_prestamos",
        "test_selenium_orden_vencimiento_prestamos",
        "test_selenium_acciones_prestamos",
    ]
    for m in modules:
        suite.addTests(loader.loadTestsFromName(m))
    return suite


def main():
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(build_suite())
    import sys
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    main()